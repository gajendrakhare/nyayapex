"""Scheduled jobs (run by a systemd timer on the server, or by hand):

    python -m app.jobs causelist    # read new Supreme Court cause lists, match matters, notify
    python -m app.jobs reminders    # evening reminders: tomorrow's hearings, limitation, tasks due (once a day)
    python -m app.jobs citegraph    # rebuild the citation graph (once a day, after 10 pm: reads new judgments for up to 20 min, then rebuilds)
    python -m app.jobs corpus       # new Supreme Court judgments from the open dataset (Sundays after 8 pm, before the graph)
    python -m app.jobs hc           # new Delhi High Court judgments of this year (Saturdays after 8 pm, up to 200)
    python -m app.jobs all
"""

import json
import logging
import sys
from datetime import datetime, timedelta

from sqlalchemy.exc import IntegrityError

from .db import SessionLocal, prepare_database
from .models import AgreementDate, Case, JobRun, Task, User
from .services import access, causelist, notify, referrals

REMINDER_HOUR_IST = 17  # evening reminders go out on the first run after 5 pm
CORPUS_WEEKDAY, CORPUS_HOUR_IST = 6, 20  # Sunday evening, so that night's citation-graph rebuild links the new judgments
CORPUS_LIMIT = 400  # judgments per weekly run (about 15 minutes); the rest come the next week
# Delhi High Court: new judgments of this year from the High Court dataset, Saturday evening, keyword search only (the
# embedding model does not fit in the jobs service's memory: run embed_backfill for meaning search)
HC_WEEKDAY, HC_HOUR_IST, HC_LIMIT, HC_DB_LIMIT_GB = 5, 20, 200, 35.0  # 200 fit in the 40-minute job
LIMITATION_WARN_DAYS = (7, 3, 1, 0)
AGREEMENT_WARN_DAYS = (30, 7, 1, 0)
AGREEMENT_KIND = {"expiry": "ends", "renewal": "renewal is due", "notice": "last day for notice",
                  "lock_in": "lock-in ends", "revision": "rent/fee revision is due", "payment": "payment is due",
                  "other": "date"}


def _once_today(db, name: str, detail: dict | None = None) -> bool:
    """Claim today's run of a daily job. False if it already ran today."""
    db.add(JobRun(name=name, day=causelist.today_ist(), detail=detail or {}))
    try:
        db.commit()
        return True
    except IntegrityError:
        db.rollback()
        return False


def _ran_today(db, name: str) -> bool:
    return db.query(JobRun.id).filter(JobRun.name == name, JobRun.day == causelist.today_ist()).first() is not None


def reminders(db, force: bool = False) -> dict:
    now = datetime.now(causelist.IST)
    if not force and now.hour < REMINDER_HOUR_IST:
        return {"skipped": "before evening"}
    if not _once_today(db, "reminders"):
        return {"skipped": "already sent today"}
    today = now.date()
    tomorrow = today + timedelta(days=1)
    sent = {"hearings": 0, "limitation": 0, "tasks": 0, "agreements": 0}
    for c in db.query(Case).filter(Case.next_hearing == tomorrow):
        where = f" ({c.bench})" if c.bench else ""
        notify.notify(db, access.matter_people(db, c), f"Hearing tomorrow, {tomorrow:%d %b}: \"{c.title}\"{where}",
                      case_id=c.id, kind="reminder", link=f"/matter?id={c.id}", whatsapp=True)
        sent["hearings"] += 1
    for days in LIMITATION_WARN_DAYS:
        for c in db.query(Case).filter(Case.limitation_expiry == today + timedelta(days=days)):
            when = "TODAY" if days == 0 else f"in {days} day{'s' if days > 1 else ''} ({c.limitation_expiry:%d %b})"
            notify.notify(db, access.matter_people(db, c), f"Limitation for \"{c.title}\" expires {when}",
                          case_id=c.id, kind="limitation", link=f"/matter?id={c.id}", whatsapp=True)
            sent["limitation"] += 1
    for t in db.query(Task).filter(Task.status == "open", Task.due_date == tomorrow, Task.assignee_id.isnot(None)):
        u = db.get(User, t.assignee_id)
        c = db.get(Case, t.case_id)
        notify.notify(db, [u], f"Due tomorrow: \"{t.title}\" on \"{c.title}\"", case_id=c.id, kind="task",
                      link=f"/matter?id={c.id}", whatsapp=True)
        sent["tasks"] += 1
    for days in AGREEMENT_WARN_DAYS:
        for a in db.query(AgreementDate).filter(AgreementDate.status == "open", AgreementDate.due == today + timedelta(days=days)):
            when = "TODAY" if days == 0 else f"in {days} day{'s' if days > 1 else ''} ({a.due:%d %b %Y})"
            what = AGREEMENT_KIND.get(a.kind, "date")
            notify.notify(db, [db.get(User, a.user_id)], f"\"{a.agreement}\": {what} {when}" + (f". {a.note}" if a.note else ""),
                          kind="agreement", link="/agreements#key-dates", whatsapp=True)
            sent["agreements"] += 1
    db.commit()
    return sent


def main(argv: list[str]) -> None:
    logging.basicConfig(level=logging.WARNING)
    what = argv[0] if argv else "all"
    prepare_database()
    db = SessionLocal()
    out = {}
    try:
        if what in ("causelist", "all"):
            out["causelist"] = causelist.sync(db)
        if what in ("reminders", "all"):
            out["reminders"] = reminders(db, force="--force" in argv)
        if what in ("referrals", "all"):
            out["referrals"] = referrals.refresh(db)
        if what in ("pageviews", "all") and _once_today(db, "pageviews"):
            from .routers import page_views
            out["pageviews_purged"] = page_views.purge(db)
        now = datetime.now(causelist.IST)
        if what == "corpus" or (what == "all" and now.weekday() == CORPUS_WEEKDAY and now.hour >= CORPUS_HOUR_IST
                                and _once_today(db, "corpus")):
            from . import import_corpus

            # this year and last: the dataset adds judgments in batches, some months after they are delivered
            out["corpus"] = import_corpus.run(now.year - 1, now.year, CORPUS_LIMIT, workers=3)
        if what == "hc" or (what == "all" and now.weekday() == HC_WEEKDAY and now.hour >= HC_HOUR_IST and _once_today(db, "hc")):
            from pathlib import Path

            from . import import_hc

            import_hc.run("DHC", now.year, now.year, embed_from=now.year + 1, limit=HC_LIMIT, workers=3,
                          db_limit_gb=HC_DB_LIMIT_GB, dry_run=False, skip_file=Path.home() / "logs" / "hc_not_judgments.txt")
            out["hc"] = "Delhi High Court: this year checked"
        if what == "citegraph" or (what == "all" and now.hour >= 22 and not _ran_today(db, "citegraph")):
            from . import citegraph

            out["citegraph"] = {k: v for k, v in citegraph.build().items() if k != "top"}
            # marked only once the graph is written: a run stopped part-way (e.g. out of memory) is tried again
            _once_today(db, "citegraph", {k: v for k, v in out["citegraph"].items() if k in ("edges", "cases", "peak_memory_mb")})
    finally:
        db.close()
    print(datetime.now(causelist.IST).strftime("%Y-%m-%d %H:%M"), json.dumps(out, default=str)[:3000], flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
