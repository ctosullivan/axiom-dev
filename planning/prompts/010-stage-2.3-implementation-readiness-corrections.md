---
id: 010
title: Stage 2.3 implementation-readiness corrections
status: original
date_received: 2026-12-13
source: user prompt, interactive session (Claude Code)
authorising: true
amends: [009]
---

> **Provenance note.** The text below is the complete, verbatim prompt
> that authorised amending the Stage 2.3 implementation-ready plan
> (`planning/phase-02-stage-2.3-implementation-plan.md`) to resolve
> five outstanding implementation-readiness findings (A–E), against
> PR #11, commit `531b3185ff`. Preserved unmodified as historical
> source material, per `AGENTS.md` §2/§3 and this project's
> established convention (prompts 001–009) of keeping prompts with
> provenance, never reconstructed from memory. Harness-level wrapper
> content (system reminders, tool-call metadata, environment blocks)
> is excluded as it is not part of the assignment; the prompt text
> itself is unedited.

# Axiom Dev — Stage 2.3 implementation-readiness corrections

## 1. Objective and authorisation

Amend the existing Stage 2.3 implementation-ready plan to resolve the outstanding findings from an independent implementation-readiness assessment conducted on 13 December 2026 against PR #11, commit `531b3185ff`.

The objective is to produce a proportionate, internally consistent, independently reviewed plan that can be authorised for BUILD without further material design work.

This is a **planning and documentation task only**.

Do not:

- Commence Stage 2.3 implementation.
- Modify Ledgerkit.
- Implement Stage 2.4 or Stage 2.4a.
- Change GitHub settings, credentials, rulesets or branch protections.
- Merge PR #11.
- Mark any additional stage Completed.
- Reopen settled architectural decisions without demonstrating a material defect.

Follow `AGENTS.md`, the applicable development lifecycle, independent-review requirements and evidence conventions throughout.

## 2. Reconcile the actual repository baseline

Before making amendments, inspect the current state of both repositories:

- `https://github.com/ctosullivan/axiom-dev`
- `https://github.com/ctosullivan/ledgerkit`

Confirm the current PR #11 head, review dispositions, CI results and branch status.

Read the following Axiom Dev documents and relevant source files:

- `planning/CONTEXT.md`
- `planning/ROADMAP.md`
- `planning/phase-02-template.md`
- `planning/phase-02-stage-2.3-plan.md`
- `planning/phase-02-stage-2.3-implementation-plan.md`
- `planning/phase-02-knowledge-api-design.md`
- `planning/phase-02-adoption-design.md`
- `planning/phase-02-measurement-design.md`
- `planning/phase-02-stage-2.4a-protected-oracle-design.md`
- `src/axiom_knowledge/`
- Existing knowledge API tests and deterministic CI configuration.

Inspect Ledgerkit's actual compatibility register, schema, pinned Axiom installation, launcher, CI workflows and accessible enforcement settings.

Do not assume that previous session summaries or this prompt accurately describe the latest repository state. Reconcile discrepancies against direct evidence.

Preserve this authorising prompt verbatim using the repository's established prompt-recording convention.

## 3. Correct the outstanding implementation-readiness findings

### Finding A — Incomplete source-drift enforcement

The current implementation plan adequately specifies much of the `impacted()` detection mechanism but does not fully establish how an unresolved impact becomes a deterministic CI failure.

Define the minimum viable end-to-end enforcement contract covering:

- How the CI caller establishes the relevant Git base and head revisions.
- How Git-derived change records are constructed and passed to `impacted()`.
- How upstream compatibility-target changes are detected.
- How impacted claims are identified.
- How required review, acknowledgement or reconciliation is recorded.
- How an acknowledgement is bound to the relevant claim and source revision so that stale acknowledgements cannot silently satisfy later changes.
- How narrowly scoped, explicitly authorised waivers are represented.
- How the gate handles missing or invalid comparison revisions without silently reporting no impact.

Use existing evidence and review conventions wherever practical. Avoid introducing a separate document-management system.

At minimum, specify executable acceptance tests for:

| Condition | Required outcome |
|---|---|
| Unrelated source change | Pass |
| Relevant source change without required disposition | Fail |
| Relevant source change with valid reviewed disposition | Pass |
| Relevant source change with stale disposition | Fail |
| Upstream revision bump without required re-review | Fail |
| Explicitly authorised, applicable waiver | Pass with visible waiver |
| Malformed disposition or invalid comparison input | Fail |

Maintain the distinction between mechanical enforcement and semantic correctness.

The gate must not determine that a claim is semantically true or false, promote a claim to VERIFIED, or automatically rewrite the knowledge register.

### Finding B — Compatibility with Ledgerkit's real register

The existing knowledge API design specifies structured source references such as `path:symbol` and `path::Class::method`.

However, direct inspection of Ledgerkit has identified historical entries using additional conventions, including:

- Bare file paths.
- File paths followed by parenthetical descriptions.
- Qualified references with explanatory annotations.
- Narrative evidence containing commands, URLs and references to multiple files.
- Upstream version pins that are not Ledgerkit Git revisions.

