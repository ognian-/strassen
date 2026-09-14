"""Read-only Environment-A binding for the bounded Plan-29 campaign.

Plan 29 uses the ``apoly`` interpreter described by the neighboring
``poly_complex`` checkout, but that checkout is evidence rather than a work
area.  Every command in this module is observational.  Git is explicitly
asked not to take optional locks and neither conda nor pip is invoked in a
mutating mode.
"""

from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

from plan25_fixture_data import EXPECTED_SETUP_SHA256, PINNED_SETUP_COMMIT


POLY_COMPLEX_ROOT_ENV = "PLAN29_POLY_COMPLEX_ROOT"
POLY_COMPLEX_ROOT = Path("/home/ogi/github/poly_complex")
POLY_COMPLEX_SETUP = POLY_COMPLEX_ROOT / "SETUP.md"
APOLY_CONDA = Path("/home/ogi/miniforge3/bin/conda")
DETERMINISTIC_ENVIRONMENT_KEYS = (
    "PYTHONHASHSEED", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
)


class Plan29EnvironmentError(RuntimeError):
    """A read-only inspection or immutable setup binding failed."""


def _run(
    arguments: list[str], *, environment: dict[str, str] | None = None,
) -> bytes:
    try:
        return subprocess.run(
            arguments, check=True, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, env=environment,
        ).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        raise Plan29EnvironmentError(
            f"read-only environment command failed: {arguments[0]}"
        ) from exc


def _digest(payload: bytes) -> str:
    return sha256(payload).hexdigest()


def _repository_root() -> tuple[Path, bool]:
    """Resolve the default checkout or one explicit absolute clone root."""

    override = os.environ.get(POLY_COMPLEX_ROOT_ENV)
    requested = POLY_COMPLEX_ROOT if override is None else Path(override)
    if override is not None and not requested.is_absolute():
        raise Plan29EnvironmentError(
            f"{POLY_COMPLEX_ROOT_ENV} must name an absolute clone root"
        )
    try:
        root = requested.resolve(strict=True)
    except OSError as exc:
        raise Plan29EnvironmentError(
            "poly_complex environment root cannot be resolved"
        ) from exc
    if not root.is_dir():
        raise Plan29EnvironmentError(
            "poly_complex environment root is not a directory"
        )
    return root, override is not None


def _git(root: Path, arguments: list[str]) -> bytes:
    environment = dict(os.environ)
    environment["GIT_OPTIONAL_LOCKS"] = "0"
    return _run(
        ["git", "-C", str(root), *arguments], environment=environment,
    )


def _utf8_rows(payload: bytes, label: str) -> tuple[str, ...]:
    try:
        return tuple(sorted(
            row for row in payload.decode("utf-8").splitlines() if row
        ))
    except UnicodeDecodeError as exc:
        raise Plan29EnvironmentError(f"{label} is not UTF-8") from exc


