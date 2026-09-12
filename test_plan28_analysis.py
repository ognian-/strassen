#!/usr/bin/env python3
"""Focused tests for Plan 28 measurements and its total decision ladder."""

from __future__ import annotations

from types import SimpleNamespace
import unittest

from plan28_analysis_records import Plan28AnalysisRecordError
from u3_plan28_analysis import decide_plan29, measure_plan28


def _outcomes(**updates: object) -> tuple[object, ...]:
    rows = []
    for index in range(75):
        values = {
            "outcome_id": f"o{index:02d}", "disposition": "algebraic_deficiency",
            "interface_width": 1, "strictly_improves_entire_stratum": False,
            "target_on_exceptional_divisor": False,
            "family_wide_cokernel_separator": False,
            "represented_or_improved_count": 0,
        }
        values.update(updates)
        rows.append(SimpleNamespace(**values))
    return tuple(rows)


class Plan28AnalysisTests(unittest.TestCase):
    def _measure(self, outcomes: tuple[object, ...], **values: object):
        defaults = {
            "families": (SimpleNamespace(strength="unimodular", width=1),),
            "outcomes": outcomes, "bridges": (), "replays": (),
            "ambiguities": (),
        }
        defaults.update(values)
        return measure_plan28(**defaults)

    def test_nested_population_is_enforced(self) -> None:
        with self.assertRaisesRegex(Plan28AnalysisRecordError, "nested"):
            from plan28_analysis_records import Plan28Measurements
            Plan28Measurements.create(
                families=0, unit_decoded=0, localized=0, deficient=0,
                minimum_width=None, maximum_width=None, bridges=0,
                source_ready=1, materialized=0, complete_routes=0,
                ambiguity_total=0, ambiguities=0, replay_exhausted=0,
                chart_exhausted=False, exhausted_selectors=0,
                selector_outcomes=0,
                strict_full_strata=0, exceptional_target_hits=0,
                family_separator_count=0, width_exit_count=0,
                useful_compression_count=0,
            )

    def test_incomplete_pilot_is_decision_p(self) -> None:
        outcomes = _outcomes()[:-1]
        measured = self._measure(outcomes)
        decision = decide_plan29(
            measured, outcomes, controls_complete=True,
            decoders_complete=True, checker_complete=True,
        )
        self.assertEqual(decision.code, "P")
        self.assertFalse(decision.complete)

    def test_success_precedence_is_total(self) -> None:
        outcomes = _outcomes(family_wide_cokernel_separator=True)
        bridges = (SimpleNamespace(source_ready=True),)
        replays = (SimpleNamespace(materialized=True, coordinate_success=True),)
        measured = self._measure(outcomes, bridges=bridges, replays=replays)
        decision = decide_plan29(
            measured, outcomes, controls_complete=True,
            decoders_complete=True, checker_complete=True,
        )
        self.assertEqual(decision.code, "A")
        self.assertEqual(decision.recommendation,
                         "plan29_finalize_and_generalize_causal_bridge_route")

    def test_resource_exit_is_unknown_decision_g(self) -> None:
        outcomes = _outcomes(disposition="budget_exhausted")
        measured = self._measure(outcomes)
        decision = decide_plan29(
            measured, outcomes, controls_complete=True,
            decoders_complete=True, checker_complete=True,
        )
        self.assertEqual(decision.code, "G")
        self.assertTrue(decision.complete)
        self.assertIn("unresolved", decision.reason)

    def test_width_and_ambiguity_statistics_use_plan_definitions(self) -> None:
        outcomes = _outcomes(interface_width=1)
        decoders = (
            SimpleNamespace(decoder_strength="unimodular", interface_width=2),
            SimpleNamespace(decoder_strength="localized", interface_width=4),
            SimpleNamespace(decoder_strength="fixed-point", interface_width=0),
        )
        ambiguities = (
            SimpleNamespace(classification="order_only"),
            SimpleNamespace(classification="provenance_alias"),
            SimpleNamespace(classification="nontrivial_critical_pair"),
        )
        measured = self._measure(
            outcomes, families=(object(), object(), object()),
            decoders=decoders, ambiguities=ambiguities,
        )
        self.assertEqual(dict(measured.vector)["W"], 2)
        self.assertEqual(measured.minimum_width, 2)
        self.assertEqual(measured.maximum_width, 4)
        self.assertEqual(measured.ambiguity_total, 3)
        self.assertEqual(dict(measured.vector)["L"], 1)

    def test_partial_compression_routes_to_shell_extension(self) -> None:
        outcomes = _outcomes(represented_or_improved_count=1)
        measured = self._measure(outcomes)
        decision = decide_plan29(
            measured, outcomes, controls_complete=True,
            decoders_complete=True, checker_complete=True,
        )
        self.assertEqual(decision.code, "C")
        self.assertIn("partial compression", decision.reason)

    def test_parser_and_replay_resource_exits_route_to_g(self) -> None:
        outcomes = _outcomes()
        chart_measurement = self._measure(
            outcomes, chart=SimpleNamespace(budget_exhausted=True),
        )
        self.assertEqual(decide_plan29(
            chart_measurement, outcomes, controls_complete=True,
            decoders_complete=True, checker_complete=True,
        ).code, "G")

        bridge = SimpleNamespace(source_ready=True)
        replay = SimpleNamespace(
            materialized=False, coordinate_success=False,
            branch_exhausted=True,
        )
        replay_measurement = self._measure(
            outcomes, bridges=(bridge,), replays=(replay,),
        )
        self.assertEqual(decide_plan29(
            replay_measurement, outcomes, controls_complete=True,
            decoders_complete=True, checker_complete=True,
        ).code, "G")

    def test_exterior_complete_nonapplicable_row_is_not_s(self) -> None:
        outcomes = _outcomes()
        bridge = SimpleNamespace(source_ready=True, applicable=False)
        measured = self._measure(outcomes, bridges=(bridge,))
        self.assertEqual(measured.source_ready, 0)
        self.assertEqual(dict(measured.vector)["S"], 0)

    def test_unhelpful_complete_pilot_is_h(self) -> None:
        outcomes = _outcomes()
        measured = self._measure(outcomes)
        decision = decide_plan29(
            measured, outcomes, controls_complete=True,
            decoders_complete=True, checker_complete=True,
        )
        self.assertEqual(decision.code, "H")
        self.assertTrue(decision.to_data()["exactly_one_recommendation"])


if __name__ == "__main__":
    unittest.main()
