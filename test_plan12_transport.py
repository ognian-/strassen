from __future__ import annotations

from dataclasses import replace
import unittest

from u3_anchor import anchored_roots
from u3_j1m6 import problem_from_root
from u3_plan10_transport import RootTransport, anchor_root_transports
from u3_plan12_precursor import root_precursor_report
from u3_plan12_transport import (
    PLAN12_CONTROL_ARROW_COUNT,
    PLAN12_EXACT_EMPTY_LOWER_BOUND,
    LiteralPrecursorState,
    Plan12TransportError,
    plan12_transport_control_arrows,
    plan12_transport_control_report,
    plan12_transport_report,
    precursor_state_from_witness,
    precursor_transport_control_state,
    transport_complete_precursor_closure,
    transport_minimum_precursor,
    transport_precursor_state,
)
from u3_symmetry import column_permutation


def _map_mask(mask: int, permutation: tuple[int, ...]) -> int:
    output = 0
    value = mask
    while value:
        bit = value & -value
        output |= 1 << permutation[bit.bit_length() - 1]
        value ^= bit
    return output


class Plan12PrecursorTransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.controls = plan12_transport_control_arrows()
        cls.arrow = cls.controls[0]
        cls.source = precursor_transport_control_state(
            cls.arrow.representative_ordinal
        )
        cls.mapped = transport_precursor_state(cls.arrow, cls.source)
        cls.reverse = RootTransport(
            cls.arrow.target_ordinal,
            cls.arrow.representative_ordinal,
            cls.arrow.symmetry.inverse(),
        )

        # The real threshold-18 minimum is a different authority from the
        # cheap fixed-core states used by the 24-arrow transport battery.
        cls.root0_report = root_precursor_report(0)
        cls.root0_arrow = next(
            row for row in anchor_root_transports()
            if row.representative_ordinal == 0
            and row.target_ordinal != 0
        )

    def test_authority_report_separates_group_arrows_and_test_battery(self) -> None:
        report = plan12_transport_report()
        self.assertEqual(report["anchor_stabilizer_order"], 12)
        self.assertEqual(report["canonical_root_arrow_count"], 7_633)
        self.assertEqual(report["orbit_count"], 653)
        self.assertEqual(
            report["orbit_size_histogram"], {1: 1, 4: 3, 6: 28, 12: 621}
        )
        self.assertEqual(report["control_arrow_count"], 24)
        self.assertTrue(
            report["control_arrows_are_test_battery_not_group_order"]
        )
        self.assertTrue(report["literal_precursor_states_transportable"])
        self.assertTrue(report["complete_radius11_closures_transportable"])
        self.assertFalse(report["partial_core_intervals_transportable"])
        self.assertFalse(
            report["canonical_core_ordinals_transportable_without_reranking"]
        )
        self.assertFalse(report["dense_bitset_ids_transportable"])
        self.assertFalse(report["execution_counters_transportable"])

    def test_twenty_four_nonidentity_cross_orbit_roundtrips(self) -> None:
        self.assertEqual(len(self.controls), PLAN12_CONTROL_ARROW_COUNT)
        self.assertEqual(
            len({row.representative_ordinal for row in self.controls}), 24
        )
        self.assertEqual(len({row.target_ordinal for row in self.controls}), 24)
        self.assertTrue(all(
            row.representative_ordinal != row.target_ordinal
            for row in self.controls
        ))
        report = plan12_transport_control_report()
        self.assertEqual(report["control_arrow_count"], 24)
        self.assertEqual(report["inverse_roundtrip_count"], 24)
        self.assertEqual(report["distinct_representative_count"], 24)
        self.assertEqual(report["distinct_target_count"], 24)
        self.assertTrue(report["all_nonidentity"])
        self.assertEqual(len(report["controls_sha256"]), 64)

    def test_literal_action_preserves_every_precursor_coordinate(self) -> None:
        source = self.source
        mapped = self.mapped
        cells = self.arrow.symmetry.cell_permutation()
        columns = column_permutation(self.arrow.symmetry)
        self.assertEqual(mapped.root_ordinal, self.arrow.target_ordinal)
        self.assertEqual(
            mapped.used_goals,
            tuple(sorted(cells[goal] for goal in source.used_goals)),
        )
        self.assertEqual(mapped.rho_mask, _map_mask(source.rho_mask, cells))
        self.assertEqual(mapped.buffer_goal, cells[source.buffer_goal])
        self.assertEqual(mapped.buffer_column, columns[source.buffer_column])
        self.assertEqual(
            mapped.buffer_mask, _map_mask(source.buffer_mask, cells)
        )
        self.assertEqual(
            mapped.precursor_mask, _map_mask(source.precursor_mask, cells)
        )
        self.assertEqual(mapped.overlap, source.overlap)
        self.assertEqual(mapped.distance, source.distance)
        self.assertEqual(mapped.origin_sha256, source.origin_sha256)
        self.assertEqual(
            mapped.buffer_preimage_columns,
            tuple(sorted(columns[column]
                         for column in source.buffer_preimage_columns)),
        )

        source_problem = problem_from_root(
            anchored_roots()[source.root_ordinal]
        )
        expected_profiles = tuple(row[1] for row in sorted(
            (
                cells[port],
                self.arrow.symmetry.profile_image(profile),
            )
            for port, profile in zip(
                source_problem.ports, source.port_profiles
            )
        ))
        self.assertEqual(mapped.port_profiles, expected_profiles)
        self.assertEqual(
            set(mapped.core_columns),
            {columns[column] for column in source.core_columns},
        )
        self.assertEqual(
            transport_precursor_state(self.reverse, mapped), source
        )

    def test_real_root0_minimum_and_empty_closure_transport(self) -> None:
        source = self.root0_report
        self.assertTrue(source.complete_root)
        self.assertTrue(source.radius11_empty)
        self.assertEqual(source.threshold18_minimum_distance, 13)
        self.assertIsNotNone(source.minimum_witness)

        minimum = transport_minimum_precursor(self.root0_arrow, source)
        self.assertEqual(minimum.minimum_distance, 13)
        self.assertEqual(minimum.state.distance, 13)
        self.assertEqual(
            minimum.authority,
            "complete_threshold18_minimum_under_literal_root_bijection",
        )
        closure = transport_complete_precursor_closure(
            self.root0_arrow, source
        )
        self.assertEqual(
            closure.exact_root_lower_bound, PLAN12_EXACT_EMPTY_LOWER_BOUND
        )
        self.assertEqual(closure.radius_enumerator, (0, 0, 0, 0, 0, 0))
        self.assertTrue(closure.all_core_radius_complete)
        self.assertFalse(closure.execution_counters_transported)

        original = precursor_state_from_witness(source.minimum_witness)
        reverse = RootTransport(
            self.root0_arrow.target_ordinal,
            0,
            self.root0_arrow.symmetry.inverse(),
        )
        self.assertEqual(
            transport_precursor_state(reverse, minimum.state), original
        )

    def test_literal_state_mutations_are_rejected(self) -> None:
        state = self.source
        mutations = (
            {"rho_mask": state.rho_mask ^ 1},
            {"buffer_mask": state.buffer_mask ^ 1},
            {"precursor_mask": state.precursor_mask ^ 1},
            {"distance": state.distance + 2},
            {"overlap": state.overlap + 1},
            {"used_goals": tuple(sorted(state.used_goals[:-1]))},
            {"buffer_goal": state.used_goals[0]},
            {"buffer_preimage_columns": state.buffer_preimage_columns + (90_000,)},
        )
        for fields in mutations:
            with self.subTest(fields=tuple(fields)):
                with self.assertRaises(Plan12TransportError):
                    replace(state, **fields)

        foreign = next(
            row for row in self.controls
            if row.representative_ordinal != state.root_ordinal
        )
        with self.assertRaises(Plan12TransportError):
            transport_precursor_state(foreign, state)

    def test_incomplete_or_work_counter_claims_cannot_transport(self) -> None:
        partial = replace(self.root0_report, complete_root=False)
        with self.assertRaises(Plan12TransportError):
            transport_minimum_precursor(self.root0_arrow, partial)
        with self.assertRaises(Plan12TransportError):
            transport_complete_precursor_closure(self.root0_arrow, partial)
        with self.assertRaises(Plan12TransportError):
            transport_complete_precursor_closure(
                self.root0_arrow,
                self.root0_report,
                execution_counters={"index_queries": 9_568},
            )

        foreign = replace(self.root0_report, root_ordinal=1)
        with self.assertRaises(Plan12TransportError):
            transport_complete_precursor_closure(
                self.root0_arrow, foreign
            )

    def test_transport_records_reject_authority_mutations(self) -> None:
        minimum = transport_minimum_precursor(
            self.root0_arrow, self.root0_report
        )
        closure = transport_complete_precursor_closure(
            self.root0_arrow, self.root0_report
        )
        with self.assertRaises(Plan12TransportError):
            replace(minimum, minimum_distance=15)
        with self.assertRaises(Plan12TransportError):
            replace(closure, exact_root_lower_bound=15)
        with self.assertRaises(Plan12TransportError):
            replace(closure, radius=13)


if __name__ == "__main__":
    unittest.main()
