"""Full clause text for the standard (no-AI) agreement formats.

Each agreement's sections used to carry only guidance ("[TO BE FILLED: what goes here]"). Here every heading gets
drafted clause text in plain, precise English under Indian law, so the free format is a usable agreement: only the
commercial terms stay blank.

Writing rules:
- "{n}" is the section's number; the sub-clauses are {n}.1, {n}.2 ...
- "{key}" is a basic detail of the format (district_formats.fill puts in what the user gave, or a blank naming it).
- "[TO BE FILLED: ...]" is a term the format has no field for.
- A statute is cited only where the clause relies on it, by the provision already relied on in the format's notes
  (read from the library's text); anything not checked there is marked [VERIFY].
"""
from __future__ import annotations

import re

# ---------- clauses most agreements share ----------

ARBITRATION = """{n}.1 This Agreement is governed by the laws of India.
{n}.2 The Parties shall first try to settle any dispute arising out of or in connection with this Agreement, including its existence, validity or termination (a "Dispute"), by talks between their senior representatives for thirty (30) days after either Party gives notice of the Dispute.
{n}.3 A Dispute not settled within that period shall be referred to arbitration under the Arbitration and Conciliation Act, 1996 by a sole arbitrator appointed by the Parties jointly. If the Parties do not agree on the arbitrator within thirty (30) days of a request by either Party, the arbitrator shall be appointed under section 11 of that Act. Neither Party alone shall appoint the arbitrator.
{n}.4 The seat and venue of arbitration shall be [TO BE FILLED: city], and the arbitration shall be conducted in English. The award shall be final and binding on the Parties.
{n}.5 Subject to this clause, the courts at the seat shall have exclusive jurisdiction, including for interim measures under section 9 of that Act.
{n}.6 The Parties shall continue to perform their obligations under this Agreement while a Dispute is being resolved, except those that are the subject of the Dispute."""

COURTS = """{n}.1 This Agreement is governed by the laws of India.
{n}.2 The courts (or, where the law requires, the rent authority or other forum) having jurisdiction over the place where the {thing} is situated shall have exclusive jurisdiction over any dispute arising out of or in connection with this Agreement.
{n}.3 Before going to court, either Party may propose mediation under the Mediation Act, 2023; the other Party shall consider the proposal in good faith."""

NOTICES = """{n}.1 Every notice under this Agreement shall be in writing and delivered by hand, by registered post or reputed courier, or by e-mail, to the address or e-mail ID of the other Party given in this Agreement, or any other address or e-mail ID that Party notifies in writing.
{n}.2 A notice is treated as received: if delivered by hand, when delivered; if sent by registered post or courier, on the third (3rd) working day after posting; and if sent by e-mail, when sent, unless the sender receives a message that it was not delivered. A notice received after 6 p.m. or on a non-working day is treated as received on the next working day.
{n}.3 A notice of breach, termination or a Dispute sent by e-mail shall also be sent by registered post or courier."""

GENERAL = """{n}.1 Entire agreement. This Agreement, with its Schedules and Annexures, is the entire agreement between the Parties on its subject and replaces every earlier understanding, written or oral, on it.
{n}.2 Amendment. No change to this Agreement is valid unless it is in writing and signed by both Parties.
{n}.3 Assignment. Neither Party may assign or transfer this Agreement or any right under it without the prior written consent of the other Party.
{n}.4 Severability. If any provision of this Agreement is held invalid or unenforceable, it shall apply to the extent the law allows, and the rest of this Agreement shall remain in force.
{n}.5 Waiver. A delay or failure to exercise a right is not a waiver of it; a waiver is valid only if in writing, and only for the instance stated.
{n}.6 Survival. Provisions that by their nature are meant to continue (including confidentiality, intellectual property, indemnity, limitation of liability, governing law and dispute resolution) survive the end of this Agreement.
{n}.7 Costs and stamp duty. Each Party shall bear its own costs of negotiating and signing this Agreement. The stamp duty payable on this Agreement and its counterparts shall be borne by [TO BE FILLED: which Party, or equally].
{n}.8 Counterparts and electronic signatures. This Agreement may be signed in counterparts, each of which is an original, and may be signed electronically in a manner valid under the Information Technology Act, 2000."""

GENERAL_PERSONAL = """{n}.1 This Agreement is the entire agreement between the Parties on its subject. No change to it is valid unless it is in writing and signed by both Parties.
{n}.2 If any provision of this Agreement is held invalid, the rest of it shall remain in force.
{n}.3 A delay in enforcing a right is not a waiver of it.
{n}.4 The stamp duty and registration charges on this Agreement shall be borne by [TO BE FILLED: which Party, or equally].
{n}.5 This Agreement is signed in two originals; each Party keeps one."""

