"""Court-fee calculator for tribunals, special forums and State civil courts - pure arithmetic, zero tokens.

Every entry names the rule it comes from. "verified" says whether the figure was read from the official text (India Code,
the Gazette, IBBI) when it was added; the rest are marked for the advocate to check before filing. Fees change by
notification, so the result always shows its basis.

State court fees: the ad valorem scale (Schedule I, Article 1: plaint, memorandum of appeal, cross-objection) of the
States whose current scale was read from an official text: Gujarat, Maharashtra, Karnataka, Rajasthan and Kerala
(India Code; Kerala's Article 1A from the Kerala Finance Act, 2025 as gazetted), Haryana (the table of Haryana Act 16 of
2009 as published by a Haryana district court) and Goa (Goa Act 15 of 2024; its date of commencement is not confirmed,
so it is marked to check). Other States are not covered yet: their texts on India Code are older than later amendments.
"""

import math

LAKH = 100_000

CON, DRT, IBC, NCL, TAX, OTH = ("Consumer Commissions", "Debts Recovery Tribunals (DRT / DRAT)", "NCLT and NCLAT: insolvency (IBC)",
                                "NCLT and NCLAT: Companies Act", "Tax tribunals (ITAT, CESTAT)", "Other tribunals")

DRT_RULE = "Debts Recovery Tribunal (Procedure) Rules, 1993, r. 7(2) (table substituted by G.S.R. 328(E), 19.06.1997)"
DRAT_RULE = "Debts Recovery Appellate Tribunal (Procedure) Rules, 1994, r. 8(2)"
SIE_RULE = "Security Interest (Enforcement) Rules, 2002, r. 13 (as amended)"
IBC_RULE = "Insolvency and Bankruptcy (Application to Adjudicating Authority) Rules, 2016, Schedule (IBBI text, amended up to 19.03.2019)"
NCLT_RULE = "National Company Law Tribunal Rules, 2016, Schedule of Fees"
NCLAT_RULE = "National Company Law Appellate Tribunal Rules, 2016, Schedule of Fees"
GJ_RULE = ("Gujarat Court-fees Act, 2004, Schedule I, Art. 1 (India Code text as amended up to Guj. 14 of 2016, "
           "file dated 21.02.2024)")
HR_RULE = ("Court-fees Act, 1870, Schedule I, table substituted for Haryana by the Court Fees (Haryana Amendment) Act, "
           "2009 (Act 16 of 2009, Gazette 10.09.2009)")
MH_RULE = "Maharashtra Court-fees Act, 1959, Schedule I, Art. 1 (substituted by Mah. 18 of 2002)"
KA_RULE = "Karnataka Court-fees and Suits Valuation Act, 1958, Schedule I, Art. 1 (clauses (i)-(xvi) substituted by Kar. 2 of 1993, w.e.f. 29.01.1993)"
RJ_RULE = "Rajasthan Court Fees and Suits Valuation Act, 1961, Schedule I, Art. 1 (substituted by the Rajasthan Finance Act, 2007, s. 28)"
KL_RULE = "Kerala Court-fees and Suits Valuation Act, 1959, Schedule I, Art. 1 (substituted by Ker. 2 of 2003)"
KL_1A_RULE = "Kerala Court-fees and Suits Valuation Act, 1959, Schedule I, Art. 1A (inserted by the Kerala Finance Act, 2025, w.e.f. 01.04.2025)"
GOA_RULE = "Goa Court-Fees Act, 2024 (Goa Act 15 of 2024), Schedule I, Art. 1"
GOA_NOTE = ("The Goa Court-Fees Act, 2024 comes into force on a date the Government notifies (s. 1(3)); that date could not be "
            "confirmed. Later Goa laws refer to it as in force. Check with the Registry that it applies to your filing.")
CON_RULE = "Consumer Protection (Consumer Disputes Redressal Commissions) Rules, 2020, r. 7(2) (table substituted by G.S.R. 606(E), 17.08.2023)"


def F(group: str, label: str, basis: str, calc: str, amount: int = 0, input_label: str = "", verified: bool = True,
      note: str = "") -> dict:
    """calc: "fixed" (amount) or the name of a function below that takes the amount entered."""
    return {"group": group, "label": label, "basis": basis, "calc": calc, "amount": amount, "input": input_label,
            "verified": verified, "note": note}


