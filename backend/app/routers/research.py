"""Legal Research, Precedent Validator, Courtroom Assistant, Citation Manager.

Research runs over the library of judgments uploaded to Document Intelligence.
Hooking up the full SC corpus is pending the build-vs-license decision (PRD section 14).
"""

import csv
import io
import re
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from typing import Literal

from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..auth import member, require_types
from ..config import settings
from ..db import get_db
from collections import Counter

from sqlalchemy import text

from .. import citegraph
from ..db import IS_PG
from ..models import CitationEdge, CitationRef, CitedCase, Document, Passage, SavedCitation, UsageLog, User
from ..services import access, ai_log, citation_intel, citator, legal_hindi, llm, ratelimit, tribunal
from ..services.citations import find_citations, ident, normalize
from ..services.prompts import CITIZEN_RESEARCH_SYSTEM, COURTROOM_SYSTEM, RESEARCH_SYSTEM
from ..services.retrieval import SearchFilters, passages_citing, provision_variants, search
from .law import lookup_references

router = APIRouter(prefix="/api", tags=["research"])


def _excerpts(db: Session, hits) -> str:
    labels = _label(db, hits)
    return "\n\n".join(f"[{labels[c.id]} p.{c.page_start}-{c.page_end}]\n{c.text[:3500]}" for c, _ in hits)


def _snippet(body: str, terms: list[str], size: int = 420) -> str:
    """The part of the passage where the searched words are, not just its opening."""
    body = re.sub(r"\[p\.\d+\]\s*", "", body).strip()
    low = body.lower()
    at = min((i for i in (low.find(t) for t in terms) if i >= 0), default=0)
    start = max(0, at - 120)
    if start:
        space = body.find(" ", start)
        start = space + 1 if 0 <= space < at else start
    return ("… " if start else "") + body[start:start + size].strip() + (" …" if start + size < len(body) else "")


def _search_terms(query: str) -> list[str]:
    return [t for t in dict.fromkeys(re.findall(r"[a-z0-9]{3,}", query.lower()))
            if t not in {"the", "and", "for", "with", "that", "this", "from", "was", "are", "can", "when", "what", "under", "section", "article"}][:12]


def _sources(db: Session, hits, query: str = "") -> list[dict]:
    terms = _search_terms(query)
    docs = {d.id: d for d in db.query(Document).filter(Document.id.in_({c.document_id for c, _ in hits}))}
    out = []
    for c, s in hits:
        d = docs.get(c.document_id)
        m = (d.meta or {}) if d else {}
        out.append({
            "document_id": c.document_id, "document": m.get("title") or (d.filename if d else ""),
            "library": "public" if d and d.workspace_id is None else "private",
            "scr_citation": m.get("scr_citation"), "neutral_citation": m.get("neutral_citation"),
            "decision_date": m.get("decision_date"), "source_url": m.get("source_url"),
            "pages": [c.page_start, c.page_end], "score": round(s, 2),
            "snippet": _snippet(c.text, terms),
            "judges": m.get("judges"),
            "citations": [x["citation"] for x in find_citations(c.text)][:5],
            "matched_by": getattr(c, "matched_by", []),
            **(tribunal.label(m) if d and d.kind == "judgment" else {}),
        })
    return out


def _label(db: Session, hits) -> dict[int, str]:
    """Excerpt labels Claude cites: case name + citation for library judgments, doc:ID otherwise."""
    docs = {d.id: d for d in db.query(Document).filter(Document.id.in_({c.document_id for c, _ in hits}))}
    labels = {}
    for c, _ in hits:
        d = docs.get(c.document_id)
        m = (d.meta or {}) if d else {}
        cite = m.get("neutral_citation") or m.get("scr_citation")
        if d and d.kind == "judgment" and tribunal.forum_of(m) != "SC":
            labels[c.id] = f"{m.get('title') or d.filename}, {tribunal.forum_of(m)} {m.get('case_no') or ''} ({m.get('decision_date') or 'date n/a'})".replace("  ", " ")
        else:
            labels[c.id] = f"{m.get('title')}, {cite}" if d and d.kind == "judgment" and cite else f"doc:{c.document_id}"
    return labels


class ResearchQuery(BaseModel):
    query: str
    deep: bool = False
    ai: bool = True
    year_from: int | None = Field(None, ge=1900, le=2100)
    year_to: int | None = Field(None, ge=1900, le=2100)
    judge: str = Field("", max_length=80)
    party: str = Field("", max_length=120)
    provision: str = Field("", max_length=80)
    sort: Literal["relevance", "newest", "oldest"] = "relevance"
    limit: int | None = Field(None, ge=1, le=30)
    lang: Literal["en", "hi"] = "en"  # answer language (plain-language answers for individual accounts)
    forum: Literal["", "SC", "DHC", "AHC", "PHHC", "MPHC", "BHC", "RHC", "GHC", "UKHC", "CHC", "MHC", "KARHC", "KERHC", "APHC", "TSHC", "PATHC", "ORIHC", "JHARHC", "CGHC", "GAUHC", "HPHC", "JKHC", "SKHC", "MEGHC", "MANHC", "TRIHC", "NCLAT", "NCLT"] = ""  # this court only


LANG_NAME = {"en": "English", "hi": "Hindi (Devanagari script; keep section numbers, case names and citations as written)"}


def _is_individual(user: User) -> bool:
    return bool(user.workspace and user.workspace.type == "individual")


