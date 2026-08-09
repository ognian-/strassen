#!/usr/bin/env python3
"""Filesystem-faithful disposable final-transition test for Plan-5 Phase 7.

The default run materializes the exact reviewed round-four transition in a
copy of the repository, exercises focused positive and hostile gates, and then
runs the complete verification manifest in both interpreter modes.  The
``--focused`` mode omits only that final full-manifest run.
"""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from typing import Callable

import p5_phase7_checks as phase7
from verification import VerificationError, require
import verify_all


ROOT = Path(__file__).resolve().parent
MUTABLE_TRANSITION_PATHS = frozenset({
    "reviews/reviews.json",
    "reviews/finding-domains.json",
    "implementation_status.json",
})


def _write_json(path: Path, value: object) -> None:
    raw = (json.dumps(
        value, ensure_ascii=True, allow_nan=False, indent=2,
    ) + "\n").encode("ascii")
    path.write_bytes(raw)


def _load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def _digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def materialize_exact_final_transition() -> None:
    """Write the exact future transition; intended only inside a copied tree."""

    report = phase7._repository_json(
        "evidence/p5-phase-7-integration.json")
    taxonomy = phase7.validate_live_phase7_successor()
    del taxonomy
    reviews = phase7._repository_json("reviews/reviews.json")
    findings = phase7._repository_json("reviews/finding-domains.json")
    status = phase7._repository_json("implementation_status.json")
    phase7_row = next(
        row for row in status["deliverables"]
        if row["id"] == "P5A-INTEGRATION")
    require(phase7_row["state"] == "in_progress",
            "final-stage materializer requires the frozen unsigned checkpoint")
    require(not any(review["id"] in phase7.FINAL_REVIEW_IDS
                    for review in reviews["reviews"]),
            "round-four reviews already exist before materialization")

    frozen_hashes = {
        path: _digest(ROOT / path)
        for path in phase7.FINAL_CHECKPOINT_PATHS
    }
    future_reviews, future_findings, future_status, final_evidence = \
        phase7._final_transition_fixture(report, reviews, findings, status)
    memo_bytes = [
        phase7._synthetic_final_memo(report, review_id)
        for review_id in phase7.FINAL_REVIEW_IDS
    ]
    for review_id, memo_path, raw in zip(
        phase7.FINAL_REVIEW_IDS, phase7.FINAL_REVIEW_MEMOS, memo_bytes,
    ):
        require(final_evidence["memo_attestations"][review_id]["sha256"] ==
                sha256(raw).hexdigest(),
                f"{review_id}: staged memo digest differs from its aggregate")
        (ROOT / memo_path).write_bytes(raw)
    _write_json(ROOT / "reviews/reviews.json", future_reviews)
    _write_json(ROOT / "reviews/finding-domains.json", future_findings)
    _write_json(ROOT / "implementation_status.json", future_status)
    _write_json(ROOT / phase7.FINAL_AGGREGATE_PATH,
                final_evidence["aggregate"])

    for path, digest in frozen_hashes.items():
        if path not in MUTABLE_TRANSITION_PATHS:
            require(_digest(ROOT / path) == digest,
                    f"materialization changed immutable candidate bytes: {path}")
    for path in MUTABLE_TRANSITION_PATHS:
        require(_digest(ROOT / path) != frozen_hashes[path],
                f"materialization retained stale mutable bytes: {path}")
    phase7.validate_live_phase7_successor()


def _isolated_script_command(
    root: Path, script: str, *, optimized: bool = False,
    arguments: tuple[str, ...] = (),
) -> list[str]:
    code = (
        "import runpy,sys;"
        "root,script,*args=sys.argv[1:];"
        "sys.path.insert(0,root);"
        "sys.argv=[script,*args];"
        "runpy.run_path(script,run_name='__main__')"
    )
    command = [sys.executable, "-I", "-S", "-B"]
    if optimized:
        command.append("-O")
    command.extend((
        "-c", code, str(root), str(root / script), *arguments,
    ))
    return command


def _run(
    root: Path, script: str, *, optimized: bool = False,
    arguments: tuple[str, ...] = (), timeout: int = 300,
) -> subprocess.CompletedProcess[str]:
    environment = verify_all._child_environment()
    return subprocess.run(
        _isolated_script_command(
            root, script, optimized=optimized, arguments=arguments),
        cwd=root, env=environment, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, encoding="utf-8",
        errors="strict", timeout=timeout, check=False,
    )


