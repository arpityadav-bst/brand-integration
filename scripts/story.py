"""Brand-level story and interpretation checks. No production or publishing state."""
import re
from collections import Counter
from creative import visual_move

from policy import check, source, local, file_id, text, require, norm, unique, questions
from plan_shape import valid_types, name_re
from remake_checks import check_remake, check_weave
from screen_checks import check_screens
from turn_checks import check_turn, check_claims
from version_checks import check_scout, check_comparisons, ORIGINS
from what_checks import check_opening, check_working, check_voice, kind_known, kept_opening, UNSURE, words

SALES = re.compile(r"\b(link in bio|promo code|discount|on sale|buy now|book now|download now|"
                   r"install now|try it now|follow us|search for us|visit us)\b|https?://|www\.", re.I)


def assets(b, p, scope, root):
    used = p["assets_used"]
    unique(used, 0, "Assets")
    files = set()
    for key in used:
        row = b["assets"][key]
        source(row, key, scope)
        require(row, "file sha256 type", key)
        check(p["platform"] in row["platforms"] and isinstance(row["platforms"], list),
              f"{key} lacks permission for this platform")
        check(row.get("cleared") is True and file_id(local(root, row["file"])) == row["sha256"],
              f"{key} needs clearance for these exact bytes")
        files.add(row["file"])
    if b["category"] == "travel" and p["representation"] in ("property", "footage"):
        check(any(b["assets"][k]["type"] == "property" for k in used), "Need actual cleared property material")
    if p["representation"] == "screen" or b["category"] == "software" and p["representation"] == "footage":
        check(p["real_screens"], "Actual product screens require screen evidence")
    for screen in p["real_screens"]:
        check(screen["file"] in files and screen.get("privacy_cleared") is True and
              any(b["assets"][k]["file"] == screen["file"] and b["assets"][k]["type"] == "screen" for k in used),
              "Uncleared screen")
    identity = b.get("identity") or {}
    for row in identity.get("colours", []):
        check(not row.get("hex") or re.fullmatch(r"#[0-9a-fA-F]{6}", row["hex"]), "Invalid identity colour")
    for logo in identity.get("logos", []):
        if logo.get("path"):
            local(root, logo["path"])


def gameplay(beats, facts, illustrated, discovery=None, choice=True):
    """Check the visible evidence link locally. Independent readers judge its meaning."""
    links=[(i,row) for i,row in enumerate(beats) if "play" in row]
    check(links,"Show one verified player choice before the ending")
    questions=[]
    for i,row in links:
        proof=row["play"]
        require(proof,"fact visible_before action visible_result question","Player evidence")
        fact=proof["fact"]
        check(fact in row["facts"] and facts.get(fact,{}).get("verified") is True,
              "Player action needs a verified fact on the same beat")
        check(facts[fact].get("move"),"A feature name cannot carry the story. Use a fact with a recorded move")
        before,action,result=visual_move(proof["visible_before"],proof["action"],proof["visible_result"],proof["question"],facts[fact])
        scene=norm(row["story"])
        pos=scene.find(action)
        check(i<len(beats)-1 and row.get("story_moves") is True and pos>=0,
              "Show the player action visually before the ending. Copy alone cannot show the move.")
        def shows(quote,shots):
            return any(quote in norm(s["story"]) and fact in s["facts"] and s.get("story_moves") is True for s in shots)
        check(before in scene[:pos] or shows(before,beats[:i]),"Show the initial state before the action")
        if choice:
            require(proof,"instead","Player choice")
            option=norm(proof["instead"])
            words=lambda s: norm(" ".join(s.get(k,"") for k in ("spoken","caption")))
            seen=[norm(s["story"])+" "+words(s) for s in beats[:i]]+[scene[:pos],words(row)]
            check(len(option.split())>1 and all(option not in s and s not in option for s in (before,action,result))
                  and any(option in s for s in seen),
                  "Show the option the player passed up, by the time of the move. Without it there is no choice")
        check(action not in result and result not in action and
              (result in scene[pos+len(action):] or shows(result,beats[i+1:])),
              "Show the consequence after the move with the same verified fact")
        question=norm(proof["question"])
        check(question not in (action,result) and not SALES.search(proof["question"]),"Use a genuine player question")
        questions.append(question)
        if illustrated:
            require(proof,"fiction","Separate the illustrated device from the real action")
            fiction=norm(proof["fiction"])
            check(all(x not in fiction and fiction not in x for x in (action,result)),
                  "Illustration is not evidence of a feature")
    if discovery is not None:
        check(norm(discovery["next_curiosity"]) in questions and
              norm(discovery["audience_question"])!=norm(discovery["next_curiosity"]),
              "Tie curiosity about playing to the cited beat, separate from the hook")


