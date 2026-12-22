"""Read-only commands for Brand Integration V3. All JSON goes to stdout."""
import sys
sys.dont_write_bytecode = True

import argparse
import json
import random
from pathlib import Path
from policy import (BASE, MINDS, PROFILES, STYLE, LENSES, POLICY, brief, check, describe, digest,
                    file_id, questions, read, require, source_id, text)
from creative import Records, explore, eliminate, ballot, chosen, selected_facts


SCRIPT_TASK = ("Read only the timed story. Return hook, progression, retell, curiosity, child and like as PASS or HOLD. "
               "child: a 12 year old who never heard of this product, format or joke follows every step the first time "
               "and could say what happened and why. If any step needs outside knowledge or is not explained by the one before, HOLD. "
               "like: an ordinary person scrolling would stay to the end and be glad they did, not just find it clear. "
               "In child_retell tell the story as that child would, and name the first moment they would get lost, or none. "
               "Explain concrete failures and give interest_reason. In perceived_promise say what a viewer "
               "would reasonably expect from the product and which words or visuals suggest it. Separate "
               "obvious acting from implied features. Report uncertainty or no promise plainly. "
               "Leave fact checking to the source comparison.")


def script_perception(script, story_key, p, b):
    require(script, "perceived_promise interest_reason child_retell", "Blind script")
    held = [k for k in ("hook", "progression", "retell", "curiosity", "child", "like") if script.get(k) != "PASS"]
    check(not held, "Unresolved blind script issue: " + ", ".join(held))
    if "truth" in script:
        check(script["truth"] == "PASS", "Unresolved earlier truth objection")
    refs = {k for beat in p["beats"] for k in beat["facts"]}
    return dict(promise_id=digest([story_key, script]), perception=script["perceived_promise"],
                interest_reason=script["interest_reason"],
                facts={k: describe(b["facts"][k]) for k in sorted(refs)})


def verify_promise(review, confirmation):
    check(confirmation.get("input_id") == review["promise_id"] and confirmation.get("verdict") == "PASS"
          and text(confirmation.get("evidence")), "Resolve the perceived promise against current sources")


def template(kind):
    if kind == "slot":
        return dict(id="", platform="", method="", recipe="", evidence=[], source_mode="", campaign_source="")
    if kind == "source":
        return dict(statement="", distinctive=False, claim_allowed=False, source="", scope=["", "", ""],
                    checked_on="", verified=False, permission="", permitted=False, expires=None, valid_while="", move=None)
    if kind == "asset":
        return dict({k: v for k, v in template("source").items() if k != "move"}, file="", sha256="", type="", platforms=[], cleared=False)
    if kind == "receipt":
        return dict(role="", job="", session="", isolated=None, started="", finished="", input_id="", output={})
    name = "brand-brief" if kind == "brief" else "integration-plan"
    obj = {k: v for k, v in read(BASE / "templates" / (name+".json")).items() if not k.startswith("_")}
    if kind == "brief":
        obj.update(category="", audience="", market="", language="", edition="", specialist_review="",
                   facts={}, assets={}, identity={}, max_level=None, doubt_ok=None, joke_ok=None)
    else:
        obj.update(representation="", timing_basis="", assets_used=[], end_card={}, discovery=dict(
            audience_question="", visible_outcome="", likely_inference="", next_curiosity=""))
        obj["swap_test"].update(replaceable=None, fact="", detail_lost="")
        obj["idea"].update(pitch="")
        obj["idea"]["jury"].update(by="", evidence="", selection_id="")
        for old in ("brand_only_truths", "banned_obvious"):
            obj["idea"].pop(old, None)
        obj["beats"][0].update(facts=[], inference="")
    return obj


def purpose(slot):
    direction=slot.get("direction", {})
    check(isinstance(direction,dict), "Expected a direction object")
    mode=direction.get("purpose","story")
    check(mode in ("story","demonstration"),"Choose a story or demonstration")
    return mode


def game_check(slot):
    """Use the bound purpose without revealing the expected action or verdict."""
    if purpose(slot) == "demonstration":
        return ("Game demonstration. Show the starting game state, the player's move and its visible "
                "in-game result in order. A caption, camera reveal or personal reaction alone cannot prove the effect.")
    return ("Game story. Can a stranger identify the specific game activity, see the choice the player faces, the move, "
            "and what that move changes in the game, before the ending? Speech or on-screen words can identify the "
            "activity. The choice can be seen or heard. The change must be seen. A personal consequence can follow and carry the feeling. "
            "A generic reaction, a result nobody sees or private notes alone are insufficient.")