def _require_pass(result: subprocess.CompletedProcess[str], label: str,
                  marker: str) -> None:
    require(result.returncode == 0 and marker in result.stdout,
            f"{label} failed:\n{result.stdout[-4000:]}")


def _require_rejected(result: subprocess.CompletedProcess[str], label: str) -> None:
    require(result.returncode != 0,
            f"hostile completed-stage transition was accepted: {label}")


def _materialize_in_subprocess(stage: Path) -> None:
    result = _run(
        stage, "p5_phase7_final_stage.py",
        arguments=("--materialize-only",), timeout=120)
    _require_pass(
        result, "completed-stage materialization",
        "P5 PHASE 7 FINAL STAGE MATERIALIZED")


def _probe_live_successor(which: str) -> None:
    """Run one real successor entry point without unrelated phase fixtures."""

    if which == "p7":
        phase7.validate_live_phase7_successor()
    else:
        require(which == "p6", "unknown successor probe")
        import p5_phase6_checks as phase6

        taxonomy, taxonomy_sha256 = phase6.load_json_with_sha256(
            phase6.TAXONOMY_PATH)
        status = phase6.load_json(phase6.STATUS_PATH)
        phase7_row = next(
            row for row in status["deliverables"]
            if row["id"] == "P5A-INTEGRATION")
        report, report_sha256 = phase6.load_json_with_sha256(
            phase6.PHASE7_INTEGRATION_PATH)
        phase6._verify_taxonomy_successor_transition(
            taxonomy, phase7_row, report, report_sha256, taxonomy_sha256)
    print(f"P5 PHASE 7 {which.upper()} SUCCESSOR PROBE PASS")


def _focused_positive(stage: Path) -> None:
    for script, marker, timeout in (
        ("p5_phase6_checks.py", "P5 PHASE 6 CHECKS PASS", 300),
        ("p5_phase7_checks.py", "P5 PHASE 7 CHECKS PASS", 180),
    ):
        for optimized in (False, True):
            label = f"{script} {'optimized' if optimized else 'normal'}"
            _require_pass(
                _run(stage, script, optimized=optimized, timeout=timeout),
                label, marker)


def _mutate_missing(stage: Path) -> None:
    (stage / phase7.FINAL_REVIEW_MEMOS[1]).unlink()


def _mutate_reordered(stage: Path) -> None:
    reviews_path = stage / "reviews/reviews.json"
    reviews = _load_json(reviews_path)
    reviews["reviews"][-2:] = reversed(reviews["reviews"][-2:])
    _write_json(reviews_path, reviews)


def _mutate_forged(stage: Path) -> None:
    memo_path = stage / phase7.FINAL_REVIEW_MEMOS[0]
    lines = memo_path.read_text(encoding="ascii").splitlines()
    prefix = "P5-PHASE-7-FINAL-ATTESTATION-V2: "
    position = next(index for index, line in enumerate(lines)
                    if line.startswith(prefix))
    attestation = json.loads(lines[position][len(prefix):])
    attestation["checkpoint_bindings"][0]["sha256"] = "0" * 64
    lines[position] = prefix + json.dumps(
        attestation, sort_keys=True, separators=(",", ":"),
        ensure_ascii=True, allow_nan=False)
    memo_path.write_text("\n".join(lines) + "\n", encoding="ascii")
    aggregate_path = stage / phase7.FINAL_AGGREGATE_PATH
    aggregate = _load_json(aggregate_path)
    aggregate["records"][0]["review_memos"][0]["sha256"] = \
        _digest(memo_path)
    _write_json(aggregate_path, aggregate)


def _mutate_stale_live_hash(stage: Path) -> None:
    aggregate_path = stage / phase7.FINAL_AGGREGATE_PATH
    aggregate = _load_json(aggregate_path)
    checkpoint = next(
        item for item in aggregate["records"][0]["checkpoint_bindings"]
        if item["path"] == "reviews/reviews.json")
    checkpoint["sha256"] = _digest(stage / "reviews/reviews.json")
    _write_json(aggregate_path, aggregate)


def _insert_before_final(values: list[object], additions: list[object]) -> None:
    values[-2:-2] = additions


