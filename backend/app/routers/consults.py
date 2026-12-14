"""Advocate directory (public profiles) and consultations between a person and an advocate.

Flow: a Bar-verified advocate publishes a profile of factual particulars (BCI Rule 36) -> a person requests a consultation ->
the advocate accepts with a fee and time (the fee is paid to the advocate directly; the platform takes no share of it) ->
chat; the client may share papers into the consultation (not into any matter) -> the advocate may propose taking the case on ->
once the client approves the handover, a matter is created in the advocate's workspace with those papers and the client is
given portal access to it.
"""

import re
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..auth import member
from ..db import get_db
from ..models import (AdvocateProfile, Case, Chunk, ClientAccess, ConsultMessage, Consultation, ConsultShare, Document, MatterMember,
                      User)
from ..services import access, courts, notify, passages, storage
from ..services.ratelimit import client_ip, hit

router = APIRouter(prefix="/api", tags=["consults"])

PROFILE_TYPES = ("advocate", "firm")
DISCLAIMER = ("Particulars published by the advocate as permitted under Rule 36 of the Bar Council of India Rules. This listing "
              "is not a recommendation or advertisement by Nyay Apex, and advocates are listed in alphabetical order.")
DECLARATION = ("I declare that the particulars in this profile are true, are furnished for information only as permitted under "
               "Rule 36 of the Bar Council of India Rules, and that I am not soliciting work or advertising.")


# ---------------------------------------------------------------- helpers

def _is_advocate(u: User) -> bool:
    return bool(u.workspace and u.workspace.type in PROFILE_TYPES and (u.profile or {}).get("bar_enrolment_no"))


def _advocate(user: User = Depends(member)) -> User:
    if not _is_advocate(user):
        raise HTTPException(403, "Only advocates with a Bar enrolment number on their account can have a public profile.")
    return user


def _slug(db: Session, name: str, uid: int) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", (name or "advocate").lower()).strip("-")[:60] or "advocate"
    slug = base
    if db.query(AdvocateProfile.id).filter(AdvocateProfile.slug == slug, AdvocateProfile.user_id != uid).first():
        slug = f"{base}-{uid}"
    return slug


def _defaults(u: User) -> dict:
    p = u.profile or {}
    areas = [a for a in (p.get("practice_areas") or []) if a in courts.PRACTICE_AREAS]
    return {"display_name": u.name, "designation": "Advocate-on-Record" if p.get("is_aor") else "Advocate",
            "practice_areas": areas, "court_levels": [], "high_courts": [], "tribunals": [], "languages": ["English", "Hindi"],
            "city": (u.workspace.details or {}).get("city", "") if u.workspace else "", "state": "", "qualifications": "",
            "about": "", "chamber_address": "", "public_email": u.email or "", "public_phone": "", "accepts_consults": True,
            "consult_modes": ["chat", "phone"], "payment_upi": "", "payment_link": ""}


def profile_dict(pr: AdvocateProfile, public: bool = True) -> dict:
    u = pr.user
    p = (u.profile or {}) if u else {}
    out = {"slug": pr.slug, "display_name": pr.display_name, "designation": pr.designation, "qualifications": pr.qualifications,
           "about": pr.about, "practice_areas": pr.practice_areas or [], "court_levels": pr.court_levels or [],
           "high_courts": pr.high_courts or [], "tribunals": pr.tribunals or [], "languages": pr.languages or [],
           "city": pr.city, "state": pr.state, "chamber_address": pr.chamber_address, "public_email": pr.public_email,
           "public_phone": pr.public_phone, "accepts_consults": pr.accepts_consults, "consult_modes": pr.consult_modes or [],
           "bar_enrolment_no": p.get("bar_enrolment_no"), "state_bar_council": p.get("state_bar_council"),
           "enrolment_year": p.get("enrolment_year"), "aor_code": p.get("aor_code") if p.get("is_aor") else None,
           "verified": bool(u and u.verification == "verified"), "updated_at": pr.updated_at}
    if not public:
        out.update(published=pr.published, payment_upi=pr.payment_upi, payment_link=pr.payment_link, declaration_at=pr.declaration_at)
    return out


