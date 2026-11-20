---
title: "Synthesis Workflow"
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
  - "wiki/decisions/Approval Queue.md"
  - "wiki/deliverables/Action Roadmap.md"
  - "wiki/flows/Source Intake Workflow.md"
  - "wiki/deliverables/Health Scorecard.md"
  - "wiki/concepts/Best Practices Kernel.md"
source_ids: []
source_urls: []
---

# Synthesis Workflow

1. Read source notes and `.raw/.manifest.json`.
2. Separate facts, interpretation, and recommendations.
3. Add confidence and failure path to recommendations.
4. Link recommendations to [[wiki/decisions/Approval Queue.md|Approval Queue]] and [[wiki/deliverables/Action Roadmap.md|Action Roadmap]].

## Trigger

Reviewed source changes or a proposed reusable lesson.

## Prerequisites

The actual source delta or tested lesson, claim mapping, owning note, and current raw manifest.

## Outputs

Coverage proposals first, followed by scoped curated edits only within the authorized task.

## Gates and failure handling

Run scripts/synthesize_brain.py for a nonmutating preview. Do not generate placeholder canon or parallel fact homes. Retain previous accepted artifacts and revert only the authored change if validation fails.

Related: [[wiki/flows/Source Intake Workflow.md|Source Intake Workflow]] | [[wiki/deliverables/Health Scorecard.md|Health Scorecard]] | [[wiki/concepts/Best Practices Kernel.md|Best Practices Kernel]]
