#!/usr/bin/env python3
"""Strict Plan-5 Phase-7 registration and integration verifier.

This gate verifies registration, not any newly executed mathematical claim.
It intentionally accepts the unsigned in-progress lifecycle and rejects a
completed Phase-7 row until the exact independent final-review contract is
present.
"""

from __future__ import annotations

import base64
import binascii
import json
import os
import re
import stat
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Callable
from unittest.mock import patch

from validate_claims import (
    validate_evidence_registry, validate_finding_domains,
    validate_review_registry, validate_status,
)
from verification import VerificationError, require, require_rejected


ROOT = Path(__file__).resolve().parent
MAX_JSON_BYTES = 8_000_000
MAX_UNSIGNED_SNAPSHOT_BYTES = 16_000_000
EXPECTED_EVIDENCE_SHA256 = (
    "61bc1f769fcdeac9407e58ec230080213e94f394c1f8105e25d8ddde76c06187"
)
EXPECTED_PLAN_SHA256 = (
    "9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1"
)
EXPECTED_NORMATIVE_ROWS_SHA256 = (
    "0958942bbc8944c74496c6a36ee73c0ca582fc0b4139dd9b9a2f3c38b1b4bf04"
)
HISTORICAL_PHASE6_NORMATIVE_ROWS_SHA256 = (
    "94c35af8e3d6775b8357342af8549b39f005995d28a99d4bac7fbe4281e0ab10"
)
EXPECTED_HISTORICAL_INVENTORY_SHA256 = (
    "ba7f32db983e9136ef62cec21192c84076afaa4e78b5e7f3deb2930bcf4a4ef0"
)
FORMULATIONS_PATH = "evidence/p5-phase-7-formulations.json"
UNSIGNED_SNAPSHOT_PATH = "evidence/p5-phase-7-unsigned-snapshot.json"
EXPECTED_UNSIGNED_SNAPSHOT_SHA256 = (
    "16c6266a220f134b34b44688a29038267ab3c72668d66d3fb5dd9c8bdf25c471"
)
EXPECTED_FORMULATIONS_SHA256 = (
    "26bc5e4e1e3fbdc7183c64454bbfb6a29b10af718445f049f8cb387f90e8fa43"
)
EXPECTED_FORMULATIONS_PAYLOAD_SHA256 = (
    "702126b468aca6db4bb0eded591e0864ab993a8b4d144552d8010f599b2d4ebd"
)
PRIOR_REVIEW_IDS = (
    "P5A-P7-MATH-1", "P5A-P7-ENG-1",
    "P5A-P7-MATH-2", "P5A-P7-ENG-2",
    "P5A-P7-MATH-3", "P5A-P7-ENG-3",
)
FINAL_REVIEW_IDS = ("P5A-P7-MATH-4", "P5A-P7-ENG-4")
FINAL_REVIEW_ROLES = {
    "P5A-P7-MATH-4": "mathematics_scope",
    "P5A-P7-ENG-4": "engineering",
}
FINAL_REVIEWERS = {
    "P5A-P7-MATH-4": "/root/phase7_math_review_round4",
    "P5A-P7-ENG-4": "/root/phase7_eng_review_round4",
}
FINAL_AGGREGATE_PATH = "evidence/p5-phase-7.json"
FINAL_REVIEW_MEMOS = (
    "reviews/p5-phase-7-math-4.md",
    "reviews/p5-phase-7-eng-4.md",
)
PRIOR_REVIEW_MEMOS = (
    "reviews/p5-phase-7-math-1.md",
    "reviews/p5-phase-7-eng-1.md",
    "reviews/p5-phase-7-math-2.md",
    "reviews/p5-phase-7-eng-2.md",
    "reviews/p5-phase-7-math-3.md",
    "reviews/p5-phase-7-eng-3.md",
)
REMEDIATION_FINDING_IDS = (
    "P5A7-MATH-001", "P5A7-MATH-002",
    "P5A7-ENG-001", "P5A7-ENG-002", "P5A7-ENG-003", "P5A7-ENG-004",
    "P5A7-MATH-003", "P5A7-MATH-004", "P5A7-MATH-005",
    "P5A7-MATH-006", "P5A7-ENG-005",
    "P5A7-MATH-007", "P5A7-ENG-006",
)
MATH_REMEDIATION_FINDING_IDS = tuple(
    finding_id for finding_id in REMEDIATION_FINDING_IDS
    if "-MATH-" in finding_id
)
ENGINEERING_REMEDIATION_FINDING_IDS = tuple(
    finding_id for finding_id in REMEDIATION_FINDING_IDS
    if "-ENG-" in finding_id
)
FINAL_CHECKPOINT_PATHS = (
    "plan-5.md", "registry_taxonomy.json",
    "evidence/p5-phase-7-integration.json", FORMULATIONS_PATH,
    "evidence/p5-phase-7-reviewed-sources.json", UNSIGNED_SNAPSHOT_PATH,
    "research-registry.md",
    "implementation_status.json", "p5_phase7_checks.py",
    "p5_phase7_final_stage.py",
    "p5_phase6_checks.py", "validate_claims.py", "verify_all.py",
    "reviews/reviews.json", "reviews/finding-domains.json",
)
REQUIRED_REGISTRATION_IDS = frozenset({
    "RR-P5-QUANTUM-FUNCTIONALS",
    "RR-P5-DVC-KL-STRATA",
    "RR-P5-MODULE-LIFTS/FORMULATION",
    "RR-P7-Z4-HULL/FORMULATION",
    "RR-P7-EXACT-LASSERRE-BOUND/FORMULATION",
})
INTEGRATION_LEDGER_ROWS = (
    "P5-SUPPORT-CAP2-EXACT-VALUE/U2-GF2-CHART",
    "RR-P0-CENSUS-VALID/U2-GF2-W7",
    "RR-P5-EXACT-WORD-DISTANCE-DSTAR/EXACT-MINIMUM",
    "RR-P5-FINITE-PRESENTATION-COHERENCE",
    "RR-P7-WEIGHT6-CERTIFIED-EXCLUSION/U2-GF2-CHART",
)
ROOT_KEYS = {
    "schema_version", "record_type", "fixture_only", "plan",
    "deliverable_id", "lifecycle", "unsigned_lifecycle_binding",
    "artifact_bindings", "taxonomy",
    "historical_threads", "registrations", "source_review_ledgers",
    "review_round_history",
    "future_final_review_contract", "terminal_source_bindings",
    "integration_coverage_ledgers", "nonclaims",
    "payload_sha256_without_self",
}
REGISTRATION_KEYS = {
    "row_id", "parent_rows", "dependencies", "source_files",
    "analysis_context", "universe_id", "branch_ids", "formulation",
    "completion_criterion", "nonclaims", "status",
    "structured_formulation",
}
RESOLUTION_KEYS = {
    "row_id", "resolution_kind", "target_ids", "review_ids",
}
SOURCE_LEDGER_KEYS = {
    "review_id", "record", "record_sha256", "finding_ids",
    "plan_id_normalization", "dispositions", "state",
}
BRANCH_KEYS = {
    "row_id", "universe_id", "branch_id", "disposition", "cap",
    "evidence", "unexplored",
}
STATUS_TERMINALS = {
    "THM", "THM-NEG", "EXP_INCONCLUSIVE", "ENG_COMPLETE",
    "REGISTERED", "DEFERRED",
}
EXPECTED_PHASE7_ARTIFACTS = [
    "p5_phase7_checks.py", "p5_phase7_final_stage.py",
    "p5_phase6_checks.py", "p5_phase5_checks.py",
    "p5_phase4_checks.py", "p5_phase3_checks.py", "p5_phase2_checks.py",
    "p5_phase1_checks.py", "p5_phase0_checks.py",
    "evidence/p5-phase-7-integration.json",
    FORMULATIONS_PATH,
    "evidence/p5-phase-7-reviewed-sources.json",
    UNSIGNED_SNAPSHOT_PATH,
    "plan-5.md", "claims_registry.json", "registry_taxonomy.json",
    "research-registry.md", "historical_threads.json",
    "implementation_status.json", "validate_claims.py", "verify_all.py",
    "reviews/reviews.json", "reviews/finding-domains.json",
    *PRIOR_REVIEW_MEMOS,
]
REVIEWED_SOURCE_BINDING_PATH = \
    "evidence/p5-phase-7-reviewed-sources.json"
REVIEWED_SOURCE_PATHS = (
    *(f"p5_phase{phase}_checks.py" for phase in range(7)),
    "p5_phase7_final_stage.py", "validate_claims.py", "verify_all.py",
)
UNSIGNED_SNAPSHOT_ENTRY_PATHS = (
    "reviews/reviews.json",
    "reviews/finding-domains.json",
    "implementation_status.json",
)


def _text(value: object, label: str) -> str:
    require(type(value) is str and value == value.strip() and bool(value),
            f"{label} must be nonempty stripped text")
    return value


def _strings(value: object, label: str, *, nonempty: bool = False) -> list[str]:
    require(type(value) is list and (not nonempty or bool(value)),
            f"{label} must be a{' nonempty' if nonempty else ''} list")
    require(all(type(item) is str and item == item.strip() and bool(item)
                for item in value), f"{label} has an invalid string")
    require(len(value) == len(set(value)), f"{label} has duplicates")
    return value


def _canonical_sha(value: object) -> str:
    raw = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
        allow_nan=False,
    ).encode("ascii")
    return sha256(raw).hexdigest()


def _file_snapshot(metadata: os.stat_result) -> tuple[int, ...]:
    return (
        metadata.st_dev, metadata.st_ino, metadata.st_mode,
        metadata.st_nlink, metadata.st_size,
        metadata.st_mtime_ns, metadata.st_ctime_ns,
    )


def _safe_bytes(path: Path, label: str, cap: int = MAX_JSON_BYTES) -> bytes:
    require(type(path) is type(ROOT) and type(label) is str and bool(label)
            and type(cap) is int and cap >= 1,
            "safe-reader inputs are malformed")
    try:
        before = path.lstat()
    except (OSError, TypeError, ValueError, AttributeError) as exc:
        raise VerificationError(f"{label} cannot be inspected: {exc}") from exc
    require(stat.S_ISREG(before.st_mode) and not stat.S_ISLNK(before.st_mode),
            f"{label} must be a regular non-symlink file")
    require(type(before.st_size) is int and 0 <= before.st_size <= cap,
            f"{label} exceeds its byte cap")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0)
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    descriptor: int | None = None
    try:
        opened_descriptor = os.open(path, flags)
        require(type(opened_descriptor) is int and opened_descriptor >= 0,
                f"{label} open returned a malformed descriptor")
        descriptor = opened_descriptor
        opened_before = os.fstat(descriptor)
        require(stat.S_ISREG(opened_before.st_mode)
                and _file_snapshot(opened_before) == _file_snapshot(before)
                and opened_before.st_size <= cap,
                f"{label} changed during no-follow open")

        pieces: list[bytes] = []
        remaining = opened_before.st_size
        while remaining > 0:
            requested = min(65_536, remaining)
            piece = os.read(descriptor, requested)
            require(type(piece) is bytes and 0 < len(piece) <= requested,
                    f"{label} exact read was truncated or malformed")
            pieces.append(piece)
            remaining -= len(piece)
        eof = os.read(descriptor, 1)
        require(type(eof) is bytes and eof == b"",
                f"{label} exact read found bytes past declared size")

        opened_after = os.fstat(descriptor)
        path_after = path.lstat()
        require(stat.S_ISREG(opened_after.st_mode)
                and stat.S_ISREG(path_after.st_mode)
                and not stat.S_ISLNK(path_after.st_mode)
                and _file_snapshot(opened_before) ==
                    _file_snapshot(opened_after)
                and _file_snapshot(opened_after) ==
                    _file_snapshot(path_after),
                f"{label} descriptor or pathname changed during exact read")
        raw = b"".join(pieces)
        require(len(raw) == opened_before.st_size,
                f"{label} exact byte count changed")
    except VerificationError:
        raise
    except (OSError, TypeError, ValueError, AttributeError, OverflowError) as exc:
        raise VerificationError(f"{label} cannot be safely read: {exc}") from exc
    finally:
        if descriptor is not None:
            active_error = sys.exc_info()[1]
            try:
                os.close(descriptor)
            except (OSError, TypeError, ValueError) as close_error:
                # Do not replace an active inspection/read failure.  On an
                # otherwise successful path, descriptor-close failure is
                # itself fatal and is raised below.
                if active_error is None:
                    raise VerificationError(
                        f"{label} descriptor close failed: {close_error}"
                    ) from close_error
    return raw


def _strict_json_bytes(raw: bytes, label: str) -> object:
    def pairs(items: list[tuple[str, object]]) -> dict:
        out: dict[str, object] = {}
        for key, value in items:
            require(type(key) is str and key not in out,
                    f"{label} has a duplicate or non-string key")
            out[key] = value
        return out

    def integer(token: str) -> int:
        require(len(token.lstrip("-")) <= 24,
                f"{label} has an oversized integer")
        return int(token)

    def reject_float(token: str) -> object:
        raise VerificationError(f"{label} contains a floating scalar")

    try:
        return json.loads(
            raw.decode("utf-8"), object_pairs_hook=pairs,
            parse_int=integer, parse_float=reject_float,
            parse_constant=reject_float,
        )
    except VerificationError:
        raise
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise VerificationError(f"{label} is not strict JSON: {exc}") from exc


def _repository_json(relative: str) -> object:
    require(type(relative) is str and relative == str(Path(relative))
            and not Path(relative).is_absolute() and ".." not in Path(relative).parts,
            "repository JSON path is not normalized")
    return _strict_json_bytes(_safe_bytes(ROOT / relative, relative), relative)


def _unsigned_snapshot_report_pins(report: object) -> dict[str, str]:
    require(type(report) is dict
            and type(report.get("artifact_bindings")) is list
            and type(report.get("unsigned_lifecycle_binding")) is dict,
            "unsigned snapshot lacks a well-formed report binding")
    bindings: dict[str, str] = {}
    for item in report["artifact_bindings"]:
        require(type(item) is dict and set(item) == {"path", "sha256"}
                and type(item["path"]) is str
                and type(item["sha256"]) is str,
                "unsigned snapshot report binding is malformed")
        require(item["path"] not in bindings,
                "unsigned snapshot report binding is duplicated")
        bindings[item["path"]] = item["sha256"]
    lifecycle = report["unsigned_lifecycle_binding"]
    require(set(lifecycle) == {"path", "sha256"}
            and lifecycle["path"] == "implementation_status.json"
            and type(lifecycle["sha256"]) is str,
            "unsigned snapshot lifecycle binding is malformed")
    require(all(path in bindings for path in UNSIGNED_SNAPSHOT_ENTRY_PATHS[:2]),
            "unsigned snapshot mutable registry pins are missing")
    return {
        "reviews/reviews.json": bindings["reviews/reviews.json"],
        "reviews/finding-domains.json":
            bindings["reviews/finding-domains.json"],
        "implementation_status.json": lifecycle["sha256"],
    }


