"""How an agreement is executed in India: stamp, signature (wet ink or electronic), witnesses and registration.

Every rule below is taken from the text of the Act as held in the Nyay Apex library or the official India Code record:
- Information Technology Act, 2000, s. 1(4) and the First Schedule (India Code copy, as amended by S.O. 4720(E) dated
  26.09.2022, which omitted entry 5 on contracts for sale or conveyance of immovable property);
- Registration Act, 1908, ss. 17, 18, 23, 49; Transfer of Property Act, 1882, ss. 53A, 54, 107, 123;
- Indian Stamp Act, 1899, s. 35 (an instrument not duly stamped is not admitted in evidence).
Points that depend on a State rule or practice are marked [VERIFY].
"""
from . import stamp_duty

IT_SCHEDULE = ("Information Technology Act, 2000, s. 1(4) and First Schedule (as amended by S.O. 4720(E), 26.09.2022)")

ESIGN_OK = {"ok": True,
            "text": "Electronic signature (Aadhaar eSign or a digital signature certificate) is valid for this agreement: "
                    "the IT Act recognises electronic signatures (s. 5) and contracts made electronically (s. 10A), and "
                    "this kind of document is not in the First Schedule.",
            "law": "Information Technology Act, 2000, ss. 3A, 5, 10A"}

ESIGN_POA = {"ok": False,
             "text": "A power of attorney cannot be signed electronically: it is entry 2 of the First Schedule to the IT Act "
                     "(the only exception is a power of attorney in favour of an entity regulated by RBI, NHB, SEBI, IRDAI "
                     "or PFRDA). Sign it by hand on stamp paper.",
             "law": IT_SCHEDULE}

ESIGN_NOTE = {"ok": None,
              "text": "The agreement itself may be signed electronically, but a promissory note may not: a negotiable "
                      "instrument other than a cheque is entry 1 of the First Schedule to the IT Act (unless issued to or "
                      "endorsed by an entity regulated by RBI, NHB, SEBI, IRDAI or PFRDA). Sign the promissory note by hand.",
              "law": IT_SCHEDULE}

ESIGN_REG = {"ok": None,
             "text": "Electronic signature is permitted under the IT Act (entry 5 of the First Schedule, on contracts for "
                     "sale of immovable property, was omitted on 26.09.2022). But a document that must be registered is "
                     "presented and admitted before the Sub-Registrar, so the parties normally sign it in ink at the "
                     "registration office, unless the State runs online registration for this kind of document [VERIFY].",
             "law": IT_SCHEDULE + "; Registration Act, 1908, ss. 32, 34"}

NOT_NEEDED = {"need": "no", "text": "Registration is not required. Stamp it correctly and keep the signed original.",
              "law": "Registration Act, 1908, s. 17 (not in the list of compulsorily registrable documents)"}

REG = {
    "agr_gift": {"need": "yes",
                 "text": "Compulsory. A gift of immovable property can be made only by a registered deed, signed by the "
                         "donor and attested by at least two witnesses. A gift of movable property may be made by a "
                         "registered deed or by delivery.",
                 "law": "Transfer of Property Act, 1882, s. 123; Registration Act, 1908, s. 17(1)(a)"},
    "agr_sale": {"need": "advised",
                 "text": "An agreement to sell does not itself transfer the property (the sale deed does, and that must be "
                         "registered). Register this agreement if the Purchaser is to get possession now: an unregistered "
                         "agreement gives no protection of part performance under s. 53A. Many States also charge stamp "
                         "duty on an agreement to sell as on a conveyance when possession is given [VERIFY].",
                 "law": "Registration Act, 1908, s. 17(1A); Transfer of Property Act, 1882, ss. 53A, 54"},
    "agr_rent": {"need": "depends",
                 "text": "Compulsory if the lease is from year to year, for more than one year, or reserves a yearly rent. "
                         "A lease of eleven months or less with monthly rent need not be registered (outside Maharashtra). "
                         "An unregistered lease that had to be registered cannot be used as evidence of the lease.",
                 "law": "Transfer of Property Act, 1882, s. 107; Registration Act, 1908, ss. 17(1)(d), 49"},
    "agr_leave_licence": {"need": "depends",
                          "text": "A licence creates no interest in the property, so the Registration Act does not require "
                                  "it to be registered, except where State law does. In Maharashtra every leave and "
                                  "licence agreement must be in writing and registered.",
                          "law": "Registration Act, 1908, s. 17; Maharashtra Rent Control Act, 1999, s. 55"},
    "agr_development": {"need": "yes",
                        "text": "Register it. A development agreement that gives the Developer rights in the land, or "
                                "possession in part performance, creates an interest in immovable property worth Rs 100 or "
                                "more. Stamp duty on development agreements is set by each State [VERIFY].",
                        "law": "Registration Act, 1908, ss. 17(1)(b), 17(1A); Transfer of Property Act, 1882, s. 53A"},
    "agr_settlement": {"need": "depends",
                       "text": "Not required for a settlement of money claims. Compulsory if the settlement itself creates, "
                               "transfers or gives up a right in immovable property worth Rs 100 or more. Where the "
                               "settlement is filed in court, the compromise decree is the document that counts.",
                       "law": "Registration Act, 1908, ss. 17(1)(b), 17(2)(vi)"},
    "agr_loan": {"need": "depends",
                 "text": "Not required for an unsecured loan. If the loan is secured by a mortgage of immovable property, "
                         "the mortgage deed must be registered and attested by two witnesses (a mortgage by deposit of "
                 "title deeds excepted).",
                 "law": "Registration Act, 1908, s. 17(1)(b); Transfer of Property Act, 1882, s. 59"},
    "agr_poa_special": {"need": "depends",
                        "text": "The Registration Act does not require a power of attorney to be registered. If the agent "
                                "is to present documents for registration, the power must be executed before and "
                                "authenticated by the Sub-Registrar. Some States require a power of attorney to sell "
                                "immovable property to be registered [VERIFY].",
                        "law": "Registration Act, 1908, ss. 32, 33"},
    "agr_partnership": {"need": "optional",
                        "text": "The deed need not be registered under the Registration Act (unless it brings immovable "
                                "property into the firm). Register the firm with the Registrar of Firms: an unregistered "
                                "firm cannot sue third parties or partners to enforce a contract.",
                        "law": "Indian Partnership Act, 1932, ss. 58, 69"},
    "agr_llp": {"need": "file",
                "text": "File the LLP agreement, and every later change, with the Registrar of Companies (Form 3 on the "
                        "MCA portal, within 30 days of incorporation or of the change [VERIFY]).",
                "law": "Limited Liability Partnership Act, 2008, s. 23(2)"},
}
REG["agr_poa_general"] = REG["agr_poa_special"]