CURIOUS = (" Ask yourself what you would now want to try or find out in the product itself, and which moment made you "
           "want it. Interest in the joke, the characters or the trend alone does not count.")


CAUSE = ("Keep the people, props and trend. Replace the activity with an ordinary alternative. "
         "If the same decision and payoff still work, rethink the cause. Show what the audience "
         "might want to try, discover or experience through the outcome. A closing question alone cannot do this.")

JURY_TASK = ("Rank by interest, credibility, feeling and what you would share. In each reason say what, "
             "if anything, you would want to explore about the product and which moment earned it. "
             "Exclude pitches where only the unrelated gag or relationship matters. "
             "Return ranking, last_tied, eligible and reasons.")


def product_context(b,slot):
    mode=purpose(slot)
    facts=selected_facts(b,slot)
    check(facts and all(x.get("verified") is True and x.get("permitted") is True for x in facts.values()),
          "Select verified, permitted product details")
    return dict(purpose=mode,goal=b["campaign_goal"],situation=b["use_situation"],
                before=b["problem_before"],action=b["product_action"],after=b["change_after"],
                evidence={k:describe(v) for k,v in facts.items()})


def packet(b, slot, lens):
    focus, boundary, _ = PROFILES[b["category"]]
    selected=selected_facts(b,slot)
    observations={k:describe(b["facts"][k]) for k in selected}
    return dict(task=LENSES[lens], question=focus, evidence_limit=boundary, treatment=STYLE,
                direction=slot["recipe"], platform=slot["platform"],
                brief={k: b.get(k) for k in ("brand", "product_kind", "audience", "campaign_goal", "market",
                       "language", "recognition_asset", "worlds_allowed", "max_level", "doubt_ok", "joke_ok",
                       "no_go", "not_us", "provable_claims")},
                observations=observations,
                context={k:v for k,v in product_context(b,slot).items() if k!="evidence"},
                start="Use verified observations. Vary the details, dilemmas and emotions where the brief allows. Exaggerate reactions freely. Prove implied features and demonstrated effects. "+CAUSE,
                distinctive=[k for k in selected if b["facts"][k].get("distinctive") is True],
                exercise="Four perspectives, three obvious exclusions, twelve short titles. Expand three different stories. In entry show what someone wants or risks. In turn show the verified detail changing the outcome. In retell capture why a friend would share it. Remove the name mentally. If the product detail can also disappear, rebuild the idea. Preserve the recipe.")


def concept(b):
    """A minimal draft brief is useful even without production evidence."""
    require(b,"brand category","Concept identity")
    category=b["category"]
    check(category in PROFILES,"Choose an established category or other")
    supplied={k:b[k] for k in ("brand","product_kind","location","market","platform","language","audience")
              if text(b.get(k))}
    if category=="travel":
        require(b,"location","Disambiguate the property")
    treatment={
        "travel":"Use a traveler's plan, packing list or question. Name the supplied place naturally. Use neutral props only. No claimed visit, property likeness, amenity, access, distance, inclusion or wildlife promise.",
        "game":"Use a player dilemma. Keep unverified moves, rewards, branded characters and imitated gameplay out.",
        "software":"Use a task or frustration. Keep invented screens, results, plan benefits and savings out.",
        "general":"Use an ordinary moment the product belongs in. Keep results, comparisons, health, money and savings out.",
        "other":"Use an audience question. Keep product benefits and personal endorsements out until supported."
    }
    return dict(stage="concept",status="DRAFT_ONLY",clearance=False,identity=supplied,
                treatment=treatment[category],output="Start from one audience dilemma and a supplied detail that changes the decision. Give a provisional script and shot list. Label assumptions and unknowns.",
                next="Check the full brief and representation before production. Require cleared assets for actual depictions.",
                review_jobs=0)