def _renumber_events(findings: dict) -> None:
    for sequence, event in enumerate(findings["events"]):
        event["sequence"] = sequence


def _extra_review_records() -> list[dict]:
    return [
        {
            "id": "P5A-P7-ENG-98", "phase": 7, "role": "engineering",
            "reviewer": "/root/phase7_exact_prefix_probe_open",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "reviewed_deliverables": ["P5A-INTEGRATION"],
            "findings": ["P5A7-ENG-098"], "closes": [],
        },
        {
            "id": "P5A-P7-ENG-99", "phase": 7, "role": "engineering",
            "reviewer": "/root/phase7_exact_prefix_probe_close",
            "outcome": "clear",
            "counts": {"blockers": 0, "majors": 0, "minors": 0},
            "reviewed_deliverables": ["P5A-INTEGRATION"],
            "findings": [], "closes": ["P5A7-ENG-098"],
        },
    ]


def _extra_finding_events() -> list[dict]:
    return [
        {
            "sequence": -1, "event": "opened", "phase": 7,
            "role": "engineering",
            "reviewed_deliverables": ["P5A-INTEGRATION"],
            "review_id": "P5A-P7-ENG-98",
            "finding_ids": ["P5A7-ENG-098"], "disposition": "open",
        },
        {
            "sequence": -1, "event": "closed", "phase": 7,
            "role": "engineering",
            "reviewed_deliverables": ["P5A-INTEGRATION"],
            "review_id": "P5A-P7-ENG-99",
            "finding_ids": ["P5A7-ENG-098"], "disposition": "closed",
        },
    ]


def _mutate_benign_historical_cycle(stage: Path) -> None:
    reviews_path = stage / "reviews/reviews.json"
    reviews = _load_json(reviews_path)
    _insert_before_final(reviews["reviews"], _extra_review_records())
    _write_json(reviews_path, reviews)
    findings_path = stage / "reviews/finding-domains.json"
    findings = _load_json(findings_path)
    _insert_before_final(findings["events"], _extra_finding_events())
    _renumber_events(findings)
    _write_json(findings_path, findings)
    status_path = stage / "implementation_status.json"
    status = _load_json(status_path)
    status["goal"] += " Exact-prefix probe."
    _write_json(status_path, status)


def _mutate_review_only(stage: Path) -> None:
    path = stage / "reviews/reviews.json"
    value = _load_json(path)
    _insert_before_final(value["reviews"], [_extra_review_records()[0]])
    _write_json(path, value)


def _mutate_finding_only(stage: Path) -> None:
    path = stage / "reviews/finding-domains.json"
    value = _load_json(path)
    _insert_before_final(value["events"], [_extra_finding_events()[0]])
    _renumber_events(value)
    _write_json(path, value)


def _mutate_status_only(stage: Path) -> None:
    path = stage / "implementation_status.json"
    value = _load_json(path)
    value["goal"] += " Changed but still nonempty."
    _write_json(path, value)


def _mutate_earlier_review(stage: Path) -> None:
    path = stage / "reviews/reviews.json"
    value = _load_json(path)
    value["reviews"][0]["reviewer"] += "-changed"
    _write_json(path, value)


def _mutate_earlier_event(stage: Path) -> None:
    path = stage / "reviews/finding-domains.json"
    value = _load_json(path)
    value["events"][0]["role"] = "engineering"
    _write_json(path, value)


def _mutate_earlier_status_row(stage: Path) -> None:
    path = stage / "implementation_status.json"
    value = _load_json(path)
    value["deliverables"][0]["required"] = False
    _write_json(path, value)


def _remove_frozen_review(stage: Path) -> None:
    path = stage / "reviews/reviews.json"
    value = _load_json(path)
    value["reviews"].pop(0)
    _write_json(path, value)


def _remove_frozen_event(stage: Path) -> None:
    path = stage / "reviews/finding-domains.json"
    value = _load_json(path)
    value["events"].pop(0)
    _renumber_events(value)
    _write_json(path, value)


def _remove_frozen_status_row(stage: Path) -> None:
    path = stage / "implementation_status.json"
    value = _load_json(path)
    value["deliverables"].pop(0)
    _write_json(path, value)


def _mutate_snapshot_bytes(stage: Path) -> None:
    path = stage / phase7.UNSIGNED_SNAPSHOT_PATH
    value = _load_json(path)
    encoded = value["entries"][0]["raw_base64"]
    value["entries"][0]["raw_base64"] = \
        ("A" if encoded[0] != "A" else "B") + encoded[1:]
    _write_json(path, value)


