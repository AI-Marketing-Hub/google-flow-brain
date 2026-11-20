# Flow production packet: Mara finds the light

Evidence: offline-synthetic. No generation has been submitted.

Plan SHA256: `4f082a0409c2b321fd74376a6d5d847f5adccd443735ac32bbc7d7bc0bf37a3a`
Registry SHA256: `159ceeb3d88b658489c002a05a0e9f7e238b6cead85159323155dc628460540e`
Surface: flow-web | Declared plan: pro | Aspect: 16:9 | Resolution: 720p
Runtime: 12.0s. Estimated credits: 36.

Credit budget: 36 | Account quote: unknown | Account preflight: not observed
Retry limit: 0 | Stop on: unknown submission or charge, changed model or quote, login change, unsupported mode, rate limit, reference mismatch
Asset readiness: planned. File hashes have not been verified by this offline planner.

Approval is still required for the exact assets, prompts, settings, output count, and maximum spend.

## Asset inventory

| ID | Type | Status | File | SHA256 | Description |
|---|---|---|---|---|---|
| mara | image | planned | not created | unknown | Fictional adult Mara, short dark curls, green canvas coat, small brass key in right hand |
| doorway | image | planned | not created | unknown | Blue timber doorway, brass lock on screen right, soft afternoon light from screen left |

## S01: A small choice opens a possibility

omni-flash-1.2 | references | 6s | 1 output(s) | 16:9 | 720p
Edit: 0.0s to 6.0s.
Use output segment: 0s to 6s.
Bindings: {"start_frame": null, "end_frame": null, "source_video": null, "voice_reference": null, "visual_references": ["mara", "doorway"]}
Dependencies: none
State in: {"key": "right hand", "door": "closed"}
State out: {"key": "right hand", "door": "open"}
Transition: cut | Full output duration: 6s

Copy prompt after confirming attachments:

Medium close shot of fictional adult Mara with short dark curls and a green canvas coat at the blue timber doorway. She holds a small brass key in her right hand, unlocks the brass lock at screen right, and pushes the door open with her left hand. The camera stays on the same side of the doorway. Soft afternoon light enters from screen left. End with the door open and key still in her right hand.

Audio direction: Quiet room tone and the small lock click where visible. No added dialogue or score.

## S02: Pay off the reveal while preserving identity

omni-flash-1.2 | references | 6s | 1 output(s) | 16:9 | 720p
Edit: 6.0s to 12.0s.
Use output segment: 0s to 6s.
Bindings: {"start_frame": null, "end_frame": null, "source_video": null, "voice_reference": null, "visual_references": ["mara", "doorway"]}
Dependencies: S01
State in: {"key": "right hand", "door": "open"}
State out: {"key": "right hand", "door": "open"}
Transition: match | Full output duration: 6s

Copy prompt after confirming attachments:

Reverse medium shot from inside the open blue timber doorway. Fictional adult Mara has short dark curls, a green canvas coat, and a small brass key still held in her right hand. She looks toward a warm pool of light on the floor and smiles once. The camera makes a gentle push toward her face. Keep the doorway open, the key visible, and the coat unchanged. One quiet physical action.

Audio direction: Quiet room tone and the small lock click where visible. No added dialogue or score.

## Preflight notes

- mara: reference is planned and has not been created or attached
- doorway: reference is planned and has not been created or attached
- Cost is a dated documentation estimate, excluding retries, extra variants, and upscales; verify in Flow