def _decode_unsigned_snapshot(report: object, snapshot: object) -> dict[str, object]:
    """Strictly decode and bind the three frozen unsigned JSON byte streams."""

    require(type(snapshot) is dict and set(snapshot) == {
        "schema_version", "record_type", "entries",
        "payload_sha256_without_self",
    } and type(snapshot["schema_version"]) is int
        and snapshot["schema_version"] == 1
        and snapshot["record_type"] ==
            "P5-PHASE-7-UNSIGNED-SNAPSHOT-V1",
            "unsigned snapshot identity or schema changed")
    payload = dict(snapshot)
    supplied_self_hash = payload.pop("payload_sha256_without_self")
    require(type(supplied_self_hash) is str
            and re.fullmatch(r"[0-9a-f]{64}", supplied_self_hash) is not None
            and supplied_self_hash == _canonical_sha(payload),
            "unsigned snapshot self-hash is invalid")
    entries = snapshot["entries"]
    require(type(entries) is list
            and [entry.get("path") if type(entry) is dict else None
                 for entry in entries] == list(UNSIGNED_SNAPSHOT_ENTRY_PATHS),
            "unsigned snapshot entries are missing, duplicated, or reordered")
    report_pins = _unsigned_snapshot_report_pins(report)
    decoded: dict[str, object] = {}
    for entry in entries:
        path = entry["path"]
        require(set(entry) == {
            "path", "size", "raw_sha256", "canonical_sha256", "raw_base64",
        } and type(entry["size"]) is int
            and 0 < entry["size"] <= MAX_JSON_BYTES
            and type(entry["raw_sha256"]) is str
            and re.fullmatch(r"[0-9a-f]{64}", entry["raw_sha256"]) is not None
            and type(entry["canonical_sha256"]) is str
            and re.fullmatch(
                r"[0-9a-f]{64}", entry["canonical_sha256"]) is not None
            and type(entry["raw_base64"]) is str
            and bool(entry["raw_base64"])
            and len(entry["raw_base64"]) <=
                4 * ((MAX_JSON_BYTES + 2) // 3),
                f"{path}: unsigned snapshot entry is malformed or oversized")
        try:
            raw = base64.b64decode(entry["raw_base64"], validate=True)
        except (binascii.Error, ValueError) as exc:
            raise VerificationError(
                f"{path}: unsigned snapshot base64 is invalid: {exc}") from exc
        require(base64.b64encode(raw).decode("ascii") == entry["raw_base64"],
                f"{path}: unsigned snapshot base64 is not canonical")
        require(len(raw) == entry["size"]
                and sha256(raw).hexdigest() == entry["raw_sha256"]
                and entry["raw_sha256"] == report_pins[path],
                f"{path}: unsigned snapshot raw bytes do not match the candidate pin")
        parsed = _strict_json_bytes(raw, f"{path} unsigned snapshot payload")
        require(type(parsed) is dict
                and _canonical_sha(parsed) == entry["canonical_sha256"],
                f"{path}: unsigned snapshot canonical object digest changed")
        decoded[path] = parsed
    return decoded


def _load_unsigned_snapshot(report: object) -> dict[str, object]:
    raw = _safe_bytes(
        ROOT / UNSIGNED_SNAPSHOT_PATH, UNSIGNED_SNAPSHOT_PATH,
        MAX_UNSIGNED_SNAPSHOT_BYTES)
    require(re.fullmatch(
        r"[0-9a-f]{64}", EXPECTED_UNSIGNED_SNAPSHOT_SHA256) is not None
        and sha256(raw).hexdigest() == EXPECTED_UNSIGNED_SNAPSHOT_SHA256,
            "unsigned snapshot bytes differ from their immutable source pin")
    return _decode_unsigned_snapshot(
        report, _strict_json_bytes(raw, UNSIGNED_SNAPSHOT_PATH))


def _validate_exact_unsigned_projection(
    report: object, reviews: object, findings: object, status: object,
) -> None:
    frozen = _load_unsigned_snapshot(report)
    require(reviews == frozen["reviews/reviews.json"],
            "reconstructed review registry differs from frozen unsigned bytes")
    require(findings == frozen["reviews/finding-domains.json"],
            "reconstructed finding registry differs from frozen unsigned bytes")
    require(status == frozen["implementation_status.json"],
            "reconstructed status registry differs from frozen unsigned bytes")


def _sha_path(relative: str) -> str:
    return sha256(_safe_bytes(ROOT / relative, relative, 40_000_000)).hexdigest()


def _validate_artifact_bindings(report: dict, *, frozen_checkpoint: bool) -> None:
    bindings = report["artifact_bindings"]
    require(type(bindings) is list and len(bindings) == 16,
            "Phase-7 artifact binding domain changed")
    expected_paths = [
        "plan-5.md", "claims_registry.json", "registry_taxonomy.json",
        "research-registry.md", "historical_threads.json",
        "reviews/reviews.json", "reviews/finding-domains.json",
        FORMULATIONS_PATH, *PRIOR_REVIEW_MEMOS,
        UNSIGNED_SNAPSHOT_PATH,
        REVIEWED_SOURCE_BINDING_PATH,
    ]
    require([item.get("path") for item in bindings] == expected_paths,
            "Phase-7 artifact bindings are missing or reordered")
    for item in bindings:
        require(type(item) is dict and set(item) == {"path", "sha256"},
                "artifact binding has missing or extra fields")
        digest = _text(item["sha256"], f"{item['path']}.sha256")
        mutable_checkpoint = item["path"] in {
            "reviews/reviews.json", "reviews/finding-domains.json",
        }
        require(re.fullmatch(r"[0-9a-f]{64}", digest) is not None
                and (frozen_checkpoint and mutable_checkpoint
                     or digest == _sha_path(item["path"])),
                f"{item['path']}: artifact hash mismatch")
    require(bindings[0]["sha256"] == EXPECTED_PLAN_SHA256,
            "reviewed Plan-5 bytes changed during Phase 7")
    formulation_binding = next(
        item for item in bindings if item["path"] == FORMULATIONS_PATH)
    require(formulation_binding["sha256"] == EXPECTED_FORMULATIONS_SHA256,
            "integration report binds the wrong formulation artifact")
    snapshot_binding = next(
        item for item in bindings if item["path"] == UNSIGNED_SNAPSHOT_PATH)
    require(snapshot_binding["sha256"] == EXPECTED_UNSIGNED_SNAPSHOT_SHA256,
            "integration report binds the wrong unsigned snapshot artifact")
    _validate_reviewed_source_bindings(
        _repository_json(REVIEWED_SOURCE_BINDING_PATH))


def _validate_reviewed_source_bindings(manifest: object) -> None:
    require(type(manifest) is dict and set(manifest) == {
        "schema_version", "record_type", "sources",
    } and type(manifest["schema_version"]) is int
        and manifest["schema_version"] == 1
        and manifest["record_type"] ==
            "P5-PHASE-7-REVIEWED-SOURCE-BINDINGS-V1",
            "reviewed-source binding manifest identity changed")
    sources = manifest["sources"]
    require(type(sources) is list
            and [item.get("path") if type(item) is dict else None
                 for item in sources] == list(REVIEWED_SOURCE_PATHS),
            "reviewed-source binding domain is missing or reordered")
    for item in sources:
        require(type(item) is dict and set(item) == {"path", "sha256"}
                and re.fullmatch(r"[0-9a-f]{64}", item["sha256"] or "")
                    is not None
                and item["sha256"] == _sha_path(item["path"]),
                f"{item.get('path')}: reviewed source hash changed")


def _validate_terminal_sources(report: dict) -> None:
    sources = report["terminal_source_bindings"]
    require(type(sources) is list and len(sources) == 10,
            "terminal-source binding domain changed")
    paths = [item.get("path") for item in sources]
    require(len(paths) == len(set(paths)), "terminal sources are duplicated")
    require(paths == [
        "evidence/p5-phase-1-symmetry.json",
        "evidence/p5-phase-3-transition-presentation.json",
        "evidence/p5-phase-3-relation-bridges.json",
        "evidence/p5-phase-4-syndrome-census.json", "census_coverage.json",
        "evidence/p5-phase-5-diagram-matroid.json", "diagram_coverage.json",
        "matroid_coverage.json",
        "evidence/p5-phase-6-classification-assemblies.json",
        "classification_coverage.json",
    ], "terminal-source order or domain changed")
    for item in sources:
        require(type(item) is dict and set(item) == {"path", "sha256"}
                and item["sha256"] == _sha_path(item["path"]),
                f"{item.get('path')}: terminal source is not hash-bound")


def _validate_taxonomy(report: dict, taxonomy: dict, reviews: dict) -> None:
    require(type(taxonomy) is dict and type(taxonomy.get("normative_rows")) is list,
            "taxonomy lacks normative rows")
    require(taxonomy.get("registration_formulations") == {
        "path": FORMULATIONS_PATH,
        "sha256": EXPECTED_FORMULATIONS_SHA256,
        "record_type": "P5-PHASE-7-EXACT-FORMULATIONS-V2",
        "row_count": 16,
    }, "taxonomy does not bind the exact structured formulations")
    rows = taxonomy["normative_rows"]
    require(len(rows) == 114 and taxonomy.get("normative_rows_sha256") ==
            EXPECTED_NORMATIVE_ROWS_SHA256
            and _canonical_sha(rows) == EXPECTED_NORMATIVE_ROWS_SHA256,
            "final normative taxonomy hash or row count changed")
    row_index = {row.get("id"): row for row in rows}
    require(len(row_index) == len(rows) and None not in row_index,
            "taxonomy row IDs are duplicate or missing")

    partition: dict[str, list[str]] = {}
    for row in rows:
        status = row.get("status")
        role = row.get("role")
        require(type(status) is str and type(role) is str,
                f"{row.get('id')}: status/role type is invalid")
        partition.setdefault(status, []).append(row["id"])
        if role == "maximal_parent":
            require(status == "OPEN" and row.get("phase") is None,
                    f"{row['id']}: maximal endpoint was promoted or phase-assigned")
        else:
            require(status in STATUS_TERMINALS and status != "OPEN",
                    f"{row['id']}: non-maximal row has no legal terminal")
        if role == "attempt":
            require(status in {"THM", "THM-NEG", "EXP_INCONCLUSIVE"},
                    f"{row['id']}: attempt has an illegal terminal")
        if role == "registration":
            require(status == "REGISTERED"
                    and row.get("allowed_terminal_states") == ["REGISTERED"],
                    f"{row['id']}: formulation registration is not exact")
    tax_report = report["taxonomy"]
    require(type(tax_report) is dict and set(tax_report) == {
        "historical_phase6_normative_rows_sha256", "normative_rows_sha256",
        "transition", "row_count", "status_partition",
        "open_parent_resolutions",
    }, "integration taxonomy record has missing or extra fields")
    require(tax_report["historical_phase6_normative_rows_sha256"] ==
            HISTORICAL_PHASE6_NORMATIVE_ROWS_SHA256
            and tax_report["normative_rows_sha256"] ==
            EXPECTED_NORMATIVE_ROWS_SHA256
            and tax_report["transition"] ==
                "reviewed_phase6_to_unsigned_phase7_reconciliation"
            and tax_report["row_count"] == 114
            and tax_report["status_partition"] == partition,
            "integration taxonomy provenance/partition changed")

    review_index = {review.get("id"): review for review in reviews["reviews"]}
    expected_resolutions = []
    for row in rows:
        if row["role"] != "maximal_parent":
            continue
        targets = [child["id"] for child in rows
                   if row["id"] in child["parent_rows"]
                   and child["status"] != "OPEN"]
        deferral = row["deferral"]
        if deferral is None:
            require(targets, f"{row['id']}: OPEN parent has no terminal assignment")
            kind = "terminal_or_registered_children"
            review_ids: list[str] = []
        else:
            review_ids = deferral["reviewer_ids"]
            require(len(review_ids) == 2,
                    f"{row['id']}: signed deferral lost its two reviews")
            bound = [review_index.get(review_id) for review_id in review_ids]
            require(all(type(review) is dict and review["outcome"] == "clear"
                        and review["phase"] == 0
                        and review["reviewed_deliverables"] == ["P5A-REGISTRY"]
                        for review in bound),
                    f"{row['id']}: deferral review does not resolve")
            require(len({review["reviewer"] for review in bound}) == 2
                    and {review["role"] for review in bound} ==
                        {"mathematics_scope", "engineering"},
                    f"{row['id']}: deferral reviews are not independent scope/engineering")
            kind = ("signed_deferral_with_registered_child" if targets
                    else "signed_deferral")
        expected_resolutions.append({
            "row_id": row["id"], "resolution_kind": kind,
            "target_ids": targets, "review_ids": review_ids,
        })
    resolutions = tax_report["open_parent_resolutions"]
    require(type(resolutions) is list
            and all(type(item) is dict and set(item) == RESOLUTION_KEYS
                    for item in resolutions)
            and resolutions == expected_resolutions,
            "OPEN-parent resolution ledger is incomplete or reordered")


def _branch_field_index(branch: dict) -> dict[str, dict]:
    return {field["name"]: field
            for field in branch["input_schema"]["fields"]}


def _validate_round3_math_semantics(
    record_index: dict[str, dict], contexts: dict[str, dict],
) -> None:
    """Pin round-three repairs and the round-four module-lift correction."""

    quantum = record_index["RR-P5-QUANTUM-FUNCTIONALS"]["branches"][0]
    qfields = _branch_field_index(quantum)
    require(quantum["input_schema"]["required"] == [
        "tensor_binding", "functional_convention", "orbit_normalization",
        "theta", "entropy_convention", "admissible_domain",
        "functional_equations",
        "finite_degree_kronecker_projector_approximation", "result_kind",
        "functional_certificate",
    ], "quantum-functional input domain is incomplete or reordered")
    require(qfields["functional_convention"]["constraints"][0] ==
            "constant CVZ_order3_singleton_weight_upper_quantum_functional"
            and "E^theta(t)=E_theta(t)" in
                qfields["functional_convention"]["constraints"][2]
            and qfields["entropy_convention"]["constraints"] == [
                "constant H_2(r)=-sum_{j=1}^2 r_j*log_2(r_j)",
                "constant 0*log_2(0)=0 and every logarithm has base 2",
            ], "quantum convention or base-2 entropy definition changed")
    require(qfields["admissible_domain"]["math_type"] ==
            "ExhaustiveEntanglementMomentPolytope[Q;3x2]"
            and "prove equality with the entire projective orbit-closure "
                "moment polytope" in
                qfields["admissible_domain"]["constraints"][2]
            and qfields["functional_equations"]["constraints"] == [
                "E_theta(t)=sup_{g in GL(2,C)^3} sum_{i=1}^3 "
                "theta_i*H_2(r_i(psi_g))",
                "E^theta(t)=E_theta(t)=max_{(r_1,r_2,r_3) in Delta(t)} "
                "sum_{i=1}^3 theta_i*H_2(r_i) for singleton-supported theta",
                "F^theta(t)=F_theta(t)=2^(E_theta(t)) and the common "
                "functional value of every nonzero rank-one tensor equals 1",
            ], "quantum admissible domain or variational equality changed")
    finite_constraints = qfields[
        "finite_degree_kronecker_projector_approximation"]["constraints"]
    require(any("E_theta,d^proj(t)=max" in item
                for item in finite_constraints)
            and any("finite_degree_only" in item
                    and "may be asserted" in item
                    for item in finite_constraints)
            and qfields["result_kind"]["constraints"] == [
                "exact_functional_value or rigorous_upper_bound"],
            "finite-degree approximation was conflated with the functional")
    certificate_text = " ".join(
        qfields["functional_certificate"]["constraints"])
    require(qfields["functional_certificate"]["math_type"] ==
            "SymbolicEntropyVariationalCertificate"
            and "exact global maximality certificate" in certificate_text
            and "proving sum_i theta_i*H_2(r_i)<=b for every r in Delta(t)"
                in certificate_text
            and "rather than a generic minimal polynomial or algebraicity "
                "claim" in certificate_text,
            "quantum output certificate is undefined or assumes algebraicity")
    qinvariants = {item["id"]: item for item in quantum["invariants"]}
    require(qinvariants["QF-003"]["operands"] == [
                "sup over every normalized GL orbit point",
                "max over admissible_domain of sum_i theta_i*H_2(r_i)",
            ] and qinvariants["QF-004"]["operands"] == [
                "functional_equations",
                "E_theta(t)=max_{r in Delta(t)} sum_i theta_i*H_2(r_i) "
                "and F_theta(t)=2^(E_theta(t))",
            ] and qinvariants["QF-006"]["operands"][0] ==
                "functional_certificate"
            and [test["id"] for test in quantum["completion_tests"]] == [
                "QF-DOMAIN-COMPLETE", "QF-FINITE-DEGREE-COMPLETE",
                "QF-VARIATIONAL-COMPLETE", "QF-DEFINITION-MUTATION-REJECT",
            ], "quantum functional invariants or completion grammar changed")

    module_record = record_index["RR-P5-MODULE-LIFTS/FORMULATION"]
    require(module_record["source_ids"] == [
        "S-PLAN5", "S-P1-SYMMETRY", "S-SYMMETRY-CODE",
        "S-SYZYGY-DATA", "S-GADGET", "S-GROUP",
    ] and module_record["nonclaims"] == [
        "No rational representation or integral stable lattice is "
        "constructed by this schema.",
        "GF(2) orbit and fixed-space data do not imply either lift.",
        "The separate 23-dimensional GF(2) Brent-Jacobian tangent kernel "
        "and the later order-36 presentation-stabilizer H action are outside "
        "this five-module G16 row; no tangent-module or tangent-inclusion "
        "lift is registered here.",
        "The maximal module-lift parent remains OPEN.",
    ], "module-lift source domain or tangent/H nonclaim changed")
    expected_module_contexts = {
        "CTX-MODULE-UNION": {
            "base_ring": "Q equipped with Z_(2) models, or the separate Z "
                         "integral-lattice branch",
            "characteristic": 0,
            "rank_kind": "lifts of the exact Phase-1 five-module G16 GF(2) "
                         "chain",
            "matrix_format": "G16 actions on tensor:64, gadget:1000, "
                             "syzygy:936, atom:34500, and relator:33564",
            "coefficient_locus": "odd-denominator Z_(2) matrices in specified "
                                 "stable bases for the rational branch; "
                                 "primitive Z lattices for the integral branch",
            "support_locus": "the exact G16 tensor, gadget, syzygy, atom, and "
                             "relator source modules",
            "term_locus": "all 16 acting elements on each of five G16 "
                          "modules, all five lattice bases, and exactly "
                          "evaluation, atom-boundary, and relator-inclusion",
            "equivalence_group": "the exact order-16 group G16 from Phase 1",
            "relation_kind": "disjoint 2-integral rational-representation "
                             "and integral-lattice lift schemas for the "
                             "five-module G16 chain",
        },
        "CTX-MODULE-Q": {
            "base_ring": "Q with a specified G16-stable Z_(2) lattice on "
                         "each of five modules",
            "characteristic": 0,
            "rank_kind": "2-integral rational lift of the exact Phase-1 "
                         "five-module G16 chain",
            "matrix_format": "odd-denominator Z_(2) action matrices on "
                             "dimensions 64,1000,936,34500,33564",
            "coefficient_locus": "reduced rational action and chain-map "
                                 "entries with positive odd denominator, so "
                                 "coefficientwise reduction modulo 2 is defined",
            "support_locus": "the five exact Phase-1 G16 modules with one "
                             "exact Z_(2) lattice basis each",
            "term_locus": "all 16 G16 elements on each of five modules, "
                          "every lattice basis vector, and exactly evaluation, "
                          "atom-boundary, and relator-inclusion",
            "equivalence_group": "G16 with the Phase-1 multiplication table",
            "relation_kind": "G16-stable Z_(2) model and exact GF(2) "
                             "reduction of five-module actions and three "
                             "equivariant maps",
        },
        "CTX-MODULE-Z": {
            "base_ring": "Z", "characteristic": 0,
            "rank_kind": "integral lattice lift of the exact Phase-1 "
                         "five-module G16 chain",
            "matrix_format": "unimodular integer actions on primitive "
                             "lattices of dimensions 64,1000,936,34500,33564",
            "coefficient_locus": "integer matrices with mod-2 reduction and "
                                 "saturation data",
            "support_locus": "the five exact Phase-1 G16 modules",
            "term_locus": "all 16 G16 elements on each of five modules, all "
                          "five lattice bases, and exactly evaluation, "
                          "atom-boundary, and relator-inclusion",
            "equivalence_group": "G16 with the Phase-1 multiplication table",
            "relation_kind": "integral stable-lattice lift of the five-module "
                             "G16 chain",
        },
    }
    require(all(contexts[context_id] == expected
                for context_id, expected in expected_module_contexts.items()),
            "module-lift contexts changed their exact five-module domain")
    operative_module = {
        "source_ids": module_record["source_ids"],
        "branches": module_record["branches"],
        "contexts": expected_module_contexts,
    }
    operative_text = json.dumps(
        operative_module, sort_keys=True, ensure_ascii=True).lower()
    require(all(token not in operative_text for token in (
        "tangent", "six", "6x16", "tangent-inclusion", "s-tangent",
    )), "module-lift operative schema has tangent/six-module residue")
    require([branch["branch_id"] for branch in module_record["branches"]] == [
        "RATIONAL-LIFT-FORMULATION", "INTEGRAL-LIFT-FORMULATION",
    ], "module-lift branch order changed")

    module = module_record["branches"][0]
    mfields = _branch_field_index(module)
    require(module["branch_id"] == "RATIONAL-LIFT-FORMULATION"
            and module["context_id"] == "CTX-MODULE-Q"
            and module["input_schema"]["required"] == [
                "group_table", "source_modules", "source_actions_mod2",
                "source_chain_maps_mod2",
                "two_local_lattice_bases", "rational_actions", "chain_maps",
                "lattice_stability_certificates", "reduction_maps",
                "reduction_isomorphisms",
            ], "rational module branch lacks its exact 2-integral model")
    require(mfields["source_modules"]["math_type"] ==
            "ContentAddressedOrderedBasedModules[GF(2);5]"
            and mfields["source_modules"]["constraints"][0] ==
                "exact key,dimension order tensor:64,gadget:1000,syzygy:936,"
                "atom:34500,relator:33564",
            "rational module source basis is not the exact five-module chain")
    q_actions = mfields["source_actions_mod2"]
    q_maps = mfields["source_chain_maps_mod2"]
    require(q_actions["math_type"] ==
            "ContentAddressedOrderedRepresentations[GF(2);G16;5]"
            and "tensor,gadget,syzygy,atom,relator" in
                q_actions["constraints"][0]
            and "5 times 16 pairs" in q_actions["constraints"][1]
            and "rebuilt and byte-compared" in q_actions["constraints"][3]
            and "cannot substitute for entrywise equality" in
                q_actions["constraints"][3]
            and q_maps["math_type"] ==
                "ContentAddressedTypedPhase1ChainMaps[GF(2);3]"
            and q_maps["constraints"][0] ==
                "exact ordered keys and typings evaluation:gadget(1000)->"
                "tensor(64), atom-boundary:atom(34500)->syzygy(936), "
                "relator-inclusion:relator(33564)->atom(34500)"
            and "every supplied entry is byte-compared" in
                q_maps["constraints"][2]
            and "cannot replace a matrix, basis, or typed endpoint" in
                q_maps["constraints"][3],
            "rational GF(2) action/map operands lack exact provenance")
    rational_text = " ".join(mfields["rational_actions"]["constraints"])
    chain_text = " ".join(mfields["chain_maps"]["constraints"])
    reduction_text = " ".join(mfields["reduction_maps"]["constraints"])
    stability_text = " ".join(
        mfields["lattice_stability_certificates"]["constraints"])
    require("b>0, and b odd" in rational_text
            and "even denominator is invalid before any reduction" in
                rational_text
            and "positive odd denominator" in chain_text
            and "red_2(a/b)=(a mod 2)*(b mod 2)^(-1)" in reduction_text
            and "rejects b even" in reduction_text
            and "certify equality of the named lattice" in stability_text
            and "carries its resolved source lattice into its target lattice"
                in stability_text,
            "Z_(2) lattice stability or odd-denominator reduction changed")
    minvariants = {item["id"]: item for item in module["invariants"]}
    require(minvariants["MODQ-000"]["operands"][1] ==
            "the odd-denominator domain declared by reduction_maps, with no "
            "even denominator"
            and minvariants["MODQ-004"]["operands"] == [
                "reduction_isomorphisms[M]*reduction_maps("
                "rational_actions[M,g])",
                "source_actions_mod2[M,g]*reduction_isomorphisms[M] for "
                "every source_modules key M and group_table label g",
            ]
            and minvariants["MODQ-005"]["operands"] == [
                "reduction_isomorphisms[source_chain_maps_mod2[f].target]*"
                "reduction_maps(chain_maps[f])",
                "source_chain_maps_mod2[f]*reduction_isomorphisms["
                "source_chain_maps_mod2[f].source] for every "
                "source_chain_maps_mod2 key f",
            ]
            and mfields["reduction_isomorphisms"]["constraints"][1] ==
                "for all 80 ordered (M,g) pairs, phi_M*red_2("
                "rational_actions[M,g])=source_actions_mod2[M,g]*phi_M "
                "entrywise"
            and mfields["reduction_isomorphisms"]["constraints"][2] ==
                "for every source_chain_maps_mod2 key f, phi_target(f)*"
                "red_2(chain_maps[f])=source_chain_maps_mod2[f]*"
                "phi_source(f) entrywise"
            and [test["id"] for test in module["completion_tests"]] == [
                "MODQ-COMPLETE", "MODQ-EVEN-DENOMINATOR-REJECT",
            ] and "all 80 MODQ-004 action-reduction squares" in
                module["completion_tests"][0]["procedure"]
            and "all three MODQ-005 chain-map-reduction squares" in
                module["completion_tests"][0]["procedure"],
            "rational-module action/map reduction invariants changed")

    integral = module_record["branches"][1]
    zfields = _branch_field_index(integral)
    require(integral["context_id"] == "CTX-MODULE-Z"
            and integral["input_schema"]["required"] == [
                "group_table", "source_modules", "source_actions_mod2",
                "source_chain_maps_mod2", "integral_actions",
                "primitive_lattice_bases", "integral_chain_maps",
                "smith_certificates", "reduction_isomorphisms",
            ] and zfields["source_modules"]["math_type"] ==
                "ContentAddressedOrderedBasedModules[GF(2);5]"
            and zfields["source_modules"]["constraints"][0] ==
                "exact key,dimension order tensor:64,gadget:1000,syzygy:936,"
                "atom:34500,relator:33564",
            "integral module branch lacks the exact five-module input domain")
    z_actions = zfields["source_actions_mod2"]
    z_maps = zfields["source_chain_maps_mod2"]
    require(z_actions["math_type"] ==
            "ContentAddressedOrderedRepresentations[GF(2);G16;5]"
            and "tensor,gadget,syzygy,atom,relator" in
                z_actions["constraints"][0]
            and "5 times 16 ordered pairs" in z_actions["constraints"][1]
            and "rebuilt and byte-compared" in z_actions["constraints"][3]
            and "without matrix equality is invalid" in
                z_actions["constraints"][3]
            and z_maps["math_type"] ==
                "ContentAddressedTypedPhase1ChainMaps[GF(2);3]"
            and z_maps["constraints"][0] ==
                "exact ordered map keys and typings are evaluation:gadget("
                "1000)->tensor(64), atom-boundary:atom(34500)->syzygy(936), "
                "relator-inclusion:relator(33564)->atom(34500)"
            and "every supplied matrix is byte-compared" in
                z_maps["constraints"][2]
            and "cannot replace any map operand" in z_maps["constraints"][3],
            "integral GF(2) action/map operands lack exact provenance")
    zinvariants = {item["id"]: item for item in integral["invariants"]}
    require(zinvariants["MODZ-003"]["operands"] == [
                "reduction_isomorphisms[M]*reduction_isomorphisms.red_2("
                "integral_actions[M,g])",
                "source_actions_mod2[M,g]*reduction_isomorphisms[M] for "
                "every source_modules key M and every group_table label g",
            ] and zinvariants["MODZ-005"]["operands"] == [
                "reduction_isomorphisms[source_chain_maps_mod2[f].target]*"
                "reduction_isomorphisms.red_2(integral_chain_maps[f])",
                "source_chain_maps_mod2[f]*reduction_isomorphisms["
                "source_chain_maps_mod2[f].source] for every "
                "source_chain_maps_mod2 key f, namely evaluation, "
                "atom-boundary, and relator-inclusion",
            ] and "invertibility without all 80 action-intertwining squares "
                "is invalid" in
                zfields["reduction_isomorphisms"]["constraints"][2]
            and [test["id"] for test in integral["completion_tests"]] == [
                "MODZ-COMPLETE"]
            and "all 80 MODZ-003 action-reduction squares" in
                integral["completion_tests"][0]["procedure"]
            and "all three MODZ-005 chain-map-reduction squares" in
                integral["completion_tests"][0]["procedure"]
            and "mismatched reduced action or chain-map entry" in
                integral["completion_tests"][0]["accept_if"]
            and "invertible reduction isomorphism that fails one "
                "intertwining square is rejected" in
                integral["completion_tests"][0]["accept_if"],
            "integral action/map reduction and intertwining checks changed")

    analytical = record_index[
        "RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION/U2-GF2-EXACT-ATTEMPT"]
    expected_fields = [
        "weight", "epsilon_binding", "goal_binding", "boolean_variables",
        "carry_variables", "lifted_syndrome_equations", "gf2_bridge",
        "exact_cardinality_equation", "certificate_type",
        "allowed_rule_set", "proof_steps", "final_contradiction",
    ]
    require(contexts["CTX-ANALYTICAL-GF2"]["characteristic"] ==
            "0 for the Z/Q Boolean, carry, cardinality, and proof sorts; 2 "
            "for the GF(2) parity sort",
            "analytical mixed-characteristic sorts are not explicit")
    canonical_axioms: list[tuple[str, ...]] = []
    for weight, branch in enumerate(analytical["branches"]):
        fields = _branch_field_index(branch)
        require(branch["branch_id"] == f"W{weight}"
                and branch["input_schema"]["required"] == expected_fields
                and fields["weight"]["constraints"] == [f"constant {weight}"]
                and fields["carry_variables"]["math_type"] ==
                    "OrderedBoundedCarries[Z;64x6]"
                and fields["lifted_syndrome_equations"]["constraints"][0] ==
                    "exactly h_c=sum_{i in J_c}x_i-Phi_c-2*kappa_c=0 for "
                    "every c=1..64"
                and "iff there exists a unique six-bit carry vector" in
                    fields["gf2_bridge"]["constraints"][0]
                and fields["exact_cardinality_equation"]["constraints"][0] ==
                    f"constant sum_{{i=1}}^1000 x_i={weight} over Z subset Q"
                and "GF2-BRIDGE-ELIMINATION" in
                    " ".join(fields["allowed_rule_set"]["constraints"]),
                f"W{weight}: parity/cardinality bridge is incomplete")
        invariants = {item["id"]: item for item in branch["invariants"]}
        require(invariants[f"W{weight}-002"]["operands"][1] ==
                f"sum_i x_i={weight} over Z subset Q"
                and "pairwise inequivalent" in
                    invariants[f"W{weight}-006"]["operands"][1]
                and [test["id"] for test in branch["completion_tests"]] == [
                    f"W{weight}-COMPLETE", f"W{weight}-BRIDGE-HOSTILE",
                ], f"W{weight}: exact-slice completion semantics changed")
        canonical_axioms.append(tuple(
            fields[name]["constraints"][0] for name in (
                "weight", "lifted_syndrome_equations", "gf2_bridge",
                "exact_cardinality_equation")))
    require(len(set(canonical_axioms)) == 7
            and "parity-equivalent W0 equation must fail" in
                analytical["branches"][6]["completion_tests"][1]["procedure"],
            "W0-W6 collapsed to parity-equivalent formal systems")
    for support_sum in range(65):
        for target_bit in (0, 1):
            carries = [carry for carry in range(64)
                       if support_sum - target_bit - 2 * carry == 0]
            parity_valid = support_sum % 2 == target_bit
            require((len(carries) == 1) == parity_valid
                    and (not carries or 0 <= carries[0] <= 32),
                    "six-bit carry bridge failed an exact support/target case")

    vassiliev = record_index[
        "RR-P5-VASSILIEV-WEIGHT-SYSTEMS"]["branches"][0]
    vfields = _branch_field_index(vassiliev)
    require(vassiliev["input_schema"]["required"] == [
        "degree", "target_convention", "diagram_domain",
        "relation_matrices", "quotient_basis", "gl_dimension",
        "gl_evaluation_records", "one_chord_convention_witness",
        "layer_projection", "invariance_target",
    ] and vfields["target_convention"]["constraints"][0] ==
        "constant framed_raw_defining_representation_gl_n_mod_4T"
        and "contains no 1T row" in
            vfields["relation_matrices"]["constraints"][2]
        and "W_raw(D1)=sum_{i,j=1}^n tr(E_ij E_ji)=n^2" in
            vfields["one_chord_convention_witness"]["constraints"][1]
        and "rejects W_raw(D1)=0" in
            vfields["one_chord_convention_witness"]["constraints"][3],
            "framed raw gl_n 4T-only convention changed")
    vinvariants = {item["id"]: item for item in vassiliev["invariants"]}
    require(vinvariants["VAS-002"]["operands"][1] ==
            "complete degree-d 4T generators and no 1T generators"
            and vinvariants["VAS-006"]["operands"][1] ==
                "n^2!=0 for every supplied n>=1, so 1T descent is forbidden"
            and [test["id"] for test in vassiliev["completion_tests"]] == [
                "VAS-COMPLETE", "VAS-ONE-CHORD-CONVENTION",
            ], "framed 4T quotient or one-chord test changed")


def _validate_structured_formulations(formulations: object,
                                      taxonomy: dict) -> dict[str, dict]:
    root_keys = {
        "schema_version", "record_type", "expression_language", "plan",
        "sources", "contexts", "records", "payload_sha256_without_self",
    }
    require(type(formulations) is dict and set(formulations) == root_keys,
            "structured formulations have missing or extra root fields")
    require(type(formulations["schema_version"]) is int
            and formulations["schema_version"] == 2
            and formulations["record_type"] ==
                "P5-PHASE-7-EXACT-FORMULATIONS-V2"
            and formulations["expression_language"] ==
                "P5-EXACT-PREDICATE-AST-V1"
            and formulations["plan"] == {
                "path": "plan-5.md", "sha256": EXPECTED_PLAN_SHA256,
            }, "structured formulation identity changed")
    payload = dict(formulations)
    supplied = payload.pop("payload_sha256_without_self")
    require(supplied == _canonical_sha(payload)
            and supplied == EXPECTED_FORMULATIONS_PAYLOAD_SHA256,
            "structured formulation canonical payload changed")

    sources = formulations["sources"]
    require(type(sources) is list and len(sources) == 22,
            "structured formulation source domain changed")
    expected_source_ids = [
        "S-PLAN1", "S-PLAN2", "S-PLAN3", "S-PLAN5", "S-THEORY",
        "S-TERRY", "S-TERRY-CHECK", "S-P1-SYMMETRY",
        "S-SYMMETRY-CODE", "S-SYZYGY-BASIS", "S-SYZYGY-DATA",
        "S-MIXING", "S-LINKING", "S-COSET", "S-GRAM",
        "S-MATRIX-COMPLEX", "S-WIRING-MD", "S-WIRING-CODE",
        "S-P4-CENSUS", "S-SYNDROME", "S-GADGET", "S-GROUP",
    ]
    require([source.get("source_id") if type(source) is dict else None
             for source in sources] == expected_source_ids,
            "structured formulation source order or tangent cleanup changed")
    source_index: dict[str, dict] = {}
    for source in sources:
        require(type(source) is dict and set(source) == {
            "source_id", "path", "sha256", "object_ids",
        }, "structured formulation source binding is malformed")
        source_id = _text(source["source_id"], "formulation source_id")
        require(source_id not in source_index,
                f"duplicate formulation source {source_id}")
        objects = _strings(
            source["object_ids"], f"{source_id}.object_ids", nonempty=True)
        require(objects and source["sha256"] == _sha_path(source["path"]),
                f"{source_id}: formulation source bytes changed")
        source_index[source_id] = source

    context_keys = {
        "base_ring", "characteristic", "rank_kind", "matrix_format",
        "coefficient_locus", "support_locus", "term_locus",
        "equivalence_group", "relation_kind",
    }
    contexts = formulations["contexts"]
    require(type(contexts) is dict and len(contexts) == 22,
            "structured formulation context domain changed")
    generic_markers = (
        "arbitrary base", "unrestricted", "exact endpoint-specific",
        "coefficients exactly as stated", "exact locus stated",
        "terms fixed by", "to be fixed", "placeholder", "someday",
    )
    for context_id, context in contexts.items():
        _text(context_id, "formulation context ID")
        require(type(context) is dict and set(context) == context_keys,
                f"{context_id}: incomplete branch context")
        for key, value in context.items():
            if key == "characteristic":
                require((type(value) is int and value in {0, 2, 4})
                        or value ==
                        "0 for the Z/Q Boolean, carry, cardinality, and proof "
                        "sorts; 2 for the GF(2) parity sort",
                        f"{context_id}: characteristic is not exact")
            else:
                _text(value, f"{context_id}.{key}")
        flattened = " ".join(str(value).lower()
                             for value in context.values())
        require(not any(marker in flattened for marker in generic_markers),
                f"{context_id}: generic context text is forbidden")

    row_index = {row["id"]: row for row in taxonomy["normative_rows"]}
    expected_rows = [row["id"] for row in taxonomy["normative_rows"]
                     if row["role"] == "registration"]
    records = formulations["records"]
    require(type(records) is list and len(records) == 16
            and [record.get("row_id") for record in records] == expected_rows,
            "structured formulation row domain is missing or reordered")
    record_index: dict[str, dict] = {}
    referenced_source_ids: set[str] = set()
    invariant_ids: set[str] = set()
    completion_ids: set[str] = set()
    allowed_operators = {
        "coefficient_identity", "commutes", "covers_exactly",
        "derives_contradiction", "equals", "isomorphic", "normalizes",
        "positive_semidefinite", "satisfies",
    }
    for record in records:
        require(type(record) is dict and set(record) == {
            "row_id", "specification_kind", "taxonomy_context_id",
            "source_ids", "branches", "nonclaims",
        }, "structured formulation record is malformed")
        row_id = record["row_id"]
        require(row_id not in record_index
                and record["specification_kind"] in {
                    "parameter_schema", "concrete_protocol"},
                f"{row_id}: invalid formulation kind or duplicate row")
        require(record["specification_kind"] ==
                ("concrete_protocol" if row_id ==
                 "RR-P5-SPARSE-BASIS-BEAM-PERFORMANCE"
                 else "parameter_schema"),
                f"{row_id}: concrete/parameter contract changed")
        context_id = record["taxonomy_context_id"]
        require(context_id in contexts
                and contexts[context_id] == row_index[row_id]["analysis_context"],
                f"{row_id}: taxonomy context is not formulation-exact")
        source_ids = _strings(
            record["source_ids"], f"{row_id}.source_ids", nonempty=True)
        require(all(source_id in source_index for source_id in source_ids),
                f"{row_id}: unknown content-addressed source")
        referenced_source_ids.update(source_ids)
        nonclaims = _strings(
            record["nonclaims"], f"{row_id}.nonclaims", nonempty=True)
        require(all(len(item) >= 30 for item in nonclaims),
                f"{row_id}: formulation nonclaim is not explicit")
        branches = record["branches"]
        require(type(branches) is list and bool(branches)
                and [branch.get("branch_id") for branch in branches] ==
                    row_index[row_id]["coverage"]["branch_ids"],
                f"{row_id}: branch schemas are missing or reordered")
        for branch in branches:
            require(type(branch) is dict and set(branch) == {
                "branch_id", "context_id", "input_schema", "invariants",
                "completion_tests",
            }, f"{row_id}: malformed branch schema")
            branch_id = branch["branch_id"]
            require(branch["context_id"] in contexts,
                    f"{row_id}/{branch_id}: unknown branch context")
            schema = branch["input_schema"]
            require(type(schema) is dict and set(schema) == {
                "additional_properties", "required", "fields",
            } and schema["additional_properties"] is False,
                    f"{row_id}/{branch_id}: input schema is not closed")
            required = _strings(
                schema["required"], f"{row_id}/{branch_id}.required",
                nonempty=True)
            fields = schema["fields"]
            require(type(fields) is list and bool(fields)
                    and [field.get("name") for field in fields] == required,
                    f"{row_id}/{branch_id}: required fields and types differ")
            for field in fields:
                require(type(field) is dict and set(field) == {
                    "name", "json_type", "math_type", "constraints",
                } and field["json_type"] in {
                    "array", "integer", "object", "string"},
                        f"{row_id}/{branch_id}: malformed strict field")
                _text(field["math_type"],
                      f"{row_id}/{branch_id}.{field.get('name')}.math_type")
                constraints = _strings(
                    field["constraints"],
                    f"{row_id}/{branch_id}.{field.get('name')}.constraints",
                    nonempty=True)
                require(all(len(item) >= 4 for item in constraints),
                        f"{row_id}/{branch_id}: empty field constraint")
            invariants = branch["invariants"]
            require(type(invariants) is list and bool(invariants),
                    f"{row_id}/{branch_id}: invariants are absent")
            for invariant in invariants:
                require(type(invariant) is dict and set(invariant) == {
                    "id", "operator", "operands",
                } and invariant["operator"] in allowed_operators,
                        f"{row_id}/{branch_id}: malformed invariant AST")
                invariant_id = _text(invariant["id"], "invariant ID")
                require(invariant_id not in invariant_ids,
                        f"duplicate invariant ID {invariant_id}")
                invariant_ids.add(invariant_id)
                _strings(invariant["operands"],
                         f"{invariant_id}.operands", nonempty=True)
            tests = branch["completion_tests"]
            require(type(tests) is list and bool(tests),
                    f"{row_id}/{branch_id}: completion tests are absent")
            for test in tests:
                require(type(test) is dict and set(test) == {
                    "id", "procedure", "accept_if",
                }, f"{row_id}/{branch_id}: malformed completion test")
                test_id = _text(test["id"], "completion-test ID")
                require(test_id not in completion_ids,
                        f"duplicate completion-test ID {test_id}")
                completion_ids.add(test_id)
                require(len(_text(test["procedure"],
                                  f"{test_id}.procedure")) >= 45
                        and len(_text(test["accept_if"],
                                      f"{test_id}.accept_if")) >= 30,
                        f"{test_id}: completion semantics are not exact")
        record_index[row_id] = record

    require(referenced_source_ids == set(expected_source_ids),
            "structured formulation source binding is unreferenced or missing")

    mandatory = {
        "RR-P5-QUANTUM-FUNCTIONALS": (
            "CTX-QUANTUM-C", {"tensor_binding", "functional_convention",
            "orbit_normalization", "theta", "entropy_convention",
            "admissible_domain", "functional_equations",
            "finite_degree_kronecker_projector_approximation",
            "result_kind", "functional_certificate"}),
        "RR-P5-DVC-KL-STRATA": (
            "CTX-DVC-C", {"stratum_labels", "group_action", "cover_edges",
            "interval_records", "polynomial_variable", "coefficient_domain",
            "certificate_kind"}),
        "RR-P5-MODULE-LIFTS/FORMULATION": (
            "CTX-MODULE-UNION", {"group_table", "source_modules",
            "reduction_isomorphisms"}),
        "RR-P7-Z4-HULL/FORMULATION": (
            "CTX-Z4", {"generator_matrix", "dual_codewords",
            "hull_codewords", "residue_code", "torsion_code",
            "lee_enumerator", "symmetrized_enumerator"}),
        "RR-P7-EXACT-LASSERRE-BOUND/FORMULATION": (
            "CTX-LASSERRE-QREAL", {"boolean_generators",
            "carry_generators", "origin_generator", "sos_gram_records",
            "coefficient_identity"}),
    }
    for row_id, (context_id, required_union) in mandatory.items():
        record = record_index[row_id]
        fields = {
            field["name"] for branch in record["branches"]
            for field in branch["input_schema"]["fields"]
        }
        require(record["taxonomy_context_id"] == context_id
                and required_union <= fields,
                f"{row_id}: mandatory exact semantics are incomplete")
    analytical = record_index[
        "RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION/U2-GF2-EXACT-ATTEMPT"]
    require([branch["branch_id"] for branch in analytical["branches"]] ==
            [f"W{weight}" for weight in range(7)]
            and all(branch["context_id"] == "CTX-ANALYTICAL-GF2"
                    for branch in analytical["branches"])
            and all(f"constant {weight}" in
                    branch["input_schema"]["fields"][0]["constraints"]
                    for weight, branch in enumerate(analytical["branches"])),
            "analytical W0-W6 branch semantics changed")
    _validate_round3_math_semantics(record_index, contexts)
    return record_index


def _validate_registrations(report: dict, taxonomy: dict,
                            formulations: dict) -> None:
    row_index = {row["id"]: row for row in taxonomy["normative_rows"]}
    source_index = {source["source_id"]: source
                    for source in formulations["sources"]}
    structured_index = _validate_structured_formulations(
        formulations, taxonomy)
    expected = [row["id"] for row in taxonomy["normative_rows"]
                if row["role"] == "registration"]
    records = report["registrations"]
    require(type(records) is list
            and [record.get("row_id") for record in records] == expected,
            "registration records are missing or reordered")
    for record in records:
        require(type(record) is dict and set(record) == REGISTRATION_KEYS,
                "registration record has missing or extra fields")
        row = row_index[record["row_id"]]
        require(record["status"] == row["status"] == "REGISTERED"
                and record["parent_rows"] == row["parent_rows"]
                and record["analysis_context"] == row["analysis_context"]
                and record["universe_id"] == row["coverage"]["universe_id"]
                and record["branch_ids"] == row["coverage"]["branch_ids"],
                f"{record['row_id']}: registration/taxonomy mismatch")
        structured = structured_index[record["row_id"]]
        require(record["dependencies"] == structured["source_ids"]
                and record["source_files"] == [
                    source_index[source_id]["path"]
                    for source_id in structured["source_ids"]]
                and record["nonclaims"] == structured["nonclaims"]
                and record["structured_formulation"] == {
                    "path": FORMULATIONS_PATH,
                    "sha256": EXPECTED_FORMULATIONS_SHA256,
                    "record_id": record["row_id"],
                    "specification_kind": structured["specification_kind"],
                }, f"{record['row_id']}: structured binding/dependencies differ")
        formulation = _text(record["formulation"],
                            f"{record['row_id']}.formulation")
        completion = _text(record["completion_criterion"],
                           f"{record['row_id']}.completion_criterion")
        nonclaims = _strings(record["nonclaims"],
                            f"{record['row_id']}.nonclaims", nonempty=True)
        require(len(formulation) >= 80 and len(completion) >= 60
                and "Authoritative exact semantics" in formulation
                and EXPECTED_FORMULATIONS_SHA256 in formulation
                and "prose alone cannot pass" in completion
                and all(len(item) >= 25 for item in nonclaims),
                f"{record['row_id']}: registration prose is not exact enough")
    require(REQUIRED_REGISTRATION_IDS <= set(expected),
            "one of the five mandatory registration rows is absent")


def _validate_integration_ledgers(report: dict, taxonomy: dict) -> None:
    row_index = {row["id"]: row for row in taxonomy["normative_rows"]}
    ledgers = report["integration_coverage_ledgers"]
    require(type(ledgers) is list
            and [ledger.get("row_id") for ledger in ledgers] ==
                list(INTEGRATION_LEDGER_ROWS),
            "integration coverage-ledger domain changed")
    allowed = {"exact-positive", "exact-negative", "capped-inconclusive"}
    for ledger in ledgers:
        row = row_index[ledger["row_id"]]
        require(type(ledger) is dict and set(ledger) == {
            "row_id", "terminal", "branches"}
            and ledger["terminal"] == row["status"] == "EXP_INCONCLUSIVE",
            f"{row['id']}: integration ledger terminal mismatch")
        branches = ledger["branches"]
        require(type(branches) is list
                and [branch.get("branch_id") for branch in branches] ==
                    row["coverage"]["branch_ids"],
                f"{row['id']}: branch universe is incomplete or reordered")
        capped = 0
        for branch in branches:
            require(type(branch) is dict and set(branch) == BRANCH_KEYS
                    and branch["row_id"] == row["id"]
                    and branch["universe_id"] ==
                        row["coverage"]["universe_id"]
                    and branch["disposition"] in allowed,
                    f"{row['id']}: malformed integration branch")
            evidence = _strings(branch["evidence"],
                                f"{row['id']}.branch.evidence", nonempty=True)
            unexplored = _strings(branch["unexplored"],
                                  f"{row['id']}.branch.unexplored")
            if branch["disposition"] == "capped-inconclusive":
                capped += 1
                _text(branch["cap"], f"{row['id']}.branch.cap")
                require(unexplored, f"{row['id']}: capped branch hides its frontier")
            else:
                require(branch["cap"] is None and not unexplored and evidence,
                        f"{row['id']}: exact branch has cap/frontier residue")
        require(capped, f"{row['id']}: EXP terminal lacks a capped branch")


def _validate_prior_review_history(report: dict, reviews: dict,
                                   findings: dict) -> None:
    expected = [
        {
            "review_id": "P5A-P7-MATH-1",
            "role": "mathematics_scope",
            "reviewer": "/root/phase7_math_review",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 2, "minors": 0},
            "path": PRIOR_REVIEW_MEMOS[0],
            "sha256":
                "1afa00b8798fce0ef018a36fba91ce4367d1530fc8abb0430230ff03ccb125cb",
            "findings": ["P5A7-MATH-001", "P5A7-MATH-002"],
        },
        {
            "review_id": "P5A-P7-ENG-1",
            "role": "engineering",
            "reviewer": "/root/phase7_eng_review",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 4, "minors": 0},
            "path": PRIOR_REVIEW_MEMOS[1],
            "sha256":
                "e777bed5a1bb63f1f70515fbda43ec492e485fb2e5641607ead0838b213902ac",
            "findings": [
                "P5A7-ENG-001", "P5A7-ENG-002",
                "P5A7-ENG-003", "P5A7-ENG-004",
            ],
        },
        {
            "review_id": "P5A-P7-MATH-2",
            "role": "mathematics_scope",
            "reviewer": "/root/phase7_math_review_round2",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 4, "minors": 0},
            "path": PRIOR_REVIEW_MEMOS[2],
            "sha256":
                "cfefa6097d4b6b6454f20756357333e9da8aeef14a0e46ac8cb73bb2ef3e2b47",
            "findings": [
                "P5A7-MATH-003", "P5A7-MATH-004",
                "P5A7-MATH-005", "P5A7-MATH-006",
            ],
        },
        {
            "review_id": "P5A-P7-ENG-2",
            "role": "engineering",
            "reviewer": "/root/phase7_eng_review_round2",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "path": PRIOR_REVIEW_MEMOS[3],
            "sha256":
                "a2bfe228e7adae83b6e9f85d88ec3381dfaae9c8f71176b3366d7f9131eef77a",
            "findings": ["P5A7-ENG-005"],
        },
        {
            "review_id": "P5A-P7-MATH-3",
            "role": "mathematics_scope",
            "reviewer": "/root/phase7_math_review_round3",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "path": PRIOR_REVIEW_MEMOS[4],
            "sha256":
                "adc5071ff7a277e107947052d279d1dec0e039567bd4ae7ee408e79abf9d1fb6",
            "findings": ["P5A7-MATH-007"],
        },
        {
            "review_id": "P5A-P7-ENG-3",
            "role": "engineering",
            "reviewer": "/root/phase7_eng_review_round3",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "path": PRIOR_REVIEW_MEMOS[5],
            "sha256":
                "4b637a1b4432f5f9caeedd7df6f081fda93deca3da6354fa2bef070bbbb21737",
            "findings": ["P5A7-ENG-006"],
        },
    ]
    require(report["review_round_history"] == expected,
            "Phase-7 prior-review history changed")
    review_index = {review["id"]: review for review in reviews["reviews"]}
    events_by_review: dict[str, list[dict]] = {
        review_id: [] for review_id in PRIOR_REVIEW_IDS
    }
    for event in findings["events"]:
        if event.get("review_id") in events_by_review:
            events_by_review[event["review_id"]].append(event)
    for sequence, history in enumerate(expected, start=87):
        review_id = history["review_id"]
        require(review_index.get(review_id) == {
            "id": review_id, "phase": 7, "role": history["role"],
            "reviewer": history["reviewer"], "outcome": "not_clear",
            "counts": history["counts"],
            "reviewed_deliverables": ["P5A-INTEGRATION"],
            "findings": history["findings"], "closes": [],
        }, f"{review_id}: registered NOT CLEAR review changed")
        require(events_by_review[review_id] == [{
            "sequence": sequence, "event": "opened", "phase": 7,
            "role": history["role"],
            "reviewed_deliverables": ["P5A-INTEGRATION"],
            "review_id": review_id, "finding_ids": history["findings"],
            "disposition": "open",
        }], f"{review_id}: open-finding event changed")
        require(history["sha256"] == _sha_path(history["path"]),
                f"{review_id}: prior-review memo bytes changed")


