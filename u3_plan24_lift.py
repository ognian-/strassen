#!/usr/bin/env python3
"""Literal relative-state replay for Plan 24's seven conditional arms.

The interpreter in this module is intentionally separate from
``ExactContextState``.  A Plan-24 arm carries one non-live formal obligation;
only the entrance products inherit its owner colour.  Every later operation
still uses literal full-witness multiplicity, exact factor-gauge adapters,
owner flow, chart-resource transactions, and the 32-term frontier guard.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable, Sequence

from plan14_records import add_sparse
from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from plan24_fixture_data import (
    MAX_PEAK_WEIGHT, PROTECTED_ANCHOR_COLUMNS, PROTECTED_M_COLUMN,
    REPAIR_COLLISION_COLUMN,
)
from plan24_records import (
    AtomicPairSlot,
    AtomicVariant,
    CausalStep,
    ChartResourceContext,
    CooutputFate,
    GaugeAdapter,
    InverseControlDescriptor,
    InverseControlReplay,
    PairModeAttempt,
    PrefixAdmissibility,
    RelativeOccurrence,
    RelativePostExpansionState,
    SuffixOperandRow,
)
from u3_branch import stable_digest
from u3_plan22_context import literal_context_operation


class Plan24LiftError(ValueError):
    """A relative operation or conditional repair replay is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan24LiftError(message)


def _canonical_witnesses(
    values: Iterable[TermWitness],
) -> tuple[TermWitness, ...]:
    return tuple(sorted(values, key=lambda row: (
        row.term_key, full_witness_class_id(row), row.term_sha256,
    )))


def _provenance_ids(value: object, operation_id: str) -> tuple[str, ...]:
    values = {operation_id}
    for name in (
        "provenance_ids", "derivation_ids", "zero_step_ids",
        "source_adaptation_ids",
    ):
        values.update(tuple(getattr(value, name, ())))
    return tuple(sorted(row for row in values
                        if type(row) is str and len(row) == 64))


def _factor_signs(source: TermWitness, target: TermWitness) -> tuple[int, int, int]:
    signs = []
    for left, right in zip(source.factors, target.factors, strict=True):
        sign = next((
            1 if a == b else -1
            for a, b in zip(left, right, strict=True)
            if a or b
        ), 1)
        _require(tuple(sign * value for value in left) == right,
                 "factor representatives are not related by sign gauge")
        signs.append(sign)
    result = tuple(signs)
    _require(len(result) == 3 and result[0] * result[1] * result[2] == 1,
             "factor gauge changes the rank-one tensor sign")
    return result  # type: ignore[return-value]


def _resource_context_for(
    state: RelativePostExpansionState, operand: SuffixOperandRow,
) -> tuple[RelativePostExpansionState, ChartResourceContext | None]:
    context = operand.chart_resources
    if operand.operand_kind != "X_chart":
        return state, None
    _require(type(context) is ChartResourceContext,
             "chart operand lost its leaf-resource context")
    resources = context.resource_ids
    if state.remaining_resource_ids or state.used_resource_ids:
        _require(
            state.remaining_resource_ids == resources
            and not state.used_resource_ids,
            "chart resources disagree with the conditional route",
        )
        return state, context
    attached = RelativePostExpansionState.create(
        arm_id=state.arm_id,
        source_future_id=state.source_future_id,
        live_occurrences=state.live_occurrences,
        formal_obligation=state.formal_obligation,
        source_tensor_entries=state.source_tensor_entries,
        conditional_tensor_entries=state.conditional_tensor_entries,
        boundary_entries=state.boundary_entries,
        goal_pairs=state.goal_pairs,
        remaining_resource_ids=resources,
        used_resource_ids=(),
        path_ids=state.path_ids,
        step_kinds=state.step_kinds,
        step_roles=state.step_roles,
        peak_weight=state.peak_weight,
    )
    return attached, context


def attach_chart_resources(
    state: RelativePostExpansionState, chart: SuffixOperandRow,
) -> RelativePostExpansionState:
    """Return the same conditional prefix with one chart's leaves available."""

    return _resource_context_for(state, chart)[0]


def _resolve_required(
    state: RelativePostExpansionState, required: Sequence[TermWitness],
) -> tuple[
    tuple[tuple[TermWitness, RelativeOccurrence], ...],
    tuple[TermWitness, ...], tuple[GaugeAdapter, ...],
]:
    pending = list(state.live_occurrences)
    selected: list[tuple[TermWitness, RelativeOccurrence]] = []
    missing = []
    adapters = []
    for wanted in _canonical_witnesses(required):
        exact = next((index for index, actual in enumerate(pending)
                      if actual.witness == wanted), None)
        index = exact
        if index is None:
            wanted_class = full_witness_class_id(wanted)
            index = next((
                position for position, actual in enumerate(pending)
                if full_witness_class_id(actual.witness) == wanted_class
            ), None)
        if index is None:
            missing.append(wanted)
            continue
        actual = pending.pop(index)
        selected.append((wanted, actual))
        if actual.witness != wanted:
            adapters.append(GaugeAdapter.create(
                source_witness=actual.witness,
                target_witness=wanted,
                factor_signs=_factor_signs(actual.witness, wanted),
            ))
    return (
        tuple(selected), _canonical_witnesses(missing),
        tuple(sorted(adapters, key=lambda row: row.adapter_id)),
    )


def _next_ordinal(
    values: Sequence[RelativeOccurrence], witness: TermWitness,
) -> int:
    wanted = full_witness_class_id(witness)
    ordinals = tuple(row.instance_ordinal for row in values
                     if full_witness_class_id(row.witness) == wanted)
    return 0 if not ordinals else max(ordinals) + 1


def _occurrence_semantic_key(row: RelativeOccurrence) -> tuple[object, ...]:
    """Order an occurrence by literal meaning, never by its opaque digest.

    The ordinal is deliberately last: occurrences that differ only by ordinal
    are interchangeable copies for cancellation.  ``occurrence_id`` is not a
    tie breaker because it must bind a choice, not make the choice.
    """

    witness = row.witness
    return (
        witness.column, witness.entries, witness.factors,
        witness.spatial_class, witness.profile, witness.flexible,
        row.owners, row.origin,
        "" if row.operation_id is None else row.operation_id,
        row.provenance_ids, row.instance_ordinal,
    )


def _same_survivor_semantics(
    left: RelativeOccurrence, right: RelativeOccurrence,
) -> bool:
    """Whether choosing either surplus copy has the same scientific meaning."""

    return (
        left.witness.column == right.witness.column
        and left.witness.entries == right.witness.entries
        and left.witness.factors == right.witness.factors
        and left.witness.spatial_class == right.witness.spatial_class
        and left.witness.profile == right.witness.profile
        and left.witness.flexible == right.witness.flexible
        and left.owners == right.owners
        and left.origin == right.origin
        and left.operation_id == right.operation_id
        and left.provenance_ids == right.provenance_ids
    )


def _negated_entries(
    entries: tuple[tuple[int, int], ...],
) -> tuple[tuple[int, int], ...]:
    return tuple((index, -value) for index, value in entries)


