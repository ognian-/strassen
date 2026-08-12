"""Strict controls for the compact Plan-10 raw-root campaign runner."""

from __future__ import annotations

import copy
from dataclasses import replace
import os
import unittest

from u3_branch import stable_digest
from u3_plan10_campaign import (
    FROZEN_CAMPAIGN_CAPS,
    OrbitRepresentativeRun,
    ROOT_ROW_FIELDS,
    Plan10CampaignError,
    campaign_shard_data,
    combine_campaign_runs,
    decode_campaign_shard,
    documented_orbit_campaign_report,
    near_core_port_spectrum_identity_report,
    run_campaign_range,
    representative_pair_oracle_report,
    transport_count_crosscheck,
)


class Plan10CampaignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Root 0 exercises retained near cores.  Root 300 is the named
        # complete negative control whose entire population is pruned.
        cls.root0 = run_campaign_range(0, 1)
        cls.root300 = run_campaign_range(300, 301)
        cls.zero_caps = replace(
            FROZEN_CAMPAIGN_CAPS,
            maximum_core_commits=0,
        )

    def test_root_zero_compact_exact_attrition(self) -> None:
        run = self.root0
        row = run.rows[0]
        self.assertTrue(run.complete)
        self.assertTrue(run.exact_miss)
        self.assertEqual(run.outcome, "exact_miss")
        self.assertEqual(row.total_core_count, 131_628_224)
        self.assertGreater(FROZEN_CAMPAIGN_CAPS.maximum_core_commits,
                           2_302_094_912)
        self.assertEqual(row.end_core_ordinal, row.total_core_count)
        self.assertEqual(row.permanent_pruned_core_count, 131_628_176)
        self.assertEqual(row.visited_leaf_count, 48)
        self.assertEqual(row.near_core_count, 48)
        self.assertEqual(
            (row.residual_weight_8_count,
             row.residual_weight_10_count,
             row.residual_weight_12_count),
            (0, 0, 48),
        )
        self.assertEqual(row.logical_buffer_test_count, 173_056)
        self.assertEqual(row.indexed_candidate_check_count, 0)
        self.assertEqual(row.overlap_pair_count, 0)
        self.assertEqual(row.supporting_six_core_count, 0)
        self.assertEqual(row.successful_core_buffer_pair_count, 0)
        self.assertIsNotNone(row.first_near_core_sha256)
        self.assertIsNone(row.first_support_witness_sha256)
        self.assertEqual(
            row.total_transitions,
            row.core_traversal_transitions
            + row.indexed_candidate_check_count
            + row.flexible_transitions,
        )

    def test_root_300_complete_pruning_control(self) -> None:
        row = self.root300.rows[0]
        self.assertTrue(row.completed)
        self.assertIsNone(row.frontier_reason)
        self.assertEqual(row.total_core_count, 31_474_080)
        self.assertEqual(row.permanent_pruned_core_count, row.total_core_count)
        self.assertEqual(row.visited_leaf_count, 0)
        self.assertEqual(row.near_core_count, 0)
        self.assertEqual(row.logical_buffer_test_count, 0)
        self.assertEqual(row.support_word_count, 0)
        self.assertIsNone(row.first_near_core_ordinal)

    def test_strict_codec_and_semantic_mutations(self) -> None:
        wire = campaign_shard_data(self.root0)
        decoded = decode_campaign_shard(copy.deepcopy(wire))
        self.assertEqual(decoded.rows_sha256, self.root0.rows_sha256)
        self.assertEqual(len(wire["rows"][0]), len(ROOT_ROW_FIELDS))

        foreign_catalog = copy.deepcopy(wire)
        index = ROOT_ROW_FIELDS.index("buffer_catalog_sha256")
        foreign_catalog["rows"][0][index] = "0" * 64
        with self.assertRaises(Plan10CampaignError):
            decode_campaign_shard(foreign_catalog)

        forged_aggregate = copy.deepcopy(wire)
        forged_aggregate["aggregates"]["near_core_count"] += 1
        payload = dict(forged_aggregate)
        payload.pop("campaign_id")
        forged_aggregate["campaign_id"] = stable_digest(payload)
        with self.assertRaises(Plan10CampaignError):
            decode_campaign_shard(forged_aggregate)

        extra = copy.deepcopy(wire)
        extra["unexpected"] = True
        with self.assertRaises(Plan10CampaignError):
            decode_campaign_shard(extra)

    def test_caps_are_frontiers_not_misses(self) -> None:
        stopped = run_campaign_range(300, 301, caps=self.zero_caps)
        row = stopped.rows[0]
        self.assertFalse(row.completed)
        self.assertEqual(row.end_core_ordinal, 0)
        self.assertEqual(row.frontier_reason, "core_cap")
        self.assertIsNone(stopped.exact_miss)
        self.assertEqual(stopped.outcome, "unknown_frontier")
        self.assertEqual(
            decode_campaign_shard(campaign_shard_data(stopped)).outcome,
            "unknown_frontier",
        )
        with self.assertRaises(Plan10CampaignError):
            transport_count_crosscheck(stopped)

    def test_adjacent_combine_and_gap_rejection(self) -> None:
        left = run_campaign_range(300, 301, caps=self.zero_caps)
        right = run_campaign_range(301, 302, caps=self.zero_caps)
        combined = combine_campaign_runs((left, right))
        direct = run_campaign_range(300, 302, caps=self.zero_caps)
        self.assertEqual(combined.rows_sha256, direct.rows_sha256)
        self.assertEqual(combined.frontier_root_ordinals, (300, 301))
        with self.assertRaises(Plan10CampaignError):
            combine_campaign_runs((self.root0, self.root300))
        with self.assertRaises(Plan10CampaignError):
            combine_campaign_runs((right, left))

    def test_small_parallel_and_serial_runs_are_identical(self) -> None:
        serial = run_campaign_range(
            300, 302, workers=1, caps=self.zero_caps
        )
        parallel = run_campaign_range(
            300, 302, workers=2, caps=self.zero_caps
        )
        self.assertEqual(parallel.rows, serial.rows)
        self.assertEqual(parallel.rows_sha256, serial.rows_sha256)
        self.assertEqual(
            campaign_shard_data(parallel), campaign_shard_data(serial)
        )

    def test_complete_root_transport_is_count_only(self) -> None:
        report = transport_count_crosscheck(self.root300)
        self.assertTrue(report["complete_roots_only"])
        self.assertFalse(report["partial_core_intervals_transportable"])
        self.assertFalse(report["execution_counters_transported"])
        self.assertNotIn("indexed_candidate_check_count", report["count_fields"])
        self.assertNotIn("total_transitions", report["count_fields"])

    def test_orbit_run_rejects_an_incomplete_representative_list(self) -> None:
        with self.assertRaises(Plan10CampaignError):
            OrbitRepresentativeRun((self.root0.rows[0],))

    def test_documented_orbit_campaign_is_an_exact_miss(self) -> None:
        report = documented_orbit_campaign_report()
        counts = report["expanded_mathematical_counts"]
        self.assertEqual(report["covered_raw_root_count"], 7_633)
        self.assertEqual(report["frontier_representatives"], [])
        self.assertTrue(report["exact_all_root_miss"])
        self.assertEqual(counts["near_core_count"], 1_576_056)
        self.assertEqual(counts["residual_weight_12_count"], 1_576_056)
        self.assertEqual(counts["overlap_pair_count"], 0)
        self.assertEqual(counts["support_word_count"], 0)
        self.assertTrue(
            report["representative_pair_oracle"]["two_exact_routes_agree"]
        )
        bridge = report["near_core_port_spectrum_identity"]
        self.assertEqual(bridge["normalized_total"], 1_576_056)
        self.assertEqual(bridge["positive_root_count"], 7_369)
        self.assertTrue(bridge["positive_iff_min_nu222_zero"])

    @unittest.skipUnless(
        os.environ.get("PLAN10_EXTENDED") == "1",
        "set PLAN10_EXTENDED=1 for all 653 representative pair oracles",
    )
    def test_all_representative_logical_pair_oracles(self) -> None:
        report = representative_pair_oracle_report()
        self.assertEqual(report["representative_count"], 653)
        self.assertEqual(report["raw_root_count"], 7_633)
        self.assertEqual(len(report["pair_oracle_sha256"]), 64)

    @unittest.skipUnless(
        os.environ.get("PLAN10_EXTENDED") == "1",
        "set PLAN10_EXTENDED=1 for the all-root port-spectrum bridge",
    )
    def test_all_root_near_core_port_spectrum_identity(self) -> None:
        report = near_core_port_spectrum_identity_report()
        self.assertEqual(report["normalized_total"], 1_576_056)
        self.assertEqual(report["positive_root_count"], 7_369)
        self.assertTrue(report["positive_iff_min_nu222_zero"])
        self.assertTrue(report["no_extra_near_cores_after_total_comparison"])


if __name__ == "__main__":
    unittest.main()
