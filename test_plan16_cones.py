#!/usr/bin/env python3
"""Focused tests for Plan 16's obligation and demand-cone layer."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
from types import SimpleNamespace
import unittest

from u3_plan15_chart import ChartState, compile_charts
from u3_plan15_grammar import compile_grammar
from u3_plan16_cones import (
    MAX_ACTIVE_ENDPOINT_HYPERARCS,
    ConeFrontier,
    ConeTransition,
    ContextGuardWitness,
    Plan16ConeError,
    _build_obligations,
    _endpoint_cone_specs,
    _literal_demand_hit_ids,
    _live_missing_sources,
    _missing_cut,
    _next_priority_candidate,
    _pair_requires_replay,
    _posting_index,
    _refresh_obligations,
    _rollback_state_cap_peek,
    _state_ids,
    compile_cone_atlas,
    cone_status,
)
from u3_plan16_resume import (
    apply_g15_forward, compile_g15_registry, extended_interface_registry,
)


class Plan16ConeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = compile_g15_registry()
        cls.grammar = compile_grammar()
        cls.states = compile_charts().forward_states
        (cls.base_forward, cls.g15_forward, cls.specs,
         cls.active_ids, cls.full_active_ids) = _endpoint_cone_specs(
             MAX_ACTIVE_ENDPOINT_HYPERARCS
         )
        base_alphabet = {
            term for production in cls.grammar.relevant_productions
            for term in production.required_terms + production.produced_terms
        }
        cls.state_ids = _state_ids(cls.states)
        cls.raw, cls.unique = _build_obligations(
            cls.states, set(cls.g15_forward), base_alphabet, cls.state_ids,
        )

    def test_status_is_producer_free(self) -> None:
        compile_cone_atlas.cache_clear()
        self.assertEqual(cone_status()["status"], "producer_not_started")

    def test_all_raw_incidence_rows_and_exact_dedup_are_retained(self) -> None:
        self.assertEqual(len(self.raw), 1_440)
        self.assertEqual(len({row.raw_incidence_ids[0]
                              for row in self.raw}), 1_440)
        self.assertEqual(sum(len(row.raw_incidence_ids)
                             for row in self.unique), 1_440)
        self.assertEqual(len({row.signature for row in self.unique}),
                         len(self.unique))
        self.assertEqual(Counter(row.base_disposition for row in self.raw), {
            "outside_base_relevant_alphabet": 1_098,
            "base_sources_not_individually_reached": 339,
            "base_sources_individually_reached_context_unknown": 3,
        })

    def test_all_required_source_postings_use_and_semantics(self) -> None:
        state_by_id = {self.state_ids[row.application_key]: row
                       for row in self.states}
        postings = _posting_index(self.states, self.state_ids)
        for row in self.unique:
            expected = set.intersection(*(
                postings.get(term, set()) for term in row.required_terms
            ))
            self.assertEqual(set(row.joint_state_ids), expected)
            for state_id in row.joint_state_ids:
                self.assertTrue(set(row.required_terms)
                                <= set(state_by_id[state_id].terms))

    def test_signed_term_not_column_only_controls_postings(self) -> None:
        postings = _posting_index(self.states, self.state_ids)
        term = next(term for term, state_ids in postings.items() if state_ids)
        flipped = (term[0], tuple((cell, -coefficient)
                                  for cell, coefficient in term[1]))
        self.assertTrue(postings[term])
        self.assertNotEqual(postings[term], postings.get(flipped, set()))

    def test_frontier_unseen_is_not_structural_absence(self) -> None:
        # Zero retained states is an artificial exact frontier.  A required
        # term inside endpoint closure must be labeled unseen, not outside
        # G15+ structural reachability.
        row = next(row for row in self.unique
                   if set(row.required_terms) <= set(self.g15_forward))
        _, refreshed = _refresh_obligations(
            (), (row,), (), self.registry, set(self.g15_forward),
        )
        self.assertEqual(
            refreshed[0].post_closure_disposition,
            "sources_endpoint_reachable_but_unseen_before_frontier",
        )

    def test_endpoint_cones_reproduce_base_and_g15_reachability(self) -> None:
        self.assertEqual(len(self.specs), 96)
        self.assertEqual(sum(bool(row["base_reachable"])
                             for row in self.specs.values()), 30)
        self.assertEqual(sum(bool(row["g15_reachable"])
                             for row in self.specs.values()), 30)
        self.assertEqual(len(self.full_active_ids), 14_128)
        self.assertEqual(self.active_ids, self.full_active_ids)

    def test_depth_lowering_merge_changes_remaining_allowance(self) -> None:
        shorter = next(state for state in self.states if state.depth == 0)
        interfaces = extended_interface_registry(self.registry)
        candidate = None
        for production in self.registry.base_productions:
            if not set(production.required_terms) <= set(shorter.terms):
                continue
            result, reason = apply_g15_forward(
                shorter, production, self.grammar,
                interface_registry=interfaces,
            )
            if result is not None:
                candidate = production
                break
        self.assertIsNotNone(candidate)
        fake_context = tuple(f"{index:064x}" for index in range(4))
        longer = ChartState(
            shorter.direction, shorter.terms, shorter.boundary_entries,
            shorter.goal_pairs, shorter.molecule_leaf_count, 4,
            fake_context, shorter.junction_component_count,
            shorter.demand_term, shorter.identity_root, (fake_context,),
            shorter.resource_columns,
        )
        self.assertEqual(longer.application_key, shorter.application_key)
        rejected, reason = apply_g15_forward(
            longer, candidate, self.grammar,
            interface_registry=interfaces,
        )
        self.assertIsNone(rejected)
        self.assertEqual(reason, "depth_cap")
        accepted, reason = apply_g15_forward(
            shorter, candidate, self.grammar,
            interface_registry=interfaces,
        )
        self.assertIsNotNone(accepted)
        self.assertEqual(reason, "applied")
        production_id = candidate.production_id
        processed = {(longer.state_id, production_id): longer.depth}
        self.assertTrue(_pair_requires_replay(
            processed, shorter, production_id,
        ))
        processed[(shorter.state_id, production_id)] = shorter.depth
        self.assertFalse(_pair_requires_replay(
            processed, shorter, production_id,
        ))

    def test_mixed_depth_context_does_not_poison_valid_child(self) -> None:
        state = next(row for row in self.states if row.depth == 0)
        interfaces = extended_interface_registry(self.registry)
        candidate = next(
            production for production in self.registry.base_productions
            if set(production.required_terms) <= set(state.terms)
            and apply_g15_forward(
                state, production, self.grammar,
                interface_registry=interfaces,
            )[0] is not None
        )
        short_context = ("a" * 64, "b" * 64, "c" * 64)
        long_context = short_context + ("d" * 64,)
        interfaces.update({value: (frozenset(), False)
                           for value in long_context})
        mixed = ChartState(
            state.direction, state.terms, state.boundary_entries,
            state.goal_pairs, state.molecule_leaf_count, 3,
            short_context, state.junction_component_count,
            state.demand_term, state.identity_root,
            tuple(sorted((short_context, long_context),
                         key=lambda row: (len(row), row))),
            state.resource_columns,
        )
        result, reason = apply_g15_forward(
            mixed, candidate, self.grammar,
            interface_registry=interfaces,
        )
        self.assertEqual(reason, "applied")
        self.assertIsNotNone(result)
        self.assertEqual(result.depth, 4)
        self.assertTrue(all(len(context) <= 4
                            for context in result.derivation_contexts))

    def test_priority_recomputes_after_live_posting_change(self) -> None:
        obligation = next(row for row in self.unique
                          if len(row.required_terms) >= 2)
        missing_term = obligation.required_terms[0]
        producer = next(
            row for row in self.registry.productions
            if missing_term in row.produced_terms
        )
        demand_producer = next(
            row for row in self.registry.productions
            if row.required_terms == obligation.required_terms
            and row.produced_terms == obligation.produced_terms
        )
        state = self.states[0]
        candidates = (producer, demand_producer)
        before = _next_priority_candidate(
            candidates, obligation.demand_term, (obligation,), {}, {},
            state, state.state_id,
        )
        self.assertEqual(before[2], "closes_missing_source")
        postings = {term: {state.state_id}
                    for term in obligation.required_terms}
        self.assertFalse(_live_missing_sources((obligation,), postings))
        after = _next_priority_candidate(
            candidates, obligation.demand_term, (obligation,), postings, {},
            state, state.state_id,
        )
        self.assertEqual(after[2], "produces_demand")

    def test_hits_are_literal_and_suppress_missing_cut(self) -> None:
        demand = self.registry.demands[0]
        state_id = "a" * 64
        state = SimpleNamespace(terms=(demand,))
        ids = {state_id: state}
        self.assertEqual(
            _literal_demand_hit_ids(
                demand, (state_id, "b" * 64), ids,
            ),
            (state_id,),
        )
        self.assertIsNone(_missing_cut(
            demand, (), frontier=None, has_coordinate_witness=True,
        ))

    def test_witness_pairing_is_authoritative(self) -> None:
        source_id, result_id = "a" * 64, "b" * 64
        row = replace(
            self.unique[0], joint_state_ids=(source_id,),
            applicable_state_ids=(source_id,),
            applicable_result_state_ids=(result_id,),
            applicable_witnesses=((source_id, result_id),),
            rejection_histogram=(), missing_terms=(),
            g15_disposition="coordinate_applicable_demand_entry",
            post_closure_disposition="coordinate_applicable_demand_entry",
        )
        with self.assertRaisesRegex(Plan16ConeError, "joint/applicable"):
            replace(row, applicable_result_state_ids=(source_id,))
        with self.assertRaisesRegex(Plan16ConeError, "production ID"):
            replace(row, application_production_id="bad")
        wrong = next(
            production.production_id
            for production in self.registry.productions
            if (production.required_terms, production.produced_terms)
            != (row.required_terms, row.produced_terms)
        )
        with self.assertRaisesRegex(Plan16ConeError, "exact sides"):
            replace(row, application_production_id=wrong)

    def test_missing_cut_retains_selected_guard_profile(self) -> None:
        state_by_id = {candidate.state_id: candidate
                       for candidate in self.states}
        row = next(
            candidate for candidate in self.unique
            if candidate.joint_state_ids
            and candidate.rejection_histogram
            and not candidate.applicable_witnesses
        )
        state = state_by_id[row.joint_state_ids[0]]
        production = self.registry.by_id[row.application_production_id]
        result, reason = apply_g15_forward(
            state, production, self.grammar,
            interface_registry=extended_interface_registry(self.registry),
        )
        self.assertIsNone(result)
        self.assertNotEqual(reason, "required_exact_source_absent")
        row = replace(
            row, rejection_histogram=((reason, 1),), missing_terms=(),
            joint_state_ids=(state.state_id,), applicable_state_ids=(),
            applicable_result_state_ids=(), applicable_witnesses=(),
            post_closure_disposition=(
                "production_applies_but_outside_declared_bounds"
                if reason in {
                    "molecule_leaf_cap", "deficit_cap",
                    "junction_interface_cap", "depth_cap",
                    "junction_component_cap",
                } else "sources_coexist_context_guard_fails"
            ),
        )
        cut = _missing_cut(
            row.demand_term, (row,), frontier=None,
            state_by_id={state.state_id: state}, registry=self.registry,
            grammar=self.grammar,
            interfaces=extended_interface_registry(self.registry),
        )
        self.assertEqual(cut.guard_profile,
                         ((reason, 1),))
        self.assertEqual(cut.joint_source_ids, (state.state_id,))
        self.assertEqual(len(cut.guard_witnesses), 1)
        witness = cut.guard_witnesses[0]
        self.assertEqual(witness.source_terms, state.terms)
        self.assertEqual(witness.source_goal_pairs, state.goal_pairs)
        self.assertEqual(witness.source_derivation_contexts,
                         state.derivation_contexts)
        self.assertEqual(witness.source_resource_columns,
                         state.resource_columns)
        self.assertEqual(witness.rejection_reason, reason)
        with self.assertRaisesRegex(Plan16ConeError, "identity"):
            replace(witness, depth=witness.depth + 1)

    def test_context_guard_accepts_legal_expansion_headroom(self) -> None:
        production = next(
            row for row in self.registry.productions
            if row.required_terms
        )
        by_column = {
            term[0]: term
            for row in self.registry.productions
            for term in row.required_terms + row.produced_terms
        }
        terms_by_column = {
            term[0]: term for term in production.required_terms
        }
        for column, term in sorted(by_column.items()):
            terms_by_column.setdefault(column, term)
            if len(terms_by_column) == 27:
                break
        self.assertEqual(len(terms_by_column), 27)
        state = SimpleNamespace(
            state_id="a" * 64,
            terms=tuple(sorted(terms_by_column.values())),
            boundary_entries=(), goal_pairs=(), derivation_contexts=((),),
            resource_columns=(), junction_component_count=0,
            depth=0, deficit=-1,
        )
        witness = ContextGuardWitness.from_rejection(
            "b" * 64, state, production, "target_column_collision",
        )
        self.assertEqual(witness.deficit, -1)
        self.assertEqual(witness.remaining_deficit, 4)

    def test_state_cap_peek_rolls_back_to_same_unvisited_pair(self) -> None:
        cone_id, state_id, production_id = ("1" * 64, "2" * 64,
                                             "3" * 64)
        result_id = "4" * 64
        transition_id = "5" * 64
        transition = ConeTransition(
            transition_id, 2, cone_id, state_id, production_id,
            result_id, "applied", "strict_decrease",
        )
        pair = (state_id, production_id)
        processed = {pair: 3}
        transitions = [transition]
        transition_ids = [transition_id]
        frontier, count = _rollback_state_cap_peek(
            processed, pair, transitions, transition_ids,
            round_index=2, cone_id=cone_id, state_id=state_id,
            state_ordinal=7, priority="strict_decrease",
            production_id=production_id, production_ordinal=11,
            global_transition_count=1,
        )
        self.assertEqual(count, 0)
        self.assertFalse(processed)
        self.assertFalse(transitions)
        self.assertFalse(transition_ids)
        self.assertEqual(
            (frontier.state_id, frontier.production_id,
             frontier.state_ordinal, frontier.production_ordinal),
            (state_id, production_id, 7, 11),
        )

    def test_frontier_rejects_bad_identity(self) -> None:
        cone_id = next(iter(self.specs))
        with self.assertRaisesRegex(Plan16ConeError, "frontier"):
            ConeFrontier(
                "transition_replay_subcap", 0, "bad", "bad", 0,
                "strict_decrease", "bad", 0, 0,
            )

    def test_small_cap_run_keeps_one_frontier_per_incomplete_cone(self) -> None:
        atlas = compile_cone_atlas(
            max_transition_replays=0,
            max_new_states=0,
            max_active_hyperarcs=MAX_ACTIVE_ENDPOINT_HYPERARCS,
        )
        active = [row for row in atlas.cones if row.active]
        self.assertEqual(len(active), 30)
        self.assertEqual(len(atlas.frontiers), 30)
        self.assertTrue(all(row.frontier is not None for row in active))
        self.assertEqual({row.cone_id for row in atlas.frontiers},
                         {row.cone_id for row in active})
        self.assertEqual(atlas.status, "unknown_frontier")

    def test_widening_calibration_is_read_only_support_sizing(self) -> None:
        atlas = compile_cone_atlas(
            max_transition_replays=0,
            max_new_states=0,
            max_active_hyperarcs=MAX_ACTIVE_ENDPOINT_HYPERARCS,
        )
        shells = {row.shell_id: row for row in atlas.widening.shells}
        self.assertEqual(shells["weight4_221"].incident_record_count,
                         11_232)
        self.assertEqual(shells["weight3_211"].incident_record_count, 432)
        self.assertEqual(shells["weight4_211"].incident_record_count, 6_000)
        self.assertTrue(all(row.support_direct_entry_count == 0
                            for row in shells.values()))
        self.assertTrue(all(not row.affine_signings_enumerated
                            for row in shells.values()))


if __name__ == "__main__":
    unittest.main()