GJ, MH, HR = "State court fees: Gujarat", "State court fees: Maharashtra", "State court fees: Haryana"
KA, RJ, KL, GOA = ("State court fees: Karnataka", "State court fees: Rajasthan", "State court fees: Kerala",
                   "State court fees: Goa")
VALUE = "Amount or value of the subject matter in dispute (Rs)"
STATE_NOTE = ("Ad valorem scale only. How the suit is valued (Suits Valuation Act, the Act's own valuation sections) "
              "decides the value to enter; fixed fees (Schedule II) and other Articles are not covered.")

NCLT_NOTE = ("Fees as notified in 2016. Amendments since (2019: s. 441 entry omitted; 2020: s. 230(12) takeover application, "
             "Rs 5,000) change some entries: check the current Schedule before filing.")

FEES: dict[str, dict] = {
    # ---- Consumer
    "consumer_complaint": F(CON, "Consumer complaint (District / State / National Commission)", CON_RULE, "consumer",
                            input_label="Value of goods or services paid as consideration (Rs)",
                            note="The fee depends on the consideration paid, not on the compensation claimed. Which "
                                 "Commission hears it depends on the same value (pecuniary jurisdiction)."),
    # ---- DRT / DRAT
    "drt_oa": F(DRT, "Original Application for recovery of debt (RDB Act s. 19)", DRT_RULE, "drt_oa",
                input_label="Amount of debt due (Rs)",
                note="The rule says Rs 1,000 'for every one lakh' above Rs 10 lakh; this counts a part of a lakh as a lakh. "
                     "Check how the Registry counts a part."),
    "drt_review": F(DRT, "Review application in the DRT", DRT_RULE, "half", input_label="Fee paid on the application (Rs)",
                    note="50 per cent of the fee paid."),
    "drt_ia": F(DRT, "Interlocutory application in the DRT", DRT_RULE, "fixed", 10),
    "drat_appeal": F(DRT, "Appeal to the DRAT against a DRT order (RDB Act s. 20)", DRAT_RULE, "drat",
                     input_label="Amount of debt due (Rs)",
                     note="Pre-deposit of part of the debt is also required (RDB Act s. 21)."),
    "sarfaesi_borrower": F(DRT, "SARFAESI s. 17 application by the borrower", SIE_RULE, "sie_borrower",
                           input_label="Amount of debt due (Rs)"),
    "sarfaesi_other": F(DRT, "SARFAESI s. 17 application by an aggrieved person other than the borrower", SIE_RULE,
                        "sie_other", input_label="Amount of debt due (Rs)"),
    "sarfaesi_misc": F(DRT, "Any other application under SARFAESI", SIE_RULE, "fixed", 200),
    "sarfaesi_appeal_borrower": F(DRT, "SARFAESI s. 18 appeal to the DRAT by the borrower", SIE_RULE, "sie_borrower",
                                  input_label="Amount of debt due (Rs)",
                                  note="Same fee as the s. 17 application. Pre-deposit of 50% of the debt (reducible to "
                                       "25%) is required (s. 18)."),
    "sarfaesi_appeal_other": F(DRT, "SARFAESI s. 18 appeal to the DRAT by another aggrieved person", SIE_RULE, "sie_other",
                               input_label="Amount of debt due (Rs)", note="Same fee as the s. 17 application."),
    # ---- IBC
    "ibc_7": F(IBC, "s. 7 application by a financial creditor (alone or jointly)", IBC_RULE, "fixed", 25000),
    "ibc_9": F(IBC, "s. 9 application by an operational creditor", IBC_RULE, "fixed", 2000),
    "ibc_10": F(IBC, "s. 10 application by the corporate debtor", IBC_RULE, "fixed", 25000),
    # ---- Companies Act
    "nclt_241": F(NCL, "Oppression and mismanagement petition (s. 241(1))", NCLT_RULE, "fixed", 10000, note=NCLT_NOTE),
    "nclt_242_4": F(NCL, "Application to regulate the conduct of the company (s. 242(4))", NCLT_RULE, "fixed", 2500,
                    note=NCLT_NOTE),
    "nclt_245": F(NCL, "Class action (s. 245)", NCLT_RULE, "fixed", 5000, note=NCLT_NOTE),
    "nclt_244": F(NCL, "Waiver of the s. 244(1) eligibility requirement", NCLT_RULE, "fixed", 2500, note=NCLT_NOTE),
    "nclt_213": F(NCL, "Investigation into the company's affairs (s. 213)", NCLT_RULE, "fixed", 5000, note=NCLT_NOTE),
    "nclt_59": F(NCL, "Rectification of the register of members (s. 59)", NCLT_RULE, "fixed", 1000, note=NCLT_NOTE),
    "nclt_58": F(NCL, "Appeal against refusal to register a transfer of shares (s. 58(3))", NCLT_RULE, "fixed", 1000,
                 note=NCLT_NOTE),
    "nclt_73_4": F(NCL, "Depositor's application for repayment of deposit or interest (s. 73(4))", NCLT_RULE, "fixed", 500,
                   note=NCLT_NOTE),
    "nclt_97_98": F(NCL, "Calling an annual / other general meeting (s. 97(1) / 98(1))", NCLT_RULE, "fixed", 1000,
                    note=NCLT_NOTE),
    "nclt_14": F(NCL, "Conversion of a public company into a private company (s. 14(1))", NCLT_RULE, "fixed", 5000,
                 note=NCLT_NOTE),
    "nclt_other": F(NCL, "Any other application under the Companies Act not listed in the Schedule", NCLT_RULE, "fixed",
                    1000, note=NCLT_NOTE),
    "nclat_421": F(NCL, "Appeal to the NCLAT under the Companies Act (s. 421)", NCLAT_RULE, "fixed", 5000),
    # ---- State civil courts
    "gj_plaint": F(GJ, "Plaint, memorandum of appeal or cross-objection (Art. 1)", GJ_RULE, "gj", input_label=VALUE,
                   note=STATE_NOTE),
    "gj_possession_s6": F(GJ, "Plaint for possession under s. 6, Specific Relief Act (Art. 2: half the scale)", GJ_RULE,
                          "gj_half", input_label=VALUE, note=STATE_NOTE),
    "gj_review_early": F(GJ, "Review application before the 90th day from the decree (Art. 9: half the scale)", GJ_RULE,
                         "gj_half", input_label=VALUE),
    "hr_plaint": F(HR, "Plaint or memorandum of appeal (ad valorem table)", HR_RULE, "hr", input_label=VALUE,
                   note=STATE_NOTE + " The fee is rounded up to the next rupee."),
    "mh_plaint": F(MH, "Plaint, memorandum of appeal or cross-objection (Art. 1)", MH_RULE, "mh", input_label=VALUE,
                   note=STATE_NOTE),
    "mh_possession_s6": F(MH, "Plaint for possession under s. 6, Specific Relief Act (Art. 2: half the scale)", MH_RULE,
                          "mh_half", input_label=VALUE, note=STATE_NOTE),
    "ka_plaint": F(KA, "Plaint, written statement with set-off or counter-claim, or memorandum of appeal (Art. 1)",
                   KA_RULE, "ka", input_label=VALUE, note=STATE_NOTE),
    "rj_plaint": F(RJ, "Plaint, written statement with set-off or counter-claim, or memorandum of appeal (Art. 1)",
                   RJ_RULE, "rj", input_label=VALUE,
                   note=STATE_NOTE + " The text prints band (xiii) as 'exceeds Rs 1,00,00,000 but does not exceed Rs "
                   "50,00,000'; the bands around it show Rs 1,50,00,000 is meant, and that is used."),
    "kl_plaint": F(KL, "Plaint, written statement with set-off or counter-claim, or memorandum of appeal (Art. 1)",
                   KL_RULE, "kl", input_label=VALUE, note=STATE_NOTE),
    "kl_compensation": F(KL, "Suit for compensation: bodily injury or death by a criminal act, grievous hurt, malicious "
                         "prosecution, defamation (Art. 1A: 1%)", KL_1A_RULE, "pct1",
                         input_label="Compensation claimed (Rs)"),
    "goa_plaint": F(GOA, "Plaint, written statement with set-off or counter-claim, or memorandum of appeal (Art. 1)",
                    GOA_RULE, "goa", input_label=VALUE, verified=False, note=GOA_NOTE + " " + STATE_NOTE),
    "goa_possession_s6": F(GOA, "Plaint for possession under s. 6, Specific Relief Act (Art. 2: half the scale)",
                           "Goa Court-Fees Act, 2024 (Goa Act 15 of 2024), Schedule I, Art. 2", "goa_half",
                           input_label=VALUE, verified=False, note=GOA_NOTE),
    "mh_arbitral_award": F(MH, "Petition to set aside an arbitral award (Arbitration Act, 1996) (Art. 3A: half the scale)",
                           "Maharashtra Court-fees Act, 1959, Schedule I, Art. 3A (inserted by Mah. 9 of 2010)", "mh_half",
                           input_label="Amount or value of the award sought to be set aside (Rs)"),
    # ---- Other tribunals (NGT r. 12 read from the 2011 notification; the rest not read from the official text: check)
    "ngt_no_comp": F(OTH, "NGT application or appeal, no compensation claimed",
                     "National Green Tribunal (Practice and Procedure) Rules, 2011, r. 12(2)", "fixed", 1000,
                     note="Read from the official notification GSR 296(E), 4 April 2011; the amendments on India Code (GSR 1473(E) of 2017, GSR 215(E) of 2023) change only rule 3."),
    "ngt_comp": F(OTH, "NGT application or appeal claiming compensation",
                  "National Green Tribunal (Practice and Procedure) Rules, 2011, r. 12(1)", "ngt",
                  input_label="Compensation claimed (Rs)",
                  note="No fee for a person below the poverty line or an indigent person (CPC) claiming compensation; where "
                       "several persons or an association file one application, 1% of the total compensation claimed. Read from the official notification GSR 296(E), 4 April 2011; the amendments on India Code (GSR 1473(E) of 2017, GSR 215(E) of 2023) change only rule 3."),
    "ngt_ma": F(OTH, "NGT miscellaneous application",
                "National Green Tribunal (Practices and Procedure) Rules, 2011, r. 12(2A) (inserted 2016)", "fixed", 500,
                verified=False, note="The 2016 amendment inserting r. 12(2A) is not on India Code and was not read: confirm with the Registry."),
    "cat_oa": F(OTH, "Original application to the Central Administrative Tribunal",
                "Central Administrative Tribunal (Procedure) Rules, 1987, r. 7", "fixed", 50,
                note="By crossed demand draft or crossed Indian Postal Order in favour of the Registrar of the Bench; the same Rs 50 "
                     "for a joint application or one by an association; the Tribunal may exempt an indigent applicant. Read from the official CAT (Procedure) Rules, 1987 (GSR 17(E)) and the amendments of 1991, 1994, 1996 and 2014 on India Code; the 1988 and Sept. 1991 amendments (GSR 1000(E), GSR 557(E)) were not available to check."),
    # ---- Tax tribunals (read from the Acts in the Bare Acts library)
    "itat_2025": F(TAX, "Income-tax appeal to the ITAT (Income-tax Act, 2025)", "Income-tax Act, 2025, s. 362(6)", "itat",
                   input_label="Total income as computed by the Assessing Officer (Rs)",
                   note="An appeal not related to total income: Rs 500 (s. 362(6)(d)). No fee for the Department's appeal "
                        "or for cross-objections (s. 362(7))."),
    "itat_2025_stay": F(TAX, "Stay of demand application to the ITAT (Income-tax Act, 2025)", "Income-tax Act, 2025, s. 362(8)",
                        "fixed", 500),
    "itat_appeal": F(TAX, "Income-tax appeal to the ITAT (Income-tax Act, 1961)", "Income-tax Act, 1961, s. 253(6)", "itat",
                     input_label="Total income as assessed (Rs)", verified=False,
                     note="For orders under the Income-tax Act, 2025 (in force from 1 April 2026), use the 2025 Act entry. "
                          "Stay applications and other appeals: Rs 500 (s. 253(6))."),
    "cestat_customs": F(TAX, "Customs appeal to the CESTAT", "Customs Act, 1962, s. 129A(6)", "cestat",
                        input_label="Duty and interest demanded and penalty levied in the order (Rs)",
                        note="No fee for the Department's appeal or for cross-objections (s. 129A(6) proviso). "
                             "Pre-deposit of 7.5% / 10% under s. 129E is separate."),
    "cestat_excise": F(TAX, "Central Excise appeal to the CESTAT", "Central Excise Act, 1944, s. 35B(6)", "cestat",
                       input_label="Duty and interest demanded and penalty levied in the order (Rs)",
                       note="No fee for the Department's appeal or for cross-objections (s. 35B(6) proviso). "
                            "Pre-deposit under s. 35F is separate."),
    "cestat_misc": F(TAX, "CESTAT application: rectification of mistake, restoration, or any other purpose in an appeal",
                     "Customs Act, 1962, s. 129A(7); Central Excise Act, 1944, s. 35B(7)", "fixed", 500,
                     note="No fee for an application by the Commissioner."),
}

