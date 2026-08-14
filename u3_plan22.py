#!/usr/bin/env python3
"""Coordinator for Plan 22's repair-compatible signed-K4 campaign.

``manifest`` and ``status`` are producer-free.  ``report`` and ``check`` run
the bounded exact campaign lazily inside the documented read-only ``apoly``
environment.
"""

from __future__ import annotations

import argparse
from functools import lru_cache
import json
import os
from pathlib import Path
from typing import Callable, Mapping

from u3_branch import stable_digest


PLAN22_SCHEMA_VERSION = 1
SOURCE_FUTURE_ID = (
    "00073c6b5abf48f49c978f01c16454c8e873d2a84ece326856a335e271f4d29a"
)
REPAIR_DIRECTION_ID = (
    "86ec7b1ff8f653df2469c934acd82017a4b176b6e5540526a40e7105fb51a704"
)
SETUP_SHA256 = (
    "477ec49d8a6576f75c4df70f4a80d4d5c2bf3f3993cc575c13d390d6d07eb956"
)
CONTEXT_FOUNDATION_ID = (
    "ea372e9d7ea13e29e3cebee75c24b39ed981427d64802cf890747be72a644111"
)
ROUTE_CAMPAIGN_ID = (
    "123c4e8c5552bdc23f3c957d7ba95ead8d3c27b4633fc5b7c878c715f97541bd"
)
SELECTED_CUT_PROPOSAL_ID = (
    "f0a280c18825cbf15e6f08c889bd76c92ec5209a09d5c1b8d364f01ad3a8e565"
)
SELECTED_CUT_OPERATION_ID = (
    "f1df814b549c9843d794029a9c229712f64e60c018212128713a10da63476219"
)
SELECTED_CUT_WITNESS_ID = (
    "bca9ae172660e522ac783ee57d2b563b6ed25628b46d9bdaad9774e098d3e76f"
)

MAX_SCHEDULES = 50_000
MAX_RETAINED_STATES = 10_000
MAX_CONTEXT_OPERATIONS = 2
MAX_PEAK_WEIGHT = 32
MAX_SERIALIZED_OUTPUT_BYTES = 1 << 30

APOLY_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B -m unittest -v test_plan22_apoly.py"
)
APOLY_REPORT_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B u3_plan22.py report"
)


