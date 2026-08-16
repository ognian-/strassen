#!/usr/bin/env python3
"""Focused tests for Plan 24's direct residual and frontier layer."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace
import unittest

from plan14_records import add_sparse
from plan17_records import TermWitness
from plan24_records import (
    FormalObligation, PairModeAttempt, RelativeOccurrence,
    RelativePostExpansionState,
)
from u3_branch import stable_digest
from u3_plan24_residuals import (
    DirectDefectAnnotation, DirectRouteOutcome, Plan24ResidualError,
    compile_direct_residual_atlas, compile_scientific_frontier,
    identity_interface_map, validate_direct_population,
)


def _id(label: str) -> str:
    return stable_digest({"plan24-residual-test": label})


def _witness(
    label: str, entries: tuple[tuple[int, int], ...], column: int,
) -> TermWitness:
    row = object.__new__(TermWitness)
    factors = []
    for offset in range(3):
        index = (column + offset) % 9
        factors.append(tuple(1 if cell == index else 0 for cell in range(9)))
    object.__setattr__(row, "column", column)
    object.__setattr__(row, "entries", entries)
    object.__setattr__(row, "factors", tuple(factors))
    object.__setattr__(row, "spatial_class", "synthetic")
    object.__setattr__(row, "profile", "synthetic")
    object.__setattr__(row, "flexible", False)
    object.__setattr__(row, "term_sha256", _id(f"witness:{label}"))
    return row


class Plan24ResidualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source = _witness("source", ((0, 1),), 10)
        cls.hole = _witness("hole", ((1, 1), (2, 1)), 20)
        cls.part_a = _witness("part-a", ((1, 1),), 30)
        cls.part_b = _witness("part-b", ((2, 1),), 40)
        cls.need_a = _witness("need-a", ((8, 1),), 50)
        cls.need_b = _witness("need-b", ((9, 1),), 60)
        cls.repair = _witness("repair", ((10, 1),), 70)
        cls.arm_id = _id("arm")
        cls.obligation = FormalObligation.create(
            witness=cls.hole, formal_owner_id="formal:arm",
            cut_id=cls.arm_id, entrance_operation_id=_id("entrance"),
            provenance_ids=(_id("provenance"),),
        )

    def state(self) -> RelativePostExpansionState:
        occurrences = []
        for ordinal, (witness, origin) in enumerate((
            (self.source, "named_source"),
            (self.part_a, "formal_arm"),
            (self.part_b, "formal_arm"),
        )):
            occurrences.append(RelativeOccurrence.create(
                instance_ordinal=ordinal, witness=witness,
                owners=("owner:source",), origin=origin,
                operation_id=(None if origin == "named_source"
                              else self.obligation.entrance_operation_id),
                provenance_ids=(),
            ))
        rows = tuple(sorted(occurrences, key=lambda row: (
            row.witness.term_key, row.witness.term_sha256,
            row.instance_ordinal, row.occurrence_id,
        )))
        return RelativePostExpansionState.create(
            arm_id=self.arm_id, source_future_id=_id("source-future"),
            live_occurrences=rows, formal_obligation=self.obligation,
            source_tensor_entries=self.source.entries,
            conditional_tensor_entries=add_sparse(
                self.source.entries, self.hole.entries,
            ),
            boundary_entries=(), goal_pairs=(),
            remaining_resource_ids=(), used_resource_ids=(),
            path_ids=(self.obligation.entrance_operation_id, _id("expansion")),
            step_kinds=("relative", "macro"),
            step_roles=("formal_A_entrance", "direct_A_expansion"),
            peak_weight=3,
        )

    def attempt(
        self, label: str, missing, *, mode: str = "R_then_X",
        variants=(), status: str | None = None,
    ) -> PairModeAttempt:
        state = self.state()
        missing = tuple(sorted(missing, key=lambda row: (
            row.term_key, row.term_sha256,
        )))
        status = status or ("blocked" if missing else "context_obstruction")
        success = status == "conditional_suffix"
        return PairModeAttempt.create(
            pair_id=_id(f"pair:{label}"), arm_id=self.arm_id,
            prefix_admissibility_id=_id("prefix-admissibility"), mode=mode,
            before_state_id=state.state_id,
            after_state_id=state.state_id if success else None,
            formal_obligation_id=self.obligation.obligation_id,
            common_trace_id=(None if mode == "atomic" else _id(f"trace:{label}")),
            atomic_slot_id=(_id(f"slot:{label}") if mode == "atomic" else None),
            atomic_variant_ids=tuple(sorted(variants)), step_ids=(),
            missing_terms=missing, extra_terms=(), cancellation_edge_ids=(),
            gauge_adapter_ids=(), resource_before_id=None,
            resource_after_id=None, cooutput_fates=(),
            failed_stage=None if success else (
                "atomic_R1_X" if mode == "atomic" else "R1_consumer"
            ),
            collision_columns=(), pre_frontier_weight=3,
            reduced_live_weight=3, status=status,
            conditional_repair_ready=success, exact_729_replay=True,
            inverse_control=False,
        )

    def outcome(
        self, label: str, missing, *, required=None, mode="R_then_X",
        variants=(), variant=None, status=None, charges=(), present=None,
        extras=(),
    ) -> DirectRouteOutcome:
        required = tuple(missing if required is None else required)
        attempt = self.attempt(
            label, missing, mode=mode, variants=variants, status=status,
        )
        success = attempt.status == "conditional_suffix"
        return DirectRouteOutcome.create(
            attempt=attempt, seam_state=self.state(),
            atomic_variant_id=variant, route_status=attempt.status,
            failing_stage=None if success else attempt.failed_stage,
            failure_reason=None if success else "synthetic_failure",
            required_terms=() if success else required,
            present_terms=present,
            missing_terms=() if success else missing,
            extra_terms=extras,
            remaining_suffix_roles=() if success else (
                "atomic_R1_X" if mode == "atomic" else "R1_consumer",
                "conditional_repair_preflight",
            ),
            repair_required_terms=() if success else (self.repair,),
            protected_occurrence_ids=(), forbidden_columns=(61_843,),
            context_obstruction_charges=charges,
            result_state_id=self.state().state_id if success else None,
        )

    def test_atomic_variants_survive_while_queries_are_minimised(self) -> None:
        first = _id("variant:first")
        second = _id("variant:second")
        variants = (first, second)
        attempt = self.attempt(
            "atomic-shared", (self.need_a, self.need_b),
            mode="atomic", variants=variants,
        )
        common = dict(
            attempt=attempt, seam_state=self.state(), route_status="blocked",
            failing_stage="atomic_R1_X", failure_reason="missing",
            required_terms=(self.need_a, self.need_b),
            remaining_suffix_roles=(
                "atomic_R1_X", "conditional_repair_preflight",
            ),
            repair_required_terms=(self.repair,),
            forbidden_columns=(61_843,),
        )
        smaller = DirectRouteOutcome.create(
            **common, atomic_variant_id=first,
            present_terms=(self.need_b,), missing_terms=(self.need_a,),
            replay_result_id=_id("result:first"),
        )
        larger = DirectRouteOutcome.create(
            **common, atomic_variant_id=second, present_terms=(),
            missing_terms=(self.need_a, self.need_b),
            replay_result_id=_id("result:second"),
        )
        atlas = compile_direct_residual_atlas((larger, smaller))
        self.assertEqual(len(atlas.logical_trial_ids), 1)
        self.assertEqual(len(atlas.outcomes), 2)
        self.assertEqual(len(atlas.residuals), 2)
        self.assertEqual(len(atlas.operational_antichain), 1)
        cell = atlas.operational_antichain[0]
        self.assertEqual(cell.outcome_ids, (smaller.outcome_id,))
        self.assertEqual(len(cell.dominated_residual_ids), 1)

    def test_equal_atomic_residuals_share_query_without_losing_routes(self) -> None:
        first = _id("equal-variant:first")
        second = _id("equal-variant:second")
        variants = (first, second)
        attempt = self.attempt(
            "atomic-equal", (self.need_a,), mode="atomic",
            variants=variants,
        )
        common = dict(
            attempt=attempt, seam_state=self.state(), route_status="blocked",
            failing_stage="atomic_R1_X", failure_reason="missing",
            required_terms=(self.need_a,), missing_terms=(self.need_a,),
            remaining_suffix_roles=(
                "atomic_R1_X", "conditional_repair_preflight",
            ),
            repair_required_terms=(self.repair,),
            forbidden_columns=(61_843,),
        )
        left = DirectRouteOutcome.create(
            **common, atomic_variant_id=first,
            replay_result_id=_id("equal-result:first"),
        )
        right = DirectRouteOutcome.create(
            **common, atomic_variant_id=second,
            replay_result_id=_id("equal-result:second"),
        )
        atlas = compile_direct_residual_atlas((left, right))
        self.assertEqual(len(atlas.outcomes), 2)
        self.assertEqual(len(atlas.residuals), 1)
        self.assertEqual(set(atlas.operational_antichain[0].outcome_ids), {
            left.outcome_id, right.outcome_id,
        })

    def test_variant_specific_extras_cannot_share_a_typed_residual(self) -> None:
        left = self.outcome(
            "extra-left", (self.need_a,), extras=(self.part_a,),
        )
        right = self.outcome(
            "extra-right", (self.need_a,), extras=(self.part_b,),
        )
        atlas = compile_direct_residual_atlas((left, right))
        self.assertEqual(len(atlas.residuals), 2)
        self.assertEqual(len(atlas.operational_antichain), 2)
        self.assertEqual(
            {tuple(row.extra_terms) for row in atlas.residuals},
            {(self.part_a,), (self.part_b,)},
        )

    def test_scientific_dominance_requires_an_explicit_interface_map(self) -> None:
        smaller = self.outcome(
            "scientific-small", (self.need_a,),
            required=(self.need_a, self.need_b), present=(self.need_b,),
        )
        larger = self.outcome(
            "scientific-large", (self.need_a, self.need_b),
            required=(self.need_a, self.need_b), present=(),
        )
        atlas = compile_direct_residual_atlas((larger, smaller))
        readiness = {
            row.residual_id: "no_provider" for row in atlas.residuals
        }
        unmapped = compile_scientific_frontier(
            atlas, (), provider_readiness=readiness,
        )
        self.assertEqual(len(unmapped.rows), 2)
        interfaces = {row.residual_id: row for row in atlas.interfaces}
        residuals = {row.attempt_id: row for row in atlas.residuals}
        small_residual = residuals[smaller.attempt.attempt_id]
        large_residual = residuals[larger.attempt.attempt_id]
        mapping = identity_interface_map(
            interfaces[small_residual.residual_id],
            interfaces[large_residual.residual_id],
        )
        mapped = compile_scientific_frontier(
            atlas, (mapping,), provider_readiness=readiness,
        )
        self.assertEqual(mapped.residual_ids, (small_residual.residual_id,))
        self.assertEqual(
            mapped.rows[0].dominates_residual_ids,
            (large_residual.residual_id,),
        )

    def test_exact_witness_identity_and_zero_context_charge_are_preserved(self) -> None:
        left = self.outcome("identity-left", (self.need_a,))
        right = self.outcome("identity-right", (self.need_b,))
        atlas = compile_direct_residual_atlas((left, right))
        interfaces = {row.residual_id: row for row in atlas.interfaces}
        residuals = {row.attempt_id: row for row in atlas.residuals}
        left_residual = residuals[left.attempt.attempt_id]
        right_residual = residuals[right.attempt.attempt_id]
        mapping = identity_interface_map(
            interfaces[left_residual.residual_id],
            interfaces[right_residual.residual_id],
        )
        frontier = compile_scientific_frontier(
            atlas, (mapping,), provider_readiness={
                left_residual.residual_id: "no_provider",
                right_residual.residual_id: "no_provider",
            },
        )
        self.assertEqual(len(frontier.rows), 2)

        zero = self.outcome(
            "zero-context", (), required=(), status="context_obstruction",
            charges=("collision_column:61843",), present=(),
        )
        zero_atlas = compile_direct_residual_atlas((zero,))
        zero_frontier = compile_scientific_frontier(
            zero_atlas, (), provider_readiness={},
        )
        self.assertEqual(
            zero_frontier.rows[0].provider_readiness,
            "not_queried_zero_witness",
        )

    def test_provider_readiness_and_input_order_are_not_silent_choices(self) -> None:
        left = self.outcome("order-left", (self.need_a,))
        right = self.outcome("order-right", (self.need_b,))
        forward = compile_direct_residual_atlas((left, right))
        reverse = compile_direct_residual_atlas((right, left))
        self.assertEqual(forward.atlas_id, reverse.atlas_id)
        with self.assertRaisesRegex(
            Plan24ResidualError, "provider readiness",
        ):
            compile_scientific_frontier(
                forward, (), provider_readiness={},
            )

    def test_live_population_rejects_count_preserving_and_variant_drops(self) -> None:
        ordered_r = self.outcome(
            "cartesian", (self.need_a,), mode="R_then_X",
        )
        ordered_x = self.outcome(
            "cartesian", (self.need_a,), mode="X_then_R",
        )
        variant_ids = (_id("cartesian:v0"), _id("cartesian:v1"))
        atomic_attempt = self.attempt(
            "cartesian", (self.need_a,), mode="atomic",
            variants=variant_ids,
        )
        atomic_rows = tuple(DirectRouteOutcome.create(
            attempt=atomic_attempt, seam_state=self.state(),
            atomic_variant_id=variant_id, route_status="blocked",
            failing_stage="atomic_R1_X", failure_reason="missing",
            required_terms=(self.need_a,), missing_terms=(self.need_a,),
            remaining_suffix_roles=(
                "atomic_R1_X", "conditional_repair_preflight",
            ),
            repair_required_terms=(self.repair,),
            forbidden_columns=(61_843,),
            replay_result_id=_id(f"cartesian-result:{variant_id}"),
        ) for variant_id in variant_ids)
        pair_id = ordered_r.attempt.pair_id
        composition = SimpleNamespace(
            source_interface=SimpleNamespace(
                pair_cells=(SimpleNamespace(pair_id=pair_id),),
                prefixes=(SimpleNamespace(arm_id=self.arm_id),),
            ),
            pair_slots=(SimpleNamespace(
                pair_id=pair_id,
                variants=tuple(SimpleNamespace(variant_id=row)
                               for row in variant_ids),
            ),),
        )
        complete = (ordered_r, ordered_x, *atomic_rows)
        validate_direct_population(complete, composition)
        with self.assertRaisesRegex(
            Plan24ResidualError, "dropped or substituted",
        ):
            validate_direct_population(complete[:-1], composition)

        outsider = self.outcome(
            "outsider", (self.need_a,), mode="X_then_R",
        )
        with self.assertRaisesRegex(
            Plan24ResidualError, "Cartesian product",
        ):
            validate_direct_population(
                (ordered_r, outsider, *atomic_rows), composition,
            )

    def test_defect_profiles_are_checked_annotations_not_state_keys(self) -> None:
        outcome = self.outcome("defect-annotation", (self.need_a,))
        source_profile = SimpleNamespace(
            v_cells=(1, 3), u0_cells=(4,), u1_cells=(5,),
            input_binding=_id("source-profile"),
        )
        seam_profile = SimpleNamespace(
            v_cells=(2, 3), u0_cells=(6,), u1_cells=(7,),
            input_binding=_id("seam-profile"),
        )
        annotation = DirectDefectAnnotation.create(
            outcome_id=outcome.outcome_id,
            source_profile=source_profile, seam_profile=seam_profile,
        )
        self.assertEqual(annotation.repaired_old_v_cells, (1,))
        self.assertEqual(annotation.damaged_v_cells, (2,))
        with self.assertRaisesRegex(
            Plan24ResidualError, "old-V change",
        ):
            replace(annotation, repaired_old_v_cells=())

        plain = compile_direct_residual_atlas((outcome,))
        annotated = compile_direct_residual_atlas(
            (outcome,), defect_annotations=(annotation,),
        )
        self.assertEqual(plain.logical_trial_ids, annotated.logical_trial_ids)
        self.assertEqual(
            tuple(row.residual_id for row in plain.residuals),
            tuple(row.residual_id for row in annotated.residuals),
        )
        self.assertEqual(
            tuple(row.query_id for row in plain.operational_antichain),
            tuple(row.query_id for row in annotated.operational_antichain),
        )
        self.assertNotEqual(plain.atlas_id, annotated.atlas_id)
        self.assertEqual(
            annotated.defect_annotations, (annotation,),
        )

        with self.assertRaisesRegex(
            Plan24ResidualError, "do not cover",
        ):
            compile_direct_residual_atlas(
                (outcome,), defect_annotations=(
                    DirectDefectAnnotation.create(
                        outcome_id=_id("wrong-outcome"),
                        source_profile=source_profile,
                        seam_profile=seam_profile,
                    ),
                ),
            )


if __name__ == "__main__":
    unittest.main()
