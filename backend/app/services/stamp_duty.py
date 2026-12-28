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
