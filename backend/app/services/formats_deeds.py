"""Deeds and agreements the law shapes: a partnership deed, an agreement to sell immovable property and a gift deed.

Provisions cited were read from the library's text: Indian Partnership Act, 1932, ss. 4, 11-14, 31, 32, 40-44, 46, 48,
58, 59 and 69; Transfer of Property Act, 1882, ss. 53A, 54, 55, 122, 123 and 126; Registration Act, 1908, ss. 17 (incl.
(1A)) and 49; Specific Relief Act, 1963, ss. 10 and 16; Indian Contract Act, 1872, s. 74; Limitation Act, 1963, Schedule,
Article 54 (as in the limitation calculator). Stamp duty and registration fees differ from State to State and are not
stated here.
"""

from .formats_agreements import CONF, FM, _D, _G, _N, _F, _agreement

_HEIRS = "which expression shall, unless repugnant to the context, include his or her heirs, legal representatives and assigns"
_WIT = ["WITNESSES:", "1. Signature: ____________________  Name and address: ____________________",
        "2. Signature: ____________________  Name and address: ____________________"]


def _individuals(title: str, role1: str, role2: str) -> dict:
    """Title and execution block for an agreement between two individuals."""
    return {
        "title": {"en": [f'This {title} (the "Agreement") is made at {{place}} on {{date}}', "BETWEEN",
                         f'{{p1}}, {{p1_details}} (the "{role1}", {_HEIRS}) of the ONE PART;', "AND",
                         f'{{p2}}, {{p2_details}} (the "{role2}", {_HEIRS}) of the OTHER PART.',
                         f'The {role1} and the {role2} are each a "Party" and together the "Parties".']},
        "closing": {"en": ["IN WITNESS WHEREOF the Parties have signed this Agreement on the date and at the place first written above.", "",
                           f"Signed by the said {{p1}} ({role1})", "Signature: ____________________", "",
                           f"Signed by the said {{p2}} ({role2})", "Signature: ____________________", ""] + _WIT},
    }


partnership = _agreement(
    "Firms and companies", "Partnership deed (firm)", "Partnership Deed", "First Partner", "Second Partner", [
        ("RECITALS", "the Partners have agreed to carry on business in partnership on the terms below"),
        ("Name and place of business", "firm name; principal place of business; other places"),
        ("Nature of business", "the business; no change without the consent of all Partners (Indian Partnership Act, "
         "1932, s. 12(c))"),
        ("Commencement and duration", "date of commencement; partnership at will, or for a fixed term or undertaking"),
        ("Capital", "each Partner's capital contribution, how and when brought in; further capital; interest on capital, "
         "if any, payable only out of profits (s. 13(c))"),
        ("Profits and losses", "the ratio in which the Partners share profits and bear losses (equal if not stated, s. "
         "13(b)); interest on loans by a Partner"),
        ("Working partners and remuneration", "which Partners work in the business; remuneration, if any (none unless "
         "agreed, s. 13(a)) [VERIFY: limits under the Income-tax Act]"),
        ("Management, banking and authority", "decisions by majority on ordinary matters; matters needing all Partners; "
         "who operates the bank accounts and signs; limits on borrowing, guarantees and gifts"),
        ("Books of account and audit", "books kept at the principal place of business; every Partner may inspect and copy "
         "them (s. 12(d)); accounting year; audit"),
        ("Duties and restrictions", "diligence; no other business while a Partner unless agreed (s. 11(2)); no use of firm "
         "property for private purposes; account for private profits"),
        ("Admission of a new partner", "only with the consent of all Partners (s. 31(1))"),
        ("Retirement", "by notice of the agreed period or with consent (s. 32(1)); payment of the retiring Partner's "
         "share; public notice of retirement"),
        ("Death or insolvency of a partner", "whether the firm continues with the surviving Partners (and heirs) and how "
         "the deceased Partner's share is paid (otherwise the firm is dissolved, s. 42(c), (d))"),
        ("Dissolution and settlement of accounts", "by consent or notice (ss. 40, 43); settlement under s. 48: debts to "
         "outsiders first, then advances by Partners, then capital, then the surplus in the profit ratio; goodwill"),
        ("Registration of the firm", "the Partners shall sign and file the statement under s. 58 with the Registrar of "
         "Firms and keep the register up to date"),
        _D, _N, _G,
        ("SCHEDULE - PARTNERS, CAPITAL AND PROFIT SHARE", "each Partner's name, address, capital and share in profits and losses"),
    ],
    [_F("firm", "Firm name and business", "e.g. M/s Sharma Traders, wholesale trade in textiles at Surat"),
     _F("partners", "All partners, capital and profit shares", "e.g. A - Rs 5 lakh, 50%; B - Rs 5 lakh, 50%"),
     _F("duration", "Duration", "at will, or e.g. 5 years")],
    ["A partnership is the relation between persons who agree to share the profits of a business carried on by all or "
     "any of them acting for all (Indian Partnership Act, 1932, s. 4).",
     "Where the deed is silent the Act's defaults apply: equal shares of profit and loss, no remuneration, interest on "
     "capital only out of profits and 6% a year on advances beyond capital (s. 13).",
     "Register the firm (statement under s. 58, entry in the Register of Firms, s. 59): until it is registered, a partner "
     "cannot sue the firm or another partner, and the firm cannot sue a third party, to enforce a right arising from a "
     "contract (s. 69).",
     "Without a contrary clause, the death or insolvency of a partner dissolves the firm (s. 42(c), (d)); add a "
     "continuation clause if the business is to go on.",
     "A partner may be barred from any other business while a partner (s. 11(2)); a restraint after leaving must be "
     "checked separately [VERIFY].",
     "Stamp duty on a partnership deed and the registration fee are fixed by the State: check them. A firm also needs PAN "
     "and, where applicable, GST and Shops and Establishments registration."])

