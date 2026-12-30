"""District-court and High Court drafting formats, in English and Hindi.

Each format has:
  - a cause-title block and numbered sections (heading + what goes there), in both languages;
  - practice notes: the statutory checks an advocate runs before filing (no AI, no outcome prediction).

`blank()` renders a fill-in format with zero AI cost. The same sections are the skeleton for an AI first draft.
Placeholders are "[TO BE FILLED: ...]" in English and "[भरें: ...]" in Hindi; the readiness gate blocks both.

A finished draft reads as a court document, not as an AI answer: `assemble()` puts the fixed parts around the body - court
line and cause title, "MOST RESPECTFULLY SHOWETH", the closing prayer formula, the party's signature block and the
verification (Order VI Rule 15 CPC) or affidavit line - and the AI writes only the body, which `clean_body()` strips of
markdown, preambles and closing remarks. A format may appear for more than one forum ("courts") and name its party.
"""

import re

from . import agreement_clauses, agreements_hi

FORMATS: dict[str, dict] = {
    # ---------------- Criminal ----------------
    "bail_regular": {
        "court": "DISTRICT", "group": "Criminal",
        "label": {"en": "Regular bail application (BNSS s. 480 / 483)",
                  "hi": "नियमित जमानत प्रार्थना पत्र (धारा 480 / 483 बी.एन.एस.एस.)"},
        "court_line": {"en": "IN THE COURT OF THE [TO BE FILLED: Chief Judicial Magistrate / Sessions Judge], [TO BE FILLED: district]",
                       "hi": "न्यायालय श्रीमान [भरें: मुख्य न्यायिक मजिस्ट्रेट / सत्र न्यायाधीश] महोदय, [भरें: जिला]"},
        "title": {"en": ["Bail Application No. ____ of ______",
                         "[TO BE FILLED: name, parentage, age, address of accused] ... Applicant / Accused",
                         "Versus",
                         "State of [TO BE FILLED] ... Respondent",
                         "FIR No. [TO BE FILLED] dated [TO BE FILLED], Police Station [TO BE FILLED], u/s [TO BE FILLED: BNS sections]",
                         "APPLICATION UNDER SECTION 480 / 483 OF THE BHARATIYA NAGARIK SURAKSHA SANHITA, 2023 FOR GRANT OF REGULAR BAIL"],
                  "hi": ["जमानत प्रार्थना पत्र संख्या ____ वर्ष ______",
                         "[भरें: अभियुक्त का नाम, पिता का नाम, आयु, पता] ... प्रार्थी / अभियुक्त",
                         "बनाम",
                         "राज्य [भरें] ... प्रत्यर्थी",
                         "प्रथम सूचना रिपोर्ट संख्या [भरें] दिनांक [भरें], थाना [भरें], धारा [भरें: बी.एन.एस. की धाराएँ]",
                         "भारतीय नागरिक सुरक्षा संहिता, 2023 की धारा 480 / 483 के अंतर्गत नियमित जमानत हेतु प्रार्थना पत्र"]},
        "sections": [
            ("1. Brief facts of the prosecution case", "FIR allegations in two or three lines, as alleged",
             "1. अभियोजन कथानक के संक्षिप्त तथ्य", "प्राथमिकी के आरोप दो-तीन पंक्तियों में"),
            ("2. Arrest and custody", "date of arrest; in judicial custody since; stage of investigation / charge-sheet",
             "2. गिरफ्तारी एवं अभिरक्षा", "गिरफ्तारी की तिथि; कब से न्यायिक अभिरक्षा में; विवेचना / आरोप पत्र की स्थिति"),
            ("3. Previous bail applications", "every earlier application in any court, its number, date and result (state 'none' if none)",
             "3. पूर्व जमानत प्रार्थना पत्र", "किसी भी न्यायालय में पूर्व प्रार्थना पत्र, संख्या, तिथि व परिणाम (न हो तो 'कोई नहीं')"),
            ("4. Criminal antecedents", "other cases against the applicant, or a statement that there are none",
             "4. आपराधिक इतिहास", "प्रार्थी के विरुद्ध अन्य मामले, अथवा कोई नहीं होने का कथन"),
            ("5. Grounds for bail", "numbered grounds: role, recovery, nature of evidence, period in custody, parity, health, family",
             "5. जमानत के आधार", "क्रमांकित आधार: भूमिका, बरामदगी, साक्ष्य की प्रकृति, अभिरक्षा अवधि, समानता, स्वास्थ्य, परिवार"),
            ("6. Undertaking", "applicant will join trial, not tamper with evidence or witnesses, abide by any condition",
             "6. वचनबद्धता", "प्रार्थी विचारण में उपस्थित रहेगा, साक्ष्य / साक्षियों को प्रभावित नहीं करेगा, शर्तों का पालन करेगा"),
            ("PRAYER", "release on bail on such terms as the Court deems fit",
             "प्रार्थना", "न्यायालय द्वारा उचित समझी गई शर्तों पर जमानत पर रिहा किया जाए"),
        ],
        "notes": {"en": ["Magistrate: s. 480 BNSS. Sessions Court / High Court: s. 483 BNSS.",
                         "Disclose every earlier bail application; suppression is a ground to refuse or cancel bail (Kusha Duruka v. State of Odisha, (2024) 4 SCC 432).",
                         "Check s. 479 BNSS: an undertrial who has served one-half of the maximum term (one-third for a first-time offender) is entitled to bail, subject to its exceptions.",
                         "Bail guidelines and categories of offences: Satender Kumar Antil v. CBI, (2022) 10 SCC 51.",
                         "Attach: FIR copy, custody certificate / remand papers, earlier orders, supporting affidavit if the court's rules require one."],
                  "hi": ["मजिस्ट्रेट: धारा 480 बी.एन.एस.एस.; सत्र न्यायालय / उच्च न्यायालय: धारा 483 बी.एन.एस.एस.",
                         "हर पूर्व जमानत प्रार्थना पत्र का उल्लेख करें; छिपाना जमानत अस्वीकार / निरस्त होने का आधार है (Kusha Duruka v. State of Odisha, (2024) 4 SCC 432)।",
                         "धारा 479 बी.एन.एस.एस. देखें: अधिकतम दंड की आधी अवधि (प्रथम अपराधी हेतु एक-तिहाई) अभिरक्षा में बिताने पर जमानत का अधिकार, अपवादों सहित।",
                         "जमानत दिशानिर्देश: Satender Kumar Antil v. CBI, (2022) 10 SCC 51।",
                         "संलग्न करें: प्राथमिकी, अभिरक्षा प्रमाण पत्र / रिमांड प्रपत्र, पूर्व आदेश, नियमानुसार शपथ पत्र।"]},
    },
    "bail_anticipatory": {
        "court": "DISTRICT", "group": "Criminal",
        "label": {"en": "Anticipatory bail application (BNSS s. 482)",
                  "hi": "अग्रिम जमानत प्रार्थना पत्र (धारा 482 बी.एन.एस.एस.)"},
        "court_line": {"en": "IN THE COURT OF THE SESSIONS JUDGE, [TO BE FILLED: district]",
                       "hi": "न्यायालय श्रीमान सत्र न्यायाधीश महोदय, [भरें: जिला]"},
        "title": {"en": ["Anticipatory Bail Application No. ____ of ______",
                         "[TO BE FILLED: name, parentage, age, address] ... Applicant",
                         "Versus",
                         "State of [TO BE FILLED] ... Respondent",
                         "FIR No. [TO BE FILLED: or 'apprehended FIR'], Police Station [TO BE FILLED], u/s [TO BE FILLED]",
                         "APPLICATION UNDER SECTION 482 OF THE BHARATIYA NAGARIK SURAKSHA SANHITA, 2023 FOR GRANT OF ANTICIPATORY BAIL"],
                  "hi": ["अग्रिम जमानत प्रार्थना पत्र संख्या ____ वर्ष ______",
                         "[भरें: नाम, पिता का नाम, आयु, पता] ... प्रार्थी",
                         "बनाम",
                         "राज्य [भरें] ... प्रत्यर्थी",
                         "प्रथम सूचना रिपोर्ट संख्या [भरें: अथवा 'आशंकित'], थाना [भरें], धारा [भरें]",
                         "भारतीय नागरिक सुरक्षा संहिता, 2023 की धारा 482 के अंतर्गत अग्रिम जमानत हेतु प्रार्थना पत्र"]},
        "sections": [
            ("1. Facts", "the FIR or complaint, and the applicant's version",
             "1. तथ्य", "प्राथमिकी / शिकायत तथा प्रार्थी का पक्ष"),
            ("2. Reason to believe arrest is likely", "the specific basis of the apprehension (notice, raids, statements)",
             "2. गिरफ्तारी की आशंका का आधार", "आशंका का ठोस आधार (नोटिस, दबिश, कथन)"),
            ("3. Previous applications", "any earlier anticipatory bail application and its result",
             "3. पूर्व प्रार्थना पत्र", "पूर्व अग्रिम जमानत प्रार्थना पत्र व उनका परिणाम"),
            ("4. Grounds", "nature of accusation, antecedents, likelihood of fleeing, whether the accusation is to injure or humiliate (s. 482(1) factors)",
             "4. आधार", "आरोप की प्रकृति, पूर्व इतिहास, फरार होने की संभावना, आरोप अपमानित करने हेतु तो नहीं (धारा 482(1) के कारक)"),
            ("5. Undertaking to cooperate", "will join investigation, not leave India without permission, not influence witnesses (s. 482(2))",
             "5. सहयोग की वचनबद्धता", "विवेचना में सहयोग, बिना अनुमति विदेश न जाना, साक्षियों को प्रभावित न करना (धारा 482(2))"),
            ("PRAYER", "direction that in the event of arrest the applicant be released on bail; interim protection meanwhile",
             "प्रार्थना", "गिरफ्तारी की दशा में जमानत पर रिहा करने का निर्देश; तब तक अंतरिम संरक्षण"),
        ],
        "notes": {"en": ["Lies before the Sessions Court or the High Court (concurrent); check the local practice of approaching Sessions first.",
                         "s. 482(4) BNSS: not available for accusations under s. 65 and s. 70(2) BNS.",
                         "Protection is ordinarily not limited in time: Sushila Aggarwal v. State (NCT of Delhi), (2020) 5 SCC 1.",
                         "Special statutes may bar it (e.g. SC/ST (PoA) Act s. 18) - check before filing."],
                  "hi": ["सत्र न्यायालय या उच्च न्यायालय में (समवर्ती); स्थानीय प्रथा देखें।",
                         "धारा 482(4) बी.एन.एस.एस.: बी.एन.एस. की धारा 65 व 70(2) के आरोपों पर लागू नहीं।",
                         "संरक्षण सामान्यतः समय-सीमित नहीं: Sushila Aggarwal v. State (NCT of Delhi), (2020) 5 SCC 1।",
                         "विशेष अधिनियम रोक सकते हैं (जैसे एस.सी./एस.टी. अधिनियम धारा 18) - दाखिल करने से पहले जाँचें।"]},
    },
    "ni_138": {
        "court": "DISTRICT", "group": "Criminal",
        "label": {"en": "Cheque bounce complaint (NI Act s. 138)",
                  "hi": "चेक अनादरण परिवाद (धारा 138 परक्राम्य लिखत अधिनियम)"},
        "court_line": {"en": "IN THE COURT OF THE [TO BE FILLED: Judicial Magistrate First Class / Metropolitan Magistrate], [TO BE FILLED: place]",
                       "hi": "न्यायालय श्रीमान [भरें: न्यायिक मजिस्ट्रेट प्रथम श्रेणी] महोदय, [भरें: स्थान]"},
        "title": {"en": ["Complaint Case No. ____ of ______",
                         "[TO BE FILLED: complainant's name and address] ... Complainant",
                         "Versus",
                         "[TO BE FILLED: drawer's name and address] ... Accused",
                         "COMPLAINT UNDER SECTION 138 READ WITH SECTION 142 OF THE NEGOTIABLE INSTRUMENTS ACT, 1881 AND SECTION 223 OF THE BHARATIYA NAGARIK SURAKSHA SANHITA, 2023"],
                  "hi": ["परिवाद संख्या ____ वर्ष ______",
                         "[भरें: परिवादी का नाम व पता] ... परिवादी",
                         "बनाम",
                         "[भरें: आहरणकर्ता का नाम व पता] ... अभियुक्त",
                         "परक्राम्य लिखत अधिनियम, 1881 की धारा 138 सहपठित धारा 142 एवं भारतीय नागरिक सुरक्षा संहिता, 2023 की धारा 223 के अंतर्गत परिवाद पत्र"]},
        "sections": [
            ("1. Legally enforceable debt", "how the debt or liability arose, amount, date",
             "1. विधितः प्रवर्तनीय ऋण", "ऋण / दायित्व कैसे उत्पन्न हुआ, राशि, तिथि"),
            ("2. The cheque", "cheque no., date, amount, drawn on which bank and branch",
             "2. चेक का विवरण", "चेक संख्या, दिनांक, राशि, बैंक व शाखा"),
            ("3. Presentation and dishonour", "date presented, date of return memo, reason ('funds insufficient' etc.)",
             "3. प्रस्तुतीकरण एवं अनादरण", "प्रस्तुति की तिथि, वापसी मेमो की तिथि, कारण"),
            ("4. Statutory demand notice", "date sent, mode, date served / deemed served, reply if any",
             "4. वैधानिक माँग नोटिस", "भेजने की तिथि, माध्यम, तामील की तिथि, उत्तर यदि कोई"),
            ("5. Failure to pay and cause of action", "15 days expired on [date]; cause of action arose on [date]",
             "5. भुगतान न करना एवं वाद कारण", "15 दिन [तिथि] को समाप्त; वाद कारण [तिथि] को उत्पन्न"),
            ("6. Jurisdiction and limitation", "s. 142(2): bank branch where the complainant's account is; complaint within one month of cause of action",
             "6. क्षेत्राधिकार एवं परिसीमा", "धारा 142(2): परिवादी का खाता जिस शाखा में; वाद कारण से एक माह के भीतर"),
            ("7. Documents and witnesses", "cheque, return memo, notice, postal receipts / tracking, reply; list of witnesses",
             "7. दस्तावेज़ एवं साक्षी", "चेक, वापसी मेमो, नोटिस, डाक रसीद / ट्रैकिंग, उत्तर; साक्षियों की सूची"),
            ("PRAYER", "summon, try and punish the accused under s. 138; compensation under s. 357 CrPC / s. 395 BNSS; interim compensation under s. 143A",
             "प्रार्थना", "अभियुक्त को तलब कर धारा 138 में दंडित किया जाए; धारा 395 बी.एन.एस.एस. में प्रतिकर; धारा 143A में अंतरिम प्रतिकर"),
        ],
        "notes": {"en": ["Timeline: notice within 30 days of receiving the dishonour information; drawer gets 15 days from receipt of notice; complaint within one month after those 15 days (s. 142(1)(b); delay condonable for sufficient cause).",
                         "Present the cheque within its validity (three months from its date).",
                         "Company drawer: array the company and the persons in charge under s. 141.",
                         "Evidence of the complainant may be given on affidavit (s. 145).",
                         "Attach: original cheque, return memo, notice, postal / courier proof, authority letter if filed through an authorised person."],
                  "hi": ["समय-सीमा: अनादरण की सूचना से 30 दिन में नोटिस; नोटिस प्राप्ति से 15 दिन भुगतान हेतु; उसके बाद एक माह में परिवाद (धारा 142(1)(b); पर्याप्त कारण पर विलंब क्षमा)।",
                         "चेक उसकी वैधता अवधि (तिथि से तीन माह) में प्रस्तुत हो।",
                         "कंपनी आहरणकर्ता: धारा 141 में कंपनी व प्रभारी व्यक्तियों को पक्षकार बनाएँ।",
                         "परिवादी का साक्ष्य शपथ पत्र पर (धारा 145)।",
                         "संलग्न: मूल चेक, वापसी मेमो, नोटिस, डाक / कूरियर प्रमाण, प्राधिकार पत्र।"]},
    },
    "maintenance_144": {
        "court": "DISTRICT", "group": "Family",
        "label": {"en": "Maintenance application (BNSS s. 144)",
                  "hi": "भरण-पोषण प्रार्थना पत्र (धारा 144 बी.एन.एस.एस.)"},
        "court_line": {"en": "IN THE COURT OF THE [TO BE FILLED: Principal Judge, Family Court / Judicial Magistrate], [TO BE FILLED: place]",
                       "hi": "न्यायालय श्रीमान [भरें: प्रधान न्यायाधीश, कुटुंब न्यायालय / न्यायिक मजिस्ट्रेट] महोदय, [भरें: स्थान]"},
        "title": {"en": ["Maintenance Case No. ____ of ______",
                         "[TO BE FILLED: applicant(s) - wife / children / parents, with address] ... Applicant(s)",
                         "Versus",
                         "[TO BE FILLED: respondent's name and address] ... Respondent",
                         "APPLICATION UNDER SECTION 144 OF THE BHARATIYA NAGARIK SURAKSHA SANHITA, 2023 FOR MAINTENANCE"],
                  "hi": ["भरण-पोषण वाद संख्या ____ वर्ष ______",
                         "[भरें: प्रार्थी - पत्नी / संतान / माता-पिता, पता सहित] ... प्रार्थी",
                         "बनाम",
                         "[भरें: विपक्षी का नाम व पता] ... विपक्षी",
                         "भारतीय नागरिक सुरक्षा संहिता, 2023 की धारा 144 के अंतर्गत भरण-पोषण हेतु प्रार्थना पत्र"]},
        "sections": [
            ("1. Relationship", "marriage date and place / parentage of children",
             "1. संबंध", "विवाह की तिथि व स्थान / संतान का विवरण"),
            ("2. Neglect or refusal", "when and how the respondent neglected or refused to maintain",
             "2. उपेक्षा अथवा इनकार", "विपक्षी ने कब व कैसे भरण-पोषण से इनकार किया"),
            ("3. Applicant unable to maintain herself / himself", "income, if any, and needs",
             "3. प्रार्थी स्वयं का भरण-पोषण करने में असमर्थ", "आय, यदि कोई, तथा आवश्यकताएँ"),
            ("4. Respondent's means", "occupation, income, property",
             "4. विपक्षी के साधन", "व्यवसाय, आय, संपत्ति"),
            ("5. Jurisdiction", "where the respondent is, or where the applicant resides, or where they last resided together",
             "5. क्षेत्राधिकार", "जहाँ विपक्षी है, या प्रार्थी निवास करता है, या अंतिम बार साथ रहे"),
            ("6. Other proceedings", "any maintenance awarded or claimed under HMA / DV Act / other law",
             "6. अन्य कार्यवाहियाँ", "हि.वि.अ. / घरेलू हिंसा अधिनियम / अन्य विधि में दावा या आदेश"),
            ("PRAYER", "monthly maintenance of Rs. [amount]; interim maintenance and expenses of proceeding pending disposal",
             "प्रार्थना", "रु. [राशि] मासिक भरण-पोषण; निस्तारण तक अंतरिम भरण-पोषण व वाद व्यय"),
        ],
        "notes": {"en": ["Both parties must file the affidavit of disclosure of assets and liabilities: Rajnesh v. Neha, (2021) 2 SCC 324.",
                         "Interim maintenance is to be decided, as far as possible, within 60 days of service of notice (s. 144 proviso).",
                         "Adjust overlapping awards under other laws (Rajnesh v. Neha).",
                         "Attach: marriage proof, birth certificates of children, income proof, disclosure affidavit."],
                  "hi": ["दोनों पक्ष संपत्ति व दायित्व प्रकटीकरण शपथ पत्र दाखिल करें: Rajnesh v. Neha, (2021) 2 SCC 324।",
                         "अंतरिम भरण-पोषण, यथासंभव, नोटिस तामील से 60 दिन में (धारा 144 परंतुक)।",
                         "अन्य विधियों के आदेशों का समायोजन (Rajnesh v. Neha)।",
                         "संलग्न: विवाह प्रमाण, संतान के जन्म प्रमाण पत्र, आय प्रमाण, प्रकटीकरण शपथ पत्र।"]},
    },
    "dv_12": {
        "court": "DISTRICT", "group": "Family",
        "label": {"en": "Domestic violence application (PWDV Act s. 12)",
                  "hi": "घरेलू हिंसा आवेदन (धारा 12 घरेलू हिंसा से महिलाओं का संरक्षण अधिनियम)"},
        "court_line": {"en": "IN THE COURT OF THE [TO BE FILLED: Judicial Magistrate First Class / Metropolitan Magistrate], [TO BE FILLED: place]",
                       "hi": "न्यायालय श्रीमान [भरें: न्यायिक मजिस्ट्रेट प्रथम श्रेणी] महोदय, [भरें: स्थान]"},
        "title": {"en": ["Complaint / Application No. ____ of ______",
                         "[TO BE FILLED: aggrieved person's name and address] ... Aggrieved Person",
                         "Versus",
                         "[TO BE FILLED: respondent(s) with relationship] ... Respondent(s)",
                         "APPLICATION UNDER SECTION 12 OF THE PROTECTION OF WOMEN FROM DOMESTIC VIOLENCE ACT, 2005"],
                  "hi": ["आवेदन संख्या ____ वर्ष ______",
                         "[भरें: व्यथित महिला का नाम व पता] ... व्यथित व्यक्ति",
                         "बनाम",
                         "[भरें: प्रत्यर्थी, संबंध सहित] ... प्रत्यर्थी",
                         "घरेलू हिंसा से महिलाओं का संरक्षण अधिनियम, 2005 की धारा 12 के अंतर्गत आवेदन"]},
        "sections": [
            ("1. Domestic relationship and shared household", "relationship with each respondent; address of the shared household",
             "1. घरेलू संबंध एवं साझी गृहस्थी", "प्रत्येक प्रत्यर्थी से संबंध; साझी गृहस्थी का पता"),
            ("2. Incidents of domestic violence", "dated incidents: physical, sexual, verbal / emotional, economic (s. 3)",
             "2. घरेलू हिंसा की घटनाएँ", "तिथिवार घटनाएँ: शारीरिक, लैंगिक, मौखिक / भावनात्मक, आर्थिक (धारा 3)"),
            ("3. Domestic Incident Report", "DIR by the Protection Officer, if any, and its date",
             "3. घरेलू घटना रिपोर्ट", "संरक्षण अधिकारी की डी.आई.आर., यदि कोई, व तिथि"),
            ("4. Children and stridhan", "children's details; stridhan and articles held by respondents",
             "4. संतान एवं स्त्रीधन", "संतान का विवरण; प्रत्यर्थियों के पास स्त्रीधन व सामान"),
            ("5. Other proceedings", "any maintenance, divorce or criminal case between the parties",
             "5. अन्य कार्यवाहियाँ", "पक्षों के मध्य भरण-पोषण, तलाक या आपराधिक मामले"),
            ("PRAYER", "protection (s. 18), residence (s. 19), monetary relief (s. 20), custody (s. 21), compensation (s. 22), interim / ex parte orders (s. 23)",
             "प्रार्थना", "संरक्षण (धारा 18), निवास (धारा 19), आर्थिक अनुतोष (धारा 20), अभिरक्षा (धारा 21), प्रतिकर (धारा 22), अंतरिम / एकपक्षीय आदेश (धारा 23)"),
        ],
        "notes": {"en": ["Use Form II of the PWDV Rules, 2006 where the court insists on the form; ex parte interim relief needs an affidavit in Form III (s. 23(2)).",
                         "First hearing ordinarily within three days of receipt (s. 12(4)); disposal within 60 days of first hearing (s. 12(5)).",
                         "Jurisdiction (s. 27): where the aggrieved person resides or works, where the respondent resides, or where the cause arose."],
                  "hi": ["जहाँ न्यायालय प्रपत्र चाहे वहाँ घरेलू हिंसा नियम, 2006 का प्रपत्र II; एकपक्षीय अंतरिम आदेश हेतु प्रपत्र III में शपथ पत्र (धारा 23(2))।",
                         "प्रथम सुनवाई सामान्यतः तीन दिन में (धारा 12(4)); प्रथम सुनवाई से 60 दिन में निस्तारण (धारा 12(5))।",
                         "क्षेत्राधिकार (धारा 27): जहाँ व्यथित व्यक्ति रहती / कार्य करती है, जहाँ प्रत्यर्थी रहता है, या जहाँ वाद कारण उत्पन्न हुआ।"]},
    },
    # ---------------- Civil ----------------
    "plaint": {
        "court": "DISTRICT", "group": "Civil",
        "label": {"en": "Plaint (CPC Order VII)", "hi": "वाद पत्र (आदेश 7 सि.प्र.सं.)"},
        "court_line": {"en": "IN THE COURT OF THE [TO BE FILLED: Civil Judge (Junior / Senior Division) / District Judge], [TO BE FILLED: place]",
                       "hi": "न्यायालय श्रीमान [भरें: सिविल न्यायाधीश (कनिष्ठ / वरिष्ठ खंड) / जिला न्यायाधीश] महोदय, [भरें: स्थान]"},
        "title": {"en": ["Civil Suit No. ____ of ______",
                         "[TO BE FILLED: plaintiff's name, parentage, age, address] ... Plaintiff",
                         "Versus",
                         "[TO BE FILLED: defendant's name, parentage, age, address] ... Defendant",
                         "SUIT FOR [TO BE FILLED: declaration / possession / recovery of Rs. ___ / permanent injunction]",
                         "PLAINT UNDER ORDER VII RULE 1 OF THE CODE OF CIVIL PROCEDURE, 1908"],
                  "hi": ["मूल वाद संख्या ____ वर्ष ______",
                         "[भरें: वादी का नाम, पिता का नाम, आयु, पता] ... वादी",
                         "बनाम",
                         "[भरें: प्रतिवादी का नाम, पिता का नाम, आयु, पता] ... प्रतिवादी",
                         "वाद [भरें: घोषणा / कब्जा / रु. ___ की वसूली / स्थायी निषेधाज्ञा] हेतु",
                         "सिविल प्रक्रिया संहिता, 1908 के आदेश 7 नियम 1 के अंतर्गत वाद पत्र"]},
        "sections": [
            ("1. Parties", "description of plaintiff and defendant; minors / persons of unsound mind so stated",
             "1. पक्षकार", "वादी व प्रतिवादी का विवरण; अवयस्क / विकृतचित्त हो तो उल्लेख"),
            ("2. Facts constituting the cause of action", "numbered paragraphs, in date order",
             "2. वाद कारण गठित करने वाले तथ्य", "क्रमांकित प्रस्तर, तिथि क्रम में"),
            ("3. Cause of action and when it arose", "date(s) and place",
             "3. वाद कारण एवं उत्पत्ति की तिथि", "तिथि एवं स्थान"),
            ("4. Jurisdiction", "territorial (ss. 16-20 CPC) and pecuniary",
             "4. क्षेत्राधिकार", "क्षेत्रीय (धारा 16-20 सि.प्र.सं.) एवं आर्थिक"),
            ("5. Limitation", "article of the Limitation Act, 1963 and why the suit is within time",
             "5. परिसीमा", "परिसीमा अधिनियम, 1963 का अनुच्छेद व वाद समय-सीमा में क्यों"),
            ("6. Valuation and court fee", "value for jurisdiction and for court fee under the State Court Fees Act",
             "6. मूल्यांकन एवं न्याय शुल्क", "क्षेत्राधिकार व न्याय शुल्क हेतु मूल्यांकन (राज्य न्याय शुल्क अधिनियम)"),
            ("7. No other suit", "no suit on the same cause between the parties is pending or decided",
             "7. अन्य वाद नहीं", "पक्षों के मध्य समान वाद कारण पर कोई वाद लंबित या निर्णीत नहीं"),
            ("PRAYER", "each relief separately: decree for ___; costs; any other relief",
             "प्रार्थना", "प्रत्येक अनुतोष पृथक: ___ की डिक्री; वाद व्यय; अन्य अनुतोष"),
            ("VERIFICATION (Order VI Rule 15)", "paragraphs true to knowledge / on information believed true; place and date",
             "सत्यापन (आदेश 6 नियम 15)", "कौन से प्रस्तर स्वयं के ज्ञान से / प्राप्त जानकारी से; स्थान व तिथि"),
        ],
        "notes": {"en": ["Order VII Rule 1 particulars are mandatory; a plaint missing cause of action or barred by law faces rejection under Order VII Rule 11.",
                         "Suit against Government / public officer: two months' notice under s. 80 CPC (or leave under s. 80(2)).",
                         "Commercial suit (Commercial Courts Act, 2015): pre-institution mediation under s. 12A unless urgent interim relief is sought, and a statement of truth.",
                         "File the list of documents relied on (Order VII Rule 14) and an affidavit supporting the plaint where the High Court rules require it."],
                  "hi": ["आदेश 7 नियम 1 के विवरण अनिवार्य; वाद कारण न होने या विधि द्वारा वर्जित होने पर आदेश 7 नियम 11 में वाद पत्र निरस्त हो सकता है।",
                         "सरकार / लोक अधिकारी के विरुद्ध वाद: धारा 80 सि.प्र.सं. में दो माह का नोटिस (या धारा 80(2) में अनुमति)।",
                         "वाणिज्यिक वाद: धारा 12A में संस्थापन-पूर्व मध्यस्थता (तत्काल अंतरिम अनुतोष न माँगा हो तो), व सत्य कथन।",
                         "आदेश 7 नियम 14 में दस्तावेज़ों की सूची; उच्च न्यायालय नियमानुसार समर्थन शपथ पत्र।"]},
    },
    "written_statement": {
        "court": "DISTRICT", "group": "Civil",
        "label": {"en": "Written statement (CPC Order VIII)", "hi": "लिखित कथन / जवाब दावा (आदेश 8 सि.प्र.सं.)"},
        "court_line": {"en": "IN THE COURT OF THE [TO BE FILLED: court], [TO BE FILLED: place]",
                       "hi": "न्यायालय श्रीमान [भरें: न्यायालय] महोदय, [भरें: स्थान]"},
        "title": {"en": ["Civil Suit No. [TO BE FILLED] of ______",
                         "[TO BE FILLED] ... Plaintiff",
                         "Versus",
                         "[TO BE FILLED] ... Defendant",
                         "WRITTEN STATEMENT ON BEHALF OF DEFENDANT NO. [TO BE FILLED] UNDER ORDER VIII OF THE CODE OF CIVIL PROCEDURE, 1908"],
                  "hi": ["मूल वाद संख्या [भरें] वर्ष ______",
                         "[भरें] ... वादी",
                         "बनाम",
                         "[भरें] ... प्रतिवादी",
                         "सिविल प्रक्रिया संहिता, 1908 के आदेश 8 के अंतर्गत प्रतिवादी संख्या [भरें] की ओर से लिखित कथन"]},
        "sections": [
            ("PRELIMINARY OBJECTIONS", "maintainability, limitation, jurisdiction, valuation / court fee, non-joinder, res judicata, bar of law",
             "प्रारंभिक आपत्तियाँ", "पोषणीयता, परिसीमा, क्षेत्राधिकार, मूल्यांकन / न्याय शुल्क, असंयोजन, पूर्व-न्याय, वैधानिक वर्जन"),
            ("REPLY ON MERITS (para-wise)", "each plaint paragraph admitted or specifically denied; no evasive denial (Order VIII Rules 3-5)",
             "गुणदोष पर उत्तर (प्रस्तरवार)", "वाद पत्र का प्रत्येक प्रस्तर स्वीकार या विशेष रूप से अस्वीकार (आदेश 8 नियम 3-5)"),
            ("ADDITIONAL PLEAS", "the defendant's own version and new facts",
             "अतिरिक्त कथन", "प्रतिवादी का अपना पक्ष व नए तथ्य"),
            ("SET-OFF / COUNTER-CLAIM (if any)", "Order VIII Rule 6 / 6A, with valuation and court fee",
             "मुजराई / प्रतिदावा (यदि कोई)", "आदेश 8 नियम 6 / 6A, मूल्यांकन व न्याय शुल्क सहित"),
            ("PRAYER", "dismissal of the suit with costs",
             "प्रार्थना", "वाद व्यय सहित वाद निरस्त किया जाए"),
            ("VERIFICATION (Order VI Rule 15)", "paragraph-wise source of knowledge; place and date",
             "सत्यापन (आदेश 6 नियम 15)", "प्रस्तरवार ज्ञान का स्रोत; स्थान व तिथि"),
        ],
        "notes": {"en": ["Due within 30 days of service of summons; extendable up to 90 days in ordinary suits (Order VIII Rule 1; Kailash v. Nanhku, (2005) 4 SCC 480).",
                         "Commercial suits: 120 days is the outer limit and cannot be extended (SCG Contracts (India) v. K.S. Chamankar Infrastructure, (2019) 12 SCC 210).",
                         "A fact not specifically denied may be taken as admitted (Order VIII Rule 5).",
                         "File the list of documents relied on (Order VIII Rule 1A)."],
                  "hi": ["समन तामील से 30 दिन में; सामान्य वादों में 90 दिन तक बढ़ सकता है (आदेश 8 नियम 1; Kailash v. Nanhku, (2005) 4 SCC 480)।",
                         "वाणिज्यिक वाद: 120 दिन अंतिम सीमा, विस्तार नहीं (SCG Contracts v. K.S. Chamankar, (2019) 12 SCC 210)।",
                         "जो तथ्य विशेष रूप से अस्वीकार नहीं, वह स्वीकृत माना जा सकता है (आदेश 8 नियम 5)।",
                         "आदेश 8 नियम 1A में दस्तावेज़ों की सूची दाखिल करें।"]},
    },
    "injunction_o39": {
        "court": "DISTRICT", "group": "Civil",
        "label": {"en": "Temporary injunction application (CPC O. XXXIX R. 1 & 2)",
                  "hi": "अस्थायी निषेधाज्ञा प्रार्थना पत्र (आदेश 39 नियम 1 व 2 सि.प्र.सं.)"},
        "court_line": {"en": "IN THE COURT OF THE [TO BE FILLED: court], [TO BE FILLED: place]",
                       "hi": "न्यायालय श्रीमान [भरें: न्यायालय] महोदय, [भरें: स्थान]"},
        "title": {"en": ["I.A. No. ____ of ______ in Civil Suit No. [TO BE FILLED] of ______",
                         "[TO BE FILLED] ... Plaintiff / Applicant",
                         "Versus",
                         "[TO BE FILLED] ... Defendant / Respondent",
                         "APPLICATION UNDER ORDER XXXIX RULES 1 AND 2 READ WITH SECTION 151 OF THE CODE OF CIVIL PROCEDURE, 1908"],
                  "hi": ["अंतरिम प्रार्थना पत्र संख्या ____ वर्ष ______, मूल वाद संख्या [भरें] में",
                         "[भरें] ... वादी / प्रार्थी",
                         "बनाम",
                         "[भरें] ... प्रतिवादी / विपक्षी",
                         "सिविल प्रक्रिया संहिता, 1908 के आदेश 39 नियम 1 व 2 सहपठित धारा 151 के अंतर्गत प्रार्थना पत्र"]},
        "sections": [
            ("1. The suit and the property", "suit filed for ___; description and boundaries of the property",
             "1. वाद एवं संपत्ति", "वाद ___ हेतु; संपत्ति का विवरण व चौहद्दी"),
            ("2. Threatened act", "what the defendant is doing or threatens, and when",
             "2. आशंकित कृत्य", "प्रतिवादी क्या कर रहा है या करने की धमकी, कब"),
            ("3. Prima facie case", "title / possession / right shown by documents",
             "3. प्रथम दृष्टया मामला", "दस्तावेज़ों से स्वत्व / कब्जा / अधिकार"),
            ("4. Balance of convenience", "why greater harm falls on the plaintiff if relief is refused",
             "4. सुविधा का संतुलन", "अनुतोष न मिलने पर वादी को अधिक हानि क्यों"),
            ("5. Irreparable injury", "why damages are not an adequate remedy",
             "5. अपूरणीय क्षति", "क्षतिपूर्ति पर्याप्त उपचार क्यों नहीं"),
            ("6. Urgency (if ex parte relief sought)", "why notice would defeat the object (Order XXXIX Rule 3)",
             "6. तात्कालिकता (एकपक्षीय अनुतोष हेतु)", "नोटिस से उद्देश्य क्यों विफल होगा (आदेश 39 नियम 3)"),
            ("PRAYER", "restrain the defendant from ___ till disposal of the suit; ad interim ex parte order meanwhile",
             "प्रार्थना", "वाद निस्तारण तक प्रतिवादी को ___ से रोका जाए; तब तक अंतरिम एकपक्षीय आदेश"),
        ],
        "notes": {"en": ["Supported by an affidavit; the three tests are prima facie case, balance of convenience and irreparable injury (Dalpat Kumar v. Prahlad Singh, (1992) 1 SCC 719).",
                         "If ex parte relief is granted, Order XXXIX Rule 3 proviso requires sending the defendant the application, affidavit, plaint and documents immediately.",
                         "Check for a caveat (s. 148A CPC) before moving ex parte.",
                         "Suppression of material facts defeats equitable relief - disclose earlier litigation."],
                  "hi": ["शपथ पत्र से समर्थित; तीन कसौटियाँ - प्रथम दृष्टया मामला, सुविधा का संतुलन, अपूरणीय क्षति (Dalpat Kumar v. Prahlad Singh, (1992) 1 SCC 719)।",
                         "एकपक्षीय आदेश होने पर आदेश 39 नियम 3 परंतुक: प्रार्थना पत्र, शपथ पत्र, वाद पत्र व दस्तावेज़ प्रतिवादी को तुरंत भेजें।",
                         "एकपक्षीय से पूर्व कैविएट (धारा 148A) जाँचें।",
                         "तथ्य छिपाने से साम्यिक अनुतोष नहीं मिलता - पूर्व मुकदमों का उल्लेख करें।"]},
    },
    "execution": {
        "court": "DISTRICT", "group": "Civil",
        "label": {"en": "Execution petition (CPC O. XXI R. 11)", "hi": "निष्पादन प्रार्थना पत्र / इजराय (आदेश 21 नियम 11 सि.प्र.सं.)"},
        "court_line": {"en": "IN THE COURT OF THE [TO BE FILLED: court that passed the decree / transferee court], [TO BE FILLED: place]",
                       "hi": "न्यायालय श्रीमान [भरें: डिक्री पारित करने वाला / अंतरिती न्यायालय] महोदय, [भरें: स्थान]"},
        "title": {"en": ["Execution Petition No. ____ of ______",
                         "[TO BE FILLED] ... Decree Holder",
                         "Versus",
                         "[TO BE FILLED] ... Judgment Debtor",
                         "APPLICATION FOR EXECUTION OF DECREE UNDER ORDER XXI RULE 11(2) OF THE CODE OF CIVIL PROCEDURE, 1908"],
                  "hi": ["निष्पादन वाद संख्या ____ वर्ष ______",
                         "[भरें] ... डिक्रीदार",
                         "बनाम",
                         "[भरें] ... निर्णीत ऋणी",
                         "सिविल प्रक्रिया संहिता, 1908 के आदेश 21 नियम 11(2) के अंतर्गत डिक्री के निष्पादन हेतु प्रार्थना पत्र"]},
        "sections": [
            ("(a) Number of the suit", "", "(क) वाद संख्या", ""),
            ("(b) Names of the parties", "", "(ख) पक्षकारों के नाम", ""),
            ("(c) Date of the decree", "", "(ग) डिक्री की तिथि", ""),
            ("(d) Whether any appeal has been preferred", "appeal number, court, result / stay", "(घ) क्या अपील की गई", "अपील संख्या, न्यायालय, परिणाम / स्थगन"),
            ("(e) Payment or adjustment after decree", "", "(ङ) डिक्री के बाद भुगतान या समायोजन", ""),
            ("(f) Previous execution applications", "dates and results", "(च) पूर्व निष्पादन प्रार्थना पत्र", "तिथि व परिणाम"),
            ("(g) Amount with interest due under the decree / other relief", "", "(छ) डिक्री के अधीन ब्याज सहित देय राशि / अन्य अनुतोष", ""),
            ("(h) Costs awarded", "", "(ज) दिलाया गया वाद व्यय", ""),
            ("(i) Person against whom execution is sought", "", "(झ) जिसके विरुद्ध निष्पादन चाहा गया", ""),
            ("(j) Mode of assistance required", "attachment and sale of property (with schedule) / arrest / delivery of possession / other",
             "(ञ) अपेक्षित सहायता का प्रकार", "संपत्ति की कुर्की व नीलामी (अनुसूची सहित) / गिरफ्तारी / कब्जा दिलाना / अन्य"),
            ("VERIFICATION (Order XXI Rule 11(2))", "", "सत्यापन (आदेश 21 नियम 11(2))", ""),
        ],
        "notes": {"en": ["The tabular particulars of Order XXI Rule 11(2) are mandatory; attach a certified copy of the decree.",
                         "Limitation: 12 years from the decree becoming enforceable (Art. 136, Limitation Act); none for a decree of perpetual injunction.",
                         "Executing courts are to dispose of execution within six months (Rahul S. Shah v. Jinendra Kumar Gandhi, (2021) 6 SCC 418).",
                         "For attachment of immovable property give the schedule required by Order XXI Rule 13."],
                  "hi": ["आदेश 21 नियम 11(2) के सारणीबद्ध विवरण अनिवार्य; डिक्री की प्रमाणित प्रति संलग्न करें।",
                         "परिसीमा: डिक्री प्रवर्तनीय होने से 12 वर्ष (अनुच्छेद 136); स्थायी निषेधाज्ञा की डिक्री हेतु कोई सीमा नहीं।",
                         "निष्पादन छह माह में निस्तारित हो (Rahul S. Shah v. Jinendra Kumar Gandhi, (2021) 6 SCC 418)।",
                         "अचल संपत्ति की कुर्की हेतु आदेश 21 नियम 13 की अनुसूची दें।"]},
    },
    "mact_166": {
        "court": "DISTRICT", "group": "Civil",
        "label": {"en": "Motor accident claim petition (MV Act s. 166)", "hi": "मोटर दुर्घटना क्लेम याचिका (धारा 166 मोटर यान अधिनियम)"},
        "court_line": {"en": "BEFORE THE MOTOR ACCIDENT CLAIMS TRIBUNAL, [TO BE FILLED: place]",
                       "hi": "समक्ष मोटर दुर्घटना दावा अधिकरण, [भरें: स्थान]"},
        "title": {"en": ["MACT Case No. ____ of ______",
                         "[TO BE FILLED: claimant(s), relationship to the deceased / injured, addresses] ... Claimant(s)",
                         "Versus",
                         "1. [TO BE FILLED: driver]  2. [TO BE FILLED: owner]  3. [TO BE FILLED: insurance company] ... Respondents",
                         "CLAIM PETITION UNDER SECTION 166 OF THE MOTOR VEHICLES ACT, 1988"],
                  "hi": ["क्लेम वाद संख्या ____ वर्ष ______",
                         "[भरें: दावेदार, मृतक / घायल से संबंध, पता] ... दावेदार",
                         "बनाम",
                         "1. [भरें: चालक]  2. [भरें: स्वामी]  3. [भरें: बीमा कंपनी] ... विपक्षीगण",
                         "मोटर यान अधिनियम, 1988 की धारा 166 के अंतर्गत क्लेम याचिका"]},
        "sections": [
            ("1. The accident", "date, time, place; how it happened; vehicle number(s)",
             "1. दुर्घटना", "तिथि, समय, स्थान; कैसे हुई; वाहन संख्या"),
            ("2. FIR and police papers", "FIR no., police station, charge-sheet, FAR / IAR (s. 159)",
             "2. प्रथम सूचना रिपोर्ट एवं पुलिस प्रपत्र", "प्रा.सू.रि. संख्या, थाना, आरोप पत्र, एफ.ए.आर. / आई.ए.आर. (धारा 159)"),
            ("3. Deceased / injured", "name, age, occupation, monthly income, dependants",
             "3. मृतक / घायल", "नाम, आयु, व्यवसाय, मासिक आय, आश्रित"),
            ("4. Injuries and treatment", "nature of injuries, hospital, expenses, disability %",
             "4. चोटें एवं उपचार", "चोटों की प्रकृति, अस्पताल, व्यय, निःशक्तता %"),
            ("5. Vehicle, driver, owner, insurer", "registration, licence, policy no. and validity",
             "5. वाहन, चालक, स्वामी, बीमाकर्ता", "पंजीकरण, अनुज्ञप्ति, पॉलिसी संख्या व वैधता"),
            ("6. Compensation claimed", "head-wise: loss of dependency / income, future prospects, medical, conventional heads",
             "6. दावा की गई प्रतिकर राशि", "मदवार: आश्रितता / आय की हानि, भावी संभावनाएँ, चिकित्सा, पारंपरिक मदें"),
            ("7. Jurisdiction", "s. 166(2): where the accident occurred, or the claimant resides / works, or the respondent resides",
             "7. क्षेत्राधिकार", "धारा 166(2): जहाँ दुर्घटना हुई, या दावेदार रहता / कार्य करता है, या विपक्षी रहता है"),
            ("PRAYER", "award of Rs. [amount] with interest jointly and severally against the respondents",
             "प्रार्थना", "विपक्षीगण से संयुक्त व पृथक रूप से रु. [राशि] ब्याज सहित दिलाई जाए"),
        ],
        "notes": {"en": ["Computation heads: Sarla Verma v. DTC, (2009) 6 SCC 121 (multiplier) and National Insurance Co. v. Pranay Sethi, (2017) 16 SCC 680 (future prospects, conventional heads).",
                         "s. 166(3) (2019 amendment) prescribes six months from the accident - check the current position in your High Court before relying on or contesting it.",
                         "s. 164 provides fixed compensation (Rs. 5 lakh death / Rs. 2.5 lakh grievous hurt) without proof of fault; a claimant chooses s. 164 or s. 166.",
                         "Attach: FIR, post-mortem / MLC, medical bills, income proof, age proof, DL, RC, insurance policy."],
                  "hi": ["गणना: Sarla Verma v. DTC, (2009) 6 SCC 121 (गुणक) एवं National Insurance Co. v. Pranay Sethi, (2017) 16 SCC 680 (भावी संभावनाएँ, पारंपरिक मदें)।",
                         "धारा 166(3) (2019 संशोधन) में दुर्घटना से छह माह - अपने उच्च न्यायालय की वर्तमान स्थिति जाँचें।",
                         "धारा 164: दोष सिद्ध किए बिना निश्चित प्रतिकर (मृत्यु रु. 5 लाख / घोर उपहति रु. 2.5 लाख); दावेदार धारा 164 या 166 चुने।",
                         "संलग्न: प्रा.सू.रि., पोस्टमार्टम / एम.एल.सी., चिकित्सा बिल, आय प्रमाण, आयु प्रमाण, डी.एल., आर.सी., बीमा पॉलिसी।"]},
    },
    # ---------------- Notices ----------------
    "legal_notice": {
        "court": "DISTRICT", "group": "Notices",
        "label": {"en": "Legal notice", "hi": "विधिक नोटिस"},
        "court_line": {"en": "[TO BE FILLED: advocate's name, enrolment no., chamber address, phone, email]",
                       "hi": "[भरें: अधिवक्ता का नाम, नामांकन संख्या, कार्यालय का पता, फ़ोन, ईमेल]"},
        "title": {"en": ["Ref. No. [TO BE FILLED]                                Date: [TO BE FILLED]",
                         "By Registered Post A.D. / Speed Post / Email",
                         "To,",
                         "[TO BE FILLED: noticee's name and full address]",
                         "Subject: LEGAL NOTICE [TO BE FILLED: e.g. for recovery of Rs. ___ / under s. 138 NI Act / under s. 80 CPC]"],
                  "hi": ["संदर्भ संख्या [भरें]                                दिनांक: [भरें]",
                         "रजिस्टर्ड डाक ए.डी. / स्पीड पोस्ट / ईमेल द्वारा",
                         "सेवा में,",
                         "[भरें: नोटिस प्राप्तकर्ता का नाम व पूरा पता]",
                         "विषय: विधिक नोटिस [भरें: जैसे रु. ___ की वसूली / धारा 138 प.लि. अधिनियम / धारा 80 सि.प्र.सं.]"]},
        "sections": [
            ("Opening", "Under instructions from and on behalf of my client [name, address], I serve upon you the following notice:",
             "प्रारंभ", "मेरे मुवक्किल [नाम, पता] के निर्देश व उनकी ओर से आपको निम्न नोटिस दिया जाता है:"),
            ("1. Facts", "numbered, dated facts",
             "1. तथ्य", "क्रमांकित, तिथिवार तथ्य"),
            ("2. Your liability / breach", "the legal basis of the claim",
             "2. आपका दायित्व / उल्लंघन", "दावे का विधिक आधार"),
            ("3. Demand", "what the noticee must do, and within how many days of receipt",
             "3. माँग", "प्राप्तकर्ता को क्या करना है, प्राप्ति से कितने दिन में"),
            ("4. Consequence", "civil / criminal proceedings at the noticee's risk as to costs",
             "4. परिणाम", "सिविल / आपराधिक कार्यवाही, व्यय का दायित्व प्राप्तकर्ता का"),
            ("Signature", "Advocate for the client; copy retained in office",
             "हस्ताक्षर", "मुवक्किल के अधिवक्ता; प्रति कार्यालय में सुरक्षित"),
        ],
        "notes": {"en": ["s. 138 NI notice: demand the cheque amount; other sums may be added only if the cheque amount is stated separately. Send within 30 days of the dishonour information.",
                         "s. 80 CPC notice to Government: two months must expire before the suit; state the cause of action, name, description, residence and relief.",
                         "Keep postal receipts, tracking print-outs and the A.D. card - they prove service."],
                  "hi": ["धारा 138 नोटिस: चेक की राशि की माँग; अन्य राशि केवल तभी जोड़ें जब चेक राशि पृथक लिखी हो। अनादरण सूचना से 30 दिन में भेजें।",
                         "धारा 80 सि.प्र.सं. में सरकार को नोटिस: वाद से पूर्व दो माह बीतें; वाद कारण, नाम, विवरण, निवास व अनुतोष लिखें।",
                         "डाक रसीद, ट्रैकिंग प्रिंट व ए.डी. कार्ड रखें - ये तामील का प्रमाण हैं।"]},
    },
    # ---------------- High Court ----------------
    "writ_226": {
        "court": "HC", "group": "High Court",
        "label": {"en": "Writ petition (Article 226)", "hi": "रिट याचिका (अनुच्छेद 226)"},
        "court_line": {"en": "IN THE HIGH COURT OF [TO BE FILLED] AT [TO BE FILLED]",
                       "hi": "माननीय उच्च न्यायालय [भरें], [भरें: पीठ]"},
        "title": {"en": ["Writ Petition ([TO BE FILLED: Civil / Criminal]) No. ____ of ______",
                         "[TO BE FILLED] ... Petitioner",
                         "Versus",
                         "[TO BE FILLED: State / authority and officers] ... Respondents",
                         "PETITION UNDER ARTICLE 226 OF THE CONSTITUTION OF INDIA FOR ISSUANCE OF A WRIT IN THE NATURE OF [TO BE FILLED: certiorari / mandamus / ...]"],
                  "hi": ["रिट याचिका ([भरें: सिविल / आपराधिक]) संख्या ____ वर्ष ______",
                         "[भरें] ... याची",
                         "बनाम",
                         "[भरें: राज्य / प्राधिकारी व अधिकारी] ... प्रत्यर्थीगण",
                         "भारत के संविधान के अनुच्छेद 226 के अंतर्गत [भरें: उत्प्रेषण / परमादेश / ...] की प्रकृति की रिट हेतु याचिका"]},
        "sections": [
            ("1. Impugned action", "order / action challenged, its date and authority",
             "1. आक्षेपित कार्यवाही", "चुनौती दिया गया आदेश / कार्यवाही, तिथि व प्राधिकारी"),
            ("2. Facts", "numbered, in date order",
             "2. तथ्य", "क्रमांकित, तिथि क्रम में"),
            ("3. Rights infringed and grounds", "lettered grounds",
             "3. अधिकारों का उल्लंघन एवं आधार", "अक्षरांकित आधार"),
            ("4. Alternative remedy", "why the writ remedy is appropriate despite any alternative remedy",
             "4. वैकल्पिक उपचार", "वैकल्पिक उपचार होते हुए भी रिट क्यों उचित"),
            ("5. Territorial jurisdiction", "cause of action within the Court's territory (Art. 226(2))",
             "5. क्षेत्रीय अधिकारिता", "वाद कारण न्यायालय की सीमा में (अनुच्छेद 226(2))"),
            ("6. No other petition", "no petition on the same cause filed in this or any other court",
             "6. अन्य याचिका नहीं", "समान वाद कारण पर किसी न्यायालय में अन्य याचिका नहीं"),
            ("PRAYER", "main reliefs; interim relief",
             "प्रार्थना", "मुख्य अनुतोष; अंतरिम अनुतोष"),
        ],
        "notes": {"en": ["Each High Court has its own rules on synopsis, list of dates, index and affidavit - check the Rules of the High Court before filing.",
                         "Delay and laches: explain any delay in approaching the Court."],
                  "hi": ["प्रत्येक उच्च न्यायालय के सारांश, तिथि सूची, अनुक्रमणिका व शपथ पत्र संबंधी नियम भिन्न - दाखिल करने से पूर्व नियम देखें।",
                         "विलंब: न्यायालय आने में हुए विलंब का स्पष्टीकरण दें।"]},
    },
}

