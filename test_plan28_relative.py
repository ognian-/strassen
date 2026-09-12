#!/usr/bin/env python3
"""Focused semantic checks for the bounded Plan-28 relative shelf."""

from __future__ import annotations

from collections import Counter
from types import SimpleNamespace
import unittest

from plan14_records import add_sparse
from plan17_records import term_sum
from u3_branch import stable_digest
from u3_plan28_relative import (
    EXPECTED_APPLICABLE_VARIANT_COUNT,
    EXPECTED_DIRECTED_DERIVATION_COUNT,
    EXPECTED_JUNCTION_VARIANT_COUNT,
    EXPECTED_NATURAL_DIRECTED_RELATION_COUNT,
    EXPECTED_REVERSIBLE_NODE_COUNT,
    EXPECTED_SELECTED_MOLECULE_COUNT,
    EXPECTED_SELECTED_VARIANT_COUNT,
    EXPECTED_UNDIRECTED_RELATION_COUNT,
    Plan28RelativeError, close_relative_presentations,
    compile_relative_molecule_catalog, initial_demand_incidence,
)


class RelativeMoleculeCatalogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # The compiler is cached.  This is the one deliberate live Plan-14
        # census in the focused suite; it never opens a Plan-27 database.
        cls.catalog = compile_relative_molecule_catalog()

    def test_complete_four_fiber_audit(self) -> None:
        audit = self.catalog.audit
        self.assertEqual(
            (
                audit.selected_molecule_count, audit.boundary_fiber_count,
                audit.primitive_count, audit.variant_count,
                audit.applicable_variant_count, audit.junction_variant_count,
                audit.natural_directed_relation_count,
                audit.undirected_relation_count,
                audit.reversible_node_count,
                audit.directed_derivation_count,
            ),
            (
                EXPECTED_SELECTED_MOLECULE_COUNT,
                EXPECTED_SELECTED_MOLECULE_COUNT,
                EXPECTED_SELECTED_MOLECULE_COUNT,
                EXPECTED_SELECTED_VARIANT_COUNT,
                EXPECTED_APPLICABLE_VARIANT_COUNT,
                EXPECTED_JUNCTION_VARIANT_COUNT,
                EXPECTED_NATURAL_DIRECTED_RELATION_COUNT,
                EXPECTED_UNDIRECTED_RELATION_COUNT,
                EXPECTED_REVERSIBLE_NODE_COUNT,
                EXPECTED_DIRECTED_DERIVATION_COUNT,
            ),
        )
        self.assertTrue(audit.complete)
        self.assertEqual(audit.raw_nonzero_boundary_count, 4)
        self.assertEqual(audit.raw_bridge_node_count, 0)

    def test_only_closed_reversible_relations_become_bridge_nodes(self) -> None:
        self.assertTrue(all(row.boundary_entries
                            for row in self.catalog.primitive_nodes))
        self.assertTrue(all(row.boundary_entries
                            for row in self.catalog.variant_nodes))
        by_id = {row.node_id: row for row in self.catalog.bridge_nodes}
        self.assertEqual(len(by_id), 206)
        for relation in self.catalog.relations:
            self.assertEqual(len(relation.directed_node_ids), 2)
            first, reverse = (by_id[row]
                              for row in relation.directed_node_ids)
            self.assertEqual(
                {first.required_terms, first.produced_terms},
                {reverse.required_terms, reverse.produced_terms},
            )
            self.assertEqual(first.required_terms, reverse.produced_terms)
            self.assertEqual(first.produced_terms, reverse.required_terms)
            for node in (first, reverse):
                self.assertEqual(node.role, "relative_molecule")
                self.assertEqual(
                    term_sum(node.required_terms), term_sum(node.produced_terms)
                )
                self.assertFalse(node.observational_byproducts)
                self.assertEqual(node.physical_cooutput_terms,
                                 node.produced_terms)

    def test_every_directed_variant_preimage_is_retained(self) -> None:
        by_variant = Counter(row.variant_node_id
                             for row in self.catalog.derivations)
        self.assertEqual(len(by_variant), 143)
        self.assertEqual(set(by_variant.values()), {2})
        attached = {
            derivation_id
            for relation in self.catalog.relations
            for _node_id, derivation_ids in relation.derivation_ids_by_node
            for derivation_id in derivation_ids
        }
        self.assertEqual(
            attached,
            {row.derivation_id for row in self.catalog.derivations},
        )
        nodes = {row.node_id: row for row in self.catalog.bridge_nodes}
        for derivation in self.catalog.derivations:
            self.assertIn(derivation.derivation_id,
                          nodes[derivation.bridge_node_id].provenance_ids)
            self.assertTrue(derivation.substitution_provenances)
            self.assertTrue(derivation.atom_relation_sha256s)

    def test_boundary_mutation_fails_before_node_construction(self) -> None:
        primitive = self.catalog.primitive_nodes[0]
        variant = next(
            row for row in self.catalog.variant_nodes
            if row.molecule_id == primitive.molecule_id
        )
        natural = close_relative_presentations(primitive, variant)
        self.assertEqual(term_sum(natural[0]), term_sum(natural[1]))
        cell = variant.boundary_entries[0][0]
        bad = SimpleNamespace(
            origin=variant.origin, molecule_id=variant.molecule_id,
            boundary_entries=add_sparse(variant.boundary_entries, ((cell, 1),)),
            source_terms=variant.source_terms, target_terms=variant.target_terms,
        )
        with self.assertRaisesRegex(Plan28RelativeError, "exact nonzero"):
            close_relative_presentations(primitive, bad)  # type: ignore[arg-type]

    def test_initial_incidence_requires_a_literal_producer_hit(self) -> None:
        selected = self.catalog.bridge_nodes[0]
        demand_id = stable_digest("plan28-relative-mini-demand")
        demand = SimpleNamespace(
            demand_id=demand_id,
            missing_companions=(selected.produced_terms[0],),
            cooutputs=(selected.required_terms[0],),
        )
        rows = initial_demand_incidence(self.catalog, (demand,))
        match = next(row for row in rows
                     if row.bridge_node_id == selected.node_id)
        self.assertEqual(match.demand_id, demand_id)
        self.assertIn(selected.produced_terms[0], match.produced_missing_terms)
        self.assertIn(selected.required_terms[0], match.required_cooutput_terms)
        no_hole = SimpleNamespace(
            demand_id=demand_id, missing_companions=(), cooutputs=demand.cooutputs,
        )
        self.assertEqual(
            initial_demand_incidence(self.catalog, (no_hole,)), (),
        )


if __name__ == "__main__":
    unittest.main()
