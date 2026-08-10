"""Deterministic Plan-6 Phase-2 compiler, symmetry, closure, and move tests."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
import os
import unittest

from u3_closure import ClosureOracle, U3ClosureError, bounded_soundness_check
from u3_compiler import (
    EXPECTED_INCIDENCE,
    EXPECTED_JOINT_CAPACITY,
    EXPECTED_PROFILES,
    PROFILE_ORDER,
    compile_columns,
    compiler_summary,
    local_state_tables,
    seed_pair_index,
)
from u3_moves import (
    BASE_CORNER,
    EMBEDDED_SOURCE_COUNT,
    UNIQUE_EMBEDDED_MOVE_COUNT,
    bounded_native_shell_search,
    build_null_move_catalog,
    canonical_embedded_move,
    corners,
    embedded_move,
    verify_embedded_move,
    verify_full_embedded_source,
)
from u3_symmetry import (
    U3Symmetry,
    apply_seed_matching,
    apply_word,
    canonical_seed_matching,
    seed_matching_orbit,
    seed_matching_stabilizer,
    symmetry_generators,
    symmetry_group,
    verify_symmetry,
)


EXTENDED = os.environ.get("PLAN6_EXTENDED") == "1"


class U3CompilerTests(unittest.TestCase):
    def test_exact_column_counts_and_complete_local_state_references(self) -> None:
        report = compiler_summary(include_rank=False)
        self.assertEqual(report["column_count"], 91_125)
        self.assertEqual(report["incidence_buckets"], list(EXPECTED_INCIDENCE))
        self.assertEqual(report["profile_order"], list(PROFILE_ORDER))
        self.assertEqual(report["profile_sizes"], list(EXPECTED_PROFILES))
        self.assertEqual(report["joint_capacity"],
                         [list(row) for row in EXPECTED_JOINT_CAPACITY])
        self.assertEqual(
            (report["seed_column_count"], report["seed_goal_pair_count"],
             report["seed_pair_multiplicity_histogram"]),
            (999, 351, {"1": 270, "9": 81}),
        )

        tables = local_state_tables()
        self.assertEqual(tuple(table.rectangle_codimension for table in tables),
                         (0, 0, 0, 1, 0, 1, 1, 4))
        self.assertEqual(tuple(len(table.states) for table in tables),
                         (2, 4, 4, 8, 4, 8, 8, 16))
        for table in tables:
            with self.subTest(profile=table.profile):
                self.assertEqual(
                    sum(sum(state.cost_polynomial) for state in table.states),
                    1 << table.entry_variable_count,
                )
                self.assertTrue(all(
                    sum(state.cost_polynomial) == 4 for state in table.states
                ))
                self.assertTrue(all(
                    not ((row & state.occurrence_mask).bit_count() & 1)
                    for row in table.rectangle_rows for state in table.states
                ))

        records = compile_columns()
        self.assertEqual(len(records), 91_125)
        for index in (0, 728, 729, 44_999, 91_124):
            record = records[index]
            self.assertEqual(record.index, index)
            self.assertEqual(record.local_state_reference, record.profile_index)
            self.assertEqual(record.box_cells,
                             tuple(sorted(record.goal_pins + record.junk_cells)))
            self.assertEqual(len(record.local_states),
                             1 << (sum(map(int, record.profile)) - 2))

    def test_seed_pair_index_retains_every_concrete_seed(self) -> None:
        pair_index = seed_pair_index()
        self.assertEqual(sum(map(len, pair_index.values())), 999)
        self.assertEqual(Counter(map(len, pair_index.values())),
                         Counter({1: 270, 9: 81}))
        with self.assertRaises(TypeError):
            pair_index[next(iter(pair_index))] = ()  # type: ignore[index]


class U3SymmetryTests(unittest.TestCase):
    def test_full_generator_actions_group_laws_and_column_orbit_controls(self) -> None:
        report = verify_symmetry(exhaustive_group_closure=True)
        self.assertEqual(
            (report["group_order"], report["generator_count"],
             report["target_action_order"], report["column_orbit_count"]),
            (1_296, 8, 1_296, 134),
        )
        self.assertEqual(report["column_orbit_cardinality_sum"], 91_125)
        self.assertEqual(report["column_orbit_size_histogram"], {
            "27": 1, "54": 1, "81": 2, "108": 2, "162": 9,
            "216": 3, "324": 28, "432": 1, "648": 52, "1296": 35,
        })
        self.assertTrue(report["orbit_stabilizer_verified"])
        self.assertTrue(report["associativity_verified_on_generators"])
        self.assertFalse(report["scope"]["full_chart_stabilizer_claimed"])
        self.assertTrue(all(
            check["column_bijection"]
            and check["target_preserved"]
            and check["expansion_equivariant"]
            and check["profile_equivariant"]
            and check["entry_coordinate_bijection"]
            and check["entry_support_equivariant"]
            and check["local_cost_metric_equivariant"]
            for check in report["generator_checks"]
        ))

        identity = U3Symmetry.identity()
        generators = symmetry_generators()
        for left in generators:
            self.assertEqual(left.then(left.inverse()), identity)
            for right in generators:
                composite = left.then(right)
                self.assertEqual(
                    composite.entry_permutation(),
                    tuple(right.entry_permutation()[left.entry_permutation()[entry]]
                          for entry in range(27)),
                )
                self.assertEqual(
                    composite.goal_permutation(),
                    tuple(right.goal_permutation()[left.goal_permutation()[goal]]
                          for goal in range(27)),
                )

    def test_q_goal_zero_seed_matching_canonicalization_and_stabilizer(self) -> None:
        matching = ((0, 10), (20, 108), (118, 128), (216, 226))
        canonical = canonical_seed_matching(matching)
        orbit = seed_matching_orbit(matching)
        stabilizer = seed_matching_stabilizer(canonical)
        self.assertEqual(canonical, matching)
        self.assertEqual((len(orbit), len(stabilizer)), (648, 2))
        self.assertEqual(len(orbit) * len(stabilizer), len(symmetry_group()))
        self.assertTrue(all(
            canonical_seed_matching(apply_seed_matching(generator, matching))
            == canonical for generator in symmetry_generators()
        ))


class U3ClosureTests(unittest.TestCase):
    def test_bounded_direct_recomputation_and_coverage_two_guard(self) -> None:
        report = bounded_soundness_check()
        self.assertEqual(
            (report["u2_candidate_count"], report["u2_direct_recomputation_stages"],
             report["u3_bounded_candidate_count"],
             report["u3_direct_recomputation_stages"]),
            (1_000, 11, 514, 4),
        )
        self.assertTrue(report["coverage_two_is_not_closure"])
        self.assertTrue(report["sound_on_declared_controls"])

    def test_snapshots_bind_the_domain_and_rejected_caps_are_transactional(self) -> None:
        oracle = ClosureOracle.from_masks(
            (1, 1, 2), cell_count=2, mode="clean-complete", clean_caps=(1, 1)
        )
        oracle.select(0)
        before = oracle.snapshot()
        with self.assertRaises(U3ClosureError):
            oracle.select(1, enforce_clean_caps=True)
        self.assertEqual(oracle.snapshot(), before)
        oracle.assert_sound()

        other_domain = ClosureOracle.from_masks(
            (1, 2, 3), cell_count=2, mode="clean-complete", clean_caps=(1, 1)
        )
        with self.assertRaises(U3ClosureError):
            other_domain.restore(before)
        with self.assertRaises(U3ClosureError):
            oracle.restore(replace(before, multiplicities=(0, 0)))


class U3MoveTests(unittest.TestCase):
    def test_exact_signed_null_words_and_generator_canonicalization(self) -> None:
        fixtures = (
            (BASE_CORNER, 0),
            (BASE_CORNER, 2_999),
            (BASE_CORNER, 3_000),
            (corners()[-1], 34_499),
        )
        for corner, atom_index in fixtures:
            with self.subTest(corner=corner, atom_index=atom_index):
                move = embedded_move(corner, atom_index, include_signed=True)
                self.assertIs(verify_embedded_move(move), move)
                key = canonical_embedded_move(move.columns)
                self.assertTrue(all(
                    canonical_embedded_move(apply_word(generator, move.columns)) == key
                    for generator in symmetry_generators()
                ))

    def test_cross_corner_duplicates_are_real_and_not_double_counted_by_contract(self) -> None:
        atom_index = 0
        words = Counter(
            embedded_move(corner, atom_index, include_signed=False).columns
            for corner in corners()
        )
        # Atom zero is (0,1,4) and has direction shape 112, hence four
        # containing declared corners for each distinct embedded move.
        self.assertEqual(max(words.values()), 4)
        self.assertEqual(sum(words.values()), 27)
        self.assertLess(len(words), 27)

    def test_native_shell_api_stays_explicitly_bounded(self) -> None:
        report = bounded_native_shell_search(
            range(128), pair_work_limit=1_000, result_limit=8
        )
        self.assertEqual(report["candidate_count"], 128)
        self.assertLessEqual(report["pairs_tested"], 1_000)
        self.assertEqual(report["total_domain_pairs"], 8_128)
        self.assertEqual(report["first_unvisited_pair_ordinal"],
                         report["pairs_tested"])
        self.assertFalse(report["native_u3_shell_complete"])


@unittest.skipUnless(EXTENDED, "set PLAN6_EXTENDED=1 for the full embedded catalog")
class ExtendedU3MoveCatalogTests(unittest.TestCase):
    def test_complete_source_boundaries_deduplication_and_orbit_catalog(self) -> None:
        source = verify_full_embedded_source()
        self.assertEqual(source["embedded_source_move_count"], EMBEDDED_SOURCE_COUNT)
        self.assertEqual(source["unique_embedded_move_count"],
                         UNIQUE_EMBEDDED_MOVE_COUNT)
        self.assertEqual(source["weight_histogram"], {"3": 81_000, "4": 850_500})
        self.assertTrue(source["all_729_coordinate_boundaries_zero"])
        self.assertTrue(source["cross_corner_duplicates_deduplicated"])

        catalog = build_null_move_catalog()
        summary = catalog.summary()
        self.assertEqual(summary["orbit_representative_count"], 810)
        self.assertEqual(summary["representative_weight_histogram"],
                         {"3": 82, "4": 728})
        self.assertEqual(summary["orbit_cardinality_sum"],
                         UNIQUE_EMBEDDED_MOVE_COUNT)
        self.assertEqual(summary["full_orbit_size_histogram"], {
            "81": 2, "162": 7, "324": 52, "648": 201, "1296": 548,
        })
        self.assertTrue(summary["every_representative_has_exact_signed_lift"])
        self.assertTrue(summary["embedded_source_complete"])
        self.assertFalse(summary["native_u3_kernel_complete"])


if __name__ == "__main__":
    unittest.main()
