"""Focused contracts for Plan 23's shared read-only environment."""

from __future__ import annotations

import unittest
from unittest.mock import patch

import plan23_fixture_data as fixture
from plan23_environment import (
    EXPECTED_SETUP_SHA256, PINNED_SETUP_COMMIT, Plan23EnvironmentError,
    compare_environment_snapshots, environment_snapshot,
)


class Plan23EnvironmentTests(unittest.TestCase):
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
        self.assertTrue(report["apoly_environment_unchanged"])
        self.assertFalse(report["causal_attribution_claimed"])
        self.assertEqual(report["plan23_access_mode"], "read_only")

    def test_concurrent_neighbor_change_is_not_attributed(self) -> None:
        before = self.snapshot()
        after = {**before, "status_sha256": "outside-change"}
        report = compare_environment_snapshots(before, after)
        self.assertTrue(report["neighbor_status_changed_concurrently"])
        self.assertFalse(report["causal_attribution_claimed"])

    def test_package_change_is_separate_from_neighbor_git_drift(self) -> None:
        before = self.snapshot()
        after = {**before, "apoly_explicit_sha256": "changed"}
        report = compare_environment_snapshots(before, after)
        self.assertFalse(report["apoly_environment_unchanged"])
        self.assertFalse(report["neighbor_status_changed_concurrently"])

    def test_malformed_snapshot_is_rejected(self) -> None:
        with self.assertRaisesRegex(Plan23EnvironmentError, "malformed"):
            compare_environment_snapshots({}, self.snapshot())

    @patch("pathlib.Path.read_bytes", return_value=b"live setup")
    def test_pinned_setup_drift_fails_before_live_inspections(
        self, _read: object,
    ) -> None:
        with patch("plan23_environment._run",
                   return_value=b"wrong canonical setup") as run:
            with self.assertRaisesRegex(Plan23EnvironmentError, "drifted"):
                environment_snapshot()
        self.assertEqual(run.call_count, 1)
        self.assertEqual(
            run.call_args.args[0][-2:],
            ["show", f"{PINNED_SETUP_COMMIT}:SETUP.md"],
        )

    @patch("plan23_environment._digest")
    def test_git_inspections_disable_optional_locks(self, digest: object) -> None:
        digest.side_effect = [
            EXPECTED_SETUP_SHA256, "worktree", "status", "tracked",
            "staged", "untracked", "packages",
        ]
        with patch("pathlib.Path.read_bytes", return_value=b"setup"), \
                patch("plan23_environment._run",
                      side_effect=[b"canonical", b" M outside\n", b"",
                                   b"", b"x\n", b"packages"]) as run:
            report = environment_snapshot()
        self.assertEqual(report["status_rows"], [" M outside"])
        self.assertFalse(report["neighbor_writes_performed"])
        self.assertFalse(report["environment_install_or_upgrade_performed"])
        for call in run.call_args_list[:5]:
            self.assertEqual(call.kwargs["environment"]["GIT_OPTIONAL_LOCKS"],
                             "0")
            self.assertEqual(call.args[0][:3],
                             ["git", "-C", "/home/ogi/github/poly_complex"])
        self.assertIsNone(run.call_args_list[5].kwargs.get("environment"))

    def test_fixture_is_structural_not_a_serialized_cut_atlas(self) -> None:
        self.assertEqual(fixture.PINNED_SETUP_COMMIT, PINNED_SETUP_COMMIT)
        self.assertEqual(fixture.EXPECTED_SETUP_SHA256, EXPECTED_SETUP_SHA256)
        self.assertEqual(
            fixture.EXPECTED_DIRECT_A_PAIR_COUNT,
            fixture.EXPECTED_DIRECT_A_CUT_COUNT
            * (fixture.EXPECTED_DIRECT_A_CUT_COUNT - 1) // 2,
        )
        self.assertEqual(
            fixture.EXPECTED_DIRECT_A_CONTINUATION_COUNT,
            fixture.EXPECTED_DIRECT_A_CUT_COUNT
            * fixture.EXPECTED_R1_CONSUMER_COUNT
            * fixture.EXPECTED_ONE_HOLE_X_COUNT,
        )
        forbidden = (
            "CUT_ROWS", "CUT_OPERATION_IDS", "CUT_WITNESS_IDS",
            "SELECTED_CUT_ID",
        )
        self.assertFalse(any(
            any(fragment in name for fragment in forbidden)
            for name in fixture.__all__
        ))


if __name__ == "__main__":
    unittest.main()
