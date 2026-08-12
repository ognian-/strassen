from dataclasses import replace
import unittest

from u3_anchor import anchored_roots
from u3_j1m6 import (
    make_shard,
    problem_from_root,
    traverse_six_port_cores,
)
from u3_plan11_core import (
    PLAN11_ACCEPTED_WEIGHTS,
    Plan11CoreError,
    aggregate_six_port_cores,
    literal_interval_reference,
    plan11_core_census,
)


class Plan11Threshold18CoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        roots = anchored_roots()
        cls.root0_problem = problem_from_root(roots[0])
        cls.root300_problem = problem_from_root(roots[300])
        cls.root0 = plan11_core_census(cls.root0_problem)
        cls.root300 = plan11_core_census(cls.root300_problem)

    def test_root_zero_exact_threshold_eighteen_census(self) -> None:
        census = self.root0
        self.assertTrue(census.complete_root)
        self.assertEqual(census.retained_core_count, 4_784)
        self.assertEqual(census.residual_weight_histogram, (
            (12, 48),
            (16, 3_152),
            (18, 1_584),
        ))
        self.assertEqual(census.weight_nu_c_histogram, (
            (12, 0, 48),
            (16, 1, 3_152),
            (18, 2, 1_584),
        ))
        self.assertEqual(
            census.visited_leaf_count + census.permanent_pruned_core_count,
            census.total_core_count,
        )
        self.assertEqual(
            sum(bucket.multiplicity for bucket in census.buckets),
            census.retained_core_count,
        )

    def test_root_three_hundred_is_exactly_empty_through_eighteen(self) -> None:
        census = self.root300
        self.assertTrue(census.complete_root)
        self.assertEqual(census.total_core_count, 31_474_080)
        self.assertEqual(census.processed_core_count, census.total_core_count)
        self.assertEqual(census.permanent_pruned_core_count,
                         census.total_core_count)
        self.assertEqual(census.visited_leaf_count, 0)
        self.assertEqual(census.retained_core_count, 0)
        self.assertEqual(census.buckets, ())
        self.assertEqual(census.residual_weight_histogram, ())
        self.assertEqual(census.weight_nu_c_histogram, ())

    def test_weight_twelve_is_exactly_the_plan10_low_profile_stratum(self) -> None:
        weight_twelve = tuple(
            bucket for bucket in self.root0.buckets
            if bucket.residual_weight == 12
        )
        self.assertEqual(sum(bucket.multiplicity for bucket in weight_twelve), 48)
        self.assertTrue(weight_twelve)
        self.assertTrue(all(
            bucket.nu_c == bucket.nu_222 == 0
            and bucket.profiles.count("222") == 0
            and sum(bucket.profile_counts) == 6
            for bucket in weight_twelve
        ))
        self.assertTrue(all(
            bucket.nu_c >= 1
            for bucket in self.root0.buckets
            if bucket.residual_weight in (14, 16, 18)
        ))

    def test_first_ordinal_reconstructs_literal_tuple(self) -> None:
        # Replay a deterministic spread, including both endpoints and every
        # residual/profile stratum, through the pre-existing public unranker.
        buckets = self.root0.buckets
        indices = tuple(sorted({
            0,
            len(buckets) - 1,
            *(range(0, len(buckets), 521)),
            *(next(index for index, bucket in enumerate(buckets)
                    if bucket.residual_weight == weight)
              for weight in (12, 16, 18)),
        }))
        for index in indices:
            bucket = buckets[index]
            core = bucket.replay_first(self.root0_problem)
            self.assertTrue(bucket.matches(core))
            self.assertEqual(core.ordinal, bucket.replay_cursor)
            self.assertEqual(core.columns, bucket.first_columns)
            self.assertEqual(core.goals, bucket.first_goal_assignment)

        bucket = buckets[0]
        with self.assertRaises(Plan11CoreError):
            replace(bucket, first_ordinal=bucket.first_ordinal + 1).replay_first(
                self.root0_problem
            )

    def test_literal_unranking_and_streaming_aggregation_agree(self) -> None:
        first = min(
            bucket.first_ordinal for bucket in self.root0.buckets
            if bucket.residual_weight == 12
        )
        start = max(0, first - 24)
        stop = min(self.root0.total_core_count, first + 40)
        streamed = aggregate_six_port_cores(
            self.root0_problem,
            start=start,
            stop=stop,
            use_permanent_prune=False,
        )
        literal = literal_interval_reference(
            self.root0_problem,
            start=start,
            stop=stop,
        )
        self.assertEqual(streamed.buckets, literal)
        self.assertEqual(streamed.processed_core_count, stop - start)
        self.assertEqual(streamed.visited_leaf_count, stop - start)
        self.assertEqual(streamed.permanent_pruned_core_count, 0)

    def test_threshold_seven_and_twelve_match_existing_traversal(self) -> None:
        first = min(
            bucket.first_ordinal for bucket in self.root0.buckets
            if bucket.residual_weight == 12
        )
        start = max(0, first - 24)
        stop = min(self.root0.total_core_count, first + 40)
        shard = make_shard(self.root0_problem, start=start, stop=stop)
        for threshold, accepted in (
            (7, tuple(range(8))),
            (12, (8, 10, 12)),
        ):
            aggregate = aggregate_six_port_cores(
                self.root0_problem,
                start=start,
                stop=stop,
                residual_threshold=threshold,
                accepted_weights=accepted,
                use_permanent_prune=False,
            )
            existing = traverse_six_port_cores(
                self.root0_problem,
                shard,
                residual_threshold=threshold,
                accepted_weights=accepted,
                use_permanent_prune=False,
            )
            self.assertEqual(
                aggregate.retained_core_count,
                existing.emitted_core_count,
            )
            self.assertEqual(
                aggregate.residual_weight_histogram,
                existing.visited_residual_weight_histogram
                if existing.emitted_core_count == existing.visited_leaf_count
                else tuple(sorted({
                    weight: sum(
                        core.rho_mask.bit_count() == weight
                        for core in existing.emitted_cores
                    )
                    for weight in accepted
                    if any(core.rho_mask.bit_count() == weight
                           for core in existing.emitted_cores)
                }.items())),
            )
            self.assertEqual(
                tuple(
                    bucket for bucket in aggregate.buckets
                ),
                literal_interval_reference(
                    self.root0_problem,
                    start=start,
                    stop=stop,
                    residual_threshold=threshold,
                    accepted_weights=accepted,
                ),
            )

    def test_plan11_entry_point_binds_the_declared_weight_lanes(self) -> None:
        self.assertEqual(self.root0.residual_threshold, 18)
        self.assertEqual(self.root0.accepted_weights, PLAN11_ACCEPTED_WEIGHTS)
        self.assertEqual(PLAN11_ACCEPTED_WEIGHTS, (8, 10, 12, 14, 16, 18))
        self.assertNotIn(8, dict(self.root0.residual_weight_histogram))
        self.assertNotIn(10, dict(self.root0.residual_weight_histogram))
        self.assertNotIn(14, dict(self.root0.residual_weight_histogram))


if __name__ == "__main__":
    unittest.main()
