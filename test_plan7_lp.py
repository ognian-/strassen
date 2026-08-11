"""Exact conditional-LP kill-switch regression."""

from __future__ import annotations

from fractions import Fraction
import unittest

from u3_lp_killswitch import run_lp_kill_switch, verify_palindromic_enumerator


class LPKillSwitchTests(unittest.TestCase):
    def test_u2_counter_witness_survives_palindromy_and_stops_lane(self) -> None:
        result = run_lp_kill_switch()
        self.assertTrue(result.palindromy_verified)
        self.assertTrue(result.low_mass_r2_positive)
        self.assertGreaterEqual(
            Fraction(result.low_mass_r2_numerator,
                     result.low_mass_r2_denominator),
            1,
        )
        self.assertTrue(result.witness_survives)
        self.assertFalse(result.u3_lp_constructed)
        self.assertEqual(
            result.lane_status,
            "stopped_outer_relaxation_remains_underdetermined",
        )

    def test_palindromy_checker_rejects_an_asymmetric_exact_enumerator(self) -> None:
        verify_palindromic_enumerator((Fraction(0), Fraction(2), Fraction(0)), 2)
        with self.assertRaisesRegex(ValueError, "violates exact palindromy"):
            verify_palindromic_enumerator(
                (Fraction(0), Fraction(1), Fraction(2), Fraction(0)), 3
            )


if __name__ == "__main__":
    unittest.main()
