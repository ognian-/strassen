#!/usr/bin/env python3
"""Optimization-safe Plan-5 Phase-1 exact symmetry acceptance gates."""

from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from gadget_isotropy import U2Isotropy, _build_u2_isotropy

from symmetry_decomposition import (
    DEFAULT_REPORT,
    MAX_JSON_INTEGER_DIGITS,
    MAX_REPORT_BYTES,
    SCOPE_STATEMENT,
    SymmetryVerificationError,
    _gate_one,
    build_report_for_declared_action,
    fixed_space_mutation,
    load_report,
    orbit_assignment_mutation,
    verify_report,
    verify_report_against_expected,
)
from validate_claims import (
    validate_finding_domains,
    validate_registry,
    validate_registry_taxonomy,
    validate_review_registry,
    validate_status,
)
from p5_phase7_checks import (
    EXPECTED_NORMATIVE_ROWS_SHA256 as PHASE7_TAXONOMY_ROWS_SHA256,
    validate_live_unsigned_phase7_successor,
)
from verification import require, require_rejected


ROOT = Path(__file__).resolve().parent
CANONICAL_REPORT_SHA256 = (
    "a9546bed976ddd081b0ce133b23bc33b0c4fafa92576ea795fb1dbc8f832b574"
)


def _load_json(relative: str) -> dict[str, object]:
    data = json.loads((ROOT / relative).read_text(encoding="utf-8"))
    require(type(data) is dict, f"{relative} root must be an object")
    return data


def _row(rows: list[dict[str, object]], row_id: str) -> dict[str, object]:
    matches = [row for row in rows if row.get("id") == row_id]
    require(len(matches) == 1, f"expected exactly one row {row_id}")
    return matches[0]


