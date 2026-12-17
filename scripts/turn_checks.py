"""Checks for how the turn is staged and for stale seat-B answers (turn-staging test, 15 Dec 2026).

Called by check_plan.py. The rule is in knowledge/PRINCIPLES.md, "Stage the turn as action".
"""
import re

NUM_RE = re.compile(r"\d+(?:\.\d+)?")


def check_turn(p, gate, report):
    carried = (p.get("turn") or {}).get("carried_by")
    audio = p.get("format") == "audio mention"
    gate(carried == ("line" if audio else "action"),
         f"turn: carried by {'one spoken line (audio mention)' if audio else 'action, not by a screen to read or the narrator'} (turn.carried_by is '{carried or ''}')")

    # Seat-B answer 28 must still name the second the brand is first named (stale after a re-cut).
    ns = (p.get("first_named") or {}).get("at_s")
    a28 = str((p.get("answers") or {}).get("28") or "")
    if ns is not None and a28:
        if not any(abs(float(n) - ns) <= 0.5 for n in NUM_RE.findall(a28)):
            report("WARN", f"answers: 28 does not mention the first-named second ({ns} s); re-read the answers"
                           " after any re-cut")


CLAIMY_RE = re.compile(r"#1\b|\b(cures?|best|number one|proven|guaranteed|clinically|recommended|never|always|"
                       r"can't|cannot|won't|doesn't|does not)\b|\d+\s?%", re.I)
SENT_RE = re.compile(r"(?<=[.!?])\s+")
AD_WORDS = r"(?:ads?|advert\w*|commercial|sponsor\w*|promo\w*|selling)"
AD_RE = re.compile(rf"\b{AD_WORDS}\b", re.I)
LEAD_NO = re.compile(r"^\s*no\b[\s,.:;]*", re.I)
DENIED = re.compile(rf"\b(?:not|never|no|nothing|nobody|without|\w+n't)(?:\s+\w+){{0,4}}?\s+{AD_WORDS}\b", re.I)
NARRATOR = re.compile(r"\b(narrat\w*|voice[\s-]?over|vo|v\.o\.|off[\s-]?screen)(?!\w)", re.I)
TELL_RE = re.compile(r"\b(try|get|download|visit|go to|order|buy|you need|check out|sign up|look up)\b", re.I)
WEB_IN_LINE = re.compile(r"https?://|www\.|\b[\w-]+\.(com|ai|org|net|io|co|app)\b", re.I)


def check_claims(p, b, gate, report):
    """A claim-like sentence naming the brand must hold a provable claim; who says the name, and where."""
    from plan_shape import name_re, norm
    brand_re = name_re(p.get("brand"))
    proven = [norm(c) for c in (b.get("provable_claims") or []) if norm(c)]
    hard, soft, look, tell, web = [], [], [], [], []
    for x in p.get("beats") or []:
        line = f"{x.get('spoken') or ''}. {x.get('caption') or ''}"
        if WEB_IN_LINE.search(line):
            web.append(x["start_s"])
        for sent in SENT_RE.split(line):
            named = brand_re and brand_re.search(sent)
            if named and TELL_RE.search(sent):
                tell.append(x["start_s"])
            elif named and "?" not in sent and len(sent.split()) > 3 and not any(c in norm(sent) for c in proven):
                look.append(x["start_s"])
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
    gate(not tell, "lines: nobody tells the viewer to try, get or visit the brand" + (f" (at {tell} s)" if tell else ""))
    gate(not web, "lines: no web address inside the story" + (f" (at {web} s)" if web else ""))
    look = sorted(set(look) - set(hard))
    if look:
        report("WARN", f"statements naming the brand at {look} s hold no provable claim; fine as a passing detail or"
                       " a reaction, not if they say what the product does")
    spoken = [x for x in p.get("beats") or [] if (x.get("spoken") or "").strip()]
    if brand_re and spoken:
        branded = [x for x in spoken if brand_re.search(x["spoken"])]
        audio = p.get("format") == "audio mention"
        narr = [] if audio else [x["start_s"] for x in branded if NARRATOR.search(x.get("speaker") or "")]
        end = (p.get("end_card") or {}).get("at_s") or p.get("duration_s") or 0
        ends = [x["start_s"] for x in branded if x is spoken[0] or (end and x["start_s"] >= 0.85 * end)]
        nameless = [x["start_s"] for x in branded if not (x.get("speaker") or "").strip()]
        gate(not nameless, "naming: the line with the brand name has a speaker"
             + (f" (none at {nameless} s)" if nameless else ""))
        gate(not narr and not ends, "naming: the brand is never said by the narrator (audio mention excepted), in the"
             " first spoken line, or in the last 15% of the story" + (f" (at {sorted(set(narr + ends))} s)" if narr or ends else ""))
        if not any(x.get("speaker") for x in spoken):
            report("WARN", "beats: no speaker set; the narrator check cannot run")
    card = p.get("end_card") or {}
    dur = p.get("duration_s")
    if card.get("at_s") is not None and dur:
        hold = dur - card["at_s"]
        if card.get("kind") == "product":
            if not 1.5 <= hold <= 3:
                report("WARN", f"product ending: {hold:.1f} s; keep it about 2 s (WHAT-IT-IS.md)")
        elif hold < 2.5:
            report("WARN", f"end card: on screen {hold:.1f} s; hold it at least 2.5 s (SHOT-NOTES.md)")


def ad_mentions(ans, recap, report):
    """List viewer answers (and the recap) that call the video an ad; "it did not feel like an ad" is skipped."""
    def says_ad(a):
        return AD_RE.search(DENIED.sub("", LEAD_NO.sub("", str(a or "").replace("\u2019", "'"))))

    hits = [q for q, a in sorted(ans.items(), key=lambda kv: kv[0]) if says_ad(a)]
    if says_ad(recap):
        hits.append("recap")
    if hits:
        report("WARN", f"review: {', '.join(hits)} call it an ad or selling; read them; a 60 or 68 that calls"
                       " the whole video an ad, or felt sold to before the name, counts as Yes (REVIEWS.md)")
