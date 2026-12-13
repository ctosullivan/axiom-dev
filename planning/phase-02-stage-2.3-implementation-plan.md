# Stage 2.3 implementation-ready plan — Deterministic integrity and drift

**Status: Implementation-ready, not authorised.** Expands
`planning/phase-02-stage-2.3-plan.md` (the requirements-level plan,
unchanged, preserved as historical record — see its own updated
"Next" pointer) into the concrete form `AGENTS.md` §2/§11 require
before BUILD starts: named functions/files, concrete fixtures,
acceptance criteria with explicit verification method and failure
condition. **This plan does not itself authorise BUILD.** Independent
review and explicit human approval remain required, the same gate
every prior Phase 2 stage used. Authorised by
`planning/prompts/009-repository-reconciliation-roadmap-refinement-stage-2.3-planning.md`.
Explicitly **not** the protected-oracle project
(`planning/phase-02-stage-2.4a-protected-oracle-design.md`) — that is
a different problem (authority over the record), this is the
originally-scoped one (mechanical correctness of the record).

## 1. Baseline

**Exact current implementation** (`src/axiom_knowledge/`, this
repository's `main` at commit `58b680c896b9dd6f4e98bcdd65db2807079260e8`):

| File | Lines | Current responsibility |
|---|---|---|
| `api.py` | 200 | `get`/`find`, `task_start`/`task_accepted`, `_record_to_result` |
| `native_adapter.py` | 375 | `load_register` (incl. partial duplicate-ID handling, below), `get_native`, `translate`, `extract_unresolved_references` |
| `discovery.py` | 96 | repo-root/register-root resolution |
| `scope_manifest.py` | 144 | the five-check scope gate |
| `events.py` | 70 | JSONL event logging |
| `errors.py` | 46 | `RepositoryNotFoundError`, `RegisterNotFoundError`, `NotFoundError`, `MalformedError`, `InvalidQueryError` |
| `cli.py` / `__main__.py` | 109 / 11 | CLI wrapper |

Existing test coverage: 173 tests under `tests/` (`PYTHONPATH=src
python3 -m unittest discover -s tests -v`), of which 32 are in
`tests/test_axiom_knowledge_native_adapter.py`; fixtures are built
programmatically per-test via `tests/axiom_knowledge_support.py`'s
`make_repo`/`write_claim`/`write_scope_manifest` helpers into a fresh
`tempfile.TemporaryDirectory()`, never static files — this plan's new
tests follow the same convention, extending that support module, not
introducing a parallel one.

**Already partially present — do not re-implement, extend.**
`native_adapter.RegisterIndex` (lines 49–56) already carries
`duplicate_ids: dict[str, list[str]]`, populated by `load_register`
(lines 115–122): when a second file claims an `id` already seen, both
paths are recorded and the id is **removed from `records`**. `get_native`
(lines 138–140) already raises `MalformedError` naming both paths **if
that exact id is looked up directly**. **The actual gap**: `find()`
(`api.py` lines 156–172) reads straight from `index.records`, which no
longer contains the duplicated id at all once `load_register` has
dropped it — a duplicate ID currently **disappears from `find()`
silently** instead of failing closed; nothing today scans the whole
register and fails CI on a duplicate existing anywhere, independent of
whether a caller happens to `get()` that exact id. This is the
mechanical integrity gap stage 2.3 must close, not a design dispute —
distinct from the dangling-`resolved_into`/`resolves` gap, which has
**no existing handling at all** (not even partial).

**Known defects, confirmed, carried forward unchanged:**

- `axiom-dev#9` — `native_adapter.py` `translate()`, lines 310–324: when
  `status in ("verified", "final")` and `reviewer_gate_ok` is `False`
  (missing `verified_by`/`verified_date`), the function returns
  `UNCERTAIN` at line 312–324 **before** line 326's
  `scope_outcome.status == "conflict"` check is ever reached — a real,
  detected scope-manifest conflict is silently discarded whenever
  reviewer metadata also happens to be missing. Confirmed latent
  against Ledgerkit's real register (both real `verified` claims carry
  `verified_by`/`verified_date`, so the vulnerable branch is never hit
  today), not actively triggered — §3 below is the narrow fix.
