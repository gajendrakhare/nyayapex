"""Control panel (/control): platform-wide numbers and account management, for platform admins only.

Read-mostly. The only writes are suspending / restoring an account and the advocate verification decision (which
reuses the rule in auth.py). No AI is called from here.
"""

import shutil
from datetime import date, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func, or_, text
from sqlalchemy.orm import Session

from ..config import settings
from ..db import IS_PG, get_db
from ..models import (AdvocateProfile, AIIncident, Case, Consultation, Document, Enquiry, JobRun, Statute, StatuteSection,
                      UsageLog, User, Workspace)
from ..services import referrals
from .auth import _is_platform_admin, platform_admin

router = APIRouter(prefix="/api/control", tags=["control"])


def _day(col):
    return func.date(col)


def _series(rows, days: int) -> list[dict]:
    """[(date, value, count)] -> one point per day for the last `days` days, zero-filled."""
    have = {str(d): (float(v or 0), int(c or 0)) for d, v, c in rows}
    start = date.today() - timedelta(days=days - 1)
    out = []
    for i in range(days):
        d = str(start + timedelta(days=i))
        v, c = have.get(d, (0.0, 0))
        out.append({"day": d, "value": round(v, 4), "count": c})
    return out


@router.get("/overview")
def overview(_: User = Depends(platform_admin), db: Session = Depends(get_db)):
    now = datetime.utcnow()
    d1, d7, d30 = now - timedelta(days=1), now - timedelta(days=7), now - timedelta(days=30)
    cnt = lambda q: q.scalar() or 0

    users = {
        "total": cnt(db.query(func.count(User.id))),
        "new_24h": cnt(db.query(func.count(User.id)).filter(User.created_at >= d1)),
        "new_7d": cnt(db.query(func.count(User.id)).filter(User.created_at >= d7)),
        "new_30d": cnt(db.query(func.count(User.id)).filter(User.created_at >= d30)),
        "active_7d": cnt(db.query(func.count(User.id)).filter(User.last_login_at >= d7)),
        "active_30d": cnt(db.query(func.count(User.id)).filter(User.last_login_at >= d30)),
        "not_onboarded": cnt(db.query(func.count(User.id)).filter(User.onboarded.is_(False))),
        "pending_verification": cnt(db.query(func.count(User.id)).filter(User.verification == "pending")),
        "suspended": cnt(db.query(func.count(User.id)).filter(User.suspended_at.isnot(None))),
    }
    by_type = dict(db.query(Workspace.type, func.count(Workspace.id)).group_by(Workspace.type).all())

    def spend(since):
        c, n = db.query(func.coalesce(func.sum(UsageLog.cost_usd), 0), func.count(UsageLog.id)) \
            .filter(UsageLog.created_at >= since).one()
        return {"usd": round(float(c), 2), "calls": int(n)}
    total_c, total_n, cached = db.query(func.coalesce(func.sum(UsageLog.cost_usd), 0), func.count(UsageLog.id),
                                        func.coalesce(func.sum(UsageLog.cached_locally), 0)).one()
    ai = {"today": spend(datetime.combine(date.today(), datetime.min.time())), "d7": spend(d7), "d30": spend(d30),
          "all": {"usd": round(float(total_c), 2), "calls": int(total_n)}, "cache_hits": int(cached)}

    by_feature = [{"name": f, "usd": round(float(c), 2), "calls": int(n)} for f, c, n in
                  db.query(UsageLog.feature, func.sum(UsageLog.cost_usd), func.count(UsageLog.id))
                  .filter(UsageLog.created_at >= d30).group_by(UsageLog.feature).order_by(func.sum(UsageLog.cost_usd).desc()).all()]
    by_model = [{"name": m, "usd": round(float(c), 2), "calls": int(n)} for m, c, n in
                db.query(UsageLog.model, func.sum(UsageLog.cost_usd), func.count(UsageLog.id))
                .filter(UsageLog.created_at >= d30).group_by(UsageLog.model).order_by(func.sum(UsageLog.cost_usd).desc()).all()]
    top_ws = [{"id": w, "name": name or f"Workspace {w}", "type": t, "usd": round(float(c), 2), "calls": int(n)} for w, name, t, c, n in
              db.query(UsageLog.workspace_id, Workspace.name, Workspace.type, func.sum(UsageLog.cost_usd), func.count(UsageLog.id))
              .outerjoin(Workspace, Workspace.id == UsageLog.workspace_id).filter(UsageLog.created_at >= d30)
              .group_by(UsageLog.workspace_id, Workspace.name, Workspace.type).order_by(func.sum(UsageLog.cost_usd).desc()).limit(8).all()]

    spend_series = _series(db.query(_day(UsageLog.created_at), func.sum(UsageLog.cost_usd), func.count(UsageLog.id))
                           .filter(UsageLog.created_at >= now - timedelta(days=31)).group_by(_day(UsageLog.created_at)).all(), 30)
    signup_series = _series(db.query(_day(User.created_at), func.count(User.id), func.count(User.id))
                            .filter(User.created_at >= now - timedelta(days=31)).group_by(_day(User.created_at)).all(), 30)

    content = {
        "judgments": cnt(db.query(func.count(Document.id)).filter(Document.kind == "judgment")),
        "records": cnt(db.query(func.count(Document.id)).filter(Document.kind != "judgment")),
        "docs_failed": cnt(db.query(func.count(Document.id)).filter(Document.status == "failed")),
        "docs_queued": cnt(db.query(func.count(Document.id)).filter(Document.status.in_(("queued", "processing")))),
        "statutes": cnt(db.query(func.count(Statute.id))),
        "provisions": cnt(db.query(func.count(StatuteSection.id))),
        "matters": cnt(db.query(func.count(Case.id))),
        "matters_by_court": {k or "SC": v for k, v in db.query(Case.court_level, func.count(Case.id)).group_by(Case.court_level).all()},
        "consultations": cnt(db.query(func.count(Consultation.id))),
        "profiles_published": cnt(db.query(func.count(AdvocateProfile.id)).filter(AdvocateProfile.published.is_(True))),
    }
    inbox = {
        "incidents_open": cnt(db.query(func.count(AIIncident.id)).filter(AIIncident.status == "open")),
        "enquiries_new": cnt(db.query(func.count(Enquiry.id)).filter(Enquiry.status == "new")),
        "verifications": users["pending_verification"],
    }
    recent = [{"id": u.id, "name": u.name, "email": u.email, "phone": u.phone, "created_at": u.created_at,
               "type": u.workspace.type if u.workspace else None, "onboarded": u.onboarded}
              for u in db.query(User).order_by(User.id.desc()).limit(8)]
    return {"users": users, "workspaces_by_type": by_type, "ai": ai, "ai_by_feature": by_feature, "ai_by_model": by_model,
            "top_workspaces": top_ws, "spend_series": spend_series, "signup_series": signup_series, "content": content,
            "inbox": inbox, "recent_users": recent, "generated_at": now}


