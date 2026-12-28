"""Everyday documents: a general affidavit and a vakalatnama for any court, and a rent agreement, an MoU and powers of
attorney among the agreements.

Provisions cited were read from the library's text: Code of Civil Procedure, 1908, Order III Rules 1, 2 and 4 and Order
XIX Rules 1 and 3; Notaries Act, 1952, s. 8(1)(a) and (e); Indian Contract Act, 1872, ss. 182, 201-204, 226 and 237;
Transfer of Property Act, 1882, ss. 54, 105-108; Registration Act, 1908, ss. 17, 32, 33 and 49. The stamp duty on a power
of attorney, an affidavit or a vakalatnama, and any advocates' welfare fund stamp, differ from State to State and are not
stated here.
"""

from .formats_agreements import _D, _G, _N, CONF, _F, _agreement


def _P(en, hi):
    return {"en": en, "hi": hi}


_ANY = _P("IN THE COURT OF [TO BE FILLED: name of the court], [TO BE FILLED: place]",
          "न्यायालय [भरें: न्यायालय का नाम], [भरें: स्थान]")
_CASE = _P(["[TO BE FILLED: case type] No. ____ of ______", "[TO BE FILLED] ... Petitioner / Plaintiff / Applicant", "Versus",
            "[TO BE FILLED] ... Respondent / Defendant / Opposite Party"],
           ["[भरें: वाद का प्रकार] संख्या ____ वर्ष ______", "[भरें] ... याची / वादी / प्रार्थी", "बनाम",
            "[भरें] ... प्रत्यर्थी / प्रतिवादी / विपक्षी"])

