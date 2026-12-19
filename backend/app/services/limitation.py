"""Limitation calculator - pure date arithmetic, zero tokens.

Covers the Supreme Court, High Courts, civil and criminal courts, family courts and the main tribunals and special laws
(PERIODS), and every Article of the Limitation Act's Schedule as stored in the Bare Acts library (article_rules()).

Counting:
  * The day from which the period runs is excluded (Sec. 12(1)); days are added, months and years are calendar months and
    years (General Clauses Act, 1897, s. 3(35)): 10 Jan + 3 months = 10 Apr.
  * Certified-copy time is excluded (Sec. 12(2)) for appeals, revisions, reviews and leave applications.
  * Court holidays and vacations (Sec. 4) are not known to the calculator and are flagged instead.
  * After the last day: whether the delay can be condoned, and up to when, depends on the law: Sec. 5 (appeals and most
    applications), the special Act's own proviso (often with an outer limit), or not at all (suits, execution).
Every result shows its working so the advocate can verify it.
"""

import calendar
import re
from datetime import date, timedelta

# condonation after the last day
SEC5 = "sec5"  # Limitation Act, Sec. 5: on sufficient cause, no outer limit
NONE = "none"  # cannot be condoned
VERIFY = "verify"  # courts differ: check before relying on condonation

SUIT_BAR = ("Sec. 5 does not apply to suits: a time-barred suit is dismissed (Sec. 3). See whether time is saved by "
            "Secs. 6-8 (disability), 14 (proceedings in a wrong court), 17 (fraud or mistake), 18 (written acknowledgment) "
            "or 19 (part-payment).")
ORDER21 = "Sec. 5 does not apply to applications under Order XXI CPC (execution)."
CRPC = ("The Schedule names the Code of 1898; it is applied to the corresponding provisions of the CrPC, 1973 and the "
        "BNSS, 2023.")


def P(group: str, label: str, n: int | None, unit: str, basis: str, start: str, copy: bool = True,
      condone: str | int = SEC5, condone_text: str = "", note: str = "", special: str = "") -> dict:
    """One proceeding. condone: SEC5 / NONE / VERIFY / "act" (the Act's own proviso, no outer limit) / a number of days
    (outer limit after the last day)."""
    return {"group": group, "label": label, "n": n, "unit": unit, "basis": basis, "start": start, "copy": copy,
            "condone": condone, "condone_text": condone_text, "note": note, "special": special}


SC, HC, CIV, CRI, FAM, TRI = ("Supreme Court", "High Court", "Civil courts", "Criminal courts", "Family courts",
                              "Tribunals and special laws")