sale = _agreement(
    "Property", "Agreement to sell (immovable property)", "Agreement to Sell", "Vendor", "Purchaser", [
        ("RECITALS", "how the Vendor became owner (chain of title in brief); that the Vendor has agreed to sell and the "
         "Purchaser to buy the Property on these terms"),
        ("Agreement to sell", "the Vendor agrees to sell and the Purchaser agrees to buy the Property described in the "
         "Schedule, free from encumbrances"),
        ("Price and payment", "total sale consideration; earnest money paid on signing (amount, mode, receipt); balance "
         "and the dates and modes of payment; tax deducted at source [VERIFY]"),
        ("Title and documents", "the Vendor's title; documents of title handed over for inspection; disclosure of every "
         "material defect in the Property or the title (Transfer of Property Act, 1882, s. 55(1)(a)-(c)); search and "
         "title report by the Purchaser"),
        ("Encumbrances, dues and taxes", "no mortgage, charge, lease, litigation or attachment; dues, taxes and charges "
         "up to the date of sale paid by the Vendor"),
        ("Completion and sale deed", "date by which the sale deed is to be signed and registered; who pays stamp duty and "
         "registration; permissions and no-objection certificates needed"),
        ("Possession", "when and how possession is handed over (on the sale deed, unless agreed otherwise)"),
        ("Default and termination", "if the Purchaser defaults: what part of the earnest money may be forfeited (a "
         "reasonable sum only, Indian Contract Act, 1872, s. 74); if the Vendor defaults: refund with interest or "
         "specific performance; notice and time to cure"),
        ("Specific performance", "each Party may seek specific performance (Specific Relief Act, 1963, ss. 10, 16)"),
        ("Registration of this agreement", "whether this Agreement will be registered, and the effect if not (Registration "
         "Act, 1908, s. 17(1A); Transfer of Property Act, s. 53A)"),
        ("Governing law and jurisdiction", "laws of India; the civil court at the place where the Property is situated to "
         "have exclusive jurisdiction"),
        _N, _G,
        ("SCHEDULE - THE PROPERTY", "full description: survey / khasra / plot no., area, boundaries, municipal number, "
         "village or locality, sub-district and district"),
    ],
    [_F("property", "Property", "e.g. Flat 302, Shanti Heights, plot 14, Sector 7, Kharghar, Navi Mumbai, 85 sq m carpet"),
     _F("price", "Price and payment", "e.g. Rs 90 lakh; Rs 9 lakh on signing, balance by 31 March 2027"),
     _F("completion", "Sale deed by", "e.g. 31 March 2027")],
    ["A contract for the sale of immovable property does not, of itself, create any interest in or charge on the "
     "property; ownership passes only by a registered sale deed where the property is worth Rs 100 or more (Transfer of "
     "Property Act, 1882, s. 54).",
     "If possession is given under the agreement, the Purchaser can rely on part performance (s. 53A) only if the "
     "agreement is registered (Registration Act, 1908, s. 17(1A)). An unregistered agreement can still be received as "
     "evidence of the contract in a suit for specific performance (s. 49, proviso).",
     "A Party seeking specific performance must prove that he has performed or has always been ready and willing to "
     "perform his part (Specific Relief Act, 1963, s. 16(c)). The suit must be filed within three years of the date "
     "fixed for performance or, if none, of notice of refusal (Limitation Act, Article 54): see the limitation calculator.",
     "Forfeiture of earnest money is judged as a sum named for breach: keep it reasonable (Indian Contract Act, 1872, s. 74).",
     "The seller must disclose material defects in the property or the title and produce the title documents (Transfer "
     "of Property Act, s. 55(1)).",
     "Stamp duty on an agreement to sell (and on one with possession, which some States charge as a conveyance) is fixed "
     "by the State: check it. Since 26.09.2022 a contract for the sale of immovable property is no longer excluded from "
     "electronic signature (Information Technology Act, 2000, First Schedule, entry 5 omitted by S.O. 4720(E)); a "
     "registered agreement is still signed before the Sub-Registrar unless the State registers it online."],
    ai_note="This is an agreement between individuals for one property: no arbitration clause; disputes go to the civil "
            "court where the Property is situated.")
sale.update(_individuals("Agreement to Sell", "Vendor", "Purchaser"))
sale["notes"] = {"en": sale["notes"]["en"][:6]}  # no arbitration here: the contract notes do not apply

