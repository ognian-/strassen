#!/usr/bin/env python3
"""Focused live regressions for Plan 24's operand/dependency atlas."""

from __future__ import annotations

from collections import Counter, defaultdict
import unittest

from plan17_records import term_sum
from plan22_records import full_witness_class_id
from plan24_fixture_data import (
    EXPECTED_SURVIVING_COOUTPUT_OCCURRENCE_COUNT,
    INVERSE_R1_CONSUMER_OPERATION_ID,
    NONINVERSE_R1_CONSUMER_OPERATION_IDS,
    PROTECTED_M_COLUMN,
)
from u3_plan24_evidence import producer_handoff_summary
from u3_plan24_interfaces import compile_suffix_interface_atlas


class Plan24InterfaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.atlas = compile_suffix_interface_atlas()

    def test_live_cartesian_surface_and_structural_inverse(self) -> None:
        atlas = self.atlas
        self.assertEqual(len(atlas.prefixes), 7)
        self.assertEqual(len(atlas.prefix_admissibilities), 7)
        self.assertEqual(len(atlas.consumer_operands), 3)
        self.assertEqual(len(atlas.chart_operands), 4)
        self.assertEqual(len(atlas.pair_cells), 12)
        self.assertEqual(
            tuple(row.operation_id for row in atlas.consumer_operands),
            NONINVERSE_R1_CONSUMER_OPERATION_IDS,
        )
        self.assertEqual(
            atlas.inverse_operand.operation_id,
            INVERSE_R1_CONSUMER_OPERATION_ID,
        )
        self.assertNotIn(
            atlas.inverse_operand.row_id,
            {row.consumer_row_id for row in atlas.pair_cells},
        )
        by_arm = {row.arm_id: row for row in atlas.prefixes}
        admissible = tuple(
            row for row in atlas.prefix_admissibilities
            if row.status == "admissible"
        )
        blocked = tuple(
            row for row in atlas.prefix_admissibilities
            if row.status == "context_blocked"
        )
        self.assertEqual(len(admissible), 6)
        self.assertEqual(len(blocked), 1)
        self.assertEqual(
            blocked[0].arm_id,
            "d54076d02ad6fc64f8a94426edd927ef498161ba52818afe4d3ac507125d30d6",
        )
        self.assertEqual(
            blocked[0].changed_protected_columns, (PROTECTED_M_COLUMN,),
        )
        self.assertEqual(
            blocked[0].reason, "protected_m_consumed_by_entrance",
        )
        self.assertFalse(any(
            row.witness.column == PROTECTED_M_COLUMN
            for row in by_arm[blocked[0].arm_id].live_occurrences
        ))

    def test_hole_stays_nonlive_and_prefix_replays_source_plus_hole(self) -> None:
        for prefix in self.atlas.prefixes:
            obligation = prefix.formal_obligation
            live_classes = Counter(
                full_witness_class_id(row.witness)
                for row in prefix.live_occurrences
            )
            self.assertEqual(live_classes[obligation.witness_class_id], 0)
            self.assertEqual(
                term_sum(tuple(row.witness for row in prefix.live_occurrences)),
                prefix.conditional_tensor_entries,
            )
            self.assertEqual(
                prefix.step_roles,
                ("formal_A_entrance", "direct_A_expansion"),
            )
        cooutputs = [
            tuple(row for row in prefix.live_occurrences
                  if row.origin == "arm_cooutput")
            for prefix in self.atlas.prefixes
        ]
        self.assertEqual(Counter(map(len, cooutputs)), Counter({1: 6, 0: 1}))
        self.assertEqual(
            self.atlas.surviving_cooutput_occurrence_count,
            EXPECTED_SURVIVING_COOUTPUT_OCCURRENCE_COUNT,
        )

    def test_raw_handoff_exposes_literal_source_and_seven_cut_rows(self) -> None:
        handoff = producer_handoff_summary(self.atlas)
        self.assertEqual(len(handoff["source_occurrences"]), 25)
        self.assertEqual(len(handoff["entrances"]), 7)
        self.assertEqual(handoff["prefix_admissibility_count"], 7)
        self.assertEqual(handoff["admissible_prefix_count"], 6)
        self.assertEqual(handoff["blocked_prefix_count"], 1)
        self.assertEqual(
            handoff["prefix_admissibilities"],
            [row.to_data() for row in self.atlas.prefix_admissibilities],
        )
        self.assertEqual(
            {
                (row["witness"]["term_sha256"], tuple(row["owners"]))
                for row in handoff["source_occurrences"]
            },
            {
                (row.witness.term_sha256, tuple(row.owners))
                for row in self.atlas.foundation.source_state.view.terms
            },
        )
        self.assertNotIn(
            "source:independent",
            {
                owner for row in handoff["source_occurrences"]
                for owner in row["owners"]
            },
        )
        self.assertEqual(
            {row["cut_id"] for row in handoff["entrances"]},
            {row.arm_id for row in self.atlas.prefixes},
        )
        source_ids = {
            row["source_occurrence_id"]
            for row in handoff["source_occurrences"]
        }
        for entrance in handoff["entrances"]:
            self.assertIn(
                entrance["missing_witness"], entrance["required_terms"],
            )
            self.assertEqual(
                {row["term_sha256"]
                 for row in entrance["visible_cooutput_terms"]},
                {row["term_sha256"] for row in entrance["produced_terms"]}
                - {entrance["a_plus_witness"]["term_sha256"]},
            )
            self.assertTrue(all(
                row["source_occurrence_id"] in source_ids
                for row in entrance["source_present"]
            ))

    def test_raw_handoff_retains_every_fixed_suffix_equation(self) -> None:
        handoff = producer_handoff_summary(self.atlas)
        expansion = handoff["expansion_equation"]
        self.assertEqual(
            expansion["operation_id"], self.atlas.expansion_operation_id,
        )
        self.assertEqual(len(expansion["required_terms"]), 1)
        self.assertEqual(len(expansion["produced_terms"]), 2)
        self.assertEqual(
            {row["operation_id"] for row in handoff["consumer_equations"]},
            {row.operation_id for row in self.atlas.consumer_operands},
        )
        self.assertEqual(
            handoff["inverse_equation"]["operation_id"],
            self.atlas.inverse_operand.operation_id,
        )
        self.assertEqual(
            handoff["inverse_equation"]["required_terms"],
            [row.to_data()
             for row in self.atlas.inverse_operand.required_terms],
        )
        self.assertEqual(
            handoff["inverse_equation"]["produced_terms"],
            [row.to_data()
             for row in self.atlas.inverse_operand.produced_terms],
        )
        self.assertEqual(
            {row["operation_id"] for row in handoff["chart_equations"]},
            {row.operation_id for row in self.atlas.chart_operands},
        )
        for evidence, operand in zip(
            handoff["consumer_equations"],
            sorted(self.atlas.consumer_operands,
                   key=lambda row: row.operation_id),
            strict=True,
        ):
            self.assertEqual(
                evidence["required_terms"],
                [row.to_data() for row in operand.required_terms],
            )
            self.assertEqual(
                evidence["produced_terms"],
                [row.to_data() for row in operand.produced_terms],
            )
            self.assertEqual(
                evidence["provenance_ids"], list(operand.provenance_ids),
            )
        for evidence, operand in zip(
            handoff["chart_equations"],
            sorted(self.atlas.chart_operands,
                   key=lambda row: row.operation_id),
            strict=True,
        ):
            self.assertEqual(
                evidence["required_terms"],
                [row.to_data() for row in operand.required_terms],
            )
            self.assertEqual(
                evidence["produced_terms"],
                [row.to_data() for row in operand.produced_terms],
            )
            self.assertEqual(
                evidence["provenance_ids"], list(operand.provenance_ids),
            )

    def test_chart_leaves_are_resources_not_tensor_endpoints(self) -> None:
        for chart in self.atlas.chart_operands:
            context = chart.chart_resources
            self.assertIsNotNone(context)
            assert context is not None
            self.assertEqual(context.transaction_status, "available")
            self.assertEqual(len(context.leaves), 2)
            self.assertEqual(len(context.resource_ids), 2)
            tensor_ids = {
                row.term_sha256
                for row in chart.required_terms + chart.produced_terms
            }
            self.assertTrue(all(
                resource not in tensor_ids for resource in context.resource_ids
            ))

    def test_clean_full_context_replays_three_companion_strata(self) -> None:
        """Guard against replacing the clean prefix by bare ``{X,R1}``."""

        cells_by_consumer: defaultdict[str, list[object]] = defaultdict(list)
        for cell in self.atlas.pair_cells:
            cells_by_consumer[cell.consumer_row_id].append(cell)
            self.assertEqual(cell.forced_order, "X_then_R")
            self.assertEqual(len(cell.baseline_r_then_x_missing), 1)
            self.assertEqual(len(cell.baseline_x_then_r_missing), 1)
        self.assertEqual(len(cells_by_consumer), 3)
        companion_classes = set()
        for cells in cells_by_consumer.values():
            signatures = {
                tuple(full_witness_class_id(row)
                      for row in cell.baseline_r_then_x_missing)
                for cell in cells
            }
            self.assertEqual(len(cells), 4)
            self.assertEqual(len(signatures), 1)
            companion_classes.add(next(iter(signatures)))
        self.assertEqual(len(companion_classes), 3)


if __name__ == "__main__":
    unittest.main()
