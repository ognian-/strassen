"""Environment-A acceptance for Plan 18's independent coefficient checker."""

from __future__ import annotations

from dataclasses import replace
import unittest
from unittest.mock import patch

from plan18_apoly_check import (
    Plan18ApolyCheckError, apoly_report, coefficient_independent_report,
    independent_coefficient_cursor_report,
    independent_coefficient_split_resume_report,
    independent_phase_a_report,
    independent_rooted_phase_b_report,
    independent_rooted_route_context_report,
    independent_abstract_one_exchange_report,
    independent_raw_replay_report,
    independent_nonlinear_handoff_report, independent_residual_report,
    independent_search_cursor_report, independent_target_report, nx, sp,
)
from test_plan18_coefficients import (
    _block_discovery, _different_support_target,
    _mutated_nonlinear_discovery,
)
from u3_branch import stable_digest
from u3_plan18_coefficients import (
    NonlinearFiberHandoff, attempt_coefficient_closure,
    coefficient_campaign, coefficient_request, nonlinear_fiber_handoff,
)


@unittest.skipIf(sp is None or nx is None, "requires the provisioned apoly env")
class Plan18ApolyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.discovery = _block_discovery("apoly-block26")
        cls.request = coefficient_request(cls.discovery, maximum_weight=26)
        cls.disposition = attempt_coefficient_closure(cls.request)

    def test_independently_recomputes_full_residual_trace(self) -> None:
        report = independent_residual_report(self.discovery, self.request)
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["equations_recomputed"], 729)
        self.assertEqual(len(report["residual_trace"]), 729)
        self.assertEqual(report["v_cells"], [])
        self.assertEqual(report["u0_cells"], [])
        self.assertEqual(report["u1_cells"], [])
        self.assertFalse(report["producer_analysis_called"])

        failed = independent_residual_report(
            _mutated_nonlinear_discovery(),
        )
        self.assertEqual(failed["v_cells"], [])
        self.assertTrue(failed["u0_cells"] or failed["u1_cells"])

    def test_independently_expands_positive_target(self) -> None:
        target = self.disposition.target_point
        assert target is not None
        report = independent_target_report(target, self.request)
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["brent_equations_recomputed"], 729)
        self.assertEqual(report["failing_coordinates"], [])
        self.assertTrue(report["nonzero_exact_supports"])
        self.assertFalse(report["producer_positive_boolean_imported"])
        with self.assertRaisesRegex(Plan18ApolyCheckError,
                                    "discovery request"):
            independent_target_report(
                _different_support_target(self.request), self.request,
            )

    def test_handoff_is_independently_replayed(self) -> None:
        discovery = _mutated_nonlinear_discovery()
        handoff = nonlinear_fiber_handoff(discovery)
        report = independent_nonlinear_handoff_report(handoff)
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["residual_equations_recomputed"], 729)
        self.assertFalse(report["chart_unsat_claimed"])

        forged = object.__new__(NonlinearFiberHandoff)
        for field in handoff.__dataclass_fields__:
            object.__setattr__(forged, field, getattr(handoff, field))
        object.__setattr__(
            forged, "raw_factor_variable_count",
            handoff.raw_factor_variable_count + 1,
        )
        with self.assertRaisesRegex(Plan18ApolyCheckError, "diagnostics"):
            independent_nonlinear_handoff_report(forged)

    def test_coefficient_cursor_split_resume_has_literal_authority(self) -> None:
        second_discovery = _block_discovery("apoly-block26-second")
        second = coefficient_request(second_discovery, maximum_weight=26)
        requests = (self.request, second)
        full = coefficient_campaign(requests, maximum_queries=2)
        first = coefficient_campaign(requests, maximum_queries=1)
        assert first.cursor is not None
        resumed = coefficient_campaign(
            requests, maximum_queries=1, resume_cursor=first.cursor,
            processed_prefix_dispositions=first.dispositions,
        )
        cursor = independent_coefficient_cursor_report(
            first.cursor, requests,
            processed_dispositions=first.dispositions,
        )
        self.assertEqual(cursor["processed_count"], 1)
        report = independent_coefficient_split_resume_report(
            requests, (first, resumed), full_campaign=full,
        )
        self.assertTrue(report["complete"])
        self.assertTrue(report["full_run_prefix_match"])

        with self.assertRaisesRegex(Plan18ApolyCheckError, "duplicate IDs"):
            coefficient_independent_report(
                (self.discovery,), requests=(self.request,),
                dispositions=(self.disposition, self.disposition),
            )

    def test_search_cursor_helper_checks_independent_literals(self) -> None:
        processed = ("1" * 64,)
        next_proposal = {"proposal_id": "2" * 64, "depth": 2}
        ordering_sha256 = stable_digest({
            "depth": 2, "proposal_ids": ["1" * 64, "2" * 64],
        })
        cursor = {
            "convention": "inclusive_first_unvisited_zero_based",
            "stage": "exact_relation_placement",
            "ordering_sha256": ordering_sha256,
            "processed_count": 1,
            "processed_prefix_sha256": stable_digest(list(processed)),
            "next_index": 1,
            "next_proposal": next_proposal,
        }
        regenerated = {
            "validated": True,
            "ordering_sha256": ordering_sha256,
            "processed_count": 1,
            "processed_prefix_sha256": stable_digest(list(processed)),
            "next_proposal": next_proposal,
        }
        with patch(
            "u3_plan18_search.regenerate_cursor_boundary",
            return_value=regenerated, create=True,
        ):
            report = independent_search_cursor_report(cursor)
            self.assertEqual(report["status"], "passed")
            self.assertTrue(report["literal_prefix_regenerated_independently"])
            with self.assertRaisesRegex(Plan18ApolyCheckError,
                                        "search cursor"):
                independent_search_cursor_report({**cursor, "next_index": 0})

    def test_phase_a_summary_is_independently_regenerated(self) -> None:
        summary = {
            "independent_proposal_count": 44_113,
            "abstract_endpoint_count": 43_929,
            "abstract_endpoint_rejection_histogram": {
                "live exact term is repeated": 184,
            },
            "abstract_score_histogram": {
                "18,0": 30_980, "10,0": 12_949,
            },
            "abstract_v_histogram": {18: 30_980, 10: 12_949},
            "abstract_weight_histogram": {
                23: 1_757, 24: 1_893, 25: 3_367, 26: 8_336,
                27: 2_580, 28: 4_200, 29: 6_372, 30: 5_640,
                31: 5_528, 32: 4_256,
            },
            "mathematical_independent_complete": True,
        }
        with patch(
            "u3_plan18_search.regenerate_phase_a_census",
            return_value={
                "proposal_count": 44_113,
                "accepted_endpoint_count": 43_929,
                "rejection_histogram": summary[
                    "abstract_endpoint_rejection_histogram"
                ],
                "score_histogram": summary["abstract_score_histogram"],
                "v_histogram": summary["abstract_v_histogram"],
                "weight_histogram": summary["abstract_weight_histogram"],
                "support_feasible_count": 0,
                "fixed_locus_feasible_count": 0,
                "census_sha256": "e" * 64,
            },
        ):
            report = independent_phase_a_report(summary)
            self.assertEqual(report["proposal_count"], 44_113)
            self.assertFalse(
                report["producer_summary_used_as_regeneration_input"]
            )
            with self.assertRaisesRegex(Plan18ApolyCheckError, "Phase-A"):
                independent_phase_a_report({
                    **summary, "abstract_endpoint_count": 43_928,
                })

    def test_raw_replay_digests_are_independently_regenerated(self) -> None:
        summary = {
            "raw_replay_complete": True,
            "raw_replay_proposal_count": 259_210,
            "raw_replay_count": 259_210,
            "raw_replay_ordering_sha256": "9" * 64,
            "raw_replay_sha256": "a" * 64,
            "raw_replay_disposition_histogram": {"accepted": 259_210},
            "raw_lane_histogram": {
                "observed_orbit_triple": 396,
                "mixed_high_low_low": 10_134,
            },
        }
        regenerated = {
            "proposal_count": 259_210,
            "ordering_sha256": "9" * 64,
            "replay_sha256": "a" * 64,
            "raw_lane_histogram": summary["raw_lane_histogram"],
            "disposition_histogram": {"accepted": 259_210},
            "exact_h_root_transport": True,
        }
        with patch(
            "u3_plan18_search.regenerate_raw_replay_summary",
            return_value=regenerated,
        ):
            report = independent_raw_replay_report(summary)
            self.assertEqual(report["proposal_count"], 259_210)
            self.assertNotEqual(report["ordering_sha256"],
                                report["replay_sha256"])
            with self.assertRaisesRegex(Plan18ApolyCheckError, "raw replay"):
                independent_raw_replay_report({
                    **summary, "raw_replay_sha256": "b" * 64,
                })

    def test_rooted_route_contexts_are_independently_regenerated(self) -> None:
        summary = {
            "independent_route_context_complete": True,
            "independent_route_context_count": 12_734,
            "rooted_route_context_attempt_count": 12_734,
            "rooted_route_context_applied_count": 12_734,
            "independent_state_count": 12_734,
            "rooted_route_context_rejection_histogram": {},
            "rooted_route_context_lane_histogram": {
                "mixed_high_low_low": 12_734,
            },
            "rooted_route_context_ordering_sha256": "1" * 64,
            "rooted_route_context_state_sha256": "2" * 64,
        }
        regenerated = {
            "proposal_count": 12_734,
            "applied_count": 12_734,
            "rejection_histogram": {},
            "lane_histogram": {
                "mixed_high_low_low": 12_734,
            },
            "ordering_sha256": "1" * 64,
            "state_sha256": "2" * 64,
            "summary_sha256": "3" * 64,
            "future_key_includes_local_depth": True,
        }
        with patch(
            "u3_plan18_search.regenerate_rooted_route_context_summary",
            return_value=regenerated,
        ):
            report = independent_rooted_route_context_report(summary)
            self.assertEqual(report["proposal_count"], 12_734)
            self.assertFalse(
                report["producer_summary_used_as_regeneration_input"]
            )
            with self.assertRaisesRegex(Plan18ApolyCheckError,
                                        "rooted route contexts"):
                independent_rooted_route_context_report({
                    **summary, "independent_state_count": 12_733,
                })

    def test_rooted_phase_b_and_coupled_cut_are_regenerated(self) -> None:
        summary = {
            "declared_shell_complete": True,
            "rooted_depth_one_complete": True,
            "rooted_depth_one_candidate_count": 111_382,
            "rooted_depth_one_cartesian_count": 6_570_744,
            "rooted_depth_one_all_source_absent_count": 6_459_362,
            "rooted_depth_one_full_source_count": 37_254,
            "rooted_depth_one_partial_source_count": 74_128,
            "placement_attempt_count": 111_382,
            "stage_histogram": {
                "independent_state": 12_734,
                "one_exchange_applied": 20_000,
            },
            "rejection_histogram": {
                "required_exact_source_absent": 74_128,
                "duplicate_continuation_key": 1_000,
                "positive_expansion_frontier": 17_254,
            },
            "independent_state_count": 12_734,
            "exact_state_count": 31_734,
            "rooted_depth_one_ordering_sha256": "6" * 64,
            "rooted_cross_applied_count": 0,
            "rooted_cross_source_count": 0,
            "coupled_teacher_count": 24,
            "coupled_eligible_teacher_count": 0,
            "coupled_context_blocked_teacher_count": 24,
            "coupled_rooted_route_availability_histogram": {
                "0,0": 16, "0,31": 4, "31,0": 2,
                "0,18": 1, "18,0": 1,
            },
            "coupled_context_sha256": "9" * 64,
            "coupled_trigger_port_count": 0,
            "coupled_triggered": False,
            "rooted_depth_two_status": "empty_cross_ancestry_frontier",
            "rooted_depth_three_status": "empty_cross_ancestry_frontier",
            "mathematical_context_blocked_count": 368,
        }
        regenerated = {
            "candidate_count": 111_382,
            "cartesian_count": 6_570_744,
            "all_source_absent_count": 6_459_362,
            "full_source_count": 37_254,
            "partial_source_count": 74_128,
            "applied_count": 20_000,
            "cross_applied_count": 0,
            "cross_source_count": 0,
            "disposition_histogram": {
                "required_exact_source_absent": 74_128,
                "duplicate_continuation_key": 1_000,
                "positive_expansion_frontier": 17_254,
                "retained": 19_000,
            },
            "ordering_sha256": "6" * 64,
            "result_state_sha256": "7" * 64,
            "coupled_teacher_count": 24,
            "coupled_eligible_teacher_count": 0,
            "coupled_context_blocked_teacher_count": 24,
            "coupled_rooted_route_availability_histogram": {
                "0,0": 16, "0,31": 4, "31,0": 2,
                "0,18": 1, "18,0": 1,
            },
            "coupled_context_sha256": "9" * 64,
            "coupled_trigger_port_count": 0,
            "coupled_triggered": False,
            "eligible_teacher_result_and_companion_ports_checked": True,
            "depth_two_frontier_empty": True,
            "depth_three_frontier_empty_by_predecessor": True,
            "summary_sha256": "8" * 64,
        }
        with patch(
            "u3_plan18_search.regenerate_rooted_phase_b_summary",
            return_value=regenerated,
        ):
            report = independent_rooted_phase_b_report(summary)
            self.assertEqual(report["candidate_count"], 111_382)
            self.assertTrue(
                report[
                    "eligible_teacher_result_and_companion_ports_checked"
                ]
            )
            with self.assertRaisesRegex(Plan18ApolyCheckError,
                                        "rooted Phase-B"):
                independent_rooted_phase_b_report({
                    **summary, "coupled_trigger_port_count": 1,
                })

    def test_abstract_one_exchange_is_independently_regenerated(self) -> None:
        regenerated = {
            "candidate_count": 806_411,
            "cartesian_count": 22_667_364,
            "all_source_absent_count": 21_860_953,
            "full_source_count": 251_194,
            "partial_source_count": 555_217,
            "cross_exchange_count": 368,
            "cross_score_histogram": {(18, 0, 18): 368},
            "cross_weight_histogram": {
                28: 48, 29: 48, 30: 80, 31: 192,
            },
            "cross_lane_histogram": {"observed_orbit_triple": 368},
            "cancellation_count": 0,
            "cross_exchange_sha256": "7" * 64,
            "summary_sha256": "8" * 64,
        }
        summary = {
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
        }
        with patch(
            "u3_plan18_search.regenerate_abstract_one_exchange_summary",
            return_value=regenerated,
        ):
            report = independent_abstract_one_exchange_report(summary)
            self.assertEqual(report["cross_exchange_count"], 368)
            with self.assertRaisesRegex(Plan18ApolyCheckError,
                                        "one-exchange"):
                independent_abstract_one_exchange_report({
                    **summary, "abstract_cross_exchange_count": 367,
                })

    def test_shared_environment_and_report_remain_read_only(self) -> None:
        report = apoly_report(
            (self.discovery,), requests=(self.request,),
            dispositions=(self.disposition,),
        )
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["coefficient"]["positive_target_count"], 1)
        self.assertFalse(
            report["coefficient"]
            ["producer_analysis_or_success_flags_imported"]
        )
        self.assertTrue(
            report["environment_comparison"]["apoly_environment_unchanged"]
        )
        self.assertFalse(report["neighbor_repository_writes"])
        self.assertFalse(report["environment_install_or_upgrade_performed"])
        self.assertEqual(
            report["baseline"]["terminals"]["terminal_count"], 138,
        )
        self.assertEqual(
            report["baseline"]["composition"]["open_core_count"], 10_530,
        )
        self.assertEqual(
            report["environment_before"]["setup_path"],
            "/home/ogi/github/poly_complex/SETUP.md",
        )


if __name__ == "__main__":
    unittest.main()