gift = _agreement(
    "Property", "Gift deed", "Gift Deed", "Donor", "Donee", [
        ("RECITALS", "how the Donor owns the Property; the relationship between the Donor and the Donee; the Donor's wish "
         "to give it out of natural love and affection"),
        ("Gift", "the Donor, voluntarily and without consideration, transfers the Property described in the Schedule to "
         "the Donee absolutely, with all rights (Transfer of Property Act, 1882, s. 122)"),
        ("Acceptance", "the Donee accepts the gift, in the Donor's lifetime, and signs this deed in token of acceptance"),
        ("Possession and title documents", "possession handed over; title documents delivered; mutation in revenue and "
         "municipal records"),
        ("Title and encumbrances", "the Donor's title; that the Property is free from encumbrances, or those that remain"),
        ("Conditions, if any", "only a condition on a specified event not depending on the Donor's will; no right to "
         "revoke at the Donor's will (s. 126)"),
        ("Registration", "the deed to be registered, signed by the Donor and attested by two witnesses (s. 123; "
         "Registration Act, 1908, s. 17(1)(a))"),
        ("SCHEDULE - THE PROPERTY", "full description of the property gifted"),
    ],
    [_F("property", "Property gifted", "e.g. House No. 12, Civil Lines, Jaipur, 200 sq yd"),
     _F("relationship", "Relationship of the donee", "e.g. son of the Donor")],
    ["A gift is a voluntary transfer without consideration, accepted by or for the donee in the donor's lifetime; if the "
     "donee dies before accepting, the gift is void (Transfer of Property Act, 1882, s. 122).",
     "A gift of immovable property must be made by a registered instrument signed by the donor and attested by at least "
     "two witnesses (s. 123; Registration Act, 1908, s. 17(1)(a)); unregistered, it does not affect the property (s. 49).",
     "A gift revocable at the mere will of the donor is void to that extent; it may be suspended or revoked only on an "
     "agreed event not depending on the donor's will, or where a contract could be rescinded (s. 126).",
     "Where several things are given in one transfer and one carries an obligation, the donee must accept all or "
     "nothing (s. 127).",
     "Stamp duty on a gift deed is fixed by the State, and many States charge less for gifts to close relatives: check "
     "it. Income-tax on gifts from non-relatives: check [VERIFY]."],
    ai_note="This is the Donor's deed, not a contract: write it as 'THIS DEED OF GIFT', the Donor transferring and the "
            "Donee accepting; no arbitration, notices or termination clauses.")
gift["title"] = {"en": ["THIS DEED OF GIFT is made at {place} on {date}", "BY",
                        f'{{p1}}, {{p1_details}} (the "Donor", {_HEIRS})', "IN FAVOUR OF",
                        f'{{p2}}, {{p2_details}} (the "Donee", {_HEIRS}).']}
gift["closing"] = {"en": ["IN WITNESS WHEREOF the Donor has signed this deed, and the Donee has signed it in acceptance of "
                          "the gift, on the date and at the place first written above.", "",
                          "Signed by the said {p1} (Donor)", "Signature: ____________________", "",
                          "Accepted by the said {p2} (Donee)", "Signature: ____________________", ""] + _WIT +
                   ["", "[To be presented for registration before the Sub-Registrar]"]}
gift["notes"] = {"en": gift["notes"]["en"][:5]}  # a gift deed needs none of the contract notes (arbitration, s. 74 ...)

DEED_FORMATS = {"agr_partnership": partnership, "agr_sale": sale, "agr_gift": gift}
DEED_GROUP_HI = {"Firms and companies": "फर्म एवं कंपनी"}

for _f in (sale, gift):  # one property between individuals: the sector list does not apply
    _f["fields"] = [x for x in _f["fields"] if x["key"] != "industry"]


# ---------------------------------------------------------------- batch 2: LLP, settlement, loan, shareholders
# Further provisions read from the library: Limited Liability Partnership Act, 2008, ss. 7, 23-27; Mediation Act, 2023,
# ss. 22, 27, 28; CPC Order XXIII rule 3; Negotiable Instruments Act, 1881, s. 4; Companies Act, 2013, ss. 6, 58, 62,
# 185, 186; Indian Contract Act, 1872, ss. 25, 27, 74, 126, 128.

