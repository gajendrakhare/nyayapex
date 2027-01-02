"""Courts and tribunals in the shared judgment library besides the Supreme Court.

Library judgments carry meta["forum"]: "SC" (default when missing), "NCLAT", "NCLT" or a High Court ("DHC", "AHC", "PHHC",
"MPHC", "BHC", "RHC", "GHC", "UKHC" and the 17 others in FORUMS), plus
meta["bench"] and meta["case_no"].
Tribunal orders are added by a platform admin as PDFs (NCLT's own order search is behind a CAPTCHA and is not automated)
or by app.import_nclat. Both tribunals allow reproduction free of charge if reproduced accurately and the source is
prominently acknowledged. High Court judgments come from the Indian High Court Judgments open dataset (app.import_hc).
"""

import re

FORUMS = {
    "SC": {"name": "Supreme Court of India", "short": "Supreme Court", "binding": True, "benches": []},
    "DHC": {"name": "High Court of Delhi", "short": "Delhi HC", "binding": False, "site": "https://delhihighcourt.nic.in",
            "benches": [], "high_court": True},
    "AHC": {"name": "High Court of Judicature at Allahabad", "short": "Allahabad HC", "binding": False,
            "site": "https://www.allahabadhighcourt.in", "benches": ["Allahabad", "Lucknow"], "high_court": True},
    "PHHC": {"name": "High Court of Punjab and Haryana", "short": "P&H HC", "binding": False, "site": "https://www.phhc.gov.in",
             "benches": [], "high_court": True},
    "MPHC": {"name": "High Court of Madhya Pradesh", "short": "MP HC", "binding": False, "site": "https://mphc.gov.in",
             "benches": ["Jabalpur", "Indore", "Gwalior"], "high_court": True},
    "BHC": {"name": "High Court of Bombay", "short": "Bombay HC", "binding": False, "site": "https://bombayhighcourt.nic.in",
            "benches": ["Mumbai", "Aurangabad", "Nagpur", "Goa"], "high_court": True},
    "RHC": {"name": "High Court of Rajasthan", "short": "Rajasthan HC", "binding": False, "site": "https://hcraj.nic.in",
            "benches": ["Jodhpur", "Jaipur"], "high_court": True},
    "GHC": {"name": "High Court of Gujarat", "short": "Gujarat HC", "binding": False, "site": "https://gujarathc-casestatus.nic.in",
            "benches": [], "high_court": True},
    "UKHC": {"name": "High Court of Uttarakhand", "short": "Uttarakhand HC", "binding": False, "site": "https://highcourtofuttarakhand.gov.in",
             "benches": [], "high_court": True},
    "CHC": {"name": "High Court at Calcutta", "short": "Calcutta HC", "binding": False, "benches": ["Appellate Side", "Original Side", "Jalpaiguri", "Port Blair"], "high_court": True},
    "MHC": {"name": "High Court of Judicature at Madras", "short": "Madras HC", "binding": False, "benches": ["Chennai", "Madurai"], "high_court": True},
    "KARHC": {"name": "High Court of Karnataka", "short": "Karnataka HC", "binding": False, "benches": ["Bengaluru", "Dharwad", "Kalaburagi"], "high_court": True},
    "KERHC": {"name": "High Court of Kerala", "short": "Kerala HC", "binding": False, "benches": [], "high_court": True},
    "APHC": {"name": "High Court of Andhra Pradesh", "short": "Andhra Pradesh HC", "binding": False, "benches": [], "high_court": True},
    "TSHC": {"name": "High Court for the State of Telangana", "short": "Telangana HC", "binding": False, "benches": [], "high_court": True},
    "PATHC": {"name": "High Court of Judicature at Patna", "short": "Patna HC", "binding": False, "benches": [], "high_court": True},
    "ORIHC": {"name": "High Court of Orissa", "short": "Orissa HC", "binding": False, "benches": [], "high_court": True},
    "JHARHC": {"name": "High Court of Jharkhand", "short": "Jharkhand HC", "binding": False, "benches": [], "high_court": True},
    "CGHC": {"name": "High Court of Chhattisgarh", "short": "Chhattisgarh HC", "binding": False, "benches": [], "high_court": True},
    "GAUHC": {"name": "Gauhati High Court", "short": "Gauhati HC", "binding": False, "benches": ["Guwahati", "Kohima", "Itanagar", "Aizawl"], "high_court": True},
    "HPHC": {"name": "High Court of Himachal Pradesh", "short": "Himachal HC", "binding": False, "benches": [], "high_court": True},
    "JKHC": {"name": "High Court of Jammu & Kashmir and Ladakh", "short": "J&K and Ladakh HC", "binding": False, "benches": ["Jammu", "Srinagar"], "high_court": True},
    "SKHC": {"name": "High Court of Sikkim", "short": "Sikkim HC", "binding": False, "benches": [], "high_court": True},
    "MEGHC": {"name": "High Court of Meghalaya", "short": "Meghalaya HC", "binding": False, "benches": [], "high_court": True},
    "MANHC": {"name": "High Court of Manipur", "short": "Manipur HC", "binding": False, "benches": [], "high_court": True},
    "TRIHC": {"name": "High Court of Tripura", "short": "Tripura HC", "binding": False, "benches": [], "high_court": True},
    "NCLAT": {"name": "National Company Law Appellate Tribunal", "short": "NCLAT", "binding": False,
              "site": "https://nclat.nic.in", "benches": ["Principal Bench, New Delhi", "Chennai Bench"]},
    "NCLT": {"name": "National Company Law Tribunal", "short": "NCLT", "binding": False, "site": "https://nclt.gov.in",
             "benches": ["Principal Bench, New Delhi", "New Delhi", "Ahmedabad", "Allahabad", "Amaravati", "Bengaluru", "Chandigarh",
                         "Chennai", "Cuttack", "Guwahati", "Hyderabad", "Indore", "Jaipur", "Kochi", "Kolkata", "Mumbai"]},
}
TRIBUNALS = [k for k, v in FORUMS.items() if k != "SC" and not v.get("high_court")]
HIGH_COURTS = [k for k, v in FORUMS.items() if v.get("high_court")]

