"""Pre-deposit before an appeal is heard - pure arithmetic, zero tokens.

Each rule was read from the section's text in the Bare Acts library (India Code) when it was added, and names that
section. "verified" is False where the library text is known to be behind a later amendment (the GST penalty-only
provisos of the Finance Act, 2025): those results carry a warning to check before filing.

Amounts are rounded up to the next rupee: a deposit a rupee short can be refused.
"""

import math

CRORE = 10_000_000

GST, CUS, DEBT, CON, OTH = ("GST", "Customs and Central Excise", "Debts: SARFAESI and RDB Act", "Consumer Commissions",
                            "Other laws")

TAX = ("tax", "Tax in dispute, after the admitted part (Rs)")
PEN = ("penalty", "Penalty in dispute (Rs)")
DUTY = ("duty", "Duty in dispute (Rs)")
ORDERED = ("amount", "Amount the order requires you to pay (Rs)")

GST_SPLIT = ("Work out CGST and SGST separately: each Act has the same rule and its own maximum. For IGST, s. 20 of the "
             "IGST Act sets the maximum: check it.")
GST_ADMITTED = "Pay in full, as well, any tax, interest, fine, fee and penalty you admit (clause (a))."
FA2025 = ("Inserted by the Finance Act, 2025 with effect from 01.10.2025; the India Code text in the library does not yet "
          "show it. The Delhi High Court (Gaurav Jain v. Joint Commissioner (Appeals-II), 2026) held it does not apply to "
          "appeals from proceedings begun before 01.10.2025. Check the current text and the date the proceedings began.")
CENVAT_NOTE = ("Whether a deposit already made at the first appeal counts toward this one is settled by Board circulars, "
               "not by the section: check before filing.")


def R(group: str, label: str, basis: str, calc: str, inputs: list[tuple[str, str]], verified: bool = True,
      note: str = "", **kw) -> dict:
    return {"group": group, "label": label, "basis": basis, "calc": calc, "inputs": inputs, "verified": verified,
            "note": note, **kw}