llp = _agreement(
    "Firms and companies", "LLP agreement", "Limited Liability Partnership Agreement", "First Partner", "Second Partner", [
        ("RECITALS", "the LLP's name and LLPIN, date of incorporation, registered office; the Partners' wish to record their "
         "mutual rights and duties (Limited Liability Partnership Act, 2008, s. 23(1))"),
        ("Name, office and business", "name of the LLP; registered office; the business; other places of business"),
        ("Partners and designated partners", "the Partners; the designated partners (at least two individuals, one "
         "resident in India, s. 7) and their duties for filings and compliance"),
        ("Contribution", "each Partner's contribution in money, property or services and its agreed value; further "
         "contribution; no interest on contribution unless agreed"),
        ("Profits and losses", "the ratio in which Partners share profits and losses; drawings; remuneration of working "
         "Partners [VERIFY: Income-tax Act limits]"),
        ("Management and decisions", "decisions by majority; matters needing the consent of all Partners (change of "
         "business, admission of a partner, borrowing above a limit, sale of the business); meetings and minutes"),
        ("Authority of partners", "each Partner is the agent of the LLP, not of the other Partners (s. 26); limits on "
         "authority and who signs cheques and contracts (s. 27)"),
        ("Accounts and audit", "books of account at the registered office; financial year; audit; statement of account "
         "and solvency and annual return filed on time [VERIFY: forms and due dates under the LLP Rules]"),
        ("Admission of a new partner", "only with the consent of all Partners; the new Partner signs a deed of adherence"),
        ("Cessation of a partner", "by notice of not less than thirty days or as agreed (s. 24(1)); death, unsound mind or "
         "insolvency (s. 24(2)); valuation and payment of the outgoing Partner's share; notice to the Registrar within "
         "thirty days (s. 25(2))"),
        ("Duties of partners", "good faith; account for profits; no competing business while a Partner; confidentiality; "
         "indemnity to the LLP for loss caused by fraud or wilful default"),
        ("Winding up", "voluntary winding up by the Partners' decision; distribution of assets after paying creditors"),
        ("Filing of this agreement", "this Agreement and every change to it filed with the Registrar (s. 23(2)) [VERIFY: "
         "form and time under the LLP Rules]"),
        _D, _N, _G,
        ("SCHEDULE - PARTNERS, CONTRIBUTION AND SHARE", "each Partner's name, address, DPIN / DIN if a designated "
         "partner, contribution and share in profits and losses"),
    ],
    [_F("llp", "LLP name, LLPIN and business", "e.g. Arya Consulting LLP, LLPIN AAB-1234, management consultancy"),
     _F("partners", "All partners, contribution and profit shares", "e.g. A - Rs 1 lakh, 50%, designated partner; B ..."),
     _F("designated", "Designated partners", "e.g. A (resident in India) and B")],
    ["The mutual rights and duties of the partners, and of the LLP and its partners, are governed by the LLP agreement; "
     "where it is silent, the First Schedule to the Limited Liability Partnership Act, 2008 applies (s. 23(1), (4)).",
     "The LLP agreement and every change to it must be filed with the Registrar (s. 23(2)). An agreement signed before "
     "incorporation binds the LLP only if all partners ratify it after incorporation (s. 23(3)).",
     "At least two designated partners who are individuals, one of them resident in India (s. 7).",
     "Without an agreed term, a partner may leave by thirty days' written notice (s. 24(1)); a change in partners is "
     "notified to the Registrar within thirty days (s. 25(2)).",
     "Each partner is the agent of the LLP but not of the other partners (s. 26); a partner acting with intent to defraud "
     "loses limited liability (s. 30).",
     "Stamp duty on an LLP agreement is fixed by the State, often by the amount of contribution: check it."])

settlement = _agreement(
    "Disputes and recovery", "Settlement agreement", "Settlement Agreement", "First Party", "Second Party", [
        ("RECITALS", "the relationship between the Parties; the dispute and every case, notice or complaint pending (court, "
         "case number, stage); that the Parties have settled it on these terms without admission of liability"),
        ("Settlement amount and payment", "the amount; instalments with dates and mode; what happens to cheques or "
         "security already given"),
        ("Obligations of the parties", "what each Party shall do apart from payment (return of goods, handing over "
         "documents, possession, withdrawal of a notice), with dates"),
        ("Withdrawal or compromise of pending cases", "each pending case to be withdrawn or a compromise recorded within an "
         "agreed time; a joint application in the agreed form to the court so that the compromise is recorded and a "
         "decree passed (CPC Order XXIII rule 3); no fresh case on the same cause"),
        ("Full and final settlement and release", "on performance, each Party releases the other from all claims arising "
         "out of the dispute; claims not released, if any"),
        ("Default", "if a Party fails to pay or perform: notice and a short time to cure; then the other Party may enforce "
         "this Agreement or the compromise decree, or revive its claims, as agreed"),
        ("No admission and confidentiality", "the settlement is without admission of liability; its terms are "
         "confidential except to enforce it or as the law requires"),
        ("Mediated settlement", "if reached in mediation: signed by the Parties and authenticated by the mediator, final, "
         "binding and enforceable as a decree (Mediation Act, 2023, s. 27); otherwise delete"),
        _D, _N, _G,
        ("SCHEDULE - PENDING CASES AND PAYMENT PLAN", "each case (court, number, parties, stage) and each instalment "
         "(amount, date, mode)"),
    ],
    [_F("dispute", "The dispute and pending cases", "e.g. unpaid invoices of Rs 12 lakh; CS (COMM) 45/2026, Delhi"),
     _F("terms", "Agreed terms", "e.g. Rs 9 lakh in 3 monthly instalments; suit withdrawn after the last payment")],
    ["A suit adjusted by a lawful agreement or compromise in writing signed by the parties is recorded by the court, which "
     "passes a decree in accordance with it (CPC Order XXIII rule 3): file the settlement with a joint application.",
     "A mediated settlement agreement signed by the parties and authenticated by the mediator is final and binding and is "
     "enforced as if it were a decree (Mediation Act, 2023, s. 27); it can be challenged only for fraud, corruption, "
     "impersonation or a dispute not fit for mediation, within ninety days of receiving a copy (s. 28).",
     "What is said in mediation is confidential (Mediation Act, 2023, s. 22): do not quote it in the settlement.",
     "A criminal case is withdrawn or compounded only as the criminal law allows: check whether the offence is "
     "compoundable before promising to withdraw it [VERIFY].",
     "Make the default clause precise: what the other party may do, and from what date interest runs."],
    ai_note="Record the dispute neutrally and without admission of liability.")

