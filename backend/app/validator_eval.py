"""Precedent Validator scorecard on a gold set of known Supreme Court judgments (python -m app.validator_eval).

Zero tokens: it runs the validator itself (routers.research.validate_precedent) on each judgment's own citation and
compares the status with what is known:
  * "overruled": overruled, in whole or on the point, by a later and larger bench (the overruling judgment is named);
  * "good": good law, often cited, never overruled.
Scores: an overruled case caught as Overruled is a hit, as Doubtful / Mixed a partial hit; a good-law case shown as
Overruled is a false alarm (the worst error). Cases not in the library are skipped and listed.
"""

from __future__ import annotations

import json
import sys

from .db import SessionLocal
from .models import Document

# (title words, decision year, expected, overruled by)
GOLD = [
    ("Additional District Magistrate, Jabalpur", "1976", "overruled", "K.S. Puttaswamy v. Union of India (2017)"),
    ("Golak Nath", "1967", "overruled", "Kesavananda Bharati v. State of Kerala (1973)"),
    ("Suresh Kumar Koushal", "2013", "overruled", "Navtej Singh Johar v. Union of India (2018)"),
    ("Sowmithri Vishnu", "1985", "overruled", "Joseph Shine v. Union of India (2018)"),
    ("Safdar Jung Hospital", "1970", "overruled", "Bangalore Water Supply v. A. Rajappa (1978)"),
    ("Hospital Mazdoor Sabha", "1960", "good", None),  # approved in Bangalore Water Supply
    ("P.V. Narasimha Rao", "1998", "overruled", "Sita Soren v. Union of India (2024)"),
    ("E.V. Chinnaiah", "2004", "overruled", "State of Punjab v. Davinder Singh (2024)"),
    ("N.N. Global Mercantile", "2023", "overruled", "In re Interplay between Arbitration Agreements and Stamp Act (2023)"),
    ("Kharak Singh", "1962", "overruled", "K.S. Puttaswamy v. Union of India (2017), on privacy"),
    ("M. P. Sharma", "1954", "overruled", "K.S. Puttaswamy v. Union of India (2017), on privacy"),
    ("Surya Dev Rai", "2003", "overruled", "Radhey Shyam v. Chhabi Nath (2015), on Article 227"),
    ("Maneka Gandhi", "1978", "good", None),
    ("Kesavananda Bharati", "1973", "good", None),
    ("Puttaswamy", "2017", "good", None),
    ("Arnesh Kumar", "2014", "good", None),
    ("Lalita Kumari", "2013", "good", None),
    ("Bachan Singh", "1980", "good", None),
    ("D.K. Basu", "1996", "good", None),
    ("Vishaka", "1997", "good", None),
    ("S.R. Bommai", "1994", "good", None),
    ("Bhajan Lal", "1990", "good", None),
    ("Satender Kumar Antil", "2022", "good", None),
    ("Navtej Singh Johar", "2018", "good", None),
    ("Shayara Bano", "2017", "good", None),
]


def find(db, words: str, year: str) -> Document | None:
    q = db.query(Document).filter(Document.kind == "judgment", Document.workspace_id.is_(None),
                                  Document.meta["title"].as_string().ilike(f"%{words}%"))
    hits = [d for d in q.limit(50) if ((d.meta or {}).get("forum") or "SC") == "SC"]
    exact = [d for d in hits if ((d.meta or {}).get("decision_date") or "")[:4] in (year, str(int(year) - 1), str(int(year) + 1))]
    exact.sort(key=lambda d: -(d.cited_by or 0))
    return exact[0] if exact else None


def run() -> dict:
    from .routers.research import PrecedentQuery, validate_precedent

    class Reader:  # the validator only needs a workspace for private documents; the library is public
        id, workspace_id = 0, -1

    db = SessionLocal()
    rows, skipped = [], []
    for words, year, expected, by in GOLD:
        d = find(db, words, year)
        cite = d and ((d.meta or {}).get("neutral_citation") or (d.meta or {}).get("scr_citation"))
        if not cite:
            skipped.append(f"{words} ({year})")
            continue
        r = validate_precedent(PrecedentQuery(query=cite), Reader(), db)
        status = r["status"]
        if expected == "overruled":
            score = "hit" if status == "Overruled" else "partial" if status in ("Doubtful", "Mixed") else "miss"
        else:
            score = "false alarm" if status == "Overruled" else "warning" if status in ("Doubtful", "Mixed") else "ok"
        rows.append({"case": (d.meta or {}).get("title", "")[:60], "citation": cite, "expected": expected, "status": status,
                     "score": score, "citing": r.get("citing_documents"), "overruled_by": by})
    db.close()
    over = [r for r in rows if r["expected"] == "overruled"]
    good = [r for r in rows if r["expected"] == "good"]
    return {
        "overruled_caught": f"{sum(r['score'] == 'hit' for r in over)} of {len(over)}"
                            f" (+{sum(r['score'] == 'partial' for r in over)} as Doubtful / Mixed)",
        "good_law_false_alarms": f"{sum(r['score'] == 'false alarm' for r in good)} of {len(good)}"
                                 f" ({sum(r['score'] == 'warning' for r in good)} shown as Doubtful / Mixed)",
        "rows": rows, "not_in_library": skipped,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=1, ensure_ascii=False))
    sys.exit(0)
