"""Citation graph of the judgment library: which judgment cites which, how often, and how. Zero tokens.

    python -m app.citegraph              # read new judgments (up to 20 min), then rebuild the graph
    python -m app.citegraph --scan-all   # read every judgment not read yet (first run: about an hour), then rebuild

Three steps:
  1. Read each library judgment's text once (citation_scans): the authorities it cites, with citations joined by
     ":" or "=" kept together as one judgment ("A v. B [2025] 1 SCR 81 : 2025 INSC 120"), and the treatment word
     right next to the citation ("overruled", "doubted", "distinguished", "followed").
  2. Parallel citations: citations seen joined like that are the same judgment. They are grouped into cited cases,
     but two citations of the same reporter, or of years more than one apart, are never put in one group.
  3. Each cited case is matched to a library judgment when one exists (cited_cases.document_id):
       * by citation number: the judgment's own SCR / neutral citation, or one of the parallels of those;
       * by case name + year: the cited first party's distinctive words must all appear in the first party of a
         judgment of the same court decided that year or the year before, and the second parties must share a word
         when both are known (a one-word first party must be the whole first party, or the second parties must share
         a word). Several candidates: the one whose first party has exactly those words, then the one decided in the
         cited year, if only one was. Citations of other courts (AIR Bom, SCC OnLine Mad...) are never matched by name.
     Cases cited but not in the library stay as cited cases with their count ("2026 INSC 76: cited by 13").
Anything matching zero or several judgments is left unlinked, so a count can be low but a link is never invented.
The treatment word is a quick label, not a finding: the citator (services/citator.py) reads the passage to confirm.
"""

import re
import sys
import time
from collections import Counter, defaultdict

from sqlalchemy import text

from .db import IS_PG, SessionLocal, prepare_database
from .models import CitationEdge, CitationRef, CitationScan, CitedCase, CitedCaseKey, Document, Passage, ProvisionRef
from .services.citations import find_citations, ident

NOISE = set("""state union india of the and or ors anr another others through thr lrs lr dead by m s ms smt shri sri mr mrs dr
ltd limited pvt private co company corporation corpn govt government etc vs v versus in re the represented its secretary
chief commissioner director officer collector district appellant respondent petitioner deceased since legal heirs
justice retd his holiness her highness sh kumari km son daughter wife alias other uoi""".split())
WORD = re.compile(r"[a-z0-9]+")
YEAR = re.compile(r"(?:19|20)\d{2}")

SCAN_VERSION = 4  # 2: the sentence with the treatment word is kept as a quote; 3: overrulings written loosely; 4: Central Acts in provisions
QUOTE_CHARS = 220  # either side of the citation
OVERLAP = 50  # words shared by consecutive passages (services/passages.py: WINDOW - STRIDE)
SCAN_MINUTES = 20  # reading done by the nightly job; the rest waits for the next night
LABELS = ("overruled", "doubted", "referred", "distinguished", "followed")  # strongest first; referred: to a larger bench
# reporter order for the citation shown for a case
SHOWN_FIRST = ("INSC", "SCR", "SCC", "SCC OnLine", "AIR", "MANU", "DHC")


def party_words(name: str, n: int = 3) -> frozenset[str]:
    words = [w for w in WORD.findall(name.lower()) if w not in NOISE and len(w) > 1 and not w.isdigit()]
    return frozenset(words[:n])


def split_parties(title: str) -> tuple[str, str]:
    parts = re.split(r"\s+(?:v\.?|vs\.?|versus)\s+", title or "", maxsplit=1, flags=re.I)
    return (parts[0], parts[1]) if len(parts) == 2 else (parts[0], "")


def court_of(citation: str, reporter: str) -> str | None:
    """Which library court a citation belongs to: "SC", a High Court in the library ("DHC", "AHC" ...), or None (another
    court: never matched by name)."""
    if reporter in ("INSC", "SCR", "SCC"):
        return "SC"
    if reporter == "DHC":
        return "DHC"
    m = re.search(r"(?:OnLine|AIR\s+\d{4}|MANU/)\s*([A-Za-z.&]+)", citation)
    c = (m.group(1) if m else "").replace(".", "").upper()
    return "SC" if c == "SC" else HC_REPORTER.get(c)


