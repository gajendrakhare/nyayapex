"""Proposition-level citator: what a judgment holds, and how later judgments in the library treated each holding.

No single "good law / bad law" label: one judgment can stand on one proposition and be overruled on another.

Three layers, each checkable:
1. Propositions - the holdings of the judgment, each with a quote that must appear word for word in it (else dropped).
2. Treatment - every later library judgment that cites it, read around the citation: which proposition it deals with,
   what it did (followed, distinguished, doubted, referred, overruled ...), with a quote that must appear in the
   citing text, and the citing page and paragraph.
3. Hierarchy - done in code, not by the model: "overruled" counts only when the later court could overrule it
   (higher court, or a larger bench of the same court, decided later). Otherwise it is shown as a doubt to check.

Not an outcome prediction or risk score (SC AI Regulations): a source-linked research aid for the advocate to read.
"""

from __future__ import annotations

import re
from collections import defaultdict

from sqlalchemy import text
from sqlalchemy.orm import Session

from .. import citegraph
from ..db import IS_PG
from ..models import CitationEdge, Document, Passage
from . import llm

MAX_CITING = 36          # later judgments read per report (SC first, newest first)
WINDOWS_PER_DOC = 3      # citing passages read per later judgment
SPAN = 550               # characters each side of the citation given to the model
BATCH = 12               # mentions per model call

TREATMENTS = ("followed", "applied", "approved", "explained", "distinguished", "doubted", "referred",
              "not_followed", "overruled", "noted_overruled", "mentioned", "about_other_case")
POSITIVE = {"followed", "applied", "approved", "explained"}
NEGATIVE = {"doubted", "referred", "not_followed"}
TREATMENT_LABEL = {"followed": "Followed", "applied": "Applied", "approved": "Approved", "explained": "Explained",
                   "distinguished": "Distinguished", "doubted": "Doubted", "referred": "Referred to a larger bench",
                   "not_followed": "Not followed", "overruled": "Overruled", "mentioned": "Cited",
                   "noted_overruled": "Records it as overruled elsewhere",
                   "overruled_unconfirmed": "Overruling indicated (bench not confirmed)",
                   "disapproved": "Disapproved (could not overrule)"}

DAWOODI_BOHRA = ("A bench can overrule only a smaller bench of the same court; a bench of equal strength that disagrees "
                 "must refer the question to a larger bench (Central Board of Dawoodi Bohra Community v. State of "
                 "Maharashtra, (2005) 2 SCC 673).")


# ---------- Court and bench ----------

def forum(d: Document) -> str:
    m = d.meta or {}
    f = m.get("forum")
    if f:
        return "HC" if f not in ("SC", "NCLAT", "NCLT") else f
    court = m.get("court") or ""
    return "SC" if "Supreme" in court or not court else "HC" if "High Court" in court else court[:20]


RANK = {"SC": 3, "HC": 2, "NCLAT": 2, "NCLT": 1}
FORUM_NAME = {"SC": "Supreme Court", "HC": "High Court", "NCLAT": "NCLAT", "NCLT": "NCLT"}
# "[G.S. SINGHVI AND SUDHANSU JYOTI MUKHOPADHAYA, JJ.]"; older reports "(B. P. SINHA, C.J., S.J. IMAM, ... JJ.)"; OCR noise
SCR_BENCH = re.compile(r"[\[(]\s*([A-Z][^\[\]()]{2,600}?)[,\s]*\b(?:J\s?J|J|CJI)\s*\.?\s*[\])Jl1|]")
NOT_A_NAME = {"CJI", "J", "JJ", "CJ", "C1", "CI", "CJL"}


def _count_names(inner: str) -> int:
    parts = [p.strip(" .") for p in re.split(r",|\band\b|&", inner, flags=re.I)]
    return sum(1 for p in parts if len(re.sub(r"[^A-Za-z]", "", p)) > 2
               and re.sub(r"[^A-Za-z0-9]", "", p).upper() not in NOT_A_NAME)


