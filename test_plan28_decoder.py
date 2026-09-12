from dataclasses import replace
from fractions import Fraction
import unittest

from plan28_port_records import PivotBlock, RationalFunction
from u3_plan28_controls import block26_shear_family, rectangular_sector_family
from u3_plan28_decoder import (
    Plan28DecoderError, aggregate_dependencies, aggregate_erases_decoder,
    decode_observation, grouped_two_block, scalar_decoder,
    tagged_observation, verify_decoder,
)
from u3_plan28_ports import find_profile_column, term_torus_family


class CausalDecoderTests(unittest.TestCase):
    def test_term_tori_round_trip_and_grouped_real_block(self) -> None:
        for profile, point in (
            ("111", (2,)), ("211", (2, 3)), ("221", (2, 3, 5)),
        ):
            family = term_torus_family(find_profile_column(profile))
            scalar = scalar_decoder(family)
            observation = tagged_observation(family, point)
            self.assertEqual(
                decode_observation(family, scalar, observation),
                tuple(map(Fraction, point)),
            )
            self.assertEqual(
                scalar.decoder_strength,
                "localized" if profile == "221" else "unimodular",
            )
            if len(point) >= 2:
                grouped = grouped_two_block(family, scalar)
                self.assertEqual(grouped.interface_width, 2)
                self.assertEqual(grouped.minimum_width, 1)
                self.assertTrue(grouped.blocks[0].scalar_refinable)
                self.assertEqual(
                    grouped.decoder_strength,
                    "localized" if profile == "221" else "unimodular",
                )
                self.assertEqual(
                    decode_observation(family, grouped, observation),
                    tuple(map(Fraction, point)),
                )

    def test_localized_decoder_rejects_exceptional_divisor(self) -> None:
        family = term_torus_family(find_profile_column("221"))
        decoder = scalar_decoder(family)
        exceptional_point = tuple(map(Fraction, (0, 3, 5)))
        # The decoder pivots themselves are regular at a=0 even though the
        # reconstructed fourth factor coefficient c/a is not.  Feed exactly
        # those visible values to ensure the post-recovery localization gate,
        # rather than RationalFunction.evaluate, is what rejects the point.
        observation = {}
        for block in decoder.blocks:
            self.assertEqual(len(block.visible_rows), 1)
            self.assertEqual(len(block.visible_rows[0]), 1)
            address, observation_coefficient = block.visible_rows[0][0]
            visible = block.corrections[0].evaluate(exceptional_point)
            visible += sum(
                coefficient * exceptional_point[parameter]
                for coefficient, parameter in zip(
                    block.matrix[0], block.parameter_indices,
                )
            )
            observation[address] = visible / observation_coefficient
        with self.assertRaisesRegex(
            Plan28DecoderError, "localization exceptional divisor",
        ):
            decode_observation(family, decoder, observation)

        open_point = (Fraction(2), Fraction(3), Fraction(5))
        self.assertEqual(
            decode_observation(
                family, decoder, tagged_observation(family, open_point),
            ), open_point,
        )

    def test_fixed_boundary_transition_is_not_a_localized_torus_claim(self) -> None:
        family = rectangular_sector_family((0, 0, 1))
        decoder = scalar_decoder(family)
        self.assertFalse(family.gauge_slice.localization_divisors)
        self.assertEqual(
            decode_observation(family, decoder, tagged_observation(family, (0,))),
            (Fraction(0),),
        )

    def test_full_block_tagged_decoder_and_aggregate_rank_loss(self) -> None:
        family = block26_shear_family()
        point = (-2, -1, 1, 2, 3, -3)
        decoder = scalar_decoder(family)
        self.assertEqual(
            decode_observation(family, decoder, tagged_observation(family, point)),
            tuple(map(Fraction, point)),
        )
        self.assertTrue(aggregate_erases_decoder(family))
        self.assertEqual(aggregate_dependencies(family), ())
        self.assertEqual(family.observational_byproducts, ())
        self.assertEqual(family.physical_cooutput_slots, ())

    def test_pivot_sign_mutation_reaches_identity_gate(self) -> None:
        family = block26_shear_family()
        decoder = scalar_decoder(family)
        first = decoder.blocks[0]
        bad = replace(first, matrix=((Fraction(1),),))
        mutated = replace(decoder, blocks=(bad,) + decoder.blocks[1:])
        with self.assertRaisesRegex(Plan28DecoderError, "identity"):
            verify_decoder(family, mutated)

    def test_port_orientation_mutation_reaches_identity_gate(self) -> None:
        family = block26_shear_family()
        decoder = scalar_decoder(family)
        first = decoder.blocks[0]
        address, coefficient = first.visible_rows[0][0]
        bad = replace(first, visible_rows=((((address, -coefficient),)),))
        mutated = replace(decoder, blocks=(bad,) + decoder.blocks[1:])
        with self.assertRaisesRegex(Plan28DecoderError, "identity"):
            verify_decoder(family, mutated)

    def test_affine_offset_mutation_reaches_identity_gate(self) -> None:
        family = block26_shear_family()
        decoder = scalar_decoder(family)
        first = decoder.blocks[0]
        bad = replace(first, corrections=(RationalFunction.constant(6, 1),))
        mutated = replace(decoder, blocks=(bad,) + decoder.blocks[1:])
        with self.assertRaisesRegex(Plan28DecoderError, "identity"):
            verify_decoder(family, mutated)

    def test_missing_literal_port_is_rejected(self) -> None:
        family = block26_shear_family()
        decoder = scalar_decoder(family)
        observation = dict(tagged_observation(family, (1,) * 6))
        del observation[decoder.blocks[0].visible_rows[0][0][0]]
        with self.assertRaisesRegex(Plan28DecoderError, "omits"):
            decode_observation(family, decoder, observation)

    def test_decoder_serialization_binds_blocks(self) -> None:
        decoder = grouped_two_block(
            block26_shear_family(), scalar_decoder(block26_shear_family()),
        )
        data = decoder.to_data()
        self.assertEqual(data["interface_width"], 2)
        self.assertEqual(data["minimum_width"], 1)
        self.assertEqual(data["decoder_strength"], "unimodular")
        self.assertEqual(data["decoder_sha256"], decoder.decoder_sha256)


if __name__ == "__main__":
    unittest.main()
