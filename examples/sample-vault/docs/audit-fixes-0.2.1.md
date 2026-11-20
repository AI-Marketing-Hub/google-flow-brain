# Full audit repairs: version 0.2.1

Evaluation date: 2026-11-13. All six findings from the preserved workspace audit were repaired. The audit itself remains a historical record outside this reusable pack. The current verification receipt binds this version to its reports and content manifest.

| Finding | Repair | Verification |
|---|---|---|
| A01: Private projects and staging entered source ZIPs | Shared distribution policy excludes projects, .inbox, and .history at every path depth. The only permitted project file is the reusable projects/README.md. Selection and final ZIP validation both enforce it. | Tracked and untracked synthetic private files, a deliberately contaminated ZIP, and a real three-artifact packaging run in a disposable copy |
| A02: Edited source ranges vanished from the copy packet | Packets show source_in, source_out, output range, full output length, and deliberate reset reasons before the prompt. | Two otherwise identical edits starting at zero and five seconds retain different visible source ranges |
| A03: Python wheel lacked the runtime | The wheel carries an explicit portable runtime closure including scripts, schemas, evidence, skills, agents, and capability data. | A real offline wheel build is unpacked into a separate directory and runs health, integrity, and preflight outside the source tree |
| A04: CLI resolved user paths from the package folder | CLI launches packaged scripts without changing the caller's working directory. | Relative input plans, relative output files, and relative project workspace creation from a separate caller directory |
| A05: Extension edit length was limited to new seconds | Generation cost uses added seconds; usable output can span the full source-plus-extension duration. Explicit output_in supports choosing just the new tail. | A 12-second source plus eight-second extension allows a 20-second edit at 24 credits, accepts the 12 to 20 tail, and rejects 13 to 21 |
| A06: Public filters omitted the canonical claim JSON and projects | Quartz and the final sanitizer both read the shared public exclusion policy, covering private directories, both claim ledger formats, source ledger, raw data, and reports. | Sanitizer adversarial fixtures plus a real Quartz 4.5.2 build with public and private sentinels; no private sentinel reaches compiled output |

The real Quartz build also exposed two configuration defects. File exclusions now avoid directory glob suffixes, and local preview leaves baseUrl unset rather than an invalid empty string. Sitemap and RSS emission stay off until an actual publication hostname is configured. No site was published.

Version 0.2.1 adds eight targeted domain regressions and a real-wheel smoke test. The complete pipeline retains deterministic export checks, immutable source hashes, disposable installation and replacement backup checks, and installed-runtime checks. Private production work is excluded from reusable exports and packaging.

Live Flow inspection is a separate evidence class. Playwriter reached the signed-in account, observed the available Omni 1.2 Flash settings and displayed quote, uploaded a selected character reference, and completed one zero-credit image generation. Video submission, motion review, sound review, and human acceptance require their own records. No paid video generation follows from these local repairs.

The pre-fix backup is retained outside the pack: 20261113T014301Z-pre-six-fixes.tar.gz, SHA256 5a3a9ada86a7a615b6941b4899ed7d52deec6f4524f22eef6c7e1288e873f2f5. Original raw research bytes were preserved. No global installation, commit, push, publication, or finishing-chain change was performed.

The optional pinned Quartz build toolchain reported 20 npm dependency advisories (13 high, three moderate, four low). Its checkout and fixture output are retained outside the reusable pack under workspace tooling/. This repair does not certify that upstream toolchain for public hosting or untrusted content. A publication needs dependency triage and a fresh build. Canonical health and dash scans exclude third-party checkouts, node_modules, and generated site output.
