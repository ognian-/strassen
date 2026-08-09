#!/usr/bin/env python3
"""Optimization-safe acceptance gates for Plan-5 Phase 5."""

from __future__ import annotations

import ast
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import subprocess
from tempfile import TemporaryDirectory
from unittest.mock import patch

import matroid_polynomial as matroid_module
import validate_claims as claims_module
from brent import naive_decomposition, strassen_decomposition
from exact_linalg import BaseRing, Q
from gadget_prop import IMPLEMENTED_REWRITE_KINDS
from matroid_polynomial import (
    AMBIENT_DIMENSION,
    F7_QUOTIENT_COORDINATES,
    F7_REPRESENTATIVES,
    GREENE_BRANCHES,
    GREENE_CAP_CONTRACT,
    MATROID_FAMILY,
    MAX_SYZYGY_FIXTURE_BYTES,
    MAX_SYZYGY_JSON_DEPTH,
    MAX_SYZYGY_JSON_INTEGER_DIGITS,
    MAX_SYZYGY_JSON_NODES,
    ORBIT_CAP_CONTRACT,
    ORBIT_CHARACTER_CAP,
    PINNED_SYZYGY_SHA256,
    TAIT_BRANCHES,
    GF2ColumnMatroid,
    MatroidPolynomialError,
    canonical_json_bytes,
    deterministic_minor_search,
    epsilon_matroid,
    phase5_matroid_payloads,
    _load_pinned_short_fixture,
    verify_f7_minor_certificate,
)
from tensor_scheme import Decomposition, RankOneTerm, TensorSpace
from validate_claims import (
    MAX_PREREQUISITE_CERTIFICATE_BYTES,
    MAX_PREREQUISITE_JSON_DEPTH,
    MAX_PREREQUISITE_JSON_INTEGER_DIGITS,
    MAX_PREREQUISITE_JSON_NODES,
    MAX_PREREQUISITE_TERMINAL_RECORD_BYTES,
    PLAN5_CONSTRUCTOR_CAP_CONTRACT,
    PLAN5_GREENE_CAP_CONTRACT,
    PLAN5_ORBIT_CAP_CONTRACT,
    _strict_json_document,
    validate_finding_domains,
    validate_historical_threads,
    validate_registry,
    validate_registry_taxonomy,
    validate_review_registry,
    validate_status,
    validate_taxonomy_deferrals,
)
from p5_phase7_checks import (
    EXPECTED_NORMATIVE_ROWS_SHA256 as PHASE7_TAXONOMY_ROWS_SHA256,
    validate_live_unsigned_phase7_successor,
)
from verification import require_rejected
from wiring_diagram import (
    CHART_FORMAT,
    CONSTRUCTOR_BRANCHES,
    CONSTRUCTOR_CAP_CONTRACT,
    DIAGRAM_FAMILY,
    MAX_EXPANDED_COEFFICIENT_BITS,
    MAX_DIAGRAM_TERMS,
    MAX_SCALAR_BITS,
    FatgraphVertex,
    FourValentCrossing,
    PDEntry,
    RationalCoefficient,
    SignedSharedFace,
    StrandComponent,
    WiringDiagramError,
    compare_rebuilt_diagrams,
    construct_wiring_diagram,
    constructor_attempt,
    deterministic_fixtures,
    engineering_fixture_report,
    expected_move_table,
    randomized_in_schema_fixtures,
    verify_wiring_diagram,
    verify_wiring_diagram_shape,
)


ROOT = Path(__file__).resolve().parent
REPORT_PATH = ROOT / "evidence" / "p5-phase-5-diagram-matroid.json"
DIAGRAM_COVERAGE_PATH = ROOT / "diagram_coverage.json"
MATROID_COVERAGE_PATH = ROOT / "matroid_coverage.json"
REPORT_SHA256 = "2772a3859578e766095b093d340f1d9c33e4f4dda64a0b3134ed59aeff7093a4"
DIAGRAM_COVERAGE_SHA256 = "b1eb079097ad80f3f966b91979960c580e0abb35e35e336a6ad88ef3855fa542"
MATROID_COVERAGE_SHA256 = "bf593125b1fdd6456d2cf815616ba2d61a368fe7e91c843f652bd28910897089"
MAX_REPORT_BYTES = 131_072
MAX_COVERAGE_BYTES = 65_536
MAX_JSON_INTEGER_DIGITS = 24
MAX_JSON_DEPTH = 48
MAX_JSON_NODES = 25_000
PHASE5_ACCEPTANCE = (
    "python p5_phase5_checks.py", "python -O p5_phase5_checks.py",
)
PHASE5_PREREQUISITE_REVIEW_IDS = (
    "P5A-P5-MATH-2", "P5A-P5-ENG-2",
)
PHASE5_FINAL_REVIEW_IDS = (
    "P5A-P5-MATH-3", "P5A-P5-ENG-3",
)
PHASE5_TERMINAL_RECORD_PATH = \
    "evidence/p5-phase-5-constructor-terminal.json"
PHASE5_TERMINAL_RECORD_SHA256 = \
    "d20e79df91f069bd0af61670bae749b566fc40e30013cdc22d85535dea15e955"
PHASE5_AGGREGATE_EVIDENCE_PATH = "evidence/p5-phase-5.json"
PHASE5_CANDIDATE_ARTIFACTS = (
    "wiring_diagram.py",
    "wiring_diagram.md",
    "diagram_coverage.json",
    "matroid_polynomial.py",
    "matroid_polynomial.md",
    "matroid_coverage.json",
    "p5_phase5_checks.py",
    "p5_phase4_checks.py",
    "evidence/p5-phase-5-diagram-matroid.json",
    "claims_registry.json",
    "registry_taxonomy.json",
    "research-registry.md",
    "historical_threads.json",
    "implementation_status.json",
    "validate_claims.py",
    "verify_all.py",
    "reviews/p5-phase-5-math-1.md",
    "reviews/p5-phase-5-eng-1.md",
    "reviews/reviews.json",
    "reviews/finding-domains.json",
)


class Phase5VerificationError(ValueError):
    """A Phase-5 report, certificate, or lifecycle record is malformed."""


class _HostileEquality:
    def __eq__(self, other: object) -> bool:
        raise RuntimeError("hostile equality escaped an exact-type gate")

    def __hash__(self) -> int:
        raise RuntimeError("hostile hashing escaped an exact-type gate")


def _p5_require(condition: bool, message: str) -> None:
    if not condition:
        raise Phase5VerificationError(message)


def _expected_payloads() -> tuple[dict[str, object], dict[str, object],
                                  dict[str, object]]:
    diagram, diagram_coverage = constructor_attempt()
    matroid, matroid_coverage = phase5_matroid_payloads()
    report = {
        "family": "Plan-5 Phase-5 typed diagram and epsilon-matroid assembly",
        "schema": "P5-PHASE-5-DIAGRAM-MATROID-REPORT-V1",
        "diagram_constructor": diagram,
        "diagram_engineering_fixtures": engineering_fixture_report(),
        "matroid_and_typed_enumerators": matroid,
    }
    return report, diagram_coverage, matroid_coverage


def _bounded_regular_bytes(path: Path, cap: int) -> bytes:
    try:
        before = path.lstat()
    except OSError as exc:
        raise Phase5VerificationError(f"missing bounded report: {path.name}") from exc
    _p5_require(stat.S_ISREG(before.st_mode) and not stat.S_ISLNK(before.st_mode),
                "Phase-5 report must be a regular non-symlink file")
    _p5_require(before.st_size <= cap, "Phase-5 report exceeds its byte cap")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0)
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise Phase5VerificationError("safe no-follow report open failed") from exc
    try:
        opened = os.fstat(descriptor)
        _p5_require(stat.S_ISREG(opened.st_mode)
                    and (opened.st_dev, opened.st_ino) ==
                        (before.st_dev, before.st_ino)
                    and opened.st_size <= cap,
                    "Phase-5 report changed during safe open")
        pieces: list[bytes] = []
        remaining = cap + 1
        while remaining:
            piece = os.read(descriptor, min(65_536, remaining))
            if not piece:
                break
            pieces.append(piece)
            remaining -= len(piece)
        payload = b"".join(pieces)
    except OSError as exc:
        raise Phase5VerificationError("bounded report read failed") from exc
    finally:
        os.close(descriptor)
    _p5_require(len(payload) <= cap, "Phase-5 report grew beyond its byte cap")
    return payload


def _strict_json(payload: bytes) -> object:
    def pairs(values: list[tuple[str, object]]) -> dict[str, object]:
        output: dict[str, object] = {}
        for key, value in values:
            if type(key) is not str or key in output:
                raise Phase5VerificationError("duplicate/non-string JSON key")
            output[key] = value
        return output

    def integer(token: str) -> int:
        digits = token[1:] if token.startswith("-") else token
        if len(digits) > MAX_JSON_INTEGER_DIGITS:
            raise Phase5VerificationError("JSON integer exceeds its digit cap")
        return int(token)

    try:
        return json.loads(
            payload.decode("ascii"), object_pairs_hook=pairs, parse_int=integer,
            parse_float=lambda _: (_ for _ in ()).throw(
                Phase5VerificationError("floats are forbidden in Phase-5 JSON")),
            parse_constant=lambda _: (_ for _ in ()).throw(
                Phase5VerificationError("nonfinite JSON values are forbidden")),
        )
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise Phase5VerificationError("report is not strict bounded ASCII JSON") from exc


def _exact_match(actual: object, expected: object, path: str = "report", *,
                 depth: int = 0, nodes: list[int] | None = None) -> None:
    if nodes is None:
        nodes = [0]
    nodes[0] += 1
    _p5_require(depth <= MAX_JSON_DEPTH, "report exceeds its nesting-depth cap")
    _p5_require(nodes[0] <= MAX_JSON_NODES, "report exceeds its node cap")
    _p5_require(type(actual) is type(expected), f"{path} has the wrong exact type")
    if type(expected) is dict:
        _p5_require(tuple(actual) == tuple(expected),  # type: ignore[arg-type]
                    f"{path} has missing, extra, or reordered fields")
        for key in expected:  # type: ignore[union-attr]
            _exact_match(actual[key], expected[key], f"{path}.{key}",  # type: ignore[index]
                         depth=depth + 1, nodes=nodes)
    elif type(expected) is list:
        _p5_require(len(actual) == len(expected), f"{path} has the wrong length")  # type: ignore[arg-type]
        for index, (left, right) in enumerate(zip(actual, expected)):  # type: ignore[arg-type]
            _exact_match(left, right, f"{path}[{index}]",
                         depth=depth + 1, nodes=nodes)
    else:
        _p5_require(actual == expected, f"{path} has the wrong scalar")


