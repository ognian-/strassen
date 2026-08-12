from dataclasses import replace
from math import comb, factorial
import os
import unittest

from u3_anchor import anchored_roots
from u3_branch import stable_digest
from u3_h8_projection import (
    CAPACITY_CENSUS_RAW_ROOT_COUNT,
    EXPECTED_H8_AGGREGATES,
    EXPECTED_H8_CONTROL_ROWS,
    EXPECTED_H8_INVENTORY_SHA256,
    EXPECTED_H8_REPEATED_BY_BOUNDARY_ORDINAL,
    FINAL_FIVE_FLEXIBLE_WEIGHTS,
    H8_FULL_MASK_SOLVER_LAUNCHED,
    CapacityBound,
    CapacityCensusProvenance,
    H8ModeCounts,
    H8ProjectionError,
    H8SpecialProfileMarginals,
    REPEATED_PORT_SPECIAL_PROFILE_COMPOSITIONS,
    SPECIAL_PROFILES,
    TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS,
    _mode_counts_from_signature,
    _special_profile_marginals_from_signature,
    all_root_h8_inventories,
    capacity_bounds,
    capacity_sidecar_report,
    h8_projection_report,
    independent_direct_mode_counts,
    root_h8_inventory,
)
from u3_margin_core import root_port_spectrum


RUN_EXTENDED = os.environ.get("PLAN10_EXTENDED") == "1"


