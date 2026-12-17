"""Checks the two blind review files. Called by check_plan.py; the questions are in reviews/REVIEWS.md."""
import re

from plan_shape import name_re
from turn_checks import ad_mentions
from what_checks import review_what

DRAG = re.compile(r"\b(drag\w*|slow\w*|stall\w*|pause\w*|stopp?\w*)\b", re.I)

NO_DRAG = re.compile(r"\b(?:nothing|never|nowhere|not|no|\w+n't)\s+(?:\w+\s+){0,2}?(?:drag|slow|stall|pause|stop)\w*", re.I)


def filled(v):
    return v not in (None, "", [], {})


def clean_review(doc, gate):
    """Answers and recap as text, so a wrongly shaped file gives a FAIL line instead of a crash."""
    ok = isinstance(doc, dict) and isinstance(doc.get("answers"), dict)
    gate(ok, "review: the file is {answers: {question: text}}")
    ans = doc["answers"] if ok else {}
    recap = doc.get("recap") if isinstance(doc, dict) else None
    return {"recap": recap if isinstance(recap, str) else "", "answers": {k: v if isinstance(v, str) else "" for k, v in ans.items()}}


def check_review(doc, first, last, gate, report, must_no=(), must_yes=(), recall=None, brief=None):
    ans = doc.get("answers", {})
    missing = [str(q) for q in range(first, last + 1) if not filled(ans.get(str(q)))]
    gate(not missing, f"review {first} to {last}: all answered" + (f" (missing {', '.join(missing)})" if missing else ""))
    for q in must_no:
        a = (ans.get(str(q)) or "").strip().lower()
        gate(re.match(r"no\b", a) is not None, f"review q{q}: answer is no ('{a[:60]}')")
    for q in must_yes:
        a = (ans.get(str(q)) or "").strip().lower()
        gate(re.match(r"yes\b", a) is not None, f"review q{q}: answer is yes ('{a[:60]}')")
    if recall:
        gate(name_re(recall).search(ans.get("72") or "") is not None,
             f"review q72: the viewer recalled the brand name '{recall}'")
        review_what(ans, brief or {}, gate, report)
        if re.match(r"\s*no\b", ans.get("60") or "", re.I) and DRAG.search(NO_DRAG.sub("", re.sub(r"^\s*no\b[,. ]*", "", ans["60"], flags=re.I))):
            report("WARN", "review q60: no stop for the brand, but read the answer for a slow part elsewhere (PACE.md)")
        recap = doc.get("recap") or ""
        report("INFO", f"review: unprompted recap {'names' if name_re(recall).search(recap) else 'does not name'} the brand")
        ad_mentions(ans, recap, report)
