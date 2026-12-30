"""Drafting Assistant, Registry Compliance, AI usage."""

import json
import re
import tempfile
from datetime import date
from typing import Literal
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy import func, select, tuple_
from sqlalchemy.orm import Session

from ..auth import member, require_types
from ..db import get_db
from ..models import AuditEvent, Case, Chunk, Document, Statute, StatuteSection, UsageLog, User
from ..services import agreement_check, agreement_review, ai_log, execution, industry_packs, stamp_duty, articles, calc_links, court_fees, district_formats, filing_checklist, limitation, llm, predeposit
from ..services import statutes as statute_lib
from ..services.format_check import check_pdf, rules_list
from ..services.lint import lint
from ..services.prompts import DRAFT_SYSTEM, TEMPLATES

router = APIRouter(prefix="/api", tags=["work"])
# Drafting, filing and compliance are an advocate's work: not for individual (non-lawyer) accounts
professional = require_types("advocate", "firm", "corporate", "student")
# Agreements: individuals may draft the everyday deeds a person signs (rent, power of attorney, sale, gift, loan,
# settlement); every other format stays with the professional accounts
drafter = require_types("advocate", "firm", "corporate", "student", "individual")
PERSONAL_FORMATS = {"agr_rent", "agr_leave_licence", "agr_poa_special", "agr_poa_general", "agr_sale", "agr_gift",
                    "agr_loan", "agr_settlement"}


def _personal(user: User) -> bool:
    return user.workspace.type == "individual"


def _may_use(user: User, template: str) -> None:
    if _personal(user) and template not in PERSONAL_FORMATS:
        raise HTTPException(403, "This format is for advocates and businesses. Your account can draft rent, leave and "
                                 "licence, power of attorney, sale, gift, loan and settlement agreements.")


# ---------- Drafting ----------

def _template_list() -> list[dict]:
    sc = [{"id": k, "court": "SC", "group": "Supreme Court", "group_hi": "सर्वोच्च न्यायालय", "label": v["label"],
           "label_hi": v["label"], "languages": ["en"], "sections": v["sections"], "sections_hi": v["sections"],
           "notes": {"en": [], "hi": []}} for k, v in TEMPLATES.items() if k not in district_formats.FORMATS]  # now in court form
    return district_formats.listing() + sc


def _formats() -> dict[tuple[str, str], dict]:
    return {(t["id"], t["court"]): t for t in _template_list()}


@router.get("/drafting/templates")
def templates(user: User = Depends(drafter)):
    out = _template_list()
    if _personal(user):
        out = [t for t in out if t["court"] == "AGREEMENT" and t["id"] in PERSONAL_FORMATS]
    for t in out:  # links to the limitation and court fee calculators for this format
        t["limitation"], t["fees"] = calc_links.calculators_for(t["id"], t["court"])
    return out


def _own_case(db: Session, user: User, case_id: int | None) -> Case | None:
    if not case_id:
        return None
    c = db.get(Case, case_id)
    if not c or c.workspace_id != user.workspace_id:
        raise HTTPException(404, "Matter not found")
    return c


@router.get("/drafting/format/{fid}")
def blank_format(fid: str, lang: Literal["en", "hi"] = "en", case_id: int | None = None, details: str = "",
                 user: User = Depends(drafter), db: Session = Depends(get_db)):
    """Standard fill-in format. No AI is used and nothing is charged. `details` (JSON) fills an agreement's parties."""
    _may_use(user, fid)
    if fid not in district_formats.FORMATS:
        raise HTTPException(404, "No standard format for this type")
    c = _own_case(db, user, case_id)
    if lang not in district_formats.FORMATS[fid].get("langs", district_formats.LANGS):
        lang = "en"  # Supreme Court and tribunal formats are in English only
    text = district_formats.blank(fid, lang, c.court_name if c else None, c.court_place if c else None, _details(details))
    return {"text": text, "notes": district_formats.FORMATS[fid]["notes"][lang], "flags": lint(text), "ai_generated": False}


def _details(raw: str | dict | None) -> dict[str, str]:
    """An agreement's basic details: short text values only."""
    if isinstance(raw, str):
        try:
            raw = json.loads(raw) if raw.strip() else {}
        except ValueError:
            raise HTTPException(400, "Details are not valid JSON")
    if not isinstance(raw, dict):
        return {}
    return {str(k)[:40]: str(v)[:1500] for k, v in list(raw.items())[:40] if isinstance(v, (str, int, float)) and str(v).strip()}


class DraftIn(BaseModel):
    template: str
    document_id: int | None = None
    case_id: int | None = None
    language: Literal["en", "hi"] = "en"
    facts: str = ""
    statutes: str = ""
    impugned_order: str = ""
    details: dict[str, str] = {}  # an agreement's basic details (parties, place, date, commercial terms)


