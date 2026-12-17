"""Bare-act library: statute text section by section, old<->new criminal-law mapping, and statute references found
in case papers. Pure Python, zero tokens - the law is shown verbatim, never written by AI.

Sources (official only):
- Acts as published in the Gazette of India / India Code PDFs -> parse_act_pdf()
- IPC <-> BNS correspondence: tables in the BPR&D (Ministry of Home Affairs) "Handbook on the Bharatiya Nyaya Sanhita,
  2023" -> parse_bprd_bns_tables()
- CrPC <-> BNSS, IEA <-> BSA: matched by text similarity once both texts are imported (flagged as auto, to verify).
"""

import re
from dataclasses import dataclass, field
from datetime import date
from difflib import SequenceMatcher

import pymupdf

NEW_CRIMINAL_LAWS_FROM = date(2024, 7, 1)  # BNS / BNSS / BSA in force; IPC / CrPC / IEA repealed (with savings)
LABOUR_CODES_FROM = date(2025, 11, 21)  # the four Labour Codes in force; 29 central labour laws repealed (with savings)

# code -> (title, act no., kind, replaced_by / replaces)
CATALOGUE = {
    "COI": {"title": "The Constitution of India", "act": "", "unit": "Article", "unit_short": "Art."},
    "BNS": {"title": "The Bharatiya Nyaya Sanhita, 2023", "act": "Act 45 of 2023", "unit": "Section", "unit_short": "S.",
            "replaces": "IPC", "in_force_from": NEW_CRIMINAL_LAWS_FROM},
    "BNSS": {"title": "The Bharatiya Nagarik Suraksha Sanhita, 2023", "act": "Act 46 of 2023", "unit": "Section", "unit_short": "S.",
             "replaces": "CRPC", "in_force_from": NEW_CRIMINAL_LAWS_FROM},
    "BSA": {"title": "The Bharatiya Sakshya Adhiniyam, 2023", "act": "Act 47 of 2023", "unit": "Section", "unit_short": "S.",
            "replaces": "IEA", "in_force_from": NEW_CRIMINAL_LAWS_FROM},
    "IPC": {"title": "The Indian Penal Code, 1860", "act": "Act 45 of 1860", "unit": "Section", "unit_short": "S.",
            "replaced_by": "BNS", "repealed_from": NEW_CRIMINAL_LAWS_FROM},
    "CRPC": {"title": "The Code of Criminal Procedure, 1973", "act": "Act 2 of 1974", "unit": "Section", "unit_short": "S.",
             "replaced_by": "BNSS", "repealed_from": NEW_CRIMINAL_LAWS_FROM},
    "IEA": {"title": "The Indian Evidence Act, 1872", "act": "Act 1 of 1872", "unit": "Section", "unit_short": "S.",
            "replaced_by": "BSA", "repealed_from": NEW_CRIMINAL_LAWS_FROM},
}

# Labour and employment law. The four Codes replace 29 central laws from 21.11.2025 (each Code's repeal and savings
# section). "codes_into" names the Code an old Act went into; it is not "replaced_by", which is section-level criminal-law
# machinery (applicable_code) and is shown by the frontend with a fixed label map.
_L = {"unit": "Section", "unit_short": "S.", "area": "labour"}
LABOUR_CODES = {
    "COW": {**_L, "title": "The Code on Wages, 2019", "act": "Act 29 of 2019", "in_force_from": LABOUR_CODES_FROM},
    "IRC": {**_L, "title": "The Industrial Relations Code, 2020", "act": "Act 35 of 2020", "in_force_from": LABOUR_CODES_FROM},
    "SSC": {**_L, "title": "The Code on Social Security, 2020", "act": "Act 36 of 2020", "in_force_from": LABOUR_CODES_FROM},
    "OSHC": {**_L, "title": "The Occupational Safety, Health and Working Conditions Code, 2020", "act": "Act 37 of 2020",
             "in_force_from": LABOUR_CODES_FROM},
}
_OLD = lambda title, act, into: {**_L, "title": title, "act": f"{act} · repealed 21.11.2025, now {into}", "codes_into": into,
                                  "repealed_from": LABOUR_CODES_FROM}
LABOUR_ACTS = {
    "IDA": _OLD("The Industrial Disputes Act, 1947", "Act 14 of 1947", "IRC"),
    "TUA": _OLD("The Trade Unions Act, 1926", "Act 16 of 1926", "IRC"),
    "IESOA": _OLD("The Industrial Employment (Standing Orders) Act, 1946", "Act 20 of 1946", "IRC"),
    "MWA": _OLD("The Minimum Wages Act, 1948", "Act 11 of 1948", "COW"),
    "PWA": _OLD("The Payment of Wages Act, 1936", "Act 4 of 1936", "COW"),
    "PBA": _OLD("The Payment of Bonus Act, 1965", "Act 21 of 1965", "COW"),
    "ERA": _OLD("The Equal Remuneration Act, 1976", "Act 25 of 1976", "COW"),
    "EPFA": _OLD("The Employees' Provident Funds and Miscellaneous Provisions Act, 1952", "Act 19 of 1952", "SSC"),
    "ESIA": _OLD("The Employees' State Insurance Act, 1948", "Act 34 of 1948", "SSC"),
    "PGA": _OLD("The Payment of Gratuity Act, 1972", "Act 39 of 1972", "SSC"),
    "ECA": _OLD("The Employee's Compensation Act, 1923", "Act 8 of 1923", "SSC"),
    "MBA": _OLD("The Maternity Benefit Act, 1961", "Act 53 of 1961", "SSC"),
    "FA": _OLD("The Factories Act, 1948", "Act 63 of 1948", "OSHC"),
    "CLRA": _OLD("The Contract Labour (Regulation and Abolition) Act, 1970", "Act 37 of 1970", "OSHC"),
    # not repealed by the Codes
    "POSH": {**_L, "title": "The Sexual Harassment of Women at Workplace (Prevention, Prohibition and Redressal) Act, 2013",
             "act": "Act 14 of 2013"},
}
CATALOGUE.update(LABOUR_CODES)
CATALOGUE.update(LABOUR_ACTS)

