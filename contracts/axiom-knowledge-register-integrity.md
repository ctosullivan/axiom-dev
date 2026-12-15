# Contract: axiom_knowledge register integrity and drift

Status: **Accepted, written alongside Implementation PR A.** The
authoritative pre-implementation specification for everything this
contract describes is
`planning/phase-02-stage-2.3-implementation-plan.md` §5 (identity/
reference integrity), §6 (`related()`/`impacted()`), §7 (source-drift
enforcement), §8 (CI integration) — reviewed across approximately nine
corrective rounds before BUILD was authorised. This contract
formalises what that plan specifies as the governed artefact
`AGENTS.md` §7 names ("Required behaviour" → `contracts/`), restated
here in contract form rather than duplicated prose; where this
document and the plan disagree, the plan's own review history is the
record of what changed and why, and this contract should be corrected
to match it, not the reverse.

## Scope

Covers `src/axiom_knowledge/integrity.py` (whole-register mechanical
checks), the `related()`/`impacted()` additions to
`src/axiom_knowledge/api.py`, and `src/axiom_knowledge/drift.py` plus
the `check-drift` CLI subcommand it backs. Does not cover `get()`/
`find()`/`task-start`/`task-accepted` (Stage 2.2's own, unchanged
contract) or the protected-oracle architecture (Stage 2.4a, not yet
implemented).

## Contract

### A — Whole-register integrity checks (`integrity.py`)

Each function takes a `RegisterIndex` (and, for the last one, a repo
root and a revision) and returns a list of plain-dict findings; none
raises for a violation, and none infers semantic correctness or
promotes `derived.status`.

1. **`check_malformed_records`** exposes `RegisterIndex.malformed_by_stem`
   as a named check — a file that fails to parse at all is reported
   even when no other claim in the register is affected by anything.
2. **`check_duplicate_ids`** exposes `RegisterIndex.duplicate_ids` as a
   named check.
3. **`check_source_revisions`** requires `upstream.compatibility_target`
   present and not the literal string `"latest"`, for every record
   whose `kind` is not `unsupported` or `unexplained_mismatch` (both
   legitimately may have nothing yet to pin). **Also requires
   `upstream.project` present and a non-empty string, for *every*
   record regardless of `kind`** — the `unsupported`/
   `unexplained_mismatch` exemption above is specific to
   `compatibility_target` (a pin a not-yet-built claim legitimately
   lacks) and is never extended to `project` (which upstream a claim
   is about, definitional independent of whether it has been built
   yet). The first version of this fix placed the `project` check
   inside that same kind-based exemption, reopening the identical
   silent-zero-findings gap for that one kind subset — found by
   independent review of this PR's own prompt-014 corrective commit,
   with a real `kind: unsupported` + `project: 42` + genuine
   `compatibility_target` bump counterexample.

   A malformed `project` value does not crash anything
   downstream on its own (`load_register` already rejects a
   non-mapping `upstream` block entirely), but `detect_upstream_changes`
   (drift.py, rule 11) round-trips `project` through string
   interpolation for its own findings' `path` field while
   `run_check_drift`'s per-claim matching compares the native,
   un-interpolated value — a non-string `project` silently mismatches
   the two, and the one claim an observed transition was actually
   about is skipped from its own group with **no finding raised
   anywhere at all**. Reproduced as a real counterexample: a genuine,
   undisposed `compatibility_target` bump under `upstream.project: 42`
   produced zero findings before this fix. `detect_upstream_changes`
   itself now also requires `project` to be a string before admitting
   a transition to its result set at all, so the malformed value is
   reported exactly once, here, rather than silently excluded from
   both the obligation check and any diagnostic.
4. **`check_dangling_relationships`** scans `resolved_into`/`resolves`
   in both directions (a target that doesn't exist, or that exists but
   whose own reciprocal field doesn't name the claim back, is a
   finding either way) and scans every `related:` entry for existence
   only — `related` is an explicit, one-directional annotation, never
   required to be reciprocal. **A non-string `resolved_into`/`resolves`
   value** (valid YAML such as `resolved_into: [B]` or a mapping) **is
   itself a finding**, checked before the value is ever used as a
   dict key — found by native Codex review of this PR's own
   prompt-013 corrective round (commit `7bdc6a2`): the unguarded
   version hashed an unhashable list/mapping and raised an uncaught
   `TypeError` instead of reporting it, the same class of gap check
   A.5 (`check_unresolved_references`) already guards against for
   `implementation[]`/`tests[]`.
