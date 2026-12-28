"""Referral programme (pilot, before paid plans): who counts, levels, and the free months banked for the paid plan.

A referral counts ("qualified") once the person who joined through the link
- finished setting up the account, and is verified where verification applies (advocates, students),
- is not in the referrer's own team (team invites are not referrals),
- has used Nyay Apex: added a matter or a document, or come back on a later day.
Rewards are only for accounts on Nyay Apex, never for clients, consultations or briefs (BCI Rule 36), and levels are
shown only inside the app, never on the public directory. Free months are banked now and applied when paid plans start.
"""

from datetime import datetime

from sqlalchemy.orm import Session

from ..models import Case, Document, User
from . import notify

# (qualified referrals needed, level name, free months for the referrer at that level; not added up)
LEVELS = [(1, "Founding Member", 1), (3, "Supporter", 3), (5, "Champion", 6), (10, "Ambassador", 12)]
JOINER_MONTHS = 1  # the person who joins through a link


def level_for(n: int) -> tuple[str | None, int]:
    name, months = None, 0
    for need, label, m in LEVELS:
        if n >= need:
            name, months = label, m
    return name, months


def next_level(n: int) -> dict | None:
    for need, label, m in LEVELS:
        if n < need:
            return {"name": label, "needed": need, "left": need - n, "months": m}
    return None


def _used(db: Session, u: User) -> bool:
    if u.workspace_id and (db.query(Case.id).filter(Case.workspace_id == u.workspace_id).first()
                           or db.query(Document.id).filter(Document.workspace_id == u.workspace_id).first()):
        return True
    return bool(u.last_login_at and u.created_at and u.last_login_at.date() > u.created_at.date())


def status(db: Session, u: User, referrer: User | None) -> str:
    """counts | same_team | verification | setting_up | not_used | suspended"""
    if u.referral_qualified_at:
        return "counts"
    if u.suspended_at:
        return "suspended"
    if referrer and u.workspace_id and u.workspace_id == referrer.workspace_id:
        return "same_team"
    if not u.onboarded:
        return "setting_up"
    if u.verification not in ("verified", "not_required"):
        return "verification"
    return "counts" if _used(db, u) else "not_used"


def refresh(db: Session, referrer_id: int | None = None) -> int:
    """Mark referrals that now count, and tell both people. Safe to run often: only open referrals are looked at."""
    q = db.query(User).filter(User.referred_by_id.isnot(None), User.referral_qualified_at.is_(None))
    if referrer_id is not None:
        q = q.filter(User.referred_by_id == referrer_id)
    n = 0
    for u in q.all():
        ref = db.get(User, u.referred_by_id)
        if not ref or status(db, u, ref) != "counts":
            continue
        u.referral_qualified_at = datetime.utcnow()
        db.flush()
        n += 1
        total = qualified_count(db, ref.id)
        level, months = level_for(total)
        text = f"{u.name or 'Your referral'} now counts as your referral ({total} so far)."
        if any(need == total for need, _, _ in LEVELS):
            text += f" You are now a {level}: {months} free month{'s' if months > 1 else ''} banked for the paid plan."
        notify.notify(db, [ref], text, kind="account", link="/account#refer")
        notify.notify(db, [u], f"Welcome bonus: {JOINER_MONTHS} free month banked for the paid plan, for joining through "
                               f"{ref.name or 'a member'}'s link.", kind="account", link="/account#refer")
    db.commit()
    return n


def qualified_count(db: Session, user_id: int) -> int:
    return db.query(User.id).filter(User.referred_by_id == user_id, User.referral_qualified_at.isnot(None)).count()


def summary(db: Session, u: User) -> dict:
    n = qualified_count(db, u.id)
    level, months = level_for(n)
    joined_bonus = JOINER_MONTHS if (u.referred_by_id and u.referral_qualified_at) else 0
    return {"qualified": n, "level": level, "months_as_referrer": months, "months_as_joiner": joined_bonus,
            "months_total": months + joined_bonus, "next": next_level(n),
            "levels": [{"needed": need, "name": label, "months": m} for need, label, m in LEVELS],
            "joiner_months": JOINER_MONTHS}


def joined(db: Session, new_user: User) -> None:
    """Tell the referrer someone joined through their link (it counts once they set up and use the account)."""
    if not new_user.referred_by_id:
        return
    ref = db.get(User, new_user.referred_by_id)
    if ref:
        who = new_user.name or "Someone"
        notify.notify(db, [ref], f"{who} created a Nyay Apex account through your link. It counts once they finish setting up "
                                 "and start using it.", kind="account", link="/account#refer")
