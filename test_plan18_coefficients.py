"""Focused exact tests for the Plan-18 coefficient and cursor lane."""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
import unittest
from unittest.mock import patch

from exact_linalg import Z
from plan14_records import flatten_tensor_entries
from plan17_records import TermWitness
from plan6_fixtures import block26_u3_fixture
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_anchor import spatial_class
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_flexible_lift import (
    FLEXIBLE_PROFILES, FlexibleLiftError, flexible_lift,
)
from u3_plan18_coefficients import (
    CoefficientCursor, CoefficientDiscoveryPoint, FixedLocusAnalysis,
    FixedLocusCell, NonlinearFiberHandoff, TargetCoefficientPoint,
    Plan18CoefficientError,
    _analysis_payload, _target_id,
    analyze_fixed_locus,
    attempt_coefficient_closure,
    coefficient_campaign,
    coefficient_request,
    nonlinear_fiber_handoff,
    verify_target_point,
)


def _witness(column: int, term: RankOneTerm) -> TermWitness:
    record = compile_columns()[column]
    factors = tuple(tuple(int(value) for value in factor)
                    for factor in term.factors)
    integral = RankOneTerm(
        MatrixFormat(3, 3, 3).tensor_space(Z), factors,
    )
    entries = flatten_tensor_entries(integral.expand())
    place = spatial_class(record)
    flexible = record.profile in FLEXIBLE_PROFILES
    payload = {
        "schema": "plan17_literal_term_witness_v1",
        "column": column,
        "entries": [list(row) for row in entries],
        "factors": [list(row) for row in factors],
        "spatial_class": place,
        "profile": record.profile,
        "flexible": flexible,
    }
    return TermWitness(
        column, entries, factors, place, record.profile, flexible,
        stable_digest(payload),
    )


def _block_discovery(identity: str = "block26") -> CoefficientDiscoveryPoint:
    fixture = block26_u3_fixture()
    terms = tuple(sorted(
        (_witness(column, term) for column, term in zip(
            fixture.indices, fixture.decomposition.terms,
        )), key=lambda row: row.term_key,
    ))
    return CoefficientDiscoveryPoint(
        identity, terms, f"{identity}-rooted-context",
    )


def _mutated_nonlinear_discovery() -> CoefficientDiscoveryPoint:
    source = _block_discovery("scaled-nonlinear")
    position = next(index for index, term in enumerate(source.terms)
                    if not term.flexible)
    old = source.terms[position]
    factors = list(old.factors)
    factors[0] = tuple(2 * value for value in factors[0])
    changed = _witness(old.column, RankOneTerm(
        MatrixFormat(3, 3, 3).tensor_space(Z), tuple(factors),
    ))
    terms = list(source.terms)
    terms[position] = changed
    return CoefficientDiscoveryPoint(
        source.discovery_id, tuple(sorted(terms, key=lambda row: row.term_key)),
        source.rooted_context_id,
    )


def _different_support_target(request: object) -> TargetCoefficientPoint:
    records = compile_columns()
    singleton_by_cell = {
        row.box_cells[0]: row.index for row in records if row.profile == "111"
    }
    root = set(request.discovery.support_indices)
    edge = next(
        row for row in records
        if row.profile in {"112", "121", "211"} and row.index not in root
        and all(singleton_by_cell[cell] not in root for cell in row.box_cells)
    )
    support = tuple(sorted(
        root | {edge.index}
        | {singleton_by_cell[cell] for cell in edge.box_cells}
    ))
    lift = flexible_lift(support, known_terms=request.known_term_map)
    return TargetCoefficientPoint(
        _target_id(request, lift), request.request_id,
        request.discovery.discovery_id, request.discovery.rooted_context_id,
        lift.indices, lift.known_indices, lift.flexible_indices, lift,
    )


