---
id: 011
title: Stage 2.3 final corrective amendment and implementation
status: original
date_received: 2026-12-13
source: user prompt, interactive session (Claude Code)
authorising: true
amends: [009, 010]
---

> **Provenance note.** The text below is the complete, verbatim prompt
> that authorised the final corrective amendment to
> `planning/phase-02-stage-2.3-implementation-plan.md` (PR #11), the
> merge of that planning PR once ready, and the commencement of Stage
> 2.3 Implementation PR A in Axiom Dev — explicitly not Implementation
> PR A's own merge, not Ledgerkit/Implementation PR B, not Stage 2.4/
> 2.4a/ShinyLab/Phase 3, and not marking any stage Completed. Preserved
> unmodified as historical source material, per `AGENTS.md` §2/§3 and
> this project's established convention (prompts 001–010) of keeping
> prompts with provenance, never reconstructed from memory. Harness-
> level wrapper content (system reminders, tool-call metadata,
> environment blocks) is excluded as it is not part of the assignment;
> the prompt text itself is unedited.

# Axiom Dev — Stage 2.3 final corrective amendment and implementation

## 1. Objective and authorisation

Proceed with Stage 2.3 — Deterministic Integrity and Drift — in accordance with the amended implementation plan and the independent implementation-readiness assessment of 13 December 2026 against PR #11, commit `1836245fd3f846058d3855c8b50c46013c73b216`.

The assessment rated the amended plan 8.5/10 for implementation readiness and recommended one final bounded corrective amendment, followed by contract-first implementation rather than further extensive planning.

This prompt constitutes repository-owner authorisation to:

- Adopt the proposed roadmap refinement, including Stage 2.4a and ShinyLab as the candidate Stage 2.6 consumer, retaining the latter's feasibility and approval qualifications.
- Make the final targeted corrections to the Stage 2.3 implementation plan.
- Accept the qualified historical-ID-reuse deferral specified below.
- Merge planning PR #11 once its final readiness conditions are satisfied.
- Commence Stage 2.3 Implementation PR A in Axiom Dev after the planning and contract-review gates have been satisfied.
- Conduct independent verification, native Codex review and bounded corrective implementation cycles.

This prompt does not authorise:

- Merging Implementation PR A without subsequent explicit owner approval.
- Modifying Ledgerkit or commencing Implementation PR B.
- Changing GitHub repository settings, credentials, rulesets or branch protections.
- Implementing Stage 2.4, Stage 2.4a, ShinyLab or Phase 3.
- Marking Stage 2.3 or Phase 2 Completed.

Follow the repository's `AGENTS.md`, lifecycle, ADR, documentation, verification and approval conventions throughout.

Preserve this prompt verbatim using the established prompt-recording convention.

## 2. Operating principles

The architecture is accepted. Do not reopen settled design decisions without demonstrating a material correctness problem.

The amended implementation plan already contains substantial detail and 36 acceptance criteria. Avoid another wholesale rewrite or indefinite planning-review exercise.

Prefer:

- Small executable counterexamples over lengthy theoretical discussion.
- Independently specified expected outcomes.
- Existing components and conventions over new infrastructure.
- Contract-first implementation.
- Deterministic tests over additional procedural instructions.
- Explicit limitations over unsupported assurance claims.
- Bounded corrective cycles.

Maintain the distinction between:

1. Mechanical knowledge integrity.
2. Detection of potential semantic impact.
3. Independent semantic verification.
4. Repository merge enforcement.
5. Protected independent acceptance authority.

Stage 2.3 addresses the first two and establishes the mechanical workflow supporting the third and fourth. Stage 2.4a addresses the fifth.

## 3. Reconcile the actual baseline

Inspect the current state of:

- `https://github.com/ctosullivan/axiom-dev`
- `https://github.com/ctosullivan/ledgerkit`

Confirm:

- PR #11's actual head, merge status and review-thread dispositions.
- Current `main` revisions.
- Latest-head CI and native Codex review status.
- Whether any of the findings below have already been corrected.
- The current state of issue #9.
- Existing repository rules and accessible enforcement settings.
- The actual Ledgerkit Axiom installation and compatibility-register baseline.

Read the relevant canonical documents:

- `AGENTS.md`
- `planning/CONTEXT.md`
- `planning/ROADMAP.md`
- `planning/phase-02-template.md`
- `planning/phase-02-stage-2.3-plan.md`
- `planning/phase-02-stage-2.3-implementation-plan.md`
- `planning/phase-02-knowledge-api-design.md`
- `planning/phase-02-adoption-design.md`
- `planning/phase-02-measurement-design.md`
- `planning/phase-02-stage-2.4a-protected-oracle-design.md`
- Relevant ADRs, contracts and existing source/test files.

Treat previous session summaries as orientation, not evidence.

If the repository has already progressed beyond the reviewed commit, reconcile against the actual current state and avoid duplicating completed work.

## 4. Final bounded planning corrections

Address the following five findings before commencing implementation.

### Finding 1 — Disposition bindings must survive history rewriting

The current plan binds acknowledgements to the most recent commit touching a dependency.

This avoids the original self-referential commit-SHA problem but creates a new defect: legitimate squash merges and rebases can change commit identity without changing reviewed dependency contents.

Native Codex review has identified this issue.

Reproduce it using a minimal temporary Git repository with real commits.

Replace last-touch-commit identity as the primary validity condition with a deterministic binding to the reviewed dependency state.

Prefer Git object identities or an equivalently small, deterministic representation of the relevant dependency transition.

The binding must accommodate:

- Ordinary modifications.
- File additions where applicable.
- Deletions.
- Renames.
- Ordinary merges.
- Squash merges.
- Rebases that preserve the reviewed dependency state.
- Subsequent relevant edits that invalidate an earlier disposition.
- Unrelated edits that do not invalidate an earlier disposition.
- Changes to the claim or dependency relationship that materially alter what was reviewed.

Retain commit identities where useful for provenance, but do not make disposition validity depend exclusively on commit identity.

Avoid introducing a general-purpose content-addressable storage system. Git already provides the necessary primitives.

Consider whether a disposition needs to bind the reviewed before/after dependency state, rather than only the resulting content, to prevent unintended reuse of an earlier acknowledgement for a different change.

Apply equivalent care to upstream compatibility-target acknowledgements, including repeated or reversed version changes.

Specify the intended reuse and staleness semantics explicitly.

Extend the relevant acceptance criteria using actual Git commits and an actual squash-merge operation.

### Finding 2 — Correct Git comparison and evaluation-revision semantics

The current plan compares the current PR base-branch SHA directly with the PR head SHA.

This can report base-branch-only changes as candidate deletions or modifications when the branches have diverged.

Reproduce the counterexample in a temporary Git repository.

For PR-specific change analysis, use the appropriate merge-base-to-candidate comparison:

```bash
git merge-base <base-branch-sha> <candidate-head-sha>
```

For pushes to `main`, evaluate the actual before/after revision transition.

Explicitly distinguish:

- PR branch changes.
- The exact candidate revision being evaluated.
- Any synthetic GitHub merge commit.
- The actual integrated state after merge.

Ensure that the register, dependency files, scope manifests, dispositions and other relevant artifacts are all read from the intended evaluation revision.

Do not pass a PR head SHA while silently evaluating files from a different checked-out tree.

Select a simple, internally consistent approach using explicit checkout revisions or revision-aware Git object reads.

Consider the implications of an advancing base branch and ensure the planned workflow does not imply that PR-only validation proves correctness of an untested integrated merge state.

Specify any necessary up-to-date-branch condition or post-merge validation requirement without changing repository settings under this authorisation.

Add acceptance fixtures for:

- Divergent base and feature branches.
- Base-only additions or modifications.
- Candidate additions, modifications and deletions.
- Consistent evaluation of register and disposition files.
- Invalid or unavailable revisions.
- Post-squash-merge validation.

### Finding 3 — Preserve obligations when claims or dependencies are removed

Evaluating only the register at `head` may allow a relevant dependency change to escape detection when the same change also removes or reassigns the corresponding dependency reference.

Similarly, deleting an entire claim may remove the information needed to establish its review obligation.

The consumer gate must identify material obligations using both the base and candidate knowledge states, or an equivalent deterministic mechanism.

Cover:

- Modification of a dependency that is simultaneously removed from a claim.
- Reassignment of an existing claim to a different dependency.
- Removal of an existing claim.
- Changes to a claim's stable identity.
- Legitimate supersession and retirement.
- Removal or replacement of material evidence references.

Do not automatically infer semantic invalidity from these changes.

Require an appropriately reviewed disposition, reconciliation or explicit retirement decision.

Preserve the original public `impacted()` API where possible. Additional consumer-gate logic may compose existing operations rather than changing their settled semantics unnecessarily.

Add seeded-fault tests demonstrating that removing a dependency or claim cannot silently eliminate an existing review obligation.

### Finding 4 — Unresolved local references must have explicit enforcement semantics

The existing amended plan provides unconditional checks for malformed records, duplicate IDs, required source revisions and dangling relationships.

It remains insufficiently explicit about whether genuinely unresolved local implementation, test and evidence references cause the consumer gate to fail when no relevant source change is otherwise detected.

Define and enforce the following distinction:

| Condition | Required treatment |
|---|---|
| Valid structured local reference | Accept |
| Valid deterministically normalised historical reference | Accept |
| Genuinely malformed or unresolved required local reference | Mechanical integrity failure |
| External or narrative evidence | Exclude from inappropriate local-path validation |
| Legitimate removal or rename of a dependency | Detect impact and require reconciliation |
| Legitimately absent reference under the native schema | Accept |
| Historical evidence pinned to an earlier valid revision | Validate against the appropriate revision, not automatically against current HEAD |

Ensure the whole-register mechanical checks run independently of whether `impacted()` returns any findings.

Do not treat an empty impact list as proof of a valid register.

Retain the actual 49-entry Ledgerkit inventory and the bounded reference-normalisation design established in the amended plan.

Add tests demonstrating that an unrelated change cannot pass while a required local reference is genuinely broken.

### Finding 5 — Acceptance, contract and documentation consistency

Reconcile the acceptance criteria, traceability matrix and delivery sequence.

Specifically:

- Include AC34–AC36 and all newly added criteria in the appropriate implementation PR obligations.
- Correct stale acceptance-criterion counts and references in the PR description.
- Ensure each material requirement is mapped to a falsifiable acceptance test or an explicitly accepted limitation.
- Clarify the contract-first sequence.
- Ensure behavioural contracts and independent expected outcomes are specified and reviewed before the corresponding production behaviour is implemented.
- Preserve existing public API compatibility except for explicitly documented and accepted correctness fixes.
- Update active context and roadmap documentation to reflect the actual authorisation and implementation status.

Keep these changes targeted.

## 5. Accepted scope decisions and deferrals

The owner accepts the following scope boundary for Stage 2.3.

### Implement now

- Current-register duplicate-ID detection.
- Whole-register malformed-record detection.
- Required source-revision validation.
- Dangling and non-reciprocal relationship detection.
- Explicit related-reference validation.
- Resolvable local source and evidence references.
- `related()` and `impacted()`.
- Detection of material removed or reassigned claims and dependencies within the relevant comparison.
- Deterministic disposition and waiver enforcement.
- Regression-tested correction of issue #9.
- Reusable consumer-validation capability.
- Synthetic contract tests.
- Subsequent Ledgerkit integration through PR B.

### Defer

- Comprehensive Git-history traversal to detect historical ID reuse across disconnected revisions.
- Mechanically protected knowledge history against a deliberately adversarial implementing agent.
- Protected independent oracle repositories and execution infrastructure.
- Generalised schema frameworks not needed for the current native-register use case.
- Function-level dependency analysis, AST graphs and transitive dependency graphs.
- Automatic semantic verdicts or knowledge reconciliation.
- MCP integration.
- Ledgerkit EC-022 implementation.
- ShinyLab development.

Record the historical-ID-reuse deferral explicitly, including the distinction between detecting material identity changes within the current comparison and proving that an ID has never been reused anywhere in history.

Do not silently weaken the existing stable-identity requirements.

The protected-oracle standard remains Stage 2.4a scope.

## 6. Final planning acceptance and PR #11 merge

After making the bounded corrections:

1. Reproduce the material Git counterexamples using disposable repositories.
2. Confirm the amended contract addresses each counterexample.
3. Update the relevant acceptance criteria and traceability.
4. Conduct an independent fresh-context review of the corrections.
5. Record the actual isolation level achieved.
6. Run the existing deterministic CI and governed-documentation validation.
7. Request native Codex review against the final planning PR head.
8. Inspect actual inline review threads and their dispositions.
9. Confirm the review and CI evidence are bound to the final commit.

Use bounded corrective cycles consistent with the repository's existing methodology.

Do not repeatedly rewrite the complete plan in response to isolated implementation-level questions.

If a material design issue remains unresolved, stop and escalate it with a concrete counterexample and proposed options.

If the plan is implementation-ready, CI passes, material review findings are resolved and the applicable governance requirements are satisfied, merge PR #11 under the explicit authorisation granted by this prompt.

Verify the actual merge commit and reconcile repository status before proceeding.

## 7. Stage 2.3 Implementation PR A — Axiom Dev

Create a new implementation branch from the reconciled, merged planning baseline.

Do not continue implementation on the planning PR branch.

### Workstream A — Contracts and independent acceptance fixtures

Prepare the governed behavioural contract covering:

- Register-wide mechanical integrity.
- Reference normalisation and resolution.
- Stable identity and relationship integrity.
- Change-record construction.
- Impact-detection semantics.
- Disposition and waiver validation.
- Git revision and content-state binding.
- Base/head knowledge-state comparison.
- Consumer CLI behaviour and exit codes.

Specify positive, negative and boundary fixtures independently of the production implementation.

Establish an independent review point before implementing the corresponding production behaviour.

Use real Git repositories and actual commit operations wherever revision semantics are under test.

Reuse the existing test-support utilities rather than introducing a parallel fixture framework.

Do not derive expected results from the production code being tested.

### Workstream B — Integrity primitives and issue #9

Implement the narrowly scoped integrity capabilities identified in the amended plan.

Reuse `RegisterIndex` and existing loader diagnostics wherever possible.

Implement:

- Whole-register malformed-record checks.
- Duplicate-ID diagnostics.
- Required source-revision checks.
- Bidirectional supersession integrity.
- Explicit related-reference validation.
- Deterministic local-reference normalisation and resolution.
- Current-comparison identity and dependency integrity.

Correct issue #9 by ensuring detected scope-manifest conflicts receive the required precedence over missing reviewer metadata.

Demonstrate the corrected behaviour through regression tests.

Run the existing native-adapter tests before and after the change.

Preserve existing behaviour except for the explicitly specified correctness fixes.

### Workstream C — Knowledge API operations

Implement:

```python
related(repo_root, claim_id, task_id=None)
impacted(repo_root, changes, task_id=None)
```

Follow the accepted knowledge API design and the corrected reference-handling contract.

Requirements include:

- Explicit relationships only.
- Deterministic output.
- Actionable error and diagnostic reporting.
- Conservative file-level dependency matching.
- Correct modified, deleted, renamed and added change handling.
- Correct upstream-version handling.
- No automatic semantic status reassignment.
- No automatic modification of native knowledge records.

Preserve the existing event-logging conventions and public API compatibility.

Document the distinction between reporting an existing claim's status and issuing a new semantic verdict.

### Workstream D — Deterministic drift enforcement

Implement the reusable consumer-validation mechanism established in the amended plan.

Use the existing thin CLI and library architecture.

Provide the documented consumer command:

```bash
axiom-knowledge check-drift --base <sha> --head <sha>
```

Ensure the command:

- Resolves and validates the comparison revisions.
- Evaluates consistent repository states.
- Constructs deterministic change records.
- Executes all unconditional mechanical-integrity checks.
- Detects relevant changes against both prior and candidate knowledge states.
- Identifies unresolved review obligations.
- Validates disposition and waiver records against the accepted binding contract.
- Produces actionable machine-readable diagnostics.
- Returns the documented exit codes.
- Fails closed when required inputs or validation steps are unavailable.
- Never modifies authoritative knowledge records.

The gate must not report success merely because malformed records or removed dependencies disappear from an index.

The presence of a reviewer identity in a sidecar does not mechanically establish genuine reviewer independence. Preserve this limitation explicitly.

Do not claim protected-oracle enforcement.

### Workstream E — Documentation and compatibility

Update the appropriate governed contracts, schemas, API documentation, usage documentation and context records.

Maintain the established lightweight architecture and dependency budget.

Ensure the eventual Ledgerkit integration can use the new library through its existing pinned installation and launcher conventions.

Do not modify Ledgerkit under this authorisation.

Keep the existing Axiom Dev CI architecture unless a concrete test-execution deficiency demonstrates that a change is necessary.

## 8. Implementation verification requirements

Run the full existing deterministic test suite and all new acceptance tests.

At minimum, demonstrate:

| Scenario | Expected result |
|---|---|
| Valid register and unrelated change | Pass |
| Duplicate IDs | Fail |
| Malformed register file | Fail |
| Missing required source revision | Fail |
| Dangling or non-reciprocal relationship | Fail |
| Dangling explicit related reference | Fail |
| Broken required local reference | Fail |
| Valid historical reference format | Pass |
| Relevant source change without disposition | Fail |
| Relevant source change with valid disposition | Pass |
| Further relevant change after disposition | Fail unless appropriately re-reviewed |
| Unrelated later commit | Existing applicable disposition remains valid |
| Legitimately reviewed squash merge | Pass |
| Rebase preserving the reviewed dependency state | Pass |
| Divergent PR base | Correct candidate-change attribution |
| Dependency removed while its source changes | Review obligation retained |
| Existing claim deleted or reassigned | Explicit review obligation |
| Upstream version changed without required review | Fail |
| Valid narrow waiver | Pass with visible waiver evidence |
| Malformed waiver or disposition | Fail |
| Missing comparison revision | Fail |
| Issue #9 regression fixture | Correct CONTESTED outcome |
| Existing API and tests | No unintended regression |

The amended plan remains the canonical complete acceptance matrix. This table identifies particularly important end-to-end scenarios, not a replacement or reduction of its requirements.

Where practical, include mutation or seeded-fault demonstrations showing that a deliberately defective implementation fails the relevant test.

Do not alter expected results merely to make a failing implementation pass.

If a contract or expected outcome genuinely requires amendment, record the reason, independently review the change and preserve the original decision history.

## 9. Independent implementation review and corrective cycles

Conduct independent verification from a fresh context.

Provide the reviewer with:

- The accepted plan and contracts.
- Actual implementation diff.
- Relevant baseline source.
- Acceptance fixtures and expected outcomes.
- Test execution evidence.
- Known limitations and deferrals.

Require the reviewer to inspect implementation behaviour directly rather than relying on the implementing session's account.

The review must specifically assess:

- Fail-closed behaviour.
- Git revision consistency.
- Disposition validity and staleness.
- Behaviour following squash merges and rebases.
- Preservation of prior dependency obligations.
- Whole-register integrity enforcement.
- Compatibility with the real Ledgerkit reference formats.
- Existing API regressions.
- Absence of automatic semantic verdicts.
- Separation from Stage 2.4a infrastructure.
- Unnecessary complexity.

Record the actual isolation level achieved.

Open Implementation PR A and request native Codex review.

Run all required CI checks.

Address substantive findings through bounded corrective cycles, following the repository's existing rules. Do not exceed the permitted corrective-cycle budget without explicit escalation.

After the final correction:

- Confirm all required tests pass.
- Confirm the final CI results correspond to the actual PR head.
- Confirm native Codex reviewed the final head.
- Inspect all unresolved review threads directly.
- Record every material finding and its disposition.
- Confirm that acceptance tests have not been weakened without independently reviewed justification.

Do not claim that synthetic fixture acceptance constitutes completed real Ledgerkit integration.

## 10. Prepare the Ledgerkit implementation handoff

Prepare a concise, self-contained Implementation PR B handoff for a subsequent Ledgerkit orchestrator.

The handoff must specify:

- The Axiom Dev implementation revision to adopt, subject to PR A's eventual merge.
- Vendored-library and provenance-pin updates.
- Any launcher changes actually required.
- Actual consumer CI configuration.
- Git checkout and revision-comparison requirements.
- Real-register baseline validation.
- Reference-normalisation compatibility.
- Representative real-data impact scenarios.
- Seeded-fault demonstrations on disposable branches.
- Consumer-side regression tests.
- Documentation updates.
- Independent verification.
- Required owner approvals.

Specify the proposed owner action for configuring Ledgerkit's `register-drift` result as a required merge check once the integration has been demonstrated.

Recommend an appropriate independent review requirement for knowledge dispositions, while acknowledging that ordinary branch protection does not itself provide Stage 2.4a protected-oracle guarantees.

Do not execute this handoff or change Ledgerkit repository settings.

## 11. Final reporting and stop condition

Return a concise Stage 2.3 PR A implementation-readiness report containing:

- PR #11's final reviewed head and actual merge commit.
- Disposition of the five final planning findings.
- Any accepted contract changes and their rationale.
- Implementation PR A URL and exact head commit.
- Summary of implemented capabilities.
- Acceptance-criteria results, distinguishing behavioural and process criteria.
- Existing regression-test results.
- Git counterexample and seeded-fault results.
- Independent verification outcome and actual isolation level.
- Final CI and native Codex review status.
- Remaining unresolved findings, limitations and deferrals.
- Any deviations from this authorising prompt.
- The Ledgerkit PR B handoff location.
- Required owner decisions.
- A clear READY FOR MERGE or NOT READY FOR MERGE recommendation for Implementation PR A.

Record durable evidence in the appropriate repository locations rather than relying exclusively on the final chat response.

Keep Stage 2.3 **In progress**.

**Stop with Implementation PR A independently reviewed and ready for an owner merge decision. Do not merge Implementation PR A, modify Ledgerkit, commence PR B, configure branch protection or mark Stage 2.3 Completed without subsequent explicit owner authorisation.**