FORCE_MAJEURE = """{n}.1 Neither Party is liable for a delay or failure to perform an obligation (other than an obligation to pay money) caused by an event beyond its reasonable control, such as an act of God, flood, earthquake, epidemic, fire, war, riot, terrorism, strike (other than of its own staff) or an order of a government or court (a "Force Majeure Event").
{n}.2 The affected Party shall notify the other Party within seven (7) days of the event, with its likely duration, and shall take reasonable steps to reduce its effect and resume performance.
{n}.3 If a Force Majeure Event continues for more than [TO BE FILLED: 60] days, either Party may terminate this Agreement by written notice, without liability other than for obligations that arose before termination."""

CONFIDENTIALITY = """{n}.1 Each Party shall keep confidential all information of the other Party that it receives in connection with this Agreement and that is marked or would reasonably be understood to be confidential ("Confidential Information"), use it only for this Agreement, and disclose it only to its employees, advisers and contractors who need to know it and are bound by obligations no less strict.
{n}.2 This clause does not apply to information that is or becomes public without breach of this Agreement, was lawfully known to the receiving Party before disclosure, is received from a third party without a duty of confidence, or is developed independently.
{n}.3 A Party may disclose Confidential Information when required by law or by a court or regulator, after giving the other Party prompt notice where the law allows, and only to the extent required.
{n}.4 This clause continues for [TO BE FILLED: 3] years after this Agreement ends, and for trade secrets for as long as they remain trade secrets."""

INDEMNITY = """{n}.1 Each Party (the "Indemnifying Party") shall indemnify the other Party against all losses, damages, penalties, costs and reasonable legal fees arising from: (a) the Indemnifying Party's breach of law; (b) its fraud, gross negligence or wilful misconduct; or (c) a claim by a third party for death, personal injury or damage to property caused by it.
{n}.2 The Party claiming under this clause shall promptly notify the Indemnifying Party of the claim, allow it to conduct the defence and any settlement (at its cost), and give reasonable help."""

LIABILITY = """{n}.1 Neither Party is liable to the other for any indirect or consequential loss, or for loss of profit, revenue or goodwill, whether in contract, tort or otherwise.
{n}.2 Each Party's total liability arising out of or in connection with this Agreement shall not exceed [TO BE FILLED: the fees paid or payable in the twelve (12) months before the claim].
{n}.3 Clauses {n}.1 and {n}.2 do not limit liability for fraud, wilful misconduct, breach of confidentiality, infringement of the other Party's intellectual property, the indemnities in this Agreement, or anything that cannot be limited by law."""

PERSONAL_DATA = """{n}.1 Each Party shall process personal data received under this Agreement only for its purposes and in accordance with the Digital Personal Data Protection Act, 2023 and the rules under it.
{n}.2 A Party that processes personal data on the other Party's behalf shall do so only on its documented instructions, keep it secure with reasonable safeguards, notify it without delay of any personal data breach, and delete or return the data when this Agreement ends, unless the law requires it to be kept."""

DEFINITIONS_OPEN = """{n}.1 In this Agreement, unless the context requires otherwise, the words below have these meanings:"""
INTERPRETATION = """{n}.{last} Headings are for convenience only. The singular includes the plural, and "including" means "including without limitation". A reference to a law includes it as amended or re-enacted."""


def definitions(*items: tuple[str, str]) -> str:
    lines = [DEFINITIONS_OPEN] + [f'({chr(97 + i)}) "{k}" means {v};' for i, (k, v) in enumerate(items)]
    lines[-1] = lines[-1].rstrip(";") + "."
    return "\n".join(lines) + "\n" + INTERPRETATION.replace("{last}", "2")


SHARED = {
    "Governing law and dispute resolution": ARBITRATION,
    "Notices": NOTICES,
    "General": GENERAL,
    "Force majeure": FORCE_MAJEURE,
    "Confidentiality": CONFIDENTIALITY,
    "Indemnity": INDEMNITY,
    "Limitation of liability": LIABILITY,
    "Personal data": PERSONAL_DATA,
}
# indemnity and the liability cap in one section: the cap's sub-clauses follow the indemnity's two
SHARED["Indemnity and limitation of liability"] = (
    INDEMNITY + "\n"
    + "{n}.3 Neither Party is liable to the other for any indirect or consequential loss, or for loss of profit, revenue or goodwill, whether in contract, tort or otherwise.\n"
    + "{n}.4 Each Party's total liability arising out of or in connection with this Agreement shall not exceed [TO BE FILLED: the fees paid or payable in the twelve (12) months before the claim].\n"
    + "{n}.5 Clauses {n}.3 and {n}.4 do not limit liability for fraud, wilful misconduct, breach of confidentiality, infringement of the other Party's intellectual property, the indemnity in clause {n}.1, or anything that cannot be limited by law."
)

# ---------- the deeds a person signs ----------

