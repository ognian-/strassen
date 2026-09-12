from dataclasses import replace
from fractions import Fraction
from pathlib import Path
import unittest

from exact_linalg import Q
from plan28_port_records import SymbolicRankOneTerm
from u3_plan28_controls import (
    EXPECTED_PIVOT_CELLS, NONCORNER_NONSCALE_SECTORS,
    block26_control_report, block26_shear_family, corpus_fixed_point_control,
    rectangular_sector_family, specialization_by_column,
    verify_specialization,
)
from u3_plan28_decoder import scalar_decoder
from u3_plan14_blocks import coordinate_block26_control, sheared_block26_control


class RectangularControlTests(unittest.TestCase):
    def test_each_real_rectangular_sector_has_its_tagged_unit_pivot(self) -> None:
        expected_formats = {"221", "212", "211", "122", "121", "112"}
        seen = set()
        for sector in NONCORNER_NONSCALE_SECTORS:
            family = rectangular_sector_family(sector)
            seen.add(family.matrix_format_word)
            self.assertIsNone(family.support_profile)
            self.assertTrue(verify_specialization(family, (-2,)))
            self.assertTrue(verify_specialization(family, (0,)))
            self.assertTrue(verify_specialization(family, (1,)))
            decoder = scalar_decoder(family)
            self.assertEqual(
                decoder.blocks[0].visible_rows[0][0][0].cell,
                EXPECTED_PIVOT_CELLS[sector],
            )
        self.assertEqual(seen, expected_formats)

    def test_block_family_hits_both_fixtures_and_a_mixed_point(self) -> None:
        family = block26_shear_family()
        self.assertEqual(
            specialization_by_column(family, (0,) * 6),
            {column: term.base_change(Q) for column, term in zip(
                coordinate_block26_control().indices,
                coordinate_block26_control().decomposition.terms,
            )},
        )

    def test_complete_block_control_report(self) -> None:
        report = block26_control_report()
        self.assertEqual(report["slot_count"], 26)
        self.assertEqual(report["scalar_pivot_cells"], [263, 459, 479, 519, 539, 709])
        self.assertTrue(report["coordinate_specialization_matches"])
        self.assertTrue(report["sheared_specialization_matches"])
        self.assertTrue(report["tagged_parameters_recovered"])
        self.assertEqual(report["mixed_equations_checked"], 729)
        self.assertEqual(report["minimum_decoder_width"], 1)
        self.assertEqual(report["interface_width"], 2)
        self.assertEqual(report["decoder_strength"], "unimodular")
        self.assertEqual(report["observational_byproducts"], [])
        self.assertEqual(report["physical_cooutput_slots"], [])

    def test_support_wall_is_not_mislabelled_as_generic_exact_support(self) -> None:
        family = block26_shear_family()
        with self.assertRaisesRegex(Exception, "exact-support"):
            family.specialize_terms((0,) * 6, require_exact_stratum=True)
        self.assertEqual(len(specialization_by_column(family, (0,) * 6)), 26)
        self.assertEqual(len(specialization_by_column(family, (1,) * 6)), 26)

    def test_physical_cooutput_and_orientation_mutations_change_endpoint(self) -> None:
        family = block26_shear_family()
        source = family.terms[0]
        extra = SymbolicRankOneTerm(
            source.slot_id + ":physical-cooutput", source.factors, None,
        )
        physical = replace(
            family,
            terms=family.terms + (extra,),
            oriented_slots=family.oriented_slots + ((extra.slot_id, 1),),
            physical_cooutput_slots=(extra.slot_id,),
        )
        self.assertFalse(physical.verify_symbolic_sum())
        flipped = replace(
            family,
            oriented_slots=((family.oriented_slots[0][0], -1),)
            + family.oriented_slots[1:],
        )
        self.assertFalse(flipped.verify_symbolic_sum())

    @unittest.skipUnless(Path("/tmp/n3-cache").is_dir(),
                         "checksum-bound external corpus cache is absent")
    def test_real_corpus_fixed_point_teacher(self) -> None:
        control = corpus_fixed_point_control()
        self.assertEqual(control["entry_id"], "courtois-bard-hulme")
        self.assertEqual(control["corner_ordinal"], 20)
        self.assertEqual(control["active_slot_count"], 7)
        self.assertEqual((control["pure_slot_count"], control["leaking_slot_count"]),
                         (2, 5))
        self.assertEqual(control["decoder_strength"], "fixed-point")
        self.assertTrue(control["family"].verify_symbolic_sum())


if __name__ == "__main__":
    unittest.main()
