"""Import High Court judgments from the Indian High Court Judgments open dataset: Delhi, Allahabad, Punjab & Haryana,
Madhya Pradesh, Bombay, Rajasthan, Gujarat, Uttarakhand.

    python -m app.import_hc --court AHC --from 2015 --to 2026 --embed-from 2100 [--db-limit-gb 35] [--workers 3] [--limit N] [--dry-run]

Source: s3://indian-high-court-judgments (eCourts judgments portal; CC-BY-4.0, Dattam Labs) -
https://registry.opendata.aws/indian-high-court-judgments/ . Every judgment keeps its source link and attribution.

Only judgments go in, not the many short orders ("list on ...", adjournments). Two passes decide:
  1. the dataset's first lines (title page) must show a judgment: "JUDGMENT", "Reserved on / Pronounced on",
     a neutral citation (2024:DHC:1234) or at least 5 pages (what marks a judgment differs by court, see COURT_MARKS;
     Madhya Pradesh's first lines are only the letterhead, so there the PDF must be 100 KB or more, see MIN_PDF_KB);
  2. the PDF itself must then read as a judgment (same words on its first two pages, or 8+ pages) and carry text
     (scanned copies with no text layer are left out).
Years from --embed-from onwards get meaning (and Hindi) search; older years are text-only (keyword, citation, case name).
Newest year first. Resumable: imported judgments, PDFs already found not to be judgments, and copies of a judgment
already in the library under another case number are skipped on a re-run (keys in --skip-file).
Stops on its own when the database reaches --db-limit-gb. PDFs are not stored: text passages, metadata and the link are.
"""

import argparse
import io
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from pathlib import Path

import httpx
from sqlalchemy import text

from .db import IS_PG, SessionLocal, prepare_database
from .models import Document
from .services import corpus, embeddings, tribunal
from .services.extract import extract_pdf_bytes

BUCKET = "https://indian-high-court-judgments.s3.ap-south-1.amazonaws.com"
# forum -> dataset court code (state_court, as the dataset's folders are named)
COURTS = {"DHC": {"code": "7_26"}, "AHC": {"code": "9_13"}, "PHHC": {"code": "3_22"}, "MPHC": {"code": "23_23"},
          "BHC": {"code": "27_1"}, "RHC": {"code": "8_9"}, "GHC": {"code": "24_17"}, "UKHC": {"code": "5_15"},
          "CHC": {"code": "19_16"}, "MHC": {"code": "33_10"}, "KARHC": {"code": "29_3"}, "KERHC": {"code": "32_4"}, "APHC": {"code": "28_2"}, "TSHC": {"code": "36_29"}, "PATHC": {"code": "10_8"}, "ORIHC": {"code": "21_11"}, "JHARHC": {"code": "20_7"}, "CGHC": {"code": "22_18"}, "GAUHC": {"code": "18_6"}, "HPHC": {"code": "2_5"}, "JKHC": {"code": "1_12"}, "SKHC": {"code": "11_24"}, "MEGHC": {"code": "17_21"}, "MANHC": {"code": "14_25"}, "TRIHC": {"code": "16_20"}}
CHUNK = 150  # PDFs held in memory at a time
# Madhya Pradesh's "description" is only the letterhead, so nothing in it tells a judgment from an order. The PDF's
# size does: in 2023, files under 100 KB were mostly 2-4 page orders, while 85-100% of those over 150 KB were judgments.
MIN_PDF_KB = {"MPHC": 100}

PAGES_RE = re.compile(r"Page\s*1\s*of\s*(\d+)", re.I)
JUDGMENT_RE = re.compile(r"\bJ\s?U\s?D\s?G\s?E?\s?M\s?E\s?N\s?T\b|Reserved\s+on|Pronounced\s+on|Date\s+of\s+Decision", re.I)


# The dataset lists every order; its "description" is the first lines of the PDF. What marks a judgment there differs by
# court ("Date of Decision" heads almost every Punjab & Haryana order; Allahabad prints a neutral citation on orders too):
COURT_MARKS = {
    # A.F.R. = approved for reporting; reserved judgments say "Reserved on" / "Judgment reserved"
    "AHC": re.compile(r"\bA\.?\s?F\.?\s?R\b|Reserved\s+on|Judgment\s+(?:reserved|delivered|pronounced)|\bJUDGMENT\b"),
    # reportable judgments carry the reporters' question; reserved ones "Reserved on / Pronounced on"
    "PHHC": re.compile(r"(?i:whether\s+(?:the\s+)?reporters?)|(?i:reserved\s+on)|(?i:pronounced\s+on)|\bJUDGMENT\b"),
}


def looks_like_judgment(description: str, forum: str = "DHC", size: int | None = None) -> bool:
    d = description or ""
    if forum in MIN_PDF_KB:
        return size is not None and size >= MIN_PDF_KB[forum] * 1024
    if forum in COURT_MARKS:
        return bool(COURT_MARKS[forum].search(d))
    m = PAGES_RE.search(d)
    return bool(JUDGMENT_RE.search(d) or tribunal.DHC_NEUTRAL_RE.search(d) or (m and int(m.group(1)) >= 5))