COURT_DOCS = {
    "affidavit_general": {
        "court": "DISTRICT", "courts": ["DISTRICT", "HC"], "group": "Civil", "group_by_court": {"HC": "Civil (High Court)"},
        "plain": True, "party": _P("Deponent", "शपथकर्ता"),
        "label": _P("Affidavit (general, in support or of facts)", "शपथ पत्र (सामान्य)"),
        "court_line": _ANY,
        "title": _P(_CASE["en"] + ["", "AFFIDAVIT", "",
                                   "I, [TO BE FILLED: name], [TO BE FILLED: son / daughter / wife] of [TO BE FILLED], aged about "
                                   "[TO BE FILLED] years, [TO BE FILLED: occupation], resident of [TO BE FILLED: full address], "
                                   "do hereby solemnly affirm and state as under:"],
                    _CASE["hi"] + ["", "शपथ पत्र", "",
                                   "मैं, [भरें: नाम], [भरें: पुत्र / पुत्री / पत्नी] [भरें], आयु लगभग [भरें] वर्ष, [भरें: व्यवसाय], "
                                   "निवासी [भरें: पूरा पता], सत्यनिष्ठा से प्रतिज्ञान करता / करती हूँ कि:"]),
        "sections": [
            ("1. Deponent's capacity", "who the deponent is in the case (party, authorised signatory, guardian) and that he or "
             "she knows the facts and is competent to swear this affidavit",
             "1. शपथकर्ता की स्थिति", "प्रकरण में शपथकर्ता कौन है तथा तथ्यों की जानकारी होने से शपथ हेतु सक्षम है"),
            ("2. Facts", "numbered paragraphs of facts within the deponent's own knowledge; on an interlocutory application, "
             "statements of belief only with their grounds (CPC Order XIX Rule 3)",
             "2. तथ्य", "शपथकर्ता की निजी जानकारी के तथ्य, क्रमांकित अनुच्छेदों में; अंतरिम प्रार्थना पत्र में विश्वास के कथन केवल आधार सहित"),
            ("3. Documents", "the documents annexed, each as a true copy of the original, marked Annexure A-1, A-2 ...",
             "3. दस्तावेज़", "संलग्न दस्तावेज़ मूल की सत्य प्रतिलिपि के रूप में, अनुलग्नक अ-1, अ-2 ..."),
        ],
        "closing": _P(["", "                                                    DEPONENT", "", "VERIFICATION", "",
                       "Verified at [TO BE FILLED: place] on this [TO BE FILLED: date] that the contents of paragraphs "
                       "[TO BE FILLED] of the above affidavit are true and correct to my own knowledge, those of paragraphs "
                       "[TO BE FILLED] are based on information believed to be true, no part of it is false and nothing "
                       "material has been concealed therefrom.", "",
                       "                                                    DEPONENT", "",
                       "(Identified by: [TO BE FILLED: advocate's name, enrolment no.])", "",
                       "Solemnly affirmed and signed before me by the deponent, who is identified / personally known to me, "
                       "on [TO BE FILLED: date] at [TO BE FILLED: place].", "",
                       "[TO BE FILLED: Notary / Oath Commissioner - name, registration no., seal]"],
                      ["", "                                                    शपथकर्ता", "", "सत्यापन", "",
                       "मैं शपथकर्ता सत्यापित करता / करती हूँ कि उपरोक्त शपथ पत्र के अनुच्छेद [भरें] की बातें मेरे निजी ज्ञान में "
                       "सत्य एवं सही हैं, अनुच्छेद [भरें] की बातें प्राप्त जानकारी पर आधारित हैं जिन्हें मैं सत्य मानता / मानती हूँ, "
                       "इसका कोई अंश असत्य नहीं है और कोई तथ्य छिपाया नहीं गया है। सत्यापित किया गया [भरें: स्थान] में, "
                       "दिनांक [भरें]।", "", "                                                    शपथकर्ता", "",
                       "(पहचानकर्ता: [भरें: अधिवक्ता का नाम, नामांकन संख्या])", "",
                       "शपथकर्ता ने, जिसकी पहचान की गई / जो मुझे व्यक्तिगत रूप से ज्ञात है, मेरे समक्ष दिनांक [भरें] को [भरें: स्थान] "
                       "में प्रतिज्ञान कर हस्ताक्षर किए।", "", "[भरें: नोटरी / शपथ आयुक्त - नाम, पंजीयन संख्या, मुहर]"]),
        "notes": _P(["Keep an affidavit to facts the deponent can prove of his or her own knowledge; on an interlocutory "
                     "application, statements of belief may be made if their grounds are stated (CPC Order XIX Rule 3(1)). "
                     "Hearsay, argument and extracts from documents can cost the party filing it (Rule 3(2)).",
                     "A court may order a fact to be proved by affidavit (Order XIX Rule 1).",
                     "A notary may take an affidavit (Notaries Act, 1952, s. 8(1)(e)); an Oath Commissioner appointed by the "
                     "court may also do so. Check the court's rule on who may attest, the stamp or court fee on the "
                     "affidavit in the State, and the paper and font rules of the court."],
                    ["शपथ पत्र में वही तथ्य लिखें जो शपथकर्ता निजी ज्ञान से सिद्ध कर सके; अंतरिम प्रार्थना पत्र में विश्वास के कथन "
                     "आधार सहित (सि.प्र.सं. आदेश 19 नियम 3(1))। सुनी-सुनाई बातें व तर्क लिखने पर खर्च लग सकता है (नियम 3(2))।",
                     "न्यायालय किसी तथ्य को शपथ पत्र से सिद्ध करने का आदेश दे सकता है (आदेश 19 नियम 1)।",
                     "नोटरी शपथ पत्र ले सकता है (नोटरी अधिनियम, 1952, धारा 8(1)(ङ)); न्यायालय द्वारा नियुक्त शपथ आयुक्त भी। "
                     "राज्य में स्टाम्प / न्यायालय शुल्क और न्यायालय के कागज़ व फ़ॉन्ट नियम जाँचें।"]),
    },
    "vakalatnama": {
        "court": "DISTRICT", "courts": ["DISTRICT", "HC"], "group": "Civil", "group_by_court": {"HC": "Civil (High Court)"},
        "plain": True, "party": _P("Client", "पक्षकार"),
        "label": _P("Vakalatnama (appointment of advocate)", "वकालतनामा"),
        "court_line": _ANY,
        "title": _P(_CASE["en"] + ["", "VAKALATNAMA", "",
                                   "I / We, [TO BE FILLED: name(s) of the party, and for a company or firm the authorised signatory], "
                                   "the [TO BE FILLED: Petitioner / Plaintiff / Respondent / Defendant / Applicant] in the above "
                                   "matter, do hereby appoint and retain [TO BE FILLED: name(s) of the advocate(s), enrolment no(s).], "
                                   "Advocate(s), to appear, plead and act for me / us in the above matter and in all proceedings "
                                   "arising from it in this Court, and for that purpose:"],
                    _CASE["hi"] + ["", "वकालतनामा", "",
                                   "मैं / हम, [भरें: पक्षकार का नाम; कंपनी या फर्म हेतु प्राधिकृत हस्ताक्षरकर्ता], उपरोक्त प्रकरण में "
                                   "[भरें: याची / वादी / प्रत्यर्थी / प्रतिवादी / प्रार्थी], एतद्द्वारा [भरें: अधिवक्ता का नाम, नामांकन "
                                   "संख्या], अधिवक्ता को उपरोक्त प्रकरण तथा उससे उत्पन्न इस न्यायालय की समस्त कार्यवाहियों में मेरी / हमारी "
                                   "ओर से उपस्थित होने, पैरवी करने एवं कार्य करने हेतु नियुक्त करता / करती / करते हैं, और इस हेतु:"]),
        "sections": [
            ("1. Authority", "to appear, plead and act; to file, sign and verify pleadings, applications, affidavits, appeals "
             "and petitions; to file and take back documents; to deposit and withdraw money with a receipt; to obtain copies; "
             "to compromise or withdraw only with the client's written consent",
             "1. प्राधिकार", "उपस्थित होना, पैरवी व कार्य करना; अभिवचन, प्रार्थना पत्र, शपथ पत्र, अपील दाखिल करना; दस्तावेज़ "
             "दाखिल व वापस लेना; राशि जमा व रसीद सहित प्राप्त करना; प्रतिलिपि लेना; समझौता या वापसी केवल लिखित सहमति से"),
            ("2. Other advocates and costs", "to engage another advocate where needed; the client to pay the fees and "
             "costs agreed; the advocate may retire on reasonable notice if the fees are not paid",
             "2. अन्य अधिवक्ता व खर्च", "आवश्यकता पर अन्य अधिवक्ता नियुक्त करना; तय शुल्क व खर्च पक्षकार देगा; भुगतान न होने पर "
             "उचित सूचना देकर अधिवक्ता हट सकता है"),
            ("3. Ratification", "the client ratifies all acts done by the advocate under this vakalatnama",
             "3. अनुसमर्थन", "इस वकालतनामे के अधीन अधिवक्ता द्वारा किए गए सभी कार्य पक्षकार को मान्य"),
        ],
        "closing": _P(["", "IN WITNESS WHEREOF I / we have signed this vakalatnama on [TO BE FILLED: date] at [TO BE FILLED: place].", "",
                       "Signature of the client(s): ____________________", "",
                       "Accepted.", "Signature of the advocate(s): ____________________",
                       "Name, enrolment no., address for service, phone and e-mail: [TO BE FILLED]", "",
                       "[TO BE FILLED: advocates' welfare fund stamp / court fee as required in the State]"],
                      ["", "साक्ष्य में मैंने / हमने यह वकालतनामा दिनांक [भरें] को [भरें: स्थान] में हस्ताक्षरित किया।", "",
                       "पक्षकार के हस्ताक्षर: ____________________", "",
                       "स्वीकार।", "अधिवक्ता के हस्ताक्षर: ____________________",
                       "नाम, नामांकन संख्या, तामील का पता, फ़ोन व ई-मेल: [भरें]", "",
                       "[भरें: राज्य में आवश्यक अधिवक्ता कल्याण निधि स्टाम्प / न्यायालय शुल्क]"]),
        "notes": _P(["No pleader can act for a party unless appointed by a document in writing signed by the party (or a "
                     "recognized agent or a person authorised by a power of attorney); the appointment is filed in court and "
                     "stays in force until ended with the court's leave, or until the client or pleader dies, or the "
                     "proceedings end - including review, appeal and copy applications (CPC Order III Rule 4).",
                     "A holder of a power of attorney authorising appearances is a recognized agent (Order III Rule 2).",
                     "The advocates' welfare fund stamp, court fee and the form of the vakalatnama differ by State and court; "
                     "use the court's printed form where it insists on one."],
                    ["पक्षकार द्वारा हस्ताक्षरित लिखित दस्तावेज़ से नियुक्ति के बिना कोई अधिवक्ता कार्य नहीं कर सकता; नियुक्ति "
                     "न्यायालय में दाखिल होती है और न्यायालय की अनुमति से समाप्ति, पक्षकार या अधिवक्ता की मृत्यु या कार्यवाही "
                     "समाप्त होने तक प्रभावी रहती है (सि.प्र.सं. आदेश 3 नियम 4)।",
                     "उपस्थिति हेतु मुख्तारनामा धारक मान्यता प्राप्त अभिकर्ता है (आदेश 3 नियम 2)।",
                     "अधिवक्ता कल्याण निधि स्टाम्प, न्यायालय शुल्क व प्रारूप राज्य व न्यायालय अनुसार भिन्न हैं; जहाँ न्यायालय का मुद्रित "
                     "प्रारूप अनिवार्य हो वहाँ वही प्रयोग करें।"]),
        "prayer_formula": False,
    },
}