@router.post("/drafting/generate")
def generate(body: DraftIn, user: User = Depends(drafter), db: Session = Depends(get_db)):
    _may_use(user, body.template)
    fmt = district_formats.FORMATS.get(body.template)
    tpl = TEMPLATES.get(body.template)
    if not tpl and not fmt:
        raise HTTPException(400, "Unknown template")
    case = _own_case(db, user, body.case_id)
    if fmt and body.language not in fmt.get("langs", district_formats.LANGS):
        body.language = "en"
    agreement = bool(fmt and fmt.get("agreement"))
    details = _details(body.details) if agreement else {}
    if fmt:
        lang = body.language
        # the AI gets the headings with their guidance kept apart, and writes only the body; the court line, title,
        # opening, prayer formula, signature and verification are added from the format (district_formats.assemble)
        tpl = {"label": fmt["label"][lang], "skeleton": district_formats.skeleton(body.template, lang)}
        system = district_formats.system(body.template, lang)
        if agreement and (pack := industry_packs.find(details.get("industry"))):
            system += f" SECTOR: {industry_packs.PACKS[pack]['label']}. {industry_packs.PACKS[pack]['draft']} Mark each such clause [VERIFY] where the source says so."
        head = district_formats.header(body.template, lang, details)
        if case and case.court_name and not agreement:
            head += f"\n(Court from the matter: {case.court_name}{', ' + case.court_place if case.court_place else ''})"
        if case and case.cnr:
            head += f"\nCNR: {case.cnr}"
    else:
        system, head = DRAFT_SYSTEM, ""

    material, d = [], None
    if body.document_id:
        d = db.get(Document, body.document_id)
        if not d or d.workspace_id != user.workspace_id or d.status != "done":
            raise HTTPException(400, "Selected document is not analysed yet.")
        # Compact facts only - not the raw record
        chron = "\n".join(f"{e['date'] or 'undated'}: {e['event']} [p.{e['pages'][0]}]" for e in (d.chronology or [])[:250])
        material.append(f"CHRONOLOGY FROM RECORD:\n{chron}")
        if d.brief:
            material.append("ISSUES: " + "; ".join(d.brief.get("core_issues", [])))
            material.append("QUESTIONS OF LAW (suggested): " + "; ".join(d.brief.get("questions_of_law", [])))
    if details:
        labels = {x["key"]: x["label"] for x in fmt["fields"]}
        material.append("AGREED DETAILS:\n" + "\n".join(f"{labels.get(k, k)}: {v}" for k, v in details.items()))
    if body.impugned_order:
        material.append(f"IMPUGNED ORDER: {body.impugned_order}")
    if body.facts:
        material.append(f"FACTS FROM ADVOCATE:\n{body.facts}")
    if body.statutes:
        material.append(f"RELEVANT STATUTES: {body.statutes}")
    if not material:
        raise HTTPException(400, "Fill in the basic details or the other terms." if agreement else "Provide facts or select an analysed document.")

    skeleton = tpl.get("skeleton") or "\n".join(tpl["sections"])
    if case and case.title:
        material.insert(0, f"MATTER: {case.title}" + (f" ({case.case_number})" if case.case_number else ""))
    head_label = ("TITLE AND PARTIES (added from the format - for your reference only, do not write it)" if agreement else
                  "COURT LINE AND CAUSE TITLE (added from the format - for your reference only, do not write it)" if fmt
                  else "COURT LINE AND CAUSE TITLE")
    text = llm.ask(db, feature="drafting", system=system,
                   user=f"{'Agreement' if agreement else 'Petition'} type: {tpl['label']}\n\n" + (f"{head_label}:\n{head}\n\n" if head else "")
                        + f"SECTION SKELETON:\n{skeleton}\n\n" + "\n\n".join(material),
                   smart=True, effort="high", max_tokens=16000, workspace_id=user.workspace_id)
    if fmt:
        text = district_formats.assemble(body.template, body.language, district_formats.clean_body(body.template, body.language, text),
                                         case.court_name if case else None, case.court_place if case else None, details)
    if user.workspace.type == "student":
        text = "TRAINING DRAFT - FOR LEARNING ONLY - NOT FOR FILING\n\n" + text
    log_id = ai_log.record(db, feature="drafting", output=text, user=user, case_id=(d.case_id if d else None) or (case.id if case else None),
                           document_id=d.id if d else None, prompt=f"{tpl['label']}: {body.facts or ''}"[:4000],
                           sources=[d.filename] if d else [])
    if agreement:
        return {"draft": text, "ai_log_id": log_id, "flags": lint(text), "ai_generated": True,
                "disclaimer": "AI-generated first draft. Non-binding; the advocate or counsel in charge must review every "
                              "clause and figure, settle the commercial terms with the parties, and approve it before it is signed."}
    return {"draft": text, "ai_log_id": log_id, "flags": lint(text), "ai_generated": True,
            "disclaimer": "AI-generated first draft. Non-binding; " + ("the Advocate-on-Record" if not fmt or "SC" in district_formats._courts(fmt) else "the advocate in charge") + " must review, verify every fact and authority, and approve before filing."}