class Plan22CoordinatorError(ValueError):
    """A finite input, measured layer, or decision claim changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan22CoordinatorError(message)


def _mapping(value: object, label: str) -> Mapping[str, object]:
    _require(isinstance(value, Mapping), f"{label} is not a mapping")
    return value


def _valid_digest(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _bound_digest(value: Mapping[str, object], key: str, label: str) -> None:
    supplied = value.get(key)
    _require(_valid_digest(supplied), f"{label} digest is malformed")
    payload = {name: row for name, row in value.items() if name != key}
    _require(supplied == stable_digest(payload),
             f"{label} digest does not bind its payload")


def manifest_report() -> dict[str, object]:
    """Return the bounded contract without importing producer modules."""

    payload: dict[str, object] = {
        "kind": "plan22_manifest",
        "schema_version": PLAN22_SCHEMA_VERSION,
        "status": "frozen_finite_contract",
        "active_family": "repair_compatible_pinned_signed_k4_context",
        "named_locus": {
            "source_future_id": SOURCE_FUTURE_ID,
            "repair_direction_id": REPAIR_DIRECTION_ID,
            "source_weight": 25,
            "collision_column": 61_843,
            "named_m_owner": "seed:0:61933",
            "context_foundation_id": CONTEXT_FOUNDATION_ID,
            "route_campaign_id": ROUTE_CAMPAIGN_ID,
            "selected_cut_proposal_id": SELECTED_CUT_PROPOSAL_ID,
            "selected_cut_operation_id": SELECTED_CUT_OPERATION_ID,
            "selected_cut_witness_id": SELECTED_CUT_WITNESS_ID,
        },
        "expected": {
            "nonalias_chart_count": 681,
            "two_hole_item_count": 27,
            "one_hole_x_item_count": 4,
            "joint_X_R1_item_count": 0,
            "T_R2_bypass_item_count": 1,
            "zero_operation_count": 30_980,
            "exact_full_witness_fixed_count": 726,
            "R1_consumer_count": 4,
            "R2_supplier_count": 15,
            "clean_R2_supplier_count": 14,
            "clean_R2_exact_fixed_reachable_count": 8,
            "noncoemitting_R2_supplier_count": 14,
            "A_plus_producer_count": 15,
            "T_minus_producer_count": 4,
            "signed_k4_edge_witness_count": 12,
            "signed_k4_face_family_count": 16,
            "signed_k4_direction_count": 32,
            "raw_diagonal_action_count": 512,
            "canonical_factor_map_count": 256,
            "canonical_tensor_action_count": 64,
            "desired_middle_switch_count": 128,
            "full_k4_switch_count": 0,
            "port_stabilizer_count": 16,
            "minimum_middle_only_damage_count": 16,
            "evident_action_changed_term_count": 10,
            "evident_action_anchor_damage_count": 7,
            "equations_per_coordinate_replay": 729,
            "route_proposal_count": 479,
            "retained_owner_state_count": 0,
            "strict_repair_count": 0,
            "joint_supplier_X_control_count": 1,
            "state_local_gauge_resolution_count": 0,
            "selected_cut_scientific_tie_count": 238,
            "co_minimal_literal_cut_count": 17,
            "co_minimal_literal_cut_embedding_count": 20,
            "co_minimal_A_plus_cut_count": 7,
            "co_minimal_T_minus_cut_count": 2,
            "co_minimal_clean_R2_cut_count": 8,
            "setup_sha256": SETUP_SHA256,
        },
        "caps": {
            "generated_schedules": MAX_SCHEDULES,
            "retained_owner_states": MAX_RETAINED_STATES,
            "context_operations": MAX_CONTEXT_OPERATIONS,
            "peak_weight": MAX_PEAK_WEIGHT,
            "entrances_per_schedule": 1,
            "k4_macros_per_schedule": 1,
            "chart_items_per_schedule": 1,
            "repairs_per_schedule": 1,
        },
        "scope_guards": {
            "raw_open_presentation_promoted": False,
            "termkey_only_match_promoted": False,
            "inverse_padding_counted_as_progress": False,
            "middle_support_action_promoted": False,
            "live_R1_at_repair_allowed": False,
            "hroot_before_strict_repair": False,
            "new_relation_shell_generated": False,
            "global_rank23_absence_claimed": False,
            "global_generation_or_confluence_claimed": False,
            "neighbor_access": "read_only",
            "install_fetch_or_upgrade_allowed": False,
        },
        "commands": {
            "independent_tests": APOLY_COMMAND,
            "measured_report": APOLY_REPORT_COMMAND,
        },
        "producer_started": False,
    }
    payload["manifest_sha256"] = stable_digest(payload)
    return payload


def status_report() -> dict[str, object]:
    manifest = manifest_report()
    return {
        "kind": "plan22_status",
        "status": "ready_frozen_contract",
        "manifest_sha256": manifest["manifest_sha256"],
        "producer_started": False,
    }


def _inside_apoly() -> bool:
    name = os.environ.get("CONDA_DEFAULT_ENV")
    prefix = Path(os.environ.get("CONDA_PREFIX", ""))
    return name == "apoly" or (prefix.name == "apoly" and prefix.exists())


def _post_hit_handoff(selected: object | None) -> dict[str, object]:
    """Enter only the inherited no-hit gate until typed callbacks exist."""

    from u3_plan21_orbits import compile_post_hit_orbit

    if selected is not None and getattr(
        selected, "strict_old_v_repair", False,
    ) is True:
        raise Plan22CoordinatorError(
            "a strict Plan-22 repair requires explicit literal H_root "
            "transform/replay callbacks before post-hit publication"
        )
    return compile_post_hit_orbit().to_data()


def _decision(report: Mapping[str, object]) -> str:
    """Apply Plan 22's single-decision priority ladder."""

    effect = report.get("effect")
    if isinstance(effect, Mapping):
        if (effect.get("closed_target") is True
                and int(effect.get("result_weight", 99)) <= 23):
            return "plan23_rigidity_orbit_and_independent_hit_finalization"
        if effect.get("strict_old_V_repair") is True:
            if int(effect.get("result_weight", 99)) <= 25:
                return "plan23_saturate_strict_repair_critical_pair_family"
            return "plan23_pay_strict_repair_cost_with_economy_compositions"

    campaign = _mapping(report.get("route_campaign"), "route campaign")
    if campaign.get("cursor") is not None or campaign.get("complete") is False:
        return "plan23_resume_repair_compatible_context_cursor"

    cut = campaign.get("selected_cut")
    cut_kind = cut.get("kind") if isinstance(cut, Mapping) else None
    campaign_decision = campaign.get("decision")
    if campaign_decision == "D_A_or_R1_absorption_prerequisite_cut":
        co_minimal = campaign.get("co_minimal_literal_cuts", ())
        a_cut_count = sum(
            row.get("kind") == "A_plus_entrance"
            for row in co_minimal if isinstance(row, Mapping)
        )
        if a_cut_count == 7:
            return (
                "plan23_classify_and_synthesize_seven_exact_"
                "A_plus_entrance_cuts"
            )
        if cut_kind == "A_plus_entrance":
            return "plan23_synthesize_exact_A_plus_entrance_cut"
        if cut_kind == "R1_minus_absorption":
            return "plan23_synthesize_exact_R1_minus_absorption_cut"
        return "plan23_synthesize_joint_or_direct_A_context_cut"
    if campaign_decision == "E_T_or_clean_R2_prerequisite_cut":
        return "plan23_synthesize_unique_T_minus_R2_plus_bypass_cut"
    if campaign_decision == "F_minimum_full_action_damage_cut":
        return "plan23_synthesize_minimum_relative_action_damage_cut"
    if campaign_decision == "G_target_restricted_corner_relative_222":
        return "plan23_open_target_restricted_corner_relative_222_shell"
    if cut_kind == "A_plus_entrance":
        return "plan23_synthesize_exact_A_plus_entrance_cut"
    if cut_kind in {"T_minus_entrance", "clean_R2_plus_supplier"}:
        return "plan23_synthesize_unique_T_minus_R2_plus_bypass_cut"
    if cut_kind == "outside_k4_action_damage":
        return "plan23_synthesize_minimum_relative_action_damage_cut"

    interface = _mapping(report.get("interface_atlas"), "interface atlas")
    if (interface.get("bypass_T_R2_count") == 1
            and campaign.get("strict_repair_count", 0) == 0):
        return "plan23_synthesize_unique_T_minus_R2_plus_bypass_cut"
    actions = _mapping(report.get("action_census"), "action census")
    if actions.get("minimum_damage_authorizes_synthesis") is True:
        return "plan23_synthesize_minimum_relative_action_damage_cut"
    return "plan23_open_target_restricted_corner_relative_222_shell"