def _check_exact_report(report: dict[str, object]) -> None:
    require(report["implementation_state"]
            == "implemented_pending_independent_review"
            and report["review_state"] == "pending",
            "reviewed report lost its creation-time pre-signature state")
    gate = report["gate_1_epsilon_equivariance"]
    require(gate["executed_before_downstream_computation"] is True,
            "Gate 1 is not recorded as the first computation")
    require(gate["declared_order"] == 16
            and gate["residual_verified_order"] == 16,
            "Gate 1 did not retain the exact verified G16 action")
    require(gate["failed_elements"] == []
            and gate["total_gadget_element_equalities_checked"] == 16_000,
            "Gate 1 lacks complete 16-by-1,000 coverage")
    require(gate["declared_paired_group_validated"] is True
            and gate["declared_action_fully_equivariant"] is True
            and gate["total_equivariance_equalities_attempted"] == 16_000
            and gate["total_equivariance_equalities_satisfied"] == 16_000
            and gate["total_equivariance_equalities_failed"] == 0,
            "production Gate-1 counters do not reconcile exactly")
    require(all(record["equivariant"] is True
                and record["gadget_checks_completed"] == 1_000
                and record["equivariance_equalities_attempted"] == 1_000
                and record["equivariance_equalities_satisfied"] == 1_000
                and record["equivariance_equalities_failed"] == 0
                and record["tensor_coordinate_count"] == 64
                for record in gate["declared_elements"]),
            "one declared element lacks complete paired equivariance evidence")

    actual = report["actual_acting_group"]
    require(actual["order"] == 16 and actual["scope"] == SCOPE_STATEMENT,
            "actual acting group or scope is not persisted")
    require(len(actual["paired_action_digests"]) == 16,
            "actual acting group lacks per-element action digests")

    points = report["point_orbits"]
    full = points["full_gadget_domain"]
    covering = points["goal_covering_domain"]
    require((full["size"], full["orbit_count"], full["orbit_size_histogram"])
            == (1_000, 82, {"4": 8, "8": 27, "16": 47}),
            "full gadget orbit table changed")
    require((covering["size"], covering["orbit_count"],
             covering["orbit_size_histogram"])
            == (448, 36, {"4": 4, "8": 10, "16": 22}),
            "goal-covering orbit table changed")
    cycle_index = points["cycle_index_reconciliation"]
    require(cycle_index["full_weight_1_subset_orbits"] == 82
            and cycle_index["goal_covering_weight_1_subset_orbits"] == 36
            and cycle_index[
                "production_g16_orbit_census_reconciliation_applicable"
            ] is True,
            "point orbits do not reconcile with cycle-index weight one")

    atoms = report["move_atom_orbits"]
    require(atoms["atom_count"] == 34_500
            and atoms["weight_strata"] == {"3": 3_000, "4": 31_500},
            "move-atom fixture totals changed")
    require(atoms["orbit_count"] == 2_334
            and atoms["orbit_size_histogram"]
            == {"2": 2, "4": 28, "8": 310, "16": 1_994},
            "move-atom orbit totals changed")
    require(atoms["orbit_weight_size_histogram"] == {
        "weight-3/size-4": 8,
        "weight-3/size-8": 65,
        "weight-3/size-16": 153,
        "weight-4/size-2": 2,
        "weight-4/size-4": 20,
        "weight-4/size-8": 245,
        "weight-4/size-16": 1_841,
    }, "move-atom orbit/weight refinement changed")
    regularity = atoms["regularity_refinement"]
    require(regularity["incidence_total"] == 135_000
            and regularity["every_gadget_all_atoms"] == 135
            and regularity["every_gadget_weight_3_atoms"] == 9
            and regularity["every_gadget_weight_4_atoms"] == 126,
            "per-gadget 135-regularity does not reconcile")
    require(len(regularity["per_gadget_orbit"]) == 82,
            "regularity lacks a record for every gadget orbit")

    fixed = report["fixed_spaces"]
    require(fixed["dimensions"] == {
        "gadget_module": 1_000,
        "tensor_module": 64,
        "gadget_evaluation_rank": 64,
        "syzygy_kernel": 936,
        "atom_module": 34_500,
        "atom_boundary_image": 936,
        "relator_kernel": 33_564,
    }, "module rank/nullity totals changed")
    per_element = fixed["per_element"]
    require([row["gadget_module"]["g_plus_identity_nullity"]
             for row in per_element] == [
        1000, 520, 520, 520, 520, 520, 504, 504,
        520, 504, 252, 252, 252, 252, 520, 504,
    ], "gadget fixed-space table changed")
    expected_syzygy = [
        936, 488, 484, 484, 484, 484, 472, 472,
        488, 472, 236, 236, 236, 236, 488, 472,
    ]
    require([row["syzygy_kernel"]["g_plus_identity_nullity"]
             for row in per_element] == expected_syzygy,
            "syzygy fixed-space table changed")
    require([row["atom_boundary_image"]["g_plus_identity_nullity"]
             for row in per_element] == expected_syzygy,
            "boundary-image and syzygy fixed spaces disagree")
    require([row["atom_module"]["g_plus_identity_nullity"]
             for row in per_element] == [
        34500, 17540, 17345, 17345, 17345, 17345, 17292, 17292,
        17540, 17292, 8647, 8647, 8647, 8647, 17540, 17292,
    ], "atom fixed-space table changed")
    require([row["relator_kernel"]["g_plus_identity_nullity"]
             for row in per_element] == [
        33564, 17052, 16873, 16873, 16873, 16873, 16820, 16820,
        17052, 16820, 8411, 8411, 8411, 8411, 17052, 16820,
    ], "relator fixed-space table changed")
    require(all(row["rank_nullity_reconciled"] is True for row in per_element),
            "a per-element rank/nullity reconciliation failed")
    invariants = fixed["invariant_sections"]
    require(invariants["full_group"] == {
        "gadget_module": 82,
        "gadget_invariant_evaluation_rank": 6,
        "syzygy_kernel": 76,
        "atom_module": 2_334,
        "fixed_atom_boundary_rank": 70,
        "relator_kernel": 2_264,
        "fixed_boundary_image_defect": 6,
    }, "full-group invariant-section table changed")
    require(len(invariants["cyclic_subgroups"]) == 14,
            "cyclic-subgroup invariant table is incomplete")

    toggles = report["toggle_explanation_targets"]
    neutral = toggles["neutral_weight_4_toggles_at_naive_source"]
    require(neutral["count"] == 24
            and neutral["is_union_of_atom_orbits"] is True
            and sorted(record["orbit_size"] for record in neutral["orbit_records"])
            == [8, 16]
            and neutral["arbitrary_source_neutrality_claimed"] is False,
            "neutral-toggle orbit statement changed scope or value")
    dstar = toggles["dstar_greedy_basis_support"]
    require(dstar["basis_vector_count"] == 25
            and dstar["greedy_basis_dimension"] == 936
            and dstar["greedy_basis_weight"] == 3
            and dstar["reconstruction_matches_dstar"] is True
            and dstar["support_set_orbit_size"] == 8
            and dstar["support_set_stabilizer_order"] == 2
            and dstar["exact_word_distance_claimed"] is False,
            "d* basis-support orbit/stabilizer certificate changed")

    tangent = report["gf2_brent_tangent_recomputation"]
    require((tangent["equation_count"], tangent["variable_count"],
             tangent["jacobian_rank"], tangent["jacobian_nullity"])
            == (64, 84, 61, 23),
            "fresh GF(2) Brent-Jacobian table changed")
    require(tangent["declared_action_parameter_count"] == 26
            and tangent["declared_action_orbit_tangent_rank"] == 23
            and tangent["declared_action_parameter_kernel_dimension"] == 3
            and tangent["first_order_quotient_dimension"] == 0,
            "fresh GF(2) orbit-tangent table changed")
    require(len(tangent["jacobian_rows_hex"]) == 64
            and len(tangent["jacobian_kernel_basis_hex"]) == 23
            and len(tangent["declared_action_tangent_vectors_hex"]) == 26,
            "GF(2) tangent report omitted its exact matrices/bases")
    comparison = tangent["characteristic_zero_reference_data_only"]
    require(comparison["agrees_with_fresh_GF2_values"] is True
            and comparison["inherited_as_GF2_claim"] is False
            and comparison["comparison_is_data_only"] is True,
            "characteristic-zero comparison was promoted or mislabelled")
    require(tangent["parent_row"]["state"] == "OPEN"
            and tangent["phase_6_consumer"]["state"] == "OPEN",
            "tangent recomputation improperly closed a parent or Phase-6 row")
    require(report["report_input_policy"] == {
        "maximum_bytes": MAX_REPORT_BYTES,
        "maximum_integer_digits": MAX_JSON_INTEGER_DIGITS,
        "regular_non_symlink_file_required": True,
        "bounded_binary_read": True,
        "utf8_required": True,
        "duplicate_object_keys_rejected": True,
        "floating_and_nonfinite_numbers_rejected": True,
        "recursive_exact_types_and_keys_required": True,
    }, "report input policy is incomplete or unbounded")


