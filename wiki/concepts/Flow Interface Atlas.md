---
title: "Flow Interface Atlas"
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
  - "wiki/concepts/Browser Operation Recipes.md"
  - "wiki/concepts/Flow Tools Catalogue.md"
  - "wiki/concepts/Operator Verification Coverage.md"
source_ids:
  - "flow-ui-operator"
  - "flow-duration-live"
source_urls:
  - "https://flow.google.com/"
---

# Flow Interface Atlas

PRACTITIONER. This atlas records the inspected desktop UI cohort on 2026-11-13. It is an operating index, not a guarantee that another account or future release has the same controls.

The machine-readable owner is [ui-controls.json](../../references/operator/ui-controls.json). It currently contains 313 context-specific control records. Use `python3 scripts/flow_operator.py find "Length" --kind controls` to retrieve a small relevant slice.

## Read a control

Each record carries the observed label, semantic role or input label, surface, locator scope, preconditions, expected result, effect class, evidence keys, and last-observed date. An observed label does not prove that invoking the action succeeded. Dynamic asset titles must be supplied at runtime; the redacted sample label is not a real asset handle.

Prefer role and accessible name, or a real input label. Do not copy Angular-generated DOM IDs or a positional menu index into a reusable selector. Duplicate More options controls need the intended toolbar or asset scope. A route change can temporarily leave both old and new controls in the tree: wait for the destination landmark and require one match.

## Effect classes

Read and navigation actions inspect the current surface. Draft-input actions alter the current composer or view. Uploads create remote media. Account-write actions create or modify persistent objects. Credit-spend, publication, destructive, and unknown actions require their applicable authority before invocation.

The Characters navigation opened an empty New character builder in the observed empty state. Leaving that builder without generating or saving was possible. Template selection is a different case: it created a personal remix during one assessment. A navigation-looking card must not be presumed read-only.

The record distinguishes retained full snapshots from explicitly labeled earlier same-session field-note subsets. Internal crop widgets were not exhaustively captured.

The inspector captures buttons, links, named native inputs, radios, switches, tabs, menus, and sliders. Canvas gestures, account-gated states, and inner app widgets are explicit gaps.

Related: [[wiki/concepts/Browser Operation Recipes.md|Browser Operation Recipes]], [[wiki/concepts/Flow Tools Catalogue.md|Flow Tools Catalogue]], [[wiki/concepts/Operator Verification Coverage.md|Operator Verification Coverage]].

The live Length control can use a native index: the dated observation showed inputValue 5 over 0..12 while its panel displayed 8 Sec. Read the displayed seconds, not the raw index. The helper translates range bounds from the observed display offset and rejects an unlabeled indexed range. Only the matching local fixture has exercised duration changes; live input remains blocked.
