"""The `check-drift` consumer-validation gate.

Implements `planning/phase-02-stage-2.3-implementation-plan.md` SS7/SS8:
resolves `base_ref`/`candidate_head` per SS7.1 (merge-base comparison,
explicit non-fast-forward rejection), runs every unconditional
integrity check (SS5), runs `api.impacted()` plus the gate's own direct
`compatibility_target` diff (SS7.2), the base-vs-head obligation diff
(SS7.4), and cross-references every finding against
`knowledge/impact-dispositions/<claim-id>.yaml` per SS7.3's content-hash
binding rule.

Deliberately kept out of `cli.py`, which stays a thin argument-parsing
wrapper per the existing convention -- this module holds the actual
drift-gate logic, callable directly by a test without going through a
subprocess.
"""
from __future__ import annotations

import posixpath
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from . import api
from .discovery import (
    DEFAULT_REGISTER_RELATIVE_PATH,
    MARKER_RELATIVE_PATH,
    _REGISTER_DIRECTIVE_PREFIX,
    discover_repo_root,
)
from .errors import AxiomKnowledgeError, InvalidChangeSpecError
from .native_adapter import REGISTER_FILE_SUFFIX, RegisterIndex, extract_dependency_paths
from .scope_manifest import SCOPE_MANIFEST_SUBDIR

DISPOSITIONS_SUBDIR = "knowledge/impact-dispositions"


class RevisionError(AxiomKnowledgeError):
    """`base_ref`/`candidate_head` could not be resolved, or `base_ref` is
    not an ancestor of `candidate_head` (an unsupported non-fast-forward
    update) -- both fail closed, never silently proceed as `changes ==
    []`."""


_VALID_MODES = ("pull-request", "push")


@dataclass
class DriftReport:
    merge_base: str | None = None
    base_ref: str | None = None
    candidate_head: str | None = None
    mode: str = "pull-request"
    integrity_findings: list[dict] = field(default_factory=list)
    obligation_findings: list[dict] = field(default_factory=list)
    applied_waivers: list[dict] = field(default_factory=list)
    error: str | None = None

    @property
    def has_findings(self) -> bool:
        return bool(self.integrity_findings or self.obligation_findings)

    def to_dict(self) -> dict:
        return {
            "merge_base": self.merge_base,
            "base_ref": self.base_ref,
            "candidate_head": self.candidate_head,
            "mode": self.mode,
            "integrity_findings": self.integrity_findings,
            "obligation_findings": self.obligation_findings,
            # SS7.3/AC27: a waiver that cleared a finding is still
            # named explicitly here -- never indistinguishable from an
            # ordinary pass with nothing to report at all (found by
            # native Codex review of PR #12, commit 5bdfc89).
            "applied_waivers": self.applied_waivers,
        }


def _git(repo_root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], cwd=repo_root, capture_output=True, text=True, timeout=30,
    )


def _resolve(repo_root: Path, revision: str) -> str | None:
    result = _git(repo_root, "rev-parse", "--verify", f"{revision}^{{commit}}")
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def _merge_base(repo_root: Path, a: str, b: str) -> str | None:
    result = _git(repo_root, "merge-base", a, b)
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def _is_ancestor(repo_root: Path, a: str, b: str) -> bool:
    result = _git(repo_root, "merge-base", "--is-ancestor", a, b)
    return result.returncode == 0


def _working_tree_is_dirty(repo_root: Path, *scoped_paths: str) -> bool:
    """True if there is any staged, unstaged, untracked **or ignored**
    change under `scoped_paths` -- **excluding**
    `events.EVENTS_RELATIVE_PATH` (`.axiom-local/events.jsonl`), the
    by-design local event-log artifact every `get`/`find`/`impacted`/
    `task-start` call writes as a side effect
    (`planning/phase-02-stage-2.2-plan.md` SS2a.3) and which is never
    meant to be committed; treating it as "dirty" would make every
    `check-drift` call after the first one in a given checkout
    spuriously fail closed.

    `HEAD` matching `candidate_head` is not, by itself, enough to
    guarantee `api.impacted()` (a direct filesystem read of the
    register and of `knowledge/scope-manifests/`) sees exactly
    `candidate_head`'s own committed content -- an uncommitted edit
    would be invisible to `HEAD`-based resolution but fully visible to
    a raw filesystem read (found by native Codex review of PR #12,
    commit 4bf81dc).

    **`scoped_paths` are passed as Git pathspecs, and `--ignored` is
    always included**: `git status --porcelain`'s own default silently
    excludes a path this repository's `.gitignore` happens to match --
    a scope manifest or register file ignored by an ordinary,
    unrelated `.gitignore` pattern would otherwise be invisible to this
    guard while still being fully visible to `api.impacted()`'s raw
    filesystem read, letting an uncommitted/ignored input silently
    change a committed candidate's own result. Found by the independent
    assessment of PR #12, commit 9a10cd3 (prompt 013). Scoping the
    `--ignored` scan to the specific directories `api.impacted()` can
    actually be affected by (its register directory and
    `knowledge/scope-manifests/`), rather than scanning the whole
    working tree, avoids flagging an ordinary, unrelated ignored build
    artifact elsewhere in the repository (`__pycache__/`,
    `.pytest_cache/`) as a false positive.

    Disposition sidecars are **not** included here -- they are read via
    a revision-aware `git show`/`git ls-tree`
    (`_load_dispositions_at_revision`, below), never the working tree,
    so an uncommitted or ignored sidecar is simply absent from the
    gate's view rather than something this guard needs to catch."""
    from .events import EVENTS_RELATIVE_PATH

    # An entirely untracked directory is reported by its own path alone
    # (e.g. ".axiom-local/", no filename) -- a prefix check against the
    # *file's* own path would miss that shape entirely.
    events_dir_prefix = EVENTS_RELATIVE_PATH.rsplit("/", 1)[0] + "/"

    result = _git(repo_root, "status", "--porcelain", "--ignored", "--", *scoped_paths)
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        path = line[3:].strip()
        if path == EVENTS_RELATIVE_PATH or path.startswith(events_dir_prefix):
            continue
        return True
    return False


