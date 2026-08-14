#!/usr/bin/env python3
"""Producer-free coordinator and steering tests for Plan 18."""

from __future__ import annotations

from copy import deepcopy
import unittest
from unittest.mock import patch

from u3_branch import stable_digest
from u3_plan18 import (
    APOLY_REPORT_COMMAND, MAX_ABSORPTION_QUERIES,
    MAX_CROSS_EXCHANGE_DEPTH,
    MAX_RELATION_PLACEMENT_ATTEMPTS,
    MAX_RETAINED_EXACT_STATES,
    MAX_TRANSIENT_WEIGHT,
    Plan18CoordinatorError, _outer_status, _validate_layer_contracts,
    check_report,
    _decision,
    manifest_report, steering_report,
    status_report,
)


def _terminal_layer() -> dict[str, object]:
    return {
        "fixture_sha256": "f" * 64,
        "premise": {
            "application_state_count": 2_526,
            "application_route_count": 2_526,
            "mathematical_terminal_count": 138,
            "relation_move_count": 624,
            "directed_relation_count": 516,
            "unoriented_relation_count": 258,
            "coupled_application_count": 24,
            "maximum_terminal_cost": 4,
            "maximum_positive_relation_delta": 4,
            "maximum_source_depth": 3,
        },
        "literal_fixture_authenticated": True,
        "literal_mathematics_replayed": True,
        "digest_only_verification_used": False,
        "inherited_g15_authority_promoted": False,
    }


def _search_layer() -> dict[str, object]:
    return {
        "raw_core_count": 10_530,
        "representative_core_count": 1_757,
        "raw_lane_histogram": {
            "observed_orbit_triple": 396,
            "mixed_high_low_low": 10_134,
        },
        "independent_complete": True,
        "independent_route_context_count": 12_734,
        "independent_route_context_complete": True,
        "rooted_route_context_attempt_count": 12_734,
        "rooted_route_context_applied_count": 12_734,
        "rooted_route_context_rejection_histogram": {},
        "rooted_route_context_lane_histogram": {
            "mixed_high_low_low": 12_734,
        },
        "rooted_route_context_ordering_sha256": "4" * 64,
        "rooted_route_context_state_sha256": "5" * 64,
        "independent_state_count": 12_734,
        "stage_histogram": {
            "independent_state": 12_734,
            "one_exchange_applied": 20_000,
        },
        "semantic_context_blocked_count": 41_577,
        "mathematical_independent_complete": True,
        "independent_proposal_count": 44_113,
        "abstract_mathematical_replay_count": 44_113,
        "abstract_endpoint_count": 43_929,
        "abstract_endpoint_rejection_histogram": {
            "live exact term is repeated": 184,
        },
        "abstract_weight_histogram": {
            23: 1_757, 24: 1_893, 25: 3_367, 26: 8_336,
            27: 2_580, 28: 4_200, 29: 6_372, 30: 5_640,
            31: 5_528, 32: 4_256,
        },
        "abstract_score_histogram": {
            "10,0": 12_949, "18,0": 30_980,
        },
        "abstract_v_histogram": {10: 12_949, 18: 30_980},
        "abstract_one_exchange_complete": True,
        "abstract_one_exchange_candidate_count": 806_411,
        "abstract_one_exchange_cartesian_count": 22_667_364,
        "abstract_one_exchange_all_source_absent_count": 21_860_953,
        "abstract_one_exchange_full_source_count": 251_194,
        "abstract_one_exchange_partial_source_count": 555_217,
        "abstract_cross_exchange_count": 368,
        "abstract_cross_exchange_score_histogram": {"18,0,18": 368},
        "abstract_cross_exchange_weight_histogram": {
            28: 48, 29: 48, 30: 80, 31: 192,
        },
        "abstract_cross_exchange_lane_histogram": {
            "observed_orbit_triple": 368,
        },
        "abstract_cross_exchange_cancellation_count": 0,
        "abstract_one_exchange_sha256": "8" * 64,
        "raw_replay_complete": True,
        "raw_replay_count": 259_210,
        "raw_replay_proposal_count": 259_210,
        "raw_replay_sha256": "a" * 64,
        "raw_replay_ordering_sha256": "9" * 64,
        "raw_replay_disposition_histogram": {"accepted": 259_210},
        "placement_attempt_count": 111_382,
        "rooted_depth_one_complete": True,
        "rooted_depth_two_status": "empty_cross_ancestry_frontier",
        "rooted_depth_three_status": "empty_cross_ancestry_frontier",
        "rooted_depth_one_candidate_count": 111_382,
        "rooted_depth_one_cartesian_count": 6_570_744,
        "rooted_depth_one_all_source_absent_count": 6_459_362,
        "rooted_depth_one_full_source_count": 37_254,
        "rooted_depth_one_partial_source_count": 74_128,
        "rooted_depth_one_ordering_sha256": "6" * 64,
        "rooted_cross_applied_count": 0,
        "rooted_cross_source_count": 0,
        "exact_state_count": 31_734,
        "rejection_histogram": {
            "required_exact_source_absent": 74_128,
            "duplicate_continuation_key": 1_000,
            "positive_expansion_frontier": 17_254,
        },
        "coupled_teacher_count": 24,
        "coupled_triggered": False,
        "coupled_disposition": (
            "not_triggered_no_fully_rooted_teacher_context"
        ),
        "coupled_trigger_port_count": 0,
        "coupled_eligible_teacher_count": 0,
        "coupled_context_blocked_teacher_count": 24,
        "coupled_rooted_route_availability_histogram": {
            "0,0": 16, "0,31": 4, "31,0": 2,
            "0,18": 1, "18,0": 1,
        },
        "coupled_context_sha256": (
            "6163d898e7a1931f135d4b968e3dcb8cf92c53f578b07781def19aaa587a72b4"
        ),
        "lossy_pareto_pruning_used": False,
        "global_rank23_absence_claimed": False,
        "coefficient_request_count": 0,
        "nonlinear_handoff_count": 0,
        "support_feasible_fixed_locus_obstructed_count": 0,
        "positive_overhead_fixed_locus_feasible_count": 0,
        "mathematical_context_blocked_count": 368,
        "stable_fixed_locus_defect_port": None,
        "cursor": None,
        "declared_shell_complete": True,
        "campaign_sha256": "b" * 64,
    }


