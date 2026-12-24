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
         "Application fee: check the current amount with the Registry."],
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
TRIBUNAL_OF = {"consumer_complaint": "Consumer Commission", "ibc_7": "NCLT", "ibc_9": "NCLT", "nclt_241": "NCLT",
               "drt_oa": "DRT", "sarfaesi_17": "DRT", "cat_oa": "CAT", "rera_complaint": "RERA"}
for _k, _t in TRIBUNAL_OF.items():
    TRIBUNAL_FORMATS[_k]["tribunal"] = _t

EXTRA_FORMATS: dict[str, dict] = {**SC_FORMATS, **COMMERCIAL_FORMATS, **DISTRICT_FORMATS, **TRIBUNAL_FORMATS, **HC_FORMATS}

EXTRA_GROUP_HI = {"Supreme Court": "सर्वोच्च न्यायालय", "Commercial": "वाणिज्यिक", "Arbitration": "माध्यस्थम्",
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
