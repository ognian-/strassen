"""Mutation tests for Plan 16's read-only environment boundary."""

import unittest

from plan16_environment import compare_environment_snapshots


class Plan16EnvironmentTests(unittest.TestCase):
    def test_concurrent_neighbor_change_is_not_attributed(self):
        before = {
            "status_sha256": "a", "tracked_diff_sha256": "b",
            "untracked_list_sha256": "c", "apoly_explicit_sha256": "d",
        }
        after = dict(before, status_sha256="x", untracked_list_sha256="y")
        report = compare_environment_snapshots(before, after)
        self.assertFalse(report["identical"])
        self.assertTrue(report["apoly_environment_unchanged"])
        self.assertTrue(report["neighbor_status_changed_concurrently"])
        self.assertFalse(report["causal_attribution_claimed"])

    def test_environment_change_is_detected_separately(self):
        before = {
            "status_sha256": "a", "tracked_diff_sha256": "b",
            "untracked_list_sha256": "c", "apoly_explicit_sha256": "d",
        }
        after = dict(before, apoly_explicit_sha256="z")
        report = compare_environment_snapshots(before, after)
        self.assertFalse(report["apoly_environment_unchanged"])
        self.assertFalse(report["neighbor_status_changed_concurrently"])


if __name__ == "__main__":
    unittest.main()
