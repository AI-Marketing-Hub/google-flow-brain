---
title: "Prompt Design"
type: "concept"
domain: "google-flow"
status: "active"
created: "2026-11-13"
updated: "2026-11-13"
tags:
  - "domain/google-flow"
  - "type/concept"
  - "confidence/evidence-based"
confidence: "evidence-based"
related:
  - "wiki/concepts/Creative Direction.md"
  - "wiki/concepts/Shot Planning.md"
  - "wiki/concepts/Reference and Continuity.md"
  - "wiki/concepts/Sound and Dialogue.md"
  - "wiki/concepts/Candidate Review.md"
  - "wiki/concepts/Research Refresh.md"
  - "wiki/concepts/Live Production Lessons.md"
source_ids:
  - "veo-prompt"
  - "omni-prompt"
source_urls:
  - "https://deepmind.google/models/veo/prompt-guide/"
  - "https://deepmind.google/models/gemini-omni/prompt-guide/"
---

# Prompt Design

EVIDENCE-BASED for supported prompting elements; PRACTITIONER for the composition recipe below. Model guides are suggestions, not deterministic control languages.

The [Veo guide](https://deepmind.google/models/veo/prompt-guide/) describes framing, style, subject, environment, action, and sound. The [Omni guide](https://deepmind.google/models/gemini-omni/prompt-guide/) also covers multimodal references and conversational editing.

## Write a shot instruction

State the subject and its action, the setting, the composition, the camera's behavior, the light and material treatment, and the desired final state. Add sound and exact dialogue when needed. The priority is a coherent image, not a word-count target.

Example: A close view of a cracked ceramic cup on a rain-darkened windowsill. One drop gathers at the crack and falls onto the wood. The camera remains still. Cool window light outlines the glaze. End with the drop gone and the cup unmoved.

## Make the prompt self-contained

An independent generation has no reliable knowledge of a previous shot. Replace unresolved phrases such as 'as before' with the required visible state. Saved character handles can be useful only after they resolve to actual Flow assets. Local manifest IDs are bookkeeping, not model-native magic.

Do not contradict a reference image. When animating a carefully prepared frame, describe the desired motion and the final state rather than redesigning the subject.

## Camera and motion

Choose framing and one primary movement that clarify the beat. A slow push can emphasize a reveal; a lateral move can explain spatial relationships; a static shot can make an object change easier to read. Avoid combining incompatible camera moves by habit.

Timing cues communicate intention. They are not a guarantee of frame-accurate execution. Keep exact titles, legal text, subtitles, and precise beat synchronization available for the editor when correctness matters.

## Edits

When editing an existing clip, name what changes and what must remain: subject identity, wardrobe, framing, duration, camera movement, environment, or sound. A small targeted edit is a useful experiment. It can still introduce other changes, so review the whole result.

The observed identity limitation is recorded in [[wiki/concepts/Live Production Lessons.md|Live Production Lessons]]. A negative instruction needs output review.

## Reject inherited folklore

Do not require a universal 100 to 150 word prompt, a separate camera sentence, a mandatory negative-prompt suffix, or one timing line per second. Do not promise that 'no watermark' removes provenance. Do not ban all visible text when the user's concept actually requires it. A negative instruction is an instruction to test, not a service setting.

Related: [[wiki/concepts/Creative Direction.md|Creative Direction]], [[wiki/concepts/Shot Planning.md|Shot Planning]], [[wiki/concepts/Reference and Continuity.md|Reference and Continuity]], [[wiki/concepts/Sound and Dialogue.md|Sound and Dialogue]], [[wiki/concepts/Candidate Review.md|Candidate Review]], [[wiki/concepts/Research Refresh.md|Research Refresh]].
