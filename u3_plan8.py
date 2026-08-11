#!/usr/bin/env python3
"""Coordinator for the fixed-corner Plan-8 implementation."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from typing import Callable

from plan8_records import Plan8SteeringRecord, current_manifest
from u3_anchor import (
    anchored_roots,
    corner_split_report,
    fixed_anchor,
    independent_boundary_census,
    low_edges,
    nonlinear_margin_escape_report,
    residual_edges,
    root_census,
    seed_boundary_incidence_report,
)
from u3_anchor_completion import (
    problem_from_root,
    solve_parity,
    solver_control_report,
)
from u3_compiler import compile_columns
from u3_flexible_lift import (
    FLEXIBLE_PROFILES,
    FlexibleLiftError,
    all_flexible_lift,
)
from u3_results import gate_candidate
from u3_search_check import DIRTY_EXPORT_FIXTURE, NONLINEAR_DIRTY_EXPORT_FIXTURE


def flexible_control_report() -> dict[str, object]:
    """Replay the old dirty fixture through the exact flexible adapter."""

    lifted = all_flexible_lift(DIRTY_EXPORT_FIXTURE)
    records = compile_columns()
    profiles = Counter(records[index].profile for index in DIRTY_EXPORT_FIXTURE)
    multiplicities = Counter()
    for index in DIRTY_EXPORT_FIXTURE:
        for cell in records[index].box_cells:
            multiplicities[cell] += 1
    histogram = Counter(multiplicities.values())
    gate = gate_candidate(DIRTY_EXPORT_FIXTURE)
    status = gate.record["realization_gate"]
    if status["status"] != "verified_dirty_flexible_realization":
        raise RuntimeError("candidate gate did not route the all-flexible fixture")

    nonlinear = next(record.index for record in records
                     if record.profile not in FLEXIBLE_PROFILES)
    delegated = False
    try:
        all_flexible_lift((nonlinear,))
    except FlexibleLiftError:
        delegated = True
    if not delegated:
        raise RuntimeError("non-flexible control entered the flexible adapter")
    nonlinear_gate = gate_candidate(NONLINEAR_DIRTY_EXPORT_FIXTURE)
    nonlinear_status = nonlinear_gate.record["realization_gate"]
    if not (nonlinear_status["status"] == "export_only"
            and nonlinear_status["rational_liftability"] == "unknown"
            and nonlinear_gate.exact_realization is None):
        raise RuntimeError("nonlinear dirty control escaped export/unknown")
    return {
        "kind": "plan8_flexible_controls",
        "dirty_fixture_weight": len(DIRTY_EXPORT_FIXTURE),
        "profile_inventory": dict(sorted(profiles.items())),
        "touched_cell_multiplicity_histogram": {
            str(key): value for key, value in sorted(histogram.items())
        },
        "assigned_occurrences": len(lifted.occurrence_values),
        "unit_coefficients": lifted.unit_coefficients,
        "equations_verified": lifted.equations_verified,
        "lift_sha256": lifted.lift_sha256,
        "candidate_gate_status": status["status"],
        "nonlinear_control_delegated": delegated,
        "nonlinear_dirty_fixture_weight": len(NONLINEAR_DIRTY_EXPORT_FIXTURE),
        "nonlinear_dirty_gate_status": nonlinear_status["status"],
        "nonlinear_dirty_rational_liftability": nonlinear_status[
            "rational_liftability"
        ],
        "generic_rational_certificate": (
            "FlexibleLiftResult stores exact rational factors directly; the older "
            "sign-times-term-scalar U3LiftCertificate is intentionally not reused"
        ),
    }


def compile_report() -> dict[str, object]:
    """Compile every real Plan-8 root and its structural exclusion."""

    edges = residual_edges()
    return {
        "kind": "plan8_compile_report",
        "corner": corner_split_report(),
        "anchor": fixed_anchor().to_data(),
        "residual_graph": {
            "edge_count": len(edges),
            "distance_histogram": {
                str(key): value
                for key, value in sorted(Counter(edge.distance for edge in edges).items())
            },
            "low_edge_count": len(low_edges()),
            "concrete_seed_count": sum(len(edge.seed_indices) for edge in edges),
        },
        "low_seed_boundary": {
            key: value for key, value in seed_boundary_incidence_report().items()
            if key != "incidences"
        },
        "roots": root_census(),
    }


def verify_report() -> dict[str, object]:
    """Replay both all-root censuses plus reusable exact solver controls."""

    first = anchored_roots()[0]
    result = solve_parity(problem_from_root(first))
    if not (result.completed and result.solution_count == 0
            and result.transitions == 0
            and result.rejection == "uncovered_rhs_label"):
        raise RuntimeError("first real root did not fail at uncovered boundary")
    census = root_census()
    independent = independent_boundary_census()
    if not (census["raw_root_count"] == 7_633
            and census["exact_zero_solution_roots"] == 7_633
            and independent["root_count"] == 7_633
            and independent["uncovered_boundary_size_histogram"] == {6: 7_633}):
        raise RuntimeError("global literal boundary replay did not exclude J.0")
    return {
        "kind": "plan8_verify_report",
        "solver_controls": solver_control_report(),
        "first_real_root": {
            "root": first.to_data(),
            "solve": result.to_data(),
        },
        "all_root_replay": {
            "producer_root_count": census["raw_root_count"],
            "independent_root_count": independent["root_count"],
            "exact_zero_solution_roots": census["exact_zero_solution_roots"],
            "independent_literal_boundary_sha256": independent[
                "literal_boundary_sha256"
            ],
            "uncovered_boundary_size_histogram": independent[
                "uncovered_boundary_size_histogram"
            ],
        },
        "all_real_roots_need_dp": False,
        "reason": "the complete root census gives every root six uncovered RHS labels",
    }


def steering_report() -> dict[str, object]:
    """Return the terminal Plan-8 result and the smallest justified widening."""

    manifest = current_manifest()
    census = root_census()
    escape = nonlinear_margin_escape_report()
    controls = flexible_control_report()
    solver_controls = solver_control_report()
    record = Plan8SteeringRecord(
        manifest.manifest_id,
        int(census["raw_root_count"]),
        int(census["exact_zero_solution_roots"]),
        0,
        "next_plan_nonlinear_margin_boundary_completion",
        (
            "J.0 is exactly empty: every one of its six odd low-seed boundary "
            "cells is visible only from already-matched goals. Adjoining nonlinear "
            "margin cover-one choices is the smallest compiled widening, and every "
            "root's thirteen unmatched goals then reach all six ports."
        ),
        {
            "root_manifest_sha256": census["root_manifest_sha256"],
            "boundary_size_histogram": census["boundary_size_histogram"],
            "covered_boundary_size_histogram": census[
                "covered_boundary_size_histogram"
            ],
            "low_seed_port_incidence_sha256": seed_boundary_incidence_report()[
                "incidence_sha256"
            ],
            "nonlinear_margin_escape": escape,
            "flexible_lift_fixture_sha256": controls["lift_sha256"],
            "solver_controls": solver_controls,
            "phase_status": {
                "phase_0_records_and_controls": (
                    "complete_for_executed_compiler_path; unused_search_schemas_retired"
                ),
                "phase_1_flexible_lift_and_anchor": "complete",
                "phase_2_all_root_boundary_census": "complete_exact_family_miss",
                "phase_3_real_root_completion": "waived_by_zero_transition_theorem",
                "phase_3_generic_solver_controls": "complete",
                "phase_4_pilots": "not_scientifically_applicable_after_exact_miss",
                "phase_5_steering": "complete",
            },
            "claim_scope": census["claim_scope"],
            "tensor_rank_lower_bound_claimed": False,
        },
    )
    return {
        "manifest": manifest.to_data(),
        "steering": record.to_data(),
    }


def status_report() -> dict[str, object]:
    report = steering_report()
    steering = report["steering"]
    return {
        "kind": "plan8_status",
        "status": "complete",
        "result": "strict_J0_family_exactly_empty",
        "raw_roots_completed": steering["completed_root_count"],
        "verified_presentations": steering["solution_root_count"],
        "decision": steering["decision"],
        "manifest_id": report["manifest"]["manifest_id"],
        "steering_record_id": steering["record_id"],
    }


def check_all() -> dict[str, object]:
    return {
        "manifest": current_manifest().to_data(),
        "flexible": flexible_control_report(),
        "compile": compile_report(),
        "verify": verify_report(),
        "steering": steering_report()["steering"],
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", nargs="?", default="status",
        choices=("check", "compile", "verify", "report", "status"),
    )
    return parser


def main() -> None:
    args = _parser().parse_args()
    commands: dict[str, Callable[[], dict[str, object]]] = {
        "check": check_all,
        "compile": compile_report,
        "verify": verify_report,
        "report": steering_report,
        "status": status_report,
    }
    print(json.dumps(
        commands[args.command](), sort_keys=True, indent=2, ensure_ascii=True
    ))


if __name__ == "__main__":
    main()


__all__ = [
    "check_all", "compile_report", "flexible_control_report", "main",
    "status_report", "steering_report", "verify_report",
]
