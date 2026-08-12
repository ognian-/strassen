import unittest

from plan13_apoly_check import (
    complete_literal_root_control,
    literal_core_control,
    nx,
    np,
    radius_threshold_theorem_report,
    sp,
    synthetic_two_sided_control,
)


class Plan13ApolyCheckTests(unittest.TestCase):
    @unittest.skipUnless(
        np is not None and nx is not None and sp is not None,
        "optional test runs inside the apoly environment",
    )
    def test_symbolic_radius_threshold_and_pair_capacity(self):
        report = radius_threshold_theorem_report()
        self.assertTrue(report["threshold16_complete_for_radius10"])
        self.assertTrue(report["diagnostic_threshold18_complete_for_radius12"])
        self.assertEqual(report["pair_size_ceilings"], {
            "2+2": 8, "2+6": 12, "6+6": 16,
        })
        self.assertIsNone(report["overlap_floor_table"]["14:2"])
        self.assertEqual(report["overlap_floor_table"]["16:6"], 6)

    @unittest.skipUnless(
        np is not None and nx is not None and sp is not None,
        "optional test runs inside the apoly environment",
    )
    def test_two_real_literal_cores_use_packed_graph_and_polynomial_routes(self):
        for root in (0, 300):
            with self.subTest(root=root):
                report = literal_core_control(root, 0, 0)
                self.assertEqual(report["root_ordinal"], root)
                self.assertGreater(report["eligible_option_count"], 0)
                self.assertEqual(
                    report["networkx_incidence_edges"],
                    report["radius10_incidence_count"],
                )
                self.assertEqual(
                    report["sympy_evaluation_at_one"],
                    report["eligible_option_count"],
                )
                self.assertEqual(len(report["control_sha256"]), 64)

    @unittest.skipUnless(
        np is not None and nx is not None and sp is not None,
        "optional test runs inside the apoly environment",
    )
    def test_complete_real_roots_rebuild_threshold16_and_radius10(self):
        root0 = complete_literal_root_control(0)
        self.assertEqual(root0["retained_core_count"], 3_200)
        self.assertEqual(root0["oriented_concrete_count"], 19_200)
        self.assertEqual(root0["residual_weight_histogram"], [
            [12, 48], [16, 3_152],
        ])
        self.assertEqual(root0["radius10_incidence_count"], 0)
        self.assertEqual(root0["networkx_incidence_edges"], 0)
        self.assertEqual(root0["networkx_distinct_goal_pair_edges"], 0)
        self.assertIsNone(root0["first_radius10_witness"])
        self.assertEqual(
            root0["visited_leaf_count"]
            + root0["permanent_pruned_core_count"],
            root0["processed_core_count"],
        )
        polynomial = root0["first_sympy_polynomial_control"]
        self.assertEqual(polynomial["evaluation_at_one"],
                         polynomial["option_count"])

        root300 = complete_literal_root_control(300)
        self.assertEqual(root300["retained_core_count"], 0)
        self.assertEqual(root300["oriented_concrete_count"], 0)
        self.assertEqual(root300["radius10_incidence_count"], 0)
        self.assertEqual(root300["residual_weight_histogram"], [])

    @unittest.skipUnless(
        np is not None and nx is not None and sp is not None,
        "optional test runs inside the apoly environment",
    )
    def test_synthetic_control_is_genuinely_two_sided_and_flexible(self):
        report = synthetic_two_sided_control()
        self.assertEqual(report["distances"], [6, 6, 10, 6])
        self.assertEqual(report["overlaps"], [2, 4, 2, 2])
        self.assertEqual(report["flexible_rhs_weight"], 4)
        self.assertTrue(report["equal_mask_distinct_goal_retained"])
        self.assertTrue(report["two_sided_positive"])


if __name__ == "__main__":
    unittest.main()
