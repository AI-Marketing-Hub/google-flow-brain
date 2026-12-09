---
title: "Credit Planning"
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
  - "wiki/concepts/Flow Capability Profile.md"
  - "wiki/concepts/Automation Decision.md"
  - "wiki/concepts/Production Runbook.md"
  - "wiki/concepts/Shot Planning.md"
  - "wiki/concepts/Candidate Review.md"
  - "wiki/concepts/Research Refresh.md"
source_ids:
  - "flow-credits"
source_urls:
  - "https://support.google.com/flow/answer/16526234?hl=en"
---

# Credit Planning

EVIDENCE-BASED. The authoritative dated pricing source is Google's [credit guide](https://support.google.com/flow/answer/16526234?hl=en); the in-product quote controls the next run.

## Separate a plan from a quote

The local estimator uses a documentation snapshot. It cannot see the account, quota, model switches, promotions, lower-priority mode, or pending usage. Unknown plan means unknown estimated credits, not zero.

The estimate covers the generated duration and output count in the manifest. It excludes retries, unused experiments outside the manifest, upscales, and any unmodeled service. Image generations and upscales cost 0 credits but have [daily limits](https://support.google.com/flow/answer/16729550?hl=en) per model and plan, so they are not unlimited. Omni upscales to 720p or 1080p cost 0 credits through 10 seconds for subscribers, and 4K is Ultra only at 50 credits through 10 seconds.

## Budget by experiment

Choose the main uncertainty before generating. Test composition, motion, identity, or sound with a bounded candidate set. Keep enough budget for the essential remaining shots and the final treatment.

A cheap draft can expose composition failures. It is not proof that a later upscale will fix anatomy, motion, continuity, or speech. Review the content before paying for more resolution.

## Approval packet

Present exact prompts, references and hashes, surface, host, model, mode, duration, output count, resolution, account quote, maximum credits, retry limit, and stop conditions. Keep approval bound to that packet. A changed output count or model changes the work being approved.

Do all free planning and preflight work before requesting generation approval. Do not ask for a vague unlimited production budget.

## Reconcile before retry

Track a local request ID and its submission state. A request may have been accepted even when a client times out. If billing or submission is uncertain, inspect Flow history and credit activity before sending another request.

Use states such as prepared, approved, submitted, pending, succeeded, failed-with-confirmed-no-charge, and reconcile-required. Do not translate an absent receipt into a failed generation.

## Evidence boundary

No credits were spent by the local planner. The synthetic example's estimate is not a balance inquiry, an account quote, or a claim that a video exists.

Related: [[wiki/concepts/Flow Capability Profile.md|Flow Capability Profile]], [[wiki/concepts/Automation Decision.md|Automation Decision]], [[wiki/concepts/Production Runbook.md|Production Runbook]], [[wiki/concepts/Shot Planning.md|Shot Planning]], [[wiki/concepts/Candidate Review.md|Candidate Review]], [[wiki/concepts/Research Refresh.md|Research Refresh]].