# where each fee is paid: the calculator page picks the forum (or the State) first
TRIBUNAL_OF = {"consumer_complaint": "Consumer Commission", "drt_oa": "DRT", "drt_review": "DRT", "drt_ia": "DRT",
               "drat_appeal": "DRAT", "sarfaesi_borrower": "DRT", "sarfaesi_other": "DRT", "sarfaesi_misc": "DRT",
               "sarfaesi_appeal_borrower": "DRAT", "sarfaesi_appeal_other": "DRAT", "nclat_421": "NCLAT",
               "ngt_no_comp": "NGT", "ngt_comp": "NGT", "ngt_ma": "NGT", "cat_oa": "CAT"}
STATE_OF_GROUP = {GJ: "Gujarat", MH: "Maharashtra", HR: "Haryana", KA: "Karnataka", RJ: "Rajasthan", KL: "Kerala",
                  GOA: "Goa"}


def forum_of(kind: str) -> tuple[str, str | None, str | None]:
    """(court, tribunal, state) for a FEES entry."""
    g = FEES[kind]["group"]
    if g in STATE_OF_GROUP:
        return "DISTRICT", None, STATE_OF_GROUP[g]
    if kind in TRIBUNAL_OF:
        return "TRIBUNAL", TRIBUNAL_OF[kind], None
    if g in (IBC, NCL):
        return "TRIBUNAL", "NCLT", None
    if g == TAX:
        return "TRIBUNAL", "ITAT" if kind.startswith("itat") else "CESTAT", None
    return "TRIBUNAL", None, None