# ---------- Agreement review ----------

class AgreementReviewIn(BaseModel):
    document_id: int | None = None
    text: str = Field("", max_length=400_000)
    kind: str = ""                 # one of agreement_review.KINDS, or empty to guess from the text
    client_side: str = Field("", max_length=300)   # the party the review is for
    state: str = Field("", max_length=60)          # where it is signed: stamp duty and registration
    industry: str = Field("", max_length=120)
    msme: Literal["yes", "no", "unknown"] = "unknown"  # is the party being paid a micro or small enterprise?
    concerns: str = Field("", max_length=3000)     # what the client cares about most
    ai: bool = False


@router.get("/drafting/stamp")
def stamp_guide(place: str = "", template: str = "", _: User = Depends(drafter)):
    """Which State's Stamp Act applies to an agreement signed at `place` (and, in Maharashtra, the likely Article); null if no State is named."""
    return stamp_duty.suggest(template, place) if template else stamp_duty.guide(place)


@router.get("/drafting/execution")
def execution_plan(template: str, place: str = "", user: User = Depends(drafter)):
    """How to execute an agreement: stamp, signature (can it be e-signed?), witnesses and registration."""
    if not template.startswith("agr_"):
        raise HTTPException(404, "Only agreements have an execution plan.")
    _may_use(user, template)
    return execution.plan(template, place[:200])


class MhAgreementIn(BaseModel):
    sub: Literal["A_iii", "A_iv", "A_v"]
    amount: float = Field(gt=0, le=1e13)


@router.post("/drafting/stamp/mh-agreement")
def mh_agreement(body: MhAgreementIn, _: User = Depends(drafter)):
    try:
        return stamp_duty.mh_article5(body.sub, body.amount)
    except ValueError as e:
        raise HTTPException(400, str(e))


class AgreementCheckIn(BaseModel):
    template: str = Field(max_length=60)
    text: str = Field(max_length=400000)
    details: dict[str, str] = {}
    msme: Literal["yes", "no", "unknown"] = "unknown"


@router.post("/drafting/agreement-check")
def agreement_legality(body: AgreementCheckIn, user: User = Depends(drafter)):
    """Free legality check of a drafted agreement: risks, missing clauses with a suggested clause, blanks and stamp duty."""
    _may_use(user, body.template)
    if body.template not in agreement_check.TEMPLATE_KIND:
        raise HTTPException(400, "Choose an agreement format.")
    if len(body.text.strip()) < 200:
        raise HTTPException(400, "Load the standard format or generate a draft first.")
    return agreement_check.check(body.template, body.text, {k: v[:2000] for k, v in body.details.items()}, body.msme)


class AgreementFixIn(AgreementCheckIn):
    issues: list[str] = Field(default_factory=list, max_length=40)


@router.post("/drafting/agreement-fix")
def agreement_fix(body: AgreementFixIn, user: User = Depends(drafter), db: Session = Depends(get_db)):
    """AI revision of the draft that fixes the risks and missing clauses the check found (or the ones chosen)."""
    _may_use(user, body.template)
    if body.template not in agreement_check.TEMPLATE_KIND:
        raise HTTPException(400, "Choose an agreement format.")
    if len(body.text) > 120000:
        raise HTTPException(400, "The draft is too long to revise in one go; fix the clauses one by one.")
    res = agreement_check.check(body.template, body.text, body.details, body.msme)
    todo = [x for x in res["findings"] if x["status"] in ("risk", "missing") and (not body.issues or x["id"] in body.issues)]
    if not todo:
        raise HTTPException(400, "The check found nothing to fix.")
    issues = "\n".join(
        f"- {x['status'].upper()}: {x['title']}" + (f" ({x['law']})" if x["law"] else "") + f". {x['advice']}"
        + (f" Flagged text: \"{x['excerpt']}\"" if x.get("excerpt") else "")
        + (f" Suggested clause: {x['fix']}" if x.get("fix") else "") for x in todo)
    revised = llm.ask(db, feature="agreement_fix", system=agreement_check.FIX_SYSTEM,
                      user=f"ISSUES TO FIX:\n{issues}\n\nAGREEMENT:\n{body.text}",
                      smart=True, effort="high", max_tokens=16000, workspace_id=user.workspace_id)
    revised = district_formats._BOLD.sub(r"\2", district_formats._MD_HEAD.sub("", revised or "")).strip()
    if len(revised) < 0.6 * len(body.text.strip()):
        raise HTTPException(502, "The AI did not return the whole agreement. Try again, or insert the suggested clauses yourself.")
    log_id = ai_log.record(db, feature="agreement_fix", output=revised, user=user,
                           prompt=f"Agreement fix: {body.template}; {len(todo)} issues"[:4000], sources=[])
    after = agreement_check.check(body.template, revised, body.details, body.msme)
    return {"text": revised, "fixed": [x["title"] for x in todo], "check": after, "ai_log_id": log_id,
            "disclaimer": "AI-revised draft. Non-binding; read every changed clause and verify it before the agreement is signed."}


