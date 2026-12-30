"""My drafts: drafts from Drafting and Agreements kept on the server, so a refresh, another device or a closed tab
does not lose them. Each draft is seen only by the person who wrote it."""

from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..auth import member
from ..db import get_db
from ..models import Case, SavedDraft, User

router = APIRouter(prefix="/api/drafting/drafts", tags=["drafts"])
MAX_TEXT = 400_000          # about 200 pages
MAX_PER_USER = 300          # the oldest are removed past this


class DraftSaveIn(BaseModel):
    mode: Literal["court", "agreements"] = "court"
    title: str = Field("", max_length=200)
    template: str = Field("", max_length=80)
    case_id: int | None = None
    text: str = Field("", max_length=MAX_TEXT)
    state: dict = {}


def _row(d: SavedDraft, full: bool = False) -> dict:
    out = {"id": d.id, "mode": d.mode, "title": d.title, "template": d.template, "case_id": d.case_id,
           "chars": len(d.text or ""), "updated_at": d.updated_at.isoformat() if d.updated_at else None,
           "forum": (d.state or {}).get("forum", "")}
    if full:
        out |= {"text": d.text, "state": d.state or {}}
    return out


def _own(db: Session, user: User, draft_id: int) -> SavedDraft:
    d = db.get(SavedDraft, draft_id)
    if not d or d.user_id != user.id or d.workspace_id != user.workspace_id:
        raise HTTPException(404, "Draft not found")
    return d


def _case(db: Session, user: User, case_id: int | None) -> int | None:
    if not case_id:
        return None
    c = db.get(Case, case_id)
    return c.id if c and c.workspace_id == user.workspace_id else None


def _state(raw: dict) -> dict:
    """Only small, known values: what the page needs to open the draft again."""
    keep = {}
    for k in ("forum", "tribunal", "lang", "aiUsed", "disclaimer", "logId"):
        v = raw.get(k)
        if isinstance(v, (str, int, float, bool)) or v is None:
            keep[k] = v if not isinstance(v, str) else v[:2000]
    for k in ("form", "details"):
        v = raw.get(k)
        if isinstance(v, dict):
            keep[k] = {str(a)[:40]: str(b)[:6000] for a, b in list(v.items())[:40] if isinstance(b, (str, int, float))}
    return keep


@router.get("")
def list_drafts(mode: Literal["court", "agreements", ""] = "", user: User = Depends(member), db: Session = Depends(get_db)):
    q = db.query(SavedDraft).filter(SavedDraft.user_id == user.id, SavedDraft.workspace_id == user.workspace_id)
    if mode:
        q = q.filter(SavedDraft.mode == mode)
    return [_row(d) for d in q.order_by(SavedDraft.updated_at.desc()).limit(100)]


@router.get("/{draft_id}")
def get_draft(draft_id: int, user: User = Depends(member), db: Session = Depends(get_db)):
    return _row(_own(db, user, draft_id), full=True)


@router.post("")
def create_draft(body: DraftSaveIn, user: User = Depends(member), db: Session = Depends(get_db)):
    if not body.text.strip():
        raise HTTPException(400, "The draft is empty.")
    d = SavedDraft(workspace_id=user.workspace_id, user_id=user.id, mode=body.mode, title=body.title.strip() or "Untitled draft",
                   template=body.template, case_id=_case(db, user, body.case_id), text=body.text, state=_state(body.state),
                   updated_at=datetime.utcnow())
    db.add(d)
    db.flush()
    old = (db.query(SavedDraft.id).filter(SavedDraft.user_id == user.id).order_by(SavedDraft.updated_at.desc())
           .offset(MAX_PER_USER).all())
    if old:
        db.query(SavedDraft).filter(SavedDraft.id.in_([o.id for o in old])).delete(synchronize_session=False)
    db.commit()
    return _row(d)


@router.put("/{draft_id}")
def update_draft(draft_id: int, body: DraftSaveIn, user: User = Depends(member), db: Session = Depends(get_db)):
    d = _own(db, user, draft_id)
    d.title, d.template, d.text = body.title.strip() or d.title, body.template, body.text
    d.case_id, d.state, d.updated_at = _case(db, user, body.case_id), _state(body.state), datetime.utcnow()
    db.commit()
    return _row(d)


@router.delete("/{draft_id}")
def delete_draft(draft_id: int, user: User = Depends(member), db: Session = Depends(get_db)):
    db.delete(_own(db, user, draft_id))
    db.commit()
    return {"ok": True}
