"""Review of an existing agreement against an Indian-law checklist.

The checklist runs without AI and costs nothing: each check looks for words in the agreement and reports a risk, a
missing clause, a point to check, or that the clause is there, with the passage and its page. Words cannot prove that a
clause is valid, so every result is a pointer for the advocate, not an opinion.

Every provision cited was read from the library's text: Indian Contract Act, 1872 (ss. 27, 28, 56, 74, 205), Arbitration
and Conciliation Act, 1996 (ss. 7, 11, 12(5), 20), Copyright Act, 1957 (ss. 17, 19, 30A), MSMED Act, 2006 (ss. 15, 16),
Competition Act, 2002 (s. 3(4)), DPDP Act, 2023 (ss. 5, 6, 8), Code on Wages, 2019 (s. 17), POSH Act, 2013 (s. 4), OSH
Code, 2020 (s. 47), Sale of Goods Act, 1930 (ss. 16, 26, 41, 42, 62), Indian Stamp Act, 1899 (s. 35), Transfer of
Property Act, 1882 (ss. 53A, 54, 55, 107, 122, 123, 126), Registration Act, 1908 (s. 17(1)(a), (1)(d), (1A)), Maharashtra
Rent Control Act, 1999 (s. 55), Indian Partnership Act, 1932 (ss. 11-13, 31, 32, 40-43, 48, 58, 69) and Specific Relief
Act, 1963 (s. 16).
"""

import re

from . import industry_packs, stamp_duty

KINDS = {
    "employment": "Employment", "recruitment": "Recruitment agency", "nda": "Non-disclosure", "ip": "IP assignment",
    "distribution": "Distribution", "supply": "Supply / purchase of goods", "consultancy": "Consultancy",
    "services": "Services / MSA", "software": "Software licence / SaaS", "premises": "Lease / leave and licence",
    "partnership": "Partnership deed", "sale_immovable": "Agreement to sell (immovable property)", "gift": "Gift deed",
    "llp": "LLP agreement", "settlement": "Settlement agreement", "loan": "Loan agreement", "sha": "Shareholders' agreement",
    "csr": "CSR MoU", "franchise": "Franchise", "jv": "Joint venture", "development": "Development agreement (real estate)",
    "mou": "Memorandum of understanding", "poa": "Power of attorney", "other": "Other agreement",
}

# The words that usually show the kind of agreement, strongest first.
_GUESS = [
    # the title decides first: a power of attorney or an MoU names other agreements in its text
    ("poa", r"\A\W*(special |general )?power of attorney"),
    ("mou", r"\A\W*memorandum of understanding(?![^\n]{0,80}corporate social)"),
    ("csr", r"corporate social responsibility|\bcsr\b|implementing agency"),
    ("development", r"development agreement|development rights|\bthe developer\b[^.]{0,200}\bowner\b"),
    ("franchise", r"\bfranchis(e|or|ee)\b"),
    ("jv", r"joint venture|collaboration agreement|consortium"),
    ("llp", r"limited liability partnership agreement|\bllp agreement\b|designated partners?"),
    ("sha", r"shareholders'? agreement|founders'? agreement|tag[- ]along|drag[- ]along"),
    ("settlement", r"settlement agreement|compromise deed|full and final settlement|mediated settlement"),
    ("loan", r"loan agreement|\bthe borrower\b[^.]{0,200}\blender\b|\bthe lender\b"),
    ("gift", r"deed of gift|gift deed|\bthe donee\b"),
    ("partnership", r"partnership deed|deed of partnership|\bthe partners\b[^.]{0,200}\bfirm\b"),
    ("sale_immovable", r"agreement (to|for) sell|agreement for sale|\bthe vendor\b[^.]{0,300}\bpurchaser\b"),
    ("premises", r"leave and licen[cs]e|\blessor\b|\blessee\b|\blicensor\b[^.]{0,200}\bpremises\b|lease deed|rent agreement"),
    ("nda", r"non[- ]disclosure|confidentiality agreement"),
    ("employment", r"employment agreement|appointment letter|letter of appointment|\bthe employee\b"),
    ("recruitment", r"recruitment|placement (agency|services)|\bcandidates?\b"),
    ("ip", r"deed of assignment|assignment of (copyright|intellectual property)|\bassignor\b"),
    ("software", r"\bsaas\b|software licen[cs]e|subscription term|end user licen[cs]e|licensed software"),
    ("distribution", r"\bdistributor\b|distribution agreement"),
    ("supply", r"supply agreement|purchase agreement|\bsupplier\b|purchase order"),
    ("consultancy", r"\bconsultan(t|cy)\b|independent contractor"),
    ("services", r"master services|service agreement|statement of work|\bservice provider\b"),
]

COMMERCIAL = {"distribution", "supply", "consultancy", "services", "software", "recruitment", "nda", "ip", "franchise", "jv"}
PAYING = {"distribution", "supply", "consultancy", "services", "software", "recruitment", "franchise"}
# Contract checks that do not fit a kind: a gift deed is the donor's deed (no disputes, notices or termination), and a
# partnership ends by dissolution, which has its own check.
SKIP = {"gift": {"law", "disputes", "seat", "notices", "termination", "entire"}, "partnership": {"termination"},
        "poa": {"law", "disputes", "seat", "notices", "termination", "entire"},
        "llp": {"termination"}, "settlement": {"termination"}, "loan": {"termination"}}