def _validate_history_and_reviews(report: dict, taxonomy: dict,
                                  historical: dict, reviews: dict,
                                  findings: dict, *, allow_final: bool = False) -> None:
    history = report["historical_threads"]
    require(type(history) is dict and set(history) == {
        "inventory_sha256", "thread_count", "policy_exclusion_count",
        "dangling_count"}, "historical summary has missing or extra fields")
    require(history["inventory_sha256"] == historical["inventory_sha256"] ==
            EXPECTED_HISTORICAL_INVENTORY_SHA256
            and history["thread_count"] == len(historical["threads"])
            and history["policy_exclusion_count"] ==
                len(historical["policy_exclusions"])
            and history["dangling_count"] == 0,
            "historical summary differs from the pinned inventory")
    row_ids = {row["id"] for row in taxonomy["normative_rows"]}
    retirement_ids = {item["id"] for item in taxonomy["retirement_waivers"]}
    for thread in historical["threads"]:
        if thread["kind"] == "research":
            require(thread["disposition"] in row_ids | retirement_ids,
                    f"{thread['thread_id']}: dangling research disposition")
            source = ROOT / thread["source_file"]
            lines = _safe_bytes(source, thread["source_file"]).decode("utf-8").splitlines()
            number = int(thread["line_anchor"][1:])
            require(1 <= number <= len(lines)
                    and lines[number - 1].strip() == thread["anchor_text"],
                    f"{thread['thread_id']}: source anchor changed")

    review_index = {review["id"]: review for review in reviews["reviews"]}
    _validate_prior_review_history(report, reviews, findings)
    source_ledgers = report["source_review_ledgers"]
    require(type(source_ledgers) is list
            and [item.get("review_id") for item in source_ledgers] ==
                ["P5-R1", "P5-R2", "P5-R3"],
            "source-review ledgers are missing or reordered")
    all_findings: list[str] = []
    for ledger in source_ledgers:
        require(type(ledger) is dict and set(ledger) == SOURCE_LEDGER_KEYS,
                "source-review ledger has missing or extra fields")
        review = review_index[ledger["review_id"]]
        require(review["phase"] == "plan-5"
                and review["outcome"] == "findings_returned"
                and ledger["record"] == review["record"]
                and ledger["record_sha256"] == _sha_path(review["record"])
                and ledger["finding_ids"] == review["findings"]
                and ledger["state"] == "pending_final_review",
                f"{ledger['review_id']}: source-review binding changed")
        dispositions = ledger["dispositions"]
        require(type(dispositions) is list
                and [item.get("finding_id") for item in dispositions] ==
                    ledger["finding_ids"]
                and all(type(item) is dict
                        and set(item) == {"finding_id", "location"}
                        and bool(_text(item["location"], "disposition.location"))
                        for item in dispositions),
                f"{ledger['review_id']}: source findings lack exact dispositions")
        all_findings.extend(ledger["finding_ids"])
    require(len(all_findings) == len(set(all_findings)) == 21
            and "R1-REC" in all_findings,
            "source-finding union is not the exact 21-ID domain")
    require(source_ledgers[1]["plan_id_normalization"] == {
        "R2-2A": "R2-2a", "R2-2B": "R2-2b", "R2-2C": "R2-2c"},
            "P5-R2 exact source-to-reviewed-plan ID normalization changed")
    require(source_ledgers[0]["plan_id_normalization"] == {
        "R1-REC": "preamble/objective plus Phase-7 final-review recommendation"},
            "R1 recommendation was silently omitted")

    # All review-like IDs in Plan documents and the live registries resolve.
    cited: set[str] = set()
    pattern = re.compile(
        r"\b(?:P5-R\d+|P5A-P\d+-(?:MATH|ENG|CERT|ADV)"
        r"(?:-[A-Z0-9]+)*|P\d+-(?:MATH|ENG|CERT|ADV)(?:-[A-Z0-9]+)*|"
        r"PLAN-(?:ARCH|COVERAGE|FEASIBILITY)(?:-[A-Z0-9]+)*)\b")
    documents = [_safe_bytes(ROOT / f"plan-{n}.md", f"plan-{n}.md").decode()
                 for n in range(1, 6)]
    documents.extend((_safe_bytes(ROOT / "research-registry.md",
                                  "research-registry.md").decode(),
                      json.dumps(_repository_json("claims_registry.json"),
                                 sort_keys=True)))
    for document in documents:
        cited.update(pattern.findall(document))
    require({"P5-R1", "P5-R2", "P5-R3"} <= cited
            and cited <= set(review_index),
            f"cited review IDs do not resolve: {sorted(cited - set(review_index))}")

    # The ordinary finding-event ledger remains exact and contains no
    # fabricated future Phase-7 records at the unsigned checkpoint.
    require(type(findings) is dict and type(findings.get("events")) is list,
            "finding-domain registry is malformed")
    if not allow_final:
        require(not any(event.get("review_id") in FINAL_REVIEW_IDS
                        for event in findings["events"]),
                "unsigned checkpoint fabricated Phase-7 finding closes")


