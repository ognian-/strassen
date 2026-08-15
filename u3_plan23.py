#!/usr/bin/env python3
"""Coordinator for Plan 23's seven-arm entrance-synthesis campaign."""

from __future__ import annotations

import argparse
from collections import Counter
from functools import lru_cache
import json
from typing import Mapping

from plan23_fixture_data import (
    EXPECTED_CO_MINIMAL_A_PLUS_CUT_COUNT,
    EXPECTED_DIRECT_A_CONTINUATION_COUNT,
    EXPECTED_DIRECT_A_CUT_COUNT,
    EXPECTED_DIRECT_A_PAIR_COUNT,
    EXPECTED_EXACT_FULL_WITNESS_FIXED_COUNT,
    EXPECTED_OLD_V_CELLS,
    EXPECTED_ONE_HOLE_X_COUNT,
    EXPECTED_PLAN22_CONTEXT_FOUNDATION_ID,
    EXPECTED_PLAN22_INTERFACE_ATLAS_ID,
    EXPECTED_R1_CONSUMER_COUNT,
    EXPECTED_SOURCE_WEIGHT,
    EXPECTED_SELECTED_CUT_SCIENTIFIC_TIE_COUNT,
    EXPECTED_ROUTE_PROPOSAL_COUNT,
    EXPECTED_RETAINED_OWNER_STATE_COUNT,
    EXPECTED_STRICT_REPAIR_COUNT,
    EXPECTED_CO_MINIMAL_LITERAL_CUT_COUNT,
    EXPECTED_CO_MINIMAL_T_MINUS_CUT_COUNT,
    EXPECTED_CO_MINIMAL_CLEAN_R2_CUT_COUNT,
    EXPECTED_PLAN22_ROUTE_CAMPAIGN_ID,
    EXPECTED_ZERO_OPERATION_COUNT,
    SOURCE_FUTURE_ID,
)
from plan23_records import PLAN23_SCHEMA_VERSION
from u3_branch import stable_digest
from u3_plan23_contracts import MAX_HOLE_CONTRACTS, compile_hole_contracts
from u3_plan23_cuts import compile_cut_atlas
from u3_plan23_ingress import compile_existing_ingress
from u3_plan23_analysis import (
    ambiguity_atlas, residual_companion_atlas, route_pareto_atlas,
)
from u3_plan23_search import (
    MAX_SOURCE_READY_SUPPLIER_ARM_PAIRS, MAX_SUPPLIER_ROUTE_ATTEMPTS,
    compile_supplier_routes,
)
from u3_plan23_synthesis import (
    MAX_RETAINED_INCIDENT_SUPPORTS, MAX_SIGNING_CANDIDATES,
    MAX_SUPPORT_ROWS, compile_synthesis_shell, target_incidence_sizing,
)


APOLY_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B -m unittest -v test_plan23_apoly.py"
)
MAX_SERIALIZED_OUTPUT_BYTES = 1 << 30