def environment_snapshot() -> dict[str, object]:
    """Bind SETUP.md and inspect every shared surface without writing it."""

    root, override_active = _repository_root()
    setup_path = root / "SETUP.md"
    top_level = Path(_git(
        root, ["rev-parse", "--show-toplevel"],
    ).decode("utf-8").strip()).resolve()
    if top_level != root:
        raise Plan29EnvironmentError(
            "poly_complex environment root is not a git clone root"
        )
    try:
        worktree_setup = setup_path.read_bytes()
    except OSError as exc:
        raise Plan29EnvironmentError(
            "shared environment SETUP.md cannot be read"
        ) from exc
    pinned_setup = _git(root, [
        "show", f"{PINNED_SETUP_COMMIT}:SETUP.md",
    ])
    pinned_digest = _digest(pinned_setup)
    if pinned_digest != EXPECTED_SETUP_SHA256:
        raise Plan29EnvironmentError("shared environment SETUP.md drifted")
    neighbor_head = _git(root, ["rev-parse", "HEAD"]).decode(
        "ascii"
    ).strip()
    if not (
        len(neighbor_head) == 40
        and all(character in "0123456789abcdef"
                for character in neighbor_head)
    ):
        raise Plan29EnvironmentError("neighbor HEAD is malformed")
    status = _git(root, ["status", "--porcelain=v1"])
    tracked = _git(root, ["diff", "--binary"])
    staged = _git(root, ["diff", "--cached", "--binary"])
    untracked = _git(root, ["ls-files", "--others", "--exclude-standard"])
    packages = _run([str(APOLY_CONDA), "list", "-n", "apoly", "--explicit"])
    try:
        runtime = json.loads(_run([
            str(APOLY_CONDA), "run", "--no-capture-output", "-n", "apoly",
            "python", "-c",
            (
                "import json,os,platform,sys;"
                "print(json.dumps({'executable':sys.executable,"
                "'python_version':platform.python_version(),"
                "'implementation':platform.python_implementation(),"
                "'deterministic_environment':{k:os.environ.get(k) for k in "
                + repr(DETERMINISTIC_ENVIRONMENT_KEYS)
                + "}},sort_keys=True))"
            ),
        ]).decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise Plan29EnvironmentError(
            "apoly runtime description is malformed"
        ) from exc
    required_runtime = {
        "executable", "python_version", "implementation",
        "deterministic_environment",
    }
    if not (
        type(runtime) is dict and set(runtime) == required_runtime
        and type(runtime["executable"]) is str
        and type(runtime["python_version"]) is str
        and type(runtime["implementation"]) is str
        and type(runtime["deterministic_environment"]) is dict
        and set(runtime["deterministic_environment"])
        == set(DETERMINISTIC_ENVIRONMENT_KEYS)
    ):
        raise Plan29EnvironmentError("apoly runtime description is malformed")
    campaign_executable = str(Path(sys.executable).resolve())
    apoly_executable = str(Path(runtime["executable"]).resolve())
    return {
        "kind": "plan29_read_only_environment_snapshot",
        "neighbor_repository": str(root),
        "setup_path": str(setup_path),
        "repository_root_override_active": override_active,
        "repository_path_is_scientific_identity_input": False,
        "setup_binding_source": (
            f"git_object:{PINNED_SETUP_COMMIT}:SETUP.md"
        ),
        "setup_sha256": pinned_digest,
        "setup_byte_count": len(pinned_setup),
        "worktree_setup_sha256": _digest(worktree_setup),
        "worktree_setup_byte_count": len(worktree_setup),
        "worktree_setup_matches_binding": worktree_setup == pinned_setup,
        "neighbor_head": neighbor_head,
        "status_rows": list(_utf8_rows(status, "neighbor status")),
        "status_sha256": _digest(status),
        "status_byte_count": len(status),
        "tracked_diff_sha256": _digest(tracked),
        "tracked_diff_byte_count": len(tracked),
        "staged_diff_sha256": _digest(staged),
        "staged_diff_byte_count": len(staged),
        "untracked_list_sha256": _digest(untracked),
        "untracked_list_byte_count": len(untracked),
        "apoly_explicit_sha256": _digest(packages),
        "apoly_python_executable": apoly_executable,
        "campaign_python_executable": campaign_executable,
        "campaign_interpreter_matches_apoly": (
            campaign_executable == apoly_executable
        ),
        "apoly_python_version": runtime["python_version"],
        "apoly_python_implementation": runtime["implementation"],
        "deterministic_environment_keys": list(
            DETERMINISTIC_ENVIRONMENT_KEYS
        ),
        "deterministic_environment": runtime[
            "deterministic_environment"
        ],
        "apoly_runtime_sha256": _digest(json.dumps(
            runtime, sort_keys=True, separators=(",", ":"),
        ).encode("ascii")),
        "neighbor_writes_performed": False,
        "environment_install_or_upgrade_performed": False,
        "access_mode": "read_only",
    }


def compare_environment_snapshots(
    before: dict[str, object], after: dict[str, object],
) -> dict[str, object]:
    """Report observed drift without attributing concurrent user changes."""

    keys = (
        "setup_sha256", "worktree_setup_sha256", "neighbor_head",
        "status_sha256", "tracked_diff_sha256", "staged_diff_sha256",
        "untracked_list_sha256", "apoly_explicit_sha256",
        "apoly_runtime_sha256", "apoly_python_executable",
        "campaign_python_executable", "campaign_interpreter_matches_apoly",
    )
    if not (
        type(before) is dict and type(after) is dict
        and all(key in before and key in after for key in keys)
    ):
        raise Plan29EnvironmentError("environment snapshots are malformed")
    changed = tuple(key for key in keys if before[key] != after[key])
    git_keys = set(keys) - {
        "setup_sha256", "apoly_explicit_sha256", "apoly_runtime_sha256",
        "apoly_python_executable", "campaign_python_executable",
        "campaign_interpreter_matches_apoly",
    }
    return {
        "kind": "plan29_environment_snapshot_comparison",
        "changed_fields": list(changed),
        "identical": not changed,
        "setup_binding_unchanged": (
            before["setup_sha256"] == after["setup_sha256"]
            == EXPECTED_SETUP_SHA256
        ),
        "apoly_environment_unchanged": (
            before["apoly_explicit_sha256"]
            == after["apoly_explicit_sha256"]
            and before["apoly_runtime_sha256"]
            == after["apoly_runtime_sha256"]
            and before["apoly_python_executable"]
            == after["apoly_python_executable"]
            and before["campaign_python_executable"]
            == after["campaign_python_executable"]
            and before["campaign_interpreter_matches_apoly"] is True
            and after["campaign_interpreter_matches_apoly"] is True
        ),
        "campaign_interpreter_matches_apoly": (
            before["campaign_interpreter_matches_apoly"] is True
            and after["campaign_interpreter_matches_apoly"] is True
            and before["campaign_python_executable"]
            == before["apoly_python_executable"]
            and after["campaign_python_executable"]
            == after["apoly_python_executable"]
        ),
        "neighbor_state_changed_concurrently": any(
            key in git_keys for key in changed
        ),
        "causal_attribution_claimed": False,
        "plan29_access_mode": "read_only",
    }


__all__ = [
    "APOLY_CONDA", "DETERMINISTIC_ENVIRONMENT_KEYS",
    "EXPECTED_SETUP_SHA256", "PINNED_SETUP_COMMIT", "POLY_COMPLEX_ROOT",
    "POLY_COMPLEX_ROOT_ENV", "POLY_COMPLEX_SETUP",
    "Plan29EnvironmentError", "compare_environment_snapshots",
    "environment_snapshot",
]
