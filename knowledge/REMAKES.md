# Existing videos: putting a brand into a video that is already made

Use when the story arrives as a finished video the user has the right to change, not as a beat sheet. The result must be
**better than the original, not just branded** (section 5).
**The viewer should think it is the same video, by the same maker, with one thing different.** If the art, cast or voice
changes too, nobody can tell whether the brand weave made it better.

## 1. Edit first, remake last
Once the idea is chosen (IDEAS.md), take the lightest route that keeps it whole, and write it in `source_video.route`:
1. **`edit`**: the original file stays. Replace one line of speech, add a sound, or fix a label onto an object already in
   shot so it follows the object's movement. Every other second is untouched.
   To replace a line: separate the voice from the music, swap only that line, put the music back, then cover and redo
   that line's caption if captions are burned in. If the join can be heard or seen, use `patch`.
2. **`patch`**: the original file stays, except two to four shots re-made in the same style and cut back in, usually the
   turn and the echo, plus the opening shot if the anchor cannot be added to it as a label on an object. Keep the original
   soundtrack running under the new shots and rebuild the captions on them. Match size, frame rate, colour, captions, voice and music across each join.
3. **`remake`**: every shot is made again in the same style. Only when a patch was tried and the joins
   show, or the user asks. A remake is never as close as the original.

Use the project's own source files when they exist: changing one scene there gives a cleaner result than editing the
finished video. For new speech use the same voice if it is known, otherwise the closest match, checked by ear next to the
original. If neither is close enough, re-voice the whole video, not one line.

## 2. Keep the style (before anything else is made)
1. **Find how it was made.** Look it up in the project's video list or registry by title; it often names the style or the
   skill. Use that same style skill.
2. **No recipe? Read it off the video,** then build with the video skill whose look is closest. Frame sheets at two per second plus the transcript are enough to rebuild it.
   Project files are nice to have, never required.
3. **Write the style sheet** in `source_video.style`: cast (face, hair, clothes, build), sets and props, look (palette,
   outline, light, texture), camera (framings, moves, cut rhythm), captions (font, colours, place, words at a time), voice
   (type, pace, tone), sound (music mood, effects).
4. **Match it on stills first** (`patch` and `remake`). Put the first stills beside the original's frames and fix the differences before rendering.

The brand's colours and fonts go on the product and the end card only; captions stay as they were.
Change the look only when the user asks, or when the brief's `no_go` forbids something in it (then log it).

## 3. Find the slot
A product should take over a job an object already does in the story, not arrive as something extra.
1. **List up to five jobs** objects do now: the *proof* that settles it, the thing *argued over*, a character's *tool*,
   something always *in hand*, *set dressing*.
2. **Ask of each:** can this product really do that job? Does cause and effect still hold before and after? For every
   job: would a rival's product in its place break the moment? If not, it is a label (IDEAS.md).
3. **Take the deepest job that passes** (proof and argued over give level 3, tool and in hand level 2, set
   dressing level 1). Nothing passes: back to IDEAS.md. Never force it.

**Prefer a job that happens by 60% of the video.** The gate only warns about a later turn here, because moving the
original's twist may cost more than it gains; then make sure the anchor is strong.

**An audio mention** takes no object's job: use `slot.job` `"spoken line"`, with the old line in `before` and the new one
in `after`.

If the original already shows the brand, its old brand moment is a slot too: move its job to the turn and cut the rest.

## 4. Change as little as possible
Usually the turn, the line either side of it, and a detail added inside shots that already exist (the anchor, the echo).
- No new character whose job is to bring or explain the product. No added beat that only shows it, except a product ending after the
  story (WHAT-IT-IS.md).
- Keep the hook line and the payoff promise; the hook changes only when step 4c shows a new one holds viewers better. Log both in `beat_map`, as
  `change` or `add`. Keep the length within about 10%.
- Fill `beat_map`, one row per original beat: `original_s`, `original`, `action` (`keep`, `detail`, `change`, `cut`, or `add`
  for a new beat), `new`. `detail` means the same beat with something small added in the set. The gate warns when more
  than half the beats are `change`, `cut` or `add`: that is a new video.

## 5. Better, not worse
- Score the original and the remake the same way: the same viewer questions, separate fresh agents, the same frame rate. Save the original's
  result as `review/review_original.md`.
- Run the same-maker check (`reviews/REVIEWS.md`, section 3).
- **It is only done if** the new version holds viewers at least as well (the second they would swipe away), answers 60
  and 68 with "No", and does better on 72 and 73 (name and what it does). If the story got worse, go back to the
  jury's next idea. If that fails too, say the original was better and leave it alone.
- Say where the original is still better, and that scores come from a blind test, not from real views.