def bench_sizes(db: Session, docs: list[Document]) -> dict[int, int | None]:
    """Number of judges on the bench. SC (e-SCR): the bench line under the title, e.g. "[G.S. SINGHVI AND
    SUDHANSU JYOTI MUKHOPADHAYA, JJ.]". High Court / tribunal: the judges or members in the metadata."""
    out: dict[int, int | None] = {}
    sc = []
    for d in docs:
        m = d.meta or {}
        if forum(d) == "SC":
            sc.append(d.id)
        else:
            names = m.get("judges") or m.get("members") or ""
            out[d.id] = _count_names(names) or None
    if sc:
        # first passages: an e-SCR PDF can open with the end of the previous case on the same report page, so the
        # bench line looked for is the one after this case's own name
        heads: dict[int, str] = defaultdict(str)
        for did, body in db.query(Passage.document_id, Passage.text).filter(Passage.document_id.in_(sc), Passage.idx < 3) \
                .order_by(Passage.document_id, Passage.idx):
            heads[did] += " " + body
        titles = {d.id: citegraph.split_parties((d.meta or {}).get("title") or "")[0] for d in docs}
        for did in sc:
            head = heads.get(did, "")[:9000]
            words = [w for w in re.findall(r"[A-Za-z]{4,}", titles.get(did, ""))][:2]
            at = 0
            if words:
                hit = re.search(r"\W+".join(map(re.escape, words)), head, re.I)
                at = hit.start() if hit else 0
            counts = [_count_names(m.group(1)) for m in SCR_BENCH.finditer(head, at, at + 3000)]
            if not counts:
                counts = [_count_names(m.group(1)) for m in SCR_BENCH.finditer(head)][:1]
            out[did] = max(counts) if counts and max(counts) else None
    return out


def can_overrule(citing: Document, cited: Document, sizes: dict[int, int | None]) -> tuple[bool | None, str]:
    """(True / False / None = cannot tell, reason). Decided by rules, never by the model."""
    fa, fb = forum(citing), forum(cited)
    ra, rb = RANK.get(fa, 2), RANK.get(fb, 2)
    if ra < rb or (ra == rb and fa != fb):
        return False, f"A {FORUM_NAME.get(fa, fa)} decision cannot overrule a {FORUM_NAME.get(fb, fb)} judgment."
    if ra > rb:
        return True, f"Decided by the {FORUM_NAME.get(fa, fa)}, a higher court."
    da, db_ = (citing.meta or {}).get("decision_date") or "", (cited.meta or {}).get("decision_date") or ""
    if da and db_ and da <= db_:
        return False, "The citing judgment is not later in time."
    na, nb = sizes.get(citing.id), sizes.get(cited.id)
    if not na or not nb:
        return None, "Bench strength of one of the judgments could not be read - check before relying on it."
    if na > nb:
        return True, f"A bench of {na} judges overruling a bench of {nb}."
    return False, f"A bench of {na} cannot overrule a bench of {nb}. {DAWOODI_BOHRA}"


# ---------- Text helpers ----------

def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def quote_in(quote: str, source: str) -> bool:
    q = _norm(quote)
    return len(q) >= 20 and q in _norm(source)


PARA_START = re.compile(r"(?:^|(?<=[\s\"'.;:]))(\d{1,3})\.\s+(?=[A-Z(\"'])")
CITED_PARA = re.compile(r"\bpara(?:graph)?s?\.?\s*(?:nos?\.?\s*)?(\d{1,3}(?:\s*(?:,|and|to|&|-)\s*\d{1,3}){0,6})", re.I)
PAGE_MARK = re.compile(r"\[p\.(\d+)\]")


def _para_before(body: str, pos: int) -> int | None:
    nums = [int(m.group(1)) for m in PARA_START.finditer(body[:pos]) if 0 < int(m.group(1)) < 500]
    return nums[-1] if nums else None


# ---------- 1. Propositions ----------

HOLDING_HINT = re.compile(r"\b(held|we hold|hold that|answer(?:ed)? the reference|in conclusion|to sum up|summar|"
                          r"conclusions?|overruled?|law laid down|ratio)\b", re.I)

