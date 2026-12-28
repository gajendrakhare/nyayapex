"""Industry packs for agreements: what each sector adds to an agreement drafted or reviewed under Indian law.

A pack gives (1) clause guidance added to the AI's drafting instructions, (2) points to check before signing, and
(3) review checks run with the agreement-review checklist. Every provision cited was read from the library's text:
Drugs and Cosmetics Act, 1940 (s. 18); Food Safety and Standards Act, 2006 (ss. 27, 31); Legal Metrology Act, 2009
(s. 18); Real Estate (Regulation and Development) Act, 2016 (ss. 3, 13); Water (Prevention and Control of Pollution)
Act, 1974 (s. 25); Air (Prevention and Control of Pollution) Act, 1981 (s. 21); Information Technology Act, 2000
(s. 70B); Payment and Settlement Systems Act, 2007 (s. 4); Banking Regulation Act, 1949 (s. 35); SEBI Act, 1992 (s. 12);
Consumer Protection Act, 2019 (ss. 84, 94); Clinical Establishments (Registration and Regulation) Act, 2010 (s. 11);
Telecommunications Act, 2023 (s. 3); OSH Code, 2020 (s. 47); DPDP Act, 2023 (s. 8). Regulators' directions and rules
that are not in the library are marked [VERIFY]: check the current text before relying on them.
"""

import re


def _C(id_: str, title: str, law: str, need: str, advice: str, miss: str = "check") -> dict:
    return {"id": id_, "title": title, "law": law, "need": need, "miss": miss, "advice": advice}