def _validate_unsigned_lifecycle(report: dict, status: dict, reviews: dict,
                                 findings: dict, *,
                                 frozen_checkpoint: bool) -> None:
    validate_status(status, review_data=reviews)
    lifecycle_binding = report["unsigned_lifecycle_binding"]
    require(lifecycle_binding["path"] == "implementation_status.json"
            and (frozen_checkpoint
                 or lifecycle_binding["sha256"] ==
                    _sha_path("implementation_status.json")),
            "unsigned Phase-7 status binding changed")
    rows = {row["id"]: row for row in status["deliverables"]}
    phase7 = rows["P5A-INTEGRATION"]
    require(phase7 == {
        "id": "P5A-INTEGRATION", "phase": 7, "required": True,
        "state": "in_progress", "artifacts": EXPECTED_PHASE7_ARTIFACTS,
        "acceptance": ["python p5_phase7_checks.py",
                       "python -O p5_phase7_checks.py"],
        "evidence": [], "review_ids": [], "waiver": None,
    }, "Phase-7 unsigned lifecycle/status row changed")
    require(all(rows[row_id]["state"] == "complete" for row_id in (
        "P5A-REGISTRY", "P5A-SYMMETRY", "P5A-PROP-SIGNATURE",
        "P5A-TRANSITION-PRESENTATION", "P5A-SYNDROME-CENSUS",
        "P5A-DIAGRAM-MATROID", "P5A-CLASSIFICATION-ASSEMBLIES")),
            "Phase 7 started before a prior Plan-5 phase completed")
    review_ids = {review["id"] for review in reviews["reviews"]}
    require(not (set(FINAL_REVIEW_IDS) & review_ids),
            "unsigned checkpoint fabricated a final Phase-7 review")

    contract = report["future_final_review_contract"]
    require(type(contract) is dict and set(contract) == {
        "planned_reviews", "records_present", "independent_reviewers_required",
        "each_review_audits_all_finding_ids", "collective_close_partition",
        "collective_source_ledger_close_partition",
        "required_closed_source_ledgers",
    }, "future final-review contract has missing or extra fields")
    require(contract["planned_reviews"] == [
        {"id": "P5A-P7-MATH-4", "role": "mathematics_scope",
         "required_outcome": "clear"},
        {"id": "P5A-P7-ENG-4", "role": "engineering",
         "required_outcome": "clear"},
    ] and contract["records_present"] is False
        and contract["independent_reviewers_required"] is True,
            "future final-review identity/role contract changed")
    source_findings = [finding for ledger in report["source_review_ledgers"]
                       for finding in ledger["finding_ids"]]
    all_findings = source_findings + list(REMEDIATION_FINDING_IDS)
    require(contract["each_review_audits_all_finding_ids"] == all_findings,
            "final reviewers are not required to audit the full source set")
    partition = contract["collective_close_partition"]
    math_findings = [
        *report["source_review_ledgers"][0]["finding_ids"],
        *report["source_review_ledgers"][2]["finding_ids"],
        *MATH_REMEDIATION_FINDING_IDS,
    ]
    engineering_findings = [
        *report["source_review_ledgers"][1]["finding_ids"],
        *ENGINEERING_REMEDIATION_FINDING_IDS,
    ]
    require(type(partition) is dict
            and partition == {
                FINAL_REVIEW_IDS[0]: math_findings,
                FINAL_REVIEW_IDS[1]: engineering_findings,
            }
            and len(math_findings) == 23
            and len(engineering_findings) == 11,
            "future collective close partition is not exact")
    require(contract["required_closed_source_ledgers"] ==
            ["P5-R1", "P5-R2", "P5-R3"],
            "source review-ledger closure contract changed")
    ledger_partition = contract["collective_source_ledger_close_partition"]
    require(ledger_partition == {
                FINAL_REVIEW_IDS[0]: ["P5-R1", "P5-R3"],
                FINAL_REVIEW_IDS[1]: ["P5-R2"],
            },
            "source-ledger close partition is missing or reordered")
    ledger_findings = {
        ledger["review_id"]: set(ledger["finding_ids"])
        for ledger in report["source_review_ledgers"]
    }
    expected_ledger_partition = {}
    for review_id in FINAL_REVIEW_IDS:
        closed = set(partition[review_id])
        require(all(not (closed & finding_ids)
                    or finding_ids <= closed
                    for finding_ids in ledger_findings.values()),
                f"{review_id}: a source ledger is split across final reviews")
        expected_ledger_partition[review_id] = [
            ledger_id for ledger_id in contract["required_closed_source_ledgers"]
            if ledger_findings[ledger_id] <= closed
        ]
    require(ledger_partition == expected_ledger_partition
            and sorted(ledger_partition[FINAL_REVIEW_IDS[0]]
                       + ledger_partition[FINAL_REVIEW_IDS[1]]) ==
                sorted(contract["required_closed_source_ledgers"]),
            "final reviews do not partition all required source ledgers")