5. **`check_unresolved_references`** is unconditional, independent of
   whether any claim is otherwise impacted by a given change set. For
   every `implementation[]`/`tests[]` entry and every Ledgerkit-local
   `evidence[].ref` (a leading token starting `ledgerkit/` or
   `tests/`; anything else is external/narrative and never checked):
   resolve a path via the structured `<path><sep><qualifier>` shape
   first, falling back to the leading-token-before-whitespace-or-`(`
   normalisation only when the structured shape is absent; an entry
   resolving to no path at all is itself a finding. A resolved path is
   then checked for existence **as a file** at `consumer_revision`
   (via `git cat-file -t`, requiring the result to be `blob` —
   finding, prompt 014, not `git cat-file -e`, which only answers
   "does any object exist," true for a directory's own tree object
   too), except an `evidence[]` entry with an explicit `pinned_at`,
   which is checked against that revision instead. A bare-path
   reference naming a directory (SS5.5.1's leading-token fallback,
   §5.5.1's own text requires the token to name an existing *file*)
   previously passed the `-e` form of this check — but `impacted()`'s
   path-change matching and the drift gate's obligation diff both
   compare the extracted path against individual file paths from a
   Git diff, never a directory, so a change to any file inside that
   directory produced zero findings anywhere, for as long as the
   reference kept naming the directory itself. Found by native Codex
   review of this PR's own prompt-014 corrective commit, with a real
   `implementation: [pkg]` fixture confirming the bypass. **A
   non-string `implementation[]`/`tests[]` entry** (valid YAML such as
   `implementation: [{}]`) **is itself a finding**, checked before any
   attempt to use the entry as a hashable set member — found by native
   Codex review of PR #12, commit `38d6ccc`: the unguarded version
   raised an uncaught `TypeError` on a dict/list entry instead of
   reporting it, crashing the whole gate rather than collecting this
   one diagnostic among the rest. **A non-*list* `implementation[]`/
   `tests[]` field itself** (valid YAML such as `implementation: 42`)
   **is also its own finding**, checked before the field is ever
   iterated — found by native Codex review of this PR's own
   prompt-013 corrective round (commit `fa0e719`): `42 or []`
   evaluates to `42` (truthy), so the unguarded loop raised an
   uncaught `TypeError` on the enclosing field itself, not only on a
   malformed entry inside a genuinely-a-list field. **A non-*list*
   `related:` field itself** (valid YAML such as `related: 42`) **is
   also its own finding** (same class, prompt 014, rule 4 above),
   checked before the field is ever iterated. **A non-*list*
   `evidence:` field itself** (valid YAML such as `evidence: 42`) **is
   also its own finding**, checked the same way `implementation`/
   `tests` already were — found by native Codex review of this PR's
   own final head, commit `9555117` (prompt 015): unlike
   `implementation`/`tests`, nothing validated the enclosing
   `evidence` field itself, so a malformed `evidence: 42` was silently
   accepted with no finding anywhere, since `extract_dependency_paths`
   (below) never raises for any input shape by design and this check
   is where that enclosing-field validation belongs.

All five checks reuse `native_adapter.extract_dependency_paths` for
path extraction — the same function `impacted()` and the drift gate's
own obligation diff use — by design, so a reference resolves
identically everywhere it is examined; a second, divergent extraction
anywhere in this system is a defect in itself; even if it happened to
be "more correct" in isolation, it is a contract violation of this
rule. **`extract_dependency_paths` itself never raises for any input
shape** — a non-list `implementation[]`/`tests[]`/`evidence[]` field
(the same `implementation: 42` shape as above) is treated as yielding
no extractable dependency from that field, the same way a field that
resolves to no path at all is handled; reporting a malformed enclosing
field as its own finding is check A.5's own responsibility, not this
shared extraction's (found by the same prompt-013 review round,
commit `fa0e719`, with a real fixture that previously crashed this
function directly). **This responsibility was not actually discharged
for `evidence:` until prompt 015** — `implementation`/`tests` were
validated from the start, but the enclosing `evidence` field itself
had no analogous check, so a malformed `evidence: 42` was silently
accepted rather than crashing or being reported; closed by the same
check, same pattern, same commit referenced above.

**The extracted path is canonicalized (`posixpath.normpath`) before
being returned, for every entry shape** (finding, prompt 014): a
repository-relative spelling such as `./pkg/mod.py:func` previously
extracted literally, preserving the leading `./`. The unconditional
existence check (A.5) resolves `./`-prefixed Git tree paths fine, so
that reference was never reported as unresolved — but `impacted()`'s
own path-change matching (rule 7, below) and the drift gate's
obligation diff both compare the extracted path literally against
`_diff_name_status`'s Git-reported path, which never carries a `./`
prefix. The two silently never matched: a real, undisposed
modification to the referenced file produced zero findings anywhere,
for as long as the reference kept its original `./`-prefixed
spelling. Found by native Codex review of this PR's own prompt-014
corrective commit, with a real fixture confirming the bypass.
Canonicalization is applied once, at this single shared extraction
point (`_resolve_one`), never separately patched into each caller —
`pathlib.Path.resolve()` is never used here, since that would touch
the real filesystem rather than purely textually normalise a string.

### B — `related()`/`impacted()` (`api.py`)

