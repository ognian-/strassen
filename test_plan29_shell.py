#!/usr/bin/env python3
"""Focused regressions for Plan 29's finite smallest-shell compiler."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
import unittest

from plan17_records import term_sum
from plan29_shell_records import (
    EXPECTED_B478_SOURCE_PRODUCERS,
    EXPECTED_DEMAND_FACING_ROWS,
    EXPECTED_DIRECTED_COMPOSITES,
    EXPECTED_DIRECTED_PRIMITIVES,
    EXPECTED_GRAMMAR_HOLE_DEMANDS,
    EXPECTED_GRAMMAR_HOLE_OUTCOMES,
    EXPECTED_GRAMMAR_HOLE_WITNESSES,
    EXPECTED_HOLE_PRODUCING_COMPOSITES,
    EXPECTED_ISOLATED_COLLISION_CLEAN_COMPOSITES,
    EXPECTED_PRIVATE_SEAMS,
    EXPECTED_RAW_SEAM_DERIVATIONS,
    EXPECTED_SUPPORT_ONLY_COMPLEMENT,
    EXPECTED_TRIVIAL_SEAM_DERIVATIONS,
    EXPECTED_UNDIRECTED_COMPOSITES,
    EXPECTED_UNDIRECTED_PRIMITIVES,
    Plan29ShellRecordError,
)
from u3_plan29_shell import (
    B478_DEMAND_ID, EXPECTED_B478_SOURCE_PRODUCER_OPERATION_IDS,
    EXPECTED_PLAN28_ARTIFACT_SHA256, compile_plan29_shell,
)


EXPECTED_CATALOG_ID = (
    "89262c8fe6f04f02f4162cc15bd2dd105be51a6f56e36edff5daa01b75194604"
)
EXPECTED_AUDIT_ID = (
    "1c6dfc5443b1988de77b27e12e779519c7d8ed5202cc21e2092b0f2e61a15c6e"
)
EXPECTED_B478_JOINT_ID = (
    "bef08227d57fc093adc4e34a28ee7afb6fbe4d00196c324d3309b48437d30c03"
)
EXPECTED_SOURCE_PRODUCER_IDS = (
    "24dcf15fb8311bd9359db2e08cc6f74ccc74171836a4f803448bd231ab2ae5fe",
    "f883dfcacc144cea81847c2dee46c3f2dcd9bf9616973cb93a7fb5e616f59f26",
)
EXPECTED_PRIMITIVE_SCHEDULE_ORDINALS = (
    4, 5, 26, 27, 58, 59, 172, 173,
    184, 185, 200, 201, 216, 217, 232, 233,
)


class Plan29SmallestShellTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # One bounded 70 MiB artifact read plus one 240-row mathematical shell;
        # no Plan-27 SQLite database or upstream campaign is opened.
        cls.catalog = compile_plan29_shell()

    def test_frozen_identity_and_complete_census(self) -> None:
        catalog = self.catalog
        audit = catalog.audit
        self.assertEqual(catalog.artifact_sha256,
                         EXPECTED_PLAN28_ARTIFACT_SHA256)
        self.assertEqual(catalog.catalog_id, EXPECTED_CATALOG_ID)
        self.assertEqual(audit.audit_id, EXPECTED_AUDIT_ID)
        self.assertTrue(audit.complete)
        self.assertEqual(
            (
                audit.grammar_hole_outcome_count,
                audit.grammar_hole_demand_count,
                audit.grammar_hole_witness_count,
                audit.support_only_complement_count,
                audit.demand_facing_row_count,
                audit.undirected_primitive_count,
                audit.directed_primitive_count,
                audit.private_seam_count,
                audit.raw_seam_derivation_count,
                audit.trivial_seam_derivation_count,
                audit.directed_composite_count,
                audit.undirected_composite_count,
                audit.hole_producing_composite_count,
                audit.isolated_collision_clean_composite_count,
                audit.b478_source_producer_count,
            ),
            (
                EXPECTED_GRAMMAR_HOLE_OUTCOMES,
                EXPECTED_GRAMMAR_HOLE_DEMANDS,
                EXPECTED_GRAMMAR_HOLE_WITNESSES,
                EXPECTED_SUPPORT_ONLY_COMPLEMENT,
                EXPECTED_DEMAND_FACING_ROWS,
                EXPECTED_UNDIRECTED_PRIMITIVES,
                EXPECTED_DIRECTED_PRIMITIVES,
                EXPECTED_PRIVATE_SEAMS,
                EXPECTED_RAW_SEAM_DERIVATIONS,
                EXPECTED_TRIVIAL_SEAM_DERIVATIONS,
                EXPECTED_DIRECTED_COMPOSITES,
                EXPECTED_UNDIRECTED_COMPOSITES,
                EXPECTED_HOLE_PRODUCING_COMPOSITES,
                EXPECTED_ISOLATED_COLLISION_CLEAN_COMPOSITES,
                EXPECTED_B478_SOURCE_PRODUCERS,
            ),
        )

    def test_eight_relations_uniquely_cover_all_twelve_holes(self) -> None:
        catalog = self.catalog
        self.assertEqual(
            tuple(sorted(row.schedule_ordinal for row in catalog.primitives)),
            EXPECTED_PRIMITIVE_SCHEDULE_ORDINALS,
        )
        undirected = Counter(row.undirected_id for row in catalog.primitives)
        self.assertEqual(len(undirected), 8)
        self.assertEqual(set(undirected.values()), {2})
        producer_counts = Counter(
            identifier for row in catalog.primitives
            for identifier in row.produced_hole_ids
        )
        self.assertEqual(
            set(producer_counts),
            {row.term_sha256 for row in catalog.hole_terms},
        )
        self.assertEqual(set(producer_counts.values()), {1})
        self.assertTrue(all(
            term_sum(row.required_terms) == term_sum(row.produced_terms)
            and catalog.target_witness not in (
                row.required_terms + row.produced_terms
            )
            and row.primitive_cost == 1
            for row in catalog.primitives
        ))

    def test_private_ports_are_distinct_full_witnesses_at_one_column(self) -> None:
        target = self.catalog.target_witness
        seams = self.catalog.private_seam_terms
        self.assertEqual(len(seams), 2)
        self.assertEqual({row.column for row in seams}, {target.column})
        self.assertEqual(len({row.term_sha256 for row in (*seams, target)}), 3)
        self.assertEqual(len({row.entries for row in (*seams, target)}), 3)
        self.assertNotEqual(seams[0], seams[1])

    def test_nontrivial_private_seam_composites_are_reversible(self) -> None:
        catalog = self.catalog
        undirected = Counter(row.undirected_id for row in catalog.composites)
        self.assertEqual(len(catalog.composites), 26)
        self.assertEqual(len(undirected), 13)
        self.assertEqual(set(undirected.values()), {2})
        self.assertEqual(
            sum(bool(row.produced_hole_ids) for row in catalog.composites), 24,
        )
        self.assertEqual(
            sum(row.isolated_collision_clean for row in catalog.composites),
            22,
        )
        by_undirected = {}
        for row in catalog.composites:
            self.assertEqual(term_sum(row.required_terms),
                             term_sum(row.produced_terms))
            self.assertEqual(row.primitive_cost, 2)
            self.assertEqual(row.interface_width, 1)
            by_undirected.setdefault(row.undirected_id, []).append(row)
        for pair in by_undirected.values():
            left, right = pair
            self.assertEqual(left.required_terms, right.produced_terms)
            self.assertEqual(left.produced_terms, right.required_terms)

    def test_b478_atomic_joint_and_two_source_producers_are_public(self) -> None:
        catalog = self.catalog
        joint = catalog.b478_joint
        self.assertEqual(joint.joint_id, EXPECTED_B478_JOINT_ID)
        self.assertEqual(joint.demand_id, B478_DEMAND_ID)
        self.assertEqual(joint.required_terms,
                         (catalog.b478_source_witness,))
        self.assertEqual(term_sum(joint.required_terms),
                         term_sum(joint.produced_terms))
        self.assertEqual(joint.sequential_collision_columns, (61_361,))
        self.assertFalse(joint.sequentially_executable)
        self.assertTrue(joint.atomic_joint_required)
        self.assertEqual(joint.shell_primitive_cost, 2)
        self.assertEqual(joint.expanded_primitive_cost, 3)
        self.assertEqual(
            term_sum(joint.target_relation_required_terms),
            term_sum(joint.target_relation_produced_terms),
        )
        self.assertEqual(
            sum(row.term_sha256 == joint.target_witness_id
                for row in joint.produced_terms), 1,
        )
        self.assertEqual(len(joint.physical_cooutput_terms), 1)
        self.assertEqual(len(joint.internal_cancelled_terms), 3)

        producers = catalog.b478_source_producers
        self.assertEqual(tuple(row.producer_id for row in producers),
                         EXPECTED_SOURCE_PRODUCER_IDS)
        self.assertEqual(
            tuple(sorted(row.operation_id for row in producers)),
            EXPECTED_B478_SOURCE_PRODUCER_OPERATION_IDS,
        )
        self.assertTrue(all(
            catalog.b478_source_witness in row.produced_terms
            and term_sum(row.required_terms) == term_sum(row.produced_terms)
            for row in producers
        ))

    def test_cost_and_atomicity_mutations_fail_locally(self) -> None:
        with self.assertRaisesRegex(Plan29ShellRecordError, "shell primitive"):
            replace(self.catalog.primitives[0], primitive_cost=0)
        with self.assertRaisesRegex(Plan29ShellRecordError, "b478 joint"):
            replace(
                self.catalog.b478_joint,
                sequentially_executable=True,
            )

    def test_default_compile_is_cached(self) -> None:
        self.assertIs(compile_plan29_shell(), self.catalog)


if __name__ == "__main__":
    unittest.main()