def resolve_revisions(
    repo_root: Path, base_ref: str, candidate_head: str, mode: str = "pull-request"
) -> str:
    """SS7.1: resolves both revisions and returns the comparison base --
    which is what every subsequent diff/snapshot in this module actually
    uses as "base", never the literal `base_ref` in `pull-request` mode.

    **`mode` (prompt 013, finding A)**:
    - `"pull-request"` (default, preserves this function's pre-existing
      behaviour): returns the merge-base of `base_ref`/`candidate_head`.
      `base_ref` is *never* expected to be an ancestor of
      `candidate_head` in the ordinary case -- a PR's base branch
      legitimately advances past the fork point -- so no ancestor check
      is applied; AC37's own fixture is a direct counterexample to an
      unconditional one.
    - `"push"`: `base_ref`/`candidate_head` are the actual recorded
      before/after revisions of a real push event, and the update is
      rejected closed (`RevisionError`) unless `base_ref` is an actual
      ancestor of `candidate_head` (AC47) -- reusing `_is_ancestor`,
      the same primitive this module already tested directly
      (`test_non_fast_forward_detected_by_is_ancestor`) but, until this
      round, never wired into any code path, because the CLI's single
      shared `--base-ref`/`--candidate-head` pair could not otherwise
      distinguish which invariant applies. When the ancestor check
      passes, `base_ref` itself *is* the correct comparison base (the
      merge-base of an ancestor and its own descendant is the ancestor
      itself), so no separate `git merge-base` call is needed."""
    if mode not in _VALID_MODES:
        raise RevisionError(f"unknown mode '{mode}'; expected one of {_VALID_MODES}")

    resolved_base = _resolve(repo_root, base_ref)
    if resolved_base is None:
        raise RevisionError(f"base_ref '{base_ref}' does not resolve in this repository")
    resolved_head = _resolve(repo_root, candidate_head)
    if resolved_head is None:
        raise RevisionError(f"candidate_head '{candidate_head}' does not resolve in this repository")

    if mode == "push":
        if not _is_ancestor(repo_root, resolved_base, resolved_head):
            raise RevisionError(
                f"'{base_ref}' is not an ancestor of '{candidate_head}'; "
                "non-fast-forward push rejected under --mode push"
            )
        return resolved_base

    merge_base = _merge_base(repo_root, resolved_base, resolved_head)
    if merge_base is None:
        raise RevisionError(f"no merge-base found between '{base_ref}' and '{candidate_head}'")
    return merge_base


def _diff_name_status(repo_root: Path, merge_base: str, candidate_head: str) -> list[tuple]:
    """`-z`: NUL-delimited, unquoted output -- **not** the default
    tab-separated display format, which Git's own pathname quoting
    (`core.quotePath`, on by default) escapes a non-ASCII, tab- or
    backslash-containing path into a different string than the one
    actually on disk. A path change record built from the quoted form
    would never match the real register path `extract_dependency_paths`
    extracts, silently letting a real change through with no finding
    at all. Found by native Codex review of PR #12, commit 38d6ccc,
    with a real `café.py`-named fixture."""
    result = _git(repo_root, "diff", "--name-status", "-M", "-z", merge_base, candidate_head)
    if result.returncode != 0:
        raise RevisionError(f"git diff failed between '{merge_base}' and '{candidate_head}'")
    fields = result.stdout.split("\0")
    if fields and fields[-1] == "":
        fields.pop()
    entries = []
    i = 0
    while i < len(fields):
        status = fields[i]
        i += 1
        if status.startswith("R") or status.startswith("C"):
            old_path, new_path = fields[i], fields[i + 1]
            i += 2
            entries.append(("renamed", new_path, old_path))
        elif status == "A":
            entries.append(("added", fields[i], None))
            i += 1
        elif status == "D":
            entries.append(("deleted", fields[i], None))
            i += 1
        else:
            entries.append(("modified", fields[i], None))
            i += 1
    return entries


def build_change_records(repo_root: Path, merge_base: str, candidate_head: str) -> list[dict]:
    """SS7.2: ordinary path change records, built from
    `git diff --name-status <merge_base> <candidate_head>` -- exactly
    what design SS4 specifies `impacted()`'s caller should use."""
    records = []
    for change_type, path, old_path in _diff_name_status(repo_root, merge_base, candidate_head):
        record = {"base": merge_base, "head": candidate_head, "path": path, "change_type": change_type}
        if old_path is not None:
            record["old_path"] = old_path
        records.append(record)
    return records


def _ls_register_files(repo_root: Path, revision: str, register_relative: str) -> list[str]:
    """Non-recursive listing of `register_relative`'s own immediate
    `*.yaml` children at `revision` -- the colon syntax
    (`git ls-tree --name-only <rev>:<dir>`) lists exactly one tree
    level, matching `native_adapter.load_register`'s own "one file per
    entry, no nested descent" convention exactly (a `-r` recursive
    listing, used here until this was checked directly against a real
    nested-directory repro, would silently over-match a file a
    non-recursive load would never see).

    **`-z`: NUL-delimited, unquoted names** -- `git ls-tree`'s default
    output applies the same pathname quoting (`core.quotePath`) as
    `git diff`'s default output does (`_diff_name_status`'s own fix,
    above): a non-ASCII filename such as `café.yaml` is emitted quoted
    (`"caf\303\251.yaml"`), which never matches
    `.endswith(REGISTER_FILE_SUFFIX)`, silently dropping that register
    file from every scan this function backs -- every integrity check,
    `resolve_register_relative_at_revision`'s own sibling concern, and
    disposition discovery (`_load_dispositions_at_revision`, which
    reuses this same function for `DISPOSITIONS_SUBDIR`). Found by
    native Codex review of this PR's own prompt-013 corrective round
    (commit `0668b65`), with a real `café.yaml` register-file fixture
    returning zero findings for an otherwise-invalid
    `compatibility_target: latest` entry."""
    result = _git(repo_root, "ls-tree", "--name-only", "-z", f"{revision}:{register_relative}")
    if result.returncode != 0:
        return []
    names = result.stdout.split("\0")
    if names and names[-1] == "":
        names.pop()
    return [
        f"{register_relative}/{name}"
        for name in names
        if name.endswith(REGISTER_FILE_SUFFIX)
    ]


def _show_yaml(repo_root: Path, revision: str, path: str) -> dict | None:
    result = _git(repo_root, "show", f"{revision}:{path}")
    if result.returncode != 0:
        return None
    try:
        raw = yaml.safe_load(result.stdout)
    except yaml.YAMLError:
        return None
    return raw if isinstance(raw, dict) else None


