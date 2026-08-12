#!/usr/bin/env python3
"""Coordinator for Plan 10's seed-boundary-zero ``J.1m_7`` program.

Extended producers are explicit commands.  In particular, ``report`` and
``status`` consume frozen buffer/H8 summaries and never launch the 7,633-root
support campaign, the two-route buffer replay, or the H8 producer replay.
"""

from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Callable
import json

from plan10_records import (
    BUFFER_RULE,
    FLEXIBLE_RULE,
    ROOT_ORDER,
    SIX_CORE_ORDER,
    Plan10Manifest,
)
from u3_anchor import anchored_roots
from u3_branch import stable_digest
from u3_core_coefficients import (
    compile_coefficient_problem,
    plan10_attempt_data,
    run_plan10_coefficient_routes,
    verify_coefficient_problem,
)
from u3_h8_projection import (
    EXPECTED_H8_AGGREGATES,
    EXPECTED_H8_CONTROL_ROWS,
    EXPECTED_H8_INVENTORY_SHA256,
    EXPECTED_H8_REPEATED_BY_BOUNDARY_AND_SPECIAL_PROFILE,
    EXPECTED_H8_REPEATED_BY_BOUNDARY_ORDINAL,
    EXPECTED_H8_SPECIAL_PROFILE_SHA256,
    EXPECTED_H8_TWO_BUFFER_BY_SPECIAL_PROFILE,
    H8_FULL_MASK_SOLVER_LAUNCHED,
    REPEATED_PORT_SPECIAL_PROFILE_COMPOSITIONS,
    SPECIAL_PROFILES,
    TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS,
    capacity_sidecar_report,
)
from u3_j1m6 import (
    make_shard as make_six_core_shard,
    problem_from_root as six_core_problem_from_root,
    transversal_count,
    traverse_six_port_cores,
)
from u3_j1m7 import (
    J1M7SolveResult,
    make_shard as make_j1m7_shard,
    problem_from_root as j1m7_problem_from_root,
    solve_shard as solve_j1m7_shard,
)
from u3_j1m7_buffers import (
    EXPECTED_ALL_ROOT_CATALOG_SHA256,
    EXPECTED_LITERAL_DICTIONARY_SHA256,
    EXPECTED_NONLINEAR_INCIDENCES,
    EXPECTED_ONE_PORT_INCIDENCES,
    EXPECTED_ONE_PROFILE_TOTALS,
    EXPECTED_ZERO_INCIDENCES,
    EXPECTED_ZERO_PROFILE_TOTALS,
    EXPECTED_ZERO_WIDTH_RANGE,
    literal_buffer_dictionary_report,
)
from u3_margin_core import widened_margin_domains
from u3_plan10_atlas import ATLAS_LEVELS, build_atlas, teacher_report
from u3_plan10_campaign import (
    FROZEN_CAMPAIGN_CAPS,
    FROZEN_CONFIGURATION_SHA256,
    campaign_report as literal_campaign_report,
    documented_orbit_campaign_report,
    run_campaign_range,
)
from u3_plan9 import DOCUMENTED_CAMPAIGN as PLAN9_DOCUMENTED_CAMPAIGN
from u3_plan9 import check_report as plan9_check_report
from u3_plan9 import current_manifest as live_plan9_manifest
from u3_plan9 import status_report as plan9_status_report


PLAN10_FAMILY = "J.1m_7"
PLAN10_RESIDUAL_THRESHOLD = 12
PLAN10_ELIGIBLE_RESIDUAL_WEIGHTS = (8, 10, 12)
PLAN10_ROOT_COUNT = 7_633
APOLY_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly"
)

