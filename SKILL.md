---
name: brand-integration
description: Weaves a brand into any short-video storyline so the brand is seen early and said late, instead of an ad at the end that few viewers reach. Takes a story from any video-making skill (character drama, skit, explainer, object POV, facts, escalation gag) plus a brand, fills a brand brief, picks how deep the brand goes (in the set, a prop, the plot device, a character), rewrites the beats with an anchor inside the hook, a turn in the middle, a natural first naming and an echo at the payoff, then gates the plan, hands shot notes to the render skill, and runs a blind viewer test and a marketing review on the finished video. Works from a finished video (keeps its style and cast) or from a scout's trending videos, an idea or a script for a new one. Use when asked to "run brand integration", "integrate <brand> into this video/story", "add the brand without it feeling like an ad", "make a sponsored story video for <brand>", or before rendering any campaign video for a brand.
---

# Brand integration

A director with a sponsor never saves the sponsor for the credits. This skill does the director's job
for any brand and any story: **the brand is seen in the first seconds, used when the story turns, named
when it acts, and there at the payoff**, while the story the viewer came for stays intact.

It does not make videos. It sits between a story skill (which writes the story) and that skill's render
step (which makes the video), and it reviews the result.

Files (paths relative to this folder):
- `knowledge/PRINCIPLES.md`: the rule, the four brand moments, the four levels, ad tells. **Read first.**
- `knowledge/IDEAS.md`: how to find a clever idea before weaving: three minds, tools, kill round. **Read second.**
- `knowledge/STORY-PATTERNS.md`: where the brand goes in each kind of story, plus hooks and shapes that hold.
- `knowledge/FORMATS.md`: the three ways in: in the story, an audio mention, creator style.
- `knowledge/NEW-VIDEOS.md`: no video yet: from a scout's notes, an idea or a script to a script built around the idea.
- `knowledge/REMAKES.md`: when the video already exists: edit first, keep its style, find the slot, change little.
- `knowledge/BETTER.md`: the version we were given against ours, so nothing is replaced by something worse.
- `knowledge/ALREADY-WORKING.md`: what already gets views in this brand's own campaign.
- `knowledge/OPENINGS.md`: the first seconds: does it need a new opening, and does the new one beat the old one.
- `knowledge/WHAT-IT-IS.md`: the campaign goal, making clear what the product is, where the name goes when posting.
- `knowledge/PACE.md`: something new every few seconds, no dead air.
- `knowledge/EVIDENCE.md`: the outside research behind the rules, and what is not settled.
- `knowledge/SHOT-NOTES.md`: what every brand beat's shot note tells the render skill.
- `QUESTIONS.md`: the 100 questions in four seats; seats A to D drive steps 1, 5, 8 and 9.
- `templates/brand-brief.json`, `templates/integration-plan.json`: the two files you fill.
- `scripts/check_plan.py`: the gate. Nothing renders until it prints `RESULT: PASS`, and nothing is done until it passes with `--final`. The other
  scripts are its helpers.
- `reviews/REVIEWS.md`: the blind script read and the two blind reviews, and how to fix each failure.
- `LESSONS.md`: what real posts taught us. Read the newest entries before planning.
- `examples/brook-cat-drama/`: a worked example (made-up brand) that passes the gate.

The **work dir** is one folder per brand campaign, wherever the calling skill keeps its projects:
`brief.json` (one per brand), and for each video its own folder with `plan.json` and `review/` (the script read and all its reviews).
Paths in the steps below are relative to it unless they start with `scripts/` or `templates/`.

# Step-by-step instructions

1. **Brand brief (seat A).** If `<work dir>/brief.json` exists for this brand, reuse it (an older one: add the four new fields below). Otherwise copy
   `templates/brand-brief.json` and answer questions 1 to 25 from what the user gave you and the brand's
   own site. Decide reasonable answers yourself and list their keys in `assumed`. Ask the user only
   for what you cannot find or safely decide, in one message: usually the campaign's goal (`campaign_goal`), what the product must never be
   shown doing (20), which claims are provable (22), and how far the story may bend (19). An empty
   `provable_claims` means the video makes no claims at all. Fill `identity` (brand colours by role,
   fonts, logo files for light and dark backgrounds) from the brand's own site or kit: this skill owns
   them, and the render skill applies them to captions, the end card and props. Only real logo files,
   never redrawn. Fill `campaign_goal`, `product_kind`, `kind_words` and `heard_as` (`knowledge/WHAT-IT-IS.md`).

   **Keep every reply.** Scores, votes and rankings in the plan are copied from what the agents wrote, never estimated or filled in by the builder. The
   reply itself is saved, word for word, in the video's `review/` folder. No reply: the step was not done; say so.

