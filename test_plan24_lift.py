"""Focused hostile tests for Plan 24's relative-state interpreter."""

from __future__ import annotations

from itertools import permutations
import unittest
from unittest.mock import patch
from types import SimpleNamespace

from plan14_records import add_sparse
from plan17_records import TermWitness
from plan22_records import full_witness_class_id
from plan24_fixture_data import PROTECTED_M_COLUMN
from plan24_records import (
    AtomicVariant, CancellationEndpoint, ChartLeafResource,
    ChartResourceContext, FormalObligation, InverseControlDescriptor,
    OwnerFlowComponent, PairCell, Plan24RecordError, PrefixAdmissibility,
    RelativeOccurrence,
    RelativePostExpansionState, SuffixOperandRow,
    atomic_normal_form_id,
)
from u3_branch import stable_digest
from u3_plan20_ports import LiteralOperation
from u3_plan24_lift import (
    ConditionalRepairResult, Plan24LiftError, apply_atomic_variant,
    apply_relative_operand,
    attach_chart_resources, conditional_repair_preflight,
    prefix_context_block_attempt, replay_inverse_control,
    replay_ordered_arm_detail,
    _normalize_occurrences,
)
from u3_plan24_composition import _atomic_slot


def _id(label: str) -> str:
    return stable_digest({"plan24-lift-test": label})


def _witness(
    label: str, entries: tuple[tuple[int, int], ...], column: int, *,
    signs: tuple[int, int, int] = (1, 1, 1),
) -> TermWitness:
    row = object.__new__(TermWitness)
    object.__setattr__(row, "column", column)
    object.__setattr__(row, "entries", entries)
    object.__setattr__(row, "factors", tuple(
        (sign,) + (0,) * 8 for sign in signs
    ))
    object.__setattr__(row, "spatial_class", "synthetic")
    object.__setattr__(row, "profile", "synthetic")
    object.__setattr__(row, "flexible", False)
    object.__setattr__(row, "term_sha256", _id(f"witness:{label}"))
    return row


