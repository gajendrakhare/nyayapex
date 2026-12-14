"""Citator scorecard on known Supreme Court overrulings (python -m app.citator_eval).

Weights follow the testing scorecard: overruled 20, subsequent treatment 20, citation/paragraph 15,
bench/hierarchy 15, followed/distinguished 10, current status 10, source-backed 10.
Each golden case names a judgment, the later judgment that overruled it (or None) and words of the overruled holding.
Cases missing from the library are skipped and reported.
"""

from __future__ import annotations

import json
import sys

from .db import SessionLocal
from .models import Document
from .services import citator

# (target title words, target year, overruling title words or None, words expected in the overruled proposition)
GOLDEN = [
    ("Suresh Kumar Koushal", "2013", "Navtej Singh Johar", "377"),
    ("Kharak Singh", "1962", "Puttaswamy", "privacy"),
    ("Satish Chandra", "1954", "Puttaswamy", "privacy"),
    ("Additional District Magistrate, Jabalpur", "1976", "Puttaswamy", "21"),
    ("Arnesh Kumar", "2014", None, "41"),
    ("Lalita Kumari", "2013", None, "FIR"),
]


def find(db, words: str, yr: str | None = None) -> Document | None:
    q = db.query(Document).filter(Document.kind == "judgment", Document.workspace_id.is_(None),
                                  Document.meta["title"].as_string().ilike(f"%{words}%"))
    if yr:
        q = q.filter(Document.meta["decision_date"].as_string().like(f"{yr}%"))
    return q.order_by(Document.cited_by.desc()).first()


def main() -> None:
    db = SessionLocal()
    s = {k: [] for k in ("overruled", "treatment", "citation", "hierarchy", "fd", "status", "sourced")}
    lines = []
    for target, yr, by, words in GOLDEN:
        d = find(db, target, yr)
        if not d:
            lines.append(f"SKIP  {target} ({yr}): not in library")
            continue
        rep = citator.report(db, d)
        evs = [e for p in rep["propositions"] for e in p["treatments"]] + rep["general"]
        over = [e for e in evs if e["treatment"] == "overruled"]
        if by:
            hit = any(by.lower() in e["by"]["title"].lower() for e in over)
            s["overruled"].append(hit)
            prop_ok = any(p["status"] == "Overruled" and words.lower() in (p["proposition"] + p["quote"]).lower()
                          for p in rep["propositions"]) or any(by.lower() in e["by"]["title"].lower() for e in rep["general"] if e["treatment"] == "overruled")
            s["status"].append(prop_ok)
        else:
            s["overruled"].append(not over)  # no false overruling
            s["status"].append(not over)
        s["treatment"].append(rep["citing_total"] == 0 or len(evs) > 0)
        s["citation"].append(sum(1 for e in evs if e["page"] and (e["para"] or e["cited_paras"] or e["quote"])) / max(1, len(evs)))
        # hierarchy: no accepted overruling by a lower court, smaller/equal bench or earlier judgment
        bad = [e for e in over if not (e["rule"] or "").startswith(("Decided by", "A bench of")) or "cannot" in (e["rule"] or "")]
        s["hierarchy"].append(not bad and (rep["judgment"]["bench"] is not None))
        s["fd"].append(any(e["treatment"] in ("followed", "applied", "approved", "distinguished", "explained") for e in evs)
                       if rep["citing_total"] > 2 else True)
        s["sourced"].append(all(e["quote"] or e["treatment"] == "mentioned" for e in evs) and all(p["quote"] for p in rep["propositions"]))
        lines.append(f"{'OK  ' if s['status'][-1] else 'MISS'}  {target} ({yr}) bench={rep['judgment']['bench']} "
                     f"props={len(rep['propositions'])} cited_by={rep['citing_total']} read={rep['citing_read']} "
                     f"overruled_by={[e['by']['title'][:40] for e in over]} "
                     f"statuses={[p['status'] for p in rep['propositions']]}")
    w = {"overruled": 20, "treatment": 20, "citation": 15, "hierarchy": 15, "fd": 10, "status": 10, "sourced": 10}
    total = 0.0
    print("\n".join(lines))
    for k, weight in w.items():
        vals = [float(v) for v in s[k]]
        sc = (sum(vals) / len(vals)) if vals else 0.0
        total += sc * weight
        print(f"{k:10s} {sc * 100:5.0f}%  x{weight}")
    print(f"SCORE {total:.0f}/100")
    json.dump({"lines": lines, "score": round(total)}, sys.stderr)


if __name__ == "__main__":
    main()