def _consult(db: Session, cid: int, user: User) -> tuple[Consultation, str]:
    c = db.get(Consultation, cid)
    if not c or user.id not in (c.advocate_id, c.client_id):
        raise HTTPException(404, "Consultation not found.")
    return c, ("advocate" if user.id == c.advocate_id else "client")


def _touch(c: Consultation) -> None:
    c.updated_at = datetime.utcnow()


def _contact(u: User) -> dict:
    return {"name": u.name or "User", "phone": u.phone, "email": u.email}


def consult_dict(db: Session, c: Consultation, me: User, full: bool = False) -> dict:
    role = "advocate" if me.id == c.advocate_id else "client"
    pr = db.query(AdvocateProfile).filter(AdvocateProfile.user_id == c.advocate_id).first()
    revealed = c.status not in ("requested", "declined")
    out = {"id": c.id, "role": role, "status": c.status, "subject": c.subject, "court_level": c.court_level, "city": c.city,
           "preferred_mode": c.preferred_mode, "preferred_time": c.preferred_time, "fee_inr": c.fee_inr, "scheduled_at": c.scheduled_at,
           "created_at": c.created_at, "updated_at": c.updated_at or c.created_at, "matter_id": c.matter_id,
           "handover_proposed": bool(c.handover_proposed_at), "client_paid": bool(c.client_paid_at),
           "payment_confirmed": bool(c.payment_confirmed_at),
           "advocate": {"name": (pr.display_name if pr else None) or c.advocate.name, "slug": pr.slug if pr else None},
           "client": {"name": c.client.name or "Client"}}
    if full:
        out.update(description=c.description, other_party=c.other_party, meeting_link=c.meeting_link if revealed else "",
                   advocate_note=c.advocate_note, payment_ref=c.payment_ref)
        if role == "client" and revealed and pr:  # how to pay: straight to the advocate
            out["payment"] = {"upi": pr.payment_upi, "link": pr.payment_link}
        if role == "advocate" and revealed:  # the client's contact once the consultation is accepted
            out["client"] = _contact(c.client)
        if role == "client" and revealed:
            out["advocate"] |= {"phone": pr.public_phone if pr else None, "email": pr.public_email if pr else None}
        out["messages"] = [{"id": m.id, "mine": m.sender_id == me.id, "text": m.text, "created_at": m.created_at}
                           for m in db.query(ConsultMessage).filter(ConsultMessage.consultation_id == c.id).order_by(ConsultMessage.id)]
        shares = db.query(ConsultShare).filter(ConsultShare.consultation_id == c.id, ConsultShare.revoked_at.is_(None)).all()
        docs = {d.id: d for d in db.query(Document).filter(Document.id.in_([s.document_id for s in shares]))} if shares else {}
        out["documents"] = [{"share_id": s.id, "document_id": s.document_id, "filename": docs[s.document_id].filename,
                             "pages": docs[s.document_id].pages, "shared_at": s.shared_at} for s in shares if s.document_id in docs]
    return out


# ---------------------------------------------------------------- the advocate's own profile

class ProfileIn(BaseModel):
    display_name: str = Field(min_length=2, max_length=120)
    designation: str = "Advocate"
    qualifications: str = Field("", max_length=300)
    about: str = Field("", max_length=700)
    practice_areas: list[str] = []
    court_levels: list[str] = []
    high_courts: list[str] = []
    tribunals: list[str] = []
    languages: list[str] = []
    city: str = Field("", max_length=80)
    state: str = Field("", max_length=60)
    chamber_address: str = Field("", max_length=300)
    public_email: str = Field("", max_length=200)
    public_phone: str = Field("", max_length=20)
    accepts_consults: bool = True
    consult_modes: list[str] = []
    payment_upi: str = Field("", max_length=100)
    payment_link: str = Field("", max_length=300)


@router.get("/advocate/profile")
def my_profile(user: User = Depends(_advocate), db: Session = Depends(get_db)):
    pr = db.query(AdvocateProfile).filter(AdvocateProfile.user_id == user.id).first()
    return {"profile": profile_dict(pr, public=False) if pr else None, "defaults": _defaults(user), "options": courts.options(),
            "verified": user.verification == "verified", "declaration": DECLARATION, "disclaimer": DISCLAIMER}


