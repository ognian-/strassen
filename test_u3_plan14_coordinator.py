import unittest

from u3_plan14 import (
    PLAN14_DECISION,
    check_report,
    manifest_report,
    phase0_report,
    status_report,
    steering_report,
)


class Plan14CoordinatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = steering_report()

    def test_manifest_freezes_scope_without_starting_a_producer(self):
        report = manifest_report()
        self.assertEqual(report["source_atom_count"], 21_000)
        self.assertEqual(report["primitive_molecule_count"], 531)
        self.assertEqual(report["substitution_depth"], 1)
        self.assertFalse(report["producer_started"])
        self.assertIn("compatible_triples", report["excluded"])
        self.assertIn("rank23_search", report["excluded"])

    def test_phase0_binds_geometry_and_signed_anchor(self):
        report = phase0_report()
        self.assertEqual(report["status"], "complete")
        self.assertEqual(report["exact_signed_anchor_stabilizer_order"], 6)
        self.assertEqual(report["source_atom_count"], 21_000)
        self.assertEqual(report["open_molecules"]["molecule_count"], 531)

    def test_complete_report_finds_transport_but_no_entry(self):
        wall = self.report["junction_entry_wall"]
        self.assertEqual(wall["abstract_junction_variant_count"], 24)
        self.assertEqual(wall["distinct_exact_junction_endpoint_count"], 48)
        self.assertEqual(wall["directed_junction_transport_count"], 24)
        self.assertEqual(wall["coordinate_block_applicable_junction_count"], 0)
        self.assertEqual(wall["single_node_entry_unlock_count"], 0)
        self.assertEqual(wall["compatible_pair_entry_unlock_count"], 0)
        self.assertTrue(wall["all_coordinate_applicable_nodes_are_margin_only"])

    def test_pair_stream_is_complete_and_compact(self):
        report = self.report["compatibility"]
        self.assertEqual(report["generated_pair_check_count"], 352_380)
        self.assertEqual(report["compatible_pair_count"], 283_433)
        self.assertEqual(report["component_sizes"], [840])
        self.assertEqual(report["retained_pair_witness_count"], 96)
        self.assertFalse(report["full_edge_population_materialized"])
        self.assertEqual(report["status"], "complete_streamed_summary")

    def test_exactly_one_evidence_bound_decision(self):
        self.assertEqual(self.report["decision_count"], 1)
        self.assertEqual(self.report["decision"], PLAN14_DECISION)
        self.assertFalse(self.report["rank23_algorithm_claimed"])
        self.assertFalse(self.report["generation_or_confluence_claimed"])
        status = status_report()
        self.assertEqual(status["decision"], PLAN14_DECISION)

    def test_next_scope_stays_inside_existing_supports_first(self):
        signing = self.report["signing_closure"]
        self.assertEqual(signing["coherent_saturation_embedded_support_atom_count"], 96)
        self.assertEqual(signing["coherent_section_equivariance_violations"], 0)
        self.assertFalse(signing["new_support_atoms_needed_for_stabilizer_saturation"])
        self.assertEqual(
            self.report["next_scope"]["target"],
            "symmetry_completed_junction_source_demand",
        )
        self.assertTrue(
            self.report["next_scope"]["widening_order"][0].startswith(
                "add_36_alternative_local_lift_classes"
            )
        )

    def test_bounded_check_replays_retained_witnesses(self):
        report = check_report()
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["retained_pair_witnesses_replayed"], 96)
        self.assertFalse(report["triple_enumeration_performed"])
        self.assertFalse(report["rank23_search_performed"])


if __name__ == "__main__":
    unittest.main()
