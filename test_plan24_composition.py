#!/usr/bin/env python3
"""Focused exact-composition and inverse-control tests for Plan 24."""

from __future__ import annotations

from collections import Counter
import unittest

from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from plan24_fixture_data import INVERSE_R1_CONSUMER_OPERATION_ID
from plan24_records import (
    ChartLeafResource,
    ChartResourceContext,
    PairCell,
    SuffixOperandRow,
    literal_witness_counter,
)
from u3_branch import stable_digest
from u3_plan24_composition import (
    Plan24CompositionError,
    _atomic_slot,
    compile_composition_atlas,
)


def _identifier(label: str) -> str:
    return stable_digest({"plan24-atomic-test": label})


def _fake_witness(
    label: str, entries: tuple[tuple[int, int], ...], *, column: int,
    factor_signs: tuple[int, int, int] = (1, 1, 1),
) -> TermWitness:
    """Make a typed shell so these tests exercise only Plan-24 composition."""

    row = object.__new__(TermWitness)
    object.__setattr__(row, "column", column)
    object.__setattr__(row, "entries", entries)
    object.__setattr__(row, "factors", tuple(
        (sign,) + (0,) * 8 for sign in factor_signs
    ))
    object.__setattr__(row, "spatial_class", "synthetic")
    object.__setattr__(row, "profile", "synthetic")
    object.__setattr__(row, "flexible", False)
    object.__setattr__(row, "term_sha256", _identifier(f"witness:{label}"))
    return row


def _canonical(values: tuple[TermWitness, ...]) -> tuple[TermWitness, ...]:
    return tuple(sorted(values, key=lambda row: (
        row.term_key, full_witness_class_id(row), row.term_sha256,
    )))


def _resources(label: str) -> ChartResourceContext:
    resource_id = f"resource:{label}"
    leaf = ChartLeafResource.create(
        presentation_id=_identifier(f"presentation:{label}"),
        orientation=1,
        goal_pair=(1, 2),
        active_columns=(1,),
        resource_ids=(resource_id,),
        source_context_id=_identifier(f"source-context:{label}"),
        effect="consume_once",
    )
    return ChartResourceContext.create(
        chart_item_id=_identifier(f"chart-item:{label}"),
        leaves=(leaf,),
        remaining_resource_ids=(resource_id,),
        used_resource_ids=(),
        transaction_status="available",
    )


def _operand(
    label: str, kind: str, required: tuple[TermWitness, ...],
    produced: tuple[TermWitness, ...],
) -> SuffixOperandRow:
    required = _canonical(required)
    produced = _canonical(produced)
    return SuffixOperandRow.create(
        operation_id=_identifier(f"operation:{label}"),
        operand_kind=kind,
        required_terms=required,
        produced_terms=produced,
        distinguished_required_class_id=full_witness_class_id(required[0]),
        orientation=1,
        chart_resources=_resources(label) if kind == "X_chart" else None,
        provenance_ids=(),
    )


def _pair(
    consumer: SuffixOperandRow, chart: SuffixOperandRow,
) -> PairCell:
    return PairCell.create(
        consumer_row_id=consumer.row_id,
        chart_row_id=chart.row_id,
        shared_prerequisite_counts=(),
        chart_feeds_consumer_counts=(),
        consumer_feeds_chart_counts=(),
        forced_order="none",
        shared_unique_input_class_ids=(),
        collision_columns=(),
        repair_facing_witness_ids=(),
        resource_interaction="chart_only",
        baseline_r_then_x_missing=(),
        baseline_x_then_r_missing=(),
    )