def _validate_layers(
    interfaces: Mapping[str, object], actions: Mapping[str, object],
    context: Mapping[str, object], campaign: Mapping[str, object],
) -> None:
    expected = _mapping(manifest_report()["expected"], "manifest expected")
    _require(
        interfaces.get("source_future_id") == SOURCE_FUTURE_ID
        and interfaces.get("zero_operation_count")
        == expected["zero_operation_count"]
        and interfaces.get("nonalias_chart_count")
        == expected["nonalias_chart_count"]
        and interfaces.get("two_hole_count")
        == expected["two_hole_item_count"]
        and interfaces.get("one_hole_X_count")
        == expected["one_hole_x_item_count"]
        and interfaces.get("joint_X_R1_count")
        == expected["joint_X_R1_item_count"]
        and interfaces.get("bypass_T_R2_count")
        == expected["T_R2_bypass_item_count"]
        and interfaces.get("exact_full_witness_fixed_count")
        == expected["exact_full_witness_fixed_count"]
        and interfaces.get("R1_consumer_count")
        == expected["R1_consumer_count"]
        and interfaces.get("R2_supplier_count")
        == expected["R2_supplier_count"]
        and interfaces.get("clean_R2_supplier_count")
        == expected["clean_R2_supplier_count"]
        and interfaces.get("clean_R2_exact_fixed_reachable_count")
        == expected["clean_R2_exact_fixed_reachable_count"]
        and interfaces.get("noncoemitting_R2_supplier_count")
        == expected["noncoemitting_R2_supplier_count"]
        and interfaces.get("A_plus_producer_count")
        == expected["A_plus_producer_count"]
        and interfaces.get("T_minus_producer_count")
        == expected["T_minus_producer_count"],
        "complete Plan-22 interface atlas changed",
    )
    evident = _mapping(
        actions.get("evident_negative_control"),
        "evident diagonal negative control",
    )
    _require(
        actions.get("raw_action_count")
        == expected["raw_diagonal_action_count"]
        and actions.get("canonical_factor_map_count")
        == expected["canonical_factor_map_count"]
        and actions.get("canonical_witness_action_count")
        == expected["canonical_tensor_action_count"]
        and actions.get("desired_middle_switch_count")
        == expected["desired_middle_switch_count"]
        and actions.get("full_k4_switch_count")
        == expected["full_k4_switch_count"]
        and actions.get("port_stabilizer_count")
        == expected["port_stabilizer_count"]
        and actions.get("minimum_damage_count")
        == expected["minimum_middle_only_damage_count"]
        and actions.get("minimum_damage_authorizes_synthesis") is False
        and len(evident.get("source_changed_columns", ()))
        == expected["evident_action_changed_term_count"]
        and len(evident.get("anchor_changed_columns", ()))
        == expected["evident_action_anchor_damage_count"]
        and evident.get("boundary_fixed") is False
        and evident.get("repair_fixed") is False
        and actions.get(
            "middle_support_switch_authorizes_coordinate_action"
        ) is False,
        "finite diagonal action census changed",
    )
    context_source = _mapping(context.get("source_state"),
                              "context source state")
    _require(
        context_source.get("future_id") == SOURCE_FUTURE_ID
        and context.get("foundation_id") == CONTEXT_FOUNDATION_ID
        and context.get("repair_operation_id") == REPAIR_DIRECTION_ID
        and context.get("one_hole_X_item_count") == 4
        and context.get("two_hole_item_count") == 27,
        "owner-state foundation changed",
    )
    _require(
        campaign.get("campaign_id") == ROUTE_CAMPAIGN_ID
        and campaign.get("complete") is True
        and campaign.get("cursor") is None
        and campaign.get("proposal_count")
        == expected["route_proposal_count"]
        and campaign.get("processed_proposal_count")
        == expected["route_proposal_count"]
        and campaign.get("retained_state_count")
        == expected["retained_owner_state_count"]
        and campaign.get("strict_repair_count")
        == expected["strict_repair_count"]
        and campaign.get("joint_supplier_X_dependent_control_count")
        == expected["joint_supplier_X_control_count"]
        and campaign.get("state_local_gauge_resolution_count")
        == expected["state_local_gauge_resolution_count"]
        and campaign.get("decision")
        == "D_A_or_R1_absorption_prerequisite_cut"
        and campaign.get("outcome_counts") == {
            "joint_supplier_requires_X_control": 1,
            "required_exact_source_absent": 462,
            "required_exact_source_partial": 16,
        }
        and _mapping(campaign.get("selected_cut"), "selected cut").get(
            "kind"
        ) == "A_plus_entrance"
        and _mapping(campaign.get("selected_cut"), "selected cut").get(
            "proposal_id"
        ) == SELECTED_CUT_PROPOSAL_ID
        and _mapping(campaign.get("selected_cut"), "selected cut").get(
            "operation_id"
        ) == SELECTED_CUT_OPERATION_ID
        and _mapping(campaign.get("selected_cut"), "selected cut").get(
            "witness_ids"
        ) == [SELECTED_CUT_WITNESS_ID]
        and _mapping(campaign.get("selected_cut"), "selected cut").get(
            "score"
        ) == [1, 0, 0, 0, 25, 28]
        and _mapping(campaign.get("selected_cut"), "selected cut").get(
            "scientific_tie_count"
        ) == expected["selected_cut_scientific_tie_count"]
        and campaign.get("co_minimal_literal_cut_count")
        == expected["co_minimal_literal_cut_count"]
        and campaign.get("co_minimal_literal_cut_embedding_count")
        == expected["co_minimal_literal_cut_embedding_count"]
        and sum(
            row.get("kind") == "A_plus_entrance"
            for row in campaign.get("co_minimal_literal_cuts", ())
            if isinstance(row, Mapping)
        ) == expected["co_minimal_A_plus_cut_count"]
        and sum(
            row.get("kind") == "T_minus_entrance"
            for row in campaign.get("co_minimal_literal_cuts", ())
            if isinstance(row, Mapping)
        ) == expected["co_minimal_T_minus_cut_count"]
        and sum(
            row.get("kind") == "clean_R2_plus_supplier"
            for row in campaign.get("co_minimal_literal_cuts", ())
            if isinstance(row, Mapping)
        ) == expected["co_minimal_clean_R2_cut_count"]
        and campaign.get("proposal_count", 0) <= MAX_SCHEDULES
        and campaign.get("retained_state_count", 0) <= MAX_RETAINED_STATES
        and campaign.get("maximum_context_operations")
        == MAX_CONTEXT_OPERATIONS
        and campaign.get("maximum_peak_weight") == MAX_PEAK_WEIGHT
        and campaign.get("raw_open_presentation_promoted") is False
        and campaign.get("termkey_only_match_promoted") is False
        and campaign.get("live_R1_at_repair_accepted") is False,
        "bounded route campaign or scope guards changed",
    )