RULES: dict[str, dict] = {
    "gst_107": R(GST, "GST appeal to the Appellate Authority: tax in dispute",
                 "Central Goods and Services Tax Act, 2017, s. 107(6)", "pct_cap", [TAX], pct=10, cap=20 * CRORE,
                 note=GST_SPLIT, admitted=GST_ADMITTED),
    "gst_112": R(GST, "GST appeal to the GSTAT: tax in dispute",
                 "Central Goods and Services Tax Act, 2017, s. 112(8)", "pct_cap", [TAX], pct=10, cap=20 * CRORE,
                 note=GST_SPLIT, admitted="This is in addition to the amount paid under s. 107(6) for the first appeal. "
                 + GST_ADMITTED),
    "gst_penalty_107": R(GST, "GST appeal to the Appellate Authority: penalty only, no tax demanded",
                         "Central Goods and Services Tax Act, 2017, s. 107(6), proviso", "pct_cap", [PEN], pct=10,
                         verified=False, note=FA2025),
    "gst_penalty_112": R(GST, "GST appeal to the GSTAT: penalty only, no tax demanded",
                         "Central Goods and Services Tax Act, 2017, s. 112(8), proviso", "pct_cap", [PEN], pct=10,
                         verified=False, note=FA2025 + " This is in addition to the amount paid for the first appeal."),
    "gst_129": R(GST, "GST appeal against a detention / seizure order (s. 129(3))",
                 "Central Goods and Services Tax Act, 2017, s. 107(6), proviso", "pct_cap", [PEN], pct=10,
                 verified=False, note="10 per cent from 01.10.2025 (Finance Act, 2025); the earlier proviso, still in "
                 "the library's text, asked for 25 per cent. " + FA2025),
    "cus_128": R(CUS, "Customs: appeal to the Commissioner (Appeals) (s. 128)", "Customs Act, 1962, s. 129E(i)",
                 "duty_or_penalty", [DUTY, PEN], pct=7.5, cap=10 * CRORE),
    "cus_129a_a": R(CUS, "Customs: appeal to the CESTAT against a Commissioner's order (s. 129A(1)(a))",
                    "Customs Act, 1962, s. 129E(ii)", "duty_or_penalty", [DUTY, PEN], pct=7.5, cap=10 * CRORE),
    "cus_129a_b": R(CUS, "Customs: appeal to the CESTAT against a Commissioner (Appeals) order (s. 129A(1)(b))",
                    "Customs Act, 1962, s. 129E(iii)", "duty_or_penalty", [DUTY, PEN], pct=10, cap=10 * CRORE,
                    note=CENVAT_NOTE),
    "cex_35": R(CUS, "Central Excise: appeal to the Commissioner (Appeals) (s. 35)", "Central Excise Act, 1944, s. 35F(i)",
                "duty_or_penalty", [DUTY, PEN], pct=7.5, cap=10 * CRORE),
    "cex_35b_a": R(CUS, "Central Excise: appeal to the CESTAT against a Commissioner's order (s. 35B(1)(a))",
                   "Central Excise Act, 1944, s. 35F(ii)", "duty_or_penalty", [DUTY, PEN], pct=7.5, cap=10 * CRORE),
    "cex_35b_b": R(CUS, "Central Excise: appeal to the CESTAT against a Commissioner (Appeals) order (s. 35B(1)(b))",
                   "Central Excise Act, 1944, s. 35F(iii)", "duty_or_penalty", [DUTY, PEN], pct=10, cap=10 * CRORE,
                   note=CENVAT_NOTE),
    "sarfaesi_18": R(DEBT, "SARFAESI appeal to the DRAT by the borrower (s. 18)",
                     "Securitisation and Reconstruction of Financial Assets and Enforcement of Security Interest Act, "
                     "2002, s. 18(1)", "debt_lesser",
                     [("claimed", "Debt claimed by the secured creditor (Rs)"), ("determined", "Debt determined by the DRT (Rs, if any)")],
                     pct=50, floor=25, note="Applies to an appeal by the borrower."),
    "rdb_21": R(DEBT, "Recovery of Debts Act: appeal to the DRAT by the debtor (s. 21)",
                "Recovery of Debts and Bankruptcy Act, 1993, s. 21", "pct_cap",
                [("amount", "Debt determined by the DRT under s. 19 (Rs)")], pct=50, floor=25),
    "con_41": R(CON, "Consumer appeal to the State Commission (s. 41)", "Consumer Protection Act, 2019, s. 41",
                "pct_cap", [ORDERED], pct=50, note="Only for an appellant who has to pay an amount under the order."),
    "con_51": R(CON, "Consumer appeal to the National Commission (s. 51)", "Consumer Protection Act, 2019, s. 51(1)",
                "pct_cap", [ORDERED], pct=50, note="Only for an appellant who has to pay an amount under the order."),
    "con_67": R(CON, "Consumer appeal to the Supreme Court (s. 67)", "Consumer Protection Act, 2019, s. 67",
                "pct_cap", [ORDERED], pct=50, note="Only for an appellant who has to pay an amount under the order."),
    "msmed_19": R(OTH, "Setting aside an MSME Facilitation Council award (MSMED Act s. 19)",
                  "Micro, Small and Medium Enterprises Development Act, 2006, s. 19", "pct_cap",
                  [("amount", "Amount under the award, decree or order (Rs)")], pct=75,
                  note="Not for a supplier. The court decides how the deposit is made and may release part of it to "
                  "the supplier."),
    "rera_43": R(OTH, "RERA appeal to the Appellate Tribunal by a promoter (s. 43(5))",
                 "Real Estate (Regulation and Development) Act, 2016, s. 43(5)", "rera",
                 [PEN, ("allottee", "Total amount to be paid to the allottee, with interest and compensation (Rs)")],
                 pct=30, note="At least 30 per cent of the penalty: the Tribunal may fix a higher percentage. "
                 "Deposit before the appeal is heard."),
    "ni_148": R(OTH, "Cheque bounce: appeal against conviction (NI Act s. 148)", "Negotiable Instruments Act, 1881, s. 148(1)",
                "pct_cap", [("amount", "Fine or compensation awarded by the trial court (Rs)")], pct=20,
                note="The appellate court may order this deposit (it is not automatic); 20 per cent is the minimum it can "
                "order. Deposit within 60 days of the order, extendable by up to 30 days. It is in addition to any "
                "interim compensation under s. 143A."),
}


