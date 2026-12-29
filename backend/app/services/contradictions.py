"""Contradictions and omissions between a witness's statements (FIR, police statement, statement before the
Magistrate, deposition) with the questions to put in cross-examination.

Law (library text): a witness may be contradicted by a previous statement in writing after his attention is called
to the part relied on (s.148 BSA); a statement to the police may be used only for that purpose (s.181(1) BNSS), and
an omission may amount to a contradiction if it is significant and relevant in its context (s.181, Explanation).

Every quote the model gives is looked up in the page it names; a quote that is not found there is marked, never
passed off as the record.
"""
from __future__ import annotations

import re
import unicodedata

from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..models import Document, User
from . import ai_log, llm
from .llm import strict_schema
from .scan_tools import page_texts, parse_pages

ROLES = {
    "fir": "FIR / first information",
    "police": "Statement to the police (s.180 BNSS / s.161 CrPC)",
    "magistrate": "Statement before the Magistrate (s.183 BNSS / s.164 CrPC)",
    "chief": "Deposition - examination-in-chief",
    "cross": "Deposition - cross-examination",
    "complaint": "Complaint",
    "chargesheet": "Charge-sheet / final report",
    "medical": "Medical / post-mortem report",
    "other": "Other document",
}
TOPICS = ["time", "date", "place", "persons present", "weapon", "sequence of events", "identity of accused", "injuries",
          "words spoken", "distance / light / visibility", "vehicle / property", "motive", "other"]
MAX_CHARS_DOC, MAX_CHARS_ALL = 120_000, 320_000

SCHEMA = strict_schema({
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "items": {"type": "array", "items": {"type": "object", "properties": {
            "kind": {"type": "string", "enum": ["contradiction", "omission", "improvement"]},
            "topic": {"type": "string", "enum": TOPICS},
            "severity": {"type": "string", "enum": ["major", "minor"]},
            "point": {"type": "string"},
            "statements": {"type": "array", "items": {"type": "object", "properties": {
                "doc": {"type": "string"}, "page": {"type": "integer"}, "quote": {"type": "string"}}}},
            "absent_in": {"type": "array", "items": {"type": "string"}},
            "why_it_matters": {"type": "string"},
            "questions": {"type": "array", "items": {"type": "string"}},
        }}},
        "consistent": {"type": "array", "items": {"type": "string"}},
    },
})

SYSTEM = """You assist an Indian criminal-trial advocate preparing cross-examination. You get the record of one
witness (or of several witnesses, if no witness is named) as documents D1, D2 ... in the order the statements were made,
each page marked [Dn p.N].

Find the MATERIAL differences between the statements:
- contradiction: the same fact told differently (time, place, who was present, weapon, sequence, identity, injuries,
  words spoken, distance, light, vehicle, motive);
- omission: a significant fact told in a later statement (usually the deposition) but absent from an earlier one
  (FIR, police statement); s.181 BNSS, Explanation: an omission may amount to a contradiction if significant and
  relevant in its context;
- improvement: a later statement adds to or strengthens an earlier one in a way that matters.
Ignore trivial differences of wording, spelling, rounding or translation.

Rules:
- Every statement you rely on must be quoted WORD FOR WORD from the record, in its own language and script, as a short
  continuous extract (at most 40 words) that appears on the page you name. Give the document as "D1", "D2" ... and the
  page number from the marker. Never paraphrase inside a quote and never invent a quote.
- For an omission, quote where the fact IS stated and list in absent_in the documents where it is NOT stated.
- why_it_matters: one or two sentences, in plain English.
- questions: 2 to 5 short leading questions for cross-examination, one fact each, in the order they would be put; where
  an earlier written statement is used to contradict, first draw the witness's attention to the exact part (s.148 BSA),
  e.g. "I put it to you that in your statement to the police (D2, page 3) you said '...'. Did you say so?". Use the
  language of the record for quotes and English for the questions.
- severity "major" only where the point goes to the identity of the accused, his presence, the weapon or the manner
  of the occurrence, or the witness's own presence; otherwise "minor".
- consistent: up to 5 important points on which the statements agree (so the advocate does not attack them).
- summary: three or four sentences on the overall reliability picture. Do not give a view on guilt.
If nothing material differs, return no items and say so in the summary."""


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = re.sub(r"[\u200b-\u200d\ufeff]", "", s)
    s = re.sub(r"[^\w\u0900-\u097f]+", " ", s)  # keep letters, digits and Devanagari; punctuation and spacing vary in OCR
    return re.sub(r"\s+", " ", s).strip()