def _check_proper_residual_path() -> None:
    production_action, masks, goal = _build_u2_isotropy()
    tensor_identity = tuple(range(64))
    adversarial_action = U2Isotropy(
        production_action.gadget_permutations,
        (tensor_identity,) * production_action.order,
        production_action.goal_covering_indices,
    )
    residual_report = build_report_for_declared_action(
        adversarial_action, masks, goal
    )
    gate = residual_report["gate_1_epsilon_equivariance"]
    require(gate["declared_order"] == 16
            and gate["declared_paired_group_validated"] is True
            and gate["declared_action_fully_equivariant"] is False
            and gate["residual_verified_element_indices"] == [0]
            and gate["residual_verified_element_labels"] == ["g00"]
            and gate["residual_verified_order"] == 1
            and gate["failed_elements"] == [f"g{index:02d}" for index in range(1, 16)]
            and gate["result"] == "residual-pass",
            "proper residual subgroup was not selected exactly")
    require(gate["total_equivariance_equalities_attempted"] == 16_000
            and gate["total_equivariance_equalities_satisfied"] == 1_312
            and gate["total_equivariance_equalities_failed"] == 14_688,
            "proper-residual equality counters do not reconcile")
    failed = [record for record in gate["declared_elements"]
              if not record["equivariant"]]
    expected_failed_profiles = [
        ("g01", 40, 960, 0), ("g02", 40, 960, 0),
        ("g03", 40, 960, 0), ("g04", 40, 960, 1),
        ("g05", 40, 960, 0), ("g06", 8, 992, 0),
        ("g07", 8, 992, 0), ("g08", 40, 960, 0),
        ("g09", 8, 992, 0), ("g10", 0, 1_000, 0),
        ("g11", 0, 1_000, 0), ("g12", 0, 1_000, 0),
        ("g13", 0, 1_000, 0), ("g14", 40, 960, 0),
        ("g15", 8, 992, 0),
    ]
    require(len(failed) == 15
            and all(record["gadget_checks_completed"] == 1_000
                    and record["equivariance_equalities_attempted"] == 1_000
                    and record["equivariance_equalities_satisfied"]
                    + record["equivariance_equalities_failed"] == 1_000
                    and record["equivariance_equalities_failed"] > 0
                    for record in failed),
            "failed elements lack exact full-coverage counters")
    require([
        (record["label"], record["equivariance_equalities_satisfied"],
         record["equivariance_equalities_failed"],
         record["first_failing_gadget"])
        for record in failed
    ] == expected_failed_profiles,
            "proper-residual Gate-1 failure profile changed")

    actual = residual_report["actual_acting_group"]
    require(actual["order"] == 1 and actual["element_labels"] == ["g00"],
            "proper residual was not persisted as the actual group")
    points = residual_report["point_orbits"]
    require(points["acting_group_order"] == 1
            and points["full_gadget_domain"]["orbit_count"] == 1_000
            and points["full_gadget_domain"]["orbit_size_histogram"] == {"1": 1_000}
            and points["goal_covering_domain"]["orbit_count"] == 448
            and points["goal_covering_domain"]["orbit_size_histogram"] == {"1": 448}
            and points["cycle_index_reconciliation"][
                "production_g16_orbit_census_reconciliation_applicable"
            ] is False,
            "proper residual point orbits or Burnside reconciliation are wrong")
    atoms = residual_report["move_atom_orbits"]
    require(atoms["acting_group_order"] == 1
            and atoms["orbit_count"] == 34_500
            and atoms["orbit_size_histogram"] == {"1": 34_500}
            and len(atoms["regularity_refinement"]["per_gadget_orbit"]) == 1_000,
            "proper residual atom or regularity data were not propagated")
    fixed = residual_report["fixed_spaces"]
    require(fixed["acting_group_order"] == 1
            and len(fixed["per_element"]) == 1
            and fixed["per_element"][0]["syzygy_kernel"][
                "g_plus_identity_nullity"
            ] == 936
            and fixed["per_element"][0]["relator_kernel"][
                "g_plus_identity_nullity"
            ] == 33_564
            and fixed["invariant_sections"]["full_group"] == {
                "gadget_module": 1_000,
                "gadget_invariant_evaluation_rank": 64,
                "syzygy_kernel": 936,
                "atom_module": 34_500,
                "fixed_atom_boundary_rank": 936,
                "relator_kernel": 33_564,
                "fixed_boundary_image_defect": 0,
            }
            and len(fixed["invariant_sections"]["cyclic_subgroups"]) == 1,
            "proper residual fixed/invariant data were not reconciled")
    toggles = residual_report["toggle_explanation_targets"]
    neutral = toggles["neutral_weight_4_toggles_at_naive_source"]
    dstar = toggles["dstar_greedy_basis_support"]
    require(toggles["acting_group_order"] == 1
            and len(neutral["orbit_records"]) == 24
            and all(record["orbit_size"] == 1
                    and record["stabilizer_order"] == 1
                    for record in neutral["orbit_records"])
            and dstar["support_set_orbit_size"] == 1
            and dstar["support_set_stabilizer_order"] == 1
            and dstar["support_set_stabilizer_labels"] == ["g00"],
            "proper residual toggle orbit/stabilizer data were not propagated")

    encoded = (json.dumps(residual_report, indent=2, sort_keys=True) + "\n").encode()
    require(len(encoded) <= MAX_REPORT_BYTES,
            "worst supported proper-residual report exceeds the documented cap")
    with TemporaryDirectory() as directory:
        path = Path(directory) / "residual-report.json"
        path.write_bytes(encoded)
        loaded = load_report(path)
        verify_report_against_expected(loaded, residual_report)


