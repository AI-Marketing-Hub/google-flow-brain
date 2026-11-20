# Repository assessment

Static review on 2026-11-13. No upstream software, browser extension, setup script, or binary was executed. Repository claims are not independent account tests.

| Repository | Exact reviewed commit | Commit date | Role in our workflow | Decision |
|---|---|---|---|---|
| crisng95/flowkit | bef59ca40e5ebf5a68f2aaa58fccaa7708b1d9dc | 2026-11-04 | Broad production design and craft references | Borrow ideas; reconcile stale docs before considering its runtime |
| ffroliva/gflow-cli | 96339be1b59f6cd1963c28cf076c317f89c37525 | 2026-11-12 | First candidate for a later controlled CLI trial | Conditional recommendation; alpha and account-dependent |
| kodelyx/flow-agent | 7d7abdd4da1a43954e49603dc2b9214229d891c6 | 2026-09-25 | Alternative wrapper and browser bridge | Defer until binary provenance, licensing, and current model support are resolved |
| agbelemi/google-flow-scripting-skill | 6e97dbb280c8349b7757210c061888817e0cbd1f | 2026-07-29 | Asset, shot-state, storyboard, and continuity method | Adapt the method; replace its capability assumptions |

The gflow-cli default branch is develop. This pin includes the v0.98.0 back-merge; it is not a statement that this exact commit is a published release. Verify a release tag and package provenance before installation.

## Flowkit

EVIDENCE-BASED: [extension/background.js](https://github.com/crisng95/flowkit/blob/bef59ca40e5ebf5a68f2aaa58fccaa7708b1d9dc/extension/background.js) describes the current batchexecute path on flow.google.com, while [ARCHITECTURE.md](https://github.com/crisng95/flowkit/blob/bef59ca40e5ebf5a68f2aaa58fccaa7708b1d9dc/ARCHITECTURE.md) still describes bearer-token-era architecture. Its [batch builder](https://github.com/crisng95/flowkit/blob/bef59ca40e5ebf5a68f2aaa58fccaa7708b1d9dc/agent/services/flow_batch.py) contains first-frame, first/last, references, and text-video builders beyond some missing-feature wording in [CAPTURE.md](https://github.com/crisng95/flowkit/blob/bef59ca40e5ebf5a68f2aaa58fccaa7708b1d9dc/docs/CAPTURE.md). A stale guide is not sufficient to declare the code unsupported, and the presence of a builder is not live success evidence.

EVIDENCE-BASED: [fk-pipeline.md](https://github.com/crisng95/flowkit/blob/bef59ca40e5ebf5a68f2aaa58fccaa7708b1d9dc/skills/fk-pipeline.md) explicitly reports video upscaling unavailable on its migrated path. Therefore Flow's documented upscale support does not establish Flowkit support. [models.json](https://github.com/crisng95/flowkit/blob/bef59ca40e5ebf5a68f2aaa58fccaa7708b1d9dc/agent/models.json) retains older Omni duration maps and REST-era keys. Do not replace private IDs by guessing new names.

PRACTITIONER: retain the project/shot separation, character bible, deliberate camera choice, and review loop. Drop universal prompt-length rules and watermark-removal wording in camera guidance. Do not inherit automatic retries, narration generation, Telegram notifications, or publication from a production orchestrator merely because the skill was read.

## gflow-cli

EVIDENCE-BASED: [PROJECT_STATUS.md](https://github.com/ffroliva/gflow-cli/blob/96339be1b59f6cd1963c28cf076c317f89c37525/docs/PROJECT_STATUS.md) documents charge uncertainty and reconciliation behavior. [cli_models.py](https://github.com/ffroliva/gflow-cli/blob/96339be1b59f6cd1963c28cf076c317f89c37525/src/gflow_cli/cli_models.py) explicitly accepts Omni 1.2 aliases and assembles a static model catalog. [MCP.md](https://github.com/ffroliva/gflow-cli/blob/96339be1b59f6cd1963c28cf076c317f89c37525/docs/MCP.md) describes migrated-host mode restrictions and account cohorts. Its transport contract can be narrower than the official product matrix, including a documented Omni 1.2 end-frame duration restriction.

EVIDENCE-BASED: [mcp/server.py](https://github.com/ffroliva/gflow-cli/blob/96339be1b59f6cd1963c28cf076c317f89c37525/src/gflow_cli/mcp/server.py) removes the named image and video generation tools under its no-spend policy. This is static source inspection of a particular registration policy, not a verified guarantee for every command or a future tool version.

PRACTITIONER: evaluate this tool first if automation is requested. Start with local version/help/capability introspection after an approved installation; account reads and generation remain separate operations. Reconcile uncertain submissions before retry. Read [KNOWN_ISSUES.md](https://github.com/ffroliva/gflow-cli/blob/96339be1b59f6cd1963c28cf076c317f89c37525/KNOWN_ISSUES.md) and configuration for the exact installed version.

## flow-agent

EVIDENCE-BASED: [engine.py](https://github.com/kodelyx/flow-agent/blob/7d7abdd4da1a43954e49603dc2b9214229d891c6/flow-agent/flow_agent/engine.py) delegates generation to an OS-specific executable. The selected Python wrapper and extension source were read. No executable was fetched. The repository root listing did not contain a LICENSE file; no redistribution permission is assumed.

EVIDENCE-BASED: its [binary README](https://github.com/kodelyx/flow-agent/blob/7d7abdd4da1a43954e49603dc2b9214229d891c6/flow-agent/bin/README.md) links a separate public source repository, kodelyx/flow-go. That repository was found and a small source supplement was pinned at 70ec73861091267dd1f57184bcf809a922bea85b (2026-09-24). README, module, Makefile, and main entrypoint were retained. We did not establish that the bundled executables were built from that commit, reproduce a build, audit its protocol internals, or verify Omni 1.2 support.

PRACTITIONER: keep this as an alternative for later evaluation. The presence of a public source link improves inspectability but does not close binary reproducibility or current compatibility gaps. Do not enable account rotation as an implied part of our filmmaking workflow.

## Scripting skill

EVIDENCE-BASED: [FLOW-FEATURES.md](https://github.com/agbelemi/google-flow-scripting-skill/blob/6e97dbb280c8349b7757210c061888817e0cbd1f/reference/FLOW-FEATURES.md) was reviewed in July. It describes Veo extension and Omni features that have since changed. [validate.py](https://github.com/agbelemi/google-flow-scripting-skill/blob/6e97dbb280c8349b7757210c061888817e0cbd1f/scripts/validate.py) enforces that earlier capability matrix. A passing upstream validation can therefore accept retired operations or reject newer supported ones.

PRACTITIONER: retain explicit state, asset references, self-contained independent prompts, and human continuity review. Treat handle spelling, panel grids, mandatory storyboard opening text, forbidden prose tokens, and one-second beat grids as optional local conventions. Avoid universal rules that block a valid creative choice.

## Our combined design

Use the official current product contract for capability checks, a task-fit creative method for the film, and one separately assessed execution path. Store the plan and output evidence independently. Do not fuse four repositories into one large unverified automation stack.
