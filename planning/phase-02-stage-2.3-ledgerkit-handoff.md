# Stage 2.3 Ledgerkit implementation handoff (PR B)

**Status: Prepared, not executed.** This is a self-contained handoff
for a subsequent Ledgerkit-side orchestrator, per
`planning/prompts/011-stage-2.3-final-corrective-amendment-and-implementation.md`
§10 and `planning/prompts/012-stage-2.3-implementation-authorisation.md`
§4. **It does not modify Ledgerkit, change its repository settings, or
execute any of the steps below** — preparing this document is itself
the only action taken under that authorisation. PR B does not start
until Axiom Dev's own Implementation PR A has merged and this document
has been independently reviewed in its own right, the same two-PR
dependency Stage 2.2 established and Stage 2.3's own plan
(`planning/phase-02-stage-2.3-implementation-plan.md` §11) retains.

## 1. Preconditions

- Axiom Dev Implementation PR A merged to `main`: **done**. PR #12,
  merge commit `3e1938127e5b7f167fb5c29973ca9cea5414203f`, merged
  2026-12-15. Final reviewed head `3119db737972de11779f787239d33af727ef52f1`
  — 312/312 tests passing, 22 native Codex review threads, 0
  unresolved, all required CI checks green on both the final PR head
  and the post-merge `main` commit itself (re-confirmed independently,
  not inferred from the pre-merge state).
- Ledgerkit's own `main` re-confirmed in sync with `origin/main`, no
  uncommitted changes, before branching. **Not yet done** — this is
  PR B's own first step, still unauthorised under this document.

## 2. Pinned-library adoption

- Update `dev-docs/tools/axiom_knowledge/PINNED-REVISION.md` to name
  Implementation PR A's merge commit,
  `3e1938127e5b7f167fb5c29973ca9cea5414203f` (replacing the current
  pin, `1dbb0abfdef567ec9f3d11595d5efcc0b25e9819`). **Re-verify this
  value against axiom-dev's own `main` at PR B's own start time** —
  recorded here as of this document's own reconciliation
  (2026-12-15), not assumed current indefinitely.
- Copy `src/axiom_knowledge/` from that exact commit, verbatim,
  exactly as the existing pin was established — no modification during
  the copy.
- `NOTICE`/`LICENSE` copied verbatim from the same commit's repository
  root, unchanged from the existing convention.
- **No change to the launcher script**
  (`dev-docs/tools/axiom_knowledge/axiom-knowledge`) is anticipated —
  it already self-bootstraps its dedicated venv and resolves relative
  to its own location; the new `check-drift` subcommand is reached
  through the same `python3 -m axiom_knowledge "$@"` invocation the
  launcher already performs. **Verify this assumption against the
  actual merged PR A code before relying on it** — if PR A's CLI
  changes require a different invocation shape, update the launcher
  then, not speculatively now.
- No change to `pyproject.toml` — confirmed by this round's own
  reconciliation that the launcher's dedicated venv keeps
  `axiom_knowledge`'s PyYAML dependency entirely outside Ledgerkit's
  own zero-mandatory-dependency contract (`dependencies = []`).

## 3. Real-register baseline validation

Before adding any new CI wiring, run `check-drift` by hand against
Ledgerkit's real register at its current `main`, with
`--base-ref`/`--candidate-head` both set to the same current `HEAD`
(a trivial, empty-diff comparison; the default `--mode pull-request`
is correct for this check — there is nothing push-specific being
validated here), to confirm:

- Zero duplicate IDs, zero malformed records, zero missing/`"latest"`
  source revisions — consistent with this round's own 49-entry
  inventory (`planning/phase-02-stage-2.3-implementation-plan.md` §5.5).
- Zero dangling `resolved_into`/`resolves`/`related` links.
- **Zero unresolved local references, full stop — corrected after
  native Codex review.** An earlier draft of this bullet expected the
  Stage 2.2-era `unresolved_reference` diagnostic on
  `LK-COMPAT-PARSER-TAG-COMMODITY-001`'s
  `ledgerkit/parser.py (commodity directive handling;
  commodity_comment_target)` entry to still be present and required
  the verifier to merely confirm it hadn't grown to a second case —
  inconsistent with this very round's own §5.5.1 normalisation rule,
  which resolves that **exact** bare-path-plus-parenthetical shape
  (AC29's own fixture mirrors it precisely) now that it exists.
  Combined with §5.3's new unconditional enforcement (any genuinely
  unresolved reference fails `check-drift`), there is no way to
  satisfy "exits `0` below" while also expecting a diagnostic to
  remain — the two requirements as previously drafted directly
  contradicted each other. **Confirm instead that this specific,
  previously-known diagnostic is now resolved** (normalised, not
  merely unflagged), and that zero unresolved references remain
  anywhere in the real register.
