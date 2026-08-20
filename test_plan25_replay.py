#!/usr/bin/env python3
"""Focused semantic tests for the Plan-25 no-service seam atlas."""

from __future__ import annotations

from collections import Counter
from functools import lru_cache
from types import SimpleNamespace
import os
import unittest

from plan17_records import term_sum
from plan22_records import full_witness_class_id
from plan24_records import (
    ChartLeafResource, ChartResourceContext, FormalObligation,
    RelativeOccurrence, RelativePostExpansionState, SuffixOperandRow,
)
from plan25_fixture_data import (
    DIRECT_A_EXPANSION_OPERATION_ID, EXCEPTIONAL_ARM_ID,
    EXCEPTIONAL_ENTRANCE_OPERATION_ID, SIGNED_K4_RIGHT_FACE_OPERATION_ID,
)
from u3_branch import stable_digest
from u3_plan20_ports import LiteralOperation
from u3_plan25_replay import (
    EXPECTED_READY_COUNT_HISTOGRAM,
    EXPECTED_READY_ROOT_SERVICE_PAIR_COUNT,
    SEAM_BEFORE_ATOMIC, SEAM_BEFORE_FIRST_PAIR, SEAM_BETWEEN_PAIR,
    compile_seam_atlas,
)


def _id(label: str) -> str:
    return stable_digest({"plan25-seam-test": label})


@lru_cache(maxsize=1)
def _column_by_masks() -> dict[tuple[int, int, int], int]:
    from u3_compiler import compile_columns

    return {row.factor_support_masks: row.index for row in compile_columns()}


def _middle(outer_left, outer_right, values):
    from exact_linalg import Z
    from tensor_scheme import MatrixFormat, RankOneTerm
    from u3_plan18_cover import witness_from_rank_one

    masks = (
        sum(1 << index for index, value in enumerate(outer_left) if value),
        sum(1 << index for index, value in enumerate(values) if value),
        sum(1 << index for index, value in enumerate(outer_right) if value),
    )
    return witness_from_rank_one(
        _column_by_masks()[masks],
        RankOneTerm(
            MatrixFormat(3, 3, 3).tensor_space(Z),
            (outer_left, tuple(values), outer_right),
        ),
    )


def _occurrence(witness, owners, *, origin, operation_id=None, ordinal=0):
    return RelativeOccurrence.create(
        instance_ordinal=ordinal, witness=witness,
        owners=tuple(sorted(owners)), origin=origin,
        operation_id=operation_id,
        provenance_ids=() if operation_id is None else (operation_id,),
    )


