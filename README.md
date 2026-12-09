# Google Flow Studio Brain

![Google Flow Studio Brain](assets/images/hero.jpg)

A ready-to-use brain for making better videos with Google Flow. It gives your AI agent (Claude Code, Codex, Gemini, Antigravity and others) a filmmaking director called Flow Studio, nine focused skills, a source-backed Obsidian knowledge vault, and local tools that turn an idea into a production packet you can take into Flow.

Free and open source under the MIT license. Built by Daniel Agrici for the AI Marketing Hub community. Independent, and not affiliated with Google.

## Who it is for

Anyone who wants a repeatable, evidence-backed way to plan, prompt, and review Google Flow videos instead of guessing shot by shot.

## Quick start

You need Python 3.11 or newer. Nothing else to install for the local tools.

```bash
git clone https://github.com/AI-Marketing-Hub/google-flow-brain.git
cd google-flow-brain
./install.sh                      # installs the skill for Claude Code
# ./install.sh --target codex     # or: agents, antigravity, gemini, openclaw, portable, all
```

Then open a session in this folder (or anywhere, once installed) and ask:

> Use Flow Studio to develop this idea into a production packet: [your idea]

To browse the knowledge, open this folder as an Obsidian vault and start at [wiki/index.md](wiki/index.md). [START HERE](START%20HERE.md) and [Flow Studio](agents/flow-studio.md) explain the full workflow.

## What you get (outputs)

- Treatments and creative direction
- Typed asset, character, and storyboard plans with continuity rules
- Copy-ready Flow prompts, including sound and exact dialogue
- Offline preflight packets with credit estimates and stop conditions
- Candidate review records and edit handoffs
- Worked examples: a [product film](examples/product-film/treatment.md), a [character story](examples/character-story/treatment.md), and an [exact dialogue shot](examples/dialogue-shot/treatment.md)

Start your own project with:

```bash
python3 scripts/flow_project.py init my-film --brief "A short description of the film"
python3 scripts/flow_project.py status projects/my-film
```

Your projects live in `projects/`, which git ignores, so your own work never ends up in a commit.

## Boundaries

The local tools plan and check. They never submit generations, spend credits, or log in for you. You run Flow in your own Google account. Never put API keys, cookies, or browser profiles inside this folder.

Browser automation of Flow (`flow-operator`) is included for reference, but live input and dispatch are switched off by default while a past input incident is investigated. Read [runtime status](references/operator/runtime-status.json) before trying any browser work.

## Maturity

Version 0.3.6. Checks you can run yourself:

```bash
python3 scripts/brain_health.py
python3 scripts/verify_flow_pack.py
python3 tests/test_runtime.py
```

[Verification](references/verification.json) records exactly what was tested. Local checks prove the pack is consistent; they do not prove film quality, which still comes from your own review.

## Credits

Upstream notices for the reviewed open source projects are kept in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and `licenses/`. Text copies of Google help pages and of repositories without a license are not included here; the source ledger keeps their links, dates and hashes.

[AI Marketing Hub Pro](https://www.skool.com/ai-marketing-hub-pro)
