#!/usr/bin/env python3
"""Focused exact-edge and tied-frontier tests for Plan 20."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
import unittest
from unittest.mock import patch

from plan20_fixture_data import (
    BEST_CORE_ID, BEST_ECONOMY_OPERATION_ID, BEST_PERSISTENT_V_CELLS,
    BEST_SEED_COLUMNS, FIXTURE_SHA256, component_fixture,
)
from u3_branch import stable_digest
from u3_plan20_component import (
    Plan20ComponentError, accepted_edge_records, compile_component_campaign,
    replay_best_core, replay_recipe, reverse_minimum_depth_dag,
)


class Plan20ComponentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.fixture = component_fixture()
        cls.local = replay_best_core()
        cls.campaign = compile_component_campaign()

    def test_fixture_binds_complete_local_and_global_universes(self) -> None:
        self.assertEqual(stable_digest(self.fixture), FIXTURE_SHA256)
        self.assertEqual(len(self.fixture["local_entrances"]), 32)
        self.assertEqual(len(self.fixture["t25"]), 288)
        self.assertEqual(len(self.fixture["global_dags"]), 288)
        self.assertEqual(len(self.fixture["local_search_rows"]), 32)
        global_component = self.fixture["global_component"]
        self.assertEqual(len(global_component["state_recipes"]), 864)
        self.assertEqual(len(global_component["accepted_edges"]), 576)
        self.assertEqual(len(global_component["endpoint_future_ids"]), 288)

    def test_every_compact_recipe_replays_literal_ids_and_defect(self) -> None:
        first = self.fixture["t25"][0]
        state = replay_recipe(first)
        self.assertEqual(state.future_id, first["future"])
        self.assertEqual(len(state.terms), 25)
        self.assertEqual(
            (len(state.defect.v_cells), len(state.defect.u0_cells),
             len(state.defect.u1_cells)),
            (18, 18, 0),
        )

    def test_mutated_recipe_operation_is_rejected(self) -> None:
        forged = deepcopy(self.fixture["local_entrances"][0])
        forged["steps"][-1][1][0] = "0" * 64
        with self.assertRaises((Plan20ComponentError, ValueError)):
            replay_recipe(forged)

    def test_local_replay_records_edges_not_merged_labels(self) -> None:
        self.assertEqual(len(self.local.entrances), 32)
        self.assertEqual(len(self.local.retained_states), 352)
        self.assertEqual(self.local.indexed_attempt_count, 2_992)
        self.assertEqual(len(self.local.accepted_edges), 656)
        self.assertEqual(sum(row.duplicate_future
                             for row in self.local.accepted_edges), 336)
        self.assertEqual(sum(len(row.terms) == 25
                             for row in self.local.retained_states), 4)
        self.assertTrue(any(row.duplicate_future
                            for row in self.local.accepted_edges))

    def test_published_economy_edge_is_one_literal_4_to_1_edge(self) -> None:
        rows = [row for row in self.local.accepted_edges
                if row.proposal_id == BEST_ECONOMY_OPERATION_ID]
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual((len(row.required_terms), len(row.produced_terms)),
                         (4, 1))
        self.assertEqual((row.source_weight, row.result_weight), (28, 25))
        self.assertEqual((row.source_defect, row.result_defect),
                         ((18, 18, 0), (18, 18, 0)))

    def test_rich_edges_project_to_strict_shared_records(self) -> None:
        rows = accepted_edge_records(self.local)
        self.assertEqual(len(rows), 656)
        self.assertEqual(len({row.edge_id for row in rows}), 656)
        self.assertEqual(sum(row.new_state for row in rows), 320)
        self.assertTrue(all(row.to_data()["operation_kind"]
                            == "exact_relation" for row in rows))

    def test_all_minimum_depth_parents_are_kept(self) -> None:
        ties = sorted((row for row in self.local.retained_states
                       if len(row.terms) == 25), key=lambda row: row.future_id)
        state_by_future = {
            row.future_id: row for row in self.local.retained_states
        }
        for state in ties:
            dag = reverse_minimum_depth_dag(self.local, state.future_id)
            self.assertIn(state.future_id, dag.vertex_future_ids)
            expected_edges = set()
            pending = [state.future_id]
            seen = set()
            while pending:
                target = pending.pop()
                if target in seen:
                    continue
                seen.add(target)
                depth = state_by_future[target].relation_depth
                if depth == 1:
                    continue
                parents = [
                    row for row in self.local.accepted_edges
                    if row.result_future_id == target
                    and row.source_depth == depth - 1
                ]
                self.assertTrue(parents)
                expected_edges.update(row.edge_id for row in parents)
                pending.extend(row.source_future_id for row in parents)
            self.assertEqual(set(dag.edge_ids), expected_edges)
            self.assertEqual(set(dag.vertex_future_ids), seen)

    def test_omitting_all_parents_of_a_live_vertex_is_detected(self) -> None:
        endpoint = min(row.future_id for row in self.local.retained_states
                       if len(row.terms) == 25)
        dag = reverse_minimum_depth_dag(self.local, endpoint)
        terminal_edges = {row.edge_id for row in self.local.accepted_edges
                          if row.result_future_id == endpoint}
        forged = replace(
            self.local,
            accepted_edges=tuple(row for row in self.local.accepted_edges
                                 if row.edge_id not in terminal_edges),
        )
        with self.assertRaisesRegex(Plan20ComponentError, "orphan"):
            reverse_minimum_depth_dag(forged, endpoint)
        self.assertTrue(terminal_edges <= set(dag.edge_ids))

    def test_complete_tied_frontier_and_best_core_regressions(self) -> None:
        rows = self.campaign.tied_endpoints
        self.assertEqual(len(rows), 288)
        self.assertEqual(len({row.state.future_id for row in rows}), 288)
        local = [row for row in rows if row.state.core_id == BEST_CORE_ID]
        self.assertEqual(len(local), 4)
        self.assertEqual({row.state.root_seed_columns for row in local},
                         {BEST_SEED_COLUMNS})
        self.assertEqual({tuple(row.state.defect.v_cells) for row in local},
                         {BEST_PERSISTENT_V_CELLS})

    def test_global_reverse_dags_are_live_materialized_chains(self) -> None:
        replay = self.campaign.global_replay
        self.assertEqual(len(replay.retained_states), 864)
        self.assertEqual(len(replay.accepted_edges), 576)
        self.assertEqual(len(self.campaign.global_reverse_dags), 288)
        self.assertEqual(
            {tuple((len(row.vertex_future_ids), len(row.edge_ids),
                    len(row.entrance_future_ids)))
             for row in self.campaign.global_reverse_dags},
            {(3, 2, 1)},
        )
        used_vertices = {
            future for row in self.campaign.global_reverse_dags
            for future in row.vertex_future_ids
        }
        used_edges = {
            edge for row in self.campaign.global_reverse_dags
            for edge in row.edge_ids
        }
        self.assertEqual(used_vertices,
                         {row.future_id for row in replay.retained_states})
        self.assertEqual(used_edges,
                         {row.edge_id for row in replay.accepted_edges})

    def test_components_and_source_memberships_are_explicit(self) -> None:
        components = self.campaign.tied_components
        self.assertEqual(len(components), self.campaign.component_count)
        self.assertEqual(
            {future for row in components
             for future in row.endpoint_future_ids},
            {row.state.future_id for row in self.campaign.tied_endpoints},
        )
        self.assertTrue(all(row.economy_operation_ids for row in components))
        memberships = dict(self.campaign.source_component_memberships)
        self.assertEqual(set(memberships), {
            row.future_id for row in self.campaign.global_replay.retained_states
        })
        self.assertTrue(all(value for value in memberships.values()))
        self.assertTrue(all(
            component_id in memberships[future]
            for row in components for future in row.dag_vertex_ids
            for component_id in (row.component_id,)
        ))

    def test_hroot_orbits_and_stabilizers_are_derived(self) -> None:
        self.assertEqual(self.campaign.h_root_order, 6)
        self.assertEqual(
            sum(len(row.orbit_endpoint_ids)
                for row in self.campaign.hroot_dag_closures),
            24,
        )
        for row in self.campaign.tied_endpoints:
            self.assertEqual(
                row.orbit_size * len(row.stabilizer_action_ids), 6,
            )
        for closure in self.campaign.hroot_dag_closures:
            self.assertEqual(
                len(closure.orbit_endpoint_ids)
                * len(closure.stabilizer_action_ids), 6,
            )
            self.assertEqual(len(closure.action_rows), 6)
        self.assertEqual(
            len(self.campaign.global_component_closures),
            self.campaign.component_count,
        )
        self.assertEqual(
            sum(len(row.orbit_endpoint_ids)
                for row in self.campaign.global_component_closures),
            288,
        )
        global_edges = {
            row.edge_id for row in self.campaign.global_replay.accepted_edges
        }
        for closure in self.campaign.global_component_closures:
            self.assertEqual(len(closure.action_rows), 6)
            self.assertTrue(set(closure.union_edge_image_ids)
                            <= global_edges)

    def test_z_omitting_a_global_tie_blocks_classification(self) -> None:
        forged = deepcopy(self.fixture)
        forged["t25"].pop()
        compile_component_campaign.cache_clear()
        try:
            with patch("u3_plan20_component.component_fixture",
                       return_value=forged), patch(
                "u3_plan20_component.FIXTURE_SHA256",
                stable_digest(forged),
            ):
                with self.assertRaisesRegex(
                    Plan20ComponentError, "288 tied endpoints"
                ):
                    compile_component_campaign()
        finally:
            compile_component_campaign.cache_clear()

    def test_z_omitting_a_global_ancestry_edge_blocks_classification(self) -> None:
        forged = deepcopy(self.fixture)
        forged["global_component"]["accepted_edges"].pop()
        forged["global_component"]["accepted_edge_sha256"] = stable_digest(
            forged["global_component"]["accepted_edges"]
        )
        compile_component_campaign.cache_clear()
        try:
            with patch("u3_plan20_component.component_fixture",
                       return_value=forged), patch(
                "u3_plan20_component.FIXTURE_SHA256",
                stable_digest(forged),
            ):
                with self.assertRaises(Plan20ComponentError):
                    compile_component_campaign()
        finally:
            compile_component_campaign.cache_clear()


if __name__ == "__main__":
    unittest.main()