@router.get("/users")
def users(q: str = "", type: str = "", status: str = "", page: int = 1,
          _: User = Depends(platform_admin), db: Session = Depends(get_db)):
    page = max(1, page)
    qry = db.query(User).outerjoin(Workspace, Workspace.id == User.workspace_id)
    if q.strip():
        like = f"%{q.strip().lower()}%"
        qry = qry.filter(or_(func.lower(User.name).like(like), func.lower(User.email).like(like), User.phone.like(like),
                             func.lower(Workspace.name).like(like)))
    if type:
        qry = qry.filter(Workspace.type == type) if type != "none" else qry.filter(User.workspace_id.is_(None))
    if status == "pending":
        qry = qry.filter(User.verification == "pending")
    elif status == "suspended":
        qry = qry.filter(User.suspended_at.isnot(None))
    elif status == "not_onboarded":
        qry = qry.filter(User.onboarded.is_(False))
    elif status == "active_7d":
        qry = qry.filter(User.last_login_at >= datetime.utcnow() - timedelta(days=7))
    elif status == "referred":
        qry = qry.filter(User.referred_by_id.isnot(None))
    total = qry.count()
    rows = qry.order_by(User.id.desc()).offset((page - 1) * 50).limit(50).all()
    ws_ids = {u.workspace_id for u in rows if u.workspace_id}
    cost = dict(db.query(UsageLog.workspace_id, func.sum(UsageLog.cost_usd)).filter(
        UsageLog.workspace_id.in_(ws_ids), UsageLog.created_at >= datetime.utcnow() - timedelta(days=30))
        .group_by(UsageLog.workspace_id).all()) if ws_ids else {}
    ref_ids = {u.referred_by_id for u in rows if u.referred_by_id}
    referrers = dict(db.query(User.id, User.name).filter(User.id.in_(ref_ids)).all()) if ref_ids else {}
    return {"total": total, "page": page, "pages": max(1, -(-total // 50)), "users": [{
        "id": u.id, "name": u.name, "email": u.email, "phone": u.phone, "role": u.role, "kind": u.kind,
        "workspace": {"id": u.workspace.id, "name": u.workspace.name, "type": u.workspace.type} if u.workspace else None,
        "verification": u.verification, "onboarded": u.onboarded, "created_at": u.created_at, "last_login_at": u.last_login_at,
        "suspended": bool(u.suspended_at), "is_admin": _is_platform_admin(u),
        "referred_by": {"id": u.referred_by_id, "name": referrers.get(u.referred_by_id) or f"User #{u.referred_by_id}"}
        if u.referred_by_id else None,
        "ws_cost_30d": round(float(cost.get(u.workspace_id) or 0), 2)} for u in rows]}


