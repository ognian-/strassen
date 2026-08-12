"""Exact independent C x Z conservation tests for Plan 11."""

from __future__ import annotations

import unittest

from u3_h8_projection import (
    EXPECTED_H8_AGGREGATES,
    EXPECTED_H8_TWO_BUFFER_BY_SPECIAL_PROFILE,
)
from u3_plan11_conservation import (
    EXPECTED_CZ_TOTAL,
    EXPECTED_PROJECTED_SIGNATURE_COUNT,
    all_root_cz_conservation_report,
    literal_root_cz_conservation,
    projected_root_cz_conservation,
)


class Plan11CZConservationTests(unittest.TestCase):
    def test_all_root_signature_contraction_reproduces_every_marginal(self):
        report = all_root_cz_conservation_report()
        self.assertEqual(report["root_count"], 7_633)
        self.assertEqual(report["representative_count"], 653)
        self.assertEqual(report["projected_signature_count"],
                         EXPECTED_PROJECTED_SIGNATURE_COUNT)
        self.assertEqual(tuple(report["two_buffer_by_nu222"]),
                         EXPECTED_H8_AGGREGATES["two_buffer_by_nu222"])
        self.assertEqual(
            tuple(report["two_buffer_by_zero_profile_multiset"]),
            EXPECTED_H8_TWO_BUFFER_BY_SPECIAL_PROFILE,
        )
        self.assertEqual(report["two_buffer_augmentation"], EXPECTED_CZ_TOTAL)
        self.assertEqual(report["conservation_sha256"],
                         "deabe0fa9e65a25122b236b9f7e158ae6fdff4c5fc2bbde66a94cbe7ed6f12ec")
        self.assertFalse(report["full_mask_support_claimed"])
        self.assertFalse(report["repeated_port_h8_started"])

    def test_literal_root0_C_and_Z_factors_equal_the_independent_role_DP(self):
        literal = literal_root_cz_conservation(0)
        projected = projected_root_cz_conservation(0)
        self.assertEqual(literal.core_population, 131_628_224)
        self.assertEqual(literal.core_state_count, 8_740)
        self.assertEqual(literal.pair_factor_query_count, 183_540)
        self.assertEqual(literal.total, 747_794_237_256_512)
        self.assertEqual(literal.two_buffer_by_nu222,
                         projected.two_buffer_by_nu222)
        self.assertEqual(literal.two_buffer_by_zero_profile_multiset,
                         projected.two_buffer_by_zero_profile_multiset)


if __name__ == "__main__":
    unittest.main()