def _validate_phase7_content(report: object, formulations: object,
                             taxonomy: object,
                             historical: object, reviews: object,
                             findings: object, status: object,
                             *, allow_final: bool,
                             frozen_checkpoint: bool) -> None:
    require(type(report) is dict and set(report) == ROOT_KEYS,
            "Phase-7 report has missing or extra fields")
    require(report["schema_version"] == 1
            and type(report["schema_version"]) is int
            and report["record_type"] ==
                "P5-PHASE-7-REGISTRATION-INTEGRATION-V1"
            and report["fixture_only"] is False
            and report["plan"] == "plan-5.md"
            and report["deliverable_id"] == "P5A-INTEGRATION"
            and report["lifecycle"] == "unsigned_in_progress",
            "Phase-7 report identity/lifecycle is invalid")
    lifecycle_binding = report["unsigned_lifecycle_binding"]
    require(type(lifecycle_binding) is dict
            and set(lifecycle_binding) == {"path", "sha256"}
            and lifecycle_binding["path"] == "implementation_status.json"
            and re.fullmatch(r"[0-9a-f]{64}",
                             lifecycle_binding["sha256"] or "") is not None,
            "Phase-7 unsigned lifecycle binding is malformed")
    payload = dict(report)
    supplied_payload_sha256 = payload.pop("payload_sha256_without_self")
    require(type(supplied_payload_sha256) is str
            and supplied_payload_sha256 == _canonical_sha(payload),
            "Phase-7 report self-hash is invalid")
    require(type(formulations) is dict and type(taxonomy) is dict
            and type(historical) is dict
            and type(reviews) is dict and type(findings) is dict
            and type(status) is dict,
            "Phase-7 dependencies must be strict JSON objects")
    _validate_artifact_bindings(
        report, frozen_checkpoint=frozen_checkpoint)
    _validate_terminal_sources(report)
    _validate_taxonomy(report, taxonomy, reviews)
    _validate_registrations(report, taxonomy, formulations)
    _validate_integration_ledgers(report, taxonomy)
    _validate_history_and_reviews(
        report, taxonomy, historical, reviews, findings,
        allow_final=allow_final)
    if not allow_final:
        _validate_unsigned_lifecycle(
            report, status, reviews, findings,
            frozen_checkpoint=frozen_checkpoint)
    else:
        prerequisite_status = _mutated(status)
        phase7 = next(row for row in prerequisite_status["deliverables"]
                      if row["id"] == "P5A-INTEGRATION")
        phase7.update({
            "state": "in_progress",
            "artifacts": list(EXPECTED_PHASE7_ARTIFACTS),
            "evidence": [], "review_ids": [], "waiver": None,
        })
        validate_status(prerequisite_status, review_data=reviews)
    nonclaims = _strings(report["nonclaims"], "Phase-7 nonclaims", nonempty=True)
    require(any("classification over Q is not claimed" in item
                for item in nonclaims)
            and any("Registration is not execution" in item for item in nonclaims)
            and any("No final Phase-7 review" in item for item in nonclaims),
            "Phase-7 honest-scope nonclaims are incomplete")


def validate_phase7_report(report: object, taxonomy: object,
                           historical: object, reviews: object,
                           findings: object, status: object,
                           formulations: object | None = None) -> None:
    if formulations is None:
        formulations = _repository_json(FORMULATIONS_PATH)
    _validate_exact_unsigned_projection(report, reviews, findings, status)
    _validate_phase7_content(
        report, formulations, taxonomy, historical, reviews, findings, status,
        allow_final=False, frozen_checkpoint=False)


def validate_frozen_unsigned_phase7_report(
    report: object, taxonomy: object, historical: object, reviews: object,
    findings: object, status: object, formulations: object | None = None,
) -> None:
    """Validate a reconstructed unsigned checkpoint after final live mutation."""

    if formulations is None:
        formulations = _repository_json(FORMULATIONS_PATH)
    _validate_exact_unsigned_projection(report, reviews, findings, status)
    _validate_phase7_content(
        report, formulations, taxonomy, historical, reviews, findings, status,
        allow_final=False, frozen_checkpoint=True)


def _validate_completed_phase7_successor(
    report: dict, formulations: object, taxonomy: dict, historical: dict,
    reviews: dict, findings: dict, status: dict, final_evidence: dict,
    *, live_filesystem: bool = False,
) -> None:
    """Validate the exact frozen prefix and its only authorized final delta."""

    unsigned_reviews, unsigned_findings, unsigned_status = \
        _unsigned_checkpoint_fixture(reviews, findings, status)
    validate_frozen_unsigned_phase7_report(
        report, taxonomy, historical, unsigned_reviews, unsigned_findings,
        unsigned_status, formulations)
    _validate_phase7_content(
        report, formulations, taxonomy, historical, reviews, findings, status,
        allow_final=True, frozen_checkpoint=True)
    _validate_final_transition(
        report, reviews, findings, status, final_evidence,
        live_filesystem=live_filesystem)


def validate_live_phase7_successor(
    expected_taxonomy: object | None = None,
) -> dict:
    """Validate and return the authorized unsigned or exact-final successor."""

    raw = _safe_bytes(
        ROOT / "evidence/p5-phase-7-integration.json",
        "Phase-7 integration evidence")
    require(sha256(raw).hexdigest() == EXPECTED_EVIDENCE_SHA256,
            "Phase-7 integration evidence differs from its canonical SHA256")
    report = _strict_json_bytes(raw, "Phase-7 integration evidence")
    formulations = _repository_json(FORMULATIONS_PATH)
    taxonomy = _repository_json("registry_taxonomy.json")
    require(expected_taxonomy is None or expected_taxonomy == taxonomy,
            "caller taxonomy differs from the live Phase-7 successor")
    historical = _repository_json("historical_threads.json")
    reviews = _repository_json("reviews/reviews.json")
    findings = _repository_json("reviews/finding-domains.json")
    status = _repository_json("implementation_status.json")
    phase7 = next(row for row in status["deliverables"]
                  if row["id"] == "P5A-INTEGRATION")
    if phase7["state"] == "in_progress":
        validate_phase7_report(
            report, taxonomy, historical, reviews, findings, status)
    else:
        require(phase7["state"] == "complete",
                "Phase-7 successor is neither unsigned nor complete")
        artifact_index = {
            item["path"]: item["sha256"]
            for item in report["artifact_bindings"]
        }
        for mutable_path, frozen_digest in (
            ("reviews/reviews.json", artifact_index["reviews/reviews.json"]),
            ("reviews/finding-domains.json",
             artifact_index["reviews/finding-domains.json"]),
            ("implementation_status.json",
             report["unsigned_lifecycle_binding"]["sha256"]),
        ):
            require(_sha_path(mutable_path) != frozen_digest,
                    f"{mutable_path}: final transition retained stale bytes")
        _validate_completed_phase7_successor(
            report, formulations, taxonomy, historical, reviews, findings,
            status, _load_live_final_transition_evidence(report),
            live_filesystem=True)
    return taxonomy


