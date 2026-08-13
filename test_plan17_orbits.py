"""Focused exact and mutation tests for Plan 17 rooted symmetry."""

from __future__ import annotations

import ast
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
import unittest

from plan14_records import add_sparse
from u3_plan14_atoms import ExactPresentationTerm
from u3_plan15_grammar import GrammarProduction
from u3_symmetry import U3Symmetry
from u3_plan17_orbits import (
    Plan17OrbitError,
    _burnside_orbit_count,
    derive_root_stabilizer,
    registry_operation_action,
    root_stabilizer_report,
    rooted_orbit_report,
    signed_root_terms,
    symmetry_id,
    transform_exact_term,
    transform_exact_terms,
    transform_sparse,
    transform_term_key,
)


class Plan17RootStabilizerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.group = derive_root_stabilizer()
        cls.report = root_stabilizer_report()

    def test_complete_signed_root_stabilizer_is_derived(self) -> None:
        self.assertEqual(len(self.group), 6)
        self.assertEqual(self.report["ambient_target_group_order"], 1_296)
        self.assertEqual(self.report["root_term_count"], 26)
        self.assertTrue(self.report["derived_not_assumed"])
        self.assertTrue(self.report["literal_factor_action_verified"])
        self.assertEqual(
            self.report["root_column_orbit_count_direct"],
            self.report["root_column_orbit_count_burnside"],
        )
        self.assertEqual(self.report["root_column_orbit_count_direct"], 6)
        self.assertEqual(
            self.report["root_column_orbit_size_histogram"], {1: 2, 6: 4},
        )

    def test_group_and_concrete_action_laws(self) -> None:
        identity = U3Symmetry.identity()
        active = set(self.group)
        self.assertIn(identity, active)
        for left in self.group:
            self.assertIn(left.inverse(), active)
            self.assertEqual(left.then(left.inverse()), identity)
            for right in self.group:
                self.assertIn(left.then(right), active)
                cell = left.then(right).cell_permutation()
                self.assertEqual(cell, tuple(
                    right.cell_permutation()[left.cell_permutation()[index]]
                    for index in range(729)
                ))

    def test_every_element_fixes_all_factor_bearing_root_terms(self) -> None:
        root = signed_root_terms()
        source = tuple((term.column_index, term.factors,
                        term.signed_entries) for term in root)
        for element in self.group:
            image = transform_exact_terms(root, element)
            self.assertEqual(
                tuple((term.column_index, term.factors, term.signed_entries)
                      for term in image),
                source,
            )

    def test_factor_coefficient_mutation_is_not_silently_transportable(self) -> None:
        term = signed_root_terms()[0]
        mutated = list(term.unsigned_entries)
        cell, coefficient = mutated[0]
        mutated[0] = (cell, -coefficient)
        with self.assertRaisesRegex(Exception, "expand to their exact tensor"):
            replace(term, unsigned_entries=tuple(mutated))

    def test_burnside_rejects_a_noninvariant_universe(self) -> None:
        root_columns = tuple(term.column_index for term in signed_root_terms())
        moving = next(column for column in root_columns
                      if any(element.column_image(column) != column
                             for element in self.group))
        with self.assertRaisesRegex(Plan17OrbitError, "left the declared"):
            _burnside_orbit_count(
                (moving,), self.group,
                lambda column, element: element.column_image(column),
            )


class Plan17OperationNaturalityTests(unittest.TestCase):
    @staticmethod
    def _synthetic_registry():
        group = derive_root_stabilizer()
        root = signed_root_terms()
        element = next(
            row for row in group
            if any(row.column_image(term.column_index) != term.column_index
                   for term in root)
        )
        source_term = next(
            term for term in root
            if element.column_image(term.column_index) != term.column_index
        ).with_presentation_sign(-1)
        target_term = next(
            term for term in root
            if term.column_index not in {
                source_term.column_index,
                element.column_image(source_term.column_index),
            }
        ).with_presentation_sign(1)
        terms = tuple(sorted((source_term, target_term),
                             key=lambda row: row.canonical_key))
        first = GrammarProduction(
            "1" * 64, "targeted_zero_relation", terms,
            add_sparse(*(row.signed_entries for row in terms)), None, 0,
            ("synthetic-source",),
        )
        image_terms = transform_exact_terms(terms, element)
        second = GrammarProduction(
            "2" * 64, "targeted_zero_relation", image_terms,
            transform_sparse(first.boundary_entries, element), None, 0,
            ("synthetic-target",),
        )
        def wrap(row):
            return SimpleNamespace(
                production_id=row.production_id,
                grammar_production=row,
                required_terms=row.required_terms,
                produced_terms=row.produced_terms,
            )
        rows = (wrap(first), wrap(second))
        return SimpleNamespace(productions=rows), group, first, second, element

    def test_selected_sources_search_the_complete_registry(self) -> None:
        registry, group, first, second, element = self._synthetic_registry()
        rows = registry_operation_action(
            registry, group, (first.production_id,),
        )
        self.assertEqual(len(rows), len(group))
        self.assertEqual(
            {row.source_production_id for row in rows},
            {first.production_id},
        )
        # Identity maps to itself; the chosen nontrivial element maps to an
        # operation outside the selected source set but inside the registry.
        self.assertTrue(any(
            row.target_production_ids == (first.production_id,)
            for row in rows
        ))
        image_row = next(
            row for row in rows
            if row.symmetry_element_id
            == symmetry_id(element)
        )
        self.assertEqual(image_row.target_production_ids,
                         (second.production_id,))
        self.assertTrue(image_row.registry_replayable)
        self.assertFalse(image_row.endpoint_only)
        self.assertFalse(image_row.provenance_transport_verified)
        self.assertEqual(
            image_row.provenance_transport_status,
            "undefined_nonidentity_provenance_action",
        )
        identity_row = next(
            row for row in rows
            if row.symmetry_element_id == symmetry_id(U3Symmetry.identity())
        )
        self.assertEqual(
            identity_row.provenance_target_production_ids,
            (first.production_id,),
        )
        self.assertTrue(identity_row.provenance_transport_verified)
        self.assertEqual(identity_row.provenance_transport_status,
                         "identity_exact")

    def test_absent_selected_operation_is_rejected(self) -> None:
        registry, group, *_ = self._synthetic_registry()
        with self.assertRaisesRegex(Plan17OrbitError, "absent production"):
            registry_operation_action(
                registry, group, ("0" * 64,),
            )


