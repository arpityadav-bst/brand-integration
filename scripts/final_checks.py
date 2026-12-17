"""The last check: was every step really done? Called by check_plan.py --final. The steps are in SKILL.md, 6 to 10."""
import os

from plan_shape import name_re
from what_checks import block, kind_known, words


def note(folder, name):
    path = os.path.join(folder, name)
    return os.path.isfile(path) and os.path.getsize(path) > 40


def check_final(p, b, viewer, marketing, viewer_answers, gate):
    gate(bool(viewer), "final: the viewer test is included (--viewer)")
    gate(bool(marketing), "final: the marketing review is included (--marketing)")
    folder = os.path.dirname(os.path.abspath(viewer or marketing or "."))
    gate(note(folder, "review_script.md"), "final: the blind script read is saved as review_script.md next to the viewer test")
    gate(note(folder, "review_safe_area.md"), "final: the safe-area check is saved as review_safe_area.md next to the viewer test")
    if p.get("source_video"):
        gate(note(folder, "review_same_maker.md"), "final: the same-maker check is saved as review_same_maker.md next to the viewer test")
    brand = name_re(p.get("brand"))
    if brand and any(brand.search(x.get("spoken") or "") for x in p.get("beats") or []):
        gate(len(words(block(p, "voice_check").get("heard"))) >= 2, "final: the spoken name was checked by two speech-to-text models (voice_check.heard)")
    if b.get("campaign_goal") == "awareness" and viewer:
        gate(kind_known(viewer_answers, b), "final: awareness campaign, and the viewer knew what kind of thing it is (73b)")
