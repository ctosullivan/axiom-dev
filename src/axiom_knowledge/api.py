"""The actual get()/find() library functions, plus task-boundary helpers.

Ties discovery + native_adapter + scope_manifest + events together.
Implements `planning/phase-02-knowledge-api-design.md` SS4's `get`/`find`
read-only operations against Ledgerkit's compat-register, per
`planning/phase-02-stage-2.2-plan.md` SS2a/SS3.

`native` in the returned dict is the parsed YAML record exactly as read,
verbatim -- including real nested structure such as `ledgerkit.relationship`
or `upstream.compatibility_target` -- not a flattened re-shaping of it; SS3a's
own illustration flattens `relationship` to top level for readability in
prose, but "every other field exactly as read, unmodified" is satisfied
most faithfully by never transforming the native block at all.

`diagnostics.unresolved_references` is this implementation's own top-level
placement for SS3f's shape-only reference diagnostic -- distinct from both
`native` (never annotated) and `derived` (a status judgement, not a
data-quality note) -- a placement choice made here, not dictated verbatim
by the design illustration, and left for review.
"""
from __future__ import annotations

from pathlib import Path

import yaml

from . import events
from .discovery import discover_register_root, discover_repo_root
from .errors import InvalidChangeSpecError, InvalidQueryError
from .native_adapter import (
    extract_dependency_paths,
    extract_unresolved_references,
    get_native,
    load_register,
    translate,
)
from .scope_manifest import SCOPE_MANIFEST_SUBDIR, evaluate_scope_manifest

_FIND_FIELDS = ("area", "kind", "status")


def _record_to_result(repo_root: Path, claim_id: str, native: dict) -> dict:
    compatibility_target = (native.get("upstream") or {}).get("compatibility_target")
    status = native.get("status")

    scope_outcome = None
    if status in ("verified", "final"):
        scope_outcome = evaluate_scope_manifest(repo_root, claim_id, compatibility_target)

    derived = translate(native, scope_outcome)

    return {
        "id": claim_id,
        "native": dict(native),
        "derived": {
            "status": derived.status,
            "status_basis": derived.status_basis,
            "mapping_result": derived.mapping_result,
            "mapping_scope": derived.mapping_scope,
            "scope": derived.scope,
            "reviewer": derived.reviewer,
            "translation_gap": derived.translation_gap,
        },
        "evidence": list(native.get("evidence") or []),
        "related": {
            "resolved_into": native.get("resolved_into"),
            "resolves": native.get("resolves"),
        },
        "diagnostics": {
            "unresolved_references": extract_unresolved_references(native),
        },
    }


def get(repo_root: str | None, claim_id: str, task_id: str | None = None) -> dict:
    """get(id) -> Claim, per knowledge-api-design.md SS4.

    Raises RepositoryNotFoundError, RegisterNotFoundError, NotFoundError or
    MalformedError -- never returns a silently-wrong or empty result.
    """
    resolved_repo_root = discover_repo_root(repo_root)
    register_root = discover_register_root(resolved_repo_root)
    index = load_register(register_root)

    try:
        native = get_native(index, claim_id)
    except Exception as exc:
        events.log_event(
            resolved_repo_root,
            "knowledge_get",
            task_id=task_id,
            knowledge_id=claim_id,
            operation="get",
            result="error",
            error_class=type(exc).__name__,
            evidence_class="direct",
        )
        raise

    result = _record_to_result(resolved_repo_root, claim_id, native)
    events.log_event(
        resolved_repo_root,
        "knowledge_get",
        task_id=task_id,
        knowledge_id=claim_id,
        operation="get",
        result="ok",
        evidence_class="direct",
    )
    return result


def _parse_find_query(query: str) -> tuple[str | None, str]:
    """Returns (field, value). field is None for a plain substring/exact-ID
    query. Raises InvalidQueryError for reserved-character misuse."""
    if query == "":
        raise InvalidQueryError("empty query string")

    if ":" not in query:
        return None, query

    field_name, _, value = query.partition(":")
    if field_name == "":
        raise InvalidQueryError(f"query '{query}' has an empty field name before ':'")
    if field_name not in _FIND_FIELDS:
        raise InvalidQueryError(
            f"query '{query}' names field '{field_name}', which is not one of "
            f"{_FIND_FIELDS}"
        )
    if value == "":
        raise InvalidQueryError(f"query '{query}' has an empty value after ':'")
    return field_name, value


