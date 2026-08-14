"""Read-only access to the shared Plan-20 ``apoly`` environment.

The neighboring checkout is an external tool provider, never an output
directory.  Comparisons report drift without attributing concurrent work.
"""

from __future__ import annotations

from hashlib import sha256
import os
from pathlib import Path
import subprocess


POLY_COMPLEX_ROOT = Path("/home/ogi/github/poly_complex")
POLY_COMPLEX_SETUP = POLY_COMPLEX_ROOT / "SETUP.md"
APOLY_CONDA = Path("/home/ogi/miniforge3/bin/conda")
PINNED_SETUP_COMMIT = "eb2d93be4b5a2fbcdcb3268913307048b7aba5e5"
EXPECTED_SETUP_SHA256 = (
    "477ec49d8a6576f75c4df70f4a80d4d5c2bf3f3993cc575c13d390d6d07eb956"
)


class Plan20EnvironmentError(RuntimeError):
    """A read-only environment inspection or immutable binding failed."""


def _run(arguments: list[str], *, environment: dict[str, str] | None = None) -> bytes:
    try:
        return subprocess.run(
            arguments, check=True, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, env=environment,
        ).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        raise Plan20EnvironmentError(
            f"read-only environment command failed: {arguments[0]}"
        ) from exc


def _digest(payload: bytes) -> str:
    return sha256(payload).hexdigest()


def _git(arguments: list[str]) -> bytes:
    environment = dict(os.environ)
    environment["GIT_OPTIONAL_LOCKS"] = "0"
    return _run(
        ["git", "-C", str(POLY_COMPLEX_ROOT), *arguments],
        environment=environment,
    )


def _status_rows(payload: bytes) -> tuple[str, ...]:
    try:
        return tuple(sorted(row for row in payload.decode().splitlines() if row))
    except UnicodeDecodeError as exc:
        raise Plan20EnvironmentError("neighbor status is not UTF-8") from exc


def environment_snapshot() -> dict[str, object]:
    """Bind the canonical SETUP object and inspect every live neighbor surface.

    The worktree is owned by another campaign and may legitimately be dirty.
    Reading the pinned Git object keeps Plan 20's toolchain contract stable;
    the live ``SETUP.md`` bytes are still recorded so concurrent drift is not
    hidden or attributed to this read-only campaign.
    """

    try:
        worktree_setup = POLY_COMPLEX_SETUP.read_bytes()
    except OSError as exc:
        raise Plan20EnvironmentError(
            "shared environment SETUP.md cannot be read"
        ) from exc
    setup = _git(["show", f"{PINNED_SETUP_COMMIT}:SETUP.md"])
    setup_digest = _digest(setup)
    if setup_digest != EXPECTED_SETUP_SHA256:
        raise Plan20EnvironmentError("shared environment SETUP.md drifted")

    status = _git(["status", "--porcelain=v1"])
    tracked = _git(["diff", "--binary"])
    staged = _git(["diff", "--cached", "--binary"])
    untracked = _git(["ls-files", "--others", "--exclude-standard"])
    packages = _run([str(APOLY_CONDA), "list", "-n", "apoly", "--explicit"])
    rows = _status_rows(status)
    return {
        "kind": "plan20_read_only_environment_snapshot",
        "neighbor_repository": str(POLY_COMPLEX_ROOT),
        "setup_path": str(POLY_COMPLEX_SETUP),
        "setup_binding_source": (
            f"git_object:{PINNED_SETUP_COMMIT}:SETUP.md"
        ),
        "setup_sha256": setup_digest,
        "setup_byte_count": len(setup),
        "worktree_setup_sha256": _digest(worktree_setup),
        "worktree_setup_byte_count": len(worktree_setup),
        "worktree_setup_matches_binding": worktree_setup == setup,
        "status_rows": list(rows),
        "status_sha256": _digest(status),
        "status_byte_count": len(status),
        "tracked_diff_sha256": _digest(tracked),
        "tracked_diff_byte_count": len(tracked),
        "staged_diff_sha256": _digest(staged),
        "staged_diff_byte_count": len(staged),
        "untracked_list_sha256": _digest(untracked),
        "untracked_list_byte_count": len(untracked),
        "apoly_explicit_sha256": _digest(packages),
        "neighbor_writes_performed": False,
        "environment_install_or_upgrade_performed": False,
        "access_mode": "read_only",
    }


def compare_environment_snapshots(
    before: dict[str, object], after: dict[str, object],
) -> dict[str, object]:
    """Report byte drift, explicitly declining causal attribution."""

    keys = (
        "setup_sha256", "worktree_setup_sha256", "status_sha256",
        "tracked_diff_sha256", "staged_diff_sha256",
        "untracked_list_sha256",
        "apoly_explicit_sha256",
    )
    if not (type(before) is dict and type(after) is dict
            and all(key in before and key in after for key in keys)):
        raise Plan20EnvironmentError("environment snapshots are malformed")
    changed = tuple(key for key in keys if before[key] != after[key])
    return {
        "kind": "plan20_environment_snapshot_comparison",
        "changed_fields": list(changed),
        "identical": not changed,
        "setup_binding_unchanged": (
            before["setup_sha256"] == after["setup_sha256"]
            == EXPECTED_SETUP_SHA256
        ),
        "apoly_environment_unchanged": (
            before["apoly_explicit_sha256"]
            == after["apoly_explicit_sha256"]
        ),
        "neighbor_status_changed_concurrently": any(
            key not in {"setup_sha256", "apoly_explicit_sha256"}
            for key in changed
        ),
        "causal_attribution_claimed": False,
        "plan20_access_mode": "read_only",
    }


__all__ = [
    "APOLY_CONDA", "EXPECTED_SETUP_SHA256", "PINNED_SETUP_COMMIT",
    "POLY_COMPLEX_ROOT",
    "POLY_COMPLEX_SETUP", "Plan20EnvironmentError",
    "compare_environment_snapshots", "environment_snapshot",
]