@router.put("/advocate/profile")
def save_profile(body: ProfileIn, user: User = Depends(_advocate), db: Session = Depends(get_db)):
    if bad := courts.soliciting_words(body.display_name, body.about, body.qualifications):
        raise HTTPException(400, f"Bar Council rules do not allow advertising words in a profile. Please remove: {', '.join(bad)}.")
    if body.payment_link and not re.match(r"^https://", body.payment_link):
        raise HTTPException(400, "Payment link must start with https://")
    if body.payment_upi and not re.fullmatch(r"[\w.\-]{2,256}@[A-Za-z]{2,64}", body.payment_upi):
        raise HTTPException(400, "UPI ID looks invalid (e.g. name@bank).")
    pr = db.query(AdvocateProfile).filter(AdvocateProfile.user_id == user.id).first()
    if not pr:
        pr = AdvocateProfile(user_id=user.id, slug=_slug(db, body.display_name, user.id))
        db.add(pr)
    pr.display_name, pr.qualifications, pr.about = body.display_name.strip(), body.qualifications.strip(), body.about.strip()
    pr.designation = body.designation if body.designation in courts.DESIGNATIONS else "Advocate"
    pr.practice_areas = courts.clean_list(body.practice_areas, courts.PRACTICE_AREAS, 12)
    pr.court_levels = courts.clean_list(body.court_levels, courts.COURT_LEVELS)
    pr.high_courts = courts.clean_list(body.high_courts, courts.HIGH_COURTS)
    pr.tribunals = courts.clean_list(body.tribunals, courts.TRIBUNALS)
    pr.languages = courts.clean_list(body.languages, courts.LANGUAGES)
    pr.consult_modes = [m for m in dict.fromkeys(body.consult_modes) if m in courts.CONSULT_MODES] or ["chat"]
    pr.city, pr.state, pr.chamber_address = body.city.strip(), body.state.strip(), body.chamber_address.strip()
    pr.public_email, pr.public_phone = body.public_email.strip(), body.public_phone.strip()
    pr.accepts_consults, pr.payment_upi, pr.payment_link = body.accepts_consults, body.payment_upi.strip(), body.payment_link.strip()
    pr.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(pr)
    return profile_dict(pr, public=False)


class PublishIn(BaseModel):
    publish: bool
    declaration: bool = False


@router.post("/advocate/profile/publish")
def publish_profile(body: PublishIn, user: User = Depends(_advocate), db: Session = Depends(get_db)):
    pr = db.query(AdvocateProfile).filter(AdvocateProfile.user_id == user.id).first()
    if not pr:
        raise HTTPException(400, "Save your profile first.")
    if body.publish:
        if user.verification != "verified":
            raise HTTPException(403, "Your Bar enrolment has to be verified by Nyay Apex before your profile can be published.")
        if not body.declaration:
            raise HTTPException(400, "Please accept the declaration.")
        if not (pr.practice_areas and (pr.court_levels or pr.high_courts or pr.tribunals) and pr.city):
            raise HTTPException(400, "Add at least one practice area, the courts you appear in, and your city.")
        pr.declaration_at = datetime.utcnow()
    pr.published = body.publish
    db.commit()
    return profile_dict(pr, public=False)


# ---------------------------------------------------------------- public directory (no login)

@router.get("/public/advocates/options")
def directory_options():
    return courts.options() | {"disclaimer": DISCLAIMER}