@router.post("/research")
def research(body: ResearchQuery, user: User = Depends(member), db: Session = Depends(get_db)):
    query = " ".join(body.query.split())  # same question, same prompt -> local cache hit, 0 tokens
    filters = SearchFilters(body.year_from, body.year_to, body.judge, body.party, body.provision, body.forum)
    # Provisions named in the question ("438 CrPC", "Article 21"): verbatim text from the bare-act library
    expanded, english = legal_hindi.expand(query)  # Hindi / Hinglish legal terms -> the judgments' English words
    statutes = lookup_references(db, expanded, limit=3)
    # Old and new law are searched together: most case law on BNS 103 is written under IPC 302
    also = [f"{'Article' if c == 'COI' else 'Section'} {n} {c}" for s in statutes
            for c, n in provision_variants(db, f"{s['code']} {s['number']}" if s["code"] != "COI" else f"Article {s['number']}")[:3]
            if (c, n) != (s["code"], s["number"])]
    limit = body.limit or settings.research_sources
    # Date order is taken across the best 30 matches, not only the few that will be shown
    hits = search(db, " ".join([query, *also]), user.workspace_id, k=limit if body.sort == "relevance" else 30, filters=filters)
    sources = _sources(db, hits, query)
    if body.sort != "relevance":
        sources.sort(key=lambda s: s.get("decision_date") or "", reverse=body.sort == "newest")
        sources = sources[:limit]
    result = {"sources": sources, "statutes": statutes, "terms": _search_terms(expanded), "also_searched": english, "answer": None, "cost_usd": None,
              "filters_applied": filters.active()}
    if hits and body.ai:
        to_ai = hits[:settings.research_passages_to_ai]
        law_text = "".join(f"[{x['code']} s.{x['number']}{' - ' + x['title'] if x['title'] else ''}]\n{x['text'][:2500]}\n\n"
                           for x in statutes if x.get("text"))
        before = _last_usage_id(db, user.workspace_id)
        result["answer"] = llm.ask(
            db, feature="research_deep" if body.deep else "research",
            system=(CITIZEN_RESEARCH_SYSTEM.format(words=settings.research_answer_words, lang=LANG_NAME[body.lang]) if _is_individual(user)
                    else RESEARCH_SYSTEM.format(words=settings.research_answer_words)
                    + ("" if body.lang == "en" else f" Write the answer in {LANG_NAME[body.lang]}.")),
            user=(f"Statutory text:\n{law_text}" if law_text else "") + f"Excerpts:\n{_excerpts(db, to_ai)}\n\nResearch query: {query}",
            smart=body.deep, model=(settings.model_deep_research or None) if body.deep else None,
            effort=settings.deep_research_effort if body.deep else "low",
            # Quick answers skip thinking: otherwise it can use up the budget before the answer is written
            max_tokens=3000 if body.deep else 2000, think=body.deep, workspace_id=user.workspace_id)
        result["cost_usd"] = _cost_since(db, user.workspace_id, before)
        result["ai_log_id"] = ai_log.record(db, feature="research_deep" if body.deep else "research", output=result["answer"],
                                            user=user, prompt=query, sources=[f"{x['code']} s.{x['number']}" for x in statutes if x.get("text")]
                                            + ai_log.source_labels(result["sources"][:len(to_ai)]))
    return result


def _last_usage_id(db: Session, workspace_id: int) -> int:
    return db.query(func.coalesce(func.max(UsageLog.id), 0)).filter(UsageLog.workspace_id == workspace_id).scalar()


def _cost_since(db: Session, workspace_id: int, after_id: int) -> float:
    """What the call just made cost (0 when served from the local cache)."""
    return round(db.query(func.coalesce(func.sum(UsageLog.cost_usd), 0.0))
                 .filter(UsageLog.workspace_id == workspace_id, UsageLog.id > after_id).scalar(), 5)


class CourtQuery(BaseModel):
    query: str
    case_id: int | None = None  # answer from this matter's record first, then the library


@router.post("/courtroom")
def courtroom(body: CourtQuery, user: User = Depends(require_types("advocate", "firm")), db: Session = Depends(get_db)):
    case = access.case_for(db, user, body.case_id) if body.case_id else None
    hits = search(db, body.query, user.workspace_id, k=4)
    if case:
        own = [d for (d,) in db.query(Document.id).filter(Document.case_id == case.id, Document.superseded.is_(False))]
        record = search(db, body.query, user.workspace_id, own, k=2) if own else []
        seen = {p.id for p, _ in record}
        hits = (record + [h for h in hits if h[0].id not in seen])[:5]
    if not hits:
        return {"answer": "No authority in your library.", "sources": []}
    answer = llm.ask(db, feature="courtroom", system=COURTROOM_SYSTEM,
                     user=f"Excerpts:\n{_excerpts(db, hits)}\n\nBench question: {body.query}",
                     smart=False, effort="low", max_tokens=800, think=False, workspace_id=user.workspace_id)
    sources = _sources(db, hits, body.query)
    log_id = ai_log.record(db, feature="courtroom", output=answer, user=user, prompt=body.query, case_id=case.id if case else None,
                           sources=ai_log.source_labels(sources))
    return {"answer": answer, "sources": sources, "ai_log_id": log_id}


class ValidityIn(BaseModel):
    document_ids: list[int] = Field(max_length=30)


def treatment_status(v: Counter) -> str:
    """Status from how many citing judgments used each kind of word. One stray "overruled" near a much-followed
    judgment's name (it usually overruled something else) must not flip it, so proportions decide."""
    total = sum(v.values())
    if not total:
        return "Unverified"
    against = v["Overruled"] + v["Doubtful"]
    if v["Overruled"] >= 3 and v["Overruled"] / total >= 0.4:
        return "Overruled"
    if against >= 2 and against / total >= 0.15:
        return "Mixed"  # treated differently by later benches: read them
    if v["Good Law"] >= 2 and v["Good Law"] / total >= 0.5:
        return "Good Law"
    if v["Distinguished"] >= max(1, v["Good Law"]):
        return "Distinguished"
    return "Unverified"


