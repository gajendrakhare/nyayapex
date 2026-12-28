"""More drafting formats, merged into district_formats.FORMATS: the Supreme Court in court form, the commercial plaint,
common district-court documents, tribunals and commissions, affidavits, the High Court paper book, and each High
Court's own name for the case types.

Supreme Court, tribunal, commercial and arbitration formats are in English only ("langs"): those forums work in English.
Their "hi" entries repeat the English so that a Hindi request falls back to English instead of failing.
"""

_P = lambda en, hi: {"en": en, "hi": hi}
_E = lambda en: {"en": en, "hi": en}
S = lambda head, hint: (head, hint, head, hint)  # an English-only section
EN = ("en",)

# ---------------------------------------------------------------- Supreme Court

_SC_LINE = _E("IN THE SUPREME COURT OF INDIA")
_SC_OPENING = _E("TO\nTHE HON'BLE THE CHIEF JUSTICE OF INDIA\nAND HIS COMPANION JUSTICES OF THE SUPREME COURT OF INDIA\n\n"
                 "THE HUMBLE PETITION OF THE PETITIONER ABOVE NAMED\n\nMOST RESPECTFULLY SHOWETH:")
_IMPUGNED = ("(Arising out of the impugned final judgment and order dated [TO BE FILLED] passed by the High Court of "
             "[TO BE FILLED] at [TO BE FILLED] in [TO BE FILLED: case type and number])")
_SC_PARTIES = ["IN THE MATTER OF:", "[TO BE FILLED: name, description, address] ... Petitioner", "Versus",
               "[TO BE FILLED: name, description, address] ... Respondent(s)"]
_SC_COMMON_NOTES = [
    "The paper book follows the SC Rules, 2013 and the Registry's practice: listing proforma, synopsis and list of dates, "
    "the petition, affidavit, annexures with an index. The Filing module builds the paper book and checks the format.",
    "Order and rule numbers of the SC Rules, 2013 cited in the declarations: check them against the Rules as amended "
    "before filing.",
    "File with a vakalatnama and memo of appearance by the Advocate-on-Record.",
]


def _sc(label: str, jurisdiction: str, number: str, under: str, sections: list, notes: list, impugned: bool = True,
        party: str = "Petitioner") -> dict:
    return {"court": "SC", "group": "Supreme Court", "langs": EN, "party": _E(party), "affidavit": True, "sign": "aor",
            "opening": _SC_OPENING if party == "Petitioner" else _E("MOST RESPECTFULLY SHOWETH:"),
            "label": _E(label), "court_line": _SC_LINE,
            "title": _E([jurisdiction, number] + ([_IMPUGNED] if impugned else []) + _SC_PARTIES + [under]),
            "sections": sections, "notes": _E(notes + _SC_COMMON_NOTES),
            "ai_note": "This is a Supreme Court petition: the synopsis and list of dates come first, then the numbered "
                       "paragraphs of the petition, as in a paper book filed by an Advocate-on-Record."}


SC_FORMATS = {
    "slp_civil": _sc(
        "Special Leave Petition (Civil) (Article 136)", "CIVIL APPELLATE JURISDICTION",
        "SPECIAL LEAVE PETITION (CIVIL) No. ____ of ______",
        "PETITION UNDER ARTICLE 136 OF THE CONSTITUTION OF INDIA FOR SPECIAL LEAVE TO APPEAL",
        [S("SYNOPSIS AND LIST OF DATES", "a one-page synopsis of the case, then the dates and events in order, ending with the impugned judgment"),
         S("1. QUESTIONS OF LAW", "the substantial questions of law of general importance raised"),
         S("2. DECLARATION IN TERMS OF ORDER XXI OF THE SUPREME COURT RULES, 2013", "that no other petition seeking leave to appeal has been filed against the impugned judgment"),
         S("3. DECLARATION AS TO ANNEXURES", "that the annexures are true copies of pleadings and documents that were part of the record before the courts below"),
         S("4. GROUNDS", "lettered grounds (A), (B) ... each a reason why leave should be granted"),
         S("5. GROUNDS FOR INTERIM RELIEF", "why the impugned judgment should be stayed pending the petition"),
         S("6. MAIN PRAYER", "(a) grant special leave to appeal against the impugned judgment ..."),
         S("7. PRAYER FOR INTERIM RELIEF", "(a) ex parte ad interim stay of the impugned judgment ...")],
        ["Limitation: 90 days from the judgment (Limitation Act, Sch. Art. 133(c)); 60 days where the High Court refused a "
         "certificate (Art. 133(b)). Certified-copy time is excluded (s. 12(2)).",
         "File an application for exemption from filing a certified copy if it is not yet available, and for condonation of "
         "delay if late."]),
    "slp_criminal": _sc(
        "Special Leave Petition (Criminal) (Article 136)", "CRIMINAL APPELLATE JURISDICTION",
        "SPECIAL LEAVE PETITION (CRIMINAL) No. ____ of ______",
        "PETITION UNDER ARTICLE 136 OF THE CONSTITUTION OF INDIA FOR SPECIAL LEAVE TO APPEAL",
        [S("SYNOPSIS AND LIST OF DATES", "a one-page synopsis, then the dates and events: FIR, trial, conviction / acquittal, appeal, impugned judgment"),
         S("1. QUESTIONS OF LAW", "the questions of law raised"),
         S("2. DECLARATION IN TERMS OF ORDER XXII OF THE SUPREME COURT RULES, 2013", "that no other petition seeking leave to appeal has been filed against the impugned judgment"),
         S("3. DECLARATION AS TO ANNEXURES", "that the annexures are true copies of documents on the record of the courts below"),
         S("4. GROUNDS", "lettered grounds (A), (B) ..."),
         S("5. GROUNDS FOR INTERIM RELIEF", "suspension of sentence / bail / exemption from surrendering, as applicable"),
         S("6. MAIN PRAYER", "(a) grant special leave to appeal ..."),
         S("7. PRAYER FOR INTERIM RELIEF", "(a) exemption from surrendering / interim bail / stay ...")],
        ["Limitation: 90 days (Art. 133(c)); 60 days in a death-sentence case (Art. 133(a)).",
         "A convict sentenced to imprisonment must surrender or apply for exemption from surrendering, with the custody "
         "certificate (SC Rules, 2013)."]),
    "writ_32": _sc(
        "Writ Petition under Article 32", "CIVIL ORIGINAL JURISDICTION", "WRIT PETITION (CIVIL) No. ____ of ______",
        "WRIT PETITION UNDER ARTICLE 32 OF THE CONSTITUTION OF INDIA FOR ENFORCEMENT OF FUNDAMENTAL RIGHTS",
        [S("SYNOPSIS AND LIST OF DATES", "a one-page synopsis, then the dates and events"),
         S("1. FUNDAMENTAL RIGHTS INFRINGED", "the Articles of Part III infringed and how"),
         S("2. FACTS", "numbered paragraphs"),
         S("3. QUESTIONS OF LAW", "the questions of law raised"),
         S("4. GROUNDS", "lettered grounds (A), (B) ..."),
         S("5. DECLARATION", "that no other petition on the same cause has been filed in this Court or any High Court; why the High Court under Article 226 is not approached"),
         S("6. PRAYER", "(a) a writ of mandamus / certiorari / prohibition / habeas corpus / quo warranto ..."),
         S("7. PRAYER FOR INTERIM RELIEF", "(a) ...")],
        ["Article 32 is for enforcement of fundamental rights only; the Court often asks why the High Court was not approached.",
         "In a habeas corpus petition, add the detention order and the date of detention."], impugned=False),
    "civil_appeal": _sc(
        "Civil Appeal (statutory appeal / on certificate)", "CIVIL APPELLATE JURISDICTION", "CIVIL APPEAL No. ____ of ______",
        "MEMORANDUM OF APPEAL UNDER [TO BE FILLED: Article 133 of the Constitution / section __ of the __ Act]",
        [S("SYNOPSIS AND LIST OF DATES", "a one-page synopsis, then the dates and events"),
         S("1. PROVISION UNDER WHICH THE APPEAL LIES", "the statute and section, or the certificate under Article 133 / 134A"),
         S("2. FACTS", "numbered paragraphs"),
         S("3. QUESTIONS OF LAW", "the questions of law"),
         S("4. GROUNDS", "lettered grounds (A), (B) ..."),
         S("5. PRAYER", "(a) allow the appeal and set aside the impugned judgment ...")],
        ["Statutory appeals have their own periods (e.g. Companies Act s. 423: 60 days; IBC s. 62: 45 days; Consumer "
         "Protection Act s. 67: 30 days). Use the limitation calculator."], party="Appellant"),
    "review": _sc(
        "Review Petition (Article 137, SC Rules Order XLVII)", "[TO BE FILLED: CIVIL / CRIMINAL] APPELLATE JURISDICTION",
        "REVIEW PETITION ([TO BE FILLED: C / Crl.]) No. ____ of ______",
        "IN [TO BE FILLED: main case type and number]  -  REVIEW PETITION UNDER ARTICLE 137 OF THE CONSTITUTION OF INDIA READ "
        "WITH ORDER XLVII OF THE SUPREME COURT RULES, 2013",
        [S("1. JUDGMENT UNDER REVIEW", "date, case number, Bench; what it decided"),
         S("2. ERROR APPARENT ON THE FACE OF THE RECORD", "the error, in the terms of Order XLVII Rule 1 CPC"),
         S("3. GROUNDS", "lettered grounds (A), (B) ..., within the limits of review"),
         S("4. CERTIFICATE", "the Advocate-on-Record's certificate that the petition is the first review petition and on the grounds permitted"),
         S("5. PRAYER", "(a) review and recall the judgment dated ...; (b) oral hearing in open court ...")],
        ["Limitation: 30 days from the judgment (SC Rules, 2013, Order XLVII).",
         "Review petitions are ordinarily decided by circulation, without oral hearing: ask for an open-court hearing if needed."],
        impugned=False),
    "curative": _sc(
        "Curative Petition (Rupa Ashok Hurra)", "[TO BE FILLED: CIVIL / CRIMINAL] APPELLATE JURISDICTION",
        "CURATIVE PETITION ([TO BE FILLED: C / Crl.]) No. ____ of ______",
        "IN REVIEW PETITION No. [TO BE FILLED] IN [TO BE FILLED: main case]  -  CURATIVE PETITION (Rupa Ashok Hurra v. Ashok "
        "Hurra, (2002) 4 SCC 388; Order XLVIII, Supreme Court Rules, 2013)",
        [S("1. JUDGMENT AND REVIEW ORDER", "the judgment, and the order dismissing the review petition"),
         S("2. GROUNDS", "only violation of the principles of natural justice, or bias of a Judge (Rupa Ashok Hurra)"),
         S("3. STATEMENT", "that the grounds were taken in the review petition and the review was dismissed by circulation"),
         S("4. CERTIFICATE OF A SENIOR ADVOCATE", "certificate that the petition meets the Rupa Ashok Hurra requirements"),
         S("5. PRAYER", "(a) recall the judgment dated ... and the order in the review petition ...")],
        ["A curative petition must be certified by a Senior Advocate and is first placed before the three senior-most Judges."],
        impugned=False),
}

# ---------------------------------------------------------------- Commercial and arbitration (English)

COMMERCIAL_FORMATS = {
    "commercial_plaint": {
        "court": "DISTRICT", "courts": ["DISTRICT", "HC"], "group": "Commercial", "langs": EN, "party": _E("Plaintiff"),
        "statement_of_truth": "suit",
        "label": _E("Commercial suit plaint (Commercial Courts Act, 2015; Statement of Truth)"),
        "court_line": _E("IN THE COURT OF THE [TO BE FILLED: District Judge (Commercial Court) / Commercial Division of the High Court], [TO BE FILLED: place]"),
        "title": _E(["Commercial Suit No. ____ of ______",
                     "[TO BE FILLED: name, description, address] ... Plaintiff", "Versus",
                     "[TO BE FILLED: name, description, address] ... Defendant(s)",
                     "SUIT FOR [TO BE FILLED: recovery of Rs ____ / damages / specific performance ...] UNDER THE "
                     "COMMERCIAL COURTS ACT, 2015 READ WITH ORDER VII OF THE CODE OF CIVIL PROCEDURE, 1908"]),
        "sections": [
            S("1. The parties", "description of the plaintiff and each defendant; for a company, the authorised signatory and the board resolution"),
            S("2. Commercial dispute", "the clause of s. 2(1)(c) of the Commercial Courts Act under which the dispute falls"),
            S("3. Specified value", "the specified value under s. 12 (not less than Rs 3 lakh) and how it is computed"),
            S("4. Pre-institution mediation", "the s. 12A mediation and the non-starter / failure report, or the urgent interim relief that makes it unnecessary"),
            S("5. Facts", "numbered paragraphs: the contract, performance, breach, notices"),
            S("6. Cause of action", "when and where the cause of action arose"),
            S("7. Jurisdiction", "territorial and pecuniary jurisdiction of this Commercial Court"),
            S("8. Limitation", "the Article of the Limitation Act and why the suit is within time"),
            S("9. Valuation and court fee", "value for jurisdiction and for court fee"),
            S("10. Documents", "the list of documents filed with the plaint and the declaration under Order XI Rule 1 that all documents in the plaintiff's power, possession, control or custody are disclosed"),
            S("11. Interest", "the rate of interest claimed, pendente lite and future (s. 34 CPC)"),
            S("PRAYER", "the decree prayed for, as lettered clauses (a), (b) ...")],
        "notes": _E(["A commercial plaint carries a Statement of Truth (Order VI Rule 15A as inserted by the Commercial Courts "
                     "Act), not the ordinary Order VI Rule 15 verification: it is added below the plaint.",
                     "Pre-institution mediation under s. 12A is mandatory unless urgent interim relief is sought (Patil "
                     "Automation v. Rakheja Engineers, (2022) 10 SCC 1): attach the mediator's report.",
                     "Order XI Rule 1: file a list of all documents with a declaration on oath; documents not disclosed "
                     "cannot be relied on later without leave.",
                     "Written statement: 30 days, extendable to 120 days at the outside (Order VIII Rule 1 proviso, as "
                     "amended)."]),
    },
    "arb_34": {
        "court": "DISTRICT", "courts": ["DISTRICT", "HC"], "group": "Arbitration", "langs": EN, "party": _E("Petitioner"),
        "affidavit": True, "forum": "tribunal",
        "label": _E("Petition to set aside an arbitral award (Arbitration Act s. 34)"),
        "court_line": _E("IN THE COURT OF THE [TO BE FILLED: Principal Civil Court of original jurisdiction / Commercial Court / High Court], [TO BE FILLED: place]"),
        "title": _E(["Arbitration Petition No. ____ of ______ (O.M.P. (COMM.) / Arb. Pet., as the court calls it)",
                     "[TO BE FILLED] ... Petitioner", "Versus", "[TO BE FILLED] ... Respondent",
                     "PETITION UNDER SECTION 34 OF THE ARBITRATION AND CONCILIATION ACT, 1996 FOR SETTING ASIDE THE "
                     "ARBITRAL AWARD DATED [TO BE FILLED]"]),
        "sections": [
            S("1. The award", "the tribunal, date of the award, date the petitioner received a signed copy (s. 31(5))"),
            S("2. The arbitration agreement and the reference", "clause, appointment of the tribunal, claims and counter-claims"),
            S("3. Limitation", "received on ...; petition within three months (s. 34(3)), or the further 30 days with the reason"),
            S("4. Jurisdiction of this Court", "the 'court' under s. 2(1)(e) and the seat of arbitration"),
            S("5. Grounds", "lettered grounds, each under s. 34(2)(a), s. 34(2)(b) (public policy, Explanation 1) or s. 34(2A) (patent illegality, domestic awards only)"),
            S("PRAYER", "(a) set aside the award dated ... in whole / in part; (b) stay under s. 36(2) ...")],
        "notes": _E(["Three months from receipt of the award, plus at most 30 days on sufficient cause; Sec. 5 of the "
                     "Limitation Act does not apply.",
                     "The court decides on the record of the tribunal; fresh evidence is not ordinarily allowed (Emkay "
                     "Global Financial Services v. Girdhar Sondhi, (2018) 9 SCC 49).",
                     "Filing the petition does not stay the award: apply separately under s. 36(2).",
                     "Serve prior notice on the other party (s. 34(5)) and file the affidavit of service."]),
    },
}

# ---------------------------------------------------------------- District court: common documents (English + Hindi)

_ANY = _P("IN THE COURT OF [TO BE FILLED: name of the court], [TO BE FILLED: place]",
          "न्यायालय [भरें: न्यायालय का नाम], [भरें: स्थान]")
_SUIT = lambda: _P(["Suit No. ____ of ______", "[TO BE FILLED] ... Plaintiff", "Versus", "[TO BE FILLED] ... Defendant(s)"],
                   ["वाद संख्या ____ वर्ष ______", "[भरें] ... वादी", "बनाम", "[भरें] ... प्रतिवादीगण"])
_CASE_CR = lambda: _P(["Criminal Case No. ____ of ______", "State of [TO BE FILLED] / [TO BE FILLED: complainant] ... Prosecution",
                       "Versus", "[TO BE FILLED: name of accused] ... Accused",
                       "FIR No. [TO BE FILLED] dated [TO BE FILLED], Police Station [TO BE FILLED], u/s [TO BE FILLED]"],
                      ["आपराधिक वाद संख्या ____ वर्ष ______", "राज्य [भरें] / [भरें: परिवादी] ... अभियोजन", "बनाम",
                       "[भरें: अभियुक्त का नाम] ... अभियुक्त",
                       "प्रथम सूचना रिपोर्ट संख्या [भरें] दिनांक [भरें], थाना [भरें], धारा [भरें]"])
_HMA = lambda: _P(["H.M. Petition No. ____ of ______", "[TO BE FILLED: name, age, address] ... Petitioner", "Versus",
                   "[TO BE FILLED: name, age, address] ... Respondent"],
                  ["हि.वि.अ. याचिका संख्या ____ वर्ष ______", "[भरें: नाम, आयु, पता] ... याची", "बनाम",
                   "[भरें: नाम, आयु, पता] ... प्रत्यर्थी"])