loan = _agreement(
    "Disputes and recovery", "Loan agreement (with promissory note)", "Loan Agreement", "Lender", "Borrower", [
        ("RECITALS", "the Borrower's request for a loan and its purpose; the Lender's agreement to lend on these terms"),
        ("Loan and disbursement", "the amount; disbursement by bank transfer on a date or in tranches; the Borrower's "
         "acknowledgement of receipt"),
        ("Purpose", "the purpose; no other use without consent"),
        ("Interest", "rate per year, simple or compound, how calculated and when paid; tax deducted at source [VERIFY]"),
        ("Repayment", "repayment schedule (instalments or bullet) with dates; mode; prepayment with or without charge"),
        ("Security and guarantee", "security, if any (mortgage, pledge, hypothecation, post-dated cheques); a guarantor's "
         "liability, co-extensive with the Borrower's unless limited (Indian Contract Act, 1872, ss. 126, 128)"),
        ("Promissory note", "the Borrower signs a demand promissory note for the loan as in the Schedule, as further "
         "evidence of the debt (Negotiable Instruments Act, 1881, s. 4)"),
        ("Representations of the borrower", "capacity and authority; no default under other loans; true information"),
        ("Events of default", "non-payment within an agreed number of days; breach; insolvency; false representation"),
        ("Consequences of default", "the whole loan with interest becomes payable on notice; default interest at a "
         "reasonable rate (s. 74); costs of recovery; enforcement of security"),
        ("Lender's compliance", "where the Lender or Borrower is a company: the Companies Act, 2013, ss. 185 and 186 and "
         "the deposit rules [VERIFY]; State money-lending law if the Lender lends as a business [VERIFY]"),
        _D, _N, _G,
        ("SCHEDULE - DEMAND PROMISSORY NOTE", "the note in these words: 'On demand, I / We (the Borrower) promise to pay (the "
         "Lender) or order the sum of Rs (amount) (Rupees (in words) only) with interest at (rate) per cent per annum from "
         "the date of this note, for value received by bank transfer.' Place, date and the Borrower's signature across "
         "a revenue stamp; check the stamp duty under the State's Stamp Act"),
    ],
    [_F("amount", "Loan amount and disbursement", "e.g. Rs 10 lakh by RTGS on signing"),
     _F("interest", "Interest", "e.g. 12% a year simple, paid monthly"),
     _F("repayment", "Repayment", "e.g. 24 equal monthly instalments from 1 April 2027"),
     _F("security", "Security / guarantor", "e.g. personal guarantee of Mr. X; 24 post-dated cheques")],
    ["A promissory note is an unconditional written undertaking, signed by the maker, to pay a certain sum of money to a "
     "certain person or to his order (Negotiable Instruments Act, 1881, s. 4): keep it unconditional and give its "
     "amount in figures and words.",
     "A guarantor's liability is co-extensive with the borrower's unless the contract limits it (Indian Contract Act, "
     "1872, ss. 126, 128): have the guarantor sign the agreement or a separate deed of guarantee.",
     "Default interest and charges are reasonable compensation, not a penalty (s. 74): keep them moderate.",
     "A company lending to its director or a director's relative or firm is barred, and other loans by a company need "
     "board or shareholder approval within limits (Companies Act, 2013, ss. 185, 186). A company borrowing from a "
     "non-director may be accepting a deposit [VERIFY: Companies (Acceptance of Deposits) Rules].",
     "A person who lends money as a business may need a licence under the State's money-lending law [VERIFY].",
     "Stamp duty on the loan agreement and on the promissory note is fixed by the State: check both. Lend and repay by "
     "bank transfer [VERIFY: Income-tax Act limits on cash loans]."])

