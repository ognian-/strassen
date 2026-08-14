#!/usr/bin/env python3
"""Focused tests for Plan 21's post-hit-only symmetry gate."""

from __future__ import annotations

import unittest

from u3_plan21_orbits import Plan21OrbitError, compile_post_hit_orbit


class Plan21OrbitTests(unittest.TestCase):
    def test_no_hit_runs_no_symmetry_work(self) -> None:
        row = compile_post_hit_orbit()
        self.assertEqual(row.status, "not_run_no_passing_constructor")
        self.assertFalse(row.literal_representative_passed)
        self.assertEqual(row.h_root_order, 0)
        self.assertEqual(row.images, ())
        self.assertEqual(row.to_data()["orbit_size"], 0)

    def test_positive_candidate_requires_callbacks(self) -> None:
        candidate = type("Passing", (), {"strict_old_v_repair": True})()
        with self.assertRaisesRegex(Plan21OrbitError, "transform and replay"):
            compile_post_hit_orbit(candidate)

    def test_nonrepair_cannot_trigger_saturation(self) -> None:
        candidate = type("Inert", (), {"strict_old_v_repair": False})()
        with self.assertRaisesRegex(Plan21OrbitError, "strict repair"):
            compile_post_hit_orbit(
                candidate, transform=lambda row, action: row,
                replay=lambda row, action: None,  # type: ignore[arg-type]
            )


if __name__ == "__main__":
    unittest.main()
