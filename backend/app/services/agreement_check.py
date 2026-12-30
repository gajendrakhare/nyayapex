"""Legality check of an agreement drafted in Agreement Drafting: what is wrong or missing, a suggested clause to fix it,
the blanks still open, and the stamp duty for the State where it is signed.

The checks are agreement_review's checklist. The suggested clauses below follow the provisions they cite; they are
starting points for the advocate to adapt, and every fact the parties must decide is left as [TO BE FILLED].
"""

import re

from . import agreement_review, stamp_duty

TEMPLATE_KIND = {"agr_employment": "employment", "agr_recruitment": "recruitment", "agr_nda_mutual": "nda",
                 "agr_nda_oneway": "nda", "agr_ip_assignment": "ip", "agr_distribution": "distribution",
                 "agr_supply": "supply", "agr_consultancy": "consultancy", "agr_services": "services",
                 "agr_software": "software", "agr_leave_licence": "premises", "agr_rent": "premises",
                 "agr_partnership": "partnership", "agr_sale": "sale_immovable", "agr_gift": "gift",
                 "agr_llp": "llp", "agr_settlement": "settlement", "agr_loan": "loan", "agr_sha": "sha",
                 "agr_csr": "csr", "agr_franchise": "franchise", "agr_jv": "jv", "agr_development": "development"}

F = "[TO BE FILLED]"

