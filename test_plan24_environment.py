"""Focused contracts for Plan 24's shared read-only environment."""

from __future__ import annotations

import unittest
from unittest.mock import patch

import plan24_fixture_data as fixture
from plan24_environment import (
    EXPECTED_SETUP_SHA256, PINNED_SETUP_COMMIT, Plan24EnvironmentError,
    compare_environment_snapshots, environment_snapshot,
)


class Plan24EnvironmentTests(unittest.TestCase):
    def snapshot(self) -> dict[str, object]:
        return {
            "setup_sha256": EXPECTED_SETUP_SHA256,
            "worktree_setup_sha256": EXPECTED_SETUP_SHA256,
            "status_sha256": "a", "tracked_diff_sha256": "b",
            "staged_diff_sha256": "c", "untracked_list_sha256": "d",
            "apoly_explicit_sha256": "e",
        }

    def test_identical_snapshots_are_read_only(self) -> None:
        report = compare_environment_snapshots(self.snapshot(), self.snapshot())
        self.assertTrue(report["identical"])
        self.assertTrue(report["setup_binding_unchanged"])
        self.assertEqual(report["plan24_access_mode"], "read_only")
        self.assertFalse(report["causal_attribution_claimed"])

    def test_concurrent_change_is_observed_not_attributed(self) -> None:
        before = self.snapshot()
        after = {**before, "status_sha256": "outside-change"}
        report = compare_environment_snapshots(before, after)
        self.assertTrue(report["neighbor_status_changed_concurrently"])
        self.assertFalse(report["causal_attribution_claimed"])

    def test_package_change_is_not_neighbor_git_drift(self) -> None:
        before = self.snapshot()
        after = {**before, "apoly_explicit_sha256": "changed"}
        report = compare_environment_snapshots(before, after)
        self.assertFalse(report["apoly_environment_unchanged"])
        self.assertFalse(report["neighbor_status_changed_concurrently"])

    def test_malformed_snapshot_is_rejected(self) -> None:
        with self.assertRaisesRegex(Plan24EnvironmentError, "malformed"):
            compare_environment_snapshots({}, self.snapshot())

    @patch("pathlib.Path.read_bytes", return_value=b"live setup")
    def test_pinned_setup_drift_stops_before_other_inspection(
        self, _read: object,
    ) -> None:
        with patch("plan24_environment._run",
                   return_value=b"wrong canonical setup") as run:
            with self.assertRaisesRegex(Plan24EnvironmentError, "drifted"):
                environment_snapshot()
        self.assertEqual(run.call_count, 1)
        self.assertEqual(
            run.call_args.args[0][-2:],
            ["show", f"{PINNED_SETUP_COMMIT}:SETUP.md"],
        )

    @patch("plan24_environment._digest")
    def test_git_inspection_disables_optional_locks(self, digest: object) -> None:
        digest.side_effect = [
            EXPECTED_SETUP_SHA256, "worktree", "status", "tracked",
            "staged", "untracked", "packages",
        ]
        with patch("pathlib.Path.read_bytes", return_value=b"setup"), \
                patch("plan24_environment._run", side_effect=[
                    b"canonical", b" M outside\n", b"", b"", b"x\n",
                    b"packages",
                ]) as run:
            report = environment_snapshot()
        self.assertEqual(report["kind"], "plan24_read_only_environment_snapshot")
        self.assertEqual(report["status_rows"], [" M outside"])
        self.assertFalse(report["neighbor_writes_performed"])
        for call in run.call_args_list[:5]:
            self.assertEqual(call.kwargs["environment"]["GIT_OPTIONAL_LOCKS"], "0")
        self.assertIsNone(run.call_args_list[5].kwargs.get("environment"))

    def test_fixture_contains_only_pins_counts_caps_and_controls(self) -> None:
        self.assertEqual(fixture.PINNED_SETUP_COMMIT, PINNED_SETUP_COMMIT)
        self.assertEqual(
            fixture.EXPECTED_PAIR_COUNT,
            fixture.EXPECTED_NONINVERSE_CONSUMER_COUNT
            * fixture.EXPECTED_CHART_COUNT,
        )
        self.assertEqual(
            fixture.EXPECTED_DIRECT_TRIAL_COUNT,
            fixture.EXPECTED_ABSTRACT_MODE_COUNT * fixture.EXPECTED_ARM_COUNT,
        )
        self.assertEqual(
            fixture.EXPECTED_ORIENTED_ADAPTATION_COUNT,
            fixture.EXPECTED_EXECUTABLE_ADAPTATION_COUNT
            + fixture.EXPECTED_BLOCKED_ADAPTATION_COUNT,
        )
        forbidden = ("PAIR_ROWS", "ARM_ROWS", "RESIDUAL_ROWS", "SERVICE_ROWS")
        self.assertFalse(any(
            any(fragment in name for fragment in forbidden)
            for name in fixture.__all__
        ))


if __name__ == "__main__":
    unittest.main()
