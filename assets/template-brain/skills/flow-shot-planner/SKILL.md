---
name: flow-shot-planner
description: Build a model-aware Google Flow shot manifest with edit timing, asset dependencies, state changes, and a bounded credit estimate.
---

# flow shot planner

This skill is part of the Google Flow Studio Brain. Resolve the brain root at ../../ relative to this skill folder. Read the named notes under wiki/concepts/ and the relevant references only.

Read Shot Planning, Flow Capability Profile, and Credit Planning. Use references/capabilities.json as a dated snapshot, not an account observation.

1. Separate generation length, usable edit length, overlaps, and finished runtime.
2. Give every shot a purpose, mode, duration, output count, references, audio plan, and transition.
3. Record state_in and state_out and order dependencies. Explain deliberate resets.
4. Produce a version 1 manifest using examples/production-plan.json as the structural example.
5. Run python3 scripts/flow_studio.py PLAN.json. Resolve errors and inspect warnings.
6. Render the copy packet with --format markdown.

Keep unknown plan or price unknown. Do not force every scene into one duration, panel count, or camera move. A mechanically valid plan is still offline and requires account preflight and scoped approval before generation.

Canonical knowledge lives in the brain. Do not duplicate model tables in this skill.
