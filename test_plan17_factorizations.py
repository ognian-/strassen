#!/usr/bin/env python3
"""Focused exact, authority, cursor, and bounded-fiber tests for Plan 17."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import replace
import unittest

from plan14_records import add_sparse, negate_sparse
from u3_branch import stable_digest
from u3_plan17_replay import compile_replay_atlas
import u3_plan17_factorizations as subject
from u3_plan17_factorizations import (
    Plan17FactorizationError, apply_fiber_move,
    compile_compact_zero_moves, compile_moves,
    complete_third_arm, complete_transported_third_arm,
    coupled_relation_search, explore_seed_fibers, make_fiber_starts,
    peel_rooted_entry_edge, reverse_fiber_move, saturate_moves_under_root,
)


class Plan17FactorizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.atlas = compile_replay_atlas()
        cls.by_seed = defaultdict(list)
        for row in cls.atlas.factorizations:
            cls.by_seed[row.seed_term.term_key].append(row)
        cls.compact_zero = compile_compact_zero_moves(cls.atlas)
        cls.base_moves = compile_moves(
            cls.atlas.factorizations, cls.atlas.flips,
            (), cls.compact_zero,
        )
        cls.moves = saturate_moves_under_root(cls.base_moves)
        cls.starts = make_fiber_starts(cls.atlas, ())

    def test_exact_flips_and_compact_zero_relations_are_bioriented(self) -> None:
        self.assertEqual(len(self.compact_zero), 13)
        self.assertTrue(all(row.kind == "targeted_zero_relation"
                            and row.is_zero_relation
                            for row in self.compact_zero))
        kinds = Counter(row.kind for row in self.base_moves)
        self.assertEqual(kinds["targeted_zero_relation"], 26)
        self.assertEqual(kinds["factorization_flip"], 4)
        for move in self.base_moves:
            self.assertEqual(
                add_sparse(
                    *(row.entries for row in move.produced_terms),
                    *(negate_sparse(row.entries)
                      for row in move.required_terms),
                ),
                move.boundary_entries,
            )

    def test_third_arm_completion_is_typed_and_installed_as_moves(self) -> None:
        third = tuple(
            complete_transported_third_arm(rows, self.atlas.factorizations)
            for _, rows in sorted(self.by_seed.items())
        )
        third_moves = subject._third_arm_base_moves(third, self.by_seed)
        observed = {row.seed_term.column: row for row in third}
        self.assertEqual(set(observed), {19419, 23381, 53344})
        self.assertTrue(all(row.complete and len(row.arms) == 4
                            for row in third))
        self.assertEqual({column: len(row.novel_arms)
                          for column, row in observed.items()},
                         {19419: 2, 23381: 3, 53344: 2})
        self.assertTrue(all("full_target_symmetry" in row.shell_authority
                            and row.typed_bijection_count > 0
                            for row in third))
        endpoints = {
            (move.produced_terms[0].term_key,
             tuple(term.term_key for term in move.required_terms))
            for move in third_moves
        }
        for result in third:
            for arm in result.arms:
                self.assertIn((result.seed_term.term_key,
                               tuple(term.term_key for term in arm)),
                              endpoints)

        # A duplicate-column signing shell is legal, and the cursor binds
        # exact signed terms plus an inclusive combination index.
        seed = self.atlas.factorizations[0].seed_term
        candidates = tuple(row for row in self.atlas.fixture.term_witnesses
                           if row.profile == "222")
        capped = complete_third_arm(seed, candidates, maximum_checks=0)
        self.assertIsNotNone(capped.cursor)
        self.assertEqual(capped.cursor.checked_triples, 0)
        self.assertEqual(len(capped.cursor.next_triple_terms), 3)

    def test_novel_arms_are_reached_not_promoted_to_rooted_starts(self) -> None:
        third = tuple(
            complete_transported_third_arm(rows, self.atlas.factorizations)
            for _, rows in sorted(self.by_seed.items())
        )
        third_moves = subject._third_arm_base_moves(third, self.by_seed)
        base_moves = compile_moves(
            self.atlas.factorizations, self.atlas.flips,
            third_moves, self.compact_zero,
        )
        self.assertEqual(len(self.starts), 30)
        self.assertEqual(len({row.seed_id for row in self.starts}), 18)
        observed_keys = {
            tuple(term.term_key for term in row.refinement_terms)
            for row in self.atlas.factorizations
            for _ in (0,)
        }
        literal_starts = make_fiber_starts(
            self.atlas, (), saturate_root_symmetry=False,
            additional_arms={row.seed_term.term_key: row.arms
                             for row in third},
        )
        self.assertEqual(len(literal_starts), 5)
        self.assertTrue(all(tuple(term.term_key for term in row.terms)
                            in observed_keys for row in literal_starts))

        for result in third:
            start = next(state for state in literal_starts
                         if state.seed_term.term_key
                         == result.seed_term.term_key)
            observed_collapse = next(
                move for move in base_moves
                if move.kind == "factorization_collapse"
                and tuple(term.term_key for term in move.required_terms)
                == tuple(term.term_key for term in start.terms)
            )
            collapsed, reason = apply_fiber_move(start, observed_collapse)
            self.assertEqual(reason, "applied")
            for arm in result.novel_arms:
                expansion = next(
                    move for move in base_moves
                    if move.kind == "factorization_expansion"
                    and move.required_terms == (result.seed_term,)
                    and tuple(term.term_key for term in move.produced_terms)
                    == tuple(term.term_key for term in arm)
                )
                reached, reason = apply_fiber_move(collapsed, expansion)
                self.assertEqual(reason, "applied")
                self.assertEqual(tuple(term.term_key for term in reached.terms),
                                 tuple(term.term_key for term in arm))
                self.assertEqual(len(reached.history), 2)

    def test_cursors_are_inclusive_and_no_partial_pareto_layer_is_claimed(self) -> None:
        campaign = explore_seed_fibers(
            self.starts, self.moves, maximum_transition_replays=0,
        )
        self.assertFalse(campaign.complete)
        self.assertEqual(campaign.cursor.processed_transition_count, 0)
        self.assertEqual(campaign.pareto_stages, ())
        state = next(row for row in campaign.states
                     if row.state_id == campaign.cursor.next_state_id)
        self.assertEqual(campaign.cursor.next_application_key_sha256,
                         stable_digest(state.application_key))
        self.assertEqual(campaign.cursor.next_history, state.history)
        self.assertFalse(campaign.to_data()["component_cut_authority"])

        # Family quotas prevent a single family from consuming the only
        # child-state slot at a tiny cap.
        tiny = explore_seed_fibers(
            self.starts, self.moves,
            maximum_states=len(self.starts) + 1,
            maximum_transition_replays=10_000,
        )
        family_counts = Counter(row.orbit_family_id for row in tiny.states)
        start_counts = Counter(row.orbit_family_id for row in self.starts)
        increments = {
            family: family_counts[family] - start_counts[family]
            for family in start_counts
        }
        self.assertEqual(sum(increments.values()), 1)
        self.assertLessEqual(max(increments.values())
                             - min(increments.values()), 1)

    def test_open_reverse_requires_a_real_stored_edge(self) -> None:
        factorization = self.atlas.factorizations[0]
        open_move = subject.FiberMove(
            stable_digest({"open": factorization.factorization_id}),
            "open_forward", factorization.source_singletons,
            (factorization.seed_term,), factorization.boundary_entries,
            factorization.goal_pair, "forward_only_open",
            ("synthetic-open",),
        )
        with self.assertRaises(Plan17FactorizationError):
            reverse_fiber_move(open_move)
        with self.assertRaises(Plan17FactorizationError):
            reverse_fiber_move(
                open_move, stored_predecessor=self.starts[0],
                stored_result=self.starts[0],
            )
        operations = self.atlas.fixture.operation_by_id
        for entry in self.atlas.entries:
            peeled = peel_rooted_entry_edge(
                entry, operations[entry.application_production_id],
            )
            self.assertEqual(peeled["terms"], entry.source_terms)
            self.assertEqual(peeled["derivation_ids"],
                             entry.source_derivation_ids)
            wrong = next(operation for production_id, operation
                         in operations.items()
                         if production_id != entry.application_production_id)
            with self.assertRaises(Plan17FactorizationError):
                peel_rooted_entry_edge(entry, wrong)

    def test_root_saturation_rejects_a_fake_group(self) -> None:
        from u3_symmetry import symmetry_group

        with self.assertRaises(Plan17FactorizationError):
            saturate_moves_under_root(self.base_moves,
                                      group=symmetry_group()[:1])

    def test_occurrence_causality_rejects_unrelated_relation(self) -> None:
        state = self.starts[0]
        unrelated = next(
            move for move in self.moves
            if not ({row.term_key for row in move.required_terms}
                    & {row.term_key for row in state.terms})
        )
        result, reason = apply_fiber_move(state, unrelated)
        self.assertIsNone(result)
        self.assertEqual(reason, "required_exact_source_absent")

    def test_coupled_search_is_real_and_owner_assignments_are_injective(self) -> None:
        campaign = explore_seed_fibers(
            self.starts, self.moves, maximum_local_radius=1,
            maximum_transition_replays=150_000,
        )
        rows, cursor, checked = coupled_relation_search(
            campaign, self.moves, maximum_attempts=250,
        )
        self.assertEqual(checked, 250)
        self.assertIsNotNone(cursor)
        self.assertEqual(cursor.processed_attempt_count, checked)
        for row in rows:
            self.assertEqual(len(row.required_term_owners),
                             len({term for term, _
                                  in row.required_term_owners}))
            self.assertGreaterEqual(len({owner for _, owner
                                         in row.required_term_owners}), 2)
            self.assertTrue(row.mathematical_compatible)


if __name__ == "__main__":
    unittest.main()