HC_DATASET = ("via the Indian High Court Judgments dataset (eCourts) by Dattam Labs, CC-BY-4.0 - "
              "registry.opendata.aws/indian-high-court-judgments")
ATTRIBUTION = {
    "NCLAT": "Order of the National Company Law Appellate Tribunal (nclat.nic.in), reproduced under its copyright policy.",
    "NCLT": "Order of the National Company Law Tribunal (orders from ibbi.gov.in/orders/nclt, reproduced under IBBI's copyright policy).",
    "DHC": f"Judgment of the High Court of Delhi {HC_DATASET}",
    "AHC": f"Judgment of the High Court of Judicature at Allahabad {HC_DATASET}",
    "PHHC": f"Judgment of the High Court of Punjab and Haryana {HC_DATASET}",
    "MPHC": f"Judgment of the High Court of Madhya Pradesh {HC_DATASET}",
    "BHC": f"Judgment of the High Court of Bombay {HC_DATASET}",
    "RHC": f"Judgment of the High Court of Rajasthan {HC_DATASET}",
    "GHC": f"Judgment of the High Court of Gujarat {HC_DATASET}",
    "UKHC": f"Judgment of the High Court of Uttarakhand {HC_DATASET}",
    "CHC": f"Judgment of the High Court at Calcutta {HC_DATASET}",
    "MHC": f"Judgment of the High Court of Judicature at Madras {HC_DATASET}",
    "KARHC": f"Judgment of the High Court of Karnataka {HC_DATASET}",
    "KERHC": f"Judgment of the High Court of Kerala {HC_DATASET}",
    "APHC": f"Judgment of the High Court of Andhra Pradesh {HC_DATASET}",
    "TSHC": f"Judgment of the High Court for the State of Telangana {HC_DATASET}",
    "PATHC": f"Judgment of the High Court of Judicature at Patna {HC_DATASET}",
    "ORIHC": f"Judgment of the High Court of Orissa {HC_DATASET}",
    "JHARHC": f"Judgment of the High Court of Jharkhand {HC_DATASET}",
    "CGHC": f"Judgment of the High Court of Chhattisgarh {HC_DATASET}",
    "GAUHC": f"Judgment of the Gauhati High Court {HC_DATASET}",
    "HPHC": f"Judgment of the High Court of Himachal Pradesh {HC_DATASET}",
    "JKHC": f"Judgment of the High Court of Jammu & Kashmir and Ladakh {HC_DATASET}",
    "SKHC": f"Judgment of the High Court of Sikkim {HC_DATASET}",
    "MEGHC": f"Judgment of the High Court of Meghalaya {HC_DATASET}",
    "MANHC": f"Judgment of the High Court of Manipur {HC_DATASET}",
    "TRIHC": f"Judgment of the High Court of Tripura {HC_DATASET}",
}

