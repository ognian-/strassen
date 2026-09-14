#!/usr/bin/env python3
"""Focused exact and mutation tests for Plan 29's relation forest."""

from __future__ import annotations

from collections import Counter
from dataclasses import fields
import unittest

from plan29_relation_records import (
    ClosedLoopRecord, FiberRelationBasis, Plan29RelationRecordError,
    RelationBasisAtlas, RelationBasisEdge, canonical_counter,
)
from u3_plan29_relation_basis import (
    PLAN28_ARTIFACT_SHA256, Plan29RelationBasisError,
    compile_relation_basis, synthesize_relation, verify_relation_basis,
)


def _create(record, **updates):
    id_names = {RelationBasisEdge: "edge_id", FiberRelationBasis: "fiber_id",
                ClosedLoopRecord: "loop_id", RelationBasisAtlas: "atlas_id"}
    values = {
        field.name: getattr(record, field.name) for field in fields(record)
        if field.name != id_names[type(record)]
    }
    values.update(updates)
    return type(record).create(**values)


class Plan29RelationBasisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.atlas = compile_relation_basis()
        cls.edges = tuple(edge for fiber in cls.atlas.fibers
                          for edge in fiber.edges)

    def test_complete_quadratic_census_compresses_to_exact_forest(self) -> None:
        atlas = self.atlas
        self.assertEqual(atlas.source_artifact_sha256,
                         PLAN28_ARTIFACT_SHA256)
        self.assertEqual((len(atlas.fibers), atlas.vertex_count), (236, 3_342))
        self.assertEqual(atlas.evaluated_pair_count, 45_739)
        self.assertEqual(atlas.retained_edge_count, 3_106)
        self.assertEqual(atlas.serialized_ambiguity_count, 20_000)
        self.assertTrue(atlas.serialized_ambiguities_factored)
        self.assertTrue(atlas.all_pair_paths_certified)
        self.assertTrue(all(fiber.evaluated_pair_count
                            == len(fiber.vertices) * (len(fiber.vertices) - 1) // 2
                            and len(fiber.edges) == len(fiber.vertices) - 1
                            for fiber in atlas.fibers))
        self.assertTrue(verify_relation_basis(atlas))

    def test_edges_preserve_multiplicity_effect_and_729_replay(self) -> None:
        self.assertEqual(
            self.atlas.classification_counts,
            (("nontrivial_critical_pair", 3_106),),
        )
        self.assertEqual(
            self.atlas.reduction_classification_counts,
            (("context_blocked_relation", 17),
             ("typed_local_relative_relation", 3_089)),
        )
        residual_shapes = Counter(tuple(sorted((
            sum(count for _identifier, count in edge.left_node_counter),
            sum(count for _identifier, count in edge.right_node_counter),
        ))) for edge in self.edges)
        self.assertEqual(residual_shapes, {
            (2, 2): 2_775, (3, 3): 314, (0, 3): 13, (0, 2): 4,
        })
        self.assertEqual(sum(
            not edge.effect_required_counter
            and not edge.effect_produced_counter for edge in self.edges
        ), 332)
        self.assertTrue(all(
            edge.exact_effect_equal and edge.equations_verified == 729
            and edge.orientation == "undirected_host_required"
            and edge.host_orientation_required
            and edge.application_authority == "none_without_exact_host"
            and not edge.free_supplier for edge in self.edges
        ))
        # A multiset, not a set, is serialized at every vertex and edge.
        sample = self.edges[0].to_data()
        self.assertIn("left_node_counter", sample)
        self.assertIn("effect_required_counter", sample)
        self.assertNotIn("execution_nodes", sample)

    def test_unique_path_synthesizes_direct_endpoint_relation(self) -> None:
        fiber = max(self.atlas.fibers, key=lambda row: len(row.vertices))
        source, target = fiber.vertices[0][0], fiber.vertices[-1][0]
        relation = synthesize_relation(
            self.atlas, fiber.item_id, source, target,
        )
        reverse = synthesize_relation(
            self.atlas, fiber.item_id, target, source,
        )
        self.assertEqual(len(fiber.vertices), 132)
        self.assertTrue(relation.path)
        self.assertEqual(
            tuple((edge_id, -direction)
                  for edge_id, direction in reversed(relation.path)),
            reverse.path,
        )
        self.assertEqual(relation.common_node_counter,
                         reverse.common_node_counter)
        self.assertEqual(relation.source_node_counter,
                         reverse.target_node_counter)
        self.assertEqual(relation.target_node_counter,
                         reverse.source_node_counter)
        self.assertEqual(relation.effect_required_counter,
                         reverse.effect_required_counter)
        self.assertEqual(relation.effect_produced_counter,
                         reverse.effect_produced_counter)
        self.assertTrue(relation.exact_effect_equal)
        self.assertEqual(relation.equations_verified, 729)
        self.assertEqual(relation.application_authority,
                         "none_without_exact_host")
        self.assertFalse(relation.free_supplier)

    def test_closed_loops_are_matched_deletions_not_free_productions(self) -> None:
        loops = self.atlas.closed_loops
        self.assertEqual(len(loops), 290)
        self.assertEqual(self.atlas.closed_loop_size_counts,
                         ((2, 277), (3, 13)))
        self.assertTrue(all(
            row.roles == ("fixed_service",) * row.node_count
            and row.support_minimal and row.exact_complete_effect_zero
            and row.equations_verified == 729
            and row.physical_cooutput_count == 0
            and row.parameterized_node_count == 0
            and row.use_mode
            == "delete_only_after_full_host_multiset_match"
            and not row.free_supplier for row in loops
        ))
        with self.assertRaises(Plan29RelationRecordError):
            _create(loops[0], free_supplier=True)

    def test_semantic_effect_mutation_is_rejected_after_outer_ids_rehash(self) -> None:
        fiber = next(row for row in self.atlas.fibers for edge in row.edges
                     if edge.effect_required_counter)
        edge = next(row for row in fiber.edges
                    if row.effect_required_counter)
        effect = Counter(dict(edge.effect_required_counter))
        effect[next(iter(effect))] += 1
        mutated_edge = _create(
            edge, effect_required_counter=canonical_counter(effect),
        )
        mutated_edges = tuple(sorted(
            (mutated_edge if row.edge_id == edge.edge_id else row
             for row in fiber.edges), key=lambda row: row.edge_id,
        ))
        mutated_fiber = _create(fiber, edges=mutated_edges)
        mutated_fibers = tuple(sorted(
            (mutated_fiber if row.fiber_id == fiber.fiber_id else row
             for row in self.atlas.fibers),
            key=lambda row: (row.view, row.item_id),
        ))
        mutated_atlas = _create(self.atlas, fibers=mutated_fibers)
        self.assertNotEqual(mutated_atlas.atlas_id, self.atlas.atlas_id)
        with self.assertRaises(Plan29RelationBasisError):
            verify_relation_basis(mutated_atlas)

    def test_node_multiplicity_and_orientation_mutations_reach_their_gates(
        self,
    ) -> None:
        fiber = next(row for row in self.atlas.fibers
                     if row.edges and row.edges[0].left_node_counter)
        edge = next(row for row in fiber.edges if row.left_node_counter)
        left = Counter(dict(edge.left_node_counter))
        left[next(iter(left))] += 1
        mutated_edge = _create(edge, left_node_counter=canonical_counter(left))
        with self.assertRaises(Plan29RelationRecordError):
            _create(fiber, edges=tuple(sorted(
                (mutated_edge if row.edge_id == edge.edge_id else row
                 for row in fiber.edges), key=lambda row: row.edge_id,
            )))
        with self.assertRaises(Plan29RelationRecordError):
            _create(edge, orientation="left_to_right")

    def test_cross_fiber_or_reflexive_synthesis_is_rejected(self) -> None:
        first, second = self.atlas.fibers[:2]
        with self.assertRaises(Plan29RelationBasisError):
            synthesize_relation(
                self.atlas, first.item_id,
                first.vertices[0][0], second.vertices[0][0],
            )
        with self.assertRaises(Plan29RelationBasisError):
            synthesize_relation(
                self.atlas, first.item_id,
                first.vertices[0][0], first.vertices[0][0],
            )


if __name__ == "__main__":
    unittest.main()