def _found(quote: str, page_text: str) -> bool:
    q, t = _norm(quote), _norm(page_text)
    if not q:
        return False
    if q in t:
        return True
    words = q.split()
    if len(words) < 6:
        return False
    grams = [" ".join(words[i:i + 4]) for i in range(len(words) - 3)]  # OCR noise: most 4-word runs must be there
    return sum(g in t for g in grams) / len(grams) >= 0.8


def _verify(items: list[dict], pages: dict[str, dict[int, str]]) -> None:
    for it in items:
        for st in it.get("statements", []):
            doc = pages.get(st.get("doc", ""), {})
            n = st.get("page") or 0
            hit = next((p for p in (n, n - 1, n + 1) if p in doc and _found(st.get("quote", ""), doc[p])), None)
            if hit is None:  # the model may have the page wrong: look through the whole document
                hit = next((p for p, t in doc.items() if _found(st.get("quote", ""), t)), None)
            st["verified"] = hit is not None
            if hit is not None:
                st["page"] = hit
        it["verified"] = bool(it.get("statements")) and all(s["verified"] for s in it["statements"])
        # an omission is only an omission if the fact really is missing from the documents named
        wrong = [k for k in it.get("absent_in", []) for s in it.get("statements", [])
                 if any(_found(s.get("quote", ""), t) for t in pages.get(k, {}).values())]
        if wrong:
            it["verified"] = False
            it["absent_wrong"] = sorted(set(wrong))


def find(db: Session, user: User, docs: list[tuple[Document, str, str]], *, witness: str = "", focus: str = "",
         deep: bool = True) -> dict:
    """docs: (document, role key, page spec) in the order the statements were made."""
    blocks, pages, used = [], {}, []
    total = 0
    for i, (d, role, spec) in enumerate(docs, 1):
        key = f"D{i}"
        texts = page_texts(db, d)
        wanted = set(parse_pages(spec, len(texts))) if spec.strip() else {n for n, _ in texts}
        chosen = [(n, t) for n, t in texts if n in wanted and t.strip()]
        if not chosen:
            raise HTTPException(422, f"No text could be read in {d.filename}. Run OCR or AI reading on it first.")
        body = "\n".join(f"[{key} p.{n}]\n{t.strip()}" for n, t in chosen)
        if len(body) > MAX_CHARS_DOC:
            raise HTTPException(422, f"{d.filename} is too long to compare whole: choose the pages of this witness's statement.")
        total += len(body)
        pages[key] = dict(chosen)
        label = ROLES.get(role, ROLES["other"])
        blocks.append(f"=== {key}: {label} - {d.filename} ===\n{body}")
        used.append({"key": key, "document_id": d.id, "filename": d.filename, "role": role, "label": label,
                     "pages": [n for n, _ in chosen]})
    if total > MAX_CHARS_ALL:
        raise HTTPException(422, "The documents are too long to compare together: choose fewer documents or only the pages of this witness.")
    ask = (f"Witness: {witness.strip()}\n" if witness.strip() else "Witness: not named - compare what each witness says about the same facts.\n") \
        + (f"Look especially at: {focus.strip()}\n" if focus.strip() else "") + "\n" + "\n\n".join(blocks)
    out = llm.ask(db, feature="contradictions", system=SYSTEM, user=ask, schema=SCHEMA, smart=deep,
                  effort="high" if deep else "medium", max_tokens=16000, workspace_id=user.workspace_id)
    items = out.get("items", [])
    _verify(items, pages)
    items.sort(key=lambda x: (not x.get("verified"), x.get("severity") != "major"))
    log_id = ai_log.record(db, feature="contradictions", output=out, user=user, case_id=docs[0][0].case_id,
                           document_id=docs[0][0].id, prompt=f"Contradictions: {witness or 'all witnesses'}",
                           sources=[f"{u['key']} {u['filename']} pp.{u['pages'][0]}-{u['pages'][-1]}" for u in used])
    return {"summary": out.get("summary", ""), "items": items, "consistent": out.get("consistent", []), "documents": used,
            "witness": witness, "ai_log_id": log_id,
            "unverified": sum(1 for it in items if not it.get("verified"))}


