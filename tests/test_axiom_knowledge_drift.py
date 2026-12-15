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

import yaml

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

    def test_unmoved_claim_not_double_flagged_under_ambiguous_project_wide_divergence(self):
        """Finding E, prompt 013's own exact fixture: claim A (1.0->2.0)
        and claim B (1.0->3.0) diverge from the SAME base value; claim C
        stays unchanged at 1.0. Per-claim scoping (Codex round 3) already
        correctly resolves A and B against their own specific
        transitions, but previously still raised TWO separate,
        contradictory "not yet re-pinned" findings against the unmoved
        claim C (once per divergent transition) -- an impossible
        disposition requirement, since C cannot satisfy both at once.
        C must instead receive exactly one upstream_transition_conflict
        finding naming both observed targets, and A/B must each still
        receive their own unambiguous, individually dispositionable
        upstream_bump finding."""
        sup.write_claim(self.repo, "LK-D-009", implementation=[], tests=[], compatibility_target="1.0")
        sup.write_claim(self.repo, "LK-D-010", implementation=[], tests=[], compatibility_target="1.0")
        sup.write_claim(self.repo, "LK-D-011", implementation=[], tests=[], compatibility_target="1.0")
        base = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_claim(self.repo, "LK-D-009", implementation=[], tests=[], compatibility_target="2.0", commit=True)
        sup.write_claim(self.repo, "LK-D-010", implementation=[], tests=[], compatibility_target="3.0", commit=True)
        # LK-D-011 untouched -- stays at 1.0.
        report = drift.run_check_drift(str(self.repo), base, "HEAD")

        a_findings = [f for f in report.obligation_findings if f.get("claim_id") == "LK-D-009"]
        b_findings = [f for f in report.obligation_findings if f.get("claim_id") == "LK-D-010"]
        c_findings = [f for f in report.obligation_findings if f.get("claim_id") == "LK-D-011"]

        self.assertEqual(len(a_findings), 1, a_findings)
        self.assertEqual(a_findings[0]["check"], "upstream_bump")
        self.assertEqual(len(b_findings), 1, b_findings)
        self.assertEqual(b_findings[0]["check"], "upstream_bump")

        self.assertEqual(len(c_findings), 1, c_findings)  # not two contradictory findings
        self.assertEqual(c_findings[0]["check"], "upstream_transition_conflict")
        self.assertEqual(sorted(c_findings[0]["observed_targets"]), ["2.0", "3.0"])

    def test_claim_with_project_dropped_at_head_is_not_silently_skipped(self):
        """Independent review finding on this PR's own prompt-013
        corrective round (not one of findings A-E, surfaced during
        fresh-context verification of the fix for finding E):
        `detect_upstream_changes` names a transition's group using
        `head.project or base.project` (a fallback, since `project` can
        itself be dropped from `upstream` alongside a legitimate
        `compatibility_target` bump), but the per-claim matching loop
        previously checked only the claim's own HEAD-side `project`
        field with no equivalent fallback -- so a claim whose `upstream`
        block drops `project` at head, while still bumping
        `compatibility_target`, was silently skipped from the very
        group its own transition created: a real, ordinary,
        single-claim transition (no divergence, no other claims in the
        project at all) produced zero findings at all, contradicting
        this gate's own "every claim actually touched by an observed
        transition requires a matching disposition, full stop" rule."""
        path = sup.write_claim(self.repo, "LK-D-015", implementation=[], tests=[], compatibility_target="1.0")
        base = sup.git_rev_parse(self.repo, "HEAD")
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        del raw["upstream"]["project"]
        raw["upstream"]["compatibility_target"] = "5.0"
        path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "bump compatibility_target, drop project")
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("claim_id") == "LK-D-015" and f.get("check") == "upstream_bump" for f in report.obligation_findings), report.obligation_findings)

    def test_ambiguous_claim_still_clearable_by_an_explicit_waiver(self):
        """The conflict itself is still an ordinary, dispositionable
        obligation -- not a permanently un-clearable fail state. An
        owner who has actually reviewed the ambiguity can still waive
        it, bound to the SPECIFIC (base, head) pair they reviewed, via
        the ordinary acknowledged_upstream_transition mechanism."""
        sup.write_claim(self.repo, "LK-D-012", implementation=[], tests=[], compatibility_target="1.0")
        sup.write_claim(self.repo, "LK-D-013", implementation=[], tests=[], compatibility_target="1.0")
        sup.write_claim(self.repo, "LK-D-014", implementation=[], tests=[], compatibility_target="1.0")
        base = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_claim(self.repo, "LK-D-012", implementation=[], tests=[], compatibility_target="2.0", commit=True)
        sup.write_claim(self.repo, "LK-D-013", implementation=[], tests=[], compatibility_target="3.0", commit=True)
        sup.write_disposition(
            self.repo, "LK-D-014", disposition="waived",
            acknowledged_upstream_transition={"from": "1.0", "to": "2.0"},
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        c_findings = [f for f in report.obligation_findings if f.get("claim_id") == "LK-D-014"]
        self.assertEqual(c_findings, [])
        self.assertTrue(any(w.get("claim_id") == "LK-D-014" for w in report.applied_waivers))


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


class DispositionSchemaIntegrityTests(DriftTestCase):
    """Finding D, prompt 013: deterministic validation of a disposition
    sidecar's own shape, reported as an actionable `malformed_disposition`/
    `duplicate_disposition` finding rather than crashing, silently
    disappearing or silently overwriting another sidecar."""

    def test_wrong_enclosing_field_type_does_not_crash(self):
        """The prompt's own example: acknowledged_paths: 42 -- `42 or []`
        evaluates to 42 (truthy), so iterating it directly raised an
        uncaught TypeError rather than being reported."""
        sup.write_claim(self.repo, "LK-D-050", implementation=["pkg/x.py:func"], tests=[])
        _commit_file(self.repo, "pkg/x.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        _commit_file(self.repo, "pkg/x.py", "def func(): return 1\n")
        head = sup.git_rev_parse(self.repo, "HEAD")
        directory = self.repo / "knowledge" / "impact-dispositions"
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "LK-D-050.yaml").write_text(
            "claim_id: LK-D-050\ndisposition: acknowledged\nreviewed_by: someone\n"
            "reviewed_date: 2026-12-14\nacknowledged_paths: 42\n",
            encoding="utf-8",
        )
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "add disposition with wrong-typed field")
        report = drift.run_check_drift(str(self.repo), base, "HEAD")  # must not raise
        self.assertTrue(any(f.get("check") == "malformed_disposition" and f.get("claim_id") == "LK-D-050" for f in report.obligation_findings))

    def test_duplicate_disposition_identity_rejects_both(self):
        """Two sidecars with different filenames both declaring the same
        claim_id -- picking either one silently discards the other's own
        review. Both must be rejected, never one silently chosen."""
        sup.write_claim(self.repo, "LK-D-051", implementation=["pkg/y.py:func"], tests=[])
        _commit_file(self.repo, "pkg/y.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        before_blob = sup.git_blob(self.repo, base, "pkg/y.py")
        _commit_file(self.repo, "pkg/y.py", "def func(): return 1\n")
        head = sup.git_rev_parse(self.repo, "HEAD")
        after_blob = sup.git_blob(self.repo, head, "pkg/y.py")
        directory = self.repo / "knowledge" / "impact-dispositions"
        directory.mkdir(parents=True, exist_ok=True)
        for filename in ("LK-D-051.yaml", "LK-D-051-duplicate.yaml"):
            (directory / filename).write_text(
                yaml.safe_dump({
                    "claim_id": "LK-D-051", "disposition": "acknowledged",
                    "reviewed_by": "someone", "reviewed_date": "2026-12-14",
                    "acknowledged_paths": [{"path": "pkg/y.py", "reviewed_before_blob": before_blob, "reviewed_after_blob": after_blob}],
                }),
                encoding="utf-8",
            )
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "add two dispositions for the same claim_id")
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("check") == "duplicate_disposition" and f.get("claim_id") == "LK-D-051" for f in report.obligation_findings))
        # Neither copy is trusted to clear the real, underlying finding.
        self.assertTrue(any(f.get("claim_id") == "LK-D-051" and f.get("check") != "duplicate_disposition" for f in report.obligation_findings))

    def test_filename_claim_id_mismatch_rejected(self):
        """A sidecar named LK-D-052.yaml whose own claim_id field names a
        DIFFERENT claim must not silently bind to that other claim."""
        sup.write_claim(self.repo, "LK-D-052", implementation=["pkg/z.py:func"], tests=[])
        _commit_file(self.repo, "pkg/z.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        before_blob = sup.git_blob(self.repo, base, "pkg/z.py")
        _commit_file(self.repo, "pkg/z.py", "def func(): return 1\n")
        head = sup.git_rev_parse(self.repo, "HEAD")
        after_blob = sup.git_blob(self.repo, head, "pkg/z.py")
        directory = self.repo / "knowledge" / "impact-dispositions"
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "LK-D-052.yaml").write_text(
            yaml.safe_dump({
                "claim_id": "LK-D-999-wrong", "disposition": "acknowledged",
                "reviewed_by": "someone", "reviewed_date": "2026-12-14",
                "acknowledged_paths": [{"path": "pkg/z.py", "reviewed_before_blob": before_blob, "reviewed_after_blob": after_blob}],
            }),
            encoding="utf-8",
        )
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "add mismatched disposition")
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("check") == "malformed_disposition" and "LK-D-052" in str(f.get("path", "")) for f in report.obligation_findings))
        # LK-D-052's own real finding is still unresolved -- not
        # silently cleared by a sidecar that was never actually its own.
        self.assertTrue(any(f.get("claim_id") == "LK-D-052" and f.get("check") != "malformed_disposition" for f in report.obligation_findings))


