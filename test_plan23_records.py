#!/usr/bin/env python3
"""Focused hostile checks for strict Plan-23 scientific records."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace
import unittest

from plan22_records import SourceOwnerBinding, full_witness_class_id
from plan23_records import Plan23CutAtlas, Plan23RecordError
from test_plan23_cuts import (
    _identifier, synthetic_family, synthetic_source_rows,
)


class Plan23RecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.family = synthetic_family()
        tagged = synthetic_source_rows(cls.family)
        cls.source_bindings = tuple(sorted((
            SourceOwnerBinding(row.witness, row.owners, row.origin)
            for row in tagged
        ), key=lambda row: (
            row.witness.term_key, full_witness_class_id(row.witness),
        )))
        cls.source_terms = tuple(row.witness for row in cls.source_bindings)

    def test_atlas_enforces_seven_by_twenty_one_structure(self) -> None:
        atlas = Plan23CutAtlas.create(
            source_future_id=_identifier("source-future"),
            interface_atlas_id=_identifier("interface-atlas"),
            zero_operation_count=30_980, exact_fixed_count=726,
            a_plus_witness=self.family.A,
            source_terms=self.source_terms,
            source_owner_bindings=self.source_bindings,
            r1_consumer_operation_ids=self.family.r1_ids,
            one_hole_x_item_ids=self.family.chart_ids,
            cuts=self.family.cuts, relations=self.family.relations,
            quotients=self.family.quotients,
            decorated_stabilizer_element_ids=(_identifier("identity"),),
            decorated_context_orbits=tuple(sorted(
                self.family.context_orbits
            )),
            interface_atlas=SimpleNamespace(),
            source_state=SimpleNamespace(),
        )
        self.assertEqual(atlas.to_data(include_rows=False)["cut_count"], 7)
        self.assertEqual(
            atlas.to_data(include_rows=False)["pairwise_relation_count"], 21,
        )
        with self.assertRaisesRegex(Plan23RecordError, "incomplete"):
            replace(atlas, cuts=atlas.cuts[:-1])
        with self.assertRaisesRegex(Plan23RecordError, "incomplete"):
            replace(atlas, relations=atlas.relations[:-1])

    def test_geometry_digest_and_overlap_are_replayed(self) -> None:
        geometry = self.family.cuts[0].geometry
        with self.assertRaisesRegex(Plan23RecordError, "geometry"):
            replace(geometry, overlap_words=("111",), geometry_id="0" * 64)
        with self.assertRaisesRegex(Plan23RecordError, "geometry"):
            replace(geometry, old_v_hits=(0,), geometry_id="0" * 64)

    def test_pair_relation_rejects_false_literal_side(self) -> None:
        relation = self.family.relations[0]
        with self.assertRaisesRegex(Plan23RecordError, "replay"):
            replace(
                relation, left_terms=(self.family.m,),
                relation_id="0" * 64,
            )

    def test_continuation_identity_is_bound_to_cut(self) -> None:
        left, right = self.family.cuts[:2]
        self.assertNotEqual(left.continuation_ids, right.continuation_ids)
        self.assertEqual(len(set(left.continuation_ids)), 16)


if __name__ == "__main__":
    unittest.main()
