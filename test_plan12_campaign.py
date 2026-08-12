"""Focused execution tests for the streamed Plan-12 campaign."""

from __future__ import annotations

from types import SimpleNamespace
import unittest
from unittest.mock import patch

from plan12_records import (
    Plan12CampaignShard,
    Plan12ResourceCaps,
    representative_ordinals,
)
from test_plan12_records import empty_row
from u3_plan12_campaign import (
    Plan12CampaignError,
    _candidate_pairs,
    _conditional_downstream,
    resume_leader_shard,
    run_leader_shard,
    solve_representative_root,
    verify_campaign_shard,
)


class Plan12CampaignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Root 300 is the inexpensive real empty-census control; root 0 is the
        # literal sharp distance-13 control inherited from Plan 11.
        cls.root300 = solve_representative_root(300, verify_routes=True)
        cls.root0 = solve_representative_root(0)

    def test_real_root300_empty_control(self) -> None:
        row = self.root300
        self.assertEqual(row.root_ordinal, 300)
        self.assertEqual(row.retained_core_count, 0)
        self.assertEqual(row.shadow_count, 0)
        self.assertEqual(row.index_query_count, 0)
        self.assertIsNone(row.threshold18_minimum_distance)
        self.assertTrue(row.precursor_empty)
        self.assertTrue(row.downstream_complete)
        self.assertEqual(type(row).from_data(row.to_data()), row)

    def test_real_root0_replays_distance13_and_skips_downstream(self) -> None:
        row = self.root0
        self.assertEqual(row.root_ordinal, 0)
        self.assertEqual(row.retained_core_count, 4_784)
        self.assertEqual(row.source_bucket_count, 4_784)
        self.assertEqual(row.shadow_count, 4_784)
        self.assertEqual(row.index_query_count, 9_568)
        self.assertEqual(row.threshold18_minimum_distance, 13)
        self.assertIsNotNone(row.minimum_witness)
        self.assertEqual(row.minimum_witness.distance, 13)  # type: ignore[union-attr]
        self.assertEqual(row.radius11_enumerator, (0, 0, 0, 0, 0, 0))
        self.assertEqual(row.candidate_pair_count, 0)
        self.assertEqual(row.GF2_support_word_count, 0)

    def test_candidate_self_join_is_unordered_distinct_goal_and_aligned(self) -> None:
        rows = (
            SimpleNamespace(shadow_sha256="s", source_bucket_count=2,
                            rho_mask=0, buffer_goal=1, buffer_mask=0b111),
            # Same goal: excluded even though its mask aligns.
            SimpleNamespace(shadow_sha256="s", source_bucket_count=2,
                            rho_mask=0, buffer_goal=1, buffer_mask=0b111),
            # Different goal/equal mask: accepted and syndrome zero.
            SimpleNamespace(shadow_sha256="s", source_bucket_count=2,
                            rho_mask=0, buffer_goal=2, buffer_mask=0b111),
        )
        candidate, aligned, active = _candidate_pairs(
            SimpleNamespace(incidences=rows)
        )
        self.assertEqual(candidate, 4)
        self.assertEqual(aligned, 4)
        self.assertEqual(active, frozenset({"s"}))

        inconsistent = rows + (SimpleNamespace(
            shadow_sha256="s", source_bucket_count=3, rho_mask=0,
            buffer_goal=3, buffer_mask=0b111,
        ),)
        with self.assertRaises(Plan12CampaignError):
            _candidate_pairs(SimpleNamespace(incidences=inconsistent))

    def test_empty_precursor_route_never_constructs_downstream_factors(self) -> None:
        with patch("u3_plan12_campaign.precursor_shadows") as shadows, patch(
            "u3_plan12_campaign.join_core_bucket"
        ) as join:
            result = _conditional_downstream(
                SimpleNamespace(root_ordinal=0, buckets=()),
                SimpleNamespace(incidences=()), Plan12ResourceCaps(),
            )
        self.assertEqual(result, (0, 0, 0, 0, 0, 0, 0, 0, True))
        shadows.assert_not_called()
        join.assert_not_called()

    def test_candidate_cap_fails_before_downstream_construction(self) -> None:
        rows = (
            SimpleNamespace(shadow_sha256="s", source_bucket_count=2,
                            rho_mask=0, buffer_goal=1, buffer_mask=0b111),
            SimpleNamespace(shadow_sha256="s", source_bucket_count=2,
                            rho_mask=0, buffer_goal=2, buffer_mask=0b111),
        )
        caps = Plan12ResourceCaps(maximum_candidate_pairs=1)
        with patch("u3_plan12_campaign.precursor_shadows") as shadows:
            with self.assertRaises(Plan12CampaignError):
                _conditional_downstream(
                    SimpleNamespace(root_ordinal=0, buckets=()),
                    SimpleNamespace(incidences=rows), caps,
                )
        shadows.assert_not_called()

    def test_committed_root_cap_frontier_resume_and_order(self) -> None:
        caps = Plan12ResourceCaps(maximum_completed_roots=1)

        def fake_run(ordinals, *, workers, caps):
            leaders = representative_ordinals()
            lookup = {ordinal: index for index, ordinal in enumerate(leaders)}
            return tuple(empty_row(lookup[ordinal]) for ordinal in ordinals)

        with patch("u3_plan12_campaign._run_ordinals", side_effect=fake_run):
            first = run_leader_shard(0, 3, workers=1, caps=caps)
            self.assertFalse(first.complete)
            self.assertEqual(first.next_leader_index, 1)
            second = resume_leader_shard(first)
            self.assertFalse(second.complete)
            self.assertEqual(second.next_leader_index, 2)
            final = resume_leader_shard(second)
        self.assertTrue(final.complete)
        self.assertEqual(tuple(row.root_ordinal for row in final.rows),
                         representative_ordinals()[:3])
        self.assertTrue(verify_campaign_shard(final))

    def test_zero_commit_frontier_and_worker_validation(self) -> None:
        shard = run_leader_shard(0, 1, maximum_committed_roots=0)
        self.assertEqual(shard.rows, ())
        self.assertEqual(shard.frontier.next_leader_index, 0)  # type: ignore[union-attr]
        with self.assertRaises(Plan12CampaignError):
            run_leader_shard(
                0, 1, workers=0, maximum_committed_roots=0,
            )

    def test_noncompletion_cap_returns_first_uncommitted_frontier(self) -> None:
        # Root 300 exceeds this transition cap.  The cap is operational only:
        # the root is not committed and cannot become a mathematical zero.
        caps = Plan12ResourceCaps(maximum_core_transitions=1_000_000)
        shard = run_leader_shard(249, 250, workers=1, caps=caps)
        self.assertFalse(shard.complete)
        self.assertEqual(shard.rows, ())
        self.assertEqual(shard.frontier.next_leader_index, 249)  # type: ignore[union-attr]

    def test_resume_rejects_complete_shards(self) -> None:
        shard = Plan12CampaignShard(0, 1, (empty_row(0),))
        with self.assertRaises(Plan12CampaignError):
            resume_leader_shard(shard)


if __name__ == "__main__":
    unittest.main()
