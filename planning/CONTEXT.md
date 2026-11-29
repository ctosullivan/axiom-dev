# Session continuity

Keep this concise and current; preserve completed-phase history under
`planning/archive/`, `planning/retros/` and `evidence/`.

## Current phase and status

**Phase 1 — Completed** by owner decision on 2026-11-22 following
[PR #1](https://github.com/ctosullivan/axiom-dev/pull/1).
[PR #2](https://github.com/ctosullivan/axiom-dev/pull/2) merged its
archive and original Phase 2 direction. Historical acceptance limitations
remain in [the qualification record](../evidence/phase-1-owner-acceptance.md).

**Phase 2 — Planned, not in implementation. Stage 2.1 Completed**
(owner decision 2026-11-25, following the merge of
[PR #4](https://github.com/ctosullivan/axiom-dev/pull/4) —
[archive](archive/phase-02-stage-2.1/README.md)). **Stage 2.2
Completed** (owner decision 2026-11-30 — [archive](archive/phase-02-stage-2.2/README.md)),
with three qualifications the owner recorded at approval: the
fresh-context acceptance test is accepted at best-effort isolation
only, not the migration handoff's own stronger "genuinely new Claude
Code session" criterion, which was not demonstrated by either
repository; [`axiom-dev#9`](https://github.com/ctosullivan/axiom-dev/issues/9)
(a real, confirmed-latent precedence defect) is accepted as deferred
on condition it receives a regression-tested fix in Stage 2.3 before
any stronger assurance gating; and improved development effectiveness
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
- **Stage 2.2 independent closeout, now owner-confirmed Completed
  (2026-11-30), with three qualifications.** All six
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
  assurance gating**. Full detail:
  `planning/archive/phase-02-stage-2.2/README.md`,
  `planning/retros/phase-02-stage-2.2.md`. PR #10 carries these
  closeout changes; the next step is final CI/Codex verification and
  then a **separate** merge approval — this confirmation marks the
  stage, it does not itself merge the PR. A focused, not-yet-authorised
  Stage 2.3 plan has been prepared separately
  (`planning/phase-02-stage-2.3-plan.md`), prioritising deterministic
  integrity/drift detection first, then meaningful Ledgerkit
  dogfooding, per the owner's stated sequencing.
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

**Next action:** the repository owner confirmed Stage 2.2 Completed on
2026-11-30, with the three qualifications recorded above and in the
archive entry — per `docs/development-lifecycle.md`'s phase-acceptance
procedure (an agent prepares, a human confirms). `planning/ROADMAP.md`'s
Stage 2.2 row and `planning/archive/README.md`'s "Archived stages"
list are both updated to reflect that confirmation in this same round.
**The closeout PR (#10) itself is not yet merged** — documentation
validation, required CI and a final native Codex review on the
qualification updates are the next step, after which PR #10 requires
a **separate** merge approval before merging. **Phase 2 itself is not
marked Completed**, and **Stage 2.3 remains unauthorised and
unstarted** — only a focused, independently reviewable plan for it has
been prepared (`planning/phase-02-stage-2.3-plan.md`), prioritising
deterministic integrity and drift detection first, then meaningful
Ledgerkit dogfooding, per the owner's explicit sequencing preference.
