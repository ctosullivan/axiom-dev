---
id: 009
title: Repository Reconciliation, Roadmap Refinement and Stage 2.3 Planning
status: original
date_received: 2026-12-13
source: user prompt, interactive session (Claude Code)
authorising: true
amends: []
---

> **Provenance note.** The text below is the complete, verbatim prompt
> that authorised this round's repository reconciliation, the proposed
> protected-oracle roadmap refinement (including the candidate Stage
> 2.4a increment and the proposed ShinyLab Stage 2.6 adoption), and
> preparation (not implementation) of an implementation-ready Stage 2.3
> plan. Preserved unmodified as historical source material, per
> `AGENTS.md` §2/§3 and this project's established convention (prompts
> 001–008) of keeping prompts with provenance, never reconstructed from
> memory. Harness-level wrapper content (system reminders, tool-call
> metadata, environment blocks) is excluded as it is not part of the
> assignment; the prompt text itself is unedited. This is the first
> prompt in this series numbered in the `planning/prompts/` convention
> since prompt 008 (Phase 1); Phase 2 prompts were not previously
> preserved here — their provenance has lived only in PR descriptions,
> `CONTEXT.md` and plan-document section citations to date. This
> prompt resumes that convention rather than treating its lapse as a
> precedent to continue.

Axiom Dev — Repository Reconciliation, Roadmap Refinement and Stage 2.3 Planning

1. Role and objective

Act as the development orchestrator for Axiom Dev.

Repository: https://github.com/ctosullivan/axiom-dev

Your objective is to reconcile the current repository position, refine the development roadmap to accommodate a stronger protected oracle architecture, and prepare an independently reviewed, implementation-ready plan for the next development stage.

Follow Axiom Dev's existing development methodology:

UNDERSTAND → SPECIFY → ASSESS IMPACT → BUILD → VERIFY → RECONCILE

For this exercise, BUILD refers only to authorised planning and documentation changes. Do not commence implementation of the proposed functionality.

The desired outcome is a single, reviewable planning PR that the repository owner can assess and approve before substantive development begins.

2. Strategic context

Axiom Dev is intended to establish the simplest practical methodology for knowledge-driven, independently verified agentic software development.

Its purpose is not to build a comprehensive agent orchestration platform, hosted knowledge service or general-purpose CI product.

Ledgerkit remains the initial substantive consumer of Axiom Dev.

A second proposed consumer, provisionally named ShinyLab, is being considered. ShinyLab will be a headless Pokémon FireRed and LeafGreen emulator automation and experimentation platform running on Raspberry Pi ARM64 hardware.

ShinyLab is expected to reuse existing open-source projects, including:

* PokéBot Gen3 for established shiny-hunting capabilities.
* Agent Indigo for autonomous gameplay and progression where necessary.
* Pokémon Suite for potential reuse of predictive RNG and gameplay functionality.
* mGBA for deterministic emulator execution.
* PokéFinder as an independent mathematical RNG reference.
* Claude Code for development, experimentation and occasional operational supervision.
* GitHub Actions for independent deterministic verification.
* Codex for independent PR review.

ShinyLab presents a materially different assurance problem from Ledgerkit because its behaviour can be evaluated through executable simulation, controlled initial states, deterministic input sequences and independently observed game-state transitions.

It is therefore a promising candidate for Axiom Dev's Stage 2.6 independent adoption exercise.

However, the ShinyLab planning process has identified a gap in Axiom's existing assurance model:

An implementing agent must not have unilateral technical authority to modify the contracts, fixtures, expected results, oracle implementation or CI enforcement mechanism used to determine whether its own implementation is acceptable.

Procedural instructions alone do not establish this independence.

The existing Axiom methodology should be strengthened proportionately to address this requirement before extracting the reusable consumer template.

3. Authorisation and boundaries

You are authorised to:

