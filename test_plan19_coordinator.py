"""Producer-free manifest and steering contracts for Plan 19."""

from __future__ import annotations

from copy import deepcopy
from unittest.mock import patch
import unittest

from u3_branch import stable_digest
from u3_plan19 import (
    MAX_COEFFICIENT_REQUESTS, MAX_RELATION_ATTEMPTS, MAX_RELATION_DEPTH,
    MAX_RETAINED_STATES, MAX_TRANSIENT_WEIGHT, Plan19CoordinatorError,
    _decision, _outer_status, check_report, manifest_report, status_report,
    steering_report,
)


def _ids(label: str, count: int) -> list[str]:
    return [stable_digest([label, index]) for index in range(count)]


def _synthetic_complete_report() -> dict[str, object]:
    """Build a small-payload but population-exact coordinator fixture."""

    foundation: dict[str, object] = {
        "kind": "plan19_context_demand_foundation",
        "fixture_sha256": (
            "81e91086023ca65a880f4dcca469850eed71b8ed48a0ae3a6cc08c94afd5a793"
        ),
        "macro_union_count": 99, "context_core_count": 72,
        "cross_demand_count": 368, "cross_representative_core_count": 12,
        "cross_relation_count": 12, "cross_terminal_count": 87,
        "cross_missing_terminal_count": 71,
        "lift_cost_histogram": {1: 32, 2: 336},
        "relation_shape_histogram": {"2->1": 184, "2->2": 184},
        "source_weight_histogram": {
            28: 24, 29: 48, 30: 64, 31: 136, 32: 96,
        },
        "result_weight_histogram": {28: 48, 29: 48, 30: 80, 31: 192},
        "unique_cross_source_state_count": 368,
        "unique_cross_result_state_count": 368,
        "unique_missing_set_count": 215,
        "singleton_missing_vertex_count": 3,
        "singleton_missing_usage_histogram": {8: 2, 16: 1},
        "pair_missing_edge_count": 212,
        "pair_missing_usage_histogram": {1: 136, 2: 68, 8: 8},
        "teacher_count": 24, "coupled_placement_count": 288,
        "coupled_raw_core_count": 72, "teacher_terminal_count": 36,
        "teacher_cross_terminal_overlap_count": 24,
        "teacher_missing_cross_overlap_count": 18,
        "coupled_weight_histogram": {"28->28": 144, "29->28": 144},
        "unique_coupled_source_state_count": 288,
        "unique_coupled_result_state_count": 288,
        "cross_ordering_sha256": (
            "de0a662b4e4bc162b53486a4e0eea9dd6ec63cc0d9df51d091059977a8b1798c"
        ),
        "cross_payload_sha256": (
            "b72f05f7ec9f64a7d183cc5b1101700acd5578379710fff8d53e206c71d45674"
        ),
        "coupled_ordering_sha256": (
            "be71dc3457d0cd271e9b767b97d6a472fa93714e78ef57a35f1aad7af384d060"
        ),
        "coupled_payload_sha256": (
            "69444e10b1de9414699a2131c4bf9425fa4b1fe6a4c7e4b2ec3ea076522dd9d8"
        ),
        "terminal_union_sha256": (
            "59f8427df2fc69157bde5ff81de5062d0aa8a262f82f01089f257c7963db0aee"
        ),
        "normal_path_plan18_product_scan_used": False,
        "historical_route_authority_used": False,
        "literal_macro_authority": "direct_coordinate_macro",
    }
    foundation["report_sha256"] = stable_digest(foundation)

    raw_futures = _ids("raw-future", 2_208)
    cross_states = _ids("cross-state", 368)
    coupled_states = _ids("coupled-state", 288)
    coupled_reps = _ids("coupled-representative", 48)
    context_witness: dict[str, object] = {
        "schema": "plan19_context_campaign_v1",
        "cross": cross_states,
        "cross_images": [[_ids("core", 1)[0], value, [], []]
                         for value in raw_futures],
        "coupled": coupled_states,
        "coupled_representatives": coupled_reps,
        "coupled_saturation": [
            [_ids("core", 1)[0], value, [], []]
            for value in raw_futures[:288]
        ],
        "raw_entrances": raw_futures,
        "cross_dispositions": [[value, "applied"]
                               for value in _ids("demand", 368)],
        "coupled_dispositions": [[value, "applied"]
                                 for value in _ids("placement", 288)],
        "transport_dispositions": [
            [value, "identity", "applied"]
            for value in _ids("transport", 2_496)
        ],
    }
    context: dict[str, object] = {
        "kind": "plan19_context_campaign", "cross_state_count": 368,
        "cross_image_count": 2_208, "cross_raw_future_count": 2_208,
        "coupled_state_count": 288, "coupled_representative_count": 48,
        "coupled_saturation_image_count": 288,
        "coupled_saturation_raw_future_count": 288,
        "raw_entrance_count": 2_208,
        "cross_disposition_histogram": {"applied": 368},
        "coupled_disposition_histogram": {"applied": 288},
        "transport_disposition_histogram": {"applied": 2_496},
        "campaign_sha256": stable_digest(context_witness),
    }
    raw_entrances = [
        {"entrance_id": stable_digest(["entrance", future]),
         "future_id": future}
        for future in raw_futures
    ]
    retained = [
        {"future_id": future, "canonical_state_id": stable_digest(
            ["state", future]
        ), "minimum_depth": 1} for future in raw_futures
    ]
    def depth(source: int, frontier: int) -> dict[str, object]:
        cartesian = frontier * 516
        return {
            "source_depth": source, "result_depth": source + 1,
            "frontier_count": frontier,
            "frontier_sha256": stable_digest(["frontier", source]),
            "cartesian_count": cartesian, "indexed_count": 0,
            "all_source_absent_count": cartesian, "partial_count": 0,
            "full_count": 0,
            "ordering_sha256": stable_digest([]), "processed_count": 0,
            "outcome_sha256": stable_digest(["outcome", source]),
            "accepted_count": 0, "retained_new_count": 0,
            "merged_duplicate_count": 0, "disposition_histogram": {},
            "inverse_cancellation_pair_count": 0,
            "inverse_cancellation_amount": 0, "complete": True,
        }
    def ports(scope: str, frontier: int, complete: bool) -> dict[str, object]:
        payload: dict[str, object] = {
            "schema": "plan19_exact_port_atlas_v1", "scope": scope,
            "frontier_count": frontier,
            "frontier_sha256": stable_digest([scope, "frontier"]),
            "incidence_count": 0,
            "incidence_sha256": stable_digest([]),
            "port_types": [], "complete": complete,
        }
        payload["atlas_sha256"] = stable_digest(payload)
        return payload
    search: dict[str, object] = {
        "kind": "plan19_affected_exact_relation_shell", "status": "complete",
        "raw_entrance_count": 2_208, "distinct_entrance_count": 2_208,
        "entrance_sha256": stable_digest(raw_entrances),
        "relation_count": 516, "maximum_depth": 3,
        "maximum_attempts": 250_000, "maximum_states": 50_000,
        "maximum_weight": 32, "attempt_count": 0,
        "retained_state_count": 2_208,
        "retained_state_sha256": stable_digest(retained),
        "depth_summaries": [depth(1, 2_208), depth(2, 0)],
        "depth_one_port_atlas": ports("depth_one", 2_208, True),
        "terminal_port_atlas": ports("terminal", 0, True),
        "defect_histogram": {"18,18,0": 2_208},
        "weight_histogram": {28: 2_208}, "peak_weight_histogram": {30: 2_208},
        "strict_improvement_count": 0,
        "initial_interaction_improvement_count": 0,
        "descendant_strict_improvement_count": 0,
        "coupled_strict_improvement_count": 0,
        "cross_strict_improvement_count": 0,
        "mixed_strict_improvement_count": 0,
        "other_strict_improvement_count": 0,
        "first_improvement_proposal_id": None,
        "first_improvement_witness": None,
        "best_improvement_witness": None,
        "net_cancellation_count": 0, "cancellation_interaction_count": 0,
        "coefficient_request_count": 0, "nonlinear_handoff_count": 0,
        "cursor": None, "cursor_can_change_steering": False,
        "declared_shell_complete": True,
        "support_obstructed_state_count": 2_208,
        "support_feasible_fixed_locus_obstructed_count": 0,
        "level_synchronous": True, "lossy_pareto_pruning_used": False,
        "unrelated_plan18_population_reopened": False,
        "global_absence_claimed": False,
    }
    search["campaign_sha256"] = stable_digest(search)
    coefficient_base: dict[str, object] = {
        "kind": "plan18_coefficient_campaign", "status": "complete",
        "ordered_request_ids": [], "start_index": 0,
        "queries_visited_this_run": 0, "total_queries_visited": 0,
        "processed_request_ids": [], "positive_closure_count": 0,
        "input_drift_count": 0, "rank_le_23_count": 0,
        "dispositions": [], "cursor": None,
        "absence_claimed_for_empty_stream": False,
        "global_rank_claimed": False,
    }
    coefficient_base["campaign_sha256"] = stable_digest(coefficient_base)
    coefficients = {
        **coefficient_base, "verified_rank_le_23_count": 0,
        "coefficient_cursor": None, "cursor_can_change_steering": False,
    }
    witness_rows: dict[str, object] = {
        "context_campaign": context_witness,
        "raw_search_entrances": raw_entrances,
        "retained_states": retained, "coefficient_requests": [],
        "nonlinear_handoffs": [], "coefficient_dispositions": [],
    }
    witnesses = {**witness_rows,
                 "witness_sha256": stable_digest(witness_rows)}
    independent: dict[str, object] = {
        "kind": "plan19_apoly_independent_report", "status": "passed",
        "environment": "apoly_read_only",
        "foundation": {
            "status": "passed", "macro_count": 99,
            "context_core_count": 72, "cross_demand_count": 368,
            "coupled_placement_count": 288,
        },
        "context": {
            "status": "passed", "context_campaign_sha256":
                context["campaign_sha256"],
            "cross_image_count": 2_208,
            "coupled_saturation_image_count": 288,
            "raw_entrance_count": 2_208,
            "raw_replay": {
                "canonical_raw_entrance_count": 2_208,
                "coupled_futures_are_cross_image_subset": True,
                "coupled_teacher_label_mapping_checked": True,
            },
        },
        "search": {
            "status": "passed", "raw_entrance_count": 2_208,
            "distinct_entrance_count": 2_208, "relation_count": 516,
            "proposal_attempt_count": 0, "retained_state_count": 2_208,
            "retained_state_sha256": search["retained_state_sha256"],
            "cursor_present": False, "cursor_boundary": None,
            "steering_metrics": {
                key: search[key] for key in (
                    "strict_improvement_count",
                    "initial_interaction_improvement_count",
                    "descendant_strict_improvement_count",
                    "coupled_strict_improvement_count",
                    "cross_strict_improvement_count",
                    "mixed_strict_improvement_count",
                    "other_strict_improvement_count",
                    "first_improvement_proposal_id",
                    "first_improvement_witness",
                    "best_improvement_witness",
                    "net_cancellation_count",
                    "cancellation_interaction_count",
                )
            },
            "depth_one_port_atlas": search["depth_one_port_atlas"],
            "terminal_port_atlas": search["terminal_port_atlas"],
            "depth_one_port_incidence_ids_replayed": 0,
            "terminal_port_incidence_ids_replayed": 0,
            "transitive_ancestry_closed": True,
            "producer_search_regenerator_called": False,
        },
        "coefficient": {
            "status": "passed", "request_count": 0,
            "disposition_count": 0, "handoff_count": 0,
        },
        "environment_before": {}, "environment_after": {},
        "environment_comparison": {
            "apoly_environment_unchanged": True,
            "plan19_access_mode": "read_only",
        },
        "neighbor_repository_writes": False,
        "environment_install_or_upgrade_performed": False,
        "producer_report_dictionaries_imported": False,
    }
    independent["report_sha256"] = stable_digest(independent)
    report: dict[str, object] = {
        "kind": "plan19_direct_macro_affected_exchange_campaign",
        "status": "complete_declared_affected_shell",
        "manifest_sha256": manifest_report()["manifest_sha256"],
        "foundation": foundation, "contexts": context, "search": search,
        "coefficients": coefficients, "scientific_witnesses": witnesses,
        "independent_acceptance": independent,
        "decision": "plan20_smallest_support_changing_incident_family",
        "decision_count": 1, "historical_route_authority_promoted": False,
        "global_rank23_absence_claimed": False,
        "global_generation_or_completeness_claimed": False,
        "producer_started": True,
    }
    report["report_sha256"] = stable_digest(report)
    return report


