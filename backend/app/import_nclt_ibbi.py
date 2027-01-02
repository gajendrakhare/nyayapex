"""Import NCLT, NCLAT or Supreme Court IBC orders into the shared library from the Insolvency and Bankruptcy Board of India's lists.

    python -m app.import_nclt_ibbi [--kind nclt|nclat|sc] [--from 2017-01-01] [--to 2026-12-31] [--max 40000] [--db-limit-gb 34] [--embed] [--dry-run]
                                   [--ocr [--ocr-max-pages 40]]

--ocr also reads scanned copies (no text layer) with Tesseract, up to --ocr-max-pages pages each. Such orders carry
meta "text_source": "ocr" so the reader is told the text was machine-read from a scan and may have errors.

--kind nclat reads IBBI's list of NCLAT orders under the IBC (ibbi.gov.in/orders/nclat, 2017 onwards); an order already in
the library from nclat.nic.in (same date and case number) is not added again.

--kind sc reads IBBI's list of Supreme Court orders and judgments under the IBC (ibbi.gov.in/orders/supreme-court). They
are stored like the other Supreme Court judgments (no "forum", which means the Supreme Court). A judgment already in the
library is not added again: same neutral citation ("2026 INSC 123") or, failing that, same date and the same first party.

NCLT's own order search (nclt.gov.in) sits behind a CAPTCHA, which is not bypassed. IBBI publishes the NCLT's orders
under the Insolvency and Bankruptcy Code at ibbi.gov.in/orders/nclt (public list, PDFs under /uploads/, which its
robots.txt allows). IBBI's copyright policy allows reproduction free of charge if accurate and the source is
prominently acknowledged: every order keeps its IBBI link and attribution. The PDF itself is not stored.

Read newest first, one request at a time with a pause. Scanned copies (no text layer) and orders shorter than
--min-chars are left out. Stops on its own at --db-limit-gb. Text only by default; meaning search for these orders
is added later by `python -m app.embed_backfill` (or pass --embed).
"""

import argparse
import html
import re
import sys
import time
from datetime import date, datetime, timezone

import httpx
from sqlalchemy import text

from .db import SessionLocal
from .models import Document
from .services import corpus, tribunal

SITE = "https://ibbi.gov.in"
UA = "NyayApex-research/1.0 (+https://nyayapex.ai)"
PAUSE_S = 2.0
SOURCE = "ibbi.gov.in"
KINDS = {
    "nclt": {"forum": "NCLT", "list": f"{SITE}/en/orders/nclt", "key": "ibbi-nclt:", "source_name": "Insolvency and Bankruptcy Board of India (NCLT orders)",
             "attribution": "Order of the National Company Law Tribunal, as published by the Insolvency and Bankruptcy Board of India "
                            "(ibbi.gov.in/orders/nclt), reproduced under IBBI's copyright policy."},
    "sc": {"forum": "SC", "list": f"{SITE}/en/orders/supreme-court", "key": "ibbi-sc:", "source_name": "Insolvency and Bankruptcy Board of India (Supreme Court orders)",
           "attribution": "Order or judgment of the Supreme Court of India, as published by the Insolvency and Bankruptcy Board "
                          "of India (ibbi.gov.in/orders/supreme-court), reproduced under IBBI's copyright policy."},
    "nclat": {"forum": "NCLAT", "list": f"{SITE}/en/orders/nclat", "key": "ibbi-nclat:", "source_name": "Insolvency and Bankruptcy Board of India (NCLAT orders)",
              "attribution": "Order of the National Company Law Appellate Tribunal, as published by the Insolvency and Bankruptcy Board "
                             "of India (ibbi.gov.in/orders/nclat), reproduced under IBBI's copyright policy."},
}

# bench code in NCLT case numbers ("CP (IB) No. 1373/MB/2025") -> bench (names as in tribunal.FORUMS["NCLT"]["benches"])
BENCH_CODES = {"PB": "Principal Bench, New Delhi", "ND": "New Delhi", "AHM": "Ahmedabad", "ALD": "Allahabad", "AMR": "Amaravati",
               "BB": "Bengaluru", "BLR": "Bengaluru", "CHD": "Chandigarh", "CH": "Chennai", "CHE": "Chennai", "CTB": "Cuttack",
               "GHY": "Guwahati", "GUW": "Guwahati", "HDB": "Hyderabad", "HYD": "Hyderabad", "IND": "Indore", "JPR": "Jaipur",
               "KOB": "Kochi", "KOC": "Kochi", "KB": "Kolkata", "KOL": "Kolkata", "MB": "Mumbai", "MUM": "Mumbai"}
