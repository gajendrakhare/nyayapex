"""The Schedule of the Limitation Act, 1963 (periods of limitation), parsed from India Code's PDF into one record per Article.

- Article starts are found first (the number in the first column); every other table line then goes to the Article whose
  start is at or just above it (justified text in the third column sits a little above the Article number).
- Column bounds are measured on each page from the period cells ("Three years."), because the table shifts a few points
  from page to page; the centred headings are not used.
- An Article with several periods (Articles 60, 61 ...) is split into sub-rows, one per period cell, so each period stays
  next to its own description and starting point.
- The "IndiaCode" watermark, page numbers and the repeated table heading are dropped; page footnotes (amendments) are kept
  with the Articles on that page that carry an amendment mark such as 1[...].
"""
import re


import pymupdf

PERIOD = re.compile(r"^(?:\d\[)?(One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Eleven|Twelve|Fifteen|Twenty|Thirty|Sixty|Ninety)\b"
                    r".{0,20}(years?|days?|months?)\]?\.?$", re.I)
HEAD_WORDS = {"Description of suit", "Description of appeal", "Description of application", "Period of limitation",
              "Time from which period begins to run", "THE SCHEDULE", "(PERIODS OF LIMITATION)", "[See sections 2(j) and 3]"}
ART_START = re.compile(r"^(?:\d\[)?(\d{1,3}[A-Z]?)\.\s*(.*)$")
HEADING = re.compile(r"^((FIRST|SECOND|THIRD) DIVISION|PART\s+[IVXL]+\.?\s*[—-])")
PERIOD_HEAD = re.compile(r"^((?:\d\[)?(?:One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Eleven|Twelve|Fifteen|Twenty|Thirty|Sixty|Ninety)"
                         r"\b[^.]{0,20}?(?:years?|days?|months?)\]?\.)\s*(.*)$", re.I)
HEAD_TAILS = {"limitation", "suit", "appeal", "application", "begins to run", "period begins to run"}  # wrapped heading words
TOL = 3.0


def _lines(doc):
    out = []
    for pno, page in enumerate(doc):
        for b in page.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                spans = [s for s in l["spans"] if s["text"].strip()]
                if not spans:
                    continue
                text = " ".join("".join(s["text"] for s in l["spans"]).split())
                text = re.sub(r"\s*IndiaCode\s*", " ", text).strip()  # watermark
                if text:
                    out.append((pno, l["bbox"][1], l["bbox"][0], l["bbox"][2], max(s["size"] for s in spans), text))
    out.sort(key=lambda r: (r[0], round(r[1], 1), r[2]))
    return out


