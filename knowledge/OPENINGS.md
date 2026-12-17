# The opening (step 4c, after the ending is chosen)

Many viewers never reach a brand that only appears late, so the first seconds carry it. But an opening has one job first: **stop people leaving.**
A clever opening that loses them has failed. The opening you already have is the champion; a new one has to beat it.

"The current opening" is the one in the version that won 4b: a finished video's own first seconds, or the winning script's first beats.

## Steps
0. **Does it need a new one?** One fresh reader scores the first 10 s as it is (text check below). A strong claim or question that scores
   7 or more: keep those seconds, and let the brand sit in the set, or come in right after them, by 10 s (the gate then warns instead of failing the anchor; a late anchor is the price of a strong hook). "Leave it alone" is always an allowed answer.
   Otherwise go on.
1. **Ideas.** The three minds of IDEAS.md, fresh, get the ending and the first 10 s. Two openings each, or "leave it".
2. **Would you stay? Text check.** One fresh reader gets the first 10 s of every option, **the current opening hidden among them**. No ending, no
   word about the brand. Whatever does not score above the current opening is out, however clever.
3. **Which one lasts?** If several are left, a second viewer who knows the whole video picks on memory and feeling.
4. **Would you stay? Stills check.** Rough stills of the new one against the current one, with the words. Two fresh viewers, order swapped, before
   any full render. Text catches a wrong idea, stills catch a slow one.
5. **A tie or a loss: the current opening stays.** One fix, one more stills check, then stop. The builder may not overrule it. If a whole-video
   test says the new one is better and the first 10 seconds say it is not, the first 10 seconds decide: those who left never see the rest.
6. Save every viewer's reply in `review/review_opening.md`, word for word. Then fill the plan's `opening`: `kept_or_new`, `current_stay` and `new_stay` (average stay score of the last check that was run), and
   `swipe_points`, one `{what, answer}` for every place a viewer said they would leave: how it was fixed, or why it stays.
   A new opening changes the anchor and the echo: fill both again and repeat the swap test.

**Text check, to paste:**
> You scroll quickly and leave as soon as you are not interested. Here are the first 10 seconds of [n] possible starts. You do not know how they
> continue. For each: would you still be watching at 10 seconds (1 to 10), the moment you would leave and why, does it feel like an ad
> (yes or no). Then pick one, or say equal. Judge only whether you would stay, not whether it is clever. No em dashes.

**Stills check:** the same words with a frame sheet each:
`ffmpeg -t 10 -i in.mp4 -vf "fps=2,scale=240:-1,tile=7x3" -frames:v 1 out.jpg`, plus the spoken words. No video yet: rough stills or storyboard frames.

## What held people, what lost them
- **Held:** a question in the first 3 s (who, why, what is wrong here), with the brand as the suspect or the cause.
- **Lost:** a greeting with the brand's name in it (read as a channel intro, then an ad), a person nobody has introduced, a slow action, the
  video's own best line pushed later.
- A strong first line stays first, and its answer is not delayed by the brand.
- Anyone seen in the opening is named or placed in the same breath ("This is Dad").
- The opening plants something the ending needs, and the story in between keeps it alive.
- Added seconds are paid for with a cut elsewhere: a repeated beat, an explanation.

## The brand's name on an object in the first seconds
Allowed when the object is part of the mystery. Set `opening.on_screen_name` to `true`; put the words in that beat's `caption`. It counts as the anchor, so
`first_named` is still the turn. It is **seen only**: never spoken there, never praised, never explained, and `anchor.addressed_in_hook` stays false.
This is the one exception to "never readable inside the hook".

## Why this page exists
Two of four new openings were worse than the old ones. The old ones had not been in the vote, the judge was asked what is
memorable instead of whether they would stay, the judge knew the ending, every creator had to use the brand in the first 3 s,
and leaving was tested only after building. Small tests with AI viewers on stills: direction, not proof.