def _normalize_occurrences(
    values: Sequence[RelativeOccurrence],
) -> tuple[
    tuple[RelativeOccurrence, ...] | None,
    tuple[tuple[str, str], ...], tuple[int, ...], tuple[int, ...],
]:
    """Maximally cancel every literal opposite multiplicity.

    A digest-ordered greedy scan is incorrect for a column containing, for
    example, ``a, b, -b``: it can inspect ``a`` first and report a collision
    without ever canceling ``b``.  Here each opposite orbit is counted and
    matched independently.  If unequal multiplicities would leave one of
    several owner/provenance-distinct copies alive, the transaction is blocked
    as owner-ambiguous instead of silently choosing a survivor by hash order.

    The third result contains every obstructed column; the fourth is its
    owner-ambiguous subset.
    """

    by_column: dict[int, list[RelativeOccurrence]] = defaultdict(list)
    for row in values:
        by_column[row.witness.column].append(row)
    output: list[RelativeOccurrence] = []
    canceled: list[tuple[str, str]] = []
    collisions: list[int] = []
    ambiguities: list[int] = []
    for column in sorted(by_column):
        by_orbit: dict[
            tuple[tuple[int, int], ...],
            dict[tuple[tuple[int, int], ...], list[RelativeOccurrence]],
        ] = defaultdict(lambda: defaultdict(list))
        for row in by_column[column]:
            entries = row.witness.entries
            opposite = _negated_entries(entries)
            orbit = min(entries, opposite)
            by_orbit[orbit][entries].append(row)

        survivors: list[RelativeOccurrence] = []
        column_ambiguous = False
        for orbit in sorted(by_orbit):
            opposite = _negated_entries(orbit)
            left = sorted(
                by_orbit[orbit].get(orbit, ()),
                key=_occurrence_semantic_key,
            )
            right = sorted(
                by_orbit[orbit].get(opposite, ()),
                key=_occurrence_semantic_key,
            )
            if len(left) == len(right):
                paired_left, paired_right = left, right
            else:
                majority, minority = (
                    (left, right) if len(left) > len(right) else (right, left)
                )
                surplus = len(majority) - len(minority)
                if minority and not all(
                    _same_survivor_semantics(majority[0], row)
                    for row in majority[1:]
                ):
                    # Pairing the minority would choose which owner/provenance
                    # survives.  Do not manufacture that choice.
                    column_ambiguous = True
                    continue
                survivors.extend(majority[:surplus])
                paired_left = majority[surplus:]
                paired_right = minority
            for first, second in zip(
                paired_left, paired_right, strict=True,
            ):
                canceled.append(tuple(sorted((
                    first.occurrence_id, second.occurrence_id,
                ))))

        if column_ambiguous:
            ambiguities.append(column)
            collisions.append(column)
        elif len(survivors) > 1:
            collisions.append(column)
        elif survivors:
            output.append(survivors[0])
    if collisions:
        return (
            None, tuple(sorted(canceled)), tuple(sorted(set(collisions))),
            tuple(sorted(set(ambiguities))),
        )
    rows = tuple(sorted(output, key=lambda row: (
        row.witness.term_key, full_witness_class_id(row.witness),
        row.instance_ordinal, row.occurrence_id,
    )))
    return rows, tuple(sorted(canceled)), (), ()


@lru_cache(maxsize=1)
def _protected_columns() -> tuple[int, ...]:
    """Columns whose literal witness and owner colour are transaction-local."""

    return tuple(sorted(set(PROTECTED_ANCHOR_COLUMNS) | {PROTECTED_M_COLUMN}))


def _protected_transition_ok(
    before: RelativePostExpansionState,
    after_rows: Sequence[RelativeOccurrence],
) -> tuple[bool, str]:
    before_by_column = {
        row.witness.column: row for row in before.live_occurrences
    }
    after_by_column = {row.witness.column: row for row in after_rows}
    for column in _protected_columns():
        left = before_by_column.get(column)
        if left is None:
            # Synthetic/unit contexts need not materialise the project anchor;
            # a live campaign prefix is separately checked against its source.
            continue
        right = after_by_column.get(column)
        if right is None or (
            left.witness, left.owners
        ) != (right.witness, right.owners):
            return False, (
                "protected_m_owner_changed"
                if column == PROTECTED_M_COLUMN
                else "sealed_anchor_changed"
            )
    return True, "ready"


@dataclass(frozen=True, slots=True)
class RelativeTransitionResult:
    step: CausalStep
    after: RelativePostExpansionState | None
    gauge_adapters: tuple[GaugeAdapter, ...]
    canceled_occurrence_pairs: tuple[tuple[str, str], ...]
    reason: str


def apply_relative_operand(
    state: RelativePostExpansionState, operand: SuffixOperandRow, *,
    step_role: str,
) -> RelativeTransitionResult:
    """Apply one consumer or chart without materialising the formal hole."""

    _require(step_role in {"R1_consumer", "X_chart"},
             "relative operand has an unsupported step role")
    state, resource_before = _resource_context_for(state, operand)
    selected, missing, adapters = _resolve_required(
        state, operand.required_terms,
    )
    operation_id = operand.operation_id
    pre_frontier = state.weight if missing else (
        state.weight - len(selected) + len(operand.produced_terms)
    )
    if missing:
        step = CausalStep.create(
            operation_id=operation_id, step_role=step_role,
            status="blocked", required_terms=operand.required_terms,
            produced_terms=operand.produced_terms, missing_terms=missing,
            consumed_occurrence_ids=(), produced_occurrence_ids=(),
            gauge_adapter_ids=tuple(row.adapter_id for row in adapters),
            resource_before=resource_before, resource_after=None,
            before_state_id=state.state_id, after_state_id=None,
            pre_frontier_weight=pre_frontier, post_live_weight=None,
            collision_columns=(),
        )
        return RelativeTransitionResult(
            step, None, adapters, (), "required_exact_source_absent",
        )

    selected_ids = {row.occurrence_id for _wanted, row in selected}
    remaining = [row for row in state.live_occurrences
                 if row.occurrence_id not in selected_ids]
    owner_union = tuple(sorted({
        owner for _wanted, row in selected for owner in row.owners
    }))
    _require(bool(owner_union), "applied operation has no consumed owners")
    provenance = _provenance_ids(operand, operation_id)
    origin = "X_chart" if step_role == "X_chart" else "R1_consumer"
    produced = []
    working = list(remaining)
    for witness in operand.produced_terms:
        occurrence = RelativeOccurrence.create(
            instance_ordinal=_next_ordinal(working, witness),
            witness=witness, owners=owner_union, origin=origin,
            operation_id=operation_id, provenance_ids=provenance,
        )
        produced.append(occurrence)
        working.append(occurrence)

    formal_class = state.formal_obligation.witness_class_id
    if any(full_witness_class_id(row.witness) == formal_class
           for row in produced):
        step = CausalStep.create(
            operation_id=operation_id, step_role=step_role,
            status="blocked", required_terms=operand.required_terms,
            produced_terms=operand.produced_terms, missing_terms=(),
            consumed_occurrence_ids=tuple(sorted(selected_ids)),
            produced_occurrence_ids=(),
            gauge_adapter_ids=tuple(row.adapter_id for row in adapters),
            resource_before=resource_before, resource_after=None,
            before_state_id=state.state_id, after_state_id=None,
            pre_frontier_weight=pre_frontier, post_live_weight=None,
            collision_columns=(state.formal_obligation.witness.column,),
        )
        return RelativeTransitionResult(
            step, None, adapters, (), "formal_obligation_contamination",
        )

    normalized, canceled, collisions, ambiguities = _normalize_occurrences(
        working,
    )
    if pre_frontier > MAX_PEAK_WEIGHT or normalized is None:
        reason = (
            "ambiguous_owner_cancellation" if ambiguities
            else "positive_expansion_frontier"
            if pre_frontier > MAX_PEAK_WEIGHT
            else "repeated_support_column"
        )
        step = CausalStep.create(
            operation_id=operation_id, step_role=step_role,
            status="blocked", required_terms=operand.required_terms,
            produced_terms=operand.produced_terms, missing_terms=(),
            consumed_occurrence_ids=tuple(sorted(selected_ids)),
            produced_occurrence_ids=tuple(sorted(
                row.occurrence_id for row in produced
            )),
            gauge_adapter_ids=tuple(row.adapter_id for row in adapters),
            resource_before=resource_before, resource_after=None,
            before_state_id=state.state_id, after_state_id=None,
            pre_frontier_weight=pre_frontier, post_live_weight=None,
            collision_columns=collisions,
        )
        return RelativeTransitionResult(step, None, adapters, canceled, reason)

    protected_ok, protected_reason = _protected_transition_ok(state, normalized)
    if not protected_ok:
        step = CausalStep.create(
            operation_id=operation_id, step_role=step_role,
            status="blocked", required_terms=operand.required_terms,
            produced_terms=operand.produced_terms, missing_terms=(),
            consumed_occurrence_ids=tuple(sorted(selected_ids)),
            produced_occurrence_ids=tuple(sorted(
                row.occurrence_id for row in produced
            )),
            gauge_adapter_ids=tuple(row.adapter_id for row in adapters),
            resource_before=resource_before, resource_after=None,
            before_state_id=state.state_id, after_state_id=None,
            pre_frontier_weight=pre_frontier, post_live_weight=None,
            collision_columns=(),
        )
        return RelativeTransitionResult(
            step, None, adapters, canceled, protected_reason,
        )

    resource_after = None
    remaining_resources = state.remaining_resource_ids
    used_resources = state.used_resource_ids
    if step_role == "X_chart":
        assert resource_before is not None
        resource_after = ChartResourceContext.create(
            chart_item_id=resource_before.chart_item_id,
            leaves=resource_before.leaves,
            remaining_resource_ids=(),
            used_resource_ids=resource_before.resource_ids,
            transaction_status="committed",
        )
        remaining_resources = ()
        used_resources = resource_before.resource_ids

    after = RelativePostExpansionState.create(
        arm_id=state.arm_id, source_future_id=state.source_future_id,
        live_occurrences=normalized,
        formal_obligation=state.formal_obligation,
        source_tensor_entries=state.source_tensor_entries,
        conditional_tensor_entries=state.conditional_tensor_entries,
        boundary_entries=state.boundary_entries,
        goal_pairs=state.goal_pairs,
        remaining_resource_ids=remaining_resources,
        used_resource_ids=used_resources,
        path_ids=state.path_ids + (operation_id,),
        step_kinds=state.step_kinds + (
            ("chart" if step_role == "X_chart" else "context"),
        ),
        step_roles=state.step_roles + (step_role,),
        peak_weight=max(state.peak_weight, pre_frontier),
    )
    step = CausalStep.create(
        operation_id=operation_id, step_role=step_role, status="applied",
        required_terms=operand.required_terms,
        produced_terms=operand.produced_terms, missing_terms=(),
        consumed_occurrence_ids=tuple(sorted(selected_ids)),
        produced_occurrence_ids=tuple(sorted(
            row.occurrence_id for row in produced
        )),
        gauge_adapter_ids=tuple(row.adapter_id for row in adapters),
        resource_before=resource_before, resource_after=resource_after,
        before_state_id=state.state_id, after_state_id=after.state_id,
        pre_frontier_weight=pre_frontier,
        post_live_weight=after.weight, collision_columns=(),
    )
    return RelativeTransitionResult(step, after, adapters, canceled, "applied")


