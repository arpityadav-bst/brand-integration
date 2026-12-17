"""The idea gate (17 Dec 2026): a plan needs a real idea, not a label. Called by check_plan.py; rules in knowledge/IDEAS.md."""

from plan_shape import name_re, num

TYPES = ("fact", "skit", "character story", "object pov", "escalation gag", "how-to steps", "cause", "game clip", "build")
MINDS = ("smart", "clever", "crazy")


def texts(v, words):
    """The different text entries of a list, or nothing when it is not a list."""
    return list(dict.fromkeys(x.strip() for x in v if text(x, words))) if isinstance(v, list) else []


def text(v, words=1):
    return isinstance(v, str) and len(v.split()) >= words


def check_idea(p, gate, report):
    swap = p.get("swap_test") if isinstance(p.get("swap_test"), dict) else {}
    gate(text(swap.get("why")), "swap test: answered with a reason")
    gate(swap.get("replaceable") is False, "swap test: no other brand can take this one's place, at any level (IDEAS.md, kill round)")
    idea = p.get("idea")
    if not isinstance(idea, dict):
        gate(False, "idea: the plan has an idea block (knowledge/IDEAS.md)")
        return
    gate(str(idea.get("video_type", "")).lower() in TYPES, f"idea: video_type is one of {', '.join(TYPES)}")
    for k in ("engine", "open_door"):
        gate(text(idea.get(k), 3), f"idea: {k} is filled")
    truths = texts(idea.get("brand_only_truths"), 3)
    gate(len(truths) >= 3, f"idea: {len(truths)} truths only this brand can say (at least 3)")
    gate(idea.get("stands_on") in truths, "idea: stands_on is one of brand_only_truths, word for word")
    brand = name_re(p.get("brand"))
    gate(text(idea.get("retell"), 6) and bool(brand.search(idea["retell"])),
         "idea: retell is one sentence to a friend, with the brand naturally in it")
    feel = idea.get("feeling") if isinstance(idea.get("feeling"), dict) else {}
    at = feel.get("at_s")
    gate(text(feel.get("what")) and num(at) and 0 <= at <= p.get("duration_s", 0),
         "idea: a feeling, and the second it lands")
    gate(text(idea.get("swap_rival")) and not brand.search(idea["swap_rival"]) and text(idea.get("swap_breaks"), 4), "idea: a named rival was tried, and what broke is written down")
    gate(text(idea.get("delete_loses"), 4), "idea: the moment that dies when the brand is deleted")
    gate(len(texts(idea.get("banned_obvious"), 2)) >= 3, "idea: the 3 obvious ideas were written down and banned")
    minds = idea.get("minds") if isinstance(idea.get("minds"), dict) else {}
    gate(all(text(minds.get(m), 3) for m in MINDS), "idea: the best idea from each mind (smart, clever, crazy) is kept on file")
    jury = idea.get("jury") if isinstance(idea.get("jury"), dict) else {}
    ranking = texts(jury.get("ranking"), 1)
    gate(len(ranking) >= 3 and jury.get("chosen") in ranking, "idea: a fresh jury ranked at least 3 ideas, and the chosen one is among them")
