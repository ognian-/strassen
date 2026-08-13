#!/usr/bin/env python3
"""Focused exact replay and mutation tests for Plan 17's micro-atlas."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
import builtins
import inspect
import unittest
from unittest.mock import patch

from plan14_records import add_sparse, flatten_tensor_entries, negate_sparse
from plan17_fixture_data import load_literal_fixture
from plan17_records import Plan17RecordError, TermWitness, term_sum
from u3_branch import stable_digest
from u3_plan14_blocks import coordinate_block26_control
from u3_plan17_replay import (
    EXPECTED_K21_SHA256,
    EXPECTED_PROFILE_SET_SHA256,
    ROOT_COLUMNS,
    compile_replay_atlas,
    reconcile_profiles,
    replay_report,
    peel_rooted_entry_step,
    rooted_entry_step_ledgers,
    verify_replay_atlas,
)


EXPECTED_FACTORIZATIONS = {
    ((20, 128), (92, 2252), (19329, 19646, 25726, 39901)),
    ((20, 128), (92, 2252), (19329, 25719, 39896, 39901)),
    ((226, 472), (4366, 10444), (49294, 63435, 63468, 64695)),
    ((226, 472), (4366, 10444), (49294, 63423, 63435, 64684)),
    ((20, 266), (92, 6170), (23379, 23476, 25726, 62176)),
}
EXPECTED_FLIPS = {
    ((19646, 25726), (25719, 39896)),
    ((63468, 64695), (63423, 64684)),
}


class Plan17ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        compile_replay_atlas.cache_clear()
        cls.atlas = compile_replay_atlas()

    def test_compact_fixture_is_closed_under_all_operation_endpoints(self) -> None:
        fixture = self.atlas.fixture
        endpoint_keys = {
            term.term_key
            for operation in fixture.operations
            for term in operation.required_terms + operation.produced_terms
        }
        self.assertEqual(len(fixture.term_witnesses), 53)
        self.assertEqual(len(fixture.operations), 16)
        self.assertEqual(len(endpoint_keys), 32)
        self.assertLessEqual(endpoint_keys, set(fixture.term_by_key))

        raw = load_literal_fixture()
        raw_witnesses = {
            (row["column"], tuple(tuple(value) for value in row["entries"]))
            for row in raw["witnesses"]
        }
        raw_endpoints = {
            (term[0], tuple(tuple(value) for value in term[1]))
            for operation in raw["operations"]
            for side in ("required_terms", "produced_terms")
            for term in operation[side]
        }
        self.assertEqual(endpoint_keys, raw_endpoints)
        self.assertLessEqual(raw_endpoints, raw_witnesses)

    def test_root_is_matched_to_literal_coordinate_control(self) -> None:
        control = coordinate_block26_control()
        expected = tuple(sorted(
            (column, term.factors, flatten_tensor_entries(term.expand()))
            for column, term in zip(
                control.indices, control.decomposition.terms,
            )
        ))
        actual = tuple(sorted(
            (term.column, term.factors, term.entries)
            for term in self.atlas.root_terms
        ))
        self.assertEqual(actual, expected)
        self.assertEqual(tuple(term.column for term in self.atlas.root_terms),
                         ROOT_COLUMNS)
        self.assertEqual(term_sum(self.atlas.root_terms),
                         flatten_tensor_entries(control.decomposition.expand()))

    def test_five_prefix_application_replays_are_literal(self) -> None:
        self.assertTrue(verify_replay_atlas(self.atlas))
        self.assertEqual(len(self.atlas.entries), 5)
        root_target = term_sum(self.atlas.root_terms)
        for entry in self.atlas.entries:
            self.assertEqual(len(entry.source_terms), 27)
            self.assertEqual(len(entry.result_terms), 28)
            self.assertEqual(len(entry.source_derivation_ids), 3)
            self.assertEqual(len(entry.result_derivation_ids), 4)
            self.assertEqual(entry.result_derivation_ids[:-1],
                             entry.source_derivation_ids)
            self.assertEqual(entry.result_derivation_ids[-1],
                             entry.application_production_id)
            self.assertEqual(
                add_sparse(term_sum(entry.source_terms),
                           negate_sparse(root_target)),
                entry.source_boundary_entries,
            )
            self.assertEqual(entry.source_goal_pairs, (entry.goal_pair,))
            self.assertLessEqual(set(entry.source_resource_columns),
                                 set(entry.resource_columns))
            self.assertEqual(
                add_sparse(term_sum(entry.result_terms),
                           negate_sparse(root_target)),
                entry.relative_boundary,
            )
            self.assertTrue(entry.relative_boundary)
            self.assertEqual(entry.relative_equations_checked, 729)

    def test_k21_and_patch7_are_derived_with_declared_typing(self) -> None:
        common = Counter(
            row.term_key for row in self.atlas.entries[0].result_terms
        )
        for entry in self.atlas.entries[1:]:
            common &= Counter(row.term_key for row in entry.result_terms)
        self.assertEqual(Counter(row.term_key for row in self.atlas.k21_terms),
                         common)
        self.assertEqual(len(self.atlas.k21_terms), 21)
        self.assertEqual(
            stable_digest([[row.column, [list(value) for value in row.entries]]
                           for row in self.atlas.k21_terms]),
            EXPECTED_K21_SHA256,
        )
        self.assertEqual(sum(row.spatial_class == "pure"
                             and not row.flexible
                             for row in self.atlas.k21_terms), 7)
        self.assertEqual(sum(row.spatial_class == "margin"
                             and row.flexible and row.profile == "111"
                             for row in self.atlas.k21_terms), 14)
        for patch in self.atlas.patches:
            self.assertEqual(len(patch.patch_terms), 7)
            self.assertEqual(patch.spatial_inventory,
                             (("junction", 3), ("margin", 4)))
            self.assertEqual(patch.flexibility_inventory,
                             (("core", 4), ("flexible", 3)))

    def test_all_seed_factorizations_and_exact_flips(self) -> None:
        observed = {
            (row.goal_pair,
             tuple(term.column for term in row.source_singletons),
             tuple(term.column for term in row.refinement_terms))
            for row in self.atlas.factorizations
        }
        self.assertEqual(observed, EXPECTED_FACTORIZATIONS)
        for row in self.atlas.factorizations:
            self.assertEqual(term_sum(row.refinement_terms),
                             row.seed_term.entries)
            self.assertEqual((row.refinement_rank, row.relation_rank), (4, 4))
            self.assertTrue(row.minimal_circuit)
            self.assertEqual(row.equations_checked, 729)

        flips = {
            (tuple(term.column for term in row.left_terms),
             tuple(term.column for term in row.right_terms))
            for row in self.atlas.flips
        }
        # Parent ordering is canonical by factorization ID, so orient each
        # equality only for comparison with the human regression table.
        normalized = {min((left, right), (right, left))
                      for left, right in flips}
        expected = {min((left, right), (right, left))
                    for left, right in EXPECTED_FLIPS}
        self.assertEqual(normalized, expected)
        for row in self.atlas.flips:
            self.assertEqual(term_sum(row.left_terms), term_sum(row.right_terms))
            self.assertEqual(row.relation_rank, 3)
            self.assertTrue(row.minimal_circuit)
            self.assertEqual(row.equations_checked, 729)

    def test_collapsed_states_are_open_25_term_diamonds(self) -> None:
        root_target = term_sum(self.atlas.root_terms)
        for diamond in self.atlas.diamonds:
            self.assertEqual(len(diamond.primitive_state_terms), 25)
            self.assertTrue(diamond.relative_boundary)
            self.assertEqual(
                term_sum(diamond.primitive_state_terms),
                add_sparse(root_target, diamond.relative_boundary),
            )
            self.assertEqual(len(diamond.short_operation_ids), 1)
            self.assertEqual(len(diamond.long_operation_ids), 5)
            self.assertNotEqual(diamond.short_operation_ids,
                                diamond.long_operation_ids)
            self.assertNotEqual(diamond.short_resource_columns,
                                diamond.long_resource_columns)
            self.assertTrue(diamond.q_eq_equal)
            self.assertFalse(diamond.q_app_equal)

        report = replay_report()
        self.assertEqual(report["collapsed_state_term_count"], 25)
        self.assertEqual(report["collapsed_state_deficit"], 1)
        self.assertTrue(report["collapsed_states_are_open"])
        self.assertFalse(report["rank23_algorithm_claimed"])

    def test_nonzero_open_steps_peel_only_to_stored_predecessors(self) -> None:
        for entry in self.atlas.entries:
            ledgers = rooted_entry_step_ledgers(entry, self.atlas)
            self.assertEqual(len(ledgers), 4)
            open_ordinals = [index for index, row in enumerate(ledgers)
                             if row["operation_boundary"]]
            self.assertTrue(open_ordinals)
            for ordinal in open_ordinals:
                peeled = peel_rooted_entry_step(
                    entry, ordinal, self.atlas,
                )
                self.assertTrue(peeled["stored_edge_only"])
                self.assertEqual(peeled["predecessor_terms"],
                                 ledgers[ordinal]["predecessor_terms"])
                self.assertEqual(peeled["bound_result_terms"],
                                 ledgers[ordinal]["result_terms"])
        with self.assertRaises(ValueError):
            peel_rooted_entry_step(self.atlas.entries[0], 4, self.atlas)

    def test_runtime_path_is_embedded_and_does_not_read_tmp(self) -> None:
        import plan17_fixture_data
        import u3_plan17_replay

        source = inspect.getsource(u3_plan17_replay)
        self.assertNotIn("from u3_plan16", source)
        self.assertNotIn("import u3_plan16", source)
        self.assertNotIn("open('/tmp", source)
        self.assertNotIn('open("/tmp', source)
        self.assertIn("_BLOB", inspect.getsource(plan17_fixture_data))

        original_open = builtins.open
        def guarded_open(path, *args, **kwargs):
            if str(path).startswith("/tmp"):
                raise AssertionError("Plan-17 replay attempted a /tmp read")
            return original_open(path, *args, **kwargs)

        compile_replay_atlas.cache_clear()
        with patch("builtins.open", side_effect=guarded_open):
            self.assertTrue(verify_replay_atlas(compile_replay_atlas()))

    def test_compact_profiles_reconcile_without_starting_a_producer(self) -> None:
        raw = load_literal_fixture()
        result = reconcile_profiles({
            "entry_seed_profiles": raw["profiles"],
            "entry_seed_profile_set_sha256": EXPECTED_PROFILE_SET_SHA256,
        })
        self.assertEqual(result["status"], "matched")
        self.assertFalse(result["producer_started"])
        with self.assertRaises(ValueError):
            reconcile_profiles({
                "entry_seed_profiles": raw["profiles"],
                "entry_seed_profile_set_sha256": "0" * 64,
            })


class Plan17ReplayMutationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.atlas = compile_replay_atlas()

    def test_changed_tensor_coefficient_and_factor_sign_reach_record_gate(self) -> None:
        term = self.atlas.fixture.term_witnesses[0]
        cell, coefficient = term.entries[0]
        with self.assertRaises(Plan17RecordError):
            replace(term, entries=((cell, coefficient + 1),))
        factors = (tuple(-value for value in term.factors[0]),
                   term.factors[1], term.factors[2])
        with self.assertRaises(Plan17RecordError):
            replace(term, factors=factors)

    def test_wrong_seed_and_duplicate_multiset_reach_record_gate(self) -> None:
        first, second = self.atlas.factorizations[:2]
        with self.assertRaises(Plan17RecordError):
            replace(first, seed_term=second.seed_term)
        patch_row = self.atlas.patches[0]
        duplicated = tuple(sorted(
            patch_row.k21_terms[:-1] + (patch_row.k21_terms[0],),
            key=lambda row: row.term_key,
        ))
        with self.assertRaises(Plan17RecordError):
            replace(patch_row, k21_terms=duplicated)

    def test_flipped_relation_sign_reaches_exact_equality_gate(self) -> None:
        flip = self.atlas.flips[0]
        term = flip.left_terms[0]
        factors = (tuple(-value for value in term.factors[0]),
                   term.factors[1], term.factors[2])
        entries = negate_sparse(term.entries)
        payload = {
            "schema": "plan17_literal_term_witness_v1",
            "column": term.column,
            "entries": [list(row) for row in entries],
            "factors": [list(row) for row in factors],
            "spatial_class": term.spatial_class,
            "profile": term.profile,
            "flexible": term.flexible,
        }
        negated = TermWitness(
            term.column, entries, factors, term.spatial_class, term.profile,
            term.flexible, stable_digest(payload),
        )
        mutated_side = tuple(sorted(
            (negated, flip.left_terms[1]), key=lambda row: row.term_key,
        ))
        with self.assertRaises(Plan17RecordError):
            replace(flip, left_terms=mutated_side)

    def test_goal_resource_and_history_mutations_reach_replay_gate(self) -> None:
        entry = self.atlas.entries[0]
        changed_goal = replace(entry, goal_pair=(0, 1))
        entries = tuple(changed_goal if row.entry_id == entry.entry_id else row
                        for row in self.atlas.entries)
        self.assertFalse(verify_replay_atlas(replace(self.atlas,
                                                     entries=entries)))

        shortened_resources = replace(
            entry, resource_columns=entry.resource_columns[:-1],
        )
        entries = tuple(shortened_resources
                        if row.entry_id == entry.entry_id else row
                        for row in self.atlas.entries)
        self.assertFalse(verify_replay_atlas(replace(self.atlas,
                                                     entries=entries)))

        shortened_source_resources = replace(
            entry,
            source_resource_columns=entry.source_resource_columns[:-1],
        )
        entries = tuple(shortened_source_resources
                        if row.entry_id == entry.entry_id else row
                        for row in self.atlas.entries)
        self.assertFalse(verify_replay_atlas(replace(self.atlas,
                                                     entries=entries)))

        diamond = self.atlas.diamonds[0]
        merged = replace(
            diamond,
            long_operation_ids=(diamond.short_operation_ids[0],) * 5,
        )
        diamonds = tuple(merged if row.entry_id == diamond.entry_id else row
                         for row in self.atlas.diamonds)
        self.assertFalse(verify_replay_atlas(replace(self.atlas,
                                                     diamonds=diamonds)))


if __name__ == "__main__":
    unittest.main()