_FAMILY_LINE = _P("IN THE COURT OF THE PRINCIPAL JUDGE, FAMILY COURT, [TO BE FILLED: place]",
                  "न्यायालय प्रधान न्यायाधीश, कुटुम्ब न्यायालय, [भरें: स्थान]")

DISTRICT_FORMATS = {
    "evidence_affidavit_o18r4": {
        "court": "DISTRICT", "group": "Affidavits", "party": _P("Deponent", "शपथकर्ता"), "opening": False,
        "prayer_formula": False, "sign": "deponent",
        "label": _P("Evidence affidavit / examination-in-chief (CPC Order XVIII Rule 4)",
                    "साक्ष्य शपथ पत्र / मुख्य परीक्षा (आदेश 18 नियम 4 सी.पी.सी.)"),
        "court_line": _ANY,
        "title": _P(["Suit No. ____ of ______", "[TO BE FILLED] ... Plaintiff", "Versus", "[TO BE FILLED] ... Defendant(s)",
                     "AFFIDAVIT OF [TO BE FILLED: name], [TO BE FILLED: PW-__ / DW-__], BY WAY OF EVIDENCE (EXAMINATION-IN-CHIEF) "
                     "UNDER ORDER XVIII RULE 4 OF THE CODE OF CIVIL PROCEDURE, 1908"],
                    ["वाद संख्या ____ वर्ष ______", "[भरें] ... वादी", "बनाम", "[भरें] ... प्रतिवादीगण",
                     "[भरें: नाम], [भरें: वा.सा.-__ / प्र.सा.-__] का शपथ पत्र, साक्ष्य (मुख्य परीक्षा) के रूप में, आदेश 18 नियम 4 "
                     "सिविल प्रक्रिया संहिता, 1908 के अंतर्गत"]),
        "sections": [
            ("1. The deponent", "I, name, age, occupation, address, do solemnly affirm: I am the plaintiff / defendant / witness and know the facts",
             "1. शपथकर्ता", "मैं, नाम, आयु, व्यवसाय, पता, शपथपूर्वक कथन करता / करती हूँ कि मैं वादी / प्रतिवादी / साक्षी हूँ और तथ्यों से परिचित हूँ"),
            ("2. Evidence", "the facts within the deponent's own knowledge, in numbered paragraphs, in the order of the issues; no argument",
             "2. साक्ष्य", "शपथकर्ता के निजी ज्ञान के तथ्य, क्रमांकित प्रस्तरों में, वाद-बिंदुओं के क्रम में; तर्क नहीं"),
            ("3. Documents proved", "each document the deponent proves, to be marked Ex. PW-1/1 ... (or Ex. DW-1/1 ...), with its date",
             "3. प्रमाणित दस्तावेज़", "शपथकर्ता द्वारा प्रमाणित प्रत्येक दस्तावेज़, प्रदर्श वा.सा.-1/1 ... (या प्र.सा.-1/1 ...) के रूप में, तिथि सहित"),
        ],
        "notes": _P(["The affidavit is the examination-in-chief: the witness must be present for cross-examination (Order XVIII Rule 4).",
                     "Keep to facts in the witness's own knowledge and to the pleadings; the court can strike out inadmissible matter.",
                     "Electronic records need the certificate under s. 63 of the Bharatiya Sakshya Adhiniyam, 2023 (formerly s. 65B Evidence Act).",
                     "Attest before an Oath Commissioner / Notary as the court's rules require."],
                    ["शपथ पत्र ही मुख्य परीक्षा है: साक्षी को प्रतिपरीक्षा हेतु उपस्थित रहना होगा (आदेश 18 नियम 4)।",
                     "केवल साक्षी के निजी ज्ञान के तथ्य और अभिवचनों तक सीमित रहें; अग्राह्य अंश न्यायालय हटा सकता है।",
                     "इलेक्ट्रॉनिक अभिलेख के लिए भारतीय साक्ष्य अधिनियम, 2023 की धारा 63 का प्रमाणपत्र आवश्यक।",
                     "न्यायालय के नियमानुसार शपथ आयुक्त / नोटरी के समक्ष सत्यापित कराएँ।"]),
    },
    "affidavit_support": {
        "court": "DISTRICT", "courts": ["DISTRICT", "HC"], "group": "Affidavits", "party": _P("Deponent", "शपथकर्ता"),
        "opening": False, "prayer_formula": False, "sign": "deponent",
        "group_by_court": {"HC": "Affidavits"},
        "label": _P("Supporting affidavit (for an application or petition)", "समर्थन शपथ पत्र (प्रार्थना पत्र / याचिका हेतु)"),
        "court_line": _ANY,
        "title": _P(["[TO BE FILLED: case type] No. ____ of ______", "[TO BE FILLED] ... Applicant / Petitioner", "Versus",
                     "[TO BE FILLED] ... Respondent(s)",
                     "AFFIDAVIT IN SUPPORT OF THE [TO BE FILLED: application / petition] UNDER [TO BE FILLED: provision]"],
                    ["[भरें: प्रकरण प्रकार] संख्या ____ वर्ष ______", "[भरें] ... प्रार्थी / याची", "बनाम", "[भरें] ... प्रत्यर्थीगण",
                     "[भरें: प्रार्थना पत्र / याचिका] [भरें: प्रावधान] के समर्थन में शपथ पत्र"]),
        "sections": [
            ("1. The deponent", "I, name, age, occupation, address, do solemnly affirm and state on oath: I am the applicant / petitioner / its authorised representative and know the facts",
             "1. शपथकर्ता", "मैं, नाम, आयु, व्यवसाय, पता, शपथपूर्वक कथन करता / करती हूँ कि मैं प्रार्थी / याची / उसका अधिकृत प्रतिनिधि हूँ और तथ्यों से परिचित हूँ"),
            ("2. Contents of the application", "the accompanying application / petition was drafted on my instructions; its contents have been read over and explained to me and are true to my knowledge (paras __) and belief (paras __)",
             "2. प्रार्थना पत्र की विषयवस्तु", "संलग्न प्रार्थना पत्र / याचिका मेरे निर्देश पर तैयार हुई है; उसकी विषयवस्तु मुझे पढ़कर समझाई गई है और मेरे ज्ञान (प्रस्तर __) व विश्वास (प्रस्तर __) में सत्य है"),
            ("3. Annexures", "the annexures are true copies of their originals",
             "3. संलग्नक", "संलग्नक अपने मूल की सत्य प्रतियाँ हैं"),
        ],
        "notes": _P(["Affidavits are sworn before an Oath Commissioner / Notary and identified by the advocate.",
                     "High Courts require the affidavit to follow their Rules (deponent's photograph, ID and the stamp paper, where applicable)."],
                    ["शपथ पत्र शपथ आयुक्त / नोटरी के समक्ष सत्यापित होता है और अधिवक्ता द्वारा पहचाना जाता है।",
                     "उच्च न्यायालय के नियमों के अनुसार (शपथकर्ता का फोटो, पहचान पत्र, स्टाम्प पेपर, जहाँ लागू हो) शपथ पत्र बनाएँ।"]),
    },
    "replication": {
        "court": "DISTRICT", "group": "Civil", "party": _P("Plaintiff", "वादी"), "verification": _P("replication", "प्रत्युत्तर"),
        "label": _P("Replication to the written statement (CPC Order VIII Rule 9)", "लिखित कथन का प्रत्युत्तर (आदेश 8 नियम 9 सी.पी.सी.)"),
        "court_line": _ANY,
        "title": _P(["Suit No. ____ of ______", "[TO BE FILLED] ... Plaintiff", "Versus", "[TO BE FILLED] ... Defendant(s)",
                     "REPLICATION ON BEHALF OF THE PLAINTIFF TO THE WRITTEN STATEMENT FILED BY DEFENDANT No. [TO BE FILLED]"],
                    ["वाद संख्या ____ वर्ष ______", "[भरें] ... वादी", "बनाम", "[भरें] ... प्रतिवादीगण",
                     "प्रतिवादी संख्या [भरें] द्वारा प्रस्तुत लिखित कथन पर वादी की ओर से प्रत्युत्तर"]),
        "sections": [
            ("1. Preliminary submissions", "the plaintiff denies every allegation in the written statement not specifically admitted; replies to the preliminary objections",
             "1. प्रारंभिक निवेदन", "लिखित कथन के जो कथन विशेष रूप से स्वीकार नहीं किए गए, वे अस्वीकार हैं; प्रारंभिक आपत्तियों का उत्तर"),
            ("2. Reply on merits (para-wise)", "reply to each paragraph of the written statement; contents of the corresponding plaint paragraph reaffirmed",
             "2. गुण-दोष पर उत्तर (प्रस्तरवार)", "लिखित कथन के प्रत्येक प्रस्तर का उत्तर; वाद पत्र के संगत प्रस्तर की पुनः पुष्टि"),
            ("3. Reply to the counter-claim / set-off (if any)", "written statement to the counter-claim, if one is raised (Order VIII Rule 6A)",
             "3. प्रतिदावा / मुजराई का उत्तर (यदि हो)", "प्रतिदावा उठाया गया हो तो उसका लिखित उत्तर (आदेश 8 नियम 6A)"),
            ("PRAYER", "that the suit be decreed as prayed and the written statement / counter-claim be rejected",
             "प्रार्थना", "वाद यथाप्रार्थित डिक्री किया जाए तथा लिखित कथन / प्रतिदावा अस्वीकार किया जाए"),
        ],
        "notes": _P(["A replication is filed with the court's leave (Order VIII Rule 9); new facts or a new case cannot be pleaded in it.",
                     "Commercial suits: the replication also needs a Statement of Truth."],
                    ["प्रत्युत्तर न्यायालय की अनुमति से दाखिल होता है (आदेश 8 नियम 9); इसमें नए तथ्य या नया मामला नहीं लाया जा सकता।",
                     "वाणिज्यिक वाद में प्रत्युत्तर के साथ भी सत्य कथन (Statement of Truth) आवश्यक है।"]),
    },
    "ni138_demand_notice": {
        "court": "DISTRICT", "group": "Notices",
        "label": _P("Cheque bounce demand notice (NI Act s. 138(b))", "चेक अनादरण माँग सूचना (परक्राम्य लिखत अधिनियम धारा 138(ख))"),
        "court_line": _P("LEGAL NOTICE UNDER SECTION 138 OF THE NEGOTIABLE INSTRUMENTS ACT, 1881",
                         "परक्राम्य लिखत अधिनियम, 1881 की धारा 138 के अंतर्गत विधिक सूचना"),
        "title": _P(["By Registered Post A.D. / Speed Post / e-mail", "Date: [TO BE FILLED]",
                     "To: [TO BE FILLED: name and address of the drawer]",
                     "Sub: Dishonour of cheque No. [TO BE FILLED] dated [TO BE FILLED] for Rs [TO BE FILLED] drawn on [TO BE FILLED: bank, branch]"],
                    ["रजिस्टर्ड डाक ए.डी. / स्पीड पोस्ट / ई-मेल द्वारा", "दिनांक: [भरें]",
                     "प्रति: [भरें: चेक जारीकर्ता का नाम व पता]",
                     "विषय: चेक संख्या [भरें] दिनांक [भरें] राशि रु. [भरें], [भरें: बैंक, शाखा] का अनादरण"]),
        "sections": [
            ("1. Under instructions", "under instructions of my client, name and address, I serve this notice",
             "1. निर्देशानुसार", "मेरे मुवक्किल, नाम व पता, के निर्देश पर यह सूचना दी जाती है"),
            ("2. The debt and the cheque", "the legally enforceable debt or liability, and the cheque issued in discharge of it",
             "2. ऋण एवं चेक", "विधितः प्रवर्तनीय ऋण / दायित्व, और उसके निर्वहन में जारी चेक"),
            ("3. Presentation and dishonour", "presented on ...; returned unpaid on ... with the reason 'funds insufficient' / 'exceeds arrangement' ...; information received on ...",
             "3. प्रस्तुति एवं अनादरण", "प्रस्तुत किया दिनांक ...; दिनांक ... को '...' कारण से अदत्त लौटा; सूचना प्राप्त हुई दिनांक ..."),
            ("4. Demand", "pay the cheque amount of Rs ... within 15 days of receipt of this notice",
             "4. माँग", "इस सूचना की प्राप्ति के 15 दिन के भीतर चेक राशि रु. ... का भुगतान करें"),
            ("5. Consequence", "failing which my client will file a complaint under s. 138 read with s. 142 of the Act, at your risk as to costs",
             "5. परिणाम", "अन्यथा मेरा मुवक्किल अधिनियम की धारा 138 सहपठित धारा 142 के अंतर्गत परिवाद दाखिल करेगा, जिसके व्यय के आप उत्तरदायी होंगे"),
            ("6. Advocate", "name, enrolment no., address, signature; copy retained",
             "6. अधिवक्ता", "नाम, नामांकन संख्या, पता, हस्ताक्षर; प्रति सुरक्षित"),
        ],
        "notes": _P(["Send within 30 days of receiving the bank's information of dishonour (s. 138(b)); demand only the cheque amount.",
                     "The drawer has 15 days from receipt to pay; the complaint lies within one month after that (s. 142(1)(b)). Use the limitation calculator.",
                     "Keep the postal receipts, tracking report and returned envelope: they prove service.",
                     "Cheque must have been presented within its validity (three months)."],
                    ["बैंक से अनादरण की सूचना मिलने के 30 दिन के भीतर भेजें (धारा 138(ख)); केवल चेक राशि की माँग करें।",
                     "जारीकर्ता को प्राप्ति से 15 दिन में भुगतान करना है; उसके बाद एक माह में परिवाद (धारा 142(1)(ख))। सीमा कैलकुलेटर देखें।",
                     "डाक रसीद, ट्रैकिंग रिपोर्ट और लौटा लिफ़ाफ़ा रखें: ये तामील के प्रमाण हैं।",
                     "चेक अपनी वैधता (तीन माह) में प्रस्तुत होना चाहिए।"]),
    },
    "discharge_250": {
        "court": "DISTRICT", "group": "Criminal", "party": _P("Applicant / Accused", "प्रार्थी / अभियुक्त"),
        "label": _P("Discharge application (BNSS s. 250 / s. 262)", "उन्मोचन प्रार्थना पत्र (धारा 250 / 262 बी.एन.एस.एस.)"),
        "court_line": _P("IN THE COURT OF THE [TO BE FILLED: Sessions Judge / Chief Judicial Magistrate / Judicial Magistrate], [TO BE FILLED: district]",
                         "न्यायालय श्रीमान [भरें: सत्र न्यायाधीश / मुख्य न्यायिक मजिस्ट्रेट / न्यायिक मजिस्ट्रेट] महोदय, [भरें: जिला]"),
        "title": _P(_CASE_CR()["en"] + ["APPLICATION UNDER SECTION [TO BE FILLED: 250 (Sessions case) / 262 (warrant case on police report)] OF THE BHARATIYA NAGARIK SURAKSHA SANHITA, 2023 FOR DISCHARGE"],
                    _CASE_CR()["hi"] + ["भारतीय नागरिक सुरक्षा संहिता, 2023 की धारा [भरें: 250 (सत्र प्रकरण) / 262 (पुलिस रिपोर्ट पर वारंट प्रकरण)] के अंतर्गत उन्मोचन हेतु प्रार्थना पत्र"]),
        "sections": [
            ("1. The prosecution case", "the allegations in the charge-sheet, as alleged",
             "1. अभियोजन का मामला", "आरोप पत्र के आरोप, जैसा अभिकथित"),
            ("2. Stage and limitation", "date of commitment / supply of documents; application within 60 days of it",
             "2. प्रक्रम एवं समय सीमा", "उपार्पण / दस्तावेज़ प्रदाय की तिथि; उससे 60 दिन के भीतर प्रार्थना पत्र"),
            ("3. Grounds for discharge", "numbered grounds: even taken at face value, the material does not disclose the ingredients of the offence / no sufficient ground for proceeding",
             "3. उन्मोचन के आधार", "क्रमांकित आधार: सामग्री को यथावत मानने पर भी अपराध के तत्व नहीं बनते / कार्यवाही का पर्याप्त आधार नहीं"),
            ("PRAYER", "discharge the accused of the offences charged",
             "प्रार्थना", "अभियुक्त को आरोपित अपराधों से उन्मोचित किया जाए"),
        ],
        "notes": _P(["BNSS fixes 60 days for a discharge application: from commitment (s. 250(1)) or from supply of copies of documents (s. 262(1)).",
                     "At this stage the court sifts the material on record; it does not weigh it as at trial: argue only on the charge-sheet and documents."],
                    ["बी.एन.एस.एस. में उन्मोचन प्रार्थना पत्र की समय सीमा 60 दिन है: उपार्पण से (धारा 250(1)) या दस्तावेज़ों की प्रतियाँ मिलने से (धारा 262(1))।",
                     "इस प्रक्रम पर न्यायालय अभिलेख की सामग्री देखता है, विचारण की तरह मूल्यांकन नहीं करता: केवल आरोप पत्र व दस्तावेज़ों पर तर्क करें।"]),
    },
    "default_bail_187": {
        "court": "DISTRICT", "group": "Criminal", "party": _P("Applicant / Accused", "प्रार्थी / अभियुक्त"),
        "label": _P("Default bail (BNSS s. 187(3))", "व्यतिक्रम जमानत (धारा 187(3) बी.एन.एस.एस.)"),
        "court_line": _P("IN THE COURT OF THE [TO BE FILLED: Judicial Magistrate / Special Judge], [TO BE FILLED: district]",
                         "न्यायालय श्रीमान [भरें: न्यायिक मजिस्ट्रेट / विशेष न्यायाधीश] महोदय, [भरें: जिला]"),
        "title": _P(["Bail Application No. ____ of ______", "[TO BE FILLED: name of accused] ... Applicant / Accused", "Versus",
                     "State of [TO BE FILLED] ... Respondent",
                     "FIR No. [TO BE FILLED] dated [TO BE FILLED], Police Station [TO BE FILLED], u/s [TO BE FILLED]",
                     "APPLICATION UNDER SECTION 187(3) OF THE BHARATIYA NAGARIK SURAKSHA SANHITA, 2023 FOR DEFAULT BAIL"],
                    ["जमानत प्रार्थना पत्र संख्या ____ वर्ष ______", "[भरें: अभियुक्त का नाम] ... प्रार्थी / अभियुक्त", "बनाम",
                     "राज्य [भरें] ... प्रत्यर्थी", "प्रथम सूचना रिपोर्ट संख्या [भरें] दिनांक [भरें], थाना [भरें], धारा [भरें]",
                     "भारतीय नागरिक सुरक्षा संहिता, 2023 की धारा 187(3) के अंतर्गत व्यतिक्रम जमानत हेतु प्रार्थना पत्र"]),
        "sections": [
            ("1. Arrest and first remand", "date of arrest and of the first remand to custody",
             "1. गिरफ्तारी एवं प्रथम रिमांड", "गिरफ्तारी तथा प्रथम अभिरक्षा रिमांड की तिथि"),
            ("2. Period of investigation", "the offence carries ... ; the period of 60 / 90 days expired on ...; no charge-sheet has been filed",
             "2. विवेचना की अवधि", "अपराध दंडनीय है ...; 60 / 90 दिन की अवधि दिनांक ... को पूर्ण; आरोप पत्र दाखिल नहीं"),
            ("3. Readiness to furnish bail", "the accused is ready and willing to furnish bail as directed",
             "3. जमानत देने की तत्परता", "अभियुक्त निर्देशानुसार जमानत देने को तैयार व इच्छुक है"),
            ("PRAYER", "release the accused on default bail under s. 187(3) BNSS",
             "प्रार्थना", "अभियुक्त को धारा 187(3) बी.एन.एस.एस. के अंतर्गत व्यतिक्रम जमानत पर रिहा किया जाए"),
        ],
        "notes": _P(["90 days for offences punishable with death, life imprisonment or imprisonment of ten years or more; 60 days for others (s. 187(3)).",
                     "The right is indefeasible once the application is made before the charge-sheet is filed: file and press it the day the period ends (M. Ravindran v. Intelligence Officer, DRI, (2021) 2 SCC 485).",
                     "Special laws (NDPS s. 36A, UAPA s. 43D) have longer periods."],
                    ["मृत्यु, आजीवन कारावास या दस वर्ष या अधिक के अपराध में 90 दिन; अन्य में 60 दिन (धारा 187(3))।",
                     "आरोप पत्र दाखिल होने से पहले प्रार्थना पत्र देने पर अधिकार अपरिहार्य हो जाता है: अवधि पूर्ण होते ही दाखिल करें (M. Ravindran v. Intelligence Officer, DRI, (2021) 2 SCC 485)।",
                     "विशेष अधिनियमों (एन.डी.पी.एस. धारा 36A, यू.ए.पी.ए. धारा 43D) में लंबी अवधि है।"]),
    },
    "exemption_appearance": {
        "court": "DISTRICT", "group": "Criminal", "party": _P("Applicant / Accused", "प्रार्थी / अभियुक्त"),
        "label": _P("Exemption from personal appearance (BNSS s. 228 / s. 355)", "व्यक्तिगत उपस्थिति से छूट (धारा 228 / 355 बी.एन.एस.एस.)"),
        "court_line": _P("IN THE COURT OF THE [TO BE FILLED: Judicial Magistrate / Sessions Judge], [TO BE FILLED: district]",
                         "न्यायालय श्रीमान [भरें: न्यायिक मजिस्ट्रेट / सत्र न्यायाधीश] महोदय, [भरें: जिला]"),
        "title": _P(_CASE_CR()["en"] + ["APPLICATION UNDER SECTION [TO BE FILLED: 228 / 355] OF THE BHARATIYA NAGARIK SURAKSHA SANHITA, 2023 FOR EXEMPTION FROM PERSONAL APPEARANCE [TO BE FILLED: for today / during the trial]"],
                    _CASE_CR()["hi"] + ["भारतीय नागरिक सुरक्षा संहिता, 2023 की धारा [भरें: 228 / 355] के अंतर्गत [भरें: आज की तिथि / विचारण के दौरान] व्यक्तिगत उपस्थिति से छूट हेतु प्रार्थना पत्र"]),
        "sections": [
            ("1. Reason", "why the accused cannot appear: illness (medical certificate), distance, employment, age",
             "1. कारण", "अभियुक्त क्यों उपस्थित नहीं हो सकता: बीमारी (चिकित्सा प्रमाणपत्र), दूरी, नौकरी, आयु"),
            ("2. Representation and undertaking", "the accused is represented by counsel, will not dispute identity, and will appear whenever directed",
             "2. प्रतिनिधित्व एवं वचन", "अभियुक्त अधिवक्ता द्वारा प्रतिनिधित्व करता है, पहचान पर विवाद नहीं करेगा, और निर्देश पर उपस्थित होगा"),
            ("PRAYER", "exempt the accused from personal appearance for ... / during the trial",
             "प्रार्थना", "अभियुक्त को ... हेतु / विचारण के दौरान व्यक्तिगत उपस्थिति से छूट दी जाए"),
        ],
        "notes": _P(["s. 228 BNSS: the Magistrate may dispense with personal attendance when issuing summons; s. 355: inquiry or trial in the accused's absence, through counsel.",
                     "Attach a medical certificate or other proof; the court may insist on presence for framing of charge and recording of statement under s. 351."],
                    ["धारा 228: समन जारी करते समय मजिस्ट्रेट व्यक्तिगत उपस्थिति से छूट दे सकता है; धारा 355: अधिवक्ता के माध्यम से अभियुक्त की अनुपस्थिति में जाँच / विचारण।",
                     "चिकित्सा प्रमाणपत्र या अन्य प्रमाण संलग्न करें; आरोप विरचन व धारा 351 के कथन हेतु उपस्थिति आवश्यक हो सकती है।"]),
    },
    "rcr_hma_9": {
        "court": "DISTRICT", "group": "Family", "party": _P("Petitioner", "याची"), "verification": _P("petition", "याचिका"),
        "label": _P("Restitution of conjugal rights (Hindu Marriage Act s. 9)", "दांपत्य अधिकारों का प्रत्यास्थापन (हिंदू विवाह अधिनियम धारा 9)"),
        "court_line": _FAMILY_LINE,
        "title": _P(_HMA()["en"] + ["PETITION UNDER SECTION 9 OF THE HINDU MARRIAGE ACT, 1955 FOR RESTITUTION OF CONJUGAL RIGHTS"],
                    _HMA()["hi"] + ["हिंदू विवाह अधिनियम, 1955 की धारा 9 के अंतर्गत दांपत्य अधिकारों के प्रत्यास्थापन हेतु याचिका"]),
        "sections": [
            ("1. The marriage", "date and place of marriage, ceremonies, status of the parties before marriage; children",
             "1. विवाह", "विवाह की तिथि व स्थान, संस्कार, विवाह पूर्व स्थिति; संतान"),
            ("2. Cohabitation and withdrawal", "where the parties last lived together; when and how the respondent withdrew from the society of the petitioner",
             "2. सहवास एवं साहचर्य से अलगाव", "पक्षकार अंतिम बार कहाँ साथ रहे; प्रत्यर्थी ने कब और कैसे याची का साहचर्य त्यागा"),
            ("3. Without reasonable excuse", "why the withdrawal is without reasonable excuse; the petitioner's efforts to resume cohabitation",
             "3. बिना युक्तियुक्त कारण", "अलगाव बिना युक्तियुक्त कारण क्यों है; साथ रहने हेतु याची के प्रयास"),
            ("4. Statutory statements", "no collusion; no unnecessary delay; no other proceeding between the parties, or its details (s. 23)",
             "4. विधिक कथन", "कोई दुरभिसंधि नहीं; अनावश्यक विलंब नहीं; पक्षकारों के बीच अन्य कार्यवाही नहीं, या उसका विवरण (धारा 23)"),
            ("5. Jurisdiction", "where the marriage was solemnised / the parties last resided / the respondent resides (s. 19)",
             "5. क्षेत्राधिकार", "जहाँ विवाह संपन्न हुआ / पक्षकार अंतिम बार साथ रहे / प्रत्यर्थी निवास करता है (धारा 19)"),
            ("PRAYER", "a decree for restitution of conjugal rights",
             "प्रार्थना", "दांपत्य अधिकारों के प्रत्यास्थापन की डिक्री"),
        ],
        "notes": _P(["The burden of proving a reasonable excuse for the withdrawal is on the spouse who withdrew (s. 9 Explanation).",
                     "Non-compliance with a restitution decree for one year is a ground for divorce (s. 13(1A)(ii)).",
                     "The Family Court will refer the parties to mediation / counselling first."],
                    ["अलगाव का युक्तियुक्त कारण सिद्ध करने का भार उस पर है जिसने साहचर्य त्यागा (धारा 9 स्पष्टीकरण)।",
                     "प्रत्यास्थापन डिक्री का एक वर्ष तक पालन न होना तलाक का आधार है (धारा 13(1A)(ii))।",
                     "कुटुम्ब न्यायालय पहले मध्यस्थता / परामर्श हेतु भेजेगा।"]),
    },
    "interim_maintenance_hma_24": {
        "court": "DISTRICT", "group": "Family", "party": _P("Applicant", "प्रार्थी"), "affidavit": True,
        "label": _P("Interim maintenance and litigation expenses (Hindu Marriage Act s. 24)",
                    "अंतरिम भरण-पोषण एवं वाद व्यय (हिंदू विवाह अधिनियम धारा 24)"),
        "court_line": _FAMILY_LINE,
        "title": _P(["In H.M. Petition No. ____ of ______", "[TO BE FILLED] ... Petitioner", "Versus", "[TO BE FILLED] ... Respondent",
                     "APPLICATION ON BEHALF OF THE [TO BE FILLED: petitioner / respondent] UNDER SECTION 24 OF THE HINDU MARRIAGE ACT, 1955 FOR MAINTENANCE PENDENTE LITE AND EXPENSES OF THE PROCEEDINGS"],
                    ["हि.वि.अ. याचिका संख्या ____ वर्ष ______ में", "[भरें] ... याची", "बनाम", "[भरें] ... प्रत्यर्थी",
                     "हिंदू विवाह अधिनियम, 1955 की धारा 24 के अंतर्गत [भरें: याची / प्रत्यर्थी] की ओर से वाद-काल भरण-पोषण एवं कार्यवाही व्यय हेतु प्रार्थना पत्र"]),
        "sections": [
            ("1. The proceeding", "the main petition, its number and stage",
             "1. कार्यवाही", "मुख्य याचिका, उसकी संख्या व प्रक्रम"),
            ("2. The applicant has no sufficient independent income", "the applicant's income, if any, and needs; children in the applicant's care",
             "2. प्रार्थी की पर्याप्त स्वतंत्र आय नहीं", "प्रार्थी की आय (यदि हो) एवं आवश्यकताएँ; प्रार्थी के संरक्षण में संतान"),
            ("3. The other party's income and status", "employment, salary, property, standard of living",
             "3. दूसरे पक्ष की आय एवं स्थिति", "नियोजन, वेतन, संपत्ति, जीवन-स्तर"),
            ("4. Amount claimed", "monthly maintenance and litigation expenses claimed, from the date of the application",
             "4. माँगी गई राशि", "मासिक भरण-पोषण एवं वाद व्यय, प्रार्थना पत्र की तिथि से"),
            ("PRAYER", "interim maintenance of Rs ... per month and litigation expenses of Rs ...",
             "प्रार्थना", "रु. ... प्रतिमाह अंतरिम भरण-पोषण एवं रु. ... वाद व्यय"),
        ],
        "notes": _P(["Both parties file the affidavit of disclosure of assets and liabilities in the form in Rajnesh v. Neha, (2021) 2 SCC 324; maintenance runs from the date of the application.",
                     "Adjust for maintenance already awarded under s. 144 BNSS or the DV Act (Rajnesh v. Neha).",
                     "Decide the application within 60 days of service of notice (s. 24 proviso)."],
                    ["दोनों पक्ष Rajnesh v. Neha, (2021) 2 SCC 324 के प्रारूप में संपत्ति एवं दायित्व प्रकटन शपथ पत्र दें; भरण-पोषण प्रार्थना पत्र की तिथि से।",
                     "धारा 144 बी.एन.एस.एस. या घरेलू हिंसा अधिनियम के अंतर्गत दिए गए भरण-पोषण का समायोजन (Rajnesh v. Neha)।",
                     "सूचना तामील से 60 दिन में निस्तारण (धारा 24 परंतुक)।"]),
    },
}

