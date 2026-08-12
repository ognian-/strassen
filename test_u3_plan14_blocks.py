"""Focused exact and adversarial tests for the Plan-14 block controls."""

from __future__ import annotations

from collections import Counter
import unittest

from brent import check_brent, matrix_multiplication_target, mutate_factor_coefficient
from exact_linalg import Z
from plan6_fixtures import block26_u3_fixture
from tensor_scheme import MatrixFormat
from u3_plan14_blocks import (
    Block26Control,
    EXPECTED_SHEARED_PROFILES,
    Plan14BlockError,
    block_controls_report,
    coordinate_block26_control,
    sheared_block26_control,
    verify_block_control,
)


def _unchecked_replace(control: Block26Control, **changes: object) -> Block26Control:
    """Build an adversarial row without invoking the constructor's checker."""

    forged = object.__new__(Block26Control)
    for field in control.__dataclass_fields__:
        object.__setattr__(forged, field, changes.get(field, getattr(control, field)))
    return forged


class Plan14BlockTests(unittest.TestCase):
    def test_coordinate_root_is_reconstructed_from_all_eight_sectors(self) -> None:
        control = coordinate_block26_control()
        inherited = block26_u3_fixture()
        self.assertEqual(control.indices, inherited.indices)
        self.assertEqual(control.decomposition, inherited.decomposition)
        self.assertEqual(control.goal_buckets, (0, 25, 1))
        self.assertEqual(control.spatial_inventory,
                         (("margin", 19), ("pure", 7)))
        self.assertEqual(control.cell_multiplicities, ((1, 27), (2, 12)))
        sectors = Counter(row.sector for row in control.provenance)
        self.assertEqual(len(sectors), 8)
        self.assertEqual(sorted(sectors.values()), [1, 2, 2, 2, 4, 4, 4, 7])
        self.assertTrue(verify_block_control(control))

    def test_sheared_root_hits_every_advertised_exact_calibration(self) -> None:
        control = sheared_block26_control()
        self.assertEqual(control.goal_buckets, (0, 25, 1))
        self.assertEqual(control.profile_inventory, EXPECTED_SHEARED_PROFILES)
        self.assertEqual(control.cell_multiplicities, ((1, 27), (2, 21)))
        self.assertEqual(control.spatial_inventory,
                         (("margin", 19), ("pure", 7)))
        self.assertNotIn("junction", dict(control.spatial_inventory))
        for row in control.provenance:
            if row.dimensions in {(2, 2, 2), (1, 1, 1)}:
                self.assertIsNone(row.shear_axis)
            else:
                self.assertEqual(
                    row.shear_axis,
                    next(axis for axis, size in enumerate(row.dimensions)
                         if size == 2),
                )
        self.assertTrue(verify_block_control(control))

    def test_support_orbit_comparison_is_explicit_and_negative(self) -> None:
        report = block_controls_report()
        self.assertFalse(report["same_declared_support_orbit"])
        self.assertEqual(report["orbit_separation_witness"], "profile_inventory")
        self.assertEqual(report["declared_group"],
                         "(S3^3)_semidirect_S3_order_1296")
        self.assertIn("no junction", report["scientific_interpretation"])

    def test_one_integral_coefficient_mutation_reaches_exact_brent_gate(self) -> None:
        control = sheared_block26_control()
        term = control.decomposition.terms[0]
        factor_index = next(axis for axis, factor in enumerate(term.factors)
                            if any(factor))
        coefficient_index = next(index for index, value
                                 in enumerate(term.factors[factor_index]) if value)
        mutated = mutate_factor_coefficient(
            control.decomposition, 0, factor_index, coefficient_index, 1,
        )
        target = matrix_multiplication_target(MatrixFormat(3, 3, 3), Z)
        self.assertFalse(check_brent(mutated, target).valid)
        forged = _unchecked_replace(control, decomposition=mutated)
        with self.assertRaises(Plan14BlockError):
            verify_block_control(forged)


if __name__ == "__main__":
    unittest.main()
