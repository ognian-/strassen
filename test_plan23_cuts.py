#!/usr/bin/env python3
"""Focused structural tests for the Plan-23 seven-arm compiler.

These tests deliberately do not invoke the inherited Plan-21 constructor
chart.  They exercise the new cut/nerve algorithms on literal U3 witnesses;
the expensive live handoff remains an acceptance command, not a unit-test
fixture.
"""

from __future__ import annotations

from functools import lru_cache
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from exact_linalg import Z
from plan17_records import term_sum
from plan22_fixture_data import EXPECTED_ROLE_TERM_SHA256
from plan22_records import SourceOwnerBinding, full_witness_class_id
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_branch import stable_digest
from u3_anchor import fixed_anchor
from u3_compiler import compile_columns
from u3_plan18_cover import negate_witness, witness_from_rank_one
from u3_plan21_grammar import _make_named_witness
from u3_plan23_cuts import (
    _ancestry, _decorated_cut_orbits, _geometry, _quotient_classes,
    _normalize_pair, _raw_a_entrances,
    _potential_cocycle_summary,
    _source_orientation,
    _source_bindings,
    _source_future_id, _source_root_seeds, _source_v_cells, _source_view,
    _star_relations,
)
from plan23_records import AEntranceCut


def _identifier(label: str) -> str:
    return stable_digest({"schema": "plan23_focused_test_id_v1", "label": label})


@lru_cache(maxsize=1)
def synthetic_family() -> SimpleNamespace:
    """Return seven provenance-distinct arms of one literal exact equality."""

    first = (0, 0, 0, 1, 1, 0, 0, 0, 0)
    third = (1, 0, 0, 0, 0, 1, 0, 0, 0)
    A = _make_named_witness(
        61_213, (first, (1, 0, 1, 0, 0, 0, 0, 0, 0), third),
        EXPECTED_ROLE_TERM_SHA256["A_plus"],
    )
    m = _make_named_witness(
        61_933, (first, (0, 0, 1, 0, 0, 1, 0, 0, 0), third),
        EXPECTED_ROLE_TERM_SHA256["m_plus"],
    )
    T = _make_named_witness(
        61_348, (first, (1, 0, 0, 0, 0, -1, 0, 0, 0), third),
        EXPECTED_ROLE_TERM_SHA256["T_minus"],
    )
    required = tuple(sorted((m, T), key=lambda row: (
        row.term_key, full_witness_class_id(row), row.term_sha256,
    )))
    assert term_sum(required) == term_sum((A,))
    operation_ids = tuple(_identifier(f"operation-{index}")
                          for index in range(7))
    operations = tuple(
        SimpleNamespace(
            operation_id=operation_id, tier="Z1",
            required_terms=required, produced_terms=(A,),
            provenance_ids=(_identifier(f"provenance-{index}"),),
        )
        for index, operation_id in enumerate(operation_ids)
    )
    source_binding = SourceOwnerBinding(
        m, ("seed:0:61933",), "synthetic_named_source",
    )
    source_classes = frozenset((full_witness_class_id(m),))
    r1_ids = tuple(_identifier(f"R1-{index}") for index in range(4))
    chart_ids = tuple(_identifier(f"chart-{index}") for index in range(4))
    cuts = []
    for index, operation in enumerate(operations):
        provenance = operation.provenance_ids
        cuts.append(AEntranceCut.create(
            operation_id=operation.operation_id, tier="Z1",
            a_plus_witness=A, required_terms=required, produced_terms=(A,),
            source_present=(source_binding,), missing_witness=T,
            geometry=_geometry(T, ()),
            ancestry=_ancestry(
                T, operations, source_classes, frozenset(), provenance,
            ),
            provenance_ids=provenance,
            inverse_operation_ids=(_identifier(f"inverse-{index}"),),
            exact_fixed_reachable=False,
            termkey_fixed_but_full_witness_missing=False,
            continuation_pairs=tuple(sorted(
                (r1, chart) for r1 in r1_ids for chart in chart_ids
            )),
            registry_object=operation,
        ))
    cuts = tuple(sorted(cuts, key=lambda row: row.operation_id))
    relations = _star_relations(cuts, operations, (source_binding,))
    context_orbits = tuple((row.cut_id,) for row in cuts)
    quotients = _quotient_classes(cuts, context_orbits)
    return SimpleNamespace(
        A=A, m=m, T=T, cuts=cuts, operations=operations,
        relations=relations, quotients=quotients,
        r1_ids=tuple(sorted(r1_ids)), chart_ids=tuple(sorted(chart_ids)),
        source_binding=source_binding, context_orbits=context_orbits,
    )


