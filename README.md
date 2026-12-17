# brand-integration

A Claude skill that weaves a brand into any short-video story so the brand is **seen early and said
late**, instead of an ad at the end that only a few viewers reach.

The brand has to earn its place with a clever idea: if a rival's name fits just as well, the plan fails.

**Two ways to start:** a finished video (keeps its style and cast), or a new one (a brand plus trending videos, an idea or a script).
Any video-making skill can call it ("run brand integration"). Then it:

1. fills a brand brief from 25 intake questions,
2. reads the video or the trend: why people watch, and what must not change,
3. finds the idea: three minds work apart (smart, clever, crazy), weak ideas are killed, a fresh jury ranks the rest, you pick,
4. writes the plan around it: the brand is seen early, the story turns on it, it is named once, it comes back at the end,
5. keeps the pace: something new about every 3 seconds,
6. checks itself: blind judges compare the version it was given with its own, then a third made from the best of both,
7. gates the plan with a checker (`scripts/check_plan.py`) and hands shot notes to the render skill,
8. runs a blind viewer test and a marketing review on the finished video.

Start with [SKILL.md](SKILL.md). The rules are in [knowledge/](knowledge), first
[PRINCIPLES.md](knowledge/PRINCIPLES.md) and [IDEAS.md](knowledge/IDEAS.md); the outside research is in
[EVIDENCE.md](knowledge/EVIDENCE.md), the 100 questions in [QUESTIONS.md](QUESTIONS.md), and a worked example (made-up brand) in
[examples/brook-cat-drama](examples/brook-cat-drama).

Try the gate (Python 3, no installs):

```
python scripts/check_plan.py examples/brook-cat-drama/plan.json --brief examples/brook-cat-drama/brief.json
```

**Status:** December 2026, usable but not proven. The idea step and the self check have been tried on scripts only, with AI judges.
No video made with them has been rendered or posted yet (see [LESSONS.md](LESSONS.md)).
