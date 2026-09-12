#!/usr/bin/env python3
"""Exact joint presentations for Plan 27's sparse two-supplier schedule."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterator
from contextlib import closing
from dataclasses import dataclass, field
from itertools import islice, permutations
import os
from pathlib import Path
import sqlite3
from typing import Iterable, Sequence

from plan17_records import TermWitness, term_sum
from u3_anchor import fixed_anchor
from u3_branch import stable_digest
from u3_plan27_schedule import (
    CancellationEdge, OperationSlot, Plan27ScheduleError,
    RootSeamPresentation, SecondSupplierCandidate, SupplierCursor,
    SupplierPort, TwoHopSchedule, _all_count_edges, _external_ports, _field,
    _identifier, _require as _schedule_require, _r2, _seam_axes, _target,
    _terms,
)
from u3_plan27_spool import (
    Plan27SpoolError, SQLiteRowView, SQLiteSpool, decode_row, encode_row,
    require_finalized_table, streamed_stable_digest,
)


MAX_PEAK_WEIGHT = 32
COMPOSITION_CHECKPOINT_CANDIDATES = 256
AUTHORITIES = (
    "sequential", "atomic_pair_plus_service", "fully_atomic",
)


class Plan27ComposeError(ValueError):
    """A port graph, joint exterior, or composition cursor is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan27ComposeError(message)


def _canonical_terms(values: Iterable[TermWitness]) -> tuple[TermWitness, ...]:
    return tuple(sorted(values, key=lambda row: (
        row.term_key, row.term_sha256,
    )))


def _counter(values: Iterable[TermWitness]) -> Counter[TermWitness]:
    return Counter(values)


def _counter_data(values: Iterable[TermWitness]) -> tuple[tuple[str, int], ...]:
    return tuple(sorted(Counter(row.term_sha256 for row in values).items()))


def _source_terms(handoff: object, interfaces: object) -> tuple[TermWitness, ...]:
    for candidate in (interfaces, handoff, _field(handoff, "plan26_handoff")):
        if candidate is None:
            continue
        rows = tuple(_field(candidate, "source_terms", ()))
        if rows and all(type(row) is TermWitness for row in rows):
            return _canonical_terms(rows)
        bindings = tuple(_field(candidate, "source_owner_bindings", ()))
        if bindings:
            witnesses = tuple(_field(row, "witness") for row in bindings)
            if all(type(row) is TermWitness for row in witnesses):
                return _canonical_terms(witnesses)
    raise Plan27ComposeError("Plan-27 composition has no literal source terms")


def _protected(handoff: object) -> TermWitness | None:
    for candidate in (handoff, _field(handoff, "plan26_handoff")):
        row = _field(candidate, "protected_m_witness") if candidate else None
        if type(row) is TermWitness:
            return row
    return None


def _apply_counter(
    available: Counter[TermWitness], required: Sequence[TermWitness],
    produced: Sequence[TermWitness],
) -> tuple[Counter[TermWitness] | None, tuple[TermWitness, ...]]:
    missing_counter = _counter(required) - available
    if missing_counter:
        return None, _canonical_terms(
            row for row, count in missing_counter.items()
            for _ordinal in range(count)
        )
    result = available.copy()
    result.subtract(required)
    result += _counter(produced)
    result += Counter()  # remove non-positive entries
    return result, ()


def _counter_terms(values: Counter[TermWitness]) -> tuple[TermWitness, ...]:
    return _canonical_terms(
        row for row, count in values.items() for _ordinal in range(count)
        if count > 0
    )


def _column_collisions(values: Iterable[TermWitness]) -> tuple[int, ...]:
    counts = Counter(row.column for row in values)
    return tuple(sorted(column for column, count in counts.items() if count > 1))


@dataclass(frozen=True, slots=True)
class ExecutionUnit:
    unit_id: str
    kind: str
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    member_slot_ids: tuple[str, ...]
    resource_ids: tuple[str, ...]

    @classmethod
    def create(
        cls, *, kind: str, required_terms: Sequence[TermWitness],
        produced_terms: Sequence[TermWitness], member_slot_ids: Sequence[str],
        resource_ids: Sequence[str] = (),
    ) -> "ExecutionUnit":
        _require(kind in {"operation", "atomic_component"},
                 "execution unit kind is malformed")
        required = _canonical_terms(required_terms)
        produced = _canonical_terms(produced_terms)
        members = tuple(member_slot_ids)
        resources = tuple(sorted(resource_ids))
        values = {
            "kind": kind,
            "required_counter": [list(row) for row in _counter_data(required)],
            "produced_counter": [list(row) for row in _counter_data(produced)],
            "member_slot_ids": list(members),
            "resource_ids": list(resources),
        }
        return cls(
            stable_digest({"schema": "plan27_execution_unit_v1", **values}),
            kind, required, produced, members, resources,
        )

    def to_data(self) -> dict[str, object]:
        return {
            "unit_id": self.unit_id, "kind": self.kind,
            "required_counter": [list(row) for row in
                                  _counter_data(self.required_terms)],
            "produced_counter": [list(row) for row in
                                  _counter_data(self.produced_terms)],
            "member_slot_ids": list(self.member_slot_ids),
            "resource_ids": list(self.resource_ids),
        }


@dataclass(frozen=True, slots=True)
class JointSupplierPresentation:
    demand_id: str
    relation_id: str
    root_id: str
    candidate_id: str
    first_service_id: str
    second_service_id: str
    authority: str
    operation_slots: tuple[OperationSlot, OperationSlot, OperationSlot]
    cancellation_edges: tuple[CancellationEdge, ...]
    execution_units: tuple[ExecutionUnit, ...]
    order: tuple[str, ...]
    external_required_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    external_produced_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    exact_exterior: bool
    source_ready: bool
    target_external_multiplicity: int
    target_from_g: bool
    r2_ready: bool
    first_service_essential: bool
    second_service_essential: bool
    protected_preserved: bool
    anchor_preserved: bool
    component_rooted: bool
    ownerless_component: bool
    resource_reuse: bool
    collision_columns: tuple[int, ...]
    peak_weight: int
    minimum_sequential_peak: int | None
    missing_source_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    first_failure: str | None
    exterior_id: str
    presentation_id: str

    @property
    def slot_ids(self) -> tuple[str, ...]:
        return tuple(row.slot_id for row in self.operation_slots)

    def to_data(self) -> dict[str, object]:
        return {
            "demand_id": self.demand_id, "relation_id": self.relation_id,
            "root_id": self.root_id, "candidate_id": self.candidate_id,
            "first_service_id": self.first_service_id,
            "second_service_id": self.second_service_id,
            "authority": self.authority,
            "operation_slots": [row.to_data() for row in self.operation_slots],
            "cancellation_edges": [row.to_data()
                                    for row in self.cancellation_edges],
            "execution_units": [row.to_data() for row in self.execution_units],
            "order": list(self.order),
            "external_required_counter": [list(row) for row in
                                            _counter_data(self.external_required_terms)],
            "external_produced_counter": [list(row) for row in
                                            _counter_data(self.external_produced_terms)],
            "exact_exterior": self.exact_exterior,
            "source_ready": self.source_ready,
            "target_external_multiplicity": self.target_external_multiplicity,
            "target_from_g": self.target_from_g,
            "r2_ready": self.r2_ready,
            "first_service_essential": self.first_service_essential,
            "second_service_essential": self.second_service_essential,
            "protected_preserved": self.protected_preserved,
            "anchor_preserved": self.anchor_preserved,
            "component_rooted": self.component_rooted,
            "ownerless_component": self.ownerless_component,
            "resource_reuse": self.resource_reuse,
            "collision_columns": list(self.collision_columns),
            "peak_weight": self.peak_weight,
            "minimum_sequential_peak": self.minimum_sequential_peak,
            "missing_source_counter": [list(row) for row in
                                       _counter_data(self.missing_source_terms)],
            "first_failure": self.first_failure,
            "exterior_id": self.exterior_id,
            "presentation_id": self.presentation_id,
        }


@dataclass(frozen=True, slots=True)
class CompositionResidual:
    presentation_id: str
    demand_id: str
    authority: str
    first_failure: str
    missing_source_counter: tuple[tuple[str, int], ...]
    collision_columns: tuple[int, ...]
    residual_id: str

    def to_data(self) -> dict[str, object]:
        return {
            "presentation_id": self.presentation_id,
            "demand_id": self.demand_id, "authority": self.authority,
            "first_failure": self.first_failure,
            "missing_source_counter": [list(row)
                                       for row in self.missing_source_counter],
            "collision_columns": list(self.collision_columns),
            "residual_id": self.residual_id,
        }


