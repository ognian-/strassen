#!/usr/bin/env python3
"""Focused semantic tests for the Plan-25 Phase-5 atlas."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace
import unittest

from plan17_records import term_sum
from plan22_records import full_witness_class_id
from plan24_records import RelativeOccurrence
from test_plan25_apoly import _producer_checker_campaign
from u3_branch import stable_digest
from u3_plan25_attempts import TransitionEvent
from u3_plan25_phase5 import (
    Plan25Phase5Error, _LiteralOperation, _class_effect,
    _deterministic_input_bindings, _literal_external_sides, _signed_effect,
    compile_global_effect_census, compile_phase5, compile_phase5_atlas,
)


def _expanded(attempts):
    return tuple(
        row
        for identity in attempts.identity_outcomes
        for row in identity.realizations
    ) + tuple(
        row for group in attempts.service_groups for row in group.outcomes
    )


def _id(label):
    return stable_digest({"plan25-phase5-test": label})


def _gauge_variant(witness, signs):
    from exact_linalg import Z
    from tensor_scheme import MatrixFormat, RankOneTerm
    from u3_plan18_cover import witness_from_rank_one

    return witness_from_rank_one(
        witness.column,
        RankOneTerm(
            MatrixFormat(3, 3, 3).tensor_space(Z),
            tuple(
                tuple(sign * value for value in factor)
                for sign, factor in zip(signs, witness.factors, strict=True)
            ),
        ),
    )


class Plan25Phase5Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.domain, cls.seams, cls.attempts = _producer_checker_campaign()
        cls.atlas = compile_phase5_atlas(cls.attempts)

    def test_global_census_is_the_complete_consumer_service_product(self):
        census = self.atlas.global_effect_census
        expected = {
            (consumer.consumer_operation_id, service.service_id)
            for consumer in census.consumers for service in census.services
        }
        self.assertEqual(
            {(row.consumer_operation_id, row.service_id)
             for row in census.rows},
            expected,
        )
        self.assertEqual(len(census.rows), len(expected))

        readiness = {}
        for partition in self.seams.partitions:
            for included in partition.included:
                readiness.setdefault((
                    partition.root.consumer_operation_id,
                    included.service_id,
                ), 0)
                readiness[(
                    partition.root.consumer_operation_id,
                    included.service_id,
                )] += len(included.matches)
        for row in census.rows:
            self.assertEqual(
                row.ready_placement_count,
                readiness.get((row.consumer_operation_id, row.service_id), 0),
            )
        self.assertTrue(any(not row.ready_placements for row in census.rows))

    def test_complements_keep_literal_ports_and_project_one_formal_input(self):
        census = self.atlas.global_effect_census
        consumer = census.consumers[0]
        self.assertTrue(consumer.exact_through_port)
        self.assertEqual(
            consumer.strict_protected_port_charge[0][1],
            consumer.protected_input_witness_id,
        )
        self.assertEqual(consumer.fixed_formal_boundary[2], -1)

        # The synthetic inverse cancels the full algebraic exterior.  It is
        # still not a strict complement because the protected and formal
        # boundary generators are explicit, and pre-convolution projection
        # exposes rather than silently cancels its formal witness.
        full_zero = tuple(
            row for row in census.rows if not row.full_combined_effect
        )
        self.assertEqual(len(full_zero), 1)
        self.assertFalse(full_zero[0].strict_full_complement)
        self.assertFalse(full_zero[0].formal_port_relative_complement)
        self.assertTrue(full_zero[0].relative_combined_effect)

        summary = census.to_data(include_rows=False)
        consumer_id = consumer.consumer_operation_id
        self.assertIn(
            consumer_id,
            summary["strict_full_complement_service_ids_by_consumer"],
        )
        self.assertEqual(
            summary["strict_full_complement_service_ids_by_consumer"][
                consumer_id
            ],
            [],
        )

    def test_every_effect_retains_literal_representatives_and_exact_replay(self):
        census = self.atlas.global_effect_census
        for service in census.services:
            self.assertEqual(
                service.signed_effect,
                _signed_effect(service.required_terms, service.produced_terms),
            )
            self.assertEqual(
                service.class_effect,
                _class_effect(service.required_terms, service.produced_terms),
            )
            self.assertTrue(service.exact_729)
        for consumer in census.consumers:
            self.assertEqual(
                _class_effect(
                    consumer.required_terms, consumer.produced_terms,
                ),
                consumer.full_class_effect,
            )
            self.assertEqual(
                term_sum(consumer.required_terms),
                term_sum(consumer.produced_terms),
            )

    def test_gauge_equivalent_literal_service_effect_remains_nonzero(self):
        witness = self.atlas.global_effect_census.witness_catalog[0]
        gauge = _gauge_variant(witness, (-1, -1, 1))
        operation_id = _id("literal-gauge-operation")
        required, produced = _literal_external_sides((
            _LiteralOperation(
                operation_id, (witness,), (gauge,),
            ),
        ))
        self.assertEqual(required, (witness,))
        self.assertEqual(produced, (gauge,))
        self.assertTrue(_signed_effect(required, produced))
        self.assertEqual(_class_effect(required, produced), ())

        # Exercise the actual global compiler as well as its reducer.  The
        # synthetic service is deliberately unavailable at every seam; global
        # convolution must still retain its literal orientation.
        service_id = _id("literal-gauge-service")
        service = SimpleNamespace(
            service_id=service_id,
            operation=SimpleNamespace(
                operation_id=operation_id,
                required_terms=(witness,), produced_terms=(gauge,),
            ),
        )
        old_services = tuple(getattr(
            self.seams.service_shelf, "services", self.seams.service_shelf,
        ))
        augmented_seams = replace(
            self.seams,
            service_ids=tuple(sorted((*self.seams.service_ids, service_id))),
            service_shelf=SimpleNamespace(
                services=(*old_services, service),
            ),
            partitions=tuple(
                replace(
                    row,
                    excluded_service_ids=tuple(sorted((
                        *row.excluded_service_ids, service_id,
                    ))),
                )
                for row in self.seams.partitions
            ),
        )
        compiled = compile_global_effect_census(augmented_seams)
        compiled_service = next(
            row for row in compiled.services if row.service_id == service_id
        )
        self.assertNotEqual(witness.term_sha256, gauge.term_sha256)
        self.assertEqual(
            full_witness_class_id(witness), full_witness_class_id(gauge),
        )
        self.assertTrue(compiled_service.signed_effect)
        self.assertEqual(compiled_service.class_effect, ())
        self.assertTrue(all(
            row.full_combined_effect
            for row in compiled.rows if row.service_id == service_id
        ))

    def test_transient_input_mapping_rejects_ambiguous_or_unexhausted_ids(self):
        declared = self.atlas.global_effect_census.witness_catalog[0]
        first = _gauge_variant(declared, (-1, -1, 1))
        second = _gauge_variant(declared, (-1, 1, -1))
        operation_id = self.atlas.global_effect_census.services[0].operation_id
        occurrences = tuple(
            RelativeOccurrence.create(
                instance_ordinal=ordinal, witness=witness,
                owners=("test:transient",), origin="inherited_service",
                operation_id=operation_id, provenance_ids=(operation_id,),
            )
            for ordinal, witness in enumerate((first, second))
        )

        def event(consumed):
            return TransitionEvent(
                operation_id, "inherited_service", operation_id,
                self.atlas.global_effect_census.consumers[0]
                .consumer_operation_id,
                consumed, (), (), (), (), "applied",
            )

        # Neither actual witness is the declared literal representative.  The
        # execution rule deterministically selects ordinal zero, so a trace
        # claiming the other same-class occurrence is not repaired ex post.
        with self.assertRaises(Plan25Phase5Error):
            _deterministic_input_bindings(
                event((occurrences[1].occurrence_id,)), (declared,),
                working=occurrences,
                formal_class_id=full_witness_class_id(declared),
            )
        with self.assertRaises(Plan25Phase5Error):
            _deterministic_input_bindings(
                event(tuple(row.occurrence_id for row in occurrences)),
                (declared,), working=occurrences,
                formal_class_id=full_witness_class_id(declared),
            )

    def test_macro_eligibility_dedup_and_actual_input_bindings(self):
        macro = self.atlas.macro_atlas
        eligible = tuple(
            row for row in _expanded(self.attempts)
            if row.exact_witness_restored and row.directed_lineage_valid
            and row.trace is not None and row.checkpoint_state is not None
        )
        self.assertEqual(macro.eligible_outcome_count, len(eligible))
        self.assertEqual(
            sum(len(row.preimage_keys) for row in macro.presentations),
            len(eligible),
        )
        for presentation in macro.presentations:
            self.assertEqual(
                presentation.consumer_operation_id,
                presentation.preimage_keys[0].root.consumer_operation_id,
            )
            self.assertEqual(
                presentation.chart_operation_id,
                presentation.preimage_keys[0].root.chart_operation_id,
            )
            self.assertEqual(
                presentation.protected_port_orientation[2],
                presentation.protected_witness_id,
            )
            for operation in presentation.operations:
                self.assertEqual(
                    {row.occurrence_id for row in operation.input_bindings},
                    set(operation.consumed_occurrence_ids),
                )
                for binding in operation.input_bindings:
                    self.assertEqual(
                        full_witness_class_id(binding.declared_witness),
                        full_witness_class_id(binding.actual_witness),
                    )
                if operation.unbound_formal_required_terms:
                    self.assertEqual(operation.role, "formal_A_entrance")

            # Producer alias labels are retained provenance, never semantic
            # deduplication evidence.
            changed = replace(
                presentation,
                alias_classes=tuple(sorted({
                    *presentation.alias_classes, "review_only_alias_label",
                })),
            )
            self.assertEqual(changed.semantic_key, presentation.semantic_key)

    def test_ambiguities_and_paired_k4_controls_replay_literal_sides(self):
        macro = self.atlas.macro_atlas
        self.assertEqual(len(macro.ambiguities), 3)
        self.assertTrue(all(
            row.classification == "same_tensor_new_typed_presentation"
            and row.classification_basis == "common_context_reordering"
            and not row.left_residual_operations
            and not row.right_residual_operations
            for row in macro.ambiguities
        ))
        by_ordinal = {row.ordinal: row for row in macro.presentations}
        for difference in macro.ambiguities:
            left = by_ordinal[difference.left_presentation_ordinal]
            right = by_ordinal[difference.right_presentation_ordinal]
            self.assertEqual(
                left.external_required_counter,
                right.external_required_counter,
            )
            self.assertEqual(
                left.external_produced_counter,
                right.external_produced_counter,
            )
            self.assertEqual(difference.coefficient_difference, ())
            self.assertTrue(difference.left_operations)
            self.assertTrue(difference.right_operations)

        native = tuple(
            row for row in _expanded(self.attempts)
            if row.root.consumer_operation_id
            == self.atlas.global_effect_census.consumers[0].consumer_operation_id
        )
        self.assertEqual(len(macro.paired_k4_controls), len(native))
        for control in macro.paired_k4_controls:
            self.assertTrue(control.harmless_gauge_exterior_equal)
            self.assertEqual(control.required_boundary_difference, ())
            self.assertEqual(control.produced_boundary_difference, ())
            self.assertEqual(control.coefficient_difference, ())
            self.assertEqual(
                control.service_id, control.attempt_key.service_id,
            )
            self.assertEqual(
                control.service_id is None,
                control.service_operation_id is None,
            )
            self.assertEqual(
                control.collapsed_outcome.root, control.attempt_key.root,
            )
            self.assertEqual(
                control.collapsed_outcome.original_seam,
                control.attempt_key.seam,
            )

    def test_schema_serializes_replayable_traces_and_mutations_fail(self):
        payload = compile_phase5(self.attempts).to_data(
            include_effect_rows=True,
        )
        self.assertEqual(payload["schema"], "plan25_phase5_atlas_v1")
        self.assertEqual(
            len(payload["global_effect_census"]["rows"]),
            len(self.atlas.global_effect_census.rows),
        )
        presentation = payload["macro_atlas"]["presentations"][0]
        self.assertIn("raw_external_required_counter", presentation)
        self.assertIn("operations", presentation)
        self.assertIn("input_bindings", presentation["operations"][0])
        self.assertIn("checkpoint_owner_counter", presentation)
        control = payload["macro_atlas"]["paired_k4_controls"][0]
        self.assertIn("expanded_required_terms", control)
        self.assertIn("collapsed_required_terms", control)
        self.assertIn("expanded_trace", control)
        self.assertIn("collapsed_outcome", control)

        with self.assertRaises(Plan25Phase5Error):
            replace(
                self.atlas.global_effect_census.rows[0],
                strict_full_complement=True,
            )
        with self.assertRaises(Plan25Phase5Error):
            replace(
                self.atlas.macro_atlas.paired_k4_controls[0],
                harmless_gauge_exterior_equal=False,
            )
        joined = next(
            row for row in self.atlas.macro_atlas.paired_k4_controls
            if row.service_id is not None
        )
        different_service_id = next(
            row.service_id for row in self.atlas.global_effect_census.services
            if row.service_id != joined.service_id
        )
        with self.assertRaises(Plan25Phase5Error):
            replace(
                joined,
                collapsed_outcome=replace(
                    joined.collapsed_outcome,
                    service_id=different_service_id,
                ),
            )


if __name__ == "__main__":
    unittest.main()