# citation-graph labels (app.citegraph) as validator statuses
GRAPH_STATUS = {"overruled": "Overruled", "doubted": "Doubtful", "referred": "Doubtful", "distinguished": "Distinguished",
                "followed": "Good Law"}
NEGATIVE = ("overruled", "doubted", "referred")




def _treatments_by_name(db: Session, d: Document, citing_ids: list[int]) -> Counter:
    """How later judgments that cite `d` (citation graph) describe it, read next to its name. A word counts only when no
    other case name stands between it and this one, so "X overruled Y" is not read as X being overruled."""
    if not IS_PG or not citing_ids:
        return Counter()
    pet = citegraph.split_parties((d.meta or {}).get("title") or "")[0]
    words = [w for w in re.findall(r"[a-z0-9]+", pet.lower()) if w not in citegraph.NOISE and len(w) > 1][:2]
    if not words or max(len(w) for w in words) < 4:
        return Counter()
    name_rx = re.compile(r"\W+".join(re.escape(w) for w in words), re.I)
    rows = db.execute(text("SELECT document_id, text FROM passages WHERE document_id = ANY(:ids) "
                           "AND tsv @@ phraseto_tsquery('english', :n) LIMIT 400"), {"ids": citing_ids[:200], "n": " ".join(words)}).all()
    found: dict[int, set] = {}
    for did, body in rows:
        flat = re.sub(r"\s+", " ", body)
        for hit in name_rx.finditer(flat):
            # the graph's rule: the word must act on this name ("X, which overruled Y" does not mark X)
            label = citegraph.label_near_name(flat, hit.start(), hit.end())
            if label:
                found.setdefault(did, set()).add(GRAPH_STATUS[label])
    return Counter(s for statuses in found.values() for s in statuses)  # one vote per citing judgment and status


@router.get("/judgments/{doc_id}/citations")
def judgment_citations(doc_id: int, _: User = Depends(member), db: Session = Depends(get_db)):
    """Precedent graph of one library judgment: the judgments it cites and those that cite it (citation graph)."""
    d = db.get(Document, doc_id)
    if not d or d.kind != "judgment" or d.workspace_id is not None:
        raise HTTPException(404, "Judgment not found in the library.")

    def card(x: Document, treatment: str | None = None, quote: str | None = None) -> dict:
        m = x.meta or {}
        return {"id": x.id, "title": m.get("title") or x.filename, "year": (m.get("decision_date") or "")[:4],
                "citation": m.get("neutral_citation") or m.get("scr_citation"), "cited_by": x.cited_by or 0,
                "treatment": treatment, "quote": quote, "court": citator.FORUM_NAME.get(citator.forum(x), citator.forum(x))}

    cited_by = db.query(Document, CitationEdge.treatment, CitationEdge.quote).join(CitationEdge, CitationEdge.citing_id == Document.id) \
        .filter(CitationEdge.cited_id == d.id).all()
    cites = db.query(Document, CitationEdge.treatment, CitationEdge.quote).join(CitationEdge, CitationEdge.cited_id == Document.id) \
        .filter(CitationEdge.citing_id == d.id).all()
    # negative treatment is weighed by court and bench (as in the citator): an "overruled" written by a lower court or a
    # smaller bench reports a decision, it does not overrule
    negative = [x for x, t, _ in cited_by if t in NEGATIVE]
    sizes = citator.bench_sizes(db, [d, *negative]) if negative else {}
    weight = {x.id: citator.can_overrule(x, d, sizes) for x in negative}
    # authorities it cites that are not in the library, known only by their citations
    outside = db.query(CitedCase, CitationRef.treatment, CitationRef.quote).join(CitationRef, CitationRef.case_id == CitedCase.id) \
        .filter(CitationRef.citing_id == d.id, CitedCase.document_id.is_(None)).order_by(CitedCase.cited_by.desc()).all()
    head = card(d)
    own = db.query(CitedCase).filter(CitedCase.document_id == d.id).order_by(CitedCase.cited_by.desc()).first()
    head["parallels"] = citation_intel.case_summary(db, own)["parallels"] if own else []
    refs = db.query(func.count(CitationRef.id)).filter(CitationRef.citing_id == d.id).scalar() or 0
    later = []
    for x, t, q in cited_by:
        c = card(x, t, q)
        if x.id in weight:
            c["binding"], c["binding_note"] = weight[x.id]
        later.append(c)
    later.sort(key=lambda c: c["year"], reverse=True)
    later.sort(key=lambda c: {"overruled": 0, "doubted": 1, "referred": 1}.get(c["treatment"], 2))  # negative treatment first
    relies = sorted((card(x, t, q) for x, t, q in cites), key=lambda c: -c["cited_by"])
    # the other direction: what this judgment itself overrules or doubts (in the library or known only by citation)
    overrules = [{"id": c["id"], "title": c["title"], "year": c["year"], "citation": c["citation"], "treatment": c["treatment"],
                  "quote": c["quote"]} for c in relies if c["treatment"] in NEGATIVE]
    overrules += [{"id": None, "title": c.case_name or c.citation, "year": str(c.year or ""), "citation": c.citation,
                   "treatment": t, "quote": q} for c, t, q in outside if t in NEGATIVE]
    return {"judgment": head, "cited_by": later, "overrules": overrules,
            "cites": relies,
            "not_in_library": [{"citation": c.citation, "parallels": c.parallels, "case_name": c.case_name, "year": c.year,
                                "cited_by": c.cited_by, "treatment": t, "quote": q} for c, t, q in outside[:80]],
            "unlinked_citations": len(outside) if refs else max(0, len(d.citations or []) - len(cites)),
            "note": "Links come from the citations in each judgment, matched to the library by citation number (and the "
                    "parallel citations judgments write with it) or by case name and year. Treatment labels are the word "
                    "written next to the citation; open the citing judgment to confirm."}


