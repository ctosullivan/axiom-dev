"""`check-drift` -- the required real-Git-repo acceptance tests from
`planning/phase-02-stage-2.3-implementation-plan.md` SS7.5, AC22-AC49
(AC21, AC33 are CI/documentation-placement criteria, not exercised
here).

Run with:
    PYTHONPATH=src python3 -m unittest discover -s tests -v
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, "tests")
import axiom_knowledge_support as sup  # noqa: E402

from axiom_knowledge import cli  # noqa: E402
from axiom_knowledge import drift  # noqa: E402


class DriftTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)
        self.repo = sup.make_repo(self.tmp_path)
        self.base = sup.git_rev_parse(self.repo, "HEAD")
        self.main_branch = sup.run_git(self.repo, "branch", "--show-current")

    def run_drift(self, base_ref=None, candidate_head="HEAD"):
        return drift.run_check_drift(str(self.repo), base_ref or self.base, candidate_head)


def _commit_file(repo, relative, content):
    path = repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    sup.run_git(repo, "add", "-A")
    sup.run_git(repo, "commit", "-q", "-m", f"touch {relative}")


def _delete_file(repo, relative):
    (repo / relative).unlink()
    sup.run_git(repo, "add", "-A")
    sup.run_git(repo, "commit", "-q", "-m", f"delete {relative}")


class UnrelatedAndRelevantChangeTests(DriftTestCase):
    def test_unrelated_change_passes(self):
        """AC22."""
        sup.write_claim(self.repo, "LK-D-001", implementation=[], tests=[])
        _commit_file(self.repo, "pkg/unrelated.py", "# unrelated\n")
        report = self.run_drift()
        self.assertEqual(report.integrity_findings, [])
        self.assertEqual(report.obligation_findings, [])

    def test_relevant_change_without_disposition_fails(self):
        """AC23."""
        sup.write_claim(self.repo, "LK-D-002", implementation=["pkg/mod.py:func"], tests=[])
        _commit_file(self.repo, "pkg/mod.py", "def func(): pass\n")  # first exists -- part of base
        base = sup.git_rev_parse(self.repo, "HEAD")
        _commit_file(self.repo, "pkg/mod.py", "def func(): return 1\n")  # the relevant change
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(report.has_findings)
        self.assertTrue(any(f.get("claim_id") == "LK-D-002" for f in report.obligation_findings))

    def test_relevant_change_with_valid_disposition_passes(self):
        """AC24: real commits, blob hashes bound to the real merge-base/head."""
        sup.write_claim(self.repo, "LK-D-003", implementation=["pkg/mod.py:func"], tests=[])
        _commit_file(self.repo, "pkg/mod.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        before_blob = sup.git_blob(self.repo, base, "pkg/mod.py")
        _commit_file(self.repo, "pkg/mod.py", "def func(): return 1\n")
        head = sup.git_rev_parse(self.repo, "HEAD")
        after_blob = sup.git_blob(self.repo, head, "pkg/mod.py")
        sup.write_disposition(
            self.repo, "LK-D-003",
            acknowledged_paths=[{"path": "pkg/mod.py", "reviewed_before_blob": before_blob, "reviewed_after_blob": after_blob}],
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertFalse(report.has_findings, report.obligation_findings)

    def test_stale_disposition_fails_on_further_content_change(self):
        """AC25."""
        sup.write_claim(self.repo, "LK-D-004", implementation=["pkg/mod.py:func"], tests=[])
        _commit_file(self.repo, "pkg/mod.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        before_blob = sup.git_blob(self.repo, base, "pkg/mod.py")
        _commit_file(self.repo, "pkg/mod.py", "def func(): return 1\n")
        mid = sup.git_rev_parse(self.repo, "HEAD")
        after_blob = sup.git_blob(self.repo, mid, "pkg/mod.py")
        sup.write_disposition(
            self.repo, "LK-D-004",
            acknowledged_paths=[{"path": "pkg/mod.py", "reviewed_before_blob": before_blob, "reviewed_after_blob": after_blob}],
        )
        _commit_file(self.repo, "pkg/mod.py", "def func(): return 2\n")  # further real content change
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("claim_id") == "LK-D-004" for f in report.obligation_findings))


class UpstreamBumpTests(DriftTestCase):
    def test_upstream_bump_with_stale_manifest_fails(self):
        """AC26 sub-case (a)."""
        sup.write_claim(self.repo, "LK-D-005", implementation=[], tests=[], compatibility_target="1.52.3")
        sup.write_scope_manifest(self.repo, "LK-D-005", source_pin="1.52.3")
        base = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_claim(self.repo, "LK-D-005", implementation=[], tests=[], compatibility_target="1.52.4", commit=True)
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("claim_id") == "LK-D-005" for f in report.obligation_findings))

    def test_upstream_bump_no_manifest_fails(self):
        """AC26 sub-case (b) -- the gap impacted()'s own narrower rule misses."""
        sup.write_claim(self.repo, "LK-D-006", implementation=[], tests=[], compatibility_target="1.52.3")
        base = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_claim(self.repo, "LK-D-006", implementation=[], tests=[], compatibility_target="1.52.4", commit=True)
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("claim_id") == "LK-D-006" for f in report.obligation_findings))

    def test_upstream_bump_with_matching_disposition_passes(self):
        sup.write_claim(self.repo, "LK-D-007", implementation=[], tests=[], compatibility_target="1.52.3")
        base = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_claim(self.repo, "LK-D-007", implementation=[], tests=[], compatibility_target="1.52.4", commit=True)
        sup.write_disposition(
            self.repo, "LK-D-007",
            acknowledged_upstream_transition={"from": "1.52.3", "to": "1.52.4"},
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertFalse(any(f.get("claim_id") == "LK-D-007" for f in report.obligation_findings), report.obligation_findings)

    def test_upstream_transition_binding_rejects_reversed_bump(self):
        """AC41: a disposition covering 1.52.3->1.52.4 must not be treated
        as covering a later, different 1.52.5->1.52.4 transition."""
        sup.write_claim(self.repo, "LK-D-008", implementation=[], tests=[], compatibility_target="1.52.3")
        sup.write_claim(self.repo, "LK-D-008", implementation=[], tests=[], compatibility_target="1.52.4", commit=True)
        sup.write_disposition(
            self.repo, "LK-D-008",
            acknowledged_upstream_transition={"from": "1.52.3", "to": "1.52.4"},
        )
        sup.write_claim(self.repo, "LK-D-008", implementation=[], tests=[], compatibility_target="1.52.5", commit=True)
        mid = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_claim(self.repo, "LK-D-008", implementation=[], tests=[], compatibility_target="1.52.4", commit=True)
        report = drift.run_check_drift(str(self.repo), mid, "HEAD")
        self.assertTrue(any(f.get("claim_id") == "LK-D-008" for f in report.obligation_findings))

    def test_two_claims_same_project_different_transitions_each_dispositioned_separately(self):
        """Codex finding, PR #12 commit 625054b: claim A (1.52.3->1.52.4)
        and claim B (1.52.4->1.52.5), same project, each with a
        disposition covering only its OWN transition, must both pass --
        matching by current value alone would wrongly cross-attribute
        A's post-bump value (1.52.4) to B's transition's own base."""
        sup.write_claim(self.repo, "LK-D-008b", implementation=[], tests=[], compatibility_target="1.52.3")
        sup.write_claim(self.repo, "LK-D-008c", implementation=[], tests=[], compatibility_target="1.52.4")
        base = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_claim(self.repo, "LK-D-008b", implementation=[], tests=[], compatibility_target="1.52.4", commit=True)
        sup.write_claim(self.repo, "LK-D-008c", implementation=[], tests=[], compatibility_target="1.52.5", commit=True)
        sup.write_disposition(
            self.repo, "LK-D-008b",
            acknowledged_upstream_transition={"from": "1.52.3", "to": "1.52.4"},
        )
        sup.write_disposition(
            self.repo, "LK-D-008c",
            acknowledged_upstream_transition={"from": "1.52.4", "to": "1.52.5"},
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertEqual(
            [f for f in report.obligation_findings if f.get("claim_id") in ("LK-D-008b", "LK-D-008c")], [],
            report.obligation_findings,
        )


class WaiverAndMalformedDispositionTests(DriftTestCase):
    def test_explicit_waiver_passes_visibly(self):
        """AC27: an actual modification (not an 'added' change, which
        impacted() never flags on its own -- the prior version of this
        test passed trivially with nothing to waive at all, found by
        native Codex review of PR #12, commit 5bdfc89) is waived, and
        the waiver itself is visible in the report, not just a silent
        clean exit."""
        sup.write_claim(self.repo, "LK-D-009", implementation=["pkg/mod.py:func"], tests=[])
        _commit_file(self.repo, "pkg/mod.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        before_blob = sup.git_blob(self.repo, base, "pkg/mod.py")
        _commit_file(self.repo, "pkg/mod.py", "def func(): return 1\n")
        head = sup.git_rev_parse(self.repo, "HEAD")
        after_blob = sup.git_blob(self.repo, head, "pkg/mod.py")
        sup.write_disposition(
            self.repo, "LK-D-009", disposition="waived", waiver_scope="reviewed trivial return-value change",
            acknowledged_paths=[{"path": "pkg/mod.py", "reviewed_before_blob": before_blob, "reviewed_after_blob": after_blob}],
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertFalse(report.has_findings, report.obligation_findings)
        self.assertEqual(len(report.applied_waivers), 1)
        self.assertEqual(report.applied_waivers[0]["claim_id"], "LK-D-009")
        self.assertEqual(report.applied_waivers[0]["waiver_scope"], "reviewed trivial return-value change")

    def test_waiver_missing_scope_is_malformed_and_does_not_clear(self):
        """SS7.3: waiver_scope is required for disposition: waived."""
        sup.write_claim(self.repo, "LK-D-009b", implementation=["pkg/mod2.py:func"], tests=[])
        _commit_file(self.repo, "pkg/mod2.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        before_blob = sup.git_blob(self.repo, base, "pkg/mod2.py")
        _commit_file(self.repo, "pkg/mod2.py", "def func(): return 1\n")
        head = sup.git_rev_parse(self.repo, "HEAD")
        after_blob = sup.git_blob(self.repo, head, "pkg/mod2.py")
        sup.write_disposition(
            self.repo, "LK-D-009b", disposition="waived", waiver_scope=None,
            acknowledged_paths=[{"path": "pkg/mod2.py", "reviewed_before_blob": before_blob, "reviewed_after_blob": after_blob}],
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("check") == "malformed_disposition" and f.get("claim_id") == "LK-D-009b" for f in report.obligation_findings))
        self.assertEqual(report.applied_waivers, [])

    def test_disposition_with_invalid_status_does_not_clear(self):
        """Codex finding, PR #12 commit 5bdfc89: disposition: rejected
        (or any value other than acknowledged/waived) must not clear a
        finding merely because its blob hashes match."""
        sup.write_claim(self.repo, "LK-D-009c", implementation=["pkg/mod3.py:func"], tests=[])
        _commit_file(self.repo, "pkg/mod3.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        before_blob = sup.git_blob(self.repo, base, "pkg/mod3.py")
        _commit_file(self.repo, "pkg/mod3.py", "def func(): return 1\n")
        head = sup.git_rev_parse(self.repo, "HEAD")
        after_blob = sup.git_blob(self.repo, head, "pkg/mod3.py")
        sup.write_disposition(
            self.repo, "LK-D-009c", disposition="rejected",
            acknowledged_paths=[{"path": "pkg/mod3.py", "reviewed_before_blob": before_blob, "reviewed_after_blob": after_blob}],
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("claim_id") == "LK-D-009c" for f in report.obligation_findings))

    def test_malformed_disposition_fails(self):
        """AC28, sub-case 1."""
        sup.write_claim(self.repo, "LK-D-010", implementation=["pkg/mod.py:func"], tests=[])
        sup.write_disposition(self.repo, "LK-D-010", reviewed_by=None)
        report = self.run_drift()
        self.assertTrue(any(f.get("check") == "malformed_disposition" for f in report.obligation_findings))

    def test_disposition_file_with_no_claim_id_reported_not_silently_dropped(self):
        """Codex finding, PR #12 commit 5bdfc89: a sidecar with no
        claim_id must itself be reported, not silently excluded from
        every later check (which can only key off a claim_id it never
        has)."""
        directory = self.repo / "knowledge" / "impact-dispositions"
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "orphan.yaml").write_text("reviewed_by: someone\nreviewed_date: 2026-12-13\n", encoding="utf-8")
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "add orphan disposition with no claim_id")
        report = self.run_drift()
        self.assertTrue(
            any(f.get("check") == "malformed_disposition" and "orphan.yaml" in str(f.get("path", "")) for f in report.obligation_findings)
        )

    def test_unresolvable_revision_exits_with_revision_error(self):
        """AC28, sub-case 2."""
        with self.assertRaises(drift.RevisionError):
            drift.run_check_drift(str(self.repo), "not-a-real-revision", "HEAD")


class RegisterWideScanTests(DriftTestCase):
    def test_malformed_record_caught_without_valid_claim_impacted(self):
        """AC34."""
        sup.write_malformed_record(self.repo, "LK-D-011")
        report = self.run_drift()
        self.assertTrue(any(f.get("check") == "malformed_record" for f in report.integrity_findings))

    def test_source_revision_enforced_missing_and_latest(self):
        """AC35."""
        sup.write_claim(self.repo, "LK-D-012", compatibility_target=None)
        sup.write_claim(self.repo, "LK-D-013", compatibility_target="latest")
        report = self.run_drift()
        claim_ids = {f.get("claim_id") for f in report.integrity_findings if f.get("check") == "source_revision"}
        self.assertEqual(claim_ids, {"LK-D-012", "LK-D-013"})

    def test_dangling_related_link_caught(self):
        """AC36."""
        sup.write_claim(self.repo, "LK-D-014", related=["LK-D-999"])
        report = self.run_drift()
        self.assertTrue(any(f.get("direction") == "related" for f in report.integrity_findings))

    def test_unresolved_reference_fails_unconditionally(self):
        """AC44: the change set touches an unrelated file only."""
        sup.write_claim(self.repo, "LK-D-015", implementation=["ledgerkit/does_not_exist.py:func"], tests=[])
        _commit_file(self.repo, "pkg/unrelated.py", "# unrelated\n")
        report = self.run_drift()
        self.assertTrue(any(f.get("check") == "unresolved_reference" for f in report.integrity_findings))


class MergeBaseAndNonFastForwardTests(DriftTestCase):
    def test_divergent_base_branch_excluded_from_candidate(self):
        """AC37."""
        sup.write_claim(self.repo, "LK-D-016", implementation=["pkg/mod.py:func"], tests=[])
        fork_point = sup.git_rev_parse(self.repo, "HEAD")
        sup.run_git(self.repo, "checkout", "-q", "-b", "feature")
        _commit_file(self.repo, "pkg/feature_only.py", "# feature\n")
        feature_head = sup.git_rev_parse(self.repo, "HEAD")
        sup.run_git(self.repo, "checkout", "-q", self.main_branch)
        _commit_file(self.repo, "pkg/base_only.py", "# base-only, lands after the fork\n")
        base_head = sup.git_rev_parse(self.repo, "HEAD")

        records = drift.build_change_records(
            self.repo, drift.resolve_revisions(self.repo, base_head, feature_head), feature_head
        )
        touched_paths = {r["path"] for r in records}
        self.assertNotIn("pkg/base_only.py", touched_paths)
        self.assertIn("pkg/feature_only.py", touched_paths)

    def test_non_ascii_path_change_detected_without_quoting(self):
        """Codex finding, PR #12 commit 38d6ccc: Git's default pathname
        quoting (core.quotePath) escapes a non-ASCII path in
        `--name-status`'s default (tab-separated) output into a
        different string than the real file path -- a change record
        built from the quoted form would never match the register's
        own real dependency path. `-M -z` (unquoted, NUL-delimited)
        must be used instead."""
        sup.write_claim(self.repo, "LK-D-042", implementation=["pkg/café.py:func"], tests=[])
        _commit_file(self.repo, "pkg/café.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        _commit_file(self.repo, "pkg/café.py", "def func(): return 1\n")
        head = sup.git_rev_parse(self.repo, "HEAD")
        records = drift.build_change_records(self.repo, base, head)
        touched_paths = {r["path"] for r in records}
        self.assertIn("pkg/café.py", touched_paths)
        report = drift.run_check_drift(str(self.repo), base, head)
        self.assertTrue(any(f.get("claim_id") == "LK-D-042" for f in report.obligation_findings))

    def test_non_fast_forward_detected_by_is_ancestor(self):
        """AC47's own detection primitive, tested directly: `old_head`
        is the SHA a previous run last validated; the branch is then
        force-pushed (history rewritten from an earlier point), so
        `old_head` is no longer an ancestor of the new head. **Not**
        wired into `resolve_revisions`'s default path -- see that
        function's own docstring for why this is disclosed as an open
        question rather than silently enforced or silently dropped."""
        sup.write_claim(self.repo, "LK-D-017", implementation=["pkg/mod.py:func"], tests=[])
        before_push = sup.git_rev_parse(self.repo, "HEAD")
        _commit_file(self.repo, "pkg/a.py", "# a\n")
        old_head = sup.git_rev_parse(self.repo, "HEAD")
        sup.run_git(self.repo, "reset", "-q", "--hard", before_push)
        _commit_file(self.repo, "pkg/b.py", "# b, a different history from the same point\n")
        rewritten_head = sup.git_rev_parse(self.repo, "HEAD")
        self.assertFalse(drift._is_ancestor(self.repo, old_head, rewritten_head))

        # An ordinary, non-rewritten (fast-forward) push: `before_push`
        # genuinely is an ancestor of its own later, linear descendant.
        self.assertTrue(drift._is_ancestor(self.repo, before_push, rewritten_head))


class SquashRebaseTests(DriftTestCase):
    def _review_then_integrate(self, integrate_fn):
        sup.write_claim(self.repo, "LK-D-018", implementation=["pkg/mod.py:func"], tests=[])
        main_before = sup.git_rev_parse(self.repo, "HEAD")
        sup.run_git(self.repo, "checkout", "-q", "-b", "feature")
        _commit_file(self.repo, "pkg/mod.py", "def func(): pass\n")
        _commit_file(self.repo, "pkg/mod.py", "def func(): return 1\n")
        feature_head = sup.git_rev_parse(self.repo, "HEAD")
        after_blob = sup.git_blob(self.repo, feature_head, "pkg/mod.py")
        sup.write_disposition(
            self.repo, "LK-D-018",
            acknowledged_paths=[{"path": "pkg/mod.py", "reviewed_before_blob": None, "reviewed_after_blob": after_blob}],
            commit=False,
        )
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "file disposition on feature branch")
        feature_head = sup.git_rev_parse(self.repo, "HEAD")

        sup.run_git(self.repo, "checkout", "-q", self.main_branch)
        integrate_fn(feature_head)
        new_head = sup.git_rev_parse(self.repo, "HEAD")
        return main_before, new_head

    def test_squash_merge_preserves_valid_disposition(self):
        """AC38: real `git merge --squash`."""
        def squash(feature_head):
            sup.run_git(self.repo, "merge", "--squash", feature_head)
            sup.run_git(self.repo, "commit", "-q", "-m", "squash-merge feature")

        main_before, new_head = self._review_then_integrate(squash)
        report = drift.run_check_drift(str(self.repo), main_before, new_head)
        self.assertFalse(report.has_findings, report.obligation_findings)

    def test_rebase_preserves_valid_disposition(self):
        """AC39: real `git rebase`."""
        def rebase(feature_head):
            sup.run_git(self.repo, "checkout", "-q", "-b", "feature-rb", feature_head)
            sup.run_git(self.repo, "rebase", self.main_branch)
            sup.run_git(self.repo, "checkout", "-q", self.main_branch)
            sup.run_git(self.repo, "merge", "--ff-only", "feature-rb")

        main_before, new_head = self._review_then_integrate(rebase)
        report = drift.run_check_drift(str(self.repo), main_before, new_head)
        self.assertFalse(report.has_findings, report.obligation_findings)

    def test_blob_binding_rejects_coincidentally_matching_transition(self):
        """AC40: a disposition reviewed for blob_A -> blob_B must not be
        treated as covering a later, unrelated blob_C -> blob_B transition,
        even though both end at the identical blob_B content."""
        sup.write_claim(self.repo, "LK-D-019", implementation=["pkg/mod.py:func"], tests=[])
        _commit_file(self.repo, "pkg/mod.py", "VERSION = 'A'\n")
        blob_a = sup.git_blob(self.repo, "HEAD", "pkg/mod.py")
        _commit_file(self.repo, "pkg/mod.py", "VERSION = 'B'\n")
        blob_b = sup.git_blob(self.repo, "HEAD", "pkg/mod.py")
        sup.write_disposition(
            self.repo, "LK-D-019",
            acknowledged_paths=[{"path": "pkg/mod.py", "reviewed_before_blob": blob_a, "reviewed_after_blob": blob_b}],
        )
        _commit_file(self.repo, "pkg/mod.py", "VERSION = 'C'\n")  # blob_C, the new window's own base
        test_base = sup.git_rev_parse(self.repo, "HEAD")
        _commit_file(self.repo, "pkg/mod.py", "VERSION = 'B'\n")  # back to blob_b, different lineage (C, not A)
        new_head = sup.git_rev_parse(self.repo, "HEAD")
        report = drift.run_check_drift(str(self.repo), test_base, new_head)
        self.assertTrue(any(f.get("claim_id") == "LK-D-019" for f in report.obligation_findings))


class ObligationDiffTests(DriftTestCase):
    def test_dependency_changed_and_reference_simultaneously_removed(self):
        """AC42."""
        sup.write_claim(self.repo, "LK-D-020", implementation=["pkg/dep.py:func"], tests=[])
        _commit_file(self.repo, "pkg/dep.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        _commit_file(self.repo, "pkg/dep.py", "def func(): return 2\n")
        sup.write_claim(self.repo, "LK-D-020", implementation=[], tests=[], commit=True)
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("claim_id") == "LK-D-020" for f in report.obligation_findings))

    def test_claim_deleted_outright_flagged(self):
        """AC43(a)."""
        path = sup.write_claim(self.repo, "LK-D-021", implementation=[], tests=[])
        base = sup.git_rev_parse(self.repo, "HEAD")
        _delete_file(self.repo, str(path.relative_to(self.repo)))
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("check") == "removed_claim" and f.get("claim_id") == "LK-D-021" for f in report.obligation_findings))

    def test_legitimate_supersession_not_flagged_list_unchanged(self):
        """AC43(b) / AC49(a)."""
        sup.write_claim(self.repo, "LK-D-022", implementation=["pkg/old.py:func"], tests=[], kind="unexplained_mismatch")
        sup.write_claim(self.repo, "LK-D-023", implementation=[], tests=[])
        base = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_claim(
            self.repo, "LK-D-022", implementation=["pkg/old.py:func"], tests=[], kind="unexplained_mismatch",
            resolved_into="LK-D-023", commit=False,
        )
        sup.write_claim(self.repo, "LK-D-023", implementation=[], tests=[], resolves="LK-D-022", commit=True)
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        findings = [f for f in report.obligation_findings if f.get("claim_id") in ("LK-D-022", "LK-D-023")]
        self.assertEqual(findings, [])

    def test_legitimate_supersession_not_flagged_list_cleared(self):
        """AC49(b)."""
        sup.write_claim(self.repo, "LK-D-024", implementation=["pkg/old2.py:func"], tests=[], kind="unexplained_mismatch")
        sup.write_claim(self.repo, "LK-D-025", implementation=[], tests=[])
        base = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_claim(
            self.repo, "LK-D-024", implementation=[], tests=[], kind="unexplained_mismatch",
            resolved_into="LK-D-025", commit=False,
        )
        sup.write_claim(self.repo, "LK-D-025", implementation=[], tests=[], resolves="LK-D-024", commit=True)
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        findings = [f for f in report.obligation_findings if f.get("claim_id") in ("LK-D-024", "LK-D-025")]
        self.assertEqual(findings, [])

    def test_two_pr_dependency_removal_evasion_closed(self):
        """AC46: PR1 removes the reference, dep.py untouched; caught at PR1 itself."""
        sup.write_claim(self.repo, "LK-D-026", implementation=["pkg/dep2.py:func"], tests=[])
        _commit_file(self.repo, "pkg/dep2.py", "def func(): pass\n")
        pr1_base = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_claim(self.repo, "LK-D-026", implementation=[], tests=[], commit=True)  # PR1: reference removed only
        pr1_head = sup.git_rev_parse(self.repo, "HEAD")
        report_pr1 = drift.run_check_drift(str(self.repo), pr1_base, pr1_head)
        self.assertTrue(any(f.get("claim_id") == "LK-D-026" for f in report_pr1.obligation_findings))

        _commit_file(self.repo, "pkg/dep2.py", "def func(): return 'edited freely in PR2'\n")  # PR2
        pr2_head = sup.git_rev_parse(self.repo, "HEAD")
        report_pr2 = drift.run_check_drift(str(self.repo), pr1_head, pr2_head)
        self.assertEqual(report_pr2.obligation_findings, [])  # nothing left referencing dep2.py by PR2

    def test_reformatting_does_not_false_positive(self):
        """AC48."""
        sup.write_claim(self.repo, "LK-D-027", implementation=["pkg/mod.py (original commentary)"], tests=[])
        base = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_claim(self.repo, "LK-D-027", implementation=["pkg/mod.py (reworded commentary, no functional change)"], tests=[], commit=True)
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertEqual([f for f in report.obligation_findings if f.get("claim_id") == "LK-D-027"], [])

    def test_identity_changed_without_rename_flagged(self):
        """SS7.4's third obligation bullet."""
        path = sup.write_claim(self.repo, "LK-D-028", implementation=[], tests=[])
        base = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_claim(self.repo, "LK-D-029", implementation=[], tests=[], filename="LK-D-028", commit=True)
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("check") == "identity_changed" for f in report.obligation_findings))

    def test_register_relocation_does_not_hide_a_removed_claim(self):
        """Codex finding, PR #12 commit 625054b: resolving the register
        location once from candidate_head's own knowledge/README.md and
        reusing it for the merge_base snapshot silently returns an empty
        base register whenever the candidate also relocates the
        register -- making a genuinely removed claim invisible to the
        obligation diff. The base-side register location must be
        resolved independently, at merge_base itself."""
        sup.write_claim(self.repo, "LK-D-040", implementation=[], tests=[])
        base = sup.git_rev_parse(self.repo, "HEAD")

        old_dir = self.repo / sup.DEFAULT_REGISTER_RELATIVE
        for old_file in old_dir.glob("*.yaml"):
            old_file.unlink()
        new_relative = "dev-docs/compat-register-v2"
        sup.write_claim(self.repo, "LK-D-041", register_relative=new_relative, implementation=[], tests=[], commit=False)
        readme_path = self.repo / "knowledge" / "README.md"
        readme_path.write_text(f"# Knowledge marker\nregister: {new_relative}\n", encoding="utf-8")
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "relocate register, dropping LK-D-040")

        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(
            any(f.get("check") == "removed_claim" and f.get("claim_id") == "LK-D-040" for f in report.obligation_findings),
            report.obligation_findings,
        )


