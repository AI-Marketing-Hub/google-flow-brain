# Flow production packet: Pocket beacon: fictional product concept

Evidence: offline-synthetic. No generation has been submitted.

Plan SHA256: `3bafdab3039b9cacd504102ea6df90c025e875e785b80862758cc5a0b976487d`
Registry SHA256: `159ceeb3d88b658489c002a05a0e9f7e238b6cead85159323155dc628460540e`
Surface: flow-web | Declared plan: pro | Aspect: 16:9 | Resolution: 720p
Runtime: 24.0s. Estimated credits: 72.

Credit budget: 72 | Account quote: unknown | Account preflight: not observed
Retry limit: 0 | Stop on: unknown submission or charge, changed model or quote, login change, unsupported mode, rate limit, reference mismatch
Asset readiness: planned. File hashes have not been verified by this offline planner.

Approval is still required for the exact assets, prompts, settings, output count, and maximum spend.

## Asset inventory

| ID | Type | Status | File | SHA256 | Description |
|---|---|---|---|---|---|
| lamp | image | planned | not created | unknown | Fictional brushed-aluminum field lamp with one amber lens and a black woven loop |
| table | image | planned | not created | unknown | Dark wooden worktable beside a rain-streaked window, one fixed east-facing sidelight |

## S01: Reveal the useful change

omni-flash-1.2 | references | 8s | 1 output(s) | 16:9 | 720p
Edit: 0.0s to 8.0s.
Use output segment: 0s to 8s.
Bindings: {"start_frame": null, "end_frame": null, "source_video": null, "voice_reference": null, "visual_references": ["lamp", "table"]}
Dependencies: none
State in: {"lamp": "off"}
State out: {"lamp": "on"}
Transition: cut | Full output duration: 8s

Copy prompt after confirming attachments:

Close-up of the fictional brushed-aluminum field lamp with one amber lens and a black woven carrying loop on the dark wooden worktable beside the rain-streaked window. A hand presses its single switch and the amber lens lights, revealing the wood grain. The camera remains still. Cool east-facing window light and one warm amber pool. End with the lamp lit and the hand out of frame. No generated product claims or lettering.

Audio direction: Quiet rain and soft contact sounds. No dialogue or music. Preserve a short ambient tail.

## S02: Demonstrate portability without invented specifications

omni-flash-1.2 | references | 8s | 1 output(s) | 16:9 | 720p
Edit: 8.0s to 16.0s.
Use output segment: 0s to 8s.
Bindings: {"start_frame": null, "end_frame": null, "source_video": null, "voice_reference": null, "visual_references": ["lamp", "table"]}
Dependencies: S01
State in: {"lamp": "on"}
State out: {"lamp": "on"}
Transition: match | Full output duration: 8s

Copy prompt after confirming attachments:

Medium view of the lit brushed-aluminum field lamp with one amber lens and black woven loop on the dark wooden table beside a rain-streaked window. One hand lifts the lamp gently by its loop and places it down closer to the camera. Its shape and amber lens stay unchanged. A slow lateral camera move reveals the carrying loop. Keep the lamp lit throughout. No lettering.

Audio direction: Quiet rain and soft contact sounds. No dialogue or music. Preserve a short ambient tail.

## S03: End on a clear product silhouette

omni-flash-1.2 | references | 8s | 1 output(s) | 16:9 | 720p
Edit: 16.0s to 24.0s.
Use output segment: 0s to 8s.
Bindings: {"start_frame": null, "end_frame": null, "source_video": null, "voice_reference": null, "visual_references": ["lamp", "table"]}
Dependencies: S02
State in: {"lamp": "on"}
State out: {"lamp": "on"}
Transition: cut | Full output duration: 8s

Copy prompt after confirming attachments:

Low product hero view of the lit brushed-aluminum field lamp and black woven loop on the dark wooden worktable. The camera slowly pulls back while soft rain patterns move on the window behind it. Preserve the single amber lens, metal proportions, and fixed east-facing sidelight. End with a clean stable silhouette and open space on the left for an editor-added title. No generated lettering.

Audio direction: Quiet rain and soft contact sounds. No dialogue or music. Preserve a short ambient tail.

## Preflight notes

- lamp: reference is planned and has not been created or attached
- table: reference is planned and has not been created or attached
- Cost is a dated documentation estimate, excluding retries, extra variants, and upscales; verify in Flow

