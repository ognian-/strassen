"""Focused controls for Plan-7 partial sign projection and local energy."""

from __future__ import annotations

from dataclasses import replace
import unittest

from plan6_fixtures import (
    block26_u3_fixture,
    charged_leader_fixture,
    glued_rectangles_fixture,
    naive_u3_fixture,
)
from signed_incidence import Box, enumerate_budget, local_cost_table, local_flatness
from u3_compiler import compile_columns
from u3_partial_sign import (
    LocalSignState,
    PartialSignTerm,
    U3PartialSignError,
    build_projected_sign_state,
    local_energy_lower_bound,
    rebuild_and_verify_partial_dependency,
    term_from_column_record,
    verify_partial_dependency,
)


ZERO_SHA = "0" * 64
ONE_SHA = "1" * 64


def _generic_terms(
    boxes: tuple[Box, ...],
) -> tuple[tuple[PartialSignTerm, ...], dict[object, int]]:
    cells = tuple(sorted({cell for box in boxes for cell in box.cells}))
    ordinal = {cell: index for index, cell in enumerate(cells)}
    terms = []
    for label, box in enumerate(boxes):
        flatness = local_flatness(box.profile)
        table = local_cost_table(box.profile)
        terms.append(PartialSignTerm(
            label,
            tuple(ordinal[cell] for cell in box.cells),
            flatness.rectangle_rows,
            tuple(LocalSignState(state.occurrence_state, state.minimum_cost)
                  for state in table.states),
        ))
    return tuple(terms), ordinal


