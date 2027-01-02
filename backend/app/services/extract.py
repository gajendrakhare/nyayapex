"""Text extraction from PDF / DOCX / text and scanned images. Zero tokens - pure Python, OCR by Tesseract on the server.

A scanned page (or a photo of one) is read by Tesseract in English and the Indian languages installed on the server
(Hindi first). One OCR pass gives both the text and a searchable PDF: the scan as it is, with the read text laid
invisibly over it, so the user can search and copy it while the page still looks like the original.
"""

import io
import os
from dataclasses import dataclass
from pathlib import Path

import pymupdf as fitz

try:
    import pytesseract
    from PIL import Image, ImageOps, ImageSequence

    pytesseract.get_tesseract_version()
    OCR_AVAILABLE = True
except Exception:  # binary not installed
    OCR_AVAILABLE = False

MIN_TEXT_CHARS = 40  # below this a PDF page is treated as scanned
DOCX_CHARS_PER_PAGE = 2800
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp"}
OCR_DPI = 300
# English first, then Indian languages in the order they are tried; only those installed on the server are used.
WANTED_LANGS = os.environ.get("NYAY_OCR_LANGS", "eng+hin+mar").split("+")


def ocr_langs() -> str:
    if not OCR_AVAILABLE:
        return ""
    try:
        have = set(pytesseract.get_languages(config=""))
    except Exception:
        have = {"eng"}
    return "+".join(l for l in WANTED_LANGS if l in have) or "eng"


def _ocr_image(img: "Image.Image", langs: str, dpi: int = OCR_DPI) -> tuple[str, bytes]:
    """OCR one page image: (text, one-page searchable PDF). `dpi` sizes the PDF page (A4 at 300 dpi is 2480 px wide)."""
    img = ImageOps.exif_transpose(img).convert("RGB")  # phone photos carry their rotation in EXIF
    if max(img.size) < 1800:  # small phone images read better enlarged
        f = 1800 / max(img.size)
        img = img.resize((int(img.width * f), int(img.height * f)))
        dpi = int(dpi * f)
    pdf = pytesseract.image_to_pdf_or_hocr(img, extension="pdf", lang=langs, config=f"--dpi {dpi}")
    with fitz.open(stream=pdf, filetype="pdf") as one:
        text = one[0].get_text("text")
    if not text.strip():  # fall back to plain OCR if the text layer came back empty
        text = pytesseract.image_to_string(img, lang=langs)
    return text, pdf


@dataclass
class Page:
    number: int  # 1-indexed
    text: str
    ocr: bool = False

    def __post_init__(self):
        self.text = self.text.replace("\x00", "")  # some PDFs carry NUL characters, which PostgreSQL text cannot store


def extract_pages(path: Path) -> list[Page]:
    return extract(path)[0]


def extract(path: Path) -> tuple[list[Page], bytes | None]:
    """The pages' text, and a searchable PDF when any page had to be read by OCR (else None)."""
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return _extract_pdf(path)
    if suffix in IMAGE_SUFFIXES:
        return _extract_images(path)
    if suffix == ".docx":
        return _extract_docx(path), None
    if suffix == ".txt":
        return _split_text(path.read_text(encoding="utf-8", errors="ignore")), None
    raise ValueError(f"Unsupported file type: {suffix}")


def _extract_pdf(path: Path) -> tuple[list[Page], bytes | None]:
    pages: list[Page] = []
    langs = ocr_langs()
    with fitz.open(path) as doc, fitz.open() as out:
        for i, page in enumerate(doc, start=1):
            text = page.get_text("text")
            if len(text.strip()) < MIN_TEXT_CHARS and OCR_AVAILABLE:
                pix = page.get_pixmap(dpi=OCR_DPI)
                img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                text, pdf = _ocr_image(img, langs)
                pages.append(Page(i, text, ocr=True))
                with fitz.open(stream=pdf, filetype="pdf") as one:
                    out.insert_pdf(one)
            else:
                pages.append(Page(i, text))
                out.insert_pdf(doc, from_page=i - 1, to_page=i - 1)
        searchable = out.tobytes(garbage=3, deflate=True) if any(p.ocr for p in pages) else None
    return pages, searchable


def _extract_images(path: Path) -> tuple[list[Page], bytes | None]:
    """A photo or scan saved as an image (a TIFF may hold many pages)."""
    if not OCR_AVAILABLE:
        raise ValueError("Photos and scanned images cannot be read yet: text recognition (OCR) is not set up on the server.")
    langs = ocr_langs()
    pages: list[Page] = []
    with Image.open(path) as im, fitz.open() as out:
        for i, frame in enumerate(ImageSequence.Iterator(im), start=1):
            # a photo has no page size: treat its longer side as the height of an A4 page (11.69 in)
            dpi = max(72, int(max(frame.size) / 11.69))
            text, pdf = _ocr_image(frame.copy(), langs, dpi)
            pages.append(Page(i, text, ocr=True))
            with fitz.open(stream=pdf, filetype="pdf") as one:
                out.insert_pdf(one)
        return pages, out.tobytes(garbage=3, deflate=True)


def extract_pdf_bytes(data: bytes) -> list[Page]:
    """Born-digital PDFs held in memory (public judgments) - no temp file, no OCR."""
    with fitz.open(stream=data, filetype="pdf") as doc:
        return [Page(i, page.get_text("text")) for i, page in enumerate(doc, start=1)]


def ocr_pdf_bytes(data: bytes, max_pages: int = 40, langs: str = "eng", dpi: int = 200) -> list[Page]:
    """A scanned PDF held in memory, read page by page by Tesseract (text only, no searchable PDF). Pages that already
    carry text keep it. Pages after `max_pages` are left out, so one very long scan cannot hold up a bulk import."""
    if not OCR_AVAILABLE:
        raise RuntimeError("Tesseract is not installed")
    out: list[Page] = []
    with fitz.open(stream=data, filetype="pdf") as doc:
        for i, page in enumerate(doc, start=1):
            if i > max_pages:
                break
            text = page.get_text("text")
            if len(text.strip()) >= MIN_TEXT_CHARS:
                out.append(Page(i, text))
                continue
            pix = page.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY)
            img = Image.frombytes("L", (pix.width, pix.height), pix.samples)
            out.append(Page(i, pytesseract.image_to_string(img, lang=langs, config="--psm 3"), ocr=True))
    return out


def _extract_docx(path: Path) -> list[Page]:
    import docx

    document = docx.Document(str(path))
    text = "\n".join(p.text for p in document.paragraphs)
    return _split_text(text)


def _split_text(text: str) -> list[Page]:
    pages, buf, n = [], [], 1
    size = 0
    for line in text.splitlines():
        buf.append(line)
        size += len(line)
        if size >= DOCX_CHARS_PER_PAGE:
            pages.append(Page(n, "\n".join(buf)))
            buf, size, n = [], 0, n + 1
    if buf:
        pages.append(Page(n, "\n".join(buf)))
    return pages