def find(repo_root: str | None, query: str, task_id: str | None = None) -> list[dict]:
    """find(query) -> list[Claim], deterministic, per knowledge-api-design.md SS4.

    Raises RepositoryNotFoundError, RegisterNotFoundError or InvalidQueryError.
    An empty result ([]) is a valid, non-error return.
    """
    resolved_repo_root = discover_repo_root(repo_root)
    register_root = discover_register_root(resolved_repo_root)
    index = load_register(register_root)

    try:
        field_name, value = _parse_find_query(query)
    except InvalidQueryError:
        events.log_event(
            resolved_repo_root,
            "knowledge_find",
            task_id=task_id,
            operation="find",
            result="error",
            error_class="InvalidQueryError",
            evidence_class="direct",
        )
        raise

    matched_ids: list[str] = []
    if field_name is None:
        if value in index.records:
            matched_ids = [value]
        else:
            lowered = value.lower()
            matched_ids = [
                claim_id
                for claim_id, native in index.records.items()
                if lowered in str(native.get("area", "")).lower()
            ]
    else:
        matched_ids = [
            claim_id
            for claim_id, native in index.records.items()
            if str(native.get(field_name)) == value
        ]

    matched_ids.sort()
    results = [
        _record_to_result(resolved_repo_root, claim_id, index.records[claim_id])
        for claim_id in matched_ids
    ]

    events.log_event(
        resolved_repo_root,
        "knowledge_find",
        task_id=task_id,
        operation="find",
        result="ok",
        evidence_class="direct",
        result_count=len(matched_ids),
        returned_claim_ids=list(matched_ids),
    )
    return results


def task_start(repo_root: str | None, task_id: str) -> None:
    resolved_repo_root = discover_repo_root(repo_root)
    events.log_event(resolved_repo_root, "task_start", task_id=task_id, result="ok", evidence_class="direct")


def task_accepted(repo_root: str | None, task_id: str) -> None:
    resolved_repo_root = discover_repo_root(repo_root)
    events.log_event(resolved_repo_root, "task_accepted", task_id=task_id, result="ok", evidence_class="reviewed")


def related(repo_root: str | None, claim_id: str, task_id: str | None = None) -> list[dict]:
    """related(id) -> list[Claim], per knowledge-api-design.md SS4: follows
    only explicit `related`/`resolved_into`/`resolves` links on the record
    itself -- no inferred graph, no transitive closure.

    Raises RepositoryNotFoundError, RegisterNotFoundError, NotFoundError or
    MalformedError for `claim_id` itself, exactly like get(). A dangling
    linked id (points at something that no longer exists) is returned as
    part of the result with `dangling: true`, never silently dropped.
    """
    resolved_repo_root = discover_repo_root(repo_root)
    register_root = discover_register_root(resolved_repo_root)
    index = load_register(register_root)

    try:
        native = get_native(index, claim_id)
    except Exception as exc:
        events.log_event(
            resolved_repo_root, "knowledge_related", task_id=task_id,
            knowledge_id=claim_id, operation="related", result="error",
            error_class=type(exc).__name__, evidence_class="direct",
        )
        raise

    linked_ids: list[str] = []
    related_field = native.get("related")
    # A malformed enclosing `related` field (e.g. `related: 42`) is truthy,
    # so `for x in 42 or []` raised an uncaught TypeError instead of simply
    # yielding no linked ids -- found during the prompt-014 malformed-input
    # regression matrix. Reporting the malformed shape is
    # check_dangling_relationships's job, not this read-only API's.
    for related_id in related_field if isinstance(related_field, list) else []:
        if isinstance(related_id, str):
            linked_ids.append(related_id)
    for field_name in ("resolved_into", "resolves"):
        value = native.get(field_name)
        if isinstance(value, str):
            linked_ids.append(value)

    results: list[dict] = []
    for linked_id in linked_ids:
        if linked_id in index.records:
            entry = _record_to_result(resolved_repo_root, linked_id, index.records[linked_id])
            entry["dangling"] = False
            results.append(entry)
        else:
            results.append({"id": linked_id, "dangling": True})

    events.log_event(
        resolved_repo_root, "knowledge_related", task_id=task_id,
        knowledge_id=claim_id, operation="related", result="ok",
        evidence_class="direct", result_count=len(results),
    )
    return results


def _validate_change(change: dict) -> None:
    if "base" not in change or "head" not in change:
        raise InvalidChangeSpecError(f"change record missing 'base' or 'head': {change!r}")
    if change.get("change_type") == "renamed" and not change.get("old_path"):
        raise InvalidChangeSpecError(
            f"change record with change_type 'renamed' missing 'old_path': {change!r}"
        )


