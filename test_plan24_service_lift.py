#!/usr/bin/env python3
"""Focused hostile tests for Plan 24's exact service-context lift."""

from __future__ import annotations

from dataclasses import replace
from itertools import permutations
from types import SimpleNamespace
import copy
import unittest
from unittest.mock import patch

from plan14_records import add_sparse
from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from plan24_fixture_data import PROTECTED_ANCHOR_COLUMNS, PROTECTED_M_COLUMN
from plan24_records import (
    ChartLeafResource, ChartResourceContext, FormalObligation, PairModeAttempt,
    PrefixAdmissibility, RelativeOccurrence, RelativePostExpansionState,
    SuffixOperandRow,
)
from u3_branch import stable_digest
from u3_plan20_ports import LiteralOperation
import u3_plan24_ingress as ingress
from u3_plan24_lift import ConditionalRepairResult, replay_ordered_arm_detail
from u3_plan24_residuals import (
    DirectRouteOutcome, compile_direct_residual_atlas,
)
from u3_plan24_service_lift import (
    Plan24ServiceLiftError, ServiceReplayBindings,
    compile_service_context_atlas, _normalize, _stable_provenance,
    _trace_cancellations,
)


def _id(label: str) -> str:
    return stable_digest({"plan24-service-lift-test": label})


def _vector(*indices: int) -> tuple[int, ...]:
    return tuple(1 if index in indices else 0 for index in range(9))


def _witness(first, second, third) -> TermWitness:
    from exact_linalg import Z
    from tensor_scheme import MatrixFormat, RankOneTerm
    from u3_compiler import compile_columns
    from u3_plan18_cover import witness_from_rank_one

    factors = (tuple(first), tuple(second), tuple(third))
    masks = tuple(sum(1 << index for index, value in enumerate(factor) if value)
                  for factor in factors)
    column = next(
        row.index for row in compile_columns()
        if row.factor_support_masks == masks
    )
    return witness_from_rank_one(
        column,
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), factors),
    )


def _occurrence(witness, owners, origin, operation=None, provenance=()):
    return RelativeOccurrence.create(
        instance_ordinal=0, witness=witness, owners=tuple(sorted(owners)),
        origin=origin, operation_id=operation,
        provenance_ids=tuple(sorted(provenance)),
    )


