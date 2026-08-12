from dataclasses import replace
import unittest

from plan13_records import Plan13CampaignShard, Plan13Manifest
from u3_plan13_atlas import (
    ATLAS_LEVELS,
    ATLAS_LEVEL_UNITS,
    PROJECTED_REPEATED_PORT_POPULATION,
    Plan13AtlasError,
    atlas_summary,
    build_plan13_atlas,
)


class Plan13AttritionAtlasTests(unittest.TestCase):
    def setUp(self) -> None:
        self.campaign = Plan13CampaignShard(0, 653, ())
        self.manifest = Plan13Manifest(self.campaign.caps)

    def test_empty_prefix_is_a_frontier_not_a_scientific_miss(self) -> None:
        atlas = build_plan13_atlas(self.manifest, self.campaign)
        levels = dict(atlas.level_counts)
        self.assertEqual(tuple(levels), ATLAS_LEVELS)
        self.assertEqual(
            levels["projected_repeated_port"],
            PROJECTED_REPEATED_PORT_POPULATION,
        )
        self.assertEqual(levels["threshold16_oriented_core"], 0)
        self.assertEqual(atlas.first_nonempty_level,
                         "projected_repeated_port")
        self.assertEqual(atlas.first_empty_level_after_nonempty,
                         "threshold16_oriented_core")
        self.assertFalse(atlas.support_coverage_complete)
        self.assertFalse(atlas.diagnostic_coverage_complete)
        self.assertEqual(atlas.decision.decision,
                         "continue_repeated_port_campaign")
        summary = atlas_summary(atlas)
        self.assertEqual(summary["decision_count"], 1)
        self.assertFalse(summary["distance12_teacher_called_molecule"])

    def test_level_units_separate_projection_cores_pairs_and_words(self) -> None:
        self.assertEqual(
            ATLAS_LEVEL_UNITS["projected_repeated_port"],
            "mask_forgetting_role_assignments",
        )
        self.assertNotEqual(
            ATLAS_LEVEL_UNITS["threshold16_oriented_core"],
            ATLAS_LEVEL_UNITS["radius10_candidate_incidence"],
        )
        self.assertEqual(
            ATLAS_LEVEL_UNITS["canonical_distinct_goal_pair"],
            ATLAS_LEVEL_UNITS["pair_size_compatible"],
        )
        self.assertNotEqual(
            ATLAS_LEVEL_UNITS["flexible_reachable"],
            ATLAS_LEVEL_UNITS["GF2_support"],
        )

    def test_atlas_record_rejects_a_supplied_false_decision(self) -> None:
        atlas = build_plan13_atlas(self.manifest, self.campaign)
        with self.assertRaises(ValueError):
            replace(
                atlas.decision,
                decision="scope_bounded_junction_teacher",
            )

    def test_manifest_and_campaign_cap_profiles_must_match(self) -> None:
        foreign = Plan13Manifest(replace(
            self.campaign.caps, maximum_completed_roots=652,
        ))
        with self.assertRaises(Plan13AtlasError):
            build_plan13_atlas(foreign, self.campaign)


if __name__ == "__main__":
    unittest.main()
