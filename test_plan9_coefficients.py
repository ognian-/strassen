from copy import deepcopy
from dataclasses import replace
from fractions import Fraction
from itertools import product
import unittest

from exact_linalg import Q
from plan9_records import Plan9CoefficientAttempt, Plan9RecordError
from u3_anchor import anchored_roots, spatial_class
from u3_compiler import compile_columns, local_state_table
from u3_core_coefficients import (
    NONLINEAR_PROFILES,
    CoreCoefficientError,
    absorption_check,
    affine_separator_gate,
    all_one_gate,
    bounded_rational_probe,
    build_attempt_record,
    compile_coefficient_problem,
    compile_word_coefficient_problem,
    finite_sign_gate,
    fixed_known_point,
    lift_known_core,
    normalized_term_chart,
    normalized_terms,
    solve_affine_system,
    verify_affine_solution,
    verify_coefficient_problem,
)
from u3_margin_core import widened_margin_domains
from u3_search import decomposition_from_indices
from u3_search_check import NONLINEAR_DIRTY_EXPORT_FIXTURE


class NormalizedLiteralChartTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        records = compile_columns()
        cls.columns = {
            profile: next(
                record.index for record in records
                if record.profile == profile
                and record.goal_bucket == 1
                and spatial_class(record) == "margin"
            )
            for profile in NONLINEAR_PROFILES
        }

    def test_profile_tori_have_exact_literal_ratio_dimensions(self) -> None:
        for profile, expected in (("122", 2), ("212", 2),
                                  ("221", 2), ("222", 3)):
            chart = normalized_term_chart(self.columns[profile])
            self.assertEqual(chart.ratio_count, expected)
            self.assertEqual(len(chart.occurrences), 8 if profile == "222" else 4)
            all_one = chart.term((1,) * expected)
            self.assertEqual(
                {value for _, value in all_one.iter_expanded_entries()}, {Fraction(1)}
            )
            doubled = dict(chart.occurrence_values((2,) * expected))
            self.assertEqual(doubled[chart.goal_cell], 1)
            self.assertEqual(max(doubled.values()), 8 if profile == "222" else 4)
            with self.assertRaises(CoreCoefficientError):
                chart.term((0,) * expected)

    def test_normalized_signs_are_complete_goal_positive_occurrence_states(self) -> None:
        for profile, column in self.columns.items():
            chart = normalized_term_chart(column)
            actual = set()
            for ratios in product((Fraction(1), Fraction(-1)),
                                  repeat=chart.ratio_count):
                mask = sum(
                    (value == -1) << occurrence.local_ordinal
                    for occurrence, (_, value) in zip(
                        chart.occurrences, chart.occurrence_values(ratios)
                    )
                )
                actual.add(mask)
            goal_ordinal = next(
                item.local_ordinal for item in chart.occurrences
                if item.cell == chart.goal_cell
            )
            expected = {
                state.occurrence_mask
                for state in local_state_table(profile).states
                if not ((state.occurrence_mask >> goal_ordinal) & 1)
            }
            self.assertEqual(actual, expected)
            self.assertEqual(len(actual), 1 << chart.ratio_count)


class ExactAffineTests(unittest.TestCase):
    def test_particular_complete_kernel_and_rhs_mutation(self) -> None:
        rows = ((1, 1, 0), (2, 2, 0), (0, 0, 1))
        rhs = (1, 2, 3)
        solution = solve_affine_system(rows, rhs)
        self.assertTrue(solution.consistent)
        self.assertEqual(solution.rank, 2)
        self.assertEqual(len(solution.kernel), 1)
        verify_affine_solution(rows, rhs, solution)
        with self.assertRaises(CoreCoefficientError):
            verify_affine_solution(rows, (1, 5, 3), solution)

    def test_inconsistent_system_retains_charged_left_separator(self) -> None:
        rows = ((1, 1), (2, 2))
        rhs = (1, 3)
        solution = solve_affine_system(rows, rhs)
        self.assertFalse(solution.consistent)
        self.assertIsNotNone(solution.separator)
        verify_affine_solution(rows, rhs, solution)
        separator = solution.separator
        assert separator is not None
        self.assertEqual(
            tuple(sum(separator[row] * rows[row][column] for row in range(2))
                  for column in range(2)),
            (0, 0),
        )
        self.assertNotEqual(sum(separator[row] * rhs[row] for row in range(2)), 0)


class StrictCoreCoefficientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.root = anchored_roots()[0]
        domains = widened_margin_domains()
        goals = cls.root.unmatched_goals
        cls.nonlinear = tuple(sorted(
            domains[goal].nonlinear_choices[0].column for goal in goals[:6]
        ))
        # Non-111 choices plant seven genuine singleton-localization hazards in
        # addition to their pinned goals; this is intentionally not a support hit.
        cls.flexible = tuple(sorted(
            next(choice.column for choice in domains[goal].flexible_choices
                 if choice.profile != "111")
            for goal in goals[6:]
        ))
        cls.problem = compile_coefficient_problem(
            cls.root.seed_indices,
            cls.nonlinear,
            cls.flexible,
            require_support=False,
        )

    def test_fixed_point_is_exact_anchor_plus_three_all_one_seeds(self) -> None:
        point = fixed_known_point(self.root.seed_indices)
        self.assertEqual(len(point.anchor_indices), 7)
        self.assertEqual(len(point.seed_indices), 3)
        self.assertEqual(len(point.terms), 10)
        for index in point.seed_indices:
            self.assertTrue(all(
                Fraction(value) in (0, 1)
                for factor in point.term_map[index].factors for value in factor
            ))

    def test_affine_projection_replays_rhs_kernel_and_f1_localizations(self) -> None:
        problem = verify_coefficient_problem(self.problem)
        self.assertEqual(
            compile_word_coefficient_problem(
                self.root.seed_indices, reversed(problem.word),
                require_support=False,
            ),
            problem,
        )
        self.assertEqual(problem.ratio_count,
                         12 + sum(compile_columns()[index].profile == "222"
                                  for index in self.nonlinear))
        self.assertEqual(len(problem.affine.flexible_multiplicities), 729)
        self.assertGreater(len(problem.affine.f1_cells), 7)
        vector = problem.affine.solution.particular
        if vector is None:
            vector = (Fraction(0),) * len(problem.affine.occurrence_order)
        _, localization_failures = problem.affine.evaluate(vector)
        # A zero localization row with zero affine RHS is an open-condition
        # failure; dropping f=1 would silently accept it.
        forced = tuple(
            cell for cell, row, rhs in zip(
                problem.affine.f1_cells,
                problem.affine.localization_rows,
                problem.affine.localization_rhs,
            ) if not any(row) and rhs == 0
        )
        self.assertTrue(forced)
        self.assertTrue(set(forced) <= set(localization_failures))

        separator = problem.affine.solution.separator
        self.assertIsNotNone(separator)
        assert separator is not None
        bad_solution = replace(
            problem.affine.solution,
            separator=(Fraction(0),) * len(separator),
        )
        with self.assertRaises(CoreCoefficientError):
            replace(problem.affine, solution=bad_solution)

    def test_affine_negative_is_exact_but_sign_and_grid_misses_stay_unknown(self) -> None:
        affine = affine_separator_gate(self.problem)
        self.assertEqual((affine.route, affine.outcome),
                         ("affine_separator", "negative"))

        all_one = all_one_gate(self.problem)
        self.assertEqual(all_one.outcome, "unknown")
        self.assertIsNone(all_one.lift)

        sign = finite_sign_gate(self.problem)
        self.assertEqual(sign.outcome, "unknown")
        self.assertEqual(sign.reason,
                         "sign_slice_empty_general_rational_unknown")

        rational = bounded_rational_probe(self.problem, maximum_assignments=1)
        self.assertEqual(rational.outcome, "unknown")
        self.assertEqual(rational.assignments_tested, 1)
        self.assertFalse(rational.grid_exhausted)
        self.assertIn("general_rational_unknown", rational.reason)

    def test_literal_core_points_and_absorption_reject_support_mutations(self) -> None:
        core = normalized_terms(
            self.problem, (Fraction(1),) * self.problem.ratio_count
        )
        check = absorption_check(self.problem, core)
        self.assertFalse(check.feasible)
        first = self.problem.nonlinear_indices[0]
        bad = dict(core)
        factors = [list(factor) for factor in bad[first].factors]
        nonzero = next(position for position, value in enumerate(factors[0]) if value)
        factors[0][nonzero] = Fraction(0)
        bad[first] = type(bad[first])(
            bad[first].space, tuple(tuple(factor) for factor in factors)
        )
        with self.assertRaises(CoreCoefficientError):
            absorption_check(self.problem, bad)

    def test_negative_attempt_record_round_trips_and_rejects_rhs_mutation(self) -> None:
        result = affine_separator_gate(self.problem)
        record = build_attempt_record(
            self.problem,
            result,
            manifest_id="0" * 64,
            support_result_id="1" * 64,
            root_sha256=self.root.root_sha256,
        )
        self.assertEqual(
            Plan9CoefficientAttempt.from_data(record.to_data()), record
        )
        mutated = deepcopy(record.to_data())
        mutated["projection"]["affine_rhs"][0][0] += 1
        mutated.pop("attempt_id")
        mutated.pop("projection_sha256")
        with self.assertRaises(Plan9RecordError):
            Plan9CoefficientAttempt.from_data(mutated)


class PositiveExitTests(unittest.TestCase):
    def test_nonlinear_known_point_reaches_flexible_lift_and_729_replay(self) -> None:
        records = compile_columns()
        nonlinear = tuple(
            index for index in NONLINEAR_DIRTY_EXPORT_FIXTURE
            if records[index].profile not in {"111", "112", "121", "211"}
        )
        self.assertEqual(nonlinear, (414,))
        decomposition = decomposition_from_indices(nonlinear, ring=Q)
        result = lift_known_core(
            NONLINEAR_DIRTY_EXPORT_FIXTURE,
            dict(zip(nonlinear, decomposition.terms)),
        )
        self.assertEqual(result.equations_verified, 729)
        self.assertIn(414, result.known_indices)
        self.assertTrue(result.unit_coefficients)


if __name__ == "__main__":
    unittest.main()
