from dataclasses import replace
import unittest

from u3_anchor import anchored_roots
from u3_j1m6 import (
    brute_force_residual_cores,
    combine_six_port_results,
    core_at,
    make_shard,
    problem_from_root,
    resume_six_port_traversal,
    solve_shard,
    transversal_count,
    traverse_six_port_cores,
    verify_six_port_frontier,
    verify_six_port_result,
)


PLAN10_NEAR_WEIGHTS = (8, 10, 12)


class Plan10SixPortRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        roots = anchored_roots()
        cls.root0 = problem_from_root(roots[0])
        cls.root300 = problem_from_root(roots[300])

    def test_threshold_seven_reproduces_plan9_coverage_kernel(self) -> None:
        for problem in (self.root0, self.root300):
            shard = make_shard(problem)
            legacy = solve_shard(problem, shard)
            residual = traverse_six_port_cores(
                problem, shard, residual_threshold=7,
            )
            self.assertTrue(legacy.completed and residual.completed)
            self.assertEqual(
                (
                    residual.processed_core_count,
                    residual.visited_leaf_count,
                    residual.permanent_pruned_core_count,
                    residual.emitted_core_count,
                    residual.transitions,
                ),
                (
                    legacy.processed_core_count,
                    legacy.evaluated_core_count,
                    legacy.permanent_pruned_core_count,
                    legacy.residual_gate_core_count,
                    legacy.transitions,
                ),
            )
            self.assertEqual(residual.emitted_cores, ())

    def test_root300_has_no_core_through_threshold_twelve(self) -> None:
        result = traverse_six_port_cores(
            self.root300,
            make_shard(self.root300),
            residual_threshold=12,
            accepted_weights=PLAN10_NEAR_WEIGHTS,
        )
        self.assertTrue(result.completed)
        self.assertEqual(result.processed_core_count, 31_474_080)
        self.assertEqual(result.permanent_pruned_core_count, 31_474_080)
        self.assertEqual(result.visited_leaf_count, 0)
        self.assertEqual(result.emitted_core_count, 0)
        self.assertEqual(result.emitted_cores, ())

    def test_first_ten_root_counts_reproduce_preplan_measurement(self) -> None:
        expected = (48, 48, 8, 90, 40, 90, 40, 8, 90, 40)
        for ordinal, expected_count in enumerate(expected):
            problem = problem_from_root(anchored_roots()[ordinal])
            result = traverse_six_port_cores(
                problem,
                make_shard(problem),
                residual_threshold=12,
                accepted_weights=PLAN10_NEAR_WEIGHTS,
            )
            self.assertTrue(result.completed)
            self.assertEqual(result.processed_core_count,
                             transversal_count(problem))
            self.assertEqual(result.emitted_core_count, expected_count)
            self.assertEqual(result.visited_leaf_count, expected_count)
            self.assertEqual(result.visited_residual_weight_histogram,
                             ((12, expected_count),))
            self.assertEqual(
                tuple(core.ordinal for core in result.emitted_cores),
                tuple(sorted(set(core.ordinal
                                 for core in result.emitted_cores))),
            )
            self.assertTrue(all(
                core.rho_mask.bit_count() == 12
                and core.core_sha256 == core_at(problem, core.ordinal).core_sha256
                for core in result.emitted_cores
            ))


