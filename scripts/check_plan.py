"""Gate for a brand integration plan (and, after the edit, its two blind reviews).

Usage:
  python check_plan.py <plan.json> --brief <brief.json>
      [--retention <curve.csv>] [--viewer <review_viewer.json>] [--marketing <review_marketing.json>]

curve.csv: two columns, second,percent (a real audience-retention curve; never invent one).
Prints one line per check and ends with RESULT: PASS or RESULT: FAIL (exit code 1 on FAIL).
The rules behind every gate are in knowledge/PRINCIPLES.md.
"""
import argparse
import csv
import json
import os
import re
import sys

from idea_checks import check_idea
from plan_shape import name_re, norm, valid_types
from remake_checks import check_remake, check_weave, count_card_claims
from screen_checks import check_screens
from final_checks import check_final
from review_checks import check_review, clean_review
from turn_checks import check_claims, check_turn
from version_checks import check_versions
from what_checks import check_what_and_opening, kind_line, shown_early

EM_DASH = chr(0x2014)
URL_RE = re.compile(r"https?://|www\.|\b[\w-]+\.(com|ai|org|net|io|co|app|in|us|uk)\b", re.I)
PITCH_RE = re.compile("[$\u00a3\u20ac\u20b9]\\s?\\d|\\brs\\.?\\s?\\d|\\d+\\s?% off|\\bdiscount|link in bio|promo code|"
                      "coupon|\\bon sale\\b|\\bsale (?:ends|price)", re.I)
WEB_RE = re.compile(r"(https?://)?(www\.)?[\w-]+(\.[\w-]+)*\.[a-z]{2,}(/\S*)?", re.I)
URL_TAIL = re.compile(r"\s*[|,:]?\s+(?:https?://)?(?:www\.)?[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}(?:/\S*)?$", re.I)
TURN_GATE = 0.60      # the turn must come by 60% of runtime
TURN_IDEAL = (0.35, 0.55)
LEVELS = {1: "in the set", 2: "a prop", 3: "the plot device", 4: "a character"}

results = []
BASE = "."  # folder of the brief; identity logo paths are relative to it


def report(status, msg):
    results.append(status)
    print(f"{status:4} {msg}")


def gate(ok, msg, warn_only=False):
    report("PASS" if ok else ("WARN" if warn_only or msg.startswith("pace:") else "FAIL"), msg)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)


def filled(v):
    return v not in (None, "", [], {})


def check_brief(b):
    need = ["brand", "product_action", "problem_before", "change_after", "takeaway",
            "recognition_asset", "natural_home", "use_situation", "max_level", "next_action"]
    missing = [k for k in need if not filled(b.get(k))]
    gate(not missing, "brief: core intake answered" + (f" (missing: {', '.join(missing)})" if missing else ""))
    gate(b.get("max_level") in LEVELS, "brief: max_level is 1 to 4")
    gate(isinstance(b.get("provable_claims"), list), "brief: provable_claims is a list (empty means no claims allowed)")
    ident = b.get("identity") or {}
    if ident:
        hexes = [c.get("hex", "") for c in ident.get("colours", []) if c.get("hex")]
        gate(all(re.fullmatch(r"#[0-9A-Fa-f]{6}", h) for h in hexes), "brief: identity colours are #RRGGBB hex")
        logos = [lg.get("path") for lg in ident.get("logos", []) if lg.get("path")]
        missing = [lp for lp in logos if not os.path.exists(os.path.join(BASE, lp))]
        gate(not missing, "brief: identity logo files exist" + (f" (missing: {missing})" if missing else ""))
    if b.get("assumed"):
        report("WARN", f"brief: assumed, not confirmed by the brand: {', '.join(b['assumed'])}")