PERIODS: dict[str, dict] = {
    # ---- Supreme Court
    "slp_judgment": P(SC, "SLP against judgment/order (Art. 136)", 90, "days",
                      "Limitation Act, Sch. Art. 133(c); SC Rules 2013, O. XXII r. 2", "The date of the judgment or order."),
    "slp_certificate_refused": P(SC, "SLP after refusal of certificate by High Court", 60, "days",
                                 "Limitation Act, Sch. Art. 133(b)", "The date of the order of refusal."),
    "slp_death": P(SC, "SLP in a case involving death sentence", 60, "days", "Limitation Act, Sch. Art. 133(a)",
                   "The date of the judgment, final order or sentence."),
    "civil_appeal_certificate": P(SC, "Appeal on certificate (Art. 133/134A)", 60, "days", "Limitation Act, Sch. Art. 132",
                                  "The date of the decree, order or sentence."),
    "review": P(SC, "Review petition", 30, "days", "SC Rules 2013, O. XLVII r. 1", "The date of the judgment or order."),
    "writ_32": P(SC, "Writ petition under Art. 32", None, "", "No statutory limitation; delay/laches may still be raised", "",
                 copy=False),
    # ---- High Court
    "hc_appeal": P(HC, "Appeal to the High Court from a decree or order (first / second appeal, appeal from order, CPC)", 90,
                   "days", "Limitation Act, Sch. Art. 116(a)", "The date of the decree or order."),
    "hc_intra_court": P(HC, "Letters Patent / intra-court appeal (from the High Court to the same Court)", 30, "days",
                        "Limitation Act, Sch. Art. 117", "The date of the decree or order."),
    "hc_commercial_appeal": P(HC, "Commercial appeal (Commercial Courts Act; incl. Arbitration Act s. 37 in commercial matters)",
                              60, "days", "Commercial Courts Act, 2015, s. 13(1A)", "The date of the judgment or order.",
                              note="Delay is condoned only by way of exception, not as a rule (Govt. of Maharashtra v. Borse "
                                   "Brothers Engineers, 2021). Non-commercial s. 37 appeals: Art. 116 (90 / 30 days)."),
    "hc_civil_revision": P(HC, "Civil revision (CPC s. 115)", 90, "days", "Limitation Act, Sch. Art. 131",
                           "The date of the decree or order sought to be revised."),
    "hc_review": P(HC, "Review of judgment (any court other than the Supreme Court)", 30, "days",
                   "Limitation Act, Sch. Art. 124", "The date of the decree or order."),
    "hc_certificate": P(HC, "Application to the High Court for a certificate to appeal to the Supreme Court", 60, "days",
                        "Limitation Act, Sch. Art. 132", "The date of the decree, order or sentence."),
    "hc_writ": P(HC, "Writ petition under Art. 226", None, "", "No statutory limitation; delay and laches, and any period "
                 "the High Court's rules fix for writ appeals, still apply", "", copy=False),
    # ---- Civil courts
    "dc_appeal": P(CIV, "Appeal to the District Court / any court other than the High Court (CPC)", 30, "days",
                   "Limitation Act, Sch. Art. 116(b)", "The date of the decree or order."),
    "restore_default": P(CIV, "Restore a suit, appeal, review or revision dismissed for default", 30, "days",
                         "Limitation Act, Sch. Art. 122", "The date of dismissal.", copy=False),
    "set_aside_ex_parte": P(CIV, "Set aside an ex parte decree / rehear an appeal heard ex parte", 30, "days",
                            "Limitation Act, Sch. Art. 123", "The date of the decree; where the summons was not duly "
                            "served, when the applicant had knowledge of the decree.", copy=False),
    "execution": P(CIV, "Execution of a decree or order of a civil court", 12, "years", "Limitation Act, Sch. Art. 136",
                   "When the decree or order becomes enforceable.", copy=False, condone=NONE, condone_text=ORDER21,
                   note="A decree for a perpetual injunction has no limitation for execution (Art. 136 proviso)."),
    "suit_money_lent": P(CIV, "Suit for money lent", 3, "years", "Limitation Act, Sch. Art. 19", "When the loan is made.",
                         copy=False, condone=NONE, condone_text=SUIT_BAR),
    "suit_specific_performance": P(CIV, "Suit for specific performance of a contract", 3, "years",
                                   "Limitation Act, Sch. Art. 54", "The date fixed for performance; if none, when the "
                                   "plaintiff has notice that performance is refused.", copy=False, condone=NONE,
                                   condone_text=SUIT_BAR),
    "suit_declaration": P(CIV, "Suit for a declaration", 3, "years", "Limitation Act, Sch. Art. 58",
                          "When the right to sue first accrues.", copy=False, condone=NONE, condone_text=SUIT_BAR),
    "suit_possession_title": P(CIV, "Suit for possession of immovable property based on title", 12, "years",
                               "Limitation Act, Sch. Art. 65", "When the defendant's possession becomes adverse to the "
                               "plaintiff.", copy=False, condone=NONE, condone_text=SUIT_BAR),
    "suit_possession_dispossessed": P(CIV, "Suit for possession after dispossession (previous possession, not title)", 12,
                                      "years", "Limitation Act, Sch. Art. 64", "The date of dispossession.", copy=False,
                                      condone=NONE, condone_text=SUIT_BAR),
    "suit_residuary": P(CIV, "Any other suit (no period elsewhere in the Schedule)", 3, "years",
                        "Limitation Act, Sch. Art. 113", "When the right to sue accrues.", copy=False, condone=NONE,
                        condone_text=SUIT_BAR),
    "application_residuary": P(CIV, "Any other application (no period elsewhere)", 3, "years",
                               "Limitation Act, Sch. Art. 137", "When the right to apply accrues.", copy=False),
    # ---- Criminal courts
    "crim_appeal_hc": P(CRI, "Criminal appeal to the High Court against conviction / sentence", 60, "days",
                        "Limitation Act, Sch. Art. 115(b)(i)", "The date of the sentence or order.", note=CRPC),
    "crim_appeal_sessions": P(CRI, "Criminal appeal to the Sessions Court against conviction / sentence", 30, "days",
                              "Limitation Act, Sch. Art. 115(b)(ii)", "The date of the sentence or order.", note=CRPC),
    "crim_appeal_death": P(CRI, "Appeal from a sentence of death", 30, "days", "Limitation Act, Sch. Art. 115(a)",
                           "The date of the sentence.", note=CRPC),
    "crim_appeal_acquittal": P(CRI, "Appeal by the State against acquittal (BNSS s. 419(1)/(2); CrPC s. 378(1)/(2))", 90,
                               "days", "Limitation Act, Sch. Art. 114(a)", "The date of the order appealed from.", note=CRPC),
    "crim_leave_complainant": P(CRI, "Complainant's application for special leave to appeal against acquittal", 60, "days",
                                "BNSS, 2023, s. 419(5); CrPC, 1973, s. 378(5)", "The date of the order of acquittal.",
                                condone=VERIFY, condone_text="Whether Sec. 5 can extend this period: check the High "
                                "Court's view before relying on it."),
    "crim_leave_public_servant": P(CRI, "Special leave to appeal against acquittal, complainant a public servant", 6,
                                   "months", "BNSS, 2023, s. 419(5); CrPC, 1973, s. 378(5)",
                                   "The date of the order of acquittal.", condone=VERIFY,
                                   condone_text="Whether Sec. 5 can extend this period: check before relying on it."),
    "crim_appeal_after_leave": P(CRI, "Appeal against acquittal after special leave is granted", 30, "days",
                                 "Limitation Act, Sch. Art. 114(b)", "The date of the grant of special leave.", note=CRPC),
    "crim_revision": P(CRI, "Criminal revision (BNSS s. 438; CrPC s. 397)", 90, "days", "Limitation Act, Sch. Art. 131",
                       "The date of the order or sentence sought to be revised.", note=CRPC),
    "cognizance_fine": P(CRI, "Taking cognizance: offence punishable with fine only", 6, "months",
                         "BNSS, 2023, s. 514(2)(a); CrPC, 1973, s. 468(2)(a)", "The date of the offence (or when it became "
                         "known / the offender was identified: BNSS s. 515).", copy=False, condone="act",
                         condone_text="The court may take cognizance after the period in the interests of justice or where "
                         "the delay is explained (BNSS s. 519; CrPC s. 473)."),
    "cognizance_1y": P(CRI, "Taking cognizance: imprisonment up to one year", 1, "years",
                       "BNSS, 2023, s. 514(2)(b); CrPC, 1973, s. 468(2)(b)", "The date of the offence (or knowledge / "
                       "identification: BNSS s. 515).", copy=False, condone="act",
                       condone_text="Extension of time: BNSS s. 519; CrPC s. 473."),
    "cognizance_3y": P(CRI, "Taking cognizance: imprisonment above one year and up to three years", 3, "years",
                       "BNSS, 2023, s. 514(2)(c); CrPC, 1973, s. 468(2)(c)", "The date of the offence (or knowledge / "
                       "identification: BNSS s. 515).", copy=False, condone="act",
                       condone_text="Extension of time: BNSS s. 519; CrPC s. 473. No bar for offences punishable above "
                                    "three years."),
    "ni138_notice": P(CRI, "Cheque bounce: demand notice to the drawer (NI Act s. 138)", 30, "days",
                      "Negotiable Instruments Act, 1881, s. 138 proviso (b)", "The date the payee receives information of "
                      "dishonour from the bank.", copy=False, condone=NONE,
                      condone_text="The notice period cannot be extended; a fresh presentation within the cheque's "
                                   "validity gives a fresh cause."),
    "ni138_complaint": P(CRI, "Cheque bounce: complaint (NI Act s. 142)", 1, "months",
                         "Negotiable Instruments Act, 1881, ss. 138(c), 142(1)(b)", "The date the drawer received the demand "
                         "notice.", copy=False, condone="act", special="ni138",
                         condone_text="The court may take cognizance of a later complaint if the complainant shows "
                                      "sufficient cause (s. 142(1)(b) proviso)."),
    # ---- Family courts
    "family_court_appeal": P(FAM, "Appeal from a Family Court judgment or order", 30, "days",
                             "Family Courts Act, 1984, s. 19(3)", "The date of the judgment or order."),
    "hma_appeal": P(FAM, "Appeal under the Hindu Marriage Act", 90, "days", "Hindu Marriage Act, 1955, s. 28(4)",
                    "The date of the decree or order."),
    # ---- Tribunals and special laws
    "arb_34": P(TRI, "Set aside an arbitral award (Arbitration Act s. 34)", 3, "months",
                "Arbitration and Conciliation Act, 1996, s. 34(3)", "The date the award (or the s. 33 decision) was "
                "received.", copy=False, condone=30, condone_text="Up to 30 more days on sufficient cause, but not "
                "beyond (s. 34(3) proviso); Sec. 5 does not apply.",
                note="Sec. 4 (court closed on the last day) extends the three months, not the extra 30 days."),
    "consumer_complaint": P(TRI, "Consumer complaint (District / State / National Commission)", 2, "years",
                            "Consumer Protection Act, 2019, s. 69(1)", "The date the cause of action arose.", copy=False,
                            condone="act", condone_text="May be admitted later on sufficient cause, recorded in writing "
                            "(s. 69(2))."),
    "consumer_appeal_state": P(TRI, "Consumer appeal to the State Commission", 45, "days",
                               "Consumer Protection Act, 2019, s. 41", "The date of the District Commission's order.",
                               condone="act", condone_text="Later appeal on sufficient cause (s. 41 proviso).",
                               note="50% of the amount ordered must be deposited to file the appeal (s. 41 second proviso)."),
    "consumer_appeal_national": P(TRI, "Consumer appeal to the National Commission", 30, "days",
                                  "Consumer Protection Act, 2019, s. 51(1)", "The date of the State Commission's order.",
                                  condone="act", condone_text="Later appeal on sufficient cause (s. 51(1) proviso)."),
    "consumer_appeal_sc": P(TRI, "Consumer appeal to the Supreme Court", 30, "days", "Consumer Protection Act, 2019, s. 67",
                            "The date of the National Commission's order.", condone="act",
                            condone_text="Later appeal on sufficient cause (s. 67 proviso)."),
    "ibc_nclat": P(TRI, "IBC appeal to the NCLAT", 30, "days", "Insolvency and Bankruptcy Code, 2016, s. 61(2)",
                   "The date of the NCLT order (when it is pronounced or the appellant learns of it).", condone=15,
                   condone_text="Up to 15 more days on sufficient cause, not beyond (s. 61(2) proviso)."),
    "ibc_sc": P(TRI, "IBC appeal to the Supreme Court", 45, "days", "Insolvency and Bankruptcy Code, 2016, s. 62",
                "The date of the NCLAT order.", condone=15,
                condone_text="Up to 15 more days on sufficient cause, not beyond (s. 62(2))."),
    "companies_nclat": P(TRI, "Companies Act appeal to the NCLAT", 45, "days", "Companies Act, 2013, s. 421(3)",
                         "The date a copy of the NCLT order is made available.", condone=45,
                         condone_text="Up to 45 more days on sufficient cause, not beyond (s. 421(3) proviso)."),
    "companies_sc": P(TRI, "Companies Act appeal to the Supreme Court", 60, "days", "Companies Act, 2013, s. 423",
                      "The date the NCLAT order is communicated.", condone=60,
                      condone_text="Up to 60 more days on sufficient cause, not beyond (s. 423 proviso)."),
    "sarfaesi_drt": P(TRI, "SARFAESI application to the DRT against measures taken", 45, "days", "SARFAESI Act, 2002, s. 17(1)",
                      "The date on which the measures were taken.", copy=False, condone=VERIFY,
                      condone_text="Whether this period can be extended: check the current view before relying on it."),
    "sarfaesi_drat": P(TRI, "SARFAESI appeal to the DRAT", 30, "days", "SARFAESI Act, 2002, s. 18(1)",
                       "The date the DRT order is received.", condone=VERIFY,
                       condone_text="Whether this period can be extended: check before relying on it.",
                       note="Pre-deposit of 50% of the debt (reducible to 25%) is required (s. 18 proviso)."),
    "rdb_drat": P(TRI, "Recovery of Debts Act appeal to the DRAT", 45, "days",
                  "Recovery of Debts and Bankruptcy Act, 1993, s. 20(3)", "The date a copy of the DRT order is received.",
                  condone="act", condone_text="Later appeal on sufficient cause (s. 20(3) proviso).",
                  note="A pre-deposit of part of the debt is required to file the appeal (s. 21)."),
    "ngt_appeal": P(TRI, "Appeal to the National Green Tribunal", 30, "days", "National Green Tribunal Act, 2010, s. 16",
                    "The date the order or decision is communicated.", condone=60,
                    condone_text="Up to 60 more days on sufficient cause, not beyond (s. 16 proviso)."),
    "ngt_application": P(TRI, "Application to the National Green Tribunal (substantial question of environment)", 6,
                         "months", "National Green Tribunal Act, 2010, s. 14(3)", "The date the cause of action first arose.",
                         copy=False, condone=60, condone_text="Up to 60 more days on sufficient cause, not beyond "
                         "(s. 14(3) proviso)."),
    "cat": P(TRI, "Application to the Central / State Administrative Tribunal", 1, "years",
             "Administrative Tribunals Act, 1985, s. 21(1)", "The date of the final order (where an appeal or "
             "representation was not decided within six months: the end of those six months, s. 21(1)(b)).", copy=False, condone="act",
             condone_text="Later application on sufficient cause (s. 21(3))."),
    "rera_appeal": P(TRI, "RERA appeal to the Real Estate Appellate Tribunal", 60, "days",
                     "Real Estate (Regulation and Development) Act, 2016, s. 44(2)", "The date a copy of the order is "
                     "received.", condone="act", condone_text="Later appeal on sufficient cause (s. 44(2) proviso).",
                     note="Promoters must deposit the amount ordered (at least 30% of a penalty) to appeal (s. 43(5))."),
    "aptel": P(TRI, "Electricity appeal to the APTEL", 45, "days", "Electricity Act, 2003, s. 111(2)",
               "The date a copy of the order is received.", condone="act",
               condone_text="Later appeal on sufficient cause (s. 111(2) proviso)."),
    "itat": P(TRI, "Income-tax appeal to the ITAT", 60, "days", "Income-tax Act, 1961, s. 253(3)",
              "The date the order is communicated.", condone="act",
              condone_text="Later appeal on sufficient cause (s. 253(5)).",
              note="For orders under the Income-tax Act, 2025 (in force from 1 April 2026), check its corresponding "
                   "section and period."),
    "gst_appeal": P(TRI, "GST appeal to the Appellate Authority", 3, "months", "CGST Act, 2017, s. 107(1)",
                    "The date the decision or order is communicated.", condone=30,
                    condone_text="Up to one more month on sufficient cause, not beyond (s. 107(4)); computed here as 30 days."),
    "mact": P(TRI, "Motor accident claim petition (MACT)", 6, "months", "Motor Vehicles Act, 1988, s. 166(3)",
              "The date of the accident.", copy=False, condone=VERIFY,
              condone_text="s. 166(3) (inserted in 2019) has no proviso for condonation; check the current view of the "
                           "High Court and Supreme Court before relying on a late petition."),
    "election_petition": P(TRI, "Election petition (Parliament / State Legislature)", 45, "days",
                           "Representation of the People Act, 1951, s. 81(1)", "The date of election of the returned "
                           "candidate.", copy=False, condone=NONE,
                           condone_text="Sec. 5 does not apply to election petitions."),
}

WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
         "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20, "thirty": 30, "sixty": 60, "ninety": 90}


def period_text(p: dict) -> str:
    if not p.get("n"):
        return "No fixed period"
    unit = p["unit"] if p["n"] != 1 else p["unit"].rstrip("s")
    return f"{p['n']} {unit}"


def add_period(d: date, n: int, unit: str) -> date:
    if unit == "days":
        return d + timedelta(days=n)
    months = n * 12 if unit == "years" else n
    y, m = divmod(d.month - 1 + months, 12)
    y, m = d.year + y, m + 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))  # 31 Jan + 1 month = 28/29 Feb


# ---------- the Schedule, from the Bare Acts library ----------

PERIOD_RE = re.compile(r"(\w+)\s+(days?|months?|years?)", re.I)


def schedule_rows(articles: list[tuple[str, str, str]]) -> list[dict]:
    """[(number "ART116", text, chapter_title)] as stored by import_indiacode -> one rule per period row:
    id "art:116:0", label, period, start."""
    out = []
    for number, text, chapter in articles:
        no = number[3:]
        body = text.split("\n\nFootnotes:")[0]
        lines = [l.strip() for l in body.split("\n") if l.strip()]
        intro, desc, rows = "", [], []
        for l in lines:
            if l.startswith("Period of limitation:"):
                period = l.split(":", 1)[1].strip()
            elif l.startswith("Time from which period begins to run:"):
                rows.append((" ".join(desc).strip(), period, l.split(":", 1)[1].strip()))
                desc = []
            elif l.startswith("Description:"):
                desc.append(l.split(":", 1)[1].strip())
            elif not rows and not desc and l.endswith(("—", "-", ",—", ":")):
                intro = l
            else:
                desc.append(l)
        for i, (d, period, start) in enumerate(rows):
            m = PERIOD_RE.search(re.sub(r"\d\[|\]", "", period))
            n = WORDS.get(m.group(1).lower()) if m else None
            if not n:
                continue
            unit = m.group(2).lower().rstrip("s") + "s"
            label = re.sub(r"\s*\d\[|\]", "", f"{intro} {d}".strip()).rstrip(".;, ")
            division = "suit" if chapter.startswith("First") else "appeal" if chapter.startswith("Second") else "application"
            out.append({"id": f"art:{no}:{i}", "article": no, "label": f"Art. {no}: {label}"[:300], "n": n, "unit": unit,
                        "start": re.sub(r"\d\[|\]", "", start), "division": division})
    return out