def _synthetic_manifest(report: dict[str, object]) -> dict[str, object]:
    """Reprice only fixture-generated digests for a compact test witness."""

    manifest = deepcopy(manifest_report())
    manifest["expected"]["context_campaign_sha256"] = report[
        "contexts"
    ]["campaign_sha256"]
    manifest["expected"]["canonical_raw_entrance_sha256"] = report[
        "search"
    ]["entrance_sha256"]
    manifest["manifest_sha256"] = stable_digest({
        key: value for key, value in manifest.items()
        if key != "manifest_sha256"
    })
    report["manifest_sha256"] = manifest["manifest_sha256"]
    report["report_sha256"] = stable_digest({
        key: value for key, value in report.items()
        if key != "report_sha256"
    })
    return manifest


class Plan19CoordinatorTests(unittest.TestCase):
    def test_manifest_is_producer_free_and_exactly_scoped(self) -> None:
        report = manifest_report()
        self.assertFalse(report["producer_started"])
        expected = report["expected"]
        self.assertEqual(expected["cross_demands"], 368)
        self.assertEqual(expected["macro_terminal_union"], 99)
        self.assertEqual(expected["coupled_raw_placements"], 288)
        self.assertEqual(expected["directed_relation_registry"], 516)
        self.assertEqual(expected["cross_whole_context_images"], 2_208)
        self.assertEqual(expected["canonical_raw_entrances"], 2_208)
        self.assertEqual(expected["coupled_futures_already_in_cross_images"],
                         288)
        self.assertEqual(report["caps"], {
            "total_relation_depth": MAX_RELATION_DEPTH,
            "transient_weight": MAX_TRANSIENT_WEIGHT,
            "relation_attempts_cumulative": MAX_RELATION_ATTEMPTS,
            "retained_states_cumulative": MAX_RETAINED_STATES,
            "coefficient_requests_cumulative": MAX_COEFFICIENT_REQUESTS,
        })
        self.assertFalse(report["ordering"]["depth_is_state_identity"])
        self.assertFalse(report["authority"][
            "historical_g15_authority_promoted"
        ])

    def test_status_does_not_start_producer(self) -> None:
        self.assertFalse(status_report()["producer_started"])

    def test_decision_priority(self) -> None:
        closed = {
            "declared_shell_complete": True,
            "support_feasible_fixed_locus_obstructed_count": 0,
            "coupled_strict_improvement_count": 0,
            "other_strict_improvement_count": 0,
            "net_cancellation_count": 0,
            "cursor": None,
        }
        coefficients = {
            "verified_rank_le_23_count": 0, "cursor": None,
            "status": "complete",
        }
        self.assertEqual(_decision(closed, coefficients),
                         "plan20_smallest_support_changing_incident_family")
        self.assertEqual(_decision(
            {**closed, "coupled_strict_improvement_count": 1}, coefficients,
        ), "plan20_smallest_improving_coupled_family")
        self.assertEqual(_decision(
            {**closed, "coupled_strict_improvement_count": 1,
             "other_strict_improvement_count": 1}, coefficients,
        ), "plan20_smallest_improving_affected_component")
        self.assertEqual(_decision(
            {**closed, "support_feasible_fixed_locus_obstructed_count": 1,
             "coupled_strict_improvement_count": 2}, coefficients,
        ), "plan20_smallest_support_feasible_nonlinear_fiber")
        self.assertEqual(_decision(
            {**closed, "cursor": {"next_index": 0}}, coefficients,
        ), "plan20_resume_exact_plan19_cursor")
        self.assertEqual(_decision(
            closed, {**coefficients, "verified_rank_le_23_count": 1},
        ), "plan20_validate_and_classify_exact_rank_le_23_hit")

    def test_incomplete_without_cursor_is_rejected(self) -> None:
        with self.assertRaisesRegex(Plan19CoordinatorError, "unfinished"):
            _decision({
                "declared_shell_complete": False,
                "support_feasible_fixed_locus_obstructed_count": 0,
                "coupled_strict_improvement_count": 0,
                "other_strict_improvement_count": 0,
                "net_cancellation_count": 0,
                "cursor": None,
            }, {"verified_rank_le_23_count": 0, "cursor": None})

    def test_outer_status_distinguishes_cursor_and_completion(self) -> None:
        search = {"declared_shell_complete": True, "cursor": None}
        coefficients = {
            "verified_rank_le_23_count": 0, "cursor": None,
            "status": "complete",
        }
        self.assertEqual(_outer_status(search, coefficients),
                         "complete_declared_affected_shell")
        self.assertEqual(_outer_status(
            {**search, "cursor": {"next_index": 0}}, coefficients,
        ), "unknown_frontier")

    def test_report_fails_at_apoly_gate_before_producers(self) -> None:
        steering_report.cache_clear()
        with patch(
            "u3_plan19._apoly_reporter",
            side_effect=Plan19CoordinatorError("apoly sentinel"),
        ):
            with self.assertRaisesRegex(Plan19CoordinatorError,
                                        "apoly sentinel"):
                steering_report()

    def test_strict_check_accepts_a_linked_complete_report(self) -> None:
        report = _synthetic_complete_report()
        manifest = _synthetic_manifest(report)
        with patch("u3_plan19.manifest_report", return_value=manifest), patch(
            "u3_plan19._apoly_reporter", return_value=lambda **_: {},
        ), patch("u3_plan19.steering_report", return_value=report):
            self.assertEqual(check_report(report)["decision_count"], 1)

    def test_strict_check_rejects_raw_witness_mutation(self) -> None:
        report = _synthetic_complete_report()
        manifest = _synthetic_manifest(report)
        regenerated = deepcopy(report)
        witnesses = report["scientific_witnesses"]
        witnesses["raw_search_entrances"][0]["future_id"] = "0" * 64
        # Rebinding only the outer report cannot hide the broken inner link.
        report["report_sha256"] = stable_digest({
            key: value for key, value in report.items()
            if key != "report_sha256"
        })
        with patch("u3_plan19.manifest_report", return_value=manifest), patch(
            "u3_plan19._apoly_reporter", return_value=lambda **_: {},
        ), patch("u3_plan19.steering_report", return_value=regenerated):
            with self.assertRaisesRegex(Plan19CoordinatorError,
                                        "differs from live independent"):
                check_report(report)

    def test_strict_check_rejects_environment_acceptance_mutation(self) -> None:
        report = _synthetic_complete_report()
        manifest = _synthetic_manifest(report)
        regenerated = deepcopy(report)
        acceptance = report["independent_acceptance"]
        acceptance["environment_comparison"][
            "apoly_environment_unchanged"
        ] = False
        acceptance["report_sha256"] = stable_digest({
            key: value for key, value in acceptance.items()
            if key != "report_sha256"
        })
        report["report_sha256"] = stable_digest({
            key: value for key, value in report.items()
            if key != "report_sha256"
        })
        with patch("u3_plan19.manifest_report", return_value=manifest), patch(
            "u3_plan19._apoly_reporter", return_value=lambda **_: {},
        ), patch("u3_plan19.steering_report", return_value=regenerated):
            with self.assertRaisesRegex(Plan19CoordinatorError,
                                        "differs from live independent"):
                check_report(report)

    def test_strict_check_rejects_repriced_decision(self) -> None:
        report = _synthetic_complete_report()
        manifest = _synthetic_manifest(report)
        regenerated = deepcopy(report)
        report["decision"] = "plan20_smallest_improving_coupled_family"
        report["report_sha256"] = stable_digest({
            key: value for key, value in report.items()
            if key != "report_sha256"
        })
        with patch("u3_plan19.manifest_report", return_value=manifest), patch(
            "u3_plan19._apoly_reporter", return_value=lambda **_: {},
        ), patch("u3_plan19.steering_report", return_value=regenerated):
            with self.assertRaisesRegex(Plan19CoordinatorError,
                                        "differs from live independent"):
                check_report(report)

    def test_check_discards_a_mutated_cached_report_before_replay(self) -> None:
        cached = _synthetic_complete_report()
        manifest = _synthetic_manifest(cached)
        regenerated = deepcopy(cached)
        cached["decision"] = "plan20_smallest_improving_coupled_family"
        cached["report_sha256"] = stable_digest({
            key: value for key, value in cached.items()
            if key != "report_sha256"
        })
        with patch("u3_plan19.manifest_report", return_value=manifest), patch(
            "u3_plan19._apoly_reporter", return_value=lambda **_: {},
        ), patch(
            "u3_plan19.steering_report", return_value=regenerated,
        ) as replay:
            with self.assertRaisesRegex(
                Plan19CoordinatorError, "differs from live independent",
            ):
                check_report(cached)
            replay.cache_clear.assert_called_once_with()

    def test_strict_check_rejects_cursor_on_complete_summaries(self) -> None:
        report = _synthetic_complete_report()
        manifest = _synthetic_manifest(report)
        regenerated = deepcopy(report)
        search = report["search"]
        search["cursor"] = {
            "convention": "inclusive_first_unvisited_zero_based",
            "source_depth": 2, "next_index": 0,
        }
        search["status"] = "unknown_frontier"
        search["declared_shell_complete"] = False
        search["cursor_can_change_steering"] = True
        terminal_ports = search["terminal_port_atlas"]
        terminal_ports["complete"] = False
        terminal_ports["atlas_sha256"] = stable_digest({
            key: value for key, value in terminal_ports.items()
            if key != "atlas_sha256"
        })
        search["campaign_sha256"] = stable_digest({
            key: value for key, value in search.items()
            if key != "campaign_sha256"
        })
        report["status"] = "unknown_frontier"
        report["decision"] = "plan20_resume_exact_plan19_cursor"
        report["report_sha256"] = stable_digest({
            key: value for key, value in report.items()
            if key != "report_sha256"
        })
        report["independent_acceptance"]["search"]["cursor_present"] = True
        report["independent_acceptance"]["search"]["cursor_boundary"] = (
            deepcopy(search["cursor"])
        )
        report["independent_acceptance"]["report_sha256"] = stable_digest({
            key: value for key, value in report["independent_acceptance"].items()
            if key != "report_sha256"
        })
        report["report_sha256"] = stable_digest({
            key: value for key, value in report.items()
            if key != "report_sha256"
        })
        with patch("u3_plan19.manifest_report", return_value=manifest), patch(
            "u3_plan19._apoly_reporter", return_value=lambda **_: {},
        ), patch("u3_plan19.steering_report", return_value=regenerated):
            with self.assertRaisesRegex(
                Plan19CoordinatorError, "differs from live independent",
            ):
                check_report(report)

    def test_independent_replay_rejects_repriced_steering(self) -> None:
        report = _synthetic_complete_report()
        manifest = _synthetic_manifest(report)
        regenerated = deepcopy(report)
        search = report["search"]
        search["net_cancellation_count"] = 1
        search["cancellation_interaction_count"] = 1
        search["campaign_sha256"] = stable_digest({
            key: value for key, value in search.items()
            if key != "campaign_sha256"
        })
        report["decision"] = "plan20_smallest_improving_affected_component"
        independent = report["independent_acceptance"]
        independent["search"]["steering_metrics"][
            "net_cancellation_count"
        ] = 1
        independent["search"]["steering_metrics"][
            "cancellation_interaction_count"
        ] = 1
        independent["report_sha256"] = stable_digest({
            key: value for key, value in independent.items()
            if key != "report_sha256"
        })
        report["report_sha256"] = stable_digest({
            key: value for key, value in report.items()
            if key != "report_sha256"
        })
        with patch("u3_plan19.manifest_report", return_value=manifest), patch(
            "u3_plan19._apoly_reporter", return_value=lambda **_: {},
        ), patch("u3_plan19.steering_report", return_value=regenerated):
            with self.assertRaisesRegex(
                Plan19CoordinatorError,
                "differs from live independent",
            ):
                check_report(report)


if __name__ == "__main__":
    unittest.main()
