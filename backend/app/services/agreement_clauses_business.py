"""Full clause text for the business agreements (see agreement_clauses for the rules of writing)."""
from __future__ import annotations

from .agreement_clauses import (ARBITRATION, CONFIDENTIALITY, COURTS, LIABILITY, NOTICES, PERSONAL_DATA,
                                definitions)

NON_SOLICIT = """{n}.1 During this Agreement and for [TO BE FILLED: 12] months after it ends, neither Party shall, directly or indirectly, solicit for employment any employee of the other Party with whom it dealt under this Agreement. A general advertisement not aimed at those employees is not a breach.
{n}.2 Nothing in this Agreement restrains either Party from carrying on any lawful profession, trade or business after it ends (Indian Contract Act, 1872, section 27)."""

ANTI_BRIBERY = """{n}.1 Each Party shall comply with all laws applicable to it, including the Prevention of Corruption Act, 1988, and shall not offer, give or accept any bribe or improper payment in connection with this Agreement.
{n}.2 A breach of this clause is a material breach that entitles the other Party to terminate this Agreement at once by written notice."""

TERMINATION_COMMERCIAL = """{n}.1 This Agreement starts on the date of signing and continues for the term stated in the Schedule or the basic terms, unless ended earlier under this clause.
{n}.2 Either Party may terminate this Agreement by written notice if the other Party: (a) commits a material breach and does not remedy it within thirty (30) days of a written notice describing it; or (b) becomes insolvent, has a resolution plan, liquidator or administrator appointed, or ceases to carry on business.
{n}.3 Either Party may terminate this Agreement for convenience by giving [TO BE FILLED: 90] days' written notice.
{n}.4 Termination does not affect rights and obligations that arose before it, including payment for goods delivered or services performed up to the date of termination."""


def _schedule(*rows: str) -> str:
    return "\n".join(rows)