WITNESS = {
    "agr_gift": "At least two attesting witnesses are required by law (s. 123, Transfer of Property Act).",
}
DEFAULT_WITNESS = "Two witnesses are not required by law for this agreement, but have two sign with names and addresses: they prove execution if it is disputed."


def esign_for(fid: str) -> dict:
    if fid in ("agr_poa_special", "agr_poa_general"):
        return ESIGN_POA
    if fid == "agr_loan":
        return ESIGN_NOTE
    reg = REG.get(fid)
    if reg and reg["need"] in ("yes", "advised", "depends") and fid not in ("agr_settlement",):
        return ESIGN_REG
    return ESIGN_OK


def plan(fid: str, place: str = "") -> dict:
    """Stamp, signature, witnesses and registration for one agreement format, in the order they are done."""
    state = stamp_duty.state_of(place)
    reg = dict(REG.get(fid, NOT_NEEDED))
    if fid == "agr_leave_licence" and state == "Maharashtra":
        reg["need"] = "yes"
        reg["text"] = ("Compulsory in Maharashtra: every leave and licence agreement must be in writing and registered, "
                       "and getting it registered is the licensor's duty; without a registered agreement the licensee's "
                       "version of the terms prevails unless proved otherwise (s. 55(1), (2)). "
                       "Maharashtra's registration department offers online registration of leave and licence agreements "
                       "with Aadhaar authentication [VERIFY].")
        reg["law"] = "Maharashtra Rent Control Act, 1999, s. 55; Registration Act, 1908, s. 17"
    if fid == "agr_rent" and state == "Maharashtra":
        reg["text"] += " In Maharashtra, tenancy agreements must also be registered under s. 55 of the Maharashtra Rent Control Act, 1999."
        reg["need"] = "yes"
    esign = esign_for(fid)
    steps = ["Fill every blank and settle the draft with the other side; check the legality report above."]
    steps.append("Pay the stamp duty before or at signing: buy e-stamp paper or the State's e-stamp/e-challan "
                 "(e-SBTR/GRAS in Maharashtra), or have it franked. Print the agreement on it, or attach the e-stamp "
                 "certificate as the first page. An unstamped agreement cannot be used as evidence until duty and penalty "
                 "are paid (Indian Stamp Act, 1899, s. 35, or the State's own Act).")
    if esign["ok"] is False:
        steps.append("Sign by hand on every page, with the date and place; the agent signs the acceptance if the format has one.")
    elif esign["ok"] is True:
        steps.append("Sign on every page by hand, or by Aadhaar eSign / DSC through any licensed eSign service. "
                     "Each party keeps a signed original or the signed PDF.")
    else:
        steps.append("Sign on every page; see the signature note for what can be signed electronically.")
    steps.append(WITNESS.get(fid, DEFAULT_WITNESS))
    if reg["need"] in ("yes", "advised", "depends"):
        steps.append("Where registration is required, present the document at the Sub-Registrar's office within four "
                     "months of signing, with all executants (or their authorised agents), two witnesses, identity proof and "
                     "the registration fee. A late document can be accepted only with a fine, and only up to four more "
                     "months (Registration Act, 1908, ss. 23, 25, 34).")
    elif reg["need"] == "file":
        steps.append("File it with the Registrar within the time allowed (see registration below).")
    steps.append("Add the end date, renewal and notice dates under Key dates, so Nyay Apex reminds you in time.")
    return {"state": state, "esign": esign, "registration": reg, "steps": steps,
            "note": "Practice guidance from the text of the Acts, not legal advice. State rules and portals change: check "
                    "the [VERIFY] points with the State's registration department."}
