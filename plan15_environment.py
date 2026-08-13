"""Read-only boundary helpers for Plan 15's shared ``apoly`` environment.

The neighboring project is not a workspace dependency: only its already
provisioned environment is used.  Snapshotting repository and package state
before and after an independent check lets the coordinator report concurrent
foreign changes without attributing them to this campaign.
"""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import subprocess


POLY_COMPLEX_ROOT = Path("/home/ogi/github/poly_complex")
APOLY_CONDA = Path("/home/ogi/miniforge3/bin/conda")


class Plan15EnvironmentError(RuntimeError):
    """The shared environment could not be inspected read-only."""


def _run(arguments: list[str]) -> bytes:
    try:
        return subprocess.run(
            arguments, check=True, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        ).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        raise Plan15EnvironmentError(
            f"read-only environment command failed: {arguments[0]}"
        ) from exc


def _digest(payload: bytes) -> str:
    return sha256(payload).hexdigest()


def environment_snapshot() -> dict[str, object]:
    """Hash neighboring state and package inventory without writing either."""

    root = str(POLY_COMPLEX_ROOT)
    status = _run(["git", "-C", root, "status", "--porcelain=v1"])
    tracked = _run(["git", "-C", root, "diff", "--binary"])
    untracked = _run([
        "git", "-C", root, "ls-files", "--others", "--exclude-standard",
    ])
    packages = _run([
        str(APOLY_CONDA), "list", "-n", "apoly", "--explicit",
    ])
    return {
        "kind": "plan15_read_only_environment_snapshot",
        "neighbor_repository": root,
        "status_sha256": _digest(status),
        "status_byte_count": len(status),
        "tracked_diff_sha256": _digest(tracked),
        "tracked_diff_byte_count": len(tracked),
        "untracked_list_sha256": _digest(untracked),
        "untracked_list_byte_count": len(untracked),
        "apoly_explicit_sha256": _digest(packages),
        "neighbor_writes_performed": False,
        "environment_install_or_upgrade_performed": False,
    }


def compare_environment_snapshots(
    before: dict[str, object], after: dict[str, object],
) -> dict[str, object]:
    """Report differences without making a causal claim about concurrent work."""

    keys = (
        "status_sha256", "tracked_diff_sha256", "untracked_list_sha256",
        "apoly_explicit_sha256",
    )
    if not (type(before) is dict and type(after) is dict
            and all(key in before and key in after for key in keys)):
        raise Plan15EnvironmentError("environment snapshots are malformed")
    changed = tuple(key for key in keys if before[key] != after[key])
    return {
        "kind": "plan15_environment_snapshot_comparison",
        "changed_fields": list(changed),
        "identical": not changed,
        "apoly_environment_unchanged": (
            before["apoly_explicit_sha256"] == after["apoly_explicit_sha256"]
        ),
        "neighbor_status_changed_concurrently": any(
            key != "apoly_explicit_sha256" for key in changed
        ),
        "causal_attribution_claimed": False,
        "plan15_access_mode": "read_only",
    }


__all__ = [
    "Plan15EnvironmentError", "compare_environment_snapshots",
    "environment_snapshot",
]
