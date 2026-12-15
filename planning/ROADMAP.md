# Roadmap

Axiom Dev tests whether a **small, conventional, knowledge-based development
method** makes AI-assisted maintenance of complex software more trustworthy
and practically useful. The method must preserve verified understanding
across disconnected sessions, support independent verification, expose
potential knowledge drift, and justify its own overhead. A wiki, API,
template, MCP adapter or experiment is a *means*, not the product outcome.

`AGENTS.md` governs plans, verification, evidence, human approval and phase
closure. Detailed plans and historical records remain at their canonical
paths; do not duplicate them here.

## Phase overview

| Phase | Outcome | Status | Detail |
|---|---|---|---|
| 1 — Foundation | Evidence-based development lifecycle, validator and governance | **Completed** (owner decision 2026-11-22, with recorded qualifications) | [Archive](archive/phase-01/README.md) |
| 2 — Practical value and reusable template | Demonstrate a complete, evidence-backed Ledgerkit vertical slice; extract a minimal portable package | **In progress** (Stages 2.1–2.2 Completed; Stage 2.3 BUILD authorised, in progress; later stages not implemented) | [Phase 2 plan](phase-02-template.md) |
| 3 — Measured effectiveness and MCP | Deliver a thin, consumer-optional MCP adapter over Phase 2's API and test agent/retrieval strategies with an independent Assure harness | **Proposed** | Below |
| 4 — Product maturity | Independent adoption, simplification, hardening and evidence-backed release | **Proposed** | Below |

**Planning status is not implementation authorisation.** Each substantive
stage requires an independently reviewed focused plan and contracts before
building (`AGENTS.md` §2). Phase 2 deliberately does **not** A/B test the
template.

## Phase 1 — Foundation (Completed)

