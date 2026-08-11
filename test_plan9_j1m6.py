from dataclasses import replace
import unittest

from u3_anchor import anchored_roots
from u3_anchor_completion import solve_parity
from u3_j1m6 import (
    FlexibleDomain,
    FlexibleOption,
    J1M6Problem,
    NonlinearPortDomain,
    NonlinearPortOption,
    combine_results,
    core_at,
    generic_core_reference,
    generic_problem_for_core,
    make_shard,
    permanent_residual_lower_bound,
    problem_from_root,
    replay_flexible_witness,
    resume_shard,
    singleton_parity_problem,
    solve_core,
    solve_flexible,
    solve_shard,
    transversal_count,
    verify_frontier,
)


def _domain(goal: int, rows: tuple[tuple[int, int], ...]) -> FlexibleDomain:
    return FlexibleDomain(
        goal,
        tuple(FlexibleOption(column, 0 if label < 0 else 1 << label)
              for column, label in rows),
    )


class Plan9SingletonFringeTests(unittest.TestCase):
    def test_matching_and_count_retain_cancelling_pair_preimages(self) -> None:
        domains = (
            _domain(0, ((10, -1), (11, 7), (12, 7))),
            _domain(1, ((20, -1), (21, 7))),
        )
        even = solve_flexible(domains, 0)
        self.assertEqual(even.matching_witness, (10, 20))
        self.assertEqual(even.solution_count, 3)
        self.assertEqual(even.first_witness, (10, 20))
        self.assertTrue(replay_flexible_witness(domains, 0, (11, 21)))

        odd = solve_flexible(domains, 1 << 7)
        self.assertEqual(odd.solution_count, 3)
        self.assertEqual(odd.first_witness, (10, 21))
        generic = solve_parity(singleton_parity_problem(
            domains, 1 << 7, name="concrete_duplicate_preimages"
        ))
        self.assertEqual(generic.solution_count, odd.solution_count)
        self.assertEqual(generic.first_witness, odd.first_witness)

    def test_matching_rejects_an_uncoverable_odd_label(self) -> None:
        domains = (
            _domain(0, ((10, -1), (11, 7))),
            _domain(1, ((20, -1), (21, 8))),
        )
        result = solve_flexible(domains, (1 << 7) | (1 << 9))
        self.assertEqual(result.solution_count, 0)
        self.assertIsNone(result.matching_witness)
        self.assertIsNone(result.first_witness)

    def test_specialized_and_generic_counts_agree_for_every_small_rhs(self) -> None:
        domains = (
            _domain(0, ((10, -1), (11, 1), (12, 2))),
            _domain(1, ((20, -1), (21, 1), (22, 3))),
            _domain(2, ((30, -1), (31, 2), (32, 3))),
        )
        for rhs_bits in range(8):
            rhs = sum(1 << (label + 1) for label in range(3)
                      if (rhs_bits >> label) & 1)
            specialized = solve_flexible(domains, rhs)
            generic = solve_parity(singleton_parity_problem(
                domains, rhs, name=f"small_rhs_{rhs_bits}"
            ))
            self.assertEqual(specialized.solution_count,
                             generic.solution_count)
            self.assertEqual(specialized.first_witness,
                             generic.first_witness)


