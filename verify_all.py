#!/usr/bin/env python3
"""Deterministic, isolated subprocess manifest for live audit verifiers."""

from __future__ import annotations

import argparse
import ctypes
import json
from hashlib import sha256
import os
from pathlib import Path
import selectors
import shutil
import signal
import stat
import subprocess
import sys
import time
from contextlib import contextmanager
from dataclasses import dataclass
from tempfile import TemporaryDirectory
from typing import Iterator, Mapping

from verification import VerificationError, require, require_rejected


ROOT = Path(__file__).resolve().parent
MAX_ENTRY_TIMEOUT = 300
MAX_CAPTURE_BYTES = 1_048_576
PROCESS_GRACE_SECONDS = 0.5
DESCENDANT_CLEANUP_SECONDS = 2.0
DESCENDANT_QUIESCENT_SCANS = 3
EXCLUDED_DIRECTORY_NAMES = frozenset({".git", "__pycache__"})
PR_SET_CHILD_SUBREAPER = 36
_CHILD_SUBREAPER_ENABLED = False


@dataclass(frozen=True)
class Entry:
    script: str
    timeout: int
    claim_ids: tuple[str, ...]
    expected_markers: tuple[str, ...]
    deliverable_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class BoundedProcessResult:
    returncode: int
    stdout: str
    elapsed: float
    timed_out: bool
    output_limit_exceeded: bool
    invalid_utf8: bool


@dataclass(frozen=True, order=True)
class ProcessIdentity:
    """PID plus Linux start time, preventing cleanup across PID reuse."""

    pid: int
    start_time: int


@dataclass(frozen=True)
class ProcessRecord:
    identity: ProcessIdentity
    parent_pid: int
    state: str


@dataclass
class DescendantScope:
    """Processes attributable to one bounded invocation and no earlier child."""

    runner: ProcessIdentity
    preexisting_children: frozenset[ProcessIdentity]
    protected: set[ProcessIdentity]
    related: set[ProcessIdentity]
    leader: ProcessIdentity | None = None

    @classmethod
    def capture(cls) -> "DescendantScope":
        snapshot = _proc_snapshot()
        runner_record = snapshot.get(os.getpid())
        require(runner_record is not None,
                "bounded runner is absent from the Linux process table")
        direct = frozenset(
            record.identity for record in snapshot.values()
            if record.parent_pid == runner_record.identity.pid
        )
        protected = set(direct)
        protected.update(_descendants_in_snapshot(snapshot, protected))
        return cls(
            runner_record.identity, direct, protected, set(), None)

    def bind_leader(self, process_id: int) -> None:
        record = _proc_record(process_id)
        require(record is not None and record.parent_pid == self.runner.pid,
                "bounded verifier leader was not created as a direct child")
        require(record.identity not in self.protected,
                "bounded verifier leader collides with a pre-existing child")
        self.leader = record.identity
        self.related.add(record.identity)

    def observe(self) -> dict[int, ProcessRecord]:
        snapshot = _proc_snapshot()
        self.protected.update(
            _descendants_in_snapshot(snapshot, self.protected))
        self.related.update(
            _descendants_in_snapshot(snapshot, self.related))

        # Once the leader or an intermediate exits, the subreaper adopts its
        # remaining descendants directly.  The pre-spawn child forest is the
        # exclusion boundary, so only new, non-protected direct children enter
        # this invocation's scope.
        for record in snapshot.values():
            if record.parent_pid != self.runner.pid:
                continue
            identity = record.identity
            if identity in self.preexisting_children or identity in self.protected:
                self.protected.add(identity)
            else:
                self.related.add(identity)
        self.protected.update(
            _descendants_in_snapshot(snapshot, self.protected))
        self.related.update(
            _descendants_in_snapshot(snapshot, self.related))
        require(not (self.protected & self.related),
                "bounded descendant scope overlapped a pre-existing child forest")
        return snapshot

    def current(self, snapshot: dict[int, ProcessRecord]) -> tuple[ProcessRecord, ...]:
        return tuple(sorted(
            (record for record in snapshot.values()
             if record.identity in self.related),
            key=lambda record: record.identity,
        ))


FAST = (
    Entry("validate_claims.py", 10, ("P0-REGISTRY-INTEGRITY",),
          ("malformed registry/status fixtures rejected",)),
    Entry("audit1_factor_matroids.py", 20,
          ("P0-SANDWICH-64", "P0-CHART-NONDESCENT", "P0-FACTOR-MATROIDS",
           "P0-UNSIGNED-SUPPORT-NONDESCENT"),
          ("dense one-coefficient corruption is rejected",
           "zero-vector matroid mutation changes the circuit set",
           "dense chart:", "that same dense image satisfies all 64")),
    Entry("gadget_isotropy.py", 20, ("P0-CUBE-SUBGROUP",),
          ("duplicate-action mutation: REJECTED",)),
    Entry("delsarte_lp.py", 30, ("P0-DELSARTE-NEGATIVE",),
          ("perturbed fixtures rejected: PASS",)),
)

FULL_EXTRA = (
    Entry("syzygy_basis.py", 60, ("P0-SHORT-MOVE-PROFILE",),
          ("corrupted persisted move rejected end-to-end",)),
    Entry("laderman_link.py", 240, ("P0-N3-LOCAL-SAMPLE",),
          ("3/3 named runs stall at error 3",)),
)

P5_PHASE0 = (
    Entry("p5_phase0_checks.py", 60, (), (
        "registry taxonomy: PASS (114 typed rows; 64 research OPEN rows)",
        "historical semantic lint: PASS (120 threads; 18 policy exclusions)",
        "deferral reviewer sign-off: PASS",
        "P5 PHASE 0 CHECKS PASS",
    ), ("P5A-REGISTRY",)),
)

