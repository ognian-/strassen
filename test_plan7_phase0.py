"""Focused acceptance controls for Plan-7 Phase 0 and Lane A's first layer."""

from __future__ import annotations

import unittest

from plan6_fixtures import block26_u3_fixture, naive_u3_fixture
from plan7_records import (
    PLAN7_RECORD_KINDS,
    ArtifactBindings,
    Plan7ProofRecord,
    Plan7RecordError,
    RejectionProof,
    WorkInterval,
    baseline_fixture,
    phase0_manifest,
    raw_tight_seed_tuple_count,
    verify_plan6_baseline,
)
from u3_branch import tight_q_goal_zero_branch
from u3_completion import bounded_q_goal_zero_search
from u3_move_descent import (
    MoveCapVector,
    U3MoveDescentError,
    bounded_move_descent,
    phase0_block26_layer,
)
from u3_moves import BASE_CORNER, canonical_embedded_move, embedded_move
from u3_symmetry import apply_word, canonical_word, word_stabilizer


class Plan7RecordTests(unittest.TestCase):
    def test_manifest_freezes_resources_and_an_entire_exact_stratum(self) -> None:
        manifest = phase0_manifest()
        domain = manifest["scientific_domain"]
        envelope = manifest["resource_envelope"]
        self.assertEqual(domain["raw_goal_pair_matching_count"], 233_107_875)
        self.assertEqual(domain["raw_concrete_four_seed_tuple_count"], 15_731_678_979)
        self.assertEqual(raw_tight_seed_tuple_count(), 15_731_678_979)
        self.assertEqual(domain["minimum_domain"],
                         "entire_clean_z0_weight23_stratum")
        self.assertTrue(domain["one_matching_or_seed_tuple_is_only_an_integration_unit"])
        self.assertTrue(envelope["limits_end_an_interval_and_do_not_define_its_domain"])
        self.assertFalse(envelope["production_search_allowed_in_phase_0"])
        self.assertFalse(manifest["production_search_run"])

    def test_all_named_record_kinds_require_complete_digest_bindings(self) -> None:
        digest = "0" * 64
        bindings = ArtifactBindings(*((digest,) * 10))
        rejection = RejectionProof(
            "typed_test_rejection", "one_fixture", {"witness": [1, 2, 3]}
        )
        ids = {
            Plan7ProofRecord(
                kind, "clean-signable", "phi", "bounded_fixture", bindings,
                {"ordinal": ordinal}, rejection if ordinal == 0 else None,
            ).record_id
            for ordinal, kind in enumerate(PLAN7_RECORD_KINDS)
        }
        self.assertEqual(len(ids), len(PLAN7_RECORD_KINDS))
        with self.assertRaises(Plan7RecordError):
            ArtifactBindings(*(("not-a-digest",) + (digest,) * 9))

    def test_resumed_suffix_cannot_be_promoted_to_root_completion(self) -> None:
        naive = naive_u3_fixture().indices
        spec = tight_q_goal_zero_branch(weight=27, z=0, mode="clean-complete")
        prefix = bounded_q_goal_zero_search(
            spec, candidate_indices=naive, max_nodes=10, max_hits=1,
        )
        self.assertIsNotNone(prefix.end_cursor)
        suffix = bounded_q_goal_zero_search(
            spec, candidate_indices=naive, max_nodes=20, max_hits=1,
            cursor=prefix.end_cursor,
        )
        interval = WorkInterval.from_search_outcome(suffix)
        self.assertTrue(interval.completed_remaining_suffix)
        self.assertFalse(interval.starts_at_root)
        self.assertFalse(interval.completed_root_interval)
        with self.assertRaises(Plan7RecordError):
            WorkInterval("root", "suffix", None, False, True, True)

    def test_exact_100000_node_baseline_replays_full_cursor(self) -> None:
        verification = verify_plan6_baseline(full_replay=True)
        self.assertTrue(verification["exact_counters_and_cursor_reproduced"])
        self.assertFalse(verification["root_interval_completed"])
        fixture = verification["fixture"]
        self.assertEqual(fixture["pruning_counts"]["residual_hamming_lower_bound"],
                         93_764)
        self.assertEqual(len(fixture["first_unvisited_cursor"]["path"]), 21)

    def test_baseline_fixture_returns_a_fresh_cursor_payload(self) -> None:
        first = baseline_fixture()
        first["first_unvisited_cursor"]["path"].append(91_124)
        second = baseline_fixture()
        self.assertEqual(len(second["first_unvisited_cursor"]["path"]), 21)


