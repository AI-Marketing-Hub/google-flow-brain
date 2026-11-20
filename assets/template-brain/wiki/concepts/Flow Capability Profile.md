---
title: "Flow Capability Profile"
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
  - "wiki/concepts/Credit Planning.md"
  - "wiki/concepts/Automation Decision.md"
  - "wiki/concepts/Research Refresh.md"
  - "wiki/concepts/Prompt Design.md"
  - "wiki/concepts/Reference and Continuity.md"
  - "wiki/concepts/Production Runbook.md"
source_ids:
  - "flow-models"
  - "gemini-video"
source_urls:
  - "https://support.google.com/flow/answer/16352836?hl=en"
  - "https://aistudio.google.com/docs/video"
---

# Flow Capability Profile

EVIDENCE-BASED. Verification date: 2026-11-13. The maintained machine-readable snapshot is [capabilities.json](../../references/capabilities.json). Recheck the selected account before submitting work.

## Choose the operation before the model

Use text generation for a fresh idea, a first frame for precise opening composition, first and last frames for an intentional transition, references for recurring subjects, editing for a localized change to existing footage, and extension for a continuous action that needs more time. These modes are different contracts.

For new projects, prefer Omni Flash 1.2 when the task needs editing, longer clips, or extension. Compare Veo 3.1 Lite when a standard short clip is sufficient. This is a task-fit recommendation, not a measured quality ranking.

The registry captures the current duration and mode constraints from Google's [feature matrix](https://support.google.com/flow/answer/16352836?hl=en). It keeps retiring models out of new plans. A model name in a repository is not proof that its current transport supports that model.

## Profile to record

Record the product surface, host, account plan, region as actually observed, selected model, mode, aspect, resolution, duration, output count, attachments, and displayed credit estimate. Keep account-specific observations out of the public research corpus.

Resolve any automatic model switch before generation. Treat an agent-only composer, a missing mode, or an unavailable model as a changed profile. Stop the dependent operation and revise the packet.

## Documentation conflicts

The current help matrix and credit table disagree about some retiring Quality durations. The older DeepMind Omni prompt guide describes extension using an older model, while the current Flow help restricts extension to Omni Flash 1.2 subscribers. Use current product help for Flow execution limits and retain the older guide for craft advice.

The API is a separate surface. Its current [video guide](https://aistudio.google.com/docs/video) reports that Veo 3.1 Preview shut down on October 22, 2026. That does not remove Veo 3.1 Lite from Flow.

## Account verification gap

No signed-in Flow session was inspected during this build. No model, region, quota, or generation quality was tested on Daniel's account.

Related: [[wiki/concepts/Credit Planning.md|Credit Planning]], [[wiki/concepts/Automation Decision.md|Automation Decision]], [[wiki/concepts/Research Refresh.md|Research Refresh]], [[wiki/concepts/Prompt Design.md|Prompt Design]], [[wiki/concepts/Reference and Continuity.md|Reference and Continuity]], [[wiki/concepts/Production Runbook.md|Production Runbook]].
