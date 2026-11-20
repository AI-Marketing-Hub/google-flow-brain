---
title: "Context Compaction Routine"
type: "flow"
domain: "google-flow"
status: "active"
created: "2026-11-13"
updated: "2026-11-13"
tags:
  - "domain/google-flow"
  - "type/flow"
  - "confidence/practitioner"
confidence: "practitioner"
related:
  - "wiki/meta/Memory Governance Policy.md"
  - "wiki/concepts/Production Runbook.md"
  - "wiki/concepts/Credit Planning.md"
  - "wiki/concepts/Candidate Review.md"
  - "wiki/concepts/Edit Handoff.md"
  - "wiki/concepts/Source Evidence.md"
source_ids: []
source_urls: []
---

# Context Compaction Routine

At a project handoff, preserve the accepted brief and copy, current production stage, chosen treatment, asset versions, manifest hash, approval scope, submission outcomes, accepted takes, unresolved defects, and the next action.

Keep this in the project's continuation note. Link to the actual artifacts rather than pasting the whole source ledger. A resumed agent reads that note, checks the referenced hashes and current capability window, and continues the authorized work.

Do not treat a summary as approval for new spend. Keep uncertain submissions in reconciliation-required state. Preserve dissent and rejected takes where they explain the current choice.

## Trigger

A context limit, agent handoff, pause, or resumption of an existing film.

## Prerequisites

Project artifacts, accepted choices, exact user copy, manifest hash, receipts, review records, and unresolved decisions.

## Outputs

A continuation note that identifies the current stage and next authorized action with links to actual artifacts.

## Gates and failure handling

Check referenced hashes and dates before continuing. A summary is not a generation receipt or new spending approval. Preserve the prior continuation when a correction changes an accepted decision.

Related: [[wiki/meta/Memory Governance Policy.md|Memory Governance Policy]], [[wiki/concepts/Production Runbook.md|Production Runbook]], [[wiki/concepts/Credit Planning.md|Credit Planning]], [[wiki/concepts/Candidate Review.md|Candidate Review]], [[wiki/concepts/Edit Handoff.md|Edit Handoff]], [[wiki/concepts/Source Evidence.md|Source Evidence]].
