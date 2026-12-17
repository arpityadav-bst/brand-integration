"""The last check: was every step really done, on this video? Called by check_plan.py --final. The steps are in SKILL.md.

It can see that a reply was kept, is not a copy, and belongs to this video. It cannot see whether a fresh agent really wrote it.
"""
import os
import shutil
import subprocess
from collections import Counter

from plan_shape import name_re, norm
from what_checks import block, kind_known, words

KEPT = (("review_ideas.md", "the jury's own replies (2b)"), ("review_judges.md", "the script judges' own replies (4b)"),
        ("review_opening.md", "the opening viewers' own replies (4c)"), ("review_script.md", "the blind script read (6)"),
        ("review_safe_area.md", "the safe-area check (7)"))
KEPT_EXISTING = (("review_same_maker.md", "the same-maker check"), ("review_original.md", "the viewer test of the original video"))
SAME_ANSWER_MAX = 5


def read(path):
    if not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8", errors="replace") as f:
        return " ".join(f.read().split())


def same_bytes(a, b):
    if os.path.getsize(a) != os.path.getsize(b):
        return False
    with open(a, "rb") as fa, open(b, "rb") as fb:
        while True:
            x, y = fa.read(1 << 20), fb.read(1 << 20)
            if x != y:
                return False
            if not x:
                return True


def seconds(video):
    if not shutil.which("ffprobe"):
        return None
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video], capture_output=True, text=True).stdout
    try:
        return float(out.strip())
    except ValueError:
        return None


def check_video(p, video, folder, files, gate, report):
    gate(bool(video) and os.path.isfile(video), "final: the finished video is given (--video)")
    if not (video and os.path.isfile(video)):
        return
    real = seconds(video)
    if real is None:
        report("WARN", "final: the video's length could not be read (is ffprobe installed?); compare it with the plan yourself")
    else:
        gate(abs(real - p["duration_s"]) <= 1, f"final: the plan describes this video (plan {p['duration_s']} s, video {real:.1f} s)")
    seen = os.path.join(folder, "video.mp4")
    if not os.path.isfile(seen):
        report("WARN", "final: no review/video.mp4, so nothing shows that the viewer saw this version")
    elif not same_bytes(seen, video):
        report("WARN", "final: the viewer saw another version (review/video.mp4 differs); fine only if the story did not change since, say so in the report")
    old = [os.path.basename(f) for f in files if os.path.isfile(f) and os.path.getmtime(f) < os.path.getmtime(video)]
    if old:
        report("WARN", f"final: older than the video: {', '.join(old)}; repeat it, unless the file was only copied")


def check_final(p, b, args, answers, gate, report):
    gate(bool(args.viewer), "final: the viewer test is included (--viewer)")
    gate(bool(args.marketing), "final: the marketing review is included (--marketing)")
    folder = os.path.dirname(os.path.abspath(args.viewer or args.marketing or "."))
    kept = KEPT + (KEPT_EXISTING if p.get("source_video") else ())
    found = {name: read(os.path.join(folder, name)) for name, _ in kept}
    for name, what in kept:
        gate(len(found[name]) > 40, f"final: {what} saved as {name} next to the viewer test")
    twins = [n for n, t in found.items() if len(t) > 40 and list(found.values()).count(t) > 1]
    gate(not twins, "final: no two review files hold the same text" + (f" ({', '.join(twins)})" if twins else ""))
    for who, ans in answers.items():
        said = Counter(norm(a) for a in ans.values() if norm(a) and not norm(a).startswith("unknown"))
        top = said.most_common(1)
        gate(not top or top[0][1] <= SAME_ANSWER_MAX, f"final: the {who} answers are real ones, not one line repeated"
             + (f" ('{top[0][0][:30]}' {top[0][1]} times)" if top and top[0][1] > SAME_ANSWER_MAX else ""))
    brand = name_re(p.get("brand"))
    if brand and any(brand.search(x.get("spoken") or "") for x in p.get("beats") or []):
        gate(len(words(block(p, "voice_check").get("heard"))) >= 2, "final: the spoken name was checked by two speech-to-text models (voice_check.heard)")
    if b.get("campaign_goal") == "awareness" and args.viewer:
        gate(kind_known(answers.get("viewer") or {}, b), "final: awareness campaign, and the viewer knew what kind of thing it is (73b)")
    files = [x for x in (args.viewer, args.marketing) if x] + [os.path.join(folder, "review_safe_area.md")]
    check_video(p, args.video, folder, files, gate, report)