_P = lambda en, hi: {"en": en, "hi": hi}
_ANY_COURT = {"en": "IN THE COURT OF [TO BE FILLED: name of the court], [TO BE FILLED: place]",
              "hi": "न्यायालय [भरें: न्यायालय का नाम], [भरें: स्थान]"}
_HC = {"en": "IN THE HIGH COURT OF [TO BE FILLED] AT [TO BE FILLED]", "hi": "माननीय उच्च न्यायालय [भरें], [भरें: पीठ]"}
_FIR_EN = "FIR No. [TO BE FILLED] dated [TO BE FILLED], Police Station [TO BE FILLED], u/s [TO BE FILLED: BNS / other sections]"
_FIR_HI = "प्रथम सूचना रिपोर्ट संख्या [भरें] दिनांक [भरें], थाना [भरें], धारा [भरें: बी.एन.एस. / अन्य धाराएँ]"

# Formats added in December 2026: the High Court documents beyond the writ petition, and the district-court documents
# advocates draft most often that were missing. Same shape as FORMATS.
MORE_FORMATS: dict[str, dict] = {
    # ---------------- High Court: criminal ----------------
    "hc_bail_483": {
        "court": "HC", "group": "Criminal (High Court)", "party": _P("Applicant", "प्रार्थी"), "affidavit": True,
        "label": _P("Bail application in the High Court (BNSS s. 483)", "उच्च न्यायालय में जमानत प्रार्थना पत्र (धारा 483 बी.एन.एस.एस.)"),
        "court_line": _HC,
        "title": _P(["Criminal Miscellaneous Bail Application No. ____ of ______",
                     "[TO BE FILLED: name, parentage, age, address of accused] ... Applicant",
                     "Versus", "State of [TO BE FILLED] [and the informant, where the rules require] ... Respondent(s)", _FIR_EN,
                     "APPLICATION UNDER SECTION 483 OF THE BHARATIYA NAGARIK SURAKSHA SANHITA, 2023 FOR GRANT OF BAIL"],
                    ["आपराधिक प्रकीर्ण जमानत प्रार्थना पत्र संख्या ____ वर्ष ______",
                     "[भरें: अभियुक्त का नाम, पिता का नाम, आयु, पता] ... प्रार्थी", "बनाम",
                     "राज्य [भरें] [तथा सूचनाकर्ता, जहाँ नियम अपेक्षित करें] ... प्रत्यर्थी", _FIR_HI,
                     "भारतीय नागरिक सुरक्षा संहिता, 2023 की धारा 483 के अंतर्गत जमानत हेतु प्रार्थना पत्र"]),
        "sections": [
            ("1. Order of the court below", "Sessions Court's order rejecting bail: court, date, number",
             "1. अधीनस्थ न्यायालय का आदेश", "सत्र न्यायालय द्वारा जमानत अस्वीकार करने का आदेश: न्यायालय, तिथि, संख्या"),
            ("2. Brief facts of the prosecution case", "FIR allegations in short, as alleged",
             "2. अभियोजन कथानक के संक्षिप्त तथ्य", "प्राथमिकी के आरोप संक्षेप में"),
            ("3. Custody and stage of the case", "date of arrest, period in custody, charge-sheet / trial stage",
             "3. अभिरक्षा एवं प्रकरण की स्थिति", "गिरफ्तारी की तिथि, अभिरक्षा अवधि, आरोप पत्र / विचारण की स्थिति"),
            ("4. Previous bail applications", "every earlier application in any court and its result",
             "4. पूर्व जमानत प्रार्थना पत्र", "किसी भी न्यायालय में प्रत्येक पूर्व प्रार्थना पत्र व उसका परिणाम"),
            ("5. Criminal antecedents", "other cases against the applicant, or a statement that there are none",
             "5. आपराधिक इतिहास", "प्रार्थी के विरुद्ध अन्य मामले, अथवा कोई नहीं होने का कथन"),
            ("6. Grounds", "lettered grounds: role, evidence, period in custody, parity, delay in trial, health",
             "6. आधार", "अक्षरांकित आधार: भूमिका, साक्ष्य, अभिरक्षा अवधि, समानता, विचारण में विलंब, स्वास्थ्य"),
            ("PRAYER", "release on bail during the trial on terms the Court thinks fit",
             "प्रार्थना", "विचारण के दौरान न्यायालय द्वारा उचित शर्तों पर जमानत पर रिहा किया जाए"),
        ],
        "notes": _P(["File after the Sessions Court has rejected bail, unless the High Court's practice allows direct approach; annex that order.",
                     "Disclose every earlier bail application; suppression is a ground to refuse or cancel bail.",
                     "Check s. 479 BNSS (undertrial who has served one-half of the maximum term) and the bar under special Acts (NDPS s. 37, UAPA s. 43D(5)).",
                     "Annex: FIR, orders of the courts below, custody certificate, charge-sheet if filed; affidavit as the High Court's rules require."],
                    ["सत्र न्यायालय द्वारा जमानत अस्वीकार होने के बाद दाखिल करें (जब तक उच्च न्यायालय की प्रथा सीधे आने की अनुमति न दे); वह आदेश संलग्न करें।",
                     "प्रत्येक पूर्व जमानत प्रार्थना पत्र का उल्लेख करें; छिपाना जमानत अस्वीकार / निरस्त होने का आधार है।",
                     "धारा 479 बी.एन.एस.एस. तथा विशेष अधिनियमों की रोक (एन.डी.पी.एस. धारा 37, यू.ए.पी.ए. धारा 43घ(5)) देखें।",
                     "संलग्न करें: प्राथमिकी, अधीनस्थ न्यायालयों के आदेश, अभिरक्षा प्रमाण पत्र, आरोप पत्र (यदि दाखिल); नियमानुसार शपथ पत्र।"]),
    },
    "hc_anticipatory_482": {
        "court": "HC", "group": "Criminal (High Court)", "party": _P("Applicant", "प्रार्थी"), "affidavit": True,
        "label": _P("Anticipatory bail in the High Court (BNSS s. 482)", "उच्च न्यायालय में अग्रिम जमानत (धारा 482 बी.एन.एस.एस.)"),
        "court_line": _HC,
        "title": _P(["Criminal Miscellaneous Anticipatory Bail Application No. ____ of ______",
                     "[TO BE FILLED: name, parentage, age, address] ... Applicant", "Versus",
                     "State of [TO BE FILLED] ... Respondent", _FIR_EN + " [or: apprehended accusation, give details]",
                     "APPLICATION UNDER SECTION 482 OF THE BHARATIYA NAGARIK SURAKSHA SANHITA, 2023 FOR GRANT OF ANTICIPATORY BAIL"],
                    ["आपराधिक प्रकीर्ण अग्रिम जमानत प्रार्थना पत्र संख्या ____ वर्ष ______",
                     "[भरें: नाम, पिता का नाम, आयु, पता] ... प्रार्थी", "बनाम", "राज्य [भरें] ... प्रत्यर्थी",
                     _FIR_HI + " [अथवा: आशंकित आरोप का विवरण]",
                     "भारतीय नागरिक सुरक्षा संहिता, 2023 की धारा 482 के अंतर्गत अग्रिम जमानत हेतु प्रार्थना पत्र"]),
        "sections": [
            ("1. The accusation", "FIR / complaint and the offences alleged, or why arrest is apprehended",
             "1. आरोप", "प्राथमिकी / परिवाद व आरोपित अपराध, अथवा गिरफ्तारी की आशंका का कारण"),
            ("2. Facts", "numbered, in date order",
             "2. तथ्य", "क्रमांकित, तिथि क्रम में"),
            ("3. Proceedings in the court below", "anticipatory bail sought in the Sessions Court and its result, or why the High Court is approached directly",
             "3. अधीनस्थ न्यायालय में कार्यवाही", "सत्र न्यायालय में अग्रिम जमानत का प्रार्थना पत्र व परिणाम, अथवा सीधे उच्च न्यायालय आने का कारण"),
            ("4. Criminal antecedents", "other cases, or none",
             "4. आपराधिक इतिहास", "अन्य मामले, अथवा कोई नहीं"),
            ("5. Grounds", "lettered grounds: nature of the accusation, role, cooperation with investigation, no flight risk",
             "5. आधार", "अक्षरांकित आधार: आरोप की प्रकृति, भूमिका, विवेचना में सहयोग, फरार होने की संभावना नहीं"),
            ("6. Undertaking", "will join investigation, not influence witnesses, abide by conditions under s. 482(2)",
             "6. वचनबद्धता", "विवेचना में सम्मिलित होगा, साक्षियों को प्रभावित नहीं करेगा, धारा 482(2) की शर्तों का पालन करेगा"),
            ("PRAYER", "direction that in the event of arrest the applicant be released on bail; interim protection",
             "प्रार्थना", "गिरफ्तारी की स्थिति में प्रार्थी को जमानत पर रिहा करने का निर्देश; अंतरिम संरक्षण"),
        ],
        "notes": _P(["Concurrent jurisdiction with the Sessions Court; many High Courts expect the Sessions Court to be approached first.",
                     "Protection need not be limited in time: Sushila Aggarwal v. State (NCT of Delhi), (2020) 5 SCC 1.",
                     "Check State amendments and special-Act bars (for example SC/ST (Prevention of Atrocities) Act s. 18)."],
                    ["सत्र न्यायालय के साथ समवर्ती अधिकारिता; अनेक उच्च न्यायालय पहले सत्र न्यायालय जाने की अपेक्षा करते हैं।",
                     "संरक्षण समय-सीमित होना आवश्यक नहीं: Sushila Aggarwal v. State (NCT of Delhi), (2020) 5 SCC 1।",
                     "राज्य संशोधन व विशेष अधिनियमों की रोक देखें (जैसे अनुसूचित जाति / जनजाति (अत्याचार निवारण) अधिनियम धारा 18)।"]),
    },
    "quashing_528": {
        "court": "HC", "group": "Criminal (High Court)", "party": _P("Petitioner", "याची"), "affidavit": True,
        "label": _P("Quashing petition (BNSS s. 528)", "निरस्तीकरण याचिका (धारा 528 बी.एन.एस.एस.)"),
        "court_line": _HC,
        "title": _P(["Criminal Miscellaneous Petition No. ____ of ______",
                     "[TO BE FILLED] ... Petitioner(s)", "Versus",
                     "State of [TO BE FILLED] and [TO BE FILLED: complainant / informant] ... Respondents", _FIR_EN,
                     "PETITION UNDER SECTION 528 OF THE BHARATIYA NAGARIK SURAKSHA SANHITA, 2023 FOR QUASHING OF [TO BE FILLED: FIR / charge-sheet / complaint / summoning order] AND ALL CONSEQUENTIAL PROCEEDINGS"],
                    ["आपराधिक प्रकीर्ण याचिका संख्या ____ वर्ष ______", "[भरें] ... याचीगण", "बनाम",
                     "राज्य [भरें] एवं [भरें: परिवादी / सूचनाकर्ता] ... प्रत्यर्थीगण", _FIR_HI,
                     "भारतीय नागरिक सुरक्षा संहिता, 2023 की धारा 528 के अंतर्गत [भरें: प्राथमिकी / आरोप पत्र / परिवाद / सम्मन आदेश] एवं समस्त परिणामी कार्यवाही निरस्त करने हेतु याचिका"]),
        "sections": [
            ("1. Proceedings sought to be quashed", "FIR / complaint / charge-sheet / summoning order, dates, court",
             "1. निरस्त की जाने वाली कार्यवाही", "प्राथमिकी / परिवाद / आरोप पत्र / सम्मन आदेश, तिथियाँ, न्यायालय"),
            ("2. Facts", "numbered, in date order",
             "2. तथ्य", "क्रमांकित, तिथि क्रम में"),
            ("3. Grounds", "lettered grounds: no offence made out on the allegations taken as true, civil dispute given criminal colour, mala fides, legal bar, settlement",
             "3. आधार", "अक्षरांकित आधार: आरोपों को सत्य मानने पर भी अपराध नहीं बनता, दीवानी विवाद को आपराधिक रंग, दुर्भावना, विधिक रोक, समझौता"),
            ("4. No other proceeding", "no petition on the same cause pending or decided in any court",
             "4. अन्य कार्यवाही नहीं", "समान वाद कारण पर किसी न्यायालय में अन्य याचिका लंबित / निर्णीत नहीं"),
            ("PRAYER", "quash the proceedings; stay further proceedings / no coercive steps meanwhile",
             "प्रार्थना", "कार्यवाही निरस्त की जाए; इस बीच आगे की कार्यवाही पर रोक / कोई दंडात्मक कार्यवाही नहीं"),
        ],
        "notes": _P(["s. 528 BNSS replaces s. 482 CrPC (inherent powers of the High Court).",
                     "Categories where quashing may be justified: State of Haryana v. Bhajan Lal, 1992 Supp (1) SCC 335.",
                     "Quashing on settlement in non-compoundable offences: check the nature of the offence and the parties' affidavits of settlement.",
                     "Annex: FIR / complaint, charge-sheet, impugned order, settlement deed if any."],
                    ["धारा 528 बी.एन.एस.एस. ने दं.प्र.सं. की धारा 482 (उच्च न्यायालय की अंतर्निहित शक्ति) का स्थान लिया है।",
                     "निरस्तीकरण की श्रेणियाँ: State of Haryana v. Bhajan Lal, 1992 Supp (1) SCC 335।",
                     "अशमनीय अपराधों में समझौते के आधार पर निरस्तीकरण: अपराध की प्रकृति व पक्षकारों के समझौता शपथ पत्र देखें।",
                     "संलग्न करें: प्राथमिकी / परिवाद, आरोप पत्र, आक्षेपित आदेश, समझौता पत्र (यदि कोई)।"]),
    },
    "crl_revision": {
        "court": "HC", "group": "Criminal (High Court)", "party": _P("Revisionist", "निगरानीकर्ता"),
        "courts": ["HC", "DISTRICT"], "group_by_court": {"DISTRICT": "Criminal"},
        "label": _P("Criminal revision (BNSS ss. 438-442)", "आपराधिक निगरानी (धारा 438-442 बी.एन.एस.एस.)"),
        "court_line": {"en": "IN THE [TO BE FILLED: HIGH COURT OF ... / COURT OF THE SESSIONS JUDGE, ...]",
                       "hi": "[भरें: माननीय उच्च न्यायालय ... / न्यायालय सत्र न्यायाधीश, ...]"},
        "title": _P(["Criminal Revision No. ____ of ______", "[TO BE FILLED] ... Revisionist", "Versus",
                     "[TO BE FILLED: State and other parties] ... Respondent(s)",
                     "REVISION UNDER SECTIONS 438 AND [440 / 442] OF THE BHARATIYA NAGARIK SURAKSHA SANHITA, 2023 AGAINST THE ORDER DATED [TO BE FILLED] PASSED BY [TO BE FILLED]"],
                    ["आपराधिक निगरानी संख्या ____ वर्ष ______", "[भरें] ... निगरानीकर्ता", "बनाम",
                     "[भरें: राज्य व अन्य पक्षकार] ... प्रत्यर्थी",
                     "भारतीय नागरिक सुरक्षा संहिता, 2023 की धारा 438 एवं [440 / 442] के अंतर्गत [भरें] द्वारा पारित आदेश दिनांक [भरें] के विरुद्ध निगरानी"]),
        "sections": [
            ("1. Order under revision", "court, case number, date, what it decided",
             "1. निगरानी अधीन आदेश", "न्यायालय, वाद संख्या, तिथि, क्या निर्णीत हुआ"),
            ("2. Facts", "numbered, in date order",
             "2. तथ्य", "क्रमांकित, तिथि क्रम में"),
            ("3. Grounds", "lettered grounds: illegality, impropriety or incorrectness of the finding or order",
             "3. आधार", "अक्षरांकित आधार: निष्कर्ष / आदेश की अवैधता, अनौचित्य अथवा त्रुटि"),
            ("4. Limitation", "filed within ninety days (Limitation Act, Article 131), or delay explained in a separate application",
             "4. परिसीमा", "नब्बे दिन में (परिसीमा अधिनियम, अनुच्छेद 131), अथवा विलंब का पृथक प्रार्थना पत्र"),
            ("PRAYER", "set aside / modify the order; stay of its operation meanwhile",
             "प्रार्थना", "आदेश अपास्त / संशोधित किया जाए; इस बीच उसके प्रभाव पर रोक"),
        ],
        "notes": _P(["No revision against an interlocutory order (s. 438(2) BNSS).",
                     "A revision by one party to the Sessions Court bars a further revision by the same person to the High Court (s. 440(3) BNSS) - check the bar.",
                     "Annex the certified copy of the impugned order and the relevant record."],
                    ["अंतरिम आदेश के विरुद्ध निगरानी नहीं (धारा 438(2) बी.एन.एस.एस.)।",
                     "सत्र न्यायालय में निगरानी के बाद उसी व्यक्ति की उच्च न्यायालय में दूसरी निगरानी वर्जित (धारा 440(3)) - रोक जाँचें।",
                     "आक्षेपित आदेश की प्रमाणित प्रति व संबंधित अभिलेख संलग्न करें।"]),
    },
    "crl_appeal_415": {
        "court": "HC", "group": "Criminal (High Court)", "party": _P("Appellant", "अपीलार्थी"),
        "courts": ["HC", "DISTRICT"], "group_by_court": {"DISTRICT": "Criminal"},
        "label": _P("Criminal appeal against conviction (BNSS s. 415)", "दोषसिद्धि के विरुद्ध आपराधिक अपील (धारा 415 बी.एन.एस.एस.)"),
        "court_line": {"en": "IN THE [TO BE FILLED: HIGH COURT OF ... / COURT OF THE SESSIONS JUDGE, ...]",
                       "hi": "[भरें: माननीय उच्च न्यायालय ... / न्यायालय सत्र न्यायाधीश, ...]"},
        "title": _P(["Criminal Appeal No. ____ of ______", "[TO BE FILLED] ... Appellant", "Versus", "State of [TO BE FILLED] ... Respondent",
                     "Arising out of the judgment and order dated [TO BE FILLED] in [TO BE FILLED: case no.] passed by [TO BE FILLED: court]",
                     "APPEAL UNDER SECTION 415 OF THE BHARATIYA NAGARIK SURAKSHA SANHITA, 2023"],
                    ["आपराधिक अपील संख्या ____ वर्ष ______", "[भरें] ... अपीलार्थी", "बनाम", "राज्य [भरें] ... प्रत्यर्थी",
                     "[भरें: न्यायालय] द्वारा [भरें: वाद संख्या] में पारित निर्णय एवं आदेश दिनांक [भरें] से उत्पन्न",
                     "भारतीय नागरिक सुरक्षा संहिता, 2023 की धारा 415 के अंतर्गत अपील"]),
        "sections": [
            ("1. Judgment appealed against", "court, case, date, offences convicted for and sentence",
             "1. अपीलित निर्णय", "न्यायालय, वाद, तिथि, जिन अपराधों में दोषसिद्धि व दंड"),
            ("2. Prosecution case and evidence", "the case in short, witnesses and documents relied on",
             "2. अभियोजन कथानक एवं साक्ष्य", "संक्षेप में कथानक, साक्षी व दस्तावेज"),
            ("3. Grounds of appeal", "lettered grounds: appreciation of evidence, contradictions, procedural defects, sentence",
             "3. अपील के आधार", "अक्षरांकित आधार: साक्ष्य का मूल्यांकन, विरोधाभास, प्रक्रियात्मक त्रुटियाँ, दंड"),
            ("4. Custody and limitation", "period in custody; filed within limitation (Limitation Act, Articles 114-115) or delay explained",
             "4. अभिरक्षा एवं परिसीमा", "अभिरक्षा अवधि; परिसीमा में (परिसीमा अधिनियम, अनुच्छेद 114-115) अथवा विलंब का स्पष्टीकरण"),
            ("PRAYER", "set aside conviction and sentence and acquit; meanwhile suspend sentence and grant bail (s. 430 BNSS)",
             "प्रार्थना", "दोषसिद्धि व दंड अपास्त कर दोषमुक्त किया जाए; इस बीच दंड निलंबित कर जमानत (धारा 430 बी.एन.एस.एस.)"),
        ],
        "notes": _P(["Forum: Sessions Court for Magistrate convictions; High Court for Sessions Court convictions (s. 415 BNSS).",
                     "Move a separate application for suspension of sentence and bail (s. 430 BNSS).",
                     "Annex the certified copy of the judgment; the trial court record is called for."],
                    ["मंच: मजिस्ट्रेट की दोषसिद्धि पर सत्र न्यायालय; सत्र न्यायालय की दोषसिद्धि पर उच्च न्यायालय (धारा 415)।",
                     "दंड निलंबन व जमानत हेतु पृथक प्रार्थना पत्र दें (धारा 430 बी.एन.एस.एस.)।",
                     "निर्णय की प्रमाणित प्रति संलग्न करें; विचारण न्यायालय का अभिलेख तलब होता है।"]),
    },
    # ---------------- High Court / appellate: civil ----------------
    "first_appeal_96": {
        "court": "HC", "group": "Civil (High Court)", "party": _P("Appellant", "अपीलार्थी"),
        "courts": ["HC", "DISTRICT"], "group_by_court": {"DISTRICT": "Civil"},
        "label": _P("First appeal from a decree (CPC s. 96, Order XLI)", "मूल डिक्री से प्रथम अपील (धारा 96, आदेश 41 सी.पी.सी.)"),
        "court_line": {"en": "IN THE [TO BE FILLED: HIGH COURT OF ... / COURT OF THE DISTRICT JUDGE, ...]",
                       "hi": "[भरें: माननीय उच्च न्यायालय ... / न्यायालय जिला न्यायाधीश, ...]"},
        "title": _P(["First Appeal No. ____ of ______", "[TO BE FILLED] ... Appellant", "Versus", "[TO BE FILLED] ... Respondent(s)",
                     "Against the judgment and decree dated [TO BE FILLED] in Suit No. [TO BE FILLED] passed by [TO BE FILLED]",
                     "MEMORANDUM OF APPEAL UNDER SECTION 96 READ WITH ORDER XLI OF THE CODE OF CIVIL PROCEDURE, 1908"],
                    ["प्रथम अपील संख्या ____ वर्ष ______", "[भरें] ... अपीलार्थी", "बनाम", "[भरें] ... प्रत्यर्थी",
                     "[भरें] द्वारा वाद संख्या [भरें] में पारित निर्णय एवं डिक्री दिनांक [भरें] के विरुद्ध",
                     "सिविल प्रक्रिया संहिता, 1908 की धारा 96 सपठित आदेश 41 के अंतर्गत अपील का ज्ञापन"]),
        "sections": [
            ("1. Decree appealed against", "court, suit number, date, what was decreed; valuation of the appeal",
             "1. अपीलित डिक्री", "न्यायालय, वाद संख्या, तिथि, क्या डिक्री हुई; अपील का मूल्यांकन"),
            ("2. Facts", "pleadings and issues in the suit, in short",
             "2. तथ्य", "वाद के अभिवचन व विवाद्यक, संक्षेप में"),
            ("3. Grounds of appeal", "lettered grounds, without argument or narrative (Order XLI Rule 1)",
             "3. अपील के आधार", "अक्षरांकित आधार, बिना तर्क या कथानक के (आदेश 41 नियम 1)"),
            ("4. Limitation and court fee", "filed within limitation (Article 116), court fee paid on the valuation",
             "4. परिसीमा एवं न्याय शुल्क", "परिसीमा में दाखिल (अनुच्छेद 116), मूल्यांकन पर न्याय शुल्क अदा"),
            ("PRAYER", "set aside / modify the decree; stay of execution (Order XLI Rule 5)",
             "प्रार्थना", "डिक्री अपास्त / संशोधित की जाए; निष्पादन पर रोक (आदेश 41 नियम 5)"),
        ],
        "notes": _P(["Forum depends on the pecuniary value: District Judge or High Court - check the State's civil courts law.",
                     "Limitation: 90 days to the High Court, 30 days to any other court (Limitation Act, Article 116), from the decree; time to obtain the certified copy is excluded (s. 12).",
                     "Annex the certified copy of the judgment and decree (Order XLI Rule 1)."],
                    ["मंच मूल्य पर निर्भर: जिला न्यायाधीश या उच्च न्यायालय - राज्य का सिविल न्यायालय कानून देखें।",
                     "परिसीमा: उच्च न्यायालय में 90 दिन, अन्य न्यायालय में 30 दिन (अनुच्छेद 116); प्रमाणित प्रति प्राप्त करने का समय घटेगा (धारा 12)।",
                     "निर्णय व डिक्री की प्रमाणित प्रति संलग्न करें (आदेश 41 नियम 1)।"]),
    },
    "second_appeal_100": {
        "court": "HC", "group": "Civil (High Court)", "party": _P("Appellant", "अपीलार्थी"),
        "label": _P("Second appeal (CPC s. 100)", "द्वितीय अपील (धारा 100 सी.पी.सी.)"),
        "court_line": _HC,
        "title": _P(["Second Appeal No. ____ of ______", "[TO BE FILLED] ... Appellant", "Versus", "[TO BE FILLED] ... Respondent(s)",
                     "Against the judgment and decree dated [TO BE FILLED] in First Appeal No. [TO BE FILLED] passed by [TO BE FILLED], affirming / reversing the decree dated [TO BE FILLED] in Suit No. [TO BE FILLED]",
                     "SECOND APPEAL UNDER SECTION 100 OF THE CODE OF CIVIL PROCEDURE, 1908"],
                    ["द्वितीय अपील संख्या ____ वर्ष ______", "[भरें] ... अपीलार्थी", "बनाम", "[भरें] ... प्रत्यर्थी",
                     "[भरें] द्वारा प्रथम अपील संख्या [भरें] में पारित निर्णय एवं डिक्री दिनांक [भरें] के विरुद्ध, जिसने वाद संख्या [भरें] की डिक्री दिनांक [भरें] की पुष्टि / उलट दिया",
                     "सिविल प्रक्रिया संहिता, 1908 की धारा 100 के अंतर्गत द्वितीय अपील"]),
        "sections": [
            ("1. Decrees of the courts below", "trial court and first appellate court: dates and results",
             "1. अधीनस्थ न्यायालयों की डिक्री", "विचारण न्यायालय व प्रथम अपीलीय न्यायालय: तिथियाँ व परिणाम"),
            ("2. Facts", "in short",
             "2. तथ्य", "संक्षेप में"),
            ("3. Substantial questions of law", "precisely formulated, numbered (s. 100(3))",
             "3. विधि के सारवान प्रश्न", "सटीक रूप से तैयार, क्रमांकित (धारा 100(3))"),
            ("4. Grounds", "lettered grounds bearing on those questions",
             "4. आधार", "उन प्रश्नों से संबंधित अक्षरांकित आधार"),
            ("PRAYER", "set aside the decrees; stay of execution meanwhile",
             "प्रार्थना", "डिक्रियाँ अपास्त की जाएँ; इस बीच निष्पादन पर रोक"),
        ],
        "notes": _P(["A second appeal lies only on a substantial question of law, which the memorandum must state precisely: Hero Vinoth v. Seshammal, (2006) 5 SCC 545.",
                     "Limitation: 90 days (Limitation Act, Article 116(a)); no second appeal in money suits up to the value in s. 102 CPC.",
                     "Annex certified copies of both judgments and decrees."],
                    ["द्वितीय अपील केवल विधि के सारवान प्रश्न पर, जो ज्ञापन में स्पष्ट लिखा हो: Hero Vinoth v. Seshammal, (2006) 5 SCC 545।",
                     "परिसीमा: 90 दिन (अनुच्छेद 116(क)); धारा 102 सी.पी.सी. की सीमा तक के धन वादों में द्वितीय अपील नहीं।",
                     "दोनों निर्णयों व डिक्रियों की प्रमाणित प्रतियाँ संलग्न करें।"]),
    },
    "civil_revision_115": {
        "court": "HC", "group": "Civil (High Court)", "party": _P("Revisionist", "निगरानीकर्ता"),
        "label": _P("Civil revision (CPC s. 115)", "सिविल निगरानी (धारा 115 सी.पी.सी.)"),
        "court_line": _HC,
        "title": _P(["Civil Revision No. ____ of ______", "[TO BE FILLED] ... Revisionist", "Versus", "[TO BE FILLED] ... Respondent(s)",
                     "REVISION UNDER SECTION 115 OF THE CODE OF CIVIL PROCEDURE, 1908 AGAINST THE ORDER DATED [TO BE FILLED] PASSED BY [TO BE FILLED] IN [TO BE FILLED: case no.]"],
                    ["सिविल निगरानी संख्या ____ वर्ष ______", "[भरें] ... निगरानीकर्ता", "बनाम", "[भरें] ... प्रत्यर्थी",
                     "[भरें] द्वारा [भरें: वाद संख्या] में पारित आदेश दिनांक [भरें] के विरुद्ध सिविल प्रक्रिया संहिता, 1908 की धारा 115 के अंतर्गत निगरानी"]),
        "sections": [
            ("1. Order under revision", "court, case, date, what it decided",
             "1. निगरानी अधीन आदेश", "न्यायालय, वाद, तिथि, क्या निर्णीत हुआ"),
            ("2. Facts", "in short",
             "2. तथ्य", "संक्षेप में"),
            ("3. Jurisdictional error", "the subordinate court exercised a jurisdiction not vested, failed to exercise one, or acted illegally / with material irregularity",
             "3. क्षेत्राधिकार संबंधी त्रुटि", "अधीनस्थ न्यायालय ने अप्रदत्त क्षेत्राधिकार प्रयोग किया, प्रदत्त का प्रयोग नहीं किया, अथवा अवैध / तात्विक अनियमितता से कार्य किया"),
            ("4. No appeal lies", "why the order is not appealable and how it would finally dispose of the case if decided for the revisionist (proviso to s. 115(1))",
             "4. अपील नहीं", "आदेश अपीलीय क्यों नहीं तथा निगरानीकर्ता के पक्ष में होने पर वाद अंतिम रूप से कैसे निस्तारित होता (धारा 115(1) का परंतुक)"),
            ("PRAYER", "set aside the order; stay meanwhile",
             "प्रार्थना", "आदेश अपास्त किया जाए; इस बीच रोक"),
        ],
        "notes": _P(["Revision lies only where no appeal lies and the order, if made for the revisionist, would have finally disposed of the suit (proviso to s. 115(1)); State amendments vary - check them.",
                     "Limitation: 90 days (Limitation Act, Article 131).",
                     "Where s. 115 does not lie, consider a petition under Article 227."],
                    ["निगरानी केवल तब जब अपील न हो तथा आदेश निगरानीकर्ता के पक्ष में होने पर वाद अंतिम रूप से निस्तारित होता (धारा 115(1) परंतुक); राज्य संशोधन देखें।",
                     "परिसीमा: 90 दिन (परिसीमा अधिनियम, अनुच्छेद 131)।",
                     "जहाँ धारा 115 उपलब्ध न हो, अनुच्छेद 227 के अंतर्गत याचिका पर विचार करें।"]),
    },
    "appeal_order_o43": {
        "court": "HC", "group": "Civil (High Court)", "party": _P("Appellant", "अपीलार्थी"),
        "courts": ["HC", "DISTRICT"], "group_by_court": {"DISTRICT": "Civil"},
        "label": _P("Appeal against an order (CPC s. 104, Order XLIII)", "आदेश के विरुद्ध अपील (धारा 104, आदेश 43 सी.पी.सी.)"),
        "court_line": {"en": "IN THE [TO BE FILLED: HIGH COURT OF ... / COURT OF THE DISTRICT JUDGE, ...]",
                       "hi": "[भरें: माननीय उच्च न्यायालय ... / न्यायालय जिला न्यायाधीश, ...]"},
        "title": _P(["Miscellaneous Appeal (First Appeal from Order) No. ____ of ______", "[TO BE FILLED] ... Appellant", "Versus",
                     "[TO BE FILLED] ... Respondent(s)",
                     "APPEAL UNDER ORDER XLIII RULE 1([TO BE FILLED: clause]) READ WITH SECTION 104 OF THE CODE OF CIVIL PROCEDURE, 1908 AGAINST THE ORDER DATED [TO BE FILLED] PASSED BY [TO BE FILLED]"],
                    ["विविध अपील (आदेश से प्रथम अपील) संख्या ____ वर्ष ______", "[भरें] ... अपीलार्थी", "बनाम", "[भरें] ... प्रत्यर्थी",
                     "[भरें] द्वारा पारित आदेश दिनांक [भरें] के विरुद्ध सिविल प्रक्रिया संहिता, 1908 की धारा 104 सपठित आदेश 43 नियम 1([भरें: खंड]) के अंतर्गत अपील"]),
        "sections": [
            ("1. Order appealed against", "court, case, date, and the clause of Order XLIII Rule 1 under which it is appealable",
             "1. अपीलित आदेश", "न्यायालय, वाद, तिथि, तथा आदेश 43 नियम 1 का खंड जिसके अंतर्गत अपील योग्य"),
            ("2. Facts", "in short",
             "2. तथ्य", "संक्षेप में"),
            ("3. Grounds", "lettered grounds",
             "3. आधार", "अक्षरांकित आधार"),
            ("4. Limitation", "filed within limitation (Article 116) or delay explained",
             "4. परिसीमा", "परिसीमा में (अनुच्छेद 116) अथवा विलंब का स्पष्टीकरण"),
            ("PRAYER", "set aside / modify the order; interim relief",
             "प्रार्थना", "आदेश अपास्त / संशोधित किया जाए; अंतरिम अनुतोष"),
        ],
        "notes": _P(["Only orders listed in Order XLIII Rule 1 (for example orders on temporary injunctions, rejection of plaint return, appointment of receiver) are appealable.",
                     "Annex the certified copy of the order."],
                    ["केवल आदेश 43 नियम 1 में सूचीबद्ध आदेश (जैसे अस्थायी निषेधाज्ञा, रिसीवर नियुक्ति आदि) अपील योग्य हैं।",
                     "आदेश की प्रमाणित प्रति संलग्न करें।"]),
    },
    "contempt_civil": {
        "court": "HC", "group": "Writs & Contempt", "party": _P("Petitioner", "याची"), "affidavit": True,
        "label": _P("Civil contempt petition (Contempt of Courts Act, 1971)", "सिविल अवमानना याचिका (न्यायालय अवमान अधिनियम, 1971)"),
        "court_line": _HC,
        "title": _P(["Contempt Petition (Civil) No. ____ of ______",
                     "In [TO BE FILLED: writ petition / case no.] decided on [TO BE FILLED]",
                     "[TO BE FILLED] ... Petitioner", "Versus", "[TO BE FILLED: name and designation of the officer] ... Respondent / Contemnor",
                     "PETITION UNDER SECTIONS 11 AND 12 OF THE CONTEMPT OF COURTS ACT, 1971 FOR WILFUL DISOBEDIENCE OF THE ORDER DATED [TO BE FILLED]"],
                    ["अवमानना याचिका (सिविल) संख्या ____ वर्ष ______",
                     "[भरें: रिट याचिका / वाद संख्या] में दिनांक [भरें] को निर्णीत",
                     "[भरें] ... याची", "बनाम", "[भरें: अधिकारी का नाम व पदनाम] ... प्रत्यर्थी / अवमाननाकर्ता",
                     "आदेश दिनांक [भरें] की जानबूझकर अवज्ञा हेतु न्यायालय अवमान अधिनियम, 1971 की धारा 11 एवं 12 के अंतर्गत याचिका"]),
        "sections": [
            ("1. The order", "the order, its date, and the exact direction given",
             "1. आदेश", "आदेश, उसकी तिथि, तथा दिया गया सटीक निर्देश"),
            ("2. Service and knowledge", "when and how the order was communicated to the respondent",
             "2. तामील एवं जानकारी", "आदेश प्रत्यर्थी को कब व कैसे संसूचित हुआ"),
            ("3. Disobedience", "what has not been done, and representations / reminders sent",
             "3. अवज्ञा", "क्या नहीं किया गया, तथा भेजे गए प्रत्यावेदन / स्मरण पत्र"),
            ("4. Wilfulness", "why the non-compliance is wilful; no appeal or stay against the order",
             "4. जानबूझकर अवज्ञा", "अनुपालन न करना जानबूझकर क्यों; आदेश के विरुद्ध कोई अपील या रोक नहीं"),
            ("5. Limitation", "filed within one year of the contempt (s. 20)",
             "5. परिसीमा", "अवमानना से एक वर्ष के भीतर (धारा 20)"),
            ("PRAYER", "initiate contempt proceedings, punish the contemnor, direct compliance",
             "प्रार्थना", "अवमानना कार्यवाही प्रारंभ हो, अवमाननाकर्ता दंडित हो, अनुपालन का निर्देश"),
        ],
        "notes": _P(["Civil contempt is wilful disobedience of a judgment, order or undertaking (s. 2(b)).",
                     "Limitation: one year from the date of the alleged contempt (s. 20).",
                     "Annex the order, proof of service / communication, and the representations made."],
                    ["सिविल अवमानना: निर्णय, आदेश या वचन की जानबूझकर अवज्ञा (धारा 2(ख))।",
                     "परिसीमा: कथित अवमानना से एक वर्ष (धारा 20)।",
                     "आदेश, तामील / संसूचना का प्रमाण व भेजे गए प्रत्यावेदन संलग्न करें।"]),
    },
    # ---------------- District courts: criminal ----------------
    "complaint_223": {
        "court": "DISTRICT", "group": "Criminal", "party": _P("Complainant", "परिवादी"),
        "label": _P("Private complaint (BNSS s. 223)", "परिवाद पत्र (धारा 223 बी.एन.एस.एस.)"),
        "court_line": {"en": "IN THE COURT OF THE [TO BE FILLED: Judicial Magistrate First Class / Chief Judicial Magistrate], [TO BE FILLED: district]",
                       "hi": "न्यायालय श्रीमान [भरें: न्यायिक मजिस्ट्रेट प्रथम श्रेणी / मुख्य न्यायिक मजिस्ट्रेट] महोदय, [भरें: जिला]"},
        "title": _P(["Complaint Case No. ____ of ______", "[TO BE FILLED: name, parentage, address] ... Complainant", "Versus",
                     "[TO BE FILLED: name, parentage, address of each accused] ... Accused",
                     "COMPLAINT UNDER SECTION 223 OF THE BHARATIYA NAGARIK SURAKSHA SANHITA, 2023 FOR OFFENCES UNDER SECTIONS [TO BE FILLED] OF THE BHARATIYA NYAYA SANHITA, 2023"],
                    ["परिवाद संख्या ____ वर्ष ______", "[भरें: नाम, पिता का नाम, पता] ... परिवादी", "बनाम",
                     "[भरें: प्रत्येक अभियुक्त का नाम, पिता का नाम, पता] ... अभियुक्तगण",
                     "भारतीय न्याय संहिता, 2023 की धारा [भरें] के अपराधों हेतु भारतीय नागरिक सुरक्षा संहिता, 2023 की धारा 223 के अंतर्गत परिवाद"]),
        "sections": [
            ("1. The parties", "who the complainant is and how the accused are connected",
             "1. पक्षकार", "परिवादी कौन है तथा अभियुक्तगण का संबंध"),
            ("2. Facts constituting the offence", "numbered, date, time and place of each act, and who did it",
             "2. अपराध गठित करने वाले तथ्य", "क्रमांकित, प्रत्येक कृत्य की तिथि, समय, स्थान व कर्ता"),
            ("3. Offences made out", "each section and the facts that satisfy it",
             "3. गठित अपराध", "प्रत्येक धारा व उसे संतुष्ट करने वाले तथ्य"),
            ("4. Witnesses and documents", "list of witnesses and documents relied on",
             "4. साक्षी एवं दस्तावेज", "साक्षियों व दस्तावेजों की सूची"),
            ("5. Jurisdiction and limitation", "place of offence within the court's jurisdiction; complaint within limitation (s. 514 BNSS)",
             "5. क्षेत्राधिकार एवं परिसीमा", "अपराध स्थल न्यायालय के क्षेत्राधिकार में; परिवाद परिसीमा में (धारा 514 बी.एन.एस.एस.)"),
            ("PRAYER", "take cognizance, summon the accused and try them according to law",
             "प्रार्थना", "संज्ञान लेकर अभियुक्तगण को तलब कर विधि अनुसार विचारण किया जाए"),
        ],
        "notes": _P(["The Magistrate examines the complainant and witnesses on oath (s. 223); under the proviso, the accused must be heard before cognizance is taken.",
                     "Where the accused resides outside the Magistrate's jurisdiction, an inquiry under s. 225 BNSS is mandatory before process issues.",
                     "Annex the documents relied on and the list of witnesses."],
                    ["मजिस्ट्रेट परिवादी व साक्षियों का शपथ पर परीक्षण करता है (धारा 223); परंतुक के अनुसार संज्ञान से पूर्व अभियुक्त को सुनवाई का अवसर।",
                     "अभियुक्त मजिस्ट्रेट के क्षेत्राधिकार से बाहर रहता हो तो प्रक्रिया जारी करने से पूर्व धारा 225 के अंतर्गत जाँच अनिवार्य।",
                     "आधारित दस्तावेज व साक्षी सूची संलग्न करें।"]),
    },
    "app_175_3": {
        "court": "DISTRICT", "group": "Criminal", "party": _P("Applicant", "प्रार्थी"), "affidavit": True,
        "label": _P("Application for direction to register FIR (BNSS s. 175(3))", "प्राथमिकी दर्ज कराने हेतु निर्देश का प्रार्थना पत्र (धारा 175(3) बी.एन.एस.एस.)"),
        "court_line": {"en": "IN THE COURT OF THE [TO BE FILLED: Judicial Magistrate First Class / Chief Judicial Magistrate], [TO BE FILLED: district]",
                       "hi": "न्यायालय श्रीमान [भरें: न्यायिक मजिस्ट्रेट प्रथम श्रेणी / मुख्य न्यायिक मजिस्ट्रेट] महोदय, [भरें: जिला]"},
        "title": _P(["Miscellaneous Application No. ____ of ______", "[TO BE FILLED: name, parentage, address] ... Applicant", "Versus",
                     "State of [TO BE FILLED] through Station House Officer, Police Station [TO BE FILLED] ... Respondent",
                     "APPLICATION UNDER SECTION 175(3) OF THE BHARATIYA NAGARIK SURAKSHA SANHITA, 2023 FOR A DIRECTION TO REGISTER AN FIR AND INVESTIGATE"],
                    ["प्रकीर्ण प्रार्थना पत्र संख्या ____ वर्ष ______", "[भरें: नाम, पिता का नाम, पता] ... प्रार्थी", "बनाम",
                     "राज्य [भरें] द्वारा थानाध्यक्ष, थाना [भरें] ... प्रत्यर्थी",
                     "प्राथमिकी दर्ज कर विवेचना के निर्देश हेतु भारतीय नागरिक सुरक्षा संहिता, 2023 की धारा 175(3) के अंतर्गत प्रार्थना पत्र"]),
        "sections": [
            ("1. The occurrence", "date, time, place and what was done, by whom",
             "1. घटना", "तिथि, समय, स्थान, क्या हुआ व किसने किया"),
            ("2. Cognizable offence", "sections of the BNS / other Act disclosed by the facts",
             "2. संज्ञेय अपराध", "तथ्यों से प्रकट बी.एन.एस. / अन्य अधिनियम की धाराएँ"),
            ("3. Approach to the police", "information given at the police station and to the Superintendent of Police under s. 173(4), with dates, and the result",
             "3. पुलिस से संपर्क", "थाने में तथा धारा 173(4) के अंतर्गत पुलिस अधीक्षक को दी गई सूचना, तिथियों सहित, व परिणाम"),
            ("4. Why investigation by police is needed", "evidence to be collected that the applicant cannot collect",
             "4. पुलिस विवेचना क्यों आवश्यक", "जो साक्ष्य प्रार्थी स्वयं एकत्र नहीं कर सकता"),
            ("PRAYER", "direct the SHO to register an FIR and investigate",
             "प्रार्थना", "थानाध्यक्ष को प्राथमिकी दर्ज कर विवेचना का निर्देश दिया जाए"),
        ],
        "notes": _P(["The application must be supported by an affidavit and show that the SHO and the SP were approached first (s. 173(4), s. 175(3) BNSS; Priyanka Srivastava v. State of U.P., (2015) 6 SCC 287).",
                     "The Magistrate may make an inquiry and consider the police officer's submissions before directing registration (s. 175(3)).",
                     "Annex: copy of the information to the police and to the SP, postal receipts / acknowledgements."],
                    ["प्रार्थना पत्र शपथ पत्र से समर्थित हो तथा थानाध्यक्ष व पुलिस अधीक्षक से पूर्व संपर्क दर्शाए (धारा 173(4), 175(3); Priyanka Srivastava v. State of U.P., (2015) 6 SCC 287)।",
                     "मजिस्ट्रेट निर्देश से पूर्व जाँच कर पुलिस अधिकारी का पक्ष सुन सकता है (धारा 175(3))।",
                     "संलग्न करें: पुलिस व पुलिस अधीक्षक को दी गई सूचना की प्रति, डाक रसीदें / पावती।"]),
    },
    "release_property_497": {
        "court": "DISTRICT", "group": "Criminal", "party": _P("Applicant", "प्रार्थी"), "affidavit": True,
        "label": _P("Release of seized property / vehicle (BNSS ss. 497, 503)", "जब्तशुदा संपत्ति / वाहन की सुपुर्दगी (धारा 497, 503 बी.एन.एस.एस.)"),
        "court_line": {"en": "IN THE COURT OF THE [TO BE FILLED: Judicial Magistrate First Class / Chief Judicial Magistrate], [TO BE FILLED: district]",
                       "hi": "न्यायालय श्रीमान [भरें: न्यायिक मजिस्ट्रेट प्रथम श्रेणी / मुख्य न्यायिक मजिस्ट्रेट] महोदय, [भरें: जिला]"},
        "title": _P(["Miscellaneous Application No. ____ of ______", "In " + _FIR_EN,
                     "[TO BE FILLED: name, parentage, address] ... Applicant", "Versus", "State of [TO BE FILLED] ... Respondent",
                     "APPLICATION UNDER SECTIONS 497 AND 503 OF THE BHARATIYA NAGARIK SURAKSHA SANHITA, 2023 FOR RELEASE OF [TO BE FILLED: property / vehicle] ON SUPERDARI"],
                    ["प्रकीर्ण प्रार्थना पत्र संख्या ____ वर्ष ______", _FIR_HI + " में",
                     "[भरें: नाम, पिता का नाम, पता] ... प्रार्थी", "बनाम", "राज्य [भरें] ... प्रत्यर्थी",
                     "भारतीय नागरिक सुरक्षा संहिता, 2023 की धारा 497 एवं 503 के अंतर्गत [भरें: संपत्ति / वाहन] सुपुर्दगी पर दिए जाने हेतु प्रार्थना पत्र"]),
        "sections": [
            ("1. The property", "description: vehicle registration, engine and chassis numbers, or other identification; when and by whom seized",
             "1. संपत्ति", "विवरण: वाहन पंजीकरण, इंजन व चेसिस संख्या, अथवा अन्य पहचान; कब व किसके द्वारा जब्त"),
            ("2. Ownership", "documents of title: registration certificate, invoice, insurance",
             "2. स्वामित्व", "स्वामित्व के दस्तावेज: पंजीकरण प्रमाण पत्र, बीजक, बीमा"),
            ("3. Grounds", "property not needed in custody, deteriorating, photographs and panchnama suffice",
             "3. आधार", "संपत्ति की अभिरक्षा में आवश्यकता नहीं, क्षय हो रहा है, फोटोग्राफ व पंचनामा पर्याप्त"),
            ("4. Undertaking", "will produce the property when required, not alienate or alter it, furnish bond / surety",
             "4. वचनबद्धता", "आवश्यकता पर संपत्ति प्रस्तुत करेगा, विक्रय / परिवर्तन नहीं करेगा, बंधपत्र / प्रतिभू देगा"),
            ("PRAYER", "release the property on superdari on terms the Court thinks fit",
             "प्रार्थना", "न्यायालय की उचित शर्तों पर संपत्ति सुपुर्दगी पर दी जाए"),
        ],
        "notes": _P(["Seized property, especially vehicles, should not be kept idle at police stations; release on bond with photographs and panchnama: Sunderbhai Ambalal Desai v. State of Gujarat, (2002) 10 SCC 283.",
                     "Special Acts (for example excise, forest, NDPS) may bar release or have their own procedure - check them.",
                     "Annex: seizure memo, ownership documents, identity proof."],
                    ["जब्त संपत्ति, विशेषकर वाहन, थाने में व्यर्थ न रखे जाएँ; फोटोग्राफ व पंचनामा सहित बंधपत्र पर सुपुर्दगी: Sunderbhai Ambalal Desai v. State of Gujarat, (2002) 10 SCC 283।",
                     "विशेष अधिनियम (जैसे आबकारी, वन, एन.डी.पी.एस.) सुपुर्दगी रोक सकते हैं या पृथक प्रक्रिया रखते हैं - जाँचें।",
                     "संलग्न करें: जब्ती ज्ञापन, स्वामित्व दस्तावेज, पहचान पत्र।"]),
    },
    # ---------------- District courts: civil ----------------
    "caveat_148a": {
        "court": "DISTRICT", "group": "Civil", "party": _P("Caveator", "केवियटकर्ता"),
        "courts": ["DISTRICT", "HC"], "group_by_court": {"HC": "Civil (High Court)"},
        "label": _P("Caveat (CPC s. 148A)", "केवियट (धारा 148क सी.पी.सी.)"),
        "court_line": _ANY_COURT,
        "title": _P(["Caveat No. ____ of ______", "[TO BE FILLED: name, address] ... Caveator", "Versus",
                     "[TO BE FILLED: expected applicant / plaintiff] ... Expected applicant",
                     "In the matter of: [TO BE FILLED: expected suit / appeal / application]",
                     "CAVEAT UNDER SECTION 148A OF THE CODE OF CIVIL PROCEDURE, 1908"],
                    ["केवियट संख्या ____ वर्ष ______", "[भरें: नाम, पता] ... केवियटकर्ता", "बनाम",
                     "[भरें: संभावित प्रार्थी / वादी] ... संभावित प्रार्थी", "प्रकरण: [भरें: संभावित वाद / अपील / प्रार्थना पत्र]",
                     "सिविल प्रक्रिया संहिता, 1908 की धारा 148क के अंतर्गत केवियट"]),
        "sections": [
            ("1. The expected proceeding", "suit / appeal / application expected and the order or dispute it concerns",
             "1. संभावित कार्यवाही", "संभावित वाद / अपील / प्रार्थना पत्र तथा संबंधित आदेश या विवाद"),
            ("2. Right to be heard", "the caveator's interest and request to be heard before any interim order",
             "2. सुनवाई का अधिकार", "केवियटकर्ता का हित तथा किसी अंतरिम आदेश से पूर्व सुनवाई का अनुरोध"),
            ("3. Notice served", "notice of the caveat served on the expected applicant by registered post (s. 148A(2))",
             "3. तामील की गई सूचना", "संभावित प्रार्थी को पंजीकृत डाक से केवियट की सूचना (धारा 148क(2))"),
            ("PRAYER", "no interim order without notice to and hearing of the caveator",
             "प्रार्थना", "केवियटकर्ता को सूचना व सुनवाई के बिना कोई अंतरिम आदेश पारित न हो"),
        ],
        "notes": _P(["A caveat remains in force for ninety days from filing (s. 148A(5)); file afresh after that.",
                     "Serve notice by registered post on the expected applicant and file the postal receipt.",
                     "Give the caveator's address for service and the advocate's details."],
                    ["केवियट दाखिल करने से नब्बे दिन तक प्रभावी (धारा 148क(5)); उसके बाद पुनः दाखिल करें।",
                     "संभावित प्रार्थी को पंजीकृत डाक से सूचना भेजें व डाक रसीद दाखिल करें।",
                     "तामील हेतु केवियटकर्ता का पता व अधिवक्ता का विवरण दें।"]),
    },
    "condonation_5": {
        "court": "DISTRICT", "group": "Civil", "party": _P("Applicant", "प्रार्थी"), "affidavit": True,
        "courts": ["DISTRICT", "HC"], "group_by_court": {"HC": "Civil (High Court)"},
        "label": _P("Condonation of delay (Limitation Act s. 5)", "विलंब क्षमा प्रार्थना पत्र (परिसीमा अधिनियम धारा 5)"),
        "court_line": _ANY_COURT,
        "title": _P(["[TO BE FILLED: Misc. Application] No. ____ of ______", "In [TO BE FILLED: appeal / application]",
                     "[TO BE FILLED] ... Applicant", "Versus", "[TO BE FILLED] ... Respondent(s)",
                     "APPLICATION UNDER SECTION 5 OF THE LIMITATION ACT, 1963 FOR CONDONATION OF DELAY OF [TO BE FILLED] DAYS"],
                    ["[भरें: प्रकीर्ण प्रार्थना पत्र] संख्या ____ वर्ष ______", "[भरें: अपील / प्रार्थना पत्र] में",
                     "[भरें] ... प्रार्थी", "बनाम", "[भरें] ... प्रत्यर्थी",
                     "परिसीमा अधिनियम, 1963 की धारा 5 के अंतर्गत [भरें] दिन के विलंब को क्षमा करने हेतु प्रार्थना पत्र"]),
        "sections": [
            ("1. The delay", "date of the order, last date of limitation (with time for certified copy excluded), date of filing, days of delay",
             "1. विलंब", "आदेश की तिथि, परिसीमा की अंतिम तिथि (प्रमाणित प्रति का समय घटाकर), दाखिल करने की तिथि, विलंब के दिन"),
            ("2. Explanation", "day-by-day account of the period of delay and the reasons",
             "2. स्पष्टीकरण", "विलंब अवधि का दिन-प्रतिदिन विवरण व कारण"),
            ("3. Sufficient cause", "why the delay was not deliberate or negligent; merits of the case in short",
             "3. पर्याप्त कारण", "विलंब जानबूझकर या लापरवाही से नहीं; प्रकरण के गुण-दोष संक्षेप में"),
            ("PRAYER", "condone the delay and hear the matter on merits",
             "प्रार्थना", "विलंब क्षमा कर प्रकरण गुण-दोष पर सुना जाए"),
        ],
        "notes": _P(["s. 5 applies to appeals and applications, not to suits; it does not apply to the execution of decrees under Order XXI.",
                     "A liberal approach to 'sufficient cause' so that cases are decided on merits: Collector, Land Acquisition, Anantnag v. Mst. Katiji, (1987) 2 SCC 107; the period of delay must still be explained.",
                     "Support the application with an affidavit and any documents (medical record, etc.)."],
                    ["धारा 5 अपील व प्रार्थना पत्रों पर लागू, वादों पर नहीं; आदेश 21 के अंतर्गत निष्पादन प्रार्थना पत्रों पर लागू नहीं।",
                     "'पर्याप्त कारण' का उदार अर्थ: Collector, Land Acquisition, Anantnag v. Mst. Katiji, (1987) 2 SCC 107; फिर भी विलंब अवधि स्पष्ट करनी होगी।",
                     "शपथ पत्र व दस्तावेज (चिकित्सा अभिलेख आदि) संलग्न करें।"]),
    },
    "rejection_o7r11": {
        "court": "DISTRICT", "group": "Civil", "party": _P("Defendant / Applicant", "प्रतिवादी / प्रार्थी"),
        "label": _P("Rejection of plaint (CPC Order VII Rule 11)", "वाद पत्र निरस्तीकरण (आदेश 7 नियम 11 सी.पी.सी.)"),
        "court_line": {"en": "IN THE COURT OF THE [TO BE FILLED: Civil Judge / District Judge], [TO BE FILLED: place]",
                       "hi": "न्यायालय श्रीमान [भरें: सिविल जज / जिला न्यायाधीश] महोदय, [भरें: स्थान]"},
        "title": _P(["In Civil Suit No. [TO BE FILLED] of [TO BE FILLED]", "[TO BE FILLED] ... Plaintiff", "Versus",
                     "[TO BE FILLED] ... Defendant(s)",
                     "APPLICATION ON BEHALF OF DEFENDANT NO. [TO BE FILLED] UNDER ORDER VII RULE 11 OF THE CODE OF CIVIL PROCEDURE, 1908 FOR REJECTION OF THE PLAINT"],
                    ["सिविल वाद संख्या [भरें] वर्ष [भरें] में", "[भरें] ... वादी", "बनाम", "[भरें] ... प्रतिवादीगण",
                     "प्रतिवादी संख्या [भरें] की ओर से सिविल प्रक्रिया संहिता, 1908 के आदेश 7 नियम 11 के अंतर्गत वाद पत्र निरस्त करने हेतु प्रार्थना पत्र"]),
        "sections": [
            ("1. The suit", "what the plaintiff claims, in short",
             "1. वाद", "वादी का दावा, संक्षेप में"),
            ("2. Ground under Order VII Rule 11", "which clause: no cause of action, undervaluation, insufficient stamp, barred by law (limitation, statutory bar), not filed in duplicate, non-compliance with Rule 9",
             "2. आदेश 7 नियम 11 का आधार", "कौन सा खंड: वाद कारण नहीं, कम मूल्यांकन, अपर्याप्त स्टाम्प, विधि द्वारा वर्जित (परिसीमा, वैधानिक रोक), दो प्रतियों में नहीं, नियम 9 का पालन नहीं"),
            ("3. Shown from the plaint itself", "the averments of the plaint read as a whole that establish the ground",
             "3. वाद पत्र से ही स्पष्ट", "वाद पत्र के कथन, समग्र रूप से पढ़ने पर, जो आधार सिद्ध करते हैं"),
            ("PRAYER", "reject the plaint",
             "प्रार्थना", "वाद पत्र निरस्त किया जाए"),
        ],
        "notes": _P(["Only the averments in the plaint (and documents filed with it) are looked at; the written statement is irrelevant at this stage: Saleem Bhai v. State of Maharashtra, (2003) 1 SCC 557.",
                     "The application can be moved at any stage of the suit."],
                    ["केवल वाद पत्र के कथन (व साथ दाखिल दस्तावेज) देखे जाते हैं; इस स्तर पर लिखित कथन असंगत: Saleem Bhai v. State of Maharashtra, (2003) 1 SCC 557।",
                     "प्रार्थना पत्र वाद के किसी भी स्तर पर दिया जा सकता है।"]),
    },
    "amendment_o6r17": {
        "court": "DISTRICT", "group": "Civil", "party": _P("Applicant", "प्रार्थी"), "affidavit": True,
        "label": _P("Amendment of pleadings (CPC Order VI Rule 17)", "अभिवचन संशोधन (आदेश 6 नियम 17 सी.पी.सी.)"),
        "court_line": {"en": "IN THE COURT OF THE [TO BE FILLED: Civil Judge / District Judge], [TO BE FILLED: place]",
                       "hi": "न्यायालय श्रीमान [भरें: सिविल जज / जिला न्यायाधीश] महोदय, [भरें: स्थान]"},
        "title": _P(["In Civil Suit No. [TO BE FILLED] of [TO BE FILLED]", "[TO BE FILLED] ... Plaintiff", "Versus",
                     "[TO BE FILLED] ... Defendant(s)",
                     "APPLICATION ON BEHALF OF THE [TO BE FILLED: plaintiff / defendant] UNDER ORDER VI RULE 17 OF THE CODE OF CIVIL PROCEDURE, 1908 FOR AMENDMENT OF THE [TO BE FILLED: plaint / written statement]"],
                    ["सिविल वाद संख्या [भरें] वर्ष [भरें] में", "[भरें] ... वादी", "बनाम", "[भरें] ... प्रतिवादीगण",
                     "[भरें: वादी / प्रतिवादी] की ओर से सिविल प्रक्रिया संहिता, 1908 के आदेश 6 नियम 17 के अंतर्गत [भरें: वाद पत्र / लिखित कथन] में संशोधन हेतु प्रार्थना पत्र"]),
        "sections": [
            ("1. Stage of the suit", "whether trial has commenced (framing of issues / evidence)",
             "1. वाद की स्थिति", "विचारण प्रारंभ हुआ या नहीं (विवाद्यक विरचना / साक्ष्य)"),
            ("2. Amendment sought", "the exact words to be added, deleted or substituted, paragraph by paragraph",
             "2. वांछित संशोधन", "जोड़े, हटाए या प्रतिस्थापित किए जाने वाले सटीक शब्द, प्रस्तरवार"),
            ("3. Why it is necessary", "needed to decide the real question in controversy; no change of the nature of the suit; no prejudice",
             "3. आवश्यकता", "वास्तविक विवाद के निर्णय हेतु आवश्यक; वाद की प्रकृति नहीं बदलती; कोई प्रतिकूल प्रभाव नहीं"),
            ("4. Due diligence", "if trial has commenced: why it could not be raised earlier despite due diligence (proviso)",
             "4. सम्यक तत्परता", "यदि विचारण प्रारंभ: सम्यक तत्परता के बावजूद पहले क्यों नहीं उठाया जा सका (परंतुक)"),
            ("PRAYER", "allow the amendment and take the amended pleading on record",
             "प्रार्थना", "संशोधन स्वीकार कर संशोधित अभिवचन अभिलेख पर लिया जाए"),
        ],
        "notes": _P(["After trial has commenced, the proviso requires a finding of due diligence.",
                     "Principles for allowing amendment: Revajeetu Builders and Developers v. Narayanaswamy and Sons, (2009) 10 SCC 84.",
                     "Annex the proposed amended pleading with the changes marked."],
                    ["विचारण प्रारंभ होने के बाद परंतुक के अनुसार सम्यक तत्परता का निष्कर्ष आवश्यक।",
                     "संशोधन के सिद्धांत: Revajeetu Builders and Developers v. Narayanaswamy and Sons, (2009) 10 SCC 84।",
                     "परिवर्तन चिह्नित कर प्रस्तावित संशोधित अभिवचन संलग्न करें।"]),
    },
    "set_aside_exparte_o9r13": {
        "court": "DISTRICT", "group": "Civil", "party": _P("Applicant / Defendant", "प्रार्थी / प्रतिवादी"), "affidavit": True,
        "label": _P("Setting aside ex parte decree (CPC Order IX Rule 13)", "एकपक्षीय डिक्री अपास्त करना (आदेश 9 नियम 13 सी.पी.सी.)"),
        "court_line": {"en": "IN THE COURT OF THE [TO BE FILLED: Civil Judge / District Judge], [TO BE FILLED: place]",
                       "hi": "न्यायालय श्रीमान [भरें: सिविल जज / जिला न्यायाधीश] महोदय, [भरें: स्थान]"},
        "title": _P(["Miscellaneous Case No. ____ of ______", "In Civil Suit No. [TO BE FILLED] of [TO BE FILLED]",
                     "[TO BE FILLED] ... Applicant / Defendant", "Versus", "[TO BE FILLED] ... Respondent / Plaintiff",
                     "APPLICATION UNDER ORDER IX RULE 13 OF THE CODE OF CIVIL PROCEDURE, 1908 FOR SETTING ASIDE THE EX PARTE DECREE DATED [TO BE FILLED]"],
                    ["प्रकीर्ण वाद संख्या ____ वर्ष ______", "सिविल वाद संख्या [भरें] वर्ष [भरें] में",
                     "[भरें] ... प्रार्थी / प्रतिवादी", "बनाम", "[भरें] ... प्रत्यर्थी / वादी",
                     "एकपक्षीय डिक्री दिनांक [भरें] अपास्त करने हेतु सिविल प्रक्रिया संहिता, 1908 के आदेश 9 नियम 13 के अंतर्गत प्रार्थना पत्र"]),
        "sections": [
            ("1. The ex parte decree", "suit, date of the decree, and when the applicant came to know of it",
             "1. एकपक्षीय डिक्री", "वाद, डिक्री की तिथि, तथा प्रार्थी को इसकी जानकारी कब हुई"),
            ("2. Summons not duly served / sufficient cause", "facts showing the summons was not duly served, or the cause that prevented appearance",
             "2. सम्मन की सम्यक तामील नहीं / पर्याप्त कारण", "तथ्य जो दर्शाएँ कि सम्मन की सम्यक तामील नहीं हुई, अथवा उपस्थिति में बाधक कारण"),
            ("3. Limitation", "filed within thirty days of the decree or of knowledge where summons was not duly served (Limitation Act, Article 123)",
             "3. परिसीमा", "डिक्री से, अथवा सम्मन की सम्यक तामील न होने पर जानकारी से, तीस दिन में (परिसीमा अधिनियम, अनुच्छेद 123)"),
            ("4. Defence", "the defence on merits, in short",
             "4. प्रतिरक्षा", "गुण-दोष पर प्रतिरक्षा, संक्षेप में"),
            ("PRAYER", "set aside the ex parte decree and restore the suit; stay of execution meanwhile",
             "प्रार्थना", "एकपक्षीय डिक्री अपास्त कर वाद पुनर्स्थापित हो; इस बीच निष्पादन पर रोक"),
        ],
        "notes": _P(["A decree is not set aside merely for an irregularity in service if the defendant had notice of the hearing in time (proviso to Rule 13).",
                     "Substituted service under Order V Rule 20 is not deemed due service for Article 123.",
                     "Move a separate application for stay of execution of the decree."],
                    ["यदि प्रतिवादी को समय से सुनवाई की सूचना थी तो तामील की मात्र अनियमितता पर डिक्री अपास्त नहीं होती (नियम 13 का परंतुक)।",
                     "अनुच्छेद 123 हेतु आदेश 5 नियम 20 की प्रतिस्थापित तामील सम्यक तामील नहीं मानी जाती।",
                     "डिक्री के निष्पादन पर रोक हेतु पृथक प्रार्थना पत्र दें।"]),
    },
    # ---------------- District courts: family ----------------
    "divorce_hma_13": {
        "court": "DISTRICT", "group": "Family", "party": _P("Petitioner", "याची"),
        "verification": _P("petition", "याचिका"),
        "label": _P("Divorce petition (Hindu Marriage Act s. 13)", "विवाह विच्छेद याचिका (हिंदू विवाह अधिनियम धारा 13)"),
        "court_line": {"en": "IN THE COURT OF THE [TO BE FILLED: Principal Judge, Family Court / District Judge], [TO BE FILLED: place]",
                       "hi": "न्यायालय श्रीमान [भरें: प्रधान न्यायाधीश, परिवार न्यायालय / जिला न्यायाधीश] महोदय, [भरें: स्थान]"},
        "title": _P(["Matrimonial Petition No. ____ of ______", "[TO BE FILLED: name, age, occupation, address] ... Petitioner", "Versus",
                     "[TO BE FILLED: name, age, occupation, address] ... Respondent",
                     "PETITION UNDER SECTION 13([TO BE FILLED: clause]) OF THE HINDU MARRIAGE ACT, 1955 FOR DISSOLUTION OF MARRIAGE BY A DECREE OF DIVORCE"],
                    ["वैवाहिक याचिका संख्या ____ वर्ष ______", "[भरें: नाम, आयु, व्यवसाय, पता] ... याची", "बनाम",
                     "[भरें: नाम, आयु, व्यवसाय, पता] ... प्रत्यर्थी",
                     "हिंदू विवाह अधिनियम, 1955 की धारा 13([भरें: खंड]) के अंतर्गत विवाह विच्छेद की डिक्री हेतु याचिका"]),
        "sections": [
            ("1. The marriage", "date and place of marriage, ceremonies, parties are Hindus, registration if any",
             "1. विवाह", "विवाह की तिथि व स्थान, संस्कार, पक्षकार हिंदू, पंजीकरण (यदि कोई)"),
            ("2. Children and residence", "children with dates of birth; where the parties last resided together",
             "2. संतान एवं निवास", "संतान जन्म तिथि सहित; पक्षकार अंतिम बार साथ कहाँ रहे"),
            ("3. Ground for divorce", "facts for the ground pleaded (cruelty, desertion, etc.), with dates and particulars",
             "3. विवाह विच्छेद का आधार", "अभिवचित आधार (क्रूरता, परित्याग आदि) के तथ्य, तिथियों व विवरण सहित"),
            ("4. Statutory statements", "no collusion; no unnecessary delay; no condonation; no other proceeding between the parties, or details of it (ss. 21-23; Rule)",
             "4. वैधानिक कथन", "कोई दुरभिसंधि नहीं; अनावश्यक विलंब नहीं; क्षमा नहीं; पक्षकारों के बीच अन्य कार्यवाही नहीं, या उसका विवरण"),
            ("5. Jurisdiction", "why this court has jurisdiction (s. 19)",
             "5. क्षेत्राधिकार", "इस न्यायालय का क्षेत्राधिकार क्यों (धारा 19)"),
            ("PRAYER", "dissolve the marriage by a decree of divorce; custody / maintenance if claimed",
             "प्रार्थना", "विवाह विच्छेद की डिक्री; अभिरक्षा / भरण-पोषण (यदि दावा)"),
        ],
        "notes": _P(["No petition within one year of marriage without leave of the court (s. 14).",
                     "The petition must state the matters required by the Hindu Marriage Rules of the State / High Court - check them.",
                     "Annex: marriage certificate / photographs, address proof; where a Family Court exists it has jurisdiction."],
                    ["विवाह से एक वर्ष के भीतर न्यायालय की अनुमति के बिना याचिका नहीं (धारा 14)।",
                     "राज्य / उच्च न्यायालय के हिंदू विवाह नियमों में अपेक्षित बातें याचिका में हों - जाँचें।",
                     "संलग्न करें: विवाह प्रमाण पत्र / फोटोग्राफ, पते का प्रमाण; परिवार न्यायालय हो तो क्षेत्राधिकार उसी का।"]),
    },
    "mutual_divorce_13b": {
        "court": "DISTRICT", "group": "Family", "party": _P("Petitioners", "याचीगण"),
        "verification": _P("joint petition", "संयुक्त याचिका"),
        "label": _P("Divorce by mutual consent (Hindu Marriage Act s. 13B)", "आपसी सहमति से विवाह विच्छेद (हिंदू विवाह अधिनियम धारा 13ख)"),
        "court_line": {"en": "IN THE COURT OF THE [TO BE FILLED: Principal Judge, Family Court / District Judge], [TO BE FILLED: place]",
                       "hi": "न्यायालय श्रीमान [भरें: प्रधान न्यायाधीश, परिवार न्यायालय / जिला न्यायाधीश] महोदय, [भरें: स्थान]"},
        "title": _P(["Matrimonial Petition (Mutual Consent) No. ____ of ______",
                     "1. [TO BE FILLED: husband - name, age, address] ... Petitioner No. 1",
                     "2. [TO BE FILLED: wife - name, age, address] ... Petitioner No. 2",
                     "JOINT PETITION UNDER SECTION 13B OF THE HINDU MARRIAGE ACT, 1955 FOR DISSOLUTION OF MARRIAGE BY MUTUAL CONSENT"],
                    ["वैवाहिक याचिका (आपसी सहमति) संख्या ____ वर्ष ______",
                     "1. [भरें: पति - नाम, आयु, पता] ... याची संख्या 1", "2. [भरें: पत्नी - नाम, आयु, पता] ... याची संख्या 2",
                     "हिंदू विवाह अधिनियम, 1955 की धारा 13ख के अंतर्गत आपसी सहमति से विवाह विच्छेद हेतु संयुक्त याचिका"]),
        "sections": [
            ("1. The marriage", "date and place of marriage; children, if any",
             "1. विवाह", "विवाह की तिथि व स्थान; संतान (यदि कोई)"),
            ("2. Separation", "living separately since [date], for one year or more",
             "2. पृथक निवास", "दिनांक [ ] से, एक वर्ष या अधिक से पृथक निवास"),
            ("3. Mutual agreement", "they have not been able to live together and agree that the marriage be dissolved; consent free, not obtained by force or fraud",
             "3. आपसी सहमति", "साथ नहीं रह सके तथा विवाह विच्छेद पर सहमत; सहमति स्वतंत्र, बल या कपट से प्राप्त नहीं"),
            ("4. Settlement terms", "permanent alimony, stridhan, custody and visitation of children, withdrawal of other cases",
             "4. समझौते की शर्तें", "स्थायी निर्वाह, स्त्रीधन, संतान की अभिरक्षा व मुलाकात, अन्य मामलों की वापसी"),
            ("PRAYER", "after the period under s. 13B(2) (or on its waiver), dissolve the marriage by a decree of divorce",
             "प्रार्थना", "धारा 13ख(2) की अवधि के बाद (अथवा उसकी छूट पर) विवाह विच्छेद की डिक्री"),
        ],
        "notes": _P(["The six-month period under s. 13B(2) is not mandatory and may be waived on the conditions set out in Amardeep Singh v. Harveen Kaur, (2017) 8 SCC 746 - move a separate application if waiver is sought.",
                     "Both parties sign the petition and file affidavits; both appear for the first and second motion."],
                    ["धारा 13ख(2) की छह माह की अवधि अनिवार्य नहीं, Amardeep Singh v. Harveen Kaur, (2017) 8 SCC 746 की शर्तों पर छूट संभव - छूट हेतु पृथक प्रार्थना पत्र दें।",
                     "दोनों पक्षकार याचिका पर हस्ताक्षर कर शपथ पत्र दें; प्रथम व द्वितीय प्रस्ताव में दोनों उपस्थित हों।"]),
    },
    # ---------------- Notices ----------------
    "notice_80_cpc": {
        "court": "DISTRICT", "group": "Notices", "party": _P("Sender", "प्रेषक"),
        "label": _P("Notice to Government / public officer (CPC s. 80)", "सरकार / लोक अधिकारी को सूचना (धारा 80 सी.पी.सी.)"),
        "court_line": {"en": "NOTICE UNDER SECTION 80 OF THE CODE OF CIVIL PROCEDURE, 1908",
                       "hi": "सिविल प्रक्रिया संहिता, 1908 की धारा 80 के अंतर्गत सूचना"},
        "title": _P(["By Registered Post A.D. / Speed Post", "Date: [TO BE FILLED]",
                     "To: [TO BE FILLED: the Secretary to the Government / Collector / General Manager of the Railway / the public officer, with address]",
                     "From: [TO BE FILLED: advocate's name and address], on behalf of [TO BE FILLED: client's name and address]"],
                    ["पंजीकृत डाक ए.डी. / स्पीड पोस्ट द्वारा", "दिनांक: [भरें]",
                     "सेवा में: [भरें: सरकार के सचिव / कलेक्टर / रेलवे के महाप्रबंधक / लोक अधिकारी, पते सहित]",
                     "प्रेषक: [भरें: अधिवक्ता का नाम व पता], [भरें: मुवक्किल का नाम व पता] की ओर से"]),
        "sections": [
            ("1. The person giving notice", "name, description and place of residence of the client",
             "1. सूचना देने वाला", "मुवक्किल का नाम, विवरण व निवास"),
            ("2. Cause of action", "the facts and the act of the Government / officer complained of, with dates",
             "2. वाद कारण", "तथ्य तथा सरकार / अधिकारी का शिकायती कृत्य, तिथियों सहित"),
            ("3. Relief claimed", "the relief that will be claimed in the suit",
             "3. दावा किया गया अनुतोष", "वाद में मांगा जाने वाला अनुतोष"),
            ("4. Demand", "comply within two months, failing which a suit will be filed at your risk as to costs",
             "4. मांग", "दो माह में अनुपालन करें, अन्यथा व्यय के जोखिम पर वाद दाखिल किया जाएगा"),
        ],
        "notes": _P(["A suit against the Government or a public officer (for an act in official capacity) can be filed only after two months from delivery of this notice (s. 80(1)).",
                     "Urgent relief: the court may allow a suit without notice under s. 80(2), but no relief is granted without giving the Government a hearing.",
                     "Keep the postal receipt and acknowledgement; plead the notice in the plaint."],
                    ["सरकार या लोक अधिकारी (पदीय कृत्य हेतु) के विरुद्ध वाद इस सूचना के परिदान से दो माह बाद ही दाखिल हो सकता है (धारा 80(1))।",
                     "तत्काल अनुतोष हेतु न्यायालय धारा 80(2) के अंतर्गत बिना सूचना वाद की अनुमति दे सकता है, पर सरकार को सुने बिना अनुतोष नहीं।",
                     "डाक रसीद व पावती रखें; वाद पत्र में सूचना का अभिवचन करें।"]),
    },
}

