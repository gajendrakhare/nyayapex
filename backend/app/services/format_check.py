"""Registry format checker for PDF pleadings - pure Python, zero tokens.

RULES below reflect common Supreme Court e-filing practice (A4, Times New Roman 14,
1.5 spacing, page numbering, indexed annexures). The Registry issues circulars that
change these from time to time - VERIFY RULES AGAINST THE CURRENT CIRCULAR before pilot.

Only a Supreme Court matter is held to those rules. A High Court (or a State's district courts)
whose own format rule has been read from its official text is held to that rule instead - see
COURT_RULES. For every other court the same points are reported as guidance, and only what every
court needs - legible numbered pages, a prayer - stays strict.
"""

import re
from collections import Counter
from pathlib import Path

import pymupdf as fitz

RULES = {
    "page_size_pt": (595, 842),  # A4
    "page_size_tolerance": 6,
    "body_font_size": 14,
    "body_font_tolerance": 0.6,
    "quote_font_size_min": 12,
    "font_family_hint": ("times", "tnr"),
    "margin_lr_min_pt": 113,  # ~4 cm
    "margin_tb_min_pt": 56,  # ~2 cm
    "required_sections": {
        "index": r"\bINDEX\b",
        "synopsis / list of dates": r"\bSYNOPSIS\b|\bLIST\s+OF\s+DATES\b",
        "prayer": r"\bPRAYER\b",
        "affidavit": r"\bAFFIDAVIT\b",
    },
    "annexure_marker": r"\bANNEXURE\s*[-–]?\s*[PR]\s*[-–]?\s*\d+",
}

SEVERITY_ORDER = {"critical": 3, "major": 2, "minor": 1}

CM, INCH = 28.35, 72.0
A4, LEGAL = (595, 842), (612, 1008)

