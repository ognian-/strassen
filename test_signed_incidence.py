from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import replace
import unittest

from brent import check_brent, matrix_multiplication_target
from exact_linalg import Q, Z, determinant, rank
from finite_normal_form import strassen_cap2_orbit_intersection
from gadget_universe import build_universe
from plan6_fixtures import (
    block26_u3_fixture,
    charged_leader_fixture,
    glued_rectangles_fixture,
    naive_u3_fixture,
    parallel_meet_u2_fixture,
    u2_leader_indices,
)
from signed_incidence import (
    AuxiliaryUnsignedMatrix,
    Box,
    ChargedDependencyCertificate,
    OrientedCharacterMatrix,
    SignedIncidenceError,
    auxiliary_unsigned_matrix,
    build_signed_incidence,
    construct_unit_realization,
    enumerate_budget,
    gram_forms,
    local_cost_table,
    local_flatness,
    oriented_character_matrix,
    solve_entry,
    solve_occurrence,
    system_from_cap2_indices,
    verify_charged_dependency,
)
from tensor_scheme import MatrixFormat
from theory2_exact import build_report
from u3_search import U3SearchError, decomposition_from_indices


CAP_TWO_PROFILES = (
    (1, 1, 1), (1, 1, 2), (1, 2, 1), (1, 2, 2),
    (2, 1, 1), (2, 1, 2), (2, 2, 1), (2, 2, 2),
)


class LocalFlatnessTests(unittest.TestCase):
    def test_all_eight_profiles_have_exact_flat_images_and_cost_fibers(self) -> None:
        expected_codimension = (0, 0, 0, 1, 0, 1, 1, 4)
        for profile, codimension in zip(CAP_TWO_PROFILES, expected_codimension):
            with self.subTest(profile=profile):
                flatness = local_flatness(profile)
                table = local_cost_table(profile)
                self.assertEqual(flatness.B_rank, sum(profile) - 2)
                self.assertEqual(flatness.curvature_codimension, codimension)
                image = {
                    flatness.occurrence_state(entry_bits)
                    for entry_bits in range(1 << sum(profile))
                }
                flat = {
                    state for state in range(1 << flatness.occurrence_count)
                    if flatness.is_flat(state)
                }
                self.assertEqual(image, flat)
                self.assertEqual(len(table.states), 1 << (sum(profile) - 2))
                for state in table.states:
                    self.assertEqual(sum(dict(state.weight_enumerator).values()), 4)
                    recovered = flatness.right_inverse(state.occurrence_state)
                    self.assertEqual(
                        flatness.occurrence_state(recovered), state.occurrence_state
                    )
                first_gauge, second_gauge = flatness.term_gauges
                self.assertEqual(flatness.occurrence_state(first_gauge), 0)
                self.assertEqual(flatness.occurrence_state(second_gauge), 0)
                self.assertNotEqual(first_gauge, second_gauge)