def _rs(n: float) -> str:
    """Indian grouping: Rs 60,00,000."""
    d = f"{round(n):d}"
    head, tail = d[:-3], d[-3:]
    while len(head) > 2:
        tail, head = head[-2:] + "," + tail, head[:-2]
    return "Rs " + (head + "," + tail if head else tail)


def _pct(v: float, p: float) -> int:
    return math.ceil(v * p / 100 - 1e-9)


def calculate(kind: str, values: dict[str, float]) -> dict:
    r = RULES.get(kind)
    if not r:
        raise ValueError(f"Unknown pre-deposit type: {kind}")
    v = {k: float(values.get(k) or 0) for k, _ in r["inputs"]}
    if any(x < 0 for x in v.values()):
        raise ValueError("Amounts cannot be negative.")
    p, steps, minimum = r["pct"], [], None

    if r["calc"] == "duty_or_penalty":
        base, what = (v["duty"], "duty in dispute") if v["duty"] > 0 else (v["penalty"], "penalty in dispute (no duty in dispute)")
        if base <= 0:
            raise ValueError("Enter the duty in dispute, or the penalty if only the penalty is in dispute.")
    elif r["calc"] == "debt_lesser":
        given = [x for x in (v["claimed"], v["determined"]) if x > 0]
        if not given:
            raise ValueError("Enter the debt claimed by the secured creditor or determined by the DRT.")
        base, what = min(given), ("debt (the lesser of the amount claimed and the amount determined)" if len(given) == 2 else "debt")
    elif r["calc"] == "rera":
        if v["penalty"] <= 0 and v["allottee"] <= 0:
            raise ValueError("Enter the penalty, the amount to be paid to the allottee, or both.")
        dep = _pct(v["penalty"], p) + math.ceil(v["allottee"])
        if v["penalty"] > 0:
            steps.append(f"{p:g}% of the penalty {_rs(v['penalty'])} = {_rs(_pct(v['penalty'], p))}.")
        if v["allottee"] > 0:
            steps.append(f"Total amount to be paid to the allottee: {_rs(v['allottee'])}.")
        if v["penalty"] > 0 and v["allottee"] > 0:
            steps.append(f"Both are in the order, so both are deposited: {_rs(dep)}.")
        return _out(kind, r, dep, steps, None)
    else:
        key = r["inputs"][0][0]
        base, what = v[key], r["inputs"][0][1].split(" (")[0].lower()
        if base <= 0:
            raise ValueError(f"Enter the {what}.")

    dep = _pct(base, p)
    steps.append(f"{p:g}% of the {what} {_rs(base)} = {_rs(dep)}.")
    if r.get("cap") and dep > r["cap"]:
        dep = r["cap"]
        steps.append(f"The section caps the deposit at {_rs(r['cap'])}.")
    if r.get("floor"):
        minimum = _pct(base, r["floor"])
        steps.append(f"The Appellate Tribunal may, for reasons in writing, reduce it, but not below {r['floor']}%: {_rs(minimum)}.")
    if r.get("admitted"):
        steps.append(r["admitted"])
    return _out(kind, r, dep, steps, minimum)


def _out(kind: str, r: dict, dep: int, steps: list[str], minimum: int | None) -> dict:
    warnings = [] if r["verified"] else ["The library's text of this section is behind a later amendment: check the "
                                         "current text before filing."]
    if r["note"]:
        warnings.append(r["note"])
    return {"kind": kind, "label": r["label"], "group": r["group"], "deposit": dep, "minimum": minimum,
            "basis": r["basis"], "steps": steps, "verified": r["verified"], "warnings": warnings}