# the court abbreviation in "SCC OnLine All", "AIR 1990 P&H 12", "MANU/MP/..." -> library forum
HC_REPORTER = {"DEL": "DHC", "DE": "DHC", "ALL": "AHC", "UP": "AHC", "PH": "PHHC", "P&H": "PHHC", "PUNJ": "PHHC", "MP": "MPHC",
               "BOM": "BHC", "MH": "BHC", "RAJ": "RHC", "RH": "RHC", "GUJ": "GHC", "GJ": "GHC", "UTT": "UKHC", "UK": "UKHC",
               "CAL": "CHC", "MAD": "MHC", "KAR": "KARHC", "KER": "KERHC", "AP": "APHC", "TS": "TSHC", "TEL": "TSHC", "PAT": "PATHC", "ORI": "ORIHC", "JHAR": "JHARHC", "CHH": "CGHC", "GAU": "GAUHC", "HP": "HPHC", "J&K": "JKHC", "JK": "JKHC", "SIK": "SKHC", "MEGH": "MEGHC", "MANI": "MANHC", "TRI": "TRIHC"}


# ---------- 1. reading a judgment ----------

# what may sit between two citations of the same judgment: optional pinpoint page(s), then ":" or "="
JOIN = re.compile(r"^[\s\]\)]*(?:,\s*\d+(?:\s*[-–]\s*\d+)?)?[\s\]\)]*[:=][\s\[\(]*$")
# "overruled the decision in", "distinguished": the word acts on the case named right after it.
# Not "overruled in" / "overruled by": then the named case is the one that did the overruling.
BEFORE = re.compile(r"\b(?P<w>overrul(?:ed|ing)|over-rul(?:ed|ing)|doubt(?:ed|ing)|distinguish(?:ed|ing)|follow(?:ed)?|approv(?:ed|ing))"
                    r"\s+(?:the\s+(?:correctness\s+of\s+(?:the\s+)?)?)?(?:(?:earlier|said|previous|aforesaid|two[- ]judge|"
                    r"three[- ]judge|larger|division\s+bench|full\s+bench|constitution\s+bench)\s+)?(?:(?:decisions?|judgments?|"
                    r"views?|ratio|dict(?:a|um)|cases?|law\s+laid\s+down)\s+(?:(?:rendered|taken|of\s+this\s+court|of\s+the\s+"
                    r"supreme\s+court|of\s+(?:a|the)\s+(?:coordinate|division|full)\s+bench)\s+)?(?:in|of)\s+)?(?:the\s+case\s+of\s+)?"
                    r"(?:the\s+)?$", re.I)
# "(1990) 1 SCC 1 (overruled)", "..., which was overruled", "... is per incuriam", "... is distinguishable"
# also the looser forms of an overruling: "must be and is accordingly overruled", "is hereby overruled", "stands impliedly
# overruled", "does not lay down the correct law", "is no longer good law" (whether it binds is decided by court and bench)
AFTER = re.compile(r"^[\s\]\),;:]*(?:\(\s*(?P<p>overruled|doubted|distinguished|followed|approved)\b|(?:\([^()]{0,60}\)\s*)?"
                   r"(?:,?\s*(?:\(supra\)\s*)?(?:which|that|this decision|the said decision|it)\s+)?"
                   r"(?:(?:is|are|was|were|has|had|have|stands|stand|stood|shall|must|would|should|be|and|came\s+to\s+be|being|"
                   r"got|been|hereby)\s+){1,5}(?P<n>not\s+|never\s+)?(?:(?:also|since|subsequently|later|thus|therefore|hereby|"
                   r"\w+ly)\s+){0,2}(?P<w>overruled|doubted|distinguished|distinguishable|followed|approved|per\s+incuriam|"
                   r"referred\s+to\s+(?:a\s+)?larger\s+bench|placed\s+before\s+(?:hon'?ble\s+)?(?:the\s+)?chief\s+justice|no\s+longer\s+(?:good|valid)\s+law|not\s+(?:good|correct)\s+law)"
                   r"|(?:,?\s*(?:\(supra\)\s*)?(?:which|it)\s+)?(?:does|did)\s+not\s+lay\s+down\s+(?:the\s+)?(?P<l>(?:correct|good)\s+law))",
                   re.I)


