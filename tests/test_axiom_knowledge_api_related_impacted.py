"""related()/impacted() -- the required fixture set from
`planning/phase-02-knowledge-api-design.md` SS6 (named by number in
`planning/phase-02-stage-2.3-implementation-plan.md` SS6), acceptance
criteria AC8-AC13.

Run with:
    PYTHONPATH=src python3 -m unittest discover -s tests -v
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, "tests")
import axiom_knowledge_support as sup  # noqa: E402

import axiom_knowledge as ak  # noqa: E402
from axiom_knowledge.errors import InvalidChangeSpecError, NotFoundError  # noqa: E402


def _run_git(repo_root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=repo_root, check=True, capture_output=True, text=True,
        env={
            "GIT_AUTHOR_NAME": "test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
            "GIT_COMMITTER_NAME": "test", "GIT_COMMITTER_EMAIL": "test@example.invalid",
            "HOME": str(repo_root), "PATH": "/usr/bin:/bin",
        },
    )
    return result.stdout.strip()


def _touch(repo_root: Path, relative: str) -> None:
    path = repo_root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("# fixture\n", encoding="utf-8")
    _run_git(repo_root, "add", "-A")
    _run_git(repo_root, "commit", "-q", "-m", f"add {relative}")


class ApiTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)
        self.repo = sup.make_repo(self.tmp_path)


class RelatedTests(ApiTestCase):
    def test_follows_explicit_related_link(self):
        """AC8."""
        sup.write_claim(self.repo, "LK-COMPAT-R-001", related=["LK-COMPAT-R-002"])
        sup.write_claim(self.repo, "LK-COMPAT-R-002")
        results = ak.related(str(self.repo), "LK-COMPAT-R-001")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["id"], "LK-COMPAT-R-002")
        self.assertFalse(results[0]["dangling"])
        self.assertIn("native", results[0])  # full get()-shaped result

    def test_follows_resolved_into_and_resolves(self):
        """AC8."""
        sup.write_claim(self.repo, "LK-COMPAT-R-003", resolved_into="LK-COMPAT-R-004")
        sup.write_claim(self.repo, "LK-COMPAT-R-004", resolves="LK-COMPAT-R-003")
        results = ak.related(str(self.repo), "LK-COMPAT-R-003")
        ids = {r["id"] for r in results}
        self.assertEqual(ids, {"LK-COMPAT-R-004"})

    def test_dangling_related_marked_not_dropped(self):
        """AC8: a dangling link is returned, not silently omitted."""
        sup.write_claim(self.repo, "LK-COMPAT-R-005", related=["LK-COMPAT-R-999"])
        results = ak.related(str(self.repo), "LK-COMPAT-R-005")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0], {"id": "LK-COMPAT-R-999", "dangling": True})

    def test_no_transitive_closure(self):
        """design SS4: 'no inferred graph, no transitive closure by default'."""
        sup.write_claim(self.repo, "LK-COMPAT-R-006", related=["LK-COMPAT-R-007"])
        sup.write_claim(self.repo, "LK-COMPAT-R-007", related=["LK-COMPAT-R-008"])
        sup.write_claim(self.repo, "LK-COMPAT-R-008")
        results = ak.related(str(self.repo), "LK-COMPAT-R-006")
        ids = {r["id"] for r in results}
        self.assertEqual(ids, {"LK-COMPAT-R-007"})  # not R-008, transitively

    def test_nonexistent_claim_is_notfound(self):
        """AC9."""
        with self.assertRaises(NotFoundError):
            ak.related(str(self.repo), "LK-COMPAT-R-DOES-NOT-EXIST")


class ImpactedTests(ApiTestCase):
    def _change(self, base, head, path, change_type="modified", old_path=None):
        record = {"base": base, "head": head, "path": path, "change_type": change_type}
        if old_path is not None:
            record["old_path"] = old_path
        return record

    def test_modified_implementation_file_flagged(self):
        """Design SS6, fixture 1."""
        sup.write_claim(self.repo, "LK-COMPAT-I-001", implementation=["pkg/mod.py:func"], tests=[])
        reports = ak.impacted(str(self.repo), [self._change("a", "b", "pkg/mod.py")])
        self.assertEqual(len(reports), 1)
        self.assertEqual(reports[0]["claim_id"], "LK-COMPAT-I-001")
        self.assertEqual(reports[0]["reference"]["field"], "implementation")

    def test_modified_test_file_flagged(self):
        """Design SS6, fixture 2 -- the genuinely new tests[] case."""
        sup.write_claim(self.repo, "LK-COMPAT-I-002", implementation=[], tests=["tests/test_mod.py::T::test_x"])
        reports = ak.impacted(str(self.repo), [self._change("a", "b", "tests/test_mod.py")])
        self.assertEqual(len(reports), 1)
        self.assertEqual(reports[0]["reference"]["field"], "tests")

    def test_deleted_test_file_flagged(self):
        """Design SS6, fixture 2 (deletion half)."""
        sup.write_claim(self.repo, "LK-COMPAT-I-003", implementation=[], tests=["tests/test_mod.py::T::test_x"])
        reports = ak.impacted(str(self.repo), [self._change("a", "b", "tests/test_mod.py", change_type="deleted")])
        self.assertEqual(len(reports), 1)
        self.assertEqual(reports[0]["reason"], "source deleted")

    def test_changed_evidence_flagged(self):
        """Design SS6, fixture 3."""
        sup.write_claim(
            self.repo, "LK-COMPAT-I-004", implementation=[], tests=[],
            evidence=[{"kind": "source", "ref": "ledgerkit/regex.py:validate", "pinned_at": "1.52.4"}],
        )
        reports = ak.impacted(str(self.repo), [self._change("a", "b", "ledgerkit/regex.py")])
        self.assertEqual(len(reports), 1)
        self.assertEqual(reports[0]["reference"]["field"], "evidence")

    def test_source_rename_flagged_against_old_path(self):
        """Design SS6, fixture 4."""
        sup.write_claim(self.repo, "LK-COMPAT-I-005", implementation=["pkg/old_name.py:func"], tests=[])
        reports = ak.impacted(
            str(self.repo),
            [self._change("a", "b", "pkg/new_name.py", change_type="renamed", old_path="pkg/old_name.py")],
        )
        self.assertEqual(len(reports), 1)
        self.assertIn("pkg/new_name.py", reports[0]["reason"])

    def test_source_deletion_flagged_no_status_implied(self):
        """Design SS6, fixture 5."""
        sup.write_claim(self.repo, "LK-COMPAT-I-006", implementation=["pkg/gone.py:func"], tests=[])
        reports = ak.impacted(str(self.repo), [self._change("a", "b", "pkg/gone.py", change_type="deleted")])
        self.assertEqual(len(reports), 1)
        self.assertEqual(reports[0]["reason"], "source deleted")
        self.assertNotIn("status", reports[0])

    def test_upstream_not_yet_bumped_flagged(self):
        """Design SS6, fixture 6 / SS4 case 1."""
        sup.write_claim(self.repo, "LK-COMPAT-I-007", implementation=[], tests=[], compatibility_target="1.52.3")
        reports = ak.impacted(str(self.repo), [self._change("1.52.3", "1.52.4", "upstream:hledger")])
        self.assertEqual(len(reports), 1)
        self.assertIn("not yet re-pinned", reports[0]["reason"])

    def test_upstream_just_bumped_stale_manifest_flagged(self):
        """Design SS6, fixture 7 / SS4 case 2."""
        sup.write_claim(self.repo, "LK-COMPAT-I-008", implementation=[], tests=[], compatibility_target="1.52.4")
        sup.write_scope_manifest(self.repo, "LK-COMPAT-I-008", source_pin="1.52.3")
        reports = ak.impacted(str(self.repo), [self._change("1.52.3", "1.52.4", "upstream:hledger")])
        self.assertEqual(len(reports), 1)
        self.assertIn("still references", reports[0]["reason"])

    def test_upstream_already_current_no_manifest_not_flagged(self):
        """Design SS6, fixture 8 -- the one genuinely unflagged boundary case."""
        sup.write_claim(self.repo, "LK-COMPAT-I-009", implementation=[], tests=[], compatibility_target="1.52.4")
        reports = ak.impacted(str(self.repo), [self._change("1.52.3", "1.52.4", "upstream:hledger")])
        self.assertEqual(reports, [])

    def test_upstream_already_current_fresh_manifest_not_flagged(self):
        sup.write_claim(self.repo, "LK-COMPAT-I-010", implementation=[], tests=[], compatibility_target="1.52.4")
        sup.write_scope_manifest(self.repo, "LK-COMPAT-I-010", source_pin="1.52.4")
        reports = ak.impacted(str(self.repo), [self._change("1.52.3", "1.52.4", "upstream:hledger")])
        self.assertEqual(reports, [])

    def test_unrelated_change_produces_no_entries(self):
        """Design SS6, fixture 9."""
        sup.write_claim(self.repo, "LK-COMPAT-I-011", implementation=["pkg/mod.py:func"], tests=[])
        reports = ak.impacted(str(self.repo), [self._change("a", "b", "pkg/totally_unrelated.py")])
        self.assertEqual(reports, [])

    def test_invalid_change_spec_missing_base_head(self):
        """Design SS6, fixture 11."""
        with self.assertRaises(InvalidChangeSpecError):
            ak.impacted(str(self.repo), [{"path": "pkg/mod.py", "change_type": "modified"}])

    def test_invalid_change_spec_renamed_missing_old_path(self):
        """Design SS6, fixture 11."""
        with self.assertRaises(InvalidChangeSpecError):
            ak.impacted(str(self.repo), [{"base": "a", "head": "b", "path": "pkg/new.py", "change_type": "renamed"}])

    def test_empty_change_list_is_not_an_error(self):
        """Design SS6, fixture 12."""
        self.assertEqual(ak.impacted(str(self.repo), []), [])

    def test_added_change_never_flags_on_its_own(self):
        sup.write_claim(self.repo, "LK-COMPAT-I-012", implementation=["pkg/brand_new.py:func"], tests=[])
        reports = ak.impacted(str(self.repo), [self._change("a", "b", "pkg/brand_new.py", change_type="added")])
        self.assertEqual(reports, [])


if __name__ == "__main__":
    unittest.main()