sha = _agreement(
    "Firms and companies", "Shareholders' / founders' agreement", "Shareholders' Agreement", "First Shareholder",
    "Second Shareholder", [
        ("RECITALS", "the Company (name, CIN, registered office), its share capital and present shareholding; the "
         "Parties' wish to record how the Company is run and how shares may be transferred; the Company joins to be bound"),
        ("Shareholding and capital", "shareholding on signing; further funding and how new shares are offered (pro rata to "
         "existing shareholders, Companies Act, 2013, s. 62, unless waived)"),
        ("Board of directors", "number of directors; each shareholder's right to nominate; chairperson; quorum; casting "
         "vote"),
        ("Reserved matters", "decisions needing the consent of the named shareholders (issue of shares, borrowing above a "
         "limit, change of business, related-party transactions, budget, appointment of key officers)"),
        ("Founders' commitment", "time and attention; vesting of founder shares [VERIFY]; leaver terms; assignment of IP "
         "created for the Company"),
        ("Transfer of shares", "lock-in; right of first refusal; tag-along; drag-along; transfers to affiliates; deed of "
         "adherence by every transferee"),
        ("Information rights", "accounts, budgets and board papers to each shareholder"),
        ("Deadlock", "escalation, mediation, and if still unresolved the agreed exit (buy-sell or sale)"),
        ("Exit", "the agreed route and time for exit"),
        ("Non-solicitation and confidentiality", "confidentiality; non-solicitation of employees and customers while a "
         "shareholder; no restraint after exit except as the law allows (Indian Contract Act, 1872, s. 27) [VERIFY]"),
        ("Articles of association", "the Articles to be amended to include the transfer and governance rights, since the "
         "Act prevails over any agreement (Companies Act, 2013, s. 6); in case of conflict the Parties shall vote to amend "
         "the Articles"),
        ("Term and termination", "until a Party holds no shares, or listing, or as agreed"),
        _D, _N, _G,
        ("SCHEDULE - SHAREHOLDING", "each shareholder's name, number and class of shares and percentage"),
    ],
    [_F("company", "Company name and CIN", "e.g. Nova Labs Private Limited, CIN U62099KA2025PTC123456"),
     _F("holding", "Shareholding", "e.g. A 50%, B 30%, ESOP pool 20%"),
     _F("board", "Board and reserved matters", "e.g. A and B one nominee each; unanimous consent for new shares")],
    ["The Companies Act, 2013 prevails over anything contrary in the articles or in any agreement (s. 6): put the "
     "transfer restrictions and governance rights into the Articles of the Company as well.",
     "A private company that refuses to register a transfer must send notice of refusal with reasons within thirty days "
     "(s. 58(1)). In a public company shares are freely transferable, but a contract between persons about transfer of "
     "securities is enforceable as a contract (s. 58(2)).",
     "Further shares are offered first to existing shareholders in proportion to their holding unless the special "
     "resolution route is used (s. 62) [VERIFY].",
     "A restraint on a founder carrying on a business after exit is void except on the sale of goodwill (Indian Contract "
     "Act, 1872, s. 27): keep non-compete to the period of shareholding [VERIFY].",
     "A foreign investor brings in FEMA pricing and reporting rules [VERIFY].",
     "Stamp duty on the agreement and on any share transfer is payable: check it."],
    ai_note="The Company is also a party (as a confirming party bound by the agreement): mention it in the recitals.")

DEED_FORMATS.update({"agr_llp": llp, "agr_settlement": settlement, "agr_loan": loan, "agr_sha": sha})
DEED_GROUP_HI["Disputes and recovery"] = "विवाद एवं वसूली"


# ---------------------------------------------------------------- batch 3: CSR, franchise, joint venture, development
# Further provisions read from the library: Companies Act, 2013, s. 135; Trade Marks Act, 1999, ss. 48, 49, 53;
# Competition Act, 2002, s. 3; Real Estate (Regulation and Development) Act, 2016, ss. 3, 13. Schedule VII to the
# Companies Act is on India Code only: the activity is marked [VERIFY].

csr = _agreement(
    "Firms and companies", "CSR MoU (company and implementing agency)", "Memorandum of Understanding for CSR Project",
    "Company", "Implementing Agency", [
        ("RECITALS", "the Company's CSR Policy approved by its Board on the advice of the CSR Committee (Companies Act, "
         "2013, s. 135(3), (4)); the Implementing Agency, its legal form and registration; the project and how it falls "
         "within Schedule VII [VERIFY: the item of Schedule VII]"),
        ("Project", "the project, its location (preference to the local area where the Company operates, s. 135(5)), "
         "beneficiaries, outcomes and timeline; whether it is an ongoing project spread over more than one year"),
        ("Funding and milestones", "total amount; tranches released on milestones and reports; separate bank account; "
         "no other use of the funds"),
        ("Obligations of the implementing agency", "carry out the project as approved; no payment to or benefit for the "
         "Company's directors or staff from the funds; no political or religious use; comply with every law [VERIFY: "
         "CSR Rules on what is not a CSR activity]"),
        ("Reports, audit and utilisation", "monthly or quarterly progress reports with photographs and beneficiary "
         "data; utilisation certificate for each tranche and at the end; books open to the Company's inspection and "
         "audit; impact assessment if required [VERIFY: CSR Rules]"),
        ("Unspent and misused funds", "funds unspent at the end of the year or the project, or used otherwise, returned "
         "within an agreed time; for an ongoing project, the Company's transfer to its Unspent CSR Account (s. 135(6))"),
        ("Registration and eligibility", "the Implementing Agency's registration for CSR activities and its tax "
         "registrations, kept valid throughout [VERIFY: Form CSR-1 and Income-tax Act registration]"),
        ("Branding and publicity", "use of the Company's name and logo only as approved"),
        ("Anti-corruption and safeguarding", "no bribe or kickback; safeguarding of children and vulnerable "
         "beneficiaries; conflict of interest"),
        ("Term and termination", "term; termination for breach, misuse of funds or loss of registration; return of "
         "unspent funds and assets bought with them"),
        _D, _N, _G,
        ("SCHEDULE - PROJECT, BUDGET AND MILESTONES", "activities, budget heads, milestones, tranche amounts and dates, "
         "reports due"),
    ],
    [_F("project", "Project and location", "e.g. digital classrooms in 20 government schools, Nashik district"),
     _F("budget", "Amount and tranches", "e.g. Rs 50 lakh: 40% on signing, 40% at mid-term report, 20% on completion"),
     _F("agency", "Implementing agency's registration", "e.g. section 8 company, CSR-1 no. CSR00012345")],
    ["A company that crosses the s. 135(1) thresholds must spend at least two per cent of its average net profits of the "
     "three preceding financial years under its CSR Policy, giving preference to the local area where it operates "
     "(Companies Act, 2013, s. 135(5)).",
     "Activities must be within Schedule VII to the Act (s. 135(3)(a)); check the item on India Code [VERIFY].",
     "Unspent amounts of an ongoing project go to the Company's Unspent CSR Account within thirty days of the year's end "
     "and must be spent within three financial years; other unspent amounts go to a Schedule VII fund within six months "
     "(s. 135(5), (6)).",
     "Default attracts a penalty on the company of twice the amount to be transferred or Rs one crore, whichever is less, "
     "and on each officer in default (s. 135(7)): the reporting and refund clauses protect the Company.",
     "Check the Implementing Agency's eligibility and registration under the CSR Rules [VERIFY].",
     "Stamp duty on the MoU is fixed by the State: check it."],
    ai_note="The Company funds and the Implementing Agency carries out a CSR project: the Agency is not paid a fee for "
            "services and the funds are to be used only for the project.")

