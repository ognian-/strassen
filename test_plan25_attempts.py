#!/usr/bin/env python3
"""Focused semantic tests for the compact Plan-25 attempt kernel."""

from __future__ import annotations

from collections import defaultdict
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from u3_plan18_cover import negate_witness
from plan24_records import RelativeOccurrence
from test_plan25_replay import _fixture, _id, _middle
from u3_plan25_attempts import (
    PairedCollapsedOutcome, _CollapsedState, _collapsed_apply,
    _canonical_occurrences, _collapsed_service_stage, _event_from_relative,
    _failure_class, _foundation, _inject_service, _normalize_prefix,
    _shadow_repair_ready, _source_protected, _terminal_owner_comparison,
    compile_attempt_atlas,
)
from u3_plan25_replay import (
    SEAM_BEFORE_ATOMIC, SEAM_BEFORE_ENTRANCE, SEAM_BEFORE_EXPANSION,
    SEAM_BEFORE_FIRST_PAIR, SEAM_BETWEEN_PAIR, compile_seam_atlas,
)
from plan25_fixture_data import SIGNED_K4_RIGHT_FACE_OPERATION_ID
from u3_plan24_service_lift import RelativePrefixSnapshot


class Plan25AttemptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.seams = _fixture()
        protected_service = next(
            row for row in cls.seams.service_shelf
            if row.service_id == _id("service:source-m")
        )
        cls.protected_witness_id = (
            protected_service.operation.required_terms[0].term_sha256
        )
        cls.atlas = compile_attempt_atlas(
            cls.seams,
            protected_witness_id=cls.protected_witness_id,
            native_consumer_operation_id=_id("native"),
        )

    def _native_identity(self, mode="R_then_X"):
        identity = next(
            row for row in self.atlas.identity_outcomes
            if row.root.consumer_operation_id == _id("native")
            and row.root.mode == mode
        )
        return identity.realizations[0]

    def test_logical_coverage_is_not_multiplied_by_realizations(self) -> None:
        self.assertEqual(self.atlas.coverage_tuple, (6, 12, 6, 24))
        self.assertEqual(
            self.atlas.logical_row_count,
            self.atlas.root_count * (self.atlas.service_count + 1),
        )
        self.assertGreater(
            len(self.atlas.scientific_outcomes),
            len(self.atlas.identity_outcomes) + len(self.atlas.service_groups),
        )

    def test_service_input_order_does_not_change_scientific_atlas(self) -> None:
        reversed_seams = compile_seam_atlas(
            self.seams.alias_atlas, tuple(reversed(self.seams.service_shelf)),
        )
        replay = compile_attempt_atlas(
            reversed_seams,
            protected_witness_id=self.protected_witness_id,
            native_consumer_operation_id=_id("native"),
        )

        def surface(atlas):
            rows = tuple((
                getattr(row, "root"), getattr(row, "service_id", None),
                getattr(row, "seam"), getattr(row, "atomic_variant_id", None),
                getattr(row, "presentation_kind"), row.status, row.cost7,
                row.failure_class, row.effect_compatible,
                row.algebraic_complement,
            ) for row in atlas.scientific_outcomes)
            return tuple(sorted(rows, key=repr))

        self.assertEqual(reversed_seams.service_ids, self.seams.service_ids)
        self.assertEqual(surface(replay), surface(self.atlas))

    def test_identity_replay_starts_at_actual_source(self) -> None:
        row = self._native_identity()
        self.assertEqual(row.seam, "identity")
        self.assertIsNotNone(row.trace)
        assert row.trace is not None
        roles = tuple(event.role for event in row.trace.transition_events)
        self.assertEqual(
            roles[:2], ("formal_A_entrance", "direct_A_expansion"),
        )
        source = next(
            occurrence
            for occurrence in row.seam_state.live_occurrences
            if occurrence.witness.term_sha256 == self.protected_witness_id
        )
        self.assertEqual(
            row.trace.protected_input_occurrence_id, source.occurrence_id,
        )

    def test_failure_charge_exposes_checker_semantics_and_exact_reason(self) -> None:
        row = self._native_identity()
        charge = row.failure_charge
        self.assertIsNotNone(charge)
        assert charge is not None
        self.assertEqual(row.failure_class, charge.predicate)
        self.assertEqual(charge.required_counter,
                         charge.required_class_counter)
        self.assertEqual(charge.available_counter,
                         charge.available_class_counter)
        self.assertEqual(charge.remaining_resources,
                         charge.remaining_resource_ids)
        self.assertEqual(charge.used_resources, charge.used_resource_ids)
        self.assertTrue(charge.exact_reason)
        self.assertEqual(len(charge.protected_port_state), 5)
        # Empty resource ledgers are valid semantic states, not malformed
        # omissions.
        self.assertEqual(charge.remaining_resources, ())

    def test_service_cannot_replace_the_actual_m_before_entrance(self) -> None:
        group = next(
            row for row in self.atlas.service_groups
            if row.root.consumer_operation_id == _id("native")
            and row.root.mode == "R_then_X"
            and row.service_id == _id("service:source-m")
        )
        outcome = next(row for row in group.outcomes
                       if row.seam == SEAM_BEFORE_ENTRANCE)
        self.assertEqual(outcome.cost7[0], 0)
        self.assertEqual(outcome.failure_class, "source")
        self.assertEqual(
            outcome.failure_charge.exact_reason,
            "protected_source_consumed_before_entrance",
        )

    def test_shadow_repair_cost_retains_the_unpublished_frontier(self) -> None:
        row = self._native_identity()
        self.assertIsNotNone(row.terminal_state)
        assert row.terminal_state is not None
        root = next(candidate for candidate in self.seams.roots
                    if candidate.root == row.root)
        source = _source_protected(root, self.protected_witness_id)
        foundation = _foundation(self.seams)
        raw = foundation.operation_by_id[foundation.repair_operation_id]
        q = raw.required_terms[0]
        auxiliary = tuple(candidate.witness for candidate
                          in root.source_snapshot.live_occurrences
                          if candidate.witness.column not in {
                              q.column, source.witness.column,
                          })[:2]
        self.assertEqual(len(auxiliary), 2)
        expanded_repair = SimpleNamespace(
            operation_id=raw.operation_id,
            required_terms=(q,),
            produced_terms=(
                q, auxiliary[0], negate_witness(auxiliary[0]),
                auxiliary[1], negate_witness(auxiliary[1]),
            ),
        )
        with patch(
            "u3_plan25_attempts.literal_context_operation",
            return_value=expanded_repair,
        ):
            ready, missing, collisions, reason, peak, shadow = (
                _shadow_repair_ready(
                    row.terminal_state, foundation, source,
                )
            )
        self.assertTrue(ready)
        self.assertEqual((missing, collisions, reason), ((), (), "ready"))
        self.assertIsNotNone(shadow)
        # The shadow is not published, but its 1 -> 5 attempted transition
        # still raises the two-row checkpoint's measured frontier to six.
        self.assertEqual(peak, 6)

    def test_shadow_repair_retains_formal_owner_after_normalization(self) -> None:
        row = self._native_identity()
        self.assertIsNotNone(row.terminal_state)
        assert row.terminal_state is not None
        root = next(candidate for candidate in self.seams.roots
                    if candidate.root == row.root)
        source = _source_protected(root, self.protected_witness_id)
        terminal = row.terminal_state
        protected = next(
            occurrence for occurrence in terminal.live_occurrences
            if occurrence.witness == source.witness
        )
        source_owned = RelativeOccurrence.create(
            instance_ordinal=protected.instance_ordinal,
            witness=protected.witness, owners=source.owners,
            origin=protected.origin, operation_id=protected.operation_id,
            provenance_ids=protected.provenance_ids,
        )
        live = _canonical_occurrences(
            source_owned if occurrence.occurrence_id == protected.occurrence_id
            else occurrence
            for occurrence in terminal.live_occurrences
        )
        owner_split = type(terminal).create(
            arm_id=terminal.arm_id,
            source_future_id=terminal.source_future_id,
            live_occurrences=live,
            formal_obligation=terminal.formal_obligation,
            source_tensor_entries=terminal.source_tensor_entries,
            conditional_tensor_entries=terminal.conditional_tensor_entries,
            boundary_entries=terminal.boundary_entries,
            goal_pairs=terminal.goal_pairs,
            remaining_resource_ids=terminal.remaining_resource_ids,
            used_resource_ids=terminal.used_resource_ids,
            path_ids=terminal.path_ids,
            step_kinds=terminal.step_kinds,
            step_roles=terminal.step_roles,
            peak_weight=terminal.peak_weight,
        )

        # Simulate a legal-looking cancellation which removes the repair
        # component carrying the formal owner while leaving the exact
        # protected occurrence untouched.  The shadow may ignore only the
        # protected occurrence's owner equality, not this disappearance.
        formal_owner = terminal.formal_obligation.formal_owner_id
        def erase_formal_component(working):
            return (
                _canonical_occurrences(
                    occurrence for occurrence in working
                    if formal_owner not in occurrence.owners
                ),
                (), (),
            )
        with patch(
            "u3_plan25_attempts._normalize_prefix",
            side_effect=erase_formal_component,
        ):
            ready, missing, collisions, reason, _peak, shadow = (
                _shadow_repair_ready(
                    owner_split, _foundation(self.seams), source,
                )
            )
        self.assertFalse(ready)
        self.assertEqual((missing, collisions), ((), ()))
        self.assertEqual(reason, "formal_owner_not_visible")
        self.assertIsNone(shadow)

    def test_committed_service_retains_raw_plan24_state(self) -> None:
        group = next(
            row for row in self.atlas.service_groups
            if row.root.consumer_operation_id == _id("native")
            and row.root.mode == "R_then_X"
            and row.service_id == _id("service:post-expansion-r1")
        )
        outcome = next(row for row in group.outcomes
                       if row.seam == SEAM_BEFORE_FIRST_PAIR)
        self.assertEqual(outcome.cost7[0], 1)
        self.assertIsNotNone(outcome.injected_state)
        self.assertIn("inherited_service", outcome.injected_state.step_roles)
        self.assertIsNotNone(outcome.trace)
        self.assertEqual(
            tuple(event.role for event in outcome.trace.transition_events)[:3],
            (
                "formal_A_entrance", "direct_A_expansion",
                "inherited_service",
            ),
        )
        self.assertTrue(outcome.typed_effect.exact_729)
        self.assertTrue(outcome.typed_effect.full_witness_sides)

    def test_early_checkpoint_retains_logical_chart_resource_ledger(self) -> None:
        root = next(
            row for row in self.seams.roots
            if row.root.consumer_operation_id == _id("native")
            and row.root.mode == "R_then_X"
        )
        a = next(
            row.witness for row in root.entrance_snapshot.live_occurrences
            if row.origin == "formal_arm"
        )
        source_m = _source_protected(root, self.protected_witness_id).witness
        companion = _middle(
            a.factors[0], a.factors[2],
            tuple(left - right for left, right in zip(
                a.factors[1], source_m.factors[1], strict=True,
            )),
        )
        service = SimpleNamespace(
            service_id=_id("service:A-to-m-plus-companion"),
            operation=SimpleNamespace(
                required_terms=(a,), produced_terms=(source_m, companion),
            ),
        )
        augmented_seams = compile_seam_atlas(
            self.seams.alias_atlas, (*self.seams.service_shelf, service),
        )
        augmented = compile_attempt_atlas(
            augmented_seams,
            protected_witness_id=self.protected_witness_id,
            native_consumer_operation_id=_id("native"),
        )
        group = next(
            row for row in augmented.service_groups
            if row.root == root.root and row.service_id == service.service_id
        )
        outcome = next(
            row for row in group.outcomes
            if row.seam == SEAM_BEFORE_EXPANSION
        )
        self.assertTrue(outcome.exact_witness_restored)
        self.assertTrue(outcome.directed_lineage_valid)
        self.assertIsInstance(outcome.checkpoint_state, RelativePrefixSnapshot)
        self.assertIsNotNone(outcome.trace)
        assert outcome.trace is not None and outcome.failure_charge is not None
        resources = tuple(root.chart.chart_resources.resource_ids)
        self.assertEqual(
            outcome.trace.checkpoint_remaining_resource_ids, resources,
        )
        self.assertEqual(outcome.trace.checkpoint_used_resource_ids, ())
        self.assertEqual(
            outcome.trace.remaining_suffix_operation_ids[0],
            _foundation(augmented_seams).direct_a_expansion_operation_id,
        )
        self.assertEqual(outcome.failure_class, "source")
        self.assertEqual(outcome.failure_charge.remaining_resource_ids, resources)
        self.assertEqual(outcome.failure_charge.used_resource_ids, ())
        payload = outcome.to_data()
        self.assertEqual(
            payload["trace"]["checkpoint_remaining_resource_ids"],
            list(resources),
        )
        self.assertEqual(
            payload["checkpoint_state"]["schema"],
            "plan25_relative_checkpoint_v1",
        )

    def test_service_trace_marks_a_harmless_gauge_selection(self) -> None:
        from exact_linalg import Z
        from tensor_scheme import MatrixFormat, RankOneTerm
        from u3_plan18_cover import witness_from_rank_one

        root = next(
            row for row in self.seams.roots
            if row.root.consumer_operation_id == _id("native")
            and row.root.mode == "R_then_X"
        )
        seam = root.state_at(SEAM_BEFORE_FIRST_PAIR)
        self.assertIsNotNone(seam)
        live = next(
            row.witness for row in seam.live_occurrences
            if row.witness.column
            == root.consumer.required_terms[0].column
        )
        first, second, third = live.factors
        gauge = witness_from_rank_one(
            live.column,
            RankOneTerm(
                MatrixFormat(3, 3, 3).tensor_space(Z),
                (
                    tuple(-value for value in first),
                    tuple(-value for value in second), third,
                ),
            ),
        )
        service = SimpleNamespace(
            service_id=_id("service:gauge-trace"),
            operation=SimpleNamespace(
                required_terms=(gauge,), produced_terms=(gauge,),
            ),
        )
        injection, _effect = _inject_service(seam, service)
        self.assertIsNotNone(injection.state)
        self.assertTrue(injection.adapters)
        self.assertEqual(injection.reason, "applied_with_gauge")

    def test_pair_trace_marks_a_harmless_gauge_selection(self) -> None:
        step = SimpleNamespace(
            operation_id=_id("pair:gauge-trace"),
            before_state_id=_id("state:before-gauge-pair"),
            after_state_id=_id("state:after-gauge-pair"),
            consumed_occurrence_ids=(_id("occurrence:gauge-input"),),
            produced_occurrence_ids=(_id("occurrence:gauge-output"),),
            missing_terms=(), collision_columns=(),
        )
        result = SimpleNamespace(
            step=step, after=object(), gauge_adapters=((0, 1),),
            canceled_occurrence_pairs=(), reason="applied",
        )
        event = _event_from_relative(result, "R1_consumer")
        self.assertEqual(event.reason, "applied_with_gauge")

    def test_atomic_variants_are_realizations_not_logical_pairs(self) -> None:
        group = next(
            row for row in self.atlas.service_groups
            if row.root.consumer_operation_id == _id("passthrough")
            and row.root.mode == "atomic"
            and row.service_id == _id("service:post-expansion-r1")
        )
        self.assertEqual(len(group.outcomes), 2)
        self.assertEqual(
            len({row.atomic_variant_id for row in group.outcomes}), 2,
        )
        self.assertTrue(all(row.key.realization_ordinal == 0
                            for row in group.outcomes))
        self.assertEqual(sum(
            candidate.root == group.root
            and candidate.service_id == group.service_id
            for candidate in self.atlas.service_groups
        ), 1)

    def test_occurrence_normalization_rejects_owner_ambiguous_survivor(self) -> None:
        source = self.seams.roots[0].source_snapshot.live_occurrences[0]
        opposite = negate_witness(source.witness)
        rows = (
            RelativeOccurrence.create(
                instance_ordinal=0, witness=source.witness,
                owners=("owner:a",), origin="named_source",
                operation_id=None, provenance_ids=(),
            ),
            RelativeOccurrence.create(
                instance_ordinal=1, witness=source.witness,
                owners=("owner:b",), origin="named_source",
                operation_id=None, provenance_ids=(),
            ),
            RelativeOccurrence.create(
                instance_ordinal=0, witness=opposite,
                owners=("owner:c",), origin="named_source",
                operation_id=None, provenance_ids=(),
            ),
        )
        normalized, _canceled, collisions = _normalize_prefix(rows)
        self.assertIsNone(normalized)
        self.assertEqual(collisions, (source.witness.column,))

    def test_effect_flags_do_not_depend_on_injection_success(self) -> None:
        group = next(
            row for row in self.atlas.service_groups
            if row.root.consumer_operation_id == _id("native")
            and row.root.mode == "R_then_X"
            and row.service_id == _id("service:source-m")
        )
        rejected = next(row for row in group.outcomes
                        if row.seam == SEAM_BEFORE_ENTRANCE)
        self.assertEqual(rejected.cost7[0], 0)
        committed = next(row for row in group.outcomes
                         if row.seam != SEAM_BEFORE_ENTRANCE)
        self.assertEqual(
            (rejected.effect_compatible, rejected.algebraic_complement),
            (committed.effect_compatible, committed.algebraic_complement),
        )

    def test_native_rows_nest_and_flatten_paired_collapsed_outcomes(self) -> None:
        expanded = self._native_identity()
        self.assertIsNotNone(expanded.terminal_state)
        self.assertIsNotNone(expanded.shadow_terminal_state)
        self.assertNotEqual(
            expanded.terminal_state.state_id,
            expanded.shadow_terminal_state.state_id,
        )
        paired = expanded.paired_collapsed
        self.assertIsInstance(paired, PairedCollapsedOutcome)
        assert paired is not None
        self.assertEqual(paired.original_seam, "identity")
        self.assertEqual(paired.seam, "collapsed:identity")
        self.assertTrue(paired.coordinate_success)
        self.assertIsNone(paired.failure_charge)
        self.assertTrue(paired.exact_729_replay)
        self.assertTrue(paired.original_protected_m_untouched)
        self.assertTrue(paired.trace)
        self.assertFalse(paired.comparison_charges_second_service)
        self.assertIsNotNone(paired.expanded_terminal_owner_counter)
        self.assertTrue(paired.collapsed_terminal_owner_counter)
        self.assertFalse(paired.inherited_owner_agreement)
        payload = paired.to_data()
        self.assertIn("expanded_terminal_owner_counter", payload)
        self.assertIn("collapsed_terminal_owner_counter", payload)
        self.assertIs(payload["inherited_owner_agreement"], False)
        self.assertIn(paired, self.atlas.scientific_outcomes)
        self.assertTrue(self.atlas.complete)

    def test_missing_protected_output_stops_before_repair_checkpoint(self) -> None:
        for mode in ("R_then_X", "X_then_R"):
            identity = next(
                row for row in self.atlas.identity_outcomes
                if row.root.consumer_operation_id == _id("passthrough")
                and row.root.mode == mode
            ).realizations[0]
            with self.subTest(mode=mode):
                self.assertEqual(identity.failure_class, "exact_witness")
                self.assertEqual(identity.cost7[4], 0)
                self.assertFalse(identity.exact_witness_restored)
                self.assertIsNone(identity.checkpoint_state)
                self.assertFalse(identity.nonowner_context_tail_repair_valid)

    def test_owner_agreement_is_not_judged_across_different_endpoints(
        self,
    ) -> None:
        expanded = self._native_identity()
        expanded_counter, collapsed_counter, agreement = (
            _terminal_owner_comparison(expanded, ())
        )
        self.assertIsNotNone(expanded_counter)
        self.assertEqual(collapsed_counter, ())
        self.assertIsNone(agreement)

    def test_collapsed_formal_operand_still_propagates_its_owner(self) -> None:
        root = next(
            row for row in self.seams.roots
            if row.root.consumer_operation_id == _id("native")
            and row.root.mode == "R_then_X"
        )
        formal = root.source_snapshot.formal_obligation
        state = _CollapsedState(
            root.source_snapshot.live_occurrences, formal.witness,
            formal.formal_owner_id,
            tuple(root.chart.chart_resources.resource_ids), (),
            root.source_snapshot.boundary_entries,
            root.source_snapshot.goal_pairs,
            root.source_snapshot.peak_weight, (),
        )
        operation = self.seams.alias_atlas.operation_by_id[
            SIGNED_K4_RIGHT_FACE_OPERATION_ID
        ]
        transition = _collapsed_apply(
            state, operation, origin="collapsed_K4", omit_formal=True,
        )
        self.assertIsNotNone(transition.state)
        assert transition.state is not None
        produced = tuple(
            row for row in transition.state.live_occurrences
            if row.operation_id == SIGNED_K4_RIGHT_FACE_OPERATION_ID
        )
        self.assertTrue(produced)
        self.assertTrue(all(formal.formal_owner_id in row.owners
                            for row in produced))

    def test_failure_classes_preserve_literal_first_gate(self) -> None:
        self.assertEqual(
            _failure_class("circular_downstream_dependency"), "circular",
        )
        self.assertEqual(
            _failure_class("formal_hole_binding_or_collision"), "formal_hole",
        )
        self.assertEqual(
            _failure_class("formal_obligation_contamination"), "formal_hole",
        )
        self.assertEqual(
            _failure_class("owner_ambiguous_or_column_collision"), "collision",
        )
        self.assertEqual(
            _failure_class("collapsed_internal_A_source_not_factorable"),
            "source",
        )

    def test_atomic_service_position_is_induced_by_collapsed_dag(self) -> None:
        root = next(
            row for row in self.seams.roots
            if row.root.consumer_operation_id == _id("native")
            and row.root.mode == "atomic"
        )
        by_id = {row.service_id: row for row in self.seams.service_shelf}
        r1_service = by_id[_id("service:post-expansion-r1")]
        source_service = by_id[_id("service:source-m")]
        x_service = SimpleNamespace(
            service_id=_id("service:atomic-x"),
            operation=SimpleNamespace(
                required_terms=root.chart.required_terms,
                produced_terms=root.chart.required_terms,
            ),
        )
        self.assertEqual(
            _collapsed_service_stage(root, SEAM_BEFORE_ATOMIC, source_service),
            ("before_k4", None),
        )
        self.assertEqual(
            _collapsed_service_stage(root, SEAM_BEFORE_ATOMIC, x_service),
            ("after_k4", None),
        )
        self.assertEqual(
            _collapsed_service_stage(root, SEAM_BEFORE_ATOMIC, r1_service),
            (
                "nonfactorable",
                "collapsed_internal_R1_source_not_factorable",
            ),
        )

        group = next(
            row for row in self.atlas.service_groups
            if row.root == root.root and row.service_id == r1_service.service_id
        )
        paired = group.outcomes[0].paired_collapsed
        self.assertIsNotNone(paired)
        assert paired is not None and paired.failure_charge is not None
        self.assertEqual(paired.failure_class, "source")
        self.assertEqual(
            paired.failure_charge.exact_reason,
            "collapsed_internal_R1_source_not_factorable",
        )

        augmented_seams = compile_seam_atlas(
            self.seams.alias_atlas,
            (*self.seams.service_shelf, x_service),
        )
        augmented = compile_attempt_atlas(
            augmented_seams,
            protected_witness_id=self.protected_witness_id,
            native_consumer_operation_id=_id("native"),
        )
        x_group = next(
            row for row in augmented.service_groups
            if row.root == root.root and row.service_id == x_service.service_id
        )
        x_pair = x_group.outcomes[0].paired_collapsed
        self.assertIsNotNone(x_pair)
        assert x_pair is not None
        self.assertTrue(x_pair.coordinate_success)
        self.assertEqual(
            x_pair.trace[:3],
            (
                SIGNED_K4_RIGHT_FACE_OPERATION_ID,
                x_service.service_id,
                root.chart.operation_id,
            ),
        )

    def test_ordered_service_positions_respect_hidden_A_R1_and_visible_X(
        self,
    ) -> None:
        r_then_x = next(
            row for row in self.seams.roots
            if row.root.consumer_operation_id == _id("native")
            and row.root.mode == "R_then_X"
        )
        x_then_r = next(
            row for row in self.seams.roots
            if row.root.consumer_operation_id == _id("native")
            and row.root.mode == "X_then_R"
        )
        by_id = {row.service_id: row for row in self.seams.service_shelf}
        r1_service = by_id[_id("service:post-expansion-r1")]
        source_service = by_id[_id("service:source-m")]
        x_service = SimpleNamespace(
            service_id=_id("service:ordered-x"),
            operation=SimpleNamespace(
                required_terms=r_then_x.chart.required_terms,
                produced_terms=r_then_x.chart.required_terms,
            ),
        )
        a = next(
            row.witness for row in r_then_x.entrance_snapshot.live_occurrences
            if row.origin == "formal_arm"
            and row.operation_id
            == r_then_x.source_snapshot.formal_obligation.entrance_operation_id
        )
        a_service = SimpleNamespace(
            service_id=_id("service:ordered-a"),
            operation=SimpleNamespace(required_terms=(a,), produced_terms=(a,)),
        )

        self.assertEqual(
            _collapsed_service_stage(
                r_then_x, SEAM_BEFORE_EXPANSION, a_service,
            ),
            (
                "nonfactorable",
                "collapsed_internal_A_source_not_factorable",
            ),
        )
        self.assertEqual(
            _collapsed_service_stage(
                r_then_x, SEAM_BEFORE_EXPANSION, source_service,
            ),
            ("before_k4", None),
        )
        self.assertEqual(
            _collapsed_service_stage(
                r_then_x, SEAM_BEFORE_FIRST_PAIR, r1_service,
            ),
            (
                "nonfactorable",
                "collapsed_internal_R1_source_not_factorable",
            ),
        )
        self.assertEqual(
            _collapsed_service_stage(
                r_then_x, SEAM_BEFORE_FIRST_PAIR, x_service,
            ),
            ("after_k4", None),
        )
        self.assertEqual(
            _collapsed_service_stage(
                r_then_x, SEAM_BEFORE_FIRST_PAIR, source_service,
            ),
            ("before_k4", None),
        )
        self.assertEqual(
            _collapsed_service_stage(
                x_then_r, SEAM_BETWEEN_PAIR, r1_service,
            ),
            (
                "nonfactorable",
                "collapsed_internal_R1_source_not_factorable",
            ),
        )
        self.assertEqual(
            _collapsed_service_stage(
                x_then_r, SEAM_BETWEEN_PAIR, source_service,
            ),
            ("after_chart", None),
        )


if __name__ == "__main__":
    unittest.main()
