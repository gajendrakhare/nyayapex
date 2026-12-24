"""The Constitution of India, article by article, from the Legislative Department's English edition on India Code.

India Code has no article-by-article record of the Constitution (only State copies), but it files the Legislative
Department's updated English edition as a PDF ("The Constitution of India in English 2026", handle 123456789/618394,
"As on 10th September, 2026"). This reads that PDF:

  - each page loses its running head ("11 / THE CONSTITUTION OF INDIA / (Part III.-Fundamental Rights)") and its
    amendment footnotes (the block under the text: "1. Ins. by the Constitution (...) Act, ..."); the markers in the text
    ("2[21A. ...]", "3***") stay, as printed;
  - an Article starts at a line "21. Protection of life and personal liberty.-", also after an amendment marker
    ("2[226. Power of High Courts ..."); numbers must rise, so a stray "2." in the text is never taken for Article 2;
  - PART and CHAPTER headings give each Article its Part; the Preamble and the twelve Schedules are kept too.
"""

from __future__ import annotations

import re

import pymupdf

from . import statutes as S

HANDLE = "123456789/618394"
EDITION = "Legislative Department edition as on 10.09.2026 (amendments up to the 106th, 2023), from India Code"

HEAD_LINE = re.compile(r"^(?:\d{1,3}|\([ivxlc]+\)|THE CONSTITUTION OF INDIA|\((?:Part|Sch|Seventh|First|Second|Third|Fourth|Fifth|"
                       r"Sixth|Eighth|Ninth|Tenth|Eleventh|Twelfth|Appendix)[^)]*\)?)$", re.I)
FOOTNOTE_START = re.compile(r"^\d{1,2}\.\s*(?:Ins\.|Subs\.|Rep\.|Omitted|Added|Am\.|Arts?\.?\s|Cls?\.|Sub-cl|The\s|Certain|Now\s|"
                            r"Vide|Renumbered|Re-numbered|Inserted|Substituted|See\s|Proviso|Expl|Earlier|Original|Under\s|Ss?\.\s|"
                            r"Words|Part|Entry|Entries|Item|Para|By\s|In\s|For\s|Sch)", re.I)
FOOTNOTE_HINT = re.compile(r"Amendment\)\s*Act|ibid|w\.e\.f|Order,\s*\d{4}|Reorgani[sz]ation", re.I)
# the heading may wrap over several lines (justified text puts single words on a line: "116. Votes\non\naccount,...") and
# an amendment marker may sit before the number ("2[226.", "\uf02a\uf02a1[370.") or after it ("368.\n1[Power of ...")
ARTICLE = re.compile(r"^(?:[\uf000-\uf0ff]+|\d{1,2}\s?\[|\*+\s*|\[)*(?P<n>\d{1,3}[A-Z]{0,3})\.\s*(?:\d{1,2}\s?\[)?\[?"
                     r"(?P<t>[A-Z](?:[^—–―\n]|\n(?!\(|\d{1,3}[A-Z]{0,3}\.\s)){1,320}?)\.?\]?\s*[—–―]{1,2}", re.M)
PART_HEAD = re.compile(r"(?m)^(?:\d{1,2}\s?\[)?PART\s+([IVXL]+[A-Z]{0,2})\s*$")
MARKS = re.compile(r"\d{1,2}\s?\[|\]|\d*\*+")
PART = re.compile(r"^\s*PART\s+([IVXL]+[A-Z]{0,2})\s*$")
CHAPTER = re.compile(r"^\s*CHAPTER\s+([IVXL]+[A-Z]?)\.?\s*[—–-]*\s*(.*)$")
ORDINAL = ["FIRST", "SECOND", "THIRD", "FOURTH", "FIFTH", "SIXTH", "SEVENTH", "EIGHTH", "NINTH", "TENTH", "ELEVENTH", "TWELFTH"]
APPENDIX = re.compile(r"^\s*APPENDIX\s+I\b")


def body_lines(page_text: str) -> list[str]:
    """One page's text lines without the running head, the footnotes and the India Code watermark."""
    lines = [l.rstrip() for l in page_text.splitlines() if l.strip() != "IndiaCode"]
    i = 0
    while i < len(lines) and (not lines[i].strip() or HEAD_LINE.match(lines[i].strip())) and i < 6:
        i += 1
    lines = lines[i:]
    for j in range(1, len(lines)):
        if not lines[j - 1].strip() and FOOTNOTE_START.match(lines[j].strip()) and FOOTNOTE_HINT.search(" ".join(lines[j:])):
            lines = lines[:j]
            break
    return [l.strip() for l in lines if l.strip()]


def _clean(text: str) -> str:
    text = re.sub(r"-\n(?=[a-z])", "", text)  # words broken at a line end
    text = re.sub(r"\n(?!\(\w{1,5}\)|\d{1,2}\[\(|Provided|Explanation)", " ", text)  # re-flow, keep clause breaks
    return re.sub(r"[ \t]+", " ", text).strip()