2. **Get the story.** Copy `templates/integration-plan.json` to `plan.json`; every step from here fills a part of it. Two starting points, one
   middle. Write it in `origin`.
   - **A finished video** (`"existing video"`): read `knowledge/REMAKES.md`. Keep its art style, cast, voice and length, take its beats
     from the video, fill `source_video.ref`, `how_made` and `style`. The route, `slot` and `beat_map` wait until the idea is chosen (2b).
     A version that changes the look is a fail even if the brand sits well.
   - **A new video** (`"scouted"`, or `"script"` when no trend came with it): read `knowledge/NEW-VIDEOS.md`. Take the brand, the model
     videos and the idea or script, write the trend's recipe in `scout` and lock what made it work. The script is then built around the idea.
   - **Only a product ending is wanted** on a finished video: follow "A finished video that only lacks this" in `knowledge/WHAT-IT-IS.md` and
     skip the rest of these steps.
   Either way the version you were given is kept untouched: it is the champion in step 4b.

   **2a. What already works here? Read `knowledge/ALREADY-WORKING.md`.** The brand's own published videos and their views, by format, before any
   idea. Fill `already_working`, or write why there is nothing to read.

   **2b. Find the idea. Read `knowledge/IDEAS.md` and do all of it** before choosing anything below: read the video, read the
   brand for 15 odd truths, run the three minds (smart, clever, crazy) as separate fresh agents, put every idea through the
   kill round, let a fresh jury rank the survivors (keep its replies as `review/review_ideas.md`), and show the user the top 3 to pick from. Fill the plan's `idea` block. An idea that
   still works with a rival's name in it is dead, at every level. Steps 3 to 10 only serve the chosen idea.

3. **Choose the format, the level and the pattern.** Pick the `format` in `knowledge/FORMATS.md`; "in story" is
   the default, and an audio mention changes some of step 4 (listed there). Use the deepest level the brief's `max_level` allows and the
   story can carry; level 3, the plot device, is the default. Pick the closest pattern in
   `knowledge/STORY-PATTERNS.md`. For an existing video, now pick the lightest route that keeps the idea whole.
   Run the swap test again on the plan: if weaving has made the brand replaceable, the idea was lost; go back to 2b.
   Then the **name-off test** (`name_off_test`): cover the name and logo; is it still a story worth watching?
   And write `message`: the one thing the product does, as a viewer would repeat it. One per video.

4. **Weave (write the plan).** Fill the rest of `plan.json`:
   - **Anchor** inside the hook (`hook_end_s`, 3 s unless the story skill's evidence says otherwise):
     the `recognition_asset` is in the world, not centred, not named, not praised or admired. It may be
     part of the action (accused, used, knocked over, a character), never the thing being sold.
   - **Glimpses** between the anchor and the turn: none, one or two, about 1 s each, off-centre, on a real
     object in the shot (PRINCIPLES.md, "Glimpses, not displays"). Leave some beats with no brand at all.
   - **Turn** at 35% to 55% of runtime: the product does its job and the story turns on it. Stage it
     as action (PRINCIPLES.md, "Stage the turn as action"): a result in the world or the product
     visibly working, a character's reaction line, a screen with words only as a confirmation of at
     most 4 words for at most 1.5 s, the narrator never explaining the product. Set
     `turn.carried_by` to `"action"`; the gate fails anything else.
   - **First name** at the turn: best said once by a character about what is on screen, with the label or the
     product in view; a label or the product's face alone when no line fits naturally; during an action (PRINCIPLES.md, "The narrator and the name"). Never in the hook,
     never the narrator, never a slogan, at most one spoken mention in the whole video.
   - **Payoff** after the turn, happening because of the product (level 3 or 4) or with it in shot
     (level 1 or 2).
   - **Echo**: a callback to the anchor in the last 15% of the story, before the end card, matching
     the first frame where possible so every loop shows the anchor again. An end card is optional and
     comes last: the brand name, the web address (each on its own line) and at most one provable claim, word for word, timed
     per `knowledge/SHOT-NOTES.md`. Keep it in the world: the lockup over the last story frame (`end_card.in_world`), not a cut
     to a plain card.
   - **What it is** (`what_it_is`, `knowledge/WHAT-IT-IS.md`): how the viewer learns what kind of thing the name is. List every invented thing in `joke_as_claim`.
     The surest way, 2 s of the real product after the story, is the one end card that may leave the story's world.
   - **Real screens** (the brand's own app or product screens, never mocked): list each in
     `real_screens` with the facts it shows (times, counts), any other company's name on it (a store,
     a bank, a card) and how that is handled: `covered` before the render, or `cleared by brand`.
     Put on-screen text in each beat's `caption`; captions and spoken lines must agree with the screen.
     Show the feature doing what it really does (a look-back feature is not a live alert).
   - **Brand focus** (see PRINCIPLES.md) is naming, praising, explaining or showing off the brand.
     A product that is suspected, used or knocked over is part of the story, not focus.
   - Every beat says whether the brand is in it, whether the brand is the focus, and whether the story
     moves; a beat where the brand is the focus must also move the story. Every brand beat gets a
     `shot_note` the render skill can follow (position in frame, inside the safe area; size, how long, lighting, sound).
   - Every brand beat's `shot_note` covers the points in `knowledge/SHOT-NOTES.md`.
   - Log every change to the original story in `changes_to_story` with the reason.
   - Only claims from the brief's `provable_claims`, word for word, listed in `claims`. A claim-like
     sentence that names the brand (or sits in a brand-focus beat) fails the gate unless it holds a
     provable claim word for word; elsewhere it gets a WARN. Any other
     statement naming the brand gets a WARN to check by hand, and telling the viewer to try, get or visit it fails. Show the benefit instead of saying it. A
     character reacting to what is on screen is not a claim; a general statement of what the product
     does or can do is. Set each beat's `speaker` (`narrator` or the character's name).
   - Title and description: no URL, and no brand name in the title, whatever the goal; the brand's address goes in the end card or the bio. Where the
     name goes instead, and Instagram captions: `knowledge/WHAT-IT-IS.md`.
   - **Pace** (`knowledge/PACE.md`): something new about every 3 s, listed in each beat's `changes_s`; at most one `hold`.

   **4b. Is it better? Read `knowledge/BETTER.md` and do it.** The script you were given against yours: three fresh judges (keep their replies as
   `review/review_judges.md`), both reading
   orders. Then a third version from the best of both, which must beat the winner. Two rounds at most, then stop. The given version may
   win; then keep it. Fill `comparisons` and `version`. The one question for each other step is in that file too.

   **4c. The opening. Read `knowledge/OPENINGS.md` and do it**, on the version that won 4b. Keeping the current opening is a good answer; a new one is
   used only if fresh viewers would rather stay for it. Fill `opening`; keep the replies as `review/review_opening.md`.