# Each court's own format rule, copied from the official text named in "source". Add a court only
# after reading that text; news reports are not enough. "hc" is the name used in the case form
# ("High Court of <hc>"), None when the rule binds only district courts; "states" are the eCourts State
# codes whose district courts the same rule binds. "book": margins are inner/outer for printing on both
# sides - "left" is the inner margin of an odd page, and the two swap on even pages.
COURT_RULES = {
    "delhi": {
        "hc": "Delhi", "states": ("DL",), "paper": A4, "paper_name": "A4 (29.7 × 21 cm), not less than 75 GSM",
        "font_size": 14, "fonts": ("times", "tnr"), "font_name": "Times New Roman",
        "margins": {"left": 4 * CM, "right": 4 * CM, "top": 2 * CM, "bottom": 2 * CM},
        "rule": "A4, 75 GSM or more, printed on both sides; Times New Roman 14, 1.5 line spacing (quotations and indents 12, "
                "single spacing); margins 4 cm left and right, 2 cm top and bottom.",
        "source": "High Court of Delhi, Practice Direction No. 90/Rules/DHC dated 10.10.2022 (in force from 01.11.2022; "
                  "binds the High Court and all District Courts of Delhi)",
        "url": "https://cdnbbsr.s3waas.gov.in/s3ec021160453108d3e537255e9f7b931f/documents/circular/practice_direction_no_90_dated_10-10-2022.pdf",
    },
    "punjab_haryana": {
        "hc": "Punjab & Haryana", "states": (), "paper": LEGAL, "paper_name": "legal size (8.5 × 14 in), 80 GSM or more",
        "font_size": 14, "fonts": ("times", "tnr", "thorndale"), "font_name": "Thorndale or Times New Roman",
        "margins": {"left": 1.25 * INCH, "right": 1.25 * INCH, "top": 1.25 * INCH, "bottom": 0.75 * INCH},
        "rule": "Legal size paper of 80 GSM or more, in black ink on both sides; Thorndale or Times New Roman 14, double space; "
                "margins 1.25 in top, 0.75 in bottom, 1.25 in left and right; page number at the top middle of each page.",
        "source": "High Court of Punjab and Haryana, objection check-list for civil cases (repeated in the e-filing note of 27.01.2026)",
        "url": "https://highcourtchd.gov.in/sub_pages/top_menu/case_information/objection_civil.pdf",
    },
    "madras": {
        "hc": "Madras", "states": ("TN", "PY"), "paper": A4, "paper_name": "A4",
        "font_size": 14, "fonts": ("times", "tnr"), "font_name": "Times New Roman (Tamil in Unicode, preferably Marutham)",
        "margins": {"left": 1.75 * INCH, "right": 1.0 * INCH, "top": 1.5 * INCH, "bottom": 1.5 * INCH},
        "rule": "A4; Times New Roman 14, 1.5 line spacing, justified; margins 1.5 in top and bottom, 1.75 in left, 1.0 in right; "
                "Tamil documents in Tamil Unicode (preferably Marutham).",
        "source": "Madras High Court e-Filing Rules, 2020, as set out in the e-filing SOP for advocates for courts in "
                  "Tamil Nadu and Puducherry (applies to e-filed documents)",
        "url": "https://cdnbbsr.s3waas.gov.in/s3ec04e1fc9c082df6cfff8cbcfff2b5a7/uploads/2023/10/2023102742.pdf",
    },
    "calcutta": {
        "hc": "Calcutta", "states": (), "paper": A4, "paper_name": "A4 white executive bond paper",
        "font_size": 12, "font_sizes": (12, 14), "fonts": ("bookman", "courier", "times", "tnr"),
        "font_name": "Bookman Old Style or Courier New 12 (e-filing: also Times New Roman, 12 or 14)",
        # the smaller of the two rules' margins on each side (paper: Appellate Side 3.5 cm left; e-filing 1.75 in)
        "margins": {"left": 3.5 * CM, "right": 2.5 * CM, "top": 3.5 * CM, "bottom": 3 * CM},
        "rule": "Paper filing: A4 white executive bond paper; Bookman Old Style or Courier New 12, 1.5 line spacing; margins "
                "3.5 cm top, 3 cm bottom, 2.5 cm right, and 3.5 cm left on the Appellate Side or 4 cm left on the Original "
                "Side. E-filing: A4; Times New Roman, Bookman Old Style or Courier New, 14 or 12; 1.5 line spacing, justified; "
                "margins 1.5 in top and bottom, 1.75 in left, 1.0 in right; OCR-searchable PDF or PDF/A, bookmarked.",
        "source": "High Court at Calcutta, Appellate Side Notification No. 584-G dated 18.02.2020 (Kolkata Gazette Extraordinary; "
                  "part of the Appellate Side and Original Side Rules); e-Filing Rules, clause 6.1 (Notification No. 3096-G "
                  "dated 16.12.2021)",
        "url": "https://images.assettype.com/barandbench/2020-02/37146ce5-cf4b-497f-869c-7471bfc1e26a/Change_in_pleadings_style__2_.pdf",
    },
}