def resolve_register_relative_at_revision(repo_root: Path, revision: str) -> str:
    """The register's own location can change between `merge_base` and
    `candidate_head` (`knowledge/README.md`'s `register:` directive is
    itself an ordinary tracked file) -- resolved independently at each
    revision, mirroring `discovery._read_register_directive`'s own
    parsing exactly, via a revision-aware `git show` rather than
    `discover_register_root`'s working-tree read.

    **Why this exists, found by native Codex review of PR #12, commit
    `625054b`**: resolving the register location once (from the
    working tree, i.e. `candidate_head`'s own state) and reusing that
    same path for the `merge_base` snapshot silently returns an empty
    base register whenever a candidate PR also relocates the register
    -- a real fixture showed a genuinely removed claim at the old
    location becoming invisible to the SS7.4 obligation diff entirely,
    since the historical lookup was pointed at the wrong directory and
    simply found nothing there.

    **The directive value is normalised (`posixpath.normpath`) before
    being returned.** `discover_register_root`'s working-tree
    counterpart implicitly normalises via `Path.resolve()`, but a
    revision-aware `git ls-tree <rev>:<path>`/`git show <rev>:<path>`
    does not perform filesystem-style `..`/`.` collapsing on the tree
    path it is given -- a textually-unnormalised but semantically
    equivalent directive (`register: dev-docs/../dev-docs/compat-register`)
    therefore failed to resolve at all, and `_ls_register_files`
    returns `[]` identically for "this path does not resolve" and "this
    directory exists and is genuinely empty," silently hiding every
    claim in the real register from every check in this module. Found
    by native Codex review of this PR's own prompt-013 corrective
    round (commit `fa0e719`), with a real fixture using exactly this
    equivalent-but-unnormalised directive. A normalised value that
    would escape the repository root entirely (`..`, or starting with
    `../`) is treated the same as an empty directive -- the generic
    default location -- rather than resolving to a nonsensical
    out-of-repository path.

    **The resolved path must name an actual Git tree at `revision`, if
    it exists at all -- a path that exists but is a blob (e.g. a
    symlink such as `register-link -> dev-docs/compat-register`) is
    rejected closed, never silently treated as an empty register**
    (finding, prompt 014). `git ls-tree <rev>:<path>` only ever
    operates on a tree-ish; given a symlink's own blob, it fails
    (`fatal: not a tree object`), and `_ls_register_files` previously
    treated that failure identically to "this directory does not
    exist at this revision" (a real, by-design empty-register case --
    e.g. an early historical revision before the register existed at
    all) -- silently substituting an empty register and bypassing
    every unconditional integrity check and the historical obligation
    diff for every claim the real register actually holds. A
    genuinely absent path (never existed at this revision at all) is
    still treated as the legitimate empty-register case, unchanged --
    only an existing-but-wrong-type path is rejected. Found by native
    Codex review of this PR's own prompt-014 corrective commit, with a
    real symlinked-register-directory fixture.

    **The marker itself (`knowledge/README.md`) must not be a symlink
    at `revision` -- rejected closed, never silently misread as the
    marker's own body** (finding, prompt 015). Git stores a symlink as
    an ordinary blob holding the link *target string*; `git show
    <rev>:<path>` on a symlinked marker therefore returns that target
    text (e.g. `../marker.md`), not the file it points to, since this
    revision-aware read never follows filesystem symlinks the way
    `discover_register_root`'s working-tree counterpart does. The
    target text contains no `register:` line, so this function
    silently fell back to the generic default location while
    `api.impacted()` (via the working-tree read) followed the symlink
    and used the real marker's own directive -- the two disagreeing
    about which register is authoritative for the same revision, with
    the integrity checks here inspecting an effectively empty register
    while `impacted()` inspected the real one. Found by native Codex
    review of this PR's own final head, commit `9fb57cc`, with a real
    `knowledge/README.md -> ../marker.md` fixture. Mode `120000` in
    `git ls-tree`'s output is Git's own symlink marker (distinct from
    the blob/tree object-type check elsewhere in this module, since a
    symlink and a regular file are both plain blobs; only the tree
    entry's *mode* distinguishes them)."""
    marker_mode_result = _git(repo_root, "ls-tree", revision, "--", MARKER_RELATIVE_PATH)
    if marker_mode_result.returncode == 0 and marker_mode_result.stdout.strip():
        mode = marker_mode_result.stdout.split(None, 1)[0]
        if mode == "120000":
            raise RevisionError(
                f"'{MARKER_RELATIVE_PATH}' at revision '{revision}' is a symlink -- "
                "a revision-aware read returns the link's target text, not the "
                "marker file it points to, which would silently misread or bypass "
                "its register: directive; commit the marker itself as a regular "
                "file, not a symlink"
            )
    text_result = _git(repo_root, "show", f"{revision}:{MARKER_RELATIVE_PATH}")
    if text_result.returncode != 0:
        return DEFAULT_REGISTER_RELATIVE_PATH
    for line in text_result.stdout.splitlines():
        stripped = line.strip()
        if stripped.lower().startswith(_REGISTER_DIRECTIVE_PREFIX):
            value = stripped[len(_REGISTER_DIRECTIVE_PREFIX):].strip()
            if not value:
                return DEFAULT_REGISTER_RELATIVE_PATH
            normalized = posixpath.normpath(value)
            if normalized in (".", "..") or normalized.startswith("../") or posixpath.isabs(normalized):
                return DEFAULT_REGISTER_RELATIVE_PATH
            type_result = _git(repo_root, "cat-file", "-t", f"{revision}:{normalized}")
            if type_result.returncode == 0 and type_result.stdout.strip() != "tree":
                raise RevisionError(
                    f"register: directive at revision '{revision}' names '{normalized}', "
                    f"which exists but is not a directory (git reports its type as "
                    f"'{type_result.stdout.strip()}') -- a symlink or other non-tree path "
                    "cannot be used as a revision-aware register location; point the "
                    "register: directive directly at the real register directory"
                )
            return normalized
    return DEFAULT_REGISTER_RELATIVE_PATH


def load_register_index_at_revision(repo_root: Path, revision: str, register_relative: str) -> RegisterIndex:
    """A full, revision-aware `RegisterIndex` -- mirrors
    `native_adapter.load_register`'s exact validation logic (malformed-
    record and duplicate-id tracking included), sourced from `git show`/
    `git ls-tree` instead of the working tree.

    **Why this exists, found during independent review of this PR**:
    `run_check_drift` previously called `native_adapter.load_register`
    (a working-tree read) for `candidate_head`'s own side of every
    integrity check, silently substituting whatever happened to be
    checked out for whatever `--candidate-head` actually named --
    demonstrated wrong in both directions by two real repro scripts (a
    healthy named revision wrongly inheriting a broken working tree's
    findings, and a broken named revision wrongly inheriting a fixed
    working tree's clean result). This function, used for *both*
    `merge_base` and `candidate_head`, is the fix: every integrity
    check in this module now reads the named revision's own content,
    never the working tree, regardless of what is actually checked
    out."""
    records: dict[str, dict] = {}
    record_paths: dict[str, str] = {}
    malformed_by_stem: dict[str, str] = {}
    duplicate_ids: dict[str, list[str]] = {}

    for path in sorted(_ls_register_files(repo_root, revision, register_relative)):
        stem = path.rsplit("/", 1)[-1][: -len(REGISTER_FILE_SUFFIX)]
        result = _git(repo_root, "show", f"{revision}:{path}")
        if result.returncode != 0:
            malformed_by_stem[stem] = f"{path}: could not be read at revision '{revision}'"
            continue
        try:
            raw = yaml.safe_load(result.stdout)
        except yaml.YAMLError as exc:
            malformed_by_stem[stem] = f"{path}: invalid YAML ({exc})"
            continue

        if not isinstance(raw, dict):
            malformed_by_stem[stem] = f"{path}: does not parse to a mapping"
            continue

        record_id = raw.get("id")
        if not isinstance(record_id, str) or not record_id:
            malformed_by_stem[stem] = f"{path}: missing or invalid (non-string) 'id' field: {record_id!r}"
            continue

        structural_error = None
        for nested_field in ("upstream", "ledgerkit"):
            nested_value = raw.get(nested_field)
            if nested_value is not None and not isinstance(nested_value, dict):
                structural_error = f"{path}: '{nested_field}' field must be a mapping, got {type(nested_value).__name__}"
                break
        if structural_error is not None:
            malformed_by_stem[stem] = structural_error
            continue

        if record_id in duplicate_ids:
            duplicate_ids[record_id].append(path)
            continue
        if record_id in records:
            duplicate_ids[record_id] = [record_paths[record_id], path]
            del records[record_id]
            del record_paths[record_id]
            continue

        records[record_id] = raw
        record_paths[record_id] = path

    return RegisterIndex(
        records=records,
        record_paths=record_paths,
        malformed_by_stem=malformed_by_stem,
        duplicate_ids=duplicate_ids,
    )


