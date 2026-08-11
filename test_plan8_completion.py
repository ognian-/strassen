from dataclasses import replace
import unittest

from u3_anchor import anchored_roots
from u3_anchor_completion import (
    ParityDomain,
    ParityOption,
    ParityProblem,
    planted_problem,
    problem_from_root,
    recursive_reference,
    solve_parity,
    solver_control_report,
    widened_margin_problem,
)


class Plan8CompletionTests(unittest.TestCase):
    def test_duplicate_labels_retain_counting_multiplicity(self) -> None:
        problem = ParityProblem((ParityDomain(0, (
            ParityOption(10),
            ParityOption(11, (7,)),
            ParityOption(12, (7,)),
        )),), (7,), "duplicates")
        dynamic = solve_parity(problem)
        reference = recursive_reference(problem)
        self.assertEqual(dynamic.solution_count, 2)
        self.assertEqual(reference.solution_count, 2)
        self.assertEqual(dynamic.first_witness, (11,))

    def test_order_and_brute_force_reference_agree(self) -> None:
        problem = ParityProblem((
            ParityDomain(0, (ParityOption(0), ParityOption(1, (7,)))),
            ParityDomain(1, (ParityOption(2), ParityOption(3, (7,)))),
        ), (7,), "order")
        self.assertEqual(solve_parity(problem).solution_count, 2)
        self.assertEqual(solve_parity(problem, domain_order=(1, 0)).solution_count, 2)
        self.assertEqual(recursive_reference(problem).solution_count, 2)

    def test_frontier_resumes_at_a_layer_boundary(self) -> None:
        problem = planted_problem(anchored_roots()[0])
        stopped = solve_parity(problem, max_transitions=0)
        self.assertFalse(stopped.completed)
        self.assertIsNotNone(stopped.frontier)
        resumed = solve_parity(problem, frontier=stopped.frontier)
        self.assertTrue(resumed.completed)
        self.assertGreater(resumed.solution_count, 0)

    def test_forged_frontier_is_rejected_by_prefix_replay(self) -> None:
        problem = planted_problem(anchored_roots()[0])
        stopped = solve_parity(problem, max_transitions=0)
        self.assertIsNotNone(stopped.frontier)
        forged = replace(
            stopped.frontier,
            states=((0, 999, ()),),
        )
        with self.assertRaises(Exception):
            solve_parity(problem, frontier=forged)

    def test_multi_junk_options_and_widened_domains(self) -> None:
        problem = ParityProblem((ParityDomain(0, (
            ParityOption(0),
            ParityOption(1, (1, 2, 3, 4, 5, 6, 7)),
        )),), (1, 2, 3, 4, 5, 6, 7), "multi")
        self.assertEqual(solve_parity(problem).solution_count, 1)
        self.assertEqual(recursive_reference(problem).solution_count, 1)
        widened = widened_margin_problem(anchored_roots()[0])
        widths = {len(option.labels)
                  for domain in widened.domains for option in domain.options}
        self.assertTrue({0, 1, 3, 7} <= widths)
        self.assertTrue(all(len(domain.options) > 25 for domain in widened.domains))

    def test_real_root_is_zero_transition_exact_negative(self) -> None:
        root = anchored_roots()[0]
        result = solve_parity(problem_from_root(root))
        self.assertTrue(result.completed)
        self.assertEqual(result.solution_count, 0)
        self.assertEqual(result.transitions, 0)
        self.assertEqual(result.rejection, "uncovered_rhs_label")

    def test_control_report(self) -> None:
        report = solver_control_report()
        self.assertTrue(report["elimination_order_count_invariant"])
        self.assertTrue(report["frontier_resume_positive"])
        self.assertTrue(report["multi_junk_masks_supported"])


if __name__ == "__main__":
    unittest.main()