class SignedIncidenceSolverTests(unittest.TestCase):
    def test_all_four_leaders_match_ranks_solvers_gauges_and_budget(self) -> None:
        expected_low = ((6, 2), (7, 12), (8, 90), (9, 304),
                        (10, 678), (11, 1428), (12, 2718))
        for indices in u2_leader_indices():
            with self.subTest(indices=indices):
                system = system_from_cap2_indices(2, indices)
                self.assertTrue(system.is_clean)
                self.assertTrue(system.classification.gf2_target_equal)
                self.assertEqual(
                    (system.E_dimension, system.O_dimension), (36, 32)
                )
                self.assertEqual((system.B_rank, system.M_rank), (22, 19))
                entry = solve_entry(system)
                occurrence = solve_occurrence(system)
                self.assertTrue(entry.feasible and occurrence.feasible)
                self.assertEqual(entry.kernel_dimension, 17)
                self.assertEqual(occurrence.kernel_dimension, 17)
                self.assertEqual(occurrence.reduced_rank, 9)
                self.assertEqual(len(occurrence.kernel_basis[:14]), 14)
                budget = enumerate_budget(system)
                self.assertEqual(
                    (budget.beta, budget.minimizer_count,
                     budget.occurrence_class_count),
                    (6, 2, 8),
                )
                class_minima = Counter(
                    (item.minimum_weight, item.minimum_multiplicity)
                    for item in budget.classes
                )
                self.assertEqual(class_minima, Counter({(8, 8): 6, (6, 1): 2}))
                self.assertEqual(budget.full_weight_enumerator[:7], expected_low)
                realization = construct_unit_realization(system, occurrence)
                self.assertTrue(check_brent(
                    realization,
                    matrix_multiplication_target(MatrixFormat(2, 2, 2), Z),
                ).valid)

    def test_clean_parallel_meet_is_not_reduced_to_a_simple_graph(self) -> None:
        system = parallel_meet_u2_fixture()
        self.assertTrue(system.is_clean)
        self.assertIsNotNone(system.graph)
        assert system.graph is not None
        self.assertTrue(system.graph.has_parallel_edges)
        labels = dict(enumerate(system.term_labels))
        left = next(index for index, label in labels.items() if label == 38)
        right = next(index for index, label in labels.items() if label == 68)
        self.assertEqual(system.graph.adjacency_multiplicities[left][right], 2)
        self.assertTrue(solve_entry(system).feasible)
        self.assertTrue(solve_occurrence(system).feasible)

    def test_both_negative_algebra_fixtures_emit_replayable_dependencies(self) -> None:
        for system in (charged_leader_fixture(), glued_rectangles_fixture()):
            with self.subTest(support=system.support_digest):
                entry = solve_entry(system)
                occurrence = solve_occurrence(system)
                self.assertFalse(entry.feasible)
                self.assertFalse(occurrence.feasible)
                self.assertIsNotNone(entry.charged_dependency)
                self.assertIsNotNone(occurrence.charged_dependency)
                assert entry.charged_dependency is not None
                assert occurrence.charged_dependency is not None
                self.assertTrue(verify_charged_dependency(
                    system, entry.charged_dependency
                ))
                self.assertTrue(verify_charged_dependency(
                    system, occurrence.charged_dependency
                ))

                certificate = entry.charged_dependency
                mutated_y = ChargedDependencyCertificate(
                    certificate.row_bits ^ 1,
                    certificate.cell_order,
                    certificate.entry_order,
                    certificate.occurrence_order,
                    certificate.dictionary_digest,
                    certificate.support_digest,
                    certificate.system_digest,
                )
                with self.assertRaises(SignedIncidenceError):
                    verify_charged_dependency(system, mutated_y)
                with self.assertRaises(SignedIncidenceError):
                    replace(certificate, row_bits=certificate.row_bits ^ 1)

                copied_certificate = replace(certificate)
                object.__setattr__(
                    copied_certificate, "row_bits", copied_certificate.row_bits ^ 1
                )
                with self.assertRaises(SignedIncidenceError):
                    verify_charged_dependency(system, copied_certificate)

                changed_demand = system.with_demand(
                    system.cells[0], system.demand[0] ^ 1
                )
                with self.assertRaises(SignedIncidenceError):
                    verify_charged_dependency(changed_demand, certificate)
                copied_system = replace(system)
                mutated_demand = list(copied_system.demand)
                mutated_demand[0] ^= 1
                object.__setattr__(copied_system, "demand", tuple(mutated_demand))
                with self.assertRaises(SignedIncidenceError):
                    verify_charged_dependency(copied_system, certificate)

    def test_dirty_words_are_routed_out_of_the_linear_solver(self) -> None:
        one_term = system_from_cap2_indices(3, (naive_u3_fixture().indices[0],))
        self.assertTrue(one_term.classification.is_dirty)
        with self.assertRaises(SignedIncidenceError):
            solve_entry(one_term)
        with self.assertRaises(SignedIncidenceError):
            solve_occurrence(one_term)

    def test_unpinned_component_is_reported_and_singular(self) -> None:
        gadgets, *_ = build_universe(2, cap=2)
        atom = (0, 1, 4)
        system = build_signed_incidence(
            tuple(Box.from_coordinate_supports(2, gadgets[index]) for index in atom),
            (),
            term_labels=atom,
        )
        self.assertTrue(system.is_clean)
        grams = gram_forms(system)
        self.assertEqual(len(grams.unpinned_components), 1)
        self.assertEqual(set(grams.unpinned_components[0]), {0, 1, 2})
        self.assertEqual(determinant(grams.signed_grounded, Z), 0)