# ---------------------------------------------------------------- Tribunals and commissions (English)

_T = lambda court_line, title, label, sections, notes, party="Applicant", affidavit=True, **kw: {
    "court": "DISTRICT", "group": "Tribunals", "langs": EN, "forum": "tribunal", "party": _E(party), "affidavit": affidavit,
    "label": _E(label), "court_line": _E(court_line), "title": _E(title), "sections": sections, "notes": _E(notes), **kw}

NGT_FILING = [
    "Filing (NGT (Practice and Procedure) Rules, 2011, GSR 296(E), r. 8): in Form I (Form II where relief and compensation are "
    "claimed); in triplicate, in two compilations: No. 1 the application or appeal with the impugned order, No. 2 all other "
    "documents and annexures in paper-book form; one extra paper-book copy and an unused file-size envelope with the full "
    "address for each respondent (if there are more than five, the Registrar may allow the extra copies at the notice stage).",
    "Form (r. 13(1)-(3)): grounds concisely under distinct heads, numbered consecutively; typed in double space on one side of "
    "thick paper of good quality, miscellaneous applications included. Interim relief can be prayed in the main application.",
    "Documents (r. 13(5)-(7), r. 14): attested true copy of the impugned order, copies of the documents relied on, and an index; "
    "attested by a legal practitioner or gazetted officer and marked Annexure A1, A2, A3 ...; vakalatnama if filed by an advocate. "
    "One cause of action per application; reliefs only if consequential to one another.",
    "Fee (r. 12, as notified in 2011): Rs 1,000 where no compensation is claimed; 1% of the compensation claimed, minimum Rs 1,000, "
    "where it is; none for a person below the poverty line or an indigent person claiming compensation (unchanged by the 2017 and 2023 amendments).",
    "Reply (r. 16): in triplicate with documents in paper-book form (marked R1, R2 ...) within one month of service, verified like "
    "a written statement (O. VI r. 15 CPC), with a copy served on the applicant.",
]


