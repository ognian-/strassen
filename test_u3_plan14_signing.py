import unittest

from u3_plan14_signing import signing_closure_report


class Plan14SigningClosureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = signing_closure_report()

    def test_every_missing_image_has_an_existing_support_atom(self):
        report = self.report
        self.assertEqual(report["status"], "complete")
        self.assertEqual(report["action_attempt_count"], 144)
        self.assertEqual(report["present_exact_image_attempt_count"], 40)
        self.assertEqual(report["missing_exact_image_attempt_count"], 104)
        self.assertEqual(report["distinct_missing_exact_presentation_count"], 72)
        self.assertEqual(report["underlying_support_atom_found_attempt_count"], 104)
        self.assertEqual(report["distinct_underlying_embedded_support_atom_count"], 72)
        self.assertFalse(report["new_support_atoms_needed_for_stabilizer_saturation"])
        self.assertEqual(
            report["missing_image_with_support_only_external_orientation_count"],
            24,
        )
        self.assertEqual(
            report["missing_image_with_support_only_orientation_forgotten_count"],
            72,
        )
        self.assertEqual(report["relevant_support_only_endpoint_role_histogram"], {
            "seed_target": 72,
        })
        self.assertEqual(report["relevant_support_only_atom_profile_histogram"], {
            "222/222/222": 72,
        })

    def test_missing_images_require_alternate_exact_signings(self):
        report = self.report
        self.assertEqual(report["selected_lift_exact_hit_count"], 0)
        self.assertEqual(
            report["selected_lift_hit_up_to_global_reversal_count"], 0,
        )
        self.assertEqual(report["distinct_underlying_local_u2_atom_count"], 36)
        self.assertEqual(report["relevant_signing_fibre_histogram"], {
            "variables_12/rank_7/nullity_5": 36,
        })
        self.assertEqual(report["exact_signings_per_relevant_support_atom"], 32)
        self.assertEqual(report["exact_signings_mod_global_reversal"], 16)
        self.assertEqual(report["coherent_saturation_embedded_support_atom_count"], 96)
        self.assertEqual(report["coherent_saturation_orbit_count"], 16)
        self.assertEqual(report["coherent_saturation_orbit_size_histogram"], {6: 16})
        self.assertEqual(report["coherent_section_agreement_with_current_certificate"], {
            "agree": 24, "different": 72,
        })
        self.assertEqual(report["coherent_section_equivariance_checks"], 576)
        self.assertEqual(report["coherent_section_equivariance_violations"], 0)
        self.assertEqual(report["coherent_local_lift_class_count"], 48)
        self.assertEqual(
            report["coherent_local_lift_classes_per_u2_atom_histogram"],
            {1: 36, 2: 6},
        )
        self.assertEqual(report["current_certificate_local_class_status"], {
            "absent": 30, "present": 12,
        })
        self.assertEqual(
            report["minimum_nondestructive_alternative_local_lift_class_additions"],
            36,
        )
        self.assertFalse(report["single_universal_lift_per_u2_atom_suffices"])
        self.assertFalse(report["full_relevant_signing_fibres_enumerated"])
        self.assertFalse(report["entry_morphism_claimed"])


if __name__ == "__main__":
    unittest.main()