def _coefficient_layer() -> dict[str, object]:
    return {
        "status": "complete",
        "ordered_request_ids": [],
        "queries_visited_this_run": 0,
        "total_queries_visited": 0,
        "input_drift_count": 0,
        "rank_le_23_count": 0,
        "verified_rank_le_23_count": 0,
        "cursor": None,
        "coefficient_cursor": None,
        "global_rank_claimed": False,
        "campaign_sha256": "c" * 64,
    }


def _complete_report() -> dict[str, object]:
    reconciliation = {
        "status": "exact_literal_match",
        "independent_live_provenance_reconciled": True,
        "route_ledgers_independently_derived": True,
    }
    reconciliation["reconciliation_sha256"] = stable_digest(reconciliation)
    witnesses = {
        "discoveries": [], "coefficient_requests": [],
        "nonlinear_handoffs": [], "coefficient_dispositions": [],
    }
    witnesses["witness_sha256"] = stable_digest(witnesses)
    report = {
        "kind": "plan18_exact_exchange_campaign",
        "status": "complete_declared_exchange_shell",
        "manifest_sha256": manifest_report()["manifest_sha256"],
        "terminals": _terminal_layer(),
        "live_fixture_reconciliation": reconciliation,
        "search": _search_layer(),
        "coefficients": _coefficient_layer(),
        "scientific_witnesses": witnesses,
        "independent_acceptance": {
            "status": "passed",
            "neighbor_repository_writes": False,
            "environment_install_or_upgrade_performed": False,
            "environment_comparison": {"apoly_environment_unchanged": True},
            "baseline": {
                "terminals": {
                    "terminal_count": 138,
                    "directed_relation_count": 516,
                },
                "composition": {"open_core_count": 10_530},
            },
            "coefficient": {
                "request_count": 0,
                "disposition_count": 0,
                "nonlinear_handoff_count": 0,
            },
            "phase_a": {
                "status": "passed",
                "proposal_count": 44_113,
                "accepted_endpoint_count": 43_929,
                "support_feasible_count": 0,
                "fixed_locus_feasible_count": 0,
                "producer_summary_used_as_regeneration_input": False,
            },
            "rooted_route_contexts": {
                "status": "passed",
                "proposal_count": 12_734,
                "applied_count": 12_734,
                "rejection_histogram": {},
                "ordering_sha256": "4" * 64,
                "state_sha256": "5" * 64,
                "future_key_includes_local_depth": True,
                "producer_summary_used_as_regeneration_input": False,
            },
            "rooted_phase_b": {
                "status": "passed",
                "candidate_count": 111_382,
                "cartesian_count": 6_570_744,
                "all_source_absent_count": 6_459_362,
                "full_source_count": 37_254,
                "partial_source_count": 74_128,
                "cross_applied_count": 0,
                "cross_source_count": 0,
                "coupled_trigger_port_count": 0,
                "coupled_eligible_teacher_count": 0,
                "coupled_context_blocked_teacher_count": 24,
                "coupled_rooted_route_availability_histogram": {
                    "0,0": 16, "0,31": 4, "31,0": 2,
                    "0,18": 1, "18,0": 1,
                },
                "coupled_context_sha256": (
                    "6163d898e7a1931f135d4b968e3dcb8cf92c53f578b07781def19aaa587a72b4"
                ),
                "eligible_teacher_result_and_companion_ports_checked": True,
                "depth_two_frontier_empty": True,
                "depth_three_frontier_empty_by_predecessor": True,
                "producer_summary_used_as_regeneration_input": False,
            },
            "raw_replay": {
                "status": "passed",
                "proposal_count": 259_210,
                "ordering_sha256": "9" * 64,
                "replay_sha256": "a" * 64,
                "disposition_histogram": {"accepted": 259_210},
                "exact_h_root_transport": True,
                "producer_summary_used_as_regeneration_input": False,
            },
            "abstract_one_exchange": {
                "status": "passed",
                "candidate_count": 806_411,
                "cartesian_count": 22_667_364,
                "all_source_absent_count": 21_860_953,
                "full_source_count": 251_194,
                "cross_exchange_count": 368,
                "summary_sha256": "8" * 64,
                "producer_summary_used_as_regeneration_input": False,
            },
            "search_cursor": None,
            "report_sha256": "d" * 64,
        },
        "decision": "plan19_smallest_exact_context_lift",
        "decision_count": 1,
        "global_rank23_absence_claimed": False,
        "producer_started": True,
    }
    report["report_sha256"] = stable_digest(report)
    return report


