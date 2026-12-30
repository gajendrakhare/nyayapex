import hashlib
import re
from typing import Literal
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..auth import member
from ..db import get_db
from sqlalchemy import or_, select

from ..models import Activity, AIOutput, Case, Chunk, Document, Passage, User
from ..services import access, storage
from ..services import ai_log, llm, passages
from ..services.extract import IMAGE_SUFFIXES, OCR_AVAILABLE
from ..config import settings
from ..services import scan_tools
from ..services.pipeline import SEARCHABLE_SUFFIX, enqueue
from ..services.prompts import QA_SYSTEM
from ..services.retrieval import search

router = APIRouter(prefix="/api/documents", tags=["documents"])
ALLOWED = {".pdf", ".docx", ".txt"} | IMAGE_SUFFIXES  # photos and scans are read by OCR
MAX_MB = 200


def doc_dict(d: Document, full: bool = False) -> dict:
    out = {k: getattr(d, k) for k in ("id", "case_id", "filename", "pages", "status", "error", "stats", "created_at",
                                      "version", "version_of", "version_note", "superseded")}
    if full:
        out.update(chronology=d.chronology or [], citations=d.citations or [], brief=d.brief)
    return out


@router.post("")
async def upload(
    background: BackgroundTasks,
    file: UploadFile = File(...),
    case_id: int | None = Form(None),
    use_ai: bool = Form(True),
    use_batch: bool = Form(False),
    replaces_id: int | None = Form(None),
    version_note: str = Form(""),
    user: User = Depends(member),
    db: Session = Depends(get_db),
):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED:
        raise HTTPException(400, f"Only {', '.join(sorted(ALLOWED))} files are supported.")
    if suffix in IMAGE_SUFFIXES and not OCR_AVAILABLE:
        raise HTTPException(400, "Photos and scanned images cannot be read yet. Upload a PDF, Word or text file.")
    data = await file.read()
    if len(data) > MAX_MB * 1024 * 1024:
        raise HTTPException(413, f"File larger than {MAX_MB} MB.")

    if case_id:
        access.case_for(db, user, case_id)
    older = None
    if replaces_id:  # a revised version of a document already on file
        older = _own(db, replaces_id, user)
        case_id = older.case_id

    sha = hashlib.sha256(data).hexdigest()
    storage.write(data, sha, suffix)

    # Same file already analysed in this account => reuse results, zero tokens
    previous = db.query(Document).filter(Document.workspace_id == user.workspace_id, Document.sha256 == sha,
                                         Document.status == "done").first()
    doc = Document(workspace_id=user.workspace_id, case_id=case_id, filename=file.filename, sha256=sha, uploaded_by=user.id,
                   version_note=version_note.strip()[:300])
    if older:
        if older.sha256 == sha:
            raise HTTPException(409, "This is the same file as the current version.")
        root = older.version_of or older.id
        family = db.query(Document).filter((Document.id == root) | (Document.version_of == root)).all()
        doc.version_of, doc.version = root, max(d.version or 1 for d in family) + 1
        for d in family:
            d.superseded = True  # file, chronology and brief stay as history
        # Search reads only the latest version, so a revised record does not show up twice
        db.query(Passage).filter(Passage.document_id.in_([d.id for d in family])).delete(synchronize_session=False)
        if older.case_id:
            access.log(db, db.get(Case, older.case_id), user, "document_version", document=file.filename, version=doc.version)
    db.add(doc)
    db.commit()
    if previous and (previous.brief or not use_ai):
        doc.pages, doc.chronology, doc.citations, doc.brief = previous.pages, previous.chronology, previous.citations, previous.brief
        doc.stats = {**(previous.stats or {}), "reused_from": previous.id}
        doc.status = "done"
        db.add_all([Chunk(document_id=doc.id, idx=c.idx, page_start=c.page_start, page_end=c.page_end, text=c.text, facts=c.facts)
                    for c in previous.chunks])
        passages.copy(db, previous, doc)
        db.commit()
    else:
        enqueue(background, doc, use_ai, use_batch)
        db.commit()
    return doc_dict(doc)