TRIBUNAL_FORMATS = {
    "consumer_complaint": _T(
        "BEFORE THE [TO BE FILLED: District / State / National] CONSUMER DISPUTES REDRESSAL COMMISSION, [TO BE FILLED: place]",
        ["Consumer Complaint No. ____ of ______", "[TO BE FILLED: name, address] ... Complainant", "Versus",
         "[TO BE FILLED: name, address of the trader / service provider] ... Opposite Party(ies)",
         "COMPLAINT UNDER SECTION 35 OF THE CONSUMER PROTECTION ACT, 2019"],
        "Consumer complaint (Consumer Protection Act, 2019 s. 35)",
        [S("1. The complainant is a consumer", "goods bought / services hired for consideration, not for a commercial purpose (s. 2(7))"),
         S("2. Facts", "the transaction, amount paid, invoices, complaints made to the opposite party"),
         S("3. Deficiency / defect / unfair trade practice", "what the deficiency in service, defect in goods or unfair trade practice is"),
         S("4. Jurisdiction", "pecuniary: value of the consideration paid; territorial: where the complainant resides or works, or the opposite party carries on business (s. 34)"),
         S("5. Limitation", "cause of action arose on ...; complaint within two years (s. 69)"),
         S("6. Fee", "fee paid under r. 7 of the CDRC Rules on the consideration paid"),
         S("PRAYER", "lettered reliefs under s. 39: refund, replacement, compensation, costs ...")],
        ["Pecuniary jurisdiction (2021 Rules): District up to Rs 50 lakh of consideration paid; State above Rs 50 lakh up to Rs 2 crore; National above Rs 2 crore.",
         "File online on e-Daakhil where available; the fee follows the consideration paid (court-fee calculator).",
         "Limitation: two years from the cause of action (s. 69); delay can be condoned on sufficient cause."],
        party="Complainant"),
    "ibc_7": _T(
        "BEFORE THE NATIONAL COMPANY LAW TRIBUNAL, [TO BE FILLED] BENCH, AT [TO BE FILLED]",
        ["C.P. (IB) No. ____ of ______", "IN THE MATTER OF:", "[TO BE FILLED: financial creditor] ... Applicant / Financial Creditor",
         "Versus", "[TO BE FILLED: corporate debtor, CIN] ... Respondent / Corporate Debtor",
         "APPLICATION UNDER SECTION 7 OF THE INSOLVENCY AND BANKRUPTCY CODE, 2016 READ WITH RULE 4 OF THE INSOLVENCY AND "
         "BANKRUPTCY (APPLICATION TO ADJUDICATING AUTHORITY) RULES, 2016 (FORM 1)"],
        "Insolvency application by a financial creditor (IBC s. 7, Form 1)",
        [S("PART I: PARTICULARS OF THE APPLICANT", "name, identification number, registered office, authorised representative and authority"),
         S("PART II: PARTICULARS OF THE CORPORATE DEBTOR", "name, CIN, date of incorporation, authorised and paid-up capital, registered office, key managerial personnel"),
         S("PART III: PARTICULARS OF THE PROPOSED INTERIM RESOLUTION PROFESSIONAL", "name, address, IBBI registration number; written consent in Form 2"),
         S("PART IV: PARTICULARS OF THE FINANCIAL DEBT", "total amount disbursed, dates; amount claimed to be in default and the date of default, with workings"),
         S("PART V: PARTICULARS OF THE FINANCIAL DEBT (DOCUMENTS, RECORDS AND EVIDENCE OF DEFAULT)", "security, record of default with an information utility, loan documents, statements of account, certificate under the Bankers' Books Evidence Act")],
        ["Fee: Rs 25,000 (Schedule to the AA Rules). Minimum default: Rs 1 crore (notification of 24.03.2020).",
         "Limitation: three years from the date of default (Art. 137; B.K. Educational Services v. Parag Gupta, (2019) 11 SCC 633); acknowledgments under s. 18 extend it.",
         "Attach Form 2 (IRP consent), the record of default from the information utility where available, and serve a copy on the corporate debtor and IBBI before filing."],
        prayer_formula=False, opening=False),
    "ibc_9": _T(
        "BEFORE THE NATIONAL COMPANY LAW TRIBUNAL, [TO BE FILLED] BENCH, AT [TO BE FILLED]",
        ["C.P. (IB) No. ____ of ______", "IN THE MATTER OF:", "[TO BE FILLED: operational creditor] ... Applicant / Operational Creditor",
         "Versus", "[TO BE FILLED: corporate debtor, CIN] ... Respondent / Corporate Debtor",
         "APPLICATION UNDER SECTION 9 OF THE INSOLVENCY AND BANKRUPTCY CODE, 2016 READ WITH RULE 6 OF THE INSOLVENCY AND "
         "BANKRUPTCY (APPLICATION TO ADJUDICATING AUTHORITY) RULES, 2016 (FORM 5)"],
        "Insolvency application by an operational creditor (IBC s. 9, Form 5)",
        [S("PART I: PARTICULARS OF THE APPLICANT", "name, identification number, address, authorised representative"),
         S("PART II: PARTICULARS OF THE CORPORATE DEBTOR", "name, CIN, registered office"),
         S("PART III: PARTICULARS OF THE PROPOSED INTERIM RESOLUTION PROFESSIONAL (IF ANY)", "name, IBBI registration number; Form 2 consent"),
         S("PART IV: PARTICULARS OF THE OPERATIONAL DEBT", "invoices, total debt, amount in default and the date of default, with workings"),
         S("PART V: DEMAND NOTICE AND DOCUMENTS", "the s. 8 demand notice / invoice (Form 3 / 4) and date of delivery; affidavit that no notice of dispute was received within 10 days; bank certificate that no payment was received")],
        ["Serve the s. 8 demand notice first and wait 10 days; a pre-existing dispute defeats the application (Mobilox Innovations v. Kirusa Software, (2018) 1 SCC 353).",
         "Fee: Rs 2,000. Minimum default: Rs 1 crore.",
         "Attach the affidavit under s. 9(3)(b) and the certificate of the financial institution under s. 9(3)(c), where available."],
        prayer_formula=False, opening=False),
    "nclt_241": _T(
        "BEFORE THE NATIONAL COMPANY LAW TRIBUNAL, [TO BE FILLED] BENCH, AT [TO BE FILLED]",
        ["Company Petition No. ____ of ______", "IN THE MATTER OF:", "[TO BE FILLED: member(s)] ... Petitioner(s)", "Versus",
         "[TO BE FILLED: company and others] ... Respondent(s)",
         "PETITION UNDER SECTIONS 241 AND 242 OF THE COMPANIES ACT, 2013 (OPPRESSION AND MISMANAGEMENT), FORM NCLT-1"],
        "Oppression and mismanagement petition (Companies Act ss. 241-242)",
        [S("1. The company", "name, CIN, registered office, capital structure, shareholding"),
         S("2. Eligibility under section 244", "the petitioners' shareholding (one-tenth of members / issued capital) or the waiver applied for"),
         S("3. Facts", "numbered paragraphs: the acts complained of"),
         S("4. Oppression / mismanagement", "how the affairs are conducted in a manner prejudicial or oppressive (s. 241(1)), with each act"),
         S("5. Grounds", "lettered grounds"),
         S("PRAYER", "orders under s. 242(2): regulation of the conduct of affairs, removal of directors, purchase of shares ...")],
        ["Fee: Rs 10,000 (NCLT Rules, Schedule of Fees). A waiver of the s. 244 threshold is a separate application (Rs 2,500).",
         "Annex the documents listed in Annexure B of the NCLT Rules and the board resolution / authority."],
        party="Petitioner"),
    "drt_oa": _T(
        "BEFORE THE DEBTS RECOVERY TRIBUNAL, [TO BE FILLED], AT [TO BE FILLED]",
        ["Original Application No. ____ of ______", "[TO BE FILLED: bank / financial institution] ... Applicant", "Versus",
         "[TO BE FILLED: borrower and guarantors] ... Defendant(s)",
         "APPLICATION UNDER SECTION 19 OF THE RECOVERY OF DEBTS AND BANKRUPTCY ACT, 1993"],
        "Recovery application by a bank (RDB Act s. 19)",
        [S("1. Particulars of the applicant", "name, address for service, authorised officer and authority"),
         S("2. Particulars of the defendants", "borrower, guarantors, mortgagors, addresses"),
         S("3. Jurisdiction", "the defendants reside / carry on business / cause of action within the jurisdiction; debt of Rs 20 lakh or more"),
         S("4. Limitation", "acknowledgments and why the application is within time"),
         S("5. Facts", "sanction, documents executed, disbursement, security, default, recall notice"),
         S("6. Debt due", "principal, interest, rate, as on date, with the statement of account certified under the Bankers' Books Evidence Act"),
         S("7. Interim relief", "attachment / injunction against alienation of assets, if sought (s. 19(12)-(13))"),
         S("PRAYER", "a recovery certificate for Rs ... with interest at ... from ... till realisation, and costs")],
        ["Fee under r. 7 of the DRT (Procedure) Rules: Rs 12,000 up to Rs 10 lakh, plus Rs 1,000 a lakh above, maximum Rs 1,50,000 (court-fee calculator).",
         "Disclose the properties and assets of the defendants known to the bank, as the application form requires.",
         "File the documents in a paper book with an index, as the DRT Rules require."]),
    "sarfaesi_17": _T(
        "BEFORE THE DEBTS RECOVERY TRIBUNAL, [TO BE FILLED], AT [TO BE FILLED]",
        ["Securitisation Application No. ____ of ______", "[TO BE FILLED: borrower / aggrieved person] ... Applicant", "Versus",
         "[TO BE FILLED: secured creditor, authorised officer] ... Respondent(s)",
         "APPLICATION UNDER SECTION 17 OF THE SARFAESI ACT, 2002 AGAINST THE MEASURES TAKEN UNDER SECTION 13(4)"],
        "SARFAESI application against measures taken (s. 17)",
        [S("1. The measures challenged", "possession notice / sale notice / possession taken on ..., under s. 13(4), and the property"),
         S("2. Notices", "the s. 13(2) demand notice, the applicant's objections, and the secured creditor's reply under s. 13(3A)"),
         S("3. Limitation", "measures taken on ...; application within 45 days (s. 17(1))"),
         S("4. Grounds", "lettered grounds: account not an NPA as per RBI norms, defective notice, valuation, sale notice under r. 8 / 9 of the Security Interest Rules ..."),
         S("5. Interim relief", "stay of the sale / dispossession, with the deposit offered"),
         S("PRAYER", "declare the measures invalid and restore possession (s. 17(3)) ...")],
        ["Fee: Security Interest (Enforcement) Rules r. 13, by the amount of debt (court-fee calculator).",
         "45 days from the date the measure was taken.",
         "No pre-deposit is required at the DRT; the appeal to the DRAT (s. 18) needs a 50% pre-deposit (reducible to 25%)."]),
    "cat_oa": _T(
        "BEFORE THE CENTRAL ADMINISTRATIVE TRIBUNAL, [TO BE FILLED] BENCH, AT [TO BE FILLED]",
        ["Original Application No. ____ of ______", "[TO BE FILLED: name, designation, address] ... Applicant", "Versus",
         "Union of India through [TO BE FILLED] and others ... Respondent(s)",
         "APPLICATION UNDER SECTION 19 OF THE ADMINISTRATIVE TRIBUNALS ACT, 1985"],
        "Original application to the Administrative Tribunal (AT Act s. 19)",
        [S("1. Particulars of the order against which the application is made", "order number, date, authority, subject"),
         S("2. Jurisdiction of the Tribunal", "the matter is a service matter within s. 14 and within this Bench's territory"),
         S("3. Limitation", "within one year of the final order (s. 21), or the delay explained"),
         S("4. Facts of the case", "numbered paragraphs"),
         S("5. Grounds for relief with legal provisions", "lettered grounds with the rules relied on"),
         S("6. Details of remedies exhausted", "the representation / appeal made and its result (s. 20)"),
         S("7. Matter not previously filed or pending", "declaration that it is not pending before any court or tribunal"),
         S("8. Reliefs sought", "the main reliefs"),
         S("9. Interim order, if any, prayed for", "with reasons"),
         S("10. Particulars of the postal order / fee", "number, date, amount")],
        ["The application follows Form I of the CAT (Procedure) Rules, 1987, para by para; these headings follow it.",
         "Remedies under the service rules must be exhausted first (s. 20).",
         "Filing (CAT (Procedure) Rules, 1987, r. 4): in Form I, in person, by an agent or an advocate, or by registered post A/D "
         "to the Registrar of the Bench; in triplicate in paper-book form with an unused file-size envelope bearing the full address "
         "of the respondent; one extra paper-book copy and envelope for each further respondent (if more than five, the Registrar "
         "may allow them at the notice stage). Several applicants with a common interest may file one application with leave (r. 4(5)).",
         "Form (r. 8): grounds concisely under distinct heads, numbered consecutively; typed in double space on one side of thick "
         "paper of good quality, miscellaneous applications included. Interim relief can be prayed in the main application.",
         "Paper-book (r. 9): attested true copy of the impugned order, copies of the documents relied on, and an index; attested by "
         "a legal practitioner or gazetted officer and marked Annexure A1, A2, A3 ...; vakalatnama if filed by an advocate. One "
         "cause of action; reliefs only if consequential to one another (r. 10).",
         "Fee (r. 7): Rs 50 by crossed demand draft or crossed Indian Postal Order in favour of the Registrar of the Bench; Rs 50 also "
         "for a joint application or one by an association; the Tribunal may exempt an indigent applicant.",
         "Defects (r. 5(3), proviso of 2014): time allowed by the Registrar to cure defects cannot exceed thirty days. Reply (r. 12): "
         "in triplicate with documents in paper-book form (R1, R2 ...) within one month of service, verified like a written statement.",
         "Read from the official CAT (Procedure) Rules, 1987 (GSR 17(E)) and the amendments of 1991, 1994, 1996 and 2014 on India Code; the 1988 and Sept. 1991 amendments (GSR 1000(E), GSR 557(E)) were not available to check."],
        prayer_formula=False),
    "rera_complaint": _T(
        "BEFORE THE [TO BE FILLED: Real Estate Regulatory Authority / Adjudicating Officer], [TO BE FILLED: State]",
        ["Complaint No. ____ of ______", "[TO BE FILLED: allottee] ... Complainant", "Versus",
         "[TO BE FILLED: promoter] ... Respondent",
         "COMPLAINT UNDER SECTION 31 [TO BE FILLED: read with section 71] OF THE REAL ESTATE (REGULATION AND DEVELOPMENT) ACT, 2016"],
        "RERA complaint by an allottee (RERA s. 31)",
        [S("1. The project", "name, RERA registration number, location"),
         S("2. The allotment", "unit, agreement for sale, consideration paid, schedule of payments"),
         S("3. Violation", "the provision of the Act, rules or regulations violated: delay in possession (s. 18), structural defect (s. 14(3)) ..."),
         S("4. Facts", "numbered paragraphs"),
         S("PRAYER", "refund with interest / interest for every month of delay / possession / compensation (before the Adjudicating Officer under s. 71)")],
        ["Each State's rules prescribe the complaint form (e.g. Form M for the Authority, Form N for the Adjudicating Officer) and fee: check the State RERA website.",
         "Compensation is decided by the Adjudicating Officer (ss. 71-72); refund and interest by the Authority (Newtech Promoters v. State of U.P., (2021) 18 SCC 1)."],
        party="Complainant"),
    # --- appeals and applications added 24.12.2026; every period and deposit below is read from the section's text
    "nclat_ibc_61": _T(
        "BEFORE THE NATIONAL COMPANY LAW APPELLATE TRIBUNAL, [TO BE FILLED: Principal Bench, New Delhi / Chennai Bench]",
        ["Company Appeal (AT) (Insolvency) No. ____ of ______", "IN THE MATTER OF:", "[TO BE FILLED] ... Appellant", "Versus",
         "[TO BE FILLED] ... Respondent(s)",
         "APPEAL UNDER SECTION 61 OF THE INSOLVENCY AND BANKRUPTCY CODE, 2016 AGAINST THE ORDER DATED [TO BE FILLED] PASSED BY "
         "THE NATIONAL COMPANY LAW TRIBUNAL, [TO BE FILLED] BENCH IN [TO BE FILLED: C.P. (IB) / I.A. No.]"],
        "Appeal to the NCLAT under the IBC (s. 61)",
        [S("1. The order appealed against", "date, Bench, case number; the date the appellant received or could obtain a copy"),
         S("2. Limitation", "appeal within 30 days; delay of up to 15 days more only on sufficient cause (s. 61(2)) - the NCLAT cannot condone beyond that"),
         S("3. Facts", "numbered paragraphs: the application before the Adjudicating Authority and what it decided"),
         S("4. Grounds", "lettered grounds; against approval of a resolution plan, only the grounds in s. 61(3); against a liquidation order, material irregularity or fraud (s. 61(4))"),
         S("5. Interim relief", "stay of the impugned order, if sought, with reasons"),
         S("PRAYER", "set aside / modify the order dated ...; costs")],
        ["Limitation runs from the date of the order; the outer limit is 30 + 15 days (s. 61(2)).",
         "Fee: NCLAT Rules, 2016, Schedule of Fees (court-fee calculator).",
         "File the impugned order, the application below and its annexures in a paper book with an index."],
        party="Appellant"),
    "nclat_421": _T(
        "BEFORE THE NATIONAL COMPANY LAW APPELLATE TRIBUNAL, [TO BE FILLED: Principal Bench, New Delhi / Chennai Bench]",
        ["Company Appeal (AT) No. ____ of ______", "[TO BE FILLED] ... Appellant", "Versus", "[TO BE FILLED] ... Respondent(s)",
         "APPEAL UNDER SECTION 421 OF THE COMPANIES ACT, 2013 AGAINST THE ORDER DATED [TO BE FILLED] OF THE NATIONAL COMPANY LAW "
         "TRIBUNAL, [TO BE FILLED] BENCH IN [TO BE FILLED: C.P. No.]"],
        "Appeal to the NCLAT under the Companies Act (s. 421)",
        [S("1. The order appealed against", "date, Bench, case number, and the date a copy was made available to the appellant"),
         S("2. Not a consent order", "no appeal lies from an order made with the consent of parties (s. 421(2))"),
         S("3. Limitation", "45 days from the date a copy was made available; a further 45 days on sufficient cause (s. 421(3))"),
         S("4. Facts", "numbered paragraphs"),
         S("5. Grounds", "lettered grounds"),
         S("PRAYER", "set aside / modify the order dated ...; interim stay, if sought; costs")],
        ["Fee: NCLAT Rules, 2016, Schedule of Fees (court-fee calculator).",
         "Limitation counts from the date a copy of the order is made available, not the date of the order."],
        party="Appellant"),
    "drat_20": _T(
        "BEFORE THE DEBTS RECOVERY APPELLATE TRIBUNAL, AT [TO BE FILLED]",
        ["Appeal No. ____ of ______", "[TO BE FILLED] ... Appellant", "Versus", "[TO BE FILLED] ... Respondent(s)",
         "APPEAL UNDER SECTION 20 OF THE RECOVERY OF DEBTS AND BANKRUPTCY ACT, 1993 AGAINST THE ORDER DATED [TO BE FILLED] OF "
         "THE DEBTS RECOVERY TRIBUNAL, [TO BE FILLED] IN O.A. No. [TO BE FILLED]"],
        "Appeal to the DRAT against a DRT order (RDB Act s. 20)",
        [S("1. The order appealed against", "date, DRT, O.A. number, and the date the appellant received a copy"),
         S("2. Limitation", "30 days from receipt of the copy; delay condonable on sufficient cause (s. 20(3))"),
         S("3. Deposit", "an appeal by the person from whom the debt is due needs a deposit of 50% of the debt determined by the DRT, which the DRAT may reduce to not less than 25% (s. 21); state the deposit made or the application for reduction"),
         S("4. Facts", "numbered paragraphs"),
         S("5. Grounds", "lettered grounds"),
         S("PRAYER", "set aside / modify the order dated ...; waiver or reduction of the deposit under s. 21, if sought")],
        ["No appeal lies from an order made with the consent of parties (s. 20(2)).",
         "Fee: DRAT (Procedure) Rules, 1994, r. 8 (court-fee calculator)."],
        party="Appellant"),
    "drat_sarfaesi_18": _T(
        "BEFORE THE DEBTS RECOVERY APPELLATE TRIBUNAL, AT [TO BE FILLED]",
        ["Appeal No. ____ of ______", "[TO BE FILLED] ... Appellant", "Versus", "[TO BE FILLED] ... Respondent(s)",
         "APPEAL UNDER SECTION 18 OF THE SARFAESI ACT, 2002 AGAINST THE ORDER DATED [TO BE FILLED] OF THE DEBTS RECOVERY "
         "TRIBUNAL, [TO BE FILLED] IN S.A. No. [TO BE FILLED]"],
        "SARFAESI appeal to the DRAT (s. 18)",
        [S("1. The order appealed against", "date, DRT, S.A. number, and the date of receipt of the order"),
         S("2. Limitation", "30 days from receipt of the DRT's order (s. 18(1))"),
         S("3. Pre-deposit", "a borrower must deposit 50% of the debt claimed by the secured creditor or determined by the DRT, whichever is less; the DRAT may reduce it to not less than 25% (s. 18(1), second and third provisos)"),
         S("4. Facts", "numbered paragraphs"),
         S("5. Grounds", "lettered grounds"),
         S("PRAYER", "set aside the order dated ... and the measures under s. 13(4); reduction of the pre-deposit, if sought")],
        ["Fee: DRAT (Procedure) Rules (different fees for a borrower and others, s. 18(1) first proviso): check the current amount.",
         "The appeal is heard under the RDB Act and its rules, as far as may be (s. 18(2))."],
        party="Appellant"),
    "consumer_appeal_41": _T(
        "BEFORE THE [TO BE FILLED: State] STATE CONSUMER DISPUTES REDRESSAL COMMISSION, AT [TO BE FILLED]",
        ["First Appeal No. ____ of ______", "[TO BE FILLED] ... Appellant", "Versus", "[TO BE FILLED] ... Respondent(s)",
         "APPEAL UNDER SECTION 41 OF THE CONSUMER PROTECTION ACT, 2019 AGAINST THE ORDER DATED [TO BE FILLED] OF THE DISTRICT "
         "CONSUMER DISPUTES REDRESSAL COMMISSION, [TO BE FILLED] IN COMPLAINT No. [TO BE FILLED]"],
        "Consumer appeal to the State Commission (CPA s. 41)",
        [S("1. The order appealed against", "date, District Commission, complaint number, what it directed"),
         S("2. Limitation", "45 days from the date of the order; later only on sufficient cause (s. 41)"),
         S("3. Deposit", "an appellant required to pay any amount under the order must deposit 50% of it before the appeal is entertained (s. 41, second proviso)"),
         S("4. Facts", "numbered paragraphs"),
         S("5. Grounds", "lettered grounds of fact and law"),
         S("PRAYER", "set aside / modify the order dated ...; stay of execution, if sought")],
        ["No appeal lies from an order under s. 81(1) on a settlement by mediation (s. 41, third proviso).",
         "File on e-Daakhil / e-Jagriti where available; fee as prescribed by the CDRC Rules."],
        party="Appellant"),
    "consumer_appeal_51": _T(
        "BEFORE THE NATIONAL CONSUMER DISPUTES REDRESSAL COMMISSION, NEW DELHI",
        ["First Appeal No. ____ of ______", "[TO BE FILLED] ... Appellant", "Versus", "[TO BE FILLED] ... Respondent(s)",
         "APPEAL UNDER SECTION 51 OF THE CONSUMER PROTECTION ACT, 2019 AGAINST THE ORDER DATED [TO BE FILLED] OF THE "
         "[TO BE FILLED] STATE CONSUMER DISPUTES REDRESSAL COMMISSION IN [TO BE FILLED: complaint / appeal No.]"],
        "Consumer appeal to the National Commission (CPA s. 51)",
        [S("1. The order appealed against", "date, State Commission, case number; whether passed in its original jurisdiction (s. 47(1)(a)(i) or (ii)) or in appeal"),
         S("2. Limitation", "30 days from the date of the order; later only on sufficient cause (s. 51(1))"),
         S("3. Deposit", "50% of the amount the appellant is required to pay under the order (s. 51(1), second proviso)"),
         S("4. Substantial question of law", "for an appeal from an order passed in appeal: state it precisely (s. 51(2)-(3))"),
         S("5. Facts", "numbered paragraphs"),
         S("6. Grounds", "lettered grounds"),
         S("PRAYER", "set aside / modify the order dated ...")],
        ["An appeal from an order passed in appeal lies only if the National Commission is satisfied that a substantial question of law is involved (s. 51(2), (4)).",
         "An appeal may lie from an ex parte order of the State Commission (s. 51(5))."],
        party="Appellant"),
    "ngt_application": _T(
        "BEFORE THE NATIONAL GREEN TRIBUNAL, [TO BE FILLED: Principal Bench, New Delhi / Zonal Bench]",
        ["Original Application No. ____ of ______", "[TO BE FILLED] ... Applicant", "Versus", "[TO BE FILLED] ... Respondent(s)",
         "APPLICATION UNDER SECTIONS 14 AND 15 READ WITH SECTION 18 OF THE NATIONAL GREEN TRIBUNAL ACT, 2010"],
        "Original application to the NGT (NGT Act ss. 14, 15, 18)",
        [S("1. The applicant", "who the applicant is and why entitled to apply (s. 18(2): person injured, owner of the property, legal representatives, person aggrieved, representative body ...)"),
         S("2. Substantial question relating to environment", "the question, and the enactment in Schedule I under which it arises (s. 14(1))"),
         S("3. Limitation", "six months from when the cause of action first arose; 60 days more on sufficient cause (s. 14(3)); for compensation, relief or restitution under s. 15, five years, with 60 days more on sufficient cause (s. 15(3))"),
         S("4. Facts", "numbered paragraphs with the site, the activity, its effect, and the representations made"),
         S("5. Grounds", "lettered grounds; the precautionary and polluter-pays principles (s. 20)"),
         S("PRAYER", "directions to stop / remedy the activity; relief, compensation or restitution under s. 15; costs")],
        ["The Tribunal applies sustainable development, the precautionary principle and the polluter-pays principle (s. 20).",
         *NGT_FILING]),
    "ngt_appeal_16": _T(
        "BEFORE THE NATIONAL GREEN TRIBUNAL, [TO BE FILLED: Principal Bench, New Delhi / Zonal Bench]",
        ["Appeal No. ____ of ______", "[TO BE FILLED] ... Appellant", "Versus", "[TO BE FILLED] ... Respondent(s)",
         "APPEAL UNDER SECTION 16 OF THE NATIONAL GREEN TRIBUNAL ACT, 2010 AGAINST [TO BE FILLED: the order / environmental clearance / direction] DATED [TO BE FILLED]"],
        "Appeal to the NGT (NGT Act s. 16)",
        [S("1. The order appealed against", "which clause of s. 16 it falls under (e.g. (h) environmental clearance, (g) direction under s. 5 of the Environment (Protection) Act), authority, date"),
         S("2. Limitation", "30 days from communication of the order; 60 days more on sufficient cause (s. 16)"),
         S("3. Facts", "numbered paragraphs"),
         S("4. Grounds", "lettered grounds"),
         S("PRAYER", "set aside / quash the order ...; interim stay, if sought")],
        NGT_FILING,
        party="Appellant"),
    "itat_appeal": _T(
        "BEFORE THE INCOME-TAX APPELLATE TRIBUNAL, [TO BE FILLED] BENCH, [TO BE FILLED]",
        ["I.T.A. No. ____ / [TO BE FILLED: place] / ______", "Tax year: [TO BE FILLED]", "[TO BE FILLED: assessee, PAN] ... Appellant",
         "Versus", "[TO BE FILLED: Assessing Officer] ... Respondent",
         "APPEAL UNDER SECTION 362 OF THE INCOME-TAX ACT, 2025 AGAINST THE ORDER DATED [TO BE FILLED] OF [TO BE FILLED: the Commissioner (Appeals) / authority]"],
        "Appeal to the ITAT (Income-tax Act, 2025 s. 362)",
        [S("1. The order appealed against", "which clause of s. 362(1) it falls under, authority, date, and the date of communication"),
         S("2. Limitation", "two months from the end of the month in which the order is communicated (s. 362(3)); delay condonable on sufficient cause (s. 362(5))"),
         S("3. Fee", "Rs 500 if the total income computed is Rs 1 lakh or less; Rs 1,500 if above Rs 1 lakh up to Rs 2 lakh; above that, 1% of the assessed income, maximum Rs 10,000 (s. 362(6)); see the section for other appeals"),
         S("4. Grounds of appeal", "numbered, concise grounds, each a separate point of fact or law"),
         S("5. Statement of facts", "short, in order, with the assessment and appeal history"),
         S("PRAYER", "the additions / disallowances to be deleted, the order set aside")],
        ["The appeal is in the prescribed form, verified as the Rules require (s. 362(6)): check the form number under the Income-tax Rules made under the 2025 Act.",
         "For a year assessed under the Income-tax Act, 1961, check the savings clause (s. 536) for which Act governs the appeal.",
         "File the impugned order, the assessment order and the grounds before the Commissioner (Appeals)."],
        party="Appellant", affidavit=False),
    "cestat_customs": _T(
        "BEFORE THE CUSTOMS, EXCISE AND SERVICE TAX APPELLATE TRIBUNAL, [TO BE FILLED] BENCH, [TO BE FILLED]",
        ["Customs Appeal No. ____ of ______", "[TO BE FILLED] ... Appellant", "Versus",
         "Commissioner of Customs, [TO BE FILLED] ... Respondent",
         "APPEAL UNDER SECTION 129A OF THE CUSTOMS ACT, 1962 AGAINST ORDER-IN-ORIGINAL / ORDER-IN-APPEAL No. [TO BE FILLED] DATED [TO BE FILLED]"],
        "Customs appeal to the CESTAT (Customs Act s. 129A)",
        [S("1. The order appealed against", "which clause of s. 129A(1) it falls under, number, date, authority, date of communication"),
         S("2. Appeal lies", "not barred by the first proviso to s. 129A(1) (baggage, short-landed goods, drawback go to the Central Government in revision)"),
         S("3. Limitation", "three months from communication of the order (s. 129A(3))"),
         S("4. Pre-deposit", "7.5% of the duty, or of the penalty where only penalty is in dispute, against an order of a Principal Commissioner / Commissioner; 10% against an order of the Commissioner (Appeals); at most Rs 10 crore (s. 129E)"),
         S("5. Facts", "numbered paragraphs"),
         S("6. Grounds", "lettered grounds"),
         S("PRAYER", "set aside the order, with consequential relief")],
        ["Fee: Customs Act s. 129A(6), by the amount of duty and penalty: check the current figures.",
         "Cross-objections by the other side within 45 days of the notice of appeal (s. 129A(4))."],
        party="Appellant", affidavit=False),
    "gstat_112": _T(
        "BEFORE THE GOODS AND SERVICES TAX APPELLATE TRIBUNAL, [TO BE FILLED: Principal / State] BENCH, [TO BE FILLED]",
        ["Appeal No. ____ of ______", "[TO BE FILLED: appellant, GSTIN] ... Appellant", "Versus", "[TO BE FILLED] ... Respondent",
         "APPEAL UNDER SECTION 112 OF THE CENTRAL GOODS AND SERVICES TAX ACT, 2017 AGAINST THE ORDER DATED [TO BE FILLED] PASSED UNDER SECTION [TO BE FILLED: 107 / 108]"],
        "GST appeal to the Appellate Tribunal (CGST Act s. 112)",
        [S("1. The order appealed against", "passed under s. 107 or s. 108, authority, date, date of communication"),
         S("2. Limitation", "three months from communication, or the date notified for filing before the Tribunal, whichever is later (s. 112(1)); three months more on sufficient cause (s. 112(6))"),
         S("3. Pre-deposit", "the admitted amount in full, and 10% of the remaining tax in dispute, besides the amount paid under s. 107(6), subject to Rs 20 crore (s. 112(8))"),
         S("4. Facts", "numbered paragraphs"),
         S("5. Grounds", "lettered grounds"),
         S("PRAYER", "set aside / modify the order ...")],
        ["The Tribunal may refuse to admit an appeal where the tax, ITC, fine, fee or penalty involved does not exceed Rs 50,000 (s. 112(2)).",
         "Recovery of the balance is deemed stayed once the pre-deposit is paid (s. 112(9)).",
         "Form and fee: CGST Rules (GST APL-05): check the current rule."],
        party="Appellant", affidavit=False),
    "sat_15t": _T(
        "BEFORE THE SECURITIES APPELLATE TRIBUNAL, MUMBAI",
        ["Appeal No. ____ of ______", "[TO BE FILLED] ... Appellant", "Versus",
         "[TO BE FILLED: Securities and Exchange Board of India / IRDAI / PFRDA] ... Respondent",
         "APPEAL UNDER SECTION 15T OF THE SECURITIES AND EXCHANGE BOARD OF INDIA ACT, 1992 AGAINST THE ORDER DATED [TO BE FILLED]"],
        "Appeal to the Securities Appellate Tribunal (SEBI Act s. 15T)",
        [S("1. The order appealed against", "order of SEBI / its adjudicating officer / IRDAI / PFRDA, date, and the date a copy was received"),
         S("2. Limitation", "45 days from receipt of the copy; later on sufficient cause (s. 15T(3))"),
         S("3. Facts", "numbered paragraphs"),
         S("4. Grounds", "lettered grounds"),
         S("PRAYER", "set aside / modify the order ...; stay, if sought")],
        ["Form and fee: SAT (Procedure) Rules: check the current amount."],
        party="Appellant"),
    "aptel_111": _T(
        "BEFORE THE APPELLATE TRIBUNAL FOR ELECTRICITY, NEW DELHI",
        ["Appeal No. ____ of ______", "[TO BE FILLED] ... Appellant", "Versus",
         "[TO BE FILLED: State / Central Electricity Regulatory Commission and others] ... Respondent(s)",
         "APPEAL UNDER SECTION 111 OF THE ELECTRICITY ACT, 2003 AGAINST THE ORDER DATED [TO BE FILLED]"],
        "Appeal to the Appellate Tribunal for Electricity (Electricity Act s. 111)",
        [S("1. The order appealed against", "of the Appropriate Commission or an adjudicating officer (not under s. 127), date, date of receipt of a copy"),
         S("2. Limitation", "45 days from receipt of the copy; later on sufficient cause (s. 111(2))"),
         S("3. Deposit", "against a penalty levied by an adjudicating officer, deposit the penalty, unless the Tribunal dispenses with it for undue hardship (s. 111(1) provisos)"),
         S("4. Facts", "numbered paragraphs"),
         S("5. Grounds", "lettered grounds"),
         S("PRAYER", "set aside / modify the order ...")],
        ["The appeal is verified as prescribed, with the fee prescribed (s. 111(2)): check the APTEL rules."],
        party="Appellant"),
    "reat_44": _T(
        "BEFORE THE [TO BE FILLED: State] REAL ESTATE APPELLATE TRIBUNAL, AT [TO BE FILLED]",
        ["Appeal No. ____ of ______", "[TO BE FILLED] ... Appellant", "Versus", "[TO BE FILLED] ... Respondent(s)",
         "APPEAL UNDER SECTION 44 OF THE REAL ESTATE (REGULATION AND DEVELOPMENT) ACT, 2016 AGAINST THE ORDER DATED [TO BE FILLED] OF THE [TO BE FILLED: Authority / Adjudicating Officer]"],
        "Appeal to the Real Estate Appellate Tribunal (RERA s. 44)",
        [S("1. The order appealed against", "direction, order or decision of the Authority or the Adjudicating Officer, date, date a copy was received"),
         S("2. Limitation", "60 days from receipt of the copy; later on sufficient cause (s. 44(2))"),
         S("3. Deposit by a promoter", "a promoter appealing must first deposit at least 30% of the penalty (or a higher percentage the Tribunal fixes), or the total amount payable to the allottee with interest and compensation, or both (s. 43(5) proviso)"),
         S("4. Facts", "numbered paragraphs"),
         S("5. Grounds", "lettered grounds"),
         S("PRAYER", "set aside / modify the order ...")],
        ["Form and fee: the State's RERA rules: check them."],
        party="Appellant"),
    "mact_166": _T(
        "BEFORE THE MOTOR ACCIDENT CLAIMS TRIBUNAL, [TO BE FILLED], AT [TO BE FILLED]",
        ["M.A.C.P. No. ____ of ______", "[TO BE FILLED: claimant(s)] ... Claimant(s)", "Versus",
         "1. [TO BE FILLED: driver]  2. [TO BE FILLED: owner]  3. [TO BE FILLED: insurer] ... Respondents",
         "CLAIM PETITION UNDER SECTION 166 OF THE MOTOR VEHICLES ACT, 1988"],
        "Claim petition for compensation (MV Act s. 166)",
        [S("1. The claimants", "who they are: injured person, owner of the property, or the legal representatives of the deceased (all of them, or the rest impleaded) (s. 166(1))"),
         S("2. The accident", "date, time, place, vehicles with registration numbers, FIR number and police station"),
         S("3. Jurisdiction", "where the accident occurred, or where the claimant resides or carries on business, or where the respondent resides (s. 166(2))"),
         S("4. Limitation", "within six months of the accident; up to twelve months more on sufficient cause (s. 166(3) and proviso, as amended): check the provision in force"),
         S("5. Injuries / death", "medical treatment, disability, age, occupation and income of the injured or deceased, dependants"),
         S("6. Insurance", "policy number and insurer of the offending vehicle"),
         S("7. Compensation claimed", "heads: loss of dependency / income, medical expenses, pain and suffering, loss of estate, consortium, funeral expenses (Pranay Sethi, 2017)"),
         S("PRAYER", "award of Rs ... with interest from the date of the petition, jointly and severally against the respondents")],
        ["The State's Motor Vehicles Rules prescribe the claim form and the documents: FIR, post-mortem / medical records, income proof.",
         "A claim lapses if the claimant accepts compensation under s. 164 through the insurer's procedure in s. 149 (s. 166(1), second proviso)."],
        party="Claimant"),
    "irc_53_6": _T(
        "BEFORE THE INDUSTRIAL TRIBUNAL, [TO BE FILLED], AT [TO BE FILLED]",
        ["Industrial Dispute No. ____ of ______", "[TO BE FILLED: workman / trade union] ... Applicant", "Versus",
         "[TO BE FILLED: employer] ... Respondent",
         "APPLICATION UNDER SECTION 53(6) OF THE INDUSTRIAL RELATIONS CODE, 2020"],
        "Application to the Industrial Tribunal after failed conciliation (IR Code s. 53(6))",
        [S("1. The parties", "the workman / union and the employer, the industrial establishment"),
         S("2. The industrial dispute", "what it is about: termination, wages, retrenchment ..."),
         S("3. Conciliation", "proceedings before the conciliation officer, and the failure report under s. 53(4) received on ..."),
         S("4. Limitation", "within 90 days of receipt of the conciliation officer's report (s. 53(6))"),
         S("5. Facts", "numbered paragraphs"),
         S("6. Grounds", "lettered grounds"),
         S("PRAYER", "reinstatement with back wages / the relief claimed")],
        ["The application is in the form prescribed under the Code's rules (Central or State, as the appropriate Government is): check it.",
         "Conciliation cannot be held after two years from the date the dispute arose (s. 53(1) proviso)."],
        party="Applicant"),
}