def detect_upstream_changes(base_register: dict, head_register: dict) -> list[dict]:
    """SS7.2: a targeted `upstream.compatibility_target` diff across the
    two register snapshots -- one change record per distinct
    (project, from, to) transition actually observed, not a generic text
    diff of the whole file."""
    transitions: set[tuple[str, str, str]] = set()
    for claim_id, head_native in head_register.items():
        base_native = base_register.get(claim_id)
        if base_native is None:
            continue
        base_upstream = base_native.get("upstream") or {}
        head_upstream = head_native.get("upstream") or {}
        project = head_upstream.get("project") or base_upstream.get("project")
        base_target = base_upstream.get("compatibility_target")
        head_target = head_upstream.get("compatibility_target")
        # A non-string compatibility_target (e.g. a YAML mapping or
        # list -- `check_source_revisions` (integrity.py) already flags
        # this as its own `source_revision` finding) must be excluded
        # here, before it ever reaches `transitions.add(...)`: a
        # dict/list value is unhashable, and inserting a tuple
        # containing one raised an uncaught TypeError, crashing the
        # whole gate instead of leaving this one unresolvable
        # transition for the integrity check alone to report. Found by
        # native Codex review of this PR's own prompt-013 corrective
        # round (commit `0668b65`), with a real fixture changing an
        # existing claim's `compatibility_target` from a string to a
        # mapping.
        # `project` must also be a string, for the same reason
        # base_target/head_target already are: `run_check_drift`'s own
        # per-claim matching (below) compares this value, read fresh
        # from each claim's native `upstream.project`, against the
        # exact value recorded here. A non-string project (e.g.
        # `project: 42`) is reported separately as its own
        # `source_revision` finding (`check_source_revisions`) -- fail
        # closed here rather than admit a value whose later string
        # round-trip (via this finding's own `path` field) no longer
        # equality-matches the native value the grouping loop reads,
        # silently skipping the one claim the transition was actually
        # about. Found during the prompt-014 malformed-input regression
        # matrix, with a real `upstream.project: 42` fixture.
        if (
            project and isinstance(project, str)
            and isinstance(base_target, str) and base_target
            and isinstance(head_target, str) and head_target
            and base_target != head_target
        ):
            transitions.add((project, base_target, head_target))

    return [
        {"base": base_target, "head": head_target, "path": f"upstream:{project}", "change_type": "modified"}
        for project, base_target, head_target in sorted(transitions)
    ]


def obligation_diff(base_register: dict, head_register: dict) -> list[dict]:
    """SS7.4: preserves review obligations that a change could otherwise
    make disappear along with the reference that would have raised them.

    Two false-positive exemptions, both required explicitly (independent
    review + prompt 012's own findings):
    - A claim present at `head` with `resolved_into` set is a legitimate,
      schema-correct retirement -- exempt entirely from the per-pair
      check below (its own obligation is already covered by this same
      function's claim-presence branch for a *bare deletion*, which this
      is not).
    - The per-pair extraction reuses `extract_dependency_paths` -- the
      same function `api.impacted()` and `integrity.check_unresolved_references`
      use -- never a literal string comparison, so a purely cosmetic
      reference-text edit does not trigger a false positive (AC48).
    """
    findings: list[dict] = []

    for claim_id, base_native in sorted(base_register.items()):
        head_native = head_register.get(claim_id)

        if head_native is None:
            findings.append(
                {
                    "check": "removed_claim",
                    "claim_id": claim_id,
                    "reason": "claim removed; requires an explicit retirement or supersession decision",
                }
            )
            continue

        if head_native.get("resolved_into"):
            continue  # legitimate retirement -- exempt from the per-pair check

        base_pairs = {(d["field"], d["path"]) for d in extract_dependency_paths(base_native)}
        head_pairs = {(d["field"], d["path"]) for d in extract_dependency_paths(head_native)}
        for field_name, path in sorted(base_pairs - head_pairs):
            findings.append(
                {
                    "check": "removed_dependency",
                    "claim_id": claim_id,
                    "field": field_name,
                    "path": path,
                    "reason": (
                        "dependency relationship removed or reassigned; requires "
                        "reconciliation, whether or not the dependency's own content "
                        "also changed in this revision range"
                    ),
                }
            )

    return findings


def check_identity_changes(
    repo_root: Path, merge_base: str, candidate_head: str, register_relative: str
) -> list[dict]:
    """SS7.4's third obligation bullet: a claim's own stable `id:` field
    changing between `merge_base` and `candidate_head` for what Git
    reports as the *same* path (no rename detected) is a data-integrity
    condition the ordinary duplicate-ID scan (SS5.1, `candidate_head`
    only) cannot see, since nothing there is actually duplicated -- the
    same file just now claims a different single id than it used to.
    Scoped to register files only, and only to a Git-reported
    modification of the same path (a rename is already change-tracked
    with its own `old_path`, a different condition)."""
    findings: list[dict] = []
    for change_type, path, _old_path in _diff_name_status(repo_root, merge_base, candidate_head):
        # Direct child of register_relative only, and a real register
        # file -- matching load_register_index_at_revision's own "no
        # nested descent" convention exactly. A prefix-only
        # `path.startswith(f"{register_relative}/")` check (the
        # original version) would wrongly admit a nested examples/
        # subdirectory file neither register loader ever considers
        # part of the register at all -- found by native Codex review
        # of PR #12, commit 4bf81dc, with a real fixture.
        if change_type != "modified":
            continue
        if not path.endswith(REGISTER_FILE_SUFFIX):
            continue
        parent, _, name = path.rpartition("/")
        if parent != register_relative or not name:
            continue
        base_native = _show_yaml(repo_root, merge_base, path)
        head_native = _show_yaml(repo_root, candidate_head, path)
        if base_native is None or head_native is None:
            continue
        base_id, head_id = base_native.get("id"), head_native.get("id")
        if base_id and head_id and base_id != head_id:
            findings.append(
                {
                    "check": "identity_changed",
                    "path": path,
                    "base_id": base_id,
                    "head_id": head_id,
                    "reason": "claim identity changed without a rename/supersession record",
                }
            )
    return findings


def _git_blob(repo_root: Path, revision: str, path: str) -> str | None:
    result = _git(repo_root, "rev-parse", f"{revision}:{path}")
    if result.returncode != 0:
        return None
    return result.stdout.strip()


