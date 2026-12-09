# Google Flow Studio Brain

![Google Flow Studio Brain](assets/images/hero.jpg)

A ready-to-use brain for making better videos with Google Flow. It gives your AI agent (Claude Code, Codex, Gemini, Antigravity and others) a filmmaking director called Flow Studio, nine focused skills, a source-backed Obsidian knowledge vault, and local tools that turn an idea into a production packet you can take into Flow.

Free and open source under the MIT license. Built by Daniel Agrici for the AI Marketing Hub community. Independent, and not affiliated with Google.

## Who it is for

Anyone who wants a repeatable, evidence-backed way to plan, prompt, and review Google Flow videos instead of guessing shot by shot.

## Quick start

Install Python 3.11 or newer. The local tools do not need any Python dependencies. Clone the repository with Git, or download and extract its ZIP from GitHub.

```text
git clone https://github.com/AI-Marketing-Hub/google-flow-brain.git
cd google-flow-brain
```

### Windows (PowerShell or Command Prompt)

For Claude Code (default):

```powershell
.\install.cmd
```

For Codex:

```powershell
.\install.cmd --target codex
```

Run these commands from the cloned or extracted folder. You do not need Bash, WSL, administrator rights, or a PowerShell execution policy change. If Python is not found, reopen your terminal after installing it, or set `PYTHON_BIN` to the full path to `python.exe`.

### macOS and Linux

```bash
./install.sh                   # Claude Code (default)
./install.sh --target codex    # Codex
```

Both installers accept the same options. Other targets: `agents`, `antigravity`, `gemini`, `openclaw`, `portable`, or `all` for every built-in target. For a custom skill root, use `--target custom --path "path with spaces"`. Run either installer with `--help` for options.

To update, rerun the same install command. To uninstall from the source folder, run `.\install.cmd --uninstall` on Windows or `./uninstall.sh` on macOS or Linux; pass the same `--target` and `--path` options you used to install. Updates and uninstalls keep the previous copy in a sibling backup directory. Installation does not copy private project data.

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

On Windows, use `py -3 -X utf8` in place of `python3` here and in the verification commands below. If the launcher is unavailable, use `python -X utf8`.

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
