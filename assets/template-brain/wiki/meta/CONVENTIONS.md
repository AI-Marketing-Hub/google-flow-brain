---
title: "CONVENTIONS"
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
  - "wiki/concepts/Source Evidence.md"
  - "wiki/concepts/Research Refresh.md"
  - "wiki/meta/Memory Governance Policy.md"
  - "wiki/meta/Provenance Trace Policy.md"
  - "wiki/meta/Uncertainty Eval Policy.md"
  - "wiki/meta/Start Here.md"
source_ids: []
source_urls: []
---

# CONVENTIONS

The package root is the canonical Obsidian vault. The generated template and sample are exports, not other homes for active facts.

## Frontmatter metadata

Every wiki note has title, type, domain, status, created, updated, tags, confidence, related, source_ids, and source_urls. Domain is google-flow. Confidence is one lowercase value: evidence-based, practitioner, contested, or folklore. Use exactly one domain, type, and confidence tag.

related contains vault-relative note paths for machine retrieval. Visible navigation uses resolving wikilinks in the body. Do not add broad metadata link lists to hide visible orphans. A note's overall confidence does not replace claim-level caveats.

## Knowledge ownership

Current facts live in the relevant note and capabilities.json. Source metadata lives in references/source-ledger.json and claims in references/claim-ledger.json. Local scripts and project records are implementation and execution evidence, respectively. Keep .raw/ source bytes unchanged; add new dated captures and append their manifest entries.

## Links and sources

Use explicit extensions for non-Markdown files and path-qualified hub links. A Markdown note and a Base must not share a stem. Keep links relevant, remove self-links, and ensure every active page has a visible incoming route. Resolve factual source IDs to the central ledger. Practitioner craft guidance needs an honest label rather than an invented citation.

## Maintenance

Synthesis previews proposals and never replaces curated notes or canon. New projects use the project workflow. Exporting a vault must carry its real source manifest. Verification records say whether evidence is local, account-observed, generated, or human-accepted. Publishing or release requires separate authorization and a review of rights and private material.

Related: [[wiki/concepts/Source Evidence.md|Source Evidence]], [[wiki/concepts/Research Refresh.md|Research Refresh]], [[wiki/meta/Memory Governance Policy.md|Memory Governance Policy]], [[wiki/meta/Provenance Trace Policy.md|Provenance Trace Policy]], [[wiki/meta/Uncertainty Eval Policy.md|Uncertainty Eval Policy]], [[wiki/meta/Start Here.md|Start Here]].
