# What is it? (the viewer must know the name and what kind of thing it is)

Two videos passed the plan and viewer checks, then failed the marketing review: viewers remembered the name, but did not know it was the name of a game. A name nobody can place sends nobody anywhere.

## The campaign goal decides how clear it must be (brief: `campaign_goal`)
| Goal | What the viewer leaves with | 73b, "what kind of thing is it?" |
|---|---|---|
| `awareness` | the name and what kind of thing it is | must be right; fix it before the video is reported done |
| `comments` | the name; the kind is a bonus | worth knowing |
| `views` | a good story; the name is a bonus | worth knowing |

The script prints a WARN for a wrong 73b for now (see the end). On an `awareness` campaign the builder treats that WARN as a fail, and `--final` fails on it. A right answer in other words: add the
word to `kind_words`.
Brief: `product_kind` (one or two plain words: "mobile game") and `kind_words` (words that count as understanding it: "game"). Pick words a wrong answer would not
hold. The script only looks for the word, so read every 73b answer yourself.

## How to say it without an ad (plan: `what_it_is`)
1. **`product ending`**: about 2 s of the real product moving, **after the story**, with the name or logo on it, then straight back to the first frame.
   Add the kind ("[Name], a [kind]") only when the footage alone does not show what it is, or 73b came back wrong without it. Gameplay shows a game; a box may not.
   The surest way in our test. On screen only, never spoken. It is the end card (`end_card.kind: "product"`), comes after the echo, has no "download" and no web
   address, and is the one end card that need not be in the world of the story. List the footage in `real_screens` like any product screen; with no times or counts in it, `shown_facts` is `["none shown"]`.
2. **`character line`**: someone in the story says the kind in passing ("everyone in this game used to be somebody else"). Works
   during the story, less surely. The name is still said at most once.
3. **`visible use`**: the action itself makes it plain (a fountain the dog drinks from). Enough for most physical products.
4. **`on-screen word`**: a small line by the name. Weak in a voiced video, useful in a silent one.
A shot of the product or a phone **inside** the story comes last: it did not tell people what it was, and it felt like an ad.

Many viewers leave before the ending. So on an awareness campaign with a product ending, also fill `what_it_is.early`: what says it
earlier (2, 3, or 4 in a silent video). Using both did not score higher with people who watched to the end; it is for those who do not.

## Saying what it is can turn jokes into claims (plan: `joke_as_claim`)
As long as nobody knows it is a game, "added [a silly thing] to my base" is a joke. Say it is a game and some viewers may believe the game has it. List every
invented thing shown or said: `{thing, real_feature, could_pass_as_real}`. `could_pass_as_real` is true when a viewer could fairly think the product
really has it: it is plausible, shown straight, with no exaggeration that marks it as a joke. **Then change the joke**: make it plainly impossible, push it
further, or swap it for a real feature. **Never add a disclaimer** ("[Silly thing] not included", "not a real feature"): by the end the viewer has seen the
whole joke, and a line explaining it reads like small print and spoils the ending. Check captions, title and description the same way.

## The name must be heard right (brief: `heard_as`, plan: `voice_check.heard`)
Text-to-speech swallows names. Give the voice the brief's `name_spoken_as`. After the voice is made and before the render, run two different speech-to-text models and write what each heard for the name in
`voice_check.heard`. If neither matches `heard_as`: respell it in the voice file only, or record again. In an existing video, first check how its own voice says it.

## Where the name goes when posting
**Never in the title, whatever the goal.** In one large client campaign the typical YouTube video with the brand in its title had clearly fewer views than one without.
Format, topic and age were not separated, so the name may not be the cause, but the early-name study in EVIDENCE.md points the same way.

| Place | What goes there |
|---|---|
| YouTube title | the story only |
| YouTube description, hashtags | the name and what it is. Few people open it: never count on it |
| **The video** | most of the work |
| Instagram caption | there is no title, so the first words do its job: **the joke first, then the name and what it is**, before the "more" cut |

Instagram: "[the joke in one line]. [Name] is a [kind]." No disclaimer. Opening with the name is a WARN, not a fail: we have no
results against it there. Set the plan's `platform`. No URL anywhere.

## A finished video that only lacks this
When someone asks: the 2 s product ending, made once and joined to each video, is the cheapest thing that worked. Then one small on-screen line, then one new voice line.
Never a full remake for this.

For the product ending alone, the story is untouched, so there is no plan file, idea search, 4b or 4c. Do this: fill the brief; check the original for
jokes that now read as claims; make the ending; watch it once with sound; the safe-area check on the ending; then the viewer test (54, 60, 68 "No", 72 and 73b right), the same-maker check
(the ending is the only difference allowed) and the marketing review (take the plan out of its prompt, "no plan" where a
question needs one; 96 and 97 must be "Yes"). Read the answers by hand against those rules. Anything that touches the story itself is an
ordinary edit: REMAKES.md and the full gate.

## How sure are we
One or two AI viewers per version, on stills or text, store pictures instead of moving footage, one campaign. So 73b and invented things print WARN until they have held
on three more videos; then set `PROVISIONAL = False` in `scripts/what_checks.py`.