* Inspect the current repositories and relevant historical evidence.
* Reconcile inaccurate or outdated project status documentation.
* Prepare proposed roadmap refinements.
* Develop an implementation-ready Stage 2.3 plan.
* Draft future protected-oracle requirements and acceptance criteria.
* Conduct narrowly scoped technical research supporting those plans.
* Create a feature branch.
* Commit authorised planning and documentation changes.
* Create a GitHub pull request.
* Run deterministic documentation and repository checks.
* Request independent Codex PR review.
* Address justified review findings within the existing bounded correction policy.

You are not authorised to:

* Implement Stage 2.3 functionality.
* Implement the protected oracle infrastructure.
* Commence ShinyLab development.
* Modify Ledgerkit's production behaviour.
* Modify accepted behavioural contracts without separate authorisation.
* Change repository governance files where existing rules require separate owner approval.
* Change GitHub branch protection, rulesets, credentials or repository access permissions.
* Merge any pull request.
* Mark an outstanding development stage completed.
* Rewrite repository history.
* Silently weaken previously accepted requirements.

Where an amendment to AGENTS.md, CLAUDE.md or other protected governance is warranted, prepare the proposed amendment for review rather than applying it without the required approval.

Existing Axiom governance remains authoritative.

4. Workstream A — Understand and reconcile the repository

Begin by inspecting the actual current state.

Read the minimum relevant authoritative documents, including:

* AGENTS.md
* CLAUDE.md
* README.md
* CONTRIBUTING.md
* planning/CONTEXT.md
* planning/ROADMAP.md
* planning/phase-02-template.md
* planning/phase-02-stage-2.3-plan.md
* planning/phase-02-knowledge-api-design.md
* planning/phase-02-adoption-design.md
* planning/phase-02-measurement-design.md
* docs/ci-enforcement-setup.md
* Relevant contracts, ADRs, archives and evidence records.

Inspect the current local worktree, default branch, remote branches, recent commits, relevant pull requests and outstanding issues.

Do not assume that historical context documents accurately reflect GitHub's present state.

Known reconciliation items

Previous inspection established the following:

1. Stage 2.1 was completed.
2. Stage 2.2 was completed by owner decision on 30 November 2026, subject to recorded qualifications.
3. PR #10, covering Stage 2.2 closeout, was subsequently observed as merged.
4. planning/CONTEXT.md continued to describe PR #10 as awaiting merge.
5. Issue #9, involving the precedence of CONTESTED and UNCERTAIN classifications in native_adapter.translate(), was observed as open.
6. Stage 2.3 had a prepared requirements-level plan but had not been authorised for implementation.
7. The get() and find() knowledge API operations had been implemented.
8. The related() and impacted() operations, stronger native-register integrity checks and reusable template remained outstanding.
9. Strict fresh-session isolation had not been demonstrated during Stage 2.2.
10. Improved development effectiveness remained unproven.

Treat these as historical observations requiring verification, not unquestionable current facts.

Reconciliation requirements

Establish and document:

* Actual merged and unmerged PR status.
* Current implementation baseline.
* Current roadmap position.
* Outstanding defects and qualifications.
* Current status of required CI checks.
* The next authorised development action.
* Any inconsistencies between the README, roadmap, context, archive and actual repository state.

Where repository settings cannot be inspected, explicitly record that limitation.

Do not infer that a green workflow establishes mechanically enforced branch protection.

Preserve historical evidence and archives. Correct current documentation without rewriting historical decisions.

5. Workstream B — Refine the Axiom Dev roadmap

Preserve the existing evidence-first development philosophy.

Subject to findings during reconciliation, propose the following sequencing.

Stage 2.1 — Independent Ledgerkit behavioural oracle

Retain the existing completed status and historical evidence.

Stage 2.2 — Minimal comparative knowledge

Retain the existing completed status, including all owner-approved qualifications.

Stage 2.3 — Deterministic integrity and drift

Complete the existing planned capabilities:

* Native-register identity and reference integrity.
* related() and impacted() operations.
* Source and evidence integrity.
* Deterministic change-impact reporting.
* Required mechanical validation.
* Regression-tested resolution of issue #9.
* Verification against Ledgerkit's actual native register.

