# Session continuity

Keep this concise and current; preserve completed-phase history under
`planning/archive/`, `planning/retros/` and `evidence/`.

## Current phase and status

**Phase 1 — Completed** by owner decision on 2026-11-22 following
[PR #1](https://github.com/ctosullivan/axiom-dev/pull/1).
[PR #2](https://github.com/ctosullivan/axiom-dev/pull/2) merged its
archive and original Phase 2 direction. Historical acceptance limitations
remain in [the qualification record](../evidence/phase-1-owner-acceptance.md).

**Phase 2 — In progress (Stages 2.1 and 2.2 completed, Stage 2.3 BUILD
authorised; Implementation PR A not yet opened at time of writing —
its own merge and Stage 2.3's own completion are both separate, later
approvals, not granted by BUILD authorisation; later stages not
implemented). Stage 2.1 Completed**
(owner decision 2026-11-25, following the merge of
[PR #4](https://github.com/ctosullivan/axiom-dev/pull/4) —
[archive](archive/phase-02-stage-2.1/README.md)). **Stage 2.2
Completed** (owner decision 2026-11-30 — [archive](archive/phase-02-stage-2.2/README.md)),
with three qualifications the owner recorded at approval: the
fresh-context acceptance test is accepted at best-effort isolation
only, not the migration handoff's own stronger "genuinely new Claude
Code session" criterion, which was not demonstrated by either
repository; [`axiom-dev#9`](https://github.com/ctosullivan/axiom-dev/issues/9)
(a real, confirmed-latent precedence defect) was accepted as deferred
on condition it received a regression-tested fix in Stage 2.3 before
any stronger assurance gating — **satisfied and closed 2026-12-15**,
PR A's merge commit `3e1938127e5b7f167fb5c29973ca9cea5414203f`; and
improved development effectiveness
remains unproven. The objective is a reusable, knowledge-based methodology
packaged for independent adoption. The [roadmap](ROADMAP.md) and
[Phase 2 proposal](phase-02-template.md) put a **real Ledgerkit/hledger
vertical slice first**: establish an independent behavioural oracle
(done, Stage 2.1); create only the evidence-backed comparative
knowledge, stable IDs, minimal local knowledge API and deterministic
checks required for that slice (done, Stage 2.2 — `src/axiom_knowledge/`
merged via [PR #6](https://github.com/ctosullivan/axiom-dev/pull/6)
and [PR #8](https://github.com/ctosullivan/axiom-dev/pull/8); Ledgerkit's
own adoption and CodeCompass's complete retirement executed via
[ledgerkit PR #1](https://github.com/ctosullivan/ledgerkit/pull/1),
merged 2026-11-29 by the repository owner); then demonstrate drift,
reconciliation and fresh-session reuse (Stage 2.3 onward) before
extracting the template. **No Phase 2 A/B test of the template, and
no claim that Stage 2.2 demonstrates improved development
effectiveness** — only that the mechanism works correctly on real
data; that remains Stage 2.4+'s question.

**Phase 3 — Proposed:** deliver a thin MCP adapter over Phase 2's API
(required Phase 3 deliverable under ADR 0008, but optional for
consumers) and investigate specific agent/retrieval strategy
hypotheses using Axiom Assure when ready. MCP is not a Phase 2
dependency or the project's purpose.

## Current focus and constraints

- [PR #4](https://github.com/ctosullivan/axiom-dev/pull/4) (Stage 2.1
  planning/evidence) merged 2026-11-22;
  [PR #5](https://github.com/ctosullivan/axiom-dev/pull/5) (Stage 2.1
  closeout, Stage 2.2 planning, Apache 2.0 relicensing, merge commit
  `d144aba`) and [PR #6](https://github.com/ctosullivan/axiom-dev/pull/6)
  (Stage 2.2 PR 2a, `src/axiom_knowledge/`, merge commit `1dbb0ab`)
  merged 2026-11-25. [PR #8](https://github.com/ctosullivan/axiom-dev/pull/8)
  (four corrections to the Ledgerkit migration handoff — `.gitignore`
  exception, PATH-free launcher invocation, exact provenance pinning,
  doc reconciliation — merge commit `9962dbb`) merged 2026-11-26 after
  a clean final native Codex review and green CI; its 6 historical
  review threads, each individually superseded by a later corrective
  commit, were resolved before merge. [PR #7](https://github.com/ctosullivan/axiom-dev/pull/7)
  (superseded by PR #8's own equivalent reconciliation) was closed
  without merging.
- [ledgerkit PR #1](https://github.com/ctosullivan/ledgerkit/pull/1)
  (merge commit `9882cfa`) executed the CodeCompass-retirement/Axiom-
  adoption migration per the handoff, merged 2026-11-29 by the
  repository owner after a separate Ledgerkit-side orchestrator
  re-verified all 10 of the handoff's own acceptance criteria hands-on
  in a fresh clone (not taken on the implementing session's word).
  Two unrelated PRs merged alongside it in the same review round:
  [ledgerkit PR #2](https://github.com/ctosullivan/ledgerkit/pull/2)
  (a pre-existing clean-room documentation initiative) and
  [PR #3](https://github.com/ctosullivan/ledgerkit/pull/3) (pinning
  Python 3.8/3.9 CI legs to `ubuntu-24.04` after a GitHub runner-image
  change, unrelated to this migration). Post-merge: 935 Ledgerkit
  tests pass, all 5 Python CI legs green, `pyproject.toml` unchanged.
- **Stage 2.2 independent closeout, owner-confirmed Completed
  (2026-11-30), with three qualifications, and merged.** All six
  `planning/phase-02-stage-2.2-plan.md` §4 acceptance criteria
  re-verified directly against the merged state (not either prior
  session's summary); a fresh-context subagent acceptance test and a
  separate independent verifier both re-run against the real, merged
  register, at best-effort isolation only — the migration handoff's
  own stronger §C.3 criterion (a genuinely new Claude Code session)
  was not demonstrated by either repository, and is recorded as such,
  not passed under that stricter reading. `axiom-dev#9` (a real,
  confirmed-latent precedence bug in the pinned `native_adapter.py`)
  assessed as non-blocking and accepted as deferred **on condition it
  is fixed, with a regression test, in Stage 2.3 before any stronger
  assurance gating** — **satisfied and closed 2026-12-15**, see the
  2026-12-15 update below. Full detail:
  `planning/archive/phase-02-stage-2.2/README.md`,
  `planning/retros/phase-02-stage-2.2.md`. [PR #10](https://github.com/ctosullivan/axiom-dev/pull/10)
  carried these closeout changes and **merged 2026-11-29, merge commit
  `58b680c896b9dd6f4e98bcdd65db2807079260e8`** — corrected in this
  round; an earlier version of this file still described it as
  awaiting merge after the merge had already happened. A focused,
  not-yet-authorised Stage 2.3 requirements plan
  (`planning/phase-02-stage-2.3-plan.md`) and its implementation-ready
  successor (`planning/phase-02-stage-2.3-implementation-plan.md`,
  this round) exist, prioritising deterministic integrity/drift
  detection first, then meaningful Ledgerkit dogfooding, per the
  owner's stated sequencing. Neither is authorised for BUILD.
- **This round (2026-12-13): repository reconciliation, a proposed
  protected-oracle roadmap refinement, and Stage 2.3's
  implementation-ready plan.** Reconciled this file's stale PR #10
  status (above) and `docs/ci-enforcement-setup.md`'s stale
  branch-protection claim (below) against direct inspection, not
  carried-over summary. Proposed: inserting a protected
  independent-oracle standard (candidate Stage 2.4a) between Ledgerkit
  dogfooding and template extraction, and naming a candidate second
  template consumer (ShinyLab) for Stage 2.6 — both **proposals
  awaiting owner approval**, recorded in
  `planning/phase-02-roadmap-refinement-protected-oracle.md`, not yet
  adopted as the accepted sequencing. Full detail below and in that
  file.
- **Confirmed by direct inspection this round: `main` already carries
  an active GitHub ruleset** ("Protect main - Required CI", id
  `27827763`, created 2026-11-22) requiring the `ci-required` status
  check, pinned to the GitHub Actions app (`integration_id: 15368`),
  with zero bypass actors — `docs/ci-enforcement-setup.md`'s prior
  "branch-protection read permission unavailable" note was stale; this
  is now mechanically enforced, not merely procedural. It does **not**
  establish oracle independence from the implementing agent: the same
  `integration_id` publishes every workflow in this repository, so an
  agent with write access to `.github/workflows/` could edit the
  workflow itself and still satisfy the same pinned check — this exact
  gap is the protected-oracle proposal's motivation (see
  `planning/phase-02-stage-2.4a-protected-oracle-design.md`).
- Phase 2's `related`/`impacted` API, native-register identity/
  reference integrity checking, and the reusable template **do not
  yet exist**; do not imply they have been implemented. They are
  Stage 2.3+ scope.
- The core should be Git/files plus a small read-only local API
  (`get`, `find`, `related`, `impacted`) and deterministic CI,
  with independently reviewed semantic verification. Do not build a
  graph database, hosted service, automatic claim generator or
  autonomous reconciliation without observed need.
- A claim may be VERIFIED only for a scoped, independently checked
  contract/oracle. Changed source means possible impact, not proven
  semantic invalidity; green schema/CI alone does not prove truth.
- Preserve Phase 1 open qualifications and triage its documented
  validator path/link edge cases in Phase 2 plans.
- Track meaningful knowledge reuse, real defects caught/missed,
  drift false positives, overhead and adoption cost. A/B work is
  reserved for Phase 3 and cannot be inferred from Phase 2 dogfooding.

## Relevant decisions and next action

`decisions/0001`–`0007` describe the foundation;
[ADR 0008](../decisions/0008-template-first-knowledge-identity-and-experiment-sequencing.md)
sets the accepted Phase 2/3 direction. This roadmap refinement changes
**sequencing and proposed scope, not the accepted architectural decision**.

**Next action:** the owner has since (`planning/prompts/011-...md`,
`012-...md`, both 2026-12-13) adopted the protected-oracle roadmap
refinement (candidate Stage 2.4a, candidate Stage 2.6 ShinyLab
adoption, both still subject to their own future focused plans/
feasibility, not implemented by this adoption), authorised merging
the planning PR once ready, and authorised commencing Stage 2.3
Implementation PR A. **Phase 2 itself is not marked Completed. Stage
2.3 is In progress, not Completed** — BUILD has been authorised but
is not the same as the stage being demonstrated or confirmed; Stage
2.3 is marked Completed only after independent acceptance-criteria
demonstration and explicit owner confirmation, per
`docs/development-lifecycle.md`'s phase-acceptance procedure, unchanged.
Implementation PR A itself requires its own independent review and
Codex clearance before any merge decision, and merging it still
requires a **separate** explicit owner approval, not granted by this
authorisation to commence it.

**Update (2026-12-15): Implementation PR A merged.**
[PR #12](https://github.com/ctosullivan/axiom-dev/pull/12) went
through four successive bounded corrective cycles across three
prompts — 012 (initial independent review plus three native-Codex
rounds), 013 (five findings A–E from a separate independent
assessment, plus a fresh-context re-review and three more native-Codex
rounds), 014 (one targeted pass addressing four residual findings —
knowledge-transition field binding, a table-driven malformed-input
regression matrix, Ledgerkit handoff acceptance-scenario gaps,
documentation reconciliation — itself followed by a fresh-context
independent review finding and fixing one further defect, and three
more bounded native-Codex rounds each finding and fixing exactly one
further genuine defect), and 015 (`planning/prompts/015-...md`:
final-head Codex re-verification before merge, found and fixed two
further genuine defects — a malformed non-list `evidence:` field
silently skipped rather than reported; a symlinked discovery marker
itself, `knowledge/README.md`, silently misread as an empty default
register — then a clean third round, 0 unresolved). See
`CHANGELOG.md` for the itemised history of every finding across all
four prompts. **Merged 2026-12-15, merge commit
`3e1938127e5b7f167fb5c29973ca9cea5414203f`**, from final reviewed head
`3119db737972de11779f787239d33af727ef52f1` — CI green (10/10 required
checks) on both that head and the post-merge `main` commit itself,
re-confirmed independently; 312/312 tests pass; 22 historical native
Codex review threads resolved with evidence of where each fix lives,
zero unresolved. [`axiom-dev#9`](https://github.com/ctosullivan/axiom-dev/issues/9)
(Stage 2.2's accepted deferred precedence defect) is fixed in this
merge (the pre-existing `# axiom-dev#9 fix` in `native_adapter.py`,
with its own regression test) and **closed**, satisfying Stage 2.2's
own acceptance condition. **Stage 2.3 remains In progress, not
Completed** — PR A's merge is not the same as the stage being
demonstrated or confirmed; the Ledgerkit PR B handoff
(`planning/phase-02-stage-2.3-ledgerkit-handoff.md`, reconciled with
the actual merged revision and implementation contract this round)
remains prepared, not executed, and still requires its own separate
owner authorisation before any Ledgerkit-side change.