Per `planning/phase-02-knowledge-api-design.md` §3f/§4, implemented
without redesign:

6. **`related(repo_root, claim_id, task_id=None)`** follows only
   explicit `related`/`resolved_into`/`resolves` links on the record
   itself — no transitive closure. Raises the same errors `get()`
   raises for `claim_id` itself. A linked id that no longer exists is
   returned as `{"id": ..., "dangling": true}`, never silently
   dropped; an existing linked claim is returned as its own
   `get()`-shaped result plus `"dangling": false`.
7. **`impacted(repo_root, changes, task_id=None)`** takes Git-derived
   change records (`base`, `head`, `path`, `change_type`, optional
   `old_path`); never recomputes change detection itself. Raises
   `InvalidChangeSpecError` for a change record missing `base`/`head`,
   or `change_type: renamed` missing `old_path`. For every other
   record: `added` never produces a finding; `deleted`/`renamed`/
   `modified` flag every claim whose extracted dependency path matches
   (`old_path` for a rename, `path` otherwise), naming the matched
   `{field, value}` and a reason — never a status change, a worklist
   only. A `path` of the form `upstream:<project>` with
   `change_type: modified` applies a two-case rule: a claim still
   pinned to `base` is always flagged ("not yet re-pinned"); a claim
   already pinned to `head` is flagged only if a scope manifest exists
   and its own `source_pin` is not `head` (a re-pinned claim with no
   manifest, or a current one, is this rule's one genuinely unflagged
   case — see contract section C for why `check-drift` does not rely
   on this exemption for its own, stricter purpose).

### C — The `check-drift` gate (`drift.py`, CLI subcommand)

