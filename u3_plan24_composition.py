#!/usr/bin/env python3
"""Exact ordered and atomic composition for Plan 24's ``R1/X`` pairs.

The producer here is intentionally small.  It explores exactly two causal
orders for each of the twelve noninverse cells, builds one multiplicity-aware
external counter per cell, and nests every legal literal/gauge cancellation
matching below that counter.  It also reconstructs the 28 inherited inverse
regressions and the full 84-row expanded inverse-control design.  No arm lift,
repair, residual ranking, or inherited service is performed in this module.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Iterable, Sequence

from plan14_records import add_sparse, negate_sparse
from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from plan24_fixture_data import (
    EXPECTED_ALGEBRAIC_ONLY_INVERSE_CONTROL_COUNT,
    EXPECTED_ATOMIC_SLOT_COUNT,
    EXPECTED_COORDINATE_APPLICABLE_INVERSE_CONTROL_COUNT,
    EXPECTED_EXPANDED_INVERSE_CONTROL_COUNT,
    EXPECTED_LEGACY_INVERSE_REGRESSION_COUNT,
    EXPECTED_ORDERED_TRACE_COUNT,
    EXPECTED_PAIR_COUNT,
    INVERSE_R1_CONSUMER_OPERATION_ID,
)
from plan24_records import (
    AtomicPairSlot,
    AtomicVariant,
    CancellationEdge,
    CancellationEndpoint,
    CausalStep,
    ChartResourceContext,
    GaugeAdapter,
    InverseControlDescriptor,
    InverseControlReplay,
    LegacyInverseRegression,
    OrderedCommonTrace,
    OwnerFlowComponent,
    PairCell,
    SuffixOperandRow,
    atomic_normal_form_id,
    maximum_legal_cancellation_pairings,
    witness_class_counter,
)
from u3_branch import stable_digest
from u3_plan24_interfaces import (
    SuffixInterfaceAtlas, compile_suffix_interface_atlas,
)


class Plan24CompositionError(ValueError):
    """A causal trace, atomic counter, or inverse control is inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan24CompositionError(message)


def _canonical_witnesses(
    values: Iterable[TermWitness],
) -> tuple[TermWitness, ...]:
    return tuple(sorted(values, key=lambda row: (
        row.term_key, full_witness_class_id(row), row.term_sha256,
    )))


def _counter(values: Sequence[TermWitness]) -> Counter[str]:
    return Counter(full_witness_class_id(row) for row in values)


def _committed_resources(value: ChartResourceContext) -> ChartResourceContext:
    return ChartResourceContext.create(
        chart_item_id=value.chart_item_id,
        leaves=value.leaves,
        remaining_resource_ids=(),
        used_resource_ids=value.resource_ids,
        transaction_status="committed",
    )


def _gauge_adapter(
    source: TermWitness, target: TermWitness,
) -> GaugeAdapter | None:
    if source == target:
        return None
    _require(
        full_witness_class_id(source) == full_witness_class_id(target),
        "attempted gauge adapter between different full-witness classes",
    )
    signs = []
    for source_factor, target_factor in zip(
        source.factors, target.factors, strict=True,
    ):
        index = next(index for index, value in enumerate(source_factor) if value)
        source_value = source_factor[index]
        target_value = target_factor[index]
        _require(abs(source_value) == abs(target_value),
                 "gauge factors have incompatible leading coefficients")
        sign = 1 if source_value == target_value else -1
        _require(
            tuple(sign * value for value in source_factor) == target_factor,
            "factor row is not a pure harmless sign redistribution",
        )
        signs.append(sign)
    return GaugeAdapter.create(
        source_witness=source,
        target_witness=target,
        factor_signs=tuple(signs),
    )


def _endpoints(
    consumer: SuffixOperandRow, chart: SuffixOperandRow,
) -> tuple[CancellationEndpoint, ...]:
    rows = []
    for role, operand in (("consumer", consumer), ("chart", chart)):
        for side, witnesses in (
            ("required", operand.required_terms),
            ("produced", operand.produced_terms),
        ):
            for ordinal, witness in enumerate(witnesses):
                rows.append(CancellationEndpoint.create(
                    operation_id=operand.operation_id,
                    operation_role=role,
                    side=side,
                    ordinal=ordinal,
                    witness=witness,
                ))
    return tuple(sorted(rows, key=lambda row: row.endpoint_id))