def _load_frozen(path: Path, cap: int, digest: str,
                 expected: dict[str, object]) -> dict[str, object]:
    payload = _bounded_regular_bytes(path, cap)
    _p5_require(sha256(payload).hexdigest() == digest,
                f"{path.name} has a stale SHA256")
    _p5_require(payload == canonical_json_bytes(expected),
                f"{path.name} is not the canonical recomputation")
    loaded = _strict_json(payload)
    _exact_match(loaded, expected, path.name)
    return loaded  # type: ignore[return-value]


def _repository_json(name: str) -> object:
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def _finding_closure_phase(status: object) -> int:
    _p5_require(type(status) is dict and type(status.get("deliverables")) is list,
                "finding-closure phase requires a status ledger")
    rows = {row["id"]: row for row in status["deliverables"]}
    state = rows["P5A-DIAGRAM-MATROID"]["state"]
    _p5_require(state in {"in_progress", "complete"},
                "Phase-5 finding closure has an invalid lifecycle state")
    return 5 if state == "complete" else 4


def check_frozen_reports() -> tuple[dict[str, object], dict[str, object],
                                    dict[str, object]]:
    expected_report, expected_diagram, expected_matroid = _expected_payloads()
    report = _load_frozen(REPORT_PATH, MAX_REPORT_BYTES, REPORT_SHA256,
                          expected_report)
    diagram = _load_frozen(DIAGRAM_COVERAGE_PATH, MAX_COVERAGE_BYTES,
                           DIAGRAM_COVERAGE_SHA256, expected_diagram)
    matroid = _load_frozen(MATROID_COVERAGE_PATH, MAX_COVERAGE_BYTES,
                           MATROID_COVERAGE_SHA256, expected_matroid)
    _p5_require(tuple(report)[0] == "family"
                and report["diagram_constructor"]["family"] == DIAGRAM_FAMILY
                and report["matroid_and_typed_enumerators"]["family"] ==
                    MATROID_FAMILY,
                "Phase-5 report family typing is absent or reordered")
    print("phase5 canonical bounded reports and hashes [ok]")
    return report, diagram, matroid


def check_diagram_core(report: dict[str, object],
                       coverage: dict[str, object]) -> None:
    constructor = report["diagram_constructor"]
    fixtures = report["diagram_engineering_fixtures"]
    _p5_require(constructor["terminal"] == "EXP_INCONCLUSIVE"
                and constructor["constructor_fixture_only"] is False
                and constructor["coverage_complete"] is True
                and constructor["audited_production_presentations"] == 128
                and constructor["base_ring_locus"] == "Q"
                and constructor["scalar_admission"] == {
                    "exact_types": ["int", "Fraction"],
                    "numerator_bit_cap": MAX_SCALAR_BITS,
                    "denominator_bit_cap": MAX_SCALAR_BITS,
                    "derived_expanded_coefficient_bit_cap":
                        MAX_EXPANDED_COEFFICIENT_BITS,
                    "over_bound_disposition":
                        "unexplored constructor frontier",
                }
                and constructor["named_regressions"] == {
                    "naive_Q": {"slot_vertices": 8, "strands": 8,
                                "shared_faces": 0, "virtual_crossings": 0},
                    "strassen_Q": {"slot_vertices": 7, "strands": 7,
                                   "shared_faces": 12,
                                   "virtual_crossings": 12},
                },
                "constructor terminal or production preflight was promoted")
    preflight = constructor["production_preflight"]
    expected_frontier = [
        "DECLARED-ENUMERATION-ORDINALS-GE-128",
        "ALL-OTHER-EXACT-Q-IN-SCHEMA-PRESENTATIONS",
        "EXACT-Q-SCALARS-ABOVE-256-BIT-NUMERATOR-OR-DENOMINATOR-ADMISSION",
        "EXACT-Q-PRESENTATIONS-WITH-MORE-THAN-64-BRENT-SLOTS",
        "EXACT-Q-PRESENTATIONS-OUTSIDE-THE-NONZERO-TERM-LOCUS",
    ]
    _p5_require(preflight == {
        "performed_before_construction": True,
        "requested_witness_count": 129,
        "presentation_cap": 128,
        "admitted_full_domain": False,
        "audited_prefix_sha256": preflight["audited_prefix_sha256"],
        "unexplored_frontier": expected_frontier,
        "enumeration": (
            "ordinal i selects width=1+i mod 7, rotation=floor(i/7) mod 7, "
            "and positive rational first-factor scale=1+floor(i/49) from the "
            "ordered Strassen source"
        ),
    } and re.fullmatch(r"[0-9a-f]{64}", preflight["audited_prefix_sha256"]),
                "constructor preflight schema or deterministic enumeration changed")
    _p5_require(type(coverage["fixture_only"]) is bool
                and coverage["fixture_only"] is False
                and coverage["certificate_type"] == "constructor_coverage_ledger"
                and coverage["terminal"] == "EXP_INCONCLUSIVE"
                and coverage["declared_cap"] == CONSTRUCTOR_CAP_CONTRACT ==
                    PLAN5_CONSTRUCTOR_CAP_CONTRACT
                and coverage["complete"] is True,
                "production constructor certificate is malformed")
    branches = coverage["branches"]
    _p5_require([branch["branch_id"] for branch in branches]
                == list(CONSTRUCTOR_BRANCHES)
                and all(branch["disposition"] == "capped-inconclusive"
                        and branch["cap"] == CONSTRUCTOR_CAP_CONTRACT
                        and branch["unexplored"] == expected_frontier
                        and branch["evidence"]
                        for branch in branches),
                "constructor branch domain, cap, evidence, or frontier is incomplete")
    conditional = constructor["conditional_correspondence"]
    _p5_require(conditional == {
        "row_id": "RR-P5-MOVE-CORRESPONDENCE/V1",
        "activation_prerequisite": "constructor V1 THM",
        "attempt_instantiated": False,
        "attempt_executed": False,
        "attempt_terminal": None,
        "deferral": None,
    }, "non-THM constructor incorrectly activated correspondence")
    table = constructor["expected_move_table"]
    _p5_require(tuple(row["rewrite_kind"] for row in table)
                == IMPLEMENTED_REWRITE_KINDS
                and all(row["attempt_instantiated"] is False
                        and row["executed_fixture_count"] == 0
                        and row["attempt_terminal"] is None for row in table)
                and {"hub_expand", "hub_collapse"} <=
                    {row["rewrite_kind"] for row in table},
                "generator table is incomplete or falsely executed")
    _p5_require(fixtures["fixture_only"] is True
                and fixtures["deterministic_fixture_count"] == 2
                and fixtures["randomized_in_schema_fixture_count"] == 24
                and fixtures["rebuild_compare_count"] == 26
                and fixtures["named_Q_counts"] == {
                    "naive": 0, "strassen": 12}
                and fixtures["correspondence_attempt_instantiated"] is False
                and fixtures["correspondence_generator_executions"] == 0,
                "engineering fixtures were promoted to correspondence evidence")
    print("phase5 typed constructor coverage and nonactivation semantics [ok]")


