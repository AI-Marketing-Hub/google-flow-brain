# Google Flow Studio Brain

Open this folder as the Obsidian vault and start at [wiki/index.md](wiki/index.md) or wiki/canvases/Flow Studio.canvas. The dedicated agent is [Flow Studio](agents/flow-studio.md), with [nine focused skills](SKILL.md).

For a film, ask: "Use Flow Studio to develop this idea into a production packet: [your idea]." It will choose the relevant direction, asset, storyboard, continuity, prompt, production, review, and edit workflows.

Run these from this folder:

```bash
python3 scripts/brain_health.py
python3 scripts/verify_flow_pack.py
python3 scripts/flow_studio.py examples/production-plan.json --format markdown
python3 scripts/flow_project.py init my-film --brief "A short description of the film"
python3 scripts/flow_project.py status projects/my-film
python3 tests/test_runtime.py
```

Private project material stays under projects/ and is excluded from installation and generated exports. Credentials and browser sessions stay outside the brain. The example packet contains planned assets and no generated media.

Read [verification](references/verification.json) for exact local results, native-runtime limits, and remaining live acceptance. No role file or local pass proves that an account or generated film has been tested.

The full review repairs and their evidence are recorded in [repair results](docs/repair-results.md). The later six-finding audit repairs are in [version 0.2.1 audit fixes](docs/audit-fixes-0.2.1.md). Worked examples cover a [product film](examples/product-film/treatment.md), [character story](examples/character-story/treatment.md), and [exact dialogue shot](examples/dialogue-shot/treatment.md).

The native Codex definition is .codex/agents/flow-studio.toml inside this folder. Open a new session in this folder for project-scoped discovery; the current host may need a reload. Syntax and routing can be tested locally, while native discovery remains a separately labeled runtime check. No global configuration was changed.

For direct Flow operation, read [Flow Interface Atlas](wiki/concepts/Flow%20Interface%20Atlas.md), [Tools Catalogue](wiki/concepts/Flow%20Tools%20Catalogue.md), and [current runtime status](references/operator/runtime-status.json). Use `python3 scripts/flow_operator.py coverage` or `find` for selective retrieval. Live input and dispatch are blocked pending investigation of the retained draft-entry incident.

The latest guard and browser-fixture iteration is documented in [0.3.1 verification](docs/iteration-0.3.1.md). The live input incident gate remains active.

The latest repair is [collaborative 0.3.2 verification](docs/collaborative-verification-0.3.2.md). Read the runtime block and project reconciliation state before considering execution.

The [0.3.3 live smoke check](docs/live-smoke-0.3.3.md) records the current live profile and duration-reader correction. No composer input or generation is implied by that result.
