# Brand Integration V3

Make a brand part of a short video's story. Start with an idea, script, trend reference or existing edit. The skill helps develop a premise, compare versions and check what viewers understand about the product.

**Preview branch.** The original skill remains on [main](https://github.com/arpityadav-bst/brand-integration/tree/main) while V3 awaits a complete video pilot.

## Install

Clone this branch into a new skill folder. Pick the command for your host. Use Python 3.10 or newer. The checks use the standard library and run without Shorts Maker or API keys.

### Claude Code

```sh
git clone --branch v3 --single-branch https://github.com/arpityadav-bst/brand-integration.git "$HOME/.claude/skills/brand-integration-v3"
```

### Codex

```sh
git clone --branch v3 --single-branch https://github.com/arpityadav-bst/brand-integration.git "$HOME/.codex/skills/brand-integration-v3"
```

If that destination already exists, keep your current installation and try the branch in a separate folder. Start a fresh session and name Brand Integration V3 explicitly.

## Try it

> Use Brand Integration V3 to suggest three ways a travel creator could introduce a resort using only a packing list. We have no property photos or verified amenities. Stop at the concepts.

A short brief is enough for provisional ideas. For a factual plan, bring approved evidence. Games, travel and software have category checks. Other products start with discovery.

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

Finish open projects with the version that started them. Start a new V3 project for new work. Earlier approvals and review records do not grant V3 clearance.
