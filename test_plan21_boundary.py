#!/usr/bin/env python3
"""Complete exact boundary-fiber regressions for Plan 21."""

from collections import Counter
from dataclasses import replace
import unittest

from plan21_records import Plan21RecordError, side_boundary
from u3_plan21_boundary import (
    EXPECTED_TARGET_GOAL_PAIR, PRIMITIVE_GRAMMAR_ROW_ID,
    TARGET_GRAMMAR_ROW_ID, Plan21BoundaryError, compile_boundary_atlas,
)


class Plan21BoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.atlas = compile_boundary_atlas()

    def test_complete_populations_and_goal_context(self) -> None:
        atlas = self.atlas
        self.assertEqual(len(atlas.presentations), 8_946)
        self.assertEqual(len(atlas.boundary_classes), 531)
        self.assertEqual(len(atlas.target_presentations), 35)
        self.assertEqual(len(atlas.comparisons), 595)
        self.assertEqual(len(atlas.target_relative_comparisons), 34)
        self.assertEqual(
            Counter(row.kind for row in atlas.presentations),
            Counter({"primitive_open": 531,
                     "plan14_open_variant": 8_319,
                     "junction_transport": 96}),
        )
        self.assertEqual(
            Counter(row.goal_pair for row in atlas.target_presentations),
            Counter({EXPECTED_TARGET_GOAL_PAIR: 35}),
        )

    def test_all_literal_comparisons_replay(self) -> None:
        for row in self.atlas.comparisons:
            self.assertEqual(row.normal_form.boundary_entries, ())
            self.assertEqual(side_boundary(
                row.normal_form.required_terms,
                row.normal_form.produced_terms,
            ), ())

    def test_unique_primitive_one_source_hole_is_A_plus_m_to_T(self) -> None:
        holes = tuple(
            row for row in self.atlas.target_relative_comparisons
            if row.disposition == "one_source_hole"
        )
        self.assertEqual(len(holes), 1)
        row = holes[0]
        self.assertEqual(row.missing_required_terms[0][0], 61_213)
        self.assertEqual(
            tuple(term[0] for term in row.target_normal_form.required_terms),
            (61_213, 61_933),
        )
        self.assertEqual(
            tuple(term[0] for term in row.target_normal_form.produced_terms),
            (61_348,),
        )
        self.assertIn(TARGET_GRAMMAR_ROW_ID, {
            row.left_presentation_id, row.right_presentation_id,
        })
        self.assertIn(PRIMITIVE_GRAMMAR_ROW_ID, {
            row.left_presentation_id, row.right_presentation_id,
        })
        self.assertEqual(len(row.alias_operation_ids), 2)

    def test_signed_three_leaf_skeleton_is_complete_and_empty(self) -> None:
        census = self.atlas.signed_boundary_census
        self.assertEqual(census.scheduled_equation_count, 564_984)
        self.assertEqual(census.algebraic_solution_count, 0)
        self.assertEqual(census.solutions, ())

    def test_boundary_mutation_reaches_strict_record_gate(self) -> None:
        row = self.atlas.target_presentations[0]
        with self.assertRaises(Plan21RecordError):
            replace(row, boundary_entries=((0, 1),))


if __name__ == "__main__":
    unittest.main()