FIXES: dict[str, tuple[str, str]] = {
    "law": ("Governing law", "This Agreement is governed by and shall be construed in accordance with the laws of India."),
    "disputes": ("Dispute resolution",
                 "The Parties shall first try to settle any dispute arising out of or in connection with this Agreement by "
                 "discussion between their senior representatives within thirty days of a written notice of dispute. A dispute "
                 "not so settled shall be referred to arbitration under the Arbitration and Conciliation Act, 1996 by a sole "
                 "arbitrator appointed jointly by the Parties, failing which under section 11 of that Act. The seat and venue of "
                 f"arbitration shall be {F} (city), the language English, and the award final and binding. The courts at the "
                 "seat shall have exclusive jurisdiction, including for interim relief under section 9."),
    "seat": ("Seat of arbitration", f"The seat and venue of arbitration shall be {F} (city), India."),
    "unilateral": ("Appointment of the arbitrator",
                   "The sole arbitrator shall be appointed jointly by the Parties. If they do not agree within thirty days of a "
                   "written request, either Party may apply to the court under section 11 of the Arbitration and Conciliation "
                   "Act, 1996. No Party alone shall appoint the arbitrator, or require the other to choose from a panel it has "
                   "drawn up; the arbitrator shall be independent and impartial (sections 12(1) and 12(5) and the Seventh Schedule)."),
    "restraint": ("Protection after the Agreement ends",
                  "After this Agreement ends, each Party remains bound by its confidentiality obligations and shall not use the "
                  "other Party's Confidential Information to solicit its employees or customers. Nothing in this Agreement "
                  "restrains a Party from carrying on any lawful profession, trade or business after it ends (Indian Contract "
                  "Act, 1872, section 27). Delete the post-termination restraint flagged above."),
    "timebar": ("Time for claims",
                "Nothing in this Agreement restricts either Party from enforcing its rights under or in respect of it by the "
                "usual legal proceedings in the ordinary tribunals, or limits the time within which it may do so (Indian "
                "Contract Act, 1872, section 28). Delete the time-bar or bar on suits flagged above."),
    "termination": ("Termination",
                    f"Either Party may terminate this Agreement (a) by {F} days' written notice to the other; or (b) at once by "
                    "written notice if the other Party commits a material breach and does not cure it within "
                    f"{F} days of a written notice asking it to do so, or becomes insolvent. Termination does not affect rights "
                    "and obligations accrued before it; the clauses on confidentiality, indemnity, limitation of liability and "
                    "dispute resolution survive it."),
    "notices": ("Notices",
                "Every notice under this Agreement shall be in writing and delivered by hand, registered post, courier or e-mail "
                "to the address or e-mail ID of the Party given above, or to such other address as a Party notifies in writing. "
                "A notice is treated as received on delivery by hand, three days after it is posted or sent by courier, or when "
                "the e-mail is sent without a message that it was not delivered."),
    "entire": ("Entire agreement and amendment",
               "This Agreement is the entire agreement of the Parties on its subject and replaces all earlier discussions, "
               "proposals and writings on it. It may be amended only in writing signed by both Parties."),
    "conf": ("Confidentiality",
             "Each Party shall keep the other's Confidential Information confidential, use it only for this Agreement and "
             "disclose it only to its employees and advisers who need to know it and are bound by similar obligations, or where "
             "the law or a court or regulator requires (after prompt notice to the other where lawful). This does not apply to "
             "information that is public without breach, already known to the recipient, independently developed or lawfully "
             f"received from a third party. These obligations survive for {F} years after this Agreement ends."),
    "liability": ("Limitation of liability",
                  "Neither Party is liable to the other for indirect or consequential loss or loss of profit. Each Party's total "
                  f"liability under or in connection with this Agreement shall not exceed {F} (for example, the fees paid in the "
                  "twelve months before the claim). These limits do not apply to fraud, breach of confidentiality or "
                  "infringement of intellectual property."),
    "fm": ("Force majeure",
           "Neither Party is liable for delay or failure to perform caused by events beyond its reasonable control, such as "
           "natural disaster, epidemic, war, riot or an act of government, if it gives written notice promptly and takes "
           "reasonable steps to limit the effect. Obligations other than payment are suspended while the event lasts; if it "
           f"lasts more than {F} days, either Party may terminate this Agreement by written notice (Indian Contract Act, 1872, "
           "section 56)."),
    "dpdp": ("Personal data",
             "Each Party shall process personal data received under this Agreement only for its purpose, protect it with "
             "reasonable security safeguards and comply with the Digital Personal Data Protection Act, 2023. A Party that "
             "processes personal data on the other's behalf shall act only on its instructions, report any personal data breach "
             "to it without delay, and delete or return the data when this Agreement ends (section 8)."),
    "notice_period": ("Notice period",
                      f"After confirmation, either Party may end the employment by {F} days' written notice, or by paying wages "
                      f"in lieu of notice for the period not served. During probation the notice period is {F} days."),
    "final_dues": ("Final dues",
                   "Wages and other dues payable when the Employee leaves, by resignation, removal, dismissal or retrenchment, "
                   "shall be paid within two working days of leaving (Code on Wages, 2019, section 17(2)), and gratuity as the "
                   "Code on Social Security, 2020 provides."),
    "posh": ("Prevention of sexual harassment",
             "The Employer has constituted an Internal Committee under the Sexual Harassment of Women at Workplace (Prevention, "
             "Prohibition and Redressal) Act, 2013, and the Employee shall comply with the Employer's policy under that Act."),
    "emp_ip": ("Ownership of work",
               "Works made by the Employee in the course of employment belong to the Employer as their first owner (Copyright "
               "Act, 1957, section 17(c)). The Employee assigns to the Employer, worldwide and for the full term of the rights, "
               "all rights in inventions, designs and other works made in the course of employment, the salary being the "
               "consideration; the assignment shall not lapse if a right is not exercised within one year (section 19(4))."),
    "ip_territory": ("Territory of the assignment",
                     "The assignment extends to all countries of the world. (If the territory is not stated, it is presumed "
                     "to extend only within India: Copyright Act, 1957, section 19(6).)"),
    "ip_term": ("Duration of the assignment",
                "The assignment is for the full term of the copyright and of each other right assigned. (If the period is not "
                "stated, it is deemed to be five years: Copyright Act, 1957, section 19(5).)"),
    "ip_lapse": ("No lapse for non-use",
                 "The assignment shall not lapse even if the Assignee does not exercise the rights assigned within one year of "
                 "the assignment (Copyright Act, 1957, section 19(4))."),
    "rpm": ("Resale prices",
            "The Distributor is free to fix its own resale prices. The Company may recommend a maximum resale price but shall "
            "not require the Distributor to resell at or above a fixed or minimum price (Competition Act, 2002, section "
            "3(4)(e)). Delete the price restriction flagged above."),
    "agency": ("Relationship of the Parties",
               "The Distributor buys the Products from the Company and resells them on its own account as an independent "
               "principal. It is not the Company's agent and has no authority to bind the Company."),
    "risk_title": ("Title and risk",
                   f"Title in the Goods passes to the Buyer on {F} (delivery or payment), and risk on delivery at the Delivery "
                   "Point (Sale of Goods Act, 1930, sections 19, 20 and 26)."),
    "inspection": ("Inspection and acceptance",
                   f"The Buyer may examine the Goods within {F} days of delivery (Sale of Goods Act, 1930, section 41) and "
                   "reject, by written notice, Goods that do not conform; Goods not rejected within that time are accepted "
                   "(section 42), without affecting the warranty."),
    "warranty": ("Warranty",
                 "The Supplier warrants that the Goods conform to the Specifications, are of merchantable quality, free from "
                 f"defects in material and workmanship and fit for the purpose made known to it, for {F} months from delivery. "
                 "Defective Goods shall be repaired or replaced, or their price refunded."),
    "manpower": ("Contract labour",
                 "Personnel deployed at the Client's premises remain the Service Provider's employees. The Service Provider "
                 "shall hold any licence required under the Occupational Safety, Health and Working Conditions Code, 2020, pay "
                 "their wages and statutory dues on time, keep the records, and indemnify the Client against any claim by or for "
                 "them."),
    "consent": ("Candidates' consent",
                "The Agency shall send a Candidate's profile only after giving the notice and obtaining the consent required by "
                "sections 5 and 6 of the Digital Personal Data Protection Act, 2023, and shall keep a record of that consent."),
    "nda_excl": ("Exclusions",
                 "Confidential Information does not include information that is or becomes public without breach of this "
                 "Agreement, was already known to the Recipient, is independently developed by it, or is lawfully received from "
                 "a third party without a duty of confidence."),
    "nda_return": ("Return or destruction",
                   "On request, or when this Agreement ends, the Recipient shall return or destroy all Confidential Information "
                   "and its copies and confirm this in writing, except copies it must keep by law or held in automatic back-up, "
                   "which remain confidential."),
    "p_profit": ("Profits and losses",
                 f"The net profits of the firm shall be shared, and its losses borne, by the Partners in the following "
                 f"proportions: {F}. Interest on capital, if any, shall be paid only out of profits."),
    "p_capital": ("Capital", f"The capital of the firm shall be Rs {F}, contributed by the Partners as follows: {F}. Further "
                  "capital shall be brought in only as all the Partners agree in writing. Interest on capital shall be "
                  f"{F} per cent a year, payable only out of profits, or no interest if so agreed."),
    "p_retire": ("Retirement", f"A Partner may retire by giving not less than {F} days' notice in writing to all the other "
                 "Partners. The retiring Partner's share, as shown by accounts drawn up to the date of retirement, shall be "
                 f"paid within {F} months. The continuing Partners shall give public notice of the retirement."),
    "p_death": ("Death or insolvency of a Partner",
                "The death or insolvency of a Partner shall not dissolve the firm. The surviving Partners shall continue the "
                "business, and may admit the legal heir of the deceased Partner as a Partner if all agree. The share of the "
                "deceased or insolvent Partner, as shown by accounts drawn up to the date of the event, shall be paid to the "
                f"legal representative within {F} months."),
    "p_dissolve": ("Dissolution", "The firm may be dissolved by the consent of all the Partners. On dissolution the accounts "
                   "shall be settled under section 48 of the Indian Partnership Act, 1932: first the debts of the firm to third "
                   "parties, then the advances made by Partners, then each Partner's capital, and the residue divided in the "
                   "proportions in which profits are shared."),
    "p_register": ("Registration of the firm", "The Partners shall, within thirty days of signing this Deed, sign and file "
                   "the statement under section 58 of the Indian Partnership Act, 1932 with the Registrar of Firms, and shall "
                   "keep the entries in the Register of Firms up to date."),
    "s_title": ("Title and documents", "The Vendor declares that the Vendor is the absolute owner of the Property with a clear "
                "and marketable title. The Vendor has shown the original title documents to the Purchaser, shall produce them "
                "on request and shall answer all reasonable questions on the title, and shall disclose any defect in the "
                "Property or the title known to the Vendor."),
    "s_encumbrance": ("Encumbrances", "The Property is free from every mortgage, charge, lien, lease, attachment, litigation, "
                      "acquisition and claim of any kind. The Vendor shall pay all taxes, dues and charges on the Property up to "
                      "the date of the sale deed."),
    "s_price": ("Price and payment", f"The total sale consideration is Rs {F} (Rupees {F} only), paid as follows: (a) Rs {F} as "
                f"earnest money on signing this Agreement, receipt of which the Vendor acknowledges; (b) the balance of Rs {F} "
                "on or before the execution and registration of the sale deed."),
    "s_date": ("Completion", f"The sale deed shall be executed and presented for registration on or before {F}. Time is of the "
               "essence for this date."),
    "s_register": ("Registration", "The sale deed shall be executed and registered under the Registration Act, 1908, the "
                   "stamp duty and registration charges being borne by the Purchaser. If possession is given before the sale "
                   "deed, this Agreement shall first be registered."),
    "g_accept": ("Acceptance", "The Donee has accepted the gift during the lifetime of the Donor and signs this Deed in token of "
                 "that acceptance."),
    "g_voluntary": ("Gift", "The Donor, out of natural love and affection, voluntarily and without any consideration, transfers "
                    "the Property described in the Schedule to the Donee absolutely."),
    "g_witness": ("Attestation", "This Deed is signed by the Donor in the presence of the two witnesses below, each of whom has "
                  "signed it in the Donor's presence."),
    "g_register": ("Registration", "This Deed shall be presented for registration before the Sub-Registrar having jurisdiction "
                   "over the Property."),
    "g_revoke": ("No revocation", "This gift is absolute and irrevocable."),
    "c_schedule7": ("CSR activity", "The Project is a CSR activity within item " + F + " of Schedule VII to the Companies Act, "
                    "2013 and is undertaken under the Company's CSR Policy approved by its Board."),
    "c_utilisation": ("Reports and utilisation", f"The Implementing Agency shall give the Company a progress report every {F} "
                      "months and a utilisation certificate, signed by its chief executive and its auditor, for each tranche "
                      "within thirty days of its use and for the whole Project within sixty days of completion. Its books "
                      "relating to the Project shall be open to the Company's inspection and audit."),
    "c_refund": ("Unspent and misused funds", f"Any part of the funds not spent on the Project by {F}, or used for any other "
                 "purpose, shall be returned to the Company with any interest earned on it within thirty days of the "
                 "Company's written demand."),
    "c_registration": ("Eligibility", "The Implementing Agency represents that it is registered with the Central Government "
                       f"to undertake CSR activities (registration no. {F}) and shall keep that registration and its tax "
                       "registrations valid throughout the term."),
    "f_tm": ("Trade marks", "The Franchisor is and remains the owner of the Trade Marks. The Franchisee shall use them only as "
             "permitted by this Agreement and the operations manual, and only during the term. All goodwill from the use "
             "belongs to the Franchisor, and only the Franchisor may take action for infringement."),
    "f_fees": ("Fees", f"The Franchisee shall pay an initial franchise fee of Rs {F} on signing, and a royalty of {F} per cent of "
               f"gross sales for each month by the {F} day of the following month, with GST as applicable."),
    "f_quality": ("Standards", "The Franchisee shall run the business strictly in accordance with the operations manual and "
                  "the Franchisor's standards, and shall allow the Franchisor to inspect the premises and records on "
                  "reasonable notice."),
    "f_post": ("After termination", "On expiry or termination the Franchisee shall immediately stop using the Trade Marks and "
               "the system, remove all branding from the premises, return the operations manual and pay all sums due."),
    "j_contribution": ("Contributions", f"Each Party shall contribute to the joint venture as follows: {F}, by the dates stated "
                       "in the Schedule."),
    "j_profit": ("Profits and losses", f"Profits and losses of the joint venture shall be shared between the Parties in the "
                 f"ratio {F}."),
    "j_exit": ("Exit", f"Either Party may exit after {F} years by written notice of {F} months, in which case the other Party "
               "may buy the exiting Party's interest at fair value fixed by an independent valuer appointed jointly."),
    "d_share": ("Owner's share", f"In consideration of the development rights, the Developer shall allot to the Owner {F} per "
                "cent of the total saleable built-up area, being the units identified in the Schedule, completed to the "
                "agreed specifications."),
    "d_timeline": ("Timelines", f"The Developer shall apply for all approvals within {F} months of signing, start construction "
                   f"within {F} months of plan sanction and complete the project within {F} months of start, subject only to "
                   "force majeure."),
    "d_rera": ("Real estate regulation", "The Developer shall register the project with the Real Estate Regulatory Authority "
               "before advertising, booking or selling any unit, and shall comply with the Real Estate (Regulation and "
               "Development) Act, 2016 towards all buyers."),
    "d_register": ("Registration", "This Agreement shall be registered under the Registration Act, 1908, the stamp duty and "
                   "registration charges being borne by the Developer."),
    "l_contribution": ("Contribution", f"Each Partner shall contribute to the LLP as follows: {F}. Further contribution shall "
                       "be made only as all the Partners agree in writing. No interest is payable on contribution."),
    "l_designated": ("Designated partners", f"{F} and {F} shall be the designated partners of the LLP, at least one of whom "
                     "is resident in India. They shall be responsible for every filing and compliance required of the LLP."),
    "l_cessation": ("Cessation", f"A Partner may cease to be a Partner by giving not less than {F} days' notice in writing to "
                    "the other Partners. The outgoing Partner's share, valued on accounts drawn up to the date of cessation, "
                    f"shall be paid within {F} months. The LLP shall notify the Registrar within thirty days."),
    "l_filing": ("Filing with the Registrar", "This Agreement and every change to it shall be filed with the Registrar in the "
                 "form and within the time prescribed under the Limited Liability Partnership Act, 2008."),
    "st_release": ("Full and final settlement", "On the performance of this Agreement, the settlement shall be in full and final "
                   "settlement of all claims of each Party against the other arising out of the Dispute, and each Party "
                   "releases the other from those claims."),
    "st_cases": ("Pending cases", f"Within {F} days of the last payment, the Parties shall file a joint application in each "
                 "case listed in the Schedule to record this settlement and dispose of the case in its terms, and neither "
                 "Party shall start any fresh proceeding on the same cause."),
    "st_default": ("Default", f"If a Party fails to perform any obligation and does not cure it within {F} days of written "
                   "notice, the other Party may enforce this Agreement, or the decree recording it, for the whole amount "
                   f"then unpaid with interest at {F} per cent a year from the date of default."),
    "st_mediator": ("Authentication by the mediator", "This mediated settlement agreement is signed by the Parties and "
                    "authenticated by the mediator under section 27 of the Mediation Act, 2023."),
    "ln_interest": ("Interest", f"The Loan shall carry simple interest at {F} per cent per annum, calculated on the "
                    f"outstanding principal and paid on {F}."),
    "ln_repay": ("Repayment", f"The Borrower shall repay the Loan in {F} instalments of Rs {F} each, the first on {F} and the "
                 "rest on the same day of each following month, by bank transfer to the Lender's account."),
    "ln_default": ("Events of default", f"If any instalment is not paid within {F} days of its due date, or the Borrower is "
                   "in breach of this Agreement or becomes insolvent, the Lender may by notice declare the whole outstanding "
                   "Loan with interest immediately payable."),
    "sh_transfer": ("Transfer of shares", f"No Shareholder shall transfer any share for {F} years from signing. After that, a "
                    "Shareholder who wishes to sell shall first offer them to the other Shareholders in proportion to their "
                    "holding (right of first refusal); if they decline, the sale to a third party shall be at no lower price, "
                    "and the other Shareholders may join the sale on the same terms (tag-along)."),
    "sh_reserved": ("Reserved matters", "The Company shall not, without the prior written consent of the Shareholders holding "
                    f"{F} per cent of the shares: issue shares, borrow above Rs {F}, change its business, or enter into a "
                    "related-party transaction."),
    "sh_articles": ("Articles of association", "The Shareholders shall vote to amend the Articles of Association of the "
                    "Company to include the provisions of this Agreement, and in case of conflict shall vote to remove it."),
    "sh_deadlock": ("Deadlock", f"If the Board or the Shareholders cannot decide a reserved matter at two meetings held at least "
                    f"{F} days apart, the matter shall be referred to mediation, and if not resolved within {F} days, to the "
                    "agreed exit."),
    "mh55": ("Registration",
             "This Agreement shall be registered as required by section 55 of the Maharashtra Rent Control Act, 1999; the "
             "Licensor is responsible for getting it registered."),
}