@router.get("")
def list_documents(case_id: int | None = None, user: User = Depends(member), db: Session = Depends(get_db)):
    visible = select(Case.id).where(access.visible_cases_filter(user))
    q = db.query(Document).filter(Document.workspace_id == user.workspace_id,
                                  or_(Document.case_id.is_(None), Document.case_id.in_(visible)))
    if case_id:
        q = q.filter(Document.case_id == case_id)
    return [doc_dict(d) for d in q.order_by(Document.id.desc()).all()]


@router.get("/{doc_id}")
def get_document(doc_id: int, user: User = Depends(member), db: Session = Depends(get_db)):
    d = _own(db, doc_id, user)
    if d.status == "done":
        access.log_document(db, d, user, "document_opened", once_per_minutes=10)
        db.commit()
    out = doc_dict(d, full=True)
    brief_log = db.query(AIOutput.id).filter(AIOutput.document_id == d.id, AIOutput.feature == "doc_brief") \
        .order_by(AIOutput.id.desc()).first()
    out["brief_ai_log_id"] = brief_log[0] if brief_log else None
    return out


@router.delete("/{doc_id}")
def delete_document(doc_id: int, user: User = Depends(member), db: Session = Depends(get_db)):
    d = _own(db, doc_id, user)
    db.delete(d)
    db.commit()
    return {"ok": True}


class Question(BaseModel):
    question: str
    deep: bool = False


@router.post("/{doc_id}/ask")
def ask_document(doc_id: int, body: Question, user: User = Depends(member), db: Session = Depends(get_db)):
    d = _own(db, doc_id, user)
    access.log_document(db, d, user, "document_queried", question=body.question[:200])
    db.commit()
    hits = search(db, body.question, user.workspace_id, [doc_id], k=6)
    if not hits:
        return {"answer": "Not found in the uploaded record.", "sources": []}
    excerpts = "\n\n".join(f"[doc:{c.document_id} p.{c.page_start}-{c.page_end}]\n{c.text}" for c, _ in hits)
    answer = llm.ask(db, feature="doc_qa", system=QA_SYSTEM, user=f"Excerpts:\n{excerpts}\n\nQuestion: {body.question}",
                     smart=body.deep, effort="medium" if body.deep else "low", max_tokens=3000, workspace_id=user.workspace_id)
    log_id = ai_log.record(db, feature="doc_qa", output=answer, user=user, case_id=d.case_id, document_id=d.id,
                           prompt=body.question, sources=[f"{d.filename} p.{c.page_start}-{c.page_end}" for c, _ in hits])
    return {"answer": answer, "ai_log_id": log_id, "sources": [{"document_id": c.document_id, "pages": [c.page_start, c.page_end], "score": round(s, 2)} for c, s in hits]}


def _own(db: Session, doc_id: int, user: User) -> Document:
    d = db.get(Document, doc_id)
    if not d or d.workspace_id != user.workspace_id or (d.case_id and not access.can_see_case(db, user, db.get(Case, d.case_id))):
        raise HTTPException(404, "Document not found")
    return d


@router.get("/{doc_id}/versions")
def versions(doc_id: int, user: User = Depends(member), db: Session = Depends(get_db)):
    d = _own(db, doc_id, user)
    root = d.version_of or d.id
    rows = db.query(Document).filter((Document.id == root) | (Document.version_of == root)).order_by(Document.version.desc()).all()
    users = {u.id: u for u in db.query(User).filter(User.id.in_({r.uploaded_by for r in rows if r.uploaded_by}))}
    return [{**doc_dict(r), "uploaded_by": (users[r.uploaded_by].name if r.uploaded_by in users else None)} for r in rows]


@router.get("/{doc_id}/access")
def access_history(doc_id: int, user: User = Depends(member), db: Session = Depends(get_db)):
    """Who opened, downloaded or questioned this document, and when (all versions)."""
    d = _own(db, doc_id, user)
    root = d.version_of or d.id
    ids = [i for (i,) in db.query(Document.id).filter((Document.id == root) | (Document.version_of == root))]
    rows = db.query(Activity).filter(Activity.document_id.in_(ids)).order_by(Activity.id.desc()).limit(300).all()
    users = {u.id: u for u in db.query(User).filter(User.id.in_({r.user_id for r in rows if r.user_id}))}
    return [{"id": r.id, "action": r.action.removeprefix("document_"), "at": r.created_at, "document_id": r.document_id,
             "who": (users[r.user_id].name or "User") if r.user_id in users else "System",
             "client": users[r.user_id].kind == "client" if r.user_id in users else False,
             "question": (r.detail or {}).get("question")} for r in rows]


