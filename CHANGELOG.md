# Changelog

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
This project does not yet have a versioned release; unreleased entries
remain under `Unreleased` until a release is explicitly prepared.

## [Unreleased]

### 2026-11-22 — Phase 2 evidence-first refinement

- Reordered the Phase 2 implementation proposal around an independently
  specified Ledgerkit/hledger vertical slice; knowledge/API and CI now grow
  from demonstrated need rather than preceding dogfooding as a platform.
- Clarified the minimal, read-only Git/file-backed knowledge API, governed
  stable claim IDs, reproducible independent evidence, drift-impact limits
  and explicit CI-versus-required-merge enforcement levels.
- Added a reproducible whole-lifecycle acceptance scenario and value/overhead
  evaluation, including false positives, missed defects and pruning low-value
  features. Template extraction follows actual Ledgerkit use.
- Recast Phase 3 as hypothesis-driven Axiom Assure evaluation of agent and
  retrieval strategies, while preserving ADR 0008's required thin MCP
  adapter deliverable (optional for consumers). **Phase 2 still has no
  A/B test of the template.**
- Reconciled roadmap, Phase 2 proposal, current context and README;
  no runtime/API functionality has been added by this documentation PR.


### 2026-11-22 — Phase transition

- Phase 1 marked Completed by explicit owner decision after PR #1 merged;
  acceptance exceptions retained in a separate evidence record and
  linked logical archive (no historical closeout rewritten).
- Recast roadmap: Phase 2 reusable template with Ledgerkit/hledger
  comparative wiki, local knowledge API, stable claim/artifact IDs,
  deterministic CI drift controls and full-lifecycle dogfooding, with
  **no Phase 2 A/B test of the template**.
- Phase 3 now reserves optional MCP and controlled A/B evaluation of
  agent/knowledge-retrieval strategies when Axiom Assure is ready.
- Simplified `CLAUDE.md` to provider-specific operating instructions;
  updated current context, archive conventions and documentation schemas.


### Added

- Repository governance foundation (Phase 1, Stage 1.0): `AGENTS.md`,
  `CLAUDE.md`, `CONTRIBUTING.md`, `README.md`.
- Planning infrastructure: `planning/ROADMAP.md`, `planning/CONTEXT.md`,
  `planning/phase-01-foundation.md`, `planning/prompts/`,
  `planning/retros/`.
- Initial Architecture Decision Records: `decisions/0001` (development
  governance and repository methodology), `decisions/0002` (canonical
  knowledge and documentation architecture), `decisions/0003` (independent
  verification and agent responsibilities).
- `.github/pull_request_template.md`.
- Phase 1 amendment (prompt 002): `decisions/0004` (anti-circularity
  verification mechanics, measurement, explicit acceptance
  demonstrations); `planning/prompts/002-phase-1-amend-and-implement.md`;
  `evidence/phase-1-log.md`.
- Stage 1.1 first real content: `docs/documentation-schema.md`,
  `docs/knowledge-placement.md`, `docs/knowledge-reconciliation.md`,
  `contracts/documentation-schema-validator.md`.
- Stage 1.2: `docs/development-lifecycle.md`, `docs/agent-isolation.md`.
- Stage 1.3 (partial — deterministic piece only, live Codex integration
  blocked): `contracts/codex-gate-policy-evaluator.md`,
  `.github/scripts/policy_evaluator.py` and its test suite (16 passing
  tests), `.github/workflows/deterministic-checks.yml`,
  `.github/workflows/codex-review.yml` (written to spec, gated to skip
  without `OPENAI_API_KEY`), `.github/codex/prompts/review.md`.

- Stage 1.4 (initial implementation, pre-refactor): the first real Axiom
  Dev component — `src/axiom_validator.py`, a knowledge/documentation
  schema validator — against `contracts/documentation-schema-validator.md`,
  with 10 fixtures and 14 passing tests
  (`tests/test_axiom_validator.py`), `requirements.txt` (PyYAML), and a
  locked pre-refactor baseline (`evidence/stage-1.4-baseline.md`).
  Independent review before the baseline was locked found and this
  session fixed two real defects (an unenforced
  "no paths outside the repository" rule; a fenced-code-block false
  positive in heading detection). Dogfooding this validator against
  already-committed real documents (not just fixtures) found and fixed
  one real documentation defect: shorthand ADR citations in
  `docs/documentation-schema.md` and `docs/knowledge-placement.md` that
  didn't resolve as real paths.

- Stage 1.4 (refactor): `src/axiom_validator.py` (one monolithic file)
  split into `src/axiom_validator/{parsing,rules,reporting}.py` plus an
  orchestrator (`__init__.py`) and a new `__main__.py` for
  `python3 -m axiom_validator`. Identical before/after test results
  (14/14, same tests), zero blocking findings from independent review —
  see `evidence/stage-1.4-refactor.md`.

- Stage 1.5: `docs/axiom-validator.md` (human-facing validator
  documentation — a real knowledge-placement gap found via a
  pre-Stage-1.5 self-check, since the component had a contract and
  evidence but no human-facing explanation); a restricted-evidence
  independent documentation reconstruction
  (`evidence/stage-1.5-reconstruction.md`) found and fixed two real
  gaps in that doc (two missing non-goals; one true claim misplaced in
  the wrong section).

- Phase 1 closeout: `evidence/phase-1-closeout.md` (independent
  assessment against all 17 Definition-of-Done items and all 8
  Amendment D rows: 15 MET, 1 partially met, 1 not met — the live Codex
  gate, genuinely blocked on missing credentials/access, not glossed
  over); `planning/retros/phase-1-stages-1.0-through-1.5.md` (first
  retrospective in this project); fixes to two staleness issues the
  closeout found (`CONTRIBUTING.md`, `planning/CONTEXT.md`).

First real software, first real passing tests, first real (non-synthetic)
defect found in this project's own documentation by its own tooling,
first genuine behaviour-preserving refactor with a clean independent
review, first independent documentation reconstruction run against a
deliberately restricted evidence set, and first Phase 1 closeout
assessment — which recommends **leaving Phase 1 open**, not marking it
complete, on two named, real, external blockers.

### Changed

- Corrective amendment (`planning/prompts/003-phase-1-corrective-amendment.md`,
  `decisions/0005`): **Phase 1's independent-Codex-review requirement is
  now native Codex GitHub PR review**, not the API-backed
  `openai/codex-action@v1` workflow — `OPENAI_API_KEY` and GitHub
  required-status-check configuration are no longer Phase 1 blockers.
  `.github/workflows/codex-review.yml` moved to
  `.github/deferred/codex-review.yml` (preserved, not deleted);
  `.github/scripts/policy_evaluator.py` and its tests are unaffected and
  now also run in CI alongside the validator's own suite.
- Documentation drift corrected: `AGENTS.md` §8, `CONTRIBUTING.md`
  ("Making a change" §5), `docs/knowledge-placement.md` (Enforcement
  classes rewritten to a six-level distinction; Placement table's
  "Historical narrative" row corrected to name one destination),
  `docs/axiom-validator.md` (three claims corrected after independent
  semantic review found them contradicted by the actual code — including
  one real code defect, not just a documentation error: see below),
  `docs/development-lifecycle.md` (actor-naming added to all 5
  phase-acceptance steps, not just one), `planning/CONTEXT.md` (was
  missed in this pass's first draft, caught by independent review,
  fixed).
- `src/axiom_validator/validate_file` now resolves `repo_root`
  internally — fixes a real latent defect (present identically in the
  pre-refactor monolith) that made the component's own documented usage
  example reproducibly fail.

### Added

- `contracts/documentation-schema-validator.md` rules 10–15 (field
  type/non-emptiness checks; a minimal governed-documents manifest,
  `docs/governed-documents.txt`), implemented in
  `src/axiom_validator/rules.py` and `__init__.py`, with 6 new fixtures
  and a new, separate test file (`tests/test_axiom_validator_schema_content.py`,
  9 tests) that does not touch the checksum-protected Stage 1.4 baseline
  — re-confirmed byte-identical after this change.
- `decisions/0005` (native Codex review decision; partially supersedes
  `decisions/0004`'s live-integration expectation).
- `.github/workflows/deterministic-checks.yml` gained
  `axiom-validator-tests` and `validate-governed-documentation` jobs —
  the validator's own test suite and every governed document now run on
  every push/PR, with no secret required.
- `evidence/schema-value-assessment.md` (prompt 003 Amendment G): three
  paired schema-vs-document examples, finding that the schema's
  mechanical layer caught none of the eleven real defects this pass's
  semantic review found — all eleven were semantic/editorial-class
  issues, which the schema's own design says it cannot mechanically
  catch.
- `planning/phase-01-foundation.md` §17–§20 (corrective-amendment plan
  amendment, revised Definition of Done, independent review record, and
  batch status).

### Changed (documentation schema and roadmap amendment)

- `decisions/0006`: documentation schemas move from embedded Markdown
  front-matter to companion `<document>.md.schema.yaml` files. 15 real
  documents and 20 test fixtures migrated with Markdown bodies
  byte-for-byte unchanged apart from front-matter removal
  (`evidence/schema-migration.md`); `planning/prompts/001`–`004` (a
  different, unrelated front-matter convention) correctly excepted.
- `contracts/documentation-schema-validator.md` "Contract revision"
  (12 new rules): companion-schema lookup, missing-schema SKIPPED/FAIL
  split, embedded-front-matter-reintroduction detection, orphaned-schema
  detection. Implemented in `src/axiom_validator/`, preserving its
  modular architecture and public CLI/programmatic interface.
- `planning/ROADMAP.md` rewritten from a detailed Stage 1.0–1.5 record
  into a concise, long-term overview covering Phases 1 (in progress) and
  2–4 (proposed direction, not authorised commitments).
- `docs/phase-archiving.md` and `planning/archive/README.md`: a
  documented, tested (not fabricated) phase-archiving procedure.
  **Phase 1 is explicitly not archived.** The procedure's link-
  verification claim was tested against a synthetic fixture, not merely
  asserted.
- `docs/documentation-schema.md`, `docs/axiom-validator.md`,
  `docs/knowledge-placement.md`, `docs/knowledge-reconciliation.md`
  updated to describe the companion-schema convention as current
  policy; the superseded front-matter rationale preserved in
  `decisions/0006`, not deleted.
- Two real defects found and fixed by this session's own testing before
  independent review: a repo-wide orphan scan that would have flagged
  the deliberately-orphaned test fixture forever; an imprecise error
  message for the (expected, harmless) case of an unrelated
  `---`-delimited block in `planning/prompts/`.

### Fixed (Phase 1 final remediation — native Codex review findings)

- `src/axiom_validator/parsing.py`: fenced-code-block stripping only
  recognised exactly-three-backtick fences, so a required heading
  hidden inside a tilde-fenced or 4-plus-backtick-fenced example could
  wrongly count as present. Found by native Codex GitHub review of
  PR #1 — the first defect in this project found by an external
  reviewer rather than a dispatched Claude agent. Reproduced against
  the actual pre-fix code, then fixed with a line-oriented fence-state
  parser; 10 new regression tests
  (`tests/test_fenced_code_blocks.py`).
- `.github/scripts/policy_evaluator.py`: a non-string `severity` value
  (e.g. `{"severity": []}`) raised an unhandled `TypeError` instead of
  the contract's required structured `FAIL_CLOSED`. Also found by
  native Codex review of PR #1. Fixed by validating the type before
  the set-membership test; 17 new regression tests
  (`.github/scripts/tests/test_policy_evaluator_severity_types.py`).
  `contracts/codex-gate-policy-evaluator.md` amended (rule 6) with the
  fix and (after rule 8) with the explicit, reasoned decision not to
  reject unrecognised-but-well-formed severity strings.

### Changed (schema consolidation into `schemas/`)

- `decisions/0007`: every production and fixture documentation schema
  moves a second time, from colocated beside its document
  (`decisions/0006`) to a mirrored path under a top-level `schemas/`
  directory; fixture schemas get their own, separate
  `tests/fixtures/schemas/` tree. `docs/governed-documents.txt` moves
  to `schemas/governed-documents.txt`.
- `contracts/documentation-schema-validator.md` "Contract revision 2."
  `src/axiom_validator/parsing.py` gains `schema_path_for`/
  `doc_path_for_schema`; `validate_file`/`find_orphaned_schemas` each
  gain one new optional, backward-compatible parameter
  (`schema_mirror_root`/`mirror_root`).
- **A missing `schemas/governed-documents.txt` file now fails closed**
  (every document checked without an explicit override fails, naming
  the missing manifest) rather than silently disabling all
  governed-document enforcement — assessed and fixed per an explicit
  requirement to check this case, not found by accident.
  `tests/test_schema_relocation.py` (13 tests, including a symlink
  path-escape regression test checked by hand before independent
  review).
- `docs/` now contains only human-readable Markdown — no `.schema.yaml`
  or manifest files remain in it; checked directly, not assumed
  (`tests/test_schema_relocation.py`'s
  `TestNoStraySchemaFilesOutsideSchemasTree`).

### Fixed (third native Codex review finding)

- `src/axiom_validator/parsing.py`: `HEADING_RE`'s marker/text
  separator used `\s+`, which matches newlines — a bare `#` marker
  with no text of its own, followed by an unrelated paragraph, could
  satisfy a required heading named after that paragraph's first word.
  Found by a second native Codex GitHub review of PR #1. Fixed by
  requiring horizontal whitespace only (`[ \t]+`); a related artifact
  found while verifying the fix's own scenarios (a `#` marker followed
  only by whitespace producing a spurious empty-string heading) fixed
  in the same change. 12 new regression tests
  (`tests/test_heading_whitespace.py`), covering all 9 required
  scenarios plus CRLF line endings.