CONSUMER_SLABS = [(5 * LAKH, 0), (10 * LAKH, 200), (20 * LAKH, 400), (50 * LAKH, 1000), (100 * LAKH, 2000),
                  (200 * LAKH, 2500), (400 * LAKH, 3000), (600 * LAKH, 4000), (800 * LAKH, 5000), (1000 * LAKH, 6000)]


def lakhs(x: float) -> int:
    """Lakhs, a part of a lakh counted as one."""
    return math.ceil(x / LAKH - 1e-9)


def _rs(n: float) -> str:
    return f"Rs {n:,.0f}"


def calc_consumer(v: float) -> tuple[int, list[str]]:
    for upto, fee in CONSUMER_SLABS:
        if v <= upto:
            return fee, [f"Consideration {_rs(v)} is up to {_rs(upto)} → fee {_rs(fee)}."]
    return 7500, [f"Consideration {_rs(v)} is above Rs 10 crore → fee Rs 7,500."]


def calc_drt_oa(d: float) -> tuple[int, list[str]]:
    if d <= 10 * LAKH:
        return 12000, [f"Debt {_rs(d)} is up to Rs 10 lakh → Rs 12,000."]
    extra = lakhs(d - 10 * LAKH)
    fee = min(12000 + 1000 * extra, 150000)
    steps = [f"Debt above Rs 10 lakh by {_rs(d - 10 * LAKH)} = {extra} lakh(s) → Rs 12,000 + {extra} × Rs 1,000 = "
             f"{_rs(12000 + 1000 * extra)}."]
    if fee == 150000:
        steps.append("Capped at the maximum of Rs 1,50,000.")
    return fee, steps


