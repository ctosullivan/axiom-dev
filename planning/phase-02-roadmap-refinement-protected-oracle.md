# Phase 2 roadmap refinement — protected independent oracle standard

## Objective and authority

Record the repository owner's request on 2026-12-13
(`planning/prompts/009-repository-reconciliation-roadmap-refinement-stage-2.3-planning.md`)
to insert a new, narrowly scoped increment between Ledgerkit dogfooding
(Stage 2.4) and reusable-template extraction (Stage 2.5), and to name a
candidate second template consumer for Stage 2.6. The motivating gap:
Axiom's existing independence model (`AGENTS.md` §6, `docs/agent-isolation.md`)
describes **review** isolation — who checks an implementer's work — but
has no standard for **authority** isolation — who controls the accepted
baseline a candidate implementation is checked *against*. A second
candidate consumer (ShinyLab, a headless Pokémon FireRed/LeafGreen
emulator-automation project) needs exactly that property, because its
behaviour is verifiable by executable simulation against controlled
inputs — a stronger, more exploitable trust boundary than Ledgerkit's
semantic-comparison claims, where there is no "candidate code" an
implementer could tune against a known expected answer in the same way.

This is a **planning/documentation amendment proposing new sequencing**,
not Stage 2.3/2.4a/2.6 implementation authorisation, not a reversal of
[ADR 0008](../decisions/0008-template-first-knowledge-identity-and-experiment-sequencing.md),
and not a decision about ShinyLab's own feasibility. Stages 2.1 and 2.2
retain their Completed status, including every owner-approved
qualification, unchanged. Stage 2.3's scope (deterministic integrity
and drift) is retained, not expanded into oracle-protection
infrastructure — that is this amendment's own §9's explicit instruction
and is enforced by keeping the two plans in separate documents.

## Current baseline

- [Roadmap](ROADMAP.md): Stages 2.1–2.2 Completed; Stage 2.3 has an
  implementation-ready plan awaiting review (same PR); Stages 2.4–2.6
  are Proposed/Planned, unimplemented.
- [Phase 2 template](phase-02-template.md): originally specified six
  stages (2.1–2.6) ending in template extraction and independent
  adoption, with no protected-oracle concept — Stage 2.3's own scope
  ("Add deterministic integrity and source-impact gating") is about
  **mechanical record integrity** (duplicate IDs, dangling references,
  change-impact flags), not about **execution-time trust** between an
  implementing agent and the record it is checked against. These are
  genuinely different problems; conflating them was never proposed
  before this round and is explicitly rejected below.
- `docs/agent-isolation.md`: defines three **review**-isolation levels
  (prompt-based, fresh-context/best-effort, mechanically enforced) —
  reused, not replaced, by the new architecture design
  (`planning/phase-02-stage-2.4a-protected-oracle-design.md`), which
  adds the orthogonal **authority**-isolation axis that document does
  not cover.
- No protected-oracle mechanism, second-repository convention, or
  ShinyLab-specific tooling currently exists anywhere in this project.

## Scope and impact

Update `planning/ROADMAP.md`'s Phase 2 stage table and
`planning/phase-02-template.md`'s stage list in the same PR, inserting
a **candidate Stage 2.4a** between 2.4 and 2.5, and revising 2.5/2.6's
descriptions to account for it. `planning/CONTEXT.md` records the
proposal as pending, not adopted.

**Proposed Stage 2.4a — Protected independent oracle standard.**
Establish a reusable, proportionate technical trust boundary: a
protected oracle repository, independently controlled, that holds
accepted contracts/fixtures/expected-results/comparison-logic, with an
implementation repository unable to unilaterally alter them; disposable,
restricted execution of candidate code; and a verification record
binding exact candidate/oracle revisions. Architecture and rationale:
`planning/phase-02-stage-2.4a-protected-oracle-design.md`. This is a
requirements-level proposal only — no fixtures, workflows or
repositories are created by this amendment.

**Revised Stage 2.5 — Reusable template extraction.** Unchanged
objective (lightweight, opt-in, versioned, independently adoptable,
reversible, no hosted-runtime/MCP/Assure dependency), extended to
incorporate the *minimum proven* protected-oracle conventions from
2.4a as an **optional** template capability — a consumer without
ShinyLab's threat model (Ledgerkit, for instance) is not required to
adopt it. Avoids imposing assurance infrastructure nobody asked for,
per the complexity budget both this amendment and the original plan
already commit to.

**Revised Stage 2.6 — Independent adoption, candidate: ShinyLab.**
Names ShinyLab (headless Pokémon FireRed/LeafGreen emulator automation,
Raspberry Pi ARM64, reusing PokéBot Gen3/Agent Indigo/Pokémon
Suite/mGBA/PokéFinder per the authorising prompt's own description) as
the **candidate** second adoption project, selection subject to owner
approval and technical feasibility — not a commitment to build it.
ShinyLab's first vertical slice (one independently verified
emulator-based shiny-hunting capability) is explicitly **not**
authorised or scoped by this amendment; it would need its own focused
plan, the same gate every other stage has used.

Phase 3 (MCP adapter, Axiom Assure experiments) is unchanged and is
explicitly **not** brought forward as a ShinyLab prerequisite, per the
authorising prompt's own instruction.

## Non-goals

No protected-oracle infrastructure, ShinyLab repository, GitHub
ruleset/App/credential change, second-repository scaffold, or Stage
2.3 scope expansion is implemented by this amendment. No ADR is
recorded for the protected-oracle architecture itself — this project's
own ADR convention (`AGENTS.md` §3) only has `Accepted`/`Superseded`/
`Accepted (partial)` status values, none of which honestly describes a
proposal awaiting a decision; recording one as `Accepted` now would
overstate this round's authorisation. An ADR should be written once
the owner actually accepts some form of the standard, not before. No
claim that Ledgerkit's existing single-repository CI is inadequate for
Ledgerkit's own threat model — it remains entirely adequate there; the
gap is specific to a consumer whose implementer could benefit from
tuning against a known expected answer.

## Verification and completion

- Cross-check `planning/ROADMAP.md`, `planning/phase-02-template.md`
  and `planning/CONTEXT.md` for scope/status consistency after the
  edit: Stages 2.1–2.2 still read Completed with their qualifications
  intact; Stage 2.3 still reads not-yet-authorised; 2.4a/2.5/2.6 read
  as proposed, not decided.
- Confirm the protected-oracle design document names the acceptance
  criteria from the authorising prompt's §6 by number, evaluates at
  least two alternatives per mechanism (not just the preferred one),
  and cites verified current GitHub documentation/feature-availability
  evidence for every enforcement claim it makes about this repository
  specifically.
- Confirm the Stage 2.3 implementation-ready plan in the same PR was
  not expanded into oracle-protection scope.
- Request independent review of this amendment and the design document
  together (`AGENTS.md` §6) — isolation level actually achieved must
  be named, per `docs/agent-isolation.md`'s own rule, not asserted as
  stronger than it is.
- Human approval is required before this amendment is adopted as the
  accepted sequencing, before Stage 2.4a's own future focused plan is
  written, and separately again before that plan's BUILD starts
  (`AGENTS.md` §2, §11) — three distinct approvals, not one.

## Next action

Independent review of this PR (reconciliation, this amendment, the
protected-oracle design, and the Stage 2.3 implementation-ready plan,
together); then the repository owner separately decides: whether to
merge this PR, whether to adopt this sequencing, and whether to
authorise Stage 2.3 BUILD. None of those three is implied by either of
the others.