franchise = _agreement(
    "Commercial (goods)", "Franchise agreement", "Franchise Agreement", "Franchisor", "Franchisee", [
        ("RECITALS", "the Franchisor's business system, brand and trade marks (registration numbers); the Franchisee's "
         "wish to run a franchised outlet"),
        ("Grant of franchise", "right to run the business under the brand and system at the approved premises, in the "
         "territory; exclusive or not"),
        ("Trade marks and licence", "the Franchisor owns the marks; use only as permitted and only during the term; "
         "permitted use counts as the Franchisor's use (Trade Marks Act, 1999, s. 48(2)); registration as registered "
         "user only if agreed (s. 49); the Franchisor alone sues for infringement"),
        ("Fees", "initial franchise fee; royalty (percentage of gross sales); marketing contribution; due dates; GST; "
         "interest on late payment"),
        ("Premises, set-up and opening", "location approval; fit-out to the Franchisor's design; opening date"),
        ("Training and support", "initial and ongoing training; operations manual; support visits"),
        ("Standards and quality control", "operations manual; product and service standards; inspections and mystery "
         "audits; licences the business needs [VERIFY: e.g. FSSAI, Shops and Establishments]"),
        ("Supplies", "approved suppliers; supplies from the Franchisor only where needed for quality; prices to "
         "customers are recommended, not imposed (Competition Act, 2002, s. 3(4))"),
        ("Reports, accounts and audit", "sales reports; point-of-sale access; the Franchisor's right to audit"),
        ("Non-compete and confidentiality", "no competing business during the term; confidentiality of the manual and "
         "know-how during and after; no restraint after the term beyond that (Indian Contract Act, 1872, s. 27) [VERIFY]"),
        ("Transfer", "no transfer of the franchise or change of control without the Franchisor's consent"),
        ("Term, renewal and termination", "term; renewal conditions; termination for breach with notice to cure; "
         "immediate termination for serious breach"),
        ("Consequences of termination", "stop using the marks and system; de-brand the premises; return the manual; "
         "pay dues; customer data"),
        FM, _D, _N, _G,
    ],
    [_F("brand", "Brand and trade mark registrations", "e.g. 'Chai Corner', TM Nos. 4123456 (cl. 43)"),
     _F("territory", "Premises and territory", "e.g. Shop 5, MG Road, Indore; exclusive within 2 km"),
     _F("fees", "Fees and royalty", "e.g. Rs 5 lakh initial fee + 6% of gross sales monthly + 2% marketing")],
    ["The franchisee uses the brand as a permitted user; that use is deemed the proprietor's use (Trade Marks Act, 1999, "
     "s. 48(2)). Registration as a registered user needs a joint application with the written agreement (s. 49).",
     "A permitted user who is not registered has no right to sue for infringement (s. 53): keep enforcement with the "
     "franchisor.",
     "Tie-in supplies, exclusive territories and resale price conditions are judged by their effect on competition; resale "
     "price maintenance is a listed vertical restraint (Competition Act, 2002, s. 3(4)): recommend prices, do not impose them.",
     "A non-compete after the term is void except as s. 27 of the Indian Contract Act, 1872 allows: protect know-how "
     "through confidentiality instead [VERIFY].",
     "A foreign franchisor brings in FEMA rules on royalty and fees, and tax deducted at source [VERIFY]."])