# e-SCR headnotes write the treatment after the citation: "(2017) 7 SCC 678 – followed", "[1997] 3 SCR 1050 stood
# overruled Para 10", "[2002] 4 SCR 333 relied on Para 10" ("referred to" is no treatment)
LISTED = re.compile(r"^\s*(?:[–—-]+\s*(?P<d>relied\s+(?:up)?on|followed|distinguished|overruled|approved|doubted|held\s+per\s+incuriam)\b|"
                    r"(?P<q>relied\s+(?:up)?on|followed|distinguished|(?:stood\s+)?overruled|approved|doubted|held\s+per\s+incuriam)"
                    r"\s+para\b)", re.I)
# a leading word that is not part of the case name: "In Ramesh Kumar Jain v. ...", "Constitution. Purushottam v. ..."
NAME_LEAD = re.compile(r"^(?:(?:In|See|Also|And|Cf|Further|Similarly|Thus|Hence|Recently|Vide|Again|Moreover|Lastly|Finally)\b\.?\s+|"
                       r"[A-Z][a-z]{5,}\.\s+)+")  # not "Govt." / "Corpn."


def clean_name(name: str) -> str:
    return NAME_LEAD.sub("", name or "").strip()


def _label(word: str) -> str:
    w = word.lower()
    if "overrul" in w or "over-rul" in w or "law" in w:  # "no longer good law", "not correct law", "does not lay down good law"
        return "overruled"
    if w.startswith(("referred", "placed")):
        return "referred"
    if w.startswith("doubt") or "incuriam" in w:
        return "doubted"
    if w.startswith("distinguish"):
        return "distinguished"
    return "followed"  # followed, approved, relied on


def strongest(*labels: str | None) -> str | None:
    return next((x for x in LABELS if x in labels), None)


def treatment(body: str, name_start: int, chain_end: int, prev_end: int, next_start: int) -> str | None:
    """The treatment word acting on the case named at name_start (citations end at chain_end), within its sentence and
    with no other citation in between."""
    lo = max(prev_end, name_start - 160)
    before = body[lo: name_start]
    found = []
    m = BEFORE.search(before)
    # "(cite) – followed  C v. D (cite)": a word written straight after the previous citation is that one's label
    if m and not (lo == prev_end and re.fullmatch(r"[\s\]\),;:.–—-]*", before[: m.start()])) \
            and not re.search(r"\bnot\s+(?:been\s+)?$", before[: m.start()][-14:], re.I):
        found.append(_label(m.group("w")))
    after = body[chain_end: min(next_start, chain_end + 140)]
    m = AFTER.match(after)
    if m and not m.group("n"):
        found.append(_label(m.group("p") or m.group("w") or m.group("l")))
    m = LISTED.match(after)
    if m:
        found.append(_label(m.group("d") or m.group("q")))
    return strongest(*found)


def read_text(passages: list[str]) -> str:
    """The judgment's text again, from its overlapping passages."""
    if not passages:
        return ""
    return " ".join([passages[0]] + [" ".join(p.split()[OVERLAP:]) for p in passages[1:]])


def quote_of(body: str, lo: int, hi: int) -> str:
    """The words around a citation, cut at word boundaries: what the citing judgment says about it."""
    a, b = max(0, lo), min(len(body), hi)
    if a > 0:
        a = body.find(" ", a) + 1 or a
    if b < len(body):
        b = body.rfind(" ", a, b) if body.rfind(" ", a, b) > a else b
    return ("... " if a > 0 else "") + body[a:b].strip() + (" ..." if b < len(body) else "")


