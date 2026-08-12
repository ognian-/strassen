from __future__ import annotations

from dataclasses import replace
import unittest

from u3_anchor import anchored_roots
from u3_j1m6 import core_at, problem_from_root
from u3_plan10_transport import RootTransport
from u3_symmetry import column_permutation
from plan13_records import representative_ordinals
from test_plan13_records import empty_row
from u3_plan13_transport import (
    LiteralRepeatedPortState,
    Plan13TransportError,
    plan13_transport_control_report,
    plan13_transport_controls,
    plan13_transport_report,
    repeated_port_state_from_literal,
    transport_complete_repeated_port_closure,
    transport_repeated_port_state,
    verify_repeated_port_arrow,
)


class Plan13RepeatedPortTransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.port_control, cls.base_control = plan13_transport_controls()

    def test_authority_separates_orientation_from_root_action(self) -> None:
        report = plan13_transport_report()
        self.assertEqual(report["anchor_stabilizer_order"], 12)
        self.assertEqual(report["canonical_root_arrow_count"], 7_633)
        self.assertEqual(report["orbit_count"], 653)
        self.assertEqual(
            report["orbit_size_histogram"], {1: 1, 4: 3, 6: 28, 12: 621}
        )
        self.assertFalse(report["least_column_orientation_equivariant"])
        self.assertTrue(report["unordered_triple_reoriented_at_target"])
        self.assertTrue(report["target_core_rebuilt_and_reranked"])
        self.assertTrue(report["target_rho_and_precursors_recomputed"])
        self.assertFalse(report["partial_core_intervals_transportable"])
        self.assertFalse(report["dense_candidate_ids_transportable"])
        self.assertFalse(report["execution_counters_transportable"])

    def test_explicit_port_and_base_changing_controls_roundtrip(self) -> None:
        report = plan13_transport_control_report()
        self.assertEqual(report["port_changing_control_count"], 2)
        self.assertEqual(report["base_changing_control_count"], 1)
        self.assertEqual(report["inverse_roundtrip_count"], 2)
        self.assertTrue(all(row["inverse_roundtrip"] for row in report["rows"]))
        self.assertFalse(self.port_control.changes_base_member)
        self.assertTrue(self.base_control.changes_base_member)
        self.assertTrue(self.port_control.changes_port)
        self.assertTrue(self.base_control.changes_port)

    def test_target_reselects_least_triple_member_and_reranks_core(self) -> None:
        control = self.base_control
        source = control.source
        mapped = control.mapped
        columns = column_permutation(control.transport.symmetry)
        mapped_source_base = columns[source.base_column]
        self.assertNotEqual(mapped_source_base, mapped.base_column)
        self.assertEqual(mapped.base_column, min(mapped.triple_columns))
        self.assertEqual(
            set(mapped.triple_columns),
            {columns[column] for column in source.triple_columns},
        )
        target_problem = problem_from_root(
            anchored_roots()[mapped.root_ordinal]
        )
        target_core = core_at(target_problem, mapped.core_ordinal)
        self.assertEqual(target_core.columns, mapped.core_columns)
        self.assertIn(mapped.base_column, mapped.core_columns)
        self.assertNotIn(mapped_source_base, mapped.core_columns)

    def test_literal_coordinates_recomputed_and_inverse_exact(self) -> None:
        control = self.base_control
        source = control.source
        mapped = transport_repeated_port_state(control.transport, source)
        self.assertEqual(mapped.first_precursor_mask,
                         mapped.rho_mask ^ mapped.triple_off_port_masks[1])
        self.assertEqual(mapped.second_precursor_mask,
                         mapped.rho_mask ^ mapped.triple_off_port_masks[2])
        self.assertEqual(mapped.first_distance,
                         mapped.first_precursor_mask.bit_count())
        self.assertEqual(mapped.second_distance,
                         mapped.second_precursor_mask.bit_count())
        self.assertEqual(
            mapped.pair_rhs_mask,
            mapped.rho_mask
            ^ mapped.triple_off_port_masks[1]
            ^ mapped.triple_off_port_masks[2],
        )
        reverse = RootTransport(
            control.transport.target_ordinal,
            control.transport.representative_ordinal,
            control.transport.symmetry.inverse(),
        )
        self.assertEqual(
            transport_repeated_port_state(reverse, mapped), source
        )
        self.assertTrue(verify_repeated_port_arrow(control.transport, source))

    def test_constructor_rejects_nonleast_and_goal_reuse(self) -> None:
        source = self.base_control.source
        problem = problem_from_root(anchored_roots()[source.root_ordinal])
        core = core_at(problem, source.core_ordinal)
        port = source.distinguished_port
        domain = next(row for row in problem.port_domains
                      if row.port_cell == port)
        base = next(row for row in core.choices if row.port_cell == port)
        below = tuple(row for row in domain.options if row.column < base.column)
        if below:
            with self.assertRaises(Plan13TransportError):
                repeated_port_state_from_literal(
                    source.root_ordinal,
                    source.core_ordinal,
                    tuple(sorted((below[0].column, source.extra_columns[0]))),
                )

        with self.assertRaises(Plan13TransportError):
            repeated_port_state_from_literal(
                source.root_ordinal,
                source.core_ordinal,
                (source.extra_columns[0], source.extra_columns[0]),
            )

    def test_mutating_any_derived_orientation_coordinate_is_rejected(self) -> None:
        state = self.base_control.source
        mutations = (
            {"core_ordinal": state.core_ordinal + 1},
            {"distinguished_port": state.distinguished_port + 1},
            {"triple_columns": tuple(reversed(state.triple_columns))},
            {"triple_goals": (state.triple_goals[1], state.triple_goals[0],
                              state.triple_goals[2])},
            {"triple_off_port_masks": (
                state.triple_off_port_masks[0] ^ 1,
                *state.triple_off_port_masks[1:],
            )},
            {"rho_mask": state.rho_mask ^ 1},
            {"first_distance": state.first_distance + 2},
            {"second_precursor_mask": state.second_precursor_mask ^ 1},
            {"pair_rhs_mask": state.pair_rhs_mask ^ 1},
            {"used_goals": state.used_goals[:-1]},
        )
        for fields in mutations:
            with self.subTest(fields=tuple(fields)):
                with self.assertRaises(Plan13TransportError):
                    replace(state, **fields)

    def test_foreign_arrow_and_untyped_state_fail(self) -> None:
        source = self.base_control.source
        foreign = self.port_control.transport
        if foreign.representative_ordinal == source.root_ordinal:
            foreign = RootTransport(
                foreign.target_ordinal,
                foreign.representative_ordinal,
                foreign.symmetry.inverse(),
            )
        with self.assertRaises(Plan13TransportError):
            transport_repeated_port_state(foreign, source)
        with self.assertRaises(Plan13TransportError):
            transport_repeated_port_state(  # type: ignore[arg-type]
                self.base_control.transport, {},
            )

    def test_complete_empty_root_closure_excludes_execution_work(self) -> None:
        arrow = self.base_control.transport
        leader_index = representative_ordinals().index(
            arrow.representative_ordinal
        )
        row = empty_row(leader_index)
        closure = transport_complete_repeated_port_closure(arrow, row)
        self.assertEqual(closure.target_root_ordinal, arrow.target_ordinal)
        self.assertEqual(closure.GF2_support_word_count, 0)
        self.assertFalse(closure.execution_counters_transported)
        with self.assertRaises(Plan13TransportError):
            transport_complete_repeated_port_closure(
                arrow, row, execution_counters={"transitions": 7},
            )
        with self.assertRaises(Plan13TransportError):
            transport_complete_repeated_port_closure(  # type: ignore[arg-type]
                arrow, {},
            )


if __name__ == "__main__":
    unittest.main()
