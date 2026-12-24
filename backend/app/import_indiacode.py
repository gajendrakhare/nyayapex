"""Import bare acts section by section from India Code's public API (indiacode.gov.in, DSpace REST, no login).

India Code keeps every section of an Act as its own record: the section number, heading, the updated text (amendments
marked as printed) and the amendment footnotes. This reads those records, so no PDF has to be parsed.

    python -m app.import_indiacode --dry-run            # what would be imported, nothing written
    python -m app.import_indiacode                      # every catalogue act not yet in the library
    python -m app.import_indiacode LIM HMA MRCA         # only these
    python -m app.import_indiacode LIM --force          # re-import an act already in the library
    python -m app.import_indiacode --repealed           # IPC, Evidence Act, EPF Act from India Code's repealed-Acts PDFs
    python -m app.import_indiacode --constitution [--dry-run]   # the Constitution, article by article (services/constitution.py)

Matching is strict: an act is imported only when India Code has an Act record with the same title (ignoring case,
"The" and punctuation) for the right government (CENTRAL, or the State the catalogue names). Anything else is reported
and skipped - a near match is never imported. Repealed acts that India Code no longer lists (IPC, CrPC, Evidence Act)
are reported as not found. Requests are sequential with a pause, well inside the site's published rate limit.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import date

API = "https://indiacode.gov.in/server/api"
SITE = "https://indiacode.gov.in"
UA = {"User-Agent": "NyayApex-research/1.0 (bare acts for advocates)", "Accept": "application/json"}
PAUSE_S = 0.6

# catalogue "states" code -> India Code dc.identifier.state_name
STATE_NAMES = {"DL": "Delhi", "UP": "Uttar Pradesh", "HR": "Haryana", "UK": "Uttarakhand", "PB": "Punjab", "CH": "Chandigarh",
               "GJ": "Gujarat", "MP": "Madhya Pradesh", "MH": "Maharashtra", "GA": "Goa"}

# India Code title where it differs from the catalogue title (catalogue titles carry notes such as "(as applicable in ...)")
# Acts the catalogue lists for several States whose text India Code keeps as one Central record (imported from it)
CENTRAL_RECORD = {"BAACCA"}

# Repealed Acts India Code no longer lists as Acts: it keeps the last updated text as a PDF in its repealed-Acts records,
# with an Arrangement of Sections. Checked 17.12.2026: these are the updated texts (amendment footnotes, State amendments
# marked). The Code of Criminal Procedure record (1974-2.pdf) is the 1974 Gazette as enacted and the old labour Acts'
# records are Gazette scans as enacted - not used.
REPEALED_PDFS = {"IPC": "123456789/488475", "IEA": "123456789/488783", "EPFA": "123456789/620181"}

TITLE_OVERRIDES: dict[str, str] = {
    "BRA": "The Bombay Rents, Hotel and Lodging House Rates Control Act, 1947",
    "BLRC": "The Gujarat Land Revenue Code, 1879",
    "BPA": "The Gujarat Prohibition Act, 1949",
    "UKZA": "The Uttar Pradesh Zamindari Abolition and Land Reforms Act, 1950",
}


def _get(path: str) -> dict:
    req = urllib.request.Request(path if path.startswith("http") else API + path, headers=UA)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception:
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))
    raise RuntimeError("unreachable")


def _search(query: str, page: int = 0, size: int = 100) -> dict:
    q = urllib.parse.urlencode({"query": query, "dsoType": "ITEM", "size": size, "page": page})
    time.sleep(PAUSE_S)
    return _get(f"/discover/search/objects?{q}")["_embedded"]["searchResult"]


def _v(md: dict, key: str) -> str:
    vals = md.get(key) or []
    return vals[0]["value"] if vals else ""


def norm_title(t: str) -> str:
    t = re.sub(r"\(.*?\)", " ", t.lower()) if "as applicable" in t.lower() else t.lower()
    t = re.sub(r"\(\s*\d+\s+of\s+\d{4}\s*\)", " ", t)  # "... Act, 1973 (11 of 1973)"
    t = re.sub(r"^\s*the\s+", "", t)
    return " ".join(re.findall(r"[a-z0-9]+", t))


def html_to_text(h: str) -> str:
    h = re.sub(r"<br\s*/?>|</p>|</div>|<hr[^>]*>|</li>|</tr>", "\n", h or "", flags=re.I)
    h = re.sub(r"<sup>\s*(.*?)\s*</sup>", r"\1", h, flags=re.I | re.S)
    t = html.unescape(re.sub(r"<[^>]+>", "", h)).replace("\xa0", " ")
    lines = [" ".join(l.split()) for l in t.splitlines()]
    return "\n".join(l for l in lines if l).strip()


def find_act(title: str, state: str) -> tuple[dict | None, list[str]]:
    """India Code's Act record with this exact (normalised) title for this government, and near misses for the report."""
    want, seen = norm_title(title), []
    for page in range(3):
        sr = _search(f'dc.title:"{title}"', page=page)
        for o in sr["_embedded"]["objects"]:
            it = o["_embedded"]["indexableObject"]
            md = it["metadata"]
            if _v(md, "dc.identifier.collection") != "ACT":
                continue
            st = _v(md, "dc.identifier.state_name")
            if norm_title(_v(md, "dc.title")) == want and st.lower() == state.lower():
                return {"act_id": _v(md, "dc.identifier.act_id"), "handle": it.get("handle"), "title": _v(md, "dc.title"),
                        "act_number": _v(md, "dc.identifier.act_number"), "year": _v(md, "dc.date.act_year"),
                        "repealed": _v(md, "dc.identifier.repealed")}, seen
            seen.append(f"{_v(md, 'dc.title')} [{st}]")
        if page + 1 >= sr["page"]["totalPages"]:
            break
    return None, seen[:5]


