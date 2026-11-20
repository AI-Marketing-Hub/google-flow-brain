---
title: "Claim Verification Flow"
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
  - "wiki/concepts/Source Evidence.md"
  - "wiki/concepts/Research Refresh.md"
  - "wiki/concepts/Flow Capability Profile.md"
  - "wiki/meta/Answer Engine Citability Policy.md"
  - "wiki/meta/Provenance Trace Policy.md"
  - "wiki/sources/_index.md"
source_ids: []
source_urls: []
---

# Claim Verification Flow

## Steps

1. Identify the exact factual assertion and its product surface.
2. Read the cited current official page or pinned implementation file.
3. Record what it supports, what it does not establish, and any conflict.
4. Add or update the claim and reciprocal source mapping. Classify contextual and licensing records separately.
5. Update the owning domain note and affected registry or tests together.
6. Preserve the capture date; a new verification date requires a real source read.

For product constraints, one current official source may be sufficient. For performance comparisons, require matched cases and disclose failed attempts. Creative methods remain practitioner proposals until tested.

## Trigger

A source refresh, disputed capability, model request, or proposed factual change.

## Prerequisites

The exact claim, product surface, ledger IDs, and the current source or pinned file.

## Outputs

A bounded supported, contested, or unknown claim; reciprocal ledgers; updated owning note and registry when relevant.

## Gates and failure handling

Reject surface confusion, stale evidence, unsupported certainty, and invented corroboration. Run integrity and graph checks. Preserve the prior conclusion and record a dated correction if the change fails review.

Related: [[wiki/concepts/Source Evidence.md|Source Evidence]], [[wiki/concepts/Research Refresh.md|Research Refresh]], [[wiki/concepts/Flow Capability Profile.md|Flow Capability Profile]], [[wiki/meta/Answer Engine Citability Policy.md|Answer Engine Citability Policy]], [[wiki/meta/Provenance Trace Policy.md|Provenance Trace Policy]], [[wiki/sources/_index.md|Sources Hub]].