- `README.md`, `schemas/governed-documents.txt`, `planning/ROADMAP.md`,
  `planning/CONTEXT.md` corrected: all had fallen behind the actual PR
  #1 / native-Codex-review state (one or more claimed "no PR has ever
  been opened" after PR #1 had existed, been reviewed twice, and had
  two of three findings already corrected).
- `evidence/phase-1-final-closeout.md` gained a dated addendum
  recording the second review's actual finding and this correction,
  without rewriting the original assessment's own findings.

### Fixed (fourth native Codex review finding)

- `src/axiom_validator/__init__.py`: `validate_file` only loaded and
  checked `schemas/governed-documents.txt` inside the branch taken
  when a document's own schema file was *absent* — a document whose
  schema existed and parsed cleanly could return `PASS` even when the
  manifest file itself didn't exist at all. Found by a third native
  Codex GitHub review of PR #1. Fixed by loading/checking the manifest
  unconditionally (unless explicitly overridden) before branching on
  schema existence. 10 new regression tests
  (`tests/test_manifest_integrity.py`), covering all 8 required
  scenarios. No new ADR or contract amendment — the contract already
  specified this correctly; only the implementation didn't match it.
- GitHub Actions' actual run result is now confirmed for the first
  time in this project (`Status: Success` on commit `6e75d2b`, fetched
  directly from the live Actions run page), resolving a previously
  open evidence limitation.
- `README.md`, `planning/ROADMAP.md`, `planning/CONTEXT.md`,
  `evidence/phase-1-final-closeout.md` (second addendum) updated to
  reflect PR #1's third review and this correction.

### Fixed (independent review of the fourth-finding correction)

- `src/axiom_validator/rules.py`: `load_governed_manifest` checked
  `.exists()` (true for a directory) before unconditionally calling
  `.read_text()` — a `schemas/governed-documents.txt` that exists but
  isn't a readable regular file (e.g. a directory) raised an unhandled
  `IsADirectoryError` straight out of `validate_file`, instead of the
  structured `FAIL` the contract requires. Found by this session's own
  dispatched independent review (not native Codex this time), via a
  self-constructed adversarial scenario beyond every required test
  case. Fixed by reading inside `try`/`except`, catching `OSError`
  generally rather than checking existence first. 1 new regression
  test.
- `README.md` and `planning/ROADMAP.md` briefly asserted Finding D was
  "independently reviewed with no blocking findings" in the same
  commit that pushed the fix, before that review had actually
  completed — caught live by the review itself (a direct,
  self-contradicting claim against `planning/CONTEXT.md`'s own honest
  "pending" disclosure in the very next commit) and corrected once the
  review's real result was available to cite.

### Fixed (fifth native Codex review finding)

- `src/axiom_validator/rules.py`: `check_authoritative_sources` wrongly
  accepted an absolute path to a file inside the repository as if it
  were a valid bare, repository-relative path (contract rule 5).
  `(repo_root / source).resolve()` relies on pathlib's `/` operator,
  which discards `repo_root` when `source` is itself absolute, so an
  absolute path to a real in-repo file passed both the
  repository-containment and existence checks by coincidence. Fixed by
  rejecting `Path(source).is_absolute()` explicitly, before any
  resolution. 9 new regression tests
  (`tests/test_authoritative_source_absolute_path.py`). A structurally
  identical gap in `check_links` (rule 6, body links) was found while
  fixing this and deliberately left open, as out of this specific
  finding's scope — recorded in
  `contracts/documentation-schema-validator.md` and
  `planning/phase-01-foundation.md` §29.

## Phase 2 planning — Stage 2.1 and cross-cutting designs made implementation-ready

Planning only; no code, skill, API, wiki record, CI check or logger
was implemented by this change.

### Added

- `planning/phase-02-stage-2.1-plan.md`: selects Ledgerkit's own
  documented EC-022 (balance-assignment elision parsing,
  `ledgerkit/parser.py`) as the Stage 2.1 dogfooding task, with an
  independently re-derived root cause, both failure modes reproduced
  against the actual pinned hledger binary (commit-matched to
  `~/projects/hledger` HEAD), a required fixture matrix, acceptance
  criteria, and the decision to defer to Ledgerkit's own existing
  `dev-docs/compat-register/` rather than duplicating it.
- `planning/phase-02-adoption-design.md`: the Claude Code skill
  (`.claude/skills/axiom-work/SKILL.md`), consumer file layout,
  install/upgrade/removal mechanism, and non-Claude-agent equivalence.
- `planning/phase-02-knowledge-api-design.md`: the Claim/Source/
  Evidence model, stable identity (reusing Ledgerkit's own
  `LK-<KIND>-<AREA>-<NNN>` scheme where one already exists), the
  four-operation `get`/`find`/`related`/`impacted` API with error
  semantics and contract tests, and an explicit adapter contract for
  normalising an existing non-Axiom register's fields into Axiom's
  common view without altering or duplicating the source record.
- `planning/phase-02-measurement-design.md`: the `.axiom-local/events.jsonl`
  format, existing Claude Code telemetry reuse (hooks, `/usage`,
  OpenTelemetry), privacy/retention/opt-out rules, knowledge-usefulness
  classification and the per-task scorecard.
- `planning/phase-02-architecture.md`: the minimal component diagram.
- `planning/phase-02-planning-review.md`: full independent review of
  this planning package — 2 BLOCKING findings (a cited-but-nonexistent
  provenance file; a generic claim schema that didn't line up
  field-for-field with the real register it commits to reading), both
  fixed in this same batch, plus 3 MATERIAL-NONBLOCKING and 2 ADVISORY
  findings, dispositioned.

### Changed

- `planning/phase-02-template.md`: points to the five documents above;
  §2.1 marked done-as-a-plan.
- `planning/ROADMAP.md`, `planning/CONTEXT.md`: reconciled to reflect
  the now-concrete Stage 2.1 plan and cross-cutting designs. Phase 2
  remains **Planned**; no stage is marked In progress or Completed.

## Phase 2 planning amendment — sequencing, adapter conservatism and simplification

Corrective planning only; no code, skill, API, wiki record, CI check
or logger was implemented or modified by this change, and
`~/projects/ledgerkit`/`~/projects/hledger` remain untouched.

### Fixed (planning defects found by a follow-up corrective review)

- **Stage 2.1/2.4 sequencing overlap**: `planning/phase-02-stage-2.1-plan.md`
  previously included fix-implementation, regression-testing and
  independent-verification requirements that belong to Stage 2.4.
  Rewritten so Stage 2.1 ends at the reviewed contract and a fully
  captured (not merely specified) 9-row fixture matrix; a new explicit
  "Handoff to Stage 2.4" section carries everything implementation-shaped.
- **A genuinely new scope boundary, found while actually capturing the
  full fixture matrix against the live hledger oracle**: hledger's
  balance-assignment semantics resolve an elided amount against the
  account's full running balance across the journal, not merely the
  current transaction's sibling-posting net — confirmed with a
  two-transaction fixture and independently re-confirmed by a second
  reviewer with a different fixture. Ledgerkit's existing
  `resolve_elision()` (`ledgerkit/parser.py:816-869`) only ever sees
  one transaction and cannot provide this. Added as fixture row 9 and
  an explicit scope boundary for EC-022's eventual fix, not silently
  left for a fix to diverge from hledger without disposition.
- **Knowledge-adapter over-generosity**: `planning/phase-02-knowledge-api-design.md`
  previously merged native and derived fields into one view and mapped
  Ledgerkit's `proposed` status to `OBSERVED` (overstating it — no
  execution has actually happened for a `proposed` entry) and assumed
  reviewer metadata lived inside `evidence[]` items rather than at the
  register entry's own top level. Fixed: native/derived fields kept
  visibly separate; `proposed -> UNCERTAIN`; `verified`/`final ->
  VERIFIED` only when `verified_by`/`verified_date` are actually
  present on the native record, `CONTESTED` otherwise;
  `superset`/`subset` relationships now require an explicit
  `mapping_scope` string rather than collapsing into an unqualified
  `equivalent`/`partial`.
- **`impacted()`'s input contract treated a legitimate source deletion
  as malformed.** Redesigned to take Git-derived change records
  (`base`/`head`/`path`/`change_type`/`old_path`); `deleted` and
  `renamed` are now explicitly legitimate inputs, with a rename
  preserving the ability to find claims referencing the old path. 9
  new contract tests.
- **Drift demonstration depended on an unpredictable future hledger
  commit.** `planning/phase-02-stage-2.1-plan.md` §6.2 now specifies
  two controlled conditions for Stage 2.4 (a relevant change — EC-021
  as the primary choice — and a deliberately unrelated change), both
  outcomes recorded including any false positive/negative.
- **Measurement design conflated distinct things** (skill activation,
  API invocation, retrieval, actual use, correct application,
  assessed usefulness, verified outcome) and defaulted to logging raw
  error strings. Fixed with an explicit distinguishing section, a new
  `task_start` event, and a default `error_class` classification
  (raw string opt-in only).
- **Planning volume**: `planning/phase-02-architecture.md` merged into
  `planning/phase-02-adoption-design.md` §9; `planning/phase-02-template.md`
  gained an explicit "Document map and navigation path" section.
- **A dangling forward-reference recurred inside the review record
  itself**: `planning/phase-02-planning-review.md`'s own corrective-review
  addendum asserted a second independent review "follows below" before
  that section existed — the same defect class as the package's
  original BLOCKING finding, caught by the second independent review
  and fixed in the same batch by writing that section.

## Phase 2 final amendment — scoped verification, native dependency extraction, durable oracle evidence

Corrective planning amendment, continuing into Stage 2.1 oracle-evidence
completion only; no skill, API, CI check or logger was implemented,
and `~/projects/ledgerkit`/`~/projects/hledger` remain untouched.

### Fixed

- **Scoped-verification contradiction**: the knowledge-adapter design
  could previously produce `derived.status: VERIFIED` together with
  `derived.scope: null` — contradicting `docs/knowledge-placement.md`'s
  own definition of VERIFIED ("within a stated scope"). Fixed with a
  new scope gate (`planning/phase-02-knowledge-api-design.md` §3b.1):
  an optional, small, Axiom-owned "scope manifest" file, kept outside
  Ledgerkit's own schema, with five deterministic checks. Absent a
  passing manifest, derived status is `UNCERTAIN`, never `VERIFIED`
  with a null scope.
- **Missing evidence vs. contradictory evidence**: missing reviewer
  metadata previously mapped to `CONTESTED`; now maps to `UNCERTAIN`.
  `CONTESTED` is reserved for an actual conflict.
- **Native dependency extraction**: `impacted()` now extracts from a
  native register's `implementation[]` and `tests[]` fields, not only
  `evidence[].ref`; qualified references are resolved to file-level
  paths for Git-diff matching; unparseable/dangling references produce
  an explicit `unresolved_reference` diagnostic.
- **Native-vs-generic validation conflation**: explicitly distinguished
  — Axiom's own default-schema checks (e.g. `evidence[].reviewed_by`)
  no longer apply to a native register with its own, different,
  equally valid convention.
- **Oracle evidence durability**: all nine EC-022 fixture journals,
  full hledger transcripts, exact binary/commit identification and a
  reproduction recipe are now version-controlled at
  `evidence/phase-2-stage-2.1-oracle/`, re-run fresh and reconfirmed
  rather than left in a scratch directory that does not survive the
  session.
- **Drift-demonstration rationale strengthened**: EC-021's relevance
  as the "relevant change" condition is now grounded in an actual
  checked code dependency rather than file co-location; a third,
  same-file-but-semantically-unrelated condition is added to measure
  file-level impact detection's own known false-positive cost directly.
