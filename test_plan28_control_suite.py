import unittest

from u3_branch import stable_digest
from u3_plan28_control_suite import phase3_control_suite_report


class Phase3ControlSuiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = phase3_control_suite_report()

    def test_positive_controls_are_exact_and_complete(self) -> None:
        report = self.report
        self.assertTrue(report["complete"])
        self.assertTrue(report["bounded"])
        self.assertFalse(report["opens_plan27_databases"])
        flexible = report["flexible_111_and_absorption"]
        self.assertEqual(flexible["fixture_111_terms"], 27)
        self.assertEqual(flexible["equations_verified"], 729)
        self.assertEqual(flexible["absorption_multiplicities_checked"],
                         [0, 1, 2, 3])
        disjoint = report["disjoint_rectangular_decoders"]
        self.assertEqual(disjoint["embedded_specializations_checked"], 6)
        self.assertEqual(disjoint["concatenated_interface_width"], 1)
        self.assertEqual(disjoint["concatenated_decoder_strength"],
                         "unimodular")
        block = report["block26"]
        self.assertTrue(block["coordinate_specialization_matches"])
        self.assertTrue(block["sheared_specialization_matches"])
        self.assertEqual(block["coordinate_equations_checked"], 729)
        self.assertEqual(block["sheared_equations_checked"], 729)
        self.assertEqual(block["mixed_equations_checked"], 729)
        self.assertEqual(report["positive_729_replay_count"], 4)
        corpus = report["corpus_fixed_teacher"]
        self.assertEqual(corpus["active_slot_count"], 7)
        self.assertEqual(corpus["decoder_strength"], "fixed-point")

    def test_all_five_semantic_mutations_reach_their_gates(self) -> None:
        negative = self.report["negative_mutations"]
        self.assertEqual(negative["mutation_count"], 5)
        self.assertEqual(negative["rejected_count"], 5)
        self.assertTrue(negative["all_rejected"])
        self.assertEqual(
            [row["gate"] for row in negative["rows"]],
            [
                "pivot_identity", "port_orientation", "affine_offset",
                "localization_condition", "physical_cooutput",
            ],
        )
        self.assertTrue(all(row["rejected"] for row in negative["rows"]))
        self.assertTrue(all(row["outer_id_recomputed"]
                            for row in negative["rows"]))

    def test_report_digest_binds_inner_semantics(self) -> None:
        payload = {key: value for key, value in self.report.items()
                   if key != "report_sha256"}
        self.assertEqual(self.report["report_sha256"], stable_digest(payload))
        mutated = dict(payload)
        mutated["positive_729_replay_count"] = 1
        self.assertNotEqual(self.report["report_sha256"], stable_digest(mutated))


if __name__ == "__main__":
    unittest.main()
