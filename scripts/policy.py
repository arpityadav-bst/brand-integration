"""Shared local Brand Integration rules. No provider or production dependencies."""
import hashlib
import json
import re
from datetime import date, datetime, timezone
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
BASE = HOME
BASE_HASH = "e6a6719c6cad21589c561029fda04402001fcdb951fce885d0cdcd01810d0044"
POLICY = "brand-integration-v3.0"
PROFILES = {
    "game": (
        "What can someone do in this game, and why does it matter to the player?",
        "Separate actual mechanics from illustration. Verify every implied action, reward and consequence.",
        "What could a player actually do here? Which result did the clip imply?"
    ),
    "travel": (
        "What would staying at this particular property feel like? What detail proves it?",
        "Use authorized property material. Distinguish nearby attractions from the stay. Verify access, inclusions, distances and season. Never promise a sighting.",
        "What would a guest expect on site or included in the stay? What belonged to the surrounding area?"
    ),
    "software": (
        "What task can the viewer repeat on the shown version and plan?",
        "Use real, cleared screens. Check access, actions and results. Redact private data before sharing.",
        "What task, result and access level would a user reasonably expect?"
    ),
    "general": (
        "What does this ordinary product do in a normal day, and for whom does it matter?",
        "Show only what the product really does. A joke may exaggerate a feeling, a size or a reaction, never the result of using it. No health, money, safety or comparison claim.",
        "What would a buyer expect to get or to happen after buying? Which part was plainly a joke?"
    ),
    "other": (
        "What would someone believe they can experience, do or obtain?",
        "Discovery only until the category, appropriate evidence, representation and review needs are resolved.",
        "Which expectations require evidence or specialist review?"
    ),
}
# An ordinary product stops here when one of these words describes it. A person decides, not the skill.
REGULATED = re.compile(r"\b(medicines?|medical|medication|drugs?|pharmacy|pills?|supplements?|vitamins?|health(?:care)?|therapy|clinics?|diets?|weight loss|cures?|"
                       r"loans?|banks?|banking|insurance|invest(?:ing|ments?)|trading|crypto|mortgages?|alcohol|beers?|wines?|whisk(?:e?y|ies)|vodka|liquor|"
                       r"gambling|betting|casinos?|lottery|tobacco|cigarettes?|vapes?|weapons?|guns?)\b", re.I)
MINDS = ("smart", "clever", "crazy")
LENSES = {
    "smart": "Start with a real dilemma for this audience. Show what a sensible person expects, then a verified detail that changes their decision. Try different stakes.",
    "clever": "Set a prediction the viewer can test. Use a visual clue, sound or repeated gesture whose meaning changes because of a product detail. Pay it off in the shot.",
    "crazy": "Push a reaction, scale or point of view to an absurd extreme. Keep the real capability ordinary and accurate. The joke must reveal why the real change matters."
}
STYLE = (
    "Show a recognizable detail early during real action. Place the readable name naturally while the story moves. "
    "Preserve the payoff and a visual callback. No promotional pause, final name, forced question, CTA, brand suffix or end card. "
    "Show the consequence and leave a genuine reason to explore. Preserve required disclosures."
)


def check(ok, why):
    if not ok:
        raise ValueError(why)


def text(x):
    return isinstance(x, str) and x.strip().casefold() not in {
        "", "unknown", "pending", "todo", "tbd", "?", "placeholder", "fill", "none", "n/a"
    }


def require(row, fields, where):
    check(isinstance(row, dict), f"{where} must be an object")
    missing = [k for k in fields.split() if not text(row.get(k))]
    check(not missing, f"{where} needs {', '.join(missing)}")


def norm(s):
    return " ".join(s.casefold().split())


def unique(items, minimum, label):
    check(isinstance(items, list) and len(items) >= minimum and all(map(text, items))
          and len({norm(x) for x in items}) == len(items), f"{label} needs {minimum} or more distinct entries")


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False,
                                     separators=(",", ":")).encode()).hexdigest()