def article_rule(row: dict) -> dict:
    """A Schedule row as a calculator rule: suits cannot be condoned, execution (Art. 136) neither."""
    no = int(re.match(r"\d+", row["article"]).group())
    copy = row["division"] == "appeal" or no in (124, 131, 132, 133)
    if row["division"] == "suit":
        condone, text = NONE, SUIT_BAR
    elif no == 136:
        condone, text = NONE, ORDER21
    else:
        condone, text = SEC5, ""
    return P("Limitation Act Schedule", row["label"], row["n"], row["unit"], f"Limitation Act, 1963, Sch. Art. {row['article']}",
             row["start"], copy=copy, condone=condone, condone_text=text,
             note="Special or local laws may prescribe a different period for the same proceeding (Sec. 29(2)).")


# ---------- calculation ----------

def calculate(kind: str, order_date: date, copy_applied: date | None = None, copy_ready: date | None = None,
              filing_date: date | None = None, rule: dict | None = None) -> dict:
    rule = rule or PERIODS.get(kind)
    if not rule:
        raise ValueError(f"Unknown limitation type: {kind}")
    base = {"kind": kind, "label": rule["label"], "basis": rule["basis"], "start": rule["start"],
            "period": period_text(rule), "group": rule["group"]}
    steps = [f"Period runs from {order_date:%d %b %Y} ({rule['start'].rstrip('.')}). That day is excluded (Sec. 12(1))."
             if rule["start"] else f"Order / judgment dated {order_date:%d %b %Y}."]
    if not rule["n"]:
        return {**base, "last_date": None, "steps": steps + [rule["basis"]], "status": "NO FIXED PERIOD", "warnings": [],
                "condonation": None, "excluded_days": 0}

    start = order_date
    if rule["special"] == "ni138":
        paid_by = order_date + timedelta(days=15)
        start = paid_by + timedelta(days=1)
        steps.append(f"The drawer has 15 days to pay after receiving the notice → {paid_by:%d %b %Y}. The cause of action "
                     f"arises the next day, {start:%d %b %Y} (s. 138(c)); that day is excluded and the month runs from it "
                     f"(Saketh India Ltd. v. India Securities Ltd., (1999) 3 SCC 1).")
    last = add_period(start, rule["n"], rule["unit"])
    steps.append(f"Add {period_text(rule)} → {last:%d %b %Y}.")

    excluded = 0
    if copy_applied and copy_ready and copy_ready >= copy_applied:
        if rule["copy"]:
            excluded = (copy_ready - copy_applied).days + 1
            last += timedelta(days=excluded)
            steps.append(f"Exclude certified-copy time {copy_applied:%d %b %Y} → {copy_ready:%d %b %Y} = {excluded} days "
                         f"(Sec. 12(2)) → {last:%d %b %Y}.")
        else:
            steps.append("Certified-copy time is not excluded for this proceeding (Sec. 12(2) covers appeals, revisions, "
                         "reviews and leave applications).")

    warnings = ["If the last day falls on a day the court or tribunal is closed, filing on the next working day is in time "
                "(Sec. 4). Check the court's calendar: holidays and vacations are not built in."]
    if last.weekday() >= 5:
        warnings.insert(0, f"{last:%d %b %Y} is a {last:%A}.")
    if rule["note"]:
        warnings.append(rule["note"])

    result = {**base, "last_date": last.isoformat(), "excluded_days": excluded, "steps": steps, "warnings": warnings,
              "condonation": None}
    ref = filing_date or date.today()
    delay = (ref - last).days
    if delay <= 0:
        result.update(status="WITHIN LIMITATION", days_left=-delay)
        return result

    result.update(status="TIME-BARRED", delay_days=delay)
    steps.append(f"Filing on {ref:%d %b %Y} is {delay} day(s) late.")
    c = rule["condone"]
    if isinstance(c, int):
        outer = last + timedelta(days=c)
        ok = ref <= outer
        result["condonation"] = {"possible": ok, "outer_date": outer.isoformat(),
                                 "text": f"{rule['condone_text']} Outer limit: {outer:%d %b %Y}."
                                 + ("" if ok else " This filing is beyond it: the delay cannot be condoned.")}
        if not ok:
            result["status"] = "BEYOND CONDONABLE LIMIT"
    elif c == SEC5:
        result["condonation"] = {"possible": True, "text": "File an application for condonation of delay under Sec. 5 of "
                                                           "the Limitation Act, explaining the delay."}
    elif c == "act":
        result["condonation"] = {"possible": True, "text": rule["condone_text"]}
    elif c == NONE:
        result["condonation"] = {"possible": False, "text": rule["condone_text"]}
    else:
        result["condonation"] = {"possible": None, "text": rule["condone_text"]}
    return result