def fetch_parts(act_id: str) -> tuple[list[dict], list[dict]]:
    """All SECTION and SCHEDULE records of one Act, in India Code's order."""
    sections, schedules, page = [], [], 0
    while True:
        sr = _search(f'dc.identifier.act_id:"{act_id}"', page=page)
        for o in sr["_embedded"]["objects"]:
            it = o["_embedded"]["indexableObject"]
            md = it["metadata"]
            if _v(md, "dc.identifier.act_id") != act_id:
                continue
            kind = _v(md, "dc.identifier.collection")
            try:
                order = float(_v(md, "dc.identifier.order_number") or 0)
            except ValueError:
                order = 0.0
            row = {"order": order, "number": _v(md, "dc.identifier.section_number"),
                   "title": _v(md, "dc.title"), "text": html_to_text(_v(md, "dc.identifier.section_page_note")),
                   "footnotes": html_to_text(_v(md, "dc.identifier.section_footnote")), "uuid": it["uuid"],
                   "handle": it.get("handle")}
            if kind == "SECTION":
                sections.append(row)
            elif kind == "SCHEDULE":
                schedules.append(row)
        page += 1
        if page >= sr["page"]["totalPages"]:
            break
    sections.sort(key=lambda r: (r["order"], r["number"]))
    schedules.sort(key=lambda r: r["order"])
    return sections, schedules


def clean_number(n: str) -> str:
    """'3A', '25-O' -> '25O', '1[2A' -> '2A'; empty if India Code gives no number."""
    n = re.sub(r"^\s*\d{1,2}\s*\[", "", n or "").strip().upper()
    n = re.sub(r"^(\d{1,4})\s*-\s*([A-Z]{1,3})$", r"\1\2", n)
    m = re.match(r"^(\d{1,4}[A-Z]{0,4})", n.replace(" ", ""))
    return m.group(1) if m else ""


def targets(catalogue: dict, only: list[str]) -> list[tuple[str, str, str]]:
    """(code, India Code title, government) for catalogue acts. Acts the catalogue lists for several States are skipped:
    each State has its own version and the library keeps one text per code."""
    out = []
    for code, info in catalogue.items():
        if only and code not in only:
            continue
        states = info.get("states") or []
        if info.get("area") == "state" and code in CENTRAL_RECORD:
            gov = "CENTRAL"
        elif info.get("area") == "state":
            if len(states) != 1:
                continue
            gov = STATE_NAMES.get(states[0])
            if not gov:
                continue
        else:
            gov = "CENTRAL"
        title = TITLE_OVERRIDES.get(code) or re.sub(r"\s*\((?:as applicable|as in force)[^)]*\)", "", info["title"])
        out.append((code, title, gov))
    return out


def schedule_pdf(item_uuid: str) -> bytes | None:
    """The PDF India Code files with a SCHEDULE record (bundle ORIGINAL), or None."""
    time.sleep(PAUSE_S)
    for bd in _get(f"/core/items/{item_uuid}/bundles")["_embedded"]["bundles"]:
        if bd["name"] != "ORIGINAL":
            continue
        time.sleep(PAUSE_S)
        for b in _get(bd["_links"]["bitstreams"]["href"])["_embedded"]["bitstreams"]:
            if b["name"].lower().endswith(".pdf"):
                req = urllib.request.Request(b["_links"]["content"]["href"], headers={"User-Agent": UA["User-Agent"]})
                with urllib.request.urlopen(req, timeout=120) as r:
                    data = r.read()
                return data if data.startswith(b"%PDF") else None
    return None