def scan(body: str, forum: str = "SC") -> tuple[list[list], str | None]:
    """([[citations of one judgment], case name, treatment, quote], ...) and the judgment's own neutral citation, if
    printed on its first page (Delhi HC: "Neutral Citation Number: 2024:DHC:1234"). The quote is kept only with a
    treatment word: the passage that says "followed" / "overruled", so the label can be checked at a glance."""
    body = re.sub(r"\s+", " ", body)
    cits = _citations(body)
    own = None
    if forum == "DHC":  # only when printed as its own: "Neutral Citation Number: 2024:DHC:1234"
        own = next((c["citation"] for c in cits if c["reporter"] == "DHC" and c["offset"] < 1500
                    and re.search(r"neutral\s+citation(?:\s+(?:number|no\.?))?\s*[:\-]?\s*$", body[max(0, c["offset"] - 40): c["offset"]], re.I)), None)
        cits = [c for c in cits if c["citation"] != own]
    refs: dict[frozenset, list] = {}
    for chain, name, label, quote, _ in _labelled(body, cits):
        cites = list(dict.fromkeys(c["citation"] for c in chain))
        k = frozenset(ident(c) for c in cites)
        if k in refs:
            refs[k][1] = refs[k][1] or name[:160]
            if strongest(refs[k][2], label) != refs[k][2]:
                refs[k][2], refs[k][3] = label, quote
        else:
            refs[k] = [cites, name[:160], label, quote]
    return list(refs.values()), own


def _citations(body: str) -> list[dict]:
    """The citations in `body` (whitespace already collapsed), in order, one per span."""
    cits, end = [], -1
    for c in sorted(find_citations(body), key=lambda c: c["offset"]):
        if c["offset"] >= end:  # one span, one citation
            cits.append(c)
            end = c["offset"] + len(c["raw"])
    return cits


def _labelled(body: str, cits: list[dict]):
    """Group citations written together (parallels) and read the treatment word acting on each group:
    yields (chain, case name, label, quote, offset)."""
    chains: list[list[dict]] = []
    for c in cits:
        if chains:
            prev = chains[-1][-1]
            gap = body[prev["offset"] + len(prev["raw"]): c["offset"]]
            y1, y2 = YEAR.search(prev["citation"]), YEAR.search(c["citation"])
            if JOIN.match(gap) and y1 and y2 and abs(int(y1.group(0)) - int(y2.group(0))) <= 1:
                chains[-1].append(c)
                continue
        chains.append([c])
    for i, chain in enumerate(chains):
        start, end = chain[0]["offset"], chain[-1]["offset"] + len(chain[-1]["raw"])
        prev_end = chains[i - 1][-1]["offset"] + len(chains[i - 1][-1]["raw"]) if i else 0
        next_start = chains[i + 1][0]["offset"] if i + 1 < len(chains) else len(body)
        name = clean_name(next((c["case_name"] for c in chain if c["case_name"]), ""))
        name_start = start
        if name:
            at = body.rfind(split_parties(name)[0][:24], max(prev_end, start - 200), start)
            name_start = at if at >= 0 else start
        label = treatment(body, name_start, end, prev_end, next_start)
        quote = quote_of(body, max(prev_end, name_start - QUOTE_CHARS), min(next_start, end + QUOTE_CHARS)) if label else None
        yield chain, name, label, quote, start


def labels_for(body: str, idents: set[str]) -> list[tuple[str | None, str | None, int]]:
    """Wherever `body` cites the case (any of its citations, as ident()), the treatment word acting on it, by the same
    rule as the graph: (label or None, quote, offset in the collapsed text). "X, which overruled Y" labels Y, not X;
    "Y was overruled in X" labels Y, not X."""
    body = re.sub(r"\s+", " ", body)
    return [(label, quote, at) for chain, _, label, quote, at in _labelled(body, _citations(body))
            if any(ident(c["citation"]) in idents for c in chain)]


def label_near_name(body: str, start: int, end: int) -> str | None:
    """The treatment word acting on a case named at body[start:end] (a name, not a citation), bounded by the citations
    around it, by the same rule as the graph."""
    cits = _citations(body)
    following = next((c for c in cits if c["offset"] >= end and c["offset"] - end <= 80), None)
    chain_end = following["offset"] + len(following["raw"]) if following else end
    prev_end = max((c["offset"] + len(c["raw"]) for c in cits if c["offset"] + len(c["raw"]) <= start), default=0)
    next_start = min((c["offset"] for c in cits if c["offset"] >= chain_end), default=len(body))
    return treatment(body, start, chain_end, prev_end, next_start)