# Who signs, and which documents carry a verification or a supporting affidavit, for the earlier formats
for _k, _v in {
    "bail_regular": {"party": _P("Applicant / Accused", "प्रार्थी / अभियुक्त")},
    "bail_anticipatory": {"party": _P("Applicant", "प्रार्थी")},
    "ni_138": {"party": _P("Complainant", "परिवादी")},
    "maintenance_144": {"party": _P("Applicant", "प्रार्थी"), "affidavit": True},
    "dv_12": {"party": _P("Aggrieved person / Applicant", "पीड़ित व्यक्ति / प्रार्थी"), "affidavit": True},
    "plaint": {"party": _P("Plaintiff", "वादी"), "verification": _P("plaint", "वाद पत्र")},
    "written_statement": {"party": _P("Defendant", "प्रतिवादी"), "verification": _P("written statement", "लिखित कथन")},
    "injunction_o39": {"party": _P("Plaintiff / Applicant", "वादी / प्रार्थी"), "affidavit": True},
    # tabular application (Order XXI Rule 11(2)): it ends with the mode of assistance, not a prayer clause
    "execution": {"party": _P("Decree-holder", "डिक्रीदार"), "verification": _P("execution application", "निष्पादन प्रार्थना पत्र"),
                  "prayer_formula": False},
    "mact_166": {"party": _P("Claimant(s)", "दावाकर्तागण"), "verification": _P("claim petition", "दावा याचिका")},
    "writ_226": {"party": _P("Petitioner", "याची"), "affidavit": True, "group": "Writs & Contempt"},
}.items():
    if _k in FORMATS:
        FORMATS[_k].update(_v)
        if _v.get("verification"):  # the verification is now added in standard form by assemble(), not drafted as a section
            FORMATS[_k]["sections"] = [s for s in FORMATS[_k]["sections"] if not s[0].upper().startswith("VERIFICATION")]