class U3FixtureTests(unittest.TestCase):
    def test_naive_27_is_clean_positive_and_has_no_junk_edges(self) -> None:
        fixture = naive_u3_fixture()
        system = fixture.system
        self.assertEqual(len(fixture.indices), 27)
        self.assertTrue(system.is_clean)
        self.assertEqual((system.E_dimension, system.O_dimension), (81, 27))
        self.assertIsNotNone(system.graph)
        assert system.graph is not None
        self.assertEqual(system.graph.edge_count, 0)
        self.assertEqual(system.graph.pin_counts, (1,) * 27)
        entry = solve_entry(system)
        occurrence = solve_occurrence(system)
        self.assertTrue(entry.feasible and occurrence.feasible)
        self.assertEqual(entry.entry_bits, 0)
        self.assertEqual(enumerate_budget(system).beta, 0)
        realization = construct_unit_realization(system, occurrence)
        self.assertEqual(realization, fixture.decomposition)

    def test_block26_exact_counts_matrices_budget_grams_and_realization(self) -> None:
        fixture = block26_u3_fixture()
        system = fixture.system
        self.assertTrue(system.is_clean)
        self.assertTrue(system.classification.gf2_target_equal)
        self.assertEqual((system.E_dimension, system.O_dimension), (93, 51))
        self.assertEqual((system.B_rank, system.E_dimension - system.B_rank), (41, 52))
        self.assertEqual((system.M_rank, system.E_dimension - system.M_rank), (38, 55))
        self.assertEqual(
            (system.E_dimension - system.M_rank)
            - (system.E_dimension - system.B_rank), 3,
        )

        entry = solve_entry(system)
        occurrence = solve_occurrence(system)
        self.assertTrue(entry.feasible and occurrence.feasible)
        self.assertEqual(entry.rank, occurrence.rank)
        self.assertEqual(entry.kernel_dimension, occurrence.kernel_dimension)
        budget = enumerate_budget(system)
        self.assertEqual((budget.beta, budget.minimizer_count,
                          budget.occurrence_class_count), (6, 2, 8))

        unsigned_matrix = auxiliary_unsigned_matrix(system)
        oriented_matrix = oriented_character_matrix(system)
        self.assertIs(type(unsigned_matrix), AuxiliaryUnsignedMatrix)
        self.assertIs(type(oriented_matrix), OrientedCharacterMatrix)
        self.assertNotEqual(unsigned_matrix.rows, oriented_matrix.rows)
        self.assertEqual(rank(unsigned_matrix.rows, Q), 38)
        self.assertEqual(rank(oriented_matrix.rows, Q), 38)
        self.assertTrue(all(
            (left - right) % 2 == 0
            for left_row, right_row in zip(unsigned_matrix.rows, oriented_matrix.rows)
            for left, right in zip(left_row, right_row)
        ))

        grams = gram_forms(system)
        self.assertTrue(grams.mod_two_agree)
        self.assertEqual(grams.unpinned_components, ())
        self.assertEqual(determinant(grams.signed_grounded, Z), 13_500)
        self.assertEqual(determinant(grams.unsigned_support, Z), 18_900)
        assert system.graph is not None
        self.assertEqual(
            sorted(map(len, system.graph.components())), [1] * 19 + [7]
        )

        realization = construct_unit_realization(system, occurrence)
        self.assertTrue(check_brent(
            realization,
            matrix_multiplication_target(MatrixFormat(3, 3, 3), Z),
        ).valid)
        flat_signs = tuple(
            -1 if (occurrence.entry_bits >> index) & 1 else 1
            for index in range(system.E_dimension)
        )
        self.assertEqual(
            realization,
            decomposition_from_indices(
                fixture.indices, ring=Z, entry_signs=flat_signs
            ),
        )

    def test_u3_adapter_rejects_noncanonical_indices_and_sign_drift(self) -> None:
        indices = naive_u3_fixture().indices
        with self.assertRaises(U3SearchError):
            decomposition_from_indices(reversed(indices))
        with self.assertRaises(U3SearchError):
            decomposition_from_indices(indices + (indices[-1],))
        with self.assertRaises(U3SearchError):
            decomposition_from_indices(indices, entry_signs=(1,))
        with self.assertRaises(U3SearchError):
            decomposition_from_indices(indices, entry_signs=(0,) * 81)


