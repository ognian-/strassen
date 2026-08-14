#!/usr/bin/env python3
"""Focused regressions for Plan 22's finite diagonal action census."""

from __future__ import annotations

from collections import Counter
import unittest

from u3_plan22_actions import (
    DiagonalSandwichAction,
    action_census_report,
    compile_action_census,
    transform_witness,
)
from u3_plan21_grammar import compile_named_bindings, witness_class


class Plan22ActionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.census = compile_action_census()

    def test_raw_and_canonical_action_quotients_are_complete(self) -> None:
        census = self.census
        self.assertEqual(census.raw_action_count, 512)
        self.assertEqual(census.canonical_factor_map_count, 256)
        self.assertEqual(census.canonical_witness_action_count, 64)
        factor_multiplicities = Counter(
            row.action.factor_map_id for row in census.rows
        )
        self.assertEqual(len(factor_multiplicities), 256)
        self.assertEqual(set(factor_multiplicities.values()), {2})
        self.assertEqual(
            set(Counter(row.action.tensor_action_id
                        for row in census.rows).values()),
            {8},
        )

    def test_every_raw_action_replays_target_defect_and_repair(self) -> None:
        census = self.census
        self.assertTrue(all(row.target_preserved for row in census.rows))
        self.assertTrue(all(row.defect_cell_sets_fixed for row in census.rows))
        self.assertTrue(all(row.defect_trace_covariant for row in census.rows))
        self.assertTrue(all(row.repair_equation_replayed
                            for row in census.rows))
        self.assertTrue(all(len(row.source_images) == 25
                            and len(row.k4_images) == 12
                            for row in census.rows))

    def test_evident_middle_switch_is_complete_context_negative(self) -> None:
        row = self.census.evident_negative_control
        self.assertEqual(row.action.p_signs, (-1, 1, 1))
        self.assertEqual(row.action.q_signs, (1, 1, 1))
        self.assertEqual(row.action.r_signs, (-1, 1, 1))
        self.assertTrue(row.desired_middle_switch)
        self.assertFalse(row.full_k4_switch)
        self.assertFalse(row.full_port_lift)
        self.assertEqual(row.classification, "incompatible")
        self.assertEqual(row.source_changed_columns, (
            874, 8606, 18414, 22684, 24852,
            39825, 60780, 68217, 73338, 73742,
        ))
        self.assertEqual(len(row.anchor_changed_columns), 7)
        self.assertEqual(
            row.anchor_changed_columns,
            tuple(sorted(row.anchor_changed_columns)),
        )

    def test_middle_support_match_never_authorizes_a_lift(self) -> None:
        census = self.census
        self.assertEqual(len(census.desired_middle_switch_rows), 128)
        self.assertFalse(census.full_k4_switch_rows)
        self.assertFalse(census.full_port_lifts)
        self.assertFalse(census.relative_lifts)
        self.assertEqual(len(census.port_stabilizer_rows), 16)
        self.assertEqual(census.classification_histogram, {
            "incompatible": 512,
        })
        self.assertFalse(census.minimum_damage_authorizes_synthesis)
        self.assertEqual(len(census.minimum_damage_rows), 16)
        self.assertTrue(all(row.desired_middle_switch
                            and not row.full_k4_switch
                            for row in census.minimum_damage_rows))
        self.assertTrue(all(row.source_changed_columns == (61_933,)
                            and not row.outside_k4_changed_columns
                            and not row.anchor_changed_columns
                            and not row.boundary_fixed
                            and not row.repair_fixed
                            for row in census.minimum_damage_rows))

    def test_complete_source_and_anchor_damage_histograms_are_stable(self) -> None:
        self.assertEqual(self.census.source_changed_count_histogram, {
            0: 16, 1: 16, 4: 16, 5: 32, 6: 16, 8: 16,
            9: 80, 10: 80, 11: 128, 12: 112,
        })
        self.assertEqual(self.census.anchor_changed_count_histogram, {
            0: 64, 5: 192, 6: 64, 7: 192,
        })

    def test_literal_factor_formula_is_not_a_middle_only_relabel(self) -> None:
        row = self.census.evident_negative_control
        bindings = compile_named_bindings()
        image = transform_witness(bindings.m, row.action)
        self.assertEqual(witness_class(image), witness_class(bindings.m))
        # A raw gauge change with the same tensor action remains a distinct
        # raw triple but is identified by the exact tensor-action quotient.
        gauge = DiagonalSandwichAction.create(
            0, (1, -1, -1), (1, 1, 1), (-1, 1, 1),
        )
        self.assertNotEqual(gauge.action_id, row.action.action_id)
        self.assertNotEqual(gauge.factor_map_id, row.action.factor_map_id)
        self.assertEqual(gauge.tensor_action_id, row.action.tensor_action_id)

    def test_compact_report_binds_but_does_not_embed_512_literal_rows(self) -> None:
        report = action_census_report()
        self.assertEqual(report["raw_action_count"], 512)
        self.assertEqual(report["rows"], [])
        self.assertFalse(
            report["middle_support_switch_authorizes_coordinate_action"]
        )
        self.assertEqual(report["census_id"], self.census.census_id)
        self.assertEqual(len(report["report_sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
