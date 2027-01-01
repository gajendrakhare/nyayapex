"""Which pages members open, so the team can see where people get stuck (see models.PageView).

Only the path is kept, cut to known app pages; ids and search text in the query string never reach the server.
One view per person per page per 10 minutes, so reloads are not counted twice.
"""

import re
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..auth import current_user
from ..db import get_db
from ..models import PageView, User

router = APIRouter(prefix="/api/page-views", tags=["usage"])
PATH_RE = re.compile(r"^/[a-z0-9\-/]{0,79}$")
KEEP_DAYS = 180
GAP = timedelta(minutes=10)


class ViewIn(BaseModel):
    path: str = Field(max_length=200)


@router.post("", status_code=204)
def record(body: ViewIn, user: User = Depends(current_user), db: Session = Depends(get_db)) -> None:
    path = body.path.split("?", 1)[0].split("#", 1)[0].rstrip("/").lower() or "/"
    if not PATH_RE.match(path[:80]):
        return None
    path = re.sub(r"/\d+(?=/|$)", "/:id", path)[:80]  # never keep record numbers
    recent = db.query(PageView.id).filter(PageView.user_id == user.id, PageView.path == path,
                                          PageView.created_at >= datetime.utcnow() - GAP).first()
    if recent:
        return None
    db.add(PageView(user_id=user.id, path=path, account_type=user.workspace.type if user.workspace else ""))
    db.commit()
    return None


def purge(db: Session) -> int:
    """Called by the nightly job."""
    n = db.query(PageView).filter(PageView.created_at < datetime.utcnow() - timedelta(days=KEEP_DAYS)).delete()
    db.commit()
    return n