def _read_scope_manifest_source_pin(repo_root: Path, claim_id: str) -> tuple[bool, str | None]:
    """Returns (manifest_exists, source_pin) -- a direct, raw read, not the
    full five-check gate `evaluate_scope_manifest` applies, since SS4's
    upstream two-case rule needs to know "what does the manifest's own
    source_pin currently say", independent of whether the manifest would
    also pass or conflict under SS3b.1's own stricter semantics."""
    path = repo_root / SCOPE_MANIFEST_SUBDIR / f"{claim_id}.yaml"
    if not path.is_file():
        return False, None
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError:
        return False, None
    if not isinstance(raw, dict):
        return False, None
    return True, raw.get("source_pin")


def _impacted_for_path_change(index, change: dict) -> list[dict]:
    reports: list[dict] = []
    change_type = change.get("change_type")
    path = change.get("path")
    old_path = change.get("old_path")

    if change_type == "added":
        return reports  # never produces an impact entry on its own

    target_path = old_path if change_type == "renamed" else path

    for claim_id, native in sorted(index.records.items()):
        for dep in extract_dependency_paths(native):
            if dep["path"] != target_path:
                continue
            if change_type == "deleted":
                reason = "source deleted"
            elif change_type == "renamed":
                reason = f"source renamed to {path}"
            else:  # modified
                reason = f"referenced {dep['field']} entry's source was modified"
            report = {
                "claim_id": claim_id,
                "possible_impact": True,
                "reference": {"field": dep["field"], "value": dep["value"]},
                "reason": reason,
                # Additive fields, never read by get()/find()'s own
                # consumers: `check-drift` (drift.py) uses these to bind
                # a disposition to the specific obligation type a change
                # actually is, including a rename's own destination
                # identity -- finding B, prompt 013.
                "change_type": change_type,
            }
            if change_type == "renamed":
                report["renamed_to"] = path
            reports.append(report)
            break  # one report per claim per change record is enough
    return reports


def _impacted_for_upstream_change(repo_root: Path, index, change: dict) -> list[dict]:
    reports: list[dict] = []
    if change.get("change_type") != "modified":
        return reports
    project = change.get("path", "").partition(":")[2]
    base, head = change.get("base"), change.get("head")

    for claim_id, native in sorted(index.records.items()):
        upstream = native.get("upstream") or {}
        if upstream.get("project") != project:
            continue
        current_target = upstream.get("compatibility_target")

        if current_target == base:
            reports.append(
                {
                    "claim_id": claim_id,
                    "possible_impact": True,
                    "reference": {"field": "upstream", "value": f"upstream:{project}"},
                    "reason": f"upstream revision changed from {base} to {head}, claim not yet re-pinned",
                }
            )
            continue

        if current_target == head:
            manifest_exists, source_pin = _read_scope_manifest_source_pin(repo_root, claim_id)
            if manifest_exists and source_pin != head:
                reports.append(
                    {
                        "claim_id": claim_id,
                        "possible_impact": True,
                        "reference": {"field": "upstream", "value": f"upstream:{project}"},
                        "reason": (
                            f"claim re-pinned to {head}, scope manifest still references {source_pin}"
                        ),
                    }
                )
            # else: head-pinned with no manifest, or a current manifest --
            # not flagged, the one genuinely unflagged sub-case.

    return reports


def impacted(repo_root: str | None, changes: list[dict], task_id: str | None = None) -> list[dict]:
    """impacted(changes) -> list[ImpactReport], per
    knowledge-api-design.md SS4: takes Git-derived change records, never
    recomputes change detection itself. Raises InvalidChangeSpecError for
    a structurally malformed change record (missing base/head, or
    change_type 'renamed' missing old_path) -- a caller's request defect,
    distinct from every legitimate-change case below, none of which raise.

    Never sets or implies a status change -- this is a worklist for a
    human/independent reviewer, not a verdict in either direction. An
    unaffected claim is absent from the result entirely, never returned
    with `possible_impact: false`.
    """
    resolved_repo_root = discover_repo_root(repo_root)
    register_root = discover_register_root(resolved_repo_root)
    index = load_register(register_root)

    try:
        for change in changes:
            _validate_change(change)
    except InvalidChangeSpecError:
        events.log_event(
            resolved_repo_root, "knowledge_impacted", task_id=task_id,
            operation="impacted", result="error",
            error_class="InvalidChangeSpecError", evidence_class="direct",
        )
        raise

    reports: list[dict] = []
    for change in changes:
        path = change.get("path", "")
        if path.startswith("upstream:"):
            reports.extend(_impacted_for_upstream_change(resolved_repo_root, index, change))
        else:
            reports.extend(_impacted_for_path_change(index, change))

    events.log_event(
        resolved_repo_root, "knowledge_impacted", task_id=task_id,
        operation="impacted", result="ok", evidence_class="direct",
        result_count=len(reports),
    )
    return reports