- Native-register identity/reference integrity
  (`planning/phase-02-planning-review.md` §10) — above.
- `related()`/`impacted()` do not exist — §5 below.

**Outstanding verification qualifications carried from Stage 2.2's
closeout, unchanged by this plan:** the fresh-context acceptance test
achieved best-effort, not strict, isolation; improved development
effectiveness remains unproven; neither qualification is this stage's
to resolve.

## 2. Scope

**In scope — four independent, separately testable pieces:**

1. **Native-register identity/reference integrity** — a whole-register
   scan, distinct from per-id lookup (§4).
2. **`related(id)`/`impacted(changes)`** — build against the existing,
   unchanged interface design (§5).
3. **`axiom-dev#9`'s fix** — the narrow `translate()` precedence
   correction (§3).
4. **A deterministic CI gate** wiring all three into
   `.github/workflows/deterministic-checks.yml` (§6).

**Proposed new/changed files:**

- `src/axiom_knowledge/integrity.py` (**new**) — whole-register
  identity/reference-integrity scan (§4). Kept separate from
  `native_adapter.py` because it operates on a `RegisterIndex` as a
  whole (cross-record checks), not on one record at a time, which is
  every existing function in that module's actual shape.
- `src/axiom_knowledge/api.py` (**changed**) — add `related(repo_root,
  claim_id, task_id=None)` and `impacted(repo_root, changes,
  task_id=None)`, following `get`/`find`'s existing structure (resolve
  repo/register root, load index, do the work, log an event, return).
- `src/axiom_knowledge/native_adapter.py` (**changed**) — reorder
  `translate()`'s precedence (§3); no other behaviour changes.
- `src/axiom_knowledge/errors.py` (**changed**) — add
  `InvalidChangeSpecError` (`impacted()`'s malformed-request case,
  design §4) and `DuplicateIdError`/`DanglingReferenceError` if the CI
  gate's own script (not the library) needs named exceptions distinct
  from its dict-shaped diagnostic output — to be settled at BUILD time
  against which shape a seeded-fault test actually needs, not
  pre-decided here as a speculative addition.
- `.github/scripts/ci_integrity_gate.py` (**new**) — the register-wide
  seeded-fault gate (§6), analogous in structure to the existing
  `.github/scripts/ci_required_gate.py`, but checking register
  content, not aggregating other jobs' pass/fail.
- `tests/axiom_knowledge_support.py` (**changed**) — add
  `write_duplicate_claim`, `write_dangling_reference_claim`, and a
  Git-diff-change-record builder helper for `impacted()` tests,
  following the existing `write_claim`/`write_scope_manifest` pattern
  exactly.
- `contracts/axiom-knowledge-register-integrity.md` (**new**,
  proposed) — per `AGENTS.md` §7's own placement table ("Required
  behaviour" lives in `contracts/`), this is the first behaviour this
  module gains that is genuinely contract-governed (a seeded fault
  **must** fail CI) rather than merely implemented; written during
  BUILD against the concrete fixtures below, not drafted speculatively
  here. **Not in `schemas/governed-documents.txt`** until it exists
  and is reviewed — adding it prematurely would fail the validator
  closed against a file that doesn't exist yet.

**Dependencies:** none beyond what `src/axiom_knowledge/` already
requires (PyYAML). No new runtime dependency.

**Explicit non-goals, unchanged from the requirements plan:** no
automatic semantic verdict anywhere in `impacted()`'s output; no fix
to EC-022 or any other Ledgerkit accounting defect; no claim of
improved development effectiveness; no graph database, embeddings, or
hosted service.