def check_matroid_core(report: dict[str, object],
                       coverage: dict[str, object]) -> None:
    data = report["matroid_and_typed_enumerators"]
    represented = data["epsilon_column_matroid"]
    _p5_require(represented == {
        "object_type": "GF2ColumnMatroid",
        "labeled_element_count": 1000,
        "ambient_dimension": 64,
        "rank_oracle": 64,
        "exact_linalg_rank": 64,
        "simple": True,
    }, "represented epsilon matroid rank/schema changed")
    typing = data["enumerator_typing"]
    _p5_require(typing["row_code"].startswith("S^perp=im(epsilon*)")
                and typing["syzygy_code"].startswith("S=ker(epsilon)")
                and typing["affine_goal_coset"] ==
                    "forbidden here; signed MacWilliams/Krawtchouk only"
                and typing["coset_counts_imported"] is False,
                "row/syzygy/affine enumerator types were conflated")
    row = data["row_code_normalization"]
    partial = row["named_partial_input_scan"]
    _p5_require(row["exact_shells"] == {"W0": 1}
                and partial["identifier"] ==
                    "COSET-MACWILLIAMS-SUPPORT-LE3-INPUT-SCAN"
                and partial["path"] == "coset_macwilliams.py"
                and partial["input_support_bound"] == 3
                and partial["input_character_count"] == 43744
                and partial["complete_output_weight_shell"] is False
                and partial["contributes_Greene_coefficients"] is False
                and partial["sha256"] == sha256(
                    (ROOT / "coset_macwilliams.py").read_bytes()).hexdigest(),
                "row-code normalization or named partial provenance changed")
    syzygy = data["syzygy_W0_W4"]
    exact_shells = [1, 0, 0, 3000, 31500]
    _p5_require(syzygy["greene_coefficients_W0_W4"] == exact_shells
                and syzygy["independent_column_xor_coefficients_W0_W4"] ==
                    exact_shells
                and syzygy["pinned_fixture_coefficients_W0_W4"] == exact_shells
                and syzygy["pinned_fixture"] == {
                    "path": "u2_syzygies_w4.json",
                    "sha256": PINNED_SYZYGY_SHA256,
                    "byte_cap": MAX_SYZYGY_FIXTURE_BYTES,
                    "integer_digit_cap": MAX_SYZYGY_JSON_INTEGER_DIGITS,
                    "depth_cap": MAX_SYZYGY_JSON_DEPTH,
                    "node_cap": MAX_SYZYGY_JSON_NODES,
                }
                and syzygy["coefficientwise_check"] is True
                and data["greene_terminal"] == "EXP_INCONCLUSIVE",
                "typed Greene/syzygy coefficientwise check was weakened")
    greene = coverage["greene"]
    ledger_fields = {
        "row_id", "universe_id", "branch_id", "disposition", "cap",
        "evidence", "unexplored",
    }
    _p5_require(GREENE_CAP_CONTRACT == PLAN5_GREENE_CAP_CONTRACT
                and coverage["schema"] == "P5-MATROID-COVERAGE-BUNDLE-V1"
                and greene["schema"] == "P5-COVERAGE-LEDGER-V1"
                and greene["terminal"] == "EXP_INCONCLUSIVE"
                and greene["declared_branch_ids"] == list(GREENE_BRANCHES)
                and greene["declared_cap"] == GREENE_CAP_CONTRACT
                and [entry["branch_id"] for entry in greene["entries"]]
                    == list(GREENE_BRANCHES)
                and all(entry["cap"] == GREENE_CAP_CONTRACT
                        and set(entry) == ledger_fields
                        and entry["disposition"] == "capped-inconclusive"
                        and entry["unexplored"] and entry["evidence"]
                        for entry in greene["entries"]),
                "two-branch Greene cap/frontier ledger is incomplete")

    orbit = data["orbit_compression_attempt"]
    orbit_coverage = coverage["orbit_compression"]
    orbit_result = orbit_coverage["branch_result"]
    _p5_require(orbit["terminal"] == "EXP_INCONCLUSIVE"
                and orbit["declared_cap"] == ORBIT_CAP_CONTRACT ==
                    PLAN5_ORBIT_CAP_CONTRACT
                and orbit["character_cap"] == ORBIT_CHARACTER_CAP == 4096
                and orbit["preflight"]["performed_before_orbit_expansion"] is True
                and orbit["preflight"]["admitted"] is False
                and orbit["total_character_count"] == 1 << AMBIENT_DIMENSION
                and orbit["expanded_complete_orbit_count"] == 268
                and orbit["expanded_character_count"] == 4089
                and orbit["unexpanded_frontier"]["complete_complement_ledger"] is True
                and orbit["unexpanded_frontier"]["character_count"] + 4089
                    == 1 << AMBIENT_DIMENSION
                and orbit["unexpanded_frontier"]["orbit_count"] + 268
                    == orbit["total_orbit_count_by_Burnside"]
                and orbit["signed_affine_goal_refinement_evaluated"] is False
                and orbit_coverage["schema"] == "P5-COVERAGE-LEDGER-V1"
                and orbit_coverage["declared_cap"] == ORBIT_CAP_CONTRACT
                and len(orbit_coverage["entries"]) == 1
                and set(orbit_coverage["entries"][0]) == ledger_fields
                and orbit_coverage["entries"][0]["disposition"] ==
                    "capped-inconclusive"
                and orbit_coverage["entries"][0]["cap"] == ORBIT_CAP_CONTRACT
                and orbit_result["unexpanded_frontier"] ==
                    orbit["unexpanded_frontier"],
                "orbit compression cap or exact complement ledger changed")

    tait = data["tait_attempt"]
    certificate = tait["minor_search"]["certificate"]
    tait_certificate = coverage["tait_scoped_negative"]
    matroid = epsilon_matroid()
    verify_f7_minor_certificate(matroid, certificate)
    _p5_require(tait["terminal"] == "THM-NEG"
                and tait["declared_convention"] == "graphic M(epsilon)"
                and tait["obstruction"] == "exact F7 minor"
                and certificate["representatives"] == list(F7_REPRESENTATIVES)
                and certificate["quotient_coordinates_GF2_3"] ==
                    list(F7_QUOTIENT_COORDINATES)
                and len(certificate["contraction_set"]) == 61
                and len(certificate["deletion_set"]) == 932
                and len(certificate["subset_rank_table"]) == 128
                and all(record["quotient_rank"] == record["standard_F7_rank"]
                        for record in certificate["subset_rank_table"])
                and tait["planar_graphic_chain_reached"] is False
                and tait_certificate["schema"] ==
                    "P5-TAIT-SCOPED-NEGATIVE-CERTIFICATE-V1"
                and tait_certificate["fixture_only"] is False
                and tait_certificate["terminal"] == "THM-NEG"
                and tait_certificate["declared_convention"] ==
                    "graphic M(epsilon)"
                and tait_certificate["obstruction_branch"] == "F7"
                and tait_certificate["forbidden_minor_certificate"] == certificate
                and tait_certificate["unexecuted_positive_chain_branches"] ==
                    list(TAIT_BRANCHES[1:])
                and "not classified as negative evidence" in
                    tait_certificate["logical_scope"],
                "F7 obstruction, graphic convention, or Tait branch ledger changed")
    _p5_require(data["full_enumerator_formulation"]["registration_terminal"]
                == "REGISTERED"
                and data["full_enumerator_formulation"]
                    ["finite_slice_is_full_enumerator"] is False
                and "no matroid polynomial is a link polynomial" in data["nonclaims"],
                "typed full-enumerator registration or link boundary changed")
    print("phase5 represented epsilon matroid rank and schema mutations [ok]")
    print("phase5 typed Greene and syzygy-shell mutations [ok]")
    print("phase5 G16 orbit frontier and exact F7 obstruction [ok]")


def _validate_numeric_cap_bindings(
    report: dict[str, object],
    diagram_coverage: dict[str, object],
    matroid_coverage: dict[str, object],
) -> None:
    constructor = report["diagram_constructor"]
    preflight = constructor["production_preflight"]
    _p5_require(CONSTRUCTOR_CAP_CONTRACT == PLAN5_CONSTRUCTOR_CAP_CONTRACT
                and preflight["presentation_cap"] == 128
                and preflight["requested_witness_count"] == 129
                and constructor["audited_production_presentations"] == 128
                and diagram_coverage["declared_cap"] ==
                    PLAN5_CONSTRUCTOR_CAP_CONTRACT
                and all(branch["cap"] == PLAN5_CONSTRUCTOR_CAP_CONTRACT
                        for branch in diagram_coverage["branches"]),
                "constructor numeric 128/129 cap binding changed")
    orbit = report["matroid_and_typed_enumerators"][
        "orbit_compression_attempt"]
    orbit_coverage = matroid_coverage["orbit_compression"]
    _p5_require(ORBIT_CAP_CONTRACT == PLAN5_ORBIT_CAP_CONTRACT
                and orbit["character_cap"] == 4096
                and orbit["expanded_character_count"] == 4089
                and orbit["expanded_character_count"] < orbit["character_cap"]
                and orbit_coverage["declared_cap"] == PLAN5_ORBIT_CAP_CONTRACT
                and all(entry["cap"] == PLAN5_ORBIT_CAP_CONTRACT
                        for entry in orbit_coverage["entries"]),
                "complete-orbit numeric 4,096 cap binding changed")


def check_numeric_cap_mutations(
    report: dict[str, object],
    diagram_coverage: dict[str, object],
    matroid_coverage: dict[str, object],
) -> None:
    _validate_numeric_cap_bindings(report, diagram_coverage, matroid_coverage)
    for wrong_cap in (127, 129):
        mutation = deepcopy(report)
        mutation["diagram_constructor"]["production_preflight"] \
            ["presentation_cap"] = wrong_cap
        require_rejected(
            lambda mutation=mutation: _validate_numeric_cap_bindings(
                mutation, diagram_coverage, matroid_coverage),
            error=Phase5VerificationError,
            label=f"constructor numeric cap mutation {wrong_cap}",
        )
    for wrong_cap in (4095, 4097):
        mutation = deepcopy(report)
        mutation["matroid_and_typed_enumerators"][
            "orbit_compression_attempt"]["character_cap"] = wrong_cap
        require_rejected(
            lambda mutation=mutation: _validate_numeric_cap_bindings(
                mutation, diagram_coverage, matroid_coverage),
            error=Phase5VerificationError,
            label=f"orbit numeric cap mutation {wrong_cap}",
        )
    print("phase5 numeric constructor/orbit cap mutations [ok]")