Examples were observed in:

- `LK-DIV-INCLUDE-002.yaml`
- `LK-COMPAT-INCLUDE-001.yaml`
- `LK-COMPAT-QUERY-DEPTH-001.yaml`
- `LK-UNSUP-AUTOPOSTING-001.yaml`

Perform a read-only inventory of the complete current Ledgerkit compatibility register, excluding illustrative examples that are not live entries.

Classify the actual reference formats and identify which are:

1. Already supported by the existing design.
2. Unambiguously resolvable through small deterministic normalisation rules.
3. Ambiguous or genuinely malformed.
4. External or narrative evidence not suitable for local Git-path validation.
5. Legitimately absent under the native schema.

Document a proportionate handling strategy.

Prefer preserving original native records and normalising only demonstrably unambiguous references. Do not introduce speculative parsing heuristics that could silently produce incorrect dependency mappings.

Do not weaken the gate merely to make the current register pass.

If actual record corrections are necessary, specify them as bounded, independently reviewed Ledgerkit integration work, preserving historical evidence and semantic meaning.

Add representative real-shaped synthetic fixtures and explicit acceptance criteria for the supported formats and failure cases.

Establish a clean baseline assessment before introducing seeded faults.

### Finding C — Incomplete mechanical-integrity acceptance coverage

Reconcile the implementation-ready plan against:

- The Stage 2.3 requirements-level predecessor.
- The Phase 2 template's Stage 2.3 requirements.
- The active roadmap.
- The accepted knowledge API design.
- Relevant ADRs and governance requirements.

Produce a concise requirements-to-acceptance traceability matrix covering, at minimum:

- Schema completeness and field validity.
- Malformed records already identified by the native adapter.
- Duplicate IDs.
- Stable identity and prohibited silent ID reuse.
- Dangling and non-reciprocal relationships in both directions.
- Explicit related-claim references.
- Resolvable local source and evidence references.
- Required source-revision information.
- Relevant change-to-claim impact.
- Required impact disposition and waiver handling.
- Issue #9's precedence correction.
- Existing API compatibility.
- Consumer-side CI integration.

For each requirement, identify whether it is:

- Already mechanically enforced, with evidence.
- To be implemented in Stage 2.3, with named acceptance criteria.
- Subject to independent semantic review rather than mechanical enforcement.
- Explicitly proposed for deferral, with rationale, consequences and required owner approval.

Do not silently narrow previously accepted requirements.

Where a requirement belongs to the future generic Axiom schema rather than Ledgerkit's native adapter, distinguish those scopes explicitly.

In particular, address whether historical ID reuse requires Git-history comparison, a base/head comparison, or another minimal mechanism. Select the smallest adequate approach and document its limitations.

Extend the existing acceptance criteria where required, preserving their numbering and historical review provenance where practical.

### Finding D — Distinguish synthetic tests, consumer validation and enforcement

Clarify the distinction between:

1. **Synthetic contract tests:** establish that the integrity and drift mechanisms correctly accept valid fixtures and reject invalid fixtures.
2. **Consumer validation:** execute the actual integrity and drift gate against the consuming repository.
3. **Pipeline enforcement:** demonstrate that a violation causes the consumer workflow to fail.
4. **Merge enforcement:** independently establish whether the relevant workflow result is required by repository settings.
5. **Protected-oracle enforcement:** prevent an implementation agent from unilaterally changing its acceptance authority, which remains Stage 2.4a scope.

Specify the minimum reusable command or library interface required for consumer validation.

Ensure that the delivery plan covers the complete consumer integration surface, including:

- The existing thin CLI and launcher, where applicable.
- Vendored or pinned Axiom library updates.
- Required development dependencies.
- Git checkout depth and revision availability.
- CI invocation and exit semantics.
- Actionable diagnostic output.
- The existing Ledgerkit test matrix and supported Python versions.
- Relevant usage documentation.

Avoid adding a new runtime dependency to Ledgerkit unless demonstrated necessary.

Review whether the existing Axiom Dev unit-test workflow already provides sufficient synthetic test execution before introducing another CI job. Prefer the simplest arrangement that provides independently demonstrable enforcement.

Retain seeded-fault demonstrations in disposable branches or isolated test repositories. Never introduce intentional faults into either repository's real `main`.

Inspect accessible Ledgerkit enforcement settings. The previous assessment found no repository rulesets and could not read the legacy branch-protection endpoint due to insufficient permissions.

Do not infer from this that branch protection is absent, or claim that an executing CI workflow constitutes a required merge check.

If additional GitHub configuration is required, specify the exact proposed owner action and acceptance evidence. Do not perform that configuration under this authorisation.

### Finding E — Documentation consistency

Correct stale or contradictory status references in active planning documents.

The previous assessment identified:

- The Phase 2 detailed roadmap heading still saying Planned.
- The Phase 2 template describing Phase 2 as Planned.
- The template's minimum-reading path still directing agents to Stage 2.2 as the current implementation plan.

Reconcile these and any equivalent current-status discrepancies discovered through direct inspection.

