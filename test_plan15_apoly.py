"""Independent Environment-A acceptance checks for Plan 15."""

from __future__ import annotations

import unittest

from plan15_apoly_check import (
    ABSTRACT_DAG_SAMPLE,
    AFFINE_SYSTEM_SAMPLE,
    AMBIGUITY_FACTOR_SAMPLE,
    CHART_BOUNDARY_SAMPLE,
    TARGETED_FACTOR_SAMPLE,
    ambiguity_independent_report,
    apoly_report,
    chart_prefix_independent_report,
    grammar_hypergraph_independent_report,
    nx,
    signing_independent_report,
    sp,
)


@unittest.skipUnless(
    nx is not None and sp is not None,
    "optional test runs inside the shared read-only apoly environment",
)
class Plan15ApolyTests(unittest.TestCase):
    def test_literal_signings_and_all_symmetry_squares(self) -> None:
        report = signing_independent_report()
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["overlay_lift_count"], 96)
        self.assertEqual(report["transport_count"], 96)
        self.assertEqual(report["lift_sympy_factor_expansion_count"], 288)
        self.assertEqual(report["transport_sympy_factor_expansion_count"], 384)
        self.assertEqual(report["literal_symmetry_action_check_count"], 576)
        self.assertEqual(report["literal_symmetry_action_violation_count"], 0)
        self.assertEqual(report["targeted_relation_count"], 10_368)
        self.assertEqual(report["targeted_support_count"], 792)
        self.assertEqual(report["targeted_classes_per_support_histogram"], {
            8: 288,
            16: 504,
        })
        self.assertEqual(report["targeted_factor_sample_count"],
                         TARGETED_FACTOR_SAMPLE)
        self.assertEqual(report["targeted_factor_expansion_count"], 384)
        self.assertEqual(
            report["independent_affine_system_sample_count"],
            AFFINE_SYSTEM_SAMPLE,
        )
        self.assertEqual(
            sum(report["independent_affine_class_histogram"].values()),
            AFFINE_SYSTEM_SAMPLE,
        )
        self.assertEqual(
            set(report["independent_affine_class_histogram"]), {8, 16}
        )
        self.assertEqual(
            len(report["independent_affine_system_sample_sha256"]), 64
        )
        self.assertEqual(report["exact_targeted_endpoint_incidence_count"],
                         1_440)
        self.assertEqual(report["direct_entry_count"], 0)
        self.assertFalse(report["production_report_dictionary_imported"])

    def test_networkx_hypergraph_rebuilds_bounded_fixed_point(self) -> None:
        report = grammar_hypergraph_independent_report()
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["production_count"], 29_682)
        self.assertEqual(report["production_kind_counts"], {
            "junction_transport": 96,
            "plan14_open_variant": 8_319,
            "primitive_open": 531,
            "targeted_zero_relation": 20_736,
        })
        self.assertEqual(report["forward_new_term_counts"],
                         [1_023, 96, 404, 298])
        self.assertEqual(report["backward_new_term_counts"],
                         [1_680, 1_988, 3_258, 590])
        self.assertEqual(report["relevant_production_count"], 3_058)
        self.assertEqual(report["structurally_reachable_demand_count"], 30)
        self.assertEqual(report["structurally_unreachable_demand_count"], 66)
        self.assertEqual(
            report["hypergraph_edge_count"],
            report["required_incidence_count"]
            + report["produced_incidence_count"],
        )
        self.assertGreater(report["term_node_count"], 0)
        self.assertGreater(report["largest_weak_component_size"], 1)
        self.assertFalse(report["production_report_dictionary_imported"])

    def test_derivation_prefixes_boundaries_and_exact_frontier(self) -> None:
        report = chart_prefix_independent_report()
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["forward_application_key_count"], 100_000)
        self.assertEqual(report["backward_application_key_count"], 104)
        self.assertEqual(report["exact_meet_count"], 0)
        self.assertEqual(report["forward_generated_production_joins"], 570_030)
        self.assertEqual(report["backward_generated_production_joins"], 168)
        self.assertEqual(report["meet_checks"], 0)
        self.assertTrue(report["prefix_graph_is_dag"])
        self.assertEqual(report["forward_junction_component_histogram"], {
            0: 99_501,
            1: 499,
        })
        self.assertEqual(report["backward_junction_component_histogram"], {
            0: 96,
            1: 8,
        })
        self.assertTrue(report["all_states_at_most_one_junction_component"])
        self.assertEqual(report["sampled_directional_boundary_replay_count"],
                         CHART_BOUNDARY_SAMPLE + 104)
        self.assertEqual(report["distinct_forward_reached_demand_count"], 0)
        self.assertEqual(report["frontier_reason"], "application_key_cap")
        self.assertEqual(
            report["frontier_first_state_id"],
            "0f2d51b56e7bc4a857796bf135e8e0e3689aac67e17b118c9e663ce2432bf2f6",
        )
        self.assertEqual(
            report["frontier_first_production_id"],
            "cf5c749431502584afead5cde3a71184e1e1c4f6788329de8a8343dd50031f18",
        )
        self.assertEqual(report["frontier_generated_joins"], 570_030)
        self.assertEqual(report["retained_derivation_context_count"],
                         210_402)
        self.assertEqual(report["abstract_application_key_count"], 99_896)
        self.assertEqual(report["abstract_generated_parallel_joins"], 128_240)
        self.assertEqual(report["independent_abstract_dag_replay_count"],
                         ABSTRACT_DAG_SAMPLE)
        self.assertGreater(
            report["independent_abstract_root_operator_counts"].get(
                "parallel", 0
            ), 0,
        )
        self.assertEqual(
            set(report["independent_abstract_operator_coverage"]),
            {"parallel", "terminal"},
        )
        self.assertTrue(report["frontier_resume_mismatch_mutation_rejected"])
        self.assertTrue(report["frontier_successor_rebuilt_and_unretained"])
        self.assertFalse(report["backward_frontier_present"])
        self.assertFalse(report["meet_frontier_present"])
        self.assertFalse(
            report["production_chart_report_dictionary_imported"]
        )

    def test_ambiguity_traversal_graph_and_relations_replay(self) -> None:
        report = ambiguity_independent_report()
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["candidate_pair_count"], 10_002)
        self.assertEqual(report["exact_zero_replay_count"], 10_000)
        self.assertEqual(report["distinct_relation_count"], 6_810)
        self.assertEqual(report["derivation_context_count"], 27_309)
        self.assertEqual(
            sum(population * multiplicity for population, multiplicity
                in report["contexts_per_relation_histogram"].items()),
            27_309,
        )
        self.assertEqual(len(report["independent_relation_set_sha256"]), 64)
        self.assertEqual(
            len(report["independent_relation_context_set_sha256"]), 64,
        )
        self.assertEqual(report["duplicate_relation_derivation_count"], 20_499)
        self.assertEqual(report["classification_counts"], {
            "known_terminal_relation": 4,
            "novel_in_scope_relation": 6_806,
        })
        self.assertEqual(report["feedback_reason_counts"], {
            "new_demanded_endpoint": 642,
            "report_only_no_well_founded_improvement": 3_438,
            "strict_complexity_reduction": 2_730,
        })
        self.assertEqual(report["frontier"]["kind"],
                         "per_layer_exact_frontiers")
        self.assertEqual(report["ambiguity_context_graph_edge_count"], 27_309)
        self.assertEqual(report["ambiguity_factor_sample_count"],
                         AMBIGUITY_FACTOR_SAMPLE)
        self.assertGreater(report["ambiguity_factor_expansion_count"], 0)
        self.assertEqual(report["feedback_production_count"], 3_368)
        self.assertEqual(report["feedback_application_checks"], 301_266)
        self.assertEqual(report["demand_feedback_application_checks"],
                         301_266)
        self.assertEqual(report["feedback_new_state_count"], 0)
        self.assertEqual(report["feedback_reached_demand_count"], 0)
        self.assertEqual(report["feedback_frontier"]["reason"],
                         "shared_production_join_cap_demand_feedback")
        self.assertTrue(report["feedback_direction_gate_rebuilt"])
        self.assertTrue(report["feedback_first_unretained_result_rebuilt"])
        self.assertFalse(
            report["production_ambiguity_report_dictionary_imported"]
        )

    def test_consolidated_report_keeps_shared_environment_read_only(self) -> None:
        report = apoly_report()
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["environment"], "apoly_read_only")
        self.assertTrue(
            report["environment_comparison"]["apoly_environment_unchanged"]
        )
        self.assertEqual(
            report["environment_comparison"]["plan15_access_mode"],
            "read_only",
        )
        self.assertFalse(report["neighbor_repository_writes"])
        self.assertFalse(report["environment_install_or_upgrade_performed"])


if __name__ == "__main__":
    unittest.main()
