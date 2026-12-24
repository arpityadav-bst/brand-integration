<img src="https://raw.githubusercontent.com/arpityadav-bst/arpityadav-bst/main/art/banner-brand-integration.webp" width="100%" alt="Brand Integration. Seen early, said late: put a product inside the story, not on top of it" />

**[Used by Blue AI Shorts Maker](https://github.com/arpityadav-bst/blueai-shorts-maker)** &nbsp; **[More of my work](https://appyships.pages.dev)**

Make a brand part of a short video's story. Start with an idea, script, trend reference or existing edit. The skill helps develop a premise, compare versions and check what viewers understand about the product.

It works alone, and [Blue AI Shorts Maker](https://github.com/arpityadav-bst/blueai-shorts-maker) uses it to make whole films.

## Install

Use Python 3.10 or newer. The checks use the standard library and need no API keys. For Codex use `.codex` instead of `.claude`.

```sh
git clone https://github.com/arpityadav-bst/brand-integration.git "$HOME/.claude/skills/brand-integration"
```

If you already have an older copy there, rename that folder first. Then start a fresh session.

## Try it

> Use brand-integration to suggest three ways a travel creator could introduce a resort using only a packing list. We have no property photos or verified amenities. Stop at the concepts.

A short brief is enough for provisional ideas. For a factual plan, bring approved evidence. Games, travel, software and ordinary products (general) have their own checks. Health, money and alcohol brands use general too, and the truth check is then stricter about promises.

From this folder you can inspect the template or question set without starting any reviews.

```sh
python -B -X utf8 scripts/brand.py template brief
python -B -X utf8 scripts/brand.py questions viewer
```

The host supplies creative work and authorized independent reviews. The Python commands validate local records. A blind reader describes what the story implies. The host checks those expectations against evidence, including any feature a viewer could reasonably infer from a joke. No command renders, publishes or calls an AI provider.

See [the skill](SKILL.md), [record formats](references/records.md) and [review procedure](references/reviews.md). Keep campaign files outside this repository.

## Existing projects

The [original skill at 62d306c](https://github.com/arpityadav-bst/brand-integration/tree/62d306c19fa33dcafdd7f5dde586bbf5aa6ec272) remains available for existing work. Its checker and example still run here.

```sh
python -B scripts/check_plan.py examples/brook-cat-drama/plan.json --brief examples/brook-cat-drama/brief.json
```

Finish open projects with the version that started them. Earlier approvals and review records do not clear new work.