class MhLeaveLicenceIn(BaseModel):
    months: int = Field(ge=1, le=600)
    monthly_fee: float = Field(ge=0, le=1e10)
    refundable_deposit: float = Field(0, ge=0, le=1e11)
    non_refundable: float = Field(0, ge=0, le=1e11)


@router.post("/drafting/stamp/mh-leave-licence")
def mh_leave_licence(body: MhLeaveLicenceIn, _: User = Depends(drafter)):
    try:
        return stamp_duty.mh_leave_licence(body.months, body.monthly_fee, body.refundable_deposit, body.non_refundable)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/drafting/industries")
def industries(_: User = Depends(drafter)):
    """Industry packs for agreements: label and the points to check before signing."""
    return industry_packs.listing()


@router.get("/drafting/agreement-review/kinds")
def agreement_kinds(_: User = Depends(professional)):
    return [{"key": k, "label": v} for k, v in agreement_review.KINDS.items()]


@router.post("/drafting/agreement-review")
def review_agreement(body: AgreementReviewIn, user: User = Depends(professional), db: Session = Depends(get_db)):
    """The free checklist always; the AI review only when asked."""
    spans, d = [], None
    if body.document_id:
        d = db.get(Document, body.document_id)
        if not d or d.workspace_id != user.workspace_id or d.kind != "record":
            raise HTTPException(404, "Document not found")
        if d.status != "done":
            raise HTTPException(400, "The document is still being read. Try again when it shows as ready.")
        parts, pos = [], 0
        for c in db.query(Chunk).filter(Chunk.document_id == d.id).order_by(Chunk.idx):
            parts.append(c.text)
            spans.append((pos, pos + len(c.text) + 2, c.page_start))
            pos += len(c.text) + 2
        text = "\n\n".join(parts)
    else:
        text = body.text
    if len(text.strip()) < 200:
        raise HTTPException(400, "Choose an uploaded agreement or paste its full text.")
    out = agreement_review.review(text, body.kind or None, spans, state=body.state.strip(), msme=body.msme, industry=body.industry)
    out.update({"source": d.filename if d else "Pasted text", "pages": d.pages if d else None, "characters": len(text)})
    if not body.ai:
        return out
    found = "\n".join(f"- {x['status'].upper()}: {x['title']}" + (f" ({x['law']})" if x["law"] else "") for x in out["findings"] if x["status"] != "ok")
    brief = "\n".join(l for l in [
        f"Kind of agreement: {out['kind_label']}",
        f"Client (review on behalf of): {body.client_side}" if body.client_side else "Client: not stated - review neutrally",
        f"State where signed: {body.state}" if body.state else "",
        f"Industry: {body.industry}" if body.industry else "",
        {"yes": "The party being paid IS a micro or small enterprise.", "no": "The party being paid is NOT a micro or small enterprise."}.get(body.msme, ""),
        f"Client's concerns: {body.concerns}" if body.concerns else "",
        f"Sector rules to check ({out['industry_label']}): {industry_packs.PACKS[out['industry']]['draft']}" if out.get("industry") else "",
    ] if l)
    limit = 150_000
    text_ai = text if len(text) <= limit else text[:limit] + "\n[... the rest of the agreement was not sent ...]"
    out["ai_review"] = llm.ask(db, feature="agreement_review", system=agreement_review.AI_SYSTEM,
                               user=f"{brief}\n\nAUTOMATIC CHECKLIST RESULTS:\n{found or '- none'}\n\nAGREEMENT:\n{text_ai}",
                               smart=True, effort="high", max_tokens=12000, workspace_id=user.workspace_id)
    out["ai_review"] = district_formats._BOLD.sub(r"\2", district_formats._MD_HEAD.sub("", out["ai_review"] or "")).strip()
    out["ai_log_id"] = ai_log.record(db, feature="agreement_review", output=out["ai_review"], user=user,
                                     case_id=d.case_id if d else None, document_id=d.id if d else None,
                                     prompt=f"Agreement review: {out['kind_label']}; {brief}"[:4000], sources=[out["source"]])
    out["truncated"] = len(text) > limit
    out["disclaimer"] = ("AI-generated review. Non-binding; the advocate or counsel in charge must read the agreement, verify "
                         "every point and provision, and decide what to advise.")
    return out