class FrozenControlTests(unittest.TestCase):
    def test_theory2_seed_ports_orbits_signature_twin_and_completion(self) -> None:
        report = build_report()["u2"]
        self.assertEqual(report["goal_incidence_buckets"], [552, 384, 64])
        self.assertEqual(report["seed_count"], 64)
        self.assertEqual(report["seed_orbit_count"], 10)
        self.assertEqual(report["seed_orbit_size_histogram"], {"4": 4, "8": 6})
        self.assertEqual(report["completing_seed_orbit"], [666, 677, 767, 776])
        local = report["local_port"]
        self.assertEqual(local["cover_one_avoiding_seed_goals"], 288)
        self.assertEqual(local["port_touching_candidates"], 42)
        self.assertEqual(local["coverage_per_port"], [9] * 6)
        self.assertEqual(local["completion_count"], 1)
        self.assertEqual(local["wheel_edge_count"], 12)
        self.assertEqual(local["wheel_degree_sequence"], [6, 3, 3, 3, 3, 3, 3])

        gadgets, masks, goal, *_ = build_universe(2, cap=2)
        seed = local["representative_seed"]
        ports = masks[seed] & ~goal
        seed_goals = masks[seed] & goal
        touching = [
            index for index, mask in enumerate(masks)
            if (mask & goal).bit_count() == 1
            and not (mask & seed_goals)
            and mask & ports
        ]
        footprints = {masks[index] & ports for index in touching}
        self.assertEqual(Counter(value.bit_count() for value in footprints),
                         Counter({1: 6, 2: 6}))

        goal_cells = {cell for cell in range(64) if (goal >> cell) & 1}

        def cells_of(index: int) -> set[int]:
            return {cell for cell in range(64) if (masks[index] >> cell) & 1}

        def entries_of(cell: int) -> tuple[tuple[int, int], ...]:
            c = cell % 4
            b = (cell // 4) % 4
            a = cell // 16
            return divmod(a, 2), divmod(b, 2), divmod(c, 2)

        def seed_signature(index: int) -> tuple[object, ...]:
            cells = cells_of(index)
            junk = cells - goal_cells
            slices = []
            for factor in range(3):
                junk_by_entry: dict[tuple[int, int], int] = defaultdict(int)
                goal_by_entry: dict[tuple[int, int], int] = defaultdict(int)
                for cell in junk:
                    junk_by_entry[entries_of(cell)[factor]] += 1
                for cell in cells & goal_cells:
                    goal_by_entry[entries_of(cell)[factor]] += 1
                blocked = sum(1 for entry in junk_by_entry if goal_by_entry[entry])
                slices.append((len(junk_by_entry), blocked))
            return (
                tuple(map(len, gadgets[index])), len(junk), tuple(slices),
                min(item[0] for item in slices),
                any(blocked < distinct for distinct, blocked in slices),
            )

        completing = set(report["completing_seed_orbit"])
        completing_signature = seed_signature(min(completing))
        twins = [
            tuple(orbit) for orbit in report["seed_orbits"]
            if not (set(orbit) & completing)
            and len(orbit) == 4
            and seed_signature(orbit[0]) == completing_signature
        ]
        self.assertEqual(twins, [(546, 547, 896, 897)])

    def test_declared_strassen_orbit_cap2_intersection_is_four_leaders(self) -> None:
        report = strassen_cap2_orbit_intersection()
        self.assertEqual(len(report.cap2_rows), 4)
        self.assertEqual(report.cap2_rows, report.registered_leader_rows)


if __name__ == "__main__":
    unittest.main()
