"""Focused contracts for Plan 25's read-only shared environment binding."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from plan25_environment import (
    EXPECTED_SETUP_SHA256,
    PINNED_SETUP_COMMIT,
    Plan25EnvironmentError,
    compare_environment_snapshots,
    environment_snapshot,
)


class Plan25EnvironmentTests(unittest.TestCase):
    def snapshot(self) -> dict[str, object]:
        return {
            "setup_sha256": EXPECTED_SETUP_SHA256,
            "worktree_setup_sha256": EXPECTED_SETUP_SHA256,
            "neighbor_head": "a" * 40,
            "status_sha256": "s",
            "tracked_diff_sha256": "t",
            "staged_diff_sha256": "c",
            "untracked_list_sha256": "u",
            "apoly_explicit_sha256": "p",
        }

    def test_identical_snapshots_remain_read_only(self) -> None:
        report = compare_environment_snapshots(self.snapshot(), self.snapshot())
        self.assertTrue(report["identical"])
        self.assertTrue(report["setup_binding_unchanged"])
        self.assertEqual(report["plan25_access_mode"], "read_only")
        self.assertFalse(report["causal_attribution_claimed"])

    def test_neighbor_change_is_observed_without_attribution(self) -> None:
        before = self.snapshot()
        after = {**before, "neighbor_head": "b" * 40}
        report = compare_environment_snapshots(before, after)
        self.assertTrue(report["neighbor_state_changed_concurrently"])
        self.assertFalse(report["causal_attribution_claimed"])

    def test_package_drift_is_separate_from_neighbor_git_state(self) -> None:
        before = self.snapshot()
        after = {**before, "apoly_explicit_sha256": "changed"}
        report = compare_environment_snapshots(before, after)
        self.assertFalse(report["apoly_environment_unchanged"])
        self.assertFalse(report["neighbor_state_changed_concurrently"])

    def test_malformed_snapshot_is_rejected(self) -> None:
        with self.assertRaisesRegex(Plan25EnvironmentError, "malformed"):
            compare_environment_snapshots({}, self.snapshot())

    @patch("pathlib.Path.read_bytes", return_value=b"live setup")
    def test_pinned_setup_drift_stops_immediately(self, _read: object) -> None:
        with patch(
            "plan25_environment._run", return_value=b"wrong pinned setup"
        ) as run:
            with self.assertRaisesRegex(Plan25EnvironmentError, "drifted"):
                environment_snapshot()
        self.assertEqual(run.call_count, 1)
        self.assertEqual(
            run.call_args.args[0][-2:],
            ["show", f"{PINNED_SETUP_COMMIT}:SETUP.md"],
        )

    @patch("plan25_environment._digest")
    def test_git_queries_disable_optional_locks(self, digest: object) -> None:
        digest.side_effect = [
            EXPECTED_SETUP_SHA256,
            "worktree",
            "status",
            "tracked",
            "staged",
            "untracked",
            "packages",
        ]
        with patch("pathlib.Path.read_bytes", return_value=b"setup"), patch(
            "plan25_environment._run",
            side_effect=[
                b"canonical",
                b"a" * 40 + b"\n",
                b" M outside\n",
                b"",
                b"",
                b"new\n",
                b"packages",
            ],
        ) as run:
            report = environment_snapshot()
        self.assertEqual(report["kind"], "plan25_read_only_environment_snapshot")
        self.assertEqual(report["status_rows"], [" M outside"])
        self.assertFalse(report["neighbor_writes_performed"])
        for call in run.call_args_list[:6]:
            self.assertEqual(call.kwargs["environment"]["GIT_OPTIONAL_LOCKS"], "0")
        self.assertIsNone(run.call_args_list[6].kwargs.get("environment"))

    def test_non_hex_neighbor_head_is_rejected(self) -> None:
        with patch("pathlib.Path.read_bytes", return_value=b"setup"), patch(
            "plan25_environment._digest", return_value=EXPECTED_SETUP_SHA256
        ), patch(
            "plan25_environment._run", side_effect=[b"canonical", b"not-a-head\n"]
        ):
            with self.assertRaisesRegex(Plan25EnvironmentError, "HEAD"):
                environment_snapshot()


if __name__ == "__main__":
    unittest.main()
