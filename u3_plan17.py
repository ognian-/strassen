#!/usr/bin/env python3
"""Coordinator for Plan 17's rooted seed-factorization campaign.

``status`` and ``manifest`` are producer-free.  ``report`` runs the finite
campaign and derives exactly one next scope.  Every local frontier is
inclusive; an unfinished lane remains unknown and suppresses cut authority.
"""

from __future__ import annotations

import argparse
from functools import lru_cache
import json
from typing import Callable, Mapping

from plan17_records import PLAN17_SCHEMA_VERSION
from u3_branch import stable_digest


APOLY_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B -m unittest -v test_plan17_apoly.py"
)
PLAN16_ENTRY_PROFILE_SHA256 = (
    "61769c25714f3c79bec9619d56f4b1aafc09ac65688f09a01c7b74b5a6847f85"
)
MAX_SERIALIZED_OUTPUT_BYTES = 1 << 30


class Plan17CoordinatorError(ValueError):
    """A frozen campaign identity or steering invariant changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan17CoordinatorError(message)


def manifest_report() -> dict[str, object]:
    """Return the frozen Plan-17 contract without starting a producer."""

    payload: dict[str, object] = {
        "kind": "plan17_manifest",
        "schema_version": PLAN17_SCHEMA_VERSION,
        "status": "frozen_finite_contract",
        "active_family": (
            "signed_coordinate_block26_five_plan16_entries_three_seeds"
        ),
        "expected": {
            "entry_profiles": 5,
            "demand_cones": 3,
            "primitive_seeds": 3,
            "factorizations": 5,
            "factorization_flips": 2,
            "root_stabilizer_order": 6,
            "transport_readiness_rows": 480,
            "observed_orbit_triples": 396,
            "mixed_high_low_low_triples": 10_134,
            "raw_three_seed_cores": 10_530,
            "decorated_three_seed_representatives": 1_757,
        },
        "local_fiber_caps": {
            "maximum_presentation_cost": 6,
            "maximum_junction_terms": 4,
            "maximum_local_radius": 3,
            "maximum_states": 100_000,
            "maximum_transition_replays": 500_000,
        },
        "fixture": {
            "plan16_entry_profile_sha256": PLAN16_ENTRY_PROFILE_SHA256,
            "embedded_literal": True,
            "runtime_plan16_producer_required": False,
            "runtime_tmp_artifact_required": False,
        },
        "frontier_semantics": (
            "inclusive first exact unvisited seed state context and move; "
            "affected lane remains unknown"
        ),
        "excluded": [
            "plan16_demand_cone_restart",
            "unrestricted_word_space_parser",
            "global_g15_plus_closure",
            "full_new_signing_shell",
            "native_u3_kernel_enumeration",
            "whole_corpus_mining",
            "ambient_nonlinear_solve",
            "h_greater_than_8",
            "rank23_absence_generation_confluence_or_lower_bound_claim",
        ],
        "apoly": {
            "command": APOLY_COMMAND,
            "setup": "/home/ogi/github/poly_complex/SETUP.md",
            "mode": "read_only_independent_checker",
            "neighbor_writes_allowed": False,
            "install_fetch_or_upgrade_allowed": False,
        },
        "producer_started": False,
    }
    payload["manifest_sha256"] = stable_digest(payload)
    return payload


def _frontier_present(report: Mapping[str, object]) -> bool:
    """Recognize an actual retained frontier without interpreting a miss."""

    frontier = report.get("frontier")
    if frontier not in (None, (), [], {}):
        return True
    if report.get("first_unvisited") not in (None, (), [], {}):
        return True
    if report.get("first_unvisited_state_id") is not None:
        return True
    if report.get("first_unvisited_candidate_id") is not None:
        return True
    frontiers = report.get("frontiers")
    if isinstance(frontiers, (tuple, list, dict)) and len(frontiers):
        return True
    status = str(report.get("status", ""))
    fibers = report.get("fibers")
    if isinstance(fibers, Mapping) and fibers.get("cursor") not in (
        None, (), [], {},
    ):
        return True
    cross = report.get("cross_seed")
    if isinstance(cross, Mapping):
        if cross.get("coupled_cursor") not in (None, (), [], {}):
            return True
        if cross.get("joint_search_frontier") not in (None, "", (), [], {}):
            return True
    return "unknown_" in status or status.startswith("capped_")


def _factorization_count(
    report: Mapping[str, object], *names: str,
) -> int:
    for name in names:
        value = report.get(name)
        if type(value) is int:
            return value
    return 0


def _cross_seed_synergy_count(report: Mapping[str, object]) -> int:
    direct = _factorization_count(
        report, "cross_seed_synergy_count", "promoted_synergy_count",
        "joint_payoff_count",
    )
    cross = report.get("cross_seed")
    nested = (_factorization_count(cross, "strict_synergy_count")
              if isinstance(cross, Mapping) else 0)
    _require(not (direct and nested and direct != nested),
             "cross-seed synergy aliases disagree")
    return direct or nested


def _decision(
    factorization: Mapping[str, object],
    composition: Mapping[str, object],
    orbit: Mapping[str, object],
) -> str:
    """Choose one Plan-18 scope from evidence, in Plan-17 priority order."""

    rank23 = _factorization_count(
        composition, "rank23_presentation_count", "rank23_candidate_count",
    ) + _factorization_count(
        factorization, "rank23_presentation_count", "rank23_candidate_count",
    )
    if rank23:
        return "plan18_independent_rank23_validation_and_rigidity"

    synergy = _cross_seed_synergy_count(factorization)
    if synergy:
        return "plan18_follow_smallest_exact_cross_seed_synergy"

    if _frontier_present(factorization) or _frontier_present(composition):
        return "plan18_minimum_private_boundary_cover_from_exact_relations"

    portable_classes = orbit.get("portable_factorization_class_count")
    premise = factorization.get("portable_template_premise")
    if premise is False or (
        type(portable_classes) is int and portable_classes > 2
    ):
        return "plan18_factor_splitting_invariant_at_first_portability_failure"

    minimal_cuts = _factorization_count(
        factorization, "minimal_cut_count", "complete_minimal_cut_count",
    )
    if minimal_cuts:
        return "plan18_smallest_complete_cut_scoped_signing_shell"

    complete_factorization = str(factorization.get("status", "")).startswith(
        "complete"
    )
    complete_composition = str(composition.get("status", "")).startswith(
        "complete"
    )
    if complete_factorization and complete_composition:
        return (
            "plan18_curvature4_seed_absorption_and_exact_boundary_normal_forms"
        )
    raise Plan17CoordinatorError(
        "finite campaign is neither complete nor cursor-bound"
    )


def _learned_summary(
    replay: Mapping[str, object], factorization: Mapping[str, object],
    orbit: Mapping[str, object], composition: Mapping[str, object],
) -> dict[str, object]:
    return {
        "five_entries_are_seed_refinements": (
            replay.get("factorization_count") == 5
            and replay.get("seed_count") == 3
        ),
        "parse_ambiguity_diamond_count": replay.get("diamond_count"),
        "new_exact_flip_count": replay.get("flip_count"),
        "local_fiber_frontier_retained": _frontier_present(factorization),
        "cross_seed_synergy_count": _cross_seed_synergy_count(factorization),
        "root_stabilizer_order": (
            orbit.get("root_stabilizer", {}).get("root_stabilizer_order")
            if isinstance(orbit.get("root_stabilizer"), Mapping)
            else None
        ),
        "raw_three_seed_core_count": composition.get("raw_core_count"),
        "private_cell_excluded_support_word_count": composition.get(
            "raw_private_obstructed_core_count"
        ),
        "rank23_presentation_count": composition.get(
            "rank23_presentation_count"
        ),
        "global_rank23_absence_claimed": False,
    }


@lru_cache(maxsize=1)
def steering_report() -> dict[str, object]:
    """Run every finite Plan-17 layer and derive one steering decision."""

    from u3_plan17_calibration import calibration_report
    from u3_plan17_compose import compile_three_seed_campaign
    from u3_plan17_factorizations import factorization_report
    from u3_plan17_orbits import rooted_orbit_report
    from u3_plan17_replay import replay_report

    replay = replay_report()
    orbit = rooted_orbit_report()
    factorization = factorization_report()
    composition = compile_three_seed_campaign().report
    calibration = calibration_report()

    _require(
        replay["status"] == "complete"
        and replay["inherited_profile_set_sha256"]
        == PLAN16_ENTRY_PROFILE_SHA256
        and replay["entry_count"] == 5
        and replay["seed_count"] == 3
        and replay["factorization_count"] == 5
        and replay["flip_count"] == 2
        and replay["diamond_count"] == 5,
        "rooted replay populations or inherited binding changed",
    )
    root = orbit.get("root_stabilizer")
    _require(isinstance(root, Mapping)
             and root.get("root_stabilizer_order") == 6,
             "signed coordinate-root stabilizer changed")
    _require(
        composition["raw_core_count"] == 10_530
        and composition["orbit_representative_count"] == 1_757
        and composition["frontier"] is None
        and composition["raw_private_obstructed_core_count"]
        == 10_530,
        "declared three-seed bridge population or completion changed",
    )
    _require(calibration["status"] == "complete",
             "portability calibration did not complete")
    decision = _decision(factorization, composition, orbit)
    payload: dict[str, object] = {
        "kind": "plan17_steering_report",
        "status": "complete_declared_plan17_phases_with_exact_frontiers",
        "manifest": manifest_report(),
        "rooted_replay": replay,
        "rooted_orbits": orbit,
        "local_factorizations": factorization,
        "three_seed_bridge": composition,
        "calibration": calibration,
        "decision": decision,
        "decision_count": 1,
        "learned": _learned_summary(
            replay, factorization, orbit, composition,
        ),
        "do_not_infer": [
            "rank23_absence",
            "dictionary_wide_missing_arm_exclusion_from_a_typed_shell",
            "global_u3_fiber_generation_or_confluence",
            "geometric_symmetry_image_is_a_registered_derivation",
            "closed_lane_outside_the_declared_fixed_core_families",
        ],
        "rank23_algorithm_claimed": bool(
            composition.get("rank23_presentation_count", 0)
        ),
        "global_rank23_absence_claimed": False,
        "generation_or_confluence_claimed": False,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


report = steering_report


def status_report() -> dict[str, object]:
    """Report producer state without triggering any campaign builder."""

    if steering_report.cache_info().currsize:
        complete = steering_report()
        return {
            "kind": "plan17_status",
            "status": complete["status"],
            "decision": complete["decision"],
            "report_sha256": complete["report_sha256"],
            "producer_started_by_status": False,
        }
    return {
        "kind": "plan17_status",
        "status": "producer_not_started",
        "decision": None,
        "manifest_sha256": manifest_report()["manifest_sha256"],
        "report_sha256": None,
        "producer_started_by_status": False,
    }


def check_report() -> dict[str, object]:
    complete = steering_report()
    _require(complete["decision_count"] == 1,
             "Plan 17 did not choose exactly one next scope")
    _require(not complete["global_rank23_absence_claimed"]
             and not complete["generation_or_confluence_claimed"],
             "Plan-17 authority boundary changed")
    return {
        "kind": "plan17_check",
        "status": "passed",
        "manifest_sha256": complete["manifest"]["manifest_sha256"],
        "report_sha256": complete["report_sha256"],
        "replay_sha256": complete["rooted_replay"]["report_sha256"],
        "orbit_sha256": complete["rooted_orbits"]["rooted_orbit_sha256"],
        "factorization_sha256": complete["local_factorizations"].get(
            "factorization_sha256",
            complete["local_factorizations"].get("report_sha256"),
        ),
        "composition_sha256": complete["three_seed_bridge"][
            "campaign_sha256"
        ],
        "calibration_sha256": complete["calibration"][
            "calibration_sha256"
        ],
        "decision": complete["decision"],
        "frontiers_retained": True,
        "rank23_search_completed": False,
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", nargs="?", default="status",
        choices=(
            "manifest", "replay", "orbits", "factorizations",
            "composition", "calibration", "report", "status", "check",
        ),
    )
    return parser


def main() -> None:
    args = _parser().parse_args()

    def replay_command() -> dict[str, object]:
        from u3_plan17_replay import replay_report
        return replay_report()

    def orbit_command() -> dict[str, object]:
        from u3_plan17_orbits import rooted_orbit_report
        return rooted_orbit_report()

    def factorization_command() -> dict[str, object]:
        from u3_plan17_factorizations import factorization_report
        return factorization_report()

    def composition_command() -> dict[str, object]:
        from u3_plan17_compose import compile_three_seed_campaign
        return compile_three_seed_campaign().report

    def calibration_command() -> dict[str, object]:
        from u3_plan17_calibration import calibration_report
        return calibration_report()

    commands: dict[str, Callable[[], dict[str, object]]] = {
        "manifest": manifest_report,
        "replay": replay_command,
        "orbits": orbit_command,
        "factorizations": factorization_command,
        "composition": composition_command,
        "calibration": calibration_command,
        "report": steering_report,
        "status": status_report,
        "check": check_report,
    }
    try:
        payload = commands[args.command]()
    except (Plan17CoordinatorError, ValueError) as exc:
        raise SystemExit(f"Plan-17 error: {exc}") from exc
    serialized = json.dumps(
        payload, sort_keys=True, indent=2, ensure_ascii=True,
    )
    if len(serialized.encode("ascii")) > MAX_SERIALIZED_OUTPUT_BYTES:
        raise SystemExit("Plan-17 error: serialized output cap exceeded")
    print(serialized)


if __name__ == "__main__":
    main()


__all__ = [
    "APOLY_COMMAND", "PLAN16_ENTRY_PROFILE_SHA256",
    "Plan17CoordinatorError", "_decision", "_frontier_present",
    "check_report", "main", "manifest_report", "report",
    "status_report", "steering_report",
]