def limitation_articles(sc: dict) -> list[dict]:
    """The Limitation Act's Schedule as 137 Articles (services/limitation_schedule.py); [] if the PDF cannot be read in full."""
    from .services import limitation_schedule as L

    pdf = schedule_pdf(sc["uuid"])
    if not pdf:
        return []
    arts = L.parse(pdf)
    nums = {int(re.match(r"\d+", a["no"]).group()) for a in arts}
    if not set(range(1, 138)) <= nums or any(not r["period"] or not r["start"] for a in arts for r in a["rows"]):
        return []  # never half a Schedule: fall back to the link
    return L.library_rows(arts)


def build(code: str, title: str, gov: str) -> dict:
    act, near = find_act(title, gov)
    if not act and gov != "CENTRAL":  # a central Act listed for one State (Delhi Rent Control Act, Small Cause Courts Act)
        act, near2 = find_act(title, "CENTRAL")
        near = near or near2
    if not act:
        return {"code": code, "status": "not found", "title": title, "gov": gov, "near": near}
    sections, schedules = fetch_parts(act["act_id"])
    rows, seen, empty, dup = [], set(), 0, 0
    for s in sections:
        n = clean_number(s["number"])
        if not n or n in seen:
            dup += 1
            continue
        if not s["text"].strip():
            empty += 1
            continue
        seen.add(n)
        body = s["text"] + (f"\n\nFootnotes:\n{s['footnotes']}" if s["footnotes"] else "")
        rows.append({"number": n, "title": s["title"].rstrip(". ")[:400], "text": body, "sort": None})
    for i, sc in enumerate(schedules, start=1):
        if code == "LIM" and (arts := limitation_articles(sc)):  # the Schedule is the periods of limitation: keep it in full
            rows += arts
            continue
        n = f"SCH{i}" if len(schedules) > 1 else "SCH"
        text = sc["text"] or f"The text of this Schedule is on India Code: {SITE}/handle/{sc['handle']}"
        rows.append({"number": n, "title": sc["title"].title()[:400], "text": text, "sort": 900_000_000 + i})
    status = "ok"
    if not sections:
        status = "no sections on India Code"
    elif empty > 0.2 * len(sections):
        status = f"{empty} of {len(sections)} sections have no text on India Code"
    return {"code": code, "status": status, "act": act, "rows": rows, "sections": len(sections), "schedules": len(schedules),
            "empty": empty, "dup": dup}


def write(db, S, code: str, built: dict) -> int:
    from .models import Statute, StatuteSection

    act, rows = built["act"], built["rows"]
    st = db.query(Statute).filter(Statute.code == code).first() or Statute(code=code)
    st.title, st.act_no = S.CATALOGUE[code]["title"][:200], S.CATALOGUE[code]["act"].split(" · ")[0][:40]
    st.version = f"India Code updated text (amendments as shown there), fetched {date.today():%d.%m.%Y}"[:200]
    st.source_name = "India Code (Legislative Department, Ministry of Law and Justice)"
    st.source_url = f"{SITE}/handle/{act['handle']}" if act.get("handle") else SITE
    st.sha256 = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
    st.sections_count = len(rows)
    db.add(st)
    db.flush()
    db.query(StatuteSection).filter(StatuteSection.statute_id == st.id).delete()
    for r in rows:
        db.add(StatuteSection(statute_id=st.id, number=r["number"][:12], sort_key=r["sort"] or S.sort_key(r["number"]), title=r["title"],
                              text=r["text"], chapter=r.get("chapter", "")[:20], chapter_title=r.get("chapter_title", "")[:300],
                              page=0))
    db.commit()
    return len(rows)


def fetch_repealed(code: str, raw_dir, handle: str | None = None, name: str | None = None) -> bytes:
    """The PDF of a repealed Act's India Code record (REPEALED_PDFS), saved as raw/<CODE>.pdf for import_statutes
    (or of another record: handle, saved as raw/<name>)."""
    handle = handle or REPEALED_PDFS[code]
    objs = [o["_embedded"]["indexableObject"] for o in _search(f'handle:"{handle}"', size=5)["_embedded"]["objects"]]
    item = next(o for o in objs if o.get("handle") == handle)
    time.sleep(PAUSE_S)
    for bd in _get(f"/core/items/{item['uuid']}/bundles")["_embedded"]["bundles"]:
        if bd["name"] == "ORIGINAL":
            b = _get(bd["_links"]["bitstreams"]["href"])["_embedded"]["bitstreams"][0]
            req = urllib.request.Request(b["_links"]["content"]["href"], headers={**UA, "Accept": "application/pdf"})
            with urllib.request.urlopen(req, timeout=300) as r:
                data = r.read()
            if not data.startswith(b"%PDF"):
                raise RuntimeError(f"{code}: India Code did not return a PDF")
            raw_dir.mkdir(parents=True, exist_ok=True)
            (raw_dir / (name or f"{code}.pdf")).write_bytes(data)
            return data
    raise RuntimeError(f"{code}: no PDF on India Code record {handle}")


