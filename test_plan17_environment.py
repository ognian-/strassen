"""Focused contract tests for Plan 17's read-only environment boundary."""

from __future__ import annotations

import unittest

from plan17_environment import (
    Plan17EnvironmentError, compare_environment_snapshots,
)


class Plan17EnvironmentTests(unittest.TestCase):
    def snapshot(self) -> dict[str, object]:
        return {
            "status_sha256": "a",
            "tracked_diff_sha256": "b",
            "untracked_list_sha256": "c",
            "apoly_explicit_sha256": "d",
        }

    def test_identical_snapshots(self) -> None:
        report = compare_environment_snapshots(self.snapshot(), self.snapshot())
        self.assertTrue(report["identical"])
        self.assertTrue(report["apoly_environment_unchanged"])
        self.assertFalse(report["causal_attribution_claimed"])
        self.assertEqual(report["plan17_access_mode"], "read_only")

    def test_concurrent_neighbor_change_is_not_attributed(self) -> None:
        before = self.snapshot()
        after = {**before, "status_sha256": "outside-change"}
        report = compare_environment_snapshots(before, after)
        self.assertFalse(report["identical"])
        self.assertTrue(report["apoly_environment_unchanged"])
        self.assertTrue(report["neighbor_status_changed_concurrently"])
        self.assertFalse(report["causal_attribution_claimed"])

    def test_bad_snapshot_rejected(self) -> None:
        with self.assertRaisesRegex(Plan17EnvironmentError, "malformed"):
            compare_environment_snapshots({}, self.snapshot())


if __name__ == "__main__":
    unittest.main()