@router.get("/public/advocates")
def directory(q: str = "", court: str = "", high_court: str = "", tribunal: str = "", area: str = "", city: str = "", lang: str = "",
              limit: int = 30, offset: int = 0, db: Session = Depends(get_db)):
    rows = (db.query(AdvocateProfile).join(User, User.id == AdvocateProfile.user_id)
            .filter(AdvocateProfile.published.is_(True), User.verification == "verified").all())

    def ok(p: AdvocateProfile) -> bool:
        text = f"{p.display_name} {p.city} {p.state} {' '.join(p.practice_areas or [])}".lower()
        return ((not q.strip() or all(w in text for w in q.lower().split()))
                and (not court or court in (p.court_levels or [])) and (not high_court or high_court in (p.high_courts or []))
                and (not tribunal or tribunal in (p.tribunals or [])) and (not area or area in (p.practice_areas or []))
                and (not city.strip() or city.strip().lower() in (p.city or "").lower()) and (not lang or lang in (p.languages or [])))

    hits = sorted((p for p in rows if ok(p)), key=lambda p: (p.display_name or "").lower())  # alphabetical: no ranking
    page = hits[max(0, offset): max(0, offset) + min(max(1, limit), 60)]
    return {"total": len(hits), "items": [profile_dict(p) for p in page], "disclaimer": DISCLAIMER}


@router.get("/public/advocates/{slug}")
def directory_profile(slug: str, db: Session = Depends(get_db)):
    pr = db.query(AdvocateProfile).filter(AdvocateProfile.slug == slug, AdvocateProfile.published.is_(True)).first()
    if not pr or not pr.user or pr.user.verification != "verified":
        raise HTTPException(404, "Profile not found.")
    return profile_dict(pr) | {"disclaimer": DISCLAIMER}


# ---------------------------------------------------------------- consultations

class ConsultIn(BaseModel):
    advocate_slug: str
    subject: str = Field(min_length=4, max_length=200)
    description: str = Field("", max_length=5000)
    court_level: str = ""
    city: str = Field("", max_length=80)
    preferred_mode: str = "chat"
    preferred_time: str = Field("", max_length=200)
    other_party: str = Field("", max_length=200)
    from_case_id: int | None = None


@router.post("/consults")
def request_consult(body: ConsultIn, request: Request, user: User = Depends(member), db: Session = Depends(get_db)):
    hit(f"consult-user:{user.id}", 10, 86400, "You can request up to 10 consultations a day.")
    hit(f"consult-ip:{client_ip(request)}", 30, 86400, "Too many requests from this network today.")
    pr = db.query(AdvocateProfile).filter(AdvocateProfile.slug == body.advocate_slug, AdvocateProfile.published.is_(True)).first()
    if not pr or not pr.user or pr.user.verification != "verified" or not pr.accepts_consults:
        raise HTTPException(404, "This advocate is not taking consultation requests on Nyay Apex.")
    if pr.user_id == user.id:
        raise HTTPException(400, "You cannot request a consultation with yourself.")
    if body.from_case_id:
        access.case_for(db, user, body.from_case_id)  # the client's own case
    c = Consultation(advocate_id=pr.user_id, client_id=user.id, subject=body.subject.strip(), description=body.description.strip(),
                     court_level=body.court_level if body.court_level in courts.COURT_LEVELS else "", city=body.city.strip(),
                     preferred_mode=body.preferred_mode if body.preferred_mode in courts.CONSULT_MODES else "chat",
                     preferred_time=body.preferred_time.strip(), other_party=body.other_party.strip(), from_case_id=body.from_case_id)
    db.add(c)
    db.flush()
    notify.notify(db, [pr.user], f"New consultation request from {user.name or 'a client'}: \"{c.subject}\"", kind="consult",
                  link=f"/consults?id={c.id}", whatsapp=True)
    db.commit()
    return consult_dict(db, c, user, full=True)


@router.get("/consults")
def my_consults(user: User = Depends(member), db: Session = Depends(get_db)):
    rows = (db.query(Consultation).filter(or_(Consultation.advocate_id == user.id, Consultation.client_id == user.id))
            .order_by(Consultation.id.desc()).limit(200).all())
    return [consult_dict(db, c, user) for c in rows]


@router.get("/consults/{cid}")
def get_consult(cid: int, user: User = Depends(member), db: Session = Depends(get_db)):
    c, _ = _consult(db, cid, user)
    return consult_dict(db, c, user, full=True)


class RespondIn(BaseModel):
    action: str  # accept | decline
    fee_inr: int | None = Field(None, ge=0, le=10_000_000)
    scheduled_at: datetime | None = None
    meeting_link: str = Field("", max_length=300)
    note: str = Field("", max_length=2000)


