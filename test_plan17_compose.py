"""Focused exact tests for Plan 17's declared three-seed bridge."""

from __future__ import annotations

from dataclasses import replace
import unittest

from u3_plan17_compose import (
    EXPECTED_MIXED_ORBITS, EXPECTED_MIXED_TRIPLES,
    EXPECTED_OBSERVED_ORBITS, EXPECTED_OBSERVED_TRIPLES,
    EXPECTED_TOTAL_ORBITS, EXPECTED_TOTAL_TRIPLES, Plan17ComposeError,
    closure_request, compile_three_seed_campaign,
)


class Plan17ComposeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.campaign = compile_three_seed_campaign()

    def test_raw_and_orbit_populations(self) -> None:
        report = self.campaign.report
        self.assertEqual(
            report["status"],
            "complete_declared_lanes_support_word_excluded",
        )
        self.assertEqual(report["raw_core_count"], EXPECTED_TOTAL_TRIPLES)
        self.assertEqual(report["raw_lane_counts"], {
            "mixed_high_low_low": EXPECTED_MIXED_TRIPLES,
            "observed_orbit_triple": EXPECTED_OBSERVED_TRIPLES,
        })
        self.assertEqual(report["orbit_representative_count"],
                         EXPECTED_TOTAL_ORBITS)
        self.assertEqual(report["orbit_lane_counts"], {
            "observed_orbit_triple": EXPECTED_OBSERVED_ORBITS,
            "mixed_high_low_low": EXPECTED_MIXED_ORBITS,
        })
        self.assertEqual(sum(size for _, size in self.campaign.orbit_sizes),
                         EXPECTED_TOTAL_TRIPLES)

    def test_every_raw_core_is_typed_open_23(self) -> None:
        for core in self.campaign.cores:
            self.assertEqual(len(core.support_indices), 23)
            self.assertEqual(len(core.goal_pairs), 3)
            self.assertEqual(len({g for pair in core.goal_pairs for g in pair}), 6)
            self.assertTrue(core.boundary_entries)
            self.assertEqual(tuple(cell for cell, _, _
                                   in core.private_zero_target_cells),
                             tuple(cell for cell, _
                                   in core.boundary_entries))
            self.assertTrue(all(coefficient == 1
                                for _, coefficient, _
                                in core.private_zero_target_cells))
            self.assertTrue(all(owner in core.seed_indices
                                for _, _, owner
                                in core.private_zero_target_cells))
            self.assertIn(core.first_uncovered_boundary_cell,
                          {cell for cell, _, _
                           in core.private_zero_target_cells})
            self.assertTrue(core.to_data()["open_not_algorithm"])
            self.assertTrue(core.to_data()["same_support_word_excluded_over_q"])
        self.assertEqual(
            self.campaign.report["raw_private_obstructed_core_count"],
            EXPECTED_TOTAL_TRIPLES,
        )
        self.assertTrue(
            self.campaign.report[
                "all_boundary_cells_are_target_zero_private_seed_cells"
            ]
        )
        self.assertEqual(
            self.campaign.report[
                "private_seed_obstruction_size_histograms"
            ], {
                "mixed_high_low_low": {10: EXPECTED_MIXED_TRIPLES},
                "observed_orbit_triple": {18: EXPECTED_OBSERVED_TRIPLES},
            },
        )

    def test_every_representative_reaches_absorption_gate(self) -> None:
        self.assertEqual(len(self.campaign.absorption_rows),
                         EXPECTED_TOTAL_ORBITS)
        self.assertTrue(all(
            row["status"] == "complete_fixed_core_negative"
            and row["reason"]
            == "zero flexible occurrences cannot absorb a residual"
            and row["rank23_presentation"] is False
            for row in self.campaign.absorption_rows
        ))
        self.assertEqual(self.campaign.report["rank23_presentation_count"], 0)
        self.assertFalse(
            self.campaign.report["global_rank23_absence_claimed"]
        )

    def test_request_binds_anchor_and_three_seeds(self) -> None:
        request = closure_request(self.campaign.orbit_representatives[0])
        self.assertEqual(len(request.support_indices), 23)
        self.assertEqual(len(request.known_indices), 10)
        self.assertEqual(len(request.goal_pairs), 3)
        self.assertEqual(request.expected_net_deficit, 3)

    def test_mutated_goal_partition_is_rejected(self) -> None:
        core = self.campaign.cores[0]
        with self.assertRaisesRegex(Plan17ComposeError, "goal pairs"):
            replace(core, goal_pairs=(core.goal_pairs[0],) * 3)

    def test_open_state_cannot_be_relabelled_closed(self) -> None:
        core = self.campaign.cores[0]
        with self.assertRaisesRegex(Plan17ComposeError, "open-boundary"):
            replace(core, boundary_entries=())

    def test_private_obstruction_owner_mutation_is_rejected(self) -> None:
        core = self.campaign.cores[0]
        cell, coefficient, owner = core.private_zero_target_cells[0]
        forged = ((cell, coefficient, next(
            index for index in core.seed_indices if index != owner
        )),) + core.private_zero_target_cells[1:]
        with self.assertRaisesRegex(Plan17ComposeError, "open-boundary"):
            replace(core, private_zero_target_cells=forged)


if __name__ == "__main__":
    unittest.main()
