"""Deeds and agreements the law shapes: a partnership deed, an agreement to sell immovable property and a gift deed.

Provisions cited were read from the library's text: Indian Partnership Act, 1932, ss. 4, 11-14, 31, 32, 40-44, 46, 48,
58, 59 and 69; Transfer of Property Act, 1882, ss. 53A, 54, 55, 122, 123 and 126; Registration Act, 1908, ss. 17 (incl.
(1A)) and 49; Specific Relief Act, 1963, ss. 10 and 16; Indian Contract Act, 1872, s. 74; Limitation Act, 1963, Schedule,
Article 54 (as in the limitation calculator). Stamp duty and registration fees differ from State to State and are not
stated here.
"""

from .formats_agreements import _D, _G, _N, _F, _agreement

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
     "by the State: check it. A contract for the sale of immovable property cannot be signed electronically "
     "(Information Technology Act, 2000, First Schedule)."],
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