@router.get("/users/{user_id}")
def user_detail(user_id: int, _: User = Depends(platform_admin), db: Session = Depends(get_db)):
    u = db.get(User, user_id)
    if not u:
        raise HTTPException(404, "User not found")
    ws = u.workspace
    out = {"id": u.id, "name": u.name, "email": u.email, "phone": u.phone, "role": u.role, "kind": u.kind,
           "verification": u.verification, "profile": u.profile or {}, "onboarded": u.onboarded, "created_at": u.created_at,
           "last_login_at": u.last_login_at, "suspended_at": u.suspended_at, "is_admin": _is_platform_admin(u),
           "has_password": bool(u.password_hash), "workspace": None}
    ref = db.get(User, u.referred_by_id) if u.referred_by_id else None
    out["referred_by"] = {"id": ref.id, "name": ref.name, "email": ref.email, "phone": ref.phone} if ref else None
    out["referrals"] = [{"id": r.id, "name": r.name, "email": r.email, "phone": r.phone, "created_at": r.created_at,
                         "status": referrals.status(db, r, u)}
                        for r in db.query(User).filter(User.referred_by_id == u.id).order_by(User.id.desc()).all()]
    out["programme"] = referrals.summary(db, u)
    if ws:
        out["workspace"] = {
            "id": ws.id, "name": ws.name, "type": ws.type, "created_at": ws.created_at,
            "members": [{"id": m.id, "name": m.name, "email": m.email, "role": m.role} for m in ws.members],
            "matters": db.query(func.count(Case.id)).filter(Case.workspace_id == ws.id).scalar() or 0,
            "documents": db.query(func.count(Document.id)).filter(Document.workspace_id == ws.id).scalar() or 0,
            "ai_usd_30d": round(float(db.query(func.coalesce(func.sum(UsageLog.cost_usd), 0)).filter(
                UsageLog.workspace_id == ws.id, UsageLog.created_at >= datetime.utcnow() - timedelta(days=30)).scalar()), 2),
            "ai_usd_all": round(float(db.query(func.coalesce(func.sum(UsageLog.cost_usd), 0)).filter(
                UsageLog.workspace_id == ws.id).scalar()), 2),
            "ai_by_feature": [{"name": f, "usd": round(float(c), 2), "calls": int(n)} for f, c, n in
                              db.query(UsageLog.feature, func.sum(UsageLog.cost_usd), func.count(UsageLog.id))
                              .filter(UsageLog.workspace_id == ws.id).group_by(UsageLog.feature).all()],
        }
    return out


@router.get("/referrals")
def referral_board(_: User = Depends(platform_admin), db: Session = Depends(get_db)):
    """Everyone who has brought people in: joined, counting, level and free months banked for the paid plan."""
    referrals.refresh(db)
    joined = dict(db.query(User.referred_by_id, func.count(User.id)).filter(User.referred_by_id.isnot(None)).group_by(User.referred_by_id).all())
    counted = dict(db.query(User.referred_by_id, func.count(User.id)).filter(User.referred_by_id.isnot(None),
                   User.referral_qualified_at.isnot(None)).group_by(User.referred_by_id).all())
    people = {u.id: u for u in db.query(User).filter(User.id.in_(list(joined)))} if joined else {}
    rows = []
    for uid, n in joined.items():
        u = people.get(uid)
        q = counted.get(uid, 0)
        level, months = referrals.level_for(q)
        rows.append({"id": uid, "name": u.name if u else "", "email": u.email if u else None, "phone": u.phone if u else None,
                     "account": u.workspace.type if u and u.workspace else (u.kind if u else ""), "joined": n, "counts": q,
                     "level": level, "months": months})
    rows.sort(key=lambda r: (-r["counts"], -r["joined"], r["id"]))
    total_join = sum(joined.values())
    return {"referrers": rows, "joined": total_join, "counts": sum(counted.values()),
            "joiner_months": sum(counted.values()) * referrals.JOINER_MONTHS, "referrer_months": sum(r["months"] for r in rows),
            "levels": [{"needed": a, "name": b, "months": c} for a, b, c in referrals.LEVELS]}


