# Stage 2.3 focused plan — Deterministic integrity and drift

**Status: Prepared, not authorised.** This is a focused requirements
plan, not an implementation-ready BUILD plan — it names what Stage 2.3
must address and the already-existing design it builds against, so it
can be independently reviewed before being expanded into one. Per
`AGENTS.md` §2/§11, BUILD does not start until this (or its
implementation-ready successor) is independently reviewed and
explicitly human-approved — the same gate every prior Phase 2 stage
used. Prepared as part of Stage 2.2's closeout handoff; Stage 2.2's
own completion (owner confirmation, then merge) is independent of
whether this plan is later approved, amended or deferred.

## 1. Objective and baseline

Per `planning/ROADMAP.md`'s Stage 2.3 row: "Add contract-tested CI for
IDs, references, source revisions, evidence integrity and
change-to-claim impact." Exit demonstration: "Seeded mechanical faults
fail; source changes flag relevant claims; no automatic semantic
verdict." This stage **builds**, it does not **design** — the
knowledge-API interfaces for `related()` and `impacted()` are already
fully specified in `planning/phase-02-knowledge-api-design.md` §3f,
§4; this plan does not redesign them, only scopes their Stage 2.3
build and the integrity-checking work the native adapter still lacks.

**Known gaps this stage must close, each already confirmed real by
independent review, not hypothetical:**

1. **Native-register identity/reference integrity**
   (`planning/phase-02-planning-review.md` §10, carried forward
   through Stage 2.1's and Stage 2.2's own closeouts unresolved):
   `get()`/`find()` cannot currently detect two native compat-register
   records sharing an ID, or a dangling `resolved_into`/`resolves`
   reference, because Ledgerkit's own register has no CI validation
   of its own to rely on — the knowledge API was relying on a safety
   net that was already independently confirmed absent.
2. **`related(id)`/`impacted(changes)` do not exist yet.** Both are
   fully specified (§3f, §4 of the knowledge API design) but
   deliberately deferred past Stage 2.2, which ships `get`/`find`
   only.
3. **A latent precedence defect in the pinned `native_adapter.py`**
   (`axiom-dev#9`, found during Stage 2.2's closeout, explicitly
   accepted as deferred rather than blocking Stage 2.2): a detected
   scope-manifest conflict is silently discarded as `UNCERTAIN`
   instead of surfaced as `CONTESTED` when reviewer metadata happens
   to be missing. Confirmed latent against Ledgerkit's real data
   today, but a real correctness defect — this stage's own
   `translate()` work is the natural place to fix it, since Stage 2.3
   already touches that function's precedence rules for the new
   integrity checks.
4. **No deterministic CI gate exists for any of the above.** Stage
   2.2's own `ci-required` gate (Axiom Dev's own repository) and
   Ledgerkit's `unittest` suite both pass today without ever
   exercising identity/reference integrity on real data.

## 2. Scope

**In scope:**

- Implement native-register identity integrity checking: duplicate ID
  detection across a register's files, confirmed by a seeded-fault
  test (two real-shaped fixture files sharing an ID must fail a
  deterministic check, not merely "be weird" in output).
- Implement dangling-reference detection for `resolved_into`/`resolves`
  and the `implementation[]`/`tests[]` `path:symbol` convention
  (building on, not replacing, the existing `unresolved_reference`
  shape-only diagnostic from Stage 2.2's §3f) — a reference to a
  nonexistent claim ID or a malformed path must be caught
  deterministically, not silently treated as absent evidence.
- Build `related(id) -> list[Claim]` and `impacted(changes) ->
  list[ImpactReport]` exactly against §3f/§4's existing interface —
  this plan does not change that interface. `impacted()`'s own
  explicit non-goal (no automatic semantic verdict; it is a worklist,
  not a correctness check) carries over unchanged from the design.
- Wire the above into a deterministic CI gate, analogous to Axiom
  Dev's own `ci-required` aggregate gate
  (`.github/scripts/ci_required_gate.py`) — seeded mechanical faults
  (duplicate ID, dangling reference, a source revision bump with no
  corresponding claim re-review) must fail it; a legitimate claim
  update must not.
- Fix `axiom-dev#9`'s precedence defect in `native_adapter.py`'s
  `translate()`, with a regression test demonstrating the corrected
  precedence (scope-conflict checked before, not after, the
  reviewer-metadata gate) — scoped narrowly to that one precedence
  bug, not a broader rewrite of `translate()`.
- Negative/seeded-fault tests for every integrity check above, mirrored
  on Axiom Dev's own synthetic fixtures first (no live Ledgerkit
  checkout required for Axiom Dev's own BUILD, same pattern as Stage
  2.2 PR 2a), then independently re-verified against Ledgerkit's real
  register once that library ships, the same two-PR pattern Stage 2.2
  used.

