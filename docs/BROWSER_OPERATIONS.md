# Browser operations

The Python operator CLI is offline. The JavaScript library uses an already authorized Playwriter page. No extension, daemon, account, or global agent is installed by this pack.

## Retrieve first

```bash
python3 scripts/flow_operator.py coverage
python3 scripts/flow_operator.py find "Length" --kind controls
python3 scripts/flow_operator.py find "frame" --kind shortcuts
python3 scripts/flow_operator.py find "Storyboard Studio" --kind tools
python3 scripts/flow_operator.py validate
```

The default lookup returns at most 12 matches. Use a narrow query and the appropriate kind. Read the control's scope, action effect, evidence date, and expected result. A label observation is not an action test. Metadata in the tool gallery does not establish that its implementation works.

## Load the browser library

Read the installed Playwriter skill and full guide once per session. Set state.flowBrainRoot to this pack's actual absolute path in a Playwriter execution. Then run the installed Playwriter CLI with `-s SESSION -f /absolute/pack/scripts/flow_browser_actions.js`. Loading creates state.flowOps and performs no browser operation.

Bind a new execution context on each call. Passing the current callbacks prevents a retained function from writing to an old output buffer or keeping an old abort signal.

```javascript
const op = state.flowOps.forPage({
  page: state.page,
  snapshot,
  getLatestLogs,
  emit: console.log,
  fetch,
  signal,
  projectDir: state.flowProjectDir,
  projectUrl: state.flowProjectUrl,
});
```

The two project values must identify the selected private local project and its actually observed Flow URL. The helper does not discover another account or choose an arbitrary tab. If the page closes, select or create a suitable authorized page, inspect it, and bind a fresh context. Never replay a possibly dispatched generation after a closed-page error.

## Current runtime block

Live input and dispatch are disabled in references/operator/runtime-status.json after an unplanned generation during a draft-entry test. The observed additional balance change was 24 credits. Cause is unestablished. Do not bypass the block through direct browser input or another submit path. Mock tests enable flags only in a disposable synthetic pack and never clear the real runtime block.

## Ordinary methods

- `op.observe(label)` returns and emits a fresh snapshot and page logs. It may repeat a failed navigation snapshot once; it never repeats the preceding click.
- `op.openAsset({title})` opens one existing asset from the grid and waits for its editor heading. The resulting native asset ID is read from the observed editor route.
- `op.fillPrompt({file,sha256})` defaults to a file-verifying dry-run. Its blocked live design reads a private project file, verifies its digest, focuses the prompt box, fills the complete text, and compares the normalized visible content.
- `op.attachImage({optionName,reference})` defaults to dry-run. Its blocked live design adds one existing picker image, where reference has file, sha256, and native_media_id. It verifies local bytes and the actually attached native image ID. A correct existing attachment is a no-op; a different attachment stops the method.
- `op.setProfile(profile)` defaults to dry-run. Its blocked live design selects the supplied complete draft profile and reads its quote. The observed video profile fields are media, type, modelLabel, aspect, resolution, duration, and outputs. The observed image profile uses thinking instead of video type, duration, and resolution. Unsupported controls or unreadable values stop the operation.
- `op.readProfile(profile)` checks the selected values without silently changing them. A native range input can supply its value and bounds without explicit ARIA value attributes.
- `op.downloadOriginal({editorAssetId,destination,expectedSha256,expectedMediaId})` supports the observed 720p original-video download. It checks the active editor identity, passively observes one original media response, fetches that exact URL, requires an expected SHA-256 or an independently observed media ID, verifies the MP4 file marker and supplied identity, and refuses an unexpected existing destination. Signed URLs remain in memory. This method does not upscale or infer private endpoints.

Private paths must remain within projectDir, including their real symlink destinations. Temporary example data is not an actual Flow asset binding. Multiple browser actors can change the selected asset or settings between UI steps; stop on drift and do not claim atomic control over the service.

## Guarded submission

Prepare a concrete non-authorizing draft after creating actual prompt files and running project preflight:

```bash
python3 scripts/flow_operator.py draft-approval projects/my-film --project-url https://flow.google.com/project/OBSERVED_PROJECT_ID
```

Replace the example URL with the exact observed project URL. Redirect the returned draft to a private project file only when ready. The draft contains actual file digests but null native media bindings and quotes. It grants no authority. Its schema is [operator-approval.schema.json](../schemas/operator-approval.schema.json); the [synthetic example](../examples/operator-approval.synthetic.json) is deliberately non-executable.

Before a paid call, complete actual references, quotes, take identity, and the bounded total. Preserve the user's explicit approval for that exact packet in the private receipt, and enable only that approved project. Do not convert a draft or synthetic example into authority without the corresponding user instruction.

`op.prepareSubmission({approvalFile,shotId})` checks the exact plan, preflight, prompt, reference bytes, native attachment, UI profile, current quote, prior dispatches, and remaining approved budget. `op.submitOnce({...})` defaults to the same dry-run. Actual dispatch is blocked by current runtime status. Its enabled design requires execute true, an explicit-user approved receipt, and a project that is enabled and has not consumed its approval.

The paid helper currently supports only the observed Omni 1.2 single-image Ingredients path. Other Flow modes require a separately checked manual UI workflow. Project generation_authorized must be the boolean true; approval_consumed and reconciliation_required must both be the boolean false. Missing flags and string values stop execution. Runtime input and dispatch permissions are checked again before later mutations, and approval-file bytes must stay unchanged during preparation.

