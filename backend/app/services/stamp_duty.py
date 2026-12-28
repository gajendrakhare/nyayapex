"""Stamp duty for agreements: which State's Stamp Act applies, and the duty only where the official text was read.

Checked on India Code 28.12.2026. These States have their own Stamp Act record there: Maharashtra (The Maharashtra
Stamp Act), Gujarat (The Bombay Stamp Act, 1958), Karnataka (The Karnataka Stamp Act, 1957), Kerala (The Kerala Stamp
Act, 1959) and Rajasthan (The Rajasthan Stamp Act, 1998). Elsewhere the Indian Stamp Act, 1899 applies with the State's
own amendments and Schedule.

The only duty worked out here is Maharashtra's leave and licence (Schedule I, Article 36A(a)), read from the Act's text
on India Code (record updated 11.07.2026). Delhi's India Code text still shows the 1899 Schedule in annas, without the
Delhi amendments, so no Delhi rate is given; other States' Schedules on India Code are scans that cannot be read
reliably. Never add a rate here that was not read from the official text.
"""

import re

STATES = ["Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana", "Himachal Pradesh",
          "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha",
          "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
          "Andaman and Nicobar Islands", "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir",
          "Ladakh", "Lakshadweep", "Puducherry"]

# Cities that name their State when the user writes only the city.
CITIES = {"mumbai": "Maharashtra", "pune": "Maharashtra", "thane": "Maharashtra", "nagpur": "Maharashtra", "nashik": "Maharashtra",
          "navi mumbai": "Maharashtra", "new delhi": "Delhi", "gurugram": "Haryana", "gurgaon": "Haryana", "faridabad": "Haryana",
          "noida": "Uttar Pradesh", "ghaziabad": "Uttar Pradesh", "lucknow": "Uttar Pradesh", "kanpur": "Uttar Pradesh",
          "agra": "Uttar Pradesh", "bengaluru": "Karnataka", "bangalore": "Karnataka", "mysuru": "Karnataka", "chennai": "Tamil Nadu",
          "coimbatore": "Tamil Nadu", "hyderabad": "Telangana", "kolkata": "West Bengal", "ahmedabad": "Gujarat", "surat": "Gujarat",
          "vadodara": "Gujarat", "jaipur": "Rajasthan", "jodhpur": "Rajasthan", "kochi": "Kerala", "thiruvananthapuram": "Kerala",
          "bhopal": "Madhya Pradesh", "indore": "Madhya Pradesh", "jabalpur": "Madhya Pradesh", "dehradun": "Uttarakhand",
          "ludhiana": "Punjab", "amritsar": "Punjab", "mohali": "Punjab", "patna": "Bihar", "ranchi": "Jharkhand", "raipur": "Chhattisgarh",
          "bhubaneswar": "Odisha", "guwahati": "Assam", "panaji": "Goa", "margao": "Goa"}

OWN_ACTS = {
    "Maharashtra": ("The Maharashtra Stamp Act", "https://indiacode.gov.in/handle/123456789/567712"),
    "Gujarat": ("The Bombay Stamp Act, 1958 (as in force in Gujarat)", "https://indiacode.gov.in/handle/123456789/554036"),
    "Karnataka": ("The Karnataka Stamp Act, 1957", ""),
    "Kerala": ("The Kerala Stamp Act, 1959", "https://indiacode.gov.in/handle/123456789/565431"),
    "Rajasthan": ("The Rajasthan Stamp Act, 1998", ""),
}

MH_36A = ("36A. LEAVE AND LICENCE AGREEMENT— (a) Where the leave and licence agreement purports to be for a term not exceeding "
          "sixty months with or without renewal clause: 0.25 per cent. of the total sum of,— (i) the licence fees or rent payable "
          "under the agreement; plus (ii) the amount of non-refundable deposit or money advanced or to be advanced or premium, by "
          "whatever name called; plus (iii) the interest calculated at the rate of 10 per cent. per annum on the refundable "
          "security deposit or money advanced or to be advanced, by whatever name called. (b) where such leave and licence "
          "agreement purports to be for a period exceeding sixty months with or without renewal clause: Same duty as is leviable "
          "on lease under clause (ii), (iii) or (iv), as the case may be, of article 36.")
