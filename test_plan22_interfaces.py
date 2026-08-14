#!/usr/bin/env python3
"""Complete chart and zero-registry cut checks for Plan 22."""

from collections import Counter
import unittest

from plan22_fixture_data import (
    EXPECTED_A_PLUS_PRODUCER_COUNT, EXPECTED_BYPASS_T_R2_COUNT,
    EXPECTED_CLEAN_R2_SUPPLIER_COUNT,
    EXPECTED_EXACT_FULL_WITNESS_FIXED_COUNT, EXPECTED_JOINT_X_R1_COUNT,
    EXPECTED_ONE_HOLE_X_COUNT, EXPECTED_R1_CONSUMER_COUNT,
    EXPECTED_R2_SUPPLIER_COUNT, EXPECTED_ROLE_TERM_SHA256,
    EXPECTED_T_MINUS_PRODUCER_COUNT, EXPECTED_TWO_HOLE_COLUMN_HISTOGRAM,
    EXPECTED_TWO_HOLE_COUNT, EXPECTED_ZERO_OPERATION_COUNT,
)
from plan22_records import full_witness_class_id
from u3_plan22_interfaces import compile_interface_atlas


class Plan22InterfaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.atlas = compile_interface_atlas()

    def test_alternate_roles_are_literal_full_witnesses(self) -> None:
        roles = {row.name: row for row in self.atlas.role_witnesses}
        self.assertEqual(set(roles), set(EXPECTED_ROLE_TERM_SHA256))
        self.assertEqual(
            {name: row.witness.term_sha256 for name, row in roles.items()},
            EXPECTED_ROLE_TERM_SHA256,
        )
        self.assertEqual(
            {name: row.witness.column for name, row in roles.items()},
            {
                "A_plus": 61_213, "m_plus": 61_933,
                "T_minus": 61_348, "X_plus": 61_258,
                "R1_minus": 61_843, "R2_plus": 62_158,
            },
        )

    def test_complete_two_hole_slice_and_unique_bypass(self) -> None:
        atlas = self.atlas
        self.assertEqual(len(atlas.two_hole_items), EXPECTED_TWO_HOLE_COUNT)
        self.assertEqual(len(atlas.joint_x_r1_items),
                         EXPECTED_JOINT_X_R1_COUNT)
        self.assertEqual(len(atlas.bypass_t_r2_items),
                         EXPECTED_BYPASS_T_R2_COUNT)
        self.assertEqual(
            tuple(sorted(Counter(
                row.pair_columns for row in atlas.two_hole_items
            ).items())),
            EXPECTED_TWO_HOLE_COLUMN_HISTOGRAM,
        )
        bypass = atlas.bypass_t_r2_items[0]
        wanted = {
            full_witness_class_id(atlas.witness_for("T_minus")),
            full_witness_class_id(atlas.witness_for("R2_plus")),
        }
        self.assertEqual(set(bypass.missing_witness_class_ids), wanted)
        self.assertEqual(bypass.pair_columns, (61_348, 62_158))
        self.assertEqual(len(bypass.leaf_resources),
                         len(bypass.normal_form.leaf_orientations))
        self.assertTrue(all(row.resource_ids
                            for row in bypass.leaf_resources))
        self.assertTrue(all(row.goal_pair == (266, 374)
                            for row in bypass.leaf_resources))

    def test_four_one_hole_X_rows_are_available_to_scheduler(self) -> None:
        rows = self.atlas.one_hole_x_items
        self.assertEqual(len(rows), EXPECTED_ONE_HOLE_X_COUNT)
        target = full_witness_class_id(self.atlas.witness_for("X_plus"))
        self.assertTrue(all(row.missing_witness_class_ids == (target,)
                            for row in rows))
        self.assertEqual({row.depth for row in rows}, {2})

    def test_complete_literal_incidence_populations(self) -> None:
        atlas = self.atlas
        self.assertEqual(atlas.zero_operation_count,
                         EXPECTED_ZERO_OPERATION_COUNT)
        self.assertEqual(len(atlas.r1_consumers),
                         EXPECTED_R1_CONSUMER_COUNT)
        self.assertEqual(len(atlas.r2_suppliers),
                         EXPECTED_R2_SUPPLIER_COUNT)
        self.assertEqual(len(atlas.clean_r2_suppliers),
                         EXPECTED_CLEAN_R2_SUPPLIER_COUNT)
        self.assertEqual(sum(
            row.exact_fixed_reachable for row in atlas.clean_r2_suppliers
        ), 8)
        self.assertEqual(len(atlas.a_plus_producers),
                         EXPECTED_A_PLUS_PRODUCER_COUNT)
        self.assertEqual(len(atlas.t_minus_producers),
                         EXPECTED_T_MINUS_PRODUCER_COUNT)
        self.assertEqual(atlas.exact_full_witness_fixed_count,
                         EXPECTED_EXACT_FULL_WITNESS_FIXED_COUNT)

    def test_each_index_is_full_factor_and_keeps_prerequisites(self) -> None:
        atlas = self.atlas
        targets = {
            name: full_witness_class_id(atlas.witness_for(name))
            for name in ("R1_minus", "R2_plus", "A_plus", "T_minus")
        }
        for row in atlas.incidences:
            active = (row.required_terms if row.direction == "consumer"
                      else row.produced_terms)
            self.assertIn(targets[row.target_role], {
                full_witness_class_id(value) for value in active
            })
            required = {
                full_witness_class_id(value) for value in row.required_terms
            }
            partition = {
                full_witness_class_id(value.witness)
                for value in row.source_present
            } | {
                full_witness_class_id(value)
                for value in row.missing_from_source
            }
            self.assertEqual(partition, required)
            self.assertLessEqual(
                set(row.missing_outside_exact_fixed),
                set(row.missing_from_source),
            )
            self.assertTrue(row.inverse_operation_ids)

    def test_source_ready_split_is_not_a_clean_R2_supplier(self) -> None:
        operation_id = (
            "937c02851711781fbb7b14fc7764d5fb1cfaa6c872eef80a8b6681deb9171dcf"
        )
        rows = tuple(row for row in self.atlas.r2_suppliers
                     if row.operation_id == operation_id)
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertTrue(row.source_ready)
        self.assertTrue(row.coemits_r1_minus)
        self.assertTrue(row.coemits_column_61843)
        self.assertNotIn(row, self.atlas.clean_r2_suppliers)

    def test_compact_report_keeps_all_population_digests(self) -> None:
        data = self.atlas.to_data(include_rows=False)
        self.assertEqual(data["two_hole_count"], 27)
        self.assertEqual(data["joint_X_R1_count"], 0)
        self.assertEqual(data["bypass_T_R2_count"], 1)
        self.assertEqual(data["clean_R2_exact_fixed_reachable_count"], 8)
        for key in (
            "role_witness_sha256", "two_hole_sha256",
            "one_hole_X_sha256", "incidence_sha256", "interface_atlas_id",
        ):
            self.assertEqual(len(data[key]), 64)
        self.assertEqual(data["two_hole_items"], [])
        self.assertEqual(data["incidences"], [])


if __name__ == "__main__":
    unittest.main()