Do not substantially expand this stage into protected-oracle infrastructure.

Stage 2.4 — Complete Ledgerkit lifecycle dogfooding

Retain the substantive Ledgerkit/hledger vertical slice.

Demonstrate:

* Retrieval and reuse of verified semantic knowledge.
* Implementation against an independently established contract.
* Comparative behavioural verification.
* Meaningful subsequent source changes.
* Appropriate knowledge-impact detection.
* Evidence-backed reconciliation.
* Reuse by a genuinely new agent session where technically demonstrable.

Retain the previously specified relevant, unrelated and same-file-but-semantically-unrelated change scenarios.

Measure actual usefulness, overhead, defects caught and missed, false positives, false negatives and maintenance effort.

Do not claim causal superiority from ordinary dogfooding.

Proposed Stage 2.4a — Protected independent oracle standard

Introduce a narrowly scoped development increment between Ledgerkit dogfooding and reusable template extraction.

The purpose is to establish a practical, reusable technical trust boundary between implementing agents and authoritative verification.

This numbering is illustrative. Select an appropriate roadmap structure consistent with existing conventions.

The increment should establish:

* Independent control of accepted behavioural contracts.
* Protected golden fixtures and expected results.
* Separate implementation and oracle authorities.
* Isolated execution of candidate code.
* Independently controlled authoritative verification results.
* Exact candidate and oracle revision binding.
* Fail-closed acceptance behaviour.
* Evidence integrity and provenance.
* Independently authorised oracle amendments.
* Demonstrated enforcement through negative tests.

Do not build a general-purpose CI platform.

Prefer standard GitHub capabilities, ordinary files, Git, small scripts and disposable execution environments.

Prepare a future focused plan for this increment only to the level needed to establish roadmap scope, dependencies and acceptance criteria. Do not implement it.

Stage 2.5 — Reusable template extraction

Extend the existing template extraction objective to incorporate the minimum proven protected-oracle conventions.

The template should remain:

* Lightweight.
* Opt-in.
* Versioned.
* Independently adoptable.
* Reversible.
* Compatible with conventional repository development.
* Independent of a hosted Axiom runtime.
* Independent of MCP and Axiom Assure.

The template should support both ordinary development and projects requiring stronger independent oracle enforcement.

Avoid imposing advanced assurance infrastructure on every consumer.

Stage 2.6 — Independent adoption using ShinyLab

Propose ShinyLab as the candidate second independent consumer of the extracted Axiom template.

Its first substantive vertical slice should establish one independently verified emulator-based shiny-hunting capability.

The adoption exercise should assess:

* Fresh-session onboarding.
* Reuse of the Axiom development lifecycle.
* Independent contract specification.
* Protected oracle execution.
* Deterministic gameplay verification.
* Knowledge creation and retrieval.
* Cross-session continuity.
* Documentation reconciliation.
* Development and maintenance overhead.

ShinyLab should supply genuine requirements for future Axiom improvements, not become dependent on speculative infrastructure.

Selection of ShinyLab remains subject to owner approval and technical feasibility.

Phase 3 — Measured effectiveness and MCP

Retain the existing direction.

Axiom Assure, formal agent/retrieval comparisons and the thin consumer-optional MCP adapter remain later work.

Do not bring these forward as prerequisites for ShinyLab.

6. Workstream C — Specify the protected oracle architecture

Prepare a concise proposed architectural standard describing how technically enforced oracle independence could work.

Evaluate alternatives rather than assuming the most sophisticated solution is necessary.

Preferred starting architecture

A consumer project may use two repositories:

1. An implementation repository writable by the development agent.
2. A protected oracle repository controlled independently of that agent.

The protected repository may contain:

* Accepted contracts.
* Approved fixtures.
* Expected outcomes.
* Reference implementations and pinned dependencies.
* Trusted verification workflows.
* Comparison logic.
* Enforcement tests.
* Verification policies.
* Evidence manifests.