# ---------------------------------------------------------------- High Court paper book

HC_FORMATS = {
    "hc_paper_book": {
        "court": "HC", "group": "Filing papers (High Court)", "party": _P("Petitioner / Appellant", "याची / अपीलार्थी"),
        "opening": False, "prayer_formula": False,
        "label": _P("Index, synopsis, list of dates and memo of parties (High Court paper book)",
                    "अनुक्रमणिका, सारांश, तिथियों की सूची एवं पक्षकारों का ज्ञापन (उच्च न्यायालय पेपर बुक)"),
        "court_line": _P("IN THE HIGH COURT OF [TO BE FILLED] AT [TO BE FILLED]", "माननीय उच्च न्यायालय [भरें], [भरें: पीठ]"),
        "title": _P(["[TO BE FILLED: case type] No. ____ of ______", "[TO BE FILLED] ... Petitioner / Appellant", "Versus",
                     "[TO BE FILLED] ... Respondent(s)"],
                    ["[भरें: प्रकरण प्रकार] संख्या ____ वर्ष ______", "[भरें] ... याची / अपीलार्थी", "बनाम", "[भरें] ... प्रत्यर्थीगण"]),
        "sections": [
            ("INDEX", "one line per item, with page numbers to be filled: urgent application (if any), synopsis and list of dates, memo of parties, the petition / appeal with affidavit, impugned order, annexures P-1 ..., applications, vakalatnama, court fee",
             "अनुक्रमणिका", "प्रत्येक मद एक पंक्ति में, पृष्ठ संख्या भरने हेतु: अति आवश्यक प्रार्थना पत्र (यदि हो), सारांश एवं तिथियों की सूची, पक्षकारों का ज्ञापन, याचिका / अपील शपथ पत्र सहित, आक्षेपित आदेश, संलग्नक P-1 ..., प्रार्थना पत्र, वकालतनामा, न्यायालय शुल्क"),
            ("SYNOPSIS", "the case in one page: who the parties are, what was decided below, why the order is wrong, the relief sought",
             "सारांश", "एक पृष्ठ में मामला: पक्षकार कौन हैं, नीचे क्या निर्णय हुआ, आदेश क्यों त्रुटिपूर्ण है, माँगा गया अनुतोष"),
            ("LIST OF DATES AND EVENTS", "each date with the event, in order, ending with the impugned order and the filing",
             "तिथियों एवं घटनाओं की सूची", "प्रत्येक तिथि व घटना क्रम से, आक्षेपित आदेश और दाखिले तक"),
            ("MEMO OF PARTIES", "full name, parentage, age, address of each party, numbered, with the status in the court below",
             "पक्षकारों का ज्ञापन", "प्रत्येक पक्षकार का पूरा नाम, पिता का नाम, आयु, पता, क्रमांकित, निचले न्यायालय में स्थिति सहित"),
        ],
        "notes": _P(["Each High Court's Rules fix the order of the paper book and the number of sets: check the Registry's checklist.",
                     "Annexures are marked P-1, P-2 ... (petitioner) and paginated continuously; illegible copies need typed copies."],
                    ["प्रत्येक उच्च न्यायालय के नियम पेपर बुक का क्रम व सेटों की संख्या तय करते हैं: रजिस्ट्री की जाँच-सूची देखें।",
                     "संलग्नक P-1, P-2 ... (याची) अंकित व लगातार पृष्ठांकित हों; अपठनीय प्रतियों की टंकित प्रति लगाएँ।"]),
    },
}

