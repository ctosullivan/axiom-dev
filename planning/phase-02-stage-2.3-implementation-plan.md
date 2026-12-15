# Stage 2.3 implementation-ready plan — Deterministic integrity and drift

**Status: BUILD authorised, 2026-12-13** — **corrected, per native
Codex review, to distinguish three separate gates that an earlier
version of this status line left conflated**: (1) BUILD for
Implementation PR A is authorised
(`planning/prompts/011-stage-2.3-final-corrective-amendment-and-implementation.md`,
`planning/prompts/012-stage-2.3-implementation-authorisation.md`) —
implementation may proceed against this plan as it now stands; (2)
Implementation PR A's own **merge** is a separate, later approval,
not granted by this authorisation; (3) marking **Stage 2.3 Completed**
in `planning/ROADMAP.md` is a further, separate approval, granted only
after independent acceptance-criteria demonstration, per
`docs/development-lifecycle.md`'s phase-acceptance procedure. A fresh
session reading only this file should proceed to implement against
it, not stop to re-seek planning authorisation that has already been
given, nor treat BUILD authorisation as merge or completion approval.
Expands `planning/phase-02-stage-2.3-plan.md` (the requirements-level
plan, unchanged, preserved as historical record — see its own updated
"Next" pointer) into the concrete form `AGENTS.md` §2/§11 require
before BUILD starts: named functions/files, concrete fixtures,
acceptance criteria with explicit verification method and failure
condition. Explicitly **not** the protected-oracle project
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
| `cli.py` / `__main__.py` | 109 / 11 | CLI wrapper (argparse subcommands `get`/`find`/`task-start`/`task-accepted`; exit 0 success, 1 on any `AxiomKnowledgeError`, 2 on a malformed invocation argparse itself rejects) |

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
  today), not actively triggered — §4 below is the narrow fix.
- Native-register identity/reference integrity
  (`planning/phase-02-planning-review.md` §10) — above.
- `related()`/`impacted()` do not exist — §6 below.

**Outstanding verification qualifications carried from Stage 2.2's
closeout, unchanged by this plan:** the fresh-context acceptance test
achieved best-effort, not strict, isolation; improved development
effectiveness remains unproven; neither qualification is this stage's
to resolve.

**Ledgerkit baseline, re-inspected directly this round
(2026-12-13, `planning/prompts/010-...md`), not assumed from a prior
session's summary:**

- `main` is in sync with `origin/main` (one untracked, gitignored
  `vendor.toml` left over from CodeCompass's retirement, unrelated to
  this plan). The pinned Axiom revision
  (`dev-docs/tools/axiom_knowledge/PINNED-REVISION.md`) is commit
  `1dbb0abfdef567ec9f3d11595d5efcc0b25e9819` — Axiom Dev PR #6's merge
  commit, **not** the current `main` head. This is expected and
  correct (Stage 2.2 PR 2a's own code, which is what Ledgerkit
  installed; PR #8's later corrections were to the *migration handoff
  plan and installation instructions*, already reflected in how
  Ledgerkit actually installed it, not to `src/axiom_knowledge/`
  itself) — not a drift defect, but §11's delivery sequence must bump
  this pin to whatever Stage 2.3's own PR A merges as, per existing
  convention.
- The launcher (`dev-docs/tools/axiom_knowledge/axiom-knowledge`)
  **self-bootstraps its own dedicated virtualenv** (Python 3.13 +
  pinned PyYAML) on first invocation, gitignored, never committed,
  idempotent, and entirely independent of `pyproject.toml`
  (`dependencies = []`, confirmed unchanged, Ledgerkit's
  zero-mandatory-dependency contract genuinely intact). This directly
  answers the authorising prompt's Finding D instruction to "avoid
  adding a new runtime dependency to Ledgerkit": a
  new CI step can invoke the launcher directly on a fresh runner with
  no separate dependency-installation step of its own — the launcher
  already handles it, confirmed by reading the actual script, not
  assumed from its own comment.
- Ledgerkit's real CI (`.github/workflows/tests.yml`) is a 5-leg
  Python matrix (3.8/3.9 on `ubuntu-24.04`, 3.10–3.12 on
  `ubuntu-latest`), each running `pip install -e ".[pandas]"` then
  `python -m unittest discover -s tests -t . -v`. **No step in this
  workflow currently touches `axiom_knowledge` or the launcher at
  all** — confirmed by reading the actual workflow file, not inferred.
  `actions/checkout@v4` here uses its default `fetch-depth: 1`
  (shallow) — relevant to §8 below, since a shallow checkout would not
  have a PR's base commit available for `git diff`.
- Ledgerkit's GitHub enforcement, checked directly with an
  **admin-level** connected credential (`gh api
  repos/ctosullivan/ledgerkit --jq .permissions` reports
  `admin: true`, ruling out the permission-insufficiency ambiguity
  that applied to a weaker credential): `gh api
  repos/ctosullivan/ledgerkit/rulesets` returns an empty list `[]` —
  a successful, non-error response, not a 404/403 — meaning no
  ruleset is configured, not merely unreadable. The classic
  branch-protection endpoint still returns 404, which (as
  `docs/ci-enforcement-setup.md` already notes for Axiom Dev's own
  repository, where it 404s even with an active ruleset) does not by
  itself distinguish "no classic protection" from "protection exists
  but this endpoint doesn't surface ruleset-based protection" — but
  combined with the empty, successful ruleset list and admin-level
  access, the honest conclusion is: **Ledgerkit currently has no
  GitHub-enforced branch protection on `main` of either kind.** This
  is a material difference from Axiom Dev's own repository (which
  does have an active ruleset) — do not assume the two repositories
  share the same enforcement posture. No configuration was changed;
  this is a reconciled observation only, per this round's explicit
  non-authorisation to touch GitHub settings.
- The full real compat-register (49 live `.yaml` files directly under
  `dev-docs/compat-register/`, excluding `examples/`, which
  `load_register`'s own non-recursive glob already never descends
  into — confirmed by direct inspection, not merely cited from the
  schema's own text) was inventoried in full for §5.5 below, not
  sampled from the four files the authorising prompt named as
  examples.

## 2. Scope

**In scope — five independent, separately testable pieces** (a fifth
was added this round, Finding A's enforcement contract — see §2
authorisation history in the header):

1. **Native-register identity/reference integrity** — a whole-register
   scan, distinct from per-id lookup (§5).
2. **`related(id)`/`impacted(changes)`** — build against the existing,
   unchanged interface design (§6).
3. **`axiom-dev#9`'s fix** — the narrow `translate()` precedence
   correction (§4).
4. **An end-to-end source-drift enforcement contract** — from a
   detected `impacted()` finding to an actual CI failure, including
   disposition/waiver binding (§7, new this round).
5. **Consumer-side CI wiring**, at the correct granularity for each of
   the five enforcement levels Finding D distinguishes (§8, revised
   this round — see that section for what changed and why).

**Proposed new/changed files:**

- `src/axiom_knowledge/integrity.py` (**new**) — whole-register
  identity/reference-integrity scan (§5), plus the reference-format
  normalisation fallback (§5.5). Kept separate from `native_adapter.py`
  because it operates on a `RegisterIndex` as a whole (cross-record
  checks), not on one record at a time, which is every existing
  function in that module's actual shape.
- `src/axiom_knowledge/api.py` (**changed**) — add `related(repo_root,
  claim_id, task_id=None)` and `impacted(repo_root, changes,
  task_id=None)`, following `get`/`find`'s existing structure (resolve
  repo/register root, load index, do the work, log an event, return).
- `src/axiom_knowledge/native_adapter.py` (**changed**) — reorder
  `translate()`'s precedence (§4); no other behaviour changes.
- `src/axiom_knowledge/errors.py` (**changed**) — add
  `InvalidChangeSpecError` (`impacted()`'s malformed-request case,
  design §4).
- `src/axiom_knowledge/cli.py` (**changed**) — add a `check-drift`
  subcommand (§8.2), the **consumer-validation interface** Finding D
  asks this plan to name explicitly; no other new CLI surface.