PROPOSITIONS_SYSTEM = """You read an Indian court judgment and list the distinct legal propositions it lays down (its
holdings / ratio), not the facts and not the arguments.

Rules:
- At most 6 propositions, the most important first. Each is one plain sentence of law ("Section 41 CrPC requires ...").
- For each, copy a supporting quote of 12 to 50 words EXACTLY, character for character, from the text given
  (headnote or judgment). Do not join sentences or change words. If you cannot quote it, leave the proposition out.
- Include a proposition that this judgment overruled an earlier decision, naming that decision.
- No predictions, no views on whether the judgment is right."""

PROP_SCHEMA = {"type": "object", "properties": {"propositions": {"type": "array", "items": {
    "type": "object", "properties": {"proposition": {"type": "string"}, "quote": {"type": "string"}}}}}}


def propositions(db: Session, d: Document) -> list[dict]:
    ps = db.query(Passage.idx, Passage.page_start, Passage.text).filter(Passage.document_id == d.id).order_by(Passage.idx).all()
    if not ps:
        return []
    pick = list(ps[:3]) + list(ps[-2:])
    pick += [p for p in ps[3:-2] if HOLDING_HINT.search(p.text)][:6]
    seen, chosen = set(), []
    for p in sorted(pick, key=lambda p: p.idx):
        if p.idx not in seen:
            seen.add(p.idx)
            chosen.append(p)
    body = "\n\n".join(f"[p.{p.page_start}] {p.text}" for p in chosen)[:16000]
    title = (d.meta or {}).get("title") or d.filename
    res = llm.ask(db, feature="citator", system=PROPOSITIONS_SYSTEM, user=f"Judgment: {title}\n\n{body}",
                  schema=PROP_SCHEMA, smart=True, effort="low", max_tokens=8000)
    out = []
    for item in (res or {}).get("propositions", [])[:6]:
        q = (item.get("quote") or "").strip()
        src = next((p for p in chosen if quote_in(q, p.text)), None)
        if not src or not (item.get("proposition") or "").strip():
            continue  # not traceable to the judgment's own words: not shown
        out.append({"n": len(out) + 1, "proposition": item["proposition"].strip(), "quote": q, "page": src.page_start})
    return out


# ---------- 2. Later judgments that cite it ----------

OVER_RX = re.compile(r"\bover-?\s?rul(?:ed|ing|e)\b", re.I)
DOUBT_RX = re.compile(r"\b(?:doubted|per incuriam|larger bench|reconsider|not (?:good|correct) law|cannot agree)", re.I)
ANY_RX = re.compile(r"\b(?:follow(?:ed|ing)|affirm|relied|approv|reiterat|distinguish|explain|applied|overrul|over-rul|doubt)", re.I)


COMMON_NAMES = {"singh", "kumar", "sharma", "gupta", "verma", "yadav", "khan", "reddy", "prasad", "agarwal", "aggarwal",
                "mishra", "pandey", "tiwari", "chandra", "kumari", "ahmed", "ahmad", "mohammed", "mohammad", "nathan",
                "swamy", "krishnan", "srivastava", "chauhan", "thakur", "malhotra", "bhatia", "chaudhary", "choudhary",
                "jain", "shah", "patel", "rao", "naidu", "nair", "pillai", "menon", "iyer", "das", "ghosh", "banerjee",
                "mukherjee", "chatterjee", "limited", "private", "company", "corporation", "association", "society",
                "union", "india", "state", "government", "bank", "commissioner", "officer", "director", "secretary"}


def _distinct(name: str) -> bool:
    """Good enough to search the whole library with: two words, or one uncommon word."""
    return " " in name or name not in COMMON_NAMES


def _names(d: Document) -> list[str]:
    """Ways later judgments name this one: the petitioner's distinctive words ("kharak singh", "suresh kumar"),
    and for an office-holder petitioner the usual short form ("Additional District Magistrate, Jabalpur" -> "adm jabalpur")."""
    m = d.meta or {}
    pet = citegraph.split_parties(m.get("title") or "")[0]
    out = []
    words = [w for w in re.findall(r"[a-z0-9]+", pet.lower()) if w not in citegraph.NOISE and len(w) > 1]
    if words[:2] and max(map(len, words[:2])) >= 4:
        out.append(" ".join(words[:2]))
    if len(words) >= 2 and len(words[-1]) >= 6 and words[-1] not in COMMON_NAMES and words[-1] not in out:
        out.append(words[-1])
    head, _, place = pet.partition(",")
    caps = re.findall(r"[A-Za-z]+", head)
    rest = re.findall(r"[A-Za-z]+", place)
    if len(caps) >= 3 and rest:
        out.append("".join(w[0] for w in caps).lower() + " " + rest[0].lower())
    return out