def check_hostile_inputs_and_mutations(report: dict[str, object],
                                       diagram_coverage: dict[str, object],
                                       matroid_coverage: dict[str, object]) -> None:
    for payload, label in (
        (b'{"x":1,"x":2}', "duplicate JSON key"),
        (b'{"x":1.0}', "floating JSON scalar"),
        (b'{"x":1234567890123456789012345}', "oversized JSON integer"),
        ('{"x":"caf\u00e9"}'.encode("utf-8"), "non-ASCII JSON"),
    ):
        require_rejected(lambda payload=payload: _strict_json(payload),
                         error=Phase5VerificationError, label=label)
    require_rejected(
        lambda: _exact_match(_HostileEquality(), 1),
        error=Phase5VerificationError, label="hostile equality scalar",
    )
    too_deep: object = 0
    for _ in range(MAX_JSON_DEPTH + 2):
        too_deep = [too_deep]
    require_rejected(lambda: _exact_match(too_deep, deepcopy(too_deep)),
                     error=Phase5VerificationError, label="JSON depth cap")
    too_many = [0] * (MAX_JSON_NODES + 1)
    require_rejected(lambda: _exact_match(too_many, list(too_many)),
                     error=Phase5VerificationError, label="JSON node cap")
    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        oversized = root / "oversized.json"
        oversized.write_bytes(b"x" * 33)
        require_rejected(lambda: _bounded_regular_bytes(oversized, 32),
                         error=Phase5VerificationError, label="oversized report")
        regular = root / "regular.json"
        regular.write_bytes(b"{}")
        symlink = root / "symlink.json"
        symlink.symlink_to(regular)
        require_rejected(lambda: _bounded_regular_bytes(symlink, 32),
                         error=Phase5VerificationError, label="symlink report")
        corrupted = root / "corrupted.json"
        corrupted.write_bytes(canonical_json_bytes(report))
        require_rejected(
            lambda: _load_frozen(corrupted, MAX_REPORT_BYTES, "0" * 64, report),
            error=Phase5VerificationError, label="frozen report SHA mutation",
        )

        syzygy_oversized = root / "syzygy-oversized.json"
        syzygy_oversized.write_bytes(b"0" * (MAX_SYZYGY_FIXTURE_BYTES + 1))
        require_rejected(
            lambda: _load_pinned_short_fixture(
                syzygy_oversized,
                expected_sha256="0" * 64),
            error=MatroidPolynomialError, label="syzygy over-byte fixture",
        )
        syzygy_link = root / "syzygy-link.json"
        syzygy_link.symlink_to(ROOT / "u2_syzygies_w4.json")
        require_rejected(
            lambda: _load_pinned_short_fixture(syzygy_link),
            error=MatroidPolynomialError, label="syzygy symlink fixture",
        )
        syzygy_hash = root / "syzygy-hash.json"
        syzygy_hash.write_bytes(b"{}")
        require_rejected(
            lambda: _load_pinned_short_fixture(syzygy_hash),
            error=MatroidPolynomialError, label="syzygy pinned SHA mutation",
        )

        def custom_syzygy(name: str, value: object) -> Path:
            path = root / name
            path.write_bytes(json.dumps(
                value, ensure_ascii=True, separators=(",", ":")
            ).encode("ascii"))
            return path

        syzygy_integer = custom_syzygy(
            "syzygy-integer.json", {"3": [[10 ** MAX_SYZYGY_JSON_INTEGER_DIGITS]],
                                     "4": []})
        require_rejected(
            lambda: _load_pinned_short_fixture(
                syzygy_integer,
                expected_sha256=sha256(syzygy_integer.read_bytes()).hexdigest()),
            error=MatroidPolynomialError, label="syzygy oversized integer token",
        )
        deep_syzygy: object = 0
        for _ in range(MAX_SYZYGY_JSON_DEPTH + 2):
            deep_syzygy = [deep_syzygy]
        syzygy_depth = custom_syzygy(
            "syzygy-depth.json", {"3": deep_syzygy, "4": []})
        require_rejected(
            lambda: _load_pinned_short_fixture(
                syzygy_depth,
                expected_sha256=sha256(syzygy_depth.read_bytes()).hexdigest()),
            error=MatroidPolynomialError, label="syzygy depth cap",
        )
        syzygy_nodes = custom_syzygy(
            "syzygy-nodes.json",
            {"3": [0] * (MAX_SYZYGY_JSON_NODES + 1), "4": []})
        require_rejected(
            lambda: _load_pinned_short_fixture(
                syzygy_nodes,
                expected_sha256=sha256(syzygy_nodes.read_bytes()).hexdigest()),
            error=MatroidPolynomialError, label="syzygy node cap",
        )
        race_target = root / "syzygy-race.json"
        race_replacement = root / "syzygy-race-replacement.json"
        race_target.write_bytes(b"{}")
        race_replacement.write_bytes(b"[]")
        real_os_open = os.open
        swapped = [False]

        def swap_before_open(path: object, flags: int, *args: object) -> int:
            if Path(path) == race_target and not swapped[0]:
                os.replace(race_replacement, race_target)
                swapped[0] = True
            return real_os_open(path, flags, *args)

        with patch.object(matroid_module.os, "open", side_effect=swap_before_open):
            require_rejected(
                lambda: _load_pinned_short_fixture(
                    race_target, expected_sha256=sha256(b"{}").hexdigest()),
                error=MatroidPolynomialError, label="syzygy safe-open race",
            )

    with TemporaryDirectory(dir=ROOT) as temporary:
        safe_root = Path(temporary)

        def repository_relative(path: Path) -> str:
            return path.relative_to(ROOT).as_posix()

        def central_payload(name: str, payload: bytes) -> str:
            path = safe_root / name
            path.write_bytes(payload)
            return repository_relative(path)

        central_valid = central_payload("terminal-valid.json", b'{"x":1}')
        parsed, _ = _strict_json_document(
            central_valid, "Phase-5 terminal parser fixture", None,
            byte_cap=MAX_PREREQUISITE_TERMINAL_RECORD_BYTES)
        _p5_require(parsed == {"x": 1},
                    "central bounded terminal parser rejected strict JSON")
        central_cases = (
            ("terminal-duplicate.json", b'{"x":1,"x":2}',
             "central duplicate terminal key"),
            ("terminal-float.json", b'{"x":1.0}',
             "central floating terminal scalar"),
            ("terminal-nan.json", b'{"x":NaN}',
             "central nonfinite terminal scalar"),
            ("terminal-integer.json",
             ('{"x":' + '9' * (MAX_PREREQUISITE_JSON_INTEGER_DIGITS + 1)
              + '}').encode("ascii"),
             "central oversized terminal integer"),
        )
        for name, payload, label in central_cases:
            relative = central_payload(name, payload)
            require_rejected(
                lambda relative=relative: _strict_json_document(
                    relative, "Phase-5 terminal parser fixture", None,
                    byte_cap=MAX_PREREQUISITE_TERMINAL_RECORD_BYTES),
                label=label,
            )
        central_oversized = central_payload(
            "terminal-oversized.json",
            b"0" * (MAX_PREREQUISITE_TERMINAL_RECORD_BYTES + 1))
        require_rejected(
            lambda: _strict_json_document(
                central_oversized, "Phase-5 terminal parser fixture", None,
                byte_cap=MAX_PREREQUISITE_TERMINAL_RECORD_BYTES),
            label="central terminal byte cap",
        )
        deep_terminal: object = 0
        for _ in range(MAX_PREREQUISITE_JSON_DEPTH + 2):
            deep_terminal = [deep_terminal]
        central_depth = central_payload(
            "terminal-depth.json",
            json.dumps({"probe": deep_terminal},
                       separators=(",", ":")).encode("ascii"))
        require_rejected(
            lambda: _strict_json_document(
                central_depth, "Phase-5 terminal parser fixture", None,
                byte_cap=MAX_PREREQUISITE_TERMINAL_RECORD_BYTES),
            label="central terminal depth cap",
        )
        central_nodes = central_payload(
            "terminal-nodes.json",
            json.dumps({"probe": [0] * (MAX_PREREQUISITE_JSON_NODES + 1)},
                       separators=(",", ":")).encode("ascii"))
        require_rejected(
            lambda: _strict_json_document(
                central_nodes, "Phase-5 terminal parser fixture", None,
                byte_cap=MAX_PREREQUISITE_CERTIFICATE_BYTES),
            label="central certificate node cap",
        )
        central_link_path = safe_root / "terminal-link.json"
        central_link_path.symlink_to(safe_root / "terminal-valid.json")
        require_rejected(
            lambda: _strict_json_document(
                repository_relative(central_link_path),
                "Phase-5 terminal parser fixture", None,
                byte_cap=MAX_PREREQUISITE_TERMINAL_RECORD_BYTES),
            label="central terminal symlink",
        )
        require_rejected(
            lambda: _strict_json_document(
                central_valid, "Phase-5 terminal parser fixture",
                {central_valid: {"probe": 1.0}},
                byte_cap=MAX_PREREQUISITE_TERMINAL_RECORD_BYTES),
            label="central float override",
        )
        require_rejected(
            lambda: _strict_json_document(
                central_valid, "Phase-5 terminal parser fixture",
                {central_valid: {"probe": float("nan")}},
                byte_cap=MAX_PREREQUISITE_TERMINAL_RECORD_BYTES),
            label="central nonfinite override",
        )
        central_race_path = safe_root / "terminal-race.json"
        central_race_replacement = safe_root / "terminal-race-replacement.json"
        central_race_path.write_bytes(b"{}")
        central_race_replacement.write_bytes(b"[]")
        central_race_relative = repository_relative(central_race_path)
        real_claims_open = os.open
        central_swapped = [False]

        def swap_central_before_open(path: object, flags: int,
                                     *args: object) -> int:
            if Path(path) == central_race_path and not central_swapped[0]:
                os.replace(central_race_replacement, central_race_path)
                central_swapped[0] = True
            return real_claims_open(path, flags, *args)

        with patch.object(claims_module.os, "open",
                          side_effect=swap_central_before_open):
            require_rejected(
                lambda: _strict_json_document(
                    central_race_relative, "Phase-5 terminal parser fixture",
                    None, byte_cap=MAX_PREREQUISITE_TERMINAL_RECORD_BYTES),
                label="central terminal safe-open race",
            )

    source = strassen_decomposition(Q)
    diagram = construct_wiring_diagram(source)
    naive = construct_wiring_diagram(naive_decomposition(CHART_FORMAT, Q))
    _p5_require(len(naive.strands) == len(naive.vertices) == 8
                and len(naive.signed_faces) == len(naive.crossings) == 0
                and len(diagram.strands) == len(diagram.vertices) == 7
                and len(diagram.signed_faces) == len(diagram.crossings) == 12,
                "naive/Strassen exact shared-cell regressions changed")
    _p5_require(all(
        Fraction(face.coefficient_witnesses[0].numerator,
                 face.coefficient_witnesses[0].denominator)
        + Fraction(face.coefficient_witnesses[1].numerator,
                   face.coefficient_witnesses[1].denominator) == 0
        and face.cover_sheets == face.incidence_signs
        and set(face.cover_sheets) == {-1, 1}
        for face in diagram.signed_faces
    ), "Strassen faces lost exact coefficient-derived cancellation witnesses")

    chart_space = CHART_FORMAT.tensor_space(Q)
    e0 = (1, 0, 0, 0)
    e1 = (0, 1, 0, 0)
    cell_000 = RankOneTerm(chart_space, (e0, e0, e0))
    disjoint_after_one_factor = RankOneTerm(chart_space, (e0, e1, e1))
    disjoint_overlap = Decomposition(
        chart_space, (cell_000, disjoint_after_one_factor))
    reinforcing_overlap = Decomposition(chart_space, (cell_000, cell_000))
    _p5_require(len(construct_wiring_diagram(disjoint_overlap).crossings) == 0,
                "one-factor overlap was misclassified as a shared tensor cell")
    _p5_require(len(construct_wiring_diagram(reinforcing_overlap).crossings) == 0,
                "same-sign shared tensor cell was misclassified as cancellation")
    negative_cell = cell_000.scale_factor(0, -1)
    repeated_pairing = construct_wiring_diagram(Decomposition(
        chart_space, (cell_000, cell_000, negative_cell, negative_cell)))
    _p5_require(
        [face.endpoints for face in repeated_pairing.signed_faces] == [
            ("strand-00", "strand-02"), ("strand-01", "strand-03")]
        and len({endpoint for face in repeated_pairing.signed_faces
                 for endpoint in face.endpoints}) == 4,
        "equal-magnitude repeated incidences were reused or paired nondeterministically",
    )

    _p5_require(diagram.crossings, "diagram mutation fixture has no crossing")
    require_rejected(
        lambda: verify_wiring_diagram_shape(
            replace(diagram, source_sha256="z" * 64)),
        error=WiringDiagramError, label="nonhex diagram digest",
    )
    duplicated_vertices = (diagram.vertices[0], diagram.vertices[0]) + \
        diagram.vertices[2:]
    require_rejected(
        lambda: verify_wiring_diagram_shape(
            replace(diagram, vertices=duplicated_vertices)),
        error=WiringDiagramError, label="duplicated/omitted slot vertex",
    )
    require_rejected(
        lambda: verify_wiring_diagram_shape(
            replace(diagram, vertices=diagram.vertices[:-1])),
        error=WiringDiagramError, label="omitted slot vertex",
    )
    first_crossing = diagram.crossings[0]
    bool_ports = (True,) + first_crossing.ports[1:]
    bad_crossing = replace(first_crossing, ports=bool_ports)
    require_rejected(
        lambda: verify_wiring_diagram(
            source, replace(diagram, crossings=(bad_crossing,) + diagram.crossings[1:])),
        error=WiringDiagramError, label="Boolean PD port",
    )
    require_rejected(
        lambda: verify_wiring_diagram_shape(replace(
            diagram,
            crossings=(replace(first_crossing, component_pair=(
                first_crossing.component_pair[0],)) ,) + diagram.crossings[1:],
        )),
        error=WiringDiagramError, label="short component pair",
    )
    first_face = diagram.signed_faces[0]
    bad_coordinate = (
        (first_face.tensor_coordinate[0] + 1) % 4,
        first_face.tensor_coordinate[1], first_face.tensor_coordinate[2],
    )
    require_rejected(
        lambda: verify_wiring_diagram(
            source, replace(diagram, signed_faces=(
                replace(first_face, tensor_coordinate=bad_coordinate),
            ) + diagram.signed_faces[1:])),
        error=WiringDiagramError, label="mutated shared tensor cell",
    )
    require_rejected(
        lambda: verify_wiring_diagram_shape(replace(
            diagram, signed_faces=(replace(
                first_face,
                tensor_coordinate=(4,) + first_face.tensor_coordinate[1:],
            ),) + diagram.signed_faces[1:])),
        error=WiringDiagramError, label="out-of-range tensor coordinate",
    )
    require_rejected(
        lambda: verify_wiring_diagram_shape(replace(
            diagram, signed_faces=(replace(
                first_face, cover_sheets=(1,)),
            ) + diagram.signed_faces[1:])),
        error=WiringDiagramError, label="short cover-sheet pair",
    )
    changed_coefficient = RationalCoefficient(
        first_face.coefficient_witnesses[0].numerator * 2,
        first_face.coefficient_witnesses[0].denominator,
    )
    require_rejected(
        lambda: verify_wiring_diagram_shape(replace(
            diagram, signed_faces=(replace(
                first_face,
                coefficient_witnesses=(
                    changed_coefficient,
                    first_face.coefficient_witnesses[1],
                ),
            ),) + diagram.signed_faces[1:])),
        error=WiringDiagramError, label="coefficient cancellation witness mutation",
    )
    bad_face = replace(first_face, incidence_signs=(1, 1))
    require_rejected(
        lambda: verify_wiring_diagram(
            source, replace(diagram, signed_faces=(bad_face,) + diagram.signed_faces[1:])),
        error=WiringDiagramError, label="orientation-cover sign mutation",
    )
    first_strand = diagram.strands[0]
    if first_strand.arc_labels:
        huge_labels = ((1 << 5000),) + first_strand.arc_labels[1:]
        require_rejected(
            lambda: verify_wiring_diagram_shape(replace(
                diagram, strands=(replace(
                    first_strand, arc_labels=huge_labels),
                ) + diagram.strands[1:])),
            error=WiringDiagramError, label="noncanonical huge PD arc label",
        )
    first_pd = diagram.pd_code[0]
    bad_pd = replace(first_pd, crossing_kind="classical")
    require_rejected(
        lambda: verify_wiring_diagram(
            source, replace(diagram, pd_code=(bad_pd,) + diagram.pd_code[1:])),
        error=WiringDiagramError, label="PD crossing-kind mutation",
    )
    require_rejected(
        lambda: verify_wiring_diagram(
            source, replace(diagram, crossing_semantics="classical over")),
        error=WiringDiagramError, label="virtual semantics mutation",
    )

    class DerivedDecomposition(Decomposition):
        pass

    derived = DerivedDecomposition(source.space, source.terms)
    require_rejected(lambda: construct_wiring_diagram(derived),
                     error=WiringDiagramError, label="Decomposition subclass")
    require_rejected(lambda: construct_wiring_diagram(True),
                     error=WiringDiagramError, label="Boolean source")

    class DerivedRing(BaseRing):
        pass

    derived_ring_space = CHART_FORMAT.tensor_space(Q)
    derived_ring_term = RankOneTerm(
        derived_ring_space, (e0, e0, e0))
    derived_ring_source = Decomposition(
        derived_ring_space, (derived_ring_term,))
    object.__setattr__(derived_ring_space, "ring", DerivedRing("Q"))
    require_rejected(lambda: construct_wiring_diagram(derived_ring_source),
                     error=WiringDiagramError, label="BaseRing subclass")

    class HostileRing(BaseRing):
        def __eq__(self, other: object) -> bool:
            raise RuntimeError("hostile ring equality reached")

        def is_zero(self, value: object) -> bool:
            raise RuntimeError("hostile ring method reached")

        def to_json(self) -> dict[str, object]:
            raise RuntimeError("hostile ring serialization reached")

    hostile_ring_space = CHART_FORMAT.tensor_space(Q)
    hostile_ring_term = RankOneTerm(
        hostile_ring_space, (e0, e0, e0))
    hostile_ring_source = Decomposition(
        hostile_ring_space, (hostile_ring_term,))
    object.__setattr__(hostile_ring_space, "ring", HostileRing("Q"))
    require_rejected(lambda: construct_wiring_diagram(hostile_ring_source),
                     error=WiringDiagramError, label="hostile ring dispatch")

    def scalar_source(value: object) -> Decomposition:
        local_space = CHART_FORMAT.tensor_space(Q)
        term = RankOneTerm(local_space, (
            (value, 0, 0, 0), e0, e0,
        ))
        return Decomposition(local_space, (term,))

    boundary = 1 << (MAX_SCALAR_BITS - 1)
    _p5_require(len(construct_wiring_diagram(scalar_source(boundary)).strands) == 1,
                "exact scalar boundary was not admitted")
    require_rejected(
        lambda: construct_wiring_diagram(scalar_source(1 << MAX_SCALAR_BITS)),
        error=WiringDiagramError, label="over-bit integer scalar",
    )
    require_rejected(
        lambda: construct_wiring_diagram(scalar_source(Fraction(
            (1 << MAX_SCALAR_BITS) + 1, 3))),
        error=WiringDiagramError, label="over-bit rational numerator",
    )
    require_rejected(
        lambda: construct_wiring_diagram(scalar_source(Fraction(
            1, (1 << MAX_SCALAR_BITS) + 1))),
        error=WiringDiagramError, label="over-bit rational denominator",
    )
    derived_bound_space = CHART_FORMAT.tensor_space(Q)
    derived_bound_term = RankOneTerm(derived_bound_space, (
        (boundary, 0, 0, 0),
        (boundary, 0, 0, 0),
        (boundary, 0, 0, 0),
    ))
    _p5_require(len(construct_wiring_diagram(Decomposition(
        derived_bound_space, (derived_bound_term,))).strands) == 1,
        "derived expanded-coefficient bound is inconsistent with source admission")
    oversized_source = Decomposition(
        source.space, tuple(source.terms[0] for _ in range(MAX_DIAGRAM_TERMS + 1)))
    require_rejected(lambda: construct_wiring_diagram(oversized_source),
                     error=WiringDiagramError, label="oversized presentation")
    require_rejected(lambda: randomized_in_schema_fixtures(True),
                     error=WiringDiagramError, label="Boolean fixture count")
    require_rejected(lambda: randomized_in_schema_fixtures(65),
                     error=WiringDiagramError, label="oversized fixture count")
    require_rejected(
        lambda: compare_rebuilt_diagrams(source, source, expected_relation=True),
        error=WiringDiagramError, label="Boolean expected relation",
    )

    class DerivedString(str):
        pass

    require_rejected(
        lambda: GF2ColumnMatroid(("x",), (True,), 64),
        error=MatroidPolynomialError, label="Boolean matroid column",
    )
    require_rejected(
        lambda: GF2ColumnMatroid((DerivedString("x"),), (1,), 64),
        error=MatroidPolynomialError, label="matroid label subclass",
    )
    require_rejected(
        lambda: GF2ColumnMatroid(("x",), (1,), True),
        error=MatroidPolynomialError, label="Boolean ambient dimension",
    )
    represented = epsilon_matroid()
    require_rejected(lambda: represented.rank((True,)),
                     error=MatroidPolynomialError, label="Boolean subset index")
    require_rejected(lambda: represented.rank((0, 0)),
                     error=MatroidPolynomialError, label="duplicate subset index")
    require_rejected(
        lambda: GF2ColumnMatroid(tuple(str(i) for i in range(1001)),
                                tuple(1 for _ in range(1001)), 64),
        error=MatroidPolynomialError, label="oversized represented ground set",
    )

    certificate = deterministic_minor_search(represented)["certificate"]
    mutations: list[tuple[str, dict[str, object]]] = []
    changed = deepcopy(certificate)
    changed["contraction_set"][0] = F7_REPRESENTATIVES[0]
    mutations.append(("contracted element", changed))
    changed = deepcopy(certificate)
    changed["representatives"][2] = 45
    mutations.append(("minor representative", changed))
    changed = deepcopy(certificate)
    changed["quotient_coordinates_GF2_3"][6] = 6
    mutations.append(("quotient coordinate", changed))
    changed = deepcopy(certificate)
    changed["subset_rank_table"][1]["quotient_rank"] ^= 1
    mutations.append(("quotient rank", changed))
    changed = deepcopy(certificate)
    changed["subset_rank_table"][0]["subset_mask"] = False
    mutations.append(("Boolean subset mask", changed))
    changed = deepcopy(certificate)
    changed["subset_rank_table"][1]["quotient_rank"] = True
    mutations.append(("Boolean quotient rank", changed))
    changed = deepcopy(certificate)
    changed["subset_rank_table"][1]["standard_F7_rank"] = True
    mutations.append(("Boolean standard rank", changed))
    changed = deepcopy(certificate)
    changed["basis_rank"] = True
    mutations.append(("Boolean basis rank", changed))
    for label, mutation in mutations:
        require_rejected(
            lambda mutation=mutation: verify_f7_minor_certificate(
                represented, mutation),
            error=MatroidPolynomialError, label=f"F7 {label} mutation",
        )

    report_mutation = deepcopy(report)
    report_mutation["matroid_and_typed_enumerators"]["epsilon_column_matroid"] \
        ["rank_oracle"] = True
    require_rejected(lambda: _exact_match(report_mutation, report),
                     error=Phase5VerificationError, label="Boolean report rank")
    diagram_mutation = deepcopy(diagram_coverage)
    diagram_mutation["branches"].pop()
    require_rejected(lambda: _exact_match(diagram_mutation, diagram_coverage),
                     error=Phase5VerificationError, label="omitted constructor branch")
    matroid_mutation = deepcopy(matroid_coverage)
    matroid_mutation["greene"]["entries"][0]["cap"] = ORBIT_CAP_CONTRACT
    require_rejected(lambda: _exact_match(matroid_mutation, matroid_coverage),
                     error=Phase5VerificationError, label="Greene cap mismatch")
    print("phase5 hostile JSON/files/Boolean/subclass/oversize mutations [ok]")
    print("phase5 diagram/PD/sign and F7 certificate mutations [ok]")