**Out of scope, explicitly, this stage:**

- Any automatic semantic verdict on whether a flagged change actually
  broke compatibility — `impacted()` flags, a human/agent judges, per
  the design's own already-settled position.
- Fixing EC-022 or any other Ledgerkit accounting defect — unrelated
  to this stage's integrity-checking purpose.
- Any claim of improved development effectiveness from drift
  detection — this stage demonstrates the mechanism catches seeded
  faults; Stage 2.4 is where it runs against a real, uncontrived
  change.
- A hosted service, graph database, automatic claim generator or
  embeddings-based `find()` — unchanged complexity-budget discipline
  from every prior stage.

## 3. Interfaces

`related(id)` and `impacted(changes)` exactly as
`planning/phase-02-knowledge-api-design.md` §3f/§4 already specify,
including `impacted()`'s existing non-goals (§4's explicit statement
that it trusts the caller's change list and does not itself decide
whether a change is legitimate). This plan adds no new public
interface beyond those two functions plus the CI gate's own pass/fail
contract.

## 4. Acceptance criteria (to be made concrete at BUILD-readiness time)

Drafted here as requirements this stage's eventual implementation-ready
plan must make concrete with named fixtures, the same discipline Stage
2.2's own plan applied (`planning/phase-02-stage-2.2-plan.md` §4):

1. A duplicate-ID seeded fault fails the CI gate deterministically.
2. A dangling `resolved_into`/`resolves` reference and a malformed
   `implementation[]`/`tests[]` entry are both caught, with named,
   distinct diagnostics, not a generic failure.
3. `related()`/`impacted()` match the design's own required test
   cases (§3f/§4) exactly — this plan does not re-specify them.
4. `axiom-dev#9`'s fix is demonstrated by a regression test showing
   `CONTESTED` now correctly takes precedence over the reviewer-
   metadata-missing `UNCERTAIN` case, with no change to any other
   `translate()` behaviour (a differential test against Stage 2.2's
   own existing `translate()` test suite, confirming no regression).
5. Independent review and a fresh-context acceptance test, at
   whatever isolation level is actually achievable, disclosed
   honestly rather than asserted as stronger than it is (`AGENTS.md`
   §6) — the same standard Stage 2.2's own closeout applied to itself.
6. No automatic semantic verdict is produced anywhere in the
   implementation — re-checked against the real code, not just the
   design, the same way Stage 2.2's §4 criterion 5 was re-checked.

## 5. Approval gates

1. This plan, expanded into an implementation-ready BUILD plan with
   concrete fixtures per §4 above, independently reviewed and
   explicitly human-approved, before BUILD starts — not granted by
   this document's own existence (`AGENTS.md` §2, §11).
2. Two-PR split likely repeats Stage 2.2's pattern (Axiom Dev's
   reusable library first; Ledgerkit's real-data verification second,
   gated on the first merging) — to be confirmed at BUILD-readiness
   time, not pre-decided here.
3. Stage 2.3 is marked Completed in `planning/ROADMAP.md` only after
   independent acceptance criteria are demonstrated and the repository
   owner explicitly confirms, per `docs/development-lifecycle.md`'s
   phase-acceptance procedure — the same gate Stage 2.1 and Stage 2.2
   both used.

**Expanded, 2026-12-13**, into an implementation-ready successor:
[`planning/phase-02-stage-2.3-implementation-plan.md`](phase-02-stage-2.3-implementation-plan.md)
names concrete functions, files, fixtures and acceptance criteria
against this plan's own requirements — this document is preserved
unchanged as the historical requirements record, per this project's
convention of expanding rather than rewriting a plan in place.

Next: the implementation-ready successor above, requiring its own
independent review before BUILD; [Stage 2.2 archive](archive/phase-02-stage-2.2/README.md);
[active roadmap](ROADMAP.md).