P5_PHASE1 = (
    Entry("p5_phase1_checks.py", 60, (), (
        "modular setting; orbit and fixed-point data",
        "orbit-assignment mutation: REJECTED",
        "fixed-space mutation: REJECTED",
        "strict-schema and bounded-loader mutations: REJECTED",
        "malformed and non-group declared actions: REJECTED",
        "proper residual subgroup propagation: PASS",
        "P5 PHASE 1 CHECKS PASS (independently reviewed and complete)",
    ), ("P5A-SYMMETRY",)),
)

P5_PHASE2 = (
    Entry("p5_phase2_checks.py", 300, (), (
        "phase2 bound producer/feed augmented-hub and mutation gates [ok]",
        "phase2 polynomial nested-hub validation/work gates [ok]",
        "phase2 deterministic distribute/collect inverse gates [ok]",
        "phase2 canonical shells and public-boundary revalidation gates [ok]",
        "phase2 foundational proof and OPEN research-boundary gates [ok]",
        "phase2 strict bounded report and review-lifecycle gates [ok]",
        "phase2 unmodified Phase-4 and registry normal/-O regressions [ok]",
        "P5 PHASE 2 CHECKS PASS",
    ), ("P5A-PROP-SIGNATURE",)),
)

P5_PHASE3 = (
    Entry("p5_phase3_checks.py", 180, (
        "P5A-TRANSITION-PRESENTATION-U2-GF2",
        "P5A-RELATION-BRIDGES-U2-GF2",
        "P5A-BOUNDED-LOCAL-GENERATION-U2-GF2",
        "P5A-WORD-DISTANCE-UPPER-11",
    ), (
        "phase3 transition and faithfulness mutations [ok]",
        "phase3 relation-cell inclusion and quotient arithmetic [ok]",
        "phase3 typed relation bridge mutations [ok]",
        "phase3 bounded local generation mutations [ok]",
        "phase3 upper-11 path mutations [ok]",
        "P5 PHASE 3 CHECKS PASS",
    )),
)

P5_PHASE4 = (
    Entry("p5_phase4_checks.py", 180, (
        "P5A-SYNDROME-CENSUS-U2-GF2-WLE4",
        "P5A-SYNDROME-TOWER-K1-WLE4",
        "P5A-SYNDROME-TOWER-K2-WLE3",
    ), (
        "phase4 exact base/Burnside/toy/K2 recomputation [ok]",
        "phase4 complete exact/capped/open coverage ledger [ok]",
        "phase4 hostile/corrupt report mutations [ok]",
        "phase4 syndrome-family and tower-disclaimer typing [ok]",
        "phase4 prerequisite/lifecycle/terminal taxonomy boundaries [ok]",
        "P5 PHASE 4 CHECKS PASS",
    )),
)

P5_PHASE5 = (
    Entry("p5_phase5_checks.py", 180, (
        "P5A-EPSILON-MATROID-RANK-U2-GF2",
        "P5A-SYZYGY-CODE-SHELLS-U2-GF2-WLE4",
    ), (
        "phase5 typed constructor coverage and nonactivation semantics [ok]",
        "phase5 represented epsilon matroid rank and schema mutations [ok]",
        "phase5 typed Greene and syzygy-shell mutations [ok]",
        "phase5 G16 orbit frontier and exact F7 obstruction [ok]",
        "phase5 hostile JSON/files/Boolean/subclass/oversize mutations [ok]",
        "phase5 registry, terminal legality, and monotone lifecycle [ok]",
        "P5 PHASE 5 CHECKS PASS",
    )),
)

P5_PHASE6 = (
    Entry("p5_phase6_checks.py", 300, (
        "P5A-GF2-RANK7-CLASSIFICATION",
        "P5A-GF2-FAITHFUL-ACTION",
        "P5A-GF2-PRESENTATION-KERNEL-ACTION",
        "P5A-K33-RECONSTRUCTION",
        "P5A-Q-THETA-SIGN-CUBE",
        "P5A-SIGNED-GRAM-RECORDED-ORBIT",
    ), (
        "phase6 GF2 exhaustion certificate mutations [ok]",
        "phase6 action, tangent, and K33 mutations [ok]",
        "phase6 Q and finite attempt mutations [ok]",
        "phase6 N3 source-gate and degeneration coverage [ok]",
        "phase6 exact taxonomy ledger and lifecycle mutations [ok]",
        "phase6 hostile JSON/files/schema mutations [ok]",
        "P5 PHASE 6 CHECKS PASS",
    )),
)

P5_PHASE7 = (
    Entry("p5_phase7_checks.py", 60, (), (
        "phase7 registration formulations and nonclaims [ok]",
        "phase7 global taxonomy terminal and parent resolution [ok]",
        "phase7 historical threads and cited reviews [ok]",
        "phase7 source review disposition and unsigned lifecycle [ok]",
        "phase7 hostile schema and mutation fixtures [ok]",
        "phase7 optimization-independent checks [ok]",
        "P5 PHASE 7 CHECKS PASS",
    ), ("P5A-INTEGRATION",)),
)

# Phase gates certify implementation deliverables, not fabricated live claims.
PHASE_GATES = (
    Entry("phase1_checks.py", 60, (), ("PHASE 1 CHECKS PASS",),
          ("P1-CORE",)),
    Entry("phase2_checks.py", 60, (), ("PHASE 2 CHECKS PASS",),
          ("P2-INTRINSIC",)),
    Entry("phase3_checks.py", 120, (), ("PHASE 3 CHECKS PASS",),
          ("P3-FINITE-NF", "P3-DEFORMATION")),
    Entry("phase4_checks.py", 120, (), ("PHASE 4 CHECKS PASS",),
          ("P4-RELATIONS", "P4-HIGHER", "P4-PROP")),
    Entry("phase5_checks.py", 120, (), ("PHASE 5 CHECKS PASS",),
          ("P5-ENCODERS",)),
    Entry("phase6_checks.py", 60, (), ("phase6 checks: PASS",),
          ("P6-N3",)),
    Entry("phase7_checks.py", 120, (), ("PHASE 7 CHECKS PASS",), (
        "P7-CHART-CONTEXT", "P7-U3-LIFT", "P7-BOUNDED-INTERFACES",
        "P7-VISUALIZATION", "P7-RESEARCH",
    )),
)