class Plan23CoordinatorError(ValueError):
    """An inherited handoff, measured layer, or steering claim changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan23CoordinatorError(message)


def manifest_report() -> dict[str, object]:
    payload = {
        "kind": "plan23_manifest_report",
        "schema_version": PLAN23_SCHEMA_VERSION,
        "status": "frozen_bounded_scope",
        "active_source_future_id": SOURCE_FUTURE_ID,
        "structural_domain": {
            "A_entrance_cuts": EXPECTED_DIRECT_A_CUT_COUNT,
            "pairwise_A_star_relations": EXPECTED_DIRECT_A_PAIR_COUNT,
            "hole_contracts": EXPECTED_DIRECT_A_CONTINUATION_COUNT,
            "relation_weight": 3,
            "new_relations_per_route": 1,
            "existing_connectors_per_route": 1,
        },
        "resource_ceilings": {
            "support_rows": MAX_SUPPORT_ROWS,
            "retained_incident_supports": MAX_RETAINED_INCIDENT_SUPPORTS,
            "signing_candidates": MAX_SIGNING_CANDIDATES,
            "source_ready_supplier_arm_pairs": (
                MAX_SOURCE_READY_SUPPLIER_ARM_PAIRS
            ),
            "supplier_route_attempts": MAX_SUPPLIER_ROUTE_ATTEMPTS,
            "peak_live_weight": 32,
            "serialized_output_bytes": MAX_SERIALIZED_OUTPUT_BYTES,
        },
        "excluded": [
            "weight4_relation_generation",
            "second_new_atom_composition",
            "same_shell_BFS",
            "unrestricted_221_211_111_shells",
            "native_U3_kernel_completeness",
            "post_hit_H_root_saturation",
            "rank23_absence",
            "generation_connectivity_confluence_or_optimality",
        ],
        "apoly": {
            "command": APOLY_COMMAND,
            "mode": "read_only_independent_checker",
            "neighbor_repository_writes_allowed": False,
        },
        "producer_started": False,
    }
    payload["manifest_sha256"] = stable_digest(payload)
    return payload


def _build_foundation() -> tuple[object, object, object, object, object]:
    from u3_plan21_grammar import compile_named_bindings, compile_zero_closures
    from u3_plan22_actions import compile_action_census
    from u3_plan22_context import compile_context_foundation
    from u3_plan22_interfaces import compile_interface_atlas
    from u3_plan22_search import compile_route_campaign

    bindings = compile_named_bindings()
    zero = compile_zero_closures()
    interface = compile_interface_atlas(
        zero_closures=zero, bindings=bindings,
    )
    actions = compile_action_census()
    foundation = compile_context_foundation(interface, actions)
    campaign = compile_route_campaign(foundation)
    return bindings, zero, interface, foundation, campaign


def _validate_handoff(
    bindings: object, zero: object, interface: object, foundation: object,
    campaign: object,
) -> None:
    source = getattr(foundation, "source_state")
    _require(
        getattr(interface, "atlas_id") == EXPECTED_PLAN22_INTERFACE_ATLAS_ID
        and getattr(foundation, "foundation_id")
        == EXPECTED_PLAN22_CONTEXT_FOUNDATION_ID
        and source.view.source_future_id == SOURCE_FUTURE_ID
        and source.weight == EXPECTED_SOURCE_WEIGHT
        and tuple(source.view.profile.v_cells) == EXPECTED_OLD_V_CELLS
        and len(tuple(getattr(getattr(zero, "z2"), "operations")))
        == EXPECTED_ZERO_OPERATION_COUNT
        and getattr(interface, "exact_full_witness_fixed_count")
        == EXPECTED_EXACT_FULL_WITNESS_FIXED_COUNT
        and len(tuple(getattr(interface, "r1_consumers")))
        == EXPECTED_R1_CONSUMER_COUNT
        and len(tuple(getattr(foundation, "one_hole_x_items")))
        == EXPECTED_ONE_HOLE_X_COUNT
        and getattr(campaign, "campaign_id")
        == EXPECTED_PLAN22_ROUTE_CAMPAIGN_ID
        and getattr(campaign, "complete") is True
        and len(tuple(getattr(campaign, "proposals")))
        == EXPECTED_ROUTE_PROPOSAL_COUNT
        and len(tuple(getattr(campaign, "retained_states")))
        == EXPECTED_RETAINED_OWNER_STATE_COUNT
        and sum(bool(getattr(row, "strict_old_v_repair"))
                for row in getattr(campaign, "replays"))
        == EXPECTED_STRICT_REPAIR_COUNT
        and len(tuple(getattr(campaign, "selected_cut_tied_proposal_ids")))
        == EXPECTED_SELECTED_CUT_SCIENTIFIC_TIE_COUNT
        and len(tuple(getattr(campaign, "co_minimal_cut_groups")))
        == EXPECTED_CO_MINIMAL_LITERAL_CUT_COUNT
        and getattr(bindings, "source_state") is not None,
        "Plan-22/21 handoff changed before Plan-23 generation",
    )


def _decision(
    contracts: object, synthesis: object, routes: object,
    ingress: object, residuals: Mapping[str, object] | None = None,
) -> tuple[str, str]:
    compatible = tuple(row for row in getattr(contracts, "contracts")
                       if getattr(row, "suffix_compatible"))
    if not compatible:
        return (
            "H_no_viable_ideal_suffix",
            "plan24_resolve_measured_hole_contract_obstruction_strata",
        )
    if (not bool(getattr(synthesis, "complete"))
            or getattr(routes, "cursor") is not None):
        return "I_resume_inclusive_cursor", "plan24_resume_plan23_cursor_only"
    replays = tuple(getattr(routes, "replays"))
    closed23 = tuple(row for row in replays
                     if row.closed_target
                     and row.result_weight is not None
                     and row.result_weight <= 23)
    if closed23:
        return (
            "A_closed_M3_weight_at_most_23",
            "plan24_finalize_rigidity_orbits_and_independent_replay",
        )
    strict = tuple(row for row in replays if row.strict_old_v_repair)
    if strict:
        return (
            "B_strict_old_V_repair",
            "plan24_develop_positive_repair_family_and_critical_pairs",
        )
    # C is existential over one complete supplier/arm continuation family,
    # not a global histogram coincidence.  Every suffix-compatible contract
    # for that arm must have been scheduled and replayed from a grounded
    # prefix, and all of those continuations must fail at the same later cut.
    compatible_by_cut: dict[str, set[str]] = {}
    for contract in compatible:
        cut_id = getattr(contract, "cut_id", None)
        contract_id = getattr(contract, "contract_id", None)
        if type(cut_id) is str and type(contract_id) is str:
            compatible_by_cut.setdefault(cut_id, set()).add(contract_id)
    binding_by_id = {
        row.binding_id: row for row in getattr(routes, "bindings", ())
    }
    replay_by_binding = {row.binding_id: row for row in replays}
    grouped_bindings: dict[tuple[str, str, str], list[object]] = {}
    for binding in binding_by_id.values():
        grouped_bindings.setdefault((
            binding.supplier_kind, binding.supplier_id, binding.cut_id,
        ), []).append(binding)
    # Decision C is explicitly post-entrance: the grounded supplier must
    # first cross the selected A entrance.  A failure at that entrance is a
    # literal context-lift obstruction (Decision D), not evidence about the
    # common downstream suffix.
    downstream_stages = {
        "A_expansion", "R1_consumer", "X_chart", "repair",
    }

    def entrance_applied(replay: object) -> bool:
        return any(
            getattr(row, "stage", None) == "A_entrance"
            and getattr(row, "result_state_key_id", None) is not None
            for row in getattr(replay, "stages", ())
        )

    def failure_signature(replay: object) -> tuple[object, ...] | None:
        failed_stage = getattr(replay, "failed_stage", None)
        if failed_stage not in downstream_stages:
            return None
        matching = tuple(
            row for row in getattr(replay, "stages", ())
            if getattr(row, "stage", None) == failed_stage
        )
        if matching:
            stage_row = matching[-1]
            # Entrance, expansion, and repair are fixed across a declared
            # supplier/arm family, so their exact operation is part of the
            # cut.  R1/chart operations vary across the 4x4 Cartesian suffix;
            # there the literal reason and missing witness multiset decide
            # whether all continuations met the same obstruction.
            fixed_operation_id = (
                getattr(stage_row, "operation_id", None)
                if failed_stage in {"A_entrance", "A_expansion", "repair"}
                else None
            )
            return (
                failed_stage,
                fixed_operation_id,
                getattr(stage_row, "reason", None),
                tuple(sorted(getattr(
                    stage_row, "missing_witness_ids", (),
                ))),
            )
        if getattr(replay, "outcome", None) == "known_R1_inverse_loop":
            return (
                failed_stage, None, "known_R1_inverse_loop", (),
            )
        return None

    for (_, _, cut_id), group in sorted(grouped_bindings.items()):
        expected_contracts = compatible_by_cut.get(cut_id, set())
        scheduled_contracts = {row.contract_id for row in group}
        group_replays = tuple(
            replay_by_binding[row.binding_id]
            for row in group if row.binding_id in replay_by_binding
        )
        failure_signatures = {
            failure_signature(row) for row in group_replays
        }
        if (
            bool(expected_contracts)
            and scheduled_contracts == expected_contracts
            and len(group_replays) == len(group)
            and all(row.prefix_state_key_id is not None
                    for row in group_replays)
            and all(entrance_applied(row) for row in group_replays)
            and None not in failure_signatures
            and len(failure_signatures) == 1
        ):
            return (
                "C_grounded_hole_with_downstream_outcome",
                "plan24_resolve_measured_post_entrance_suffix_cut",
            )
    exact_rows = tuple(
        row for row in getattr(synthesis, "candidates", ())
        if getattr(row, "match_disposition")
        in {"exact_full_witness", "gauge_equivalent"}
        and getattr(row, "orientation") == "toward_target"
    )
    existing_rows = tuple(getattr(ingress, "incidences", ()))
    context_blocked = tuple(
        row for row in existing_rows
        if getattr(row, "source_status")
        in {"protected_context_conflict", "coordinate_context_blocked"}
        and not tuple(getattr(row, "missing_source_witness_ids", ()))
        and not tuple(getattr(
            row, "circular_downstream_witness_ids", (),
        ))
    )
    prefix_blocked = tuple(
        row for row in replays
        if getattr(row, "failed_stage", None)
        in {"supplier", "supplier_connector", "supplier_target"}
        and getattr(row, "outcome", None)
        in {"prefix_blocked", "protected_m_changed"}
    )
    entrance_blocked = tuple(
        row for row in replays
        if getattr(row, "failed_stage", None) == "A_entrance"
        and getattr(row, "outcome", None) == "suffix_blocked"
        and getattr(row, "prefix_state_key_id", None) is not None
    )
    compatible_cut_ids = set(compatible_by_cut)
    applied_entrance_cut_ids = {
        str(getattr(row, "cut_id")) for row in replays
        if any(
            getattr(stage, "stage", None) == "A_entrance"
            and getattr(stage, "result_state_key_id", None) is not None
            for stage in getattr(row, "stages", ())
        )
    }
    blocked_cut_ids = {
        str(getattr(row, "cut_id")) for row in context_blocked
        if type(getattr(row, "cut_id", None)) is str
    } | {
        str(getattr(row, "cut_id"))
        for row in prefix_blocked + entrance_blocked
        if type(getattr(row, "cut_id", None)) is str
    }
    if (compatible_cut_ids and not applied_entrance_cut_ids
            and blocked_cut_ids >= compatible_cut_ids):
        return (
            "D_exact_supplier_context_obstruction",
            "plan24_resolve_cominimal_literal_context_cancellation_frontier_strata",
        )
    residual_minimum = (
        None if residuals is None
        else residuals.get("minimum_missing_companion_count")
    )
    residual_family_count = (
        None if residuals is None
        else residuals.get("co_minimal_family_count")
    )
    if (exact_rows and type(residual_minimum) is int
            and residual_minimum > 0 and residual_family_count == 1):
        return (
            "E_target_relations_leave_companion_cut",
            "plan24_compose_second_target_restricted_atom_for_companion_family",
        )
    dispositions = Counter(dict(getattr(synthesis, "disposition_counts", ())))
    support_incidence = sum(
        count for name, count in dispositions.items() if name != "no_incidence"
    )
    if support_incidence:
        return (
            "F_support_incidence_without_unit_signing",
            "plan24_test_target_constrained_rational_signing_fiber",
        )
    return (
        "G_no_usable_weight3_support_incidence",
        "plan24_widen_one_measured_shell_axis",
    )


@lru_cache(maxsize=1)
def steering_report() -> dict[str, object]:
    bindings, zero, interface, foundation, inherited_campaign = (
        _build_foundation()
    )
    _validate_handoff(
        bindings, zero, interface, foundation, inherited_campaign,
    )
    cuts = compile_cut_atlas(
        interface_atlas=interface, source_state=foundation.source_state,
        operations=tuple(getattr(getattr(zero, "z2"), "operations")),
        repair=getattr(bindings, "repair_direction"),
    )
    _require(
        len(cuts.cuts) == EXPECTED_DIRECT_A_CUT_COUNT
        and len(cuts.relations) == EXPECTED_DIRECT_A_PAIR_COUNT
        and sum(len(row.continuation_ids) for row in cuts.cuts)
        == EXPECTED_DIRECT_A_CONTINUATION_COUNT
        and len({row.operation_id for row in cuts.cuts})
        == EXPECTED_CO_MINIMAL_A_PLUS_CUT_COUNT,
        "independent seven-arm reconstruction changed",
    )
    inherited_groups = tuple(inherited_campaign.co_minimal_cut_groups)
    inherited_a = tuple(row for row in inherited_groups
                        if row["kind"] == "A_plus_entrance")
    _require(
        len(inherited_a) == EXPECTED_CO_MINIMAL_A_PLUS_CUT_COUNT
        and sum(row["kind"] == "T_minus_entrance"
                for row in inherited_groups)
        == EXPECTED_CO_MINIMAL_T_MINUS_CUT_COUNT
        and sum(row["kind"] == "clean_R2_plus_supplier"
                for row in inherited_groups)
        == EXPECTED_CO_MINIMAL_CLEAN_R2_CUT_COUNT
        and {row["operation_id"] for row in inherited_a}
        == {row.operation_id for row in cuts.cuts},
        "raw seven-arm atlas disagrees with the live Plan-22 7/2/8 handoff",
    )
    contracts = compile_hole_contracts(cuts, foundation)
    _require(len(contracts.contracts) == MAX_HOLE_CONTRACTS,
             "hole-contract Cartesian product changed")
    ingress = compile_existing_ingress(cuts, contracts, foundation)
    sizing = target_incidence_sizing(cuts.cuts)
    synthesis = compile_synthesis_shell(cuts, contracts)
    routes = compile_supplier_routes(
        cuts, contracts, ingress, synthesis, foundation,
    )
    residuals = residual_companion_atlas(synthesis)
    ambiguities = ambiguity_atlas(routes)
    pareto = route_pareto_atlas(routes, cuts)
    decision, next_scope = _decision(
        contracts, synthesis, routes, ingress, residuals,
    )
    payload = {
        "kind": "plan23_steering_report",
        "status": "complete" if routes.complete else "unknown_capped",
        "manifest": manifest_report(),
        "handoff": {
            "source_future_id": foundation.source_state.view.source_future_id,
            "source_weight": foundation.source_state.weight,
            "old_V": list(foundation.source_state.view.profile.v_cells),
            "zero_operation_count": len(tuple(zero.z2.operations)),
            "exact_full_witness_fixed_count": (
                interface.exact_full_witness_fixed_count
            ),
            "interface_atlas_id": interface.atlas_id,
            "context_foundation_id": foundation.foundation_id,
            "route_campaign_id": inherited_campaign.campaign_id,
            "route_proposal_count": len(inherited_campaign.proposals),
            "selected_cut_scientific_tie_count": len(
                inherited_campaign.selected_cut_tied_proposal_ids
            ),
            "co_minimal_literal_cut_count": len(inherited_groups),
            "co_minimal_cut_kind_histogram": dict(sorted(Counter(
                row["kind"] for row in inherited_groups
            ).items())),
        },
        "cut_atlas": cuts.to_data(include_rows=False),
        "hole_contracts": contracts.to_data(include_rows=False),
        "existing_ingress": ingress.to_data(include_rows=False),
        "target_incidence_sizing": sizing,
        "target_synthesis": synthesis.to_data(include_rows=False),
        "supplier_routes": routes.to_data(include_rows=False),
        "residual_companions": residuals,
        "parse_ambiguities": ambiguities,
        "route_pareto": pareto,
        "decision": decision,
        "decision_count": 1,
        "next_scope": next_scope,
        "claim_boundary": {
            "embedded_U2_weight3_target_shell_only": True,
            "native_U3_completeness_claimed": False,
            "rank23_absence_claimed": False,
            "generation_or_confluence_claimed": False,
            "post_hit_H_root_run": False,
        },
        "producer_started": True,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


report = steering_report


def status_report() -> dict[str, object]:
    if steering_report.cache_info().currsize == 0:
        manifest = manifest_report()
        return {
            "kind": "plan23_status_report", "status": "not_run",
            "manifest_sha256": manifest["manifest_sha256"],
            "report_sha256": None, "producer_started": False,
        }
    complete = steering_report()
    return {
        "kind": "plan23_status_report", "status": complete["status"],
        "manifest_sha256": complete["manifest"]["manifest_sha256"],
        "report_sha256": complete["report_sha256"],
        "decision": complete["decision"], "producer_started": True,
    }


def check_report() -> dict[str, object]:
    from plan23_apoly_check import apoly_report
    from plan23_environment import environment_snapshot

    before = environment_snapshot()
    complete = steering_report()
    independent = apoly_report(complete)
    after = environment_snapshot()
    from plan23_environment import compare_environment_snapshots

    environment = compare_environment_snapshots(before, after)
    _require(
        independent["status"] == "passed"
        and environment["setup_binding_unchanged"] is True
        and environment["apoly_environment_unchanged"] is True,
        "Plan-23 independent or read-only environment check failed",
    )
    payload = {
        "kind": "plan23_acceptance_report", "status": "passed",
        "report_sha256": complete["report_sha256"],
        "independent": independent, "environment": environment,
    }
    payload["acceptance_sha256"] = stable_digest(payload)
    return payload


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", nargs="?", default="status",
        choices=("manifest", "cuts", "contracts", "ingress", "synthesis",
                 "routes", "report", "status", "check"),
    )
    parser.add_argument("--include-rows", action="store_true")
    return parser


def main() -> None:
    args = _parser().parse_args()
    functions = {
        "manifest": manifest_report,
        "cuts": lambda: compile_cut_atlas().to_data(
            include_rows=args.include_rows
        ),
        "contracts": lambda: compile_hole_contracts().to_data(
            include_rows=args.include_rows
        ),
        "ingress": lambda: compile_existing_ingress().to_data(
            include_rows=args.include_rows
        ),
        "synthesis": lambda: compile_synthesis_shell().to_data(
            include_rows=args.include_rows
        ),
        "routes": lambda: compile_supplier_routes().to_data(
            include_rows=args.include_rows
        ),
        "report": steering_report,
        "status": status_report,
        "check": check_report,
    }
    value = functions[args.command]()
    serialized = json.dumps(value, indent=2, sort_keys=True)
    if len(serialized.encode("ascii")) > MAX_SERIALIZED_OUTPUT_BYTES:
        raise Plan23CoordinatorError("serialized Plan-23 output exceeds cap")
    print(serialized)


if __name__ == "__main__":
    main()


__all__ = [
    "APOLY_COMMAND", "Plan23CoordinatorError", "check_report", "main",
    "manifest_report", "report", "status_report", "steering_report",
]