class Plan18CoefficientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.discovery = _block_discovery()
        cls.analysis = analyze_fixed_locus(cls.discovery)
        cls.request = coefficient_request(cls.discovery, maximum_weight=26)

    def test_full_residual_trace_and_all_nonlinear_binding(self) -> None:
        self.assertEqual(len(self.analysis.residual_trace), 729)
        self.assertFalse(self.analysis.v_cells)
        self.assertFalse(self.analysis.u0_cells)
        self.assertFalse(self.analysis.u1_cells)
        self.assertTrue(self.analysis.fixed_locus_feasible)
        expected = tuple(term.column for term in self.discovery.terms
                         if not term.flexible)
        self.assertEqual(self.request.known_indices, tuple(sorted(expected)))
        self.assertEqual(len(self.request.known_terms), len(expected))
        with self.assertRaisesRegex(
            Plan18CoefficientError, "omitted a surviving nonlinear",
        ):
            replace(
                self.request,
                known_indices=self.request.known_indices[1:],
                known_terms=self.request.known_terms[1:],
            )
        with self.assertRaisesRegex(Plan18CoefficientError, "digest"):
            replace(self.analysis, analysis_id="0" * 64)
        with self.assertRaisesRegex(Plan18CoefficientError, "digest"):
            replace(self.request, request_id="0" * 64)

    def test_result_bears_lift_and_distinct_target_record(self) -> None:
        row = attempt_coefficient_closure(self.request)
        self.assertEqual(row.status, "exact_rational_closure")
        self.assertIsNotNone(row.target_point)
        target = row.target_point
        assert target is not None
        self.assertIsNot(target, self.discovery)
        self.assertEqual(target.equations_verified, 729)
        self.assertEqual(target.support_indices,
                         self.discovery.support_indices)
        self.assertEqual(target.lift.equations_verified, 729)
        self.assertIs(verify_target_point(target, self.request), target)
        self.assertFalse(target.to_data()["discovery_point_reused_as_target"])
        with self.assertRaisesRegex(Plan18CoefficientError, "digest"):
            replace(target, target_point_id="0" * 64)

    def test_target_cannot_change_requested_support_partition_or_weight(self) -> None:
        target = _different_support_target(self.request)
        self.assertNotEqual(target.support_indices,
                            self.request.discovery.support_indices)
        self.assertGreater(len(target.support_indices),
                           self.request.maximum_weight)
        with self.assertRaisesRegex(Plan18CoefficientError,
                                    "coefficient request"):
            verify_target_point(target, self.request)

        disposition = attempt_coefficient_closure(self.request)
        with self.assertRaisesRegex(Plan18CoefficientError, "target point"):
            replace(disposition, discovery_id="another-discovery")

    def test_u_defect_requires_nonlinear_handoff(self) -> None:
        discovery = _mutated_nonlinear_discovery()
        analysis = analyze_fixed_locus(discovery)
        self.assertFalse(analysis.v_cells)
        self.assertTrue(analysis.u0_cells or analysis.u1_cells)
        with self.assertRaisesRegex(Plan18CoefficientError, "U0/U1"):
            coefficient_request(discovery, maximum_weight=26)
        handoff = nonlinear_fiber_handoff(discovery, analysis)
        self.assertFalse(handoff.to_data()["chart_unsat_claimed"])
        self.assertEqual(handoff.residual_equation_count, 729)
        self.assertEqual(
            handoff.first_failed_condition[1],
            min(analysis.u0_cells + analysis.u1_cells),
        )
        with self.assertRaisesRegex(Plan18CoefficientError, "digest"):
            replace(handoff, handoff_id="0" * 64)

        cell = analysis.u0_cells[0]
        old = analysis.residual_trace[cell]
        nonlinear_sum = old.nonlinear_sum + 1
        if Fraction(old.target) - nonlinear_sum == 0:
            nonlinear_sum += 1
        changed = FixedLocusCell(
            old.cell, old.target, nonlinear_sum,
            Fraction(old.target) - nonlinear_sum,
            old.flexible_multiplicity, "u0",
        )
        trace = list(analysis.residual_trace)
        trace[cell] = changed
        trace_tuple = tuple(trace)
        payload = _analysis_payload(
            analysis.discovery_id, analysis.support_indices,
            analysis.nonlinear_indices, analysis.flexible_indices,
            analysis.v_cells, analysis.u0_cells, analysis.u1_cells,
            trace_tuple,
        )
        forged = FixedLocusAnalysis(
            analysis.discovery_id, analysis.support_indices,
            analysis.nonlinear_indices, analysis.flexible_indices,
            trace_tuple, analysis.v_cells, analysis.u0_cells,
            analysis.u1_cells, stable_digest(payload),
        )
        with self.assertRaisesRegex(Plan18CoefficientError,
                                    "does not replay"):
            replace(handoff, analysis=forged)
        with self.assertRaisesRegex(Plan18CoefficientError,
                                    "tangent or Segre"):
            replace(
                handoff,
                raw_factor_variable_count=(
                    handoff.raw_factor_variable_count + 1
                ),
            )
        moved_context = replace(
            discovery, rooted_context_id="different-rooted-context",
        )
        with self.assertRaisesRegex(Plan18CoefficientError, "digest"):
            replace(handoff, discovery=moved_context)

    def test_elementary_support_defect_never_reaches_coefficient_lane(self) -> None:
        discovery = CoefficientDiscoveryPoint(
            "one-term", (self.discovery.terms[0],), "one-term-root",
        )
        self.assertTrue(analyze_fixed_locus(discovery).v_cells)
        with self.assertRaisesRegex(Plan18CoefficientError,
                                    "elementary support defect"):
            coefficient_request(discovery)
        with self.assertRaisesRegex(Plan18CoefficientError,
                                    "elementary support defects"):
            nonlinear_fiber_handoff(discovery)

    def test_iff_failure_is_input_drift_not_scientific_negative(self) -> None:
        with patch(
            "u3_plan18_coefficients.flexible_lift",
            side_effect=FlexibleLiftError("synthetic drift"),
        ):
            row = attempt_coefficient_closure(self.request)
        self.assertEqual(row.status, "input_drift")
        self.assertIsNone(row.target_point)
        self.assertFalse(row.to_data()["fixed_point_negative_claimed"])

    def test_cursor_is_inclusive_literal_prefix_and_split_resumes(self) -> None:
        second = coefficient_request(
            _block_discovery("block26-second"), maximum_weight=26,
        )
        requests = (self.request, second)
        full = coefficient_campaign(requests, maximum_queries=2)
        first = coefficient_campaign(requests, maximum_queries=1)
        self.assertFalse(first.complete)
        cursor = first.cursor
        assert cursor is not None
        self.assertEqual(cursor.processed_request_ids,
                         cursor.ordered_request_ids[:1])
        self.assertEqual(cursor.next_request_id,
                         cursor.ordered_request_ids[1])
        resumed = coefficient_campaign(
            requests, maximum_queries=1, resume_cursor=cursor,
            processed_prefix_dispositions=first.dispositions,
        )
        self.assertTrue(resumed.complete)
        split_ids = tuple(row.target_point.target_point_id
                          for row in first.dispositions + resumed.dispositions
                          if row.target_point is not None)
        full_ids = tuple(row.target_point.target_point_id
                         for row in full.dispositions
                         if row.target_point is not None)
        self.assertEqual(split_ids, full_ids)

        with self.assertRaises(Plan18CoefficientError):
            replace(cursor, processed_request_ids=())
        with self.assertRaisesRegex(Plan18CoefficientError, "resume cursor"):
            coefficient_campaign(
                (second,), maximum_queries=1,
                resume_cursor=CoefficientCursor(
                    cursor.convention, cursor.ordered_request_ids,
                    cursor.processed_request_ids, cursor.next_index,
                    cursor.next_request_id, cursor.processed_prefix_sha256,
                    cursor.request_order_sha256,
                    cursor.processed_disposition_sha256,
                ),
                processed_prefix_dispositions=first.dispositions,
            )

        with self.assertRaisesRegex(Plan18CoefficientError, "resume cursor"):
            coefficient_campaign(
                requests, maximum_queries=1, resume_cursor=cursor,
            )

    def test_zero_cap_names_first_unvisited_request(self) -> None:
        campaign = coefficient_campaign((self.request,), maximum_queries=0)
        self.assertFalse(campaign.complete)
        assert campaign.cursor is not None
        self.assertEqual(campaign.cursor.next_index, 0)
        self.assertEqual(campaign.cursor.processed_request_ids, ())
        self.assertEqual(campaign.cursor.next_request_id,
                         self.request.request_id)


if __name__ == "__main__":
    unittest.main()