The owner declared Phase 1 complete on 2026-11-22, following
[PR #1](https://github.com/ctosullivan/axiom-dev/pull/1).
The [archive](archive/phase-01/README.md) links the original plan,
closeout, evidence, decisions and retrospective; the
[acceptance qualification](../evidence/phase-1-owner-acceptance.md)
explicitly discloses the historical outstanding conditions. Phase 1
completion is not evidence that those conditions were subsequently
retested or resolved.

## Phase 2 — Practical value, then template extraction (In progress)

**Objective:** show the full UNDERSTAND → SPECIFY → ASSESS IMPACT → BUILD
→ VERIFY → RECONCILE lifecycle works on real Ledgerkit development,
including a subsequent change that threatens previously recorded
knowledge. Develop only the knowledge substrate needed for that
example; then extract a reusable template and test clean adoption
independently.

**Order of work:** the intended product is a reusable package, but
**dogfooding drives design**. Do not finish a generic platform before
learning from the real consumer.

| Stage | Evidence-producing milestone | Exit demonstration |
|---|---|---|
| **2.1** Select a Ledgerkit case | **Completed** (owner decision 2026-11-25, following the merge of [PR #4](https://github.com/ctosullivan/axiom-dev/pull/4)) — [archive](archive/phase-02-stage-2.1/README.md) | Reproducible, version-controlled fixture evidence, scope, failure cases, reviewer and explicit value/overhead questions — all delivered; EC-022 itself remains **not** fixed, deferred to Stage 2.4 by design |
| **2.2** Minimal comparative knowledge | **Completed** (owner decision 2026-11-30, with three recorded qualifications — [archive](archive/phase-02-stage-2.2/README.md)). Axiom Dev [PR #6](https://github.com/ctosullivan/axiom-dev/pull/6) (merge commit `1dbb0ab`) and [PR #8](https://github.com/ctosullivan/axiom-dev/pull/8) (merge commit `9962dbb`, four corrections found by review) are merged; `ctosullivan/ledgerkit` [PR #1](https://github.com/ctosullivan/ledgerkit/pull/1) (merge commit `9882cfa`, merged 2026-11-29 by the repository owner) executed the CodeCompass-retirement/Axiom-adoption migration. All six §4 acceptance criteria independently re-verified against the merged state (archive entry has the detail). **Qualifications**: (1) the fresh-context acceptance test is accepted at best-effort isolation only — the migration handoff's own stronger §C.3 criterion, a genuinely new Claude Code session, was not demonstrated by either repository; (2) [`axiom-dev#9`](https://github.com/ctosullivan/axiom-dev/issues/9) (a real, confirmed-latent precedence defect) was accepted as deferred on condition it received a regression-tested fix in Stage 2.3 before any stronger assurance gating — **satisfied and closed 2026-12-15**, fixed in Stage 2.3 Implementation PR A's merge commit `3e1938127e5b7f167fb5c29973ca9cea5414203f`; (3) improved development effectiveness remains unproven | A fresh-context subagent retrieved all four named claims via the installed skill, correctly distinguished a demonstrated `VERIFIED` claim from an `UNCERTAIN` one on real, merged data, explained the verified scope and the missing-manifest limitation in its own words, and a separately dispatched subagent independently re-verified every reported fact against the authoritative register/manifest files directly — **best-effort isolation, disclosed honestly, not strict independence**: both dispatches share this orchestrating session, which already knew the expected answers (`AGENTS.md` §6) |
| **2.3** Deterministic integrity and drift | Add contract-tested CI for IDs, references, source revisions, evidence integrity and change-to-claim impact | Seeded mechanical faults fail; source changes flag relevant claims; no automatic semantic verdict — **BUILD authorised, 2026-12-13** (`planning/prompts/011-...md`, `012-...md`), implementation-ready plan at [`planning/phase-02-stage-2.3-implementation-plan.md`](phase-02-stage-2.3-implementation-plan.md). **Implementation PR A merged 2026-12-15** ([PR #12](https://github.com/ctosullivan/axiom-dev/pull/12), merge commit `3e1938127e5b7f167fb5c29973ca9cea5414203f`, prompts 012–015), closing `axiom-dev#9`. **In progress** — not marked Completed until the Ledgerkit PR B handoff is independently demonstrated and the stage is explicitly owner-confirmed |
| **2.4** Full lifecycle dogfooding | Make a meaningful Ledgerkit change, independently verify it, then change a source on which recorded knowledge depends | Axiom flags potentially stale knowledge and supports evidenced reconciliation that another agent can reuse |
| **2.4a** *(sequencing adopted by owner decision, 2026-12-13, `planning/prompts/011-...md` §1 — a future focused implementation plan is still required and not itself authorised)* Protected independent oracle standard | Establish a reusable technical trust boundary — independent control of accepted contracts/fixtures, isolated candidate execution, exact revision binding — between an implementing agent and the record it is checked against | Seeded enforcement tests (unauthorised fixture edit, credential access, fabricated/stale result, bypassed CI) fail as intended; a correct candidate still passes — see [design proposal](phase-02-stage-2.4a-protected-oracle-design.md) and [refinement rationale](phase-02-roadmap-refinement-protected-oracle.md) |
| **2.5** Extract a minimal template | Remove Ledgerkit-specific assumptions, unneeded features and maintenance overhead; *(proposed)* incorporate the minimum proven protected-oracle conventions as an **optional** capability | The resulting package is conventional, documented, opt-in and independent of a hosted service; a consumer without 2.4a's threat model adopts nothing extra |
| **2.6** Independent adoption/value review | Reproduce clean adoption in a second repository and independently review outcomes and costs; **ShinyLab** — a headless Pokémon FireRed/LeafGreen emulator-automation project, whose executable-simulation verifiability makes protected-oracle enforcement directly relevant — accepted by owner decision, 2026-12-13, as the **candidate** consumer (`planning/prompts/011-...md` §1), retaining its own feasibility and technical-approval qualifications; not a commitment to build it | Review supported value, failure cases, useful reuse, false positives and what to remove or defer; ShinyLab's own selection remains subject to demonstrated technical feasibility and a separate, future focused plan |

**Knowledge API boundary:** Phase 2 requires a usable API, preferably a
small read-only Python library/CLI with `get(id)`, `find(query)`,
`related(id)` and `impacted(changes)`. Use Markdown/YAML and Git as
the canonical store, optionally building an ephemeral index. CI
validation is a separate tool/command. Avoid a graph database,
persistent knowledge service, embeddings, agent-written knowledge
reconciliation, a write API or MCP until a *demonstrated* use case
justifies an increment.

**Evidence model:** use first-class stable IDs for governed documents
and *material, independently testable* claims, not every explanatory
sentence. A claim records exact scope/assumptions, source version,
supporting test or review evidence and a meaningful status (INTENDED,
OBSERVED, VERIFIED, UNCERTAIN or CONTESTED). Verification means an
independent check against an accepted contract/oracle for that scope;
a source link, record ID or green schema check alone never proves
semantic truth. Change detection establishes **possible impact**,
not actual invalidity.

**CI:** fail closed for defined mechanical integrity violations;
produce actionable reports for affected claims and require explicit,
reviewed disposition under documented policy. Explain the difference
between a CI job that executes and a check configured as a **required
merge condition**. Never silently reclassify potentially stale claims
as VERIFIED.

**Value evidence:** track supported knowledge reuse, real defects
caught/missed, false positives, reviewer effort, maintenance/setup
time, friction, and independent onboarding. Choose assessment
questions and acceptable overhead *before* observing outcomes.
No Phase 2 A/B test: dogfooding can demonstrate feasibility and
specific instances of usefulness, but **not causal superiority**.
Remove or defer features with no demonstrated net value.

**End-to-end acceptance scenario:** an independently specified
Ledgerkit/hledger semantic claim is retrievable by stable ID with
versioned evidence; a relevant Ledgerkit source changes; CI identifies
affected records; a separate reviewer reproduces the appropriate
behavioural test and dispositions any semantic difference; the wiki
and claim evidence are reconciled without losing provenance; a fresh
agent uses the revised knowledge for a subsequent task. This
demonstrates the *whole lifecycle*, not just independent API features.

See [the Phase 2 plan](phase-02-template.md) for stage contracts,
negative cases, non-goals and independent closeout criteria, and that
plan's own links to the now-concrete Stage 2.1 task plan, adoption
design, knowledge-API design, measurement design, architecture diagram
and independent review. This is an **in-progress** phase, not a fully
implemented package — Stages 2.1 and 2.2 have completed BUILD work
(see "Archived stages" below); `related()`/`impacted()`, native-register
integrity checking and the reusable template remain unbuilt.

## Phase 3 — Experiment-led assurance and MCP adapter (Proposed)

**Question first:** does persistent, scoped, independently verifiable
knowledge improve actual agent development outcomes, and when is
structured retrieval worth its cost? Using Axiom Assure once its
independence and experimental correctness are established, pre-register
controlled A/B evaluations of *agent and retrieval strategies* such as:

- Plain repository search vs verified structured knowledge.
- Complete context vs selective retrieval, with correctness and token costs.
- Fresh-agent reconstruction vs reuse of previously accepted knowledge.
- Conventional Markdown access vs the knowledge API, where comparable.
- Self-review vs genuinely independent verification.

Use held-out tasks, independently established behavioural oracles,
controlled resources and leakage, defect/rework/cost measures,
replications and honest negative findings. A/B here is **not a delayed
A/B test of the Phase 2 template**.

**Phase 3 also delivers a small MCP adapter over the stable Phase 2
knowledge API**, with interoperable read-only operations, conformance
tests, explicit permissions and provenance. The adapter is **required
as a Phase 3 deliverable** under accepted ADR 0008, Decision 7, but
**optional for consumers**: Phase 2's API and template must remain
fully functional without MCP or Assure. Keep the adapter thin; do not
turn it into a new knowledge platform or claim it improves results
without experimental evidence.

**Exit evidence:** a working, independently checked interoperable MCP
adapter **and** an independently reviewed experimental harness with
reproducible, appropriately qualified strategy findings. A focused
Phase 3 plan is required.

## Phase 4 — Product maturity (Proposed)

Test adoption and maintenance in additional independent repositories,
including substantial refactoring and changed legacy behaviour.
Simplify or remove low-value rules, support compatibility/versioning,
document boundaries and issue a versioned package release.

**Exit evidence:** reproducible independent onboarding, across-project
results, operational and maintenance costs, known limitations and a
supported release. Do not generalise from Ledgerkit alone.

## Archived phases

- [Phase 1 — Foundation](archive/phase-01/README.md) — completed by owner
  decision on 2026-11-22 with disclosed qualifications.

## Archived stages

- [Phase 2, Stage 2.1 — Ledgerkit oracle baseline](archive/phase-02-stage-2.1/README.md) —
  completed by owner decision on 2026-11-25; EC-022's implementation
  remains deferred to Stage 2.4.
- [Phase 2, Stage 2.2 — Minimal comparative knowledge](archive/phase-02-stage-2.2/README.md) —
  completed by owner decision on 2026-11-30, with three recorded
  qualifications (fresh-context isolation accepted at best-effort
  only; `axiom-dev#9` deferred on condition of a Stage 2.3
  regression-tested fix before stronger assurance gating; improved
  development effectiveness remains unproven).

See [the archive index](archive/README.md). The sequencing rationale is
recorded in [this refinement plan](phase-02-roadmap-refinement.md) and
[ADR 0008](../decisions/0008-template-first-knowledge-identity-and-experiment-sequencing.md).
A second refinement
([protected-oracle rationale](phase-02-roadmap-refinement-protected-oracle.md))
— sequencing **adopted by owner decision, 2026-12-13**
(`planning/prompts/011-stage-2.3-final-corrective-amendment-and-implementation.md`
§1) — inserts candidate Stage 2.4a and names ShinyLab as Stage 2.6's
candidate consumer. Adoption fixes the *sequence*, not the detail:
Stage 2.4a still requires its own future focused implementation plan,
independently reviewed and separately authorised before BUILD, and
ShinyLab's selection remains conditional on demonstrated technical
feasibility — neither is implemented or further authorised by this
adoption.
