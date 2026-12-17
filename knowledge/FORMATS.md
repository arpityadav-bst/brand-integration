# Formats: three ways to bring a brand into a video

Pick one per video and write it in the plan's `format`. All three share the rules in PRINCIPLES.md: small and unnamed
early, one message, no pitch. Numbers in brackets point to EVIDENCE.md. **In the story** is the default and the only one
we have tested on blind viewers; the other two come from outside research and are unproven here until we test them.

| Format | Use when | Work on an existing video |
|---|---|---|
| **In the story** | The story has a job the product can really do | The shots where that job happens |
| **Audio mention** | The pictures cannot change, or no object fits | One line and one sound |
| **Creator style** | A person talks to the viewer, or shows how they do something | The moment they reach for the product |

**What all three have in common, from 20,000 creator videos [6][7]:** opening on a brand or product message loses viewers,
and never making the brand clear wastes the ones who stay. So: no message at the start, and one clear moment later.

## 1. In the story (`"in story"`)
The product causes the turn. Full method: PRINCIPLES.md and STORY-PATTERNS.md. What works now:
- **Someone uses it.** A hand on the product doing its job beats the product being shown [7].
- **A character says the name once,** at the turn, when the line fits. A heard name ties the video to the brand better
  than anything else measured [7]. No natural line: use the label, and do not force one.
- **Build to the payoff and end on a warm high** (relief, a laugh, a hug), not on information [6].
- **For a series,** about a minute an episode, the same cast, the story first. In a list of nine brand-made drama series,
  four put the product in the plot; none published sales, so treat the form as promising, not proven.

## 2. Audio mention (`"audio mention"`)
The brand is heard, in passing, inside a sentence the video needs anyway.
- **One line, once, at 35% to 60% of runtime.** Never the first line, never in the last 15% of the story.
- **The brand is a detail, not the subject.** Cover the name and the sentence must still give the viewer something.
  And the line must pass the swap test: it is built on
  something only this brand has. Fails: "Try [brand], the app for finding sitters" (an ad), and "The sitter, from [brand], laughed"
  (any rival fits, so it is a label).
- **It belongs to what is happening at that second.** A mention that feels out of place turns people against the brand [8].
- **Same voice, pace and mood as the lines around it.** No pause before it, no music change. It is said by whoever is
  already talking; this is the only format where the narrator may say the name.
- **If something on screen can show it, show it on that word** (a bag, a tag, a phone), small. People remember more when
  they hear and see it together, most of all when they are half watching [9].
- **Once is enough.** Audio sellers advise five or more mentions in 30 s; that is for ads, and in sponsored videos more
  mentions go with less engagement [10].
- **No claim, no web address, no "go to".** A sound that belongs to the product can play softly under the first seconds.
- In the plan: `level` 1 or 2; if nothing is shown earlier, `anchor.first_seen_s` and `turn.at_s` are the line's second;
  `turn.carried_by` is `"line"`. No echo or payoff role is needed, so leave
  `echo.what` empty and `echo.at_s` at the last story second. The gate checks that the name is said exactly once, in the
  beat holding `first_named.at_s`, by 60%.

## 3. Creator style (`"creator"`)
The video is about what this creator always makes, and the product is something they use on the way.
- **Their format is the brief.** Same opening, jokes, framing and length as their other videos.
- **In use before it is mentioned.** It is on the desk or in their hand from the start; the name comes when they need it.
- **Stay on the situation, not the product.** Listing features lowers engagement; so does a long sponsor part [10]. Keep
  the brand moment short, a few seconds in a Short.
- **Relevant, not the whole topic.** Engagement is best when the brand fits the video well but does not take it over [11].
- **Use, don't recommend.** "I love this, you need it" lowers engagement [4]. Show it working and move on.
- **One honest limit** ("it took two tries") goes with more engagement [12]. It must be true, and fine with the brand.
- **Show the failed try first,** then the moment it works.
- **Never fake an experience.** Only a real person who used the product may say they use it. An AI presenter or a cartoon
  may use it in the story, but never gives a personal recommendation.
- Mark the post as sponsored with the platform's own setting.
- In the plan: `speaker` is the creator's name, and every other gate applies as usual.