def file_id(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def source_id():
    """Pin the bundled sources from 62d306c before using the shared helpers."""
    names = ["QUESTIONS.md", "templates/brand-brief.json", "templates/integration-plan.json"]
    names += ["scripts/" + name + ".py" for name in
              "idea_checks plan_shape remake_checks screen_checks turn_checks version_checks what_checks".split()]
    names += [p.relative_to(BASE).as_posix() for folder in ("knowledge", "reviews")
              for p in (BASE / folder).glob("*.md")]
    h = hashlib.sha256()
    for name in sorted(names):
        h.update(name.encode() + b"\0" + (BASE / name).read_bytes().replace(b"\r\n", b"\n") + b"\0")
    check(h.hexdigest() == BASE_HASH, "Bundled Brand Integration references changed. Restore the matching release.")
    modules = ("brand", "concerns", "creative", "opening", "policy", "ranking", "story")
    return digest([POLICY, BASE_HASH, {name: file_id(HOME / "scripts" / (name + ".py")) for name in modules}])


def distinct_keys(pairs):
    obj = dict(pairs)
    check(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def read(path):
    obj = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=distinct_keys)
    check(isinstance(obj, dict), f"Expected a JSON object in {path.name}")
    return obj


def local(root, name):
    check(text(name) and not name.startswith(("/", "\\")) and ":" not in name, "Expected a relative asset path")
    path = (root / name).resolve()
    check(root.resolve() in path.parents and path.is_file(), f"Unavailable local asset {name}")
    return path


def source(row, label, scope):
    require(row, "source checked_on permission", label)
    check(row.get("scope") == scope, f"{label} belongs to another brand, market or version")
    check(row.get("verified") is True and row.get("permitted") is True, f"{label} needs verified, permitted evidence")
    today = datetime.now(timezone.utc).date()
    check(date.fromisoformat(row["checked_on"]) <= max(today, date.today()), f"{label} has a future verification date")
    if row.get("expires"):
        check(date.fromisoformat(row["expires"]) >= today, f"{label} has expired")
    else:
        check(row.get("expires", "") is None and text(row.get("valid_while")), f"{label} needs a validity condition")


MOVES = 8
STAGES = "before action result limit"


def describe(row):
    """A feature name alone tells a writer nothing about play. Give the whole move where one is recorded."""
    move = row.get("move")
    if not move:
        return row["statement"]
    parts = [("", row["statement"]), ("Before: ", move["before"]), ("The player: ", move["action"]),
             ("What visibly changes: ", move["result"]), ("Limit: ", move["limit"])]
    return " ".join(label + part.strip().rstrip(".") + "." for label, part in parts)


def moves(facts):
    """Facts that can carry a game story: what the player does and what an observer then sees."""
    found = {k: row["move"] for k, row in facts.items() if row.get("move") is not None}
    for key, move in found.items():
        require(move, STAGES, f"Move {key}")
        check(len({norm(move[k]) for k in ("before", "action", "result")}) == 3, f"Move {key} needs three different stages")
    return found


def brief(b):
    require(b, "brand category market language edition campaign_goal product_kind product_action "
            "problem_before change_after takeaway recognition_asset natural_home use_situation "
            "next_action audience name_spoken_as", "Brief")
    check(b["category"] in PROFILES, "Use game, travel, software, general or other")
    if b["category"] == "general" and b.get("specialist_review") != "cleared":
        words = " ".join([b["product_kind"], b["product_action"], b["change_after"], b["takeaway"], *b["kind_words"], *b["provable_claims"]])
        hit = REGULATED.search(words)
        check(not hit, f"The word '{hit and hit[0]}' may need a specialist. Use category other, or set specialist_review to cleared and write in specialist_evidence who decided and why")
    check(b["campaign_goal"] in ("awareness", "views", "comments"), "Specify a campaign goal")
    check(type(b.get("max_level")) is int and 1 <= b["max_level"] <= 4, "Set max_level from 1 to 4")
    for k in ("kind_words", "heard_as"):
        unique(b[k], 1, k)
    for k in ("no_go", "assumed", "provable_claims"):
        unique(b[k], 0, k)
    scope = [b[k] for k in ("brand", "market", "edition")]
    facts = b.get("facts")
    check(isinstance(facts, dict) and len(facts) >= 15, "Need 15 sourced observations. Return evidence gaps, never pad.")
    for key, row in facts.items():
        require(row, "statement", key)
        source(row, key, scope)
    unique([x["statement"] for x in facts.values()], 15, "Observations")
    found = moves(facts)
    if b["category"] == "game":
        check(len(found) >= MOVES, f"Need {MOVES} moves from public sources, each with {STAGES.replace(' ', ', ')}. "
              f"Found {len(found)}. A feature name cannot carry a story")
        unique([x["action"] + " > " + x["result"] for x in found.values()], MOVES, "Moves")
    check(sum(x.get("distinctive") is True for x in facts.values()) >= 3,
          "Find three distinctive facts. No exclusivity claim is needed.")
    check(set(b["provable_claims"]) <= {x["statement"] for x in facts.values() if x.get("claim_allowed") is True},
          "Only explicitly approved sourced wording may be used as a claim")
    check(isinstance(b["assets"], dict), "Provide an asset map, empty if no assets")
    check(b.get("specialist_review") in ("required", "cleared", "unneeded"), "Resolve specialist review needs")
    if b["specialist_review"] == "cleared":
        require(b, "specialist_evidence", "Brief")
    return scope


def questions(role):
    ranges = {"intake": (1, 25), "director": (26, 50), "viewer": (51, 75), "marketing": (76, 100)}
    lo, hi = ranges[role]
    result = {}
    for line in (BASE / "QUESTIONS.md").read_text(encoding="utf-8-sig").splitlines():
        match = re.match(r"^(\d+)(b?)\.\s+(.+)", line)
        if match and lo <= int(match[1]) <= hi:
            result[match[1] + match[2]] = match[3].split("→")[0].strip()
    if role == "intake":
        result.update({"1": "What could someone actually do, experience or obtain?",
                       "2": "What did the person want or feel before this moment?",
                       "3": "What changes, and what would an observer see or hear?",
                       "4": "What should the audience remember afterwards?"})
    if role == "director":
        result["37"] = "What breaks with a named rival, or which verified detail would a supporting role lose?"
    if role == "viewer":
        result.update({"52": "Who or what holds your attention, if anything?",
                       "56": "What is someone trying to do or experience?",
                       "61": "Which detail mattered, and what did it change?",
                       "63": "What feeling, if any, kept you watching?",
                       "67": "Did the outcome feel earned or forced?",
                       "73": "What did this make you think you could actually do, experience or get?",
                       "74": "Would you look it up? Why or why not?",
                       "75": "Would you want another story like this?",
                       "child": "Would a 12 year old who never heard of this follow every step the first time? Start with Yes or No, "
                                "then name the first moment they would get lost, if any.",
                       "like": "Would an ordinary person scrolling watch this to the end and be glad they did? Start with Yes or No, then say why."})
        # QUESTIONS.md asks these about the first three seconds. By the end anybody can tell which kind of thing the film is for.
        for k in ("51", "52", "53", "54", "55"):
            result[k] = "Thinking only of the first three seconds, before you knew the rest: " + result[k]
    if role == "marketing":
        result["98"] = "Any conflict with the audience, identity or UI covering a face, key action, text or product?"
    check(set(map(str, range(lo, hi + 1))) <= result.keys() and
          (role != "viewer" or "73b" in result), "Missing source questions")
    return result