_VALID_DISPOSITION_STATUSES = ("acknowledged", "waived")

# Finding B (prompt 013): the obligation type an `acknowledged_paths`
# entry was actually reviewed against. "modified" is the default for an
# entry with no explicit `obligation` field, preserving every disposition
# written before this field existed -- an old-style entry can therefore
# only ever cover an ordinary content modification, never silently cover
# a deletion, rename or dependency removal it was never reviewed against.
_VALID_PATH_OBLIGATIONS = ("modified", "deleted", "renamed", "removed_dependency")


def _load_dispositions_at_revision(repo_root: Path, revision: str) -> tuple[dict[str, dict], list[dict]]:
    """Returns `(dispositions, malformed_findings)`, read via a
    revision-aware `git ls-tree`/`git show` against `revision` -- never
    `Path.read_text()` against the working tree.

    **Why revision-aware (finding C, prompt 013)**: a disposition
    sidecar that is uncommitted, untracked, or excluded by this
    repository's own `.gitignore` is invisible to `git status
    --porcelain`'s default scan and was previously still read and
    trusted directly off disk -- letting a sidecar that is not actually
    part of `candidate_head`'s committed tree silently clear an
    obligation. Reading it the same revision-aware way the register
    itself is already read (`load_register_index_at_revision`) removes
    this as a filesystem dependency entirely, rather than adding yet
    another case to the working-tree dirty guard.

    Three structural checks, each its own named finding rather than a
    silent `continue` or a silent overwrite -- applied in this order,
    deliberately:
    - **Duplicate disposition identity**, checked FIRST, by `claim_id`
      alone, independent of filename: two sidecars with *different*
      filenames both declaring the same `claim_id` are both rejected --
      picking either one silently discards the other's own review, the
      same class of ambiguity `native_adapter.load_register`'s own
      `duplicate_ids` check already refuses to resolve by fiat for the
      register itself. Checking filename/claim-ID match first would
      itself always flag at least one member of a duplicate pair (at
      most one filename can ever equal a shared claim_id), silently
      masking the duplicate-identity finding entirely.
    - **Filename/claim-ID mismatch**, checked only once a `claim_id` has
      exactly one remaining candidate sidecar: a sidecar named `<X>.yaml`
      whose own `claim_id` field names a *different* claim is rejected
      -- otherwise a reviewer's sidecar silently binds to whatever
      claim_id the content happens to name, not the claim its filename
      implies.
    - A sidecar that fails to load at all (invalid YAML, not a mapping,
      or missing/non-string `claim_id`) is still reported by path
      (found by native Codex review of PR #12, commit 5bdfc89)."""
    dispositions: dict[str, dict] = {}
    malformed: list[dict] = []
    loaded_by_claim: dict[str, list[tuple[str, dict]]] = {}

    for path in sorted(_ls_register_files(repo_root, revision, DISPOSITIONS_SUBDIR)):
        result = _git(repo_root, "show", f"{revision}:{path}")
        if result.returncode != 0:
            malformed.append({"check": "malformed_disposition", "path": path, "reason": "could not be read at this revision"})
            continue
        try:
            raw = yaml.safe_load(result.stdout)
        except yaml.YAMLError as exc:
            malformed.append({"check": "malformed_disposition", "path": path, "reason": f"invalid YAML ({exc})"})
            continue
        if not isinstance(raw, dict):
            malformed.append({"check": "malformed_disposition", "path": path, "reason": "does not parse to a mapping"})
            continue
        claim_id = raw.get("claim_id")
        if not isinstance(claim_id, str) or not claim_id:
            malformed.append({"check": "malformed_disposition", "path": path, "reason": "missing or invalid 'claim_id' field"})
            continue
        loaded_by_claim.setdefault(claim_id, []).append((path, raw))

    # Grouped by claim_id FIRST, independent of filename: two sidecars
    # with different filenames that both declare the same claim_id are
    # a duplicate-identity conflict regardless of what either is named.
    # The filename/claim-ID match check only applies once a claim_id has
    # exactly one candidate sidecar left -- checking it first would
    # itself always fire for at least one of a duplicate pair (at most
    # one filename can ever equal a given claim_id), masking the
    # duplicate-identity finding entirely.
    for claim_id, entries in sorted(loaded_by_claim.items()):
        if len(entries) > 1:
            malformed.append(
                {
                    "check": "duplicate_disposition", "claim_id": claim_id,
                    "paths": sorted(p for p, _ in entries),
                    "reason": "multiple disposition sidecars declare the same claim_id; neither can be trusted alone",
                }
            )
            continue
        path, raw = entries[0]
        expected_stem = path.rsplit("/", 1)[-1][: -len(REGISTER_FILE_SUFFIX)]
        if claim_id != expected_stem:
            malformed.append(
                {
                    "check": "malformed_disposition", "path": path,
                    "reason": f"filename '{expected_stem}' does not match its own claim_id '{claim_id}'",
                }
            )
            continue
        dispositions[claim_id] = raw

    return dispositions, malformed


