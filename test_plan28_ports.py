from fractions import Fraction
from types import SimpleNamespace
import unittest

from plan28_port_records import RationalFunction, SparsePolynomial
from u3_compiler import compile_columns
from u3_plan14_molecules import open_seed_molecules
from u3_plan18_cover import witness_from_rank_one
from u3_plan28_ports import (
    find_profile_column, fixed_molecule_family, fixed_service_family,
    term_torus_family, verify_port_family,
)
from u3_search import decomposition_from_indices
from exact_linalg import Z


class SparsePolynomialTests(unittest.TestCase):
    def test_canonical_exact_arithmetic_and_serialization(self) -> None:
        x = SparsePolynomial.variable(2, 0)
        y = SparsePolynomial.variable(2, 1)
        value = (x + y) * (x - y)
        self.assertEqual(value.evaluate((3, 2)), 5)
        self.assertEqual(value.dependencies, (0, 1))
        self.assertEqual(
            value.to_data()["terms"],
            [[[0, 2], [-1, 1]], [[2, 0], [1, 1]]],
        )
        quotient = RationalFunction(x * y, x)
        self.assertEqual(quotient.evaluate((3, 5)), 5)
        with self.assertRaisesRegex(Exception, "pole"):
            quotient.evaluate((0, 5))


class TermTorusTests(unittest.TestCase):
    def test_true_111_211_and_221_gauge_slices(self) -> None:
        for profile, point, occurrences in (
            ("111", (2,), 1),
            ("211", (2, 3), 2),
            ("221", (2, 3, 5), 4),
        ):
            family = term_torus_family(find_profile_column(profile))
            self.assertTrue(verify_port_family(family))
            self.assertEqual(family.support_profile, profile)
            self.assertIsNone(family.matrix_format_word)
            self.assertEqual(len(family.parameter_names), len(point))
            self.assertEqual(len(family.tagged_occurrences()), occurrences)
            self.assertTrue(family.gauge_slice.contains(point))
            term = family.specialize_terms(point, require_exact_stratum=True)[0]
            masks = tuple(sum(1 << index for index, value in enumerate(factor)
                              if value) for factor in term.factors)
            self.assertEqual(
                masks,
                compile_columns()[family.terms[0].dictionary_column].factor_support_masks,
            )

    def test_221_fourth_occurrence_is_the_segre_closure(self) -> None:
        family = term_torus_family(find_profile_column("221"))
        a = SparsePolynomial.variable(3, 0)
        self.assertEqual(family.gauge_slice.localization_divisors, (a,))
        self.assertTrue(family.gauge_slice.requires_localization)
        self.assertEqual(
            family.to_data()["gauge_slice"]["localization_divisors"],
            [a.to_data()],
        )
        values = sorted(function.evaluate((2, 3, 5))
                        for function in family.tagged_occurrences().values())
        self.assertEqual(values, sorted((
            Fraction(2), Fraction(3), Fraction(5), Fraction(15, 2),
        )))
        self.assertFalse(family.gauge_slice.contains((0, 3, 5)))
        with self.assertRaisesRegex(Exception, "exact-support"):
            family.specialize_terms((0, 3, 5), require_exact_stratum=True)

    def test_fixed_delta_one_molecule_replays_its_open_boundary(self) -> None:
        molecule = open_seed_molecules()[0]
        family = fixed_molecule_family(molecule)
        self.assertEqual(family.family_kind, "delta1_fixed_point")
        self.assertTrue(verify_port_family(family))
        self.assertEqual(len(family.terms), 3)

    def test_zero_parameter_service_adapter_uses_literal_sides(self) -> None:
        column = find_profile_column("111")
        term = decomposition_from_indices((column,), ring=Z).terms[0]
        witness = witness_from_rank_one(column, term)
        operation = SimpleNamespace(
            operation_id="real-literal-identity-control",
            required_terms=(witness,), produced_terms=(witness,),
        )
        service = SimpleNamespace(service_id="service-control", operation=operation)
        family = fixed_service_family(service)
        self.assertEqual(family.parameter_names, ())
        self.assertTrue(verify_port_family(family))
        self.assertEqual(family.aggregate_entries(), {})

    def test_payload_digest_changes_on_inner_semantic_change(self) -> None:
        left = term_torus_family(find_profile_column("111"))
        right = term_torus_family(find_profile_column("211"))
        self.assertNotEqual(left.family_sha256, right.family_sha256)
        self.assertEqual(left.to_data()["family_sha256"], left.family_sha256)


if __name__ == "__main__":
    unittest.main()