# ---------------- Agreements (forum AGREEMENT) ----------------
def _poa(key_label: str, title: str, special: bool) -> dict:
    powers = (("Powers granted", "the one transaction or matter only, described precisely (e.g. to present the named "
               "document for registration, to appear in the named case, to sign the named agreement), and each act the "
               "Attorney may do for it") if special else
              ("Powers granted", "the classes of acts, each in its own numbered sub-clause: manage and let property, collect "
               "rent and dues, operate the named bank accounts, deal with government offices, appear before courts and "
               "authorities and engage advocates, sign and present documents; anything excluded stated plainly"))
    f = _agreement(
        "Powers of attorney", key_label, title, "Principal", "Attorney", [
            ("RECITALS", "why the Principal appoints the Attorney (absence, age, convenience) and the property or matter concerned"),
            ("Appointment", "the Principal appoints the Attorney as true and lawful attorney to act in the Principal's name"),
            powers,
            ("Limits", "acts the Attorney may not do without fresh written consent (e.g. sell, mortgage or gift immovable "
             "property, borrow); no delegation unless allowed"),
            ("Accounts and duties", "the Attorney to act in good faith, keep accounts and hand over money received"),
            ("Ratification", "the Principal ratifies acts lawfully done under this power"),
            ("Duration and revocation", "the period, if any; revocable by the Principal by written notice (Indian Contract "
             "Act, 1872, ss. 201, 203), unless the Attorney has an interest in the property (s. 202) [VERIFY]; ends on the "
             "Principal's death or unsoundness of mind (s. 201)"),
            ("SCHEDULE - PROPERTY OR MATTER", "the property (address, survey or khasra no.) or the case or account concerned"),
        ],
        [_F("matter", "Property or matter", "e.g. Flat 12, Shanti Apartments, Pune; or Suit No. 45/2026 at Pune"),
         _F("powers", "Powers to give", "e.g. to let the flat, collect rent, pay society dues and taxes")],
        ["An agent is a person employed to do any act for another or to represent another in dealings with third persons "
         "(Indian Contract Act, 1872, s. 182). Acts within the authority bind the Principal as if done in person (s. 226), "
         "and so may acts the Principal led third persons to believe were authorised (s. 237).",
         "Agency ends by revocation, renunciation, completion, death or unsoundness of mind of either, or the Principal's "
         "insolvency (s. 201); it cannot be revoked to the prejudice of an Attorney who has an interest in the property (s. "
         "202), nor after the authority is partly exercised as to acts already done (s. 204).",
         "To present a document for registration, a power of attorney must be executed before and authenticated by the "
         "Registrar or Sub-Registrar where the Principal lives (or as s. 33(1)(b)-(c) provide for other places) "
         "(Registration Act, 1908, ss. 32, 33).",
         "A power of attorney does not transfer ownership: sale of immovable property worth Rs 100 or more needs a "
         "registered sale deed (Transfer of Property Act, 1882, s. 54). A power of attorney that itself creates or "
         "transfers an interest in immovable property needs registration (Registration Act, ss. 17, 49) [VERIFY].",
         "A notary may attest its execution (Notaries Act, 1952, s. 8(1)(a)). Stamp duty on a power of attorney is fixed "
         "by the State's Stamp Act and differs for special, general and consideration-bearing powers: check it.",
         "A power of attorney cannot be signed electronically (Information Technology Act, 2000, First Schedule)."],
        ai_note="This is a deed by the Principal alone, not a contract: write it in the first person of the Principal "
                "('I hereby appoint ...', 'my Attorney') and give the Attorney no obligations beyond those in 'Accounts and "
                "duties'. No arbitration or dispute clause.")
    lines = ["KNOW ALL PERSONS BY THESE PRESENTS that I, {p1}, {p1_details} (the \"Principal\"), do hereby appoint, nominate "
             "and constitute {p2}, {p2_details} (the \"Attorney\"), as my true and lawful attorney to do the acts set out "
             "below in my name and on my behalf.", "Executed at {place} on {date}."]
    f["title"] = {"en": lines}
    f["closing"] = {"en": ["IN WITNESS WHEREOF I have signed this " + title + " at {place} on {date}.", "",
                           "Signature of the Principal ({p1}): ____________________", "",
                           "Accepted: signature of the Attorney ({p2}): ____________________", "",
                           "WITNESSES:", "1. Signature: ____________________  Name and address: ____________________",
                           "2. Signature: ____________________  Name and address: ____________________", "",
                           "[Attested by a notary / authenticated by the Sub-Registrar where required]"]}
    # the common agreement notes (arbitration, s. 74 ...) do not fit a power of attorney: keep only its own notes
    f["notes"] = {"en": f["notes"]["en"][:6]}
    return f