@router.get("/{doc_id}/searchable")
def download_searchable(doc_id: int, user: User = Depends(member), db: Session = Depends(get_db)):
    """The scanned document as a searchable PDF: the original pages with the OCR text laid invisibly over them."""
    d = _own(db, doc_id, user)
    if not (d.stats or {}).get("searchable_pdf") or not storage.exists(d.sha256, SEARCHABLE_SUFFIX):
        raise HTTPException(404, "No searchable copy: this document had no scanned pages.")
    access.log_document(db, d, user, "document_downloaded")
    db.commit()
    return storage.download(storage.read(d.sha256, SEARCHABLE_SUFFIX), f"{Path(d.filename).stem} (searchable).pdf")


def _ready(d: Document) -> None:
    if d.status != "done":
        raise HTTPException(400, "The document is still being read. Try again when it shows as ready.")


@router.get("/{doc_id}/text")
def document_text(doc_id: int, user: User = Depends(member), db: Session = Depends(get_db)):
    """The text read from a document, for comparing two versions of an agreement."""
    d = _own(db, doc_id, user)
    _ready(d)
    parts = [re.sub(r"(?m)^\[p\.\d+\]\n", "", c.text) for c in db.query(Chunk).filter(Chunk.document_id == d.id).order_by(Chunk.idx)]
    access.log_document(db, d, user, "document_opened", once_per_minutes=10)
    db.commit()
    return {"id": d.id, "filename": d.filename, "text": "\n\n".join(parts)[:400_000]}


def _docx(data: bytes, name: str):
    return storage.download(data, name)


@router.get("/{doc_id}/typed-copy")
def typed_copy(doc_id: int, label: str = "", pages: str = "", original: str = "photocopy", advocate: str = "",
               page_marks: bool = True, fmt: Literal["docx", "pdf"] = "docx", user: User = Depends(member),
               db: Session = Depends(get_db)):
    """A true typed copy of the document (or chosen pages) in court format, from the text already read. No AI."""
    d = _own(db, doc_id, user)
    _ready(d)
    try:
        data = scan_tools.typed_copy_docx(db, d, label=label[:60], pages=pages[:200], original=original,
                                          advocate=(advocate or user.name or "")[:120], page_marks=page_marks, pdf=fmt == "pdf")
    except ValueError as e:
        raise HTTPException(400, str(e))
    access.log_document(db, d, user, "document_downloaded")
    db.commit()
    return _docx(data, f"{Path(d.filename).stem} - typed copy.{fmt}")


class PagesIn(BaseModel):
    pages: str = ""


def _running(job: dict | None) -> bool:
    import time
    return bool(job) and job.get("status") == "running" and time.time() - (job.get("started") or job.get("since") or 0) < 3600


@router.post("/{doc_id}/translate")
def translate(doc_id: int, body: PagesIn, background: BackgroundTasks, user: User = Depends(member), db: Session = Depends(get_db)):
    """English translation of the chosen pages (AI), prepared in the background; download it when it is done."""
    d = _own(db, doc_id, user)
    _ready(d)
    if not settings.ai_enabled:
        raise HTTPException(503, "AI is not switched on for this account.")
    if _running((d.stats or {}).get("translation")):
        raise HTTPException(409, "A translation of this document is already being prepared.")
    texts = scan_tools.page_texts(db, d)
    try:
        pages = scan_tools.parse_pages(body.pages, len(texts))
    except ValueError as e:
        raise HTTPException(400, str(e))
    if not pages:
        raise HTTPException(400, "No pages to translate.")
    if len(pages) > scan_tools.MAX_TRANSLATE_PAGES:
        raise HTTPException(400, f"Translate up to {scan_tools.MAX_TRANSLATE_PAGES} pages at a time; choose a page range.")
    if not any(scan_tools.needs_translation(t) for n, t in texts if n in pages):
        raise HTTPException(400, "These pages are already in English: nothing to translate.")
    scan_tools.start_translation(db, d, pages)
    background.add_task(scan_tools.translate_job, d.id, pages, user.id)
    return doc_dict(d)


