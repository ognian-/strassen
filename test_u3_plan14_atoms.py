"""Focused exact tests for the complete Plan-14 atom shell."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
import unittest

from plan14_records import add_sparse
from u3_moves import embedded_move
from u3_plan14_atoms import (
    DECLARED_CORNERS,
    PLAN14_ATOM_ENDPOINT_COUNT,
    PLAN14_ATOMS_PER_CORNER,
    PLAN14_SOURCE_ATOM_COUNT,
    ExactPresentationTerm,
    Plan14AtomError,
    _atom_terms,
    compile_atom_shell,
    junction_stabilizer_action_report,
)


class Plan14AtomShellTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.shell = compile_atom_shell()

    def test_declared_source_coverage_and_exact_incidence_partition(self) -> None:
        shell = self.shell
        self.assertEqual(len(DECLARED_CORNERS), 7)
        self.assertEqual(len(shell.sources), PLAN14_SOURCE_ATOM_COUNT)
        self.assertEqual(shell.exact_endpoint_replay_count,
                         PLAN14_ATOM_ENDPOINT_COUNT)
        self.assertEqual(
            Counter(row.source_corner_ordinal for row in shell.sources),
            Counter({ordinal: PLAN14_ATOMS_PER_CORNER for ordinal in range(7)}),
        )
        self.assertEqual(shell.exact_reference_incidence_count, 11_448)
        self.assertEqual(shell.support_reference_incidence_count, 11_772)
        self.assertEqual(shell.support_only_reference_incidence_count, 324)
        self.assertEqual(shell.exact_endpoint_occurrence_count, 864)
        self.assertEqual(
            shell.support_reference_incidence_count,
            shell.exact_reference_incidence_count
            + shell.support_only_reference_incidence_count,
        )

    def test_canonical_variant_and_context_populations(self) -> None:
        shell = self.shell
        self.assertEqual(shell.variant_status, "complete")
        self.assertIsNone(shell.first_unretained_variant)
        self.assertEqual(len(shell.primitive_nodes), 531)
        self.assertEqual(len(shell.variant_nodes), 8_319)
        self.assertEqual(sum(len(row.provenances) for row in shell.variant_nodes),
                         11_448)
        self.assertEqual(
            Counter((row.source_cost, row.target_cost)
                    for row in shell.variant_nodes),
            Counter({(2, 2): 8_109, (3, 1): 210}),
        )
        self.assertEqual(
            Counter(row.applicability_reason for row in shell.all_nodes),
            Counter({
                "applicable": 840,
                "oriented_source_absent_from_coordinate_block": 8_010,
            }),
        )
        self.assertEqual(len(shell.coordinate_applicable_nodes), 840)
        self.assertTrue(all(row.junction_term_count == 0
                            for row in shell.coordinate_applicable_nodes))

    def test_junction_variants_are_exact_abstract_transitions(self) -> None:
        rows = tuple(row for row in self.shell.variant_nodes
                     if row.junction_term_count)
        self.assertEqual(len(rows), 24)
        self.assertTrue(all(
            (row.source_cost, row.target_cost, row.junction_term_count,
             row.coordinate_block_applicable)
            == (3, 1, 2, False)
            for row in rows
        ))
        self.assertEqual(sum(len(row.provenances) for row in rows), 24)

    def test_endpoint_breakdowns_conserve_exact_and_support_only_rows(self) -> None:
        shell = self.shell
        self.assertEqual(sum(dict(shell.exact_by_atom_profile).values()), 11_448)
        self.assertEqual(sum(dict(shell.exact_by_edge_curvature).values()), 11_448)
        self.assertEqual(dict(shell.exact_by_endpoint_role), {
            "goal_source_0": 7_632,
            "goal_source_1": 3_168,
            "seed_target": 648,
        })
        self.assertEqual(sum(dict(shell.support_only_by_atom_profile).values()), 324)
        self.assertEqual(sum(dict(shell.support_only_by_edge_curvature).values()), 324)
        self.assertEqual(sum(dict(shell.support_only_by_endpoint_role).values()), 324)

    def test_junction_stabilizer_action_has_honest_closure_scope(self) -> None:
        report = junction_stabilizer_action_report()
        self.assertEqual(report["active_stabilizer_order"], 6)
        self.assertEqual(report["declared_junction_node_count"], 24)
        self.assertEqual(report["exact_action_attempt_count"], 144)
        self.assertEqual(
            report["distinct_stabilizer_saturation_size"],
            report["distinct_images_in_declared_subset_count"]
            + report["distinct_images_elsewhere_in_one_step_atlas_count"]
            + report["distinct_images_outside_one_step_atlas_count"],
        )
        if report["declared_subset_invariant"]:
            self.assertEqual(sum(report["orbit_sizes"]), 24)
            self.assertEqual(report["partial_internal_component_sizes"], [])
        else:
            self.assertEqual(report["orbit_sizes"], [])
            self.assertEqual(sum(report["partial_internal_component_sizes"]), 24)
        self.assertFalse(report["nonclosed_subset_called_orbit"])

    def test_every_retained_presentation_replays_its_open_boundary(self) -> None:
        for row in self.shell.all_nodes:
            self.assertEqual(
                add_sparse(*(term.signed_entries for term in row.terms)),
                row.boundary_entries,
            )

    def test_all_three_factor_signs_are_extracted_once(self) -> None:
        factors = (
            (-1, 0, 0, 0, 0, 0, 0, 0, 0),
            (-1, 0, 0, 0, 0, 0, 0, 0, 0),
            (-1, 0, 0, 0, 0, 0, 0, 0, 0),
        )
        row = ExactPresentationTerm.from_factors(1, 0, factors)
        self.assertEqual(row.presentation_sign, -1)
        self.assertEqual(tuple(factor[0] for factor in row.factors), (1, 1, 1))
        self.assertEqual(row.signed_entries, ((0, -1),))

    def test_atom_sign_mutation_reaches_exact_zero_gate(self) -> None:
        move = embedded_move(DECLARED_CORNERS[1], 0, include_signed=True)
        bad_term = replace(
            move.signed_terms[0], coefficient=-move.signed_terms[0].coefficient,
        )
        bad_move = replace(
            move, signed_terms=(bad_term,) + move.signed_terms[1:],
        )
        with self.assertRaisesRegex(Plan14AtomError, "nonzero integer boundary"):
            _atom_terms(bad_move)


if __name__ == "__main__":
    unittest.main()
