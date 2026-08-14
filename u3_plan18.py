#!/usr/bin/env python3
"""Coordinator for Plan 18's exact exchange and flexible-closure campaign.

The manifest and status commands are producer-free.  The report command is
the only entry point that is allowed to build the finite terminal, exchange,
and coefficient layers.  Search cursors are inclusive first-unvisited
records; a cap is an unknown frontier, never a negative result.
The measured ``report``/``check`` path must run in the documented read-only
``apoly`` environment so the independent reconstruction is part of the same
report; ``manifest`` and ``status`` remain base-interpreter safe.
"""

from __future__ import annotations

import argparse
from functools import lru_cache
import json
from typing import Callable, Mapping

from u3_branch import stable_digest


PLAN18_SCHEMA_VERSION = 1
MAX_INDEPENDENT_REP_PRODUCTS = 48_328
MAX_CROSS_EXCHANGE_DEPTH = 3
MAX_TRANSIENT_WEIGHT = 32
MAX_RELATION_PLACEMENT_ATTEMPTS = 1_000_000
MAX_RETAINED_EXACT_STATES = 100_000
MAX_LINKED_COUPLED_PROPOSALS = 100_000
MAX_ABSORPTION_QUERIES = 10_000
APOLY_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B -m unittest -v test_plan18_apoly.py"
)
APOLY_REPORT_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B u3_plan18.py report"
)
MAX_SERIALIZED_OUTPUT_BYTES = 1 << 30