def parse(data: bytes) -> list[dict]:
    doc = pymupdf.open(stream=data, filetype="pdf")
    lines = _lines(doc)
    sizes = [round(l[4]) for l in lines]
    body = max(set(sizes), key=sizes.count)
    bounds, head_band = {}, {}
    for p in {l[0] for l in lines}:
        cells = [(x, x1) for pp, y, x, x1, s, t in lines if pp == p and PERIOD.match(t)]
        if cells:  # the third column may start before the widest period cell ends, so measure from the cells' left edge
            bounds[p] = (min(x for x, _ in cells) - 6, max(x for x, _ in cells) + 45)
        heads = [y for pp, y, x, x1, s, t in lines if pp == p and t.startswith(("Description of", "Period of", "Time from which"))]
        if heads:
            head_band[p] = (min(heads) - 2, max(heads) + 12)
    g1 = sorted(b[0] for b in bounds.values())[len(bounds) // 2]
    g2 = sorted(b[1] for b in bounds.values())[len(bounds) // 2]
    col = lambda p, x: 0 if x < bounds.get(p, (g1, g2))[0] else 1 if x < bounds.get(p, (g1, g2))[1] else 2
    # a lone heading word ("limitation") is dropped only next to that page's table heading: in justified text a single
    # word such as "suit" can sit on a line of its own and must stay
    junk = lambda p, y, t: (re.fullmatch(r"\d{1,3}", t) or t in HEAD_WORDS
                            or (t.lower() in HEAD_TAILS and p in head_band and y <= head_band[p][1] + 20)
                            or (p in head_band and head_band[p][0] <= y <= head_band[p][1] and not ART_START.match(t)))

    arts, footnotes = [], {}
    division = part = part_title = ""
    for i, (p, y, x0, x1, size, t) in enumerate(lines):
        if junk(p, y, t):
            continue
        if size < body - 1.2:
            footnotes.setdefault(p, []).append(t)
            continue
        if m := re.match(r"^(FIRST|SECOND|THIRD) DIVISION\s*[—-]+\s*(.+)$", t):
            division, part, part_title = f"{m.group(1).title()} Division - {m.group(2).title()}", "", ""
            continue
        if m := re.match(r"^PART\s+([IVXL]+)\.?\s*[—-]+\s*(.+)$", t):
            part, part_title = m.group(1), m.group(2).title()
            continue
        m = ART_START.match(t)
        if m and col(p, x0) == 0:
            n = int(re.match(r"\d+", m.group(1)).group())
            if not arts or n == int(re.match(r"\d+", arts[-1]["no"]).group()) + 1:
                arts.append({"no": m.group(1), "page": p, "y": y, "line": i, "division": division, "part": part,
                             "part_title": part_title, "items": [(p, y, 0, m.group(2))] if m.group(2) else []})
    starts = {a["line"] for a in arts}
    for i, (p, y, x0, x1, size, t) in enumerate(lines):
        if i in starts or junk(p, y, t) or size < body - 1.2 or HEADING.match(t):
            continue
        owner = None
        for a in arts:
            if (a["page"], a["y"] - TOL) <= (p, y):
                owner = a
            else:
                break
        if owner is not None:
            c = col(p, x0)
            # one PDF line can run from the period cell into the next column: "One year. When the purchaser ..."
            if c == 1 and (m := PERIOD_HEAD.match(t)) and m.group(2).strip():
                owner["items"].append((p, y, 1, m.group(1)))
                owner["items"].append((p, y, 2, m.group(2).strip()))
            else:
                owner["items"].append((p, y, c, t))

    out = []
    for a in arts:
        items = sorted(a["items"], key=lambda r: (r[0], r[1]))
        pcells = [(p, y) for p, y, c, t in items if c == 1 and PERIOD.match(t)]
        join = lambda ts: re.sub(r"\s+([,.;:])", r"\1", " ".join(ts)).strip()
        if len(pcells) <= 1:
            parts = [join([t for _, _, c, t in items if c == k]) for k in range(3)]
            rows = [{"description": parts[0], "period": parts[1], "start": parts[2]}]
            intro = ""
        else:  # sub-rows: each period cell opens a row; description lines above the first one are the Article's opening words
            first = pcells[0]
            intro = join([t for p, y, c, t in items if c == 0 and (p, y) < (first[0], first[1] - TOL)])
            rows, carry = [], []
            for j, (pp, py) in enumerate(pcells):
                nxt = pcells[j + 1] if j + 1 < len(pcells) else (10**6, 0)
                seg = [(p, y, c, t) for p, y, c, t in items if (pp, py - TOL) <= (p, y) < (nxt[0], nxt[1] - TOL)]
                desc = [t for p, y, c, t in seg if c == 0]
                # a description line printed on its own below the row and ending in a dash ("(b) by the ward's legal
                # representative—") introduces the next rows: it belongs to them, not to this row's period
                lead = [t for p, y, c, t in seg if c == 0 and y > py + TOL and re.search(r"[—–-]\s*$", t)]
                text = join(carry + desc)
                nxt_carry = []
                if lead and j + 1 < len(pcells):
                    at = text.find(lead[0])
                    # cut at the clause marker that opens the introducing words: "(a) ...; (b) by the ward's legal representative—"
                    marks = [m.start() for m in re.finditer(r"\((?:[a-z]|[ivx]{1,4})\)", text[:at])]
                    cut = marks[-1] if len(marks) > 1 else at
                    text, nxt_carry = text[:cut].strip(), [text[cut:].strip()]
                rows.append({"description": text, "period": join([t for p, y, c, t in seg if c == 1]),
                             "start": join([t for p, y, c, t in seg if c == 2])})
                carry = nxt_carry
        text_all = intro + " ".join(r["description"] + r["period"] + r["start"] for r in rows)
        fn = [f for f in footnotes.get(a["page"], []) if re.search(r"\d\[", text_all)]
        out.append({"no": a["no"], "division": a["division"], "part": a["part"], "part_title": a["part_title"],
                    "intro": intro, "rows": rows, "footnotes": fn})
    return out


def as_text(a: dict) -> str:
    """The Article as the library shows it."""
    if len(a["rows"]) == 1 and not a["intro"]:
        r = a["rows"][0]
        body = f"Description: {r['description']}\nPeriod of limitation: {r['period']}\nTime from which period begins to run: {r['start']}"
    else:
        body = (a["intro"] + "\n" if a["intro"] else "") + "\n".join(
            f"{r['description']}\n    Period of limitation: {r['period']}\n    Time from which period begins to run: {r['start']}"
            for r in a["rows"])
    if a["footnotes"]:
        body += "\n\nFootnotes:\n" + "\n".join(a["footnotes"])
    return body


def library_rows(arts: list[dict]) -> list[dict]:
    """Articles as bare-act rows: number ART1..ART137 after the sections, grouped by Division / Part as the chapter."""
    rows = []
    for a in arts:
        n = int(re.match(r"\d+", a["no"]).group())
        first = a["intro"] or a["rows"][0]["description"]
        head = re.sub(r"\s*\d\[|\]", "", first).rstrip(",;:—- ")
        part = f" - Part {a['part']} {a['part_title']}" if a["part"] else ""
        rows.append({"number": f"ART{a['no']}", "title": f"Article {a['no']}: {head}"[:400], "text": as_text(a),
                     "sort": 800_000_000 + n * 10 + (1 if a["no"][-1:].isalpha() else 0),
                     "chapter": "Schedule", "chapter_title": f"{a['division']}{part}"[:300]})
    return rows
