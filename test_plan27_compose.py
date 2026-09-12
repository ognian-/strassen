"""Exact authority and hostile composition tests for Plan 27."""

from __future__ import annotations

from collections import Counter
from types import SimpleNamespace
import unittest

from test_plan27_schedule import (
    bidirectional_added_domain, chain_domain, cleanup_domain, cyclic_domain,
    no_r2_domain, repeated_service_domain,
)
from u3_branch import stable_digest
from u3_plan27_compose import (
    AUTHORITIES, Plan27ComposeError, _deletion_profile,
    compile_joint_presentations,
)
from u3_plan27_schedule import compile_two_hop_schedule


class Plan27ComposeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.domain = chain_domain()
        cls.schedule = compile_two_hop_schedule(*cls.domain[:2])
        cls.atlas = compile_joint_presentations(
            *cls.domain[:2], cls.schedule,
        )

    def test_chain_has_separate_sequential_pair_and_atomic_authorities(self):
        _handoff, _interfaces, upstream, middle, _spectator = self.domain
        rows = tuple(row for row in self.atlas.presentations
                     if row.first_service_id == middle.service_id
                     and row.second_service_id == upstream.service_id)
        self.assertEqual({row.authority for row in rows}, set(AUTHORITIES))
        sequential = tuple(row for row in rows
                           if row.authority == "sequential"
                           and row.source_ready)
        self.assertTrue(sequential)
        roles = []
        by_slot = {
            slot.slot_id: slot.role for slot in sequential[0].operation_slots
        }
        for unit in sequential[0].execution_units:
            self.assertEqual(unit.kind, "operation")
            self.assertEqual(len(unit.member_slot_ids), 1)
            roles.append(by_slot[unit.member_slot_ids[0]])
        # C2 is the second parse slot but the upstream service in this chain.
        self.assertEqual(roles, ["C2", "C1", "G"])
        pair = next(row for row in rows
                    if row.authority == "atomic_pair_plus_service"
                    and row.source_ready)
        self.assertEqual([unit.kind for unit in pair.execution_units],
                         ["operation", "atomic_component"])
        fused = next(row for row in rows
                     if row.authority == "fully_atomic" and row.source_ready)
        self.assertEqual(len(fused.execution_units), 1)
        self.assertEqual(fused.execution_units[0].kind, "atomic_component")
        self.assertEqual(len(fused.execution_units[0].member_slot_ids), 3)

    def test_every_exterior_is_exact_and_target_provenance_is_literal(self):
        for row in self.atlas.presentations:
            self.assertTrue(row.exact_exterior)
            if row.source_ready:
                self.assertEqual(row.target_external_multiplicity, 1)
                self.assertTrue(row.target_from_g)
                self.assertTrue(row.first_service_essential)
                self.assertTrue(row.second_service_essential)
                self.assertTrue(row.r2_ready)

    def test_cyclic_root_has_no_sequential_authority_but_fusion_is_legal(self):
        handoff, interfaces, cycle, provider = cyclic_domain()
        schedule = compile_two_hop_schedule(handoff, interfaces)
        atlas = compile_joint_presentations(handoff, interfaces, schedule)
        rows = tuple(row for row in atlas.presentations
                     if row.first_service_id == cycle.service_id
                     and row.second_service_id == provider.service_id
                     and len(row.cancellation_edges) == 3)
        self.assertTrue(rows)
        sequential = tuple(row for row in rows if row.authority == "sequential")
        self.assertTrue(sequential)
        self.assertTrue(all(not row.source_ready for row in sequential))
        self.assertTrue(any(row.first_failure == "directed_cycle_not_sequential"
                            for row in sequential))
        fused = tuple(row for row in rows if row.authority == "fully_atomic")
        self.assertTrue(fused)
        self.assertTrue(any(row.source_ready for row in fused))
        self.assertTrue(all(not row.ownerless_component for row in fused))

    def test_repeated_service_slots_remain_distinct_and_need_multiplicity(self):
        handoff, interfaces, service = repeated_service_domain()
        schedule = compile_two_hop_schedule(handoff, interfaces)
        atlas = compile_joint_presentations(handoff, interfaces, schedule)
        rows = tuple(row for row in atlas.presentations
                     if row.first_service_id == row.second_service_id)
        self.assertTrue(rows)
        for row in rows:
            self.assertNotEqual(row.operation_slots[1].slot_id,
                                row.operation_slots[2].slot_id)
        # The chain source carries only one copy of either service's complete
        # input side, so no repeated-class row can become source-ready.
        self.assertTrue(all(not row.source_ready for row in rows))

    def test_source_ready_does_not_require_r2_continuation(self):
        handoff, interfaces, upstream, middle = no_r2_domain()
        schedule = compile_two_hop_schedule(handoff, interfaces)
        atlas = compile_joint_presentations(handoff, interfaces, schedule)
        rows = tuple(row for row in atlas.presentations
                     if row.first_service_id == middle.service_id
                     and row.second_service_id == upstream.service_id
                     and row.authority == "fully_atomic")
        self.assertTrue(rows)
        row = next(item for item in rows if item.source_ready)
        self.assertFalse(row.r2_ready)
        self.assertEqual(row.first_failure, "exact_r2_absent")

    def test_bidirectional_added_seam_is_fully_atomic_not_pair_sequential(self):
        handoff, interfaces, middle, loop = bidirectional_added_domain()
        schedule = compile_two_hop_schedule(handoff, interfaces)
        atlas = compile_joint_presentations(handoff, interfaces, schedule)
        rows = tuple(row for row in atlas.presentations
                     if row.first_service_id == middle.service_id
                     and row.second_service_id == loop.service_id
                     and len(row.cancellation_edges) == 3)
        self.assertTrue(any(row.authority == "fully_atomic" for row in rows))
        self.assertFalse(any(row.authority == "atomic_pair_plus_service"
                             for row in rows))
        self.assertTrue(any(row.authority == "sequential"
                            and row.first_failure
                            == "directed_cycle_not_sequential"
                            for row in rows))

    def test_cooutput_cleanup_is_contextually_essential(self):
        handoff, interfaces, first, second, collision_column = cleanup_domain()
        schedule = compile_two_hop_schedule(handoff, interfaces)
        atlas = compile_joint_presentations(handoff, interfaces, schedule)
        rows = tuple(
            row for row in atlas.presentations
            if row.first_service_id == first.service_id
            and row.second_service_id == second.service_id
            and row.authority == "fully_atomic"
            and len(row.cancellation_edges) == 2
        )
        self.assertTrue(rows)
        row = next(item for item in rows if item.source_ready)
        self.assertTrue(row.first_service_essential)
        self.assertTrue(row.second_service_essential)
        self.assertNotIn(collision_column, row.collision_columns)
        deleted = _deletion_profile(
            handoff.source_terms, row.operation_slots,
            row.cancellation_edges, row.operation_slots[2].slot_id,
            handoff.target_witness, handoff.r2_witness, None,
        )
        self.assertTrue(deleted.target_valid)
        self.assertTrue(deleted.source_ready)
        self.assertTrue(deleted.r2_ready)
        self.assertTrue(deleted.protected_preserved)
        self.assertTrue(deleted.anchor_preserved)
        self.assertTrue(deleted.component_rooted)
        self.assertFalse(deleted.ownerless_component)
        self.assertFalse(deleted.resource_reuse)
        self.assertLessEqual(deleted.peak_weight, 32)
        self.assertIn(collision_column, deleted.collision_columns)

    def test_composition_cursor_resumes_to_one_shot_identity(self):
        if self.atlas.presentation_universe_count < 2:
            self.skipTest("fixture has fewer than two presentations")
        first = compile_joint_presentations(
            *self.domain[:2], self.schedule, max_rows=1,
        )
        self.assertFalse(first.complete)
        resumed = compile_joint_presentations(
            *self.domain[:2], self.schedule, cursor=first.cursor,
            max_rows=100_000,
        )
        self.assertTrue(resumed.complete)
        self.assertEqual(resumed.atlas_id, self.atlas.atlas_id)
        forged = SimpleNamespace(
            offset=first.cursor.offset, total=first.cursor.total,
            universe_id=stable_digest("wrong-compose-universe"),
        )
        with self.assertRaisesRegex(Plan27ComposeError, "cursor"):
            compile_joint_presentations(
                *self.domain[:2], self.schedule, cursor=forged,
            )

    def test_kind_counts_are_not_silently_merged(self):
        counts = dict(self.atlas.kind_counts)
        self.assertEqual(set(counts), set(AUTHORITIES))
        self.assertEqual(sum(counts.values()), len(self.atlas.presentations))
        ready = Counter(row.authority for row in self.atlas.presentations
                        if row.source_ready)
        self.assertEqual(dict(self.atlas.source_ready_kind_counts), ready)


if __name__ == "__main__":
    unittest.main()