class Plan9RealRootKernelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.problem = problem_from_root(anchored_roots()[300])

    def test_outcome_blind_integration_root_population(self) -> None:
        self.assertEqual(self.problem.root_ordinal, 300)
        self.assertEqual(tuple(len(domain.options)
                               for domain in self.problem.port_domains),
                         (21, 21, 17, 17, 33, 33))
        self.assertEqual(transversal_count(self.problem), 31_474_080)

    def test_core_unranking_and_generic_complete_mask_control(self) -> None:
        core = core_at(self.problem, 0)
        self.assertEqual(core.ordinal, 0)
        self.assertEqual(len(set(core.goals)), 6)
        self.assertEqual(core.rho_mask.bit_count(), 30)
        specialized = solve_core(self.problem, core)
        self.assertEqual(specialized.rejection, "residual_weight_above_seven")

        generic_problem = generic_problem_for_core(self.problem, core)
        fixed_widths = [len(domain.options[0].labels)
                        for domain in generic_problem.domains
                        if len(domain.options) == 1]
        self.assertTrue(any(width in (3, 7) for width in fixed_widths))
        generic = generic_core_reference(self.problem, core)
        self.assertTrue(generic.completed)
        self.assertEqual(generic.solution_count, 0)

    def test_permanent_bit_bound_is_admissible_on_each_core_prefix(self) -> None:
        core = core_at(self.problem, 12_345)
        partial = 0
        for layer, choice in enumerate(core.choices, start=1):
            partial ^= choice.off_port_mask
            remaining_union = 0
            for domain in self.problem.port_domains[layer:]:
                for option in domain.options:
                    remaining_union |= option.off_port_mask
            self.assertLessEqual(
                permanent_residual_lower_bound(partial, remaining_union),
                core.rho_mask.bit_count(),
            )
        self.assertEqual(
            permanent_residual_lower_bound(core.rho_mask, 0),
            core.rho_mask.bit_count(),
        )

    def test_exact_prefix_spectrum_agrees_with_pruned_support_kernel(self) -> None:
        shard = make_shard(self.problem, start=0, stop=1_000)
        exact = solve_shard(
            self.problem,
            shard,
            exact_residual_histogram=True,
            use_permanent_prune=False,
        )
        pruned = solve_shard(self.problem, shard)
        self.assertTrue(exact.completed and pruned.completed)
        self.assertEqual(exact.processed_core_count, 1_000)
        self.assertEqual(sum(dict(exact.residual_weight_histogram).values()), 1_000)
        self.assertGreaterEqual(exact.minimum_observed_residual_weight, 8)
        self.assertEqual(exact.support_word_count, pruned.support_word_count)
        self.assertEqual(exact.residual_gate_core_count,
                         pruned.residual_gate_core_count)
        self.assertIsNone(pruned.minimum_observed_residual_weight)

    def test_complete_root_is_an_exact_pruned_support_exclusion(self) -> None:
        result = solve_shard(self.problem, make_shard(self.problem))
        self.assertTrue(result.completed)
        self.assertEqual(result.processed_core_count, 31_474_080)
        self.assertEqual(result.permanent_pruned_core_count, 31_474_080)
        self.assertEqual(result.evaluated_core_count, 0)
        self.assertEqual(result.residual_gate_core_count, 0)
        self.assertEqual(result.support_word_count, 0)
        self.assertIsNone(result.minimum_observed_residual_weight)


