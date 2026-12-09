---
title: "Flow Interface Atlas"
type: "concept"
domain: "google-flow"
status: "active"
created: "2026-11-13"
updated: "2026-12-09"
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

PRACTITIONER. This atlas records the inspected desktop UI cohort, first on 2026-11-13 and again read-only on 2026-12-09. It is an operating index, not a guarantee that another account or future release has the same controls.

The machine-readable owner is [ui-controls.json](../../references/operator/ui-controls.json). It currently contains 337 context-specific control records: 281 seen again on 2026-12-09, 24 added that day, 24 marked unavailable because the interface changed, and 8 hover or asset-dependent records that keep their earlier date. Use `python3 scripts/flow_operator.py find "Length" --kind controls` to retrieve a small relevant slice.

## Read a control

Each record carries the observed label, semantic role or input label, surface, locator scope, preconditions, expected result, effect class, evidence keys, and last-observed date. An observed label does not prove that invoking the action succeeded. Dynamic asset titles must be supplied at runtime; the redacted sample label is not a real asset handle.

Prefer role and accessible name, or a real input label. Do not copy Angular-generated DOM IDs or a positional menu index into a reusable selector. Duplicate More options controls need the intended toolbar or asset scope. A route change can temporarily leave both old and new controls in the tree: wait for the destination landmark and require one match.

## Effect classes

Read and navigation actions inspect the current surface. Draft-input actions alter the current composer or view. Uploads create remote media. Account-write actions create or modify persistent objects. Credit-spend, publication, destructive, and unknown actions require their applicable authority before invocation.

The Characters navigation opened an empty New character builder in the observed empty state. Leaving that builder without generating or saving was possible. Template selection is a different case: it created a personal remix during one assessment. A navigation-looking card must not be presumed read-only.

The record distinguishes retained full snapshots from explicitly labeled earlier same-session field-note subsets. Internal crop widgets were not exhaustively captured.

The inspector captures buttons, links, named native inputs, radios, switches, tabs, menus, and sliders. Canvas gestures, account-gated states, and inner app widgets are explicit gaps.

## Observed on 2026-12-09

The video model menu lists Omni 1.2 Flash, Veo 3.1 - Lite, and Veo 3.1 - Lite [Lower Priority]. The three entries labeled Leaving Dec 5 are gone. The image model menu lists Nano Banana Pro Leaving Dec 22, Nano Banana 2 Lite, Nano Banana 2.1, and Nano Banana 3. Image settings offer 1k or 2k resolution and Low, Medium, or High thinking, and aspect ratio moved behind an Aspect ratio button.

The prompt box opens in Agent mode with a Flow Agent toggle. The model and settings trigger appear only after that toggle is switched off. Agent settings hold a confirm-before-generating choice and separate image and video defaults. Changing a default is an account write.

## Image editor

Opening an image shows a tool row with Select, Crop, Edit, and Animate, and a status line reading Finding segments while objects are detected. With Select active, clicking a detected object draws a box with handles around it and opens a floating row of four icon buttons above it: Edit, Extract, Color, and Remove. Under that row sits a prompt field labeled Describe changes for the detected object, with an add button, a Start generation arrow, and a Close button. Closing the menu left the image history unchanged in the one observed case.

Object selection happens on a canvas, so the accessibility snapshot shows the menu but not which object is selected. Use a screenshot to confirm the selection before queuing an edit. Extract and Remove background act immediately according to help. Queued edit chips and the Apply control were not reached because no edit was started.

The download menu for a 2K image offered 2K Original size, 4K Upscaled, and 8K Upscaled in an Ultra account. Project settings gained a Detect objects switch.

Related: [[wiki/concepts/Browser Operation Recipes.md|Browser Operation Recipes]], [[wiki/concepts/Flow Tools Catalogue.md|Flow Tools Catalogue]], [[wiki/concepts/Operator Verification Coverage.md|Operator Verification Coverage]].

The live Length control can use a native index: the dated observation showed inputValue 5 over 0..12 while its panel displayed 8 Sec. Read the displayed seconds, not the raw index. The helper translates range bounds from the observed display offset and rejects an unlabeled indexed range. Only the matching local fixture has exercised duration changes; live input remains blocked.
