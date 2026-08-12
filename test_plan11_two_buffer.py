from __future__ import annotations

from dataclasses import replace
import unittest

from u3_anchor import anchored_roots
from u3_j1m6 import FlexibleDomain, problem_from_root
from u3_j1m7_buffers import root_buffer_catalog
from u3_j1m8_factors import (
    buffer_pair_factor_from_domains,
    five_flexible_factor_from_domains,
)
from u3_j1m8_two_buffer import (
    ConcreteCompletionAddress,
    TwoBufferError,
    combine_core_bucket_joins,
    core_preimage_at,
    direct_bounded_convolution,
    goal_partitions,
    iter_bucket_cores,
    join_core_bucket,
    resume_core_bucket_join,
    sparse_bounded_convolution_count,
)
from u3_margin_core import CURVATURE
from u3_plan11_core import plan11_core_census


def _bits(cells) -> int:
    output = 0
    for cell in cells:
        output |= 1 << cell
    return output


class Plan11TwoBufferJoinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.problem = problem_from_root(anchored_roots()[0])
        cls.census = plan11_core_census(cls.problem)
        cls.bucket = next(
            bucket for bucket in cls.census.buckets
            if bucket.residual_weight == 12
        )

    def test_goal_partition_is_the_complete_twenty_one_units(self) -> None:
        partitions = goal_partitions(self.problem, self.bucket)
        self.assertEqual(len(partitions), 21)
        remainder = set(self.problem.unmatched_goals) - set(
            self.bucket.used_goals
        )
        self.assertEqual(
            tuple(pair for pair, _ in partitions),
            tuple(sorted(pair for pair, _ in partitions)),
        )
        for pair, flexible in partitions:
            self.assertEqual(len(pair), 2)
            self.assertEqual(len(flexible), 5)
            self.assertEqual(set(pair) | set(flexible), remainder)
            self.assertFalse(set(pair) & set(flexible))

    def test_root0_first_weight_twelve_bucket_exact_full_join(self) -> None:
        result = join_core_bucket(self.problem, self.bucket)
        self.assertTrue(result.completed)
        self.assertIsNone(result.frontier)
        self.assertEqual(result.pair_goal_compatible_count, 21)
        self.assertEqual(result.logical_pair_population, 5_839_204)
        self.assertEqual(result.size_compatible_pair_population, 5_178_243)
        self.assertEqual(result.buffer_left_checks, 10_758)
        self.assertEqual(result.buffer_candidate_checks, 0)
        self.assertEqual(result.demand_query_count, 0)
        self.assertEqual(result.pair_xor_low_band_count, 0)
        self.assertEqual(result.flexible_reachable_count, 0)
        self.assertEqual(result.decorated_completion_multiplicity, 0)
        self.assertEqual(result.root_local_support_word_count, 0)
        self.assertEqual(result.rooted_support_word_count, 0)
        self.assertEqual(result.retained_word_samples, ())
        self.assertEqual(result.retained_sample_count, 0)
        self.assertEqual(
            result.segment_sha256,
            "b08c44578268cb1f9d4c531607c79ad812f95a01fb45552e35c0e06fb28bb2cd",
        )

    def test_atomic_cap_frontier_resume_and_adjacent_combine(self) -> None:
        first = join_core_bucket(self.problem, self.bucket, max_units=1)
        self.assertFalse(first.completed)
        self.assertIsNotNone(first.frontier)
        self.assertEqual(first.end, 1)
        self.assertEqual(first.frontier.next_unit, 1)  # type: ignore[union-attr]
        second = resume_core_bucket_join(
            self.problem, self.bucket, first.frontier,  # type: ignore[arg-type]
            completed_segment=first,
        )
        combined = combine_core_bucket_joins(first, second)
        direct = join_core_bucket(self.problem, self.bucket)
        self.assertEqual(combined, direct)

        with self.assertRaises(TwoBufferError):
            combine_core_bucket_joins(second, first)
        with self.assertRaises(TwoBufferError):
            replace(first.frontier, next_unit=21)  # type: ignore[arg-type]
        foreign = replace(
            first.frontier, bucket_sha256="0" * 64  # type: ignore[arg-type]
        )
        with self.assertRaises(TwoBufferError):
            resume_core_bucket_join(
                self.problem, self.bucket, foreign, completed_segment=first,
            )
        shifted = replace(
            first.frontier, next_unit=2  # type: ignore[arg-type]
        )
        with self.assertRaises(TwoBufferError):
            resume_core_bucket_join(
                self.problem, self.bucket, shifted, completed_segment=first,
            )
        redigested = replace(
            first.frontier, segment_sha256="0" * 64  # type: ignore[arg-type]
        )
        with self.assertRaises(TwoBufferError):
            resume_core_bucket_join(
                self.problem, self.bucket, redigested,
                completed_segment=first,
            )

    def test_core_bucket_cursor_reconstructs_first_preimage(self) -> None:
        core = core_preimage_at(
            self.problem, self.bucket, 0, max_transitions=1_000_000,
        )
        self.assertEqual(core.ordinal, self.bucket.first_ordinal)
        self.assertEqual(core.columns, self.bucket.first_columns)
        self.assertEqual(
            tuple(iter_bucket_cores(
                self.problem, self.bucket, max_transitions=1_000_000,
            )),
            (core,),
        )
        with self.assertRaises(TwoBufferError):
            tuple(iter_bucket_cores(
                self.problem, self.bucket, max_transitions=0,
            ))

    def _synthetic_positive_factors(self):
        pair_goals, flexible_goals = goal_partitions(
            self.problem, self.bucket
        )[0]
        catalog = root_buffer_catalog(0)
        by_goal = {domain.goal: domain for domain in catalog.domains}
        left_source = next(buffer for buffer in by_goal[pair_goals[0]].buffers
                           if buffer.profile == "222")
        right_source = next(buffer for buffer in by_goal[pair_goals[1]].buffers
                            if buffer.profile == "222")

        rho = list(cell for cell in range(729)
                   if (self.bucket.rho_mask >> cell) & 1)
        self.assertEqual(len(rho), 12)
        forbidden = (set(rho) | set(catalog.boundary_cells)
                     | set(self.problem.unmatched_goals))
        shared = next(cell for cell in range(729) if cell not in forbidden)
        left_cells = tuple(sorted(rho[:6] + [shared]))
        right_cells = tuple(sorted(rho[6:] + [shared]))

        def remask(buffer, cells):
            mask = _bits(cells)
            return replace(
                buffer,
                expansion_mask=(1 << buffer.goal) ^ mask,
                junk_mask=mask,
                junk_cells=cells,
                mask_size=7,
                preimage_columns=(buffer.column,),
                curvature=CURVATURE["222"],
                is_222=True,
            )

        pair = buffer_pair_factor_from_domains(
            (remask(left_source, left_cells),),
            (remask(right_source, right_cells),),
        )
        flex_by_goal = {domain.goal: domain
                        for domain in self.problem.flexible_domains}
        zero_domains = tuple(FlexibleDomain(
            goal, (flex_by_goal[goal].zero_option,)
        ) for goal in flexible_goals)
        flexible = five_flexible_factor_from_domains(
            zero_domains,
            root_ordinal=0,
            problem_sha256=self.problem.problem_sha256,
        )
        return pair, flexible

    def test_sparse_and_direct_synthetic_positive_convolution_agree(self) -> None:
        pair, flexible = self._synthetic_positive_factors()
        sparse = sparse_bounded_convolution_count(
            self.problem,
            self.bucket,
            pair,
            flexible,
            max_left_checks=1,
            max_right_checks=1,
        )
        direct = direct_bounded_convolution(
            self.problem,
            self.bucket,
            pair,
            flexible,
            max_pair_checks=1,
            max_flexible_choices=1,
        )
        self.assertEqual(sparse.logical_pair_population, 1)
        self.assertEqual(sparse.pair_xor_low_band_count, 1)
        self.assertEqual(sparse.flexible_reachable_count, 1)
        self.assertEqual(sparse.rooted_support_word_count, 1)
        self.assertEqual(direct, (1, 1))

        with self.assertRaises(TwoBufferError):
            sparse_bounded_convolution_count(
                self.problem, self.bucket, pair, flexible,
                max_left_checks=0, max_right_checks=1,
            )
        with self.assertRaises(TwoBufferError):
            direct_bounded_convolution(
                self.problem, self.bucket, pair, flexible,
                max_pair_checks=0, max_flexible_choices=1,
            )

    def test_foreign_provenance_and_count_mutations_are_rejected(self) -> None:
        other_problem = problem_from_root(anchored_roots()[300])
        with self.assertRaises(TwoBufferError):
            join_core_bucket(other_problem, self.bucket, max_units=0)
        result = join_core_bucket(self.problem, self.bucket, max_units=1)
        with self.assertRaises(TwoBufferError):
            replace(result, root_local_support_word_count=1)
        with self.assertRaises(TwoBufferError):
            replace(result, pair_xor_low_band_count=1)
        with self.assertRaises(TwoBufferError):
            ConcreteCompletionAddress(
                self.bucket.first_ordinal,
                (1, 1),
                0,
                0,
                (2, 0, 0, 0),
                0,
                tuple(self.problem.unmatched_goals[:5]),
                0,
                0,
            )


if __name__ == "__main__":
    unittest.main()
