---
title: "Flow Studio Workflow"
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
  - "wiki/concepts/Creative Direction.md"
  - "wiki/concepts/Asset and Storyboard Production.md"
  - "wiki/concepts/Production Runbook.md"
  - "wiki/concepts/Candidate Review.md"
  - "wiki/concepts/Edit Handoff.md"
  - "wiki/flows/Context Compaction Routine.md"
  - "wiki/meta/Brain Health.md"
source_ids: []
source_urls: []
---

# Flow Studio Workflow

The dedicated [Flow Studio agent](../../agents/flow-studio.md) owns the local production lifecycle and uses [the catalogue](../../references/catalog.json) to retrieve relevant skills and knowledge.

Start with the brief, then direction, reference assets, storyboard, continuity, shot manifest, copy-ready prompts, and local preflight. The agent creates each project artifact when useful and preserves accepted user wording.

The offline tools do not inspect a real account or authorize generation. Account preflight, exact approval, submission receipts, candidate review, and edit acceptance are separate evidence stages. Native wrappers inherit the host's actual permissions and available tools.

Use scripts/flow_project.py to create or resume private project work. It does not start a daemon or connect to Flow. A continuation note links current artifacts and records what is actually done.

## Trigger

A new film brief or a request to continue an existing project.

## Prerequisites

The brief or project continuation, relevant skill route, current capability window, supplied references, and exact approved copy.

## Outputs

Treatment, assets and storyboard, continuity, manifest, production packet, and the review/edit artifacts earned by actual execution.

## Gates and failure handling

Planned assets, offline validity, account quote, generation authorization, and human acceptance remain separate. Reconcile uncertain submissions before retrying; preserve accepted versions in project history.

Related: [[wiki/concepts/Creative Direction.md|Creative Direction]], [[wiki/concepts/Asset and Storyboard Production.md|Asset and Storyboard Production]], [[wiki/concepts/Production Runbook.md|Production Runbook]], [[wiki/concepts/Candidate Review.md|Candidate Review]], [[wiki/concepts/Edit Handoff.md|Edit Handoff]], [[wiki/flows/Context Compaction Routine.md|Context Compaction Routine]], [[wiki/meta/Brain Health.md|Brain Health]].