PERSONAL: dict[str, dict[str, str]] = {
    "agr_rent": {
        "RECITALS": """(A) WHEREAS the Lessor is the owner of, and entitled to let, the premises described in the Schedule (the "Premises");
(B) The Lessee has asked to take the Premises on rent for residence, and the Lessor has agreed, on the terms below.
NOW THEREFORE the Parties agree as follows:""",
        "Definitions": definitions(("Premises", "the premises described in the Schedule, with the fittings and fixtures listed in it"),
                                   ("Term", "the period stated in clause 2.1"),
                                   ("Rent", "the monthly rent stated in clause 3.1"),
                                   ("Security Deposit", "the deposit stated in clause 4.1")),
        "Lease and term": """{n}.1 The Lessor lets the Premises to the Lessee, and the Lessee takes them on rent, for the following term: {term} (the "Term").
{n}.2 The Term may be renewed only by a fresh agreement in writing signed by both Parties, on the terms then agreed.
{n}.3 This is a lease of immovable property under section 105 of the Transfer of Property Act, 1882.""",
        "Rent, due date and increase": """{n}.1 The Lessee shall pay rent, and the Security Deposit under clause 4, as follows: {rent}.
{n}.2 Rent is payable in advance, by bank transfer or cheque to the Lessor's account notified in writing; the Lessor shall acknowledge each payment.
{n}.3 Any increase in rent on renewal shall be as agreed in writing at that time.
{n}.4 If rent remains unpaid for more than [TO BE FILLED: 15] days after its due date, the Lessee shall pay interest on it at [TO BE FILLED: 12] per cent a year until paid, without prejudice to the Lessor's other rights.""",
        "Security deposit": """{n}.1 The Lessee has paid, or shall pay on signing, the security deposit stated in clause 3.1 (the "Security Deposit"), which carries no interest.
{n}.2 The Lessor shall refund the Security Deposit within [TO BE FILLED: 15] days after the Lessee hands over vacant possession of the Premises, after deducting only unpaid rent and charges and the cost of repairing damage beyond fair wear and tear, with a written statement of each deduction.
{n}.3 The Lessee shall not adjust the Security Deposit against rent, unless the Lessor agrees in writing.""",
        "Use and occupation": """{n}.1 The Lessee shall use the Premises only for the residence of the Lessee and the Lessee's family.
{n}.2 The Lessee shall not sub-let, assign or part with possession of the Premises or any part of them.
{n}.3 The Lessee shall not use the Premises for any illegal, immoral or hazardous purpose, cause nuisance to neighbours, or store dangerous goods, and shall follow the rules of the housing society or building.
{n}.4 The Lessee shall not make structural changes without the Lessor's prior written consent.""",
        "Charges, repairs and maintenance": """{n}.1 The Lessee shall pay the charges for electricity, water, gas and internet used during the Term, as per the bills or meters, and [TO BE FILLED: society maintenance charges, if payable by the Lessee].
{n}.2 The Lessor shall pay the property tax and [TO BE FILLED: society maintenance charges, if payable by the Lessor].
{n}.3 The Lessee shall keep the Premises clean and in good condition and carry out minor day-to-day repairs (such as bulbs, taps and fuses). The Lessor shall carry out structural and major repairs (such as leakage, seepage and wiring faults) within a reasonable time after notice.""",
        "Lessor's access": """{n}.1 The Lessor or the Lessor's agent may enter the Premises at a reasonable time, after at least twenty-four (24) hours' notice, to inspect them or carry out repairs, and without notice in an emergency.""",
        "Termination and notice": """{n}.1 Either Party may end this Agreement by giving the other [TO BE FILLED: one month's] written notice. [TO BE FILLED: Neither Party may give notice during the first ___ months (lock-in), / There is no lock-in.]
{n}.2 The Lessor may end this Agreement by fifteen (15) days' written notice if the Lessee fails to pay rent for two (2) consecutive months, or commits any other breach and does not remedy it within fifteen (15) days of a written notice from the Lessor.
{n}.3 This Agreement ends on the expiry of the Term unless renewed under clause 2.2.""",
        "Handover": """{n}.1 When this Agreement ends, the Lessee shall hand over vacant and peaceful possession of the Premises to the Lessor, in the same condition as received, fair wear and tear excepted, with all fittings listed in the Schedule and all keys.
{n}.2 If the Lessee stays on after this Agreement ends without the Lessor's written consent, the Lessee shall pay, for each day of stay, [TO BE FILLED: double the daily rent] as compensation for use and occupation, without this creating any fresh tenancy.""",
        "Police verification, stamp duty and registration": """{n}.1 The Lessor shall get the Lessee verified by the local police where the State or the police require it, and the Lessee shall give the documents needed.
{n}.2 This Agreement shall be stamped under the Stamp Act of the State where the Premises are situated. A lease from year to year, for a term of more than one year, or reserving a yearly rent can be made only by a registered instrument (Transfer of Property Act, 1882, section 107), and must then be registered; it shall also be registered wherever the State's law requires it.
{n}.3 The stamp duty and registration charges shall be borne by [TO BE FILLED: which Party, or equally].""",
        "Governing law and jurisdiction": COURTS.replace("{thing}", "Premises"),
        "Notices": NOTICES,
        "General": GENERAL_PERSONAL,
        "SCHEDULE - THE PREMISES AND FITTINGS": """Premises: {premises}
Fittings and fixtures handed over: [TO BE FILLED: e.g. 3 fans, 4 tube lights, 1 geyser, modular kitchen, 2 wardrobes]
Meter readings on handover: electricity [TO BE FILLED], water [TO BE FILLED]""",
    },
    "agr_leave_licence": {
        "RECITALS": """(A) WHEREAS the Licensor is the owner of, and entitled to grant a licence of, the premises described in the Schedule (the "Premises");
(B) The Licensee has asked for permission to use the Premises on leave and licence basis, and the Licensor has agreed, on the terms below.
NOW THEREFORE the Parties agree as follows:""",
        "Definitions": definitions(("Premises", "the premises described in the Schedule, with their fittings and fixtures"),
                                   ("Licence Period", "the period stated in clause 3.1"),
                                   ("Licence Fee", "the fee stated in clause 4.1"),
                                   ("Security Deposit", "the deposit stated in clause 5.1")),
        "Grant of licence": """{n}.1 The Licensor grants the Licensee a licence to use the Premises for the Permitted Use (clause 6.1) during the Licence Period, on the terms of this Agreement.
{n}.2 This Agreement creates a licence only. It does not create a lease, tenancy or any interest in the Premises in favour of the Licensee, and legal possession of the Premises remains with the Licensor. The Licensee's right is personal, and does not pass to anyone else.""",
        "Licence Period and lock-in": """{n}.1 The licence is for the following period, with the following lock-in: {period} (the "Licence Period").
{n}.2 During the lock-in, neither Party may end this Agreement except under clause 10.2. If the Licensee leaves during the lock-in, the Licensee shall pay the Licence Fee for the rest of the lock-in.
{n}.3 Any renewal shall be by a fresh agreement in writing, registered where the law requires.""",
        "Licence fee, escalation and taxes": """{n}.1 The Licensee shall pay the licence fee, Security Deposit and escalation as follows: {fee}.
{n}.2 The Licence Fee is payable monthly in advance by the [TO BE FILLED: 5th] day of each month, by bank transfer to the Licensor's account; tax deducted at source, where applicable, shall be deposited and a certificate given to the Licensor.
{n}.3 Goods and services tax, where payable on the Licence Fee, shall be paid by the Licensee in addition, against a valid tax invoice.""",
        "Security deposit": """{n}.1 The Licensee has paid, or shall pay on signing, the interest-free Security Deposit stated in clause 4.1.
{n}.2 The Licensor shall refund the Security Deposit at the same time as the Licensee hands over the Premises under clause 11, after deducting only unpaid fees and charges and the cost of repairing damage beyond fair wear and tear, with a statement of each deduction.
{n}.3 If the Licensor fails to refund the Security Deposit on handover, the Licensee may [TO BE FILLED: stay on in the Premises without paying the Licence Fee until the refund, / charge interest at ___ per cent a year until the refund].""",
        "Use of the Premises": """{n}.1 The Licensee shall use the Premises only for the following purpose: {use} (the "Permitted Use").
{n}.2 The Licensee shall not let, sub-license or part with the use of the Premises, use them for any illegal or hazardous purpose, cause nuisance, or break the rules of the building or society.
{n}.3 The Licensee shall obtain, at its cost, any licence or registration its business needs for the Permitted Use.""",
        "Charges, maintenance and repairs": """{n}.1 The Licensee shall pay the electricity, water and internet charges for the Licence Period as per the bills or meters.
{n}.2 The Licensor shall pay the property tax, the non-occupancy charges and [TO BE FILLED: society maintenance charges / the Licensee shall pay society maintenance charges].
{n}.3 The Licensee shall carry out minor day-to-day repairs; the Licensor shall carry out structural and major repairs within a reasonable time after notice.""",
        "Alterations and fit-out": """{n}.1 The Licensee may carry out non-structural fit-out works needed for the Permitted Use only with the Licensor's prior written approval of the plans, at its cost and in compliance with the building rules.
{n}.2 When this Agreement ends, the Licensee may remove its movable furniture and equipment, and shall restore the Premises to their original condition, fair wear and tear excepted, unless the Licensor agrees otherwise in writing.""",
        "Licensor's obligations and access": """{n}.1 The Licensor confirms that the Licensor owns the Premises and has the right to grant this licence, and that the Licensee may use the Premises without interruption by the Licensor or anyone claiming through the Licensor.
{n}.2 The Licensor may inspect the Premises at a reasonable time after twenty-four (24) hours' notice, and at any time in an emergency.""",
        "Termination": """{n}.1 After the lock-in, either Party may end this Agreement by giving the other [TO BE FILLED: one month's] written notice.
{n}.2 Either Party may end this Agreement by written notice if the other Party commits a material breach (including non-payment of the Licence Fee for two (2) consecutive months) and does not remedy it within fifteen (15) days of a written notice.
{n}.3 This Agreement ends automatically on the expiry of the Licence Period.""",
        "Handover at the end": """{n}.1 When this Agreement ends, the Licensee shall vacate the Premises and hand them over to the Licensor with all keys, in the condition received, fair wear and tear excepted, against refund of the Security Deposit under clause 5.2.
{n}.2 If the Licensee does not vacate when this Agreement ends, the Licensee shall pay compensation of [TO BE FILLED: double the daily Licence Fee] for each day of delay, and the Licensor may also take steps under the law to recover possession.""",
        "Registration, stamp duty and police intimation": """{n}.1 This Agreement shall be stamped under the Stamp Act of the State where the Premises are situated, and registered wherever the State's law requires it. In Maharashtra, every leave and licence agreement must be in writing and registered (Maharashtra Rent Control Act, 1999, section 55).
{n}.2 The stamp duty and registration charges shall be borne by [TO BE FILLED: which Party, or equally].
{n}.3 The Licensor shall give the particulars of the Licensee to the local police where the law requires it, and the Licensee shall give the documents needed.""",
        "Governing law and dispute resolution": COURTS.replace("{thing}", "Premises"),
        "Notices": NOTICES,
        "General": GENERAL_PERSONAL,
        "SCHEDULE - THE PREMISES": """Premises: {premises}
Parking: [TO BE FILLED]
Fittings and fixtures: [TO BE FILLED]
Meter readings on handover: electricity [TO BE FILLED], water [TO BE FILLED]""",
    },
    "agr_gift": {
        "RECITALS": """(A) WHEREAS the Donor is the absolute owner of the property described in the Schedule (the "Property"), having acquired it by [TO BE FILLED: sale deed / partition / inheritance, with its date and registration details];
(B) The Donee is the {relationship}, and the Donor, out of natural love and affection for the Donee, wishes to give the Property to the Donee;
NOW THIS DEED WITNESSES as follows:""",
        "Gift": """{n}.1 The Donor, of the Donor's own free will and without any consideration, gives and transfers the Property to the Donee absolutely and for ever, with all rights, easements and appurtenances attached to it, as a gift under section 122 of the Transfer of Property Act, 1882.
{n}.2 From the date of this Deed the Donee shall hold and enjoy the Property as its absolute owner, and the Donor and the Donor's heirs shall have no claim on it.""",
        "Acceptance": """{n}.1 The Donee accepts the gift during the lifetime of the Donor, and signs this Deed in token of acceptance.""",
        "Possession and title documents": """{n}.1 The Donor has today handed over [TO BE FILLED: actual / symbolic] possession of the Property, and the original title documents listed below, to the Donee: [TO BE FILLED: list of documents].
{n}.2 The Donee may get the Property mutated in the Donee's name in the revenue and municipal records, and the Donor shall sign any paper needed for it.""",
        "Title and encumbrances": """{n}.1 The Donor confirms that the Donor has a clear and marketable title to the Property; that it is free from mortgage, charge, lien, lease, attachment and litigation [TO BE FILLED: except: ___]; and that the Donor has not agreed to transfer it to anyone else.
{n}.2 The property tax and other dues on the Property up to the date of this Deed have been paid by the Donor.""",
        "Conditions, if any": """{n}.1 [TO BE FILLED: This gift is absolute and subject to no condition. / This gift is subject only to the following condition: ___ .]
{n}.2 The Donor shall not revoke this gift at the Donor's will. A gift may be suspended or revoked only on a specified event that does not depend on the Donor's will, agreed by both, or in a case where it could be rescinded as a contract (section 126 of the Transfer of Property Act, 1882).""",
        "Registration": """{n}.1 A gift of immovable property must be made by a registered instrument signed by the Donor and attested by at least two witnesses (section 123 of the Transfer of Property Act, 1882; section 17(1)(a) of the Registration Act, 1908). This Deed shall be presented for registration before the Sub-Registrar having jurisdiction.
{n}.2 The stamp duty and registration charges on this Deed shall be borne by [TO BE FILLED: the Donor / the Donee]. [TO BE FILLED: Check the State's concessional duty for a gift to a close relative.]""",
        "SCHEDULE - THE PROPERTY": """{property}
Boundaries: North [TO BE FILLED], South [TO BE FILLED], East [TO BE FILLED], West [TO BE FILLED]
Market value for stamp duty: Rs [TO BE FILLED]""",
    },
    "agr_sale": {
        "RECITALS": """(A) WHEREAS the Vendor is the absolute owner of the property described in the Schedule (the "Property"), having acquired it by [TO BE FILLED: sale deed dated ___ registered as document No. ___ at the office of the Sub-Registrar ___];
(B) The Vendor has agreed to sell, and the Purchaser has agreed to buy, the Property on the terms below;
NOW THEREFORE the Parties agree as follows:""",
        "Agreement to sell": """{n}.1 The Vendor agrees to sell, and the Purchaser agrees to buy, the Property, free from all encumbrances, with all rights attached to it, for the Price stated in clause 2.1.
{n}.2 This Agreement does not by itself transfer ownership of the Property; ownership passes only by the registered sale deed under clause 5 (section 54 of the Transfer of Property Act, 1882).""",
        "Price and payment": """{n}.1 The price of the Property and its payment are as follows: {price} (the "Price").
{n}.2 The Vendor acknowledges receipt of the earnest money of Rs [TO BE FILLED] paid by the Purchaser on signing, by [TO BE FILLED: cheque / bank transfer details], which forms part of the Price.
{n}.3 The balance shall be paid on or before the date of registration of the sale deed, against handing over of possession and the original title documents.
{n}.4 Tax deducted at source on the Price, where applicable, shall be deducted and deposited by the Purchaser, and its certificate given to the Vendor.""",
        "Title and documents": """{n}.1 The Vendor confirms that the Vendor has a clear and marketable title to the Property, and has given the Purchaser copies of the title documents listed below for verification: [TO BE FILLED: list].
{n}.2 The Purchaser may verify the title, including by a search of the Sub-Registrar's records, within [TO BE FILLED: 15] days. If the title is found defective and the Vendor does not cure the defect within [TO BE FILLED: 30] days of notice, the Purchaser may end this Agreement and the Vendor shall refund all amounts received within fifteen (15) days.""",
        "Encumbrances, dues and taxes": """{n}.1 The Vendor confirms that the Property is free from mortgage, charge, lien, lease, attachment, acquisition and litigation, and that the Vendor has not agreed to sell it to anyone else.
{n}.2 The Vendor shall pay all property tax, electricity, water and society dues up to the date of possession, and shall obtain any no-objection certificate needed from the society, bank or authority for the sale.""",
        "Completion and sale deed": """{n}.1 The Parties shall sign and register the sale deed by the following date: {completion}.
{n}.2 The stamp duty and registration charges on the sale deed shall be borne by [TO BE FILLED: the Purchaser], unless agreed otherwise.
{n}.3 The Vendor shall appear before the Sub-Registrar and do everything needed to complete the registration.""",
        "Possession": """{n}.1 The Vendor shall hand over vacant and peaceful possession of the Property, with all original title documents and keys, on registration of the sale deed and receipt of the full Price.""",
        "Default and termination": """{n}.1 If the Purchaser fails to pay the balance Price by the agreed date despite fifteen (15) days' written notice, the Vendor may end this Agreement and forfeit [TO BE FILLED: the earnest money / Rs ___], and shall refund the rest of the amount received within fifteen (15) days.
{n}.2 If the Vendor fails to complete the sale as agreed, the Purchaser may either require specific performance under clause 8, or end this Agreement and recover all amounts paid with [TO BE FILLED: interest at ___ per cent a year / an equal amount as compensation], within fifteen (15) days of demand.""",
        "Specific performance": """{n}.1 Each Party agrees that the Property is unique, and that the other Party may seek specific performance of this Agreement under the Specific Relief Act, 1963, in addition to any other remedy.""",
        "Registration of this agreement": """{n}.1 [TO BE FILLED: Where possession or part of it is given before the sale deed, this Agreement shall be registered, because a purchaser can rely on part performance only if the agreement is registered (Transfer of Property Act, 1882, section 53A; Registration Act, 1908, section 17(1A)). / No possession is given before the sale deed.]
{n}.2 This Agreement shall be stamped under the Stamp Act of the State where the Property is situated; some States charge duty on an agreement to sell as on a conveyance where possession is given.""",
        "Governing law and jurisdiction": COURTS.replace("{thing}", "Property"),
        "Notices": NOTICES,
        "General": GENERAL_PERSONAL,
        "SCHEDULE - THE PROPERTY": """{property}
Boundaries: North [TO BE FILLED], South [TO BE FILLED], East [TO BE FILLED], West [TO BE FILLED]""",
    },
    "agr_loan": {
        "RECITALS": """(A) WHEREAS the Borrower has asked the Lender for a loan, and the Lender has agreed to lend, on the terms below;
NOW THEREFORE the Parties agree as follows:""",
        "Loan and disbursement": """{n}.1 The Lender agrees to lend to the Borrower, and the Borrower agrees to borrow, the loan stated below, disbursed as stated: {amount} (the "Loan").
{n}.2 The Borrower shall acknowledge receipt of each disbursement in writing. The Loan shall be paid only by banking channels, not in cash.""",
        "Purpose": """{n}.1 The Borrower shall use the Loan only for [TO BE FILLED: purpose] and for no unlawful purpose.""",
        "Interest": """{n}.1 The Loan carries interest as follows: {interest}.
{n}.2 On any amount not paid on its due date, the Borrower shall pay additional interest of [TO BE FILLED: 2] per cent a year on the overdue amount until paid.
{n}.3 The rate of interest is within the limit allowed by the money-lending law of the State, where that law applies to the Lender. [VERIFY]""",
        "Repayment": """{n}.1 The Borrower shall repay the Loan with interest as follows: {repayment}.
{n}.2 The Borrower may prepay the whole or part of the Loan at any time, with interest up to the date of prepayment, after seven (7) days' notice, [TO BE FILLED: without any prepayment charge].
{n}.3 Every payment shall be applied first to interest due and then to principal.""",
        "Security and guarantee": """{n}.1 The Loan is secured by: {security}.
{n}.2 Where post-dated cheques are given, the Lender shall present each cheque only on or after its due date and only for the instalment then due, and shall return the remaining cheques when the Loan is fully repaid.""",
        "Promissory note": """{n}.1 On signing this Agreement, the Borrower shall sign a demand promissory note for the amount of the Loan in the form in the Schedule, as further evidence of the debt. The promissory note does not create a separate debt; a payment under this Agreement is also a payment under the note.""",
        "Representations of the borrower": """{n}.1 The Borrower confirms that the Borrower is competent to contract, that the information given to the Lender is true, that no proceeding is pending that may affect the Borrower's ability to repay, and that this Agreement does not breach any other agreement of the Borrower.""",
        "Events of default": """{n}.1 Each of the following is an event of default: (a) the Borrower fails to pay any amount within [TO BE FILLED: 15] days of its due date; (b) a cheque given under this Agreement is dishonoured; (c) a representation of the Borrower is found untrue; (d) the Borrower becomes insolvent or a proceeding for insolvency is admitted against the Borrower; (e) the security given is lost or substantially reduced in value and not replaced within thirty (30) days of notice.""",
        "Consequences of default": """{n}.1 On an event of default, the Lender may by written notice declare the whole outstanding Loan with interest immediately due, and may enforce the security and the guarantee.
{n}.2 The Borrower shall pay the reasonable costs, including legal fees, of recovering an amount due after default.""",
        "Lender's compliance": """{n}.1 Where the Lender lends money as a business, the Lender confirms that it holds the licence or registration required by the money-lending law of the State, or is exempt from it. [VERIFY]
{n}.2 The Lender shall give the Borrower a statement of account on request, and a no-dues letter and all security documents within fifteen (15) days of full repayment.""",
        "Governing law and dispute resolution": ARBITRATION,
        "Notices": NOTICES,
        "General": GENERAL_PERSONAL,
        "SCHEDULE - DEMAND PROMISSORY NOTE": """ON DEMAND I, [TO BE FILLED: Borrower's name], promise to pay [TO BE FILLED: Lender's name] or order the sum of Rs [TO BE FILLED] (Rupees [TO BE FILLED] only) with interest at [TO BE FILLED] per cent a year, for value received.
Place: {place}    Date: {date}
Signature of the Borrower across a revenue stamp: ____________________""",
    },
    "agr_settlement": {
        "RECITALS": """(A) WHEREAS disputes have arisen between the Parties as follows: {dispute} (the "Dispute");
(B) The Parties, to avoid further litigation and expense, have agreed to settle the Dispute fully and finally on the terms below, without any admission of liability;
NOW THEREFORE the Parties agree as follows:""",
        "Settlement amount and payment": """{n}.1 The Parties have agreed to settle the Dispute on the following terms: {terms}.
{n}.2 Each payment shall be made by bank transfer or demand draft on or before its due date, and the receiving Party shall acknowledge it in writing.""",
        "Obligations of the parties": """{n}.1 Each Party shall do everything required of it by this Agreement within the time stated, including [TO BE FILLED: return of goods / documents / possession, if any].""",
        "Withdrawal or compromise of pending cases": """{n}.1 The Parties shall file this Agreement in each case listed in the Schedule within [TO BE FILLED: 7] days of [TO BE FILLED: signing / the last payment], and shall jointly ask the court to record the compromise and dispose of the case accordingly (Code of Civil Procedure, 1908, Order XXIII Rule 3), or to permit withdrawal, as the case requires.
{n}.2 Where a case is for an offence that may be compounded (including a complaint under section 138 of the Negotiable Instruments Act, 1881), the complainant shall apply to compound it on receipt of the settlement amount.
{n}.3 No Party shall start any new proceeding on the Dispute.""",
        "Full and final settlement and release": """{n}.1 On performance of this Agreement, the Parties' claims against each other arising out of the Dispute are fully and finally settled, and each Party releases the other from all such claims, known or unknown, except the obligations under this Agreement.""",
        "Default": """{n}.1 If a Party fails to make a payment or do an act under this Agreement within [TO BE FILLED: 15] days of its due date despite written notice, the other Party may [TO BE FILLED: recover the whole unpaid amount at once / revive the pending cases / enforce this Agreement], in addition to any other remedy.""",
        "No admission and confidentiality": """{n}.1 This Agreement is a compromise and is not an admission of liability by any Party.
{n}.2 The Parties shall keep the terms of this Agreement confidential, except as needed to file it in court, to enforce it, or as required by law.""",
        "Mediated settlement": """{n}.1 [TO BE FILLED: Where this Agreement is reached in mediation under the Mediation Act, 2023 and authenticated by the mediator, it is final, binding and enforceable as if it were a decree of a court (section 27 of that Act). / Not applicable.]""",
        "Governing law and dispute resolution": ARBITRATION,
        "Notices": NOTICES,
        "General": GENERAL_PERSONAL,
        "SCHEDULE - PENDING CASES AND PAYMENT PLAN": """Pending cases: [TO BE FILLED: court, case number, parties, next date]
Payment plan: {terms}""",
    },
}