EVERYDAY_AGREEMENTS = {
    "agr_rent": _agreement(
        "Property", "Rent agreement (lease of a house or flat)", "Rent Agreement", "Lessor", "Lessee", [
            ("RECITALS", "the Lessor owns the Premises; the Lessee wishes to take them on rent for residence"),
            ("Definitions", "Premises, Term, Rent, Security Deposit"),
            ("Lease and term", "lease of the Premises for the Term from the start date (Transfer of Property Act, 1882, s. "
             "105); renewal only in writing"),
            ("Rent, due date and increase", "monthly rent, due date, mode of payment, receipt; increase on renewal as agreed"),
            ("Security deposit", "amount; interest-free; refund on handover less lawful dues, within the agreed days"),
            ("Use and occupation", "residence of the Lessee and family only; no sub-letting or parting with possession; "
             "no illegal or nuisance use; society rules"),
            ("Charges, repairs and maintenance", "electricity, water, maintenance, property tax: who pays; day-to-day "
             "repairs by the Lessee, structural repairs by the Lessor"),
            ("Lessor's access", "inspection on reasonable notice"),
            ("Termination and notice", "notice period for either Party; lock-in, if any; termination for unpaid rent or "
             "breach not cured"),
            ("Handover", "vacant possession in the same condition, fair wear and tear excepted; inventory of fittings"),
            ("Police verification, stamp duty and registration", "tenant verification with the police where required; who "
             "pays stamp duty and registration; registration where the term or the State's law requires it"),
            ("Governing law and jurisdiction", "laws of India; the civil court or rent authority at the place where the "
             "Premises are situated to have exclusive jurisdiction"),
            _N, _G,
            ("SCHEDULE - THE PREMISES AND FITTINGS", "address, floor, area, parking; fittings and fixtures handed over"),
        ],
        [_F("premises", "Premises", "address and area"), _F("term", "Term", "e.g. 11 months from 1 February 2027"),
         _F("rent", "Rent and deposit", "e.g. Rs 25,000 a month by the 5th, deposit Rs 75,000")],
        ["A lease from year to year, for more than one year, or reserving a yearly rent can be made only by a registered "
         "instrument (Transfer of Property Act, 1882, s. 107; Registration Act, 1908, s. 17); an unregistered lease that "
         "needs registration does not affect the property (Registration Act, s. 49) [VERIFY the proviso for collateral "
         "purposes].",
         "Where the agreement is silent, a residential lease is from month to month, ended by fifteen days' notice "
         "(Transfer of Property Act, s. 106): state the notice period.",
         "The Lessor's and Lessee's rights and duties in s. 108 apply unless the agreement says otherwise.",
         "Check the State's rent law (including any law based on the Model Tenancy Act) for registration, the rent "
         "authority and the limit on the security deposit. In Maharashtra, leave and licence agreements must be "
         "registered: use the leave and licence format there."],
        ai_note="This is a residential lease between individuals: keep it short and plain; no arbitration clause unless the "
                "details ask for one - disputes go to the court or rent authority with jurisdiction over the Premises.",
        individual2=True),
    "agr_mou": _agreement(
        "Commercial (goods)", "Memorandum of understanding (MoU)", "Memorandum of Understanding", "First Party", "Second Party", [
            ("RECITALS", "who the Parties are and the project or relationship they are exploring"),
            ("Purpose and scope", "what the Parties intend to do together and what is outside it"),
            ("Roles and contributions", "what each Party will provide: people, money, technology, premises"),
            ("Steps and timelines", "milestones towards a definitive agreement"),
            ("Costs", "each Party bears its own costs unless agreed"),
            ("Binding and non-binding parts", "which clauses bind (confidentiality, exclusivity if any, costs, governing law "
             "and disputes, termination) and that the rest record intent only and create no obligation to conclude a deal"),
            CONF,
            ("Exclusivity", "only if agreed: period and scope; otherwise none"),
            ("Term and termination", "valid until the definitive agreement or the date fixed; either Party may end it by "
             "written notice"),
            _D, _N, _G,
        ],
        [_F("purpose", "Purpose", "e.g. a joint bid for the Pune Metro signage tender")],
        ["Say plainly which clauses are binding. Whether an MoU is a contract depends on its words and the Parties' "
         "intention, not its name [VERIFY].",
         "If the MoU is meant to bind on the main terms, use the full agreement format instead."]),
    "agr_poa_special": _poa("Special power of attorney (one matter)", "Special Power of Attorney", True),
    "agr_poa_general": _poa("General power of attorney", "General Power of Attorney", False),
}