def _all_matchings(
    endpoints: Sequence[CancellationEndpoint],
) -> tuple[tuple[CancellationEdge, ...], ...]:
    by_id = {row.endpoint_id: row for row in endpoints}
    return tuple(
        tuple(sorted((
            _cancellation_edge(by_id[left_id], by_id[right_id])
            for left_id, right_id in matching
        ), key=lambda row: row.edge_id))
        for matching in maximum_legal_cancellation_pairings(endpoints)
    )


def _cancellation_edge(
    left_endpoint: CancellationEndpoint, right_endpoint: CancellationEndpoint,
) -> CancellationEdge:
    left, right = sorted(
        (left_endpoint, right_endpoint), key=lambda row: row.endpoint_id,
    )
    if left.side == right.side:
        _require(
            left.witness.column == right.witness.column
            and add_sparse(left.witness.entries, right.witness.entries) == (),
            "same-side cancellation is not an exact opposite pair",
        )
        kind = "same_side_opposite"
        adapter = None
    else:
        _require(
            left.operation_id != right.operation_id,
            "an operation cannot cancel its own required/produced pass-through",
        )
        required = left if left.side == "required" else right
        produced = left if left.side == "produced" else right
        adapter = _gauge_adapter(produced.witness, required.witness)
        kind = "internal_exact" if adapter is None else "internal_gauge"
    return CancellationEdge.create(
        left_endpoint_id=left.endpoint_id,
        right_endpoint_id=right.endpoint_id,
        kind=kind,
        gauge_adapter=adapter,
    )


