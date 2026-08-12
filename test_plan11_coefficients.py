from __future__ import annotations

from copy import deepcopy
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from plan11_records import Plan11Manifest, Plan11ResourceCaps
from u3_anchor import anchored_roots
from u3_core_coefficients import (
    CoreCoefficientError,
    compile_coefficient_problem,
    verify_coefficient_problem,
)
from u3_margin_core import widened_margin_domains
from u3_plan11_coefficients import (
    PLAN11_PARTITION,
    plan11_attempt_data,
    plan11_coefficient_outcome,
    coefficient_status_from_routes,
    run_plan11_coefficient_routes,
)


class Plan11CoefficientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.root = anchored_roots()[0]
        domains = widened_margin_domains()
        goals = cls.root.unmatched_goals
        nonlinear = tuple(sorted(
            next(choice.column for choice in domains[goal].nonlinear_choices
                 if choice.profile == "222")
            for goal in goals[:8]
        ))
        flexible = tuple(sorted(
            next(choice.column for choice in domains[goal].flexible_choices
                 if choice.profile != "111")
            for goal in goals[8:]
        ))
        cls.problem = compile_coefficient_problem(
            cls.root.seed_indices,
            nonlinear,
            flexible,
            require_support=False,
        )
        cls.problem7 = compile_coefficient_problem(
            cls.root.seed_indices,
            nonlinear[:7],
            tuple(sorted(
                next(choice.column
                     for choice in domains[goal].flexible_choices
                     if choice.profile != "111")
                for goal in goals[7:]
            )),
            require_support=False,
        )

    def test_literal_eight_plus_five_partition_rebuilds(self) -> None:
        problem = verify_coefficient_problem(self.problem)
        self.assertEqual(problem.completion_partition, PLAN11_PARTITION)
        self.assertEqual(len(problem.nonlinear_indices), 8)
        self.assertEqual(len(problem.flexible_indices), 5)
        self.assertEqual(problem.ratio_count, 24)
        self.assertEqual(len(problem.word), 23)

    def test_route_requires_support_except_for_explicit_control(self) -> None:
        self.assertFalse(self.problem.support_verified)
        with self.assertRaises(CoreCoefficientError):
            run_plan11_coefficient_routes(self.problem)
        routes = run_plan11_coefficient_routes(
            self.problem,
            maximum_rational_assignments=1,
            allow_unsupported_control=True,
        )
        self.assertEqual(tuple(item.route for item in routes),
                         ("affine_separator",))
        self.assertEqual(plan11_coefficient_outcome(routes), "negative")

    def test_attempt_binds_concrete_preimage_and_scopes_negative(self) -> None:
        routes = run_plan11_coefficient_routes(
            self.problem,
            maximum_rational_assignments=1,
            allow_unsupported_control=True,
        )
        data = plan11_attempt_data(
            self.problem,
            routes,
            manifest_id="0" * 64,
            support_witness_sha256="1" * 64,
            concrete_preimage_sha256="2" * 64,
            root_sha256=self.root.root_sha256,
            allow_unsupported_control=True,
        )
        self.assertEqual(data["completion_partition"], [8, 5])
        self.assertEqual(data["concrete_preimage_sha256"], "2" * 64)
        self.assertEqual(data["outcome"], "negative")
        self.assertIsNone(data["negative_scope"])
        self.assertFalse(data["general_rational_unsat_claimed"])
        self.assertEqual(len(data["attempt_id"]), 64)
        changed = deepcopy(data)
        changed["concrete_preimage_sha256"] = "3" * 64
        changed.pop("attempt_id")
        self.assertNotEqual(data["attempt_id"], __import__(
            "u3_branch"
        ).stable_digest(changed))

    def test_partition_and_route_mutations_are_rejected(self) -> None:
        with self.assertRaises(CoreCoefficientError):
            run_plan11_coefficient_routes(
                self.problem7,
                allow_unsupported_control=True,
            )
        routes = run_plan11_coefficient_routes(
            self.problem, allow_unsupported_control=True,
        )
        with self.assertRaises(CoreCoefficientError):
            plan11_coefficient_outcome(routes + routes)
        with self.assertRaises(CoreCoefficientError):
            plan11_attempt_data(
                self.problem,
                routes,
                manifest_id="bad",
                support_witness_sha256="1" * 64,
                concrete_preimage_sha256="2" * 64,
                root_sha256=self.root.root_sha256,
                allow_unsupported_control=True,
            )

    def test_positive_route_stops_before_later_probes_are_invoked(self) -> None:
        affine = SimpleNamespace(outcome="unknown")
        positive = SimpleNamespace(outcome="positive")
        with (
            patch("u3_plan11_coefficients.affine_separator_gate",
                  return_value=affine),
            patch("u3_plan11_coefficients.all_one_gate",
                  return_value=positive),
            patch("u3_plan11_coefficients.finite_sign_gate") as finite,
            patch("u3_plan11_coefficients.bounded_rational_probe") as rational,
        ):
            results = run_plan11_coefficient_routes(
                self.problem, allow_unsupported_control=True,
            )
        self.assertEqual(results, (affine, positive))
        finite.assert_not_called()
        rational.assert_not_called()

    def test_atlas_adapter_rejects_unsupported_or_untyped_addresses(self) -> None:
        routes = run_plan11_coefficient_routes(
            self.problem, allow_unsupported_control=True,
        )
        with self.assertRaises(CoreCoefficientError):
            coefficient_status_from_routes(
                Plan11Manifest(Plan11ResourceCaps()),
                SimpleNamespace(),  # type: ignore[arg-type]
                self.problem,
                routes,
            )

    def test_replayed_route_bundle_builds_the_atlas_status_contract(self) -> None:
        routes = run_plan11_coefficient_routes(
            self.problem, allow_unsupported_control=True,
        )
        witness = SimpleNamespace(
            witness_id="1" * 64,
            support_word_sha256="2" * 64,
            concrete_preimage_sha256="3" * 64,
        )
        with patch(
            "u3_plan11_coefficients.replay_plan11_coefficient_binding",
            return_value=True,
        ) as replay:
            status = coefficient_status_from_routes(
                Plan11Manifest(Plan11ResourceCaps()),
                witness,  # type: ignore[arg-type]
                self.problem,
                routes,
            )
        replay.assert_called_once()
        self.assertEqual(status.outcome, "negative")
        self.assertTrue(status.concrete_preimage_scope_complete)
        self.assertTrue(status.localization_cover_complete)
        self.assertEqual(status.concrete_preimage_sha256, "3" * 64)

if __name__ == "__main__":
    unittest.main()
