#!/usr/bin/env python3
"""Coordinator and decision tests for the Plan-29 campaign."""

from __future__ import annotations

import unittest

from plan29_fixture_data import PLAN30_RECOMMENDATIONS
from u3_plan29 import decide_plan30, static_manifest


def _focus(*statuses: str) -> dict[str, object]:
    values = list(statuses) or ["context_blocked_relation"]
    return {
        "b478": {"trials": [{"status": values[0]}]},
        "exterior": {"status": values[min(1, len(values) - 1)]},
        "clean": {"status": values[-1]},
    }


class Plan29CoordinatorTests(unittest.TestCase):
    def test_manifest_keeps_plan27_and_neighbor_out_of_scope(self) -> None:
        manifest = static_manifest()
        self.assertEqual(manifest["workers"], 1)
        self.assertIn("resume_plan27", manifest["excluded"])
        self.assertIn("write_poly_complex", manifest["excluded"])
        self.assertEqual(
            manifest["declared_alphabet"]["production_shell"],
            "Plan26_support_only_minimum_overlap",
        )

    def test_strict_improvement_selects_one_oriented_grammar_scope(self) -> None:
        decision = decide_plan30(_focus(
            "strict_operational_improvement", "context_blocked_relation",
        ))
        self.assertEqual(
            decision["recommendation"],
            "plan30_complete_oriented_relation_grammar",
        )
        self.assertTrue(decision["exactly_one_recommendation"])
        self.assertIn(decision["recommendation"], PLAN30_RECOMMENDATIONS)

    def test_complete_route_has_priority_over_resource_exit(self) -> None:
        decision = decide_plan30(_focus(
            "budget_exhausted", "complete_route", "budget_exhausted",
        ))
        self.assertEqual(decision["disposition"], "complete_route")


if __name__ == "__main__":
    unittest.main()
