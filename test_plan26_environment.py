"""Focused contracts for Plan 26's read-only Environment-A binding."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from plan26_environment import (
    EXPECTED_SETUP_SHA256, PINNED_SETUP_COMMIT, Plan26EnvironmentError,
    compare_environment_snapshots, environment_snapshot,
)


class Plan26EnvironmentTests(unittest.TestCase):
    def snapshot(self) -> dict[str, object]:
        return {
            "setup_sha256": EXPECTED_SETUP_SHA256,
            "worktree_setup_sha256": EXPECTED_SETUP_SHA256,
            "neighbor_head": "a" * 40,
            "status_sha256": "s", "tracked_diff_sha256": "t",
            "staged_diff_sha256": "c", "untracked_list_sha256": "u",
            "apoly_explicit_sha256": "p",
            "apoly_runtime_sha256": "r",
        }

    def test_identical_snapshots_remain_read_only(self) -> None:
        report = compare_environment_snapshots(self.snapshot(), self.snapshot())
        self.assertTrue(report["identical"])
        self.assertTrue(report["setup_binding_unchanged"])
        self.assertEqual(report["plan26_access_mode"], "read_only")
        self.assertFalse(report["causal_attribution_claimed"])

    def test_neighbor_change_is_observed_without_attribution(self) -> None:
        before = self.snapshot()
        report = compare_environment_snapshots(
            before, {**before, "neighbor_head": "b" * 40},
        )
        self.assertTrue(report["neighbor_state_changed_concurrently"])
        self.assertFalse(report["causal_attribution_claimed"])

    def test_package_drift_is_separate(self) -> None:
        before = self.snapshot()
        report = compare_environment_snapshots(
            before, {**before, "apoly_explicit_sha256": "changed"},
        )
        self.assertFalse(report["apoly_environment_unchanged"])
        self.assertFalse(report["neighbor_state_changed_concurrently"])

    def test_malformed_snapshot_is_rejected(self) -> None:
        with self.assertRaisesRegex(Plan26EnvironmentError, "malformed"):
            compare_environment_snapshots({}, self.snapshot())

    @patch("pathlib.Path.read_bytes", return_value=b"live setup")
    def test_pinned_setup_drift_stops(self, _read: object) -> None:
        with patch(
            "plan26_environment._run", return_value=b"wrong pinned setup"
        ) as run:
            with self.assertRaisesRegex(Plan26EnvironmentError, "drifted"):
                environment_snapshot()
        self.assertEqual(run.call_args.args[0][-2:], [
            "show", f"{PINNED_SETUP_COMMIT}:SETUP.md",
        ])

    def test_non_hex_neighbor_head_is_rejected(self) -> None:
        with patch("pathlib.Path.read_bytes", return_value=b"setup"), patch(
            "plan26_environment._digest", return_value=EXPECTED_SETUP_SHA256,
        ), patch(
            "plan26_environment._run", side_effect=[b"canonical", b"bad\n"],
        ):
            with self.assertRaisesRegex(Plan26EnvironmentError, "HEAD"):
                environment_snapshot()


if __name__ == "__main__":
    unittest.main()
