"""Helpers for check_plan.py: text normalising and the input shape check."""
import re


def norm(s):
    return re.sub(r"[^\w%$ ]", "", str(s).lower()).strip()


def name_re(brand):
    return re.compile(r"(?<!\w)" + re.escape(brand) + r"(?!\w)", re.I) if brand else None


def num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def valid_types(p, b):
    """Shape check first, so bad input gives FAIL lines instead of a crash. Returns the problems."""
    errs = []
    if not isinstance(b.get("max_level"), int) or isinstance(b.get("max_level"), bool):
        errs.append("brief.max_level must be a whole number")
    if b.get("provable_claims") is not None and not isinstance(b.get("provable_claims"), list):
        errs.append("brief.provable_claims must be a list")
    if not (isinstance(p.get("brand"), str) and p["brand"].strip()):
        errs.append("plan.brand must be the brand's name")
    for k in ("duration_s", "hook_end_s"):
        if not num(p.get(k)):
            errs.append(f"plan.{k} must be a number")
    for k in ("anchor", "turn", "first_named", "payoff", "echo", "swap_test", "answers"):
        if not isinstance(p.get(k), dict):
            errs.append(f"plan.{k} must be an object")
    for k, f in (("anchor", "first_seen_s"), ("turn", "at_s"), ("first_named", "at_s"),
                 ("payoff", "at_s"), ("echo", "at_s")):
        if isinstance(p.get(k), dict) and not num(p[k].get(f)):
            errs.append(f"plan.{k}.{f} must be a number")
    beats = p.get("beats")
    if not isinstance(beats, list):
        errs.append("plan.beats must be a list")
    else:
        for i, x in enumerate(beats):
            if not (isinstance(x, dict) and num(x.get("start_s")) and num(x.get("end_s"))):
                errs.append(f"plan.beats[{i}] needs numeric start_s and end_s")
    for k in ("claims", "changes_to_story", "real_screens"):
        if p.get(k) is not None and not isinstance(p.get(k), list):
            errs.append(f"plan.{k} must be a list")
    for k in ("changes_to_story", "real_screens"):
        if isinstance(p.get(k), list) and not all(isinstance(x, dict) for x in p[k]):
            errs.append(f"plan.{k} entries must be objects")
    for i, s in enumerate(p["real_screens"] if isinstance(p.get("real_screens"), list) else []):
        for k in ("shown_facts", "third_party_names"):
            if isinstance(s, dict) and not (isinstance(s.get(k, []), list) and all(isinstance(v, str) for v in s.get(k, []))):
                errs.append(f"plan.real_screens[{i}].{k} must be a list of text")
    card = p.get("end_card")
    if card is not None and not (isinstance(card, dict) and (card.get("at_s") is None or num(card.get("at_s")))
                                 and isinstance(card.get("text", ""), str)):
        errs.append("plan.end_card must be an object with a numeric or null at_s and text")
    for i, x in enumerate(beats if isinstance(beats, list) else []):
        if isinstance(x, dict) and not all(isinstance(x.get(k) or "", str) for k in ("story", "spoken", "caption", "shot_note", "brand", "speaker")):
            errs.append(f"plan.beats[{i}] story, spoken, caption, shot_note, brand and speaker must be text")
    if p.get("level") is not None and (not isinstance(p["level"], int) or isinstance(p["level"], bool)):
        errs.append("plan.level must be a whole number")
    if isinstance(p.get("slot"), dict) and not isinstance(p["slot"].get("job", ""), (str, type(None))):
        errs.append("plan.slot.job must be text")
    for k in ("no_go", "assumed"):
        v = b.get(k)
        if v is not None and not (isinstance(v, list) and all(isinstance(x, str) for x in v)):
            errs.append(f"brief.{k} must be a list of text")
    ident = b.get("identity") or {}
    if not isinstance(ident, dict):
        errs.append("brief.identity must be an object")
    else:
        for k in ("colours", "fonts", "logos"):
            v = ident.get(k, [])
            if not (isinstance(v, list) and all(isinstance(x, dict) for x in v)):
                errs.append(f"brief.identity.{k} must be a list of objects")
    return errs
