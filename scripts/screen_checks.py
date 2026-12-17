"""Checks for real screens, captions and the end card (rules from the first dry run, 14 Dec 2026).

Called by check_plan.py. The rules are in knowledge/PRINCIPLES.md, "Ad tells".
"""
import re

TIME_RE = re.compile(r"\b(\d{1,2})(?::(\d{2}))?\s?([ap])\.?m\b", re.I)
ORDINAL_RE = re.compile(r"\b\d+(?:st|nd|rd|th)\b", re.I)
COUNT_RE = re.compile(r"\b(\d+(?:\.\d+)?)\s+([a-z]+)", re.I)
HANDLED = ("covered", "cleared by brand")


def times(text):
    return [(int(h), m, ap.lower()) for h, m, ap in TIME_RE.findall(text or "")]


def time_matches(t, facts):
    h, m, ap = t
    return any(fh == h and fap == ap and (not m or m == fm) for fh, fm, fap in facts)


def check_screens(p, gate, report):
    card = p.get("end_card") or {}
    if card.get("at_s") is not None and card.get("kind") != "product":
        gate(card.get("in_world") is True,
             "end card: kept in the world (lockup over the last story frame), not a cut to a plain card",
             warn_only=True)

    screens = p.get("real_screens")
    if not isinstance(screens, list):
        report("FAIL", "real_screens: list every real app or product screen shown (empty list if none)")
        return
    for s in screens:
        f = s.get("file") or "?"
        names = [n for n in (s.get("third_party_names") or []) if n]
        if names:
            gate(s.get("handled") in HANDLED,
                 f"real_screens: {f} shows {', '.join(names)}; handled is 'covered' or 'cleared by brand'"
                 f" (now '{s.get('handled') or ''}')")
        else:
            report("PASS", f"real_screens: {f} lists no other companies' names")
        gate(bool(s.get("shown_facts")), f"real_screens: {f} lists the facts it shows (times, counts), or 'none shown'")

    facts = " ".join(x for s in screens for x in (s.get("shown_facts") or []))
    if not facts:
        return
    fact_times, fact_ords = times(facts), {o.lower() for o in ORDINAL_RE.findall(facts)}
    counts = {}
    for n, w in COUNT_RE.findall(TIME_RE.sub(" ", facts)):
        counts.setdefault(w.lower(), set()).add(n)
    bad = []
    for b in p.get("beats") or []:
        for text in (b.get("caption") or "", b.get("spoken") or ""):
            bad += [f"{b['start_s']} s '{t[0]}{':' + t[1] if t[1] else ''} {t[2]}m'"
                    for t in times(text) if fact_times and not time_matches(t, fact_times)]
            bad += [f"{b['start_s']} s '{o}'" for o in ORDINAL_RE.findall(text)
                    if fact_ords and o.lower() not in fact_ords]
            bad += [f"{b['start_s']} s '{n} {w}'" for n, w in COUNT_RE.findall(TIME_RE.sub(" ", text))
                    if w.lower() in counts and n not in counts[w.lower()]]
    gate(not bad, "captions and spoken lines match the real screens" + (f" (mismatch: {', '.join(bad)})" if bad else ""))
