#!/usr/bin/env python3
"""Focused route-erasure, exact occurrence, and transport tests for Plan 19."""

from __future__ import annotations

from dataclasses import replace
import unittest

from plan19_records import ExactTerminalMacro
from u3_branch import stable_digest
from u3_plan17_orbits import derive_root_stabilizer
from u3_plan19_context import (
    DirectMacroBinding, ExactContextStep, _context_campaign_payload,
    apply_coupled_relation, apply_cross_demand, apply_direct_macros,
    apply_named_relation, compile_context_campaign, full_defect_profile,
    coupled_teacher_owner_assignment, merge_equivalent_states,
    reconstruct_coordinate_root, sequential_macro_regression,
    transport_coordinate_state,
)
from u3_plan19_demands import compile_context_demands
from u3_symmetry import U3Symmetry, symmetry_group


class Plan19ContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.foundation = compile_context_demands()
        cls.cross = cls.foundation.cross_demands[0]
        cls.coupled = cls.foundation.coupled_demands[0]
        cls.root = reconstruct_coordinate_root(
            cls.foundation.core_by_id[cls.cross.core_id],
        )
        cls.cross_result, cls.cross_reason = apply_cross_demand(
            cls.root, cls.cross, cls.foundation.terminal_by_id,
        )

    def test_literal_root_and_compact_trace_replay(self) -> None:
        self.assertEqual((len(self.root.terms), self.root.defect.score,
                          len(self.root.defect.v_cells)), (23, (18, 0), 18))
        complete = full_defect_profile(self.root)
        self.assertEqual(complete.input_binding, self.root.defect.input_binding)
        self.assertEqual(complete.v_cells, self.root.defect.v_cells)
        self.assertEqual(len(complete.nonlinear_residuals), 729)

    def test_atomic_joint_macro_and_six_orders_agree(self) -> None:
        macros = tuple(self.foundation.terminal_by_id[row]
                       for row in self.cross.terminal_ids)
        joint, reason = apply_direct_macros(self.root, macros)
        self.assertEqual(reason, "applied")
        self.assertIsNotNone(joint)
        assert joint is not None
        self.assertEqual(joint.witnesses, self.cross.source_terms)
        self.assertEqual(len(joint.steps), 1)
        self.assertEqual(len(joint.steps[0].terminal_bindings), 3)
        sequential = sequential_macro_regression(self.root, macros)
        self.assertEqual(len(sequential), 6)
        self.assertEqual({reason for _, reason, _ in sequential}, {"applied"})
        self.assertEqual({future for _, _, future in sequential},
                         {joint.future_id})

    def test_historical_routes_are_not_application_keys(self) -> None:
        original = self.foundation.terminal_by_id[self.cross.terminal_ids[0]]
        annotation_only = replace(
            original, historical_route_ids=("0" * 64,),
            old_declared_route_ids=(),
        )
        left, left_reason = apply_direct_macros(self.root, (original,))
        right, right_reason = apply_direct_macros(
            self.root, (annotation_only,),
        )
        self.assertEqual((left_reason, right_reason), ("applied", "applied"))
        assert left is not None and right is not None
        self.assertEqual(left.future_id, right.future_id)
        self.assertEqual(left, right)

    def test_cross_demand_replays_exact_owner_projection(self) -> None:
        self.assertEqual(self.cross_reason, "applied")
        self.assertIsNotNone(self.cross_result)
        result = self.cross_result
        assert result is not None
        self.assertEqual(result.witnesses, self.cross.result_terms)
        self.assertEqual(result.relation_depth, 1)
        self.assertEqual(result.demand_ids, (self.cross.demand_id,))
        self.assertEqual(result.interaction_kinds, ("cross",))
        self.assertFalse(result.steps[-1].canceled_pairs)
        self.assertEqual(result.defect.score, (18, 0))
        self.assertEqual(len(result.defect.v_cells), 18)

    def test_cross_relation_rejects_wrong_owner_assignment(self) -> None:
        macros = tuple(self.foundation.terminal_by_id[row]
                       for row in self.cross.terminal_ids)
        context, reason = apply_direct_macros(self.root, macros)
        self.assertEqual(reason, "applied")
        assert context is not None
        owners = dict(self.cross.owner_assignment)
        key = next(iter(owners))
        owners[key] = ()
        result, reason = apply_named_relation(
            context, self.cross.directed_relation_id,
            expected_required_owners=owners,
        )
        self.assertIsNone(result)
        self.assertEqual(reason, "tagged_owner_assignment_mismatch")

    def test_source_sign_and_seed_slot_are_literal(self) -> None:
        macro = self.foundation.terminal_by_id[self.cross.terminal_ids[0]]
        other_seed = next(
            row.witness for row in self.root.terms
            if row.origin.startswith("seed:")
            and row.witness.column != macro.seed_term.column
        )
        # The strict macro constructor catches the changed equality before an
        # application can confuse same role with same literal occurrence.
        with self.assertRaises(ValueError):
            replace(macro, seed_term=other_seed)

    def test_fake_macro_cannot_authorize_a_certificate_step(self) -> None:
        macro = self.foundation.terminal_by_id[self.cross.terminal_ids[0]]
        one, reason = apply_direct_macros(self.root, (macro,))
        self.assertEqual(reason, "applied")
        assert one is not None
        binding = one.steps[0].terminal_bindings[0]
        fake_id = "0" * 64
        fake_binding = replace(
            binding, terminal_id=fake_id,
            equality_sha256=stable_digest({
                "schema": "plan19_direct_macro_binding_v1",
                "terminal": fake_id,
                "seed_id": binding.seed_id,
                "slot": binding.seed_slot,
                "goal_pair": list(binding.goal_pair),
                "source": binding.source_term.to_data(),
                "endpoint": [row.to_data()
                             for row in binding.endpoint_terms],
            }),
        )
        fake_step = replace(
            one.steps[0], operation_ids=(fake_id,),
            terminal_bindings=(fake_binding,),
        )
        with self.assertRaisesRegex(ValueError, "frozen literal registry"):
            replace(one, steps=(fake_step,))

    def test_fake_noop_relation_cannot_authorize_a_step(self) -> None:
        source = next(row for row in self.root.terms
                      if row.origin.startswith("seed:"))
        fake_id = "0" * 64
        fake_step = ExactContextStep(
            "exact_relation", (fake_id,), (), (source.witness,),
            (source.witness,), ((source.term_key, source.owners),),
            ((source.term_key, source.owners),), (), 23, 23, 23,
            ("descendant",), (),
        )
        with self.assertRaisesRegex(ValueError, "frozen 516-row"):
            replace(
                self.root, steps=(fake_step,), relation_depth=1,
                authority="direct_coordinate_macro",
            )

    def test_coupled_teacher_replays_without_opaque_replacement(self) -> None:
        root = reconstruct_coordinate_root(
            self.foundation.core_by_id[self.coupled.core_id],
        )
        result, reason = apply_coupled_relation(
            root, self.coupled, self.foundation.terminal_by_id,
        )
        self.assertEqual(reason, "applied")
        self.assertIsNotNone(result)
        assert result is not None
        self.assertEqual((len(result.terms), result.relation_depth), (28, 1))
        self.assertEqual(result.teacher_ids,
                         (self.coupled.application_id,))
        self.assertEqual(result.steps[-1].interaction_kinds, ("coupled",))

    def test_coupled_teacher_binds_routes_and_exact_owners(self) -> None:
        root = reconstruct_coordinate_root(
            self.foundation.core_by_id[self.coupled.core_id],
        )
        expected = coupled_teacher_owner_assignment(root, self.coupled)
        self.assertEqual(len(expected), 2)
        self.assertEqual(len({owners[0].split(":")[1]
                              for _, owners in expected}), 2)
        macros = tuple(self.foundation.terminal_by_id[row]
                       for row in self.coupled.source_terminal_ids)
        context, reason = apply_direct_macros(root, macros)
        self.assertEqual(reason, "applied")
        assert context is not None
        forged = dict(expected)
        key = next(iter(forged))
        other = next(owners for other_key, owners in expected
                     if other_key != key)
        forged[key] = other
        result, reason = apply_named_relation(
            context, self.coupled.directed_relation_id,
            expected_required_owners=forged,
            interaction_kind="coupled",
            interaction_id=self.coupled.application_id,
        )
        self.assertIsNone(result)
        self.assertEqual(reason, "tagged_owner_assignment_mismatch")

    def test_coupled_teacher_rejects_mutated_source_route_binding(self) -> None:
        other = next(row for row in self.foundation.coupled_demands
                     if row.application_id != self.coupled.application_id)
        payload = {
            "schema": "plan19_coupled_context_demand_v1",
            "application": other.application_id,
            "move": self.coupled.move_id,
            "relation": self.coupled.directed_relation_id,
            "core": self.coupled.core_id,
            "source_terminals": list(self.coupled.source_terminal_ids),
            "missing": list(self.coupled.missing_terminal_ids),
            "weights": [self.coupled.source_weight,
                        self.coupled.result_weight],
            "source_state": self.coupled.source_state_sha256,
            "result_state": self.coupled.result_state_sha256,
        }
        forged = replace(
            self.coupled, application_id=other.application_id,
            placement_id=stable_digest(payload),
        )
        root = reconstruct_coordinate_root(
            self.foundation.core_by_id[self.coupled.core_id],
        )
        result, reason = apply_coupled_relation(
            root, forged, self.foundation.terminal_by_id,
        )
        self.assertIsNone(result)
        self.assertIn(reason, {
            "coupled demand terminal IDs do not bind its teacher source routes",
            "coupled teacher move or required owner domain changed",
        })

    def test_whole_certificate_transport_uses_all_six_actions(self) -> None:
        result = self.cross_result
        assert result is not None
        images = []
        for element in derive_root_stabilizer():
            image, reason = transport_coordinate_state(
                result, element,
                terminal_by_id=self.foundation.terminal_by_id,
            )
            self.assertEqual(reason, "applied")
            self.assertIsNotNone(image)
            assert image is not None
            self.assertEqual(image.defect.score, result.defect.score)
            self.assertEqual(len(image.action_ids), 1)
            images.append(image)
        self.assertEqual(len(images), 6)
        self.assertEqual(len({row.core_id for row in images}), 6)

    def test_identity_transport_retains_negative_presentations(self) -> None:
        result = self.cross_result
        assert result is not None
        self.assertTrue(any(
            coefficient < 0 for row in result.witnesses
            for factor in row.factors for coefficient in factor
        ))
        image, reason = transport_coordinate_state(
            result, U3Symmetry.identity(),
            terminal_by_id=self.foundation.terminal_by_id,
        )
        self.assertEqual(reason, "applied")
        assert image is not None
        self.assertEqual(image.future_id, result.future_id)
        merged = merge_equivalent_states(result, image)
        self.assertEqual(merged.future_id, result.future_id)
        self.assertEqual(merged.action_ids, image.action_ids)

    def test_action_outside_root_stabilizer_is_rejected(self) -> None:
        outside = next(row for row in symmetry_group()
                       if row not in derive_root_stabilizer())
        result, reason = transport_coordinate_state(self.root, outside)
        self.assertIsNone(result)
        self.assertEqual(reason, "action_outside_H_root")

    def test_annotations_do_not_enter_future_identity(self) -> None:
        result = self.cross_result
        assert result is not None
        annotated = replace(result, action_ids=("f" * 64,))
        self.assertEqual(result.future_key, annotated.future_key)
        self.assertEqual(result.future_id, annotated.future_id)
        self.assertNotEqual(result.state_id, annotated.state_id)

    def test_all_368_cross_rows_replay(self) -> None:
        roots = {}
        for demand in self.foundation.cross_demands:
            if demand.core_id not in roots:
                roots[demand.core_id] = reconstruct_coordinate_root(
                    self.foundation.core_by_id[demand.core_id],
                )
            root = roots[demand.core_id]
            result, reason = apply_cross_demand(
                root, demand, self.foundation.terminal_by_id,
            )
            self.assertEqual(reason, "applied", demand.demand_id)
            self.assertIsNotNone(result)
        self.assertEqual(len(self.foundation.cross_demands), 368)
        self.assertEqual(len(roots), 12)

    def test_all_288_coupled_rows_replay(self) -> None:
        roots = {}
        states = []
        for demand in self.foundation.coupled_demands:
            if demand.core_id not in roots:
                roots[demand.core_id] = reconstruct_coordinate_root(
                    self.foundation.core_by_id[demand.core_id],
                )
            result, reason = apply_coupled_relation(
                roots[demand.core_id], demand,
                self.foundation.terminal_by_id,
            )
            self.assertEqual(reason, "applied", demand.placement_id)
            self.assertIsNotNone(result)
            assert result is not None
            states.append(result)
        self.assertEqual(len(states), 288)
        self.assertEqual(len({row.future_id for row in states}), 288)
        self.assertEqual(len(roots), 72)

    def test_complete_raw_context_campaign_reconciles(self) -> None:
        campaign = compile_context_campaign()
        self.assertEqual(
            (
                len(campaign.cross_states), len(campaign.cross_images),
                len(campaign.coupled_states),
                len(campaign.coupled_representatives),
                len(campaign.coupled_saturation_images),
                len(campaign.raw_entrances),
            ),
            (368, 2_208, 288, 48, 288, 2_208),
        )
        # The coupled teacher results are not an extra raw future family:
        # every one resolves inside the cross-image entrance set.
        self.assertEqual(
            {row.future_id for row in campaign.coupled_states}
            - {row.future_id for row in campaign.cross_images},
            set(),
        )
        self.assertEqual(
            campaign.campaign_sha256,
            "f9c6257c4e0d181cac1c3bc6c06dc2dc62949b65c09bc68a1a3815db8da2a0d3",
        )
        changed = list(campaign.coupled_saturation_images)
        changed[0] = replace(changed[0], teacher_ids=("f" * 64,))
        values = (
            campaign.cross_states, campaign.cross_images,
            campaign.coupled_states, campaign.coupled_representatives,
            tuple(changed), campaign.raw_entrances,
            campaign.cross_dispositions, campaign.coupled_dispositions,
            campaign.transport_dispositions,
        )
        with self.assertRaisesRegex(ValueError, "incomplete or malformed"):
            replace(
                campaign, coupled_saturation_images=tuple(changed),
                campaign_sha256=stable_digest(
                    _context_campaign_payload(*values)
                ),
            )


if __name__ == "__main__":
    unittest.main()