def _check_declared_action_rejections() -> None:
    production_action, masks, goal = _build_u2_isotropy()
    gadget_identity = tuple(range(1_000))
    tensor_identity = tuple(range(64))
    gadget_constant = (0,) * 1_000
    tensor_constant = (0,) * 64

    def single(gadget: object, tensor: object) -> U2Isotropy:
        return U2Isotropy(
            (gadget,),  # type: ignore[arg-type]
            (tensor,),  # type: ignore[arg-type]
            production_action.goal_covering_indices,
        )

    malformed_actions = [
        (
            "gadget identity-plus-constant transformation monoid",
            U2Isotropy(
                (gadget_identity, gadget_constant),
                (tensor_identity, tensor_identity),
                production_action.goal_covering_indices,
            ),
        ),
        (
            "tensor identity-plus-constant transformation monoid",
            U2Isotropy(
                (gadget_identity, gadget_identity),
                (tensor_identity, tensor_constant),
                production_action.goal_covering_indices,
            ),
        ),
        ("negative gadget coordinate", single((-1,) + gadget_identity[1:],
                                               tensor_identity)),
        ("boolean gadget coordinate", single((False,) + gadget_identity[1:],
                                              tensor_identity)),
        ("non-integer gadget coordinate", single(("0",) + gadget_identity[1:],
                                                  tensor_identity)),
        ("out-of-range gadget coordinate", single((65_536,) + gadget_identity[1:],
                                                   tensor_identity)),
        ("short gadget action", single(gadget_identity[:-1], tensor_identity)),
        ("non-tuple gadget action", single(list(gadget_identity), tensor_identity)),
        ("negative tensor coordinate", single(gadget_identity,
                                               (-1,) + tensor_identity[1:])),
        ("boolean tensor coordinate", single(gadget_identity,
                                              (False,) + tensor_identity[1:])),
        ("non-integer tensor coordinate", single(gadget_identity,
                                                  ("0",) + tensor_identity[1:])),
        ("out-of-range tensor coordinate", single(gadget_identity,
                                                   (256,) + tensor_identity[1:])),
        ("short tensor action", single(gadget_identity, tensor_identity[:-1])),
        ("non-tuple tensor action", single(gadget_identity, list(tensor_identity))),
        (
            "non-tuple gadget action collection",
            U2Isotropy(  # type: ignore[arg-type]
                [gadget_identity], (tensor_identity,),
                production_action.goal_covering_indices,
            ),
        ),
        (
            "non-tuple tensor action collection",
            U2Isotropy(  # type: ignore[arg-type]
                (gadget_identity,), [tensor_identity],
                production_action.goal_covering_indices,
            ),
        ),
    ]
    for label, malformed_action in malformed_actions:
        require_rejected(
            lambda malformed_action=malformed_action: _gate_one(
                malformed_action, masks, goal
            ),
            label=label,
            error=SymmetryVerificationError,
        )

    tensor_swap = (1, 0) + tensor_identity[2:]
    tensor_cycle = (1, 2, 0) + tensor_identity[3:]
    invalid_group_actions = [
        (
            "duplicate paired action",
            U2Isotropy(
                (gadget_identity, gadget_identity),
                (tensor_identity, tensor_identity),
                production_action.goal_covering_indices,
            ),
        ),
        (
            "missing paired identity",
            U2Isotropy(
                (gadget_identity,), (tensor_swap,),
                production_action.goal_covering_indices,
            ),
        ),
        (
            "non-closed paired action",
            U2Isotropy(
                (gadget_identity, gadget_identity),
                (tensor_identity, tensor_cycle),
                production_action.goal_covering_indices,
            ),
        ),
    ]
    for label, invalid_action in invalid_group_actions:
        require_rejected(
            lambda invalid_action=invalid_action: _gate_one(
                invalid_action, masks, goal
            ),
            label=label,
            error=SymmetryVerificationError,
        )


