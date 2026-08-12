"""Focused exact controls for the Plan-10 one-buffer support solver."""

from __future__ import annotations

import unittest
from dataclasses import replace

from u3_j1m6 import solve_flexible
from u3_j1m7 import (
    J1M7BufferJoin,
    J1M7Error,
    J1M7NearCoreResult,
    J1M7SupportWitness,
    combine_results,
    direct_logical_pair_count,
    make_shard,
    overlap_gate,
    problem_from_root,
    projected_logical_pair_count,
    replay_support_witness,
    required_buffer_overlap,
    resume_shard,
    solve_near_core,
    solve_shard,
    verify_frontier,
    verify_result,
)


def _mask(size: int, overlap: int, *, residual_size: int) -> tuple[int, int]:
    residual = sum(1 << cell for cell in range(residual_size))
    buffer = sum(1 << cell for cell in range(overlap))
    buffer |= sum(1 << cell
                  for cell in range(residual_size,
                                    residual_size + size - overlap))
    return residual, buffer


class Plan10J1M7Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.problem0 = problem_from_root(0)
        cls.full0 = solve_shard(cls.problem0, make_shard(cls.problem0))

    def test_exact_overlap_table_and_parity_bands(self) -> None:
        table = {
            (8, 3): 3,
            (8, 7): 5,
            (10, 7): 6,
            (12, 7): 7,
        }
        for (residual_size, buffer_size), floor in table.items():
            self.assertEqual(
                required_buffer_overlap(residual_size, buffer_size), floor
            )
            for overlap in range(min(residual_size, buffer_size) + 1):
                residual, buffer = _mask(
                    buffer_size, overlap, residual_size=residual_size
                )
                self.assertEqual(
                    overlap_gate(residual, buffer), overlap >= floor,
                    (residual_size, buffer_size, overlap),
                )
                if overlap >= floor:
                    self.assertIn((residual ^ buffer).bit_count(), (1, 3, 5))
        for residual_size in (10, 12):
            self.assertIsNone(required_buffer_overlap(residual_size, 3))
            residual, buffer = _mask(3, 3, residual_size=residual_size)
            self.assertFalse(overlap_gate(residual, buffer))

    def test_projected_and_literal_logical_pair_oracles_agree(self) -> None:
        literal = direct_logical_pair_count(self.problem0)
        projected = projected_logical_pair_count(self.problem0)
        self.assertEqual(literal, 479_289_509_632)
        self.assertEqual(projected, literal)

    def test_root_zero_exact_join_ledger_and_direct_index_control(self) -> None:
        result = self.full0
        self.assertTrue(result.completed)
        self.assertEqual(result.root_ordinal, 0)
        self.assertEqual(result.total_core_count, 131_628_224)
        self.assertEqual(result.processed_core_count, result.total_core_count)
        self.assertEqual(result.near_core_count, 48)
        self.assertEqual(result.visited_leaf_count, 48)
        self.assertEqual(result.permanent_pruned_core_count, 131_628_176)
        self.assertEqual(result.visited_residual_weight_histogram, ((12, 48),))
        self.assertEqual(result.logical_buffer_test_count, 173_056)
        self.assertEqual(result.overlap_pair_count, 0)
        self.assertEqual(result.flexible_capacity_survivor_count, 0)
        self.assertEqual(
            result.flexible_matching_failure_count
            + result.flexible_capacity_survivor_count,
            result.overlap_pair_count,
        )
        self.assertEqual(
            result.flexible_capacity_survivor_count,
            result.support_pair_count,
        )
        self.assertEqual(result.support_pair_count, 0)
        self.assertEqual(result.support_word_count, 0)
        self.assertIsNone(result.first_support)
        self.assertTrue(verify_result(self.problem0, result))

        for core in result.near_cores:
            indexed = solve_near_core(
                self.problem0, core, join_method="indexed"
            )
            direct = solve_near_core(
                self.problem0, core, join_method="direct"
            )
            self.assertEqual(indexed.scientific_tuple(), direct.scientific_tuple())
            self.assertEqual(indexed.candidate_buffer_check_count, 0)
            self.assertEqual(
                direct.candidate_buffer_check_count,
                direct.logical_buffer_test_count,
            )

    def test_root_300_capacity_control(self) -> None:
        problem = problem_from_root(300)
        result = solve_shard(problem, make_shard(problem))
        self.assertTrue(result.completed)
        self.assertEqual(result.root_ordinal, 300)
        self.assertEqual(result.total_core_count, 31_474_080)
        self.assertEqual(result.near_core_count, 0)
        self.assertEqual(result.logical_buffer_test_count, 0)
        self.assertEqual(result.overlap_pair_count, 0)
        self.assertEqual(result.support_word_count, 0)
        self.assertTrue(verify_result(problem, result))
        # Even an empty result is self-identifying and cannot be replayed as
        # another root merely because it contains no core or join witness.
        foreign = replace(result, root_ordinal=301)
        with self.assertRaises(J1M7Error):
            verify_result(problem, foreign)

    def test_atomic_cap_frontier_resume_and_combine(self) -> None:
        first = self.full0.near_cores[0]
        # Restrict to one known retained ordinal.  A zero logical-test budget
        # fires inside that core, which must remain wholly uncommitted.
        shard = make_shard(
            self.problem0, start=first.ordinal, stop=first.ordinal + 1
        )
        stopped = solve_shard(
            self.problem0, shard, max_logical_buffer_tests=0
        )
        self.assertEqual(stopped.end, first.ordinal)
        self.assertEqual(stopped.processed_core_count, 0)
        self.assertEqual(stopped.near_core_count, 0)
        self.assertEqual(stopped.logical_buffer_test_count, 0)
        self.assertEqual(stopped.stop_reason, "logical_buffer_test_cap")
        self.assertIsNotNone(stopped.frontier)
        self.assertEqual(stopped.frontier.root_ordinal, 0)
        self.assertTrue(verify_frontier(self.problem0, stopped.frontier))
        with self.assertRaises(J1M7Error):
            verify_frontier(
                self.problem0, replace(stopped.frontier, root_ordinal=1)
            )

        resumed = resume_shard(self.problem0, stopped.frontier)
        self.assertTrue(resumed.completed)
        self.assertEqual(resumed.near_core_count, 1)
        combined = combine_results(stopped, resumed)
        direct = solve_shard(self.problem0, shard)
        self.assertEqual(combined.segment_sha256, direct.segment_sha256)

        with self.assertRaises(J1M7Error):
            combine_results(resumed, stopped)

    def test_witness_and_problem_mutations_are_rejected(self) -> None:
        core = self.full0.near_cores[0]
        catalog = self.problem0.buffer_catalog
        buffer = next(buffer for buffer in catalog.compatible_buffers(core.goals)
                      if buffer.profile == "222")
        # Make a structurally typed but deliberately non-catalog buffer whose
        # seven cells lie in rho.  This lets the witness schema reach its
        # weight-five branch without pretending that a real support hit exists.
        fake_cells = tuple(cell for cell in range(729)
                           if core.rho_mask & (1 << cell))[:7]
        fake_mask = sum(1 << cell for cell in fake_cells)
        fake_buffer = replace(
            buffer,
            junk_mask=fake_mask,
            junk_cells=fake_cells,
            expansion_mask=(1 << buffer.goal) ^ fake_mask,
        )
        sigma = core.rho_mask ^ fake_mask
        domains = tuple(
            domain for domain in self.problem0.core_problem.flexible_domains
            if domain.goal not in set(core.goals) | {buffer.goal}
        )
        choices = tuple((domain.goal, domain.zero_option.column)
                        for domain in domains)
        witness = J1M7SupportWitness(
            self.problem0.problem_sha256, core, fake_buffer, sigma, choices
        )
        with self.assertRaises(J1M7Error):
            replace(witness, buffered_residual_mask=sigma ^ 1)
        with self.assertRaises(J1M7Error):
            replay_support_witness(self.problem0, witness)

        with self.assertRaises(J1M7Error):
            replace(
                self.problem0,
                buffer_catalog=problem_from_root(1).buffer_catalog,
            )

    def test_capacity_counts_pinned_matching_not_aligned_pairs(self) -> None:
        core = self.full0.near_cores[0]
        buffer = next(
            buffer for buffer in
            self.problem0.buffer_catalog.compatible_buffers(core.goals)
            if buffer.profile == "222"
        )
        cells = tuple(cell for cell in range(729)
                      if core.rho_mask & (1 << cell))[:7]
        mask = sum(1 << cell for cell in cells)
        fake_buffer = replace(
            buffer,
            junk_mask=mask,
            junk_cells=cells,
            expansion_mask=(1 << buffer.goal) ^ mask,
        )
        sigma = core.rho_mask ^ mask
        domains = tuple(
            domain for domain in self.problem0.core_problem.flexible_domains
            if domain.goal not in set(core.goals) | {buffer.goal}
        )
        flexible = solve_flexible(domains, sigma)
        self.assertIsNone(flexible.matching_witness)
        self.assertEqual(flexible.solution_count, 0)
        join = J1M7BufferJoin(
            core, fake_buffer, 7, 7, sigma, flexible, None
        )
        result = J1M7NearCoreResult(
            core=core,
            join_method="indexed",
            logical_buffer_test_count=1,
            candidate_buffer_check_count=1,
            overlap_pair_count=1,
            flexible_capacity_survivor_count=0,
            flexible_matching_failure_count=1,
            support_pair_count=0,
            support_word_count=0,
            support_replay_count=0,
            joins=(join,),
            first_support=None,
            flexible_transitions=0,
            peak_states=1,
        )
        self.assertEqual(len(result.joins), result.overlap_pair_count)
        self.assertEqual(result.flexible_capacity_survivor_count, 0)
        self.assertEqual(result.flexible_matching_failure_count, 1)
        with self.assertRaises(J1M7Error):
            replace(result, flexible_capacity_survivor_count=1)
        with self.assertRaises(J1M7Error):
            replace(result, flexible_matching_failure_count=0)


if __name__ == "__main__":
    unittest.main()