# District-court practice: civil, family and special criminal Acts. "area" groups them on /law; an Act without text in
# the library is listed with "add PDF" (the official text-layer PDF must be supplied - scanned copies are not OCR'd,
# because bare-act text has to be verbatim).
_A = lambda area, title, act, **kw: {"unit": "Section", "unit_short": "S.", "area": area, "title": title, "act": act, **kw}
DISTRICT_ACTS = {
    "CPC": _A("civil", "The Code of Civil Procedure, 1908", "Act 5 of 1908", label="CPC"),
    "CPCO": _A("civil", "The Code of Civil Procedure, 1908 - First Schedule (Orders and Rules)", "Act 5 of 1908",
               unit="Rule", unit_short="", label="CPC", source_of="CPC"),
    "LIM": _A("civil", "The Limitation Act, 1963", "Act 36 of 1963", label="Limitation Act"),
    "ICA": _A("civil", "The Indian Contract Act, 1872", "Act 9 of 1872", label="Contract Act"),
    "TPA": _A("civil", "The Transfer of Property Act, 1882", "Act 4 of 1882", label="TPA"),
    "SRA": _A("civil", "The Specific Relief Act, 1963", "Act 47 of 1963", label="Specific Relief Act"),
    "EASA": _A("civil", "The Indian Easements Act, 1882", "Act 5 of 1882", label="Easements Act"),
    "REGA": _A("civil", "The Registration Act, 1908", "Act 16 of 1908", label="Registration Act"),
    "STA": _A("civil", "The Indian Stamp Act, 1899", "Act 2 of 1899", label="Stamp Act"),
    "CFA": _A("civil", "The Court-fees Act, 1870", "Act 7 of 1870", label="Court-fees Act"),
    "SVA": _A("civil", "The Suits Valuation Act, 1887", "Act 7 of 1887", label="Suits Valuation Act"),
    "SOGA": _A("civil", "The Sale of Goods Act, 1930", "Act 3 of 1930", label="Sale of Goods Act"),
    "IPA": _A("civil", "The Indian Partnership Act, 1932", "Act 9 of 1932", label="Partnership Act"),
    "ARBA": _A("civil", "The Arbitration and Conciliation Act, 1996", "Act 26 of 1996", label="Arbitration Act"),
    "COMCA": _A("civil", "The Commercial Courts Act, 2015", "Act 4 of 2016", label="Commercial Courts Act"),
    "CPA": _A("civil", "The Consumer Protection Act, 2019", "Act 35 of 2019", label="Consumer Protection Act"),
    "MVA": _A("civil", "The Motor Vehicles Act, 1988", "Act 59 of 1988", label="MV Act"),
    "GCA": _A("civil", "The General Clauses Act, 1897", "Act 10 of 1897", label="General Clauses Act"),
    "NIA": _A("criminal", "The Negotiable Instruments Act, 1881", "Act 26 of 1881", label="NI Act"),
    "PWDVA": _A("family", "The Protection of Women from Domestic Violence Act, 2005", "Act 43 of 2005", label="DV Act"),
    "HMA": _A("family", "The Hindu Marriage Act, 1955", "Act 25 of 1955", label="HMA"),
    "SMA": _A("family", "The Special Marriage Act, 1954", "Act 43 of 1954", label="Special Marriage Act"),
    "HSA": _A("family", "The Hindu Succession Act, 1956", "Act 30 of 1956", label="Hindu Succession Act"),
    "HAMA": _A("family", "The Hindu Adoptions and Maintenance Act, 1956", "Act 78 of 1956", label="HAMA"),
    "HMGA": _A("family", "The Hindu Minority and Guardianship Act, 1956", "Act 32 of 1956", label="HMGA"),
    "GWA": _A("family", "The Guardians and Wards Act, 1890", "Act 8 of 1890", label="Guardians and Wards Act"),
    "ISUA": _A("family", "The Indian Succession Act, 1925", "Act 39 of 1925", label="Succession Act"),
    "FCTA": _A("family", "The Family Courts Act, 1984", "Act 66 of 1984", label="Family Courts Act"),
    "DPA": _A("family", "The Dowry Prohibition Act, 1961", "Act 28 of 1961", label="Dowry Prohibition Act"),
    "MWPSC": _A("family", "The Maintenance and Welfare of Parents and Senior Citizens Act, 2007", "Act 56 of 2007",
                label="Senior Citizens Act"),
    "POCSO": _A("criminal", "The Protection of Children from Sexual Offences Act, 2012", "Act 32 of 2012", label="POCSO"),
    "NDPS": _A("criminal", "The Narcotic Drugs and Psychotropic Substances Act, 1985", "Act 61 of 1985", label="NDPS Act"),
    "JJA": _A("criminal", "The Juvenile Justice (Care and Protection of Children) Act, 2015", "Act 2 of 2016", label="JJ Act"),
    "POBA": _A("criminal", "The Probation of Offenders Act, 1958", "Act 20 of 1958", label="Probation of Offenders Act"),
}
CATALOGUE.update(DISTRICT_ACTS)

# State laws for district practice ("states": where they apply; see services/state_practice.py)
_S = lambda states, title, act, label: _A("state", title, act, label=label, states=states)
STATE_ACTS = {
    "DRCA": _S(["DL"], "The Delhi Rent Control Act, 1958", "Act 59 of 1958", "Delhi Rent Control Act"),
    "DHCA": _S(["DL"], "The Delhi High Court Act, 1966", "Act 26 of 1966", "Delhi High Court Act"),
    "PCA": _S(["DL", "HR", "PB", "CH"], "The Punjab Courts Act, 1918", "Punjab Act 6 of 1918", "Punjab Courts Act"),
    "UPRT": _S(["UP"], "The Uttar Pradesh Regulation of Urban Premises Tenancy Act, 2021", "U.P. Act 16 of 2021", "UP Tenancy Act"),
    "UPUB": _S(["UP", "UK"], "The U.P. Urban Buildings (Regulation of Letting, Rent and Eviction) Act, 1972", "U.P. Act 13 of 1972",
               "UP Act 13 of 1972"),
    "UPRC": _S(["UP"], "The Uttar Pradesh Revenue Code, 2006", "U.P. Act 8 of 2012", "UP Revenue Code"),
    "BAACCA": _S(["UP", "UK"], "The Bengal, Agra and Assam Civil Courts Act, 1887", "Act 12 of 1887", "Civil Courts Act, 1887"),
    "PSCCA": _S(["UP"], "The Provincial Small Cause Courts Act, 1887", "Act 9 of 1887", "Small Cause Courts Act"),
    "HRRA": _S(["HR"], "The Haryana Urban (Control of Rent and Eviction) Act, 1973", "Haryana Act 11 of 1973", "Haryana Rent Act"),
    "PLRA": _S(["HR", "PB"], "The Punjab Land Revenue Act, 1887", "Punjab Act 17 of 1887", "Punjab Land Revenue Act"),
    "PPA": _S(["HR", "PB"], "The Punjab Pre-emption Act, 1913", "Punjab Act 1 of 1913", "Pre-emption Act"),
    "EPURRA": _S(["PB", "CH"], "The East Punjab Urban Rent Restriction Act, 1949", "East Punjab Act 3 of 1949", "East Punjab Rent Act"),
    "BRA": _S(["GJ"], "The Bombay Rents, Hotel and Lodging House Rates Control Act, 1947 (as applicable in Gujarat)", "Bombay Act 57 of 1947",
              "Bombay Rent Act"),
    "BLRC": _S(["GJ"], "The Gujarat Land Revenue Code, 1879 (Bombay Land Revenue Code)", "Bombay Act 5 of 1879", "Land Revenue Code"),
    "BPA": _S(["GJ"], "The Gujarat Prohibition Act, 1949 (Bombay Prohibition Act)", "Bombay Act 25 of 1949", "Prohibition Act"),
    "MPLRC": _S(["MP"], "The Madhya Pradesh Land Revenue Code, 1959", "M.P. Act 20 of 1959", "MP Land Revenue Code"),
    "MRCA": _S(["MH"], "The Maharashtra Rent Control Act, 1999", "Mah. Act 18 of 2000", "Maharashtra Rent Act"),
    "MLRC": _S(["MH"], "The Maharashtra Land Revenue Code, 1966", "Mah. Act 41 of 1966", "Maharashtra Land Revenue Code"),
    "MCOCA": _S(["MH"], "The Maharashtra Control of Organised Crime Act, 1999", "Mah. Act 30 of 1999", "MCOCA"),
    "UKZA": _S(["UK"], "The U.P. Zamindari Abolition and Land Reforms Act, 1950 (as applicable in Uttarakhand)", "U.P. Act 1 of 1951",
               "ZA & LR Act"),
}
CATALOGUE.update(STATE_ACTS)
for _c in ("BNS", "BNSS", "BSA", "IPC", "CRPC", "IEA"):
    CATALOGUE[_c]["area"] = "criminal"
