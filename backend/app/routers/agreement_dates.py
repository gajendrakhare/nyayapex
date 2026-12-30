"""Key dates of signed agreements (expiry, renewal, notice, lock-in, rent revision, payment), with reminders.
Each date is seen only by the person who added it."""

from datetime import date, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..auth import member
from ..db import get_db
from ..models import AgreementDate, SavedDraft, User

router = APIRouter(prefix="/api/agreements/dates", tags=["agreements"])
MAX_PER_USER = 500
Kind = Literal["expiry", "renewal", "notice", "lock_in", "revision", "payment", "other"]


class DateIn(BaseModel):
    agreement: str = Field(min_length=2, max_length=200)
    kind: Kind = "expiry"
    due: date
    note: str = Field("", max_length=500)
    draft_id: int | None = None


class DatePatch(BaseModel):
    status: Literal["open", "done"] | None = None
    due: date | None = None
    note: str | None = Field(None, max_length=500)


def _row(d: AgreementDate) -> dict:
    return {"id": d.id, "agreement": d.agreement, "kind": d.kind, "due": d.due.isoformat(), "note": d.note,
            "status": d.status, "draft_id": d.draft_id, "days_left": (d.due - date.today()).days}


def _own(db: Session, user: User, did: int) -> AgreementDate:
    d = db.get(AgreementDate, did)
    if not d or d.user_id != user.id or d.workspace_id != user.workspace_id:
        raise HTTPException(404, "Date not found.")
    return d


def _check_draft(db: Session, user: User, draft_id: int | None) -> int | None:
    if draft_id is None:
        return None
    dr = db.get(SavedDraft, draft_id)
    return draft_id if dr and dr.user_id == user.id and dr.workspace_id == user.workspace_id else None


@router.get("")
def list_dates(status: Literal["open", "done", "all"] = "open", user: User = Depends(member), db: Session = Depends(get_db)):
    q = db.query(AgreementDate).filter(AgreementDate.user_id == user.id, AgreementDate.workspace_id == user.workspace_id)
    if status != "all":
        q = q.filter(AgreementDate.status == status)
    return [_row(d) for d in q.order_by(AgreementDate.due, AgreementDate.id).limit(MAX_PER_USER)]


@router.post("")
def add_date(body: DateIn, user: User = Depends(member), db: Session = Depends(get_db)):
    if body.due < date.today() - timedelta(days=366) or body.due > date.today() + timedelta(days=366 * 30):
        raise HTTPException(400, "Give a date within the next 30 years.")
    n = db.query(AgreementDate).filter(AgreementDate.user_id == user.id, AgreementDate.status == "open").count()
    if n >= MAX_PER_USER:
        raise HTTPException(400, f"You have {MAX_PER_USER} open dates. Mark some done first.")
    d = AgreementDate(workspace_id=user.workspace_id, user_id=user.id, agreement=body.agreement.strip(), kind=body.kind,
                      due=body.due, note=body.note.strip(), draft_id=_check_draft(db, user, body.draft_id))
    db.add(d)
    db.commit()
    return _row(d)


@router.patch("/{did}")
def update_date(did: int, body: DatePatch, user: User = Depends(member), db: Session = Depends(get_db)):
    d = _own(db, user, did)
    if body.status is not None:
        d.status = body.status
    if body.due is not None:
        d.due = body.due
    if body.note is not None:
        d.note = body.note.strip()
    db.commit()
    return _row(d)


@router.delete("/{did}")
def delete_date(did: int, user: User = Depends(member), db: Session = Depends(get_db)):
    db.delete(_own(db, user, did))
    db.commit()
    return {"ok": True}
