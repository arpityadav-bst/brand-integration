"""One balanced, blind comparison of three original scripts."""
from policy import check, digest, require, text, unique
from concerns import PATTERNS
from opening import beats

ORDERS=("ABC","BCA","CAB")
ROLES=("rank1","rank2","rank3")
GUIDANCE=('A suggestion about taste, pacing or style belongs in reasons. Reserve objection for a concrete '
          'misleading claim, unreadable or broken story, safety problem or lost product meaning. '
          'Tag interruption on any line, spoken or written, whose only job is to introduce the product. Flag cues implying real features. Lack of access to facts alone is no objection. Put explanations only in reasons. '
          'Use exact tag strings in risks, for example {"1":["claim"],"2":[],"3":["pacing"]}. '
          'If objecting, include blocker with scope script, premise or shared, code and evidence. '
          'Use code claim, clarity, safety or meaning. Use premise only if all three scripts fail because of that specific idea. Shared means the source, brief or format is unsafe for alternatives too.')


def panels(versions):
    check(set(versions)==set("ABC"),"Develop all three scripts before ranking")
    scripts={k:beats(v) for k,v in versions.items()}
    unique([digest(s) for s in scripts.values()],3,"Distinct scripts")
    for role,order in zip(ROLES,ORDERS):
        yield role,order,[scripts[k] for k in order]


def ballot(order,receipt,*,inspect=False):
    out=receipt["output"]
    ranking=out["ranking"]
    check((out.get("objection") is False or inspect and out.get("objection") is True)
          and out.get("margin") in ("clear","close"),
          "Objection or missing margin. Preserve this ballot.")
    check(isinstance(ranking,list) and all(type(i) is int for i in ranking)
          and sorted(ranking)==[1,2,3],"Need a complete ranking without ties or abstentions")
    # A stray field with nothing in it says nothing. One with words in it still stops the ballot.
    filled=lambda rows: {k:v for k,v in rows.items() if k in "123" or v} if isinstance(rows,dict) else rows
    reasons,risks=filled(out["reasons"]),filled(out["risks"])
    require(reasons,"1 2 3","Explain each script")
    check(isinstance(risks,dict) and set(reasons)==set(risks)==set("123") and
          all(isinstance(tags,list) and all(isinstance(t,str) and t in PATTERNS for t in tags) for tags in risks.values()),
          "Give valid concerns for all three scripts")
    def remap(rows):
        return {letter:rows[str(i)] for i,letter in enumerate(order,1)}
    curious=out.get("curiosity")
    check(isinstance(curious,dict) and set(curious)==set("123") and set(curious.values())<={"PASS","HOLD"},
          "Say PASS or HOLD on curiosity for each script")
    result=dict(session=receipt["session"],order=order,ranking=[order[i-1] for i in ranking],
                reasons=remap(reasons),risks=remap(risks),margin=out["margin"],objection=out["objection"],
                curiosity=remap(curious))
    block=out.get("blocker")
    if out["objection"]:
        require(block,"scope code evidence","Explain the objection")
        check(block["scope"] in ("script","premise","shared") and
              block["code"] in ("claim","clarity","safety","meaning"),"Unknown objection")
        result["blocker"]=block
    else:
        check(not block,"Resolve conflicting objection and blocker")
    return result


def isolated_loser(j,winner):
    import re
    block=j["blocker"]
    if block["scope"]!="script" or block["code"]=="safety":
        return False
    evidence=block["evidence"]
    refs=re.findall(r"\b(?:script|version|option)\s+([123])\b",evidence,re.I)
    pos=block.get("script")
    if pos is None and len(refs)==1 and re.match(r"^Script [123] says ",evidence):
        pos=int(refs[0])
    if (type(pos)!=int or pos not in (1,2,3) or any(int(n)!=pos for n in refs)
        or re.search(r"\b(both|winner|all|shared|scripts|versions|options|others?|also|and [123])\b",evidence,re.I)):
        return False
    target=j["order"][pos-1]
    return (target!=winner and block["code"] in j["risks"][target] and
            block["code"] not in j["risks"][winner])


def split_choice(judges,choice):
    """Three judges, three favourites, nobody objecting. No extra vote. The user picks, or the best combined order wins."""
    require(choice,"winner by authority reason","Split decision")
    check(choice["winner"] in ("A","B","C") and choice["by"] in ("user","delegated"),"Name the script and who chose it")
    check(not any(j["objection"] for j in judges),"A split with an objection stays on hold")
    if choice["by"]=="delegated":
        total={k:sum(j["ranking"].index(k) for j in judges) for k in "ABC"}
        best=[k for k in total if total[k]==min(total.values())]
        check(best==[choice["winner"]],"A delegated pick takes the single best combined order. Ask the user instead")
    return choice["winner"]


def decide(judges,choice=None):
    check([j["order"] for j in judges]==list(ORDERS),"Rotate the three reading positions")
    unique([j["session"] for j in judges],3,"Independent script judges")
    first=[j["ranking"][0] for j in judges]
    split=not any(first.count(k)>=2 for k in first)
    check(split or choice is None,"A majority already decided. Remove split.json")
    check(not split or choice is not None,"No first-place majority. Keep the split decision. "
          "Record the choice in split.json with winner, by, authority and reason")
    winner=split_choice(judges,choice) if split else max("ABC",key=first.count)
    check(sum(j["curiosity"][winner]=="PASS" for j in judges)>=2,
          "The winning script leaves the judges curious about the story, not the product. Rework the idea before more reviews")
    for j in judges:
        if j["objection"]:
            check(isolated_loser(j,winner),"Script objection. "+j["blocker"]["evidence"])
    return dict(stage="script",method="ranked",winner=winner,judges=judges,**({"split":choice} if split else {}))


def check_revision(original,target,correction):
    require(correction,"reason evidence","Winning-script correction")
    check(correction["original"]==digest(original) and correction["corrected"]==digest(target)
          and correction["preserves_decision"] is True,"Review the exact edit against the winning decision")
    check([(x["start_s"],x["end_s"]) for x in original]==[(x["start_s"],x["end_s"]) for x in target],
          "Retiming the winning script needs a new direction")


def verify(p,folder,records):
    from policy import read
    versions=read(folder/"versions.json")
    judges=[]
    for role,order,scripts in panels(versions):
        records.take(role,digest(scripts),["jury"])
        judges.append(ballot(order,records.raw[role],inspect=True))
    expected=decide(judges,read(folder/"split.json") if (folder/"split.json").is_file() else None)
    check(p["version"]==expected["winner"],"Use the decided winner")
    notes=p["comparisons"][0]["kept_from_loser"]
    check(set(notes)==set("ABC")-{p["version"]} and all(text(v) for v in notes.values()),
          "Account for both losing scripts")
    check(p["comparisons"]==[dict(expected,kept_from_loser=notes)],"Ranked comparison changed")
    original=versions[p["version"]]["beats"]
    target=(read(folder/"records/opening-source.json") if p["opening"]["kept_or_new"]=="new" else p)["beats"]
    if original!=target:
        check((folder/"revision.json").is_file(),"Winning script differs from reviewed version")
        check_revision(original,target,read(folder/"revision.json"))
