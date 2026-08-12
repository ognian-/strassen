import unittest

from plan12_apoly_check import (
    literal_root_control,
    nx,
    np,
    sp,
    synthetic_two_sided_control,
)


class Plan12ApolyCheckTests(unittest.TestCase):
    @unittest.skipUnless(
        np is not None and nx is not None and sp is not None,
        "optional test runs inside the apoly environment",
    )
    def test_packed_literal_root_zero_and_exact_overlap_control(self):
        report = literal_root_control(0)
        self.assertEqual(report["root_ordinal"], 0)
        self.assertEqual(report["concrete_core_multiplicity"], 4_784)
        self.assertEqual(report["radius11_enumerator"], [0, 0, 0, 0, 0, 0])
        self.assertEqual(report["radius11_shadow_buffer_incidence_count"], 0)
        self.assertEqual(report["radius11_concrete_incidence_count"], 0)
        self.assertEqual(report["threshold18_minimum_distance"], 13)
        self.assertEqual(report["minimum_witness"]["distance"], 13)
        self.assertEqual(report["networkx_incidence_edges"], 0)
        self.assertEqual(report["networkx_distinct_goal_candidate_pair_edges"], 0)
        overlap = report["sympy_overlap_control"]
        self.assertEqual(overlap["evaluation_at_one"],
                         overlap["compatible_buffer_count"])
        self.assertGreater(overlap["coefficient_count"], 0)

    @unittest.skipUnless(
        np is not None and nx is not None and sp is not None,
        "optional test runs inside the apoly environment",
    )
    def test_synthetic_radius_eleven_is_genuinely_two_sided(self):
        report = synthetic_two_sided_control()
        self.assertEqual(report["residual_weight"], 12)
        self.assertEqual(report["distances"], [11, 11, 13])
        self.assertEqual(report["overlaps"], [4, 4, 3])
        self.assertEqual(report["radius11_incidence_edges"], 2)
        self.assertEqual(report["distinct_goal_candidate_pair_edges"], 1)
        self.assertEqual(report["overlap_coefficient_k4_s7"], 2)
        self.assertTrue(report["two_sided_positive"])


if __name__ == "__main__":
    unittest.main()
