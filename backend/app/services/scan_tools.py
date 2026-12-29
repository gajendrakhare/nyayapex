"""Tools for a document's pages after upload: a typed copy in court format, an English translation, and AI reading of
pages that OCR could not read well.

Page text comes from what was already read: the searchable PDF for a scan (its OCR text layer), the original PDF's
own text, or the stored chunks for Word and text files. Pages read again by AI replace the OCR text for those pages.
"""

import base64
import io
import json
import logging
import re
import time
from pathlib import Path

import pymupdf as fitz
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt
from sqlalchemy.orm import Session

from ..db import SessionLocal
from ..models import Chunk, Document, User
from . import ai_log, llm, passages, storage
from .chunker import chunk_pages
from .citations import extract_document_citations
from .clean import clean_pages
from .dates import extract_chronology
from .extract import IMAGE_SUFFIXES, MIN_TEXT_CHARS, Page
from .filing_docx import Builder

log = logging.getLogger(__name__)
SEARCHABLE_SUFFIX = ".ocr.pdf"  # same as pipeline.SEARCHABLE_SUFFIX
INDIC = re.compile(r"[\u0900-\u0DFF\u0600-\u06FF]")  # Devanagari to Malayalam, and Urdu (Arabic script)
INDIC_FONT = "Mangal"  # Word's complex-script font for Devanagari on Windows
PAGE_TAG = re.compile(r"^\[p\.\d+\]\s*$\n?", re.M)  # page markers the chunker puts in chunk text
MAX_TRANSLATE_PAGES = 60
MAX_AI_READ_PAGES = 20


# ------------------------------------------------------------------ page text
def _stats(doc: Document) -> dict:
    return dict(doc.stats or {})


def _set_stats(db: Session, doc: Document, **kv) -> None:
    s = _stats(doc)
    s.update(kv)
    doc.stats = s  # a new dict, so SQLAlchemy sees the change
    db.commit()


def _stored_json(sha: str, suffix: str | None) -> dict:
    if not suffix or not storage.exists(sha, suffix):
        return {}
    return json.loads(storage.read(sha, suffix).decode("utf-8"))


def page_texts(db: Session, doc: Document) -> list[tuple[int, str]]:
    """[(page number, text)] in page order, with pages re-read by AI in place of their OCR text."""
    s = _stats(doc)
    suffix = Path(doc.filename).suffix.lower()
    out: list[tuple[int, str]] = []
    src = None
    if s.get("searchable_pdf") and storage.exists(doc.sha256, SEARCHABLE_SUFFIX):
        src = storage.read(doc.sha256, SEARCHABLE_SUFFIX)
    elif suffix == ".pdf" and storage.exists(doc.sha256, suffix):
        src = storage.read(doc.sha256, suffix)
    if src:
        with fitz.open(stream=src, filetype="pdf") as pdf:
            out = [(i, p.get_text("text")) for i, p in enumerate(pdf, start=1)]
    else:  # Word / text: the stored chunks, grouped by the page they start on
        pages: dict[int, list[str]] = {}
        for c in db.query(Chunk).filter(Chunk.document_id == doc.id).order_by(Chunk.idx):
            pages.setdefault(c.page_start, []).append(PAGE_TAG.sub("", c.text))
        out = [(n, "\n\n".join(t)) for n, t in sorted(pages.items())]
    ai = {int(k): v for k, v in _stored_json(doc.sha256, (s.get("ai_read") or {}).get("file")).items()}
    return [(n, ai.get(n, t)) for n, t in out]


def parse_pages(spec: str | None, total: int) -> list[int]:
    """'1-3, 7' -> [1, 2, 3, 7] within 1..total; empty means every page."""
    if not spec or not spec.strip():
        return list(range(1, total + 1))
    out: list[int] = []
    for part in spec.replace(" ", "").split(","):
        if not part:
            continue
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", part)
        if not m:
            raise ValueError(f"Pages must look like 1-3, 7 (got '{part}').")
        a, b = int(m[1]), int(m[2] or m[1])
        out += [n for n in range(min(a, b), max(a, b) + 1) if 1 <= n <= total]
    return sorted(set(out))


def _paragraphs(text: str) -> list[str]:
    """OCR lines back into paragraphs: blank lines split them; short lines (addresses, headings, table rows) stay on
    their own line."""
    out: list[str] = []
    for block in re.split(r"\n\s*\n", text.replace("\r", "")):
        lines = [ln.strip() for ln in block.split("\n") if ln.strip()]
        if not lines:
            continue
        buf = lines[0]
        for ln in lines[1:]:
            prev_short = len(buf.split("\n")[-1]) < 45 or buf.endswith((":", ";"))
            buf += ("\n" if prev_short else " ") + ln
        out.append(buf)
    return out


