"""Where the video came from, is our version really better, and does something new keep happening (17 Dec 2026).

Called by check_plan.py. Rules: knowledge/NEW-VIDEOS.md, BETTER.md, PACE.md.
"""
import re

from idea_checks import text, texts
from plan_shape import num

ORIGINS = ("existing video", "scouted", "script")
RHYTHM_S = 3.0


def check_versions(p, gate, report):
    origin = p.get("origin")
    gate(origin in ORIGINS, f"origin: one of {', '.join(ORIGINS)}")
    gate((origin == "existing video") == bool(p.get("source_video")),
         "origin: 'existing video' and source_video go together")
    scout = p.get("scout") if isinstance(p.get("scout"), dict) else {}
    if origin == "scouted" or scout:
        check_scout(scout, gate, report)
    check_comparisons(p, gate, report)
    check_pace(p, scout, gate, report)


def check_scout(scout, gate, report):
    models = [m for m in texts(scout.get("models"), 2) if re.search(r"https?://\S+", m) and re.search(r"\d", re.sub(r"https?://\S+", "", m))]
    gate(bool(models), "scout: at least one model video, each a link plus its numbers")
    for k in ("engine", "recipe"):
        gate(text(scout.get(k), 4), f"scout: {k} is filled")
    rows = [r for r in scout.get("locked") if isinstance(r, dict)] if isinstance(scout.get("locked"), list) else []
    good = {r["what"].strip() for r in rows if text(r.get("what"), 2) and text(r.get("kept"), 2)}
    gate(len(good) >= 3, f"scout: {len(good)} locked things, each with how the script keeps it (at least 3)")
    gate(scout.get("rhythm_s") is None or (num(scout["rhythm_s"]) and scout["rhythm_s"] > 0),
         "scout: rhythm_s is a number of seconds, or null")
    if num(scout.get("rhythm_s")) and scout["rhythm_s"] > 6:
        report("WARN", f"scout: rhythm_s {scout['rhythm_s']} is slow for a Short; check it against the model")


def check_comparisons(p, gate, report):
    """Each round: the champion against one challenger, at least 3 fresh judges, both reading orders, majority wins."""
    rounds = p.get("comparisons")
    rounds = [r for r in rounds if isinstance(r, dict)] if isinstance(rounds, list) else []
    scripts = [r for r in rounds if r.get("stage") == "script"]
    gate(len(scripts) == len(rounds), "better: comparisons holds script rounds only (stage: script)")
    gate(1 <= len(scripts) <= 2, f"better: {len(scripts)} script comparison(s) (1 or 2; BETTER.md)")
    champion = None
    for n, r in enumerate(scripts, 1):
        a, b, win = r.get("champion"), r.get("challenger"), r.get("winner")
        names = text(a) and text(b) and a != b
        gate(names and win in (a, b), f"better: round {n} names a champion, a challenger and a winner of the two")
        judges = [j for j in r.get("judges") if isinstance(j, dict)] if isinstance(r.get("judges"), list) else []
        votes = [j.get("pick") for j in judges if names and j.get("pick") in (a, b)]
        gate(len(votes) >= 3 and len(votes) == len(judges), f"better: round {n} has {len(votes)} valid votes (at least 3)")
        gate({a, b} == {str(j.get("read_first")) for j in judges} if names else False,
             f"better: round {n} was read in both orders")
        gate(bool(votes) and votes.count(win) * 2 > len(votes), f"better: round {n}, the winner has the majority")
        gate(text(r.get("kept_from_loser"), 2), f"better: round {n} says what was taken from the loser, or why nothing")
        if champion is not None:
            gate(a == champion, f"better: round {n} starts from the winner of the round before")
        champion = win
    gate(bool(champion) and p.get("version") == champion, "better: this plan is the version that won")
    if scripts and len(scripts) == 1:
        report("WARN", "better: one round only; a third version made from the best of both was not tried")


def check_pace(p, scout, gate, report):
    beats = sorted(p.get("beats") or [], key=lambda x: x["start_s"])
    dur = p.get("duration_s") or 0
    story_end = min((p.get("end_card") or {}).get("at_s") or dur, dur)
    times, lazy = [0.0], []
    for x in beats:
        got = x.get("changes_s") if isinstance(x.get("changes_s"), list) else []
        ok = [t for t in got if num(t) and x["start_s"] <= t <= x["end_s"]]
        if len(ok) != len(got) or not (ok or text(x.get("hold"), 3) or x["start_s"] >= story_end):
            lazy.append(x["start_s"])
        times += ok
    edit, kind = bool(p.get("source_video")), str((p.get("idea") or {}).get("video_type") if isinstance(p.get("idea"), dict) else "").lower()
    gate(not lazy, "pace: every beat lists the seconds something new happens (changes_s), or a hold with why"
         + (f" (missing or wrong at {lazy} s)" if lazy else ""), warn_only=edit)
    holds = [(x["start_s"], x["end_s"]) for x in beats if text(x.get("hold"), 3)]
    gate(len(holds) <= 1 or kind == "cause", f"pace: {len(holds)} holds (at most 1, more in a cause video)", warn_only=edit)
    pay = p["payoff"]["at_s"]
    for a, c in holds:
        if c - a > 3.5 and not a <= pay <= c:
            report("WARN", f"pace: the hold at {a} s runs {c - a:.0f} s and is not the payoff")
    limit = scout["rhythm_s"] if num(scout.get("rhythm_s")) and scout["rhythm_s"] > 0 else RHYTHM_S
    times = sorted(t for t in times if t <= story_end) + [story_end]
    slow = [a for a, c in zip(times, times[1:]) if c - a > limit * 1.35
            and not any(h[0] < c and a < h[1] for h in holds)]
    if slow:
        report("WARN", f"pace: nothing new for more than {limit * 1.35:.1f} s after {slow} s; add a change or cut the beat (PACE.md)")