@dataclass(frozen=True, slots=True)
class JointPresentationAtlas:
    presentations: Sequence[JointSupplierPresentation]
    residuals: Sequence[CompositionResidual]
    kind_counts: tuple[tuple[str, int], ...]
    source_ready_kind_counts: tuple[tuple[str, int], ...]
    candidate_count: int
    presentation_universe_count: int
    complete: bool
    cursor: SupplierCursor | None
    universe_id: str
    atlas_id: str

    @property
    def source_ready(self) -> tuple[JointSupplierPresentation, ...]:
        return tuple(row for row in self.presentations if row.source_ready)

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        spooled = bool(getattr(self.presentations, "is_spooled", False))
        return {
            "schema": "plan27_joint_presentation_atlas_v1",
            "identity_protocol": (
                "plan27_joint_presentation_atlas_identity_v1"
            ),
            "presentation_count": len(self.presentations),
            "presentation_universe_count": self.presentation_universe_count,
            "candidate_count": self.candidate_count,
            "kind_counts": dict(self.kind_counts),
            "source_ready_kind_counts": dict(self.source_ready_kind_counts),
            "source_ready_count": sum(
                count for _authority, count in self.source_ready_kind_counts
            ),
            "residual_count": len(self.residuals),
            "complete": self.complete,
            "cursor": None if self.cursor is None else self.cursor.to_data(),
            "universe_id": self.universe_id,
            "presentation_ids": (
                [] if spooled and not include_rows
                else [row.presentation_id for row in self.presentations]
            ),
            "residual_ids": (
                [] if spooled and not include_rows
                else [row.residual_id for row in self.residuals]
            ),
            "row_ids_elided": spooled and not include_rows,
            "presentations": ([row.to_data() for row in self.presentations]
                              if include_rows else []),
            "residuals": ([row.to_data() for row in self.residuals]
                          if include_rows else []),
            "atlas_id": self.atlas_id,
        }


