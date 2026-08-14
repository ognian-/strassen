"""Focused contracts for Plan 19's read-only shared environment."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from plan19_environment import (
    EXPECTED_GOAL_START_STATUS, EXPECTED_SETUP_SHA256,
    Plan19EnvironmentError, compare_environment_snapshots,
    environment_snapshot,
)


class Plan19EnvironmentTests(unittest.TestCase):
    def snapshot(self) -> dict[str, object]:
        return {
            "setup_sha256": EXPECTED_SETUP_SHA256,
            "status_sha256": "a", "tracked_diff_sha256": "b",
            "staged_diff_sha256": "c", "untracked_list_sha256": "d",
            "apoly_explicit_sha256": "e",
        }

    def test_identical_snapshots(self) -> None:
        report = compare_environment_snapshots(self.snapshot(), self.snapshot())
        self.assertTrue(report["identical"])
        self.assertTrue(report["setup_binding_unchanged"])
        self.assertTrue(report["apoly_environment_unchanged"])
        self.assertFalse(report["causal_attribution_claimed"])
        self.assertEqual(report["plan19_access_mode"], "read_only")

    def test_concurrent_neighbor_change_is_not_attributed(self) -> None:
        before = self.snapshot()
        after = {**before, "status_sha256": "outside-change"}
        report = compare_environment_snapshots(before, after)
        self.assertFalse(report["identical"])
        self.assertTrue(report["apoly_environment_unchanged"])
        self.assertTrue(report["neighbor_status_changed_concurrently"])
        self.assertFalse(report["causal_attribution_claimed"])

    def test_package_change_is_detected_separately(self) -> None:
        before = self.snapshot()
        after = {**before, "apoly_explicit_sha256": "changed"}
        report = compare_environment_snapshots(before, after)
        self.assertFalse(report["apoly_environment_unchanged"])
        self.assertFalse(report["neighbor_status_changed_concurrently"])

    def test_bad_snapshot_rejected(self) -> None:
        with self.assertRaisesRegex(Plan19EnvironmentError, "malformed"):
            compare_environment_snapshots({}, self.snapshot())

    @patch("pathlib.Path.read_bytes", return_value=b"setup")
    def test_setup_drift_rejected_before_git(
        self, _read: object,
    ) -> None:
        with patch("plan19_environment._run", return_value=b"") as run:
            with self.assertRaisesRegex(Plan19EnvironmentError, "drifted"):
                environment_snapshot()
        run.assert_not_called()

    @patch("plan19_environment._digest")
    def test_git_reads_disable_optional_locks_and_bind_status(
        self, digest: object,
    ) -> None:
        digest.side_effect = [
            EXPECTED_SETUP_SHA256, "status", "tracked", "staged",
            "untracked", "packages",
        ]
        status = ("\n".join(EXPECTED_GOAL_START_STATUS)).encode()
        responses = [status, b"", b"", b"x\n", b"packages"]
        with patch("pathlib.Path.read_bytes", return_value=b"setup"), \
                patch("plan19_environment._run",
                      side_effect=responses) as run:
            report = environment_snapshot()
        self.assertTrue(report["goal_start_status_exact"])
        self.assertEqual(run.call_count, 5)
        for call in run.call_args_list[:4]:
            self.assertEqual(
                call.kwargs["environment"]["GIT_OPTIONAL_LOCKS"], "0",
            )
            self.assertEqual(call.args[0][:3], [
                "git", "-C", "/home/ogi/github/poly_complex",
            ])
        self.assertIsNone(run.call_args_list[4].kwargs.get("environment"))


if __name__ == "__main__":
    unittest.main()