- `check-drift` exits `0` on this trivial comparison. **If it does
  not**, stop and escalate before proceeding to CI wiring — a clean
  baseline is this handoff's own precondition, not something PR B is
  meant to establish by trial and error against real CI.

## 4. Consumer CI wiring

Add the `register-drift` job to `.github/workflows/tests.yml`, exactly
as `planning/phase-02-stage-2.3-implementation-plan.md` §8.3 specifies
(merge-base comparison, explicit `ref:` checkout pin, `fetch-depth: 0`,
`--base-ref`/`--candidate-head` flags) — copy the exact YAML from that
section at PR B's own start time, not from memory, since §8.3 may have
been further corrected during PR A's own review cycle. Do not touch
the existing 5-leg Python test matrix.

**`--mode` is required, and differs by trigger (AC47, resolved in PR A
via an explicit CLI flag — not a remaining gap to design around here):**
- The `pull_request`-triggered invocation passes `--mode pull-request`
  (or omits `--mode`; it is the default) with `--base-ref` the PR's
  base branch and `--candidate-head` the PR's head — the merge-base
  comparison §8.3 already specifies.
- A **separate**, `push`-triggered invocation (if Ledgerkit's own CI
  also runs `register-drift` on pushes to `main`, which §8.3 should be
  re-read to confirm at PR B's own start time) passes `--mode push`
  with `--base-ref` the push event's own `before` SHA and
  `--candidate-head` its `after` SHA — this is the one invocation
  `check-drift` will reject closed on a non-fast-forward update
  (a force-push), per AC47. `check-drift` itself cannot tell which
  GitHub event invoked it; the workflow's own job/trigger structure is
  what must pass the correct `--mode`.

## 5. Positive and negative acceptance scenarios

On a **disposable branch**, never real `main`. Kept as three distinct
groups (prompt 015 §3) rather than one flat list, since the
general source-drift lifecycle and the dependency-removal lifecycle
exercise different obligation types and different contract clauses
and should not be demonstrated as a single conflated walkthrough.

### 5a. General integrity scenarios

- Seed a real duplicate ID (copy an existing entry's file, change
  nothing but the filename) → confirm `register-drift` fails.
- Seed a real dangling `resolved_into` (edit one existing entry to
  point at a nonexistent id) → confirm failure.

### 5b. Source-drift acceptance scenarios (ordinary `modified` obligation)

This is the general disposition lifecycle — distinct from 5c below,
which is specifically about the `removed_dependency` obligation and
its field-binding requirement.

- Edit a real source file behind a claim's `implementation`
  obligation, without adding a disposition → confirm `register-drift`
  fails (`modified` obligation, no covering disposition).
- **Add a `knowledge/impact-dispositions/<claim_id>.yaml` sidecar**
  acknowledging that exact modification (real `reviewed_before_blob`/
  `reviewed_after_blob`, `obligation: modified`) → confirm
  `register-drift` now passes on the same comparison it just failed.
- **Then make a further, genuinely unrelated edit to the same file**
  on top of the now-disposed commit → confirm `register-drift` fails
  again (stale disposition: the existing content-bound blob hashes do
  not carry over to a change they were never reviewed against).
- A real, legitimate edit to an unrelated file (e.g. a `README.md`
  typo fix) → confirm `register-drift` passes (no false positive).
- **Squash-merge the disposed, now-passing disposable branch into a
  second disposable branch** standing in for `main` (real
  `git merge --squash`, never real `main` itself) → confirm
  `register-drift` still passes against the squashed commit, with the
  same disposition sidecar unchanged, on real Ledgerkit data, not only
  Axiom Dev's own `SquashRebaseTests` fixtures.

### 5c. Dependency-removal scenarios (`removed_dependency` obligation, field-bound)

- Remove a real claim's `implementation[]` reference to a real
  dependency, in a commit that does not touch the dependency file
  itself → confirm failure (AC46's own two-PR-evasion case,
  demonstrated once on real data, not only Axiom Dev's synthetic
  fixtures).
- **Add a disposition sidecar acknowledging that exact removal** (real
  `reviewed_before_blob`/`reviewed_after_blob`,
  `obligation: removed_dependency`, and — contract clause 12 —
  `field: implementation`) → confirm `register-drift` now passes.
  This is prompt 014's own explicit requirement: a demonstrated
  pass-with-valid-disposition step, not only a fail-without-one step.
- **Then make a further, genuinely unrelated edit to the same
  dependency file** (its content, not the reference) on top of the
  now-disposed commit → confirm `register-drift` fails again. The
  existing disposition's content-bound blob hashes and `field`
  binding do not, and must not, carry over to cover a change they
  were never reviewed against — demonstrated on real data, not only
  Axiom Dev's own synthetic
  `test_blob_binding_rejects_coincidentally_matching_transition`-style
  fixture.
- **Squash-merge the disposed, now-passing disposable branch** as in
  5b → confirm `register-drift` still passes, with the field-bound
  disposition sidecar unchanged, surviving a real squash.

### 5d. CI-trigger-mode scenarios (§4's push/pull-request wiring)

If a `push`-triggered `register-drift` invocation is added (§4,
above): seed a real non-fast-forward update (force-push a rewritten
history on the disposable branch itself, never on `main`) → confirm
`--mode push` rejects it closed (exit `2`), and that an ordinary
fast-forward push on the same disposable branch still evaluates
normally. **Confirm both scenarios actually run through the intended
workflow trigger** (a real `push` event on the disposable branch, not
a manually-invoked CLI call standing in for one) — the demonstration
must exercise the same GitHub-event-to-`--mode` wiring §4 describes,
not merely the underlying primitive in isolation.

Revert every seeded fixture before merging anything from this
disposable branch into real `main` — the branch itself may be deleted
afterward; its only purpose is this demonstration.

## 6. Consumer-side regression tests

Run Ledgerkit's existing 935-test `unittest` suite, unchanged, to
confirm the pin bump and new CI job introduce no regression to
Ledgerkit's own accounting/query behaviour — this PR touches no
Ledgerkit source file outside `dev-docs/tools/axiom_knowledge/` and
`.github/workflows/tests.yml`.

## 7. Documentation updates

- `dev-docs/compat-register/README.md`: add the brief usage note for
  `check-drift` and the `knowledge/impact-dispositions/` sidecar
  convention, per §8.3's own instruction — a short addition, not a new
  standalone document. Include the `obligation` field each
  `acknowledged_paths` entry requires (`modified`/`deleted`/`renamed`/
  `removed_dependency`, defaulting to `modified` if omitted), the
  `renamed_to` field a `renamed` entry additionally requires, and the
  `field` value (`implementation`/`tests`) a `removed_dependency` entry
  additionally requires — a path can carry more than one distinct
  reference relationship at once, so naming which one was actually
  reviewed is required, not optional —
  `contracts/axiom-knowledge-register-integrity.md` clause 12 is the
  authoritative reference; copy its wording rather than re-deriving it.
- Ledgerkit's own `CONTEXT.md`/equivalent session-continuity record,
  if one exists at PR B's own time: note the pin bump and new CI job.

## 8. Independent verification

Repeat Stage 2.2's own discipline, not a new standard: a
separately-dispatched, fresh-context review re-verifies §3's real
baseline (above) and §5's acceptance scenarios directly against the
merged PR B diff, not against the implementing session's own account
— the same "re-ran all acceptance criteria hands-on in a fresh clone"
practice Ledgerkit's own Stage 2.2 retro already recorded. Disclose the
actual isolation level achieved, per `docs/agent-isolation.md`'s
taxonomy, honestly.

## 9. Proposed required-merge-check configuration (not performed here)

Once PR B has merged and `register-drift` has run successfully on
real `main` at least once, the **proposed** owner action (not
performed under this or any prior authorisation) is: configure a
GitHub ruleset or branch-protection rule on Ledgerkit's `main`
requiring the `register-drift` check by its exact name, mirroring
Axiom Dev's own existing ruleset (`27827763`, confirmed active,
`docs/ci-enforcement-setup.md`). This is Finding D's "merge
enforcement" level (4), distinct from "pipeline enforcement" (3, which
PR B itself demonstrates) — named here as the next owner decision, not
assumed or performed.

Separately, per `planning/phase-02-stage-2.3-implementation-plan.md`
§12's own resolved point 4: a required-reviewer count or CODEOWNERS
rule on Ledgerkit's `main` is the actual mitigation for the
self-certified-disposition limitation §7.3 discloses — a mechanical
content-match check on a disposition sidecar is not a substitute for a
human merge-review requirement that does not currently exist on
Ledgerkit (confirmed, §1 of the implementation plan). This is also a
proposed owner action, not performed here.

## 10. Required owner approvals

1. Approval to begin PR B at all, once PR A has actually merged.
2. Approval to merge PR B itself, after its own independent review and
   CI are clean — a separate decision from (1), per this project's
   existing convention that authorising a stage's BUILD is not the
   same as approving any specific PR's merge.
3. The two proposed GitHub configuration actions in §9, each a
   separate, later decision, contingent on PR B having already
   demonstrated the mechanism works on real `main`.

Next: [Stage 2.3 implementation plan](phase-02-stage-2.3-implementation-plan.md);
[active roadmap](ROADMAP.md).
