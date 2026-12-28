"""Agreements a company signs: employment, confidentiality, IP, distribution, supply, services, recruitment, software
and premises. Merged into district_formats.FORMATS under the forum "AGREEMENT".

These are not court documents: there is no opening, prayer, signature block or verification. The fixed parts are the
title, the description of the parties (filled from the details the user gives) and the execution block with witnesses.
The AI writes only the clauses.

Every provision cited in the notes and the clause guidance was read from the library's text: the Indian Contract Act,
1872 (ss. 27, 28, 73, 74, 205), Specific Relief Act, 1963 (s. 42), Sale of Goods Act, 1930 (ss. 16, 26, 41, 42, 62),
Copyright Act, 1957 (ss. 17, 18, 19, 30, 30A, 52, 57), Patents Act, 1970 (ss. 68, 69), Trade Marks Act, 1999 (ss. 45,
48), Competition Act, 2002 (s. 3), MSMED Act, 2006 (ss. 15, 16), DPDP Act, 2023 (ss. 5-8), Code on Wages, 2019 (ss. 2,
17), Code on Social Security, 2020 (s. 53), OSH Code, 2020 (s. 47), POSH Act, 2013 (s. 4), Consumer Protection Act,
2019 (s. 84), Arbitration and Conciliation Act, 1996 (ss. 7, 12), Commercial Courts Act, 2015 (s. 12A), Indian Stamp
Act, 1899 (s. 35), Registration Act, 1908 (s. 17), Transfer of Property Act, 1882 (s. 107) and Indian Easements Act,
1882 (s. 52). Judgments are cited only where the proposition is settled; check the citation before relying on it.
"""

from .formats_extra import _E, EN, S

# The details asked for every agreement. {token}s in the title and the execution block are filled from them.
def _base(role1: str, role2: str) -> list[dict]:
    return [
        {"key": "p1", "label": f"{role1}: name", "hint": "e.g. ABC Technologies Private Limited"},
        {"key": "p1_details", "label": f"{role1}: description",
         "hint": "e.g. a company under the Companies Act, 2013, CIN ..., registered office at ..., through its authorised signatory Mr/Ms ..."},
        {"key": "p2", "label": f"{role2}: name", "hint": ""},
        {"key": "p2_details", "label": f"{role2}: description",
         "hint": "company: CIN and registered office; individual: parentage, age, address, PAN"},
        {"key": "place", "label": "Place of signing", "hint": "city, State (stamp duty follows the State)"},
        {"key": "date", "label": "Date of agreement", "hint": "e.g. 1 January 2027"},
    ]


INDUSTRY = {"key": "industry", "label": "Industry / sector", "hint": "choose from the list, or type", "list": "industries"}


def _F(key: str, label: str, hint: str = "") -> dict:
    return {"key": key, "label": label, "hint": hint}


def _intro(name: str, role1: str, role2: str, individual2: bool = False) -> list[str]:
    succ = "which expression shall, unless repugnant to the context, include its successors and permitted assigns"
    heirs = "which expression shall, unless repugnant to the context, include his or her heirs and legal representatives"
    return [
        f'This {name} (the "Agreement") is made at {{place}} on {{date}}',
        "BETWEEN",
        f'{{p1}}, {{p1_details}} (the "{role1}", {succ}) of the ONE PART;',
        "AND",
        f'{{p2}}, {{p2_details}} (the "{role2}", {heirs if individual2 else succ}) of the OTHER PART.',
        f'The {role1} and the {role2} are each a "Party" and together the "Parties".',
    ]


def _execution(role1: str, role2: str, individual2: bool = False) -> list[str]:
    second = (["Signed by the said {p2}", "Signature: ____________________"] if individual2 else
              ["For and on behalf of {p2}", "Signature: ____________________", "Name and designation of the authorised signatory: ____________________"])
    return ["IN WITNESS WHEREOF the Parties have signed this Agreement on the date and at the place first written above.", "",
            "For and on behalf of {p1}", "Signature: ____________________",
            "Name and designation of the authorised signatory: ____________________", ""] + second + [
            "", "WITNESSES:", "1. Signature: ____________________  Name and address: ____________________",
            "2. Signature: ____________________  Name and address: ____________________"]


# Points every agreement needs; each format adds its own before these.
COMMON_NOTES = [
    "Stamp duty: pay the duty under the Stamp Act of the State where the agreement is signed, before or at signing (e-stamp "
    "where the State has it). An instrument that is not duly stamped cannot be admitted in evidence or acted upon until the "
    "duty and the penalty are paid (Indian Stamp Act, 1899, s. 35, or the State's own Act).",
    "Arbitration: the clause must be in writing (Arbitration and Conciliation Act, 1996, s. 7). Name the seat. Do not let "
    "one Party alone appoint the sole arbitrator: a person whose relationship with a Party falls in the Seventh Schedule is "
    "ineligible, and the bar can be waived only in writing after the dispute arises (s. 12(5)).",
    "A clause that bars a Party from going to court, or shortens the time to sue, is void to that extent; an arbitration "
    "clause is saved (Indian Contract Act, 1872, s. 28).",
    "A sum fixed for breach is not paid automatically: the court awards reasonable compensation up to that sum (s. 74). "
    "Keep liquidated damages a genuine pre-estimate.",
    "For a commercial suit that does not seek urgent interim relief, pre-institution mediation comes first (Commercial "
    "Courts Act, 2015, s. 12A). Say so in the dispute clause if the Parties choose courts instead of arbitration.",
    "Electronic signatures are valid for this agreement; they are not for documents in the First Schedule to the IT Act, "
    "2000 (s. 1(4)), such as a power of attorney, a will or a contract for the sale of immovable property.",
]