5. **Answer seat B.** Fill `answers` 26 to 50 in the plan, as the director answering the brand. If an
   answer is weak ("they might not remember us"), change the plan, not the answer. After any re-cut or
   fix round, re-read every answer against the new cut (the gate warns when 28 no longer matches).

6. **Gate.** `python scripts/check_plan.py <plan.json> --brief <brief.json>`. Fix every FAIL in the
   plan; read every WARN and either fix it or say in the plan why it stays. Then a **blind script read**
   (`reviews/REVIEWS.md`, section 0): a fresh agent reads only the beats and answers where it would
   scroll away and where the story stops. Save its reply as `review/review_script.md`, fix what it names
   before anything is rendered, and name its result in the step 10 report.

7. **Hand off and render.** Give the story skill `plan.json` (its `beats`, with `start_s`, `end_s`,
   `story`, `spoken`, `caption` and `shot_note`, plus `end_card` and `real_screens`) and the brief's
   `identity` and logo files. It renders the way it always does, mapping the identity colours, fonts
   and logos onto its own end card, captions and props; with no identity it keeps its own look. After the voice is made and before the
   render, check that the name is heard right (`voice_check`, `knowledge/WHAT-IT-IS.md`) and run the gate again. Do not
   hand-edit a new video to add the brand afterwards. **An existing video** follows `source_video.route`
   instead: `edit` needs only a video and sound editor; `patch` and `remake` use the video skill whose look is
   closest, and captions keep the original's look. **A scouted video with no story skill** goes to the video skill whose look is closest
   to the one chosen.

   **After the first render, the safe-area check** (`reviews/REVIEWS.md`, section 0b): faces, the product and the key action are not under the app's buttons
   or title. Save it as `review/review_safe_area.md` and fix it before the viewer test.
   Repeat it, with a new sheet, after every later render that changes the picture.