def scan_pending(db, minutes: float = SCAN_MINUTES, batch: int = 100) -> dict:
    """Read library judgments not read yet (newest first), for up to `minutes`: the authorities they cite and the
    statutory provisions they refer to."""
    from .services import statutes as S

    t0 = time.time()
    ids = [i for (i,) in db.execute(text(
        "SELECT d.id FROM documents d LEFT JOIN citation_scans s ON s.document_id = d.id "
        "WHERE d.kind = 'judgment' AND d.workspace_id IS NULL AND (s.document_id IS NULL OR s.version < :v) "
        "ORDER BY d.id DESC"), {"v": SCAN_VERSION})]
    done = refs = labelled = 0
    for i in range(0, len(ids), batch):
        if time.time() - t0 > minutes * 60:
            break
        part = ids[i:i + batch]
        info = {d: ((m or {}).get("forum") or "SC", c) for d, m, c in
                db.query(Document.id, Document.meta, Document.citations).filter(Document.id.in_(part))}
        texts: dict[int, list[str]] = defaultdict(list)
        for d, t in db.query(Passage.document_id, Passage.text).filter(Passage.document_id.in_(part)).order_by(Passage.document_id, Passage.idx):
            texts[d].append(t)
        db.query(CitationScan).filter(CitationScan.document_id.in_(part)).delete(synchronize_session=False)
        for d in part:
            forum, stored = info.get(d, ("SC", []))
            provisions = None
            if d in texts:
                body = read_text(texts[d])
                found, own = scan(body, forum)
                provisions = [list(p) for p in sorted(set(S.find_references(re.sub(r"\s+", " ", body))))][:400]
            else:  # no text to read: keep the citations found when it was imported
                found, own = [[[c["citation"]], c.get("case_name") or "", None] for c in stored or [] if c.get("citation")], None
            db.add(CitationScan(document_id=d, refs=found, version=SCAN_VERSION, own_citation=own, provisions=provisions))
            done, refs, labelled = done + 1, refs + len(found), labelled + sum(1 for r in found if r[2])
        db.commit()
    return {"read": done, "left": len(ids) - done, "citations": refs, "with_treatment": labelled,
            "minutes": round((time.time() - t0) / 60, 1)}


# ---------- 2. parallel citations ----------

class Groups:
    """Union-find over citations, refusing any merge that would put two citations of one reporter, two library
    judgments, or years more than one apart into one case."""

    # a citation on its own keeps only its reporter; the reporters and years of a group are kept once it has two members
    # (a dict per citation was the largest part of the build's memory)

    def __init__(self):
        self.up: dict[str, str] = {}
        self.rep: dict[str, str] = {}
        self.slots: dict[str, set[str]] = {}  # root of a group of two or more -> its reporters
        self.doc: dict[str, int] = {}
        self.years: dict[str, tuple[int, int]] = {}

    def add(self, k: str, reporter: str) -> None:
        if k not in self.up:
            self.up[k] = k
            self.rep[k] = reporter

    def _slots(self, r: str) -> set[str]:
        return self.slots.get(r) or {self.rep[r]}

    def _years(self, r: str) -> tuple[int, int]:
        if r in self.years:
            return self.years[r]
        y = YEAR.search(r)
        return (int(y.group(0)), int(y.group(0))) if y else (0, 9999)

    def root(self, k: str) -> str:
        while self.up[k] != k:
            self.up[k] = self.up[self.up[k]]
            k = self.up[k]
        return k

    def union(self, a: str, b: str) -> bool:
        ra, rb = self.root(a), self.root(b)
        if ra == rb:
            return True
        sa, sb = self._slots(ra), self._slots(rb)
        if sa & sb:
            return False
        da, db_ = self.doc.get(ra), self.doc.get(rb)
        if da and db_ and da != db_:
            return False
        (a1, a2), (b1, b2) = self._years(ra), self._years(rb)
        lo, hi = min(a1, b1), max(a2, b2)
        if hi != 9999 and hi - lo > 1:
            return False
        self.up[rb] = ra
        self.slots[ra] = sa | sb
        self.slots.pop(rb, None)
        self.years[ra] = (lo, hi)
        self.years.pop(rb, None)
        if db_:
            self.doc[ra] = db_
        self.doc.pop(rb, None)
        return True