**Compatibility requirement:** every existing `get`/`find` test (173
current) must continue passing unchanged — this stage adds behaviour,
it does not change `get`/`find`'s existing contract. `translate()`'s
fix (§3) must not change any of the 32 existing native-adapter tests'
expected results, confirmed by a differential run of the full existing
suite before and after (design §6's own test 4 requirement, restated
here as a compatibility gate).

## 3. Issue #9 — precedence fix

**Reproduction** (direct, against current `main`, not assumed): a
claim with `native.status: "verified"`, no `verified_by`/`verified_date`,
and a scope manifest whose `source_pin` contradicts the native record's
`upstream.compatibility_target` (triggering `scope_outcome.status ==
"conflict"` per `scope_manifest.py`) produces `derived.status:
UNCERTAIN` today — confirmed by reading `translate()`'s control flow
directly (§1 above): the `reviewer_gate_ok` check at line 311–324
returns before line 326 is ever reached.

**Fix, narrowly scoped:** move the `scope_outcome.status == "conflict"`
check (currently lines 326–335) to **before** the `reviewer_gate_ok`
check (currently lines 311–324), both still inside the `status in
("verified", "final")` branch, both still **after** the top-level
`_find_conflicting_evidence` check (lines 250–260) and the
`relationship_gap` check (lines 262–282) — neither of which changes,
since a genuine evidence conflict or an unrecognised relationship
value are each already a stronger, more specific signal than a scope
conflict, and this fix does not reorder *those* precedences, only the
one named in the issue. Resulting precedence inside the
`verified`/`final` branch: scope conflict → reviewer-metadata missing →
scope passes → scope absent (unchanged final fallback).

**Regression test** (new, in
`tests/test_axiom_knowledge_native_adapter.py`): a claim with
`verified_by`/`verified_date` both absent **and** a scope manifest
producing `scope_outcome.status == "conflict"` must return
`derived.status: CONTESTED` with `status_basis` naming the conflict
reason — not `UNCERTAIN`. A second test confirms the **unchanged**
case: the same missing-reviewer-metadata claim with **no** scope
manifest (`scope_outcome is None`) still returns `UNCERTAIN`, exactly
as today — proving the fix is additive, not a blanket precedence
inversion.

**Differential test, per §2's compatibility requirement:** run the
full existing 32-test native-adapter suite before and after the fix
and confirm every existing assertion's result is unchanged — only the
new tests above introduce new expected values.

## 4. Identity and reference integrity

**4.1 — Duplicate ID, whole-register.** New function
`integrity.check_duplicate_ids(index: RegisterIndex) ->
list[dict]`, reading `index.duplicate_ids` (already populated by
`load_register`, §1) and returning one diagnostic per duplicated id
naming every contributing file path — **not** a new scan;
`load_register` already does the scanning work, this function exposes
it as a named, independently callable integrity check rather than a
side effect only `get()` partially surfaces. `find()` is changed to
also consult this (or to simply never special-case duplicates out of
its result silently — exact mechanism decided at BUILD time against
whichever is the smaller diff) so a duplicate id is visible to a
`find()`-based scan, not only to a `get()` of its exact id.

**4.2 — Dangling `resolved_into`/`resolves`, both directions.**
**Corrected after independent (Codex) review of this plan's first
draft** — a real, confirmed gap, not a restatement: scanning only
records with `resolved_into` set misses a record that declares only
`resolves` (pointing backward at a claimed predecessor) with no
corresponding forward link anywhere, and misses a `resolved_into`
target whose own `resolved_into` (not `resolves`) is checked instead
of the reverse — the original draft's single-direction algorithm would
have **passed** both of these broken shapes, silently. New function
`integrity.check_dangling_relationships(index: RegisterIndex) ->
list[dict]` now scans **both** fields symmetrically:

- For every record with `resolved_into` set: confirm the named target
  id exists in `index.records`, **and** that target's own `resolves`
  field names the source record back.
- For every record with `resolves` set: confirm the named target id
  exists in `index.records`, **and** that target's own `resolved_into`
  field names this record back.

