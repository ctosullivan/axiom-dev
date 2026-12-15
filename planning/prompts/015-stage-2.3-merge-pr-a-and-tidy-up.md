---
id: "015"
title: "Axiom Dev — Stage 2.3 Merge PR A and tidy up"
amends: ["014"]
status: original
date_received: 2026-12-15
---

# Stage 2.3 — Merge PR A and tidy up

Complete the closeout of PR #12 in ctosullivan/axiom-dev, following AGENTS.md. The independent assessment of 9555117 rated merge readiness 9.2/10, with 310 passing tests, green CI and all 20 historical review threads resolved.

This prompt authorises the following:

1. Verify and merge: Confirm current-head CI, mergeability and completed native Codex review with no outstanding material findings. Retry Codex if necessary within reasonable bounds; escalate persistent failures rather than silently waive review. Merge PR #12 once conditions are satisfied and verify post-merge CI.
2. Housekeeping: Close issue #9, reconcile active documentation and AC1–AC53 references, record the actual merged revision, and remove obsolete merged branches where safe.
3. Ledgerkit handoff: Record the library pin, correct CI wiring for explicit PR/push modes, and separate source-drift acceptance scenarios (fail, disposition, pass, stale disposition, squash merge) from dependency-removal scenarios. Ensure disposable branches exercise actual CI triggers.
4. Closeout: Independently review, validate and merge one bounded housekeeping PR. Report exact revisions, CI and review evidence, remaining limitations and Ledgerkit readiness.

Preserve this prompt and historical evidence. Avoid further speculative hardening, extensive documentation rewriting or production refactoring. Defer general documentation simplification to Stage 2.5.

Stop with PR A merged, housekeeping complete and Ledgerkit PR B ready for separate authorisation. Do not modify Ledgerkit, change repository settings or mark Stage 2.3 Completed.