GitHub-hosted Actions should be considered the preferred execution environment where practical.

The implementing agent may inspect authorised oracle results, propose new fixtures and challenge existing expectations through an independently reviewed change process.

It must not have unilateral write or approval authority over the accepted oracle baseline.

Execution isolation

Distinguish repository protection from runtime protection.

Separate repositories do not provide meaningful isolation if untrusted candidate code can modify the oracle at execution time.

Evaluate a design where:

* Candidate code executes in a disposable, restricted environment.
* Trusted comparison occurs outside the candidate's control.
* Protected expected results cannot be modified by candidate code.
* Verification credentials are inaccessible to candidate code.
* Candidate output is treated as untrusted data.
* Authoritative status publication occurs separately from candidate execution.
* Network, filesystem, process and resource access are appropriately restricted.

For simulation-based consumers such as ShinyLab, consider a black-box interface in which the trusted oracle owns the emulator and independently executes candidate-generated controller actions.

Do not assume that existing third-party gameplay engines can immediately conform to that interface.

GitHub enforcement alternatives

Investigate the relative simplicity, availability and assurance characteristics of:

* Protected repository branches.
* Separate development identities and scoped credentials.
* CODEOWNERS.
* Repository and organisation rulesets.
* Centrally required workflows.
* Required status checks.
* Status checks restricted to an independently controlled GitHub App.
* Owner-controlled manual oracle workflows.

Verify relevant current GitHub documentation and feature availability.

Do not assume a feature is available under the owner's actual GitHub plan without evidence.

Do not assume a check restricted to the general GitHub Actions App establishes a unique independent publisher if the implementation repository can create another workflow with the same check name.

Distinguish clearly between:

* Procedurally independent verification.
* Independently controlled verification.
* Technically isolated verification.
* Mechanically enforced merge or release gating.

Recommend the simplest mechanism that demonstrably satisfies the intended assurance level.

Oracle revision binding

The verification record should identify, as applicable:

* Candidate repository and exact commit SHA.
* Approved oracle repository and commit SHA.
* Contract and fixture revisions.
* Fixture manifest hashes.
* Reference implementation versions.
* Execution environment.
* Workflow and run identifiers.
* Passed, failed, skipped and unavailable tests.
* Verification verdict.
* Material limitations.

Reuse existing Axiom evidence conventions where possible.

Do not introduce an unnecessary competing evidence model.

Protected oracle amendment process

Specify how legitimate errors in golden fixtures or expected results can be corrected.

The process should allow an implementing agent to submit counterexamples and supporting evidence, while requiring independent verification and explicit owner approval before changing the accepted baseline.

Preserve historical expectations and provenance.

Enforcement acceptance tests

The future protected-oracle increment should demonstrate that:

1. The development identity cannot modify accepted oracle fixtures.
2. The development identity cannot replace accepted expected outputs.
3. Candidate code cannot alter trusted verification logic during execution.
4. Candidate code cannot access protected publishing credentials.
5. Modifying implementation-side CI cannot bypass the authoritative gate.
6. A fabricated successful candidate result is rejected.
7. A successful result for an obsolete commit is rejected.
8. Missing, skipped or failed mandatory verification prevents acceptance.
9. An intentionally defective candidate fails the independent oracle.
10. A correct candidate passes.
11. Legitimate independently authorised fixture amendments remain possible.

Use a minimal synthetic consumer to demonstrate these controls before introducing domain-specific complexity.

Consider property-based tests, private holdout scenarios and mutation testing where they demonstrably improve assurance.

Do not make these universally mandatory without considering cost and need.

7. Workstream D — Produce an implementation-ready Stage 2.3 plan

Review and refine the existing Stage 2.3 requirements plan.

The immediate next development increment remains deterministic integrity and drift detection.

Do not replace this with the protected-oracle project.

Convert the existing Stage 2.3 requirements into a focused implementation-ready plan containing:

Baseline

* Exact current implementation and relevant source revisions.
* Existing API and contract definitions.
* Known defects.
* Existing test coverage.
* Outstanding verification qualifications.