# which tribunal each format is filed before: the drafting page asks for the tribunal first, then lists only its formats
# AFT, TDSAT and the Railway Claims Tribunal (provisions as in the library texts of the AFT Act, 2007, the TRAI Act, 1997
# and the Railway Claims Tribunal Act, 1987)
TRIBUNAL_FORMATS.update({
    "aft_oa": _T(
        "BEFORE THE ARMED FORCES TRIBUNAL, [TO BE FILLED: PRINCIPAL / REGIONAL] BENCH, AT [TO BE FILLED]",
        ["Original Application No. ____ of ______",
         "[TO BE FILLED: service number, rank, name, unit / last unit, address] ... Applicant", "Versus",
         "Union of India through the Secretary, Ministry of Defence, and others ... Respondent(s)",
         "APPLICATION UNDER SECTION 14 OF THE ARMED FORCES TRIBUNAL ACT, 2007"],
        "Original application in a service matter (AFT Act s. 14)",
        [S("1. Particulars of the applicant", "service number, rank, name, arm / service, date of enrolment / commission, present status"),
         S("2. Particulars of the order against which the application is made", "order number, date, authority, subject"),
         S("3. Jurisdiction of the Tribunal", "a service matter under the Act, within this Bench's territorial jurisdiction"),
         S("4. Limitation", "within six months of the final order (s. 22(1)(a)), or of the end of six months after an unanswered representation (s. 22(1)(b)); or the delay explained (s. 22(2))"),
         S("5. Facts of the case", "numbered paragraphs"),
         S("6. Grounds for relief with legal provisions", "lettered grounds with the regulations, rules and policy letters relied on"),
         S("7. Remedies exhausted", "the statutory complaint / representation made and its result (s. 21)"),
         S("8. Matter not previously filed or pending", "declaration that it is not pending before any court or tribunal"),
         S("9. Reliefs sought", "the main reliefs"),
         S("10. Interim order, if any, prayed for", "with reasons (s. 26)")],
        ["Remedies under the service rules must ordinarily be exhausted first (s. 21).",
         "Limitation: six months from the final order, or from the end of six months after a representation that was "
         "not decided (s. 22(1)); the Tribunal may admit a later application for sufficient cause (s. 22(2)).",
         "Appeal to the Supreme Court lies only with leave (s. 31): apply to the Tribunal for leave within 30 days of the "
         "decision; the appeal itself within 90 days (s. 30(1)). No appeal from an interlocutory order.",
         "Follow the form, fee and paper book of the AFT (Procedure) Rules, 2008 and the Bench's practice."],
        prayer_formula=False),
    "aft_appeal_15": _T(
        "BEFORE THE ARMED FORCES TRIBUNAL, [TO BE FILLED: PRINCIPAL / REGIONAL] BENCH, AT [TO BE FILLED]",
        ["Original Application (Appeal) No. ____ of ______ (as the Bench numbers it)",
         "[TO BE FILLED: service number, rank, name, unit] ... Appellant", "Versus",
         "Union of India through the Secretary, Ministry of Defence, and others ... Respondent(s)",
         "APPEAL UNDER SECTION 15 OF THE ARMED FORCES TRIBUNAL ACT, 2007 AGAINST THE FINDING AND SENTENCE OF THE "
         "[TO BE FILLED: General / District / Summary General / Summary] COURT MARTIAL"],
        "Appeal against a court martial (AFT Act s. 15)",
        [S("1. The court martial", "kind of court martial, convening order, charges, date of finding and sentence, confirmation and promulgation"),
         S("2. Custody", "whether the appellant is in military or civil custody, and since when"),
         S("3. Facts", "numbered paragraphs: the incident, the investigation, the trial"),
         S("4. Grounds", "lettered grounds under s. 15(4): finding not legally sustainable, wrong decision on a question of law, material irregularity in the trial causing miscarriage of justice"),
         S("5. Bail / suspension of sentence", "grounds for bail under s. 15(3), if sought"),
         S("PRAYER", "(a) set aside the finding and sentence dated ...; (b) in the alternative, substitute a finding / reduce the sentence (s. 15(6)); (c) bail pending the appeal")],
        ["Appeal against an order, decision, finding or sentence of a court martial lies to the Tribunal in the form and "
         "within the time prescribed (s. 15(2)): check the AFT (Procedure) Rules, 2008 for the period.",
         "Bail: the Tribunal may release an accused in military custody, but not where there are reasonable grounds to "
         "believe him guilty of an offence punishable with death or imprisonment for life (s. 15(3)).",
         "The Tribunal may substitute a finding, reduce or remit the sentence, or order a re-trial (ss. 15(6), 16)."],
        party="Appellant"),
    "tdsat_appeal": _T(
        "BEFORE THE TELECOM DISPUTES SETTLEMENT AND APPELLATE TRIBUNAL, NEW DELHI",
        ["Appeal No. ____ of ______", "[TO BE FILLED] ... Appellant", "Versus",
         "Telecom Regulatory Authority of India and others ... Respondent(s)",
         "APPEAL UNDER SECTION 14A(2) OF THE TELECOM REGULATORY AUTHORITY OF INDIA ACT, 1997 AGAINST THE "
         "[TO BE FILLED: direction / decision / order] DATED [TO BE FILLED]"],
        "Appeal against a TRAI direction, decision or order (TRAI Act s. 14A(2))",
        [S("1. The impugned direction / order", "number, date, what it requires; date a copy was received"),
         S("2. Limitation", "within 30 days of receiving a copy (s. 14A(3)), or the delay explained"),
         S("3. Facts", "numbered paragraphs: the licence, the consultation, the direction"),
         S("4. Grounds", "lettered grounds: jurisdiction of TRAI, the licence terms, the TRAI Act and regulations, natural justice"),
         S("5. Interim relief", "stay of the direction pending the appeal, with reasons"),
         S("PRAYER", "(a) set aside the direction / order dated ...; (b) stay pending the appeal")],
        ["Limitation: 30 days from receipt of a copy; a later appeal may be entertained for sufficient cause (s. 14A(3)).",
         "The Tribunal is to try to dispose of the appeal within 90 days (s. 14A(6)).",
         "Appeal to the Supreme Court within 90 days, on the grounds in s. 100 CPC; none from an interlocutory or consent "
         "order (s. 18)."],
        party="Appellant"),
    "tdsat_petition": _T(
        "BEFORE THE TELECOM DISPUTES SETTLEMENT AND APPELLATE TRIBUNAL, NEW DELHI",
        ["Petition No. ____ of ______", "[TO BE FILLED] ... Petitioner", "Versus", "[TO BE FILLED] ... Respondent(s)",
         "PETITION UNDER SECTION 14A(1) READ WITH SECTION 14(a) OF THE TELECOM REGULATORY AUTHORITY OF INDIA ACT, 1997"],
        "Dispute petition: licensor, licensee, service providers, group of consumers (TRAI Act s. 14A(1))",
        [S("1. The parties and their status", "licensor / licensee / service provider / group of consumers (s. 14(a)(i)-(iii))"),
         S("2. The dispute is within s. 14(a)", "and is not an individual consumer complaint or a dispute under s. 7B of the Telegraph Act (s. 14(a) proviso)"),
         S("3. Facts", "numbered paragraphs: the licence or agreement, the dispute, notices"),
         S("4. Cause of action and limitation", "when the dispute arose and why the petition is in time"),
         S("5. Grounds", "lettered grounds"),
         S("PRAYER", "(a) ...; (b) interim relief ...")],
        ["Disputes between a licensor and licensee, between service providers, or between a service provider and a group "
         "of consumers lie to the TDSAT (s. 14(a)); an individual consumer's complaint goes to the Consumer Commission.",
         "The Tribunal is to try to dispose of the petition within 90 days (s. 14A(6)); appeal to the Supreme Court "
         "within 90 days (s. 18).",
         "Form, fee and paper book: follow the TDSAT procedure regulations and the Registry's practice."],
        party="Petitioner"),
    "rct_claim": _T(
        "BEFORE THE RAILWAY CLAIMS TRIBUNAL, [TO BE FILLED] BENCH, AT [TO BE FILLED]",
        ["Claim Application No. ____ of ______", "[TO BE FILLED: name, age, address; for a death claim, each dependant] ... Applicant(s)",
         "Versus", "Union of India through the General Manager, [TO BE FILLED] Railway ... Respondent",
         "APPLICATION UNDER SECTION 16 OF THE RAILWAY CLAIMS TRIBUNAL ACT, 1987"],
        "Claim application to the Railway Claims Tribunal (RCT Act s. 16)",
        [S("1. Nature of the claim", "untoward incident / accident (Railways Act s. 124A or s. 124), loss or damage to goods, or refund of fare or freight (s. 13)"),
         S("2. Particulars", "for an accident: date, train, station or section, ticket / journey details, injuries or death; for goods: consignment, railway receipt, date of booking"),
         S("3. Applicant's right to claim", "the injured passenger, or the dependants in a death claim"),
         S("4. Limitation", "within one year of the accident; three years for goods or refund (s. 17(1)); or the delay explained (s. 17(2))"),
         S("5. Notice of claim (goods)", "the claim intimated under s. 78B of the Railways Act and three months elapsed (s. 17(1) proviso)"),
         S("6. Compensation claimed", "the amount and its basis"),
         S("PRAYER", "(a) award compensation of Rs ____ with interest; (b) costs")],
        ["Limitation: one year from the accident or untoward incident, three years for goods (from entrustment) and for "
         "refunds (from payment); a later application on sufficient cause (s. 17).",
         "A goods claim may be filed only three months after the claim is intimated under s. 78B of the Railways Act "
         "(s. 17(1) proviso).",
         "No fee for a claim for compensation for an accident or untoward incident (s. 16(2) proviso).",
         "Appeal to the High Court within 90 days of the order; none from a consent order (s. 23)."]),
})

TRIBUNAL_OF = {"consumer_complaint": "Consumer Commission", "consumer_appeal_41": "Consumer Commission",
               "consumer_appeal_51": "Consumer Commission", "ibc_7": "NCLT", "ibc_9": "NCLT", "nclt_241": "NCLT",
               "nclat_ibc_61": "NCLAT", "nclat_421": "NCLAT", "drt_oa": "DRT", "sarfaesi_17": "DRT", "drat_20": "DRAT",
               "drat_sarfaesi_18": "DRAT", "cat_oa": "CAT", "rera_complaint": "RERA", "reat_44": "RERA Appellate Tribunal",
               "ngt_application": "NGT", "ngt_appeal_16": "NGT", "itat_appeal": "ITAT", "cestat_customs": "CESTAT",
               "gstat_112": "GST Appellate Tribunal", "sat_15t": "SAT", "aptel_111": "APTEL",
               "mact_166": "Motor Accident Claims Tribunal", "irc_53_6": "Industrial Tribunal",
               "aft_oa": "AFT", "aft_appeal_15": "AFT", "tdsat_appeal": "TDSAT", "tdsat_petition": "TDSAT",
               "rct_claim": "Railway Claims Tribunal"}
for _k, _t in TRIBUNAL_OF.items():
    TRIBUNAL_FORMATS[_k]["tribunal"] = _t

# ---------------------------------------------------------------- ADR: arbitration, mediation, Lok Adalat
# Provisions as in the library texts of the Arbitration and Conciliation Act, 1996, the Mediation Act, 2023, the Legal
# Services Authorities Act, 1987 and the Commercial Courts Act, 2015 (India Code, amendments as shown there).

_ARB_COURT = _E("IN THE COURT OF THE [TO BE FILLED: Principal Civil Court of original jurisdiction / Commercial Court / "
                "High Court (original side)], [TO BE FILLED: place]")
_ARB_TRIBUNAL = _E("BEFORE THE ARBITRAL TRIBUNAL CONSISTING OF [TO BE FILLED: name(s) of the arbitrator(s)]")
_ARB_MATTER = ["Arbitration Case No. [TO BE FILLED] (if numbered by the tribunal or institution)",
               "IN THE MATTER OF AN ARBITRATION UNDER THE ARBITRATION AND CONCILIATION ACT, 1996",
               "[TO BE FILLED] ... Claimant", "Versus", "[TO BE FILLED] ... Respondent"]