FORMATS.update(MORE_FORMATS)

from .formats_extra import CASE_TYPES, EXTRA_FORMATS, EXTRA_GROUP_HI, hc_key  # noqa: E402  (Supreme Court, tribunals, more)

FORMATS.update(EXTRA_FORMATS)

from .formats_more import CASE_TYPES_MORE, FORMATS_MORE  # noqa: E402  (summary suit, probate, PIL, SC transfer ...)

assert not set(FORMATS_MORE) & set(FORMATS), set(FORMATS_MORE) & set(FORMATS)
FORMATS.update(FORMATS_MORE)

from .formats_agreements import AGREEMENT_GROUP_HI, FORMATS_AGREEMENTS  # noqa: E402  (employment, NDA, supply, SaaS ...)

assert not set(FORMATS_AGREEMENTS) & set(FORMATS), set(FORMATS_AGREEMENTS) & set(FORMATS)
FORMATS.update(FORMATS_AGREEMENTS)
from .formats_everyday import COURT_DOCS, EVERYDAY_AGREEMENTS, EVERYDAY_GROUP_HI  # noqa: E402  (affidavit, vakalatnama, rent, MoU, POA)

assert not (set(COURT_DOCS) | set(EVERYDAY_AGREEMENTS)) & set(FORMATS)
FORMATS.update(COURT_DOCS)
FORMATS.update(EVERYDAY_AGREEMENTS)
from .formats_deeds import DEED_FORMATS, DEED_GROUP_HI  # noqa: E402  (partnership deed, agreement to sell, gift deed)

