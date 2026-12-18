# The blind script read and the two blind reviews

The script read runs before the render, the two reviews after it. Each is run by a **fresh agent that did not build the video**. The builder never answers these.
Answers go into JSON files and through `scripts/check_plan.py`. Each review gets one fix round (kept
light on purpose: review loops burned usage in Dec 2026). Viewer test: if it still fails, do not ship;
report to the user with a proposed re-plan (the jury's next idea or another pattern, never the same idea watered down to a label). Marketing review: if it still fails, do not
ship, report to the user; re-run the viewer test too whenever a fix changed the story.

## 0. Blind script read (before any render)

A fresh agent gets only the beats (seconds, story, spoken line, caption, what is on screen), never the
brief, the plan's other fields or the brand questions. It is cheap and catches q60 before money is spent.

> Here is the script of a short vertical video, beat by beat. Read it as a viewer scrolling Shorts.
> Line by line: where would you scroll away, and why? Where does the story stop to show you something?
> Is any line not backed by what is on screen at that moment? Was there a name in it, and what kind of thing is it?
> Plain lines, no em dashes.

The judges in `knowledge/BETTER.md` already read the winning script; if they also answered these questions, this read is done, unless 4c changed the opening or a product ending was added since.

Fix every stop and every scroll-away point it names, then render. On an `awareness` campaign also fix a "what kind of thing is it?" it cannot answer
(`knowledge/WHAT-IT-IS.md`); give it the product ending as a beat too, when there is one. For an existing video, fix only the points in beats you
changed or added, and report the rest: they belong to the original. It does not replace the viewer test.

## 0b. Safe-area check (right after the first render, 9:16 videos)

Viewers who watch a bare file never see the app's buttons, so the viewer test cannot catch this. The builder makes a sheet with the
covered parts shaded and looks at every frame (`SHOT-NOTES.md`, "The safe area"):

`ffmpeg -i video.mp4 -vf "fps=2,scale=270:-2,drawbox=0:0:iw:ih*0.10:black@0.65:fill,drawbox=0:ih*0.75:iw:ih*0.25:black@0.65:fill,drawbox=iw*0.86:ih*0.50:iw*0.14:ih*0.25:black@0.65:fill,tile=8x4" review/safe_%02d.jpg`

Text and the end card's lockup must end a little above the dark part, at 0.72. For each shot: is a face, a working hand, the product or the action that carries the story in the dark part, or behind a caption? Passing
through for a moment is fine; a moment the story needs is not. Move the camera or the subject, render again, look again. Write in `review/review_safe_area.md`: the
seconds you found, what you changed, and what stays with the reason (in an edit: what belongs to the original). Nothing found: say so, with the number
of frames you looked at.

## 1. Viewer test (seat C, questions 51 to 75)

The viewer must meet the brand the way a real viewer does, so this review is **blind** and runs in
**two turns** to the same agent:

- **Give it:** a copy of the rendered video under a neutral name, e.g. `<work dir>/review/video.mp4`,
  so no folder or file name carries the brand. If it cannot watch video, frame sheets at two frames per
  second (one per second hides a 1.6 s card), with timestamps, plus the voice-over and on-screen text in
  order, under the same neutral name. Stills miss motion faults (shaking, sliding, a squeezed frame):
  the builder watches the phone copy at full speed before the review.
- **Never give it:** the brief, the plan, `QUESTIONS.md` (its notes give away the expected answers),
  the brand name, the title, description or hashtags, or the words "brand", "sponsor", "product placement" or "ad" in turn 1.

**Turn 1 (paste, fill the path):**

> You are a regular viewer scrolling Shorts on your phone. Watch this video once: `<path>`. Then, in
> five plain lines: what happened, the second you would have swiped away (or "watched to the end"),
> how it made you feel, what you would comment, and anything else you remember from it. No em dashes.

Save the reply as `recap` in the JSON below.

**Turn 2 (send to the same agent after turn 1, as a follow-up message):**

> Now answer these about the same video, in the first person, one or two plain sentences each, honestly.
> Questions 54, 60 and 68 must start with "Yes" or "No". For 72, write the name exactly as you remember
> it, or "I don't remember". No em dashes. Reply as JSON: `{"answers": {"51": "...", ..., "73b": "...", ..., "75": "..."}}`
> 51 What's happening here? 52 Why should I care about this character? 53 What's about to happen that I
> don't want to miss? 54 Is someone trying to sell me something in the first three seconds? 55 Have I seen
> this exact video before? 56 What does the character want? 57 What's in the way? 58 Is this going
> somewhere, or stalling? 59 Why is each object in the scene, and does it belong in this world? 60 Did the
> story stop to show me the product or its name? If it dragged anywhere else, say where. 61 Is any object in the scene doing something interesting? 62 Could I
> follow this with no sound? 63 Is it funny, cute or surprising enough to keep going? 64 Does it make sense
> by the rules of its world? 65 Did I guess the ending early? 66 Did the ending pay off the opening? 67 What
> made the ending happen, and did that feel earned or forced? 68 Did I feel tricked? 69 Would I watch it
> again? 70 Would I send it to someone, and who? 71 What would I comment? 72 Was there a product or name in
> it, and what was it called? 73 What does it do? 73b What kind of thing is
> it? Say so if you are not sure. 74 Would I look it up? 75 Do I want more of this character?

Write `{"recap": "<turn 1 reply>", "answers": {...turn 2...}}` to `<work dir>/review/review_viewer.json`.

**Pass:** all 25 answered; 54, 60 and 68 start with "No"; 72 names the brand (whole word); on an `awareness` campaign 73b is right too
(the script only warns, you decide). The gate
also reports whether the unprompted recap named the brand (the strongest recall signal), and lists any
answer that calls the video an ad. Read each: noticing it is sponsored once the brand is named, at or
after the turn, is the design working. But a 60 or 68 that starts "No" and says the whole video felt
like an ad, or that it felt sold to before the name (render-skill dry run: "an obvious ad" passed
unread), counts as "Yes". Run:
`python scripts/check_plan.py plan.json --brief brief.json --viewer review/review_viewer.json`

**On a fail, fix the beat, not the reviewer:**
- 54 "Yes" (felt sold to in the first 3 s): the anchor is too central, too close or too lit. Move it
  back into the set, turn the logo, cut any look or line at it.
- 60 "Yes" (the story stopped for it): re-stage the reveal as action plus a character's reaction line
  (PRINCIPLES.md, "Stage the turn as action"); otherwise merge the brand beat into an action beat, or
  cut it. Never cut an explaining line without putting action or a character's line in its place (it
  cost clarity and fixed nothing, 15 Dec 2026), and never leave a silent, empty beat where a line was.
