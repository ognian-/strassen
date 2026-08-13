#!/usr/bin/env python3
"""Focused authority and steering tests for the Plan-17 coordinator."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest

from u3_plan17 import (
    APOLY_COMMAND,
    Plan17CoordinatorError,
    _decision,
    _frontier_present,
    manifest_report,
)


def reports() -> tuple[dict[str, object], ...]:
    factorization = {
        "status": "complete_no_cross_seed_synergy",
        "cross_seed_synergy_count": 0,
        "frontier": None,
        "portable_template_premise": True,
        "minimal_cut_count": 0,
    }
    composition = {
        "status": "complete_declared_lanes_fixed_core_negative",
        "rank23_presentation_count": 0,
        "frontier": None,
    }
    orbit = {"portable_factorization_class_count": 2}
    return factorization, composition, orbit


class Plan17CoordinatorTests(unittest.TestCase):
    def test_manifest_is_frozen_and_environment_is_read_only(self) -> None:
        row = manifest_report()
        self.assertEqual(row["status"], "frozen_finite_contract")
        self.assertEqual(row["expected"]["transport_readiness_rows"], 480)
        self.assertEqual(row["expected"]["raw_three_seed_cores"], 10_530)
        self.assertFalse(row["apoly"]["neighbor_writes_allowed"])
        self.assertIn("test_plan17_apoly.py", APOLY_COMMAND)

    def test_status_is_producer_free_in_a_fresh_process(self) -> None:
        result = subprocess.run(
            [sys.executable, "-B", "u3_plan17.py", "status"],
            check=True, capture_output=True, text=True,
        )
        row = json.loads(result.stdout)
        self.assertEqual(row["status"], "producer_not_started")
        self.assertFalse(row["producer_started_by_status"])

    def test_hit_has_highest_priority(self) -> None:
        factorization, composition, orbit = reports()
        factorization["cross_seed_synergy_count"] = 4
        factorization["frontier"] = {"state": "next"}
        composition["rank23_presentation_count"] = 1
        self.assertEqual(
            _decision(factorization, composition, orbit),
            "plan18_independent_rank23_validation_and_rigidity",
        )

    def test_synergy_precedes_a_frontier(self) -> None:
        factorization, composition, orbit = reports()
        factorization["cross_seed_synergy_count"] = 1
        factorization["frontier"] = {"state": "next"}
        self.assertEqual(
            _decision(factorization, composition, orbit),
            "plan18_follow_smallest_exact_cross_seed_synergy",
        )

    def test_nested_synergy_and_nested_fiber_cursor_are_observed(self) -> None:
        factorization, composition, orbit = reports()
        factorization.pop("cross_seed_synergy_count")
        factorization["cross_seed"] = {"strict_synergy_count": 1}
        self.assertEqual(
            _decision(factorization, composition, orbit),
            "plan18_follow_smallest_exact_cross_seed_synergy",
        )
        factorization["cross_seed"] = {"strict_synergy_count": 0}
        factorization["fibers"] = {"cursor": {"state": "next"}}
        self.assertEqual(
            _decision(factorization, composition, orbit),
            "plan18_minimum_private_boundary_cover_from_exact_relations",
        )

    def test_inclusive_frontier_suppresses_negative_steering(self) -> None:
        factorization, composition, orbit = reports()
        factorization["first_unvisited"] = {
            "seed": 19_419, "state": "s", "move": "m",
        }
        self.assertTrue(_frontier_present(factorization))
        self.assertEqual(
            _decision(factorization, composition, orbit),
            "plan18_minimum_private_boundary_cover_from_exact_relations",
        )

    def test_portability_failure_precedes_completed_negative_lane(self) -> None:
        factorization, composition, orbit = reports()
        factorization["portable_template_premise"] = False
        self.assertEqual(
            _decision(factorization, composition, orbit),
            "plan18_factor_splitting_invariant_at_first_portability_failure",
        )

    def test_complete_cut_precedes_boundary_normal_forms(self) -> None:
        factorization, composition, orbit = reports()
        factorization["minimal_cut_count"] = 3
        self.assertEqual(
            _decision(factorization, composition, orbit),
            "plan18_smallest_complete_cut_scoped_signing_shell",
        )

    def test_complete_independent_collapse_selects_boundary_normal_forms(self) -> None:
        factorization, composition, orbit = reports()
        self.assertEqual(
            _decision(factorization, composition, orbit),
            "plan18_curvature4_seed_absorption_and_exact_boundary_normal_forms",
        )

    def test_neither_complete_nor_cursor_bound_is_rejected(self) -> None:
        factorization, composition, orbit = reports()
        factorization["status"] = "running"
        with self.assertRaises(Plan17CoordinatorError):
            _decision(factorization, composition, orbit)


if __name__ == "__main__":
    unittest.main()