def _external_endpoint_ids(
    endpoints: Sequence[CancellationEndpoint],
    matching: Sequence[CancellationEdge],
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    paired = {
        endpoint_id
        for edge in matching
        for endpoint_id in (edge.left_endpoint_id, edge.right_endpoint_id)
    }
    required = tuple(
        row.endpoint_id for row in sorted(
            (row for row in endpoints
             if row.side == "required" and row.endpoint_id not in paired),
            key=lambda row: (
                row.witness.term_key, full_witness_class_id(row.witness),
                row.witness.term_sha256, row.endpoint_id,
            ),
        )
    )
    produced = tuple(
        row.endpoint_id for row in sorted(
            (row for row in endpoints
             if row.side == "produced" and row.endpoint_id not in paired),
            key=lambda row: (
                row.witness.term_key, full_witness_class_id(row.witness),
                row.witness.term_sha256, row.endpoint_id,
            ),
        )
    )
    return required, produced


def _component_rows(
    endpoints: Sequence[CancellationEndpoint],
    edges: Sequence[CancellationEdge],
    external_required_ids: Sequence[str],
    external_produced_ids: Sequence[str],
) -> tuple[tuple[OwnerFlowComponent, ...], bool]:
    by_id = {row.endpoint_id: row for row in endpoints}
    adjacency = {row.endpoint_id: set() for row in endpoints}
    by_operation: defaultdict[str, list[str]] = defaultdict(list)
    for row in endpoints:
        by_operation[row.operation_id].append(row.endpoint_id)
    for operation_endpoints in by_operation.values():
        for left in operation_endpoints:
            adjacency[left].update(
                right for right in operation_endpoints if right != left
            )
    for edge in edges:
        adjacency[edge.left_endpoint_id].add(edge.right_endpoint_id)
        adjacency[edge.right_endpoint_id].add(edge.left_endpoint_id)

    unseen = set(adjacency)
    components = []
    all_outputs_owned = True
    external_required = set(external_required_ids)
    external_produced = set(external_produced_ids)
    while unseen:
        seed = min(unseen)
        stack = [seed]
        members = set()
        while stack:
            current = stack.pop()
            if current in members:
                continue
            members.add(current)
            stack.extend(adjacency[current] - members)
        unseen -= members
        input_ids = tuple(sorted(members & external_required))
        output_ids = tuple(sorted(members & external_produced))
        owners = tuple(sorted(f"external:{row}" for row in input_ids))
        if output_ids and not input_ids:
            all_outputs_owned = False
        components.append(OwnerFlowComponent.create(
            endpoint_ids=tuple(sorted(members)),
            input_owner_bindings=tuple(sorted(
                (row, (f"external:{row}",)) for row in input_ids
            )),
            output_owner_bindings=(tuple(sorted(
                (row, owners) for row in output_ids
            )) if owners else ()),
        ))
    return tuple(sorted(components, key=lambda row: row.component_id)), all_outputs_owned


def _atomic_slot(
    pair: PairCell, consumer: SuffixOperandRow, chart: SuffixOperandRow,
) -> AtomicPairSlot:
    endpoints = _endpoints(consumer, chart)
    by_id = {row.endpoint_id: row for row in endpoints}
    raw_required = _canonical_witnesses(
        consumer.required_terms + chart.required_terms
    )
    raw_produced = _canonical_witnesses(
        consumer.produced_terms + chart.produced_terms
    )
    _require(term_sum(raw_required) == term_sum(raw_produced),
             "raw pair addition failed its 729-coordinate equality")
    matchings = _all_matchings(endpoints)
    _require(bool(matchings), "atomic pair has no cancellation realization")

    first_required_ids, first_produced_ids = _external_endpoint_ids(
        endpoints, matchings[0],
    )
    external_required = tuple(by_id[row].witness for row in first_required_ids)
    external_produced = tuple(by_id[row].witness for row in first_produced_ids)
    normal_form_id = atomic_normal_form_id(
        pair.pair_id, external_required, external_produced,
    )
    variants = []
    for matching in matchings:
        required_ids, produced_ids = _external_endpoint_ids(endpoints, matching)
        variant_required = tuple(by_id[row].witness for row in required_ids)
        variant_produced = tuple(by_id[row].witness for row in produced_ids)
        _require(
            witness_class_counter(variant_required)
            == witness_class_counter(external_required)
            and witness_class_counter(variant_produced)
            == witness_class_counter(external_produced)
            and variant_required == external_required
            and variant_produced == external_produced,
            "atomic cancellation variants disagree on their frozen external counter",
        )
        edges = matching
        components, owner_complete = _component_rows(
            endpoints, edges, required_ids, produced_ids,
        )
        resources_before = chart.chart_resources
        _require(resources_before is not None,
                 "chart operand lost its separately typed resource context")
        resources_after = _committed_resources(resources_before)
        obstructions = []
        if not external_required:
            obstructions.append("empty_external_required_side")
        if not external_produced:
            obstructions.append("empty_external_produced_side")
        for label, values in (
            ("required", external_required), ("produced", external_produced),
        ):
            if len({row.term_key for row in values}) != len(values):
                obstructions.append(f"repeated_{label}_term_key")
            if len({row.column for row in values}) != len(values):
                obstructions.append(f"repeated_{label}_column")
        if not owner_complete:
            obstructions.append("ownerless_external_output_component")
        variants.append(AtomicVariant.create(
            pair_id=pair.pair_id,
            normal_form_id=normal_form_id,
            endpoints=endpoints,
            cancellation_edges=edges,
            external_required_endpoint_ids=required_ids,
            external_produced_endpoint_ids=produced_ids,
            owner_components=components,
            resource_before=resources_before,
            resource_after=resources_after,
            pre_normalization_frontier=len(endpoints),
            reduced_live_weight=len(external_required) + len(external_produced),
            # Arm applicability is decided later.  Structurally valid rows
            # remain abstract rather than being over-promoted to executable.
            status="obstructed" if obstructions else "abstract",
            obstruction_reasons=tuple(sorted(set(obstructions))),
            exact_729_replay=True,
        ))
    return AtomicPairSlot.create(
        pair_id=pair.pair_id,
        consumer_row_id=consumer.row_id,
        chart_row_id=chart.row_id,
        raw_required_terms=raw_required,
        raw_produced_terms=raw_produced,
        external_required_terms=external_required,
        external_produced_terms=external_produced,
        normal_form_id=normal_form_id,
        variants=tuple(sorted(variants, key=lambda row: row.variant_id)),
    )


@dataclass(frozen=True, slots=True)
class _CausalOccurrence:
    witness: TermWitness
    owners: tuple[str, ...]
    occurrence_id: str


def _state_id(
    rows: Sequence[_CausalOccurrence], resources: ChartResourceContext,
) -> str:
    return stable_digest({
        "schema": "plan24_common_causal_state_v1",
        "occurrences": sorted(
            (row.occurrence_id, row.witness.term_sha256, list(row.owners))
            for row in rows
        ),
        "resource_context_id": resources.resource_context_id,
    })


def _initial_occurrences(interface: SuffixInterfaceAtlas) -> tuple[_CausalOccurrence, ...]:
    clean = tuple(prefix for prefix in interface.prefixes if not any(
        row.origin == "arm_cooutput" for row in prefix.live_occurrences
    ))
    _require(len(clean) == 1, "ordered traces need one clean common baseline")
    return tuple(sorted((
        _CausalOccurrence(row.witness, row.owners, row.occurrence_id)
        for row in clean[0].live_occurrences
    ), key=lambda row: (
        row.witness.term_key, full_witness_class_id(row.witness),
        row.occurrence_id,
    )))


def _select(
    live: Sequence[_CausalOccurrence], required: Sequence[TermWitness],
) -> tuple[tuple[_CausalOccurrence, ...], tuple[TermWitness, ...], tuple[GaugeAdapter, ...]]:
    pending = list(live)
    selected = []
    missing = []
    adapters = []
    for wanted in required:
        index = next((i for i, row in enumerate(pending)
                      if row.witness.term_sha256 == wanted.term_sha256), None)
        if index is None:
            wanted_class = full_witness_class_id(wanted)
            index = next((i for i, row in enumerate(pending)
                          if full_witness_class_id(row.witness) == wanted_class), None)
        if index is None:
            missing.append(wanted)
            continue
        row = pending.pop(index)
        selected.append(row)
        adapter = _gauge_adapter(row.witness, wanted)
        if adapter is not None:
            adapters.append(adapter)
    if missing:
        return (), _canonical_witnesses(missing), ()
    return tuple(selected), (), tuple(sorted(adapters, key=lambda row: row.adapter_id))


def _collision_columns(rows: Sequence[_CausalOccurrence]) -> tuple[int, ...]:
    counts = Counter(row.witness.column for row in rows)
    return tuple(sorted(column for column, count in counts.items() if count > 1))


def _causal_step(
    live: Sequence[_CausalOccurrence], operand: SuffixOperandRow,
    resources: ChartResourceContext,
) -> tuple[tuple[_CausalOccurrence, ...], ChartResourceContext, CausalStep]:
    role = operand.operand_kind
    _require(role in {"R1_consumer", "X_chart"},
             "scientific ordered trace received an inverse operand")
    before_id = _state_id(live, resources)
    selected, missing, adapters = _select(live, operand.required_terms)
    resource_before = resources if role == "X_chart" else None
    if missing:
        return tuple(live), resources, CausalStep.create(
            operation_id=operand.operation_id,
            step_role=role,
            status="blocked",
            required_terms=operand.required_terms,
            produced_terms=operand.produced_terms,
            missing_terms=missing,
            consumed_occurrence_ids=(),
            produced_occurrence_ids=(),
            gauge_adapter_ids=(),
            resource_before=resource_before,
            resource_after=None,
            before_state_id=before_id,
            after_state_id=None,
            pre_frontier_weight=len(live),
            post_live_weight=None,
            collision_columns=(),
        )

    selected_ids = {row.occurrence_id for row in selected}
    remaining = tuple(row for row in live if row.occurrence_id not in selected_ids)
    owners = tuple(sorted({owner for row in selected for owner in row.owners}))
    produced = []
    for ordinal, witness in enumerate(operand.produced_terms):
        occurrence_id = stable_digest({
            "schema": "plan24_common_causal_occurrence_v1",
            "operation_id": operand.operation_id,
            "ordinal": ordinal,
            "witness_id": witness.term_sha256,
            "consumed_occurrence_ids": sorted(selected_ids),
            "owners": list(owners),
        })
        produced.append(_CausalOccurrence(witness, owners, occurrence_id))
    frontier = tuple(sorted(remaining + tuple(produced), key=lambda row: (
        row.witness.term_key, full_witness_class_id(row.witness),
        row.occurrence_id,
    )))
    collisions = _collision_columns(frontier)
    if collisions:
        return tuple(live), resources, CausalStep.create(
            operation_id=operand.operation_id,
            step_role=role,
            status="blocked",
            required_terms=operand.required_terms,
            produced_terms=operand.produced_terms,
            missing_terms=(),
            consumed_occurrence_ids=(),
            produced_occurrence_ids=(),
            gauge_adapter_ids=(),
            resource_before=resource_before,
            resource_after=None,
            before_state_id=before_id,
            after_state_id=None,
            pre_frontier_weight=len(frontier),
            post_live_weight=None,
            collision_columns=collisions,
        )
    resource_after = (
        _committed_resources(resources) if role == "X_chart" else resources
    )
    after_id = _state_id(frontier, resource_after)
    return frontier, resource_after, CausalStep.create(
        operation_id=operand.operation_id,
        step_role=role,
        status="applied",
        required_terms=operand.required_terms,
        produced_terms=operand.produced_terms,
        missing_terms=(),
        consumed_occurrence_ids=tuple(sorted(selected_ids)),
        produced_occurrence_ids=tuple(sorted(row.occurrence_id for row in produced)),
        gauge_adapter_ids=tuple(sorted(row.adapter_id for row in adapters)),
        resource_before=resource_before,
        resource_after=resource_after if role == "X_chart" else None,
        before_state_id=before_id,
        after_state_id=after_id,
        pre_frontier_weight=len(frontier),
        post_live_weight=len(frontier),
        collision_columns=(),
    )


def _not_reached_step(
    operand: SuffixOperandRow, live: Sequence[_CausalOccurrence],
    resources: ChartResourceContext,
) -> CausalStep:
    role = operand.operand_kind
    return CausalStep.create(
        operation_id=operand.operation_id,
        step_role=role,
        status="not_reached",
        required_terms=operand.required_terms,
        produced_terms=operand.produced_terms,
        missing_terms=(),
        consumed_occurrence_ids=(),
        produced_occurrence_ids=(),
        gauge_adapter_ids=(),
        resource_before=resources if role == "X_chart" else None,
        resource_after=None,
        before_state_id=_state_id(live, resources),
        after_state_id=None,
        pre_frontier_weight=len(live),
        post_live_weight=None,
        collision_columns=(),
    )


def _ordered_trace(
    pair: PairCell, consumer: SuffixOperandRow, chart: SuffixOperandRow,
    slot: AtomicPairSlot, order: str, interface: SuffixInterfaceAtlas,
) -> OrderedCommonTrace:
    first, second = ((consumer, chart) if order == "R_then_X"
                     else (chart, consumer))
    live = _initial_occurrences(interface)
    starting = _canonical_witnesses(row.witness for row in live)
    resources = chart.chart_resources
    _require(resources is not None, "ordered trace lost chart resources")
    live_after_first, resources_after_first, first_step = _causal_step(
        live, first, resources,
    )
    if first_step.status == "applied":
        _live_after_second, _resources_after_second, second_step = _causal_step(
            live_after_first, second, resources_after_first,
        )
    else:
        second_step = _not_reached_step(second, live, resources)
    steps = (first_step, second_step)
    blocked = next((row for row in steps if row.status == "blocked"), None)
    classifications = []
    if blocked is not None:
        classifications.append(
            "repeated_column_or_frontier_obstruction"
            if blocked.collision_columns else "nonjoinable_with_exact_residual"
        )
    if pair.forced_order == order:
        classifications.append(f"forced_{order}")
    if blocked is None:
        classifications.append("completed_causal_presentation")
    variant = slot.variants[0]
    return OrderedCommonTrace.create(
        pair_id=pair.pair_id,
        order=order,
        starting_prerequisites=starting,
        steps=steps,
        first_blocked_step=None if blocked is None else blocked.step_role,
        raw_required_terms=slot.raw_required_terms,
        raw_produced_terms=slot.raw_produced_terms,
        reduced_required_terms=slot.external_required_terms,
        reduced_produced_terms=slot.external_produced_terms,
        cancellation_endpoints=variant.endpoints,
        cancellation_edges=variant.cancellation_edges,
        resource_effect_ids=resources.resource_ids,
        complete_missing_terms=() if blocked is None else blocked.missing_terms,
        intermediate_frontier=max(
            first_step.pre_frontier_weight,
            first_step.post_live_weight or 0,
            second_step.pre_frontier_weight,
            second_step.post_live_weight or 0,
        ),
        classifications=tuple(sorted(set(classifications))),
        status=("completed" if blocked is None else
                "obstructed" if blocked.collision_columns else "blocked"),
    )


def _legacy_inverse_regressions(
    interface: SuffixInterfaceAtlas,
) -> tuple[LegacyInverseRegression, ...]:
    prefix_by_arm = {row.arm_id: row for row in interface.prefixes}
    output = []
    for contract in tuple(getattr(interface.source_contract_atlas, "contracts")):
        if str(getattr(contract, "r1_consumer_operation_id")) \
                != INVERSE_R1_CONSUMER_OPERATION_ID:
            continue
        _require(
            getattr(contract, "failure_stage") == "X_chart"
            and str(getattr(contract, "reason"))
            == "required_exact_source_absent",
            "Plan-23 inverse regression changed failure mechanism",
        )
        prefix = prefix_by_arm[str(getattr(contract, "cut_id"))]
        cooutput_witness_ids = set(getattr(
            contract, "entrance_surviving_cooutput_witness_ids",
        ))
        cooutput_occurrence_ids = tuple(sorted(
            row.occurrence_id for row in prefix.live_occurrences
            if row.origin == "arm_cooutput"
            and row.witness.term_sha256 in cooutput_witness_ids
        ))
        _require(
            len(cooutput_occurrence_ids) == len(cooutput_witness_ids),
            "inverse regression lost a surviving literal cooutput occurrence",
        )
        output.append(LegacyInverseRegression.create(
            contract_id=str(getattr(contract, "contract_id")),
            cut_id=str(getattr(contract, "cut_id")),
            chart_item_id=str(getattr(contract, "chart_item_id")),
            consumer_operation_id=INVERSE_R1_CONSUMER_OPERATION_ID,
            failed_stage="X_chart",
            reason="required_exact_source_absent",
            cooutput_occurrence_ids=cooutput_occurrence_ids,
        ))
    rows = tuple(sorted(output, key=lambda row: row.regression_id))
    _require(len(rows) == EXPECTED_LEGACY_INVERSE_REGRESSION_COUNT,
             "legacy inverse regression population changed")
    return rows


def _inverse_controls(
    interface: SuffixInterfaceAtlas,
    legacy: Sequence[LegacyInverseRegression],
) -> tuple[
    tuple[InverseControlDescriptor, ...], tuple[tuple[str, int], ...],
    tuple[AtomicPairSlot, ...],
]:
    legacy_by_arm_chart = {
        (row.cut_id, row.chart_item_id): row.regression_id for row in legacy
    }
    x_class = interface.chart_operands[0].distinguished_required_class_id
    multiplicities = []
    output = []
    atomic_slots = []
    for chart in interface.chart_operands:
        inverse_required = _counter(interface.inverse_operand.required_terms)
        inverse_produced = _counter(interface.inverse_operand.produced_terms)
        chart_required = _counter(chart.required_terms)
        chart_produced = _counter(chart.produced_terms)
        shared = inverse_required & chart_required
        control_pair = PairCell.create(
            consumer_row_id=interface.inverse_operand.row_id,
            chart_row_id=chart.row_id,
            shared_prerequisite_counts=tuple(sorted(shared.items())),
            chart_feeds_consumer_counts=tuple(sorted(
                (chart_produced & inverse_required).items()
            )),
            consumer_feeds_chart_counts=tuple(sorted(
                (inverse_produced & chart_required).items()
            )),
            forced_order="conflict",
            shared_unique_input_class_ids=(x_class,),
            collision_columns=tuple(sorted(
                column for column, count in Counter(
                    row.column for row in (
                        interface.inverse_operand.produced_terms
                        + chart.produced_terms
                    )
                ).items() if count > 1
            )),
            repair_facing_witness_ids=(),
            resource_interaction="chart_only",
            baseline_r_then_x_missing=chart.required_terms,
            baseline_x_then_r_missing=(
                next(row for row in interface.inverse_operand.required_terms
                     if full_witness_class_id(row) == x_class),
            ),
        )
        control_slot = _atomic_slot(
            control_pair, interface.inverse_operand, chart,
        )
        atomic_slots.append(control_slot)
        raw_required = interface.inverse_operand.required_terms + chart.required_terms
        raw_produced = interface.inverse_operand.produced_terms + chart.produced_terms
        required_counts = _counter(raw_required)
        produced_counts = _counter(raw_produced)
        retained_x = max(0, required_counts[x_class] - produced_counts[x_class])
        _require(retained_x == 2,
                 "inverse atomic control no longer retains two required X copies")
        multiplicities.append((chart.operation_id, retained_x))
        for prefix in interface.prefixes:
            legacy_id = legacy_by_arm_chart[(prefix.arm_id, chart.operation_id)]
            for mode, disposition in (
                ("R_then_X", "known_X_loss"),
                ("X_then_R", "shared_input_defect"),
                ("atomic", "missing_second_X"),
            ):
                output.append(InverseControlDescriptor.create(
                    arm_id=prefix.arm_id,
                    chart_item_id=chart.operation_id,
                    consumer_operation_id=interface.inverse_operand.operation_id,
                    mode=mode,
                    expected_disposition=disposition,
                    legacy_regression_ids=(legacy_id,),
                ))
    controls = tuple(sorted(output, key=lambda row: row.descriptor_id))
    _require(len(controls) == EXPECTED_EXPANDED_INVERSE_CONTROL_COUNT,
             "expanded inverse-control population changed")
    return (
        controls, tuple(sorted(multiplicities)),
        tuple(sorted(atomic_slots, key=lambda row: row.pair_id)),
    )


@dataclass(frozen=True, slots=True)
class CompositionAtlas:
    interface_atlas_id: str
    pair_slots: tuple[AtomicPairSlot, ...]
    ordered_traces: tuple[OrderedCommonTrace, ...]
    legacy_inverse_regressions: tuple[LegacyInverseRegression, ...]
    inverse_controls: tuple[InverseControlDescriptor, ...]
    inverse_atomic_slots: tuple[AtomicPairSlot, ...]
    inverse_control_replays: tuple[InverseControlReplay, ...]
    inverse_atomic_x_multiplicities: tuple[tuple[str, int], ...]
    source_interface: SuffixInterfaceAtlas = field(compare=False, repr=False)
    atlas_id: str = ""

    def __post_init__(self) -> None:
        prefix_by_arm = {
            row.arm_id: row
            for row in self.source_interface.prefix_admissibilities
        }
        _require(
            all(row.attempt.arm_id in prefix_by_arm
                for row in self.inverse_control_replays),
            "an inverse replay has no prefix-admissibility judgment",
        )
        coordinate_replays = tuple(
            row for row in self.inverse_control_replays
            if prefix_by_arm[row.attempt.arm_id].status == "admissible"
        )
        algebraic_only_replays = tuple(
            row for row in self.inverse_control_replays
            if prefix_by_arm[row.attempt.arm_id].status == "context_blocked"
        )
        _require(
            len(self.pair_slots) == EXPECTED_ATOMIC_SLOT_COUNT
            and len({row.pair_id for row in self.pair_slots})
            == EXPECTED_PAIR_COUNT
            and len(self.ordered_traces) == EXPECTED_ORDERED_TRACE_COUNT
            and Counter(row.pair_id for row in self.ordered_traces)
            == Counter({row.pair_id: 2 for row in self.pair_slots})
            and len(self.legacy_inverse_regressions)
            == EXPECTED_LEGACY_INVERSE_REGRESSION_COUNT
            and len(self.inverse_controls)
            == EXPECTED_EXPANDED_INVERSE_CONTROL_COUNT
            and len(self.inverse_atomic_slots) == 4
            and len({row.chart_row_id for row in self.inverse_atomic_slots}) == 4
            and not ({row.pair_id for row in self.inverse_atomic_slots}
                     & {row.pair_id for row in self.pair_slots})
            and len(self.inverse_control_replays)
            == EXPECTED_EXPANDED_INVERSE_CONTROL_COUNT
            and {
                row.descriptor_id for row in self.inverse_control_replays
            } == {row.descriptor_id for row in self.inverse_controls}
            and all(
                row.observed_disposition == row.expected_disposition
                and row.attempt.inverse_control
                and row.attempt.arm_id in prefix_by_arm
                and row.attempt.prefix_admissibility_id
                == prefix_by_arm[row.attempt.arm_id].admissibility_id
                for row in self.inverse_control_replays
            )
            and len(coordinate_replays)
            == EXPECTED_COORDINATE_APPLICABLE_INVERSE_CONTROL_COUNT
            and len(algebraic_only_replays)
            == EXPECTED_ALGEBRAIC_ONLY_INVERSE_CONTROL_COUNT
            and set(count for _chart, count
                    in self.inverse_atomic_x_multiplicities) == {2}
            and self.atlas_id == stable_digest(self._payload()),
            "Plan-24 composition atlas is incomplete",
        )

    @property
    def atomic_variant_count(self) -> int:
        return sum(len(row.variants) for row in self.pair_slots)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_composition_atlas_v1",
            "interface_atlas_id": self.interface_atlas_id,
            "slot_ids": [row.slot_id for row in self.pair_slots],
            "ordered_trace_ids": [row.trace_id for row in self.ordered_traces],
            "legacy_inverse_regression_ids": [
                row.regression_id for row in self.legacy_inverse_regressions
            ],
            "inverse_control_ids": [
                row.descriptor_id for row in self.inverse_controls
            ],
            "inverse_atomic_slot_ids": [
                row.slot_id for row in self.inverse_atomic_slots
            ],
            "inverse_control_replay_ids": [
                row.replay_id for row in self.inverse_control_replays
            ],
            "inverse_atomic_x_multiplicities": [
                [chart, count]
                for chart, count in self.inverse_atomic_x_multiplicities
            ],
        }

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        prefix_by_arm = {
            row.arm_id: row
            for row in self.source_interface.prefix_admissibilities
        }
        coordinate_count = sum(
            prefix_by_arm[row.attempt.arm_id].status == "admissible"
            for row in self.inverse_control_replays
        )
        algebraic_only_count = sum(
            prefix_by_arm[row.attempt.arm_id].status == "context_blocked"
            for row in self.inverse_control_replays
        )
        data = {
            **self._payload(),
            "atlas_id": self.atlas_id,
            "pair_count": len(self.pair_slots),
            "ordered_trace_count": len(self.ordered_traces),
            "atomic_variant_count": self.atomic_variant_count,
            "legacy_inverse_regression_count": len(
                self.legacy_inverse_regressions
            ),
            "expanded_inverse_control_count": len(self.inverse_controls),
            "inverse_control_replay_count": len(
                self.inverse_control_replays
            ),
            "coordinate_applicable_inverse_control_count": coordinate_count,
            "algebraic_only_inverse_control_count": algebraic_only_count,
        }
        if include_rows:
            data.update({
                "pair_slots": [row.to_data() for row in self.pair_slots],
                "ordered_traces": [row.to_data() for row in self.ordered_traces],
                "legacy_inverse_regressions": [
                    row.to_data() for row in self.legacy_inverse_regressions
                ],
                "inverse_controls": [row.to_data() for row in self.inverse_controls],
                "inverse_atomic_slots": [
                    row.to_data() for row in self.inverse_atomic_slots
                ],
                "inverse_control_replays": [
                    row.to_data() for row in self.inverse_control_replays
                ],
            })
        return data