assert not set(DEED_FORMATS) & set(FORMATS)
FORMATS.update(DEED_FORMATS)
agreements_hi.apply(FORMATS)  # Hindi versions of the deeds a person signs
for _hk, _names in CASE_TYPES_MORE.items():
    CASE_TYPES.setdefault(_hk, {}).update(_names)

LANGS = ("en", "hi")
GROUP_HI = {"Criminal": "आपराधिक", "Civil": "दीवानी", "Family": "पारिवारिक", "Notices": "नोटिस", "High Court": "उच्च न्यायालय",
            "Writs & Contempt": "रिट एवं अवमानना", "Criminal (High Court)": "आपराधिक (उच्च न्यायालय)",
            "Civil (High Court)": "दीवानी (उच्च न्यायालय)", **EXTRA_GROUP_HI, **AGREEMENT_GROUP_HI, **EVERYDAY_GROUP_HI, **DEED_GROUP_HI}

# ---------------------------------------------------------------- the fixed parts of a court draft
# Everything that is the same in every draft of a kind comes from here, never from the AI: the court line and cause title,
# the opening words, the closing prayer formula, the signature block and the verification. The AI writes only the body.

PARTY = {"en": "Applicant", "hi": "प्रार्थी"}  # default; a format may name its own (Petitioner, Plaintiff, Appellant ...)
OPENING = {"en": "MOST RESPECTFULLY SHOWETH:", "hi": "सविनय निवेदन है कि:"}
GENERAL_PRAYER = {
    "en": "and pass such other or further order(s) as this Hon'ble Court may deem fit and proper in the facts and circumstances of the case.",
    "hi": "तथा मामले के तथ्यों एवं परिस्थितियों में जो अन्य आदेश माननीय न्यायालय उचित समझे, पारित करने की कृपा करें।",
}
DUTY_BOUND = {"en": "AND FOR THIS ACT OF KINDNESS, THE {party} SHALL, AS IN DUTY BOUND, EVER PRAY.",
              "hi": "इस कृपा हेतु {party} सदैव आभारी रहेगा।"}