class Plan24AtomicMatchingTests(unittest.TestCase):
    def slot(
        self, consumer: SuffixOperandRow, chart: SuffixOperandRow,
    ):
        return _atomic_slot(_pair(consumer, chart), consumer, chart)

    def test_same_operation_pass_through_cannot_cancel_itself(self) -> None:
        a = _fake_witness("self-a", ((10, 1),), column=10)
        b = _fake_witness("self-b", ((11, 1),), column=11)
        slot = self.slot(
            _operand("self-consumer", "R1_consumer", (a,), (a,)),
            _operand("self-chart", "X_chart", (b,), (b,)),
        )
        self.assertEqual(len(slot.variants), 1)
        self.assertEqual(slot.variants[0].cancellation_edges, ())
        self.assertEqual(literal_witness_counter(slot.external_required_terms),
                         literal_witness_counter((a, b)))
        self.assertEqual(literal_witness_counter(slot.external_produced_terms),
                         literal_witness_counter((a, b)))

    def test_same_side_exact_opposites_are_legal(self) -> None:
        positive = _fake_witness("opposite-positive", ((20, 1),), column=20)
        negative = _fake_witness("opposite-negative", ((20, -1),), column=20,
                                 factor_signs=(-1, 1, 1))
        boundary = _fake_witness("opposite-boundary", ((21, 1),), column=21)
        slot = self.slot(
            _operand(
                "opposite-consumer", "R1_consumer",
                (positive, negative), (positive, negative),
            ),
            _operand("opposite-chart", "X_chart", (boundary,), (boundary,)),
        )
        edges = slot.variants[0].cancellation_edges
        self.assertEqual(len(edges), 2)
        self.assertEqual({edge.kind for edge in edges}, {"same_side_opposite"})
        self.assertEqual(slot.external_required_terms, (boundary,))
        self.assertEqual(slot.external_produced_terms, (boundary,))

    def test_same_column_nonopposites_remain_external(self) -> None:
        one = _fake_witness("nonopposite-one", ((30, 1),), column=30)
        two = _fake_witness("nonopposite-two", ((30, 2),), column=30)
        boundary = _fake_witness("nonopposite-boundary", ((31, 1),), column=31)
        slot = self.slot(
            _operand(
                "nonopposite-consumer", "R1_consumer",
                (one, two), (one, two),
            ),
            _operand("nonopposite-chart", "X_chart", (boundary,), (boundary,)),
        )
        self.assertEqual(slot.variants[0].cancellation_edges, ())
        self.assertEqual(len(slot.external_required_terms), 3)
        self.assertEqual(len(slot.external_produced_terms), 3)

    def test_repeated_occurrences_enumerate_every_maximum_matching(self) -> None:
        a = _fake_witness("multiplicity-a", ((40, 1),), column=40)
        b = _fake_witness("multiplicity-b", ((40, 1),), column=41)
        doubled = _fake_witness("multiplicity-double", ((40, 2),), column=42)
        slot = self.slot(
            _operand(
                "multiplicity-consumer", "R1_consumer",
                (a, a), (b, b),
            ),
            _operand(
                "multiplicity-chart", "X_chart", (doubled,), (a, a),
            ),
        )
        self.assertEqual(len(slot.variants), 2)
        self.assertEqual({len(row.cancellation_edges) for row in slot.variants}, {2})
        pairings = {
            tuple((edge.left_endpoint_id, edge.right_endpoint_id)
                  for edge in row.cancellation_edges)
            for row in slot.variants
        }
        self.assertEqual(len(pairings), 2)
        for variant in slot.variants:
            paired = [endpoint_id for edge in variant.cancellation_edges
                      for endpoint_id in (
                          edge.left_endpoint_id, edge.right_endpoint_id,
                      )]
            self.assertEqual(len(paired), len(set(paired)))

    def test_internal_gauge_edges_are_oriented_produced_to_required(self) -> None:
        source = _fake_witness("gauge-source", ((50, 1),), column=50)
        target = _fake_witness(
            "gauge-target", ((50, 1),), column=50,
            factor_signs=(-1, -1, 1),
        )
        slot = self.slot(
            _operand("gauge-consumer", "R1_consumer", (target,), (target,)),
            _operand("gauge-chart", "X_chart", (source,), (source,)),
        )
        variant = slot.variants[0]
        by_id = {row.endpoint_id: row for row in variant.endpoints}
        self.assertEqual(len(variant.cancellation_edges), 2)
        for edge in variant.cancellation_edges:
            self.assertEqual(edge.kind, "internal_gauge")
            endpoints = (by_id[edge.left_endpoint_id], by_id[edge.right_endpoint_id])
            required = next(row for row in endpoints if row.side == "required")
            produced = next(row for row in endpoints if row.side == "produced")
            self.assertEqual(edge.gauge_adapter.source_witness, produced.witness)
            self.assertEqual(edge.gauge_adapter.target_witness, required.witness)

    def test_maximal_variants_with_different_literal_exteriors_fail(self) -> None:
        first = _fake_witness("ambiguous-first", ((60, 1),), column=60)
        second = _fake_witness("ambiguous-second", ((60, 1),), column=60)
        chart_term = _fake_witness("ambiguous-chart", ((60, 1),), column=60)
        consumer = _operand(
            "ambiguous-consumer", "R1_consumer",
            (first, second), (first, second),
        )
        chart = _operand(
            "ambiguous-chart", "X_chart", (chart_term,), (chart_term,),
        )
        with self.assertRaisesRegex(
            Plan24CompositionError, "frozen external counter",
        ):
            self.slot(consumer, chart)