class Plan24LiftTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = _witness("source", ((0, 1),), 1)
        cls.hole = _witness("hole", ((1, 1), (2, 1)), 2)
        cls.left = _witness("left", ((1, 1),), 3)
        cls.right = _witness("right", ((2, 1),), 4)
        cls.cut_id = _id("cut")
        cls.entrance_id = _id("entrance")

    def state(self) -> RelativePostExpansionState:
        obligation = FormalObligation.create(
            witness=self.hole, formal_owner_id="formal:cut",
            cut_id=self.cut_id, entrance_operation_id=self.entrance_id,
            provenance_ids=(_id("provenance"),),
        )
        rows = []
        for ordinal, (witness, origin, operation) in enumerate((
            (self.source, "named_source", None),
            (self.left, "A_expansion", _id("expansion")),
            (self.right, "arm_cooutput", self.entrance_id),
        )):
            rows.append(RelativeOccurrence.create(
                instance_ordinal=ordinal, witness=witness,
                owners=("formal:cut",), origin=origin,
                operation_id=operation, provenance_ids=(),
            ))
        rows = tuple(sorted(rows, key=lambda row: (
            row.witness.term_key, row.occurrence_id,
        )))
        return RelativePostExpansionState.create(
            arm_id=self.cut_id, source_future_id=_id("source-future"),
            live_occurrences=rows, formal_obligation=obligation,
            source_tensor_entries=self.source.entries,
            conditional_tensor_entries=add_sparse(
                self.source.entries, self.hole.entries,
            ),
            boundary_entries=(), goal_pairs=(),
            remaining_resource_ids=(), used_resource_ids=(),
            path_ids=(self.entrance_id, _id("expansion")),
            step_kinds=("relative", "macro"),
            step_roles=("formal_A_entrance", "direct_A_expansion"),
            peak_weight=3,
        )

    def chart_resources(self) -> ChartResourceContext:
        leaf = ChartLeafResource.create(
            presentation_id=_id("leaf"), orientation=1,
            goal_pair=(1, 2), active_columns=(3,),
            resource_ids=("leaf:r",), source_context_id=_id("leaf-context"),
            effect="consume_once",
        )
        return ChartResourceContext.create(
            chart_item_id=_id("chart-item"), leaves=(leaf,),
            remaining_resource_ids=("leaf:r",), used_resource_ids=(),
            transaction_status="available",
        )

    def prefix_context(self, state=None):
        state = self.state() if state is None else state
        protected = tuple(sorted((
            (row.witness, tuple(row.owners))
            for row in state.live_occurrences
            if row.witness.column == PROTECTED_M_COLUMN
        ), key=lambda row: row[0].column))
        admissibility = PrefixAdmissibility.create(
            arm_id=state.arm_id, prefix_state_id=state.state_id,
            entrance_operation_id=(
                state.formal_obligation.entrance_operation_id
            ),
            source_protected_bindings=protected,
            post_protected_bindings=protected,
            changed_protected_columns=(), status="admissible",
            reason="ready",
        )
        foundation = SimpleNamespace(
            source_state=SimpleNamespace(
                view=SimpleNamespace(terms=state.live_occurrences),
            ),
        )
        return state, admissibility, foundation

    def blocked_prefix_context(self):
        base = self.state()
        protected_m = _witness(
            "blocked-prefix-m", ((5, 1),), PROTECTED_M_COLUMN,
        )
        blocked_hole = _witness(
            "blocked-prefix-hole",
            tuple(sorted((*self.hole.entries, (5, -1)))), 999,
        )
        obligation = FormalObligation.create(
            witness=blocked_hole, formal_owner_id="formal:cut",
            cut_id=self.cut_id, entrance_operation_id=self.entrance_id,
            provenance_ids=(_id("blocked-prefix-provenance"),),
        )
        source_entries = add_sparse(self.source.entries, protected_m.entries)
        state = RelativePostExpansionState.create(
            arm_id=base.arm_id, source_future_id=base.source_future_id,
            live_occurrences=base.live_occurrences,
            formal_obligation=obligation,
            source_tensor_entries=source_entries,
            conditional_tensor_entries=base.conditional_tensor_entries,
            boundary_entries=base.boundary_entries,
            goal_pairs=base.goal_pairs,
            remaining_resource_ids=(), used_resource_ids=(),
            path_ids=base.path_ids, step_kinds=base.step_kinds,
            step_roles=base.step_roles, peak_weight=base.peak_weight,
        )
        source_binding = (protected_m, ("owner:m",))
        admissibility = PrefixAdmissibility.create(
            arm_id=state.arm_id, prefix_state_id=state.state_id,
            entrance_operation_id=self.entrance_id,
            source_protected_bindings=(source_binding,),
            post_protected_bindings=(),
            changed_protected_columns=(PROTECTED_M_COLUMN,),
            status="context_blocked",
            reason="protected_m_consumed_by_entrance",
        )
        foundation = SimpleNamespace(source_state=SimpleNamespace(
            view=SimpleNamespace(terms=(
                SimpleNamespace(
                    witness=self.source, owners=("formal:cut",),
                ),
                SimpleNamespace(
                    witness=protected_m, owners=("owner:m",),
                ),
            )),
        ))
        return state, admissibility, foundation

    def test_prefix_block_is_exact_no_step_and_forgery_resistant(self) -> None:
        state, admissibility, foundation = self.blocked_prefix_context()
        chart = self.operand(self.right, self.right, chart=True)
        attempt = prefix_context_block_attempt(
            state, admissibility, chart, pair_id=_id("blocked-pair"),
            mode="R_then_X", common_trace_id=_id("blocked-trace"),
            foundation=foundation,
        )
        self.assertEqual(attempt.prefix_admissibility_id,
                         admissibility.admissibility_id)
        self.assertEqual(attempt.failed_stage,
                         "prefix_context_admissibility")
        self.assertEqual(attempt.status, "context_obstruction")
        self.assertFalse(attempt.step_ids)
        self.assertFalse(attempt.missing_terms)
        self.assertIsNone(attempt.resource_before_id)
        self.assertIsNone(attempt.resource_after_id)

        forged = PrefixAdmissibility.create(
            arm_id=state.arm_id, prefix_state_id=state.state_id,
            entrance_operation_id=self.entrance_id,
            source_protected_bindings=(), post_protected_bindings=(),
            changed_protected_columns=(), status="admissible",
            reason="ready",
        )
        consumer = self.operand(self.left, self.left, chart=False)
        with self.assertRaisesRegex(
            Plan24LiftError, "forged, rebound, or changed",
        ):
            replay_ordered_arm_detail(
                state, consumer, chart, order="R_then_X",
                pair_id=_id("forged-pair"),
                common_trace_id=_id("forged-trace"),
                prefix_admissibility=forged, foundation=foundation,
            )

    def test_literal_cancellation_is_input_and_opaque_id_invariant(self) -> None:
        """A nonopposite row must not hide a later literal cancellation."""

        column = 40
        a = _witness("cancellation-a", ((0, 2),), column)
        b = _witness("cancellation-b", ((0, 1),), column)
        minus_b = _witness("cancellation-minus-b", ((0, -1),), column)

        # Exercise exactly the historical bad opaque-ID order: a sorts before
        # b and -b even though only the latter two are literal opposites.
        rows = None
        for nonce in range(1_000):
            candidate = (
                RelativeOccurrence.create(
                    instance_ordinal=0, witness=a,
                    owners=(f"owner:a:{nonce}",), origin="named_source",
                    operation_id=None, provenance_ids=(),
                ),
                RelativeOccurrence.create(
                    instance_ordinal=0, witness=b,
                    owners=(f"owner:b:{nonce}",), origin="named_source",
                    operation_id=None, provenance_ids=(),
                ),
                RelativeOccurrence.create(
                    instance_ordinal=0, witness=minus_b,
                    owners=(f"owner:minus-b:{nonce}",),
                    origin="named_source", operation_id=None,
                    provenance_ids=(),
                ),
            )
            if candidate[0].occurrence_id == min(
                row.occurrence_id for row in candidate
            ):
                rows = candidate
                break
        self.assertIsNotNone(rows)
        assert rows is not None
        expected_pair = tuple(sorted((
            rows[1].occurrence_id, rows[2].occurrence_id,
        )))
        for permutation in permutations(rows):
            normalized, canceled, collisions, ambiguities = \
                _normalize_occurrences(permutation)
            self.assertIsNotNone(normalized)
            assert normalized is not None
            self.assertEqual(tuple(row.witness for row in normalized), (a,))
            self.assertEqual(canceled, (expected_pair,))
            self.assertEqual(collisions, ())
            self.assertEqual(ambiguities, ())

    def test_owner_distinct_surplus_cancellation_is_explicitly_ambiguous(
        self,
    ) -> None:
        """Never choose which scientifically distinct positive copy survives."""

        column = 41
        b = _witness("ambiguous-b", ((0, 1),), column)
        minus_b = _witness("ambiguous-minus-b", ((0, -1),), column)
        rows = (
            RelativeOccurrence.create(
                instance_ordinal=0, witness=b, owners=("owner:first",),
                origin="named_source", operation_id=None, provenance_ids=(),
            ),
            RelativeOccurrence.create(
                instance_ordinal=1, witness=b, owners=("owner:second",),
                origin="named_source", operation_id=None, provenance_ids=(),
            ),
            RelativeOccurrence.create(
                instance_ordinal=0, witness=minus_b,
                owners=("owner:opposite",), origin="named_source",
                operation_id=None, provenance_ids=(),
            ),
        )
        for permutation in permutations(rows):
            normalized, canceled, collisions, ambiguities = \
                _normalize_occurrences(permutation)
            self.assertIsNone(normalized)
            self.assertEqual(canceled, ())
            self.assertEqual(collisions, (column,))
            self.assertEqual(ambiguities, (column,))

    def test_ordinal_only_surplus_copies_cancel_without_false_ambiguity(
        self,
    ) -> None:
        column = 42
        b = _witness("ordinal-copy-b", ((0, 1),), column)
        minus_b = _witness("ordinal-copy-minus-b", ((0, -1),), column)
        rows = (
            RelativeOccurrence.create(
                instance_ordinal=0, witness=b, owners=("owner:same",),
                origin="named_source", operation_id=None, provenance_ids=(),
            ),
            RelativeOccurrence.create(
                instance_ordinal=1, witness=b, owners=("owner:same",),
                origin="named_source", operation_id=None, provenance_ids=(),
            ),
            RelativeOccurrence.create(
                instance_ordinal=0, witness=minus_b,
                owners=("owner:same",), origin="named_source",
                operation_id=None, provenance_ids=(),
            ),
        )
        expected_pair = tuple(sorted((
            rows[1].occurrence_id, rows[2].occurrence_id,
        )))
        for permutation in permutations(rows):
            normalized, canceled, collisions, ambiguities = \
                _normalize_occurrences(permutation)
            self.assertIsNotNone(normalized)
            assert normalized is not None
            self.assertEqual(len(normalized), 1)
            self.assertEqual(normalized[0], rows[0])
            self.assertEqual(canceled, (expected_pair,))
            self.assertEqual(collisions, ())
            self.assertEqual(ambiguities, ())

    def operand(
        self, required: TermWitness, produced: TermWitness, *, chart: bool,
    ) -> SuffixOperandRow:
        return SuffixOperandRow.create(
            operation_id=_id("chart-item" if chart else "consumer"),
            operand_kind="X_chart" if chart else "R1_consumer",
            required_terms=(required,), produced_terms=(produced,),
            distinguished_required_class_id=full_witness_class_id(required),
            orientation=1,
            chart_resources=self.chart_resources() if chart else None,
            provenance_ids=(),
        )

    def atomic_variant(self) -> AtomicVariant:
        resources = self.chart_resources()
        committed = ChartResourceContext.create(
            chart_item_id=resources.chart_item_id, leaves=resources.leaves,
            remaining_resource_ids=(),
            used_resource_ids=resources.resource_ids,
            transaction_status="committed",
        )
        endpoints = []
        components = []
        required_ids = []
        produced_ids = []
        for operation, role, witness in (
            (_id("atomic-consumer"), "consumer", self.left),
            (_id("atomic-chart"), "chart", self.right),
        ):
            required = CancellationEndpoint.create(
                operation_id=operation, operation_role=role,
                side="required", ordinal=0, witness=witness,
            )
            produced = CancellationEndpoint.create(
                operation_id=operation, operation_role=role,
                side="produced", ordinal=0, witness=witness,
            )
            endpoints.extend((required, produced))
            required_ids.append(required.endpoint_id)
            produced_ids.append(produced.endpoint_id)
            components.append(OwnerFlowComponent.create(
                endpoint_ids=tuple(sorted((
                    required.endpoint_id, produced.endpoint_id,
                ))),
                input_owner_bindings=((
                    required.endpoint_id,
                    (f"external:{required.endpoint_id}",),
                ),),
                output_owner_bindings=((
                    produced.endpoint_id,
                    (f"external:{required.endpoint_id}",),
                ),),
            ))
        pair_id = _id("atomic-pair")
        required_terms = tuple(sorted((self.left, self.right),
                                      key=lambda row: row.term_key))
        produced_terms = tuple(sorted((self.left, self.right),
                                      key=lambda row: row.term_key))
        return AtomicVariant.create(
            pair_id=pair_id,
            normal_form_id=atomic_normal_form_id(
                pair_id, required_terms, produced_terms,
            ),
            endpoints=tuple(sorted(endpoints,
                                   key=lambda row: row.endpoint_id)),
            cancellation_edges=(),
            external_required_endpoint_ids=tuple(sorted(
                required_ids,
                key=lambda endpoint_id: next(
                    row.witness.term_key for row in endpoints
                    if row.endpoint_id == endpoint_id
                ),
            )),
            external_produced_endpoint_ids=tuple(sorted(
                produced_ids,
                key=lambda endpoint_id: next(
                    row.witness.term_key for row in endpoints
                    if row.endpoint_id == endpoint_id
                ),
            )),
            owner_components=tuple(sorted(
                components, key=lambda row: row.component_id,
            )),
            resource_before=resources, resource_after=committed,
            pre_normalization_frontier=4, reduced_live_weight=4,
            status="abstract", obstruction_reasons=(),
            exact_729_replay=True,
        )

    def test_chart_resource_commits_only_after_literal_application(self) -> None:
        state = self.state()
        chart = self.operand(self.right, self.right, chart=True)
        attached = attach_chart_resources(state, chart)
        self.assertEqual(attached.remaining_resource_ids, ("leaf:r",))
        result = apply_relative_operand(attached, chart, step_role="X_chart")
        self.assertEqual(result.reason, "applied")
        self.assertIsNotNone(result.after)
        assert result.after is not None
        self.assertEqual(result.after.remaining_resource_ids, ())
        self.assertEqual(result.after.used_resource_ids, ("leaf:r",))
        self.assertEqual(result.after.formal_obligation, state.formal_obligation)

    def test_failed_chart_does_not_consume_leaf_resource(self) -> None:
        absent = _witness("absent", ((8, 1),), 8)
        chart = self.operand(absent, absent, chart=True)
        attached = attach_chart_resources(self.state(), chart)
        result = apply_relative_operand(attached, chart, step_role="X_chart")
        self.assertEqual(result.reason, "required_exact_source_absent")
        self.assertIsNone(result.after)
        self.assertEqual(result.step.resource_before.transaction_status,
                         "available")
        self.assertIsNone(result.step.resource_after)

    def test_harmless_gauge_is_directional_and_owner_preserving(self) -> None:
        gauge = _witness(
            "left-gauge", self.left.entries, self.left.column,
            signs=(-1, -1, 1),
        )
        consumer = self.operand(gauge, gauge, chart=False)
        result = apply_relative_operand(
            self.state(), consumer, step_role="R1_consumer",
        )
        self.assertEqual(result.reason, "applied")
        self.assertEqual(len(result.gauge_adapters), 1)
        self.assertEqual(result.gauge_adapters[0].source_witness, self.left)
        self.assertEqual(result.gauge_adapters[0].target_witness, gauge)
        assert result.after is not None
        produced = next(row for row in result.after.live_occurrences
                        if row.witness == gauge)
        self.assertEqual(produced.owners, ("formal:cut",))

    def test_operation_cannot_supply_the_formal_hole(self) -> None:
        replacement_hole = _witness("hole-produced", self.left.entries, 2)
        # The sparse equality is exact, while the factor/column identity is
        # the forbidden formal obligation class only when we reuse the exact
        # formal witness.  Use the exact hole with a matching synthetic input.
        input_row = _witness("hole-input", self.hole.entries, 9)
        state = self.state()
        extra = RelativeOccurrence.create(
            instance_ordinal=0, witness=input_row, owners=("owner:extra",),
            origin="named_source", operation_id=None, provenance_ids=(),
        )
        live = tuple(sorted((*state.live_occurrences, extra), key=lambda row: (
            row.witness.term_key, row.occurrence_id,
        )))
        # Preserve the conditional invariant by moving the extra tensor into
        # both source and conditional counters.
        state = RelativePostExpansionState.create(
            arm_id=state.arm_id, source_future_id=state.source_future_id,
            live_occurrences=live, formal_obligation=state.formal_obligation,
            source_tensor_entries=add_sparse(
                state.source_tensor_entries, input_row.entries,
            ),
            conditional_tensor_entries=add_sparse(
                state.conditional_tensor_entries, input_row.entries,
            ),
            boundary_entries=(), goal_pairs=(), remaining_resource_ids=(),
            used_resource_ids=(), path_ids=state.path_ids,
            step_kinds=state.step_kinds, step_roles=state.step_roles,
            peak_weight=4,
        )
        consumer = self.operand(input_row, self.hole, chart=False)
        result = apply_relative_operand(
            state, consumer, step_role="R1_consumer",
        )
        self.assertEqual(result.reason, "formal_obligation_contamination")
        self.assertIsNone(result.after)
        self.assertNotEqual(replacement_hole, self.hole)

    def test_protected_m_cannot_be_removed_for_later_restoration(self) -> None:
        state = self.state()
        protected = _witness(
            "protected-m", ((20, 1),), PROTECTED_M_COLUMN,
        )
        moved = _witness("protected-m-moved", protected.entries, 20)
        occurrence = RelativeOccurrence.create(
            instance_ordinal=0, witness=protected,
            owners=("seed:0:61933",), origin="named_source",
            operation_id=None, provenance_ids=(),
        )
        live = tuple(sorted((*state.live_occurrences, occurrence), key=lambda row: (
            row.witness.term_key, full_witness_class_id(row.witness),
            row.instance_ordinal, row.occurrence_id,
        )))
        state = RelativePostExpansionState.create(
            arm_id=state.arm_id, source_future_id=state.source_future_id,
            live_occurrences=live, formal_obligation=state.formal_obligation,
            source_tensor_entries=add_sparse(
                state.source_tensor_entries, protected.entries,
            ),
            conditional_tensor_entries=add_sparse(
                state.conditional_tensor_entries, protected.entries,
            ),
            boundary_entries=state.boundary_entries,
            goal_pairs=state.goal_pairs, remaining_resource_ids=(),
            used_resource_ids=(), path_ids=state.path_ids,
            step_kinds=state.step_kinds, step_roles=state.step_roles,
            peak_weight=4,
        )
        result = apply_relative_operand(
            state, self.operand(protected, moved, chart=False),
            step_role="R1_consumer",
        )
        self.assertEqual(result.reason, "protected_m_owner_changed")
        self.assertIsNone(result.after)
        self.assertIsNone(result.step.resource_after)

    def test_repair_preflight_symbolically_replays_without_exact_state(self) -> None:
        state = self.state()
        repair_id = _id("symbolic-repair")
        repair = LiteralOperation(
            repair_id, "directed_relation", _id("repair-family"),
            (self.left,), (self.left,), "synthetic-test",
        )
        foundation = SimpleNamespace(
            repair_operation_id=repair_id,
            operation_by_id={repair_id: repair},
        )
        with patch("u3_plan24_lift._protected_context_ok",
                   return_value=(True, "ready")), \
                patch("u3_plan22_context.apply_named_repair") as concrete:
            result = conditional_repair_preflight(state, foundation)
        self.assertTrue(result.ready)
        self.assertIsNotNone(result.state)
        concrete.assert_not_called()
        assert result.state is not None
        self.assertEqual(result.state.step_roles[-1],
                         "conditional_repair_preflight")
        repaired = tuple(row for row in result.state.live_occurrences
                         if row.origin == "fixed_repair")
        self.assertEqual(len(repaired), 1)
        self.assertEqual(repaired[0].witness, self.left)
        self.assertEqual(
            result.state.conditional_tensor_entries,
            state.conditional_tensor_entries,
        )

    def test_chart_commit_survives_later_failure_without_rollback_mislabel(self) -> None:
        absent = _witness("ordered-absent", ((30, 1),), 30)
        consumer = self.operand(absent, absent, chart=False)
        chart = self.operand(self.right, self.right, chart=True)
        pair_id = _id("ordered-pair")
        trace_id = _id("ordered-trace")

        state, admissibility, foundation = self.prefix_context()
        r_first = replay_ordered_arm_detail(
            state, consumer, chart, order="R_then_X",
            pair_id=pair_id, common_trace_id=trace_id,
            prefix_admissibility=admissibility, foundation=foundation,
        )
        self.assertIsNone(r_first.attempt.resource_after_id)
        fate = r_first.attempt.cooutput_fates[0]
        self.assertEqual(fate.terminal_disposition, "survives")
        self.assertNotIn("catalyst", fate.stage_roles)
        self.assertNotIn("consumed_input", fate.stage_roles)

        x_first = replay_ordered_arm_detail(
            state, consumer, chart, order="X_then_R",
            pair_id=pair_id, common_trace_id=trace_id,
            prefix_admissibility=admissibility, foundation=foundation,
        )
        self.assertIsNotNone(x_first.attempt.resource_after_id)
        self.assertEqual(x_first.attempt.failed_stage, "R1_consumer")
        fate = x_first.attempt.cooutput_fates[0]
        self.assertEqual(fate.terminal_disposition, "consumed")
        self.assertIn("consumed_input", fate.stage_roles)

    def test_expanded_inverse_controls_are_observed_replays_not_descriptors(
        self,
    ) -> None:
        x = self.left
        r1 = self.right
        a = _witness("inverse-a", add_sparse(x.entries, r1.entries), 5)
        y0 = _witness("chart-y0", ((1, 2),), 6)
        y1 = _witness("chart-y1", ((1, -1),), 7)
        inverse = SuffixOperandRow.create(
            operation_id=_id("inverse-control"), operand_kind="R1_inverse",
            required_terms=tuple(sorted((x, r1), key=lambda row: row.term_key)),
            produced_terms=(a,),
            distinguished_required_class_id=full_witness_class_id(r1),
            orientation=1, chart_resources=None, provenance_ids=(),
        )
        chart = SuffixOperandRow.create(
            operation_id=_id("inverse-chart"), operand_kind="X_chart",
            required_terms=(x,),
            produced_terms=tuple(sorted((y0, y1), key=lambda row: row.term_key)),
            distinguished_required_class_id=full_witness_class_id(x),
            orientation=1, chart_resources=self.chart_resources(),
            provenance_ids=(),
        )
        pair = PairCell.create(
            consumer_row_id=inverse.row_id, chart_row_id=chart.row_id,
            shared_prerequisite_counts=((full_witness_class_id(x), 1),),
            chart_feeds_consumer_counts=(),
            consumer_feeds_chart_counts=(), forced_order="conflict",
            shared_unique_input_class_ids=(full_witness_class_id(x),),
            collision_columns=(), repair_facing_witness_ids=(),
            resource_interaction="chart_only",
            baseline_r_then_x_missing=(x,),
            baseline_x_then_r_missing=(x,),
        )
        slot = _atomic_slot(pair, inverse, chart)
        expected = {
            "R_then_X": ("known_X_loss", "X_chart", None),
            "X_then_R": ("shared_input_defect", "R1_inverse", None),
            "atomic": ("missing_second_X", "atomic_R1_X", 2),
        }
        for mode, (disposition, stage, multiplicity) in expected.items():
            descriptor = InverseControlDescriptor.create(
                arm_id=self.cut_id, chart_item_id=chart.operation_id,
                consumer_operation_id=inverse.operation_id, mode=mode,
                expected_disposition=disposition,
                legacy_regression_ids=(_id(f"legacy:{mode}"),),
            )
            state, admissibility, foundation = self.prefix_context()
            replay = replay_inverse_control(
                state, inverse, chart, descriptor, slot,
                prefix_admissibility=admissibility,
                foundation=foundation,
            )
            self.assertEqual(replay.observed_disposition, disposition)
            self.assertEqual(replay.attempt.failed_stage, stage)
            self.assertEqual(len(replay.attempt.missing_terms), 1)
            self.assertEqual(
                full_witness_class_id(replay.attempt.missing_terms[0]),
                full_witness_class_id(x),
            )
            self.assertEqual(
                replay.atomic_required_x_multiplicity, multiplicity,
            )
            self.assertTrue(replay.attempt.inverse_control)
            self.assertTrue(replay.exact_729_replay)
        # Chart-first commits its leaves before the inverse fails; the other
        # two controls leave the chart transaction untouched.
        state, admissibility, foundation = self.prefix_context()
        chart_first = replay_inverse_control(
            state, inverse, chart,
            InverseControlDescriptor.create(
                arm_id=self.cut_id, chart_item_id=chart.operation_id,
                consumer_operation_id=inverse.operation_id,
                mode="X_then_R",
                expected_disposition="shared_input_defect",
                legacy_regression_ids=(_id("legacy:chart-first"),),
            ),
            slot, prefix_admissibility=admissibility,
            foundation=foundation,
        )
        self.assertFalse(chart_first.seam_state.remaining_resource_ids)
        self.assertEqual(
            chart_first.seam_state.used_resource_ids,
            chart.chart_resources.resource_ids,
        )
        wrong = InverseControlDescriptor.create(
            arm_id=self.cut_id, chart_item_id=chart.operation_id,
            consumer_operation_id=inverse.operation_id,
            mode="R_then_X",
            expected_disposition="shared_input_defect",
            legacy_regression_ids=(_id("legacy:wrong-expectation"),),
        )
        with self.assertRaisesRegex(
            Plan24RecordError, "not established by literal replay",
        ):
            state, admissibility, foundation = self.prefix_context()
            replay_inverse_control(
                state, inverse, chart, wrong, slot,
                prefix_admissibility=admissibility,
                foundation=foundation,
            )

    def test_atomic_owner_flow_is_componentwise_and_transactional(self) -> None:
        variant = self.atomic_variant()
        state = self.state()
        # Give the two external inputs deliberately distinct owner colours.
        live = []
        for row in state.live_occurrences:
            owners = (
                ("owner:left",) if row.witness == self.left else
                ("owner:right",) if row.witness == self.right else row.owners
            )
            live.append(RelativeOccurrence.create(
                instance_ordinal=row.instance_ordinal, witness=row.witness,
                owners=owners, origin=row.origin,
                operation_id=row.operation_id,
                provenance_ids=row.provenance_ids,
            ))
        state = RelativePostExpansionState.create(
            arm_id=state.arm_id, source_future_id=state.source_future_id,
            live_occurrences=tuple(sorted(live, key=lambda row: (
                row.witness.term_key, full_witness_class_id(row.witness),
                row.instance_ordinal, row.occurrence_id,
            ))),
            formal_obligation=state.formal_obligation,
            source_tensor_entries=state.source_tensor_entries,
            conditional_tensor_entries=state.conditional_tensor_entries,
            boundary_entries=state.boundary_entries, goal_pairs=state.goal_pairs,
            remaining_resource_ids=variant.resource_before.resource_ids,
            used_resource_ids=(), path_ids=state.path_ids,
            step_kinds=state.step_kinds, step_roles=state.step_roles,
            peak_weight=state.peak_weight,
        )

        def ready(applied, _foundation):
            return ConditionalRepairResult(
                True, "ready", applied, (), (), _id("repair-result"),
            )

        with patch("u3_plan24_lift.conditional_repair_preflight",
                   side_effect=ready):
            result = apply_atomic_variant(
                state, variant, foundation=object(),
                forbidden_live_class_ids=(),
            )
        self.assertEqual(result.status, "conditional_suffix")
        self.assertIsNotNone(result.after)
        assert result.after is not None
        atomic = {
            row.witness: row for row in result.after.live_occurrences
            if row.origin == "atomic_R1_X"
        }
        self.assertEqual(atomic[self.left].owners, ("owner:left",))
        self.assertEqual(atomic[self.right].owners, ("owner:right",))
        self.assertEqual(result.after.remaining_resource_ids, ())
        self.assertEqual(
            result.after.used_resource_ids,
            variant.resource_before.resource_ids,
        )


if __name__ == "__main__":
    unittest.main()