def check_family_and_documents() -> None:
    source = (ROOT / "matroid_polynomial.py").read_text(encoding="utf-8")
    parsed = ast.parse(source)
    imported = set()
    for node in ast.walk(parsed):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    _p5_require("syndrome_census" not in imported
                and "coset_macwilliams" not in imported,
                "matroid module imported affine-coset census data")
    document = (ROOT / "wiring_diagram.md").read_text(encoding="utf-8")
    normalized = " ".join(document.split())
    for marker in (
        "presentation-relative virtual wiring constructor",
        "apex-projected cancelled face",
        "orientation-double-cover convention",
        "RR-P5-DIAGRAM-CONSTRUCTION/V1",
        "EXP_INCONCLUSIVE",
        "correspondence attempt is not instantiated",
        "receives no attempt terminal",
        "no knot or link class",
        "no Reidemeister correspondence or completeness",
    ):
        _p5_require(marker in normalized, f"diagram theorem boundary lost: {marker}")
    _p5_require("matroid polynomial is presented as a link polynomial" not in source
                and "coset_counts_imported\": true" not in source.lower(),
                "matroid/link or affine-family quarantine was weakened")
    print("phase5 document scope and family separation [ok]")


def _validate_signed_phase5_artifacts(artifacts: object) -> None:
    _p5_require(type(artifacts) is list
                and all(type(item) is str for item in artifacts)
                and len(artifacts) == len(set(artifacts)),
                "signed Phase-5 artifacts have the wrong exact schema")
    artifact_set = set(artifacts)
    candidate = set(PHASE5_CANDIDATE_ARTIFACTS)
    _p5_require(candidate <= artifact_set,
                "signed Phase 5 lost a reviewed candidate artifact")
    _p5_require({
        "evidence/p5-phase-5.json",
        "evidence/p5-phase-5-constructor-terminal.json",
        "reviews/reviews.json",
        "reviews/finding-domains.json",
        "reviews/p5-phase-5-math-2.md",
        "reviews/p5-phase-5-eng-2.md",
    } <= artifact_set,
                "signed Phase 5 lacks aggregate, prerequisite, or review ledgers")
    extras = artifact_set - candidate
    _p5_require(all(
        artifact in {
            "evidence/p5-phase-5.json",
            "evidence/p5-phase-5-constructor-terminal.json",
            "reviews/reviews.json",
            "reviews/finding-domains.json",
        }
        or re.fullmatch(r"reviews/p5-phase-5-(?:math|eng)-[1-9][0-9]*\.md",
                        artifact)
        for artifact in extras
    ), "signed Phase 5 has an unauthorized appended artifact")