Scope

* Precise implementation objectives.
* Required functions and interfaces.
* Expected file changes.
* Dependencies.
* Explicit non-goals.
* Compatibility requirements.

Issue #9

Inspect and independently reproduce the reported native_adapter.translate() precedence defect.

The plan must specify a narrowly scoped correction and regression test establishing that a detected scope-manifest conflict takes precedence over missing reviewer metadata.

Preserve existing unrelated translation behaviour.

Do not implement the correction during this planning exercise.

Identity and reference integrity

Specify deterministic checks covering:

* Duplicate stable claim identifiers.
* Dangling claim relationships.
* Invalid or malformed implementation references.
* Invalid test and evidence references.
* Required source revision information.
* Any additional existing contract requirements.

Distinguish existing confirmed defects from newly identified concerns.

Knowledge API

Specify implementation of related() and impacted() against the existing approved interface design.

Do not redesign the public API without evidence that its current contract is materially inadequate.

Preserve the distinction between possible source impact and semantic invalidity.

CI

Specify:

* Required deterministic tests.
* Negative fixtures.
* Regression tests.
* Integration into the existing CI aggregate.
* Required failure behaviour.
* Verification against the exact candidate revision.
* How mechanically enforced status checks will be distinguished from procedural requirements.

Acceptance criteria

Every acceptance criterion must identify:

* The relevant requirement.
* The starting fixture or condition.
* The independently established expected outcome.
* The verification method.
* The evidence required.
* The conditions that would constitute failure.

Include positive, negative and boundary cases.

Preserve existing Stage 2.3 acceptance requirements rather than weakening them for convenience.

Delivery sequence

Evaluate whether the previously established two-PR pattern remains appropriate:

* Axiom Dev library implementation.
* Subsequent Ledgerkit consumer integration and real-data verification.

Record the proposed sequence and dependencies.

This planning PR must not execute either implementation PR.

8. Workstream E — Independent planning review

Before publishing the final planning PR, conduct an independent review of the proposed changes.

Where possible, use a genuinely fresh context with access to the actual repository, original instructions, authoritative documents and proposed changes.

Do not supply the review agent with the orchestrator's desired verdict.

The independent reviewer should assess:

* Fidelity to existing Axiom principles.
* Accuracy of repository reconciliation.
* Preservation of historical qualifications.
* Roadmap sequencing.
* Stage 2.3 implementation readiness.
* Oracle independence assumptions.
* Technical enforcement gaps.
* Circular verification risks.
* Excessive architectural complexity.
* Whether ShinyLab adoption introduces premature dependencies.
* Whether proposed governance changes require additional authorisation.
* Whether acceptance criteria are measurable and independently testable.

Record the actual isolation mechanism and limitations.

Do not describe a review dispatched within the same informed orchestration session as strictly independent unless that independence is technically established.

Resolve justified findings within the authorised planning scope.

9. Complexity budget

Throughout the exercise, apply the following principles:

* Build the simplest system that demonstrably works.
* Prefer conventional engineering tools.
* Do not introduce infrastructure before an observed requirement justifies it.
* Preserve one authoritative location for each material requirement.
* Avoid duplicating existing contracts or knowledge records.
* Keep domain-specific oracle implementations within their respective consumers.
* Avoid mandatory runtime dependencies on Axiom.
* Prefer evidence-backed incremental improvements.
* Record uncertainty explicitly.
* Preserve the ability to remove or defer mechanisms that do not justify their overhead.

If the proposed protected-oracle architecture appears disproportionately complex, identify a smaller alternative and explain the assurance trade-off.

Do not expand the current planning exercise into any of the following:

* A general-purpose CI orchestration service.
* A hosted Axiom platform.
* A graph database.
* A vector retrieval system.
* An autonomous knowledge reconciliation service.
* A multi-agent orchestration framework.
* A complete ShinyLab implementation.
* An Axiom Assure experimental platform.

10. Pull request requirements

