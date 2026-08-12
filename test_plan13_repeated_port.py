"""Focused exact controls for the Plan-13 repeated-port engine."""

from __future__ import annotations

import unittest

from u3_anchor import anchored_roots
from u3_j1m6 import problem_from_root
from u3_plan11_core import aggregate_six_port_cores
from u3_plan13_repeated_port import (
    PLAN13_DIAGNOSTIC_RADIUS,
    PLAN13_RADIUS,
    base_free_orientation_control,
    incidence_witness,
    iter_census_cores_lossless,
    pair_size_ceiling,
    repeated_port_overlap_floor,
    replay_incidence_witness,
    root_port_incidence_index,
    root_repeated_port_report,
    threshold_is_complete,
    verify_two_sided_equation,
)


class Plan13RepeatedPortTests(unittest.TestCase):
    def test_radius_threshold_overlap_and_pair_theorems(self) -> None:
        self.assertEqual(PLAN13_RADIUS, 10)
        self.assertEqual(PLAN13_DIAGNOSTIC_RADIUS, 12)
        self.assertEqual({
            (weight, size): repeated_port_overlap_floor(weight, size)
            for weight in (8, 10, 12, 14, 16, 18)
            for size in (2, 6)
        }, {
            (8, 2): 0, (8, 6): 2,
            (10, 2): 1, (10, 6): 3,
            (12, 2): 2, (12, 6): 4,
            (14, 2): 3, (14, 6): 5,
            (16, 2): 4, (16, 6): 6,
            (18, 2): 5, (18, 6): 7,
        })
        self.assertTrue(threshold_is_complete(16))
        self.assertFalse(threshold_is_complete(18))
        self.assertTrue(threshold_is_complete(18, radius=12))
        self.assertFalse(threshold_is_complete(20, radius=12))
        self.assertEqual(pair_size_ceiling(2, 2), 8)
        self.assertEqual(pair_size_ceiling(2, 6), 12)
        self.assertEqual(pair_size_ceiling(6, 6), 16)

    def test_synthetic_two_sided_equation_is_genuinely_positive(self) -> None:
        first = (1 << 0) | (1 << 1)
        second = (1 << 2) | (1 << 3)
        flexible = (1 << 4) | (1 << 5)
        rho = first ^ second ^ flexible
        self.assertEqual(
            verify_two_sided_equation(rho, first, second, flexible),
            (4, 4),
        )

    def test_three_candidate_routes_and_literal_witness_replay(self) -> None:
        problem = problem_from_root(anchored_roots()[0])
        census = aggregate_six_port_cores(
            problem, residual_threshold=16,
            accepted_weights=(8, 10, 12, 14, 16),
        )
        core = next(iter_census_cores_lossless(problem, census))
        for port_index, base in enumerate(core.choices):
            index = root_port_incidence_index(0, port_index)
            args = (tuple(sorted(core.goals)), core.rho_mask,
                    base.column, core.columns)
            self.assertEqual(
                index.query_bitset(*args), index.query_direct(*args),
            )
            self.assertEqual(
                index.query_bitset(*args), index.query_subset(*args),
            )
        # The exact minimum need not be inside radius ten.  It is still a
        # replayable literal calibration witness.
        index = root_port_incidence_index(0, 0)
        eligible = index.eligible_bits(
            tuple(sorted(core.goals)), core.choices[0].column, core.columns,
        )
        candidate = next(
            option for identifier, option in enumerate(index.options)
            if eligible & (1 << identifier)
        )
        witness = incidence_witness(0, core, 0, candidate)
        self.assertTrue(replay_incidence_witness(0, witness))

    def test_root0_exact_control(self) -> None:
        report = root_repeated_port_report(0)
        self.assertEqual(report.retained_core_count, 3_200)
        self.assertEqual(report.oriented_concrete_count, 19_200)
        self.assertEqual(report.residual_weight_histogram,
                         ((12, 48), (16, 3_152)))
        self.assertEqual(report.radius10_concrete_incidence_count, 0)
        self.assertEqual(report.minimum_distance, 14)
        self.assertEqual(report.GF2_support_word_count, 0)
        self.assertTrue(replay_incidence_witness(
            0, report.minimum_witness,
        ))

    def test_root360_aggregation_is_expanded_losslessly(self) -> None:
        census = aggregate_six_port_cores(
            360, residual_threshold=16,
            accepted_weights=(8, 10, 12, 14, 16),
        )
        self.assertEqual(census.retained_core_count, 2_580)
        self.assertEqual(census.bucket_count, 2_571)
        self.assertEqual(
            sum(1 for _ in iter_census_cores_lossless(
                problem_from_root(anchored_roots()[360]), census,
            )),
            2_580,
        )
        report = root_repeated_port_report(360)
        self.assertEqual(report.oriented_concrete_count, 6 * 2_580)
        self.assertEqual(report.source_bucket_count, 6 * 2_580)

    def test_zero_core_root_has_empty_oriented_histogram(self) -> None:
        report = root_repeated_port_report(300)
        self.assertEqual(report.retained_core_count, 0)
        self.assertEqual(report.oriented_concrete_count, 0)
        self.assertEqual(report.port_oriented_histogram, ())
        self.assertEqual(report.distance_histogram, ())
        self.assertIsNone(report.minimum_distance)

    def test_base_free_and_least_base_enumerators_agree(self) -> None:
        total = 0
        for root in (0, 17, 360):
            problem = problem_from_root(anchored_roots()[root])
            census = aggregate_six_port_cores(
                problem, residual_threshold=16,
                accepted_weights=(8, 10, 12, 14, 16),
            )
            cores = []
            for core in iter_census_cores_lossless(problem, census):
                cores.append(core)
                if len(cores) == 3:
                    break
            for core in cores:
                for port_index in range(6):
                    fixed = tuple(choice for index, choice in enumerate(
                        core.choices
                    ) if index != port_index)
                    control = base_free_orientation_control(
                        problem, port_index, fixed,
                    )
                    total += control["triple_count"]
                    self.assertEqual(len(control["control_sha256"]), 64)
        self.assertGreater(total, 10_000)


if __name__ == "__main__":
    unittest.main()