def _legal_phase5_status_review_ids(value: object) -> bool:
    return (type(value) is list
            and all(type(review_id) is str for review_id in value)
            and tuple(value) == PHASE5_FINAL_REVIEW_IDS)


def _validate_phase5_and_later(status: object, reviews: object,
                               taxonomy: object) -> None:
    validate_status(status, review_data=reviews)
    rows = {row["id"]: row for row in status["deliverables"]}
    p4 = rows["P5A-SYNDROME-CENSUS"]
    _p5_require(p4["state"] == "complete"
                and p4["evidence"] == ["evidence/p5-phase-4.json"]
                and p4["review_ids"] == ["P5A-P4-MATH-3", "P5A-P4-ENG-3"],
                "Phase 4 is not the exact signed prerequisite")
    p5 = rows["P5A-DIAGRAM-MATROID"]
    _p5_require(tuple(p5["acceptance"]) == PHASE5_ACCEPTANCE,
                "Phase-5 acceptance commands changed")
    correspondence = next(row for row in taxonomy["normative_rows"]
                          if row["id"] == "RR-P5-MOVE-CORRESPONDENCE/V1")
    if p5["state"] == "in_progress":
        _p5_require(tuple(p5["artifacts"]) == PHASE5_CANDIDATE_ARTIFACTS
                    and p5["evidence"] == [] and p5["review_ids"] == []
                    and p5["waiver"] is None
                    and correspondence["deferral"] is None,
                    "unsigned Phase-5 candidate metadata or deferral is not exact")
    else:
        _p5_require(p5["state"] == "complete",
                    "Phase 5 must be in progress or independently complete")
        _validate_signed_phase5_artifacts(p5["artifacts"])
        status_review_ids = tuple(p5["review_ids"])
        _p5_require(p5["evidence"] == [PHASE5_AGGREGATE_EVIDENCE_PATH]
                    and _legal_phase5_status_review_ids(p5["review_ids"])
                    and p5["waiver"] is None
                    and type(correspondence["deferral"]) is dict
                    and correspondence["deferral"]["type"] == "prerequisite"
                    and correspondence["deferral"]["prerequisite_row"] ==
                        "RR-P5-DIAGRAM-CONSTRUCTION/V1"
                    and correspondence["deferral"]["prerequisite_terminal"] ==
                        "EXP_INCONCLUSIVE"
                    and correspondence["deferral"]["terminal_record"] ==
                        PHASE5_TERMINAL_RECORD_PATH
                    and correspondence["deferral"]["terminal_record_sha256"] ==
                        PHASE5_TERMINAL_RECORD_SHA256
                    and correspondence["deferral"]["reviewer_ids"] ==
                        list(PHASE5_PREREQUISITE_REVIEW_IDS),
                    "signed Phase 5 lacks aggregate reviews or prerequisite deferral")
        _p5_require(_legal_phase5_status_review_ids(
                        list(PHASE5_FINAL_REVIEW_IDS))
                    and not _legal_phase5_status_review_ids(
                        list(PHASE5_PREREQUISITE_REVIEW_IDS))
                    and not _legal_phase5_status_review_ids([
                        PHASE5_FINAL_REVIEW_IDS[1],
                        PHASE5_FINAL_REVIEW_IDS[0],
                    ])
                    and correspondence["deferral"]["reviewer_ids"] ==
                        list(PHASE5_PREREQUISITE_REVIEW_IDS),
                    "final status reviews altered prerequisite reviewers")
        if status_review_ids == PHASE5_FINAL_REVIEW_IDS:
            _p5_require({
                "reviews/p5-phase-5-math-3.md",
                "reviews/p5-phase-5-eng-3.md",
            } <= set(p5["artifacts"]),
                "final Phase-5 status reviews lack their signed-state memos")
    for position, row_id in enumerate((
        "P5A-CLASSIFICATION-ASSEMBLIES", "P5A-INTEGRATION")):
        row = rows[row_id]
        prior = (rows["P5A-CLASSIFICATION-ASSEMBLIES"],)[:position]
        if row["state"] == "pending":
            _p5_require(row["artifacts"] == [] and row["evidence"] == []
                        and row["review_ids"] == [] and row["waiver"] is None,
                        f"pending later phase carries started metadata: {row_id}")
        elif row["state"] == "in_progress":
            _p5_require(bool(row["artifacts"]) and row["evidence"] == []
                        and row["review_ids"] == [] and row["waiver"] is None,
                        f"in-progress later phase is signed or empty: {row_id}")
        else:
            _p5_require(row["state"] == "complete" and bool(row["evidence"])
                        and len(row["review_ids"]) >= 2,
                        f"completed later phase lacks signed evidence: {row_id}")
        if row["state"] != "pending":
            _p5_require(p5["state"] == "complete"
                        and all(previous["state"] == "complete" for previous in prior),
                        f"later phase skipped a prerequisite: {row_id}")


def _override_document_sha256(value: object) -> str:
    return sha256(json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
        allow_nan=False,
    ).encode("ascii")).hexdigest()