PACKS: dict[str, dict] = {
    "it": {
        "label": "IT, software & SaaS",
        "match": r"\b(it|ites|software|saas|tech|technology|cloud|app|digital|data)\b",
        "draft": "Add: information security (reasonable security safeguards for personal data, Digital Personal Data Protection "
                 "Act, 2023, s. 8(5), and notice of a breach, s. 8(6)); reporting of cyber incidents to CERT-In as its "
                 "directions under the Information Technology Act, 2000, s. 70B require [VERIFY the current reporting time]; "
                 "ownership of source code or a source code escrow; open-source components and their licences; data location, "
                 "back-up and return of data at the end; acceptable use.",
        "notes": ["Personal data: the client stays responsible for processing done on its behalf (DPDP Act, 2023, s. 8(1)); "
                  "a processor may be engaged only under a valid contract (s. 8(2)).",
                  "Cyber incidents: CERT-In is the national agency for incident response (IT Act, 2000, s. 70B); check its "
                  "current directions for the reporting time and the logs to keep.",
                  "Say who owns the source code, and list open-source components with their licences."],
        "checks": [_C("it_security", "Information security", "DPDP Act, 2023, s. 8(5)", r"information security|security (safeguards|measures|controls|practices)",
                      "Add the security measures the provider must keep, audits or certificates, and notice of any breach."),
                   _C("it_incident", "Cyber incident reporting", "IT Act, 2000, s. 70B", r"cert-?in|incident",
                      "Add reporting of cyber incidents to the client at once and to CERT-In as its directions require."),
                   _C("it_source", "Source code and open source", "", r"source code|open[- ]source",
                      "Say who owns the source code, whether it is escrowed, and which open-source components are used.")],
    },
    "pharma": {
        "label": "Pharmaceuticals & medical devices",
        "match": r"pharma|drug|medic(ine|al device)|cosmetic|api manufactur|formulation",
        "draft": "Add: each party holds and keeps valid the licences it needs, with licence numbers in the Schedule - no "
                 "person may manufacture for sale or distribution, sell, stock, exhibit or offer for sale or distribute a drug "
                 "or cosmetic except under a licence (Drugs and Cosmetics Act, 1940, s. 18(c)); no drug or cosmetic that is not "
                 "of standard quality, or is misbranded, adulterated or spurious (s. 18(a)); storage and transport conditions "
                 "(temperature, cold chain); batch records and traceability; product recall; complaints and adverse event "
                 "reporting [VERIFY the current pharmacovigilance rules]; a quality agreement; medical devices under the "
                 "Medical Devices Rules, 2017 [VERIFY].",
        "notes": ["Ask for each party's drug licence numbers and validity, and keep copies (Drugs and Cosmetics Act, 1940, s. 18(c)).",
                  "Recall, storage conditions and batch traceability should be in the agreement, not only in SOPs.",
                  "Marketing and promotion: check the current code of marketing practices for pharmaceuticals [VERIFY]."],
        "checks": [_C("ph_licence", "Drug licences", "Drugs and Cosmetics Act, 1940, s. 18(c)", r"drug licen[cs]e|licen[cs]e (no|number)|form 2\d|wholesale licen",
                      "No manufacture, sale, stocking or distribution of a drug or cosmetic except under a licence: add each party's licence and its validity."),
                   _C("ph_recall", "Product recall", "", r"recall", "Add who decides and pays for a recall, and the time to act."),
                   _C("ph_storage", "Storage and transport", "", r"storage|\bstored?\b|cold chain|temperature",
                      "Add storage and transport conditions and who is liable if they are breached."),
                   _C("ph_quality", "Standard quality", "Drugs and Cosmetics Act, 1940, s. 18(a)", r"standard quality|spurious|adulterated|misbranded|quality agreement",
                      "Add a warranty that the products are of standard quality and not misbranded, adulterated or spurious.")],
    },
    "food": {
        "label": "Food, beverages & FMCG",
        "match": r"food|beverage|fmcg|dairy|bakery|restaurant|packaged|consumer goods|snack",
        "draft": "Add: each party's FSSAI licence or registration number - no food business may be started or carried on "
                 "except under a licence, petty operators being registered instead (Food Safety and Standards Act, 2006, "
                 "s. 31); the split of liability that s. 27 sets (the manufacturer or packer for food that does not meet the "
                 "Act; the wholesaler or distributor for food supplied after expiry, stored or supplied against the "
                 "manufacturer's safety instructions, unsafe or misbranded); shelf life, near-expiry and expired stock; "
                 "recall; declarations on pre-packaged commodities (Legal Metrology Act, 2009, s. 18).",
        "notes": ["Take both parties' FSSAI licence or registration numbers (FSS Act, 2006, s. 31).",
                  "A distributor is liable for food supplied after expiry or stored against the manufacturer's safety instructions "
                  "(FSS Act s. 27(2)): the agreement should say who takes back near-expiry stock.",
                  "Pre-packaged goods must carry the prescribed declarations (Legal Metrology Act, 2009, s. 18)."],
        "checks": [_C("fd_licence", "FSSAI licence", "Food Safety and Standards Act, 2006, s. 31", r"fssai|food safety|food licen",
                      "Add each party's FSSAI licence or registration number and a duty to keep it valid."),
                   _C("fd_expiry", "Expiry and shelf life", "Food Safety and Standards Act, 2006, s. 27", r"expir|shelf[- ]life|best before",
                      "Say who bears near-expiry and expired stock; the distributor is liable for food supplied after expiry."),
                   _C("fd_lm", "Packaged commodity declarations", "Legal Metrology Act, 2009, s. 18", r"legal metrology|net quantity|mrp|retail sale price|declaration",
                      "Add that packages carry the declarations the Legal Metrology rules prescribe, and who is responsible.")],
    },
    "manufacturing": {
        "label": "Manufacturing & industrial",
        "match": r"manufactur|factory|plant|industrial|chemical|steel|textile|auto(motive)?|engineering|cement",
        "draft": "Add: consents of the State Pollution Control Board to establish and operate (Water (Prevention and Control of "
                 "Pollution) Act, 1974, s. 25; Air (Prevention and Control of Pollution) Act, 1981, s. 21) and compliance with "
                 "them; occupational safety and health (OSH Code, 2020); the contractor's licence for any contract labour "
                 "(s. 47); quality standards and BIS certification where a Quality Control Order applies [VERIFY]; EHS audits; "
                 "insurance.",
        "notes": ["Check the Pollution Control Board consents of the party that runs the plant (Water Act s. 25; Air Act s. 21).",
                  "Contract labour needs a licensed contractor (OSH Code, 2020, s. 47).",
                  "Check whether a BIS Quality Control Order covers the product."],
        "checks": [_C("mf_consent", "Pollution Control Board consents", "Water Act, 1974, s. 25; Air Act, 1981, s. 21", r"consent to (establish|operate)|pollution control board|environment",
                      "Add a warranty that the plant holds and complies with the Board's consents."),
                   _C("mf_safety", "Safety and health", "OSH Code, 2020", r"safety|occupational|ehs",
                      "Add compliance with safety and health law and EHS rules at the site.")],
    },
    "finance": {
        "label": "Banking, NBFC, fintech & insurance",
        "match": r"bank|nbfc|fintech|financ|insur|payment|lending|loan|securit|broker|wealth|credit",
        "draft": "Add the clauses a regulated client needs [VERIFY against the current RBI, SEBI or IRDAI outsourcing "
                 "directions]: the regulator's and the client's right to audit and inspect the provider's records (RBI may "
                 "inspect a bank's books and accounts, Banking Regulation Act, 1949, s. 35); confidentiality of customer "
                 "information; business continuity and disaster recovery; data location; sub-contracting only with consent; "
                 "termination at the regulator's direction. For a payment system, the authorisation under the Payment and "
                 "Settlement Systems Act, 2007, s. 4; for a securities intermediary, registration under the SEBI Act, 1992, s. 12.",
        "notes": ["A regulated client's outsourcing must follow its regulator's current directions [VERIFY]: audit and inspection "
                  "rights, confidentiality, business continuity, and no sub-contracting without consent.",
                  "Operating a payment system needs RBI's authorisation (Payment and Settlement Systems Act, 2007, s. 4).",
                  "A securities market intermediary must be registered with SEBI (SEBI Act, 1992, s. 12)."],
        "checks": [_C("fi_audit", "Audit and inspection rights", "Banking Regulation Act, 1949, s. 35", r"audit|inspect",
                      "Add the client's and the regulator's right to audit and inspect the provider's records and premises."),
                   _C("fi_reg", "Regulator's directions", "", r"reserve bank|\brbi\b|\bsebi\b|irdai|regulator",
                      "Add compliance with the regulator's directions and termination if the regulator so directs."),
                   _C("fi_bcp", "Business continuity", "", r"business continuity|disaster recovery|\bbcp\b",
                      "Add a business continuity and disaster recovery plan, tested at intervals."),
                   _C("fi_sub", "Sub-contracting", "", r"sub-?contract",
                      "Allow sub-contracting only with prior written consent, the provider remaining liable.")],
    },
    "real_estate": {
        "label": "Real estate & construction",
        "match": r"real estate|construction|builder|developer|infra|property|housing|apartment",
        "draft": "Add: the RERA registration number of the project - no promoter may advertise, market, book or sell in a "
                 "project without registering it (Real Estate (Regulation and Development) Act, 2016, s. 3); for a sale of an "
                 "apartment or plot, the agreement for sale in the form the State's rules prescribe, entered into and "
                 "registered before more than ten per cent of the cost is taken (s. 13); approvals and sanctioned plans; "
                 "construction schedule; defect liability; for works contracts, labour and safety compliance on site.",
        "notes": ["Check the project's RERA registration (RERA s. 3).",
                  "No more than ten per cent of the cost may be taken before a written agreement for sale is signed and "
                  "registered, and the agreement must follow the State's prescribed form (RERA s. 13)."],
        "checks": [_C("re_reg", "RERA registration", "RERA, 2016, s. 3", r"\brera\b|real estate regulatory",
                      "Add the project's RERA registration number."),
                   _C("re_advance", "Advance before the agreement for sale", "RERA, 2016, s. 13", r"agreement for sale",
                      "Not more than ten per cent of the cost may be taken before a registered agreement for sale in the prescribed form.")],
    },
    "ecommerce": {
        "label": "E-commerce & retail",
        "match": r"e-?commerce|marketplace|online (store|retail|platform)|retail|d2c",
        "draft": "Add: compliance with the measures under the Consumer Protection Act, 2019, s. 94 and the Consumer Protection "
                 "(E-Commerce) Rules, 2020 [VERIFY the current rules]: seller details shown to buyers, a grievance officer, "
                 "returns, refunds and cancellation, no unfair trade practice; product liability split between manufacturer, "
                 "seller and platform (s. 84 and the sections after it); declarations on pre-packaged goods (Legal Metrology "
                 "Act, 2009, s. 18); customers' personal data (DPDP Act, 2023).",
        "notes": ["Check the current Consumer Protection (E-Commerce) Rules for the duties of the platform and the seller [VERIFY].",
                  "Product liability: the manufacturer is liable for defects (Consumer Protection Act, 2019, s. 84); say who indemnifies whom."],
        "checks": [_C("ec_grievance", "Grievance redressal", "Consumer Protection Act, 2019, s. 94", r"grievance",
                      "Add the grievance officer and the time to resolve consumer complaints."),
                   _C("ec_returns", "Returns and refunds", "", r"return|refund|cancel",
                      "Add returns, refunds and cancellation terms and who bears their cost.")],
    },
    "healthcare": {
        "label": "Hospitals, clinics & diagnostics",
        "match": r"hospital|clinic|diagnostic|healthcare|nursing home|pathology|laborator",
        "draft": "Add: registration of the clinical establishment (Clinical Establishments (Registration and Regulation) Act, "
                 "2010, s. 11, where the State has adopted it, or the State's own law [VERIFY]); qualified and registered "
                 "staff; patient records and their confidentiality (DPDP Act, 2023); biomedical waste handling [VERIFY the "
                 "current rules]; insurance.",
        "notes": ["Check the establishment's registration under the Clinical Establishments Act, 2010 (s. 11) or the State's law.",
                  "Patient data is personal data: add confidentiality, security and breach notice."],
        "checks": [_C("hc_reg", "Registration of the establishment", "Clinical Establishments Act, 2010, s. 11", r"clinical establishment|registration",
                      "Add the establishment's registration and a duty to keep it valid."),
                   _C("hc_patient", "Patient confidentiality", "DPDP Act, 2023, s. 8", r"patient[^.;]{0,60}(confidential|privacy|data)|medical records",
                      "Add confidentiality and security of patient records.")],
    },
    "telecom": {
        "label": "Telecom & internet services",
        "match": r"telecom|\bisp\b|internet service|network operator|broadband",
        "draft": "Add: the authorisation the provider holds to provide telecommunication services or run the network "
                 "(Telecommunications Act, 2023, s. 3) and its conditions; compliance with directions of the Government "
                 "[VERIFY the current rules]; service levels and network security.",
        "notes": ["Providing telecommunication services or running a network needs an authorisation (Telecommunications Act, 2023, s. 3)."],
        "checks": [_C("tc_auth", "Telecom authorisation", "Telecommunications Act, 2023, s. 3", r"authori[sz]ation|licen[cs]e",
                      "Add the provider's authorisation and a warranty that it stays valid.")],
    },
}


def find(industry: str | None) -> str | None:
    """The pack for what the user wrote: its key, its label, or words that match it."""
    s = (industry or "").strip()
    if not s:
        return None
    for k, p in PACKS.items():
        if s.lower() in (k, p["label"].lower()):
            return k
    return next((k for k, p in PACKS.items() if re.search(p["match"], s, re.I)), None)


def listing() -> list[dict]:
    return [{"key": k, "label": p["label"], "notes": p["notes"]} for k, p in PACKS.items()]