- **Stale section cross-references** (`§7` where the actual section is
  `§6`) fixed across three documents, found during this round's own
  consistency check.

## PR #4 — native Codex review findings fixed

First native Codex review of the planning package (`decisions/0005`),
commit `e83df4b`. 2 P2 findings, both real, both fixed:

- **Local dependencies resolved against the wrong revision space**:
  `implementation[]`/`tests[]` (Ledgerkit file paths) were checked for
  existence against `compatibility_target` (an hledger version
  string) — not a Ledgerkit revision at all. Fixed: local references
  now resolve against an explicit consumer-repository revision,
  `compatibility_target` reserved exclusively for the
  `upstream:<project>` pseudo-path mechanism.
- **Logging opt-out didn't cover CLI-owned event writes**: removing
  hooks did not stop `axiom-knowledge`'s own direct event-writing on
  exit. Fixed with a single shared `AXIOM_DISABLE_LOGGING=1` check
  every event producer honours.

Re-review on the fix (commit `cdc3fb8`) found 1 further P2: the
proposed skill never actually instructed recording `task_start` or
passing `--task-id`, contradicting the measurement design's own
requirement for per-task correlation. Fixed: the skill now records
`task-start` before retrieval and threads `--task-id` through every
subsequent example command, closing with `task-accepted`. A duplicate
step-numbering bug found in the same pass was fixed alongside it.

Re-review on that fix (commit `441f4c8`) found 2 further P2s:
`impacted()`'s upstream-pin detection excluded the exact claim §3b.2
promised it would catch proactively (fixed: now checks both
not-yet-bumped and just-bumped-with-stale-scope-manifest); CLI-owned
events had no actual source for `session_id` (fixed: a `SessionStart`
hook writes a small local handoff file CLI producers read, with an
explicit `null` fallback for invocation outside any session).

Re-review on that fix (commit `1b9904b`) found 1 further P2: the
session-ID handoff file was a single, shared, checkout-wide file —
broken under concurrent sessions (second session's `SessionStart`
overwrites it) and never expired after a session ended. Fixed: the
handoff is now keyed per-session by the `claude` process's own PID,
with `SessionEnd` removing its own file.

Re-review on that fix (commit `449ddea`): **0 findings — clean.**
Five rounds total; every finding fixed in the commit immediately
following its round; three of five rounds were follow-on gaps in the
previous round's own fix (session-ID correlation, in progressively
deeper layers) before converging.

## P1 finding on PR #4's `ci-required` gate (CI enforcement added separately)

The repository owner's own `ci-required` aggregate-gate addition (not
this session's work) was reviewed and found 1 P1: no deterministic
test existed for the gate's merge-decision logic, violating
`AGENTS.md` §8.

- **Fixed**: extracted the gate's inline-YAML logic into
  `.github/scripts/ci_required_gate.py` (byte-identical behaviour) and
  added 11 regression tests covering success/failure/skipped/
  cancelled dependencies and the real workflow's `needs:` list.
- **CI caught a real defect in that fix**: the new test's `pyyaml`
  import wasn't installed in the `policy-evaluator-tests` job. Fixed
  with the same `pip install -r requirements.txt` step the other jobs
  already use.
- Re-review found 2 further P2s on earlier Phase 2 planning content:
  a stale contract-test bullet contradicting an already-corrected
  upstream-detection rule (fixed); and a real, confirmed gap in
  native-register identity/reference integrity checking for Stage 2.3
  (deferred — out of scope for this round, recorded in
  `planning/phase-02-planning-review.md` §10, not silently dropped).

## Stage 2.1 closeout, Stage 2.2 planning, Apache 2.0 relicensing

### Added

- `planning/archive/phase-02-stage-2.1/README.md`: Stage 2.1 closeout
  record (achievements, limitations, deferred EC-022 implementation),
  the first stage-level archive entry — logical archiving, same
  convention as Phase 1's, extended to stage granularity. Registered
  under `schemas/governed-documents.txt` with a mirrored schema.
