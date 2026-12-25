"""Which drafting format goes with which limitation period and court fee.

Only clear one-to-one matches are listed: a link is shown to the advocate as "Draft this", so a format that
only roughly fits is left out. Each format is (format id, forum it is listed under in the Drafting Assistant).
"""

D, H, S, T = "DISTRICT", "HC", "SC", "TRIBUNAL"

LIMITATION_DRAFTS: dict[str, list[tuple[str, str]]] = {
    "slp_judgment": [("slp_civil", S), ("slp_criminal", S)],
    "slp_certificate_refused": [("slp_civil", S), ("slp_criminal", S)],
    "slp_death": [("slp_criminal", S)],
    "civil_appeal_certificate": [("civil_appeal", S)],
    "review": [("review", S)],
    "writ_32": [("writ_32", S)],
    "hc_appeal": [("first_appeal_96", H), ("second_appeal_100", H), ("appeal_order_o43", H)],
    "hc_civil_revision": [("civil_revision_115", H)],
    "hc_writ": [("writ_226", H)],
    "dc_appeal": [("first_appeal_96", D), ("appeal_order_o43", D)],
    "set_aside_ex_parte": [("set_aside_exparte_o9r13", D)],
    "substitute_lr": [("substitution_o22", D), ("substitution_o22", H)],
    "set_aside_abatement": [("substitution_o22", D), ("substitution_o22", H)],
    "hc_intra_court": [("hc_lpa", H)],
    "hc_review": [("review_o47", H), ("review_o47", D)],
    "crim_leave_complainant": [("leave_acquittal_419", H)],
    "crim_leave_public_servant": [("leave_acquittal_419", H)],
    "execution": [("execution", D)],
    "suit_money_lent": [("plaint", D)],
    "suit_specific_performance": [("plaint", D)],
    "suit_declaration": [("plaint", D)],
    "suit_possession_title": [("plaint", D)],
    "suit_possession_dispossessed": [("plaint", D)],
    "suit_residuary": [("plaint", D)],
    "crim_appeal_hc": [("crl_appeal_415", H)],
    "crim_appeal_sessions": [("crl_appeal_415", D)],
    "crim_revision": [("crl_revision", D), ("crl_revision", H)],
    "cognizance_fine": [("complaint_223", D)],
    "cognizance_1y": [("complaint_223", D)],
    "cognizance_3y": [("complaint_223", D)],
    "ni138_notice": [("ni138_demand_notice", D)],
    "ni138_complaint": [("ni_138", D)],
    "arb_34": [("arb_34", D), ("arb_34", H)],
    "arb_11": [("arb_11", H)],
    "arb_9_commence": [("arb_21_notice", D)],  # the arbitration commences on the s. 21 notice
    "arb_pleadings": [("arb_claim", T), ("arb_defence", T)],
    "arb_award": [("arb_29a", D), ("arb_29a", H)],  # extension of the mandate when the award is not made in time
    "arb_37_hc": [("arb_37", H)],
    "arb_36": [("arb_36", D), ("arb_36", H)],
    "pims": [("med_12a", D)],
    "consumer_complaint": [("consumer_complaint", T)],
    "consumer_appeal_state": [("consumer_appeal_41", T)],
    "consumer_appeal_national": [("consumer_appeal_51", T)],
    "ibc_nclat": [("nclat_ibc_61", T)],
    "companies_nclat": [("nclat_421", T)],
    "sarfaesi_drt": [("sarfaesi_17", T)],
    "sarfaesi_drat": [("drat_sarfaesi_18", T)],
    "rdb_drat": [("drat_20", T)],
    "ngt_appeal": [("ngt_appeal_16", T)],
    "ngt_application": [("ngt_application", T)],
    "cat": [("cat_oa", T)],
    "rera_appeal": [("reat_44", T)],
    "aptel": [("aptel_111", T)],
    "itat_2025": [("itat_appeal", T)],  # the format is under the 2025 Act, so not linked to the 1961 entry
    "cestat_customs": [("cestat_customs", T)],
    "gstat": [("gstat_112", T)],
    "sat": [("sat_15t", T)],
    "mact": [("mact_166", T)],
    "aft_oa": [("aft_oa", T)],
    "tdsat_appeal": [("tdsat_appeal", T)],
    "rct_accident": [("rct_claim", T)],
    "rct_goods": [("rct_claim", T)],
    "rct_refund": [("rct_claim", T)],
}

FEE_DRAFTS: dict[str, list[tuple[str, str]]] = {
    "consumer_complaint": [("consumer_complaint", T)],
    "drt_oa": [("drt_oa", T)],
    "drat_appeal": [("drat_20", T)],
    "sarfaesi_borrower": [("sarfaesi_17", T)],
    "sarfaesi_other": [("sarfaesi_17", T)],
    "sarfaesi_appeal_borrower": [("drat_sarfaesi_18", T)],
    "sarfaesi_appeal_other": [("drat_sarfaesi_18", T)],
    "ibc_7": [("ibc_7", T)],
    "ibc_9": [("ibc_9", T)],
    "nclt_241": [("nclt_241", T)],
    "nclat_421": [("nclat_421", T)],
    "gj_plaint": [("plaint", D)],
    "gj_possession_s6": [("plaint", D)],
    "hr_plaint": [("plaint", D)],
    "mh_plaint": [("plaint", D)],
    "mh_possession_s6": [("plaint", D)],
    "mh_arbitral_award": [("arb_34", D)],
    "ka_plaint": [("plaint", D)],
    "rj_plaint": [("plaint", D)],
    "kl_plaint": [("plaint", D)],
    "kl_compensation": [("plaint", D)],
    "goa_plaint": [("plaint", D)],
    "goa_possession_s6": [("plaint", D)],
    "ngt_no_comp": [("ngt_application", T), ("ngt_appeal_16", T)],
    "ngt_comp": [("ngt_application", T)],
    "cat_oa": [("cat_oa", T)],
    "itat_2025": [("itat_appeal", T)],
    "cestat_customs": [("cestat_customs", T)],
}


PREDEPOSIT_DRAFTS: dict[str, list[tuple[str, str]]] = {
    "gst_112": [("gstat_112", T)],
    "gst_penalty_112": [("gstat_112", T)],
    "cus_129a_a": [("cestat_customs", T)],
    "cus_129a_b": [("cestat_customs", T)],
    "sarfaesi_18": [("drat_sarfaesi_18", T)],
    "rdb_21": [("drat_20", T)],
    "con_41": [("consumer_appeal_41", T)],
    "con_51": [("consumer_appeal_51", T)],
    "rera_43": [("reat_44", T)],
    "msmed_19": [("arb_34", D), ("arb_34", H)],
    "ni_148": [("crl_appeal_415", D)],
}


def drafts(table: dict, key: str, formats: dict[tuple[str, str], dict]) -> list[dict]:
    """The formats for one calculator entry, keeping only those the Drafting Assistant lists."""
    out = []
    for fid, court in table.get(key, []):
        t = formats.get((fid, court))
        if t:
            out.append({"id": fid, "court": court, "tribunal": t.get("tribunal"), "label": t["label"]})
    return out


def calculators_for(fid: str, court: str) -> tuple[list[str], list[str]]:
    """Limitation and court fee entries that point to one format, for links back from the Drafting Assistant."""
    def back(table):
        return [k for k, v in table.items() if (fid, court) in v]
    return back(LIMITATION_DRAFTS), back(FEE_DRAFTS)