The helper reserves the budget under a short project-wide lock and creates a durable per-take marker before clicking. Exclusive writeFileSync with flag wx is supported by the verified Playwriter scoped filesystem; openSync and closeSync are unavailable there. A stale reservation or uncertain dispatch requires inspection and reconciliation, not automatic deletion or retry. File-based receipts and locks are operating guards, not proof of human authorization by themselves.

After submission, inspect history, record the native result and file hash, and reconcile the actual account balance. A returned click is not completion or known billing. Mark consumed approvals and unresolved outcomes in project.json. Full-speed playback, listening, and human creative acceptance remain separate from technical decode and sampled-frame review.

## Verification scope

The retained browser records include the draft-entry incident and partial action observations; no safe live input success is claimed. The guarded dispatch path is covered by offline mocked-browser adversarial tests, including changed inputs, unknown charges, duplicate dispatch, uncertain outcomes, concurrent takes, and path escapes. The upgrade incurred one unplanned 24-credit generation during draft-entry testing. It is retained as an incident and grants no approval for another run.

For the real local browser fixture and retained passive live-gate checks, see [iteration 0.3.1](iteration-0.3.1.md). A local DOM pass does not establish safe Flow input.

## Final observation and pending attempts

The guarded paid design keeps settings open. It performs trial actionability, resolves named control handles, then reads prompt, checked radios, model, duration, quote, the current semantic reference-image collection, and retained button state together in one synchronous DOM callback. Detached or changed controls stop the helper. The final click retains the observed element and uses a bounded 5000ms timeout. A popup that blocks actionability must cause refusal, never automatic dismissal or force-clicking.

A coherent DOM read is not an atomic service transaction. Another actor or backend can still change state after that read and before the click completes. Use a dedicated tab and preserve the current incident gate. Local and mock tests do not authorize enabling this path or establish safe live Flow behavior.

Every committed attempt sets project reconciliation_required true. Pending started, uncertain, returned, or orphan-marker records block other shots and new receipt IDs across the project. The lock is project-wide. Durable markers are retained. A stale project.reservation requires inspection; the CLI does not delete it automatically.

Record actual observations in a private version 1 JSON file with approval, shot, take, billing_known true, actual_credits, outcome completed or failed, recorded_by, evidence_file, evidence_sha256, and dispatch_marker_sha256. Completed results also require their observed native_media_id in UUID form. Unknown billing, null credits, and synthetic examples cannot clear pending state. Evidence must be local to the project and hash-matched.

Run `python3 scripts/flow_operator.py reconcile projects/my-film --record billing-observation.json`. This appends operator-reported facts and updates only the derived reconciliation flag. It does not enable generation, clear consumed approval, change the runtime gate, or independently verify provider billing. The next attempt still needs its unchanged explicit approval and remaining known budget. Repeated reconciliation of identical evidence is idempotent.

The collaborative checks and limits are recorded in [version 0.3.2](collaborative-verification-0.3.2.md).

## Live Length value interpretation

The current read-only Flow observation displayed 8 Sec while the native range value was 5 with bounds 0..12. Prefer the nearby visible Length seconds. Indexed controls without readable displayed seconds stop validation. Draft range changes translate bounds using the observed display-minus-native offset and still require live-input permission and final visible-value verification. The matching local fixture exercises this mapping; live duration adjustment remains untested. See [version 0.3.3](live-smoke-0.3.3.md).

## Playwriter CLI orchestrator and native Blob downloads

Use `scripts/flow_playwriter.py` (also available as `google-flow-brain browser ...`) to drive Playwriter without hand-crafted shell snippets:

```bash
google-flow-brain browser doctor
google-flow-brain browser bootstrap --project projects/my-film --url https://flow.google.com/project/OBSERVED_PROJECT_ID
google-flow-brain browser inspect --session SESSION --project projects/my-film --save
google-flow-brain browser stage --session SESSION --project projects/my-film --approval approval.json --shot S01
google-flow-brain browser prepare --session SESSION --project projects/my-film --approval approval.json --shot S01
google-flow-brain browser submit --session SESSION --project projects/my-film --approval approval.json --shot S01
google-flow-brain browser wait --session SESSION --project projects/my-film --baseline-file observations/LATEST.json
google-flow-brain browser download --session SESSION --project projects/my-film --asset EDITOR_UUID --out renders/S01-T01.mp4 --expected-media-id EDITOR_UUID
google-flow-brain browser prep-reconcile --project projects/my-film --approval-id ID --shot S01 --take T01 --evidence renders/S01-T01.mp4 --credits 24 --outcome completed --recorded-by Daniel --media-id NATIVE_UUID --apply
google-flow-brain browser prep-review --project projects/my-film --video renders/S01-T01.mp4 --shot S01 --take T01
```

Key design rules:

- `bootstrap` creates a dedicated Playwriter session (`--tab-group flow --patchright` by default) and binds only an already-open tab matching the exact project URL.
- `op.downloadOriginal()` supports both native `blob:` downloads (bounded `URL.createObjectURL` hook with exact `download.url()` match, MP4 `ftyp` validation, and guaranteed `finally` restoration) and direct `flow-content.google/video/` CDN responses. `browser download` also runs local `ffprobe`/`ffmpeg` decode checks and writes a `.meta.json` sidecar.
- Never edit canonical `references/operator/runtime-status.json` for a single authorized run. Instead, create a private project-scoped override with `google-flow-brain browser create-override --project projects/my-film --url ... --authorized-by ... --reason ...` and pass `--runtime-override runtime-override.json` only for that authorized project.
- `stage` and `submit` default to dry-run unless `--execute` is explicitly supplied alongside a valid approval receipt and unlocked project override.
- `op.inspectProject()`, `op.listAssets()`, and `op.waitForNewResult()` are strictly read-only and never click Generate.