- 60 "Yes" about the product ending: shorten it or let it move more, once. Still "Yes": report it.
- 60 "No", but it dragged somewhere: not a fail, a pace note (PACE.md).
- 73b wrong or unsure: `knowledge/WHAT-IT-IS.md`. On an `awareness` campaign fix it before the video is reported done. An invented thing the viewer
  takes for a real feature: change the joke, never add a line saying it is not real (`joke_as_claim`).
- 68 "Yes" (felt tricked): the payoff was not set up. Plant the problem earlier, or drop a level.
- 72 wrong or blank: make the label bigger or turn it to camera at the turn (within 4 words and
  1.5 s), add a character's mention at the turn only if no one says the name yet (never the narrator),
  or make the anchor the same asset as the end card.

Also compare 73 with the plan's `message`. If the viewer says something else, or cannot say, the result at the turn is
not clear enough: change what happens on screen, not the words.

## 2. Marketing review (seat D, questions 76 to 100)

**Give the reviewer:** the brief, the plan, the rendered video, the shaded sheet from 0b, the viewer review, and the retention
curve if one exists.

**Brief to paste (fill the paths):**

> You are the brand's marketing manager reviewing a sponsored story video before it goes to the
> client. Read `<brief.json>`, `<plan.json>`, `<review_viewer.json>`, watch `<video>`, then answer
> questions 76 to 100 from `QUESTIONS.md`, section D, in one or two plain sentences each. Use numbers
> from the plan and the retention curve where they exist. Where a number needs data from after
> posting (81, 82, 84, 86, 90, 92 and the like), write "unknown until posted" and, if the plan states
> an expectation, quote it as the plan's expectation; never make up a number. Questions 96 and 97 must
> start with "Yes" or "No". The name is spoken at most once, at or after the turn: do not ask for more mentions. You may ask for the brand
> to be seen earlier or more clearly, or for what it is to be clearer, not for it to be bigger or held longer. Look at the shaded sheet `<review/safe_*.jpg>`, the dark parts are
> covered by the app: in 98, name any second where a face, the product or the key action is in a dark part. Write `{"answers": {"76": "...", ..., "100": "..."}}` to
> `<work dir>/review/review_marketing.json`. No em dashes.

**Pass:** all 25 answered; 96 (claims accurate) and 97 (the brand would repost it) start with "Yes"; and 98 names no covered face, product or
key action that the story needs (the script cannot read this, you do; in an edit the original's own shots are only reported).
Run: `python scripts/check_plan.py plan.json --brief brief.json --marketing review/review_marketing.json`

The marketing answers to 99 and 100 become the report line to the client and the lesson for
`LESSONS.md`.

**If it fails** (one fix round, then report; see SKILL.md step 9):
| Failure | Fix |
|---|---|
| 96: a claim the brief cannot prove | Cut the line or swap in a `provable_claims` line word for word; show the benefit instead of saying it |
| 96: the product shown doing something it does not do | Re-stage the beat so the feature works as it really does |
| 96 or 97: other companies' names on a real screen | Cover them before the render, or get the brand to clear them (`real_screens.handled`) |
| 97: a caption or time that disagrees with the screen | Match the caption to the screen |
| 97: the brand is hard to see, or nobody can tell what it is | Make it clearer, not bigger: `knowledge/WHAT-IT-IS.md` |
| 98: a face, the product or the key action under the app's buttons or title | Move the camera or the subject into the safe area, then repeat 0b |
| 97: off-brand look or tone | Re-read the brief's `not_us` (question 25) and `identity`; fix the shot notes |
| 97: a no-go shown | Remove it; it should have been caught at the gate, so add it to the brief's `no_go` |

## 3. Same-maker check (existing videos only)

A fresh agent gets the original and the new version as neutral files (`one.mp4`, `two.mp4`, or frame sheets at the same frame
rate), in either order, and nothing else:

> Here are two short videos. Were they made by the same person, in the same style, with the same characters? List every
> difference you see in: characters, places, drawing style, colours, camera, captions, voice, music, what happens. Then
> say which one you would rather watch, and why. Plain lines, no em dashes.

**Pass:** it says yes, and the only differences are ones in `beat_map`. Fix any other difference and run it again once.
Save the reply as `review/review_same_maker.md`. Report its preference honestly, including when it prefers the original.

A reviewer's question is the reviewer's own. Never add a line, caption or card only to answer one. If several readers share the doubt, change the
story, shot or joke so it does not come up; if it is one reader's, note it and move on. Never write, shorten or improve an answer for a reviewer; a missing or odd answer is asked again or reported. After the last render copy the video to
`review/video.mp4` again if any review is repeated. All files of one video sit in the same `review/` folder: `check_plan.py --final` looks for them there.

To score the original, run section 1 on it too, with its own fresh agent and the same questions.