MH_SOURCE = "The Maharashtra Stamp Act, Schedule I, Article 36A (India Code record updated 11.07.2026)"


def state_of(place: str | None) -> str | None:
    """The State or UT named in a place of signing ('Pune, Maharashtra', 'Bengaluru', 'NCT of Delhi')."""
    p = (place or "").lower()
    if not p.strip():
        return None
    for s in sorted(STATES, key=len, reverse=True):
        if re.search(rf"\b{re.escape(s.lower())}\b", p):
            return s
    return next((st for c, st in CITIES.items() if re.search(rf"\b{re.escape(c)}\b", p)), None)


def act_for(state: str) -> dict:
    if state in OWN_ACTS:
        name, url = OWN_ACTS[state]
        return {"state": state, "act": name, "url": url, "own_act": True}
    if state == "Jammu and Kashmir" or state == "Ladakh":
        return {"state": state, "act": "Check which Stamp Act applies after the Jammu and Kashmir Reorganisation Act, 2019 [VERIFY]",
                "url": "", "own_act": False}
    return {"state": state, "act": f"The Indian Stamp Act, 1899, with {state}'s amendments and Schedule", "url": "", "own_act": False}


def guide(place: str | None) -> dict | None:
    st = state_of(place)
    if not st:
        return None
    out = act_for(st)
    out["note"] = ("Pay the duty before or at signing (e-stamp where the State has it). An instrument not duly stamped cannot "
                   "be admitted in evidence or acted upon until the duty and the penalty are paid (Indian Stamp Act, 1899, s. 35, "
                   "or the State's own Act). Nyay Apex does not give this State's rates yet: check the current Schedule and the "
                   "State's registration department.")
    if st == "Maharashtra":
        out["note"] = out["note"].replace("Nyay Apex does not give this State's rates yet", "Only the leave and licence duty below is worked out")
        out["calculator"] = "mh_leave_licence"
    return out


def mh_leave_licence(months: int, monthly_fee: float, refundable_deposit: float = 0, non_refundable: float = 0) -> dict:
    """Article 36A(a): 0.25 per cent of licence fees + non-refundable deposit + 10% a year interest on the refundable deposit."""
    if not 1 <= months <= 60:
        raise ValueError("Article 36A(a) covers a term of up to sixty months; a longer term pays duty as a lease under Article 36.")
    fees = monthly_fee * months
    interest = refundable_deposit * 0.10 * months / 12
    base = fees + non_refundable + interest
    return {"months": months, "licence_fees": round(fees, 2), "non_refundable": round(non_refundable, 2),
            "interest_on_deposit": round(interest, 2), "total": round(base, 2), "duty": round(base * 0.0025, 2),
            "source": MH_SOURCE, "text": MH_36A,
            "notes": ["Interest on the refundable deposit is worked out at 10 per cent a year for the term of the agreement.",
                      "Any rounding, minimum duty, registration fee and other charges are not included: check them with the "
                      "Department of Registration and Stamps, Maharashtra, before paying."]}