def _root_mutation(report: dict[str, object], key: str, value: object) -> dict[str, object]:
    fixture = deepcopy(report)
    fixture[key] = value
    return fixture


def _missing_root_key(report: dict[str, object], key: str) -> dict[str, object]:
    fixture = deepcopy(report)
    fixture.pop(key)
    return fixture


def _check_strict_schema_and_loader(
    report: dict[str, object], expected: dict[str, object]
) -> None:
    for label, fixture in (
        ("boolean substituted for integer", _root_mutation(report, "schema_version", True)),
        ("float substituted for integer", _root_mutation(report, "phase", 1.0)),
        ("nonfinite substituted for integer", _root_mutation(report, "phase", float("nan"))),
        ("required root key removed", _missing_root_key(report, "commands")),
        ("extra root key inserted", _root_mutation(report, "unexpected", 0)),
    ):
        require_rejected(
            lambda fixture=fixture: verify_report_against_expected(fixture, expected),
            label=label,
            error=SymmetryVerificationError,
        )

    with TemporaryDirectory() as directory:
        root = Path(directory)

        def rejected_bytes(name: str, payload: bytes, label: str) -> None:
            path = root / name
            path.write_bytes(payload)
            require_rejected(
                lambda: load_report(path), label=label,
                error=SymmetryVerificationError,
            )

        rejected_bytes(
            "duplicate.json", b'{"schema_version":1,"schema_version":1}',
            "duplicate JSON object key",
        )
        rejected_bytes("float.json", b'{"phase":1.0}', "floating JSON number")
        rejected_bytes("nonfinite.json", b'{"phase":NaN}', "nonfinite JSON number")
        rejected_bytes(
            "overlong-int.json",
            b'{"phase":' + b"1" * (MAX_JSON_INTEGER_DIGITS + 1) + b"}",
            "overlong JSON integer token",
        )
        rejected_bytes("utf8.json", b"\xff", "invalid UTF-8 report")
        rejected_bytes("malformed.json", b"{", "malformed JSON report")
        rejected_bytes(
            "recursive.json", b"[" * 2_000 + b"]" * 2_000,
            "excessively recursive JSON report",
        )

        oversized = root / "oversized.json"
        with oversized.open("wb") as stream:
            stream.seek(MAX_REPORT_BYTES)
            stream.write(b"x")
        require_rejected(
            lambda: load_report(oversized), label="oversized report input",
            error=SymmetryVerificationError,
        )
        require_rejected(
            lambda: load_report(root), label="directory report input",
            error=SymmetryVerificationError,
        )
        target = root / "target.json"
        target.write_bytes(b"{}")
        if hasattr(os, "symlink"):
            link = root / "report-link.json"
            os.symlink(target, link)
            require_rejected(
                lambda: load_report(link), label="symlink report input",
                error=SymmetryVerificationError,
            )
        if hasattr(os, "mkfifo"):
            fifo = root / "report-fifo.json"
            os.mkfifo(fifo)
            require_rejected(
                lambda: load_report(fifo), label="FIFO report input",
                error=SymmetryVerificationError,
            )