def _check_signed_phase5_closeout(
    status: dict[str, object],
    taxonomy: dict[str, object],
    reviews: dict[str, object],
    findings: dict[str, object],
) -> None:
    p5 = next(row for row in status["deliverables"]
              if row["id"] == "P5A-DIAGRAM-MATROID")
    if p5["state"] != "complete":
        return
    terminal = _repository_json(PHASE5_TERMINAL_RECORD_PATH)
    expected_terminal = {
        "schema_version": 1,
        "record_type": "prerequisite_terminal",
        "fixture_only": False,
        "row_id": "RR-P5-DIAGRAM-CONSTRUCTION/V1",
        "terminal": "EXP_INCONCLUSIVE",
        "phase": 5,
        "deliverable_id": "P5A-DIAGRAM-MATROID",
        "review_ids": list(PHASE5_PREREQUISITE_REVIEW_IDS),
        "certificate": {
            "kind": "constructor_coverage_ledger",
            "path": "diagram_coverage.json",
            "sha256": DIAGRAM_COVERAGE_SHA256,
        },
    }
    _p5_require(terminal == expected_terminal
                and sha256((ROOT / PHASE5_TERMINAL_RECORD_PATH).read_bytes())
                    .hexdigest() == PHASE5_TERMINAL_RECORD_SHA256,
                "production constructor terminal record or SHA binding changed")

    correspondence = next(
        row for row in taxonomy["normative_rows"]
        if row["id"] == "RR-P5-MOVE-CORRESPONDENCE/V1")
    expected_deferral = {
        "type": "prerequisite",
        "scope": (
            "The conditional V1 move target remains OPEN, uninstantiated, "
            "unexecuted, and without an attempt terminal."
        ),
        "rationale": (
            "Constructor V1 ended EXP_INCONCLUSIVE rather than THM; its "
            "failed activation prerequisite prevents the correspondence attempt."
        ),
        "prerequisite_row": "RR-P5-DIAGRAM-CONSTRUCTION/V1",
        "prerequisite_terminal": "EXP_INCONCLUSIVE",
        "terminal_record": PHASE5_TERMINAL_RECORD_PATH,
        "terminal_record_sha256": PHASE5_TERMINAL_RECORD_SHA256,
        "phase": 5,
        "deliverable_id": "P5A-DIAGRAM-MATROID",
        "reviewer_ids": list(PHASE5_PREREQUISITE_REVIEW_IDS),
    }
    phase7_successor = (
        taxonomy["normative_rows_sha256"] == PHASE7_TAXONOMY_ROWS_SHA256)
    if phase7_successor:
        validate_live_unsigned_phase7_successor(taxonomy)
    _p5_require(correspondence["status"] ==
                    ("DEFERRED" if phase7_successor else "OPEN")
                and correspondence["deferral"] == expected_deferral,
                "conditional target lost its exact OPEN prerequisite deferral")

    aggregate = _repository_json(PHASE5_AGGREGATE_EVIDENCE_PATH)
    _p5_require(type(aggregate) is dict and tuple(aggregate) == (
                    "schema_version", "records")
                and aggregate["schema_version"] == 1
                and type(aggregate["records"]) is list
                and len(aggregate["records"]) == 1,
                "Phase-5 aggregate evidence root is malformed")
    aggregate_record = aggregate["records"][0]
    expected_frozen_reports = [
        {"path": "evidence/p5-phase-5-diagram-matroid.json",
         "sha256": REPORT_SHA256},
        {"path": "diagram_coverage.json",
         "sha256": DIAGRAM_COVERAGE_SHA256},
        {"path": "matroid_coverage.json",
         "sha256": MATROID_COVERAGE_SHA256},
        {"path": PHASE5_TERMINAL_RECORD_PATH,
         "sha256": PHASE5_TERMINAL_RECORD_SHA256},
    ]
    _p5_require(type(aggregate_record) is dict
                and set(aggregate_record) == {
                    "deliverable_id", "date", "result", "commands",
                    "frozen_reports", "review_ids"}
                and aggregate_record["deliverable_id"] ==
                    "P5A-DIAGRAM-MATROID"
                and aggregate_record["result"] == "pass"
                and aggregate_record["commands"] == [
                    {"command": PHASE5_ACCEPTANCE[0], "result": "pass"},
                    {"command": PHASE5_ACCEPTANCE[1], "result": "pass"},
                ]
                and aggregate_record["frozen_reports"] ==
                    expected_frozen_reports
                and aggregate_record["review_ids"] ==
                    list(PHASE5_PREREQUISITE_REVIEW_IDS),
                "Phase-5 aggregate evidence lost its exact terminal/scope bindings")

    review_index = {review["id"]: review for review in reviews["reviews"]}
    expected_reviews = {
        "P5A-P5-MATH-2": {
            "id": "P5A-P5-MATH-2", "phase": 5,
            "role": "mathematics_scope",
            "reviewer": "/root/phase5_math_review", "outcome": "clear",
            "counts": {"blockers": 0, "majors": 0, "minors": 0},
            "reviewed_deliverables": ["P5A-DIAGRAM-MATROID"],
            "findings": [], "closes": ["P5A5-MATH-001"],
        },
        "P5A-P5-ENG-2": {
            "id": "P5A-P5-ENG-2", "phase": 5,
            "role": "engineering", "reviewer": "/root/phase5_eng_review",
            "outcome": "clear",
            "counts": {"blockers": 0, "majors": 0, "minors": 0},
            "reviewed_deliverables": ["P5A-DIAGRAM-MATROID"],
            "findings": [], "closes": [
                "P5A5-ENG-001", "P5A5-ENG-002", "P5A5-ENG-003",
                "P5A5-ENG-004", "P5A5-ENG-005", "P5A5-ENG-006",
            ],
        },
        "P5A-P5-MATH-3": {
            "id": "P5A-P5-MATH-3", "phase": 5,
            "role": "mathematics_scope",
            "reviewer": "/root/phase5_math_review", "outcome": "clear",
            "counts": {"blockers": 0, "majors": 0, "minors": 0},
            "reviewed_deliverables": ["P5A-DIAGRAM-MATROID"],
            "findings": [], "closes": [],
        },
        "P5A-P5-ENG-3": {
            "id": "P5A-P5-ENG-3", "phase": 5,
            "role": "engineering", "reviewer": "/root/phase5_eng_review",
            "outcome": "clear",
            "counts": {"blockers": 0, "majors": 0, "minors": 0},
            "reviewed_deliverables": ["P5A-DIAGRAM-MATROID"],
            "findings": [], "closes": [],
        },
    }
    _p5_require(all(review_index[review_id] == expected
                    for review_id, expected in expected_reviews.items())
                and sha256((ROOT / "reviews/p5-phase-5-math-2.md").read_bytes())
                    .hexdigest() ==
                    "236517d7c71e00d64ef3bda32f4c6f09b9b6a03a2518174933569fa1665ca9b3"
                and sha256((ROOT / "reviews/p5-phase-5-eng-2.md").read_bytes())
                    .hexdigest() ==
                    "5799134efe8dc87186cde640f17d71e33aa3bd2d85c2a34c79da32ca4ed84605"
                and sha256((ROOT / "reviews/p5-phase-5-math-3.md").read_bytes())
                    .hexdigest() ==
                    "513f0f799f182b52d0d643762562f6d631355bf97e9d605136208def40c94c2b"
                and sha256((ROOT / "reviews/p5-phase-5-eng-3.md").read_bytes())
                    .hexdigest() ==
                    "27f399e361f772dc0eb849fea9efafc943f2ee94a408b0d85ab4364a61d39d87",
                "Phase-5 clear review records or frozen memos changed")

    phase5_closures = [event for event in findings["events"]
                       if event["phase"] == 5 and event["event"] == "closed"]
    _p5_require(phase5_closures == [{
        "sequence": 55, "event": "closed", "phase": 5,
        "role": "mathematics_scope",
        "reviewed_deliverables": ["P5A-DIAGRAM-MATROID"],
        "review_id": "P5A-P5-MATH-2",
        "finding_ids": ["P5A5-MATH-001"],
        "disposition": "closed",
    }, {
        "sequence": 56, "event": "closed", "phase": 5,
        "role": "engineering",
        "reviewed_deliverables": ["P5A-DIAGRAM-MATROID"],
        "review_id": "P5A-P5-ENG-2",
        "finding_ids": [
            "P5A5-ENG-001", "P5A5-ENG-002", "P5A5-ENG-003",
            "P5A5-ENG-004", "P5A5-ENG-005", "P5A5-ENG-006",
        ],
        "disposition": "closed",
    }], "Phase-5 finding closures are absent, reordered, or cross-role")
    print("phase5 signed terminal/deferral/aggregate/review closeout [ok]")


def _check_central_phase5_lifecycle_mutations(
    registry: dict[str, object],
    taxonomy: dict[str, object],
    status: dict[str, object],
    reviews: dict[str, object],
    plan: str,
    research: str,
) -> None:
    null_taxonomy = deepcopy(taxonomy)
    next(row for row in null_taxonomy["normative_rows"]
         if row["id"] == "RR-P5-MOVE-CORRESPONDENCE/V1")["deferral"] = None
    null_taxonomy_hash = _override_document_sha256(
        null_taxonomy["normative_rows"])
    null_taxonomy["normative_rows_sha256"] = null_taxonomy_hash
    completed_null = deepcopy(status)
    next(row for row in completed_null["deliverables"]
         if row["id"] == "P5A-DIAGRAM-MATROID")["state"] = "complete"
    with patch.object(claims_module, "EXPECTED_TAXONOMY_ROWS_SHA256",
                      null_taxonomy_hash):
        require_rejected(
            lambda: validate_registry_taxonomy(
                null_taxonomy, registry, plan, reviews, research,
                completed_null, require_signed_deferrals=True),
            label="central complete Phase 5 with null prerequisite deferral",
        )
    unsigned_status = deepcopy(status)
    next(row for row in unsigned_status["deliverables"]
         if row["id"] == "P5A-DIAGRAM-MATROID")["state"] = "in_progress"
    validate_taxonomy_deferrals(
        null_taxonomy, reviews, unsigned_status, require_signed_maximal=True)

    fixture_reviews = deepcopy(reviews)
    fixture_review_ids = ["P5A-P5-MATH-FIXTURE", "P5A-P5-ENG-FIXTURE"]
    fixture_reviews["reviews"].extend(({
        "id": fixture_review_ids[0],
        "phase": 5,
        "role": "mathematics_scope",
        "reviewer": "/root/phase5_math_fixture",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-DIAGRAM-MATROID"],
        "findings": [],
        "closes": ["P5A5-MATH-001"],
    }, {
        "id": fixture_review_ids[1],
        "phase": 5,
        "role": "engineering",
        "reviewer": "/root/phase5_eng_fixture",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-DIAGRAM-MATROID"],
        "findings": [],
        "closes": [
            "P5A5-ENG-001", "P5A5-ENG-002", "P5A5-ENG-003",
            "P5A5-ENG-004", "P5A5-ENG-005", "P5A5-ENG-006",
        ],
    }))
    validate_review_registry(fixture_reviews)

    certificate = constructor_attempt()[1]
    certificate_path = "diagram_coverage.json"
    certificate_sha256 = _override_document_sha256(certificate)
    terminal_record = {
        "schema_version": 1,
        "record_type": "prerequisite_terminal",
        "fixture_only": False,
        "row_id": "RR-P5-DIAGRAM-CONSTRUCTION/V1",
        "terminal": "EXP_INCONCLUSIVE",
        "phase": 5,
        "deliverable_id": "P5A-DIAGRAM-MATROID",
        "review_ids": fixture_review_ids,
        "certificate": {
            "kind": "constructor_coverage_ledger",
            "path": certificate_path,
            "sha256": certificate_sha256,
        },
    }
    terminal_record_path = "matroid_coverage.json"
    terminal_record_sha256 = _override_document_sha256(terminal_record)
    overrides = {
        terminal_record_path: terminal_record,
        certificate_path: certificate,
    }
    signed_taxonomy = deepcopy(taxonomy)
    correspondence = next(
        row for row in signed_taxonomy["normative_rows"]
        if row["id"] == "RR-P5-MOVE-CORRESPONDENCE/V1")
    correspondence["deferral"] = {
        "type": "prerequisite",
        "scope": (
            "The V1 move target remains uninstantiated after a failed "
            "constructor prerequisite."
        ),
        "rationale": (
            "Constructor V1 ended EXP_INCONCLUSIVE, so the conditional "
            "target has no attempt terminal."
        ),
        "prerequisite_row": "RR-P5-DIAGRAM-CONSTRUCTION/V1",
        "prerequisite_terminal": "EXP_INCONCLUSIVE",
        "terminal_record": terminal_record_path,
        "terminal_record_sha256": terminal_record_sha256,
        "phase": 5,
        "deliverable_id": "P5A-DIAGRAM-MATROID",
        "reviewer_ids": fixture_review_ids,
    }
    completed = deepcopy(status)
    next(row for row in completed["deliverables"]
         if row["id"] == "P5A-DIAGRAM-MATROID")["state"] = "complete"
    validate_taxonomy_deferrals(
        signed_taxonomy, fixture_reviews, completed,
        require_signed_maximal=True, allow_fixture=True,
        document_overrides=overrides)

    premature = deepcopy(status)
    next(row for row in premature["deliverables"]
         if row["id"] == "P5A-DIAGRAM-MATROID")["state"] = "in_progress"
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            signed_taxonomy, fixture_reviews, premature,
            require_signed_maximal=True, allow_fixture=True,
            document_overrides=overrides),
        label="central premature Phase-5 prerequisite deferral",
    )
    wrong_terminal = deepcopy(signed_taxonomy)
    next(row for row in wrong_terminal["normative_rows"]
         if row["id"] == "RR-P5-MOVE-CORRESPONDENCE/V1")["deferral"] \
        ["prerequisite_terminal"] = "THM-NEG"
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            wrong_terminal, fixture_reviews, completed,
            require_signed_maximal=True, allow_fixture=True,
            document_overrides=overrides),
        label="central wrong prerequisite terminal",
    )
    wrong_reviews = deepcopy(signed_taxonomy)
    next(row for row in wrong_reviews["normative_rows"]
         if row["id"] == "RR-P5-MOVE-CORRESPONDENCE/V1")["deferral"] \
        ["reviewer_ids"] = [fixture_review_ids[0], fixture_review_ids[0]]
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            wrong_reviews, fixture_reviews, completed,
            require_signed_maximal=True, allow_fixture=True,
            document_overrides=overrides),
        label="central wrong prerequisite review pair",
    )
    print("phase5 central pending/in-progress/complete deferral mutations [ok]")