AGREEMENT_AI = (
    "You draft agreements governed by the laws of India, as a first draft for the advocate or in-house counsel in charge. "
    "Write ONLY the clauses: the headings of the skeleton, in order, each starting with its heading exactly as written "
    "before the '->' (the words after '->' only tell you what goes there - never copy them). The title, the description of "
    "the Parties and the execution block with witnesses are added from the standard format: do not write them. Under "
    "RECITALS write lettered paragraphs (A), (B) ... beginning 'WHEREAS' only for the first. Under each numbered heading "
    "write numbered sub-clauses (1.1, 1.2 ...). Define each term once, with an initial capital, and use it the same way "
    "throughout. Plain, precise English: 'shall' for an obligation, 'may' for a right, short sentences, no archaic words, "
    "no repetition. Use only the agreed details and facts supplied; where a commercial term (an amount, a period, a "
    "date, a name) is missing write [TO BE FILLED: what is needed] - never invent one. Every clause must be valid under "
    "Indian law: no restraint on a Party's trade, profession or business after the agreement ends (Indian Contract Act, "
    "1872, s. 27) beyond protecting confidential information and a narrow non-solicitation marked [VERIFY]; no clause that "
    "bars or shortens the time to sue (s. 28) except arbitration; liquidated damages as a genuine pre-estimate with a "
    "cap (s. 74). The dispute clause: governing law India; arbitration under the Arbitration and Conciliation Act, 1996 "
    "with a named seat, a sole arbitrator appointed by both Parties together or failing that under s. 11 - never by one "
    "Party alone. Cite a statute only where the clause relies on it, by its exact name and section; cite no case law. "
    "If the details name an industry, add the clauses that industry needs in India and mark each with [VERIFY], for "
    "example: pharmaceuticals and medical devices - licences under the Drugs and Cosmetics Act, 1940, storage conditions, "
    "batch records and recall; food - FSSAI licence or registration under the Food Safety and Standards Act, 2006, shelf "
    "life and recall; packaged goods - declarations under the Legal Metrology Act, 2009; IT and software - the Digital "
    "Personal Data Protection Act, 2023, information security and incident reporting; banking, insurance or securities "
    "clients - the regulator's outsourcing rules, the regulator's right of audit and customer confidentiality; real "
    "estate - the Real Estate (Regulation and Development) Act, 2016; e-commerce - the Consumer Protection (E-Commerce) "
    "Rules, 2020; a foreign Party - the Foreign Exchange Management Act, 1999. No markdown, no tables, no bullet symbols, "
    "no introduction or closing remarks, no notes to the reader."
)

DISPUTES = S("Governing law and dispute resolution",
             "laws of India; amicable talks for 30 days; then arbitration under the Arbitration and Conciliation Act, 1996, sole "
             "arbitrator appointed jointly or under s. 11, seat and venue at the agreed city, English; courts at the seat for "
             "interim relief")
NOTICES = S("Notices", "every notice under this Agreement in writing, delivered by hand, registered post or courier, or "
                       "e-mail, to the address and e-mail ID of each Party given above (or as later notified in writing); "
                       "when a notice is treated as received; copies of legal notices also to the named officer")
GENERAL = S("General", "entire agreement, amendment only in writing signed by both, assignment only with consent, "
                       "severability, waiver, survival, costs and stamp duty borne by whom, "
                       "counterparts and electronic signatures")


def _agreement(group: str, label: str, title: str, role1: str, role2: str, sections: list, fields: list, notes: list,
               individual2: bool = False, ai_note: str = "") -> dict:
    return {
        "court": "AGREEMENT", "group": group, "langs": EN, "plain": True, "opening": False, "agreement": True,
        "party": _E("Parties"), "label": _E(label), "court_line": _E(title.upper()),
        "title": _E(_intro(title, role1, role2, individual2)), "closing": _E(_execution(role1, role2, individual2)),
        "sections": [S(h, g) for h, g in _number(sections)],
        "fields": _base(role1, role2) + fields + [INDUSTRY],
        "notes": _E(notes + COMMON_NOTES), "ai_note": (AGREEMENT_AI + (" " + ai_note if ai_note else "")),
    }


def _number(sections: list) -> list:
    """Clause numbers are given here, not by hand: RECITALS and SCHEDULE / ANNEXURE headings carry none."""
    out, n = [], 0
    for h, g in sections:
        if h == "RECITALS" or h.startswith(("SCHEDULE", "ANNEXURE")):
            out.append((h, g))
        else:
            n += 1
            out.append((f"{n}. {h}", g))
    return out


_make = _agreement


_D = (DISPUTES[0], DISPUTES[1])
_N = (NOTICES[0], NOTICES[1])
_G = (GENERAL[0], GENERAL[1])
FM = ("Force majeure", "events beyond a Party's reasonable control; prompt written notice; mitigation; obligations other "
      "than payment suspended while the event lasts; either Party may terminate if it lasts beyond the agreed period "
      "(Indian Contract Act, 1872, s. 56)")
CONF = ("Confidentiality", "use only for this Agreement; disclose only to staff and advisers who need to know and are bound "
        "alike; exclusions (public, already known, independently developed, received lawfully); disclosure required by law "
        "with prompt notice; return or destruction at the end; survives for the agreed period")

