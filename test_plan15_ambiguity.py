"""Focused exact tests for Plan 15's same-boundary ambiguity atlas."""

from __future__ import annotations

from collections import Counter
import unittest

from u3_branch import stable_digest
from u3_plan15_ambiguity import (
    MAX_EXACT_AMBIGUITY_REPLAYS,
    AmbiguityContext,
    AmbiguityRelation,
    Plan15AmbiguityError,
    _difference,
    _relation_sides,
    _side_complexity,
    ambiguity_report,
    compile_ambiguities,
)


class Plan15AmbiguityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.atlas = compile_ambiguities()
        cls.report = ambiguity_report()

    def test_live_population_and_exact_replay_frontier(self) -> None:
        atlas = self.atlas
        self.assertEqual(atlas.exact_zero_replay_count,
                         MAX_EXACT_AMBIGUITY_REPLAYS)
        self.assertEqual(len(atlas.relations), 6_810)
        self.assertEqual(
            Counter(row.classification for row in atlas.relations),
            Counter({
                "novel_in_scope_relation": 6_806,
                "known_terminal_relation": 4,
            }),
        )
        self.assertIsNotNone(atlas.frontier)
        self.assertEqual(atlas.frontier["kind"],
                         "per_layer_exact_frontiers")
        self.assertFalse(atlas.complete)
        self.assertEqual(self.report["status"], "unknown_frontier")
        self.assertEqual(self.report["distinct_relation_count"], 6_810)
        self.assertEqual(self.report["derivation_context_count"], 27_309)
        self.assertEqual(
            self.report["duplicate_relation_derivation_count"], 20_499
        )

    def test_every_retained_ambiguity_is_a_nonempty_exact_zero_relation(self) -> None:
        self.assertEqual(
            len({row.relation_id for row in self.atlas.relations}),
            len(self.atlas.relations),
        )
        for row in self.atlas.relations:
            self.assertTrue(row.positive_terms)
            self.assertTrue(row.negative_terms)
            self.assertEqual(
                _difference(row.positive_terms, row.negative_terms), (),
            )
            self.assertGreaterEqual(row.weight, 3)
            self.assertGreaterEqual(len(row.contexts), 1)
            self.assertEqual(row.left_state_id,
                             row.contexts[0].left_state_id)
            self.assertEqual(row.right_state_id,
                             row.contexts[0].right_state_id)

    def test_only_strictly_decreasing_novel_relations_enter_feedback(self) -> None:
        atlas = self.atlas
        self.assertEqual(
            Counter(row.feedback_reason for row in atlas.relations),
            Counter({
                "new_demanded_endpoint": 642,
                "strict_complexity_reduction": 2_730,
                "report_only_no_well_founded_improvement": 3_438,
            }),
        )
        self.assertEqual(atlas.feedback_production_count, 3_368)
        self.assertEqual(atlas.feedback_application_checks, 301_266)
        self.assertEqual(atlas.demand_feedback_application_checks, 301_266)
        self.assertEqual(atlas.feedback_new_state_count, 0)
        self.assertEqual(atlas.feedback_reached_demand_count, 0)
        self.assertIsNotNone(atlas.feedback_frontier)
        self.assertEqual(
            atlas.feedback_frontier["reason"],
            "shared_production_join_cap_demand_feedback",
        )
        self.assertEqual(self.report["feedback_rounds_attempted"], 1)
        self.assertEqual(self.report["feedback_rounds_completed"], 0)
        self.assertEqual(self.report["feedback_status"],
                         "unknown_feedback_frontier")
        self.assertIsNone(atlas.first_demand_hit)
        self.assertFalse(self.report["generation_claimed"])
        self.assertFalse(self.report["confluence_claimed"])
        for relation in atlas.relations:
            if relation.feedback_reason == "strict_complexity_reduction":
                self.assertEqual(len(relation.feedback_orientations), 1)
                orientation = relation.feedback_orientations[0]
                required, produced = relation.oriented_sides()[
                    0 if orientation == 1 else 1
                ]
                self.assertGreater(
                    _side_complexity(required), _side_complexity(produced),
                )
            elif relation.feedback_reason == "new_demanded_endpoint":
                self.assertTrue(relation.feedback_orientations)
            else:
                self.assertEqual(relation.feedback_orientations, ())

    def test_relation_side_canonicalization_rejects_coherence_duplicate(self) -> None:
        term = (0, ((0, 1),))
        with self.assertRaisesRegex(
            Plan15AmbiguityError, "coherence/provenance"
        ):
            _relation_sides((term,), (term,))

    def test_duplicate_parse_association_reaches_context_gate(self) -> None:
        relation = self.atlas.relations[0]
        context = relation.contexts[0]
        with self.assertRaisesRegex(
            Plan15AmbiguityError, "empty or noncanonical"
        ):
            AmbiguityRelation(
                relation.relation_id,
                relation.positive_terms,
                relation.negative_terms,
                relation.left_state_id,
                relation.right_state_id,
                relation.classification,
                relation.feedback_reason,
                relation.feedback_orientations,
                (context, context),
            )

    def test_abstract_flattened_context_must_match_its_dag(self) -> None:
        with self.assertRaisesRegex(
            Plan15AmbiguityError, "does not match its DAG"
        ):
            AmbiguityContext(
                "0" * 64, "1" * 64, "abstract_parallel",
                ("2" * 64,), ("3" * 64,),
                ("terminal", "4" * 64),
                ("terminal", "3" * 64),
            )

    def test_nonzero_relation_mutation_reaches_constructor_gate(self) -> None:
        positive = ((0, ((0, 1),)),)
        negative = ((1, ((1, 1),)),)
        relation_id = stable_digest({"bad": "nonzero"})
        context = AmbiguityContext(
            "0" * 64, "1" * 64, "forward", (), (),
        )
        with self.assertRaisesRegex(Plan15AmbiguityError,
                                    "empty or nonzero"):
            AmbiguityRelation(
                relation_id, positive, negative, "left", "right",
                "novel_in_scope_relation",
                "report_only_no_well_founded_improvement",
                (),
                (context,),
            )

    def test_frontier_retains_the_first_unvisited_boundary_pair(self) -> None:
        frontier = self.atlas.frontier
        self.assertIsNotNone(frontier)
        self.assertEqual(frontier["kind"], "per_layer_exact_frontiers")
        for lane in ("coordinate", "abstract_parallel"):
            row = frontier[lane]
            self.assertEqual(row["reason"], "ambiguity_zero_replay_cap")
            self.assertEqual(len(row["boundary_bucket_sha256"]), 64)
            self.assertNotEqual(row["left_state_id"], row["right_state_id"])


if __name__ == "__main__":
    unittest.main()