class _Fixture:
    def __init__(self) -> None:
        u0, u1, u2, _u3 = (_vector(index) for index in range(4))
        # Keep this synthetic local relation away from the real named
        # source's sealed-anchor columns; factor spaces are independent, so
        # reusing basis labels across them does not change the test algebra.
        v4, v5 = _vector(0), _vector(1)
        w0, w1 = _vector(0), _vector(1)
        w01 = _vector(0, 1)
        self.source_input = _witness(_vector(0, 1), v4, w01)
        self.hole = _witness(_vector(0, 1), v5, w01)
        self.a_plus = _witness(u0, _vector(0, 1), w01)
        self.cooutput = _witness(u1, _vector(0, 1), w01)
        self.left = _witness(u0, v5, w01)
        self.spare = _witness(u0, v4, w01)
        self.consumer_output = _witness(u0, v5, w0)
        self.consumer_extra = _witness(u0, v5, w1)
        self.donor = _witness(_vector(1, 2), v4, w01)
        self.missing = _witness(u1, v4, w01)
        self.extra = _witness(u2, v4, w01)
        self.chart_output = _witness(u1, v4, w0)
        self.chart_extra = _witness(u1, v4, w1)
        self.bad_compensator = _witness(u0, v4, w01)
        self.cut_id = _id("cut")
        self.entrance_id = _id("entrance")
        self.expansion_id = _id("expansion")
        self.repair_id = _id("repair")
        self.pair_id = _id("pair")
        self.trace_id = _id("trace")
        self.source_future_id = _id("source-future")
        self.provenance_id = _id("cut-provenance")

        self.obligation = FormalObligation.create(
            witness=self.hole, formal_owner_id="formal:synthetic",
            cut_id=self.cut_id, entrance_operation_id=self.entrance_id,
            provenance_ids=tuple(sorted((
                self.cut_id, self.entrance_id, self.provenance_id,
            ))),
        )
        donor_occurrence = _occurrence(
            self.donor, ("owner:donor",), "named_source",
        )
        left_occurrence = _occurrence(
            self.left, ("formal:synthetic", "owner:source"),
            "A_expansion", self.expansion_id, (self.expansion_id,),
        )
        spare_occurrence = _occurrence(
            self.spare, ("formal:synthetic", "owner:source"),
            "A_expansion", self.expansion_id, (self.expansion_id,),
        )
        cooutput_occurrence = _occurrence(
            self.cooutput, ("formal:synthetic", "owner:source"),
            "arm_cooutput", self.entrance_id,
            (self.cut_id, self.entrance_id, self.provenance_id),
        )
        live = tuple(sorted(
            (donor_occurrence, left_occurrence, spare_occurrence,
             cooutput_occurrence),
            key=lambda row: (
                row.witness.term_key,
                full_witness_class_id(row.witness),
                row.instance_ordinal, row.occurrence_id,
            ),
        ))
        source_entries = term_sum((self.source_input, self.donor))
        self.prefix = RelativePostExpansionState.create(
            arm_id=self.cut_id, source_future_id=self.source_future_id,
            live_occurrences=live, formal_obligation=self.obligation,
            source_tensor_entries=source_entries,
            conditional_tensor_entries=add_sparse(
                source_entries, self.hole.entries,
            ),
            boundary_entries=(), goal_pairs=(),
            remaining_resource_ids=(), used_resource_ids=(),
            path_ids=(self.entrance_id, self.expansion_id),
            step_kinds=("relative", "macro"),
            step_roles=("formal_A_entrance", "direct_A_expansion"),
            peak_weight=4,
        )

        source_terms = tuple(sorted((
            SimpleNamespace(
                witness=self.source_input, owners=("owner:source",),
            ),
            SimpleNamespace(witness=self.donor, owners=("owner:donor",)),
        ), key=lambda row: row.witness.term_key))
        source_view = SimpleNamespace(
            terms=source_terms, peak_weight=2,
        )
        self.expansion = LiteralOperation(
            self.expansion_id, "tier1_producer_transport_composite",
            _id("expansion-family"), (self.a_plus,),
            tuple(sorted((self.left, self.spare),
                         key=lambda row: row.term_key)),
            "synthetic",
        )
        self.repair = LiteralOperation(
            self.repair_id, "tier1_producer_transport_composite",
            _id("repair-family"), (self.spare,), (self.spare,),
            "synthetic",
        )
        self.foundation = SimpleNamespace(
            source_state=SimpleNamespace(view=source_view),
            direct_a_expansion_operation_id=self.expansion_id,
            repair_operation_id=self.repair_id,
            operation_by_id={
                self.expansion_id: self.expansion,
                self.repair_id: self.repair,
            },
        )
        protected_columns = set(PROTECTED_ANCHOR_COLUMNS) | {
            PROTECTED_M_COLUMN
        }
        source_protected = tuple(sorted((
            (row.witness, tuple(row.owners)) for row in source_terms
            if row.witness.column in protected_columns
        ), key=lambda row: row[0].column))
        post_protected = tuple(sorted((
            (row.witness, tuple(row.owners))
            for row in self.prefix.live_occurrences
            if row.witness.column in protected_columns
        ), key=lambda row: row[0].column))
        assert source_protected == post_protected
        self.prefix_admissibility = PrefixAdmissibility.create(
            arm_id=self.prefix.arm_id,
            prefix_state_id=self.prefix.state_id,
            entrance_operation_id=self.entrance_id,
            source_protected_bindings=source_protected,
            post_protected_bindings=post_protected,
            changed_protected_columns=(), status="admissible",
            reason="ready",
        )
        source_binding = SimpleNamespace(
            witness=self.source_input, owners=("owner:source",),
        )
        self.cut = SimpleNamespace(
            cut_id=self.cut_id, operation_id=self.entrance_id,
            source_present=(source_binding,), missing_witness=self.hole,
            produced_terms=tuple(sorted(
                (self.a_plus, self.cooutput), key=lambda row: row.term_key,
            )),
            a_plus_witness=self.a_plus,
            provenance_ids=(self.provenance_id,),
        )
        leaf = ChartLeafResource.create(
            presentation_id=_id("leaf"), orientation=1,
            goal_pair=(0, 1), active_columns=(self.missing.column,),
            resource_ids=("resource:leaf",),
            source_context_id=_id("leaf-context"), effect="consume_once",
        )
        resources = ChartResourceContext.create(
            chart_item_id=_id("chart-item"), leaves=(leaf,),
            remaining_resource_ids=("resource:leaf",),
            used_resource_ids=(), transaction_status="available",
        )
        self.consumer = SuffixOperandRow.create(
            operation_id=_id("consumer"), operand_kind="R1_consumer",
            required_terms=(self.left,),
            produced_terms=tuple(sorted(
                (self.consumer_output, self.consumer_extra),
                key=lambda row: row.term_key,
            )),
            distinguished_required_class_id=full_witness_class_id(self.left),
            orientation=1, chart_resources=None, provenance_ids=(),
        )
        self.chart = SuffixOperandRow.create(
            operation_id=resources.chart_item_id, operand_kind="X_chart",
            required_terms=(self.missing,),
            produced_terms=tuple(sorted(
                (self.chart_output, self.chart_extra),
                key=lambda row: row.term_key,
            )),
            distinguished_required_class_id=full_witness_class_id(self.missing),
            orientation=1, chart_resources=resources, provenance_ids=(),
        )
        self.pair = SimpleNamespace(
            pair_id=self.pair_id, consumer_row_id=self.consumer.row_id,
            chart_row_id=self.chart.row_id,
        )
        self.interface = SimpleNamespace(
            atlas_id=_id("interface-atlas"), foundation=self.foundation,
            prefixes=(self.prefix,),
            prefix_admissibilities=(self.prefix_admissibility,),
            consumer_operands=(self.consumer,),
            chart_operands=(self.chart,), pair_cells=(self.pair,),
            source_cut_atlas=SimpleNamespace(cuts=(self.cut,)),
        )
        self.composition = SimpleNamespace(
            atlas_id=_id("composition-atlas"),
            source_interface=self.interface,
            ordered_traces=(SimpleNamespace(
                pair_id=self.pair_id, order="R_then_X",
                trace_id=self.trace_id,
            ),),
            pair_slots=(),
        )

        detail = replay_ordered_arm_detail(
            self.prefix, self.consumer, self.chart,
            order="R_then_X", pair_id=self.pair_id,
            common_trace_id=self.trace_id,
            prefix_admissibility=self.prefix_admissibility,
            foundation=self.foundation,
        )
        assert detail.attempt.status == "blocked"
        assert detail.attempt.failed_stage == "X_chart"
        self.outcome = DirectRouteOutcome.create(
            attempt=detail.attempt, seam_state=detail.seam_state,
            required_terms=self.chart.required_terms, present_terms=(),
            missing_terms=(self.missing,), extra_terms=(),
            remaining_suffix_roles=(
                "X_chart", "conditional_repair_preflight",
            ),
            repair_required_terms=(self.spare,),
            protected_occurrence_ids=(), forbidden_columns=(),
            context_obstruction_charges=(), route_status="blocked",
            failing_stage="X_chart",
            failure_reason="required_exact_source_absent",
            replay_result_id=detail.attempt.attempt_id,
        )
        self.direct = compile_direct_residual_atlas(
            (self.outcome,), expected_logical_trials=1,
        )

    def service(self, label, required, produced):
        return SimpleNamespace(
            service_id=_id("service:" + label),
            operation=SimpleNamespace(
                required_terms=tuple(required), produced_terms=tuple(produced),
            ),
            source_adaptation_ids=(), provenance_ids=(),
        )

    def service_foundation(self, *services):
        return ingress.compile_ingress_foundation(SimpleNamespace(
            atlas_id=_id("ingress-atlas:" + ":".join(
                service.service_id for service in services
            )),
            services=tuple(services), adaptations=(), incidences=(),
        ))


