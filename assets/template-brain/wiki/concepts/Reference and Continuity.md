---
title: "Reference and Continuity"
type: "concept"
domain: "google-flow"
status: "active"
created: "2026-11-13"
updated: "2026-12-09"
tags:
  - "domain/google-flow"
  - "type/concept"
  - "confidence/evidence-based"
confidence: "evidence-based"
related:
  - "wiki/concepts/Shot Planning.md"
  - "wiki/concepts/Prompt Design.md"
  - "wiki/concepts/Production Runbook.md"
  - "wiki/concepts/Candidate Review.md"
  - "wiki/concepts/Edit Handoff.md"
  - "wiki/concepts/Flow Capability Profile.md"
source_ids:
  - "flow-create"
source_urls:
  - "https://support.google.com/flow/answer/16353334?hl=en"
---

# Reference and Continuity

EVIDENCE-BASED for Flow reference mechanisms; PRACTITIONER for the continuity ledger.

Google documents clean subject or product references and consistent reference styling in its [creation guide](https://support.google.com/flow/answer/16353334?hl=en). A reference improves guidance; it does not guarantee identity.

## A compact visual bible

For each recurring subject, record silhouette, face or shape, palette, material, scale, wardrobe, distinctive marks, and forbidden changes. Separate persistent identity from state that can change during the story.

For environments, record a simple spatial map, light direction, entrances, persistent objects, and screen geography. Keep the background free of accidental extra subjects. Capture a neutral plate when it helps make the location reusable.

## Asset records

Use stable local IDs. Store a human description, asset type, original file hash, version, intended role, and approval status. If the account exposes saved characters or named assets, record the real Flow identifier privately. A typed handle alone is not proof of attachment.

Do not universalize the upstream @PascalCase convention. It is useful project bookkeeping, while Flow's actual name resolution and its character and voice controls have their own behavior.

## State ledger

Track props, damage, dirt, clothing changes, hand occupancy, object position, lighting phase, gaze, direction, and motion. The state after shot A must be compatible with the state before shot B unless the story explains the change.

A model can preserve appearance and still break causality. Inspect whether the cup is already broken, the door changes hinge side, or the character holds an object in a different hand.

## Boundary workflow

For a continuous handoff, inspect the final usable frame of the accepted clip. Save that frame and explicitly attach it for the next operation when supported. Name the continuation action. Do not replace a reviewed boundary frame with a new invented reference and still call the join verified.

For a deliberate cut, preserve the facts while allowing a new angle. A match cut needs matching shape, motion, or composition. Verify the actual edit boundary, not only two isolated stills.

## Reference allocation

Choose references for identity, setting, composition, style, or voice and state each role. Use the active account's supported count. Flow help documents up to 14 reference images for Nano Banana 3 image generation; that number is not a video ingredient limit. Do not import a maximum from the API into Flow. If the reference set is crowded or contradictory, simplify it before spending.

Related: [[wiki/concepts/Shot Planning.md|Shot Planning]], [[wiki/concepts/Prompt Design.md|Prompt Design]], [[wiki/concepts/Production Runbook.md|Production Runbook]], [[wiki/concepts/Candidate Review.md|Candidate Review]], [[wiki/concepts/Edit Handoff.md|Edit Handoff]], [[wiki/concepts/Flow Capability Profile.md|Flow Capability Profile]].