def run(a):
    if a.action=="concept":
        return concept(read(a.brief))
    current = source_id()
    version = getattr(a,"binding_source",current)
    if a.action == "template":
        return template(a.kind)
    if a.action == "questions":
        return questions(a.role)
    from story import story, viewer, marketing
    root = a.brief.resolve().parent
    b = read(a.brief)
    scope = brief(b)
    key = digest([version, b])
    result = dict(stage=a.action, policy=POLICY, status="CHECKED", clearance=False, notes=[])
    if a.action == "brief":
        return dict(result, brief_id=key, focus=PROFILES[b["category"]][0],
                    boundary=PROFILES[b["category"]][1], assumptions=b.get("assumed", []))
    folder = a.slot.resolve()
    slot = read(folder / "slot.json")
    require(slot, "id recipe source_mode", "Slot")
    check(slot["platform"] in ("youtube", "instagram", "tiktok"), "Unknown platform")
    check(slot["source_mode"] in ("saved", "fresh", "campaign", "campaign+fresh", "campaign+saved",
                                  "script", "existing video"), "Declare the selected source")
    check(isinstance(slot["evidence"], list) and slot["evidence"] and all(map(text, slot["evidence"])),
          "Bind the source evidence or original script")
    check(slot.get("method") in ("independent", "local-with-critiques"), "Choose a permitted creative method")
    if "campaign" in slot["source_mode"]:
        require(slot, "campaign_source", "Slot")
    else:
        check(not slot.get("campaign_source"), "Remove unselected campaign context")
    binding = digest([version, {k: v for k, v in b.items() if k != "assets"}, slot])
    game = b["category"] == "game" and (version == current or slot.get("script_review")=="ranked"
                                        or any(f.get("move") for f in b["facts"].values()))
    criterion = game_check(slot) if game else ""
    if a.action == "packet":
        material=packet(b,slot,a.lens)
        if game:
            material["question"]=criterion
            material["exercise"]+=" Quote visible_before, player_action and visible_result in shot order. Write any essential on-screen or spoken words into the scene. Keep player_question within the verified fact. Stand on a fact that records a move. Show the other option the player had, so a viewer sees a choice they could make too, and show what the move changed before the ending. Never spend a shot or caption only on introducing the game."
            limits={k:f["unsupported_phrases"] for k,f in selected_facts(b,slot).items() if f.get("unsupported_phrases")}
            if limits:
                material["unsupported_phrases"]=limits
        return dict(result, input_id=binding, material=material)
    records = Records(folder / "records")
    if a.action == "critiques":
        check(slot["method"] == "local-with-critiques", "Critiques require a local exercise")
        from creative import exercise
        for lens in MINDS:
            exercise(records.take(lens, binding, independent=False), lens, selected_facts(b,slot),game)
        return dict(result, input_ids={k: records.bind(k) for k in MINDS},combined_id=records.bind(*MINDS),game_check=criterion)
    raw = explore(records, b, slot, binding,game)
    if a.action == "minds":
        return dict(result, next_role="kill", input_id=records.bind(*raw),
                    candidates=records.candidates, excluded=records.excluded)
    kill = eliminate(records, raw)
    if a.action == "kill":
        token = records.bind("kill")
        pitches = [{"id": k, "pitch": v["pitch"]} for k, v in kill["pool"].items()]
        random.Random(token).shuffle(pitches)
        return dict(result, next_role="jury", input_id=token, material=pitches, task=JURY_TASK)
    finalists = ballot(records, kill)
    if a.action == "jury":
        return dict(result, qualified=finalists, selection_id=records.bind("jury"))
    p = read(folder / "plan.json")
    check(p["platform"] == slot["platform"], "Platform mismatch")
    if slot["source_mode"] in ("script", "existing video"):
        check(p["origin"] == slot["source_mode"], "Story origin changed")
        check(p["story_source"] in slot["evidence"], "Bind the original file or script")
    elif slot["source_mode"] == "campaign":
        check(p["origin"] == "script" and p["story_source"] in slot["evidence"],
              "Use the actual campaign source for this script")
    else:
        check(p["origin"] == "scouted", "Lost source recipe")
        check(p["scout"]["recipe"] == slot["recipe"] and p["scout"]["models"] == slot["evidence"],
              "The plan does not match the selected recipe and examples")
    if "campaign" not in slot["source_mode"]:
        check(text(p["already_working"].get("none_because")) and not p["already_working"].get("formats"),
              "Exclude campaign rankings from this source")
    else:
        check(not p["already_working"].get("none_because") and
              p["already_working"]["source"] == slot["campaign_source"], "Missing selected campaign evidence")
    check(p["idea"]["jury"]["selection_id"] == records.bind("jury"), "Selection changed")
    chosen(records, kill, finalists, p, b)
    choice = purpose(slot) == "story"
    spoken = story(b, p, root, scope, result["notes"], a.action != "story", choice)
    if a.action == "story":
        return dict(result, next_role="script comparisons", game_check=criterion)
    ranked=slot.get("script_review")=="ranked"
    check(ranked==(len(p["comparisons"])==1 and p["comparisons"][0].get("method")=="ranked"),
          "Keep the comparison method chosen before drafting")
    if ranked:
        import ranking
        ranking.verify(p,folder,records)
    else:
        for contest in p["comparisons"]:
            for judge in contest["judges"]:
                check(judge["session"] not in records.sessions, "A judge saw earlier creative work")
                records.sessions.add(judge["session"])
    from opening import verify
    import concerns
    original=read(folder/"records/opening-source.json") if p["opening"]["kept_or_new"]=="new" else p
    report=concerns.collect(p["comparisons"],p["version"],original["beats"])
    if report["issues"]:
        concerns.validate(report,read(folder/"resolutions.json"),original["beats"],b["facts"])
    from story import opening_guard
    guard = (lambda beats: opening_guard(beats, b["facts"], p["representation"] == "illustration", b["brand"], choice)) if game else None
    roles = verify(p, folder, slot["method"], records, guard)
    if ranked:
        from creative import moment
        check(all(records.ends[r]<=moment(records.raw["opening"]["started"]) for r in ranking.ROLES),
              "Review opening only after the ranked decision")
    story_key = digest([binding, records.bind("jury", *roles), {k: v for k, v in p.items()
                        if k not in ("title", "description", "voice_check")}])
    if a.action == "plan":
        task = SCRIPT_TASK
        if game:
            task += " What did the player do and what changed for them or in play? Count only cues the audience can see or hear."
        return dict(result, input_id=story_key, next_role="script", script_task=task)
    script = records.take("script", story_key, roles)
    perception = script_perception(script, story_key, p, b)
    if a.action == "script":
        return dict(result, **perception, remaining="Compare each reasonable expectation to its source. Hold unclear or unsupported claims. Check the play shown against the recorded move, including its limit. Cite the fact and explain the boundary in promise.json evidence.")
    verify_promise(perception, read(folder / "promise.json"))
    if spoken:
        heard = p.get("voice_check", {}).get("heard", [])
        check(isinstance(heard, list) and len(heard) >= 2 and all(map(text, heard)), "Need two actual pronunciation checks")
    check(a.video.is_file() and a.video.stat().st_size > 0, "Need exact local media for review binding")
    viewer_id = digest([story_key, records.bind("script"), file_id(a.video)])
    if a.action == "media":
        return dict(result, next_role="viewer", input_id=viewer_id)
    response = records.take("viewer", viewer_id, ["script"])
    viewer(response, b, result["notes"], p)
    used = {key: b["assets"][key] for key in p["assets_used"]}
    marketing_id = digest([viewer_id, records.bind("viewer"), p, used])
    if a.action == "viewer":
        return dict(result, next_role="marketing", input_id=marketing_id, category_check=(criterion or PROFILES[b["category"]][2]) +
                    " Separate staged reactions from what viewers expect the product to do. Verify implied features even in labeled skits.")
    review = records.take("marketing", marketing_id, ["viewer"])
    marketing(review, b)
    return dict(result, remaining="Read original answers for contradictions. Verify all production and approval gates separately.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("template").add_argument("kind", choices="brief source asset slot receipt plan".split())
    sub.add_parser("questions").add_argument("role", choices="intake director viewer marketing".split())
    for task in "concept brief packet critiques minds kill jury story plan script media viewer marketing".split():
        command = sub.add_parser(task)
        command.add_argument("brief", type=Path)
        if task not in ("concept","brief"):
            command.add_argument("slot", type=Path)
        if task == "packet":
            command.add_argument("lens", choices=MINDS)
        if task in ("media", "viewer", "marketing"):
            command.add_argument("video", type=Path)
    a = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        result = run(a)
    except (ValueError, OSError, TypeError, KeyError, IndexError, AttributeError, ArithmeticError, ImportError) as e:
        print(json.dumps(dict(status="HOLD", stage=a.action, clearance=False, reason=f"{type(e).__name__} {e}")))
        return 1
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
