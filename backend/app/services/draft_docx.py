"""Word file of a draft, laid out the way an Indian law office types it.

The draft is plain text. Each line is read for what it is: the title, a heading in capitals, a numbered clause heading
("4. Payment"), a sub-clause ("4.2 ..."), an item ("(a) ..."), a recital, the execution block, or ordinary text.
Agreements are set in Times New Roman 12 on A4 with 2.5 cm margins, with "Page X of Y" and a line for the parties'
initials on every page. Court documents keep the court layout: Times New Roman 14, 1.5 line spacing, 4 cm side margins.
Blanks left to fill ([TO BE FILLED ...], [VERIFY ...]) are highlighted so none is missed. The file carries the author's
name, not a software name.
"""

import io
import re
from datetime import datetime, timezone

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Mm, Pt, RGBColor

FONT, INDIC_FONT = "Times New Roman", "Mangal"
BLANK = re.compile(r"(\[(?:TO BE FILLED|VERIFY|DATE|NAME|भरें|जाँचें)[^\]]*\])", re.I)
_BOLD = re.compile(r"\*\*(.+?)\*\*|__(.+?)__")
_ROLE = re.compile(r"(\.{2,}|…)\s*(?:(?:petitioner|respondent|plaintiff|defendant|appellant|applicant|complainant|accused|"
                   r"opposite part(?:y|ies)|non-applicant|claimant|deponent|याची|वादी|प्रार्थी|प्रत्यर्थी|प्रतिवादी|विपक्षी|"
                   r"अपीलार्थी|परिवादी|अभियुक्त|आवेदक|अनावेदक)s?(?:\s*no\.?\s*\d+)?\s*/?\s*)+$", re.I)
HINDI = re.compile(r"[\u0900-\u097F]")
_CENTRE_HEADS = re.compile(r"^(recitals|schedule|annexure|prayer|verification|affidavit|index|synopsis|list of dates|"
                           r"versus|vs\.?|between|and|witnesses|in witness whereof)\b", re.I)
_SIGN = re.compile(r"_{4,}|^(signature|signed|accepted|name( and address)?|designation|place|date|witness(es)?|for and on "
                   r"behalf|through|deponent|advocate|counsel|authorised signatory)\b", re.I)


def clean(text: str) -> str:
    """Markdown and chat left in an AI answer has no place in a document."""
    t = (text or "").replace("\r", "")
    t = re.sub(r"^```[a-z]*\s*$", "", t, flags=re.M)
    t = re.sub(r"^\s{0,3}#{1,6}\s+", "", t, flags=re.M)
    t = re.sub(r"^\s*([-*_])\1{2,}\s*$", "", t, flags=re.M)
    t = re.sub(r"^\s*[*•]\s+", "- ", t, flags=re.M)
    t = _BOLD.sub(lambda m: m.group(1) or m.group(2), t)
    lines = t.split("\n")
    while lines and re.match(r"\s*(sure|certainly|here is|here's|below is|of course)\b", lines[0], re.I):
        lines.pop(0)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def _caps(s: str) -> bool:
    letters = [c for c in BLANK.sub("", s) if c.isalpha() and c.isascii()]
    return len(letters) >= 3 and sum(c.isupper() for c in letters) / len(letters) > 0.9


def _field(run_parent, instr: str) -> None:
    for kind, val in (("begin", None), ("instr", instr), ("separate", None), ("text", "1"), ("end", None)):
        r = run_parent.add_run()
        if kind == "instr":
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = f" {val} "
        elif kind == "text":
            el = OxmlElement("w:t")
            el.text = val
        else:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), kind)
        r._r.append(el)
        r.font.size = Pt(9)


def _runs(p, text: str, bold: bool = False, size: float | None = None) -> None:
    """Text into runs, with blanks to fill highlighted."""
    for part in BLANK.split(text):
        if not part:
            continue
        r = p.add_run(part)
        r.bold = bold
        if size:
            r.font.size = Pt(size)
        if BLANK.fullmatch(part):
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW


class _Doc:
    def __init__(self, agreement: bool, title: str, author: str, mark: str):
        self.agreement = agreement
        self.d = docx.Document()
        sec = self.d.sections[0]
        sec.page_width, sec.page_height = Mm(210), Mm(297)
        if agreement:
            sec.left_margin = sec.right_margin = Cm(2.5)
            sec.top_margin, sec.bottom_margin = Cm(2.5), Cm(2.2)
        else:
            sec.left_margin = sec.right_margin = Cm(4)
            sec.top_margin = sec.bottom_margin = Cm(2)
        st = self.d.styles["Normal"]
        st.font.name, st.font.size = FONT, Pt(12 if agreement else 14)
        rpr = st.element.get_or_add_rPr()
        rf = rpr.get_or_add_rFonts()
        for k in ("w:ascii", "w:hAnsi", "w:eastAsia"):
            rf.set(qn(k), FONT)
        rf.set(qn("w:cs"), INDIC_FONT)
        szcs = rpr.find(qn("w:szCs"))
        if szcs is None:
            szcs = OxmlElement("w:szCs")
            rpr.append(szcs)
        szcs.set(qn("w:val"), "24" if agreement else "28")
        pf = st.paragraph_format
        pf.line_spacing = 1.15 if agreement else 1.5
        pf.space_before, pf.space_after = Pt(0), Pt(6)
        pf.widow_control = True
        width = sec.page_width - sec.left_margin - sec.right_margin
        foot = sec.footer.paragraphs[0]
        if agreement:  # the parties initial every page
            tabs = foot.paragraph_format.tab_stops
            for pos in (Inches(3.25), Inches(6.5)):  # the Footer style's own centre and right tabs
                tabs.add_tab_stop(pos, WD_TAB_ALIGNMENT.CLEAR)
            tabs.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT)
            r = foot.add_run("Initials: ____________    ____________\tPage ")
            r.font.size = Pt(9)
            _field(foot, "PAGE")
            r = foot.add_run(" of ")
            r.font.size = Pt(9)
            _field(foot, "NUMPAGES")
        else:
            foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _field(foot, "PAGE")
        if mark:
            h = sec.header.paragraphs[0]
            h.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            r = h.add_run(mark)
            r.italic, r.font.size, r.font.color.rgb = True, Pt(8), RGBColor(0x80, 0x80, 0x80)
        cp = self.d.core_properties
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        cp.title, cp.author, cp.last_modified_by = title[:200], author[:100], author[:100]
        cp.comments = cp.keywords = cp.subject = cp.category = ""
        cp.created = cp.modified = now
        cp.revision = 1
        upd = OxmlElement("w:updateFields")  # Word fills in the page numbers on open
        upd.set(qn("w:val"), "true")
        self.d.settings.element.append(upd)

    def p(self, text: str, *, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, left=0.0, hang=0.0, size=None,
          before=0, after=6, keep=False, num: str | None = None):
        p = self.d.add_paragraph()
        p.alignment = align
        f = p.paragraph_format
        f.space_before, f.space_after = Pt(before), Pt(after)
        if left or hang:
            f.left_indent, f.first_line_indent = Cm(left + hang), Cm(-hang)
            f.tab_stops.add_tab_stop(Cm(left + hang))
        if keep:
            f.keep_with_next = True
        if num:
            _runs(p, num + "\t", bold=bold, size=size)
        _runs(p, text, bold=bold, size=size)
        return p

    def save(self) -> bytes:
        buf = io.BytesIO()
        self.d.save(buf)
        return buf.getvalue()