class Plan18CoordinatorError(ValueError):
    """A frozen input, campaign contract, or steering invariant changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan18CoordinatorError(message)


def manifest_report() -> dict[str, object]:
    """Return the frozen Plan-18 contract without starting a producer."""

    payload: dict[str, object] = {
        "kind": "plan18_manifest",
        "schema_version": PLAN18_SCHEMA_VERSION,
        "status": "frozen_finite_contract",
        "active_family": (
            "signed_coordinate_block26_three_seed_exact_exchange_"
            "and_flexible_fixed_locus_closure"
        ),
        "expected": {
            "plan17_application_states": 2_526,
            "mathematical_seed_terminals": 138,
            "relation_move_count": 624,
            "directed_exact_relations": 516,
            "unoriented_exact_relations": 258,
            "coupled_teacher_applications": 24,
            "raw_three_seed_cores": 10_530,
            "decorated_three_seed_representatives": 1_757,
            "observed_core_count": 396,
            "mixed_core_count": 10_134,
            "independent_mathematical_products": 44_113,
            "independent_distinct_support_endpoints": 43_929,
            "independent_repeated_column_rejections": 184,
            "abstract_products_without_rooted_histories": 41_577,
            "rooted_route_contexts": 12_734,
            "raw_root_transport_replays": 259_210,
            "rooted_depth_one_candidates": 111_382,
            "rooted_depth_one_cartesian": 6_570_744,
            "rooted_depth_one_all_source_absent": 6_459_362,
            "rooted_depth_one_full_sources": 37_254,
            "rooted_depth_one_partial_sources": 74_128,
            "coupled_context_sha256": (
                "6163d898e7a1931f135d4b968e3dcb8cf92c53f578b07781def19aaa587a72b4"
            ),
            "abstract_one_exchange_candidates": 806_411,
            "abstract_one_exchange_cartesian": 22_667_364,
            "abstract_one_exchange_all_source_absent": 21_860_953,
            "abstract_one_exchange_full_sources": 251_194,
            "abstract_cross_seed_exchanges": 368,
            "observed_private_defect": 18,
            "mixed_private_defect": 10,
            "maximum_terminal_cost": 4,
            "maximum_positive_relation_delta": 4,
            "maximum_terminal_source_depth": 3,
        },
        "caps": {
            "independent_representative_products": (
                MAX_INDEPENDENT_REP_PRODUCTS
            ),
            "cross_exchange_depth": MAX_CROSS_EXCHANGE_DEPTH,
            "transient_weight": MAX_TRANSIENT_WEIGHT,
            "relation_placement_attempts": (
                MAX_RELATION_PLACEMENT_ATTEMPTS
            ),
            "retained_exact_states": MAX_RETAINED_EXACT_STATES,
            "linked_coupled_proposals": MAX_LINKED_COUPLED_PROPOSALS,
            "absorption_queries": MAX_ABSORPTION_QUERIES,
        },
        "ordering": {
            "search": (
                "fair_core_lane_then_exchange_count_then_exact_u0_u1_"
                "then_peak_then_stable_id"
            ),
            "cursor": "inclusive_first_unvisited_zero_based",
            "state_identity": (
                "signed_live_terms_plus_owner_context_and_consumed_slots"
            ),
            "lossy_pareto_pruning_allowed": False,
        },
        "coefficient_gate": {
            "support_prefilter": "V_is_empty",
            "automatic_lift_criterion": "U0_and_U1_are_empty",
            "all_nonlinear_occurrences_bound": True,
            "discovery_point_is_target_point": False,
            "equations_replayed": 729,
        },
        "parked_plan17_cursor": {
            "automatic_resume": False,
            "processed_attempt_count": 100_000,
            "processed_prefix_sha256": (
                "3e96da05e1b1d3f3d6d9aa0b2a1d80d56e276e8fc053c9f104c8c31fa2dc2951"
            ),
        },
        "excluded": [
            "unrestricted_word_space_parser",
            "global_g15_plus_closure",
            "native_u3_kernel_enumeration",
            "new_signing_shell",
            "whole_corpus_mining",
            "ambient_nonlinear_solve",
            "repeated_support_charts",
            "automatic_plan17_cursor_resume",
            "global_rank23_absence_generation_confluence_or_minimum_claim",
        ],
        "apoly": {
            "command": APOLY_COMMAND,
            "report_command": APOLY_REPORT_COMMAND,
            "setup": "/home/ogi/github/poly_complex/SETUP.md",
            "mode": "read_only_independent_checker",
            "report_runtime_required": True,
            "neighbor_writes_allowed": False,
            "install_fetch_or_upgrade_allowed": False,
        },
        "producer_started": False,
    }
    payload["manifest_sha256"] = stable_digest(payload)
    return payload


def _has_cursor(report: Mapping[str, object]) -> bool:
    return any(report.get(name) not in (None, (), [], {}) for name in (
        "cursor", "search_cursor", "coefficient_cursor",
        "first_unvisited", "first_unvisited_candidate_id",
    ))


def _mapping(value: object, name: str) -> Mapping[str, object]:
    _require(isinstance(value, Mapping), f"{name} is not a mapping")
    return value


def _integer(value: object, name: str) -> int:
    _require(type(value) is int and value >= 0,
             f"{name} is not a nonnegative integer")
    return value


def _integer_keyed(
    value: object, name: str,
) -> dict[int, object]:
    rows = _mapping(value, name)
    output: dict[int, object] = {}
    for key, item in rows.items():
        _require(type(key) is int or
                 (type(key) is str and key.isdigit()),
                 f"{name} has a noninteger key")
        normalized = int(key)
        _require(normalized not in output, f"{name} has a duplicate key")
        output[normalized] = item
    return output


def _validate_layer_contracts(
    terminal: Mapping[str, object], search: Mapping[str, object],
    coefficients: Mapping[str, object],
) -> None:
    """Bind the coordinator to every load-bearing finite-layer premise."""

    expected = _mapping(manifest_report()["expected"],
                        "manifest expectations")
    premise = _mapping(terminal.get("premise"), "terminal premise")
    premise_bindings = {
        "application_state_count": "plan17_application_states",
        "application_route_count": "plan17_application_states",
        "mathematical_terminal_count": "mathematical_seed_terminals",
        "relation_move_count": "relation_move_count",
        "directed_relation_count": "directed_exact_relations",
        "unoriented_relation_count": "unoriented_exact_relations",
        "coupled_application_count": "coupled_teacher_applications",
        "maximum_terminal_cost": "maximum_terminal_cost",
        "maximum_positive_relation_delta": (
            "maximum_positive_relation_delta"
        ),
        "maximum_source_depth": "maximum_terminal_source_depth",
    }
    for actual_name, expected_name in premise_bindings.items():
        _require(
            premise.get(actual_name) == expected[expected_name],
            f"terminal premise changed: {actual_name}",
        )
    _require(
        terminal.get("literal_fixture_authenticated") is True
        and terminal.get("literal_mathematics_replayed") is True
        and terminal.get("digest_only_verification_used") is False
        and terminal.get("inherited_g15_authority_promoted") is False,
        "terminal replay or authority boundary changed",
    )

    _require(
        search.get("raw_core_count") == expected["raw_three_seed_cores"]
        and search.get("representative_core_count")
        == expected["decorated_three_seed_representatives"],
        "search raw/representative core population changed",
    )
    lanes = _mapping(search.get("raw_lane_histogram"),
                     "search raw lane histogram")
    _require(
        lanes.get("observed_orbit_triple")
        == expected["observed_core_count"]
        and lanes.get("mixed_high_low_low") == expected["mixed_core_count"],
        "search raw lane population changed",
    )
    _require(
        search.get("lossy_pareto_pruning_used") is False
        and search.get("global_rank23_absence_claimed") is False,
        "search pruning or authority boundary changed",
    )
    abstract_rejections = _mapping(
        search.get("abstract_endpoint_rejection_histogram"),
        "abstract endpoint rejection histogram",
    )
    abstract_weights = _mapping(
        search.get("abstract_weight_histogram"),
        "abstract endpoint weight histogram",
    )
    abstract_scores = _mapping(
        search.get("abstract_score_histogram"),
        "abstract endpoint score histogram",
    )
    abstract_v = _mapping(
        search.get("abstract_v_histogram"),
        "abstract endpoint V histogram",
    )
    normalized_abstract_weights = _integer_keyed(
        abstract_weights, "abstract endpoint weight histogram",
    )
    normalized_abstract_v = _integer_keyed(
        abstract_v, "abstract endpoint V histogram",
    )
    _require(
        search.get("mathematical_independent_complete") is True
        and search.get("independent_proposal_count")
        == expected["independent_mathematical_products"]
        and search.get("abstract_mathematical_replay_count")
        == expected["independent_mathematical_products"]
        and search.get("abstract_endpoint_count")
        == expected["independent_distinct_support_endpoints"]
        and dict(abstract_rejections) == {
            "live exact term is repeated":
                expected["independent_repeated_column_rejections"],
        }
        and normalized_abstract_weights == {
            23: 1_757, 24: 1_893, 25: 3_367, 26: 8_336,
            27: 2_580, 28: 4_200, 29: 6_372, 30: 5_640,
            31: 5_528, 32: 4_256,
        }
        and dict(abstract_scores) == {
            "10,0": 12_949, "18,0": 30_980,
        }
        and normalized_abstract_v == {10: 12_949, 18: 30_980},
        "complete mathematical Phase-A census changed or was hidden",
    )
    _require(
        search.get("abstract_one_exchange_complete") is True
        and search.get("abstract_one_exchange_candidate_count")
        == expected["abstract_one_exchange_candidates"]
        and search.get("abstract_one_exchange_cartesian_count")
        == expected["abstract_one_exchange_cartesian"]
        and search.get("abstract_one_exchange_all_source_absent_count")
        == expected["abstract_one_exchange_all_source_absent"]
        and search.get("abstract_one_exchange_full_source_count")
        == expected["abstract_one_exchange_full_sources"]
        and search.get("abstract_one_exchange_partial_source_count")
        == expected["abstract_one_exchange_candidates"] \
            - expected["abstract_one_exchange_full_sources"]
        and search.get("abstract_cross_exchange_count")
        == expected["abstract_cross_seed_exchanges"]
        and search.get("abstract_cross_exchange_score_histogram")
        == {"18,0,18": 368}
        and _integer_keyed(
            search.get("abstract_cross_exchange_weight_histogram"),
            "abstract cross-exchange weight histogram",
        ) == {28: 48, 29: 48, 30: 80, 31: 192}
        and search.get("abstract_cross_exchange_lane_histogram")
        == {"observed_orbit_triple": 368}
        and search.get("abstract_cross_exchange_cancellation_count") == 0
        and isinstance(search.get("abstract_one_exchange_sha256"), str)
        and len(str(search.get("abstract_one_exchange_sha256"))) == 64,
        "complete abstract one-exchange census changed or was hidden",
    )
    route_rejections = _mapping(
        search.get("rooted_route_context_rejection_histogram"),
        "rooted route-context rejection histogram",
    )
    route_lanes = _mapping(
        search.get("rooted_route_context_lane_histogram"),
        "rooted route-context lane histogram",
    )
    stages = _mapping(search.get("stage_histogram"),
                      "search stage histogram")
    _require(
        search.get("semantic_context_blocked_count")
        == expected["abstract_products_without_rooted_histories"]
        and search.get("independent_route_context_count")
        == expected["rooted_route_contexts"]
        and search.get("independent_route_context_complete") is True
        and search.get("rooted_route_context_attempt_count")
        == expected["rooted_route_contexts"]
        and search.get("rooted_route_context_applied_count")
        == expected["rooted_route_contexts"]
        and search.get("independent_state_count")
        == expected["rooted_route_contexts"]
        and stages.get("independent_state")
        == expected["rooted_route_contexts"]
        and not route_rejections
        and dict(route_lanes) == {
            "mixed_high_low_low": expected["rooted_route_contexts"],
        }
        and search.get("independent_complete") is True
        and search.get("raw_replay_complete") is True
        and search.get("declared_shell_complete") in {True, False},
        "rooted route reconstruction or completion axes changed",
    )
    _require(
        search.get("raw_replay_proposal_count")
        == expected["raw_root_transport_replays"],
        "raw root-transport population changed",
    )
    raw_dispositions = _mapping(
        search.get("raw_replay_disposition_histogram"),
        "raw replay disposition histogram",
    )
    _require(
        sum(_integer(value, "raw replay disposition population")
            for value in raw_dispositions.values())
        == expected["raw_root_transport_replays"],
        "raw replay dispositions do not cover the replay population",
    )
    depth_one_complete = search.get("rooted_depth_one_complete")
    depth_two_status = search.get("rooted_depth_two_status")
    depth_three_status = search.get("rooted_depth_three_status")
    coupled_disposition = search.get("coupled_disposition")
    _require(
        depth_one_complete in {True, False}
        and isinstance(depth_two_status, str)
        and isinstance(depth_three_status, str)
        and search.get("coupled_teacher_count")
        == expected["coupled_teacher_applications"]
        and isinstance(search.get("coupled_triggered"), bool)
        and isinstance(coupled_disposition, str)
        and search.get("coupled_triggered")
        == coupled_disposition.startswith("triggered"),
        "depth or coupled-lane disposition is absent or inconsistent",
    )
    if _has_cursor(search):
        _require(search.get("declared_shell_complete") is False,
                 "cursor-bearing search falsely claims shell completion")
        cursor = _mapping(search.get("cursor"), "search cursor")
        next_proposal = _mapping(
            cursor.get("next_proposal"), "search cursor next proposal",
        )
        _require(
            cursor.get("convention")
            == "inclusive_first_unvisited_zero_based"
            and cursor.get("stage") in {
                "exact_relation_placement", "placement_retained_state_cap",
            }
            and _integer(cursor.get("next_index"),
                         "search cursor next index")
            == _integer(cursor.get("processed_count"),
                        "search cursor processed count")
            == _integer(search.get("placement_attempt_count"),
                        "placement attempt count")
            and all(
                isinstance(cursor.get(name), str)
                and len(str(cursor.get(name))) == 64
                and all(character in "0123456789abcdef"
                        for character in str(cursor.get(name)))
                for name in ("ordering_sha256", "processed_prefix_sha256")
            )
            and isinstance(next_proposal.get("proposal_id"), str)
            and len(str(next_proposal.get("proposal_id"))) == 64,
            "search cursor is not an exact inclusive placement boundary",
        )
        if cursor.get("stage") in {
            "exact_relation_placement", "placement_retained_state_cap",
        }:
            _require(
                depth_one_complete is False
                and depth_two_status == "not_started"
                and depth_three_status == "not_started"
                and coupled_disposition
                == "raw_complete_relation_placement_cursor_retained",
                "placement cursor was promoted past its exact frontier",
            )
    if search.get("declared_shell_complete") is True:
        rejections = _mapping(search.get("rejection_histogram"),
                              "rooted Phase-B rejection histogram")
        rejection_count = sum(
            _integer(value, "rooted Phase-B rejection population")
            for value in rejections.values()
        )
        depth_one_candidates = expected["rooted_depth_one_candidates"]
        _require(
            depth_one_complete is True
            and search.get("rooted_depth_one_candidate_count")
            == depth_one_candidates
            and search.get("rooted_depth_one_cartesian_count")
            == expected["rooted_depth_one_cartesian"]
            and search.get("rooted_depth_one_all_source_absent_count")
            == expected["rooted_depth_one_all_source_absent"]
            and search.get("rooted_depth_one_full_source_count")
            == expected["rooted_depth_one_full_sources"]
            and search.get("rooted_depth_one_partial_source_count")
            == expected["rooted_depth_one_partial_sources"]
            and search.get("placement_attempt_count") == depth_one_candidates
            and isinstance(search.get("rooted_depth_one_ordering_sha256"), str)
            and len(str(search.get("rooted_depth_one_ordering_sha256"))) == 64
            and search.get("rooted_cross_applied_count") == 0
            and search.get("rooted_cross_source_count") == 0
            and depth_two_status == "empty_cross_ancestry_frontier"
            and depth_three_status == "empty_cross_ancestry_frontier"
            and search.get("coupled_triggered") is False
            and search.get("coupled_trigger_port_count") == 0
            and search.get("coupled_eligible_teacher_count") == 0
            and search.get("coupled_context_blocked_teacher_count") == 24
            and search.get(
                "coupled_rooted_route_availability_histogram"
            ) == {
                "0,0": 16, "0,31": 4, "31,0": 2,
                "0,18": 1, "18,0": 1,
            }
            and search.get("coupled_context_sha256")
            == expected["coupled_context_sha256"]
            and coupled_disposition
            == "not_triggered_no_fully_rooted_teacher_context"
            and search.get("mathematical_context_blocked_count")
            == expected["abstract_cross_seed_exchanges"]
            and search.get("stable_fixed_locus_defect_port") is None
            and search.get("exact_state_count")
            == expected["rooted_route_contexts"]
                + depth_one_candidates - rejection_count,
            "declared shell completion omits a depth or coupled lane",
        )
    _require(
        _integer(search.get("independent_proposal_count"),
                 "independent proposal count")
        <= MAX_INDEPENDENT_REP_PRODUCTS,
        "independent representative product ceiling was exceeded",
    )
    _require(
        _integer(search.get("raw_replay_count"), "raw replay count")
        == _integer(search.get("raw_replay_proposal_count"),
                    "raw replay proposal count")
        and isinstance(search.get("raw_replay_sha256"), str)
        and len(str(search.get("raw_replay_sha256"))) == 64,
        "complete raw promotion lacks exact replay accounting",
    )
    _require(
        isinstance(search.get("raw_replay_ordering_sha256"), str)
        and len(str(search.get("raw_replay_ordering_sha256"))) == 64
        and all(character in "0123456789abcdef"
                for character in str(
                    search.get("raw_replay_ordering_sha256")
                ))
        and all(character in "0123456789abcdef"
                for character in str(search.get("raw_replay_sha256"))),
        "raw replay completion lacks exact order and replay digests",
    )
    _require(
        search.get("raw_replay_ordering_sha256")
        != search.get("raw_replay_sha256"),
        "raw replay ordering and outcome digests were conflated",
    )

    _require(
        _integer(coefficients.get("input_drift_count"),
                 "coefficient input-drift count") == 0,
        "coefficient iff reconstruction reported input drift",
    )
    _require(coefficients.get("global_rank_claimed") is False,
             "coefficient campaign exceeded its authority")
    request_count = _integer(search.get("coefficient_request_count"),
                             "search coefficient request count")
    ordered = coefficients.get("ordered_request_ids")
    _require(type(ordered) is list and len(ordered) == request_count,
             "search/coefficient request populations disagree")
    coefficient_cursor = coefficients.get("cursor")
    coefficient_complete = coefficient_cursor is None
    if coefficient_complete:
        _require(
            coefficients.get("status") == "complete"
            and coefficients.get("total_queries_visited") == request_count,
            "cursor-free coefficient campaign is not complete",
        )


def _outer_status(
    search: Mapping[str, object], coefficients: Mapping[str, object],
) -> str:
    """Classify only a verified hit, inclusive frontier, or closed shell."""

    if _integer(coefficients.get("verified_rank_le_23_count"),
                "verified rank count"):
        return "verified_rank_le_23"
    if _has_cursor(search):
        return "unknown_frontier"
    _require(
        search.get("declared_shell_complete") is True,
        "unfinished search has no exact inclusive cursor",
    )
    if _has_cursor(coefficients):
        return "unknown_frontier"
    _require(coefficients.get("status") == "complete",
             "cursor-free coefficient campaign is not complete")
    return "complete_declared_exchange_shell"


def _apoly_reporter() -> Callable[..., dict[str, object]]:
    """Fail before producers when the measured report lacks Environment A."""

    import plan18_apoly_check as checker

    _require(
        checker.sp is not None and checker.nx is not None,
        "Plan-18 report/check requires the documented read-only apoly "
        f"runtime; run: {APOLY_REPORT_COMMAND}",
    )
    return checker.apoly_report


def _decision(
    search: Mapping[str, object], coefficients: Mapping[str, object],
) -> str:
    """Choose exactly one Plan-19 scope in the order fixed by plan-18.md."""

    if int(coefficients.get("verified_rank_le_23_count", 0)):
        return "plan19_validate_and_classify_exact_rank_le_23_hit"

    # Any relevant unfinished work outranks non-hit conclusions.  A cursor
    # report must state whether it can still improve the currently selected
    # row; producers default to True when they cannot prove otherwise.
    relevant_cursor = (
        (_has_cursor(search)
         and bool(search.get("cursor_can_change_steering", True)))
        or (_has_cursor(coefficients)
            and bool(coefficients.get("cursor_can_change_steering", True)))
    )
    if relevant_cursor:
        return "plan19_resume_exact_plan18_cursor"

    if int(search.get("support_feasible_fixed_locus_obstructed_count", 0)):
        return "plan19_smallest_support_feasible_nonlinear_fiber"
    if int(search.get("positive_overhead_fixed_locus_feasible_count", 0)):
        return "plan19_smallest_exact_cancellation_port"
    if search.get("stable_fixed_locus_defect_port") not in (
        None, (), [], {}, "",
    ):
        return "plan19_smallest_missing_fixed_locus_terminal_family"
    if int(search.get("mathematical_context_blocked_count", 0)):
        return "plan19_smallest_exact_context_lift"
    if bool(search.get("declared_shell_complete", False)):
        return "plan19_widen_smallest_measured_exchange_shell"
    raise Plan18CoordinatorError(
        "campaign has neither a verified result, a cursor, nor a typed cut"
    )


@lru_cache(maxsize=1)
def steering_report() -> dict[str, object]:
    """Run every Plan-18 phase and derive one evidence-selected next scope."""

    apoly_report = _apoly_reporter()
    from u3_plan18_terminals import (
        reconcile_terminal_fixture, terminal_atlas_report,
    )
    from u3_plan18_search import compile_exchange_campaign
    from u3_plan18_coefficients import coefficient_campaign

    terminal = terminal_atlas_report(reconcile_live=False)
    reconciliation = reconcile_terminal_fixture()
    reconciliation["reconciliation_sha256"] = stable_digest(reconciliation)
    exchange_campaign = compile_exchange_campaign()
    search = exchange_campaign.to_data(include_states=False)
    requests = tuple(getattr(exchange_campaign, "coefficient_requests", ()))
    coefficient_run = coefficient_campaign(requests)
    coefficients = coefficient_run.to_data(include_targets=True)
    # Coordinator-facing aliases preserve the plan's vocabulary without
    # weakening the strict coefficient record API.
    coefficients["verified_rank_le_23_count"] = coefficients[
        "rank_le_23_count"
    ]
    coefficients["coefficient_cursor"] = coefficients["cursor"]

    _validate_layer_contracts(terminal, search, coefficients)
    handoffs = tuple(getattr(exchange_campaign, "nonlinear_handoffs", ()))
    discoveries_by_id = {
        row.discovery.discovery_id: row.discovery for row in requests
    }
    discoveries_by_id.update({
        row.discovery.discovery_id: row.discovery for row in handoffs
    })
    dispositions = tuple(coefficient_run.dispositions)
    independent = apoly_report(
        tuple(discoveries_by_id[key] for key in sorted(discoveries_by_id)),
        requests=requests, dispositions=dispositions,
        nonlinear_handoffs=handoffs,
        coefficient_campaigns=(coefficient_run,),
        full_coefficient_campaign=(
            coefficient_run if coefficient_run.complete else None
        ),
        search_cursor=exchange_campaign.cursor,
        search_campaign_summary=search,
    )
    _require(
        independent.get("status") == "passed"
        and independent.get("neighbor_repository_writes") is False
        and independent.get("environment_install_or_upgrade_performed")
        is False,
        "read-only independent acceptance did not pass",
    )
    comparison = _mapping(
        independent.get("environment_comparison"),
        "independent environment comparison",
    )
    _require(comparison.get("apoly_environment_unchanged") is True,
             "shared apoly environment changed during acceptance")
    decision = _decision(search, coefficients)
    witness_payload = {
        "discoveries": [discoveries_by_id[key].to_data(include_terms=True)
                        for key in sorted(discoveries_by_id)],
        "coefficient_requests": [
            row.to_data(include_factors=True) for row in requests
        ],
        "nonlinear_handoffs": [
            row.to_data(include_trace=True) for row in handoffs
        ],
        "coefficient_dispositions": [
            row.to_data(include_target=True) for row in dispositions
        ],
    }
    witness_payload["witness_sha256"] = stable_digest(witness_payload)
    payload: dict[str, object] = {
        "kind": "plan18_exact_exchange_campaign",
        "status": _outer_status(search, coefficients),
        "manifest_sha256": manifest_report()["manifest_sha256"],
        "terminals": terminal,
        "live_fixture_reconciliation": reconciliation,
        "search": search,
        "coefficients": coefficients,
        "scientific_witnesses": witness_payload,
        "independent_acceptance": independent,
        "decision": decision,
        "decision_count": 1,
        "global_rank23_absence_claimed": False,
        "producer_started": True,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


def status_report() -> dict[str, object]:
    """Return a cheap status record and never start the campaign."""

    manifest = manifest_report()
    return {
        "kind": "plan18_status",
        "status": "ready_frozen_contract",
        "manifest_sha256": manifest["manifest_sha256"],
        "producer_started": False,
    }


def check_report(
    report: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Revalidate a measured report without weakening its witness contract."""

    complete = steering_report() if report is None else dict(report)
    _require(complete.get("kind") == "plan18_exact_exchange_campaign",
             "Plan-18 check received the wrong report kind")
    supplied_report_sha256 = complete.get("report_sha256")
    _require(
        isinstance(supplied_report_sha256, str)
        and len(supplied_report_sha256) == 64
        and supplied_report_sha256 == stable_digest({
            key: value for key, value in complete.items()
            if key != "report_sha256"
        }),
        "Plan-18 report digest does not bind the measured payload",
    )
    terminal = _mapping(complete.get("terminals"), "terminal report")
    search = _mapping(complete.get("search"), "search report")
    coefficients = _mapping(complete.get("coefficients"),
                            "coefficient report")
    _validate_layer_contracts(terminal, search, coefficients)
    _require(complete.get("status") == _outer_status(search, coefficients),
             "outer campaign status is not derived from its frontiers")
    _require(complete.get("decision_count") == 1
             and complete.get("decision") == _decision(search, coefficients),
             "Plan 18 did not retain exactly one evidence-derived decision")
    _require(complete.get("global_rank23_absence_claimed") is False,
             "Plan-18 report exceeded its rank authority")

    reconciliation = _mapping(
        complete.get("live_fixture_reconciliation"),
        "live fixture reconciliation",
    )
    _require(
        reconciliation.get("status") == "exact_literal_match"
        and reconciliation.get("independent_live_provenance_reconciled")
        is True
        and reconciliation.get("route_ledgers_independently_derived") is True
        and reconciliation.get("reconciliation_sha256")
        == stable_digest({
            key: value for key, value in reconciliation.items()
            if key != "reconciliation_sha256"
        }),
        "live fixture reconciliation record is absent or changed",
    )
    witnesses = _mapping(complete.get("scientific_witnesses"),
                         "scientific witnesses")
    witness_rows = {
        key: witnesses.get(key) for key in (
            "discoveries", "coefficient_requests", "nonlinear_handoffs",
            "coefficient_dispositions",
        )
    }
    _require(all(type(value) is list for value in witness_rows.values())
             and witnesses.get("witness_sha256")
             == stable_digest(witness_rows),
             "scientific witness section is incomplete or changed")
    _require(
        len(witness_rows["coefficient_requests"])
        == search.get("coefficient_request_count")
        and len(witness_rows["nonlinear_handoffs"])
        == search.get("nonlinear_handoff_count")
        and len(witness_rows["coefficient_dispositions"])
        == coefficients.get("queries_visited_this_run"),
        "scientific witness populations differ from report summaries",
    )
    discoveries = witness_rows["discoveries"]
    requests = witness_rows["coefficient_requests"]
    handoffs = witness_rows["nonlinear_handoffs"]
    dispositions = witness_rows["coefficient_dispositions"]
    discovery_ids = {
        row.get("discovery_id") for row in discoveries
        if isinstance(row, Mapping)
    }
    request_ids = {
        row.get("request_id") for row in requests
        if isinstance(row, Mapping)
    }
    _require(
        len(discovery_ids) == len(discoveries)
        and len(request_ids) == len(requests)
        and all(isinstance(row, Mapping)
                and row.get("discovery_id") in discovery_ids
                for row in (*requests, *handoffs))
        and all(isinstance(row, Mapping)
                and row.get("request_id") in request_ids
                and row.get("status") == "exact_rational_closure"
                and isinstance(row.get("target_point"), Mapping)
                for row in dispositions),
        "scientific requests, handoffs, or targets lost witness linkage",
    )
    verified_from_witnesses = sum(
        row.get("rank_le_23") is True for row in dispositions
    )
    _require(
        verified_from_witnesses
        == coefficients.get("verified_rank_le_23_count"),
        "verified-rank summary differs from retained target witnesses",
    )
    acceptance = _mapping(complete.get("independent_acceptance"),
                          "independent acceptance")
    comparison = _mapping(acceptance.get("environment_comparison"),
                          "environment comparison")
    _require(
        acceptance.get("status") == "passed"
        and acceptance.get("neighbor_repository_writes") is False
        and acceptance.get("environment_install_or_upgrade_performed")
        is False
        and comparison.get("apoly_environment_unchanged") is True,
        "read-only independent acceptance record is absent or failed",
    )
    baseline = _mapping(acceptance.get("baseline"),
                        "independent baseline")
    independent_terminals = _mapping(
        baseline.get("terminals"), "independent terminal baseline",
    )
    independent_composition = _mapping(
        baseline.get("composition"), "independent composition baseline",
    )
    independent_coefficients = _mapping(
        acceptance.get("coefficient"), "independent coefficient replay",
    )
    independent_phase_a = _mapping(
        acceptance.get("phase_a"), "independent Phase-A replay",
    )
    independent_rooted_routes = _mapping(
        acceptance.get("rooted_route_contexts"),
        "independent rooted route-context replay",
    )
    _require(
        independent_terminals.get("terminal_count") == 138
        and independent_terminals.get("directed_relation_count") == 516
        and independent_composition.get("open_core_count") == 10_530
        and independent_coefficients.get("request_count") == len(requests)
        and independent_coefficients.get("disposition_count")
        == len(dispositions)
        and independent_coefficients.get("nonlinear_handoff_count")
        == len(handoffs),
        "independent checker populations differ from measured witnesses",
    )
    _require(
        independent_phase_a.get("status") == "passed"
        and independent_phase_a.get("proposal_count") == 44_113
        and independent_phase_a.get("accepted_endpoint_count") == 43_929
        and independent_phase_a.get("support_feasible_count") == 0
        and independent_phase_a.get("fixed_locus_feasible_count") == 0
        and independent_phase_a.get(
            "producer_summary_used_as_regeneration_input"
        ) is False,
        "complete Phase-A census lacks independent regeneration",
    )
    _require(
        independent_rooted_routes.get("status") == "passed"
        and independent_rooted_routes.get("proposal_count") == 12_734
        and independent_rooted_routes.get("applied_count") == 12_734
        and independent_rooted_routes.get("rejection_histogram") == {}
        and independent_rooted_routes.get("ordering_sha256")
        == search.get("rooted_route_context_ordering_sha256")
        and independent_rooted_routes.get("state_sha256")
        == search.get("rooted_route_context_state_sha256")
        and independent_rooted_routes.get(
            "future_key_includes_local_depth"
        ) is True
        and independent_rooted_routes.get(
            "producer_summary_used_as_regeneration_input"
        ) is False,
        "rooted route contexts lack independent exact regeneration",
    )
    if search.get("declared_shell_complete") is True:
        independent_rooted_phase_b = _mapping(
            acceptance.get("rooted_phase_b"),
            "independent rooted Phase-B replay",
        )
        _require(
            independent_rooted_phase_b.get("status") == "passed"
            and independent_rooted_phase_b.get("candidate_count") == 111_382
            and independent_rooted_phase_b.get("cartesian_count")
            == 6_570_744
            and independent_rooted_phase_b.get("all_source_absent_count")
            == 6_459_362
            and independent_rooted_phase_b.get("full_source_count") == 37_254
            and independent_rooted_phase_b.get("partial_source_count")
            == 74_128
            and independent_rooted_phase_b.get("cross_applied_count") == 0
            and independent_rooted_phase_b.get("cross_source_count") == 0
            and independent_rooted_phase_b.get(
                "coupled_trigger_port_count"
            ) == 0
            and independent_rooted_phase_b.get(
                "coupled_eligible_teacher_count"
            ) == 0
            and independent_rooted_phase_b.get(
                "coupled_context_blocked_teacher_count"
            ) == 24
            and independent_rooted_phase_b.get(
                "coupled_rooted_route_availability_histogram"
            ) == {
                "0,0": 16, "0,31": 4, "31,0": 2,
                "0,18": 1, "18,0": 1,
            }
            and independent_rooted_phase_b.get("coupled_context_sha256")
            == search.get("coupled_context_sha256")
            and independent_rooted_phase_b.get(
                "eligible_teacher_result_and_companion_ports_checked"
            ) is True
            and independent_rooted_phase_b.get(
                "depth_two_frontier_empty"
            ) is True
            and independent_rooted_phase_b.get(
                "depth_three_frontier_empty_by_predecessor"
            ) is True
            and independent_rooted_phase_b.get(
                "producer_summary_used_as_regeneration_input"
            ) is False,
            "closed rooted Phase-B/coupled cut lacks independent replay",
        )
    if search.get("raw_replay_complete") is True:
        independent_raw = _mapping(
            acceptance.get("raw_replay"), "independent raw replay",
        )
        _require(
            independent_raw.get("status") == "passed"
            and independent_raw.get("proposal_count") == 259_210
            and independent_raw.get("ordering_sha256")
            == search.get("raw_replay_ordering_sha256")
            and independent_raw.get("replay_sha256")
            == search.get("raw_replay_sha256")
            and independent_raw.get("disposition_histogram")
            == search.get("raw_replay_disposition_histogram")
            and independent_raw.get("exact_h_root_transport") is True
            and independent_raw.get(
                "producer_summary_used_as_regeneration_input"
            ) is False,
            "complete raw replay lacks independent literal regeneration",
        )
    independent_one_exchange = _mapping(
        acceptance.get("abstract_one_exchange"),
        "independent abstract one-exchange replay",
    )
    _require(
        independent_one_exchange.get("status") == "passed"
        and independent_one_exchange.get("candidate_count") == 806_411
        and independent_one_exchange.get("cartesian_count") == 22_667_364
        and independent_one_exchange.get("all_source_absent_count")
        == 21_860_953
        and independent_one_exchange.get("full_source_count") == 251_194
        and independent_one_exchange.get("cross_exchange_count") == 368
        and independent_one_exchange.get("summary_sha256")
        == search.get("abstract_one_exchange_sha256")
        and independent_one_exchange.get(
            "producer_summary_used_as_regeneration_input"
        ) is False,
        "abstract one-exchange science lacks independent regeneration",
    )
    if _has_cursor(search):
        cursor_check = acceptance.get("search_cursor")
        cursor = _mapping(search.get("cursor"), "search cursor")
        _require(
            isinstance(cursor_check, Mapping)
            and cursor_check.get("status") == "passed"
            and cursor_check.get("stage") == cursor.get("stage")
            and cursor_check.get("next_index") == cursor.get("next_index")
            and cursor_check.get("processed_count")
            == cursor.get("processed_count")
            and cursor_check.get(
                "literal_prefix_regenerated_independently"
            ) is True
            and cursor_check.get(
                "producer_ordering_or_next_row_supplied"
            ) is False,
                 "search cursor lacks an independent boundary replay")
    return {
        "kind": "plan18_check",
        "status": "passed",
        "manifest_sha256": complete["manifest_sha256"],
        "report_sha256": complete.get("report_sha256"),
        "fixture_sha256": terminal.get("fixture_sha256"),
        "search_sha256": search.get("campaign_sha256"),
        "coefficient_sha256": coefficients.get("campaign_sha256"),
        "independent_acceptance_sha256": acceptance.get("report_sha256"),
        "decision": complete["decision"],
        "frontier_or_complete_shell_verified": True,
        "global_rank23_absence_claimed": False,
    }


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
             "serialized Plan-18 report exceeded the frozen bound")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = [
    "APOLY_COMMAND", "APOLY_REPORT_COMMAND", "MAX_ABSORPTION_QUERIES",
    "MAX_CROSS_EXCHANGE_DEPTH", "MAX_INDEPENDENT_REP_PRODUCTS",
    "MAX_LINKED_COUPLED_PROPOSALS", "MAX_RELATION_PLACEMENT_ATTEMPTS",
    "MAX_RETAINED_EXACT_STATES", "MAX_TRANSIENT_WEIGHT",
    "PLAN18_SCHEMA_VERSION", "Plan18CoordinatorError",
    "check_report", "manifest_report", "status_report", "steering_report",
]