# Delhi High Court neutral citation: "2024:DHC:1234", "2024:DHC:1234-DB"
DHC_NEUTRAL_RE = re.compile(r"\b((?:19|20)\d{2})\s*:\s*DHC\s*:\s*(\d{1,6})(?:\s*-\s*(DB|FB))?\b", re.I)
# High Court case numbers as eCourts lists them: "W.P.(C) 5047/2019", "CRL.M.C. 123/2024", "FAO(OS) (COMM) 245/2024", "BAIL APPLN. 12/2025"
HC_CASE_RE = re.compile(r"\b(?:W\.?\s?P\.?|CRL\.?|CS|FAO|RFA|LPA|MAT\.?|BAIL|ARB\.?|O\.?M\.?P\.?|CM|RSA|CRP|C\.?R\.?P\.?|EFA|EX\.?|"
                        r"CONT\.?|ITA|TEST\.?\s?CAS|CO\.?\s?PET|MISC\.?)[A-Z.()\s&/-]{0,30}?\s*(?:No\.?\s*)?\d{1,6}\s*/\s*(?:19|20)\d{2}\b")


def dhc_neutral(text_: str) -> str | None:
    if m := DHC_NEUTRAL_RE.search(text_ or ""):
        return f"{m.group(1)}:DHC:{m.group(2)}" + (f"-{m.group(3).upper()}" if m.group(3) else "")
    return None

# Case numbers as the orders print them
CASE_NO_RES = [
    # NCLAT: "Company Appeal (AT) (Insolvency) No. 45 of 2022", "Comp. App. (AT) (Ins.) No. 1234 of 2023", "Company Appeal (AT) (CH) (Ins) No. 12/2024"
    re.compile(r"\b(?:Company|Comp\.?)\s*App(?:eal|\.)?\s*\(\s*AT\s*\)(?:\s*\(\s*(?:CH|Chennai)\s*\))?(?:\s*\(\s*(?:Insolvency|Ins\.?)\s*\))?"
               r"\s*No\.?\s*\d{1,5}\s*(?:of|/)\s*(?:19|20)\d{2}\b", re.I),
    # NCLT: "CP (IB) No. 123/MB/2021", "C.P. (IB) No. 1234/ND/2020", "IA No. 45/2022 in CP(IB) 12/KB/2021", "CP (CAA) No. 7/ALD/2023"
    # also "Company Petition (IB) No. 1057/MB-IV/2021", "I.A. No. 34 of 2024"
    re.compile(r"\b(?:Company\s+Petition|C\.?\s?P\.?|I\.?\s?A\.?|M\.?\s?A\.?|T\.?\s?P\.?)\s*(?:\(\s*(?:IB|CAA|CA|AA)\s*\))?\s*(?:No\.?)?\s*\d{1,5}"
               r"\s*(?:/\s*(?:[A-Z]{1,5}(?:-[IVX]+)?\s*/\s*)?|\s+of\s+)(?:19|20)\d{2}\b", re.I),
]
DATE_RES = [
    re.compile(r"(?:Date of (?:Judgment|Order|Pronouncement|Decision)|Pronounced on|Order (?:pronounced|delivered) on|Date)\s*[:\-–]?\s*"
               r"(\d{1,2})(?:st|nd|rd|th)?[./\- ](\d{1,2}|[A-Za-z]{3,9})[.,/\- ]+((?:19|20)\d{2})", re.I),
]
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def norm_case_no(s: str) -> str:
    """For matching: "CP (IB) No. 123/MB/2021" -> "cp ib 123 mb 2021"."""
    s = re.sub(r"\bno\b\.?", " ", s.lower())
    return " ".join(re.findall(r"[a-z]+|\d+", s))


