---
id: 013
title: Stage 2.3 final implementation correction
status: original
date_received: 2026-12-14
source: user prompt, interactive session (Claude Code)
authorising: true
amends: [012]
---

> **Provenance note.** The text below is the complete, verbatim prompt
> that authorised one additional bounded corrective cycle on Stage 2.3
> Implementation PR A (ctosullivan/axiom-dev#12), beyond the three
> corrective rounds already completed under
> `planning/prompts/012-stage-2.3-implementation-authorisation.md`,
> to address five findings from an independent assessment of commit
> `9a10cd3a56f2f1cd1f4f8e1c95b932566c70e069`. Preserved unmodified as
> historical source material, per `AGENTS.md` §2/§3 and this project's
> established convention (prompts 001–012) of keeping prompts with
> provenance, never reconstructed from memory. Harness-level wrapper
> content is excluded as it is not part of the assignment; the prompt
> text itself is unedited.

# Axiom Dev — Stage 2.3 final implementation correction

## Objective and authorisation

Complete the remaining corrective work on Stage 2.3 Implementation PR A in ctosullivan/axiom-dev, following AGENTS.md, the approved implementation plan and existing behavioural contracts.

The independent assessment of PR #12, commit 9a10cd3a56f2f1cd1f4f8e1c95b932566c70e069, rated merge readiness 8/10 and identified five remaining implementation findings.

The architecture is accepted. This prompt authorises one additional bounded corrective cycle beyond the previous review limit, including fresh-context verification and native Codex review.

Do not initiate another extensive planning exercise.

## 1. Reconcile the actual state

Inspect PR #12, its current head, production code, acceptance tests, CI results, contracts and all unresolved Codex review threads.

Reconcile any changes since the assessed commit. Reproduce the following findings before correcting them; do not duplicate work already satisfactorily completed.

Preserve this authorising prompt under the established repository convention.

## 2. Correct the five outstanding findings

### A. Non-fast-forward push enforcement — AC47

Introduce an explicit CLI invocation mode distinguishing pull requests from pushes, preferably:

* --mode pull-request: compare merge base against candidate head.
* --mode push: compare actual before/after revisions and reject non-fast-forward updates.

Reuse the existing ancestor-detection primitive.

Demonstrate through actual CLI invocations and real Git fixtures that ordinary divergent PRs pass correctly, fast-forward pushes are evaluated correctly, and non-fast-forward pushes fail closed.

Update the consumer integration contract and Ledgerkit handoff accordingly. Do not claim AC47 is satisfied merely because the underlying helper is tested.

### B. Disposition binding

Ensure dispositions distinguish the actual obligation being reviewed, rather than relying solely on claim ID, path and source blob hashes.

Bind acknowledgements to the relevant obligation type and material knowledge transition, including where applicable:

* Source modification.
* Dependency removal or reassignment.
* Material claim scope or evidence changes.
* File deletion.
* File rename, including destination identity.
* Upstream compatibility-target changes.

An acknowledgement of one obligation must not silently clear a materially different obligation.

Preserve squash-merge and rebase compatibility, deterministic content-based validation and the accepted historical replay limitation.

Add positive and negative regression fixtures. Avoid introducing a general-purpose knowledge-versioning system.

### C. Authoritative revision consistency

The current working-tree cleanliness check does not necessarily detect ignored files, while some authoritative inputs are still read directly from the filesystem.

Ensure that dispositions, register records, scope manifests and other authoritative inputs used by check-drift correspond to the committed candidate revision.

Prefer revision-aware Git reads or an equivalently reliable, minimal mechanism over increasingly elaborate working-tree cleanliness checks.

Demonstrate that ignored or uncommitted sidecars, register files and scope manifests cannot alter the acceptance result for a committed candidate.

Preserve existing event-logging behaviour.

### D. Disposition schema integrity

Complete deterministic validation of disposition records before using them to clear obligations.

Reject and report:

* Incorrect enclosing field types, including acknowledged_paths: 42.
* Malformed nested entries.
* Missing or invalid required binding fields.
* Duplicate disposition identities.
* Filename/claim-ID mismatches.
* Invalid acknowledgement or waiver statuses and missing required waiver scope.

Malformed input must produce actionable structured diagnostics rather than silently disappear, overwrite another disposition or cause an uncaught exception.

Add corresponding regression tests, including malformed records unrelated to otherwise detected impacts.

### E. Upstream-transition attribution

Resolve ambiguous attribution where multiple claims for the same upstream project start at the same version but move to different versions.

Test a real fixture containing:

* Claim A: 1.0 → 2.0
* Claim B: 1.0 → 3.0
* Claim C: unchanged at 1.0

Ensure each claim receives only applicable review obligations, consistent with the existing upstream-impact contract.

Prefer explicit per-claim transition attribution. Where conflicting project-wide targets cannot be interpreted unambiguously, report the conflict and fail closed rather than generating impossible or contradictory disposition requirements.

Preserve AC26, including its no-scope-manifest case.

## 3. Contract-first corrective implementation

For each confirmed defect:

1. Establish the counterexample and independently specified expected outcome.
2. Make the smallest necessary behavioural-contract amendment.
3. Add a regression fixture demonstrating the defect.
4. Implement the correction.
5. Verify both failure and legitimate passing cases.

Maintain existing public API compatibility where practical and preserve the distinction between mechanical integrity, potential semantic impact and semantic verification.

Reuse existing architecture, dependencies, test utilities and CI.

Retain previously approved deferrals. Do not introduce protected-oracle infrastructure, comprehensive historical traversal, MCP or unrelated features.

## 4. Independent verification

Run the complete regression suite, governed-document validation and applicable real-Git acceptance scenarios.

Conduct fresh-context independent verification, recording the actual isolation level achieved.

Review every historical Codex thread on PR #12 against the current implementation and supporting regression evidence. Resolve threads only where the underlying finding has genuinely been addressed.

Request native Codex review against the final corrective head and verify that all required CI results and review receipts correspond to that exact commit.

The additional corrective-cycle authorisation is bounded. Escalate any remaining material defects rather than repeatedly extending the cycle, suppressing findings or weakening acceptance criteria.

## 5. Documentation and Ledgerkit handoff

Reconcile the behavioural contract, acceptance matrix, active context, changelog and PR description with the actual implementation.

Use concise, technical language. Remove redundant review narrative from normative contracts where it can instead reside in the changelog or evidence record. Preserve historical provenance.

Prepare or update the self-contained Ledgerkit PR B handoff covering:

* Pinned-library adoption.
* Correct PR and push invocation modes.
* Real-register validation.
* Actual consumer CI wiring.
* Positive and seeded-negative CI demonstrations.
* Independent verification.
* Proposed required merge-check configuration.

Do not execute the handoff.

## 6. Reporting and stop condition

Return a concise evidence-backed report identifying:

* Disposition of Findings A–E.
* Regression and acceptance-test results.
* AC47's actual end-to-end status.
* Final PR #12 head and CI results.
* Independent review outcome and isolation level.
* Codex review status and unresolved threads.
* Remaining limitations, deferrals and deviations.
* Ledgerkit handoff location.
* READY or NOT READY FOR MERGE recommendation.

Stop at an independently reviewed PR #12 awaiting owner merge approval. Do not merge PR #12, modify Ledgerkit, change repository settings, commence Stage 2.4 or mark Stage 2.3 Completed.

Prioritise executable correctness evidence over further planning or documentation volume.