# Frozen by the Phase-0 replay.  Status/report use this binding so that a
# status query does not rebuild the full inherited dictionary.  ``check`` and
# ``phase0`` compare it to the live Plan-9 manifest.
INHERITED_PLAN9_MANIFEST_ID = (
    "b0eeac0c02905945f3f388eb24bf07e8ca2616e65210f4d16ec4b804585d3b5d"
)
INHERITED_PLAN9_CAMPAIGN_SHA256 = PLAN9_DOCUMENTED_CAMPAIGN[
    "campaign_shard_manifest_sha256"
]
PLAN10_SIX_CORE_ORDERING_SHA256 = stable_digest({
    "schema": "plan10_six_core_ordering_v1",
    "root_order": ROOT_ORDER,
    "six_core_order": SIX_CORE_ORDER,
    "interval": "half_open_concrete_six_core_ordinal",
})


class Plan10CoordinatorError(ValueError):
    """A Plan-10 inherited input, command range, or phase result changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan10CoordinatorError(message)


def _root_interval(start: int, stop: int) -> range:
    _require(
        type(start) is int
        and type(stop) is int
        and 0 <= start < stop <= PLAN10_ROOT_COUNT,
        "Plan-10 raw-root interval is malformed",
    )
    return range(start, stop)


def current_manifest() -> Plan10Manifest:
    """Return the cheap frozen Plan-10 manifest.

    Live inherited replay belongs to ``phase0``/``check``; constructing this
    record alone does not pretend to have rerun either all-root producer.
    """

    return Plan10Manifest(
        INHERITED_PLAN9_MANIFEST_ID,
        INHERITED_PLAN9_CAMPAIGN_SHA256,
        EXPECTED_ALL_ROOT_CATALOG_SHA256,
        PLAN10_SIX_CORE_ORDERING_SHA256,
        FROZEN_CONFIGURATION_SHA256,
    )


def inherited_configuration_sha256() -> str:
    """Bind the implemented family and the frozen inherited theorem."""

    return stable_digest({
        "schema": "plan10_inherited_configuration_v2",
        "plan9_manifest_id": INHERITED_PLAN9_MANIFEST_ID,
        "plan9_campaign_sha256": INHERITED_PLAN9_CAMPAIGN_SHA256,
        "plan10_manifest_id": current_manifest().manifest_id,
        "family": PLAN10_FAMILY,
        "residual_threshold": PLAN10_RESIDUAL_THRESHOLD,
        "eligible_residual_weights": list(PLAN10_ELIGIBLE_RESIDUAL_WEIGHTS),
        "active_h": 7,
        "higher_h_full_mask_started": False,
        "junctions": False,
        "leaking_anchor": False,
    })


def manifest_report() -> dict[str, object]:
    """Emit the frozen manifest without running a producer."""

    manifest = current_manifest()
    return {
        "kind": "plan10_manifest_report",
        "status": "frozen",
        "manifest": manifest.to_data(),
        "inherited_configuration_sha256": inherited_configuration_sha256(),
        "campaign_caps": FROZEN_CAMPAIGN_CAPS.to_data(),
        "campaign_configuration_sha256": FROZEN_CONFIGURATION_SHA256,
        "live_inherited_replay_performed": False,
    }


def phase0_report() -> dict[str, object]:
    """Replay Plan 9 and verify the boundary inherited by Plan 10."""

    check = plan9_check_report()
    status = plan9_status_report()
    inherited = live_plan9_manifest()
    root = check["integration_root"]
    _require(
        inherited.manifest_id == INHERITED_PLAN9_MANIFEST_ID
        and status["manifest_id"] == INHERITED_PLAN9_MANIFEST_ID
        and status["status"] == "complete"
        and status["result"] == "fixed_anchor_J1m6_family_exactly_empty"
        and status["root_count"] == PLAN10_ROOT_COUNT
        and status["support_word_count"] == 0
        and status["active_h"] == 6
        and status["higher_h_started"] is False
        and status["campaign_shard_manifest_sha256"]
        == INHERITED_PLAN9_CAMPAIGN_SHA256,
        "Plan-9 terminal result changed before Plan-10 activation",
    )
    _require(
        root["ordinal"] == 300
        and root["concrete_nonlinear_cores"] == 31_474_080
        and root["support_word_count"] == 0,
        "Plan-9 integration-root control changed",
    )
    return {
        "kind": "plan10_phase0_replay",
        "status": "complete",
        "plan10_manifest": current_manifest().to_data(),
        "plan9_manifest": inherited.to_data(),
        "inherited_configuration_sha256": inherited_configuration_sha256(),
        "plan9_terminal": {
            "result": status["result"],
            "root_count": status["root_count"],
            "total_concrete_nonlinear_cores": status[
                "total_concrete_nonlinear_cores"
            ],
            "support_word_count": status["support_word_count"],
            "campaign_shard_manifest_sha256": status[
                "campaign_shard_manifest_sha256"
            ],
        },
        "root300": root,
        "apoly": {
            "command": APOLY_COMMAND,
            "mode": "read_only_optional_independent_checker",
            "neighbour_repository_writes_allowed": False,
        },
        "active_family": PLAN10_FAMILY,
        "active_h": 7,
        "h8_full_mask_started": False,
    }


def _frozen_buffer_summary() -> dict[str, object]:
    """Return only values frozen by the completed two-route producer pass."""

    return {
        "status": "complete_frozen_two_route_replay",
        "root_count": PLAN10_ROOT_COUNT,
        "root_goal_count": 99_229,
        "zero_incidences": EXPECTED_ZERO_INCIDENCES,
        "one_port_incidences": EXPECTED_ONE_PORT_INCIDENCES,
        "nonlinear_incidences": EXPECTED_NONLINEAR_INCIDENCES,
        "zero_width_range": list(EXPECTED_ZERO_WIDTH_RANGE),
        "zero_profile_totals": dict(EXPECTED_ZERO_PROFILE_TOTALS),
        "one_profile_totals": dict(EXPECTED_ONE_PROFILE_TOTALS),
        "literal_dictionary_sha256": EXPECTED_LITERAL_DICTIONARY_SHA256,
        "literal_catalog_sha256": EXPECTED_ALL_ROOT_CATALOG_SHA256,
        "independent_equal": True,
    }


def buffers_report() -> dict[str, object]:
    """Replay the small literal dictionary and expose the frozen all-root pass."""

    dictionary = literal_buffer_dictionary_report()
    _require(
        dictionary["literal_dictionary_sha256"]
        == EXPECTED_LITERAL_DICTIONARY_SHA256
        and dictionary["independent_equal"] is True,
        "literal seed-boundary-zero dictionary changed",
    )
    return {
        "kind": "plan10_buffer_compiler_report",
        "manifest_id": current_manifest().manifest_id,
        "literal_dictionary_replayed_this_call": True,
        "all_root_two_route_replayed_this_call": False,
        "literal_dictionary": dictionary,
        "all_root": _frozen_buffer_summary(),
    }


def near_core_report(start: int = 0, stop: int = 1) -> dict[str, object]:
    """Run the threshold-12 six-core traversal for selected raw roots."""

    rows = []
    totals: Counter[str] = Counter()
    for ordinal in _root_interval(start, stop):
        root = anchored_roots()[ordinal]
        core_problem = six_core_problem_from_root(root)
        total = transversal_count(core_problem)
        result = traverse_six_port_cores(
            core_problem,
            make_six_core_shard(core_problem),
            residual_threshold=PLAN10_RESIDUAL_THRESHOLD,
            accepted_weights=PLAN10_ELIGIBLE_RESIDUAL_WEIGHTS,
            max_cores=FROZEN_CAMPAIGN_CAPS.maximum_core_commits,
            max_transitions=FROZEN_CAMPAIGN_CAPS.maximum_core_transitions,
            max_emitted=FROZEN_CAMPAIGN_CAPS.maximum_near_cores,
            max_seconds=FROZEN_CAMPAIGN_CAPS.maximum_seconds,
        )
        histogram = dict(result.visited_residual_weight_histogram)
        row = {
            "root_ordinal": ordinal,
            "root_sha256": root.root_sha256,
            "six_core_problem_sha256": core_problem.problem_sha256,
            "total_core_count": total,
            "end_core_ordinal": result.end,
            "completed": result.completed,
            "frontier_reason": result.stop_reason,
            "visited_leaf_count": result.visited_leaf_count,
            "permanent_pruned_core_count": (
                result.permanent_pruned_core_count
            ),
            "near_core_count": result.emitted_core_count,
            "residual_weight_8_count": histogram.get(8, 0),
            "residual_weight_10_count": histogram.get(10, 0),
            "residual_weight_12_count": histogram.get(12, 0),
            "visited_residual_weight_histogram": dict(sorted(histogram.items())),
            "transitions": result.transitions,
            "retained_core_count": len(result.emitted_cores),
            "segment_sha256": result.segment_sha256,
            "first_near_core_sha256": (
                None if not result.emitted_cores
                else result.emitted_cores[0].core_sha256
            ),
        }
        rows.append(row)
        for field in (
            "total_core_count", "visited_leaf_count",
            "permanent_pruned_core_count", "near_core_count",
            "residual_weight_8_count", "residual_weight_10_count",
            "residual_weight_12_count", "transitions",
        ):
            totals[field] += int(row[field])
    return {
        "kind": "plan10_threshold12_near_core_report",
        "manifest_id": current_manifest().manifest_id,
        "root_interval": [start, stop],
        "completed_root_count": sum(row["completed"] for row in rows),
        "frontier_root_ordinals": [
            row["root_ordinal"] for row in rows if not row["completed"]
        ],
        "aggregates": dict(totals),
        "rows": rows,
        "join_or_flexible_solver_started": False,
    }


def pilot_report(
    start: int = 0, stop: int = 1, *, workers: int = 1,
) -> dict[str, object]:
    """Run an explicit selected-root support pilot under frozen caps."""

    _root_interval(start, stop)
    run = run_campaign_range(
        start, stop, workers=workers, caps=FROZEN_CAMPAIGN_CAPS
    )
    report = literal_campaign_report(run)
    _require(report["root_interval"] == [start, stop],
             "campaign pilot returned another raw-root interval")
    return {
        **report,
        "kind": "plan10_j1m7_pilot",
        "manifest_id": current_manifest().manifest_id,
        "all_root_claimed": start == 0 and stop == PLAN10_ROOT_COUNT
        and run.complete,
    }


def campaign_summary_report() -> dict[str, object]:
    """Return the measured exact orbit campaign without rerunning it."""

    measured = documented_orbit_campaign_report()
    counts = measured["expanded_mathematical_counts"]
    _require(type(counts) is dict
             and measured["status"] == "complete"
             and measured["exact_all_root_miss"] is True
             and counts["support_word_count"] == 0,
             "documented Plan-10 campaign changed")
    return {
        "kind": "plan10_j1m7_campaign_summary",
        "status": "complete_exact_orbit_campaign",
        "manifest_id": current_manifest().manifest_id,
        "required_raw_root_interval": [0, PLAN10_ROOT_COUNT],
        "runner_ready": True,
        "frozen_caps": FROZEN_CAMPAIGN_CAPS.to_data(),
        "configuration_sha256": FROZEN_CONFIGURATION_SHA256,
        "completed_root_count": measured["covered_raw_root_count"],
        "completed_representative_count": measured["representative_count"],
        "frontier_root_ordinals": [],
        "frontier_representatives": measured["frontier_representatives"],
        "support_word_count": counts["support_word_count"],
        "exact_j1m7_miss": measured["exact_all_root_miss"],
        "expanded_mathematical_counts": counts,
        "representative_execution_counts": measured[
            "representative_execution_counts"
        ],
        "raw_roots_with_near_cores": measured["raw_roots_with_near_cores"],
        "raw_roots_without_near_cores": measured[
            "raw_roots_without_near_cores"
        ],
        "maximum_near_core_root": measured["maximum_near_core_root"],
        "rows_sha256": measured["rows_sha256"],
        "campaign_id": measured["campaign_id"],
        "deep_coverage_sha256": measured["deep_coverage_sha256"],
        "transport_sha256": measured["transport_sha256"],
        "deep_root_local_arrow_replay": True,
        "caps_are_mathematical_misses": False,
        "final_campaign_constants_guessed": False,
        "representative_pair_oracle": measured[
            "representative_pair_oracle"
        ],
        "near_core_port_spectrum_identity": measured[
            "near_core_port_spectrum_identity"
        ],
    }


def coefficient_report(
    campaign_summary: dict[str, object] | None = None,
) -> dict[str, object]:
    """Replay the 7+6 control while keeping real attempts campaign-gated."""

    root = anchored_roots()[0]
    domains = widened_margin_domains()
    goals = root.unmatched_goals
    nonlinear = tuple(sorted(
        next(choice.column for choice in domains[goal].nonlinear_choices
             if choice.profile == "222")
        for goal in goals[:7]
    ))
    flexible = tuple(sorted(
        next(choice.column for choice in domains[goal].flexible_choices
             if choice.profile != "111")
        for goal in goals[7:]
    ))
    problem = verify_coefficient_problem(compile_coefficient_problem(
        root.seed_indices, nonlinear, flexible, require_support=False,
    ))
    routes = run_plan10_coefficient_routes(
        problem,
        maximum_rational_assignments=1,
        allow_unsupported_control=True,
    )
    control_witness_sha256 = stable_digest({
        "schema": "plan10_unsupported_7_plus_6_control_v1",
        "root_sha256": root.root_sha256,
        "word": list(problem.word),
    })
    attempt = plan10_attempt_data(
        problem,
        routes,
        manifest_id=current_manifest().manifest_id,
        support_witness_sha256=control_witness_sha256,
        root_sha256=root.root_sha256,
        allow_unsupported_control=True,
    )
    _require(
        problem.completion_partition == (7, 6)
        and problem.ratio_count == 21
        and tuple(result.route for result in routes) == ("affine_separator",)
        and routes[0].outcome == "negative"
        and attempt["unsupported_control"] is True
        and attempt["general_rational_unsat_claimed"] is False,
        "Plan-10 7+6 coefficient controls changed",
    )
    campaign = (campaign_summary_report() if campaign_summary is None
                else campaign_summary)
    _require(type(campaign) is dict
             and "exact_j1m7_miss" in campaign
             and "support_word_count" in campaign,
             "coefficient report received a malformed campaign summary")
    if campaign["exact_j1m7_miss"] is True:
        _require(campaign["support_word_count"] == 0,
                 "terminal empty campaign has a nonzero support count")
        real_count: int | None = 0
        real_status = "zero_after_terminal_empty_support_campaign"
    elif (type(campaign["support_word_count"]) is int
          and campaign["support_word_count"] > 0):
        real_count = None
        real_status = "support_words_require_literal_7_plus_6_ingestion"
    else:
        real_count = None
        real_status = "pending_terminal_support_campaign"
    return {
        "kind": "plan10_coefficient_report",
        "manifest_id": current_manifest().manifest_id,
        "completion_partition": list(problem.completion_partition),
        "ratio_count": problem.ratio_count,
        "support_verified_control": problem.support_verified,
        "ordered_control_routes": attempt["routes"],
        "control_attempt": attempt,
        "real_coefficient_attempt_count": real_count,
        "real_attempt_status": real_status,
        "finite_miss_implies_general_rational_empty": False,
    }


def _solve_j1m7_range(start: int, stop: int) -> tuple[J1M7SolveResult, ...]:
    results = []
    for ordinal in _root_interval(start, stop):
        problem = j1m7_problem_from_root(ordinal)
        results.append(solve_j1m7_shard(
            problem,
            make_j1m7_shard(problem),
            join_method="indexed",
            **FROZEN_CAMPAIGN_CAPS.solver_kwargs(),
        ))
    return tuple(results)


def atlas_report(start: int = 0, stop: int = 1) -> dict[str, object]:
    """Build the literal atlas for an explicitly selected root interval."""

    results = _solve_j1m7_range(start, stop)
    atlas = build_atlas(results)
    return {
        "kind": "plan10_atlas_report",
        "manifest_id": current_manifest().manifest_id,
        "root_interval": [start, stop],
        "completed_root_count": sum(result.completed for result in results),
        "frontier_root_ordinals": [
            result.root_ordinal for result in results if not result.completed
        ],
        "atlas": atlas,
    }


def h8_inventory_report() -> dict[str, object]:
    """Expose the frozen separated projection without replaying its producer."""

    _require(H8_FULL_MASK_SOLVER_LAUNCHED is False,
             "Plan 10 must not launch an h=8 full-mask solver")
    controls = {
        str(ordinal): {
            "two_buffer_by_nu222": list(values[0]),
            "repeated_port_by_port_and_nu222": [
                list(row) for row in values[1]
            ],
        }
        for ordinal, values in EXPECTED_H8_CONTROL_ROWS.items()
    }
    aggregates = {
        key: list(values) for key, values in EXPECTED_H8_AGGREGATES.items()
    }
    return {
        "kind": "plan10_frozen_separated_h8_inventory",
        "status": "complete_frozen_projected_inventory",
        "root_count": PLAN10_ROOT_COUNT,
        **aggregates,
        "repeated_port_by_boundary_ordinal_and_nu222": [
            list(row) for row in EXPECTED_H8_REPEATED_BY_BOUNDARY_ORDINAL
        ],
        "special_profiles": list(SPECIAL_PROFILES),
        "two_buffer_zero_profile_compositions": [
            list(row) for row in TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS
        ],
        "two_buffer_by_zero_profile_multiset": list(
            EXPECTED_H8_TWO_BUFFER_BY_SPECIAL_PROFILE
        ),
        "repeated_port_triple_profile_compositions": [
            list(row)
            for row in REPEATED_PORT_SPECIAL_PROFILE_COMPOSITIONS
        ],
        "repeated_port_by_boundary_ordinal_and_triple_profile_multiset": [
            list(row)
            for row in EXPECTED_H8_REPEATED_BY_BOUNDARY_AND_SPECIAL_PROFILE
        ],
        "mode_population": {
            "two_buffer": sum(EXPECTED_H8_AGGREGATES[
                "two_buffer_by_nu222"
            ]),
            "repeated_port": sum(EXPECTED_H8_AGGREGATES[
                "repeated_port_by_nu222"
            ]),
        },
        "control_rows": controls,
        "root_rows_sha256": EXPECTED_H8_INVENTORY_SHA256,
        "special_profile_rows_sha256": EXPECTED_H8_SPECIAL_PROFILE_SHA256,
        "capacity_sidecar": capacity_sidecar_report(),
        "producer_replay_performed_this_call": False,
        "h8_full_mask_solver_launched": False,
        "full_mask_words_constructed": 0,
    }


def check_report() -> dict[str, object]:
    """Run bounded integration controls, never an extended producer pass."""

    phase0 = phase0_report()
    manifest = current_manifest()
    _require(Plan10Manifest.from_data(manifest.to_data()) == manifest,
             "Plan-10 manifest failed its strict codec")
    dictionary = literal_buffer_dictionary_report()
    problem = j1m7_problem_from_root(300)
    root300 = solve_j1m7_shard(problem, make_j1m7_shard(problem))
    _require(
        dictionary["literal_dictionary_sha256"]
        == EXPECTED_LITERAL_DICTIONARY_SHA256
        and root300.completed
        and root300.near_core_count == 0
        and root300.overlap_pair_count == 0
        and root300.support_word_count == 0,
        "Plan-10 compiler or root-300 integration control changed",
    )
    coefficients = coefficient_report()
    return {
        "kind": "plan10_check",
        "status": "passed",
        "manifest": manifest.to_data(),
        "phase0": phase0,
        "buffer_dictionary_sha256": dictionary[
            "literal_dictionary_sha256"
        ],
        "root300": {
            "total_core_count": root300.total_core_count,
            "completed": root300.completed,
            "near_core_count": root300.near_core_count,
            "support_word_count": root300.support_word_count,
            "segment_sha256": root300.segment_sha256,
        },
        "coefficient_partition": coefficients["completion_partition"],
        "h8_inventory_sha256": EXPECTED_H8_INVENTORY_SHA256,
        "extended_buffer_replay_performed": False,
        "all_root_spectrum_bridge_replay_performed": False,
        "all_root_campaign_performed": False,
        "h8_producer_replay_performed": False,
        "h8_full_mask_started": False,
    }


def status_report() -> dict[str, object]:
    """Report implemented state without running any compiler or solver."""

    campaign = campaign_summary_report()
    return {
        "kind": "plan10_status",
        "status": "complete",
        "result": "fixed_anchor_J1m7_family_exactly_empty",
        "manifest_id": current_manifest().manifest_id,
        "active_family": PLAN10_FAMILY,
        "active_h": 7,
        "residual_threshold": PLAN10_RESIDUAL_THRESHOLD,
        "eligible_residual_weights": list(PLAN10_ELIGIBLE_RESIDUAL_WEIGHTS),
        "phase0": "complete",
        "buffer_compiler": "complete_frozen_two_route_replay",
        "near_core_engine": "complete_threshold12_all_root",
        "support_campaign_started": True,
        "support_campaign_complete": True,
        "completed_root_count": campaign["completed_root_count"],
        "frontier_root_ordinals": campaign["frontier_root_ordinals"],
        "near_core_count": campaign["expanded_mathematical_counts"][
            "near_core_count"
        ],
        "support_word_count": campaign["support_word_count"],
        "exact_j1m7_status": "exactly_empty_at_buffer_alignment_gate",
        "coefficient_router": "implemented_7_plus_6_zero_real_attempts",
        "atlas": "complete_first_empty_gate_buffer_aligned",
        "h8_projection_preview_started": True,
        "h8_projection_preview": "complete_frozen_separated_inventory",
        "h8_full_mask_started": False,
        "steering_decision": "prefer_two_buffer_h8",
        "next_action": (
            "scope_the_two_seed_boundary_zero_buffer_h8_full_mask_lane"
        ),
        "inherited_configuration_sha256": inherited_configuration_sha256(),
    }


def steering_report() -> dict[str, object]:
    """Bind the completed campaign and emit exactly one next-scope decision."""

    campaign = campaign_summary_report()
    coefficients = coefficient_report(campaign)
    h8 = h8_inventory_report()
    _require(
        campaign["exact_j1m7_miss"] is True
        and campaign["expanded_mathematical_counts"]["near_core_count"]
        == 1_576_056
        and campaign["expanded_mathematical_counts"]["overlap_pair_count"]
        == 0
        and coefficients["real_coefficient_attempt_count"] == 0
        and h8["mode_population"]["two_buffer"]
        > h8["mode_population"]["repeated_port"],
        "Plan-10 terminal steering premises changed",
    )
    payload = {
        "kind": "plan10_report",
        "status": "complete",
        "manifest": current_manifest().to_data(),
        "phase0": {
            "status": "complete",
            "inherited_plan9_result": (
                "fixed_anchor_J1m6_family_exactly_empty"
            ),
            "campaign_sha256": INHERITED_PLAN9_CAMPAIGN_SHA256,
        },
        "buffers": _frozen_buffer_summary(),
        "near_core_engine": {
            "status": "complete_all_roots",
            "residual_threshold": PLAN10_RESIDUAL_THRESHOLD,
            "eligible_weights": list(PLAN10_ELIGIBLE_RESIDUAL_WEIGHTS),
            "all_root_result_claimed": True,
        },
        "campaign": campaign,
        "coefficients": coefficients,
        "atlas": {
            "levels": list(ATLAS_LEVELS),
            "status": "complete_global_gate_summary_with_literal_controls",
            "level_counts": {
                "six_core_low_band": 1_576_056,
                "buffer_aligned": 0,
                "flex_capacity": 0,
                "support": 0,
                "algorithmic": 0,
            },
            "first_nonempty_level": "six_core_low_band",
            "first_empty_level_after_nonempty": "buffer_aligned",
            "teacher": "verified_nonblocking_control_available",
        },
        "h8_preview": h8,
        "steering": {
            "decision": "prefer_two_buffer_h8",
            "reason": (
                "All 1,576,056 threshold-12 precursors are real but none "
                "aligns with one seed-boundary-zero buffer. The projected "
                "two-buffer h=8 mode is the direct missing mechanism, and "
                "its nonempty profile-refined projection supplies a bounded "
                "next full-mask solver. Its projected population is about "
                "24,310 times larger than the separately counted repeated-"
                "port mode; that ratio is only a backend-cost warning, not "
                "selection evidence or an existence prior."
            ),
        },
        "h8_full_mask_started": False,
    }
    payload["steering_sha256"] = stable_digest(payload)
    return payload


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        nargs="?",
        default="status",
        choices=(
            "phase0", "check", "manifest", "buffers", "near-cores",
            "pilot", "campaign-summary", "coefficients", "atlas",
            "h8-inventory", "report", "status",
        ),
    )
    parser.add_argument(
        "--start", type=int, default=0,
        help="first raw root for near-cores, pilot, or atlas",
    )
    parser.add_argument(
        "--stop", type=int, default=1,
        help="exclusive raw-root bound for near-cores, pilot, or atlas",
    )
    parser.add_argument(
        "--workers", type=int, default=1,
        help="explicit fork workers for the selected-root pilot",
    )
    return parser


def main() -> None:
    args = _parser().parse_args()
    commands: dict[str, Callable[[], dict[str, object]]] = {
        "phase0": phase0_report,
        "check": check_report,
        "manifest": manifest_report,
        "buffers": buffers_report,
        "near-cores": lambda: near_core_report(args.start, args.stop),
        "pilot": lambda: pilot_report(
            args.start, args.stop, workers=args.workers
        ),
        "campaign-summary": campaign_summary_report,
        "coefficients": coefficient_report,
        "atlas": lambda: atlas_report(args.start, args.stop),
        "h8-inventory": h8_inventory_report,
        "report": steering_report,
        "status": status_report,
    }
    print(json.dumps(
        commands[args.command](), sort_keys=True, indent=2, ensure_ascii=True
    ))


if __name__ == "__main__":
    main()


__all__ = [
    "APOLY_COMMAND",
    "INHERITED_PLAN9_CAMPAIGN_SHA256",
    "INHERITED_PLAN9_MANIFEST_ID",
    "PLAN10_ELIGIBLE_RESIDUAL_WEIGHTS",
    "PLAN10_FAMILY",
    "PLAN10_RESIDUAL_THRESHOLD",
    "PLAN10_ROOT_COUNT",
    "PLAN10_SIX_CORE_ORDERING_SHA256",
    "Plan10CoordinatorError",
    "atlas_report",
    "buffers_report",
    "campaign_summary_report",
    "check_report",
    "coefficient_report",
    "current_manifest",
    "h8_inventory_report",
    "inherited_configuration_sha256",
    "main",
    "manifest_report",
    "near_core_report",
    "phase0_report",
    "pilot_report",
    "status_report",
    "steering_report",
]
