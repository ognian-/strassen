from dataclasses import replace
import unittest

from plan12_records import (
    Plan12CampaignShard,
    Plan12Manifest,
    Plan12RecordError,
    Plan12ResourceCaps,
)
from u3_plan12_atlas import (
    ATLAS_LEVELS,
    Plan12AtlasError,
    atlas_summary,
    build_plan12_atlas,
)
from u3_plan12_campaign import solve_representative_root


class Plan12DistanceAtlasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.row = solve_representative_root(300)
        cls.shard = Plan12CampaignShard(249, 250, (cls.row,))
        cls.manifest = Plan12Manifest(cls.shard.caps)

    def test_empty_control_has_seven_strict_levels_and_honest_coverage(self):
        atlas = build_plan12_atlas(self.manifest, self.shard)
        self.assertEqual(tuple(dict(atlas.level_counts)), ATLAS_LEVELS)
        self.assertEqual(dict(atlas.level_counts)["six_core_capacity"], 0)
        self.assertIsNone(atlas.first_nonempty_level)
        self.assertIsNone(atlas.first_empty_level_after_nonempty)
        self.assertFalse(atlas.coverage_complete)
        self.assertIsNone(atlas.global_precursor_lower_bound)
        self.assertIsNone(atlas.global_precursor_exact_minimum)
        self.assertEqual(atlas.steering.decision,
                         "continue_precursor_campaign")
        summary = atlas_summary(atlas)
        self.assertEqual(summary["decision"],
                         "continue_precursor_campaign")
        self.assertFalse(summary["coverage_complete"])
        self.assertFalse(summary["molecule_claimed"])

    def test_manifest_caps_must_match_the_campaign(self):
        foreign = Plan12Manifest(Plan12ResourceCaps(
            maximum_completed_roots=652,
        ))
        with self.assertRaises(Plan12AtlasError):
            build_plan12_atlas(foreign, self.shard)

    def test_record_layer_rejects_child_without_precursor_parent(self):
        with self.assertRaises(Plan12RecordError):
            replace(self.row, candidate_pair_count=1)


if __name__ == "__main__":
    unittest.main()
