"""What to file with each kind of matter: a checklist for the filing counter, by court and case type.

Each item says where the requirement comes from:
  law       - a provision, with (code, number) in the Bare Acts library (checked against its text when written)
  judgment  - a Supreme Court judgment
  practice  - court rules or practice that differ between courts: shown with "check your court's rules"
Nothing here is guessed: what is not in the statute is marked practice. Draft links are Drafting Assistant
formats (format id, forum), shown only if the format is listed.
"""

LAW, JUDGMENT, PRACTICE = "law", "judgment", "practice"
D, H, S, T = "DISTRICT", "HC", "SC", "TRIBUNAL"


def _i(text: str, basis: str, kind: str = LAW, ref: tuple[str, str] | None = None, draft: tuple[str, str] | None = None,
       calc: str | None = None, when: str | None = None) -> dict:
    return {"text": text, "basis": basis, "kind": kind, "ref": ref, "draft": draft, "calc": calc, "when": when}


VAKALAT_CIVIL = _i("Vakalatnama signed by the client and accepted by the advocate, filed in court", "CPC, Order III Rule 4",
                   ref=("CPCO", "O3R4"))
VAKALAT_CRIMINAL = _i("Vakalatnama / memo of appearance for the accused or complainant", "Court rules", PRACTICE)
COURT_FEE = _i("Court fee as per the State Court-fees Act", "State Court-fees Act", PRACTICE, calc="fee")
VERIFY = _i("Verification at the foot, para by para (own knowledge / information and belief), signed with date and place",
            "CPC, Order VI Rule 15(1)-(3)", ref=("CPCO", "O6R15"))
AFFIDAVIT = _i("Affidavit in support of the pleading", "CPC, Order VI Rule 15(4)", ref=("CPCO", "O6R15"), draft=("affidavit_support", D))
LIMITATION = _i("Filed within limitation, or an application for condonation of delay", "Limitation Act, 1963", PRACTICE,
                calc="limitation", draft=("condonation_5", D))
FIR_COPY = _i("Copy of the FIR (and remand / arrest papers, if any)", "Court practice", PRACTICE)
EARLIER_BAIL = _i("Disclose every earlier bail application in the case and its result; attach copies of earlier orders",
                  "High Court rules and practice", PRACTICE)

PLAINT = [
    _i("Plaint with the particulars of Order VII Rule 1: parties, cause of action and when it arose, jurisdiction, relief",
       "CPC, Order VII Rule 1", ref=("CPCO", "O7R1"), draft=("plaint", D)),
    _i("Statement of the value of the suit for jurisdiction and court fee", "CPC, Order VII Rule 1(i)", ref=("CPCO", "O7R1"), calc="fee"),
    VERIFY, AFFIDAVIT,
    _i("List of documents relied on, with the documents and a copy of each, filed with the plaint",
       "CPC, Order VII Rule 14", ref=("CPCO", "O7R14")),
    COURT_FEE,
    _i("Copies of the plaint for each defendant and the process fee (when the court orders service)", "CPC, Order VII Rule 9",
       ref=("CPCO", "O7R9")),
    VAKALAT_CIVIL,
    _i("Two months' notice before suing the Government or a public officer for an official act", "CPC, s. 80",
       ref=("CPC", "80"), draft=("notice_80_cpc", D), when="suit against the Government"),
]

COMMERCIAL = PLAINT[:3] + [
    _i("Statement of truth: every pleading in a commercial dispute verified by affidavit in the prescribed form",
       "CPC, Order VI Rule 15A", ref=("CPCO", "O6R15A"), draft=("commercial_plaint", D)),
    _i("Pre-institution mediation exhausted, unless urgent interim relief is sought", "Commercial Courts Act, 2015, s. 12A",
       ref=("COMCA", "12A"), draft=("med_12a", D)),
] + PLAINT[4:-1]