- `planning/phase-02-stage-2.2-plan.md`: implementation-ready Stage
  2.2 plan — a two-PR split (Axiom Dev's reusable `get`/`find`
  library and tests; Ledgerkit's adoption of the skill/wiki/config),
  reusing the existing adoption/knowledge-API/measurement designs
  rather than duplicating them. Independent acceptance criteria,
  negative tests and measurable-overhead questions predeclared before
  any implementation.
- `decisions/0009-apache-2.0-licensing.md`: ADR recording the MIT →
  Apache 2.0 relicensing decision, its rationale and consequences.
- `NOTICE`: carries the project's copyright line, preserved unchanged
  from the prior MIT notice (2026, Cormac O' Sullivan).

### Changed

- **`LICENSE`**: replaced MIT with the complete, unmodified standard
  Apache License 2.0 text. No vendored third-party code was found
  during inspection; nothing else is relicensed by this change.
- `README.md`'s licence section, `planning/ROADMAP.md` (Stage 2.1 →
  Completed, archived; Stage 2.2 → Planned), `planning/archive/README.md`
  (new "Archived stages" section), `planning/CONTEXT.md` and
  `planning/phase-02-template.md` (document map, §2.1/§2.2 pointers)
  reconciled to the above. No Stage 2.2 functionality implemented; no
  changes to Ledgerkit; no accepted ADR altered in place; PR not
  merged by this change.

### Fixed (native Codex review, PR #5)

- The skill template (`planning/phase-02-adoption-design.md` §6)
  instructed running `axiom-knowledge impacted` and a dedicated
  test-runner wrapper — neither of which Stage 2.2 actually delivers
  (`get`/`find` only; `impacted` is Stage 2.3's work). An agent
  following the skill verbatim after Stage 2.2's own adoption PR
  would have been told to run commands that don't exist yet. Fixed by
  annotating both steps with their actual availability and an
  explicit "skip and say so" instruction, rather than leaving the
  skill to silently fail or an agent to guess at a substitute.

Re-review on that fix (commit `762614d`): **0 findings — clean.**

## Stage 2.2 final planning amendment

Corrective amendment to `planning/phase-02-stage-2.2-plan.md`; no
Stage 2.2 functionality implemented, no Ledgerkit changes, no
accepted ADR altered.

### Fixed

- **Positive `VERIFIED` demonstration added**: the plan named no
  concrete claim showing `derived.status: VERIFIED` is actually
  reachable. Now names `LK-COMPAT-PARSER-TAG-COMMODITY-001` (real,
  native `status: verified`, with one independently reviewed scope
  manifest to be written at BUILD time) as the positive case, and
  `LK-COMPAT-QUERY-TAG-001` (same native status, deliberately no
  manifest) as the contrasting `UNCERTAIN` case — both real register
  entries, not synthetic fixtures.
- **CLI repository-discovery mechanism specified**: `--repo-root`
  argument with a `knowledge/README.md`-based current-directory
  walk-up default; no configuration framework. Required test cases:
  repo root, subdirectory, outside a recognised repository,
  explicit-argument override.
- **Logging/hook scope clarified**: Stage 2.2 delivers CLI-owned
  `task-start`/`task-accepted`/`knowledge_get`/`knowledge_find`
  events only; the `SessionStart`/`SessionEnd` hook pair, a
  test-runner wrapper, and `knowledge_impact` are explicitly deferred
  — `session_id` is `null` throughout Stage 2.2, the design's own
  already-specified fallback, not a new gap. Construction-overhead
  measurement before the CLI exists is manual, not CLI-logged.
- **Python/licensing boundaries defined**: confirmed (direct
  inspection) Ledgerkit's `pyproject.toml` declares
  `requires-python = ">=3.8"`, `dependencies = []`, and
  `GPL-3.0-or-later`; Axiom's CLI runs under its own Python
  environment and `pyyaml` dependency as optional dev tooling, never
  imported by the `ledgerkit` package; Apache-2.0-authored files
  copied into Ledgerkit retain their own notice without altering
  Ledgerkit's licence.
- **Minimal initial corpus**: replaced the illustrative 10–20-claim
  target with 4 real, named, already-existing compat-register claims
  (two EC-022-related, two forming the VERIFIED/UNCERTAIN
  demonstration pair) — no new claims authored, no duplication of
  authoritative knowledge. The native adapter is prioritised; the
  generic default-schema adapter's implementation is deferred,
  interface unchanged.
- Fresh-context acceptance test strengthened: must retrieve the four
  named claims, state native/derived status for each, explain one
  verified scope and one unresolved limitation with cited evidence,
  independently verified by a reviewer against the original records
  and Stage 2.1 oracle evidence, not the agent's own restatement.

Two-PR sequencing (Axiom Dev library; Ledgerkit adoption, gated on
the first) is unchanged. `planning/ROADMAP.md`, `planning/CONTEXT.md`
reconciled.

Independent review (fresh context, same-operator/machine/model —
named honestly) of this amendment found no blocking issues; every
real-data claim (the four compat-register claims' exact fields, the
49-entry register count, Ledgerkit's Python/licence metadata) checked
out against direct file inspection. 2 material-nonblocking findings,
both fixed: the `knowledge/README.md` discovery marker's prior-
specification claim was overstated (the cited section left that
choice open; corrected to state this plan makes the choice, not that
one already existed); the `--repo-root`-given-but-missing-the-marker
failure case was specified in prose but had no required test (added
as a 5th discovery test case).

Native Codex review on the resulting commit (`a8274e4`): **0
findings — clean.**

## Stage 2.2 PR 2a — axiom_knowledge library and CLI (BUILD)

**Added**, in `src/axiom_knowledge/`, against
`planning/phase-02-stage-2.2-plan.md` SS2a/SS3 and
`planning/phase-02-knowledge-api-design.md` SS3a-SS3f/SS4:

- `get(id)`/`find(query)`, the Ledgerkit compat-register native adapter
  (status/reviewer-identity/scope-gate/relationship translation, SS3b-SS3c),
  the SS3f shape-only unresolved-reference diagnostic (`impacted()` itself
  remains Stage 2.3's deferred deliverable), and the scope-manifest
  five-check gate (SS3b.1).
- Repository/register discovery per the plan's correction B: `--repo-root`
  with a `knowledge/README.md`-based walk-up default, plus the one
  BUILD-time decision the plan deferred to this PR -- a single optional
  `register: <path>` directive line inside that same marker file
  (`planning/phase-02-stage-2.2-plan.md` SS2a.2 updated in the same
  change to record this, per `AGENTS.md` SS5).
- The CLI (`python3 -m axiom_knowledge`, matching `axiom_validator`'s own
  no-packaging convention): `get`, `find`, `task-start`, `task-accepted`,
  each with machine-readable JSON output and named JSON errors.
- The four Stage-2.2-scoped CLI-owned JSONL events (`task_start`,
  `task_accepted`, `knowledge_get`, `knowledge_find`), honouring
  `AXIOM_DISABLE_LOGGING=1`, non-blocking on write failure, `session_id`
  always `null` (the hook pair remains deferred, per the plan's correction C).
- 75 new deterministic tests (`tests/test_axiom_knowledge_*.py`,
  `tests/axiom_knowledge_support.py`), against synthetic fixtures shaped
  exactly like Ledgerkit's real `dev-docs/compat-register/schema.md` --
  no live Ledgerkit checkout. Covers every status/reviewer/scope-gate/
  relationship translation case, the controlled scope-manifest experiment
  (same claim, manifest present vs absent, every other input held
  constant), all six repository/register discovery cases, malformed YAML,
  duplicate IDs, invalid queries, determinism, and the logging opt-out/
  failure-handling/task-id/session-id-null requirements.
- `.github/workflows/deterministic-checks.yml`'s `axiom-validator-tests`
  job (id unchanged, display name updated) now also runs these tests —
  both suites live flat under `tests/`, so one `-s tests` discovery
  naturally covers both; `ci-required`'s `REQUIRED_JOBS` needed no change.

**Documented interpretation choices, not spelled out verbatim by the
design docs, recorded in code for review** (`src/axiom_knowledge/
native_adapter.py`, `scope_manifest.py` docstrings): which scope-gate
check failures count as "absent" (1/3/4) vs "conflict" (2/5); the
non-schema `evidence[].result` convention used only by this PR's own
synthetic fixtures to exercise the "genuinely conflicting evidence"
case, since no real compat-register entry carries such a field.

**Construction overhead (manual note, per the plan's SS2a.3/SS6 — no
CLI existed yet to log this itself)**: one BUILD session; 9 new source
files (`src/axiom_knowledge/`); 7 new test files + 1 shared fixture
helper (75 tests); 2 planning-doc reconciliation edits
(`phase-02-stage-2.2-plan.md`); 1 CI workflow edit. No live Ledgerkit
checkout touched; no packaging/dependency changes beyond the existing
`pyyaml` requirement.

**Deferred, unchanged from the plan**: `related`/`impacted` (Stage 2.3),
the generic default-schema adapter's implementation (interface
preserved), the `SessionStart`/`SessionEnd` hook pair, a test-runner
wrapper, PR 2b (Ledgerkit adoption — depends on this PR merging first).
Stage 2.2 is **not** marked Completed; this PR is not merged.

## Stage 2.2 PR 2b handoff: CodeCompass retirement amendment and final corrections

PR #6 merged into `main` (merge commit `1dbb0ab`) by the repository
owner. The plan's §9 CodeCompass-retirement amendment (an isolated
scratch-clone feasibility evaluation against Ledgerkit's real
register, never the real checkout) and the resulting removal/adoption
handoff for Ledgerkit's own orchestrator
(`planning/phase-02-ledgerkit-codecompass-migration-handoff.md`) were
added and then corrected across four independently-reviewed rounds,
plus four final corrections (A1–A4) after a dedicated review pass:

### Fixed

- **A1**: Ledgerkit's existing `.gitignore` would have silently
  dropped the installed `.claude/skills/axiom-work/` skill from
  version control (`.claude/*` with only `!.claude/agents/`
  re-included). Handoff now specifies the precise double-negation
  exception needed, verified via `git check-ignore`/`git ls-files`.
- **A2**: Replaced a persistent shell `PATH`-export requirement with
  an explicit, quoted, repository-root-relative launcher invocation
  (`"$(git rev-parse --show-toplevel)/dev-docs/tools/axiom_knowledge/axiom-knowledge"`),
  adapted only in Ledgerkit's own installed skill copy — Axiom Dev's
  generic source skill is unchanged.
- **A3**: Handoff now pins its own exact source repository, its own
  approved revision, and the pinned PR 2a implementation commit
  (`1dbb0ab`), executable without relying on prior-conversation
  context.
- **A4**: Reconciled `planning/CONTEXT.md`/`planning/ROADMAP.md` to
  state precisely what is and is not yet demonstrated, without
  claiming scratch retrieval shows improved development
  effectiveness.
- One further genuine finding from native Codex review of the above
  (not yet fixed when this section was first drafted): the four A2
  launcher-invocation lines were themselves unquoted, breaking on a
  repository path containing a space — fixed by quoting the resolved
  path.

No Stage 2.2 functionality implemented beyond the above corrections;
no Ledgerkit changes made directly. PR #7 (an earlier, narrower
reconciliation PR carrying equivalent content) was closed without
merging once this PR's own reconciliation was confirmed sufficient.

## PR #8 merge

Merged into `main` (merge commit `9962dbb`) by the repository owner,
after the final native Codex review at head `3adda2a` returned no
findings and CI passed. Six historical review threads from earlier
rounds, each individually superseded by a later corrective commit in
this same PR's history, were resolved before merge rather than left
open. Local `main` fast-forwarded; 173 deterministic tests and the
governed-documentation check re-verified against the merged head.

## Ledgerkit PR 2b: CodeCompass retirement, Axiom adoption (external repository)

`ctosullivan/ledgerkit` [PR #1](https://github.com/ctosullivan/ledgerkit/pull/1)
(merge commit `9882cfa`) merged 2026-11-29 by the repository owner,
executing the handoff above: CodeCompass retired entirely from
Ledgerkit's active tree (skill, config, generated state, pin-guard
script, agent dependencies — confirmed absent by direct inspection);
Axiom installed (pinned `axiom_knowledge` library + launcher, one
same-session-subagent-reviewed scope manifest (disclosed at that
isolation level, not asserted as stronger — see "Stage 2.2
independent closeout" below) for
`LK-COMPAT-PARSER-TAG-COMMODITY-001`, the four-claim comparative
wiki, `.gitignore`/`CLAUDE.md` reconciliation). A separate Ledgerkit-
side orchestrator re-verified all 10 of the handoff's own acceptance
criteria hands-on in a fresh clone before merging, rather than taking
the implementing session's own word. Two unrelated fixes rode along
in the same review round, each its own merge:
[ledgerkit PR #2](https://github.com/ctosullivan/ledgerkit/pull/2)
(a pre-existing clean-room documentation initiative) and
[PR #3](https://github.com/ctosullivan/ledgerkit/pull/3) (pinning
Python 3.8/3.9 CI legs to `ubuntu-24.04` after GitHub's hosted-runner
image dropped prebuilt binaries for them). Post-merge: 935 Ledgerkit
tests pass, all 5 Python CI legs green, `pyproject.toml` unchanged.
One real, confirmed-latent defect found in the pinned
`native_adapter.py` during this review, filed upstream rather than
patched locally in the pinned copy: `axiom-dev#9`.
This repository's own code is unaffected by this entry; recorded here
for cross-repository traceability only.

## Stage 2.2 independent closeout

Independent completion assessment against
`planning/phase-02-stage-2.2-plan.md` §4's six acceptance criteria,
re-verified directly against both repositories' merged state rather
than either prior session's own summary — full detail in
`planning/archive/phase-02-stage-2.2/README.md` and
`planning/retros/phase-02-stage-2.2.md`.

### Added

- `planning/archive/phase-02-stage-2.2/README.md`: the closeout
  archive entry (prepared, status "awaiting explicit owner
  confirmation" — not yet added to `planning/archive/README.md`'s
  top-level listing, since that file's own schema requires every
  listed entry to already be human-approved as Completed). Registered
  under `schemas/governed-documents.txt` with a mirrored schema.
- `planning/retros/phase-02-stage-2.2.md`: achievements, overhead,
  review findings and lessons learned.
- `planning/phase-02-stage-2.3-plan.md`: a focused, not-yet-authorised
  requirements plan for Stage 2.3 (native-register identity/reference
  integrity, `related`/`impacted`, a deterministic CI gate, and
  `axiom-dev#9`'s fix) — explicitly not an implementation-ready BUILD
  plan and not itself an authorisation to build it.

### Changed

- `planning/ROADMAP.md`'s Stage 2.2 row and `planning/CONTEXT.md`
  reconciled to the merged state above and the closeout recommendation
  — **Stage 2.2 is recommended Completed but remains not marked
  Completed pending explicit owner confirmation.**

### Findings

- A fresh-context, same-session subagent acceptance test (no prior
  conversation context, working in its own fresh clone) retrieved all
  four named claims via the installed skill and correctly distinguished
  native from derived status for each; a separately dispatched
  same-session subagent then independently re-read the authoritative
  register/scope-manifest files itself and confirmed every reported
  fact, while catching one real overclaim — the first agent's report
  called the scope manifest's review "independently-reviewed" without
  noting it was itself a same-session subagent dispatch. Corrected in
  the archive entry; **neither test achieves strict cross-session
  isolation**, disclosed as best-effort per `AGENTS.md` §6.
- `axiom-dev#9` assessed against all six §4 criteria: confirmed
  latent against Ledgerkit's real register data today, orthogonal to
  every demonstrated criterion, **explicitly accepted as deferred
  work, not silently dismissed**.
- A real, previously undocumented usability finding: `find()` is
  literal-substring matching, not tokenized — a reasonable multi-word
  query can return `[]` with no signal distinguishing that from "no
  such claim." Recorded for Stage 2.4's usefulness measurement, not
  treated as a correctness defect.

Stage 2.2 is **not** marked Completed by this entry; Phase 2 is not
marked Completed; Stage 2.3 remains unauthorised and unstarted beyond
the focused plan above.

## Stage 2.2 owner confirmation: Completed, with three qualifications

### Changed

- The repository owner explicitly confirmed Phase 2, Stage 2.2
  **Completed** on 2026-11-30, subject to three recorded
  qualifications, reconciled across `planning/ROADMAP.md`,
  `planning/CONTEXT.md`, `planning/archive/README.md` and
  `planning/archive/phase-02-stage-2.2/README.md`:
  1. The fresh-context acceptance test (criterion 4) is accepted
     **at best-effort isolation only**. The migration handoff's own
     stronger §C.3 criterion — a genuinely new Claude Code session,
     not the implementing session re-describing its own work — was
     **not** demonstrated by either this closeout or Ledgerkit's own
     implementation PR, and is recorded as outstanding, not passed
     under that stricter reading.
  2. [`axiom-dev#9`](https://github.com/ctosullivan/axiom-dev/issues/9)
     is accepted as deferred **on condition** it receives a
     regression-tested fix in Stage 2.3 before any stronger
     assurance gating is placed on `derived.status` — not an
     unconditional deferral.
  3. All other limitations and evidence disclosures are preserved
     as previously recorded, including that improved development
     effectiveness remains unproven.
- `planning/ROADMAP.md`'s Stage 2.2 row now reads **Completed** and
  the stage is added to both `planning/ROADMAP.md`'s and
  `planning/archive/README.md`'s "Archived stages" listings (not
  done in the prior entry above, since that file's own schema
  requires prior human approval before listing).
- Resolved the open question of why only one of four known
  git-untracked CodeCompass artifacts showed in Ledgerkit's plain
  `git status`: the other three (`context-graph.db`,
  `.claude/skills/codecompass/SKILL.md`, `.claude/commands/discovery.md`)
  are gitignored, not absent — confirmed by direct `git check-ignore -v`
  inspection. All four still exist on disk; the archive entry's
  existing claim was accurate.

Phase 2 itself remains **not** marked Completed. Stage 2.3 remains
**unauthorised and unstarted** beyond the focused plan already
prepared. This closeout PR (#10) requires its own, separate merge
approval, not granted by this confirmation.

## Repository reconciliation (2026-12-13)

### Fixed

- `planning/CONTEXT.md` still described [PR #10](https://github.com/ctosullivan/axiom-dev/pull/10)
  as awaiting merge; it merged 2026-11-29 (merge commit `58b680c`).
  Corrected, with `axiom-dev#9` noted explicitly as still open.
- `README.md` and `planning/ROADMAP.md`'s Phase overview table still
  described Phase 2 as "Planned"/"none of Stage 2.1's BUILD work has
  started," despite Stages 2.1 and 2.2 both being Completed and merged.
  Corrected to "In progress."
- `docs/ci-enforcement-setup.md` and `docs/knowledge-placement.md`
  both asserted that branch-protection configuration could not be
  read and that `ci-required`'s enforcement class was candidate-only
  (level 4). **Confirmed by direct inspection this round**: an active
  GitHub ruleset (`27827763`, "Protect main - Required CI") already
  requires `ci-required` on `main`, pinned to the `github-actions` App
  (`integration_id: 15368`), zero bypass actors — genuinely level 5
  (mechanically required for merge), not level 4. Both documents
  corrected, with an added, explicit caveat that App-pinning alone
  does not establish independence from an agent able to edit the
  workflow file itself — the motivating gap for the protected-oracle
  proposal below.

### Verified, unchanged

- `axiom-dev#9` (the `native_adapter.translate()` precedence defect)
  remains open, exactly as previously recorded; not fixed by this
  round.
- Ledgerkit's own repository, PRs and CI were not re-inspected this
  round beyond what Stage 2.2's closeout already recorded; nothing
  here implies new findings there.

## Proposed roadmap refinement: protected independent oracle standard (2026-12-13)

### Added

- `planning/phase-02-roadmap-refinement-protected-oracle.md`: records
  the owner's request to insert a candidate Stage 2.4a (protected
  independent oracle standard) between Ledgerkit dogfooding and
  template extraction, and to name ShinyLab (a headless Pokémon
  FireRed/LeafGreen emulator-automation project) as Stage 2.6's
  candidate second consumer. **Proposed, not yet adopted.**

### Changed

- `planning/ROADMAP.md`'s Phase 2 stage table and
  `planning/phase-02-template.md`'s §2.4a/§2.5/§2.6 updated to show
  the proposed sequencing, each marked explicitly as proposed/not
  adopted — Stages 2.1–2.2's Completed status and every owner-approved
  qualification are unchanged.

Stage 2.3's own scope is explicitly **not** expanded into
oracle-protection infrastructure by this amendment — see the separate
protected-oracle design document and the Stage 2.3 implementation-ready
plan below, kept in separate documents on purpose. No ADR is recorded
for the protected-oracle architecture itself: this project's ADR
status values (`Accepted`/`Superseded`/`Accepted (partial)`) have no
honest way to represent a proposal awaiting a decision.

## Protected-oracle architecture proposal (2026-12-13)

### Added

- `planning/phase-02-stage-2.4a-protected-oracle-design.md`: a
  requirements-level (not implementation-ready) architecture proposal
  for technically enforced oracle independence — a two-repository
  split, execution isolation, revision binding reusing this project's
  existing evidence conventions, an amendment process, and 11 named
  enforcement-acceptance tests on a minimal synthetic consumer.

### Findings (this planning round, verified directly against this
### repository, not assumed)

- Confirmed, by direct inspection: `ci-required`'s GitHub-App pinning
  (`integration_id: 15368`) defends only against a **different** App
  spoofing the check — every workflow in this repository shares that
  same App identity, so pinning alone cannot provide independence from
  an agent able to edit the workflow file itself. This is the concrete
  demonstration motivating the two-repository recommendation, not a
  hypothetical.
- CODEOWNERS is ruled out as this standard's primary mechanism for a
  solo-maintainer repository (GitHub will not let an account approve
  its own PR — an existing, already-documented constraint, re-applied
  here).
- GitHub Actions environment-protected secrets and rulesets are both
  confirmed available on this repository's current plan without
  upgrade (public repository); zero environments currently configured.

No ADR recorded (see above). No GitHub repository, credential,
ruleset or environment was created or changed by this round.

## Stage 2.3 implementation-ready plan (2026-12-13)

### Added

- `planning/phase-02-stage-2.3-implementation-plan.md`: expands
  `planning/phase-02-stage-2.3-plan.md`'s requirements into concrete
  functions (`integrity.py`'s duplicate-ID/dangling-reference checks,
  `related()`/`impacted()` built exactly against the existing,
  unchanged knowledge-API design), a narrowly scoped fix for
  `axiom-dev#9` with a regression test, a new CI integrity gate, 18
  named acceptance criteria (requirement/fixture/outcome/method/
  evidence/failure condition each), and a confirmed two-PR delivery
  sequence following Stage 2.2's own precedent.

### Findings used as this plan's own baseline, not re-derived

- `native_adapter.RegisterIndex` already partially handles duplicate
  IDs (dropped from `records`, surfaced via `MalformedError` on exact
  `get()`), but `find()` reads straight from `records` and silently
  omits a duplicated id entirely — the real, confirmed gap this plan's
  AC1 closes, distinct from re-implementing detection from scratch.
  Dangling `resolved_into`/`resolves` has no existing handling at all.
- `axiom-dev#9`'s exact defect location confirmed by direct code
  reading: `native_adapter.py` lines 311–324 return before line 326's
  conflict check is ever reached.

### Changed

- `planning/phase-02-stage-2.3-plan.md`'s own "Next" pointer now names
  this implementation-ready successor; its requirements content is
  otherwise unchanged, preserved as the historical record.

This plan does not authorise BUILD; `contracts/axiom-knowledge-register-integrity.md`
is named as a proposed future file, not created by this round.

## Review corrections (2026-12-13, PR #11)

### Fixed — independent fresh-context review

- `planning/phase-02-stage-2.4a-protected-oracle-design.md` §5.1: an
  unsupported "available on GitHub Free for public repositories"
  generalisation, corrected to rest only on what is actually confirmed
  (this repository's own active ruleset, checked directly); §5.5's
  similar, unconfirmed claim flagged with the same caveat rather than
  left standing on the now-corrected reasoning.

### Fixed — native Codex review (2 genuine findings)

- Same design document, §4/§6/§9: "trusted comparison occurs outside
  the candidate's control" described same-job, later-step separation,
  which does not actually isolate a candidate from a comparison step
  sharing that job's filesystem/environment. Fixed: separate jobs
  connected only by an artifact upload/download; added a named
  persistence/interception counterexample to the enforcement tests.
- `planning/phase-02-stage-2.3-implementation-plan.md` §4.2: the
  dangling-reference check scanned only the `resolved_into` direction,
  silently passing a `resolves`-only record with a missing or
  non-reciprocating target. Fixed: both directions scanned; two new
  fixtures and AC19/AC20 added.
- Same plan, §8: the delivery sequence could satisfy every original
  acceptance criterion without ever wiring the integrity/drift gate
  into Ledgerkit's own CI, leaving a real future duplicate ID or
  dangling reference free to pass Ledgerkit's existing test suite
  unchanged — contradicting `planning/phase-02-template.md` §2.3's own
  exit requirement. Fixed: PR 2b-equivalent now requires that wiring,
  demonstrated on a disposable branch, never on real `main`; AC21
  added.

### Disclosed, not fixed (a process deviation, not a content defect)

- This PR was opened before the independent review ran, not after, as
  the authorising prompt's Workstream E specifies. The review still
  happened, found real issues, and those issues are fixed above — but
  the ordering itself deviated from the prompt as written. Recorded
  here rather than silently corrected after the fact by pretending the
  original ordering was followed.

Both reviewers' findings are disposed above; no finding was disputed
or deferred. CI and the governed-document validator re-run clean on
the corrected head (see the commit this entry accompanies).

## Second review round (2026-12-13, PR #11, commit 22272c2)

### Fixed — native Codex review, round 2 (1 genuine P1 finding)

- `planning/phase-02-stage-2.4a-protected-oracle-design.md` §6 point
  5: "may additionally require the oracle's published verdict" made
  the candidate-side merge gate optional, and did not require that
  check to be posted by the oracle's own identity rather than a
  candidate-repository workflow the implementing agent's own
  credential could edit to self-report success — the same §5.2 bypass,
  one level up, not actually closed despite the surrounding text's
  claim. Fixed: the candidate-side requirement is now mandatory,
  posted by the oracle's own identity, and configured required by the
  repository owner, not the implementing agent; enforcement test 5
  extended to attempt an actual merge with a failing/absent oracle
  verdict and observe GitHub block it, not merely observe the oracle's
  own bookkeeping.

This is this corrective cycle's second round (`AGENTS.md` §14 step 7
permits up to three); not disputed, not deferred.

## Stage 2.3 implementation-readiness corrections (2026-12-13, PR #11)

### Changed

- `planning/phase-02-stage-2.3-implementation-plan.md`: substantially
  revised to resolve five independent implementation-readiness
  findings (A–E), per
  `planning/prompts/010-stage-2.3-implementation-readiness-corrections.md`:
  - **Finding A**: added an end-to-end source-drift enforcement
    contract — revision establishment, change-record construction,
    an Axiom-owned disposition/waiver sidecar
    (`knowledge/impact-dispositions/<claim-id>.yaml`, mirroring the
    existing scope-manifest precedent) with an exact binding rule
    preventing a stale acknowledgement from silently satisfying a
    later change, and the seven-condition acceptance table the
    authorising prompt specified verbatim.
  - **Finding B**: a full, direct inventory of all 49 live Ledgerkit
    compat-register entries (not the four example files named in the
    prompt) found 100% of non-colon `implementation[]`/`tests[]`
    references resolve under a deterministic, filesystem-verified
    normalisation rule, and zero genuinely ambiguous/malformed
    entries — no Ledgerkit record corrections needed.
  - **Finding C**: added a requirements-to-acceptance traceability
    matrix, surfacing one previously-unnamed deferral (historical ID
    reuse via base/head comparison's own limits) that now requires an
    explicit owner decision rather than being silently absent.
  - **Finding D**: found the prior draft's proposed new Axiom-Dev-side
    CI job (`ci_integrity_gate.py`) was unnecessary — the existing
    `python-unit-tests` job already covers synthetic fixtures with no
    workflow change. Removed it; specified a real new job belongs in
    Ledgerkit's own CI, with a concrete `check-drift` CLI subcommand
    and exit-code contract as the consumer-validation interface.
  - **Finding E**: corrected `phase-02-template.md`'s stale "Planned"
    status and stale minimum-reading-path pointer, and —
    found only by directly checking for the exact heading named —
    `planning/ROADMAP.md`'s own separate stale Phase 2 section
    heading, missed by the prior round's reconciliation.
- `planning/phase-02-template.md`: status line and minimum-reading
  path corrected (Finding E).
- `planning/ROADMAP.md`: Phase 2 section heading corrected from
  "(Planned)" to "(In progress)" (Finding E, caught by this round's
  own direct verification, not assumed already fixed).

### Verified, confirmed unchanged by this round

- Ledgerkit's pinned Axiom revision, launcher self-bootstrap mechanism,
  CI workflow, GitHub enforcement settings (no ruleset, no classic
  branch protection, confirmed with an admin-level credential) and
  zero-mandatory-dependency contract were all re-inspected directly
  this round — see the implementation plan's own §1.
- `planning/phase-02-roadmap-refinement.md` and
  `planning/phase-02-planning-review.md` both still describe "Phase 2
  ... Planned" but are dated historical records of the project's
  state when each was written — correctly left unchanged, per
  `phase-02-template.md`'s own convention against rewriting history.

## Third Codex review round on this PR (2026-12-13, commit 4e5788f)

### Fixed — native Codex review, round 3 (2 genuine findings)

- `planning/phase-02-stage-2.3-implementation-plan.md` §7.3: the
  disposition-binding design bound an acknowledgement to "the exact
  repository `head` it was made against," which is logically
  circular for a version-controlled sidecar file — committing the
  disposition changes `head` to a value the disposition could not
  have recorded in advance. Fixed: rebound to the specific dependency
  path's own last-touch commit, which the disposition's own commit
  does not change. AC24/AC25 corrected; the acceptance-test
  requirement now requires real Git-commit fixtures, not substituted
  SHA values.
- Same plan, §8.3: the Ledgerkit CI YAML example used bare
  `github.sha` for `--head`, which is an ephemeral merge-commit SHA on
  `pull_request` events (not the PR's real head, and a value that
  changes on every base-branch update with no candidate change) —
  contradicting §7.1's own prose contract. Fixed: uses the real PR
  head SHA with a push-event fallback.

Not disputed, not deferred. This is this PR's third corrective round;
each round has fixed real, independently-confirmed defects, not
stylistic disagreements.

## Independent fresh-context review, 3 further findings (2026-12-13)

### Fixed — independent review (dispatched in parallel with round 3's
### Codex request, against the same commit)

- `planning/phase-02-stage-2.3-implementation-plan.md` §3: the
  traceability matrix cited "ADR 0002 Decision 4" for the
  duplicate-ID/stable-identity rows — that decision is about the
  documentation-schema validator's deferral to Stage 1.1, unrelated to
  identity. Fixed: corrected to ADR 0008 Decision 4.
- Same plan, §7.3/§7.4: did not disclose that a disposition's
  `reviewed_by` field is checked only for presence, never for actual
  independence from the triggering change's author. Fixed: added the
  same "necessary, not sufficient" disclosure
  `phase-02-knowledge-api-design.md` §3b already makes for
  `verified_by`, named the concrete exploit (Ledgerkit has no
  merge-enforced review today), and named this as, in miniature, the
  same authority-over-the-record problem Stage 2.4a addresses at
  larger scale, without pulling that scope into Stage 2.3.
- Same plan, §11: "AC21's real-data half is PR B's" wrongly implied a
  synthetic half existed elsewhere. Fixed: reworded.

Independently re-confirmed, not merely restated: both of round 3's
Codex findings (same two defects, found independently); Finding B's
entire 49-entry inventory, re-derived from the real register, not
trusted from this plan's own table; Finding D/E's claims against the
real code, CI and GitHub settings.

Isolation achieved: Level 2 (fresh-context, same operator/session,
best-effort), stated explicitly, not overstated.

## Fourth Codex review round on this PR (2026-12-13, commit 32b2baa)

### Fixed — native Codex review, round 4 (1 genuine P1 finding)

- `planning/phase-02-stage-2.3-implementation-plan.md` §7.2/§7.4: the
  disposition-requirement trigger for an upstream `compatibility_target`
  bump relied solely on whether `api.impacted()` itself returned a
  finding. Design §4's own settled, correct exemption (a claim with
  no scope manifest, already bumped to `head`, is not flagged by
  `impacted()` — nothing for that function to compare) meant exactly
  that legitimate bump shape could pass `check-drift` with no
  disposition at all, contrary to AC26. Fixed: `check-drift` now
  performs its own direct `compatibility_target` diff, independently
  of `impacted()`'s narrower rule, and requires a disposition for any
  detected bump regardless of whether `impacted()` separately flags
  it. AC26 extended with the explicit no-manifest sub-case.

This did not require reopening `impacted()`'s own settled design — the
fix is entirely in `check-drift`'s own, separate trigger logic. This
is this PR's fourth corrective round; each round has fixed a real,
independently-confirmed defect.

### Fixed — second finding from the same round-4 Codex review, initially missed

- `planning/phase-02-stage-2.3-implementation-plan.md` §3/§5.0: §3's
  traceability matrix asserted malformed-record detection was
  "already mechanically enforced, pre-existing" — true only for a
  direct `get()` lookup, not for any register-wide scan this stage
  adds, since `load_register` never adds a malformed file to
  `records` at all. Fixed: added §5.0's `check_malformed_records`
  function, called unconditionally by `check-drift`, failing closed
  regardless of whether any valid claim was impacted; AC34 and
  fixture 7 added.
- **Self-correction, found while making the above fix**: the
  "Concrete seeded-fault fixtures" bullet list (fixtures 1–6) that
  AC1–AC4/AC19/AC20 already cited by number had been dropped entirely
  from this document during an earlier round's full rewrite —
  restored, matching exactly what those acceptance criteria already
  assumed existed. A real internal-consistency gap this round's own
  work surfaced, not introduced by it.

## Fifth Codex review round on this PR (2026-12-13, commit 91ccc11)

### Fixed — native Codex review, round 5 (2 genuine P2 findings)

- `planning/phase-02-stage-2.3-implementation-plan.md` §5.4/§3: the
  required source-revision rule was stated but never enforced -- no
  `check_*` function existed, `check-drift` never called one, and §3
  cited a nonexistent "AC4.4." Fixed: added
  `integrity.check_source_revisions`, called unconditionally; AC35
  replaces the dangling citation.
- Same plan, §5.2: the dangling-relationship scan never covered
  explicit `related:` links, and `check-drift` never calls
  `api.related()` either, so a dangling `related` reference could
  never make CI fail -- contradicting the knowledge-API design's
  explicit requirement that it be caught mechanically. Fixed:
  `check_dangling_relationships` also existence-checks `related:`
  targets; AC36 added.

This is this PR's fifth corrective round. Each round has fixed a real,
independently-confirmed defect.

## Final corrective amendment: 5 further findings, Git-reproduced (2026-12-13)

Per `planning/prompts/011-stage-2.3-final-corrective-amendment-and-implementation.md`,
disclosed as open item 6 of the prior round plus four related owner
findings, all reproduced with real disposable Git repositories before
being fixed:

- Disposition bindings now use Git blob (content) hashes, not commit
  identity — confirmed a real squash merge preserves blob hashes while
  changing every touched file's last-touch commit SHA. Binds both
  before/after content per path and the exact upstream `from`/`to`
  pair, so a different transition landing on the same final content,
  or a reversed/repeated version bump, is not wrongly covered by an
  old disposition. AC24/AC25 corrected; AC38–AC41 added.
- `check-drift` now compares against the actual `git merge-base`, not
  a literal base SHA — confirmed a divergent base branch previously
  caused a base-only commit to be wrongly attributed to the candidate.
  CI checkout now pins the real candidate head explicitly, since a
  `pull_request` event's default checkout is a different synthetic
  tree. Flags renamed `--base-ref`/`--candidate-head`. AC37 added.
- New base-vs-head obligation diff (§7.4) catches a claim or
  dependency reference removed in the same change that also edits the
  dependency — invisible to every `candidate_head`-only check
  previously specified. AC42/AC43 added.
- New unconditional `check_unresolved_references` (§5.3) — a broken
  local reference now fails `check-drift` even when no `impacted()`
  finding happens to exist for the same change set; historical
  `pinned_at` evidence still validated against its own pin, not
  current `HEAD`. AC44/AC45 added.
- Traceability (§3) extended with rows for the merge-base and
  obligation-preservation requirements, previously unrepresented;
  the historical-ID-reuse deferral is now a resolved owner decision,
  not an open question.

This is this PR's sixth corrective round overall, and the first
authorised to also resolve the historical-ID-reuse deferral and adopt
the roadmap refinement. Not yet merged; not yet re-reviewed this
round.

## Three further targeted fixes (2026-12-13, prompt 012)

- Dependency removal now unconditionally requires disposition — the
  prior rule also required the dependency's content to change in the
  same window, missing a two-PR evasion (remove the reference in PR
  1 with the file untouched, edit the file freely in PR 2). AC46
  added.
- Push-triggered `check-drift` runs now explicitly reject a
  non-fast-forward update (exit 2) rather than silently computing a
  merge-base against an unrelated, misleadingly old common ancestor.
  AC47 added.
- Disposition binding's one remaining gap (content replay via
  revert-then-revert-back) is now explicitly disclosed as an
  accepted, bounded limitation rather than left unstated.

Not yet re-reviewed this round.

## Roadmap refinement adopted; Stage 2.3 BUILD authorised (2026-12-13)

Per `planning/prompts/011-...md` and `012-...md`: `planning/ROADMAP.md`'s
Stage 2.4a row and Stage 2.6 row updated from "proposed" to "adopted
by owner decision" (sequencing only — neither implemented, neither
self-authorising for its own eventual BUILD). Stage 2.3's row updated
to "BUILD authorised... In progress." `planning/CONTEXT.md` updated
to match. Phase 2 remains not marked Completed; Stage 2.3 remains not
marked Completed.

## Final corrective round: Codex + independent review (2026-12-13)

- `README.md`, `ROADMAP.md`'s and `CONTEXT.md`'s summary lines, and
  the implementation plan's own header still said "awaiting
  independent review and owner authorisation" after BUILD had been
  authorised -- a real risk of a fresh session stopping or reopening
  the planning cycle. Fixed: all four now distinguish BUILD
  authorisation, Implementation PR A's own merge, and Stage 2.3's own
  completion as three separate gates.
- SS7.4's obligation diff now explicitly reuses the existing
  normalised path extraction (preventing a false positive on a
  cosmetic reference-text edit) and exempts a properly-retired
  claim's own dependency pairs from a duplicate finding already
  covered by the claim-presence check. AC48/AC49 added.
- AC43's fixture column now names both fixtures its own
  failure-condition column required.
- Two remaining design questions (pull_request-path base integrity;
  rename/deletion disposition ambiguity) disclosed explicitly as open
  items for PR A's own contract-first workstream, not fixed this
  round and not silently assumed safe.

## Implementation PR A: Stage 2.3 built (2026-12-13)

Branch `phase-2/stage-2.3-pr-a-integrity-drift`, against merged main
`3b6ff197`. Full scope from `planning/phase-02-stage-2.3-implementation-plan.md`
implemented: the axiom-dev#9 precedence fix (`native_adapter.py`),
whole-register integrity checks (`integrity.py`: malformed records,
duplicate IDs, source revisions, dangling relationships including
`related:`, unconditional unresolved-reference enforcement),
`related()`/`impacted()` (`api.py`), and the `check-drift` consumer
gate (`drift.py` + CLI subcommand) -- merge-base comparison,
content-blob-bound disposition/waiver cross-referencing, the
base-vs-head obligation diff, and a direct `compatibility_target`
diff independent of `impacted()`'s own narrower exemption. 247 tests
pass (175 pre-existing/carried + 72 new across
`test_axiom_knowledge_integrity.py`,
`test_axiom_knowledge_api_related_impacted.py`,
`test_axiom_knowledge_drift.py`), the latter using real Git
repositories including actual `git merge --squash` and `git rebase`,
not simulated equivalents. New governed contract:
`contracts/axiom-knowledge-register-integrity.md`.

Two genuine defects found and fixed during BUILD, before any external
review:

- `drift._load_dispositions` was missing its own `return` statement
  (would have silently returned `None`, breaking every disposition
  lookup) -- caught by direct code re-reading, fixed before any test
  ran against it.
- The plan's own §7.2 upstream-bump rule, as first implemented, routed
  every upstream transition through `api.impacted()`'s two-case rule --
  which correctly implements AC26(a) but deliberately **exempts**
  AC26(b)'s shape (a claim already re-pinned with no scope manifest at
  all). Fixed: `check-drift` now evaluates every claim party to an
  observed transition directly, never relying on `impacted()`'s own,
  narrower, correct-for-a-different-purpose exemption.

One genuine specification conflict found by direct counterexample,
fixed by disclosure rather than by silently favouring either side:
the plan's unconditional "`base_ref` must be an ancestor of
`candidate_head`" non-fast-forward rejection (AC47) is incompatible
with ordinary pull-request validation (AC37), where the base branch
legitimately advances past the fork point and is *never* an ancestor
of the PR's own head -- confirmed by reproducing AC37's own fixture
and watching the unconditional rule reject it. `check-drift`'s shared
`--base-ref`/`--candidate-head` pair carries no signal distinguishing
a `push` invocation from a `pull_request` one, so the two ACs cannot
both be satisfied by one rule. Resolved for this PR: the ancestor
check is not wired into the default path (ordinary PR validation
works); the detection primitive (`_is_ancestor`) exists and is tested
directly; closing the gap for real needs an explicit CLI mode flag or
workflow-level condition, neither added this round. Disclosed in
`contracts/axiom-knowledge-register-integrity.md`'s own "Non-goals /
disclosed limitations" section for owner decision -- not silently
resolved either way, and AC47 is not claimed as satisfied by the
default CLI path.

Not yet independently reviewed or Codex-reviewed; PR A not yet opened.

## PR A corrective round: independent review (Level 2, 2026-12-13)

Disclosed isolation: a freshly-dispatched subagent, same operator, no
mechanical separation from the session that wrote the code (Level 2
per `docs/agent-isolation.md`). One blocking finding, confirmed real
before fixing:

- `check-drift` read the live working tree (`native_adapter.load_register`)
  for every `candidate_head`-side integrity check, silently
  substituting whatever was actually checked out for whatever
  `--candidate-head` named. Demonstrated wrong in both directions by
  the reviewer's own repro scripts: a healthy named revision wrongly
  inheriting a later, broken working tree's findings, and -- more
  dangerous -- a broken named revision wrongly reported clean because
  the working tree had since moved on to a fix. Contract clause 10
  claimed this never happened; it was false for every check except
  `check_identity_changes`.

  Fixed: a new `load_register_index_at_revision` (mirroring
  `native_adapter.load_register`'s exact malformed/duplicate-id
  validation logic, sourced from `git show`/`git ls-tree` instead of
  the filesystem) now backs *both* the `merge_base` and
  `candidate_head` sides of every integrity check and the obligation
  diff. `api.impacted()` itself has no revision-aware form and is not
  given one here (its own public signature reads the working tree by
  design, and duplicating its logic a second time was rejected as
  worse than the alternative) -- instead, `run_check_drift` now
  explicitly verifies the working tree's actual `HEAD` matches the
  resolved `candidate_head` before calling it, failing closed (exit 2)
  on a mismatch rather than silently evaluating the wrong tree.
  `_ls_register_files` was also corrected to a non-recursive listing
  (`git ls-tree --name-only <rev>:<dir>`, matching `load_register`'s
  own "no nested descent" convention exactly) -- the prior `-r`
  recursive form was a latent, lower-severity instance of the same
  category of bug, not yet manifested in any real fixture.

  Four new regression tests added
  (`CandidateHeadIsRevisionAwareTests`), reproducing both of the
  reviewer's repro directions plus a direct proof that the register
  snapshot itself (not just the final exit code) is revision-aware.

One minor nit fixed: `check_source_revisions` only distinguished
"falsy" from the literal string `"latest"`, so a non-string truthy
`compatibility_target` (e.g. an unquoted YAML float) would have
silently passed. Fixed to require a string explicitly.

Contract updated (clause 10 corrected to state what the code actually
does now, plus a new clause 15 naming the explicit working-tree
guard) rather than left overclaiming. 251/251 tests pass.

## PR A corrective round: native Codex review, commit 5bdfc89 (2026-12-13)

Four findings, all confirmed real:

- Codex independently found the same `_ls_register_files` recursive-
  listing bug the Level 2 independent review's fix had already
  corrected (both reviews converged on it) -- already fixed by this
  point, no further action needed.
- **A disposition with `disposition: rejected`, or no `disposition`
  field at all, passed the blob-hash check and silently cleared the
  obligation it should have left open** -- `_disposition_is_malformed`
  checked `reviewed_by`/`reviewed_date`/`claim_id` but never the
  `disposition` field's own value. Fixed: only `acknowledged`/`waived`
  can ever clear a finding; `waived` additionally requires a non-empty
  `waiver_scope`, per SS7.3.
- **A sidecar with no `claim_id` (or invalid YAML, or not a mapping)
  was silently discarded**, invisible to every later check since
  nothing keys a claim_id-less entry. Fixed: `_load_dispositions` now
  returns `(dispositions, malformed_findings)`, reporting every
  unreadable sidecar by file path.
- **A waiver that cleared a finding left no trace in the report** --
  contract clause 12/AC27 require a waiver to remain explicitly
  visible, not indistinguishable from an ordinary pass. Fixed: a new
  `applied_waivers` field on `DriftReport`, populated at all three
  sites a disposition can cover a finding (`impacted()` findings,
  upstream-bump, and the obligation diff's `removed_dependency`
  check). The existing AC27 test itself was also found to assert
  nothing meaningful -- it exercised an `added` change (`impacted()`
  never flags one), so it passed with zero findings to waive in the
  first place, not because the waiver mechanism worked. Rewritten to
  use a real modification, with two new tests added for the
  missing-`waiver_scope` and invalid-status cases, plus one for the
  orphaned-sidecar case.

Contract clause 12 corrected to match. 254/254 tests pass. Codex
review requested again on the new head.

## PR A corrective round: native Codex review, commit 4bf81dc (2026-12-13)

Three further findings, all confirmed real:

- **The working-tree-matches-`candidate_head` guard checked commit
  identity only.** `HEAD` resolving to `candidate_head` does not mean
  `api.impacted()`/`_load_dispositions()` (direct filesystem reads)
  actually see `candidate_head`'s own committed content: an
  uncommitted removal of a flagged reference, or an untracked (never
  committed) disposition sidecar, bypassed the check entirely despite
  `HEAD` matching. Fixed: `run_check_drift` now also fails closed on
  any staged/unstaged/untracked change (`git status --porcelain`),
  with one deliberate exclusion -- `.axiom-local/events.jsonl`, the
  by-design local event-log side effect every prior `api.impacted()`
  call writes, which would otherwise make every *second*
  `check-drift` call in a given checkout spuriously fail closed.
- **`check_identity_changes`'s register-path filter was a prefix
  match**, admitting a file in a nested `examples/` subdirectory that
  neither register loader in this module ever descends into. Fixed to
  require a direct child of the register directory, matching
  `load_register_index_at_revision`'s own "no nested descent"
  convention exactly.
- **A disposition's `acknowledged_paths`/`acknowledged_upstream_transition`
  shape was never validated** before being treated as well-formed --
  a bare-string entry either passed silently (nothing yet to compare
  it against) or raised an uncaught `AttributeError` the moment a real
  finding needed checking against it. Fixed: shape-validated in
  `_disposition_is_malformed` before any downstream `.get()` call.

Six new regression tests added, two for each finding (both failure
directions for the dirty-tree guard, a positive confirmation the
event-log exclusion itself doesn't regress the guard, the nested-
examples non-match, and the malformed-shape case). Contract updated
(clauses 13, 15 revised; new clause 16). 259/259 tests pass. Codex
review requested again on the new head.

## PR A corrective round: native Codex review, commit 625054b (2026-12-13)

Two further findings, both confirmed real:

- **The historical register location was resolved once, from
  `candidate_head`'s own `knowledge/README.md`, and reused for the
  `merge_base` snapshot.** A candidate that also relocates the
  register (changes the `register:` directive) silently produced an
  empty base register, making a genuinely removed claim at the old
  location invisible to the obligation diff entirely -- confirmed by
  a real fixture (relocating from a register containing claim A to a
  new one containing only claim B produced zero findings). Fixed: a
  new `resolve_register_relative_at_revision` resolves the register's
  own location independently at `merge_base`, via a revision-aware
  `git show` of `knowledge/README.md` at that exact revision, mirroring
  `discovery._read_register_directive`'s own parsing.
- **Upstream-transition matching used only a claim's current value**,
  checked against a project-wide set of distinct observed transitions.
  Two claims for the same project undergoing *different* transitions
  in one comparison window cross-matched whenever the first claim's
  own post-bump value happened to equal the second transition's
  starting value (claim A: 1.52.3->1.52.4; claim B, same project:
  1.52.4->1.52.5 -- A's post-bump value, 1.52.4, coincidentally equals
  B's transition's own `from`), leaving A flagged for a transition it
  never underwent, with no way for A's own correct disposition to
  cover it. Fixed: a claim is now only considered party to a
  transition if its own `merge_base`-side value equals that
  transition's own starting value.

Two new regression tests added, each reproducing one finding directly
with a real two-entity fixture. Contract clauses 10/11 updated to
match. 261/261 tests pass.

## PR A corrective round: native Codex review, commit 38d6ccc (2026-12-13)

**Third corrective round after the initial review -- the bound
`AGENTS.md` SS14 defaults to.** Two further findings, both confirmed
real and fixed; per that same bound, no further Codex review is
requested this round -- see the final report for the explicit
disclosure.

- **`_diff_name_status` parsed `git diff --name-status`'s default,
  tab-separated display output**, which Git's own pathname quoting
  (`core.quotePath`, on by default) escapes a non-ASCII, tab- or
  backslash-containing path into a different string than the one
  actually on disk -- a change record built from the quoted form never
  matched the register's own real dependency path, silently letting a
  real change through with no finding at all. Fixed: `-z` (NUL-delimited,
  unquoted output), parsed field-by-field instead of by line/tab.
- **`check_unresolved_references` raised an uncaught `TypeError`** on
  valid YAML such as `implementation: [{}]` (a dict or list entry):
  checking `(field, entry) not in resolved_fields` hashes the tuple,
  and an unhashable entry crashed the whole gate instead of being
  reported as an unresolved reference in its own right. Fixed: entry
  type is checked before the membership test, short-circuiting before
  any hash attempt.

Four new regression tests added (two per finding: implementation[] and
tests[] separately for the crash, and a direct `build_change_records`
check plus a full `run_check_drift` check for the quoting fix).
Contract clauses 5 and 9 updated to match. 264/264 tests pass, CI
green on the pushed commit. No further Codex review requested this
round, per the three-round bound -- see the final report.

## PR A corrective round: independent assessment of commit 9a10cd3, five findings (prompt 013) (2026-12-14)

**One additional bounded corrective cycle, authorised beyond the
three-round `AGENTS.md` SS14 default** after an independent assessment
of commit `9a10cd3` (merge readiness 8/10) identified five further
findings. All five reproduced and fixed, each with new regression
fixtures demonstrating both the defect and the corrected behaviour.

- **Finding A -- AC47 (non-fast-forward push rejection) was a tested
  primitive (`_is_ancestor`), never wired into any code path.** Added
  an explicit `--mode pull-request`/`--mode push` CLI flag
  (`resolve_revisions`/`run_check_drift` both take `mode`); `push`
  compares the actual before/after revisions and rejects closed unless
  `base_ref` is a real ancestor of `candidate_head`; `pull-request`
  (default) is the pre-existing merge-base behaviour, unaffected.
  Demonstrated through the actual `cli.main()` entry point, not only
  the underlying primitive: an ordinary divergent PR still passes
  under the default mode, a fast-forward push passes under `--mode
  push` and still detects its own content change, and a force-pushed
  (non-fast-forward) update is rejected closed (exit 2).
- **Finding B -- a disposition's `acknowledged_paths` entry bound only
  to `(path, before_blob, after_blob)`, with no obligation type.** A
  disposition genuinely reviewing an ordinary content modification
  could, by blob-hash coincidence (most directly: AC42/AC46's own
  "reference removed, dependency content unchanged" shape), silently
  also clear a *dependency removal* finding on the same path that no
  one ever reviewed as a removal; a rename's own obligation reduced to
  exactly a plain deletion's shape, with no way to assert what it was
  actually renamed *to*. Fixed: each entry now carries an `obligation`
  (`modified`/`deleted`/`renamed`/`removed_dependency`, defaulting to
  `modified` for backward compatibility with every disposition written
  before this field existed) that must match the finding's own actual
  type; a `renamed` entry additionally carries `renamed_to`, checked
  against the real observed destination, with the "after" blob read
  from that destination rather than the vanished old path.
- **Finding C -- dispositions were a direct filesystem read, and the
  working-tree dirty guard did not see `.gitignore`d paths.** An
  uncommitted or `.gitignore`d sidecar/register/scope-manifest file
  was invisible to `git status --porcelain`'s own default scan while
  still fully visible to a raw filesystem read. Fixed: dispositions
  are now read via revision-aware `git show`/`git ls-tree`
  (`_load_dispositions_at_revision`), removing them as a working-tree
  dependency entirely; the remaining guard (for `api.impacted()`'s own
  register/scope-manifest reads) now scans with `--ignored`, scoped to
  just those two directories so an unrelated ignored build artifact
  elsewhere (`__pycache__/`) does not false-positive.
- **Finding D -- disposition schema validation had gaps.**
  `acknowledged_paths: 42` (wrong enclosing type) crashed with an
  uncaught `TypeError` (`42 or []` evaluates truthy). Two sidecars with
  different filenames declaring the same `claim_id` silently picked
  one, discarding the other's review. A sidecar's filename was never
  checked against its own `claim_id` field. Fixed: enclosing-type
  validation before iterating; `duplicate_disposition` (checked by
  claim_id first, independent of filename, since checking filename
  match first would itself always flag one member of a duplicate pair)
  and filename/claim-ID mismatch are each their own named, actionable
  finding.
- **Finding E -- ambiguous project-wide upstream divergence produced
  contradictory findings.** When the same base value diverges to more
  than one distinct target across different claims (A: `1.0`->`2.0`,
  B: `1.0`->`3.0`), a third, unmoved claim (C, still at `1.0`)
  previously received two separate, contradictory "not yet re-pinned"
  findings -- an impossible disposition requirement. Fixed: transitions
  are grouped by `(project, base_target)`; an unmoved claim caught in a
  genuinely divergent group receives exactly one
  `upstream_transition_conflict` finding naming every observed target,
  clearable by a disposition bound to one specific `(base, head)` pair
  among them; a claim whose own current value is itself one of the
  divergent heads is unaffected (still resolved individually, exactly
  as before).

Contract clauses 8, 10, 11, 12, 15 updated; clause 16 rewritten and
expanded (schema integrity); "Non-goals" section updated to mark AC47
and the rename-destination-identity gap resolved, and to name the
accepted content-replay limitation explicitly rather than reference a
now-superseded disclosure. 19 new regression tests added (4 push-mode/
pull-request-mode CLI tests, 2 upstream-conflict tests, 3
disposition-schema tests, 8 obligation-binding tests, 2 ignored-file
tests), plus one existing test
(`test_untracked_disposition_does_not_silently_pass`) revised in place
to assert the new, better revision-aware outcome (the finding is still
caught, now because the uncommitted sidecar is simply absent from the
gate's view, not via a `RevisionError`). 283/283 tests pass; all
governed documents validate. See the final report for CI status,
independent review disposition, and the READY/NOT READY
recommendation.

## PR A corrective round: independent review of commit 0668b65, one new finding (2026-12-14)

**Independent fresh-context review (Level 2, same operator) of the
prompt-013 corrective round itself**, dispatched per prompt 013 SS4.
Confirmed findings A-D fixed with no counterexample found; found
finding E's own fix (the `(project, base_target)` grouping) carried a
genuine silent-miss defect, distinct from finding E's own documented
redundant-finding bug and not one of findings A-E:

- **The per-claim project match in the upstream-bump loop checked only
  a claim's own head-side `upstream.project` field**, while
  `detect_upstream_changes` (which names the transition's group) uses
  a head-or-base fallback, since `project` can itself be dropped from
  a claim's `upstream` block alongside a legitimate
  `compatibility_target` bump in the same commit. A real single-claim
  repro (no divergence, no other claims in the project at all) --
  `upstream: {project: hledger, compatibility_target: "1.0"}` at
  `merge_base`, bumped to `{compatibility_target: "5.0"}` (`project`
  key dropped) at `candidate_head` -- produced zero findings at all,
  silently skipping the one claim its own transition was about and
  contradicting rule 11's own "every claim actually touched by an
  observed transition requires a matching disposition, full stop"
  requirement. Fixed: the per-claim match now uses the identical
  head-or-base fallback.

One new regression test added
(`test_claim_with_project_dropped_at_head_is_not_silently_skipped`).
Contract rule 11 updated. 284/284 tests pass. See the final report for
CI status and the READY/NOT READY recommendation.

## PR A corrective round: native Codex review of commit 0668b65, two findings (2026-12-14)

Native Codex review requested against commit `0668b65` (the prompt-013
corrective round); two findings, both confirmed real and fixed:

- **`_ls_register_files` used `git ls-tree --name-only`'s default
  (quoted) output.** A register file named `café.yaml` is emitted
  quoted (`"caf\303\251.yaml"`), never matching the `.yaml` suffix
  filter -- silently dropping it from every scan this function backs,
  including the integrity checks and disposition discovery (it also
  lists `knowledge/impact-dispositions/`). A real fixture reproduced
  an invalid `compatibility_target: latest` on such a file going
  entirely unreported. Fixed: `-z` (NUL-delimited, unquoted output),
  matching the fix already applied to `_diff_name_status`.
- **`detect_upstream_changes` inserted a non-string
  `compatibility_target` into a `set`.** `check_source_revisions`
  already correctly flags a non-string value (a YAML mapping or list)
  as its own `source_revision` finding, but transition detection
  subsequently tried to add a tuple containing that same unhashable
  value, raising an uncaught `TypeError` and crashing the whole gate.
  Fixed: a non-string `base_target`/`head_target` is excluded before
  it reaches the `set`.

Two new regression tests added
(`test_non_ascii_register_filename_is_not_silently_dropped`,
`test_non_string_compatibility_target_does_not_crash_transition_detection`).
Contract rules 10/11 updated. 286/286 tests pass.

## PR A corrective round: native Codex review of commit 7bdc6a2, two findings (2026-12-14)

Native Codex review requested against commit `7bdc6a2`; two findings,
both confirmed real and fixed:

- **`candidate_head`'s own register location was resolved via
  `discover_register_root`'s working-tree read** of
  `knowledge/README.md`. An uncommitted edit to that marker --
  redirecting `register:` to a different, clean, tracked directory --
  silently made `run_check_drift` read the wrong, empty directory for
  `candidate_head`, hiding a genuine finding in the real register
  entirely; the dirty guard, scoped only to the *selected* directory
  and scope-manifests, never looked at the real one or the marker file
  itself. Fixed two ways: `candidate_head`'s own register location is
  now resolved the same revision-aware way as `merge_base`'s
  (`resolve_register_relative_at_revision`, never
  `discover_register_root`), and the discovery marker itself is now a
  third pathspec in the working-tree dirty guard's own scope, as an
  independent second safeguard against `api.impacted()`'s own internal
  working-tree register discovery.
- **`check_dangling_relationships` hashed `resolved_into`/`resolves`
  without checking they were strings first.** Valid YAML such as
  `resolved_into: [B]` is truthy, so `records.get(resolved_into)`
  raised an uncaught `TypeError` on the unhashable list instead of
  being reported, crashing `run_check_drift()` entirely. Fixed: a
  non-string value is now its own `dangling_relationship` finding,
  checked before the dict lookup.

Three new regression tests added
(`test_uncommitted_register_redirect_does_not_silently_hide_the_real_register`
in `tests/test_axiom_knowledge_drift.py`;
`test_non_string_resolved_into_does_not_crash`,
`test_non_string_resolves_does_not_crash` in
`tests/test_axiom_knowledge_integrity.py`). Contract rules 10, 15 and
A.4 updated. 289/289 tests pass.

## PR A corrective round: native Codex review of commit fa0e719, two findings (2026-12-14)

Native Codex review requested against commit `fa0e719`; two findings,
both confirmed real and fixed. Convergence: this is this prompt's
third corrective round against native Codex findings, the
`AGENTS.md` SS14 default bound for a single corrective cycle --
escalation/disclosure, not a further round, applies to anything found
beyond this point (none was, per the final report).

- **`resolve_register_relative_at_revision` passed the raw, unnormalised
  `register:` directive value to Git.** A textually-unnormalised but
  semantically equivalent directive
  (`register: dev-docs/../dev-docs/compat-register`) resolves fine
  under `discover_register_root`'s working-tree `Path.resolve()`, but
  `git ls-tree`/`git show` do not perform the same `..`/`.` collapsing
  on a tree path -- the directive failed to resolve at all, and
  `_ls_register_files` returns `[]` identically for "this path does
  not resolve" and "this directory is genuinely empty," silently
  hiding every claim in the real register. Fixed: the directive value
  is normalised (`posixpath.normpath`) before use, with an
  out-of-repository result falling back to the generic default
  location.
- **`extract_dependency_paths` (native_adapter.py) and
  `check_unresolved_references`/`_check_reference_entries`
  (integrity.py/native_adapter.py) iterated `implementation[]`/
  `tests[]`/`evidence[]` without checking the enclosing field was
  itself a list.** Valid YAML such as `implementation: 42` is truthy
  (`42 or []` evaluates to `42`), so the unguarded loops raised an
  uncaught `TypeError` on the field itself, crashing `run_check_drift()`
  and `get()`/`find()`'s own diagnostic surfacing alike. Fixed: each
  enclosing field is now type-checked before iteration, reporting a
  malformed field as its own finding where a finding is this
  function's own responsibility (`check_unresolved_references`,
  `_check_reference_entries`), or simply yielding nothing extractable
  from that field where it is a shared, never-raises extraction
  (`extract_dependency_paths`).

Seven new regression tests added across
`tests/test_axiom_knowledge_drift.py`,
`tests/test_axiom_knowledge_integrity.py` and
`tests/test_axiom_knowledge_native_adapter.py`. Contract rules 10,
A.4 and A.5 updated. 296/296 tests pass. See the final report.

### 2026-12-14 — PR A final closeout corrections (prompt 014)

One targeted corrective pass against the independent assessment of
commit `db30da4` (merge readiness 8.8/10), addressing its four
residual findings before requesting a final native Codex review and
proceeding to a merge decision.

- **A `removed_dependency` disposition bound only to `(claim_id,
  path)`, never to which specific reference *field* was reviewed.** A
  single claim can name the same file from two distinct fields
  (`implementation` and `tests`) as two separately removable
  relationships (`obligation_diff`'s own `(field, path)` pairing); a
  disposition entry naming only `path`, with matching blob hashes,
  silently cleared **both** removals even when only one was actually
  reviewed. Reproduced as a real two-field-same-path counterexample
  before the fix existed. Fixed: `acknowledged_paths` entries with
  `obligation: removed_dependency` now also require `field`, checked
  for an exact match in `_disposition_covers_path`.
- **Malformed-input regression matrix (table-driven), covering four
  previously-untested shapes:**
  - `related: 42` (non-list) crashed `check_dangling_relationships`
    with an uncaught `TypeError` -- the same class already guarded for
    `resolved_into`/`resolves`, found to still be open for `related`
    itself (and in `api.related()`'s own independent iteration of the
    same field).
  - `upstream.project: 42` (non-string) did not crash, but silently
    produced **zero findings** for a genuine, undisposed
    `compatibility_target` bump: `detect_upstream_changes` admitted
    the non-string value into its transitions set, then round-tripped
    it through string interpolation for the finding's own `path`
    field, while `run_check_drift`'s per-claim matching compared the
    native, un-interpolated value -- the two no longer compared equal,
    silently skipping the one claim the transition was actually about.
    Fixed: `check_source_revisions` now requires `upstream.project`
    present and a non-empty string; `detect_upstream_changes` now
    excludes a non-string `project` from its result set entirely,
    rather than admitting a value its own later consumers cannot
    reliably match back.
  - A disposition's `reviewed_before_blob`/`reviewed_after_blob`
    present but non-string (e.g. an int or list) previously passed
    `_disposition_is_malformed` unreported -- the later equality test
    against a real string blob hash would simply never match, masking
    a genuinely malformed sidecar as an ordinary "not yet reviewed"
    case.
  - An `acknowledged_upstream_transition` missing `from` or `to` (or
    either present but empty/non-string) previously passed the same
    check unreported, for the same reason.
  Fixed: each shape is now its own `malformed_disposition`/
  `dangling_relationship`/`source_revision` finding, never a crash and
  never a silent pass.
- **Ledgerkit handoff (`planning/phase-02-stage-2.3-ledgerkit-handoff.md`)
  §5 extended**: explicit pass-with-valid-disposition and
  fail-after-a-further-unrelated-change steps added alongside the
  existing fail-without-disposition step; a real squash-merge-preserves-
  disposition demonstration added; the push/non-fast-forward scenario
  now explicitly requires exercising the real GitHub event trigger, not
  only the underlying CLI primitive. §7's documentation note extended
  for the new `field` requirement.
- Documentation reconciled: contract rules 3, 4 and 12 amended;
  `planning/phase-02-stage-2.3-implementation-plan.md` §9 gained AC50–
  AC53 for these four findings.

Six new regression tests added (3 field-binding, 1 non-list `related`,
and two table-driven matrices -- 5 register-field cases, 7
disposition-field cases -- each run with `subTest` per case). 302/302
tests pass.

**Independent review (Level 2, fresh-context, same operator) of this
commit found one further real defect**: the `upstream.project`
validation above was placed *inside* `check_source_revisions`'s
pre-existing `kind in (unsupported, unexplained_mismatch)` early
`continue` — an exemption that legitimately applies to
`compatibility_target` (nothing yet to pin) but was never meant to
extend to `project` (which upstream a claim is about, independent of
whether it has been built yet). This reopened the exact "malformed
`upstream.project` silently produces zero findings for a genuine
transition" gap this same finding was added to close, for this one
`kind` subset — reproduced live: a `kind: unsupported` claim with
`project: 42` and a real `compatibility_target` bump from `1.0` to
`2.0` produced zero findings anywhere, identical to the pre-fix
defect. Fixed by moving the `project` check outside the kind-based
exemption, so it applies unconditionally while the
`compatibility_target` exemption itself is untouched. Two more
regression tests added (one direct, one table-driven across all three
`kind` values via `subTest`). 304/304 tests pass.

**Native Codex review requested against commit `cc03cce`; one finding,
confirmed real and fixed.** `_resolve_one`/`extract_dependency_paths`
(native_adapter.py) extracted a reference's path literally, preserving
any leading `./` (e.g. `./pkg/mod.py:func`). The unconditional
existence check (`check_unresolved_references`) resolves a
`./`-prefixed Git tree path fine, so that reference was never reported
as unresolved -- but `impacted()`'s own path-change matching and the
drift gate's obligation diff both compare the extracted path literally
against `_diff_name_status`'s Git-reported path, which never carries a
`./` prefix. The two silently never matched: a real, undisposed
modification to the referenced file produced **zero findings
anywhere**, for as long as the reference kept its `./`-prefixed
spelling -- reproduced live before the fix existed. Fixed: the
extracted path is now canonicalized (`posixpath.normpath`) once, at
the single shared extraction point every caller already relies on,
rather than patched separately into each comparison site. Two
regression tests added (one direct unit test on
`extract_dependency_paths`, one end-to-end `run_check_drift` fixture).
306/306 tests pass. Contract rule A (`extract_dependency_paths`
paragraph) updated.

**Native Codex review requested against commit `3855ab8`; one finding,
confirmed real and fixed.** `resolve_register_relative_at_revision`
normalised a `register:` directive's value but never checked that the
resolved path actually names a Git tree at that revision. A directive
naming a real, tracked symlink to the actual register directory (e.g.
`register-link -> dev-docs/compat-register`) resolves fine under
`discover_register_root`'s working-tree `Path.resolve()`, but
`git ls-tree <rev>:<path>` only ever operates on a tree-ish -- given a
symlink's own blob, it fails (`fatal: not a tree object`), and
`_ls_register_files` previously treated that identically to "this
directory does not exist at this revision" (a real, by-design
empty-register case for an early historical revision), silently
hiding every claim in the real register from every unconditional
integrity check and the historical obligation diff. Reproduced live: a
real symlinked register directive produced zero findings for a claim
with an invalid `compatibility_target: latest`. Fixed: the resolved
path is now checked via `git cat-file -t <rev>:<path>` immediately
after normalisation; an existing-but-non-tree path raises
`RevisionError` (exit 2), while a genuinely nonexistent path is
unchanged (still the legitimate empty case). Two regression tests
added (the symlink rejection, and an isolated control confirming the
genuinely-nonexistent case is untouched). 308/308 tests pass. Contract
rule 10 updated.

**Native Codex review requested against commit `676b045` (two transient
review-infrastructure failures before a completed run -- unrelated to
this PR's own content, confirmed by re-requesting until a real
`completed`/`failed` status distinction appeared); one finding,
confirmed real and fixed.** `_git_path_exists_at_revision`
(integrity.py) used `git cat-file -e`, which only answers "does any
object exist at this path" -- true for a directory (a Git tree object)
as well as a file. A bare-path reference naming a directory (e.g.
`implementation: [pkg]`, SS5.5.1's leading-token fallback, no
structured separator present) previously passed this check, even
though the implementation plan's own §5.5.1 requires the fallback
token to name an existing *file* -- and `impacted()`'s path-change
matching and the drift gate's obligation diff both compare the
extracted path against individual file paths from a Git diff, never a
directory. A change to any file inside that directory produced zero
findings anywhere, as long as the reference kept naming the directory
itself. Reproduced live: a real `implementation: [pkg]` fixture, a
genuine undisposed modification to `pkg/mod.py`, zero findings. Fixed:
`git cat-file -t`, requiring the result to be exactly `blob`. Two
regression tests added (one direct unit test, one end-to-end
`run_check_drift` fixture). 310/310 tests pass. Contract rule A.5
updated.

**Convergence: this is this prompt's third corrective round against
native Codex findings on the exact final head, the `AGENTS.md` §14
default bound for one corrective cycle (already reached once during
prompt 013's own cycle; reached again here, within prompt 014's own
single targeted corrective pass) -- escalation/disclosure, not a
further round, applies to anything found beyond this point.** See the
final report for the full disposition.