BENCH_NAMES = {b.split(",")[0].lower(): b for b in tribunal.FORUMS["NCLT"]["benches"]}
BENCH_NAMES.update({"bangalore": "Bengaluru", "bengaluru": "Bengaluru", "calcutta": "Kolkata", "bombay": "Mumbai",
                    "madras": "Chennai", "principal": "Principal Bench, New Delhi", "delhi": "New Delhi", "cochin": "Kochi"})
BENCH_IN_TEXT = re.compile(r"\b([A-Z][A-Za-z]+(?: [A-Z][A-Za-z]+)?)\s+BENCH\b|\bBENCH\s*[,:\-–]?\s*(?:AT\s+)?([A-Z][A-Za-z]+)", re.I)


def _plain(s: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s)).split())


def list_page(c: httpx.Client, url: str, page: int) -> list[dict]:
    r = c.get(url, params={"page": page})
    r.raise_for_status()
    out = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", r.text, re.S)[1:]:
        tds = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
        if len(tds) < 4:
            continue
        a = re.search(r'href=\s*"?([^"\s>]+\.pdf)', tds[2])
        try:
            d = datetime.strptime(_plain(tds[1]), "%d %b, %Y").date()
        except ValueError:
            continue
        title = re.sub(r"\s*\([\d.]+\s*(?:KB|MB)\)\s*$", "", _plain(tds[2]))
        if a:
            out.append({"date": d, "title": title, "url": a.group(1) if a.group(1).startswith("http") else SITE + a.group(1),
                        "category": _plain(tds[3])[:120]})
    return out


def last_page(c: httpx.Client, url: str) -> int:
    r = c.get(url)
    r.raise_for_status()
    return max(map(int, re.findall(r"[?&]page=(\d+)", r.text)), default=1)


def case_no_from_title(title: str) -> str | None:
    m = re.search(r"\[([^\]]{4,120})\]", title) or re.search(r"\b((?:C\.?\s?P\.?|IA|I\.A\.|IBA|CA|MA|Company Petition)[^\n]{2,80}?\d{4})\b", title)
    return " ".join(m.group(1).split()) if m else None


def party_from_title(title: str) -> str:
    t = re.sub(r"\s*\[[^\]]*\]\s*$", "", title)
    t = re.sub(r"^\s*In the matter of\s+", "", t, flags=re.I)
    # older entries run the case number on without brackets: "... Private Limited CP No. 3457-IBC-MB-2019"
    t = re.split(r"\s+(?=(?:C\.?\s?P\.?|I\.?\s?A\.?|M\.?\s?A\.?|IBA|C\.?\s?A\.?|Company Petition|Company Appeal)\s*[(\[.\-]?\s*(?:No\b|IB|IBC|\d))",
                 t, maxsplit=1)[0].strip(" ,-")
    return corpus.nice_case(t)[:250] if t else title[:250]


def bench_of(case_no: str | None, head: str) -> str | None:
    for code in re.findall(r"[/(\-\s]([A-Z]{2,3})[/)\-\s]", f" {case_no or ''} "):
        if code in BENCH_CODES:
            return BENCH_CODES[code]
    for m in BENCH_IN_TEXT.finditer(head[:3000]):
        for g in m.groups():
            if g and (b := BENCH_NAMES.get(g.split()[0].lower())):
                return b
    return None


def nclat_bench(case_no: str | None, head: str) -> str:
    return "Chennai Bench" if re.search(r"\(CH\)|CHENNAI", f"{case_no or ''} {head[:2000]}", re.I) else "Principal Bench, New Delhi"


def _case_key(case_no: str | None) -> str | None:
    """'Company Appeal (AT) (Insolvency) No. 1234 of 2023' -> '1234/2023', to match the same appeal written differently."""
    m = re.search(r"(\d{1,5})\s*(?:of|/|-)\s*((?:19|20)\d{2})", case_no or "")
    return f"{int(m.group(1))}/{m.group(2)}" if m else None


def already_in_library(db, forum: str, decided: date, case_no: str | None) -> bool:
    """An NCLAT order imported earlier from nclat.nic.in: same date and the same appeal number."""
    k = _case_key(case_no)
    if forum != "NCLAT" or not k:
        return False
    rows = db.query(Document.meta).filter(Document.kind == "judgment", Document.workspace_id.is_(None),
                                          Document.meta["forum"].as_string() == forum,
                                          Document.meta["decision_date"].as_string() == f"{decided:%Y-%m-%d}").all()
    return any(k in {_case_key(m.get("case_no")), *map(_case_key, m.get("other_case_nos") or [])} for (m,) in rows if m)


