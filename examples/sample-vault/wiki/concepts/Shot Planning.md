---
title: "Shot Planning"
type: "concept"
domain: "google-flow"
status: "active"
created: "2026-11-13"
updated: "2026-11-13"
tags:
  - "domain/google-flow"
  - "type/concept"
  - "confidence/practitioner"
confidence: "practitioner"
related:
  - "wiki/concepts/Flow Capability Profile.md"
  - "wiki/concepts/Creative Direction.md"
  - "wiki/concepts/Reference and Continuity.md"
  - "wiki/concepts/Credit Planning.md"
  - "wiki/concepts/Production Runbook.md"
  - "wiki/concepts/Edit Handoff.md"
source_ids:
  - "omni-prompt"
source_urls:
  - "https://deepmind.google/models/gemini-omni/prompt-guide/"
---

# Shot Planning

PRACTITIONER. Segment design is an editorial choice constrained by the active capability profile.

## A shot has a job

Give each shot a purpose, subject action, opening state, closing state, generation duration, intended edit duration, camera plan, audio plan, reference list, and transition. Use one dominant action when reliability matters. Use a more complex sequence only when it is worth testing.

Avoid a universal eight-second or ten-second scene rule. Match the beat to the supported mode and model. The local planner deliberately supports current forward-path models rather than every historical combination.

## Separate generated time and screen time

A plan's screen runtime is the sum of usable edit durations minus transition overlaps. Generation cost includes every full generated output, even when only part of a clip reaches the edit. Extra variants are not free because they share a shot ID.

For the synthetic example, three eight-second outputs produce a 24-second proposed edit with no overlap. This is an arithmetic example, not a generated film.

## Dependencies

A dependent shot may need an accepted earlier clip, a saved final frame, or a newly created reference. Mark that dependency before spending. A parallel generation is suitable only when its inputs already exist and it does not depend on a candidate still being reviewed.

Classify handoffs as cut, match, continuous, or reset. A reset requires an authored reason such as a time jump. A cut can change framing while preserving character and object state. A continuous handoff should specify the boundary frame, direction, velocity, and sound tail.

## Storyboards

Create panels for meaningful authored states. Use as many panels as the idea needs. A rigid panel count per duration is an upstream convention, not a Google requirement.

Keep panel numbers and operator instructions outside the scene unless the image is intentionally a storyboard. A contact sheet is a planning aid. Do not accidentally attach its gutters, labels, or arrows as the desired first frame.

For a video that intentionally follows a storyboard, state panel order and intended beats. The [Omni guide](https://deepmind.google/models/gemini-omni/prompt-guide/) documents storyboard conditioning. Exact timing still needs review.

## Preflight

Run the local planner to catch duration errors, unresolved asset IDs, forward dependencies, state mismatches, budget overflow, and runtime arithmetic. It does not understand the story or prove that a motion can be generated.

Related: [[wiki/concepts/Flow Capability Profile.md|Flow Capability Profile]], [[wiki/concepts/Creative Direction.md|Creative Direction]], [[wiki/concepts/Reference and Continuity.md|Reference and Continuity]], [[wiki/concepts/Credit Planning.md|Credit Planning]], [[wiki/concepts/Production Runbook.md|Production Runbook]], [[wiki/concepts/Edit Handoff.md|Edit Handoff]].