@lru_cache(maxsize=1)
def steering_report() -> dict[str, object]:
    """Compile and independently replay the complete bounded campaign."""

    _require(
        _inside_apoly(),
        "Plan-22 report/check requires the documented read-only apoly "
        f"runtime; run: {APOLY_REPORT_COMMAND}",
    )
    from plan22_environment import environment_snapshot
    from u3_plan22_actions import compile_action_census
    from u3_plan22_context import compile_context_foundation
    from u3_plan22_interfaces import compile_interface_atlas
    from u3_plan22_search import closed_target_state, compile_route_campaign
    import plan22_apoly_check as checker

    environment_before = environment_snapshot()
    interface_object = compile_interface_atlas()
    action_object = compile_action_census()
    context_object = compile_context_foundation(interface_object, action_object)
    campaign_object = compile_route_campaign(
        context_object,
        maximum_proposals=MAX_SCHEDULES,
        maximum_retained_states=MAX_RETAINED_STATES,
        maximum_context_operations=MAX_CONTEXT_OPERATIONS,
        maximum_peak_weight=MAX_PEAK_WEIGHT,
    )
    interfaces = interface_object.to_data(include_rows=False)
    actions = action_object.to_data(include_rows=False)
    context = context_object.to_data(include_rows=False)
    campaign = campaign_object.to_data(include_rows=False)
    _validate_layers(interfaces, actions, context, campaign)

    selected = getattr(campaign_object, "selected_route", None)
    effect_object = getattr(selected, "effect", None) if selected else None
    effect = None
    if selected is not None:
        effect = selected.to_data(include_transitions=False)
        effect["strict_old_V_repair"] = bool(
            getattr(selected, "strict_old_v_repair", False)
        )
        effect["closed_target"] = closed_target_state(selected.final_state)
        if effect_object is not None:
            effect["final_repair_effect"] = effect_object.to_data(
                include_terms=False
            )
    independent = checker.apoly_report(
        interface_atlas=interface_object,
        action_census=action_object,
        context_foundation=context_object,
        route_campaign=campaign_object,
        environment_before=environment_before,
    )
    _require(independent.get("status") == "passed",
             "independent Plan-22 exact replay failed")

    # The inherited gate has an explicit no-hit result.  A positive Plan-22
    # route is a RouteReplay, while its final effect is a Plan-20
    # ExactEffectRow; neither may be silently passed to Plan 21's callback
    # protocol.  If this campaign ever finds a strict route, stop at that
    # typed handoff until literal H_root transform/replay callbacks exist.
    post_hit: object = _post_hit_handoff(selected)

    payload: dict[str, object] = {
        "kind": "plan22_repair_compatible_signed_k4_campaign",
        "status": "complete" if campaign_object.complete else "unknown",
        "manifest_sha256": manifest_report()["manifest_sha256"],
        "interface_atlas": interfaces,
        "action_census": actions,
        "context_foundation": context,
        "route_campaign": campaign,
        "effect": effect,
        "post_hit": post_hit,
        "independent_acceptance": independent,
        "raw_open_presentation_promoted": False,
        "termkey_only_match_promoted": False,
        "middle_support_action_promoted": False,
        "new_relation_shell_generated": False,
        "global_rank23_absence_claimed": False,
        "producer_started": True,
    }
    payload["decision"] = _decision(payload)
    payload["decision_count"] = 1
    payload["report_sha256"] = stable_digest(payload)
    return payload


