from collections import Counter
from dataclasses import replace
import os
import unittest

from u3_anchor import anchored_roots, flexible_margin_domains, spatial_class
from u3_compiler import compile_columns
from u3_margin_core import (
    EXPECTED_MASK_PREIMAGE_SHA256,
    EXPECTED_PROJECTED_INPUT_SHA256,
    EXPECTED_SPECTRUM_ATLAS_SHA256,
    EXPECTED_STRUCTURAL_SUMMARY_SHA256,
    EXPECTED_WITNESS_SHA256,
    ExactMaskPreimage,
    MarginChoice,
    MarginCoreError,
    WidenedMarginDomain,
    all_root_port_spectra,
    independent_two_route_report,
    low_seed_domain_incidence_report,
    phase1_margin_core_report,
    root_port_spectrum,
    root_structural_summary,
    widened_domain_report,
    widened_margin_domains,
)


RUN_EXTENDED = os.environ.get("PLAN9_EXTENDED") == "1"


class Plan9MarginCoreTests(unittest.TestCase):
    def test_widened_domains_are_literal_margin_supersets(self) -> None:
        records = compile_columns()
        domains = widened_margin_domains()
        flexible = flexible_margin_domains()
        self.assertEqual(len(domains), 19)
        self.assertEqual(
            Counter(len(domain.choices) for domain in domains.values()),
            Counter({535: 12, 599: 7}),
        )
        for goal, domain in domains.items():
            self.assertEqual(
                tuple(choice.column for choice in domain.flexible_choices),
                flexible[goal],
            )
            flattened = []
            for preimage in domain.mask_preimages:
                flattened.extend(preimage.columns)
                for column in preimage.columns:
                    self.assertEqual(
                        records[column].expansion_mask,
                        (1 << goal) ^ preimage.junk_mask,
                    )
            self.assertEqual(
                tuple(sorted(flattened)),
                tuple(choice.column for choice in domain.choices),
            )
            self.assertTrue(all(
                spatial_class(records[choice.column]) == "margin"
                for choice in domain.choices
            ))

    def test_domain_audit_and_low_seed_incidence(self) -> None:
        report = widened_domain_report()
        self.assertEqual(report["goal_layer_histogram"], {1: 12, 2: 6, 3: 1})
        self.assertEqual(report["junk_size_histogram"], {
            0: 19, 1: 456, 3: 3366, 7: 6772,
        })
        self.assertEqual(report["preimage_multiplicity_histogram"], {1: 10613})
        self.assertEqual(report["distinct_exact_mask_count"], 10613)
        self.assertEqual(report["flexible_choice_count"], 475)
        self.assertEqual(report["nonlinear_choice_count"], 10138)
        self.assertTrue(report["flexible_subset_equal_plan8"])
        self.assertEqual(report["junction_choice_count"], 0)
        self.assertEqual(
            report["exact_mask_preimage_sha256"],
            EXPECTED_MASK_PREIMAGE_SHA256,
        )
        self.assertEqual(report["profile_inventory_by_layer"][1], {
            "111": 12, "112": 96, "121": 96, "122": 688,
            "211": 96, "212": 688, "221": 688, "222": 4056,
        })

        incidence = low_seed_domain_incidence_report()
        self.assertEqual(incidence["low_seed_count"], 45)
        self.assertEqual(incidence["distinct_boundary_cell_count"], 90)
        self.assertTrue(incidence["all_low_seeds_touched"])
        self.assertTrue(incidence["all_boundary_cells_touched"])
        self.assertEqual(
            incidence["option_edge_arity_histogram"], {0: 462471, 1: 15114}
        )
        self.assertEqual(incidence["root_eligible"]["multiport_violations"], 0)
        self.assertEqual(
            incidence["root_eligible"]["nonzero_incidence_count"], 3834
        )

    def test_one_root_exact_spectrum_witness_and_structure(self) -> None:
        spectrum = root_port_spectrum(anchored_roots()[0])
        self.assertEqual(spectrum.edge_ordinals, (0, 35, 70))
        self.assertEqual(spectrum.boundary_cells, (47, 101, 217, 225, 239, 479))
        self.assertEqual((spectrum.h_min, spectrum.min_nu222), (6, 0))
        self.assertEqual(spectrum.witness_data(), [
            [0, 35, 70],
            [
                [47, 374, 24551],
                [101, 462, 41739],
                [217, 492, 55326],
                [225, 502, 55680],
                [239, 512, 56021],
                [479, 600, 82557],
            ],
        ])
        self.assertEqual(spectrum.coefficient(6, 0), 292968750000)
        self.assertEqual(len(spectrum.terms), 84)
        summary = root_structural_summary(spectrum)
        self.assertEqual(summary.full_mask_label_count, 646)
        self.assertEqual(summary.full_mask_component_count, 1)
        self.assertEqual(summary.projected_transversal_count, 131628224)
        self.assertEqual(summary.predicted_width_band, (26, 27))

    def test_records_reject_lossy_preimage_mutation(self) -> None:
        domain = next(iter(widened_margin_domains().values()))
        with self.assertRaises(MarginCoreError):
            replace(domain, mask_preimages=domain.mask_preimages[1:])

        # The schema itself remains lossless if a future dictionary really
        # does acquire collisions: every concrete column stays in the fiber.
        duplicate = WidenedMarginDomain(
            domain.goal,
            domain.layer,
            (
                MarginChoice(0, "111", 0, (), 0),
                MarginChoice(1, "111", 0, (), 0),
            ),
            (ExactMaskPreimage(0, (0, 1)),),
        )
        self.assertEqual(duplicate.mask_preimages[0].columns, (0, 1))
        with self.assertRaises(MarginCoreError):
            replace(duplicate, mask_preimages=(ExactMaskPreimage(0, (0,)),))

    @unittest.skipUnless(
        RUN_EXTENDED,
        "set PLAN9_EXTENDED=1 for the complete 7,633-root/two-route replay",
    )
    def test_extended_all_root_phase1_gate(self) -> None:
        spectra = all_root_port_spectra()
        self.assertEqual(len(spectra), 7633)
        self.assertEqual(Counter(item.h_min for item in spectra), {6: 7633})
        self.assertEqual(Counter(item.min_nu222 for item in spectra), {
            0: 7369, 1: 240, 2: 24,
        })
        report = phase1_margin_core_report()
        self.assertEqual(report["root_goal_rows"], 99229)
        self.assertEqual(
            report["nonzero_root_column_port_incidences"], 1517550
        )
        self.assertEqual(report["multiport_violations"], 0)
        self.assertEqual(report["h_min_histogram"], {6: 7633})
        self.assertEqual(report["projected_input_sha256"],
                         EXPECTED_PROJECTED_INPUT_SHA256)
        self.assertEqual(report["canonical_witness_sha256"],
                         EXPECTED_WITNESS_SHA256)
        self.assertEqual(report["exact_spectrum_type_count"], 241)
        self.assertEqual(report["exact_spectrum_atlas_sha256"],
                         EXPECTED_SPECTRUM_ATLAS_SHA256)
        self.assertEqual(
            report["root_structural_summaries"][
                "full_mask_component_count_histogram"
            ],
            {1: 7633},
        )
        self.assertEqual(
            report["root_structural_summaries"][
                "projected_transversal_population_minimum"
            ],
            31474080,
        )
        self.assertEqual(
            report["root_structural_summaries"][
                "projected_transversal_population_maximum"
            ],
            2302094912,
        )
        self.assertEqual(
            report["root_structural_summaries"]["summary_sha256"],
            EXPECTED_STRUCTURAL_SUMMARY_SHA256,
        )
        independent = independent_two_route_report()
        self.assertEqual(independent["root_count"], 7633)
        self.assertTrue(independent["all_projected_rows_equal"])
        self.assertTrue(independent["all_witnesses_equal"])
        self.assertTrue(independent["all_packed_spectra_equal"])


if __name__ == "__main__":
    unittest.main()