def _successful_repair(state, foundation):
    repair = foundation.operation_by_id[foundation.repair_operation_id]
    wanted = repair.required_terms[0]
    selected = next(
        row for row in state.live_occurrences if row.witness == wanted
    )
    working = [
        row for row in state.live_occurrences
        if row.occurrence_id != selected.occurrence_id
    ]
    produced = repair.produced_terms[0]
    produced_occurrence = RelativeOccurrence.create(
        instance_ordinal=sum(
            full_witness_class_id(row.witness)
            == full_witness_class_id(produced)
            for row in working
        ),
        witness=produced, owners=selected.owners, origin="fixed_repair",
        operation_id=repair.operation_id,
        provenance_ids=(repair.operation_id,),
    )
    working.append(produced_occurrence)
    live = tuple(sorted(working, key=lambda row: (
        row.witness.term_key, full_witness_class_id(row.witness),
        row.instance_ordinal, row.occurrence_id,
    )))
    after = RelativePostExpansionState.create(
        arm_id=state.arm_id, source_future_id=state.source_future_id,
        live_occurrences=live,
        formal_obligation=state.formal_obligation,
        source_tensor_entries=state.source_tensor_entries,
        conditional_tensor_entries=state.conditional_tensor_entries,
        boundary_entries=state.boundary_entries,
        goal_pairs=state.goal_pairs,
        remaining_resource_ids=state.remaining_resource_ids,
        used_resource_ids=state.used_resource_ids,
        path_ids=state.path_ids + (repair.operation_id,),
        step_kinds=state.step_kinds + ("preflight",),
        step_roles=state.step_roles + ("conditional_repair_preflight",),
        peak_weight=state.peak_weight,
    )
    return ConditionalRepairResult(
        True, "ready", after, (), (), _id("repair-result:" + state.state_id),
    )


