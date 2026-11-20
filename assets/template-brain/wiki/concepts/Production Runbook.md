---
title: "Production Runbook"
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
  - "wiki/concepts/Creative Direction.md"
  - "wiki/concepts/Reference and Continuity.md"
  - "wiki/concepts/Flow Capability Profile.md"
  - "wiki/concepts/Credit Planning.md"
  - "wiki/concepts/Candidate Review.md"
  - "wiki/concepts/Edit Handoff.md"
  - "wiki/concepts/Flow Interface Atlas.md"
  - "wiki/concepts/Browser Operation Recipes.md"
source_ids:
  - "flow-regions"
  - "flow-agent"
source_urls:
  - "https://support.google.com/flow/answer/16353544?hl=en"
  - "https://support.google.com/flow/answer/17093911?hl=en"
---

# Production Runbook

PRACTITIONER. This runbook prepares a concrete approved production and records its outcome.

## 1. Brief

Load the creative direction and choose the treatment. Build the shortest sequence that satisfies the viewer goal. Record framing and destination before writing prompts.

## 2. Prepare assets

Write the visual bible and state ledger. Inventory real references and planned references separately. Confirm ownership and whether the material is appropriate to upload. Avoid private client content in the public brain.

Use [[wiki/concepts/Flow Interface Atlas.md|Flow Interface Atlas]] for exact controls and [[wiki/concepts/Browser Operation Recipes.md|Browser Operation Recipes]] for repeatable browser actions.

## 3. Verify the active surface

Inspect the actual host, account plan, visible models, supported mode, reference controls, resolution, duration, output count, and credit quote. Save observations privately with a date. Update only claims that those observations support.

Do not infer region from the machine's timezone. Consult the current [regional help page](https://support.google.com/flow/answer/16353544?hl=en) for restrictions.

## 4. Prepare the packet

Use examples/production-plan.json as a schema example. Replace its invented subjects with the approved project's assets. Run scripts/flow_studio.py. Resolve findings. Inspect the human-readable prompt packet and confirm any model-native handles resolve.

## 5. Obtain scoped approval

Present the smallest concrete generation packet with a maximum spend and stop conditions. Keep Flow Agent confirmation enabled unless the user explicitly chooses otherwise. Google's [Agent help](https://support.google.com/flow/answer/17093911?hl=en) documents the confirmation setting.

## 6. Generate and record

After approval, create one candidate or the approved bounded set. Record submitted settings and the asset IDs or output files. If the client cannot determine the outcome, mark reconciliation required and inspect history before retrying.

## 7. Review

Watch the whole candidate at intended speed, inspect key frames and boundaries, and listen to the audio. Choose accept, localized edit, prompt revision, reference revision, or reject. Carry accepted state into dependent shots.

## 8. Assemble

Prepare an edit decision list and the clean source files. Reconcile generated duration with usable screen time. Keep exact text and approved narration in the edit when needed.

## 9. Retain evidence

Record prompts, settings, approved packet hash, cost estimate and actual account evidence separately, output hashes, defects, accepted takes, and lessons. Do not retain browser session secrets.

Related: [[wiki/concepts/Creative Direction.md|Creative Direction]], [[wiki/concepts/Reference and Continuity.md|Reference and Continuity]], [[wiki/concepts/Flow Capability Profile.md|Flow Capability Profile]], [[wiki/concepts/Credit Planning.md|Credit Planning]], [[wiki/concepts/Candidate Review.md|Candidate Review]], [[wiki/concepts/Edit Handoff.md|Edit Handoff]].