def is_judgment(pages) -> tuple[bool, str]:
    head = "\n".join(p.text for p in pages[:2])
    if sum(len(p.text.strip()) for p in pages) < 1500:
        return False, "no text (scanned)"
    if JUDGMENT_RE.search(head) or tribunal.DHC_NEUTRAL_RE.search(head) or len(pages) >= 8:
        return True, ""
    return False, "order, not a judgment"


def _list(prefix: str, client: httpx.Client) -> list[str]:
    r = client.get(f"{BUCKET}/", params={"list-type": "2", "prefix": prefix, "delimiter": "/"})
    r.raise_for_status()
    return re.findall(r"<Prefix>([^<]+)</Prefix>", r.text)[1:]  # first <Prefix> echoes the query


def year_rows(court: str, year: int, client: httpx.Client) -> list[dict]:
    import pyarrow.parquet as pq

    rows = []
    for bench_prefix in _list(f"metadata/parquet/year={year}/court={court}/", client):
        bench = bench_prefix.rstrip("/").split("=")[-1]
        r = client.get(f"{BUCKET}/{bench_prefix}metadata.parquet")
        if r.status_code == 404:
            continue
        r.raise_for_status()
        cols = ["title", "description", "judge", "pdf_link", "cnr", "date_of_registration", "decision_date"]
        for row in pq.read_table(io.BytesIO(r.content), columns=cols).to_pylist():
            if row.get("pdf_link"):
                row["bench"], row["year"] = bench, year
                rows.append(row)
    return rows


def pdf_sizes(court: str, year: int, benches, client: httpx.Client) -> dict[str, int]:
    """File name -> size in bytes, from the bucket listing (nothing is downloaded)."""
    sizes = {}
    for bench in benches:
        params = {"list-type": "2", "prefix": f"data/pdf/year={year}/court={court}/bench={bench}/"}
        while True:
            r = client.get(f"{BUCKET}/", params=params)
            r.raise_for_status()
            for key, size in re.findall(r"<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>", r.text):
                sizes[key.rsplit("/", 1)[-1]] = int(size)
            m = re.search(r"<NextContinuationToken>([^<]+)</NextContinuationToken>", r.text)
            if not m:
                break
            params["continuation-token"] = m.group(1)
    return sizes


def pdf_url(court: str, row: dict) -> str:
    return f"{BUCKET}/data/pdf/year={row['year']}/court={court}/bench={row['bench']}/{Path(row['pdf_link']).name}"


def key_of(row: dict) -> str:
    return f"hc:{Path(row['pdf_link']).stem}"