ALL_ENTRIES = (
    FAST + FULL_EXTRA + P5_PHASE0 + P5_PHASE1 + P5_PHASE2 + P5_PHASE3
    + P5_PHASE4 + P5_PHASE5 + P5_PHASE6 + PHASE_GATES + P5_PHASE7
)

REUSABLE_MODULES = (
    "exact_linalg", "tensor_scheme", "brent", "equivalence", "scheme_io",
    "intrinsic", "chart_statistics", "intrinsic_report",
    "finite_normal_form", "deformation", "realization",
    "relations", "operations", "laurent", "secondary_syzygies",
    "gadget_prop", "operad_dp",
    "u2_classification", "u2_lower_bound", "substitution_checker",
    "support_filtration",
    "n3_corpus", "n3_sparse_tangent", "n3_experiment",
    "chart_context", "u3_lift", "legacy_interfaces", "support_gram",
    "transition_presentation", "relation_bridges", "syndrome_census",
    "wiring_diagram", "matroid_polynomial",
    "classification_common", "gf2_exhaustion", "gf2_tangent_stabilizer",
    "k33_reconstruction", "q_classification_attempts", "n3_cross_corpus",
    "n3_degeneration_probe", "classification_assemblies",
)


def entries_for_suite(suite: object) -> tuple[Entry, ...]:
    require(type(suite) is str and suite in {"fast", "full"},
            "suite must be exactly 'fast' or 'full'")
    return FAST if suite == "fast" else ALL_ENTRIES


def _regular_nonsymlink_file(path: Path, label: str) -> None:
    try:
        metadata = path.lstat()
    except OSError as exc:
        raise VerificationError(f"{label} cannot be inspected: {exc}") from exc
    require(stat.S_ISREG(metadata.st_mode),
            f"{label} must be a non-symlink regular file")


def _validate_runtime_entry(entry: object, root: Path) -> Entry:
    require(type(entry) is Entry, "verification manifest contains a non-Entry value")
    require(type(entry.script) is str and bool(entry.script)
            and entry.script == entry.script.strip(),
            "manifest script must be nonempty strict text")
    script_path = Path(entry.script)
    require(not script_path.is_absolute() and script_path.parts == (entry.script,)
            and entry.script.endswith(".py"),
            "manifest script must be a root-relative Python filename")
    _regular_nonsymlink_file(root / script_path, f"manifest script {entry.script}")
    require(type(entry.timeout) is int and 1 <= entry.timeout <= MAX_ENTRY_TIMEOUT,
            f"{entry.script}: timeout must be an integer in [1, {MAX_ENTRY_TIMEOUT}]")
    for field_name, values in (
        ("claim_ids", entry.claim_ids),
        ("deliverable_ids", entry.deliverable_ids),
        ("expected_markers", entry.expected_markers),
    ):
        require(type(values) is tuple and all(
            type(value) is str and bool(value) and value == value.strip()
            for value in values
        ), f"{entry.script}: {field_name} must be a strict tuple of nonempty strings")
        require(len(values) == len(set(values)),
                f"{entry.script}: {field_name} contains duplicates")
    require(bool(entry.claim_ids) != bool(entry.deliverable_ids),
            f"{entry.script}: exactly one traceability domain must be populated")
    require(bool(entry.expected_markers) and all(
        "\n" not in marker and "\r" not in marker and len(marker) <= 256
        for marker in entry.expected_markers
    ), f"{entry.script}: expected markers are empty, multiline, or oversized")
    return entry


def _walk_controlled_tree(root: Path) -> tuple[tuple[str, str, str], ...]:
    """Hash a closed regular-file tree, rejecting links and special files."""
    require(isinstance(root, Path) and root.is_absolute(),
            "controlled-tree root must be an absolute Path")
    records: list[tuple[str, str, str]] = []

    def visit(directory: Path, relative: Path) -> None:
        try:
            children = sorted(os.scandir(directory), key=lambda item: item.name)
        except OSError as exc:
            raise VerificationError(
                f"controlled tree cannot be scanned at {relative}: {exc}") from exc
        for child in children:
            child_relative = relative / child.name
            try:
                metadata = child.stat(follow_symlinks=False)
            except OSError as exc:
                raise VerificationError(
                    f"controlled path cannot be inspected: {child_relative}: {exc}") from exc
            if stat.S_ISLNK(metadata.st_mode):
                raise VerificationError(
                    f"controlled tree contains a symlink: {child_relative.as_posix()}")
            if stat.S_ISDIR(metadata.st_mode):
                if child.name in EXCLUDED_DIRECTORY_NAMES:
                    continue
                records.append((child_relative.as_posix(), "directory", ""))
                visit(Path(child.path), child_relative)
            elif stat.S_ISREG(metadata.st_mode):
                if child.name.endswith(".pyc"):
                    continue
                try:
                    digest = sha256(Path(child.path).read_bytes()).hexdigest()
                except OSError as exc:
                    raise VerificationError(
                        f"controlled file cannot be read: {child_relative}: {exc}") from exc
                records.append((child_relative.as_posix(), "file", digest))
            else:
                raise VerificationError(
                    f"controlled tree contains a nonregular path: "
                    f"{child_relative.as_posix()}")

    visit(root, Path())
    return tuple(records)


def repository_snapshot(root: Path = ROOT) -> tuple[tuple[str, str, str], ...]:
    return _walk_controlled_tree(root.resolve(strict=True))