- `tests/axiom_knowledge_support.py` (**changed**) — add
  `write_duplicate_claim`, `write_dangling_reference_claim`, a
  bare-path-with-parenthetical fixture helper (§5.5), a
  Git-diff-change-record builder helper for `impacted()` tests, and a
  real-Git-commit builder helper (`make_git_repo`, sequential `git
  init`/`add`/`commit` via `subprocess`, not merely files on disk) for
  the disposition/waiver fixtures (AC22–AC28), since §7.3's binding
  rule is defined in terms of real commit content — **extended this
  round (prompt 011) with `squash_merge_branch`/`rebase_branch`
  helpers** (real `git merge --squash`/`git rebase` invocations, AC38/
  AC39), a `diverge_base_branch` helper (an unrelated commit landing
  on the base branch after a feature branch forks, AC37), and a
  `delete_claim`/`remove_dependency_reference` helper pair for §7.4's
  base-vs-head obligation fixtures (AC42/AC43) — all composing the
  same real-Git-commit primitive, not a parallel fixture framework,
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
- `knowledge/impact-dispositions/<claim-id>.yaml` (**new, per-claim,
  created as needed during real use, not by this PR**) — the
  disposition/waiver record §7.3 specifies, mirroring
  `knowledge/scope-manifests/<claim-id>.yaml`'s existing, already-
  reviewed precedent exactly (an Axiom-owned sidecar file, never a
  change to Ledgerkit's native schema).
- **Removed from the prior draft of this plan, as over-engineering**:
  `.github/scripts/ci_integrity_gate.py`, a proposed new Axiom-Dev-side
  CI job analogous to `ci_required_gate.py`. §8 explains why this was
  wrong and what replaces it.

**Dependencies:** none beyond what `src/axiom_knowledge/` already
requires (PyYAML). No new runtime dependency — confirmed against
Ledgerkit's actual `pyproject.toml` and launcher this round (§1), not
only asserted in principle.

**Explicit non-goals, unchanged from the requirements plan:** no
automatic semantic verdict anywhere in `impacted()`'s output; no fix
to EC-022 or any other Ledgerkit accounting defect; no claim of
improved development effectiveness; no graph database, embeddings, or
hosted service; no protected-oracle infrastructure (Stage 2.4a's own
scope, not pulled forward here).

**Compatibility requirement:** every existing `get`/`find` test (173
current) must continue passing unchanged — this stage adds behaviour,
it does not change `get`/`find`'s existing contract. `translate()`'s
fix (§4) must not change any of the 32 existing native-adapter tests'
expected results, confirmed by a differential run of the full existing
suite before and after.

## 3. Requirements-to-acceptance traceability (Finding C)

Reconciled against `planning/phase-02-stage-2.3-plan.md` (the
requirements predecessor), `planning/phase-02-template.md` §2.3,
`planning/ROADMAP.md`'s Stage 2.3 row, `planning/phase-02-knowledge-api-design.md`,
and the relevant ADRs (0002 knowledge architecture, 0008 §Decision 5
on deterministic CI). No requirement below is silently narrowed from
what any of those sources already states; where this plan proposes
deferral, that is named as a deferral, not an omission.

| Requirement | Source | Enforcement status | Acceptance criteria |
|---|---|---|---|
| Schema completeness and field validity | `phase-02-template.md` §2.3 | **To be implemented**, Stage 2.3 | AC35 (`upstream.compatibility_target` presence/non-"latest") — **corrected after native Codex review**, which found this row cited a nonexistent "AC4.4"; the check itself was also unenforced until this round's §5.4 fix |
| Malformed records the native adapter already catches (bad `id`, non-mapping `upstream`/`ledgerkit`) | `native_adapter.py` lines 80–113 | **Already mechanically enforced for a direct `get()` lookup only — NOT for a register-wide scan** (`find()`, `impacted()`, or this stage's own integrity checks never saw a malformed record before this correction). **Corrected after native Codex review**, which found this row's original "already enforced, pre-existing" claim did not hold for the new whole-register scan this stage adds | Covered by existing 32-test suite for the `get()` case (unchanged); **AC34, new**, for the whole-register case |
| Duplicate IDs | ADR 0008 Decision 4; `phase-02-template.md` §2.3 | **Partially implemented** (per-id lookup only); **to be completed**, Stage 2.3 | AC1 |
| Stable identity, prohibited silent ID reuse | ADR 0008 Decision 4 (**corrected after independent review** — an earlier draft of this row cited ADR 0002 Decision 4, which is actually about the documentation-schema validator's own deferral to Stage 1.1, unrelated to identity; `knowledge-api-design.md` §2 already correctly cites ADR 0008 Decision 4 for this exact requirement, which this row now matches) | **Owner decision resolved, `planning/prompts/011-...md` §5**: detecting a claim identity change **within the current merge-base/candidate_head comparison** is in scope (§5.6, §7.4's claim-identity check, AC42/AC43) — comprehensive cross-revision Git-history traversal to detect ID reuse across *disconnected* revisions (never compared in the same run) remains explicitly deferred, not silently weakened | AC42, AC43 (within-comparison case only; see §5.6 for the deferred remainder) |
| Dangling/non-reciprocal relationships, both directions | `phase-02-knowledge-api-design.md` §6 | **To be implemented**, Stage 2.3 | AC2, AC3, AC4(a), AC19, AC20 |
| Explicit `related`-claim references, including CI-gate-side existence checking | `phase-02-knowledge-api-design.md` §4 | **To be implemented**, Stage 2.3 | AC8, AC9 (API read-time behaviour); **AC36, new** (the register-wide gate's own existence check — **corrected after native Codex review**, which found `check-drift` never scanned `related:` links at all, so `related()`'s own `dangling: true` marker could never make CI fail) |
| Resolvable local source/evidence references, including the real register's actual reference formats, enforced unconditionally | `phase-02-knowledge-api-design.md` §3f; Finding B; prompt 011's Finding 4 | **To be implemented**, Stage 2.3, with a normalisation rule grounded in a full real-register inventory, and an unconditional `check_unresolved_references` (§5.3) independent of `impacted()`'s own findings | AC10–AC13, AC29–AC31, AC44, AC45 |
| Preservation of review obligations across claim/dependency removal or reassignment | `prompt 011`'s Finding 3 (new this round — not previously specified anywhere; confirmed by checking the requirements plan and knowledge-API design, neither of which addresses a simultaneous claim/dependency removal) | **To be implemented**, Stage 2.3 — §7.4's base-vs-head obligation diff, composing `impacted()` and the integrity scans rather than redesigning either | AC42, AC43 |
| Required source-revision information | `phase-02-template.md` §2.3 | **To be implemented**, Stage 2.3 | AC35 |
| Relevant change-to-claim impact | ADR 0008 Decision 5; `phase-02-knowledge-api-design.md` §4 | **To be implemented**, Stage 2.3 (library); **to be demonstrated on real data**, PR B | AC10, AC11, AC21 |
| Required impact disposition and waiver handling, surviving history rewriting | This round's Finding A; prompt 011's Finding 1 | **To be implemented**, Stage 2.3 (new this round — not previously specified anywhere, confirmed by checking the requirements plan and knowledge-API design, neither of which names a disposition/waiver mechanism); binding corrected to content (Git blob hashes), not commit identity, after a reproduced squash-merge counterexample | AC22–AC28, AC38–AC41 |
| Correct Git comparison semantics (merge-base, not a literal base SHA; consistent checkout/evaluation revision) | `prompt 011`'s Finding 2 (new this round — a correctness precondition every other check in §5/§6/§7 depends on, not previously specified) | **To be implemented**, Stage 2.3 — §7.1's merge-base computation and explicit-checkout fix | AC37 |
| `axiom-dev#9`'s precedence correction | Issue #9; Stage 2.2 closeout's conditional deferral | **To be implemented**, Stage 2.3 (owner-conditioned — Stage 2.2's own completion was conditioned on this) | AC5, AC6, AC7 |
| Existing API compatibility (`get`/`find` unchanged) | Stage 2.2's own contract | **Already mechanically enforced** via the existing 173-test suite | AC7 (differential run) |
| Consumer-side CI integration | `phase-02-template.md` §2.3 ("Demonstrate CI on the consuming Ledgerkit integration, not only fixtures in Axiom Dev") | **To be implemented**, PR B, at the corrected granularity (§8) | AC21, AC32 |
| No automatic semantic verdict | ADR 0008 Decision 5; this plan's own non-goal | **Already a design invariant**; **re-checked**, Stage 2.3 | AC14 |
| Mechanically-gated vs. procedural distinction stated honestly | `AGENTS.md` §14; `docs/ci-enforcement-setup.md` | **Already established convention**; **applied**, Stage 2.3 | AC16, AC32, §8 |

**Historical ID reuse, addressed explicitly per the authorising
prompt's own question.** The smallest adequate mechanism is a
**base/head comparison, not a full Git-history walk**: `impacted()`
already receives `base`/`head` change records (§6); a `added`
change record for a path, where that path's filename encodes an ID
already present at `base` under a *different* file (a rename Git
itself did not report as a rename, which is the only way ID reuse
could occur without also tripping the ordinary duplicate-ID check at
`head`), is the one case worth naming. **Deferred, not implemented
this round**: this is a narrow, low-probability edge case (Git's own
rename detection already covers the common case, and Ledgerkit's real
register has never exhibited this shape — confirmed by this round's
full inventory, §1), and a full-history walk is disproportionate
machinery for a case that, if it occurred, the ordinary duplicate-ID
check (AC1) would also catch the moment both files coexist even
transiently in the same `head`. **Consequence of deferring**: an ID
reused *without* ever coexisting with its predecessor in a single
checked commit (an unusual, deliberately-obscured case) would not be
caught by base/head comparison alone. **Requires owner approval to
accept as a named, bounded limitation** rather than building history-walk
machinery speculatively — flagged in §12 for that decision.

## 4. Issue #9 — precedence fix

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

## 5. Identity and reference integrity

**5.0 — Malformed records, whole-register — added after native Codex
review, a genuine gap, not a restatement.** §3's traceability matrix
originally asserted "malformed records the native adapter already
catches" as "already mechanically enforced, pre-existing" — true only
for a direct `get()` lookup of the exact malformed id/stem, confirmed
wrong as a claim about **register-wide scanning**: `load_register`
(`native_adapter.py` lines 59–113) records invalid YAML, a missing/
non-string `id`, or a non-mapping `upstream`/`ledgerkit` field in
`malformed_by_stem` and **skips the record entirely** — it is never
added to `index.records`, so none of §5.1–§5.6's checks, nor
`api.impacted()`, ever see it. A whole-register scan (duplicate IDs,
dangling relationships, drift) could report a clean result while a
genuinely malformed file sits in the same register, invisible to
every check this plan otherwise specifies. **Fixed**: new function
`integrity.check_malformed_records(index: RegisterIndex) ->
list[dict]`, reading `index.malformed_by_stem` (already populated by
`load_register`, no new scan, exactly `check_duplicate_ids`'s own
pattern) and returning one diagnostic per malformed file, naming its
path and the recorded error. `check-drift` (§8.2) calls this
unconditionally and fails closed on any result, **independent of
whether any valid claim was impacted** — the exact distinction
Codex's own finding named.

**5.1 — Duplicate ID, whole-register.** New function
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

**5.2 — Dangling `resolved_into`/`resolves`, both directions.**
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

**Explicit `related:` links, added after a second native Codex
finding on this section** — a real, separate gap: a record whose only
broken link is `related: [NONEXISTENT-ID]` (no `resolved_into`/
`resolves` involved at all) was invisible to the scan above, and
`check-drift` never calls `api.related()` either, so `related()`'s
own read-time `dangling: true` marker (§6) could never make CI fail —
contradicting `planning/phase-02-knowledge-api-design.md` §4's own
explicit requirement that a dangling `related` reference be caught by
the CI integrity check, not only surfaced at read time.
**Fixed**: `check_dangling_relationships` also scans every record's
`related:` list and confirms each named id exists in `index.records`
— **existence only, deliberately not the reciprocal-link requirement**
above, since `related` is an explicit, one-directional annotation
(design §4: "no inferred graph... explicit only"), not a
supersession pair; a target existing is sufficient, nothing on the
target side is required to point back.

**5.3 — Malformed `implementation[]`/`tests[]`/`evidence[]` entries,
enforced unconditionally — corrected after this round's Finding 4.**
The prior draft treated this as "no separate function needed beyond
what `impacted()` already builds" — true for `impacted()`'s own
per-finding diagnostic, but wrong as a claim about **mechanical
enforcement**: a genuinely broken local reference on a claim that
`impacted()` never happens to flag (because the change set doesn't
touch anything `impacted()` considers relevant) would never surface
as a `check-drift` failure at all under that framing — an unrelated
change could pass while a required local reference sits broken,
exactly the gap Finding 4's own acceptance table names. **Fixed**: new
function `integrity.check_unresolved_references(index: RegisterIndex,
consumer_revision: str) -> list[dict]`, called unconditionally by
`check-drift` (§8.2), independently of whether `impacted()` returns
any finding for the same change set:

- Reuses `extract_unresolved_references`'s existing shape check and
  §5.5.1's normalisation fallback for every `implementation[]`/
  `tests[]` entry and every Ledgerkit-local `evidence[].ref` — a
  reference that fails both is a mechanical integrity failure, not
  merely a diagnostic field inside `get()`'s output.
- **Existence**, not only shape: a reference that parses correctly but
  whose resolved path does not exist at the relevant revision is
  equally a failure — distinguishing, per Finding 4's own table, which
  revision is "relevant": `implementation[]`/`tests[]` and an
  evidence item **with no `pinned_at`** are checked against
  `consumer_revision` (`candidate_head`, §7.1); an evidence item
  **with** an explicit `pinned_at` is checked against *that* revision
  instead, exactly design §3f's own existing rule — this check never
  starts validating a deliberately historical, already-pinned
  citation against current `HEAD` merely because it is now mechanically
  enforced rather than only shape-checked.
- External/narrative evidence (§5.5.1's determination rule: a leading
  token not starting with `ledgerkit/`/`tests/`) is excluded from this
  check entirely, unchanged from the existing exemption — enforcing it
  mechanically now does not widen what gets checked, only how reliably
  the in-scope cases are caught.
- A legitimate rename or removal of a dependency is **not** itself a
  failure here — that is `impacted()`'s/§7.4's own job (flag it,
  require reconciliation); this check only catches a reference that is
  already broken at the revision being evaluated, with no
  corresponding change having been made to fix or retire it.

**5.4 — Required source-revision information.** **Corrected after
native Codex review** — stating the requirement is not the same as
enforcing it, and this section previously only did the former: no
function existed to check it, §8.2's `check-drift` never called one,
and §3's traceability matrix cited a nonexistent "AC4.4" that was
never actually defined in §9 — three compounding gaps, not one. New
function `integrity.check_source_revisions(index: RegisterIndex) ->
list[dict]`: for every record not `kind: unexplained_mismatch`,
confirms `upstream.compatibility_target` is present and not the
literal string `"latest"`, returning one diagnostic per violation —
same pattern as every other `check_*` function in this section, no
new scan mechanism. `check-drift` (§8.2) calls this unconditionally,
failing closed regardless of impact findings, exactly like §5.0's
malformed-record check. **Confirmed as a clean baseline this round**:
every one of the 49 live register entries already sets
`compatibility_target: "1.52.4"` — a single, consistent value, never
`"latest"` — direct inventory, §1.4 below, not assumed, so this check
has no real-data fixture of its own to migrate; PR B's own
re-verification (§11) confirms the real register still passes it
unchanged.

**Concrete seeded-fault fixtures, §5.0–§5.2** (Axiom Dev's own
synthetic fixtures, via `tests/axiom_knowledge_support.py`, no live
Ledgerkit checkout required for this PR — same pattern as Stage 2.2's
PR 2a; this list was missing from an earlier draft of this document
despite the acceptance-criteria table already citing it by number —
restored here, not newly invented, to match AC1–AC4/AC19–AC20/AC34's
own existing citations):

- **Fixture 1**: `write_duplicate_claim(repo, "LK-COMPAT-X-001")`
  twice, writing two distinct files both declaring that id →
  `check_duplicate_ids` returns exactly one diagnostic naming both
  paths; `find("LK-COMPAT-X-001")` (or a broad substring query
  matching it) does not silently omit it.
- **Fixture 2**: `write_claim(..., resolved_into="LK-COMPAT-X-002")`
  where `LK-COMPAT-X-002` is never written → `check_dangling_relationships`
  flags it as dangling (forward direction, target does not exist).
- **Fixture 3**: `write_claim("LK-COMPAT-X-003", resolved_into="LK-COMPAT-X-004")`
  plus `write_claim("LK-COMPAT-X-004")` **without** setting its
  `resolves` field back → flagged as non-reciprocal (forward
  direction, target exists, reciprocal missing).
- **Fixture 4**: a legitimate reciprocal pair (`resolved_into`/
  `resolves` both set correctly on both records) → **no** diagnostic —
  the negative-of-the-negative case, confirming the check doesn't flag
  correct data in either direction.
- **Fixture 5** (reverse-direction, missing target): `write_claim("LK-COMPAT-X-005",
  resolves="LK-COMPAT-X-006")` where `LK-COMPAT-X-006` is never
  written anywhere → flagged as dangling in the reverse direction —
  the original single-direction algorithm would have passed this
  silently.
- **Fixture 6** (reverse-direction, non-reciprocal): `write_claim("LK-COMPAT-X-007",
  resolves="LK-COMPAT-X-008")` plus `write_claim("LK-COMPAT-X-008")`
  **without** setting its own `resolved_into` field back to
  `LK-COMPAT-X-007` → flagged as non-reciprocal in the reverse
  direction.
- **Fixture 7** (malformed record, §5.0, new after native Codex
  review): a register file with invalid YAML content (or a missing
  `id` field), written directly (not through `write_claim`, which
  always produces well-formed YAML) → `load_register` records it in
  `malformed_by_stem`, never adds it to `records`;
  `check_malformed_records` returns a diagnostic naming the file and
  the stored error; `check-drift` exits 1 even when every valid claim
  in the same fixture register is otherwise untouched and unimpacted
  — the specific case Codex's own finding named.
- **Fixture 8** (dangling `related:` link, §5.2, new after a second
  native Codex finding): `write_claim("LK-COMPAT-X-009", related=["LK-COMPAT-X-010"])`
  where `LK-COMPAT-X-010` is never written anywhere → the extended
  `check_dangling_relationships` flags it (existence-only, no
  reciprocal-link requirement); `check-drift` exits 1 even though no
  `resolved_into`/`resolves` field is involved at all.
- **Fixture 9** (required source-revision, §5.4, new after a third
  native Codex finding): `write_claim("LK-COMPAT-X-011",
  compatibility_target=None)` and, separately,
  `write_claim("LK-COMPAT-X-012", compatibility_target="latest")` →
  `check_source_revisions` flags both; `check-drift` exits 1 for
  either, independently of whether any `impacted()` finding exists for
  that claim.

**5.5 — Reference-format compatibility with Ledgerkit's real register
(Finding B).** A full, direct inventory of all 49 live register files
(excluding `examples/`), not a sample of the four files the
authorising prompt named:

| Pattern | Count | Example | Classification |
|---|---|---|---|
| `implementation[]` entries with a `:` separator, path exists | 73 | `ledgerkit/loader.py:load_journal (include expansion...)` | **(1) Already supported** — path-before-last-colon resolves; trailing parenthetical commentary after the qualifier doesn't affect file-level matching |
| `implementation[]` entries with **no** `:` at all | 24 | `ledgerkit/loader.py (glob.glob(recursive=True) used for include glob patterns)` | **(2) Unambiguously resolvable** — every single one's leading token (up to the first whitespace or `(`) is a real, existing file path, confirmed by direct filesystem check against all 24, not sampled |
| `tests[]` entries with `::`, path exists | 109 | `tests/test_query/test_parser.py::TestDepthSpec` | **(1) Already supported** |
| `tests[]` entries with **no** `::` | 3 | `tests/test_loader/test_loader.py` (bare); `tests/test_loader/test_loader.py (glob fixture tests...)` (bare + parenthetical) | **(2) Unambiguously resolvable** — same rule, all 3 leading tokens confirmed to exist |
| `evidence[].ref` naming a Ledgerkit-local path | 2 | `ledgerkit/query/regex.py:_has_empty_alternation_branch, ...` | **(1) Already supported** by the colon rule once correctly identified as Ledgerkit-local (§5.5.1) |
| `evidence[].ref` external/narrative (URLs, hledger-lib Haskell source citations spanning multiple files/line ranges, manual-page section references) | 103 | `https://hledger.org/1.52/hledger.html#...`; `hledger-lib/Hledger/Data/AccountName.hs:165-167 (...)` | **(4) External/narrative, correctly out of scope** for local Git-path validation — already exempted by design §3f ("an evidence item describing hledger's own source... is not checked for local existence at all") |
| `upstream.compatibility_target` values | 49/49 = `"1.52.4"` | — | **(1) Already supported**, confirmed as a clean, uniform baseline |
| Entries with empty `implementation[]`/`tests[]` | only `kind: unsupported`/`unexplained_mismatch` | `LK-UNSUP-AUTOPOSTING-001` | **(5) Legitimately absent**, matches `schema.md`'s own documented exception exactly |
| Ambiguous or genuinely malformed | **0 found** | — | **(3) None observed in the live register** — not asserted as impossible, but this round's full inventory found no case requiring a fallback beyond (2)'s rule |

**5.5.1 — The normalisation rule, deterministic and bounded.** For an
`implementation[]`/`tests[]` entry that does not contain the expected
separator (category 2 above): take the substring up to the first
whitespace or `(` character; if that substring, resolved against the
**consumer-repository revision** (§6's own existing rule, unchanged),
names a file that actually exists, treat it as a bare-path reference
(qualifier absent, matching at file level only — identical to any
`path:qualifier` reference minus the qualifier, since matching is
already file-level-only by design). **If the leading token does not
resolve to an existing file, the entry falls through to today's
existing `unresolved_reference` diagnostic unchanged** — this rule
only ever *adds* a resolution path that is independently verifiable
against the real filesystem; it never guesses or silently produces an
incorrect mapping, per the authorising prompt's own instruction. The
same leading-token rule determines whether an `evidence[].ref` is
"Ledgerkit-local" at all (§3f's own unresolved "how" — this round
resolves it): a leading token starting with `ledgerkit/` or `tests/`
is checked for existence the same way; anything else (a bare URL, a
Haskell source citation, a manual-page anchor) is treated as external/
narrative and not checked at all, exactly `3f`'s existing exemption,
now with a concrete determination rule instead of an implicit one.

**No record corrections to Ledgerkit's real register are required by
this finding** — every live entry already resolves under the rule
above; the normalisation closes a gap in Axiom's own parsing, not a
defect in Ledgerkit's data. Had any entry been genuinely ambiguous or
malformed, this plan would specify it as bounded, independently
reviewed Ledgerkit integration work, per the authorising prompt's own
instruction — not needed here, confirmed by the inventory, not assumed.

**5.5.2 — New synthetic fixtures, shaped exactly like the real
patterns found, not invented shapes:**

- A bare-path-plus-parenthetical `implementation[]` entry (mirroring
  `LK-DIV-INCLUDE-002`'s actual shape exactly) whose leading token is a
  real file in the synthetic fixture repo → resolves at file level, no
  `unresolved_reference` diagnostic, and participates in `impacted()`
  matching the same as a colon-separated reference would.
- The same shape, but whose leading token does **not** exist in the
  fixture repo → falls through to `unresolved_reference`, unchanged
  from today's behaviour — the explicit negative case proving the
  rule doesn't guess.
- A bare-path `tests[]` entry with no parenthetical at all (mirroring
  `tests/test_loader/test_loader.py`'s exact shape) → same resolution,
  confirming the rule isn't specific to the parenthetical-commentary
  case.
- An `evidence[].ref` whose leading token is `ledgerkit/<real path>`
  → checked for existence like a local reference; one whose leading
  token is a bare URL → not checked at all, confirming the
  determination rule from §5.5.1 in both directions.

**5.6 — Historical ID reuse — owner decision recorded, per
`planning/prompts/011-...md` §5.** The distinction the owner's
decision draws, applied precisely: a claim's `id` (or a dependency
relationship) changing **between the two revisions a single
`check-drift` run actually compares** (merge-base and
`candidate_head`, §7.1) is **in scope** — §7.4's claim-identity check
catches exactly this, composing with the base-vs-head obligation diff
already specified there, no separate function needed beyond it.
**Comprehensive historical traversal — proving an ID has never been
reused anywhere in the register's entire Git history, across
revisions no single `check-drift` invocation ever compares against
each other** — remains **explicitly deferred**, per the owner's own
stated rationale (§3's prior round already gave: Git's own rename
detection and the ordinary duplicate-ID scan, §5.1, already cover the
common case; a full-history walk is disproportionate machinery for a
case that, if it occurred, would require the old and new file to
coexist in some single commit's tree to be invisible to both of those
— confirmed, not reopened by this round's otherwise-related Finding
3 work, which operates on exactly two revisions at a time, never a
full history walk).

## 6. Knowledge API — `related()`/`impacted()`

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
true` on any entry §5.2's integrity check would also flag. Raises
`NotFoundError` if `claim_id` itself doesn't exist (matching `get`'s
own existing error).

**`impacted(repo_root, changes, task_id=None) -> list[dict]`**: takes
the Git-derived change-record list exactly as design §4 specifies
(`base`/`head`/`path`/`change_type`/`old_path`), resolves every
record's `implementation[]`/`tests[]`/`evidence[].ref` against the
**consumer-repository revision** (never `compatibility_target` — the
exact confusion design §3f's own revision history already corrected,
restated here as a requirement this implementation must get right the
first time, not rediscover), **extended by §5.5's normalisation rule
for bare-path references**. Input validation raises
`InvalidChangeSpecError` for a record missing `base`/`head`, or
`change_type: renamed` missing `old_path` — structural defects in the
caller's request, never silently treated as "no impact."

**Required negative/regression fixtures**, by name, reproduced from
design §6 (not re-specified, only listed so this plan's acceptance
criteria, §9 below, can cite them directly):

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

## 7. Source-drift enforcement contract (Finding A)

**New this round.** The requirements plan and the knowledge-API
design both specify `impacted()`'s own return shape in full, but
neither previously specified how an unresolved impact finding
*becomes a CI failure* — confirmed by re-reading both; this is a
genuine gap, not a restatement.

**7.1 — Establishing `base`/`head`.** **Corrected after this round's
Finding 2** — reproduced directly, not theoretically, with a disposable
repository (two branches, one unrelated commit landing on `main` after
the feature branch forked): diffing the PR's **literal** base-branch
SHA against the candidate head, with a plain two-revision (`A..B` or
bare `A B`) `git diff`, reports every commit that landed on the base
branch *after* the feature branch diverged as if the candidate had
authored it — confirmed: `git diff --name-status <diverged-base>
<feature-head>` listed an unrelated base-only file as `M`odified, which
the feature branch never touched. The fix is the standard one, not a
new invention: compare against the **merge-base**, not the literal
base SHA.

- `pull_request`-triggered run: `candidate_head` =
  `github.event.pull_request.head.sha` (never bare `github.sha`, which
  is a synthetic, GitHub-constructed merge-preview commit on this
  event type — §7.1's own earlier correction, unchanged). `base_ref` =
  `github.event.pull_request.base.sha`. **The actual comparison base is
  `git merge-base <base_ref> <candidate_head>`, not `base_ref`
  itself** — confirmed by the reproduction above: `git diff
  --name-status $(git merge-base base_ref candidate_head)
  candidate_head` correctly excludes the base-only commit, where a
  direct `base_ref candidate_head` diff did not. Equivalently, Git's
  own three-dot syntax (`git diff base_ref...candidate_head`) computes
  the same merge-base internally — either form is acceptable, but the
  merge-base **value itself must be resolved and logged** (§7's
  evidence record, unchanged elsewhere in this document), not left
  implicit inside a diff invocation a reader can't audit after the
  fact.
- `push`-triggered run (direct push to `main`): `base_ref` =
  `github.event.before`; `candidate_head` = `github.sha` (this event
  type's `github.sha` is the real pushed commit, not a synthetic one —
  unaffected by the `pull_request`-specific caveat above). **Explicit
  fast-forward check, corrected after a further owner finding
  (`planning/prompts/012-stage-2.3-implementation-authorisation.md`)**
  — the prior draft silently computed `git merge-base` regardless and
  assumed this "covers the rare non-fast-forward case... without a
  separate code path." That is not actually safe: if `before` is not
  an ancestor of `after` (a force-push that rewrote history), their
  merge-base can be an arbitrarily older common ancestor, and a diff
  against it would silently attribute a potentially large, unrelated
  span of rewritten history to "this push's changes" — the same
  misattribution risk Finding 2 named for a divergent PR base,
  recurring in a different shape, not actually prevented by computing
  *some* merge-base without checking what it means. **Fixed**: before
  building any change record, `check-drift` verifies `base_ref` is
  an ancestor of `candidate_head` (`git merge-base --is-ancestor
  base_ref candidate_head`); if not, it **rejects the comparison
  outright** (exit 2, §8.2 — "unsupported non-fast-forward update,"
  not a change record built from a misleading merge-base) rather than
  silently proceeding. An ordinary fast-forward push passes this check
  trivially (`merge-base(before, after) == before` exactly when
  `before` is an ancestor of `after`); only a genuine force-push is
  rejected, and rejection is the correct, fail-closed behaviour for a
  case this plan has no evidence-preserving way to interpret safely.
- **Checkout/read consistency, the second half of Finding 2**: the
  workflow's `actions/checkout@v4` step must check out
  `candidate_head` **explicitly** (`with: { ref:
  ${{ github.event.pull_request.head.sha || github.sha }} }`), not rely
  on a `pull_request` event's own default ref — GitHub Actions'
  default checkout for that event type is `refs/pull/<N>/merge`, a
  **different, synthetic tree** from `candidate_head`'s own real
  commit. Passing `--head <candidate_head>` as a CLI argument while the
  working tree on disk is actually the synthetic merge preview would
  silently evaluate the wrong files against the right-looking
  argument — exactly the inconsistency Finding 2 named. With the
  checkout pinned explicitly, every file read (register, scope
  manifests, disposition sidecars) is the real `candidate_head`'s own
  content, consistently.
- **Both `base_ref` and `candidate_head` must actually resolve**
  (`git rev-parse --verify`) before any change record is built — fails
  closed (non-zero exit, §8.2), never silently proceeds as `changes ==
  []`, exactly as this section's prior draft already specified; the CI
  workflow sets `fetch-depth: 0` so the merge-base computation above
  has the history it needs (unchanged from the prior draft, restated
  because it is now also a precondition for merge-base resolution, not
  only for the base/head diff).
- **Named limitation, not silently assumed away**: a PR-time pass
  against `candidate_head` validates that exact commit, not
  necessarily the state `main` will be in after a later rebase onto a
  moved base — the same limitation every PR-gated CI check already has
  (Ledgerkit's own existing 5-leg test matrix included). The mitigation
  already in place, not newly added: the identical `register-drift`
  job also runs on `push` to `main` (§8.3's workflow triggers both
  events, matching `tests.yml`'s own existing pattern), so a rebase
  that changes the eventually-merged content gets re-checked for real
  once it actually lands, not only hypothetically validated beforehand.

**7.2 — Building change records.** `git diff --name-status
$(git merge-base base_ref candidate_head) candidate_head` (§7.1's
corrected comparison, not a bare two-revision diff), parsed into the
`base`/`head`/`path`/`change_type`/`old_path` shape design §4
defines — no new format; `base` in each resulting change record is the
merge-base value itself, not `base_ref`, so `impacted()`'s own
`compatibility_target`-vs-`base` comparisons (design §3f) are
evaluated against the actual common ancestor. **Upstream
compatibility-target changes** are detected separately, by diffing the
specific `upstream.compatibility_target` field's value across the
merge-base and `candidate_head` for every register file that changed
between them (a targeted YAML-field diff, not a generic text diff,
since a `compatibility_target` bump is often one line inside an
otherwise-unrelated edit) — represented as the `upstream:<project>`
pseudo-path change record design §3f already specifies.

**Disposition-requirement trigger, corrected after native Codex
review of this section's first draft** — a genuine gap, not a
restatement: `check-drift` must **not** rely solely on whether
`api.impacted()` itself returns a finding for this targeted diff.
Design §4's own two-case upstream rule (already settled, not reopened
here) deliberately does **not** flag a claim that has no scope
manifest and is already pinned at `head` by the time the change is
evaluated — correct and intentional for `impacted()`'s own stated
purpose (there is nothing for that function's own check to compare
without a manifest), but wrong as the *sole* trigger for "does this
bump require re-review," which is this plan's own, separate
requirement (AC26), not `impacted()`'s. **Fixed**: `check-drift`
performs its own targeted `compatibility_target` diff directly (as
already described above) and treats **any** value change, for
**any** claim, as requiring a disposition — independently of whether
`api.impacted()` also happens to return a finding for it. A claim
with no scope manifest, bumped with no disposition, must still fail;
only a disposition matching `acknowledged_upstream_target` to the new
value satisfies it, exactly as AC26 already states, now actually
enforced rather than silently exempted whenever design §4's own,
narrower, already-correct exemption happens to apply.

**7.3 — Disposition and waiver binding.** **Corrected again after this
round's Finding 1, reproduced directly with a disposable repository
and a real squash merge** (§1's own worked example above): binding to
"the dependency's own last-touched **commit**" (the previous round's
fix for the original circularity defect) is itself invalidated by any
history-rewriting merge — a real squash merge changes `git log -1
--format=%H -- <path>` for every file the PR touched, confirmed
directly (`0ba5043...` replaced `a1096bf...` as the recorded last-touch
commit for an unchanged file), even though the file's **content**
never moved from what was reviewed. A disposition bound to the
pre-squash commit would show as stale the instant a legitimately
reviewed change lands on `main` — rejecting exactly the change it was
meant to approve. **The corrected design binds to content, not commit
identity**: Git's own blob object hash (`git rev-parse
<revision>:<path>`), which is a pure function of file content,
unaffected by which commit, merge, squash or rebase currently points
at that content — confirmed directly: the same worked example's blob
hash was identical before and after the squash merge
(`1178a1e6...` both times). A new Axiom-owned sidecar file per claim,
`knowledge/impact-dispositions/<claim-id>.yaml`, mirroring the
already-reviewed `knowledge/scope-manifests/<claim-id>.yaml` precedent
exactly (never a change to Ledgerkit's native schema):

```yaml
claim_id: <the claim this disposition covers>
disposition: acknowledged | waived
acknowledged_paths:
  - path: <the specific implementation[]/tests[]/evidence[] file
      path impacted() flagged for this claim>
    reviewed_before_blob: <the blob hash of this path at the
      merge-base revision (SS7.1) — `git rev-parse <merge-base>:<path>`
      — or the literal string "absent" if the path did not exist at
      that revision (the addition case)>
    reviewed_after_blob: <the blob hash of this path at the revision
      being reviewed — `git rev-parse <candidate_head>:<path>` — or
      "absent" if the path was deleted (the deletion case)>
acknowledged_upstream_transition:
  from: <the compatibility_target value this disposition reviewed
    the change FROM — required whenever this disposition covers an
    upstream bump, not a Ledgerkit commit>
  to: <the compatibility_target value this disposition reviewed the
    change TO>
reviewed_by: <agent/person — never the same identity that produced
  the triggering change, same discipline as every other
  reviewed_by/verified_by field in this project>
reviewed_date: <YYYY-MM-DD>
waiver_scope: <required only when disposition: waived — exact, narrow
  description of what is waived and why; never a blanket waiver>
```

**Binding rule, stated precisely, content-based not commit-based**: a
disposition satisfies a specific `impacted()` finding for claim `X` on
path `P` **only if** `claim_id` matches **and** `acknowledged_paths`
names `P` with `reviewed_after_blob` equal to `P`'s actual blob hash
at the current evaluation revision. **Binding to both the before and
after blob, not only the resulting content, per this round's own
explicit instruction**: this prevents an acknowledgement reviewed for
one specific content transition (e.g. a bug fix from version A to
version B) from being silently reused to cover a *different* edit that
coincidentally produces the same final content from a different
starting point — the recorded `reviewed_before_blob` must also match
`P`'s blob hash at the merge-base revision for the disposition to
apply; a mismatch on either end means this disposition was reviewed
for a different transition, not this one, even if the end state looks
identical. **This is what makes the binding survive history rewriting
while still catching genuine staleness**: a squash merge or rebase
that preserves the reviewed content changes commit identities, not
blob hashes, so the disposition remains valid (confirmed, §1's worked
example); a **further** edit to the same path changes its blob hash at
the new evaluation revision, so the disposition — reviewed for the
old transition, not this new one — is correctly treated as not
applying, with no separate staleness flag needed beyond "the blob
doesn't match." An **unrelated** later commit never touches `P`'s
blob hash, so an existing disposition for `P` remains valid regardless
of how much unrelated history accumulates afterward. For an
upstream-bump finding, `acknowledged_upstream_transition.from`/`.to`
must both match the exact transition being evaluated — binding the
pair, not only the destination value, so a **reversed or repeated**
version change (e.g. a later bump back to a previously-seen value)
is correctly treated as a new, undispositioned transition, not
silently covered by an old acknowledgement of a different (even if
textually similar) change. A waiver follows the same binding rule; its
`waiver_scope` is reviewed through an ordinary PR touching
`knowledge/impact-dispositions/`, per `AGENTS.md` §9's existing review
discipline — no new human-approval-boundary category is introduced
beyond what `AGENTS.md` §11 already lists, since a waiver here is a
knowledge-affecting commit like any other, not a governance or
phase-completion action.

**Known replay limitation, disclosed explicitly per a further owner
finding** (`planning/prompts/012-stage-2.3-implementation-authorisation.md`):
the binding is to `(claim_id, path, before_blob, after_blob)` —
**claim and dependency identity, plus content**, together, as that
finding asks. It is still not immune to **content replay**: if a
path's content is changed away from a reviewed state and later
changed *back* to exactly that same content (e.g. edited, then
reverted), a disposition that reviewed the original `before_blob ->
after_blob` transition will match again, even though a human reviewer
never actually looked at this second, independent transition — Git's
own content-addressing cannot distinguish "the same bytes, reviewed
once" from "the same bytes, arrived at independently a second time."
**Accepted as a disclosed, bounded limitation, not fixed this round**:
closing it would require either a monotonically increasing
disposition-use counter (one-time-use acknowledgements, a real
behaviour change to how dispositions are intended to be reused across
a legitimately unrelated later PR that happens to touch the same
line) or binding to a full ordered history hash rather than pointwise
content — both disproportionate to the actual risk (a deliberate
revert-then-revert-back on a path specifically to replay an old
disposition is a narrow, contrived case, not the ordinary workflow
this mechanism exists to support), and neither requested by name in
any of this plan's governing prompts. Named here so a future stage
does not have to rediscover it.

**What a disposition file does and does not prove, stated explicitly
after independent review** — mirroring the same disclosure
`planning/phase-02-knowledge-api-design.md` §3b already makes for
`verified_by`, not a new standard invented here: `check-drift`
mechanically verifies only that `acknowledged_paths`' blob hashes
match the dependency's real content at the relevant revisions, and
that `reviewed_by`/`reviewed_date` are present and non-empty. It does
**not**, and cannot, mechanically verify that the named `reviewed_by`
identity is actually distinct from whoever authored the triggering
change — that remains a **process** guarantee, exactly as
`docs/agent-isolation.md` already treats every other isolation-level
claim in this project, not something a string field can prove by its
presence. **This is a real, disclosed limitation, not a defect this
plan claims to close**: on a repository with no merge-enforced human
review (confirmed for Ledgerkit specifically, §1 — no ruleset, no
classic branch protection), a single unreviewed commit could in
principle touch a dependency *and* add a matching, self-authored
disposition in the same commit, and `check-drift` would exit 0. This
is, in miniature, the same authority-over-the-record problem Stage
2.4a exists to address at a larger scale (`planning/phase-02-stage-2.4a-protected-oracle-design.md`
§1) — named explicitly here, not silently relied on "same discipline
as every other field" to wave off, per independent review's own
finding that the parallel had gone unstated. **This does not pull
Stage 2.4a's scope into Stage 2.3** — the mitigation for Ledgerkit
specifically is the same one §12 already names as a required owner
decision (configuring merge-enforced review/required status checks on
Ledgerkit's `main`), not a new protected-oracle mechanism; disclosing
a known gap is not the same as being required to close it within this
stage.

**7.4 — Preserving review obligations when a claim or dependency is
removed or reassigned (Finding 3, new this round).** Every check
specified so far (§5's integrity scans, `impacted()` itself) reads the
register **only at `candidate_head`**. This is correct for detecting
that a *surviving* reference changed, but insufficient on its own for
a narrower, real case: a single change that **both** edits a
dependency **and** removes the register's own reference to it (or
deletes the claim entirely) would make the obligation disappear from
`candidate_head`'s own register before `impacted()` ever gets to flag
it — `impacted()` has nothing left at `head` to attribute the change
to, and the integrity scans see a register that, read in isolation,
looks perfectly consistent. **Fixed**: `check-drift` additionally
loads the register at the merge-base revision (§7.1) — via the same
revision-aware reads §7.3 already requires, `git show
<merge-base>:<path>` per changed register file, not a second working-
tree checkout — and builds a **base-vs-head obligation diff**:

- For every `(claim_id, path)` dependency pair present in the
  merge-base register (from any claim's `implementation[]`/`tests[]`/
  `evidence[].ref`), if that exact pair is no longer present in the
  `candidate_head` register (because the claim was deleted, or the
  claim survives but no longer references `path`), this is flagged as
  requiring disposition — **unconditionally, whether or not `path`
  itself also appears among the changed/deleted paths in this change
  set**. **Corrected after a further owner finding
  (`planning/prompts/012-stage-2.3-implementation-authorisation.md`)**:
  the original wording
  required `path` to *also* have changed in the same window, which
  misses the actual attack surface entirely — an agent could remove a
  claim's reference to `path` in one PR with the dependency file
  itself untouched (nothing to flag, since `path` isn't in that
  change set), then edit `path` freely in a *later*, separate PR,
  where no claim references it any more and nothing in either PR's
  own window ever saw both halves together. **Fixed**: removing a
  dependency relationship is itself always a disposition-requiring
  event, reason `"dependency relationship removed or reassigned;
  requires reconciliation, whether or not the dependency's own
  content also changed in this revision range"` — this closes the
  two-PR evasion at the point it actually happens (the removal
  itself), rather than trying to retroactively correlate it with a
  later, unrelated PR's own diff. **Exactly like an ordinary
  `impacted()` finding for disposition purposes (§7.3's binding rule
  applies identically), not a new kind of gate.**
- A claim present at the merge-base but **absent entirely** at
  `candidate_head` (deleted, not superseded via `resolved_into`) is
  itself flagged, reason `"claim removed; requires an explicit
  retirement or supersession decision"` — composing with, not
  replacing, §5.2's existing supersession-integrity check (a claim
  retired via a correct `resolved_into`/`resolves` pair is not an
  integrity violation on its own; one retired by simply deleting the
  file with no supersession record is both a dangling-reference
  problem *and* an unacknowledged obligation under this check).
- A claim's own **stable identity** (`id`) changing between
  merge-base and `candidate_head` for what Git reports as the "same"
  file (no rename detected, but the `id:` field inside it differs) is
  flagged, reason `"claim identity changed without a rename/
  supersession record"` — this is a data-integrity condition distinct
  from, and in addition to, the ordinary duplicate-ID scan (§5.1),
  which only examines `candidate_head` in isolation and cannot see
  that a change happened at all.

**This composes `impacted()` and the integrity scans; it does not
redesign either.** `api.impacted()`'s own public signature and
semantics (design §3f/§4) are unchanged — this is additional
`check-drift`-side logic, reading the same change records and the
same two register snapshots `check-drift` already has in hand for
§7.1's merge-base computation, exactly the same pattern already
established for the upstream-bump trigger (§7.2: "performs its own
targeted diff directly," not routed through `impacted()`'s own,
narrower rule). **Still never infers semantic invalidity** — a removed
claim or reassigned dependency requires a human/reviewer decision
(retire it properly, or acknowledge the reassignment), exactly the
same disposition mechanism as any other flagged obligation; `check-
drift` only ensures the obligation cannot silently vanish along with
the reference that would otherwise have raised it.

**Two false-positive risks, closed explicitly after independent
review of this PR's own final state found neither was stated:**

- **Reformatting false positive.** The `(claim_id, path)` pair above
  **must** be extracted using §5.5.1/§6's own existing normalisation
  — the same file-level identity `impacted()`'s own matching already
  uses, explicitly excluding qualifier/parenthetical commentary — not
  a raw, literal string comparison of the `implementation[]`/
  `tests[]`/`evidence[].ref` entry text. Reworded without stating this
  explicitly, a BUILD-time implementation diffing literal strings
  would treat an ordinary, semantically-null edit (rewording a
  trailing parenthetical comment with no change to the resolved file)
  as "the old pair disappeared, a new one appeared," wrongly demanding
  a disposition for a no-op change. **This plan requires reusing the
  one, already-specified extraction function for both purposes** —
  not a second, parallel one that could silently diverge from it.
- **Retirement false positive.** A claim retired via a correct
  `resolved_into`/`resolves` pair (the second bullet above) must
  **not** also trigger the first bullet's per-pair removal check for
  every dependency that retired claim used to list — only the
  claim-presence bullet applies to a properly-retired claim; the
  per-pair bullet is scoped to a **surviving** claim whose own
  dependency list shrank, not to a claim that is itself the subject of
  a separate, already-covered retirement obligation. Implemented as an
  ordering rule: evaluate claim-presence first; a claim already
  flagged (or confirmed properly retired) by that check is excluded
  from the per-pair check's own claim set, avoiding N duplicate
  findings for one retirement.

**Two further limitations, named explicitly, not fixed this round —
disclosed because independent review found neither stated anywhere**:

- **The `pull_request` path's merge-base computation (§7.1) has no
  analogous integrity check to the `push` path's explicit
  non-ancestor rejection.** If `main` itself were force-pushed after a
  PR's recorded `base.sha` was captured (a real possibility — Ledgerkit's
  `main` currently has no branch protection at all, §1), and that
  orphaned commit happened to remain reachable in the fetched history,
  `git merge-base` could resolve to an unexpectedly old common
  ancestor. In practice `fetch-depth: 0` on a fresh checkout is
  unlikely to retain an unreachable rewritten commit, so the far more
  likely outcome is `git rev-parse --verify` failing closed first —
  but that safety is incidental, not a checked invariant the way the
  `push` path's ancestor check is. Not fixed, because a
  `pull_request`-side analogue would need to validate `base.sha`
  against the base branch's *current* tip, which GitHub's own event
  payload does not directly provide a clean primitive for — named as
  an open design question for PR A's own contract-first workstream,
  not papered over.
- **A `renamed` change's disposition is bit-for-bit indistinguishable
  from a plain deletion's, under §7.3's literal binding rule.** A
  disposition for a rename records `reviewed_after_blob: "absent"` at
  `old_path` (genuinely true — the path no longer exists there) —
  identical to what a deletion disposition would record. In practice
  this is probably not exploitable (§5.3's unconditional
  unresolved-reference check still fails closed if the register's own
  reference isn't updated to `new_path`; if it is updated,
  `impacted()` stops matching `old_path` and the old disposition
  becomes moot rather than dangerous) — but this plan's own §7.1
  requirement list names renames as a case the binding design must
  "accommodate" without ever walking through what a rename disposition
  actually looks like. Named here as an unresolved design ambiguity
  for PR A's own contract-first workstream to settle with a concrete
  fixture, not assumed safe by omission.

**7.5 — Acceptance tests, exactly the table the authorising prompt
specifies, each requiring an end-to-end fixture built from real Git
commits (per Codex's own review), not a sidecar value merely
substituted to match an uncommitted `head`:**

| Condition | Required outcome | Mechanism |
|---|---|---|
| Unrelated source change | Pass | No `impacted()` finding for any claim → nothing to disposition |
| Relevant source change without required disposition | Fail | `impacted()` finds the claim; no disposition names the flagged path with matching before/after blob hashes |
| Relevant source change with valid reviewed disposition | Pass | Disposition's `acknowledged_paths` entry for the flagged path has `reviewed_before_blob`/`reviewed_after_blob` matching the path's actual blob hashes at merge-base/`candidate_head` |
| Relevant source change with stale disposition | Fail | A **further** real commit changes the same path's content again after the disposition was filed — the new blob hash no longer matches `reviewed_after_blob` |
| Upstream revision bump without required re-review | Fail | `upstream:<project>` finding (design §4's two-case rule); no disposition's `acknowledged_upstream_transition` matches the exact `from`/`to` pair |
| Explicitly authorised, applicable waiver | Pass with visible waiver | Disposition's `disposition: waived` field present and matching; the CLI's output names the waiver explicitly, never silently treats it as an ordinary pass |
| Malformed disposition or invalid comparison input | Fail | A disposition sidecar that fails its own schema check (missing `reviewed_by`, mismatched `claim_id`), or §7.1's revision-resolution failure — both fail closed, never silently treated as "no impact" |
| **Legitimately reviewed squash merge, new this round** | Pass | A real disposable-repository fixture: review a change on a feature branch, file a disposition, squash-merge to `main` — the disposition's blob-based binding remains valid despite the commit-SHA change (§1's own worked counterexample, reproduced as an automated fixture) |
| **Rebase preserving reviewed content, new this round** | Pass | Same pattern, rebase instead of squash — blob hashes unaffected by either history-rewriting operation |
| **Divergent base branch, new this round** | Correct attribution | A real disposable-repository fixture: base branch advances with an unrelated commit after the feature branch forks; `check-drift` must not attribute the base-only change to the candidate (§7.1's merge-base fix, reproduced as an automated fixture, not only a manual demonstration) |
| **Dependency removed while claim reference also removed, new this round** | Fail (obligation retained) | §7.4's base-vs-head obligation diff flags it; an `impacted()`-only, `candidate_head`-only check would have missed it |
| **Claim deleted outright, new this round** | Fail (obligation retained) | §7.4's claim-presence check flags it, distinct from a correct `resolved_into` supersession, which does not |

**This never promotes a claim's own `derived.status`, determines
semantic truth, or rewrites the native register** — the disposition
file is Axiom-owned metadata about *whether the impact was reviewed*,
never a judgement about whether the underlying claim is still true;
that judgement, if any, is a separate, ordinary commit to the native
register itself, reviewed like any other change (`AGENTS.md` §9),
exactly preserving the mechanical/semantic distinction every prior
Phase 2 stage has maintained.

## 8. CI integration and enforcement levels (Finding D)

**8.1 — Five levels, not one, named explicitly so none is mistaken for
another:**

1. **Synthetic contract tests** — Axiom Dev's own fixtures (§5.5.2,
   §6, §7) accepting valid shapes and rejecting invalid ones.
   **Already sufficiently covered by the existing `python-unit-tests`
   job** (`PYTHONPATH=src python3 -m unittest discover -s tests`),
   which already picks up every new test file this plan adds under
   `tests/` with no workflow change at all — checked explicitly this
   round, per the authorising prompt's own instruction to "review
   whether the existing workflow already provides sufficient synthetic
   test execution before introducing another CI job." **It does.** The
   prior draft's proposed new `.github/scripts/ci_integrity_gate.py`
   and a new `register-integrity-tests` job were unnecessary — removed
   (§2) — a real simplification this round's independent review
   process should specifically confirm, not just accept on this
   document's own say-so.
2. **Consumer validation** — executing the actual gate against
   Ledgerkit's real register. **Genuinely new**, PR B's own
   deliverable: the `check-drift` CLI subcommand (§8.2) exercised
   directly, once, against real data — this is where a dedicated new
   job is actually warranted, because nothing in Axiom Dev's own
   `tests/` tree ever touches a live Ledgerkit checkout.
3. **Pipeline enforcement** — a seeded real-shaped fault on a
   disposable Ledgerkit branch (never real `main`) causing Ledgerkit's
   own CI to fail — the concrete demonstration that level 2's check is
   actually wired into a job that can fail the pipeline, not merely
   runnable by hand.
4. **Merge enforcement** — independently established via GitHub
   repository settings, confirmed this round (§1) to **not currently
   exist** for Ledgerkit (no ruleset, no classic branch protection).
   **This plan does not configure it** — out of this round's
   authorisation — but names the exact required action: an owner-
   configured ruleset or branch-protection rule on Ledgerkit's `main`
   requiring the new job's check name, the same pattern Axiom Dev's
   own `27827763` ruleset already demonstrates. Until configured,
   level 3's enforcement is real (the job fails) but **procedural**,
   not mechanical, at the merge boundary — stated honestly, per
   `AGENTS.md` §14's existing distinction, not glossed over.
5. **Protected-oracle enforcement** — preventing an implementing agent
   from unilaterally changing its own acceptance authority. **Stage
   2.4a's scope, explicitly not this stage's** (§2's own header,
   restated here because Finding D asks the distinction to be drawn
   at exactly this point in the document).

**8.2 — The consumer-validation interface.** A new `check-drift`
subcommand on the existing `axiom-knowledge` CLI (`cli.py`, §1's
existing argparse-subparser structure, same pattern as `get`/`find`):

```
axiom-knowledge check-drift --base-ref <sha> --candidate-head <sha> [--repo-root <path>]
```

**Renamed from `--base`/`--head` to `--base-ref`/`--candidate-head`,
this round** — not cosmetic: §7.1's fix means the literal argument
passed as "base" is **not** the revision actually diffed against (that
is the merge-base, computed internally); keeping the old flag name
after that correction would invite exactly the silent-mismatch risk
Finding 2 warned about, where a caller reasonably assumes the named
argument is also the comparison point.

Internally: resolves `base_ref`/`candidate_head` per §7.1 (failing
closed if either doesn't resolve), computes `merge_base =
git merge-base base_ref candidate_head` and **logs it explicitly** in
the JSON report (§7.1's own audit requirement), builds change records
per §7.2 against `merge_base`, loads the register at **both**
`merge_base` and `candidate_head` via revision-aware reads (`git show
<rev>:<path>`, never a second working-tree checkout) for §7.4's
base-vs-head obligation diff, and calls, all unconditionally and
independent of one another's results:

- `integrity.check_malformed_records` — §5.0.
- `integrity.check_source_revisions` — §5.4.
- `integrity.check_duplicate_ids` — §5.1.
- `integrity.check_dangling_relationships` (including explicit
  `related:` links, §5.2) — §5.2.
- `integrity.check_unresolved_references` — §5.3, extended this round
  (Finding 4) to be its own unconditional check, not only a diagnostic
  surfaced when a claim happens to be otherwise impacted.
- The §7.4 base-vs-head obligation diff (removed/reassigned claims and
  dependencies).

— then calls `api.impacted()` with the built change records, **and
separately performs its own direct `compatibility_target` diff per
every claim per §7.2's correction** (never relying solely on whether
`api.impacted()` itself returned an upstream-bump finding for a given
claim, since design §4's own narrower exemption would otherwise let
one legitimate bump shape pass unreviewed, §7.2). Cross-references
every `impacted()` finding, every §7.4 obligation, **and** every
directly-detected `compatibility_target` change against
`knowledge/impact-dispositions/` per §7.3's content-hash binding rule,
and prints a single JSON report (matching `_print_json`'s existing
convention, including the resolved `merge_base` value) naming every
mechanical-integrity violation and every unresolved/stale/waived
impact or upstream-bump finding by claim ID and reason.

**Exit codes, a new, explicit convention for this subcommand
specifically** (distinct from `get`/`find`'s existing 0/1/2, since
this subcommand's whole purpose is to distinguish "ran successfully
and found a real violation" from "could not run at all" for CI
diagnostics):

- `0` — ran successfully, no mechanical-integrity violation, no
  unresolved/stale impact or obligation finding. CI passes.
- `1` — ran successfully, found at least one mechanical-integrity
  violation or unresolved/stale/malformed-disposition impact or
  obligation finding (§7.5's "Fail" rows). CI fails. The JSON report
  on stdout names exactly what was found; nothing here implies a
  semantic verdict (§7.5's closing paragraph).
- `2` — could not run to completion at all (an unresolvable
  `base_ref`/`candidate_head`/merge-base, a non-fast-forward update
  rejected per §7.1's ancestor check, a malformed invocation, a crash
  reading the register). CI fails identically to exit `1` from
  the pipeline's point of view, but a human reading the log can
  distinguish "a real violation was found" from "the tool itself
  failed" — the same diagnostic-clarity goal Finding D's "actionable
  diagnostic output" asks for.

**8.3 — Ledgerkit's own CI wiring (PR B).** One new job in
`.github/workflows/tests.yml` (not a change to the existing 5-leg test
matrix, which stays untouched per §2's compatibility requirement for
Ledgerkit's own existing contract):

```yaml
register-drift:
  runs-on: ubuntu-latest
  steps:
    - uses: actions/checkout@v4
      with:
        ref: ${{ github.event.pull_request.head.sha || github.sha }}
          # SS7.1, second half of Finding 2's fix -- the default
          # checkout for a pull_request event is refs/pull/N/merge, a
          # DIFFERENT synthetic tree from the real candidate head;
          # pinning ref: explicitly keeps the working tree consistent
          # with the --candidate-head argument below.
        fetch-depth: 0   # SS7.1 -- base_ref/candidate_head and their
                         # merge-base must all resolve
    - name: Check register integrity and drift
      run: |
        "$(git rev-parse --show-toplevel)/dev-docs/tools/axiom_knowledge/axiom-knowledge" \
          check-drift \
          --mode "${{ github.event_name == 'push' && 'push' || 'pull-request' }}" \
          --base-ref "${{ github.event.pull_request.base.sha || github.event.before }}" \
          --candidate-head "${{ github.event.pull_request.head.sha || github.sha }}"
```

**Corrected three times now, across three rounds.** First: the
snippet's `--head` used bare `github.sha` unconditionally — correct
for a `push` event, but wrong for a `pull_request` event, where GitHub
Actions sets `github.sha` to the SHA of an **ephemeral, locally
created merge commit**, not the PR's own head commit. Second (Finding
2): fixed that the *checkout step itself* defaults to a different
synthetic tree (`refs/pull/N/merge`) than either SHA names, and fixed
that the tool compared the literal `base_ref` rather than its
merge-base with `candidate_head` (§7.1's own worked counterexample —
an unrelated base-only commit was wrongly attributed to the candidate
under the old, uncorrected comparison). Flags renamed to
`--base-ref`/`--candidate-head` to make the merge-base computation's
existence visible at the call site, not implied silently. **Third
(prompt 015 §3)**: the snippet above omitted `--mode` entirely, so it
silently defaulted to `pull-request` (`cli.py`'s own default) on every
trigger, including a `push` event — defeating AC47's non-fast-forward
rejection, which only activates under `--mode push`
(`drift.run_check_drift`'s own `mode` parameter, exercised by
`cli.py`'s `--mode {pull-request,push}` flag, default
`pull-request`). The snippet now sets `--mode` explicitly from
`github.event_name`, matching the Ledgerkit handoff document's own
§4 prose, which already described this correctly before this
snippet itself was corrected to match it.

No `pip install` step of its own — the launcher self-bootstraps (§1),
confirmed directly from the real script, not assumed. No change to
Ledgerkit's Python-version matrix (this job runs once, on
`ubuntu-latest`, independent of which Ledgerkit Python version is
under test — the register-integrity check is about the **register**,
not about Ledgerkit's own runtime compatibility across Python
versions). A relevant usage note is added to
`dev-docs/compat-register/README.md` (already the existing discovery
document for this register, per `knowledge/README.md`'s own
`register:` pointer) explaining `check-drift` and the disposition
sidecar convention — not a new standalone usage document, per the
instruction to keep supplementary documents to a minimum.

**8.4 — Negative-fixture discipline, restated for this specific
integration.** Demonstrated on a disposable Ledgerkit branch (a real
duplicate id or dangling reference added to a throwaway copy of a real
register file, and/or a real register change with no disposition
filed), observing the new job fail, then removing the fixture before
merge — never introduced on Ledgerkit's real `main`, the same
discipline `docs/ci-enforcement-setup.md` already requires for Axiom
Dev's own `ci-required` gate.

## 9. Acceptance criteria

Each states the requirement, starting fixture, independently
established expected outcome, verification method, required evidence,
and failure condition — per the authorising prompt's own format.
**AC1–AC16, AC19–AC20, AC29–AC31, AC34–AC49 are behavioural** (a specific
code output, independently runnable and falsifiable without
interpretation); **AC17–AC18, AC21, AC32–AC33 are process criteria**
(that a review/acceptance-test/integration/documentation activity
actually happened, and was disclosed honestly) — a materially
different kind of check, named explicitly rather than left in one
undifferentiated table. AC22–AC28 are Finding A's drift-enforcement
contract tests, each independently falsifiable against a concrete
disposition/waiver fixture.

| # | Requirement | Starting fixture | Expected outcome | Verification method | Evidence | Failure condition |
|---|---|---|---|---|---|---|
| AC1 | Duplicate ID fails closed, register-wide | Two files declaring the same id (§5, fixture 1) | `check_duplicate_ids` returns one diagnostic naming both paths; `find()` does not silently omit the id | Unit test | Test output | Diagnostic missing, or `find()` still silently drops the id |
| AC2 | Dangling `resolved_into` detected, forward direction | `resolved_into` naming a nonexistent id (§5, fixture 2) | Flagged as dangling (target absent) | Unit test | Test output | Not flagged, or flagged as the wrong diagnostic kind |
| AC3 | Non-reciprocal `resolved_into`/`resolves` detected, forward direction | Target exists but doesn't reciprocate (§5, fixture 3) | Flagged as non-reciprocal | Unit test | Test output | Not flagged |
| AC4 | Legitimate reciprocal pair not flagged | Correct `resolved_into`/`resolves` pair on both records | No diagnostic | Unit test | Test output | False positive on correct data |
| AC5 | `axiom-dev#9` fixed | Missing reviewer metadata + scope conflict (§4) | `derived.status: CONTESTED`, reason naming the conflict | Unit test | Test output | Still returns `UNCERTAIN`, or returns `CONTESTED` for the wrong reason |
| AC6 | Fix is additive, not a blanket inversion | Missing reviewer metadata, no scope manifest | `derived.status: UNCERTAIN`, unchanged | Unit test | Test output | Behaviour changed from pre-fix |
| AC7 | No regression in existing `translate()` behaviour | Full existing 32-test native-adapter suite | Every existing assertion unchanged | Differential test run, before/after | Before/after test output diff | Any existing test's expected result changes |
| AC8 | `related()` follows only explicit links | A record with `related`/`resolved_into`/`resolves` set | Returns exactly those linked claims' `get()`-shaped results, `dangling: true` where applicable | Unit test | Test output | Transitive/inferred links appear, or a dangling link has no marker |
| AC9 | `related()` on a nonexistent id | `claim_id` absent from register | `NotFoundError` | Unit test | Test output | Silent empty result or wrong exception |
| AC10 | `impacted()` modified/deleted/renamed/added cases | Design §6's 12 named fixtures (§6 above) | Exactly the named flag/no-flag outcome per fixture | Unit test per fixture | Test output per fixture | Any fixture's outcome diverges from design §4/§6 |
| AC11 | `impacted()` upstream two-case rule, both directions | Design §6 fixtures 6–8 (§6 above) | Not-yet-bumped flagged; just-bumped-stale-manifest flagged; already-current not flagged | Unit test per case | Test output per case | Either flagged case silently unflagged, or the unflagged boundary case wrongly flagged |
| AC12 | `InvalidChangeSpec` for malformed input | Change record missing `base`/`head`, or `renamed` missing `old_path` | `InvalidChangeSpecError` raised | Unit test | Test output | Silently accepted or wrong exception |
| AC13 | `impacted([])` is not an error | Empty change list | `[]` | Unit test | Test output | Exception raised |
| AC14 | No automatic semantic verdict anywhere | Full `impacted()`/`related()` output across all fixtures above | No field asserts correctness/incorrectness, only possible-impact/relationship facts | Code inspection + test-output review | Independent reviewer's direct inspection of returned dict shapes | Any output field implies a correctness judgement |
| AC15 | Synthetic contract tests run automatically, no new CI job needed | Every new test file under `tests/` (§8.1 point 1) | Existing `python-unit-tests` job picks them up with zero workflow changes | CI job run | CI log | A new test file is not executed, or a new job was added unnecessarily |
| AC16 | `ci-required` aggregate unaffected | No new Axiom-Dev-side job added (§2, §8.1) | `REQUIRED_JOBS`/workflow `needs:` sync test still passes with no changes | `test_ci_required_gate.py` | CI log | That test fails, or a new job was in fact added, contradicting §8.1's own finding |
| AC17 | Independent review, isolation disclosed honestly | This plan + implementation PR | Fresh-context (or stronger) review performed, isolation level named, not overstated | Independent review dispatch | Review report naming its own isolation level | Review skipped, or isolation overstated |
| AC18 | Fresh-context acceptance test, same discipline as Stage 2.2 | The merged implementation | A fresh-context pass retrieves `related`/`impacted` results and independently confirms them against the real records | Fresh-context dispatch + independent verifier | Dispatch transcript/report | Isolation claimed stronger than achieved |
| AC19 | Dangling `resolves`, reverse direction, missing target | `resolves` naming a nonexistent id, no corresponding `resolved_into` anywhere (§5, fixture 5) | Flagged as dangling (reverse direction) | Unit test | Test output | Not flagged — this is exactly the shape the original single-direction algorithm would have passed silently |
| AC20 | Non-reciprocal `resolves`, reverse direction | Target exists but its own `resolved_into` doesn't point back (§5, fixture 6) | Flagged as non-reciprocal (reverse direction) | Unit test | Test output | Not flagged |
| AC21 | Consumer-side CI enforcement actually wired into Ledgerkit | PR B's real Ledgerkit integration (§8.3) | Ledgerkit's own CI runs `check-drift` against its real register in a dedicated job; a seeded real-shaped fault fails it | PR B's own CI run against a disposable seeded-fault branch (never on Ledgerkit's real `main`) | CI log from the disposable branch, reverted before merge | Ledgerkit's CI remains unchanged by this stage, or the seeded fault is demonstrated only in Axiom Dev's own fixtures |
| AC22 | Unrelated source change passes | A change touching no claim's dependencies | `check-drift` exits 0 | Integration test (synthetic) + PR B real-data run | Test/CI output | Flagged despite no dependency touched |
| AC23 | Relevant change without disposition fails | A change touching a claim's `implementation[]`, no sidecar filed | `check-drift` exits 1, names the claim | Integration test | Test output | Exits 0, or fails without naming the claim |
| AC24 | Relevant change with valid disposition passes — **corrected after native Codex review, then again after prompt 011's Finding 1** | A real Git repo (per §7.5's own requirement): a commit touching the flagged path, then a disposition commit whose `acknowledged_paths` entry names that exact path's real blob hashes at the merge-base and `candidate_head` revisions (`git rev-parse <rev>:<path>`, not a commit SHA — §7.3) | `check-drift` exits 0 | Integration test, real Git commits | Test output | Still exits 1 despite a matching disposition, or the test fixture substitutes an uncommitted sidecar value instead of exercising real commits |
| AC25 | Stale disposition fails — **corrected after native Codex review, then again after prompt 011's Finding 1** | Same real-commit setup as AC24, but a **further** real commit changes the **same flagged path's content again** after the disposition was filed (not merely any later commit, and not merely a different commit SHA via squash/rebase with unchanged content) | `check-drift` exits 1 — the path's current blob hash no longer matches the disposition's recorded `reviewed_after_blob` | Integration test, real Git commits | Test output | Exits 0 on a stale disposition, **or** wrongly exits 1 for an unrelated later commit that never touches the acknowledged path's content, **or** wrongly exits 1 after a squash/rebase that preserves content but changes commit identity (exactly the regression AC38/AC39 test directly) |
| AC26 | Upstream bump without re-review fails, **including the no-scope-manifest case** — **corrected after native Codex review** | Two sub-cases: (a) a claim with a scope manifest, `compatibility_target` changed, manifest's `source_pin` not updated; (b) a claim with **no** scope manifest at all, bumped directly in the same commit (the exact shape design §4's own `impacted()` rule deliberately does not flag, confirmed per its own settled exemption) — both with no disposition naming the new value | `check-drift` exits 1 for **both** sub-cases — sub-case (b) is the one a naive "only consult `impacted()`'s own findings" implementation would wrongly pass | Integration test, both sub-cases | Test output, both sub-cases | Exits 0 for either sub-case — sub-case (b) passing silently is exactly the gap Codex's review found in this criterion's first draft |
| AC27 | Explicit waiver passes, visibly | A disposition with `disposition: waived` and a matching binding key | `check-drift` exits 0, JSON report names the waiver explicitly | Integration test | Test output (inspect the JSON report content, not only the exit code) | Exits 1 despite a valid waiver, or exits 0 with no visible waiver marker (silently indistinguishable from an ordinary pass) |
| AC28 | Malformed disposition or invalid revision fails closed | A disposition missing `reviewed_by`; separately, a `base`/`head` that does not resolve in the checkout | `check-drift` exits 1 (malformed disposition) or 2 (unresolvable revision) — never 0 | Integration test, both sub-cases | Test output | Either sub-case exits 0, silently treating it as "no impact" |
| AC29 | Bare-path-plus-parenthetical reference resolves | Fixture mirroring `LK-DIV-INCLUDE-002`'s real shape, leading token exists (§5.5.2) | Resolves at file level, no `unresolved_reference` diagnostic, participates in `impacted()` matching | Unit test | Test output | Still flagged as unresolved, or does not participate in matching |
| AC30 | Same shape, nonexistent leading token, falls through safely | Same shape, leading token does not exist in the fixture repo | `unresolved_reference` diagnostic, unchanged from pre-normalisation behaviour | Unit test | Test output | Silently resolved to the wrong path, or crashes |
| AC31 | Evidence-ref Ledgerkit-local determination, both directions | One `ledgerkit/`-prefixed evidence ref, one bare-URL evidence ref | The first is existence-checked; the second is not checked at all | Unit test | Test output | Either direction misclassified |
| AC32 | `check-drift` interface and exit codes match §8.2 exactly | A representative run of each exit-code case (0/1/2) | Exit codes match §8.2's table; JSON report present on stdout for 0/1, a clear error on stderr for 2 | Direct CLI invocation, all three cases | Command output/exit code, captured | Any case's exit code or output shape diverges from §8.2 |
| AC33 | Documentation consistency (Finding E) reconciled | `phase-02-template.md`'s "Planned" status line and stale minimum-reading-path pointer, plus `planning/ROADMAP.md`'s separate stale Phase 2 section heading (§10 below) | All three corrected; remaining "Phase 2 ... Planned" mentions confirmed to be dated historical records, correctly left unchanged | Direct grep/read across active planning docs | Diff of the corrective commit | A stale status reference in an *active* (non-historical) document found after this round and left uncorrected |
| AC34 | Register-wide scan catches malformed records, not only valid-claim impact — **added after native Codex review** | Fixture 7 (§5.4): a register file with invalid YAML or missing `id`, no valid claim otherwise impacted | `check-drift` exits 1, naming the malformed file and its error, **even though** `impacted()` reports no finding at all | Unit test + integration test | Test output | Exits 0 because no valid claim was impacted — exactly the gap Codex's own finding named, where a malformed file silently disappears from every scan that only iterates `index.records` |
| AC35 | Required source-revision information actually enforced, not only stated — **added after native Codex review** | Fixture 9 (§5.4): a claim with `compatibility_target` missing, and separately one with `"latest"` | `check_source_revisions` flags both; `check-drift` exits 1 for either | Unit test + integration test | Test output | Exits 0 for either case, or the check does not exist at all — the exact gap Codex's finding named, including that the matrix cited a nonexistent "AC4.4" for this requirement |
| AC36 | Dangling explicit `related:` link caught by the mechanical gate, not only surfaced at read time — **added after native Codex review** | Fixture 8 (§5.2): a claim with `related: [<nonexistent id>]`, no `resolved_into`/`resolves` involved | `check_dangling_relationships` flags it (existence-only); `check-drift` exits 1 | Unit test + integration test | Test output | Not flagged, or `check-drift` still exits 0 because it never calls `related()` or scans `related:` directly — the exact gap Codex's finding named, contradicting design §4's explicit CI-catches-dangling-related-links requirement |
| AC37 | Divergent base branch correctly excluded from candidate attribution — **added after prompt 011's Finding 2, real-repo fixture, not only the manual reproduction in §7.1** | Two real branches, an unrelated commit landing on base after the feature branch forks (§7.1's own worked example, automated) | `check-drift`'s change-record construction, using `git merge-base`, excludes the base-only path entirely | Integration test, real Git commits | Test output | The base-only path appears in the change set at all — the literal defect a two-revision diff produces, confirmed reproducible |
| AC38 | Legitimately reviewed squash merge preserves a valid disposition — **added after prompt 011's Finding 1, real-repo fixture** | §7.1's own worked example, automated: review on a feature branch, file a disposition, squash-merge to `main` | `check-drift` exits 0 post-merge; the blob-based binding is unaffected by the commit-identity change | Integration test, real Git commits (actual `git merge --squash`) | Test output | Exits 1 post-merge because the binding is (still) keyed to commit identity rather than content — the exact regression this round exists to prevent |
| AC39 | Rebase preserving reviewed content preserves a valid disposition | Same pattern as AC38, using `git rebase` instead of squash | `check-drift` exits 0 post-rebase | Integration test, real Git commits | Test output | Exits 1 post-rebase |
| AC40 | Before/after blob binding rejects a coincidentally-matching different transition | A disposition reviewed for transition `blob_A -> blob_B`; a later, unrelated edit also happens to leave the path at `blob_B` but started from a different `blob_C` | `check-drift` treats this as a **new**, undispositioned finding — `reviewed_before_blob` does not match `blob_C` | Integration test, real Git commits | Test output | The old disposition is wrongly treated as still covering the new transition because only the resulting content was compared |
| AC41 | Upstream transition binding rejects a reversed/repeated bump | A disposition covering `compatibility_target: 1.52.3 -> 1.52.4`; a later change bumps it `1.52.4 -> 1.52.5` then back to `1.52.4` | `check-drift` treats the second `-> 1.52.4` transition as a **new**, undispositioned finding | Integration test | Test output | The original disposition is wrongly treated as still covering the reversed transition because only the destination value was compared |
| AC42 | Dependency changed while a claim's reference to it is simultaneously removed — obligation retained — **added after prompt 011's Finding 3** | A single change both edits `dep.py` and removes the claim's `implementation[]` entry naming it | §7.4's base-vs-head obligation diff flags the claim; `check-drift` exits 1 without a matching disposition | Integration test, real Git commits | Test output | Exits 0 — `impacted()` alone, reading only `candidate_head`, has nothing left to attribute the change to |
| AC43 | Claim deleted outright — obligation retained, distinct from correct supersession — **fixture column corrected after independent review** | **Two fixtures, both required, not one**: (a) a claim file deleted with no `resolved_into`/`resolves` record anywhere; (b) a second, separate claim retired via a correct `resolved_into`/`resolves` reciprocal pair, record preserved | (a) §7.4 flags the bare deletion; `check-drift` exits 1. (b) The legitimate supersession is **not** flagged at all | Integration test, both fixtures | Test output, both fixtures | Fixture (a) exits 0 (missed deletion), **or** fixture (b) is wrongly also flagged (false positive on the legitimate case) — the second half was previously only named in this row's own "Failure condition" column, with no corresponding fixture specified to actually build it against |
| AC44 | Unresolved local reference fails unconditionally, independent of any `impacted()` finding — **added after prompt 011's Finding 4** | A claim with a genuinely broken `implementation[]` reference (fails §5.5.1's normalisation fallback too); the change set touches an unrelated file only | `check_unresolved_references` flags it; `check-drift` exits 1 despite `impacted()` returning `[]` | Integration test | Test output | Exits 0 because nothing in the change set happened to trigger `impacted()` — exactly Finding 4's own named gap |
| AC45 | Historical `pinned_at` evidence validated against its own pin, not current `HEAD` | An `evidence[]` item with an explicit `pinned_at` naming an older revision at which its `ref` existed but no longer does at `candidate_head` | `check_unresolved_references` validates against `pinned_at`, not `candidate_head` — no failure | Integration test | Test output | Failure reported because the check validated against `candidate_head` instead of the evidence's own stated pin — a boundary case Finding 4's own table names explicitly |
| AC46 | Two-PR dependency-removal evasion closed — **added after prompt 012's "dependency removal" finding** | Real two-PR Git fixture: PR 1 removes a claim's `implementation[]` reference to `dep.py` with `dep.py` itself untouched (merged); PR 2, later, edits `dep.py` freely, now referenced by no claim | `check-drift` flags PR 1 itself (reference removed, no disposition, §7.4's unconditional rule) — the obligation is caught at removal time, before PR 2 can ever exploit the gap | Integration test, real Git commits across two sequential merges | Test output for both PRs | PR 1 passes with no disposition required (the exact evasion this finding names), confirming the obligation was never raised at the only point it could have been |
| AC47 | Non-fast-forward push rejected, not silently misattributed — **added after prompt 012's "Git comparison" finding** | A real disposable repository: a force-push to the evaluated branch such that the previous `before` SHA is no longer an ancestor of the new `after` SHA | `check-drift` exits 2 ("unsupported non-fast-forward update"), building no change record at all | Integration test, real Git commits (actual history rewrite + force-push semantics, reproduced locally) | Test output | `check-drift` silently computes a merge-base against an unrelated common ancestor and reports a misleading diff instead of rejecting the comparison |
| AC48 | §7.4's obligation diff does not false-positive on a reformatted, semantically-null reference edit — **added after independent review** | A claim's `implementation[]` entry's trailing parenthetical commentary is reworded; the resolved file path is unchanged | `check-drift` exits 0 — no dependency-removal finding | Integration test, real Git commits | Test output | A disposition-requiring finding is raised for a no-op change, confirming the extraction used a literal string comparison instead of §5.5.1/§6's shared normalisation |
| AC49 | §7.4's per-pair removal check does not duplicate — or introduce — a finding for a legitimate retirement — **corrected again after a second native Codex review, to align with AC43/§7.4's own already-settled outcome** | Two sub-cases of a claim retired via a correct `resolved_into`/`resolves` pair, record preserved: (a) its `implementation[]`/`tests[]` list left unchanged; (b) that list simultaneously cleared | `check-drift` raises **zero** findings for either sub-case — consistent with AC43 and §7.4's own text, which excludes a properly-retired claim from the claim-presence check entirely (record still exists) and from the per-pair check (explicitly exempted). The original draft of this row wrongly expected "exactly one" finding, confusing this case with the AC43(a) *bare-deletion* case, which does produce exactly one (claim-presence) finding | Integration test, real Git commits, both sub-cases | Test output | Any finding raised for either sub-case — zero is the only correct outcome for a properly-retired claim, matching AC43 |
| AC50 | A `removed_dependency` disposition binds to the specific reference *field* it was reviewed against, not only the path — **added after prompt 014's own finding** | A single claim naming the same file from two distinct fields (`implementation` and `tests`), both references removed in the same commit; a disposition entry acknowledging only the `implementation` removal (`field: implementation`) | `check-drift` still fails for the separate, unreviewed `tests` removal on that same path; passes for both only once each field's own entry is filed | Integration test, real Git commits | Test output | A disposition naming only `path` (no `field`, as in the pre-fix schema) silently clears **both** fields' removals — the real counterexample reproduced before this fix existed |
| AC51 | A non-*list* `related:` field is itself a finding, not a crash | `related: 42` (valid YAML, invalid shape) | `check_dangling_relationships` reports it; `check-drift` does not raise `TypeError` | Unit test | Test output | Uncaught exception, or the field silently treated as empty |
| AC52 | A non-string or missing `upstream.project` is itself a finding, and is excluded from transition detection rather than silently mismatched later | `upstream.project: 42` alongside a genuine `compatibility_target` bump in the same commit | `check_source_revisions` reports the malformed `project`; `detect_upstream_changes` excludes the transition from its result set; **no genuine, undisposed bump passes silently with zero findings anywhere** | Integration test, real Git commits | Test output | The bump produces zero findings (the real counterexample reproduced before this fix: a claim silently skipped from its own transition's group because the round-tripped string form of `project` no longer equality-matched the native value) |
| AC53 | A disposition entry's present-but-wrong-typed blob hash, or an incomplete `acknowledged_upstream_transition` structure, is itself a `malformed_disposition` finding, not silently treated as "doesn't cover this finding" | A table-driven matrix: `reviewed_before_blob`/`reviewed_after_blob` as a non-empty-string violation (int, list, empty string); `acknowledged_upstream_transition` missing `from`, missing `to`, or either as empty/non-string | `_disposition_is_malformed` returns `True` for every case; `check-drift` reports `malformed_disposition`, naming the claim | Unit test, table-driven (`subTest` per case) | Test output, all cases | Any case silently passes `_disposition_is_malformed`, indistinguishable from a genuine future "not yet reviewed" finding |
| AC54 | A non-*list* `evidence:` field is itself a finding, not silently skipped — **added after native Codex review of this PR's own final head, commit `9555117` (prompt 015)** | `evidence: 42` (valid YAML, invalid shape), alongside empty `implementation[]`/`tests[]` | `check_unresolved_references` reports it (`field: "evidence"`); `check-drift` raises the finding, not a clean pass | Unit test | Test output | `extract_dependency_paths` silently treats the malformed field the same as an absent one (by design, for crash-safety) and nothing else reports it, so the comparison exits clean with zero findings — the real counterexample reproduced before this fix existed |
| AC55 | A symlinked discovery marker (`knowledge/README.md` itself, not the `register:` directive's own target) is rejected closed, not silently misread as an empty default register — **added after native Codex review of this PR's own final head, commit `9fb57cc` (prompt 015)** | A real tracked `knowledge/README.md -> ../marker.md` symlink, with `marker.md` itself naming the real register via `register:` | `resolve_register_relative_at_revision` raises `RevisionError`; `check-drift` exits `2` | Integration test, real Git commit | Test output | `git show <rev>:knowledge/README.md` returns the symlink's target text, not the real marker's content, so the directive is never found and the function silently falls back to the generic default register — the real counterexample reproduced before this fix existed, with `api.impacted()`'s own working-tree read disagreeing (it follows the symlink) |

## 10. Documentation consistency (Finding E)

Corrected in this same revision, in `planning/phase-02-template.md`
directly (not a new document, per the instruction to keep supplementary
material to a minimum):

- Its own status line ("Phase 2 is Planned") — stale since Stages 2.1
  and 2.2 both completed; corrected to "In progress."
- Its minimum-reading-path step 3, which still named
  `phase-02-stage-2.2-plan.md` as "currently" the stage being executed
  and only credited Stage 2.1 as completed/archived — corrected to
  name this document and its predecessor as the current stage, and to
  credit both Stage 2.1 **and** Stage 2.2 as completed/archived.
- **`planning/ROADMAP.md`'s own Phase 2 section *heading*** — "## Phase
  2 — Practical value, then template extraction (Planned)" — missed
  by the prior round's reconciliation, which corrected the Phase
  overview *table's* status cell and a later "none of Stage 2.1's
  BUILD work has started" sentence, but not this separate heading. A
  direct grep for the literal string, performed specifically because
  the authorising prompt names this exact heading as a known
  discrepancy, found it still stale; corrected to "(In progress)" in
  this same commit — found by actually checking for it, not by
  assuming the prior round's broader pass had already caught every
  instance.

No other active planning document was found, this round, still
describing Phase 2 as "Planned" or pointing to Stage 2.2 as the
current stage — `planning/phase-02-roadmap-refinement.md` and
`planning/phase-02-planning-review.md` both still contain a "Phase 2
... Planned" sentence, but both are dated historical records of the
project's state *at the time each was written* (2026-11-22 and
earlier); per `phase-02-template.md`'s own explicit convention
("never edited to read as if its own history were different"),
these are correctly left unchanged, not further stale references.
`planning/CONTEXT.md` and `README.md` were already corrected in the
prior round (`planning/prompts/009-...md`'s own PR). This is a
narrower, targeted correction, not a repeat of that round's broader
reconciliation.

## 11. Delivery sequence

**Two-PR pattern, confirmed appropriate, continuing Stage 2.2's own
precedent:**

**Contract-first sequencing, made explicit per prompt 011's Finding
5** — this plan's own acceptance criteria (§9) and fixtures (§5/§6/§7)
already constitute the governed behavioural contract; PR A's own
workstream order (§7 of the authorising prompt, Workstreams A–E)
writes/reviews each capability's fixtures and expected outcomes
**before** implementing the corresponding production code for that
same capability, mirroring Stage 1.4's own established convention
(`contracts/documentation-schema-validator.md` and its fixtures
predating the validator they govern) — not a new process invented
here, applied for the first time to this module's integrity/drift
surface.

1. **PR A — Axiom Dev library.** §4 (issue #9 fix), §5 (integrity
   functions, including §5.0/§5.3/§5.4's new unconditional checks and
   §5.5's normalisation rule), §6 (`related`/`impacted`, unchanged
   public signature), §7 (the drift-enforcement contract, merge-base
   comparison, content-hash disposition binding, and the base-vs-head
   obligation diff, as library-level support — `integrity.py` exposes
   the functions `check-drift` needs, but the CLI subcommand itself is
   also part of this PR, §8.2), all against Axiom Dev's own synthetic
   fixtures — including the real-Git-commit fixtures AC37–AC45 require
   (squash merge, rebase, divergent base, claim/dependency removal, all
   exercised via disposable temporary repositories, §2's test-support
   helpers) — **no live Ledgerkit checkout required**, exactly Stage
   2.2 PR 2a's pattern. Deliverable: a mergeable, independently
   reviewed Axiom Dev PR with AC1–AC20, AC22–AC32, AC34–AC45
   demonstrated. **AC21 is entirely PR B's own deliverable, not split
   into a synthetic half** (unlike AC22–AC28/AC37–AC45, which genuinely
   have both a synthetic and, where applicable, a real-data method) —
   AC21 is specifically about wiring into Ledgerkit's own CI, which has
   no meaningful synthetic-only form.
2. **PR B — Ledgerkit consumer verification and CI wiring.** Once PR A
   merges and Axiom Dev's own pinned revision is bumped (mirroring
   `PINNED-REVISION.md`'s existing convention):
   - Independently re-verify §5's integrity checks and §6's
     `related`/`impacted` against Ledgerkit's real compat-register —
     confirming, for instance, that the real register's existing
     `LK-DIV-INCLUDE-001`/`LK-DIV-INCLUDE-002` entries are not flagged
     as dangling, and that a real historical Ledgerkit commit touching
     a real claim's `implementation[]` path produces the expected
     `impacted()` flag (AC17/AC18, unchanged).
   - Add the `register-drift` job to `.github/workflows/tests.yml`
     exactly as §8.3 specifies, with `fetch-depth: 0` and the explicit
     `ref:` pin to the real candidate head.
   - Demonstrate the negative-fixture discipline (§8.4) on a disposable
     branch, never real `main` (AC21) — including, where practical, a
     real squash-merge or rebase of a disposable, reviewed branch
     (AC38/AC39's own pattern, re-run against Ledgerkit's real CI, not
     only Axiom Dev's synthetic fixtures).
   - Add the brief usage note to `dev-docs/compat-register/README.md`
     (§8.3).
   - **Does not** configure Ledgerkit's GitHub repository settings
     (§8.1 level 4) — names the exact required owner action instead
     (§12).

This plan **does not execute either PR** — both require independent
review and explicit human approval first (§12).

## 12. Approval gates and owner decisions

1. This plan, independently reviewed, before PR A BUILD starts
   (`AGENTS.md` §2, §11) — not granted by this document's own
   existence.
2. PR A merging before PR B begins — same dependency Stage 2.2 used.
3. **Resolved** by `planning/prompts/011-stage-2.3-final-corrective-amendment-and-implementation.md`
   §5: within-comparison identity/dependency changes are in scope
   (§5.6, §7.4); comprehensive cross-revision historical traversal
   remains an explicit, named, accepted deferral — not an open
   decision any longer.
4. **Owner decision required, separately**: whether to configure
   Ledgerkit's GitHub repository settings to make the new
   `register-drift` check a merge-enforced (level 4) requirement, once
   PR B exists and the check name is known, **and** whether to add a
   required-reviewer count/CODEOWNERS rule on Ledgerkit's `main` — the
   latter is the actual mitigation for §7.3's disclosed
   self-certified-disposition gap (a mechanical content-match check
   cannot substitute for a human merge-review requirement that
   currently does not exist on Ledgerkit, confirmed §1) — not
   performed by this plan or its eventual PRs.
5. Stage 2.3 marked Completed in `planning/ROADMAP.md` only after
   independent acceptance-criteria demonstration and explicit owner
   confirmation, per `docs/development-lifecycle.md`'s phase-acceptance
   procedure — the same gate Stage 2.1 and Stage 2.2 both used.

## 13. Review disposition

**Round 1** (native Codex review, PR #11 commit `a73b312`): two
genuine findings, both fixed — §5.2's dangling-reference check scanned
only the `resolved_into` direction (fixed: both directions, AC19/AC20);
§11's (then §8's) delivery sequence could satisfy every original
acceptance criterion without wiring the gate into Ledgerkit's own CI
(fixed: PR B now requires that wiring, AC21).

**This round** (`planning/prompts/010-...md`, independent
implementation-readiness assessment, 2026-12-13): five findings, all
addressed —

- **Finding A** (incomplete source-drift enforcement): no prior
  document specified how `impacted()` becomes a CI failure. Added §7
  in full: revision establishment, change-record construction,
  upstream-bump detection, the disposition/waiver sidecar design and
  its exact binding rule, and the seven-condition acceptance table
  (AC22–AC28).
- **Finding B** (real-register compatibility): performed a full,
  direct inventory of all 49 live entries (not a sample), confirmed
  100% of non-colon references resolve under a deterministic,
  filesystem-verified normalisation rule, and that zero entries are
  genuinely ambiguous or malformed. Added §5.5, with fixtures mirroring
  the real shapes exactly (AC29–AC31). No Ledgerkit record corrections
  were needed.
- **Finding C** (traceability): added §3's requirements-to-acceptance
  matrix, surfacing one previously-unnamed deferral (historical ID
  reuse) that now requires an explicit owner decision (§12) rather than
  being silently absent.
- **Finding D** (test-level conflation): distinguished the five
  enforcement levels explicitly (§8.1), and, in doing so, found the
  prior draft's own `.github/scripts/ci_integrity_gate.py` proposal
  was unnecessary complexity — Axiom Dev's existing `python-unit-tests`
  job already covers synthetic contract tests with no workflow change.
  Removed it (§2); specified the real new job belongs in Ledgerkit's
  own CI (§8.3) with a concrete, minimal consumer-validation CLI
  interface (§8.2) and exit-code contract (AC32).
- **Finding E** (documentation consistency): corrected
  `phase-02-template.md`'s stale "Planned" status and stale
  minimum-reading-path pointer, and — found only by directly grepping
  for the exact heading the authorising prompt named, not assumed
  already fixed — `planning/ROADMAP.md`'s own separate stale Phase 2
  section heading, missed by the prior round's reconciliation (§10,
  AC33).

Neither this round's findings nor round 1's required reopening the
already-settled `related()`/`impacted()` interface design (§6) itself
— every correction was specific to this plan's own content, consistent
with the authorising prompt's instruction not to reopen settled
architectural decisions without a demonstrated material defect.

**Round 3** (native Codex review of this Finding-A–E revision, same
PR, commit `4e5788f`): two further genuine findings, both fixed —

- **P1**: §7.3's original disposition-binding design was logically
  circular — binding an acknowledgement to "the exact repository
  `head` it was made against" is impossible for a version-controlled
  sidecar file, since committing the disposition itself necessarily
  produces a new `head` the disposition could not have recorded in
  advance. **Fixed**: rebound to the specific dependency path's own
  last-touch commit (`git log -1 --format=%H -- <path>`), which the
  disposition's own commit does not change — removing the circularity
  and, as a side benefit, making staleness detection more precise
  (only a further change to the *same* path invalidates it, not any
  unrelated later commit). AC24/AC25 corrected to match, and the
  acceptance-test requirement was strengthened to require fixtures
  built from real Git commits, not substituted SHA values.
- **P2**: the Ledgerkit CI YAML example's `--head` used bare
  `github.sha`, which GitHub Actions sets to an ephemeral, locally
  created merge-commit SHA on `pull_request` events — not the PR's
  actual head commit, and a value that changes whenever the base
  branch updates even with no candidate change. **Fixed**: uses
  `github.event.pull_request.head.sha` with a `github.sha` fallback
  for the `push` case, matching §7.1's own prose contract, which the
  YAML example had not actually carried through correctly.

**Independent fresh-context review** (dispatched in parallel with
round 3's Codex request, against the same commit `4e5788f`;
independently re-derived Finding B's entire 49-entry inventory from
the real Ledgerkit register rather than trusting this plan's table,
and independently re-confirmed Finding D/E's claims against the real
code/CI/settings rather than this plan's narrative) found the same
two Codex defects above (confirming them independently, not merely
restating them) **plus three further genuine findings, not previously
caught**, all fixed:

- §3's traceability matrix cited "ADR 0002 Decision 4" for the
  duplicate-ID/stable-identity rows — that decision is actually about
  the documentation-schema validator's deferral to Stage 1.1, unrelated
  to identity. **Fixed**: corrected to ADR 0008 Decision 4, matching
  how `knowledge-api-design.md` §2 already, correctly, cites the same
  requirement.
- §7.3/§7.4 did not disclose that a disposition's `reviewed_by` field
  is checked only for presence, never for actual independence from the
  triggering change's author — a real honesty gap relative to this
  project's own existing precedent (`knowledge-api-design.md` §3b's
  explicit "necessary, not sufficient" disclosure for `verified_by`).
  **Fixed**: added the same disclosure, named the concrete exploit
  (a single unreviewed commit on Ledgerkit, which has no merge-enforced
  review today, could touch a dependency and self-author a matching
  disposition in one commit), and named this as, in miniature, the
  same authority-over-the-record problem Stage 2.4a addresses at
  larger scale — without pulling that stage's scope into this one;
  §12's owner-decision list extended to name the actual mitigation
  (a required-reviewer/CODEOWNERS rule on Ledgerkit, not a new
  protected-oracle mechanism).
- §11's PR A deliverable list said "AC21's real-data half is PR B's,"
  wrongly implying AC21 had a synthetic half elsewhere, unlike
  AC22–AC28 which genuinely do. **Fixed**: reworded to state AC21 is
  entirely PR B's deliverable.

**Isolation actually achieved**, stated per `docs/agent-isolation.md`'s
own taxonomy, not overstated: **Level 2 — fresh-context dispatch, same
operator/session, best-effort isolation**, not mechanically enforced.
The reviewer had no prior conversation history and independently
re-derived its conclusions from the real repositories and GitHub's
API rather than trusting this plan's or the orchestrating session's
own narrative — but it was dispatched by, and shares tooling/
credentials with, the same session whose work it reviewed.

**Round 4** (native Codex review of the above corrections, same PR,
commit `32b2baa`): two further genuine findings, both fixed —

- **P1**: §7.2/§7.4's disposition-requirement trigger relied solely on
  whether `api.impacted()` itself returned a finding for an upstream
  bump, but design §4's own settled, correct exemption (a claim with
  no scope manifest, already bumped to `head`, is not flagged by
  `impacted()` itself — nothing for that function to compare) meant
  exactly that shape of legitimate bump could pass `check-drift` with
  **no** disposition at all, contrary to AC26's own stated
  requirement. **Fixed**: `check-drift` now performs its own direct
  `compatibility_target` diff, independently of `impacted()`'s own
  narrower rule, and requires a disposition for **any** detected bump
  regardless of whether `impacted()` separately flags it. AC26
  extended with the explicit no-manifest sub-case Codex's own finding
  named. This did not require reopening `impacted()`'s own settled
  design — the fix is entirely in `check-drift`'s own, separate
  trigger logic.
- **P2**: §3's traceability matrix asserted malformed-record detection
  was "already mechanically enforced, pre-existing," true only for a
  direct `get()` lookup, not for any register-wide scan this stage
  adds — a malformed file (bad YAML, missing `id`) is silently invisible
  to every check that only iterates `index.records`, including this
  stage's own new duplicate/dangling/drift checks, since
  `load_register` never adds it to `records` in the first place.
  **Fixed**: added §5.0, a new `check_malformed_records` function
  reading the already-populated `malformed_by_stem`, called
  unconditionally by `check-drift` and failing closed regardless of
  whether any valid claim was impacted; §3's row corrected; AC34 and
  fixture 7 added. **Also found and fixed while locating where to add
  this**: the "Concrete seeded-fault fixtures" bullet list (fixtures
  1–6) that AC1–AC4/AC19/AC20 already cited by number had been
  dropped entirely from an earlier draft of this document during a
  prior round's rewrite — restored, not reinvented, matching exactly
  what those acceptance criteria already assumed existed.

Both rounds' fixes are consistent with the discipline this document
and the authorising prompt apply throughout: a genuine gap in this
stage's *new* content is fixed; an already-reviewed, correct design
elsewhere (`impacted()`'s own settled exemption) is not second-guessed
merely because this stage's own gate needs a stronger rule than that
design ever promised to provide on its own.

**Round 5** (native Codex review of round 4's fixes, same PR, commit
`91ccc11`): two further genuine P2 findings, both fixed —

- §5.4 (and §3's traceability matrix) stated the required
  source-revision rule as a requirement but never actually enforced
  it: no `check_*` function existed for it, `check-drift` never called
  one, and §3 cited a nonexistent "AC4.4" that was never defined in
  §9. **Fixed**: added `integrity.check_source_revisions`, called
  unconditionally by `check-drift`; AC35 replaces the dangling
  citation.
- §5.2's dangling-relationship scan covered `resolved_into`/`resolves`
  in both directions but never scanned explicit `related:` links, and
  `check-drift` never calls `api.related()` either — so a dangling
  `related` reference could never make CI fail, contradicting design
  §4's explicit requirement that it be caught mechanically, not only
  surfaced at read time. **Fixed**: `check_dangling_relationships`
  also existence-checks `related:` targets (no reciprocal-link
  requirement, since `related` is intentionally one-directional); AC36
  added.

This is this PR's fifth corrective round. Each of the five rounds
has fixed a real, independently-confirmed defect — none disputed,
none deferred without an explicit, named reason (§3's own remaining
deferral, historical ID reuse, is the one exception, and it is named
as such, not silently absent).

**Round 6 — a sixth genuine Codex finding (squash-merge disposition
staleness) was disclosed as an open item to the repository owner
rather than fixed in-session, per the bounded corrective-cycle policy
having already been exceeded.** The owner's subsequent authorising
prompt
(`planning/prompts/011-stage-2.3-final-corrective-amendment-and-implementation.md`)
both accepted that finding and specified four further, related
findings of its own (merge-base comparison semantics; preserving
review obligations across claim/dependency removal; unconditional
local-reference enforcement; acceptance/documentation consistency).
**All five addressed, each reproduced with a real disposable Git
repository before being fixed, not only argued theoretically**, per
that prompt's own explicit instruction:

- **Finding 1** (disposition bindings surviving history rewriting):
  reproduced directly — a real `git merge --squash` changed the
  last-touch commit SHA for an unchanged file, confirming the round-4
  binding design broke on exactly the ordinary workflow it needed to
  support. Fixed: §7.3 rebinds to Git blob hashes (pure functions of
  content, confirmed identical before/after the same squash merge),
  binding both the before **and** after state per path to prevent an
  old acknowledgement from covering a different, coincidentally
  same-ending transition; upstream acknowledgements bind the exact
  `from`/`to` pair, not only the destination, so a reversed or
  repeated version bump is not silently covered by an earlier,
  different transition's disposition. AC24/AC25 corrected; AC38–AC41
  added.
- **Finding 2** (Git comparison semantics): reproduced directly — a
  literal two-revision diff against a diverged base branch wrongly
  attributed a base-only commit to the candidate. Fixed: §7.1 computes
  and logs the actual `git merge-base`, diffs against that, and pins
  the CI checkout's `ref:` explicitly so the working tree matches the
  revision named in the tool's own arguments (the default
  `pull_request`-event checkout is a different, synthetic tree). AC37
  added; §8.2's flags renamed `--base-ref`/`--candidate-head` to make
  the correction visible at the call site.
- **Finding 3** (obligations surviving claim/dependency removal): a
  real gap in every check specified so far, all of which read only
  `candidate_head` — a change that edits a dependency *and* removes
  the claim's own reference to it (or deletes the claim outright)
  would escape every one of them. Fixed: new §7.4, a base-vs-head
  obligation diff composing `impacted()` and the integrity scans
  (reading both revisions, not redesigning either); AC42/AC43 added.
- **Finding 4** (unresolved local references): §5.3 previously
  asserted no separate enforcement was needed beyond what `impacted()`
  already builds — true for `impacted()`'s own diagnostic, false as an
  unconditional-enforcement claim, since an unrelated change could
  pass while a genuinely broken reference sat unflagged. Fixed: new
  `integrity.check_unresolved_references`, called unconditionally,
  respecting evidence's own `pinned_at` exemption rather than
  validating everything against current `HEAD`. AC44/AC45 added.
- **Finding 5** (acceptance/contract/documentation consistency):
  §3's traceability matrix extended with rows for Findings 2 and 3
  (neither previously represented at all); §11's delivery sequence
  states the contract-first sequencing explicitly; AC ranges in §11
  corrected to include AC34–AC45.

**Round 7** (`planning/prompts/012-stage-2.3-implementation-authorisation.md`,
three further targeted findings on the same material, each fixed) —

- **Dependency removal**: §7.4's own rule required the dependency's
  *content* to also change in the same window before a removed
  reference was flagged — missing the actual attack surface entirely,
  since removing the reference alone (dependency file untouched) and
  editing the dependency later, in a separate PR, would evade both
  halves of the old rule. **Fixed**: removing a dependency
  relationship is now unconditionally disposition-requiring, closing
  the gap at the point it actually happens. AC46 added.
- **Git comparison**: computing a merge-base unconditionally for a
  `push` event, without checking what it meant, was not actually safe
  against a force-push — a non-ancestor `before` can produce an
  arbitrarily old, misleading merge-base. **Fixed**: an explicit
  ancestor check now rejects (exit 2) a non-fast-forward update
  outright rather than silently building a change record from it. AC47
  added.
- **Disposition binding**: already bound to claim identity, dependency
  identity and content together (§7.3, round 6) — the one gap named
  this round was an undisclosed **replay** limitation (reverting
  content to a previously-reviewed state can replay an old
  disposition). Disclosed explicitly as an accepted, bounded
  limitation, not fixed — closing it would require machinery
  disproportionate to the narrow, contrived risk it addresses.

**Round 8** — native Codex review plus a parallel independent
fresh-context review (Level 2 per `docs/agent-isolation.md`, same
operator/session, not mechanically isolated) of this PR's final
state, several genuine findings, all addressed:

- **Codex + independent review, same finding**: active documents
  (`README.md`, `planning/ROADMAP.md`'s summary line,
  `planning/CONTEXT.md`'s summary line, and this plan's own header)
  still said "awaiting independent review and owner authorisation" or
  "planning in review" after BUILD had actually been authorised —
  risking a fresh session stopping or reopening the planning cycle
  prompts 011/012 explicitly rule out. **Fixed**: all four corrected
  to distinguish BUILD authorisation from Implementation PR A's own
  merge and from Stage 2.3's own completion — three separate gates,
  named as such, not conflated.
- **Independent review only**: §7.4's obligation diff did not specify
  reusing §5.5.1/§6's existing normalised extraction, risking a
  false positive on a purely cosmetic reference-text edit; nor did it
  exempt a properly-retired claim's own dependency pairs from a
  second, duplicate finding already covered by the claim-presence
  check. **Fixed**: both specified explicitly; AC48/AC49 added.
- **Independent review only**: AC43's own fixture column named only
  one of the two fixtures its failure-condition column actually
  required. **Fixed**: both fixtures now named in the same row.
- **Independent review only, disclosed not fixed**: the
  `pull_request` path has no analogue to the `push` path's explicit
  non-fast-forward rejection, and a `renamed` change's disposition is
  indistinguishable from a plain deletion's under the literal binding
  rule. Both named explicitly as open design questions for PR A's own
  contract-first workstream, not silently assumed safe.

Next: [Stage 2.3 requirements plan](phase-02-stage-2.3-plan.md) (this
plan's predecessor, preserved unchanged);
[protected-oracle design](phase-02-stage-2.4a-protected-oracle-design.md)
(a different, later increment); [active roadmap](ROADMAP.md).