def _patterns(d: Document) -> tuple[list[re.Pattern], list[str]]:
    m = d.meta or {}
    cites = [c for c in (m.get("neutral_citation"), m.get("scr_citation")) if c]
    rxs = [re.compile(r"\W*".join(re.escape(t) for t in re.findall(r"[A-Za-z0-9]+", c)), re.I) for c in cites]
    names = _names(d)
    rxs += [re.compile(r"\b" + r"\W+".join(re.escape(w) for w in n.split()) + r"\b", re.I) for n in names]
    return rxs, names


NEAR_CHARS = 260


def _window(body: str, hit: re.Match) -> tuple[str, int]:
    """The excerpt with the target marked « », and how strongly it shows a treatment of the target: an
    "overruled" right next to it counts more than one elsewhere in the excerpt (which may be about another case)."""
    a, b = max(0, hit.start() - SPAN), min(len(body), hit.end() + SPAN)
    near = body[max(0, hit.start() - 120): hit.end() + NEAR_CHARS]
    whole = body[a:b]
    window = re.sub(r"\s+", " ", body[a:hit.start()] + "«" + hit.group() + "»" + body[hit.end():b]).strip()
    score = (5 if OVER_RX.search(near) else 4 if DOUBT_RX.search(near) else 3 if OVER_RX.search(whole)
             else 2 if ANY_RX.search(near) else 1 if ANY_RX.search(whole) else 0)
    return window, score


def mentions(db: Session, d: Document) -> tuple[list[dict], list[Document], int]:
    """Windows of later library judgments around their mention of `d`. Returns (mentions, citing docs, total citing).
    Later judgments come from the citation graph, from passages quoting its citation, and from passages that name it
    next to the word "overruled" anywhere in the library (an overruling judgment may cite it only by SCC/AIR)."""
    ids = {i for (i,) in db.query(CitationEdge.citing_id).filter(CitationEdge.cited_id == d.id)}
    rxs, names = _patterns(d)
    m = d.meta or {}
    cites = [c for c in (m.get("neutral_citation"), m.get("scr_citation")) if c]
    terms = cites + names
    over_ids: set[int] = set()
    if IS_PG:
        for c in cites:
            ids |= {i for (i,) in db.execute(text(
                "SELECT DISTINCT p.document_id FROM passages p WHERE p.workspace_id IS NULL AND p.document_id <> :d "
                "AND p.tsv @@ phraseto_tsquery('english', :t) LIMIT 300"), {"d": d.id, "t": c})}
        for n in [n for n in names if _distinct(n)]:
            over_ids |= {i for (i,) in db.execute(text(
                "SELECT DISTINCT p.document_id FROM passages p WHERE p.workspace_id IS NULL AND p.document_id <> :d "
                "AND p.tsv @@ phraseto_tsquery('english', :n) "
                "AND (p.tsv @@ to_tsquery('english', 'overrul:*') OR p.text ILIKE '%over-rul%') LIMIT 60"), {"d": d.id, "n": n})}
    ids |= over_ids
    ids.discard(d.id)
    when = m.get("decision_date") or ""
    found = db.query(Document).filter(Document.id.in_(ids), Document.kind == "judgment",
                                      Document.workspace_id.is_(None)).all() if ids else []
    docs = [x for x in found if not when or not (x.meta or {}).get("decision_date") or (x.meta or {})["decision_date"] > when]
    total = len(docs)
    # judgments that name it next to "overruled" first, then Supreme Court, newest first
    docs.sort(key=lambda x: (x.id in over_ids, RANK.get(forum(x), 2), (x.meta or {}).get("decision_date") or ""), reverse=True)
    docs = docs[:MAX_CITING]
    by_doc: dict[int, list] = defaultdict(list)
    if docs and IS_PG and terms:
        cond = " OR ".join(f"tsv @@ phraseto_tsquery('english', :t{i})" for i in range(len(terms)))
        rows = db.execute(text(f"SELECT document_id, page_start, text FROM passages WHERE document_id = ANY(:ids) AND ({cond}) "
                               "ORDER BY document_id, idx"), {"ids": [x.id for x in docs], **{f"t{i}": t for i, t in enumerate(terms)}}).all()
        for r in rows:
            by_doc[r.document_id].append(r)
    elif docs:
        for r in db.query(Passage.document_id, Passage.page_start, Passage.text).filter(
                Passage.document_id.in_([x.id for x in docs])).order_by(Passage.document_id, Passage.idx):
            by_doc[r.document_id].append(r)
    out: list[dict] = []
    for x in docs:
        cands = []
        for order, p in enumerate(by_doc.get(x.id, [])):
            best = None
            for rx in rxs:
                for hit in rx.finditer(p.text):
                    window, sc = _window(p.text, hit)
                    if not best or sc > best[0]:
                        best = (sc, hit, window)
            if best:
                cands.append((best[0], order, p, best[1], best[2]))
        # the passages that say what was done with it (overruled > doubted > followed ...), in reading order
        keep = WINDOWS_PER_DOC + (1 if x.id in over_ids else 0)
        for sc, order, p, hit, window in sorted(sorted(cands, key=lambda c: (-c[0], c[1]))[:keep], key=lambda c: c[1]):
            pages = PAGE_MARK.findall(p.text[:hit.start()])
            out.append({"id": len(out) + 1, "doc": x, "window": window, "page": int(pages[-1]) if pages else p.page_start,
                        "para": _para_before(p.text, hit.start()),
                        "cited_paras": ", ".join(dict.fromkeys(g.group(1) for g in CITED_PARA.finditer(window)))[:60] or None})
    return out, docs, total