def check_report(report: Mapping[str, object] | None = None) -> dict[str, object]:
    """Regenerate and validate the measured result."""

    _require(_inside_apoly(), "Plan-22 check requires the apoly runtime")
    steering_report.cache_clear()
    regenerated = steering_report()
    if report is not None:
        _require(dict(report) == regenerated,
                 "supplied Plan-22 report differs from live replay")
    _bound_digest(regenerated, "report_sha256", "Plan-22 report")
    _require(
        regenerated["manifest_sha256"] == manifest_report()["manifest_sha256"]
        and regenerated["decision_count"] == 1
        and regenerated["decision"] == _decision(regenerated)
        and regenerated["raw_open_presentation_promoted"] is False
        and regenerated["termkey_only_match_promoted"] is False
        and regenerated["middle_support_action_promoted"] is False
        and regenerated["new_relation_shell_generated"] is False
        and regenerated["global_rank23_absence_claimed"] is False,
        "Plan-22 outer result or scope guard changed",
    )
    independent = _mapping(regenerated["independent_acceptance"],
                           "independent acceptance")
    post_hit = _mapping(regenerated["post_hit"], "post-hit gate")
    _require(independent.get("status") == "passed"
             and independent.get("neighbor_repository_writes") is False
             and post_hit.get("status")
             == "not_run_no_passing_constructor",
             "independent read-only acceptance is absent or failed")
    return regenerated


def _commands() -> dict[str, Callable[[], dict[str, object]]]:
    return {
        "manifest": manifest_report,
        "status": status_report,
        "report": steering_report,
        "check": check_report,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=tuple(_commands()), nargs="?",
                        default="status")
    parser.add_argument("--indent", type=int, default=2)
    args = parser.parse_args(argv)
    rendered = json.dumps(_commands()[args.command](), sort_keys=True,
                          indent=args.indent)
    _require(len(rendered.encode("utf-8")) <= MAX_SERIALIZED_OUTPUT_BYTES,
             "serialized Plan-22 report exceeded the frozen bound")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = [
    "APOLY_COMMAND", "APOLY_REPORT_COMMAND", "MAX_CONTEXT_OPERATIONS",
    "MAX_PEAK_WEIGHT", "MAX_RETAINED_STATES", "MAX_SCHEDULES",
    "PLAN22_SCHEMA_VERSION", "Plan22CoordinatorError",
    "REPAIR_DIRECTION_ID", "SOURCE_FUTURE_ID", "check_report",
    "manifest_report", "status_report", "steering_report",
]