COURT_RULES.update({
    "bombay": {
        "hc": "Bombay", "states": ("MH",), "paper": A4, "paper_name": "A4, not less than 75 GSM", "book": True,
        "font_size": 14, "fonts": ("times", "tnr", "georgia"), "font_name": "Times New Roman or Georgia",
        "margins": {"left": 5 * CM, "right": 3 * CM, "top": 0, "bottom": 0},
        "rule": "Superior quality A4, 75 GSM or more, printed on both sides; Times New Roman or Georgia 14; inner margin "
                "5 cm and outer margin 3 cm.",
        "source": "High Court of Judicature at Bombay, Circular No. Rule/P.1604/2021 dated 14.07.2021 (High Court, its "
                  "Benches at Nagpur, Aurangabad and Panaji, and all other Courts in Maharashtra; also in the Appellate "
                  "Side Rules, Chapter XVII)",
        "url": "https://bombayhighcourt.gov.in/bhc/libweb/notification/notificbhc/noticebom20210714125354.pdf",
    },
    "gujarat_district": {
        "hc": None, "by": "Gujarat", "states": ("GJ",), "paper": A4, "paper_name": "A4 (29.7 × 21 cm), not less than 75 GSM",
        "font_size": 14, "font_sizes": (14, 13), "fonts": ("times", "tnr", "lohit", "noto"),
        "font_name": "Times New Roman 14 (Gujarati: Lohit Gujarati / Noto Sans Gujarati / Noto Serif Gujarati 13)",
        "margins": {"left": 4 * CM, "right": 4 * CM, "top": 2 * CM, "bottom": 2 * CM},
        "rule": "A4, 75 GSM or more, printed on both sides; English in Times New Roman 14, Gujarati in Lohit Gujarati / Noto "
                "Sans Gujarati / Noto Serif Gujarati 13; 1.5 line spacing (quotations and indents 12, single spacing); "
                "margins 4 cm left and right, 2 cm top and bottom. Not for police papers, charge-sheets, reports, "
                "vakalatnama, original documents, plans and maps.",
        "source": "High Court of Gujarat, Circular No. C.2002/2026 dated 15.04.2026 for the District Judiciary of Gujarat "
                  "(in force from 01.08.2026)",
        "url": "https://cdnbbsr.s3waas.gov.in/s3ec01494ba9ff03bdad881378a6fd4092/uploads/2026/06/2026060132.pdf",
    },
    "orissa": {
        "hc": "Orissa", "states": (), "paper": A4, "paper_name": "A4 (29.7 × 21 cm), not less than 75 GSM",
        "font_size": 14, "fonts": ("times", "tnr"), "font_name": "Times New Roman",
        "margins": {"left": 5 * CM, "right": 5 * CM, "top": 3 * CM, "bottom": 3 * CM},
        "rule": "Physical filing: A4, 75 GSM or more, printed on both sides; Times New Roman 14, 1.5 line spacing (quotations "
                "and indents in single spacing); margins 5 cm left and right, 3 cm top and bottom. E-filing follows the "
                "High Court of Orissa e-filing Rules, 2024.",
        "source": "Rules of the High Court of Orissa, 1948, Part II Chapter VI Rule 4(iii)(a), as substituted by Gazette "
                  "No. 1348 dated 12.07.2024",
        "url": "https://orissahighcourt.nic.in/uploads/high_court_rules/orissa_high_court_rules_1726206734.pdf",
    },
    "telangana": {
        "hc": "Telangana", "states": ("TS",), "paper": A4, "paper_name": "A4",
        "font_size": 14, "fonts": ("times", "tnr"), "font_name": "Times New Roman",
        "margins": {"left": 1.75 * INCH, "right": 1.0 * INCH, "top": 1.5 * INCH, "bottom": 1.5 * INCH},
        "rule": "A4, printed on both sides; Times New Roman 14, line spacing 2, justified; margins 1.5 in top and bottom, "
                "1.75 in left, 1.0 in right; scanned pages at 300 DPI, OCR searchable. (A4 for all filings in the "
                "High Court from 01.12.2021.)",
        "source": "e-Filing Rules of the High Court for the State of Telangana and all the Courts in the District Judiciary "
                  "(Telangana Gazette Extraordinary, 29.10.2020; in force 02.11.2020); High Court circular ROC No. "
                  "1757/SO/2020 dated 18.11.2021",
        "url": "https://tshc.gov.in/documents/2024_07_21T19_10_23_admin_2_2021_12_28_18_10_31.pdf",
    },
    "gauhati": {
        "hc": "Gauhati", "states": ("AS", "NL", "MZ", "AR"), "paper": A4, "paper_name": "A4 (29.7 × 21.7 cm), not less than 75 GSM",
        "font_size": 14, "fonts": ("tahoma",), "font_name": "Tahoma",
        "margins": {"left": 4 * CM, "right": 4 * CM, "top": 2 * CM, "bottom": 2 * CM},
        "rule": "A4, 75 GSM or more, printed on both sides; Tahoma 14, 1.5 line spacing (quotations and indents 12, single "
                "spacing); margins 4 cm left and right, 2 cm top and bottom.",
        "source": "Gauhati High Court, Notification No. 32 dated 26.04.2021 (all Courts under its jurisdiction: Assam, "
                  "Nagaland, Mizoram and Arunachal Pradesh)",
        "url": "https://ghconline.gov.in/General/Notification-26-04-2021.pdf",
    },
})