def _protected_context_ok(
    state: RelativePostExpansionState, foundation: object,
) -> tuple[bool, str]:
    source = foundation.source_state.view
    if state.source_future_id != source.source_future_id:
        return False, "source_future_changed"
    if state.boundary_entries != source.boundary_entries:
        return False, "open_boundary_changed"
    if state.goal_pairs != source.goal_pairs:
        return False, "goal_partition_changed"
    if not any(
        state.formal_obligation.formal_owner_id in row.owners
        for row in state.live_occurrences
    ):
        return False, "formal_owner_not_visible"
    by_column = {row.witness.column: row for row in state.live_occurrences}
    source_by_column = {row.witness.column: row for row in source.terms}
    m_source = source_by_column.get(PROTECTED_M_COLUMN)
    m_live = by_column.get(PROTECTED_M_COLUMN)
    if m_source is None:
        return False, "protected_m_source_absent"
    if m_live is None or (
        m_live.witness, m_live.owners
    ) != (m_source.witness, m_source.owners):
        return False, "protected_m_owner_changed"
    for column in PROTECTED_ANCHOR_COLUMNS:
        left = source_by_column.get(column)
        right = by_column.get(column)
        if left is None or right is None or (
            left.witness, left.owners
        ) != (right.witness, right.owners):
            return False, "sealed_anchor_changed"
    if REPAIR_COLLISION_COLUMN in by_column:
        return False, "repair_collision_column_live"
    if state.remaining_resource_ids:
        return False, "open_chart_resources"
    return True, "ready"


@dataclass(frozen=True, slots=True)
class ConditionalRepairResult:
    ready: bool
    reason: str
    state: RelativePostExpansionState | None
    missing_terms: tuple[TermWitness, ...]
    gauge_adapters: tuple[GaugeAdapter, ...]
    result_id: str


@dataclass(frozen=True, slots=True)
class AtomicVariantArmResult:
    """One independently retained atomic-variant applicability result."""

    variant_id: str
    status: str
    reason: str
    before: RelativePostExpansionState
    seam_state: RelativePostExpansionState
    after: RelativePostExpansionState | None
    missing_terms: tuple[TermWitness, ...]
    gauge_adapters: tuple[GaugeAdapter, ...]
    consumed_occurrence_ids: tuple[str, ...]
    produced_occurrence_ids: tuple[str, ...]
    canceled_occurrence_pairs: tuple[tuple[str, str], ...]
    pre_frontier_weight: int
    collision_columns: tuple[int, ...]
    cooutput_fates: tuple[CooutputFate, ...]
    repair: ConditionalRepairResult | None
    result_id: str


@dataclass(frozen=True, slots=True)
class OrderedArmReplay:
    """Detailed ordered replay retaining the state at its first seam."""

    attempt: PairModeAttempt
    before: RelativePostExpansionState
    seam_state: RelativePostExpansionState
    transitions: tuple[RelativeTransitionResult, ...]
    repair: ConditionalRepairResult | None


@dataclass(frozen=True, slots=True)
class AtomicSlotArmReplay:
    """One of 84 atomic trials plus every nested variant result."""

    attempt: PairModeAttempt
    before: RelativePostExpansionState
    variants: tuple[AtomicVariantArmResult, ...]


def conditional_repair_preflight(
    state: RelativePostExpansionState, foundation: object,
) -> ConditionalRepairResult:
    """Symbolically replay fixed repair without publishing a coordinate state."""

    repair_source = foundation.operation_by_id[foundation.repair_operation_id]
    repair = literal_context_operation(repair_source)
    selected, missing, adapters = _resolve_required(state, repair.required_terms)
    context_ok, context_reason = _protected_context_ok(state, foundation)
    after = None
    ready = False
    reason = (
        "repair_required_exact_source_absent" if missing else
        context_reason if not context_ok else "ready"
    )
    selected_ids: set[str] = set()
    produced_occurrences: list[RelativeOccurrence] = []
    canceled: tuple[tuple[str, str], ...] = ()
    pre_frontier = state.weight
    if not missing and context_ok:
        selected_ids = {
            row.occurrence_id for _wanted, row in selected
        }
        owners = tuple(sorted({
            owner for _wanted, row in selected for owner in row.owners
        }))
        if not owners:
            reason = "repair_ownerless_input"
        else:
            working = [
                row for row in state.live_occurrences
                if row.occurrence_id not in selected_ids
            ]
            provenance = _provenance_ids(repair_source, repair.operation_id)
            for witness in repair.produced_terms:
                occurrence = RelativeOccurrence.create(
                    instance_ordinal=_next_ordinal(working, witness),
                    witness=witness, owners=owners, origin="fixed_repair",
                    operation_id=repair.operation_id,
                    provenance_ids=provenance,
                )
                produced_occurrences.append(occurrence)
                working.append(occurrence)
            pre_frontier = (
                state.weight - len(selected_ids) + len(produced_occurrences)
            )
            formal_class = state.formal_obligation.witness_class_id
            if any(full_witness_class_id(row.witness) == formal_class
                   for row in produced_occurrences):
                reason = "formal_obligation_contamination"
            elif pre_frontier > MAX_PEAK_WEIGHT:
                reason = "positive_expansion_frontier"
            else:
                normalized, canceled, collisions, ambiguities = \
                    _normalize_occurrences(working)
                if normalized is None:
                    marker = (
                        "ambiguous_owner_cancellation"
                        if ambiguities else "repeated_support_column"
                    )
                    reason = marker + ":" + ",".join(
                        str(row) for row in collisions
                    )
                else:
                    protected_ok, protected_reason = _protected_transition_ok(
                        state, normalized,
                    )
                    if not protected_ok:
                        reason = protected_reason
                    elif not any(
                        state.formal_obligation.formal_owner_id in row.owners
                        for row in normalized
                    ):
                        reason = "formal_owner_not_visible"
                    elif term_sum(tuple(row.witness for row in normalized)) \
                            != state.conditional_tensor_entries:
                        reason = "repair_symbolic_replay_changed_tensor"
                    else:
                        ready = True
                        reason = "ready"
                        after = RelativePostExpansionState.create(
                            arm_id=state.arm_id,
                            source_future_id=state.source_future_id,
                            live_occurrences=normalized,
                            formal_obligation=state.formal_obligation,
                            source_tensor_entries=state.source_tensor_entries,
                            conditional_tensor_entries=state.conditional_tensor_entries,
                            boundary_entries=state.boundary_entries,
                            goal_pairs=state.goal_pairs,
                            remaining_resource_ids=state.remaining_resource_ids,
                            used_resource_ids=state.used_resource_ids,
                            path_ids=state.path_ids + (repair.operation_id,),
                            step_kinds=state.step_kinds + ("preflight",),
                            step_roles=state.step_roles + (
                                "conditional_repair_preflight",
                            ),
                            peak_weight=max(state.peak_weight, pre_frontier),
                        )
    payload = {
        "schema": "plan24_conditional_repair_result_v1",
        "before_state_id": state.state_id,
        "repair_operation_id": repair.operation_id,
        "ready": ready,
        "reason": reason,
        "after_state_id": None if after is None else after.state_id,
        "missing_witness_ids": [row.term_sha256 for row in missing],
        "gauge_adapter_ids": [row.adapter_id for row in adapters],
        "selected_occurrence_ids": sorted(selected_ids),
        "produced_occurrence_ids": sorted(
            row.occurrence_id for row in produced_occurrences
        ),
        "canceled_occurrence_pairs": [list(row) for row in canceled],
        "pre_frontier_weight": pre_frontier,
        "exact_729_replay": term_sum(repair.required_terms)
        == term_sum(repair.produced_terms),
    }
    return ConditionalRepairResult(
        ready, reason, after, missing, adapters, stable_digest(payload),
    )


