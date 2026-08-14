"""Focused contract tests for Plan 18's read-only environment boundary."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from plan18_environment import (
    Plan18EnvironmentError, compare_environment_snapshots,
    environment_snapshot,
)


class Plan18EnvironmentTests(unittest.TestCase):
    def snapshot(self) -> dict[str, object]:
        return {
            "setup_sha256": "setup",
            "status_sha256": "a",
            "tracked_diff_sha256": "b",
            "staged_diff_sha256": "staged",
            "untracked_list_sha256": "c",
            "apoly_explicit_sha256": "d",
        }

    def test_identical_snapshots(self) -> None:
        report = compare_environment_snapshots(self.snapshot(), self.snapshot())
        self.assertTrue(report["identical"])
        self.assertTrue(report["apoly_environment_unchanged"])
        self.assertFalse(report["causal_attribution_claimed"])
        self.assertEqual(report["plan18_access_mode"], "read_only")

    def test_concurrent_neighbor_change_is_not_attributed(self) -> None:
        before = self.snapshot()
        after = {**before, "status_sha256": "outside-change"}
        report = compare_environment_snapshots(before, after)
        self.assertFalse(report["identical"])
        self.assertTrue(report["apoly_environment_unchanged"])
        self.assertTrue(report["neighbor_status_changed_concurrently"])
        self.assertFalse(report["causal_attribution_claimed"])

    def test_package_change_is_detected(self) -> None:
        before = self.snapshot()
        after = {**before, "apoly_explicit_sha256": "changed"}
        report = compare_environment_snapshots(before, after)
        self.assertFalse(report["apoly_environment_unchanged"])
        self.assertFalse(report["neighbor_status_changed_concurrently"])

    def test_bad_snapshot_rejected(self) -> None:
        with self.assertRaisesRegex(Plan18EnvironmentError, "malformed"):
            compare_environment_snapshots({}, self.snapshot())

    def test_every_git_inspection_disables_optional_locks(self) -> None:
        with patch("plan18_environment._run", return_value=b"") as run:
            report = environment_snapshot()
        self.assertEqual(report["setup_path"],
                         "/home/ogi/github/poly_complex/SETUP.md")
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