COURT_RULES.update({
    "patna": {
        "hc": "Patna", "states": (), "paper": A4, "paper_name": "A4 (21.0 × 29.7 cm), not less than 75 GSM",
        "font_size": 14, "fonts": ("times", "tnr"), "font_name": "Times New Roman",
        "margins": {"left": 4 * CM, "right": 4 * CM, "top": 3.5 * CM, "bottom": 2.5 * CM},
        "rule": "A4, 75 GSM or more, typed or printed on both sides; Times New Roman 14, double spacing; margins 4 cm left "
                "and right, 3.5 cm top, 2.5 cm bottom; running page number at the top middle and annexure number at the "
                "top right (P-1 for the petitioner, R-1 / R2-1 for respondents).",
        "source": "Patna High Court Rules, 1916, Chapter IIIA Rule 3(b)-(e), as substituted by C.S. No. 176 (Bihar Gazette "
                  "Extraordinary, 14.07.2023)",
        "url": "https://patnahighcourt.gov.in/getfile/NzQwNA==-wCBMBJeADlE=",
    },
    "uttarakhand": {
        "hc": "Uttarakhand", "states": (), "paper": A4, "paper_name": "A4, 80 GSM white paper",
        "font_size": 15, "fonts": ("times", "tnr"), "font_name": "Times New Roman",
        "margins": {"left": 4 * CM, "right": 2 * CM, "top": 2 * CM, "bottom": 2 * CM},
        "rule": "A4, 80 GSM white paper, typed on one side; Times New Roman 15, 1.5 line spacing (headings 17); margins "
                "2 cm top and bottom, 4 cm left, 2 cm right.",
        "source": "High Court of Uttarakhand Rules, 2020, rules 4-6 (Notification No. 292/UHC/Admin.(A)/2020 dated "
                  "31.12.2020, rules 5-6 as amended on 27.01.2021)",
        "url": "https://cdnbbsr.s3waas.gov.in/s3bc7f621451b4f5df308a8e098112185d/uploads/2025/03/20250307510849560.pdf",
    },
    "tripura": {
        "hc": "Tripura", "states": ("TR",), "paper": A4, "paper_name": "A4 (29.7 × 21 cm), not less than 75 GSM",
        "font_size": 14, "fonts": ("times", "tnr"), "font_name": "Times New Roman",
        "margins": {"left": 4 * CM, "right": 4 * CM, "top": 2 * CM, "bottom": 2 * CM},
        "rule": "A4, 75 GSM or more, printed on one side only; Times New Roman 14, 1.5 line spacing (quotations and indents "
                "12, single spacing); margins 4 cm left and right, 2 cm top and bottom.",
        "source": "High Court of Tripura, Order No. F.44(1)(c)-HC/2024/7507 dated 03.04.2024 (the High Court and all other "
                  "Courts in Tripura)",
        "url": "https://cdnbbsr.s3waas.gov.in/s3ec01c8862fc1a32725712838863fb1a2/uploads/2024/04/2024040492.pdf",
    },
    "madhya_pradesh": {
        "hc": "Madhya Pradesh", "states": (), "paper": A4, "paper_name": "A4 white paper, not less than 75 GSM",
        "font_size": 14, "fonts": ("times", "tnr"), "font_name": "Times New Roman",
        "margins": {"left": 1.75 * INCH, "right": 1.0 * INCH, "top": 1.5 * INCH, "bottom": 1.5 * INCH},
        "rule": "In English or Hindi (preferably English); typed or printed on both sides of A4 white paper of 75 GSM or more; "
                "margins at least 1.5 in top and bottom, 1.75 in left and 1.0 in right; 1.5 line spacing, Times New Roman 14 "
                "(quotations and indents 12, single spacing). A High Court circular of 31.07.2026 is reported to set 4 cm / "
                "2 cm margins; its text could not be read, so check it too.",
        "source": "High Court of Madhya Pradesh Rules, 2008, Chapter 10 Rule 3(b)-(c) (as amended up to 26.07.2024)",
        "url": "https://mphc.gov.in/PDF/web_pdf/RR/MP%20HIGH%20COURT%20RULES%20AMENDED%2014.03.2025_.pdf",
    },
    "himachal_district": {
        "hc": None, "by": "Himachal Pradesh", "states": ("HP",), "paper": A4, "paper_name": "A4, 80 GSM",
        "font_size": 16, "fonts": ("times", "tnr"), "font_name": "Times New Roman",
        "margins": {"left": 4 * CM, "right": 4 * CM, "top": 2 * CM, "bottom": 2 * CM},
        "rule": "All pleadings, applications and petitions before the civil and criminal courts: A4, 80 GSM; margins 2 cm top "
                "and bottom, 4 cm left and right; Times New Roman 16 (headings 18); 1.5 line spacing; printed on both sides.",
        "source": "High Court of Himachal Pradesh Notification No. HHC/Rules/Vol.V./97-I-16227-41 dated 03.08.2021, "
                  "substituting clause I of para 1, Chapter 16, Part A, Vol. IV of the Punjab and Haryana High Court Rules and "
                  "Orders as applicable to Himachal Pradesh",
        "url": "https://highcourt.hp.gov.in/pdf/NotificationAmendmentRule04082021.pdf",
    },
    # paper size only: font and margins are not in the rule, so they stay guidance ("checks")
    "karnataka_district": {
        "hc": None, "by": "Karnataka", "states": ("KA",), "paper": A4, "paper_name": "metric A-4 size (durable white or azure laid paper)",
        "checks": {"PAGE_SIZE"},
        "rule": "Pleadings, affidavits, memoranda, lists of documents and copies on durable white or azure laid paper of "
                "metric A-4 size; legal size paper is not to be used. The rule fixes no font or margins.",
        "source": "Karnataka Civil Rules of Practice, 1967, Chapter II Rule 7(1); High Court of Karnataka Circular RJ No. "
                  "87/2026 dated 08.10.2026 to all courts in the District Judiciary",
        "url": "https://cdnbbsr.s3waas.gov.in/s3ec01366f0bc7bd1d4bf414073cabbadf/uploads/2026/10/2026101256.pdf",
    },
})

