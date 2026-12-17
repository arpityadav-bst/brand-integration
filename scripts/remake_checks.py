"""Checks added by the research sweep of 17 Dec 2026: light weave checks, and remakes of an existing video.

Called by check_plan.py. The rules are in knowledge/PRINCIPLES.md and knowledge/REMAKES.md.
"""
from plan_shape import name_re, norm

STYLE_KEYS = ("cast", "sets", "look", "camera", "captions", "voice", "sound")
JOBS = {"proof": 3, "argued over": 3, "tool": 2, "in hand": 2, "set dressing": 1, "spoken line": 2}
FORMATS = ("in story", "audio mention", "creator")
ROUTES = ("edit", "patch", "remake")
ACTIONS = ("keep", "detail", "change", "cut", "add")


def text(v):
    return isinstance(v, str) and bool(v.strip())


def check_weave(p, brand_claims, gate, report):
    """One message, a story that stands without the brand, and air between brand moments."""
    fmt = p.get("format", "in story")
    gate(fmt in FORMATS, f"format: '{fmt}' is one of {', '.join(FORMATS)} (FORMATS.md)")
    if fmt == "audio mention":
        gate(p.get("level") in (1, 2), "format: an audio mention is level 1 or 2")
        check_audio(p, gate)
    if fmt in FORMATS[1:]:
        report("WARN", f"format: '{fmt}' is not yet proven on blind viewers; say so in the report")
    gate(text(p.get("message")), "message: the one thing the product does, as a viewer would repeat it")
    off = p.get("name_off_test") if isinstance(p.get("name_off_test"), dict) else {}
    gate(off.get("good_story") is True and text(off.get("why")),
         "name-off test: with the brand name and logo covered it is still a story worth watching")
    beats = p.get("beats") or []
    if beats and all((x.get("brand") or "").strip() for x in beats):
        report("WARN", "beats: the brand is in every beat; leave some with none (PRINCIPLES.md, Glimpses)")
    if brand_claims > 1:
        report("WARN", f"end card: {brand_claims} claims; keep one, information makes people share less")


def check_audio(p, gate):
    """An audio mention: the name said exactly once, in the first_named beat, by 60% of runtime."""
    brand_re, ns, dur = name_re(p.get("brand")), p["first_named"]["at_s"], p["duration_s"]
    said = [(x, len(brand_re.findall(x.get("spoken") or ""))) for x in p.get("beats") or []]
    hits = [x for x, n in said if n]
    gate(sum(n for _, n in said) == 1 and hits[0]["start_s"] - 0.05 <= ns <= hits[0]["end_s"],
         "audio mention: the name is said exactly once, in the beat holding first_named.at_s")
    gate(0.35 * dur <= ns <= 0.60 * dur, f"audio mention: said at {ns} s, between 35% and 60% of runtime")


def check_remake(p, gate, report):
    """Only when source_video is filled: same style, a real slot, few beats changed."""
    src = p.get("source_video")
    if not src:
        return
    if not isinstance(src, dict):
        gate(False, "remake: source_video is an object (or null when there is no existing video)")
        return
    style = src.get("style") if isinstance(src.get("style"), dict) else {}
    gate(src.get("route") in ROUTES, f"remake: route is one of {', '.join(ROUTES)} (REMAKES.md, section 1)")
    missing = [k for k in STYLE_KEYS if not text(style.get(k))]
    gate(text(src.get("ref")) and text(src.get("how_made")), "remake: source_video has ref and how_made")
    gate(not missing, "remake: style sheet complete" + (f" (missing {', '.join(missing)})" if missing else ""))

    slot = p.get("slot") if isinstance(p.get("slot"), dict) else {}
    job = slot.get("job")
    gate(job in JOBS and text(slot.get("before")) and text(slot.get("after")),
         f"remake: slot job '{job or ''}' is one of {', '.join(JOBS)}, with before and after")
    if job in JOBS and isinstance(p.get("level"), int) and p["level"] > JOBS[job] and p["level"] != 4:
        report("WARN", f"remake: level {p['level']} is deeper than a '{job}' slot usually carries")

    rows = p.get("beat_map") if isinstance(p.get("beat_map"), list) else []
    bad = [i for i, r in enumerate(rows) if not (isinstance(r, dict) and r.get("action") in ACTIONS)]
    gate(bool(rows) and not bad, f"remake: beat_map filled, every action is one of {', '.join(ACTIONS)}"
         + (f" (rows {bad})" if bad else ""))
    if rows and not bad:
        moved = sum(r["action"] in ("change", "cut", "add") for r in rows)
        kept = len(rows) - moved
        gate(kept > 0, "remake: some original beats are kept")
        if moved > len(rows) / 2:
            report("WARN", f"remake: {moved} of {len(rows)} beats changed, cut or added; that is a new video,"
                           " not a remake")


def count_card_claims(card, allowed):
    """How many provable claims the end card carries."""
    plain = norm(card or "")
    return sum(1 for c in allowed if c and c in plain)