class Plan17BoundedOrbitIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = rooted_orbit_report()

    def test_complete_semantic_saturation_is_distinct_from_authority(self) -> None:
        report = self.report
        self.assertEqual(report["literal_endpoint_image_count"], 30)
        self.assertEqual(
            report["local_semantic_replayable_endpoint_image_count"], 30,
        )
        self.assertEqual(report["registry_replayable_endpoint_image_count"], 5)
        self.assertEqual(
            report["rooted_symmetry_reachable_endpoint_image_count"], 5,
        )
        self.assertEqual(
            report["operation_semantic_only_endpoint_image_count"], 25,
        )
        self.assertEqual(report["endpoint_only_image_count"], 0)
        self.assertFalse(report["full_g15_nonidentity_membership_checked"])
        self.assertFalse(report["broad_g15_producer_started"])
        self.assertFalse(
            report["semantic_operation_match_promoted_to_provenance_transport"]
        )

    def test_runtime_module_has_no_broad_plan15_or_plan16_producer_import(self) -> None:
        tree = ast.parse(Path(__file__).with_name(
            "u3_plan17_orbits.py"
        ).read_text())
        modules = {
            node.module for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom)
        } | {
            alias.name for node in ast.walk(tree)
            if isinstance(node, ast.Import) for alias in node.names
        }
        self.assertNotIn("u3_plan16_resume", modules)
        self.assertNotIn("u3_plan15_grammar", modules)

    def test_endpoint_and_factorization_burnside_counts_replay(self) -> None:
        report = self.report
        self.assertEqual(report["rooted_endpoint_orbit_count_direct"], 5)
        self.assertEqual(report["rooted_endpoint_orbit_count_burnside"], 5)
        self.assertEqual(report["rooted_endpoint_orbit_size_histogram"], {6: 5})
        self.assertEqual(report["factorization_image_count"], 30)
        self.assertEqual(report["factorization_orbit_count_direct"], 5)
        self.assertEqual(report["factorization_orbit_count_burnside"], 5)
        self.assertEqual(report["factorization_orbit_size_histogram"], {6: 5})
        self.assertEqual(report["observed_primitive_seed_count"], 3)
        self.assertEqual(report["primitive_seed_image_count"], 18)
        self.assertEqual(report["primitive_seed_orbit_count_direct"], 3)
        self.assertEqual(report["primitive_seed_orbit_count_burnside"], 3)
        self.assertEqual(report["primitive_seed_orbit_size_histogram"], {6: 3})
        self.assertEqual(report["portable_factorization_class_count"], 2)
        self.assertEqual(
            report["portable_factorization_class_size_histogram"], {2: 1, 3: 1},
        )
        observed_classes = {
            frozenset((member["seed_column"],
                       tuple(member["refinement_columns"]))
                      for member in row["members"])
            for row in report["portable_factorization_classes"]
        }
        self.assertEqual(observed_classes, {
            frozenset({
                (19419, (19329, 19646, 25726, 39901)),
                (53344, (49294, 63423, 63435, 64684)),
                (23381, (23379, 23476, 25726, 62176)),
            }),
            frozenset({
                (19419, (19329, 25719, 39896, 39901)),
                (53344, (49294, 63435, 63468, 64695)),
            }),
        })
        for row in report["portable_factorization_classes"]:
            self.assertEqual(len(row["directed_transport_witnesses"]),
                             row["size"] ** 2)


if __name__ == "__main__":
    unittest.main()