CATALOGUE["COI"]["area"] = "constitution"


def sort_key(number: str) -> int:
    """'103' -> 103000, '120B' -> 120002, '21A' -> 21001: keeps 120A/120B between 120 and 121."""
    m = re.match(r"(\d+)([A-Z]*)", number.upper())
    if not m:
        return 10**9
    letters = sum((ord(c) - 64) * 27 ** i for i, c in enumerate(reversed(m[2])))
    return int(m[1]) * 1000 + letters


def base_number(ref: str) -> str:
    """'318(4)' -> '318', '137(1)(a).' -> '137', '120-B' -> '120B'."""
    m = re.match(r"\s*(\d+)\s*-?\s*([A-Z]{0,3})", ref.upper())
    return f"{m[1]}{m[2]}" if m else ref.strip()


# ---------------------------------------------------------------- Act PDF -> sections

@dataclass
class Section:
    number: str
    title: str = ""
    lines: list[str] = field(default_factory=list)
    chapter: str = ""
    chapter_title: str = ""
    page: int = 0

    @property
    def text(self) -> str:
        out = re.sub(r"[ \t]+", " ", "\n".join(self.lines)).strip()
        return re.sub(r"(\w)-\n(\w)", r"\1\2", out)


SECTION_START = re.compile(r"^(\d{1,3}[A-Z]{0,3})\.\s*(?=[(A-Z“\"‘'])(.*)$")
INLINE_TITLE = re.compile(r"^(.{3,200}?)\.\s*[—–―-]{1,2}\s*(.*)$")  # India Code style: "302. Punishment for murder.—Whoever ..."
CHAPTER = re.compile(r"^CHAPTER\s+([IVXLC]+[A-Z]?)\b\.?\s*(.*)$")
STOP = re.compile(r"^(THE\s+(FIRST\s+)?SCHEDULE|FIRST SCHEDULE|THE SCHEDULE|STATEMENT OF OBJECTS)\b")


AMEND_MARK = re.compile(r"^(?:\d{1,2}\s?\[|\*+\s*\[?)+(?=\s*(?:\d{1,3}[A-Z]{0,3}\.|CHAPTER))")
FOOTNOTE_LINE = re.compile(r"^\d{1,2}\.\s*(?:Subs\.|Ins\.|Rep\.|Omitted|The words?|Added|Cl\.|Certain words|Now see|Vide|"
                           r"Renumbered|Re-numbered|Am\.|Inserted|Substituted|Section \d+\w* (?:was|re)|See )", re.I)
RUNNING_HEAD = re.compile(r"^(?:\d{1,3}|\[?Sec\.?\s*\d\]?.*GAZETTE.*|.*THE GAZETTE OF INDIA.*|\d{1,3}\s+THE GAZETTE.*)$", re.I)


def _lines(doc: pymupdf.Document, smart: bool = False):
    """(page, x, y, size, bold, text) for every text line, header/footer bands removed.
    smart=False drops everything in the top 72 / bottom 40 points (Gazette layout of the criminal codes).
    smart=True drops only lines that are page numbers or running heads, wherever they are: India Code PDFs print
    the first line of a section inside the top band."""
    for pno, page in enumerate(doc):
        h = page.rect.height
        for b in page.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                spans = [s for s in l["spans"] if s["text"].strip()]
                if not spans:
                    continue
                text = " ".join("".join(s["text"] for s in l["spans"]).split())
                x, y = l["bbox"][0], l["bbox"][1]
                if smart:
                    if RUNNING_HEAD.match(text):
                        continue
                    text = re.sub(r"^(\d{1,3}[A-Z]{0,3})\s+\.\s*", r"\1. ", text)  # " 39 .Time limit" -> "39. Time limit"
                elif y < 72 or y > h - 40:  # running heads ("Sec. 1] THE GAZETTE OF INDIA ...") and page numbers
                    continue
                bold = "bold" in spans[0]["font"].lower() or bool(spans[0]["flags"] & 16)
                # smart: a line opening with a superscript amendment mark ("4[2A. ...") takes its size from its main text
                size = max(sp["size"] for sp in spans) if smart else spans[0]["size"]
                yield pno, x, y, size, bold, text


ARRANGEMENT_ENTRY = re.compile(r"^\s*(\d{1,3})\s*-?\s*([A-Z]{0,3})\s*\.\s*(.*)$")
ACT_BODY_START = re.compile(r"^\s*(?:ACT\s+NO\.|BE it enacted|WHEREAS\b|An Act to\b|\[\s*\d{1,2}(?:st|nd|rd|th)\s+\w+,?\s+\d{4}\s*\])", re.I)


def arrangement(data: bytes) -> dict[str, str]:
    """The "ARRANGEMENT OF SECTIONS" printed at the head of an India Code PDF: {section number: title}.
    India Code prints State amendments as footnotes in the text of a Central Act ("[Vide Tripura Act 4 of 2019]" adding
    "382B. Snatching" to the IPC); only numbers in this list are sections of the Act itself. Empty if there is no list."""
    doc = pymupdf.open(stream=data, filetype="pdf")
    out: dict[str, str] = {}
    inside, last = False, None
    for page in doc:
        for line in page.get_text("text").splitlines():
            t = " ".join(line.split())
            if not inside:
                inside = "ARRANGEMENT OF SECTIONS" in t.upper()
                continue
            if out and ACT_BODY_START.match(t):
                return out
            m = ARRANGEMENT_ENTRY.match(t)
            if m and t != "IndiaCode":
                last = m.group(1) + m.group(2)
                out.setdefault(last, m.group(3).strip())
            elif last and t and not re.match(r"^(?:CHAPTER|PART|SECTIONS?|IndiaCode|\d{1,3})$", t, re.I) and not t.isupper():
                if not out[last].rstrip().endswith("."):  # a title running onto the next line
                    out[last] = f"{out[last]} {t}".strip()
    return out


