# Shot notes for brand beats (what the render skill gets)

Every beat with the brand in it carries a `shot_note`. The render skill keeps its own look and pacing;
these are the points that decide whether the brand moment reads. Each comes from a failure in a real
render (reel and diorama sessions, Dec 2026). The render skill may already enforce some of them; the
note still names them so nothing is left to memory.

## The anchor (inside the hook)
- In the set from the first seconds: off-centre, not named, not looked at, not lit as a pack shot.

## The product at the turn, name and payoff
- Was already in the scene. It never pops in from nowhere or appears on its spoken word.
- Is used: a hand on it, doing the thing the line says. Floating products and self-placing parts read as wrong.
- Reads on a phone without being put on display: the product and the hand or face using it share the frame,
  together filling 30% to 70% of it, the product a little off-centre. Never a speck, never cut by the frame
  edge, never alone in the middle (it reads as a product shot).
- Contrasts with the set: a product the colour of the table vanishes.
- Stays the same in every shot (model, colour, size).
- Its change is big enough to see and held about 1 s.

## Logos, labels, captions
- Logos and labels come only from the brand's files, never drawn by a model, and sit on an object in the
  scene, following its angle and movement. The only one laid over the picture is the end card's.
- Outside the turn, a readable mark is on screen about 1 s at a time (PRINCIPLES.md, "Glimpses, not displays").
- A logo or sign in a lit 3D scene has an unlit face, or it turns grey and unreadable.
- The render waits until every logo and texture has loaded (one test showed a blank plate, another a
  pale flash in the hook).
- Check the aspect ratio of the output frame (a squeezed render passed people and two reviews).
- Text sits in the 9:16 safe area (x 0.08 to 0.92, y 0.10 to 0.72), one text element per zone, labels
  never over captions, and holds dead still once settled.
- Check contrast of captions and brand-colour keywords against what is behind them.
- Exact product names on screen; metaphors belong in the voice, with "like".

## Camera and pacing at the brand beats
- No hold longer than 3 s (a payoff that keeps moving is not a hold, PACE.md); framing changes often, by camera moves more than hard cuts. Two cuts in one
  second read as a stutter.
- Push in to the turn; no empty cutaways (nobody in shot) near it.
- The hero never leaves the screen while the voice talks about it.

## End card
- Starts about 0.65 s after the last word and holds at least 2.5 s over a moving frame (a card up for
  about 1 s failed a marketing review; the gate warns under 2.5 s). A product ending instead runs about 2 s, real footage, moving, with
  "[Name], a [kind]" and at most the line that clears up a joke (WHAT-IT-IS.md).
- The brand name, the web address and at most one provable claim, word for word; never over an actor, the product or the last caption; on
  one shot only (jumping between two shots reads as a stutter).

## Sound and voice
- Mix to -14 LUFS (a first mix came out at -23); music about 18 dB under the voice and ducked.
- A whoosh on camera moves, a soft thud on the turn, a lift in the music at the payoff. One short
  sound belongs to the product: soft under the anchor, clear at the turn, the same in every video. It should
  sound like the object (a click, a hum, a chime), not a jingle.
- Lock picture timing before the sound, and the script before any paid voice.
- If text-to-speech mispronounces the brand, respell it in the voice file only; the plan's `spoken`
  and the captions keep the real spelling, so the gate still sees the name.