VERIFICATION = {  # Order VI Rule 15 CPC - pleadings
    "en": ["VERIFICATION", "",
           "Verified at [TO BE FILLED: place] on this [TO BE FILLED: date] that the contents of paragraphs [TO BE FILLED] of "
           "the above {doc} are true to my personal knowledge, those of paragraphs [TO BE FILLED] are based on information "
           "received and believed to be true, and the last paragraph is the humble prayer to this Hon'ble Court.",
           "", "                                                    {party}"],
    "hi": ["सत्यापन", "",
           "मैं सत्यापित करता / करती हूँ कि उपरोक्त {doc} के प्रस्तर [भरें] की बातें मेरे निजी ज्ञान से सत्य हैं, प्रस्तर [भरें] की "
           "बातें प्राप्त सूचना के आधार पर सत्य मानी गई हैं, तथा अंतिम प्रस्तर माननीय न्यायालय से प्रार्थना है। "
           "सत्यापित किया गया [भरें: स्थान] में, दिनांक [भरें]।",
           "", "                                                    {party}"],
}
AFFIDAVIT_NOTE = {"en": "(To be supported by an affidavit of the {party_l}.)", "hi": "(प्रार्थना पत्र के समर्थन में शपथ पत्र संलग्न।)"}
# Commercial Courts Act, 2015: pleadings carry a Statement of Truth (CPC Order VI Rule 15A, Appendix to the First Schedule)
STATEMENT_OF_TRUTH = ["STATEMENT OF TRUTH",
    "(Under First Schedule, Order VI Rule 15A and Order XI Rule 3 of the Code of Civil Procedure, 1908)", "",
    "I, [TO BE FILLED: name], aged [TO BE FILLED], [TO BE FILLED: occupation / designation], resident of [TO BE FILLED], "
    "do hereby solemnly affirm and declare as under:",
    "1. I am the party to the above {doc} / the authorised signatory of the party and am competent to swear this statement.",
    "2. I am acquainted with the facts of the case and have examined all relevant documents and records in relation thereto.",
    "3. The statements made in paragraphs [TO BE FILLED] are true to my knowledge, those in paragraphs [TO BE FILLED] are "
    "based on information received which I believe to be correct, and those in paragraphs [TO BE FILLED] are based on "
    "legal advice.",
    "4. There is no false statement or concealment of any material fact, document or record, and I have included the "
    "information that is, according to me, relevant to the present {doc}.",
    "5. All documents in my power, possession, control or custody pertaining to the facts and circumstances of these "
    "proceedings have been disclosed and copies annexed, and I do not have any other such documents.",
    "6. The above pleading comprises a total of [TO BE FILLED] pages, each of which has been signed by me.",
    "7. The annexures are true copies of the documents referred to and relied upon by me.",
    "8. I am aware that for any false statement or concealment I shall be liable to action under the law for the time "
    "being in force.", "",
    "Place: [TO BE FILLED]", "Date: [TO BE FILLED]", "                                                    DEPONENT", "",
    "VERIFICATION", "",
    "Verified at [TO BE FILLED: place] on [TO BE FILLED: date] that the contents of the above statement are true to my "
    "knowledge and belief, no part of it is false and nothing material has been concealed therefrom.", "",
    "                                                    DEPONENT"]