def find_case_numbers(text_: str) -> list[str]:
    out = []
    for rx in CASE_NO_RES:
        out += [" ".join(m.group(0).split()) for m in rx.finditer(text_ or "")]
    return list(dict.fromkeys(out))


def _date(text_: str) -> str | None:
    for rx in DATE_RES:
        if m := rx.search(text_):
            d, mo, y = m.group(1), m.group(2), m.group(3)
            mo_n = int(mo) if mo.isdigit() else MONTHS.get(mo[:3].lower())
            if mo_n and 1 <= mo_n <= 12 and 1 <= int(d) <= 31:
                return f"{int(y):04d}-{mo_n:02d}-{int(d):02d}"
    return None


def _parties(lines: list[str]) -> str | None:
    """'X ... Appellant' / 'Versus' / 'Y ... Respondent' -> 'X v. Y' (best effort; the admin can correct it)."""
    for i, l in enumerate(lines[:80]):
        if re.fullmatch(r"(?:versus|vs\.?|v/s\.?|v\.)", l.strip(), re.I):
            before = [x for x in lines[max(0, i - 6):i] if not re.search(r"appellant|petitioner|applicant|no\.|tribunal|bench|in the matter", x, re.I)]
            after = [x for x in lines[i + 1:i + 7] if not re.search(r"respondent|no\.|tribunal|bench|present|coram", x, re.I)]
            a = re.sub(r"[.…\s]+$", "", before[-1]) if before else ""
            b = re.sub(r"[.…\s]+$", "", after[0]) if after else ""
            a = re.sub(r"\s*\.{2,}.*$", "", a)
            b = re.sub(r"\s*\.{2,}.*$", "", b)
            if a and b:
                return f"{a} v. {b}"[:250]
    return None


def meta_from_text(text_: str, forum: str, bench: str = "") -> dict:
    """Best-effort header parse of a tribunal order: case number, parties, date. The admin checks it before it is relied on."""
    lines = [l.strip() for l in (text_ or "").splitlines() if l.strip()]
    nums = find_case_numbers(text_[:6000] if text_ else "")
    meta = {"forum": forum, "court": FORUMS[forum]["name"], "bench": bench or None, "case_no": nums[0] if nums else None,
            "other_case_nos": nums[1:6], "decision_date": _date(text_[:8000] if text_ else ""), "title": _parties(lines),
            "source": "upload", "source_name": FORUMS[forum]["name"], "attribution": ATTRIBUTION.get(forum)}
    if m := re.search(r"Coram\s*[:\-]?\s*(.{5,300}?)(?:\n\s*\n|For (?:the )?(?:Appellant|Petitioner|Applicant))", text_ or "", re.I | re.S):
        meta["members"] = " ".join(m.group(1).split())[:300]
    return meta


def forum_of(meta: dict | None) -> str:
    return (meta or {}).get("forum") or "SC"


def label(meta: dict | None) -> dict:
    """What the user is shown next to a judgment: forum, bench and whether it binds."""
    f = forum_of(meta)
    info = FORUMS.get(f, FORUMS["SC"])
    if info["binding"]:
        note = None
    elif info.get("high_court"):
        note = (f"{info['short']} judgment: binds courts and tribunals under the {info['name']}; persuasive for the Supreme Court "
                "and other High Courts. Check whether it was appealed.")
    else:
        note = f"{info['short']} order: persuasive, not a binding precedent for the Supreme Court or High Courts. Check whether it was appealed."
    if (meta or {}).get("text_source") == "ocr":
        ocr = "Text machine-read (OCR) from a scanned copy: check any quotation against the original order."
        note = f"{note} {ocr}" if note else ocr
    return {"forum": f, "forum_name": info["name"], "forum_short": info["short"], "bench": (meta or {}).get("bench"),
            "case_no": (meta or {}).get("case_no"), "arising_from": (meta or {}).get("arising_from"), "binding_note": note}
