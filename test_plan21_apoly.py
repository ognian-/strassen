"""Independent read-only acceptance tests for Plan 21.

Run with the command frozen in ``plan-21.md``.  The measured class compiles
the producer once and then asks :mod:`plan21_apoly_check` to rebuild every
claim from literal factors, hyperarcs, boundary rows, owners, and schedules.
The small hostile tests exercise checker primitives without rerunning the
large inherited registries.
"""

from __future__ import annotations

from types import SimpleNamespace
import unittest

import plan21_apoly_check as checker
from plan21_environment import environment_snapshot


class Plan21IndependentPrimitiveTests(unittest.TestCase):
    def test_factor_expansion_and_gauge_are_literal(self) -> None:
        factors = (
            (-1, 0, 0, 0, 0, 0, 0, 0, 0),
            (0, 1, 0, 0, 0, 0, 0, 0, 0),
            (0, 0, -1, 0, 0, 0, 0, 0, 0),
        )
        expected = checker._expanded_factors(factors)
        canonical = checker._canonical_expanding_factors(factors)
        self.assertEqual(checker._expanded_factors(canonical), expected)
        mutated = (tuple(-value for value in factors[0]), *factors[1:])
        self.assertNotEqual(checker._expanded_factors(mutated), expected)

    def test_multiset_cancellation_retains_a_repeated_copy(self) -> None:
        a = (1, ((0, 1),))
        b = (2, ((1, 1),))
        required, produced = checker._cancel_sides((a, a, b), (a,))
        self.assertEqual(required, (a, b))
        self.assertEqual(produced, ())

    def test_operand_order_matches_numeric_termkey_not_repr(self) -> None:
        factors = ((1,), (1,), (1,))
        low = ((92, ((20, 1),)), factors)
        high = ((874, ((10, 1),)), factors)
        self.assertEqual(
            sorted((high, low), key=checker._operand_sort_key),
            [low, high],
        )
        self.assertEqual(sorted((high, low), key=repr), [high, low])

    def test_and_closure_does_not_flatten_prerequisites(self) -> None:
        a = (1, ((0, 1),))
        b = (2, ((1, 1),))
        c = (3, ((2, 1),))
        row = checker._IndependentZeroRow(
            "a" * 64, "test", (), (), (a, b), (c,), (),
        )
        layers, fixed, grounded = checker._and_closure((row,), (a,))
        self.assertEqual(tuple(map(len, layers)), (0,))
        self.assertEqual(fixed, (a,))
        self.assertEqual(grounded, ())

    def test_binding_checker_rejects_a_false_named_factor(self) -> None:
        from u3_plan21_grammar import compile_named_bindings

        bindings = compile_named_bindings()
        false = SimpleNamespace(
            source_state=bindings.source_state,
            A=bindings.m, m=bindings.m, T=bindings.T,
        )
        with self.assertRaisesRegex(
                checker.Plan21ApolyCheckError, "producer A witness"):
            checker.independent_binding_report(false)

    def test_no_selection_is_ineligible_without_being_a_failure(self) -> None:
        chart = SimpleNamespace(selected_effect=None, selected_item_id=None)
        report = checker.independent_effect_report(None, chart)
        self.assertEqual(report["status"], "passed")
        self.assertFalse(report["selected"])
        self.assertFalse(report["eligible_for_orbit_microclosure"])
        self.assertFalse(report["strict_old_v_repair"])

    def test_positive_routing_summary_is_not_hidden_in_nested_effect(self) -> None:
        payload = {
            "strict_old_V_repair": True,
            "protected_owner_context_preserved": True,
            "repaired_old_V": [17],
            "damaged_V": [],
            "result_weight": 25,
            "peak_weight": 28,
            "closed_target": False,
            "brent_equations_verified": False,
        }
        effect = SimpleNamespace(
            strict_old_v_repair=True,
            protected_owner_context_preserved=True,
            repaired_old_v_cells=(17,), damaged_v_cells=(),
            result_weight=25, peak_weight=28, closed_target=False,
            to_data=lambda **_: dict(payload),
        )
        checker._compare_sequential_summary(
            effect, repaired_old_v_cells=(17,), damaged_v_cells=(),
            result_weight=25, peak_weight=28, closed_target=False,
            brent_equations_verified=False,
            protected_owner_context_preserved=True,
        )
        payload["strict_old_V_repair"] = False
        with self.assertRaisesRegex(
                checker.Plan21ApolyCheckError, "routing summary"):
            checker._compare_sequential_summary(
                effect, repaired_old_v_cells=(17,), damaged_v_cells=(),
                result_weight=25, peak_weight=28, closed_target=False,
                brent_equations_verified=False,
                protected_owner_context_preserved=True,
            )
        effect.strict_old_v_repair = False
        effect.protected_owner_context_preserved = False
        payload["protected_owner_context_preserved"] = False
        checker._compare_sequential_summary(
            effect, repaired_old_v_cells=(17,), damaged_v_cells=(),
            result_weight=25, peak_weight=28, closed_target=False,
            brent_equations_verified=False,
            protected_owner_context_preserved=False,
        )

    def test_independent_brent_replay_checks_all_m3_coordinates(self) -> None:
        witnesses = []
        for i in range(3):
            for j in range(3):
                for k in range(3):
                    factors = []
                    for index in (3 * i + j, 3 * j + k, 3 * i + k):
                        row = [0] * 9
                        row[index] = 1
                        factors.append(tuple(row))
                    witnesses.append(SimpleNamespace(factors=tuple(factors)))
        self.assertTrue(checker._independent_m3_brent_replay(witnesses))
        first = witnesses[0]
        mutated_factor = tuple(-value for value in first.factors[0])
        witnesses[0] = SimpleNamespace(
            factors=(mutated_factor, *first.factors[1:]),
        )
        self.assertFalse(checker._independent_m3_brent_replay(witnesses))

    def test_raw_open_candidate_is_rejected_by_coordinate_context(self) -> None:
        from u3_plan21_boundary import compile_boundary_atlas
        from u3_plan21_context import apply_closed_candidate

        atlas = compile_boundary_atlas()
        target = atlas.presentation_by_id[atlas.target_presentation_id]
        result = apply_closed_candidate(target)
        self.assertFalse(result.applied)
        self.assertEqual(result.reason, "raw_open_boundary_rejected")


