#!/usr/bin/env python3
"""Focused hostile checks for Plan 20's seven interchange rows."""

from __future__ import annotations

from dataclasses import replace
import unittest

from plan20_records import (
    AcceptedEdgeRow, CandidateFamilyRow, CriticalPairRow, ExactEffectRow,
    InclusiveMicroclosureCursor, Plan20RecordError,
    RetainedMicroclosureRow, TiedComponentRow,
)
from u3_branch import stable_digest


def h(label: str) -> str:
    return stable_digest({"test": label})


class Plan20RecordTests(unittest.TestCase):
    def edge(self) -> AcceptedEdgeRow:
        return AcceptedEdgeRow(
            h("sf"), h("rf"), h("ss"), h("rs"), h("op"),
            "exact_relation", (h("t0"),), (h("t1"),), h("so"), h("ro"),
            2, 3, 28, 25, 28, h("boundary"), h("sd"), h("rd"),
            (h("entrance"),), (h("action"),), (h("proposal"),), True,
        )

    def effect(self) -> ExactEffectRow:
        source = (1,) * 729
        delta = (0,) * 10 + (1,) + (0,) * 718
        result = tuple(a + b for a, b in zip(source, delta))
        return ExactEffectRow(
            h("sf"), h("rf"), h("op"), source, delta, result,
            (10, 11), (11, 12), (10,), (), (), (), (10,), (12,),
            h("sflex"), h("rflex"), h("snon"), h("rnon"),
            25, 25, 26, 0, (), "none", True, True,
        )

    def test_edge_and_component_digests_bind_literal_ancestry(self) -> None:
        edge = self.edge()
        self.assertEqual(edge.to_data()["edge_id"], edge.edge_id)
        with self.assertRaisesRegex(Plan20RecordError, "stale"):
            replace(edge, source_future_id=h("forged-parent"))
        component = TiedComponentRow(
            (h("rf"),), (h("rs"),), tuple(sorted((h("a0"), h("a1")))),
            (h("a0"),), h("economy"), (h("economy-op"),), 1,
            tuple(sorted((h("sf"), h("rf")))), (edge.edge_id,),
            (h("sf"),), 3, h("dag"), h("vorbit"),
        )
        self.assertEqual(component.to_data()["component_id"],
                         component.component_id)
        with self.assertRaisesRegex(Plan20RecordError, "stale|DAG"):
            replace(component, dag_edge_ids=(h("invented"),))

    def test_effect_replays_every_cell_and_cannot_hide_damage(self) -> None:
        effect = self.effect()
        self.assertEqual(len(effect.to_data()["result_incidence"]), 729)
        self.assertEqual(effect.net_saving, 0)
        with self.assertRaisesRegex(Plan20RecordError, "729"):
            replace(effect, result_incidence=(1,) * 729)
        with self.assertRaisesRegex(Plan20RecordError, "hides"):
            replace(effect, damaged_cells=())

    def test_candidate_tier_and_scientific_order_are_derived(self) -> None:
        effect = self.effect()
        family = CandidateFamilyRow(
            0, (h("op"),), (h("component"),), (effect.effect_id,),
            0, 0, 17, 17, 0, 25, 26, (12,), (10,), 6,
        )
        self.assertEqual(family.selection_key[-1], family.family_id)
        self.assertEqual(family.to_data()["selection_key"],
                         list(family.selection_key))
        with self.assertRaisesRegex(Plan20RecordError, "tier"):
            replace(family, missing_source_count=1)
        with self.assertRaisesRegex(Plan20RecordError, "repair"):
            replace(family, repaired_cells=())

    def test_critical_pair_needs_one_exact_join(self) -> None:
        joined = h("joined")
        pair = CriticalPairRow(
            h("component"), h("family"), h("economy-edge"), h("repair"),
            "disjoint_commuting",
            ((h("economy"), h("repair")), (h("repair"), h("economy"))),
            (joined, joined), (), True, joined,
        )
        self.assertEqual(pair.to_data()["pair_id"], pair.pair_id)
        with self.assertRaisesRegex(Plan20RecordError, "join"):
            replace(pair, branch_result_future_ids=(joined, h("different")))

    def retained(self) -> RetainedMicroclosureRow:
        return RetainedMicroclosureRow(
            h("future"), h("state"), h("component"), h("family"), 1,
            (h("obligation"),), ("selected_product",), h("selected"),
            (h("closer"),), h("owners"), h("boundary"), h("anchor"),
            h("defect"), 25, 27, (h("provenance"),),
        )

    def test_continuation_identity_retains_use_and_obligations(self) -> None:
        row = self.retained()
        self.assertEqual(row.to_data()["continuation_id"], row.continuation_id)
        with self.assertRaisesRegex(Plan20RecordError, "stale|budget"):
            replace(row, companion_obligation_ids=())
        with self.assertRaisesRegex(Plan20RecordError, "budget"):
            replace(row, family_use_count=2)

    def cursor(self) -> InclusiveMicroclosureCursor:
        return InclusiveMicroclosureCursor(
            h("component"), h("family"), h("frontier"), h("retained"),
            h("schedule"), h("outcomes"), 7, 10,
            {"proposal_id": h("next"), "family_use_count": 1},
            1, (h("obligation"),), ("selected_product",),
            "retained_state_cap", 100, 10, 32, 2, 1, 10,
            tuple(sorted(h(f"state-{index}") for index in range(10))), True,
        )

    def test_cursor_is_inclusive_and_binds_nested_next_proposal(self) -> None:
        cursor = self.cursor()
        self.assertTrue(cursor.to_data()["cap_triggering_proposal_uncommitted"])
        cursor.next_proposal["family_use_count"] = 0
        with self.assertRaisesRegex(Plan20RecordError, "stale"):
            cursor.to_data()

    def test_cursor_rejects_committed_cap_trigger_and_changed_caps(self) -> None:
        cursor = self.cursor()
        with self.assertRaisesRegex(Plan20RecordError, "inclusive"):
            replace(cursor, cap_triggering_proposal_uncommitted=False,
                    cursor_id="")
        with self.assertRaisesRegex(Plan20RecordError, "caps"):
            replace(cursor, maximum_family_uses=2, cursor_id="")

    def test_boolean_cannot_coerce_to_family_use_count(self) -> None:
        with self.assertRaisesRegex(Plan20RecordError, "budget"):
            replace(self.retained(), family_use_count=True, row_id="",
                    continuation_id="")


if __name__ == "__main__":
    unittest.main()