def _not_reached_step(
    state: RelativePostExpansionState, operand: SuffixOperandRow,
    step_role: str,
) -> CausalStep:
    resource = operand.chart_resources if step_role == "X_chart" else None
    return CausalStep.create(
        operation_id=operand.operation_id, step_role=step_role,
        status="not_reached", required_terms=operand.required_terms,
        produced_terms=operand.produced_terms, missing_terms=(),
        consumed_occurrence_ids=(), produced_occurrence_ids=(),
        gauge_adapter_ids=(), resource_before=resource, resource_after=None,
        before_state_id=state.state_id, after_state_id=None,
        pre_frontier_weight=state.weight, post_live_weight=None,
        collision_columns=(),
    )


def _cooutput_fates(
    prefix: RelativePostExpansionState,
    terminal: RelativePostExpansionState,
    *,
    consumed_occurrence_ids: Sequence[str] = (),
    canceled_occurrence_pairs: Sequence[tuple[str, str]] = (),
    required_terms: Sequence[TermWitness] = (),
    collision_columns: Sequence[int] = (),
    owner_resource_blocked_occurrence_ids: Sequence[str] = (),
) -> tuple[CooutputFate, ...]:
    """Explain each arm cooutput without conflating stages and terminal fate."""

    consumed = set(consumed_occurrence_ids)
    canceled = {row for pair in canceled_occurrence_pairs for row in pair}
    terminal_ids = {row.occurrence_id for row in terminal.live_occurrences}
    required_classes = {
        full_witness_class_id(row) for row in required_terms
    }
    collisions = set(collision_columns)
    owner_resource_blocked = set(owner_resource_blocked_occurrence_ids)
    rows = []
    for occurrence in prefix.live_occurrences:
        if occurrence.origin != "arm_cooutput":
            continue
        roles = ["available_companion"]
        if full_witness_class_id(occurrence.witness) in required_classes:
            roles.append("catalyst")
        if occurrence.occurrence_id in consumed:
            roles.append("consumed_input")
        if occurrence.occurrence_id in canceled:
            roles.append("internal_cancellation_partner")
        if occurrence.witness.column in collisions:
            roles.append("transient_collision")
        if occurrence.occurrence_id in owner_resource_blocked:
            roles.append("owner_resource_obstruction")
        if occurrence.occurrence_id in terminal_ids and len(roles) == 1:
            roles.append("untouched")
        if occurrence.occurrence_id in canceled:
            disposition = "canceled"
        elif (occurrence.witness.column in collisions
              or occurrence.occurrence_id in owner_resource_blocked):
            disposition = "blocks"
        elif occurrence.occurrence_id in consumed:
            disposition = "consumed"
        else:
            disposition = "survives"
        rows.append(CooutputFate.create(
            occurrence_id=occurrence.occurrence_id,
            stage_roles=tuple(dict.fromkeys(roles)),
            terminal_disposition=disposition,
        ))
    return tuple(sorted(rows, key=lambda row: row.fate_id))


def _validate_prefix_admissibility(
    state: RelativePostExpansionState,
    admissibility: PrefixAdmissibility,
    foundation: object,
    *, adjudicated_prefix: RelativePostExpansionState | None = None,
    require_admissible: bool,
) -> None:
    """Rebuild the protected shelves behind one immutable prefix judgment."""

    prefix = state if adjudicated_prefix is None else adjudicated_prefix
    protected = set(PROTECTED_ANCHOR_COLUMNS) | {PROTECTED_M_COLUMN}

    def bindings(rows: Sequence[object]) -> tuple[
        tuple[TermWitness, tuple[str, ...]], ...
    ]:
        selected = tuple(sorted((
            (row.witness, tuple(row.owners)) for row in rows
            if row.witness.column in protected
        ), key=lambda item: item[0].column))
        _require(
            len({witness.column for witness, _owners in selected})
            == len(selected),
            "protected shelf contains a repeated support column",
        )
        return selected

    source_rows = tuple(foundation.source_state.view.terms)
    source_bindings = bindings(source_rows)
    post_bindings = bindings(prefix.live_occurrences)
    state_bindings = bindings(state.live_occurrences)
    _require(
        type(admissibility) is PrefixAdmissibility
        and admissibility.arm_id == prefix.arm_id == state.arm_id
        and admissibility.prefix_state_id == prefix.state_id
        and admissibility.entrance_operation_id
        == prefix.formal_obligation.entrance_operation_id
        and admissibility.source_protected_bindings == source_bindings
        and admissibility.post_protected_bindings == post_bindings
        and state_bindings == post_bindings
        and (not require_admissible
             or admissibility.status == "admissible"),
        "prefix admissibility was forged, rebound, or changed in context",
    )


def prefix_context_block_attempt(
    prefix: RelativePostExpansionState,
    admissibility: PrefixAdmissibility,
    chart: SuffixOperandRow,
    *, pair_id: str, mode: str,
    common_trace_id: str | None = None,
    atomic_slot: AtomicPairSlot | None = None,
    foundation: object,
) -> PairModeAttempt:
    """Materialize one logical route stopped before any pair operation."""

    _validate_prefix_admissibility(
        prefix, admissibility, foundation, require_admissible=False,
    )
    _require(
        admissibility.status == "context_blocked"
        and admissibility.reason == "protected_m_consumed_by_entrance"
        and admissibility.changed_protected_columns == (PROTECTED_M_COLUMN,)
        and mode in {"R_then_X", "X_then_R", "atomic"},
        "prefix block is not bound to the exact protected-m delta",
    )
    if mode == "atomic":
        _require(
            atomic_slot is not None and atomic_slot.pair_id == pair_id
            and common_trace_id is None,
            "atomic prefix block lost its frozen slot",
        )
        slot_id = atomic_slot.slot_id
        variant_ids = tuple(sorted(
            row.variant_id for row in atomic_slot.variants
        ))
        trace_id = None
    else:
        _require(
            atomic_slot is None and common_trace_id is not None,
            "ordered prefix block lost its common trace",
        )
        slot_id = None
        variant_ids = ()
        trace_id = common_trace_id
    return PairModeAttempt.create(
        pair_id=pair_id,
        arm_id=prefix.arm_id,
        prefix_admissibility_id=admissibility.admissibility_id,
        mode=mode,
        before_state_id=prefix.state_id,
        after_state_id=None,
        formal_obligation_id=prefix.formal_obligation.obligation_id,
        common_trace_id=trace_id,
        atomic_slot_id=slot_id,
        atomic_variant_ids=variant_ids,
        step_ids=(),
        missing_terms=(),
        extra_terms=(),
        cancellation_edge_ids=(),
        gauge_adapter_ids=(),
        resource_before_id=None,
        resource_after_id=None,
        cooutput_fates=_cooutput_fates(prefix, prefix),
        failed_stage="prefix_context_admissibility",
        collision_columns=(),
        pre_frontier_weight=prefix.peak_weight,
        reduced_live_weight=prefix.weight,
        status="context_obstruction",
        conditional_repair_ready=False,
        exact_729_replay=(
            term_sum(tuple(row.witness for row in prefix.live_occurrences))
            == prefix.conditional_tensor_entries
        ),
        inverse_control=False,
    )