DEEDS = {"agr_poa_special", "agr_poa_general", "agr_gift"}
DEED_SKIP = {"law", "disputes", "seat", "notices", "termination", "entire"}
BLANK_RE = re.compile(r"\[(?:TO BE FILLED|भरें)[^\]]*\]")
VERIFY_RE = re.compile(r"\[(?:VERIFY|जाँचें)[^\]]*\]")
BASICS = [("p1", "first Party's name"), ("p2", "second Party's name"), ("place", "place of signing"), ("date", "date")]


def _hindi(text: str) -> bool:
    letters = re.findall(r"[A-Za-z\u0900-\u097f]", text)
    return bool(letters) and sum(1 for ch in letters if "\u0900" <= ch <= "\u097f") > 0.5 * len(letters)


def check(template: str, text: str, details: dict[str, str], msme: str = "unknown") -> dict:
    kind = TEMPLATE_KIND.get(template)
    place = (details.get("place") or "").strip()
    state = stamp_duty.state_of(place)
    hindi = _hindi(text)
    r = agreement_review.review(text, kind, state=state or "", msme=msme, industry=details.get("industry"))
    if hindi:  # the clause checklist reads English wording: on a Hindi draft it would report every clause missing
        r["findings"], r["counts"] = [], {s: 0 for s in ("risk", "missing", "check", "ok")}
    if template in DEEDS:  # a power of attorney is one person's deed: no dispute, notice or termination clause is due
        r["findings"] = [x for x in r["findings"] if x["id"] not in DEED_SKIP]
        r["counts"] = {s: sum(1 for x in r["findings"] if x["status"] == s) for s in ("risk", "missing", "check", "ok")}
    for x in r["findings"]:
        if x["status"] in ("risk", "missing") and x["id"] in FIXES:
            x["fix_title"], x["fix"] = FIXES[x["id"]]
    lines = text.splitlines()
    blanks = [ln.strip()[:160] for ln in lines if BLANK_RE.search(ln)]
    verify = [ln.strip()[:160] for ln in lines if VERIFY_RE.search(ln)]
    basics = [label for key, label in BASICS if not (details.get(key) or "").strip()]
    if not state and place:
        basics.append("the State in the place of signing")
    c = r["counts"]
    if hindi:
        verdict = "incomplete" if (blanks or basics) else "check"
        line = ("हिंदी मसौदा: खाली स्थान, मूल विवरण और स्टाम्प शुल्क जाँचे गए। खंडों की जाँच अंग्रेज़ी पाठ पर चलती है: मानक हिंदी "
                "प्रारूप अंग्रेज़ी प्रारूप का अनुवाद है; आपने जो खंड बदले हैं उन्हें अधिवक्ता से जँचवाएँ।")
    elif c.get("risk"):
        verdict, line = "risk", "Not legally safe yet: fix the risks below before it is signed."
    elif c.get("missing") or blanks or basics:
        verdict, line = "incomplete", "Not ready to sign: add what is missing and fill every blank."
    else:
        verdict, line = "check", "No risk found by the checklist. Confirm the points marked Check, then have the advocate approve it."
    return {**r, "hindi": hindi, "verdict": verdict, "verdict_line": line, "blanks": len(BLANK_RE.findall(text)), "blank_lines": blanks[:12],
            "verify": len(VERIFY_RE.findall(text)), "verify_lines": verify[:8], "basics_missing": basics,
            "stamp": stamp_duty.suggest(template, place)}


FIX_SYSTEM = (
    "You revise an agreement governed by Indian law. Fix ONLY the issues listed, each in the right place: change or remove "
    "the clause that causes a risk, and add each missing clause where it belongs, numbered in sequence. Keep every other word, "
    "the parties, figures, dates, schedules and the execution block exactly as they are. Where a fact the parties must decide "
    "is needed, write [TO BE FILLED]. Cite only the statute and section given with each issue; cite no case law. Output the "
    "complete revised agreement as plain text: no markdown, no notes, no introduction or closing remarks.")
