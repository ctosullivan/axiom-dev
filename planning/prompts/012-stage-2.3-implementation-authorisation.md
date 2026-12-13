---
id: 012
title: Stage 2.3 implementation authorisation
status: original
date_received: 2026-12-13
source: user prompt, interactive session (Claude Code)
authorising: true
amends: [009, 010, 011]
---

> **Provenance note.** The text below is the complete, verbatim prompt
> that authorised finalising and merging planning PR #11, three
> further targeted amendments to
> `planning/phase-02-stage-2.3-implementation-plan.md` (dependency
> removal without a content change, explicit non-fast-forward
> rejection, and an explicit replay-limitation disclosure), and the
> commencement of Stage 2.3 Implementation PR A. Preserved unmodified
> as historical source material, per `AGENTS.md` §2/§3 and this
> project's established convention (prompts 001–011) of keeping
> prompts with provenance, never reconstructed from memory.
> Harness-level wrapper content is excluded as it is not part of the
> assignment; the prompt text itself is unedited.

# Axiom Dev — Stage 2.3 implementation authorisation

Proceed with Stage 2.3 — Deterministic Integrity and Drift — in ctosullivan/axiom-dev, following AGENTS.md, the amended implementation plan and the existing authorisation in planning/prompts/011-stage-2.3-final-corrective-amendment-and-implementation.md.

The independent assessment of commit 6574d56 rated implementation readiness 9/10. The architecture is accepted. Do not initiate another extensive planning cycle.

1. Finalise planning

Reconcile the actual repository state, complete independent review of PR #11, resolve outstanding material findings, verify latest-head CI and Codex review, and merge under the existing owner authorisation.

Address the following remaining findings through independently reviewed behavioural contracts and executable acceptance fixtures during PR A's contract-first workstream:

* Dependency removal: require reviewed disposition of material dependency removal or reassignment even when the underlying source file is unchanged. Test a two-PR scenario where a reference is removed before its former dependency changes.
* Claim retirement: preserve historical Ledgerkit claims in accordance with the native schema. Valid supersession retains the original record and reciprocal links; deletion must not bypass integrity or review obligations.
* Git comparison: use merge-base-to-candidate comparison for PRs and actual before/after revisions for pushes. Explicitly reject unsupported non-fast-forward updates rather than silently misattributing changes.
* Disposition binding: bind acknowledgements to relevant claim and dependency transitions as well as source content. Preserve squash/rebase compatibility and explicitly document any remaining replay limitations.

Make only necessary targeted plan amendments. Resolve implementation details through contracts, tests and independent verification rather than additional speculative design.

2. Implement PR A

Create a new branch from the merged planning baseline. Preserve this authorising prompt using the established repository convention.

Independently specify and review behavioural contracts, fixtures and expected outcomes before implementing the corresponding production behaviour.

Implement the complete approved Stage 2.3 scope, including:

* Whole-register mechanical integrity and reference validation.
* related() and impacted() knowledge API operations.
* Regression-tested correction of issue #9.
* Deterministic check-drift CLI, revision-aware comparisons and actionable diagnostics.
* Preservation of review obligations across claim, dependency and evidence changes.
* Content-bound dispositions and narrowly scoped waivers.
* All applicable acceptance criteria, regression tests and real-Git counterexamples.

Reuse existing architecture, dependencies, test utilities and CI. Avoid unnecessary abstractions or infrastructure.

Preserve the distinction between mechanical integrity, potential semantic impact and independent semantic verification. Never automatically assign semantic correctness or promote claims to VERIFIED.

3. Verify and review

Run the complete existing and new deterministic test suites, governed-document validation and representative seeded-fault demonstrations.

Conduct independent fresh-context verification, disclose the actual isolation level, open Implementation PR A and request native Codex review.

Resolve substantive findings through bounded corrective cycles consistent with repository governance. Verify that final CI results and review receipts correspond to the exact final PR head.

Do not weaken acceptance criteria or modify expected results merely to obtain passing tests. Escalate unresolved material defects or genuine architectural conflicts.

4. Prepare Ledgerkit handoff

Prepare a self-contained PR B implementation handoff covering pinned-library adoption, real-register validation, consumer CI wiring, positive and negative acceptance scenarios, independent verification and proposed required merge-check configuration.

Do not execute the handoff.

5. Scope and stop condition

Retain all previously approved deferrals. Do not implement comprehensive historical ID-reuse detection, protected-oracle infrastructure, MCP, EC-022 or ShinyLab.

Do not modify Ledgerkit, change repository settings or mark Stage 2.3 Completed.

Return a concise evidence-backed report containing:

* Planning PR merge commit.
* Implementation PR A URL and exact head.
* Acceptance and regression-test results.
* Independent review and Codex dispositions.
* CI status.
* Remaining limitations and deviations.
* Ledgerkit handoff location.
* READY or NOT READY FOR MERGE recommendation.

Stop with PR A independently reviewed and ready for an owner merge decision. Do not merge PR A without explicit approval. Prioritise executable engineering evidence over further planning volume.