# A rent agreement is usually between two individuals: heirs, not successors, and each signs in person.
_HEIRS = "which expression shall, unless repugnant to the context, include his or her heirs, legal representatives and assigns"
EVERYDAY_AGREEMENTS["agr_rent"]["title"] = {"en": [
    'This Rent Agreement (the "Agreement") is made at {place} on {date}', "BETWEEN",
    f'{{p1}}, {{p1_details}} (the "Lessor", {_HEIRS}) of the ONE PART;', "AND",
    f'{{p2}}, {{p2_details}} (the "Lessee", {_HEIRS}) of the OTHER PART.',
    'The Lessor and the Lessee are each a "Party" and together the "Parties".']}
EVERYDAY_AGREEMENTS["agr_rent"]["closing"] = {"en": [
    "IN WITNESS WHEREOF the Parties have signed this Agreement on the date and at the place first written above.", "",
    "Signed by the said {p1} (Lessor)", "Signature: ____________________", "",
    "Signed by the said {p2} (Lessee)", "Signature: ____________________", "",
    "WITNESSES:", "1. Signature: ____________________  Name and address: ____________________",
    "2. Signature: ____________________  Name and address: ____________________"]}

EVERYDAY_GROUP_HI = {"Powers of attorney": "मुख्तारनामा"}