Either direction's failure (missing target, or target exists but
doesn't reciprocate) produces a dangling/non-reciprocal diagnostic —
mirroring the default-schema contract test already specified,
`planning/phase-02-knowledge-api-design.md` §6: "`resolved_into` set
without a reciprocal `resolves`," now applied in both directions, not
only the forward one that test's own name happens to state first.
Distinct from the shape-only `unresolved_reference` diagnostic
`extract_unresolved_references` already produces for
`implementation[]`/`tests[]`.

**4.3 — Malformed `implementation[]`/`tests[]` entries.** Already
covered by the existing `extract_unresolved_references` (shape-only)
— this stage adds the **existence** check `impacted()` itself needs
(§5), which is where "does this path actually exist in the consumer
repository at the revision being checked" belongs, per the knowledge-
API design's own placement (§3f: "produces an `unresolved_reference`
diagnostic," distinct from an impact finding). No separate function
needed beyond what §5 already builds.

**4.4 — Required source-revision information.** `upstream.compatibility_target`
must be present and non-`"latest"` for any record not `kind:
unexplained_mismatch` (mirrors the native schema's own documented
convention, `dev-docs/compat-register/schema.md` — mechanised here for
the first time, same honesty requirement the knowledge-API design
already applies to a different field, §6: "Axiom would be the first
mechanical enforcement of it, not a reuse of an existing gate").

**Concrete seeded-fault fixtures** (Axiom Dev's own synthetic
fixtures first, via `tests/axiom_knowledge_support.py`, no live
Ledgerkit checkout required for this PR — same pattern as Stage 2.2's
PR 2a):

- `write_duplicate_claim(repo, "LK-COMPAT-X-001")` twice, writing two
  distinct files both declaring that id → `check_duplicate_ids` returns
  exactly one diagnostic naming both paths; `find("LK-COMPAT-X-001")`
  (or a broad substring query matching it) does not silently omit it.
- `write_claim(..., resolved_into="LK-COMPAT-X-002")` where
  `LK-COMPAT-X-002` is never written → `check_dangling_relationships`
  flags it as dangling (forward direction, target does not exist).
- `write_claim("LK-COMPAT-X-003", resolved_into="LK-COMPAT-X-004")`
  plus `write_claim("LK-COMPAT-X-004")` **without** setting its
  `resolves` field back → flagged as non-reciprocal (forward
  direction, target exists, reciprocal missing).
- **Reverse-direction, missing target** (new, closing the P2 finding
  above): `write_claim("LK-COMPAT-X-005", resolves="LK-COMPAT-X-006")`
  where `LK-COMPAT-X-006` is never written anywhere → flagged as
  dangling in the reverse direction — the original single-direction
  algorithm would have passed this silently.
- **Reverse-direction, non-reciprocal** (new, same finding):
  `write_claim("LK-COMPAT-X-007", resolves="LK-COMPAT-X-008")` plus
  `write_claim("LK-COMPAT-X-008")` **without** setting its own
  `resolved_into` field back to `LK-COMPAT-X-007` → flagged as
  non-reciprocal in the reverse direction.
- A legitimate reciprocal pair (`resolved_into`/`resolves` both set
  correctly on both records) → **no** diagnostic — the
  negative-of-the-negative case, confirming the check doesn't flag
  correct data in either direction.

## 5. Knowledge API — `related()`/`impacted()`

Built exactly against `planning/phase-02-knowledge-api-design.md`
§3f/§4, which already fully specifies both functions' input/output
shape, every per-change-type semantic rule (`modified`/`deleted`/
`renamed`/`added`/`upstream:<project>`'s two-case rule), the
`unresolved_reference` vs. `InvalidChangeSpec` distinction, and the
full required negative-fixture set (§6 of that document, reproduced
below as this plan's own acceptance criteria rather than restated
differently). **This plan does not redesign any of it** — three
rounds of native Codex review already found and fixed real defects in
that design (the `compatibility_target`-vs-consumer-revision
confusion, the upstream two-case rule, the scope-manifest exemption
scoping), confirmed by `planning/phase-02-planning-review.md`; treating
it as settled, not reopening settled questions, is the correct
discipline here, not a shortcut.

**`related(repo_root, claim_id, task_id=None) -> list[dict]`**: follows
only explicit `related`/`resolved_into`/`resolves` links on the
record itself (design §4) — implemented as a thin wrapper reading
those three fields off the native record already loaded by `get_native`,
returning each linked id's own `get()`-shaped result, with `dangling:
true` on any entry §4.2's integrity check would also flag. Raises
`NotFoundError` if `claim_id` itself doesn't exist (matching `get`'s
own existing error).

**`impacted(repo_root, changes, task_id=None) -> list[dict]`**: takes
the Git-derived change-record list exactly as design §4 specifies
(`base`/`head`/`path`/`change_type`/`old_path`), resolves every
record's `implementation[]`/`tests[]`/`evidence[].ref` against the
**consumer-repository revision** (never `compatibility_target` — the
exact confusion design §3f's own revision history already corrected,
restated here as a requirement this implementation must get right the
first time, not rediscover). Input validation raises
`InvalidChangeSpecError` for a record missing `base`/`head`, or
`change_type: renamed` missing `old_path` — structural defects in the
caller's request, never silently treated as "no impact."

**Required negative/regression fixtures**, by name, reproduced from
design §6 (not re-specified, only listed so this plan's acceptance
criteria, §7 below, can cite them directly):

1. Modified referenced implementation file → flagged, citing the
   `implementation[]` entry.
2. Modified/deleted referenced test → flagged, citing `tests[]` (the
   design's own "genuinely new case" — no prior revision's extraction
   considered `tests[]` at all).
3. Changed referenced evidence → flagged, same treatment.
4. Source rename → flagged against `old_path`.
5. Source deletion → flagged, reason `"source deleted"`, no status
   implied.
6. Upstream revision change, not-yet-bumped case → flagged.
7. Upstream revision change, just-bumped-with-stale-manifest case →
   flagged (the two-case rule, design §4, both cases required).
8. Upstream revision change, already-current, no manifest or
   current manifest → **not** flagged (the one genuinely unflagged
   sub-case of the upstream rule — a boundary test, not an oversight).
9. Unrelated change (no claim references the changed path) → `[]`.
10. Invalid/unresolved reference on a claim's own record →
    `unresolved_reference` diagnostic, not a crash, not silent
    dropping.
11. `InvalidChangeSpec` for a structurally malformed change record.
12. `impacted([])` → `[]`, not an error.

## 6. CI integration

**New job** `register-integrity-tests` in
`.github/workflows/deterministic-checks.yml`, running
`.github/scripts/ci_integrity_gate.py` against Axiom Dev's own
synthetic fixtures (§4's seeded faults) — added to `ci-required`'s
`needs:` list, **and** to `REQUIRED_JOBS` in
`.github/scripts/ci_required_gate.py`, which a dedicated existing test
(`.github/scripts/tests/test_ci_required_gate.py`) already asserts
stays in sync with the workflow YAML's `needs:` — this stage's own new
job is exercised by that existing regression test automatically, not
by a new one.

**Failure behaviour:** any seeded fault (§4's four fixtures) **fails**
the job; the legitimate-reciprocal-pair fixture (§4's fourth case)
**passes** it — both directions required, matching
`.github/scripts/test_ci_required_gate.py`'s own existing discipline
of testing both "fails when it should" and "doesn't fail when it
shouldn't."

**Verification against the exact candidate revision:** the gate reads
the register at the checked-out commit, the same way every other job
in this workflow already does (no new revision-pinning mechanism
needed — this is ordinary CI, not the protected-oracle problem §2's
header explicitly distinguishes this stage from).

**Mechanically enforced vs. procedural, stated explicitly per
`AGENTS.md` §14's existing distinction**: once added to `ci-required`'s
aggregate and `REQUIRED_JOBS`, this new check is gated by the
**already-confirmed-active** ruleset (`27827763`,
`docs/ci-enforcement-setup.md`) the same way the four existing jobs
already are — no separate branch-protection configuration step is
needed for *this* stage, because `ci-required` itself is already the
mechanically required check and this is one more job feeding it.
**Still not oracle independence** (§2's own header) — this gate's
workflow file lives in this same repository, same as every other job
today; that is the correct, proportionate level for Axiom Dev's own
mechanical-integrity checks, which have no untrusted-candidate threat
model, per `planning/phase-02-stage-2.4a-protected-oracle-design.md`
§11's own non-goal statement.

## 7. Acceptance criteria

Each states the requirement, starting fixture, independently
established expected outcome, verification method, required evidence,
and failure condition — per the authorising prompt's own format.
**AC1–AC16, AC19–AC20 are behavioural** (a specific code output,
independently runnable and falsifiable without interpretation);
**AC17–AC18, AC21 are process criteria** (that a review/acceptance-test/
integration activity actually happened, and was disclosed honestly) —
a materially different kind of check, noted explicitly per independent
review of this plan's first draft, which found the distinction worth
naming rather than leaving both kinds in one undifferentiated table.
AC19–AC21 were added after that same review round and native Codex
review found two further, independent, genuine gaps — see §4.2 and §8
for what each actually closes.

| # | Requirement | Starting fixture | Expected outcome | Verification method | Evidence | Failure condition |
|---|---|---|---|---|---|---|
| AC1 | Duplicate ID fails closed, register-wide | Two files declaring the same id (§4, fixture 1) | `check_duplicate_ids` returns one diagnostic naming both paths; `find()` does not silently omit the id | Unit test + CI job run | Test output, CI log for the new job | Diagnostic missing, or `find()` still silently drops the id |
| AC2 | Dangling `resolved_into` detected, forward direction | `resolved_into` naming a nonexistent id (§4, fixture 2) | Flagged as dangling (target absent) | Unit test | Test output | Not flagged, or flagged as the wrong diagnostic kind |
| AC3 | Non-reciprocal `resolved_into`/`resolves` detected, forward direction | Target exists but doesn't reciprocate (§4, fixture 3) | Flagged as non-reciprocal | Unit test | Test output | Not flagged |
| AC4 | Legitimate reciprocal pair not flagged | Correct `resolved_into`/`resolves` pair on both records | No diagnostic | Unit test | Test output | False positive on correct data |
| AC5 | `axiom-dev#9` fixed | Missing reviewer metadata + scope conflict (§3) | `derived.status: CONTESTED`, reason naming the conflict | Unit test | Test output | Still returns `UNCERTAIN`, or returns `CONTESTED` for the wrong reason |
| AC6 | Fix is additive, not a blanket inversion | Missing reviewer metadata, no scope manifest | `derived.status: UNCERTAIN`, unchanged | Unit test | Test output | Behaviour changed from pre-fix |
| AC7 | No regression in existing `translate()` behaviour | Full existing 32-test native-adapter suite | Every existing assertion unchanged | Differential test run, before/after | Before/after test output diff | Any existing test's expected result changes |
| AC8 | `related()` follows only explicit links | A record with `related`/`resolved_into`/`resolves` set | Returns exactly those linked claims' `get()`-shaped results, `dangling: true` where applicable | Unit test | Test output | Transitive/inferred links appear, or a dangling link has no marker |
| AC9 | `related()` on a nonexistent id | `claim_id` absent from register | `NotFoundError` | Unit test | Test output | Silent empty result or wrong exception |
| AC10 | `impacted()` modified/deleted/renamed/added cases | Design §6's 12 named fixtures (§5 above) | Exactly the named flag/no-flag outcome per fixture | Unit test per fixture | Test output per fixture | Any fixture's outcome diverges from design §4/§6 |
| AC11 | `impacted()` upstream two-case rule, both directions | Design §6 fixtures 6–8 (§5 above) | Not-yet-bumped flagged; just-bumped-stale-manifest flagged; already-current not flagged | Unit test per case | Test output per case | Either flagged case silently unflagged, or the unflagged boundary case wrongly flagged |
| AC12 | `InvalidChangeSpec` for malformed input | Change record missing `base`/`head`, or `renamed` missing `old_path` | `InvalidChangeSpecError` raised | Unit test | Test output | Silently accepted or wrong exception |
| AC13 | `impacted([])` is not an error | Empty change list | `[]` | Unit test | Test output | Exception raised |
| AC14 | No automatic semantic verdict anywhere | Full `impacted()`/`related()` output across all fixtures above | No field asserts correctness/incorrectness, only possible-impact/relationship facts | Code inspection + test-output review | Independent reviewer's direct inspection of returned dict shapes | Any output field implies a correctness judgement |
| AC15 | CI gate fails on seeded faults, passes on correct data | AC1–AC4's fixtures, run through `ci_integrity_gate.py` | Fails on AC1–AC3's fixtures; passes on AC4's | CI job execution, both directions | CI job log | Gate passes a seeded fault, or fails correct data |
| AC16 | `ci-required` aggregate stays in sync | New job added to workflow `needs:` and `REQUIRED_JOBS` | Existing sync test passes | `test_ci_required_gate.py` | CI log | Existing sync test fails, or was not re-run |
| AC17 | Independent review, isolation disclosed honestly | This plan + implementation PR | Fresh-context (or stronger) review performed, isolation level named, not overstated | Independent review dispatch | Review report naming its own isolation level | Review skipped, or isolation overstated |
| AC18 | Fresh-context acceptance test, same discipline as Stage 2.2 | The merged implementation | A fresh-context pass retrieves `related`/`impacted` results and independently confirms them against the real records | Fresh-context dispatch + independent verifier | Dispatch transcript/report | Isolation claimed stronger than achieved |
| AC19 | Dangling `resolves`, reverse direction, missing target — **added after independent (Codex) review** | `resolves` naming a nonexistent id, no corresponding `resolved_into` anywhere (§4, new fixture 5) | Flagged as dangling (reverse direction) | Unit test | Test output | Not flagged — this is exactly the shape the original single-direction algorithm would have passed silently |
| AC20 | Non-reciprocal `resolves`, reverse direction — **added after independent (Codex) review** | Target exists but its own `resolved_into` doesn't point back (§4, new fixture 6) | Flagged as non-reciprocal (reverse direction) | Unit test | Test output | Not flagged |
| AC21 | Consumer-side CI enforcement actually wired into Ledgerkit — **added after independent (Codex) review** | PR 2b-equivalent's real Ledgerkit integration (§8) | Ledgerkit's own CI runs the integrity/drift gate against its real register, not only a library re-verification; a seeded real-shaped fault fails it | PR 2b's own CI run against a disposable seeded-fault branch (never on Ledgerkit's real `main`) | CI log from the disposable branch, reverted before merge | Ledgerkit's CI remains unchanged by this stage, or the seeded fault is demonstrated only in Axiom Dev's own fixtures |

## 8. Delivery sequence

**Two-PR pattern, confirmed appropriate, continuing Stage 2.2's own
precedent** (the requirements plan's §5 left this "to be confirmed at
BUILD-readiness time" — confirmed here):

1. **PR 2a-equivalent — Axiom Dev library.** §3 (issue #9 fix), §4
   (integrity functions), §5 (`related`/`impacted`), §6 (CI gate), all
   against Axiom Dev's own synthetic fixtures only — **no live
   Ledgerkit checkout required**, exactly Stage 2.2 PR 2a's pattern.
   Deliverable: a mergeable, independently reviewed Axiom Dev PR with
   AC1–AC16 demonstrated on synthetic data.
2. **PR 2b-equivalent — Ledgerkit consumer verification, AND consumer-
   side CI enforcement.** **Corrected after independent (Codex) review
   of this plan's first draft**: the original wording only required
   *re-verifying the library against real data* — which, as written,
   could be satisfied without ever installing the integrity/drift
   check into Ledgerkit's own CI, leaving a real future duplicate ID,
   dangling reference, or unreconciled source-revision bump in
   Ledgerkit free to pass Ledgerkit's existing test suite unchanged.
   This directly contradicted `planning/phase-02-template.md` §2.3's
   own exit requirement ("Demonstrate CI on the consuming Ledgerkit
   integration, not only fixtures in Axiom Dev") and the requirements
   plan's own "no deterministic CI gate exists... on real data" framing
   (`planning/phase-02-stage-2.3-plan.md` §1.4) — an omission, not a
   deliberate narrowing this plan was authorised to make. **Fixed**:
   PR 2b-equivalent must, once PR 2a merges and Axiom Dev's own pinned
   revision is bumped (mirroring `PINNED-REVISION.md`'s existing
   convention):
   - Independently re-verify §4's integrity checks and §5's
     `related`/`impacted` against Ledgerkit's real compat-register —
     confirming, for instance, that the real register's existing
     `LK-DIV-INCLUDE-001`/`LK-DIV-INCLUDE-002` and
     `LK-MISMATCH-*`/resolution pairs (if any carry `resolved_into`)
     are not flagged as dangling, and that a real historical Ledgerkit
     commit touching a real claim's `implementation[]` path produces
     the expected `impacted()` flag (AC17/AC18, unchanged).
   - **Actually wire the integrity/drift CI gate into Ledgerkit's own
     CI workflow** — not merely a library-level re-verification run
     from outside it — demonstrated by a disposable Ledgerkit branch
     seeding a real-shaped fault (a genuine duplicate id or dangling
     reference added to a throwaway copy of a real register file) and
     observing Ledgerkit's own CI fail on it, then removing the
     fixture before merge, the same negative-fixture discipline
     `docs/ci-enforcement-setup.md` already requires for Axiom Dev's
     own `ci-required` gate. **Never introduced on Ledgerkit's real
     `main`** (AC21).

This plan **does not execute either PR** — both require independent
review and explicit human approval first (§9).

## 9. Approval gates

1. This plan, independently reviewed, before PR 2a-equivalent BUILD
   starts (`AGENTS.md` §2, §11) — not granted by this document's own
   existence.
2. PR 2a-equivalent merging before PR 2b-equivalent begins — same
   dependency Stage 2.2 used.
3. Stage 2.3 marked Completed in `planning/ROADMAP.md` only after
   independent acceptance-criteria demonstration and explicit owner
   confirmation, per `docs/development-lifecycle.md`'s phase-acceptance
   procedure — the same gate Stage 2.1 and Stage 2.2 both used.

## 10. Review disposition

Native Codex review of this plan's first draft (PR #11, commit
`a73b312`) found two genuine P1/P2 defects, both fixed in this
revision, not disputed: §4.2's dangling-reference check scanned only
the `resolved_into` direction, silently passing a `resolves`-only
record with a missing or non-reciprocating target (fixed: both
directions now scanned, AC19/AC20 added); and §8's delivery sequence
could satisfy every original acceptance criterion without ever wiring
the integrity/drift gate into Ledgerkit's own CI (fixed: PR
2b-equivalent now requires that wiring, demonstrated on a disposable
branch, never on real `main`, AC21 added). Neither finding required
reopening the already-settled `related()`/`impacted()` interface
design (§5) — both were specific to this plan's own new content.

Next: [Stage 2.3 requirements plan](phase-02-stage-2.3-plan.md) (this
plan's predecessor, preserved unchanged);
[protected-oracle design](phase-02-stage-2.4a-protected-oracle-design.md)
(a different, later increment); [active roadmap](ROADMAP.md).