def _compile(interface: SuffixInterfaceAtlas) -> CompositionAtlas:
    consumers = {row.row_id: row for row in interface.consumer_operands}
    charts = {row.row_id: row for row in interface.chart_operands}
    slots = tuple(sorted((
        _atomic_slot(pair, consumers[pair.consumer_row_id], charts[pair.chart_row_id])
        for pair in interface.pair_cells
    ), key=lambda row: row.pair_id))
    slot_by_pair = {row.pair_id: row for row in slots}
    traces = tuple(sorted((
        _ordered_trace(
            pair, consumers[pair.consumer_row_id], charts[pair.chart_row_id],
            slot_by_pair[pair.pair_id], order, interface,
        )
        for pair in interface.pair_cells
        for order in ("R_then_X", "X_then_R")
    ), key=lambda row: row.trace_id))
    legacy = _legacy_inverse_regressions(interface)
    controls, inverse_multiplicities, inverse_slots = _inverse_controls(
        interface, legacy,
    )
    from u3_plan24_lift import replay_inverse_control

    prefixes = {row.arm_id: row for row in interface.prefixes}
    prefix_admissibilities = {
        row.arm_id: row for row in interface.prefix_admissibilities
    }
    inverse_slot_by_chart = {
        row.chart_row_id: row for row in inverse_slots
    }
    chart_by_operation = {
        row.operation_id: row for row in interface.chart_operands
    }
    inverse_replays = tuple(sorted((
        replay_inverse_control(
            prefixes[descriptor.arm_id], interface.inverse_operand,
            chart_by_operation[descriptor.chart_item_id], descriptor,
            inverse_slot_by_chart[
                chart_by_operation[descriptor.chart_item_id].row_id
            ],
            prefix_admissibility=prefix_admissibilities[descriptor.arm_id],
            foundation=interface.foundation,
        )
        for descriptor in controls
    ), key=lambda row: row.replay_id))
    payload = {
        "schema": "plan24_composition_atlas_v1",
        "interface_atlas_id": interface.atlas_id,
        "slot_ids": [row.slot_id for row in slots],
        "ordered_trace_ids": [row.trace_id for row in traces],
        "legacy_inverse_regression_ids": [row.regression_id for row in legacy],
        "inverse_control_ids": [row.descriptor_id for row in controls],
        "inverse_atomic_slot_ids": [row.slot_id for row in inverse_slots],
        "inverse_control_replay_ids": [
            row.replay_id for row in inverse_replays
        ],
        "inverse_atomic_x_multiplicities": [
            [chart, count] for chart, count in inverse_multiplicities
        ],
    }
    return CompositionAtlas(
        interface.atlas_id, slots, traces, legacy, controls,
        inverse_slots, inverse_replays, inverse_multiplicities,
        interface, stable_digest(payload),
    )


@lru_cache(maxsize=1)
def _compile_default() -> CompositionAtlas:
    return _compile(compile_suffix_interface_atlas())


def compile_composition_atlas(
    interface: SuffixInterfaceAtlas | None = None,
) -> CompositionAtlas:
    """Build all 24 causal traces, 12 atomic slots, and inverse controls."""

    return _compile_default() if interface is None else _compile(interface)


def composition_report(*, include_rows: bool = False) -> dict[str, object]:
    return compile_composition_atlas().to_data(include_rows=include_rows)


__all__ = [
    "CompositionAtlas", "Plan24CompositionError",
    "compile_composition_atlas", "composition_report",
]