NEUTRAL = re.compile(r"\b((?:19|20)\d{2})\s+INSC\s+(\d{1,5})\b")
_NOISE = {"m/s", "m/s.", "the", "shri", "smt", "smt.", "sh.", "mr.", "mrs.", "ms.", "dr.", "in", "matter", "of"}


def _first_party(title: str) -> str:
    """'M/s Lulu International Shopping Malls Pvt Ltd v. ...' -> 'lulu'."""
    left = re.split(r"\s+(?:v\.?|vs\.?|versus)\s+", title or "", maxsplit=1, flags=re.I)[0]
    words = [w for w in re.findall(r"[a-z0-9/.&]+", left.lower()) if w not in _NOISE and len(w.strip(".")) > 1]
    return words[0].strip(".") if words else ""


def sc_duplicate(db, decided: date, title: str, citation: str | None) -> bool:
    """A Supreme Court judgment already in the library (from the AWS dataset or an INSC import)."""
    if citation and db.execute(text("SELECT 1 FROM documents WHERE kind='judgment' AND workspace_id IS NULL AND "
                                    "(source_key = :k OR meta->>'neutral_citation' = :c) LIMIT 1"),
                               {"k": f"insc:{citation}", "c": citation}).first():
        return True
    first = _first_party(title)
    if not first:
        return False
    rows = db.execute(text("SELECT meta->>'title' FROM documents WHERE kind='judgment' AND workspace_id IS NULL AND "
                           "coalesce(meta->>'forum', 'SC') = 'SC' AND meta->>'decision_date' = :d"), {"d": f"{decided:%Y-%m-%d}"}).all()
    return any(_first_party(t) == first for (t,) in rows)