def no_intro(beats, name):
    """Readers left at the caption that introduced the game. The name rides on the move, its result or a thing in the shot."""
    rex=name_re(name)
    results=[]
    for i,beat in enumerate(beats,1):
        caption=norm(beat.get("caption",""))
        moving="play" in beat or any(r in norm(beat["story"]) for r in results)
        if "play" in beat:
            results.append(norm(beat["play"].get("visible_result","")) or "\0")
        check(moving or not rex.search(caption) or caption in norm(beat.get("spoken","")),
              f"Beat {i} has a caption that introduces the game. Put the name on something in the shot or on the move itself")
    check(any(rex.search(" ".join(beat.get(k,"") for k in ("story","spoken","caption"))) for beat in beats),
          "Show the name inside the story")


def opening_guard(beats, facts, illustrated, name, choice=True):
    """A rewritten opening may not lose the state, the choice or the name the story needs."""
    def fits(option):
        cut=[dict(b,**{k:new[k] for k in ("story","spoken","caption")}) if new["end_s"]==b["end_s"] else b
             for b,new in zip(beats,option)]+list(beats[len(option):])
        try:
            gameplay(cut,facts,illustrated,choice=choice)
            no_intro(cut,name)
        except ValueError:
            return False
        return True
    return fits


def story(b, p, root, scope, notes, full, choice=True):
    def craft(ok, message):  # when something happens and how the story is cut is advice. Only what breaks the film or the brand stops it (24 Dec 2026)
        if not ok and message not in notes:
            notes.append(message)
    errors = valid_types(p, b)
    check(not errors, " | ".join(errors))
    check(b["category"] != "other" and b["specialist_review"] != "required", "Discovery only. Resolve category or specialist review.")
    check(p["brand"] == b["brand"], "Wrong brand")
    require(p, "level_reason pattern message timing_basis", "Story")
    level = p["level"]
    check(1 <= level <= b["max_level"], "Brand role outside brief")
    swap = p["swap_test"]
    require(swap, "why", "Swap test")
    check(type(swap["replaceable"]) is bool, "Record swap outcome")
    if level >= 3:
        check(not swap["replaceable"], "A rival must break the plot device or character beat")
    else:
        require(swap, "detail_lost", "Supporting role")
        check(b["facts"][swap["fact"]]["distinctive"] is True, "Name the sourced distinctive detail")
    discovery = p["discovery"]
    require(discovery, "audience_question visible_outcome likely_inference next_curiosity", "Story")
    if b["category"]=="game":
        gameplay(p["beats"],b["facts"],p["representation"]=="illustration",discovery,choice)
        no_intro(p["beats"],b["brand"])
    check(p["representation"] in ("property", "screen", "illustration", "original", "footage"), "Unknown representation")
    assets(b, p, scope, root)
    end, hook = p["duration_s"], p["hook_end_s"]
    first, turn, name, payoff, echo = [p[key]["at_s" if key != "anchor" else "first_seen_s"]
                                        for key in ("anchor", "turn", "first_named", "payoff", "echo")]
    craft(0 < hook <= turn < payoff < end, "Require hook, turn and consequence in order")
    craft(0 <= first <= name < payoff and name >= hook, "Place the name naturally after the hook and before payoff")
    craft(first <= hook or kept_opening(p, first) or p["format"] == "audio mention", "Missing early recognition")
    craft(p["anchor"]["addressed_in_hook"] is False, "Do not pitch inside the hook")
    require(p["anchor"], "asset", "Anchor")
    require(p["first_named"], "how", "Name")
    for k in ("turn", "payoff", "echo"):
        require(p[k], "what", k)
    craft(payoff <= echo < end, "Keep a callback with or after the payoff")
    check(p["payoff"]["brand_role"] in (("caused",) if level >= 3 else ("caused", "present")),
          "Payoff does not fit the chosen role")
    card = p.get("end_card") or {}
    check(card.get("at_s") is None and not card.get("text") and not card.get("kind"), "Remove the brand ending")
    beats, t, changes, linked = p["beats"], 0, [0], set()
    craft(len(beats) >= 4, "Cover the hook, development, turn and payoff")
    name_rex = name_re(b["brand"])
    mentions = 0
    copy = [p.get("title", ""), p.get("description", "")]
    if p["platform"] == "youtube":
        check(not name_rex.search(copy[0]) and len(copy[0]) < 100, "Use a story-led YouTube title")
    if p["platform"] == "instagram":
        check(not copy[1] and copy[0].count("#") <= 3, "Use one natural caption in title")
        check(not re.search(name_rex.pattern + r"[\s.!?]*$", copy[0], re.I), "Remove the trailing brand suffix")
    for i, beat in enumerate(beats):
        a, z = beat["start_s"], beat["end_s"]
        check(abs(t-a) <= .05 and 0 <= a < z <= end, f"Beat {i+1} has a gap, overlap or invalid duration")
        t = z
        require(beat, "story shot_note", f"Beat {i+1}")
        spoken, caption = beat.get("spoken", ""), beat.get("caption", "")
        copy.extend([spoken, caption])
        mentions += len(name_rex.findall(spoken))
        named = name_rex.search(spoken + " " + caption)
        if named:
            craft(z > name and a >= hook and i < len(beats)-1, "Remove early or ending name reminders")
        check(type(beat["brand_focus"]) is bool and type(beat["story_moves"]) is bool, "Declare beat function")
        if beat["brand_focus"] or named:
            craft(beat["story_moves"] and a >= hook, "No promotional pause or hook pitch")
        times = beat["changes_s"]
        check(isinstance(times, list) and all(a <= x <= z for x in times) and (times or text(beat.get("hold"))),
              "List changes or explain a deliberate hold")
        changes.extend(times)
        refs = beat["facts"]
        unique(refs, 0, "Beat evidence")
        check(set(refs) <= b["facts"].keys(), "Unknown fact in a beat")
        if beat.get("brand") or beat["brand_focus"] or named or a <= turn < z or a <= payoff < z:
            check(refs and text(beat.get("inference")), "Map the audience inference and evidence for each product moment")
        linked.update(refs)
    check(abs(t-end) <= .05, "The beats do not fill the runtime")
    craft(mentions <= 1, "The brand name is spoken more than once")
    check(p["idea"]["stands_on"] in {b["facts"][k]["statement"] for k in linked}, "Show the distinctive fact in the story")
    if level < 3:
        check(swap["fact"] in linked, "Supporting detail must be visible")
    check(set(p["claims"]) <= set(b["provable_claims"]) & {b["facts"][k]["statement"] for k in linked},
          "Unsupported claim or missing beat evidence")
    for line in copy:
        check(not SALES.search(line) and not any(ord(c) in (59, 8212) for c in line), "Remove sales or disallowed copy")
    for item in p["joke_as_claim"]:
        require(item, "thing", "Fictional element")
        check(type(item["real_feature"]) is bool and type(item["could_pass_as_real"]) is bool and
              (item["real_feature"] or not item["could_pass_as_real"]), "Fiction might imply a real feature")
    changes = sorted(changes + [end])
    if not .35 <= turn/end <= .55 or echo < .85*end or any(y-x > 3 for x, y in zip(changes, changes[1:])):
        notes.append("Check pacing against the cited rhythm and timing rationale")
    def report(status, message):
        check(status != "FAIL", message)
        if status == "WARN":
            notes.append(message)
    def gate(ok, message, warn_only=False):
        if not ok:
            report("WARN" if warn_only or message.startswith("pace:") else "FAIL", message)
    check(p["origin"] in ORIGINS and bool(p.get("source_video")) == (p["origin"] == "existing video"), "Check story origin")
    if p["origin"] == "scouted":
        check_scout(p["scout"], gate, report)
    check_remake(p, gate, report)
    if p["format"] == "audio mention":
        check(level <= 2 and mentions == 1 and
              any(name_rex.search(x.get("spoken", "")) and x["start_s"] <= name < x["end_s"] for x in beats),
              "An audio mention needs one timed line in a supporting role")
        require(p["name_off_test"], "why", "Name-hidden story")
        check(p["name_off_test"]["good_story"] is True, "Story must work without the label")
    else:
        check_weave(p, 0, gate, report)
    check_turn(p, gate, report)
    check_claims(p, b, gate, report)
    check_screens(p, gate, report)
    check_working(p, gate, report)
    w = p["what_it_is"]
    require(w, "text", "Category cue")
    check(w["how"] in ("character line", "visible use", "on-screen word") and 0 <= w["at_s"] < end,
          "Show the category in the story")
    if full:
        check_opening(p, gate)
        if len(p["comparisons"])==1 and p["comparisons"][0].get("method")=="ranked":
            check(p["origin"]=="scouted","Keep sequential comparison for supplied originals")
        else:
            check_comparisons(p, gate, report)
            check(len(p["comparisons"]) == 2 and all(len(r["judges"]) == 3 for r in p["comparisons"]),
                  "Require two rounds of three valid ballots each")
            judges = [j for r in p["comparisons"] for j in r["judges"]]
            unique([j["session"] for j in judges], 6, "Fresh judge sessions")
            check(all(j.get("objection") is False for j in judges), "Resolve judge objections")
            for i, r in enumerate(p["comparisons"]):
                check(sum(j["read_first"] == r["champion"] for j in r["judges"]) == 2-i,
                      "Alternate the majority reading order")
        check_voice(p, b, gate, report)
        for row in p["changes_to_story"]:
            require(row, "what why", "Story change")
        for q in questions("director"):
            check(text(p["answers"].get(q)), f"Missing director answer {q}")
        require(p, "comment_bait title", "Plan")
    return mentions