def check_plan(p, b):
    dur = p.get("duration_s") or 0
    hook = p.get("hook_end_s", 3)
    level = p.get("level")
    anchor, turn, named = p.get("anchor", {}), p.get("turn", {}), p.get("first_named", {})
    payoff, echo = p.get("payoff", {}), p.get("echo", {})

    gate(dur > hook > 0, f"plan: duration {dur} s and hook end {hook} s are set")
    gate(norm(p.get("brand")) == norm(b.get("brand")), f"plan: brand '{p.get('brand')}' matches the brief's '{b.get('brand')}'")
    gate(level in LEVELS, f"plan: level {level} ({LEVELS.get(level, '?')})")
    gate(level in LEVELS and level <= b.get("max_level", 4),
         f"plan: level {level} is within the brand's max_level {b.get('max_level')}")
    if level == 1:
        report("WARN", "plan: level 1 alone gives the weakest recall; go deeper if the brand allows")
    gate(filled(p.get("level_reason")) and filled(p.get("pattern")), "plan: level_reason and pattern given")

    # Anchor: seen early
    fs = anchor.get("first_seen_s")
    gate(filled(anchor.get("asset")), "anchor: the asset is named")
    gate(fs is not None and fs <= hook,
         f"anchor: '{anchor.get('asset', '')}' seen at {fs} s, inside the hook (by {hook} s)",
         warn_only=True)  # when something happens, how long it lasts and how the story is cut is craft: advice, never a stop (24 Dec 2026)
    gate(anchor.get("addressed_in_hook") is False, "anchor: not addressed inside the hook", warn_only=True)

    # Name: said late, never inside the hook
    ns = named.get("at_s")
    gate(ns is not None and ns >= hook, f"name: first written or said at {ns} s, after the hook", warn_only=True)
    gate(filled(named.get("how")), "name: how it is first named is described")

    # Turn: the story turns on the product, by 60% of runtime
    ts = turn.get("at_s")
    if ts is not None and dur:
        frac = ts / dur
        gate(frac <= TURN_GATE and ts >= hook, f"turn: at {ts} s ({frac:.0%} of runtime), usually by {TURN_GATE:.0%}", warn_only=True)
        if not TURN_IDEAL[0] <= frac <= TURN_IDEAL[1]:
            report("WARN", f"turn: {frac:.0%} is outside the ideal {TURN_IDEAL[0]:.0%} to {TURN_IDEAL[1]:.0%}")
    else:
        gate(False, "turn: at_s is set")
    gate(filled(turn.get("what")), "turn: what the product does is described")
    gate(ns >= ts - 0.5, f"name: first named at {ns} s, at or after the turn ({ts} s)", warn_only=True)
    if ns > ts + 5:
        report("WARN", f"name: first named {ns - ts:.1f} s after the turn; name it at the turn")

    # Payoff and echo
    role = payoff.get("brand_role")
    need_role = ("caused",) if (level or 0) >= 3 else ("caused", "present")
    audio = p.get("format") == "audio mention"
    gate(audio or role in need_role, f"payoff: brand role is '{role}' (level {level} needs {' or '.join(need_role)})")
    ps = payoff.get("at_s")
    gate(ps > ts, f"payoff: at {ps} s, after the turn ({ts} s)")
    es = echo.get("at_s")
    story_end = (p.get("end_card") or {}).get("at_s") or dur
    gate(audio or filled(echo.get("what")) and es >= max(ts, ps) and es >= 0.85 * story_end and es < story_end,
         f"echo: at {es} s, after the payoff and in the last 15% of the story (before the end card at {story_end} s)", warn_only=True)

    check_idea(p, gate, report)
    check_versions(p, gate, report)

    # Beats: cover the runtime, never pause the story for the brand, no brand focus in the hook
    card_at = (p.get("end_card") or {}).get("at_s") or dur
    beats = sorted(p.get("beats", []), key=lambda x: x.get("start_s", 0))
    gate(len(beats) >= 4, f"beats: {len(beats)} beats (usually at least 4)", warn_only=True)
    if beats:
        gaps = [(a["end_s"], c["start_s"]) for a, c in zip(beats, beats[1:]) if abs(c["start_s"] - a["end_s"]) > 0.05]
        cover = beats[0]["start_s"] <= 0.05 and abs(beats[-1]["end_s"] - dur) <= 0.5 and not gaps
        gate(cover, "beats: cover 0 to duration with no gaps" + (f" (gaps at {gaps})" if gaps else ""))
    long_focus = [x["start_s"] for x in beats if x.get("brand_focus") and x["end_s"] - x["start_s"] > 3.0]
    if long_focus:
        report("WARN", f"beats: brand-focus beat longer than 3 s at {long_focus} s; viewers read it as an ad break")
    pauses = [x["start_s"] for x in beats if x.get("brand_focus") and not x.get("story_moves") and x["start_s"] < card_at]
    gate(not pauses, "beats: the story never pauses for the brand" + (f" (pauses at {pauses} s)" if pauses else ""))
    early = [x["start_s"] for x in beats if x.get("brand_focus") and x.get("start_s", 0) < hook]
    gate(not early, "beats: no brand focus inside the hook" + (f" (at {early} s)" if early else ""), warn_only=True)
    brand_re = name_re(p.get("brand"))
    if brand_re:
        said = [x["start_s"] for x in beats if brand_re.search(x.get("spoken") or "")]
        shown = [x["start_s"] for x in beats if brand_re.search(x.get("caption") or "") and not shown_early(p, x)]
        gate(not [s for s in said + shown if s < hook], "beats: brand name not spoken or captioned inside the hook", warn_only=True)
        before = [x["start_s"] for x in beats if x["end_s"] <= (ns or 0) - 0.05
                  and brand_re.search(f"{x.get('spoken') or ''} {'' if shown_early(p, x) else x.get('caption') or ''}")]
        gate(ns is None or not before, f"beats: brand name not spoken or captioned before first_named ({ns} s)"
             + (f" (at {before} s)" if before else ""), warn_only=True)
        times = sum(len(brand_re.findall(x.get("spoken") or "")) for x in beats)
        gate(times <= 1, f"beats: brand name spoken {times} times (usually once, by a character)", warn_only=True)
    no_notes = [x["start_s"] for x in beats if x.get("brand") and not x.get("shot_note")]
    gate(not no_notes, "beats: every brand beat has a shot note for the render skill")
    price_ok = str(p.get("pattern", "")).strip().startswith("8")
    pitch = [x["start_s"] for x in beats if PITCH_RE.search(f"{x.get('spoken') or ''} {x.get('caption') or ''}")]
    gate(price_ok or not pitch, "beats: no price, discount or 'link in bio' inside the story"
         + (f" (at {pitch} s)" if pitch else ""))

    # Claims: the plan's list, the end card and every spoken line
    allowed = {norm(c) for c in (b.get("provable_claims") or [])}
    bad = [c for c in (p.get("claims") or []) if norm(c) not in allowed]
    gate(not bad, "claims: every listed claim is in the brief's provable_claims" + (f" (not proven: {bad})" if bad else ""))
    card = (p.get("end_card") or {}).get("text") or ""
    card_lines = [URL_TAIL.sub("", s).strip(" .!?|,:") for s in re.split(r"(?<=[.!?])\s+|\n", card)]
    card_lines = [s for s in card_lines if norm(s) and not WEB_RE.fullmatch(s.strip())
                  and (not brand_re or brand_re.sub("", s).strip(" ,:.!?"))]
    loose = [s.strip() for s in card_lines if norm(s) not in allowed and not kind_line(s, b, p)]
    gate(not loose, "end card: every line besides the brand name is a provable claim word for word"
         + (f" (not in provable_claims: {loose})" if loose else ""))
    if PITCH_RE.search(card):
        report("WARN", "end card: carries a price or offer; only if the brand asked for it")
    check_claims(p, b, gate, report)
    gate(all(filled(c.get("what")) and filled(c.get("why")) for c in p.get("changes_to_story") or []),
         "changes to the story: each has what and why")
    gate(filled(p.get("comment_bait")), "comment bait: the comment we expect is written down")
    ans = p.get("answers", {})
    missing = [str(q) for q in range(26, 51) if not filled(ans.get(str(q)))]
    gate(not missing, "seat B: questions 26 to 50 answered" + (f" (missing {', '.join(missing)})" if missing else ""))

    # Copy rules
    copy = f"{p.get('title', '')} {p.get('description', '')}"
    gate(not URL_RE.search(copy), "copy: no URL in the title or description")
    gate(not (brand_re and brand_re.search(str(p.get("title", "")))), "copy: no brand name in the title")
    text = " ".join(strings(p)).lower()
    hits = [t for t in b.get("no_go") or [] if t and t.lower() in text]
    if hits:
        report("WARN", f"no-go: plan mentions {hits}; check it is not shown the way the brand forbids")
    check_screens(p, gate, report)
    check_turn(p, gate, report)
    check_weave(p, count_card_claims(card, allowed), gate, report)
    check_remake(p, gate, report)
    check_what_and_opening(p, b, gate, report)
    return {"anchor": fs, "turn": ts, "name": ns, "echo": es}