def replay_ordered_arm_detail(
    prefix: RelativePostExpansionState, consumer: SuffixOperandRow,
    chart: SuffixOperandRow, *, order: str, pair_id: str,
    common_trace_id: str, prefix_admissibility: PrefixAdmissibility,
    foundation: object,
    admissibility_prefix: RelativePostExpansionState | None = None,
) -> OrderedArmReplay:
    """Replay an ordered arm while retaining its exact first-failure state."""

    _validate_prefix_admissibility(
        prefix, prefix_admissibility, foundation,
        adjudicated_prefix=admissibility_prefix,
        require_admissible=True,
    )
    _require(order in {"R_then_X", "X_then_R"}, "unknown causal order")
    prefix = attach_chart_resources(prefix, chart)
    sequence = (
        ((consumer, "R1_consumer"), (chart, "X_chart"))
        if order == "R_then_X"
        else ((chart, "X_chart"), (consumer, "R1_consumer"))
    )
    current = prefix
    transitions: list[RelativeTransitionResult] = []
    failed_stage = None
    missing: tuple[TermWitness, ...] = ()
    collisions: tuple[int, ...] = ()
    for index, (operand, role) in enumerate(sequence):
        result = apply_relative_operand(current, operand, step_role=role)
        transitions.append(result)
        if result.after is None:
            failed_stage = role
            missing = result.step.missing_terms
            collisions = result.step.collision_columns
            for later_operand, later_role in sequence[index + 1:]:
                transitions.append(_transition_not_reached(
                    current, later_operand, later_role,
                ))
            break
        current = result.after

    repair = None
    if failed_stage is None:
        forbidden_classes = {
            consumer.distinguished_required_class_id,
            chart.distinguished_required_class_id,
        }
        if any(full_witness_class_id(row.witness) in forbidden_classes
               for row in current.live_occurrences):
            failed_stage = "pair_interface_clearance"
        else:
            repair = conditional_repair_preflight(current, foundation)
            if not repair.ready:
                failed_stage = "conditional_repair_preflight"
                missing = repair.missing_terms

    consumed_ids = tuple(sorted({
        occurrence_id for result in transitions
        if result.after is not None
        for occurrence_id in result.step.consumed_occurrence_ids
    }))
    canceled_pairs = tuple(sorted({
        pair for result in transitions
        if result.after is not None
        for pair in result.canceled_occurrence_pairs
    }))
    required = tuple(
        witness for result in transitions
        if result.step.status != "not_reached"
        for witness in result.step.required_terms
    )
    fates = _cooutput_fates(
        prefix, current, consumed_occurrence_ids=consumed_ids,
        canceled_occurrence_pairs=canceled_pairs,
        required_terms=required, collision_columns=collisions,
    )
    success = repair is not None and repair.ready
    after_id = repair.state.state_id if success and repair.state else None
    adapter_ids = tuple(sorted({
        adapter.adapter_id for result in transitions
        if type(result) is RelativeTransitionResult
        for adapter in result.gauge_adapters
    }))
    attempt = PairModeAttempt.create(
        pair_id=pair_id, arm_id=prefix.arm_id,
        prefix_admissibility_id=prefix_admissibility.admissibility_id,
        mode=order,
        before_state_id=prefix.state_id, after_state_id=after_id,
        formal_obligation_id=prefix.formal_obligation.obligation_id,
        common_trace_id=common_trace_id, atomic_slot_id=None,
        atomic_variant_ids=(),
        step_ids=tuple(sorted(row.step.step_id for row in transitions
                              if type(row) is RelativeTransitionResult)),
        missing_terms=missing, extra_terms=(),
        # Ordered common-trace cancellation edges remain on the trace record;
        # live opposite-occurrence cancellations are retained by each
        # transition result and are not mislabeled as graph-edge IDs here.
        cancellation_edge_ids=(),
        gauge_adapter_ids=adapter_ids,
        resource_before_id=(
            None if chart.chart_resources is None
            else chart.chart_resources.resource_context_id
        ),
        resource_after_id=(
            None if chart.chart_resources is None else next((
                result.step.resource_after.resource_context_id
                for result in transitions
                if type(result) is RelativeTransitionResult
                and result.step.resource_after is not None
            ), None)
        ),
        cooutput_fates=fates, failed_stage=failed_stage,
        collision_columns=collisions,
        pre_frontier_weight=max(
            [prefix.peak_weight] + [
                row.step.pre_frontier_weight for row in transitions
                if type(row) is RelativeTransitionResult
            ]
        ),
        reduced_live_weight=current.weight,
        status="conditional_suffix" if success else (
            "context_obstruction" if not missing else "blocked"
        ),
        conditional_repair_ready=success, exact_729_replay=True,
        inverse_control=False,
    )
    return OrderedArmReplay(
        attempt=attempt, before=prefix, seam_state=current,
        transitions=tuple(transitions), repair=repair,
    )


def replay_ordered_arm(
    prefix: RelativePostExpansionState, consumer: SuffixOperandRow,
    chart: SuffixOperandRow, *, order: str, pair_id: str,
    common_trace_id: str, prefix_admissibility: PrefixAdmissibility,
    foundation: object,
    admissibility_prefix: RelativePostExpansionState | None = None,
) -> PairModeAttempt:
    """Compatibility wrapper returning the 168-row attempt ledger."""

    return replay_ordered_arm_detail(
        prefix, consumer, chart, order=order, pair_id=pair_id,
        common_trace_id=common_trace_id,
        prefix_admissibility=prefix_admissibility,
        foundation=foundation, admissibility_prefix=admissibility_prefix,
    ).attempt


def _transition_not_reached(
    state: RelativePostExpansionState, operand: SuffixOperandRow,
    role: str,
) -> RelativeTransitionResult:
    return RelativeTransitionResult(
        _not_reached_step(state, operand, role), None, (), (), "not_reached",
    )


def _atomic_result(
    *, variant: AtomicVariant, status: str, reason: str,
    before: RelativePostExpansionState,
    seam_state: RelativePostExpansionState,
    after: RelativePostExpansionState | None,
    missing_terms: Sequence[TermWitness],
    gauge_adapters: Sequence[GaugeAdapter],
    consumed_occurrence_ids: Sequence[str],
    produced_occurrence_ids: Sequence[str],
    canceled_occurrence_pairs: Sequence[tuple[str, str]],
    pre_frontier_weight: int, collision_columns: Sequence[int],
    cooutput_fates: Sequence[CooutputFate],
    repair: ConditionalRepairResult | None,
) -> AtomicVariantArmResult:
    missing = _canonical_witnesses(missing_terms)
    adapters = tuple(sorted(gauge_adapters, key=lambda row: row.adapter_id))
    consumed = tuple(sorted(set(consumed_occurrence_ids)))
    produced = tuple(sorted(set(produced_occurrence_ids)))
    canceled = tuple(sorted(set(tuple(sorted(row))
                                for row in canceled_occurrence_pairs)))
    collisions = tuple(sorted(set(collision_columns)))
    fates = tuple(sorted(cooutput_fates, key=lambda row: row.fate_id))
    payload = {
        "schema": "plan24_atomic_variant_arm_result_v1",
        "variant_id": variant.variant_id,
        "status": status, "reason": reason,
        "before_state_id": before.state_id,
        "seam_state_id": seam_state.state_id,
        "after_state_id": None if after is None else after.state_id,
        "missing_witness_ids": [row.term_sha256 for row in missing],
        "gauge_adapter_ids": [row.adapter_id for row in adapters],
        "consumed_occurrence_ids": list(consumed),
        "produced_occurrence_ids": list(produced),
        "canceled_occurrence_pairs": [list(row) for row in canceled],
        "pre_frontier_weight": pre_frontier_weight,
        "collision_columns": list(collisions),
        "cooutput_fate_ids": [row.fate_id for row in fates],
        "repair_result_id": None if repair is None else repair.result_id,
    }
    return AtomicVariantArmResult(
        variant_id=variant.variant_id, status=status, reason=reason,
        before=before, seam_state=seam_state, after=after,
        missing_terms=missing, gauge_adapters=adapters,
        consumed_occurrence_ids=consumed,
        produced_occurrence_ids=produced,
        canceled_occurrence_pairs=canceled,
        pre_frontier_weight=pre_frontier_weight,
        collision_columns=collisions, cooutput_fates=fates, repair=repair,
        result_id=stable_digest(payload),
    )