def _rebind(report: dict[str, object]) -> dict[str, object]:
    report["report_sha256"] = stable_digest({
        key: value for key, value in report.items()
        if key != "report_sha256"
    })
    return report


def _positive_report() -> dict[str, object]:
    report = _complete_report()
    search = report["search"]
    coefficients = report["coefficients"]
    witnesses = report["scientific_witnesses"]
    acceptance = report["independent_acceptance"]
    assert all(isinstance(row, dict) for row in (
        search, coefficients, witnesses, acceptance,
    ))
    search["coefficient_request_count"] = 1
    coefficients.update({
        "ordered_request_ids": ["request"],
        "queries_visited_this_run": 1,
        "total_queries_visited": 1,
        "rank_le_23_count": 1,
        "verified_rank_le_23_count": 1,
    })
    witnesses.update({
        "discoveries": [{"discovery_id": "discovery"}],
        "coefficient_requests": [{
            "request_id": "request", "discovery_id": "discovery",
        }],
        "coefficient_dispositions": [{
            "request_id": "request", "discovery_id": "discovery",
            "status": "exact_rational_closure", "rank_le_23": True,
            "target_point": {"target_point_id": "target"},
        }],
    })
    witnesses["witness_sha256"] = stable_digest({
        key: value for key, value in witnesses.items()
        if key != "witness_sha256"
    })
    acceptance_coefficients = acceptance["coefficient"]
    assert isinstance(acceptance_coefficients, dict)
    acceptance_coefficients.update({
        "request_count": 1, "disposition_count": 1,
    })
    report["status"] = "verified_rank_le_23"
    report["decision"] = "plan19_validate_and_classify_exact_rank_le_23_hit"
    return _rebind(report)


