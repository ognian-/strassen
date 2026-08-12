import unittest

from plan14_apoly_check import (
    apoly_report,
    block_controls_independent_report,
    compatibility_graph_independent_report,
    nx,
    sp,
    symbolic_flow_control,
)


class Plan14ApolyTests(unittest.TestCase):
    @unittest.skipUnless(
        nx is not None and sp is not None,
        "optional test runs inside the apoly environment",
    )
    def test_six_flows_are_rebuilt_symbolically(self):
        report = symbolic_flow_control()
        self.assertEqual(report["family_count"], 6)
        self.assertTrue(report["all_coefficientwise_exact"])
        self.assertTrue(report["all_corner_pure"])
        self.assertEqual(report["generic_cap_two_count"], 0)
        self.assertTrue(all(row["exceptional_parameters"] == [-1, 0]
                            for row in report["rows"]))

    @unittest.skipUnless(
        nx is not None and sp is not None,
        "optional test runs inside the apoly environment",
    )
    def test_blocks_use_independent_arithmetic_and_graphs(self):
        report = block_controls_independent_report()
        self.assertEqual(report["status"], "passed")
        self.assertEqual([row["term_count"] for row in report["rows"]], [26, 26])
        self.assertEqual([row["active_cell_count"] for row in report["rows"]],
                         [39, 48])

    @unittest.skipUnless(
        nx is not None and sp is not None,
        "optional test runs inside the apoly environment",
    )
    def test_complete_pair_graph_is_rebuilt_with_networkx(self):
        report = compatibility_graph_independent_report()
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["node_count"], 840)
        self.assertEqual(report["generated_pair_check_count"], 352_380)
        self.assertEqual(report["compatible_pair_count"], 283_433)
        self.assertEqual(report["component_sizes"], [840])
        self.assertEqual(report["exact_boundary_sample_replays"], 96)
        self.assertFalse(report["production_compatibility_module_imported"])

    @unittest.skipUnless(
        nx is not None and sp is not None,
        "optional test runs inside the apoly environment",
    )
    def test_consolidated_report_is_read_only(self):
        report = apoly_report()
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["compatibility_graph"]["status"], "passed")
        self.assertFalse(report["neighbor_repository_writes"])


if __name__ == "__main__":
    unittest.main()
