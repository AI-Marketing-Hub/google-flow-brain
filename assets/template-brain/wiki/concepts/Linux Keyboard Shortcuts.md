---
title: "Linux Keyboard Shortcuts"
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
  - "wiki/concepts/Flow Interface Atlas.md"
  - "wiki/concepts/Browser Operation Recipes.md"
  - "wiki/concepts/Operator Verification Coverage.md"
source_ids:
  - "flow-shortcuts-linux"
  - "flow-ui-operator"
source_urls:
  - "https://flow.google.com/"
---

# Linux Keyboard Shortcuts

EVIDENCE-BASED for the official table; live action tests are individually marked. The complete maintained table is [linux-shortcuts.json](../../references/operator/linux-shortcuts.json), with 29 documented actions and context requirements.

Use `python3 scripts/flow_operator.py find "frame" --kind shortcuts` or search for an action such as ingredient, download, search, or filter. The lookup returns exact Playwright key names, active views, effects, and verification status.

## Focus before speed

A key is useful only in its stated view. Click or focus the intended Flow control before typing. Do not send browser-overlapping shortcuts from an unknown focus state. Paste a complete reviewed prompt using the prompt-fill helper and verify its contents; character-by-character entry adds unnecessary uncertainty.

The live video editor test advanced a paused clip from 00:00:00 to 00:00:01 with Shift+Right and returned to 00:00:00 with Shift+Left. This establishes frame stepping, not full-motion review. The Shift+V test exposed a Videos filter chip. Image and upload filter keys were sent, but their resulting filter state was not independently asserted, so they remain documented-only.

Deletion, grouping, paste, upload, undo, and redo can affect project state. Their presence in the table is not permission to invoke them.

Related: [[wiki/concepts/Flow Interface Atlas.md|Flow Interface Atlas]], [[wiki/concepts/Browser Operation Recipes.md|Browser Operation Recipes]], [[wiki/concepts/Operator Verification Coverage.md|Operator Verification Coverage]].