@router.post("/consults/{cid}/respond")
def respond(cid: int, body: RespondIn, user: User = Depends(member), db: Session = Depends(get_db)):
    c, role = _consult(db, cid, user)
    if role != "advocate" or c.status not in ("requested", "accepted"):
        raise HTTPException(400, "This consultation cannot be changed now.")
    if body.meeting_link and not re.match(r"^https://", body.meeting_link):
        raise HTTPException(400, "Meeting link must start with https://")
    if body.action == "decline":
        c.status = "declined"
        msg = f"{user.name} could not take up your consultation \"{c.subject}\"."
    elif body.action == "accept":
        c.status, c.fee_inr, c.scheduled_at, c.meeting_link = "accepted", body.fee_inr, body.scheduled_at, body.meeting_link.strip()
        fee = f" Fee: Rs {body.fee_inr:,}." if body.fee_inr else ""
        when = f" Time: {body.scheduled_at:%d %b %Y, %I:%M %p}." if body.scheduled_at else ""
        msg = f"{user.name} accepted your consultation \"{c.subject}\".{fee}{when}"
    else:
        raise HTTPException(400, "Unknown action.")
    c.advocate_note = body.note.strip()
    _touch(c)
    notify.notify(db, [c.client], msg, kind="consult", link=f"/consults?id={c.id}", whatsapp=True)
    db.commit()
    return consult_dict(db, c, user, full=True)


class PaidIn(BaseModel):
    payment_ref: str = Field("", max_length=100)


@router.post("/consults/{cid}/paid")
def mark_paid(cid: int, body: PaidIn, user: User = Depends(member), db: Session = Depends(get_db)):
    """The client says the fee was paid to the advocate (UPI / link); the advocate confirms receipt."""
    c, role = _consult(db, cid, user)
    if role != "client" or c.status != "accepted":
        raise HTTPException(400, "Payment can be marked once the advocate has accepted.")
    c.client_paid_at, c.payment_ref = datetime.utcnow(), body.payment_ref.strip()
    _touch(c)
    notify.notify(db, [c.advocate], f"{user.name or 'Your client'} says the fee for \"{c.subject}\" is paid"
                  + (f" (ref {c.payment_ref})" if c.payment_ref else "") + ". Please confirm.", kind="consult", link=f"/consults?id={c.id}")
    db.commit()
    return consult_dict(db, c, user, full=True)


class StatusIn(BaseModel):
    action: str  # confirm_payment | complete | cancel


@router.post("/consults/{cid}/status")
def change_status(cid: int, body: StatusIn, user: User = Depends(member), db: Session = Depends(get_db)):
    c, role = _consult(db, cid, user)
    if body.action == "confirm_payment" and role == "advocate" and c.status == "accepted":
        c.payment_confirmed_at, c.status = datetime.utcnow(), "paid"
        other, msg = c.client, f"{user.name} confirmed receipt of the fee for \"{c.subject}\"."
    elif body.action == "complete" and role == "advocate" and c.status in ("accepted", "paid"):
        c.status = "completed"
        other, msg = c.client, f"Your consultation \"{c.subject}\" is marked complete."
    elif body.action == "cancel" and c.status in ("requested", "accepted"):
        c.status = "cancelled"
        other = c.client if role == "advocate" else c.advocate
        msg = f"The consultation \"{c.subject}\" was cancelled by {user.name or 'the other side'}."
    else:
        raise HTTPException(400, "That change is not possible now.")
    _touch(c)
    notify.notify(db, [other], msg, kind="consult", link=f"/consults?id={c.id}")
    db.commit()
    return consult_dict(db, c, user, full=True)


class MessageIn(BaseModel):
    text: str = Field(min_length=1, max_length=4000)


@router.post("/consults/{cid}/messages")
def send_message(cid: int, body: MessageIn, user: User = Depends(member), db: Session = Depends(get_db)):
    c, role = _consult(db, cid, user)
    if c.status in ("declined", "cancelled"):
        raise HTTPException(400, "This consultation is closed.")
    hit(f"consult-msg:{user.id}", 120, 3600, "Too many messages. Please wait a little.")
    db.add(ConsultMessage(consultation_id=c.id, sender_id=user.id, text=body.text.strip()))
    _touch(c)
    other = c.client if role == "advocate" else c.advocate
    notify.notify(db, [other], f"New message on \"{c.subject}\" from {user.name or 'the other side'}", kind="consult_message",
                  link=f"/consults?id={c.id}")
    db.commit()
    return consult_dict(db, c, user, full=True)


