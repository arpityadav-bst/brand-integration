"""Reconcile recurring ballot concerns once, on the exact winning story."""
import re
from policy import check,digest,require

PATTERNS={
    "specificity":r"\b(?:swapp?able|replaceable|interchangeable|generic|swap(?:ped)? (?:in|out|for)|(?:another|any)\b.{0,45}\b(?:game|app|resort|brand|product)\b.{0,40}\b(?:wear|take|fits?|replace|works?|swap)|barely sticks)\b",
    "interruption":r"\b(?:promotional pause|ad break|sales pitch|feels? (?:like )?(?:an? )?(?:ad|salesy)|(?:name|brand|title|box|logo)\b.{0,35}\b(?:interrupts?|stops?|competes?|pauses?|stalls?))\b",
    "claim":r"\b(?:unverified|unsupported|misleading|needs? (?:match )?verification|verify the (?:actual|exact))\b",
    "pacing":r"\b(?:too slow|lose[sd]? me|nearly (?:swipe|leave)|(?:might|would|i['’]d) (?:scroll|swipe)|feels? padded)\b",
    "clarity":r"\b(?:unclear|confusing|(?:couldn['’]t|cannot|can['’]t) (?:follow|tell)|missed why)\b",
}

def signals(reason):
    return {k for k,pattern in PATTERNS.items() if re.search(pattern,reason,re.I)}

def collect(rounds,winner,beats):
    issues={}
    direct=set()
    for contest in rounds:
        ranked=contest.get("method")=="ranked"
        labels=set("ABC") if ranked else {contest["champion"],contest["challenger"]}
        if winner not in labels:
            continue
        for j in contest["judges"]:
            require(j,"session","Preserve the ballot session")
            reason=j["reasons"][winner] if ranked else j["reason"]
            require(dict(reason=reason),"reason","Preserve every ballot rationale")
            risks=j["risks"]
            check(isinstance(risks,dict) and set(risks)==labels and
                  all(isinstance(tags,list) and set(tags)<=PATTERNS.keys() for tags in risks.values()),
                  "Record concern tags for every script")
            direct.update(risks[winner])
            for tag in sorted(set(risks[winner])|signals(reason)):
                issues.setdefault(tag,[]).append(reason)
    return dict(input_id=digest([winner,beats,issues,sorted(direct)]),issues=issues,direct=sorted(direct))

def validate(report,resolution,beats,facts):
    if not report["issues"]:
        return
    check(resolution.get("input_id")==report["input_id"],"Resolve the current winning script's concerns")
    rows=resolution.get("responses",{})
    check(set(rows)==set(report["issues"]),"Address every distinct concern before continuing")
    for tag,row in rows.items():
        require(row,"evidence reason",tag)
        check(row.get("status") in ("addressed","other_version"),"Unresolved "+tag)
        index=row.get("beat")
        check(type(index) is int and 1<=index<=len(beats),"Cite the exact winning beat for "+tag)
        if tag in ("specificity","claim") and row["status"]=="addressed":
            key=row.get("fact")
            check(key in facts and key in beats[index-1]["facts"],"Link the supporting fact to this beat")
            if tag=="specificity":
                check(facts[key].get("distinctive") is True,"Cite the visible distinctive detail")
        if row["status"]=="other_version":
            check(tag not in report["direct"],"An explicit concern about the winner cannot be assigned to the loser")
            require(row,"losing_detail","Explain which detail is absent from the winner")
