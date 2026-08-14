#!/usr/bin/env python3
"""Bounded J/C/B schedule, owner-state, and inclusive-cursor tests."""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from types import SimpleNamespace
import unittest

from u3_plan22_context import compile_context_foundation
from u3_plan22_search import (
    MAX_PROPOSALS, MAX_RETAINED_STATES, Plan22SearchError, RouteCursor,
    RouteProposal, _cut_score, closed_target_state, compile_route_campaign,
)


class Plan22SearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.foundation = compile_context_foundation()
        cls.result = compile_route_campaign(cls.foundation)

    def test_foundation_binds_only_the_small_inherited_surfaces(self) -> None:
        foundation = self.foundation
        self.assertEqual(len(foundation.one_hole_x_items), 4)
        self.assertEqual(len(foundation.two_hole_items), 27)
        self.assertEqual(len(foundation.macro_paths), 2)
        self.assertEqual(
            len(foundation.action_census.rows), 512,
        )
        self.assertFalse(foundation.action_census.full_port_lifts)
        self.assertEqual(foundation.source_state.weight, 25)
        self.assertEqual(len(foundation.source_state.view.profile.
                             incidence_multiplicities), 729)

    def test_schedule_contains_only_declared_J_C_B_templates_and_caps(self) -> None:
        result = self.result
        self.assertLessEqual(len(result.proposals), MAX_PROPOSALS)
        self.assertTrue(result.proposals)
        # The completed joint-port slice is empty, so J has no concrete join.
        self.assertNotIn("J", {row.template for row in result.proposals})
        self.assertTrue({row.template for row in result.proposals}
                        <= {"B", "C"})
        for row in result.proposals:
            self.assertLessEqual(len(row.context_operation_ids), 2)
            self.assertLessEqual(len(row.macro_operation_ids), 2)
            self.assertIn(row.chart_kind,
                          {"one_hole_X", "bypass"})
        self.assertLessEqual(len(result.retained_states),
                             MAX_RETAINED_STATES)
        self.assertTrue(all(row.peak_weight <= 32
                            for row in result.replays))

    def test_joint_T_R2_supplier_is_one_context_operation(self) -> None:
        atlas = self.foundation.interface_atlas
        t_ids = {row.operation_id for row in atlas.t_minus_producers}
        r2_ids = {row.operation_id for row in atlas.clean_r2_suppliers}
        joint_ids = t_ids & r2_ids
        joint = tuple(
            row for row in self.result.proposals
            if row.template == "B"
            and set(row.context_operation_ids) <= joint_ids
        )
        self.assertTrue(joint_ids)
        self.assertTrue(joint)
        self.assertTrue(all(
            len(row.context_operation_ids) == 1
            and row.context_order == (0,)
            for row in joint
        ))
        replay_by_id = {row.proposal_id: row for row in self.result.replays}
        controls = tuple(replay_by_id[row.proposal_id] for row in joint)
        self.assertTrue(all(
            row.reason == "joint_supplier_requires_X_control"
            and row.failed_stage == "bypass_X_dependency_control"
            and not row.transitions
            for row in controls
        ))
        self.assertEqual(
            self.result.to_data()[
                "known_one_hole_inverse_padding_alias_count"
            ],
            0,
        )
        self.assertEqual(
            self.result.to_data()[
                "joint_supplier_X_dependent_control_count"
            ],
            len(controls),
        )

    def test_complete_replay_never_accepts_live_R1_at_repair(self) -> None:
        result = self.result
        self.assertTrue(result.complete)
        self.assertIsNone(result.cursor)
        self.assertEqual(result.processed_proposal_ids,
                         tuple(row.proposal_id for row in result.proposals))
        self.assertFalse(any(
            row.final_state is not None
            and any(term.witness.column == 61_843
                    for term in row.final_state.view.terms)
            and row.strict_old_v_repair
            for row in result.replays
        ))
        data = result.to_data(include_rows=False)
        self.assertFalse(data["raw_open_presentation_promoted"])
        self.assertFalse(data["termkey_only_match_promoted"])
        self.assertFalse(data["live_R1_at_repair_accepted"])
        self.assertEqual(data["strict_repair_count"],
                         data["strict_old_V_repair_count"])
        self.assertEqual(data["maximum_context_operations"], 2)
        self.assertEqual(data["maximum_peak_weight"], 32)

    def test_tensor_equal_macro_paths_remain_distinct_proposals(self) -> None:
        macro_rows = tuple(row for row in self.result.proposals
                           if row.entrance_kind == "T_m_macro")
        self.assertTrue(macro_rows)
        path_ids = {row.macro_path_id for row in macro_rows}
        self.assertEqual(path_ids, {
            row.path_id for row in self.foundation.macro_paths
        })
        self.assertEqual(len({row.proposal_id for row in macro_rows}),
                         len(macro_rows))
        state_rows = self.result.retained_states
        self.assertEqual(len({row.state_key_id for row in state_rows}),
                         len(state_rows))

    def test_inclusive_first_unvisited_cursor_resumes_to_one_shot(self) -> None:
        capped = compile_route_campaign(
            self.foundation, maximum_proposals=0,
        )
        self.assertFalse(capped.complete)
        self.assertEqual(capped.cursor.stop_reason, "maximum_proposals")
        self.assertEqual(capped.cursor.next_proposal_index, 0)
        self.assertEqual(capped.cursor.next_proposal_id,
                         self.result.proposals[0].proposal_id)

        repeated = compile_route_campaign(
            self.foundation, maximum_proposals=0,
            resume_cursor=capped.cursor,
        )
        self.assertEqual(repeated.cursor, capped.cursor)
        resumed = compile_route_campaign(
            self.foundation, resume_cursor=capped.cursor,
        )
        self.assertTrue(resumed.complete)
        self.assertEqual(resumed.campaign_id, self.result.campaign_id)

        forged = RouteCursor.create(
            "0" * 64, capped.cursor.schedule_sha256, 0,
            self.result.proposals[0], (), (),
            maximum_proposals=0,
            maximum_retained_states=capped.cursor.maximum_retained_states,
            maximum_context_operations=(
                capped.cursor.maximum_context_operations
            ),
            maximum_peak_weight=capped.cursor.maximum_peak_weight,
            stop_reason="maximum_proposals",
        )
        with self.assertRaisesRegex(Plan22SearchError, "inclusive cursor"):
            compile_route_campaign(
                self.foundation, resume_cursor=forged,
            )
        with self.assertRaisesRegex(Plan22SearchError, "inclusive route cursor"):
            replace(capped.cursor, maximum_proposals=-1, cursor_id="forged")
        with self.assertRaisesRegex(Plan22SearchError, "inclusive route cursor"):
            RouteCursor.create(
                capped.cursor.foundation_id,
                capped.cursor.schedule_sha256, 0,
                self.result.proposals[0], (), (), maximum_proposals=-1,
                maximum_retained_states=-1,
                maximum_context_operations=0, maximum_peak_weight=0,
                stop_reason="maximum_proposals",
            )

    def test_proposals_bind_each_template_to_its_typed_shape(self) -> None:
        source = self.result.proposals[0]
        with self.assertRaisesRegex(Plan22SearchError, "route proposal"):
            RouteProposal.create(
                template="B", entrance_kind="direct_A",
                context_operation_ids=source.context_operation_ids,
                context_order=source.context_order,
                macro_path_id=source.macro_path_id,
                macro_operation_ids=source.macro_operation_ids,
                chart_item_id=source.chart_item_id, chart_kind="joint",
                chart_resource_ids=source.chart_resource_ids,
            )

    def test_action_controls_do_not_authorize_decision_F(self) -> None:
        if self.foundation.action_census.minimum_damage_rows:
            self.assertFalse(
                self.foundation.action_census.
                minimum_damage_authorizes_synthesis
            )
            self.assertNotEqual(
                self.result.decision, "F_minimum_full_action_damage_cut",
            )
        self.assertEqual(
            self.result.to_data()["selected_cut"]["kind"],
            self.result.selected_cut_kind,
        )

    def test_negative_cut_ranking_retains_scientific_ties(self) -> None:
        cuts = tuple(
            row for row in self.result.replays
            if row.missing_required_witness_ids
        )
        if not cuts:
            self.skipTest("completed campaign has a positive repair")
        score = min(_cut_score(self.foundation, row) for row in cuts)
        tied = tuple(row for row in cuts
                     if _cut_score(self.foundation, row) == score)
        priority = {"C": 0, "J": 0, "B": 1}
        selected = min(tied, key=lambda row: (
            priority[row.template], row.replay_id,
        ))
        self.assertEqual(self.result.selected_cut_score, score)
        self.assertEqual(
            self.result.selected_cut_tied_proposal_ids,
            tuple(sorted(row.proposal_id for row in tied)),
        )
        self.assertEqual(self.result.selected_cut_proposal_id,
                         selected.proposal_id)
        data = self.result.to_data()
        self.assertEqual(
            data["selected_cut"]["scientific_tie_count"], len(tied),
        )
        self.assertEqual(len(data["selected_cut"]["score_coordinates"]),
                         len(score))
        groups = data["co_minimal_literal_cuts"]
        self.assertEqual(len(groups), 17)
        self.assertEqual(data["co_minimal_literal_cut_embedding_count"], 20)
        self.assertEqual(
            {kind: sum(row["kind"] == kind for row in groups)
             for kind in {
                 "A_plus_entrance", "T_minus_entrance",
                 "clean_R2_plus_supplier",
             }},
            {
                "A_plus_entrance": 7,
                "T_minus_entrance": 2,
                "clean_R2_plus_supplier": 8,
            },
        )
        self.assertEqual(
            {(template, entrance): sum(
                row.template == template and row.entrance_kind == entrance
                for row in tied
            ) for template, entrance in {
                ("C", "direct_A"), ("C", "T_m_macro"),
                ("B", "T_R2_bypass"),
            }},
            {
                ("C", "direct_A"): 112,
                ("C", "T_m_macro"): 64,
                ("B", "T_R2_bypass"): 62,
            },
        )
        self.assertIn(
            self.result.selected_cut_proposal_id,
            next(row for row in groups
                 if row["cut_id"]
                 == data["selected_cut"]["cut_id"])["proposal_ids"],
        )

    def test_V_empty_is_not_a_closed_target_shortcut(self) -> None:
        residuals = (Fraction(1),) + (Fraction(0),) * 728
        hostile_profile = SimpleNamespace(
            v_cells=(), u_c_cells=(), u0_cells=(), u1_cells=(),
            nonlinear_residuals=residuals,
        )
        hostile = SimpleNamespace(view=SimpleNamespace(
            profile=hostile_profile, boundary_entries=(), terms=(),
        ))
        self.assertFalse(closed_target_state(hostile))

        hostile_profile = SimpleNamespace(
            v_cells=(), u_c_cells=(), u0_cells=(0,), u1_cells=(),
            nonlinear_residuals=residuals,
        )
        hostile = SimpleNamespace(view=SimpleNamespace(
            profile=hostile_profile, boundary_entries=(), terms=(),
        ))
        self.assertFalse(closed_target_state(hostile))


if __name__ == "__main__":
    unittest.main()
