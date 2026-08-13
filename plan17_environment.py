"""Read-only access to the shared Plan-17 ``apoly`` environment.

The neighboring ``poly_complex`` checkout is an environment provider, never a
writable dependency.  Snapshot changes are reported without attributing
concurrent work to this campaign.
"""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import subprocess


POLY_COMPLEX_ROOT = Path("/home/ogi/github/poly_complex")
APOLY_CONDA = Path("/home/ogi/miniforge3/bin/conda")


class Plan17EnvironmentError(RuntimeError):
    """A read-only environment inspection failed."""


def _run(arguments: list[str]) -> bytes:
    try:
        return subprocess.run(
            arguments, check=True, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        ).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        raise Plan17EnvironmentError(
            f"read-only environment command failed: {arguments[0]}"
        ) from exc


def _digest(payload: bytes) -> str:
    return sha256(payload).hexdigest()


def environment_snapshot() -> dict[str, object]:
    """Hash neighboring state and the installed package inventory."""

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
        "kind": "plan17_read_only_environment_snapshot",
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
    """Compare snapshots without claiming causation for outside changes."""

    keys = (
        "status_sha256", "tracked_diff_sha256", "untracked_list_sha256",
        "apoly_explicit_sha256",
    )
    if not (type(before) is dict and type(after) is dict
            and all(key in before and key in after for key in keys)):
        raise Plan17EnvironmentError("environment snapshots are malformed")
    changed = tuple(key for key in keys if before[key] != after[key])
    return {
        "kind": "plan17_environment_snapshot_comparison",
        "changed_fields": list(changed),
        "identical": not changed,
        "apoly_environment_unchanged": (
            before["apoly_explicit_sha256"]
            == after["apoly_explicit_sha256"]
        ),
        "neighbor_status_changed_concurrently": any(
            key != "apoly_explicit_sha256" for key in changed
        ),
        "causal_attribution_claimed": False,
        "plan17_access_mode": "read_only",
    }


__all__ = [
    "Plan17EnvironmentError", "compare_environment_snapshots",
    "environment_snapshot",
]
