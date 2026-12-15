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


CLAIMY_RE = re.compile(r"\b(cures?|best|#1|number one|proven|guaranteed|clinically|recommended|never|always|"
                       r"can't|cannot|won't|doesn't|does not)\b|\d+\s?%", re.I)
SENT_RE = re.compile(r"(?<=[.!?])\s+")
PLAIN_NO = re.compile(r"^\s*no\b(?!.*\b(but|though|although|except|until|then)\b)", re.I | re.S)
AD_RE = re.compile(r"\b(ads?|advert\w*|commercial|sponsor\w*|promo\w*|selling)\b", re.I)


def check_claims(p, b, gate, report):
    """A claim-like sentence naming the brand must hold a provable claim; who says the name, and where."""
    from plan_shape import name_re, norm
    brand_re = name_re(p.get("brand"))
    proven = [norm(c) for c in (b.get("provable_claims") or []) if norm(c)]
    hard, soft = [], []
    for x in p.get("beats") or []:
        line = f"{x.get('spoken') or ''}. {x.get('caption') or ''}"
        for sent in SENT_RE.split(line):
            if not CLAIMY_RE.search(sent):
                continue
            if brand_re and brand_re.search(sent):
                if not any(c in norm(sent) for c in proven):
                    hard.append(x["start_s"])
            else:
                soft.append(x["start_s"])
    gate(not hard, "claims: claim-like sentences naming the brand are provable_claims word for word"
         + (f" (at {sorted(set(hard))} s)" if hard else ""))
    if soft:
        report("WARN", f"spoken lines or captions at {sorted(set(soft))} s sound like claims; if they are about"
                       " the product, each must be a provable claim")
    spoken = [x for x in p.get("beats") or [] if (x.get("spoken") or "").strip()]
    if brand_re and spoken:
        narr = [x["start_s"] for x in spoken
                if brand_re.search(x["spoken"]) and (x.get("speaker") or "").lower() == "narrator"]
        dur = p.get("duration_s") or 0
        last = [spoken[-1]] if dur and spoken[-1]["start_s"] >= 0.85 * dur else []
        ends = [x["start_s"] for x in [spoken[0]] + last if brand_re.search(x["spoken"])]
        gate(not narr and not ends, "naming: the brand is never said by the narrator, in the first spoken line,"
             " or as a closing line in the last 15%" + (f" (at {sorted(set(narr + ends))} s)" if narr or ends else ""))
        if not any(x.get("speaker") for x in spoken):
            report("WARN", "beats: no speaker set; the narrator check cannot run")
    card = p.get("end_card") or {}
    dur = p.get("duration_s")
    if card.get("at_s") is not None and dur:
        hold = dur - card["at_s"]
        if hold < 2.5:
            report("WARN", f"end card: on screen {hold:.1f} s; hold it at least 2.5 s (SHOT-NOTES.md)")


def ad_mentions(ans, recap, report):
    """List viewer answers (and the recap) that call the video an ad; a plain "No, ..." is skipped."""
    hits = [q for q, a in sorted(ans.items(), key=lambda kv: int(kv[0]))
            if AD_RE.search(str(a)) and not PLAIN_NO.match(str(a))]
    if AD_RE.search(recap or ""):
        hits.append("recap")
    if hits:
        report("WARN", f"review: {', '.join(hits)} call it an ad or selling; read them; a 60 or 68 that calls"
                       " the whole video an ad, or felt sold to before the name, counts as Yes (REVIEWS.md)")