DEPONENT = {
    "en": ["", "                                                    DEPONENT", "", "VERIFICATION", "",
           "Verified at [TO BE FILLED: place] on this [TO BE FILLED: date] that the contents of the above affidavit are true "
           "and correct to my knowledge, no part of it is false and nothing material has been concealed therefrom.", "",
           "                                                    DEPONENT", "",
           "(Identified by: [TO BE FILLED: advocate's name, enrolment no.])"],
    "hi": ["", "                                                    शपथकर्ता", "", "सत्यापन", "",
           "मैं शपथकर्ता सत्यापित करता / करती हूँ कि उपरोक्त शपथ पत्र की समस्त बातें मेरे निजी ज्ञान एवं विश्वास में सत्य एवं "
           "सही हैं, इसका कोई अंश असत्य नहीं है और कोई तथ्य छिपाया नहीं गया है। सत्यापित किया गया [भरें: स्थान] में, "
           "दिनांक [भरें]।", "", "                                                    शपथकर्ता", "",
           "(पहचानकर्ता: [भरें: अधिवक्ता का नाम, नामांकन संख्या])"],
}


def _party(f: dict, lang: str) -> str:
    return (f.get("party") or PARTY)[lang]


def _courts(f: dict) -> list[str]:
    return f.get("courts") or [f["court"]]