class MalformedDispositionFieldRegressionMatrixTests(DriftTestCase):
    """Prompt 014's own required "small table-driven regression matrix
    covering existing ... disposition field types, including ...
    invalid blob hashes and incomplete transition structures" -- each
    case must be reported as `malformed_disposition`, never silently
    treated as an ordinary "doesn't cover this finding" mismatch (which
    an unguarded `==` comparison against a non-string/incomplete value
    would otherwise produce, indistinguishably from a genuinely
    unreviewed finding)."""

    _CASES = [
        ("before_blob_int", {"acknowledged_paths": [{"path": "pkg/x.py", "reviewed_before_blob": 12345, "reviewed_after_blob": "deadbeef"}]}),
        ("after_blob_list", {"acknowledged_paths": [{"path": "pkg/x.py", "reviewed_before_blob": "deadbeef", "reviewed_after_blob": ["deadbeef"]}]}),
        ("before_blob_empty_string", {"acknowledged_paths": [{"path": "pkg/x.py", "reviewed_before_blob": "", "reviewed_after_blob": "deadbeef"}]}),
        ("transition_missing_to", {"acknowledged_upstream_transition": {"from": "1.0"}}),
        ("transition_missing_from", {"acknowledged_upstream_transition": {"to": "2.0"}}),
        ("transition_empty_from", {"acknowledged_upstream_transition": {"from": "", "to": "2.0"}}),
        ("transition_non_string_to", {"acknowledged_upstream_transition": {"from": "1.0", "to": 2}}),
    ]

    def test_malformed_disposition_field_matrix(self):
        for name, fields in self._CASES:
            with self.subTest(case=name):
                tmp = tempfile.TemporaryDirectory()
                self.addCleanup(tmp.cleanup)
                repo = sup.make_repo(Path(tmp.name))
                claim_id = f"LK-MATRIX-{name.upper()}"
                sup.write_claim(repo, claim_id, implementation=[], tests=[])
                sup.write_disposition(repo, claim_id, **fields)
                report = drift.run_check_drift(str(repo), "HEAD", "HEAD")  # must not raise
                self.assertTrue(
                    any(f.get("check") == "malformed_disposition" and f.get("claim_id") == claim_id for f in report.obligation_findings),
                    f"{name}: expected this shape to be reported malformed, was accepted silently: {report.obligation_findings}",
                )