class CandidateHeadIsRevisionAwareTests(DriftTestCase):
    """Regression for a real finding from this PR's own independent
    review (Level 2, fresh-context, same operator): `check-drift`
    previously read the live working tree for every `candidate_head`-
    side check, silently substituting whatever was checked out for
    whatever `--candidate-head` actually named. Reproduced here as two
    directions, matching the review's own two repro scripts, plus the
    explicit working-tree-mismatch guard added to close the gap."""

    def test_healthy_named_revision_not_blamed_for_a_later_broken_working_tree(self):
        sup.write_claim(self.repo, "LK-D-032", implementation=[], tests=[], compatibility_target="1.52.4")
        healthy_head = sup.git_rev_parse(self.repo, "HEAD")
        # The working tree moves on to a broken state, but `candidate_head`
        # still names the earlier, healthy commit.
        sup.write_claim(self.repo, "LK-D-032", implementation=[], tests=[], compatibility_target=None, commit=True)
        with self.assertRaises(drift.RevisionError):
            # Working tree HEAD (broken) != resolved candidate_head
            # (healthy) -- fails closed rather than silently evaluate
            # the wrong tree in either direction.
            drift.run_check_drift(str(self.repo), self.base, healthy_head)

    def test_broken_named_revision_not_cleared_by_a_later_fixed_working_tree(self):
        sup.write_claim(self.repo, "LK-D-033", implementation=[], tests=[], compatibility_target=None)
        broken_head = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_claim(self.repo, "LK-D-033", implementation=[], tests=[], compatibility_target="1.52.4", commit=True)
        with self.assertRaises(drift.RevisionError):
            drift.run_check_drift(str(self.repo), self.base, broken_head)

    def test_candidate_head_matching_working_tree_runs_normally(self):
        """The ordinary, correctly-configured case (working tree checked
        out at exactly candidate_head) is unaffected by the guard."""
        sup.write_claim(self.repo, "LK-D-034", implementation=[], tests=[], compatibility_target="1.52.4")
        report = drift.run_check_drift(str(self.repo), self.base, "HEAD")
        self.assertFalse(report.has_findings)

    def test_integrity_checks_read_candidate_head_content_not_working_tree(self):
        """Direct proof the register snapshot itself is revision-aware:
        a claim malformed at an EARLIER revision but fixed by HEAD must
        not be flagged when candidate_head is HEAD, and a register
        state only ever committed at a NAMED non-HEAD revision is read
        correctly when that revision is explicitly the candidate_head."""
        sup.write_malformed_record(self.repo, "LK-D-035")
        malformed_head = sup.git_rev_parse(self.repo, "HEAD")
        # Fix it by removing the bad file entirely at a later commit.
        (self.repo / sup.DEFAULT_REGISTER_RELATIVE / "LK-D-035.yaml").unlink()
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "remove malformed record")

        # Evaluated against the fixed HEAD: no finding.
        report_fixed = drift.run_check_drift(str(self.repo), self.base, "HEAD")
        self.assertEqual(
            [f for f in report_fixed.integrity_findings if f.get("check") == "malformed_record"], []
        )

        # Evaluated against the earlier, still-malformed commit as its
        # OWN candidate_head (checking it out first, so the guard
        # passes): the finding is correctly attributed to that revision.
        sup.run_git(self.repo, "checkout", "-q", malformed_head)
        report_malformed = drift.run_check_drift(str(self.repo), self.base, malformed_head)
        self.assertTrue(
            any(f.get("check") == "malformed_record" for f in report_malformed.integrity_findings)
        )

    def test_uncommitted_reference_removal_does_not_silently_pass(self):
        """Codex finding, PR #12 commit 4bf81dc: HEAD matching
        candidate_head is not enough -- an *uncommitted* removal of the
        flagged reference must not bypass the check just because HEAD
        itself still names the real, committed, flagged state."""
        sup.write_claim(self.repo, "LK-D-036", implementation=["pkg/dirty.py:func"], tests=[])
        _commit_file(self.repo, "pkg/dirty.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        _commit_file(self.repo, "pkg/dirty.py", "def func(): return 1\n")
        head = sup.git_rev_parse(self.repo, "HEAD")
        # Uncommitted: remove the claim's own reference to the changed
        # path, without committing it.
        sup.write_claim(self.repo, "LK-D-036", implementation=[], tests=[], commit=False)
        with self.assertRaises(drift.RevisionError):
            drift.run_check_drift(str(self.repo), base, head)

    def test_untracked_disposition_does_not_silently_pass(self):
        """Codex finding, PR #12 commit 4bf81dc: an untracked (never
        committed) disposition sidecar must not be able to clear a
        finding -- it is not part of candidate_head's own committed
        state."""
        sup.write_claim(self.repo, "LK-D-037", implementation=["pkg/dirty2.py:func"], tests=[])
        _commit_file(self.repo, "pkg/dirty2.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        before_blob = sup.git_blob(self.repo, base, "pkg/dirty2.py")
        _commit_file(self.repo, "pkg/dirty2.py", "def func(): return 1\n")
        head = sup.git_rev_parse(self.repo, "HEAD")
        after_blob = sup.git_blob(self.repo, head, "pkg/dirty2.py")
        sup.write_disposition(
            self.repo, "LK-D-037",
            acknowledged_paths=[{"path": "pkg/dirty2.py", "reviewed_before_blob": before_blob, "reviewed_after_blob": after_blob}],
            commit=False,
        )
        with self.assertRaises(drift.RevisionError):
            drift.run_check_drift(str(self.repo), base, head)

    def test_axiom_local_event_log_is_not_treated_as_dirty(self):
        """The dirty-tree guard must not false-positive on the
        by-design .axiom-local/events.jsonl side effect every prior
        api.impacted() call writes -- otherwise every check-drift call
        after the first one in a given checkout would spuriously fail
        closed."""
        sup.write_claim(self.repo, "LK-D-038", implementation=[], tests=[])
        # A prior call writes the event log as an untracked side effect.
        drift.run_check_drift(str(self.repo), self.base, "HEAD")
        self.assertTrue((self.repo / ".axiom-local" / "events.jsonl").exists())
        # A second call must not be rejected as "dirty" because of it.
        report = drift.run_check_drift(str(self.repo), self.base, "HEAD")
        self.assertFalse(report.has_findings)

    def test_identity_check_ignores_nested_examples_directory(self):
        """Codex finding, PR #12 commit 4bf81dc: a file in a nested
        subdirectory of the register (an examples/ convention neither
        register loader ever descends into) changing its own id field
        must not be reported as identity_changed -- it was never part
        of the register in the first place."""
        nested = self.repo / sup.DEFAULT_REGISTER_RELATIVE / "examples" / "example.yaml"
        nested.parent.mkdir(parents=True, exist_ok=True)
        nested.write_text("id: EXAMPLE-1\narea: demo\nkind: compatible\n", encoding="utf-8")
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "add nested example")
        base = sup.git_rev_parse(self.repo, "HEAD")
        nested.write_text("id: EXAMPLE-2\narea: demo\nkind: compatible\n", encoding="utf-8")
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "change nested example id")
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertEqual([f for f in report.obligation_findings if f.get("check") == "identity_changed"], [])

    def test_malformed_acknowledged_paths_entry_does_not_crash_or_silently_pass(self):
        """Codex finding, PR #12 commit 4bf81dc: a disposition whose
        acknowledged_paths entries are not well-formed mappings must be
        reported as malformed, never crash (AttributeError) nor pass
        silently because the shape was never actually validated."""
        sup.write_claim(self.repo, "LK-D-039", implementation=["pkg/shape.py:func"], tests=[])
        _commit_file(self.repo, "pkg/shape.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        _commit_file(self.repo, "pkg/shape.py", "def func(): return 1\n")
        sup.write_disposition(self.repo, "LK-D-039", acknowledged_paths=["pkg/shape.py"])
        head = sup.git_rev_parse(self.repo, "HEAD")
        report = drift.run_check_drift(str(self.repo), base, head)
        self.assertTrue(any(f.get("check") == "malformed_disposition" and f.get("claim_id") == "LK-D-039" for f in report.obligation_findings))


class CliExitCodeTests(DriftTestCase):
    def test_exit_0_clean(self):
        """AC32 (0)."""
        sup.write_claim(self.repo, "LK-D-030", implementation=[], tests=[])
        code = cli.main(["--repo-root", str(self.repo), "check-drift", "--base-ref", self.base, "--candidate-head", "HEAD"])
        self.assertEqual(code, 0)

    def test_exit_1_findings(self):
        """AC32 (1)."""
        sup.write_claim(self.repo, "LK-D-031", compatibility_target=None, implementation=[], tests=[])
        code = cli.main(["--repo-root", str(self.repo), "check-drift", "--base-ref", self.base, "--candidate-head", "HEAD"])
        self.assertEqual(code, 1)

    def test_exit_2_unresolvable_revision(self):
        """AC32 (2)."""
        code = cli.main(["--repo-root", str(self.repo), "check-drift", "--base-ref", "no-such-rev", "--candidate-head", "HEAD"])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