def guess_kind(text: str) -> str:
    low = text[:20000].lower()
    return next((k for k, p in _GUESS if re.search(p, low)), "other")


# Each check: id, kinds it applies to (None = every agreement), title, law, and how it is found:
#   when: it runs only if this is found; bad: found = a risk; need: found = there, not found = missing / check.
CHECKS = [
    dict(id="law", title="Governing law", law="", need=r"governed by|governing law|laws of (the republic of )?india",
         miss="missing", advice="Say that the laws of India govern the agreement."),
    dict(id="disputes", title="Dispute resolution", law="",
         need=r"arbitrat|jurisdiction of|exclusive jurisdiction|courts? (at|in) [A-Z]", miss="missing",
         advice="Add a dispute clause: arbitration with a seat, or the courts that will have jurisdiction."),
    dict(id="seat", title="Seat of arbitration", law="Arbitration and Conciliation Act, 1996, s. 20", when=r"arbitrat",
         need=r"\bseat\b|place of arbitration", miss="check",
         advice="Name the seat (the place of arbitration). Failing agreement the tribunal decides it (s. 20(2)), which invites a dispute."),
    dict(id="unilateral", title="One party appoints the arbitrator", law="Arbitration and Conciliation Act, 1996, s. 12(5) and Seventh Schedule",
         when=r"arbitrat",
         bad=r"(sole )?arbitrator[^.;]{0,160}(appointed|nominated|named|chosen) (solely |exclusively |only )?by (the )?"
             r"(company|employer|buyer|purchaser|client|licensor|lessor|provider|first party|lender|owner|principal|bank|seller|supplier|licensee|lessee)"
             r"|(company|employer|buyer|purchaser|client|licensor|lessor|provider|lender|owner|principal|bank) (alone )?shall (appoint|nominate) (a |the )?(sole )?arbitrator",
         advice="A person whose relationship with a party falls in the Seventh Schedule cannot be an arbitrator, and the bar can be "
                "waived only in writing after the dispute arises. Have both parties appoint jointly, or failing that under s. 11."),
    dict(id="restraint", title="Restraint after the agreement ends", law="Indian Contract Act, 1872, s. 27",
         bad=r"(non[- ]?compet|(shall|will) not[^.;]{0,160}(engage|carry on|be employed|compete|competing|similar business|rival|deal in|join|work for))"
             r"[^.;]{0,200}(after|following|post|subsequent to|from the date of)[^.;]{0,80}(termination|expiry|cessation|leaving|resignation|end)",
         advice="An agreement restraining anyone from a lawful profession, trade or business is void to that extent (the only "
                "exception is the sale of goodwill). Keep only confidentiality and a narrow, short non-solicitation."),
    dict(id="timebar", title="Time limit for claims or bar on suits", law="Indian Contract Act, 1872, s. 28",
         bad=r"(no|any) (claim|suit|action|proceeding)s?[^.;]{0,140}(unless|if not|not)[^.;]{0,80}(within|before)[^.;]{0,30}(days?|months?|years?)"
             r"|(barred|waived|extinguished|forfeited|released)[^.;]{0,100}(within|after|expiry of)[^.;]{0,30}(days?|months?|years?)"
             r"|shall not (be entitled to )?(file|institute|bring) (any )?(suit|claim|proceeding)"
             r"|(no|any) (claim|suit|action|proceeding)s?[^.;]{0,60}(may|shall|can|will) (be )?(made|brought|filed|raised|instituted|lodged|entertained)[^.;]{0,40}\bafter\b[^.;]{0,30}(days?|months?|years?)"
             r"|(claims?|suits?|actions?)[^.;]{0,80}within[^.;]{0,30}(days?|months?|years?)[^.;]{0,60}failing which[^.;]{0,80}(barred|waived|lapse|extinguish|forfeit|no claim)",
         advice="A clause that bars a party from enforcing its rights by legal proceedings, limits the time to do so, or extinguishes "
                "rights on the expiry of a period is void to that extent; an arbitration clause is saved."),
    dict(id="ld", title="Liquidated damages / penalty", law="Indian Contract Act, 1872, s. 74", when=r"liquidated damages|penalt(y|ies)|forfeit",
         need=r"(not|shall not) exceed|maximum (of|aggregate)|capped|\bcap\b", miss="check",
         advice="The named sum is the upper limit: the court awards reasonable compensation up to it. Keep it a genuine "
                "pre-estimate and give a cap."),
    dict(id="stamp", title="Stamp duty", law="Indian Stamp Act, 1899, s. 35 (or the State's Act)",
         advice="Check that duty under the State's Stamp Act was paid at signing. An instrument not duly stamped cannot be "
                "admitted in evidence or acted upon until the duty and the penalty are paid."),
    dict(id="termination", title="Termination", law="", need=r"terminat", miss="missing",
         advice="Add how and when each party can end the agreement, and what happens on termination."),
    dict(id="notices", title="Notices", law="", need=r"\bnotices?\b[^.;]{0,100}(in writing|be (sent|given|delivered|served))|addresses? for notice",
         miss="missing", advice="Add a notices clause: addresses, e-mail, and when a notice is treated as received."),
    dict(id="entire", title="Entire agreement and amendments", law="",
         need=r"entire (agreement|understanding)|whole agreement|supersedes", miss="check",
         advice="Add that this is the entire agreement and can be changed only in writing signed by both."),
    dict(id="conf", kinds=COMMERCIAL | {"employment"}, title="Confidentiality", law="", need=r"confidential", miss="missing",
         advice="Add a confidentiality clause."),
    dict(id="liability", kinds=COMMERCIAL, title="Limitation of liability", law="",
         need=r"limitation of liability|aggregate liability|liability[^.;]{0,60}(shall not exceed|limited to|capped)", miss="check",
         advice="Agree a cap and exclude indirect loss, with carve-outs for fraud, confidentiality and IP indemnity."),
    dict(id="fm", kinds=COMMERCIAL - {"nda", "ip"}, title="Force majeure", law="Indian Contract Act, 1872, s. 56", need=r"force majeure",
         miss="check", advice="Without a force majeure clause the parties fall back on frustration (s. 56): a contract becomes void "
                              "only when performance becomes impossible or unlawful. Spell out the events, notice and termination."),
    dict(id="dpdp", title="Personal data", law="Digital Personal Data Protection Act, 2023, ss. 8(1), 8(2), 8(5), 8(6)",
         when=r"personal (data|information)|employee (data|records)|customer data|aadhaar|candidate'?s? (data|cv|details)|\bcvs?\b",
         need=r"digital personal data protection|dpdp", miss="check",
         advice="Personal data changes hands under this agreement. A Data Processor may act only under a valid contract; add "
                "instructions, reasonable security safeguards, notice of any breach (so the Data Fiduciary can inform the Board "
                "and the persons affected) and erasure at the end. Check which DPDP provisions are in force."),
    # employment
    dict(id="notice_period", kinds={"employment"}, title="Notice period", law="", need=r"notice period|\d+\s*(days?|months?)'?s? (written )?notice",
         miss="missing", advice="State the notice period for each side, and pay in lieu."),
    dict(id="final_dues", kinds={"employment"}, title="Final dues on leaving", law="Code on Wages, 2019, s. 17(2)",
         advice="Wages due on resignation, removal, dismissal or retrenchment must be paid within two working days. Check that "
                "the full and final settlement clause does not allow longer for wages."),
    dict(id="posh", kinds={"employment"}, title="Prevention of sexual harassment", law="POSH Act, 2013, s. 4",
         need=r"sexual harassment|\bposh\b|internal (complaints )?committee", miss="check",
         advice="Refer to the anti-harassment policy and the Internal Committee the employer must constitute."),
    dict(id="emp_ip", kinds={"employment"}, title="Ownership of work", law="Copyright Act, 1957, s. 17(c); s. 19",
         need=r"intellectual property|copyright|inventions?", miss="check",
         advice="Work made in the course of a contract of service belongs to the employer; add an assignment of inventions and "
                "rights not covered by s. 17(c), in writing."),
    # IP
    dict(id="ip_territory", kinds={"ip", "consultancy", "services", "software", "employment"}, title="Territory of the assignment or licence",
         law="Copyright Act, 1957, s. 19(6) (and s. 30A for licences)", when=r"assign[^.;]{0,120}(copyright|intellectual property)|licen[cs]e[^.;]{0,80}(software|copyright|programme|program)",
         need=r"worldwide|throughout the world|all (countries|territories)|universe|territor(y|ies)", miss="risk",
         advice="If the territory is not stated, an assignment (and, by s. 30A, a licence) extends only within India."),
    dict(id="ip_term", kinds={"ip", "consultancy", "services", "software", "employment"}, title="Duration of the assignment or licence",
         law="Copyright Act, 1957, s. 19(5) (and s. 30A for licences)", when=r"assign[^.;]{0,120}(copyright|intellectual property)|licen[cs]e[^.;]{0,80}(software|copyright|programme|program)",
         need=r"perpetu|full term|entire term|whole term|term of (the )?copyright|subscription term|licen[cs]e term|for a (period|term) of|for the term of this agreement", miss="risk",
         advice="If the period is not stated, it is deemed to be five years from the date of assignment."),
    dict(id="ip_lapse", kinds={"ip", "consultancy", "services"}, title="Lapse if the rights are not used", law="Copyright Act, 1957, s. 19(4)",
         when=r"assign[^.;]{0,120}(copyright|intellectual property)", need=r"shall not lapse|19\s*\(4\)|non[- ]exercise|not be deemed to (have )?lapse",
         miss="check", advice="A right not exercised within one year is deemed to lapse unless the assignment says otherwise."),
    # distribution
    dict(id="rpm", kinds={"distribution", "franchise"}, title="Resale price maintenance", law="Competition Act, 2002, s. 3(4)(e)",
         bad=r"(shall|will) not (re)?sell[^.;]{0,60}(below|less than|lower than)|minimum (re)?sale price|resale price[^.;]{0,40}(fixed|stipulated|determined) by",
         advice="Fixing the resale price is resale price maintenance unless it is clearly stated that lower prices may be "
                "charged; it is void if it causes an appreciable adverse effect on competition in India."),
    dict(id="exclusive", kinds={"distribution", "supply", "franchise", "jv"}, title="Exclusivity", law="Competition Act, 2002, s. 3(4)(b), (c)",
         when=r"exclusiv", advice="Exclusive dealing and exclusive distribution are judged by their effect on competition in India: "
                                  "keep the scope, territory and period no wider than the business needs."),
    dict(id="agency", kinds={"distribution"}, title="Agent or distributor?", law="Indian Contract Act, 1872, s. 205",
         when=r"\bas (an |the )?agent\b|\bagency\b|\bcommission agent\b",
         advice="If the relationship is agency, a principal who revokes a fixed-term agency without sufficient cause must pay "
                "compensation. Say clearly whether the relationship is principal to principal."),
    # supply
    dict(id="risk_title", kinds={"supply", "distribution"}, title="Passing of risk and title", law="Sale of Goods Act, 1930, s. 26",
         need=r"\brisk\b[^.;]{0,120}(pass|transfer)|title[^.;]{0,80}(pass|transfer)|property in the goods", miss="check",
         advice="Unless otherwise agreed, risk passes with property. State when each passes."),
    dict(id="inspection", kinds={"supply"}, title="Inspection and acceptance", law="Sale of Goods Act, 1930, ss. 41, 42",
         need=r"inspect|acceptance|reject", miss="check",
         advice="State the time to examine and reject; otherwise acceptance is deemed after a reasonable time."),
    dict(id="warranty", kinds={"supply", "distribution"}, title="Quality and warranty", law="Sale of Goods Act, 1930, ss. 16, 62",
         need=r"warrant", miss="check", advice="Say which implied conditions as to quality and fitness apply, and the warranty period."),
    # services
    dict(id="manpower", kinds={"services", "consultancy"}, title="Staff deployed at the client's premises", law="OSH Code, 2020, s. 47",
         when=r"(deploy|depute|provide|supply)[^.;]{0,30}(personnel|manpower|staff|workers|contract labour)",
         advice="Supplying or engaging contract labour needs the contractor's licence. Add the licence and compliance with "
                "wages and social security as the provider's duty."),
    # recruitment
    dict(id="consent", kinds={"recruitment"}, title="Candidates' consent", law="DPDP Act, 2023, ss. 5, 6",
         need=r"consent", miss="check", advice="CVs should be shared only after the notice under s. 5 and a free, specific and informed consent under s. 6."),
    # NDA
    dict(id="nda_excl", kinds={"nda"}, title="Exclusions from confidential information", law="",
         need=r"public domain|publicly available|(is|becomes) public|already (known|in (its|the) possession)|lawfully known|(independently developed|developed independently)", miss="missing",
         advice="Add the usual exclusions: public without breach, already known, independently developed, lawfully received."),
    dict(id="nda_return", kinds={"nda"}, title="Return or destruction", law="", need=r"\breturn\b|destroy|destruction", miss="missing",
         advice="Add return or destruction of the information on request or at the end."),
    # ---- partnership deed
    dict(id="p_profit", kinds={"partnership"}, title="Share in profits and losses", law="Indian Partnership Act, 1932, s. 13(b)",
         need=r"profits?[^.;]{0,120}(ratio|proportion|share|per ?cent|%)|share (in|of) (the )?profits", miss="missing",
         advice="State the ratio in which the partners share profits and bear losses; if it is silent they share equally."),
    dict(id="p_capital", kinds={"partnership"}, title="Capital", law="Indian Partnership Act, 1932, s. 13(c), (d)",
         need=r"\bcapital\b", miss="missing", advice="State each partner's capital and whether interest is paid on it."),
    dict(id="p_retire", kinds={"partnership"}, title="Retirement of a partner", law="Indian Partnership Act, 1932, s. 32",
         need=r"retire", miss="missing", advice="Say how a partner may retire and how the retiring partner's share is paid."),
    dict(id="p_death", kinds={"partnership"}, title="Death or insolvency of a partner", law="Indian Partnership Act, 1932, s. 42",
         need=r"death (or insolvency )?of (a|any|the) partner|(on|upon) the death|deceased partner", miss="missing",
         advice="Without a clause, the death or insolvency of a partner dissolves the firm: say whether the firm continues."),
    dict(id="p_dissolve", kinds={"partnership"}, title="Dissolution and settlement of accounts",
         law="Indian Partnership Act, 1932, ss. 40, 43, 48", need=r"dissol", miss="missing",
         advice="Add how the firm may be dissolved and how accounts are settled."),
    dict(id="p_register", kinds={"partnership"}, title="Registration of the firm", law="Indian Partnership Act, 1932, ss. 58, 69",
         need=r"regist[^.;]{0,120}(firm|registrar of firms)|register of firms", miss="check",
         advice="Register the firm: until then partners cannot sue the firm or each other, nor the firm a third party, on contracts."),
    # ---- agreement to sell immovable property
    dict(id="s_title", kinds={"sale_immovable"}, title="Title and documents", law="Transfer of Property Act, 1882, s. 55(1)",
         need=r"\btitle\b", miss="missing",
         advice="Add the vendor's title, delivery of title documents and disclosure of material defects."),
    dict(id="s_encumbrance", kinds={"sale_immovable"}, title="Encumbrances", law="", need=r"encumbranc|free from (all )?(charges|liens|mortgage)",
         miss="missing", advice="Say that the property is free from encumbrances, or list those that remain."),
    dict(id="s_price", kinds={"sale_immovable"}, title="Price and payment schedule", law="",
         need=r"(sale )?consideration|(total|sale) price|price of the property|\(the \"price\"\)", miss="missing", advice="State the total price and when each part is paid."),
    dict(id="s_date", kinds={"sale_immovable"}, title="Date for the sale deed", law="Limitation Act, 1963, Schedule, Art. 54",
         need=r"(on or before|within|not later than)[^.;]{0,60}(days?|months?|\d{4})", miss="check",
         advice="Fix the date by which the sale deed is to be signed: the three years for a suit for specific performance run from it."),
    dict(id="s_register", kinds={"sale_immovable"}, title="Registration and part performance",
         law="Registration Act, 1908, s. 17(1A); Transfer of Property Act, 1882, ss. 53A, 54",
         need=r"regist", miss="missing",
         advice="The agreement creates no interest in the property; if possession is given under it, register it to rely on part performance."),
    # ---- gift deed
    dict(id="g_accept", kinds={"gift"}, title="Acceptance by the donee", law="Transfer of Property Act, 1882, s. 122",
         need=r"accept", miss="missing", advice="Record the donee's acceptance in the donor's lifetime; the donee should sign."),
    dict(id="g_voluntary", kinds={"gift"}, title="Voluntary and without consideration", law="Transfer of Property Act, 1882, s. 122",
         need=r"without (any )?consideration|love and affection|voluntar", miss="missing",
         advice="State that the gift is made voluntarily and without consideration."),
    dict(id="g_witness", kinds={"gift"}, title="Two attesting witnesses", law="Transfer of Property Act, 1882, s. 123",
         need=r"witness", miss="missing", advice="A gift of immovable property must be attested by at least two witnesses."),
    dict(id="g_register", kinds={"gift"}, title="Registration", law="Transfer of Property Act, 1882, s. 123; Registration Act, 1908, s. 17(1)(a)",
         need=r"regist", miss="check",
         advice="A gift of immovable property must be made by a registered instrument (moveable property: registered or by delivery)."),
    # ---- CSR MoU
    dict(id="c_schedule7", kinds={"csr"}, title="Activity within Schedule VII", law="Companies Act, 2013, s. 135(3)(a) and Schedule VII",
         need=r"schedule vii", miss="missing", advice="Name the Schedule VII item the project falls under."),
    dict(id="c_utilisation", kinds={"csr"}, title="Reports and utilisation certificate", law="Companies Act, 2013, s. 135",
         need=r"utili[sz]ation certificate|utili[sz]ation report", miss="missing",
         advice="Require progress reports and a utilisation certificate for each tranche, and the right to audit."),
    dict(id="c_refund", kinds={"csr"}, title="Return of unspent or misused funds", law="Companies Act, 2013, s. 135(5), (6)",
         need=r"unspent|refund|return(ed)? to the company", miss="missing",
         advice="Unspent or misused funds must come back so the Company can meet s. 135(5), (6)."),
    dict(id="c_registration", kinds={"csr"}, title="Implementing agency's registration", law="Companies Act, 2013, s. 135; CSR Rules",
         need=r"csr-?1|registered[^.;]{0,80}csr|registration[^.;]{0,60}csr", miss="check",
         advice="Check that the Implementing Agency is registered for CSR activities [VERIFY: CSR Rules]."),
    # ---- franchise
    dict(id="f_tm", kinds={"franchise"}, title="Trade marks and licence", law="Trade Marks Act, 1999, ss. 48, 49, 53",
         need=r"trade ?marks?", miss="missing", advice="Say the franchisor owns the marks and the franchisee uses them only as permitted."),
    dict(id="f_fees", kinds={"franchise"}, title="Fees and royalty", law="", need=r"royalt|franchise fee", miss="missing",
         advice="State the initial fee, the royalty and when they are paid."),
    dict(id="f_quality", kinds={"franchise"}, title="Standards and quality control", law="Trade Marks Act, 1999, s. 48(2)",
         need=r"operations manual|standards|quality", miss="missing", advice="Keep control of quality: the manual, standards and inspection."),
    dict(id="f_post", kinds={"franchise"}, title="After termination", law="", need=r"de-?brand|cease (to )?us|stop using|discontinue (the )?use",
         miss="missing", advice="Say that the franchisee stops using the brand and system when the agreement ends."),
    # ---- joint venture
    dict(id="j_contribution", kinds={"jv"}, title="Contributions", law="", need=r"contribut", miss="missing",
         advice="State what each party contributes and when."),
    dict(id="j_profit", kinds={"jv"}, title="Profits and losses", law="", need=r"profits?[^.;]{0,120}(ratio|proportion|share|per ?cent|%)|share (in|of) (the )?profits",
         miss="missing", advice="State how profits, losses and costs are shared."),
    dict(id="sh_deadlock", kinds={"jv"}, title="Deadlock", law="", need=r"deadlock", miss="missing", advice="Say how a deadlock is resolved."),
    dict(id="j_exit", kinds={"jv"}, title="Exit", law="", need=r"\bexit\b|buy-?out", miss="missing", advice="Agree the exit routes and price now."),
    # ---- development agreement
    dict(id="s_title", kinds={"development"}, title="Title and documents", law="Transfer of Property Act, 1882, s. 55(1)",
         need=r"\btitle\b", miss="missing", advice="Add the owner's title, the title documents and disclosure of defects."),
    dict(id="d_share", kinds={"development"}, title="Owner's share", law="", need=r"built-?up area|owner'?s share|revenue shar|allot",
         miss="missing", advice="State the owner's share of area or revenue and which units."),
    dict(id="d_timeline", kinds={"development"}, title="Timelines", law="", need=r"timeline|completion date|(complet|construct)[^.;]{0,80}(within|by|months|years)",
         miss="missing", advice="Fix the dates for approvals, start and completion, with consequences for delay."),
    dict(id="d_rera", kinds={"development"}, title="RERA registration", law="Real Estate (Regulation and Development) Act, 2016, ss. 3, 13",
         need=r"real estate regulatory|\brera\b|real estate \(regulation", miss="missing",
         advice="Register the project before any advertisement, booking or sale; registered agreements for sale before taking over 10%."),
    dict(id="d_register", kinds={"development"}, title="Registration of this agreement", law="Registration Act, 1908, s. 17(1A); Transfer of Property Act, 1882, s. 53A",
         need=r"regist(er|ration)[^.;]{0,80}(this agreement|registration act)", miss="check",
         advice="If possession is given under it, register the agreement."),
    # ---- LLP agreement
    dict(id="l_contribution", kinds={"llp"}, title="Contribution of partners", law="", need=r"contribut", miss="missing",
         advice="State each partner's contribution and its value."),
    dict(id="p_profit", kinds={"llp"}, title="Share in profits and losses", law="Limited Liability Partnership Act, 2008, s. 23(4)",
         need=r"profits?[^.;]{0,120}(ratio|proportion|share|per ?cent|%)|share (in|of) (the )?profits", miss="missing",
         advice="State the profit and loss ratio; if silent, the First Schedule to the Act applies."),
    dict(id="l_designated", kinds={"llp"}, title="Designated partners", law="Limited Liability Partnership Act, 2008, s. 7",
         need=r"designated partner", miss="missing", advice="Name at least two designated partners, one resident in India."),
    dict(id="l_cessation", kinds={"llp"}, title="Cessation of a partner", law="Limited Liability Partnership Act, 2008, ss. 24, 25",
         need=r"cess|ceas|resign|retire", miss="missing", advice="Say how a partner leaves and how the share is paid; without it, thirty days' notice applies."),
    dict(id="l_filing", kinds={"llp"}, title="Filing with the Registrar", law="Limited Liability Partnership Act, 2008, s. 23(2)",
         need=r"registrar", miss="check", advice="The LLP agreement and every change to it must be filed with the Registrar."),
    # ---- settlement agreement
    dict(id="st_release", kinds={"settlement"}, title="Full and final settlement", law="", need=r"full and final|releases?\b",
         miss="missing", advice="Say that the settlement is in full and final settlement and what claims are released."),
    dict(id="st_cases", kinds={"settlement"}, title="Pending cases", law="CPC Order XXIII rule 3",
         need=r"withdraw|compromise[^.;]{0,80}(record|decree)|dispose", miss="missing",
         advice="Say how each pending case is withdrawn or the compromise recorded, and by when."),
    dict(id="st_default", kinds={"settlement"}, title="Consequences of default", law="", need=r"default|fail(s|ure)? to (pay|perform)",
         miss="missing", advice="Say what the other party may do if the settlement is not honoured."),
    dict(id="st_mediator", kinds={"settlement"}, title="Mediated settlement: authentication", law="Mediation Act, 2023, ss. 27, 28",
         when=r"mediat", need=r"authenticat", miss="check",
         advice="A mediated settlement is enforceable as a decree only when signed by the parties and authenticated by the mediator."),
    # ---- loan agreement
    dict(id="ln_interest", kinds={"loan"}, title="Interest", law="", need=r"interest", miss="missing", advice="State the rate of interest, or that the loan is interest-free."),
    dict(id="ln_repay", kinds={"loan"}, title="Repayment schedule", law="", need=r"repay", miss="missing", advice="State when and how the loan is repaid."),
    dict(id="ln_default", kinds={"loan"}, title="Events of default", law="", need=r"event of default|events of default|default",
         miss="missing", advice="Add events of default and the right to call the whole loan."),
    dict(id="ln_guarantee", kinds={"loan"}, title="Guarantor's liability", law="Indian Contract Act, 1872, ss. 126, 128",
         when=r"guarant", advice="The guarantor's liability is co-extensive with the borrower's unless limited: the guarantor must sign."),
    dict(id="ln_company", kinds={"loan"}, title="Loan by or to a company", law="Companies Act, 2013, ss. 185, 186",
         when=r"private limited|limited company|\bltd\b|\bcompany\b",
         advice="Check the bar on loans to directors and their relatives (s. 185), approvals and limits (s. 186), and whether a company borrowing is accepting a deposit."),
    # ---- shareholders' agreement
    dict(id="sh_transfer", kinds={"sha"}, title="Transfer restrictions", law="Companies Act, 2013, s. 58",
         need=r"first refusal|tag[- ]along|drag[- ]along|lock[- ]in|right of first offer", miss="missing",
         advice="Add lock-in, right of first refusal, tag-along and drag-along as agreed."),
    dict(id="sh_reserved", kinds={"sha"}, title="Reserved matters", law="", need=r"reserved matter|affirmative vote|prior written consent of",
         miss="missing", advice="List the decisions that need the consent of named shareholders."),
    dict(id="sh_articles", kinds={"sha"}, title="Articles of association", law="Companies Act, 2013, s. 6",
         need=r"articles of association|\barticles\b", miss="missing",
         advice="Put the agreed rights into the Articles: the Act prevails over an agreement."),
    dict(id="sh_deadlock", kinds={"sha"}, title="Deadlock", law="", need=r"deadlock", miss="check", advice="Say how a deadlock is resolved."),
    dict(id="g_revoke", kinds={"gift"}, title="Revocation at the donor's will", law="Transfer of Property Act, 1882, s. 126",
         bad=r"revo[a-z]*[^.;]{0,80}(at (any time|will)|sole discretion|(mere )?will of the donor|as (he|she) (deems|thinks) fit)|donor may[^.;]{0,30}revoke",
         advice="A gift revocable at the mere will of the donor is void to that extent; only an agreed event not depending on the donor's will may revoke it."),
]