@router.post("/drafting/lint")
def lint_text(body: dict, _: User = Depends(drafter)):
    return lint(body.get("text", ""))


class ArticlesIn(BaseModel):
    text: str = Field(max_length=400000)


@router.post("/drafting/articles")
def suggest_articles(body: ArticlesIn, _: User = Depends(professional)):
    return articles.suggest(body.text)


class ReadinessIn(BaseModel):
    text: str = Field(max_length=400000)
    acknowledged: list[str] = []  # risk flags the advocate has read and decided to keep ("line:match")
    reviewed: bool = False  # the advocate has read the whole draft and takes responsibility for it
    citations_checked: bool = False


PLACEHOLDER_RE = re.compile(r"\[(?:TO BE FILLED|VERIFY|DATE|NAME|भरें|जाँचें)[^\]]*\]", re.I)


def readiness(db: Session, user: User, body: ReadinessIn) -> dict:
    """A draft becomes filing-ready only when nothing is left open. Each check names what to fix."""
    from .research import TextIn, check_citations

    flags = lint(body.text)
    placeholders = PLACEHOLDER_RE.findall(body.text)
    kept = set(body.acknowledged)
    open_flags = [f for f in flags if f"{f['line']}:{f['match']}" not in kept and f["risk"] != "Placeholder left in draft"]
    cites = check_citations(TextIn(text=body.text), user, db) if body.text.strip() else {"total": 0, "unknown": 0}
    training = bool(user.workspace and user.workspace.type == "student")
    checks = [
        {"key": "placeholders", "ok": not placeholders, "label": "No [TO BE FILLED] placeholders left",
         "detail": f"{len(placeholders)} left: {', '.join(placeholders[:3])}" if placeholders else ""},
        {"key": "flags", "ok": not open_flags, "label": "Every risk flag fixed or consciously kept",
         "detail": f"{len(open_flags)} flag(s) still open" if open_flags else ""},
        {"key": "citations", "ok": body.citations_checked or cites["unknown"] == 0, "label": "Every authority verified",
         "detail": (f"{cites['unknown']} of {cites['total']} citation(s) not found in the library - check them against the "
                    "report and tick 'authorities checked'") if cites["unknown"] and not body.citations_checked else ""},
        {"key": "reviewed", "ok": body.reviewed, "label": "Read in full and approved by the advocate",
         "detail": "" if body.reviewed else "An AI draft is non-binding until an advocate reviews it"},
        {"key": "training", "ok": not training, "label": "Not a training draft",
         "detail": "Student accounts produce training drafts, never filing-ready ones" if training else ""},
    ]
    return {"ready": all(c["ok"] for c in checks), "checks": checks, "flags": len(flags),
            "citations": {"total": cites["total"], "unknown": cites["unknown"]}}


@router.post("/drafting/readiness")
def draft_readiness(body: ReadinessIn, user: User = Depends(drafter), db: Session = Depends(get_db)):
    return readiness(db, user, body)


class ExportIn(ReadinessIn):
    title: str = Field("Draft", max_length=200)
    ai_log_id: int | None = None
    template: str = Field("", max_length=80)  # the format drafted: an agreement is laid out as an agreement
    fmt: Literal["docx", "pdf"] = "docx"


@router.post("/drafting/export")
def export_draft(body: ExportIn, user: User = Depends(drafter), db: Session = Depends(get_db)):
    if _personal(user):
        _may_use(user, body.template)
    """Word file (or PDF) of the draft, laid out as a typed legal document. Unless every readiness check passes, every
    page is headed as a draft."""
    from ..services import draft_docx
    from ..services.district_formats import FORMATS

    r = readiness(db, user, body)
    agreement = bool(FORMATS.get(body.template, {}).get("agreement"))
    mark = "" if r["ready"] else ("Draft for review - not for signature" if agreement else "DRAFT - NOT FILING-READY")
    pdf = body.fmt == "pdf"
    data = draft_docx.render(body.text, title=body.title, agreement=agreement, mark=mark, pdf=pdf,
                             author=(user.name or (user.workspace.name if user.workspace else "") or ""))
    db.add(AuditEvent(entity="draft", entity_id=body.ai_log_id or 0, user_id=user.id,
                      event="exported_ready" if r["ready"] else "exported_draft",
                      detail={"title": body.title, "format": body.fmt, "checks": {c["key"]: c["ok"] for c in r["checks"]}, "chars": len(body.text)}))
    db.commit()
    name = re.sub(r"[^A-Za-z0-9 ._()-]", "", body.title)[:80] or "Draft"
    return Response(data, media_type="application/pdf" if pdf else "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    headers={"Content-Disposition": f'attachment; filename="{name}{"" if r["ready"] else " - DRAFT"}.{body.fmt}"',
                             "X-Report": json.dumps({"ready": r["ready"]})})


