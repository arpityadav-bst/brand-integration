# Lessons

One entry per lesson, newest first: date, what happened (with numbers where they exist), and the rule
or file it changed. A lesson that changes nothing says why.

## 2026-12-14: first dry run, rounds 2 and 3 and the marketing review
- Round 2 (app screen inside the scene, 3 s, raccoon in shot): the viewer watched to the end of the
  story and got the payoff, but q60 still read the card as "the ad part". Round 3 (cropped card over his
  live reaction for 2.2 s, end card with the App Store line): q60 moved off the card ("felt more like
  part of it") onto the plain logo end card. By the gate the run still fails q60 after the two allowed
  rounds, so per step 8 it does not ship as is.
- Marketing review failed 96 and 97: the real screen shows a delivery app's name and a bank card, and the story
  stages a look-back feature as a live alert.
- Changed: PRINCIPLES.md ad tells (end card kept in the world; third-party names on real screens
  cleared or covered; captions match the screen; the product only does what it really does).
  Then enforced: scripts/screen_checks.py (new plan fields `real_screens`, beat `caption`,
  `end_card.in_world`); the dry-run plan now fails on the uncovered names and the "1 AM" caption.

## 2026-12-14: first dry run (a money app, raccoon "me at 1 AM"; run files kept out of the shared copy)
- Round 1 failed the blind viewer test on q60: the real app screen held 5 s alone on a dark background
  with the raccoon gone; the viewer called it an ad break and would have swiped at 15 s. The anchor
  (a sticker of the real mark on the phone case) passed q54: "too small to notice", yet the unprompted
  recap still named the brand.
- The payoff (eating leftovers) read as "he ate anyway"; the viewer could not tell what the app changed.
- Changed: PRINCIPLES.md (two new rules: screens inside the scene with the character in shot, about 3 s;
  the payoff must make the product's effect readable); check_plan.py warns on a brand-focus beat over
  3.5 s; the echo rule now counts the last 15% of the story, not of the runtime, because the end card
  is not story.

## 2026-12-14: skill created
- Built from the product lead's ask (brand at the end reaches 5 to 10% of viewers) and the designer's brief (opening on
  the brand sounds salesy; stay with the story, show the brand as early as possible).
- Starting evidence, from reads of our own posted Shorts: the "outsider accuses the PC"
  skit won with the product in shot from second 1 (median about 1.7K, 15 Oct); a 3D mascot brand's
  escalation gags and ad parodies worked while feature guides flopped (7 Dec); a pet-care brand's facts
  passed 1K 17 of 17 on YouTube (7 Dec).
- Not yet proven: no video has been made and posted with this skill. The first real retention curves
  and comment counts go here.