# ---------- 3. the graph ----------

def build(scan_minutes: float = SCAN_MINUTES) -> dict:
    prepare_database()
    db = SessionLocal()
    t0 = time.time()
    scanned = scan_pending(db, scan_minutes) if scan_minutes else {}
    library = (Document.kind == "judgment", Document.workspace_id.is_(None))
    rows = lean_rows(db)
    read_ids = {d for (d,) in db.query(CitationScan.document_id)}
    own_cite = dict(db.query(CitationScan.document_id, CitationScan.own_citation).filter(CitationScan.own_citation.isnot(None)))

    g = Groups()
    shown: dict[str, str] = {}  # ident -> citation as written
    reporter: dict[str, str] = {}
    names: dict[str, Counter] = {}  # only citations written with a case name
    forum_of: dict[int, str] = {}
    # (year, a first-party word) -> [(id, decision year, first-party words, second-party words, court)]
    by_word: dict[tuple[int, str], list[tuple[int, int, frozenset, frozenset, str]]] = defaultdict(list)

    def note(citation: str, rep: str | None = None) -> str:
        k = ident(citation)
        if k not in shown:
            k = sys.intern(k)
            rep = rep or (find_citations(citation) or [{"reporter": "?"}])[0]["reporter"]
            shown[k], reporter[k] = citation, rep
            g.add(k, rep)
            return k
        return sys.intern(k)

    # the library's own citations first: they decide which judgment a group is
    for did, forum, title, decided, scr, neutral in rows:
        forum_of[did] = forum or "SC"
        own = [c for c in (scr, neutral, own_cite.get(did)) if c]
        keys = []
        for c in own:
            hit = find_citations(c)
            if hit:
                keys.append(note(hit[0]["citation"], hit[0]["reporter"]))
        for k in keys:
            r = g.root(k)
            if r not in g.doc:
                g.doc[r] = did
        for k in keys[1:]:
            g.union(keys[0], k)
        year = (decided or "")[:4]
        if year.isdigit():
            pet, resp = split_parties(title or "")
            pw, rw = party_words(pet, 6), party_words(resp, 6)
            for w in pw:
                by_word[(int(year), w)].append((did, int(year), pw, rw, forum_of[did]))

    # every reference: [citing id, [idents], treatment]; read judgments use their scan, the rest the stored list
    refs: list[tuple[int, tuple[str, ...], str | None, str | None]] = []
    pairs: Counter = Counter()
    def all_refs():
        for did, found in db.query(CitationScan.document_id, CitationScan.refs).yield_per(2000):
            yield did, found or []
        for did, cites in db.query(Document.id, Document.citations).filter(*library).yield_per(2000):
            if did not in read_ids:
                yield did, [[[c["citation"]], c.get("case_name") or "", None] for c in cites or [] if c.get("citation")]

    for did, found in all_refs():
        seen_pairs = set()
        for ref in found:
            cs, name, label = ref[0], ref[1], ref[2]
            quote = ref[3] if len(ref) > 3 else None
            keys = tuple(dict.fromkeys(note(c) for c in cs))
            name = clean_name(name)
            if name and " v" in name.lower():
                name = sys.intern(name)
                for k in keys:
                    names.setdefault(k, Counter())[name] += 1
            for a in keys:
                for b in keys:
                    if a < b:
                        seen_pairs.add((a, b))
            refs.append((did, keys, label, quote))
        pairs.update(seen_pairs)
    joined = sum(1 for (a, b), _ in sorted(pairs.items(), key=lambda x: -x[1]) if g.union(a, b))

    # groups -> cases
    members: dict[str, list[str]] = defaultdict(list)
    for k in shown:
        members[g.root(k)].append(k)
    how = Counter()
    case_doc: dict[str, int] = {}
    case_name: dict[str, str] = {}
    for r, ks in members.items():
        nm = sum((names[k] for k in ks if k in names), Counter())
        case_name[r] = nm.most_common(1)[0][0] if nm else ""
        if r in g.doc:
            case_doc[r] = g.doc[r]
            how["number"] += 1
            continue
        courts = {court_of(shown[k], reporter[k]) for k in ks}
        if len(courts) != 1 or None in courts or not case_name[r]:
            continue
        court = courts.pop()
        pet, resp = split_parties(case_name[r])
        pw, rw = party_words(pet), party_words(resp)
        years = [int(YEAR.search(k).group(0)) for k in ks if YEAR.search(k)]
        if not pw or max(len(w) for w in pw) < 4 or not years:
            continue
        # decided in the (latest) cited year or the year before: reports often appear the next year
        hi, lo = max(years), min(years)
        first = min(pw)  # any of the words narrows the lookup; all must match below
        cands = {x[0]: x for x in by_word.get((hi, first), []) + by_word.get((hi - 1, first), [])
                 if x[4] == court and pw <= x[2] and (not rw or not x[3] or rw & x[3])
                 # one word ("Vishnu"): the whole first party, or the second parties share a word ("P. Ramesh v.
                 # State" is not "Ramesh Sanka v. Union of India")
                 and (len(pw) > 1 or x[2] == pw or bool(rw & x[3]))}
        if len(cands) > 1:  # "Maneka Gandhi" vs "Maneka Sanjay Gandhi": the exact name wins
            cands = {k: x for k, x in cands.items() if x[2] == pw} or cands
        if len(cands) > 1:  # e.g. two "Bachan Singh v. State of Punjab": keep the one of the cited year
            same = [k for k, x in cands.items() if x[1] == lo]
            cands = {same[0]: cands[same[0]]} if len(same) == 1 else cands
        if len(cands) == 1:
            case_doc[r] = next(iter(cands))
            how["name"] += 1

    # references -> per (citing judgment, case), strongest treatment
    # value: (treatment, quote) of the strongest treatment
    per: dict[tuple[int, str], tuple[str | None, str | None]] = {}
    for did, keys, label, quote in refs:
        r = g.root(keys[0])
        if case_doc.get(r) == did:  # a judgment quoting its own citation
            continue
        old = per.get((did, r))
        if old is None or strongest(old[0], label) != old[0]:
            per[(did, r)] = (label, quote)
    del refs
    cited_by = Counter(r for _, r in per)
    labels: dict[str, Counter] = defaultdict(Counter)
    for (_, r), (label, _q) in per.items():
        if label:
            labels[r][label] += 1
    edges: dict[tuple[int, int], tuple[str | None, str | None]] = {}
    for (did, r), lq in per.items():
        target = case_doc.get(r)
        if target and target != did:
            e = (did, target)
            if e not in edges or strongest(edges[e][0], lq[0]) != edges[e][0]:
                edges[e] = lq
    t1 = time.time()

    # write: cases (cited at least once, or a library judgment with a parallel), their citations, references, edges
    ids: dict[str, int] = {}
    case_rows, key_rows = [], []
    for r, ks in members.items():
        if not cited_by[r] and not (r in case_doc and len(ks) > 1):
            continue
        ks = sorted(ks, key=lambda k: (SHOWN_FIRST.index(reporter[k]) if reporter[k] in SHOWN_FIRST else 9, k))
        ids[r] = len(ids) + 1
        y = YEAR.search(ks[0])
        case_rows.append({"id": ids[r], "citation": shown[ks[0]][:80], "parallels": [shown[k] for k in ks][:12],
                          "case_name": case_name[r][:300], "year": int(y.group(0)) if y else None,
                          "document_id": case_doc.get(r), "cited_by": cited_by[r], "treatments": dict(labels[r])})
        key_rows += [{"key": k[:80], "case_id": ids[r]} for k in ks]
    ref_rows = ({"citing_id": did, "case_id": ids[r], "treatment": lq[0], "quote": lq[1]} for (did, r), lq in per.items() if r in ids)
    edge_rows = ({"citing_id": a, "cited_id": b, "treatment": lq[0], "quote": lq[1]} for (a, b), lq in edges.items())
    db.query(CitationRef).delete()
    db.query(CitedCaseKey).delete()
    db.query(CitedCase).delete()
    db.query(CitationEdge).delete()
    db.flush()
    for table, batch in ((CitedCase, case_rows), (CitedCaseKey, list({x["key"]: x for x in key_rows}.values())),
                         (CitationRef, ref_rows), (CitationEdge, edge_rows)):
        for part in chunks(batch, 5000):
            db.execute(table.__table__.insert(), part)
    if IS_PG and case_rows:
        db.execute(text("SELECT setval(pg_get_serial_sequence('cited_cases', 'id'), :n)"), {"n": len(case_rows)})
    # provisions: which judgments refer to each section, from the scans (streamed: no list of all of them in memory)
    db.query(ProvisionRef).delete()
    provision_rows = ({"document_id": did, "code": c[:12], "number": n[:16]}
                      for did, ps in db.query(CitationScan.document_id, CitationScan.provisions)
                      .filter(CitationScan.provisions.isnot(None)).yield_per(2000) for c, n in ps or [])
    provisions = 0
    for part in chunks(provision_rows, 5000):
        db.execute(ProvisionRef.__table__.insert(), part)
        provisions += len(part)
    db.execute(text("UPDATE documents SET cited_by = 0 WHERE kind = 'judgment' AND workspace_id IS NULL"))
    if IS_PG:
        db.execute(text("UPDATE documents d SET cited_by = x.n FROM (SELECT cited_id, count(*) n FROM citation_edges "
                        "GROUP BY cited_id) x WHERE d.id = x.cited_id"))
    else:
        for did, n in Counter(b for _, b in edges).items():
            db.execute(text("UPDATE documents SET cited_by = :n WHERE id = :i"), {"n": n, "i": did})
    db.commit()
    top = db.query(Document.id, Document.meta, Document.cited_by).filter(Document.cited_by > 0) \
        .order_by(Document.cited_by.desc()).limit(10).all()
    db.close()
    return {"read": scanned, "judgments": len(rows), "judgments_read": len(read_ids), "edges": len(edges),
            "edges_with_treatment": sum(1 for v in edges.values() if v[0]), "cases": len(case_rows),
            "cases_not_in_library": sum(1 for c in case_rows if not c["document_id"]),
            "parallel_joins": joined, "matched_by": dict(how), "provision_refs": provisions,
            "cited_at_least_once": len({b for _, b in edges}), "seconds": round(time.time() - t0, 1),
            "match_seconds": round(t1 - t0, 1),
            "top": [((m or {}).get("title", "")[:50], (m or {}).get("decision_date", "")[:4], n) for _, m, n in top],
            "peak_memory_mb": peak_mb()}