8. **Viewer test (seat C).** A fresh blind agent per `reviews/REVIEWS.md`, video only, no brand words.
   Run the gate with `--viewer`. On an `awareness` campaign a wrong or unsure 73b is a fail too, even when the script prints PASS (`--final` fails on it). On a fail, fix the beat named in REVIEWS.md and re-render; one fix
   round. If it still fails, do not ship: report to the user with the failing answers and a proposed
   re-plan (the next idea in the jury's ranking, or another pattern; never the same idea watered down to a label), and re-plan only on their word.
   **An existing video** also gets the same-maker check (REVIEWS.md, section 3) and the "better, not worse" test
   (REMAKES.md, section 5); both are needed before it is reported done.

9. **Marketing review (seat D).** A fresh agent with the brief, plan, video and viewer review. Run the
   gate with `--marketing`. All three passes (plan, viewer, marketing) are needed before the video is
   reported done. On a marketing fail, fix what the reviewer names (REVIEWS.md lists the usual fixes),
   re-render, and re-run the marketing review; re-run the viewer test too if the story changed. One fix
   round; if it still fails, do not ship: report to the user with the failing answers.

10. **Is it really done?** Run the gate once more on the finished video, with everything:
    `python scripts/check_plan.py <plan.json> --brief <brief.json> --viewer <review_viewer.json> --marketing <review_marketing.json> --video <finished.mp4> --final`.
    It fails when a step was skipped, when a reply was not kept, when answers are one line repeated, or when the plan does not describe this video. It warns
    when a review looks older than the video. Only a PASS here is "done".
    **Report.** Tell the user in a few lines: level and pattern, the seconds of the anchor, turn, first
    name and echo, the three viewer "no" answers, whether the viewer recalled the name, and the answer to
    question 99, and whether the viewer knew what kind of thing it is (73b). For an existing video, also what changed, whether it got better, and where the original still wins. After posting, when a retention curve exists, re-run the gate with
    `--retention <curve.csv>` and add what it shows (and brand mentions in the comments) to
    `LESSONS.md`.

# Examples

**Worked example:** `examples/brook-cat-drama/`. The story skill's cat drama (`story-in.md`: who
flooded the kitchen?) becomes a level 3 plot-device story for Brook, a made-up pet fountain:
- **Anchor:** the unopened blue box on the counter in frame 1.
- **The middle:** the kitten hides behind the box at 10 s. The box tips at 22 s, the fountain rolls
  out and switches on, and the dog stops splashing to drink from the moving water. The label faces
  the camera at 23 s.
- **Payoff:** the floor is dry in the morning because the fountain cannot be tipped.
- **Echo:** the kitten drinks from it in the last shot.
- **Gate:** from this folder,
  `python scripts/check_plan.py examples/brook-cat-drama/plan.json --brief examples/brook-cat-drama/brief.json`
  prints PASS.

**Short sketches:**
- *Explainer, a drone build, brand is a battery maker:* the battery is on the workbench in shot 1. The
  turn is the moment the drone lifts only once the battery clicks in, with the label visible on the
  click. The echo is the battery's light blinking in the hover shot.
- *Outsider skit, brand is a meal app:* a flatmate accuses the phone of "ordering junk again" in
  second 1, with the phone face down on the table (the anchor). The turn is catching it planning a
  week of meals. The flatmate ends up using it.

# Common edge cases

- **The brand insists on the logo in the first second.** The anchor already is the first second.
  Show the logo on the object in the world, small and unaddressed. Offer the end card for the big logo.
- **The product is invisible (software, a service, insurance).** Anchor its physical stand-in: the
  phone with the app's colour on screen, the branded van, the card in a wallet. The turn shows what
  the service does through a character's outcome.
- **The brand has a mascot.** Level 4 is possible, but only if the mascot can carry the story's want.
  If the story already has a star, the mascot is a side character who causes the turn.
- **The best idea needs more than an edit.** Say so and show its cost next to a cheaper one; never shrink the idea to fit the edit.
- **Nothing in the story fits.** Change the story's problem so the product's real benefit is what
  solves it (logged in `changes_to_story`), or pick another story. Never force a product into a payoff
  it did not cause.
- **Very short videos (under 15 s).** The hook and the turn sit close together. Keep the anchor in
  frame 1, the turn and name at 35% to 55%, and the echo in the last shot. The 60% gate still applies.
- **A series or campaign.** Use the same anchor asset, in the same place in shot 1, in every episode
  (the recurring anchor in STORY-PATTERNS.md). Recognition builds across creators' accounts.
- **Comment-first formats** (would you buy, pick one). Open on a story moment or a character, never on
  the question; see pattern 8.
- **Claims.** If the story needs a claim that is not in `provable_claims`, rewrite the beat so the
  product shows the benefit without stating it, or ask the brand for proof.
- **Brand safety.** Nothing from the brief's `no_go` list; house rules of whoever runs the campaign go
  there too (for example "children on screen"). No price, discount or "link in bio" inside
  the story, except pattern 8.
- **A cause or a support service** (a helpline, a charity). The "product" is the helpful act itself: asking
  again, listening, making the call. Show someone doing it. Never joke about the person who is struggling, only
  about the helper's clumsiness; no product moment. Where to get help goes on the end card, checked with the client.
- **Marking it as sponsored.** Use the platform's own paid-promotion setting when posting. The story does not need
  to say it, and being open about it has not been shown to hurt (EVIDENCE.md).
- **No em dashes** in any plan, brief, review, title, caption or on-screen text; the gate checks.