# Maharashtra Stamp Act, Schedule I, Article 5(h), as on India Code (record updated 11.07.2026; (B) as amended by Mah. 9 of 2025).
MH_5H = {
    "A_iii": ("Article 5(h)(A)(iii)", "specific performance by any person or a group of persons where the value of contract "
              "exceed rupees 1,00,000 — (a) if the amount agreed does not exceed rupees ten lakhs: 0.25 per cent. of the amount "
              "agreed in the contract subject to minimum of rupees 100; (b) in any other case: 0.5 per cent. of the amount "
              "agreed in the contract.", 0.0025, 0.005),
    "A_iv": ("Article 5(h)(A)(iv)", "creation of any obligation, right or interest and having monetary value, but not covered "
             "under any other article — (a) if the amount agreed does not exceed rupees ten lakhs: 0.1 per cent. of the amount "
             "agreed in the contract subject to minimum of rupees 100; (b) in any other case: 0.2 per cent. of the amount "
             "agreed in the contract.", 0.001, 0.002),
    "A_v": ("Article 5(h)(A)(v)", "assignment of copyright under the Copyright Act, 1957 — (a) if the amount agreed does not "
            "exceed rupees ten lakhs: 0.25 per cent. of the amount agreed in the contract subject to minimum of rupees 100; "
            "(b) in any other case: 0.5 per cent. of the amount agreed in the contract.", 0.0025, 0.005),
}
MH_5HB = ("Article 5(h)(B)", "If not otherwise provided for: Five hundred rupees.")
MH_5_SOURCE = "The Maharashtra Stamp Act, Schedule I, Article 5(h) (India Code record updated 11.07.2026)"


def mh_article5(sub: str, amount: float) -> dict:
    if sub not in MH_5H:
        raise ValueError("Unknown sub-clause")
    if amount <= 0:
        raise ValueError("Enter the amount agreed in the contract.")
    if sub == "A_iii" and amount <= 100000:
        raise ValueError("Sub-clause (A)(iii) applies only where the value of the contract exceeds Rs 1,00,000.")
    art, text, low, high = MH_5H[sub]
    small = amount <= 1000000
    duty = max(100.0, amount * low) if small else amount * high
    return {"article": art, "text": text, "amount": amount, "rate": f"{(low if small else high) * 100:g} per cent"
            + (" (minimum Rs 100)" if small else ""), "duty": round(duty, 2), "source": MH_5_SOURCE,
            "notes": ["Which sub-clause applies depends on what the instrument does: confirm it before paying [VERIFY].",
                      "Rounding, registration fee and other charges are not included."]}


def suggest(template: str, place: str | None) -> dict | None:
    """Stamp duty for an agreement: the State's Act, and for Maharashtra the Article that is likely to apply."""
    g = guide(place)
    if not g:
        return None
    g["options"] = []
    if g["state"] != "Maharashtra":
        return g
    if template == "agr_leave_licence":
        g["options"].append({"key": "36A", "article": "Article 36A", "text": MH_36A, "calc": "leave_licence"})
    elif template == "agr_ip_assignment":
        g["options"].append({"key": "A_v", "article": MH_5H["A_v"][0], "text": MH_5H["A_v"][1], "calc": "amount"})
    else:
        if template not in ("agr_nda_mutual", "agr_nda_oneway"):
            g["options"].append({"key": "A_iv", "article": MH_5H["A_iv"][0], "text": MH_5H["A_iv"][1], "calc": "amount",
                                 "when": "where the agreement fixes an amount (fees, price, contract value)"})
        g["options"].append({"key": "B", "article": MH_5HB[0], "text": MH_5HB[1], "duty": 500.0,
                             "when": "where no amount is agreed and no other Article applies"})
        if template in ("agr_services", "agr_consultancy", "agr_software", "agr_supply", "agr_distribution"):
            g["options"].append({"key": "A_iii", "article": MH_5H["A_iii"][0], "text": MH_5H["A_iii"][1], "calc": "amount",
                                 "when": "if it is a contract for specific performance worth more than Rs 1,00,000"})
    g["note"] = ("Pay the duty before or at signing (e-SBTR or franking). An instrument not duly stamped cannot be admitted in "
                 "evidence or acted upon until the duty and penalty are paid. The Article below is a suggestion from the text "
                 "of Schedule I: confirm which one fits the instrument [VERIFY].")
    g["calculator"] = "mh"
    return g