CIVIL_APPEAL = [
    _i("Memorandum of appeal signed by the appellant or the advocate, with a copy of the judgment", "CPC, Order XLI Rule 1(1)",
       ref=("CPCO", "O41R1"), draft=("first_appeal_96", D)),
    _i("Grounds set out concisely, under distinct heads, numbered consecutively", "CPC, Order XLI Rule 1(2)", ref=("CPCO", "O41R1")),
    _i("Appeal against a money decree: deposit the disputed amount or furnish security as the court allows",
       "CPC, Order XLI Rule 1(3)", ref=("CPCO", "O41R1"), when="money decree"),
    _i("Certified copy of the decree, if the court's rules still ask for it", "Court rules", PRACTICE),
    LIMITATION, COURT_FEE, VAKALAT_CIVIL,
]

CHECKLISTS: dict[tuple[str, str], list[dict]] = {
    (D, "Civil Suit (O.S.)"): PLAINT,
    (D, "Rent / Eviction"): PLAINT + [_i("Grounds and procedure under the State rent control Act", "State rent control Act", PRACTICE)],
    (D, "Commercial Suit"): COMMERCIAL,
    (D, "Bail Application"): [
        _i("Bail application (Magistrate: s. 480; Court of Session: s. 483)", "BNSS, 2023, ss. 480, 483", ref=("BNSS", "483"),
           draft=("bail_regular", D)),
        FIR_COPY, EARLIER_BAIL,
        _i("Affidavit in support, where the court's rules require it", "Court rules", PRACTICE),
        VAKALAT_CRIMINAL,
    ],
    (D, "Anticipatory Bail"): [
        _i("Application to the Court of Session (or the High Court) for a direction of bail in the event of arrest",
           "BNSS, 2023, s. 482", ref=("BNSS", "482"), draft=("bail_anticipatory", D)),
        _i("Copy of the FIR, if one has been registered", "Court practice", PRACTICE),
        EARLIER_BAIL, VAKALAT_CRIMINAL,
    ],
    (D, "Complaint u/s 138 NI Act"): [
        _i("Complaint in writing by the payee or holder in due course", "Negotiable Instruments Act, 1881, s. 142(1)(a)",
           ref=("NIA", "142"), draft=("ni_138", D)),
        _i("Filed within one month of the cause of action (after the 15 days given in the notice run out)",
           "Negotiable Instruments Act, 1881, s. 142(1)(b)", ref=("NIA", "142")),
        _i("Original cheque and the bank's return memo", "Negotiable Instruments Act, 1881, s. 138", ref=("NIA", "138")),
        _i("Copy of the demand notice with proof of dispatch and delivery", "Negotiable Instruments Act, 1881, s. 138 proviso",
           ref=("NIA", "138"), draft=("ni138_demand_notice", D)),
        _i("Complainant's evidence on affidavit", "Negotiable Instruments Act, 1881, s. 145", ref=("NIA", "145"),
           draft=("evidence_affidavit_o18r4", D)),
        COURT_FEE, VAKALAT_CRIMINAL,
    ],
    (D, "Maintenance"): [
        _i("Petition for maintenance", "BNSS, 2023, s. 144", ref=("BNSS", "144"), draft=("maintenance_144", D)),
        _i("Affidavit of assets and liabilities in the form laid down by the Supreme Court",
           "Rajnesh v. Neha, (2021) 2 SCC 324", JUDGMENT),
        VAKALAT_CRIMINAL,
    ],
    (D, "DV Act Application"): [
        _i("Application to the Magistrate", "Protection of Women from Domestic Violence Act, 2005, s. 12", ref=("PWDVA", "12"),
           draft=("dv_12", D)),
        _i("Domestic incident report, if one has been made", "Protection of Women from Domestic Violence Act, 2005", PRACTICE),
        VAKALAT_CRIMINAL,
    ],
    (D, "Matrimonial (HMA)"): [
        _i("Petition to the district court (mutual consent: by both parties together, living apart one year or more)",
           "Hindu Marriage Act, 1955, s. 13B(1)", ref=("HMA", "13B"), draft=("divorce_hma_13", D)),
        _i("Proof of marriage (certificate, invitation card or photographs)", "Court practice", PRACTICE),
        _i("Affidavit of assets and liabilities where maintenance is claimed", "Rajnesh v. Neha, (2021) 2 SCC 324", JUDGMENT),
        VERIFY, VAKALAT_CIVIL,
    ],
    (D, "MACT Claim"): [
        _i("Claim petition to the Claims Tribunal", "Motor Vehicles Act, 1988, s. 166", ref=("MVA", "166"), draft=("mact_166", T)),
        _i("FIR, insurance policy, driving licence and registration certificate copies; medical / death and income papers",
           "Court practice", PRACTICE),
        VAKALAT_CIVIL,
    ],
    (D, "Execution"): [
        _i("Execution application in writing, signed and verified, with the particulars in tabular form",
           "CPC, Order XXI Rule 11(2)", ref=("CPCO", "O21R11"), draft=("execution", D)),
        _i("Certified copy of the decree, if the court asks for it", "CPC, Order XXI Rule 11(3)", ref=("CPCO", "O21R11")),
        COURT_FEE, VAKALAT_CIVIL,
    ],
    (D, "Civil Appeal"): CIVIL_APPEAL,
    (D, "Criminal Appeal"): [
        _i("Memorandum of appeal with a certified copy of the judgment and order appealed against", "BNSS, 2023, s. 415",
           ref=("BNSS", "415"), draft=("crl_appeal_415", D)),
        LIMITATION, VAKALAT_CRIMINAL,
    ],
    (D, "Criminal Revision"): [
        _i("Revision petition with a certified copy of the order", "BNSS, 2023, s. 438", ref=("BNSS", "438"), draft=("crl_revision", D)),
        LIMITATION, VAKALAT_CRIMINAL,
    ],
    (D, "Succession / Probate"): [
        _i("Petition with the will (probate) or the particulars of the deceased and heirs (succession certificate)",
           "Indian Succession Act, 1925", PRACTICE, draft=("succession_cert_372", D)),
        _i("Death certificate and proof of relationship", "Court practice", PRACTICE),
        COURT_FEE, VERIFY, VAKALAT_CIVIL,
    ],
    (D, "Arbitration (S. 34)"): [
        _i("Petition to set aside the award, within three months of receiving it (extendable by 30 days for sufficient cause)",
           "Arbitration and Conciliation Act, 1996, s. 34(3)", ref=("ARBA", "34"), draft=("arb_34", D)),
        _i("Copy of the award and the arbitration agreement", "Court practice", PRACTICE),
        COURT_FEE, VAKALAT_CIVIL,
    ],
    (D, "Consumer Complaint"): [
        _i("Complaint to the District Commission", "Consumer Protection Act, 2019, s. 35", ref=("CPA", "35"),
           draft=("consumer_complaint", T)),
        _i("Fee as prescribed for the value of the goods or services", "Consumer Protection (Consumer Commission Procedure) Rules",
           PRACTICE),
        _i("Copies of the bill, receipts and correspondence", "Practice", PRACTICE),
    ],
    # ---- High Court
    (H, "Writ Petition (Civil)"): [
        _i("Writ petition under Article 226", "Constitution of India, Art. 226", ref=("COI", "226"), draft=("writ_226", H)),
        _i("Supporting affidavit of the petitioner", "High Court rules", PRACTICE),
        _i("Copy of the impugned order or action as an annexure", "High Court rules", PRACTICE),
        _i("Synopsis and list of dates; memo of parties", "High Court rules (most High Courts)", PRACTICE),
        COURT_FEE, VAKALAT_CIVIL,
    ],
    (H, "Bail Application"): [
        _i("Bail application to the High Court", "BNSS, 2023, s. 483", ref=("BNSS", "483"), draft=("hc_bail_483", H)),
        _i("Copy of the Sessions Court's order refusing bail", "High Court practice", PRACTICE),
        FIR_COPY, EARLIER_BAIL, VAKALAT_CRIMINAL,
    ],
    (H, "Anticipatory Bail"): [
        _i("Application for a direction of bail in the event of arrest", "BNSS, 2023, s. 482", ref=("BNSS", "482"),
           draft=("hc_anticipatory_482", H)),
        _i("Copy of the Sessions Court's order, if it was approached first", "High Court practice", PRACTICE),
        EARLIER_BAIL, VAKALAT_CRIMINAL,
    ],
    (H, "Quashing (S. 528 BNSS / 482 CrPC)"): [
        _i("Petition invoking the inherent powers of the High Court", "BNSS, 2023, s. 528", ref=("BNSS", "528"),
           draft=("quashing_528", H)),
        _i("Copies of the FIR / complaint, charge-sheet and the impugned order", "High Court practice", PRACTICE),
        VAKALAT_CRIMINAL,
    ],
    (H, "First Appeal"): [dict(CIVIL_APPEAL[0], draft=("first_appeal_96", H))] + CIVIL_APPEAL[1:],
    (H, "Second Appeal"): [
        _i("Memorandum of appeal precisely stating the substantial question of law", "CPC, s. 100(3)", ref=("CPC", "100"),
           draft=("second_appeal_100", H)),
        _i("Copy of the judgments of both courts below", "CPC, Order XLI Rule 1 read with Order XLII", ref=("CPCO", "O42R1")),
        LIMITATION, COURT_FEE, VAKALAT_CIVIL,
    ],
    (H, "Civil Revision"): [
        _i("Revision against an order of a subordinate court from which no appeal lies", "CPC, s. 115", ref=("CPC", "115"),
           draft=("civil_revision_115", H)),
        _i("Certified copy of the impugned order", "High Court rules", PRACTICE),
        LIMITATION, COURT_FEE, VAKALAT_CIVIL,
    ],
    (H, "Criminal Appeal"): [
        _i("Memorandum of appeal with a certified copy of the judgment", "BNSS, 2023, s. 415", ref=("BNSS", "415"),
           draft=("crl_appeal_415", H)),
        _i("Application for suspension of sentence, if the appellant is in custody", "BNSS, 2023, s. 430", ref=("BNSS", "430"),
           draft=("suspend_sentence_430", H)),
        LIMITATION, VAKALAT_CRIMINAL,
    ],
    (H, "Criminal Revision"): [
        _i("Revision petition with a certified copy of the order", "BNSS, 2023, s. 438", ref=("BNSS", "438"), draft=("crl_revision", H)),
        LIMITATION, VAKALAT_CRIMINAL,
    ],
    (H, "Letters Patent Appeal"): [
        _i("Appeal from a single judge to a Division Bench, with a copy of the judgment", "Letters Patent / High Court rules",
           PRACTICE, draft=("hc_lpa", H)),
        LIMITATION, COURT_FEE, VAKALAT_CIVIL,
    ],
    (H, "Arbitration Petition"): [
        _i("Petition with a copy of the arbitration agreement (and the award, if any)", "Arbitration and Conciliation Act, 1996",
           PRACTICE, draft=("arb_11", H)),
        COURT_FEE, VAKALAT_CIVIL,
    ],
    (H, "Contempt"): [
        _i("Petition with a copy of the order said to be disobeyed and proof that it was served or known",
           "Contempt of Courts Act, 1971", PRACTICE, draft=("contempt_civil", H)),
        VAKALAT_CIVIL,
    ],
    (H, "Review"): [
        _i("Review application on the grounds in Order XLVII Rule 1, to the same court", "CPC, Order XLVII Rule 1",
           ref=("CPCO", "O47R1"), draft=("review_o47", H)),
        LIMITATION, VAKALAT_CIVIL,
    ],
    # ---- Supreme Court (Supreme Court Rules, 2013 are not in the Bare Acts library)
    (S, "SLP (C)"): [
        _i("Special leave petition with the synopsis and list of dates", "Supreme Court Rules, 2013", PRACTICE, draft=("slp_civil", S)),
        _i("Certified copy of the impugned judgment, or an application for exemption from filing it", "Supreme Court Rules, 2013",
           PRACTICE, draft=("sc_ia", S)),
        _i("Annexures marked P-1, P-2 … as true copies, and the supporting affidavit", "Supreme Court Rules, 2013", PRACTICE),
        _i("Filed through an Advocate-on-Record, with vakalatnama and memo of appearance", "Supreme Court Rules, 2013", PRACTICE),
        _i("Filed within limitation, or an application for condonation of delay", "Limitation Act, 1963", PRACTICE,
           calc="limitation", draft=("sc_ia", S)),
        COURT_FEE,
    ],
    (S, "W.P. (C)"): [
        _i("Writ petition under Article 32", "Constitution of India, Art. 32", ref=("COI", "32"), draft=("writ_32", S)),
        _i("Supporting affidavit; annexures as true copies", "Supreme Court Rules, 2013", PRACTICE),
        _i("Filed through an Advocate-on-Record, with vakalatnama and memo of appearance", "Supreme Court Rules, 2013", PRACTICE),
        COURT_FEE,
    ],
    # ---- Tribunals
    (T, "IBC Application (S. 7 / 9 / 10)"): [
        _i("Financial creditor (s. 7): record of default with the information utility or other evidence of default",
           "IBC, 2016, s. 7(3)(a)", ref=("IBC", "7"), draft=("ibc_7", T)),
        _i("Financial creditor (s. 7): name of the proposed interim resolution professional", "IBC, 2016, s. 7(3)(b)", ref=("IBC", "7")),
        _i("Operational creditor (s. 9): copy of the invoice or demand notice delivered under s. 8", "IBC, 2016, s. 9(3)(a)",
           ref=("IBC", "9"), draft=("ibc_9", T)),
        _i("Operational creditor (s. 9): affidavit that no notice of dispute was received", "IBC, 2016, s. 9(3)(b)", ref=("IBC", "9")),
        _i("Operational creditor (s. 9): bank certificate / information utility record of non-payment, if available",
           "IBC, 2016, s. 9(3)(c)-(d)", ref=("IBC", "9")),
        _i("Corporate applicant (s. 10): books of account, proposed IRP and the special resolution", "IBC, 2016, s. 10(3)",
           ref=("IBC", "10")),
        _i("Application in the prescribed form with the prescribed fee", "IBC, 2016, s. 9(2); Application to Adjudicating "
           "Authority Rules, 2016", PRACTICE),
    ],
    (T, "Original Application"): [
        _i("Application against an order on a service matter", "Administrative Tribunals Act, 1985, s. 19", ref=("ATA", "19"),
           draft=("cat_oa", T)),
        _i("Remedies under the service rules exhausted (or six months passed after a representation)",
           "Administrative Tribunals Act, 1985, s. 20", ref=("ATA", "20")),
        _i("Copy of the impugned order and of the representation made", "Tribunal rules", PRACTICE),
    ],
    (T, "Appeal"): [
        _i("Copy of the order appealed against", "Tribunal rules", PRACTICE),
        _i("Pre-deposit, where the statute requires it", "The statute under which the appeal lies", PRACTICE, calc="predeposit"),
        LIMITATION,
    ],
    (T, "Consumer Complaint"): [
        _i("Complaint to the Consumer Commission with the value of goods or services", "Consumer Protection Act, 2019",
           ref=("CPA", "35"), draft=("consumer_complaint", T)),
        _i("Copies of the bill, receipts and correspondence", "Practice", PRACTICE),
    ],
}
CHECKLISTS[(H, "Writ Petition (Criminal)")] = CHECKLISTS[(H, "Writ Petition (Civil)")]
CHECKLISTS[(S, "SLP (Crl)")] = [dict(i, draft=("slp_criminal", S)) if i.get("draft") == ("slp_civil", S) else i
                                for i in CHECKLISTS[(S, "SLP (C)")]]
CHECKLISTS[(S, "W.P. (Crl)")] = CHECKLISTS[(S, "W.P. (C)")]

GENERAL = [VAKALAT_CIVIL, COURT_FEE, LIMITATION]


def checklist(level: str | None, case_type: str | None) -> dict:
    """The items for one matter; a case type without its own list gets the general items."""
    items = CHECKLISTS.get((level or "", case_type or ""))
    return {"level": level, "case_type": case_type, "specific": items is not None, "items": items or GENERAL,
            "note": "Checklist for the filing counter. Items marked 'practice' differ between courts: check your court's "
                    "rules and practice directions."}


def all_refs() -> set[tuple[str, str]]:
    return {i["ref"] for items in CHECKLISTS.values() for i in items if i["ref"]}
