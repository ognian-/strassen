"""Focused hostile tests for Plan 24's strict foundation records."""

from __future__ import annotations

from dataclasses import replace
import unittest

from plan14_records import add_sparse
from plan17_records import TermWitness
from plan24_fixture_data import (
    MAX_SERIALIZED_OUTPUT_BYTES, MAX_SERVICE_JOIN_ATTEMPTS,
)
from plan24_records import (
    AtomicPairSlot, AtomicVariant, AtomicVariantManifest, CancellationEdge,
    CancellationEndpoint, CausalStep, ChartLeafResource, ChartResourceContext,
    FormalObligation, GaugeAdapter, InclusiveServiceCursor,
    OrderedCommonTrace, OwnerFlowComponent, Plan24RecordError,
    RelativeOccurrence, RelativePostExpansionState, ResidualDemand, SERVICE_SEAMS,
    ServiceJoin, ServiceScheduleManifest, StaticExperimentManifest,
    atomic_normal_form_id, literal_witness_counter, witness_class_counter,
)
from u3_branch import stable_digest


def identifier(label: str) -> str:
    return stable_digest({"test": label})


def fake_witness(
    label: str, entries: tuple[tuple[int, int], ...], *, column: int,
    factor_signs: tuple[int, int, int] = (1, 1, 1),
) -> TermWitness:
    """Build a typed shell; these tests target Plan-24, not TermWitness."""

    row = object.__new__(TermWitness)
    factors = tuple(
        (sign,) + (0,) * 8 for sign in factor_signs
    )
    object.__setattr__(row, "column", column)
    object.__setattr__(row, "entries", entries)
    object.__setattr__(row, "factors", factors)
    object.__setattr__(row, "spatial_class", "synthetic")
    object.__setattr__(row, "profile", "synthetic")
    object.__setattr__(row, "flexible", False)
    object.__setattr__(row, "term_sha256", identifier(f"witness:{label}"))
    return row