class Plan9ShardReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.problem = problem_from_root(anchored_roots()[300])

    def test_partial_frontier_replays_and_adjacent_results_combine(self) -> None:
        shard = make_shard(self.problem, start=0, stop=1_000)
        prefix = solve_shard(
            self.problem,
            shard,
            max_cores=333,
            exact_residual_histogram=True,
            use_permanent_prune=False,
        )
        self.assertFalse(prefix.completed)
        self.assertEqual(prefix.stop_reason, "core_cap")
        self.assertIsNotNone(prefix.frontier)
        self.assertTrue(verify_frontier(self.problem, prefix.frontier))

        suffix = resume_shard(self.problem, prefix.frontier, verify=True)
        combined = combine_results(prefix, suffix)
        direct = solve_shard(
            self.problem,
            shard,
            exact_residual_histogram=True,
            use_permanent_prune=False,
        )
        self.assertTrue(combined.completed)
        self.assertEqual(combined.processed_core_count, 1_000)
        self.assertEqual(combined.residual_weight_histogram,
                         direct.residual_weight_histogram)
        self.assertEqual(combined.support_word_count, direct.support_word_count)
        self.assertEqual(combined.segment_sha256, direct.segment_sha256)

    def test_mutated_frontier_fails_completed_prefix_replay(self) -> None:
        result = solve_shard(
            self.problem,
            make_shard(self.problem, start=0, stop=100),
            max_cores=20,
            exact_residual_histogram=True,
            use_permanent_prune=False,
        )
        frontier = result.frontier
        self.assertIsNotNone(frontier)
        forged = replace(frontier, next_ordinal=frontier.next_ordinal + 1)
        with self.assertRaises(Exception):
            verify_frontier(self.problem, forged)

    def test_transition_and_time_caps_stop_at_first_unvisited_core(self) -> None:
        shard = make_shard(self.problem, start=0, stop=100)
        transition_stopped = solve_shard(
            self.problem, shard, max_transitions=0
        )
        self.assertEqual(transition_stopped.end, 0)
        self.assertEqual(transition_stopped.stop_reason, "transition_cap")
        self.assertTrue(verify_frontier(
            self.problem, transition_stopped.frontier
        ))

        progressed = solve_shard(
            self.problem, make_shard(self.problem), max_transitions=10
        )
        self.assertEqual(progressed.stop_reason, "transition_cap")
        self.assertGreater(progressed.end, 0)
        terminal = combine_results(
            progressed,
            resume_shard(self.problem, progressed.frontier, verify=True),
        )
        direct = solve_shard(self.problem, make_shard(self.problem))
        self.assertTrue(terminal.completed)
        self.assertEqual(terminal.segment_sha256, direct.segment_sha256)

        time_stopped = solve_shard(self.problem, shard, max_seconds=0)
        self.assertEqual(time_stopped.end, 0)
        self.assertEqual(time_stopped.stop_reason, "time_cap")
        resumed = resume_shard(
            self.problem, time_stopped.frontier,
            max_cores=10, verify=True,
        )
        combined = combine_results(time_stopped, resumed)
        self.assertEqual(combined.processed_core_count, 10)
        self.assertEqual(combined.shard.start, 0)
        self.assertEqual(combined.end, 10)

    def test_state_cap_stops_before_an_uncommitted_flexible_problem(self) -> None:
        ports = tuple(range(6))
        goals = tuple(range(100, 113))
        off_masks = (
            (1 << 200) | (1 << 201),
            (1 << 202) | (1 << 203),
            (1 << 202) | (1 << 203),
            (1 << 204) | (1 << 205),
            (1 << 204) | (1 << 205),
            (1 << 206) | (1 << 207),
        )
        port_domains = tuple(NonlinearPortDomain(port, (
            NonlinearPortOption(
                port, goals[port], 1_000 + port,
                (1 << port) | off_masks[port], off_masks[port], "122",
            ),
        )) for port in ports)
        flexible = tuple(FlexibleDomain(goal, (
            FlexibleOption(2_000 + 2 * index, 0),
            FlexibleOption(2_001 + 2 * index, 1 << (300 + index)),
        )) for index, goal in enumerate(goals))
        synthetic = J1M6Problem(
            0, "0" * 64, (10, 11, 12), sum(1 << port for port in ports),
            goals, port_domains, flexible,
        )
        shard = make_shard(synthetic)
        stopped = solve_shard(synthetic, shard, max_states=0)
        self.assertEqual(stopped.end, 0)
        self.assertEqual(stopped.stop_reason, "state_cap")
        completed = solve_shard(synthetic, shard, max_states=1)
        self.assertTrue(completed.completed)
        self.assertEqual(completed.residual_gate_core_count, 1)
        self.assertEqual(completed.support_word_count, 0)
        self.assertEqual(completed.peak_states, 1)

    def test_result_combiner_rejects_gap_and_overlap(self) -> None:
        left = solve_shard(
            self.problem, make_shard(self.problem, start=0, stop=10)
        )
        gap = solve_shard(
            self.problem, make_shard(self.problem, start=11, stop=20)
        )
        overlap = solve_shard(
            self.problem, make_shard(self.problem, start=9, stop=20)
        )
        with self.assertRaises(Exception):
            combine_results(left, gap)
        with self.assertRaises(Exception):
            combine_results(left, overlap)


if __name__ == "__main__":
    unittest.main()