def _plain(t: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", (t or "").lower()))


def fit_to_arrangement(data: bytes, sections: list[Section]) -> tuple[list[Section], list[str], list[str]]:
    """Make the sections of an India Code PDF agree with its Arrangement of Sections:
    - numbers not in the arrangement are dropped (State amendments printed as footnotes);
    - a number fused with a footnote mark ("1145." for 145, "117." for 17) is read back from the arrangement title;
    - of two copies of a number, the one whose title matches the arrangement is kept;
    - a section the layout reader ran into the one before it, or missed, is cut out of the page text by its title;
    - an empty title is taken from the arrangement.
    Returns (sections, dropped numbers, numbers still missing). Unchanged when the PDF has no arrangement."""
    toc = arrangement(data)
    if len(toc) < 10:
        return sections, [], []
    score = lambda s, n: SequenceMatcher(None, _plain(s.title), _plain(toc[n])).ratio()  # noqa: E731
    best: dict[str, Section] = {}
    for s in sections:
        if s.number in toc and (s.number not in best or score(s, s.number) > score(best[s.number], s.number)):
            best[s.number] = s
    for s in sections:  # footnote mark fused to the number
        if best.get(s.number) is s:
            continue
        for k in (1, 2):
            n = s.number[k:]
            if n in toc and n not in best and s.title and score(s, n) > 0.8:
                s.number = n
                best[n] = s
                break
    dropped = sorted({s.number for s in sections if s.number not in toc}, key=sort_key)
    kept = [s for s in sections if best.get(s.number) is s]
    gone = re.compile(r"\b(?:repealed|omitted)\b", re.I)
    missing = [n for n in toc if n not in best and not gone.search(toc[n])]
    full = None
    for n in missing:
        words = re.findall(r"\w+", toc[n])[:4]
        if not words:
            continue
        head = re.compile(r"(?m)^[^\w\n]{0,4}(?:\d{1,2}\s?\[?)?" + re.escape(n) + r"\s*\.?\W*" + r"\W*".join(map(re.escape, words)))  # IPC prints "1[17 “Government”"
        cut = None
        for s in kept:  # run into the text of the section before it
            for i, line in enumerate(s.lines):
                if head.match(line):
                    cut = (s, i)
                    break
            if cut:
                break
        if cut:
            s, i = cut
            first = re.split(r"\.?\s*[—–]{1,2}\s*", s.lines[i], maxsplit=1)
            new = Section(number=n, title=toc[n].strip("[]. "), chapter=s.chapter, chapter_title=s.chapter_title, page=s.page,
                          lines=([first[1]] if len(first) > 1 and first[1].strip() else []) + s.lines[i + 1:])
            s.lines = s.lines[:i]
            kept.insert(kept.index(s) + 1, new)
            best[n] = new
            continue
        if full is None:  # missed by the layout reader: take it from the page text, up to the next section in the list
            doc = pymupdf.open(stream=data, filetype="pdf")
            full = "\n".join(p.get_text("text") for p in doc)
            body = [m.start() for m in re.finditer(r"(?m)^\s*(?:ACT NO\.|BE it enacted|WHEREAS)", full)]
            full = full[body[0]:] if body else ""
        m = head.search(full)
        if not m:
            continue
        order = list(toc)
        nxt = None
        for later in order[order.index(n) + 1:]:
            mm = re.compile(r"(?m)^[^\w\n]{0,4}(?:\d{1,2}\s?\[?)?" + re.escape(later) + r"\s*\.").search(full, m.end())
            if mm:
                nxt = mm.start()
                break
        chunk = full[m.start():nxt]
        body_text = re.split(r"\.?\s*[—–]{1,2}\s*", chunk, maxsplit=1)
        lines = []
        for l in (body_text[1] if len(body_text) > 1 else "").splitlines():
            l = l.strip()
            if not l or l == "IndiaCode" or FOOTNOTE_LINE.match(l) or re.fullmatch(r"\d{1,3}", l):
                continue
            # page text breaks lines anywhere (one word a line in some PDFs): a new line only where a clause starts
            if lines and not re.match(r"^(?:\(\w{1,4}\)|Explanation|Illustrations?|Provided|Exception|\d{1,2}\s?\[\s*\()", l):
                lines[-1] += " " + l
            else:
                lines.append(l)
        if lines:
            new = Section(number=n, title=toc[n].strip("[]. "), lines=lines)
            prev = max((s for s in kept if sort_key(s.number) < sort_key(n)), key=lambda s: sort_key(s.number), default=None)
            if prev:
                new.chapter, new.chapter_title, new.page = prev.chapter, prev.chapter_title, prev.page
            kept.insert(kept.index(prev) + 1 if prev else 0, new)
            best[n] = new
    for s in kept:
        if not s.title:
            s.title = toc[s.number].strip("[]. ")[:400]
    still = [n for n in toc if n not in best and not gone.search(toc[n])]
    return kept, dropped, still


def parse_act_pdf(data: bytes, smart: bool = False) -> list[Section]:
    """Split an Act (Gazette or India Code layout) into sections. Gazette PDFs carry the section title as a marginal
    note on the right; India Code PDFs carry it inline before '.—'. smart: see _lines()."""
    doc = pymupdf.open(stream=data, filetype="pdf")
    rows = list(_lines(doc, smart))
    started = False
    body_x = min((r[1] for r in rows if SECTION_START.match(r[5])), default=100)
    width = doc[0].rect.width
    margin_x = width * 0.78
    sections: list[Section] = []
    chapter, chapter_title, want_title = "", "", False
    notes: list[list] = []  # marginal notes: [page, first-line y, last-line y, text]
    last_num = 0
    sizes = [round(r[3]) for r in rows]
    body_size = max(set(sizes), key=sizes.count) if sizes else 10
    in_illus, footnote_page = False, -1  # India Code prints Illustrations in the small type of its footnotes

    for pno, x, y, size, bold, text in rows:
        if not started:
            if re.match(r"^(BE it enacted|WE, THE PEOPLE)", text, re.I) or (SECTION_START.match(text) and bold and text.startswith("1.")):
                started = True
            if not started:
                continue
        if STOP.match(text.upper()) and sections and (text.isupper() or not smart):
            break
        if size < 9.5 and (x >= margin_x or x < body_x - 50):  # marginal note: right margin on odd pages, left on even
            if re.match(r"^\d+ of \d{4}\.?$", text):  # footnote-style reference to an earlier Act
                continue
            # a note that ended with a full stop is complete; the next capitalised line starts the next section's note
            ends = smart and notes and notes[-1][3].rstrip().endswith(".") and text[:1].isupper()
            if notes and notes[-1][0] == pno and 0 <= y - notes[-1][2] < 13 and not ends:
                notes[-1][2], notes[-1][3] = y, notes[-1][3] + " " + text
            else:
                notes.append([pno, y, y, text])
            continue
        if smart:
            if size < body_size - 1.2:  # amendment footnotes at the foot of the page (India Code) ...
                if re.match(r"^Illustrations?\.?$", text):
                    in_illus = True
                elif re.match(r"^\d{1,2}\.\s", text) or FOOTNOTE_LINE.match(text):
                    footnote_page = pno  # the rest of this page's small type is footnotes
                    continue
                if not in_illus or pno == footnote_page:
                    continue
                # ... but the small type after "Illustrations", above the footnotes, is the section's illustrations
            if FOOTNOTE_LINE.match(text):  # footnotes printed at body size ("3. Subs. by Act 31 of 2001, s. 4 ...")
                continue
            text = re.sub(r"^((?:\d{1,2}\s?\[)*)(\d{1,3})-([A-Z]{1,3})\.", r"\1\2\3.", text)  # "1[25-O." -> "1[25O."
            text = AMEND_MARK.sub("", text)  # "1[2A. Dismissal ..." / "2[CHAPTER VA" -> section / chapter start
        if m := CHAPTER.match(text):
            chapter, chapter_title, want_title = m[1], m[2].strip(), not m[2].strip()
            continue
        if want_title and text.isupper():
            chapter_title, want_title = text.title(), False
            continue
        want_title = False
        if re.match(r"^Illustrations?\.?$", text):
            in_illus = True
        m = SECTION_START.match(text)
        if m and (bold or x < body_x + 30) and size >= body_size - 1.2:
            n = int(re.match(r"\d+", m[1])[0])
            # India Code: a block of repealed sections leaves a jump (CPC 67 -> 73, Contract Act 75 -> 124); accept it
            # only for a line shaped like a section start ("73. Title.—text") in the body margin
            jump = smart and 3 < n - last_num <= 60 and x < body_x + 30 and bool(INLINE_TITLE.match(m[2]))
            if 0 < n - last_num <= 3 or jump or (n == last_num and re.search(r"[A-Z]$", m[1])):
                last_num = n
                sec = Section(number=m[1], chapter=chapter, chapter_title=chapter_title, page=pno + 1)
                rest = m[2]
                if t := INLINE_TITLE.match(rest):
                    if len(t[1]) < 160 and not re.match(r"^\(\d", rest):
                        sec.title, rest = t[1].strip(), t[2]
                sec.lines.append(rest)
                sec._y = (pno, y)  # type: ignore[attr-defined]
                sections.append(sec)
                in_illus = False
                continue
        if sections:
            indent = x > body_x + 15
            if indent or re.match(r"^(\(\w+\)|Explanation|Illustration|Provided|Exception)", text):
                sections[-1].lines.append(text)
            else:
                sections[-1].lines[-1] += " " + text

    # A marginal note starts level with the first line of its section (same page)
    for pno, y, _, note in notes:
        best = min((s for s in sections if getattr(s, "_y", (None,))[0] == pno),
                   key=lambda s: abs(s._y[1] - y), default=None)  # type: ignore[attr-defined]
        if best and abs(best._y[1] - y) < 14 and not best.title:  # type: ignore[attr-defined]
            best.title = re.sub(r"\s*-\s+", "-", note).rstrip(".").strip()
    if smart:  # an inline title that wrapped onto a second line ("... corporations and / companies.—(1) Where ...")
        for sec in sections:
            if not sec.title and (t := INLINE_TITLE.match(" ".join(sec.text[:400].split()))) and len(t[1]) < 250 \
                    and not re.match(r"^\(\d", t[1]):
                d = re.search(r"[—―]", sec.text[:400])
                body = sec.text[d.end():] if d else sec.text
                sec.title, sec.lines = t[1].strip(), [body.lstrip("—–― ")]
    return sections


# ---------------------------------------------------------------- CPC First Schedule (Orders and Rules)

ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
ORDER_LINE = re.compile(r"^ORDER\s+([IVXLC]+)\s*-?\s*([A-Z]?)\.?$")
RULE_START = re.compile(r"^(\d{1,3})([A-Z]{0,2})\.\s*(.*)$")
LEAD_MARKS = re.compile(r"^(?:\d{1,2}\s?\[|\*+\s*\[?)+")


def roman(s: str) -> int:
    v = [ROMAN[c] for c in s]
    return sum(-a if a < b else a for a, b in zip(v, v[1:] + [0]))


def rule_number(order: int, letter: str, rule: str) -> int:
    """Sort key: Order XXXII < Order XXXII-A < Order XXXIII; rule 2 < 2A < 3."""
    n, letters = re.match(r"(\d+)([A-Z]*)", rule).groups()
    return order * 100000 + (50000 if letter else 0) + int(n) * 100 + sum(ord(c) - 64 for c in letters)


def parse_cpc_orders(data: bytes) -> list[Section]:
    """Rules of the First Schedule to the CPC (India Code layout). Section.number is 'O39R1' / 'O32AR3', chapter the
    Order ('XXXIX'), chapter_title its title; each Section gets a .sort attribute (see rule_number)."""
    doc = pymupdf.open(stream=data, filetype="pdf")
    rows = list(_lines(doc, smart=True))
    sizes = [round(r[3]) for r in rows]
    body_size = max(set(sizes), key=sizes.count) if sizes else 11
    starts = [i for i, r in enumerate(rows) if r[5].strip() == "THE FIRST SCHEDULE"]
    if not starts:
        return []
    out: list[Section] = []
    order, order_no, letter, order_title, want_title, last = "", 0, "", "", False, 0
    for pno, x, y, size, bold, text in rows[starts[-1] + 1:]:
        if text.strip() in ("APPENDIX A", "APPENDICES"):
            break
        if size < body_size - 1.2 or FOOTNOTE_LINE.match(text) or re.fullmatch(r"[_\s]+", text):
            continue
        clean = LEAD_MARKS.sub("", text).strip()
        if m := ORDER_LINE.match(clean):
            order, order_no, letter = m[1] + m[2], roman(m[1]), m[2]
            order_title, want_title, last = "", True, 0
            continue
        if not order:
            continue
        if want_title:
            order_title, want_title = re.sub(r"\s*\d*\*+$", "", clean).strip("()[] "), False
            continue
        m = RULE_START.match(clean)
        if m and x < 100:
            # a superscript footnote mark can fuse with the rule number ("4" + "1." -> "41."): take the reading
            # that continues the sequence of rules in this Order
            picked = next((m[1][cut:] for cut in range(len(m[1]))
                           if 0 < int(m[1][cut:]) - last <= 12 or (int(m[1][cut:]) == last and m[2])), None)
            if picked is not None:
                last = int(picked)
                sec = Section(number=f"O{order_no}{letter}R{picked}{m[2]}", chapter=order, chapter_title=order_title,
                              page=pno + 1)
                sec.sort = rule_number(order_no, letter, picked + m[2])  # type: ignore[attr-defined]
                sec.lines.append(m[3])
                out.append(sec)
                continue
        if not out or out[-1].chapter != order:
            continue  # sub-heading before the first rule of an Order
        if x > 150 and len(clean) < 70 and not clean.endswith((",", ";", ".")) and not clean.startswith("("):
            continue  # centred sub-heading inside an Order ("Temporary Injunctions")
        if re.match(r"^(\(\w+\)|Explanation|Illustration|Provided)", clean):
            out[-1].lines.append(clean)
        else:
            out[-1].lines[-1] += " " + clean
    for sec in out:  # "Who may be joined as plaintiffs.—All persons ..." -> title + body
        text = sec.text
        d = re.search(r"[.,]\s*[—―–]", text[:400])
        if d and not re.match(r"^\(\d", text):
            sec.title = " ".join(text[:d.start()].split()).strip("[ ")
            sec.lines = [text[d.end():].strip()]
    return out


# ---------------------------------------------------------------- IPC <-> BNS (BPR&D handbook tables)

NUM_CELL = re.compile(r"^(\d{1,3}[A-Z]{0,3}(?:\s*\([0-9a-z]+\))*)\.?\s*(.*)$")


def parse_bprd_bns_tables(data: bytes) -> list[dict]:
    """Correspondence tables (IPC section | BNS section) printed chapter by chapter in the BPR&D handbook.
    Returns [{ipc, ipc_title, bns, bns_ref, bns_title}] - bns_ref keeps the sub-section, e.g. '318(4)'.
    Each BNS cell is printed vertically centred against its IPC row, so it is matched to the IPC row whose span
    contains it; rows marked 'New Section' (BNS only) are skipped."""
    doc = pymupdf.open(stream=data, filetype="pdf")
    pairs: list[dict] = []
    for pno, page in enumerate(doc):
        lines = []
        for b in page.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                text = " ".join("".join(s["text"] for s in l["spans"]).split())
                if text and 45 < l["bbox"][1] < page.rect.height - 60:  # drop running head and page number
                    lines.append((l["bbox"][0], l["bbox"][1], text))
        w = page.rect.width
        mid = w * 0.38
        numbered = lambda l: re.match(r"^\d{1,3}[A-Z]{0,3}\s?(\(\w+\))*\.?(\s|$|(?=[A-Z]))", l[2])
        left = sorted([l for l in lines if l[0] < mid], key=lambda l: l[1])
        right = sorted([l for l in lines if mid <= l[0] < w * 0.75], key=lambda l: l[1])
        lnum, rnum = [l for l in left if numbered(l)], [l for l in right if numbered(l)]
        if len(lnum) < 2 or len(rnum) < 2:
            continue
        left_x = min(l[0] for l in lnum)
        right_x = min(l[0] for l in rnum)
        col = lambda l, x0: abs(l[0] - x0) < 10
        # IPC rows: numbered cells or "New Section" markers in the left column, with their vertical span
        heads = [l for l in left if col(l, left_x) and (numbered(l) or l[2].lower().startswith("new section"))]
        rows = []
        for i, (x, y, text) in enumerate(heads):
            nxt = heads[i + 1][1] if i + 1 < len(heads) else 10**6
            cont = [l for l in left if col(l, left_x) and y < l[1] < nxt and not numbered(l) and not l[2].isupper()]
            end_y, prev = y, y
            for c in cont:  # contiguous continuation lines only
                if c[1] - prev > 16:
                    break
                end_y = prev = c[1]
            title = " ".join(c[2] for c in cont if c[1] <= end_y)
            m = NUM_CELL.match(text)
            rows.append({"y0": y, "y1": end_y, "ipc": base_number(m[1]) if numbered((x, y, text)) else None,
                         "ipc_title": ((m[2] if m else "") + " " + title).strip(), "next": nxt})
        # A row printed on one line ("148. Rioting, armed with deadly weapon. 191(3).") carries its BNS cell at the end
        for r in rows:
            if r["ipc"] and (m := re.search(r"\s(\d{1,3}[A-Z]?(?:\s?\(\w+\))+)\.?$", r["ipc_title"])):
                pairs.append({"ipc": r["ipc"], "ipc_title": r["ipc_title"][:m.start()].strip(), "bns": base_number(m[1]),
                              "bns_ref": re.sub(r"\s+", "", m[1]), "bns_title": "", "relation": "corresponds", "page": pno + 1})
        rheads = [l for l in right if col(l, right_x) and (numbered(l) or l[2].lower().startswith(("deleted", "omitted", "repealed")))]
        for j, (x, y, text) in enumerate(rheads):
            cand = [r for r in rows if r["y0"] - 8 <= y <= r["y1"] + 6]
            if not cand:
                continue
            row = min(cand, key=lambda r: abs(r["y0"] - y))
            if not row["ipc"]:
                continue  # new BNS section, no IPC counterpart
            if not numbered((x, y, text)):  # "Deleted" in the BNS column
                pairs.append({"ipc": row["ipc"], "ipc_title": row["ipc_title"], "bns": None, "bns_ref": None, "bns_title": "",
                              "relation": "deleted", "page": pno + 1})
                continue
            rm = NUM_CELL.match(text)
            r_next = rheads[j + 1][1] if j + 1 < len(rheads) else 10**6
            more = [l[2] for l in right if col(l, right_x) and y < l[1] < min(r_next, row["next"]) and not numbered(l) and not l[2].isupper()]
            pairs.append({"ipc": row["ipc"], "ipc_title": row["ipc_title"], "bns": base_number(rm[1]),
                          "bns_ref": re.sub(r"\s+", "", rm[1]), "bns_title": " ".join([rm[2], *more]).strip() if rm[2] else "",
                          "relation": "corresponds", "page": pno + 1})
    seen, out = set(), []
    num = lambda v: int(re.match(r"\d+", v)[0]) if v and re.match(r"\d+", v) else 0
    for p in pairs:
        # body-text headings of the handbook are in capitals; table cells are not. Numbers must exist in each code.
        if p["ipc_title"][:25].isupper() or not 0 < num(p["ipc"]) <= 511 or (p["bns"] and not 0 < num(p["bns"]) <= 358):
            continue
        k = (p["ipc"], p["bns_ref"])
        if k not in seen:
            seen.add(k)
            out.append(p)
    return out


# ---------------------------------------------------------------- auto-match old <-> new by text (to verify)

def _norm(t: str) -> str:
    return re.sub(r"[^a-z0-9 ]", " ", t.lower())


def auto_match(old: list[tuple[str, str, str]], new: list[tuple[str, str, str]], threshold: float = 0.55) -> list[dict]:
    """old/new: (number, title, text). For each new section the most similar old one (title + opening words)."""
    out = []
    old_idx = [(n, t, _norm(f"{t} {x[:600]}")) for n, t, x in old]
    for n, t, x in new:
        key = _norm(f"{t} {x[:600]}")
        best, score = None, 0.0
        for on, ot, ok in old_idx:
            s = SequenceMatcher(None, key, ok, autojunk=False).quick_ratio()
            if s > score - 0.05:
                s = SequenceMatcher(None, key, ok, autojunk=False).ratio()
                if s > score:
                    best, score = (on, ot), s
        if best and score >= threshold:
            out.append({"old": best[0], "old_title": best[1], "new": n, "new_title": t, "score": round(score, 3)})
    return out


# ---------------------------------------------------------------- references in case papers

ACT_ALIASES = {
    "IPC": r"I\.?\s?P\.?\s?C\.?|Indian Penal Code|Penal Code",
    "CRPC": r"Cr\.?\s?P\.?\s?C\.?|Code of Criminal Procedure|Criminal Procedure Code",
    "IEA": r"(?:Indian\s+)?Evidence Act|I\.?\s?E\.?\s?A\.?",
    "BNS": r"B\.?\s?N\.?\s?S\.?(?!\s?S)|Bharatiya Nyaya Sanhita|Nyaya Sanhita",
    "BNSS": r"B\.?\s?N\.?\s?S\.?\s?S\.?|Bharatiya Nagarik Suraksha Sanhita|Nagarik Suraksha Sanhita",
    "BSA": r"B\.?\s?S\.?\s?A\.?|Bharatiya Sakshya Adhiniyam|Sakshya Adhiniyam",
    # labour and employment law
    "IDA": r"(?:the\s+)?Industrial Disputes Act(?:,?\s*1947)?|I\.?\s?D\.?\s?Act",
    "TUA": r"(?:the\s+)?Trade Unions Act(?:,?\s*1926)?",
    "IESOA": r"(?:the\s+)?Industrial Employment \(Standing Orders\) Act(?:,?\s*1946)?|Standing Orders Act",
    "MWA": r"(?:the\s+)?Minimum Wages Act(?:,?\s*1948)?",
    "PWA": r"(?:the\s+)?Payment of Wages Act(?:,?\s*1936)?",
    "PBA": r"(?:the\s+)?Payment of Bonus Act(?:,?\s*1965)?|Bonus Act",
    "ERA": r"(?:the\s+)?Equal Remuneration Act(?:,?\s*1976)?",
    "EPFA": r"(?:the\s+)?Employees'? Provident Funds? (?:and Miscellaneous Provisions )?Act(?:,?\s*1952)?|E\.?\s?P\.?\s?F\.? Act",
    "ESIA": r"(?:the\s+)?Employees'? State Insurance Act(?:,?\s*1948)?|E\.?\s?S\.?\s?I\.? Act",
    "PGA": r"(?:the\s+)?Payment of Gratuity Act(?:,?\s*1972)?|Gratuity Act",
    "ECA": r"(?:the\s+)?(?:Employee'?s'?|Workmen'?s'?) Compensation Act(?:,?\s*1923)?",
    "MBA": r"(?:the\s+)?Maternity Benefit Act(?:,?\s*1961)?",
    "FA": r"(?:the\s+)?Factories Act(?:,?\s*1948)?",
    "CLRA": r"(?:the\s+)?Contract Labour \(Regulation and Abolition\) Act(?:,?\s*1970)?|Contract Labour Act|CLRA",
    "POSH": r"(?:the\s+)?Sexual Harassment of Women at Workplace[^,;]{0,60}Act(?:,?\s*2013)?|POSH Act",
    "COW": r"(?:the\s+)?Code on Wages(?:,?\s*2019)?|Wage Code",
    "IRC": r"(?:the\s+)?Industrial Relations Code(?:,?\s*2020)?|I\.?\s?R\.? Code",
    "SSC": r"(?:the\s+)?Code on Social Security(?:,?\s*2020)?|Social Security Code",
    "OSHC": r"(?:the\s+)?Occupational Safety, Health and Working Conditions Code(?:,?\s*2020)?|OSH Code",
    # civil, family and special Acts (district courts)
    "CPC": r"C\.?\s?P\.?\s?C\.?|Code of Civil Procedure|Civil Procedure Code",
    "LIM": r"(?:the\s+)?Limitation Act(?:,?\s*1963)?",
    "NIA": r"(?:the\s+)?Negotiable Instruments Act(?:,?\s*1881)?|N\.?\s?I\.?\s?Act",
    "ICA": r"(?:the\s+)?(?:Indian\s+)?Contract Act(?:,?\s*1872)?",
    "TPA": r"(?:the\s+)?Transfer of Property Act(?:,?\s*1882)?|T\.?\s?P\.?\s?Act",
    "SRA": r"(?:the\s+)?Specific Relief Act(?:,?\s*1963)?",
    "EASA": r"(?:the\s+)?(?:Indian\s+)?Easements Act(?:,?\s*1882)?",
    "REGA": r"(?:the\s+)?(?:Indian\s+)?Registration Act(?:,?\s*1908)?",
    "STA": r"(?:the\s+)?(?:Indian\s+)?Stamp Act(?:,?\s*1899)?",
    "CFA": r"(?:the\s+)?Court[- ]?[Ff]ees Act(?:,?\s*1870)?",
    "SVA": r"(?:the\s+)?Suits Valuation Act(?:,?\s*1887)?",
    "ARBA": r"(?:the\s+)?Arbitration and Conciliation Act(?:,?\s*1996)?|Arbitration Act",
    "COMCA": r"(?:the\s+)?Commercial Courts Act(?:,?\s*2015)?",
    "CPA": r"(?:the\s+)?Consumer Protection Act(?:,?\s*2019)?",
    "MVA": r"(?:the\s+)?Motor Vehicles Act(?:,?\s*1988)?|M\.?\s?V\.?\s?Act",
    "PWDVA": r"(?:the\s+)?(?:Protection of Women from\s+)?Domestic Violence Act(?:,?\s*2005)?|P?W?D\.?\s?V\.?\s?Act",
    "HMA": r"(?:the\s+)?Hindu Marriage Act(?:,?\s*1955)?|H\.?\s?M\.?\s?Act",
    "SMA": r"(?:the\s+)?Special Marriage Act(?:,?\s*1954)?",
    "HSA": r"(?:the\s+)?Hindu Succession Act(?:,?\s*1956)?",
    "HAMA": r"(?:the\s+)?Hindu Adoptions? and Maintenance Act(?:,?\s*1956)?|HAMA",
    "HMGA": r"(?:the\s+)?Hindu Minority and Guardianship Act(?:,?\s*1956)?",
    "GWA": r"(?:the\s+)?Guardians and Wards Act(?:,?\s*1890)?",
    "ISUA": r"(?:the\s+)?Indian Succession Act(?:,?\s*1925)?",
    "FCTA": r"(?:the\s+)?Family Courts Act(?:,?\s*1984)?",
    "DPA": r"(?:the\s+)?Dowry Prohibition Act(?:,?\s*1961)?",
    "POCSO": r"(?:the\s+)?Protection of Children from Sexual Offences Act(?:,?\s*2012)?|POCSO Act|POCSO",
    "NDPS": r"(?:the\s+)?Narcotic Drugs and Psychotropic Substances Act(?:,?\s*1985)?|N\.?\s?D\.?\s?P\.?\s?S\.?\s?Act|NDPS",
    "JJA": r"(?:the\s+)?Juvenile Justice \(Care and Protection of Children\) Act(?:,?\s*2015)?|J\.?\s?J\.?\s?Act",
    "POBA": r"(?:the\s+)?Probation of Offenders Act(?:,?\s*1958)?",
}
_ACT = "|".join(f"(?P<{k}>{v})" for k, v in ACT_ALIASES.items())
_NUMS = r"\d{1,3}\s?-?\s?[A-Z]{0,2}(?:\s?\(\w{1,4}\))*"
SECTION_REF = re.compile(
    rf"\b(?:u/s\.?|under\s+sections?|sections?|secs?\.?|ss\.?|s\.)\s*(?P<nums>{_NUMS}(?:\s*(?:,|/|&|and|r/w|read\s+with)\s*{_NUMS})*)"
    rf"\s*(?:of\s+the\s+|of\s+|,\s*)?(?:{_ACT})", re.I)
ARTICLE_REF = re.compile(r"\bArt(?:icle|s?\.)?s?\s+(?P<nums>\d{1,3}[A-Z]?(?:\s?\(\w{1,3}\))*(?:\s*(?:,|/|&|and)\s*\d{1,3}[A-Z]?(?:\s?\(\w{1,3}\))*)*)"
                         r"(?:\s+of\s+the\s+Constitution)?", re.I)


def find_references(text: str) -> list[tuple[str, str]]:
    """[(code, base section number)] in order of appearance, e.g. 'u/s 302/34 IPC' -> [('IPC','302'), ('IPC','34')]."""
    out = []
    for m in SECTION_REF.finditer(text):
        code = next(k for k in ACT_ALIASES if m.group(k))
        for n in re.findall(_NUMS, m["nums"]):
            out.append((code, base_number(n.replace(" ", ""))))
    for m in ARTICLE_REF.finditer(text):
        for n in re.findall(r"\d{1,3}[A-Z]?", re.sub(r"\([^)]*\)", "", m["nums"])):  # 19(1)(a) -> 19
            out.append(("COI", n.upper()))
    for m in ORDER_REF.finditer(text):
        out.append(("CPCO", order_rule(m)))
    return out


# CPC Orders and Rules: "Order XXXIX Rule 1", "O.39 R.2A", "order 7 rule 11" -> ("CPCO", "O39R1")
ORDER_REF = re.compile(r"\b(?:Order|O\.?)\s*(?P<o>[IVXLC]{1,7}|\d{1,2})\s*-?\s*(?P<l>[A-Z]?)\s*,?\s*(?:Rule|R\.?|r\.)\s*"
                       r"(?P<r>\d{1,3}[A-Z]{0,2})\b", re.I)


def order_rule(m: re.Match) -> str:
    o = m["o"].upper()
    return f"O{o if o.isdigit() else roman(o)}{m['l'].upper()}R{m['r'].upper()}"


# typed short forms -> code ("138 NI Act", "CPC 80", "DV Act 12")
SHORT_ALIASES = {"ID ACT": "IDA", "NI ACT": "NIA", "N.I. ACT": "NIA", "DV ACT": "PWDVA", "PWDV ACT": "PWDVA", "MV ACT": "MVA",
                 "M.V. ACT": "MVA", "HM ACT": "HMA", "TP ACT": "TPA", "SR ACT": "SRA", "JJ ACT": "JJA", "NDPS ACT": "NDPS",
                 "POCSO ACT": "POCSO", "C.P.C.": "CPC", "C.P.C": "CPC", "CONTRACT ACT": "ICA", "LIMITATION ACT": "LIM"}
_SHORT_CODES = "|".join(re.escape(c) for c in sorted(
    {"IPC", "CRPC", "CR.P.C.", "CR.P.C", "CRPC.", "IEA", "BNS", "BNSS", "BSA", *LABOUR_CODES, *LABOUR_ACTS, *DISTRICT_ACTS,
     *SHORT_ALIASES}, key=len, reverse=True))
SHORT_REF = re.compile(rf"\s*(?:(?:S\.|SEC\.?|SECTION)?\s*({_SHORT_CODES})\s*(?:S\.|SEC\.?|SECTION)?\s*(\d{{1,3}}[A-Z]{{0,2}})"
                       rf"|(?:S\.|SEC\.?|SECTION)?\s*(\d{{1,3}}[A-Z]{{0,2}})\s*(?:OF\s+(?:THE\s+)?)?({_SHORT_CODES}))\s*")
ARTICLE_SHORT = re.compile(r"\s*ART(?:ICLE|\.)?\s*(\d{1,3}[A-Z]?)\s*")


def parse_provisions(text: str) -> list[tuple[str, str]]:
    """Full references in running text, plus short forms typed in a search box: "IPC 302", "302 IPC", "Art 21"."""
    refs = list(dict.fromkeys(find_references(text)))
    up = text.upper()
    if m := SHORT_REF.fullmatch(up):
        raw = m[1] or m[4]
        c = SHORT_ALIASES.get(raw) or raw.replace(".", "")
        c = "CRPC" if c.startswith("CR") else c
        refs.insert(0, (c, m[2] or m[3]))
    elif m := ARTICLE_SHORT.fullmatch(up):
        refs.insert(0, ("COI", m[1]))
    return list(dict.fromkeys(refs))


def applicable_code(code: str, offence_date: date | None) -> str:
    """Which code governs on a date: IPC before 1 July 2024, BNS from then (same for CrPC/BNSS, IEA/BSA).
    Procedure (BNSS) and evidence (BSA) for proceedings after that date follow their own saving clauses - shown as a note."""
    info = CATALOGUE.get(code, {})
    if not offence_date:
        return code
    if info.get("replaced_by") and offence_date >= NEW_CRIMINAL_LAWS_FROM:
        return info["replaced_by"]
    if info.get("replaces") and offence_date < NEW_CRIMINAL_LAWS_FROM:
        return info["replaces"]
    return code