# Kept for callers written against the original unsigned-only bridge name.
validate_live_unsigned_phase7_successor = validate_live_phase7_successor


def _mutated(value: object) -> object:
    return json.loads(json.dumps(value))


def _safe_reader_mutations() -> None:
    with TemporaryDirectory(prefix="p5-phase7-reader-") as directory:
        root = Path(directory)
        target = root / "target.json"
        other = root / "other.json"
        replacement = root / "replacement.json"
        payload = b'{"exact":"reader"}\n'
        target.write_bytes(payload)
        other.write_bytes(b'{"other":"snapshot"}\n')
        replacement.write_bytes(b'{"name-":"changed"}\n')
        require(_safe_bytes(target, "reader positive fixture") == payload,
                "safe reader rejected an exact stable file")

        real_read = os.read

        def reject_read(label: str, side_effect: Callable[..., object]) -> None:
            with patch.object(os, "read", side_effect=side_effect):
                require_rejected(
                    lambda: _safe_bytes(target, label), label=label)

        reject_read(
            "reader early EOF",
            lambda descriptor, requested: b"",
        )

        extra_calls = 0

        def extra_eof(descriptor: int, requested: int) -> bytes:
            nonlocal extra_calls
            extra_calls += 1
            if extra_calls == 2:
                return b"X"
            return real_read(descriptor, requested)

        reject_read("reader bytes beyond declared size", extra_eof)
        reject_read(
            "reader overlong chunk",
            lambda descriptor, requested: b"X" * (requested + 1),
        )
        reject_read(
            "reader non-bytes chunk",
            lambda descriptor, requested: bytearray(b"X"),
        )

        read_calls = 0

        def fatal_read(descriptor: int, requested: int) -> bytes:
            nonlocal read_calls
            read_calls += 1
            if read_calls == 1:
                raise OSError("injected exact-reader failure")
            return real_read(descriptor, requested)

        reject_read("reader fatal inspection failure", fatal_read)

        real_close = os.close

        def close_then_fail(descriptor: int) -> None:
            real_close(descriptor)
            raise OSError("injected descriptor-close failure")

        with patch.object(os, "close", side_effect=close_then_fail):
            require_rejected(
                lambda: _safe_bytes(target, "reader close failure"),
                label="reader close failure",
            )

        def primary_failure(descriptor: int, requested: int) -> bytes:
            del descriptor, requested
            raise OSError("injected primary read failure")

        try:
            with patch.object(os, "read", side_effect=primary_failure), \
                    patch.object(os, "close", side_effect=close_then_fail):
                _safe_bytes(target, "reader primary failure preservation")
        except VerificationError as exc:
            require("injected primary read failure" in str(exc)
                    and "descriptor close failed" not in str(exc),
                    "safe reader masked its primary failure during close")
        else:
            raise VerificationError(
                "safe reader accepted simultaneous read/close failures")

        real_fstat = os.fstat
        fstat_calls = 0

        def changed_descriptor(descriptor: int) -> os.stat_result:
            nonlocal fstat_calls
            fstat_calls += 1
            if fstat_calls == 2:
                return other.lstat()
            return real_fstat(descriptor)

        with patch.object(os, "fstat", side_effect=changed_descriptor):
            require_rejected(
                lambda: _safe_bytes(target, "reader descriptor mutation"),
                label="reader descriptor mutation",
            )

        name_changed = False

        def changed_name(descriptor: int, requested: int) -> bytes:
            nonlocal name_changed
            chunk = real_read(descriptor, requested)
            if not name_changed:
                os.replace(replacement, target)
                name_changed = True
            return chunk

        reject_read("reader pathname mutation", changed_name)


def _unsigned_snapshot_mutations(report: dict) -> None:
    snapshot = _repository_json(UNSIGNED_SNAPSHOT_PATH)
    _decode_unsigned_snapshot(report, snapshot)

    def reject_snapshot(label: str, mutate: Callable[[dict], None]) -> None:
        mutation = _mutated(snapshot)
        mutate(mutation)
        payload = dict(mutation)
        payload.pop("payload_sha256_without_self", None)
        mutation["payload_sha256_without_self"] = _canonical_sha(payload)
        require_rejected(
            lambda: _decode_unsigned_snapshot(report, mutation), label=label)

    reject_snapshot("unsigned snapshot missing entry", lambda value:
                    value["entries"].pop())
    reject_snapshot("unsigned snapshot duplicate entry", lambda value:
                    value["entries"].append(_mutated(value["entries"][-1])))
    reject_snapshot("unsigned snapshot malformed entry", lambda value:
                    value["entries"][0].pop("canonical_sha256"))
    reject_snapshot("unsigned snapshot oversized entry", lambda value:
                    value["entries"][0].update(size=MAX_JSON_BYTES + 1))
    reject_snapshot("unsigned snapshot invalid base64", lambda value:
                    value["entries"][0].update(raw_base64="%%%="))
    reject_snapshot("unsigned snapshot raw hash mismatch", lambda value:
                    value["entries"][0].update(raw_sha256="0" * 64))
    reject_snapshot("unsigned snapshot canonical digest mismatch", lambda value:
                    value["entries"][0].update(canonical_sha256="0" * 64))
    require_rejected(
        lambda: _strict_json_bytes(
            b'{"schema_version":1,"schema_version":1}',
            "duplicate-key unsigned snapshot"),
        label="unsigned snapshot duplicate JSON key")
    require_rejected(
        lambda: _strict_json_bytes(b'{"truncated":',
                                   "malformed unsigned snapshot"),
        label="unsigned snapshot malformed JSON")


def _expected_final_checkpoint_bindings(report: dict) -> list[dict]:
    artifact_index = {
        item["path"]: item["sha256"] for item in report["artifact_bindings"]
    }
    expected: list[dict] = []
    for path in FINAL_CHECKPOINT_PATHS:
        if path == "implementation_status.json":
            digest = report["unsigned_lifecycle_binding"]["sha256"]
        elif path in {"reviews/reviews.json", "reviews/finding-domains.json"}:
            digest = artifact_index[path]
        elif path == "evidence/p5-phase-7-integration.json":
            digest = EXPECTED_EVIDENCE_SHA256
        else:
            digest = _sha_path(path)
        expected.append({"path": path, "sha256": digest})
    return expected


def _synthetic_final_memo(report: dict, review_id: str) -> bytes:
    contract = report["future_final_review_contract"]
    attestation = {
        "schema_version": 2,
        "record_type": "P5-PHASE-7-FINAL-ATTESTATION-V2",
        "review_id": review_id,
        "role": FINAL_REVIEW_ROLES[review_id],
        "reviewer": FINAL_REVIEWERS[review_id],
        "deliverable_id": "P5A-INTEGRATION",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "checkpoint_bindings": _expected_final_checkpoint_bindings(report),
        "audited_finding_ids":
            list(contract["each_review_audits_all_finding_ids"]),
        "audited_source_ledgers":
            list(contract["required_closed_source_ledgers"]),
    }
    encoded = json.dumps(
        attestation, sort_keys=True, separators=(",", ":"),
        ensure_ascii=True, allow_nan=False)
    return (
        f"# Plan-5 Phase 7 final review: {review_id}\n\n"
        "- Outcome: **CLEAR**\n\n"
        f"P5-PHASE-7-FINAL-ATTESTATION-V2: {encoded}\n"
    ).encode("ascii")


def _parse_final_memo(report: dict, review_id: str, memo_path: str,
                      raw: bytes) -> dict:
    require(type(raw) is bytes and bool(raw),
            f"{review_id}: final memo bytes are empty or malformed")
    try:
        text = raw.decode("utf-8")
    except UnicodeError as exc:
        raise VerificationError(
            f"{review_id}: final memo is not UTF-8: {exc}") from exc
    require(text.count("- Outcome: **CLEAR**") == 1
            and "NOT CLEAR" not in text.upper(),
            f"{review_id}: final memo lacks an exact positive CLEAR outcome")
    prefix = "P5-PHASE-7-FINAL-ATTESTATION-V2: "
    lines = [line for line in text.splitlines() if line.startswith(prefix)]
    require(len(lines) == 1,
            f"{review_id}: final memo attestation count is not one")
    attestation = _strict_json_bytes(
        lines[0][len(prefix):].encode("ascii"),
        f"{review_id} final memo attestation")
    keys = {
        "schema_version", "record_type", "review_id", "role", "reviewer",
        "deliverable_id", "outcome", "counts", "checkpoint_bindings",
        "audited_finding_ids", "audited_source_ledgers",
    }
    contract = report["future_final_review_contract"]
    require(type(attestation) is dict and set(attestation) == keys
            and type(attestation["schema_version"]) is int
            and attestation["schema_version"] == 2
            and attestation["record_type"] ==
                "P5-PHASE-7-FINAL-ATTESTATION-V2"
            and attestation["review_id"] == review_id
            and attestation["role"] == FINAL_REVIEW_ROLES[review_id]
            and attestation["reviewer"] == FINAL_REVIEWERS[review_id]
            and attestation["deliverable_id"] == "P5A-INTEGRATION"
            and attestation["outcome"] == "clear"
            and attestation["counts"] == {
                "blockers": 0, "majors": 0, "minors": 0}
            and attestation["checkpoint_bindings"] ==
                _expected_final_checkpoint_bindings(report)
            and attestation["audited_finding_ids"] ==
                contract["each_review_audits_all_finding_ids"]
            and attestation["audited_source_ledgers"] ==
                contract["required_closed_source_ledgers"],
            f"{review_id}: final memo metadata/checkpoint/audit is inexact")
    return {
        "path": memo_path,
        "sha256": sha256(raw).hexdigest(),
        "attestation": attestation,
    }


def _validate_final_memo_pair(report: dict,
                              memo_bytes: list[bytes]) -> dict[str, dict]:
    require(type(memo_bytes) is list and len(memo_bytes) == 2
            and all(type(raw) is bytes for raw in memo_bytes)
            and memo_bytes[0] != memo_bytes[1],
            "final review memo bytes are missing or duplicated")
    return {
        review_id: _parse_final_memo(report, review_id, memo_path, raw)
        for review_id, memo_path, raw in zip(
            FINAL_REVIEW_IDS, FINAL_REVIEW_MEMOS, memo_bytes)
    }


def _final_transition_fixture(
    report: dict, reviews: dict, findings: dict, status: dict,
) -> tuple[dict, dict, dict, dict]:
    future_reviews = _mutated(reviews)
    future_findings = _mutated(findings)
    future_status = _mutated(status)
    contract = report["future_final_review_contract"]
    partition = contract["collective_close_partition"]
    all_findings = contract["each_review_audits_all_finding_ids"]
    for review_id in FINAL_REVIEW_IDS:
        role = FINAL_REVIEW_ROLES[review_id]
        future_reviews["reviews"].append({
            "id": review_id,
            "phase": 7,
            "role": role,
            "reviewer": FINAL_REVIEWERS[review_id],
            "outcome": "clear",
            "counts": {"blockers": 0, "majors": 0, "minors": 0},
            "reviewed_deliverables": ["P5A-INTEGRATION"],
            "findings": [],
            "closes": list(partition[review_id]),
        })
        future_findings["events"].append({
            "sequence": len(future_findings["events"]),
            "event": "mixed_closed",
            "phase": 7,
            "role": role,
            "reviewed_deliverables": ["P5A-INTEGRATION"],
            "review_id": review_id,
            "finding_ids": list(partition[review_id]),
            "disposition": "closed",
        })

    phase7 = next(row for row in future_status["deliverables"]
                  if row["id"] == "P5A-INTEGRATION")
    phase7.update({
        "state": "complete",
        "artifacts": EXPECTED_PHASE7_ARTIFACTS
            + list(FINAL_REVIEW_MEMOS) + [FINAL_AGGREGATE_PATH],
        "evidence": [FINAL_AGGREGATE_PATH],
        "review_ids": list(FINAL_REVIEW_IDS),
    })
    memo_attestations = _validate_final_memo_pair(
        report, [_synthetic_final_memo(report, review_id)
                 for review_id in FINAL_REVIEW_IDS])
    checkpoints = _expected_final_checkpoint_bindings(report)
    audit_domains = {
        review_id: {
            "finding_ids": list(all_findings),
            "source_ledgers": list(contract["required_closed_source_ledgers"]),
        } for review_id in FINAL_REVIEW_IDS
    }
    final_evidence = {
        "aggregate": {
            "schema_version": 1,
            "records": [{
                "deliverable_id": "P5A-INTEGRATION",
                "date": "2026-08-08",
                "result": "pass",
                "commands": [
                    {"command": "python p5_phase7_checks.py",
                     "result": "pass"},
                    {"command": "python -O p5_phase7_checks.py",
                     "result": "pass"},
                ],
                "review_ids": list(FINAL_REVIEW_IDS),
                "review_memos": [{
                    "review_id": review_id,
                    "path": memo_attestations[review_id]["path"],
                    "sha256": memo_attestations[review_id]["sha256"],
                } for review_id in FINAL_REVIEW_IDS],
                "checkpoint_bindings": checkpoints,
                "review_audit_domains": audit_domains,
            }],
        },
        "candidate_binding": {
            "path": "evidence/p5-phase-7-integration.json",
            "sha256": EXPECTED_EVIDENCE_SHA256,
        },
        "memo_attestations": memo_attestations,
        "source_ledger_close_partition": _mutated(
            contract["collective_source_ledger_close_partition"]),
    }
    return future_reviews, future_findings, future_status, final_evidence


def _load_live_final_transition_evidence(report: dict) -> dict:
    memo_attestations = _validate_final_memo_pair(report, [
        _safe_bytes(ROOT / memo_path, memo_path)
        for memo_path in FINAL_REVIEW_MEMOS
    ])
    return {
        "aggregate": _repository_json(FINAL_AGGREGATE_PATH),
        "candidate_binding": {
            "path": "evidence/p5-phase-7-integration.json",
            "sha256": EXPECTED_EVIDENCE_SHA256,
        },
        "memo_attestations": memo_attestations,
        "source_ledger_close_partition": _mutated(
            report["future_final_review_contract"]
                  ["collective_source_ledger_close_partition"]),
    }


