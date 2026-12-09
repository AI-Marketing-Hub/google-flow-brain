---
title: "Flow Capability Profile"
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
  - "wiki/concepts/Credit Planning.md"
  - "wiki/concepts/Automation Decision.md"
  - "wiki/concepts/Research Refresh.md"
  - "wiki/concepts/Prompt Design.md"
  - "wiki/concepts/Reference and Continuity.md"
  - "wiki/concepts/Production Runbook.md"
source_ids:
  - "flow-models"
  - "flow-images"
  - "flow-nb3-launch"
  - "gemini-video"
source_urls:
  - "https://support.google.com/flow/answer/16352836?hl=en"
  - "https://support.google.com/flow/answer/16729550?hl=en"
  - "https://blog.google/innovation-and-ai/models-and-research/google-labs/google-flow-nano-banana-3/"
  - "https://aistudio.google.com/docs/video"
---

# Flow Capability Profile

EVIDENCE-BASED. Verification date: 2026-12-09. The maintained machine-readable snapshot is [capabilities.json](../../references/capabilities.json). Recheck the selected account before submitting work.

## Choose the operation before the model

Use text generation for a fresh idea, a first frame for precise opening composition, first and last frames for an intentional transition, references for recurring subjects, editing for a localized change to existing footage, and extension for a continuous action that needs more time. These modes are different contracts.

For new projects, prefer Omni Flash 1.2 when the task needs editing, longer clips, or extension. Compare Veo 3.1 Lite when a standard short clip is sufficient. This is a task-fit recommendation, not a measured quality ranking.

The registry captures the current duration and mode constraints from Google's [feature matrix](https://support.google.com/flow/answer/16352836?hl=en). It keeps retired models out of new plans. Veo 3.1 Fast, Quality, and Omni Flash 1.1 were scheduled to leave on 2026-12-05 and no longer appear in help. A model name in a repository is not proof that its current transport supports that model.

## Image models

Flow help lists four image models. Nano Banana 3, announced on [2026-12-08](https://blog.google/innovation-and-ai/models-and-research/google-labs/google-flow-nano-banana-3/), generates natively at 1K or 2K and accepts up to 14 reference images. Nano Banana 2.1 and Nano Banana 2 Lite share one daily pool. Nano Banana Pro is Ultra only and retires on 2026-12-22, so do not build a new look on it.

Images cost 0 credits and are metered by [daily limits](https://support.google.com/flow/answer/16729550?hl=en) per model and plan. Extract and Remove background always run on Nano Banana 3 and count against its limit. Treat the daily limit as a budget: a storyboard of 30 frames at native 2K is a large share of a Plus or Pro day.

Use Nano Banana 3 for reference plates, first and last frames, and transparent cutouts. Whether its frames behave differently as video ingredients is not documented. Test one frame before preparing a full set.

## Profile to record

Record the product surface, host, account plan, region as actually observed, selected model, mode, aspect, resolution, duration, output count, attachments, and displayed credit estimate. Keep account-specific observations out of the public research corpus.

Resolve any automatic model switch before generation. Treat an agent-only composer, a missing mode, or an unavailable model as a changed profile. Stop the dependent operation and revise the packet.

## Documentation conflicts

The creation page still names Nano Banana Pro as the default image model, while the models page restricts and retires it. Read the active model in the prompt box. The older DeepMind Omni prompt guide describes extension using an older model, while the current Flow help restricts extension to Omni Flash 1.2 subscribers. Use current product help for Flow execution limits and retain the older guide for craft advice.

The API is a separate surface. Its current [video guide](https://aistudio.google.com/docs/video) reports that Veo 3.1 Preview shut down on October 22, 2026. That does not remove Veo 3.1 Lite from Flow.

## Account verification gap

A read-only inspection of one Ultra account on 2026-12-09 confirmed the Nano Banana 3 menu entry, the Leaving Dec 22 label on Nano Banana Pro, the removal of the retired video models, and the object menu in the image editor. Daily limits, other plans, other regions, and every edit or generation path remain unobserved. See Operator Verification Coverage.

Related: [[wiki/concepts/Credit Planning.md|Credit Planning]], [[wiki/concepts/Automation Decision.md|Automation Decision]], [[wiki/concepts/Research Refresh.md|Research Refresh]], [[wiki/concepts/Prompt Design.md|Prompt Design]], [[wiki/concepts/Reference and Continuity.md|Reference and Continuity]], [[wiki/concepts/Production Runbook.md|Production Runbook]].