class Plan24RecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = fake_witness("source", ((0, 1),), column=1)
        cls.hole = fake_witness("hole", ((1, 1), (2, 1)), column=2)
        cls.part_a = fake_witness("part-a", ((1, 1),), column=3)
        cls.part_b = fake_witness("part-b", ((2, 1),), column=4)
        cls.cut_id = identifier("cut")
        cls.entrance_id = identifier("entrance")
        cls.obligation = FormalObligation.create(
            witness=cls.hole, formal_owner_id="formal:cut",
            cut_id=cls.cut_id, entrance_operation_id=cls.entrance_id,
            provenance_ids=(identifier("provenance"),),
        )

    def occurrence(
        self, witness: TermWitness, ordinal: int, origin: str,
    ) -> RelativeOccurrence:
        return RelativeOccurrence.create(
            instance_ordinal=ordinal, witness=witness,
            owners=("formal:cut",), origin=origin,
            operation_id=(None if origin == "named_source" else self.entrance_id),
            provenance_ids=(),
        )

    def state(self) -> RelativePostExpansionState:
        occurrences = tuple(sorted((
            self.occurrence(self.source, 0, "named_source"),
            self.occurrence(self.part_a, 1, "formal_arm"),
            self.occurrence(self.part_b, 2, "arm_cooutput"),
        ), key=lambda row: (
            row.witness.term_key, witness_class_counter((row.witness,)),
            row.instance_ordinal, row.occurrence_id,
        )))
        conditional = add_sparse(self.source.entries, self.hole.entries)
        return RelativePostExpansionState.create(
            arm_id=self.cut_id, source_future_id=identifier("source-future"),
            live_occurrences=occurrences, formal_obligation=self.obligation,
            source_tensor_entries=self.source.entries,
            conditional_tensor_entries=conditional, boundary_entries=(),
            goal_pairs=(), remaining_resource_ids=(), used_resource_ids=(),
            path_ids=(self.entrance_id, identifier("expansion")),
            step_kinds=("relative", "macro"),
            step_roles=("formal_A_entrance", "direct_A_expansion"),
            peak_weight=3,
        )

    def test_formal_obligation_is_not_a_live_occurrence(self) -> None:
        state = self.state()
        self.assertEqual(state.weight, 3)
        self.assertFalse(state.to_data()["formal_obligation_is_live"])
        self.assertEqual(
            state.conditional_tensor_entries,
            add_sparse(state.source_tensor_entries, self.hole.entries),
        )
        forged = tuple(sorted((
            *state.live_occurrences,
            self.occurrence(self.hole, 3, "formal_arm"),
        ), key=lambda row: (
            row.witness.term_key, witness_class_counter((row.witness,)),
            row.instance_ordinal, row.occurrence_id,
        )))
        with self.assertRaisesRegex(Plan24RecordError, "formal/live"):
            replace(state, live_occurrences=forged, state_id="0" * 64)

    def test_relative_state_rejects_counter_reset_or_bad_invariant(self) -> None:
        state = self.state()
        with self.assertRaisesRegex(Plan24RecordError, "formal/live"):
            replace(
                state, step_kinds=("relative", "macro", "context", "context", "context"),
                step_roles=(
                    "formal_A_entrance", "direct_A_expansion", "R1_consumer",
                    "inherited_service", "R1_consumer",
                ),
                path_ids=state.path_ids + (
                    identifier("one"), identifier("two"), identifier("three"),
                ), state_id="0" * 64,
            )
        with self.assertRaisesRegex(Plan24RecordError, "formal/live"):
            replace(state, conditional_tensor_entries=self.source.entries,
                    state_id="0" * 64)

    def test_relative_state_rejects_live_collisions_and_peak_over_32(self) -> None:
        state = self.state()
        colliding = fake_witness(
            "part-b-colliding", self.part_b.entries,
            column=self.part_a.column,
        )
        retained = tuple(row for row in state.live_occurrences
                         if row.witness != self.part_b)
        occurrences = tuple(sorted((
            *retained, self.occurrence(colliding, 2, "arm_cooutput"),
        ), key=lambda row: (
            row.witness.term_key, witness_class_counter((row.witness,)),
            row.instance_ordinal, row.occurrence_id,
        )))
        with self.assertRaisesRegex(Plan24RecordError, "formal/live"):
            replace(state, live_occurrences=occurrences, state_id="0" * 64)
        with self.assertRaisesRegex(Plan24RecordError, "formal/live"):
            replace(state, peak_weight=33, state_id="0" * 64)

    def resource_context(self, status: str) -> ChartResourceContext:
        leaf = ChartLeafResource.create(
            presentation_id=identifier("presentation"), orientation=1,
            goal_pair=(1, 2), active_columns=(1, 2),
            resource_ids=("resource:a",),
            source_context_id=identifier("leaf-context"), effect="consume_once",
        )
        return ChartResourceContext.create(
            chart_item_id=identifier("chart"), leaves=(leaf,),
            remaining_resource_ids=("resource:a",) if status != "committed" else (),
            used_resource_ids=("resource:a",) if status == "committed" else (),
            transaction_status=status,
        )

    def test_chart_resources_are_separate_and_exactly_once(self) -> None:
        available = self.resource_context("available")
        committed = self.resource_context("committed")
        self.assertFalse(available.leaves[0].to_data()["tensor_endpoint"])
        self.assertEqual(committed.remaining_resource_ids, ())
        with self.assertRaisesRegex(Plan24RecordError, "exactly once"):
            replace(
                committed, remaining_resource_ids=("resource:a",),
                resource_context_id="0" * 64,
            )

    def test_residual_counters_retain_multiplicity_and_zero_charge_gate(self) -> None:
        state = self.state()
        missing = tuple(sorted((self.part_a, self.part_a), key=lambda row: (
            row.term_key, witness_class_counter((row,)), row.term_sha256,
        )))
        residual = ResidualDemand.create(
            attempt_id=identifier("attempt"), pair_id=identifier("pair"),
            mode="R_then_X", arm_id=self.cut_id, failing_stage="R1_consumer",
            present_terms=(), required_terms=missing, missing_terms=missing,
            extra_terms=(), owner_bindings=((state.live_occurrences[0].occurrence_id,
                                              ("formal:cut",)),),
            remaining_resource_ids=(), used_resource_ids=(),
            live_columns=(1, 3, 4), forbidden_columns=(61_843,),
            protected_occurrence_ids=(state.live_occurrences[0].occurrence_id,),
            boundary_entries=(), goal_pairs=(), frontier_weight=3, live_weight=3,
            remaining_suffix_roles=("R1_consumer", "X_chart"),
            repair_required_terms=(), context_obstruction_charges=(),
        )
        self.assertEqual(literal_witness_counter(residual.missing_terms)[0][1], 2)
        self.assertEqual(witness_class_counter(residual.missing_terms)[0][1], 2)
        with self.assertRaisesRegex(Plan24RecordError, "typed obstruction"):
            ResidualDemand.create(
                attempt_id=identifier("empty-attempt"), pair_id=identifier("pair"),
                mode="atomic", arm_id=self.cut_id, failing_stage="repair",
                present_terms=(), required_terms=(), missing_terms=(), extra_terms=(),
                owner_bindings=(), remaining_resource_ids=(), used_resource_ids=(),
                live_columns=(), forbidden_columns=(), protected_occurrence_ids=(),
                boundary_entries=(), goal_pairs=(), frontier_weight=0, live_weight=0,
                remaining_suffix_roles=(), repair_required_terms=(),
                context_obstruction_charges=(),
            )

    def test_atomic_graph_binds_cancellation_owner_flow_and_resources(self) -> None:
        x = self.part_a
        y = self.part_b
        consumer = identifier("consumer")
        chart = identifier("atomic-chart")
        endpoints = (
            CancellationEndpoint.create(
                operation_id=consumer, operation_role="consumer",
                side="required", ordinal=0, witness=x,
            ),
            CancellationEndpoint.create(
                operation_id=consumer, operation_role="consumer",
                side="required", ordinal=1, witness=y,
            ),
            CancellationEndpoint.create(
                operation_id=consumer, operation_role="consumer",
                side="produced", ordinal=0, witness=y,
            ),
            CancellationEndpoint.create(
                operation_id=chart, operation_role="chart",
                side="produced", ordinal=0, witness=x,
            ),
        )
        endpoints = tuple(sorted(endpoints, key=lambda row: row.endpoint_id))
        x_required = next(row for row in endpoints
                          if row.witness == x and row.side == "required")
        x_produced = next(row for row in endpoints
                          if row.witness == x and row.side == "produced")
        y_required = next(row for row in endpoints
                          if row.witness == y and row.side == "required")
        y_produced = next(row for row in endpoints
                          if row.witness == y and row.side == "produced")
        edge = CancellationEdge.create(
            left_endpoint_id=min(x_required.endpoint_id, x_produced.endpoint_id),
            right_endpoint_id=max(x_required.endpoint_id, x_produced.endpoint_id),
            kind="internal_exact", gauge_adapter=None,
        )
        owner = OwnerFlowComponent.create(
            endpoint_ids=tuple(sorted(row.endpoint_id for row in endpoints)),
            input_owner_bindings=((y_required.endpoint_id, ("owner:y",)),),
            output_owner_bindings=((y_produced.endpoint_id, ("owner:y",)),),
        )
        pair_id = identifier("atomic-pair")
        normal = atomic_normal_form_id(pair_id, (y,), (y,))
        resource_before = self.resource_context("available")
        resource_after = self.resource_context("committed")
        variant = AtomicVariant.create(
            pair_id=pair_id, normal_form_id=normal, endpoints=endpoints,
            cancellation_edges=(edge,),
            external_required_endpoint_ids=(y_required.endpoint_id,),
            external_produced_endpoint_ids=(y_produced.endpoint_id,),
            owner_components=(owner,), resource_before=resource_before,
            resource_after=resource_after,
            pre_normalization_frontier=4, reduced_live_weight=2,
            status="executable", obstruction_reasons=(), exact_729_replay=True,
        )
        slot = AtomicPairSlot.create(
            pair_id=pair_id, consumer_row_id=identifier("consumer-row"),
            chart_row_id=identifier("chart-row"),
            raw_required_terms=tuple(sorted((x, y), key=lambda row: (
                row.term_key, witness_class_counter((row,)), row.term_sha256,
            ))),
            raw_produced_terms=tuple(sorted((x, y), key=lambda row: (
                row.term_key, witness_class_counter((row,)), row.term_sha256,
            ))),
            external_required_terms=(y,), external_produced_terms=(y,),
            normal_form_id=normal, variants=(variant,),
        )
        self.assertEqual(slot.variants[0].external_required_terms, (y,))
        with self.assertRaisesRegex(Plan24RecordError, "loses an endpoint"):
            replace(
                variant, external_produced_endpoint_ids=(x_produced.endpoint_id,),
                variant_id="0" * 64,
            )
        wrong_chart_after = ChartResourceContext.create(
            chart_item_id=identifier("wrong-atomic-chart"),
            leaves=resource_before.leaves,
            remaining_resource_ids=(),
            used_resource_ids=resource_before.resource_ids,
            transaction_status="committed",
        )
        other_leaf = ChartLeafResource.create(
            presentation_id=identifier("other-presentation"), orientation=1,
            goal_pair=(3, 4), active_columns=(3, 4),
            resource_ids=("resource:b",),
            source_context_id=identifier("other-leaf-context"),
            effect="consume_once",
        )
        wrong_universe_after = ChartResourceContext.create(
            chart_item_id=resource_before.chart_item_id,
            leaves=(other_leaf,), remaining_resource_ids=(),
            used_resource_ids=("resource:b",),
            transaction_status="committed",
        )
        for bad_after in (wrong_chart_after, wrong_universe_after):
            with self.subTest(resource_after=bad_after.resource_context_id), \
                    self.assertRaisesRegex(
                        Plan24RecordError, "resource effect",
                    ):
                replace(
                    variant, resource_after=bad_after,
                    variant_id="0" * 64,
                )

    def test_gauge_adapter_direction_is_literal(self) -> None:
        source = fake_witness("gauge-source", ((7, 1),), column=8)
        target = fake_witness(
            "gauge-target", ((7, 1),), column=8,
            factor_signs=(-1, -1, 1),
        )
        adapter = GaugeAdapter.create(
            source_witness=source, target_witness=target,
            factor_signs=(-1, -1, 1),
        )
        self.assertEqual(adapter.to_data()["direction"],
                         [source.term_sha256, target.term_sha256])
        with self.assertRaisesRegex(Plan24RecordError, "does not preserve"):
            replace(adapter, factor_signs=(-1, 1, 1), adapter_id="0" * 64)

    def test_atomic_gauge_edge_rejects_reversed_witness_direction(self) -> None:
        produced_source = fake_witness(
            "atomic-gauge-source", ((7, 1),), column=8,
        )
        required_target = fake_witness(
            "atomic-gauge-target", ((7, 1),), column=8,
            factor_signs=(-1, -1, 1),
        )
        passthrough = self.part_b
        consumer = identifier("gauge-consumer")
        chart = identifier("gauge-chart")
        endpoints = tuple(sorted((
            CancellationEndpoint.create(
                operation_id=consumer, operation_role="consumer",
                side="required", ordinal=0, witness=required_target,
            ),
            CancellationEndpoint.create(
                operation_id=consumer, operation_role="consumer",
                side="required", ordinal=1, witness=passthrough,
            ),
            CancellationEndpoint.create(
                operation_id=consumer, operation_role="consumer",
                side="produced", ordinal=0, witness=passthrough,
            ),
            CancellationEndpoint.create(
                operation_id=chart, operation_role="chart",
                side="produced", ordinal=0, witness=produced_source,
            ),
        ), key=lambda row: row.endpoint_id))
        required_gauge = next(
            row for row in endpoints if row.witness == required_target
        )
        produced_gauge = next(
            row for row in endpoints if row.witness == produced_source
        )
        required_passthrough = next(
            row for row in endpoints
            if row.witness == passthrough and row.side == "required"
        )
        produced_passthrough = next(
            row for row in endpoints
            if row.witness == passthrough and row.side == "produced"
        )
        reversed_adapter = GaugeAdapter.create(
            source_witness=required_target,
            target_witness=produced_source,
            factor_signs=(-1, -1, 1),
        )
        edge = CancellationEdge.create(
            left_endpoint_id=min(
                required_gauge.endpoint_id, produced_gauge.endpoint_id,
            ),
            right_endpoint_id=max(
                required_gauge.endpoint_id, produced_gauge.endpoint_id,
            ),
            kind="internal_gauge",
            gauge_adapter=reversed_adapter,
        )
        owner = OwnerFlowComponent.create(
            endpoint_ids=tuple(row.endpoint_id for row in endpoints),
            input_owner_bindings=((
                required_passthrough.endpoint_id, ("owner:gauge",),
            ),),
            output_owner_bindings=((
                produced_passthrough.endpoint_id, ("owner:gauge",),
            ),),
        )
        pair_id = identifier("reversed-gauge-pair")
        normal = atomic_normal_form_id(
            pair_id, (passthrough,), (passthrough,),
        )
        with self.assertRaisesRegex(Plan24RecordError, "loses an endpoint"):
            AtomicVariant.create(
                pair_id=pair_id,
                normal_form_id=normal,
                endpoints=endpoints,
                cancellation_edges=(edge,),
                external_required_endpoint_ids=(
                    required_passthrough.endpoint_id,
                ),
                external_produced_endpoint_ids=(
                    produced_passthrough.endpoint_id,
                ),
                owner_components=(owner,),
                resource_before=self.resource_context("available"),
                resource_after=self.resource_context("committed"),
                pre_normalization_frontier=4,
                reduced_live_weight=2,
                status="executable",
                obstruction_reasons=(),
                exact_729_replay=True,
            )

    def test_ordered_trace_stops_at_first_block_without_after_state(self) -> None:
        operation_r = identifier("r-operation")
        operation_x = identifier("x-operation")
        before = identifier("before")
        middle = identifier("middle")
        r_step = CausalStep.create(
            operation_id=operation_r, step_role="R1_consumer", status="applied",
            required_terms=(self.part_a,), produced_terms=(self.part_a,),
            missing_terms=(), consumed_occurrence_ids=(identifier("consumed"),),
            produced_occurrence_ids=(identifier("produced"),),
            gauge_adapter_ids=(), resource_before=None, resource_after=None,
            before_state_id=before, after_state_id=middle,
            pre_frontier_weight=3, post_live_weight=3, collision_columns=(),
        )
        x_step = CausalStep.create(
            operation_id=operation_x, step_role="X_chart", status="blocked",
            required_terms=(self.part_b,), produced_terms=(self.part_b,),
            missing_terms=(self.part_b,), consumed_occurrence_ids=(),
            produced_occurrence_ids=(), gauge_adapter_ids=(),
            resource_before=self.resource_context("available"), resource_after=None,
            before_state_id=middle, after_state_id=None,
            pre_frontier_weight=3, post_live_weight=None, collision_columns=(),
        )
        trace = OrderedCommonTrace.create(
            pair_id=identifier("ordered-pair"), order="R_then_X",
            starting_prerequisites=(self.part_a,), steps=(r_step, x_step),
            first_blocked_step="X_chart",
            raw_required_terms=(self.part_a,), raw_produced_terms=(self.part_a,),
            reduced_required_terms=(self.part_a,),
            reduced_produced_terms=(self.part_a,),
            cancellation_endpoints=(), cancellation_edges=(),
            resource_effect_ids=("resource:a",),
            complete_missing_terms=(self.part_b,), intermediate_frontier=3,
            classifications=("nonjoinable_with_exact_residual",), status="blocked",
        )
        self.assertEqual(trace.steps[-1].after_state_id, None)
        with self.assertRaisesRegex(Plan24RecordError, "first block"):
            replace(trace, first_blocked_step="R1_consumer", trace_id="0" * 64)

    def test_service_join_retains_extra_outputs_and_rejects_false_success(self) -> None:
        join = ServiceJoin.create(
            schedule_row_id=identifier("schedule-row"), schedule_ordinal=4,
            service_id=identifier("service"), seam=SERVICE_SEAMS[2],
            required_terms=(self.part_a,), produced_terms=(self.part_a,),
            gauge_adapter_ids=(), before_state_id=identifier("join-before"),
            after_state_id=None, missing_terms=(self.part_b,),
            extra_output_terms=(self.source,), context_conflict_ids=(),
            status="suffix_replay_failure", circular=False,
            exact_729_replay=True, conditional_suffix_success=False,
        )
        self.assertEqual(join.extra_output_terms, (self.source,))
        with self.assertRaisesRegex(Plan24RecordError, "complete sides"):
            replace(
                join, status="conditional_suffix", conditional_suffix_success=True,
                join_id="0" * 64,
            )

    def test_three_manifests_and_cursor_bind_first_unvisited_row(self) -> None:
        static = StaticExperimentManifest.create(
            upstream_ids=(("cut", identifier("cut-atlas")),),
            structural_counts=(("pairs", 12),),
            caps=(("peak", 32),), negative_control_ids=(),
        )
        atomic = AtomicVariantManifest.create(
            static_manifest_id=static.manifest_id,
            slot_ids=(identifier("slot"),),
            normal_form_ids=(identifier("normal"),),
            variant_ids=(identifier("variant"),),
        )
        schedule = ServiceScheduleManifest.create(
            static_manifest_id=static.manifest_id,
            atomic_variant_manifest_id=atomic.manifest_id,
            residual_atlas_id=identifier("residual-atlas"),
            ingress_atlas_id=identifier("ingress"), total_rows=10,
            ordering_rule="literal tuple order", ordering_digest=identifier("order"),
            payload_digest=identifier("payload"), seam_names=SERVICE_SEAMS,
        )
        cursor = InclusiveServiceCursor.create(
            cut_atlas_id=identifier("cut-atlas"),
            contract_atlas_id=identifier("contract-atlas"),
            ingress_atlas_id=identifier("ingress"),
            environment_id=identifier("environment"),
            static_manifest_id=static.manifest_id,
            atomic_variant_manifest_id=atomic.manifest_id,
            service_schedule_manifest_id=schedule.manifest_id,
            pair_id=identifier("pair"), normal_form_id=identifier("normal"),
            atomic_variant_id=None, residual_id=identifier("residual"),
            arm_id=self.cut_id, mode="R_then_X", seam=SERVICE_SEAMS[0],
            produced_gauge_choice_id=identifier("exact-choice"),
            total_schedule_rows=10, ordering_digest=schedule.ordering_digest,
            payload_digest=schedule.payload_digest,
            next_schedule_row_id=identifier("row:3"),
            next_service_id=identifier("service:3"), next_service_ordinal=3,
            processed_count=3, invocation_start_ordinal=0,
            invocation_attempt_count=3,
            processed_prefix_digest=identifier("prefix"),
            retained_result_ids=(), retained_residual_ids=(identifier("residual"),),
            maximum_attempts=MAX_SERVICE_JOIN_ATTEMPTS,
            maximum_output_bytes=MAX_SERIALIZED_OUTPUT_BYTES,
            serialized_output_bytes=100, stop_reason="output_byte_cap",
        )
        self.assertTrue(cursor.to_data()["inclusive_first_unvisited"])
        with self.assertRaisesRegex(Plan24RecordError, "stale, exclusive"):
            replace(cursor, processed_count=2, cursor_id="0" * 64)


if __name__ == "__main__":
    unittest.main()