@lru_cache(maxsize=1)
def _fixture():
    outer_left = (1,) + (0,) * 8
    outer_right = (0, 1) + (0,) * 7
    unit = tuple(
        tuple(1 if index == coordinate else 0 for index in range(9))
        for coordinate in range(9)
    )
    add = lambda *rows: tuple(sum(values)
                              for values in zip(*rows, strict=True))
    neg = lambda row: tuple(-value for value in row)
    t = _middle(outer_left, outer_right, add(unit[0], neg(unit[1])))
    m = _middle(outer_left, outer_right, add(unit[2], unit[5]))
    hole = _middle(outer_left, outer_right, add(unit[1], neg(unit[2])))
    a = _middle(outer_left, outer_right, add(unit[0], unit[5]))
    x = _middle(outer_left, outer_right, unit[0])
    r1 = _middle(outer_left, outer_right, unit[5])
    r2 = _middle(outer_left, outer_right, unit[2])

    source_terms = (
        SimpleNamespace(witness=t, owners=("seed:t",), origin="named_source"),
        SimpleNamespace(witness=m, owners=("seed:m",), origin="named_source"),
        SimpleNamespace(witness=r2, owners=("seed:r2",), origin="named_source"),
    )
    formal = FormalObligation.create(
        witness=hole, formal_owner_id=f"formal-hole:{EXCEPTIONAL_ARM_ID}",
        cut_id=EXCEPTIONAL_ARM_ID,
        entrance_operation_id=EXCEPTIONAL_ENTRANCE_OPERATION_ID,
        provenance_ids=(EXCEPTIONAL_ARM_ID,
                        EXCEPTIONAL_ENTRANCE_OPERATION_ID),
    )
    entrance_owners = tuple(sorted((
        "seed:t", "seed:m", formal.formal_owner_id,
    )))
    live = tuple(sorted((
        _occurrence(x, entrance_owners, origin="A_expansion",
                    operation_id=DIRECT_A_EXPANSION_OPERATION_ID),
        _occurrence(r1, entrance_owners, origin="A_expansion",
                    operation_id=DIRECT_A_EXPANSION_OPERATION_ID),
        _occurrence(r2, ("seed:r2",), origin="named_source"),
    ), key=lambda row: (
        row.witness.term_key, full_witness_class_id(row.witness),
        row.instance_ordinal, row.occurrence_id,
    )))
    source_entries = term_sum(tuple(row.witness for row in source_terms))
    conditional_entries = term_sum(tuple(row.witness for row in live))
    prefix = RelativePostExpansionState.create(
        arm_id=EXCEPTIONAL_ARM_ID, source_future_id=_id("future"),
        live_occurrences=live, formal_obligation=formal,
        source_tensor_entries=source_entries,
        conditional_tensor_entries=conditional_entries,
        boundary_entries=(), goal_pairs=((0, 1),),
        remaining_resource_ids=(), used_resource_ids=(),
        path_ids=(EXCEPTIONAL_ENTRANCE_OPERATION_ID,
                  DIRECT_A_EXPANSION_OPERATION_ID),
        step_kinds=("relative", "macro"),
        step_roles=("formal_A_entrance", "direct_A_expansion"),
        peak_weight=3,
    )
    leaf = ChartLeafResource.create(
        presentation_id=_id("presentation"), orientation=1,
        goal_pair=(0, 1), active_columns=(x.column,),
        resource_ids=("resource:chart",),
        source_context_id=_id("context"), effect="consume_once",
    )
    chart_resources = ChartResourceContext.create(
        chart_item_id=_id("chart"), leaves=(leaf,),
        remaining_resource_ids=("resource:chart",), used_resource_ids=(),
        transaction_status="available",
    )
    chart = SuffixOperandRow.create(
        operation_id=_id("chart"), operand_kind="X_chart",
        required_terms=(x,), produced_terms=(x,),
        distinguished_required_class_id=full_witness_class_id(x),
        orientation=1, chart_resources=chart_resources,
        provenance_ids=(_id("chart"),),
    )
    native = SuffixOperandRow.create(
        operation_id=_id("native"), operand_kind="R1_consumer",
        required_terms=tuple(sorted((r1, r2), key=lambda row: row.term_key)),
        produced_terms=(m,),
        distinguished_required_class_id=full_witness_class_id(r1),
        orientation=1, chart_resources=None,
        provenance_ids=(_id("native"),),
    )
    passthrough = SuffixOperandRow.create(
        operation_id=_id("passthrough"), operand_kind="R1_consumer",
        required_terms=(r1,), produced_terms=(r1,),
        distinguished_required_class_id=full_witness_class_id(r1),
        orientation=1, chart_resources=None,
        provenance_ids=(_id("passthrough"),),
    )
    pair_native = _id("pair-native")
    pair_pass = _id("pair-pass")
    variants = {
        pair_native: (SimpleNamespace(variant_id=_id("variant-native")),),
        pair_pass: (
            SimpleNamespace(variant_id=_id("variant-pass-0")),
            SimpleNamespace(variant_id=_id("variant-pass-1")),
        ),
    }
    roots = []
    for consumer, pair_id in ((native, pair_native),
                              (passthrough, pair_pass)):
        for mode in ("R_then_X", "X_then_R", "atomic"):
            roots.append(SimpleNamespace(
                root_id=_id(f"root:{consumer.operation_id}:{mode}"),
                consumer_operation_id=consumer.operation_id,
                chart_operation_id=chart.operation_id,
                pair_id=pair_id, mode=mode,
            ))
    source_view = SimpleNamespace(
        terms=source_terms, boundary_entries=(), goal_pairs=((0, 1),),
        source_future_id=_id("future"),
    )
    expansion = LiteralOperation(
        DIRECT_A_EXPANSION_OPERATION_ID,
        "tier1_producer_transport_composite", _id("expansion-family"),
        (a,), tuple(sorted((x, r1), key=lambda row: row.term_key)),
        "synthetic Plan-25 attempt fixture",
    )
    repair_id = _id("repair")
    repair = LiteralOperation(
        repair_id, "tier1_producer_transport_composite",
        _id("repair-family"), (x,), (x,),
        "synthetic Plan-25 attempt fixture",
    )
    collapsed = LiteralOperation(
        SIGNED_K4_RIGHT_FACE_OPERATION_ID,
        "tier1_producer_transport_composite", _id("collapsed-family"),
        tuple(sorted((t, hole, r2), key=lambda row: (
            row.term_key, full_witness_class_id(row), row.term_sha256,
        ))), (x,), "synthetic signed-K4 fixture",
    )
    foundation = SimpleNamespace(
        source_state=SimpleNamespace(view=source_view),
        operation_by_id={
            DIRECT_A_EXPANSION_OPERATION_ID: expansion,
            repair_id: repair,
        },
        direct_a_expansion_operation_id=DIRECT_A_EXPANSION_OPERATION_ID,
        repair_operation_id=repair_id,
    )
    cut = SimpleNamespace(
        cut_id=EXCEPTIONAL_ARM_ID,
        operation_id=EXCEPTIONAL_ENTRANCE_OPERATION_ID,
        source_present=(SimpleNamespace(witness=t), SimpleNamespace(witness=m)),
        produced_terms=(a,), a_plus_witness=a,
    )
    interface = SimpleNamespace(
        prefixes=(prefix,), foundation=foundation,
        consumer_operands=(native, passthrough), chart_operands=(chart,),
    )
    composition = SimpleNamespace(pair_slots=tuple(
        SimpleNamespace(pair_id=pair_id, variants=rows)
        for pair_id, rows in variants.items()
    ))
    alias = SimpleNamespace(
        source_interface=interface, source_composition=composition,
        exceptional_prefix_id=prefix.state_id, exceptional_cut=cut,
        roots=tuple(roots),
        operation_by_id={SIGNED_K4_RIGHT_FACE_OPERATION_ID: collapsed},
    )
    services = (
        SimpleNamespace(
            service_id=_id("service:source-m"),
            operation=SimpleNamespace(required_terms=(m,), produced_terms=(m,)),
        ),
        SimpleNamespace(
            service_id=_id("service:post-expansion-r1"),
            operation=SimpleNamespace(required_terms=(r1,), produced_terms=(r1,)),
        ),
        SimpleNamespace(
            service_id=_id("service:double-r1"),
            operation=SimpleNamespace(
                required_terms=(r1, r1), produced_terms=(r1, r1),
            ),
        ),
    )
    return compile_seam_atlas(alias, services)


