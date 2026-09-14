#!/usr/bin/env python3
"""Focused contracts for Plan 29's read-only Environment-A binding."""

from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from plan29_environment import (
    DETERMINISTIC_ENVIRONMENT_KEYS, EXPECTED_SETUP_SHA256,
    PINNED_SETUP_COMMIT, POLY_COMPLEX_ROOT_ENV, Plan29EnvironmentError,
    compare_environment_snapshots, environment_snapshot,
)


def _snapshot() -> dict[str, object]:
    executable = "/envs/apoly/bin/python"
    return {
        "setup_sha256": EXPECTED_SETUP_SHA256,
        "worktree_setup_sha256": "worktree",
        "neighbor_head": "a" * 40,
        "status_sha256": "s", "tracked_diff_sha256": "t",
        "staged_diff_sha256": "c", "untracked_list_sha256": "u",
        "apoly_explicit_sha256": "p", "apoly_runtime_sha256": "r",
        "apoly_python_executable": executable,
        "campaign_python_executable": executable,
        "campaign_interpreter_matches_apoly": True,
        "neighbor_repository": "/first/clone",
    }


class Plan29EnvironmentTests(unittest.TestCase):
    def test_identical_snapshot_is_read_only(self) -> None:
        row = _snapshot()
        report = compare_environment_snapshots(row, row)
        self.assertTrue(report["identical"])
        self.assertTrue(report["setup_binding_unchanged"])
        self.assertTrue(report["campaign_interpreter_matches_apoly"])
        self.assertEqual(report["plan29_access_mode"], "read_only")
        self.assertFalse(report["causal_attribution_claimed"])

    def test_paths_are_operational_not_scientific_state(self) -> None:
        first = _snapshot()
        second = {
            **first, "neighbor_repository": "/second/clone",
            "setup_path": "/second/clone/SETUP.md",
        }
        self.assertTrue(compare_environment_snapshots(first, second)["identical"])

    def test_environment_and_neighbor_drift_remain_separate(self) -> None:
        first = _snapshot()
        environment = compare_environment_snapshots(
            first, {**first, "apoly_explicit_sha256": "changed"},
        )
        self.assertFalse(environment["apoly_environment_unchanged"])
        self.assertFalse(environment["neighbor_state_changed_concurrently"])
        neighbor = compare_environment_snapshots(
            first, {**first, "neighbor_head": "b" * 40},
        )
        self.assertTrue(neighbor["neighbor_state_changed_concurrently"])
        self.assertFalse(neighbor["causal_attribution_claimed"])

    def test_campaign_interpreter_must_equal_apoly(self) -> None:
        first = _snapshot()
        report = compare_environment_snapshots(first, {
            **first, "campaign_python_executable": "/usr/bin/python",
            "campaign_interpreter_matches_apoly": False,
        })
        self.assertFalse(report["identical"])
        self.assertFalse(report["apoly_environment_unchanged"])
        self.assertFalse(report["campaign_interpreter_matches_apoly"])

    def test_malformed_snapshot_fails_closed(self) -> None:
        with self.assertRaisesRegex(Plan29EnvironmentError, "malformed"):
            compare_environment_snapshots({}, _snapshot())

    def test_snapshot_uses_only_read_only_git_and_conda_commands(self) -> None:
        setup = b"isolated pinned setup\n"
        expected = sha256(setup).hexdigest()
        executable = str(Path(sys.executable).resolve())
        runtime = json.dumps({
            "executable": executable,
            "python_version": "3.11.15",
            "implementation": "CPython",
            "deterministic_environment": {
                name: None for name in DETERMINISTIC_ENVIRONMENT_KEYS
            },
        }, sort_keys=True).encode("ascii") + b"\n"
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
                "plan29_environment.EXPECTED_SETUP_SHA256", expected,
            ), patch("plan29_environment._run", side_effect=read_only):
                snapshot = environment_snapshot()

        self.assertEqual(snapshot["kind"],
                         "plan29_read_only_environment_snapshot")
        self.assertEqual(snapshot["neighbor_repository"], str(root))
        self.assertTrue(snapshot["repository_root_override_active"])
        self.assertTrue(snapshot["campaign_interpreter_matches_apoly"])
        self.assertFalse(snapshot["neighbor_writes_performed"])
        self.assertFalse(snapshot["environment_install_or_upgrade_performed"])
        git_commands = [row[3:] for row in commands if row[0] == "git"]
        self.assertEqual(git_commands, [
            ["rev-parse", "--show-toplevel"],
            ["show", f"{PINNED_SETUP_COMMIT}:SETUP.md"],
            ["rev-parse", "HEAD"], ["status", "--porcelain=v1"],
            ["diff", "--binary"], ["diff", "--cached", "--binary"],
            ["ls-files", "--others", "--exclude-standard"],
        ])
        self.assertTrue(all(
            "install" not in row and "update" not in row
            for row in commands
        ))

    def test_relative_or_nested_clone_override_is_rejected(self) -> None:
        with patch.dict(os.environ, {
            POLY_COMPLEX_ROOT_ENV: "relative/poly_complex",
        }):
            with self.assertRaisesRegex(
                Plan29EnvironmentError, "absolute clone root",
            ):
                environment_snapshot()
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            nested = root / "nested"
            nested.mkdir()
            with patch.dict(os.environ, {
                POLY_COMPLEX_ROOT_ENV: str(nested),
            }), patch(
                "plan29_environment._run",
                return_value=(str(root) + "\n").encode(),
            ):
                with self.assertRaisesRegex(
                    Plan29EnvironmentError, "git clone root",
                ):
                    environment_snapshot()


if __name__ == "__main__":
    unittest.main()