Create one planning PR, preferably on a branch such as:

planning/phase-02-reconciliation-and-oracle-roadmap

Use logically separated commits for:

1. Repository reconciliation.
2. Proposed roadmap refinements.
3. Protected-oracle architectural requirements.
4. Stage 2.3 implementation-ready planning.
5. Review corrections and documentation reconciliation.

Adapt the exact structure to existing repository conventions.

Suggested PR title:

Reconcile Phase 2 status, refine protected-oracle roadmap and prepare Stage 2.3 implementation plan

The PR description must identify:

* The authorising prompt.
* Actual repository baseline.
* Reconciled status changes.
* Proposed roadmap amendments.
* Rationale for the protected-oracle increment.
* Proposed ShinyLab adoption.
* Stage 2.3 implementation scope.
* Acceptance criteria.
* Independent review evidence.
* Outstanding uncertainties.
* Explicit implementation non-authorisation.
* Owner decisions required before progressing.

Preserve this authorising prompt in accordance with the existing Axiom planning and provenance conventions.

Ensure all governed documentation complies with existing schemas and repository validation requirements.

11. CI and Codex review

Run the relevant existing deterministic local checks.

Publish the feature branch and create the planning PR.

Inspect the actual GitHub CI results for the exact current PR head SHA.

Request native Codex PR review using the existing established workflow.

Inspect actual review findings rather than relying on the absence of comments.

Apply Axiom's existing bounded corrective cycle, ordinarily no more than three corrective rounds after initial review.

After substantive corrections:

* Rerun local checks.
* Push the corrected commit.
* Verify CI for the new head SHA.
* Obtain a fresh independent review where required.
* Record the disposition of material findings.

If CI remains unsuccessful, independent review is unavailable, material findings remain unresolved or corrections require new authorisation, stop and report the blocker.

Do not bypass checks, fabricate evidence or silently weaken requirements.

Codex review remains advisory unless actual technical enforcement establishes otherwise.

12. Completion criteria

This exercise is complete when:

* Current Axiom Dev status has been reconciled against actual repository evidence.
* Existing historical qualifications have been preserved.
* The roadmap refinement is documented as a proposal requiring owner approval.
* A proportionate protected-oracle standard has been proposed.
* ShinyLab has been identified as a candidate Stage 2.6 adoption project.
* Stage 2.3 has an independently reviewed, implementation-ready plan.
* Existing CI checks pass against the latest PR head.
* Material independent review findings have been addressed or explicitly escalated.
* A planning PR is available for owner review.
* No unauthorised implementation or merge has occurred.

Do not mark Phase 2, Stage 2.3 or any proposed future stage completed.

13. Final orchestrator report

At the conclusion, provide a concise, evidence-based report containing:

Repository reconciliation

* Actual current project status.
* Inaccuracies corrected.
* Outstanding defects and qualifications.

Proposed roadmap

* Previous versus proposed sequencing.
* Rationale for each material amendment.
* Dependencies and deferred work.

Stage 2.3 readiness

* Implementation scope.
* Acceptance criteria.
* Proposed PR sequence.
* Outstanding design uncertainties.

Protected oracle recommendation

* Preferred minimum architecture.
* Alternatives considered.
* Expected enforcement level.
* Limitations requiring future verification.

Pull request status

* PR number and URL.
* Branch.
* Exact head SHA.
* CI results.
* Latest independent review status.
* Material findings and dispositions.

Owner approval required

Identify the specific decisions the owner must make.

In particular, distinguish between:

1. Approval to merge this planning PR.
2. Approval of the proposed roadmap refinements.
3. Approval to commence Stage 2.3 implementation.
4. Any separate governance or infrastructure changes requiring authorisation.

Do not interpret approval of planning documentation as automatic approval to commence implementation.

Stop at PR readiness and await explicit owner authorisation.

The purpose of this exercise is to prepare Axiom Dev for its next meaningful development increment while ensuring the future ShinyLab project can inherit a lightweight, independently verifiable and technically protected development methodology.
