#!/usr/bin/env python3
"""Hostile semantic mutations for the minimal Plan-25 checker."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import plan25_apoly_check as checker
from test_plan25_apoly import _fake_seam_atlas, _id, _synthetic_domain


class Plan25CheckerAdversarialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.domain, _ = _synthetic_domain()

    def _check(self, atlas):
        with patch.object(checker, "_check_atomic_variants", return_value=None):
            return checker.check_seam_atlas(atlas, domain=self.domain)

    def test_e92_cannot_be_replaced_by_d540_cut_id(self):
        handoff = self.domain.handoff
        entrances = tuple(
            replace(row, operation_id=checker.EXCEPTIONAL_ARM_ID)
            if row.operation_id == checker.EXCEPTIONAL_ENTRANCE_OPERATION_ID
            else row
            for row in handoff.entrances
        )
        mutant = replace(handoff, entrances=entrances)
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "e92.*absent",
        ):
            checker.reconstruct_domain(
                handoff=mutant, algebra=self.domain.algebra,
                services=self.domain.services,
            )

    def test_formal_owner_cannot_be_rebound_to_operation_id(self):
        atlas = _fake_seam_atlas(self.domain)
        state = atlas.roots[0].states[0].state
        state.formal_obligation.formal_owner_id = (
            f"formal-hole:{checker.EXCEPTIONAL_ENTRANCE_OPERATION_ID}"
        )
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "seam state differs",
        ):
            self._check(atlas)

    def test_owner_mutation_in_shared_state_is_rejected(self):
        atlas = _fake_seam_atlas(self.domain)
        state = atlas.roots[0].states[1].state
        row = state.live_occurrences[0]
        state.live_occurrences = (
            SimpleNamespace(
                witness=row.witness, owners=("forged:owner",),
                origin=row.origin, operation_id=row.operation_id,
            ),
            *state.live_occurrences[1:],
        )
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "seam state differs",
        ):
            self._check(atlas)

    def test_readiness_cannot_omit_a_ready_service(self):
        atlas = _fake_seam_atlas(self.domain)
        partition = next(row for row in atlas.partitions if row.included)
        service = partition.included[0]
        partition.included = partition.included[1:]
        partition.excluded_service_ids = tuple(sorted((
            *partition.excluded_service_ids, service.service_id,
        )))
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "source-match split",
        ):
            self._check(atlas)

    def test_readiness_cannot_drop_one_matching_seam(self):
        atlas = _fake_seam_atlas(self.domain)
        partition = next(
            row for row in atlas.partitions
            if any(len(service.matches) > 1 for service in row.included)
        )
        service = next(row for row in partition.included
                       if len(row.matches) > 1)
        service.matches = service.matches[:-1]
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "matching seam set",
        ):
            self._check(atlas)

    def test_readiness_literal_flag_is_replayed_not_trusted(self):
        atlas = _fake_seam_atlas(self.domain)
        readiness = next(row for partition in atlas.partitions
                         for row in partition.included)
        match = readiness.matches[0]
        match.literal_ready = not match.literal_ready
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "flags differ",
        ):
            self._check(atlas)

    def test_attempt_compression_cannot_change_an_outcome(self):
        key = (self.domain.roots[0].key, _id("service"), "seam", None, 0)
        charge = checker.FailureCharge(
            "source", "seam", None, (), (), (), (), (), (), (), (),
        )
        expected = checker.AttemptOutcome(
            self.domain.roots[0].key, key[1], "seam", None, "failed",
            ("effect",), (1, 0, 1, 0, 0, 0, 0), "source", charge,
            effect_compatible=True,
        )
        forged = replace(expected, failure_class="collision")
        atlas = SimpleNamespace(
            attempts=(),
            failure_groups=(SimpleNamespace(keys=(key,), outcome=forged),),
            complete=True,
        )
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "outcome differs",
        ):
            checker.check_attempt_atlas(atlas, expected_outcomes={key: expected})

    def test_attempt_coverage_is_exact_set_equality(self):
        key = (self.domain.roots[0].key, None, "identity", None, 0)
        outcome = checker.AttemptOutcome(
            self.domain.roots[0].key, None, "identity", None, "failed",
            ("effect",), (0, 0, 1, 0, 0, 0, 0), "exact_witness",
            checker.FailureCharge(
                "exact_witness", "identity", None, (), (), (), (), (), (), (), (),
            ),
        )
        atlas = SimpleNamespace(attempts=(), failure_groups=(), complete=True)
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "omits or invents",
        ):
            checker.check_attempt_atlas(atlas, expected_outcomes={key: outcome})

    def test_semantic_diff_names_continuation_coordinate(self):
        root = self.domain.roots[0].key
        key = checker.AttemptKey(root, None, "identity", None, 0)
        expected = checker.AttemptOutcome(
            root, None, "identity", None, "failed", ("effect",),
            (0, 0, 0, 0, 2, 0, 0), "suffix",
            checker.FailureCharge(
                "suffix", "identity", None, (), (), (), (), (), (), (), (),
            ),
        )
        forged = replace(expected, cost7=(0, 0, 0, 0, 1, 0, 0))
        atlas = SimpleNamespace(
            attempts=(SimpleNamespace(key=key, outcome=forged),),
            failure_groups=(), complete=True,
        )
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError,
            r"cost7\.continuation_missing",
        ):
            checker.check_attempt_atlas(
                atlas, expected_outcomes={key: expected},
            )

    def test_full_attempt_trace_fields_are_semantic(self):
        root = self.domain.roots[0].key
        key = checker.AttemptKey(root, None, "identity", None, 0)
        state = checker._source_state(self.domain)
        source_id = state.occurrences[0].occurrence_id
        produced_id = checker._id_for_test("trace-produced") \
            if hasattr(checker, "_id_for_test") else _id("trace-produced")
        event = checker._ReplayEvent(
            _id("trace-operation"), "R1_consumer", True,
            (source_id,), (produced_id,), ((source_id, produced_id),),
            (), (17,), "applied",
        )
        trace = checker._ReplayTrace(
            source_id, (event,), ((source_id, produced_id),),
            event.operation_id, produced_id, True,
            (_id("trace-suffix"),),
            (_id("checkpoint-chart-resource"),), (),
        )
        expected = checker.AttemptOutcome(
            root, None, "identity", None, "failed", ("effect",),
            (0, 0, 0, 0, 0, 0, 0), "owner",
            checker.FailureCharge(
                "owner", "identity", None, (), (), (), (), (), (), (), (),
            ),
            exact_witness_restored=True, directed_lineage_valid=True,
            checkpoint_state=state, trace=trace,
        )
        mutations = (
            replace(trace, protected_input_occurrence_id=_id("wrong-source")),
            replace(trace, transition_events=(replace(
                event, consumed_occurrence_ids=(_id("wrong-consumed"),),
            ),)),
            replace(trace, transition_events=(replace(
                event, canceled_occurrence_pairs=(),
            ),)),
            replace(trace, transition_events=(replace(
                event,
                causal_occurrence_edges=((source_id, _id("cross-component")),),
            ),)),
            replace(trace, causal_edges=()),
            replace(trace, restoration_operation_id=_id("wrong-restore-op")),
            replace(trace, restored_occurrence_id=_id("wrong-restored")),
            replace(trace, checkpoint_present=False),
            replace(trace, remaining_suffix_operation_ids=()),
            replace(
                trace,
                checkpoint_remaining_resource_ids=(
                    _id("forged-checkpoint-resource"),
                ),
            ),
        )
        for ordinal, mutant in enumerate(mutations):
            with self.subTest(ordinal=ordinal):
                forged = replace(expected, trace=mutant)
                atlas = SimpleNamespace(
                    attempts=(SimpleNamespace(key=key, outcome=forged),),
                    failure_groups=(), complete=True,
                )
                with self.assertRaisesRegex(
                    checker.Plan25ApolyCheckError, "trace",
                ):
                    checker.check_attempt_atlas(
                        atlas, expected_outcomes={key: expected},
                    )

    def test_same_class_exact_reason_mutations_are_rejected(self):
        root = self.domain.roots[0].key
        key = checker.AttemptKey(root, None, "identity", None, 0)
        charge = checker.FailureCharge(
            "source", "identity", None, (), (), (), (), (), (), (), (),
            exact_reason="source_prerequisite_absent",
        )
        expected = checker.AttemptOutcome(
            root, None, "identity", None, "failed", ("effect",),
            (0, 0, 1, 0, 0, 0, 0), "source", charge,
        )
        forged_charge = replace(
            expected,
            failure_charge=replace(
                charge,
                exact_reason="protected_source_consumed_before_entrance",
            ),
        )
        atlas = SimpleNamespace(
            attempts=(SimpleNamespace(key=key, outcome=forged_charge),),
            failure_groups=(), complete=True,
        )
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "failure_charge",
        ):
            checker.check_attempt_atlas(
                atlas, expected_outcomes={key: expected},
            )

        source_id = _id("same-class-trace-source")
        restored_id = _id("same-class-trace-restored")
        event = checker._ReplayEvent(
            _id("same-class-trace-operation"), "R1_consumer", False,
            (), (), (), (), (), "required_exact_source_absent",
        )
        trace = checker._ReplayTrace(
            source_id, (event,), (), None, restored_id, False, (),
        )
        traced_expected = replace(
            expected, exact_witness_restored=True, trace=trace,
        )
        forged_trace = replace(
            traced_expected,
            trace=replace(
                trace,
                transition_events=(replace(
                    event,
                    reason="protected_source_consumed_before_entrance",
                ),),
            ),
        )
        trace_atlas = SimpleNamespace(
            attempts=(SimpleNamespace(key=key, outcome=forged_trace),),
            failure_groups=(), complete=True,
        )
        with self.assertRaisesRegex(checker.Plan25ApolyCheckError, "trace"):
            checker.check_attempt_atlas(
                trace_atlas, expected_outcomes={key: traced_expected},
            )

    def test_missing_type_or_cost_is_incomparable_not_discarded(self):
        root = self.domain.roots[0].key
        typed = checker.AttemptOutcome(
            root, None, "identity", None, "failed", ("effect",),
            (0, 0, 0, 0, 0, 0, 0),
        )
        incomplete = {"root": root, "typed_effect": None, "cost7": ()}
        self.assertEqual(
            checker.typed_frontier((typed, incomplete)),
            (typed, incomplete),
        )

    def test_decision_e_is_universal_over_frontier(self):
        root = self.domain.roots[0].key
        source_charge = checker.FailureCharge(
            "source", "seam", None, (), (), (), (), (), (), (), (),
        )
        collision_charge = replace(
            source_charge, predicate="collision", collision_columns=(7,),
        )
        source = checker.AttemptOutcome(
            root, None, "seam", None, "failed", ("effect-a",),
            (0, 0, 1, 0, 0, 0, 0), "source", source_charge,
            effect_compatible=True,
        )
        collision = checker.AttemptOutcome(
            root, None, "seam", None, "failed", ("effect-b",),
            (0, 0, 0, 0, 0, 0, 1), "collision", collision_charge,
            effect_compatible=True,
        )
        self.assertEqual(checker.select_plan26_decision(
            complete=True, outcomes=(source, collision),
        ), "F")

    def test_decision_c_requires_one_restored_route_not_universal_restoration(self):
        root = self.domain.roots[0].key
        repair_charge = checker.FailureCharge(
            "repair", "repair-seam", None, (), (), (), (), (), (), (), (),
        )
        suffix_charge = replace(
            repair_charge, predicate="suffix", seam="suffix-seam",
        )
        restored = checker.AttemptOutcome(
            root, None, "repair-seam", None, "failed", ("effect-a",),
            (0, 0, 0, 0, 1, 0, 0), "repair", repair_charge,
            exact_witness_restored=True, directed_lineage_valid=True,
        )
        unrestored = checker.AttemptOutcome(
            root, None, "suffix-seam", None, "failed", ("effect-b",),
            (0, 0, 1, 0, 0, 0, 0), "suffix", suffix_charge,
        )
        self.assertEqual(checker.select_plan26_decision(
            complete=True, outcomes=(restored, unrestored),
        ), "C")

    def test_circular_and_formal_hole_do_not_enter_decision_e(self):
        root = self.domain.roots[0].key
        for predicate in ("circular", "formal_hole"):
            charge = checker.FailureCharge(
                predicate, "seam", None, (), (), (), (), (), (), (), (),
            )
            outcome = checker.AttemptOutcome(
                root, None, "seam", None, "failed", (predicate,),
                (0, 0, 1, 0, 0, 0, 0), predicate, charge,
                effect_compatible=True,
            )
            with self.subTest(predicate=predicate):
                self.assertEqual(checker.select_plan26_decision(
                    complete=True, outcomes=(outcome,),
                ), "F")

    def test_exact_failure_vocabulary_keeps_three_distinct_predicates(self):
        self.assertEqual(checker._failure_semantic(
            "circular_downstream_dependency",
        ), "circular")
        self.assertEqual(checker._failure_semantic(
            "formal_hole_binding_or_collision",
        ), "formal_hole")
        self.assertEqual(checker._failure_semantic(
            "owner_ambiguous_or_column_collision",
        ), "collision")
        for literal, semantic in (
            ("ambiguous_owner_cancellation", "collision"),
            ("repeated_support_column", "collision"),
            ("protected_m_owner_changed", "owner"),
            ("sealed_anchor_changed", "context"),
            ("atomic_required_exact_source_absent", "source"),
            ("atomic_structure:empty_external_required_side", "context"),
            ("atomic_ownerless_external_output_component", "owner"),
            ("unconsumed_pair_prerequisite", "context"),
            ("repair_required_exact_source_absent", "repair"),
        ):
            with self.subTest(literal=literal):
                self.assertEqual(checker._failure_semantic(literal), semantic)

    def test_known_expanded_alias_does_not_erase_collapsed_charge(self):
        root = self.domain.roots[0].key
        charge = checker.FailureCharge(
            "source", "collapsed", None, (), (), (), (), (), (), (), (),
        )
        collapsed = checker.AttemptOutcome(
            root, None, "collapsed", None, "failed", ("collapsed",),
            (0, 0, 1, 0, 0, 0, 0), "source", charge,
            effect_compatible=True,
        )
        expanded = checker.AttemptOutcome(
            root, None, "expanded", None, "shadow", ("expanded",),
            (0, 0, 0, 0, 0, 0, 0), "owner",
            checker.FailureCharge(
                "owner", "expanded", None, (), (), (), (), (), (), (), (),
            ), exact_witness_restored=True, directed_lineage_valid=True,
            nonowner_context_tail_repair_valid=True,
            inherited_owner_tuple_equal=False,
            alias_class="known_k4_whiskering",
            paired_collapsed=collapsed,
        )
        # The collapsed route is its own frontier record; disposing the
        # expanded alias alone cannot create Decision B.
        self.assertEqual(checker.select_plan26_decision(
            complete=True, outcomes=(expanded,),
        ), "E")

    def test_literal_failure_charge_cannot_be_thinned_to_class_counts(self):
        root = self.domain.roots[0].key
        key = checker.AttemptKey(root, None, "identity", None, 0)
        charge = checker.FailureCharge(
            "source", "identity", None,
            (("class", 1),), (("class", 0),), (), (), (), (), (), (),
            (("literal-required", 1),), (("literal-available", 0),),
        )
        expected = checker.AttemptOutcome(
            root, None, "identity", None, "failed", ("effect",),
            (0, 0, 1, 0, 0, 0, 0), "source", charge,
        )
        forged = replace(
            expected,
            failure_charge=replace(
                charge, required_literal_counter=(("other-literal", 1),),
            ),
        )
        atlas = SimpleNamespace(
            attempts=(SimpleNamespace(key=key, outcome=forged),),
            failure_groups=(), complete=True,
        )
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "outcome differs",
        ):
            checker.check_attempt_atlas(
                atlas, expected_outcomes={key: expected},
            )

    def test_inverse_k4_at_pair_seam_fails_before_owner_classification(self):
        root = next(row for row in self.domain.roots
                    if row.native and row.mode == "R_then_X")
        domain = replace(self.domain, roots=(root,), controls=())
        seam_rows = checker.reconstruct_canonical_seam_states(domain)
        partitions = checker.reconstruct_effect_partitions(
            domain, seams=seam_rows,
        )
        checked = checker.CheckedSeamAtlas(
            1, len(seam_rows),
            sum(len(row.included_service_ids) for row in partitions),
            sum(len(row.excluded_service_ids) for row in partitions),
            (), seam_rows, partitions, (),
        )
        outcomes = checker.reconstruct_attempt_outcomes(domain, checked)
        inverse = next(
            value for key, value in outcomes.items()
            if key.service_id is not None
            and key.seam == "before_first_pair_step"
            and checker.K4_RELATION_ID in next(
                service.provenance_ids
                for service in domain.services.services
                if service.service_id == key.service_id
            )
            and len(next(
                service.operation.produced_terms
                for service in domain.services.services
                if service.service_id == key.service_id
            )) > 1
        )
        self.assertIn(inverse.failure_class, {"source", "formal_hole", "collision"})
        self.assertNotEqual(inverse.failure_class, "owner")
        self.assertTrue(inverse.effect_compatible)
        self.assertTrue(inverse.algebraic_complement)
        self.assertEqual(inverse.paired_collapsed.failure_class, "formal_hole")
        self.assertEqual(
            inverse.paired_collapsed.failure_charge.collision_columns,
            (checker._source_state(domain).formal_witness.column,),
        )
        self.assertTrue(inverse.paired_collapsed.algebraic_complement)
        self.assertFalse(inverse.paired_collapsed.coordinate_success)

    def test_paired_collapsed_semantics_are_not_a_producer_boolean(self):
        root = next(row for row in self.domain.roots
                    if row.native and row.mode == "R_then_X")
        domain = replace(self.domain, roots=(root,), controls=())
        seam_rows = checker.reconstruct_canonical_seam_states(domain)
        partitions = checker.reconstruct_effect_partitions(
            domain, seams=seam_rows,
        )
        checked = checker.CheckedSeamAtlas(
            1, len(seam_rows),
            sum(len(row.included_service_ids) for row in partitions),
            sum(len(row.excluded_service_ids) for row in partitions),
            (), seam_rows, partitions, (),
        )
        outcomes = checker.reconstruct_attempt_outcomes(domain, checked)
        key, expected = next(
            (key, value) for key, value in outcomes.items()
            if key.service_id is None
        )
        forged = replace(
            expected,
            paired_collapsed=replace(
                expected.paired_collapsed,
                original_protected_m_untouched=False,
            ),
        )
        atlas = SimpleNamespace(
            attempts=(SimpleNamespace(key=key, outcome=forged),),
            failure_groups=(), complete=True,
        )
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "outcome differs",
        ):
            checker.check_attempt_atlas(
                atlas, expected_outcomes={key: expected},
            )
        forged_owners = replace(
            expected,
            paired_collapsed=replace(
                expected.paired_collapsed,
                collapsed_terminal_owner_counter=(),
                inherited_owner_agreement=None,
            ),
        )
        owner_atlas = SimpleNamespace(
            attempts=(SimpleNamespace(key=key, outcome=forged_owners),),
            failure_groups=(), complete=True,
        )
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "outcome differs",
        ):
            checker.check_attempt_atlas(
                owner_atlas, expected_outcomes={key: expected},
            )


class Plan25Phase5CheckerAdversarialTests(unittest.TestCase):
    """The Phase-5 checker must reach literal, macro, and K4 mutations."""

    @classmethod
    def setUpClass(cls):
        from test_plan25_apoly import _producer_checker_campaign
        from u3_plan25_phase5 import compile_phase5_atlas

        cls.domain, cls.seam_atlas, cls.attempt_atlas = \
            _producer_checker_campaign()
        cls.checked_seams = checker.check_seam_atlas(
            cls.seam_atlas, domain=cls.domain,
        )
        cls.expected_outcomes = checker.reconstruct_attempt_outcomes(
            cls.domain, cls.checked_seams,
        )
        cls.phase5 = compile_phase5_atlas(cls.attempt_atlas)

    def _check(self, atlas):
        return checker.check_phase5_atlas(
            atlas, domain=self.domain, seams=self.checked_seams,
            expected_outcomes=self.expected_outcomes,
        )

    def test_phase5_positive_replay_and_optional_coordinator_seam(self):
        checked = self._check(self.phase5)
        self.assertEqual(checked.effect_row_count, 5)
        self.assertEqual(checked.eligible_outcome_count, 4)
        self.assertEqual(checked.presentation_count, 4)
        self.assertGreater(checked.paired_k4_control_count, 0)
        summary = checker.check_plan25_atlases(
            self.seam_atlas, self.attempt_atlas, self.phase5,
            domain=self.domain,
        )
        self.assertEqual(
            summary["phase5"]["presentation_count"],
            checked.presentation_count,
        )

    def test_literal_effect_cannot_be_forged_from_gauge_zero(self):
        mutant = deepcopy(self.phase5)
        row = mutant.global_effect_census.rows[0]
        object.__setattr__(
            row, "full_combined_effect", row.full_combined_class_effect,
        )
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "effect census",
        ):
            self._check(mutant)

    def test_relative_effect_cannot_erase_more_than_one_formal_input(self):
        mutant = deepcopy(self.phase5)
        row = mutant.global_effect_census.rows[0]
        object.__setattr__(row, "relative_combined_effect", ())
        object.__setattr__(row, "formal_port_relative_complement", True)
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "effect census",
        ):
            self._check(mutant)

    def test_committed_operation_identity_and_sides_are_replayed(self):
        mutant = deepcopy(self.phase5)
        operation = mutant.macro_atlas.presentations[0].operations[0]
        object.__setattr__(operation, "operation_id", _id(
            "forged-committed-operation"
        ))
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "macro presentation",
        ):
            self._check(mutant)

        mutant = deepcopy(self.phase5)
        operation = mutant.macro_atlas.presentations[0].operations[0]
        object.__setattr__(operation, "produced_occurrences", ())
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "produced occurrence|operation",
        ):
            self._check(mutant)

    def test_ambiguity_difference_and_coverage_are_reconstructed(self):
        mutant = deepcopy(self.phase5)
        ambiguity = mutant.macro_atlas.ambiguities[0]
        object.__setattr__(ambiguity, "coefficient_difference", ((0, 1),))
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "ambiguity coefficient",
        ):
            self._check(mutant)

        mutant = deepcopy(self.phase5)
        ambiguity = next(
            row for row in mutant.macro_atlas.ambiguities
            if row.classification != "known_k4_whiskering_or_absorption"
        )
        object.__setattr__(
            ambiguity, "classification",
            "known_k4_whiskering_or_absorption",
        )
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "ambiguity set",
        ):
            self._check(mutant)

        mutant = deepcopy(self.phase5)
        object.__setattr__(
            mutant.macro_atlas, "ambiguities",
            mutant.macro_atlas.ambiguities[:-1],
        )
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "ambiguity set",
        ):
            self._check(mutant)

    def test_every_native_realization_keeps_same_service_k4_join(self):
        mutant = deepcopy(self.phase5)
        object.__setattr__(
            mutant.macro_atlas, "paired_k4_controls",
            mutant.macro_atlas.paired_k4_controls[:-1],
        )
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "K4 controls",
        ):
            self._check(mutant)

    def test_collapsed_k4_failure_resources_and_trace_are_joined(self):
        mutant = deepcopy(self.phase5)
        control = next(
            row for row in mutant.macro_atlas.paired_k4_controls
            if row.collapsed_outcome.failure_charge is not None
        )
        charge = control.collapsed_outcome.failure_charge
        object.__setattr__(charge, "remaining_resource_ids", ())
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "operational joins",
        ):
            self._check(mutant)

        mutant = deepcopy(self.phase5)
        control = mutant.macro_atlas.paired_k4_controls[0]
        object.__setattr__(
            control.collapsed_outcome, "trace",
            (*control.collapsed_outcome.trace, _id("forged-collapsed-step")),
        )
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "operational joins",
        ):
            self._check(mutant)

        mutant = deepcopy(self.phase5)
        control = next(row for row in mutant.macro_atlas.paired_k4_controls
                       if row.service_id is not None)
        object.__setattr__(control, "service_id", _id("wrong-k4-service"))
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "K4 controls",
        ):
            self._check(mutant)


if __name__ == "__main__":
    unittest.main()
