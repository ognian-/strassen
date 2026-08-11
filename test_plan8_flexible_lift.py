from dataclasses import replace
from fractions import Fraction
import unittest

from brent import check_brent, matrix_multiplication_target
from exact_linalg import Q
from tensor_scheme import MatrixFormat
from u3_compiler import compile_columns
import u3_flexible_lift as flexible
from u3_flexible_lift import (
    FLEXIBLE_PROFILES,
    FlexibleLiftError,
    all_flexible_lift,
    split_nonzero,
    verify_flexible_lift,
)
from u3_results import gate_candidate
from u3_search_check import DIRTY_EXPORT_FIXTURE


class FlexibleScalarTests(unittest.TestCase):
    def test_nonzero_splitter_covers_boundary_cases(self) -> None:
        self.assertEqual(split_nonzero(0, 0), ())
        with self.assertRaises(FlexibleLiftError):
            split_nonzero(1, 0)
        self.assertEqual(split_nonzero(Fraction(1, 2), 1), (Fraction(1, 2),))
        with self.assertRaises(FlexibleLiftError):
            split_nonzero(0, 1)
        self.assertEqual(split_nonzero(0, 2), (Fraction(1), Fraction(-1)))
        self.assertEqual(split_nonzero(1, 2), (Fraction(2), Fraction(-1)))
        self.assertEqual(
            split_nonzero(2, 3), (Fraction(2), Fraction(1), Fraction(-1))
        )
        values = split_nonzero(-1, 3)
        self.assertTrue(all(values))
        self.assertEqual(sum(values), -1)

    def test_each_flexible_axis_factors_unequal_rational_values(self) -> None:
        records = compile_columns()
        for profile in sorted(FLEXIBLE_PROFILES):
            record = next(item for item in records if item.profile == profile)
            assigned = {
                cell: Fraction(position + 1, position + 2)
                for position, cell in enumerate(record.box_cells)
            }
            term = flexible._flexible_term(record, assigned)
            actual = {
                (coordinate[0] * 9 + coordinate[1]) * 9 + coordinate[2]: value
                for coordinate, value in term.iter_expanded_entries()
            }
            self.assertEqual(actual, assigned)


class FlexibleLiftTests(unittest.TestCase):
    def test_dirty_fixture_gets_exact_unit_lift_and_candidate_gate(self) -> None:
        result = all_flexible_lift(DIRTY_EXPORT_FIXTURE)
        self.assertEqual(result.decomposition.slot_count, 30)
        self.assertTrue(result.unit_coefficients)
        self.assertEqual(len(result.occurrence_values), 33)
        check = check_brent(
            result.decomposition,
            matrix_multiplication_target(MatrixFormat(3, 3, 3), Q),
        )
        self.assertTrue(check.valid)
        gate = gate_candidate(DIRTY_EXPORT_FIXTURE)
        self.assertEqual(
            gate.record["realization_gate"]["status"],
            "verified_dirty_flexible_realization",
        )
        self.assertIsNotNone(gate.exact_realization)

    def test_nonlinear_term_is_delegated_without_a_known_point(self) -> None:
        index = next(record.index for record in compile_columns()
                     if record.profile not in FLEXIBLE_PROFILES)
        with self.assertRaises(FlexibleLiftError):
            all_flexible_lift((index,))

    def test_verifier_rejects_partition_and_occurrence_mutations(self) -> None:
        result = all_flexible_lift(DIRTY_EXPORT_FIXTURE)
        with self.assertRaises(FlexibleLiftError):
            replace(result, known_indices=result.indices)
        first = result.occurrence_values[0]
        mutated_occurrences = tuple(sorted(
            ((first[0], first[1], -first[2]),) + result.occurrence_values[1:]
        ))
        mutated = replace(result, occurrence_values=mutated_occurrences)
        self.assertNotEqual(mutated.lift_sha256, result.lift_sha256)
        with self.assertRaises(FlexibleLiftError):
            verify_flexible_lift(
                mutated,
                requested_indices=DIRTY_EXPORT_FIXTURE,
                known_terms={},
            )
        with self.assertRaises(FlexibleLiftError):
            verify_flexible_lift(
                result,
                requested_indices=DIRTY_EXPORT_FIXTURE[:-1],
                known_terms={},
            )


if __name__ == "__main__":
    unittest.main()