# Tribunals: "tribunal" names the forum as the case form does, "match" finds it in a matter's court name.
COURT_RULES.update({
    "nclt": {
        "hc": None, "by": None, "states": (), "tribunal": "NCLT",
        "match": r"\bnclt\b|national company law tribunal", "unless": r"\bnclat\b|appellate", "checks": {"MARGINS"},
        "margins": {"left": 5 * CM, "right": 2.5 * CM, "top": 4 * CM, "bottom": 0},
        "rule": "In English (or with an English translation); typed or printed in double spacing on one side of standard "
                "petition paper; margins about 4 cm at the top, 5 cm left and 2.5 cm right; paginated, indexed and "
                "stitched in paper-book form. Paper size and font are not fixed by the rule.",
        "source": "National Company Law Tribunal Rules, 2016, rule 20(1) (G.S.R. 716(E), 21.07.2016)",
        "url": "https://nclt.gov.in/sites/default/files/basicpage/Rules_NCLT_latest.pdf",
    },
    "nclat": {
        "hc": None, "by": None, "states": (), "tribunal": "NCLAT",
        "match": r"\bnclat\b|company law appellate", "checks": {"MARGINS"},
        "margins": {"left": 5 * CM, "right": 2.5 * CM, "top": 4 * CM, "bottom": 0},
        "rule": "In English (or with an English translation); typed or printed in double spacing on one side of standard "
                "paper; margins about 4 cm at the top, 5 cm left and 2.5 cm right; paginated, indexed and stitched in "
                "paper-book form. Paper size and font are not fixed by the rule.",
        "source": "National Company Law Appellate Tribunal Rules, 2016, rule 19(1) (G.S.R. 717(E), 21.07.2016)",
        "url": "https://nclat.nic.in/sites/default/files/2023-06/NCLAT_Rules.pdf",
    },
})

_DRT_SOP = ("Department of Financial Services, e-SewaKendra Standard Operating Procedure (Service for Litigants/Advocates) "
            "2023 for Debts Recovery Tribunals and Appellate Tribunals, para 2.4.2(1)(a)")
_DRT_RULE = ("Typed or printed in English in Times New Roman 13 (or in Hindi), double spacing, on A4; left margin 5 cm and "
             "right margin 2.5 cm; paginated, indexed and stitched as a paper book (OA in Part I memo of parties, dates, "
             "application and affidavits; Part II vakalatnama; Part III documents).")
COURT_RULES.update({
    "drt": {
        "hc": None, "by": None, "states": (), "tribunal": "DRT",
        "match": r"\bdrt\b|debts? recovery tribunal", "unless": r"\bdrat\b|appellate",
        "paper": A4, "paper_name": "A4", "font_size": 13, "fonts": ("times", "tnr"), "font_name": "Times New Roman (or Hindi)",
        "margins": {"left": 5 * CM, "right": 2.5 * CM, "top": 0, "bottom": 0},
        "rule": _DRT_RULE, "source": _DRT_SOP, "url": "https://drt.gov.in/images/efiling_notice.pdf",
    },
    "drat": {
        "hc": None, "by": None, "states": (), "tribunal": "DRAT",
        "match": r"\bdrat\b|debts? recovery appellate",
        "paper": A4, "paper_name": "A4", "font_size": 13, "fonts": ("times", "tnr"), "font_name": "Times New Roman (or Hindi)",
        "margins": {"left": 5 * CM, "right": 2.5 * CM, "top": 0, "bottom": 0},
        "rule": _DRT_RULE, "source": _DRT_SOP, "url": "https://drt.gov.in/images/efiling_notice.pdf",
    },
})