POA_COMMON = {
    "RECITALS": """(A) WHEREAS I, the Principal named above, am the owner of, or am concerned in, the property or matter described in the Schedule;
(B) I am unable to attend to it personally [TO BE FILLED: because ___], and wish to appoint the Attorney named above to act for me;
NOW KNOW ALL BY THESE PRESENTS as follows:""",
    "Accounts and duties": """{n}.1 The Attorney shall act in my best interest and with reasonable care, keep my money separate from the Attorney's own, keep proper accounts of all money received and spent, and give me the accounts whenever I ask.
{n}.2 The Attorney shall not make any personal profit from acting under this power, except [TO BE FILLED: reimbursement of expenses / the fee agreed].""",
    "Ratification": """{n}.1 I agree to ratify and confirm whatever the Attorney lawfully does under this power within its limits.""",
    "Duration and revocation": """{n}.1 This power remains in force [TO BE FILLED: until revoked / until ___ ].
{n}.2 I may revoke this power at any time by written notice to the Attorney; the revocation binds third parties from when they learn of it. This power also ends on my death or on my becoming of unsound mind.
{n}.3 This power of attorney cannot be signed electronically (Information Technology Act, 2000, First Schedule). Where it authorises the sale, gift, mortgage or lease of immovable property, it shall be registered and stamped as the State's law requires. [VERIFY]""",
    "SCHEDULE - PROPERTY OR MATTER": """{matter}""",
}
PERSONAL["agr_poa_special"] = POA_COMMON | {
    "Appointment": """{n}.1 I appoint the Attorney as my lawful attorney to do, in my name and on my behalf, the acts listed in clause 2 for the property or matter described in the Schedule, and for no other purpose.""",
    "Powers granted": """{n}.1 The Attorney may: {powers}.
{n}.2 The Attorney may sign, execute and present any paper needed for these acts, and appear for me before any office or authority for them.""",
    "Limits": """{n}.1 The Attorney may not sell, gift, mortgage or otherwise transfer the property, borrow money in my name, or appoint a substitute, unless clause 2 says so expressly.""",
}
PERSONAL["agr_poa_general"] = POA_COMMON | {
    "Appointment": """{n}.1 I appoint the Attorney as my general attorney to manage my affairs described below, in my name and on my behalf.""",
    "Powers granted": """{n}.1 The Attorney may: {powers}.
{n}.2 In particular and without limiting clause 2.1, the Attorney may: (a) manage, let and collect the rent of my property in the Schedule, and pay taxes and dues on it; (b) operate my bank account No. [TO BE FILLED] for these purposes; (c) appear for me before any government office, authority, court or tribunal, sign and file papers, and engage advocates; and (d) sign receipts and correspondence.""",
    "Limits": """{n}.1 The Attorney may not sell, gift, mortgage or otherwise transfer any immovable property, or borrow money in my name, [TO BE FILLED: unless expressly added here: ___].
{n}.2 The Attorney may not appoint a substitute without my written consent.""",
}


def _key(heading: str) -> tuple[str, str]:
    """'12. Notices' -> ('12', 'Notices'); 'RECITALS' -> ('', 'RECITALS')."""
    m = re.match(r"(\d+)\.\s+(.*)", heading)
    return (m.group(1), m.group(2)) if m else ("", heading)


def clause(fid: str, heading: str) -> str | None:
    """Drafted text for a section of an agreement, with its sub-clauses numbered; None if there is none."""
    from .agreement_clauses_business import BUSINESS  # noqa: PLC0415  (kept apart for size)
    n, name = _key(heading)
    own = PERSONAL.get(fid) or BUSINESS.get(fid) or {}
    text = own.get(name) or SHARED.get(name)
    if text is None:
        return None
    return text.replace("{n}", n)