def review_answers(doc, role):
    answers = doc["answers"]
    for q in questions(role):
        check(isinstance(answers.get(q), str) and answers[q].strip(), f"Missing {role} answer {q}")
    check(max(Counter(norm(t) for t in answers.values()).values()) <= 5, "Repeated review answers")
    return answers


def uncertain(s):
    return re.search(r"\b(?:maybe|possibly|perhaps|uncertain|unsure|not (?:really )?(?:sure|certain)|"
                     r"(?:cannot|can't|don't|couldn't|do not|didn't) (?:quite )?(?:recall|remember|tell|know)|"
                     r"(?:my )?guess is|no idea)\b",s.replace("’","'"),re.I)


def conflict(q,answer):
    """Catch explicit reversals. Leave interpretation of less clear prose to the existing reviewer."""
    line=norm(answer).replace("’","'").replace("n't"," not")
    rules={
        "54": r"(?:felt like|obviously|was|is) (?:a |an )?(?:sales pitch|obvious ad|advertisement|ad\b)",
        "60": r"(?:stopped|paused|froze|stalled|interrupted).{0,55}(?:brand|name|product|logo|show|pitch)|(?:brand|name|logo).{0,35}(?:interrupted|stopped|paused)",
        "68": r"(?:felt|was|am) (?:misled|deceived|tricked|fooled)",
        "96": r"(?:not |isn't |aren't |never )(?:all |fully )?(?:true|accurate|verified|supported|provable)|(?:unverified|unsupported|false|misleading) (?:claim|promise|feature)",
        "97": r"(?:not|cannot|never|refuse to|decline to) (?:yet |recommend )?(?:repost|share|publish|post|approve)|(?:revise|fix|change).{0,45}before (?:a |we )?(?:repost|shar|publish)",
        "98": r"(?:is|are|was|were|gets?|partly|partially) (?:partly |partially )?(?:covered|cropped|hidden|obscured|blocked|cut off)|(?:overlaps?|enters?|under) (?:the )?(?:buttons|ui|controls|shaded area)|(?:ui|buttons|controls) (?:obscure|cover|hide|block)"
    }
    for hit in re.finditer(r"\b(?:"+rules[q]+r")",line):
        if not re.search(r"\b(?:nothing|never|neither|not|no|without|wasn't|isn't|didn't) (?:\w+ )?$",line[:hit.start()]):
            return True
    return False