ADR_FORMATS = {
    "arb_21_notice": {
        "court": "DISTRICT", "group": "Arbitration", "langs": EN, "plain": True, "party": _E("Sender"),
        "label": _E("Notice invoking arbitration (Arbitration Act s. 21)"),
        "court_line": _E("[TO BE FILLED: advocate's name, enrolment no., chamber address, phone, email]"),
        "title": _E(["Ref. No. [TO BE FILLED]                                Date: [TO BE FILLED]",
                     "By Registered Post A.D. / Speed Post / Email (as the contract's notice clause provides)", "To,",
                     "[TO BE FILLED: respondent's name and address for notices under the contract]",
                     "Subject: NOTICE INVOKING ARBITRATION UNDER SECTION 21 OF THE ARBITRATION AND CONCILIATION ACT, 1996 - "
                     "[TO BE FILLED: agreement dated ____ between the parties]"]),
        "sections": [
            S("Opening", "Under instructions from and on behalf of my client [name, address], I serve upon you the following notice:"),
            S("1. The contract and the arbitration clause", "the agreement, its date, and the arbitration clause quoted word for word: seat, number of arbitrators, appointment procedure, institution or rules"),
            S("2. The disputes", "numbered facts, then each dispute and claim with the amount: every dispute to be referred must be named"),
            S("3. Request for reference to arbitration", "that this notice is the request under s. 21 to refer the disputes stated above to arbitration"),
            S("4. Appointment of the arbitrator", "the name proposed for a sole arbitrator, or the client's nominee; call upon the noticee to concur / appoint within 30 days of receipt, failing which an application under s. 11 will be made"),
            S("5. Reservation of rights", "claims stated are not exhaustive; right to amend or add (s. 23(3)) and to seek interim measures (s. 9 / s. 17)"),
            S("Signature", "Advocate for the client; copy retained in office")],
        "notes": _E(["Arbitral proceedings commence on the date the respondent receives this request (s. 21); for limitation "
                     "the arbitration is taken to have commenced on that date (s. 43(2)). Keep proof of delivery.",
                     "Send it to the address and in the mode the contract's notice clause provides, and name every dispute: "
                     "a claim outside the notice may be objected to later.",
                     "If the other side does not appoint or agree within 30 days of receipt (s. 11(4), (5)), or the agreed "
                     "procedure fails (s. 11(6)), apply to the High Court (Supreme Court in an international commercial "
                     "arbitration) under s. 11.",
                     "A person who is ineligible under s. 12(5) (Seventh Schedule) cannot act, or appoint, as arbitrator "
                     "(Perkins Eastman Architects v. HSCC (India) Ltd., (2020) 20 SCC 760)."]),
    },
    "arb_8": {
        "court": "DISTRICT", "courts": ["DISTRICT", "HC"], "group": "Arbitration", "langs": EN, "affidavit": True,
        "party": _E("Applicant / Defendant"),
        "label": _E("Application to refer the parties to arbitration (Arbitration Act s. 8)"),
        "court_line": _E("IN THE COURT OF [TO BE FILLED: name of the court], [TO BE FILLED: place]"),
        "title": _E(["[TO BE FILLED: Suit / Commercial Suit] No. ____ of ______", "[TO BE FILLED] ... Plaintiff", "Versus",
                     "[TO BE FILLED] ... Defendant(s)",
                     "APPLICATION UNDER SECTION 8 OF THE ARBITRATION AND CONCILIATION ACT, 1996 ON BEHALF OF DEFENDANT "
                     "No. [TO BE FILLED] FOR REFERRING THE PARTIES TO ARBITRATION"]),
        "sections": [
            S("1. The suit", "what the plaintiff claims, and the date the applicant was served with the summons"),
            S("2. The arbitration agreement", "the clause quoted word for word; the original or a certified copy is filed (s. 8(2)), or why it is with the plaintiff (proviso)"),
            S("3. The dispute is covered by the agreement", "why the subject-matter of the suit falls within the clause"),
            S("4. Application within time", "that the applicant has not yet submitted a first statement on the substance of the dispute"),
            S("5. A valid arbitration agreement exists", "prima facie validity; no ground on which it could be held void"),
            S("PRAYER", "(a) refer the parties to arbitration under s. 8 and dispose of the suit; (b) ...")],
        "notes": _E(["File not later than the first statement on the substance of the dispute: before, or at the latest "
                     "with, the written statement (s. 8(1)).",
                     "Attach the original arbitration agreement or a duly certified copy (s. 8(2)); if the other side holds "
                     "it, file a copy with a petition asking the court to call for the original (proviso).",
                     "The court must refer unless it finds that prima facie no valid arbitration agreement exists (s. 8(1)); "
                     "the arbitration may begin or go on while the application is pending (s. 8(3)).",
                     "An order refusing to refer is appealable (s. 37(1)(a)); an order referring is not."]),
    },
    "arb_9": {
        "court": "DISTRICT", "courts": ["DISTRICT", "HC"], "group": "Arbitration", "langs": EN, "affidavit": True,
        "party": _E("Petitioner"),
        "label": _E("Petition for interim measures (Arbitration Act s. 9)"),
        "court_line": _ARB_COURT,
        "title": _E(["Arbitration Petition / O.M.P. (I) (COMM.) No. ____ of ______ (as the court calls it)",
                     "[TO BE FILLED] ... Petitioner", "Versus", "[TO BE FILLED] ... Respondent(s)",
                     "PETITION UNDER SECTION 9 OF THE ARBITRATION AND CONCILIATION ACT, 1996 FOR INTERIM MEASURES OF PROTECTION"]),
        "sections": [
            S("1. The parties", "description of each party"),
            S("2. The contract and the arbitration agreement", "the clause quoted; the seat; why this is the 'court' under s. 2(1)(e)"),
            S("3. Stage of the arbitration", "not yet commenced / notice under s. 21 dated ... / tribunal constituted on ...; if constituted, why the remedy under s. 17 is not efficacious (s. 9(3))"),
            S("4. Facts and the disputes", "numbered paragraphs"),
            S("5. Prima facie case, balance of convenience and irreparable injury", "for each measure sought"),
            S("6. Urgency", "why an ex parte ad interim order is needed, if one is sought"),
            S("PRAYER", "lettered interim measures under s. 9(1)(ii)(a) to (e): securing the amount in dispute, injunction, receiver, preservation or inspection of property ...; ex parte ad interim relief")],
        "notes": _E(["A s. 9 petition may be filed before, during or after the arbitration, until the award is enforced "
                     "under s. 36 (s. 9(1)).",
                     "If the court grants a measure before the arbitration begins, the arbitral proceedings must start within "
                     "90 days of the order or such further time as the court fixes (s. 9(2)).",
                     "Once the tribunal is constituted, the court will not entertain the petition unless the remedy under "
                     "s. 17 would not be efficacious (s. 9(3)).",
                     "An order granting or refusing a measure is appealable (s. 37(1)(b))."]),
    },
    "arb_11": {
        "court": "HC", "group": "Arbitration", "langs": EN, "affidavit": True, "party": _E("Petitioner"),
        "label": _E("Petition for appointment of an arbitrator (Arbitration Act s. 11)"),
        "court_line": _E("IN THE HIGH COURT OF [TO BE FILLED] AT [TO BE FILLED]"),
        "title": _E(["Arbitration Petition / ARB.P. No. ____ of ______ (as the High Court calls it)",
                     "[TO BE FILLED] ... Petitioner", "Versus", "[TO BE FILLED] ... Respondent(s)",
                     "PETITION UNDER SECTION 11([TO BE FILLED: 5 / 6]) OF THE ARBITRATION AND CONCILIATION ACT, 1996 FOR "
                     "APPOINTMENT OF [TO BE FILLED: a sole arbitrator / the respondent's arbitrator / the presiding arbitrator]"]),
        "sections": [
            S("1. The parties", "description of each party"),
            S("2. The arbitration agreement", "the clause quoted word for word: seat, number of arbitrators, appointment procedure"),
            S("3. The disputes", "brief facts and the disputes to be referred"),
            S("4. Notice invoking arbitration", "date of the s. 21 notice, date received, any reply"),
            S("5. Failure of the appointment procedure", "no appointment / no agreement within 30 days of receipt (s. 11(4), (5)), or failure under the agreed procedure (s. 11(6))"),
            S("6. Jurisdiction of this Court", "the High Court within whose limits the principal civil court under s. 2(1)(e) is situate (s. 11(12)(b))"),
            S("7. Limitation", "petition within three years of the failure to appoint"),
            S("PRAYER", "(a) appoint a sole arbitrator / the arbitrator ... to adjudicate the disputes between the parties; (b) costs")],
        "notes": _E(["The High Court only examines whether an arbitration agreement exists (s. 11(6A)); objections on the "
                     "merits, arbitrability and time-bar of the claims are ordinarily left to the arbitral tribunal (Vidya "
                     "Drolia v. Durga Trading Corporation, (2021) 2 SCC 1).",
                     "International commercial arbitration: the application lies to the Supreme Court (s. 11(12)(a)).",
                     "Limitation for the petition: three years from when the right to apply accrues (Limitation Act, Art. "
                     "137), i.e. after the notice and the failure to appoint (Arif Azim Co. Ltd. v. Aptech Ltd., Supreme "
                     "Court, 2024).",
                     "No appeal, including a Letters Patent Appeal, lies against the decision (s. 11(7)). The court seeks the "
                     "arbitrator's disclosure under s. 12(1) before appointing (s. 11(8)).",
                     "Attach the agreement, the s. 21 notice with proof of delivery, and any reply."]),
    },
    "arb_29a": {
        "court": "DISTRICT", "courts": ["DISTRICT", "HC"], "group": "Arbitration", "langs": EN, "affidavit": True,
        "party": _E("Applicant"),
        "label": _E("Application to extend the arbitrator's mandate (Arbitration Act s. 29A)"),
        "court_line": _ARB_COURT,
        "title": _E(["Arbitration Application / O.M.P. (MISC.) (COMM.) No. ____ of ______ (as the court calls it)",
                     "[TO BE FILLED] ... Applicant", "Versus", "[TO BE FILLED] ... Respondent(s)",
                     "APPLICATION UNDER SECTION 29A(4) AND (5) OF THE ARBITRATION AND CONCILIATION ACT, 1996 FOR EXTENSION "
                     "OF THE MANDATE OF THE ARBITRAL TRIBUNAL"]),
        "sections": [
            S("1. The arbitration", "the agreement, the tribunal and the date it entered upon the reference"),
            S("2. Completion of pleadings", "the date the statements of claim and defence were completed (s. 23(4))"),
            S("3. Time and extensions", "the 12 months under s. 29A(1) ended / will end on ...; any extension by consent under s. 29A(3)"),
            S("4. Stage of the proceedings", "evidence and arguments done, and what remains"),
            S("5. Sufficient cause", "why the award could not be made in time, and to whom the delay is attributable"),
            S("PRAYER", "(a) extend the mandate of the arbitral tribunal by ____ months from ...; (b) ...")],
        "notes": _E(["Domestic arbitration: the award is due within 12 months of completion of pleadings (s. 29A(1)); the "
                     "parties may extend by consent for up to six months more (s. 29A(3)). Pleadings are due within six "
                     "months of the arbitrators receiving notice of their appointment (s. 23(4)).",
                     "After that the mandate ends unless the court extends it, before or after the period expires, on an "
                     "application by a party, for sufficient cause (s. 29A(4), (5)); the mandate continues while the "
                     "application is pending.",
                     "If the delay is due to the tribunal, the court may reduce its fees by up to 5% for each month of delay, "
                     "after hearing the arbitrator (s. 29A(4) provisos), or substitute the arbitrator(s) (s. 29A(6)).",
                     "The court is to try to decide the application within 60 days of service of notice (s. 29A(9))."]),
    },
    "arb_claim": {
        "court": "DISTRICT", "group": "Arbitration", "langs": EN, "tribunal": "Arbitral Tribunal", "forum": "tribunal",
        "forum_word": "Arbitral Tribunal", "party": _E("Claimant"), "verification": _E("statement of claim"),
        "opening": _E("THE CLAIMANT RESPECTFULLY SUBMITS AS UNDER:"),
        "label": _E("Statement of claim (Arbitration Act s. 23)"),
        "court_line": _ARB_TRIBUNAL,
        "title": _E(_ARB_MATTER + ["STATEMENT OF CLAIM ON BEHALF OF THE CLAIMANT UNDER SECTION 23"]),
        "sections": [
            S("1. The parties", "description of each party"),
            S("2. The contract and the arbitration agreement", "the agreement and the clause quoted"),
            S("3. Constitution of the tribunal", "the s. 21 notice, the appointment, and the tribunal's jurisdiction over the disputes"),
            S("4. Facts", "numbered paragraphs, with the documents relied on"),
            S("5. Points at issue", "the questions the tribunal must decide"),
            S("6. Claims", "claim-wise: the basis, the amount and how it is computed; pre-award and post-award interest (s. 31(7))"),
            S("7. Limitation", "the arbitration commenced on receipt of the s. 21 notice (s. 43(2)); each claim is within time"),
            S("8. Documents", "the documents filed with the claim and those to be filed later (s. 23(2))"),
            S("9. Costs", "costs of the arbitration (s. 31A)"),
            S("RELIEF SOUGHT", "lettered award prayers (a), (b) ...")],
        "notes": _E(["The statement of claim sets out the facts, the points at issue and the relief sought (s. 23(1)); "
                     "documents may be filed with it (s. 23(2)).",
                     "Claim and defence must be completed within six months of the arbitrators receiving notice of their "
                     "appointment (s. 23(4)); the 12 months for the award run from then (s. 29A(1)).",
                     "Follow the tribunal's procedural order, or the institution's rules, where they say otherwise (s. 19)."]),
    },
    "arb_defence": {
        "court": "DISTRICT", "group": "Arbitration", "langs": EN, "tribunal": "Arbitral Tribunal", "forum": "tribunal",
        "forum_word": "Arbitral Tribunal", "party": _E("Respondent"), "verification": _E("statement of defence"),
        "opening": _E("THE RESPONDENT RESPECTFULLY SUBMITS AS UNDER:"),
        "label": _E("Statement of defence and counter-claim (Arbitration Act s. 23)"),
        "court_line": _ARB_TRIBUNAL,
        "title": _E(_ARB_MATTER + ["STATEMENT OF DEFENCE [AND COUNTER-CLAIM] ON BEHALF OF THE RESPONDENT UNDER SECTION 23"]),
        "sections": [
            S("1. Preliminary objections", "jurisdiction of the tribunal (s. 16), claims outside the arbitration agreement or the s. 21 notice, limitation, arbitrability"),
            S("2. Reply on facts", "para-wise reply to the statement of claim: admitted, denied, not admitted"),
            S("3. Reply to each claim", "claim-wise answer on liability and amount"),
            S("4. Set-off and counter-claim", "the set-off or counter-claim, its basis and amount, and why it falls within the arbitration agreement (s. 23(2A))"),
            S("5. Documents", "the documents relied on (s. 23(2))"),
            S("6. Costs", "costs of the arbitration (s. 31A)"),
            S("RELIEF SOUGHT", "(a) reject the claims; (b) award the counter-claim of Rs ____ with interest; (c) costs")],
        "notes": _E(["A plea that the tribunal lacks jurisdiction must be raised not later than the statement of defence; a "
                     "plea that it is exceeding its authority, as soon as the matter is raised (s. 16(2), (3)).",
                     "If the tribunal accepts a jurisdiction plea, an appeal lies under s. 37(2)(a); if it rejects it, the "
                     "tribunal goes on and the plea is taken in a s. 34 challenge to the award (s. 16(5), (6)).",
                     "Counter-claim and set-off are decided by the tribunal if within the scope of the arbitration agreement "
                     "(s. 23(2A))."]),
    },
    "arb_36": {
        "court": "DISTRICT", "courts": ["DISTRICT", "HC"], "group": "Arbitration", "langs": EN,
        "party": _E("Award-holder"), "verification": _E("execution petition"),
        "label": _E("Petition to enforce an arbitral award (Arbitration Act s. 36, CPC Order XXI)"),
        "court_line": _E("IN THE COURT OF [TO BE FILLED: court within whose jurisdiction the judgment-debtor's assets or person are], [TO BE FILLED: place]"),
        "title": _E(["Execution Petition / O.M.P. (ENF.) (COMM.) No. ____ of ______ (as the court calls it)",
                     "[TO BE FILLED] ... Award-holder / Decree-holder", "Versus", "[TO BE FILLED] ... Judgment-debtor",
                     "PETITION UNDER SECTION 36 OF THE ARBITRATION AND CONCILIATION ACT, 1996 READ WITH ORDER XXI OF THE "
                     "CODE OF CIVIL PROCEDURE, 1908 FOR ENFORCEMENT OF THE ARBITRAL AWARD DATED [TO BE FILLED]"]),
        "sections": [
            S("1. The award", "the tribunal, date of the award, date a signed copy was received (s. 31(5)), the operative part"),
            S("2. The award is enforceable", "the time for a s. 34 petition has passed with none filed, or the s. 34 petition is pending without a stay (s. 36(2), (3))"),
            S("3. Jurisdiction of this Court", "the judgment-debtor's assets or residence within its limits"),
            S("4. Particulars (Order XXI Rule 11(2) CPC)", "amount awarded, interest to date, costs, payments received, amount now due"),
            S("5. Mode of execution", "attachment and sale of the property described in the schedule / attachment of bank accounts / arrest and detention ..."),
            S("PRAYER", "(a) enforce the award as a decree by ...; (b) costs of the execution")],
        "notes": _E(["An award is enforced as a decree under the CPC once the time for a s. 34 challenge has passed (s. 36(1)); "
                     "a pending s. 34 petition does not stop enforcement unless the court stays the award (s. 36(2), (3)).",
                     "It can be filed in any court where the assets are; no transfer from the court of the seat is needed "
                     "(Sundaram Finance Ltd. v. Abdul Samad, (2018) 3 SCC 622).",
                     "Limitation: 12 years for execution of a decree (Limitation Act, Art. 136) is generally applied to a "
                     "domestic award; for a foreign award, three years under Art. 137 (Government of India v. Vedanta Ltd., "
                     "(2020) 10 SCC 1).",
                     "File the signed copy of the award and a list of the judgment-debtor's assets."]),
    },
    "arb_37": {
        "court": "HC", "group": "Arbitration", "langs": EN, "party": _E("Appellant"),
        "label": _E("Appeal against an order in arbitration (Arbitration Act s. 37)"),
        "court_line": _E("IN THE HIGH COURT OF [TO BE FILLED] AT [TO BE FILLED]"),
        "title": _E(["[TO BE FILLED: COMMERCIAL APPELLATE DIVISION, in a commercial dispute]",
                     "Arbitration Appeal / FAO (COMM.) / ARB. A. No. ____ of ______ (as the High Court calls it)",
                     "[TO BE FILLED] ... Appellant", "Versus", "[TO BE FILLED] ... Respondent(s)",
                     "APPEAL UNDER SECTION 37([TO BE FILLED: 1(a) / 1(b) / 1(c) / 2(a) / 2(b)]) OF THE ARBITRATION AND "
                     "CONCILIATION ACT, 1996 [READ WITH SECTION 13(1A) OF THE COMMERCIAL COURTS ACT, 2015] AGAINST THE "
                     "ORDER DATED [TO BE FILLED] PASSED BY [TO BE FILLED]"]),
        "sections": [
            S("1. The impugned order", "the court or tribunal, the date, and what it decided"),
            S("2. The order is appealable", "the clause of s. 37 under which the appeal lies"),
            S("3. Facts in brief", "numbered paragraphs"),
            S("4. Limitation", "date of the order, date of the certified copy, and why the appeal is within time"),
            S("5. Grounds", "lettered grounds (A), (B) ..."),
            S("6. Valuation and court fee", "as under the court-fee law of the State"),
            S("PRAYER", "(a) allow the appeal and set aside / modify the order dated ...; (b) stay of the order pending the appeal")],
        "notes": _E(["Only the orders listed in s. 37 are appealable, and no second appeal lies (s. 37(3)); an appeal to the "
                     "Supreme Court is not barred.",
                     "Limitation: commercial disputes of specified value, 60 days (Commercial Courts Act, s. 13(1A)); other "
                     "cases, 90 days to the High Court and 30 days to any other court (Limitation Act, Art. 116). Delay is "
                     "condoned only by way of exception (Government of Maharashtra v. Borse Brothers Engineers & "
                     "Contractors, (2021) 6 SCC 460).",
                     "An appeal against an order under s. 34 is heard within the same limits as s. 34: the award is not "
                     "re-appreciated on merits."]),
    },
    "med_12a": {
        "court": "DISTRICT", "group": "Mediation & Lok Adalat", "langs": EN, "plain": True, "party": _E("Applicant"),
        "label": _E("Application for pre-institution mediation (Commercial Courts Act s. 12A)"),
        "court_line": _E("BEFORE THE [TO BE FILLED: District Legal Services Authority / State Legal Services Authority / Taluk Legal Services Committee], [TO BE FILLED: place]"),
        "title": _E(["APPLICATION FOR PRE-INSTITUTION MEDIATION AND SETTLEMENT UNDER SECTION 12A OF THE COMMERCIAL COURTS "
                     "ACT, 2015 READ WITH THE COMMERCIAL COURTS (PRE-INSTITUTION MEDIATION AND SETTLEMENT) RULES, 2018",
                     "Date: [TO BE FILLED]"]),
        "sections": [
            S("1. Applicant", "name, address, email, phone; authorised signatory for a company; counsel"),
            S("2. Opposite party", "name, address, email, phone of each opposite party"),
            S("3. Nature of the commercial dispute", "the clause of s. 2(1)(c) of the Commercial Courts Act"),
            S("4. Specified value", "the amount claimed and how it is computed"),
            S("5. Brief facts and relief claimed", "short numbered facts and what the applicant seeks"),
            S("6. Other proceedings", "whether any proceeding on the dispute is pending anywhere"),
            S("7. Declaration and signature", "that the particulars are true; signature of the applicant / authorised signatory; fee paid")],
        "notes": _E(["A commercial suit that seeks no urgent interim relief cannot be filed until pre-institution mediation "
                     "is exhausted (s. 12A(1)); a suit filed without it is liable to be rejected (Patil Automation Pvt. Ltd. "
                     "v. Rakheja Engineers Pvt. Ltd., (2022) 10 SCC 1).",
                     "Mediation is to be completed within three months of the application, extendable by two months with "
                     "consent; the time spent is excluded from limitation (s. 12A(3)).",
                     "A settlement is signed by the parties and the mediator and has the effect of an arbitral award on "
                     "agreed terms (s. 12A(4), (5)). If the other side does not appear or no settlement is reached, the "
                     "Authority issues a non-starter / failure report: file it with the plaint.",
                     "Use the form and fee in the Rules as amended and the Authority's own format, if it has one."]),
    },
    "med_settlement": {
        "court": "DISTRICT", "group": "Mediation & Lok Adalat", "langs": EN, "plain": True, "party": _E("Parties"),
        "label": _E("Mediated settlement agreement (Mediation Act s. 19 / CPC s. 89)"),
        "court_line": _E("MEDIATED SETTLEMENT AGREEMENT"),
        "title": _E(["(Under [TO BE FILLED: section 19 of the Mediation Act, 2023 / section 12A of the Commercial Courts Act, "
                     "2015 / court-referred mediation under section 89 of the Code of Civil Procedure, 1908])",
                     "Mediation reference: [TO BE FILLED: case no. / application no. / mediation centre reference]",
                     "Date and place: [TO BE FILLED]"]),
        "sections": [
            S("1. Parties", "full names, descriptions, addresses; authorised signatories with authority"),
            S("2. Recitals", "the dispute, how it came to mediation, the mediator"),
            S("3. Terms of settlement", "numbered, precise terms: amounts, dates, mode of payment, acts to be done, possession, documents"),
            S("4. Default", "what follows if a party defaults on any term"),
            S("5. Pending proceedings", "cases to be withdrawn or disposed of in terms of this agreement"),
            S("6. Full and final settlement; confidentiality", "the disputes settled; confidentiality of the mediation (Mediation Act, s. 22)"),
            S("7. Signatures", "signatures of the parties and their advocates; authentication by the mediator")],
        "notes": _E(["Under the Mediation Act, 2023 the agreement is written, signed by the parties and authenticated by the "
                     "mediator (s. 19(2), (3)); it is binding and enforceable as a decree under the CPC (s. 27).",
                     "It can be challenged only for fraud, corruption, impersonation, or a dispute not fit for mediation "
                     "(s. 28(2)), within 90 days of receiving a copy, plus 90 more days for sufficient cause (s. 28(3)).",
                     "Court-referred mediation in a pending case: file the agreement before the court so that the case is "
                     "disposed of in its terms (CPC s. 89, Order XXIII Rule 3).",
                     "Disputes in the First Schedule of the Mediation Act are not fit for mediation (s. 6). Check which "
                     "provisions of the Act are in force on the date."]),
    },
    "lok_adalat_20": {
        "court": "DISTRICT", "courts": ["DISTRICT", "HC"], "group": "Mediation & Lok Adalat", "party": _P("Applicant", "प्रार्थी"),
        "label": _P("Application to refer a case to the Lok Adalat (Legal Services Authorities Act s. 20)",
                    "मामला लोक अदालत को संदर्भित करने हेतु प्रार्थना पत्र (विधिक सेवा प्राधिकरण अधिनियम धारा 20)"),
        "court_line": _P("IN THE COURT OF [TO BE FILLED: name of the court], [TO BE FILLED: place]",
                         "न्यायालय [भरें: न्यायालय का नाम], [भरें: स्थान]"),
        "title": _P(["[TO BE FILLED: case type] No. ____ of ______", "[TO BE FILLED] ... Plaintiff / Petitioner", "Versus",
                     "[TO BE FILLED] ... Defendant / Respondent",
                     "APPLICATION UNDER SECTION 20(1)(i)(b) OF THE LEGAL SERVICES AUTHORITIES ACT, 1987 FOR REFERRING THE "
                     "CASE TO THE LOK ADALAT"],
                    ["[भरें: वाद का प्रकार] संख्या ____ वर्ष ______", "[भरें] ... वादी / याची", "बनाम", "[भरें] ... प्रतिवादी / प्रत्यर्थी",
                     "विधिक सेवा प्राधिकरण अधिनियम, 1987 की धारा 20(1)(i)(ख) के अंतर्गत मामला लोक अदालत को संदर्भित करने हेतु प्रार्थना पत्र"]),
        "sections": [
            ("1. The case and its stage", "what the case is about and the stage it has reached",
             "1. मामला एवं उसकी स्थिति", "मामला किस बारे में है और किस चरण पर है"),
            ("2. Chances of settlement", "talks or offers so far; for a criminal case, that the offence is compoundable",
             "2. समझौते की संभावना", "अब तक की बातचीत या प्रस्ताव; आपराधिक मामले में, कि अपराध शमनीय है"),
            ("3. Consent or hearing of the other side", "whether the other side agrees (s. 20(1)(i)(a)); if not, that it be heard (proviso)",
             "3. विपक्ष की सहमति या सुनवाई", "क्या विपक्ष सहमत है (धारा 20(1)(i)(क)); यदि नहीं, तो उसे सुना जाए (परंतुक)"),
            ("PRAYER", "(a) refer the case to the next Lok Adalat for settlement; (b) ...",
             "प्रार्थना", "(क) मामला समझौते हेतु आगामी लोक अदालत को संदर्भित किया जाए; (ख) ...")],
        "notes": _P(["The court refers the case on one party's application if it is prima facie satisfied that there are "
                     "chances of settlement, after giving the other side a hearing (s. 20(1)(i)(b) and proviso).",
                     "A Lok Adalat has no jurisdiction over an offence that is not compoundable (s. 19(5)).",
                     "The Lok Adalat's award is deemed a decree of a civil court, is final, and no appeal lies; the court "
                     "fee paid is refunded when a referred case is settled (s. 21).",
                     "If no settlement is reached, the record returns to the court and the case goes on from the stage it "
                     "had reached (s. 20(5), (7))."],
                    ["एक पक्ष के प्रार्थना पत्र पर न्यायालय, समझौते की प्रथम दृष्टया संभावना होने पर और विपक्ष को सुनकर, मामला संदर्भित करता है (धारा 20(1)(i)(ख) एवं परंतुक)।",
                     "अशमनीय अपराध के मामले में लोक अदालत को अधिकारिता नहीं है (धारा 19(5))।",
                     "लोक अदालत का अधिनिर्णय सिविल न्यायालय की डिक्री माना जाता है, अंतिम है, उसकी अपील नहीं होती; संदर्भित मामले में समझौता होने पर न्याय शुल्क वापस होता है (धारा 21)।",
                     "समझौता न होने पर अभिलेख न्यायालय को लौटता है और मामला उसी चरण से आगे चलता है (धारा 20(5), (7))।"]),
    },
    "pla_22c": {
        "court": "DISTRICT", "group": "Mediation & Lok Adalat", "tribunal": "Permanent Lok Adalat", "forum": "tribunal",
        "forum_word": "Permanent Lok Adalat", "forum_word_hi": "माननीय स्थायी लोक अदालत",
        "party": _P("Applicant", "प्रार्थी"), "verification": _P("application", "प्रार्थना पत्र"),
        "label": _P("Application to the Permanent Lok Adalat, public utility services (LSA Act s. 22C)",
                    "स्थायी लोक अदालत (जनोपयोगी सेवाएँ) में प्रार्थना पत्र (विधिक सेवा प्राधिकरण अधिनियम धारा 22ग)"),
        "court_line": _P("BEFORE THE PERMANENT LOK ADALAT (PUBLIC UTILITY SERVICES), [TO BE FILLED: place]",
                         "समक्ष स्थायी लोक अदालत (जनोपयोगी सेवाएँ), [भरें: स्थान]"),
        "title": _P(["Application No. ____ of ______", "[TO BE FILLED: name, address] ... Applicant", "Versus",
                     "[TO BE FILLED: the service provider, e.g. electricity / water / telephone / transport / insurance / hospital, with address] ... Opposite Party",
                     "APPLICATION UNDER SECTION 22C(1) OF THE LEGAL SERVICES AUTHORITIES ACT, 1987"],
                    ["प्रार्थना पत्र संख्या ____ वर्ष ______", "[भरें: नाम, पता] ... प्रार्थी", "बनाम",
                     "[भरें: सेवा प्रदाता, जैसे बिजली / पानी / टेलीफोन / परिवहन / बीमा / अस्पताल, पते सहित] ... विपक्षी",
                     "विधिक सेवा प्राधिकरण अधिनियम, 1987 की धारा 22ग(1) के अंतर्गत प्रार्थना पत्र"]),
        "sections": [
            ("1. The public utility service", "which service under s. 22A(b) (transport, postal / telephone, power / water, sanitation, hospital, insurance, or a notified service)",
             "1. जनोपयोगी सेवा", "धारा 22क(ख) की कौन सी सेवा (परिवहन, डाक / टेलीफोन, बिजली / पानी, स्वच्छता, अस्पताल, बीमा, या अधिसूचित सेवा)"),
            ("2. Facts and nature of the dispute", "numbered, dated facts",
             "2. तथ्य एवं विवाद की प्रकृति", "क्रमांकित, तिथिवार तथ्य"),
            ("3. Points at issue", "the questions to be decided",
             "3. विवादित बिंदु", "निर्णय हेतु प्रश्न"),
            ("4. Value of the dispute", "the amount involved, within the pecuniary limit",
             "4. विवाद का मूल्य", "राशि, आर्थिक सीमा के भीतर"),
            ("5. No proceeding in any court", "that the dispute has not been brought before any court (s. 22C(1), (2))",
             "5. किसी न्यायालय में कार्यवाही नहीं", "कि विवाद किसी न्यायालय के समक्ष नहीं लाया गया है (धारा 22ग(1), (2))"),
            ("6. Documents", "bills, receipts, complaints made, replies",
             "6. दस्तावेज़", "बिल, रसीदें, की गई शिकायतें, उत्तर"),
            ("PRAYER", "(a) direct the opposite party to ...; (b) compensation of Rs ____; (c) costs",
             "प्रार्थना", "(क) विपक्षी को निर्देशित किया जाए कि ...; (ख) रु. ____ प्रतिकर; (ग) वाद व्यय")],
        "notes": _P(["Only for public utility services under s. 22A(b) or notified, and only before the dispute is taken to "
                     "a court; not for an offence that is not compoundable (s. 22C(1)).",
                     "Pecuniary limit: Rs 10 lakh in the Act, which the Central Government may raise by notification "
                     "(s. 22C(1)); it was raised to Rs 1 crore in 2015: check the current notified limit.",
                     "After the application, no party may go to a court on the same dispute (s. 22C(2)).",
                     "The Permanent Lok Adalat first tries conciliation, and decides on merits if that fails (s. 22C(8)). "
                     "Its award is final, deemed a decree of a civil court, and cannot be questioned in any suit or "
                     "execution (s. 22E); the remedy against it is a writ petition."],
                    ["केवल धारा 22क(ख) की या अधिसूचित जनोपयोगी सेवाओं हेतु, और विवाद न्यायालय में जाने से पहले; अशमनीय अपराध हेतु नहीं (धारा 22ग(1))।",
                     "आर्थिक सीमा: अधिनियम में रु. 10 लाख, जिसे केंद्र सरकार अधिसूचना से बढ़ा सकती है (धारा 22ग(1)); 2015 में इसे रु. 1 करोड़ किया गया: वर्तमान अधिसूचित सीमा जाँच लें।",
                     "प्रार्थना पत्र के बाद कोई पक्ष उसी विवाद पर न्यायालय नहीं जा सकता (धारा 22ग(2))।",
                     "स्थायी लोक अदालत पहले सुलह का प्रयास करती है, विफल होने पर गुण-दोष पर निर्णय करती है (धारा 22ग(8))। उसका अधिनिर्णय अंतिम है, सिविल न्यायालय की डिक्री माना जाता है, किसी वाद या निष्पादन में प्रश्नगत नहीं हो सकता (धारा 22ङ); इसके विरुद्ध उपचार रिट याचिका है।"]),
    },
}