def meta_from_row(forum: str, court: str, row: dict, pages) -> dict:
    raw = " ".join((row.get("title") or "").split())
    case_no, parties = None, raw
    if m := re.match(r"(.+?)/(\d+)/((?:19|20)\d{2})\s+of\s+(.*)$", raw):
        case_no, parties = f"{m.group(1)} {m.group(2)}/{m.group(3)}", m.group(4)
    pet, _, res = parties.partition(" Vs ")
    title = corpus.nice_case(re.sub(r"\s+Vs\.?\s+", " v. ", parties.strip(" ."), flags=re.I))[:250] or case_no or f"{tribunal.FORUMS[forum]['short']} judgment"
    judges = re.sub(r"HON'?BLE\s+(?:THE\s+)?(?:MR\.?|MRS\.?|MS\.?|DR\.?)?\s*(?:CHIEF\s+)?JUSTICE\s*", "", row.get("judge") or "", flags=re.I)
    judges = ", ".join(corpus.nice_case(j.strip()) for j in judges.split(",") if j.strip()) or None
    dd = row.get("decision_date")
    head = "\n".join(p.text for p in pages[:2])
    info = tribunal.FORUMS[forum]
    return {
        "forum": forum, "court": info["name"], "bench": None, "title": title,
        "petitioner": corpus.nice_case(pet.strip(" .")) or None, "respondent": corpus.nice_case(res.strip(" .")) or None,
        "case_no": case_no, "cnr": row.get("cnr"), "neutral_citation": tribunal.dhc_neutral(head) if forum == "DHC" else None,
        "decision_date": dd.date().isoformat() if hasattr(dd, "date") else corpus._iso_date(str(dd or "")[:10]),
        "judges": judges, "source": "aws-ecourts-hc", "source_url": pdf_url(court, row), "stored": False,
        "attribution": tribunal.ATTRIBUTION[forum], "imported_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def db_gb(db) -> float:
    return db.execute(text("SELECT pg_database_size(current_database())")).scalar() / 1024 ** 3 if IS_PG else 0.0


def _download(client: httpx.Client, court: str, row: dict):
    try:
        return row, corpus.fetch_pdf(pdf_url(court, row), client), None
    except Exception as e:
        return row, None, str(e)


def run(forum: str, year_from: int, year_to: int, embed_from: int, limit: int | None, workers: int,
        db_limit_gb: float, dry_run: bool, skip_file: Path) -> None:
    prepare_database()
    court = COURTS[forum]["code"]
    if embed_from <= year_to and embeddings.model() is None:
        print("WARNING: embedding model unavailable - judgments will be keyword-searchable only.")
    skip_file.parent.mkdir(parents=True, exist_ok=True)
    rejected = set(skip_file.read_text().split()) if skip_file.exists() else set()
    db = SessionLocal()
    have = {k for (k,) in db.query(Document.source_key).filter(Document.source_key.like("hc:%"))}
    client = httpx.Client(timeout=90, headers=corpus.UA, limits=httpx.Limits(max_connections=workers + 2))
    added = linked = not_judgment = failed = 0
    started = time.time()
    try:
        for year in range(year_to, year_from - 1, -1):
            embed = year >= embed_from
            rows = year_rows(court, year, client)
            if forum in MIN_PDF_KB:
                sizes = pdf_sizes(court, year, {r["bench"] for r in rows}, client)
                for r in rows:
                    r["size"] = sizes.get(Path(r["pdf_link"]).name)
            cand = [r for r in rows if looks_like_judgment(r.get("description"), forum, r.get("size"))]
            todo = [r for r in cand if key_of(r) not in have and key_of(r) not in rejected]
            print(f"{year}: {len(rows)} listed, {len(cand)} look like judgments, {len(cand) - len(todo)} done before, "
                  f"{len(todo)} to check ({'with' if embed else 'without'} meaning search)", flush=True)
            if dry_run:
                continue
            for i in range(0, len(todo), CHUNK):
                if (gb := db_gb(db)) >= db_limit_gb:
                    print(f"database at {gb:.2f} GB (limit {db_limit_gb}); stopping to stay within the disk budget", flush=True)
                    return
                if limit is not None and added >= limit:
                    print(f"reached --limit {limit}; stopping", flush=True)
                    return
                with ThreadPoolExecutor(workers) as pool:
                    results = list(pool.map(lambda r: _download(client, court, r), todo[i:i + CHUNK]))
                newly_rejected = []
                for row, data, err in results:
                    if err:
                        failed += 1
                        continue
                    try:
                        pages = extract_pdf_bytes(data)
                        ok, _why = is_judgment(pages)
                        if not ok:
                            not_judgment += 1
                            newly_rejected.append(key_of(row))
                            continue
                        meta = meta_from_row(forum, court, row, pages)
                        doc, created = corpus.ingest(db, data, meta, key_of(row), embed=embed)
                        have.add(key_of(row))
                        if created:
                            added += 1
                        else:  # the same judgment decides connected matters: record this case number on it too
                            m0 = dict(doc.meta or {})
                            if meta["case_no"] and meta["case_no"] != m0.get("case_no"):
                                others = list(dict.fromkeys([*(m0.get("other_case_nos") or []), meta["case_no"]]))[:20]
                                doc.meta = {**m0, "other_case_nos": others}
                                db.commit()
                            linked += 1
                            newly_rejected.append(key_of(row))  # nothing new in it: don't fetch it again on a re-run
                    except Exception as e:  # one bad file must not stop the run
                        db.rollback()
                        failed += 1
                        print(f"  ! {key_of(row)}: {str(e)[:200]}", flush=True)
                if newly_rejected:
                    rejected.update(newly_rejected)
                    with skip_file.open("a") as fh:
                        fh.write("\n".join(newly_rejected) + "\n")
                rate = added / max(time.time() - started, 1e-6) * 3600
                print(f"  {year}: {min(i + CHUNK, len(todo))}/{len(todo)} | added {added}, connected {linked}, "
                      f"orders skipped {not_judgment}, failed {failed} | {rate:.0f}/h | db {db_gb(db):.2f} GB", flush=True)
    except KeyboardInterrupt:
        print("\nStopped - re-run to resume.")
    finally:
        client.close()
        db.close()
        print(f"done in {(time.time() - started) / 60:.1f} min: added {added}, same judgment as another case {linked}, "
              f"orders / scanned skipped {not_judgment}, failed {failed}", flush=True)


def main(argv: list[str]) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--court", default="DHC", choices=list(COURTS))
    p.add_argument("--from", dest="year_from", type=int, default=2008)
    p.add_argument("--to", dest="year_to", type=int, default=date.today().year)
    p.add_argument("--embed-from", type=int, default=2023, help="years from this one get meaning/Hindi search; older are text-only")
    p.add_argument("--limit", type=int, default=None, help="stop after N new judgments")
    p.add_argument("--workers", type=int, default=3, help="parallel downloads")
    p.add_argument("--db-limit-gb", type=float, default=35.0)
    p.add_argument("--skip-file", default=str(Path.home() / "logs" / "hc_not_judgments.txt"))
    p.add_argument("--dry-run", action="store_true", help="only count what would be checked")
    a = p.parse_args(argv)
    run(a.court, a.year_from, a.year_to, a.embed_from, a.limit, a.workers, a.db_limit_gb, a.dry_run, Path(a.skip_file))


if __name__ == "__main__":
    main(sys.argv[1:])