class _Pdf:
    """The same layout as the Word file, written as a PDF. Each paragraph is placed on the page at its own position: the
    number in its column and the text beside it, so numbers line up as in Word. A paragraph that does not fit goes to
    the next page whole (a longer one runs on), and a heading is never left alone at the foot of a page."""
    ALIGN = {WD_ALIGN_PARAGRAPH.LEFT: "left", WD_ALIGN_PARAGRAPH.CENTER: "center", WD_ALIGN_PARAGRAPH.RIGHT: "right",
             WD_ALIGN_PARAGRAPH.JUSTIFY: "justify"}

    def __init__(self, agreement: bool, title: str, author: str, mark: str):
        self.agreement, self.title, self.author, self.mark = agreement, title, author, mark
        self.size, self.lh = (12, 1.15) if agreement else (14, 1.5)
        self.blocks: list[dict] = []

    def p(self, text: str, *, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, left=0.0, hang=0.0, size=None,
          before=0, after=6, keep=False, num: str | None = None, mono=False):
        self.blocks.append(dict(text=text, bold=bold, align=self.ALIGN.get(align, "justify"), left=left, hang=hang,
                                size=size, before=before, after=after, keep=keep, num=num, mono=mono))

    def page_break(self):
        self.blocks.append(dict(text="", brk=True, bold=False, align="left", left=0.0, hang=0.0, size=None,
                                before=0, after=0, keep=False, num=None))

    def _html(self, text: str, b: dict) -> str:
        import html as H
        inner = "".join(f'<span style="background-color:#ffff00">{H.escape(x)}</span>' if BLANK.fullmatch(x) else H.escape(x)
                        for x in BLANK.split(text) if x).replace("\n", "<br/>")
        style = f"text-align:{b['align']};" + ("font-weight:bold;" if b["bold"] else "") + (f"font-size:{b['size']}pt;" if b["size"] else "")
        if b.get("mono"):  # hash values and the like: no ligatures, every character as typed
            style += "font-family:monospace;"
        return f'<p style="{style}">{inner}</p>'

    def save(self) -> bytes:
        import pymupdf

        a4 = pymupdf.paper_rect("a4")
        cm = 72 / 2.54
        lr, top, bottom = (2.5 * cm, 2.5 * cm, 2.2 * cm) if self.agreement else (4 * cm, 2 * cm, 2 * cm)
        x0, x1, y_end = lr, a4.width - lr, a4.height - bottom
        css = (f"html, body {{margin: 0; padding: 0;}} body {{font-family: serif; font-size: {self.size}pt; line-height: {self.lh};}} "
               "p {margin: 0; padding: 0;}")
        line = self.size * self.lh

        def story(b, text):
            return pymupdf.Story(self._html(text, b), user_css=css)

        def text_rect(b, y, y1):
            return pymupdf.Rect(x0 + (b["left"] + b["hang"]) * cm, y, x1, y1)

        def height(b) -> float:  # height of the paragraph when it has the page to itself
            _, filled = story(b, b["text"]).place(text_rect(b, 0, 10000))
            return pymupdf.Rect(filled).height

        heights = [0 if b.get("brk") else height(b) for b in self.blocks]
        buf = io.BytesIO()
        writer = pymupdf.DocumentWriter(buf)
        dev, y = writer.begin_page(a4), top
        for i, b in enumerate(self.blocks):
            if b.get("brk"):  # a new page (nothing to do when the page is still empty)
                if y > top:
                    writer.end_page()
                    dev, y = writer.begin_page(a4), top
                continue
            need = heights[i] + b["before"]
            if b["keep"] and i + 1 < len(self.blocks):  # a heading goes with what follows (moved whole unless very long)
                nh = heights[i + 1]
                need += self.blocks[i + 1]["before"] + (nh if nh < (y_end - top) / 2 else 2 * line)
            if y > top and y + need > y_end:
                writer.end_page()
                dev, y = writer.begin_page(a4), top
            y += b["before"] if y > top else 0
            if b["num"]:
                ns = story(dict(b, align="left"), b["num"])
                ns.place(pymupdf.Rect(x0 + b["left"] * cm, y, x0 + (b["left"] + b["hang"]) * cm + 20, y + line * 2))
                ns.draw(dev)
            st, more = story(b, b["text"]), True
            while more:  # a paragraph longer than the room left runs on to the next page
                more, filled = st.place(text_rect(b, y, y_end))
                st.draw(dev)
                y = pymupdf.Rect(filled).y1
                if more:
                    writer.end_page()
                    dev, y = writer.begin_page(a4), top
            y += b["after"]
        writer.end_page()
        writer.close()
        doc = pymupdf.open(stream=buf.getvalue(), filetype="pdf")
        n = doc.page_count
        for i, page in enumerate(doc):
            yf = a4.height - bottom + 20
            if self.agreement:
                page.insert_text((x0, yf), "Initials: ____________    ____________", fontname="tiro", fontsize=9)
                label = f"Page {i + 1} of {n}"
                page.insert_text((x1 - pymupdf.get_text_length(label, "tiro", 9), yf), label, fontname="tiro", fontsize=9)
            else:
                label = str(i + 1)
                page.insert_text(((a4.width - pymupdf.get_text_length(label, "tiro", 9)) / 2, yf), label, fontname="tiro", fontsize=9)
            if self.mark:
                page.insert_text((x1 - pymupdf.get_text_length(self.mark, "tiit", 8), top - 18), self.mark,
                                 fontname="tiit", fontsize=8, color=(0.5, 0.5, 0.5))
        doc.set_metadata({"title": self.title[:200], "author": self.author[:100], "creator": self.author[:100],
                          "producer": "", "subject": "", "keywords": ""})
        return doc.tobytes(garbage=3, deflate=True)