class ObligationTypeBindingTests(DriftTestCase):
    """Finding B, prompt 013: a disposition's `acknowledged_paths` entry
    must name the specific obligation type it was reviewed against
    (`modified`/`deleted`/`renamed`/`removed_dependency`); an
    acknowledgement of one must not silently clear a materially
    different one on the same path."""

    def test_deletion_acknowledged_with_correct_obligation_passes(self):
        sup.write_claim(self.repo, "LK-D-060", implementation=["pkg/gone.py:func"], tests=[])
        _commit_file(self.repo, "pkg/gone.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        before_blob = sup.git_blob(self.repo, base, "pkg/gone.py")
        _delete_file(self.repo, "pkg/gone.py")
        head = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_disposition(
            self.repo, "LK-D-060",
            acknowledged_paths=[{
                "path": "pkg/gone.py", "obligation": "deleted",
                "reviewed_before_blob": before_blob, "reviewed_after_blob": "absent",
            }],
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertEqual([f for f in report.obligation_findings if f.get("claim_id") == "LK-D-060"], [])

    def test_modification_acknowledgement_does_not_cover_a_later_deletion(self):
        """A disposition that genuinely acknowledged an earlier content
        MODIFICATION of this path must not also clear the path's own
        later DELETION just because an old-style entry (no obligation
        field, defaulting to "modified") happens to share the same
        `path` key -- obligation defaults to "modified", which does not
        equal "deleted"."""
        sup.write_claim(self.repo, "LK-D-061", implementation=["pkg/gone2.py:func"], tests=[])
        _commit_file(self.repo, "pkg/gone2.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        before_blob = sup.git_blob(self.repo, base, "pkg/gone2.py")
        _delete_file(self.repo, "pkg/gone2.py")
        head = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_disposition(
            self.repo, "LK-D-061",
            # No "obligation" field -- defaults to "modified", not "deleted".
            acknowledged_paths=[{"path": "pkg/gone2.py", "reviewed_before_blob": before_blob, "reviewed_after_blob": "absent"}],
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("claim_id") == "LK-D-061" for f in report.obligation_findings))

    def test_rename_acknowledged_with_correct_destination_passes(self):
        sup.write_claim(self.repo, "LK-D-062", implementation=["pkg/old_name.py:func"], tests=[])
        _commit_file(self.repo, "pkg/old_name.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        before_blob = sup.git_blob(self.repo, base, "pkg/old_name.py")
        sup.run_git(self.repo, "mv", "pkg/old_name.py", "pkg/new_name.py")
        sup.run_git(self.repo, "commit", "-q", "-m", "rename")
        head = sup.git_rev_parse(self.repo, "HEAD")
        after_blob = sup.git_blob(self.repo, head, "pkg/new_name.py")
        sup.write_disposition(
            self.repo, "LK-D-062",
            acknowledged_paths=[{
                "path": "pkg/old_name.py", "obligation": "renamed", "renamed_to": "pkg/new_name.py",
                "reviewed_before_blob": before_blob, "reviewed_after_blob": after_blob,
            }],
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertEqual([f for f in report.obligation_findings if f.get("claim_id") == "LK-D-062"], [])

    def test_rename_acknowledgement_does_not_cover_an_actual_deletion(self):
        """A disposition bound to "renamed to pkg/new_name.py" must not
        also clear a DIFFERENT, later commit range where the same path
        was simply deleted outright -- obligation type AND destination
        identity must both match."""
        sup.write_claim(self.repo, "LK-D-063", implementation=["pkg/maybe_renamed.py:func"], tests=[])
        _commit_file(self.repo, "pkg/maybe_renamed.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        before_blob = sup.git_blob(self.repo, base, "pkg/maybe_renamed.py")
        _delete_file(self.repo, "pkg/maybe_renamed.py")  # plain deletion, not a rename
        head = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_disposition(
            self.repo, "LK-D-063",
            acknowledged_paths=[{
                "path": "pkg/maybe_renamed.py", "obligation": "renamed", "renamed_to": "pkg/somewhere_else.py",
                "reviewed_before_blob": before_blob, "reviewed_after_blob": "irrelevant",
            }],
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("claim_id") == "LK-D-063" for f in report.obligation_findings))

    def test_removed_dependency_requires_its_own_obligation_type(self):
        """AC42's own shape (content unchanged, reference removed) --
        a disposition entry that defaults to "modified" (no explicit
        obligation) must not clear a removed_dependency finding purely
        because the path+before/after-blob happens to coincide (here:
        content genuinely unchanged, so before == after for BOTH an
        ordinary unmodified read and a stale leftover disposition)."""
        sup.write_claim(self.repo, "LK-D-064", implementation=["pkg/dep3.py:func"], tests=[])
        _commit_file(self.repo, "pkg/dep3.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        blob = sup.git_blob(self.repo, base, "pkg/dep3.py")
        sup.write_claim(self.repo, "LK-D-064", implementation=[], tests=[], commit=True)  # reference removed only
        head = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_disposition(
            self.repo, "LK-D-064",
            # No "obligation" field -- defaults to "modified".
            acknowledged_paths=[{"path": "pkg/dep3.py", "reviewed_before_blob": blob, "reviewed_after_blob": blob}],
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("claim_id") == "LK-D-064" and f.get("check") == "removed_dependency" for f in report.obligation_findings))

    def test_removed_dependency_acknowledged_with_correct_obligation_passes(self):
        sup.write_claim(self.repo, "LK-D-065", implementation=["pkg/dep4.py:func"], tests=[])
        _commit_file(self.repo, "pkg/dep4.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        blob = sup.git_blob(self.repo, base, "pkg/dep4.py")
        sup.write_claim(self.repo, "LK-D-065", implementation=[], tests=[], commit=True)
        head = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_disposition(
            self.repo, "LK-D-065",
            acknowledged_paths=[{
                "path": "pkg/dep4.py", "obligation": "removed_dependency", "field": "implementation",
                "reviewed_before_blob": blob, "reviewed_after_blob": blob,
            }],
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertEqual([f for f in report.obligation_findings if f.get("claim_id") == "LK-D-065"], [])

    def test_invalid_obligation_value_is_malformed(self):
        sup.write_claim(self.repo, "LK-D-066", implementation=["pkg/dep5.py:func"], tests=[])
        _commit_file(self.repo, "pkg/dep5.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        before_blob = sup.git_blob(self.repo, base, "pkg/dep5.py")
        _commit_file(self.repo, "pkg/dep5.py", "def func(): return 1\n")
        head = sup.git_rev_parse(self.repo, "HEAD")
        after_blob = sup.git_blob(self.repo, head, "pkg/dep5.py")
        sup.write_disposition(
            self.repo, "LK-D-066",
            acknowledged_paths=[{
                "path": "pkg/dep5.py", "obligation": "not-a-real-obligation",
                "reviewed_before_blob": before_blob, "reviewed_after_blob": after_blob,
            }],
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("check") == "malformed_disposition" and f.get("claim_id") == "LK-D-066" for f in report.obligation_findings))

    def test_renamed_obligation_missing_renamed_to_is_malformed(self):
        sup.write_claim(self.repo, "LK-D-067", implementation=["pkg/dep6.py:func"], tests=[])
        _commit_file(self.repo, "pkg/dep6.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        before_blob = sup.git_blob(self.repo, base, "pkg/dep6.py")
        _commit_file(self.repo, "pkg/dep6.py", "def func(): return 1\n")
        head = sup.git_rev_parse(self.repo, "HEAD")
        after_blob = sup.git_blob(self.repo, head, "pkg/dep6.py")
        sup.write_disposition(
            self.repo, "LK-D-067",
            acknowledged_paths=[{
                "path": "pkg/dep6.py", "obligation": "renamed",
                "reviewed_before_blob": before_blob, "reviewed_after_blob": after_blob,
            }],
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("check") == "malformed_disposition" and f.get("claim_id") == "LK-D-067" for f in report.obligation_findings))

    def test_removed_dependency_missing_field_is_malformed(self):
        """Prompt 014: a `removed_dependency` entry naming no `field` at
        all cannot bind to any specific reference relationship -- must
        be reported, not silently treated as covering every field."""
        sup.write_claim(self.repo, "LK-D-068", implementation=["pkg/dep7.py:func"], tests=[])
        _commit_file(self.repo, "pkg/dep7.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        blob = sup.git_blob(self.repo, base, "pkg/dep7.py")
        sup.write_claim(self.repo, "LK-D-068", implementation=[], tests=[], commit=True)
        sup.write_disposition(
            self.repo, "LK-D-068",
            acknowledged_paths=[{
                "path": "pkg/dep7.py", "obligation": "removed_dependency",
                "reviewed_before_blob": blob, "reviewed_after_blob": blob,
            }],
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(any(f.get("check") == "malformed_disposition" and f.get("claim_id") == "LK-D-068" for f in report.obligation_findings))

    def test_removed_dependency_disposition_does_not_cover_a_different_fields_relationship_on_the_same_path(self):
        """Prompt 014's own reproduced finding: a claim's `implementation`
        and `tests` fields can both name the same underlying file as two
        distinct, separately-removable reference relationships
        (extract_dependency_paths's (field, path) pairing). A disposition
        that names `field: implementation` must never also clear the
        `tests` field's own, separately unreviewed removal on that same
        path -- reproduced as a real counterexample before this fix
        existed (one disposition entry with no `field` cleared both)."""
        sup.write_claim(
            self.repo, "LK-D-069",
            implementation=["pkg/shared.py:func"], tests=["pkg/shared.py::test_func"],
        )
        _commit_file(self.repo, "pkg/shared.py", "def func(): pass\n\ndef test_func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        blob = sup.git_blob(self.repo, base, "pkg/shared.py")
        sup.write_claim(self.repo, "LK-D-069", implementation=[], tests=[], commit=True)
        sup.write_disposition(
            self.repo, "LK-D-069",
            acknowledged_paths=[{
                "path": "pkg/shared.py", "obligation": "removed_dependency", "field": "implementation",
                "reviewed_before_blob": blob, "reviewed_after_blob": blob,
            }],
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        findings = [f for f in report.obligation_findings if f.get("claim_id") == "LK-D-069"]
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["check"], "removed_dependency")
        self.assertEqual(findings[0]["field"], "tests")

    def test_removed_dependency_disposition_covering_both_fields_clears_both(self):
        """Positive case: once each field's own relationship is
        separately reviewed and acknowledged, both clear."""
        sup.write_claim(
            self.repo, "LK-D-070",
            implementation=["pkg/shared2.py:func"], tests=["pkg/shared2.py::test_func"],
        )
        _commit_file(self.repo, "pkg/shared2.py", "def func(): pass\n\ndef test_func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        blob = sup.git_blob(self.repo, base, "pkg/shared2.py")
        sup.write_claim(self.repo, "LK-D-070", implementation=[], tests=[], commit=True)
        sup.write_disposition(
            self.repo, "LK-D-070",
            acknowledged_paths=[
                {
                    "path": "pkg/shared2.py", "obligation": "removed_dependency", "field": "implementation",
                    "reviewed_before_blob": blob, "reviewed_after_blob": blob,
                },
                {
                    "path": "pkg/shared2.py", "obligation": "removed_dependency", "field": "tests",
                    "reviewed_before_blob": blob, "reviewed_after_blob": blob,
                },
            ],
        )
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertEqual([f for f in report.obligation_findings if f.get("claim_id") == "LK-D-070"], [])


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

    def test_non_ascii_register_filename_is_not_silently_dropped(self):
        """Native Codex review of this PR's own prompt-013 corrective
        round (commit 0668b65): `_ls_register_files` used
        `git ls-tree --name-only`'s default (quoted) output, so a
        register file named `café.yaml` was emitted quoted
        (`"caf\\303\\251.yaml"`), never matching
        `.endswith(REGISTER_FILE_SUFFIX)` -- silently dropping it from
        every scan this function backs, including the integrity checks
        that should have caught its own invalid
        `compatibility_target: latest`."""
        sup.write_claim(self.repo, "LK-D-053", filename="café", compatibility_target="latest")
        report = self.run_drift()
        self.assertTrue(any(f.get("check") == "source_revision" and f.get("claim_id") == "LK-D-053" for f in report.integrity_findings), report.integrity_findings)

    def test_non_string_compatibility_target_does_not_crash_transition_detection(self):
        """Native Codex review of this PR's own prompt-013 corrective
        round (commit 0668b65): a claim whose `compatibility_target`
        changes from a string to a YAML mapping is correctly flagged
        by `check_source_revisions`, but `detect_upstream_changes`
        subsequently tried to insert the unhashable mapping into a
        `set`, raising an uncaught TypeError and crashing the whole
        gate instead of leaving this one unresolvable transition to
        the integrity check alone."""
        sup.write_claim(self.repo, "LK-D-054", compatibility_target="1.0")
        base = sup.git_rev_parse(self.repo, "HEAD")
        path = self.repo / sup.DEFAULT_REGISTER_RELATIVE / "LK-D-054.yaml"
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        raw["upstream"]["compatibility_target"] = {"bad": "target"}
        path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "corrupt compatibility_target")
        report = drift.run_check_drift(str(self.repo), base, "HEAD")  # must not raise
        self.assertTrue(any(f.get("check") == "source_revision" and f.get("claim_id") == "LK-D-054" for f in report.integrity_findings), report.integrity_findings)

    def test_non_string_project_excluded_from_transition_detection_not_silently_admitted(self):
        """Prompt 014's own finding, and the gap independent review then
        found in the first attempt to fix it: a non-string
        `upstream.project` (e.g. `project: 42`) must not silently
        admit a genuine `compatibility_target` bump into
        `detect_upstream_changes`'s result set, and must be reported by
        `check_source_revisions` regardless of `kind` (never only for
        an ordinary `kind: compatible` claim -- the first fix's own
        check lived inside the `compatibility_target`-only kind
        exemption, reopening this exact silent-zero-findings gap for
        `kind: unsupported`/`unexplained_mismatch` claims)."""
        for kind in ("compatible", "unsupported", "unexplained_mismatch"):
            with self.subTest(kind=kind):
                claim_id = f"LK-D-055-{kind}"
                sup.write_claim(self.repo, claim_id, kind=kind, compatibility_target="1.0", implementation=[], tests=[])
                base = sup.git_rev_parse(self.repo, "HEAD")
                path = self.repo / sup.DEFAULT_REGISTER_RELATIVE / f"{claim_id}.yaml"
                raw = yaml.safe_load(path.read_text(encoding="utf-8"))
                raw["upstream"] = {"project": 42, "compatibility_target": "2.0"}
                path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
                sup.run_git(self.repo, "add", "-A")
                sup.run_git(self.repo, "commit", "-q", "-m", f"bump under malformed project, kind={kind}")
                head = sup.git_rev_parse(self.repo, "HEAD")
                report = drift.run_check_drift(str(self.repo), base, head)
                self.assertTrue(report.has_findings, f"kind={kind}: a real, undisposed transition under a malformed project must never produce zero findings")
                self.assertTrue(
                    any(f.get("claim_id") == claim_id and "project" in f.get("reason", "") for f in report.integrity_findings),
                    f"kind={kind}: {report.integrity_findings}",
                )


class PathCanonicalizationTests(DriftTestCase):
    def test_leading_dot_slash_reference_still_detects_modification(self):
        """Found by native Codex review of this PR's own prompt-014
        corrective commit: `implementation: ["./pkg/mod2.py:func"]`
        extracted literally (with the leading `./` preserved) never
        equality-matched `pkg/mod2.py` as Git's own diff reports it,
        so a real, undisposed modification to the referenced file
        produced zero findings anywhere -- a silent consumer-validation
        bypass via path spelling alone."""
        sup.write_claim(self.repo, "LK-D-071", implementation=["./pkg/mod2.py:func"], tests=[])
        _commit_file(self.repo, "pkg/mod2.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        _commit_file(self.repo, "pkg/mod2.py", "def func(): return 1\n")
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(
            any(f.get("claim_id") == "LK-D-071" for f in report.obligation_findings),
            report.obligation_findings,
        )

    def test_bare_directory_reference_does_not_silently_bypass_the_whole_gate(self):
        """Found by native Codex review of this PR's own prompt-014
        corrective commit: `implementation: ["pkg"]` (a bare directory
        name, SS5.5.1's leading-token fallback, no structured
        separator) passed `check_unresolved_references` (a directory's
        own tree object answers "exists" under the old `cat-file -e`
        check), and a real, undisposed modification to a file inside
        that directory produced zero findings anywhere -- end-to-end
        through `run_check_drift`, not only the unit-level existence
        check."""
        sup.write_claim(self.repo, "LK-D-075", implementation=["pkg"], tests=[])
        _commit_file(self.repo, "pkg/mod.py", "def func(): pass\n")
        base = sup.git_rev_parse(self.repo, "HEAD")
        _commit_file(self.repo, "pkg/mod.py", "def func(): return 1\n")
        report = drift.run_check_drift(str(self.repo), base, "HEAD")
        self.assertTrue(report.has_findings, report)
        self.assertTrue(
            any(f.get("claim_id") == "LK-D-075" and f.get("field") == "implementation" for f in report.integrity_findings),
            report.integrity_findings,
        )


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
        `old_head` is no longer an ancestor of the new head. Wired into
        `resolve_revisions`'s `--mode push` path as of finding A,
        prompt 013 -- see `PushModeTests`, below, for the end-to-end
        demonstration through the actual CLI."""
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


class PushModeTests(DriftTestCase):
    """Finding A, prompt 013: AC47 end-to-end, through the actual CLI
    entry point (`cli.main`), not only the underlying `_is_ancestor`
    primitive -- a real fast-forward push passes and correctly detects
    its own content change; a real non-fast-forward (force-pushed)
    update is rejected closed; an ordinary divergent PR is unaffected,
    since it uses `--mode pull-request` (the default), never `push`."""

    def test_pull_request_mode_is_the_default_and_unaffected_by_a_divergent_base(self):
        """The ordinary AC37 scenario (the PR's own base branch legitimately
        advances past the fork point) must still pass under the CLI's
        default mode -- `--mode` is never required for an ordinary PR."""
        sup.write_claim(self.repo, "LK-D-043", implementation=[], tests=[])
        fork_point = sup.git_rev_parse(self.repo, "HEAD")
        sup.run_git(self.repo, "checkout", "-q", "-b", "feature")
        _commit_file(self.repo, "pkg/feature_only.py", "# feature\n")
        feature_head = sup.git_rev_parse(self.repo, "HEAD")
        sup.run_git(self.repo, "checkout", "-q", self.main_branch)
        _commit_file(self.repo, "pkg/base_only.py", "# base-only, lands after the fork\n")
        base_head = sup.git_rev_parse(self.repo, "HEAD")
        sup.run_git(self.repo, "checkout", "-q", "feature")

        code = cli.main([
            "--repo-root", str(self.repo), "check-drift",
            "--base-ref", base_head, "--candidate-head", feature_head,
        ])
        self.assertEqual(code, 0)

    def test_push_mode_fast_forward_passes_and_detects_its_own_change(self):
        sup.write_claim(self.repo, "LK-D-044", implementation=["pkg/pushed.py:func"], tests=[])
        _commit_file(self.repo, "pkg/pushed.py", "def func(): pass\n")
        before = sup.git_rev_parse(self.repo, "HEAD")
        _commit_file(self.repo, "pkg/pushed.py", "def func(): return 1\n")  # fast-forward, linear
        after = sup.git_rev_parse(self.repo, "HEAD")

        code = cli.main([
            "--repo-root", str(self.repo), "check-drift",
            "--base-ref", before, "--candidate-head", after, "--mode", "push",
        ])
        self.assertEqual(code, 1)  # a real finding: the referenced source changed, no disposition

    def test_push_mode_non_fast_forward_rejected_closed(self):
        sup.write_claim(self.repo, "LK-D-045", implementation=[], tests=[])
        before_push = sup.git_rev_parse(self.repo, "HEAD")
        _commit_file(self.repo, "pkg/a.py", "# a\n")
        old_head = sup.git_rev_parse(self.repo, "HEAD")  # what a previous push last validated
        sup.run_git(self.repo, "reset", "-q", "--hard", before_push)
        _commit_file(self.repo, "pkg/b.py", "# b, a force-push rewrites history from before old_head\n")
        rewritten_head = sup.git_rev_parse(self.repo, "HEAD")

        code = cli.main([
            "--repo-root", str(self.repo), "check-drift",
            "--base-ref", old_head, "--candidate-head", rewritten_head, "--mode", "push",
        ])
        self.assertEqual(code, 2)  # rejected closed, never silently evaluated as changes == []

    def test_push_mode_unresolvable_before_revision_fails_closed(self):
        """`old_head` (the SHA a previous run validated) has itself been
        garbage-collected or otherwise no longer resolves: a push mode
        invocation must still fail closed (exit 2), not silently treat
        a vanished revision as equivalent to an ordinary fast-forward."""
        sup.write_claim(self.repo, "LK-D-046", implementation=[], tests=[])
        head = sup.git_rev_parse(self.repo, "HEAD")
        code = cli.main([
            "--repo-root", str(self.repo), "check-drift",
            "--base-ref", "0" * 40, "--candidate-head", head, "--mode", "push",
        ])
        self.assertEqual(code, 2)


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
            # "absent" (the established sentinel, not Python None) --
            # pkg/mod.py does not exist yet at main_before.
            acknowledged_paths=[{"path": "pkg/mod.py", "reviewed_before_blob": "absent", "reviewed_after_blob": after_blob}],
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

    def test_unnormalized_but_equivalent_register_directive_still_resolves(self):
        """Native Codex review of this PR's own prompt-013 corrective
        round (commit fa0e719): a `register:` directive that is
        textually unnormalised but semantically equivalent to the real
        register location (`dev-docs/../dev-docs/compat-register`)
        resolves fine under filesystem-style `Path.resolve()` (what
        `discover_register_root`'s own working-tree discovery uses),
        but `git ls-tree`/`git show` do not perform the same `..`
        collapsing on a tree path -- the unnormalised directive
        resolved to nothing at all, and `_ls_register_files` returns
        `[]` identically whether a path fails to resolve or resolves to
        a genuinely empty directory, so a real claim with an invalid
        `compatibility_target: latest` went completely unreported."""
        sup.write_claim(self.repo, "LK-D-073", implementation=[], tests=[], compatibility_target="latest")
        readme_path = self.repo / "knowledge" / "README.md"
        top_level, _, _ = sup.DEFAULT_REGISTER_RELATIVE.partition("/")
        readme_path.write_text(
            f"# Knowledge marker\nregister: {top_level}/../{sup.DEFAULT_REGISTER_RELATIVE}\n",
            encoding="utf-8",
        )
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "use an unnormalised but equivalent register directive")
        report = drift.run_check_drift(str(self.repo), self.base, "HEAD")
        self.assertTrue(any(f.get("check") == "source_revision" and f.get("claim_id") == "LK-D-073" for f in report.integrity_findings), report.integrity_findings)

    def test_register_directive_naming_a_symlink_is_rejected_not_silently_empty(self):
        """Found by native Codex review of this PR's own prompt-014
        corrective commit: a `register:` directive naming a real,
        tracked symlink to the actual register directory (e.g.
        `register-link -> dev-docs/compat-register`) resolves fine
        under `discover_register_root`'s working-tree `Path.resolve()`,
        but `git ls-tree <rev>:<path>` only ever operates on a tree-ish
        -- given a symlink's own blob, it fails ("not a tree object"),
        and `_ls_register_files` previously treated that identically to
        a genuinely empty/nonexistent directory, silently hiding every
        claim in the real register (here: a claim with an invalid
        `compatibility_target: latest`) from every check in this
        module."""
        sup.write_claim(self.repo, "LK-D-074", implementation=[], tests=[], compatibility_target="latest")
        (self.repo / "register-link").symlink_to(sup.DEFAULT_REGISTER_RELATIVE)
        readme_path = self.repo / "knowledge" / "README.md"
        readme_path.write_text("# Knowledge marker\nregister: register-link\n", encoding="utf-8")
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "use a symlinked register directive")
        with self.assertRaises(drift.RevisionError):
            drift.run_check_drift(str(self.repo), self.base, "HEAD")

    def test_nonexistent_register_directory_at_a_revision_is_still_legitimately_empty(self):
        """Control for the above, isolating exactly what changed: a
        register directory that genuinely does not exist yet at some
        revision (e.g. an early historical commit before the register
        was created at all -- `git cat-file -t` fails to resolve the
        path at all, `returncode != 0`) must remain the existing,
        by-design empty-register case. Only an existing-but-wrong-type
        path (the symlink case above, where `cat-file -t` succeeds and
        reports a non-`tree` type) is newly rejected -- never a path
        that simply isn't there at all. Exercised directly against
        `resolve_register_relative_at_revision`/`_ls_register_files`,
        not the full `run_check_drift` pipeline, to isolate this from
        `api.impacted()`'s own unrelated, always-working-tree-based
        register discovery."""
        readme_path = self.repo / "knowledge" / "README.md"
        readme_path.write_text("# Knowledge marker\nregister: dev-docs/does-not-exist-yet\n", encoding="utf-8")
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "point register: at a path that does not exist")
        head = sup.git_rev_parse(self.repo, "HEAD")
        resolved = drift.resolve_register_relative_at_revision(self.repo, head)  # must not raise
        self.assertEqual(resolved, "dev-docs/does-not-exist-yet")
        self.assertEqual(drift._ls_register_files(self.repo, head, resolved), [])

    def test_symlinked_marker_is_rejected_not_silently_misread(self):
        """Found by native Codex review of this PR's own final head,
        commit `9fb57cc` (prompt 015): when `knowledge/README.md`
        itself (not the `register:` directive's own target, the
        adjacent case above) is a committed symlink, `git show
        <rev>:knowledge/README.md` returns the symlink's *target
        text*, not the file it points to -- that text has no
        `register:` line, so this function previously fell back to
        the generic default location, silently disagreeing with
        `api.impacted()`'s own working-tree read, which follows the
        symlink and uses the real marker's directive."""
        sup.write_claim(self.repo, "LK-D-075", implementation=[], tests=[], compatibility_target="latest")
        readme_path = self.repo / "knowledge" / "README.md"
        readme_path.unlink()
        (self.repo / "knowledge" / "marker-target.md").write_text(
            f"# Knowledge marker\nregister: {sup.DEFAULT_REGISTER_RELATIVE}\n", encoding="utf-8"
        )
        readme_path.symlink_to("marker-target.md")
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "symlink the discovery marker itself")
        with self.assertRaises(drift.RevisionError):
            drift.run_check_drift(str(self.repo), self.base, "HEAD")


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
        """An untracked (never committed) disposition sidecar must not
        be able to clear a finding -- it is not part of candidate_head's
        own committed state. Dispositions are read via a revision-aware
        `git show`/`git ls-tree` (finding C, prompt 013), so an
        uncommitted sidecar is simply absent from the gate's view
        entirely, rather than tripping a separate working-tree-dirty
        special case (the original Codex finding, PR #12 commit
        4bf81dc, under the prior filesystem-read implementation): the
        underlying change is still flagged, exactly as if no
        disposition existed at all."""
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
        report = drift.run_check_drift(str(self.repo), base, head)
        self.assertTrue(any(f.get("claim_id") == "LK-D-037" for f in report.obligation_findings))

    def test_gitignored_scope_manifest_is_detected_as_dirty(self):
        """Finding C, prompt 013: `git status --porcelain`'s own default
        silently excludes a path this repository's `.gitignore` matches
        -- an untracked, ignored scope manifest is fully visible to
        `api.impacted()`'s own direct filesystem read even though the
        old dirty-tree guard (no `--ignored`) would have missed it
        entirely. Must fail closed, not silently evaluate with (or
        without) this invisible-to-git-status input."""
        sup.write_claim(self.repo, "LK-D-070", implementation=[], tests=[], compatibility_target="1.52.3")
        base = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_claim(self.repo, "LK-D-070", implementation=[], tests=[], compatibility_target="1.52.4", commit=True)
        (self.repo / ".gitignore").write_text("knowledge/scope-manifests/\n", encoding="utf-8")
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "ignore scope manifests")
        head = sup.git_rev_parse(self.repo, "HEAD")
        sup.write_scope_manifest(self.repo, "LK-D-070", source_pin="1.52.3", tracked=False)
        with self.assertRaises(drift.RevisionError):
            drift.run_check_drift(str(self.repo), base, head)

    def test_uncommitted_register_redirect_does_not_silently_hide_the_real_register(self):
        """Native Codex review of this PR's own prompt-013 corrective
        round (commit 7bdc6a2): resolving the candidate's own register
        location via `discover_register_root`'s working-tree read of
        `knowledge/README.md` meant an UNCOMMITTED edit to that marker
        -- redirecting `register:` to a different, clean, tracked
        directory -- silently made `run_check_drift` read the wrong
        (empty) directory for `candidate_head`, hiding the real
        register's own genuine finding entirely, while the dirty guard
        (scoped only to the selected register directory and
        scope-manifests) never even looked at the directory that was
        actually clean, nor at the marker file itself. Fixed two ways:
        the candidate's register location is now resolved the same
        revision-aware way as the base side (ignoring the dirty
        marker's redirect entirely), and the marker file itself is now
        in the dirty guard's own scope, so this must fail closed."""
        other_register = self.repo / "dev-docs" / "other-register"
        other_register.mkdir(parents=True)
        (other_register / ".gitkeep").write_text("", encoding="utf-8")
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "add a second, unrelated, clean tracked directory")

        sup.write_claim(self.repo, "LK-D-072", implementation=[], tests=[], compatibility_target="latest")
        head = sup.git_rev_parse(self.repo, "HEAD")

        readme_path = self.repo / "knowledge" / "README.md"
        original = readme_path.read_text(encoding="utf-8")
        readme_path.write_text(original + "register: dev-docs/other-register\n", encoding="utf-8")  # uncommitted redirect

        with self.assertRaises(drift.RevisionError):
            drift.run_check_drift(str(self.repo), self.base, head)

    def test_unrelated_ignored_files_elsewhere_do_not_false_positive(self):
        """The `--ignored` scan is scoped to the register directory and
        knowledge/scope-manifests/ only -- an ordinary, unrelated
        ignored build artifact elsewhere in the repository
        (__pycache__/) must not make this guard spuriously fail closed."""
        sup.write_claim(self.repo, "LK-D-071", implementation=[], tests=[])
        (self.repo / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
        sup.run_git(self.repo, "add", "-A")
        sup.run_git(self.repo, "commit", "-q", "-m", "ignore pycache")
        head = sup.git_rev_parse(self.repo, "HEAD")
        pycache = self.repo / "pkg" / "__pycache__"
        pycache.mkdir(parents=True, exist_ok=True)
        (pycache / "mod.cpython-311.pyc").write_bytes(b"\x00\x01")
        report = drift.run_check_drift(str(self.repo), self.base, head)
        self.assertFalse(report.has_findings)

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