class Plan24ServiceLiftTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.fixture = _Fixture()
        cls.atlas = compile_service_context_atlas(
            cls.fixture.direct, cls.fixture.composition,
            cls.fixture.interface,
        )

    def test_legacy_provenance_labels_are_filtered_at_every_service_step(
        self,
    ) -> None:
        operation_id = _id("provenance-root")
        ancestry_id = _id("provenance-ancestry")
        self.assertEqual(
            _stable_provenance(
                operation_id,
                ("legacy descriptive label", ancestry_id),
            ),
            tuple(sorted((operation_id, ancestry_id))),
        )
        with self.assertRaisesRegex(
            Plan24ServiceLiftError, "stable provenance root",
        ):
            _stable_provenance("legacy descriptive operation")

    def test_service_cancellation_is_permutation_and_opaque_id_invariant(
        self,
    ) -> None:
        basis = _vector(0, 1)
        different = tuple(
            1 if index == 0 else -1 if index == 1 else 0
            for index in range(9)
        )
        negated = tuple(-value for value in basis)
        second, third = _vector(4), _vector(1)
        a = _witness(different, second, third)
        b = _witness(basis, second, third)
        minus_b = _witness(negated, second, third)
        self.assertEqual(a.column, b.column)
        self.assertEqual(b.column, minus_b.column)

        rows = None
        for nonce in range(1_000):
            candidate = (
                _occurrence(a, (f"owner:a:{nonce}",), "named_source"),
                _occurrence(b, (f"owner:b:{nonce}",), "named_source"),
                _occurrence(
                    minus_b, (f"owner:minus-b:{nonce}",), "named_source",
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
            normalized, collisions, ambiguities = _normalize(permutation)
            self.assertIsNotNone(normalized)
            assert normalized is not None
            self.assertEqual(tuple(row.witness for row in normalized), (a,))
            self.assertEqual(collisions, ())
            self.assertEqual(ambiguities, ())
            self.assertEqual(
                _trace_cancellations(permutation), (expected_pair,),
            )

    def test_service_owner_distinct_surplus_cancellation_is_ambiguous(
        self,
    ) -> None:
        basis = _vector(0)
        negated = tuple(-1 if index == 0 else 0 for index in range(9))
        second, third = _vector(4), _vector(1)
        b = _witness(basis, second, third)
        minus_b = _witness(negated, second, third)
        rows = (
            _occurrence(b, ("owner:first",), "named_source"),
            _occurrence(b, ("owner:second",), "named_source"),
            _occurrence(minus_b, ("owner:opposite",), "named_source"),
        )
        for permutation in permutations(rows):
            normalized, collisions, ambiguities = _normalize(permutation)
            self.assertIsNone(normalized)
            self.assertEqual(collisions, (b.column,))
            self.assertEqual(ambiguities, (b.column,))
            self.assertEqual(_trace_cancellations(permutation), ())

    def _schedule(self, *services):
        foundation = self.fixture.service_foundation(*services)
        residuals = tuple(
            row for row in self.fixture.direct.residuals
            if row.residual_id in self.atlas.operational_positive_residual_ids
        )
        return ingress.compile_service_schedule(
            residuals=residuals, seam_contexts=self.atlas.contexts,
            foundation=foundation,
            static_manifest_id=_id("static-manifest"),
            atomic_variant_manifest_id=_id("atomic-manifest"),
            residual_atlas_id=self.fixture.direct.atlas_id,
        )

    def test_only_causally_reached_seams_are_materialized(self) -> None:
        self.assertEqual(
            {row.seam for row in self.atlas.contexts},
            {
                "before_formal_entrance", "before_A_expansion",
                "before_first_pair_step", "between_pair_steps",
            },
        )
        self.assertNotIn(
            "before_conditional_repair",
            {row.seam for row in self.atlas.contexts},
        )
        self.assertTrue(all(
            full_witness_class_id(row.formal_hole_witness)
            not in {full_witness_class_id(item.witness)
                    for item in row.live_occurrences}
            for row in self.atlas.contexts
        ))
        self.assertTrue(all(
            row.circular_service_ids for row in self.atlas.contexts
        ))

    def test_service_route_peak_starts_at_live_source_weight(self) -> None:
        fixture = _Fixture()
        fixture.foundation.source_state.view.peak_weight = 7
        atlas = compile_service_context_atlas(
            fixture.direct, fixture.composition, fixture.interface,
        )
        source_weight = len(fixture.foundation.source_state.view.terms)
        source_contexts = tuple(
            row for row in atlas.contexts
            if row.seam == "before_formal_entrance"
        )
        self.assertTrue(source_contexts)
        self.assertTrue(all(
            row.peak_weight == source_weight for row in source_contexts
        ))
        expected_peaks = {
            "before_formal_entrance": 2,
            "before_A_expansion": 3,
            "before_first_pair_step": 4,
            "between_pair_steps": 5,
        }
        self.assertEqual(
            {
                seam: {row.peak_weight for row in atlas.contexts
                       if row.seam == seam}
                for seam in expected_peaks
            },
            {seam: {peak} for seam, peak in expected_peaks.items()},
        )

    def test_recomputed_outer_id_cannot_hide_a_dropped_causal_seam(self) -> None:
        for seam in ("before_A_expansion", "between_pair_steps"):
            with self.subTest(seam=seam):
                removed_ids = {
                    row.context.context_id for row in self.atlas.bindings
                    if row.context.seam == seam
                }
                hostile = object.__new__(type(self.atlas))
                values = {
                    "direct_residual_atlas_id": (
                        self.atlas.direct_residual_atlas_id
                    ),
                    "composition_atlas_id": self.atlas.composition_atlas_id,
                    "interface_atlas_id": self.atlas.interface_atlas_id,
                    "operational_positive_residual_ids": (
                        self.atlas.operational_positive_residual_ids
                    ),
                    "contexts": tuple(
                        row for row in self.atlas.contexts
                        if row.context_id not in removed_ids
                    ),
                    "bindings": tuple(
                        row for row in self.atlas.bindings
                        if row.context.context_id not in removed_ids
                    ),
                }
                for name, value in values.items():
                    object.__setattr__(hostile, name, value)
                object.__setattr__(
                    hostile, "atlas_id", stable_digest(hostile._payload()),
                )
                with self.assertRaisesRegex(
                    Plan24ServiceLiftError, "omits|causal seam",
                ):
                    hostile.__post_init__()

    def test_pre_entrance_service_replays_full_prefix_pair_and_resources(self):
        provider = self.fixture.service(
            "good", (self.fixture.donor,),
            (self.fixture.missing, self.fixture.extra),
        )
        schedule = self._schedule(provider)
        first = schedule.row_at(0)
        self.assertEqual(first.seam, "before_formal_entrance")
        seen = []

        def repair(state, foundation):
            seen.append(state)
            return _successful_repair(state, foundation)

        callback = ServiceReplayBindings(self.atlas)
        with patch("u3_plan24_lift.conditional_repair_preflight", repair), \
                patch("u3_plan24_service_lift.conditional_repair_preflight",
                      repair):
            join = ingress.evaluate_service_join(
                schedule, 0, replay=callback,
            )
        self.assertEqual(join.status, "conditional_suffix")
        self.assertTrue(join.conditional_suffix_success)
        self.assertEqual(len(seen), 1)
        final_prefix = seen[0]
        self.assertEqual(final_prefix.remaining_resource_ids, ())
        self.assertEqual(final_prefix.used_resource_ids, ("resource:leaf",))
        self.assertEqual(final_prefix.step_roles[:3], (
            "inherited_service", "formal_A_entrance",
            "direct_A_expansion",
        ))
        self.assertEqual(final_prefix.step_roles.count("inherited_service"), 1)
        self.assertTrue(any(
            row.witness == self.fixture.extra
            and row.origin == "inherited_service"
            for row in final_prefix.live_occurrences
        ))

    def test_formal_prefix_cannot_hide_a_consumed_service_extra(self):
        # donor = missing + extra, so adjoining source_input on both sides
        # gives an exact service whose second extra is then consumed by the
        # mandatory formal entrance.  A later prefix failure must not mask
        # that loss under a more generic suffix status.
        provider = self.fixture.service(
            "prefix-consumes-extra",
            (self.fixture.donor, self.fixture.source_input),
            (self.fixture.missing, self.fixture.extra,
             self.fixture.source_input),
        )
        schedule = self._schedule(provider)
        ordinal = next(
            index for index in range(len(schedule))
            if schedule.row_at(index).seam == "before_formal_entrance"
        )
        with patch(
            "u3_plan24_lift.conditional_repair_preflight",
            _successful_repair,
        ), patch(
            "u3_plan24_service_lift.conditional_repair_preflight",
            _successful_repair,
        ):
            join, transaction = ingress._evaluate_service_join_detail(
                schedule, ordinal,
                replay=ServiceReplayBindings(self.atlas),
            )
        self.assertEqual(join.status, "extra_output_obstruction")
        trace = transaction.suffix_trace
        assert trace is not None
        fate_by_witness = {
            witness_id: fate
            for witness_id, _occurrence_id, fate
            in trace.extra_output_fates
        }
        self.assertEqual(
            fate_by_witness[self.fixture.source_input.term_sha256],
            "consumed_or_canceled",
        )
        self.assertEqual(
            fate_by_witness[self.fixture.extra.term_sha256], "survives",
        )

    def test_suffix_trace_rejects_splices_fate_forgery_and_false_status(self):
        provider = self.fixture.service(
            "trace-hostile", (self.fixture.donor,),
            (self.fixture.missing, self.fixture.extra),
        )
        schedule = self._schedule(provider)
        callback = ServiceReplayBindings(self.atlas)
        with patch(
            "u3_plan24_lift.conditional_repair_preflight",
            _successful_repair,
        ), patch(
            "u3_plan24_service_lift.conditional_repair_preflight",
            _successful_repair,
        ):
            _join, transaction = ingress._evaluate_service_join_detail(
                schedule, 0, replay=callback,
            )
        trace = transaction.suffix_trace
        self.assertIsNotNone(trace)
        assert trace is not None and trace.steps and trace.extra_output_fates

        spliced_step = replace(
            trace.steps[0], before_state_id=_id("forged-before-state"),
        )
        with self.assertRaises(ingress.Plan24IngressError):
            replace(trace, steps=(spliced_step, *trace.steps[1:]))

        witness_id, occurrence_id, fate = trace.extra_output_fates[0]
        with self.assertRaises(ingress.Plan24IngressError):
            replace(trace, extra_output_fates=((
                _id("wrong-extra-witness"), occurrence_id, fate,
            ),))

        with self.assertRaises(ingress.Plan24IngressError):
            replace(trace, status="suffix_replay_failure")

        formal_step = next(
            row for row in trace.steps
            if row.step_role == "formal_A_entrance"
        )
        with self.assertRaises(ingress.Plan24IngressError):
            replace(
                formal_step,
                after_occurrences=formal_step.before_occurrences,
                after_state_id=_id("forged-formal-after-state"),
            )
        with self.assertRaises(ingress.Plan24IngressError):
            replace(
                formal_step,
                produced_occurrences=formal_step.produced_occurrences[:-1],
            )
        materialized_hole = _occurrence(
            self.fixture.hole, ("formal:synthetic",), "formal_arm",
            self.fixture.entrance_id, (self.fixture.entrance_id,),
        )
        with self.assertRaises(ingress.Plan24IngressError):
            replace(
                formal_step,
                before_occurrences=tuple(sorted((
                    *formal_step.before_occurrences, materialized_hole,
                ), key=lambda row: (
                    row.witness.term_key,
                    full_witness_class_id(row.witness),
                    row.instance_ordinal, row.occurrence_id,
                ))),
            )
        sign_changed_hole = _witness(
            tuple(-value for value in self.fixture.hole.factors[0]),
            self.fixture.hole.factors[1], self.fixture.hole.factors[2],
        )
        with self.assertRaises(ingress.Plan24IngressError):
            replace(
                formal_step, relative_formal_witness=sign_changed_hole,
            )

        with self.assertRaises(ingress.Plan24IngressError):
            replace(
                trace,
                final_state_id=None,
                final_occurrences=None,
                final_remaining_resource_ids=None,
                final_used_resource_ids=None,
                after_state_id=None,
                status="suffix_replay_failure",
                extra_output_fates=tuple(
                    (extra_witness_id, extra_occurrence_id,
                     "live_at_injection")
                    for extra_witness_id, extra_occurrence_id, _fate
                    in trace.extra_output_fates
                ),
            )

    def test_consumed_extra_overrides_a_later_prefix_failure(self):
        provider = self.fixture.service(
            "prefix-consumes-extra",
            (self.fixture.source_input, self.fixture.donor),
            tuple(sorted((
                self.fixture.source_input,
                self.fixture.missing,
                self.fixture.extra,
            ), key=lambda row: row.term_key)),
        )
        self.assertEqual(
            term_sum(provider.operation.required_terms),
            term_sum(provider.operation.produced_terms),
        )
        schedule = self._schedule(provider)
        ordinal = next(
            index for index in range(len(schedule))
            if schedule.row_at(index).seam == "before_formal_entrance"
        )
        with patch(
            "u3_plan24_service_lift._apply_expansion",
            return_value=(None, (), "formal_obligation_contamination"),
        ):
            join, transaction = ingress._evaluate_service_join_detail(
                schedule, ordinal, replay=ServiceReplayBindings(self.atlas),
            )
        self.assertEqual(join.status, "extra_output_obstruction")
        trace = transaction.suffix_trace
        self.assertIsNotNone(trace)
        assert trace is not None
        self.assertEqual(trace.status, "extra_output_obstruction")
        self.assertEqual(trace.steps[-1].step_role, "direct_A_expansion")
        self.assertEqual(trace.steps[-1].status, "blocked")
        fates = {
            witness_id: fate
            for witness_id, _occurrence_id, fate
            in trace.extra_output_fates
        }
        self.assertEqual(
            fates[self.fixture.source_input.term_sha256],
            "consumed_or_canceled",
        )
        self.assertEqual(
            fates[self.fixture.extra.term_sha256], "survives",
        )

    def test_tail_only_false_positive_is_rejected_by_formal_prefix(self):
        bad = self.fixture.service(
            "consumes-entrance-source", (self.fixture.source_input,),
            (self.fixture.missing, self.fixture.bad_compensator),
        )
        schedule = self._schedule(bad)
        ordinal = next(
            index for index in range(len(schedule))
            if schedule.row_at(index).seam == "before_formal_entrance"
        )
        join = ingress.evaluate_service_join(
            schedule, ordinal, replay=ServiceReplayBindings(self.atlas),
        )
        self.assertEqual(join.status, "suffix_replay_failure")
        self.assertIn(
            self.fixture.source_input.term_sha256,
            {row.term_sha256 for row in join.missing_terms},
        )

    def test_formal_hole_in_an_already_applied_state_is_rejected(self):
        binding = next(
            row for row in self.atlas.bindings
            if row.context.seam == "before_formal_entrance"
        )
        provider = self.fixture.service(
            "good", (self.fixture.donor,),
            (self.fixture.missing, self.fixture.extra),
        )
        schedule = self._schedule(provider)
        row = schedule.row_at(0)
        residual, context, match, _service = schedule.objects_at(0)
        from u3_plan18_cover import negate_witness
        opposite = negate_witness(self.fixture.hole)
        applied_rows = tuple(sorted((
            *(ingress._AppliedOccurrence(
                item.witness, item.owners, item.occurrence_id,
            ) for item in context.live_occurrences),
            ingress._AppliedOccurrence(
                self.fixture.hole, ("owner:hostile",), None,
            ),
            ingress._AppliedOccurrence(
                opposite, ("owner:hostile",), None,
            ),
        ), key=lambda item: (
            item.witness.term_key,
            "" if item.source_occurrence_id is None
            else item.source_occurrence_id,
        )))
        payload = {
            "schema": "plan24_applied_service_state_v1",
            "before_state_id": context.before_state_id,
            "service_id": row.service_id,
            "terms": [[
                item.witness.term_sha256, list(item.owners),
                item.source_occurrence_id,
            ] for item in applied_rows],
        }
        hostile = ingress.AppliedServiceState(
            stable_digest(payload), applied_rows, len(applied_rows),
        )
        outcome = ServiceReplayBindings(self.atlas)(
            row, context, residual, hostile, match,
        )
        self.assertEqual(outcome.status, "protected_context_conflict")
        self.assertTrue(outcome.context_conflict_ids)
        self.assertEqual(binding.context.context_id, context.context_id)

    def test_a_second_service_is_rejected_even_if_callback_is_called_directly(self):
        binding = next(
            row for row in self.atlas.bindings
            if row.context.seam == "before_first_pair_step"
        )
        base = binding.seam_state
        assert type(base) is RelativePostExpansionState
        already_serviced = RelativePostExpansionState.create(
            arm_id=base.arm_id, source_future_id=base.source_future_id,
            live_occurrences=base.live_occurrences,
            formal_obligation=base.formal_obligation,
            source_tensor_entries=base.source_tensor_entries,
            conditional_tensor_entries=base.conditional_tensor_entries,
            boundary_entries=base.boundary_entries,
            goal_pairs=base.goal_pairs,
            remaining_resource_ids=base.remaining_resource_ids,
            used_resource_ids=base.used_resource_ids,
            path_ids=base.path_ids + (_id("old-service"),),
            step_kinds=base.step_kinds + ("context",),
            step_roles=base.step_roles + ("inherited_service",),
            peak_weight=base.peak_weight,
        )
        hostile_binding = copy.copy(binding)
        object.__setattr__(hostile_binding, "seam_state", already_serviced)
        provider = self.fixture.service(
            "good", (self.fixture.donor,),
            (self.fixture.missing, self.fixture.extra),
        )
        schedule = self._schedule(provider)
        ordinal = next(
            index for index in range(len(schedule))
            if schedule.row_at(index).seam == "before_first_pair_step"
        )
        residual, context, match, service = schedule.objects_at(ordinal)
        applied = ingress._apply_service(
            context, residual, service,
        ).state
        assert applied is not None
        callback = ServiceReplayBindings(self.atlas)
        callback._bindings[context.context_id] = hostile_binding
        with self.assertRaisesRegex(
            Plan24ServiceLiftError, "second inherited service",
        ):
            callback(
                schedule.row_at(ordinal), context, residual, applied, match,
            )


if __name__ == "__main__":
    unittest.main()