PLATFORM = re.compile(r"\b(?:phones?|mobile|computers?|pc|consoles?|tablets?|platforms?|devices?|browsers?|real gameplay)\b", re.I)


def kind_named(answer, b):
    """73b. Doubt about the platform alone is no doubt about the kind: "A game, I cannot tell if for phone or computer" passes."""
    names = lambda x: any(re.search(rf"\b{re.escape(k)}s?\b", x, re.I) for k in words(b.get("kind_words")))
    parts = re.split(r"(?<=[.!?])\s+", str(answer).replace("\u2019", "'"))
    rest = " ".join(x for x in parts if not (UNSURE.search(x) and PLATFORM.search(x) and not names(x)))
    return kind_known({"73b": rest}, b) and not uncertain(rest)


def ad_joke(p):
    """The film talks about ads in general in its first three seconds. A label such as "#ad" or "paid ad" is no joke."""
    return any(b["start_s"] < 3 and re.search(r"(?<!#)\bads\b", b.get("caption") or "", re.I) for b in p["beats"])


def viewer(doc, b, notes, plan):
    ans = review_answers(doc, "viewer")
    require(doc, "recap", "Unaided recap")
    told = ad_joke(plan) and re.match(r"^\s*yes\b", ans["54"], re.I)
    if told:
        notes.append("The opening line itself jokes about ads, so a yes at 54 is expected. " + ans["54"][:200])
    for k in ("60", "68") if told else ("54", "60", "68"):
        check(re.match(r"^\s*no\b", ans[k], re.I) and not conflict(k,ans[k]), f"Viewer objection at {k}")
    for k, meaning in (("child", "a 12 year old would not follow it"), ("like", "an ordinary person would not enjoy it")):
        check(re.match(r"^\s*yes\b", ans[k], re.I), f"Viewer says {meaning}: {ans[k][:200]}")
    check(name_re(b["brand"]).search(ans["72"]) and not uncertain(ans["72"]), "Unaided name recall failed")
    if b["campaign_goal"] == "awareness":
        check(kind_named(ans["73b"], b), "Wrong or uncertain category for awareness")
    notes.append("Interest is diagnostic. " + ans["74"][:200])


def marketing(doc, b):
    ans = review_answers(doc, "marketing")
    for k in ("96", "97"):
        check(re.match(r"^\s*yes\b", ans[k], re.I) and not conflict(k,ans[k]), f"Marketing objection at {k}")
    check(not conflict("98",ans["98"]), "Marketing objection at 98. Inspect the UI and identity conflict.")
    for key in ("recall", "natural", "interpretation", "payoff", "claims", "repost", "ui", "identity", "rights", "disclosure"):
        item = doc["findings"][key]
        require(item, "evidence", key)
        check(item["verdict"] == "PASS", f"Unresolved marketing finding on {key}")
    check(doc["conflicts"] == [], "Conflicting answers require review")
    check(doc["category"] == "PASS" if b["campaign_goal"] == "awareness" else doc["category"] in ("PASS", "UNCERTAIN"),
          "Check product category")
    require(doc, "interest_reason", "Marketing review")