def _indic_font(b: Builder) -> None:
    """Hindi and other Indian scripts are 'complex script' text in Word: give them a font and the same size."""
    rpr = b.doc.styles["Normal"].element.get_or_add_rPr()
    rpr.rFonts.set(qn("w:cs"), INDIC_FONT)
    sz = rpr.find(qn("w:szCs"))
    if sz is None:
        sz = rpr.makeelement(qn("w:szCs"), {})
        rpr.append(sz)
    sz.set(qn("w:val"), "28")


class _PdfBuilder:
    """The few Builder calls the typed copy and the translation use, written as a PDF in the same court layout."""

    def __init__(self, title: str):
        from .draft_docx import _Pdf
        self.pdf = _Pdf(False, title, "", "")

    def center(self, text: str, bold: bool = True, size: int = 14, underline: bool = False, space_after: int = 6):
        self.pdf.p(text, bold=bold, align=WD_ALIGN_PARAGRAPH.CENTER, size=size, after=space_after)

    def para(self, text: str):
        self.pdf.p(text)

    def right(self, text: str):
        self.pdf.p(text.strip("\n"), align=WD_ALIGN_PARAGRAPH.RIGHT, before=24)

    def note(self, text: str):
        self.pdf.p(text, align=WD_ALIGN_PARAGRAPH.RIGHT, size=10, after=2)

    def save(self, author: str = "") -> bytes:
        self.pdf.author = author
        return self.pdf.save()


def _small_note(b, text: str, align=WD_ALIGN_PARAGRAPH.RIGHT) -> None:
    if isinstance(b, _PdfBuilder):
        return b.note(text)
    p = b.doc.add_paragraph()
    p.alignment = align
    r = p.add_run(text)
    r.italic, r.font.size = True, Pt(10)


# ------------------------------------------------------------------ typed copy
def typed_copy_docx(db: Session, doc: Document, *, label: str = "", pages: str = "", original: str = "photocopy",
                    advocate: str = "", page_marks: bool = True, pdf: bool = False) -> bytes:
    texts = page_texts(db, doc)
    wanted = set(parse_pages(pages, len(texts)))
    chosen = [(n, t) for n, t in texts if n in wanted]
    if not chosen:
        raise ValueError("No pages to copy.")
    b = _PdfBuilder("True typed copy") if pdf else Builder(draft=False)
    if not pdf:
        _indic_font(b)
    if label.strip():
        b.center(label.strip().upper(), size=14)
    b.center("TRUE TYPED COPY", size=14, underline=True, space_after=12)
    for n, t in chosen:
        if page_marks:
            _small_note(b, f"[Page {n} of the original]")
        paras = _paragraphs(t)
        if not paras:
            b.para("[No text could be read on this page of the original.]")
        for para in paras:
            b.para(para)
    b.para("")
    what = {"original": "the original", "photocopy": "the photocopy", "certified": "the certified copy"}.get(original, "the copy")
    b.para(f"Certified that the above is a true typed copy of {what} of the document"
           + (f" filed as {label.strip()}" if label.strip() else "") + ".")
    b.right("\n\n" + (advocate.strip() or "Advocate") + "\n(Advocate)")
    return b.save(author=advocate.strip())


# ------------------------------------------------------------------ translation
TRANSLATE_SYSTEM = (
    "You translate pages of an Indian legal document (FIR, notice, order, deed, revenue record, agreement, letter) from "
    "Hindi or another Indian language into English for filing in an Indian court. Translate faithfully and completely, "
    "line by line, in plain legal English: keep every name, number, date, section, khasra or survey number, amount and "
    "place exactly as written (names transliterated, not translated); keep headings, numbering and table rows; translate "
    "stamps, seals and endorsements in square brackets, e.g. [Seal: Police Station Kotwali]. Where a word cannot be read "
    "or is unclear write [illegible] or [unclear: original word]. Do not summarise, explain, correct or add anything. "
    "Text already in English stays as it is. Each page starts with a line '=== PAGE n ==='; keep those lines exactly, and "
    "output only the translated pages.")
PAGE_MARK = re.compile(r"^=== PAGE (\d+) ===\s*$", re.M)


def needs_translation(text: str) -> bool:
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and sum(1 for c in letters if INDIC.match(c)) / len(letters) > 0.15


