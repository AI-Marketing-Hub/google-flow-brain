# Operator kit

Read agents/flow-studio.md. Python 3.11 or newer is enough for the local tools; no dependency installation is required.

## A project

Use scripts/flow_project.py init SLUG --brief TEXT, then status PROJECT. Write its production-plan.json using the typed example. Run preflight PROJECT to save a versioned JSON result and complete Markdown packet. Changed prior outputs are preserved under the project's .history/.

The full artifact map is templates/production/project-artifacts.json. Create artifacts when useful rather than pretending empty files mean completed work. Private account observations and generation receipts belong to the project; credentials do not belong anywhere in the brain.

## Standalone tools

Run scripts/flow_studio.py PLAN.json and add --format markdown for a packet. The packet retains aspect, resolution, assets and hashes, bindings, states, dependencies, estimate, quote status, budget, retries, and stop conditions. Structural validity does not certify files or account access.

Run scripts/review_clip.py REVIEW.json to summarize identity-bound operator observations. An incomplete media identity or missing playback/listening evidence leaves the score unset.

For an edit, source_in selects the start of the input segment; the packet displays its source in/out points separately from destination timing. For an extension, duration is added footage and output_duration includes the original clip. edit_duration may use the full extended clip; output_in selects a usable range within that output. Credit estimates charge the newly generated seconds only.

The Python wheel includes its private runtime payload. Its CLI preserves caller-relative paths. Building a wheel needs setuptools, wheel, and pip; ordinary source/custom-root operation still needs only Python. tests/test_wheel.py builds and executes a real wheel offline in a disposable location.

## Verification and maintenance

Run `scripts/brain_health.py`, `scripts/verify_flow_pack.py`, and `tests/test_runtime.py` in either the source pack or an installed copy. `tests/test_install.py` checks the current platform's installer in disposable directories. `tests/test_pipeline.py` also checks export, synthesis protection, and new-vault creation.

Synthesis is preview-only. Use the authorized task to edit owning notes. scripts/build_demo_vault.py --template and the default sample command regenerate exports from the canonical root. Export commands refuse unmarked existing destinations. No automatic production retry or generation transport is implemented.

distribution-policy.json owns private project/staging boundaries and public exclusions. Release selection and final ZIP validation both enforce the private-path rules. The public build copies this policy into Quartz, and its sanitizer applies the same public exclusion list. Private projects and staged sources never belong in distribution artifacts.

## Runtime entrypoints

Codex's project definition is .codex/agents/flow-studio.toml. The Claude wrapper is .claude/agents/flow-studio.md. Both read the canonical agent contract and inherit actual host permissions and tools. A role definition does not establish runtime discovery, a browser session, or a paid-provider connection. No model override is selected.

## UI and Flow Tools

Use `python3 scripts/flow_operator.py coverage`, `find QUERY --kind controls`, `find QUERY --kind shortcuts`, `find QUERY --kind tools`, or `validate`. The installed entrypoint also accepts `google-flow-brain operator ...`. Browser methods and their default dry-run behavior are in [BROWSER_OPERATIONS.md](BROWSER_OPERATIONS.md). The current live-input and dispatch block is authoritative.

The offline operator also supports `reconcile PROJECT --record PRIVATE_OBSERVATION.json`. Read [browser operations](BROWSER_OPERATIONS.md) for evidence fields, pending-attempt rules, and the preserved live incident gate.

## Playwriter browser runner and media helpers

Use `python3 scripts/flow_playwriter.py` (or `google-flow-brain browser ...`) for host diagnostics (`doctor`), Playwriter session binding (`bootstrap`), read-only project inspection (`inspect`), dry-run-default staging and submission (`stage`, `prepare`, `submit`), passive render polling (`wait`), Blob/CDN original downloads with `ffprobe` decode checks (`download`), reconciliation record prep (`prep-reconcile`), ffmpeg contact-sheet review prep (`prep-review`), and private project-scoped runtime overrides (`create-override`).

To install the skill surface into Antigravity, run `./install.sh --target antigravity` on macOS or Linux, or `.\install.cmd --target antigravity` on Windows. Both install to `.gemini/config/skills/google-flow-brain` under your home directory. Run either installer with `--help` for other targets and uninstall options.