def _group(f: dict, court: str) -> str:
    return (f.get("group_by_court") or {}).get(court, f["group"])


def _sign(f: dict, lang: str) -> list[str]:
    party = _party(f, lang)
    if f.get("sign") == "aor":  # Supreme Court: filed by the Advocate-on-Record
        return ["", "FILED BY:", "", "[TO BE FILLED: name]", f"Advocate-on-Record for the {party}",
                "Code No. [TO BE FILLED]", "", "Drawn on: [TO BE FILLED]", "Filed on: [TO BE FILLED]", "New Delhi"]
    if f.get("sign") == "deponent":
        return DEPONENT[lang]
    if lang == "en":
        return ["", "Place: [TO BE FILLED]", "Date: [TO BE FILLED]",
                f"                                                    {party}",
                "                                                    Through Counsel",
                "                                                    [TO BE FILLED: advocate's name, enrolment no.]"]
    return ["", "स्थान: [भरें]", "दिनांक: [भरें]",
            f"                                                    {party}",
            "                                                    द्वारा अधिवक्ता",
            "                                                    [भरें: अधिवक्ता का नाम, नामांकन संख्या]"]


def _head(f: dict, lang: str, court_name: str | None, court_place: str | None) -> list[str]:
    head = f["court_line"][lang]
    title = list(f["title"][lang])
    hk = hc_key(court_name)
    if hk and fid_of(f) in CASE_TYPES.get(hk, {}) and title and "No. ____" in title[0]:  # the High Court's own case type
        title[0] = f"{CASE_TYPES[hk][fid_of(f)]} No. ____ of ______"
    if court_name and not _plain(f) and not f.get("forum_word") and "SC" not in _courts(f):
        place = f", {court_place}" if court_place and court_place.lower() not in court_name.lower() else ""
        if court_name.lower().startswith(("high court", "the high court")):
            head = f"IN THE {court_name}{place}".upper() if lang == "en" else f"माननीय {court_name}{place}"
        else:
            head = f"IN THE COURT OF {court_name}{place}".upper() if lang == "en" else f"न्यायालय {court_name}{place}"
    return [head, ""] + title


def fid_of(f: dict) -> str:
    return next((k for k, v in FORMATS.items() if v is f), "")


def _forum_word(f: dict, text_: str) -> str:
    """The fixed parts say "Hon'ble Court"; a tribunal's format says Tribunal, Commission or Authority instead."""
    t = f.get("tribunal")
    if not t:
        return text_
    word = f.get("forum_word") or ("Commission" if t.startswith("Consumer") else "Authority" if t == "RERA" else "Tribunal")
    text_ = text_.replace("Hon'ble Court", f"Hon'ble {word}")
    return text_.replace("माननीय न्यायालय", f["forum_word_hi"]) if f.get("forum_word_hi") else text_


def _plain(f: dict) -> bool:
    """A notice, form or agreement: no opening, prayer formula, signature block or verification is added."""
    return f["group"] == "Notices" or bool(f.get("plain"))


_TOKEN = re.compile(r"\{(\w+)\}")


def fill(f: dict, lines: list[str], details: dict | None, lang: str = "en") -> list[str]:
    """An agreement's title and execution block: each {token} becomes the detail given, or a placeholder naming it."""
    if not f.get("fields"):
        return lines
    labels = {x["key"]: (x.get("label_hi") or x["label"]) if lang == "hi" else x["label"] for x in f["fields"]}
    ph = "[भरें: " if lang == "hi" else "[TO BE FILLED: "
    d = {k: " ".join(str(v).split()) for k, v in (details or {}).items() if k in labels and str(v).strip()}
    return [_TOKEN.sub(lambda m: d.get(m.group(1)) or f"{ph}{labels.get(m.group(1), m.group(1))}]", l) for l in lines]


def assemble(fid: str, lang: str, body: str, court_name: str | None = None, court_place: str | None = None,
             details: dict | None = None) -> str:
    """The whole document in court form: fixed head, opening, the body, the prayer formula, signature and verification.
    An agreement instead gets its title, the parties from the details given, the clauses and the execution block."""
    f = FORMATS[fid]
    if f.get("agreement"):
        # the clauses too: a drafted clause names basic details as {key}, and the user's values go in
        out = fill(f, [f["court_line"][lang], ""] + f["title"][lang], details, lang) + [""] + fill(f, body.strip().split("\n"), details, lang) + [""]
        return "\n".join(out + fill(f, f["closing"][lang], details, lang)).rstrip() + "\n"
    party = _party(f, lang)
    out = _head(f, lang, court_name, court_place) + [""]
    opening = f.get("opening", OPENING)
    if not _plain(f) and opening:
        out += [opening[lang], ""]
    out.append(body.strip())
    if _plain(f) and f.get("closing"):  # a plain court document's own ending: deponent and verification, signatures
        out += [""] + f["closing"][lang]
    if not _plain(f):
        if f.get("prayer_formula", True):
            out += ["", f"{' ' * 4}{_forum_word(f, GENERAL_PRAYER[lang])}", "", DUTY_BOUND[lang].format(party=party.upper() if lang == "en" else party)]
        out += _sign(f, lang)
        if f.get("statement_of_truth"):
            doc = f["statement_of_truth"] if isinstance(f["statement_of_truth"], str) else "suit"
            out += ["", ""] + [l.format(doc=doc) for l in STATEMENT_OF_TRUTH]
        elif f.get("verification"):
            doc = f["verification"][lang] if isinstance(f["verification"], dict) else ("petition" if lang == "en" else "याचिका")
            out += [""] + [_forum_word(f, l.format(doc=doc, party=party)) for l in VERIFICATION[lang]]
        elif f.get("affidavit"):
            out += ["", AFFIDAVIT_NOTE[lang].format(party_l=party.lower())]
    return "\n".join(out).rstrip() + "\n"


def sections(fid: str, lang: str = "en") -> list[str]:
    """Headings with what goes under them, for the format list and the template preview."""
    f = FORMATS[fid]
    return [(s[0] if lang == "en" else s[2]) + (f" ({s[1] if lang == 'en' else s[3]})" if (s[1] if lang == "en" else s[3]) else "")
            for s in f["sections"]]


def skeleton(fid: str, lang: str) -> str:
    """For the AI: each heading on its own line, the guidance after '->' so that it is not copied into the heading."""
    f = FORMATS[fid]
    return "\n".join(f"{s[0] if lang == 'en' else s[2]}  ->  {s[1] if lang == 'en' else s[3]}" for s in f["sections"])


def blank(fid: str, lang: str = "en", court_name: str | None = None, court_place: str | None = None,
          details: dict | None = None) -> str:
    """A fill-in format: no AI. Court name / place from the matter replace the placeholder court line when given."""
    f, ph = FORMATS[fid], ("[TO BE FILLED: " if lang == "en" else "[भरें: ")
    body = []
    for s in f["sections"]:
        heading, hint = (s[0], s[1]) if lang == "en" else (s[2], s[3])
        drafted = None
        if f.get("agreement"):
            drafted = agreement_clauses.clause(fid, heading) if lang == "en" else agreements_hi.clause(fid, s[0])
        if drafted:  # an agreement's full clause text, with only the commercial terms left blank
            body += [heading, drafted, ""]
            continue
        hint = (hint or "").replace("[", "(").replace("]", ")")  # a bracket inside the blank would end it early
        body += [heading, f"{ph}{hint}]" if hint else f"{ph}{heading.split(' ', 1)[-1]}]", ""]
    return assemble(fid, lang, "\n".join(body), court_name, court_place, details)


_FENCE = re.compile(r"^\s*```.*$", re.M)
_MD_HEAD = re.compile(r"^\s{0,3}#{1,6}\s*", re.M)
_RULE = re.compile(r"^\s*(?:-{3,}|\*{3,}|_{3,}|={3,})\s*$", re.M)
_BOLD = re.compile(r"(\*\*|__)(.+?)\1", re.S)
_ITAL = re.compile(r"(?<![\w*])\*(?!\s)([^*\n]+?)(?<!\s)\*(?![\w*])")
_TAIL = re.compile(r"^\s*(?:\*\*)?(?:notes?|note to (?:the )?advocate|disclaimer|please (?:note|review|verify)|this (?:is an? )?(?:ai|first) draft"
                   r"|important|टिप्पणी|नोट)\b.*", re.I | re.M)


def clean_body(fid: str, lang: str, text: str) -> str:
    """Turn the AI's answer into court text: no markdown, no preamble or closing remarks, headings exactly as the format's."""
    f = FORMATS[fid]
    t = _FENCE.sub("", text or "")
    t = _MD_HEAD.sub("", t)
    t = _RULE.sub("", t)
    t = _BOLD.sub(r"\2", t)
    t = _ITAL.sub(r"\1", t)
    t = re.sub(r"^\s*[*•]\s+", "- ", t, flags=re.M)
    heads = [(s[0] if lang == "en" else s[2]) for s in f["sections"]]
    lines = t.splitlines()
    # start at the first heading of the skeleton (drops any preamble, court line or cause title the AI wrote anyway)
    key = lambda s: re.sub(r"\W+", " ", s).strip().lower()
    first = next((i for i, l in enumerate(lines) if heads and key(l).startswith(key(heads[0])[:25])), 0)
    lines = lines[first:]
    # a heading copied with its guidance ("1. Brief facts (FIR allegations ...)") or as "HEADING -> guidance": keep the heading
    for i, l in enumerate(lines):
        for h in heads:
            if key(l).startswith(key(h)) and len(l.strip()) > len(h) + 2 and ("->" in l or "(" in l[len(h):len(h) + 3]):
                lines[i] = h
    t = "\n".join(lines)
    # closing remarks after the prayer ("Note: ...", "Please verify ...") and the fixed endings the format adds itself
    if m := _TAIL.search(t, t.rfind(heads[-1]) if heads and heads[-1] in t else 0):
        t = t[:m.start()]
    t = re.sub(r"(?im)^\s*(?:and for this act of kindness.*|.*as in duty bound.*|place\s*:.*|date\s*:.*|through counsel.*|verification\b.*)$", "", t)
    t = re.sub(r"(?im)^\s*(?:and )?pass such other (?:or further )?order.*$", "", t)
    t = re.sub(r"(?m)^\s*-\s+(?=\S)", "", t)  # bullet points are not used in pleadings: keep the sentence, drop the dash
    out = []
    for l in t.splitlines():  # each heading starts after a blank line, as in a filed document
        if l.strip() in heads and out and out[-1].strip():
            out.append("")
        out.append(l)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def listing() -> list[dict]:
    out = []
    for k, f in FORMATS.items():
        for court in _courts(f):
            g = _group(f, court)
            if f.get("tribunal"):  # filed before a tribunal or commission: listed under "Tribunal" on the drafting page
                court = "TRIBUNAL"
            out.append({"id": k, "court": court, "tribunal": f.get("tribunal"), "group": g, "group_hi": GROUP_HI[g], "label": f["label"]["en"],
                        "label_hi": f["label"]["hi"], "languages": list(f.get("langs", LANGS)), "sections": sections(k, "en"),
                        "sections_hi": sections(k, "hi"), "notes": f["notes"], "fields": f.get("fields", [])})
    return out


def system(fid: str, lang: str) -> str:
    f = FORMATS[fid]
    if f.get("agreement"):
        if lang == "hi":
            return (f["ai_note"] + " Write the whole agreement body in the formal Hindi (Devanagari) used in deeds and "
                    "registration offices: the party names exactly as in the title (for example मकान मालिक, किरायेदार, "
                    "विक्रेता, क्रेता, दानकर्ता, दानग्रहीता, ऋणदाता, ऋणी, मुख्तारकर्ता, मुख्तार); each section heading exactly as "
                    "written before the '->'; Act names in their official Hindi form with exact section numbers (for "
                    "example 'संपत्ति अंतरण अधिनियम, 1882 की धारा 107'). Placeholders are written [भरें: what is needed].")
        return f["ai_note"] + " Placeholders are written [TO BE FILLED: what is needed]."
    forum = ("the Supreme Court of India" if _courts(f) == ["SC"] else
             "the tribunal, commission or court named in the cause title in India" if f.get("forum") == "tribunal" else
             "a High Court in India" if _courts(f) == ["HC"] else
             "a district / subordinate court in India" if "HC" not in _courts(f) else "a district court or a High Court in India")
    text = (f"You draft pleadings for {forum} as a first draft for the advocate in charge. Write ONLY the body of the "
            "document: the sections of the skeleton, in order, each starting with its heading exactly as written before the "
            "'->' (the words after '->' only tell you what goes there - never copy them). The court line, cause title, opening "
            "words, the closing prayer formula, the signature block and the verification are added from the standard format: "
            "do not write any of them. Under PRAYER write only the specific reliefs as lettered clauses (a), (b) ... "
            "Plain text exactly as filed in court: numbered paragraphs, no markdown, no asterisks or '#', no bullet symbols, "
            "no tables, no introduction or closing remarks, no notes to the advocate. Use only the facts supplied; where a fact "
            "is missing write a placeholder instead of inventing it. Cite only statutes named in the skeleton or the input; "
            "cite no case law unless it is supplied, and mark any authority you are unsure of with [VERIFY]. Use current law: "
            "BNS / BNSS / BSA for offences and procedure after 1 July 2024 (old IPC / CrPC sections only where the offence "
            "predates it). Formal, precise court language; no rhetorical overstatement; no prediction of the outcome."
            + (" " + f["ai_note"] if f.get("ai_note") else ""))
    if lang == "hi":
        text += (" Write the whole body in formal court Hindi (Devanagari) as used in district courts. Keep statute names "
                 "and section numbers exact (e.g. 'भारतीय नागरिक सुरक्षा संहिता, 2023 की धारा 480'); case names may stay "
                 "in English. Placeholders are written [भरें: what is needed].")
    else:
        text += " Placeholders are written [TO BE FILLED: what is needed]."
    return text


def header(fid: str, lang: str, details: dict | None = None) -> str:
    f = FORMATS[fid]
    return "\n".join(fill(f, [f["court_line"][lang]] + f["title"][lang], details, lang))