def _excerpt(text: str, m: re.Match) -> str:
    a = max(text.rfind(".", 0, m.start()) + 1, m.start() - 250)
    b = text.find(".", m.end())
    b = m.end() + 250 if b == -1 or b - m.end() > 250 else b + 1
    return " ".join(text[a:b].split())


def _page(spans: list[tuple[int, int, int]], pos: int) -> int | None:
    return next((p for s, e, p in spans if s <= pos < e), None)


def _days_over_45(text: str) -> re.Match | None:
    for m in re.finditer(r"(within|in|of|not later than)\s+(\d{2,3})\s*(\([^)]{0,30}\)\s*)?(calendar |working |business )?days?", text, re.I):
        ctx = text[max(0, m.start() - 160): m.end() + 160].lower()
        if int(m.group(2)) > 45 and re.search(r"pay|invoice|bill|dues|consideration|fees", ctx):
            return m
    return None


def _late_wages(text: str) -> re.Match | None:
    """Monthly salary promised later than the 7th of the next month (Code on Wages, 2019, s. 17(1)(iv)).
    Only the sentence of the match is read, and reimbursements, bills and bonuses are left alone."""
    def sentence(m: re.Match) -> str:
        a = max(text.rfind(".", 0, m.start()), text.rfind("\n", 0, m.start())) + 1
        b = min([x for x in (text.find(".", m.end()), text.find("\n", m.end())) if x != -1] or [len(text)])
        return text[a:b].lower()

    def about_salary(s: str) -> bool:
        return bool(re.search(r"salary|wages|remuneration", s)) and not re.search(r"reimburs|expense|bill|invoice|bonus|incentive", s)

    for m in re.finditer(r"(within|in|not later than|by)\s+(\d{1,3})\s*(\([^)]{0,30}\)\s*)?(calendar |working |business )?days?", text, re.I):
        s = sentence(m)
        if int(m.group(2)) > 7 and about_salary(s) and "month" in s:
            return m
    for m in re.finditer(r"(\d{1,2})(st|nd|rd|th)?\s+(day\s+)?of\s+(the\s+)?(following|succeeding|next)\s+month", text, re.I):
        if int(m.group(1)) > 7 and about_salary(sentence(m)):
            return m
    return None


