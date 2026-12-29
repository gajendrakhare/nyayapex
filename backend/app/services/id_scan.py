"""Read a Bar Council ID card, Certificate of Practice, college ID or visiting card, so the sign-up form can be filled in.

The picture is read once and thrown away: nothing is stored here (the member uploads the card separately, as proof, only
if they choose to). Every value goes back to the form, where the member checks and corrects it before saving.
"""

from fastapi import HTTPException
from sqlalchemy.orm import Session

from . import llm

MAX_MB = 8
KINDS = ["bar_council_id", "certificate_of_practice", "enrolment_certificate", "college_id", "visiting_card", "other"]

SCHEMA = {
    "type": "object",
    "properties": {
        "kind": {"type": "string", "enum": KINDS},
        "readable": {"type": "boolean", "description": "false if the picture is too blurred, dark or cut off to read"},
        "name": {"type": "string"},
        "state_bar_council": {"type": "string", "description": "the State Bar Council that issued it, e.g. 'Delhi', 'Uttar Pradesh'"},
        "bar_enrolment_no": {"type": "string", "description": "enrolment / registration number exactly as printed, e.g. D/1234/2015"},
        "enrolment_year": {"type": "string", "description": "four-digit year of enrolment, only if printed or part of the number"},
        "aor_code": {"type": "string"},
        "college": {"type": "string"},
        "student_id": {"type": "string"},
        "course": {"type": "string"},
        "firm_name": {"type": "string"},
        "designation": {"type": "string"},
        "city": {"type": "string"},
        "phone": {"type": "string"},
        "email": {"type": "string"},
    },
    "required": ["kind", "readable", "name", "state_bar_council", "bar_enrolment_no", "enrolment_year", "aor_code", "college",
                 "student_id", "course", "firm_name", "designation", "city", "phone", "email"],
}

SYSTEM = """You read one Indian identity card or certificate and copy what is printed on it into fields.
Copy text exactly as printed (spelling, slashes, hyphens, capitals of numbers). Never guess or complete a value that is not
printed or not clearly legible: leave the field as an empty string instead. A photo, signature, hologram or seal is not a field.
- bar_enrolment_no: the advocate's enrolment / registration number from a State Bar Council card or certificate.
- enrolment_year: only if a date of enrolment is printed, or the enrolment number visibly ends in the year (e.g. D/1234/2015 -> 2015).
- state_bar_council: the State name of the issuing Bar Council, without the words "Bar Council of".
- For a visiting card, firm_name is the firm or chamber, designation the person's title (Advocate, Partner, Legal Manager).
- name: the person's name without titles such as Adv., Mr., Ms., Dr.
Set readable=false and leave fields empty if the picture is not a card or certificate, or cannot be read."""


def _pngs(data: bytes, suffix: str) -> list[bytes]:
    """The photo (or the first two PDF pages) as PNGs no larger than 1600 px a side."""
    import pymupdf

    out = []
    try:
        if suffix == ".pdf":
            with pymupdf.open(stream=data, filetype="pdf") as doc:
                for page in list(doc)[:2]:
                    zoom = min(1600 / max(page.rect.width, page.rect.height, 1), 200 / 72)
                    out.append(page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False).tobytes("png"))
        else:
            pix = pymupdf.Pixmap(data)
            if pix.alpha:
                pix = pymupdf.Pixmap(pix, 0)  # drop transparency
            if pix.n not in (1, 3):
                pix = pymupdf.Pixmap(pymupdf.csRGB, pix)  # e.g. a CMYK JPG
            while max(pix.width, pix.height) > 1600:
                pix.shrink(1)  # halves each side
            out.append(pix.tobytes("png"))
    except Exception:
        raise HTTPException(400, "This file could not be opened. Upload a photo (JPG or PNG) or a PDF.")
    if not out:
        raise HTTPException(400, "The file has no pages.")
    return out


def read_card(db: Session, data: bytes, suffix: str, workspace_id: int | None) -> dict:
    images = _pngs(data, suffix)
    res = llm.ask(db, feature="id_scan", system=SYSTEM, images=images, schema=SCHEMA, effort="low", think=False,
                  max_tokens=1200, use_cache=False, workspace_id=workspace_id,
                  user="Read this card or certificate and fill in the fields.")
    fields = {k: " ".join(str(res.get(k) or "").split())[:160] for k in SCHEMA["properties"] if k not in ("kind", "readable")}
    if not (len(fields["enrolment_year"]) == 4 and fields["enrolment_year"].isdigit()):
        fields["enrolment_year"] = ""
    return {"kind": res.get("kind") or "other", "readable": bool(res.get("readable")), "fields": {k: v for k, v in fields.items() if v}}