class Plan25ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.atlas = _fixture()

    def test_partition_uses_reached_full_multisets(self) -> None:
        self.assertEqual(len(self.atlas.roots), 6)
        self.assertEqual(len(self.atlas.service_ids), 3)
        double = _id("service:double-r1")
        for partition in self.atlas.partitions:
            self.assertEqual(
                partition.included_count + partition.excluded_count, 3,
            )
            self.assertIn(double, partition.excluded_service_ids)
            self.assertNotIn(double, partition.included_service_ids)

    def test_prefix_preserves_formal_cut_and_literal_entrance(self) -> None:
        root = self.atlas.roots[0]
        self.assertEqual(root.source_snapshot.arm_id, EXCEPTIONAL_ARM_ID)
        self.assertEqual(
            root.source_snapshot.formal_obligation.formal_owner_id,
            f"formal-hole:{EXCEPTIONAL_ARM_ID}",
        )
        self.assertEqual(
            root.entrance_snapshot.path_ids,
            (EXCEPTIONAL_ENTRANCE_OPERATION_ID,),
        )
        self.assertEqual(
            root.post_expansion_prefix.state_id,
            self.atlas.exceptional_prefix.state_id,
        )

    def test_atomic_has_one_common_pre_envelope_state_and_raw_variants(self) -> None:
        atomic_roots = tuple(row for row in self.atlas.roots
                             if row.root.mode == "atomic")
        self.assertEqual(len(atomic_roots), 2)
        for root in atomic_roots:
            atomic = root.state_at(SEAM_BEFORE_ATOMIC)
            self.assertIsNotNone(atomic)
            assert atomic is not None
            self.assertTrue(atomic.atomic_variants)
            self.assertEqual(
                atomic.key.atomic_variant_ids,
                tuple(sorted(row.variant_id
                             for row in atomic.atomic_variants)),
            )
            self.assertEqual(
                sum(row.key.seam == SEAM_BEFORE_ATOMIC
                    for row in root.states), 1,
            )

    def test_chart_resource_is_unconsumed_until_chart_transition(self) -> None:
        r_first = next(
            row for row in self.atlas.roots
            if row.root.mode == "R_then_X"
            and row.state_at(SEAM_BETWEEN_PAIR) is not None
        )
        before = r_first.state_at(SEAM_BEFORE_FIRST_PAIR)
        between = r_first.state_at(SEAM_BETWEEN_PAIR)
        assert before is not None and between is not None
        resources = tuple(r_first.chart.chart_resources.resource_ids)
        self.assertEqual(before.available_resource_ids, resources)
        self.assertEqual(before.used_resource_ids, ())
        self.assertEqual(between.available_resource_ids, resources)
        self.assertEqual(between.used_resource_ids, ())

        x_first = next(
            row for row in self.atlas.roots
            if row.root.mode == "X_then_R"
            and row.state_at(SEAM_BETWEEN_PAIR) is not None
        )
        after_chart = x_first.state_at(SEAM_BETWEEN_PAIR)
        assert after_chart is not None
        self.assertEqual(after_chart.available_resource_ids, ())
        self.assertEqual(after_chart.used_resource_ids, resources)

    def test_ready_matches_recompute_literal_and_class_multiplicity(self) -> None:
        for root, partition in zip(
            self.atlas.roots, self.atlas.partitions, strict=True,
        ):
            state_by_key = {row.key: row for row in root.states}
            for ready in partition.included:
                literal_required = Counter(
                    row.term_sha256 for row in ready.required_terms
                )
                class_required = Counter(
                    full_witness_class_id(row) for row in ready.required_terms
                )
                for match in ready.matches:
                    seam = state_by_key[match.seam]
                    literal = dict(seam.available_literal_counter)
                    classes = dict(seam.available_class_counter)
                    self.assertEqual(match.literal_ready, all(
                        literal.get(key, 0) >= count
                        for key, count in literal_required.items()
                    ))
                    self.assertEqual(match.class_ready, all(
                        classes.get(key, 0) >= count
                        for key, count in class_required.items()
                    ))


@unittest.skipUnless(
    os.environ.get("PLAN25_RUN_LIVE_APOLY") == "1",
    "set PLAN25_RUN_LIVE_APOLY=1 for the shared-cache live census",
)
class Plan25ReplayLiveTests(unittest.TestCase):
    def test_exact_live_readiness_census(self) -> None:
        atlas = compile_seam_atlas()
        self.assertEqual(len(atlas.roots), 36)
        self.assertEqual(len(atlas.service_ids), 37_030)
        self.assertEqual(
            atlas.included_pair_count,
            EXPECTED_READY_ROOT_SERVICE_PAIR_COUNT,
        )
        self.assertEqual(
            atlas.included_count_histogram,
            EXPECTED_READY_COUNT_HISTOGRAM,
        )


if __name__ == "__main__":
    unittest.main()