BUSINESS: dict[str, dict[str, str]] = {
    # ---------- Employment & HR ----------
    "agr_employment": {
        "RECITALS": """(A) WHEREAS the Employer wishes to employ the Employee, and the Employee wishes to be employed by the Employer, on the terms below;
NOW THEREFORE the Parties agree as follows:""",
        "Definitions and interpretation": definitions(
            ("Confidential Information", "all information of the Employer or its group companies, customers and suppliers, in any form, that is not public, including business plans, client lists, pricing, source code, designs and know-how"),
            ("Policies", "the Employer's written policies and rules in force from time to time, as notified to the Employee"),
            ("Work Product", "all work, inventions, designs, software and other material made by the Employee in the course of employment")),
        "Appointment, designation and place of work": """{n}.1 The Employer appoints the Employee as follows: {designation}.
{n}.2 The Employee's place of work is {location}. The Employer may transfer the Employee to another office or group company in India on reasonable notice, on terms no less favourable.""",
        "Commencement and probation": """{n}.1 The employment starts on {joining}.
{n}.2 The Employee shall be on probation for {probation}. The Employer may extend the probation once by up to the same period by written notice, or confirm the Employee in writing. During probation either Party may end the employment by [TO BE FILLED: 15] days' notice or pay in lieu.""",
        "Duties and exclusive service": """{n}.1 The Employee shall perform the duties of the role diligently and to the best of the Employee's ability, follow the lawful instructions of the Employer, and comply with the Policies.
{n}.2 During the employment the Employee shall work exclusively for the Employer and shall not take up any other employment, consultancy or business without the Employer's prior written consent.""",
        "Working hours, leave and holidays": """{n}.1 The working hours are as fixed by the Employer under the applicable law and the Policies. Overtime, where the law requires it to be paid, shall be paid at the rate the law fixes.
{n}.2 The Employee is entitled to holidays, annual leave, sick leave and maternity or other leave as provided by the applicable law and the Policies, whichever is more favourable.""",
        "Remuneration and benefits": """{n}.1 The Employer shall pay the Employee the remuneration set out in Annexure A, less tax deducted at source and other lawful deductions.
{n}.2 Salary shall be paid monthly before the expiry of the seventh (7th) day of the following month (Code on Wages, 2019, section 17(1)), by credit to the Employee's bank account.
{n}.3 The Employee shall be covered by provident fund, employees' state insurance and gratuity as the Code on Social Security, 2020 applies to the Employee.
{n}.4 Any bonus, incentive or increment is at the Employer's discretion under its Policies, except a bonus payable by law.""",
        "Policies and conduct": """{n}.1 The Employee shall comply with the Policies, including the code of conduct, information security, anti-bribery and prevention of sexual harassment policies.
{n}.2 The Employer has an Internal Committee under the Sexual Harassment of Women at Workplace (Prevention, Prohibition and Redressal) Act, 2013, and any complaint may be made to it.""",
        "Confidentiality": """{n}.1 The Employee shall keep all Confidential Information secret, use it only for the Employer's work, and not disclose it to anyone outside the Employer except as the work requires or the law compels.
{n}.2 This obligation continues after the employment ends, for as long as the information remains confidential.""",
        "Intellectual property": """{n}.1 All Work Product, and all intellectual property rights in it, belong to the Employer from creation. Copyright in a work made in the course of employment under a contract of service belongs to the Employer (Copyright Act, 1957, section 17(c)).
{n}.2 To the extent any right in the Work Product does not vest in the Employer by law, the Employee assigns it to the Employer, worldwide, for its full term, for no further consideration, and shall sign any paper needed to record or register it. This assignment is made under section 18 of the Copyright Act, 1957, for the whole world and the full term of the right.""",
        "Personal data": """{n}.1 The Employer shall process the Employee's personal data for the purposes of the employment, payroll, statutory compliance and its legitimate business needs, in accordance with the Digital Personal Data Protection Act, 2023.
{n}.2 The Employee shall handle the personal data of customers, colleagues and others only as the work requires and as the Policies direct.""",
        "Conflict of interest and non-solicitation": """{n}.1 The Employee shall disclose to the Employer any interest that conflicts with the Employer's business.
{n}.2 For [TO BE FILLED: 12] months after the employment ends, the Employee shall not solicit any employee of the Employer to leave it, and shall not use the Confidential Information to solicit its customers.
{n}.3 Nothing in this Agreement restrains the Employee from taking up any lawful employment, profession or business after the employment ends (Indian Contract Act, 1872, section 27).""",
        "Termination and notice": """{n}.1 After confirmation, either Party may end the employment by giving the following notice in writing: {notice}. The Employer may pay salary in lieu of notice, and may relieve the Employee earlier.
{n}.2 The Employer may end the employment without notice for proven misconduct, after an enquiry in accordance with the Policies and the principles of natural justice.
{n}.3 Where the Employee is a "worker" under the Industrial Relations Code, 2020, retrenchment shall be made only in accordance with that Code, including notice, compensation and intimation to the Government (section 70).
{n}.4 Wages due on resignation, removal, dismissal or retrenchment shall be paid within two (2) working days (Code on Wages, 2019, section 17(2)). The Employer shall issue a relieving letter and an experience certificate on completion of the handover.""",
        "Return of property and handover": """{n}.1 On the employment ending, or earlier on request, the Employee shall return all property of the Employer (including laptop, identity card, documents and data in any form), keep no copy, and complete the handover of work.""",
        "Governing law and jurisdiction": """{n}.1 This Agreement is governed by the laws of India.
{n}.2 Subject to the jurisdiction of the authorities under the labour laws, the courts at [TO BE FILLED: city] shall have jurisdiction over any dispute arising out of this Agreement.""",
        "Notices": NOTICES,
        "ANNEXURE A - COMPENSATION": """Annual cost to company and its break-up: {ctc}
[TO BE FILLED: basic, house rent allowance, special allowance, employer's provident fund contribution, gratuity, variable pay, other benefits]
At least fifty per cent of the total remuneration shall be wages within the meaning of the Code on Wages, 2019. [VERIFY]""",
    },
    "agr_recruitment": {
        "RECITALS": """(A) WHEREAS the Agency is in the business of recruitment and placement, and the Company wishes to engage the Agency to introduce candidates for its vacancies, on the terms below;
NOW THEREFORE the Parties agree as follows:""",
        "Definitions": definitions(("Candidate", "a person whose profile the Agency first introduces to the Company for a Role"),
                                   ("Role", "a vacancy listed in the Schedule or notified by the Company in writing"),
                                   ("Placement", "the Company's (or its group company's) offer of employment or engagement to a Candidate, accepted by the Candidate"),
                                   ("Annual Fixed CTC", "the fixed annual cost to company in the accepted offer, excluding variable pay, joining bonus and reimbursements")),
        "Appointment and scope": """{n}.1 The Company appoints the Agency, on a non-exclusive basis, to search for and introduce Candidates for the following roles: {roles}.
{n}.2 The Agency shall screen each Candidate, verify the information in the profile with the Candidate, and share it only with the Candidate's consent.""",
        "Introductions and candidate ownership": """{n}.1 A Candidate is treated as introduced by the Agency if the Company had not received that Candidate's profile from any other source in the previous [TO BE FILLED: 6] months, and the Company does not object within seven (7) days of receipt.
{n}.2 The fee is payable if the Company makes a Placement of a Candidate within [TO BE FILLED: 6] months of introduction, for any role.""",
        "Fees and payment": """{n}.1 For each Placement, the Company shall pay the Agency the following fee: {fee}, plus goods and services tax.
{n}.2 The Agency shall invoice on the Candidate's date of joining. Payment terms: {payment}.""",
        "Replacement or refund": """{n}.1 If a placed Candidate leaves, or is removed for reasons other than redundancy, within the following period of joining: {guarantee}, the Agency shall provide a suitable replacement for the same Role free of charge within [TO BE FILLED: 30] days, failing which it shall refund [TO BE FILLED: the fee / ___ per cent of the fee].""",
        "Agency's obligations and compliance": """{n}.1 The Agency shall not charge any fee to Candidates, shall not misrepresent any Role or Candidate, and shall comply with the applicable law, including any registration required of a private employment agency in the State. [VERIFY]
{n}.2 The Agency shall not introduce a Candidate who is an employee of the Company.""",
        "Candidates' personal data": PERSONAL_DATA,
        "Non-solicitation": """{n}.1 The Agency shall not, during this Agreement and for [TO BE FILLED: 12] months after a Placement, approach a placed Candidate for any other employment.
{n}.2 Nothing in this clause restrains any Candidate's right to seek employment.""",
        "Term and termination": """{n}.1 This Agreement is for the following term: {term}.
{n}.2 Either Party may end it by thirty (30) days' written notice. Fees for Placements made, or for Candidates introduced before termination and placed within the period in clause 3.2, remain payable.""",
        "SCHEDULE - ROLES, FEES AND GUARANTEE": _schedule("Roles and locations: {roles}", "Fee: {fee}", "Payment terms: {payment}",
                                                           "Replacement or refund period: {guarantee}", "Term: {term}"),
    },
    # ---------- Confidentiality & IP ----------
    "agr_nda_mutual": {
        "RECITALS": """(A) WHEREAS the Parties wish to exchange certain confidential information for the following purpose: {purpose} (the "Purpose");
(B) Each Party is willing to disclose such information only on the terms below;
NOW THEREFORE the Parties agree as follows:""",
        "Definitions": definitions(("Confidential Information", "all information disclosed by a Party (the \"Discloser\") to the other (the \"Recipient\"), before or after the date of this Agreement, in any form, that is marked confidential or would reasonably be understood to be confidential, including business, technical, financial and customer information, source code, designs and know-how"),
                                   ("Representatives", "a Party's directors, employees, professional advisers and contractors who need to know the Confidential Information for the Purpose")),
        "Obligations of confidentiality": """{n}.1 The Recipient shall: (a) keep the Confidential Information secret and protect it with at least the care it uses for its own confidential information, and no less than reasonable care; (b) use it only for the Purpose; and (c) disclose it only to its Representatives, who are bound by obligations of confidence no less strict, and for whose acts the Recipient is responsible.
{n}.2 The Recipient shall promptly notify the Discloser of any unauthorised use or disclosure it becomes aware of.""",
        "Exclusions": """{n}.1 Clause 2 does not apply to information that the Recipient can show: (a) is or becomes public otherwise than through a breach of this Agreement; (b) was lawfully known to it before disclosure; (c) is lawfully received from a third party without a duty of confidence; or (d) is developed independently without use of the Confidential Information.""",
        "Disclosure required by law": """{n}.1 The Recipient may disclose Confidential Information to the extent required by law, a court, a regulator or a stock exchange, after giving the Discloser prompt notice where the law allows, so that the Discloser may seek protection.""",
        "Personal data": PERSONAL_DATA,
        "No licence and no obligation": """{n}.1 All Confidential Information remains the property of the Discloser. No licence or right in it is granted, except to use it for the Purpose.
{n}.2 Confidential Information is given "as is". Neither Party is obliged to enter into any further transaction.""",
        "Return or destruction": """{n}.1 On the Discloser's written request, or when the Purpose ends, the Recipient shall return or destroy the Confidential Information and confirm it in writing, except copies it must keep by law or in automatic back-ups, which remain subject to this Agreement.""",
        "Term, termination and survival": """{n}.1 This Agreement applies to disclosures made during the following period, and its obligations continue for the following time: {term}. Obligations for trade secrets continue for as long as they remain trade secrets.
{n}.2 Either Party may end this Agreement by thirty (30) days' written notice; the obligations for information already disclosed continue as stated in clause {n}.1.""",
        "Remedies": """{n}.1 Each Party agrees that damages may not be an adequate remedy for a breach of this Agreement, and that the Discloser may seek an injunction or specific performance, in addition to any other remedy.""",
        "Non-solicitation": NON_SOLICIT,
        "Governing law and dispute resolution": ARBITRATION,
        "Notices": NOTICES,
    },
    "agr_nda_oneway": {
        "RECITALS": """(A) WHEREAS the Disclosing Party will disclose certain confidential information to the Receiving Party for the following purpose: {purpose} (the "Purpose");
NOW THEREFORE the Parties agree as follows:""",
        "Definitions": definitions(("Confidential Information", "all information disclosed by the Disclosing Party to the Receiving Party, before or after the date of this Agreement, in any form, that is marked confidential or would reasonably be understood to be confidential"),
                                   ("Representatives", "the Receiving Party's directors, employees, advisers and contractors who need to know the Confidential Information for the Purpose")),
        "Recipient's obligations": """{n}.1 The Receiving Party shall keep the Confidential Information secret with no less than reasonable care, use it only for the Purpose, and disclose it only to its Representatives bound by obligations no less strict, for whose acts it is responsible.
{n}.2 The Receiving Party shall not copy, reverse engineer or decompile any Confidential Information, except as the Purpose requires.""",
        "Exclusions": """{n}.1 Clause 2 does not apply to information that the Receiving Party can show is or becomes public otherwise than through a breach of this Agreement, was lawfully known to it before disclosure, is lawfully received from a third party without a duty of confidence, or is developed independently.""",
        "Disclosure required by law": """{n}.1 The Receiving Party may disclose Confidential Information to the extent required by law, a court or a regulator, after giving the Disclosing Party prompt notice where the law allows.""",
        "Personal data": PERSONAL_DATA,
        "Ownership and no licence": """{n}.1 All Confidential Information remains the property of the Disclosing Party, and no licence or right in it is granted except to use it for the Purpose.""",
        "Return or destruction": """{n}.1 On the Disclosing Party's request, the Receiving Party shall return or destroy the Confidential Information and confirm it in writing, except copies it must keep by law, which remain confidential.""",
        "Term, termination and survival": """{n}.1 This Agreement and its obligations apply for the following period: {term}. Obligations for trade secrets continue for as long as they remain trade secrets.""",
        "Remedies": """{n}.1 The Receiving Party agrees that damages may not be an adequate remedy for a breach, and that the Disclosing Party may seek an injunction or specific performance in addition to any other remedy.""",
        "Governing law and dispute resolution": ARBITRATION,
        "Notices": NOTICES,
    },
    "agr_ip_assignment": {
        "RECITALS": """(A) WHEREAS the Assignor is the author and owner of the works and rights described in the Schedule;
(B) The Assignee wishes to acquire, and the Assignor has agreed to assign, those rights, on the terms below;
NOW THEREFORE the Parties agree as follows:""",
        "Definitions": definitions(("Assigned IP", "the works and rights described in the Schedule, namely {works}, with all copyright, patent, design, trade mark and other intellectual property rights in them, in all versions, drafts and documentation")),
        "Assignment": """{n}.1 The Assignor assigns to the Assignee, absolutely, all right, title and interest in the Assigned IP, for the whole world and for the full term of each right, including all renewals, with the right to sue for past infringement.
{n}.2 This assignment is in writing and signed by the Assignor, and identifies the work, the rights assigned, their duration and territory (Copyright Act, 1957, section 19). If any right is not exercised by the Assignee within one year, it shall not lapse, the Parties agreeing otherwise under section 19(4). [VERIFY]""",
        "Consideration": """{n}.1 In consideration of the assignment, the Assignee shall pay the Assignor as follows: {consideration}.
{n}.2 The consideration is the full price of the Assigned IP, and no royalty is payable unless stated in clause {n}.1.""",
        "Patents, designs and trade marks": """{n}.1 The Assignor shall sign all papers and do all acts needed for the Assignee to apply for, record or register the Assigned IP in its name in any country, at the Assignee's cost.""",
        "Author's special rights": """{n}.1 The Assignor's right to claim authorship and to restrain distortion of the work prejudicial to the Assignor's honour or reputation continues under section 57 of the Copyright Act, 1957. The Assignor agrees not to assert those rights against modifications made by the Assignee in the normal course of using the work, to the extent the law allows.""",
        "Non-payment and termination": """{n}.1 If the Assignee fails to pay any consideration due within [TO BE FILLED: 30] days of written notice, the Assignor may recover it with interest; [TO BE FILLED: the assignment shall not be reversed / the rights shall revert to the Assignor on termination for non-payment].""",
        "Further assurance": """{n}.1 The Assignor shall, at the Assignee's request and cost, sign further documents and give evidence needed to perfect, defend or enforce the Assignee's rights in the Assigned IP.""",
        "Warranties": """{n}.1 The Assignor warrants that the Assignor is the sole author and owner of the Assigned IP; that it is original and does not infringe any third party's rights; that the Assignor has not assigned, licensed or encumbered it; and that no claim on it is pending or threatened.""",
        "Indemnity": """{n}.1 The Assignor shall indemnify the Assignee against losses and reasonable legal costs arising from a breach of the warranties in clause 8, provided the Assignee notifies the claim promptly and allows the Assignor to conduct the defence.""",
        "Confidentiality": CONFIDENTIALITY,
        "Governing law and dispute resolution": ARBITRATION,
        "Notices": NOTICES,
        "SCHEDULE - ASSIGNED INTELLECTUAL PROPERTY": _schedule("Works and rights assigned: {works}",
                                                               "Registrations or applications, if any: [TO BE FILLED]"),
    },
    # ---------- Commercial (goods) ----------
    "agr_distribution": {
        "RECITALS": """(A) WHEREAS the Company manufactures or markets the products described in the Schedule;
(B) The Company wishes to appoint the Distributor to distribute them in the Territory, and the Distributor has agreed, on the terms below;
NOW THEREFORE the Parties agree as follows:""",
        "Definitions": definitions(("Products", "the products listed in the Schedule: {products}"),
                                   ("Territory", "the area stated in the Schedule"),
                                   ("Price List", "the Company's price list for the Distributor in force from time to time"),
                                   ("Trade Marks", "the Company's trade marks and brand names used on the Products")),
        "Appointment": """{n}.1 The Company appoints the Distributor as its distributor of the Products in the following territory and on the following basis: {territory}.
{n}.2 The Distributor buys and resells the Products in its own name and on its own account; it is not an agent of the Company and cannot bind it.""",
        "Orders, delivery, title and risk": """{n}.1 The Distributor shall place written purchase orders, which bind the Company only when it accepts them in writing.
{n}.2 Delivery shall be [TO BE FILLED: ex-works the Company's warehouse / delivered at the Distributor's premises]. Risk in the Products passes on delivery, and title passes on [TO BE FILLED: delivery / full payment] (Sale of Goods Act, 1930, sections 19 to 26).""",
        "Prices and payment": """{n}.1 Prices and payment: {pricing}.
{n}.2 The Company may revise the Price List by thirty (30) days' written notice; accepted orders are supplied at the price in force on acceptance.
{n}.3 The Distributor is free to fix its own resale prices; any price the Company suggests is only a recommendation.
{n}.4 Late payments carry interest at [TO BE FILLED: 18] per cent a year. If the Distributor is a micro or small enterprise, the Company shall pay amounts due to it within the time and with the interest provided by the Micro, Small and Medium Enterprises Development Act, 2006.""",
        "Minimum purchase and targets": """{n}.1 The Distributor shall use its best efforts to meet the following minimum purchases or targets: {targets}.
{n}.2 If the Distributor fails to meet the targets for [TO BE FILLED: two consecutive quarters], the Company may, as its only remedy, make the appointment non-exclusive or terminate this Agreement by sixty (60) days' notice.""",
        "Distributor's obligations": """{n}.1 The Distributor shall promote the Products actively in the Territory; keep adequate stock, premises, staff and vehicles; store and handle the Products as instructed; give the Company monthly reports of sales and stock; and hold all licences its business requires.
{n}.2 The Distributor shall not alter the Products or their packaging, and shall comply with the law on labelling and consumer protection, including the Legal Metrology Act, 2009 where it applies.""",
        "Company's obligations": """{n}.1 The Company shall supply the Products ordered and accepted, give marketing material and product training, and refer to the Distributor enquiries from the Territory.""",
        "Trade marks": """{n}.1 The Company grants the Distributor a non-exclusive, non-transferable licence to use the Trade Marks in the Territory during this Agreement only to promote and sell the Products.
{n}.2 The Distributor shall not register or use any mark or domain name similar to the Trade Marks, and shall stop all use when this Agreement ends.""",
        "Quality, warranty, returns and recall": """{n}.1 The Company warrants that the Products shall conform to their specifications and be free from defects in materials and workmanship for [TO BE FILLED: 12 months / the period on the label].
{n}.2 Defective Products notified within [TO BE FILLED: 7] days of delivery (or of discovery, for hidden defects) shall be replaced or credited by the Company.
{n}.3 The Distributor shall keep records enabling the Products to be traced, and shall carry out any recall the Company or a regulator requires, at the Company's cost unless the Distributor caused it.""",
        "Confidentiality": CONFIDENTIALITY,
        "Anti-bribery and compliance": ANTI_BRIBERY,
        "Term and termination": """{n}.1 This Agreement is for the following term: {term}, and may be renewed in writing.
""" + TERMINATION_COMMERCIAL.split("\n", 1)[1],
        "Consequences of termination": """{n}.1 On termination the Distributor shall pay all amounts due, stop using the Trade Marks, and return the Company's material. The Company may buy back saleable stock at the price paid by the Distributor, less [TO BE FILLED: 10] per cent.
{n}.2 No compensation for goodwill or loss of clientele is payable on expiry or lawful termination.""",
        "SCHEDULE - PRODUCTS, TERRITORY, PRICES AND TARGETS": _schedule("Products: {products}", "Territory and exclusivity: {territory}",
                                                                         "Term: {term}", "Prices and payment: {pricing}", "Minimum purchase / targets: {targets}"),
    },
    "agr_supply": {
        "RECITALS": """(A) WHEREAS the Supplier manufactures or deals in the goods described in the Schedule, and the Buyer wishes to buy them from time to time, on the terms below;
NOW THEREFORE the Parties agree as follows:""",
        "Definitions": definitions(("Goods", "the goods described in the Schedule: {goods}"),
                                   ("Specifications", "the specifications, drawings and quality standards in the Schedule or a Purchase Order"),
                                   ("Purchase Order", "a written order for Goods issued by the Buyer under this Agreement")),
        "Supply and purchase orders": """{n}.1 The Supplier shall supply, and the Buyer shall buy, the Goods ordered by Purchase Orders. A Purchase Order binds the Supplier if not rejected in writing within [TO BE FILLED: 3] working days.
{n}.2 These terms prevail over any terms in a Purchase Order, invoice or delivery note, unless both Parties sign an amendment.""",
        "Specifications and quality": """{n}.1 The Goods shall conform to the Specifications, be of merchantable quality, fit for the purpose made known in the Purchase Order (Sale of Goods Act, 1930, section 16), new, and free from defects and encumbrances.
{n}.2 The Supplier shall maintain a quality system, allow the Buyer to inspect its facilities on reasonable notice, and give certificates of analysis or test reports with each delivery where the Specifications require them.""",
        "Delivery, title and risk": """{n}.1 Delivery: {delivery}. Time of delivery is of the essence.
{n}.2 Title and risk in the Goods pass to the Buyer on delivery at the agreed place, unless the Parties agree otherwise in writing.""",
        "Inspection and acceptance": """{n}.1 The Buyer may inspect the Goods within [TO BE FILLED: 10] days of delivery and reject Goods that do not conform, by written notice. The Buyer is not treated as having accepted the Goods until it has had a reasonable opportunity to examine them (Sale of Goods Act, 1930, sections 41 and 42).
{n}.2 The Supplier shall collect rejected Goods at its cost and replace them, or refund the price, within [TO BE FILLED: 7] days.""",
        "Price and taxes": """{n}.1 Price and quantity: {price}. Prices are fixed for the term unless revised by written agreement.
{n}.2 Goods and services tax shall be paid in addition against a valid tax invoice; the Supplier shall file its returns so that the Buyer can take input tax credit, and shall indemnify the Buyer for credit lost through the Supplier's default.""",
        "Payment": """{n}.1 Payment terms: {payment}, against a correct invoice.
{n}.2 If the Supplier is a micro or small enterprise, the Buyer shall pay within the time allowed by section 15 of the Micro, Small and Medium Enterprises Development Act, 2006 (not more than forty-five (45) days from acceptance), failing which interest under section 16 of that Act is payable.""",
        "Liquidated damages for delay": """{n}.1 For each week of delay in delivery attributable to the Supplier, the Supplier shall pay the Buyer [TO BE FILLED: 0.5] per cent of the price of the delayed Goods, up to a maximum of [TO BE FILLED: 10] per cent, as a genuine pre-estimate of the Buyer's loss. The Buyer may also terminate the Purchase Order if the maximum is reached.""",
        "Warranties": """{n}.1 The Supplier warrants that the Goods shall conform to clause 3 for the following period from delivery: {warranty}, and shall repair or replace any Goods that fail within it, at its cost, within [TO BE FILLED: 15] days of notice.""",
        "Indemnity and insurance": """{n}.1 The Supplier shall indemnify the Buyer against losses and reasonable legal costs arising from defective Goods, infringement of a third party's intellectual property by the Goods, or the Supplier's breach of law.
{n}.2 The Supplier shall maintain product liability and transit insurance for adequate amounts with reputed insurers, and show proof on request.""",
        "Limitation of liability": LIABILITY,
        "Confidentiality": CONFIDENTIALITY,
        "Term and termination": TERMINATION_COMMERCIAL,
        "Compliance": ANTI_BRIBERY + "\n{n}.3 The Supplier shall comply with all laws on labour, safety and environment in making the Goods, and shall not use child or forced labour.",
        "SCHEDULE - GOODS, SPECIFICATIONS, PRICES AND DELIVERY": _schedule("Goods and specifications: {goods}", "Price and quantity: {price}",
                                                                            "Delivery: {delivery}", "Payment: {payment}", "Warranty period: {warranty}"),
    },
    # ---------- Services & technology ----------
    "agr_consultancy": {
        "RECITALS": """(A) WHEREAS the Consultant has expertise in the services described in Schedule 1, and the Company wishes to engage the Consultant to provide them, on the terms below;
NOW THEREFORE the Parties agree as follows:""",
        "Definitions": definitions(("Services", "the services and deliverables described in Schedule 1: {services}"),
                                   ("Deliverables", "everything the Consultant makes or provides to the Company under this Agreement"),
                                   ("Fees", "the fees stated in Schedule 1")),
        "Engagement and scope": """{n}.1 The Company engages the Consultant to provide the Services, and the Consultant agrees to provide them with due skill, care and diligence, in accordance with good industry practice.
{n}.2 A change to the Services shall be agreed in writing, with any change to the Fees and timelines.""",
        "Independent contractor": """{n}.1 The Consultant is an independent contractor and not an employee, agent or partner of the Company. The Consultant decides the manner of performing the Services, and is responsible for the Consultant's own taxes, insurance and statutory contributions.
{n}.2 The Consultant has no authority to bind the Company.""",
        "Term": """{n}.1 This Agreement is for the following term: {term}, unless ended earlier under clause 12.""",
        "Fees, expenses and taxes": """{n}.1 The Company shall pay the Fees as follows: {fees}, against a correct invoice.
{n}.2 The Company shall reimburse reasonable out-of-pocket expenses approved by it in writing beforehand, against receipts.
{n}.3 Goods and services tax, where applicable, is payable in addition. The Company may deduct tax at source as the law requires and shall give the certificate.""",
        "Consultant's obligations": """{n}.1 The Consultant shall perform the Services personally [TO BE FILLED: or through personnel approved by the Company], meet the agreed timelines, follow the Company's reasonable site, security and conduct rules, and report progress as the Company asks.
{n}.2 The Consultant shall disclose any conflict of interest and shall not, without consent, provide similar services to a direct competitor of the Company on the same project during the term.""",
        "Intellectual property": """{n}.1 All intellectual property rights in the Deliverables vest in the Company on payment of the Fees for them. The Consultant assigns those rights to the Company, worldwide and for their full term (Copyright Act, 1957, sections 18 and 19), and shall sign any paper needed to record them.
{n}.2 The Consultant keeps its pre-existing tools, methods and know-how, and grants the Company a perpetual, royalty-free, non-exclusive licence to use any of them embedded in the Deliverables.""",
        "Confidentiality": CONFIDENTIALITY,
        "Personal data": PERSONAL_DATA,
        "Warranties and indemnity": """{n}.1 The Consultant warrants that the Services shall be performed with due skill and care, and that the Deliverables shall not infringe any third party's intellectual property.
{n}.2 The Consultant shall indemnify the Company against losses and reasonable legal costs arising from a breach of the warranty in clause {n}.1, the Consultant's breach of law, or any claim that the Consultant is the Company's employee.""",
        "Limitation of liability": LIABILITY,
        "Termination": TERMINATION_COMMERCIAL.replace("{n}.1 This Agreement starts on the date of signing and continues for the term stated in the Schedule or the basic terms, unless ended earlier under this clause.\n", "{n}.1 This Agreement may be ended only as provided in this clause.\n"),
        "Non-solicitation": NON_SOLICIT,
        "SCHEDULE 1 - SERVICES, DELIVERABLES AND FEES": _schedule("Services and deliverables: {services}", "Fees and payment: {fees}",
                                                                   "Term: {term}", "Timelines and milestones: [TO BE FILLED]"),
    },
    "agr_services": {
        "RECITALS": """(A) WHEREAS the Service Provider is in the business of providing the services described in the Schedule, and the Client wishes to obtain them, on the terms below;
NOW THEREFORE the Parties agree as follows:""",
        "Definitions": definitions(("Services", "the services described in the Schedule and in each Statement of Work: {services}"),
                                   ("Statement of Work", "a document signed by both Parties describing particular Services, deliverables, timelines and fees"),
                                   ("Service Levels", "the service levels stated in the Schedule"),
                                   ("Client Data", "all data and material given by the Client or processed for it under this Agreement")),
        "Services and statements of work": """{n}.1 The Service Provider shall provide the Services described in the Schedule and in each Statement of Work. Each Statement of Work is governed by this Agreement; if they conflict, this Agreement prevails unless the Statement of Work expressly says otherwise.
{n}.2 Changes shall be agreed through a written change request stating their effect on fees and timelines.""",
        "Service levels": """{n}.1 The Service Provider shall meet the following service levels: {sla}.
{n}.2 If a Service Level is missed, the Service Provider shall credit the Client the service credits stated in the Schedule, as a price adjustment and not a penalty, and shall prepare a remediation plan. Repeated failure as defined in the Schedule is a material breach.""",
        "Personnel": """{n}.1 The Service Provider shall use suitably qualified and experienced personnel, who remain its employees or contractors; it is responsible for their wages, statutory contributions and conduct.
{n}.2 The Client may, for reasonable cause, ask for the replacement of any person, and the Service Provider shall replace that person promptly.""",
        "Client's obligations": """{n}.1 The Client shall give the information, access, approvals and decisions reasonably needed for the Services, on time. The Service Provider is not liable for a delay caused by the Client's failure to do so.""",
        "Fees, invoicing and taxes": """{n}.1 The Client shall pay the fees as follows: {fees}.
{n}.2 The Service Provider shall invoice [TO BE FILLED: monthly in arrears]. The Client shall pay undisputed amounts within [TO BE FILLED: 30] days of a correct invoice, and shall notify any dispute within fifteen (15) days of receipt. If the Service Provider is a micro or small enterprise, the time and interest under the Micro, Small and Medium Enterprises Development Act, 2006 apply.
{n}.3 Goods and services tax is payable in addition; tax deducted at source shall be certified.""",
        "Intellectual property": """{n}.1 Deliverables made specifically for the Client, and the intellectual property in them, belong to the Client on payment for them, and the Service Provider assigns them accordingly.
{n}.2 Each Party keeps its pre-existing intellectual property. The Service Provider grants the Client a non-exclusive, perpetual, royalty-free licence to use any of its pre-existing material included in the Deliverables, for the Client's business.""",
        "Confidentiality": CONFIDENTIALITY,
        "Data protection and security": PERSONAL_DATA + """
{n}.3 The Service Provider shall maintain reasonable security safeguards, including access control, encryption where appropriate and staff training, and shall notify the Client of any security incident affecting Client Data without undue delay, and in any case within [TO BE FILLED: 24] hours of becoming aware of it.""",
        "Warranties": """{n}.1 The Service Provider warrants that the Services shall be performed with reasonable skill and care in accordance with good industry practice, by appropriately qualified personnel, and in compliance with applicable law.""",
        "Indemnity": """{n}.1 The Service Provider shall indemnify the Client against losses and reasonable legal costs arising from a third-party claim that the Deliverables infringe its intellectual property, a breach of clause 9 (Data protection and security), or a claim by the Service Provider's personnel.
{n}.2 The Client shall notify any claim promptly and allow the Service Provider to conduct the defence.""",
        "Limitation of liability": LIABILITY,
        "Term and termination": """{n}.1 This Agreement is for the following term: {term}.
""" + TERMINATION_COMMERCIAL.split("\n", 1)[1],
        "Exit and transition": """{n}.1 On termination or expiry, the Service Provider shall, for up to [TO BE FILLED: 90] days and at its then rates, give the Client reasonable help to transfer the Services to the Client or a new provider, return all Client Data in a usable format, and then delete it, confirming the deletion in writing.""",
        "Force majeure": None,
        "Non-solicitation": NON_SOLICIT,
        "SCHEDULE - SERVICES, SERVICE LEVELS AND FEES": _schedule("Services: {services}", "Service levels and service credits: {sla}",
                                                                  "Fees and payment: {fees}", "Term: {term}"),
    },
    "agr_software": {
        "RECITALS": """(A) WHEREAS the Provider owns or has the right to license the software or service described in the Schedule, and the Customer wishes to use it, on the terms below;
NOW THEREFORE the Parties agree as follows:""",
        "Definitions": definitions(("Software", "the software or online service described in the Schedule: {software}, with its documentation and updates"),
                                   ("Authorised Users", "the Customer's employees and contractors permitted to use the Software, up to the number in the Schedule"),
                                   ("Customer Data", "all data entered into or processed by the Software for the Customer"),
                                   ("Service Levels", "the availability and support levels in the Schedule")),
        "Grant of licence or access": """{n}.1 The Provider grants the Customer a non-exclusive, non-transferable right for its Authorised Users to use the Software for the Customer's internal business, on the following scope and term: {scope}.
{n}.2 Where the Software is a hosted service, the Provider shall make it available online; where it is installed, the Provider licenses the object code only. This licence is granted under section 30 of the Copyright Act, 1957.
{n}.3 The licence extends to the territory stated in clause {n}.1 or, if none is stated, to India, and lasts for the term of this Agreement (Copyright Act, 1957, sections 19 and 30A).""",
        "Restrictions": """{n}.1 The Customer shall not: copy, modify or create derivative works of the Software except as the law allows for back-up and interoperability (Copyright Act, 1957, section 52); reverse engineer it; sub-license, rent or resell it; or use it to build a competing product or in breach of law.""",
        "Implementation and acceptance": """{n}.1 The Provider shall implement and configure the Software as described in the Schedule. The Customer shall test it within [TO BE FILLED: 15] days and either accept it or list material non-conformities, which the Provider shall correct and resubmit. Use in live operation is acceptance.""",
        "Support and service levels": """{n}.1 The Provider shall provide support and meet the following service levels: {support}.
{n}.2 If availability falls below the Service Level in a month, the Customer shall receive the service credits in the Schedule. Scheduled maintenance notified at least forty-eight (48) hours in advance does not count as downtime.""",
        "Fees and taxes": """{n}.1 The Customer shall pay the fees as follows: {fees}.
{n}.2 Fees are payable [TO BE FILLED: annually in advance] within [TO BE FILLED: 30] days of a correct invoice; goods and services tax is payable in addition; tax deducted at source shall be certified.
{n}.3 Fees may be increased on renewal by up to [TO BE FILLED: 7] per cent a year, by sixty (60) days' written notice.""",
        "Customer Data": """{n}.1 The Customer owns the Customer Data. The Provider shall use it only to provide the Software, shall not sell it, and shall process personal data in it only on the Customer's instructions and in accordance with the Digital Personal Data Protection Act, 2023.
{n}.2 Customer Data shall be stored in [TO BE FILLED: India / the locations listed in the Schedule], and the Provider shall not move it elsewhere without the Customer's written consent.""",
        "Security and incident reporting": """{n}.1 The Provider shall maintain information security measures meeting [TO BE FILLED: ISO/IEC 27001 or an equivalent standard], including encryption in transit and at rest, access control, logging and regular testing, and shall share its latest audit report on request.
{n}.2 The Provider shall notify the Customer of any security incident affecting Customer Data without undue delay, and in any case within [TO BE FILLED: 24] hours of becoming aware of it, so that the Customer can meet its own reporting duties, including to CERT-In where they apply. [VERIFY]""",
        "Intellectual property": """{n}.1 The Provider and its licensors keep all rights in the Software. Feedback from the Customer may be used by the Provider freely.
{n}.2 Customisations paid for by the Customer belong to [TO BE FILLED: the Provider, licensed to the Customer as part of the Software / the Customer].""",
        "Third-party and open-source components": """{n}.1 The Provider shall list in the documentation any open-source components included in the Software and their licences, and warrants that their use does not require the Customer to disclose its own code or data.""",
        "Warranties": """{n}.1 The Provider warrants that the Software will perform materially in accordance with its documentation, that updates will not materially reduce its functionality, and that it has been scanned for and is free from known malicious code. The Customer's remedy for breach is correction or, failing that, a refund of the fees for the period affected.""",
        "IP indemnity": """{n}.1 The Provider shall defend and indemnify the Customer against any third-party claim that the Software infringes its intellectual property in India [TO BE FILLED: or elsewhere], and pay the damages and costs awarded or agreed.
{n}.2 If such a claim is made, the Provider may modify or replace the Software, obtain a licence, or, if neither is reasonably possible, end the licence and refund the prepaid fees for the unused period.""",
        "Limitation of liability": LIABILITY,
        "Confidentiality": CONFIDENTIALITY,
        "Source code escrow": """{n}.1 [TO BE FILLED: The Provider shall deposit the source code of the Software, with build instructions, with ___ (escrow agent) and update it on each major release. The Customer may obtain it if the Provider becomes insolvent or stops supporting the Software. / Not applicable.]""",
        "Term, suspension and termination": """{n}.1 This Agreement is for the term stated in clause 2.1 and renews for successive periods of [TO BE FILLED: 1 year] unless either Party gives sixty (60) days' notice of non-renewal.
{n}.2 The Provider may suspend access only for non-payment continuing thirty (30) days after written notice, or to prevent an immediate security threat, and shall restore access promptly once the cause is removed.
""" + TERMINATION_COMMERCIAL.split("\n", 1)[1].replace("{n}.4 Termination does not", "{n}.5 Termination does not")
        .replace("{n}.3 Either Party may terminate this Agreement for convenience", "{n}.4 The Customer may terminate this Agreement for convenience")
        .replace("{n}.2 Either Party may terminate", "{n}.3 Either Party may terminate"),
        "Exit": """{n}.1 For [TO BE FILLED: 60] days after this Agreement ends, the Provider shall let the Customer export all Customer Data in a standard machine-readable format, and shall then delete it from its systems and back-ups within [TO BE FILLED: 90] days, confirming the deletion in writing.""",
        "SCHEDULE - SERVICE DESCRIPTION, SERVICE LEVELS AND FEES": _schedule("Software / service: {software}", "Scope and term: {scope}",
                                                                              "Support and uptime: {support}", "Fees and payment: {fees}"),
    },
    # ---------- MoU ----------
    "agr_mou": {
        "RECITALS": """(A) WHEREAS the Parties wish to work together for the following purpose: {purpose} (the "Purpose");
(B) This Memorandum records their present understanding and the steps towards a definitive agreement;
NOW THEREFORE the Parties record as follows:""",
        "Purpose and scope": """{n}.1 The Parties shall cooperate in good faith towards the Purpose, and shall try to sign a definitive agreement by [TO BE FILLED: date].""",
        "Roles and contributions": """{n}.1 The [TO BE FILLED: first Party] shall [TO BE FILLED: its role and contribution].
{n}.2 The [TO BE FILLED: second Party] shall [TO BE FILLED: its role and contribution].""",
        "Steps and timelines": """{n}.1 The Parties shall take the following steps: [TO BE FILLED: step, responsible Party, date].""",
        "Costs": """{n}.1 Each Party shall bear its own costs incurred in connection with this Memorandum, unless the Parties agree otherwise in writing.""",
        "Binding and non-binding parts": """{n}.1 Except clauses {n}, 6 (Confidentiality), 7 (Exclusivity), 8 (Term and termination), 9 (Governing law and dispute resolution), 10 (Notices) and 11 (General), which bind the Parties, this Memorandum records intentions only and does not create a legally binding obligation to do the things described or to enter into a definitive agreement.""",
        "Exclusivity": """{n}.1 [TO BE FILLED: For ___ months from the date of this Memorandum, neither Party shall negotiate with a third party for the same Purpose. / There is no exclusivity.]""",
        "Term and termination": """{n}.1 This Memorandum ends on the earliest of: the signing of the definitive agreement; [TO BE FILLED: date]; or thirty (30) days after either Party's written notice. Clauses 6, 9 and 10 survive for [TO BE FILLED: 2] years.""",
        "General": """{n}.1 No Party may assign this Memorandum. It may be changed only in writing signed by both Parties. It may be signed in counterparts and electronically.
{n}.2 Nothing in this Memorandum creates a partnership, joint venture or agency between the Parties.""",
    },
    # ---------- Firms and companies ----------
    "agr_partnership": {
        "RECITALS": """(A) WHEREAS the Partners have agreed to carry on business in partnership, sharing its profits, on the terms below (Indian Partnership Act, 1932, section 4);
NOW THIS DEED WITNESSES as follows:""",
        "Name and place of business": """{n}.1 The firm and its business are: {firm} (the "Firm").
{n}.2 The principal place of business is [TO BE FILLED: address]. The Partners may open branches by mutual consent.""",
        "Nature of business": """{n}.1 The business of the Firm shall be as stated in clause 1.1, and any other lawful business the Partners agree on in writing.""",
        "Commencement and duration": """{n}.1 The partnership starts on {date} and its duration is: {duration}.""",
        "Capital": """{n}.1 The capital of the Firm shall be contributed by the Partners as stated in the Schedule. Further capital shall be brought in the proportion agreed by all the Partners.
{n}.2 Interest on capital shall be [TO BE FILLED: ___ per cent a year, within the limit allowed for deduction under the Income-tax law / not payable].""",
        "Profits and losses": """{n}.1 The net profits and losses of the Firm, after interest on capital and remuneration to working Partners, shall be shared in the proportions stated in the Schedule.""",
        "Working partners and remuneration": """{n}.1 The following Partners shall be working partners and attend to the business: [TO BE FILLED]. They shall be paid remuneration of [TO BE FILLED: amount or formula], within the limit allowed for deduction under the Income-tax law.""",
        "Management, banking and authority": """{n}.1 Every Partner may take part in the conduct of the business (Indian Partnership Act, 1932, section 12). Decisions on ordinary matters shall be taken by a majority; a change in the nature of the business, borrowing above Rs [TO BE FILLED], admission of a partner and sale of the business require the consent of all the Partners.
{n}.2 The Firm's bank accounts shall be operated by [TO BE FILLED: any one Partner / any two Partners jointly].""",
        "Books of account and audit": """{n}.1 Proper books of account shall be kept at the principal place of business, open to every Partner, and closed on 31 March each year. The accounts shall be audited where the law requires.""",
        "Duties and restrictions": """{n}.1 Every Partner shall be just and faithful to the others, render true accounts, and account for any profit from a transaction of the Firm or use of its property, name or business connection (sections 9 and 16).
{n}.2 No Partner shall, without the consent of the others, carry on a competing business while a Partner (section 11(2)), stand surety for anyone in the Firm's name, or assign the Partner's share.""",
        "Admission of a new partner": """{n}.1 A new partner may be admitted only with the consent of all the existing Partners, on the terms then agreed in writing (section 31).""",
        "Retirement": """{n}.1 A Partner may retire by giving [TO BE FILLED: three months'] written notice to the others. The retiring Partner's share shall be settled on the basis of accounts made up to the date of retirement, [TO BE FILLED: including / excluding] goodwill, and paid within [TO BE FILLED: six] months.
{n}.2 The retiring Partner and the Firm shall give public notice of the retirement (section 32(3)).""",
        "Death or insolvency of a partner": """{n}.1 The death or insolvency of a Partner shall not dissolve the Firm between the remaining Partners; the share of the deceased or insolvent Partner shall be settled as in clause 11.1 with the legal representatives or the official assignee (section 42).""",
        "Dissolution and settlement of accounts": """{n}.1 The Firm may be dissolved with the consent of all the Partners, or as provided in the Indian Partnership Act, 1932. On dissolution, the assets shall be applied to pay the Firm's debts, then each Partner's advances and capital, and the residue shared in the profit-sharing ratio (section 48).""",
        "Registration of the firm": """{n}.1 The Partners shall apply to register the Firm with the Registrar of Firms of the State (section 58), because an unregistered firm cannot sue a third party or a partner to enforce a right arising from a contract (section 69). Any change shall be notified to the Registrar.""",
        "SCHEDULE - PARTNERS, CAPITAL AND PROFIT SHARE": """{partners}""",
    },
    "agr_llp": {
        "RECITALS": """(A) WHEREAS the Partners have incorporated, or are incorporating, a limited liability partnership under the Limited Liability Partnership Act, 2008, and wish to record their mutual rights and duties and those of the LLP;
NOW THIS AGREEMENT WITNESSES as follows:""",
        "Name, office and business": """{n}.1 The LLP and its business are: {llp} (the "LLP").
{n}.2 The registered office of the LLP is at [TO BE FILLED: address].""",
        "Partners and designated partners": """{n}.1 The partners of the LLP are as stated in the Schedule.
{n}.2 The designated partners are: {designated}. The LLP shall at all times have at least two designated partners who are individuals, at least one of whom is resident in India (section 7).""",
        "Contribution": """{n}.1 Each partner shall contribute to the LLP as stated in the Schedule. Contribution may be money, property or services, valued as agreed (section 32).""",
        "Profits and losses": """{n}.1 The profits and losses of the LLP shall be shared among the partners in the proportions stated in the Schedule.""",
        "Management and decisions": """{n}.1 Decisions on ordinary matters shall be taken by a majority of the partners; a change in the business, admission of a partner, borrowing above Rs [TO BE FILLED], sale of the business and any change to this Agreement require the consent of [TO BE FILLED: all the partners / partners holding ___ per cent of the contribution].
{n}.2 A meeting of the partners may be held on seven (7) days' notice; minutes shall be kept.""",
        "Authority of partners": """{n}.1 Every partner is an agent of the LLP, but not of the other partners (section 26). The bank accounts shall be operated by [TO BE FILLED].""",
        "Accounts and audit": """{n}.1 The LLP shall keep proper books of account, prepare its statement of account and solvency, and file it and the annual return with the Registrar within the times the Act and rules fix; its accounts shall be audited where the rules require.""",
        "Admission of a new partner": """{n}.1 A new partner may be admitted with the consent of the partners required by clause 5.1, by signing a deed of adherence to this Agreement; the change shall be filed with the Registrar within thirty (30) days (section 25).""",
        "Cessation of a partner": """{n}.1 A partner may cease to be a partner by giving at least thirty (30) days' written notice to the other partners (section 24). The outgoing partner shall be paid the capital contributed and the share of accumulated profits, less losses, as on the date of cessation, within [TO BE FILLED] months.""",
        "Duties of partners": """{n}.1 Every partner shall act in good faith in the interest of the LLP, account for any benefit derived without consent from a transaction concerning the LLP or its name or property, and not carry on a competing business while a partner without the consent of the others.""",
        "Winding up": """{n}.1 The LLP may be wound up voluntarily or by the Tribunal under the Act and the rules. On winding up, the assets shall be applied as the law provides, and the surplus shared in the profit-sharing ratio.""",
        "Filing of this agreement": """{n}.1 This Agreement and any change to it shall be filed with the Registrar in the prescribed form within thirty (30) days of its signing or change (section 23(2)).""",
        "SCHEDULE - PARTNERS, CONTRIBUTION AND SHARE": """{partners}""",
    },
    "agr_sha": {
        "RECITALS": """(A) WHEREAS the Company is {company};
(B) The Shareholders hold the shares of the Company as stated in the Schedule, and wish to record their rights and obligations as shareholders and the conduct of the Company's affairs;
NOW THEREFORE the Parties agree as follows:""",
        "Shareholding and capital": """{n}.1 The shareholding of the Company on the date of this Agreement is as follows: {holding}.
{n}.2 New shares shall first be offered to the existing Shareholders in proportion to their holdings, except shares issued under an employee stock option plan approved under clause 3.""",
        "Board of directors": """{n}.1 The board of directors and the reserved matters are as follows: {board}.
{n}.2 Each Shareholder entitled to nominate a director may remove and replace its nominee. The quorum for a board meeting shall include [TO BE FILLED: one nominee of each Shareholder entitled to nominate], and an adjourned meeting may proceed without it.""",
        "Reserved matters": """{n}.1 The Company shall not do any of the following without the prior written consent of [TO BE FILLED: all the Shareholders / Shareholders holding ___ per cent]: change its memorandum or articles; issue, buy back or reduce shares; change its business; borrow or give guarantees above Rs [TO BE FILLED]; sell a substantial part of its business or assets; approve the annual budget; appoint or remove the chief executive; enter into a related-party transaction; or start winding up.""",
        "Founders' commitment": """{n}.1 Each founder shall devote full working time to the Company for at least [TO BE FILLED: 3] years. The founders' shares shall vest over [TO BE FILLED: 4] years as stated in the Schedule; unvested shares of a founder who leaves may be bought by the Company or the other Shareholders at [TO BE FILLED: face value / fair value].""",
        "Transfer of shares": """{n}.1 No Shareholder shall transfer any share except in accordance with this clause and the articles (Companies Act, 2013, section 58).
{n}.2 Right of first refusal: a Shareholder wishing to sell shall first offer them to the other Shareholders on the same terms, who may buy within thirty (30) days.
{n}.3 Tag-along: if Shareholders holding [TO BE FILLED: 50] per cent or more agree to sell to a third party, the others may sell their shares on the same terms.
{n}.4 Drag-along: [TO BE FILLED: if Shareholders holding ___ per cent agree to sell all their shares to a bona fide third party, they may require the others to sell on the same terms.]""",
        "Information rights": """{n}.1 The Company shall give each Shareholder holding at least [TO BE FILLED: 5] per cent its quarterly management accounts within forty-five (45) days of the quarter's end, and its audited annual accounts within the time the law fixes.""",
        "Deadlock": """{n}.1 If the board or the Shareholders cannot decide a reserved matter at two consecutive meetings, the matter shall be referred to the chief executives of the Shareholders, then to mediation, and failing that [TO BE FILLED: the status quo continues / a buy-sell procedure applies].""",
        "Exit": """{n}.1 The Shareholders shall work towards an exit for the investors within [TO BE FILLED: ___ years], by a sale of the Company or a listing, as the Shareholders holding [TO BE FILLED] per cent decide.""",
        "Non-solicitation and confidentiality": CONFIDENTIALITY + "\n" + NON_SOLICIT.replace("{n}.1", "{n}.5").replace("{n}.2", "{n}.6"),
        "Articles of association": """{n}.1 The Shareholders shall vote to amend the articles of the Company to include the provisions of this Agreement, because transfer restrictions and other rights bind the Company only if they are in its articles. If this Agreement and the articles conflict, the Shareholders shall vote to amend the articles to remove the conflict.""",
        "Term and termination": """{n}.1 This Agreement continues until the Company is listed or wound up, or for a Shareholder until it ceases to hold any share (except accrued rights and clauses 9, 12 and 13).""",
        "SCHEDULE - SHAREHOLDING": """{holding}
Founders' vesting schedule: [TO BE FILLED]""",
    },
    "agr_csr": {
        "RECITALS": """(A) WHEREAS the Company is required to spend on corporate social responsibility under section 135 of the Companies Act, 2013, and has approved the project described below as part of its CSR policy;
(B) The Implementing Agency is registered as follows: {agency}, and is eligible to undertake CSR activities under the Companies (Corporate Social Responsibility Policy) Rules, 2014;
NOW THEREFORE the Parties agree as follows:""",
        "Project": """{n}.1 The Implementing Agency shall carry out the following project: {project} (the "Project"), as described in the Schedule, which falls within Schedule VII to the Companies Act, 2013 at item [TO BE FILLED].
{n}.2 The Project is not undertaken in the normal course of the Company's business and is not for the benefit only of the Company's employees.""",
        "Funding and milestones": """{n}.1 The Company shall fund the Project as follows: {budget}.
{n}.2 Each tranche after the first shall be released only after the Company accepts the progress report and utilisation certificate for the previous tranche.""",
        "Obligations of the implementing agency": """{n}.1 The Implementing Agency shall carry out the Project with due care, through its own staff, use the funds only for the Project, keep them in a separate account, and not charge administrative overheads above [TO BE FILLED: 5] per cent.""",
        "Reports, audit and utilisation": """{n}.1 The Implementing Agency shall give the Company quarterly progress reports with photographs and beneficiary data, a utilisation certificate for each tranche signed by its chartered accountant, and a completion report. The Company or its auditor may inspect the Project and audit the accounts.
{n}.2 Where the Company's average CSR obligation requires an impact assessment of the Project, the Implementing Agency shall co-operate with the independent assessor. [VERIFY]""",
        "Unspent and misused funds": """{n}.1 Funds not spent within the Project period, and interest on them, shall be returned to the Company within thirty (30) days, so that the Company can deal with them as section 135(5) and (6) of the Companies Act, 2013 require.
{n}.2 Funds used for any other purpose shall be refunded with interest at [TO BE FILLED: 12] per cent a year.""",
        "Registration and eligibility": """{n}.1 The Implementing Agency confirms that it is registered with the Central Government for CSR activities (Form CSR-1), holds valid registration under the applicable law, and, if it receives foreign contribution, holds registration under the Foreign Contribution (Regulation) Act, 2010. It shall notify the Company at once of any change.""",
        "Branding and publicity": """{n}.1 The Project may carry the Company's name and logo as agreed. Neither Party shall issue publicity about the Project without the other's approval. Any marketing benefit to the Company shall be incidental.""",
        "Anti-corruption and safeguarding": ANTI_BRIBERY + "\n{n}.3 The Implementing Agency shall have a safeguarding policy for children and vulnerable beneficiaries and shall report any incident to the Company at once.",
        "Term and termination": """{n}.1 This Agreement is for the Project period stated in the Schedule. The Company may terminate it by written notice for misuse of funds, false reports or a material breach not remedied within thirty (30) days, and the Implementing Agency shall return the unspent funds.""",
        "SCHEDULE - PROJECT, BUDGET AND MILESTONES": _schedule("Project and location: {project}", "Amount and tranches: {budget}",
                                                               "Milestones and outputs: [TO BE FILLED]", "Project period: [TO BE FILLED]"),
    },
    "agr_franchise": {
        "RECITALS": """(A) WHEREAS the Franchisor owns the brand and business system described below, and the Franchisee wishes to operate an outlet under it, on the terms below;
NOW THEREFORE the Parties agree as follows:""",
        "Grant of franchise": """{n}.1 The Franchisor grants the Franchisee the right to operate one outlet under the brand and business system at the following premises and territory: {territory}.""",
        "Trade marks and licence": """{n}.1 The Franchisor licenses the Franchisee to use the following marks only at the outlet and only during this Agreement: {brand}. The Franchisee shall use them exactly as the brand manual directs and acquires no right in them.""",
        "Fees": """{n}.1 The Franchisee shall pay the following fees: {fees}, plus goods and services tax.
{n}.2 Royalty and marketing contributions shall be paid by the [TO BE FILLED: 10th] day of each month on the gross sales of the previous month, with a sales statement.""",
        "Premises, set-up and opening": """{n}.1 The Franchisee shall obtain the premises, licences and approvals (including any food or trade licence the business needs), fit out the outlet to the Franchisor's design, and open within [TO BE FILLED: 90] days.""",
        "Training and support": """{n}.1 The Franchisor shall train the Franchisee's staff before opening, provide the operations manual, and give continuing support and marketing.""",
        "Standards and quality control": """{n}.1 The Franchisee shall follow the operations manual and the Franchisor's standards of quality, hygiene and service, and the Franchisor may inspect the outlet at reasonable times.""",
        "Supplies": """{n}.1 The Franchisee shall buy [TO BE FILLED: proprietary ingredients / branded items] from the Franchisor or approved suppliers. For other items, the Franchisee may buy from any supplier who meets the standards.
{n}.2 The Franchisor may recommend resale prices, but the Franchisee is free to fix its prices (Competition Act, 2002, section 3(4)).""",
        "Reports, accounts and audit": """{n}.1 The Franchisee shall use the point-of-sale system specified, keep accurate accounts, and allow the Franchisor to audit them. If an audit shows under-reporting of more than [TO BE FILLED: 3] per cent, the Franchisee shall pay the shortfall with interest and the cost of the audit.""",
        "Non-compete and confidentiality": """{n}.1 During this Agreement the Franchisee shall not operate a competing business.
{n}.2 The Franchisee shall keep the operations manual, recipes and know-how confidential during and after this Agreement. After it ends, no restraint on the Franchisee's trade applies beyond the protection of that confidential information (Indian Contract Act, 1872, section 27).""",
        "Transfer": """{n}.1 The Franchisee may not transfer the outlet or this Agreement without the Franchisor's prior written consent, which shall not be unreasonably withheld for a qualified buyer.""",
        "Term, renewal and termination": """{n}.1 This Agreement is for [TO BE FILLED: 5] years, renewable for a further term on the Franchisor's then-current terms if the Franchisee is not in breach.
""" + TERMINATION_COMMERCIAL.split("\n", 1)[1].replace("{n}.3 Either Party may terminate this Agreement for convenience by giving [TO BE FILLED: 90] days' written notice.\n", "")
        .replace("{n}.4 Termination does not", "{n}.3 Termination does not"),
        "Consequences of termination": """{n}.1 On termination the Franchisee shall stop using the marks and system, remove the branding from the outlet, return the manual, and pay all amounts due. The Franchisor may buy the branded fittings and stock at their written-down value.""",
    },
    "agr_jv": {
        "RECITALS": """(A) WHEREAS the Parties wish to collaborate for the following purpose: {purpose} (the "Project");
NOW THEREFORE the Parties agree as follows:""",
        "Purpose and scope": """{n}.1 The Parties shall co-operate to pursue the Project, and shall not use the joint venture for any other purpose without written agreement.""",
        "Structure": """{n}.1 The joint venture shall be structured as follows: {structure}. [TO BE FILLED: If a company or LLP is formed, its articles or LLP agreement shall reflect this Agreement.]
{n}.2 Unless a company or LLP is formed, nothing in this Agreement creates a partnership; each Party is responsible for its own obligations and liabilities to third parties except as stated here.""",
        "Contributions": """{n}.1 Contributions and profit share: {contribution}.""",
        "Management and decisions": """{n}.1 A steering committee of [TO BE FILLED: two] representatives of each Party shall manage the Project. Decisions require the agreement of at least one representative of each Party.""",
        "Profits, losses and costs": """{n}.1 Profits, losses and costs of the Project shall be shared in the proportions stated in clause 3.1. Each Party shall keep accounts of its Project costs, open to the other.""",
        "Intellectual property": """{n}.1 Each Party keeps its pre-existing intellectual property and licenses it to the other only for the Project. Intellectual property developed jointly for the Project shall be owned [TO BE FILLED: jointly / by ___].""",
        "Exclusivity": """{n}.1 During this Agreement, neither Party shall pursue the Project with a third party. This restriction ends when this Agreement ends (Indian Contract Act, 1872, section 27).""",
        "Deadlock": """{n}.1 A matter the steering committee cannot decide at two meetings shall be referred to the Parties' chief executives, then to mediation; failing agreement within sixty (60) days, either Party may exit under clause 9.""",
        "Exit and termination": """{n}.1 This Agreement ends on completion of the Project, by written agreement, or by either Party's notice for a material breach not remedied within thirty (30) days or the other Party's insolvency.
{n}.2 On exit, the Parties shall complete or novate existing commitments to the Project's customers, and settle accounts within [TO BE FILLED: 90] days.""",
        "Approvals": """{n}.1 Each Party shall obtain the approvals it needs for the Project, including, if the combination crosses the thresholds, approval of the Competition Commission of India, and, if a Party is foreign, compliance with the Foreign Exchange Management Act, 1999 and the foreign direct investment rules. [VERIFY]""",
    },
    "agr_development": {
        "RECITALS": """(A) WHEREAS the Owner is the absolute owner of the land described in the Schedule (the "Land");
(B) The Developer is in the business of developing real estate and has agreed to develop the Land on the terms below;
NOW THEREFORE the Parties agree as follows:""",
        "Grant of development rights": """{n}.1 The Owner grants the Developer the exclusive right to develop the Land by constructing buildings on it according to the sanctioned plans, and to sell the Developer's share of the built-up area, on the terms of this Agreement.
{n}.2 The Owner permits the Developer to enter the Land for development; this permission does not transfer ownership of the Land.""",
        "Title and documents": """{n}.1 The Owner confirms that the Owner has a clear and marketable title to the Land, free from encumbrances, tenants, acquisition and litigation, and has given the Developer the title documents listed in the Schedule.
{n}.2 The Owner shall cure, at the Owner's cost, any defect in title found within [TO BE FILLED: 60] days.""",
        "Permissions and plans": """{n}.1 The Developer shall, at its cost, prepare the plans, and obtain all permissions for the development, within the following time: {timeline}. The Owner shall sign the applications needed.""",
        "Consideration and sharing": """{n}.1 In consideration of the development rights, the Owner shall receive: {sharing}. The allocation of units between the Owner and the Developer shall be recorded in a supplementary agreement after sanction of the plans.""",
        "Construction and timelines": """{n}.1 The Developer shall complete the construction with good materials and in accordance with the sanctioned plans and law, and obtain the occupancy certificate, within the time stated in clause 3.1, extended only for force majeure.
{n}.2 For each month of delay beyond that time, the Developer shall pay the Owner [TO BE FILLED: Rs ___ / rent for the Owner's share], as a genuine pre-estimate of the Owner's loss.""",
        "Real estate regulation": """{n}.1 The Developer shall register the project with the Real Estate Regulatory Authority of the State before advertising or selling any unit, where the Real Estate (Regulation and Development) Act, 2016 requires it, and shall comply with that Act, including the deposit of the required share of buyers' payments in a separate account.""",
        "Power of attorney": """{n}.1 The Owner shall give the Developer a registered power of attorney limited to obtaining permissions and selling the Developer's share of units, revocable only for the Developer's material breach.""",
        "Taxes, dues and costs": """{n}.1 The Owner shall pay taxes and dues on the Land up to the date of this Agreement; the Developer shall pay all costs of development and taxes after it. Each Party shall bear the goods and services tax and income tax on its own share as the law provides.""",
        "Default and termination": """{n}.1 If the Developer does not obtain the permissions within the time in clause 3.1 (as extended), or abandons the construction, the Owner may terminate this Agreement by sixty (60) days' notice and the development rights shall revert to the Owner, subject to the rights of buyers already registered under the Real Estate (Regulation and Development) Act, 2016.""",
        "Indemnity": """{n}.1 The Owner shall indemnify the Developer against loss from a defect in the Owner's title. The Developer shall indemnify the Owner against loss from the construction, from claims of buyers of the Developer's share, and from breach of law by the Developer.""",
        "Registration of this agreement": """{n}.1 This Agreement shall be stamped as the State's law requires and registered, because the Developer is given possession of the Land under it (Transfer of Property Act, 1882, section 53A; Registration Act, 1908, section 17(1A)).""",
        "Governing law and jurisdiction": COURTS.replace("{thing}", "Land"),
        "SCHEDULE - THE LAND AND THE ALLOCATION": """{land}
Title documents: [TO BE FILLED]
Allocation of built-up area: {sharing}""",
    },
}

# a heading set to None uses the shared clause
for _f in BUSINESS.values():
    for _k in [k for k, v in _f.items() if v is None]:
        del _f[_k]