class Plan10SixPortControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.problem = problem_from_root(anchored_roots()[0])
        cls.shard = make_shard(cls.problem, start=3_500, stop=3_600)

    def test_pruned_unpruned_and_ordinal_brute_routes_agree(self) -> None:
        pruned = traverse_six_port_cores(
            self.problem,
            self.shard,
            residual_threshold=12,
            accepted_weights=PLAN10_NEAR_WEIGHTS,
        )
        unpruned = traverse_six_port_cores(
            self.problem,
            self.shard,
            residual_threshold=12,
            accepted_weights=PLAN10_NEAR_WEIGHTS,
            use_permanent_prune=False,
        )
        brute = brute_force_residual_cores(
            self.problem,
            self.shard,
            residual_threshold=12,
            accepted_weights=PLAN10_NEAR_WEIGHTS,
        )
        expected = tuple(core.core_sha256 for core in brute)
        self.assertEqual(expected,
                         tuple(core.core_sha256
                               for core in pruned.emitted_cores))
        self.assertEqual(expected,
                         tuple(core.core_sha256
                               for core in unpruned.emitted_cores))
        self.assertEqual(tuple(core.ordinal for core in brute), (3_537,))
        self.assertEqual(pruned.processed_core_count, 100)
        self.assertEqual(
            pruned.visited_leaf_count + pruned.permanent_pruned_core_count,
            100,
        )
        self.assertEqual(unpruned.visited_leaf_count, 100)
        self.assertEqual(unpruned.permanent_pruned_core_count, 0)
        self.assertTrue(verify_six_port_result(self.problem, pruned))

    def test_emitted_cap_is_atomic_and_frontier_resumes_same_core(self) -> None:
        stopped = traverse_six_port_cores(
            self.problem,
            self.shard,
            residual_threshold=12,
            accepted_weights=PLAN10_NEAR_WEIGHTS,
            max_emitted=0,
        )
        self.assertFalse(stopped.completed)
        self.assertEqual(stopped.stop_reason, "emitted_cap")
        self.assertEqual(stopped.end, 3_537)
        self.assertEqual(stopped.emitted_core_count, 0)
        self.assertIsNotNone(stopped.frontier)
        self.assertTrue(verify_six_port_frontier(
            self.problem, stopped.frontier,
        ))

        suffix = resume_six_port_traversal(
            self.problem, stopped.frontier, verify=True,
        )
        combined = combine_six_port_results(stopped, suffix)
        direct = traverse_six_port_cores(
            self.problem,
            self.shard,
            residual_threshold=12,
            accepted_weights=PLAN10_NEAR_WEIGHTS,
        )
        self.assertTrue(combined.completed)
        self.assertEqual(tuple(core.ordinal for core in combined.emitted_cores),
                         (3_537,))
        self.assertEqual(combined.segment_sha256, direct.segment_sha256)

    def test_threshold_is_bound_into_replay_and_combination(self) -> None:
        stopped = traverse_six_port_cores(
            self.problem,
            self.shard,
            residual_threshold=12,
            accepted_weights=PLAN10_NEAR_WEIGHTS,
            max_emitted=0,
        )
        forged_frontier = replace(stopped.frontier, residual_threshold=13)
        with self.assertRaises(Exception):
            verify_six_port_frontier(self.problem, forged_frontier)

        left = traverse_six_port_cores(
            self.problem,
            make_shard(self.problem, start=3_500, stop=3_550),
            residual_threshold=12,
            accepted_weights=PLAN10_NEAR_WEIGHTS,
        )
        wrong_mode = traverse_six_port_cores(
            self.problem,
            make_shard(self.problem, start=3_550, stop=3_600),
            residual_threshold=13,
            accepted_weights=PLAN10_NEAR_WEIGHTS,
        )
        with self.assertRaises(Exception):
            combine_six_port_results(left, wrong_mode)

    def test_half_open_core_and_transition_caps_leave_exact_frontiers(self) -> None:
        prefix = traverse_six_port_cores(
            self.problem,
            self.shard,
            residual_threshold=12,
            accepted_weights=PLAN10_NEAR_WEIGHTS,
            max_cores=20,
        )
        self.assertEqual(prefix.end, 3_520)
        self.assertEqual(prefix.processed_core_count, 20)
        self.assertEqual(prefix.stop_reason, "core_cap")
        self.assertTrue(verify_six_port_frontier(
            self.problem, prefix.frontier,
        ))

        transition_stopped = traverse_six_port_cores(
            self.problem,
            self.shard,
            residual_threshold=12,
            accepted_weights=PLAN10_NEAR_WEIGHTS,
            max_transitions=0,
        )
        self.assertFalse(transition_stopped.completed)
        self.assertEqual(transition_stopped.stop_reason, "transition_cap")
        self.assertEqual(
            transition_stopped.processed_core_count,
            transition_stopped.end - self.shard.start,
        )
        self.assertTrue(verify_six_port_frontier(
            self.problem, transition_stopped.frontier,
        ))

        time_stopped = traverse_six_port_cores(
            self.problem,
            self.shard,
            residual_threshold=12,
            accepted_weights=PLAN10_NEAR_WEIGHTS,
            max_seconds=0,
        )
        self.assertEqual(time_stopped.end, self.shard.start)
        self.assertEqual(time_stopped.processed_core_count, 0)
        self.assertEqual(time_stopped.stop_reason, "time_cap")
        self.assertTrue(verify_six_port_frontier(
            self.problem, time_stopped.frontier,
        ))


if __name__ == "__main__":
    unittest.main()
