"""Focused tests for Plan 11's deterministic aggregate-bucket campaign."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from plan11_records import Plan11Manifest, Plan11ResourceCaps
from u3_anchor import anchored_roots, fixed_anchor
from u3_j1m8_two_buffer import (
    ConcreteCompletionAddress,
    RetainedSupportSample,
    TwoBufferSupportWitness,
)
from u3_j1m8_two_buffer import join_core_bucket
from u3_plan11_campaign import (
    ROOT300_RESULT_SHA256,
    ROOT0_CAMPAIGN_SEGMENT_SHA256,
    ROOT0_SIDECAR_SHA256,
    DOCUMENTED_REPRESENTATIVE_PILOTS_SHA256,
    CampaignCaps,
    CampaignExecutionCounts,
    CampaignMathematicalCounts,
    CampaignRootResult,
    Plan11CampaignError,
    campaign_summary_report,
    combine_adjacent_root_results,
    documented_root0_pilot,
    documented_representative_pilots,
    documented_root300_pilot,
    resume_root_pilot,
    run_representative_campaign,
    run_root_pilot,
)
from u3_plan11_core import Plan11CoreCensus, aggregate_six_port_cores


class Plan11CampaignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Four retained buckets around the first root-0 hit are enough to
        # exercise caps/resume without rerunning its complete census.
        cls.census = aggregate_six_port_cores(
            0, start=2_065_190, stop=2_065_690,
            use_permanent_prune=True,
        )

    def test_documented_root300_is_exact_native_and_atlas_convertible(self) -> None:
        result = documented_root300_pilot()
        self.assertTrue(result.complete)
        self.assertEqual(result.segment_sha256, ROOT300_RESULT_SHA256)
        self.assertEqual(result.census.total_core_count, 31_474_080)
        self.assertEqual(result.census.retained_core_count, 0)
        self.assertEqual(result.mathematical.pruned_core_count, 31_474_080)
        self.assertEqual(result.mathematical.root_local_support_word_count, 0)
        self.assertEqual(result.execution.core_transitions, 1_708_345)
        record = result.to_support_result(Plan11Manifest(Plan11ResourceCaps()))
        self.assertTrue(record.completed)
        self.assertEqual(record.attrition.completed_core_count, 31_474_080)
        self.assertEqual(record.exact_root_local_support_word_count, 0)

    def test_root0_sidecar_binds_measured_counts_without_reconstruction(self) -> None:
        report = documented_root0_pilot()
        self.assertEqual(report["retained_core_count"], 4_784)
        self.assertEqual(report["bucket_count"], 4_784)
        self.assertEqual(report["residual_weight_histogram"], {
            12: 48, 16: 3_152, 18: 1_584,
        })
        self.assertEqual(report["completed_V_units"], 100_464)
        self.assertEqual(report["logical_pair_population"], 26_787_138_128)
        self.assertEqual(report["size_compatible_pair_population"],
                         11_828_190_252)
        self.assertEqual(report["pair_xor_low_band_count"], 0)
        self.assertEqual(report["root_local_support_word_count"], 0)
        self.assertEqual(report["sidecar_sha256"], ROOT0_SIDECAR_SHA256)
        self.assertEqual(report["campaign_segment_sha256"],
                         ROOT0_CAMPAIGN_SEGMENT_SHA256)

    def test_five_measured_representatives_bind_zero_candidate_gate(self) -> None:
        report = documented_representative_pilots()
        self.assertEqual([row["root_ordinal"] for row in report["rows"]],
                         [2, 17, 231, 360, 512])
        self.assertEqual(report["candidate_checks"], 0)
        self.assertEqual(report["root_local_support_word_count"], 0)
        self.assertFalse(report["representative_family_complete"])
        self.assertEqual(report["sidecar_sha256"],
                         DOCUMENTED_REPRESENTATIVE_PILOTS_SHA256)

    def test_bucket_cap_frontier_resume_and_adjacent_combine(self) -> None:
        self.assertGreaterEqual(self.census.bucket_count, 2)
        first = run_root_pilot(
            self.census, caps=CampaignCaps(maximum_buckets=1),
        )
        self.assertFalse(first.complete)
        self.assertEqual(first.end_bucket, 1)
        self.assertEqual(first.execution.completed_bucket_count, 1)
        self.assertIsNotNone(first.frontier)
        second = resume_root_pilot(
            self.census, first.frontier, completed_segment=first,
            caps=first.caps,
        )
        combined = combine_adjacent_root_results(first, second)
        while not combined.complete:
            following = resume_root_pilot(
                self.census, combined.frontier,
                completed_segment=combined, caps=first.caps,
            )
            combined = combine_adjacent_root_results(combined, following)
        full = run_root_pilot(self.census)
        self.assertTrue(combined.complete)
        self.assertEqual(combined.mathematical, full.mathematical)
        self.assertEqual(combined.execution.completed_bucket_count,
                         full.execution.completed_bucket_count)
        self.assertEqual(combined.retained_word_samples,
                         full.retained_word_samples)

    def test_zero_cap_commits_no_partial_bucket(self) -> None:
        result = run_root_pilot(
            self.census, caps=CampaignCaps(maximum_buckets=0),
        )
        self.assertFalse(result.complete)
        self.assertEqual(result.end_bucket, 0)
        self.assertEqual(result.execution.completed_bucket_count, 0)
        self.assertEqual(result.execution.demand_query_count, 0)
        self.assertEqual(result.mathematical.pair_size_compatible_count, 0)

    def test_post_bucket_resource_cap_rolls_back_the_provisional_bucket(self) -> None:
        baseline = run_root_pilot(
            self.census, caps=CampaignCaps(maximum_buckets=1),
        )
        self.assertGreater(baseline.execution.buffer_left_check_count, 0)
        rolled_back = run_root_pilot(
            self.census,
            caps=CampaignCaps(
                maximum_buckets=1,
                maximum_buffer_left_checks=(
                    baseline.execution.buffer_left_check_count - 1
                ),
            ),
        )
        self.assertFalse(rolled_back.complete)
        self.assertEqual(rolled_back.stop_reason,
                         "maximum_buffer_left_checks")
        self.assertEqual(rolled_back.end_bucket, 0)
        self.assertEqual(rolled_back.execution.completed_bucket_count, 0)
        self.assertEqual(rolled_back.execution.demand_query_count, 0)
        self.assertEqual(rolled_back.execution.buffer_left_check_count, 0)
        self.assertEqual(rolled_back.mathematical.pair_size_compatible_count, 0)

    def test_support_samples_convert_to_literal_atlas_addresses(self) -> None:
        source = self.census.buckets[0]
        bucket = replace(source, first_ordinal=0)
        multiplicity = bucket.multiplicity
        census = Plan11CoreCensus(
            bucket.problem_sha256, 0, 0, multiplicity, multiplicity,
            18, (8, 10, 12, 14, 16, 18), True,
            multiplicity, multiplicity, 0, multiplicity, (bucket,),
            ((bucket.residual_weight, multiplicity),),
            ((bucket.residual_weight, bucket.nu_c, multiplicity),), 0,
        )
        root = anchored_roots()[0]
        remaining = tuple(goal for goal in root.unmatched_goals
                          if goal not in set(bucket.used_goals))
        pair_goals = tuple(sorted(remaining[:2]))
        flexible_goals = tuple(sorted(remaining[2:]))
        occupied = set(fixed_anchor().indices + root.seed_indices
                       + bucket.first_columns)
        extra = tuple(index for index in range(91_125)
                      if index not in occupied)[:7]
        buffer_columns = extra[:2]
        flexible_columns = extra[2:]
        rho_cells = tuple(cell for cell in range(729)
                          if bucket.rho_mask & (1 << cell))
        self.assertEqual(len(rho_cells), 16)
        syndrome = sum(1 << cell for cell in rho_cells[:2])
        pair_cells = rho_cells[2:]
        first_mask = sum(1 << cell for cell in pair_cells[:7])
        second_mask = sum(1 << cell for cell in pair_cells[7:])
        pair_xor = first_mask ^ second_mask
        self.assertEqual(bucket.rho_mask ^ pair_xor, syndrome)
        word = tuple(sorted(
            fixed_anchor().indices + root.seed_indices + bucket.first_columns
            + buffer_columns + flexible_columns
        ))
        witness = TwoBufferSupportWitness(
            bucket.problem_sha256, 0, bucket.bucket_sha256, 0,
            fixed_anchor().indices, root.seed_indices, bucket.first_columns,
            bucket.first_goal_assignment, buffer_columns, pair_goals,
            flexible_columns, flexible_goals, bucket.rho_mask,
            pair_xor, syndrome, word,
        )
        address = ConcreteCompletionAddress(
            0, pair_goals, pair_xor, 2, (0, 0, 0, 2), 0,
            flexible_goals, syndrome, 0,
        )
        sample = RetainedSupportSample(word, address, witness)
        result = CampaignRootResult(
            census, 0, 1, 1, CampaignCaps(),
            CampaignMathematicalCounts(
                processed_core_count=multiplicity,
                visited_leaf_count=multiplicity,
                six_core_band_count=multiplicity,
                pair_size_compatible_count=1,
                logical_pair_population=1,
                pair_xor_low_band_count=1,
                flexible_reachable_count=1,
                decorated_completion_count=1,
                root_local_support_word_count=1,
            ),
            CampaignExecutionCounts(
                completed_bucket_count=1, demand_query_count=1,
                indexed_candidate_check_count=1, target_replay_count=1,
            ),
            (sample,), None,
        )
        records = [SimpleNamespace(expansion_mask=0) for _ in range(91_125)]
        records[buffer_columns[0]].expansion_mask = (
            (1 << pair_goals[0]) ^ first_mask
        )
        records[buffer_columns[1]].expansion_mask = (
            (1 << pair_goals[1]) ^ second_mask
        )
        target = (records[buffer_columns[0]].expansion_mask
                  ^ records[buffer_columns[1]].expansion_mask)
        with (
            patch("u3_plan11_campaign.compile_columns", return_value=records),
            patch("u3_plan11_campaign.raw_dictionary",
                  return_value=(None, None, target, None)),
            patch("u3_plan11_campaign.buffer_pair_factor",
                  return_value=SimpleNamespace(query=lambda *args, **kwargs: (
                      SimpleNamespace(multiplicity=1),
                  ))),
            patch("u3_plan11_campaign.five_flexible_factor",
                  return_value=SimpleNamespace(query=lambda *args, **kwargs:
                      SimpleNamespace(solution_count=1))),
            patch("u3_plan11_campaign.verify_plan11_core_census",
                  return_value=True),
        ):
            converted = result.to_support_result(
                Plan11Manifest(Plan11ResourceCaps())
            )
        self.assertEqual(converted.exact_root_local_support_word_count, 1)
        self.assertEqual(len(converted.witness_addresses), 1)
        self.assertEqual(converted.witness_addresses[0].buffer_masks,
                         (first_mask, second_mask))
        self.assertEqual(converted.witness_addresses[0].equations_verified, 729)
        self.assertEqual(converted.witness_addresses[0].pair_bucket_multiplicity,
                         1)
        with self.assertRaises(Plan11CampaignError):
            replace(result, retained_word_samples=(sample, sample))

    def test_supplied_census_must_bind_the_live_root_problem(self) -> None:
        forged = replace(
            documented_root300_pilot().census,
            problem_sha256="0" * 64,
        )
        with self.assertRaises(Plan11CampaignError):
            run_root_pilot(forged)

        omitted = replace(
            self.census,
            visited_leaf_count=0,
            permanent_pruned_core_count=self.census.processed_core_count,
            retained_core_count=0,
            buckets=(),
            residual_weight_histogram=(),
            weight_nu_c_histogram=(),
        )
        with self.assertRaises(Plan11CampaignError):
            run_root_pilot(omitted)

    def test_campaign_summary_keeps_math_execution_and_samples_separate(self) -> None:
        report = campaign_summary_report(documented_root300_pilot())
        self.assertEqual(report["mathematical"]["processed_core_count"],
                         31_474_080)
        self.assertEqual(report["execution"]["core_transitions"], 1_708_345)
        self.assertEqual(report["retained_sample_count"], 0)
        self.assertFalse(report["retained_sample_count_is_exact_support_count"])
        self.assertFalse(report["caps_are_mathematical_misses"])

    def test_representative_wrapper_never_transports_execution_counters(self) -> None:
        run = run_representative_campaign(
            censuses=(documented_root300_pilot().census,),
        )
        report = campaign_summary_report(run)
        self.assertEqual(report["representatives"], [300])
        self.assertTrue(report["complete"])
        self.assertEqual(report["global_canonical_word_count"], 0)
        self.assertEqual(
            report["global_deduplication_rule"],
            "three_low_seed_columns_recover_a_unique_residual_root",
        )
        self.assertFalse(report["execution_counters_transported"])
        self.assertFalse(report["partial_bucket_intervals_transported"])
        self.assertFalse(report["family_miss_claimed"])

    def test_foreign_frontiers_and_nonadjacent_segments_fail(self) -> None:
        first = run_root_pilot(
            self.census, caps=CampaignCaps(maximum_buckets=1),
        )
        other = aggregate_six_port_cores(
            0, start=2_065_190, stop=2_065_191,
            use_permanent_prune=False,
        )
        with self.assertRaises(Plan11CampaignError):
            resume_root_pilot(
                other, first.frontier, completed_segment=first,
                caps=first.caps,
            )
        full = run_root_pilot(self.census)
        with self.assertRaises(Plan11CampaignError):
            combine_adjacent_root_results(full, first)
        second = resume_root_pilot(
            self.census, first.frontier, completed_segment=first,
            caps=first.caps,
        )
        shifted = replace(first.frontier, next_bucket=2)
        with self.assertRaises(Plan11CampaignError):
            resume_root_pilot(
                self.census, shifted, completed_segment=first,
                caps=first.caps,
            )
        redigested = replace(
            first.frontier, completed_segment_sha256="0" * 64,
        )
        with self.assertRaises(Plan11CampaignError):
            resume_root_pilot(
                self.census, redigested, completed_segment=first,
                caps=first.caps,
            )
        with self.assertRaises(Plan11CampaignError):
            combine_adjacent_root_results(
                replace(first, caps=CampaignCaps(maximum_buckets=2)), second,
            )

    def test_representative_campaign_rejects_nonleader_raw_roots(self) -> None:
        from u3_plan10_transport import anchor_root_transports

        transport = next(item for item in anchor_root_transports()
                         if item.target_ordinal != item.representative_ordinal)
        with self.assertRaises(Plan11CampaignError):
            run_representative_campaign(ordinals=(transport.target_ordinal,))


if __name__ == "__main__":
    unittest.main()