class Plan24CompositionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.atlas = compile_composition_atlas()

    def test_complete_bounded_composition_domain(self) -> None:
        atlas = self.atlas
        self.assertEqual(len(atlas.pair_slots), 12)
        self.assertEqual(len(atlas.ordered_traces), 24)
        self.assertEqual(
            Counter(row.order for row in atlas.ordered_traces),
            Counter({"R_then_X": 12, "X_then_R": 12}),
        )
        self.assertEqual(
            set(Counter(row.pair_id for row in atlas.ordered_traces).values()),
            {2},
        )

    def test_chart_first_is_legal_but_does_not_erase_companion_deficit(self) -> None:
        for trace in self.atlas.ordered_traces:
            self.assertEqual(trace.status, "blocked")
            self.assertEqual(len(trace.complete_missing_terms), 1)
            if trace.order == "R_then_X":
                self.assertEqual(trace.steps[0].status, "blocked")
                self.assertEqual(trace.steps[1].status, "not_reached")
                self.assertEqual(trace.first_blocked_step, "R1_consumer")
            else:
                self.assertEqual(trace.steps[0].status, "applied")
                self.assertEqual(trace.steps[1].status, "blocked")
                self.assertEqual(trace.first_blocked_step, "R1_consumer")
                self.assertEqual(
                    trace.steps[0].resource_before.transaction_status,
                    "available",
                )
                self.assertEqual(
                    trace.steps[0].resource_after.transaction_status,
                    "committed",
                )

    def test_atomic_counters_and_owner_components_replay(self) -> None:
        for slot in self.atlas.pair_slots:
            self.assertEqual(
                term_sum(slot.raw_required_terms),
                term_sum(slot.raw_produced_terms),
            )
            self.assertEqual(
                term_sum(slot.external_required_terms),
                term_sum(slot.external_produced_terms),
            )
            self.assertTrue(slot.variants)
            self.assertEqual(
                {variant.normal_form_id for variant in slot.variants},
                {slot.normal_form_id},
            )
            for variant in slot.variants:
                self.assertTrue(variant.exact_729_replay)
                # Every owner-labelled external output is fed only by the
                # external inputs in its own connected component.
                for component in variant.owner_components:
                    input_owners = tuple(sorted({
                        owner for _endpoint, owners
                        in component.input_owner_bindings for owner in owners
                    }))
                    for _endpoint, owners in component.output_owner_bindings:
                        self.assertEqual(owners, input_owners)

    def test_inverse_rows_remain_controls_and_keep_two_x_inputs(self) -> None:
        atlas = self.atlas
        summary = atlas.to_data()
        self.assertEqual(len(atlas.legacy_inverse_regressions), 28)
        self.assertEqual(len(atlas.inverse_controls), 84)
        self.assertEqual(len(atlas.inverse_atomic_slots), 4)
        self.assertEqual(len(atlas.inverse_control_replays), 84)
        self.assertEqual(summary["inverse_control_replay_count"], 84)
        self.assertEqual(
            summary["coordinate_applicable_inverse_control_count"], 72,
        )
        self.assertEqual(
            summary["algebraic_only_inverse_control_count"], 12,
        )
        self.assertEqual(
            Counter(row.mode for row in atlas.inverse_controls),
            Counter({"R_then_X": 28, "X_then_R": 28, "atomic": 28}),
        )
        self.assertEqual(
            {row.consumer_operation_id for row in atlas.inverse_controls},
            {INVERSE_R1_CONSUMER_OPERATION_ID},
        )
        self.assertEqual(
            {count for _chart, count in atlas.inverse_atomic_x_multiplicities},
            {2},
        )
        self.assertEqual(
            Counter(row.attempt.mode for row in atlas.inverse_control_replays),
            Counter({"R_then_X": 28, "X_then_R": 28, "atomic": 28}),
        )
        self.assertEqual(
            {row.descriptor_id for row in atlas.inverse_control_replays},
            {row.descriptor_id for row in atlas.inverse_controls},
        )
        self.assertTrue(all(
            row.observed_disposition == row.expected_disposition
            and row.attempt.inverse_control
            and row.attempt.status == "blocked"
            and row.exact_729_replay
            for row in atlas.inverse_control_replays
        ))
        self.assertTrue(all(
            row.atomic_required_x_multiplicity == 2
            if row.attempt.mode == "atomic"
            else len(row.causal_steps) == 2
            and row.causal_steps[0].status == "applied"
            and row.causal_steps[1].status == "blocked"
            for row in atlas.inverse_control_replays
        ))
        scientific_consumer_ids = {
            row.operation_id
            for row in atlas.source_interface.consumer_operands
        }
        self.assertNotIn(INVERSE_R1_CONSUMER_OPERATION_ID,
                         scientific_consumer_ids)


if __name__ == "__main__":
    unittest.main()