def start_translation(db: Session, doc: Document, pages: list[int]) -> None:
    _set_stats(db, doc, translation={"status": "running", "done": 0, "of": len(pages), "pages": pages, "started": int(time.time())})


def translate_job(doc_id: int, pages: list[int], user_id: int) -> None:
    """Background: translate the chosen pages in batches of about 6,000 characters and store the result."""
    db = SessionLocal()
    try:
        doc, user = db.get(Document, doc_id), db.get(User, user_id)
        texts = dict(page_texts(db, doc))
        result: dict[int, str] = {}
        batch: list[int] = []

        def run(nums: list[int]) -> None:
            todo = [n for n in nums if needs_translation(texts.get(n, ""))]
            for n in nums:
                if n not in todo:
                    result[n] = texts.get(n, "").strip()  # already English (or blank): kept as it is
            if todo:
                src = "\n\n".join(f"=== PAGE {n} ===\n{texts[n].strip()}" for n in todo)
                out = llm.ask(db, feature="translate", system=TRANSLATE_SYSTEM, user=src, smart=True, effort="medium",
                              max_tokens=16000, think=False, workspace_id=doc.workspace_id)
                parts = PAGE_MARK.split(out or "")
                got = {int(parts[i]): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}
                for n in todo:
                    result[n] = got.get(n, "[This page was not translated - translate it again.]")
            doc2 = db.get(Document, doc_id)
            tr = dict(_stats(doc2).get("translation") or {})
            tr["done"] = len(result)
            _set_stats(db, doc2, translation=tr)

        size = 0
        for n in pages:
            t = texts.get(n, "")
            if batch and size + len(t) > 6000:
                run(batch)
                batch, size = [], 0
            batch.append(n)
            size += len(t)
        if batch:
            run(batch)
        suffix = f".tr{int(time.time())}.json"
        storage.write(json.dumps({str(k): v for k, v in result.items()}, ensure_ascii=False).encode("utf-8"), doc.sha256, suffix)
        log_id = ai_log.record(db, feature="translate", output="\n\n".join(f"[Page {n}]\n{result[n]}" for n in sorted(result))[:20000],
                               user=user, case_id=doc.case_id, document_id=doc.id,
                               prompt=f"English translation of {doc.filename}, pages {pages[0]}-{pages[-1]}", sources=[doc.filename])
        doc = db.get(Document, doc_id)
        _set_stats(db, doc, translation={**(_stats(doc).get("translation") or {}), "status": "done", "done": len(result),
                                         "file": suffix, "ai_log_id": log_id, "finished": int(time.time())})
    except Exception as e:
        log.exception("translation failed for document %s", doc_id)
        db.rollback()
        doc = db.get(Document, doc_id)
        _set_stats(db, doc, translation={**(_stats(doc).get("translation") or {}), "status": "failed",
                                         "error": str(getattr(e, "detail", e))[:500]})
    finally:
        db.close()


def translation_docx(db: Session, doc: Document, pdf: bool = False) -> bytes:
    tr = _stats(doc).get("translation") or {}
    data = _stored_json(doc.sha256, tr.get("file"))
    if not data:
        raise ValueError("No translation yet.")
    b = _PdfBuilder("English translation") if pdf else Builder(draft=False)
    if not pdf:
        _indic_font(b)
    b.center("ENGLISH TRANSLATION", size=14, underline=True)
    b.center(f"of {Path(doc.filename).stem}", bold=False, size=12, space_after=12)
    for n in sorted(int(k) for k in data):
        _small_note(b, f"[Page {n} of the original]")
        for para in _paragraphs(data[str(n)]) or ["[No text on this page.]"]:
            b.para(para)
    b.para("")
    b.para("This translation was prepared with AI assistance from the text read from the original. It must be checked "
           "against the original, line by line, before it is certified or filed.")
    b.para("Certified that the above is a true and correct English translation of the original document.")
    b.right("\n\n(Translator / Advocate)\nName: ____________________\nDate: ____________________")
    return b.save()


# ------------------------------------------------------------------ AI reading of poor scans
READ_SYSTEM = (
    "You read one page of a scanned or photographed Indian legal document and write out its text exactly as it appears, "
    "in the original language and script (Hindi stays in Devanagari, English in English). Keep the line order, headings, "
    "numbering and table rows (cells separated by ' | '). Keep every name, number, date, section and amount exactly. "
    "Handwriting: read it as written. Write [illegible] for a word you cannot read, and describe stamps, seals and "
    "signatures in square brackets, e.g. [signature], [round seal: Tehsildar, Sadar]. Output only the page text.")