def synthetic_source_rows(family: SimpleNamespace) -> tuple[object, ...]:
    """Build 25 distinct literal source occurrences without replaying Plan 20."""

    by_masks = {row.factor_support_masks: index
                for index, row in enumerate(compile_columns())}
    rows = [SimpleNamespace(
        witness=family.m, owners=("seed:0:61933",), origin="synthetic",
    )]
    space = MatrixFormat(3, 3, 3).tensor_space(Z)
    for ordinal in range(24):
        positions = (ordinal // 9, (ordinal // 3) % 3, ordinal % 3)
        factors = tuple(
            tuple(1 if position == selected else 0 for position in range(9))
            for selected in positions
        )
        masks = tuple(1 << selected for selected in positions)
        witness = witness_from_rank_one(
            by_masks[masks], RankOneTerm(space, factors),
        )
        rows.append(SimpleNamespace(
            witness=witness, owners=(f"fringe:{witness.column}",),
            origin="synthetic",
        ))
    return tuple(rows)


class Plan23CutStructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.family = synthetic_family()

    def test_seven_arms_have_complete_continuation_product(self) -> None:
        self.assertEqual(len(self.family.cuts), 7)
        self.assertEqual(
            len({identifier for cut in self.family.cuts
                 for identifier in cut.continuation_ids}),
            112,
        )
        self.assertTrue(all(len(cut.continuation_ids) == 16
                            for cut in self.family.cuts))

    def test_seven_potentials_have_all_35_triangle_cocycles(self) -> None:
        summary = _potential_cocycle_summary(self.family.cuts)
        self.assertEqual(summary["potential_counter_count"], 7)
        self.assertEqual(summary["potential_difference_count"], 21)
        self.assertEqual(summary["triangle_cocycle_count"], 35)
        self.assertEqual(len(summary["potential_counter_rows"]), 7)
        self.assertEqual(len(summary["triangle_cocycle_rows"]), 35)
        self.assertTrue(all(
            row["counter_identity"]
            and row["composed_counter_sha256"]
            == row["direct_counter_sha256"]
            for row in summary["triangle_cocycle_rows"]
        ))

    def test_potential_cocycle_is_input_order_invariant(self) -> None:
        self.assertEqual(
            _potential_cocycle_summary(self.family.cuts),
            _potential_cocycle_summary(tuple(reversed(self.family.cuts))),
        )

    def test_potential_replay_rejects_dropped_cooutput_and_mutation(
        self,
    ) -> None:
        extra = synthetic_source_rows(self.family)[1].witness
        leader = self.family.cuts[0]
        cases = (
            SimpleNamespace(
                cut_id=leader.cut_id,
                a_plus_witness=leader.a_plus_witness,
                required_terms=tuple(sorted(
                    leader.required_terms + (extra,),
                    key=lambda row: (
                        row.term_key, full_witness_class_id(row),
                        row.term_sha256,
                    ),
                )),
                # This deliberately drops the pass-through E term.
                visible_cooutput_terms=(),
            ),
            SimpleNamespace(
                cut_id=leader.cut_id,
                a_plus_witness=leader.a_plus_witness,
                required_terms=tuple(sorted(
                    (leader.required_terms[0],
                     negate_witness(leader.required_terms[1])),
                    key=lambda row: (
                        row.term_key, full_witness_class_id(row),
                        row.term_sha256,
                    ),
                )),
                visible_cooutput_terms=(),
            ),
        )
        tail = tuple(self.family.cuts[1:])
        for forged in cases:
            with self.subTest(forged=forged.required_terms):
                with self.assertRaisesRegex(
                    ValueError, "potential does not replay",
                ):
                    _potential_cocycle_summary((forged,) + tail)

    def test_abstract_fixed_reachability_does_not_fill_a_literal_hole(
        self,
    ) -> None:
        row = self.family.cuts[0]
        abstract_fixed = AEntranceCut.create(
            operation_id=row.operation_id, tier=row.tier,
            a_plus_witness=row.a_plus_witness,
            required_terms=row.required_terms,
            produced_terms=row.produced_terms,
            source_present=row.source_present,
            missing_witness=row.missing_witness,
            geometry=row.geometry, ancestry=row.ancestry,
            provenance_ids=row.provenance_ids,
            inverse_operation_ids=row.inverse_operation_ids,
            exact_fixed_reachable=True,
            termkey_fixed_but_full_witness_missing=(
                row.termkey_fixed_but_full_witness_missing
            ),
            continuation_pairs=row.continuation_pairs,
            registry_object=row.registry_object,
        )
        self.assertTrue(abstract_fixed.exact_fixed_reachable)
        self.assertNotEqual(abstract_fixed.cut_id, row.cut_id)
        self.assertEqual(
            abstract_fixed.missing_witness, row.missing_witness,
        )

    def test_registry_A_endpoint_survives_interface_factor_gauge(self) -> None:
        actual = self.family.A
        gauged = witness_from_rank_one(
            actual.column,
            RankOneTerm(
                MatrixFormat(3, 3, 3).tensor_space(Z),
                (
                    tuple(-value for value in actual.factors[0]),
                    tuple(-value for value in actual.factors[1]),
                    actual.factors[2],
                ),
            ),
        )
        self.assertNotEqual(gauged, actual)
        self.assertEqual(
            full_witness_class_id(gauged), full_witness_class_id(actual),
        )
        extra = synthetic_source_rows(self.family)[1].witness
        rows = tuple(SimpleNamespace(
            operation_id=operation.operation_id,
            # The live registry has one singleton arm and six A-plus-visible-
            # cooutput arms.  Selection must inspect the unique A-class
            # endpoint rather than require the whole output side to be (A,).
            produced_terms=(
                operation.produced_terms if index == 0 else tuple(sorted(
                    operation.produced_terms + (extra,),
                    key=lambda row: (
                        row.term_key, full_witness_class_id(row),
                        row.term_sha256,
                    ),
                ))
            ),
            missing_from_source=(self.family.T,),
            # Exercise the crucial distinction: abstract closure may already
            # know the literal hole while the named source does not own it.
            missing_outside_exact_fixed=(),
        ) for index, operation in enumerate(self.family.operations))
        interface = SimpleNamespace(
            a_plus_producers=rows,
            witness_for=lambda name: gauged if name == "A_plus" else None,
        )
        selected_endpoint, selected = _raw_a_entrances(interface)
        self.assertEqual(selected_endpoint, actual)
        self.assertEqual(len(selected), 7)
        self.assertEqual(
            sorted(len(row.produced_terms) for row in selected),
            [1, 2, 2, 2, 2, 2, 2],
        )

    def test_multioutput_arm_keeps_cooutput_and_cross_composes(self) -> None:
        base = self.family.cuts[0]
        extra_row = synthetic_source_rows(self.family)[1]
        extra = extra_row.witness
        required = tuple(sorted(
            base.required_terms + (extra,),
            key=lambda row: (
                row.term_key, full_witness_class_id(row), row.term_sha256,
            ),
        ))
        produced = tuple(sorted(
            base.produced_terms + (extra,),
            key=lambda row: (
                row.term_key, full_witness_class_id(row), row.term_sha256,
            ),
        ))
        operation = SimpleNamespace(
            operation_id=_identifier("multioutput-operation"), tier="Z1",
            required_terms=required, produced_terms=produced,
            provenance_ids=(_identifier("multioutput-provenance"),),
        )
        extra_binding = SourceOwnerBinding(
            extra, tuple(extra_row.owners), "synthetic",
        )
        source_present = tuple(sorted(
            (self.family.source_binding, extra_binding),
            key=lambda row: (
                row.witness.term_key,
                full_witness_class_id(row.witness),
            ),
        ))
        multi = AEntranceCut.create(
            operation_id=operation.operation_id, tier="Z1",
            a_plus_witness=self.family.A,
            required_terms=required, produced_terms=produced,
            source_present=source_present, missing_witness=self.family.T,
            geometry=_geometry(self.family.T, ()),
            ancestry=_ancestry(
                self.family.T, (operation,),
                frozenset(full_witness_class_id(row.witness)
                          for row in source_present),
                frozenset(), operation.provenance_ids,
            ),
            provenance_ids=operation.provenance_ids,
            inverse_operation_ids=(_identifier("multioutput-inverse"),),
            exact_fixed_reachable=False,
            termkey_fixed_but_full_witness_missing=False,
            continuation_pairs=base.continuation_pairs,
            registry_object=operation,
        )
        self.assertEqual(multi.visible_cooutput_terms, (extra,))
        self.assertEqual(
            multi.to_data()["visible_cooutput_terms"], [extra.to_data()],
        )

        # Replace one singleton arm by its exact pass-through presentation.
        cuts = (multi,) + tuple(self.family.cuts[1:])
        operations = (operation,) + tuple(self.family.operations[1:])
        relations = _star_relations(
            cuts, operations,
            (self.family.source_binding, extra_binding),
        )
        incident = tuple(
            row for row in relations if multi.cut_id in row.cut_ids
        )
        self.assertEqual(len(incident), 6)
        self.assertTrue(all(
            row.algebraic_classification == "identity"
            and not row.left_terms and not row.right_terms
            for row in incident
        ))

        # If the visible cooutput is dropped from the crossed side, the
        # coefficientwise equality genuinely fails.  This catches any future
        # regression to comparing required sides alone.
        singleton = self.family.cuts[1]
        wrong_left, wrong_right = _normalize_pair(
            multi.required_terms + singleton.produced_terms,
            singleton.required_terms + (multi.a_plus_witness,),
        )
        self.assertNotEqual(term_sum(wrong_left), term_sum(wrong_right))

    def test_multiset_normalization_cancels_only_matching_multiplicity(
        self,
    ) -> None:
        left, right = _normalize_pair(
            (self.family.m, self.family.m), (self.family.m,),
        )
        self.assertEqual(left, (self.family.m,))
        self.assertEqual(right, ())

    def test_one_source_occurrence_cannot_fill_two_required_copies(self) -> None:
        orientation = _source_orientation(
            "left_to_right", (self.family.m, self.family.m), (),
            {full_witness_class_id(self.family.m): self.family.source_binding},
        )
        self.assertEqual(orientation.disposition, "missing_exact_sources")
        self.assertEqual(orientation.source_present,
                         (self.family.source_binding,))
        self.assertEqual(orientation.missing_terms, (self.family.m,))

    def test_orientation_replays_opposite_cancellation_and_anchor_guard(
        self,
    ) -> None:
        rows = synthetic_source_rows(self.family)
        anchor_columns = set(fixed_anchor().indices)
        ordinary = next(
            row for row in rows if row.witness.column not in anchor_columns
            and row.witness != self.family.m
        )
        binding = SourceOwnerBinding(
            ordinary.witness, tuple(ordinary.owners), "synthetic",
        )
        source = {full_witness_class_id(ordinary.witness): binding}
        canceled = _source_orientation(
            "left_to_right", (), (negate_witness(ordinary.witness),), source,
        )
        repeated = _source_orientation(
            "left_to_right", (), (ordinary.witness,), source,
        )
        self.assertEqual(canceled.disposition, "source_ready")
        self.assertEqual(canceled.collision_columns, ())
        self.assertEqual(repeated.disposition, "produced_support_collision")

        anchor_column = min(anchor_columns)
        anchor_record = compile_columns()[anchor_column]
        anchor_factors = tuple(tuple(
            1 if mask & (1 << index) else 0 for index in range(9)
        ) for mask in anchor_record.factor_support_masks)
        anchor = SimpleNamespace(
            witness=witness_from_rank_one(
                anchor_column,
                RankOneTerm(
                    MatrixFormat(3, 3, 3).tensor_space(Z), anchor_factors,
                ),
            ),
            owners=(f"anchor:{anchor_column}",),
        )
        anchor_binding = SourceOwnerBinding(
            anchor.witness, tuple(anchor.owners), "synthetic",
        )
        guarded = _source_orientation(
            "left_to_right", (anchor.witness,), (anchor.witness,),
            {full_witness_class_id(anchor.witness): anchor_binding},
        )
        self.assertEqual(guarded.disposition,
                         "produced_support_collision")
        self.assertIn(anchor.witness.column, guarded.collision_columns)

    def test_complete_pair_nerve_replays_every_cell(self) -> None:
        self.assertEqual(len(self.family.relations), 21)
        self.assertEqual(
            {tuple(row.cut_ids) for row in self.family.relations},
            {tuple(sorted((left.cut_id, right.cut_id)))
             for index, left in enumerate(self.family.cuts)
             for right in self.family.cuts[index + 1:]},
        )
        for relation in self.family.relations:
            left = dict(term_sum(relation.left_terms))
            right = dict(term_sum(relation.right_terms))
            self.assertEqual(
                tuple(left.get(cell, 0) for cell in range(729)),
                tuple(right.get(cell, 0) for cell in range(729)),
            )

    def test_pair_compilation_is_input_order_invariant(self) -> None:
        reverse = _star_relations(
            tuple(reversed(self.family.cuts)),
            tuple(reversed(self.family.operations)),
            (self.family.source_binding,),
        )
        self.assertEqual(
            tuple(row.relation_id for row in reverse),
            tuple(row.relation_id for row in self.family.relations),
        )

    def test_quotient_levels_are_never_conflated(self) -> None:
        kinds = {row.quotient_kind for row in self.family.quotients}
        self.assertEqual(kinds, {
            "full_witness", "signed_tensor", "support_column",
            "supporting_corner_family", "oriented_side_equality",
            "provenance_family", "decorated_context_orbit",
        })
        by_kind = {
            kind: tuple(row.member_cut_ids for row in self.family.quotients
                        if row.quotient_kind == kind)
            for kind in kinds
        }
        self.assertEqual(len(by_kind["full_witness"]), 1)
        self.assertEqual(len(by_kind["provenance_family"]), 7)
        self.assertEqual(len(by_kind["decorated_context_orbit"]), 7)

    def test_decorated_symmetry_cannot_transport_arms_by_sides_alone(self) -> None:
        target = self.family.T
        other = negate_witness(target)
        self.assertNotEqual(
            full_witness_class_id(target), full_witness_class_id(other),
        )
        cuts = (
            SimpleNamespace(
                cut_id=_identifier("decorated-cut-left"),
                required_terms=(target,), produced_terms=(self.family.A,),
                provenance_ids=(_identifier("decorated-provenance-left"),),
            ),
            SimpleNamespace(
                cut_id=_identifier("decorated-cut-right"),
                required_terms=(other,), produced_terms=(self.family.A,),
                provenance_ids=(_identifier("decorated-provenance-right"),),
            ),
        )
        source = SimpleNamespace(
            terms=(SimpleNamespace(
                witness=self.family.m,
                owners=(f"anchor:{self.family.m.column}",),
                origin="synthetic",
            ),),
            root_seed_columns=(), boundary_entries=(), goal_pairs=(),
        )
        repair = SimpleNamespace(
            required_terms=(self.family.m,),
            produced_terms=(self.family.m,),
        )
        identity = SimpleNamespace(
            identifier=_identifier("decorated-identity"),
            column_image=lambda column: column,
            cell_permutation=lambda: {},
        )
        side_swap = SimpleNamespace(
            identifier=_identifier("decorated-side-swap"),
            column_image=lambda column: column,
            cell_permutation=lambda: {},
        )

        def transport(witness, element):
            if element is side_swap:
                if witness == target:
                    return other
                if witness == other:
                    return target
            return witness

        with (
            patch(
                "u3_plan17_orbits.derive_root_stabilizer",
                return_value=(identity, side_swap),
            ),
            patch(
                "u3_plan17_orbits.symmetry_id",
                side_effect=lambda element: element.identifier,
            ),
            patch("u3_plan23_cuts._transport_witness", side_effect=transport),
        ):
            stabilizer, orbits = _decorated_cut_orbits(
                cuts, source, repair,
            )
        self.assertEqual(stabilizer, (identity.identifier,))
        self.assertEqual(
            orbits, tuple(sorted((row.cut_id,) for row in cuts)),
        )

    def test_exact_context_state_adapter_reaches_coordinate_state(self) -> None:
        rows = synthetic_source_rows(self.family)
        coordinate = SimpleNamespace(
            future_id=_identifier("source-future"), terms=rows,
            defect=SimpleNamespace(v_cells=(3, 7, 11)),
            root_seed_columns=(61_933, 68_217, 73_347),
            boundary_entries=((3, 1),), goal_pairs=((3, 7),),
        )
        state_view = SimpleNamespace(coordinate_state=coordinate)
        exact_context = SimpleNamespace(view=state_view)
        self.assertIs(_source_view(exact_context), coordinate)
        self.assertEqual(_source_future_id(exact_context), coordinate.future_id)
        self.assertEqual(_source_v_cells(exact_context), (3, 7, 11))
        self.assertEqual(
            _source_root_seeds(exact_context), coordinate.root_seed_columns,
        )
        self.assertEqual(len(_source_bindings(exact_context)), 25)


if __name__ == "__main__":
    unittest.main()