class ShareIn(BaseModel):
    document_id: int


@router.post("/consults/{cid}/share")
def share_document(cid: int, body: ShareIn, user: User = Depends(member), db: Session = Depends(get_db)):
    """The client shares one of their own papers into this consultation (the advocate sees it here, not in a matter)."""
    c, role = _consult(db, cid, user)
    if role != "client" or c.status in ("declined", "cancelled"):
        raise HTTPException(400, "Only the client can share papers in an open consultation.")
    d = db.get(Document, body.document_id)
    if not d or d.workspace_id is None or d.workspace_id != user.workspace_id or d.kind != "record":
        raise HTTPException(404, "Paper not found in your account.")
    if d.case_id and not access.can_see_case(db, user, db.get(Case, d.case_id)):
        raise HTTPException(404, "Paper not found in your account.")
    s = db.query(ConsultShare).filter(ConsultShare.consultation_id == c.id, ConsultShare.document_id == d.id).first()
    if s:
        s.revoked_at = None
    else:
        db.add(ConsultShare(consultation_id=c.id, document_id=d.id))
    access.log_document(db, d, user, "shared_with_advocate", consultation=c.id)
    _touch(c)
    notify.notify(db, [c.advocate], f"{user.name or 'Your client'} shared \"{d.filename}\" on \"{c.subject}\"", kind="consult",
                  link=f"/consults?id={c.id}")
    db.commit()
    return consult_dict(db, c, user, full=True)


@router.delete("/consults/{cid}/share/{share_id}")
def unshare_document(cid: int, share_id: int, user: User = Depends(member), db: Session = Depends(get_db)):
    c, role = _consult(db, cid, user)
    s = db.get(ConsultShare, share_id)
    if role != "client" or not s or s.consultation_id != c.id:
        raise HTTPException(404, "Shared paper not found.")
    s.revoked_at = datetime.utcnow()
    _touch(c)
    db.commit()
    return consult_dict(db, c, user, full=True)


@router.get("/consults/{cid}/documents/{doc_id}/file")
def shared_file(cid: int, doc_id: int, user: User = Depends(member), db: Session = Depends(get_db)):
    c, role = _consult(db, cid, user)
    s = db.query(ConsultShare).filter(ConsultShare.consultation_id == c.id, ConsultShare.document_id == doc_id,
                                      ConsultShare.revoked_at.is_(None)).first()
    d = db.get(Document, doc_id) if s else None
    if not d:
        raise HTTPException(404, "This paper is not shared with you.")
    suffix = "." + d.filename.rsplit(".", 1)[-1].lower() if "." in d.filename else ".pdf"
    try:
        data = storage.read(d.sha256, suffix)
    except FileNotFoundError:
        raise HTTPException(404, "File not found.")
    access.log_document(db, d, user, "opened_by_advocate" if role == "advocate" else "opened", once_per_minutes=10, consultation=c.id)
    db.commit()
    media = {".pdf": "application/pdf", ".txt": "text/plain; charset=utf-8",
             ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}.get(suffix, "application/octet-stream")
    safe = re.sub(r"[^A-Za-z0-9 ._-]+", "", d.filename)[:120] or f"paper{suffix}"
    return Response(data, media_type=media, headers={"Content-Disposition": f'inline; filename="{safe}"'})


# ---------------------------------------------------------------- handover: consultation -> the advocate's matter