FORMATS_AGREEMENTS: dict[str, dict] = {
    # ---------------- Employment & HR ----------------
    "agr_employment": _make(
        "Employment & HR", "Employment agreement (appointment with terms)", "Employment Agreement", "Employer", "Employee", [
            ("RECITALS", "the Employer's business; the offer made and accepted; the Employee's qualifications and representations"),
            ("Definitions and interpretation", "Confidential Information, Intellectual Property, Effective Date, Group, Policies"),
            ("Appointment, designation and place of work", "designation, reporting manager, place of work; transfer to another "
             "location or Group company on reasonable notice"),
            ("Commencement and probation", "date of joining; probation period; confirmation in writing; one extension at most"),
            ("Duties and exclusive service", "duties as assigned; full-time service; no other employment, business or "
             "directorship during employment without written consent"),
            ("Working hours, leave and holidays", "hours, weekly off, leave and holidays as per the Policies and the applicable "
             "Shops and Establishments law / OSH Code, 2020"),
            ("Remuneration and benefits", "CTC as in Annexure A; wages paid before the seventh day of the following month "
             "(Code on Wages, 2019, s. 17(1)); only lawful deductions; provident fund, ESI and gratuity under the Code on "
             "Social Security, 2020; tax deducted under the Income-tax Act, 2025; annual review at the Employer's discretion"),
            ("Policies and conduct", "code of conduct, anti-harassment policy and Internal Committee under the POSH Act, "
             "2013, IT and data policies; disciplinary action only after a fair enquiry"),
            ("Confidentiality", "during and after employment; no use for any other purpose; return of material"),
            ("Intellectual property", "work made in the course of employment belongs to the Employer as first owner "
             "(Copyright Act, 1957, s. 17(c)); the Employee assigns in writing all inventions, designs and other rights "
             "(Copyright Act s. 19; Patents Act, 1970, s. 68), worldwide and for the full term of the rights, the salary being "
             "the consideration, and the assignment shall not lapse if a right is not exercised within one year (s. 19(4)); "
             "the Employee will sign documents to record them and will not assert the author's special rights (s. 57) to the "
             "extent the law permits"),
            ("Personal data", "the Employer processes the Employee's personal data for employment purposes (Digital "
             "Personal Data Protection Act, 2023, s. 7(i)); the Employee protects personal data handled at work"),
            ("Conflict of interest and non-solicitation", "no competing activity during employment; after it ends only the "
             "protection of Confidential Information and a narrow non-solicitation of employees and customers for a short "
             "period, marked [VERIFY]; no non-compete after employment (Indian Contract Act, 1872, s. 27)"),
            ("Termination and notice", "notice period for either Party or pay in lieu; termination for misconduct after "
             "enquiry; final dues within two working days of leaving (Code on Wages s. 17(2)); relieving and experience letters"),
            ("Return of property and handover", "laptop, ID card, documents, data and passwords returned; handover of work"),
            ("Governing law and jurisdiction", "laws of India; courts at the place of work; the Employee's statutory "
             "remedies under the labour laws are not excluded"),
            _N, _G,
            ("ANNEXURE A - COMPENSATION", "the CTC break-up line by line: basic, dearness allowance, HRA, other allowances, "
             "employer's provident fund, gratuity, variable pay with its basis"),
        ],
        [_F("designation", "Designation and reporting", "e.g. Senior Software Engineer, reporting to the Engineering Manager"),
         _F("location", "Place of work", ""), _F("joining", "Date of joining", ""),
         _F("ctc", "CTC and break-up", "annual CTC and its components"),
         _F("probation", "Probation period", "e.g. 6 months"), _F("notice", "Notice period", "e.g. 60 days either side")],
        ["A non-compete after the employment ends is void (Indian Contract Act, 1872, s. 27; Percept D'Mark (India) (P) Ltd. "
         "v. Zaheer Khan, (2006) 4 SCC 227); a negative covenant during employment is valid (Niranjan Shankar Golikari v. "
         "Century Spinning and Mfg. Co., AIR 1967 SC 1098) and can be enforced by injunction (Specific Relief Act, 1963, s. 42).",
         "Check the CTC break-up against the definition of 'wages' in s. 2 of the Code on Wages, 2019: if the excluded "
         "allowances exceed one-half of the total remuneration, the excess is added back to wages, which changes PF and gratuity.",
         "Gratuity needs five years' continuous service, except on death, disablement or the end of a fixed-term "
         "employment (Code on Social Security, 2020, s. 53(1) and its second proviso).",
         "The Internal Committee under the POSH Act, 2013 (s. 4) must exist before the policy is cited.",
         "Software, designs and documents made by an employee belong to the employer only if made in the course of a "
         "contract of service (Copyright Act s. 17(c)); for interns and consultants use a written assignment.",
         "Check the State's Shops and Establishments Act and, for an industrial establishment, whether standing orders "
         "under the Industrial Relations Code, 2020 apply."],
        individual2=True,
        ai_note="The Employee is an individual: write 'the Employee'. Keep the offer's figures exactly. Employment "
                "disputes go to the courts and the authorities under the labour laws: write no arbitration clause."),

    "agr_recruitment": _make(
        "Employment & HR", "Recruitment / placement agency agreement", "Recruitment Services Agreement", "Company", "Agency", [
            ("RECITALS", "the Company's hiring needs; the Agency's business of search and placement"),
            ("Definitions", "Candidate, Introduction, Placement, Joining Date, Annual Fixed CTC, Fee, Ownership Period"),
            ("Appointment and scope", "non-exclusive; only for roles the Company confirms in writing; sourcing, screening, "
             "interview scheduling, offer support"),
            ("Introductions and candidate ownership", "CVs sent only with the Candidate's consent; Ownership Period from "
             "introduction; first introduction in time wins a duplicate; no fee for Candidates already known to the Company"),
            ("Fees and payment", "Fee as a percentage of Annual Fixed CTC, earned on the Joining Date; invoice after joining; "
             "payment days; GST; tax deducted under the Income-tax Act, 2025"),
            ("Replacement or refund", "if a placed Candidate leaves or is removed within the guarantee period: free replacement "
             "or pro-rata refund; exclusions"),
            ("Agency's obligations and compliance", "true representation of roles and Candidates; no fee from Candidates; "
             "background checks only with consent; equal opportunity; licence or registration where the law requires one, "
             "marked [VERIFY]"),
            ("Candidates' personal data", "the Agency gives each Candidate the notice under the Digital Personal Data "
             "Protection Act, 2023, s. 5 and obtains consent under s. 6 before sharing; the Company uses the data only for "
             "recruitment; deletion when no longer needed"),
            ("Non-solicitation", "the Agency will not approach a placed Candidate or the Company's employees for the agreed "
             "period, marked [VERIFY]; a Candidate hired directly within the Ownership Period attracts the Fee"),
            CONF,
            ("Indemnity and limitation of liability", "each Party for its own breach and breach of law; cap on liability"),
            ("Term and termination", "term; termination on notice; fees for Candidates who join after termination but were "
             "introduced before it"),
            FM, _D, _N, _G,
            ("SCHEDULE - ROLES, FEES AND GUARANTEE", "roles and locations; Fee percentages by level; payment days; guarantee "
             "period and refund scale"),
        ],
        [_F("roles", "Roles and locations", ""), _F("fee", "Fee", "e.g. 8.33% of Annual Fixed CTC"),
         _F("payment", "Payment terms", "e.g. 30 days from invoice"),
         _F("guarantee", "Replacement / refund period", "e.g. 90 days"), _F("term", "Term", "e.g. 1 year, renewable")],
        ["If the Agency puts staff on its own payroll to work for the Company, that is contract labour, not placement: use "
         "the service agreement, and check the contractor's licence under the OSH Code, 2020 (s. 47).",
         "Candidates' data: the notice (DPDP Act, 2023, s. 5) and a free, specific and informed consent (s. 6) are needed "
         "before CVs are shared. Check which DPDP provisions are in force on the date of signing.",
         "For placements abroad, check whether the Agency must be a registered recruiting agent under the emigration law.",
         "A non-solicitation after the term is tested under the Indian Contract Act, 1872, s. 27: keep it short and narrow."]),

    # ---------------- Confidentiality & IP ----------------
    "agr_nda_mutual": _make(
        "Confidentiality & IP", "Non-disclosure agreement (mutual)", "Mutual Non-Disclosure Agreement", "First Party", "Second Party", [
            ("RECITALS", "the Parties wish to discuss the Purpose and will exchange Confidential Information"),
            ("Definitions", "Confidential Information (in any form, marked or confidential by its nature: technical, "
             "business, financial, source code, customer data, trade secrets), Disclosing Party, Receiving Party, Purpose, "
             "Representatives"),
            ("Obligations of confidentiality", "use only for the Purpose; the same care as for its own information and not "
             "less than reasonable care; disclose only to Representatives who need to know and are bound alike; "
             "responsible for them; no copying beyond need"),
            ("Exclusions", "information public without breach, already known, independently developed or lawfully received "
             "from a third party; the burden of proof on the Receiving Party"),
            ("Disclosure required by law", "order of a court or regulator: prompt notice where lawful, disclose only what is "
             "required, help seek protection"),
            ("Personal data", "personal data shared is processed only for the Purpose and in line with the Digital Personal "
             "Data Protection Act, 2023, with reasonable security safeguards and notice of any breach"),
            ("No licence and no obligation", "no licence of any intellectual property; information is given as is; no "
             "obligation to enter into any transaction"),
            ("Return or destruction", "on request or at the end: return or destroy and certify; copies kept by law or in "
             "automatic back-ups stay confidential"),
            ("Term, termination and survival", "term of the Agreement; either Party may terminate it by written notice; confidentiality survives for the agreed years after it ends, and "
             "for trade secrets and source code for as long as they remain confidential"),
            ("Remedies", "compensation for breach (Indian Contract Act, 1872, s. 73); damages may be inadequate and the "
             "Disclosing Party may seek an injunction; indemnity for breach by Representatives"),
            ("Non-solicitation", "optional: no solicitation of the other's employees met through the Purpose, during the term "
             "and a short period after, marked [VERIFY]"),
            _D, _N, _G,
        ],
        [_F("purpose", "Purpose", "e.g. evaluating a technology partnership"),
         _F("term", "Term and confidentiality period", "e.g. 2 years; confidentiality for 3 years after")],
        ["India has no separate trade secrets statute: protection rests on this contract and on the law of breach of "
         "confidence, so define Confidential Information carefully.",
         "An injunction against misuse is the main remedy; a negative promise can be enforced by injunction (Specific "
         "Relief Act, 1963, s. 42).",
         "Keep any non-solicitation or non-compete narrow: a restraint on trade or business is void (Indian Contract Act, "
         "1872, s. 27)."]),

    "agr_nda_oneway": _make(
        "Confidentiality & IP", "Non-disclosure agreement (one-way)", "Non-Disclosure Agreement", "Disclosing Party", "Recipient", [
            ("RECITALS", "the Disclosing Party will share Confidential Information with the Recipient for the Purpose"),
            ("Definitions", "Confidential Information, Purpose, Representatives"),
            ("Recipient's obligations", "use only for the Purpose; reasonable care; disclose only to Representatives who need "
             "to know and are bound alike; responsible for them; inform at once of any unauthorised use"),
            ("Exclusions", "public without breach, already known, independently developed, lawfully received; burden on the Recipient"),
            ("Disclosure required by law", "prompt notice where lawful; disclose only what is required"),
            ("Personal data", "processed only for the Purpose, as the Disclosing Party instructs, in line with the Digital "
             "Personal Data Protection Act, 2023; security safeguards; notice of breach"),
            ("Ownership and no licence", "all Confidential Information and rights in it remain with the Disclosing Party; no licence"),
            ("Return or destruction", "on request or at the end: return or destroy and certify"),
            ("Term, termination and survival", "term; the Disclosing Party may terminate by written notice; confidentiality "
             "survives for the agreed period after termination or expiry; trade secrets while confidential"),
            ("Remedies", "compensation (Indian Contract Act, 1872, s. 73); injunction; indemnity"),
            _D, _N, _G,
        ],
        [_F("purpose", "Purpose", "e.g. a vendor's evaluation of the Company's systems"),
         _F("term", "Term and confidentiality period", "")],
        ["Use the one-way form when only one side shares information (a vendor, consultant, intern or investor reviewing "
         "the Company); use the mutual form when both do.",
         "India has no separate trade secrets statute: the contract and the law of breach of confidence protect the information."]),

    "agr_ip_assignment": _make(
        "Confidentiality & IP", "Intellectual property assignment deed", "Deed of Assignment of Intellectual Property",
        "Assignor", "Assignee", [
            ("RECITALS", "the Assignor created or owns the works and rights in the Schedule; the Assignee wishes to acquire them"),
            ("Definitions", "Assigned IP, Works, Consideration"),
            ("Assignment", "the Assignor assigns absolutely all copyright and other rights in the Works identified in the "
             "Schedule (Copyright Act, 1957, s. 19(2)): all the rights in the work, worldwide, for the full term of the "
             "copyright; future works take effect when they come into existence (s. 18(1)); the assignment shall not lapse "
             "if a right is not exercised within one year (s. 19(4))"),
            ("Consideration", "the amount or royalty payable (s. 19(3)) and its receipt"),
            ("Patents, designs and trade marks", "assignment of any patents, applications, designs and trade marks in the "
             "Schedule, with goodwill for marks; the Assignee records its title with the Controller (Patents Act, 1970, "
             "s. 69) and the Registrar (Trade Marks Act, 1999, s. 45)"),
            ("Author's special rights", "the Assignor will not assert the right to claim authorship or object to "
             "modification (Copyright Act s. 57) to the extent the law permits"),
            ("Non-payment and termination", "the assignment is irrevocable once the Consideration is paid; if the "
             "Consideration is not paid by the due date, the Assignor may terminate this Deed by written notice and the "
             "rights revert to the Assignor"),
            ("Further assurance", "the Assignor will sign forms and documents needed to record or defend the rights"),
            ("Warranties", "sole owner, original, no prior assignment or licence, no encumbrance, no infringement"),
            ("Indemnity", "for breach of the warranties"),
            ("Confidentiality", "of unpublished Works and know-how"),
            _D, _N, _G,
            ("SCHEDULE - ASSIGNED INTELLECTUAL PROPERTY", "each Work identified (title, description, version, date); patent, "
             "design and trade mark numbers"),
        ],
        [_F("works", "Works / IP assigned", "e.g. source code of the XYZ app, version 2.1, with documentation"),
         _F("consideration", "Consideration", "lump sum, royalty, or included in fees already paid")],
        ["An assignment of copyright must be in writing and signed by the assignor (Copyright Act, 1957, s. 19(1)); of a "
         "patent, in writing and duly executed (Patents Act, 1970, s. 68).",
         "If the period is not stated it is five years, and if the territory is not stated it is India (s. 19(5), (6)); "
         "a right not used within one year lapses unless the deed says otherwise (s. 19(4)). The format states all three.",
         "An assignment does not cover a medium or mode of exploitation that did not exist or was not in commercial use "
         "when it was made, unless it names it (s. 18(1), second proviso).",
         "Record the assignment of a registered patent or trade mark (Patents Act s. 69; Trade Marks Act, 1999, s. 45)."]),

    # ---------------- Commercial (goods) ----------------
    "agr_distribution": _make(
        "Commercial (goods)", "Distribution agreement", "Distribution Agreement", "Company", "Distributor", [
            ("RECITALS", "the Company makes or markets the Products; the Distributor's business and reach in the Territory"),
            ("Definitions", "Products, Territory, Trade Marks, Price List, Order, Minimum Purchase"),
            ("Appointment", "exclusive or non-exclusive distributor in the Territory; principal to principal: the Distributor "
             "buys and resells in its own name and is not an agent"),
            ("Orders, delivery, title and risk", "purchase orders and acceptance; delivery terms; title and risk pass on the "
             "agreed event (Sale of Goods Act, 1930, s. 26 applies unless otherwise agreed)"),
            ("Prices and payment", "Price List and revisions on notice; the Distributor is free to fix its resale prices; a "
             "recommended or maximum price only if it says lower prices may be charged (Competition Act, 2002, s. 3(4)(e)); "
             "payment, credit limit, interest on delay; GST invoices"),
            ("Minimum purchase and targets", "targets by period; the consequence of a shortfall (exclusivity ends, or termination)"),
            ("Distributor's obligations", "promotion, storage and handling, licences, records and reports, compliance with "
             "laws on labelling and consumer protection; no active sales outside the Territory, marked [VERIFY]"),
            ("Company's obligations", "supply, product information, marketing support and training"),
            ("Trade marks", "a non-exclusive licence to use the Trade Marks only to sell the Products; use as the Company "
             "directs; no registration by the Distributor; goodwill to the Company"),
            ("Quality, warranty, returns and recall", "product warranty, defective goods, returns, recall co-operation; "
             "product liability under the Consumer Protection Act, 2019 allocated between the Parties"),
            CONF,
            ("Indemnity and limitation of liability", "each Party for its breach and breach of law; product claims; cap; "
             "no indirect loss"),
            ("Anti-bribery and compliance", "no bribes to any person; compliance with anti-corruption, competition and "
             "export laws; audit of records"),
            ("Term and termination", "term and renewal; termination for breach not cured, insolvency, change of control, "
             "missed targets; no compensation for termination beyond what this Agreement provides"),
            ("Consequences of termination", "outstanding payments, buy-back of stock at the agreed price, stop using the "
             "Trade Marks, transfer of customer information"),
            ("Force majeure", "events, notice, suspension, termination if it lasts beyond the agreed period"),
            _D, _N, _G,
            ("SCHEDULE - PRODUCTS, TERRITORY, PRICES AND TARGETS", "Products; Territory; Price List; Minimum Purchase by period"),
        ],
        [_F("products", "Products", ""), _F("territory", "Territory and exclusivity", "e.g. Rajasthan, exclusive"),
         _F("term", "Term", "e.g. 3 years"), _F("pricing", "Pricing and payment", "e.g. Price List less 20%, 30 days credit"),
         _F("targets", "Minimum purchase / targets", "")],
        ["Exclusive distribution, exclusive dealing, tie-in, refusal to deal and resale price maintenance are void if they "
         "cause an appreciable adverse effect on competition in India (Competition Act, 2002, s. 3(1), (2), (4)). Resale "
         "price maintenance includes a fixed resale price unless it is clearly stated that lower prices may be charged.",
         "Keep the relationship principal to principal: if the Distributor is an agent, the Company must compensate it for "
         "revoking a fixed-term agency without sufficient cause (Indian Contract Act, 1872, s. 205).",
         "A trade mark licence: use by a permitted user counts as use by the proprietor (Trade Marks Act, 1999, s. 48(2)).",
         "Product liability: the manufacturer is liable for a manufacturing or design defect, deviation from "
         "specifications, breach of express warranty or missing instructions (Consumer Protection Act, 2019, s. 84).",
         "Check sector licences (drug, food, fertiliser, Legal Metrology registration for packaged goods) and FEMA if the "
         "Company is abroad."]),

    "agr_supply": _make(
        "Commercial (goods)", "Purchase / supply agreement (goods)", "Supply Agreement", "Buyer", "Supplier", [
            ("RECITALS", "the Buyer's requirement; the Supplier's business of making or supplying the Goods"),
            ("Definitions", "Goods, Specifications, Purchase Order, Delivery Point, Acceptance, Price"),
            ("Supply and purchase orders", "framework for orders; acceptance within the agreed time; order of precedence"),
            ("Specifications and quality", "Specifications in the Schedule; samples; standards and BIS certification where "
             "mandatory; fitness for the purpose made known (Sale of Goods Act, 1930, s. 16(1))"),
            ("Delivery, title and risk", "delivery point and dates; packing and labelling; title and risk pass on the agreed "
             "event, stated expressly (s. 26); delay"),
            ("Inspection and acceptance", "reasonable opportunity to examine (s. 41); rejection within the agreed days; deemed "
             "acceptance only as agreed (s. 42); replacement or refund for rejected Goods"),
            ("Price and taxes", "Price in the Schedule; GST, e-invoice and e-way bill; price revision only in writing"),
            ("Payment", "within the agreed days of acceptance; if the Supplier is a micro or small enterprise, not more than "
             "45 days (MSMED Act, 2006, s. 15) and interest under s. 16 on delay; tax deducted or collected as the law requires"),
            ("Liquidated damages for delay", "a genuine pre-estimate per week of delay with a cap (Indian Contract Act, 1872, s. 74)"),
            ("Warranties", "conformity with Specifications, free from defects, good title, compliance with law; warranty "
             "period; which implied conditions are kept or varied, stated expressly (Sale of Goods Act s. 62)"),
            ("Indemnity and insurance", "third-party claims, product defects, IP infringement; insurance cover"),
            ("Limitation of liability", "cap; no indirect loss; no cap for fraud, IP indemnity or confidentiality breach"),
            CONF,
            ("Force majeure", "events, notice, mitigation, suspension, termination after the agreed period"),
            ("Term and termination", "term; termination for breach, insolvency, prolonged force majeure; orders already placed"),
            ("Compliance", "laws on labour, environment, anti-bribery; the Buyer's supplier code"),
            _D, _N, _G,
            ("SCHEDULE - GOODS, SPECIFICATIONS, PRICES AND DELIVERY", "Goods; Specifications; Price; Delivery Point and lead time"),
        ],
        [_F("goods", "Goods and specifications", ""), _F("price", "Price and quantity", ""),
         _F("delivery", "Delivery terms", "e.g. delivered at Buyer's plant, Pune; 15 days from order"),
         _F("payment", "Payment terms", "e.g. 45 days from acceptance"), _F("warranty", "Warranty period", "e.g. 12 months")],
        ["Payment to a micro or small enterprise: an agreed period cannot exceed 45 days from acceptance, and on delay the "
         "buyer owes compound interest at three times the RBI bank rate, notwithstanding any agreement (MSMED Act, 2006, "
         "ss. 15, 16). Ask whether the Supplier holds Udyam registration.",
         "Unless the agreement says otherwise, risk passes with property (Sale of Goods Act, 1930, s. 26). State when "
         "property and risk pass.",
         "Implied conditions about quality and fitness can be varied or excluded by express agreement (s. 62): say which apply.",
         "Goods under a BIS Quality Control Order need certification: check the current orders for the product."]),

    # ---------------- Services & technology ----------------
    "agr_consultancy": _make(
        "Services & technology", "Consultancy / independent contractor agreement", "Consultancy Agreement", "Company", "Consultant", [
            ("RECITALS", "the Company's need; the Consultant's expertise"),
            ("Definitions", "Services, Deliverables, Fees, Background IP, Confidential Information"),
            ("Engagement and scope", "Services and Deliverables in Schedule 1; timelines; changes only in writing"),
            ("Independent contractor", "the Consultant is not an employee; controls the manner of work; no employment "
             "benefits; responsible for its own staff, taxes and statutory compliance"),
            ("Term", "start date, duration, renewal"),
            ("Fees, expenses and taxes", "Fees and milestones; approved expenses; invoices; payment days (if the Consultant "
             "is a micro or small enterprise, not more than 45 days: MSMED Act, 2006, s. 15); GST; tax deducted under the "
             "Income-tax Act, 2025"),
            ("Consultant's obligations", "skill and care, compliance with law and the Company's policies, no conflict of interest"),
            ("Intellectual property", "the Consultant assigns to the Company in writing all rights in the Deliverables "
             "(Copyright Act, 1957, s. 19): identified works, all rights, worldwide, for the full term, consideration included "
             "in the Fees, no lapse for non-use (s. 19(4)); future works on creation (s. 18(1)); patents in writing "
             "(Patents Act, 1970, s. 68); Background IP stays with the Consultant under a licence to use it with the Deliverables"),
            CONF,
            ("Personal data", "if the Consultant processes personal data for the Company, it does so only on the Company's "
             "instructions under this contract (Digital Personal Data Protection Act, 2023, s. 8(2)), with reasonable security "
             "safeguards and prompt notice of any breach, and erases it at the end"),
            ("Warranties and indemnity", "original work, no infringement, compliance with law; indemnity for IP claims and breach"),
            ("Limitation of liability", "cap; no indirect loss; no cap for fraud, confidentiality or IP indemnity"),
            ("Termination", "for convenience on notice; for breach not cured; on termination: payment for work done, "
             "handover of Deliverables, return of material"),
            ("Non-solicitation", "no solicitation of the Company's employees during the term and a short period after, "
             "marked [VERIFY]"),
            FM, _D, _N, _G,
            ("SCHEDULE 1 - SERVICES, DELIVERABLES AND FEES", "Services; Deliverables with dates; Fees and milestones"),
        ],
        [_F("services", "Services and deliverables", ""), _F("fees", "Fees and payment", "e.g. Rs 1,50,000 a month, 15 days from invoice"),
         _F("term", "Term", "")],
        ["A consultant (contract for services) is the first owner of what it creates: the employer rule in Copyright Act, "
         "1957, s. 17(c) applies only to a contract of service. The written assignment in this format is what passes the rights.",
         "An assignment that does not state the period is for five years, and one that does not state the territory is for "
         "India (s. 19(5), (6)).",
         "If the Company controls the hours, place and manner of work, the Consultant may in law be an employee: check "
         "the labour codes before relying on this form.",
         "MSMED Act, 2006, ss. 15-16 apply to services too: ask for the Consultant's Udyam registration."]),

    "agr_services": _make(
        "Services & technology", "Service agreement / master services agreement", "Master Services Agreement", "Client",
        "Service Provider", [
            ("RECITALS", "the Client's need; the Service Provider's business"),
            ("Definitions", "Services, Statement of Work, Deliverables, Service Levels, Personnel, Client Data"),
            ("Services and statements of work", "each project under a signed Statement of Work; change control"),
            ("Service levels", "Service Levels in the Schedule; measurement; service credits as a genuine pre-estimate; "
             "repeated failure as a ground for termination"),
            ("Personnel", "the Service Provider's staff remain its employees; it pays wages and statutory dues; where staff "
             "work at the Client's premises as contract labour, the contractor's licence under the OSH Code, 2020 (s. 47) "
             "and records are the Service Provider's duty; replacement of staff on request"),
            ("Client's obligations", "access, information, decisions and approvals on time"),
            ("Fees, invoicing and taxes", "fees in the Statement of Work; invoices; payment days (not more than 45 days if "
             "the Service Provider is a micro or small enterprise: MSMED Act, 2006, s. 15); GST; tax deducted under the "
             "Income-tax Act, 2025"),
            ("Intellectual property", "each Party keeps its background IP; on payment the Service Provider assigns to the "
             "Client in writing all rights in the Deliverables (Copyright Act, 1957, s. 19), worldwide and for the full term "
             "of the rights, the fees being the consideration, with no lapse for non-exercise within one year (s. 19(4)); "
             "background IP built into the Deliverables licensed to the Client to use them"),
            CONF,
            ("Data protection and security", "the Service Provider processes Client Data only on the Client's instructions "
             "under this contract (Digital Personal Data Protection Act, 2023, s. 8(2)); reasonable security safeguards "
             "(s. 8(5)); prompt notice of a breach so that the Client can inform the Board and the persons affected "
             "(s. 8(6)); cyber incident reporting as CERT-In requires, marked [VERIFY]; erasure or return at the end; audit"),
            ("Warranties", "Services with due skill and care, by qualified staff, in line with law and the Statement of Work"),
            ("Indemnity", "third-party IP claims, breach of law, data breach, staff claims"),
            ("Limitation of liability", "cap linked to fees; no indirect loss; carve-outs for fraud, confidentiality, data "
             "breach and IP indemnity"),
            ("Term and termination", "term; termination for convenience on notice, for breach not cured, insolvency"),
            ("Exit and transition", "handover, data return, help to a new provider for the agreed period and fees"),
            ("Force majeure", "events, notice, business continuity, termination after the agreed period"),
            ("Non-solicitation", "no solicitation of the other's staff during the term and a short period after, marked [VERIFY]"),
            _D, _N, _G,
            ("SCHEDULE - SERVICES, SERVICE LEVELS AND FEES", "Services; Service Levels and credits; Fees and payment"),
        ],
        [_F("services", "Services", ""), _F("fees", "Fees and payment", ""), _F("term", "Term", ""),
         _F("sla", "Service levels", "e.g. response within 4 hours, 99.5% uptime")],
        ["The Client remains responsible under the DPDP Act, 2023 for processing done on its behalf, whatever the contract "
         "says (s. 8(1)); a Data Processor may be engaged only under a valid contract (s. 8(2)). Check which DPDP provisions "
         "are in force on the date of signing.",
         "Staff placed at the Client's premises: check the contractor's licence (OSH Code, 2020, s. 47) and the effect of "
         "using a contractor without one (s. 54).",
         "Cyber incidents: check the current CERT-In directions for the reporting time and the logs to be kept."]),

    "agr_software": _make(
        "Services & technology", "Software licence / SaaS agreement", "Software Licence and Services Agreement", "Provider",
        "Customer", [
            ("RECITALS", "the Provider owns the Software or Service; the Customer wishes to use it"),
            ("Definitions", "Software, Service, Documentation, Authorised Users, Customer Data, Subscription Term, Fees"),
            ("Grant of licence or access", "a non-exclusive, non-transferable right to use for the Customer's internal "
             "business by the Authorised Users, for the Subscription Term and in the territory stated (a licence that does "
             "not state them is for five years and India: Copyright Act, 1957, ss. 30, 30A, 19(5), (6)); no sale of copies; "
             "the Provider keeps all rights"),
            ("Restrictions", "no copying, modification, reverse engineering, sub-licensing or resale, except acts the "
             "Copyright Act permits to a lawful user (s. 52(1)(aa), (ab))"),
            ("Implementation and acceptance", "for installed software: delivery, installation, acceptance tests; for SaaS: "
             "provisioning of accounts"),
            ("Support and service levels", "support hours and channels; response and resolution times; uptime; service credits"),
            ("Fees and taxes", "subscription or licence fees; invoicing; payment days; renewal and price change on notice; "
             "GST; tax deducted under the Income-tax Act, 2025"),
            ("Customer Data", "the Customer owns its data; the Provider processes it only to provide the Service and on the "
             "Customer's instructions (Digital Personal Data Protection Act, 2023, s. 8(2)); location of hosting and back-ups; "
             "export and deletion at the end"),
            ("Security and incident reporting", "reasonable security safeguards (DPDP Act s. 8(5)); prompt notice of a "
             "breach (s. 8(6)); CERT-In reporting, marked [VERIFY]; security audits or certificates"),
            ("Intellectual property", "the Provider owns the Software, improvements and feedback; the Customer owns its "
             "data and content"),
            ("Third-party and open-source components", "listed; their licences apply; no copyleft obligation on the Customer"),
            ("Warranties", "conformity with the Documentation; no malicious code; disclaimer of other warranties"),
            ("IP indemnity", "the Provider defends the Customer against infringement claims; modify, replace or refund"),
            ("Limitation of liability", "cap linked to fees; no indirect loss; carve-outs for IP indemnity, data breach, "
             "confidentiality"),
            CONF,
            ("Source code escrow", "optional: deposit, release events (insolvency, end of support), verification"),
            ("Term, suspension and termination", "Subscription Term and renewal; suspension for non-payment after notice; "
             "termination for breach"),
            ("Exit", "data export in a usable format within the agreed days; deletion with certificate"),
            FM, _D, _N, _G,
            ("SCHEDULE - SERVICE DESCRIPTION, SERVICE LEVELS AND FEES", "modules; Authorised Users; uptime and support; Fees"),
        ],
        [_F("software", "Software / service", "e.g. cloud HR software, 200 users"),
         _F("scope", "Licence scope and term", "e.g. SaaS, 3 years, India and UAE offices"),
         _F("fees", "Fees and payment", ""), _F("support", "Support and uptime", "e.g. 99.9% monthly uptime, 24x7 for priority 1")],
        ["A computer programme is a literary work. A licence must be in writing (Copyright Act, 1957, s. 30), and s. 19 "
         "applies to licences (s. 30A): a licence that does not state its period is for five years, and one that does not "
         "state its territory is for India. State both.",
         "Making copies or adaptations needed to use the programme for its purpose, and back-up copies, by a lawful "
         "possessor is not infringement (s. 52(1)(aa)).",
         "Customer Data: the Customer stays responsible under the DPDP Act, 2023 (s. 8(1)); check which provisions are in "
         "force on the date of signing.",
         "Cyber incidents: check the current CERT-In directions for the reporting time and log retention.",
         "Regulated customers (banks, NBFCs, insurers, listed entities) need the regulator's outsourcing and audit "
         "clauses; a foreign Provider raises FEMA and tax withholding questions."]),

    # ---------------- Property ----------------
    "agr_leave_licence": _make(
        "Property", "Leave and licence agreement (premises)", "Leave and Licence Agreement", "Licensor", "Licensee", [
            ("RECITALS", "the Licensor owns or is entitled to the Premises; the Licensee wishes to use them for the Permitted Use"),
            ("Definitions", "Premises, Licence Period, Licence Fee, Security Deposit, Permitted Use, Lock-in Period"),
            ("Grant of licence", "permission to use the Premises for the Permitted Use (Indian Easements Act, 1882, s. 52); "
             "no tenancy, lease or interest in the Premises is created; legal possession stays with the Licensor"),
            ("Licence Period and lock-in", "start and end dates; Lock-in Period; renewal only by a fresh agreement"),
            ("Licence fee, escalation and taxes", "monthly fee, due date, mode; escalation; GST where applicable; tax deducted "
             "under the Income-tax Act, 2025"),
            ("Security deposit", "amount; interest-free; refund on handover less lawful dues, within the agreed days"),
            ("Use of the Premises", "Permitted Use only; compliance with building and society rules and municipal law; no "
             "illegal or hazardous use; no sub-licence"),
            ("Charges, maintenance and repairs", "electricity, water, maintenance charges, property tax: who pays; minor "
             "and structural repairs"),
            ("Alterations and fit-out", "only with written consent; removal and restoration at the end"),
            ("Licensor's obligations and access", "peaceful use; inspection on reasonable notice"),
            ("Termination", "by notice after the Lock-in Period; for breach not cured; fee for the Lock-in Period if the "
             "Licensee leaves early, as agreed"),
            ("Handover at the end", "vacate and hand over in the same condition, fair wear and tear excepted; compensation for "
             "staying on after the end"),
            ("Registration, stamp duty and police intimation", "who pays stamp duty and registration; registration where the "
             "State's law requires it; tenant / licensee verification with the police where required"),
            _D, _N, _G,
            ("SCHEDULE - THE PREMISES", "address, floor, carpet area, parking, fixtures and fittings"),
        ],
        [_F("premises", "Premises", "address and carpet area"), _F("period", "Licence period and lock-in", "e.g. 11 months, lock-in 6 months"),
         _F("fee", "Licence fee and deposit", "e.g. Rs 80,000 a month, deposit Rs 4,80,000, 5% yearly escalation"),
         _F("use", "Permitted use", "e.g. office of the Licensee")],
        ["Whether it is a licence or a lease depends on what the document does, not its name: exclusive possession and "
         "control point to a lease.",
         "A lease from year to year, for more than one year, or reserving a yearly rent can be made only by a registered "
         "instrument (Transfer of Property Act, 1882, s. 107; Registration Act, 1908, s. 17(1)(d)).",
         "In Maharashtra, every leave and licence agreement must be in writing and registered (Maharashtra Rent Control "
         "Act, 1999, s. 55). Check the State's rent or tenancy law, including any law based on the Model Tenancy Act.",
         "A licence is personal: it does not pass to a buyer of the premises. Add what happens if the premises are sold."]),
}

AGREEMENT_GROUP_HI = {"Employment & HR": "रोजगार एवं मानव संसाधन", "Confidentiality & IP": "गोपनीयता एवं बौद्धिक संपदा",
                      "Commercial (goods)": "वाणिज्यिक (माल)", "Services & technology": "सेवाएँ एवं तकनीक",
                      "Property": "संपत्ति"}