def db_gb(db) -> float:
    return db.execute(text("SELECT pg_database_size(current_database())")).scalar() / 1024 ** 3


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", default="nclt", choices=list(KINDS))
    ap.add_argument("--from", dest="d1", default="2016-12-01")
    ap.add_argument("--to", dest="d2", default=date.today().isoformat())
    ap.add_argument("--start-page", type=int, default=1, help="resume from this list page (1 = newest)")
    ap.add_argument("--max", type=int, default=40000)
    ap.add_argument("--min-chars", type=int, default=3000)
    ap.add_argument("--db-limit-gb", type=float, default=34.0)
    ap.add_argument("--embed", action="store_true", help="build meaning-search vectors now (slower)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--ocr", action="store_true", help="read scanned copies with Tesseract instead of leaving them out")
    ap.add_argument("--ocr-max-pages", type=int, default=40)
    a = ap.parse_args()
    d1, d2 = date.fromisoformat(a.d1), date.fromisoformat(a.d2)
    K = KINDS[a.kind]
    from .services.extract import OCR_AVAILABLE, extract_pdf_bytes, ocr_pdf_bytes
    if a.ocr and not OCR_AVAILABLE:
        sys.exit("--ocr needs Tesseract, which is not installed here")

    db = SessionLocal()
    c = httpx.Client(headers={"User-Agent": UA}, timeout=120, follow_redirects=True)
    added = skipped = scanned = short = failed = ocred = 0
    try:
        pages = last_page(c, K["list"])
        print(f"IBBI lists {pages} pages of {K['forum']} orders; reading from page {a.start_page}", flush=True)
        for page in range(a.start_page, pages + 1):
            items = list_page(c, K["list"], page)
            time.sleep(PAUSE_S)
            if items and items[0]["date"] < d1:
                print(f"page {page}: orders before {d1}; done", flush=True)
                break
            for it in items:
                if not d1 <= it["date"] <= d2:
                    continue
                key = K["key"] + it["url"].rsplit("/", 1)[-1].removesuffix(".pdf")
                if db.query(Document.id).filter(Document.source_key == key).first() or already_in_library(
                        db, K["forum"], it["date"], case_no_from_title(it["title"])):
                    skipped += 1
                    continue
                if added >= a.max:
                    print(f"reached --max {a.max}; stopping", flush=True)
                    return
                if not a.dry_run and added % 50 == 0 and db_gb(db) >= a.db_limit_gb:
                    print(f"database at {db_gb(db):.2f} GB (limit {a.db_limit_gb}); stopping", flush=True)
                    return
                try:
                    r = c.get(it["url"])
                    time.sleep(PAUSE_S)
                    pdf = r.content if r.status_code == 200 and r.content.startswith(b"%PDF") else None
                    pages_ = extract_pdf_bytes(pdf) if pdf else []
                except Exception:
                    failed += 1
                    continue
                if not pdf:
                    failed += 1
                    continue
                body = "\n".join(p.text for p in pages_)
                from_ocr = False
                if len(body.strip()) < 200 and a.ocr:
                    try:
                        pages_ = ocr_pdf_bytes(pdf, max_pages=a.ocr_max_pages)
                    except Exception as e:
                        failed += 1
                        print(f"  OCR failed {it['url']}: {str(e)[:120]}", flush=True)
                        continue
                    body = "\n".join(p.text for p in pages_)
                    from_ocr = True
                if len(body.strip()) < 200:
                    scanned += 1
                    continue
                if len(body.strip()) < a.min_chars:
                    short += 1
                    continue
                head = "\n".join(p.text for p in pages_[:3])
                case_no = case_no_from_title(it["title"])
                if K["forum"] == "SC":
                    cit = NEUTRAL.search(head[:4000])
                    cit = f"{cit.group(1)} INSC {cit.group(2)}" if cit else None
                    title = party_from_title(it["title"])
                    if sc_duplicate(db, it["date"], title, cit):
                        skipped += 1
                        continue
                    meta = {"title": title, "court": "Supreme Court of India", "case_no": case_no, "decision_date": f"{it['date']:%Y-%m-%d}",
                            "order_type": it["category"], "source": SOURCE, "stored": False, "source_url": it["url"],
                            "source_name": K["source_name"], "attribution": K["attribution"],
                            "imported_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
                    if cit:
                        meta["neutral_citation"] = cit
                    if from_ocr:
                        meta["text_source"] = "ocr"
                    if a.dry_run:
                        added += 1
                        print(f"  would add {it['date']} | {cit or '-'} | {case_no} | {title[:60]} | {len(body)} chars", flush=True)
                        continue
                    try:
                        _doc, created = corpus.ingest(db, pdf, meta, key, embed=a.embed, pages=pages_ if from_ocr else None)
                        added += created
                        ocred += created and from_ocr
                        skipped += not created
                    except Exception as e:  # one bad file must not stop the run
                        db.rollback()
                        failed += 1
                        print(f"  failed {it['url']}: {str(e)[:150]}", flush=True)
                    continue
                bench = nclat_bench(case_no, head) if K["forum"] == "NCLAT" else bench_of(case_no, head) or ""
                meta = tribunal.meta_from_text(head, K["forum"], bench)
                if already_in_library(db, K["forum"], it["date"], meta.get("case_no")):
                    skipped += 1
                    continue
                meta.update(title=party_from_title(it["title"]), case_no=meta.get("case_no") or case_no,
                            decision_date=f"{it['date']:%Y-%m-%d}", order_type=it["category"], source=SOURCE, stored=False,
                            source_url=it["url"], source_name=K["source_name"], attribution=K["attribution"], imported_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
                if from_ocr:
                    meta["text_source"] = "ocr"
                if case_no and case_no != meta["case_no"]:
                    meta["other_case_nos"] = list(dict.fromkeys([case_no, *(meta.get("other_case_nos") or [])]))[:20]
                if a.dry_run:
                    added += 1
                    print(f"  would add {it['date']} | {meta.get('bench')} | {meta['case_no']} | {meta['title'][:60]} | {it['category'][:30]}", flush=True)
                    continue
                try:
                    _doc, created = corpus.ingest(db, pdf, meta, key, embed=a.embed, pages=pages_ if from_ocr else None)
                    added += created
                    ocred += created and from_ocr
                    skipped += not created
                except Exception as e:  # one bad file must not stop the run
                    db.rollback()
                    failed += 1
                    print(f"  failed {it['url']}: {str(e)[:150]}", flush=True)
            if page % 10 == 0:
                print(f"page {page}/{pages} ({items[-1]['date'] if items else '-'}): added {added} (by OCR {ocred}), already {skipped}, "
                      f"scanned {scanned}, short {short}, failed {failed}" + ("" if a.dry_run else f", db {db_gb(db):.2f} GB"), flush=True)
    finally:
        print(f"done: added {added} (read by OCR {ocred}), already in library {skipped}, scanned (no text) {scanned}, shorter than {a.min_chars} "
              f"chars {short}, could not read {failed}", flush=True)
        db.close()
        c.close()


if __name__ == "__main__":
    sys.exit(main())