def _require_unchanged(
    root: Path,
    before: tuple[tuple[str, str, str], ...],
    *,
    label: str,
) -> None:
    after = repository_snapshot(root)
    if after == before:
        return
    before_map = {path: (kind, digest) for path, kind, digest in before}
    after_map = {path: (kind, digest) for path, kind, digest in after}
    changed = sorted(
        path for path in before_map.keys() | after_map.keys()
        if before_map.get(path) != after_map.get(path)
    )
    require(False, f"{label} mutated controlled paths: {changed[:20]}")


@contextmanager
def staged_repository(source: Path = ROOT) -> Iterator[Path]:
    """Copy the closed repository tree into a disposable controlled stage."""
    source = source.resolve(strict=True)
    source_snapshot = repository_snapshot(source)
    with TemporaryDirectory(prefix="phase8-stage-") as directory:
        stage = (Path(directory) / "repository").resolve()
        stage.mkdir()
        for relative, kind, _ in source_snapshot:
            source_path = source / relative
            stage_path = stage / relative
            if kind == "directory":
                stage_path.mkdir()
            else:
                stage_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source_path, stage_path, follow_symlinks=False)
        require(repository_snapshot(stage) == source_snapshot,
                "staged repository does not match its closed source snapshot")
        try:
            yield stage
        finally:
            _require_unchanged(source, source_snapshot, label="staged verification")


