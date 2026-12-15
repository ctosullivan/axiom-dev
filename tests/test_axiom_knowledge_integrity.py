"""Whole-register integrity checks -- the required set from
`planning/phase-02-stage-2.3-implementation-plan.md` SS5, acceptance
criteria AC1-AC4, AC19-AC20, AC29-AC31, AC34-AC36, AC44-AC45.

Run with:
    PYTHONPATH=src python3 -m unittest discover -s tests -v
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, "tests")
import axiom_knowledge_support as sup  # noqa: E402

from axiom_knowledge import integrity  # noqa: E402
from axiom_knowledge.native_adapter import load_register  # noqa: E402


def _run_git(repo_root: Path, *args: str) -> str:
    import subprocess

    result = subprocess.run(
        ["git", *args], cwd=repo_root, check=True, capture_output=True, text=True,
        env={
            "GIT_AUTHOR_NAME": "test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
            "GIT_COMMITTER_NAME": "test", "GIT_COMMITTER_EMAIL": "test@example.invalid",
            "HOME": str(repo_root), "PATH": "/usr/bin:/bin",
        },
    )
    return result.stdout.strip()


class IntegrityTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)
        self.repo = sup.make_repo(self.tmp_path)
        self.register_root = self.repo / sup.DEFAULT_REGISTER_RELATIVE

    def load(self):
        return load_register(self.register_root)


class DuplicateIdTests(IntegrityTestCase):
    def test_duplicate_id_flagged_naming_both_paths(self):
        a, b = sup.write_duplicate_claim(self.repo, "LK-COMPAT-X-001")
        findings = integrity.check_duplicate_ids(self.load())
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["claim_id"], "LK-COMPAT-X-001")
        self.assertCountEqual(findings[0]["paths"], [str(a), str(b)])

    def test_no_duplicate_no_finding(self):
        sup.write_claim(self.repo, "LK-COMPAT-X-002")
        self.assertEqual(integrity.check_duplicate_ids(self.load()), [])


class MalformedRecordTests(IntegrityTestCase):
    def test_malformed_record_flagged_even_with_no_valid_claim_impacted(self):
        """AC34."""
        sup.write_claim(self.repo, "LK-COMPAT-X-003")  # unrelated, valid
        sup.write_malformed_record(self.repo, "LK-COMPAT-X-004")
        findings = integrity.check_malformed_records(self.load())
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["stem"], "LK-COMPAT-X-004")

    def test_no_malformed_record_no_finding(self):
        sup.write_claim(self.repo, "LK-COMPAT-X-005")
        self.assertEqual(integrity.check_malformed_records(self.load()), [])


class SourceRevisionTests(IntegrityTestCase):
    def test_missing_compatibility_target_flagged(self):
        """AC35."""
        sup.write_claim(self.repo, "LK-COMPAT-X-006", compatibility_target=None)
        findings = integrity.check_source_revisions(self.load())
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["claim_id"], "LK-COMPAT-X-006")
        self.assertIn("missing", findings[0]["reason"])

    def test_latest_compatibility_target_flagged(self):
        """AC35."""
        sup.write_claim(self.repo, "LK-COMPAT-X-007", compatibility_target="latest")
        findings = integrity.check_source_revisions(self.load())
        self.assertEqual(len(findings), 1)
        self.assertIn("latest", findings[0]["reason"])

    def test_unexplained_mismatch_exempt_from_missing_target(self):
        sup.write_claim(
            self.repo, "LK-MISMATCH-X-008", kind="unexplained_mismatch",
            compatibility_target=None,
        )
        self.assertEqual(integrity.check_source_revisions(self.load()), [])

    def test_valid_pinned_target_no_finding(self):
        sup.write_claim(self.repo, "LK-COMPAT-X-009", compatibility_target="1.52.4")
        self.assertEqual(integrity.check_source_revisions(self.load()), [])

    def test_malformed_project_not_exempt_for_unsupported_kind(self):
        """`kind: unsupported`/`unexplained_mismatch` legitimately has
        nothing yet to pin for `compatibility_target` -- but naming
        which upstream project a claim is about is definitional, not a
        pin, and must never share that same exemption. Found by
        independent review of this PR's own prompt-014 corrective
        commit: the first version of the `upstream.project` check
        (integrity.py) was placed inside the pre-existing kind-based
        early `continue`, reopening exactly the "malformed project
        silently produces zero findings for a real transition" gap
        that check was added to close, for this one kind subset."""
        path = self.register_root / "LK-COMPAT-X-028.yaml"
        path.write_text(
            "id: LK-COMPAT-X-028\narea: parser.example\nkind: unsupported\n"
            "upstream:\n  project: 42\n",
            encoding="utf-8",
        )
        _run_git(self.repo, "add", "-A")
        _run_git(self.repo, "commit", "-q", "-m", "add unsupported claim with malformed project")
        findings = integrity.check_source_revisions(self.load())
        matching = [f for f in findings if f.get("claim_id") == "LK-COMPAT-X-028"]
        self.assertTrue(matching, "malformed upstream.project must be flagged even under an exempt kind")
        self.assertTrue(any("project" in f["reason"] for f in matching))
        # The compatibility_target exemption itself is untouched: no
        # second, unrelated finding about the (legitimately absent)
        # compatibility_target.
        self.assertFalse(any("compatibility_target" in f["reason"] for f in matching))


class DanglingRelationshipTests(IntegrityTestCase):
    def test_forward_dangling_resolved_into_missing_target(self):
        """AC2."""
        sup.write_claim(self.repo, "LK-COMPAT-X-010", resolved_into="LK-COMPAT-X-011")
        findings = integrity.check_dangling_relationships(self.load())
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["direction"], "resolved_into")
        self.assertEqual(findings[0]["claim_id"], "LK-COMPAT-X-010")

    def test_forward_non_reciprocal(self):
        """AC3."""
        sup.write_claim(self.repo, "LK-COMPAT-X-012", resolved_into="LK-COMPAT-X-013")
        sup.write_claim(self.repo, "LK-COMPAT-X-013")  # no resolves field back
        findings = integrity.check_dangling_relationships(self.load())
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["direction"], "resolved_into")
        self.assertIn("does not name", findings[0]["reason"])

    def test_legitimate_reciprocal_pair_no_finding(self):
        """AC4."""
        sup.write_claim(self.repo, "LK-COMPAT-X-014", resolved_into="LK-COMPAT-X-015")
        sup.write_claim(self.repo, "LK-COMPAT-X-015", resolves="LK-COMPAT-X-014")
        self.assertEqual(integrity.check_dangling_relationships(self.load()), [])

    def test_reverse_dangling_resolves_missing_target(self):
        """AC19."""
        sup.write_claim(self.repo, "LK-COMPAT-X-016", resolves="LK-COMPAT-X-017")
        findings = integrity.check_dangling_relationships(self.load())
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["direction"], "resolves")
        self.assertEqual(findings[0]["claim_id"], "LK-COMPAT-X-016")

    def test_reverse_non_reciprocal(self):
        """AC20."""
        sup.write_claim(self.repo, "LK-COMPAT-X-018", resolves="LK-COMPAT-X-019")
        sup.write_claim(self.repo, "LK-COMPAT-X-019")  # no resolved_into back
        findings = integrity.check_dangling_relationships(self.load())
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["direction"], "resolves")

    def test_dangling_related_link_flagged(self):
        """AC36."""
        sup.write_claim(self.repo, "LK-COMPAT-X-020", related=["LK-COMPAT-X-021"])
        findings = integrity.check_dangling_relationships(self.load())
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["direction"], "related")

    def test_valid_related_link_no_finding(self):
        sup.write_claim(self.repo, "LK-COMPAT-X-022", related=["LK-COMPAT-X-023"])
        sup.write_claim(self.repo, "LK-COMPAT-X-023")
        self.assertEqual(integrity.check_dangling_relationships(self.load()), [])

    def test_non_string_resolved_into_does_not_crash(self):
        """Native Codex review of this PR's own prompt-013 corrective
        round (commit 7bdc6a2): valid YAML such as
        `resolved_into: [B]` is truthy, so `records.get(resolved_into)`
        hashed an unhashable list and raised an uncaught TypeError
        instead of being reported."""
        path = self.register_root / "LK-COMPAT-X-024.yaml"
        path.write_text(
            "id: LK-COMPAT-X-024\narea: parser.example\nkind: compatible\n"
            "resolved_into: [LK-COMPAT-X-025]\n",
            encoding="utf-8",
        )
        _run_git(self.repo, "add", "-A")
        _run_git(self.repo, "commit", "-q", "-m", "add non-string resolved_into")
        findings = integrity.check_dangling_relationships(self.load())  # must not raise
        self.assertTrue(any(f.get("claim_id") == "LK-COMPAT-X-024" and f.get("direction") == "resolved_into" for f in findings))

    def test_non_string_resolves_does_not_crash(self):
        path = self.register_root / "LK-COMPAT-X-026.yaml"
        path.write_text(
            "id: LK-COMPAT-X-026\narea: parser.example\nkind: compatible\n"
            "resolves: {bad: mapping}\n",
            encoding="utf-8",
        )
        _run_git(self.repo, "add", "-A")
        _run_git(self.repo, "commit", "-q", "-m", "add non-string resolves")
        findings = integrity.check_dangling_relationships(self.load())  # must not raise
        self.assertTrue(any(f.get("claim_id") == "LK-COMPAT-X-026" and f.get("direction") == "resolves" for f in findings))

    def test_non_list_related_field_does_not_crash(self):
        """Prompt 014's own malformed-input matrix: `related: 42` is
        truthy, so `for x in 42 or []` raised an uncaught TypeError
        instead of being reported -- the same class already guarded for
        resolved_into/resolves above, found to still be open for
        `related` itself."""
        path = self.register_root / "LK-COMPAT-X-027.yaml"
        path.write_text(
            "id: LK-COMPAT-X-027\narea: parser.example\nkind: compatible\nrelated: 42\n",
            encoding="utf-8",
        )
        _run_git(self.repo, "add", "-A")
        _run_git(self.repo, "commit", "-q", "-m", "add non-list related")
        findings = integrity.check_dangling_relationships(self.load())  # must not raise
        self.assertTrue(any(f.get("claim_id") == "LK-COMPAT-X-027" and f.get("direction") == "related" for f in findings))


class MalformedFieldRegressionMatrixTests(IntegrityTestCase):
    """Prompt 014's own required "small table-driven regression matrix
    covering existing register and disposition field types" -- one
    entry per malformed register-field shape, each asserting a
    structured diagnostic is produced, never a crash and never a
    silent pass."""

    _CASES = [
        ("related_int", "related: 42\n", "check_dangling_relationships", "related"),
        ("related_mapping", "related: {bad: mapping}\n", "check_dangling_relationships", "related"),
        ("upstream_project_int", "upstream:\n  project: 42\n  compatibility_target: '1.0'\n", "check_source_revisions", None),
        ("upstream_project_missing", "upstream:\n  compatibility_target: '1.0'\n", "check_source_revisions", None),
        ("upstream_project_empty", "upstream:\n  project: ''\n  compatibility_target: '1.0'\n", "check_source_revisions", None),
    ]

    def test_malformed_field_matrix(self):
        for name, extra_yaml, check_name, direction in self._CASES:
            with self.subTest(case=name):
                claim_id = f"LK-MATRIX-{name.upper()}"
                tmp = tempfile.TemporaryDirectory()
                self.addCleanup(tmp.cleanup)
                repo = sup.make_repo(Path(tmp.name))
                register_root = repo / sup.DEFAULT_REGISTER_RELATIVE
                path = register_root / f"{claim_id}.yaml"
                path.write_text(
                    f"id: {claim_id}\narea: parser.example\nkind: compatible\n{extra_yaml}",
                    encoding="utf-8",
                )
                _run_git(repo, "add", "-A")
                _run_git(repo, "commit", "-q", "-m", f"add {name} fixture")
                index = load_register(register_root)
                check_fn = getattr(integrity, check_name)
                findings = check_fn(index)  # must not raise
                matching = [f for f in findings if f.get("claim_id") == claim_id]
                self.assertTrue(matching, f"{name}: expected a structured finding, got none: {findings}")
                if direction is not None:
                    self.assertTrue(any(f.get("direction") == direction for f in matching), name)


class UnresolvedReferenceTests(IntegrityTestCase):
    """AC29-AC31, AC44-AC45 -- real paths must actually exist in the
    checked-out working tree for the revision under test (HEAD, here)."""

    def _touch(self, relative: str) -> None:
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# fixture\n", encoding="utf-8")
        _run_git(self.repo, "add", "-A")
        _run_git(self.repo, "commit", "-q", "-m", f"add {relative}")

    def test_bare_path_with_parenthetical_resolves(self):
        """AC29: mirrors LK-DIV-INCLUDE-002's real shape."""
        self._touch("ledgerkit/loader.py")
        sup.write_claim(
            self.repo, "LK-DIV-X-024",
            implementation=["ledgerkit/loader.py (glob.glob(recursive=True) used for include glob patterns)"],
            tests=[],
        )
        head = _run_git(self.repo, "rev-parse", "HEAD")
        findings = integrity.check_unresolved_references(self.load(), self.repo, head)
        self.assertEqual(findings, [])

    def test_bare_path_nonexistent_leading_token_falls_through(self):
        """AC30: the negative case -- no guessing."""
        sup.write_claim(
            self.repo, "LK-DIV-X-025",
            implementation=["ledgerkit/does_not_exist.py (some commentary)"],
            tests=[],
        )
        head = _run_git(self.repo, "rev-parse", "HEAD")
        findings = integrity.check_unresolved_references(self.load(), self.repo, head)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["field"], "implementation")

    def test_bare_directory_reference_is_unresolved_not_silently_accepted(self):
        """Found by native Codex review of this PR's own prompt-014
        corrective commit: a bare-path reference naming a directory
        (e.g. `implementation: [pkg]`, no structured separator, so it
        falls through to SS5.5.1's leading-token fallback) previously
        passed this check -- `git cat-file -e` answers "does any
        object exist," true for a directory's own tree object too --
        even though `impacted()`'s path-change matching and the drift
        gate's obligation diff both compare against individual file
        paths from a Git diff, never a directory. A change to any file
        inside that directory therefore produced zero findings
        anywhere, as long as the reference named the directory itself."""
        self._touch("pkg/mod.py")
        sup.write_claim(self.repo, "LK-COMPAT-X-029", implementation=["pkg"], tests=[])
        head = _run_git(self.repo, "rev-parse", "HEAD")
        findings = integrity.check_unresolved_references(self.load(), self.repo, head)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["field"], "implementation")
        self.assertEqual(findings[0]["value"], "pkg")

    def test_bare_tests_entry_no_parenthetical_resolves(self):
        """AC29 variant: mirrors tests/test_loader/test_loader.py's bare shape."""
        self._touch("tests/test_loader/test_loader.py")
        sup.write_claim(
            self.repo, "LK-COMPAT-X-026",
            tests=["tests/test_loader/test_loader.py"],
            implementation=[],
        )
        head = _run_git(self.repo, "rev-parse", "HEAD")
        findings = integrity.check_unresolved_references(self.load(), self.repo, head)
        self.assertEqual(findings, [])

    def test_evidence_ledgerkit_local_checked(self):
        """AC31: a ledgerkit/-prefixed evidence ref IS existence-checked."""
        sup.write_claim(
            self.repo, "LK-COMPAT-X-027",
            evidence=[{"kind": "source", "ref": "ledgerkit/missing_file.py:symbol", "pinned_at": "1.52.4"}],
            implementation=[], tests=[],
        )
        head = _run_git(self.repo, "rev-parse", "HEAD")
        findings = integrity.check_unresolved_references(self.load(), self.repo, head)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["field"], "evidence")

    def test_evidence_external_url_not_checked(self):
        """AC31: a bare URL is never existence-checked."""
        sup.write_claim(
            self.repo, "LK-COMPAT-X-028",
            evidence=[{"kind": "manual", "ref": "https://hledger.org/1.52/hledger.html#check", "pinned_at": "1.52.4"}],
            implementation=[], tests=[],
        )
        head = _run_git(self.repo, "rev-parse", "HEAD")
        findings = integrity.check_unresolved_references(self.load(), self.repo, head)
        self.assertEqual(findings, [])

    def test_unresolved_reference_fails_unconditionally(self):
        """AC44: a broken reference fails even with nothing else relevant
        in play -- this is a direct check of the function itself, the
        'independent of impacted()' half is exercised at the CLI level."""
        sup.write_claim(
            self.repo, "LK-COMPAT-X-029",
            implementation=["ledgerkit/also_missing.py:function"],
            tests=[],
        )
        head = _run_git(self.repo, "rev-parse", "HEAD")
        findings = integrity.check_unresolved_references(self.load(), self.repo, head)
        self.assertEqual(len(findings), 1)

    def test_non_list_implementation_field_reported_not_crashed(self):
        """Native Codex review of this PR's own prompt-013 corrective
        round (commit fa0e719): a committed record with valid YAML
        `implementation: 42` is truthy, so the unconditional
        `for entry in native.get("implementation") or []` loop crashed
        with an uncaught TypeError instead of reporting the malformed
        field as its own finding."""
        path = self.register_root / "LK-COMPAT-X-030.yaml"
        path.write_text(
            "id: LK-COMPAT-X-030\narea: parser.example\nkind: compatible\nimplementation: 42\ntests: []\n",
            encoding="utf-8",
        )
        _run_git(self.repo, "add", "-A")
        _run_git(self.repo, "commit", "-q", "-m", "add non-list implementation field")
        head = _run_git(self.repo, "rev-parse", "HEAD")
        findings = integrity.check_unresolved_references(self.load(), self.repo, head)  # must not raise
        self.assertTrue(any(f.get("claim_id") == "LK-COMPAT-X-030" and f.get("field") == "implementation" for f in findings))

    def test_non_list_evidence_field_reported_not_silently_skipped(self):
        """Native Codex review of this PR's own final head, commit
        9555117 (prompt 015): `extract_dependency_paths` treats a
        non-list `evidence` exactly like an absent one, by design (it
        never raises). Unlike `implementation`/`tests` above, nothing
        validated the enclosing `evidence` field itself, so a
        committed `evidence: 42` produced no finding anywhere --
        silently accepted rather than crashing or being reported."""
        path = self.register_root / "LK-COMPAT-X-031.yaml"
        path.write_text(
            "id: LK-COMPAT-X-031\narea: parser.example\nkind: compatible\nevidence: 42\nimplementation: []\ntests: []\n",
            encoding="utf-8",
        )
        _run_git(self.repo, "add", "-A")
        _run_git(self.repo, "commit", "-q", "-m", "add non-list evidence field")
        head = _run_git(self.repo, "rev-parse", "HEAD")
        findings = integrity.check_unresolved_references(self.load(), self.repo, head)  # must not raise
        self.assertTrue(any(f.get("claim_id") == "LK-COMPAT-X-031" and f.get("field") == "evidence" for f in findings))

    def test_historical_pinned_evidence_validated_against_its_own_pin(self):
        """AC45: an evidence item pinned to an older revision, where its ref
        existed then but not at the current HEAD, must not fail."""
        self._touch("ledgerkit/transient.py")
        old_rev = _run_git(self.repo, "rev-parse", "HEAD")
        (self.repo / "ledgerkit" / "transient.py").unlink()
        _run_git(self.repo, "add", "-A")
        _run_git(self.repo, "commit", "-q", "-m", "remove transient.py")
        sup.write_claim(
            self.repo, "LK-COMPAT-X-030",
            evidence=[{"kind": "source", "ref": "ledgerkit/transient.py:old_symbol", "pinned_at": old_rev}],
            implementation=[], tests=[],
        )
        head = _run_git(self.repo, "rev-parse", "HEAD")
        findings = integrity.check_unresolved_references(self.load(), self.repo, head)
        self.assertEqual(findings, [], "a historical pinned_at reference must validate against its own pin, not HEAD")

    def test_unhashable_implementation_entry_reported_not_crashed(self):
        """Codex finding, PR #12 commit 38d6ccc: valid YAML
        implementation: [{}] must produce an unresolved_reference
        finding, not an uncaught TypeError from hashing an unhashable
        entry during set membership."""
        sup.write_claim(self.repo, "LK-COMPAT-X-031", implementation=[{}], tests=[])
        head = _run_git(self.repo, "rev-parse", "HEAD")
        findings = integrity.check_unresolved_references(self.load(), self.repo, head)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["field"], "implementation")

    def test_unhashable_tests_entry_reported_not_crashed(self):
        sup.write_claim(self.repo, "LK-COMPAT-X-032", implementation=[], tests=[["nested", "list"]])
        head = _run_git(self.repo, "rev-parse", "HEAD")
        findings = integrity.check_unresolved_references(self.load(), self.repo, head)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["field"], "tests")


if __name__ == "__main__":
    unittest.main()