@router.post("/consults/{cid}/handover/propose")
def propose_handover(cid: int, user: User = Depends(member), db: Session = Depends(get_db)):
    c, role = _consult(db, cid, user)
    if role != "advocate" or c.status not in ("accepted", "paid", "completed") or c.matter_id:
        raise HTTPException(400, "You can offer to take the case on after accepting the consultation.")
    if not (user.workspace and user.workspace.type in PROFILE_TYPES):
        raise HTTPException(400, "Matters can be opened only from an advocate or chamber account.")
    c.handover_proposed_at = datetime.utcnow()
    _touch(c)
    notify.notify(db, [c.client], f"{user.name} offered to take on your case \"{c.subject}\". Approve the handover to share it as a matter.",
                  kind="consult", link=f"/consults?id={c.id}", whatsapp=True)
    db.commit()
    return consult_dict(db, c, user, full=True)


def _copy_document(db: Session, src: Document, workspace_id: int, case_id: int, user: User) -> Document:
    """The same stored file and its reading (text, passages), now owned by the advocate's workspace and matter."""
    d = Document(workspace_id=workspace_id, case_id=case_id, filename=src.filename, sha256=src.sha256, uploaded_by=user.id,
                 pages=src.pages, chronology=src.chronology, citations=src.citations, brief=src.brief,
                 stats={**(src.stats or {}), "shared_by_client": True, "copied_from": src.id}, status=src.status if src.status == "done" else "failed",
                 error=None if src.status == "done" else "The paper had not been read when it was handed over; upload it again.")
    db.add(d)
    db.flush()
    db.add_all([Chunk(document_id=d.id, idx=ch.idx, page_start=ch.page_start, page_end=ch.page_end, text=ch.text, facts=ch.facts)
                for ch in db.query(Chunk).filter(Chunk.document_id == src.id)])
    passages.copy(db, src, d)
    return d


@router.post("/consults/{cid}/handover/approve")
def approve_handover(cid: int, user: User = Depends(member), db: Session = Depends(get_db)):
    """The client hands the case over: a matter opens in the advocate's workspace with the shared papers; the client follows it in the portal."""
    c, role = _consult(db, cid, user)
    if role != "client" or not c.handover_proposed_at or c.matter_id:
        raise HTTPException(400, "There is no handover to approve.")
    adv = c.advocate
    if not (adv.workspace and adv.workspace.type in PROFILE_TYPES):
        raise HTTPException(400, "The advocate's account cannot hold matters.")
    src = db.get(Case, c.from_case_id) if c.from_case_id else None
    d = (src.details or {}) if src else {}
    case = Case(workspace_id=adv.workspace_id, title=(src.title if src else c.subject)[:300],
                case_type=((src.case_type if src else None) or c.court_level or "Other")[:40], bench=(src.bench if src else None) or (c.court_level or None),
                stage="Consultation", case_number=src.case_number if src else None, next_hearing=src.next_hearing if src else None,
                details={k: v for k, v in {"court": d.get("court") or c.court_level, "city": d.get("city") or c.city,
                                           "other_party": d.get("other_party") or c.other_party, "summary": d.get("summary") or c.description,
                                           "fir_no": d.get("fir_no"), "police_station": d.get("police_station"),
                                           "from_consultation": c.id}.items() if v},
                stage_since=datetime.utcnow())
    db.add(case)
    db.flush()
    db.add(MatterMember(case_id=case.id, user_id=adv.id, role="lead", added_by=adv.id))
    db.add(ClientAccess(case_id=case.id, user_id=user.id, name=user.name or "", phone=user.phone, email=user.email, invited_by=adv.id,
                        accepted_at=datetime.utcnow()))
    copied = 0
    for s in db.query(ConsultShare).filter(ConsultShare.consultation_id == c.id, ConsultShare.revoked_at.is_(None)):
        if (doc := db.get(Document, s.document_id)) is not None:
            _copy_document(db, doc, adv.workspace_id, case.id, adv)
            copied += 1
    c.matter_id, c.handover_approved_at, c.status = case.id, datetime.utcnow(), "engaged"
    _touch(c)
    access.log(db, case, user, "handed_over_by_client", consultation=c.id, papers=copied)
    notify.notify(db, [adv], f"{user.name or 'Your client'} handed over \"{case.title}\": a new matter with {copied} paper(s)",
                  case_id=case.id, kind="consult", link=f"/matter?id={case.id}", whatsapp=True)
    db.commit()
    return consult_dict(db, c, user, full=True) | {"matter_id": case.id}