class PartialProjectionTests(unittest.TestCase):
    def test_empty_selected_prefix_has_the_exact_trivial_projection(self) -> None:
        state = build_projected_sign_state(
            (), (0, 1), (),
            active_domain_digest=ZERO_SHA, branch_digest=ONE_SHA,
        )
        self.assertTrue(state.feasible)
        self.assertEqual(state.original_rows, ())
        self.assertEqual(state.projected_rows, ())
        self.assertEqual(local_energy_lower_bound(state), (0, ()))

    def test_projection_relation_matches_exhaustive_occurrence_oracle(self) -> None:
        fixture = glued_rectangles_fixture()
        terms, ordinal = _generic_terms(fixture.boxes)
        goals = tuple(sorted(ordinal[cell] for cell in fixture.goal_cells))
        cells = tuple(sorted(ordinal.values()))
        for closed_bits in range(1 << len(cells)):
            closed = tuple(cell for position, cell in enumerate(cells)
                           if (closed_bits >> position) & 1)
            state = build_projected_sign_state(
                terms, goals, closed,
                active_domain_digest=ZERO_SHA, branch_digest=ONE_SHA,
            )
            full_solutions = tuple(
                assignment for assignment in range(1 << state.variable_count)
                if all(
                    ((row & assignment).bit_count() & 1) == demand
                    for row, demand in zip(
                        state.original_rows, state.original_rhs
                    )
                )
            )
            self.assertEqual(state.feasible, bool(full_solutions))
            if not state.feasible:
                self.assertIsNotNone(state.charged_dependency)
                continue
            projected_solutions = {
                assignment
                for assignment in range(1 << state.retained_variable_count)
                if all(
                    ((row & assignment).bit_count() & 1) == demand
                    for row, demand in zip(
                        state.projected_rows, state.projected_rhs
                    )
                )
            }
            actual_marginal = {
                sum(
                    ((assignment >> source) & 1) << target
                    for target, source in enumerate(
                        state.retained_occurrence_indices
                    )
                )
                for assignment in full_solutions
            }
            self.assertEqual(projected_solutions, actual_marginal)

    def test_open_crossing_rectangle_is_retained_then_closed_demand_charges(self) -> None:
        fixture = glued_rectangles_fixture()
        terms, ordinal = _generic_terms(fixture.boxes)
        shared = set(fixture.boxes[0].cells) & set(fixture.boxes[1].cells)
        self.assertEqual(len(shared), 1)
        shared_cell = ordinal[next(iter(shared))]
        goals = tuple(ordinal[cell] for cell in fixture.goal_cells)

        # The first rectangle has three pinned closed corners and one genuinely
        # open crossing occurrence.  Its full rectangle row must project to a
        # nonzero boundary constraint rather than be truncated away.
        first_cells = set(terms[0].cells)
        first_goals = tuple(sorted(first_cells - {shared_cell}))
        crossing = build_projected_sign_state(
            (terms[0],), first_goals, first_goals,
            active_domain_digest=ZERO_SHA, branch_digest=ONE_SHA,
        )
        self.assertTrue(crossing.feasible)
        self.assertEqual(crossing.retained_variable_count, 1)
        self.assertEqual((crossing.projected_rows, crossing.projected_rhs), ((1,), (0,)))

        # Multiplicity two at the shared cell is still not closure while the
        # second occurrence could be extended by a later candidate.
        open_shared = build_projected_sign_state(
            terms, goals, goals,
            active_domain_digest=ZERO_SHA, branch_digest=ONE_SHA,
        )
        self.assertTrue(open_shared.feasible)
        self.assertEqual(open_shared.retained_variable_count, 2)

        closed = build_projected_sign_state(
            terms, goals, tuple(sorted(set(goals) | {shared_cell})),
            active_domain_digest=ZERO_SHA, branch_digest=ONE_SHA,
        )
        self.assertFalse(closed.feasible)
        self.assertIsNotNone(closed.charged_dependency)
        assert closed.charged_dependency is not None
        self.assertTrue(verify_partial_dependency(closed, closed.charged_dependency))
        self.assertTrue(rebuild_and_verify_partial_dependency(
            terms, goals, tuple(sorted(set(goals) | {shared_cell})),
            active_domain_digest=ZERO_SHA,
            branch_digest=ONE_SHA,
            certificate=closed.charged_dependency,
        ))

    def test_dependency_mutation_fails_replay(self) -> None:
        fixture = glued_rectangles_fixture()
        terms, ordinal = _generic_terms(fixture.boxes)
        goals = tuple(ordinal[cell] for cell in fixture.goal_cells)
        closed = tuple(sorted(ordinal.values()))
        state = build_projected_sign_state(
            terms, goals, closed,
            active_domain_digest=ZERO_SHA, branch_digest=ONE_SHA,
        )
        assert state.charged_dependency is not None
        mutated = replace(
            state.charged_dependency,
            row_bits=state.charged_dependency.row_bits ^ 1,
        )
        with self.assertRaises(U3PartialSignError):
            verify_partial_dependency(state, mutated)

    def test_toggled_clean_leader_demand_replays_a_dependency(self) -> None:
        fixture = charged_leader_fixture()
        terms, ordinal = _generic_terms(fixture.boxes)
        goals = tuple(sorted(ordinal[cell] for cell in fixture.goal_cells))
        closed = tuple(sorted(ordinal.values()))
        demands = {
            ordinal[cell]: demand
            for cell, demand in zip(fixture.cells, fixture.demand)
        }
        state = build_projected_sign_state(
            terms,
            goals,
            closed,
            active_domain_digest=ZERO_SHA,
            branch_digest=ONE_SHA,
            closed_demand_overrides=demands,
        )
        self.assertFalse(state.feasible)
        self.assertIsNotNone(state.charged_dependency)
        dependency = state.charged_dependency
        assert dependency is not None
        self.assertTrue(rebuild_and_verify_partial_dependency(
            terms,
            goals,
            closed,
            active_domain_digest=ZERO_SHA,
            branch_digest=ONE_SHA,
            certificate=dependency,
            closed_demand_overrides=demands,
        ))

    def test_incomplete_local_state_table_is_rejected(self) -> None:
        complete = (
            LocalSignState(0, 0),
            LocalSignState(3, 1),
            LocalSignState(5, 1),
            LocalSignState(6, 2),
            LocalSignState(9, 1),
            LocalSignState(10, 2),
            LocalSignState(12, 2),
            LocalSignState(15, 3),
        )
        PartialSignTerm(0, (0, 1, 2, 3), (0b1111,), complete)
        with self.assertRaises(U3PartialSignError):
            PartialSignTerm(0, (0, 1, 2, 3), (0b1111,), complete[:-1])

    def test_completed_u3_controls_agree_with_fixed_support_budget(self) -> None:
        records = compile_columns()
        for fixture in (naive_u3_fixture(), block26_u3_fixture()):
            with self.subTest(fixture=fixture.name):
                terms = tuple(term_from_column_record(records[index])
                              for index in fixture.indices)
                touched = tuple(sorted({cell for term in terms for cell in term.cells}))
                goals = tuple(cell for cell, multiplicity
                              in fixture.system.classification.multiplicities
                              if cell in set(fixture.system.goal_cells))
                # signed_incidence cells use triples; the U3 compiler uses
                # flattened cells.  Goal positions are therefore taken from
                # the canonical raw target here.
                from u3_compiler import raw_dictionary

                goal_mask = raw_dictionary()[2]
                goal_indices = tuple(cell for cell in range(729)
                                     if (goal_mask >> cell) & 1)
                state = build_projected_sign_state(
                    terms, goal_indices, touched,
                    active_domain_digest=ZERO_SHA, branch_digest=ONE_SHA,
                )
                self.assertTrue(state.feasible)
                self.assertEqual(state.retained_variable_count, 0)
                energy, local_sizes = local_energy_lower_bound(state)
                self.assertEqual(len(local_sizes), len(fixture.indices))
                self.assertLessEqual(energy, enumerate_budget(fixture.system).beta)


if __name__ == "__main__":
    unittest.main()
