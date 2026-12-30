"""Cheque bounce kit (Negotiable Instruments Act, 1881, ss. 138 and 142): the dates from presentation to the complaint,
what is still open, and the facts for the notice and the complaint drafts.

The notice and complaint dates come from the limitation calculator (same rules, same answer). Law used, from the
Bare Acts library: s.138 provisos (a)-(c), s.139 (presumption), s.141 (companies), s.142(1)(b) and (2) (time and
place of the complaint), s.143A (interim compensation up to 20%), s.147 (compoundable), s.148 (deposit in appeal).
"""
from __future__ import annotations

from datetime import date, timedelta

from . import limitation

REASONS = {
    "insufficient": ("Funds insufficient", True),
    "exceeds": ("Exceeds arrangement", True),
    "closed": ("Account closed", True),
    "stop": ("Payment stopped by drawer", True),
    "signature": ("Signature differs / incomplete", None),
    "other": ("Other reason", None),
}


def inr(v: float) -> str:
    """Rs 2,50,000.00 - Indian grouping."""
    whole, paise = f"{v:.2f}".split(".")
    head, tail = whole[:-3], whole[-3:]
    groups = []
    while len(head) > 2:
        groups.insert(0, head[-2:])
        head = head[:-2]
    return "Rs " + ",".join(([head] if head else []) + groups + [tail]) + "." + paise


def _d(x: date | None) -> str:
    return f"{x:%d.%m.%Y}" if x else "[TO BE FILLED]"


def _status(last: date, done: date | None, today: date) -> dict:
    if done:
        late = (done - last).days
        return {"state": "late" if late > 0 else "done", "late_days": max(late, 0)}
    left = (last - today).days
    return {"state": "overdue" if left < 0 else "open", "days_left": left}