def calc_drat(d: float) -> tuple[int, list[str]]:
    fee = 12000 if d < 10 * LAKH else 20000 if d < 30 * LAKH else 30000
    band = "less than Rs 10 lakh" if d < 10 * LAKH else "Rs 10 lakh or more but less than Rs 30 lakh" if d < 30 * LAKH \
        else "Rs 30 lakh or more"
    return fee, [f"Debt {_rs(d)} is {band} → {_rs(fee)}."]


def calc_sie_borrower(d: float) -> tuple[int, list[str]]:
    if d < 10 * LAKH:
        n = lakhs(d)
        return 500 * n, [f"Debt {_rs(d)} is under Rs 10 lakh: Rs 500 for every lakh or part → {n} × Rs 500 = {_rs(500 * n)}."]
    n = lakhs(d - 10 * LAKH)
    fee = min(5000 + 250 * n, 100000)
    steps = [f"Debt Rs 10 lakh or more: Rs 5,000 + Rs 250 for every lakh or part above Rs 10 lakh ({n}) = "
             f"{_rs(5000 + 250 * n)}."]
    if fee == 100000:
        steps.append("Capped at the maximum of Rs 1,00,000.")
    return fee, steps


def calc_sie_other(d: float) -> tuple[int, list[str]]:
    if d < 10 * LAKH:
        n = lakhs(d)
        return 125 * n, [f"Debt {_rs(d)} is under Rs 10 lakh: Rs 125 for every lakh or part → {n} × Rs 125 = {_rs(125 * n)}."]
    n = lakhs(d - 10 * LAKH)
    fee = min(1250 + 125 * n, 50000)
    steps = [f"Debt Rs 10 lakh or more: Rs 1,250 + Rs 125 for every lakh or part above Rs 10 lakh ({n}) = "
             f"{_rs(1250 + 125 * n)}."]
    if fee == 50000:
        steps.append("Capped at the maximum of Rs 50,000.")
    return fee, steps