@router.get("/{doc_id}/translation")
def translation(doc_id: int, fmt: Literal["docx", "pdf"] = "docx", user: User = Depends(member), db: Session = Depends(get_db)):
    d = _own(db, doc_id, user)
    try:
        data = scan_tools.translation_docx(db, d, pdf=fmt == "pdf")
    except ValueError as e:
        raise HTTPException(404, str(e))
    access.log_document(db, d, user, "document_downloaded")
    db.commit()
    return _docx(data, f"{Path(d.filename).stem} - English translation.{fmt}")


@router.post("/{doc_id}/ai-read")
def ai_read(doc_id: int, body: PagesIn, background: BackgroundTasks, user: User = Depends(member), db: Session = Depends(get_db)):
    """Read poor scans or handwriting again with AI (the page images), then re-index the document."""
    d = _own(db, doc_id, user)
    _ready(d)
    if not settings.ai_enabled:
        raise HTTPException(503, "AI is not switched on for this account.")
    if Path(d.filename).suffix.lower() not in {".pdf"} | IMAGE_SUFFIXES:
        raise HTTPException(400, "Only scanned PDFs and photos can be read by AI.")
    if _running((d.stats or {}).get("ai_read")):
        raise HTTPException(409, "Pages of this document are already being read.")
    try:
        pages = scan_tools.parse_pages(body.pages or ",".join(map(str, (d.stats or {}).get("unread_pages") or [])), d.pages or 0)
    except ValueError as e:
        raise HTTPException(400, str(e))
    if not pages:
        raise HTTPException(400, "Choose the pages to read (for example 3-5, 9).")
    if len(pages) > scan_tools.MAX_AI_READ_PAGES:
        raise HTTPException(400, f"Read up to {scan_tools.MAX_AI_READ_PAGES} pages at a time.")
    scan_tools.start_ai_read(db, d, pages)
    background.add_task(scan_tools.ai_read_job, d.id, pages, user.id)
    return doc_dict(d)


@router.get("/{doc_id}/file")
def download(doc_id: int, user: User = Depends(member), db: Session = Depends(get_db)):
    d = _own(db, doc_id, user)
    suffix = Path(d.filename).suffix.lower()
    if not storage.exists(d.sha256, suffix):
        raise HTTPException(410, "File no longer available.")
    access.log_document(db, d, user, "document_downloaded")
    db.commit()
    return storage.download(storage.read(d.sha256, suffix), d.filename)


# ---------- contradictions and omissions between a witness's statements ----------

class ContraDoc(BaseModel):
    id: int
    role: Literal["fir", "police", "magistrate", "chief", "cross", "complaint", "chargesheet", "medical", "other"] = "other"
    pages: str = Field("", max_length=80)


class ContraIn(BaseModel):
    docs: list[ContraDoc] = Field(min_length=2, max_length=8)
    witness: str = Field("", max_length=120)
    focus: str = Field("", max_length=300)
    deep: bool = True


@router.post("/contradictions")
def contradictions(body: ContraIn, user: User = Depends(member), db: Session = Depends(get_db)):
    """Compare a witness's statements (in the order they were made): contradictions, omissions and improvements, each
    quote checked against the page it is said to be on, with questions for cross-examination."""
    from ..services import contradictions as C

    if len({d.id for d in body.docs}) != len(body.docs):
        raise HTTPException(400, "Each document can be chosen once.")
    docs = []
    for x in body.docs:
        d = _own(db, x.id, user)
        if d.status != "done":
            raise HTTPException(409, f"{d.filename} is still being read. Try again when it is ready.")
        docs.append((d, x.role, x.pages))
        access.log_document(db, d, user, "document_queried", question=f"contradictions: {body.witness[:100]}")
    db.commit()
    try:
        return C.find(db, user, docs, witness=body.witness, focus=body.focus, deep=body.deep)
    except ValueError as e:
        raise HTTPException(400, str(e))


class ContraExportIn(BaseModel):
    result: dict
    title: str = Field("", max_length=200)
    fmt: Literal["docx", "pdf"] = "docx"


@router.post("/contradictions/export")
def contradictions_export(body: ContraExportIn, user: User = Depends(member)):
    from fastapi.responses import Response
    from ..services import contradictions as C

    data = C.report(body.result, pdf=body.fmt == "pdf", author=user.name or "", title=body.title)
    return Response(data, media_type="application/pdf" if body.fmt == "pdf" else "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    headers={"Content-Disposition": f'attachment; filename="Contradictions and omissions.{body.fmt}"'})
