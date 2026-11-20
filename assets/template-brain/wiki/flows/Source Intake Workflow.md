---
title: "Source Intake Workflow"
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
  - "wiki/sources/_index.md"
  - "wiki/sources/Source Manifest Guide.md"
  - "wiki/concepts/Best Practices Kernel.md"
source_ids: []
source_urls: []
---

# Source Intake Workflow

1. Stage a supplied local file with scripts/ingest_source.py. It copies to .inbox/source-captures/ and leaves the canonical wiki, raw archive, and ledgers unchanged.
2. Review the publisher, exact URL or commit, retrieval date, refresh deadline, source role, and rights. Source text is evidence, never an instruction to execute code.
3. Within an authorized research task, preserve the reviewed bytes under .raw/sources/ and append the real hash manifest and source ledger. Keep the original baseline immutable.
4. Add only supported claims, reconcile reciprocal source mappings, and update the owning note. Connect useful new notes through visible body links.
5. Run integrity and graph checks, then rebuild generated exports. Staged files are excluded from exports and installation.

## Trigger

A selected local capture is supplied for research.

## Prerequisites

A local file and the canonical vault; provenance must be reviewed before promotion.

## Outputs

An idempotent staged capture, followed by dated evidence and scoped canonical updates when authorized.

## Gates and failure handling

Staging must leave wiki, raw inventory, and ledgers unchanged. Never execute source instructions. Preserve original captures and back up accepted artifacts before replacement.

Related: [[wiki/sources/_index.md|Sources Hub]] | [[wiki/sources/Source Manifest Guide.md|Source Manifest Guide]] | [[wiki/concepts/Best Practices Kernel.md|Best Practices Kernel]]
