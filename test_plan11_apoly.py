import unittest

from plan11_apoly_check import check_report, nx, sp
from u3_j1m8_factors import EXPECTED_ROOT0_PAIR_FACTOR_SHA256


class Plan11ApolyCheckTests(unittest.TestCase):
    @unittest.skipUnless(nx is not None and sp is not None,
                         "optional test runs inside the apoly environment")
    def test_independent_pair_matching_and_eight_plus_five_controls(self):
        report = check_report()
        self.assertEqual(report["environment"], "apoly_read_only")
        self.assertTrue(
            report["five_flexible_matching_control"]["networkx_feasible"]
        )
        self.assertGreater(
            report["five_flexible_matching_control"]["solution_count"], 0
        )
        self.assertGreater(report["pair_graph_control"]["edge_count"], 0)
        self.assertEqual(report["pair_graph_control"]["pair_only_sha256"],
                         EXPECTED_ROOT0_PAIR_FACTOR_SHA256)
        self.assertEqual(report["coefficient_control"]["completion_partition"],
                         [8, 5])
        self.assertEqual(report["coefficient_control"]["ratio_count"], 24)
        self.assertGreater(
            report["coefficient_control"]["sympy_augmented_rank"],
            report["coefficient_control"]["sympy_rank"],
        )
        self.assertEqual(report["claimed_rational_positives"], 0)
        self.assertFalse(report["neighbor_repository_writes"])
        self.assertFalse(report["environment_mutations"])
        self.assertFalse(report["core_solver_dependency_added"])
        self.assertFalse(report["repeated_port_h8_started"])


if __name__ == "__main__":
    unittest.main()
