"""Focused semantic and live-population tests for the Plan-15 set chart."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import replace
import unittest

from u3_anchor import fixed_anchor
from u3_plan15_chart import (
    MAX_CHART_KEYS_PER_DIRECTION,
    MAX_DERIVATION_DEPTH,
    MAX_GENERATED_PRODUCTION_JOINS,
    MAX_JUNCTION_COMPONENTS,
    AbstractProvenance,
    AbstractParallelItem,
    ChartState,
    Plan15ChartError,
    _apply_forward,
    _apply_abstract_open_relation,
    _canonical_pairs,
    _compile_meets,
    _difference,
    _junction_component_count,
    _goal_mask,
    _parallel_union,
    _root_state,
    chart_report,
    compile_abstract_parallel_chart,
    compile_charts,
    replay_abstract_derivation_dag,
    typed_core_candidates,
)
from u3_plan15_grammar import compile_grammar


class Plan15ChartTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.grammar = compile_grammar()
        cls.atlas = compile_charts()
        cls.abstract = compile_abstract_parallel_chart()
        cls.report = chart_report()

    def test_live_bounded_populations_and_honest_frontier(self) -> None:
        atlas = self.atlas
        self.assertEqual(len(atlas.forward_states),
                         MAX_CHART_KEYS_PER_DIRECTION)
        self.assertGreaterEqual(len(atlas.backward_states), 96)
        self.assertEqual(atlas.meets, ())
        self.assertEqual(atlas.closure_requests, ())
        self.assertEqual(typed_core_candidates(), ())
        self.assertFalse(atlas.complete)
        self.assertIsNotNone(atlas.forward_frontier)
        self.assertEqual(atlas.forward_frontier.direction, "forward")
        self.assertEqual(atlas.forward_frontier.reason,
                         "application_key_cap")
        self.assertIsNone(atlas.backward_frontier)
        self.assertIsNone(atlas.meet_frontier)
        self.assertLessEqual(
            atlas.forward_generated_joins
            + atlas.backward_generated_joins + atlas.meet_checks,
            MAX_GENERATED_PRODUCTION_JOINS,
        )
        self.assertEqual(self.report["status"], "unknown_frontier")
        self.assertEqual(self.report["exact_meet_count"], 0)
        self.assertEqual(self.report["typed_core_candidate_count"], 0)
        self.assertFalse(self.report["bulk_all_margin_pair_graph_enumerated"])
        self.assertFalse(self.report["rank23_claimed_by_chart"])

    def test_abstract_parallel_chart_is_literal_and_separately_bounded(self) -> None:
        abstract = self.abstract
        self.assertGreater(abstract.generated_parallel_joins, 0)
        self.assertTrue(any(item.leaf_count == 2 for item in abstract.items))
        for item in abstract.items:
            self.assertEqual(
                _difference(item.produced_terms, item.required_terms),
                item.boundary_entries,
            )
        shared = self.report["shared_finite_budgets"]
        self.assertLessEqual(
            shared["retained_total_chart_keys"],
            shared["maximum_total_chart_keys"],
        )
        self.assertLessEqual(
            shared["generated_total_joins_and_meet_checks"],
            shared["maximum_generated_production_joins"],
        )
        bridge = self.report["parallel_coordinate_bridge"]
        self.assertEqual(bridge["sequential_equivalence_failures"], 0)
        self.assertFalse(bridge["coordinate_entry_claimed"])
        for item in self.abstract.items[:32]:
            replayed = replay_abstract_derivation_dag(
                item.derivation_dags[0], self.grammar,
            )
            self.assertEqual(replayed.required_terms, item.required_terms)
            self.assertEqual(replayed.produced_terms, item.produced_terms)
            self.assertEqual(replayed.boundary_entries,
                             item.boundary_entries)
            self.assertEqual(replayed.goal_pairs, item.goal_pairs)

    def test_parallel_union_is_not_sequential_cancellation(self) -> None:
        rows = [item for item in self.abstract.items if item.leaf_count == 1]
        pair = next(
            (left, right) for ordinal, left in enumerate(rows)
            for right in rows[ordinal + 1:]
            if _parallel_union(left, right)[0] is not None
        )
        result, reason = _parallel_union(*pair)
        self.assertEqual(reason, "applied")
        self.assertIsNotNone(result)
        self.assertEqual(result.leaf_count, 2)
        self.assertFalse(
            set(pair[0].occupied_columns) & set(pair[1].occupied_columns)
        )

    def test_open_sequential_operator_has_exact_source_and_goal_guards(self) -> None:
        rows = [item for item in self.abstract.items if item.leaf_count == 1]
        productions = [row for row in self.grammar.relevant_productions
                       if row.goal_pair is not None]
        source = rows[0]
        absent = next(
            production for production in productions
            if not set(production.required_terms)
            <= set(source.produced_terms)
        )
        result, reason = _apply_abstract_open_relation(source, absent)
        self.assertIsNone(result)
        self.assertEqual(reason, "abstract_open_source_absent")
        production = productions[0]
        overlap_source = AbstractParallelItem(
            production.produced_terms,
            production.required_terms,
            _difference(production.required_terms,
                        production.produced_terms),
            (production.goal_pair,),
            (AbstractProvenance(
                (production.production_id,),
                ("terminal", production.production_id),
            ),),
            1,
            _junction_component_count((production.production_id,)),
            tuple(sorted({
                column for column, _ in (
                    production.required_terms + production.produced_terms
                )
            })),
        )
        rejected, reason = _apply_abstract_open_relation(
            overlap_source, production
        )
        self.assertIsNone(rejected)
        self.assertEqual(reason, "abstract_open_goal_overlap")

    def test_parallel_resource_collision_is_distinct_from_goal_overlap(self) -> None:
        item = next(
            row for row in self.abstract.items if row.leaf_count == 1
        )
        disjoint_goal_copy = replace(item, goal_pairs=((900, 901),))
        rejected, reason = _parallel_union(item, disjoint_goal_copy)
        self.assertIsNone(rejected)
        self.assertEqual(reason, "parallel_resource_collision")

    def test_backward_roots_are_exact_raw_identities(self) -> None:
        identities = tuple(
            state for state in self.atlas.backward_states
            if state.identity_root
        )
        self.assertEqual(len(identities), 96)
        self.assertEqual(
            {state.demand_term for state in identities},
            set(self.grammar.demanded_terms),
        )
        for state in identities:
            self.assertEqual(state.direction, "backward")
            self.assertEqual(state.depth, 0)
            self.assertEqual(state.derivation, ())
            self.assertEqual(state.terms, (state.demand_term,))
            self.assertEqual(state.boundary_entries, ())
            self.assertEqual(
                _difference((state.demand_term,), state.terms), (),
            )

    def test_every_retained_state_replays_its_directional_invariant(self) -> None:
        root = self.grammar.root_terms
        for state in self.atlas.forward_states:
            self.assertEqual(
                _difference(state.terms, root), state.boundary_entries,
            )
            self.assertLessEqual(state.depth, MAX_DERIVATION_DEPTH)
            self.assertEqual(len(state.derivation), state.depth)
            self.assertLessEqual(
                _junction_component_count(state.derivation),
                MAX_JUNCTION_COMPONENTS,
            )
        for state in self.atlas.backward_states:
            self.assertIsNotNone(state.demand_term)
            self.assertEqual(
                _difference((state.demand_term,), state.terms),
                state.boundary_entries,
            )
            self.assertLessEqual(state.depth, MAX_DERIVATION_DEPTH)
            self.assertLessEqual(
                _junction_component_count(state.derivation),
                MAX_JUNCTION_COMPONENTS,
            )

    def test_boundary_buckets_do_not_erase_application_state(self) -> None:
        buckets = defaultdict(list)
        for state in self.atlas.forward_states:
            if state.depth:
                buckets[state.boundary_bucket].append(state)
        alternatives = next(
            rows for rows in buckets.values()
            if len({row.application_key for row in rows}) > 1
        )
        left = alternatives[0]
        right = next(row for row in alternatives
                     if row.application_key != left.application_key)
        self.assertEqual(left.boundary_bucket, right.boundary_bucket)
        self.assertNotEqual(left.application_key, right.application_key)
        self.assertNotEqual(left.terms, right.terms)

    def test_boundary_bucket_forgets_pair_partition_but_application_key_keeps_it(self) -> None:
        base = next(
            item for item in self.abstract.items if item.leaf_count == 2
        )
        goals = _goal_mask(base.goal_pairs)
        alternate_pairs = tuple(sorted((
            tuple(sorted((goals[0], goals[2]))),
            tuple(sorted((goals[1], goals[3]))),
        )))
        self.assertNotEqual(alternate_pairs, base.goal_pairs)
        alternate = replace(base, goal_pairs=alternate_pairs)
        self.assertEqual(base.boundary_bucket, alternate.boundary_bucket)
        self.assertNotEqual(base.application_key, alternate.application_key)

    def test_flattened_provenance_and_dag_cannot_be_mismatched(self) -> None:
        item = next(
            row for row in self.abstract.items if len(row.provenances) == 1
        )
        provenance = item.provenances[0]
        with self.assertRaisesRegex(
            Plan15ChartError, "does not match its derivation DAG"
        ):
            AbstractProvenance(
                ("0" * 64,) + provenance.terminal_multiset,
                provenance.derivation_dag,
            )

    def test_identity_and_goal_overlap_mutations_reach_their_gates(self) -> None:
        identity = next(
            state for state in self.atlas.backward_states
            if state.identity_root
        )
        with self.assertRaisesRegex(Plan15ChartError,
                                    "identity root is malformed"):
            replace(identity, boundary_entries=((0, 1),))
        with self.assertRaisesRegex(Plan15ChartError, "goal pairs overlap"):
            _canonical_pairs(((1, 2), (2, 3)))
        with self.assertRaisesRegex(Plan15ChartError,
                                    "direction is invalid"):
            replace(identity, direction="sideways")

    def test_absent_exact_source_cannot_be_applied(self) -> None:
        root = _root_state(self.grammar)
        production = next(
            row for row in self.grammar.relevant_productions
            if not set(row.required_terms) <= set(root.terms)
        )
        result, reason = _apply_forward(root, production, self.grammar)
        self.assertIsNone(result)
        self.assertEqual(reason, "required_exact_source_absent")

    def test_target_column_collision_reaches_context_gate(self) -> None:
        root = _root_state(self.grammar)
        root_columns = {column for column, _ in root.terms}
        production = next(
            row for row in self.grammar.relevant_productions
            if set(row.required_terms) <= set(root.terms)
            and any(column not in root_columns
                    for column, _ in row.produced_terms)
        )
        injected = next(
            term for term in production.produced_terms
            if term[0] not in root_columns
        )
        mutated = ChartState(
            "forward", tuple(sorted(root.terms + (injected,))),
            (), (), 0, 0, (), 0,
        )
        result, reason = _apply_forward(mutated, production, self.grammar)
        self.assertIsNone(result)
        self.assertEqual(reason, "target_column_collision")

    def test_resource_history_and_fixed_anchor_meet_guards_are_live(self) -> None:
        root = _root_state(self.grammar)
        root_columns = {column for column, _ in root.terms}
        production = next(
            row for row in self.grammar.relevant_productions
            if set(row.required_terms) <= set(root.terms)
            and any(column not in root_columns
                    for column, _ in row.produced_terms)
        )
        historical = next(
            column for column, _ in production.produced_terms
            if column not in root_columns
        )
        result, reason = _apply_forward(root, production, self.grammar)
        self.assertIsNotNone(result)
        self.assertEqual(reason, "applied")
        self.assertIn(historical, {column for column, _ in result.terms})
        self.assertIn(historical, result.resource_columns)
        with self.assertRaisesRegex(
            Plan15ChartError, "resource history does not replay"
        ):
            replace(result, resource_columns=())

        anchor_term = next(
            term for term in root.terms
            if term[0] in set(fixed_anchor().indices)
        )
        backward = ChartState(
            "backward", (anchor_term,), (), (), 0, 0, (), 0,
            anchor_term, True,
        )
        meets, checks, frontier, rejections = _compile_meets(
            self.grammar, (root,), (backward,), 1,
        )
        self.assertEqual(meets, ())
        self.assertEqual(checks, 0)
        self.assertIsNone(frontier)
        self.assertEqual(
            rejections["backward_frontier_consumes_fixed_anchor"], 1
        )

    def test_frontier_serializes_the_exact_first_unvisited_join(self) -> None:
        frontier = self.atlas.forward_frontier
        self.assertIsNotNone(frontier)
        data = frontier.to_data()
        self.assertEqual(data["reason"], "application_key_cap")
        self.assertEqual(data["first_state_id"], frontier.first_state_id)
        self.assertEqual(data["first_production_id"],
                         frontier.first_production_id)
        self.assertIsNotNone(data["first_production_id"])
        self.assertGreater(data["generated_joins"], 0)


if __name__ == "__main__":
    unittest.main()