def import_constitution(dry_run: bool) -> None:
    """The Constitution from the Legislative Department's English edition India Code files (services/constitution.py).
    Saved as raw/COI-edition.pdf, not raw/COI.pdf, so import_statutes' general Act parser never picks it up."""
    from . import import_statutes as I
    from .services import constitution as C

    f = I.RAW / "COI-edition.pdf"
    data = f.read_bytes() if f.exists() else fetch_repealed("COI", I.RAW, handle=C.HANDLE, name=f.name)
    rows = C.parse(data)
    arts = [r for r in rows if r["sort"] is None]
    print(f"  COI: {len(arts)} articles, preamble {'yes' if any(r['number'] == 'PREAMBLE' for r in rows) else 'no'}, "
          f"{sum(r['number'].startswith('SCH') for r in rows)} schedules", flush=True)
    if not dry_run:
        I.prepare_database()
        db = I.SessionLocal()
        print(f"  COI: imported {C.write(db, rows)} parts", flush=True)
        db.close()


def import_repealed(only: list[str], dry_run: bool) -> None:
    from . import import_statutes as I
    from .services import statutes as S

    for code in [c for c in REPEALED_PDFS if not only or c in only]:
        f = I.RAW / f"{code}.pdf"
        data = f.read_bytes() if f.exists() else fetch_repealed(code, I.RAW)
        secs, dropped, missing = S.fit_to_arrangement(data, S.parse_act_pdf(data, smart=True))
        print(f"  {code}: {len(secs)} sections; left out (State amendments): {' '.join(dropped) or '-'}; "
              f"not found: {' '.join(missing) or '-'}", flush=True)
        if not dry_run:
            db = I.SessionLocal()
            I.prepare_database()
            I.import_act(db, code, f)
            for old, new in [*I.LABOUR_MAP, ("IEA", "BSA")]:
                if code in (old, new):
                    I.auto_map(db, old, new)
            db.close()


def main(argv: list[str]) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("codes", nargs="*", help="catalogue codes (default: every act not yet in the library)")
    p.add_argument("--dry-run", action="store_true", help="fetch and report; write nothing")
    p.add_argument("--force", action="store_true", help="re-import acts already in the library")
    p.add_argument("--repealed", action="store_true", help="import the repealed Acts in REPEALED_PDFS from their PDFs")
    p.add_argument("--constitution", action="store_true", help="import the Constitution of India, article by article")
    a = p.parse_args(argv)
    if a.constitution:
        return import_constitution(a.dry_run)
    if a.repealed:
        return import_repealed([c.upper() for c in a.codes], a.dry_run)

    from .services import statutes as S

    only = [c.upper() for c in a.codes]
    db = None
    have: set[str] = set()
    if not a.dry_run:
        from .db import SessionLocal, prepare_database
        from .models import Statute

        prepare_database()
        db = SessionLocal()
        have = {c for (c,) in db.query(Statute.code)}
    todo = [t for t in targets(S.CATALOGUE, only) if a.force or t[0] not in have]
    print(f"{len(todo)} acts to look up on India Code{' (dry run)' if a.dry_run else ''}", flush=True)
    imported = []
    for code, title, gov in todo:
        try:
            b = build(code, title, gov)
        except Exception as e:  # one act failing must not stop the rest
            print(f"  {code}: error - {str(e)[:150]}", flush=True)
            continue
        if b["status"] == "not found":
            print(f"  {code}: NOT FOUND as '{title}' [{gov}]" + (f" - near: {'; '.join(b['near'])}" if b["near"] else ""), flush=True)
            continue
        if b["status"] != "ok":
            print(f"  {code}: SKIPPED '{b['act']['title']}' - {b['status']}", flush=True)
            continue
        act = b["act"]
        note = f"{len(b['rows'])} parts ({b['sections']} sections, {b['schedules']} schedules), {b['empty']} empty dropped, {b['dup']} repeated" \
               + (" - REPEALED on India Code" if act["repealed"] == "true" else "")
        if a.dry_run:
            print(f"  {code}: would import '{act['title']}' (Act {act['act_number']} of {act['year']}): {note}", flush=True)
        else:
            n = write(db, S, code, b)
            imported.append(code)
            print(f"  {code}: imported {n} parts of '{act['title']}': {note}", flush=True)
    if db is not None and imported:
        from . import import_statutes as I

        for old, new in [*I.LABOUR_MAP, ("CRPC", "BNSS"), ("IEA", "BSA")]:
            if old in imported or new in imported:
                I.auto_map(db, old, new)
        db.close()
    print(f"done: {len(imported)} imported" if not a.dry_run else "dry run done", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
