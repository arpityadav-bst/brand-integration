"""Checks added 17 Dec 2026: the campaign goal, the opening, "what is it?", invented things, and what already works.

Called by check_plan.py. Rules: OPENINGS.md, WHAT-IT-IS.md and ALREADY-WORKING.md in knowledge/. A brief without campaign_goal is from
before this date: it gets one WARN and the new blocks are checked only when they are filled.
"""
import re

from plan_shape import name_re, norm, num

PROVISIONAL = True  # 73b and invented things only warn until they have held on three more videos (WHAT-IT-IS.md)
GOALS = ("awareness", "comments", "views")
HOWS = ("character line", "product ending", "visible use", "on-screen word")
UNSURE = re.compile(r"\b(?:don't|do not|not|no|can't|cannot|couldn't|could not)\s+(?:really\s+|even\s+)?(?:know|sure|idea|tell)\b", re.I)


def text(v, words=1):
    return isinstance(v, str) and len(v.split()) >= words


def block(p, key):
    return p[key] if isinstance(p.get(key), dict) else {}


def used(v):
    """Something was filled in (the empty template block does not count)."""
    return any(used(x) for x in v.values()) if isinstance(v, dict) else v not in (None, "", [], False)


def words(v):
    return [x for x in v if text(x)] if isinstance(v, list) else []


def check_goal(b, gate, report):
    """The brief side. Returns True when the new blocks are required."""
    if "campaign_goal" not in b:
        report("WARN", "brief: made before 17 Dec 2026, no campaign_goal; add it (WHAT-IT-IS.md). Read as 'views'")
        return False
    gate(b.get("campaign_goal") in GOALS, f"brief: campaign_goal is one of {', '.join(GOALS)}")
    gate(text(b.get("product_kind")) and bool(words(b.get("kind_words"))),
         "brief: product_kind (one or two plain words) and kind_words are filled")
    gate(bool(words(b.get("heard_as"))), "brief: heard_as lists the spellings that count as the name")
    return True


def check_opening(p, gate):
    o = block(p, "opening")
    kind, cur, new = o.get("kept_or_new"), o.get("current_stay"), o.get("new_stay")
    gate(kind in ("kept", "new"), "opening: kept_or_new is 'kept' or 'new' (OPENINGS.md)")
    gate(num(cur) and 1 <= cur <= 10, "opening: current_stay is the stay score of the current opening, 1 to 10")
    if kind == "new":
        gate(num(new) and num(cur) and cur < new <= 10,
             f"opening: the new one holds people better than the current one ({new} against {cur}); if not, keep the current one")
    points = o.get("swipe_points")
    gate(isinstance(points, list) and all(isinstance(x, dict) and text(x.get("what"), 2) and text(x.get("answer"), 2) for x in points),
         "opening: every place a viewer would leave has {what, answer} ([] when nobody named one)")


def check_what(p, b, gate, report):
    w, dur = block(p, "what_it_is"), p.get("duration_s") or 0
    how, at = w.get("how"), w.get("at_s")
    gate(how in HOWS and text(w.get("text")) and num(at) and 0 <= at <= dur,
         f"what it is: how ({', '.join(HOWS)}), text and the second are filled")
    silent = not any(text(x.get("spoken")) for x in p.get("beats") or [])
    if how == "on-screen word" and not silent:
        report("WARN", "what it is: a label alone did not tell viewers what the product is; use a character's line or the product ending")
    card = block(p, "end_card")
    if how == "product ending":
        gate(card.get("kind") == "product" and num(card.get("at_s")), "what it is: a product ending is an end_card with kind 'product'")
        if b.get("campaign_goal") == "awareness" and not text(w.get("early")):
            report("WARN", "what it is: only the ending says it, and many leave before; fill 'early' (a line, or a small on-screen line in a silent video)")


def check_jokes(p, gate):
    j = p.get("joke_as_claim")
    ok = isinstance(j, list) and all(isinstance(x, dict) and text(x.get("thing")) and isinstance(x.get("real_feature"), bool) for x in j)
    gate(ok, "jokes: joke_as_claim lists each invented thing as {thing, real_feature, cleared_by} ([] when there is none)")
    loose = [x["thing"] for x in j if not x["real_feature"] and not text(x.get("cleared_by"))] if ok else []
    gate(not loose, "jokes: nothing invented can be taken for a real feature" + (f" (clear up: {loose})" if loose else ""), warn_only=PROVISIONAL)