class Plan18CoordinatorTests(unittest.TestCase):
    def test_manifest_is_producer_free_and_frozen(self) -> None:
        row = manifest_report()
        self.assertEqual(row["status"], "frozen_finite_contract")
        self.assertFalse(row["producer_started"])
        self.assertEqual(row["expected"]["mathematical_seed_terminals"], 138)
        self.assertEqual(row["expected"]["relation_move_count"], 624)
        self.assertEqual(row["expected"]["directed_exact_relations"], 516)
        self.assertEqual(row["expected"]["independent_mathematical_products"],
                         44_113)
        self.assertEqual(row["expected"]["abstract_cross_seed_exchanges"],
                         368)
        self.assertEqual(row["expected"]["rooted_route_contexts"], 12_734)
        self.assertEqual(row["expected"]["rooted_depth_one_candidates"],
                         111_382)
        self.assertEqual(row["expected"]["rooted_depth_one_cartesian"],
                         6_570_744)
        self.assertEqual(
            row["expected"]["abstract_one_exchange_cartesian"],
            22_667_364,
        )
        self.assertEqual(row["expected"]["maximum_positive_relation_delta"], 4)
        self.assertEqual(row["caps"]["cross_exchange_depth"],
                         MAX_CROSS_EXCHANGE_DEPTH)
        self.assertEqual(row["caps"]["transient_weight"],
                         MAX_TRANSIENT_WEIGHT)
        self.assertEqual(row["caps"]["relation_placement_attempts"],
                         MAX_RELATION_PLACEMENT_ATTEMPTS)
        self.assertEqual(row["caps"]["retained_exact_states"],
                         MAX_RETAINED_EXACT_STATES)
        self.assertEqual(row["caps"]["absorption_queries"],
                         MAX_ABSORPTION_QUERIES)
        self.assertFalse(row["ordering"]["lossy_pareto_pruning_allowed"])
        self.assertFalse(row["coefficient_gate"]
                         ["discovery_point_is_target_point"])
        self.assertTrue(row["apoly"]["report_runtime_required"])
        self.assertEqual(row["apoly"]["report_command"],
                         APOLY_REPORT_COMMAND)

    def test_status_does_not_start_producers(self) -> None:
        row = status_report()
        self.assertEqual(row["status"], "ready_frozen_contract")
        self.assertFalse(row["producer_started"])

    def test_report_fails_before_producers_outside_apoly(self) -> None:
        steering_report.cache_clear()
        with patch("plan18_apoly_check.sp", None), \
                patch("plan18_apoly_check.nx", None), \
                patch("u3_plan18_terminals.terminal_atlas_report") as terminal:
            with self.assertRaisesRegex(Plan18CoordinatorError,
                                        "requires.*apoly.*run:"):
                steering_report()
            terminal.assert_not_called()
        steering_report.cache_clear()

    def test_hit_outranks_cursor(self) -> None:
        self.assertEqual(_decision(
            {"cursor": {"next": "x"}},
            {"verified_rank_le_23_count": 1,
             "coefficient_cursor": {"next": "y"}},
        ), "plan19_validate_and_classify_exact_rank_le_23_hit")

    def test_relevant_cursor_suppresses_negative_steering(self) -> None:
        self.assertEqual(_decision(
            {"cursor": {"next": "x"},
             "stable_fixed_locus_defect_port": "p"},
            {"verified_rank_le_23_count": 0},
        ), "plan19_resume_exact_plan18_cursor")
        self.assertEqual(_decision(
            {"declared_shell_complete": True},
            {"verified_rank_le_23_count": 0,
             "coefficient_cursor": {"next": "q"}},
        ), "plan19_resume_exact_plan18_cursor")

    def test_cursor_free_priority_is_exact(self) -> None:
        self.assertEqual(_decision(
            {"support_feasible_fixed_locus_obstructed_count": 1},
            {"verified_rank_le_23_count": 0},
        ), "plan19_smallest_support_feasible_nonlinear_fiber")
        self.assertEqual(_decision(
            {"positive_overhead_fixed_locus_feasible_count": 1},
            {"verified_rank_le_23_count": 0},
        ), "plan19_smallest_exact_cancellation_port")
        self.assertEqual(_decision(
            {"stable_fixed_locus_defect_port": "p"},
            {"verified_rank_le_23_count": 0},
        ), "plan19_smallest_missing_fixed_locus_terminal_family")
        self.assertEqual(_decision(
            {"mathematical_context_blocked_count": 1},
            {"verified_rank_le_23_count": 0},
        ), "plan19_smallest_exact_context_lift")
        self.assertEqual(_decision(
            {"declared_shell_complete": True},
            {"verified_rank_le_23_count": 0},
        ), "plan19_widen_smallest_measured_exchange_shell")

    def test_untyped_incomplete_report_is_rejected(self) -> None:
        with self.assertRaises(Plan18CoordinatorError):
            _decision({}, {"verified_rank_le_23_count": 0})

    def test_complete_integration_contract_is_replayable(self) -> None:
        report = check_report(_complete_report())
        self.assertEqual(report["status"], "passed")
        self.assertTrue(report["frontier_or_complete_shell_verified"])

    def test_cursor_free_incomplete_shell_is_rejected(self) -> None:
        search = _search_layer()
        search["declared_shell_complete"] = False
        with self.assertRaisesRegex(Plan18CoordinatorError,
                                    "no exact inclusive cursor"):
            _outer_status(search, _coefficient_layer())

    def test_frontier_requires_independent_boundary_replay(self) -> None:
        report = _complete_report()
        search = report["search"]
        acceptance = report["independent_acceptance"]
        assert isinstance(search, dict) and isinstance(acceptance, dict)
        search.update({
            "cursor": {
                "convention": "inclusive_first_unvisited_zero_based",
                "stage": "exact_relation_placement",
                "next_index": 0,
                "processed_count": 0,
                "ordering_sha256": "1" * 64,
                "processed_prefix_sha256": "2" * 64,
                "next_proposal": {"proposal_id": "3" * 64},
            },
            "rooted_depth_one_complete": False,
            "placement_attempt_count": 0,
            "rooted_depth_two_status": "not_started",
            "rooted_depth_three_status": "not_started",
            "coupled_disposition": (
                "raw_complete_relation_placement_cursor_retained"
            ),
            "declared_shell_complete": False,
        })
        report["status"] = "unknown_frontier"
        report["decision"] = "plan19_resume_exact_plan18_cursor"
        acceptance["search_cursor"] = {
            "status": "passed",
            "stage": "exact_relation_placement",
            "processed_count": 0,
            "next_index": 0,
            "literal_prefix_regenerated_independently": True,
            "producer_ordering_or_next_row_supplied": False,
        }
        _rebind(report)
        check_report(report)
        acceptance["search_cursor"] = None
        _rebind(report)
        with self.assertRaisesRegex(Plan18CoordinatorError,
                                    "independent boundary replay"):
            check_report(report)

    def test_input_drift_cannot_be_steered_as_science(self) -> None:
        coefficients = _coefficient_layer()
        coefficients["input_drift_count"] = 1
        with self.assertRaisesRegex(Plan18CoordinatorError, "input drift"):
            _validate_layer_contracts(
                _terminal_layer(), _search_layer(), coefficients,
            )

    def test_missing_handoff_or_target_witness_is_rejected(self) -> None:
        report = _complete_report()
        search = report["search"]
        assert isinstance(search, dict)
        search["nonlinear_handoff_count"] = 1
        _rebind(report)
        with self.assertRaisesRegex(Plan18CoordinatorError,
                                    "witness populations"):
            check_report(report)
        report = _positive_report()
        check_report(report)
        witnesses = report["scientific_witnesses"]
        assert isinstance(witnesses, dict)
        dispositions = witnesses["coefficient_dispositions"]
        assert isinstance(dispositions, list)
        dispositions[0]["target_point"] = None
        witnesses["witness_sha256"] = stable_digest({
            key: value for key, value in witnesses.items()
            if key != "witness_sha256"
        })
        _rebind(report)
        with self.assertRaisesRegex(Plan18CoordinatorError,
                                    "lost witness linkage"):
            check_report(report)

    def test_false_complete_and_decision_count_are_rejected(self) -> None:
        report = _complete_report()
        report["status"] = "unknown_frontier"
        _rebind(report)
        with self.assertRaisesRegex(Plan18CoordinatorError,
                                    "outer campaign status"):
            check_report(report)
        report = _complete_report()
        report["decision_count"] = 2
        _rebind(report)
        with self.assertRaisesRegex(Plan18CoordinatorError,
                                    "exactly one"):
            check_report(report)

    def test_cross_layer_population_mutation_is_rejected(self) -> None:
        report = _complete_report()
        search = report["search"]
        assert isinstance(search, dict)
        lanes = search["raw_lane_histogram"]
        assert isinstance(lanes, dict)
        lanes["mixed_high_low_low"] -= 1
        _rebind(report)
        with self.assertRaisesRegex(Plan18CoordinatorError,
                                    "lane population"):
            check_report(report)
        report = _complete_report()
        search = report["search"]
        assert isinstance(search, dict)
        scores = search["abstract_score_histogram"]
        assert isinstance(scores, dict)
        scores["10,0"] -= 1
        _rebind(report)
        with self.assertRaisesRegex(Plan18CoordinatorError,
                                    "Phase-A census"):
            check_report(report)

        report = _complete_report()
        search = report["search"]
        assert isinstance(search, dict)
        search["rooted_route_context_lane_histogram"] = {
            "observed_orbit_triple": 12_734,
        }
        _rebind(report)
        with self.assertRaisesRegex(Plan18CoordinatorError,
                                    "rooted route reconstruction"):
            check_report(report)

        report = _complete_report()
        search = report["search"]
        assert isinstance(search, dict)
        search["coupled_eligible_teacher_count"] = 1
        _rebind(report)
        with self.assertRaisesRegex(Plan18CoordinatorError,
                                    "depth or coupled lane"):
            check_report(report)

        report = _complete_report()
        search = report["search"]
        assert isinstance(search, dict)
        search["raw_replay_sha256"] = search["raw_replay_ordering_sha256"]
        _rebind(report)
        with self.assertRaisesRegex(Plan18CoordinatorError, "conflated"):
            check_report(report)


if __name__ == "__main__":
    unittest.main()