def calc_half(paid: float) -> tuple[int, list[str]]:
    fee = math.ceil(paid / 2)
    return fee, [f"50% of the fee paid ({_rs(paid)}) = {_rs(fee)}."]


def calc_ngt(c: float) -> tuple[int, list[str]]:
    fee = max(1000, math.ceil(c / 100))
    return fee, [f"1% of the compensation claimed ({_rs(c)}) = {_rs(c / 100)}; minimum Rs 1,000 → {_rs(fee)}."]


def calc_cestat(d: float) -> tuple[int, list[str]]:
    fee = 1000 if d <= 5 * LAKH else 5000 if d <= 50 * LAKH else 10000
    band = "Rs 5 lakh or less" if d <= 5 * LAKH else "above Rs 5 lakh, up to Rs 50 lakh" if d <= 50 * LAKH else "above Rs 50 lakh"
    return fee, [f"Duty, interest and penalty {_rs(d)} is {band} → {_rs(fee)}."]


def calc_itat(i: float) -> tuple[int, list[str]]:
    if i <= LAKH:
        return 500, [f"Assessed income {_rs(i)} is up to Rs 1 lakh → Rs 500."]
    if i <= 2 * LAKH:
        return 1500, [f"Assessed income {_rs(i)} is above Rs 1 lakh and up to Rs 2 lakh → Rs 1,500."]
    fee = min(math.ceil(i / 100), 10000)
    return fee, [f"Assessed income above Rs 2 lakh: 1% = {_rs(i / 100)}, maximum Rs 10,000 → {_rs(fee)}."]


# State ad valorem scales: fee up to the first limit, then (up to, per, fee) bands, and the maximum
SCALES = {
    "gj": {"name": "Gujarat", "first": (100, 20), "max": 75000,
           "bands": [(1000, 10, 2), (10000, 100, 20), (LAKH, 1000, 120), (None, 10000, 200)]},
    "mh": {"name": "Maharashtra", "first": (1000, 200), "max": 300000,
           "bands": [(5000, 100, 12), (10000, 100, 15), (20000, 500, 75), (30000, 1000, 100), (50000, 2000, 100),
                     (LAKH, 5000, 150), (11 * LAKH, 10000, 200), (None, LAKH, 1200)]},
    # Goa Act 15 of 2024: the same scale as Maharashtra's, maximum Rs 3 lakh
    "goa": {"name": "Goa", "first": (1000, 200), "max": 300000,
            "bands": [(5000, 100, 12), (10000, 100, 15), (20000, 500, 75), (30000, 1000, 100), (50000, 2000, 100),
                      (LAKH, 5000, 150), (11 * LAKH, 10000, 200), (None, LAKH, 1200)]},
    # Kerala (Act 2 of 2003): Rs 4 up to Rs 100, then per Rs 100 or part; no maximum
    "kl": {"name": "Kerala", "first": (100, 4), "max": None,
           "bands": [(15000, 100, 4), (50000, 100, 8), (10 * LAKH, 100, 10), (100 * LAKH, 100, 8), (None, 100, 1)]},
}

