"""Focused decision and residual tests for Plan 26."""

from __future__ import annotations

import unittest
from types import SimpleNamespace

from u3_plan26_analysis import (
    Plan26AnalysisError, co_minimal_residuals, compile_analysis_atlas,
    decide_plan27,
)


class Plan26AnalysisTests(unittest.TestCase):
    def test_total_ladder(self) -> None:
        cases = (
            ({"I": 1, "E": 1, "S": 1, "M": 1, "K": 1, "Z": 1}, "A"),
            ({"I": 1, "E": 1, "S": 1, "M": 1, "K": 1, "Z": 0}, "B"),
            ({"I": 1, "E": 1, "S": 1, "M": 1, "K": 0, "Z": 0}, "C"),
            ({"I": 1, "E": 1, "S": 1, "M": 0, "K": 0, "Z": 0}, "D"),
            ({"I": 1, "E": 1, "S": 0, "M": 0, "K": 0, "Z": 0}, "E"),
            ({"I": 1, "E": 0, "S": 0, "M": 0, "K": 0, "Z": 0}, "F"),
        )
        for populations, expected in cases:
            with self.subTest(expected):
                self.assertEqual(
                    decide_plan27(populations, complete=True).code, expected,
                )
        populations = {"I": 1, "E": 1, "S": 1, "M": 1, "K": 1, "Z": 1}
        self.assertEqual(decide_plan27(populations, complete=False).code, "P")

    def test_unexplained_zero_incidence_is_handoff_failure(self) -> None:
        zero = {name: 0 for name in ("I", "E", "S", "M", "K", "Z")}
        with self.assertRaisesRegex(Plan26AnalysisError, "incidence vanished"):
            decide_plan27(zero, complete=True)
        self.assertEqual(decide_plan27(
            zero, complete=True, handoff_expected_incidence=False,
        ).code, "G")

    def test_typed_route_counts_need_not_be_cardinally_nested(self) -> None:
        self.assertEqual(decide_plan27(
            {"I": 1, "E": 1, "S": 1, "M": 1, "K": 1, "Z": 12},
            complete=True,
        ).code, "A")

    def test_frontier_preserves_ties_and_drops_dominated_rows(self) -> None:
        rows = tuple(SimpleNamespace(
            replay_id=name, first_failure="K", residual={"r": 1}, cost=cost,
        ) for name, cost in (("a", (1, 2)), ("b", (1, 2)), ("c", (2, 3))))
        self.assertEqual(
            {row.replay_id for row in co_minimal_residuals(rows)}, {"a", "b"},
        )

    def test_compile_uses_separate_nested_populations(self) -> None:
        rows = (
            SimpleNamespace(replay_id="s", source_ready=True,
                            materialized=False, k4_committed=False,
                            coordinate_success=False, first_failure="M"),
        )
        atlas = compile_analysis_atlas(
            SimpleNamespace(incident_supports=(1,), exact_toward_target=(2,),
                            complete=True),
            SimpleNamespace(complete=True),
            SimpleNamespace(replays=rows, complete=True),
        )
        self.assertEqual(dict(atlas.populations), {
            "I": 1, "E": 1, "S": 1, "M": 0, "K": 0, "Z": 0,
        })
        self.assertEqual(atlas.decision.code, "D")


if __name__ == "__main__":
    unittest.main()
