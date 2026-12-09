---
title: "Asset and Storyboard Production"
type: "concept"
domain: "google-flow"
status: "active"
created: "2026-11-13"
updated: "2026-12-09"
tags:
  - "domain/google-flow"
  - "type/concept"
  - "confidence/practitioner"
confidence: "practitioner"
related:
  - "wiki/concepts/Reference and Continuity.md"
  - "wiki/concepts/Shot Planning.md"
  - "wiki/concepts/Prompt Design.md"
  - "wiki/concepts/Flow Capability Profile.md"
  - "wiki/concepts/Production Runbook.md"
  - "wiki/concepts/Candidate Review.md"
source_ids: []
source_urls: []
---

# Asset and Storyboard Production

PRACTITIONER. Use the flow-assets-storyboards skill to turn the visual bible into concrete image prompts and scene states.

## Reference images

Choose a reference's job before writing its prompt: subject identity, product geometry, environment, style, first frame, or last frame. Use clean subject plates and compatible visual treatment. Preserve meaningful marks and proportions. Avoid putting accidental extra characters in an environment reference.

Example planned product plate: a small brushed-aluminum field lamp with a single amber lens and a black woven carrying loop, centered on a plain warm-gray background. Show the complete silhouette and stable proportions with soft even light. This fictional example is not evidence of a real product's properties.

## Image model choice

Flow now documents Nano Banana 3 with native 1K or 2K output and up to 14 reference images. Generate plates at the resolution the shot needs: native 2K has a smaller daily limit than 1K and is not available without a plan. A transparent cutout from Extract or Remove background is a clean subject plate, and both actions always use the Nano Banana 3 daily limit.

Queue related object edits together. Flow applies up to five in one generation turn, which avoids the quality loss of repeated single edits. Keep the original in History and save the accepted version to the project before using it in a prompt.

Do not start a new character or product look on Nano Banana Pro. It retires on 2026-12-22. These are documented behaviors, not results observed in an account.

## Storyboard states

Author the important visible states before asking for a contact sheet. Name the action, composition, object state, and handoff for each panel. Choose the layout for the idea. A panel grid is a planning artifact; its gutters and labels should not accidentally become a video frame.

For a storyboard-conditioned video, state the panel order and progression. Timing remains a generation intention until playback. For a frame-conditioned video, attach the actual accepted frame and describe motion that complements it.

## Typed bindings

The manifest distinguishes image, video, and audio assets. Frame modes name start_frame and end_frame. Editing and extension name source_video. Ingredients use visual references, with an optional voice_reference where supported. An extension's extra images do not replace its source clip.

Record planned assets separately from operator-declared ready files. A digest format check does not verify file bytes or a Flow attachment. Review actual assets before generation.

Related: [[wiki/concepts/Reference and Continuity.md|Reference and Continuity]], [[wiki/concepts/Shot Planning.md|Shot Planning]], [[wiki/concepts/Prompt Design.md|Prompt Design]], [[wiki/concepts/Flow Capability Profile.md|Flow Capability Profile]], [[wiki/concepts/Production Runbook.md|Production Runbook]], [[wiki/concepts/Candidate Review.md|Candidate Review]].