def check_registry_and_lifecycle() -> None:
    registry = _repository_json("claims_registry.json")
    taxonomy = _repository_json("registry_taxonomy.json")
    status = _repository_json("implementation_status.json")
    reviews = _repository_json("reviews/reviews.json")
    findings = _repository_json("reviews/finding-domains.json")
    historical = _repository_json("historical_threads.json")
    plan = (ROOT / "plan-5.md").read_text(encoding="utf-8")
    research = (ROOT / "research-registry.md").read_text(encoding="utf-8")
    validate_registry(registry)
    validate_review_registry(reviews)
    review_index = {review["id"]: review for review in reviews["reviews"]}
    _p5_require(review_index["P5A-P5-MATH-1"]["outcome"] == "not_clear"
                and review_index["P5A-P5-MATH-1"]["findings"] == [
                    "P5A5-MATH-001"]
                and review_index["P5A-P5-ENG-1"]["outcome"] == "not_clear"
                and review_index["P5A-P5-ENG-1"]["findings"] == [
                    "P5A5-ENG-001", "P5A5-ENG-002", "P5A5-ENG-003",
                    "P5A5-ENG-004", "P5A5-ENG-005", "P5A5-ENG-006",
                ],
                "round-1 Phase-5 NOT CLEAR findings are not registered exactly")
    _validate_phase5_and_later(status, reviews, taxonomy)
    disposition_ids = validate_registry_taxonomy(
        taxonomy, registry, plan, reviews, research, status,
        require_signed_deferrals=True)
    validate_historical_threads(historical, registry, taxonomy, disposition_ids)
    closure_phase = _finding_closure_phase(status)
    validate_finding_domains(findings, reviews, maximum_phase=closure_phase)
    phase5_open_events = [
        event for event in findings["events"]
        if event["phase"] == 5 and event["event"] == "opened"
    ]
    _p5_require([event["review_id"] for event in phase5_open_events] == [
                    "P5A-P5-MATH-1", "P5A-P5-ENG-1"]
                and all(event["disposition"] == "open"
                        for event in phase5_open_events),
                "round-1 Phase-5 finding events are absent or rewritten")
    _check_signed_phase5_closeout(status, taxonomy, reviews, findings)
    _check_central_phase5_lifecycle_mutations(
        registry, taxonomy, status, reviews, plan, research)
    synthetic_complete = deepcopy(status)
    next(row for row in synthetic_complete["deliverables"]
         if row["id"] == "P5A-DIAGRAM-MATROID")["state"] = "complete"
    _p5_require(_finding_closure_phase(synthetic_complete) == 5
                and closure_phase == (5 if next(
                    row for row in status["deliverables"]
                    if row["id"] == "P5A-DIAGRAM-MATROID")["state"] ==
                    "complete" else 4),
                "signed Phase 5 would fail to close its finding domain")

    claims = {claim["id"]: claim for claim in registry["claims"]}
    exact_ids = {
        "P5A-EPSILON-MATROID-RANK-U2-GF2",
        "P5A-SYZYGY-CODE-SHELLS-U2-GF2-WLE4",
    }
    _p5_require(exact_ids <= set(claims)
                and all(claims[claim_id]["status"] == "comp_chart"
                        and claims[claim_id]["context"]["base_ring"] == "GF(2)"
                        and claims[claim_id]["context"]["matrix_format"] ==
                            "<2,2,2>"
                        for claim_id in exact_ids),
                "exact Phase-5 rank/shell claims are absent or over-scoped")
    taxonomy_rows = {row["id"]: row for row in taxonomy["normative_rows"]}
    phase7_successor = (
        taxonomy["normative_rows_sha256"] == PHASE7_TAXONOMY_ROWS_SHA256)
    if phase7_successor:
        validate_live_unsigned_phase7_successor(taxonomy)
    _p5_require((phase7_successor
                 or all(row["status"] == "OPEN"
                        for row in taxonomy_rows.values()))
                and taxonomy_rows["RR-P5-GREENE-SLICES"]["coverage"]["cap"]
                    == GREENE_CAP_CONTRACT
                and taxonomy_rows["RR-P5-DIAGRAM-CONSTRUCTION/V1"]
                    ["coverage"]["cap"] == CONSTRUCTOR_CAP_CONTRACT
                and taxonomy_rows["RR-P5-DIAGRAM-CONSTRUCTION/V1"]
                    ["analysis_context"]["base_ring"] == "Q"
                and taxonomy_rows["RR-P5-DIAGRAM-CONSTRUCTION/V1"]
                    ["analysis_context"]["characteristic"] == 0
                and taxonomy_rows["RR-P5-MOVE-CORRESPONDENCE/V1"]
                    ["analysis_context"]["base_ring"] == "Q"
                and taxonomy_rows[
                    "RR-P7-COMPLETE-DUAL-SHELLS/ORBIT-COMPRESSION"]
                    ["coverage"]["cap"] == ORBIT_CAP_CONTRACT
                and taxonomy_rows["RR-P5-TAIT"]["coverage"]["branch_ids"]
                    == list(TAIT_BRANCHES)
                and taxonomy_rows["RR-P5-DIAGRAM-CONSTRUCTION/V1"]
                    ["coverage"]["branch_ids"] == list(CONSTRUCTOR_BRANCHES),
                "taxonomy status, cap, or Phase-5 branch domains were promoted")
    for marker in (
        "RR-P5-DIAGRAM-CONSTRUCTION/V1",
        "RR-P5-MOVE-CORRESPONDENCE/V1",
        "RR-P5-GREENE-SLICES",
        "RR-P7-COMPLETE-DUAL-SHELLS/ORBIT-COMPRESSION",
        "RR-P5-TAIT",
        "THM-NEG",
        "exact F7 forbidden minor",
        "no attempt terminal",
        "No matroid polynomial is presented as a link polynomial",
    ):
        _p5_require(marker in research, f"research outcome ledger lost {marker}")
    print("phase5 registry, terminal legality, and monotone lifecycle [ok]")


def check_subprocesses() -> None:
    for command, markers in (
        (["python", "wiring_diagram.py"], (
            "Plan-5 diagram constructor: EXP_INCONCLUSIVE",
            "move correspondence attempt: NOT INSTANTIATED",
        )),
        (["python", "-O", "wiring_diagram.py"], (
            "Plan-5 diagram constructor: EXP_INCONCLUSIVE",
        )),
        (["python", "matroid_polynomial.py"], (
            "epsilon column matroid: 1000 labeled elements, rank 64 [ok]",
            "graphic Tait convention: THM-NEG by exact F7 minor [ok]",
        )),
        (["python", "-O", "matroid_polynomial.py"], (
            "typed Greene slices: EXP_INCONCLUSIVE",
        )),
    ):
        process = subprocess.run(
            command, cwd=ROOT, text=True, capture_output=True, timeout=30,
            check=False,
        )
        _p5_require(process.returncode == 0
                    and all(marker in process.stdout for marker in markers)
                    and process.stderr == "",
                    f"subprocess failed or lost marker: {' '.join(command)}")
    print("phase5 core scripts normal and optimized modes [ok]")


def main() -> None:
    report, diagram_coverage, matroid_coverage = check_frozen_reports()
    check_diagram_core(report, diagram_coverage)
    check_matroid_core(report, matroid_coverage)
    check_numeric_cap_mutations(report, diagram_coverage, matroid_coverage)
    check_hostile_inputs_and_mutations(report, diagram_coverage, matroid_coverage)
    check_family_and_documents()
    check_registry_and_lifecycle()
    check_subprocesses()
    print("P5 PHASE 5 CHECKS PASS")


if __name__ == "__main__":
    main()