def report(result: dict, *, pdf: bool, author: str, title: str = "") -> bytes:
    """The note for the brief: each point with the quotes and pages, and the questions."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH as A
    from .evidence_cert import _Writer

    w = _Writer(pdf, "Contradictions and omissions")
    if title.strip():
        w.center(title.strip(), size=13, bold=False)
    w.center("NOTE ON CONTRADICTIONS AND OMISSIONS", size=15, after=2)
    w.center(f"Witness: {result.get('witness') or 'all witnesses'}", size=12, bold=False, after=10)
    docs = {d["key"]: d for d in result.get("documents", [])}
    w.para("Records compared:", bold=True, align=A.LEFT, after=2)
    w.para("\n".join(f"{k}: {d['label']} ({d['filename']})" for k, d in docs.items()), left=1.0, align=A.LEFT, size=12)
    if result.get("summary"):
        w.para(result["summary"])
    n = 0
    for it in result.get("items", []):
        n += 1
        head = f"{it.get('kind', '').capitalize()} ({it.get('severity')}, {it.get('topic')}): {it.get('point', '')}"
        w.para(head, num=f"{n}.", bold=True, after=2)
        for st in it.get("statements", []):
            d = docs.get(st.get("doc"), {})
            mark = "" if st.get("verified") else "  [NOT FOUND IN THE RECORD - CHECK]"
            w.para(f"{st.get('doc')} ({d.get('label', '')}), page {st.get('page')}: \u201c{st.get('quote', '')}\u201d{mark}",
                   left=1.0, size=12, align=A.LEFT, after=2)
        if it.get("absent_wrong"):
            w.para("[CHECK: the same words do appear in " + ", ".join(it["absent_wrong"]) + "]", left=1.0, size=12, align=A.LEFT, after=2)
        if it.get("absent_in"):
            w.para("Not stated in: " + ", ".join(f"{k} ({docs.get(k, {}).get('label', '')})" for k in it["absent_in"]),
                   left=1.0, size=12, align=A.LEFT, after=2)
        if it.get("why_it_matters"):
            w.para(it["why_it_matters"], left=1.0, size=12, after=2)
        if it.get("questions"):
            w.para("Questions:\n" + "\n".join(f"({chr(97 + j)}) {q}" for j, q in enumerate(it["questions"][:8])),
                   left=1.0, size=12, align=A.LEFT, after=10)
    if not result.get("items"):
        w.para("No material contradiction or omission was found.")
    if result.get("consistent"):
        w.para("Points on which the statements agree:", bold=True, align=A.LEFT, after=2)
        w.para("\n".join(f"- {c}" for c in result["consistent"]), left=1.0, size=12, align=A.LEFT)
    w.para("Prepared with AI assistance from the documents named above. Every quote must be checked against the certified "
           "copy before it is put to the witness (s.148 BSA); a statement to the police may be used only to contradict "
           "the witness (s.181(1) BNSS).", size=10, after=2)
    return w.save(author)