def _exact_exterior(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> bool:
    return term_sum(required) == term_sum(produced)


def _components(
    slots: Sequence[OperationSlot], edges: Sequence[CancellationEdge],
) -> tuple[tuple[str, ...], ...]:
    adjacent: dict[str, set[str]] = {row.slot_id: set() for row in slots}
    for edge in edges:
        left, right = edge.producer.slot_id, edge.consumer.slot_id
        adjacent[left].add(right)
        adjacent[right].add(left)
    unseen = set(adjacent)
    result = []
    while unseen:
        seed = min(unseen)
        stack = [seed]
        component = set()
        while stack:
            item = stack.pop()
            if item in component:
                continue
            component.add(item)
            stack.extend(adjacent[item] - component)
        unseen -= component
        result.append(tuple(sorted(component)))
    return tuple(sorted(result))


def _component_status(
    slots: Sequence[OperationSlot], edges: Sequence[CancellationEdge],
    required_ports: Sequence[SupplierPort], produced_ports: Sequence[SupplierPort],
    r2: TermWitness,
) -> tuple[bool, bool]:
    components = _components(slots, edges)
    g_id = next(row.slot_id for row in slots if row.role == "G")
    required_by_component = Counter(row.slot_id for row in required_ports)
    produced_by_component = Counter(row.slot_id for row in produced_ports)
    r2_roots = {row.slot_id for row in produced_ports if row.witness == r2}
    rooted = True
    ownerless = False
    for component in components:
        retained_output = any(produced_by_component[row] for row in component)
        external_input = any(required_by_component[row] for row in component)
        if retained_output and not external_input:
            ownerless = True
        if g_id not in component and not set(component) & r2_roots:
            rooted = False
    return rooted, ownerless


def _target_status(
    slots: Sequence[OperationSlot], produced_ports: Sequence[SupplierPort],
    target: TermWitness,
) -> tuple[int, bool]:
    target_ports = tuple(row for row in produced_ports if row.witness == target)
    services_touch_target = any(
        port.witness == target
        for slot in slots if slot.role != "G"
        for port in (*slot.required_ports, *slot.produced_ports)
    )
    g_id = next(row.slot_id for row in slots if row.role == "G")
    valid = (
        len(target_ports) == 1 and target_ports[0].slot_id == g_id
        and not services_touch_target
    )
    return len(target_ports), valid


def _state_after_exterior(
    source: Sequence[TermWitness], required: Sequence[TermWitness],
    produced: Sequence[TermWitness],
) -> tuple[Counter[TermWitness] | None, tuple[TermWitness, ...]]:
    return _apply_counter(_counter(source), required, produced)


def _topological_order(
    order: Sequence[OperationSlot], edges: Sequence[CancellationEdge],
) -> bool:
    positions = {row.slot_id: index for index, row in enumerate(order)}
    return all(positions[row.producer.slot_id] < positions[row.consumer.slot_id]
               for row in edges)


def _sequential_replay(
    source: Sequence[TermWitness], order: Sequence[OperationSlot],
    edges: Sequence[CancellationEdge],
) -> tuple[bool, tuple[TermWitness, ...], int, tuple[int, ...]]:
    if not _topological_order(order, edges):
        return False, (), len(source), ()
    state = _counter(source)
    peak = len(source)
    collisions = set()
    for slot in order:
        after, missing = _apply_counter(
            state, slot.required_terms, slot.produced_terms,
        )
        if after is None:
            return False, missing, peak, tuple(sorted(collisions))
        state = after
        peak = max(peak, sum(state.values()))
        collisions.update(_column_collisions(_counter_terms(state)))
    return True, (), peak, tuple(sorted(collisions))


def _unit_replay(
    source: Sequence[TermWitness], units: Sequence[ExecutionUnit],
) -> tuple[bool, tuple[TermWitness, ...], int, tuple[int, ...]]:
    state = _counter(source)
    peak = len(source)
    collisions = set()
    for unit in units:
        after, missing = _apply_counter(
            state, unit.required_terms, unit.produced_terms,
        )
        if after is None:
            return False, missing, peak, tuple(sorted(collisions))
        state = after
        peak = max(peak, sum(state.values()))
        collisions.update(_column_collisions(_counter_terms(state)))
    return True, (), peak, tuple(sorted(collisions))


def _resource_reuse(slots: Sequence[OperationSlot]) -> bool:
    resources = [identifier for row in slots for identifier in row.resource_ids]
    return len(resources) != len(set(resources))


@dataclass(frozen=True, slots=True)
class _ViabilityProfile:
    target_valid: bool
    source_ready: bool
    r2_ready: bool
    protected_preserved: bool
    anchor_preserved: bool
    component_rooted: bool
    ownerless_component: bool
    resource_reuse: bool
    collision_columns: tuple[int, ...]
    peak_weight: int


def _exterior_profile(
    source: Sequence[TermWitness], slots: Sequence[OperationSlot],
    edges: Sequence[CancellationEdge], target: TermWitness, r2: TermWitness,
    protected_witness: TermWitness | None,
) -> _ViabilityProfile:
    required_ports, produced_ports = _external_ports(slots, edges)
    _multiplicity, target_valid = _target_status(slots, produced_ports, target)
    required = tuple(row.witness for row in required_ports)
    produced = tuple(row.witness for row in produced_ports)
    state, _missing = _state_after_exterior(
        source, required, produced,
    )
    state_terms = () if state is None else _counter_terms(state)
    rooted, ownerless = _component_status(
        slots, edges, required_ports, produced_ports, r2,
    )
    anchor_columns = set(fixed_anchor().indices)
    source_anchor = tuple(row for row in source if row.column in anchor_columns)
    return _ViabilityProfile(
        target_valid=target_valid,
        source_ready=state is not None,
        r2_ready=bool(state is not None and state[r2] > 0),
        protected_preserved=not (
            type(protected_witness) is TermWitness
            and protected_witness in required
        ),
        anchor_preserved=not any(row in required for row in source_anchor),
        component_rooted=rooted,
        ownerless_component=ownerless,
        resource_reuse=_resource_reuse(slots),
        collision_columns=(
            _column_collisions(state_terms) if state is not None else ()
        ),
        peak_weight=max(
            len(source),
            len(state_terms) if state is not None else len(source),
        ),
    )


def _deletion_profile(
    source: Sequence[TermWitness], slots: Sequence[OperationSlot],
    edges: Sequence[CancellationEdge], delete_slot_id: str,
    target: TermWitness, r2: TermWitness,
    protected_witness: TermWitness | None,
) -> _ViabilityProfile:
    kept_slots = tuple(row for row in slots if row.slot_id != delete_slot_id)
    kept_ids = {row.slot_id for row in kept_slots}
    kept_edges = tuple(
        row for row in edges
        if row.producer.slot_id in kept_ids
        and row.consumer.slot_id in kept_ids
    )
    return _exterior_profile(
        source, kept_slots, kept_edges, target, r2, protected_witness,
    )


def _contextually_essential(
    full: _ViabilityProfile, deleted: _ViabilityProfile,
) -> bool:
    """Whether deletion loses a gate which the full presentation satisfies.

    Later occurrence/materialization gates remain independent of the full
    row's source-ready flag.  They enter here only comparatively: a cleanup
    supplier is not a spectator when it removes the row's otherwise fatal
    collision, peak, protected/anchor, root, owner, or resource defect.
    """

    return any((
        full.target_valid and not deleted.target_valid,
        full.source_ready and not deleted.source_ready,
        full.r2_ready and not deleted.r2_ready,
        not full.collision_columns and bool(deleted.collision_columns),
        full.peak_weight <= MAX_PEAK_WEIGHT
        and deleted.peak_weight > MAX_PEAK_WEIGHT,
        full.protected_preserved and not deleted.protected_preserved,
        full.anchor_preserved and not deleted.anchor_preserved,
        full.component_rooted and not deleted.component_rooted,
        not full.ownerless_component and deleted.ownerless_component,
        not full.resource_reuse and deleted.resource_reuse,
    ))


def _operation_unit(slot: OperationSlot) -> ExecutionUnit:
    return ExecutionUnit.create(
        kind="operation", required_terms=slot.required_terms,
        produced_terms=slot.produced_terms, member_slot_ids=(slot.slot_id,),
        resource_ids=slot.resource_ids,
    )


def _atomic_unit(
    slots: Sequence[OperationSlot], edges: Sequence[CancellationEdge],
) -> ExecutionUnit:
    required_ports, produced_ports = _external_ports(slots, edges)
    return ExecutionUnit.create(
        kind="atomic_component",
        required_terms=tuple(row.witness for row in required_ports),
        produced_terms=tuple(row.witness for row in produced_ports),
        member_slot_ids=tuple(row.slot_id for row in slots),
        resource_ids=tuple(identifier for row in slots
                           for identifier in row.resource_ids),
    )


def _failure(
    *, exact: bool, target_valid: bool, rooted: bool, ownerless: bool,
    resources: bool, ready: bool, missing: Sequence[TermWitness],
    protected: bool, anchor: bool, collisions: Sequence[int], peak: int,
    r2_ready: bool, essential: tuple[bool, bool], sequential_cycle: bool,
) -> str | None:
    if not exact:
        return "nonzero_external_tensor"
    if not target_valid:
        return "target_provenance_or_multiplicity"
    if not all(essential):
        return "disconnected_or_deletable_spectator"
    if not rooted:
        return "not_target_or_r2_rooted"
    if ownerless:
        return "ownerless_atomic_component"
    if resources:
        return "linear_resource_reuse"
    if sequential_cycle:
        return "directed_cycle_not_sequential"
    if not ready or missing:
        return "external_source_multiset_absent"
    if not protected:
        return "consumes_original_protected_m"
    if not anchor:
        return "consumes_sealed_anchor"
    if collisions:
        return "checkpoint_column_collision"
    if peak > MAX_PEAK_WEIGHT:
        return "positive_expansion_frontier"
    if not r2_ready:
        return "exact_r2_absent"
    return None


def _make_presentation(
    *, candidate: SecondSupplierCandidate, slots: tuple[
        OperationSlot, OperationSlot, OperationSlot
    ], edges: tuple[CancellationEdge, ...], authority: str,
    units: tuple[ExecutionUnit, ...], order: tuple[str, ...],
    source: Sequence[TermWitness], target: TermWitness, r2: TermWitness,
    replay_ready: bool, replay_missing: Sequence[TermWitness],
    replay_peak: int, replay_collisions: Sequence[int],
    protected_witness: TermWitness | None,
    sequential_cycle: bool = False,
) -> JointSupplierPresentation:
    required_ports, produced_ports = _external_ports(slots, edges)
    required = _canonical_terms(row.witness for row in required_ports)
    produced = _canonical_terms(row.witness for row in produced_ports)
    exact = _exact_exterior(required, produced)
    target_multiplicity, target_valid = _target_status(
        slots, produced_ports, target,
    )
    state, exterior_missing = _state_after_exterior(source, required, produced)
    exterior_ready = state is not None
    missing = tuple(replay_missing) if replay_missing else exterior_missing
    # External readiness is authority-sensitive.  A fused exterior is one
    # unit; sequential authorities must also pass their transient replay.
    ready = exterior_ready and replay_ready
    state_terms = () if state is None else _counter_terms(state)
    collisions = tuple(sorted(set(
        _column_collisions(state_terms) if state is not None else ()
    ) | set(replay_collisions)))
    peak = max(replay_peak, len(state_terms) if state is not None else len(source))
    exterior_profile = _exterior_profile(
        source, slots, edges, target, r2, protected_witness,
    )
    full_profile = _ViabilityProfile(
        target_valid=exterior_profile.target_valid,
        source_ready=ready,
        r2_ready=exterior_profile.r2_ready,
        protected_preserved=exterior_profile.protected_preserved,
        anchor_preserved=exterior_profile.anchor_preserved,
        component_rooted=exterior_profile.component_rooted,
        ownerless_component=exterior_profile.ownerless_component,
        resource_reuse=exterior_profile.resource_reuse,
        collision_columns=collisions,
        peak_weight=peak,
    )
    first_essential = _contextually_essential(
        full_profile, _deletion_profile(
            source, slots, edges, slots[1].slot_id, target, r2,
            protected_witness,
        ),
    )
    second_essential = _contextually_essential(
        full_profile, _deletion_profile(
            source, slots, edges, slots[2].slot_id, target, r2,
            protected_witness,
        ),
    )
    r2_ready = full_profile.r2_ready
    resource_reuse = full_profile.resource_reuse
    rooted = full_profile.component_rooted
    ownerless = full_profile.ownerless_component
    protected_preserved = full_profile.protected_preserved
    anchor_preserved = full_profile.anchor_preserved
    failure = _failure(
        exact=exact, target_valid=target_valid, rooted=rooted,
        ownerless=ownerless, resources=resource_reuse,
        ready=ready, missing=missing, protected=protected_preserved,
        anchor=anchor_preserved, collisions=collisions, peak=peak,
        r2_ready=r2_ready, essential=(first_essential, second_essential),
        sequential_cycle=sequential_cycle,
    )
    # Plan 27's S population is deliberately earlier than occurrence and K4
    # applicability.  Protected/anchor identity, resources, transient/final
    # collisions, peak, and R2 are replay/materialization/continuation gates.
    source_ready = bool(
        exact and target_valid and first_essential and second_essential
        and rooted and not ownerless and not sequential_cycle
        and exterior_ready and replay_ready
    )
    exterior_values = {
        "external_required_counter": [list(row) for row in _counter_data(required)],
        "external_produced_counter": [list(row) for row in _counter_data(produced)],
        "target_external_multiplicity": target_multiplicity,
        "target_from_g": target_valid, "r2_ready": r2_ready,
    }
    exterior_id = stable_digest({
        "schema": "plan27_joint_exterior_v1", **exterior_values,
    })
    values = {
        "demand_id": candidate.demand_id,
        "relation_id": candidate.relation_id,
        "root_id": candidate.root_id, "candidate_id": candidate.candidate_id,
        "first_service_id": candidate.first_service_id,
        "second_service_id": candidate.second_service_id,
        "authority": authority,
        "slot_ids": [row.slot_id for row in slots],
        "edge_ids": [row.edge_id for row in edges],
        "execution_unit_ids": [row.unit_id for row in units],
        "order": list(order), **exterior_values,
        "exact_exterior": exact, "source_ready": source_ready,
        "first_service_essential": first_essential,
        "second_service_essential": second_essential,
        "protected_preserved": protected_preserved,
        "anchor_preserved": anchor_preserved,
        "component_rooted": rooted, "ownerless_component": ownerless,
        "resource_reuse": resource_reuse,
        "collision_columns": list(collisions), "peak_weight": peak,
        "minimum_sequential_peak": (
            replay_peak if authority == "sequential" and replay_ready else None
        ),
        "missing_source_counter": [list(row) for row in _counter_data(missing)],
        "first_failure": failure, "exterior_id": exterior_id,
    }
    return JointSupplierPresentation(
        candidate.demand_id, candidate.relation_id, candidate.root_id,
        candidate.candidate_id, candidate.first_service_id,
        candidate.second_service_id, authority, slots, edges, units, order,
        required, produced, exact, source_ready, target_multiplicity,
        target_valid, r2_ready, first_essential, second_essential,
        protected_preserved, anchor_preserved, rooted, ownerless,
        resource_reuse, collisions, peak,
        replay_peak if authority == "sequential" and replay_ready else None,
        _canonical_terms(missing), failure, exterior_id,
        stable_digest({"schema": "plan27_joint_presentation_v1", **values}),
    )


def _candidate_presentations(
    candidate: SecondSupplierCandidate, *, source: Sequence[TermWitness],
    target: TermWitness, r2: TermWitness,
    protected_witness: TermWitness | None,
) -> tuple[JointSupplierPresentation, ...]:
    root = candidate.root
    g, c1 = root.slots
    c2 = OperationSlot.create(
        role="C2", operation=candidate.second_service,
        service_id=candidate.second_service_id, execution_ordinal=2,
    )
    slots = (g, c1, c2)
    exposed_ids = frozenset(
        row.port_id for row in (
            *root.external_required_ports, *root.external_produced_ports,
            *c2.required_ports, *c2.produced_ports,
        )
    )
    axes = (
        *_seam_axes(
            (c2,), (g, c1),
            exposed_required=root.external_required_ports,
        ),
        *_seam_axes(
            (g, c1), (c2,),
            exposed_produced=root.external_produced_ports,
        ),
    )
    allow_empty = "provides_exact_r2_boundary" in candidate.relevance_reasons
    added_variants = _all_count_edges(
        axes, allow_empty=allow_empty, exposed_port_ids=exposed_ids,
    )
    results = []
    for added in added_variants:
        edges = tuple(sorted((*root.cancellation_edges, *added),
                             key=lambda row: row.edge_id))
        port_ids = [identifier for row in edges
                    for identifier in (row.producer.port_id,
                                       row.consumer.port_id)]
        if len(port_ids) != len(set(port_ids)):
            continue
        # Every operation order is retained as a distinct sequential
        # authority, including structurally cyclic failures.
        for slot_order in permutations(slots):
            structurally_ordered = _topological_order(slot_order, edges)
            ready, missing, peak, collisions = _sequential_replay(
                source, slot_order, edges,
            )
            units = tuple(_operation_unit(row) for row in slot_order)
            results.append(_make_presentation(
                candidate=candidate, slots=slots, edges=edges,
                authority="sequential", units=units,
                order=tuple(row.unit_id for row in units), source=source,
                target=target, r2=r2, replay_ready=ready,
                replay_missing=missing, replay_peak=peak,
                replay_collisions=collisions,
                protected_witness=protected_witness,
                sequential_cycle=not structurally_ordered,
            ))

        root_unit = _atomic_unit((g, c1), root.cancellation_edges)
        c2_unit = _operation_unit(c2)
        for unit_order in ((root_unit, c2_unit), (c2_unit, root_unit)):
            positions = {
                slot_id: ordinal for ordinal, unit in enumerate(unit_order)
                for slot_id in unit.member_slot_ids
            }
            # Root-internal edges belong to the fused pair.  Every added edge
            # must point forward between the two quotient units; a
            # bidirectional quotient seam is fully atomic only.
            if any(
                edge not in root.cancellation_edges
                and positions[edge.producer.slot_id]
                >= positions[edge.consumer.slot_id]
                for edge in edges
            ):
                continue
            ready, missing, peak, collisions = _unit_replay(source, unit_order)
            results.append(_make_presentation(
                candidate=candidate, slots=slots, edges=edges,
                authority="atomic_pair_plus_service", units=unit_order,
                order=tuple(row.unit_id for row in unit_order), source=source,
                target=target, r2=r2, replay_ready=ready,
                replay_missing=missing, replay_peak=peak,
                replay_collisions=collisions,
                protected_witness=protected_witness,
            ))

        full_unit = _atomic_unit(slots, edges)
        ready, missing, peak, collisions = _unit_replay(source, (full_unit,))
        results.append(_make_presentation(
            candidate=candidate, slots=slots, edges=edges,
            authority="fully_atomic", units=(full_unit,),
            order=(full_unit.unit_id,), source=source, target=target, r2=r2,
            replay_ready=ready, replay_missing=missing, replay_peak=peak,
            replay_collisions=collisions,
            protected_witness=protected_witness,
        ))
    unique = {row.presentation_id: row for row in results}
    return tuple(unique[key] for key in sorted(unique))


def _interface_by_demand(interface_atlas: object) -> dict[str, object]:
    return {
        str(_field(row, "demand_id")): row
        for row in tuple(_field(interface_atlas, "interfaces", interface_atlas))
    }


def _cursor_start(cursor: object | None, universe_id: str, total: int) -> int:
    if cursor is None:
        return 0
    _require(
        int(_field(cursor, "offset", -1)) >= 0
        and int(_field(cursor, "offset")) <= total
        and int(_field(cursor, "total", -1)) == total
        and str(_field(cursor, "universe_id", "")) == universe_id,
        "composition cursor does not bind this presentation universe",
    )
    return int(_field(cursor, "offset"))


def _composition_residual(
    row: JointSupplierPresentation,
) -> CompositionResidual | None:
    if row.first_failure is None:
        return None
    values = {
        "presentation_id": row.presentation_id,
        "demand_id": row.demand_id, "authority": row.authority,
        "first_failure": row.first_failure,
        "missing_source_counter": _counter_data(row.missing_source_terms),
        "collision_columns": row.collision_columns,
    }
    return CompositionResidual(
        row.presentation_id, row.demand_id, row.authority,
        row.first_failure, values["missing_source_counter"],
        row.collision_columns, stable_digest({
            "schema": "plan27_composition_residual_v1", **values,
        }),
    )


def compile_joint_presentations(
    handoff: object, interface_atlas: object, schedule: TwoHopSchedule, *,
    cursor: object | None = None, max_rows: int | None = None,
    spool_path: str | os.PathLike[str] | None = None,
    resume: bool = False, recover_uncheckpointed: bool = False,
) -> JointPresentationAtlas:
    """Enumerate every joint count vector and all three authorities."""

    _require(schedule.complete,
             "joint composition requires a complete sparse schedule")
    _require(max_rows is None or type(max_rows) is int and max_rows > 0,
             "max_rows must be a positive integer")
    if spool_path is not None:
        return _compile_joint_presentations_spooled(
            handoff, interface_atlas, schedule, cursor=cursor,
            max_rows=max_rows, spool_path=spool_path, resume=resume,
            recover_uncheckpointed=recover_uncheckpointed,
        )
    _require(not resume and not recover_uncheckpointed,
             "composition resume requires an explicit spool_path")
    source = _source_terms(handoff, interface_atlas)
    interfaces = _interface_by_demand(interface_atlas)
    protected = _protected(handoff)
    all_rows = []
    for candidate in schedule.candidates:
        interface = interfaces[candidate.demand_id]
        all_rows.extend(_candidate_presentations(
            candidate, source=source, target=_target(interface, handoff),
            r2=_r2(interface, handoff),
            protected_witness=protected,
        ))
    all_rows = sorted(all_rows, key=lambda row: row.presentation_id)
    universe_id = stable_digest({
        "schema": "plan27_joint_presentation_universe_v1",
        "schedule_id": schedule.schedule_id,
        "presentation_ids": [row.presentation_id for row in all_rows],
    })
    start = _cursor_start(cursor, universe_id, len(all_rows))
    stop = len(all_rows) if max_rows is None else min(
        len(all_rows), start + max_rows,
    )
    emitted = tuple(all_rows[:stop])
    next_cursor = None if stop == len(all_rows) else SupplierCursor.create(
        offset=stop, total=len(all_rows),
        next_candidate_id=all_rows[stop].presentation_id,
        universe_id=universe_id,
    )
    counts = Counter(row.authority for row in emitted)
    ready_counts = Counter(row.authority for row in emitted if row.source_ready)
    residuals = []
    for row in emitted:
        residual = _composition_residual(row)
        if residual is not None:
            residuals.append(residual)
    residual_tuple = tuple(sorted(residuals, key=lambda row: row.residual_id))
    complete = next_cursor is None
    payload = {
        "schema": "plan27_joint_presentation_atlas_identity_v1",
        "presentation_ids": [row.presentation_id for row in emitted],
        "residual_ids": [row.residual_id for row in residual_tuple],
        "kind_counts": sorted(counts.items()),
        "source_ready_kind_counts": sorted(ready_counts.items()),
        "candidate_count": len(schedule.candidates),
        "presentation_universe_count": len(all_rows),
        "complete": complete,
        "cursor": None if next_cursor is None else next_cursor.to_data(),
        "universe_id": universe_id,
    }
    return JointPresentationAtlas(
        emitted, residual_tuple, tuple(sorted(counts.items())),
        tuple(sorted(ready_counts.items())), len(schedule.candidates),
        len(all_rows), complete, next_cursor, universe_id,
        stable_digest(payload),
    )


def _decode_presentation(payload: bytes) -> JointSupplierPresentation:
    row = decode_row(payload)
    _require(type(row) is JointSupplierPresentation,
             "spooled joint presentation is malformed")
    return row


def _decode_residual(payload: bytes) -> CompositionResidual:
    row = decode_row(payload)
    _require(type(row) is CompositionResidual,
             "spooled composition residual is malformed")
    return row


class _CompactPresentationView(Sequence[JointSupplierPresentation]):
    """Canonical public view over regenerable presentation coordinates.

    New rows carry no pickled witness graph: the immutable graph is rebuilt
    from its frozen schedule candidate.  A recovered v1 prefix may still
    carry payloads and is decoded directly.  ``iter_compose_order`` is the
    efficient grouped stream used by downstream producers; normal iteration
    retains the established presentation-ID order and API.
    """

    is_spooled = True

    def __init__(
        self, path: str | os.PathLike[str], schedule: TwoHopSchedule, *,
        source: Sequence[TermWitness], interfaces: dict[str, object],
        handoff: object, protected: TermWitness | None,
        limit: int | None = None,
    ) -> None:
        self.path = str(Path(path).resolve())
        self.table = "composition_presentations"
        self.schedule = schedule
        self.source = tuple(source)
        self.interfaces = interfaces
        self.handoff = handoff
        self.protected = protected
        self.limit = limit
        if limit is not None and (type(limit) is not int or limit < 0):
            raise Plan27ComposeError("compact view limit is malformed")
        self._generation, self._row_count = require_finalized_table(
            self.path, self.table,
        )
        candidates = schedule.candidates
        self._candidate_view = candidates if isinstance(
            candidates, SQLiteRowView
        ) else None
        self._candidate_memory = (
            None if self._candidate_view is not None else {
                row.candidate_id: row for row in candidates
            }
        )

    def _check(self, connection: sqlite3.Connection | None = None) -> None:
        generation, count = require_finalized_table(
            self.path, self.table, connection=connection,
        )
        if generation != self._generation or count != self._row_count:
            raise Plan27ComposeError(
                "compact presentation spool changed after view creation"
            )

    def _candidate(self, candidate_id: str) -> SecondSupplierCandidate:
        if self._candidate_view is not None:
            return self._candidate_view.get_by_id(candidate_id)
        assert self._candidate_memory is not None
        try:
            return self._candidate_memory[candidate_id]
        except KeyError as error:
            raise Plan27ComposeError(
                "compact presentation names an absent schedule candidate"
            ) from error

    def _rebuild_group(
        self, candidate: SecondSupplierCandidate,
    ) -> dict[str, JointSupplierPresentation]:
        interface = self.interfaces[candidate.demand_id]
        rows = _candidate_presentations(
            candidate, source=self.source,
            target=_target(interface, self.handoff),
            r2=_r2(interface, self.handoff),
            protected_witness=self.protected,
        )
        return {row.presentation_id: row for row in rows}

    def _decode(
        self, row_id: str, parent_id: str, payload: bytes | None,
        category: str | None = None, flag: int | None = None,
        cache: tuple[str, dict[str, JointSupplierPresentation]] | None = None,
    ) -> tuple[JointSupplierPresentation,
               tuple[str, dict[str, JointSupplierPresentation]] | None]:
        if payload:
            result = _decode_presentation(payload)
        else:
            if cache is None or cache[0] != parent_id:
                cache = (parent_id, self._rebuild_group(
                    self._candidate(parent_id)
                ))
            try:
                result = cache[1][row_id]
            except KeyError as error:
                raise Plan27ComposeError(
                    "compact presentation coordinate does not regenerate"
                ) from error
        _require(result.presentation_id == row_id,
                 "stored presentation identity changed on decode")
        _require(result.candidate_id == parent_id,
                 "stored presentation parent changed on decode")
        if category is not None:
            _require(result.authority == category,
                     "stored presentation authority changed on decode")
        if flag is not None:
            _require(result.source_ready == bool(flag),
                     "stored presentation readiness changed on decode")
        return result, cache

    def __len__(self) -> int:
        return min(self._row_count, self.limit) \
            if self.limit is not None else self._row_count

    def _query(self, *, physical: bool) -> tuple[str, tuple[object, ...]]:
        query = (
            "SELECT row_id,parent_id,category,flag,payload "
            "FROM composition_presentations "
            + ("ORDER BY ordinal" if physical else "ORDER BY row_id")
        )
        parameters: tuple[object, ...] = ()
        if self.limit is not None:
            query += " LIMIT ?"
            parameters = (self.limit,)
        return query, parameters

    def _iterate(self, *, physical: bool) -> Iterator[JointSupplierPresentation]:
        query, parameters = self._query(physical=physical)
        with closing(sqlite3.connect(self.path)) as connection:
            self._check(connection)
            cache = None
            candidate_stream = iter(self.schedule.candidates) \
                if physical else None
            streamed_candidate = None
            try:
                for row_id, parent_id, category, flag, payload in \
                        connection.execute(query, parameters):
                    parent = str(parent_id)
                    if physical and not payload and (
                        cache is None or cache[0] != parent
                    ):
                        assert candidate_stream is not None
                        while (
                            streamed_candidate is None
                            or streamed_candidate.candidate_id < parent
                        ):
                            streamed_candidate = next(candidate_stream, None)
                            _require(
                                streamed_candidate is not None,
                                "compact presentation parent exceeds schedule",
                            )
                        _require(
                            streamed_candidate.candidate_id == parent,
                            "compact presentation parents are not a canonical "
                            "schedule subsequence",
                        )
                        cache = (parent, self._rebuild_group(
                            streamed_candidate
                        ))
                    result, cache = self._decode(
                        str(row_id), parent, payload, str(category), int(flag),
                        cache,
                    )
                    # Canonical ID order deliberately cannot assume adjacent
                    # parents.  The grouped producer order can and does reuse
                    # the one reconstructed candidate group.
                    if not physical:
                        cache = None
                    yield result
            finally:
                close_candidates = getattr(candidate_stream, "close", None)
                if callable(close_candidates):
                    close_candidates()

    def __iter__(self) -> Iterator[JointSupplierPresentation]:
        yield from self._iterate(physical=False)

    def iter_compose_order(self) -> Iterator[JointSupplierPresentation]:
        _require(self.limit is None,
                 "grouped presentation iteration requires a complete atlas")
        yield from self._iterate(physical=True)

    def ids(self) -> Iterator[str]:
        query = "SELECT row_id FROM composition_presentations ORDER BY row_id"
        parameters: tuple[object, ...] = ()
        if self.limit is not None:
            query += " LIMIT ?"
            parameters = (self.limit,)
        with closing(sqlite3.connect(self.path)) as connection:
            self._check(connection)
            for row_id, in connection.execute(query, parameters):
                yield str(row_id)

    def id_at(self, index: int) -> str:
        if type(index) is not int:
            raise TypeError("row index must be an integer")
        size = len(self)
        if index < 0:
            index += size
        if index < 0 or index >= size:
            raise IndexError(index)
        with closing(sqlite3.connect(self.path)) as connection:
            self._check(connection)
            row = connection.execute(
                "SELECT row_id FROM composition_presentations "
                "ORDER BY row_id LIMIT 1 OFFSET ?", (index,),
            ).fetchone()
        if row is None:
            raise IndexError(index)
        return str(row[0])

    def get_by_id(self, row_id: str) -> JointSupplierPresentation:
        with closing(sqlite3.connect(self.path)) as connection:
            self._check(connection)
            row = connection.execute(
                "SELECT parent_id,category,flag,payload "
                "FROM composition_presentations "
                "WHERE row_id=?", (row_id,),
            ).fetchone()
        if row is None:
            raise KeyError(row_id)
        return self._decode(
            row_id, str(row[0]), row[3], str(row[1]), int(row[2]),
        )[0]

    def category_counts(self) -> tuple[tuple[str, int], ...]:
        query = (
            "SELECT category,COUNT(*) FROM (SELECT category FROM "
            "composition_presentations ORDER BY row_id"
        )
        parameters: tuple[object, ...] = ()
        if self.limit is not None:
            query += " LIMIT ?"
            parameters = (self.limit,)
        query += ") GROUP BY category ORDER BY category"
        with closing(sqlite3.connect(self.path)) as connection:
            self._check(connection)
            rows = connection.execute(query, parameters).fetchall()
        return tuple((str(name), int(count)) for name, count in rows)

    def flagged_category_counts(self) -> tuple[tuple[str, int], ...]:
        query = (
            "SELECT category,COUNT(*) FROM (SELECT category,flag FROM "
            "composition_presentations ORDER BY row_id"
        )
        parameters: tuple[object, ...] = ()
        if self.limit is not None:
            query += " LIMIT ?"
            parameters = (self.limit,)
        query += ") WHERE flag != 0 GROUP BY category ORDER BY category"
        with closing(sqlite3.connect(self.path)) as connection:
            self._check(connection)
            rows = connection.execute(query, parameters).fetchall()
        return tuple((str(name), int(count)) for name, count in rows)

    def __getitem__(self, index: int | slice) -> object:
        if isinstance(index, slice):
            return tuple(self)[index]
        return self.get_by_id(self.id_at(index))


class _CompositionResidualView(Sequence[CompositionResidual]):
    """Repeatable residual projection with no duplicated residual payload."""

    is_spooled = True

    def __init__(
        self, path: str | os.PathLike[str],
        presentations: _CompactPresentationView,
    ) -> None:
        self.path = str(Path(path).resolve())
        self.table = "composition_residual_index"
        self.presentations = presentations
        self.limit = presentations.limit
        self._generation, self._row_count = require_finalized_table(
            self.path, self.table,
        )

    def _check(self, connection: sqlite3.Connection | None = None) -> None:
        generation, _count = require_finalized_table(
            self.path, self.table, connection=connection,
        )
        if generation != self._generation:
            raise Plan27ComposeError(
                "composition residual projection changed after view creation"
            )

    def _selection(self, columns: str) -> tuple[str, tuple[object, ...]]:
        query = f"SELECT {columns} FROM composition_residual_index"
        parameters: tuple[object, ...] = ()
        if self.limit is not None:
            query += (
                " WHERE parent_id IN (SELECT row_id FROM "
                "composition_presentations ORDER BY row_id LIMIT ?)"
            )
            parameters = (self.limit,)
        query += " ORDER BY row_id"
        return query, parameters

    def __len__(self) -> int:
        inner, parameters = self._selection("row_id")
        with closing(sqlite3.connect(self.path)) as connection:
            self._check(connection)
            return int(connection.execute(
                "SELECT COUNT(*) FROM (" + inner + ")", parameters,
            ).fetchone()[0])

    def ids(self) -> Iterator[str]:
        query, parameters = self._selection("row_id")
        with closing(sqlite3.connect(self.path)) as connection:
            self._check(connection)
            for row_id, in connection.execute(query, parameters):
                yield str(row_id)

    def _derive(self, residual_id: str, presentation_id: str) -> CompositionResidual:
        result = _composition_residual(
            self.presentations.get_by_id(presentation_id)
        )
        _require(result is not None and result.residual_id == residual_id,
                 "residual projection does not match its presentation")
        return result

    def __iter__(self) -> Iterator[CompositionResidual]:
        query, parameters = self._selection("row_id,parent_id")
        with closing(sqlite3.connect(self.path)) as connection:
            self._check(connection)
            rows = connection.execute(query, parameters)
            for residual_id, presentation_id in rows:
                yield self._derive(str(residual_id), str(presentation_id))

    def iter_compose_order(self) -> Iterator[CompositionResidual]:
        """Derive residuals once per grouped presentation fibre."""

        _require(self.limit is None,
                 "grouped residual iteration requires a complete atlas")
        presentation_stream = self.presentations.iter_compose_order()
        try:
            with closing(sqlite3.connect(self.path)) as connection:
                self._check(connection)
                coordinates = connection.execute(
                    "SELECT row_id,parent_id,category FROM "
                    "composition_residual_index ORDER BY ordinal"
                )
                count = 0
                for presentation in presentation_stream:
                    residual = _composition_residual(presentation)
                    if residual is None:
                        continue
                    coordinate = coordinates.fetchone()
                    _require(
                        coordinate is not None
                        and str(coordinate[0]) == residual.residual_id
                        and str(coordinate[1])
                        == residual.presentation_id
                        and str(coordinate[2]) == residual.authority,
                        "physical residual projection changed identity or "
                        "parent",
                    )
                    count += 1
                    yield residual
                _require(
                    coordinates.fetchone() is None
                    and count == self._row_count,
                    "physical residual projection has an orphan or changed "
                    "row count",
                )
        finally:
            presentation_stream.close()

    def id_at(self, index: int) -> str:
        if type(index) is not int:
            raise TypeError("row index must be an integer")
        size = len(self)
        if index < 0:
            index += size
        if index < 0 or index >= size:
            raise IndexError(index)
        query, parameters = self._selection("row_id")
        query = "SELECT row_id FROM (" + query + ") LIMIT 1 OFFSET ?"
        with closing(sqlite3.connect(self.path)) as connection:
            self._check(connection)
            row = connection.execute(query, (*parameters, index)).fetchone()
        if row is None:
            raise IndexError(index)
        return str(row[0])

    def get_by_id(self, row_id: str) -> CompositionResidual:
        query, parameters = self._selection("row_id,parent_id")
        query = "SELECT parent_id FROM (" + query + ") WHERE row_id=?"
        with closing(sqlite3.connect(self.path)) as connection:
            self._check(connection)
            row = connection.execute(query, (*parameters, row_id)).fetchone()
        if row is None:
            raise KeyError(row_id)
        return self._derive(row_id, str(row[0]))

    def iter_parent(self, presentation_id: str) -> Iterator[CompositionResidual]:
        for row_id in self.iter_parent_ids(presentation_id):
            yield self._derive(row_id, presentation_id)

    def iter_parent_ids(self, presentation_id: str) -> Iterator[str]:
        """Yield raw projection IDs without regenerating the parent row."""

        with closing(sqlite3.connect(self.path)) as connection:
            self._check(connection)
            rows = connection.execute(
                "SELECT row_id FROM composition_residual_index "
                "WHERE parent_id=? ORDER BY row_id", (presentation_id,),
            ).fetchall()
        for row_id, in rows:
            yield str(row_id)

    def __getitem__(self, index: int | slice) -> object:
        if isinstance(index, slice):
            return tuple(self)[index]
        return self.get_by_id(self.id_at(index))


def _compile_joint_presentations_spooled(
    handoff: object, interface_atlas: object, schedule: TwoHopSchedule, *,
    cursor: object | None, max_rows: int | None,
    spool_path: str | os.PathLike[str],
    resume: bool = False, recover_uncheckpointed: bool = False,
) -> JointPresentationAtlas:
    source = _source_terms(handoff, interface_atlas)
    interfaces = _interface_by_demand(interface_atlas)
    protected = _protected(handoff)
    candidate_count = len(schedule.candidates)
    path = str(Path(spool_path).resolve())

    def meta(connection: sqlite3.Connection) -> dict[str, object]:
        try:
            rows = connection.execute(
                "SELECT key,value FROM plan27_meta "
                "WHERE scope='composition'"
            ).fetchall()
        except sqlite3.Error as error:
            raise Plan27ComposeError(
                "composition resume metadata is absent"
            ) from error
        import json
        return {str(key): json.loads(value) for key, value in rows}

    def write_meta(connection: sqlite3.Connection, **values: object) -> None:
        import json
        connection.executemany(
            "INSERT OR REPLACE INTO plan27_meta(scope,key,value) "
            "VALUES('composition',?,?)",
            tuple((key, json.dumps(value, sort_keys=True,
                                   separators=(",", ":")))
                  for key, value in values.items()),
        )

    candidate_ids = schedule.candidates.ids if hasattr(
        schedule.candidates, "ids"
    ) else lambda: (row.candidate_id for row in schedule.candidates)

    def candidate_id_at(offset: int) -> str | None:
        if offset < 0 or offset >= candidate_count:
            return None
        if hasattr(schedule.candidates, "id_at"):
            return str(schedule.candidates.id_at(offset))
        return str(schedule.candidates[offset].candidate_id)

    def candidate_at(offset: int) -> SecondSupplierCandidate:
        return schedule.candidates[offset]

    def write_checkpoint(
        connection: sqlite3.Connection, *, offset: int,
        presentation_count: int, residual_count: int,
        completed_candidate_id: str | None,
    ) -> None:
        import json
        values = {
            "checkpoint_candidate_offset": offset,
            "checkpoint_candidate_id": completed_candidate_id,
            "checkpoint_presentation_count": presentation_count,
            "checkpoint_residual_count": residual_count,
        }
        connection.executemany(
            "INSERT OR REPLACE INTO plan27_meta(scope,key,value) "
            "VALUES('composition',?,?)",
            tuple((key, json.dumps(value, sort_keys=True,
                                   separators=(",", ":")))
                  for key, value in values.items()),
        )

    def verify_boundary(
        connection: sqlite3.Connection, offset: int,
        presentation_count: int, residual_count: int,
    ) -> None:
        p = connection.execute(
            "SELECT COUNT(*),COALESCE(MAX(ordinal),0) "
            "FROM composition_presentations"
        ).fetchone()
        r = connection.execute(
            "SELECT COUNT(*),COALESCE(MAX(ordinal),0) "
            "FROM composition_residual_index"
        ).fetchone()
        _require(
            p == (presentation_count, presentation_count)
            and r == (residual_count, residual_count),
            "composition checkpoint counts or ordinals are forged",
        )
        expected_last = candidate_id_at(offset - 1)
        expected_next = candidate_id_at(offset)
        if offset:
            actual_last = connection.execute(
                "SELECT parent_id FROM composition_presentations "
                "ORDER BY ordinal DESC LIMIT 1"
            ).fetchone()
            _require(actual_last == (expected_last,),
                     "composition checkpoint is not a candidate boundary")
            candidate = candidate_at(offset - 1)
            interface = interfaces[candidate.demand_id]
            expected_rows = _candidate_presentations(
                candidate, source=source,
                target=_target(interface, handoff),
                r2=_r2(interface, handoff),
                protected_witness=protected,
            )
            expected_p = tuple(row.presentation_id for row in expected_rows)
            actual_p = tuple(str(row[0]) for row in connection.execute(
                "SELECT row_id FROM composition_presentations "
                "WHERE parent_id=? ORDER BY row_id", (expected_last,),
            ))
            _require(actual_p == expected_p,
                     "last committed candidate presentation group changed")
            expected_r = tuple(sorted(
                residual.residual_id for row in expected_rows
                if (residual := _composition_residual(row)) is not None
            ))
            # ``expected_p`` was independently regenerated above.  Scan the
            # residual projection against those exact presentation IDs
            # directly.  Joining through the unindexed regenerable parent
            # table makes SQLite build a full 19M-row automatic index during
            # legacy recovery even though the last fibre contains only a
            # bounded handful of presentations.
            placeholders = ",".join("?" for _row in expected_p)
            actual_r = tuple(str(row[0]) for row in connection.execute(
                "SELECT row_id FROM composition_residual_index "
                f"WHERE parent_id IN ({placeholders}) ORDER BY row_id",
                expected_p,
            ))
            _require(actual_r == expected_r,
                     "last committed candidate residual projection changed")
        _require(
            expected_next is None or offset < candidate_count,
            "composition checkpoint next-candidate binding is malformed",
        )

    with SQLiteSpool(path, durable=True) as spool:
        already_finalized = False
        recovery_vacuum_pending = False
        if not resume:
            spool.reset_regenerable("composition_presentations")
            spool.reset_projection("composition_residual_index")
            generations = dict(spool.connection.execute(
                "SELECT table_name,generation FROM plan27_spool_tables "
                "WHERE table_name IN "
                "('composition_presentations','composition_residual_index')"
            ))
            spool.connection.execute("BEGIN IMMEDIATE")
            write_meta(
                spool.connection, complete=False,
                schema="plan27_spooled_composition_v2",
                schedule_id=schedule.schedule_id,
                schedule_universe_id=schedule.universe_id,
                schedule_candidate_count=candidate_count,
                presentation_generation=generations[
                    "composition_presentations"
                ],
                residual_generation=generations[
                    "composition_residual_index"
                ],
            )
            write_checkpoint(
                spool.connection, offset=0, presentation_count=0,
                residual_count=0, completed_candidate_id=None,
            )
            spool.connection.commit()
            start_candidate = presentation_count = residual_count = 0
        else:
            values = meta(spool.connection)
            _require(values.get("schedule_id") == schedule.schedule_id,
                     "resume spool does not bind the exact schedule_id")
            schema = values.get("schema")
            if schema == "plan27_spooled_composition_v1":
                _require(
                    recover_uncheckpointed,
                    "uncheckpointed v1 composition requires explicit "
                    "recover_uncheckpointed=True",
                )
                states = dict(spool.connection.execute(
                    "SELECT table_name,lifecycle FROM plan27_spool_tables"
                ))
                _require(
                    states.get("composition_presentations") == "APPENDING"
                    and states.get("composition_residuals") == "APPENDING",
                    "legacy recovery requires two APPENDING populations",
                )
                # An interrupted transaction is rolled back by SQLite, but
                # the final committed parent is conservatively discarded: no
                # v1 checkpoint proves that its complete group was published.
                tail = spool.connection.execute(
                    "SELECT parent_id FROM composition_presentations "
                    "ORDER BY ordinal DESC LIMIT 1"
                ).fetchone()
                _require(tail is not None,
                         "legacy recovery spool has no committed rows")
                tail_id = str(tail[0])
                # Before shedding the repeated payloads, independently
                # regenerate every *committed* candidate fibre except the
                # conservatively discarded tail.  This is intentionally a
                # linear audit: an old uncheckpointed spool earns recovery;
                # its metadata alone is not trusted.
                presentation_cursor = iter(spool.connection.execute(
                    "SELECT row_id,parent_id,category,flag,payload "
                    "FROM composition_presentations ORDER BY ordinal"
                ))
                residual_cursor = iter(spool.connection.execute(
                    "SELECT row_id,parent_id,category,payload "
                    "FROM composition_residuals ORDER BY ordinal"
                ))
                actual = next(presentation_cursor, None)
                residual_actual = next(residual_cursor, None)
                validated_candidates = 0
                for recovery_candidate in schedule.candidates:
                    if actual is None:
                        break
                    recovery_interface = interfaces[
                        recovery_candidate.demand_id
                    ]
                    expected_group = _candidate_presentations(
                        recovery_candidate, source=source,
                        target=_target(recovery_interface, handoff),
                        r2=_r2(recovery_interface, handoff),
                        protected_witness=protected,
                    )
                    if not expected_group:
                        validated_candidates += 1
                        continue
                    _require(
                        str(actual[1]) == recovery_candidate.candidate_id,
                        "legacy presentation parents are not a canonical "
                        "schedule prefix",
                    )
                    if recovery_candidate.candidate_id == tail_id:
                        break
                    for expected in expected_group:
                        _require(
                            actual is not None
                            and str(actual[0]) == expected.presentation_id
                            and str(actual[1]) == expected.candidate_id
                            and str(actual[2]) == expected.authority
                            and bool(actual[3]) == expected.source_ready,
                            "legacy presentation coordinate changed before "
                            "recovery",
                        )
                        decoded = _decode_presentation(actual[4])
                        _require(
                            decoded.to_data() == expected.to_data(),
                            "legacy presentation payload changed before "
                            "recovery",
                        )
                        expected_residual = _composition_residual(expected)
                        if expected_residual is not None:
                            _require(
                                residual_actual is not None
                                and str(residual_actual[0])
                                == expected_residual.residual_id
                                and str(residual_actual[1])
                                == expected.presentation_id
                                and str(residual_actual[2])
                                == expected.authority,
                                "legacy residual coordinate changed before "
                                "recovery",
                            )
                            decoded_residual = _decode_residual(
                                residual_actual[3]
                            )
                            _require(
                                decoded_residual.to_data()
                                == expected_residual.to_data(),
                                "legacy residual payload changed before "
                                "recovery",
                            )
                            residual_actual = next(residual_cursor, None)
                        actual = next(presentation_cursor, None)
                    _require(
                        actual is None or str(actual[1])
                        != recovery_candidate.candidate_id,
                        "legacy candidate fibre has extra presentation rows",
                    )
                    validated_candidates += 1
                _require(
                    actual is not None and str(actual[1]) == tail_id,
                    "legacy recovery did not reach exactly one tail fibre",
                )
                presentation_cursor.close()  # release read locks before DDL
                residual_cursor.close()
                tail_presentation_ids = {
                    str(row[0]) for row in spool.connection.execute(
                        "SELECT row_id FROM composition_presentations "
                        "WHERE parent_id=?", (tail_id,),
                    )
                }
                _require(tail_presentation_ids,
                         "legacy recovery tail fibre is empty")
                _require(
                    residual_actual is None
                    or str(residual_actual[1]) in tail_presentation_ids,
                    "legacy residual stream has an extra pre-tail row",
                )
                tail_start = int(spool.connection.execute(
                    "SELECT MIN(ordinal) FROM composition_presentations "
                    "WHERE parent_id=?", (tail_id,),
                ).fetchone()[0])
                rogue_tail = spool.connection.execute(
                    "SELECT 1 FROM composition_presentations "
                    "WHERE ordinal>=? AND parent_id!=? LIMIT 1",
                    (tail_start, tail_id),
                ).fetchone()
                _require(rogue_tail is None,
                         "legacy recovery tail is not one contiguous fibre")
                spool.connection.execute("BEGIN IMMEDIATE")
                spool.connection.execute(
                    "DELETE FROM composition_residuals WHERE parent_id IN "
                    "(SELECT row_id FROM composition_presentations "
                    "WHERE parent_id=?)",
                    (tail_id,),
                )
                spool.connection.execute(
                    "DELETE FROM composition_presentations WHERE parent_id=?",
                    (tail_id,),
                )
                spool.connection.execute(
                    "CREATE TABLE composition_residual_index("
                    "ordinal INTEGER PRIMARY KEY,row_id TEXT NOT NULL,"
                    "parent_id TEXT NOT NULL,category TEXT,"
                    "flag INTEGER NOT NULL DEFAULT 0)"
                )
                spool.connection.execute(
                    "INSERT INTO composition_residual_index "
                    "SELECT ordinal,row_id,parent_id,category,flag "
                    "FROM composition_residuals ORDER BY ordinal"
                )
                spool.connection.execute("DROP TABLE composition_residuals")
                # The recovered presentation payload is equally
                # regenerable.  Normalize it to the v2 coordinate table
                # before resuming so the old repeated witness graphs release
                # their pages for the compact suffix and downstream stages.
                spool.connection.execute(
                    "CREATE TABLE composition_presentations_compact("
                    "ordinal INTEGER PRIMARY KEY,row_id TEXT NOT NULL,"
                    "parent_id TEXT NOT NULL,category TEXT,"
                    "flag INTEGER NOT NULL DEFAULT 0,payload BLOB)"
                )
                spool.connection.execute(
                    "INSERT INTO composition_presentations_compact "
                    "SELECT ordinal,row_id,parent_id,category,flag,NULL "
                    "FROM composition_presentations ORDER BY ordinal"
                )
                spool.connection.execute(
                    "DROP TABLE composition_presentations"
                )
                spool.connection.execute(
                    "ALTER TABLE composition_presentations_compact "
                    "RENAME TO composition_presentations"
                )
                spool.connection.execute(
                    "DELETE FROM plan27_spool_tables "
                    "WHERE table_name='composition_residuals'"
                )
                spool.connection.execute(
                    "INSERT INTO plan27_spool_tables VALUES"
                    "('composition_residual_index','APPENDING',1,NULL)"
                )
                spool._states.pop("composition_residuals", None)
                spool._states["composition_residual_index"] = "APPENDING"
                previous = spool.connection.execute(
                    "SELECT parent_id FROM composition_presentations "
                    "ORDER BY ordinal DESC LIMIT 1"
                ).fetchone()
                _require(previous is not None,
                         "legacy recovery discarded every candidate")
                previous_id = str(previous[0])
                start_candidate = 0
                for ordinal, identifier in enumerate(candidate_ids(), 1):
                    if str(identifier) == previous_id:
                        start_candidate = ordinal
                        break
                _require(start_candidate > 0,
                         "legacy recovery boundary is outside the schedule")
                presentation_count = int(spool.connection.execute(
                    "SELECT COUNT(*) FROM composition_presentations"
                ).fetchone()[0])
                residual_count = int(spool.connection.execute(
                    "SELECT COUNT(*) FROM composition_residual_index"
                ).fetchone()[0])
                generations = dict(spool.connection.execute(
                    "SELECT table_name,generation FROM plan27_spool_tables "
                    "WHERE table_name IN "
                    "('composition_presentations',"
                    "'composition_residual_index')"
                ))
                write_meta(
                    spool.connection, complete=False,
                    schema="plan27_spooled_composition_v2",
                    schedule_id=schedule.schedule_id,
                    schedule_universe_id=schedule.universe_id,
                    schedule_candidate_count=candidate_count,
                    presentation_generation=generations[
                        "composition_presentations"
                    ], residual_generation=generations[
                        "composition_residual_index"
                    ], recovered_v1=True,
                    recovery_vacuum_pending=True,
                    recovered_v1_validated_candidate_count=(
                        validated_candidates
                    ),
                    discarded_uncheckpointed_candidate_id=tail_id,
                )
                write_checkpoint(
                    spool.connection, offset=start_candidate,
                    presentation_count=presentation_count,
                    residual_count=residual_count,
                    completed_candidate_id=previous_id,
                )
                spool.connection.commit()
                recovery_vacuum_pending = True
            else:
                _require(schema == "plan27_spooled_composition_v2",
                         "composition resume schema is unsupported")
                _require(
                    values.get("schedule_universe_id") == schedule.universe_id
                    and values.get("schedule_candidate_count")
                    == candidate_count,
                    "resume spool changed its exact candidate universe",
                )
                states = dict(spool.connection.execute(
                    "SELECT table_name,lifecycle FROM plan27_spool_tables"
                ))
                lifecycles = (
                    states.get("composition_presentations"),
                    states.get("composition_residual_index"),
                )
                _require(
                    lifecycles in {
                        ("APPENDING", "APPENDING"),
                        ("FINALIZED", "FINALIZED"),
                    },
                    "resume requires matching APPENDING or FINALIZED "
                    "composition populations",
                )
                recovery_vacuum_pending = bool(
                    values.get("recovery_vacuum_pending", False)
                )
                generations = dict(spool.connection.execute(
                    "SELECT table_name,generation FROM plan27_spool_tables"
                ))
                _require(
                    values.get("presentation_generation")
                    == generations.get("composition_presentations")
                    and values.get("residual_generation")
                    == generations.get("composition_residual_index"),
                    "composition resume generation changed",
                )
                start_candidate = int(values.get(
                    "checkpoint_candidate_offset", -1,
                ))
                presentation_count = int(values.get(
                    "checkpoint_presentation_count", -1,
                ))
                residual_count = int(values.get(
                    "checkpoint_residual_count", -1,
                ))
                _require(0 <= start_candidate <= candidate_count,
                         "composition checkpoint offset is forged")
                _require(
                    values.get("checkpoint_candidate_id")
                    == candidate_id_at(start_candidate - 1)
                    ,
                    "composition checkpoint candidate binding is forged",
                )
                already_finalized = lifecycles[0] == "FINALIZED"
                _require(
                    already_finalized
                    or not bool(values.get("complete", False)),
                    "an appending composition cannot be marked complete",
                )
                if already_finalized:
                    _require(start_candidate == candidate_count,
                             "finalized resume has a nonterminal checkpoint")
                    catalog_counts = dict(spool.connection.execute(
                        "SELECT table_name,row_count FROM "
                        "plan27_spool_tables"
                    ))
                    _require(
                        catalog_counts.get("composition_presentations")
                        == presentation_count
                        and catalog_counts.get("composition_residual_index")
                        == residual_count,
                        "finalized resume catalog changed its checkpoint",
                    )
                else:
                    # Discard any rows written after the last atomic
                    # checkpoint in one durable rollback transaction.
                    spool.connection.execute("BEGIN IMMEDIATE")
                    spool.connection.execute(
                        "DELETE FROM composition_presentations WHERE ordinal>?",
                        (presentation_count,),
                    )
                    spool.connection.execute(
                        "DELETE FROM composition_residual_index WHERE ordinal>?",
                        (residual_count,),
                    )
                    spool.connection.commit()
            if recovery_vacuum_pending:
                # DROP releases pages internally but does not return them to
                # the filesystem.  VACUUM builds a new compact database and
                # atomically replaces the old one.  The pending marker makes
                # interruption harmless: reopen repeats this storage-only
                # operation before scientific enumeration resumes.
                spool.connection.execute("VACUUM")
                spool.connection.execute("BEGIN IMMEDIATE")
                write_meta(
                    spool.connection, recovery_vacuum_pending=False,
                    recovery_vacuum_complete=True,
                )
                spool.connection.commit()
            verify_boundary(
                spool.connection, start_candidate, presentation_count,
                residual_count,
            )

        processed_since_commit = 0
        candidate_stream = () if already_finalized else islice(
            schedule.candidates, start_candidate, None,
        )
        for candidate_ordinal, candidate in enumerate(
            candidate_stream, start_candidate,
        ):
            interface = interfaces[candidate.demand_id]
            for row in _candidate_presentations(
                candidate, source=source,
                target=_target(interface, handoff),
                r2=_r2(interface, handoff),
                protected_witness=protected,
            ):
                spool.insert_regenerable(
                    "composition_presentations", row_id=row.presentation_id,
                    parent_id=row.candidate_id, category=row.authority,
                    flag=row.source_ready, payload=b"",
                )
                presentation_count += 1
                residual = _composition_residual(row)
                if residual is not None:
                    spool.insert_projection(
                        "composition_residual_index",
                        row_id=residual.residual_id,
                        parent_id=row.presentation_id,
                        category=row.authority,
                    )
                    residual_count += 1
            processed_since_commit += 1
            if processed_since_commit == COMPOSITION_CHECKPOINT_CANDIDATES:
                write_checkpoint(
                    spool.connection, offset=candidate_ordinal + 1,
                    presentation_count=presentation_count,
                    residual_count=residual_count,
                    completed_candidate_id=candidate.candidate_id,
                )
                spool.connection.commit()
                processed_since_commit = 0
        if not already_finalized:
            write_checkpoint(
                spool.connection, offset=candidate_count,
                presentation_count=presentation_count,
                residual_count=residual_count,
                completed_candidate_id=candidate_id_at(candidate_count - 1),
            )
            spool.connection.commit()
            spool.finalize_many((
                "composition_presentations", "composition_residual_index",
            ))

    all_presentations = _CompactPresentationView(
        path, schedule, source=source, interfaces=interfaces,
        handoff=handoff, protected=protected,
    )
    total = len(all_presentations)
    universe_id = streamed_stable_digest(
        {
            "schema": "plan27_joint_presentation_universe_v1",
            "schedule_id": schedule.schedule_id,
        },
        sequences={"presentation_ids": all_presentations.ids},
    )
    start = _cursor_start(cursor, universe_id, total)
    stop = total if max_rows is None else min(total, start + max_rows)
    emitted = _CompactPresentationView(
        path, schedule, source=source, interfaces=interfaces,
        handoff=handoff, protected=protected,
        limit=None if stop == total else stop,
    )
    residuals = _CompositionResidualView(path, emitted)
    next_id = None if stop == total else all_presentations.id_at(stop)
    next_cursor = None if stop == total else SupplierCursor.create(
        offset=stop, total=total, next_candidate_id=next_id,
        universe_id=universe_id,
    )
    complete = next_cursor is None
    counts = emitted.category_counts()
    ready_counts = emitted.flagged_category_counts()
    payload = {
        "schema": "plan27_joint_presentation_atlas_identity_v1",
        "kind_counts": [list(row) for row in counts],
        "source_ready_kind_counts": [list(row) for row in ready_counts],
        "candidate_count": candidate_count,
        "presentation_universe_count": total,
        "complete": complete,
        "cursor": None if next_cursor is None else next_cursor.to_data(),
        "universe_id": universe_id,
    }
    atlas_id = streamed_stable_digest(
        payload,
        sequences={
            "presentation_ids": emitted.ids,
            "residual_ids": residuals.ids,
        },
    )
    with SQLiteSpool(path, durable=True) as spool:
        spool.set_meta(
            "composition", complete=complete, enumeration_complete=True,
            scientific_complete=complete, row_count=total,
            emitted_count=stop, residual_count=len(residuals),
            universe_id=universe_id, atlas_id=atlas_id,
        )
    return JointPresentationAtlas(
        emitted, residuals, counts, ready_counts, candidate_count, total,
        complete, next_cursor, universe_id, atlas_id,
    )


compile_composition_atlas = compile_joint_presentations


def compile_joint_presentations_spooled(
    handoff: object, interface_atlas: object, schedule: TwoHopSchedule, *,
    spool_path: str | os.PathLike[str], cursor: object | None = None,
    max_rows: int | None = None,
    resume: bool = False, recover_uncheckpointed: bool = False,
) -> JointPresentationAtlas:
    return compile_joint_presentations(
        handoff, interface_atlas, schedule, cursor=cursor,
        max_rows=max_rows, spool_path=spool_path, resume=resume,
        recover_uncheckpointed=recover_uncheckpointed,
    )


__all__ = [
    "AUTHORITIES", "CompositionResidual", "ExecutionUnit",
    "JointPresentationAtlas", "JointSupplierPresentation",
    "Plan27ComposeError", "compile_composition_atlas",
    "compile_joint_presentations", "compile_joint_presentations_spooled",
]
