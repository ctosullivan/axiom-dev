"""Whole-register mechanical integrity checks.

Implements `planning/phase-02-stage-2.3-implementation-plan.md` SS5: each
function here operates on a `RegisterIndex` *as a whole* (cross-record
checks), which is why these live in their own module rather than
`native_adapter.py`, where every existing function examines one record at
a time. Every function returns a list of plain-dict diagnostics -- never
raises for an integrity violation -- so a caller (the `check-drift` CLI,
`cli.py`) can collect every finding across every check before deciding
whether to fail closed, rather than stopping at the first one.

None of these functions write to the register, infer semantic truth, or
promote a claim's `derived.status` -- they report mechanical facts about
the record set as it stands at one revision (or, for SS5.5.1's
normalisation, about one reference string), nothing more.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from .native_adapter import RegisterIndex, extract_dependency_paths

_LEGITIMATELY_EMPTY_KINDS = ("unsupported", "unexplained_mismatch")


def check_malformed_records(index: RegisterIndex) -> list[dict]:
    """SS5.0: expose `load_register`'s own `malformed_by_stem` as a named,
    independently callable integrity check, not only a side effect
    `get_native` partially surfaces for a direct lookup."""
    return [
        {
            "check": "malformed_record",
            "stem": stem,
            "reason": reason,
        }
        for stem, reason in sorted(index.malformed_by_stem.items())
    ]


def check_duplicate_ids(index: RegisterIndex) -> list[dict]:
    """SS5.1: expose `load_register`'s own `duplicate_ids` as a named,
    independently callable integrity check -- not a new scan."""
    return [
        {
            "check": "duplicate_id",
            "claim_id": claim_id,
            "paths": sorted(paths),
        }
        for claim_id, paths in sorted(index.duplicate_ids.items())
    ]


def check_source_revisions(index: RegisterIndex) -> list[dict]:
    """SS5.4: `upstream.compatibility_target` must be present and not the
    literal string "latest" for any record not `kind: unexplained_mismatch`
    (and not `kind: unsupported`, which `dev-docs/compat-register/schema.md`
    also permits to describe something not yet built with nothing further
    to pin -- both kinds share the "legitimately absent" exemption SS5.0's
    own placement table already applies to implementation[]/tests[])."""
    findings: list[dict] = []
    for claim_id, native in sorted(index.records.items()):
        kind = native.get("kind")
        # `upstream.project` must be a non-empty string *regardless of
        # `kind`*: naming which upstream a claim is about is
        # definitional, not a pin that an `unsupported`/
        # `unexplained_mismatch` claim could legitimately have nothing
        # yet to record (that exemption -- below -- is specific to
        # `compatibility_target`, never extended to `project` itself).
        # A malformed value here (e.g. `project: 42`) does not crash
        # anything downstream (`load_register` already rejects a
        # non-mapping `upstream` block entirely), but
        # `detect_upstream_changes` (drift.py) round-trips `project`
        # through string interpolation for its own findings while
        # `run_check_drift`'s per-claim matching compares the native,
        # un-interpolated value -- a non-string project silently
        # mismatches the two and the claim is skipped from its own
        # transition's group, with no finding raised anywhere at all.
        # Found during the prompt-014 malformed-input regression
        # matrix, with a real `upstream.project: 42` fixture; placing
        # this check inside the `kind`-exemption below (the first
        # version of this fix) reopened the exact same silent-skip gap
        # for `kind: unsupported`/`unexplained_mismatch` claims --
        # found by independent review of this same corrective commit.
        project = (native.get("upstream") or {}).get("project")
        if not project or not isinstance(project, str):
            reason = (
                "upstream.project is missing" if not project
                else f"upstream.project is not a string (got {type(project).__name__}: {project!r})"
            )
            findings.append({"check": "source_revision", "claim_id": claim_id, "reason": reason})

        if kind in _LEGITIMATELY_EMPTY_KINDS:
            continue
        target = (native.get("upstream") or {}).get("compatibility_target")
        if not target or not isinstance(target, str) or target == "latest":
            if not target:
                reason = "upstream.compatibility_target is missing"
            elif not isinstance(target, str):
                # A YAML-parsed non-string value (e.g. an unquoted
                # 1.52 parsed as a float) is truthy and never equals
                # the literal string "latest", so it would otherwise
                # silently pass this check -- found by independent
                # review of PR A (axiom-dev PR #12).
                reason = f"upstream.compatibility_target is not a string (got {type(target).__name__}: {target!r})"
            else:
                reason = "upstream.compatibility_target is the literal string latest"
            findings.append({"check": "source_revision", "claim_id": claim_id, "reason": reason})
    return findings


def check_dangling_relationships(index: RegisterIndex) -> list[dict]:
    """SS5.2: `resolved_into`/`resolves` scanned in both directions, plus
    explicit `related:` links checked for existence only (no reciprocal
    requirement -- `related` is an explicit, one-directional annotation,
    design SS4, not a supersession pair)."""
    findings: list[dict] = []
    records = index.records

    for claim_id, native in sorted(records.items()):
        resolved_into = native.get("resolved_into")
        if resolved_into and not isinstance(resolved_into, str):
            # Valid YAML such as `resolved_into: [B]` or a mapping is
            # truthy, so `records.get(resolved_into)` below would hash
            # an unhashable value and raise an uncaught TypeError
            # instead of being reported -- found by native Codex review
            # of this PR's own prompt-013 corrective round (commit
            # 7bdc6a2), with a real `resolved_into: [B]` fixture.
            findings.append(
                {
                    "check": "dangling_relationship",
                    "direction": "resolved_into",
                    "claim_id": claim_id,
                    "target": resolved_into,
                    "reason": f"resolved_into is not a string (got {type(resolved_into).__name__}: {resolved_into!r})",
                }
            )
        elif resolved_into:
            target = records.get(resolved_into)
            if target is None:
                findings.append(
                    {
                        "check": "dangling_relationship",
                        "direction": "resolved_into",
                        "claim_id": claim_id,
                        "target": resolved_into,
                        "reason": f"resolved_into target '{resolved_into}' does not exist",
                    }
                )
            elif target.get("resolves") != claim_id:
                findings.append(
                    {
                        "check": "dangling_relationship",
                        "direction": "resolved_into",
                        "claim_id": claim_id,
                        "target": resolved_into,
                        "reason": (
                            f"'{resolved_into}' exists but its own resolves field "
                            f"does not name '{claim_id}' back"
                        ),
                    }
                )

        resolves = native.get("resolves")
        if resolves and not isinstance(resolves, str):
            findings.append(
                {
                    "check": "dangling_relationship",
                    "direction": "resolves",
                    "claim_id": claim_id,
                    "target": resolves,
                    "reason": f"resolves is not a string (got {type(resolves).__name__}: {resolves!r})",
                }
            )
        elif resolves:
            target = records.get(resolves)
            if target is None:
                findings.append(
                    {
                        "check": "dangling_relationship",
                        "direction": "resolves",
                        "claim_id": claim_id,
                        "target": resolves,
                        "reason": f"resolves target '{resolves}' does not exist",
                    }
                )
            elif target.get("resolved_into") != claim_id:
                findings.append(
                    {
                        "check": "dangling_relationship",
                        "direction": "resolves",
                        "claim_id": claim_id,
                        "target": resolves,
                        "reason": (
                            f"'{resolves}' exists but its own resolved_into field "
                            f"does not name '{claim_id}' back"
                        ),
                    }
                )

        related_field = native.get("related")
        if related_field is not None and not isinstance(related_field, list):
            # Same class as resolved_into/resolves above: `related: 42`
            # is truthy, so `for x in 42 or []` raised an uncaught
            # TypeError instead of being reported -- found during the
            # prompt-014 malformed-input regression matrix, with a real
            # `related: 42` fixture.
            findings.append(
                {
                    "check": "dangling_relationship",
                    "direction": "related",
                    "claim_id": claim_id,
                    "target": related_field,
                    "reason": f"related is not a list (got {type(related_field).__name__}: {related_field!r})",
                }
            )
        else:
            for related_id in related_field or []:
                if not isinstance(related_id, str):
                    continue
                if related_id not in records:
                    findings.append(
                        {
                            "check": "dangling_relationship",
                            "direction": "related",
                            "claim_id": claim_id,
                            "target": related_id,
                            "reason": f"related target '{related_id}' does not exist",
                        }
                    )

    return findings


def _git_path_exists_at_revision(repo_root: Path, revision: str, path: str) -> bool:
    """True if `path` exists **as a file** (a Git blob) in the tree at
    `revision` -- a revision-aware read, never a bare filesystem check,
    so a historical `pinned_at` reference can be validated against its
    own stated revision rather than whatever happens to be checked out.

    **`git cat-file -t`, not `-e`, and the result must be `blob`**
    (finding, prompt 014): `-e` only answers "does any object exist at
    this path," which is also true for a directory (a Git tree object)
    -- a bare-path-plus-commentary reference naming a directory (e.g.
    `implementation: [pkg]`, SS5.5.1's own fallback shape, no
    structured `path<sep>qualifier` separator present) previously
    passed this check and was never reported as unresolved, even
    though `impacted()`'s own path-change matching and the drift
    gate's obligation diff both compare the extracted path against
    individual file paths from a Git diff, never a directory -- a
    change to any file inside that directory produced **zero
    findings anywhere**, for as long as the reference kept naming the
    directory itself rather than a file within it. The implementation
    plan's own §5.5.1 requires the fallback token to name an existing
    *file*, not merely any existing Git object. Found by native Codex
    review of this PR's own prompt-014 corrective commit, with a real
    `implementation: [pkg]` fixture confirming the bypass."""
    try:
        result = subprocess.run(
            ["git", "cat-file", "-t", f"{revision}:{path}"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    return result.returncode == 0 and result.stdout.strip() == "blob"


def check_unresolved_references(
    index: RegisterIndex, repo_root: Path, consumer_revision: str
) -> list[dict]:
    """SS5.3, made unconditional this stage: a local reference that fails
    both the structured shape (SS3f) and SS5.5.1's normalisation fallback,
    OR whose resolved path does not exist at the relevant revision, is a
    mechanical integrity failure -- independent of whether `api.impacted()`
    separately flags anything for the same change set.

    Uses `native_adapter.extract_dependency_paths` -- the **same**
    extraction `api.impacted()` and the drift gate's own obligation diff
    use -- so a reference that resolves for one purpose resolves
    identically for all of them; a second, divergent extraction here could
    silently produce a different, incorrect answer than the rest of the
    system agrees on.

    Revision selection per reference, per SS5.3's own rule: an
    `implementation[]`/`tests[]` entry, or an `evidence[].ref` with no
    `pinned_at`, is checked against `consumer_revision`; an `evidence[].ref`
    **with** an explicit `pinned_at` is checked against that revision
    instead.
    """
    findings: list[dict] = []

    for claim_id, native in sorted(index.records.items()):
        resolved = extract_dependency_paths(native)
        resolved_fields = {(r["field"], r["value"]) for r in resolved}

        # Entries that extract_dependency_paths silently omitted (no path
        # at all, under either the structured shape or the SS5.5.1
        # fallback) are unresolved references in their own right. A
        # non-string entry (e.g. valid YAML `implementation: [{}]`) must
        # be checked for string-ness *before* the membership test below
        # -- `in resolved_fields` hashes the tuple, and an unhashable
        # entry (a dict or list) raised an uncaught TypeError instead of
        # being reported as unresolved. Found by native Codex review of
        # PR #12, commit 38d6ccc, with a real `implementation: [{}]`
        # fixture that crashed the whole gate instead of producing this
        # finding. `not isinstance(...)` short-circuits the `or` before
        # the membership test ever runs on a non-string entry.
        # The enclosing field itself must be a list before iterating --
        # valid YAML such as `implementation: 42` is truthy (`42 or []`
        # evaluates to `42`), so iterating it directly raised an
        # uncaught TypeError instead of being reported. Found by native
        # Codex review of this PR's own prompt-013 corrective round
        # (commit fa0e719), with a real `implementation: 42` fixture.
        implementation = native.get("implementation")
        if implementation is not None and not isinstance(implementation, list):
            findings.append(_unresolved("implementation", implementation, claim_id,
                                         f"implementation is not a list (got {type(implementation).__name__})"))
        else:
            for entry in implementation or []:
                if not isinstance(entry, str) or ("implementation", entry) not in resolved_fields:
                    findings.append(_unresolved("implementation", entry, claim_id,
                                                 "does not parse into a path, even under the SS5.5.1 fallback"))
        tests = native.get("tests")
        if tests is not None and not isinstance(tests, list):
            findings.append(_unresolved("tests", tests, claim_id,
                                         f"tests is not a list (got {type(tests).__name__})"))
        else:
            for entry in tests or []:
                if not isinstance(entry, str) or ("tests", entry) not in resolved_fields:
                    findings.append(_unresolved("tests", entry, claim_id,
                                                 "does not parse into a path, even under the SS5.5.1 fallback"))

        # The enclosing `evidence` field itself must be a list before
        # trusting `extract_dependency_paths` to have covered it -- that
        # function silently treats a non-list `evidence` the same as an
        # absent one (`evidence if isinstance(evidence, list) else []`,
        # by design: it never raises for any input shape), so a
        # malformed `evidence: 42` produced no finding anywhere,
        # identically to the `implementation`/`tests` gap this same
        # function already closes above. Found by native Codex review
        # of this PR's own final head, commit 9555117 (prompt 015).
        evidence = native.get("evidence")
        if evidence is not None and not isinstance(evidence, list):
            findings.append(_unresolved("evidence", evidence, claim_id,
                                         f"evidence is not a list (got {type(evidence).__name__})"))

        for dep in resolved:
            revision = dep["pinned_at"] if dep["pinned_at"] else consumer_revision
            if not _git_path_exists_at_revision(repo_root, revision, dep["path"]):
                findings.append(
                    _unresolved(
                        dep["field"], dep["value"], claim_id,
                        f"resolved path '{dep['path']}' does not exist at revision '{revision}'",
                    )
                )

    return findings


def _unresolved(field_name: str, value, claim_id: str, reason: str) -> dict:
    return {
        "check": "unresolved_reference",
        "claim_id": claim_id,
        "field": field_name,
        "value": value,
        "reason": reason,
    }
