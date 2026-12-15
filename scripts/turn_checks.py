"""Checks for how the turn is staged and for stale seat-B answers (turn-staging test, 15 Dec 2026).

Called by check_plan.py. The rule is in knowledge/PRINCIPLES.md, "Stage the turn as action".
"""
import re

NUM_RE = re.compile(r"\d+(?:\.\d+)?")


def check_turn(p, gate, report):
    carried = (p.get("turn") or {}).get("carried_by")
    gate(carried == "action",
         f"turn: carried by action, not by a screen to read or the narrator (turn.carried_by is '{carried or ''}')")

    # Seat-B answer 28 must still name the second the brand is first named (stale after a re-cut).
    ns = (p.get("first_named") or {}).get("at_s")
    a28 = str((p.get("answers") or {}).get("28") or "")
    if ns is not None and a28:
        if not any(abs(float(n) - ns) <= 0.5 for n in NUM_RE.findall(a28)):
            report("WARN", f"answers: 28 does not mention the first-named second ({ns} s); re-read the answers"
                           " after any re-cut")
