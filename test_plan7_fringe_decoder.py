from __future__ import annotations

from itertools import combinations
import unittest
from unittest.mock import patch

import u3_completion
from gadget_universe import build_universe
from plan6_fixtures import u2_leader_indices
from u3_branch import QGoalZeroCompiler, tight_q_goal_zero_branch
from u3_compiler import raw_dictionary
from u3_completion import (
    CellCapState,
    DecoderShard,
    HashDecoderCursor,
    TypedActiveDomain,
    TypedFringeProblem,
    U3CompletionError,
    completion_backend_owner,
    concatenate_decoder_intervals,
    decode_branch_fringe,
    decode_residual,
    decode_typed_fringe,
    verify_typed_fringe_hit,
)


def _brute(problem: TypedFringeProblem) -> tuple[tuple[int, ...], ...]:
    pool = tuple(sorted(
        index for domain in problem.domains for index in domain.candidate_indices
    ))
    output = []
    for hit in combinations(pool, problem.target_weight):
        try:
            output.append(verify_typed_fringe_hit(problem, hit))
        except U3CompletionError:
            pass
    return tuple(output)


class Plan7FringeDecoderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        _, cls.masks, cls.goal, cls.naive = raw_dictionary()
        cls.by_bucket = {
            bucket: tuple(
                index for index, mask in enumerate(cls.masks)
                if (mask & cls.goal).bit_count() == bucket
            )[:8]
            for bucket in range(3)
        }
        caps = tuple(1 if (cls.goal >> cell) & 1 else 2 for cell in range(729))
        cls.empty_caps = CellCapState((0,) * 729, caps)

    def _domain(self, bucket: int) -> TypedActiveDomain:
        indices = self.by_bucket[bucket]
        masks = tuple(self.masks[index] for index in indices)
        return TypedActiveDomain(bucket, indices, masks, masks)

    def _problem(
        self, quotas: tuple[int, int, int], residual: int
    ) -> TypedFringeProblem:
        domains = tuple(self._domain(bucket) for bucket, quota in enumerate(quotas)
                        if quota)
        return TypedFringeProblem(
            domains, quotas, residual, self.goal, (), self.empty_caps,
        )

    def test_bounded_u3_zero_one_two_agree_with_brute_force(self) -> None:
        cases = [
            self._problem((0, 0, 0), 0),
            self._problem((0, 0, 0), 1),
        ]
        for bucket in range(3):
            one = self.by_bucket[bucket][2]
            quota = tuple(int(position == bucket) for position in range(3))
            cases.append(self._problem(quota, self.masks[one]))
            same_left, same_right = self.by_bucket[bucket][1:3]
            quota = tuple(2 * int(position == bucket) for position in range(3))
            cases.append(self._problem(
                quota, self.masks[same_left] ^ self.masks[same_right]
            ))
        for left_bucket, right_bucket in ((0, 1), (0, 2), (1, 2)):
            left = self.by_bucket[left_bucket][3]
            right = self.by_bucket[right_bucket][4]
            quota = tuple(int(position in (left_bucket, right_bucket))
                          for position in range(3))
            cases.append(self._problem(
                quota, self.masks[left] ^ self.masks[right]
            ))
        for problem in cases:
            with self.subTest(quotas=problem.remaining_quotas,
                              residual=problem.residual):
                decoded = decode_typed_fringe(problem, 1_000_000)
                self.assertTrue(decoded.completed_full_pool)
                self.assertEqual(decoded.hits, _brute(problem))
                self.assertEqual(decoded.independently_replayed_hits,
                                 len(decoded.hits))

    def test_cell_cap_is_part_of_independent_replay(self) -> None:
        candidate = next(index for index in self.by_bucket[1]
                         if self.masks[index] & ~self.goal)
        mask = self.masks[candidate]
        junk = mask & ~self.goal
        cell = (junk & -junk).bit_length() - 1
        multiplicities = [0] * 729
        multiplicities[cell] = 2
        caps = tuple(1 if (self.goal >> position) & 1 else 2
                     for position in range(729))
        domain = TypedActiveDomain(1, (candidate,), (mask,), (mask,))
        problem = TypedFringeProblem(
            (domain,), (0, 1, 0), mask, self.goal, (),
            CellCapState(tuple(multiplicities), caps),
        )
        decoded = decode_typed_fringe(problem, 100)
        self.assertTrue(decoded.completed)
        self.assertEqual(decoded.hits, ())
        self.assertEqual(dict(decoded.rejection_counts)
                         ["typed_quota_domain_xor_or_cap_replay"], 1)
        with self.assertRaises(U3CompletionError):
            verify_typed_fringe_hit(problem, (candidate,))

    def test_pairwise_cell_cap_rejects_two_individually_legal_columns(self) -> None:
        domain = TypedActiveDomain(0, (1, 2), (1, 1), (1, 1))
        problem = TypedFringeProblem(
            (domain,), (2, 0, 0), 0, 0, (), CellCapState((0,), (1,)),
        )
        decoded = decode_typed_fringe(problem, 100)
        self.assertTrue(decoded.completed_full_pool)
        self.assertEqual(decoded.hits, ())
        self.assertEqual(
            dict(decoded.rejection_counts)
            ["typed_quota_domain_xor_or_cap_replay"],
            1,
        )
        with self.assertRaises(U3CompletionError):
            verify_typed_fringe_hit(problem, (1, 2))

    def test_resume_and_atomic_shards_equal_unsplit_without_duplicates(self) -> None:
        left, right = self.by_bucket[0][1:3]
        problem = self._problem((2, 0, 0), self.masks[left] ^ self.masks[right])
        unsplit = decode_typed_fringe(problem, 1_000_000)
        self.assertTrue(unsplit.completed_full_pool)

        cursor = None
        resumed_hits: list[tuple[int, ...]] = []
        while True:
            part = decode_typed_fringe(problem, 2, cursor=cursor)
            resumed_hits.extend(part.hits)
            if part.completed:
                break
            self.assertIsNotNone(part.end_cursor)
            encoded = part.end_cursor.to_data()
            cursor = HashDecoderCursor.from_data(encoded)
        self.assertEqual(tuple(resumed_hits), unsplit.hits)
        self.assertEqual(len(resumed_hits), len(set(resumed_hits)))

        midpoint = len(self.by_bucket[0]) // 2
        shards = []
        for prefix in range(2):
            for start, stop in ((0, midpoint),
                                (midpoint, len(self.by_bucket[0]))):
                outcome = decode_typed_fringe(
                    problem, 1_000_000,
                    shard=DecoderShard(1, prefix, start, stop),
                )
                self.assertTrue(outcome.completed)
                shards.append(outcome)
        self.assertEqual(
            concatenate_decoder_intervals(shards, require_full=True),
            tuple(sorted(unsplit.hits)),
        )

    def test_resumed_suffix_is_not_promoted_to_a_complete_shard(self) -> None:
        domain = TypedActiveDomain(0, (0, 1, 2, 3), (1, 1, 1, 1))
        problem = TypedFringeProblem(
            (domain,), (2, 0, 0), 0, 0,
        )
        unsplit = decode_typed_fringe(problem, 100)
        self.assertTrue(unsplit.completed_full_pool)
        self.assertEqual(unsplit.hits, (
            (0, 1), (0, 2), (1, 2), (0, 3), (1, 3), (2, 3),
        ))

        prefix = decode_typed_fringe(problem, 5)
        self.assertFalse(prefix.completed)
        self.assertIsNotNone(prefix.end_cursor)
        assert prefix.end_cursor is not None
        self.assertEqual(prefix.end_cursor.phase, "probe")
        self.assertEqual(prefix.end_cursor.probe_ordinal, 0)
        self.assertEqual(prefix.end_cursor.collision_offset, 1)
        resumed = decode_typed_fringe(
            problem, 100,
            cursor=HashDecoderCursor.from_data(prefix.end_cursor.to_data()),
        )
        self.assertTrue(resumed.completed)
        self.assertFalse(resumed.starts_at_shard)
        self.assertFalse(resumed.completed_atomic_shard)
        self.assertFalse(resumed.completed_full_pool)
        self.assertEqual(prefix.hits + resumed.hits, unsplit.hits)
        with self.assertRaises(U3CompletionError):
            concatenate_decoder_intervals((resumed,), require_full=True)

    def test_build_collision_offset_is_the_exact_first_unvisited_entry(self) -> None:
        domain = TypedActiveDomain(0, (10, 20, 30, 40), (7, 7, 7, 7))
        problem = TypedFringeProblem((domain,), (2, 0, 0), 0, 0)
        prefix = decode_typed_fringe(problem, 2)
        self.assertFalse(prefix.completed)
        self.assertIsNotNone(prefix.end_cursor)
        assert prefix.end_cursor is not None
        self.assertEqual(prefix.end_cursor.phase, "build")
        self.assertEqual(prefix.end_cursor.completed_table_key_prefix, 0)
        self.assertEqual(prefix.end_cursor.table_collision_offset, 2)
        self.assertEqual(
            prefix.end_cursor.first_unvisited_location,
            {
                "phase": "build",
                "completed_table_key_prefix": 0,
                "first_unvisited_table_key": "1,0,0:0x7",
                "collision_list_offset": 2,
            },
        )
        repeated = decode_typed_fringe(problem, 2)
        self.assertEqual(
            (repeated.candidate_sha256, repeated.problem_sha256,
             repeated.split_sha256, repeated.table_sha256,
             repeated.shard_sha256, repeated.end_cursor),
            (prefix.candidate_sha256, prefix.problem_sha256,
             prefix.split_sha256, prefix.table_sha256,
             prefix.shard_sha256, prefix.end_cursor),
        )
        encoded = prefix.end_cursor.to_data()
        encoded["table_collision_offset"] = 3
        with self.assertRaises(U3CompletionError):
            HashDecoderCursor.from_data(encoded)

        changed = TypedFringeProblem(
            (TypedActiveDomain(0, (10, 20, 30, 40), (7, 7, 7, 6)),),
            (2, 0, 0), 0, 0,
        )
        with self.assertRaises(U3CompletionError):
            decode_typed_fringe(changed, 100, cursor=prefix.end_cursor)
        resumed = decode_typed_fringe(problem, 100, cursor=prefix.end_cursor)
        unsplit = decode_typed_fringe(problem, 100)
        self.assertEqual(prefix.hits + resumed.hits, unsplit.hits)

    def test_two_column_path_does_not_route_through_combination_enumeration(self) -> None:
        size = 2_000
        indices = tuple(range(size))
        masks = tuple(range(1, size + 1))
        with patch("u3_completion.combinations",
                   side_effect=AssertionError("quadratic enumeration used")):
            decoded = decode_residual(
                indices, masks, 1 << 32, 2, 10_000,
            )
        self.assertTrue(decoded.completed_full_pool)
        self.assertEqual(decoded.mathematical_subset_count,
                         size * (size - 1) // 2)
        self.assertEqual(decoded.work_visited, 2 * size)
        self.assertEqual(decoded.hits, ())

        collision_size = 100
        collision_domain = TypedActiveDomain(
            0,
            tuple(range(collision_size)),
            (1,) * collision_size,
        )
        collision_problem = TypedFringeProblem(
            (collision_domain,), (2, 0, 0), 0, 0,
        )
        with patch(
            "u3_completion._typed_replay_lookup",
            wraps=u3_completion._typed_replay_lookup,
        ) as lookup_builder:
            collisions = decode_typed_fringe(
                collision_problem, 20_000,
            )
        self.assertEqual(lookup_builder.call_count, 1)
        self.assertEqual(len(collisions.hits),
                         collision_size * (collision_size - 1) // 2)
        self.assertEqual(collisions.independently_replayed_hits,
                         len(collisions.hits))

    def test_concatenation_rejects_gap_overlap_and_duplicate_shards(self) -> None:
        left, right = self.by_bucket[0][1:3]
        problem = self._problem((2, 0, 0), self.masks[left] ^ self.masks[right])
        stop = len(self.by_bucket[0])
        gap = (
            decode_typed_fringe(
                problem, 1_000, shard=DecoderShard(0, 0, 0, 2)
            ),
            decode_typed_fringe(
                problem, 1_000, shard=DecoderShard(0, 0, 3, stop)
            ),
        )
        overlap = (
            decode_typed_fringe(
                problem, 1_000, shard=DecoderShard(0, 0, 0, 5)
            ),
            decode_typed_fringe(
                problem, 1_000, shard=DecoderShard(0, 0, 4, stop)
            ),
        )
        whole = decode_typed_fringe(problem, 1_000)
        for outcomes in (gap, overlap, (whole, whole)):
            with self.subTest(outcomes=tuple(item.shard for item in outcomes)):
                with self.assertRaises(U3CompletionError):
                    concatenate_decoder_intervals(outcomes, require_full=True)

        empty_problem = TypedFringeProblem((), (2, 0, 0), 0, 0)
        empty = decode_typed_fringe(empty_problem, 1)
        self.assertEqual(empty.full_probe_count, 0)
        with self.assertRaises(U3CompletionError):
            concatenate_decoder_intervals((empty, empty), require_full=True)

    def test_legacy_decoder_aliases_remain_coarse_and_unambiguous(self) -> None:
        decoded = decode_residual(
            (10, 20, 30), (1, 2, 3), 3, 2, 100,
            start_ordinal=1,
        )
        self.assertTrue(decoded.completed)
        self.assertTrue(decoded.completed_atomic_shard)
        self.assertFalse(decoded.completed_full_pool)
        self.assertEqual(decoded.pool_sha256, decoded.candidate_sha256)
        self.assertEqual(decoded.total_subsets, 3)
        self.assertEqual((decoded.interval_start, decoded.interval_stop), (1, 3))
        self.assertEqual(decoded.hits, ((10, 20),))
        with self.assertRaises(U3CompletionError):
            decode_residual(
                (10, 20, 30), (1, 2, 3), 3, 2, 100,
                start_ordinal=1, shard=DecoderShard(0, 0, 1, 3),
            )

    def test_u2_42_column_control_has_its_unique_six_column_completion(self) -> None:
        _, masks, goal, *_ = build_universe(2, cap=2)
        seed = 666
        leader = next(row for row in u2_leader_indices() if seed in row)
        ports = masks[seed] & ~goal
        seed_goals = masks[seed] & goal
        touching = tuple(
            index for index, mask in enumerate(masks)
            if (mask & goal).bit_count() == 1
            and not (mask & seed_goals)
            and mask & ports
        )
        self.assertEqual(len(touching), 42)
        multiplicities = tuple((masks[seed] >> cell) & 1 for cell in range(64))
        caps = tuple(1 if (goal >> cell) & 1 else 2 for cell in range(64))
        decoded = decode_residual(
            touching, tuple(masks[index] for index in touching),
            goal ^ masks[seed], 6, 1_000_000,
            candidate_cell_masks=tuple(masks[index] for index in touching),
            cap_state=CellCapState(multiplicities, caps),
        )
        self.assertTrue(decoded.completed_full_pool)
        self.assertEqual(decoded.decoder_kind, "flat_mitm")
        self.assertEqual(decoded.hits,
                         (tuple(index for index in leader if index != seed),))
        self.assertEqual(decoded.independently_replayed_hits, 1)

    def test_live_search_ownership_and_terminal_handoff(self) -> None:
        naive = tuple(sorted(self.naive))
        compiler = QGoalZeroCompiler(
            tight_q_goal_zero_branch(
                weight=27, z=0, mode="clean-complete"
            ),
            naive,
        )
        above = compiler.replay(naive[:24])
        self.assertTrue(completion_backend_owner(above).dfs_may_branch)
        for depth in (25, 26, 27):
            state = compiler.replay(naive[:depth])
            decision = completion_backend_owner(state)
            self.assertEqual(decision.owner, "typed_hash_fringe_decoder")
            self.assertFalse(decision.dfs_may_branch)
            handed_off = decode_branch_fringe(compiler, state, 100)
            self.assertTrue(handed_off.decoder.completed_full_pool)
            self.assertEqual(handed_off.terminal_hits, (naive,))


if __name__ == "__main__":
    unittest.main()
