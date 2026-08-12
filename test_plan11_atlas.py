from __future__ import annotations

from dataclasses import replace
import hashlib
import unittest

from plan11_records import (
    Plan11Attrition,
    Plan11CoefficientStatus,
    Plan11Manifest,
    Plan11ResourceCaps,
    Plan11SupportFrontier,
    Plan11SupportResult,
    Plan11SupportWitnessAddress,
    Plan11WorkUnit,
)
from u3_anchor import anchored_roots
from u3_j1m6 import problem_from_root
from u3_j1m7_buffers import root_buffer_catalog
from u3_j1m8_factors import BufferPairBucket, BufferPairKey, profile_multiset
from u3_plan11_atlas import (
    ATLAS_LEVELS,
    PairGoalCompatibleEntry,
    Plan11AtlasError,
    SixCoreCapacityEntry,
    atlas_summary,
    build_plan11_atlas,
    build_plan11_steering,
)
from u3_plan11_core import aggregate_six_port_cores


def digest(label: str) -> str:
    return hashlib.sha256(label.encode("utf-8")).hexdigest()


class Plan11AtlasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = Plan11Manifest(Plan11ResourceCaps())
        cls.root = anchored_roots()[0]
        cls.problem = problem_from_root(cls.root)
        # A frozen literal ordinal gives a one-object real census control
        # without rerunning the complete root-0 threshold-18 campaign.
        census = aggregate_six_port_cores(
            cls.problem,
            start=2_065_190,
            stop=2_065_191,
            use_permanent_prune=False,
        )
        cls.bucket = census.buckets[0]
        cls.core_entry = SixCoreCapacityEntry.from_bucket(cls.bucket)
        catalog = root_buffer_catalog(0)
        remaining = tuple(sorted(
            set(catalog.unmatched_goals) - set(cls.bucket.used_goals)
        ))
        cls.V = remaining[:2]
        by_goal = {domain.goal: domain.buffers for domain in catalog.domains}
        left = next(item for item in by_goal[cls.V[0]] if item.profile == "222")
        right = next(item for item in by_goal[cls.V[1]] if item.profile == "222")
        profiles = profile_multiset((left.profile, right.profile))
        key = BufferPairKey(cls.V, left.junk_mask ^ right.junk_mask, 2, profiles)
        cls.pair_bucket = BufferPairBucket(
            key,
            1,
            (left, right),
            (left.junk_mask & right.junk_mask).bit_count(),
        )
        cls.pair_entry = PairGoalCompatibleEntry.from_buckets(
            cls.core_entry, cls.pair_bucket
        )
        cls.work = Plan11WorkUnit(
            cls.manifest.manifest_id,
            0,
            cls.root.root_sha256,
            cls.problem.problem_sha256,
            digest("pair-catalog-root0"),
            digest("flexible-catalog-root0"),
            2_065_190,
            2_065_191,
            cls.manifest.resource_caps,
        )
        cls.capacity_attrition = Plan11Attrition(
            completed_core_count=1,
            pruned_core_count=0,
            visited_leaf_count=1,
            six_core_band_count=1,
            pair_size_compatible_count=1,
            demand_query_count=1,
            indexed_candidate_check_count=1,
            pair_xor_low_band_count=0,
            pinned_flexible_reachable_count=0,
            decorated_completion_count=0,
            root_local_support_word_count=0,
            target_replay_count=0,
            coefficient_attempt_count=0,
            transitions=10,
            peak_states=2,
        )
        cls.capacity_result = Plan11SupportResult(
            cls.work,
            True,
            digest("capacity-segment"),
            cls.capacity_attrition,
            0,
            0,
            (),
            None,
        )

    def support_fixture(self, outcome: str):
        first = sum(1 << cell for cell in range(7))
        second = sum(1 << cell for cell in range(4, 11))
        rho = first ^ second
        witness = Plan11SupportWitnessAddress(
            0,
            self.root.root_sha256,
            self.problem.problem_sha256,
            0,
            digest("synthetic-core-bucket"),
            tuple(range(10)),
            tuple(range(10, 16)),
            tuple(range(100, 106)),
            (16, 17),
            (106, 107),
            tuple(range(18, 23)),
            tuple(range(108, 113)),
            tuple(range(23)),
            rho,
            (first, second),
            rho,
            0,
            digest("support-target-replay"),
        )
        work = Plan11WorkUnit(
            self.manifest.manifest_id,
            0,
            self.root.root_sha256,
            self.problem.problem_sha256,
            digest("support-pair-catalog"),
            digest("support-flexible-catalog"),
            0,
            1,
            self.manifest.resource_caps,
        )
        attrition = Plan11Attrition(
            completed_core_count=1,
            pruned_core_count=0,
            visited_leaf_count=1,
            six_core_band_count=1,
            pair_size_compatible_count=1,
            demand_query_count=1,
            indexed_candidate_check_count=1,
            pair_xor_low_band_count=1,
            pinned_flexible_reachable_count=1,
            decorated_completion_count=1,
            root_local_support_word_count=1,
            target_replay_count=1,
            coefficient_attempt_count=1,
            transitions=20,
            peak_states=3,
        )
        result = Plan11SupportResult(
            work, True, digest("support-segment"), attrition,
            1, 1, (witness,), None,
        )
        if outcome == "positive":
            status = Plan11CoefficientStatus(
                witness.witness_id, witness.support_word_sha256,
                witness.concrete_preimage_sha256,
                "positive", "rational_probe",
                None, digest("positive-lift"), 729, 11, False, False,
            )
        elif outcome == "negative":
            status = Plan11CoefficientStatus(
                witness.witness_id, witness.support_word_sha256,
                witness.concrete_preimage_sha256,
                "negative", "affine_separator",
                "complete exact affine obstruction", digest("separator"),
                0, 0, True, True,
            )
        else:
            status = Plan11CoefficientStatus(
                witness.witness_id, witness.support_word_sha256,
                witness.concrete_preimage_sha256,
                "unknown", "not_attempted",
                "rational fiber remains unprocessed", None,
                0, 0, False, False,
            )
        return witness, result, status

    def test_real_entries_preserve_grading_masks_roles_widths_and_provenance(self):
        entry = self.pair_entry
        data = entry.to_data()
        self.assertEqual(data["U"], list(self.bucket.used_goals))
        self.assertEqual(data["V"], list(self.V))
        self.assertEqual(len(data["W"]), 5)
        self.assertEqual(set(data["U"] + data["V"] + data["W"]),
                         set(self.problem.unmatched_goals))
        self.assertEqual(data["nu_c"], self.bucket.nu_c)
        self.assertEqual(data["nu_b"], 2)
        self.assertEqual(data["nu_total"], self.bucket.nu_c + 2)
        expected_cells = [
            cell for cell in range(729)
            if self.pair_bucket.key.xor_mask & (1 << cell)
        ]
        self.assertEqual(data["pair_xor_cells"], expected_cells)
        self.assertEqual(data["buffer_mutual_overlap"],
                         self.pair_bucket.mutual_overlap)
        self.assertIn("pre_interaction_width", data)
        self.assertIn("post_interaction_width", data)
        self.assertEqual(data["core_multiplicity"], 1)
        self.assertEqual(data["pair_multiplicity"], 1)
        self.assertEqual(data["fixed_anchor_support_stabilizer_order"], 12)
        self.assertEqual(data["root_orbit_size"]
                         * data["root_stabilizer_order"], 12)
        self.assertLessEqual(data["root_orbit_representative"],
                             data["root_ordinal"])
        self.assertFalse(data["pair_xor_aligned"])
        self.assertFalse(data["GF2_support"])
        self.assertFalse(data["molecule_claimed"])

        with self.assertRaises(Plan11AtlasError):
            replace(entry, W=entry.W[:-1])
        with self.assertRaises(Plan11AtlasError):
            replace(entry, post_interaction_width=entry.post_interaction_width + 1)

    def test_atlas_levels_use_exact_ledgers_not_sample_entry_counts(self):
        atlas = build_plan11_atlas(
            (self.capacity_result,),
            core_entries=(self.core_entry,),
            pair_entries=(self.pair_entry,),
        )
        self.assertEqual(tuple(dict(atlas.level_counts)), ATLAS_LEVELS)
        self.assertEqual(dict(atlas.level_counts), {
            "six_core_capacity": 1,
            "pair_goal_compatible": 1,
            "pair_xor_aligned": 0,
            "flexible_reachable": 0,
            "GF2_support": 0,
            "rational_positive": 0,
        })
        self.assertEqual(atlas.first_nonempty_level, "six_core_capacity")
        self.assertEqual(atlas.first_empty_level_after_nonempty,
                         "pair_xor_aligned")
        report = atlas.to_data()
        self.assertEqual(report["level_count_units"]["GF2_support"],
                         "root_local_canonical_words")
        self.assertFalse(report["projected_population_is_support_count"])
        self.assertFalse(report["width_used_for_pruning"])
        self.assertEqual(atlas_summary(atlas)["atlas_sha256"],
                         atlas.atlas_sha256)

    def test_status_must_bind_a_retained_support_witness(self):
        _, result, status = self.support_fixture("unknown")
        atlas = build_plan11_atlas((result,), coefficient_statuses=(status,))
        self.assertEqual(dict(atlas.level_counts)["GF2_support"], 1)
        foreign = replace(status, witness_id=digest("foreign-witness"))
        with self.assertRaises(Plan11AtlasError):
            build_plan11_atlas((result,), coefficient_statuses=(foreign,))

    def test_rational_positive_is_a_distinct_final_level(self):
        _, result, positive = self.support_fixture("positive")
        atlas = build_plan11_atlas((result,), coefficient_statuses=(positive,))
        counts = dict(atlas.level_counts)
        self.assertEqual(counts["GF2_support"], 1)
        self.assertEqual(counts["rational_positive"], 1)
        self.assertIsNone(atlas.first_empty_level_after_nonempty)

    def test_steering_prefers_verified_hit_even_with_honest_frontier(self):
        witness, result, positive = self.support_fixture("positive")
        partial_attrition = result.attrition
        frontier = Plan11SupportFrontier(
            result.work_unit.work_unit_id,
            result.work_unit.problem_sha256,
            result.work_unit.configuration_sha256,
            digest("partial-positive-segment"),
            1,
            partial_attrition,
            witness,
            "maximum_seconds",
        )
        partial_work = replace(result.work_unit, interval_stop=2)
        # Rebind the frontier to the widened work-unit address.
        frontier = replace(frontier, work_unit_id=partial_work.work_unit_id)
        partial = Plan11SupportResult(
            partial_work, False, frontier.completed_segment_sha256,
            partial_attrition, None, None, (witness,), frontier,
        )
        atlas = build_plan11_atlas((partial,), coefficient_statuses=(positive,))
        steering = build_plan11_steering(self.manifest, atlas)
        self.assertEqual(steering.decision,
                         "verified_rational_two_buffer_hit")
        self.assertEqual(steering.frontier_result_ids, (partial.result_id,))

    def test_incomplete_no_hit_never_becomes_a_scientific_miss(self):
        empty = Plan11Attrition(*(0 for _ in range(15)))
        work = replace(self.work, interval_stop=2_065_192)
        frontier = Plan11SupportFrontier(
            work.work_unit_id, work.problem_sha256, work.configuration_sha256,
            digest("empty-prefix"), work.interval_start, empty, None,
            "maximum_pair_queries",
        )
        result = Plan11SupportResult(
            work, False, frontier.completed_segment_sha256, empty,
            None, None, (), frontier,
        )
        atlas = build_plan11_atlas((result,))
        steering = build_plan11_steering(self.manifest, atlas)
        self.assertEqual(steering.decision, "continue_two_buffer_backend")

    def test_one_root_cannot_manufacture_a_complete_family_miss(self):
        capacity = build_plan11_atlas((self.capacity_result,))
        repeated = build_plan11_steering(self.manifest, capacity)
        self.assertEqual(repeated.decision, "continue_two_buffer_coverage")
        self.assertEqual(repeated.covered_raw_root_count, 1)
        self.assertIsNone(repeated.transport_sha256)

        _, support_result, unknown = self.support_fixture("unknown")
        unknown_atlas = build_plan11_atlas(
            (support_result,), coefficient_statuses=(unknown,)
        )
        coefficient = build_plan11_steering(self.manifest, unknown_atlas)
        self.assertEqual(coefficient.decision, "coefficient_geometry_followup")

        _, support_result, negative = self.support_fixture("negative")
        negative_atlas = build_plan11_atlas(
            (support_result,), coefficient_statuses=(negative,)
        )
        rational_miss = build_plan11_steering(self.manifest, negative_atlas)
        self.assertEqual(rational_miss.decision,
                         "coefficient_geometry_followup")
        self.assertFalse(rational_miss.coefficient_coverage_complete)

    def test_complete_aligned_but_unreachable_selects_absorption(self):
        attrition = replace(
            self.capacity_attrition,
            pair_xor_low_band_count=1,
        )
        result = replace(
            self.capacity_result,
            attrition=attrition,
            completed_segment_sha256=digest("aligned-empty-segment"),
        )
        atlas = build_plan11_atlas((result,))
        steering = build_plan11_steering(self.manifest, atlas)
        self.assertEqual(steering.decision, "continue_two_buffer_coverage")


if __name__ == "__main__":
    unittest.main()
