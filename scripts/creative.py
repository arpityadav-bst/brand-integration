"""Evidence checks for a single slot. The caller supplies original job records."""
from datetime import datetime, timezone
from policy import MINDS, check, digest, norm, read, require, text, unique


def moment(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    check(t.tzinfo is not None and t <= datetime.now(timezone.utc), "Need a completed job with an offset timestamp")
    return t


class Records:
    def __init__(self, root):
        self.root = root
        self.sessions = set()
        self.jobs = set()
        self.ends = {}
        self.raw = {}
        self.excluded = {}
        self.candidates = {}

    def take(self, role, binding, after=(), independent=True):
        row = read(self.root / (role + ".json"))
        require(row, "role job session started finished input_id", role)
        check(row["role"] == role and row["input_id"] == binding, f"Stale or mismatched {role} receipt")
        check(row["job"] not in self.jobs, f"Reused job for {role}")
        self.jobs.add(row["job"])
        if independent:
            check(row.get("isolated") is True and row["session"] not in self.sessions,
                  f"{role} requires a fresh isolated session")
        self.sessions.add(row["session"])
        start, end = moment(row["started"]), moment(row["finished"])
        check(start <= end and all(self.ends[key] <= start for key in after),
              f"Invalid ordering for {role}")
        self.ends[role] = end
        output = row.get("output")
        check(isinstance(output, dict) and output, f"{role} needs original structured output")
        self.raw[role] = row
        return output

    def bind(self, *roles):
        return digest([self.raw[k] for k in roles])


def visual_move(before, action, result, question, fact):
    """Compare observable stages, independent of the caption and author's retell."""
    stages=[norm(s) for s in (before,action,result)]
    check(len(set(stages))==3 and all(text(s) for s in stages),"Need three distinct visible stages")
    check(norm(question) not in stages,"Ask a separate player question")
    for term in fact.get("unsupported_phrases",[]):
        check(text(term) and norm(term) not in norm(question),"Player question assumes unsupported control: "+term)
    return stages


def exercise(out, lens, facts, game=False):
    for field, count in (("perspectives", 4), ("banned", 3), ("titles", 12)):
        unique(out.get(field), count, f"{lens}.{field}")
    titles = out["titles"]
    check(all(len(t.split()) <= 8 for t in titles), f"{lens} titles must be short")
    check({norm(t) for t in titles}.isdisjoint(norm(t) for t in out["banned"]), f"{lens} used a banned idea")
    choices = out["expanded"]
    check(isinstance(choices, list) and len(choices) == 3, f"{lens} needs three expansions")
    for x in choices:
        require(x, "title story entry turn feeling retell fact", lens)
        check(x["title"] in titles and x["fact"] in facts, f"{lens} needs a real title and sourced fact")
        if game:
            check(facts[x["fact"]].get("move"),f"{lens} stands on a feature name. Use a fact with a recorded move")
            require(x,"visible_before player_action visible_result player_question",lens)
            before,action,result=visual_move(x["visible_before"],x["player_action"],x["visible_result"],
                                             x["player_question"],facts[x["fact"]])
            scene=norm(x["story"])
            a=scene.find(before)
            b=scene.find(action,a+len(before))
            check(a>=0 and b>=0 and result in scene[b+len(action):] and action not in result and result not in action
                  and norm(x["player_question"])!=norm(x["retell"]),
                  f"{lens} needs a visible player action between the starting state and result")
    unique([x["title"] for x in choices], 3, lens)
    # Detect a repeated middle with only the first and last lines exchanged.
    bodies=[]
    for x in choices:
        body=norm(x["story"]).removeprefix(norm(x["entry"])).removesuffix(norm(x["turn"])).strip()
        bodies.append(body or norm(x["story"]))
    check(len(set(bodies))>1,f"{lens} repeats one scene three times. Change the choice, demonstration or consequence.")


def exclusions(reply, lens):
    """An older HOLD or a shared defect cannot be inferred away from prose."""
    require(reply, "reason verdict", lens)
    verdict = reply["verdict"]
    check(verdict in ("PASS", "HOLD"), "Invalid critique verdict")
    if "items" not in reply:
        check(verdict == "PASS" and "scope" not in reply, f"Unresolved {lens}-critique")
        return {}
    items = reply["items"]
    check(reply.get("scope") == "items" and isinstance(items, list) and len(items) == 3,
          f"Shared or incomplete {lens} critique")
    blocked = {}
    for i, item in enumerate(items, 1):
        require(item, "verdict reason", lens)
        check(item["verdict"] in ("PASS","HOLD"), "Invalid item verdict")
        if item["verdict"] == "HOLD":
            blocked[lens+str(i)] = item["reason"]
    check((verdict == "HOLD") == bool(blocked), "Conflicting critique verdicts")
    return blocked


def corrected(draft, reply, change, lens, facts):
    require(reply, "reason", lens)
    check(reply.get("verdict") == "HOLD" and reply.get("scope") != "shared", "Need an individual hold")
    i = change["index"]
    check(type(i) is int and 1 <= i <= 3, "Select one expansion")
    if "items" in reply:
        check(lens+str(i) in exclusions(reply,lens), "Repair only a held expansion")
    else:
        check("scope" not in reply, "Incomplete verdict")
    old = draft["expanded"][i-1]
    new = change["replacement"]
    check(set(new) == set(old) and all(old[k] == new[k] for k in ("fact","title")),
          "Keep the original title and verified fact")
    check(any(norm(old[k]) != norm(new[k]) for k in ("story","entry","turn")), "No unchanged retries")
    out = dict(draft, expanded=list(draft["expanded"]))
    out["expanded"][i-1] = new
    exercise(out,lens,facts)
    return out


def selected_facts(b,slot):
    direction=slot.get("direction")
    if isinstance(direction,dict) and "facts" in direction:
        return {k:b["facts"][k] for k in direction["facts"]}
    return b["facts"]


def bundled(reply):
    check(isinstance(reply,dict) and set(reply)==set(MINDS),"Require all three independent exercises")
    for lens in MINDS:
        row=reply[lens]
        require(row,"verdict reason scope",lens)
        check(row["scope"]!="shared",f"Shared {lens} critique: {row['reason']}")
        check("items" in row,"Need three individual judgments per lens")
        exclusions(row,lens)
    return reply


def explore(records, b, slot, binding, game=False):
    facts=selected_facts(b,slot)
    review_only = slot["method"] == "local-with-critiques"
    check(review_only or slot["method"] == "independent", "Unknown ideation method")
    results, raw = {}, []
    for lens in MINDS:
        out = records.take(lens, binding, independent=not review_only)
        exercise(out, lens, facts,game)
        results[lens] = out
        raw.append(lens)
    unique([digest(sorted(map(norm, results[k]["titles"]))) for k in MINDS], 3, "Independent title sets")
    if review_only:
        combined=slot.get("critique_mode")=="combined"
        if combined:
            panel=bundled(records.take("concepts",records.bind(*MINDS),MINDS))
            raw.append("concepts")
        for lens in MINDS:
            key = "concepts" if combined else lens + "-critique"
            critique = panel[lens] if combined else records.take(key, records.bind(lens), [lens])
            if not combined:
                raw.append(key)
            correction = records.root / (lens+"-change.json")
            if correction.exists():
                change = read(correction)
                results[lens] = corrected(results[lens],critique,change,lens,facts)
                exercise(results[lens],lens,facts,game)
                name = lens+"-recheck"
                review = records.take(name,digest([records.bind(key),change]),[key])
                # Only the corrected idea has to pass. Whatever either reader held stays out.
                fixed = lens+str(change["index"])
                check("items" in review, "Correction unresolved")
                again = exclusions(review,lens)
                check(fixed not in again, "Correction unresolved")
                before = {k:v for k,v in exclusions(critique,lens).items() if k != fixed}
                records.excluded.update({**again,**before})
                raw.append(name)
            else:
                records.excluded.update(exclusions(critique,lens))
    records.candidates = {k:[None if k+str(i) in records.excluded else x
                             for i,x in enumerate(out["expanded"],1)] for k,out in results.items()}
    check(len(records.excluded) < 9, "No eligible ideas")
    return raw


def eliminate(records, raw):
    return cut(records.take("kill", records.bind(*raw), raw, independent=False), records.excluded)


def cut(kill, excluded):
    """The rules for one elimination. Also run before it is filed, so a slip can still be edited."""
    require(kill, "control", "Elimination")
    pool = kill["pool"]
    check(isinstance(pool, dict) and len(pool) >= 5, "Need five anonymous pitch options including a control")
    unique([x["pitch"] for x in pool.values()], 5, "Pitches")
    check(kill["control"] in pool, "Missing plain control")
    origins = {f"{lens}{i}" for lens in MINDS for i in range(1, 4)}
    check(set(kill["decisions"]) == origins, "Record the kill decision for all nine expansions")
    for key, row in kill["decisions"].items():
        require(row, "reason", key)
        check(type(row["keep"]) is bool, f"{key} needs a decision")
        check(key not in excluded or not row["keep"], f"Cannot retain held idea {key}")
    for key, row in pool.items():
        check(len(key) == 1 and key in "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "Use neutral single-letter pitch IDs")
        if key == kill["control"]:
            continue
        require(row, "swap deletion retell originality", key)
        unique(row["from"], 1, key)
        check(all(origin in origins and kill["decisions"][origin]["keep"] for origin in row["from"]),
              f"{key} cites a rejected or missing idea")
    return kill


def ballot(records, kill):
    jury = records.take("jury", records.bind("kill"), ["kill"])
    ranking = jury["ranking"]
    unique(ranking, len(kill["pool"]), "Jury order")
    check(set(ranking) == set(kill["pool"]) and ranking[-1] == kill["control"]
          and jury.get("last_tied") is False, "Control must be strictly last")
    unique(jury["eligible"], 1, "Qualified pitches")
    check(set(jury["eligible"]) <= set(ranking[:-1]), "Unknown pitch or control marked eligible")
    check(all(text(jury["reasons"].get(k)) for k in ranking), "Preserve the reason for each jury ranking")
    return [k for k in ranking if k in jury["eligible"]][:3]


def chosen(records, kill, finalists, plan, brief):
    idea = plan["idea"]
    require(idea, "video_type engine open_door stands_on retell swap_rival swap_breaks delete_loses", "Idea")
    decision = idea["jury"]
    key = decision["chosen"]
    check(decision["ranking"] == records.raw["jury"]["output"]["ranking"] and key in finalists,
          "Select a qualified finalist for this exact slot")
    check(idea["pitch"] == kill["pool"][key]["pitch"], "Selected pitch changed after jury")
    check(decision.get("by") in ("user", "delegated") and text(decision.get("evidence")), "Missing selection authority")
    check(norm(idea["swap_rival"]) != norm(brief["brand"]), "Name a different rival")
    check(idea["stands_on"] in {x["statement"] for x in brief["facts"].values() if x.get("distinctive") is True},
          "Ground the story in a distinctive observation")
    check(norm(brief["brand"]) in norm(idea["retell"]), "The natural retell needs the identity")
    require(idea["feeling"], "what", "Feeling")
    check(0 <= idea["feeling"]["at_s"] <= plan["duration_s"], "Feeling outside story")
    for lens in MINDS:
        check(idea["minds"][lens] in [x["title"] for x in records.raw[lens]["output"]["expanded"]],
              f"Preserve the actual {lens} finalist")