class Plan21IndependentMeasuredTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        from u3_plan21_boundary import compile_boundary_atlas
        from u3_plan21_context import (
            compile_protected_owner_ledger,
            replay_source_ready_zero_relations,
        )
        from u3_plan21_grammar import (
            compile_constructor_quotient,
            compile_named_bindings,
            compile_next_context_steering,
            compile_zero_closures,
        )
        from u3_plan21_search import run_constructor_chart

        before = environment_snapshot()
        bindings = compile_named_bindings()
        quotient = compile_constructor_quotient()
        zero = compile_zero_closures()
        owner = compile_protected_owner_ledger()
        source_ready = replay_source_ready_zero_relations()
        boundary = compile_boundary_atlas()
        chart = run_constructor_chart(
            boundary, zero_closures=zero, bindings=bindings,
            owner_ledger=owner,
        )
        next_context = compile_next_context_steering(chart)
        cls.report = checker.apoly_report(
            bindings=bindings, constructor_quotient=quotient,
            zero_closures=zero, owner_ledger=owner,
            source_ready_replay=source_ready, boundary_atlas=boundary,
            chart_result=chart,
            next_context_steering=next_context,
            effect_result=getattr(chart, "selected_effect", None),
            environment_before=before,
        )

    def test_complete_independent_report_passes(self) -> None:
        self.assertEqual(self.report["status"], "passed")
        self.assertFalse(self.report["neighbor_repository_writes"])
        self.assertFalse(
            self.report["environment_install_or_upgrade_performed"]
        )

    def test_exact_constructor_and_zero_controls_pass(self) -> None:
        constructor = self.report["constructor_quotient"]
        zero = self.report["zero_closures"]
        self.assertEqual(constructor["projected_named_scc_term_count"], 38)
        self.assertEqual(constructor["projected_named_scc_live_term_count"], 1)
        self.assertFalse(constructor["lossy_scc_used_as_exact_claim"])
        self.assertEqual(zero["z1_operation_count"], 20_736)
        self.assertEqual(zero["z2_learned_operation_count"], 10_244)
        self.assertEqual(zero["z1_fixed_term_count"], 726)
        self.assertTrue(zero["producer_source_ready_replay_compared"])
        next_context = self.report["next_context_steering"]
        self.assertEqual(next_context["decision"], "E")
        self.assertEqual(
            next_context["obstruction_operand_id"],
            "96f7d51da9f1909765cffa2778d2e4bc87668c71c7eae88b8c38217cd1d00bad",
        )
        self.assertEqual(next_context["chart_one_hole_count"], 4)
        self.assertEqual(next_context["zero_interface_pair_count"], 4)
        self.assertEqual(next_context["grounded_zero_supplier_count"], 0)
        self.assertEqual(
            next_context["target_independent_zero_producer_ids"],
            [
                "1b5d4c84059130fe6e46824e76395ddbb6f26b60ca06efc45235da3602e44108",
                "f375f54b395c052b6d56e50383ef6aa4b3006193e7ded0ee268d9cf4bf2bd051",
            ],
        )
        self.assertEqual(
            next_context["next_action"],
            "materialize_owner_valid_repair_compatible_X_at_pinned_k4_interface",
        )
        k4 = next_context["signed_k4_context"]
        self.assertEqual(k4["full_edge_witness_count"], 12)
        self.assertEqual(k4["full_face_family_count"], 16)
        self.assertEqual(k4["full_directed_operation_count"], 32)
        self.assertEqual(k4["pinned_face_family_count"], 8)
        self.assertEqual(k4["globally_flat_assignment_count"], 8)
        self.assertEqual(k4["pinned_flat_sector_count"], 2)
        self.assertEqual(k4["flat_sector_switch_orbit_count"], 1)
        macro = k4["derived_critical_pair_macro"]
        self.assertEqual(macro["literal_z1_z2_operation_count"], 0)
        self.assertEqual(
            [row["local_live_arity_trace"]
             for row in macro["derivation_paths"]],
            [[2, 1, 2], [2, 3, 2]],
        )
        self.assertTrue(
            macro["symbolic_owner_transport"]["owner_transport_path_dependent"]
        )
        self.assertFalse(macro["authorizes_coordinate_application"])
        replay = k4["closure_authority"]["named_state_sequential_replay"]
        self.assertEqual(replay["operation_id"], (
            "937c02851711781fbb7b14fc7764d5fb1cfaa6c872eef80a8b6681deb9171dcf"
        ))
        self.assertEqual(replay["disposition"], "applied")
        self.assertTrue(replay["consumes_m_plus"])
        repair_gate = k4["macro_repair_gate"]
        self.assertTrue(repair_gate["repair_produces_same_full_witness"])
        self.assertTrue(repair_gate["chart_residual_disposition_resolved"])
        self.assertEqual(repair_gate["chart_row_count"], 4)
        self.assertEqual(
            {row["disposition"] for row in repair_gate["chart_rows"]},
            {"retained_R1_minus_then_repair_duplicate"},
        )
        self.assertTrue(all(row["produces_named_T"]
                            for row in repair_gate["chart_rows"]))
        self.assertFalse(
            repair_gate["authorizes_macro_coordinate_application"]
        )
        self.assertFalse(next_context["new_shell_expanded"])

    def test_boundary_and_chart_are_factor_replayed(self) -> None:
        boundary = self.report["boundary_atlas"]
        chart = self.report["chart"]
        self.assertEqual(boundary["open_presentation_count"], 8_946)
        self.assertEqual(boundary["same_boundary_pair_count"], 595)
        self.assertEqual(
            boundary["signed_three_leaf_census"]["nontrivial_solution_count"],
            0,
        )
        self.assertFalse(chart["open_row_promoted_to_coordinate_operation"])
        self.assertFalse(chart["producer_success_booleans_imported"])
        self.assertEqual(chart["normal_form_replay_count"], 2_848)
        self.assertEqual(chart["coordinate_attempt_count"], 681)
        self.assertEqual(chart["one_hole_obstruction_count"], 4)
        self.assertEqual(
            chart["one_hole_missing_operand"]["witness_id"],
            "96f7d51da9f1909765cffa2778d2e4bc87668c71c7eae88b8c38217cd1d00bad",
        )


if __name__ == "__main__":
    unittest.main()