class SuspendIn(BaseModel):
    suspended: bool


@router.post("/users/{user_id}/suspend")
def suspend(user_id: int, body: SuspendIn, admin: User = Depends(platform_admin), db: Session = Depends(get_db)):
    u = db.get(User, user_id)
    if not u:
        raise HTTPException(404, "User not found")
    if u.id == admin.id or _is_platform_admin(u):
        raise HTTPException(400, "A platform admin account cannot be suspended from here.")
    u.suspended_at = datetime.utcnow() if body.suspended else None
    db.commit()
    return {"id": u.id, "suspended": bool(u.suspended_at)}


@router.get("/ai")
def ai_calls(days: int = 7, _: User = Depends(platform_admin), db: Session = Depends(get_db)):
    since = datetime.utcnow() - timedelta(days=max(1, min(days, 90)))
    rows = db.query(UsageLog, Workspace.name).outerjoin(Workspace, Workspace.id == UsageLog.workspace_id) \
        .filter(UsageLog.created_at >= since).order_by(UsageLog.id.desc()).limit(200).all()
    return [{"id": r.id, "at": r.created_at, "feature": r.feature, "model": r.model, "workspace": name,
             "input": r.input_tokens, "output": r.output_tokens, "cache_read": r.cache_read_tokens,
             "usd": round(r.cost_usd, 4), "cached": bool(r.cached_locally)} for r, name in rows]


@router.get("/system")
def system(_: User = Depends(platform_admin), db: Session = Depends(get_db)):
    disk = shutil.disk_usage("/")
    out = {"disk": {"total_gb": round(disk.total / 1e9, 1), "free_gb": round(disk.free / 1e9, 1),
                    "used_pct": round(100 * (disk.total - disk.free) / disk.total, 1)},
           "ai_configured": bool(settings.anthropic_api_key), "db": "postgresql" if IS_PG else "sqlite",
           "jobs": [{"name": n, "last_day": d, "at": at} for n, d, at in
                    db.query(JobRun.name, func.max(JobRun.day), func.max(JobRun.created_at)).group_by(JobRun.name).all()],
           "tables": {}, "db_size_mb": None, "server_time": datetime.utcnow()}
    if IS_PG:
        out["db_size_mb"] = round(db.execute(text("select pg_database_size(current_database())")).scalar() / 1e6, 1)
        out["tables"] = {t: int(n) for t, n in db.execute(text(
            "select relname, n_live_tup from pg_stat_user_tables order by n_live_tup desc limit 12")).all()}
    return out


@router.get("/pages")
def pages(days: int = 30, _: User = Depends(platform_admin), db: Session = Depends(get_db)):
    """Pages opened per account type: views and how many different people, busiest first."""
    from ..models import PageView
    since = datetime.utcnow() - timedelta(days=max(1, min(days, 180)))
    rows = db.query(PageView.account_type, PageView.path, func.count(PageView.id), func.count(func.distinct(PageView.user_id))) \
        .filter(PageView.created_at >= since).group_by(PageView.account_type, PageView.path).all()
    people = dict(db.query(PageView.account_type, func.count(func.distinct(PageView.user_id)))
                  .filter(PageView.created_at >= since).group_by(PageView.account_type).all())
    out: dict[str, dict] = {}
    for t, path, views, users in rows:
        g = out.setdefault(t or "not set up", {"people": people.get(t, 0), "pages": []})
        g["pages"].append({"path": path, "views": views, "people": users})
    for g in out.values():
        g["pages"].sort(key=lambda p: (-p["people"], -p["views"]))
        g["pages"] = g["pages"][:25]
    return {"days": days, "types": out}