class Plan10H8ProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.root = anchored_roots()[0]
        cls.spectrum = root_port_spectrum(cls.root)
        cls.inventory = root_h8_inventory(cls.root, cls.spectrum)

    def test_root_zero_modes_partition_every_h8_coefficient_lane(self) -> None:
        self.assertEqual(
            self.inventory.modes.two_buffer_by_nu222,
            EXPECTED_H8_CONTROL_ROWS[0][0],
        )
        self.assertEqual(
            self.inventory.modes.repeated_port_by_port_and_nu222,
            EXPECTED_H8_CONTROL_ROWS[0][1],
        )
        for nu222, projected in enumerate(
            self.inventory.spectrum_quotient_by_nu222
        ):
            quotient, remainder = divmod(
                self.spectrum.coefficient(8, nu222), 25 ** 5,
            )
            self.assertEqual(remainder, 0)
            self.assertEqual(projected, quotient)
            self.assertEqual(
                projected,
                self.inventory.modes.two_buffer_by_nu222[nu222]
                + self.inventory.modes.repeated_port_by_nu222[nu222],
            )

    def test_independent_terminal_state_recurrence_agrees(self) -> None:
        independent = independent_direct_mode_counts(self.spectrum.projections)
        self.assertEqual(independent, self.inventory.modes)

    def test_repeated_port_triples_are_unordered_not_base_pointed(self) -> None:
        # Thirteen abstract goals each have one low-color option in every
        # category.  The repeated mode is: choose an unordered distinguished
        # triple, choose its port, then inject the other five labeled ports
        # into five of the ten remaining goals.
        signature = tuple((1, 0, ((1, 0),) * 6) for _ in range(13))
        modes = _mode_counts_from_signature(signature)
        two_buffer_expected = comb(13, 2) * factorial(11) // factorial(5)
        repeated_expected = (
            6 * comb(13, 3) * factorial(10) // factorial(5)
        )
        repeated_per_port = repeated_expected // 6
        self.assertEqual(modes.two_buffer_by_nu222,
                         (two_buffer_expected,) + (0,) * 8)
        self.assertEqual(
            modes.repeated_port_by_port_and_nu222,
            ((repeated_per_port,) + (0,) * 8,) * 6,
        )
        self.assertEqual(modes.repeated_port_by_nu222,
                         (repeated_expected,) + (0,) * 8)
        self.assertNotEqual(modes.repeated_port_by_nu222[0],
                            3 * repeated_expected)

    def test_selected_profile_marginals_are_minimal_and_conservative(self) -> None:
        profiles = self.inventory.special_profiles
        self.assertEqual(SPECIAL_PROFILES, ("122", "212", "221", "222"))
        self.assertEqual(len(TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS), 10)
        self.assertEqual(len(REPEATED_PORT_SPECIAL_PROFILE_COMPOSITIONS), 20)
        self.assertEqual(
            sum(profiles.two_buffer_by_zero_profile_multiset),
            self.inventory.modes.two_buffer_population,
        )
        for profile_row, nu222_row in zip(
            profiles.repeated_port_by_port_and_triple_profile_multiset,
            self.inventory.modes.repeated_port_by_port_and_nu222,
        ):
            self.assertEqual(sum(profile_row), sum(nu222_row))

    def test_synthetic_profile_multisets_have_unordered_pair_and_triple_factors(
        self,
    ) -> None:
        profile_counts = (1, 1, 1, 1)
        signature = tuple(
            (profile_counts, (profile_counts,) * 6) for _ in range(13)
        )
        marginals = _special_profile_marginals_from_signature(signature)

        port_completion = factorial(11) // factorial(5) * 4 ** 6
        same_pair = comb(13, 2) * port_completion
        distinct_pair = 2 * same_pair
        pair_counts = dict(zip(
            TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS,
            marginals.two_buffer_by_zero_profile_multiset,
        ))
        self.assertEqual(pair_counts[(2, 0, 0, 0)], same_pair)
        self.assertEqual(pair_counts[(1, 1, 0, 0)], distinct_pair)

        other_port_completion = factorial(10) // factorial(5) * 4 ** 5
        same_triple = comb(13, 3) * other_port_completion
        triple_counts = dict(zip(
            REPEATED_PORT_SPECIAL_PROFILE_COMPOSITIONS,
            marginals.repeated_port_by_port_and_triple_profile_multiset[0],
        ))
        self.assertEqual(triple_counts[(3, 0, 0, 0)], same_triple)
        self.assertEqual(triple_counts[(2, 1, 0, 0)], 3 * same_triple)
        self.assertEqual(triple_counts[(1, 1, 1, 0)], 6 * same_triple)

    def test_selected_profile_mutations_cannot_break_conservation_or_binding(
        self,
    ) -> None:
        profiles = self.inventory.special_profiles
        corrupted_two = list(profiles.two_buffer_by_zero_profile_multiset)
        corrupted_two[0] += 1
        corrupted = H8SpecialProfileMarginals(
            tuple(corrupted_two),
            profiles.repeated_port_by_port_and_triple_profile_multiset,
        )
        with self.assertRaises(H8ProjectionError):
            replace(self.inventory, special_profiles=corrupted)
        with self.assertRaises(H8ProjectionError):
            replace(self.inventory, special_profile_rows_sha256="0" * 64)

        swapped_rows = list(
            profiles.repeated_port_by_port_and_triple_profile_multiset
        )
        swapped_rows[0], swapped_rows[4] = swapped_rows[4], swapped_rows[0]
        swapped = H8SpecialProfileMarginals(
            profiles.two_buffer_by_zero_profile_multiset,
            tuple(swapped_rows),
        )
        rebound_digest = stable_digest({
            "schema": "plan10_h8_special_profile_marginals_v1",
            "root_ordinal": self.inventory.root_ordinal,
            "boundary_cells": list(self.inventory.boundary_cells),
            "marginals": swapped.to_data(self.inventory.boundary_cells),
        })
        with self.assertRaises(H8ProjectionError):
            replace(
                self.inventory,
                special_profiles=swapped,
                special_profile_rows_sha256=rebound_digest,
            )

    def test_capacity_sidecar_is_only_the_frozen_weight_inequality(self) -> None:
        rows = capacity_bounds()
        self.assertEqual(
            tuple((row.mode, row.extra_mask_sizes,
                   row.precursor_weight_ceiling) for row in rows),
            (
                ("two_buffer", (3, 3), 10),
                ("two_buffer", (3, 7), 14),
                ("two_buffer", (7, 7), 18),
                ("repeated_port", (2, 2), 8),
                ("repeated_port", (2, 6), 12),
                ("repeated_port", (6, 6), 16),
            ),
        )
        self.assertEqual(FINAL_FIVE_FLEXIBLE_WEIGHTS, (0, 2, 4))
        report = capacity_sidecar_report({8: 2, 12: 3, 18: 5})
        self.assertEqual(report["survivors_by_mode"], {
            "two_buffer": 10, "repeated_port": 5,
        })
        self.assertFalse(report["capacity_exclusion_authorized"])
        self.assertFalse(report["h8_full_mask_solver_launched"])
        self.assertFalse(H8_FULL_MASK_SOLVER_LAUNCHED)
        ungrounded = capacity_sidecar_report({}, coverage_complete=True)
        self.assertFalse(ungrounded["capacity_exclusion_authorized"])
        self.assertTrue(ungrounded["ungrounded_complete_claim_ignored"])
        self.assertFalse(capacity_sidecar_report(
            None, coverage_complete=True,
        )["capacity_exclusion_authorized"])

        source = stable_digest({"test": "complete weight-18 census"})
        complete = CapacityCensusProvenance.create(
            {},
            coverage_kind="literal_all_roots",
            completed_raw_root_count=CAPACITY_CENSUS_RAW_ROOT_COUNT,
            residual_weight_ceiling=18,
            source_coverage_sha256=source,
        )
        grounded = capacity_sidecar_report(census_provenance=complete)
        self.assertTrue(grounded["coverage_complete"])
        self.assertTrue(grounded["capacity_exclusion_authorized"])
        self.assertEqual(grounded["census_sha256"], complete.census_sha256)

        partial = CapacityCensusProvenance.create(
            {},
            coverage_kind="verified_orbit_transport",
            completed_raw_root_count=CAPACITY_CENSUS_RAW_ROOT_COUNT - 1,
            residual_weight_ceiling=18,
            source_coverage_sha256=stable_digest({"test": "partial census"}),
        )
        self.assertFalse(capacity_sidecar_report(
            census_provenance=partial,
        )["capacity_exclusion_authorized"])
        shallow = CapacityCensusProvenance.create(
            {},
            coverage_kind="literal_all_roots",
            completed_raw_root_count=CAPACITY_CENSUS_RAW_ROOT_COUNT,
            residual_weight_ceiling=17,
            source_coverage_sha256=stable_digest({"test": "shallow census"}),
        )
        self.assertFalse(capacity_sidecar_report(
            census_provenance=shallow,
        )["capacity_exclusion_authorized"])
        populated = CapacityCensusProvenance.create(
            {18: 1},
            coverage_kind="literal_all_roots",
            completed_raw_root_count=CAPACITY_CENSUS_RAW_ROOT_COUNT,
            residual_weight_ceiling=18,
            source_coverage_sha256=stable_digest({"test": "one survivor"}),
        )
        self.assertFalse(capacity_sidecar_report(
            census_provenance=populated,
        )["capacity_exclusion_authorized"])

    def test_capacity_records_reject_scope_changing_mutations(self) -> None:
        row = capacity_bounds()[0]
        with self.assertRaises(H8ProjectionError):
            replace(row, precursor_weight_ceiling=11)
        with self.assertRaises(H8ProjectionError):
            CapacityBound("full_mask", (3, 3), 10)
        with self.assertRaises(H8ProjectionError):
            row.admits(-1)

        census = CapacityCensusProvenance.create(
            {},
            coverage_kind="literal_all_roots",
            completed_raw_root_count=CAPACITY_CENSUS_RAW_ROOT_COUNT,
            residual_weight_ceiling=18,
            source_coverage_sha256=stable_digest({"test": "mutation"}),
        )
        with self.assertRaises(H8ProjectionError):
            replace(census, residual_weight_ceiling=17)
        with self.assertRaises(H8ProjectionError):
            replace(census, census_sha256="0" * 64)
        with self.assertRaises(H8ProjectionError):
            replace(census, source_coverage_sha256="0" * 64)
        with self.assertRaises(H8ProjectionError):
            capacity_sidecar_report(
                {18: 1}, census_provenance=census,
            )

    def test_physical_repeated_port_rows_cannot_be_permuted_or_conflated(self) -> None:
        modes = self.inventory.modes
        swapped = H8ModeCounts(
            modes.two_buffer_by_nu222,
            tuple(reversed(modes.repeated_port_by_port_and_nu222)),
        )
        with self.assertRaises(H8ProjectionError):
            replace(self.inventory, modes=swapped)
        with self.assertRaises(H8ProjectionError):
            H8ModeCounts(
                modes.two_buffer_by_nu222,
                (modes.repeated_port_by_nu222,),
            )
        with self.assertRaises(H8ProjectionError):
            replace(self.inventory,
                    boundary_cells=tuple(reversed(self.inventory.boundary_cells)))

    @unittest.skipUnless(
        RUN_EXTENDED,
        "set PLAN10_EXTENDED=1 for the complete 7,633-root inventory",
    )
    def test_extended_all_root_inventory_and_independent_controls(self) -> None:
        rows = all_root_h8_inventories()
        self.assertEqual(len(rows), 7_633)
        report = h8_projection_report()
        self.assertEqual(report["root_rows_sha256"],
                         EXPECTED_H8_INVENTORY_SHA256)
        self.assertEqual(
            tuple(report["two_buffer_by_nu222"]),
            EXPECTED_H8_AGGREGATES["two_buffer_by_nu222"],
        )
        self.assertEqual(
            tuple(report["repeated_port_by_nu222"]),
            EXPECTED_H8_AGGREGATES["repeated_port_by_nu222"],
        )
        self.assertEqual(
            tuple(tuple(row) for row in
                  report["repeated_port_by_boundary_ordinal_and_nu222"]),
            EXPECTED_H8_REPEATED_BY_BOUNDARY_ORDINAL,
        )
        self.assertEqual(
            tuple(report["projected_h8_by_nu222"]),
            EXPECTED_H8_AGGREGATES["projected_h8_by_nu222"],
        )
        self.assertFalse(report["h8_full_mask_solver_launched"])
        for ordinal in (0, 300, 7_632):
            spectrum = root_port_spectrum(anchored_roots()[ordinal])
            self.assertEqual(
                independent_direct_mode_counts(spectrum.projections),
                rows[ordinal].modes,
            )


if __name__ == "__main__":
    unittest.main()
