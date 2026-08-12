from copy import deepcopy
from dataclasses import replace
from fractions import Fraction
import unittest

from plan9_records import Plan9CoefficientAttempt
from u3_anchor import anchored_roots
from u3_compiler import compile_columns
from u3_core_coefficients import (
    CoreCoefficientError,
    absorption_check,
    affine_separator_gate,
    all_one_gate,
    bounded_rational_probe,
    build_attempt_record,
    compile_coefficient_problem,
    compile_word_coefficient_problem,
    finite_sign_gate,
    normalized_terms,
    plan10_attempt_data,
    run_plan10_coefficient_routes,
    verify_coefficient_problem,
)
from u3_margin_core import widened_margin_domains


class VariablePartitionCoefficientTests(unittest.TestCase):
    """Plan 10's 7+6 chart and the frozen Plan-9 adapter boundary."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.root = anchored_roots()[0]
        cls.domains = widened_margin_domains()
        cls.goals = cls.root.unmatched_goals

        # Use seven literal 222 choices to exercise the maximal Plan-10 ratio
        # dimension 14 + nu_222 = 21, not merely the old 6+7 path with one
        # extra low-profile term.
        cls.nonlinear7 = tuple(sorted(
            next(choice.column for choice in cls.domains[goal].nonlinear_choices
                 if choice.profile == "222")
            for goal in cls.goals[:7]
        ))
        cls.flexible6 = tuple(sorted(
            next(choice.column for choice in cls.domains[goal].flexible_choices
                 if choice.profile != "111")
            for goal in cls.goals[7:]
        ))
        cls.problem7 = compile_coefficient_problem(
            cls.root.seed_indices,
            cls.nonlinear7,
            cls.flexible6,
            require_support=False,
        )

        cls.nonlinear6 = tuple(sorted(
            cls.domains[goal].nonlinear_choices[0].column
            for goal in cls.goals[:6]
        ))
        cls.flexible7 = tuple(sorted(
            next(choice.column for choice in cls.domains[goal].flexible_choices
                 if choice.profile != "111")
            for goal in cls.goals[6:]
        ))
        cls.problem6 = compile_coefficient_problem(
            cls.root.seed_indices,
            cls.nonlinear6,
            cls.flexible7,
            require_support=False,
        )

    def test_real_dictionary_7_plus_6_problem_compiles_and_rebuilds(self) -> None:
        problem = verify_coefficient_problem(self.problem7)
        self.assertEqual(problem.completion_partition, (7, 6))
        self.assertEqual(len(problem.word), 23)
        self.assertEqual(len(problem.charts), 7)
        self.assertEqual(problem.ratio_count, 21)
        self.assertEqual(
            problem.ratio_count,
            14 + sum(chart.profile == "222" for chart in problem.charts),
        )
        self.assertEqual(len(problem.affine.flexible_multiplicities), 729)
        self.assertEqual(
            compile_word_coefficient_problem(
                self.root.seed_indices,
                reversed(problem.word),
                require_support=False,
            ),
            problem,
        )

    def test_7_plus_6_routes_keep_exact_negative_and_unknown_separate(self) -> None:
        # This deterministic dictionary point is a negative control, not a
        # support witness.  Its charged affine separator is exact; finite
        # point misses remain unknown for the rational torus.
        self.assertFalse(self.problem7.support_verified)
        affine = affine_separator_gate(self.problem7)
        self.assertEqual((affine.route, affine.outcome),
                         ("affine_separator", "negative"))

        all_one = all_one_gate(self.problem7)
        self.assertEqual(all_one.outcome, "unknown")
        self.assertEqual(all_one.reason, "support_not_verified_control_problem")
        signs = finite_sign_gate(self.problem7)
        self.assertEqual(signs.outcome, "unknown")
        self.assertEqual(signs.reason,
                         "sign_slice_empty_general_rational_unknown")
        self.assertTrue(signs.grid_exhausted)
        probe = bounded_rational_probe(self.problem7, maximum_assignments=1)
        self.assertEqual(probe.outcome, "unknown")
        self.assertEqual(probe.assignments_tested, 1)
        self.assertIn("general_rational_unknown", probe.reason)

        core = normalized_terms(
            self.problem7, (Fraction(1),) * self.problem7.ratio_count
        )
        self.assertEqual(tuple(sorted(core)), self.problem7.nonlinear_indices)
        self.assertFalse(absorption_check(self.problem7, core).feasible)
        incomplete = dict(core)
        incomplete.pop(self.problem7.nonlinear_indices[0])
        with self.assertRaises(CoreCoefficientError):
            absorption_check(self.problem7, incomplete)

    def test_plan10_route_bundle_and_compact_attempt_are_7_plus_6(self) -> None:
        with self.assertRaises(CoreCoefficientError):
            run_plan10_coefficient_routes(self.problem7)
        routes = run_plan10_coefficient_routes(
            self.problem7, allow_unsupported_control=True,
        )
        self.assertEqual(tuple(result.route for result in routes),
                         ("affine_separator",))
        self.assertEqual(routes[0].outcome, "negative")
        data = plan10_attempt_data(
            self.problem7,
            routes,
            manifest_id="0" * 64,
            support_witness_sha256="1" * 64,
            root_sha256=self.root.root_sha256,
            allow_unsupported_control=True,
        )
        self.assertEqual(data["completion_partition"], [7, 6])
        self.assertEqual(data["routes"][0]["outcome"], "negative")
        self.assertTrue(data["unsupported_control"])
        self.assertFalse(data["general_rational_unsat_claimed"])
        self.assertEqual(len(data["attempt_id"]), 64)

    def test_partition_and_profile_mutations_are_rejected(self) -> None:
        with self.assertRaises(CoreCoefficientError):
            compile_coefficient_problem(
                self.root.seed_indices,
                self.nonlinear7[:-1],
                self.flexible6,
                require_support=False,
            )
        with self.assertRaises(CoreCoefficientError):
            compile_coefficient_problem(
                self.root.seed_indices,
                self.nonlinear7,
                self.flexible6[:-1] + (self.nonlinear7[0],),
                require_support=False,
            )
        with self.assertRaises(CoreCoefficientError):
            replace(
                self.problem7,
                nonlinear_indices=self.problem7.nonlinear_indices[:-1],
            )

        forged_word = list(self.problem7.word)
        forged_word[-1] = forged_word[-2]
        with self.assertRaises(CoreCoefficientError):
            compile_word_coefficient_problem(
                self.root.seed_indices, forged_word, require_support=False
            )

    def test_plan9_record_schema_remains_strictly_6_plus_7(self) -> None:
        self.assertEqual(self.problem6.completion_partition, (6, 7))
        result6 = affine_separator_gate(self.problem6)
        self.assertEqual(result6.outcome, "negative")
        record = build_attempt_record(
            self.problem6,
            result6,
            manifest_id="0" * 64,
            support_result_id="1" * 64,
            root_sha256=self.root.root_sha256,
        )
        self.assertEqual(
            Plan9CoefficientAttempt.from_data(deepcopy(record.to_data())), record
        )
        self.assertEqual(len(record.nonlinear_indices), 6)
        self.assertEqual(len(record.flexible_indices), 7)

        with self.assertRaises(CoreCoefficientError):
            build_attempt_record(
                self.problem7,
                all_one_gate(self.problem7),
                manifest_id="0" * 64,
                support_result_id="1" * 64,
                root_sha256=self.root.root_sha256,
            )

    def test_profile_partition_is_derived_from_literal_records(self) -> None:
        records = compile_columns()
        self.assertTrue(all(records[index].profile == "222"
                            for index in self.problem7.nonlinear_indices))
        self.assertTrue(all(records[index].profile in {"111", "112", "121", "211"}
                            for index in self.problem7.flexible_indices))


if __name__ == "__main__":
    unittest.main()