# ---------- 3. What each later judgment did ----------

TREATMENT_SYSTEM = """You are given the propositions laid down by an EARLIER Indian judgment (the "target") and numbered
excerpts from LATER judgments that cite it. For each excerpt say what the later judgment did with the target.

treatment - one of:
followed | applied | approved | explained | distinguished | doubted | referred (sent to a larger bench) |
not_followed | overruled (THIS later judgment overrules the target) | noted_overruled (the later judgment only
records that the target was overruled, or "stood impliedly overruled", by some other decision) | mentioned (cited
without comment) | about_other_case (the excerpt's treatment words are about some other case, not the target).
proposition - the number of the target proposition it deals with, or 0 if none fits / it is about the judgment generally.
quote - copy EXACTLY, character for character, the 8-40 words of the excerpt that show the treatment.

The target's name or citation is marked «like this» in each excerpt; judge the treatment of the marked case only.
In headnote lists such as "A v. B (2014) 1 SCC 1 - overruled; C v. D - relied on", the word after a case applies to
that case. Judge only from the excerpt. "The target overruled X" means the target did the overruling: that is not "overruled".
A later bench saying it "cannot agree" and referring the matter is "referred", not "overruled". Do not guess."""

TREAT_SCHEMA = {"type": "object", "properties": {"items": {"type": "array", "items": {"type": "object", "properties": {
    "id": {"type": "integer"}, "treatment": {"type": "string", "enum": list(TREATMENTS)},
    "proposition": {"type": "integer"}, "quote": {"type": "string"}}}}}}


def classify(db: Session, d: Document, props: list[dict], ms: list[dict]) -> dict[int, dict]:
    title = (d.meta or {}).get("title") or d.filename
    plist = "\n".join(f"{p['n']}. {p['proposition']}" for p in props) or "(none extracted: use 0)"
    out: dict[int, dict] = {}
    for i in range(0, len(ms), BATCH):
        part = ms[i:i + BATCH]
        ex = "\n\n".join(f"[{x['id']}] {(x['doc'].meta or {}).get('title', '')} ({((x['doc'].meta or {}).get('decision_date') or '')[:4]}):\n"
                         f"{x['window']}" for x in part)
        res = llm.ask(db, feature="citator", system=TREATMENT_SYSTEM,
                      user=f"Target: {title}\nTarget propositions:\n{plist}\n\nExcerpts:\n{ex}",
                      schema=TREAT_SCHEMA, smart=True, effort="low", max_tokens=10000)
        for it in (res or {}).get("items", []):
            out[it.get("id")] = it
    return out