# ---------- Electronic evidence certificate (BSA s.63) ----------

class EvPerson(BaseModel):
    name: str = Field("", max_length=120)
    relation: Literal["", "son", "daughter", "spouse"] = ""
    parent: str = Field("", max_length=120)
    capacity: Literal["", "residing", "employed"] = ""
    address: str = Field("", max_length=300)
    designation: str = Field("", max_length=120)
    place: str = Field("", max_length=80)
    control: list[Literal["owned", "maintained", "managed", "operated"]] = []


class EvDevice(BaseModel):
    sources: list[Literal["computer", "dvr", "mobile", "flash", "cd", "server", "cloud", "other"]] = []
    other_source: str = Field("", max_length=120)
    make_model: str = Field("", max_length=120)
    color: str = Field("", max_length=40)
    serial: str = Field("", max_length=120)
    device_id: str = Field("", max_length=200)
    other_info: str = Field("", max_length=1500)


class EvFile(BaseModel):
    name: str = Field("", max_length=260)
    size: int | None = Field(None, ge=0)
    modified: str = Field("", max_length=60)
    sha256: str = Field("", max_length=100)
    sha1: str = Field("", max_length=80)
    md5: str = Field("", max_length=60)
    other_alg: str = Field("", max_length=40)
    other_value: str = Field("", max_length=200)
    entered: bool = False


class EvidenceCertIn(BaseModel):
    court: str = Field("", max_length=200)
    case_title: str = Field("", max_length=200)
    case_no: str = Field("", max_length=120)
    party: EvPerson = EvPerson()
    expert: EvPerson = EvPerson()
    device: EvDevice = EvDevice()
    files: list[EvFile] = Field(default_factory=list, max_length=50)
    part_b: bool = True
    place: str = Field("", max_length=80)
    date: str = Field("", max_length=20)
    computed_at: str = Field("", max_length=40)
    fmt: Literal["docx", "pdf"] = "docx"