@router.post("/research/validity")
def research_validity(body: ValidityIn, user: User = Depends(member), db: Session = Depends(get_db)):
    """Subsequent treatment of each result, read from later judgments in the library that cite it. Uses citations only,
    so a judgment later judgments cite differently (e.g. only by SCC) shows as Unverified rather than as good law."""
    out = {}
    docs = db.query(Document).filter(Document.id.in_(body.document_ids), Document.kind == "judgment", Document.workspace_id.is_(None)).all()
    for d in docs:
        m = d.meta or {}
        cites = [c for c in (m.get("neutral_citation"), m.get("scr_citation")) if c]
        treatments, citing = [], set()
        idents = {ident(c) for c in cites}
        voted: set[tuple[int, str]] = set()
        for cite in cites:
            pattern = re.compile(r"\W*".join(re.escape(t) for t in re.findall(r"[A-Za-z0-9]+", cite)), re.I)
            for c in passages_citing(db, cite, user.workspace_id, d.id):
                if pattern.search(c.text):
                    citing.add(c.document_id)
                # only a word acting on this judgment's citation counts (graph rule), one vote per citing judgment
                for label, _, _ in citegraph.labels_for(c.text, idents):
                    if label and (c.document_id, GRAPH_STATUS[label]) not in voted:
                        voted.add((c.document_id, GRAPH_STATUS[label]))
                        treatments.append(GRAPH_STATUS[label])
        graph = [i for (i,) in db.query(CitationEdge.citing_id).filter(CitationEdge.cited_id == d.id)]
        by_name = _treatments_by_name(db, d, graph)
        labelled = Counter(GRAPH_STATUS[t] for (t,) in db.query(CitationEdge.treatment)
                           .filter(CitationEdge.cited_id == d.id, CitationEdge.treatment.isnot(None)))
        votes = Counter(treatments) + by_name + labelled
        status = treatment_status(votes)
        n = max(len(citing | set(graph)), d.cited_by or 0)
        out[d.id] = {"status": status, "cited_by": n, "citation": cites[0] if cites else None,
                     "treatments": {k: votes[k] for k in ("Good Law", "Distinguished", "Doubtful", "Overruled") if votes[k]},
                     "strength": "Frequently cited" if n >= 5 else "Moderately cited" if n >= 2 else "Rarely cited" if n == 1 else "Not cited in library"}
    return out


@router.get("/research/judgments/{doc_id}/citator")
def judgment_citator(doc_id: int, user: User = Depends(member), db: Session = Depends(get_db)):
    """Proposition-level citator: each holding of a library judgment and how later library judgments treated it,
    with checked quotes, page and paragraph; overruling judged by court and bench strength (services/citator.py)."""
    d = db.get(Document, doc_id)
    if not d or d.kind != "judgment" or d.workspace_id is not None:
        raise HTTPException(404, "Judgment not found in the library.")
    ratelimit.hit(f"citator:{user.id}", 40, 86400, "Daily limit for detailed citator reports reached. Try again tomorrow.")
    rep = citator.report(db, d)
    summary = "; ".join(f"P{p['n']}: {p['status']}" for p in rep["propositions"]) or "no propositions"
    rep["ai_log_id"] = ai_log.record(db, feature="citator", output=summary, user=user, document_id=d.id,
                                     prompt=f"citator {rep['judgment']['title']}",
                                     sources=[f"{e['by']['title']}, {e['by']['citation'] or ''} p.{e['page']}"
                                              for p in rep["propositions"] for e in p["treatments"]][:60])
    return rep


class PrecedentQuery(BaseModel):
    query: str


NEG_NEAR = re.compile(r"\bover-?rul(?:ed|ing)\b|\bper\s+incuriam\b|\bdoubted\b|\blarger\s+bench\b", re.I)
STRONG_NEAR = re.compile(r"\bover-?rul(?:ed|ing)\b|\bper\s+incuriam\b", re.I)
# e-SCR headnote lists ("(1994) 4 SCC 260 referred to Para 3.1 ...") label each authority themselves: the graph reads them
HEADNOTE_LIST = re.compile(r"\b(?:referred\s+to|relied\s+(?:up)?on|followed|distinguished|overruled|approved)\s+Para\b", re.I)
BEFORE_CHARS, AFTER_CHARS = 120, 220  # how far from the citation or name a loose "overruled" is looked for


def _cite_rx(citation: str) -> re.Pattern:
    return re.compile(r"\W*".join(re.escape(t) for t in re.findall(r"[A-Za-z0-9]+", citation)), re.I)


def _name_words(name: str) -> list[str]:
    """The first party's distinctive words (at most two), or [] when too common to search with."""
    pet = citegraph.split_parties(name or "")[0]
    words = [w for w in re.findall(r"[a-z0-9]+", pet.lower()) if w not in citegraph.NOISE and len(w) > 1][:2]
    return words if words and max(len(w) for w in words) >= 4 else []


def _name_rx(name: str) -> re.Pattern | None:
    """The first party's distinctive words, spaces optional ("Golak Nath" also finds "Golaknath")."""
    words = _name_words(name)
    return re.compile(r"\b" + r"\W*".join(re.escape(w) for w in words) + r"\b", re.I) if words else None