SC_RULE = {
    "paper": A4, "paper_name": "A4 (210 × 297 mm)", "font_size": RULES["body_font_size"], "fonts": RULES["font_family_hint"],
    "font_name": "Times New Roman",
    "margins": {"left": RULES["margin_lr_min_pt"], "right": RULES["margin_lr_min_pt"],
                "top": RULES["margin_tb_min_pt"], "bottom": RULES["margin_tb_min_pt"]},
}


def _state_of(cnr: str | None, place: str | None, state: str | None = None) -> str | None:
    """eCourts State code of a district court matter: the State given (code or name), else the CNR's first
    two letters, else its district."""
    from .state_practice import STATES
    if state:
        s = state.strip()
        if s.upper() in STATES:
            return s.upper()
        for code, row in STATES.items():
            if row["name"].lower() == s.lower():
                return code
    code = re.sub(r"\s", "", cnr or "").upper()[:2]
    if re.fullmatch(r"[A-Z]{2}", code):
        return code
    if not place:
        return None
    from .state_practice import DISTRICTS
    name = re.sub(r"\s+", " ", place).strip().lower()
    hits = set()
    for st, rows in DISTRICTS.items():
        for r in rows:
            d = r["name"].lower()
            short = re.sub(r"\s*\(.*\)", "", d)  # "Chennai (City Civil Court)" -> "chennai"
            if name in (d, short, f"{short} delhi", f"{short} district"):
                hits.add(st)
    return hits.pop() if len(hits) == 1 else None


def court_rule(level: str, court_name: str | None, cnr: str | None = None, place: str | None = None,
               state: str | None = None) -> dict | None:
    """The verified rule for this court, or None."""
    if level == "HC" and court_name:
        name = court_name.lower().replace("and", "&")
        for key, r in COURT_RULES.items():
            if r["hc"] and r["hc"].lower().replace("and", "&") in name:
                return {"key": key, **r}
    if level == "TRIBUNAL" and court_name:
        for key, r in COURT_RULES.items():
            if r.get("match") and re.search(r["match"], court_name, re.I) and not (
                    r.get("unless") and re.search(r["unless"], court_name, re.I)):
                return {"key": key, **r}
    if level == "DISTRICT":
        st = _state_of(cnr, place, state)
        for key, r in COURT_RULES.items():
            if st and st in r["states"]:
                return {"key": key, **r}
    return None


def _defect(code: str, severity: str, issue: str, fix: str, pages: list[int] | None = None) -> dict:
    return {"code": code, "severity": severity, "issue": issue, "fix": fix, "pages": (pages or [])[:20]}


COURT_LABEL = {"SC": "Supreme Court", "HC": "High Court", "DISTRICT": "District Court", "TRIBUNAL": "Tribunal", "OTHER": "Other forum"}

# Supreme Court practices that other courts may not follow: guidance only outside the Supreme Court.
_SC_ONLY = {"FONT_SIZE", "FONT_FAMILY", "MARGINS", "MISSING_SYNOPSIS", "ANNEXURE_MARKING"}
_SOFTER = {"critical": "major", "major": "minor", "minor": "minor"}


# what a verified court rule settles; the rest of _SC_ONLY stays Supreme Court practice
_RULED = {"FONT_SIZE", "FONT_FAMILY", "MARGINS", "PAGE_SIZE"}


def _for_court(d: dict, level: str, ruled: set | frozenset = frozenset()) -> dict:
    """Severity of one defect for the matter's court; `ruled` are the codes the court's own rule settles."""
    if level == "SC" or d["code"] in ruled:
        return d
    if d["code"] in _SC_ONLY:
        return {**d, "severity": "minor", "issue": d["issue"] + " (Supreme Court practice - check your court's own rules)"}
    if d["code"] in ("MISSING_INDEX", "MISSING_AFFIDAVIT"):
        # usual in a High Court; in a district court or tribunal it depends on what is being filed
        return {**d, "severity": "major" if level == "HC" else "minor"}
    if d["code"] == "PAGE_SIZE":
        return {**d, "severity": _SOFTER[d["severity"]]}
    return d