def _check_legacy_cycle_index() -> None:
    completed = subprocess.run(
        [sys.executable, "orbit_census.py"], cwd=ROOT,
        text=True, capture_output=True, timeout=90, check=False,
    )
    require(completed.returncode == 0,
            f"orbit_census.py failed: {completed.stderr[-500:]}")
    match = re.search(r"(?m)^\s*1\s+(\d+)\s+(\d+)\s*$", completed.stdout)
    require(match is not None and match.groups() == ("82", "36"),
            "legacy cycle-index weight-one totals do not match Phase 1")


def _check_records_and_boundaries() -> None:
    registry = _load_json("claims_registry.json")
    status = _load_json("implementation_status.json")
    taxonomy = _load_json("registry_taxonomy.json")
    reviews = _load_json("reviews/reviews.json")
    finding_domains = _load_json("reviews/finding-domains.json")
    research = (ROOT / "research-registry.md").read_text(encoding="utf-8")
    plan = (ROOT / "plan-5.md").read_text(encoding="utf-8")
    validate_registry(registry)
    validate_status(status, review_data=reviews)
    review_index = validate_review_registry(reviews)
    validate_finding_domains(finding_domains, reviews)
    validate_registry_taxonomy(taxonomy, registry, plan, reviews, research, status)

    phase0 = _row(status["deliverables"], "P5A-REGISTRY")
    require(phase0["state"] == "complete"
            and phase0["review_ids"] == ["P5A-P0-MATH-6", "P5A-P0-ENG-6"],
            "Phase-0 closure or signed review pins changed")
    phase1 = _row(status["deliverables"], "P5A-SYMMETRY")
    require(phase1 == {
        "id": "P5A-SYMMETRY",
        "phase": 1,
        "required": True,
        "state": "complete",
        "artifacts": [
            "symmetry_decomposition.py", "symmetry_decomposition.md",
            "p5_phase1_checks.py", "p5_phase0_checks.py",
            "evidence/p5-phase-1-symmetry.json",
            "evidence/p5-phase-1.json", "implementation_status.json",
            "validate_claims.py", "reviews/reviews.json",
            "reviews/finding-domains.json",
            "reviews/p5-phase-1-math-1.md",
            "reviews/p5-phase-1-eng-1.md",
            "reviews/p5-phase-1-math-2.md",
            "reviews/p5-phase-1-eng-2.md",
            "reviews/p5-phase-1-math-3.md",
            "reviews/p5-phase-1-eng-3.md",
        ],
        "acceptance": [
            "python p5_phase1_checks.py",
            "python -O p5_phase1_checks.py",
        ],
        "evidence": ["evidence/p5-phase-1.json"],
        "review_ids": ["P5A-P1-MATH-3", "P5A-P1-ENG-3"],
        "waiver": None,
    }, "Phase-1 signed status row changed")
    aggregate_evidence = _load_json("evidence/p5-phase-1.json")
    require(aggregate_evidence == {
        "schema_version": 1,
        "records": [{
            "deliverable_id": "P5A-SYMMETRY",
            "date": "2026-08-07",
            "result": "pass",
            "commands": [
                {"command": "python p5_phase1_checks.py", "result": "pass"},
                {"command": "python -O p5_phase1_checks.py", "result": "pass"},
            ],
            "review_ids": ["P5A-P1-MATH-3", "P5A-P1-ENG-3"],
        }],
    }, "Phase-1 aggregate evidence changed")
    later_deliverables = {
        "P5A-PROP-SIGNATURE": 2,
        "P5A-TRANSITION-PRESENTATION": 3,
        "P5A-SYNDROME-CENSUS": 4,
        "P5A-DIAGRAM-MATROID": 5,
        "P5A-CLASSIFICATION-ASSEMBLIES": 6,
        "P5A-INTEGRATION": 7,
    }
    if taxonomy["normative_rows_sha256"] == PHASE7_TAXONOMY_ROWS_SHA256:
        validate_live_unsigned_phase7_successor(taxonomy)
    else:
        for deliverable_id, phase in later_deliverables.items():
            later = _row(status["deliverables"], deliverable_id)
            require(later["phase"] == phase
                    and later["state"] == "pending"
                    and later["artifacts"] == []
                    and later["evidence"] == []
                    and later["review_ids"] == []
                    and later["waiver"] is None,
                    f"{deliverable_id} began before its authorized phase")
    require(review_index["P5A-P1-MATH-1"] == {
        "id": "P5A-P1-MATH-1", "phase": 1,
        "role": "mathematics_scope", "reviewer": "/root/phase1_math_review",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-SYMMETRY"],
        "findings": [], "closes": [],
    }, "round-1 mathematics review provenance changed")
    require(review_index["P5A-P1-ENG-1"] == {
        "id": "P5A-P1-ENG-1", "phase": 1,
        "role": "engineering", "reviewer": "/root/phase1_eng_review",
        "outcome": "not_clear",
        "counts": {"blockers": 0, "majors": 2, "minors": 1},
        "reviewed_deliverables": ["P5A-SYMMETRY"],
        "findings": ["P5A1-ENG-001", "P5A1-ENG-002", "P5A1-ENG-003"],
        "closes": [],
    }, "round-1 engineering review provenance changed")
    require(review_index["P5A-P1-MATH-2"] == {
        "id": "P5A-P1-MATH-2", "phase": 1,
        "role": "mathematics_scope", "reviewer": "/root/phase1_math_review",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-SYMMETRY"],
        "findings": [], "closes": [],
    }, "round-2 mathematics review provenance changed")
    require(review_index["P5A-P1-ENG-2"] == {
        "id": "P5A-P1-ENG-2", "phase": 1,
        "role": "engineering", "reviewer": "/root/phase1_eng_review",
        "outcome": "not_clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 1},
        "reviewed_deliverables": ["P5A-SYMMETRY"],
        "findings": ["P5A1-ENG-004"], "closes": [],
    }, "round-2 engineering review provenance changed")
    require(review_index["P5A-P1-MATH-3"] == {
        "id": "P5A-P1-MATH-3", "phase": 1,
        "role": "mathematics_scope", "reviewer": "/root/phase1_math_review",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-SYMMETRY"],
        "findings": [], "closes": [],
    }, "final mathematics review provenance changed")
    require(review_index["P5A-P1-ENG-3"] == {
        "id": "P5A-P1-ENG-3", "phase": 1,
        "role": "engineering", "reviewer": "/root/phase1_eng_review",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-SYMMETRY"],
        "findings": [],
        "closes": [
            "P5A1-ENG-001", "P5A1-ENG-002",
            "P5A1-ENG-003", "P5A1-ENG-004",
        ],
    }, "final engineering review provenance changed")
    phase1_events = [{
        "sequence": 39, "event": "opened", "phase": 1,
        "role": "engineering", "reviewed_deliverables": ["P5A-SYMMETRY"],
        "review_id": "P5A-P1-ENG-1",
        "finding_ids": ["P5A1-ENG-001", "P5A1-ENG-002", "P5A1-ENG-003"],
        "disposition": "open",
    }, {
        "sequence": 40, "event": "opened", "phase": 1,
        "role": "engineering", "reviewed_deliverables": ["P5A-SYMMETRY"],
        "review_id": "P5A-P1-ENG-2",
        "finding_ids": ["P5A1-ENG-004"],
        "disposition": "open",
    }, {
        "sequence": 41, "event": "closed", "phase": 1,
        "role": "engineering", "reviewed_deliverables": ["P5A-SYMMETRY"],
        "review_id": "P5A-P1-ENG-3",
        "finding_ids": [
            "P5A1-ENG-001", "P5A1-ENG-002",
            "P5A1-ENG-003", "P5A1-ENG-004",
        ],
        "disposition": "closed",
    }]
    phase7_successor = (
        taxonomy["normative_rows_sha256"] == PHASE7_TAXONOMY_ROWS_SHA256)

    def require_phase1_event_block(events: object) -> None:
        require(type(events) is list
                and events[39:42] == phase1_events
                and [event for event in events
                     if type(event) is dict
                     and event.get("review_id") in {
                         "P5A-P1-ENG-1", "P5A-P1-ENG-2",
                         "P5A-P1-ENG-3"}] == phase1_events
                and (phase7_successor or events[-3:] == phase1_events),
                "Phase-1 engineering finding lifecycle changed")

    require_phase1_event_block(finding_domains["events"])
    for label, mutate in (
        ("mutated Phase-1 historical event", lambda events:
            events[39]["finding_ids"].append("P5A1-ENG-FORGED")),
        ("reordered Phase-1 historical events", lambda events:
            events.__setitem__(slice(39, 42), reversed(events[39:42]))),
        ("duplicated Phase-1 historical event", lambda events:
            events.append(deepcopy(events[39]))),
    ):
        mutation = deepcopy(finding_domains["events"])
        mutate(mutation)
        require_rejected(
            lambda mutation=mutation: require_phase1_event_block(mutation),
            label=label,
        )
    phase1_finding_ids = {
        "P5A1-ENG-001", "P5A1-ENG-002",
        "P5A1-ENG-003", "P5A1-ENG-004",
    }
    phase1_closures = [
        event for event in finding_domains["events"]
        if event["event"] == "closed"
        and set(event["finding_ids"]) & phase1_finding_ids
    ]
    require(phase1_closures == [phase1_events[-1]],
            "Phase-1 findings were not closed exactly once by ENG-3")
    for path, review_id in (
        ("reviews/p5-phase-1-math-1.md", "P5A-P1-MATH-1"),
        ("reviews/p5-phase-1-eng-1.md", "P5A-P1-ENG-1"),
        ("reviews/p5-phase-1-math-2.md", "P5A-P1-MATH-2"),
        ("reviews/p5-phase-1-eng-2.md", "P5A-P1-ENG-2"),
        ("reviews/p5-phase-1-math-3.md", "P5A-P1-MATH-3"),
        ("reviews/p5-phase-1-eng-3.md", "P5A-P1-ENG-3"),
    ):
        review_text = (ROOT / path).read_text(encoding="utf-8")
        require(review_id in review_text,
                f"review artifact {path} lost its exact review ID")
    math_round2 = (ROOT / "reviews/p5-phase-1-math-2.md").read_text(
        encoding="utf-8"
    )
    engineering_round2 = (ROOT / "reviews/p5-phase-1-eng-2.md").read_text(
        encoding="utf-8"
    )
    require("authorizes" in math_round2 and "signer" in math_round2,
            "round-2 mathematics signer authorization is missing")
    require("P5A1-ENG-004" in engineering_round2
            and "remain" in engineering_round2
            and "open" in engineering_round2,
            "round-2 engineering lifecycle disposition is missing")
    math_final = (ROOT / "reviews/p5-phase-1-math-3.md").read_text(
        encoding="utf-8"
    )
    engineering_final = (ROOT / "reviews/p5-phase-1-eng-3.md").read_text(
        encoding="utf-8"
    )
    require("mathematics/scope signature" in math_final,
            "final mathematics signature language is missing")
    require("closes exactly" in engineering_final
            and all(finding_id in engineering_final
                    for finding_id in sorted(phase1_finding_ids)),
            "final engineering closure language is missing")
    prerequisite = _row(
        taxonomy["normative_rows"],
        "RR-P0-DEFORMATION-TO-MODULI/GF2-TANGENT-RECOMPUTE",
    )
    require(prerequisite["phase"] == 1
            and prerequisite["status"] ==
                ("ENG_COMPLETE" if phase7_successor else "OPEN"),
            "GF(2) tangent prerequisite moved before independent review")
    protected_statuses = {
        "RR-P0-DEFORMATION-TO-MODULI": "OPEN",
        "RR-P5-MODULE-LIFTS": "OPEN",
        "RR-P5-TANGENT-STABILIZER-DECOMPOSITION":
            "THM-NEG" if phase7_successor else "OPEN",
    }
    require(all(_row(taxonomy["normative_rows"], row_id)["status"] == status
                for row_id, status in protected_statuses.items()),
            "Phase-1 successor changed a protected parent/terminal boundary")

    document = (ROOT / "symmetry_decomposition.md").read_text(encoding="utf-8")
    require(document.splitlines()[0] == SCOPE_STATEMENT,
            "Phase-1 report does not begin with mandatory scope language")
    lowered = document.lower()
    prohibited = ("irre" + "ducible", "semi" + "simple", "iso" + "typic")
    require(not any(term in lowered for term in prohibited),
            "Phase-1 prose contains prohibited characteristic-2 claim language")
    require("RR-P5-MODULE-LIFTS` |" in research,
            "research registry lost the module-lift OPEN boundary")