OTHER_PARTY = re.compile(r"\s(?:v\.?|vs\.?|versus)\s", re.I)
# a citation-shaped ending, also when OCR spoils the reporter ("(2013) 6 sec 195 ", "[1964] SCR 332 - ")
CITE_SHAPE_END = re.compile(r"(?:\(\d{4}\)|\[\d{4}\]|\b(?:AIR\s+)?\d{4})\s*\d{0,3}\s*[A-Za-z][A-Za-z.\s]{0,15}?\s*\d+[\s\-–—:,]*$")


def _cite_ends(text_: str) -> list[int]:
    return [c["offset"] + len(c["raw"]) for c in find_citations(text_)]


def _loose_words(flat: str, start: int, end: int) -> list[str]:
    """Negative words near the case at flat[start:end] that are not another case's: none with another case named
    between ("Kharak Singh ... [1964] SCR 332 - partly overruled. Maneka Gandhi v. ..." is Kharak Singh's), none
    written straight after another citation (a headnote label), and not inside an e-SCR headnote list."""
    lo, hi = max(0, start - BEFORE_CHARS), min(len(flat), end + AFTER_CHARS)
    if len(HEADNOTE_LIST.findall(flat[lo:hi])) >= 2:
        return []
    out = []
    before = flat[lo:start]
    for w in NEG_NEAR.finditer(before):
        between = before[w.end():]
        head = before[: w.start()]
        if OTHER_PARTY.search(between) or _cite_ends(between):
            continue
        tail = head[-120:]
        ends = _cite_ends(tail)
        if (ends and len(tail) - max(ends) <= 25) or CITE_SHAPE_END.search(tail):
            continue  # "(2013) 6 SCC 195 per incuriam": the previous citation's label
        out.append(w.group(0))
    after = flat[end:hi]
    for w in NEG_NEAR.finditer(after):
        between = after[: w.start()]
        cites_between = find_citations(between)
        # this case's own citation chain may follow its name; any other case named in between ends it
        if OTHER_PARTY.search(between) or any(c["offset"] > 90 for c in cites_between):
            continue
        out.append(w.group(0))
    return out


def _negative_nearby(db: Session, citing_ids: set[int], cite_rxs: list[re.Pattern], name_rxs: list[re.Pattern],
                     likes: list[str], cited_doc: Document | None, skip: set[int]) -> list[dict]:
    """Later judgments that say "overruled" / "doubted" near this case, one entry each:
    - kind "precise": the word acts on the case's NAME by the graph's rule ("Golak Nath (supra) was overruled by ...");
      label "overruled" / "doubted";
    - kind "loose": the word only stands near its citation or name; strong when it is "overruled" / "per incuriam".
    Each with whether that judgment could overrule it (citator rules: later, higher court or larger bench)."""
    ids = [i for i in citing_ids if i not in skip][:400]
    if not ids or not (cite_rxs or name_rxs) or not likes:
        return []
    if IS_PG:
        rows = db.execute(text("SELECT document_id, text, page_start FROM passages WHERE document_id = ANY(:ids) "
                               "AND text ~* :neg AND text ILIKE ANY(:likes) LIMIT 3000"),
                          {"ids": ids, "neg": r"over-?rul|per incuriam|doubted|larger bench", "likes": likes}).all()
    else:
        rows = [r for r in db.query(Passage.document_id, Passage.text, Passage.page_start)
                .filter(Passage.document_id.in_(ids)).all() if NEG_NEAR.search(r[1] or "")]
    out: dict[int, dict] = {}
    for did, body, page0 in rows:
        if out.get(did, {}).get("kind") == "precise":
            continue
        flat = re.sub(r"\s+", " ", body or "")

        def entry(kind: str, at: int, end: int, **kw) -> dict:
            page = re.findall(r"\[p\.(\d+)\]", flat[:at])
            return {"kind": kind, "document_id": did, "page": int(page[-1]) if page else page0,
                    "context": flat[max(0, at - 250): end + 250].strip()[:500], **kw}

        for rx in name_rxs:  # the graph's rule, on the name
            for m in rx.finditer(flat):
                label = citegraph.label_near_name(flat, m.start(), m.end())
                if label in ("overruled", "doubted"):
                    out[did] = entry("precise", m.start(), m.end(), label=label)
                    break
            if out.get(did, {}).get("kind") == "precise":
                break
        if did in out:
            continue
        for rx in cite_rxs + name_rxs:
            for m in rx.finditer(flat):
                words = _loose_words(flat, m.start(), m.end())
                if words:
                    out[did] = entry("loose", m.start(), m.end(), strong=any(STRONG_NEAR.match(w) for w in words))
                    break
            if did in out:
                break
    if out and cited_doc:
        docs = db.query(Document).filter(Document.id.in_(list(out))).all()
        sizes = citator.bench_sizes(db, docs + [cited_doc])
        for x in docs:
            out[x.id]["binding"], out[x.id]["binding_note"] = citator.can_overrule(x, cited_doc, sizes)
    return sorted(out.values(), key=lambda c: (c["kind"] != "precise", c.get("binding") is not True))