def check_working(p, gate, report):
    a = block(p, "already_working")
    if text(a.get("none_because"), 3):
        report("PASS", "already working: no results to read, and the reason is written down")
        return
    forms = a.get("formats")
    ok = isinstance(forms, list) and forms and all(
        isinstance(x, dict) and text(x.get("name")) and num(x.get("in_top")) and num(x.get("in_all")) and x["in_top"] <= x["in_all"]
        and num(x.get("typical_views")) for x in forms)
    gate(bool(ok) and text(a.get("source")) and text(a.get("checked_on")) and num(a.get("videos_read")),
         "already working: source, checked_on, videos_read and formats {name, in_top, in_all, typical_views}, or none_because")
    gate(text(a.get("used_or_why_not"), 3), "already working: the strongest format is used, or the plan says why not")


def check_posting(p, report):
    brand, post = name_re(p.get("brand")), str(p.get("description") or "")
    if str(p.get("platform", "")).lower() == "instagram" and brand and brand.search(" ".join(post.split()[:4])):
        report("WARN", "caption: opens with the brand name; on Instagram the first words do a title's job, put the joke first")


def check_voice(p, b, gate, report):
    """After the voice is made: two speech-to-text models, what each heard for the name."""
    brand = name_re(p.get("brand"))
    if not brand or not any(brand.search(x.get("spoken") or "") for x in p.get("beats") or []):
        return
    heard, good = words(block(p, "voice_check").get("heard")), [norm(x) for x in words(b.get("heard_as"))] + [norm(p["brand"])]
    if len(heard) < 2:
        report("WARN", "voice: once the voice is made, write what two speech-to-text models hear for the name in voice_check.heard")
        return
    hits = sum(norm(h) in good for h in heard)
    gate(hits > 0, f"voice: the name is heard correctly (heard: {heard})")
    if 0 < hits < len(heard):
        report("WARN", f"voice: one model misheard the name ({heard}); listen to it yourself")


def check_what_and_opening(p, b, gate, report):
    strict = check_goal(b, gate, report)
    for key, run in (("opening", lambda: check_opening(p, gate)), ("what_it_is", lambda: check_what(p, b, gate, report)),
                     ("joke_as_claim", lambda: check_jokes(p, gate)), ("already_working", lambda: check_working(p, gate, report))):
        if strict or used(p.get(key)):
            run()
    check_posting(p, report)
    check_voice(p, b, gate, report)


def kept_opening(p, seen):
    """A strong opening (7 or more) stays: the brand may come in just after it, by 10 s (WARN instead of FAIL)."""
    o = block(p, "opening")
    return o.get("kept_or_new") == "kept" and num(o.get("current_stay")) and o["current_stay"] >= 7 and num(seen) and seen <= 10


def shown_early(p, beat):
    """A name readable on an object that is part of the opening's mystery: allowed on screen, never spoken."""
    return block(p, "opening").get("on_screen_name") is True and beat.get("start_s", 0) < p.get("hook_end_s", 3)


def kind_line(line, b, p):
    """End card lines that are not claims: '[Name], a [kind]' and the line that clears up a joke."""
    brand, plain = name_re(p.get("brand")), norm(line)
    rest = norm(brand.sub("", line)) if brand else plain
    kind = norm(b.get("product_kind") or "")
    jokes = p.get("joke_as_claim") if isinstance(p.get("joke_as_claim"), list) else []
    cleared = [norm(x.get("cleared_by")) for x in jokes if isinstance(x, dict) and text(x.get("cleared_by"))]
    return bool(kind) and re.sub(r"^(?:is )?(?:a|an|the) ", "", rest) == kind or plain in cleared


def kind_known(ans, b):
    a = str(ans.get("73b") or "").replace("\u2019", "'")
    return any(re.search(rf"\b{re.escape(k)}s?\b", a, re.I) for k in words(b.get("kind_words"))) and not UNSURE.search(a)


def review_what(ans, b, gate, report):
    """73b: does the viewer know what kind of thing it is? Fails only when the campaign is for awareness."""
    if "campaign_goal" not in b:
        return
    a = str(ans.get("73b") or "").replace("\u2019", "'")
    report("INFO", f"review q73b, read it yourself, the check only looks for a kind word: '{a[:110]}'")
    gate(kind_known(ans, b), f"review q73b: the viewer knows what kind of thing it is ('{a[:70]}')", warn_only=PROVISIONAL or b.get("campaign_goal") != "awareness")
