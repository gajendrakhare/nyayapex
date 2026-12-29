"""Public website: the contact form and its inbox for the platform team, and the library figures shown on the home page."""

import threading
import time
from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..models import Enquiry, User
from ..services import mailer, notify, passwords, site_content, tribunal
from ..services.ratelimit import client_ip, hit
from .auth import _is_platform_admin, platform_admin

router = APIRouter(prefix="/api", tags=["site"])

TOPICS = ("demo", "pilot", "support", "partnership", "privacy", "other")

_STATS: dict = {}
_STATS_LOCK = threading.Lock()
STATS_TTL = 1800  # seconds: the High Court imports add judgments all day


@router.get("/public/stats")
def stats(db: Session = Depends(get_db)):
    """What the shared library holds, for the website (counts only; no titles or user data). Cached for half an hour."""
    with _STATS_LOCK:
        if _STATS and time.time() - _STATS["at"] < STATS_TTL:
            return _STATS["data"]
    counts = dict(db.execute(text("SELECT coalesce(meta->>'forum', 'SC'), count(*) FROM documents "
                                  "WHERE kind = 'judgment' AND workspace_id IS NULL GROUP BY 1")).all())
    hc = {k: counts[k] for k in tribunal.HIGH_COURTS if counts.get(k)}
    trib = {k: counts[k] for k in tribunal.TRIBUNALS if counts.get(k)}
    acts = db.execute(text("SELECT count(*) FROM statutes")).scalar() or 0
    sections = db.execute(text("SELECT count(*) FROM statute_sections")).scalar() or 0
    try:
        from ..services.district_formats import FORMATS
        formats = len(FORMATS)
    except Exception:
        formats = 0
    data = {
        "judgments": sum(counts.values()), "supreme_court": counts.get("SC", 0),
        "high_court_judgments": sum(hc.values()), "high_courts": len(hc), "tribunal_orders": sum(trib.values()),
        "forums": [{"code": k, "short": tribunal.FORUMS[k]["short"], "count": v}
                   for k, v in sorted(counts.items(), key=lambda kv: -kv[1]) if k in tribunal.FORUMS],
        "acts": acts, "sections": sections, "formats": formats, "whats_new": site_content.whats_new(),
        "updated_at": datetime.utcnow().isoformat(timespec="seconds") + "Z",
    }
    with _STATS_LOCK:
        _STATS.update(at=time.time(), data=data)
    return data


class EnquiryIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: str = Field(max_length=200)
    phone: str = Field("", max_length=20)
    organisation: str = Field("", max_length=200)
    topic: Literal["demo", "pilot", "support", "partnership", "privacy", "other"] = "other"
    message: str = Field(min_length=10, max_length=5000)
    website: str = ""  # honeypot: people never see this field; bots fill it


@router.post("/public/contact")
def contact(body: EnquiryIn, request: Request, db: Session = Depends(get_db)):
    ip = client_ip(request)
    hit(f"contact-ip:{ip}", 5, 3600, "Too many messages from this network. Please try again in an hour.")
    if body.website.strip():
        return {"ok": True}  # quietly drop bot submissions
    email = passwords.normalize_email(body.email)
    e = Enquiry(name=body.name.strip(), email=email, phone=body.phone.strip(), organisation=body.organisation.strip(),
                topic=body.topic, message=body.message.strip(), ip=ip)
    db.add(e)
    db.flush()
    admins = [u for u in db.query(User).filter((User.email.isnot(None)) | (User.phone.isnot(None))) if _is_platform_admin(u)]
    notify.notify(db, admins, f"New {body.topic} enquiry from {e.name}{' (' + e.organisation + ')' if e.organisation else ''}",
                  kind="enquiry", link="/admin")
    db.commit()
    for a in admins:  # a copy by email, when mail is set up
        if a.email and mailer.enabled():
            mailer.send(a.email, f"Nyay Apex enquiry: {body.topic} from {e.name}",
                        f"{e.name} <{e.email}> {e.phone}\n{e.organisation}\n\n{e.message}\n\nReply from {settings.app_url}/admin\n")
    return {"ok": True}


@router.get("/admin/enquiries")
def enquiries(_: User = Depends(platform_admin), db: Session = Depends(get_db)):
    rows = db.query(Enquiry).order_by(Enquiry.id.desc()).limit(300).all()
    return [{k: getattr(r, k) for k in ("id", "name", "email", "phone", "organisation", "topic", "message", "status", "created_at")}
            for r in rows]


class EnquiryPatch(BaseModel):
    status: Literal["new", "replied", "closed"]


@router.patch("/admin/enquiries/{eid}")
def update_enquiry(eid: int, body: EnquiryPatch, _: User = Depends(platform_admin), db: Session = Depends(get_db)):
    e = db.get(Enquiry, eid)
    if not e:
        raise HTTPException(404, "Enquiry not found.")
    e.status, e.updated_at = body.status, datetime.utcnow()
    db.commit()
    return {"ok": True}