def _child_environment(
    ignored_parent: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Return a closed environment; no caller or parent values are inherited."""
    del ignored_parent
    return {
        "HOME": "/nonexistent",
        "LANG": "C",
        "LC_ALL": "C",
        "PATH": os.defpath,
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONHASHSEED": "0",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1",
        "SOURCE_DATE_EPOCH": "0",
        "TZ": "UTC",
    }


def _isolated_python_command(
    optimized: bool,
    code: str,
    *arguments: str,
) -> list[str]:
    require(type(optimized) is bool, "optimized flag must be a strict boolean")
    require(type(code) is str and bool(code), "isolated Python code must be text")
    require(all(type(argument) is str for argument in arguments),
            "isolated Python arguments must be strict text")
    command = [sys.executable, "-I", "-S", "-B"]
    if optimized:
        command.append("-O")
    command.extend(("-c", code, *arguments))
    return command


def _proc_record(process_id: int) -> ProcessRecord | None:
    """Read identity/parent state without following a reused PID."""
    try:
        raw = (Path("/proc") / str(process_id) / "stat").read_text(
            encoding="utf-8")
    except (OSError, UnicodeError):
        return None
    closing_parenthesis = raw.rfind(")")
    if closing_parenthesis < 0:
        return None
    fields = raw[closing_parenthesis + 2:].split()
    if len(fields) <= 19:
        return None
    try:
        parent_pid = int(fields[1])
        start_time = int(fields[19])
    except ValueError:
        return None
    state = fields[0]
    if len(state) != 1:
        return None
    return ProcessRecord(
        ProcessIdentity(process_id, start_time), parent_pid, state)


def _proc_snapshot() -> dict[int, ProcessRecord]:
    try:
        entries = tuple(Path("/proc").iterdir())
    except OSError as exc:
        raise VerificationError(
            f"cannot scan Linux process table: {exc}") from exc
    snapshot: dict[int, ProcessRecord] = {}
    for entry in entries:
        if not entry.name.isascii() or not entry.name.isdecimal():
            continue
        process_id = int(entry.name)
        record = _proc_record(process_id)
        if record is not None:
            snapshot[process_id] = record
    return snapshot


def _descendants_in_snapshot(
    snapshot: dict[int, ProcessRecord],
    ancestors: set[ProcessIdentity] | frozenset[ProcessIdentity],
) -> set[ProcessIdentity]:
    descendants: set[ProcessIdentity] = set()
    frontier = set(ancestors)
    while frontier:
        next_frontier: set[ProcessIdentity] = set()
        for record in snapshot.values():
            if record.identity in descendants or record.identity in ancestors:
                continue
            parent = snapshot.get(record.parent_pid)
            if parent is not None and parent.identity in frontier:
                descendants.add(record.identity)
                next_frontier.add(record.identity)
        frontier = next_frontier
    return descendants


def _signal_identity(
    identity: ProcessIdentity,
    chosen_signal: signal.Signals,
) -> None:
    record = _proc_record(identity.pid)
    if record is None or record.identity != identity:
        return
    try:
        os.kill(identity.pid, chosen_signal)
    except ProcessLookupError:
        return
    except OSError as exc:
        raise VerificationError(
            f"cannot signal verifier descendant {identity.pid}: {exc}") from exc


def _enable_child_subreaper() -> None:
    """Adopt escaped descendants so this runner can reap them after group kill."""
    global _CHILD_SUBREAPER_ENABLED
    if _CHILD_SUBREAPER_ENABLED:
        return
    require(sys.platform.startswith("linux"),
            "bounded verifier requires Linux child-subreaper semantics")
    try:
        library = ctypes.CDLL(None, use_errno=True)
        result = library.prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0)
    except (AttributeError, OSError) as exc:
        raise VerificationError(f"cannot enable child subreaper: {exc}") from exc
    if result != 0:
        error_number = ctypes.get_errno()
        raise VerificationError(
            f"cannot enable child subreaper: errno {error_number}")
    _CHILD_SUBREAPER_ENABLED = True


def _signal_scope(
    scope: DescendantScope,
    chosen_signal: signal.Signals,
) -> tuple[ProcessRecord, ...]:
    snapshot = scope.observe()
    current = scope.current(snapshot)
    for record in current:
        _signal_identity(record.identity, chosen_signal)
    return current


def _reap_adopted_descendants(
    scope: DescendantScope,
    leader_pid: int,
) -> None:
    snapshot = scope.observe()
    for record in scope.current(snapshot):
        if record.identity.pid == leader_pid or record.parent_pid != scope.runner.pid:
            continue
        try:
            os.waitpid(record.identity.pid, os.WNOHANG)
        except ChildProcessError:
            # It may have been observed just before adoption or already reaped.
            continue
        except OSError as exc:
            raise VerificationError(
                f"cannot reap verifier descendant {record.identity.pid}: {exc}") from exc


def _terminate_process_tree(
    process: subprocess.Popen[bytes],
    scope: DescendantScope,
) -> None:
    """Terminate and reap only descendants born in this bounded invocation."""
    term_deadline = time.monotonic() + PROCESS_GRACE_SECONDS
    while time.monotonic() < term_deadline:
        _signal_scope(scope, signal.SIGTERM)
        process.poll()
        _reap_adopted_descendants(scope, process.pid)
        current = scope.current(scope.observe())
        if process.returncode is not None and not current:
            break
        time.sleep(0.01)

    cleanup_deadline = time.monotonic() + DESCENDANT_CLEANUP_SECONDS
    quiet_scans = 0
    while time.monotonic() < cleanup_deadline:
        _signal_scope(scope, signal.SIGKILL)
        process.poll()
        _reap_adopted_descendants(scope, process.pid)
        snapshot = scope.observe()
        current = scope.current(snapshot)
        if process.returncode is not None and not current:
            quiet_scans += 1
            if quiet_scans >= DESCENDANT_QUIESCENT_SCANS:
                break
        else:
            quiet_scans = 0
        time.sleep(0.01)
    else:
        remaining = [
            record.identity.pid for record in scope.current(scope.observe())
        ]
        raise VerificationError(
            f"bounded verifier retained descendants after cleanup: {remaining[:20]}")

    try:
        process.wait(timeout=PROCESS_GRACE_SECONDS)
    except subprocess.TimeoutExpired as exc:
        raise VerificationError("verifier leader was not killed and reaped") from exc
    _reap_adopted_descendants(scope, process.pid)
    require(not scope.current(scope.observe()),
            "bounded verifier left an adopted descendant after quiescence")


def run_bounded_process(
    command: object,
    *,
    cwd: Path,
    timeout: object,
    max_output_bytes: object = MAX_CAPTURE_BYTES,
) -> BoundedProcessResult:
    """Run one isolated process group with bounded streaming combined output."""
    require(type(command) is list and bool(command)
            and all(type(part) is str and bool(part) for part in command),
            "bounded command must be a nonempty strict string list")
    require(isinstance(cwd, Path) and cwd.is_absolute() and cwd.is_dir(),
            "bounded command cwd must be an absolute directory Path")
    require(type(timeout) in {int, float} and 0 < timeout <= MAX_ENTRY_TIMEOUT,
            "bounded command timeout is invalid")
    require(type(max_output_bytes) is int and 1 <= max_output_bytes <= MAX_CAPTURE_BYTES,
            "bounded command output limit is invalid")

    started = time.monotonic()
    output = bytearray()
    timed_out = False
    output_limit_exceeded = False
    process: subprocess.Popen[bytes] | None = None
    scope: DescendantScope | None = None
    selector: selectors.BaseSelector | None = None
    saved_returncode: int | None = None
    try:
        try:
            _enable_child_subreaper()
            scope = DescendantScope.capture()
            process = subprocess.Popen(
                command,
                cwd=cwd,
                env=_child_environment(),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                start_new_session=True,
                bufsize=0,
            )
            scope.bind_leader(process.pid)
        except OSError as exc:
            raise VerificationError(f"cannot start bounded verifier: {exc}") from exc
        require(process.stdout is not None, "bounded verifier has no output pipe")
        descriptor = process.stdout.fileno()
        os.set_blocking(descriptor, False)
        selector = selectors.DefaultSelector()
        selector.register(descriptor, selectors.EVENT_READ)
        deadline = started + float(timeout)
        pipe_open = True

        while pipe_open:
            scope.observe()
            now = time.monotonic()
            if now >= deadline:
                timed_out = True
                break
            events = selector.select(min(0.05, deadline - now))
            for key, _ in events:
                try:
                    chunk = os.read(key.fd, 65_536)
                except BlockingIOError:
                    continue
                if not chunk:
                    selector.unregister(key.fd)
                    pipe_open = False
                    break
                remaining = max_output_bytes - len(output)
                if len(chunk) > remaining:
                    output.extend(chunk[:remaining])
                    output_limit_exceeded = True
                    pipe_open = False
                    break
                output.extend(chunk)

            returncode = process.poll()
            if returncode is not None:
                saved_returncode = returncode
                # Begin scoped cleanup before a descendant can retain the pipe.
                _signal_scope(scope, signal.SIGTERM)
                drain_deadline = min(deadline, time.monotonic() + PROCESS_GRACE_SECONDS)
                while pipe_open and time.monotonic() < drain_deadline:
                    events = selector.select(0.02)
                    if not events:
                        continue
                    for key, _ in events:
                        try:
                            chunk = os.read(key.fd, 65_536)
                        except BlockingIOError:
                            continue
                        if not chunk:
                            selector.unregister(key.fd)
                            pipe_open = False
                            break
                        remaining = max_output_bytes - len(output)
                        if len(chunk) > remaining:
                            output.extend(chunk[:remaining])
                            output_limit_exceeded = True
                            pipe_open = False
                            break
                        output.extend(chunk)
                break
            if output_limit_exceeded:
                break
    finally:
        if selector is not None:
            selector.close()
        if process is not None:
            require(scope is not None,
                    "bounded verifier process lacks descendant accounting")
            _terminate_process_tree(process, scope)

    require(process is not None, "bounded verifier process was not created")
    returncode = saved_returncode
    if returncode is None:
        returncode = process.returncode
    require(type(returncode) is int, "bounded verifier has no return code")
    invalid_utf8 = False
    try:
        text = bytes(output).decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        invalid_utf8 = True
        text = bytes(output).decode("utf-8", errors="replace")
    return BoundedProcessResult(
        returncode,
        text,
        time.monotonic() - started,
        timed_out,
        output_limit_exceeded,
        invalid_utf8,
    )


def _script_command(root: Path, entry: Entry, optimized: bool) -> list[str]:
    bootstrap = (
        "import runpy,sys; root=sys.argv[1]; script=sys.argv[2]; "
        "sys.path.insert(0,root); sys.argv=[script]; "
        "runpy.run_path(script,run_name='__main__')"
    )
    return _isolated_python_command(
        optimized, bootstrap, str(root), str(root / entry.script))


def compile_repository(root: Path, optimized: bool) -> tuple[float, int]:
    require(type(optimized) is bool, "compile optimize flag must be a strict boolean")
    before = repository_snapshot(root)
    sources = tuple(
        root / relative for relative, kind, _ in before
        if kind == "file" and relative.endswith(".py")
    )
    require(bool(sources), "controlled repository contains no Python sources")
    started = time.monotonic()
    try:
        for path in sources:
            try:
                compile(
                    path.read_bytes(), path.relative_to(root).as_posix(), "exec",
                    dont_inherit=True, optimize=1 if optimized else 0,
                )
            except (OSError, SyntaxError, UnicodeError, ValueError) as exc:
                raise VerificationError(
                    f"cannot compile {path.relative_to(root)}: {exc}") from exc
    finally:
        _require_unchanged(root, before, label="compile preflight")
    return time.monotonic() - started, len(sources)


def import_silence_preflight(root: Path, optimized: bool) -> float:
    require(type(REUSABLE_MODULES) is tuple and bool(REUSABLE_MODULES)
            and len(REUSABLE_MODULES) == len(set(REUSABLE_MODULES))
            and all(type(module) is str and module.isidentifier()
                    for module in REUSABLE_MODULES),
            "reusable-module manifest is malformed")
    for module in REUSABLE_MODULES:
        _regular_nonsymlink_file(root / f"{module}.py", f"reusable module {module}")
    bootstrap = (
        "import importlib,sys; root=sys.argv[1]; names=sys.argv[2:]; "
        "sys.path.insert(0,root); [importlib.import_module(name) for name in names]"
    )
    before = repository_snapshot(root)
    try:
        result = run_bounded_process(
            _isolated_python_command(
                optimized, bootstrap, str(root), *REUSABLE_MODULES),
            cwd=root,
            timeout=60,
        )
    finally:
        _require_unchanged(root, before, label="import-silence preflight")
    require(not result.timed_out, "reusable-module import timed out")
    require(not result.output_limit_exceeded,
            "reusable-module import exceeded its output limit")
    require(not result.invalid_utf8, "reusable-module import emitted invalid UTF-8")
    require(result.returncode == 0,
            f"reusable-module imports failed ({result.returncode}):\n"
            f"{result.stdout[-4000:]}")
    require(result.stdout == "", "reusable-module imports emitted output")
    return result.elapsed


def _process_exists(process_id: int) -> bool:
    return (Path("/proc") / str(process_id)).exists()


def filesystem_adversarial_preflight(optimized: bool) -> float:
    """Exercise closed-tree, staging, exclusion, and unconditional postchecks."""
    require(type(optimized) is bool,
            "filesystem preflight optimize flag must be a strict boolean")
    started = time.monotonic()
    with TemporaryDirectory(prefix="phase8-filesystem-attacks-") as directory:
        attack_root = Path(directory).resolve()

        irregular_root = attack_root / "irregular"
        irregular_root.mkdir()
        real_script = irregular_root / "real.py"
        real_script.write_text("pass\n", encoding="utf-8")
        script_link = irregular_root / "linked.py"
        script_link.symlink_to(real_script)
        require_rejected(
            lambda: repository_snapshot(irregular_root),
            label="controlled tree containing a symlink",
        )
        require_rejected(
            lambda: _regular_nonsymlink_file(
                script_link, "symlinked gate/module fixture"),
            label="symlinked gate or reusable module",
        )
        script_link.unlink()
        (irregular_root / "gate-directory.py").mkdir()
        require_rejected(
            lambda: _regular_nonsymlink_file(
                irregular_root / "gate-directory.py", "directory gate fixture"),
            label="directory used as a gate or reusable module",
        )
        (irregular_root / "gate-directory.py").rmdir()
        os.mkfifo(irregular_root / "special.py")
        require_rejected(
            lambda: repository_snapshot(irregular_root),
            label="controlled tree containing a nonregular path",
        )

        invalid_root = attack_root / "invalid-utf8"
        invalid_root.mkdir()
        (invalid_root / "bad.py").write_bytes(
            b"# coding: utf-8\nvalue = '\xff'\n")
        require_rejected(
            lambda: compile_repository(invalid_root, optimized),
            label="Python source containing invalid UTF-8",
        )

        source_root = attack_root / "source"
        source_root.mkdir()
        (source_root / "clean.py").write_text("pass\n", encoding="utf-8")
        (source_root / ".git").mkdir()
        (source_root / ".git" / "ignored").write_text(
            "ignored\n", encoding="utf-8")
        (source_root / "__pycache__").mkdir()
        (source_root / "__pycache__" / "ignored.pyc").write_bytes(b"ignored")
        (source_root / "root-ignored.pyc").write_bytes(b"ignored")
        source_snapshot = repository_snapshot(source_root)
        require(source_snapshot == (("clean.py", "file", sha256(
            b"pass\n").hexdigest()),),
                "excluded VCS/cache/bytecode paths entered the controlled snapshot")
        with staged_repository(source_root) as stage:
            require((stage / "clean.py").is_file()
                    and not (stage / ".git").exists()
                    and not (stage / "__pycache__").exists()
                    and not (stage / "root-ignored.pyc").exists(),
                    "excluded paths entered the disposable stage")
            stage_before = repository_snapshot(stage)
            transient = run_bounded_process(
                _isolated_python_command(
                    optimized,
                    "from pathlib import Path; import sys; "
                    "p=Path(sys.argv[1])/'transient'; "
                    "p.write_text('attack',encoding='utf-8'); p.unlink()",
                    str(stage),
                ),
                cwd=stage,
                timeout=5,
                max_output_bytes=4096,
            )
            require(transient.returncode == 0 and not transient.timed_out
                    and repository_snapshot(stage) == stage_before,
                    "transient write attack escaped disposable staging")

        unconditional_root = attack_root / "unconditional-postcheck"
        unconditional_root.mkdir()
        (unconditional_root / "clean.py").write_text(
            "pass\n", encoding="utf-8")
        try:
            with staged_repository(unconditional_root):
                (unconditional_root / "persistent-attack").write_text(
                    "attack\n", encoding="utf-8")
                raise RuntimeError("simulated verifier error")
        except VerificationError as exc:
            require("staged verification mutated controlled paths" in str(exc),
                    "error-path staging postcheck raised the wrong rejection")
        except RuntimeError as exc:
            raise VerificationError(
                "staged source postcheck was skipped on an error outcome") from exc
        else:
            raise VerificationError(
                "error-path staging attack unexpectedly returned")

        error_root = attack_root / "error-postcheck"
        error_root.mkdir()
        (error_root / "attack.py").write_text(
            "from pathlib import Path\n"
            "import sys\n"
            "Path(__file__).with_name('persistent-attack').write_text('x')\n"
            "raise SystemExit(7)\n",
            encoding="utf-8",
        )
        error_entry = Entry(
            "attack.py", 5, ("TEST-CLAIM",), ("never emitted",))
        require_rejected(
            lambda: run_entry(error_entry, optimized, root=error_root),
            label="failing gate with a persistent filesystem mutation",
        )
    return time.monotonic() - started


def runner_adversarial_preflight(root: Path, optimized: bool) -> float:
    """Exercise sanitized flags, descendant escape, timeout, and output bounds."""
    started = time.monotonic()
    hostile = _child_environment({
        "PYTHONPATH": "/tmp/spoof",
        "PYTHONOPTIMIZE": "2",
        "HOME": "/tmp/spoof",
    })
    require("PYTHONPATH" not in hostile and "PYTHONOPTIMIZE" not in hostile
            and hostile["HOME"] == "/nonexistent",
            "closed child environment inherited a hostile parent value")
    flags = run_bounded_process(
        _isolated_python_command(
            optimized,
            "import json,os,sys; print(json.dumps({"
            "'isolated':sys.flags.isolated,'no_site':sys.flags.no_site,"
            "'optimize':sys.flags.optimize,'pythonoptimize':"
            "os.environ.get('PYTHONOPTIMIZE'),'pythonpath':"
            "os.environ.get('PYTHONPATH'),'home':os.environ.get('HOME')}))",
        ),
        cwd=root,
        timeout=5,
        max_output_bytes=4096,
    )
    require(flags.returncode == 0 and not flags.timed_out
            and not flags.output_limit_exceeded and not flags.invalid_utf8,
            "isolated flag probe failed")
    flag_data = json.loads(flags.stdout)
    require(flag_data == {
        "isolated": 1,
        "no_site": 1,
        "optimize": 1 if optimized else 0,
        "pythonoptimize": None,
        "pythonpath": None,
        "home": "/nonexistent",
    }, "isolated runner flags or sanitized environment changed")

    with TemporaryDirectory(prefix="phase8-import-spoof-") as directory:
        spoof_root = Path(directory).resolve()
        (spoof_root / "json.py").write_text(
            "raise RuntimeError('spoof json imported')\n", encoding="utf-8")
        (spoof_root / "sitecustomize.py").write_text(
            "print('SPOOF-SITECUSTOMIZE')\n", encoding="utf-8")
        spoof = run_bounded_process(
            _isolated_python_command(
                optimized, "import json; print(json.__file__)"),
            cwd=spoof_root,
            timeout=5,
            max_output_bytes=4096,
        )
        require(spoof.returncode == 0 and not spoof.timed_out
                and not spoof.output_limit_exceeded and not spoof.invalid_utf8
                and str(spoof_root) not in spoof.stdout
                and "SPOOF-SITECUSTOMIZE" not in spoof.stdout,
                "cwd/sitecustomize module spoof escaped isolated no-site startup")

    unrelated = subprocess.Popen(
        _isolated_python_command(
            optimized, "import time; time.sleep(60)"),
        cwd=root,
        env=_child_environment(),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    try:
        escape = run_bounded_process(
            _isolated_python_command(
                optimized,
                "import subprocess,sys; p=subprocess.Popen([sys.executable,'-I','-S',"
                "'-c','import time; time.sleep(60)'],stdout=subprocess.DEVNULL,"
                "stderr=subprocess.DEVNULL,start_new_session=True); "
                "print(p.pid,flush=True)",
            ),
            cwd=root,
            timeout=5,
            max_output_bytes=4096,
        )
        require(escape.returncode == 0 and not escape.timed_out
                and not escape.output_limit_exceeded and not escape.invalid_utf8,
                "successful-session-escape probe did not finish cleanly")
        escaped_pid = int(escape.stdout.strip())
        escape_deadline = time.monotonic() + PROCESS_GRACE_SECONDS
        while _process_exists(escaped_pid) and time.monotonic() < escape_deadline:
            time.sleep(0.01)
        require(not _process_exists(escaped_pid),
                "successful verifier left a new-session descendant unreaped")
        require(unrelated.poll() is None,
                "bounded cleanup signaled a pre-existing unrelated child")
    finally:
        if unrelated.poll() is None:
            unrelated.terminate()
            try:
                unrelated.wait(timeout=PROCESS_GRACE_SECONDS)
            except subprocess.TimeoutExpired:
                unrelated.kill()
                unrelated.wait(timeout=PROCESS_GRACE_SECONDS)

    error_escape = run_bounded_process(
        _isolated_python_command(
            optimized,
            "import subprocess,sys; p=subprocess.Popen([sys.executable,'-I','-S',"
            "'-c','import time; time.sleep(60)'],stdout=subprocess.DEVNULL,"
            "stderr=subprocess.DEVNULL,start_new_session=True); "
            "print(p.pid,flush=True); raise SystemExit(7)",
        ),
        cwd=root,
        timeout=5,
        max_output_bytes=4096,
    )
    require(error_escape.returncode == 7 and not error_escape.timed_out
            and not error_escape.output_limit_exceeded
            and not error_escape.invalid_utf8,
            "error-child-escape probe did not preserve the leader result")
    error_escaped_pid = int(error_escape.stdout.strip())
    escape_deadline = time.monotonic() + PROCESS_GRACE_SECONDS
    while (_process_exists(error_escaped_pid)
           and time.monotonic() < escape_deadline):
        time.sleep(0.01)
    require(not _process_exists(error_escaped_pid),
            "failing verifier left an unreaped descendant")

    timeout_result = run_bounded_process(
        _isolated_python_command(
            optimized,
            "import subprocess,sys,time; p=subprocess.Popen([sys.executable,'-I','-S',"
            "'-c','import time; time.sleep(60)'],stdout=subprocess.DEVNULL,"
            "stderr=subprocess.DEVNULL,start_new_session=True); "
            "print(p.pid,flush=True); time.sleep(60)"),
        cwd=root,
        timeout=0.2,
        max_output_bytes=4096,
    )
    require(timeout_result.timed_out,
            "new-session timeout attack was not terminated")
    timeout_escaped_pid = int(timeout_result.stdout.strip())
    escape_deadline = time.monotonic() + PROCESS_GRACE_SECONDS
    while (_process_exists(timeout_escaped_pid)
           and time.monotonic() < escape_deadline):
        time.sleep(0.01)
    require(not _process_exists(timeout_escaped_pid),
            "timed-out verifier left a new-session descendant unreaped")

    output_result = run_bounded_process(
        _isolated_python_command(
            optimized, "import os; os.write(1,b'x'*8192)"),
        cwd=root,
        timeout=5,
        max_output_bytes=1024,
    )
    require(output_result.output_limit_exceeded
            and len(output_result.stdout.encode("utf-8")) <= 1024,
            "output-volume attack escaped its byte cap")

    invalid_result = run_bounded_process(
        _isolated_python_command(optimized, "import os; os.write(1,b'\\xff')"),
        cwd=root,
        timeout=5,
        max_output_bytes=1024,
    )
    require(invalid_result.invalid_utf8,
            "invalid UTF-8 output attack was accepted")
    return time.monotonic() - started


def run_entry(
    entry: Entry,
    optimized: bool,
    *,
    root: Path = ROOT,
) -> tuple[float, str]:
    require(type(optimized) is bool, "entry optimize flag must be a strict boolean")
    root = root.resolve(strict=True)
    entry = _validate_runtime_entry(entry, root)
    before = repository_snapshot(root)
    try:
        result = run_bounded_process(
            _script_command(root, entry, optimized),
            cwd=root,
            timeout=entry.timeout,
        )
    finally:
        _require_unchanged(root, before, label=entry.script)
    require(not result.timed_out,
            f"TIMEOUT {entry.script} after {entry.timeout}s; inconclusive, not PASS")
    require(not result.output_limit_exceeded,
            f"{entry.script} exceeded {MAX_CAPTURE_BYTES} output bytes")
    require(not result.invalid_utf8,
            f"{entry.script} emitted invalid UTF-8")
    require(result.returncode == 0,
            f"{entry.script} failed ({result.returncode}):\n{result.stdout[-4000:]}")
    for marker in entry.expected_markers:
        require(marker in result.stdout,
                f"{entry.script} omitted required evidence marker {marker!r}")
    return result.elapsed, result.stdout


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--suite", choices=("fast", "full"), default="fast")
    parser.add_argument("--mode", choices=("normal", "optimized", "both"),
                        default="both")
    args = parser.parse_args()
    entries = entries_for_suite(args.suite)
    modes = (False, True) if args.mode == "both" else (args.mode == "optimized",)
    source_snapshot = repository_snapshot(ROOT)
    try:
        for optimized in modes:
            label = "optimized" if optimized else "normal"
            with staged_repository(ROOT) as stage:
                if args.suite == "full":
                    elapsed, source_count = compile_repository(stage, optimized)
                    print(f"PASS {label:9s} {'compile-all-python':32s} "
                          f"{elapsed:7.2f}s ({source_count} files)", flush=True)
                    elapsed = filesystem_adversarial_preflight(optimized)
                    print(f"PASS {label:9s} {'filesystem-attacks':32s} "
                          f"{elapsed:7.2f}s", flush=True)
                    elapsed = runner_adversarial_preflight(stage, optimized)
                    print(f"PASS {label:9s} {'isolated-runner-attacks':32s} "
                          f"{elapsed:7.2f}s", flush=True)
                    elapsed = import_silence_preflight(stage, optimized)
                    print(f"PASS {label:9s} {'import-silence-no-write':32s} "
                          f"{elapsed:7.2f}s", flush=True)
                for entry in entries:
                    elapsed, _ = run_entry(entry, optimized, root=stage)
                    print(f"PASS {label:9s} {entry.script:32s} "
                          f"{elapsed:7.2f}s", flush=True)
    finally:
        _require_unchanged(ROOT, source_snapshot, label="verification manifest")
    print(f"verification manifest: PASS ({args.suite}, {args.mode})")


if __name__ == "__main__":
    main()
