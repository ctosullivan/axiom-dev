"""Shared test fixtures for axiom_knowledge's test suites.

Not itself a test module (deliberately not named test_*.py, so
`unittest discover` never collects it as one). Builds small, synthetic,
git-backed repositories shaped like Ledgerkit's real
dev-docs/compat-register/ schema -- never a live Ledgerkit checkout, per
`planning/phase-02-stage-2.2-plan.md` SS2a's explicit "needs no live
Ledgerkit checkout" requirement.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import yaml

DEFAULT_REGISTER_RELATIVE = "dev-docs/compat-register"


def _run_git(repo_root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=repo_root,
        check=True,
        capture_output=True,
        text=True,
        env={
            "GIT_AUTHOR_NAME": "test",
            "GIT_AUTHOR_EMAIL": "test@example.invalid",
            "GIT_COMMITTER_NAME": "test",
            "GIT_COMMITTER_EMAIL": "test@example.invalid",
            "HOME": str(repo_root),
            "PATH": "/usr/bin:/bin",
        },
    )
    return result.stdout.strip()


def run_git(repo_root: Path, *args: str) -> str:
    """Public alias of `_run_git`, for a test that needs a raw Git
    operation (branch/checkout/merge/rebase/commit) this module has no
    dedicated fixture helper for."""
    return _run_git(repo_root, *args)


def make_repo(
    tmp_path: Path,
    register_relative: str | None = DEFAULT_REGISTER_RELATIVE,
    init_git: bool = True,
) -> Path:
    """Create a minimal Axiom-adopted repository: knowledge/README.md (the
    discovery marker, optionally naming a register: directive) plus the
    register directory itself."""
    repo_root = tmp_path / "repo"
    (repo_root / "knowledge").mkdir(parents=True)

    marker_lines = ["# Knowledge marker\n"]
    if register_relative is not None:
        marker_lines.append(f"register: {register_relative}\n")
    (repo_root / "knowledge" / "README.md").write_text("".join(marker_lines), encoding="utf-8")

    register_dir = repo_root / (register_relative or "knowledge/claims")
    register_dir.mkdir(parents=True, exist_ok=True)

    if init_git:
        _run_git(repo_root, "init", "-q")
        _run_git(repo_root, "add", "-A")
        _run_git(repo_root, "commit", "-q", "-m", "init")

    return repo_root


def write_claim(
    repo_root: Path,
    claim_id: str,
    *,
    register_relative: str = DEFAULT_REGISTER_RELATIVE,
    area: str = "parser.example",
    kind: str = "compatible",
    relationship: str | None = "equivalent",
    compatibility_target: str | None = "1.52.4",
    status: str = "proposed",
    verified_by: str | None = None,
    verified_date: str | None = None,
    evidence: list | None = None,
    implementation: list | None = None,
    tests: list | None = None,
    related: list | None = None,
    resolved_into: str | None = None,
    resolves: str | None = None,
    reason: str = "Synthetic fixture claim for axiom_knowledge's own tests.",
    commit: bool = True,
    filename: str | None = None,
) -> Path:
    """Write one synthetic claim file, shaped exactly like a real
    compat-register entry (schema.md). `filename` lets a caller write two
    distinct files declaring the same `claim_id` (the duplicate-ID
    fixture) -- defaults to `claim_id` itself, matching the real schema's
    "filename matches id" convention for every other case."""
    record: dict = {
        "id": claim_id,
        "area": area,
        "kind": kind,
        "upstream": {"project": "hledger", "compatibility_target": compatibility_target}
        if compatibility_target is not None
        else {"project": "hledger"},
        "ledgerkit": {"relationship": relationship} if relationship is not None else {},
        "compatibility": {
            "upstream_syntax_preserved": True,
            "extension_requires_explicit_syntax": "n/a",
        },
        "reason": reason,
        "implementation": implementation if implementation is not None else ["pkg/mod.py:function"],
        "tests": tests if tests is not None else ["tests/test_mod.py::TestClass::test_case"],
        "evidence": evidence if evidence is not None else [
            {"kind": "manual", "ref": "https://example.invalid/spec", "pinned_at": compatibility_target}
        ],
        "status": status,
        "verified_by": verified_by,
        "verified_date": verified_date,
    }
    if related is not None:
        record["related"] = related
    if resolved_into is not None:
        record["resolved_into"] = resolved_into
    if resolves is not None:
        record["resolves"] = resolves

    register_dir = repo_root / register_relative
    register_dir.mkdir(parents=True, exist_ok=True)
    path = register_dir / f"{filename if filename is not None else claim_id}.yaml"
    path.write_text(yaml.safe_dump(record, sort_keys=False), encoding="utf-8")

    if commit:
        _run_git(repo_root, "add", "-A")
        _run_git(repo_root, "commit", "-q", "-m", f"add {path.stem}")

    return path


def write_duplicate_claim(repo_root: Path, claim_id: str, **kwargs) -> tuple[Path, Path]:
    """SS5's fixture 1: two distinct files both declaring the same id."""
    first = write_claim(repo_root, claim_id, filename=f"{claim_id}-a", **kwargs)
    second = write_claim(repo_root, claim_id, filename=f"{claim_id}-b", **kwargs)
    return first, second


