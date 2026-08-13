"""Independent contract tests for Plan 15's exact relevance grammar.

The expensive targeted-signing census is compiled once for this test class.
The closure checks below are deliberately reconstructed from literal
production endpoints instead of trusting the producer's aggregate counts.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
import unittest

from plan14_records import add_sparse
from plan6_fixtures import block26_u3_fixture
from u3_plan14_atoms import ExactPresentationTerm
from u3_plan15_grammar import (
    MAX_FIXED_POINT_DEPTH,
    GrammarProduction,
    Plan15GrammarError,
    actual_term_key,
    literal_term_key,
    compile_grammar,
    grammar_report,
)


class Plan15GrammarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.grammar = compile_grammar()
        cls.report = grammar_report()

    def test_live_population_and_completion_contract(self) -> None:
        report = self.report
        self.assertEqual(report["status"], "complete_bounded_fixed_point")
        self.assertEqual(report["maximum_fixed_point_depth"], 4)
        self.assertEqual(report["production_count"], 29_682)
        self.assertEqual(report["relevant_production_count"], 3_058)
        self.assertEqual(report["root_exact_term_count"], 26)
        self.assertEqual(report["demanded_exact_term_count"], 96)
        self.assertEqual(report["structurally_reachable_demand_count"], 30)
        self.assertEqual(report["structurally_unreachable_demand_count"], 66)
        self.assertFalse(report["all_demands_structurally_unreachable"])
        self.assertEqual(
            report["early_stop_authority"],
            "context_sensitive_chart_required",
        )
        self.assertEqual(report["direct_entry_count"], 0)
        self.assertTrue(report["direct_entry_census_complete"])
        self.assertEqual(len(self.grammar.forward_layers),
                         MAX_FIXED_POINT_DEPTH)
        self.assertEqual(len(self.grammar.backward_layers),
                         MAX_FIXED_POINT_DEPTH)

    def test_root_retains_literal_block26_global_coefficients(self) -> None:
        fixture = block26_u3_fixture()
        expected = tuple(sorted(
            literal_term_key(ExactPresentationTerm.from_factors(
                1, column, term.factors,
            ))
            for column, term in zip(
                fixture.indices, fixture.decomposition.terms,
            )
        ))
        self.assertEqual(self.grammar.root_terms, expected)
        self.assertEqual(sum(
            next(iter(entries))[1] < 0 for _, entries in expected
        ), 3)
        root_sum = add_sparse(*(entries for _, entries in expected))
        self.assertEqual(len(root_sum), 27)
        self.assertEqual({coefficient for _, coefficient in root_sum}, {1})

    def test_every_production_replays_literal_exact_data(self) -> None:
        kinds = Counter()
        for production in self.grammar.productions:
            kinds[production.kind] += 1
            self.assertEqual(
                add_sparse(*(term.signed_entries
                             for term in production.terms)),
                production.boundary_entries,
            )
            self.assertTrue(production.required_terms)
            self.assertTrue(production.produced_terms)
            self.assertEqual(
                production.required_terms,
                tuple(sorted(
                    actual_term_key(term) for term in production.terms
                    if term.presentation_sign == -1
                )),
            )
            self.assertEqual(
                production.produced_terms,
                tuple(sorted(
                    actual_term_key(term) for term in production.terms
                    if term.presentation_sign == 1
                )),
            )
            if production.kind == "targeted_zero_relation":
                self.assertEqual(production.boundary_entries, ())
                self.assertIsNone(production.goal_pair)
                self.assertEqual(production.molecule_leaf_count, 0)
            else:
                self.assertIsNotNone(production.goal_pair)
                self.assertEqual(production.molecule_leaf_count, 1)
        self.assertEqual(set(kinds), {
            "primitive_open",
            "plan14_open_variant",
            "junction_transport",
            "targeted_zero_relation",
        })

    def test_bounded_endpoint_closure_is_reconstructed_independently(self) -> None:
        productions = self.grammar.productions

        forward_seen = set(self.grammar.root_terms)
        for recorded_layer in self.grammar.forward_layers:
            expected = {
                term
                for production in productions
                if set(production.required_terms) <= forward_seen
                for term in production.produced_terms
                if term not in forward_seen
            }
            self.assertEqual(set(recorded_layer), expected)
            self.assertEqual(len(recorded_layer), len(set(recorded_layer)))
            self.assertTrue(set(recorded_layer).isdisjoint(forward_seen))
            forward_seen.update(recorded_layer)

        backward_seen = set(self.grammar.demanded_terms)
        for recorded_layer in self.grammar.backward_layers:
            expected = {
                term
                for production in productions
                if set(production.produced_terms) & backward_seen
                for term in production.required_terms
                if term not in backward_seen
            }
            self.assertEqual(set(recorded_layer), expected)
            self.assertEqual(len(recorded_layer), len(set(recorded_layer)))
            self.assertTrue(set(recorded_layer).isdisjoint(backward_seen))
            backward_seen.update(recorded_layer)

        reached = tuple(sorted(
            set(self.grammar.demanded_terms) & forward_seen
        ))
        self.assertEqual(reached,
                         self.grammar.structurally_reachable_demands)

        expected_relevant = tuple(sorted(
            production.production_id
            for production in productions
            if set(production.required_terms) <= forward_seen
            and bool(set(production.produced_terms) & backward_seen)
        ))
        self.assertEqual(expected_relevant,
                         self.grammar.relevant_production_ids)

    def test_relevance_is_conservative_not_context_authority(self) -> None:
        relevant = self.grammar.relevant_productions
        self.assertEqual(len(relevant), 3_058)
        self.assertEqual(
            tuple(row.production_id for row in relevant),
            tuple(row.production_id for row in self.grammar.productions
                  if row.production_id
                  in set(self.grammar.relevant_production_ids)),
        )
        self.assertFalse(self.report["chart_applicability_claimed"])
        self.assertEqual(
            self.report["early_stop_authority"],
            "context_sensitive_chart_required",
        )

    def test_support_only_and_bulk_pair_graph_are_not_productions(self) -> None:
        self.assertFalse(self.report["bulk_plan14_pair_graph_loaded"])
        self.assertFalse(self.report["support_only_production_used"])
        self.assertNotIn("support_only", {
            row.kind for row in self.grammar.productions
        })
        self.assertNotIn("compatible_pair", {
            row.kind for row in self.grammar.productions
        })
        self.assertNotEqual(len(self.grammar.productions), 283_433)

    def test_malformed_productions_reach_inner_validation_gates(self) -> None:
        primitive = next(
            row for row in self.grammar.productions
            if row.kind == "primitive_open"
        )

        with self.assertRaisesRegex(
            Plan15GrammarError, "does not replay its boundary"
        ):
            replace(primitive, boundary_entries=())

        flipped = tuple(sorted((
            primitive.terms[0].with_presentation_sign(
                -primitive.terms[0].presentation_sign
            ),
            *primitive.terms[1:],
        ), key=lambda row: row.canonical_key))
        with self.assertRaises(Plan15GrammarError):
            replace(primitive, terms=flipped)

        with self.assertRaisesRegex(Plan15GrammarError, "unknown kind"):
            replace(primitive, kind="support_only")

        with self.assertRaisesRegex(Plan15GrammarError, "lacks provenance"):
            replace(primitive, provenance_ids=())

        with self.assertRaisesRegex(
            Plan15GrammarError, "goal/leaf binding is malformed"
        ):
            replace(primitive, goal_pair=None)

        with self.assertRaisesRegex(Plan15GrammarError, "ID is malformed"):
            GrammarProduction(
                "not-a-digest", primitive.kind, primitive.terms,
                primitive.boundary_entries, primitive.goal_pair,
                primitive.molecule_leaf_count, primitive.provenance_ids,
            )


if __name__ == "__main__":
    unittest.main()
