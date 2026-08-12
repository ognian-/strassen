"""Focused tests for Plan 14's streamed strict pair atlas."""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from types import SimpleNamespace
import unittest

from plan14_records import add_sparse
from u3_plan14_atoms import compile_atom_shell
from u3_plan14_compatibility import (
    RETAINED_PAIR_WITNESS_LIMIT,
    _pair_is_compatible,
    _pair_witness,
    compatibility_atlas,
)


class Plan14CompatibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.shell = compile_atom_shell()
        cls.atlas = compatibility_atlas()
        cls.nodes = tuple(sorted(
            cls.shell.coordinate_applicable_nodes, key=lambda row: row.node_id,
        ))
        cls.by_id = {row.node_id: row for row in cls.nodes}

    def test_complete_streamed_pair_population(self) -> None:
        atlas = self.atlas
        self.assertEqual(atlas.status, "complete_streamed_summary")
        self.assertIsNone(atlas.first_unvisited_pair)
        self.assertEqual(len(atlas.node_ids), 840)
        self.assertEqual(atlas.generated_pair_check_count, 352_380)
        self.assertEqual(atlas.compatible_pair_count, 283_433)
        self.assertEqual(dict(atlas.pair_type_counts), {
            "primitive/primitive": 112_620,
            "one_step/primitive": 135_792,
            "one_step/one_step": 35_021,
        })
        self.assertEqual(atlas.component_sizes, (840,))
        self.assertEqual(sum(atlas.node_degrees), 2 * 283_433)

    def test_stratified_pair_witnesses_replay_independently(self) -> None:
        witnesses = self.atlas.retained_pair_witnesses
        self.assertEqual(len(witnesses), RETAINED_PAIR_WITNESS_LIMIT)
        self.assertEqual(Counter(row.pair_type for row in witnesses), Counter({
            "primitive/primitive": 32,
            "one_step/primitive": 32,
            "one_step/one_step": 32,
        }))
        for stored in witnesses:
            left = self.by_id[stored.left_node_id]
            right = self.by_id[stored.right_node_id]
            self.assertTrue(_pair_is_compatible(left, right))
            self.assertEqual(_pair_witness(left, right), stored)
            self.assertEqual(
                add_sparse(*(term.signed_entries
                             for node in (left, right) for term in node.terms)),
                stored.summed_boundary_entries,
            )

    def test_overlap_mutations_are_rejected(self) -> None:
        overlapping_goals = next(
            (left, right) for left, right in combinations(self.nodes, 2)
            if set(left.goal_pair) & set(right.goal_pair)
        )
        self.assertFalse(_pair_is_compatible(*overlapping_goals))

        # The measured applicable population happens to have no disjoint-goal
        # shared-column pair.  Mutate only the pair-facing view to force that
        # guard, without constructing a scientifically valid PresentationNode.
        live = self.nodes[0]
        left = SimpleNamespace(
            node_id="A-mutation", coordinate_block_applicable=True,
            goal_pair=(0, 1), active_columns=live.active_columns,
        )
        right = SimpleNamespace(
            node_id="B-mutation", coordinate_block_applicable=True,
            goal_pair=(2, 3), active_columns=live.active_columns,
        )
        self.assertFalse(_pair_is_compatible(left, right))

    def test_no_target_source_cross_collision_escapes_gate(self) -> None:
        # The gate is deliberately stricter than a sequential rewrite: every
        # source and target support is in active_columns, so all cross-side
        # collisions are rejected along with same-side collisions.
        for left, right in combinations(self.nodes, 2):
            if _pair_is_compatible(left, right):
                self.assertFalse(
                    set(term.column_index for term in left.target_terms)
                    & set(term.column_index for term in right.source_terms)
                )
                self.assertFalse(
                    set(term.column_index for term in right.target_terms)
                    & set(term.column_index for term in left.source_terms)
                )

    def test_junction_transition_and_unlock_diagnostics(self) -> None:
        row = self.atlas.junction_transition_diagnostic
        self.assertEqual(row["junction_variant_count"], 24)
        self.assertEqual(row["distinct_exact_junction_endpoint_count"], 48)
        self.assertEqual(row["distinct_directed_edge_count"], 24)
        self.assertEqual(row["source_target_overlap_count"], 0)
        self.assertEqual(row["one_step_chain_count"], 0)
        self.assertEqual(row["single_applicable_node_unlock_count"], 0)
        self.assertEqual(row["compatible_pair_unlock_count"], 0)
        self.assertTrue(row["exact_tensor_keys_used"])
        self.assertFalse(row["support_only_unlocks_used"])


if __name__ == "__main__":
    unittest.main()