def render(text: str, *, title: str = "Draft", agreement: bool = False, author: str = "", mark: str = "",
           pdf: bool = False) -> bytes:
    """The Word file (or, with pdf=True, the PDF) of a draft. `mark` is a small header note (e.g. still a draft)."""
    t = clean(text)
    doc = (_Pdf if pdf else _Doc)(agreement, title, author, mark)
    lines = t.split("\n")
    first = next((i for i, l in enumerate(lines) if l.strip()), None)
    executing = False
    big = 12 if agreement else 14
    body = next((i for i, l in enumerate(lines) if re.match(r"\s*(\d{1,2}\.|I,|WHEREAS|RECITALS|MOST RESPECTFULLY|मैं)", l)), len(lines))
    for i, raw in enumerate(lines):
        s = raw.strip()
        if not s:
            continue
        if re.match(r"(?i)^in witness whereof|^signed (and delivered )?by|^executed", s):
            executing = True  # from here on: the execution block, set flush left and kept together
        nxt = next((l.strip() for l in lines[i + 1:] if l.strip()), "")
        if i == first and (_caps(s) or agreement or HINDI.search(s)) and len(s) < 120:
            doc.p(s.upper() if agreement else s, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=big + 3, after=14, keep=True)
            continue
        if executing:  # room to sign, and each signatory's block set apart
            s = re.sub(r"_{3,}", "_" * (32 if len(re.findall(r"_{3,}", s)) < 2 else 20), s)
            starts = re.match(r"(?i)^(for and on behalf|signed|accepted|witnesses|deponent|identified by)", s)
            gap = 18 if re.match(r"(?i)^in witness whereof", s) else 16 if starts else 14 if re.match(r"(?i)^(\d\.\s*)?signature", s) else 0
            doc.p(s, align=WD_ALIGN_PARAGRAPH.LEFT, keep=bool(nxt), before=gap,
                  after=4, bold=bool(re.match(r"(?i)^witnesses", s)))
            continue
        hindi_head = bool(HINDI.search(s)) and len(s) < 70 and not re.search(r"[।.;,:]$", s)  # Hindi has no capitals
        if not agreement and i < body and len(s) < 110 and (_caps(s) or hindi_head or re.search(r"(?i)\bno\.?\s*[_\d\[]|संख्या", s)) \
                and not _ROLE.search(s):  # the cause title of a court document
            doc.p(s, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=4, keep=True)
            continue
        if _ROLE.search(s):  # "... Petitioner" in a cause title
            doc.p(s, align=WD_ALIGN_PARAGRAPH.RIGHT, bold=False, after=6)
            continue
        if not agreement and re.fullmatch(r"(?i)deponent|advocate|counsel for the \w+", s):  # signs on the right
            doc.p(s, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT, before=24, after=6)
            continue
        if _caps(s) and len(s) <= 100 and not s.endswith((".", ";", ",")):
            centre = bool(_CENTRE_HEADS.match(s)) or not agreement
            doc.p(s, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER if centre else WD_ALIGN_PARAGRAPH.LEFT,
                  before=10 if agreement else 6, after=6, keep=True)
            continue
        if m := re.match(r"^(\d{1,2})\.\s+(.{1,90})$", s):
            head = m.group(2)
            if not re.search(r"[.;:,]$", head) and len(head.split()) <= 10:  # "4. Payment": a clause heading
                doc.p(head, num=m.group(1) + ".", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, hang=1.0, before=8, keep=True)
                continue
        if m := re.match(r"^(\d{1,2}(?:\.\d{1,2}){1,2})\.?\s+(.*)$", s):  # 4.2 / 4.2.1
            depth = m.group(1).count(".")
            doc.p(m.group(2), num=m.group(1), left=1.0 * (depth - 1), hang=1.25)
            continue
        if m := re.match(r"^(\d{1,3})\.\s+(.*)$", s):  # a numbered paragraph of a pleading
            doc.p(m.group(2), num=m.group(1) + ".", hang=1.0)
            continue
        if m := re.match(r"^(\((?:[a-z]{1,3}|[A-Z]|[ivxlc]+|\d{1,2})\))\s+(.*)$", s):
            doc.p(m.group(2), num=m.group(1), left=1.25, hang=0.9)
            continue
        if m := re.match(r"^-\s+(.*)$", s):
            doc.p(m.group(1), num="\u2013", left=1.25, hang=0.6)
            continue
        if re.match(r"(?i)^(between|and|versus|vs\.?)$", s):
            doc.p(s.upper(), bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=4, after=4, keep=True)
            continue
        if s.endswith(":") and len(s) < 70:
            doc.p(s, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, keep=True)
            continue
        doc.p(s)
    return doc.save()
