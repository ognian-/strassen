"""Focused streamed-campaign tests independent of the expensive producer."""

from __future__ import annotations

from types import SimpleNamespace
import unittest
from unittest.mock import patch

from plan13_records import (
    Plan13CampaignShard,
    Plan13ResourceCaps,
    representative_ordinals,
)
from test_plan13_records import diagnostic_row, digest, empty_row
from u3_anchor import anchored_roots
from u3_j1m6 import problem_from_root
from u3_plan13_campaign import (
    Plan13CampaignError,
    Plan13CapReached,
    _conditional_coefficient_ledger,
    _estimated_root_cost,
    _run_ordinals,
    _support_row_from_report,
    campaign_summary,
    resume_diagnostic_shard,
    resume_leader_shard,
    run_diagnostic_shard,
    run_full_representative_campaign,
    run_leader_shard,
    verify_campaign_shard,
)


def empty_report(root_ordinal: int = 0) -> SimpleNamespace:
    problem = problem_from_root(anchored_roots()[root_ordinal])
    return SimpleNamespace(
        root_ordinal=root_ordinal,
        problem_sha256=problem.problem_sha256,
        complete_root=True,
        census_sha256=digest(f"census-{root_ordinal}"),
        report_sha256=digest(f"report-{root_ordinal}"),
        total_core_count=10,
        processed_core_count=10,
        permanent_pruned_core_count=10,
        visited_leaf_count=0,
        retained_core_count=0,
        oriented_concrete_count=0,
        source_bucket_count=0,
        shadow_count=0,
        residual_weight_histogram=(),
        weight_nu222_histogram=(),
        port_oriented_histogram=(),
        radius10_enumerator=(0, 0, 0, 0, 0, 0),
        radius10_shadow_incidence_count=0,
        radius10_concrete_incidence_count=0,
        distance_histogram=(),
        overlap_histogram=(),
        minimum_distance=None,
        minimum_witness=None,
        candidate_pair_count=0,
        pair_size_compatible_count=0,
        pair_xor_low_band_count=0,
        flexible_reachable_count=0,
        GF2_support_word_count=0,
        support_replay_count=0,
        first_support_word_sha256=None,
        downstream_complete=True,
        core_transitions=7,
        index_query_count=0,
    )


