# brand-integration

A Claude skill that weaves a brand into any short-video story so the brand is **seen early and said
late**, instead of an ad at the end that only a few viewers reach.

Any video-making skill can call it ("run brand integration"). It takes the story and the brand, then:

1. fills a brand brief from 25 intake questions,
2. picks how deep the brand goes (in the set, a prop, the plot device, a character),
3. rewrites the beats: the brand is in shot inside the hook but not pitched, the story turns on it in
   the middle, it is named at the turn, and it comes back at the end,
4. gates the plan with a checker (`scripts/check_plan.py`),
5. hands shot notes to the render skill,
6. runs a blind viewer test and a marketing review on the finished video.

Start with [SKILL.md](SKILL.md). The rules are in [knowledge/PRINCIPLES.md](knowledge/PRINCIPLES.md),
the 100 questions in [QUESTIONS.md](QUESTIONS.md), and a worked example (made-up brand) in
[examples/brook-cat-drama](examples/brook-cat-drama).

Try the gate (Python 3, no installs):

```
python scripts/check_plan.py examples/brook-cat-drama/plan.json --brief examples/brook-cat-drama/brief.json
```

**Status:** first version, December 2026. One internal dry run so far (see [LESSONS.md](LESSONS.md));
no video made with it has been posted yet, so the rules are not yet proven by retention numbers.
