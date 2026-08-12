from dataclasses import replace
import random
import unittest

from u3_anchor import anchored_roots
from u3_j1m6 import problem_from_root
from u3_plan11_core import aggregate_six_port_cores
from u3_plan12_precursor import (
    PLAN12_DISTANCE_BANDS,
    Plan12PrecursorError,
    direct_precursor_buffers,
    indexed_precursor_buffers,
    precursor_overlap_floor,
    precursor_shadows,
    replay_precursor_witness,
    root_buffer_incidence_index,
    root_precursor_report,
    subset_precursor_buffers,
    threshold18_is_complete_for_radius11,
    two_sided_precursor_distances,
)


class Plan12PrecursorTheoremTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.census = aggregate_six_port_cores(0)
        cls.shadows = precursor_shadows(cls.census, verify=False)
        cls.report = root_precursor_report(
            cls.census, verify_routes=False, verify_census=False,
        )
        cls.index = root_buffer_incidence_index(0)

    def test_generic_overlap_floors_and_threshold_completeness(self) -> None:
        expected = {
            8: (0, 2),
            10: (1, 3),
            12: (2, 4),
            14: (3, 5),
            16: (4, 6),
            18: (5, 7),
        }
        for weight, floors in expected.items():
            self.assertEqual(
                (precursor_overlap_floor(weight, 3),
                 precursor_overlap_floor(weight, 7)),
                floors,
            )
            self.assertTrue(threshold18_is_complete_for_radius11(weight))
        self.assertFalse(threshold18_is_complete_for_radius11(20))

    def test_two_sided_support_equation_has_two_radius_eleven_precursors(self) -> None:
        rho = sum(1 << cell for cell in range(12))
        first = sum(1 << cell for cell in (0, 1, 2, 3, 12, 13, 14))
        second = sum(1 << cell for cell in (4, 5, 6, 7, 12, 13, 14))
        flexible = sum(1 << cell for cell in (8, 9, 10, 11))
        self.assertEqual(
            two_sided_precursor_distances(rho, first, second, flexible),
            (11, 11),
        )
        with self.assertRaises(Plan12PrecursorError):
            two_sided_precursor_distances(rho, first, second, flexible ^ 1)

    def test_shadow_quotient_is_lossless(self) -> None:
        self.assertEqual(len(self.shadows), 4_784)
        self.assertEqual(
            sum(len(shadow.sources) for shadow in self.shadows),
            self.census.bucket_count,
        )
        self.assertEqual(
            sum(shadow.multiplicity for shadow in self.shadows),
            self.census.retained_core_count,
        )
        buckets = {
            bucket.bucket_sha256: bucket for bucket in self.census.buckets
        }
        self.assertTrue(all(
            source.bucket_sha256 in buckets
            and source.matches_bucket(buckets[source.bucket_sha256])
            for shadow in self.shadows
            for source in shadow.sources
        ))

    def test_three_literal_query_routes_agree_at_and_beyond_the_gate(self) -> None:
        witness = self.report.minimum_witness
        self.assertIsNotNone(witness)
        for radius in (11, 13):
            indexed = indexed_precursor_buffers(
                self.index, witness.used_goals, witness.rho_mask, radius=radius,
            )
            direct = direct_precursor_buffers(
                self.index, witness.used_goals, witness.rho_mask, radius=radius,
            )
            subset = subset_precursor_buffers(
                self.index, witness.used_goals, witness.rho_mask, radius=radius,
            )
            self.assertEqual(indexed, direct)
            self.assertEqual(indexed, subset)
        self.assertEqual(indexed[0].column, witness.buffer_column)
        self.assertEqual(indexed[0].goal, witness.buffer_goal)

    def test_index_routes_agree_on_deterministic_729_bit_fixtures(self) -> None:
        # A literal retained core supplies six distinct admissible goals;
        # physical port domains themselves contain many goal options.
        used = self.shadows[0].used_goals
        generator = random.Random(12_729)
        for weight in (8, 10, 12, 14, 16, 18):
            cells = generator.sample(range(729), weight)
            rho = sum(1 << cell for cell in cells)
            direct = direct_precursor_buffers(self.index, used, rho)
            self.assertEqual(
                indexed_precursor_buffers(self.index, used, rho), direct,
            )
            self.assertEqual(
                subset_precursor_buffers(self.index, used, rho), direct,
            )

    def test_root_zero_exact_enumerator_histogram_and_witness(self) -> None:
        report = self.report
        self.assertTrue(report.complete_root)
        self.assertTrue(report.radius11_empty)
        self.assertEqual(report.radius11_enumerator, (0,) * 6)
        self.assertEqual(PLAN12_DISTANCE_BANDS, (1, 3, 5, 7, 9, 11))
        self.assertEqual(report.threshold18_minimum_distance, 13)
        self.assertEqual(
            report.distance_histogram,
            (
                (13, 800, 800),
                (15, 59_840, 59_840),
                (17, 102_944, 102_944),
                (19, 3_966_584, 3_966_584),
                (21, 2_637_632, 2_637_632),
                (23, 7_171_984, 7_171_984),
                (25, 3_353_448, 3_353_448),
            ),
        )
        self.assertEqual(report.exact_root_lower_bound, 13)
        self.assertTrue(replay_precursor_witness(report.minimum_witness))

    def test_witness_and_goal_mutations_fail_closed(self) -> None:
        witness = self.report.minimum_witness
        with self.assertRaises(Plan12PrecursorError):
            replace(witness, precursor_mask=witness.precursor_mask ^ 1)
        with self.assertRaises(Plan12PrecursorError):
            replace(witness, buffer_goal=witness.used_goals[0])
        foreign_used = tuple(range(6))
        if foreign_used == witness.used_goals:
            foreign_used = tuple(range(1, 7))
        with self.assertRaises(Plan12PrecursorError):
            indexed_precursor_buffers(
                self.index, foreign_used, witness.rho_mask,
            )


if __name__ == "__main__":
    unittest.main()