def chunks(rows, n: int):
    part = []
    for r in rows:
        part.append(r)
        if len(part) == n:
            yield part
            part = []
    if part:
        yield part


def peak_mb() -> int | None:
    try:
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    except Exception:  # not on Windows
        return None


def lean_rows(db) -> list[tuple]:
    """(id, forum, title, decision date, SCR citation, neutral citation) of each library judgment: only what the graph
    needs, not the whole metadata."""
    if IS_PG:
        return [tuple(r) for r in db.execute(text(
            "SELECT id, meta->>'forum', meta->>'title', meta->>'decision_date', meta->>'scr_citation', "
            "meta->>'neutral_citation' FROM documents WHERE kind = 'judgment' AND workspace_id IS NULL"))]
    out = []
    for did, m in db.query(Document.id, Document.meta).filter(Document.kind == "judgment", Document.workspace_id.is_(None)):
        m = m or {}
        out.append((did, m.get("forum"), m.get("title"), m.get("decision_date"), m.get("scr_citation"), m.get("neutral_citation")))
    return out


if __name__ == "__main__":
    import json

    minutes = 24 * 60 if "--scan-all" in sys.argv else SCAN_MINUTES
    print(json.dumps(build(minutes), indent=1, ensure_ascii=False, default=str))
    sys.exit(0)
