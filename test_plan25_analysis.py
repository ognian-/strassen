#!/usr/bin/env python3
"""Focused tests for Plan 25's semantic frontier and P--F ladder."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace
import unittest

from u3_plan25_analysis import (
    PLAN26_RECOMMENDATIONS, compile_analysis_atlas, decide_plan26,
    typed_co_minimal_frontier,
)


ROOT = SimpleNamespace(
    consumer_operation_id="consumer",
    chart_operation_id="chart",
    mode="R_then_X",
)


def _row(**changes):
    values = dict(
        root=ROOT, service_id="service", seam="before_first_pair_step",
        status="failed", typed_effect=("effect",),
        cost7=(1, 0, 0, 0, 0, 0, 0),
        failure_class="source", failure_charge=("source", "T"),
        effect_compatible=True, algebraic_complement=False,
        exact_witness_restored=False, directed_lineage_valid=False,
        nonowner_context_tail_repair_valid=False,
        inherited_owner_tuple_equal=False, excess_owners=(),
        presentation_kind="expanded_exceptional", alias_class="not_alias",
        paired_collapsed=None,
    )
    values.update(changes)
    return SimpleNamespace(**values)


class Plan25AnalysisTests(unittest.TestCase):
    def test_frontier_compares_only_an_exact_semantic_fiber(self):
        cheap = _row(cost7=(1, 0, 0, 0, 0, 0, 0))
        expensive = _row(cost7=(1, 2, 0, 0, 0, 0, 0))
        other_charge = _row(
            cost7=(1, 3, 0, 0, 0, 0, 0),
            failure_charge=("source", "R2"),
        )
        self.assertEqual(
            typed_co_minimal_frontier((expensive, other_charge, cheap)),
            (other_charge, cheap),
        )

    def test_missing_type_is_incomparable(self):
        unknown = _row(typed_effect=None, cost7=())
        self.assertIn(unknown, typed_co_minimal_frontier((_row(), unknown)))

    def test_decision_priority_p_then_a(self):
        successful = _row(
            status="coordinate", failure_class=None, failure_charge=None,
            exact_witness_restored=True, directed_lineage_valid=True,
            nonowner_context_tail_repair_valid=True,
            inherited_owner_tuple_equal=True,
        )
        self.assertEqual(
            decide_plan26((successful,), complete=False).code, "P",
        )
        self.assertEqual(
            decide_plan26((successful,), complete=True).code, "A",
        )

    def test_known_k4_owner_shadow_cannot_trigger_b(self):
        collapsed = SimpleNamespace(
            root=ROOT, service_id=None, seam="collapsed:identity",
            status="failed", typed_effect=("k4",),
            cost7=(0, 0, 1, 0, 0, 0, 0), failure_class="source",
            failure_charge=("source", "R2"), effect_compatible=True,
            algebraic_complement=True, coordinate_success=False,
            classification="known_k4_collapsed",
        )
        expanded = _row(
            failure_class="owner", failure_charge=("owner", "formal"),
            exact_witness_restored=True, directed_lineage_valid=True,
            nonowner_context_tail_repair_valid=True,
            excess_owners=("formal",), alias_class="known_k4_expanded",
            paired_collapsed=collapsed,
        )
        decision = decide_plan26((expanded, collapsed), complete=True)
        self.assertEqual(decision.code, "E")
        self.assertIn(collapsed, decision.retained)

    def test_c_requires_one_restoration_and_only_continuation_failures(self):
        continuation = _row(
            failure_class="repair", failure_charge=("repair", "Q"),
            exact_witness_restored=True, directed_lineage_valid=True,
        )
        self.assertEqual(
            decide_plan26((continuation,), complete=True).code, "C",
        )
        suffix_without_restoration = _row(
            service_id="service-two", failure_class="suffix",
            failure_charge=("suffix", "R1"),
        )
        self.assertEqual(
            decide_plan26(
                (continuation, suffix_without_restoration), complete=True,
            ).code,
            "C",
        )

    def test_d_requires_universal_noncausal_frontier(self):
        noncausal = _row(
            failure_class="lineage", failure_charge=("lineage", "m"),
            algebraic_complement=True,
        )
        self.assertEqual(
            decide_plan26((noncausal,), complete=True).code, "D",
        )

    def test_e_is_universal_over_one_exact_charge(self):
        first = _row()
        tied = _row(service_id="service-two")
        self.assertEqual(
            decide_plan26((first, tied), complete=True).code, "E",
        )
        mixed = _row(
            failure_class="collision",
            failure_charge=("collision", 61843),
        )
        self.assertEqual(
            decide_plan26((first, mixed), complete=True).code, "F",
        )
        circular = _row(
            failure_class="circular",
            failure_charge=("circular", "inverse-k4"),
        )
        self.assertEqual(
            decide_plan26((circular,), complete=True).code, "F",
        )

    def test_f_has_exactly_one_bounded_recommendation(self):
        decision = decide_plan26((
            _row(),
            _row(
                failure_class="repair", failure_charge=("repair", "Q"),
                exact_witness_restored=True, directed_lineage_valid=True,
            ),
        ), complete=True)
        self.assertEqual(decision.code, "F")
        self.assertEqual(decision.recommendation, PLAN26_RECOMMENDATIONS["F"])
        self.assertIn("Ground the fixed d602 formal boundary",
                      decision.recommendation)
        self.assertIn("collapsed native K4 face", decision.recommendation)

    def test_analysis_uses_logical_coverage_not_attempt_count(self):
        atlas = SimpleNamespace(
            coverage_tuple=(36, 2_151, 1_330_929, 1_333_116),
            complete=True, scientific_outcomes=(_row(),),
        )
        analysis = compile_analysis_atlas(atlas)
        self.assertEqual(analysis.coverage[-1], 1_333_116)
        self.assertEqual(analysis.decision.code, "E")
        self.assertEqual(
            analysis.to_data()["coverage"]["ready_logical_pairs"], 2_151,
        )


if __name__ == "__main__":
    unittest.main()