def _validate_final_transition(
    report: dict, reviews: dict, findings: dict, status: dict,
    final_evidence: dict, *, live_filesystem: bool = False,
) -> None:
    require(type(final_evidence) is dict and set(final_evidence) == {
        "aggregate", "candidate_binding", "memo_attestations",
        "source_ledger_close_partition",
    }, "final-transition evidence has missing or extra fields")
    if live_filesystem:
        validate_status(
            status, review_data=reviews,
            evidence_overrides={
                FINAL_AGGREGATE_PATH: final_evidence["aggregate"]},
        )
    prerequisite_status = _mutated(status)
    prerequisite_phase7 = next(
        row for row in prerequisite_status["deliverables"]
        if row["id"] == "P5A-INTEGRATION")
    prerequisite_phase7.update({
        "state": "in_progress", "artifacts": list(EXPECTED_PHASE7_ARTIFACTS),
        "evidence": [], "review_ids": [], "waiver": None,
    })
    validate_status(prerequisite_status, check_files=False, review_data=reviews)
    review_index = validate_review_registry(reviews)
    validate_finding_domains(findings, reviews)
    contract = report["future_final_review_contract"]
    all_findings = contract["each_review_audits_all_finding_ids"]
    partition = contract["collective_close_partition"]
    attestations = final_evidence["memo_attestations"]
    require(type(attestations) is dict
            and list(attestations) == list(FINAL_REVIEW_IDS)
            and all(type(value) is dict for value in attestations.values()),
            "final review audit attestations are missing or reordered")
    require(len(all_findings) == len(set(all_findings)) == 34
            and all_findings[-13:] == list(REMEDIATION_FINDING_IDS),
            "final transition does not audit the exact 21+13 finding domain")
    require([review["id"] for review in reviews["reviews"][-2:]] ==
            list(FINAL_REVIEW_IDS),
            "final reviews are missing, duplicated, or reordered")
    bound_reviews = [review_index[review_id]
                     for review_id in FINAL_REVIEW_IDS]
    expected_checkpoints = _expected_final_checkpoint_bindings(report)
    for review, review_id, memo_path in zip(
        bound_reviews, FINAL_REVIEW_IDS, FINAL_REVIEW_MEMOS,
    ):
        attestation_record = attestations[review_id]
        expected_attestation = {
            "schema_version": 2,
            "record_type": "P5-PHASE-7-FINAL-ATTESTATION-V2",
            "review_id": review_id,
            "role": FINAL_REVIEW_ROLES[review_id],
            "reviewer": FINAL_REVIEWERS[review_id],
            "deliverable_id": "P5A-INTEGRATION",
            "outcome": "clear",
            "counts": {"blockers": 0, "majors": 0, "minors": 0},
            "checkpoint_bindings": expected_checkpoints,
            "audited_finding_ids": list(all_findings),
            "audited_source_ledgers": list(
                contract["required_closed_source_ledgers"]),
        }
        require(review == {
            "id": review_id,
            "phase": 7,
            "role": FINAL_REVIEW_ROLES[review_id],
            "reviewer": FINAL_REVIEWERS[review_id],
            "outcome": "clear",
            "counts": {"blockers": 0, "majors": 0, "minors": 0},
            "reviewed_deliverables": ["P5A-INTEGRATION"],
            "findings": [],
            "closes": partition[review_id],
        } and type(attestation_record) is dict
            and set(attestation_record) == {"path", "sha256", "attestation"}
            and attestation_record["path"] == memo_path
            and re.fullmatch(
                r"[0-9a-f]{64}", attestation_record["sha256"] or "")
                is not None
            and attestation_record["attestation"] == expected_attestation,
                f"{review_id}: final clear review/audit attestation is inexact")
    require(len({review["reviewer"] for review in bound_reviews}) == 2
            and {review["role"] for review in bound_reviews} ==
                {"mathematics_scope", "engineering"},
            "final reviews are not independent math/engineering reviews")

    events = findings["events"][-2:]
    require([event["review_id"] for event in events] == list(FINAL_REVIEW_IDS),
            "final finding events are missing, duplicated, or reordered")
    closed: list[str] = []
    for event, review_id in zip(events, FINAL_REVIEW_IDS):
        require(event == {
                    "sequence": findings["events"].index(event),
                    "event": "mixed_closed", "phase": 7,
                    "role": FINAL_REVIEW_ROLES[review_id],
                    "reviewed_deliverables": ["P5A-INTEGRATION"],
                    "review_id": review_id,
                    "finding_ids": partition[review_id],
                    "disposition": "closed",
                }
                and event["finding_ids"] == review_index[review_id]["closes"],
                f"{review_id}: final legacy close is not review-exact")
        closed.extend(event["finding_ids"])
    require(closed == (partition[FINAL_REVIEW_IDS[0]]
                       + partition[FINAL_REVIEW_IDS[1]])
            and len(closed) == len(set(closed)) == 34
            and set(closed) == set(all_findings),
            "final reviews do not close the exact source+remediation union")

    source_partition = final_evidence["source_ledger_close_partition"]
    require(type(source_partition) is dict
            and list(source_partition) == list(FINAL_REVIEW_IDS)
            and all(type(value) is list for value in source_partition.values())
            and source_partition ==
            contract["collective_source_ledger_close_partition"],
            "final evidence changed the source-ledger close partition")
    ledger_findings = {
        ledger["review_id"]: set(ledger["finding_ids"])
        for ledger in report["source_review_ledgers"]
    }
    for review_id in FINAL_REVIEW_IDS:
        review_closed = set(partition[review_id])
        require(source_partition[review_id] == [
            ledger_id for ledger_id in contract["required_closed_source_ledgers"]
            if ledger_findings[ledger_id] <= review_closed
        ], f"{review_id}: source-ledger close evidence is not finding-bound")
    require(sorted(source_partition[FINAL_REVIEW_IDS[0]]
                   + source_partition[FINAL_REVIEW_IDS[1]]) ==
            sorted(contract["required_closed_source_ledgers"]),
            "final transition omits a required source review ledger")

    rows = {row["id"]: row for row in status["deliverables"]}
    phase7 = rows["P5A-INTEGRATION"]
    require(all(rows[row_id]["state"] == "complete" for row_id in (
        "P5A-REGISTRY", "P5A-SYMMETRY", "P5A-PROP-SIGNATURE",
        "P5A-TRANSITION-PRESENTATION", "P5A-SYNDROME-CENSUS",
        "P5A-DIAGRAM-MATROID", "P5A-CLASSIFICATION-ASSEMBLIES",
    )), "simulated Phase-7 completion lost a completed prerequisite")
    require(phase7 == {
        "id": "P5A-INTEGRATION", "phase": 7, "required": True,
        "state": "complete",
        "artifacts": EXPECTED_PHASE7_ARTIFACTS
            + list(FINAL_REVIEW_MEMOS) + [FINAL_AGGREGATE_PATH],
        "acceptance": ["python p5_phase7_checks.py",
                       "python -O p5_phase7_checks.py"],
        "evidence": [FINAL_AGGREGATE_PATH],
        "review_ids": list(FINAL_REVIEW_IDS), "waiver": None,
    }, "simulated final Phase-7 status is not exact")
    aggregate_index = validate_evidence_registry(
        final_evidence["aggregate"], FINAL_AGGREGATE_PATH)
    require(list(aggregate_index) == ["P5A-INTEGRATION"],
            "final aggregate evidence has the wrong deliverable domain")
    record = aggregate_index["P5A-INTEGRATION"]
    expected_memos = [{
        "review_id": review_id,
        "path": attestations[review_id]["path"],
        "sha256": attestations[review_id]["sha256"],
    } for review_id in FINAL_REVIEW_IDS]
    expected_audits = {
        review_id: {
            "finding_ids": list(all_findings),
            "source_ledgers": list(
                contract["required_closed_source_ledgers"]),
        } for review_id in FINAL_REVIEW_IDS
    }
    require(record == {
        "deliverable_id": "P5A-INTEGRATION",
        "date": "2026-08-08", "result": "pass",
        "commands": [
            {"command": "python p5_phase7_checks.py", "result": "pass"},
            {"command": "python -O p5_phase7_checks.py", "result": "pass"},
        ],
        "review_ids": list(FINAL_REVIEW_IDS),
        "review_memos": expected_memos,
        "checkpoint_bindings": expected_checkpoints,
        "review_audit_domains": expected_audits,
    } and record["review_ids"] == phase7["review_ids"]
        and final_evidence["candidate_binding"] == {
            "path": "evidence/p5-phase-7-integration.json",
            "sha256": EXPECTED_EVIDENCE_SHA256,
        },
            "final aggregate is not bound to the exact gate/reviews/candidate")


def _final_transition_mutations(
    report: dict, taxonomy: dict, historical: dict, reviews: dict,
    findings: dict, status: dict,
) -> None:
    def mutate_memo(raw: bytes, mutate: Callable[[dict], None]) -> bytes:
        text_value = raw.decode("ascii")
        prefix = "P5-PHASE-7-FINAL-ATTESTATION-V2: "
        lines = text_value.splitlines()
        position = next(index for index, line in enumerate(lines)
                        if line.startswith(prefix))
        attestation = json.loads(lines[position][len(prefix):])
        mutate(attestation)
        lines[position] = prefix + json.dumps(
            attestation, sort_keys=True, separators=(",", ":"),
            ensure_ascii=True, allow_nan=False)
        return ("\n".join(lines) + "\n").encode("ascii")

    memo_pair = [_synthetic_final_memo(report, review_id)
                 for review_id in FINAL_REVIEW_IDS]
    _validate_final_memo_pair(report, memo_pair)

    def reject_memo(label: str, values: list[bytes]) -> None:
        require_rejected(
            lambda: _validate_final_memo_pair(report, values), label=label)

    not_clear = list(memo_pair)
    not_clear[0] = not_clear[0].replace(
        b"- Outcome: **CLEAR**", b"- Outcome: **NOT CLEAR**")
    reject_memo("final memo NOT CLEAR substring", not_clear)
    reject_memo("duplicate final memo bytes", [memo_pair[0], memo_pair[0]])
    for label, mutation in (
        ("final memo wrong role",
         lambda value: value.update(role="engineering")),
        ("final memo wrong reviewer",
         lambda value: value.update(reviewer="/root/forged")),
        ("final memo nonzero counts",
         lambda value: value["counts"].update(majors=1)),
        ("final memo missing checkpoint",
         lambda value: value["checkpoint_bindings"].pop()),
        ("final memo forged checkpoint",
         lambda value: value["checkpoint_bindings"][0].update(
             sha256="0" * 64)),
        ("final memo missing audit ID",
         lambda value: value["audited_finding_ids"].pop()),
    ):
        values = list(memo_pair)
        values[0] = mutate_memo(values[0], mutation)
        reject_memo(label, values)

    values = _final_transition_fixture(report, reviews, findings, status)
    formulations = _repository_json(FORMULATIONS_PATH)
    _validate_completed_phase7_successor(
        report, formulations, taxonomy, historical, *values)
    require_rejected(
        lambda: validate_phase7_report(
            report, taxonomy, historical, values[0], values[1], values[2]),
        label="exact final transition accepted as unsigned checkpoint",
    )

    def reject(label: str, mutate: Callable[[dict, dict, dict, dict], None]) -> None:
        fixture = tuple(_mutated(item) for item in
                        _final_transition_fixture(
                            report, reviews, findings, status))
        mutate(*fixture)
        require_rejected(
            lambda: _validate_final_transition(report, *fixture), label=label)

    def reject_prefix(
        label: str, mutate: Callable[[dict, dict, dict, dict], None],
    ) -> None:
        fixture = tuple(_mutated(item) for item in
                        _final_transition_fixture(
                            report, reviews, findings, status))
        mutate(*fixture)
        require_rejected(
            lambda: _validate_completed_phase7_successor(
                report, formulations, taxonomy, historical, *fixture),
            label=label)

    def extra_review_records() -> list[dict]:
        return [
            {
                "id": "P5A-P7-ENG-98", "phase": 7,
                "role": "engineering",
                "reviewer": "/root/phase7_exact_prefix_probe_open",
                "outcome": "not_clear",
                "counts": {"blockers": 0, "majors": 1, "minors": 0},
                "reviewed_deliverables": ["P5A-INTEGRATION"],
                "findings": ["P5A7-ENG-098"], "closes": [],
            },
            {
                "id": "P5A-P7-ENG-99", "phase": 7,
                "role": "engineering",
                "reviewer": "/root/phase7_exact_prefix_probe_close",
                "outcome": "clear",
                "counts": {"blockers": 0, "majors": 0, "minors": 0},
                "reviewed_deliverables": ["P5A-INTEGRATION"],
                "findings": [], "closes": ["P5A7-ENG-098"],
            },
        ]

    def extra_finding_events() -> list[dict]:
        return [
            {
                "sequence": -1, "event": "opened", "phase": 7,
                "role": "engineering",
                "reviewed_deliverables": ["P5A-INTEGRATION"],
                "review_id": "P5A-P7-ENG-98",
                "finding_ids": ["P5A7-ENG-098"],
                "disposition": "open",
            },
            {
                "sequence": -1, "event": "closed", "phase": 7,
                "role": "engineering",
                "reviewed_deliverables": ["P5A-INTEGRATION"],
                "review_id": "P5A-P7-ENG-99",
                "finding_ids": ["P5A7-ENG-098"],
                "disposition": "closed",
            },
        ]

    def renumber(finding_registry: dict) -> None:
        for sequence, event in enumerate(finding_registry["events"]):
            event["sequence"] = sequence

    def benign_cycle(r: dict, f: dict, s: dict, _: dict) -> None:
        r["reviews"][-2:-2] = extra_review_records()
        f["events"][-2:-2] = extra_finding_events()
        renumber(f)
        s["goal"] += " Exact-prefix probe."

    benign_fixture = tuple(_mutated(item) for item in
                           _final_transition_fixture(
                               report, reviews, findings, status))
    benign_cycle(*benign_fixture)
    _validate_phase7_content(
        report, formulations, taxonomy, historical,
        benign_fixture[0], benign_fixture[1], benign_fixture[2],
        allow_final=True, frozen_checkpoint=True)
    _validate_final_transition(report, *benign_fixture)
    require_rejected(
        lambda: _validate_completed_phase7_successor(
            report, formulations, taxonomy, historical, *benign_fixture),
        label="changed unsigned prefix with benign review/finding cycle")
    reject_prefix("independent unsigned review insertion", lambda r, *_:
                  r["reviews"].__setitem__(
                      slice(-2, -2), [extra_review_records()[0]]))
    reject_prefix("independent unsigned finding insertion", lambda r, f, *_:
                  (f["events"].__setitem__(
                      slice(-2, -2), [extra_finding_events()[0]]),
                   renumber(f)))
    reject_prefix("independent unsigned status goal change", lambda r, f, s, e:
                  s.update(goal=s["goal"] + " Changed but valid."))
    reject_prefix("changed earlier unsigned review row", lambda r, *_:
                  r["reviews"][0].update(
                      reviewer=r["reviews"][0]["reviewer"] + "-changed"))
    reject_prefix("changed earlier unsigned finding event", lambda r, f, *_:
                  f["events"][0].update(role="engineering"))
    reject_prefix("changed earlier unsigned status row", lambda r, f, s, e:
                  s["deliverables"][0].update(required=False))
    reject_prefix("unexpected unsigned review-prefix removal", lambda r, *_:
                  r["reviews"].pop(0))
    reject_prefix("unexpected unsigned finding-prefix removal", lambda r, f, *_:
                  (f["events"].pop(0), renumber(f)))
    reject_prefix("unexpected unsigned status-prefix removal", lambda r, f, s, e:
                  s["deliverables"].pop(0))

    reject("final transition missing close event", lambda r, f, *_:
           f["events"].pop())
    reject("final transition duplicated close event", lambda r, f, *_:
           f["events"].append(_mutated(f["events"][-1])))
    reject("final transition reordered reviews", lambda r, *_:
           r["reviews"].__setitem__(slice(-2, None),
                                    reversed(r["reviews"][-2:])))
    reject("final transition reordered status reviews", lambda r, f, s, e:
           s["deliverables"][-1]["review_ids"].reverse())
    reject("final transition reordered evidence reviews", lambda r, f, s, e:
           e["aggregate"]["records"][0]["review_ids"].reverse())
    reject("final transition overlapping finding partitions", lambda r, f, s, e:
           (r["reviews"][-1]["closes"].append("R1-B1"),
            f["events"][-1]["finding_ids"].append("R1-B1")))
    reject("final transition missing audit finding", lambda r, f, s, e:
           e["memo_attestations"][FINAL_REVIEW_IDS[0]]["attestation"]
            ["audited_finding_ids"].pop())
    reject("final transition duplicate audit finding", lambda r, f, s, e:
           e["memo_attestations"][FINAL_REVIEW_IDS[1]]["attestation"]
            ["audited_finding_ids"].append("R1-B1"))
    reject("final transition same reviewer", lambda r, *_:
           r["reviews"][-1].update(reviewer=r["reviews"][-2]["reviewer"]))
    reject("final memo/registry reviewer mismatch", lambda r, *_:
           r["reviews"][-2].update(reviewer="/root/registry_mismatch"))
    reject("final transition wrong role", lambda r, f, *_:
           (r["reviews"][-1].update(role="mathematics_scope"),
            f["events"][-1].update(role="mathematics_scope")))
    reject("final transition nonzero counts", lambda r, *_:
           r["reviews"][-1]["counts"].update(minors=1))
    reject("final transition legacy-only close", lambda r, f, *_:
           f["events"][-1].update(event="legacy_closed"))
    reject("final transition missing source ledger", lambda r, f, s, e:
           e["source_ledger_close_partition"][FINAL_REVIEW_IDS[0]].remove(
               "P5-R3"))
    reject("final aggregate forged memo hash", lambda r, f, s, e:
           e["aggregate"]["records"][0]["review_memos"][0].update(
               sha256="0" * 64))
    reject("final aggregate missing checkpoint", lambda r, f, s, e:
           e["aggregate"]["records"][0]["checkpoint_bindings"].pop())
    reject("final boolean prerequisite phase", lambda r, f, s, e:
           next(row for row in s["deliverables"]
                if row["id"] == "P5A-SYMMETRY").update(phase=True))
    reject("final erased prerequisite evidence", lambda r, f, s, e:
           next(row for row in s["deliverables"]
                if row["id"] == "P5A-CLASSIFICATION-ASSEMBLIES").update(
                    evidence=[]))
    reject("final erased prerequisite review IDs", lambda r, f, s, e:
           next(row for row in s["deliverables"]
                if row["id"] == "P5A-PROP-SIGNATURE").update(review_ids=[]))
    reject("final duplicate prerequisite deliverable", lambda r, f, s, e:
           s["deliverables"].append(_mutated(s["deliverables"][0])))
    reject("final transition missing aggregate evidence", lambda r, f, s, e:
           s["deliverables"][-1].update(evidence=[]))


