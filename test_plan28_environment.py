#!/usr/bin/env python3
"""Focused contracts for Plan 28's read-only Environment-A binding."""

from __future__ import annotations

import unittest

from plan28_environment import (
    EXPECTED_SETUP_SHA256, Plan28EnvironmentError,
    compare_environment_snapshots,
)


def _snapshot() -> dict[str, object]:
    return {
        "setup_sha256": EXPECTED_SETUP_SHA256,
        "worktree_setup_sha256": EXPECTED_SETUP_SHA256,
        "neighbor_head": "a" * 40,
        "status_sha256": "s", "tracked_diff_sha256": "t",
        "staged_diff_sha256": "c", "untracked_list_sha256": "u",
        "apoly_explicit_sha256": "p", "apoly_runtime_sha256": "r",
        "apoly_python_executable": "/envs/apoly/bin/python",
        "campaign_python_executable": "/envs/apoly/bin/python",
        "campaign_interpreter_matches_apoly": True,
        "neighbor_repository": "/first/clone",
    }


class Plan28EnvironmentTests(unittest.TestCase):
    def test_identical_snapshot_is_read_only(self) -> None:
        row = _snapshot()
        report = compare_environment_snapshots(row, row)
        self.assertTrue(report["identical"])
        self.assertEqual(report["plan28_access_mode"], "read_only")
        self.assertFalse(report["causal_attribution_claimed"])

    def test_paths_are_not_scientific_identity(self) -> None:
        first = _snapshot()
        second = {**first, "neighbor_repository": "/second/clone"}
        self.assertTrue(compare_environment_snapshots(first, second)["identical"])

    def test_environment_drift_is_separate_from_neighbor_drift(self) -> None:
        first = _snapshot()
        report = compare_environment_snapshots(
            first, {**first, "apoly_explicit_sha256": "changed"},
        )
        self.assertFalse(report["apoly_environment_unchanged"])
        self.assertFalse(report["neighbor_state_changed_concurrently"])

    def test_campaign_interpreter_must_be_the_declared_apoly_runtime(self) -> None:
        first = _snapshot()
        second = {**first, "campaign_python_executable": "/usr/bin/python",
                  "campaign_interpreter_matches_apoly": False}
        report = compare_environment_snapshots(first, second)
        self.assertFalse(report["identical"])
        self.assertFalse(report["apoly_environment_unchanged"])

    def test_malformed_snapshot_is_rejected(self) -> None:
        with self.assertRaisesRegex(Plan28EnvironmentError, "malformed"):
            compare_environment_snapshots({}, _snapshot())


if __name__ == "__main__":
    unittest.main()
