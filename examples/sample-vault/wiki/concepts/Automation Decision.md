---
title: "Automation Decision"
type: "concept"
domain: "google-flow"
status: "active"
created: "2026-11-13"
updated: "2026-11-13"
tags:
  - "domain/google-flow"
  - "type/concept"
  - "confidence/practitioner"
confidence: "practitioner"
related:
  - "wiki/concepts/Flow Capability Profile.md"
  - "wiki/concepts/Credit Planning.md"
  - "wiki/concepts/Production Runbook.md"
  - "wiki/concepts/Research Refresh.md"
  - "wiki/concepts/Source Evidence.md"
  - "wiki/concepts/Candidate Review.md"
  - "wiki/concepts/Flow Interface Atlas.md"
  - "wiki/concepts/Browser Operation Recipes.md"
source_ids: []
source_urls: []
---

# Automation Decision

PRACTITIONER assessment based on pinned artifacts. This is a conditional selection, not live compatibility verification. The detailed file evidence is in [repository-comparison.md](../../references/repository-comparison.md).

## Recommended path

Use the current Flow web interface for the first small approved film. It makes current model, mode, attachments, and credit settings visible while the creative workflow earns evidence.

For a later automation trial, evaluate gflow-cli first. Its inspected default-branch snapshot reports v0.98.0 alpha, documents the new host, exposes capability introspection, and includes uncertainty-aware error behavior. Its source contains a no-spend registration policy. None of that proves Daniel's account works with it.

The observed Playwriter path now has [[wiki/concepts/Flow Interface Atlas.md|Flow Interface Atlas]] and [[wiki/concepts/Browser Operation Recipes.md|Browser Operation Recipes]]. These live observations do not validate the third-party runtimes reviewed below.

## The four roles

Flowkit provides broad production workflow ideas: project structure, character bibles, camera guidance, review, and orchestration. Its newer batch transport and older architecture text disagree. Inspect implementation and current known limits rather than reading the old architecture as current truth.

gflow-cli is the strongest first candidate for controlled CLI integration in this review. Check the actual release tag separately from its develop default branch before installing. Static capability lists describe the tool's advertised contract, not observed account capability.

flow-agent provides readable wrappers and a browser bridge, but the inspected engine wrapper delegates core work to bundled executables. The root listing has no license file. Its linked public Go source was found and inspected in a bounded supplement; binary-to-source reproducibility remains unverified. This limits protocol audit and redistribution confidence. No executable was downloaded or run.

The scripting skill offers useful asset and state discipline. Its July model matrix predates current retirements, and some validators encode optional creative conventions as hard requirements. Reuse the reasoning without inheriting stale limits.

## Before enabling automation

Choose one tool. Verify its pinned version, dependencies, supported host, credential storage, local network exposure, output retention, and spending controls. Read the source of the specific operation. Keep the first trial to one explicitly approved output.

Do not merge three session systems or browser extensions. Do not install a plugin simply to inspect a README. Do not use service access workarounds as a production strategy.

## Failure boundary

Stop on login changes, unsupported modes, selector drift, rate limits, ambiguous submission, or quote changes. Reconcile rather than resubmit. Any account installation or configuration change requires a concrete reviewable proposal.

Related: [[wiki/concepts/Flow Capability Profile.md|Flow Capability Profile]], [[wiki/concepts/Credit Planning.md|Credit Planning]], [[wiki/concepts/Production Runbook.md|Production Runbook]], [[wiki/concepts/Research Refresh.md|Research Refresh]], [[wiki/concepts/Source Evidence.md|Source Evidence]], [[wiki/concepts/Candidate Review.md|Candidate Review]].