def check_pdf(path: Path, court_level: str | None = "SC", court_name: str | None = None,
              cnr: str | None = None, place: str | None = None, state: str | None = None) -> dict:
    level = court_level if court_level in COURT_LABEL else "SC"
    rule = court_rule(level, court_name, cnr, place, state)
    R = {**SC_RULE, **rule} if rule else SC_RULE
    m = R["margins"]
    defects: list[dict] = []
    sizes: Counter[float] = Counter()
    fonts: Counter[str] = Counter()
    bad_size_pages, margin_pages, no_number_pages, blank_pages = [], [], [], []
    full_text = []

    with fitz.open(path) as doc:
        total = doc.page_count
        for i, page in enumerate(doc, start=1):
            w, h = page.rect.width, page.rect.height
            tol = RULES["page_size_tolerance"]
            if abs(w - R["paper"][0]) > tol or abs(h - R["paper"][1]) > tol:
                bad_size_pages.append(i)

            text = page.get_text("text")
            full_text.append(text)
            if not text.strip():
                blank_pages.append(i)
                continue

            data = page.get_text("dict")
            x0s, x1s, y0s, y1s = [], [], [], []
            for block in data["blocks"]:
                for line in block.get("lines", []):
                    for span in line["spans"]:
                        if not span["text"].strip():
                            continue
                        n = len(span["text"])
                        sizes[round(span["size"] * 2) / 2] += n
                        fonts[span["font"].lower()] += n
                        if re.fullmatch(r"\W*\d{1,4}\W*", span["text"].strip()):
                            continue  # a page number may sit inside the margin
                        x0, y0, x1, y1 = span["bbox"]
                        x0s.append(x0), x1s.append(x1), y0s.append(y0), y1s.append(y1)
            if x0s:
                left, right = min(x0s), w - max(x1s)
                top, bottom = min(y0s), h - max(y1s)
                # lenient: short lines leave the right side open and page numbers sit in the top/bottom margin
                ml, mr = (m["right"], m["left"]) if R.get("book") and i % 2 == 0 else (m["left"], m["right"])
                if left < ml * 0.8 or right < mr * 0.5 or top < m["top"] * 0.5 or bottom < m["bottom"] * 0.3:
                    margin_pages.append(i)

            lines = [l.strip() for l in text.splitlines() if l.strip()]
            edge = lines[:2] + lines[-2:]
            if not any(re.fullmatch(r"[-–]?\s*\d{1,4}\s*[-–]?", l) for l in edge):
                no_number_pages.append(i)

    body_size = sizes.most_common(1)[0][0] if sizes else 0
    body_font = fonts.most_common(1)[0][0] if fonts else ""
    joined = "\n".join(full_text)

    paper = "legal size" if R["paper"] == LEGAL else "A4"
    if bad_size_pages:
        defects.append(_defect("PAGE_SIZE", "critical", f"{len(bad_size_pages)} page(s) are not {paper}.",
                               f"Re-export these pages on {R['paper_name']}.", bad_size_pages))
    if body_size and all(abs(body_size - f) > RULES["body_font_tolerance"] for f in R.get("font_sizes", (R["font_size"],))):
        quote = f" (quotations/footnotes may be {RULES['quote_font_size_min']} pt)" if R["font_size"] == 14 else ""
        defects.append(_defect("FONT_SIZE", "major", f"Body text is {body_size} pt; expected {R['font_size']} pt.",
                               f"Set body text to {R['font_size']} pt{quote}."))
    if body_font and not any(h in body_font for h in R["fonts"]):
        defects.append(_defect("FONT_FAMILY", "minor", f"Dominant font is '{body_font}'.",
                               f"Use {R['font_name']} for the body of the pleading."))
    if margin_pages:
        cm = lambda v: f"{v / CM:.1f}".rstrip("0").rstrip(".") + " cm"
        want = (f"{cm(m['left'])} inner and {cm(m['right'])} outer (book-wise, both sides)" if R.get("book") else
                f"{cm(m['left'])} left, {cm(m['right'])} right, {cm(m['top'])} top and {cm(m['bottom'])} bottom")
        defects.append(_defect("MARGINS", "major", f"Text runs into the margin on {len(margin_pages)} page(s).",
                               f"Keep margins of about {want}; re-flow the affected pages.", margin_pages))
    if total and len(no_number_pages) > total * 0.2:
        defects.append(_defect("PAGINATION", "major", f"{len(no_number_pages)} page(s) have no visible page number.",
                               "Paginate the complete paper-book continuously, including annexures.", no_number_pages))
    if blank_pages:
        defects.append(_defect("BLANK_PAGES", "minor", f"{len(blank_pages)} blank or image-only page(s).",
                               "Remove blank pages, or OCR scanned pages so text is searchable.", blank_pages))
    for name, pattern in RULES["required_sections"].items():
        if not re.search(pattern, joined, re.I):
            defects.append(_defect(f"MISSING_{name.split()[0].upper()}", "critical", f"No '{name}' section found.",
                                   f"Add the {name} in the prescribed place in the paper-book."))
    annexures = sorted(
        {f"{m.group(1).upper()}-{m.group(2)}" for m in re.finditer(r"\bANNEXURE\s*[-–]?\s*([PR])\s*[-–]?\s*(\d+)", joined, re.I)},
        key=lambda a: (a[0], int(a[2:])),
    )
    other_marks = re.search(r"\bANNEXURE\s*[-–]?\s*[A-Z]?\s*[-–]?\s*\d+|\bDOCUMENT\s+NO\.?\s*\d+", joined, re.I)
    if not annexures and not (level != "SC" and other_marks):
        defects.append(_defect("ANNEXURE_MARKING", "major", "No annexures marked as ANNEXURE P-1, P-2 …",
                               "Mark each annexure (P-1, P-2 … for petitioner) and list it in the index with page numbers."))

    ruled = set(rule.get("checks", _RULED)) if rule else set()
    defects = [_for_court(d, level, ruled) for d in defects]
    worst = max((SEVERITY_ORDER[d["severity"]] for d in defects), default=0)
    status = "NOT READY" if worst == 3 else "AT RISK" if worst == 2 else "READY"
    if rule:
        what = "Paper, font and margins" if ruled >= _RULED else " and ".join(
            {"PAGE_SIZE": "Paper size", "MARGINS": "Margins", "FONT_SIZE": "Font size", "FONT_FAMILY": "Font"}[c] for c in sorted(ruled))
        note = (f"{what} checked against the court's own rule: {rule['source']}. Line spacing and "
                "paper weight cannot be read from a PDF - check them yourself. Points marked 'Supreme Court practice' "
                "are guidance. This is not a substitute for scrutiny.")
    elif level == "SC":
        note = ("Rule-based check against Supreme Court e-filing practice. Verify against the current SC Registry circular; "
                "this is not a substitute for scrutiny.")
    else:
        note = ("General checks only. Nyay Apex does not yet hold this court's own filing rules, so points marked "
                "'Supreme Court practice' are guidance, not defects. Check the court's rules and practice directions; "
                "this is not a substitute for scrutiny.")
    return {
        "status": status,
        "pages": total,
        "body_font_size": body_size,
        "body_font": body_font,
        "annexures_found": annexures,
        "defects": sorted(defects, key=lambda d: -SEVERITY_ORDER[d["severity"]]),
        "court_level": level,
        "checked_as": COURT_LABEL[level] + (f" - {court_name}" if court_name and level != "SC" else ""),
        "note": note,
        "court_rule": {k: rule[k] for k in ("key", "rule", "source", "url")} if rule else None,
    }


def rules_list() -> list[dict]:
    """The courts whose own format rule is held, for the screen."""
    from .state_practice import STATES
    return [{"key": k, "high_court": f"High Court of {r['hc']}" if r["hc"] else None,
             "issuer": r["tribunal"] if r.get("tribunal") else f"High Court of {r['hc'] or r['by']}",
             "tribunal": r.get("tribunal"), "match": r.get("match"), "unless": r.get("unless"), "states": [STATES[c]["name"] for c in r["states"] if c in STATES],
             "rule": r["rule"], "source": r["source"], "url": r["url"]} for k, r in COURT_RULES.items()]