def page_image(doc: Document, n: int) -> bytes:
    """PNG of page n of the original (PDF page or image frame), at most about 2000 px on the long side."""
    suffix = Path(doc.filename).suffix.lower()
    data = storage.read(doc.sha256, suffix)
    if suffix == ".pdf":
        with fitz.open(stream=data, filetype="pdf") as pdf:
            page = pdf[n - 1]
            zoom = min(2000 / max(page.rect.width, page.rect.height), 200 / 72)
            return page.get_pixmap(matrix=fitz.Matrix(zoom, zoom)).tobytes("png")
    if suffix in IMAGE_SUFFIXES:
        from PIL import Image, ImageOps, ImageSequence
        with Image.open(io.BytesIO(data)) as im:
            frame = ImageOps.exif_transpose(list(ImageSequence.Iterator(im))[n - 1].copy()).convert("RGB")
            frame.thumbnail((2000, 2000))
            buf = io.BytesIO()
            frame.save(buf, "PNG")
            return buf.getvalue()
    raise ValueError("Only scanned PDFs and images can be read by AI.")


def start_ai_read(db: Session, doc: Document, pages: list[int]) -> None:
    _set_stats(db, doc, ai_read={**(_stats(doc).get("ai_read") or {}), "status": "running", "done": 0, "of": len(pages),
                                 "running_pages": pages})


def ai_read_job(doc_id: int, pages: list[int], user_id: int) -> None:
    """Background: read each chosen page image with AI, keep the result in place of its OCR text, and re-index."""
    db = SessionLocal()
    try:
        doc, user = db.get(Document, doc_id), db.get(User, user_id)
        prev = _stats(doc).get("ai_read") or {}
        read = {int(k): v for k, v in _stored_json(doc.sha256, prev.get("file")).items()}
        for i, n in enumerate(pages, start=1):
            img = page_image(doc, n)
            read[n] = (llm.ask(db, feature="ai_read", system=READ_SYSTEM, user=f"Page {n} of {doc.filename}.",
                               images=[img], smart=True, effort="medium", max_tokens=8000, think=False,
                               workspace_id=doc.workspace_id) or "").strip()
            doc = db.get(Document, doc_id)
            _set_stats(db, doc, ai_read={**(_stats(doc).get("ai_read") or {}), "done": i})
        suffix = f".ai{int(time.time())}.json"
        storage.write(json.dumps({str(k): v for k, v in read.items()}, ensure_ascii=False).encode("utf-8"), doc.sha256, suffix)
        log_id = ai_log.record(db, feature="ai_read", output="\n\n".join(f"[Page {n}]\n{read[n]}" for n in pages)[:20000],
                               user=user, case_id=doc.case_id, document_id=doc.id,
                               prompt=f"AI reading of {doc.filename}, pages {', '.join(map(str, pages))}", sources=[doc.filename])
        doc = db.get(Document, doc_id)
        _set_stats(db, doc, ai_read={"status": "done", "file": suffix, "pages": sorted(read), "ai_log_id": log_id,
                                     "finished": int(time.time())})
        reindex(db, doc)
    except Exception as e:
        log.exception("AI reading failed for document %s", doc_id)
        db.rollback()
        doc = db.get(Document, doc_id)
        _set_stats(db, doc, ai_read={**(_stats(doc).get("ai_read") or {}), "status": "failed",
                                     "error": str(getattr(e, "detail", e))[:500]})
    finally:
        db.close()


def reindex(db: Session, doc: Document) -> None:
    """Rebuild the document's chunks, chronology, citations and search passages from page_texts() (no AI)."""
    pages = [Page(n, t, ocr=True) for n, t in page_texts(db, doc)]
    cleaned, st = clean_pages(pages)
    chunks = chunk_pages(cleaned)
    db.query(Chunk).filter(Chunk.document_id == doc.id).delete()
    db.add_all([Chunk(document_id=doc.id, idx=c.idx, page_start=c.page_start, page_end=c.page_end, text=c.text) for c in chunks])
    doc.chronology = extract_chronology(cleaned)
    doc.citations = extract_document_citations(cleaned)
    db.commit()
    extra = passages.build(db, doc, cleaned)
    s = _stats(doc)
    s.update({"chunks": len(chunks), "unread_pages": [p.number for p in pages if len(p.text.strip()) < MIN_TEXT_CHARS][:500]})
    s.update({k: v for k, v in extra.items() if k not in s or k.startswith("passages")})
    doc.stats = s
    db.commit()