class Plan7MoveDescentTests(unittest.TestCase):
    def test_block26_nontrivial_layer_retains_exact_frontier_and_parents(self) -> None:
        outcome = phase0_block26_layer()
        data = outcome.to_data()
        counters = data["counters"]
        self.assertEqual(outcome.start_stabilizer_order, 12)
        self.assertEqual((len(outcome.states), len(outcome.parent_edges),
                          len(outcome.exact_queue_frontier)), (9, 8, 8))
        self.assertEqual(counters["source_move_embeddings_scanned"], 931_500)
        self.assertEqual(counters["unique_admissible_moves"], 90)
        self.assertEqual(counters["source_duplicates_after_caps"], 270)
        self.assertEqual(counters["new_states_admitted"], 8)
        self.assertEqual(counters["fixed_start_symmetry_or_exact_duplicate_states"], 82)
        self.assertEqual(counters["clean_endpoints_independently_gated"], 8)
        self.assertEqual(counters["clean_signable_endpoints"], 8)
        self.assertTrue(outcome.completed_declared_cap_from_root)
        self.assertIsNone(
            data["work_interval"]["first_unvisited_within_cap_state_id"]
        )
        self.assertEqual(
            len(data["work_interval"]["retained_widening_frontier_state_ids"]), 8
        )
        self.assertFalse(data["scope"]["native_u3_kernel_complete"])
        self.assertFalse(data["scope"]["chart_branch_exclusion"])
        self.assertFalse(data["scope"]["rational_path_claimed"])
        self.assertFalse(data["scope"]["signed_atom_transport_used"])
        self.assertTrue(all(
            state.parent_edge_id is not None
            for state in outcome.states if state.atom_depth
        ))
        self.assertTrue(all(
            record["realization_gate"]["status"]
            == "verified_clean_unit_realization"
            for record in outcome.candidate_gate_records
        ))

        stabilizer = word_stabilizer(outcome.start_support)
        states = {state.visited_key: state for state in outcome.states}
        self.assertTrue(all(
            canonical_word(state.support, group=stabilizer) == state.support
            for state in outcome.states
        ))
        for edge in outcome.parent_edges:
            source = embedded_move(
                edge.source_corner, edge.source_atom_index, include_signed=False,
            )
            action = stabilizer[edge.start_stabilizer_action_ordinal]
            self.assertIn(edge.parent_visited_key, states)
            self.assertEqual(
                apply_word(action, edge.parent_visited_key),
                edge.concrete_parent_support,
            )
            self.assertEqual(apply_word(action, source.columns),
                             edge.applied_move_support)
            self.assertEqual(
                tuple(sorted(set(edge.concrete_parent_support).symmetric_difference(
                    edge.applied_move_support
                ))),
                edge.child_visited_key,
            )
            self.assertEqual(canonical_embedded_move(edge.applied_move_support),
                             edge.embedded_catalog_key)

        other_start = outcome.exact_queue_frontier[0].support
        other = bounded_move_descent(
            other_start, MoveCapVector(0, 26, 0), maximum_state_expansions=0,
            verify_clean_endpoints=False,
        ).to_data()
        self.assertEqual(other["start"]["name"], "fixed-support")
        self.assertEqual(other["scope"]["start_scope"],
                         "this_exact_fixed_start_support")

    def test_start_must_be_a_target_and_must_satisfy_root_caps(self) -> None:
        with self.assertRaises(U3MoveDescentError):
            bounded_move_descent(
                (0,), MoveCapVector(0, 1, 0), maximum_state_expansions=0,
            )

        start = set(block26_u3_fixture().indices)
        move = embedded_move(BASE_CORNER, 0, include_signed=False).columns
        dirty_target = tuple(sorted(start.symmetric_difference(move)))
        with self.assertRaisesRegex(U3MoveDescentError, "zero-goal cap"):
            bounded_move_descent(
                dirty_target,
                MoveCapVector(0, len(dirty_target), 0,
                              maximum_zero_goal_columns=0),
                maximum_state_expansions=0,
            )
        with self.assertRaisesRegex(U3MoveDescentError, "dirty-cell cap"):
            bounded_move_descent(
                dirty_target,
                MoveCapVector(0, len(dirty_target), 0, maximum_dirty_cells=0),
                maximum_state_expansions=0,
            )

    def test_zero_work_retains_the_root_as_the_exact_first_unvisited_state(self) -> None:
        start = block26_u3_fixture().indices
        outcome = bounded_move_descent(
            start, MoveCapVector(1, 26, 2), maximum_state_expansions=0,
            verify_clean_endpoints=False,
        )
        data = outcome.to_data()
        self.assertFalse(outcome.completed_declared_cap_from_root)
        self.assertEqual(len(outcome.exact_queue_frontier), 1)
        self.assertEqual(outcome.exact_queue_frontier[0].support, start)
        self.assertEqual(
            data["work_interval"]["first_unvisited_within_cap_state_id"],
            outcome.exact_queue_frontier[0].state_id,
        )


if __name__ == "__main__":
    unittest.main()
