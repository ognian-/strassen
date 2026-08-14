#!/usr/bin/env python3
"""Strict record and mutation checks for the Plan-22 interface layer."""

from dataclasses import replace
import unittest

from plan22_records import (
    Plan22RecordError, full_witness_class_id, full_witness_class_payload,
)
from u3_plan21_grammar import witness_class
from u3_plan22_interfaces import compile_interface_atlas


class Plan22RecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.atlas = compile_interface_atlas()

    def test_role_records_bind_full_factor_classes(self) -> None:
        rows = self.atlas.role_witnesses
        self.assertEqual(len(rows), 6)
        self.assertEqual(len({row.witness_class_id for row in rows}), 6)
        for row in rows:
            self.assertEqual(
                row.witness_class_id, full_witness_class_id(row.witness),
            )
            with self.assertRaisesRegex(
                Plan22RecordError, "role witness",
            ):
                replace(row, edge_sign=-row.edge_sign)

    def test_fast_full_witness_payload_matches_plan21_authority(self) -> None:
        """The registry census optimization must not alter factor classes."""

        endpoints = {
            row.witness.term_sha256: row.witness
            for row in self.atlas.role_witnesses
        }
        for incidence in self.atlas.incidences:
            for endpoint in incidence.required_terms + incidence.produced_terms:
                endpoints.setdefault(endpoint.term_sha256, endpoint)
        for endpoint in endpoints.values():
            self.assertEqual(
                full_witness_class_payload(endpoint),
                witness_class(endpoint).to_data(),
            )

    def test_chart_record_rejects_cardinality_or_resource_loss(self) -> None:
        row = self.atlas.bypass_t_r2_items[0]
        with self.assertRaisesRegex(
            Plan22RecordError, "chart interface item",
        ):
            replace(row, missing_operands=row.missing_operands[:1])
        leaf = row.leaf_resources[0]
        with self.assertRaisesRegex(
            Plan22RecordError, "chart leaf",
        ):
            replace(leaf, resource_ids=())

    def test_incidence_record_rejects_wrong_target_or_emission_flag(self) -> None:
        row = self.atlas.r1_consumers[0]
        with self.assertRaisesRegex(
            Plan22RecordError, "interface incidence",
        ):
            replace(row, target_witness=self.atlas.witness_for("R2_plus"))
        if not row.coemits_column_61843:
            with self.assertRaisesRegex(
                Plan22RecordError, "interface incidence",
            ):
                replace(row, coemits_r1_minus=True)

    def test_atlas_rejects_an_omitted_two_hole_row(self) -> None:
        with self.assertRaisesRegex(
            Plan22RecordError, "interface atlas",
        ):
            replace(self.atlas, two_hole_items=self.atlas.two_hole_items[:-1])


if __name__ == "__main__":
    unittest.main()