def check_retention(path, moments):
    pts = []
    with open(path, encoding="utf-8") as f:
        for row in csv.reader(f):
            try:
                pts.append((float(row[0]), float(row[1])))
            except (ValueError, IndexError):
                continue
    pts.sort()
    if not pts:
        gate(False, "retention: curve has rows of second,percent")
        return

    def at(s):
        if s <= pts[0][0]:
            return pts[0][1]
        for (s0, v0), (s1, v1) in zip(pts, pts[1:]):
            if s0 <= s <= s1:
                return v0 + (v1 - v0) * (s - s0) / (s1 - s0 or 1)
        return pts[-1][1]

    for name, s in moments.items():
        if s is not None:
            report("INFO", f"retention: {at(s):.0f}% of viewers still watching at the {name} ({s} s)")
    half = next((s for s, v in pts if v <= 50), None)
    if half is not None and moments.get("turn") is not None:
        gate(moments["turn"] <= half, f"retention: the turn comes before half the viewers have left ({half} s)")


def review(path, first, last, **kw):
    doc = clean_review(load(path), gate)
    check_review(doc, first, last, gate, report, **kw)
    gate(not any(EM_DASH in s for s in strings(doc)), f"review {first} to {last}: no em dashes")
    return doc["answers"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--brief", required=True)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap.add_argument("--retention")
    ap.add_argument("--viewer")
    ap.add_argument("--marketing")
    ap.add_argument("--final", action="store_true", help="is the video really done? needs --viewer, --marketing and --video")
    ap.add_argument("--video", help="the finished video, for --final")
    a = ap.parse_args()
    global BASE
    BASE = os.path.dirname(os.path.abspath(a.brief))
    plan, brief = load(a.plan), load(a.brief)
    for label, obj in (("plan", plan), ("brief", brief)):
        gate(not any(EM_DASH in s for s in strings(obj)), f"{label}: no em dashes")
    shape = valid_types(plan, brief)
    for e in shape:
        report("FAIL", f"shape: {e}")
    if shape:
        print(f"RESULT: FAIL ({results.count('FAIL')} fail, fix the shape first)")
        sys.exit(1)
    check_brief(brief)
    moments = check_plan(plan, brief)
    if a.retention:
        check_retention(a.retention, moments)
    seen = {}
    if a.viewer:
        seen["viewer"] = review(a.viewer, 51, 75, must_no=(54, 60, 68), recall=plan.get("brand"), brief=brief)
    if a.marketing:
        seen["marketing"] = review(a.marketing, 76, 100, must_yes=(96, 97))
    if a.final:
        check_final(plan, brief, a, seen, gate, report)
    failed = results.count("FAIL")
    print(f"RESULT: {'PASS' if not failed else 'FAIL'} ({failed} fail, {results.count('WARN')} warn)")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
