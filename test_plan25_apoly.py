#!/usr/bin/env python3
"""Focused semantic tests for the independent Plan-25 checker."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
from functools import lru_cache
from types import SimpleNamespace
import json
import os
import unittest
from unittest.mock import patch

import plan24_apoly_check as plan24
import plan25_apoly_check as checker
from plan22_records import full_witness_class_id
from plan24_fixture_data import PROTECTED_ANCHOR_COLUMNS, PROTECTED_M_OWNER
from u3_branch import stable_digest


def _id(label: str) -> str:
    return stable_digest({"plan25-semantic-test": label})


def _witness(column: int, factors):
    from exact_linalg import Z
    from tensor_scheme import MatrixFormat, RankOneTerm
    from u3_plan18_cover import witness_from_rank_one

    return witness_from_rank_one(
        column,
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), factors),
    )


@lru_cache(maxsize=1)
def _column_by_masks() -> dict[tuple[int, int, int], int]:
    from u3_compiler import compile_columns

    return {row.factor_support_masks: row.index for row in compile_columns()}


def _middle(outer_left, outer_right, values):
    masks = (
        sum(1 << index for index, value in enumerate(outer_left) if value),
        sum(1 << index for index, value in enumerate(values) if value),
        sum(1 << index for index, value in enumerate(outer_right) if value),
    )
    return _witness(
        _column_by_masks()[masks], (outer_left, tuple(values), outer_right),
    )


def _op(operation_id: str, required, produced, *, provenance=()):
    key = lambda row: (
        row.term_key, plan24.full_witness_class_id(row), row.term_sha256,
    )
    return SimpleNamespace(
        operation_id=operation_id,
        required_terms=tuple(sorted(required, key=key)),
        produced_terms=tuple(sorted(produced, key=key)),
        boundary_entries=(), identity=False,
        provenance_ids=tuple(sorted({operation_id, *provenance})),
    )


@lru_cache(maxsize=1)
def _synthetic_domain():
    from u3_compiler import compile_columns

    protected_record = compile_columns()[checker.PROTECTED_M_COLUMN]
    left_mask, right_mask = (
        protected_record.factor_support_masks[0],
        protected_record.factor_support_masks[2],
    )
    outer_left = tuple(1 if left_mask & (1 << i) else 0 for i in range(9))
    outer_right = tuple(1 if right_mask & (1 << i) else 0 for i in range(9))
    unit = tuple(tuple(1 if i == j else 0 for i in range(9))
                 for j in range(9))
    add = lambda *rows: tuple(sum(values) for values in zip(*rows, strict=True))
    neg = lambda row: tuple(-value for value in row)

    m = _middle(outer_left, outer_right, add(unit[2], unit[5]))
    t = _middle(outer_left, outer_right, add(unit[0], neg(unit[1])))
    hole = _middle(outer_left, outer_right, add(unit[1], neg(unit[2])))
    r1 = _middle(outer_left, outer_right, unit[5])
    r2 = _middle(outer_left, outer_right, unit[2])
    x = _middle(outer_left, outer_right, unit[0])
    a = _middle(outer_left, outer_right, add(unit[0], unit[5]))
    if (m.column, m.term_sha256) != (
        checker.PROTECTED_M_COLUMN, checker.PROTECTED_M_WITNESS_ID,
    ):
        raise AssertionError("synthetic protected witness changed")

    exceptional = _op(
        checker.EXCEPTIONAL_ENTRANCE_OPERATION_ID, (t, m, hole), (a,),
    )
    other_holes = (
        add(unit[0], unit[1]), add(unit[0], unit[3]),
        add(unit[0], unit[4]), add(unit[0], unit[6]),
        add(unit[0], unit[7]), add(unit[0], unit[8]),
    )
    source_terms = [
        SimpleNamespace(witness=t, owners=("seed:t",), origin="named_source"),
        SimpleNamespace(witness=m, owners=(PROTECTED_M_OWNER,),
                        origin="named_source"),
        SimpleNamespace(witness=r2, owners=("seed:r2",),
                        origin="named_source"),
    ]
    columns = compile_columns()
    for column in PROTECTED_ANCHOR_COLUMNS:
        masks = columns[column].factor_support_masks
        anchor = _witness(column, tuple(
            tuple(1 if mask & (1 << index) else 0 for index in range(9))
            for mask in masks
        ))
        source_terms.append(SimpleNamespace(
            witness=anchor, owners=(f"seed:anchor:{column}",),
            origin="named_source",
        ))
    entrances = []
    for index, values in enumerate(other_holes):
        source = _middle(outer_left, outer_right, add(a.factors[1], neg(values)))
        missing = _middle(outer_left, outer_right, values)
        source_terms.append(SimpleNamespace(
            witness=source, owners=(f"seed:other:{index}",),
            origin="named_source",
        ))
        entrances.append(_op(_id(f"other-entrance:{index}"),
                             (source, missing), (a,)))

    cap_left = _middle(outer_left, outer_right, unit[7])
    cap_right = _middle(outer_left, outer_right, unit[8])
    cap_output = _middle(outer_left, outer_right, add(unit[7], unit[8]))
    source_terms.extend((
        SimpleNamespace(witness=cap_left, owners=("seed:cap:left",),
                        origin="named_source"),
        SimpleNamespace(witness=cap_right, owners=("seed:cap:right",),
                        origin="named_source"),
    ))

    expansion = _op(_id("expansion"), (a,), (x, r1))
    inverse = _op(_id("inverse"), (x, r1), (a,))
    native = _op(checker.NATIVE_CONSUMER_ID, (r1, r2), (m,))
    wrong = _middle(outer_left, outer_right, add(unit[2], neg(unit[5])))
    wrong_companion = _middle(
        outer_left, outer_right,
        tuple(left - 2 * right
              for left, right in zip(unit[2], unit[5], strict=True)),
    )
    wrong_consumer = _op(
        checker.WRONG_WITNESS_CONSUMER_ID,
        (r1, wrong_companion), (wrong,),
    )
    absent_companion = _middle(outer_left, outer_right, unit[6])
    absent_output = _middle(outer_left, outer_right, add(unit[5], unit[6]))
    absent_consumer = _op(
        checker.NO_PROTECTED_OUTPUT_CONSUMER_ID,
        (r1, absent_companion), (absent_output,),
    )
    x_parts = (
        _middle(outer_left, outer_right, unit[3]),
        _middle(outer_left, outer_right, add(unit[0], neg(unit[3]))),
    )
    charts = tuple(SimpleNamespace(
        **vars(_op(_id(f"chart:{index}"), (x,), x_parts)),
        leaf_resources=(SimpleNamespace(
            presentation_id=_id(f"presentation:{index}"), orientation=1,
            goal_pair=(0, 1), active_columns=(index,),
            resource_ids=(_id(f"resource:{index}"),),
            context_id=_id(f"context:{index}"),
        ),),
    ) for index in range(4))
    repair = _op(_id("repair"), (x_parts[0],), (x_parts[0],))
    signed_k4 = SimpleNamespace(
        flat_sectors=(SimpleNamespace(
            pinned_label="alternate", edge_signs=(("A", 1),),
        ),),
        edges=(SimpleNamespace(role="A", signed_witnesses=((1, a),)),),
    )
    handoff = plan24.reconstruct_raw_handoff(
        source_terms=tuple(source_terms), signed_k4_context=signed_k4,
        z2_operations=(exceptional, *entrances), direct_expansion=expansion,
        r1_consumers=(inverse, native, wrong_consumer, absent_consumer),
        charts=charts, exposed_a_plus=a, source_future_id=_id("future"),
        source_goal_pairs=((0, 1),), repair_operation=repair,
    )
    algebra = plan24.reconstruct_direct_algebra(
        handoff=handoff,
        r1_consumers=(inverse, native, wrong_consumer, absent_consumer),
        charts=charts, direct_expansion=expansion,
    )
    k4 = _op(checker.K4_RELATION_ID, (t, hole, r2), (x,))
    unrelated = _op(_id("unrelated"), (x_parts[0],), (x_parts[0],))
    capacity = _op(_id("capacity"), (cap_left, cap_right), (cap_output,))
    services = plan24.reconstruct_service_quotient({
        "synthetic": (k4, unrelated, capacity),
    })
    return checker.reconstruct_domain(
        handoff=handoff, algebra=algebra, services=services,
    ), {
        "m": m, "t": t, "hole": hole, "r1": r1, "r2": r2,
        "x": x, "a": a, "x_parts": x_parts,
        "cap_left": cap_left, "cap_right": cap_right,
        "cap_output": cap_output,
        "capacity_operation_id": capacity.operation_id,
    }


def _state_view(state):
    formal = SimpleNamespace(
        witness=state.formal_witness,
        formal_owner_id=state.formal_owner,
        cut_id=state.formal_cut,
    )
    occurrences = tuple(SimpleNamespace(
        witness=row.witness, owners=row.owners, origin=row.origin,
        operation_id=row.operation_id,
        instance_ordinal=row.instance_ordinal,
        provenance_ids=row.provenance_ids,
        occurrence_id=row.occurrence_id,
    ) for row in state.occurrences)
    return SimpleNamespace(
        live_occurrences=occurrences, formal_obligation=formal,
        remaining_resource_ids=state.remaining_resources,
        used_resource_ids=state.used_resources,
        boundary_entries=state.boundary_entries, goal_pairs=state.goal_pairs,
        peak_weight=state.peak_weight,
    )


def _fake_seam_atlas(domain):
    dummy_variants = {
        root.key: (SimpleNamespace(variant_id=_id(f"variant:{root.key}")),)
        for root in domain.roots if root.mode == "atomic"
    }
    seams = checker.reconstruct_canonical_seam_states(
        domain, atomic_variants=dummy_variants,
    )
    by_root = {root.key: [] for root in domain.roots}
    for seam in seams:
        variants = dummy_variants.get(seam.key.root, ()) \
            if seam.key.seam == "before_atomic" else ()
        by_root[seam.key.root].append(SimpleNamespace(
            key=SimpleNamespace(
                seam=seam.key.seam, ordinal=seam.key.ordinal,
                atomic_variant_ids=seam.key.atomic_variant_ids,
            ),
            state=_state_view(seam.state), atomic_variants=variants,
        ))
    consumers = {row.operation_id: row
                 for row in domain.handoff.consumer_operations}
    charts = {row.operation_id: row for row in domain.handoff.chart_operations}
    roots = tuple(SimpleNamespace(
        root=SimpleNamespace(
            consumer_operation_id=root.consumer_operation_id,
            chart_operation_id=root.chart_operation_id, mode=root.mode,
        ),
        consumer=consumers[root.consumer_operation_id],
        chart=charts[root.chart_operation_id], states=tuple(by_root[root.key]),
    ) for root in domain.roots)
    partitions = checker.reconstruct_effect_partitions(domain, seams=seams)
    seam_by_key = {row.key: row for row in seams}
    services = {row.service_id: row for row in domain.services.services}
    partition_rows = []
    for partition in partitions:
        included = []
        for service_id, keys in partition.ready_seams_by_service:
            service = services[service_id]
            literal_required = checker._counter(
                service.operation.required_terms, classes=False,
            )
            class_required = checker._counter(
                service.operation.required_terms, classes=True,
            )
            matches = tuple(SimpleNamespace(
                seam=SimpleNamespace(
                    seam=key.seam, ordinal=key.ordinal,
                    atomic_variant_ids=key.atomic_variant_ids,
                ),
                literal_ready=checker._contains(
                    seam_by_key[key].state.literal_counter, literal_required,
                ),
                class_ready=checker._contains(
                    seam_by_key[key].state.class_counter, class_required,
                ),
            ) for key in keys)
            included.append(SimpleNamespace(
                service_id=service_id, matches=matches,
            ))
        partition_rows.append(SimpleNamespace(
            root=SimpleNamespace(
                consumer_operation_id=partition.root.consumer_operation_id,
                chart_operation_id=partition.root.chart_operation_id,
                mode=partition.root.mode,
            ),
            included=tuple(included),
            excluded_service_ids=partition.excluded_service_ids,
        ))
    return SimpleNamespace(
        roots=roots, partitions=tuple(partition_rows),
        service_ids=tuple(sorted(services)),
    )


@lru_cache(maxsize=1)
def _producer_checker_campaign():
    """Build one real producer root over the independent synthetic raw data."""

    from collections import Counter
    from plan17_records import term_sum
    from plan22_records import full_witness_class_id
    from plan24_records import (
        ChartLeafResource, ChartResourceContext, FormalObligation,
        RelativeOccurrence, RelativePostExpansionState, SuffixOperandRow,
    )
    from u3_plan25_attempts import compile_attempt_atlas
    from u3_plan25_replay import compile_seam_atlas

    full_domain, _witnesses = _synthetic_domain()
    selected_root = next(
        row for row in full_domain.roots
        if row.native and row.mode == "R_then_X"
    )
    domain = replace(full_domain, roots=(selected_root,), controls=())
    handoff = domain.handoff
    formal_witness = domain.exceptional_entrance.missing_witness
    formal = FormalObligation.create(
        witness=formal_witness,
        formal_owner_id=f"formal-hole:{checker.EXCEPTIONAL_ARM_ID}",
        cut_id=checker.EXCEPTIONAL_ARM_ID,
        entrance_operation_id=checker.EXCEPTIONAL_ENTRANCE_OPERATION_ID,
        provenance_ids=(
            checker.EXCEPTIONAL_ARM_ID,
            checker.EXCEPTIONAL_ENTRANCE_OPERATION_ID,
        ),
    )

    independent_seams = checker.reconstruct_canonical_seam_states(domain)
    post = next(
        row.state for row in independent_seams
        if row.key.seam == "before_first_pair_step"
    )
    ordinals: Counter[str] = Counter()
    occurrences = []
    for row in post.occurrences:
        witness_class = full_witness_class_id(row.witness)
        occurrences.append(RelativeOccurrence.create(
            instance_ordinal=ordinals[witness_class],
            witness=row.witness, owners=row.owners, origin=row.origin,
            operation_id=row.operation_id,
            provenance_ids=(() if row.operation_id is None
                            else (row.operation_id,)),
        ))
        ordinals[witness_class] += 1
    occurrences = tuple(sorted(occurrences, key=lambda row: (
        row.witness.term_key, full_witness_class_id(row.witness),
        row.instance_ordinal, row.occurrence_id,
    )))
    source_entries = term_sum(tuple(
        row.witness for row in handoff.source_occurrences
    ))
    prefix = RelativePostExpansionState.create(
        arm_id=checker.EXCEPTIONAL_ARM_ID,
        source_future_id=handoff.source_future_id,
        live_occurrences=occurrences, formal_obligation=formal,
        source_tensor_entries=source_entries,
        conditional_tensor_entries=term_sum(tuple(
            row.witness for row in occurrences
        )),
        boundary_entries=handoff.source_boundary_entries,
        goal_pairs=handoff.source_goal_pairs,
        remaining_resource_ids=(), used_resource_ids=(),
        path_ids=(
            checker.EXCEPTIONAL_ENTRANCE_OPERATION_ID,
            handoff.expansion_operation.operation_id,
        ),
        step_kinds=("relative", "macro"),
        step_roles=("formal_A_entrance", "direct_A_expansion"),
        peak_weight=post.peak_weight,
    )

    raw_chart = handoff.chart_operation_by_id[
        selected_root.chart_operation_id
    ]
    raw_contract = handoff.chart_contract_by_id[
        selected_root.chart_operation_id
    ]
    leaves = tuple(ChartLeafResource.create(
        presentation_id=row.presentation_id, orientation=row.orientation,
        goal_pair=row.goal_pair, active_columns=row.active_columns,
        resource_ids=row.resource_ids,
        source_context_id=row.source_context_id, effect="consume_once",
    ) for row in raw_contract.leaves)
    chart_resources = ChartResourceContext.create(
        chart_item_id=raw_chart.operation_id, leaves=leaves,
        remaining_resource_ids=raw_contract.resource_ids,
        used_resource_ids=(), transaction_status="available",
    )
    chart = SuffixOperandRow.create(
        operation_id=raw_chart.operation_id, operand_kind="X_chart",
        required_terms=raw_chart.required_terms,
        produced_terms=raw_chart.produced_terms,
        distinguished_required_class_id=full_witness_class_id(
            raw_chart.required_terms[0]
        ),
        orientation=1, chart_resources=chart_resources,
        provenance_ids=raw_chart.provenance_ids,
    )
    raw_consumer = handoff.consumer_operation_by_id[
        selected_root.consumer_operation_id
    ]
    consumer = SuffixOperandRow.create(
        operation_id=raw_consumer.operation_id,
        operand_kind="R1_consumer",
        required_terms=raw_consumer.required_terms,
        produced_terms=raw_consumer.produced_terms,
        distinguished_required_class_id=handoff.r1_minus_class_id,
        orientation=1, chart_resources=None,
        provenance_ids=raw_consumer.provenance_ids,
    )
    source_terms = tuple(SimpleNamespace(
        witness=row.witness, owners=row.owners, origin="named_source",
    ) for row in handoff.source_occurrences)
    foundation = SimpleNamespace(
        source_state=SimpleNamespace(view=SimpleNamespace(
            terms=source_terms,
            boundary_entries=handoff.source_boundary_entries,
            goal_pairs=handoff.source_goal_pairs,
            source_future_id=handoff.source_future_id,
        )),
        operation_by_id={
            handoff.expansion_operation.operation_id:
                handoff.expansion_operation,
            handoff.repair_operation.operation_id: handoff.repair_operation,
        },
        direct_a_expansion_operation_id=handoff.expansion_operation.operation_id,
        repair_operation_id=handoff.repair_operation.operation_id,
    )
    cut = SimpleNamespace(
        cut_id=checker.EXCEPTIONAL_ARM_ID,
        operation_id=checker.EXCEPTIONAL_ENTRANCE_OPERATION_ID,
        source_present=tuple(SimpleNamespace(witness=row) for row in
                             domain.exceptional_entrance.source_present_witnesses),
        produced_terms=domain.exceptional_entrance.produced_terms,
        a_plus_witness=handoff.a_plus_witness,
    )
    pair_id = _id("producer-checker-pair")
    root_row = SimpleNamespace(
        root_id=_id("producer-checker-root"),
        consumer_operation_id=selected_root.consumer_operation_id,
        chart_operation_id=selected_root.chart_operation_id,
        pair_id=pair_id, mode=selected_root.mode,
    )
    collapsed = SimpleNamespace(
        operation_id=checker.K4_RELATION_ID,
        required_terms=domain.k4.required_terms,
        produced_terms=domain.k4.produced_terms,
    )
    alias = SimpleNamespace(
        source_interface=SimpleNamespace(
            prefixes=(prefix,), foundation=foundation,
            consumer_operands=(consumer,), chart_operands=(chart,),
        ),
        source_composition=SimpleNamespace(pair_slots=(SimpleNamespace(
            pair_id=pair_id, variants=(),
        ),)),
        exceptional_prefix_id=prefix.state_id, exceptional_cut=cut,
        roots=(root_row,),
        operation_by_id={
            checker.K4_RELATION_ID: collapsed,
            checker.EXCEPTIONAL_ENTRANCE_OPERATION_ID:
                domain.exceptional_entrance,
            handoff.expansion_operation.operation_id:
                handoff.expansion_operation,
            handoff.repair_operation.operation_id: handoff.repair_operation,
        },
    )
    producer_seams = compile_seam_atlas(alias, domain.services.services)
    producer_attempts = compile_attempt_atlas(producer_seams)
    return domain, producer_seams, producer_attempts


class Plan25ApolyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.domain, cls.witnesses = _synthetic_domain()

    def test_domain_separates_arm_operation_and_formal_owner(self):
        summary = self.domain.summary()
        self.assertEqual(
            summary["exceptional_entrance_operation_id"],
            checker.EXCEPTIONAL_ENTRANCE_OPERATION_ID,
        )
        self.assertEqual(summary["exceptional_arm_id"], checker.EXCEPTIONAL_ARM_ID)
        self.assertNotEqual(
            checker.EXCEPTIONAL_ARM_ID,
            checker.EXCEPTIONAL_ENTRANCE_OPERATION_ID,
        )
        self.assertEqual(
            summary["formal_owner"], f"formal-hole:{checker.EXCEPTIONAL_ARM_ID}",
        )

    def test_domain_reconstructs_cartesian_locus_k4_and_owner_no_go(self):
        self.assertEqual(len(self.domain.roots), 36)
        self.assertEqual(len(self.domain.native_roots), 12)
        self.assertEqual(len(self.domain.controls), 216)
        self.assertTrue(self.domain.k4.exact_729_replay)
        self.assertTrue(self.domain.k4.algebraic_alias)
        self.assertTrue(self.domain.owner_no_go.singleton_restoration_impossible)

    def test_seams_are_pre_restoration_and_readiness_is_complete_multiset(self):
        seams = checker.reconstruct_canonical_seam_states(self.domain)
        by_root = {root.key: [] for root in self.domain.roots}
        for seam in seams:
            by_root[seam.key.root].append(seam)
        for root in self.domain.roots:
            self.assertEqual(
                by_root[root.key][0].key.seam, "before_formal_entrance",
            )
            if root.native and root.mode == "R_then_X":
                self.assertNotIn(
                    "between_pair_steps",
                    {row.key.seam for row in by_root[root.key]},
                )
        partitions = checker.reconstruct_effect_partitions(
            self.domain, seams=seams,
        )
        self.assertEqual(len(partitions), 36)
        for row in partitions:
            self.assertEqual(
                len(row.included_service_ids) + len(row.excluded_service_ids),
                len(self.domain.services.services),
            )
            self.assertFalse(
                set(row.included_service_ids) & set(row.excluded_service_ids),
            )

    def test_direct_in_memory_seam_comparison(self):
        atlas = _fake_seam_atlas(self.domain)
        with patch.object(checker, "_check_atomic_variants", return_value=None):
            checked = checker.check_seam_atlas(atlas, domain=self.domain)
        self.assertEqual(checked.root_count, 36)
        self.assertEqual(
            checked.included_pair_count + checked.excluded_pair_count,
            36 * len(self.domain.services.services),
        )

    def test_normalization_retains_pairs_after_an_ambiguous_orbit(self):
        template = self.witnesses["cap_left"]
        left, middle, right = template.factors

        def scaled(scale):
            return _middle(
                left, right, tuple(scale * value for value in middle),
            )

        first, second = scaled(1), scaled(2)
        first_orbit = min(first.entries, checker._opposite(first.entries))
        second_orbit = min(second.entries, checker._opposite(second.entries))
        ambiguous, cancelable = (
            (first, second) if first_orbit < second_orbit else (second, first)
        )

        def opposite(witness):
            return _witness(
                witness.column,
                (
                    tuple(-value for value in witness.factors[0]),
                    witness.factors[1], witness.factors[2],
                ),
            )

        def occurrence(witness, label, ordinal):
            operation_id = _id(f"normalize-operation:{label}")
            return checker._Occurrence(
                witness, (f"owner:{label}",), "synthetic", operation_id,
                None, False, ordinal, (operation_id,),
            )

        rows = (
            occurrence(ambiguous, "ambiguous-a", 0),
            occurrence(ambiguous, "ambiguous-b", 1),
            occurrence(opposite(ambiguous), "ambiguous-opposite", 2),
            occurrence(cancelable, "cancelable", 3),
            occurrence(opposite(cancelable), "cancelable-opposite", 4),
        )
        normalized, canceled, collisions, ambiguities = \
            checker._normalize_detailed(rows)
        expected_pair = tuple(sorted((
            rows[3].occurrence_id, rows[4].occurrence_id,
        )))
        self.assertIsNone(normalized)
        self.assertEqual(collisions, (template.column,))
        self.assertEqual(ambiguities, (template.column,))
        self.assertIn(expected_pair, canceled)

    def test_pair_capacity_event_keeps_precapacity_cancellations(self):
        source = checker._source_state(self.domain)
        required = self.witnesses["cap_left"]
        surviving = self.witnesses["cap_right"]
        opposite = _witness(
            surviving.column,
            (
                tuple(-value for value in surviving.factors[0]),
                surviving.factors[1], surviving.factors[2],
            ),
        )
        extra = self.witnesses["cap_output"]

        def occurrence(witness, label, ordinal):
            operation_id = _id(f"capacity-source:{label}")
            return checker._Occurrence(
                witness, ("capacity-owner",), "synthetic", operation_id,
                None, False, ordinal, (operation_id,),
            )

        required_row = occurrence(required, "required", 0)
        surviving_row = occurrence(surviving, "surviving", 0)
        state = checker._State(
            tuple(sorted((required_row, surviving_row),
                         key=lambda row: row.canonical_key)),
            source.formal_witness, source.formal_owner, source.formal_cut,
            (), (), (), (), 2,
        )
        operation = _op(
            _id("capacity-after-normalization"), (required,),
            (opposite, extra),
        )
        with patch.object(checker, "MAX_PEAK_WEIGHT", 2):
            after, reason, _new, canceled, _made = checker._apply_operation(
                state, operation, origin="R1_consumer",
                normalize_before_capacity=True,
            )
        self.assertIsNone(after)
        self.assertEqual(checker._parse_failure(reason)[0], "capacity")
        self.assertEqual(len(canceled), 1)
        self.assertIn(surviving_row.occurrence_id, canceled[0])

    def test_atomic_restoration_edge_precedes_checkpoint_and_consumes_suffix(self):
        original = next(
            row for row in self.domain.roots if row.native and row.mode == "atomic"
        )
        root = replace(original, native=False)
        domain = replace(self.domain, roots=(root,), controls=())
        seams = checker.reconstruct_canonical_seam_states(domain)
        initial = next(row.state for row in seams
                       if row.key.seam == "before_atomic")
        collapsed_source = next(row.state for row in seams
                                if row.key.seam == "before_formal_entrance")
        terms = self.witnesses
        required = (terms["r1"], terms["r2"], terms["x"])
        produced = (terms["m"], *terms["x_parts"])
        endpoint_rows = []
        required_ids = []
        produced_ids = []
        for role, witnesses, ids in (
            ("required", required, required_ids),
            ("produced", produced, produced_ids),
        ):
            for ordinal, witness in enumerate(witnesses):
                endpoint_id = _id(f"atomic-restore:{role}:{ordinal}")
                ids.append(endpoint_id)
                endpoint_rows.append(SimpleNamespace(
                    endpoint_id=endpoint_id, witness=witness,
                    operation_id=_id(f"atomic-endpoint-op:{role}:{ordinal}"),
                ))
        variant_id = _id("atomic-restoration-variant")
        resource_ids = initial.remaining_resources
        variant = SimpleNamespace(
            variant_id=variant_id, pair_id=_id("atomic-restoration-pair"),
            status="abstract", obstruction_reasons=(),
            endpoints=tuple(endpoint_rows),
            external_required_endpoint_ids=tuple(required_ids),
            external_produced_endpoint_ids=tuple(produced_ids),
            external_required_terms=tuple(sorted(required, key=checker._witness_key)),
            external_produced_terms=tuple(sorted(produced, key=checker._witness_key)),
            resource_before=SimpleNamespace(resource_ids=resource_ids),
            resource_after=SimpleNamespace(resource_ids=resource_ids),
            owner_components=(SimpleNamespace(
                input_owner_bindings=tuple((row, ()) for row in required_ids),
                output_owner_bindings=tuple((row, ()) for row in produced_ids),
            ),),
            pre_normalization_frontier=len(required) + len(produced),
        )
        outcome = checker._replay_attempt(
            domain=domain, root=root, initial=initial,
            collapsed_source=collapsed_source, seam="before_atomic",
            atomic_variant=variant, service=None,
            effect_flags=(False, False, 0),
        )
        self.assertTrue(outcome.exact_witness_restored)
        self.assertTrue(outcome.directed_lineage_valid)
        self.assertIsNotNone(outcome.checkpoint_state)
        self.assertEqual(outcome.trace.remaining_suffix_operation_ids, ())
        atomic_event = outcome.trace.transition_events[-1]
        self.assertEqual(atomic_event.operation_id, variant_id)
        self.assertTrue(atomic_event.applied)
        self.assertEqual(atomic_event.reason, "protected_m_owner_changed")
        self.assertTrue(any(
            right == outcome.trace.restored_occurrence_id
            for _left, right in outcome.trace.causal_edges
        ))

    def test_early_prefix_checkpoint_retains_logical_chart_resources(self):
        original = next(
            row for row in self.domain.roots
            if row.native and row.mode == "R_then_X"
        )
        root = replace(original, native=False)
        domain = replace(self.domain, roots=(root,), controls=())
        seams = checker.reconstruct_canonical_seam_states(domain)
        initial = next(
            row.state for row in seams
            if row.key.seam == "before_A_expansion"
        )
        collapsed_source = next(
            row.state for row in seams
            if row.key.seam == "before_formal_entrance"
        )

        # Compose A -> (R1, R2) with (source, R2) -> M.  The resulting
        # exact service restores M while the state is still a prefix snapshot,
        # before chart resources are materialized on a post-expansion state.
        expansion = domain.handoff.expansion_operation
        consumer = domain.handoff.consumer_operation_by_id[
            root.consumer_operation_id
        ]
        a_term = expansion.required_terms[0]
        exterior_expansion = next(
            row for row in expansion.produced_terms
            if row not in consumer.required_terms
        )
        exterior_consumer = next(
            row for row in consumer.required_terms
            if row not in expansion.produced_terms
        )
        restored_m = consumer.produced_terms[0]
        self.assertEqual(
            checker.term_sum((a_term, exterior_consumer)),
            checker.term_sum((exterior_expansion, restored_m)),
        )
        operation_id = _id("early-prefix-restoration-operation")
        service = SimpleNamespace(
            service_id=_id("early-prefix-restoration-service"),
            operation=SimpleNamespace(
                operation_id=operation_id,
                required_terms=tuple(sorted(
                    (a_term, exterior_consumer), key=checker._witness_key,
                )),
                produced_terms=tuple(sorted(
                    (exterior_expansion, restored_m),
                    key=checker._witness_key,
                )),
                provenance_ids=(_id("early-prefix-operation-provenance"),),
            ),
            provenance_ids=(_id("early-prefix-service-provenance"),),
        )
        outcome = checker._replay_attempt(
            domain=domain, root=root, initial=initial,
            collapsed_source=collapsed_source, seam="before_A_expansion",
            service=service, atomic_variant=None,
            effect_flags=(False, False, 0),
        )
        self.assertTrue(outcome.exact_witness_restored)
        self.assertTrue(outcome.directed_lineage_valid)
        self.assertIsNotNone(outcome.trace)
        self.assertEqual(
            outcome.trace.restoration_operation_id, service.service_id,
        )
        self.assertEqual(
            outcome.trace.checkpoint_remaining_resource_ids,
            initial.remaining_resources,
        )
        self.assertEqual(outcome.trace.checkpoint_used_resource_ids, ())
        self.assertEqual(
            outcome.trace.remaining_suffix_operation_ids[0],
            expansion.operation_id,
        )

    def test_atomic_failed_event_fields_preserve_transaction_boundaries(self):
        root = next(
            row for row in self.domain.roots if row.native and row.mode == "atomic"
        )
        domain = replace(self.domain, roots=(root,), controls=())
        state = next(
            row.state for row in checker.reconstruct_canonical_seam_states(domain)
            if row.key.seam == "before_formal_entrance"
        )

        def variant(label, required, produced):
            endpoints = []
            required_ids = []
            produced_ids = []
            for role, witnesses, target in (
                ("required", required, required_ids),
                ("produced", produced, produced_ids),
            ):
                for ordinal, witness in enumerate(witnesses):
                    endpoint_id = _id(f"atomic-failure:{label}:{role}:{ordinal}")
                    target.append(endpoint_id)
                    endpoints.append(SimpleNamespace(
                        endpoint_id=endpoint_id, witness=witness,
                        operation_id=_id(
                            f"atomic-failure-op:{label}:{role}:{ordinal}"
                        ),
                    ))
            return SimpleNamespace(
                variant_id=_id(f"atomic-failure-variant:{label}"),
                pair_id=_id(f"atomic-failure-pair:{label}"),
                status="abstract", obstruction_reasons=(),
                endpoints=tuple(endpoints),
                external_required_endpoint_ids=tuple(required_ids),
                external_produced_endpoint_ids=tuple(produced_ids),
                resource_before=SimpleNamespace(
                    resource_ids=state.remaining_resources,
                ),
                resource_after=SimpleNamespace(
                    resource_ids=state.remaining_resources,
                ),
                owner_components=(SimpleNamespace(
                    input_owner_bindings=tuple((row, ()) for row in required_ids),
                    output_owner_bindings=tuple((row, ()) for row in produced_ids),
                ),),
            )

        protected = variant(
            "protected-owner", (self.witnesses["m"], self.witnesses["r2"]),
            (self.witnesses["m"],),
        )
        after, reason, _new, _canceled, made, _edges = \
            checker._apply_atomic_variant(state, protected)
        self.assertIsNone(after)
        self.assertEqual(reason, "protected_m_owner_changed")
        self.assertEqual(len(made), 1)

        formal = variant(
            "formal-hole", (self.witnesses["r2"],),
            (state.formal_witness,),
        )
        after, reason, _new, _canceled, made, _edges = \
            checker._apply_atomic_variant(state, formal)
        self.assertIsNone(after)
        self.assertEqual(
            checker._parse_failure(reason),
            ("formal_hole", (state.formal_witness.column,)),
        )
        self.assertEqual(len(made), 1)

    def test_atomic_causal_edges_respect_owner_components(self):
        state = checker._source_state(self.domain)
        left = self.witnesses["cap_left"]
        right = self.witnesses["cap_right"]
        endpoint_ids = {
            name: _id(f"atomic-components:{name}")
            for name in ("left-in", "right-in", "left-out", "right-out")
        }
        endpoints = tuple(
            SimpleNamespace(
                endpoint_id=endpoint_ids[name], witness=witness,
                operation_id=_id(f"atomic-components:operation:{name}"),
            )
            for name, witness in (
                ("left-in", left), ("right-in", right),
                ("left-out", left), ("right-out", right),
            )
        )
        components = tuple(
            SimpleNamespace(
                input_owner_bindings=((endpoint_ids[input_name], ("raw",)),),
                output_owner_bindings=((endpoint_ids[output_name], ("raw",)),),
            )
            for input_name, output_name in (
                ("left-in", "left-out"),
                ("right-in", "right-out"),
            )
        )
        variant = SimpleNamespace(
            variant_id=_id("atomic-components:variant"),
            pair_id=_id("atomic-components:pair"), status="abstract",
            obstruction_reasons=(), endpoints=endpoints,
            external_required_endpoint_ids=(
                endpoint_ids["left-in"], endpoint_ids["right-in"],
            ),
            external_produced_endpoint_ids=(
                endpoint_ids["left-out"], endpoint_ids["right-out"],
            ),
            owner_components=components,
            resource_before=SimpleNamespace(resource_ids=()),
            resource_after=SimpleNamespace(resource_ids=()),
        )
        after, reason, _surviving, _canceled, made, edges = \
            checker._apply_atomic_variant(state, variant)
        self.assertIsNotNone(after)
        self.assertIsNone(reason)

        consumed = {
            row.witness.term_sha256: row.occurrence_id
            for row in state.occurrences if row.witness in {left, right}
        }
        produced = {
            row.witness.term_sha256: row.occurrence_id for row in made
        }
        expected = tuple(sorted((
            (consumed[left.term_sha256], produced[left.term_sha256]),
            (consumed[right.term_sha256], produced[right.term_sha256]),
        )))
        self.assertEqual(edges, expected)
        self.assertNotIn(
            (consumed[left.term_sha256], produced[right.term_sha256]), edges,
        )
        self.assertNotIn(
            (consumed[right.term_sha256], produced[left.term_sha256]), edges,
        )

    def test_failed_atomic_event_contributes_no_causal_edges(self):
        state = checker._source_state(self.domain)
        required = self.witnesses["cap_left"]
        produced = state.formal_witness
        input_id = _id("atomic-failed-edge:input")
        output_id = _id("atomic-failed-edge:output")
        variant = SimpleNamespace(
            variant_id=_id("atomic-failed-edge:variant"),
            pair_id=_id("atomic-failed-edge:pair"), status="abstract",
            obstruction_reasons=(),
            endpoints=(
                SimpleNamespace(
                    endpoint_id=input_id, witness=required,
                    operation_id=_id("atomic-failed-edge:input-operation"),
                ),
                SimpleNamespace(
                    endpoint_id=output_id, witness=produced,
                    operation_id=_id("atomic-failed-edge:output-operation"),
                ),
            ),
            external_required_endpoint_ids=(input_id,),
            external_produced_endpoint_ids=(output_id,),
            owner_components=(SimpleNamespace(
                input_owner_bindings=((input_id, ("raw",)),),
                output_owner_bindings=((output_id, ("raw",)),),
            ),),
            resource_before=SimpleNamespace(resource_ids=()),
            resource_after=SimpleNamespace(resource_ids=()),
        )
        after, reason, _surviving, canceled, made, attempted_edges = \
            checker._apply_atomic_variant(state, variant)
        self.assertIsNone(after)
        self.assertEqual(
            checker._parse_failure(reason),
            ("formal_hole", (state.formal_witness.column,)),
        )
        self.assertEqual(len(made), 1)
        self.assertEqual(len(attempted_edges), 1)
        event = checker._ReplayEvent(
            variant.variant_id, "atomic_R1_X", False,
            tuple(left for left, _right in attempted_edges),
            tuple(row.occurrence_id for row in made), canceled, (), (),
            str(reason), causal_occurrence_edges=attempted_edges,
        )
        self.assertEqual(checker._event_edges((event,)), ())

    def test_rowwise_controls_replay_all_three_modes_and_reject_mutations(self):
        entrance = next(
            row for row in self.domain.handoff.entrances
            if row.operation_id != checker.EXCEPTIONAL_ENTRANCE_OPERATION_ID
        )
        exceptional = self.domain.exceptional_entrance
        chart = self.domain.handoff.chart_operations[0]
        roots = tuple(
            row for row in self.domain.roots
            if row.consumer_operation_id == checker.WRONG_WITNESS_CONSUMER_ID
            and row.chart_operation_id == chart.operation_id
        )
        controls = tuple(checker.IndependentControl(
            entrance.operation_id, row.consumer_operation_id,
            row.chart_operation_id, row.mode,
        ) for row in roots)
        handoff = replace(
            self.domain.handoff, entrances=(exceptional, entrance),
        )
        domain = replace(
            self.domain, handoff=handoff, roots=roots, controls=controls,
        )
        prefix_state = checker._reconstruct_control_prefix(
            domain, arm_id=entrance.operation_id,
            entrance_operation_id=entrance.operation_id,
        )
        prefix_id = _id("control-prefix")
        prefix = SimpleNamespace(
            **vars(_state_view(prefix_state)),
            arm_id=entrance.operation_id, state_id=prefix_id,
        )
        admissibility = SimpleNamespace(
            arm_id=entrance.operation_id, prefix_state_id=prefix_id,
            entrance_operation_id=entrance.operation_id,
            status="admissible",
        )
        producer_controls = tuple(SimpleNamespace(
            arm_id=entrance.operation_id,
            consumer_operation_id=row.consumer_operation_id,
            chart_operation_id=row.chart_operation_id, mode=row.mode,
            expected_failure=(
                "atomic_required_exact_source_absent"
                if row.mode == "atomic"
                else "required_exact_source_absent"
            ),
        ) for row in roots)
        missing = next(
            witness for witness in
            domain.handoff.consumer_operation_by_id[
                checker.WRONG_WITNESS_CONSUMER_ID
            ].required_terms
            if full_witness_class_id(witness)
            != domain.handoff.r1_minus_class_id
        )
        endpoint_id = _id("control-atomic-endpoint")
        atomic_variant = SimpleNamespace(
            variant_id=_id("control-atomic-variant"),
            status="conditional_suffix",
            endpoints=(SimpleNamespace(
                endpoint_id=endpoint_id, witness=missing,
            ),),
            external_required_endpoint_ids=(endpoint_id,),
            external_produced_endpoint_ids=(),
            resource_before=SimpleNamespace(
                resource_ids=checker._chart_resources(
                    domain, chart.operation_id,
                ),
            ),
            resource_after=SimpleNamespace(resource_ids=()),
            owner_components=(),
        )
        atomic_root = next(row.key for row in roots if row.mode == "atomic")

        def atlas(rows=producer_controls, prefix_row=prefix):
            return SimpleNamespace(alias_atlas=SimpleNamespace(
                controls=rows,
                source_interface=SimpleNamespace(
                    prefixes=(prefix_row,),
                    prefix_admissibilities=(admissibility,),
                ),
            ))

        self.assertEqual(checker._check_rowwise_controls(
            atlas(), domain=domain,
            variants_by_root={atomic_root: (atomic_variant,)},
        ), 3)
        wrong_label = tuple(
            SimpleNamespace(**{
                **vars(row),
                "expected_failure": "required_exact_source_absent",
            }) if row.mode == "atomic" else row
            for row in producer_controls
        )
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "expected failure",
        ):
            checker._check_rowwise_controls(
                atlas(wrong_label), domain=domain,
                variants_by_root={atomic_root: (atomic_variant,)},
            )
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "omit or invent",
        ):
            checker._check_rowwise_controls(
                atlas(producer_controls[:-1]), domain=domain,
                variants_by_root={atomic_root: (atomic_variant,)},
            )
        bad_prefix = SimpleNamespace(
            **{**vars(prefix), "peak_weight": prefix.peak_weight + 1},
        )
        with self.assertRaisesRegex(
            checker.Plan25ApolyCheckError, "differs from raw source replay",
        ):
            checker._check_rowwise_controls(
                atlas(prefix_row=bad_prefix), domain=domain,
                variants_by_root={atomic_root: (atomic_variant,)},
            )

    def test_cost7_frontier_and_decision_order(self):
        root = self.domain.roots[0].key
        charge = checker.FailureCharge(
            "source", "before_atomic", None, (), (), (), (), (), (), (), (),
        )
        expensive = checker.AttemptOutcome(
            root, None, "identity", None, "failed", ("effect",),
            (0, 2, 0, 0, 0, 0, 0), "source", charge,
            effect_compatible=True,
        )
        cheap = replace(expensive, cost7=(0, 1, 0, 0, 0, 0, 0))
        self.assertEqual(checker.typed_frontier((expensive, cheap)), (cheap,))
        self.assertEqual(checker.select_plan26_decision(
            complete=True, outcomes=(expensive, cheap),
        ), "E")
        self.assertEqual(checker.select_plan26_decision(
            complete=False, outcomes=(cheap,),
        ), "P")

    def test_grouped_frontier_matches_quadratic_definition(self):
        roots = tuple(row.key for row in self.domain.roots[:3])
        costs = (
            (0, 2, 0, 0, 0, 0, 0),
            (1, 1, 0, 0, 0, 0, 0),
            (2, 2, 0, 0, 0, 0, 0),
            (0, 2, 0, 0, 0, 0, 0),
            (0, 1, 1, 0, 0, 0, 0),
        )
        rows = tuple(
            checker.AttemptOutcome(
                roots[group], None, f"seam:{group}:{ordinal}", None,
                "failed", ("effect", group % 2), cost,
            )
            for group in range(3)
            for ordinal, cost in enumerate(costs)
        ) + ({"root": roots[0], "typed_effect": None, "cost7": ()},)

        def quadratic(values):
            output = []
            for right in values:
                key = checker._type_key(right)
                cost = tuple(checker._outcome_field(
                    right, "cost7", checker._outcome_field(
                        right, "cost_vector", (),
                    ),
                ))
                dominated = key is not None and any(
                    left is not right
                    and checker._type_key(left) == key
                    and all(a <= b for a, b in zip(tuple(
                        checker._outcome_field(
                            left, "cost7", checker._outcome_field(
                                left, "cost_vector", (),
                            ),
                        )
                    ), cost))
                    and any(a < b for a, b in zip(tuple(
                        checker._outcome_field(
                            left, "cost7", checker._outcome_field(
                                left, "cost_vector", (),
                            ),
                        )
                    ), cost))
                    for left in values
                )
                if not dominated:
                    output.append(right)
            return tuple(output)

        expected = quadratic(rows)
        actual = checker.typed_frontier(rows)
        self.assertEqual(
            tuple(id(row) for row in actual),
            tuple(id(row) for row in expected),
        )

    def test_true_producer_checker_synthetic_integration(self):
        from u3_plan25_analysis import compile_analysis_atlas

        domain, seams, attempts = _producer_checker_campaign()
        checked = checker.check_plan25_atlases(
            seams, attempts, domain=domain,
        )
        identity = attempts.identity_outcomes[0].realizations[0]
        self.assertEqual(attempts.coverage_tuple, (1, 2, 3, 6))
        self.assertTrue(attempts.complete)
        self.assertEqual(checked["attempt_count"], 5)
        self.assertTrue(checked["complete"])
        self.assertEqual(checked["decision"], "A")
        self.assertEqual(
            compile_analysis_atlas(attempts).decision.code,
            checked["decision"],
        )
        self.assertTrue(identity.exact_witness_restored)
        self.assertTrue(identity.directed_lineage_valid)
        self.assertTrue(identity.nonowner_context_tail_repair_valid)
        self.assertFalse(identity.inherited_owner_tuple_equal)
        self.assertEqual(
            identity.failure_charge.seam, "before_formal_entrance",
        )
        self.assertIsNotNone(identity.paired_collapsed)
        self.assertTrue(identity.paired_collapsed.coordinate_success)
        self.assertTrue(all(
            len(row.cost7) == 7 for row in attempts.scientific_outcomes
        ))

    def test_attempt_atlas_compares_semantic_objects_without_hashes(self):
        key = (self.domain.roots[0].key, None, "identity", None, 0)
        outcome = checker.AttemptOutcome(
            self.domain.roots[0].key, None, "identity", None, "failed",
            ("effect",), (0, 0, 1, 0, 0, 0, 0), "exact_witness",
            checker.FailureCharge(
                "exact_witness", "identity", None, (), (), (), (), (), (), (), (),
            ), algebraic_complement=True,
        )
        atlas = SimpleNamespace(
            attempts=(SimpleNamespace(key=key, outcome=outcome),),
            failure_groups=(), complete=True,
        )
        checked = checker.check_attempt_atlas(
            atlas, expected_outcomes={key: outcome},
        )
        self.assertEqual((checked.attempt_count, checked.decision), (1, "D"))

    def test_direct_scientific_surface_keeps_pair_out_of_grammar_keys(self):
        root = self.domain.roots[0].key
        charge = checker.FailureCharge(
            "source", "identity", None, (), (), (), (), (), (), (), (),
        )
        pair = checker.PairedCollapsedOutcome(
            root, None, "identity", "failed", ("pair-effect",),
            (0, 0, 1, 0, 0, 0, 0), "source", charge,
            False, False, False, True, True, False,
            "known_k4_collapsed", (),
        )
        outcome = checker.AttemptOutcome(
            root, None, "identity", None, "failed", ("effect",),
            (0, 0, 1, 0, 0, 0, 0), "source", charge,
            paired_collapsed=pair,
        )
        key = checker.AttemptKey(root, None, "identity", None, 0)
        atlas = SimpleNamespace(
            identity_outcomes=(SimpleNamespace(realizations=(outcome,)),),
            service_groups=(), scientific_outcomes=(outcome, pair),
            complete=True,
        )
        checked = checker.check_attempt_atlas(
            atlas, expected_outcomes={key: outcome},
        )
        self.assertEqual(checked.attempt_count, 1)
        self.assertIn(pair, checked.frontier)

    def test_checker_owned_attempt_replay_finds_native_owner_shadow(self):
        root = next(row for row in self.domain.roots
                    if row.native and row.mode == "R_then_X")
        domain = replace(self.domain, roots=(root,), controls=())
        seams = checker.reconstruct_canonical_seam_states(domain)
        partitions = checker.reconstruct_effect_partitions(domain, seams=seams)
        checked_seams = checker.CheckedSeamAtlas(
            1, len(seams),
            sum(len(row.included_service_ids) for row in partitions),
            sum(len(row.excluded_service_ids) for row in partitions),
            (), seams, partitions, (),
        )
        outcomes = checker.reconstruct_attempt_outcomes(domain, checked_seams)
        identity = next(value for key, value in outcomes.items()
                        if key.service_id is None)
        self.assertTrue(identity.exact_witness_restored)
        self.assertTrue(identity.directed_lineage_valid)
        self.assertTrue(identity.nonowner_context_tail_repair_valid)
        self.assertFalse(identity.inherited_owner_tuple_equal)
        self.assertEqual(identity.failure_class, "owner")
        self.assertIn(
            f"formal-hole:{checker.EXCEPTIONAL_ARM_ID}",
            identity.excess_owners,
        )
        paired = identity.paired_collapsed
        self.assertIsInstance(paired, checker.PairedCollapsedOutcome)
        self.assertEqual(paired.seam, "collapsed:identity")
        self.assertTrue(paired.coordinate_success)
        self.assertTrue(paired.original_protected_m_untouched)
        self.assertTrue(paired.exact_729_replay)
        self.assertFalse(paired.comparison_charges_second_service)

    def test_protected_source_service_rolls_back_in_both_presentations(self):
        root = next(row for row in self.domain.roots
                    if row.native and row.mode == "R_then_X")
        source = next(
            row.state for row in checker.reconstruct_canonical_seam_states(
                replace(self.domain, roots=(root,), controls=()),
            ) if row.key.seam == "before_formal_entrance"
        )
        operation_id = _id("protected-source-service-operation")
        service_id = _id("protected-source-service")
        m = self.witnesses["m"]
        service = SimpleNamespace(
            service_id=service_id,
            operation=SimpleNamespace(
                operation_id=operation_id,
                required_terms=(m,), produced_terms=(m,),
                provenance_ids=(operation_id,),
            ),
            provenance_ids=(operation_id, service_id),
            source_adaptation_ids=(),
        )
        outcome = checker._replay_attempt(
            domain=self.domain, root=root, initial=source,
            collapsed_source=source, seam="before_formal_entrance",
            outcome_seam="identity", service=service,
            atomic_variant=None, effect_flags=(False, False, 0),
        )
        self.assertEqual(outcome.failure_class, "source")
        self.assertEqual(outcome.cost7[:2], (0, 0))
        self.assertIsNone(outcome.checkpoint_state)
        self.assertIsNone(outcome.terminal_state)
        self.assertFalse(outcome.exact_witness_restored)
        paired = outcome.paired_collapsed
        self.assertEqual(paired.failure_class, "source")
        self.assertEqual(paired.cost7[:2], (0, 0))
        self.assertFalse(paired.coordinate_success)

    def test_signed_effect_flags_do_not_depend_on_causal_success(self):
        root = next(row for row in self.domain.roots
                    if row.native and row.mode == "R_then_X")
        inverse_k4 = next(
            service for service in self.domain.services.services
            if checker.K4_RELATION_ID in service.provenance_ids
            and len(service.operation.produced_terms) > 1
        )
        compatible, complement, residual = checker._effect_flags(
            self.domain, root, inverse_k4,
        )
        self.assertTrue(compatible)
        self.assertTrue(complement)
        self.assertEqual(residual, 0)

        # A ready zero-effect pass-through is not promoted merely because an
        # optional service object is present.
        irrelevant = next(
            service for service in self.domain.services.services
            if not checker._signed_effect_counter(
                service.operation.required_terms,
                service.operation.produced_terms,
            )
        )
        self.assertEqual(
            checker._effect_flags(self.domain, root, irrelevant)[:2],
            (False, False),
        )

    def test_collapsed_between_pair_order_preserves_x_then_r_partial_order(self):
        root = next(row for row in self.domain.roots
                    if row.native and row.mode == "X_then_R")
        domain = replace(self.domain, roots=(root,), controls=())
        seam_rows = checker.reconstruct_canonical_seam_states(domain)
        partitions = checker.reconstruct_effect_partitions(
            domain, seams=seam_rows,
        )
        checked = checker.CheckedSeamAtlas(
            1, len(seam_rows),
            sum(len(row.included_service_ids) for row in partitions),
            sum(len(row.excluded_service_ids) for row in partitions),
            (), seam_rows, partitions, (),
        )
        outcomes = checker.reconstruct_attempt_outcomes(domain, checked)
        row = next(value for key, value in outcomes.items()
                   if key.seam == "between_pair_steps"
                   and value.paired_collapsed.failure_class is None)
        trace = row.paired_collapsed.trace
        self.assertEqual(trace[0], checker.K4_RELATION_ID)
        self.assertEqual(trace[1], root.chart_operation_id)
        # Producer transition events name the committed quotient service,
        # while ordinary pair transitions name their literal operation.
        self.assertEqual(trace[2], row.service_id)
        self.assertEqual(trace[-1], domain.handoff.repair_operation.operation_id)

    def test_collapsed_factorability_rejects_internal_a_and_r1_sources(self):
        roots = {
            row.mode: row for row in self.domain.native_roots
            if row.chart_operation_id
            == self.domain.handoff.chart_operations[0].operation_id
        }

        def service(label, witness):
            return SimpleNamespace(
                service_id=_id(f"collapsed-factor:{label}:service"),
                operation=_op(
                    _id(f"collapsed-factor:{label}:operation"),
                    (witness,), (witness,),
                ),
            )

        a_service = service("a", self.witnesses["a"])
        r1_service = service("r1", self.witnesses["r1"])
        self.assertEqual(
            checker._collapsed_service_stage(
                self.domain, roots["R_then_X"], "before_A_expansion",
                a_service,
            ),
            ("nonfactorable", "collapsed_internal_A_source_not_factorable"),
        )
        for mode, seam in (
            ("R_then_X", "before_first_pair_step"),
            ("X_then_R", "before_first_pair_step"),
            ("atomic", "before_atomic"),
            ("X_then_R", "between_pair_steps"),
        ):
            with self.subTest(mode=mode, seam=seam):
                self.assertEqual(
                    checker._collapsed_service_stage(
                        self.domain, roots[mode], seam, r1_service,
                    ),
                    (
                        "nonfactorable",
                        "collapsed_internal_R1_source_not_factorable",
                    ),
                )

    def test_collapsed_factorability_places_exterior_and_x_services(self):
        roots = {
            row.mode: row for row in self.domain.native_roots
            if row.chart_operation_id
            == self.domain.handoff.chart_operations[0].operation_id
        }

        def service(label, witness):
            return SimpleNamespace(
                service_id=_id(f"collapsed-stage:{label}:service"),
                operation=_op(
                    _id(f"collapsed-stage:{label}:operation"),
                    (witness,), (witness,),
                ),
            )

        x_service = service("x", self.witnesses["x"])
        source_service = service("source", self.witnesses["cap_left"])
        for mode in ("R_then_X", "X_then_R", "atomic"):
            seam = "before_atomic" if mode == "atomic" \
                else "before_first_pair_step"
            with self.subTest(mode=mode, kind="x"):
                self.assertEqual(
                    checker._collapsed_service_stage(
                        self.domain, roots[mode], seam, x_service,
                    ),
                    ("after_k4", None),
                )
            with self.subTest(mode=mode, kind="source"):
                self.assertEqual(
                    checker._collapsed_service_stage(
                        self.domain, roots[mode], seam, source_service,
                    ),
                    ("before_k4", None),
                )
        self.assertEqual(
            checker._collapsed_service_stage(
                self.domain, roots["R_then_X"], "between_pair_steps",
                source_service,
            ),
            ("after_k4", None),
        )
        self.assertEqual(
            checker._collapsed_service_stage(
                self.domain, roots["X_then_R"], "between_pair_steps",
                source_service,
            ),
            ("after_chart", None),
        )


@unittest.skipUnless(
    os.environ.get("PLAN25_RUN_LIVE_APOLY") == "1",
    "set PLAN25_RUN_LIVE_APOLY=1 for the cache-heavy live replay",
)
class Plan25LiveApolyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from plan25_environment import (
            compare_environment_snapshots, environment_snapshot,
        )
        from u3_plan24_ingress import compile_ingress_foundation
        from u3_plan25_alias import compile_alias_atlas
        from u3_plan25_analysis import compile_analysis_atlas
        from u3_plan25_attempts import compile_attempt_atlas
        from u3_plan25_phase5 import compile_phase5_atlas
        from u3_plan25_replay import compile_seam_atlas

        cls.environment_before = environment_snapshot()
        try:
            cls.alias = compile_alias_atlas()
            cls.foundation = compile_ingress_foundation()
            cls.seams = compile_seam_atlas(cls.alias, cls.foundation)
            cls.attempts = compile_attempt_atlas(cls.seams)
            cls.phase5 = compile_phase5_atlas(cls.attempts)
            cls.analysis = compile_analysis_atlas(cls.attempts)
            cls.domain = checker.reconstruct_live_domain()
            cls.checked = checker.check_plan25_atlases(
                cls.seams, cls.attempts, cls.phase5, domain=cls.domain,
            )
        finally:
            cls.environment_after = environment_snapshot()
        cls.environment_comparison = compare_environment_snapshots(
            cls.environment_before, cls.environment_after,
        )

    @staticmethod
    def _histogram(rows, field, fallback=None):
        return dict(sorted(Counter(str(
            getattr(row, field,
                    getattr(row, fallback, "none") if fallback else "none")
        ) for row in rows).items()))

    def test_live_end_to_end_campaign_and_compact_summary(self):
        attempts = self.attempts
        phase5 = self.phase5
        checked = self.checked
        all_rows = attempts.scientific_outcomes
        frontier = self.analysis.frontier
        paired = attempts.paired_collapsed_outcomes
        producer_decision = self.analysis.decision.code
        checker_decision = checked["decision"]
        self.assertEqual(
            attempts.coverage_tuple,
            (36, 2_151, 1_330_929, 1_333_116),
        )
        self.assertEqual(attempts.logical_row_count, 1_333_116)
        self.assertTrue(attempts.complete)
        self.assertTrue(checked["complete"])
        self.assertEqual(checked["seams"]["control_count"], 216)
        self.assertEqual(
            len(phase5.global_effect_census.rows), 3 * 37_030,
        )
        self.assertEqual(
            len(phase5.macro_atlas.paired_k4_controls), len(paired),
        )
        self.assertEqual(
            checked["phase5"]["effect_row_count"],
            len(phase5.global_effect_census.rows),
        )
        self.assertEqual(
            checked["phase5"]["paired_k4_control_count"], len(paired),
        )
        self.assertEqual(producer_decision, checker_decision)
        self.assertEqual(
            checked["seams"]["included_count_histogram"],
            {41: 24, 97: 9, 98: 3},
        )
        self.assertTrue(
            self.environment_comparison["setup_binding_unchanged"],
        )
        self.assertTrue(
            self.environment_comparison["apoly_environment_unchanged"],
        )
        self.assertFalse(
            self.environment_before["neighbor_writes_performed"],
        )
        self.assertFalse(
            self.environment_after["neighbor_writes_performed"],
        )

        def count_flag(name):
            return sum(bool(getattr(row, name, False)) for row in all_rows)

        coordinate_count = sum(bool(
            getattr(row, "coordinate_success", False)
            or (
                getattr(row, "exact_witness_restored", False)
                and getattr(row, "directed_lineage_valid", False)
                and getattr(row, "nonowner_context_tail_repair_valid", False)
                and getattr(row, "inherited_owner_tuple_equal", False)
            )
        ) for row in all_rows)
        environment_keys = (
            "setup_sha256", "worktree_setup_sha256", "neighbor_head",
            "status_sha256", "tracked_diff_sha256", "staged_diff_sha256",
            "untracked_list_sha256", "apoly_explicit_sha256",
        )
        effect_census = phase5.global_effect_census
        consumer_ids = tuple(
            row.consumer_operation_id for row in effect_census.consumers
        )
        strict_by_consumer = {
            identifier: [
                row.service_id for row in effect_census.rows
                if row.consumer_operation_id == identifier
                and row.strict_full_complement
            ] for identifier in consumer_ids
        }
        relative_by_consumer = {
            identifier: [
                row.service_id for row in effect_census.rows
                if row.consumer_operation_id == identifier
                and row.formal_port_relative_complement
            ] for identifier in consumer_ids
        }
        absent_relative_count = sum(
            row.formal_port_relative_complement and not row.ready_placements
            for row in effect_census.rows
        )
        compatible_by_consumer = {
            identifier: sum(
                row.consumer_operation_id == identifier
                and row.relative_effect_compatible
                for row in effect_census.rows
            ) for identifier in consumer_ids
        }
        macro = phase5.macro_atlas
        summary = {
            "logical_coverage": {
                "identity": attempts.coverage_tuple[0],
                "ready_pairs": attempts.coverage_tuple[1],
                "source_absence_exclusions": attempts.coverage_tuple[2],
                "logical_rows": attempts.coverage_tuple[3],
                "complete": attempts.complete,
            },
            "seams": {
                "reached": checked["seams"]["reached_seam_count"],
                "ready_pairs": checked["seams"]["included_pair_count"],
                "ready_per_root_histogram": checked["seams"][
                    "included_count_histogram"
                ],
                "control_count": checked["seams"]["control_count"],
            },
            "outcomes": {
                "grammar_attempts": checked["attempt_count"],
                "scientific": len(all_rows),
                "paired": len(paired),
                "frontier": len(frontier),
                "all_histograms": {
                    "failure": self._histogram(all_rows, "failure_class"),
                    "status": self._histogram(all_rows, "status"),
                    "alias": self._histogram(
                        all_rows, "alias_class", "classification",
                    ),
                },
                "frontier_histograms": {
                    "failure": self._histogram(frontier, "failure_class"),
                    "status": self._histogram(frontier, "status"),
                    "alias": self._histogram(
                        frontier, "alias_class", "classification",
                    ),
                },
                "gate_counts": {
                    "exact": count_flag("exact_witness_restored"),
                    "lineage": count_flag("directed_lineage_valid"),
                    "nonowner_repair": count_flag(
                        "nonowner_context_tail_repair_valid"
                    ),
                    "owner_equal": count_flag(
                        "inherited_owner_tuple_equal"
                    ),
                    "coordinate": coordinate_count,
                    "effect_compatible": count_flag("effect_compatible"),
                    "algebraic_complement": count_flag(
                        "algebraic_complement"
                    ),
                },
                "paired_gate_counts": {
                    "exact_729": sum(row.exact_729_replay for row in paired),
                    "untouched": sum(
                        row.original_protected_m_untouched for row in paired
                    ),
                    "coordinate": sum(row.coordinate_success for row in paired),
                },
            },
            "phase5": {
                "global_effect_rows": len(effect_census.rows),
                "strict_full_complements": sum(
                    len(value) for value in strict_by_consumer.values()
                ),
                "formal_port_relative_complements": sum(
                    len(value) for value in relative_by_consumer.values()
                ),
                "all_seam_absent_relative_complements": (
                    absent_relative_count
                ),
                "relative_complements_by_consumer": relative_by_consumer,
                "relative_effect_compatible_by_consumer": (
                    compatible_by_consumer
                ),
                "eligible_presentations": macro.eligible_outcome_count,
                "deduplicated_presentations": len(macro.presentations),
                "ambiguities": len(macro.ambiguities),
                "ambiguity_classes": dict(sorted(Counter(
                    row.classification for row in macro.ambiguities
                ).items())),
                "paired_k4_controls": len(macro.paired_k4_controls),
            },
            "decision": {
                "producer": producer_decision,
                "checker": checker_decision,
            },
            "checked_phase5": checked["phase5"],
            "environment": {
                "before": {
                    key: self.environment_before[key]
                    for key in environment_keys
                },
                "after": {
                    key: self.environment_after[key]
                    for key in environment_keys
                },
                "comparison": self.environment_comparison,
            },
        }
        print("PLAN25_LIVE_SUMMARY " + json.dumps(
            summary, sort_keys=True, separators=(",", ":"),
        ))

    def test_live_entrance_is_e92_and_formal_owner_is_d540(self):
        self.assertEqual(
            self.domain.exceptional_entrance.operation_id,
            checker.EXCEPTIONAL_ENTRANCE_OPERATION_ID,
        )
        self.assertEqual(
            self.domain.owner_no_go.formal_owner,
            f"formal-hole:{checker.EXCEPTIONAL_ARM_ID}",
        )
        self.assertEqual(len(self.domain.roots), 36)


if __name__ == "__main__":
    unittest.main()