8. **Revision resolution, mode-dependent (`--mode`, finding A,
   prompt 013).** `resolve_revisions`/`run_check_drift` take an
   explicit `mode`, `"pull-request"` (default) or `"push"`:
   - `"pull-request"`: resolves `base_ref`/`candidate_head` (failing
     closed if either doesn't resolve) and returns their **merge-base**
     — every subsequent diff and snapshot compares against the
     merge-base, never the literal `base_ref`, so a base branch that
     has advanced past the fork point is excluded from the candidate's
     own change set (AC37).
   - `"push"`: `base_ref`/`candidate_head` are the actual recorded
     before/after revisions of a real push event. The update is
     rejected closed (`RevisionError`, exit `2`) unless `base_ref` is
     an actual Git ancestor of `candidate_head` (`_is_ancestor`,
     AC47); when it is, `base_ref` itself is the comparison base (no
     separate merge-base call is needed, since the merge-base of an
     ancestor and its own descendant is the ancestor itself).

   The CLI's `--base-ref`/`--candidate-head` pair cannot otherwise
   distinguish which invariant applies — AC37 requires the ancestor
   relationship to NOT be enforced for an ordinary PR, AC47 requires
   it to be enforced for a push; `--mode` is the explicit signal that
   resolves this. A CI workflow is responsible for passing `--mode
   push` only from its own `push`-triggered job and `--mode
   pull-request` (or omitting it) from its `pull_request`-triggered
   job — `check-drift` itself has no way to know which GitHub event
   invoked it.
9. **Change records** are built from
   `git diff --name-status -M -z <merge_base> <candidate_head>`, parsing
   the NUL-delimited, unquoted output rather than Git's default
   tab-separated display format — found necessary by native Codex
   review of PR #12, commit `38d6ccc`: Git's default pathname quoting
   (`core.quotePath`, on by default) escapes a non-ASCII, tab- or
   backslash-containing path into a different string than the one
   actually on disk, so a change record built from the quoted display
   form would never match the register's own real dependency path,
   silently letting a real change through with no finding at all.
10. **Historical register snapshots** at `merge_base` and
    `candidate_head` are read via revision-aware `git show`/`git
    ls-tree -z` (`load_register_index_at_revision`), never the working
    tree — for every one of checks A.1–A.5 and the obligation diff
    (rule 13). **The `-z` is load-bearing**: `git ls-tree --name-only`'s
    default output applies the same pathname quoting
    (`core.quotePath`) as `git diff`'s default output (rule 9's own
    fix) — a non-ASCII register filename (`café.yaml`) is emitted
    quoted, never matching the `.yaml` suffix filter, silently
    dropping that file from every scan `_ls_register_files` backs,
    including disposition discovery (it also lists
    `knowledge/impact-dispositions/`). Found by native Codex review of
    this PR's own prompt-013 corrective round (commit `0668b65`), with
    a real `café.yaml` fixture whose own invalid
    `compatibility_target: latest` went entirely unreported. **Found
    inaccurate by this PR's own independent review
    before this clause was corrected**: an earlier version read the
    working tree directly for `candidate_head`'s own side of these
    checks, which a direct repro showed could misattribute a finding
    in both directions (a healthy named revision blamed for a later
    broken working tree, and vice versa). **Disposition sidecars under
    `knowledge/impact-dispositions/` are read the same way**
    (`_load_dispositions_at_revision`, against `candidate_head`), never
    `Path.read_text()` — finding C, prompt 013: a filesystem read is
    blind to whether a sidecar is actually committed, and also blind to
    `.gitignore`, so an uncommitted or ignored sidecar was previously
    still trusted. Reading it the same revision-aware way removes it as
    a working-tree dependency entirely, rather than adding another case
    to rule 15's dirty guard — an uncommitted sidecar is now simply
    absent from the gate's view, exactly as if it did not exist.
    `api.impacted()` itself has no revision-aware form (its own public
    signature reads the working tree by construction, and is not
    duplicated here to give it one) — its two remaining working-tree
    reads (the register, and `knowledge/scope-manifests/`) are what
    rule 15 below still guards. **The register's own location is
    resolved independently at each revision, for BOTH `merge_base` and
    `candidate_head`** (`resolve_register_relative_at_revision`,
    reading `knowledge/README.md`'s `register:` directive via `git
    show` at that specific revision), never assumed to be the same
    path at `merge_base` as at `candidate_head`, and **never resolved
    via `discover_register_root`'s working-tree read for either
    side**. Two distinct findings drove this:
    - Found necessary by native Codex review of PR #12, commit
      `625054b`: reusing `candidate_head`'s own register location for
      the `merge_base` snapshot silently returned an empty base
      register whenever a candidate also relocated the register,
      making a genuinely removed claim invisible to rule 13's
      obligation diff entirely (the historical lookup pointed at the
      wrong directory and simply found nothing there).
    - Found by native Codex review of this PR's own prompt-013
      corrective round (commit `7bdc6a2`): resolving `candidate_head`'s
      own side from the working tree at all meant an **uncommitted**
      edit to `knowledge/README.md` (redirecting `register:` to a
      different, clean, tracked directory) silently made this
      function read the wrong, empty directory for `candidate_head`
      itself, hiding a genuine finding in the real register entirely —
      with the dirty guard (rule 15), at the time scoped only to the
      *selected* register directory, never even looking at the real
      one, nor at the marker file itself. Resolving `candidate_head`'s
      side the same revision-aware way as `merge_base`'s removes the
      working tree from this decision entirely, and rule 15's own
      scope now additionally includes the marker file itself as a
      second, independent safeguard.
    - Found by native Codex review of this PR's own prompt-013
      corrective round (commit `fa0e719`): the directive **value** is
      now normalised (`posixpath.normpath`) before being used as a
      Git tree path. `discover_register_root`'s working-tree
      counterpart implicitly normalises via `Path.resolve()`, but a
      revision-aware `git ls-tree`/`git show` tree path does not
      perform the same `..`/`.` collapsing — a textually-unnormalised
      but semantically equivalent directive
      (`register: dev-docs/../dev-docs/compat-register`) failed to
      resolve at all under the old, unnormalised lookup, and
      `_ls_register_files` returns `[]` identically for "this path
      does not resolve" and "this directory exists and is genuinely
      empty," silently hiding every claim in the real register. A
      normalised value that would escape the repository root (`..`,
      or starting with `../`) falls back to the generic default
      location, the same as an empty directive.
    - Found by native Codex review of this PR's own prompt-014
      corrective commit: the resolved path must name an actual Git
      tree at the revision in question, **if it exists at all** — a
      path that exists but is a blob (a symlink, e.g.
      `register-link -> dev-docs/compat-register`) is now rejected
      closed (`RevisionError`), never silently treated as an empty
      register. `git ls-tree <rev>:<path>` only ever operates on a
      tree-ish; given a symlink's own blob it fails
      (`fatal: not a tree object`), and `_ls_register_files` had
      treated that failure identically to "this directory does not
      exist at this revision" — a real, by-design empty-register case
      (e.g. an early historical revision before the register existed
      at all) that remains unchanged and still correctly yields an
      empty register, never rejected. Only an *existing*-but-wrong-type
      path is rejected, checked via `git cat-file -t <rev>:<path>`
      immediately after normalisation. Reproduced live: a real,
      tracked symlinked register directive silently produced zero
      findings for a claim with an invalid `compatibility_target:
      latest` before this fix.
    - Found by native Codex review of this PR's own final head,
      commit `9fb57cc` (prompt 015): the **discovery marker itself**
      (`knowledge/README.md`, distinct from the `register:` directive
      *target* above) must also not be a symlink at the revision in
      question, checked via `git ls-tree <rev> -- <path>`'s own mode
      field (`120000` is Git's symlink mode; a symlink and a regular
      file are both plain blobs, so this is a different check from
      the blob/tree object-type check above). Rejected closed
      (`RevisionError`) before the marker's blob content is ever
      read, never silently parsed: `git show <rev>:<path>` on a
      symlinked marker returns the link's *target text*
      (e.g. `../marker.md`), not the file it points to, since a
      revision-aware read never follows filesystem symlinks the way
      `discover_register_root`'s working-tree counterpart does. The
      target text contains no `register:` line, so the unguarded
      version silently fell back to the generic default location
      while `api.impacted()` followed the symlink and used the real
      marker's own directive — the two disagreeing about which
      register is authoritative for the same revision. Reproduced
      live: a real, tracked `knowledge/README.md -> ../marker.md`
      symlink produced zero integrity findings for a claim with an
      invalid `compatibility_target: latest` before this fix.
11. Calls, unconditionally and independently of one another's result:
    checks A.1–A.5 above (against `candidate_head`); `api.impacted()`
    (against the built change records); a **direct**
    `compatibility_target` diff across the two snapshots
    (`detect_upstream_changes`), feeding every claim actually party to
    an observed transition — both the "not yet re-pinned" and the
    "already re-pinned" case, **regardless of scope-manifest state** —
    into its own obligation check; and the base-vs-head obligation
    diff (rule 13 below). **`detect_upstream_changes` only ever
    collects a transition between two string `compatibility_target`
    values** — a non-string value (a YAML mapping or list, which
    check A.3 already reports as its own `source_revision` finding) is
    excluded before it ever reaches the transitions `set`, since
    inserting a tuple containing an unhashable value raised an
    uncaught `TypeError`, crashing the whole gate instead of leaving
    this one unresolvable transition to check A.3 alone. Found by
    native Codex review of this PR's own prompt-013 corrective round
    (commit `0668b65`), with a real fixture changing an existing
    claim's `compatibility_target` from a string to a mapping.

    **Rule 11's `compatibility_target` check is deliberately stricter
    than, and not routed through, `impacted()`'s own two-case rule**:
    `impacted()`'s exemption for an already-re-pinned claim with no
    manifest (section B, rule 7) is correct for a general API caller,
    but would let exactly the AC26(b) shape — a claim bumped in the
    same change set with no independent review at all — pass this
    gate unreviewed. Every claim actually touched by an observed
    transition requires a matching disposition here, full stop.

    **A claim is "party to" a given transition only if its own
    `merge_base`-side value equals that transition's own `from` value**
    — matching by a claim's *current* value alone, against a
    project-wide set of distinct transitions, would cross-attribute
    one claim's already-completed transition to a *different* claim's
    unrelated transition for the same project whenever the first
    claim's post-bump value happens to equal the second transition's
    starting value (e.g. claim A: `1.52.3`→`1.52.4`; claim B, same
    project: `1.52.4`→`1.52.5` — A's own post-bump value, `1.52.4`,
    coincidentally equals B's transition's `from`). Found by native
    Codex review of PR #12, commit `625054b`, with exactly this
    two-claim fixture; each claim's own disposition then correctly
    covers only the transition it actually underwent.

    **Transitions are grouped by `(project, base_target)` before
    evaluation, not iterated per individual transition record**
    (finding E, prompt 013): when the same base value diverges to more
    than one distinct head value across different claims (claim A:
    `1.0`→`2.0`, claim B: `1.0`→`3.0`), a third claim still sitting at
    that shared base value (claim C: unchanged at `1.0`) cannot be told
    which of the two divergent targets it is supposedly "not yet
    re-pinned" to. Iterating per-transition record previously raised
    two separate, contradictory `upstream_bump` findings against that
    one unmoved claim (once per divergent transition) — an impossible
    disposition requirement, since no single re-pin satisfies both. A
    claim whose own current value is itself one of the observed
    divergent heads (A, B) is never ambiguous about its own transition
    — only the project-wide notion of "the" target is — so it is still
    resolved individually, exactly as before. An unmoved claim caught
    in a genuinely divergent group instead receives exactly one
    `upstream_transition_conflict` finding, naming every observed
    target, **unless** a disposition's `acknowledged_upstream_transition`
    is bound to one specific `(base_target, head)` pair among the
    observed divergent heads — the conflict is an ordinary
    dispositionable obligation, not a permanent fail state, for a
    reviewer who has actually resolved which target applies.

    **A claim's own project match uses the same head-or-base fallback
    `detect_upstream_changes` itself uses to name a transition's group
    (`head.project or base.project`), never head's `project` field
    alone.** Found by independent review of this PR's own prompt-013
    corrective round, with a real single-claim repro (no divergence
    involved): a transition recorded under a project name resolved via
    that fallback — because `upstream.project` can itself be dropped
    from a claim's `upstream` block alongside a legitimate
    `compatibility_target` bump in the same commit — was silently never
    matched back to the one claim it was actually about, since the
    per-claim matching checked only that claim's own head-side
    `project` field. The claim was skipped from the very group its own
    transition created: a silent pass with no finding at all,
    contradicting this same rule's "full stop" requirement above.

12. **Disposition/waiver cross-referencing**, against
    `knowledge/impact-dispositions/<claim_id>.yaml`:
    - A disposition's `acknowledged_paths` entry covers a specific
      `(claim_id, path)` finding only if (a) its recorded
      `reviewed_before_blob`/`reviewed_after_blob` match the path's
      **actual Git blob hashes** (`git rev-parse <rev>:<path>`) at
      `merge_base`/`candidate_head` — content-bound, not commit-SHA
      bound, so a squash-merge or rebase that preserves content does
      not invalidate a disposition filed before the integration, and a
      further real content change after filing does invalidate it —
      **and (b) its `obligation` field names the specific obligation
      type the finding actually is** (finding B, prompt 013):
      `"modified"` (the default when the field is absent, preserving
      every disposition written before this field existed),
      `"deleted"`, `"renamed"` or `"removed_dependency"`. Without (b),
      a disposition genuinely reviewing an ordinary content
      *modification* of a path could, purely by blob-hash coincidence
      — most directly, a path whose content is unchanged between
      `merge_base` and `candidate_head`, exactly AC42/AC46's own
      "reference removed, dependency's content untouched" shape — also
      silently clear a *dependency removal* finding on that same path
      that no reviewer ever actually assessed as a removal. An
      old-style entry with no `obligation` field defaults to
      `"modified"` and can therefore only ever cover an ordinary
      modification, never silently cover a deletion, rename or
      dependency removal it predates and was never reviewed against.
      For `obligation: "renamed"`, the entry must also carry
      `renamed_to` (the rename's actual destination path); coverage
      additionally requires `renamed_to` to equal the real observed
      destination, and the "after" blob is read from that destination,
      not from `path` (the old name, which no longer exists at
      `candidate_head`) — otherwise a rename's own obligation reduces
      to exactly a plain deletion's "old path now absent" shape, with
      no way to assert what it was actually renamed *to*.
    - **For `obligation: "removed_dependency"`, the entry must also
      carry `field`** (the specific reference field —
      `"implementation"` or `"tests"` — that `obligation_diff`'s own
      `(claim_id, field, path)` pairing names), and coverage
      additionally requires that `field` to equal the finding's own
      `field` exactly (finding, prompt 014). A single path can be
      named by more than one of a claim's reference fields at once —
      e.g. both `implementation` and `tests` naming the same file as
      two distinct, separately removable relationships — and a
      disposition entry naming only `path`, never which field's
      relationship it actually reviewed, would otherwise clear every
      such pair on that path by blob-hash coincidence alone, including
      one a reviewer never looked at. Reproduced as a real
      two-field-same-path counterexample before this fix existed: one
      disposition entry with no `field` silently cleared both an
      `implementation` removal and a separate, unreviewed `tests`
      removal. An entry missing `field`, or whose `field` is not a
      non-empty string, is itself a `malformed_disposition` finding
      when its `obligation` is `removed_dependency`.
    - **`reviewed_before_blob`/`reviewed_after_blob` must each be a
      non-empty string** (finding, prompt 014) — present-but-wrong-typed
      (e.g. `reviewed_before_blob: 12345`) previously passed this check
      unreported, since `_disposition_covers_path`'s later equality
      test against the real string blob hash would simply never match;
      that silently masked a genuinely malformed sidecar as an ordinary
      "not yet reviewed" case rather than reporting the data-entry
      defect itself. The literal string `"absent"` (never Python
      `None`) remains the correct sentinel for a path that does not
      exist on one side of the comparison.
    - `acknowledged_upstream_transition: {from, to}` covers an
      upstream-bump finding only if both values match the transition
      the gate's own diff actually observed for that claim — a
      disposition for one transition never covers a different,
      later, or reversed one, even if it coincidentally ends at the
      same value. **Both `from` and `to` must be present and
      non-empty strings** (finding, prompt 014) — an incomplete
      structure (e.g. `{from: "1.0"}` with no `to`) previously passed
      this check unreported, for the same reason: the equality test
      against `None` would simply never match, masking the structural
      defect as an ordinary "doesn't cover this transition" case.
    - A disposition missing `reviewed_by`/`reviewed_date`/`claim_id`,
      **or whose `disposition` field is anything other than
      `acknowledged`/`waived`** (missing, `rejected`, or any other
      value), **or that is `waived` with no `waiver_scope`**, is itself
      a `malformed_disposition` finding and **cannot clear any finding
      regardless of whether its blob hashes match** — found necessary
      by native Codex review of PR #12 (commit `5bdfc89`): a sidecar
      with `disposition: rejected`, or no `disposition` field at all,
      previously passed the blob-hash check and silently cleared the
      obligation it should have left open.
    - **A sidecar that fails to load at all** (invalid YAML, not a
      mapping, or missing/non-string `claim_id`) is itself a
      `malformed_disposition` finding, named by file path — also found
      by the same review round: these cases were previously discarded
      silently before ever reaching the per-claim check above, which
      can only report a disposition it has a `claim_id` key for.
    - `disposition: waived` is treated as covering the finding
      identically to `acknowledged`, and the JSON report's
      `applied_waivers` list names every finding a waiver actually
      cleared, with its `waiver_scope` — a waiver is visible, never
      indistinguishable from an ordinary pass with nothing to report
      (also a Codex finding on the same commit: the first version
      discarded a cleared finding with no trace of the waiver
      anywhere in the report).
13. **The base-vs-head obligation diff** (`obligation_diff` +
    `check_identity_changes`), independent of whether `path` itself
    appears in the change set at all:
    - A `(claim_id, field, path)` dependency pair present at
      `merge_base` but absent at `candidate_head` is a
      `removed_dependency` finding, unconditionally — whether or not
      the dependency's own content also changed in this window (this
      closes the two-PR evasion: removing a reference in one PR with
      its target untouched, then editing the target freely in a later
      PR that never sees both halves together).
    - A claim present at `merge_base` but entirely absent at
      `candidate_head` is a `removed_claim` finding — distinct from,
      and composing with, a correct retirement.
    - A claim present at `candidate_head` with `resolved_into` set is
      a legitimate retirement, exempt from the `removed_dependency`
      check entirely (regardless of whether its own dependency list
      also happens to be unchanged or cleared) — exempt because its
      obligation is the retirement itself, not because nothing
      happened.
    - A claim's own `id:` field changing between the two revisions for
      what Git reports as the same path (no rename detected) is an
      `identity_changed` finding — a condition the ordinary duplicate-
      ID scan (A.2) cannot see, since nothing is actually duplicated.
      **Scoped to a direct child of the register directory only** (not
      a prefix match against the whole register path) — a file in a
      nested `examples/` subdirectory, which neither register loader
      in this contract ever descends into, must not be reported as
      `identity_changed` merely for happening to live under the same
      top-level path (found by native Codex review of PR #12, commit
      `4bf81dc`, with a real fixture).
14. **Exit codes** (this subcommand's own convention, distinct from
    `get`/`find`'s 0/1/2): `0` — ran to completion, no finding at all.
    `1` — ran to completion, at least one integrity or obligation
    finding; the JSON report on stdout names every one. `2` — could
    not run to completion (an unresolvable revision, a malformed
    change spec, or any other discovery/register failure) — distinct
    from `1` so a human reading CI output can tell "a real violation"
    from "the tool itself failed."
15. **Working-tree precondition, explicitly guarded, scoped to what can
    actually still be affected.** Before calling `api.impacted()` (its
    two remaining working-tree reads: the register, and
    `knowledge/scope-manifests/` — rule 10's own note), `run_check_drift`
    verifies the repository's actual checked-out `HEAD` equals the
    resolved `candidate_head`; a mismatch fails closed (exit `2`)
    naming both values, rather than silently evaluating `impacted()`
    against whatever happens to be checked out. CI wiring (§8.3's own
    workflow snippet) satisfies this by pinning `actions/checkout@v4`'s
    `ref:` explicitly — this rule makes that precondition an enforced
    invariant of the tool itself, not only an assumption about how CI
    happens to be configured. **`HEAD` matching alone is not
    sufficient** (found by native Codex review of PR #12, commit
    `4bf81dc`): `run_check_drift` additionally verifies there is no
    staged, unstaged, untracked **or ignored** change under the
    register directory or `knowledge/scope-manifests/` specifically
    (`git status --porcelain --ignored --`, scoped to those two
    pathspecs), failing closed identically on a mismatch. The
    `--ignored` scoping is finding C, prompt 013: `git status
    --porcelain`'s own default silently excludes a path this
    repository's `.gitignore` happens to match, so a scope manifest or
    register file an ordinary `.gitignore` pattern excludes was
    otherwise invisible to this guard while still fully visible to
    `api.impacted()`'s direct filesystem read — scoped to these two
    directories specifically (rather than scanning the whole working
    tree) so an ordinary, unrelated ignored build artifact elsewhere in
    the repository (`__pycache__/`, `.pytest_cache/`) does not make
    this guard spuriously fail closed. **The discovery marker itself
    (`discovery.MARKER_RELATIVE_PATH`, `knowledge/README.md`) is a
    third scoped pathspec**, added after native Codex review of this
    PR's own prompt-013 corrective round (commit `7bdc6a2`): although
    rule 10 now resolves `candidate_head`'s own register location
    without reading the marker from the working tree at all,
    `api.impacted()`'s own internal register discovery still does —
    an uncommitted edit to the marker is caught here as a second,
    independent safeguard, regardless of where it happens to redirect
    to. Disposition sidecars are **not** in scope here — rule 10 made
    them fully revision-aware, so an uncommitted or ignored sidecar is
    simply absent from the gate's view, never something this guard
    needs to catch. The one remaining deliberate exclusion is
    `events.EVENTS_RELATIVE_PATH` (`.axiom-local/events.jsonl`), the
    by-design local event-log side effect every prior
    `get`/`find`/`impacted` call writes — treating it as "dirty" would
    make every `check-drift` call after the first one in a given
    checkout spuriously fail closed.
16. **Disposition schema integrity** (finding D, prompt 013), each its
    own named finding, never a silent `continue`, overwrite, or
    uncaught exception:
    - **Enclosing field type.** `acknowledged_paths` must itself be a
      list if present at all (e.g. `acknowledged_paths: 42` is
      malformed, not silently truthy-and-then-uniterable — `42 or []`
      evaluates to `42`, so iterating it directly raised an uncaught
      `TypeError` rather than being reported).
    - **Nested entry shape.** Each `acknowledged_paths` entry must be a
      mapping with a string `path`, both blob-hash keys present, an
      `obligation` in the valid set (rule 12), and `renamed_to` present
      whenever `obligation: "renamed"`. `acknowledged_upstream_transition`
      (if present) must be a mapping. A bare-string entry (e.g.
      `acknowledged_paths: [pkg/mod.py]` instead of a list of mappings)
      previously either passed silently or raised an uncaught
      `AttributeError` the moment a real finding needed checking
      against it.
    - **Duplicate disposition identity**, checked by `claim_id` alone,
      independent of filename: two sidecars with different filenames
      both declaring the same `claim_id` are both rejected as a
      `duplicate_disposition` finding — picking either one silently
      discards the other's own review, the same class of ambiguity
      `native_adapter.load_register`'s own `duplicate_ids` check
      already refuses to resolve by fiat for the register itself.
      Checked **before** the filename/claim-ID match below, since
      checking that first would itself always flag at least one member
      of a duplicate pair (at most one filename can equal a shared
      claim_id), masking the duplicate finding entirely.
    - **Filename/claim-ID mismatch**, checked only once a `claim_id`
      has exactly one remaining candidate sidecar: a sidecar named
      `<X>.yaml` whose own `claim_id` field names a *different* claim
      is rejected as a `malformed_disposition` finding — otherwise a
      reviewer's sidecar silently binds to whatever claim_id the
      content happens to name, not the claim its filename implies.
    - A sidecar that fails to load at all (invalid YAML, not a
      mapping, or missing/non-string `claim_id`) is reported the same
      way, by path.

## Non-goals / disclosed limitations

- **Push-vs-pull-request non-fast-forward rejection** (AC47) is wired
  in as `--mode push` (rule 8, finding A, prompt 013) — resolved, not
  a remaining limitation. A CI workflow must still pass the correct
  `--mode` from the correct triggering job itself; `check-drift` has
  no way to detect which GitHub event invoked it.
- **Historical ID-reuse detection across disconnected revisions** —
  comprehensive full-history traversal, as opposed to the
  within-one-comparison identity check (rule 13's last bullet) —
  remains explicitly deferred, per the owner's decision recorded in
  `planning/phase-02-stage-2.3-implementation-plan.md` §5.6.
- **A `renamed` change's disposition destination identity** (rule 12,
  finding B, prompt 013) is bound and checked — resolved, not a
  remaining limitation. What remains out of scope: binding to
  *intermediate* history within a rename (e.g. the file was renamed
  and its content also changed in the same commit, then renamed again
  later) is handled by ordinary blob-hash re-validation at whatever
  `merge_base`/`candidate_head` pair is actually being compared, not
  by reconstructing a full rename lineage across more than one
  comparison.
- **Content-replay across more than one comparison window**: a
  disposition's blob-hash binding is accurate for the specific
  `merge_base`/`candidate_head` pair it was checked against; a content
  revert that returns a path to blob X, then a later revert back to
  blob Y, can re-satisfy an old disposition's recorded hashes if X and
  Y happen to coincide with values reviewed previously — an accepted,
  narrow replay limitation of any purely content-hash-bound scheme,
  not addressed by a full history traversal this stage deliberately
  does not implement.
- No network access; no semantic judgement of whether a disposition's
  own stated reasoning is *correct*, or whether `reviewed_by` is
  genuinely independent of the change's own author — only that the
  sidecar is present, well-formed, and bound to the right content and
  obligation type.

## Traceability

Full acceptance-criteria table (AC1–AC49) and the complete review
history (approximately nine corrective rounds) live in
`planning/phase-02-stage-2.3-implementation-plan.md` §9/§13 — not
reproduced here. Regression tests: `tests/test_axiom_knowledge_integrity.py`
(section A), `tests/test_axiom_knowledge_api_related_impacted.py`
(section B), `tests/test_axiom_knowledge_drift.py` (section C, real
Git-repo fixtures including actual `git merge --squash`/`git rebase`).
