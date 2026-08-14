#!/usr/bin/env python3
"""Focused producer-free tests for the Plan-19 demand compiler."""

from __future__ import annotations

from collections import Counter
from unittest import TestCase, main
from unittest.mock import patch

from u3_plan19_demands import (
    compile_context_demands, demand_core_index, demand_fixture_report,
    reconcile_demand_fixture,
)


class Plan19DemandCompilerTests(TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.atlas = compile_context_demands()
        cls.report = demand_fixture_report()

    def test_finite_cross_hypergraph_is_exact_and_ordered(self) -> None:
        rows = self.atlas.cross_demands
        self.assertEqual(len(rows), 368)
        self.assertEqual(Counter(row.lift_cost for row in rows),
                         Counter({1: 32, 2: 336}))
        self.assertEqual(Counter(row.relation_shape for row in rows),
                         Counter({(2, 1): 184, (2, 2): 184}))
        self.assertEqual(Counter(row.source_weight for row in rows),
                         Counter({28: 24, 29: 48, 30: 64,
                                  31: 136, 32: 96}))
        self.assertEqual(Counter(row.result_weight for row in rows),
                         Counter({28: 48, 29: 48, 30: 80, 31: 192}))
        self.assertEqual(
            tuple(row.demand_id for row in rows),
            tuple(row.demand_id for row in sorted(
                rows, key=lambda row: (
                    row.lift_cost, row.missing_terminal_ids, row.core_id,
                    row.independent_proposal_id, row.directed_relation_id,
                    row.demand_id,
                ),
            )),
        )

    def test_cross_vertices_edges_and_owned_states_are_not_conflated(self) -> None:
        report = self.report
        self.assertEqual((report["cross_representative_core_count"],
                          report["cross_relation_count"],
                          report["cross_terminal_count"],
                          report["cross_missing_terminal_count"]),
                         (12, 12, 87, 71))
        self.assertEqual(report["unique_missing_set_count"], 215)
        self.assertEqual(report["singleton_missing_vertex_count"], 3)
        self.assertEqual(report["singleton_missing_usage_histogram"],
                         {8: 2, 16: 1})
        self.assertEqual(report["pair_missing_edge_count"], 212)
        self.assertEqual(report["pair_missing_usage_histogram"],
                         {1: 136, 2: 68, 8: 8})
        self.assertEqual(report["unique_cross_source_state_count"], 368)
        self.assertEqual(report["unique_cross_result_state_count"], 368)

    def test_coupled_teacher_incidence_and_terminal_overlap_are_exact(self) -> None:
        report = self.report
        self.assertEqual((report["teacher_count"],
                          report["coupled_placement_count"],
                          report["coupled_raw_core_count"]), (24, 288, 72))
        self.assertEqual(report["coupled_weight_histogram"],
                         {"28->28": 144, "29->28": 144})
        self.assertEqual((report["teacher_terminal_count"],
                          report["teacher_cross_terminal_overlap_count"],
                          report["teacher_missing_cross_overlap_count"],
                          report["macro_union_count"]), (36, 24, 18, 99))
        self.assertEqual(report["unique_coupled_source_state_count"], 288)
        self.assertEqual(report["unique_coupled_result_state_count"], 288)

    def test_ordered_fixture_digests_are_frozen(self) -> None:
        report = self.report
        self.assertEqual(report["cross_ordering_sha256"],
            "de0a662b4e4bc162b53486a4e0eea9dd6ec63cc0d9df51d091059977a8b1798c")
        self.assertEqual(report["cross_payload_sha256"],
            "b72f05f7ec9f64a7d183cc5b1101700acd5578379710fff8d53e206c71d45674")
        self.assertEqual(report["coupled_ordering_sha256"],
            "be71dc3457d0cd271e9b767b97d6a472fa93714e78ef57a35f1aad7af384d060")
        self.assertEqual(report["coupled_payload_sha256"],
            "69444e10b1de9414699a2131c4bf9425fa4b1fe6a4c7e4b2ec3ea076522dd9d8")
        self.assertEqual(report["terminal_union_sha256"],
            "59f8427df2fc69157bde5ff81de5062d0aa8a262f82f01089f257c7963db0aee")

    def test_normal_path_never_scans_plan18_product_census(self) -> None:
        compile_context_demands.cache_clear()
        with patch("u3_plan18_search._foundation",
                   side_effect=AssertionError("Plan-18 census started")):
            atlas = compile_context_demands()
        self.assertEqual(len(atlas.cross_demands), 368)
        self.assertFalse(demand_fixture_report()[
            "normal_path_plan18_product_scan_used"])

    def test_reconciliation_contract_compares_literal_ordered_payload(self) -> None:
        fixture = self.atlas.fixture
        with patch("u3_plan19_demands.extract_live_demand_fixture",
                   return_value=fixture):
            report = reconcile_demand_fixture(fixture)
        self.assertTrue(report["literal_rows_equal"])
        self.assertEqual(report["fixture_sha256"], fixture.fixture_sha256)

    def test_core_index_is_complete_and_literal(self) -> None:
        cores = demand_core_index()
        self.assertEqual(len(cores), 72)
        self.assertTrue(all(core.lane == "observed_orbit_triple"
                            and len(core.seed_indices) == 3
                            and len(core.support_indices) == 23
                            for core in cores.values()))


if __name__ == "__main__":
    main()