def _hostile_mutations(report: dict, taxonomy: dict, historical: dict,
                       reviews: dict, findings: dict, status: dict) -> None:
    def reject(label: str, mutate: Callable[[dict, dict, dict, dict, dict, dict], None]) -> None:
        values = tuple(_mutated(item) for item in
                       (report, taxonomy, historical, reviews, findings, status))
        mutate(*values)
        payload = dict(values[0])
        payload.pop("payload_sha256_without_self", None)
        values[0]["payload_sha256_without_self"] = _canonical_sha(payload)
        require_rejected(
            lambda: validate_frozen_unsigned_phase7_report(*values),
            label=label)

    reject("missing mandatory registration", lambda r, *_:
           r["registrations"].pop(next(i for i, item in enumerate(r["registrations"])
                                        if item["row_id"] ==
                                        "RR-P5-QUANTUM-FUNCTIONALS")))
    reject("registration with theorem status", lambda r, *_:
           r["registrations"][0].update(status="THM"))
    reject("registration with missing dependency", lambda r, *_:
           r["registrations"][0].update(dependencies=[]))
    reject("registration with erased nonclaims", lambda r, *_:
           r["registrations"][0].update(nonclaims=[]))
    reject("reordered taxonomy rows", lambda r, t, *_:
           t["normative_rows"].__setitem__(slice(0, 2),
                                           reversed(t["normative_rows"][:2])))
    reject("OPEN attempt without terminal", lambda r, t, *_:
           next(row for row in t["normative_rows"]
                if row["role"] == "attempt").update(status="OPEN"))
    reject("promoted maximal rational endpoint", lambda r, t, *_:
           next(row for row in t["normative_rows"]
                if row["id"] == "P5-GLOBAL-STRASSEN-CLASSIFICATION").update(
                    status="THM"))
    reject("bad signed-deferral review", lambda r, t, h, rv, *_:
           next(row for row in t["normative_rows"]
                if row["id"] == "RR-P7-Z4-HULL")["deferral"].update(
                    reviewer_ids=["FAKE-MATH", "FAKE-ENG"]))
    reject("dangling historical thread", lambda r, t, h, *_:
           h["threads"][0].update(disposition="RR-DOES-NOT-EXIST"))
    reject("stale historical anchor", lambda r, t, h, *_:
           h["threads"][0].update(anchor_text="mutated source anchor"))
    reject("missing source-review disposition", lambda r, *_:
           r["source_review_ledgers"][0]["dispositions"].pop())
    reject("forged source finding", lambda r, *_:
           r["source_review_ledgers"][0]["finding_ids"].append("R1-FORGED"))
    reject("reviewer not auditing full source set", lambda r, *_:
           r["future_final_review_contract"]
            ["each_review_audits_all_finding_ids"].pop())
    reject("overlapping collective source closes", lambda r, *_:
           r["future_final_review_contract"]["collective_close_partition"]
            [FINAL_REVIEW_IDS[1]].append("R1-B1"))
    reject("phase complete before final reviews", lambda r, t, h, rv, f, s:
           next(row for row in s["deliverables"]
                if row["id"] == "P5A-INTEGRATION").update(state="complete"))
    reject("invented final review record", lambda r, t, h, rv, *_:
           rv["reviews"].append({
               "id": FINAL_REVIEW_IDS[0], "phase": 7,
               "role": "mathematics_scope", "reviewer": "/root/forged",
               "outcome": "clear",
               "counts": {"blockers": 0, "majors": 0, "minors": 0},
               "reviewed_deliverables": ["P5A-INTEGRATION"],
               "findings": [], "closes": [],
           }))
    reject("finding close before review", lambda r, t, h, rv, f, s:
           f["events"].append({
               "sequence": len(f["events"]), "event": "closed", "phase": 7,
               "role": "engineering", "reviewed_deliverables":
                   ["P5A-INTEGRATION"], "review_id": FINAL_REVIEW_IDS[1],
               "finding_ids": ["R2-3"], "disposition": "closed",
           }))
    reject("missing integration coverage branch", lambda r, *_:
           r["integration_coverage_ledgers"][2]["branches"].pop())
    reject("inconclusive branch without cap", lambda r, *_:
           r["integration_coverage_ledgers"][0]["branches"][0].update(cap=None))
    reject("inconclusive branch without frontier", lambda r, *_:
           r["integration_coverage_ledgers"][0]["branches"][0].update(
               unexplored=[]))
    reject("altered artifact digest", lambda r, *_:
           r["artifact_bindings"][0].update(sha256="0" * 64))
    reject("boolean schema version", lambda r, *_:
           r.update(schema_version=True))
    reject("missing Phase-7 manifest artifact", lambda r, t, h, rv, f, s:
           next(row for row in s["deliverables"]
                if row["id"] == "P5A-INTEGRATION")["artifacts"].remove(
                    "verify_all.py"))
    reject("boolean prerequisite phase", lambda r, t, h, rv, f, s:
           next(row for row in s["deliverables"]
                if row["id"] == "P5A-SYMMETRY").update(phase=True))
    reject("erased prerequisite evidence", lambda r, t, h, rv, f, s:
           next(row for row in s["deliverables"]
                if row["id"] == "P5A-CLASSIFICATION-ASSEMBLIES").update(
                    evidence=[]))
    reject("erased prerequisite review IDs", lambda r, t, h, rv, f, s:
           next(row for row in s["deliverables"]
                if row["id"] == "P5A-PROP-SIGNATURE").update(review_ids=[]))
    reject("duplicate prerequisite deliverable", lambda r, t, h, rv, f, s:
           s["deliverables"].append(_mutated(s["deliverables"][0])))
    bad_self_hash = _mutated(report)
    bad_self_hash["payload_sha256_without_self"] = "0" * 64
    require_rejected(
        lambda: validate_frozen_unsigned_phase7_report(
            bad_self_hash, taxonomy, historical, reviews, findings, status),
        label="forged report self hash",
    )
    _safe_reader_mutations()
    _unsigned_snapshot_mutations(report)
    formulations = _repository_json(FORMULATIONS_PATH)
    _validate_structured_formulations(formulations, taxonomy)
    for label, mutate in (
        ("structured formulation missing row", lambda value:
            value["records"].pop()),
        ("structured formulation missing branch", lambda value:
            next(record for record in value["records"]
                 if record["row_id"] ==
                    "RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION/"
                    "U2-GF2-EXACT-ATTEMPT")["branches"].pop()),
        ("structured formulation missing required field", lambda value:
            value["records"][0]["branches"][0]["input_schema"]
                 ["required"].pop()),
        ("structured formulation generic context", lambda value:
            value["contexts"]["CTX-QUANTUM-C"].update(
                base_ring="arbitrary base")),
        ("structured formulation mismatched branch", lambda value:
            value["records"][0]["branches"][0].update(
                branch_id="FORMULATION")),
        ("structured formulation promise-only kind", lambda value:
            value["records"][0].update(specification_kind="promise")),
        ("structured formulation erased sources", lambda value:
            value["records"][0].update(source_ids=[])),
        ("structured formulation malformed field type", lambda value:
            value["records"][0]["branches"][0]["input_schema"]
                 ["fields"][0].update(json_type="number")),
    ):
        mutation = _mutated(formulations)
        mutate(mutation)
        payload = dict(mutation)
        payload.pop("payload_sha256_without_self", None)
        mutation["payload_sha256_without_self"] = _canonical_sha(payload)
        require_rejected(
            lambda mutation=mutation:
                _validate_structured_formulations(mutation, taxonomy),
            label=label)

    def branch(value: dict, row_id: str, branch_id: str) -> dict:
        record = next(item for item in value["records"]
                      if item["row_id"] == row_id)
        return next(item for item in record["branches"]
                    if item["branch_id"] == branch_id)

    def field(value: dict, row_id: str, branch_id: str,
              field_name: str) -> dict:
        selected = branch(value, row_id, branch_id)
        return next(item for item in selected["input_schema"]["fields"]
                    if item["name"] == field_name)

    def invariant(value: dict, branch_id: str, invariant_id: str) -> dict:
        selected = branch(
            value, "RR-P5-MODULE-LIFTS/FORMULATION", branch_id)
        return next(item for item in selected["invariants"]
                    if item["id"] == invariant_id)

    for label, mutate in (
        ("quantum functional exponent mutation", lambda value:
            field(value, "RR-P5-QUANTUM-FUNCTIONALS", "FORMULATION",
                  "functional_equations")["constraints"].__setitem__(
                      2, "F_theta(t)=E_theta(t)")),
        ("quantum sampled-domain substitution", lambda value:
            field(value, "RR-P5-QUANTUM-FUNCTIONALS", "FORMULATION",
                  "admissible_domain")["constraints"].__setitem__(
                      2, "sampled marginal records suffice")),
        ("quantum generic algebraicity certificate", lambda value:
            field(value, "RR-P5-QUANTUM-FUNCTIONALS", "FORMULATION",
                  "functional_certificate").update(
                      math_type="GenericAlgebraicityCertificate")),
        ("module even-denominator reduction", lambda value:
            field(value, "RR-P5-MODULE-LIFTS/FORMULATION",
                  "RATIONAL-LIFT-FORMULATION", "rational_actions")
                ["constraints"].__setitem__(
                    1, "every entry permits an even denominator")),
        ("rational module missing declared source action", lambda value:
            branch(value, "RR-P5-MODULE-LIFTS/FORMULATION",
                   "RATIONAL-LIFT-FORMULATION")["input_schema"]["required"]
                .remove("source_actions_mod2")),
        ("rational module missing declared source map", lambda value:
            branch(value, "RR-P5-MODULE-LIFTS/FORMULATION",
                   "RATIONAL-LIFT-FORMULATION")["input_schema"]["required"]
                .remove("source_chain_maps_mod2")),
        ("rational unrelated GF2 action substitution", lambda value:
            field(value, "RR-P5-MODULE-LIFTS/FORMULATION",
                  "RATIONAL-LIFT-FORMULATION", "source_actions_mod2")
                ["constraints"].__setitem__(
                    3, "use unrelated S-TANGENT action data")),
        ("rational unrelated GF2 map substitution", lambda value:
            field(value, "RR-P5-MODULE-LIFTS/FORMULATION",
                  "RATIONAL-LIFT-FORMULATION", "source_chain_maps_mod2")
                ["constraints"].__setitem__(
                    2, "use caller-selected GF2 maps without entry checks")),
        ("rational mismatched reduced action operand", lambda value:
            invariant(value, "RATIONAL-LIFT-FORMULATION", "MODQ-004")
                ["operands"].__setitem__(
                    1, "unrelated_actions_mod2[M,g]*phi_M")),
        ("rational mismatched reduced map operand", lambda value:
            invariant(value, "RATIONAL-LIFT-FORMULATION", "MODQ-005")
                ["operands"].__setitem__(
                    1, "unrelated_chain_maps_mod2[f]*phi_source(f)")),
        ("rational invertible nonintertwining reduction", lambda value:
            field(value, "RR-P5-MODULE-LIFTS/FORMULATION",
                  "RATIONAL-LIFT-FORMULATION", "reduction_isomorphisms")
                ["constraints"].__setitem__(
                    1, "invertibility alone suffices; action squares omitted")),
        ("integral module missing declared source action", lambda value:
            branch(value, "RR-P5-MODULE-LIFTS/FORMULATION",
                   "INTEGRAL-LIFT-FORMULATION")["input_schema"]["required"]
                .remove("source_actions_mod2")),
        ("integral module missing declared source map", lambda value:
            branch(value, "RR-P5-MODULE-LIFTS/FORMULATION",
                   "INTEGRAL-LIFT-FORMULATION")["input_schema"]["required"]
                .remove("source_chain_maps_mod2")),
        ("integral unrelated GF2 action substitution", lambda value:
            field(value, "RR-P5-MODULE-LIFTS/FORMULATION",
                  "INTEGRAL-LIFT-FORMULATION", "source_actions_mod2")
                ["constraints"].__setitem__(
                    3, "use unrelated GF2 action matrices")),
        ("integral unrelated GF2 map substitution", lambda value:
            field(value, "RR-P5-MODULE-LIFTS/FORMULATION",
                  "INTEGRAL-LIFT-FORMULATION", "source_chain_maps_mod2")
                ["constraints"].__setitem__(
                    2, "use unrelated GF2 source-chain maps")),
        ("integral mismatched reduced action operand", lambda value:
            invariant(value, "INTEGRAL-LIFT-FORMULATION", "MODZ-003")
                ["operands"].__setitem__(
                    1, "unrelated_actions_mod2[M,g]*phi_M")),
        ("integral mismatched reduced map operand", lambda value:
            invariant(value, "INTEGRAL-LIFT-FORMULATION", "MODZ-005")
                ["operands"].__setitem__(
                    1, "unrelated_chain_maps_mod2[f]*phi_source(f)")),
        ("integral invertible nonintertwining reduction", lambda value:
            field(value, "RR-P5-MODULE-LIFTS/FORMULATION",
                  "INTEGRAL-LIFT-FORMULATION", "reduction_isomorphisms")
                ["constraints"].__setitem__(
                    2, "every phi_M is invertible; intertwining is omitted")),
        ("module schema tangent residue", lambda value:
            value["contexts"]["CTX-MODULE-Z"].update(
                support_locus="five modules plus tangent:23")),
        ("module tangent/H nonclaim removed", lambda value:
            next(record for record in value["records"]
                 if record["row_id"] ==
                    "RR-P5-MODULE-LIFTS/FORMULATION")["nonclaims"].pop(2)),
        ("analytical W6 parity-only cardinality", lambda value:
            field(value,
                  "RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION/"
                  "U2-GF2-EXACT-ATTEMPT", "W6",
                  "exact_cardinality_equation")["constraints"].__setitem__(
                      0, "constant sum_{i=1}^1000 x_i=0 over Z subset Q")),
        ("analytical missing carry bijection", lambda value:
            field(value,
                  "RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION/"
                  "U2-GF2-EXACT-ATTEMPT", "W6", "gf2_bridge")
                ["constraints"].__setitem__(
                    0, "GF(2) parity holds without a carry witness")),
        ("Vassiliev quotient gains 1T", lambda value:
            field(value, "RR-P5-VASSILIEV-WEIGHT-SYSTEMS",
                  "FORMULATION", "relation_matrices")["constraints"]
                .__setitem__(2, "contains a 1T row killing D1")),
        ("Vassiliev one-chord value erased", lambda value:
            field(value, "RR-P5-VASSILIEV-WEIGHT-SYSTEMS",
                  "FORMULATION", "one_chord_convention_witness")
                ["constraints"].__setitem__(1, "proves W_raw(D1)=0")),
    ):
        mutation = _mutated(formulations)
        mutate(mutation)
        mutated_index = {record["row_id"]: record
                         for record in mutation["records"]}
        require_rejected(
            lambda mutation=mutation, mutated_index=mutated_index:
                _validate_round3_math_semantics(
                    mutated_index, mutation["contexts"]),
            label=label)
    _final_transition_mutations(
        report, taxonomy, historical, reviews, findings, status)
    predecessor = _repository_json(REVIEWED_SOURCE_BINDING_PATH)
    for label, mutate in (
        ("missing predecessor gate binding", lambda value:
            value["sources"].pop()),
        ("reordered predecessor gate bindings", lambda value:
            value["sources"].reverse()),
        ("forged predecessor gate hash", lambda value:
            value["sources"][0].update(sha256="0" * 64)),
    ):
        mutation = _mutated(predecessor)
        mutate(mutation)
        require_rejected(
            lambda mutation=mutation:
                _validate_reviewed_source_bindings(mutation),
            label=label,
        )


def _unsigned_checkpoint_fixture(
    reviews: dict, findings: dict, status: dict,
) -> tuple[dict, dict, dict]:
    unsigned_reviews = _mutated(reviews)
    unsigned_reviews["reviews"] = [
        review for review in unsigned_reviews["reviews"]
        if review["id"] not in FINAL_REVIEW_IDS
    ]
    unsigned_findings = _mutated(findings)
    unsigned_findings["events"] = [
        event for event in unsigned_findings["events"]
        if event["review_id"] not in FINAL_REVIEW_IDS
    ]
    for sequence, event in enumerate(unsigned_findings["events"]):
        event["sequence"] = sequence
    unsigned_status = _mutated(status)
    phase7 = next(row for row in unsigned_status["deliverables"]
                  if row["id"] == "P5A-INTEGRATION")
    phase7.update({
        "state": "in_progress",
        "artifacts": list(EXPECTED_PHASE7_ARTIFACTS),
        "evidence": [], "review_ids": [], "waiver": None,
    })
    return unsigned_reviews, unsigned_findings, unsigned_status


def main() -> None:
    raw = _safe_bytes(
        ROOT / "evidence/p5-phase-7-integration.json",
        "Phase-7 integration evidence")
    require(sha256(raw).hexdigest() == EXPECTED_EVIDENCE_SHA256,
            "Phase-7 integration evidence differs from its canonical SHA256")
    report = _strict_json_bytes(raw, "Phase-7 integration evidence")
    taxonomy = validate_live_phase7_successor()
    historical = _repository_json("historical_threads.json")
    reviews = _repository_json("reviews/reviews.json")
    findings = _repository_json("reviews/finding-domains.json")
    status = _repository_json("implementation_status.json")
    unsigned_reviews, unsigned_findings, unsigned_status = \
        _unsigned_checkpoint_fixture(reviews, findings, status)
    validate_frozen_unsigned_phase7_report(
        report, taxonomy, historical, unsigned_reviews, unsigned_findings,
        unsigned_status)
    print("phase7 registration formulations and nonclaims [ok]")
    print("phase7 global taxonomy terminal and parent resolution [ok]")
    print("phase7 historical threads and cited reviews [ok]")
    print("phase7 source review disposition and unsigned lifecycle [ok]")
    _hostile_mutations(
        report, taxonomy, historical, unsigned_reviews, unsigned_findings,
        unsigned_status)
    print("phase7 hostile schema and mutation fixtures [ok]")
    print("phase7 optimization-independent checks [ok]")
    print("P5 PHASE 7 CHECKS PASS")


if __name__ == "__main__":
    main()
