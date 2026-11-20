---
name: flow-review
description: Review Google Flow candidate clips and compare takes using full playback, key frames, listening, and a weighted editorial scorecard.
---

# flow review

This skill is part of the Google Flow Studio Brain. Resolve the brain root at ../../ relative to this skill folder. Read the named notes under wiki/concepts/ and the relevant references only.

Read Candidate Review and Sound and Dialogue. Establish which files and time ranges you actually observed before judging.

Assess story, continuity, motion, image, sound, instruction fidelity, and edit usability. Record concrete defects with timecodes. Use scripts/review_clip.py only to summarize an operator-supplied review, not to manufacture observation.

Frames alone support image detail. Require full playback for motion and timing and listening for audio. Missing observations mean no score, not zero.

A blocking central defect overrides a high weighted score. Recommend accept-candidate, targeted edit, prompt revision, reference revision, or reject. Keep human acceptance separate from the recommendation.

For model comparisons, hold brief, assets, duration, output budget, and selection method constant. Retain failures and do not claim a win from cherry-picked takes.

Canonical knowledge lives in the brain. Do not duplicate model tables in this skill.
