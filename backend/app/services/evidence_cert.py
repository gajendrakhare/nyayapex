"""Certificate for an electronic record under section 63(4)(c) of the Bharatiya Sakshya Adhiniyam, 2023.

The wording follows THE SCHEDULE to the Adhiniyam as published in the Gazette of India (Act 47 of 2023): Part A is
filled by the party, Part B by the expert, and the hash report is enclosed with the certificate. The hash values are
worked out in the user's browser, so the evidence itself never reaches the server.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

SOURCES = [("computer", "Computer / Storage Media"), ("dvr", "DVR"), ("mobile", "Mobile"), ("flash", "Flash Drive"),
           ("cd", "CD/DVD"), ("server", "Server"), ("cloud", "Cloud"), ("other", "Other")]
CONTROL = [("owned", "Owned"), ("maintained", "Maintained"), ("managed", "Managed"), ("operated", "Operated")]
ALGOS = [("sha1", "SHA1", 40), ("sha256", "SHA256", 64), ("md5", "MD5", 32)]
ON, OFF = "\u2612", "\u2610"  # ballot box with X / empty ballot box
GAP = "\u2003\u2002"
NB = "\u00a0"

PARA_CONTROL = (
    "The digital device or the digital record source was under the lawful control for regularly creating, storing or "
    "processing information for the purposes of carrying out regular activities and during this period, the computer or "
    "the communication device was working properly and the relevant information was regularly fed into the computer "
    "during the ordinary course of business. If the computer/digital device at any point of time was not working "
    "properly or out of operation, then it has not affected the electronic/digital record or its accuracy. The digital "
    "device or the source of the digital record is:\u2014")

HEX = re.compile(r"[0-9a-f]+")


def _b(v: str | None, n: int = 20) -> str:
    v = (v or "").strip()
    return v if v else "_" * n


def _boxes(items, chosen) -> str:
    return GAP.join(_box(k in chosen, label) for k, label in items)


def _box(on: bool, label: str) -> str:
    """One tick box with its label, kept on one line."""
    return f"{ON if on else OFF}{NB}{label.replace(' ', NB)}"


def _hash_lines(f: dict) -> list[str]:
    out = [f"{label} value:\n{clean_hash(f.get(k))}" for k, label, _ in ALGOS if clean_hash(f.get(k))]
    if (f.get("other_value") or "").strip():
        out.append(f"{(f.get('other_alg') or 'Other').strip()} value:\n{f['other_value'].strip()}")
    return out


def clean_hash(v: str | None) -> str:
    return re.sub(r"[\s:]", "", (v or "")).lower()


def validate(body: dict) -> list[str]:
    """Problems that stop the certificate from being made (shown to the user)."""
    errs = []
    if not ((body.get("party") or {}).get("name") or "").strip():
        errs.append("Give the name of the person signing Part A (the party producing the record).")
    dev = body.get("device") or {}
    if not dev.get("sources"):
        errs.append("Tick at least one source of the record (computer, mobile, DVR, server ...).")
    elif "other" in dev["sources"] and not (dev.get("other_source") or "").strip():
        errs.append("Describe the 'other' source of the record.")
    files = body.get("files") or []
    if not files:
        errs.append("Add at least one electronic record (file) with its hash value.")
    for i, f in enumerate(files, 1):
        have = False
        for key, label, n in ALGOS:
            h = clean_hash(f.get(key))
            if h:
                have = True
                if len(h) != n or not HEX.fullmatch(h):
                    errs.append(f"Record {i}: the {label} value should be {n} hexadecimal characters.")
        if (f.get("other_value") or "").strip():
            have = True
            if not (f.get("other_alg") or "").strip():
                errs.append(f"Record {i}: name the other hash algorithm.")
        if not have:
            errs.append(f"Record {i} ({f.get('name') or 'no name'}) has no hash value.")
    return errs


def _algos_used(files) -> set[str]:
    used = {k for f in files for k, _, _ in ALGOS if clean_hash(f.get(k))}
    if any((f.get("other_value") or "").strip() for f in files):
        used.add("other")
    return used


class _Writer:
    """The same few calls written either as a Word file or as a PDF, both in the court layout."""

    def __init__(self, pdf: bool, title: str):
        self.pdf = pdf
        if pdf:
            from .draft_docx import _Pdf
            self.w = _Pdf(False, title, "", "")
        else:
            from .filing_docx import Builder
            self.w = Builder(draft=False)
            self.w.new_part()

    def center(self, text, size=14, bold=True, after=6):
        if self.pdf:
            self.w.p(text, bold=bold, align=WD_ALIGN_PARAGRAPH.CENTER, size=size, after=after)
        else:
            self.w.center(text, bold=bold, size=size, space_after=after)

    def para(self, text, num=None, bold=False, size=None, left=0.0, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=6, mono=False):
        if self.pdf:
            self.w.p(text, bold=bold, align=align, size=size, left=left, hang=1.0 if num else 0.0, num=num, after=after, mono=mono)
            return
        p = self.w.para(text, bold=bold, indent_cm=left, number=num, align=align)
        p.paragraph_format.space_after = Pt(after)
        if size:
            for r in p.runs:
                r.font.size = Pt(size)
        if mono:
            for r in p.runs:
                r.font.name = "Courier New"

    def right(self, text):
        self.para(text, align=WD_ALIGN_PARAGRAPH.RIGHT)

    def page(self):
        if self.pdf:
            self.w.page_break()
        else:
            self.w.new_part()

    def save(self, author: str) -> bytes:
        if self.pdf:
            self.w.author = author
            return self.w.save()
        return self.w.save(author=author)


def _who(p: dict) -> str:
    rel = {"son": "son of", "daughter": "daughter of", "spouse": "spouse of"}.get(p.get("relation") or "", "son/daughter/spouse of")
    at = {"residing": "residing at", "employed": "employed at"}.get(p.get("capacity") or "", "residing/employed at")
    return f"I, {_b(p.get('name'))} (Name), {rel} {_b(p.get('parent'))}, {at} {_b(p.get('address'), 30)} do hereby solemnly affirm and sincerely state and submit as follows:\u2014"


def _al(text: str):
    """Justified once filled in; a line with blanks is set flush left so the blanks do not stretch."""
    return WD_ALIGN_PARAGRAPH.LEFT if "____" in text else WD_ALIGN_PARAGRAPH.JUSTIFY


def _device(w: _Writer, d: dict, produced_by_party: bool):
    w.para(("I have produced electronic record/output of the digital record taken from the following device/digital record source (tick mark):\u2014"
            if produced_by_party else
            "The produced electronic record/output of the digital record are obtained from the following device/digital record source (tick mark):\u2014"),
           num="1.")
    chosen = set(d.get("sources") or [])
    w.para(_boxes(SOURCES[:4], chosen) + "\n" + _boxes(SOURCES[4:], chosen), left=1.0, align=WD_ALIGN_PARAGRAPH.LEFT)
    w.para(f"Other: {_b(d.get('other_source'), 30)}\n"
           f"Make & Model: {_b(d.get('make_model'))}{GAP}Color: {_b(d.get('color'), 12)}\n"
           f"Serial Number: {_b(d.get('serial'))}\n"
           f"IMEI/UIN/UID/MAC/Cloud ID: {_b(d.get('device_id'))} (as applicable)", left=1.0, align=WD_ALIGN_PARAGRAPH.LEFT)
    info = (d.get("other_info") or "").strip()
    w.para("and any other relevant information, if any, about the device/digital record: "
           + (info if info else "_" * 20 + " (specify)") + ".", left=1.0)


def _hash(w: _Writer, files: list[dict], num: str):
    used = _algos_used(files)
    if len(files) == 1:
        w.para("I state that the HASH value/s of the electronic/digital record/s is as stated below, obtained through the following algorithm:\u2014", num=num)
    else:
        w.para("I state that the HASH value/s of the electronic/digital record/s is as stated against each record in the hash report "
               "enclosed with this certificate, obtained through the following algorithm:\u2014", num=num)
    other = next(((f.get("other_alg") or "").strip() for f in files if (f.get("other_value") or "").strip()), "")
    w.para(GAP.join(_box(k in used, label) for k, label, _ in ALGOS)
           + f"{GAP}{_box('other' in used, 'Other:')} {_b(other, 14)} (Legally acceptable standard)", left=1.0, align=WD_ALIGN_PARAGRAPH.LEFT)
    if len(files) == 1:
        f = files[0]
        lines = [f"Record: {f.get('name') or 'the electronic record'}"] + _hash_lines(f)
        w.para("\n".join(lines), left=1.0, size=8.5, align=WD_ALIGN_PARAGRAPH.LEFT, mono=True)
    w.para("(Hash report enclosed with the certificate)", left=1.0, size=12, align=WD_ALIGN_PARAGRAPH.LEFT)


def _sign(w: _Writer, name: str, label: str, place: str, date: str):
    w.right("\n\n" + (name.strip() + "\n" if name.strip() else "") + label)
    w.para(f"Date (DD/MM/YYYY): {_b(date, 12)}\nTime (IST): ________ hours (In 24 hours format)\nPlace: {_b(place, 16)}",
           align=WD_ALIGN_PARAGRAPH.LEFT)


def _heading(w: _Writer, body: dict, part: str, by: str):
    court, title, no = (body.get(k, "").strip() for k in ("court", "case_title", "case_no"))
    if court:
        w.center(court.upper(), size=14)
    if no:
        w.center(no, size=13, bold=False)
    if title:
        w.center(title, size=13, after=10)
    w.center("CERTIFICATE", size=15, after=2)
    w.center("under section 63(4)(c) of the Bharatiya Sakshya Adhiniyam, 2023\n[See section 63(4)(c) and THE SCHEDULE]", size=12, bold=False, after=10)
    w.center(part, size=14, after=0)
    w.center(by, size=12, bold=False, after=10)


def _fmt_size(n) -> str:
    try:
        n = int(n)
    except (TypeError, ValueError):
        return ""
    for unit, k in (("GB", 1 << 30), ("MB", 1 << 20), ("KB", 1 << 10)):
        if n >= k:
            return f"{n:,} bytes ({n / k:.2f} {unit})"
    return f"{n:,} bytes"


def render(body: dict, *, author: str = "", pdf: bool = False) -> bytes:
    files = body.get("files") or []
    party, expert = body.get("party") or {}, body.get("expert") or {}
    device = body.get("device") or {}
    place, date = body.get("place") or "", body.get("date") or ""
    w = _Writer(pdf, "Certificate under section 63 BSA")

    _heading(w, body, "PART A", "(To be filled by the Party)")
    w.para(_who(party), align=_al(_who(party)))
    _device(w, device, True)
    w.para(PARA_CONTROL, num="2.")
    ctl = set(party.get("control") or [])
    w.para(_boxes(CONTROL, ctl) + "\nby me (select as applicable).", left=1.0, align=WD_ALIGN_PARAGRAPH.LEFT)
    _hash(w, files, "3.")
    _sign(w, party.get("name") or "", "(Name and signature)", place, date)

    if body.get("part_b", True):
        w.page()
        _heading(w, body, "PART B", "(To be filled by the Expert)")
        w.para(_who(expert), align=_al(_who(expert)))
        _device(w, device, False)
        _hash(w, files, "2.")
        nm = (expert.get("name") or "").strip()
        desig = (expert.get("designation") or "").strip()
        _sign(w, nm + (", " + desig if nm and desig else desig), "(Name, designation and signature)", expert.get("place") or place, "")

    w.page()
    w.center("HASH REPORT", size=15, after=2)
    w.center("enclosed with the certificate under section 63(4)(c) of the Bharatiya Sakshya Adhiniyam, 2023", size=12, bold=False, after=4)
    if (body.get("case_no") or body.get("case_title") or "").strip():
        w.center(" \u2014 ".join(x.strip() for x in (body.get("case_title", ""), body.get("case_no", "")) if x.strip()), size=12, bold=False, after=10)
    for i, f in enumerate(files, 1):
        w.para(f.get("name") or "Electronic record", num=f"{i}.", bold=True, after=2)
        lines = []
        if _fmt_size(f.get("size")):
            lines.append(f"Size: {_fmt_size(f.get('size'))}")
        if (f.get("modified") or "").strip():
            lines.append(f"Last modified (as shown by the device): {f['modified'].strip()}")
        lines += _hash_lines(f)
        if f.get("entered"):
            lines.append("(hash value entered by the person producing the record)")
        w.para("\n".join(lines), left=1.0, size=8.5, align=WD_ALIGN_PARAGRAPH.LEFT, after=8, mono=True)
    computed = (body.get("computed_at") or "").strip() or (datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime("%d/%m/%Y %H:%M") + " IST")
    if any(not f.get("entered") for f in files):
        w.para(f"Hash values worked out on {computed} on the producing person's own device; the files were not uploaded anywhere. "
               "The expert should work out the hash values independently before signing Part B.", size=11)
    else:
        w.para("Hash values as stated by the person producing the record. "
               "The expert should work out the hash values independently before signing Part B.", size=11)
    _sign(w, party.get("name") or "", "(Name and signature)", place, date)
    return w.save(author)
