import unittest

from plan10_apoly_check import check_report, nx, sp


class Plan10ApolyCheckTests(unittest.TestCase):
    @unittest.skipUnless(nx is not None and sp is not None,
                         "optional test runs inside the apoly environment")
    def test_independent_matching_count_and_affine_rank_controls(self):
        report = check_report()
        self.assertEqual(report["environment"], "apoly_read_only")
        self.assertTrue(report["matching_control"]["networkx_feasible"])
        self.assertGreater(report["matching_control"]["solution_count"], 0)
        self.assertEqual(report["coefficient_control"]["completion_partition"],
                         [7, 6])
        self.assertEqual(report["coefficient_control"]["ratio_count"], 21)
        self.assertGreater(
            report["coefficient_control"]["sympy_augmented_rank"],
            report["coefficient_control"]["sympy_rank"],
        )
        self.assertFalse(report["neighbor_repository_writes"])
        self.assertFalse(report["core_solver_dependency_added"])
        self.assertFalse(report["h8_full_mask_started"])


if __name__ == "__main__":
    unittest.main()