@router.post("/precedent")
def validate_precedent(body: PrecedentQuery, user: User = Depends(member), db: Session = Depends(get_db)):
    norm = normalize(body.query)
    target = norm["citation"] if norm else body.query.strip()
    if len(target) < 4:
        raise HTTPException(400, "Enter a citation or case name.")
    # Tolerant regex: "(2017) 10 SCC 1" also matches "(2017)10 SCC 1"
    pattern = re.compile(r"\s*".join(re.escape(t) for t in re.split(r"\s+", target)), re.I)

    # Candidates: passages hybrid search ranks highest for the citation (private docs + public library)
    hits = search(db, target, user.workspace_id, k=80)
    own = {d.id for d in db.query(Document).filter(Document.id.in_({p.document_id for p, _ in hits}))
           if target in ((d.meta or {}).get("scr_citation"), (d.meta or {}).get("neutral_citation"))}
    # the citation graph's record of this case (all its parallel citations), if it has one
    case = citation_intel.cited_case(db, target) if norm else None
    idents = ({ident(target)} | {ident(p) for p in (case.parallels or [])} if case else {ident(target)}) if norm else set()

    # Treatment read in each citing passage by the graph's rule: only a word acting on THIS case counts, within its
    # sentence and with no other citation in between ("X, which overruled Y" or "Y was overruled in X" never marks X).
    treatments: list[dict] = []
    citing_docs: set[int] = set()
    seen: set[tuple[int, str]] = set()  # one entry per citing judgment and status
    for c, _ in hits:
        if c.document_id in own:  # the judgment itself is not "subsequent treatment"
            continue
        flat = re.sub(r"\s+", " ", c.text)
        if norm:
            found = [(label, quote, at) for label, quote, at in citegraph.labels_for(flat, idents)]
        else:  # a case name: read the word next to the name
            found = [(citegraph.label_near_name(flat, m.start(), m.end()), None, m.start()) for m in pattern.finditer(flat)]
        if found or pattern.search(flat):
            citing_docs.add(c.document_id)
        for label, quote, at in found:
            if not label:
                continue
            status = GRAPH_STATUS[label]
            if (c.document_id, status) in seen:
                continue
            seen.add((c.document_id, status))
            page = re.findall(r"\[p\.(\d+)\]", flat[:at])
            treatments.append({"status": status, "document_id": c.document_id,
                               "page": int(page[-1]) if page else c.page_start,
                               "context": (quote or flat[max(0, at - 250): at + 250]).strip()[:500]})

    # the citation graph: every library judgment citing this case under any of its citations, with the word used
    graph = None
    if case:
        sm = citation_intel.case_summary(db, case)
        citing = [{"id": i, "title": (m or {}).get("title") or f, "court": (m or {}).get("forum") or "SC",
                   "year": ((m or {}).get("decision_date") or "")[:4], "treatment": sm["citing"][i], "quote": sm["quotes"].get(i)}
                  for i, m, f in db.query(Document.id, Document.meta, Document.filename).filter(Document.id.in_(list(sm["citing"])))]
        # "overruled" / "doubted" counts only from a court and bench that could overrule the cited judgment (citator rules)
        neg = [c["id"] for c in citing if c["treatment"] in NEGATIVE]
        cited_doc = db.get(Document, sm["document_id"]) if sm["document_id"] else None
        if neg:
            docs = db.query(Document).filter(Document.id.in_(neg)).all()
            sizes = citator.bench_sizes(db, docs + ([cited_doc] if cited_doc else []))
            cited_court = citator.forum(cited_doc) if cited_doc else \
                ("SC" if citegraph.court_of(sm["citation"], (normalize(sm["citation"]) or {}).get("reporter", "")) == "SC" else "HC")
            for x in docs:
                c = next(c for c in citing if c["id"] == x.id)
                if cited_doc:
                    c["binding"], c["binding_note"] = citator.can_overrule(x, cited_doc, sizes)
                elif citator.RANK.get(citator.forum(x), 2) < citator.RANK.get(cited_court, 2):
                    c["binding"], c["binding_note"] = False, (f"Said by a {citator.FORUM_NAME.get(citator.forum(x), 'lower court')}: "
                                                              f"it reports the treatment, it cannot overrule a {citator.FORUM_NAME.get(cited_court, cited_court)} judgment.")
                else:
                    c["binding"], c["binding_note"] = None, "The cited judgment is not in the library: bench strength not checked."
        citing.sort(key=lambda c: c["year"], reverse=True)
        citing.sort(key=lambda c: {"overruled": 0, "doubted": 1, "referred": 1}.get(c["treatment"], 2 if c["treatment"] else 3))
        graph = {"citation": sm["citation"], "parallels": sm["parallels"], "case_name": sm["case_name"], "year": sm["year"],
                 "cited_by": sm["cited_by"], "treatments": sm["treatments"], "in_library": bool(sm["document_id"]),
                 "citing": citing[:40]}
        citing_docs |= set(sm["citing"])
        # a reference to a larger bench: answered when a later Supreme Court judgment overrules or follows it, else
        # possibly pending - the larger bench's judgment may not be in the library yet
        refs_lb = sorted((c for c in citing if c["treatment"] == "referred" and c["court"] == "SC"), key=lambda c: c["year"])
        if refs_lb:
            r0 = refs_lb[0]
            after = [c for c in citing if c["court"] == "SC" and c["year"] > r0["year"] and c["treatment"] in ("overruled", "followed")
                     and c.get("binding") is not False]
            graph["reference"] = {"by": r0["title"], "year": r0["year"], "document_id": r0["id"], "answered": bool(after),
                                  "answered_by": after[0]["title"] if after else None,
                                  "answered_year": after[0]["year"] if after else None,
                                  "answer": after[0]["treatment"] if after else None}
        # graph statuses: negative ones only where they bind; the others stay visible in the list with the reason
        graph_found = {GRAPH_STATUS[c["treatment"]] for c in citing if c["treatment"]
                       and (c["treatment"] not in NEGATIVE or c.get("binding") is not False)}
        if not any(c.get("binding") is True and c["treatment"] == "overruled" for c in citing) \
                and any(c.get("binding") is None and c["treatment"] == "overruled" for c in citing):
            graph_found.discard("Overruled")
            graph_found.add("Doubtful")  # overruling indicated, bench not confirmed
    found = {t["status"] for t in treatments} | (graph_found if graph else set())
    status = next((s for s in ("Overruled", "Doubtful", "Distinguished", "Good Law") if s in found), "Unverified")
    n = len(citing_docs)
    strength = "Frequently cited" if n >= 5 else "Moderately cited" if n >= 2 else "Rarely cited" if n == 1 else "Not in library"

    # The rule above only counts a word plainly said of this case, so an overruling written loosely ("the decision of
    # the majority in Golaknath that ... is erroneous and is overruled") is missed. Later judgments with "overruled" /
    # "doubted" near this case's citation or name are listed to read; where one could overrule it (later, higher court
    # or larger bench) the status is not shown as settled.
    check: list[dict] = []  # shown first in the list
    loose_binding = 0
    if status != "Overruled":
        names = [graph["case_name"]] if graph and graph.get("case_name") else [] if norm else [target]
        cites = ([target] + list((graph or {}).get("parallels") or [])) if norm else []
        name_rxs = [r for r in map(_name_rx, names) if r]
        # SQL pre-filter: passages naming the case (its first word) or carrying its citation's last two tokens
        likes = [f"%{_name_words(n)[0]}%" for n in names if _name_words(n)]
        likes += ["%" + "%".join(re.findall(r"[A-Za-z0-9]+", c)[-2:]) + "%" for c in cites]
        cited_doc = db.get(Document, case.document_id) if case and case.document_id else None
        found_more = _negative_nearby(db, citing_docs - own, [_cite_rx(c) for c in cites], name_rxs, likes, cited_doc,
                                      {t["document_id"] for t in treatments if t["status"] in ("Overruled", "Doubtful")})
        for e in found_more:
            b = e.get("binding")
            if e["kind"] == "precise":
                if b is False:
                    st = f"Not binding: {e['label']} by a court or bench that cannot overrule it"
                elif e["label"] == "overruled" and b is True:
                    st = "Overruled"
                else:
                    st = "Doubtful"  # doubted, or overruling indicated with the bench not confirmed
            else:
                st = "Check: \"overruled\" / \"doubted\" nearby"
                loose_binding += bool(e.get("strong") and b is True)
            check.append({"status": st, "document_id": e["document_id"], "page": e["page"], "context": e["context"],
                          "binding_note": e.get("binding_note")})
        precise = {c["status"] for c in check if c["status"] in ("Overruled", "Doubtful")}
        status = next((s for s in ("Overruled", "Doubtful") if s in precise), status)
    if loose_binding and status in ("Good Law", "Distinguished"):
        status = "Unverified"
    loose = [c for c in check if c["status"].startswith("Check")]

    ref_lb = (graph or {}).get("reference")
    pending = ref_lb if ref_lb and not ref_lb["answered"] else None
    if pending and status in ("Good Law", "Distinguished", "Unverified"):
        status = "Doubtful"
    risk = None
    if pending:
        risk = (f"Referred to a larger Bench in {pending['by']} ({pending['year']}); no later Supreme Court judgment deciding "
                f"the reference was found in the library. Check whether the reference is pending before relying on it.")
    elif status in ("Good Law", "Distinguished", "Unverified") and loose_binding:
        risk = (f"\"Overruled\" appears near this judgment in {loose_binding} later judgment(s) of a court or bench that could "
                f"overrule it, though not plainly said of it. Read them (listed first below) or run the proposition-level "
                f"check before relying on it.")
    elif status in ("Good Law", "Distinguished") and loose:
        risk = (f"\"Overruled\" or \"doubted\" appears near this judgment in {len(loose)} later judgment(s), not plainly said of "
                f"it. Listed below to read.")
    elif status == "Overruled":
        risk = ("Wording in a later judgment in your library suggests this authority was overruled - possibly only on one "
                "point. Open the proposition-level check and read the later judgment before relying on it.")
    elif status == "Doubtful":
        risk = "CAUTION: this authority has been doubted or referred to a larger Bench."
    elif status == "Unverified":
        risk = "Status could not be verified from your library. Check SCC Online / the SC website before relying on it."
    info = citation_intel.quick(db, target, user.workspace_id) or {}
    judgment_id = (info.get("judgment") or {}).get("id") or (case.document_id if case else None) or next(
        (d.id for d in db.query(Document).filter(Document.id.in_(own), Document.kind == "judgment", Document.workspace_id.is_(None))), None)
    return {"query": body.query, "citation": norm, "status": status, "strength": strength, "citing_documents": n,
            "judgment_id": judgment_id, "graph": graph,
            "treatments": (check[:8] + treatments)[:24], "risk": risk,
            "note": "Derived from the Nyay Apex library (public SC judgments + your documents). Treatment is detected "
                    "from wording near the citation - confirm by reading the citing judgment."}


