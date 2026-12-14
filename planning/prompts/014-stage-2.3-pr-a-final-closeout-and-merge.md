---
id: "014"
title: "Axiom Dev — Stage 2.3 PR A final closeout and merge"
amends: ["013"]
status: original
date_received: 2026-12-14
---

# Axiom Dev — Stage 2.3 PR A final closeout and merge

## Objective and authorisation

Complete the final verification and merge of Implementation PR A (PR #12) in ctosullivan/axiom-dev.

The independent assessment of commit db30da46323dca1b86867aa4560ce3130ea1aa0a rated merge readiness 8.8/10, confirmed substantial implementation completion, 296 reported passing tests, green CI and all 17 historical Codex review threads resolved.

The architecture and implementation direction are accepted. This prompt authorises targeted final corrections and conditional merge approval. Do not initiate another extensive planning or corrective development cycle.

## 1. Reconcile and correct

Inspect the current repository state, PR #12, latest commits, contracts, tests, CI and review receipts. Preserve this prompt under the established repository convention.

Address the following residual findings, reproducing confirmed defects before correcting them:

* Knowledge-transition binding: ensure dependency-removal dispositions bind the specific normalised reference relationship, including its field, rather than merely claim ID, path, obligation type and source blobs. Reconcile material scope and evidence changes with the approved contract. Preserve squash/rebase compatibility and accepted replay limitations.
* Systematic malformed-input validation: introduce a small table-driven regression matrix covering existing register and disposition field types, including malformed related, non-string upstream.project, invalid blob hashes and incomplete transition structures. Produce structured diagnostics rather than crashes or silent acceptance. Avoid introducing a new schema framework.
* Ledgerkit handoff: explicitly require relevant source changes to fail without disposition, pass with valid reviewed disposition, fail following further relevant changes, and preserve valid acknowledgements through squash merges. Demonstrate both PR and push CI modes, ensuring disposable-branch scenarios actually trigger the relevant workflow.
* Documentation reconciliation: update the PR description, acceptance matrix, active context and behavioural contract to reflect actual implementation, test counts and remaining limitations. Remove stale status statements and unnecessary normative review narrative while preserving historical evidence.

Keep corrections proportional. Do not expand the approved architecture or reopen accepted deferrals.

## 2. Final independent verification

Run the complete deterministic regression suite, governed-document validation and applicable real-Git acceptance scenarios.

Conduct fresh-context independent verification, recording the actual isolation level.

Request native Codex review against the exact final PR head. Confirm:

* All required CI checks pass on that head.
* All applicable PR A acceptance criteria are satisfied.
* No unresolved material correctness findings remain.
* Historical review threads remain appropriately resolved.
* Ledgerkit's handoff is independently reviewable and executable.
* No acceptance criteria have been weakened merely to achieve passing tests.

Authorisation is limited to one targeted corrective pass and final independent verification. Escalate remaining material defects rather than undertaking another open-ended corrective cycle.

## 3. Merge PR A

Provided the preceding conditions are satisfied, this prompt constitutes explicit owner authorisation to merge PR #12.

Immediately before merging, verify the exact reviewed head, required checks, review dispositions and mergeability.

Following merge:

* Confirm the actual merge commit and remote main state.
* Verify post-merge CI and regression status.
* Record the merged revision required for Ledgerkit's pinned-library adoption.
* Reconcile active project documentation and issue #9's resolution.
* Preserve the implementation evidence and review history.
* Record PR A as completed, without marking Stage 2.3 itself Completed.

Avoid unnecessary follow-up commits. Any post-merge documentation changes must follow existing repository governance.

## 4. Prepare for Ledgerkit integration

Finalise planning/phase-02-stage-2.3-ledgerkit-handoff.md with the actual merged Axiom revision and verified implementation contract.

Do not modify Ledgerkit or execute PR B under this authorisation.

Retain the existing separation between pipeline enforcement, required merge checks and protected independent acceptance authority.

Do not change repository settings, commence Stage 2.4, implement Stage 2.4a infrastructure or introduce unrelated functionality.

## 5. Final report

Provide a concise evidence-backed closeout containing:

* Final PR #12 reviewed head and merge commit.
* Disposition of the residual findings.
* Acceptance criteria and regression-test results.
* Independent review outcome and isolation level.
* Final Codex receipt and unresolved-thread count.
* Pre-merge and post-merge CI status.
* Remaining limitations and accepted deferrals.
* Ledgerkit handoff location and implementation readiness.
* Any deviations from this authorisation.

Stop with PR A merged and verified, and Ledgerkit PR B ready for separate implementation authorisation. If merge conditions cannot be satisfied, leave PR #12 open and report the specific blockers.

Prioritise practical engineering evidence, concise documentation and progression to real consumer usage over further synthetic refinement.