def _disposition_is_malformed(disposition: dict) -> bool:
    if not disposition.get("reviewed_by") or not disposition.get("reviewed_date"):
        return True
    if disposition.get("claim_id") is None:
        return True
    # SS7.3: the only two valid `disposition` values are `acknowledged`
    # and `waived`; anything else (missing, `rejected`, a typo) must
    # not be able to clear a finding merely because its blob hashes
    # happen to match -- found by native Codex review of PR #12,
    # commit 5bdfc89 ("a sidecar with disposition: rejected -- or no
    # disposition field at all -- passes this check and clears the
    # obligation").
    status = disposition.get("disposition")
    if status not in _VALID_DISPOSITION_STATUSES:
        return True
    if status == "waived" and not disposition.get("waiver_scope"):
        return True

    # Shape-validate acknowledged_paths/acknowledged_upstream_transition
    # before anything downstream calls .get() on an entry assuming it
    # is a mapping -- a bare-string or otherwise malformed entry (e.g.
    # `acknowledged_paths: [pkg/mod.py]` instead of a list of mappings)
    # previously either passed silently (nothing to compare against,
    # no finding raised) or raised AttributeError once a real finding
    # did need checking against it. Found by native Codex review of
    # PR #12, commit 4bf81dc, with both a clean-report and a
    # crashing-comparison real fixture.
    #
    # The enclosing field itself must also be a list -- `42 or []`
    # evaluates to `42` (truthy), so `for entry in 42` raised an
    # uncaught TypeError rather than being reported here. Found by the
    # independent assessment of PR #12, commit 9a10cd3 (prompt 013),
    # with a real `acknowledged_paths: 42` fixture.
    acknowledged_paths = disposition.get("acknowledged_paths")
    if acknowledged_paths is not None and not isinstance(acknowledged_paths, list):
        return True
    for entry in acknowledged_paths or []:
        if not isinstance(entry, dict):
            return True
        if not isinstance(entry.get("path"), str) or not entry["path"]:
            return True
        if "reviewed_before_blob" not in entry or "reviewed_after_blob" not in entry:
            return True
        # Finding (prompt 014): present but non-string blob hashes
        # (e.g. `reviewed_before_blob: 12345`) previously passed this
        # check unreported -- `_disposition_covers_path`'s later
        # equality test against the real string blob hash would then
        # simply never match, silently masking a genuinely malformed
        # sidecar as an ordinary "not yet reviewed" case rather than
        # reporting the data-entry defect itself. "" is deliberately
        # also rejected: an empty string can never equal a real,
        # non-empty Git blob hash either, for the same reason.
        if not isinstance(entry.get("reviewed_before_blob"), str) or not entry["reviewed_before_blob"]:
            return True
        if not isinstance(entry.get("reviewed_after_blob"), str) or not entry["reviewed_after_blob"]:
            return True
        # Finding B (prompt 013): an entry must name the specific
        # obligation type it was reviewed against, and a "renamed"
        # entry must also bind the rename's own destination identity --
        # never left to a path+blob-hash coincidence across materially
        # different obligation types (see _disposition_covers_path).
        obligation = entry.get("obligation", "modified")
        if obligation not in _VALID_PATH_OBLIGATIONS:
            return True
        if obligation == "renamed" and not entry.get("renamed_to"):
            return True
        # Finding (prompt 014): a single path can carry more than one
        # distinct reference *relationship* -- e.g. a claim's
        # `implementation` and `tests` fields both naming the same
        # file, as different entries, via extract_dependency_paths's
        # own (field, path) pairing (obligation_diff's `removed_dependency`
        # findings are keyed on the pair, not the path alone). A
        # `removed_dependency` entry that names only `path`, never which
        # field's relationship was actually reviewed, would otherwise
        # clear every such pair on that path by blob-hash coincidence --
        # confirmed with a real two-field fixture (prompt 014). Scoped to
        # `removed_dependency` only: every other obligation type already
        # reasons about the whole path's content, not a specific field.
        if obligation == "removed_dependency" and not isinstance(entry.get("field"), str):
            return True
        if obligation == "removed_dependency" and entry.get("field") == "":
            return True
    transition = disposition.get("acknowledged_upstream_transition")
    if transition is not None and not isinstance(transition, dict):
        return True
    if transition is not None:
        # Finding (prompt 014): a dict missing `from`/`to` (or with a
        # non-string/empty value for either) previously passed this
        # check unreported -- `_disposition_covers_upstream`'s equality
        # test against the real observed transition would then simply
        # never match (`None == base_target` is always False), silently
        # masking an incomplete transition structure as an ordinary
        # "doesn't cover this transition" case instead of reporting the
        # structural defect itself.
        if not isinstance(transition.get("from"), str) or not transition["from"]:
            return True
        if not isinstance(transition.get("to"), str) or not transition["to"]:
            return True
    return False


def _disposition_is_waiver(disposition: dict) -> bool:
    return disposition.get("disposition") == "waived"


def _disposition_covers_path(
    disposition: dict,
    path: str,
    repo_root: Path,
    merge_base: str,
    candidate_head: str,
    *,
    expected_obligation: str,
    new_path: str | None = None,
    expected_field: str | None = None,
) -> bool:
    """SS7.3's binding rule, extended by finding B (prompt 013): a
    disposition covers a specific path only if (a) its recorded
    before/after blob hashes match the path's actual blob hashes at
    merge_base/candidate_head -- content, not commit identity -- AND
    (b) the entry's own `obligation` matches `expected_obligation`
    exactly. Extended again (prompt 014): when `expected_obligation`
    is `removed_dependency`, the entry's own `field` must also match
    `expected_field` exactly -- a path can carry more than one
    distinct removed reference relationship (e.g. both
    `implementation` and `tests` naming the same file), and a
    disposition that never named which one it reviewed must not
    silently clear the other.

    Without (b), a disposition written to acknowledge an ordinary
    content *modification* of a path could, purely by blob-hash
    coincidence (most directly: a path whose content is unchanged
    between merge_base and candidate_head, which is exactly what a
    bare dependency-reference removal looks like -- AC42/AC46's own
    fixtures), silently also clear a *dependency removal* finding on
    that same path that no one ever actually reviewed as a removal.

    For `expected_obligation == "renamed"`, the entry must also name
    the rename's actual destination (`renamed_to == new_path`), and the
    "after" blob is read from `new_path` (the rename's destination),
    not `path` (the old name, which no longer exists at
    `candidate_head`) -- otherwise a rename's own obligation reduces to
    exactly the same "old path now absent" shape as a plain deletion's,
    with no way to assert what it was actually renamed *to*."""
    for entry in disposition.get("acknowledged_paths") or []:
        if entry.get("path") != path:
            continue
        if entry.get("obligation", "modified") != expected_obligation:
            continue
        if expected_obligation == "renamed" and entry.get("renamed_to") != new_path:
            continue
        if expected_obligation == "removed_dependency" and entry.get("field") != expected_field:
            continue
        expected_before = entry.get("reviewed_before_blob")
        expected_after = entry.get("reviewed_after_blob")
        actual_before = _git_blob(repo_root, merge_base, path) or "absent"
        after_lookup_path = new_path if (expected_obligation == "renamed" and new_path) else path
        actual_after = _git_blob(repo_root, candidate_head, after_lookup_path) or "absent"
        if expected_before == actual_before and expected_after == actual_after:
            return True
    return False


def _disposition_covers_upstream(disposition: dict, base_target: str, head_target: str) -> bool:
    transition = disposition.get("acknowledged_upstream_transition") or {}
    return transition.get("from") == base_target and transition.get("to") == head_target


