"""One decision procedure for scheduling and replaying conditional opening checks."""
import random
from policy import MINDS, LENSES, check, digest, local, file_id, read, require, text


def beats(version,stop=None):
    out=[]
    for x in version["beats"]:
        if stop is not None and x["start_s"]>=stop:
            continue
        row={k:x.get(k,"") for k in ("start_s","end_s","story","spoken","caption")}
        if stop is not None and row["end_s"]>stop:
            require(x,"opening_excerpt","Cut the opening packet at ten seconds")
            row=dict(start_s=x["start_s"],end_s=stop,story=x["opening_excerpt"])
        out.append(row)
    return out


def rating(x):
    return type(x) in (int,float) and 1<=x<=10


def decide(source,method,ask,stills,fits=None):
    """ask returns the original output or None while the named job is pending."""
    current=beats(source,10)
    original=ask("opening",dict(task="Rate likelihood of staying from 1 to 10. Record score, strong_claim_or_question and swipe_points.",
                                opening=current),[],True)
    if original is None:
        return
    points=[]
    def swipes(reply):
        row=reply["swipe_points"]
        if isinstance(row,list):  # a small record says the same as a quote, keep every word of it
            row=[" ".join(f"{k} {v}." for k,v in x.items()) if isinstance(x,dict) and x else x for x in row]
        check(isinstance(row,list) and all(map(text,row)),"List swipe points as short quotes")
        points.extend(row)
    swipes(original)
    score=original["score"]
    check(rating(score) and type(original["strong_claim_or_question"]) is bool,"Malformed opening response")
    keep=dict(kept_or_new="kept",current_stay=score,points=points)
    if score>=7 and original["strong_claim_or_question"]:
        return keep
    local_mode=method=="local-with-critiques"
    roles=["opening-"+k for k in MINDS]
    drafts=[ask(role,dict(task=LENSES[lens]+" Return two options as timed opening beat lists or leave=true with reason. Keep the same timing, ending and ten-second boundary. Keep any starting state, choice, move and product name the story shows.",
                opening=current,ending=beats(source)[-1]),["opening"],not local_mode) for lens,role in zip(MINDS,roles)]
    if any(d is None for d in drafts):
        return
    fixed={i for i,x in enumerate(current) if i==len(source["beats"])-1 or x["end_s"]!=source["beats"][i]["end_s"]}
    def restore(row):  # the ending and a partial beat are never up for rewriting, so the original stands
        if not fixed or not isinstance(row.get("options"),list) or not all(isinstance(o,list) and len(o)==len(current) for o in row["options"]):
            return row
        return dict(row,options=[[current[i] if i in fixed else x for i,x in enumerate(o)] for o in row["options"]])
    drafts=[restore(d) for d in drafts]
    options=[current]
    origin={}
    dropped=False
    for lens,row in zip(MINDS,drafts):
        if row.get("leave") is True:
            check(text(row.get("reason")) and not row.get("options"),"Explain why the opening should stay")
            continue
        check(isinstance(row["options"],list) and len(row["options"])==2,"Supply two alternatives or leave it")
        for opt in row["options"]:
            check(isinstance(opt,list) and len(opt)==len(current),"Preserve opening timing")
            for before,after in zip(current,opt):
                check(set(before)==set(after) and text(after["story"]) and
                      all(before[k]==after[k] for k in ("start_s","end_s")) and
                      all(isinstance(after[k],str) for k in after.keys()-{"start_s","end_s"}),"Invalid opening option")
            if fits and not fits(opt):
                dropped=True
            else:
                origin.setdefault(digest(opt),set()).add(lens)
                if opt not in options:
                    options.append(opt)
    if local_mode:
        replies=[ask(role+"-critique",dict(task="Check this opening exercise. Give verdict PASS or HOLD and reason.",
                    opening=current,exercise=draft),[role],True) for role,draft in zip(roles,drafts)]
        if any(x is None for x in replies):
            return
        check(all(x.get("verdict") in ("PASS","HOLD") and text(x.get("reason")) for x in replies),"Opening critique unresolved")
        held={lens for lens,x in zip(MINDS,replies) if x["verdict"]=="HOLD"}
        if held:  # As with ideas, a held exercise is out. The approved ones and the current opening remain.
            dropped=True
            options=[o for o in options if o==current or origin[digest(o)]-held]
        roles=[k+"-critique" for k in roles]
    if len(options)==1:
        check(dropped or all(d.get("leave") is True for d in drafts),"Duplicate alternatives. Give a real choice or leave it")
        return keep
    random.Random(digest(options)).shuffle(options)
    def compare(role,items,after):
        reply=ask(role,dict(task="How likely are you to stay? Return scores (1 to 10) in presented order and swipe_points.",options=items),after,True)
        if reply is None:
            return
        swipes(reply)
        scores=reply["scores"]
        check(isinstance(scores,list) and len(scores)==len(items) and all(map(rating,scores)),"Score every opening")
        return scores
    scores=compare("opening-text",options,roles)
    if scores is None:
        return
    prior=["opening-text"]
    keep["current_stay"]=scores[options.index(current)]
    better=[x for x,s in zip(options,scores) if s>keep["current_stay"]]
    if not better:
        return keep
    choice=better[0]
    if len(better)>1:
        pick=ask("opening-memory",dict(task="Which start lasts in memory and feeling? Return one-based pick or TIE and reason.",
                 options=better,story=beats(source)),prior,True)
        if pick is None:
            return
        require(pick,"reason","Opening choice")
        if pick["pick"]=="TIE":
            return keep
        check(type(pick["pick"]) is int and 1<=pick["pick"]<=len(better),"Unknown opening")
        choice=better[pick["pick"]-1]
        prior=["opening-memory"]
    pair=stills([current,choice])
    if pair is None:
        return
    left=compare("opening-stills-1",pair,prior)
    right=compare("opening-stills-2",pair[::-1],prior)
    if left is None or right is None:
        return
    keep["current_stay"]=(left[0]+right[1])/2
    if left[1]>left[0] and right[0]>right[1]:
        keep.update(kept_or_new="new",new_stay=(left[1]+right[0])/2,opening=choice)
    return keep


def images(folder,options):
    data=read(folder/"opening-stills.json")
    check(data["input_id"]==digest(options),"Stale opening stills")
    result=[]
    for opt,name in zip(options,("a","b")):
        path=local(folder,data[name])
        check(path.suffix.lower() in (".png",".jpg",".jpeg") and path.stat().st_size,"Missing opening stills")
        result.append(dict(opening=opt,image=data[name],sha256=file_id(path)))
    check(result[0]["sha256"]!=result[1]["sha256"],"Identical opening stills")
    return result


def verify(p,folder,method,records,guard=None):
    info=p["opening"]
    source=read(folder/"records/opening-source.json") if info["kept_or_new"]=="new" else p
    def replay(role,material,after,blind):
        return records.take(role,digest(material),after or ["jury"],independent=blind)
    result=decide(source,method,replay,lambda options:images(folder,options),guard and guard(source["beats"]))
    for k in ("kept_or_new","current_stay","new_stay"):
        check(info.get(k)==result.get(k),"Use the verified opening decision and scores")
    check(set(result["points"])<={x["what"] for x in info["swipe_points"]},"Address every reported swipe point")
    if result["kept_or_new"]=="new":
        check(beats(p,10)==result["opening"] and len(source["beats"])==len(p["beats"]) and
              all(a==b for a,b in zip(source["beats"],p["beats"]) if a["end_s"]>10),
              "Only the winning opening may change")
    return [r for r in records.raw if r.startswith("opening")]