# Karnataka (Act 2 of 1993) and Rajasthan (Finance Act, 2007): (above, up to, base fee, per cent of the amount above
# "above"). The two are the same up to Rs 40 lakh. Every base equals the band below it at its top: checked.
KA_PCT = [(0, 15000, 0, 2.5), (15000, 75000, 375, 7.5), (75000, 2.5 * LAKH, 4875, 7), (2.5 * LAKH, 5 * LAKH, 17125, 6.5),
          (5 * LAKH, 7.5 * LAKH, 33375, 6), (7.5 * LAKH, 10 * LAKH, 48375, 5.5), (10 * LAKH, 15 * LAKH, 62125, 5),
          (15 * LAKH, 20 * LAKH, 87125, 4.5), (20 * LAKH, 25 * LAKH, 109625, 4), (25 * LAKH, 30 * LAKH, 129625, 3.5),
          (30 * LAKH, 40 * LAKH, 147125, 3)]
PCT_BANDS = {
    "ka": KA_PCT + [(40 * LAKH, 50 * LAKH, 177125, 2.5), (50 * LAKH, 60 * LAKH, 202125, 2), (60 * LAKH, 70 * LAKH, 222125, 1.5),
                    (70 * LAKH, 80 * LAKH, 237125, 1), (80 * LAKH, None, 247125, 0.5)],
    "rj": KA_PCT + [(40 * LAKH, 100 * LAKH, 177125, 2.5), (100 * LAKH, 150 * LAKH, 327125, 2),
                    (150 * LAKH, 200 * LAKH, 427125, 1.5), (200 * LAKH, 300 * LAKH, 502125, 1), (300 * LAKH, None, 602125, 0.5)],
}


def pct_fee(key: str, v: float) -> tuple[int, list[str]]:
    for lo, hi, base, pct in PCT_BANDS[key]:
        if hi is None or v <= hi:  # "does not exceed": the top of a band belongs to it
            fee = math.ceil(base + (v - lo) * pct / 100 - 1e-9)
            top = "and above" if hi is None else f"to {_rs(hi)}"
            return fee, [f"{_rs(lo)} {top}: {_rs(base)} + {pct:g}% of {_rs(v - lo)} = {_rs(fee)} (no maximum).",
                         "Rounded up to the next rupee."]
    raise ValueError("unreachable")


def calc_pct1(v: float) -> tuple[int, list[str]]:
    fee = math.ceil(v / 100 - 1e-9)
    return fee, [f"1% of {_rs(v)} = {_rs(fee)}."]


def scale_fee(key: str, v: float) -> tuple[int, list[str]]:
    sc = SCALES[key]
    first, fee = sc["first"]
    steps = [f"Up to {_rs(first)}: {_rs(fee)}."]
    lo = first
    for upto, per, rate in sc["bands"]:
        if v <= lo:
            break
        top = v if upto is None else min(v, upto)
        n = math.ceil((top - lo) / per - 1e-9)
        fee += n * rate
        steps.append(f"{_rs(lo)} to {_rs(top)}: {n} × {_rs(rate)} (for every {_rs(per)} or part) = {_rs(n * rate)}.")
        if upto is None:
            break
        lo = upto
    if sc["max"] is None:
        steps.append(f"Total: {_rs(fee)} (no maximum).")
    elif fee > sc["max"]:
        steps.append(f"Total {_rs(fee)} is above the maximum: {_rs(sc['max'])}.")
        fee = sc["max"]
    else:
        steps.append(f"Total: {_rs(fee)} (maximum {_rs(sc['max'])}).")
    return fee, steps


