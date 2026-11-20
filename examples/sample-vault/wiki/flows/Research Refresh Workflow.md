---
title: "Research Refresh Workflow"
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
  - "wiki/flows/Source Intake Workflow.md"
  - "wiki/sources/Source Manifest Guide.md"
  - "wiki/concepts/Best Practices Kernel.md"
source_ids: []
source_urls: []
---

# Research Refresh Workflow

Refresh cadence: Weekly for capabilities and repository compatibility; recheck model, cost, and account access before every production run.

1. Start with official, primary, vendor, regulator, standards-body, or API docs.
2. Record URL, retrieval date, version, deprecation/sunset notes, and confidence.
3. Update `references/current-requirements.md`.
4. Only then update domain-specific recommendations.

## Trigger

A refresh deadline, changed UI or model inventory, conflicting official pages, or a requested operation outside the registry.

## Prerequisites

The affected capability or repository question, current ledger entries, prior captures, and authorized public source access.

## Outputs

A source delta, new dated captures, updated source and claim ledgers, registry changes, and affected regression cases.

## Gates and failure handling

Do not advance a retrieval date without reading the source. Preserve old raw bytes and frozen regression registries. If a source is unavailable, keep the relevant claim stale or uncertain and defer dependent generation.

Related: [[wiki/flows/Source Intake Workflow.md|Source Intake Workflow]] | [[wiki/sources/Source Manifest Guide.md|Source Manifest Guide]] | [[wiki/concepts/Best Practices Kernel.md|Best Practices Kernel]]