def apply_atomic_variant(
    state: RelativePostExpansionState, variant: AtomicVariant, *,
    foundation: object, forbidden_live_class_ids: Sequence[str],
) -> AtomicVariantArmResult:
    """Apply one atomic cancellation/owner/resource realization literally."""

    resource_before = variant.resource_before
    resource_after = variant.resource_after
    _require(resource_before is not None and resource_after is not None,
             "atomic variant lost its chart resource transaction")
    _require(
        state.remaining_resource_ids == resource_before.resource_ids
        and not state.used_resource_ids
        and resource_before.transaction_status == "available"
        and resource_after.transaction_status == "committed",
        "atomic variant was not given its untouched chart resources",
    )
    internal_adapters = tuple(
        edge.gauge_adapter for edge in variant.cancellation_edges
        if edge.gauge_adapter is not None
    )
    if variant.status == "obstructed":
        fates = _cooutput_fates(
            state, state, required_terms=variant.external_required_terms,
        )
        return _atomic_result(
            variant=variant, status="context_obstruction",
            reason="atomic_structure:" + ",".join(variant.obstruction_reasons),
            before=state, seam_state=state, after=None, missing_terms=(),
            gauge_adapters=internal_adapters,
            consumed_occurrence_ids=(), produced_occurrence_ids=(),
            canceled_occurrence_pairs=(),
            pre_frontier_weight=max(
                state.weight, variant.pre_normalization_frontier,
            ),
            collision_columns=(), cooutput_fates=fates, repair=None,
        )

    selected, missing, seam_adapters = _resolve_required(
        state, variant.external_required_terms,
    )
    all_adapters = tuple(sorted(
        internal_adapters + seam_adapters, key=lambda row: row.adapter_id,
    ))
    if missing:
        fates = _cooutput_fates(
            state, state, required_terms=variant.external_required_terms,
        )
        return _atomic_result(
            variant=variant, status="blocked",
            reason="atomic_required_exact_source_absent",
            before=state, seam_state=state, after=None,
            missing_terms=missing, gauge_adapters=all_adapters,
            consumed_occurrence_ids=(), produced_occurrence_ids=(),
            canceled_occurrence_pairs=(), pre_frontier_weight=state.weight,
            collision_columns=(), cooutput_fates=fates, repair=None,
        )

    endpoint_by_id = {row.endpoint_id: row for row in variant.endpoints}
    selected_pending = list(selected)
    selected_by_endpoint: dict[str, RelativeOccurrence] = {}
    for endpoint_id in variant.external_required_endpoint_ids:
        wanted = endpoint_by_id[endpoint_id].witness
        index = next((
            position for position, (required, _actual)
            in enumerate(selected_pending) if required == wanted
        ), None)
        _require(index is not None,
                 "atomic endpoint lost its selected live occurrence")
        _required, actual = selected_pending.pop(index)
        selected_by_endpoint[endpoint_id] = actual
    _require(not selected_pending,
             "atomic selection has an unbound external input")

    output_owners: dict[str, tuple[str, ...]] = {}
    for component in variant.owner_components:
        input_ids = tuple(
            endpoint_id for endpoint_id, _owners
            in component.input_owner_bindings
        )
        reachable = tuple(sorted({
            owner for endpoint_id in input_ids
            for owner in selected_by_endpoint[endpoint_id].owners
        }))
        for endpoint_id, _placeholder in component.output_owner_bindings:
            output_owners[endpoint_id] = reachable
    ownerless = tuple(
        endpoint_id for endpoint_id in variant.external_produced_endpoint_ids
        if not output_owners.get(endpoint_id)
    )
    if ownerless:
        fates = _cooutput_fates(
            state, state, required_terms=variant.external_required_terms,
            owner_resource_blocked_occurrence_ids=tuple(
                row.occurrence_id for row in selected_by_endpoint.values()
            ),
        )
        return _atomic_result(
            variant=variant, status="context_obstruction",
            reason="atomic_ownerless_external_output_component",
            before=state, seam_state=state, after=None, missing_terms=(),
            gauge_adapters=all_adapters,
            consumed_occurrence_ids=(), produced_occurrence_ids=(),
            canceled_occurrence_pairs=(), pre_frontier_weight=state.weight,
            collision_columns=(), cooutput_fates=fates, repair=None,
        )

    selected_ids = {
        row.occurrence_id for row in selected_by_endpoint.values()
    }
    working = [row for row in state.live_occurrences
               if row.occurrence_id not in selected_ids]
    provenance = tuple(sorted({
        variant.variant_id, variant.pair_id,
        *(row.operation_id for row in variant.endpoints),
    }))
    produced_occurrences = []
    for endpoint_id in variant.external_produced_endpoint_ids:
        endpoint = endpoint_by_id[endpoint_id]
        occurrence = RelativeOccurrence.create(
            instance_ordinal=_next_ordinal(working, endpoint.witness),
            witness=endpoint.witness, owners=output_owners[endpoint_id],
            origin="atomic_R1_X", operation_id=variant.variant_id,
            provenance_ids=provenance,
        )
        produced_occurrences.append(occurrence)
        working.append(occurrence)
    pre_frontier = (
        state.weight - len(selected_ids) + len(produced_occurrences)
    )
    formal_class = state.formal_obligation.witness_class_id
    if any(full_witness_class_id(row.witness) == formal_class
           for row in produced_occurrences):
        fates = _cooutput_fates(
            state, state, required_terms=variant.external_required_terms,
        )
        return _atomic_result(
            variant=variant, status="context_obstruction",
            reason="formal_obligation_contamination", before=state,
            seam_state=state, after=None, missing_terms=(),
            gauge_adapters=all_adapters,
            consumed_occurrence_ids=tuple(selected_ids),
            produced_occurrence_ids=tuple(
                row.occurrence_id for row in produced_occurrences
            ),
            canceled_occurrence_pairs=(),
            pre_frontier_weight=pre_frontier,
            collision_columns=(state.formal_obligation.witness.column,),
            cooutput_fates=fates, repair=None,
        )

    normalized, canceled, collisions, ambiguities = _normalize_occurrences(
        working,
    )
    if pre_frontier > MAX_PEAK_WEIGHT or normalized is None:
        reason = (
            "ambiguous_owner_cancellation" if ambiguities
            else "positive_expansion_frontier"
            if pre_frontier > MAX_PEAK_WEIGHT
            else "repeated_support_column"
        )
        fates = _cooutput_fates(
            state, state, required_terms=variant.external_required_terms,
            collision_columns=collisions,
        )
        return _atomic_result(
            variant=variant, status="context_obstruction", reason=reason,
            before=state, seam_state=state, after=None, missing_terms=(),
            gauge_adapters=all_adapters,
            consumed_occurrence_ids=tuple(selected_ids),
            produced_occurrence_ids=tuple(
                row.occurrence_id for row in produced_occurrences
            ),
            canceled_occurrence_pairs=canceled,
            pre_frontier_weight=pre_frontier,
            collision_columns=collisions, cooutput_fates=fates, repair=None,
        )

    protected_ok, protected_reason = _protected_transition_ok(state, normalized)
    if not protected_ok:
        fates = _cooutput_fates(
            state, state, required_terms=variant.external_required_terms,
        )
        return _atomic_result(
            variant=variant, status="context_obstruction",
            reason=protected_reason, before=state, seam_state=state,
            after=None, missing_terms=(), gauge_adapters=all_adapters,
            consumed_occurrence_ids=tuple(selected_ids),
            produced_occurrence_ids=tuple(
                row.occurrence_id for row in produced_occurrences
            ),
            canceled_occurrence_pairs=canceled,
            pre_frontier_weight=pre_frontier, collision_columns=(),
            cooutput_fates=fates, repair=None,
        )

    applied = RelativePostExpansionState.create(
        arm_id=state.arm_id, source_future_id=state.source_future_id,
        live_occurrences=normalized,
        formal_obligation=state.formal_obligation,
        source_tensor_entries=state.source_tensor_entries,
        conditional_tensor_entries=state.conditional_tensor_entries,
        boundary_entries=state.boundary_entries,
        goal_pairs=state.goal_pairs,
        remaining_resource_ids=(),
        used_resource_ids=resource_after.resource_ids,
        path_ids=state.path_ids + (variant.variant_id,),
        step_kinds=state.step_kinds + ("context",),
        step_roles=state.step_roles + ("atomic_R1_X",),
        peak_weight=max(state.peak_weight, pre_frontier),
    )
    forbidden_live = set(forbidden_live_class_ids)
    if forbidden_live and any(
        full_witness_class_id(row.witness) in forbidden_live
        for row in applied.live_occurrences
    ):
        fates = _cooutput_fates(
            state, applied, consumed_occurrence_ids=tuple(selected_ids),
            canceled_occurrence_pairs=canceled,
            required_terms=variant.external_required_terms,
        )
        return _atomic_result(
            variant=variant, status="context_obstruction",
            reason="unconsumed_pair_prerequisite", before=state,
            seam_state=applied, after=None, missing_terms=(),
            gauge_adapters=all_adapters,
            consumed_occurrence_ids=tuple(selected_ids),
            produced_occurrence_ids=tuple(
                row.occurrence_id for row in produced_occurrences
            ),
            canceled_occurrence_pairs=canceled,
            pre_frontier_weight=max(pre_frontier, applied.peak_weight),
            collision_columns=(), cooutput_fates=fates, repair=None,
        )
    repair = conditional_repair_preflight(applied, foundation)
    success = repair.ready and repair.state is not None
    reason = "conditional_suffix" if success else repair.reason
    status = (
        "conditional_suffix" if success else
        "blocked" if repair.missing_terms else "context_obstruction"
    )
    fates = _cooutput_fates(
        state, applied, consumed_occurrence_ids=tuple(selected_ids),
        canceled_occurrence_pairs=canceled,
        required_terms=variant.external_required_terms,
    )
    return _atomic_result(
        variant=variant, status=status, reason=reason,
        before=state, seam_state=applied,
        after=repair.state if success else None,
        missing_terms=repair.missing_terms,
        gauge_adapters=all_adapters,
        consumed_occurrence_ids=tuple(selected_ids),
        produced_occurrence_ids=tuple(
            row.occurrence_id for row in produced_occurrences
        ),
        canceled_occurrence_pairs=canceled,
        pre_frontier_weight=max(pre_frontier, applied.peak_weight),
        collision_columns=(), cooutput_fates=fates, repair=repair,
    )


