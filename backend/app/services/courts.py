"""Courts, practice areas and languages used by advocate profiles, consultations and matters (all levels of courts)."""

import re

COURT_LEVELS = ["Supreme Court", "High Court", "District & Sessions Courts", "Magistrate Courts", "Family Courts",
                "Tribunals", "Consumer Commissions", "Labour & Industrial Courts", "Revenue Courts"]

HIGH_COURTS = ["Allahabad", "Andhra Pradesh", "Bombay", "Calcutta", "Chhattisgarh", "Delhi", "Gauhati", "Gujarat",
               "Himachal Pradesh", "Jammu & Kashmir and Ladakh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Madras",
               "Manipur", "Meghalaya", "Orissa", "Patna", "Punjab & Haryana", "Rajasthan", "Sikkim", "Telangana", "Tripura",
               "Uttarakhand"]

TRIBUNALS = ["NCLT", "NCLAT", "ITAT", "CESTAT", "GST Appellate Tribunal", "NGT", "CAT", "AFT", "SAT", "DRT / DRAT", "TDSAT",
             "APTEL", "NCDRC / State Commissions", "RERA Appellate Tribunal", "Motor Accident Claims Tribunal"]

PRACTICE_AREAS = ["Constitutional", "Criminal", "Civil", "Family & Matrimonial", "Property & Land", "Service", "Tax",
                  "Corporate & Commercial", "Insolvency (IBC)", "Arbitration", "Banking & Finance", "Consumer", "Labour & Employment",
                  "Intellectual Property", "Cyber", "Environment", "Real Estate (RERA)", "Motor Accident Claims", "Cheque Bounce (NI Act)",
                  "Writs & PILs", "Bail", "Wills & Succession", "Rent & Tenancy", "Medical Negligence", "Education", "Election"]
# Court a matter is in (Case.court_level)
MATTER_COURTS = {"DISTRICT": "District court", "HC": "High Court", "TRIBUNAL": "Tribunal / commission",
                 "SC": "Supreme Court", "OTHER": "Other forum"}
CNR_RE = re.compile(r"^[A-Z]{4}\d{12}$")  # 4-letter state+district code, 2-digit establishment, 6-digit number, year


def clean_cnr(raw: str | None) -> str | None:
    """eCourts CNR: 16 characters, e.g. UPLK010012342023 (spaces and hyphens ignored). Raises ValueError if malformed."""
    if raw is None:
        return None
    v = re.sub(r"[\s-]", "", raw).upper()
    if not v:
        return None
    if not CNR_RE.match(v):
        raise ValueError("A CNR number has 16 characters: 4 letters then 12 digits, e.g. UPLK010012342023.")
    return v


LANGUAGES = ["English", "Hindi", "Bengali", "Marathi", "Telugu", "Tamil", "Gujarati", "Urdu", "Kannada", "Odia", "Malayalam",
             "Punjabi", "Assamese"]

CONSULT_MODES = {"chat": "Chat on Nyay Apex", "phone": "Phone call", "video": "Video call", "in_person": "At the chamber"}

DESIGNATIONS = ["Advocate", "Advocate-on-Record", "Senior Advocate"]

# Bar Council of India Rules, Rule 36: no soliciting or advertising. Words that turn particulars into an advertisement.
SOLICITING = re.compile(
    r"\b(best|top|no\.?\s*1|number\s*one|leading|famous|renowned|expert in winning|guarantee\w*|assured|100\s*%|"
    r"success rate|win(?:ning|s)?\b|never lost|cheapest|lowest fee|discount|free consultation|offer|rated|testimonial|"
    r"clients? say|award[- ]winning|specialist in winning)", re.I)


def soliciting_words(*texts: str) -> list[str]:
    found: list[str] = []
    for t in texts:
        found += [m.group(0) for m in SOLICITING.finditer(t or "")]
    return list(dict.fromkeys(w.lower() for w in found))


def clean_list(values, allowed: list[str], limit: int = 20) -> list[str]:
    allowed_set = set(allowed)
    return [v for v in dict.fromkeys(values or []) if isinstance(v, str) and v in allowed_set][:limit]


def options() -> dict:
    return {"court_levels": COURT_LEVELS, "high_courts": HIGH_COURTS, "tribunals": TRIBUNALS, "practice_areas": PRACTICE_AREAS,
            "languages": LANGUAGES, "consult_modes": CONSULT_MODES, "designations": DESIGNATIONS}