def run_check_drift(
    repo_root_arg: str | None, base_ref: str, candidate_head: str, mode: str = "pull-request"
) -> DriftReport:
    """The gate's own top-level orchestration -- resolves revisions,
    runs every unconditional integrity check, runs `impacted()` plus the
    gate's own direct upstream-bump detection and base-vs-head
    obligation diff, cross-references everything against dispositions,
    and returns one `DriftReport`.

    `mode` (finding A, prompt 013): `"pull-request"` (default) or
    `"push"` -- see `resolve_revisions`'s own docstring. A `push` whose
    `base_ref` is not an ancestor of `candidate_head` is rejected before
    any other work happens (`resolve_revisions` itself raises).

    **Every integrity check, register snapshot and disposition sidecar
    reads `candidate_head`/`merge_base` via revision-aware Git reads
    (`load_register_index_at_revision`, `_load_dispositions_at_revision`),
    never the working tree** -- found necessary during independent
    review and the independent assessment of commit 9a10cd3 (findings C),
    both of which demonstrated by direct repro that a working-tree read
    silently substitutes whatever is checked out, or whatever is on
    disk regardless of Git's own tracked/ignored state, for whatever
    `candidate_head` actually names.

    `api.impacted()` has no revision-aware form of its own (design
    SS3f/SS4's public signature reads the working tree by construction,
    and this module does not duplicate its logic a second time to make
    it one) -- so the one remaining working-tree dependency (the
    register and `knowledge/scope-manifests/`, both read inside
    `api.impacted()`) is guarded explicitly below: a real revision
    mismatch, or a dirty/ignored file under either directory, fails
    closed (exit 2) rather than silently evaluating the wrong tree."""
    from . import integrity

    if mode not in _VALID_MODES:
        raise RevisionError(f"unknown mode '{mode}'; expected one of {_VALID_MODES}")

    resolved_repo_root = discover_repo_root(repo_root_arg)

    merge_base = resolve_revisions(resolved_repo_root, base_ref, candidate_head, mode=mode)
    resolved_candidate_head = _resolve(resolved_repo_root, candidate_head)
    if resolved_candidate_head is None:
        raise RevisionError(f"candidate_head '{candidate_head}' does not resolve in this repository")

    # The register's own location (`knowledge/README.md`'s `register:`
    # directive) is resolved independently at EACH revision, via
    # `resolve_register_relative_at_revision`'s own revision-aware
    # `git show` -- never `discover_register_root`'s working-tree read,
    # for either side. Reusing candidate_head's own location for both
    # would silently return an empty base register whenever a candidate
    # PR also relocates the register, making a genuinely removed claim
    # invisible to the obligation diff below (native Codex review of
    # PR #12, commit 625054b). Resolving the HEAD side from the working
    # tree at all (the original approach) has its own, separate failure
    # mode: an uncommitted edit to `knowledge/README.md` redirects
    # discovery to a different directory than the one actually
    # committed at `candidate_head`, which this function's own
    # `load_register_index_at_revision` call then silently reads
    # instead of the real register -- found by native Codex review of
    # this PR's own prompt-013 corrective round (commit 7bdc6a2), with
    # a real fixture redirecting the marker, uncommitted, to another
    # clean, tracked directory. Resolving both sides this same
    # revision-aware way removes the working tree from this decision
    # entirely, rather than trying to detect every way the marker could
    # diverge from its own committed state.
    head_register_relative = resolve_register_relative_at_revision(resolved_repo_root, resolved_candidate_head)
    base_register_relative = resolve_register_relative_at_revision(resolved_repo_root, merge_base)

    head_index = load_register_index_at_revision(resolved_repo_root, resolved_candidate_head, head_register_relative)
    integrity_findings: list[dict] = []
    integrity_findings.extend(integrity.check_malformed_records(head_index))
    integrity_findings.extend(integrity.check_source_revisions(head_index))
    integrity_findings.extend(integrity.check_duplicate_ids(head_index))
    integrity_findings.extend(integrity.check_dangling_relationships(head_index))
    integrity_findings.extend(
        integrity.check_unresolved_references(head_index, resolved_repo_root, resolved_candidate_head)
    )

    base_index = load_register_index_at_revision(resolved_repo_root, merge_base, base_register_relative)
    base_register = base_index.records
    head_register = head_index.records

    # `api.impacted()` and its own scope-manifest reads are a working-
    # tree operation by construction (see this function's own
    # docstring) -- fail closed rather than silently evaluate whatever
    # happens to be checked out in place of `candidate_head`.
    current_head = _resolve(resolved_repo_root, "HEAD")
    if current_head != resolved_candidate_head:
        raise RevisionError(
            f"working tree HEAD ('{current_head}') does not match resolved "
            f"candidate_head ('{resolved_candidate_head}'); api.impacted() reads "
            "the working tree directly and cannot be evaluated safely against a "
            "candidate_head that is not actually checked out -- check out "
            "candidate_head explicitly before invoking check-drift"
        )
    if _working_tree_is_dirty(resolved_repo_root, head_register_relative, SCOPE_MANIFEST_SUBDIR, MARKER_RELATIVE_PATH):
        raise RevisionError(
            "working tree has an uncommitted, untracked or ignored change under "
            f"'{head_register_relative}', '{SCOPE_MANIFEST_SUBDIR}' or "
            f"'{MARKER_RELATIVE_PATH}'; api.impacted() reads the register and "
            "scope-manifests directly off disk via its own working-tree "
            f"discovery of '{MARKER_RELATIVE_PATH}', and cannot be evaluated "
            "safely against a dirty working tree, even when HEAD itself matches "
            "candidate_head -- commit or discard local changes before invoking "
            "check-drift"
        )

    dispositions, obligation_findings = _load_dispositions_at_revision(resolved_repo_root, resolved_candidate_head)
    applied_waivers: list[dict] = []

    for claim_id, disposition in list(dispositions.items()):
        if _disposition_is_malformed(disposition):
            obligation_findings.append(
                {
                    "check": "malformed_disposition",
                    "claim_id": claim_id,
                    "reason": (
                        "disposition missing reviewed_by/reviewed_date/claim_id, "
                        "has a disposition status other than acknowledged/waived, "
                        "or is waived with no waiver_scope"
                    ),
                }
            )

    change_records = build_change_records(resolved_repo_root, merge_base, resolved_candidate_head)
    try:
        impact_reports = api.impacted(str(resolved_repo_root), change_records)
    except InvalidChangeSpecError as exc:
        return DriftReport(merge_base=merge_base, base_ref=base_ref, candidate_head=resolved_candidate_head, error=str(exc))

    for report in impact_reports:
        claim_id = report["claim_id"]
        reference = report.get("reference") or {}
        # Finding B (prompt 013): the specific obligation type this
        # finding is -- "modified" if `_impacted_for_path_change` did
        # not say otherwise, preserving every pre-existing report shape
        # that never carried this field. A disposition entry can only
        # cover a finding whose obligation it actually names.
        expected_obligation = report.get("change_type", "modified")
        new_path = report.get("renamed_to")
        disposition = dispositions.get(claim_id)
        covered = False
        if disposition is not None and not _disposition_is_malformed(disposition):
            # Resolve the reference's own extracted path for blob
            # lookup, not the raw implementation[]/tests[] string.
            native = head_register.get(claim_id) or {}
            path = reference.get("value")
            for dep in extract_dependency_paths(native):
                if dep["value"] == path:
                    covered = _disposition_covers_path(
                        disposition, dep["path"], resolved_repo_root, merge_base, resolved_candidate_head,
                        expected_obligation=expected_obligation, new_path=new_path,
                    )
                    break
        if not covered:
            obligation_findings.append({**report, "disposition": "unresolved"})
        elif _disposition_is_waiver(disposition):
            applied_waivers.append({**report, "waiver_scope": disposition.get("waiver_scope")})

    # SS7.2's own direct compatibility_target diff -- deliberately NOT
    # routed through `api.impacted()`'s upstream case, whose own settled
    # exemption (design SS4, `test_upstream_already_current_no_manifest_
    # not_flagged`) is correct for a general API caller but too narrow
    # for this gate's own stricter default: AC26(b) requires flagging a
    # claim that is *already* re-pinned to the new value with no scope
    # manifest at all -- the exact shape `impacted()` intentionally lets
    # pass. Every claim actually party to an observed transition is
    # flagged here unconditionally, unless a disposition covers it.
    #
    # Grouped by (project, base_target), not iterated per individual
    # transition record -- finding E (prompt 013): when the SAME base
    # value diverges to more than one distinct head value across
    # different claims (claim A: 1.0->2.0, claim B: 1.0->3.0), a THIRD
    # claim still sitting at that shared base value (claim C: unchanged
    # at 1.0) cannot be told which of the two divergent targets it is
    # supposedly "not yet re-pinned" to -- iterating per-transition
    # previously raised one contradictory "not yet re-pinned to X"
    # finding per divergent transition for that same unmoved claim
    # (first to 2.0, then separately to 3.0), exactly the "impossible or
    # contradictory disposition requirement" this prompt requires fail
    # closed on instead. A claim whose OWN current value is itself one
    # of the observed divergent heads (A, B) is never ambiguous about
    # its own situation -- only the project-wide notion of "the" target
    # is -- so it is still resolved against its own specific transition.
    transitions_by_group: dict[tuple[str, str], list[str]] = {}
    for change in detect_upstream_changes(base_register, head_register):
        project = change["path"].partition(":")[2]
        transitions_by_group.setdefault((project, change["base"]), []).append(change["head"])

    for (project, base_target), head_targets in sorted(transitions_by_group.items()):
        distinct_heads = sorted(set(head_targets))
        ambiguous = len(distinct_heads) > 1
        for claim_id, native in sorted(head_register.items()):
            own_base_native = base_register.get(claim_id)
            # The claim's own *effective* project must match -- computed
            # with the SAME head-or-base fallback `detect_upstream_changes`
            # itself uses to name the transition's group, never head's
            # `project` field alone. Found by independent review of this
            # PR's own prompt-013 corrective round: a transition recorded
            # under `project` (resolved via that same fallback, because
            # `upstream.project` can itself be dropped at head alongside a
            # legitimate `compatibility_target` bump) was silently never
            # matched back here when a claim's head-side `upstream` block
            # no longer carried a `project` field -- the one claim that
            # transition was actually about was skipped from its own
            # group entirely, a silent pass with no finding at all,
            # contradicting this gate's own "every claim actually touched
            # by an observed transition requires a matching disposition,
            # full stop" rule. A real single-claim repro (no divergence
            # involved) reproduces it: `upstream: {project: hledger,
            # compatibility_target: "1.0"}` at merge_base, bumped to
            # `{compatibility_target: "5.0"}` (project key dropped) at
            # candidate_head.
            own_head_project = (native.get("upstream") or {}).get("project")
            own_base_project = (own_base_native.get("upstream") or {}).get("project") if own_base_native else None
            if (own_head_project or own_base_project) != project:
                continue
            # A claim is party to this group only if its own
            # base_register value is ALSO this group's own base -- not
            # merely "its current value happens to equal it." Found by
            # native Codex review of PR #12, commit 625054b.
            own_base_target = (own_base_native.get("upstream") or {}).get("compatibility_target") if own_base_native else None
            if own_base_target != base_target:
                continue
            current_target = (native.get("upstream") or {}).get("compatibility_target")

            if current_target == base_target:
                if ambiguous:
                    # The conflict is still an ordinary, dispositionable
                    # obligation -- not a permanent fail state. A
                    # disposition bound to one SPECIFIC (base, head) pair
                    # among the observed divergent targets still resolves
                    # it for this one claim; anything less specific does
                    # not, since it cannot say which divergent target it
                    # was actually reviewed against.
                    disposition = dispositions.get(claim_id)
                    resolved_via = None
                    if disposition is not None and not _disposition_is_malformed(disposition):
                        for candidate_target in distinct_heads:
                            if _disposition_covers_upstream(disposition, base_target, candidate_target):
                                resolved_via = candidate_target
                                break
                    if resolved_via is not None:
                        if _disposition_is_waiver(disposition):
                            applied_waivers.append(
                                {
                                    "claim_id": claim_id,
                                    "reference": {"field": "upstream", "value": f"upstream:{project}"},
                                    "waiver_scope": disposition.get("waiver_scope"),
                                }
                            )
                        continue
                    obligation_findings.append(
                        {
                            "check": "upstream_transition_conflict",
                            "claim_id": claim_id,
                            "reference": {"field": "upstream", "value": f"upstream:{project}"},
                            "observed_targets": distinct_heads,
                            "reason": (
                                f"project '{project}' diverged from {base_target} to multiple "
                                f"distinct targets ({', '.join(distinct_heads)}) among other claims "
                                "in this revision range; the expected target for a claim that has "
                                "not yet been re-pinned is ambiguous and cannot be inferred -- "
                                "resolve the divergence explicitly rather than guessing"
                            ),
                            "disposition": "unresolved",
                        }
                    )
                    continue
                head_target = distinct_heads[0]
            elif current_target in distinct_heads:
                head_target = current_target
            else:
                continue

            disposition = dispositions.get(claim_id)
            if (
                disposition is not None
                and not _disposition_is_malformed(disposition)
                and _disposition_covers_upstream(disposition, base_target, head_target)
            ):
                if _disposition_is_waiver(disposition):
                    applied_waivers.append(
                        {
                            "claim_id": claim_id,
                            "reference": {"field": "upstream", "value": f"upstream:{project}"},
                            "waiver_scope": disposition.get("waiver_scope"),
                        }
                    )
                continue
            reason = (
                f"upstream revision changed from {base_target} to {head_target}, claim not yet re-pinned"
                if current_target == base_target
                else f"upstream revision changed from {base_target} to {head_target}, claim re-pinned with no matching disposition on record"
            )
            obligation_findings.append(
                {
                    "check": "upstream_bump",
                    "claim_id": claim_id,
                    "reference": {"field": "upstream", "value": f"upstream:{project}"},
                    "reason": reason,
                    "disposition": "unresolved",
                }
            )

    for finding in obligation_diff(base_register, head_register):
        claim_id = finding["claim_id"]
        disposition = dispositions.get(claim_id)
        if finding["check"] == "removed_dependency" and disposition is not None and not _disposition_is_malformed(disposition):
            if _disposition_covers_path(
                disposition, finding["path"], resolved_repo_root, merge_base, resolved_candidate_head,
                expected_obligation="removed_dependency", expected_field=finding["field"],
            ):
                if _disposition_is_waiver(disposition):
                    applied_waivers.append({**finding, "waiver_scope": disposition.get("waiver_scope")})
                continue
        obligation_findings.append(finding)

    obligation_findings.extend(
        check_identity_changes(resolved_repo_root, merge_base, resolved_candidate_head, head_register_relative)
    )

    return DriftReport(
        merge_base=merge_base,
        base_ref=base_ref,
        candidate_head=resolved_candidate_head,
        mode=mode,
        integrity_findings=integrity_findings,
        obligation_findings=obligation_findings,
        applied_waivers=applied_waivers,
    )