# Haryana (Act 16 of 2009): (above, up to, base fee, per cent of the amount above "above"). Bases as printed: the
# printed Rs 1,38,000 at Rs 30 lakh is Rs 800 below what the lower bands add up to, and the next base (Rs 1,76,300)
# continues from the higher figure. The Rs 60-75 lakh band is not in the published chart: it is the 0.5% that joins
# Rs 1,98,800 at Rs 60 lakh to the Rs 2,06,300 the Act states at Rs 75 lakh.
HR_BANDS = [(0, 15000, 0, 2.5), (15000, 27000, 375, 3.5), (27000, 39000, 795, 4.5), (39000, 51000, 1335, 5.5),
            (51000, 63000, 1995, 6.5), (63000, 75000, 2775, 7.5), (75000, 5 * LAKH, 3675, 6.5),
            (5 * LAKH, 10 * LAKH, 31300, 5.5), (10 * LAKH, 20 * LAKH, 58800, 4.5), (20 * LAKH, 30 * LAKH, 103800, 3.5),
            (30 * LAKH, 45 * LAKH, 138000, 2.5), (45 * LAKH, 60 * LAKH, 176300, 1.5), (60 * LAKH, 75 * LAKH, 198800, 0.5)]


def calc_hr(v: float) -> tuple[int, list[str]]:
    if v > 75 * LAKH:
        parts = math.ceil((v - 75 * LAKH) / 500 - 1e-9)
        fee = 206300 + 25 * parts
        return fee, [f"Above Rs 75 lakh: Rs 2,06,300 + Rs 25 for each Rs 500 or part above Rs 75 lakh ({parts}) = {_rs(fee)}.",
                     "Check: as printed in the Act on India Code, this is 5% above Rs 75 lakh after a 0.5% band below it. "
                     "Confirm the figure with the Registry before filing."]
    for lo, hi, base, pct in HR_BANDS:
        # exactly Rs 30 lakh takes the printed Rs 1,38,000 of the next band, as the chart gives it, not the bands' sum
        if v < hi or (v == hi and hi != 30 * LAKH):
            fee = math.ceil(base + (v - lo) * pct / 100 - 1e-9)
            steps = [f"{_rs(lo)} to {_rs(hi)}: {_rs(base)} + {pct}% of {_rs(v - lo)} = {_rs(fee)}."]
            if lo == 30 * LAKH:
                steps.append("The Act prints Rs 1,38,000 as the base here, Rs 800 less than the bands below add up to. "
                             "The printed figure is used.")
            if lo == 60 * LAKH:
                steps.append("This band is not in the published chart: 0.5%, which joins the chart at Rs 60 lakh to the "
                             "Rs 2,06,300 the Act states at Rs 75 lakh. Check with the Registry.")
            return fee, steps
    raise ValueError("unreachable")


def half_scale(key: str):
    def calc(v: float) -> tuple[int, list[str]]:
        full, steps = scale_fee(key, v)
        half = math.ceil(full / 2)
        return half, steps + [f"Half of {_rs(full)} = {_rs(half)}."]
    return calc


CALCS = {"gj": lambda v: scale_fee("gj", v), "mh": lambda v: scale_fee("mh", v), "gj_half": half_scale("gj"),
         "mh_half": half_scale("mh"), "hr": calc_hr, "goa": lambda v: scale_fee("goa", v), "goa_half": half_scale("goa"),
         "kl": lambda v: scale_fee("kl", v), "ka": lambda v: pct_fee("ka", v), "rj": lambda v: pct_fee("rj", v),
         "pct1": calc_pct1, "consumer": calc_consumer, "drt_oa": calc_drt_oa, "drat": calc_drat, "sie_borrower": calc_sie_borrower,
         "sie_other": calc_sie_other, "half": calc_half, "ngt": calc_ngt, "itat": calc_itat, "cestat": calc_cestat}


def calculate(kind: str, amount: float | None = None) -> dict:
    f = FEES.get(kind)
    if not f:
        raise ValueError(f"Unknown fee type: {kind}")
    if f["calc"] == "fixed":
        fee, steps = f["amount"], [f"Fixed fee: {_rs(f['amount'])}."]
    else:
        if amount is None or amount < 0:
            raise ValueError(f"Enter the {f['input'].split(' (')[0].lower()}.")
        fee, steps = CALCS[f["calc"]](float(amount))
    warnings = [] if f["verified"] else ["This figure was not read from the official text when it was added: check the "
                                         "current rule or the Registry before filing."]
    if f["note"]:
        warnings.append(f["note"])
    return {"kind": kind, "label": f["label"], "group": f["group"], "fee": fee, "basis": f["basis"], "steps": steps,
            "verified": f["verified"], "warnings": warnings}