# ---------- Citation Manager ----------

class TextIn(BaseModel):
    text: str


def _saved_dict(c: SavedCitation, pref: str | None) -> dict:
    parallels = c.parallels or []
    return {"id": c.id, "citation": c.citation, "case_name": c.case_name, "reporter": c.reporter, "note": c.note,
            "status": c.status or "unknown", "parallels": parallels, "cited_in": c.cited_in,
            "judgment_id": c.judgment_id, "verified_at": c.verified_at,
            "preferred": citation_intel.preferred(c.citation, parallels, pref)}


def _apply(c: SavedCitation, info: dict, db: Session) -> None:
    c.status, c.parallels, c.cited_in = info["status"], info["parallels"], info["cited_in"]
    c.judgment_id = (info.get("judgment") or {}).get("id")
    if info.get("case_name") and not c.case_name:
        c.case_name = info["case_name"][:300]
    c.verified_at = datetime.utcnow()


def _judgment_links(db: Session, rows: list[SavedCitation]) -> dict[int, dict]:
    ids = {r.judgment_id for r in rows if r.judgment_id}
    return {d.id: {"title": (d.meta or {}).get("title"), "decision_date": (d.meta or {}).get("decision_date"),
                   "source_url": (d.meta or {}).get("source_url")}
            for d in db.query(Document).filter(Document.id.in_(ids))} if ids else {}


