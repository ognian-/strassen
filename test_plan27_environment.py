#!/usr/bin/env python3
"""Focused contracts for Plan 27's read-only Environment-A binding."""

from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from plan27_environment import (
    EXPECTED_SETUP_SHA256,
    PINNED_SETUP_COMMIT,
    POLY_COMPLEX_ROOT_ENV,
    Plan27EnvironmentError,
    compare_environment_snapshots,
    environment_snapshot,
)
from u3_plan27 import (
    Plan27CoordinatorError, _validate_environment_comparison,
)


class Plan27EnvironmentTests(unittest.TestCase):
    def snapshot(self) -> dict[str, object]:
        return {
            "setup_sha256": EXPECTED_SETUP_SHA256,
            "worktree_setup_sha256": EXPECTED_SETUP_SHA256,
            "neighbor_head": "a" * 40,
            "status_sha256": "s", "tracked_diff_sha256": "t",
            "staged_diff_sha256": "c", "untracked_list_sha256": "u",
            "apoly_explicit_sha256": "p", "apoly_runtime_sha256": "r",
        }

    def test_identical_snapshots_remain_read_only(self) -> None:
        report = compare_environment_snapshots(self.snapshot(), self.snapshot())
        self.assertTrue(report["identical"])
        self.assertTrue(report["setup_binding_unchanged"])
        self.assertEqual(report["plan27_access_mode"], "read_only")
        self.assertFalse(report["causal_attribution_claimed"])

    def test_neighbor_change_is_observed_without_attribution(self) -> None:
        before = self.snapshot()
        report = compare_environment_snapshots(
            before, {**before, "neighbor_head": "b" * 40},
        )
        self.assertTrue(report["neighbor_state_changed_concurrently"])
        self.assertFalse(report["causal_attribution_claimed"])

    def test_repository_path_is_not_compared_as_scientific_state(self) -> None:
        before = {
            **self.snapshot(),
            "neighbor_repository": "/first/clone",
            "setup_path": "/first/clone/SETUP.md",
        }
        after = {
            **self.snapshot(),
            "neighbor_repository": "/second/clone",
            "setup_path": "/second/clone/SETUP.md",
        }
        report = compare_environment_snapshots(before, after)
        self.assertTrue(report["identical"])
        self.assertEqual(report["changed_fields"], [])

    def test_package_drift_is_separate(self) -> None:
        before = self.snapshot()
        report = compare_environment_snapshots(
            before, {**before, "apoly_explicit_sha256": "changed"},
        )
        self.assertFalse(report["apoly_environment_unchanged"])
        self.assertFalse(report["neighbor_state_changed_concurrently"])

    def test_malformed_snapshot_is_rejected(self) -> None:
        with self.assertRaisesRegex(Plan27EnvironmentError, "malformed"):
            compare_environment_snapshots({}, self.snapshot())

    @patch("pathlib.Path.read_bytes", return_value=b"live setup")
    def test_pinned_setup_drift_stops(self, _read: object) -> None:
        from plan27_environment import POLY_COMPLEX_ROOT

        with patch("plan27_environment._repository_root", return_value=(
            POLY_COMPLEX_ROOT, False,
        )), patch("plan27_environment._git", side_effect=(
            (str(POLY_COMPLEX_ROOT) + "\n").encode(), b"wrong pinned setup",
        )) as git:
            with self.assertRaisesRegex(Plan27EnvironmentError, "drifted"):
                environment_snapshot()
        self.assertEqual(git.call_args_list[-1].args[1][-2:], [
            "show", f"{PINNED_SETUP_COMMIT}:SETUP.md",
        ])

    def test_absolute_clone_override_snapshots_same_pinned_binding(self) -> None:
        setup = b"isolated setup\n"
        expected = sha256(setup).hexdigest()
        runtime = json.dumps({
            "executable": "/apoly/python", "python_version": "3.12.0",
            "implementation": "CPython",
            "deterministic_environment": {},
        }, sort_keys=True).encode() + b"\n"
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "SETUP.md").write_bytes(setup)
            commands: list[list[str]] = []

            def read_only(arguments: list[str], **_options: object) -> bytes:
                commands.append(arguments)
                if arguments[:3] == ["git", "-C", str(root)]:
                    command = arguments[3:]
                    if command == ["rev-parse", "--show-toplevel"]:
                        return (str(root) + "\n").encode()
                    if command == [
                        "show", f"{PINNED_SETUP_COMMIT}:SETUP.md",
                    ]:
                        return setup
                    if command == ["rev-parse", "HEAD"]:
                        return b"a" * 40 + b"\n"
                    return b""
                if "list" in arguments:
                    return b"@EXPLICIT\n"
                return runtime

            with patch.dict(os.environ, {
                POLY_COMPLEX_ROOT_ENV: str(root),
            }), patch(
                "plan27_environment.EXPECTED_SETUP_SHA256", expected,
            ), patch("plan27_environment._run", side_effect=read_only):
                snapshot = environment_snapshot()
        self.assertEqual(snapshot["neighbor_repository"], str(root))
        self.assertEqual(snapshot["setup_path"], str(root / "SETUP.md"))
        self.assertTrue(snapshot["repository_root_override_active"])
        self.assertFalse(
            snapshot["repository_path_is_scientific_identity_input"],
        )
        self.assertEqual(snapshot["setup_sha256"], expected)
        self.assertEqual(
            snapshot["setup_binding_source"],
            f"git_object:{PINNED_SETUP_COMMIT}:SETUP.md",
        )
        self.assertTrue(all(
            command[:3] == ["git", "-C", str(root)]
            for command in commands if command and command[0] == "git"
        ))

    def test_clone_override_rejects_relative_and_nested_roots(self) -> None:
        with patch.dict(os.environ, {
            POLY_COMPLEX_ROOT_ENV: "relative/poly_complex",
        }):
            with self.assertRaisesRegex(
                Plan27EnvironmentError, "absolute clone root",
            ):
                environment_snapshot()
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            nested = root / "nested"
            nested.mkdir()
            with patch.dict(os.environ, {
                POLY_COMPLEX_ROOT_ENV: str(nested),
            }), patch(
                "plan27_environment._run",
                return_value=(str(root) + "\n").encode(),
            ):
                with self.assertRaisesRegex(
                    Plan27EnvironmentError, "git clone root",
                ):
                    environment_snapshot()

    def test_isolated_clone_drift_is_a_campaign_failure(self) -> None:
        before = {
            **self.snapshot(),
            "repository_root_override_active": True,
            "neighbor_repository": "/tmp/isolated-poly-complex",
        }
        after = {**before, "neighbor_head": "b" * 40}
        comparison = compare_environment_snapshots(before, after)
        with self.assertRaisesRegex(
            Plan27CoordinatorError, "isolated Environment-A clone changed",
        ):
            _validate_environment_comparison(
                before, after, comparison,
            )

    def test_isolated_clone_unchanged_is_accepted(self) -> None:
        snapshot = {
            **self.snapshot(),
            "repository_root_override_active": True,
            "neighbor_repository": "/tmp/isolated-poly-complex",
        }
        comparison = compare_environment_snapshots(snapshot, snapshot)
        _validate_environment_comparison(snapshot, snapshot, comparison)


if __name__ == "__main__":
    unittest.main()