# ---------- Report ----------

STATUS_ORDER = ["Overruled", "Overruling indicated - verify", "Doubted / referred", "Followed", "Distinguished only",
                "No later treatment in library"]


def _status(events: list[dict]) -> str:
    kinds = {e["treatment"] for e in events}
    if "overruled" in kinds:
        return "Overruled"
    if kinds & {"overruled_unconfirmed", "noted_overruled"}:
        return "Overruling indicated - verify"
    if kinds & (NEGATIVE | {"disapproved"}):
        return "Doubted / referred"
    if kinds & POSITIVE:
        return "Followed"
    if "distinguished" in kinds:
        return "Distinguished only"
    return "No later treatment in library"


def _card(x: Document, sizes: dict) -> dict:
    m = x.meta or {}
    return {"id": x.id, "title": m.get("title") or x.filename, "date": m.get("decision_date"),
            "citation": m.get("neutral_citation") or m.get("scr_citation") or m.get("case_no"),
            "forum": FORUM_NAME.get(forum(x), forum(x)), "bench": sizes.get(x.id), "source_url": m.get("source_url")}


def report(db: Session, d: Document) -> dict:
    props = propositions(db, d)
    ms, citing, total = mentions(db, d)
    sizes = bench_sizes(db, [d, *citing])
    labels = classify(db, d, props, ms) if ms else {}
    by_prop: dict[int, list[dict]] = defaultdict(list)
    unverified = 0
    for x in ms:
        it = labels.get(x["id"])
        if not it or it.get("treatment") in (None, "about_other_case"):
            continue
        t, q = it["treatment"], (it.get("quote") or "").strip()
        verified = quote_in(q, x["window"])
        if not verified:
            unverified += 1
            if t != "mentioned":
                t, q = "mentioned", ""  # a treatment we cannot show in the later judgment's words is not reported
        rule = None
        if t == "overruled":
            ok, rule = can_overrule(x["doc"], d, sizes)
            t = "overruled" if ok else "overruled_unconfirmed" if ok is None else "disapproved"
        n = it.get("proposition") or 0
        by_prop[n if any(p["n"] == n for p in props) else 0].append({
            "treatment": t, "label": TREATMENT_LABEL[t], "by": _card(x["doc"], sizes), "page": x["page"],
            "para": x["para"], "cited_paras": x["cited_paras"], "quote": q, "rule": rule})
    # one row per later judgment and proposition: keep the strongest reading
    weight = {"overruled": 6, "overruled_unconfirmed": 5, "noted_overruled": 5, "disapproved": 4, "referred": 4, "doubted": 4, "not_followed": 4,
              "distinguished": 2, "followed": 3, "applied": 3, "approved": 3, "explained": 2, "mentioned": 0}
    for n, evs in by_prop.items():
        best: dict[int, dict] = {}
        for e in evs:
            k = e["by"]["id"]
            if k not in best or weight[e["treatment"]] > weight[best[k]["treatment"]]:
                best[k] = e
        by_prop[n] = sorted(best.values(), key=lambda e: e["by"]["date"] or "", reverse=True)
    rows = [{**p, "status": _status(by_prop.get(p["n"], [])), "treatments": by_prop.get(p["n"], [])} for p in props]
    general = by_prop.get(0, [])
    return {
        "judgment": _card(d, sizes),
        "propositions": rows,
        "general": general,
        "general_status": _status(general) if general else None,
        "citing_total": total, "citing_read": len(citing), "mentions_read": len(ms),
        "unverified_dropped": unverified,
        "hierarchy_note": DAWOODI_BOHRA,
        "note": ("Built from the Nyay Apex library only (Supreme Court, Delhi High Court, NCLAT). Each proposition and each "
                 "treatment is shown with a quote that was checked word for word against the judgment; anything that "
                 "could not be checked is left out. Whether a later court could overrule is decided by court and bench "
                 "strength, not by AI. Judgments outside the library, later statutory amendments and reviews/curatives "
                 "are not covered. AI-assisted: read the linked judgments before relying on any proposition."),
    }