def _with_judgment(db: Session, rows: list[SavedCitation], pref: str | None) -> list[dict]:
    links = _judgment_links(db, rows)
    return [{**_saved_dict(r, pref), "judgment": links.get(r.judgment_id)} for r in rows]


@router.post("/citations/parse")
def parse_citations(body: TextIn, user: User = Depends(member), db: Session = Depends(get_db)):
    """Find citations in pasted text and say which are in the library (fast check, no parallel mining)."""
    saved = {citation_intel.key(c.citation) for c in db.query(SavedCitation.citation).filter(SavedCitation.workspace_id == user.workspace_id)}
    seen, out = set(), []
    for c in find_citations(body.text):
        k = citation_intel.key(c["citation"])
        if k in seen:
            continue
        seen.add(k)
        info = citation_intel.quick(db, c["citation"], user.workspace_id) or {}
        # library title beats the text heuristic; otherwise use the name written next to the citation
        name = info.get("case_name") if info.get("status") == "verified" else (c["case_name"] or info.get("case_name", ""))
        out.append({**info, "case_name": name or "", "raw": c["raw"], "saved": k in saved})
        if len(out) >= 40:
            break
    return out


@router.post("/citations/check")
def check_citations(body: TextIn, user: User = Depends(member), db: Session = Depends(get_db)):
    """Citation validation before a document is finalised (PRD 6.3): every citation in a draft, with its status."""
    items = parse_citations(body, user, db)
    return {"total": len(items), "verified": sum(i.get("status") == "verified" for i in items),
            "cited": sum(i.get("status") == "cited" for i in items),
            "unknown": sum(i.get("status") == "unknown" for i in items), "items": items}


class CitationIn(BaseModel):
    citation: str
    case_name: str = ""
    note: str = ""


@router.get("/citations")
def list_citations(q: str = "", user: User = Depends(member), db: Session = Depends(get_db)):
    query = db.query(SavedCitation).filter(SavedCitation.workspace_id == user.workspace_id)
    if q:
        like = f"%{q}%"
        query = query.filter((SavedCitation.citation.ilike(like)) | (SavedCitation.case_name.ilike(like)) | (SavedCitation.note.ilike(like)))
    return _with_judgment(db, query.order_by(SavedCitation.id.desc()).all(), user.citation_pref)


@router.post("/citations")
def save_citation(body: CitationIn, user: User = Depends(member), db: Session = Depends(get_db)):
    info = citation_intel.lookup(db, body.citation, user.workspace_id)
    if not info:
        raise HTTPException(400, "Not a recognised SCC / AIR / MANU / SCR / INSC / SCC OnLine citation.")
    # Same judgment already saved under this or a parallel citation?
    keys = {citation_intel.key(info["citation"])} | {citation_intel.key(p["citation"]) for p in info["parallels"]}
    for existing in db.query(SavedCitation).filter(SavedCitation.workspace_id == user.workspace_id):
        if citation_intel.key(existing.citation) in keys:
            return {**_with_judgment(db, [existing], user.citation_pref)[0], "duplicate": True}
    c = SavedCitation(workspace_id=user.workspace_id, citation=info["citation"], reporter=info["reporter"],
                      case_name=(body.case_name.strip() or info["case_name"] or "")[:300], note=body.note)
    _apply(c, info, db)
    db.add(c)
    db.commit()
    return _with_judgment(db, [c], user.citation_pref)[0]


@router.post("/citations/{cid}/verify")
def reverify(cid: int, user: User = Depends(member), db: Session = Depends(get_db)):
    c = db.get(SavedCitation, cid)
    if not c or c.workspace_id != user.workspace_id:
        raise HTTPException(404, "Citation not found.")
    info = citation_intel.lookup(db, c.citation, user.workspace_id)
    if info:
        _apply(c, info, db)
        db.commit()
    return _with_judgment(db, [c], user.citation_pref)[0]


@router.delete("/citations/{cid}")
def delete_citation(cid: int, user: User = Depends(member), db: Session = Depends(get_db)):
    c = db.get(SavedCitation, cid)
    if c and c.workspace_id == user.workspace_id:
        db.delete(c)
        db.commit()
    return {"ok": True}


@router.get("/citations/export")
def export_citations(user: User = Depends(member), db: Session = Depends(get_db)):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["case_name", "citation", "reporter", "parallel_citations", "library_status", "cited_in_judgments", "note"])
    for c in db.query(SavedCitation).filter(SavedCitation.workspace_id == user.workspace_id).order_by(SavedCitation.case_name):
        w.writerow([c.case_name, c.citation, c.reporter, "; ".join(p["citation"] for p in (c.parallels or [])),
                    c.status or "", c.cited_in if c.cited_in is not None else "", c.note])
    return StreamingResponse(iter([buf.getvalue()]), media_type="text/csv",
                             headers={"Content-Disposition": "attachment; filename=citations.csv"})