def main() -> None:
    report = load_report(DEFAULT_REPORT)
    require(sha256(DEFAULT_REPORT.read_bytes()).hexdigest()
            == CANONICAL_REPORT_SHA256,
            "independently reviewed computational report bytes changed")
    # One full exact recomputation per process.  Both mutation fixtures below
    # are checked against this independently recomputed object.
    expected = verify_report(report)
    _check_exact_report(report)
    require_rejected(
        lambda: verify_report_against_expected(
            orbit_assignment_mutation(report), expected),
        label="one flipped gadget orbit assignment",
        error=SymmetryVerificationError,
    )
    require_rejected(
        lambda: verify_report_against_expected(
            fixed_space_mutation(report), expected),
        label="one perturbed relator fixed-space nullity",
        error=SymmetryVerificationError,
    )
    _check_strict_schema_and_loader(report, expected)
    _check_declared_action_rejections()
    _check_proper_residual_path()
    _check_legacy_cycle_index()
    _check_records_and_boundaries()
    print(SCOPE_STATEMENT)
    print("orbit-assignment mutation: REJECTED")
    print("fixed-space mutation: REJECTED")
    print("strict-schema and bounded-loader mutations: REJECTED")
    print("malformed and non-group declared actions: REJECTED")
    print("proper residual subgroup propagation: PASS")
    print("P5 PHASE 1 CHECKS PASS (independently reviewed and complete)")


if __name__ == "__main__":
    main()
