---
title: "Provenance Trace Policy"
type: "meta"
domain: "google-flow"
status: "active"
created: "2026-11-13"
updated: "2026-11-13"
tags:
  - "domain/google-flow"
  - "type/meta"
  - "confidence/practitioner"
confidence: "practitioner"
related:
  - "wiki/concepts/Credit Planning.md"
  - "wiki/concepts/Candidate Review.md"
  - "wiki/concepts/Production Runbook.md"
  - "wiki/meta/Memory Governance Policy.md"
  - "wiki/concepts/Source Evidence.md"
  - "wiki/meta/Uncertainty Eval Policy.md"
source_ids: []
source_urls: []
---

# Provenance Trace Policy

Bind a research conclusion to a source ID, dated capture, and relevant claim. Bind production decisions to the exact manifest, reference versions, generation settings, output count, and approval evidence.

For each submitted generation, retain request identity, observed submission status, output IDs or file hashes, and charge evidence when available. A timeout means reconciliation is needed until Flow history establishes the outcome. Unknown cost remains unknown.

For candidate review, retain clip ID, take/version, file digest, observed time ranges, and reviewer identity. A weighted score without that identity cannot accept an edit take. Corrections keep the original receipt and explain what changed.

## Operating contract

Apply this operating contract whenever settings, assets, accepted takes, or charges change. The confidence tag on this policy does not make an execution record verified. If a take is replaced after review, the new file hash needs a new review; the old score cannot transfer with the filename.

Related: [[wiki/concepts/Credit Planning.md|Credit Planning]], [[wiki/concepts/Candidate Review.md|Candidate Review]], [[wiki/concepts/Production Runbook.md|Production Runbook]], [[wiki/meta/Memory Governance Policy.md|Memory Governance Policy]], [[wiki/concepts/Source Evidence.md|Source Evidence]], [[wiki/meta/Uncertainty Eval Policy.md|Uncertainty Eval Policy]].