@router.post("/evidence/certificate")
def evidence_certificate(body: EvidenceCertIn, user: User = Depends(member), db: Session = Depends(get_db)):
    """Certificate under section 63(4)(c) BSA (THE SCHEDULE, Parts A and B) with the hash report, as Word or PDF.
    Only the hash values come here; the evidence files stay on the user's device."""
    from ..services import evidence_cert

    data = body.model_dump()
    errs = evidence_cert.validate(data)
    if errs:
        raise HTTPException(422, " ".join(errs))
    out = evidence_cert.render(data, author=(user.name or ""), pdf=body.fmt == "pdf")
    db.add(AuditEvent(entity="evidence_cert", entity_id=0, user_id=user.id, event="exported",
                      detail={"format": body.fmt, "records": len(body.files), "part_b": body.part_b}))
    db.commit()
    return Response(out, media_type="application/pdf" if body.fmt == "pdf" else "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    headers={"Content-Disposition": f'attachment; filename="Certificate under section 63 BSA.{body.fmt}"'})


# ---------- Cheque bounce kit (NI Act ss. 138, 142) ----------

class ChequeIn(BaseModel):
    cheque_date: date | None = None
    presented_on: date | None = None
    returned_on: date | None = None
    info_received_on: date | None = None
    notice_sent_on: date | None = None
    notice_received_on: date | None = None
    complaint_filed_on: date | None = None
    paid_within_15: bool = False
    reason: Literal["", "insufficient", "exceeds", "closed", "stop", "signature", "other"] = ""
    amount: float | None = Field(None, ge=0, le=1e12)
    cheque_no: str = Field("", max_length=40)
    bank: str = Field("", max_length=200)
    payee_bank: str = Field("", max_length=200)
    payee: str = Field("", max_length=200)
    drawer: str = Field("", max_length=200)
    debt: str = Field("", max_length=600)
    notice_mode: str = Field("", max_length=80)


@router.post("/compliance/cheque-bounce")
def cheque_bounce(body: ChequeIn, _: User = Depends(member)):
    """Every date from presentation to the complaint, what is still open, and the facts for the notice and complaint."""
    from ..services import ni138
    for a, b, msg in (("cheque_date", "presented_on", "presented before the cheque's date"),
                      ("presented_on", "returned_on", "returned before it was presented"),
                      ("returned_on", "notice_sent_on", "notice sent before the cheque was returned"),
                      ("notice_sent_on", "notice_received_on", "notice received before it was sent")):
        x, y = getattr(body, a), getattr(body, b)
        if x and y and y < x:
            raise HTTPException(422, f"Check the dates: {msg}.")
    return ni138.kit(body.model_dump())


# ---------- Registry Compliance ----------

@router.post("/compliance/check")
async def compliance_check(file: UploadFile = File(...), case_id: int | None = Form(None), court_level: str | None = Form(None),
                           court_name: str | None = Form(None, max_length=200), state: str | None = Form(None, max_length=60),
                           user: User = Depends(professional), db: Session = Depends(get_db)):
    """The matter's court decides which rules apply (an older matter without a court is a Supreme Court matter);
    without a matter, the court (and High Court or State) the advocate picked."""
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(400, "Upload the final paper-book as a PDF.")
    c = db.get(Case, case_id) if case_id else None
    if c and c.workspace_id != user.workspace_id:
        c = None
    level = (c.court_level or "SC") if c else (court_level if court_level in ("SC", "HC", "DISTRICT", "TRIBUNAL", "OTHER") else "SC")
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(await file.read())
        path = Path(tmp.name)
    try:
        if c:
            report = check_pdf(path, level, c.court_name, c.cnr, c.court_place)
        else:
            report = check_pdf(path, level, court_name, state=state)
    finally:
        path.unlink(missing_ok=True)
    if c:
        c.filing_status, c.defects = report["status"], len(report["defects"])
        db.commit()
    return report


@router.get("/compliance/court-rules")
def compliance_court_rules(user: User = Depends(professional)):
    """Courts whose own paper-book format rule Nyay Apex holds, with the official source."""
    return rules_list()


@router.get("/compliance/checklist")
def compliance_checklist(case_id: int | None = None, level: str | None = None, case_type: str | None = None,
                         user: User = Depends(professional), db: Session = Depends(get_db)):
    """What to file with a matter, by its court and case type (or the court and type picked)."""
    c = db.get(Case, case_id) if case_id else None
    if c and c.workspace_id == user.workspace_id:
        level, case_type = c.court_level or "SC", c.case_type
    out = filing_checklist.checklist(level, case_type)
    wanted = list({i["ref"] for i in out["items"] if i["ref"]})
    have = {(code, n) for code, n in db.execute(
        select(Statute.code, StatuteSection.number).join(StatuteSection, StatuteSection.statute_id == Statute.id)
        .where(tuple_(Statute.code, StatuteSection.number).in_(wanted)))} if wanted else set()
    formats = _formats()
    items = []
    for i in out["items"]:
        t = formats.get(i["draft"]) if i["draft"] else None
        items.append({**i, "ref": {"code": i["ref"][0], "s": i["ref"][1]} if i["ref"] in have else None,
                      "draft": {"id": t["id"], "court": t["court"], "tribunal": t.get("tribunal"), "label": t["label"]} if t else None})
    return {**out, "level": level, "case_type": case_type, "items": items}


class LimitationIn(BaseModel):
    kind: str
    order_date: date
    copy_applied: date | None = None
    copy_ready: date | None = None
    filing_date: date | None = None
    case_id: int | None = None


def _refs(db: Session, bases: list[str]) -> dict[str, dict]:
    """basis -> {"code", "s"} for the provisions that are in the Bare Acts library (so that the link opens a text)."""
    found = {b: r for b in set(bases) if (r := statute_lib.basis_ref(b))}
    if not found:
        return {}
    have = {(c, n) for c, n in db.execute(
        select(Statute.code, StatuteSection.number).join(StatuteSection, StatuteSection.statute_id == Statute.id)
        .where(tuple_(Statute.code, StatuteSection.number).in_(list(set(found.values())))))}
    return {b: {"code": r[0], "s": r[1]} for b, r in found.items() if r in have}


@router.get("/compliance/limitation/types")
def limitation_types(_: User = Depends(professional), db: Session = Depends(get_db)):
    refs = _refs(db, [v["basis"] for v in limitation.PERIODS.values()])
    formats = _formats()
    out = []
    for k, v in limitation.PERIODS.items():
        court, tribunal = limitation.forum_of(k)
        out.append({"id": k, "group": v["group"], "label": v["label"], "period": limitation.period_text(v), "basis": v["basis"],
                    "start": v["start"], "copy": v["copy"], "court": court, "tribunal": tribunal, "ref": refs.get(v["basis"]),
                    "drafts": calc_links.drafts(calc_links.LIMITATION_DRAFTS, k, formats)})
    return out


def _schedule(db: Session) -> list[dict]:
    """Every Article of the Limitation Act's Schedule in the Bare Acts library, one entry per period."""
    rows = db.query(StatuteSection.number, StatuteSection.text, StatuteSection.chapter_title) \
        .join(Statute, Statute.id == StatuteSection.statute_id) \
        .filter(Statute.code == "LIM", StatuteSection.number.like("ART%")).order_by(StatuteSection.sort_key).all()
    return limitation.schedule_rows([(n, t, c or "") for n, t, c in rows])


@router.get("/compliance/limitation/articles")
def limitation_articles(_: User = Depends(professional), db: Session = Depends(get_db)):
    return [{"id": r["id"], "label": r["label"], "period": limitation.period_text(r), "start": r["start"],
             "division": r["division"], "copy": limitation.article_rule(r)["copy"]} for r in _schedule(db)]


@router.post("/compliance/limitation")
def limitation_calc(body: LimitationIn, user: User = Depends(professional), db: Session = Depends(get_db)):
    rule = None
    if body.kind.startswith("art:"):
        row = next((r for r in _schedule(db) if r["id"] == body.kind), None)
        if not row:
            raise HTTPException(400, "Unknown Article of the Limitation Act's Schedule.")
        rule = limitation.article_rule(row)
    try:
        res = limitation.calculate(body.kind, body.order_date, body.copy_applied, body.copy_ready, body.filing_date, rule=rule)
    except ValueError as e:
        raise HTTPException(400, str(e))
    if body.case_id and res.get("last_date") and (c := db.get(Case, body.case_id)) and c.workspace_id == user.workspace_id:
        c.limitation_expiry = date.fromisoformat(res["last_date"])
        db.commit()
    return res


class CourtFeeIn(BaseModel):
    kind: str
    amount: float | None = Field(default=None, ge=0, le=1e13)


@router.get("/compliance/court-fee/types")
def court_fee_types(_: User = Depends(professional), db: Session = Depends(get_db)):
    refs = _refs(db, [v["basis"] for v in court_fees.FEES.values()])
    formats = _formats()
    out = []
    for k, v in court_fees.FEES.items():
        court, tribunal, state = court_fees.forum_of(k)
        out.append({"id": k, "group": v["group"], "label": v["label"], "basis": v["basis"], "input": v["input"],
                    "verified": v["verified"], "court": court, "tribunal": tribunal, "state": state,
                    "ref": refs.get(v["basis"]), "drafts": calc_links.drafts(calc_links.FEE_DRAFTS, k, formats)})
    return out


class PreDepositIn(BaseModel):
    kind: str
    values: dict[str, float] = Field(default_factory=dict)


@router.get("/compliance/pre-deposit/types")
def pre_deposit_types(_: User = Depends(professional), db: Session = Depends(get_db)):
    refs = _refs(db, [v["basis"] for v in predeposit.RULES.values()])
    formats = _formats()
    return [{"id": k, "group": v["group"], "label": v["label"], "basis": v["basis"], "verified": v["verified"],
             "inputs": [{"key": a, "label": b} for a, b in v["inputs"]], "ref": refs.get(v["basis"]),
             "drafts": calc_links.drafts(calc_links.PREDEPOSIT_DRAFTS, k, formats)} for k, v in predeposit.RULES.items()]


@router.post("/compliance/pre-deposit")
def pre_deposit_calc(body: PreDepositIn, _: User = Depends(professional)):
    if any(not 0 <= x <= 1e13 for x in body.values.values()):
        raise HTTPException(400, "Enter amounts between 0 and Rs 10 lakh crore.")
    try:
        return predeposit.calculate(body.kind, body.values)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.post("/compliance/court-fee")
def court_fee_calc(body: CourtFeeIn, _: User = Depends(professional)):
    try:
        return court_fees.calculate(body.kind, body.amount)
    except ValueError as e:
        raise HTTPException(400, str(e))


# ---------- AI usage ----------

@router.get("/usage")
def usage(user: User = Depends(member), db: Session = Depends(get_db)):
    def rows(col):
        return [
            {"key": k, "calls": n, "input": i, "output": o, "cache_read": cr, "local_hits": lh, "cost_usd": round(cost, 4)}
            for k, n, i, o, cr, lh, cost in db.query(
                col, func.count(), func.sum(UsageLog.input_tokens), func.sum(UsageLog.output_tokens),
                func.sum(UsageLog.cache_read_tokens), func.sum(UsageLog.cached_locally), func.sum(UsageLog.cost_usd),
            ).filter(UsageLog.workspace_id == user.workspace_id).group_by(col).all()
        ]

    by_feature = rows(UsageLog.feature)
    docs = db.query(Document).filter(Document.workspace_id == user.workspace_id, Document.stats.isnot(None)).all()
    raw = sum((d.stats or {}).get("tokens_raw_est", 0) for d in docs)
    sent = sum((d.stats or {}).get("tokens_sent_est", 0) + (d.stats or {}).get("brief_input_tokens_est", 0) for d in docs)
    return {
        "by_feature": by_feature,
        "by_model": rows(UsageLog.model),
        "totals": {
            "cost_usd": round(sum(r["cost_usd"] for r in by_feature), 4),
            "calls": sum(r["calls"] for r in by_feature),
            "local_hits": sum(r["local_hits"] or 0 for r in by_feature),
            "cache_read": sum(r["cache_read"] or 0 for r in by_feature),
        },
        "documents": {"raw_tokens_est": raw, "sent_tokens_est": sent},
    }