def _remove_unsigned_snapshot(stage: Path) -> None:
    (stage / phase7.UNSIGNED_SNAPSHOT_PATH).unlink()


def _hostile_filesystem_transitions(completed_stage: Path) -> None:
    attacks: tuple[tuple[str, Callable[[Path], None], bool], ...] = (
        ("missing round-four memo", _mutate_missing, False),
        ("reordered round-four reviews", _mutate_reordered, False),
        ("forged checkpoint attestation", _mutate_forged, False),
        ("stale live-hash checkpoint chase", _mutate_stale_live_hash, False),
        ("changed immutable snapshot bytes", _mutate_snapshot_bytes, True),
        ("missing immutable unsigned snapshot", _remove_unsigned_snapshot, True),
        ("benign extra historical review/finding cycle", _mutate_benign_historical_cycle, True),
        ("independent review-prefix insertion", _mutate_review_only, True),
        ("independent finding-prefix insertion", _mutate_finding_only, True),
        ("independent status-goal change", _mutate_status_only, True),
        ("changed earlier review row", _mutate_earlier_review, True),
        ("changed earlier finding event", _mutate_earlier_event, True),
        ("changed earlier status row", _mutate_earlier_status_row, True),
        ("unexpected review-prefix removal", _remove_frozen_review, True),
        ("unexpected finding-prefix removal", _remove_frozen_event, True),
        ("unexpected status-prefix removal", _remove_frozen_status_row, True),
    )
    with TemporaryDirectory(prefix="p5-phase7-final-attacks-") as directory:
        attack_root = Path(directory).resolve()
        for index, (label, mutation, require_phase6) in enumerate(attacks):
            stage = attack_root / str(index)
            shutil.copytree(completed_stage, stage)
            mutation(stage)
            probes = ["p7"]
            if require_phase6:
                probes.append("p6")
            for probe in probes:
                for optimized in (False, True):
                    mode = "optimized" if optimized else "normal"
                    _require_rejected(
                        _run(
                            stage, "p5_phase7_final_stage.py",
                            optimized=optimized,
                            arguments=("--successor-probe", probe),
                            timeout=180),
                        f"{label} ({probe} successor, {mode})")


def run_disposable_final_stage(*, run_full_manifest: bool) -> None:
    source_snapshot = verify_all.repository_snapshot(ROOT)
    with verify_all.staged_repository(ROOT) as stage:
        _materialize_in_subprocess(stage)
        completed_snapshot = verify_all.repository_snapshot(stage)
        _focused_positive(stage)
        require(verify_all.repository_snapshot(stage) == completed_snapshot,
                "focused completed-stage gates mutated the stage")
        _hostile_filesystem_transitions(stage)
        require(verify_all.repository_snapshot(stage) == completed_snapshot,
                "hostile transition copies mutated the accepted stage")
        if run_full_manifest:
            result = _run(
                stage, "verify_all.py",
                arguments=("--suite", "full", "--mode", "both"),
                timeout=1800)
            _require_pass(
                result, "completed-stage full manifest",
                "verification manifest: PASS (full, both)")
        require(verify_all.repository_snapshot(stage) == completed_snapshot,
                "completed-stage verification mutated final bytes")
    require(verify_all.repository_snapshot(ROOT) == source_snapshot,
            "disposable final-stage test mutated source repository bytes")


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--focused", action="store_true",
                      help="omit the full manifest after focused stage tests")
    mode.add_argument("--materialize-only", action="store_true",
                      help=argparse.SUPPRESS)
    mode.add_argument("--successor-probe", choices=("p6", "p7"),
                      help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.materialize_only:
        materialize_exact_final_transition()
        print("P5 PHASE 7 FINAL STAGE MATERIALIZED")
        return
    if args.successor_probe:
        _probe_live_successor(args.successor_probe)
        return
    run_disposable_final_stage(run_full_manifest=not args.focused)
    print("phase7 completed-stage exact-prefix and transition attacks [ok]")
    if not args.focused:
        print("phase7 completed-stage full manifest normal/-O [ok]")
    print("P5 PHASE 7 FINAL STAGE PASS")


if __name__ == "__main__":
    main()