jv = _agreement(
    "Firms and companies", "Joint venture / collaboration agreement", "Joint Venture Agreement", "First Party",
    "Second Party", [
        ("RECITALS", "each Party's business and strengths; the opportunity; the Parties' wish to work together on these terms"),
        ("Purpose and scope", "the project or business of the joint venture; what is outside it"),
        ("Structure", "contractual joint venture, or a joint venture company or LLP to be formed (name, shareholding, "
         "and the shareholders' agreement to follow)"),
        ("Contributions", "each Party's contribution of money, assets, technology, licences, people; valuation; timing"),
        ("Management and decisions", "steering committee or board; nominees; matters needing both Parties' consent; meetings"),
        ("Profits, losses and costs", "sharing ratio; how costs are borne; accounts and audit"),
        ("Intellectual property", "each Party keeps its own background IP; licence to the joint venture; ownership of IP "
         "created in the joint venture"),
        ("Exclusivity", "no competing project in the agreed field during the joint venture [VERIFY: Competition Act, 2002, s. 3]"),
        ("Deadlock", "escalation to senior management, then mediation, then the agreed exit"),
        ("Exit and termination", "term; exit routes; buy-out price; what happens to the joint venture's assets, contracts and IP"),
        ("Approvals", "approvals needed before closing: regulatory, merger control and foreign investment as applicable "
         "[VERIFY: Competition Act thresholds; FEMA]"),
        CONF, FM, _D, _N, _G,
    ],
    [_F("purpose", "Purpose of the joint venture", "e.g. bid for and execute the Pune metro depot contract"),
     _F("contribution", "Contributions and profit share", "e.g. A: technology and 60%; B: local execution and 40%"),
     _F("structure", "Structure", "contractual / JV company / LLP")],
    ["Agreements between enterprises that cause or are likely to cause an appreciable adverse effect on competition in "
     "India are void (Competition Act, 2002, s. 3(1), (2)): keep exclusivity limited to the joint venture's field and term.",
     "If a joint venture company is formed, sign a shareholders' agreement and put the rights into its Articles "
     "(Companies Act, 2013, s. 6).",
     "Large combinations need the Competition Commission's approval before closing, and a foreign party brings in FEMA "
     "rules [VERIFY].",
     "Agree the deadlock and exit routes now: they decide what happens when the parties disagree."])

development = _agreement(
    "Property", "Development agreement (landowner and developer)", "Development Agreement", "Owner", "Developer", [
        ("RECITALS", "the Owner's title to the land (chain in brief); the Developer's business; the Parties' agreement to "
         "develop the land on these terms"),
        ("Grant of development rights", "the Owner grants the Developer the right to develop the land described in the "
         "Schedule; licence to enter; the Owner remains owner until transfers are made as agreed"),
        ("Title and documents", "the Owner's title and disclosure of defects; title documents; encumbrances cleared by "
         "the Owner (Transfer of Property Act, 1882, s. 55(1))"),
        ("Permissions and plans", "the Developer obtains plan sanction, environmental and other approvals at its cost; "
         "the Owner signs applications; time for approvals"),
        ("Consideration and sharing", "the Owner's share of the built-up area (or revenue) and its location; refundable "
         "or non-refundable deposit; allocation of units in the Schedule"),
        ("Construction and timelines", "start and completion dates; specifications; quality; extensions for force majeure; "
         "compensation for delay"),
        ("Real estate regulation", "registration of the project with the Real Estate Regulatory Authority before any "
         "advertisement, booking or sale (RERA, s. 3); written and registered agreements for sale with buyers before taking "
         "more than ten per cent (s. 13); who is responsible to buyers"),
        ("Power of attorney", "the Owner's registered power of attorney to the Developer, limited to approvals and sale of "
         "the Developer's share"),
        ("Taxes, dues and costs", "property tax and dues up to and after the handover; GST and income-tax as the law requires "
         "[VERIFY]; stamp duty and registration"),
        ("Default and termination", "Owner's default; Developer's default (no start, delay beyond the grace period, "
         "abandonment); notice and cure; consequences for approvals, construction and buyers' rights"),
        ("Indemnity", "each Party indemnifies the other for its own breach, title defects (Owner) and construction and buyer "
         "claims (Developer)"),
        ("Registration of this agreement", "this Agreement registered, as possession is given under it (Registration Act, "
         "1908, s. 17(1A); Transfer of Property Act, 1882, s. 53A)"),
        ("Governing law and jurisdiction", "laws of India; arbitration or the civil court where the land is situated, as agreed"),
        _N, _G,
        ("SCHEDULE - THE LAND AND THE ALLOCATION", "survey / khasra no., area, boundaries, village, tehsil, district; the "
         "units or area allocated to each Party"),
    ],
    [_F("land", "Land", "e.g. Survey No. 45/2, 1.2 hectares, Village Wakad, Tehsil Mulshi, Pune"),
     _F("sharing", "Owner's share and deposit", "e.g. 40% of saleable built-up area + Rs 1 crore refundable deposit"),
     _F("timeline", "Approvals and completion", "e.g. approvals in 12 months; completion in 48 months from sanction")],
    ["The project must be registered with the Real Estate Regulatory Authority before any advertisement, booking or sale "
     "(Real Estate (Regulation and Development) Act, 2016, s. 3), and no more than ten per cent of the price is taken "
     "without a written, registered agreement for sale (s. 13).",
     "Where the developer is given possession under the agreement, register it: an unregistered contract does not support "
     "part performance (Registration Act, 1908, s. 17(1A); Transfer of Property Act, 1882, s. 53A).",
     "The owner must disclose defects in the land and the title and produce the title documents (Transfer of Property Act, "
     "1882, s. 55(1)).",
     "Give the developer a separate registered power of attorney limited to approvals and the developer's share.",
     "Stamp duty on a development agreement and the power of attorney is fixed by the State, often as a conveyance: "
     "check both. Income-tax and GST on the owner's share need advice [VERIFY]."],
    ai_note="Write it to protect both sides evenly: clear timelines, default consequences and responsibility to buyers.")

DEED_FORMATS.update({"agr_csr": csr, "agr_franchise": franchise, "agr_jv": jv, "agr_development": development})