class Plan13CampaignTests(unittest.TestCase):
    def test_empty_report_commits_and_skips_coefficient_work(self) -> None:
        report = empty_report(0)
        self.assertEqual(
            _conditional_coefficient_ledger(report, Plan13ResourceCaps()),
            (0, 0, 0, 0, True),
        )
        row = _support_row_from_report(0, report, Plan13ResourceCaps())
        self.assertEqual(row.root_ordinal, 0)
        self.assertTrue(row.support_empty)
        self.assertTrue(row.coefficient_complete)
        self.assertEqual(type(row).from_data(row.to_data()), row)

    def test_positive_support_without_algebra_route_is_honest_frontier(self) -> None:
        report = SimpleNamespace(GF2_support_word_count=2)
        self.assertEqual(
            _conditional_coefficient_ledger(report, Plan13ResourceCaps()),
            (0, 0, 0, 0, False),
        )
        report.coefficient_attempt_count = 2
        report.coefficient_positive_count = 0
        report.coefficient_negative_count = 1
        report.coefficient_unknown_count = 1
        report.coefficient_complete = False
        self.assertEqual(
            _conditional_coefficient_ledger(report, Plan13ResourceCaps()),
            (2, 0, 1, 1, False),
        )
        report.coefficient_attempt_count = 3
        with self.assertRaises(Plan13CampaignError):
            _conditional_coefficient_ledger(report, Plan13ResourceCaps())

    def test_operational_cap_leaves_first_root_uncommitted(self) -> None:
        report = empty_report(0)
        report.radius10_concrete_incidence_count = 2
        caps = Plan13ResourceCaps(maximum_candidate_incidences=1)
        with self.assertRaises(Plan13CapReached):
            _support_row_from_report(0, report, caps)

    def test_committed_root_cap_frontier_resume_and_order(self) -> None:
        caps = Plan13ResourceCaps(maximum_completed_roots=1)
        leaders = representative_ordinals()
        lookup = {ordinal: index for index, ordinal in enumerate(leaders)}

        def fake_run(ordinals, **kwargs):
            return tuple(empty_row(lookup[ordinal]) for ordinal in ordinals)

        with patch("u3_plan13_campaign._run_ordinals", side_effect=fake_run):
            first = run_leader_shard(0, 3, caps=caps)
            self.assertFalse(first.complete)
            self.assertEqual(first.next_leader_index, 1)
            second = resume_leader_shard(first)
            self.assertEqual(second.next_leader_index, 2)
            final = resume_leader_shard(second)
        self.assertTrue(final.complete)
        self.assertEqual(tuple(row.root_ordinal for row in final.rows),
                         leaders[:3])
        self.assertTrue(verify_campaign_shard(final))

    def test_solver_cap_discards_later_work_and_keeps_prefix(self) -> None:
        leaders = representative_ordinals()[:3]
        lookup = {ordinal: index for index, ordinal in enumerate(
            representative_ordinals()
        )}
        outputs = [
            empty_row(lookup[leaders[0]]),
            Plan13CapReached("cap"),
            empty_row(lookup[leaders[2]]),
        ]

        def solve(*args, **kwargs):
            value = outputs.pop(0)
            if type(value) is Plan13CapReached:
                raise value
            return value

        with patch("u3_plan13_campaign.solve_representative_root",
                   side_effect=solve):
            rows = _run_ordinals(
                leaders, workers=1, caps=Plan13ResourceCaps(),
            )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].root_ordinal, leaders[0])

    def test_zero_commit_and_worker_validation(self) -> None:
        shard = run_leader_shard(0, 1, maximum_committed_roots=0)
        self.assertEqual(shard.rows, ())
        self.assertEqual(shard.frontier.next_leader_index, 0)  # type: ignore[union-attr]
        with self.assertRaises(Plan13CampaignError):
            run_leader_shard(0, 1, workers=0,
                             maximum_committed_roots=0)

    def test_cost_scheduling_restores_canonical_rows_before_hashing(self) -> None:
        leaders = representative_ordinals()

        def fake_run(ordinals, **kwargs):
            # The producer gets a cost order but rows return in that order.
            self.assertNotEqual(tuple(ordinals), leaders)
            lookup = {ordinal: index for index, ordinal in enumerate(leaders)}
            return tuple(empty_row(lookup[ordinal]) for ordinal in ordinals)

        costs = {leaders[0]: (-1, leaders[0]), leaders[1]: (-3, leaders[1])}
        costs.update({ordinal: (-2, ordinal) for ordinal in leaders[2:]})
        with patch("u3_plan13_campaign._estimated_root_cost",
                   side_effect=lambda ordinal: costs[ordinal]), patch(
            "u3_plan13_campaign._run_ordinals", side_effect=fake_run,
        ):
            shard = run_full_representative_campaign(
                workers=24, schedule_largest_first=True,
            )
        self.assertTrue(shard.complete)
        self.assertEqual(tuple(row.root_ordinal for row in shard.rows), leaders)

    def test_diagnostic_has_independent_frontier_and_support_binding(self) -> None:
        support = Plan13CampaignShard(0, 2, (empty_row(0), empty_row(1)))
        leaders = representative_ordinals()
        lookup = {ordinal: index for index, ordinal in enumerate(leaders)}

        def fake_run(ordinals, **kwargs):
            return tuple(diagnostic_row(lookup[ordinal]) for ordinal in ordinals)

        with patch("u3_plan13_campaign._run_ordinals", side_effect=fake_run):
            first = run_diagnostic_shard(
                support, 0, 2, maximum_committed_roots=1,
            )
            self.assertFalse(first.complete)
            final = resume_diagnostic_shard(support, first)
        self.assertTrue(final.complete)
        self.assertEqual(final.support_campaign_rows_sha256,
                         support.rows_sha256)
        self.assertEqual(final.aggregates[
            "distance12_concrete_incidence_count"
        ], 2)
        self.assertEqual(campaign_summary(support, final)[
            "diagnostic"
        ]["aggregates"]["row_count"], 2)

        nonempty = SimpleNamespace(
            complete=True, aggregates={"GF2_support_word_count": 1},
        )
        with self.assertRaises(Plan13CampaignError):
            run_diagnostic_shard(nonempty, 0, 1)  # type: ignore[arg-type]

    def test_resume_rejects_complete_support_shard(self) -> None:
        with self.assertRaises(Plan13CampaignError):
            resume_leader_shard(
                Plan13CampaignShard(0, 1, (empty_row(0),))
            )


if __name__ == "__main__":
    unittest.main()