def write_malformed_record(repo_root: Path, stem: str, *, register_relative: str = DEFAULT_REGISTER_RELATIVE) -> Path:
    """SS5.0's fixture 7: a register file with invalid YAML content,
    written directly (never through `write_claim`, which always produces
    well-formed YAML)."""
    register_dir = repo_root / register_relative
    register_dir.mkdir(parents=True, exist_ok=True)
    path = register_dir / f"{stem}.yaml"
    path.write_text("id: [this is not a valid mapping\n", encoding="utf-8")
    _run_git(repo_root, "add", "-A")
    _run_git(repo_root, "commit", "-q", "-m", f"add malformed {stem}")
    return path


def write_disposition(
    repo_root: Path,
    claim_id: str,
    *,
    reviewed_by: str | None = "independent-reviewer",
    reviewed_date: str | None = "2026-12-13",
    disposition: str = "acknowledged",
    acknowledged_paths: list | None = None,
    acknowledged_upstream_transition: dict | None = None,
    waiver_scope: str | None = "reviewed and explicitly waived for this fixture",
    commit: bool = True,
) -> Path:
    """Write one `knowledge/impact-dispositions/<claim_id>.yaml` sidecar,
    per `planning/phase-02-stage-2.3-implementation-plan.md` SS7.3's
    content-hash binding rule -- `acknowledged_paths` entries carry real
    Git blob hashes (`git rev-parse <rev>:<path>`), never commit SHAs.
    `waiver_scope` defaults to a non-empty placeholder so a caller
    testing `disposition="waived"` without otherwise caring about this
    field doesn't accidentally also exercise the "missing waiver_scope"
    malformed case; pass `waiver_scope=None` explicitly to test that."""
    record: dict = {"claim_id": claim_id, "disposition": disposition}
    if reviewed_by is not None:
        record["reviewed_by"] = reviewed_by
    if reviewed_date is not None:
        record["reviewed_date"] = reviewed_date
    if acknowledged_paths is not None:
        record["acknowledged_paths"] = acknowledged_paths
    if acknowledged_upstream_transition is not None:
        record["acknowledged_upstream_transition"] = acknowledged_upstream_transition
    if disposition == "waived" and waiver_scope is not None:
        record["waiver_scope"] = waiver_scope

    directory = repo_root / "knowledge" / "impact-dispositions"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{claim_id}.yaml"
    path.write_text(yaml.safe_dump(record, sort_keys=False), encoding="utf-8")

    if commit:
        _run_git(repo_root, "add", "-A")
        _run_git(repo_root, "commit", "-q", "-m", f"add disposition for {claim_id}")

    return path


def git_blob(repo_root: Path, revision: str, path: str) -> str:
    """The real Git blob hash for `path` at `revision` -- what every
    disposition fixture's `reviewed_before_blob`/`reviewed_after_blob`
    must use (SS7.3), never a commit SHA."""
    result = subprocess.run(
        ["git", "rev-parse", f"{revision}:{path}"],
        cwd=repo_root, check=True, capture_output=True, text=True,
    )
    return result.stdout.strip()


def git_rev_parse(repo_root: Path, revision: str) -> str:
    result = subprocess.run(
        ["git", "rev-parse", revision],
        cwd=repo_root, check=True, capture_output=True, text=True,
    )
    return result.stdout.strip()


def write_scope_manifest(
    repo_root: Path,
    claim_id: str,
    *,
    manifest_claim_id: str | None = None,
    scope: str | None = "Synthetic reviewed scope statement for this claim.",
    source_pin: str | None = "1.52.4",
    reviewed_by: str | None = "independent-reviewer",
    reviewed_date: str | None = "2026-11-25",
    tracked: bool = True,
) -> Path:
    """Write one scope manifest, shaped per knowledge-api-design.md SS3b.1."""
    manifest: dict = {}
    if manifest_claim_id is not None or claim_id is not None:
        manifest["claim_id"] = manifest_claim_id if manifest_claim_id is not None else claim_id
    if scope is not None:
        manifest["scope"] = scope
    if source_pin is not None:
        manifest["source_pin"] = source_pin
    if reviewed_by is not None:
        manifest["reviewed_by"] = reviewed_by
    if reviewed_date is not None:
        manifest["reviewed_date"] = reviewed_date

    manifest_dir = repo_root / "knowledge" / "scope-manifests"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    path = manifest_dir / f"{claim_id}.yaml"
    path.write_text(yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8")

    if tracked:
        _run_git(repo_root, "add", "-A")
        _run_git(repo_root, "commit", "-q", "-m", f"add scope manifest for {claim_id}")

    return path