def _lease_over_year(text: str) -> re.Match | None:
    """A lease that needs a registered instrument: more than a year, from year to year, or a yearly rent."""
    for m in re.finditer(r"from year to year|yearly rent|annual rent", text, re.I):
        # the rule itself quoted in the agreement ("... can be made only by a registered instrument") is not such a lease
        ctx = text[max(0, m.start() - 200): m.end() + 200].lower()
        if not re.search(r"registered instrument|section 107|s\. 107", ctx):
            return m
    for m in re.finditer(r"(period|term) of\s+(\d{1,3})\s*(\([^)]{0,30}\)\s*)?(years?|months?)", text, re.I):
        n, unit = int(m.group(2)), m.group(4).lower()
        if (unit.startswith("year") and n >= 2) or (unit.startswith("month") and n > 12):
            return m
    return None


def review(text: str, kind: str | None = None, spans: list[tuple[int, int, int]] | None = None,
           state: str = "", msme: str = "unknown", industry: str = "") -> dict:
    """Run the checklist. `spans` maps character ranges of `text` to page numbers; `state` is where it is signed;
    `msme` says whether the party paid is a micro or small enterprise (yes / no / unknown)."""
    guessed = guess_kind(text)
    kind = kind if kind in KINDS else guessed
    spans = spans or []
    out = []

    def add(c: dict, status: str, m: re.Match | None = None, advice: str | None = None):
        out.append({"id": c["id"], "title": c["title"], "law": c.get("law", ""), "status": status,
                    "advice": advice or c["advice"], "excerpt": _excerpt(text, m) if m else "",
                    "page": _page(spans, m.start()) if m else None})

    for c in CHECKS:
        if c["id"] in SKIP.get(kind, ()):
            continue
        if c.get("kinds") and kind not in c["kinds"]:
            continue
        if c.get("when") and not re.search(c["when"], text, re.I):
            continue
        if c.get("bad"):
            m = re.search(c["bad"], text, re.I)
            if m:
                add(c, "risk", m)
            elif not c.get("need"):
                continue
        if c.get("need"):
            m = re.search(c["need"], text, re.I)
            add(c, "ok", m) if m else add(c, c.get("miss", "missing"))
        elif not c.get("bad"):
            add(c, "check", re.search(c["when"], text, re.I) if c.get("when") else None)

    st = stamp_duty.state_of(state) if state else None
    if st:  # the State is known: name its Stamp Act in the stamp check
        a = stamp_duty.act_for(st)
        for x in out:
            if x["id"] == "stamp":
                x["law"] = a["act"] if a["own_act"] else x["law"]
                x["advice"] = f"Signed in {st}: check that duty under {a['act']} was paid at signing. " + x["advice"].split(". ", 1)[1]
                if st == "Maharashtra" and kind == "premises" and re.search(r"leave and licen", text, re.I):
                    x["advice"] += (" For a leave and licence of up to sixty months the duty is 0.25 per cent of the licence fees, "
                                    "non-refundable deposit and 10 per cent a year interest on the refundable deposit (Schedule I, "
                                    "Article 36A): use the calculator in Agreement Drafting.")
    if kind in PAYING and msme != "no" and (m := _days_over_45(text)):
        add({"id": "msme", "title": "Payment period over 45 days", "law": "MSMED Act, 2006, ss. 15, 16"}, "risk" if msme == "yes" else "check", m,
            ("The party paid is a micro or small enterprise: " if msme == "yes" else "If the party paid is a micro or small enterprise, ")
            + "the agreed period cannot exceed 45 days from acceptance, and on delay the buyer owes compound interest at three "
              "times the RBI bank rate whatever the agreement says.")
    if kind == "employment":
        if m := _late_wages(text):
            add({"id": "wage_date", "title": "Date of paying the salary", "law": "Code on Wages, 2019, s. 17(1)(iv)"}, "risk", m,
                "Monthly wages must be paid before the expiry of the seventh day of the following month. A later date cannot be "
                "agreed; change it to the 7th or earlier.")
        if m := re.search(r"(terminat\w*|dismiss\w*|remov\w*)[^.]{0,80}\bwithout\s+(any\s+)?(prior\s+)?(notice|reason|cause)", text, re.I):
            add({"id": "no_notice", "title": "Termination without notice", "law": "Industrial Relations Code, 2020, s. 70"}, "risk", m,
                "A worker with one year's continuous service can be retrenched only after one month's written notice with reasons "
                "(or wages in lieu), retrenchment compensation of fifteen days' average pay for each completed year, and notice to "
                "the Government. Whether the employee is a 'worker' depends on the work and pay; even for others, give a notice "
                "period or pay in lieu, and keep dismissal for misconduct to an enquiry.")
    if kind == "premises":
        if re.search(r"\blease\b", text, re.I) and (m := _lease_over_year(text)):
            add({"id": "registration", "title": "Registration of the lease",
                 "law": "Transfer of Property Act, 1882, s. 107; Registration Act, 1908, s. 17(1)(d)"}, "risk", m,
                "A lease from year to year, for more than one year, or reserving a yearly rent can be made only by a registered instrument.")
        mh = r"maharashtra|mumbai|pune|thane|nagpur|nashik|navi mumbai"
        if re.search(mh, text, re.I) or re.search(mh, state, re.I):
            add({"id": "mh55", "title": "Registration in Maharashtra", "law": "Maharashtra Rent Control Act, 1999, s. 55"}, "check",
                re.search(mh, text, re.I),
                "Every leave and licence or letting of premises in Maharashtra must be in writing and registered; the landlord is responsible.")

    pack = industry_packs.find(industry)
    if pack:  # the sector's own checks
        for c in industry_packs.PACKS[pack]["checks"]:
            m = re.search(c["need"], text, re.I)
            add(c, "ok", m) if m else add(c, c["miss"])

    order = {"risk": 0, "missing": 1, "check": 2, "ok": 3}
    out.sort(key=lambda x: order[x["status"]])
    counts = {s: sum(1 for x in out if x["status"] == s) for s in order}
    return {"kind": kind, "kind_label": KINDS[kind], "guessed": guessed, "findings": out, "counts": counts,
            "industry": pack, "industry_label": industry_packs.PACKS[pack]["label"] if pack else ""}


AI_SYSTEM = (
    "You review an agreement governed by the laws of India for the advocate or in-house counsel in charge, on behalf of "
    "the party named as the client. Start with KEY TERMS: the parties, date, term and renewal, price and payment, main "
    "obligations of each party, termination, liability and indemnity, governing law and disputes - one line each, with "
    "the clause number; write 'not stated' where the agreement is silent. Then go through it clause by clause and report "
    "only what matters to the client: clauses void or unenforceable under Indian law (Indian Contract Act, "
    "1872, ss. 23, 27, 28, 74), one-sided or unclear terms, missing protections for the client, inconsistent defined terms, "
    "wrong statute names or repealed law, and terms that need sector rules. For each point write: the clause number and "
    "a few words quoted from it, the problem, the law if one applies (exact Act and section; cite no case law), and the "
    "wording you suggest. Group the points under RISKS, MISSING, and IMPROVEMENTS, most serious first, judged from the "
    "client's side and the client's concerns if given. End with NEGOTIATION POINTS: the five changes the client should "
    "ask for first. The automatic "
    "checklist results are given; do not repeat a point it already makes unless you add to it. Plain text, numbered "
    "points, no markdown, no introduction or closing remarks. If you are unsure of a provision, mark it [VERIFY]."
)