EXTRA_FORMATS: dict[str, dict] = {**SC_FORMATS, **COMMERCIAL_FORMATS, **DISTRICT_FORMATS, **TRIBUNAL_FORMATS, **HC_FORMATS, **ADR_FORMATS}

EXTRA_GROUP_HI = {"Supreme Court": "सर्वोच्च न्यायालय", "Commercial": "वाणिज्यिक", "Arbitration": "माध्यस्थम्", "Mediation & Lok Adalat": "मध्यस्थता एवं लोक अदालत",
                  "Tribunals": "अधिकरण एवं आयोग", "Affidavits": "शपथ पत्र", "Filing papers (High Court)": "दाखिला पत्र (उच्च न्यायालय)"}

# ---------------------------------------------------------------- each High Court's name for the case type
# As the High Courts usually write them in their cause lists; the matter's court picks the name. Check the Registry's
# list for a new kind of case.

def hc_key(court_name: str | None) -> str | None:
    n = (court_name or "").lower()
    if "high court" not in n:
        return None
    for key, words in (("ALL", ("allahabad", "uttar pradesh")), ("DEL", ("delhi",)), ("PH", ("punjab", "haryana", "chandigarh")),
                       ("BOM", ("bombay", "maharashtra")), ("RAJ", ("rajasthan",)), ("MP", ("madhya pradesh",)),
                       ("GUJ", ("gujarat",)), ("UK", ("uttarakhand",))):
        if any(w in n for w in words):
            return key
    return None


CASE_TYPES = {
    "ALL": {"hc_bail_483": "Criminal Misc. Bail Application", "hc_anticipatory_482": "Criminal Misc. Anticipatory Bail Application",
            "quashing_528": "Application u/s 528 BNSS", "crl_revision": "Criminal Revision", "crl_appeal_415": "Criminal Appeal",
            "first_appeal_96": "First Appeal", "second_appeal_100": "Second Appeal", "civil_revision_115": "Civil Revision",
            "appeal_order_o43": "First Appeal From Order", "writ_226": "Writ - C", "contempt_civil": "Contempt Application (Civil)"},
    "DEL": {"hc_bail_483": "BAIL APPLN.", "hc_anticipatory_482": "BAIL APPLN.", "quashing_528": "CRL.M.C.",
            "crl_revision": "CRL.REV.P.", "crl_appeal_415": "CRL.A.", "first_appeal_96": "RFA", "second_appeal_100": "RSA",
            "civil_revision_115": "C.R.P.", "appeal_order_o43": "FAO", "writ_226": "W.P.(C)", "contempt_civil": "CONT.CAS(C)"},
    "PH": {"hc_bail_483": "CRM-M", "hc_anticipatory_482": "CRM-M", "quashing_528": "CRM-M", "crl_revision": "CRR",
           "crl_appeal_415": "CRA-S", "first_appeal_96": "RFA", "second_appeal_100": "RSA", "civil_revision_115": "CR",
           "appeal_order_o43": "FAO", "writ_226": "CWP", "contempt_civil": "COCP"},
    "BOM": {"hc_bail_483": "Criminal Bail Application", "hc_anticipatory_482": "Anticipatory Bail Application",
            "quashing_528": "Criminal Application", "crl_revision": "Criminal Revision Application", "crl_appeal_415": "Criminal Appeal",
            "first_appeal_96": "First Appeal", "second_appeal_100": "Second Appeal", "civil_revision_115": "Civil Revision Application",
            "appeal_order_o43": "Appeal from Order", "writ_226": "Writ Petition", "contempt_civil": "Contempt Petition"},
    "RAJ": {"hc_bail_483": "S.B. Criminal Miscellaneous Bail Application", "hc_anticipatory_482": "S.B. Criminal Miscellaneous Bail Application",
            "quashing_528": "S.B. Criminal Miscellaneous (Petition)", "crl_revision": "S.B. Criminal Revision Petition",
            "crl_appeal_415": "S.B. Criminal Appeal", "first_appeal_96": "S.B. Civil First Appeal", "second_appeal_100": "S.B. Civil Second Appeal",
            "civil_revision_115": "S.B. Civil Revision Petition", "appeal_order_o43": "S.B. Civil Miscellaneous Appeal",
            "writ_226": "S.B. Civil Writ Petition", "contempt_civil": "S.B. Civil Contempt Petition"},
    "MP": {"hc_bail_483": "MCRC", "hc_anticipatory_482": "MCRC", "quashing_528": "MCRC", "crl_revision": "CRR",
           "crl_appeal_415": "CRA", "first_appeal_96": "FA", "second_appeal_100": "SA", "civil_revision_115": "CR",
           "appeal_order_o43": "MA", "writ_226": "WP", "contempt_civil": "CONC"},
    "GUJ": {"hc_bail_483": "R/Criminal Misc. Application", "hc_anticipatory_482": "R/Criminal Misc. Application",
            "quashing_528": "R/Criminal Misc. Application", "crl_revision": "R/Criminal Revision Application",
            "crl_appeal_415": "R/Criminal Appeal", "first_appeal_96": "R/First Appeal", "second_appeal_100": "R/Second Appeal",
            "civil_revision_115": "R/Civil Revision Application", "appeal_order_o43": "R/Appeal From Order",
            "writ_226": "R/Special Civil Application", "contempt_civil": "R/Misc. Civil Application (Contempt)"},
    "UK": {"hc_bail_483": "Bail Application", "hc_anticipatory_482": "Anticipatory Bail Application",
           "quashing_528": "Criminal Misc. Application (C-528)", "crl_revision": "Criminal Revision", "crl_appeal_415": "Criminal Appeal",
           "first_appeal_96": "First Appeal", "second_appeal_100": "Second Appeal", "civil_revision_115": "Civil Revision",
           "appeal_order_o43": "Appeal From Order", "writ_226": "Writ Petition (M/S)", "contempt_civil": "Contempt Petition (Civil)"},
}