def kit(b: dict, today: date | None = None) -> dict:
    today = today or date.today()
    steps, warnings, blockers = [], [], []
    cd, pres = b.get("cheque_date"), b.get("presented_on")
    info = b.get("info_received_on") or b.get("returned_on")
    sent, served, filed = b.get("notice_sent_on"), b.get("notice_received_on"), b.get("complaint_filed_on")
    reason = REASONS.get(b.get("reason") or "", ("", None))

    if cd:
        six = limitation.add_period(cd, 6, "months")
        valid = limitation.add_period(cd, 3, "months") - timedelta(days=1)
        row = {"key": "presentation", "title": "Present the cheque to the bank", "last_date": valid.isoformat(),
               "basis": "NI Act s.138 proviso (a): within six months of its date or within its validity, whichever is earlier",
               "note": f"Statutory outer limit {six:%d.%m.%Y}; banks treat a cheque as valid for three months from its date "
                       f"(up to {valid:%d.%m.%Y}) - check the bank's endorsement."}
        row.update(_status(valid, pres, today))
        if pres and pres > six:
            blockers.append("The cheque was presented more than six months after its date: s.138 does not apply (proviso (a)).")
        elif pres and pres > valid:
            warnings.append("The cheque was presented after three months from its date; check whether it was still valid then.")
        steps.append(row)

    if info:
        r = limitation.calculate("ni138_notice", info, filing_date=sent)
        last = date.fromisoformat(r["last_date"])
        row = {"key": "notice", "title": "Send the demand notice to the drawer", "last_date": r["last_date"],
               "basis": "NI Act s.138 proviso (b): within 30 days of receiving the bank's information of dishonour",
               "note": "Demand the cheque amount within 15 days of receipt. The 30 days cannot be extended."}
        row.update(_status(last, sent, today))
        if sent and sent > last:
            blockers.append(f"The notice went out {(sent - last).days} day(s) after the 30 days: no complaint lies on this "
                            "dishonour. " + ((r.get("condonation") or {}).get("text") or ""))
        steps.append(row)

    if served:
        paid_by = served + timedelta(days=15)
        cause = paid_by + timedelta(days=1)
        steps.append({"key": "payment", "title": "Drawer's 15 days to pay", "last_date": paid_by.isoformat(),
                      "basis": "NI Act s.138 proviso (c)", "note": f"If not paid, the cause of action arises on {cause:%d.%m.%Y}.",
                      **({"state": "elapsed"} if today > paid_by else {"state": "open", "days_left": (paid_by - today).days})})
        r = limitation.calculate("ni138_complaint", served, filing_date=filed)
        last = date.fromisoformat(r["last_date"])
        row = {"key": "complaint", "title": "File the complaint", "last_date": r["last_date"],
               "basis": "NI Act s.142(1)(b): within one month of the cause of action", "earliest": cause.isoformat(),
               "note": "Not before " + f"{cause:%d.%m.%Y}" + " (a complaint filed before the cause of action arises is premature)."}
        row.update(_status(last, filed, today))
        if filed and filed < cause:
            blockers.append(f"The complaint was filed on {filed:%d.%m.%Y}, before the cause of action arose on {cause:%d.%m.%Y}.")
        if row["state"] in ("late", "overdue"):
            warnings.append("Complaint beyond one month: file with an application showing sufficient cause for the delay "
                            "(s.142(1)(b) proviso).")
        steps.append(row)
    elif sent:
        warnings.append("Enter the date the drawer received the notice (or the date it was refused / returned unclaimed) to "
                        "work out the cause of action and the complaint date.")

    if b.get("paid_within_15"):
        blockers.append("The drawer paid within 15 days of receiving the notice: no offence under s.138 (proviso (c)).")
    if reason[1] is None and reason[0]:
        warnings.append(f"Return reason '{reason[0]}': s.138 names insufficiency of funds and exceeding the arrangement; "
                        "whether this reason is covered depends on the facts - check the case law before filing.")

    place = ("Court within whose local jurisdiction the branch of the bank where the payee keeps the account is situated "
             "(s.142(2)(a)), if the cheque was deposited through an account; otherwise where the drawee bank branch of the "
             "drawer is situated (s.142(2)(b)). Magistrate of the first class / Metropolitan Magistrate (s.142(1)(c)).")
    facts = _facts(b, reason[0])
    return {"steps": steps, "warnings": warnings, "blockers": blockers, "court": place, "facts": facts,
            "notes": [
                "Presumption: the holder is presumed to have received the cheque for a debt or liability (s.139).",
                "If the drawer is a company, firm or LLP, also make the persons in charge of its business accused (s.141).",
                "Interim compensation up to 20% of the cheque amount may be sought once the accused pleads not guilty "
                "(summary / summons case) or on charge (s.143A).",
                "The offence is compoundable (s.147). In an appeal against conviction the court may order a deposit of at "
                "least 20% of the fine or compensation (s.148).",
                "Keep the original cheque, the return memo, the notice, the postal receipts and the tracking report or "
                "returned envelope: they prove each step.",
            ]}


def _facts(b: dict, reason: str) -> str:
    amt = b.get("amount")
    amount = inr(amt) if isinstance(amt, (int, float)) and amt else "Rs [TO BE FILLED]"
    lines = [
        f"Payee / complainant: {b.get('payee') or '[TO BE FILLED]'}.",
        f"Drawer / accused: {b.get('drawer') or '[TO BE FILLED]'}.",
        f"Debt or liability: {b.get('debt') or '[TO BE FILLED: how the amount became due]'}.",
        f"Cheque No. {b.get('cheque_no') or '[TO BE FILLED]'} dated {_d(b.get('cheque_date'))} for {amount}, drawn on "
        f"{b.get('bank') or '[TO BE FILLED: bank and branch]'}.",
        f"Presented on {_d(b.get('presented_on'))} through {b.get('payee_bank') or '[TO BE FILLED: payee bank and branch]'}; "
        f"returned unpaid on {_d(b.get('returned_on'))} with the reason '{reason or '[TO BE FILLED]'}'; information of "
        f"dishonour received on {_d(b.get('info_received_on') or b.get('returned_on'))}.",
    ]
    if b.get("notice_sent_on"):
        lines.append(f"Demand notice sent on {_d(b.get('notice_sent_on'))} by {b.get('notice_mode') or '[TO BE FILLED]'}; "
                     f"received / served on {_d(b.get('notice_received_on'))}. "
                     + ("Payment made within 15 days of receipt." if b.get("paid_within_15") else "No payment within 15 days."))
    return "\n".join(lines)