def _merge_atomic_fates(
    results: Sequence[AtomicVariantArmResult],
) -> tuple[CooutputFate, ...]:
    by_occurrence: dict[str, list[CooutputFate]] = defaultdict(list)
    for result in results:
        for fate in result.cooutput_fates:
            by_occurrence[fate.occurrence_id].append(fate)
    role_order = (
        "available_companion", "consumed_input", "catalyst",
        "internal_cancellation_partner", "transient_collision",
        "owner_resource_obstruction", "untouched",
    )
    rows = []
    for occurrence_id, fates in sorted(by_occurrence.items()):
        roles = tuple(role for role in role_order if any(
            role in fate.stage_roles for fate in fates
        ))
        dispositions = {fate.terminal_disposition for fate in fates}
        disposition = (
            next(iter(dispositions)) if len(dispositions) == 1 else "blocks"
        )
        rows.append(CooutputFate.create(
            occurrence_id=occurrence_id, stage_roles=roles,
            terminal_disposition=disposition,
        ))
    return tuple(sorted(rows, key=lambda row: row.fate_id))


def replay_atomic_arm(
    prefix: RelativePostExpansionState, slot: AtomicPairSlot,
    chart: SuffixOperandRow, *, pair_id: str,
    prefix_admissibility: PrefixAdmissibility, foundation: object,
) -> AtomicSlotArmReplay:
    """Replay every nested variant of one of the 84 atomic arm trials."""

    _validate_prefix_admissibility(
        prefix, prefix_admissibility, foundation,
        require_admissible=True,
    )
    _require(slot.pair_id == pair_id and slot.chart_row_id == chart.row_id,
             "atomic arm was paired with the wrong chart or cell")
    before = attach_chart_resources(prefix, chart)
    x_class = chart.distinguished_required_class_id
    expansion_classes = {
        full_witness_class_id(row.witness)
        for row in before.live_occurrences if row.origin == "A_expansion"
    }
    consumer_input_classes = {
        full_witness_class_id(row.witness) for variant in slot.variants
        for row in variant.endpoints
        if row.operation_role == "consumer" and row.side == "required"
    }
    r1_candidates = (expansion_classes & consumer_input_classes) - {x_class}
    _require(len(r1_candidates) == 1,
             "atomic slot has no unique expansion-facing R1 input")
    forbidden_classes = (x_class, next(iter(r1_candidates)))
    results = tuple(
        apply_atomic_variant(
            before, variant, foundation=foundation,
            forbidden_live_class_ids=forbidden_classes,
        )
        for variant in slot.variants
    )
    _require(results, "atomic arm lost its frozen variant ledger")
    successes = tuple(
        row for row in results if row.status == "conditional_suffix"
    )
    successful_state_ids = {
        row.after.state_id for row in successes if row.after is not None
    }
    divergent_success = len(successful_state_ids) > 1
    if successes and not divergent_success:
        status = "conditional_suffix"
        failed_stage = None
        missing: tuple[TermWitness, ...] = ()
        after_state_id = next(iter(successful_state_ids))
        repair_ready = True
        reduced_weight = successes[0].after.weight  # all share this state ID
    else:
        missing_counters = [Counter(
            row.term_sha256 for row in result.missing_terms
        ) for result in results]
        maximum = Counter()
        for counts in missing_counters:
            for witness_id, count in counts.items():
                maximum[witness_id] = max(maximum[witness_id], count)
        missing_rows = []
        available = defaultdict(list)
        for witness in slot.external_required_terms:
            available[witness.term_sha256].append(witness)
        for result in results:
            for witness in result.missing_terms:
                available[witness.term_sha256].append(witness)
        for witness_id, count in sorted(maximum.items()):
            _require(len(available[witness_id]) >= count,
                     "atomic summary lost a missing witness representative")
            missing_rows.extend(available[witness_id][:count])
        missing = _canonical_witnesses(missing_rows)
        status = "blocked" if missing else "context_obstruction"
        failed_stage = (
            "atomic_variant_divergence" if divergent_success else
            "conditional_repair_preflight" if all(
                row.repair is not None for row in results
            ) else "atomic_R1_X"
        )
        after_state_id = None
        repair_ready = False
        reduced_weight = max(row.seam_state.weight for row in results)
    adapter_ids = tuple(sorted({
        adapter.adapter_id for result in results
        for adapter in result.gauge_adapters
    }))
    cancellation_edge_ids = tuple(sorted({
        edge.edge_id for variant in slot.variants
        for edge in variant.cancellation_edges
    }))
    collisions = tuple(sorted({
        column for result in results for column in result.collision_columns
    }))
    resource_before = slot.variants[0].resource_before
    resource_after = slot.variants[0].resource_after
    _require(resource_before is not None and resource_after is not None,
             "atomic slot lost its chart transaction")
    attempt = PairModeAttempt.create(
        pair_id=pair_id, arm_id=before.arm_id,
        prefix_admissibility_id=prefix_admissibility.admissibility_id,
        mode="atomic",
        before_state_id=before.state_id, after_state_id=after_state_id,
        formal_obligation_id=before.formal_obligation.obligation_id,
        common_trace_id=None, atomic_slot_id=slot.slot_id,
        atomic_variant_ids=tuple(
            sorted(variant.variant_id for variant in slot.variants)
        ),
        step_ids=(), missing_terms=missing, extra_terms=(),
        cancellation_edge_ids=cancellation_edge_ids,
        gauge_adapter_ids=adapter_ids,
        resource_before_id=resource_before.resource_context_id,
        resource_after_id=(
            resource_after.resource_context_id if any(
                result.seam_state.used_resource_ids
                == resource_after.resource_ids
                for result in results
            ) else None
        ),
        cooutput_fates=_merge_atomic_fates(results),
        failed_stage=failed_stage, collision_columns=collisions,
        pre_frontier_weight=max(
            row.pre_frontier_weight for row in results
        ),
        reduced_live_weight=reduced_weight, status=status,
        conditional_repair_ready=repair_ready,
        exact_729_replay=all(
            variant.exact_729_replay for variant in slot.variants
        ),
        inverse_control=False,
    )
    return AtomicSlotArmReplay(
        attempt=attempt, before=before, variants=results,
    )