Preserve historical plans, archived evidence and owner-approved qualifications. Do not rewrite historical documents to imply that later decisions were known earlier.

## 4. Preserve the architecture and complexity budget

Retain the following architectural constraints:

- Markdown, YAML and Git remain the canonical knowledge store.
- The knowledge API remains small, local, deterministic and read-only.
- The four-operation boundary remains `get`, `find`, `related` and `impacted`.
- CI validation remains separate from semantic judgement.
- Ledgerkit's native register remains authoritative.
- No graph database, vector database, hosted knowledge service or autonomous knowledge reconciliation.
- No MCP dependency.
- No protected-oracle infrastructure in Stage 2.3.
- No EC-022 implementation in Stage 2.3.
- No claims of demonstrated development-effectiveness improvement before the relevant evidence exists.

Retain the two-PR delivery sequence:

**Implementation PR A — Axiom Dev**

Implement reusable integrity and drift capabilities, issue #9's regression-tested correction, independently reviewed contracts and synthetic acceptance tests.

**Implementation PR B — Ledgerkit**

Adopt the approved pinned revision, resolve any explicitly identified native-register integration requirements, demonstrate actual consumer-side integrity and drift validation, and independently verify the resulting CI behaviour.

The eventual Stage 2.3 closeout remains subject to independent acceptance and explicit owner approval.

Stage 2.4 remains the real development lifecycle demonstration.

Proposed Stage 2.4a remains the separate protected-independent-oracle increment.

Do not make either later stage a prerequisite for Stage 2.3.

## 5. Contract and acceptance readiness

Ensure the amended implementation plan specifies:

- Concrete files and functions.
- Input and output contracts.
- Deterministic algorithms.
- Fixture construction.
- Expected positive, negative and boundary outcomes.
- Error and exit-code behaviour.
- Required evidence.
- Delivery dependencies.
- Independent review and acceptance responsibilities.
- Explicit stop conditions.

Reconcile the timing of contract preparation with the repository's governance requirements.

Where independent acceptance contracts must precede implementation, ensure the delivery sequence explicitly enforces that ordering.

An acceptance criterion must be capable of failing when its associated requirement is not satisfied.

Do not treat implementation-generated expected results as independent verification.

## 6. Independent review and corrective cycles

Conduct an independent fresh-context review of the amended plan.

Provide the reviewer with the actual planning documents, relevant source code, Ledgerkit baseline evidence and applicable governance requirements.

The reviewer must independently assess:

- Whether Findings A–E have been resolved.
- Whether all material roadmap requirements are covered or explicitly deferred.
- Whether the proposed gate could report success while a required verification obligation remains unresolved.
- Whether valid historical Ledgerkit records would be incorrectly rejected.
- Whether the acceptance criteria can distinguish correct from defective implementations.
- Whether Stage 2.3 remains proportionate and separate from Stage 2.4a.
- Whether the two-PR delivery sequence is executable.
- Whether the plan complies with Axiom's governance requirements.

Record the actual isolation level achieved. Do not describe a same-session subagent as mechanically isolated.

Address substantive findings using bounded corrective cycles consistent with the existing repository methodology.

Update the existing PR #11 rather than creating a competing planning PR, provided its current state makes that appropriate.

Run the existing deterministic CI and governed-documentation validation.

Request native Codex review against the updated PR head.

Verify that the final review receipt and CI results correspond to the exact final commit under assessment. Inspect unresolved review findings directly rather than relying solely on a summary comment.

Do not undertake indefinite review cycles. Escalate unresolved material disagreements or remaining defects to the owner with supporting evidence.

## 7. Required deliverables

The amended PR should contain:

1. A corrected Stage 2.3 implementation-ready plan.
2. A documented real-register compatibility inventory.
3. Requirements-to-acceptance traceability.
4. Explicit deterministic integrity and drift-enforcement contracts or their governance-compliant pre-BUILD preparation sequence.
5. Updated acceptance criteria.
6. Reconciled active roadmap and context documentation.
7. Preserved authorising prompt.
8. Independent review evidence and finding dispositions.
9. Updated changelog and PR description as appropriate.

Keep supplementary documents to a minimum. Incorporate concise supporting material into existing canonical documents where doing so improves readability and avoids duplication.

## 8. Final report and stop condition

Return a concise implementation-readiness assessment containing:

- Current PR URL and exact head commit.
- Findings A–E and their dispositions.
- Remaining limitations and proposed deferrals.
- Summary of the amended implementation scope.
- Confirmation of the real Ledgerkit baseline inspected.
- Independent review results and actual isolation level.
- Final CI and Codex review status.
- Any required owner actions.
- Explicit READY or NOT READY recommendation for Stage 2.3 BUILD.

Disclose any deviations from this prompt or the established Axiom methodology.

Do not claim implementation readiness if material acceptance, enforcement or integration requirements remain unresolved.

**Stop after planning corrections, verification and review. Leave PR #11 unmerged. Do not commence BUILD or modify Ledgerkit. Await explicit owner decisions regarding the planning PR, roadmap adoption and Stage 2.3 implementation authorisation.**
