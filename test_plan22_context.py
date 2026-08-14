#!/usr/bin/env python3
"""Focused exact-state, owner-flow, resource, and repair-port tests."""

from __future__ import annotations

import unittest
from dataclasses import replace
from types import SimpleNamespace

from exact_linalg import Z
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_anchor import fixed_anchor
from u3_branch import stable_digest
from u3_plan18_cover import (
    TaggedTerm, defect_profile, negate_witness, witness_from_rank_one,
)
from u3_plan20_ports import LiteralPostState
from u3_plan21_context import ClosedCandidate
from u3_plan21_grammar import (
    compile_named_bindings, compile_next_context_steering,
    compile_zero_closures,
)
from u3_plan22_context import (
    ExactContextState, Plan22ContextError, advance_exact_state,
    apply_context_operation, apply_named_repair, check_repair_boundary,
    exact_state_view, _profile_trace_sha256,
)


class Plan22ContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.bindings = compile_named_bindings()
        cls.zeros = compile_zero_closures()
        cls.operation_by_id = {
            row.operation_id: row for row in cls.zeros.z2.operations
        }

    def test_public_source_and_poststate_adapters_replay_all_cells(self) -> None:
        source = exact_state_view(self.bindings.source_state)
        self.assertEqual(source.weight, 25)
        self.assertEqual(len(source.profile.incidence_multiplicities), 729)
        operation = next(
            row for row in self.bindings.foundation.relations
            if row.operation_id
            == "37baabcc507228eaf2f8c62d12b0ae9116a19fc9e6c510ed9dfaa3f62ac9e832"
        )
        state = ExactContextState.create(source)
        transition = apply_context_operation(
            state, operation, step_kind="context",
        )
        self.assertTrue(transition.applied, transition.reason)
        self.assertIsNotNone(transition.effect)
        self.assertIsNotNone(transition.after)
        assert transition.effect is not None and transition.after is not None
        advanced = advance_exact_state(source, transition.effect)
        self.assertEqual(advanced, transition.after.view)
        self.assertEqual(len(advanced.profile.nonlinear_residuals), 729)

        forged = replace(
            transition.effect.poststate, trace_sha256="0" * 64,
        )
        with self.assertRaisesRegex(Plan22ContextError, "729-cell"):
            advance_exact_state(source, forged)

        forged_effect = replace(
            transition.effect, result_trace_sha256="0" * 64,
        )
        with self.assertRaisesRegex(Plan22ContextError, "effect metadata"):
            advance_exact_state(source, forged_effect)

    def test_bare_poststate_cannot_change_tensor_or_anchor_owners(self) -> None:
        source = exact_state_view(self.bindings.source_state)

        def future_id(terms):
            return stable_digest({
                "schema": "plan19_algebraic_future_state_v1",
                "core": source.core_id,
                "lane": source.lane,
                "goal_pairs": [list(row) for row in source.goal_pairs],
                "boundary": [list(row) for row in source.boundary_entries],
                "terms": [[row.witness.term_sha256, list(row.owners)]
                          for row in terms],
                "sealed_anchor": list(sorted(fixed_anchor().indices)),
            })

        removed = next(
            row for row in source.terms
            if row.witness.column not in set(fixed_anchor().indices)
        )
        terms = tuple(row for row in source.terms if row != removed)
        profile = defect_profile(
            terms, boundary_entries=source.boundary_entries,
        )
        forged = LiteralPostState(
            source.source_future_id, future_id(terms), terms,
            source.boundary_entries, source.peak_weight, profile,
            _profile_trace_sha256(profile), None,
        )
        with self.assertRaisesRegex(Plan22ContextError, "tensor sum"):
            advance_exact_state(source, forged)

        anchor = next(
            row for row in source.terms
            if row.witness.column in set(fixed_anchor().indices)
        )
        changed = replace(
            anchor, owners=tuple(sorted(anchor.owners + ("forged:owner",))),
        )
        terms = tuple(sorted(
            (changed,) + tuple(row for row in source.terms if row != anchor),
            key=lambda row: row.term_key,
        ))
        forged = LiteralPostState(
            source.source_future_id, future_id(terms), terms,
            source.boundary_entries, source.peak_weight, source.profile,
            source.trace_sha256, None,
        )
        with self.assertRaisesRegex(Plan22ContextError, "anchor witness or owner"):
            advance_exact_state(source, forged)

    def test_context_counters_cannot_be_reset_by_manual_construction(self) -> None:
        source = exact_state_view(self.bindings.source_state)
        with self.assertRaisesRegex(Plan22ContextError, "counters"):
            ExactContextState.create(
                source,
                path_ids=("0" * 64,), step_kinds=("context",),
                context_operation_count=0,
            )

    def test_state_view_rejects_owner_support_tensor_and_peak_mutations(self) -> None:
        source = exact_state_view(self.bindings.source_state)
        first = source.terms[0]
        owner_mutation = replace(
            source, terms=(replace(
                first, owners=tuple(sorted(first.owners + ("forged",))),
            ),) + source.terms[1:],
        )
        with self.assertRaisesRegex(Plan22ContextError, "future ID"):
            exact_state_view(owner_mutation)

        duplicate = TaggedTerm(
            negate_witness(first.witness), ("forged:duplicate",),
            "hostile:duplicate-column",
        )
        duplicate_column = replace(
            source,
            terms=tuple(sorted(source.terms + (duplicate,),
                               key=lambda row: row.term_key)),
            peak_weight=max(source.peak_weight, source.weight + 1),
        )
        with self.assertRaisesRegex(Plan22ContextError, "support column"):
            exact_state_view(duplicate_column)

        obstruction = compile_next_context_steering().obstruction
        tensor_mutation = replace(
            source,
            terms=tuple(sorted((
                replace(first, witness=obstruction),
            ) + source.terms[1:], key=lambda row: row.term_key)),
        )
        with self.assertRaisesRegex(
            Plan22ContextError, "729-cell|future ID",
        ):
            exact_state_view(tensor_mutation)

        with self.assertRaisesRegex(Plan22ContextError, "peak"):
            exact_state_view(replace(source, peak_weight=source.weight - 1))

    def test_closed_identity_consumes_resources_but_raw_open_does_not_apply(self) -> None:
        source = ExactContextState.create(
            self.bindings.source_state,
            remaining_resource_ids=("leaf:a", "leaf:b"),
        )
        identity = ClosedCandidate(
            "identity-m", (self.bindings.m,), (self.bindings.m,), (),
            ("identity-control",),
        )
        applied = apply_context_operation(
            source, identity, step_kind="chart",
            consume_resource_ids=("leaf:a", "leaf:b"),
        )
        self.assertTrue(applied.applied, applied.reason)
        assert applied.after is not None
        self.assertFalse(applied.after.remaining_resource_ids)
        self.assertEqual(applied.after.used_resource_ids,
                         ("leaf:a", "leaf:b"))
        self.assertEqual(applied.after.chart_count, 1)

        rejected = apply_context_operation(
            ExactContextState.create(self.bindings.source_state),
            self.bindings.target_transport, step_kind="chart",
        )
        self.assertFalse(rejected.applied)
        self.assertIn("raw open", rejected.reason)

    def test_macro_member_does_not_count_as_a_second_macro(self) -> None:
        identity = ClosedCandidate(
            "identity-m", (self.bindings.m,), (self.bindings.m,), (),
            ("identity-control",),
        )
        state = ExactContextState.create(self.bindings.source_state)
        first = apply_context_operation(state, identity, step_kind="macro")
        self.assertTrue(first.applied, first.reason)
        assert first.after is not None
        second = apply_context_operation(
            first.after, identity, step_kind="macro_member",
        )
        self.assertTrue(second.applied, second.reason)
        assert second.after is not None
        self.assertEqual(second.after.macro_count, 1)
        third = apply_context_operation(
            second.after, identity, step_kind="macro",
        )
        self.assertFalse(third.applied)
        self.assertEqual(third.reason, "macro_count_cap")

    def test_required_gauge_resolves_only_to_the_live_representative(self) -> None:
        m = self.bindings.m
        gauge_factors = (
            tuple(-value for value in m.factors[0]),
            tuple(-value for value in m.factors[1]),
            m.factors[2],
        )
        gauge_m = witness_from_rank_one(
            m.column,
            RankOneTerm(
                MatrixFormat(3, 3, 3).tensor_space(Z), gauge_factors,
            ),
        )
        self.assertEqual(gauge_m.term_key, m.term_key)
        self.assertNotEqual(gauge_m, m)
        candidate = ClosedCandidate(
            "gauge-m-to-live-m", (gauge_m,), (m,), (),
            ("gauge-resolution-control",),
        )
        transition = apply_context_operation(
            ExactContextState.create(self.bindings.source_state),
            candidate, step_kind="context",
        )
        self.assertTrue(transition.applied, transition.reason)
        self.assertEqual(transition.gauge_resolutions, (
            (gauge_m.term_sha256, m.term_sha256),
        ))
        assert transition.after is not None
        live = {row.term_key: row for row in transition.after.view.terms}
        self.assertEqual(live[m.term_key].witness, m)
        self.assertEqual(live[m.term_key].owners,
                         ("seed:0:61933",))

    def test_repair_preflight_names_T_and_61843_failures(self) -> None:
        source = ExactContextState.create(self.bindings.source_state)
        base = check_repair_boundary(source)
        self.assertFalse(base.ok)
        self.assertEqual(base.reason, "named_T_absent_or_wrong_signing")
        repair = apply_named_repair(source)
        self.assertFalse(repair.applied)
        self.assertTrue(repair.reason.startswith("repair_boundary:"))

        split = self.operation_by_id[
            "937c02851711781fbb7b14fc7764d5fb1cfaa6c872eef80a8b6681deb9171dcf"
        ]
        transition = apply_context_operation(
            source, split, step_kind="context",
        )
        self.assertTrue(transition.applied, transition.reason)
        assert transition.after is not None
        blocked = check_repair_boundary(transition.after)
        self.assertTrue(blocked.collision_witness_ids)
        self.assertTrue(any(row.witness.column == 61_843
                            for row in transition.after.view.terms))

    def test_two_k4_paths_keep_their_distinct_R1_owner_flow(self) -> None:
        k4 = compile_next_context_steering().signed_k4_context
        alternate = next(row for row in k4.flat_sectors
                         if row.pinned_label == "alternate")
        signs = dict(alternate.edge_signs)
        edge_by_role = {row.role: row for row in k4.edges}

        def witness(role: str):
            return next(row for sign, row
                        in edge_by_role[role].signed_witnesses
                        if sign == signs[role])

        T = witness("T")
        m = witness("m")
        initial = SimpleNamespace(
            terms=tuple(sorted((
                TaggedTerm(T, ("owner:T",), "synthetic:T"),
                TaggedTerm(m, ("owner:m",), "synthetic:m"),
            ), key=lambda row: row.term_key)),
            boundary_entries=(), future_id="", state_id="",
            core_id="synthetic-k4", lane="owner-flow", goal_pairs=(),
            peak_weight=2,
        )
        synthetic_id = stable_digest({
            "schema": "plan19_algebraic_future_state_v1",
            "core": initial.core_id,
            "lane": initial.lane,
            "goal_pairs": [],
            "boundary": [],
            "terms": [[row.witness.term_sha256, list(row.owners)]
                      for row in initial.terms],
            "sealed_anchor": list(sorted(fixed_anchor().indices)),
        })
        initial.future_id = synthetic_id
        initial.state_id = synthetic_id
        final_states = []
        for path in k4.derived_critical_pair_macro.forward_paths:
            state = ExactContextState.create(initial)
            for index, operation_id in enumerate(path.operation_ids):
                step = apply_context_operation(
                    state, self.operation_by_id[operation_id],
                    step_kind="macro" if index == 0 else "macro_member",
                )
                self.assertTrue(step.applied, step.reason)
                assert step.after is not None
                state = step.after
            final_states.append(state)
        self.assertEqual(final_states[0].macro_count, 1)
        self.assertEqual(final_states[1].macro_count, 1)
        x_key = witness("X").term_key
        r1_key = witness("R1").term_key
        owners = []
        for state in final_states:
            live = {row.term_key: row.owners for row in state.view.terms}
            owners.append((live[x_key], live[r1_key]))
        self.assertEqual(owners[0], (
            ("owner:T", "owner:m"), ("owner:T", "owner:m"),
        ))
        self.assertEqual(owners[1], (
            ("owner:T", "owner:m"), ("owner:m",),
        ))
        self.assertNotEqual(final_states[0].state_key_id,
                            final_states[1].state_key_id)


if __name__ == "__main__":
    unittest.main()