def parse(data: bytes) -> list[dict]:
    doc = pymupdf.open(stream=data, filetype="pdf")
    pages = [p.get_text() for p in doc]
    start = next(i for i, t in enumerate(pages) if "1. Name and territory of the Union.—" in t)
    pre = next((i for i in range(start, max(start - 4, 0), -1) if "PREAMBLE" in pages[i]), None)
    lines: list[str] = []
    for i in range(pre if pre is not None else start, len(pages)):
        lines += body_lines(pages[i])
    text = "\n".join(lines)

    rows: list[dict] = []
    first = text.find("1. Name and territory of the Union.—")
    if "PREAMBLE" in text[:first]:
        p = text[text.find("PREAMBLE") + len("PREAMBLE"):first]
        p = re.sub(r"\n\s*PART\s+I\s*\n.*$", "", p, flags=re.S)
        rows.append({"number": "PREAMBLE", "title": "Preamble", "text": _clean(p), "sort": 0, "chapter": "", "chapter_title": ""})

    sch_at = next((m.start() for m in re.finditer(r"(?m)^(?:\d{1,2}\s?\[)?(?:THE\s+)?FIRST SCHEDULE\s*$", text) if m.start() > first), len(text))
    arts_text = text[:sch_at]
    starts, last = [], -1
    for m in ARTICLE.finditer(arts_text, first):
        k = S.sort_key(m["n"])
        if k <= last or k - last > 60_000:  # numbers rise: a stray "2." in the text is not Article 2
            continue
        starts.append(m)
        last = k

    heads = []
    for h in PART_HEAD.finditer(arts_text):
        words = []  # the title is the run of capitalised lines after "PART IXB" (a stray line such as "India." is skipped)
        for line in arts_text[h.end():].lstrip("\n").split("\n")[:4]:
            plain = MARKS.sub("", line).strip()
            if plain.upper().startswith("CHAPTER") or re.match(r"\d", plain):  # the Part's first Chapter or Article
                break
            letters = [c for c in plain if c.isalpha()]
            if letters and sum(c.isupper() for c in letters) / len(letters) > 0.8:
                words.append(plain)
            elif words:
                break
        heads.append((h.start(), h[1], " ".join(words).title()))
    part, part_title = "", ""
    for idx, m in enumerate(starts):
        end = starts[idx + 1].start() if idx + 1 < len(starts) else len(arts_text)
        for pos, num, ttl in heads:
            if pos < m.start():
                part, part_title = num, ttl
        body = arts_text[m.end():end]
        # drop the Part / Chapter headings and sub-headings ("Right to Equality") that sit before the next Article
        tail = body.rstrip().split("\n")
        while len(tail) > 1 and (PART.match(tail[-1]) or CHAPTER.match(tail[-1]) or
                                 (len(tail[-1]) < 90 and not re.search(r"[.:;,\]—]$", tail[-1]) and not tail[-1].startswith("("))):
            tail.pop()
        title = " ".join(m["t"].split()).strip(" .[]")
        rows.append({"number": m["n"], "title": title[:400], "text": _clean("\n".join(tail)), "sort": None,
                     "chapter": f"Part {part}"[:20] if part else "", "chapter_title": part_title[:300]})

    sch_text = text[sch_at:]
    if (a := APPENDIX.search(sch_text)) is not None:
        sch_text = sch_text[:a.start()]
    # each Schedule's heading is a line of its own, found in order: the Ninth Schedule reprints other Acts, whose own
    # "THE FIRST SCHEDULE" must not be taken for the Constitution's
    found, pos = [], 0
    for n, word in enumerate(ORDINAL, start=1):
        m = re.compile(rf"(?m)^(?:\d{{1,2}}\s?\[)?(?:THE\s+)?{word}\s+SCHEDULE\s*$").search(sch_text, pos)
        if m:
            found.append((n, word, m))
            pos = m.end()
    for idx, (n, word, m) in enumerate(found):
        end = found[idx + 1][2].start() if idx + 1 < len(found) else len(sch_text)
        rows.append({"number": f"SCH{n}", "title": f"{word.title()} Schedule", "text": _clean(sch_text[m.end():end]),
                     "sort": 900_000_000 + n, "chapter": "Schedules", "chapter_title": "Schedules"})
    return rows


def write(db, rows: list[dict]) -> int:
    import hashlib
    import json

    from ..models import Statute, StatuteSection

    st = db.query(Statute).filter(Statute.code == "COI").first() or Statute(code="COI")
    st.title, st.act_no = S.CATALOGUE["COI"]["title"], ""
    st.version = EDITION[:200]
    st.source_name = "Legislative Department, Ministry of Law and Justice (via India Code)"
    st.source_url = f"https://indiacode.gov.in/handle/{HANDLE}"
    st.sha256 = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
    st.sections_count = len(rows)
    db.add(st)
    db.flush()
    db.query(StatuteSection).filter(StatuteSection.statute_id == st.id).delete()
    for r in rows:
        db.add(StatuteSection(statute_id=st.id, number=r["number"][:12], sort_key=r["sort"] if r["sort"] is not None else S.sort_key(r["number"]),
                              title=r["title"], text=r["text"], chapter=r["chapter"][:20], chapter_title=r["chapter_title"][:300], page=0))
    db.commit()
    return len(rows)