def replay_inverse_control(
    prefix: RelativePostExpansionState,
    inverse: SuffixOperandRow,
    chart: SuffixOperandRow,
    descriptor: InverseControlDescriptor,
    atomic_slot: AtomicPairSlot,
    *, prefix_admissibility: PrefixAdmissibility, foundation: object,
) -> InverseControlReplay:
    """Operationally establish one of the 84 expanded inverse controls."""

    _require(
        inverse.operand_kind == "R1_inverse"
        and chart.operand_kind == "X_chart"
        and descriptor.arm_id == prefix.arm_id
        and descriptor.chart_item_id == chart.operation_id
        and descriptor.consumer_operation_id == inverse.operation_id
        and atomic_slot.consumer_row_id == inverse.row_id
        and atomic_slot.chart_row_id == chart.row_id,
        "inverse replay received a mismatched arm, operand, chart, or slot",
    )
    _validate_prefix_admissibility(
        prefix, prefix_admissibility, foundation,
        require_admissible=False,
    )
    before = attach_chart_resources(prefix, chart)
    x_class = chart.distinguished_required_class_id
    exact = (
        term_sum(inverse.required_terms) == term_sum(inverse.produced_terms)
        and term_sum(chart.required_terms) == term_sum(chart.produced_terms)
    )

    if descriptor.mode != "atomic":
        sequence = (
            ((inverse, "R1_consumer"), (chart, "X_chart"))
            if descriptor.mode == "R_then_X" else
            ((chart, "X_chart"), (inverse, "R1_consumer"))
        )
        current = before
        transitions = []
        for operand, role in sequence:
            transition = apply_relative_operand(
                current, operand, step_role=role,
            )
            transitions.append(transition)
            if transition.after is None:
                break
            current = transition.after
        _require(
            len(transitions) == 2
            and transitions[0].after is not None
            and transitions[1].after is None
            and len(transitions[1].step.missing_terms) == 1
            and full_witness_class_id(
                transitions[1].step.missing_terms[0]
            ) == x_class,
            "inverse ordered control did not operationally expose one missing X",
        )
        missing = transitions[1].step.missing_terms
        observed = (
            "known_X_loss" if descriptor.mode == "R_then_X"
            else "shared_input_defect"
        )
        failed_stage = (
            "X_chart" if descriptor.mode == "R_then_X" else "R1_inverse"
        )
        resource_after_id = next((
            row.step.resource_after.resource_context_id
            for row in transitions if row.step.resource_after is not None
        ), None)
        consumed = tuple(sorted({
            occurrence_id for row in transitions if row.after is not None
            for occurrence_id in row.step.consumed_occurrence_ids
        }))
        canceled = tuple(sorted({
            pair for row in transitions if row.after is not None
            for pair in row.canceled_occurrence_pairs
        }))
        required = tuple(
            witness for row in transitions
            for witness in row.step.required_terms
        )
        fates = _cooutput_fates(
            before, current, consumed_occurrence_ids=consumed,
            canceled_occurrence_pairs=canceled, required_terms=required,
        )
        attempt = PairModeAttempt.create(
            pair_id=atomic_slot.pair_id, arm_id=prefix.arm_id,
            prefix_admissibility_id=prefix_admissibility.admissibility_id,
            mode=descriptor.mode, before_state_id=before.state_id,
            after_state_id=None,
            formal_obligation_id=before.formal_obligation.obligation_id,
            common_trace_id=descriptor.descriptor_id,
            atomic_slot_id=None, atomic_variant_ids=(),
            step_ids=tuple(sorted(row.step.step_id for row in transitions)),
            missing_terms=missing, extra_terms=(),
            cancellation_edge_ids=(),
            gauge_adapter_ids=tuple(sorted({
                adapter.adapter_id for row in transitions
                for adapter in row.gauge_adapters
            })),
            resource_before_id=(
                chart.chart_resources.resource_context_id
                if chart.chart_resources is not None else None
            ),
            resource_after_id=resource_after_id,
            cooutput_fates=fates, failed_stage=failed_stage,
            collision_columns=transitions[1].step.collision_columns,
            pre_frontier_weight=max(
                before.peak_weight,
                *(row.step.pre_frontier_weight for row in transitions),
            ),
            reduced_live_weight=current.weight, status="blocked",
            conditional_repair_ready=False, exact_729_replay=exact,
            inverse_control=True,
        )
        return InverseControlReplay.create(
            descriptor_id=descriptor.descriptor_id,
            expected_disposition=descriptor.expected_disposition,
            observed_disposition=observed, attempt=attempt,
            before_state=before, seam_state=current,
            causal_steps=tuple(row.step for row in transitions),
            failure_reason=transitions[1].reason,
            atomic_required_x_multiplicity=None,
            exact_729_replay=exact,
        )

    required_x = sum(
        full_witness_class_id(row) == x_class
        for row in atomic_slot.external_required_terms
    )
    _selected, missing, seam_adapters = _resolve_required(
        before, atomic_slot.external_required_terms,
    )
    _require(
        required_x == 2 and len(missing) == 1
        and full_witness_class_id(missing[0]) == x_class,
        "inverse atomic control did not retain and miss its second X",
    )
    internal_adapters = tuple(
        edge.gauge_adapter for variant in atomic_slot.variants
        for edge in variant.cancellation_edges
        if edge.gauge_adapter is not None
    )
    adapters = tuple(sorted(
        {*internal_adapters, *seam_adapters}, key=lambda row: row.adapter_id,
    ))
    attempt = PairModeAttempt.create(
        pair_id=atomic_slot.pair_id, arm_id=prefix.arm_id,
        prefix_admissibility_id=prefix_admissibility.admissibility_id,
        mode="atomic",
        before_state_id=before.state_id, after_state_id=None,
        formal_obligation_id=before.formal_obligation.obligation_id,
        common_trace_id=None, atomic_slot_id=atomic_slot.slot_id,
        atomic_variant_ids=tuple(sorted(
            row.variant_id for row in atomic_slot.variants
        )),
        step_ids=(), missing_terms=missing, extra_terms=(),
        cancellation_edge_ids=tuple(sorted({
            edge.edge_id for variant in atomic_slot.variants
            for edge in variant.cancellation_edges
        })),
        gauge_adapter_ids=tuple(sorted({
            adapter.adapter_id for adapter in adapters
        })),
        resource_before_id=(
            chart.chart_resources.resource_context_id
            if chart.chart_resources is not None else None
        ),
        resource_after_id=None,
        cooutput_fates=_cooutput_fates(
            before, before,
            required_terms=atomic_slot.external_required_terms,
        ),
        failed_stage="atomic_R1_X", collision_columns=(),
        pre_frontier_weight=max(
            before.peak_weight, before.weight,
            *(row.pre_normalization_frontier
              for row in atomic_slot.variants),
        ),
        reduced_live_weight=before.weight, status="blocked",
        conditional_repair_ready=False,
        exact_729_replay=exact and all(
            row.exact_729_replay for row in atomic_slot.variants
        ),
        inverse_control=True,
    )
    return InverseControlReplay.create(
        descriptor_id=descriptor.descriptor_id,
        expected_disposition=descriptor.expected_disposition,
        observed_disposition="missing_second_X", attempt=attempt,
        before_state=before, seam_state=before, causal_steps=(),
        failure_reason="atomic_required_exact_source_absent",
        atomic_required_x_multiplicity=required_x,
        exact_729_replay=attempt.exact_729_replay,
    )


__all__ = [
    "AtomicSlotArmReplay", "AtomicVariantArmResult",
    "ConditionalRepairResult", "OrderedArmReplay", "Plan24LiftError",
    "RelativeTransitionResult", "apply_atomic_variant",
    "apply_relative_operand",
    "attach_chart_resources", "conditional_repair_preflight",
    "prefix_context_block_attempt",
    "replay_atomic_arm", "replay_inverse_control", "replay_ordered_arm",
    "replay_ordered_arm_detail",
]
