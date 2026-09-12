#!/usr/bin/env python3
"""Occurrence replay for Plan 27's target-rooted two-supplier presentations.

The composition compiler works with exact ports.  This module is the stricter
coordinate layer: it reconstructs source occurrence bindings, keeps the three
presentation authorities distinct, materializes the literal target, and only
then invokes the unchanged Plan-26 collapsed-K4/chart/repair tail.

The public entry point deliberately accepts duck-typed records.  Plan 27's
enumeration records retain runtime pointers, but synthetic hostile tests use
small ``SimpleNamespace`` fixtures with the same semantic fields.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterator, Sequence as SequenceABC
from contextlib import closing
from dataclasses import dataclass, field, replace
from itertools import combinations, permutations, product
import hashlib
import json
import os
import pickle
import sqlite3
import tempfile
import zlib
from types import SimpleNamespace
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness, term_sum
from u3_branch import stable_digest
from u3_plan27_spool import (
    finalize_append_tables, register_append_tables, require_finalized_table,
)
from u3_plan26_replay import (
    GroundedOccurrence, GroundingStage, GroundingState,
    _anchors_live as _plan26_anchors_live,
    _apply as _plan26_apply,
    _chart as _plan26_chart,
    _chart_resources as _plan26_chart_resources,
    _collision_columns as _plan26_collision_columns,
    _protected_live as _plan26_protected_live,
    _source_state as _plan26_source_state,
    _target_checkpoint as _plan26_target_checkpoint,
)


AUTHORITIES = ("sequential", "atomic_pair_plus_service", "fully_atomic")
MAX_PEAK_WEIGHT = 32


class Plan27ReplayError(ValueError):
    """A presentation changed its exact or occurrence-level semantics."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan27ReplayError(message)


def _field(value: object, name: str, default: object = None) -> object:
    if isinstance(value, Mapping):
        return value.get(name, default)
    return getattr(value, name, default)


def _rows(value: object, *names: str) -> Sequence[object]:
    for name in names:
        rows = _field(value, name)
        if isinstance(rows, SequenceABC) and not isinstance(
            rows, (str, bytes, bytearray)
        ):
            return rows
    return ()


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _identifier(value: object, *names: str) -> str:
    for name in names:
        result = _field(value, name)
        if _valid_id(result):
            return str(result)
    raise Plan27ReplayError(
        f"{type(value).__name__} has no stable identifier in {names}"
    )


def _operation(value: object) -> object:
    return _field(value, "operation", value)


def _terms(value: object, name: str, *, allow_empty: bool = False) -> tuple[TermWitness, ...]:
    rows = tuple(_field(_operation(value), name, ()))
    _require(
        (allow_empty or bool(rows)) and all(type(row) is TermWitness for row in rows),
        f"{name} lost literal TermWitness values",
    )
    return rows


def _canonical_terms(values: Iterable[TermWitness]) -> tuple[TermWitness, ...]:
    return tuple(sorted(values, key=lambda row: (row.term_key, row.term_sha256)))


def _counter(values: Iterable[TermWitness]) -> tuple[tuple[str, int], ...]:
    return tuple(sorted(Counter(row.term_sha256 for row in values).items()))


def _plan26_handoff(value: object) -> object:
    return _field(value, "plan26_handoff", value)


def _presentation_id(value: object) -> str:
    return _identifier(value, "presentation_id", "join_id", "candidate_id")


def _authority(value: object) -> str:
    authority = str(_field(value, "authority", ""))
    aliases = {
        "atomic_pair": "atomic_pair_plus_service",
        "pair_atomic": "atomic_pair_plus_service",
        "atomic": "fully_atomic",
        "fused": "fully_atomic",
    }
    authority = aliases.get(authority, authority)
    _require(authority in AUTHORITIES, "presentation authority is not declared")
    return authority


@dataclass(frozen=True, slots=True)
class AtomicComponent:
    component_id: str
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    member_slot_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ExecutionUnit:
    unit_id: str
    kind: str
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    member_slot_ids: tuple[str, ...]
    resource_ids: tuple[str, ...]
    components: tuple[AtomicComponent, ...] = field(
        default=(), compare=False, repr=False,
    )

    @property
    def operation(self) -> object:
        return SimpleNamespace(
            operation_id=self.unit_id,
            required_terms=self.required_terms,
            produced_terms=self.produced_terms,
        )

    def to_data(self) -> dict[str, object]:
        return {
            "unit_id": self.unit_id, "kind": self.kind,
            "required_counter": [list(row) for row in _counter(self.required_terms)],
            "produced_counter": [list(row) for row in _counter(self.produced_terms)],
            "member_slot_ids": list(self.member_slot_ids),
            "resource_ids": list(self.resource_ids),
            "component_ids": [row.component_id for row in self.components],
        }


def _unit(value: object, ordinal: int) -> ExecutionUnit:
    operation = _operation(value)
    identifier = None
    for name in ("unit_id", "execution_id", "slot_id", "operation_id",
                 "service_id", "relation_id"):
        candidate = _field(value, name, _field(operation, name))
        if _valid_id(candidate):
            identifier = str(candidate)
            break
    _require(identifier is not None, "execution unit has no stable identity")
    kind = str(_field(value, "kind", _field(value, "role", "operation")))
    members = tuple(str(row) for row in _field(
        value, "member_slot_ids", (_field(value, "slot_id", identifier),),
    ))
    resources = tuple(sorted(str(row) for row in _field(
        value, "resource_ids", _field(value, "linear_resource_ids", ()),
    )))
    required = _terms(operation, "required_terms", allow_empty=True)
    produced = _terms(operation, "produced_terms", allow_empty=True)
    _require(required or produced, "execution unit has an empty equality")
    _require(term_sum(required) == term_sum(produced),
             "execution unit is not exact in 729 coordinates")
    return ExecutionUnit(
        identifier, kind, required, produced, tuple(sorted(set(members))),
        resources,
    )


def _atomic_components(
    presentation: object, member_slot_ids: Sequence[str],
) -> tuple[AtomicComponent, ...]:
    """Rebuild connected exterior components from literal cancellation ports."""

    members = set(member_slot_ids)
    slots = tuple(row for row in _rows(
        presentation, "operation_slots", "slots", "operations",
    ) if str(_field(row, "slot_id", _field(row, "execution_id", ""))) in members)
    if not slots:
        return ()
    by_id = {str(_field(row, "slot_id", _field(
        row, "execution_id", "",
    ))): row for row in slots}
    adjacent = {identifier: set() for identifier in by_id}
    edges = tuple(row for row in _rows(
        presentation, "cancellation_edges", "internal_bindings",
    ) if str(_field(_field(row, "producer"), "slot_id", "")) in members
              and str(_field(_field(row, "consumer"), "slot_id", "")) in members)
    bound_produced = set()
    bound_required = set()
    for edge in edges:
        producer = _field(edge, "producer")
        consumer = _field(edge, "consumer")
        left = str(_field(producer, "slot_id"))
        right = str(_field(consumer, "slot_id"))
        adjacent[left].add(right)
        adjacent[right].add(left)
        bound_produced.add(str(_field(producer, "port_id")))
        bound_required.add(str(_field(consumer, "port_id")))
    unseen = set(by_id)
    components = []
    while unseen:
        seed = min(unseen)
        stack = [seed]
        component_ids = set()
        while stack:
            item = stack.pop()
            if item in component_ids:
                continue
            component_ids.add(item)
            stack.extend(adjacent[item] - component_ids)
        unseen -= component_ids
        required = []
        produced = []
        for slot_id in component_ids:
            slot = by_id[slot_id]
            required_ports = _rows(slot, "required_ports")
            produced_ports = _rows(slot, "produced_ports")
            if required_ports:
                required.extend(_field(row, "witness") for row in required_ports
                                if str(_field(row, "port_id")) not in bound_required)
            else:
                required.extend(_terms(slot, "required_terms", allow_empty=True))
            if produced_ports:
                produced.extend(_field(row, "witness") for row in produced_ports
                                if str(_field(row, "port_id")) not in bound_produced)
            else:
                produced.extend(_terms(slot, "produced_terms", allow_empty=True))
        required_rows = _canonical_terms(required)
        produced_rows = _canonical_terms(produced)
        _require(term_sum(required_rows) == term_sum(produced_rows),
                 "atomic connected component is not an exact equality")
        member_rows = tuple(sorted(component_ids))
        components.append(AtomicComponent(
            stable_digest({
                "schema": "plan27_atomic_component_v1",
                "members": list(member_rows),
                "required": [row.term_sha256 for row in required_rows],
                "produced": [row.term_sha256 for row in produced_rows],
            }), required_rows, produced_rows, member_rows,
        ))
    return tuple(sorted(components, key=lambda row: row.component_id))


def _slot_units(presentation: object) -> tuple[ExecutionUnit, ...]:
    slots = _rows(presentation, "operation_slots", "slots", "operations")
    return tuple(_unit(row, ordinal) for ordinal, row in enumerate(slots))


def _execution_units(presentation: object) -> tuple[ExecutionUnit, ...]:
    """Recover authority-preserving executable units.

    Sequential rows may use their operation slots directly.  A fully atomic
    row is one exterior unit.  Atomic-pair rows *must* expose their two units;
    treating their total exterior as one unit would silently promote them to
    fully atomic authority.
    """

    authority = _authority(presentation)
    explicit = _rows(presentation, "execution_units", "authority_units")
    if explicit:
        units = tuple(_unit(row, ordinal) for ordinal, row in enumerate(explicit))
    elif authority == "sequential":
        units = _slot_units(presentation)
    elif authority == "fully_atomic":
        required = tuple(_field(presentation, "external_required_terms", ()))
        produced = tuple(_field(presentation, "external_produced_terms", ()))
        _require(
            all(type(row) is TermWitness for row in (*required, *produced)),
            "fully atomic exterior lost full witnesses",
        )
        identifier = stable_digest({
            "schema": "plan27_fully_atomic_execution_unit_v1",
            "presentation_id": _presentation_id(presentation),
            "required": [row.term_sha256 for row in required],
            "produced": [row.term_sha256 for row in produced],
        })
        members = tuple(sorted(str(_field(row, "slot_id", _field(
            row, "execution_id", ordinal,
        ))) for ordinal, row in enumerate(_rows(
            presentation, "operation_slots", "slots", "operations",
        ))))
        units = (ExecutionUnit(
            identifier, "fully_atomic", _canonical_terms(required),
            _canonical_terms(produced), members, (),
        ),)
    else:
        raise Plan27ReplayError(
            "atomic-pair presentation omitted its authority-preserving execution units"
        )
    expected = {
        "sequential": 3,
        "atomic_pair_plus_service": 2,
        "fully_atomic": 1,
    }[authority]
    # Synthetic controls may deliberately exercise a smaller sequential
    # equality; live two-supplier rows name three slots.  The atomic counts,
    # however, define their authority and may never be weakened.
    if authority != "sequential" or len(_slot_units(presentation)) >= 3:
        _require(len(units) == expected,
                 "execution-unit count disagrees with presentation authority")
    _require(len({row.unit_id for row in units}) == len(units),
             "execution units repeat an execution identity")
    units = tuple(replace(
        row, components=_atomic_components(presentation, row.member_slot_ids)
    ) if len(row.member_slot_ids) > 1 else row for row in units)
    for row in units:
        if row.components:
            _require(
                Counter(witness for component in row.components
                        for witness in component.required_terms)
                == Counter(row.required_terms)
                and Counter(witness for component in row.components
                            for witness in component.produced_terms)
                == Counter(row.produced_terms),
                "atomic component partition changes its unit exterior",
            )
    return units


def _ordered_units(presentation: object, units: Sequence[ExecutionUnit]) -> tuple[ExecutionUnit, ...]:
    raw = tuple(_field(presentation, "order", ()))
    if not raw:
        _require(len(units) == 1, "multi-unit presentation omitted its order")
        return tuple(units)
    by_id = {row.unit_id: row for row in units}
    by_member = {
        member: row for row in units for member in row.member_slot_ids
    }
    result = []
    for item in raw:
        identifier = str(_field(item, "unit_id", _field(
            item, "slot_id", item,
        )))
        unit = by_id.get(identifier, by_member.get(identifier))
        _require(unit is not None, "presentation order names an unknown execution unit")
        if not result or result[-1] != unit:
            result.append(unit)
    _require(set(result) == set(units) and len(result) == len(units),
             "presentation order loses or duplicates an execution unit")
    return tuple(result)


def _cross_unit_cycle(
    presentation: object, ordered_units: Sequence[ExecutionUnit],
) -> bool:
    """Reject an internal edge that runs backwards between executable units."""

    positions = {
        member: ordinal for ordinal, unit in enumerate(ordered_units)
        for member in unit.member_slot_ids
    }
    for edge in _rows(presentation, "cancellation_edges", "internal_bindings"):
        producer = str(_field(_field(edge, "producer"), "slot_id", ""))
        consumer = str(_field(_field(edge, "consumer"), "slot_id", ""))
        if producer not in positions or consumer not in positions:
            return True
        if positions[producer] > positions[consumer]:
            return True
    return False


def _binding_choices(
    occurrences: Sequence[GroundedOccurrence], required: Sequence[TermWitness],
) -> tuple[tuple[GroundedOccurrence, ...], ...]:
    """Enumerate injective literal bindings, preserving owner alternatives."""

    groups: list[tuple[TermWitness, int]] = []
    for witness in required:
        for index, (known, count) in enumerate(groups):
            if known == witness:
                groups[index] = (known, count + 1)
                break
        else:
            groups.append((witness, 1))
    choices = []
    for witness, count in groups:
        matches = tuple(row for row in occurrences if row.witness == witness)
        if len(matches) < count:
            return ()
        choices.append(tuple(combinations(matches, count)))
    result = []
    for selected_groups in product(*choices):
        selected = tuple(sorted(
            (row for group in selected_groups for row in group),
            key=lambda row: row.occurrence_id,
        ))
        if len({row.occurrence_id for row in selected}) == len(selected):
            result.append(selected)
    return tuple(sorted(result, key=lambda rows: tuple(
        row.occurrence_id for row in rows
    )))


def _component_binding_choices(
    occurrences: Sequence[GroundedOccurrence],
    components: Sequence[AtomicComponent],
) -> tuple[tuple[tuple[GroundedOccurrence, ...], ...], ...]:
    """Enumerate source bindings while retaining their component assignment."""

    ports_by_witness: list[tuple[TermWitness, list[int]]] = []
    for component_index, component in enumerate(components):
        for witness in component.required_terms:
            for known, indices in ports_by_witness:
                if known == witness:
                    indices.append(component_index)
                    break
            else:
                ports_by_witness.append((witness, [component_index]))
    axes = []
    for witness, component_indices in ports_by_witness:
        matches = tuple(row for row in occurrences if row.witness == witness)
        if len(matches) < len(component_indices):
            return ()
        axes.append((component_indices, tuple(permutations(
            matches, len(component_indices),
        ))))
    output = []
    for selected_axes in product(*(axis for _indices, axis in axes)):
        rows: list[list[GroundedOccurrence]] = [list() for _ in components]
        used = set()
        valid = True
        for (component_indices, _axis), selected in zip(
            axes, selected_axes, strict=True,
        ):
            for component_index, occurrence in zip(
                component_indices, selected, strict=True,
            ):
                if occurrence.occurrence_id in used:
                    valid = False
                    break
                used.add(occurrence.occurrence_id)
                rows[component_index].append(occurrence)
        if valid:
            output.append(tuple(tuple(sorted(
                component_rows, key=lambda row: row.occurrence_id,
            )) for component_rows in rows))
    unique = {
        tuple(tuple(row.occurrence_id for row in component) for component in rows): rows
        for rows in output
    }
    return tuple(unique[key] for key in sorted(unique))


def _make_stage(
    *, name: str, operation_id: str, before: GroundingState,
    after: GroundingState | None, selected: Sequence[GroundedOccurrence] = (),
    produced: Sequence[GroundedOccurrence] = (),
    missing: Sequence[TermWitness] = (), collisions: Sequence[int] = (),
    reason: str,
) -> GroundingStage:
    assignments = tuple(sorted((
        row.occurrence_id, row.owners, row.parent_occurrence_ids
    ) for row in produced))
    return GroundingStage(
        name, operation_id, before.state_id,
        None if after is None else after.state_id,
        tuple(sorted(row.occurrence_id for row in selected)),
        tuple(sorted(row.occurrence_id for row in produced)),
        tuple(sorted(row.term_sha256 for row in missing)),
        tuple(sorted(set(int(row) for row in collisions))), reason,
        (), assignments, tuple(produced),
    )


def _apply_unit(
    state: GroundingState, unit: ExecutionUnit, *, authority: str,
    used_supplier_resources: frozenset[str], target: TermWitness,
    relation_id: str, g_slot_id: str | None,
) -> tuple[tuple[GroundingState, GroundingStage, frozenset[str]], ...]:
    overlap = used_supplier_resources & frozenset(unit.resource_ids)
    if overlap:
        return ()
    if unit.components:
        component_bindings = _component_binding_choices(
            state.occurrences, unit.components,
        )
        bindings_with_components = tuple((
            tuple(row for component in rows for row in component), rows,
        ) for rows in component_bindings)
    else:
        bindings_with_components = tuple((rows, (rows,)) for rows in
                                         _binding_choices(
                                             state.occurrences,
                                             unit.required_terms,
                                         ))
    if not bindings_with_components:
        return ()
    rows = []
    for selected, selected_by_component in bindings_with_components:
        selected_ids = {row.occurrence_id for row in selected}
        working = [row for row in state.occurrences
                   if row.occurrence_id not in selected_ids]
        output = []
        component_rows = unit.components or (AtomicComponent(
            unit.unit_id, unit.required_terms, unit.produced_terms,
            unit.member_slot_ids,
        ),)
        ordinal = 0
        for component, component_selected in zip(
            component_rows, selected_by_component, strict=True,
        ):
            owners = tuple(sorted({owner for row in component_selected
                                   for owner in row.owners}))
            if component.produced_terms and not owners:
                output = []
                break
            parent_ids = tuple(sorted(
                row.occurrence_id for row in component_selected
            ))
            for witness in component.produced_terms:
                row = GroundedOccurrence.create(
                    witness=witness, owners=owners,
                    origin=("fully_atomic" if authority == "fully_atomic"
                            else "atomic_pair" if unit.kind.startswith("atomic")
                            else "supplier_or_atom"),
                    # A fused unit is still required to preserve the designated
                    # G output port.  Its other exterior outputs belong to the
                    # fused unit, but literal d602 retains G as producer.
                    producer_id=(
                        relation_id
                        if witness == target and (
                            g_slot_id is None or g_slot_id in unit.member_slot_ids
                        ) else unit.unit_id
                    ),
                    ordinal=ordinal, parent_occurrence_ids=parent_ids,
                )
                ordinal += 1
                output.append(row)
                working.append(row)
        if not output and unit.produced_terms:
            continue
        peak = max(state.peak_weight, len(working))
        collisions = _plan26_collision_columns(working)
        if len(working) > MAX_PEAK_WEIGHT or collisions:
            continue
        after = GroundingState.create(
            occurrences=working, formal_discharged=state.formal_discharged,
            remaining_resources=state.remaining_resources,
            used_resources=state.used_resources,
            peak_weight=peak, path_ids=(*state.path_ids, unit.unit_id),
            parent=state,
        )
        _require(term_sum(state.witnesses) == term_sum(after.witnesses),
                 "execution unit changed the source tensor")
        stage = _make_stage(
            name=unit.kind, operation_id=unit.unit_id, before=state,
            after=after, selected=selected, produced=output,
            collisions=(), reason="applied",
        )
        rows.append((
            after, stage,
            frozenset((*used_supplier_resources, *unit.resource_ids)),
        ))
    return tuple(rows)


@dataclass(frozen=True, slots=True)
class PresentationReplay:
    presentation_id: str
    relation_id: str
    demand_id: str
    authority: str
    source_ready: bool
    occurrence_applicable: bool
    materialized: bool
    collapsed_boundary_ready: bool
    collapsed_boundary_failure: str | None
    target_occurrence_id: str | None
    first_failure: str | None
    missing_witness_ids: tuple[str, ...]
    collision_columns: tuple[int, ...]
    protected_m_preserved: bool
    anchor_preserved: bool
    supplier_resource_ids: tuple[str, ...]
    stages: tuple[GroundingStage, ...]
    checkpoint: GroundingState | None = field(compare=False, repr=False)
    cost: tuple[int, int, int, int, int]
    replay_id: str

    @property
    def residual(self) -> Mapping[str, object]:
        return {
            "relation_id": self.relation_id, "demand_id": self.demand_id,
            "authority": self.authority,
            "missing_witness_ids": self.missing_witness_ids,
            "collision_columns": self.collision_columns,
            "protected_m_preserved": self.protected_m_preserved,
            "anchor_preserved": self.anchor_preserved,
            "supplier_resource_ids": self.supplier_resource_ids,
            "owner_state": () if self.checkpoint is None else tuple(sorted((
                row.occurrence_id, row.witness.term_sha256, row.owners,
                row.parent_occurrence_ids,
            ) for row in self.checkpoint.occurrences)),
            "unfinished_suffix": (
                ("materialize", "collapsed_k4", "chart", "repair")
                if not self.materialized else
                ("collapsed_k4", "chart", "repair")
            ),
        }

    def to_data(self, *, include_state: bool = False) -> dict[str, object]:
        return {
            "presentation_id": self.presentation_id,
            "relation_id": self.relation_id, "demand_id": self.demand_id,
            "authority": self.authority, "source_ready": self.source_ready,
            "occurrence_applicable": self.occurrence_applicable,
            "materialized": self.materialized,
            "collapsed_boundary_ready": self.collapsed_boundary_ready,
            "collapsed_boundary_failure": self.collapsed_boundary_failure,
            "target_occurrence_id": self.target_occurrence_id,
            "first_failure": self.first_failure,
            "missing_witness_ids": list(self.missing_witness_ids),
            "collision_columns": list(self.collision_columns),
            "protected_m_preserved": self.protected_m_preserved,
            "anchor_preserved": self.anchor_preserved,
            "supplier_resource_ids": list(self.supplier_resource_ids),
            "stages": [row.to_data() for row in self.stages],
            "checkpoint_state_id": (
                None if self.checkpoint is None else self.checkpoint.state_id
            ),
            "checkpoint": (
                self.checkpoint.to_data(include_occurrences=True)
                if include_state and self.checkpoint is not None else None
            ),
            "cost": list(self.cost), "replay_id": self.replay_id,
        }


def _replay_id(values: Mapping[str, object]) -> str:
    return stable_digest({
        "schema": "plan27_presentation_replay_v1", **dict(values),
    })


def _missing_external(
    source: Sequence[GroundedOccurrence], required: Sequence[TermWitness],
) -> tuple[str, ...]:
    available = Counter(row.witness for row in source)
    needed = Counter(required)
    return tuple(sorted(
        witness.term_sha256 for witness, count in (needed - available).items()
        for _ordinal in range(count)
    ))


def _failed_prefix(
    presentation: object, *, authority: str, source_ready: bool,
    failure: str, missing: Sequence[str] = (), stages: Sequence[GroundingStage] = (),
    checkpoint: GroundingState | None = None, protected: bool = False,
    anchor: bool = False, resources: Sequence[str] = (),
) -> PresentationReplay:
    values = {
        "presentation_id": _presentation_id(presentation),
        "relation_id": str(_field(presentation, "relation_id")),
        "demand_id": str(_field(presentation, "demand_id", "")),
        "authority": authority, "source_ready": source_ready,
        "occurrence_applicable": False, "materialized": False,
        "collapsed_boundary_ready": False,
        "collapsed_boundary_failure": None, "target_occurrence_id": None,
        "first_failure": failure,
        "missing_witness_ids": tuple(sorted(missing)),
        "collision_columns": tuple(sorted({column for stage in stages
                                           for column in stage.collision_columns})),
        "protected_m_preserved": protected, "anchor_preserved": anchor,
        "supplier_resource_ids": tuple(sorted(set(resources))),
        "stages": tuple(stages), "checkpoint": checkpoint,
        "cost": (2, 0 if checkpoint is None else checkpoint.peak_weight,
                 len(missing), 0, 1),
    }
    digest_values = {
        key: value for key, value in values.items()
        if key not in {"checkpoint", "stages"}
    }
    digest_values["stage_ids"] = [row.to_data() for row in stages]
    return PresentationReplay(**values, replay_id=_replay_id(digest_values))


def _prefix_replays(handoff: object, presentation: object) -> tuple[PresentationReplay, ...]:
    source, protected_id, anchor_ids = _plan26_source_state(handoff)
    authority = _authority(presentation)
    relation_id = str(_field(presentation, "relation_id"))
    target = _field(handoff, "target_witness")
    _require(all(
        row.witness.column != target.column for row in source.occurrences
    ), "source contains a premature target-column occupant")
    _require(
        str(_field(presentation, "target_producer_relation_id", relation_id))
        == relation_id,
        "presentation changes designated target provenance",
    )
    slots = _rows(presentation, "operation_slots", "slots", "operations")
    g_slots = tuple(row for row in slots if str(_field(row, "role", "")) == "G")
    if slots:
        _require(len(g_slots) == 1, "presentation has no unique designated G slot")
        g_slot = g_slots[0]
        g_slot_id = str(_field(g_slot, "slot_id", _field(
            g_slot, "execution_id", "",
        )))
        g_operation = _operation(g_slot)
        _require(
            _identifier(g_operation, "operation_id", "relation_id") == relation_id
            and sum(row == target for row in _terms(
                g_operation, "produced_terms", allow_empty=True,
            )) == 1,
            "designated G slot does not literally produce the target",
        )
    else:
        g_slot_id = None
    units: tuple[ExecutionUnit, ...] | None = None
    raw_external_required = _field(
        presentation, "external_required_terms", None,
    )
    raw_external_produced = _field(
        presentation, "external_produced_terms", None,
    )
    if raw_external_required is None or raw_external_produced is None:
        units = _execution_units(presentation)
        raw_external_required = tuple(
            row for unit in units for row in unit.required_terms
        )
        raw_external_produced = tuple(
            row for unit in units for row in unit.produced_terms
        )
    external_required = tuple(raw_external_required)
    _require(all(type(row) is TermWitness for row in external_required),
             "presentation exterior lost exact witnesses")
    external_produced = tuple(raw_external_produced)
    _require(all(type(row) is TermWitness for row in external_produced),
             "presentation exterior lost exact produced witnesses")
    _require(term_sum(external_required) == term_sum(external_produced),
             "presentation exterior is not an exact 729-coordinate equality")
    target_from_literal_g_port = _field(
        presentation, "target_from_g", True,
    ) is not False
    if slots:
        bound_produced_ids = {
            str(_field(_field(edge, "producer"), "port_id"))
            for edge in _rows(
                presentation, "cancellation_edges", "internal_bindings",
            )
        }
        target_ports = tuple(
            (slot, port)
            for slot in slots
            for port in _rows(slot, "produced_ports")
            if str(_field(port, "port_id")) not in bound_produced_ids
            and _field(port, "witness") == target
        )
        services_touch_target = any(
            _field(port, "witness") == target
            for slot in slots if slot is not g_slot
            for port in (
                *_rows(slot, "required_ports"),
                *_rows(slot, "produced_ports"),
            )
        )
        target_from_literal_g_port = (
            len(target_ports) == 1
            and str(_field(target_ports[0][0], "slot_id")) == g_slot_id
            and not services_touch_target
        )
    target_count = sum(row == target for row in external_produced)
    raw_service_resources = tuple(sorted(
        str(identifier)
        for slot in slots if str(_field(slot, "role", "")) != "G"
        for identifier in _field(
            slot, "resource_ids",
            _field(_operation(slot), "resource_ids", ()),
        )
    ))
    if target_count != 1 or not target_from_literal_g_port:
        return (_failed_prefix(
            presentation, authority=authority, source_ready=False,
            failure="target_provenance_or_multiplicity",
            checkpoint=source,
            protected=_plan26_protected_live(source, protected_id),
            anchor=_plan26_anchors_live(source, anchor_ids),
            resources=raw_service_resources,
        ),)

    missing = _missing_external(source.occurrences, external_required)
    source_ready = not missing
    if not source_ready:
        return (_failed_prefix(
            presentation, authority=authority, source_ready=False,
            failure="external_source_prerequisite_absent", missing=missing,
            checkpoint=source,
            protected=_plan26_protected_live(source, protected_id),
            anchor=_plan26_anchors_live(source, anchor_ids),
        ),)

    if units is None:
        units = _execution_units(presentation)
    ordered = _ordered_units(presentation, units)
    if not slots:
        # Small synthetic controls omit physical slots.  Their designated G
        # is the relation unit when present, or the sole fused unit.
        g_slot_id = next((
            member for unit in units for member in unit.member_slot_ids
            if member == "G" or unit.unit_id == relation_id
        ), None)
    service_resources = tuple(identifier for unit in units
                              for identifier in unit.resource_ids)
    source_authority_failure = (
        "disconnected_or_deletable_spectator"
        if (_field(presentation, "first_service_essential", True) is False
            or _field(presentation, "second_service_essential", True) is False)
        else "not_target_or_r2_rooted"
        if _field(presentation, "component_rooted", True) is False
        else "ownerless_atomic_component"
        if _field(presentation, "ownerless_component", False) is True
        else "directed_cycle_not_sequential"
        if authority != "fully_atomic" and _cross_unit_cycle(
            presentation, ordered,
        )
        else None
    )
    if source_authority_failure is not None:
        return (_failed_prefix(
            presentation, authority=authority, source_ready=False,
            failure=source_authority_failure, checkpoint=source,
            protected=_plan26_protected_live(source, protected_id),
            anchor=_plan26_anchors_live(source, anchor_ids),
            resources=service_resources,
        ),)
    if (len(service_resources) != len(set(service_resources))
            or _field(presentation, "resource_reuse", False) is True):
        return (_failed_prefix(
            presentation, authority=authority, source_ready=True,
            failure="linear_resource_reuse", checkpoint=source,
            protected=_plan26_protected_live(source, protected_id),
            anchor=_plan26_anchors_live(source, anchor_ids),
            resources=service_resources,
        ),)

    branches: tuple[tuple[GroundingState, tuple[GroundingStage, ...], frozenset[str]], ...]
    branches = ((source, (), frozenset()),)
    for unit in ordered:
        next_rows = []
        for state, stages, resources in branches:
            for after, stage, after_resources in _apply_unit(
                state, unit, authority=authority,
                used_supplier_resources=resources,
                target=target, relation_id=relation_id,
                g_slot_id=g_slot_id,
            ):
                if not _plan26_protected_live(after, protected_id):
                    continue
                if not _plan26_anchors_live(after, anchor_ids):
                    continue
                target_column = tuple(row for row in after.occurrences
                                      if row.witness.column == target.column)
                if target_column and not (
                    len(target_column) == 1
                    and target_column[0].witness == target
                    and target_column[0].producer_id == relation_id
                ):
                    continue
                next_rows.append((after, (*stages, stage), after_resources))
        branches = tuple(next_rows)
        if not branches:
            return (_failed_prefix(
                presentation, authority=authority, source_ready=True,
                failure="occurrence_or_resource_application_failed",
                checkpoint=source,
                protected=_plan26_protected_live(source, protected_id),
                anchor=_plan26_anchors_live(source, anchor_ids),
            ),)

    result = []
    r2 = next(row for row in _terms(
        _field(handoff, "collapsed_operation"), "required_terms",
    ) if row != target)
    for state, stages, resources in branches:
        checkpoint, reason, target_occurrence_id = _plan26_target_checkpoint(
            state, handoff,
        )
        if checkpoint is None:
            result.append(_failed_prefix(
                presentation, authority=authority, source_ready=True,
                failure=reason, stages=stages, checkpoint=state,
                protected=_plan26_protected_live(state, protected_id),
                anchor=_plan26_anchors_live(state, anchor_ids),
                resources=resources,
            ))
            continue
        target_rows = tuple(row for row in checkpoint.occurrences
                            if row.occurrence_id == target_occurrence_id)
        if len(target_rows) != 1 or target_rows[0].producer_id != relation_id:
            result.append(_failed_prefix(
                presentation, authority=authority, source_ready=True,
                failure="target_not_produced_by_designated_G", stages=stages,
                checkpoint=checkpoint, protected=True, anchor=True,
                resources=resources,
            ))
            continue
        collisions = _plan26_collision_columns(checkpoint.occurrences)
        protected = _plan26_protected_live(checkpoint, protected_id)
        anchor = _plan26_anchors_live(checkpoint, anchor_ids)
        boundary_ready = sum(
            row.witness == r2 for row in checkpoint.occurrences
        ) >= 1
        materialization_failure = (
            "checkpoint_column_collision" if collisions else
            "protected_m_changed" if not protected else
            "sealed_anchor_changed" if not anchor else
            None
        )
        first_failure = materialization_failure
        boundary_failure = None if boundary_ready else "exact_r2_absent"
        checkpoint_stages = tuple(stages)
        if materialization_failure is None:
            formal_id = str(_field(
                handoff, "formal_obligation_id", _field(handoff, "cut_id"),
            ))
            _require(_valid_id(formal_id),
                     "materialization has no bound formal-obligation identity")
            checkpoint_stages = (*checkpoint_stages, _make_stage(
                name="materialize", operation_id=formal_id, before=state,
                after=checkpoint, reason="formal_obligation_bound",
            ))
        values = {
            "presentation_id": _presentation_id(presentation),
            "relation_id": relation_id,
            "demand_id": str(_field(presentation, "demand_id", "")),
            "authority": authority, "source_ready": True,
            "occurrence_applicable": materialization_failure is None,
            "materialized": materialization_failure is None,
            "collapsed_boundary_ready": (
                materialization_failure is None and boundary_ready
            ),
            "collapsed_boundary_failure": (
                boundary_failure if materialization_failure is None else None
            ),
            "target_occurrence_id": target_occurrence_id,
            "first_failure": first_failure,
            "missing_witness_ids": (),
            "collision_columns": collisions,
            "protected_m_preserved": protected, "anchor_preserved": anchor,
            "supplier_resource_ids": tuple(sorted(resources)),
            "stages": checkpoint_stages, "checkpoint": checkpoint,
            "cost": (2, max(0, checkpoint.peak_weight - len(source.occurrences)),
                     0, len(collisions), 0 if boundary_ready else 1),
        }
        digest_values = {
            key: value for key, value in values.items()
            if key not in {"checkpoint", "stages"}
        }
        digest_values["stage_ids"] = [row.to_data() for row in checkpoint_stages]
        digest_values["checkpoint_state_id"] = checkpoint.state_id
        result.append(PresentationReplay(
            **values, replay_id=_replay_id(digest_values),
        ))
    return tuple(sorted(result, key=lambda row: row.replay_id))


@dataclass(frozen=True, slots=True)
class ContinuationReplay:
    presentation_replay_id: str
    presentation_id: str
    authority: str
    context_id: str
    k4_committed: bool
    coordinate_success: bool
    first_failure: str | None
    stages: tuple[GroundingStage, ...]
    final_state: GroundingState | None = field(compare=False, repr=False)
    continuation_id: str

    def to_data(self, *, include_state: bool = False) -> dict[str, object]:
        return {
            "presentation_replay_id": self.presentation_replay_id,
            "presentation_id": self.presentation_id,
            "authority": self.authority, "context_id": self.context_id,
            "k4_committed": self.k4_committed,
            "coordinate_success": self.coordinate_success,
            "first_failure": self.first_failure,
            "stages": [row.to_data() for row in self.stages],
            "final_state_id": None if self.final_state is None else self.final_state.state_id,
            "final_state": (
                self.final_state.to_data(include_occurrences=True)
                if include_state and self.final_state is not None else None
            ),
            "continuation_id": self.continuation_id,
        }


def _continuation(
    handoff: object, replay: PresentationReplay, context: object,
) -> ContinuationReplay:
    _require(replay.materialized and replay.collapsed_boundary_ready
             and replay.checkpoint is not None,
             "unchanged tail entered before literal boundary materialization")
    state = replay.checkpoint
    stages: list[GroundingStage] = []
    after_k, k_stage = _plan26_apply(
        state, _field(handoff, "collapsed_operation"), stage="collapsed_k4",
    )
    stages.append(k_stage)
    failure = None
    k4_committed = after_k is not None
    final_state = state if after_k is None else after_k
    if after_k is None:
        failure = "collapsed_k4:" + k_stage.reason
    else:
        target = _field(handoff, "target_witness")
        if any(row.witness.column == target.column for row in after_k.occurrences):
            raise Plan27ReplayError("collapsed K4 did not free column 61348")
        chart_id = str(_field(context, "chart_operation_id"))
        resources = _plan26_chart_resources(handoff, chart_id)
        chart_ready = GroundingState.create(
            occurrences=after_k.occurrences, formal_discharged=True,
            remaining_resources=resources, used_resources=(),
            peak_weight=after_k.peak_weight, path_ids=after_k.path_ids,
            parent=after_k,
        )
        after_chart, chart_stage = _plan26_apply(
            chart_ready, _plan26_chart(handoff, chart_id), stage="chart",
            resources=resources,
        )
        stages.append(chart_stage)
        if after_chart is None:
            failure = "chart:" + chart_stage.reason
            final_state = after_k
        else:
            q = _field(handoff, "repair_input_witness")
            q_rows = tuple(row for row in after_chart.occurrences if row.witness == q)
            occupants = tuple(row for row in after_chart.occurrences
                              if row.witness.column == q.column)
            if len(q_rows) != 1 or occupants != q_rows:
                failure = "chart_repair_input_temporal_collision"
                final_state = after_chart
            else:
                after_repair, repair_stage = _plan26_apply(
                    after_chart, _field(handoff, "repair_operation"),
                    stage="repair",
                )
                stages.append(repair_stage)
                if after_repair is None:
                    failure = "repair:" + repair_stage.reason
                    final_state = after_chart
                else:
                    final_state = after_repair
    source, protected_id, anchor_ids = _plan26_source_state(handoff)
    success = bool(
        failure is None and final_state is not None
        and _plan26_protected_live(final_state, protected_id)
        and _plan26_anchors_live(final_state, anchor_ids)
        and not _plan26_collision_columns(final_state.occurrences)
        and not final_state.remaining_resources
    )
    values = {
        "presentation_replay_id": replay.replay_id,
        "presentation_id": replay.presentation_id,
        "authority": replay.authority,
        "context_id": str(_field(context, "context_id")),
        "k4_committed": k4_committed,
        "coordinate_success": success,
        "first_failure": None if success else (failure or "final_coordinate_gate"),
        "stages": tuple(stages), "final_state": final_state,
    }
    payload = {
        key: value for key, value in values.items()
        if key not in {"final_state", "stages"}
    }
    payload["stage_ids"] = [row.to_data() for row in stages]
    payload["final_state_id"] = None if final_state is None else final_state.state_id
    return ContinuationReplay(
        **values, continuation_id=stable_digest({
            "schema": "plan27_continuation_replay_v1", **payload,
        }),
    )


class _SQLiteReplaySequence(SequenceABC):
    """Repeatable regenerating view over a compact local replay projection."""

    _TABLES = frozenset({"prefix_replays", "continuations"})

    def __init__(
        self, path: str, table: str, count: int, *, handoff: object,
        presentations: object, prefixes: "_SQLiteReplaySequence | None" = None,
    ) -> None:
        _require(table in self._TABLES, "unknown replay spool table")
        generation, finalized_count = require_finalized_table(path, table)
        _require(finalized_count == count,
                 "replay spool count differs from finalized population")
        self._path = path
        self._table = table
        self._count = count
        self._generation = generation
        self._handoff = handoff
        self._presentations = presentations
        self._prefixes = prefixes

    def _check_finalized(self, connection: sqlite3.Connection) -> None:
        generation, count = require_finalized_table(
            self._path, self._table, connection=connection,
        )
        _require(
            generation == self._generation and count == self._count,
            "replay spool changed after view creation",
        )

    def __len__(self) -> int:
        with closing(sqlite3.connect(self._path)) as connection:
            self._check_finalized(connection)
        return self._count

    def _order_column(self) -> str:
        return "replay_id" if self._table == "prefix_replays" else "continuation_id"

    def _presentation(self, presentation_id: str) -> object:
        rows = _rows(
            self._presentations, "presentations", "joint_presentations", "rows",
        )
        getter = getattr(rows, "get_by_id", None)
        if callable(getter):
            try:
                return getter(presentation_id)
            except KeyError as error:
                raise Plan27ReplayError(
                    "compact replay names an absent presentation"
                ) from error
        for row in rows:
            if _presentation_id(row) == presentation_id:
                return row
        raise Plan27ReplayError("compact replay names an absent presentation")

    def _prefix_group(self, presentation_id: str) -> tuple[PresentationReplay, ...]:
        return tuple(iter_plan27_presentation_replays(
            self._handoff, self._presentation(presentation_id),
        ))

    def _decode_coordinate(
        self, row_id: str, parent_id: str, presentation_id: str,
        branch_ordinal: int, authority: str,
    ) -> object:
        if self._table == "prefix_replays":
            values: tuple[object, ...] = self._prefix_group(presentation_id)
        else:
            _require(self._prefixes is not None,
                     "continuation projection has no prefix authority")
            prefix = self._prefixes.get_by_id(parent_id)
            values = tuple(iter_plan27_continuations(self._handoff, prefix))
        _require(0 <= branch_ordinal < len(values),
                 "compact replay branch coordinate is out of range")
        result = values[branch_ordinal]
        identifier = (
            result.replay_id if self._table == "prefix_replays"
            else result.continuation_id
        )
        _require(identifier == row_id,
                 "compact replay coordinate does not regenerate its identity")
        _require(result.presentation_id == presentation_id,
                 "compact replay coordinate changed presentation parent")
        _require(result.authority == authority,
                 "compact replay coordinate changed authority")
        return result

    def _one(self, ordinal: int) -> object:
        if ordinal < 0:
            ordinal += self._count
        if not 0 <= ordinal < self._count:
            raise IndexError(ordinal)
        with closing(sqlite3.connect(self._path)) as connection:
            self._check_finalized(connection)
            row = connection.execute(
                f"SELECT {self._order_column()},parent_id,presentation_id,"
                f"branch_ordinal,authority FROM {self._table} "
                f"ORDER BY {self._order_column()} LIMIT 1 OFFSET ?",
                (ordinal,),
            ).fetchone()
        if row is None:
            raise Plan27ReplayError("finalized replay spool omitted an ordinal")
        return self._decode_coordinate(
            str(row[0]), str(row[1]), str(row[2]), int(row[3]), str(row[4]),
        )

    def __getitem__(self, index: int | slice) -> object:
        if isinstance(index, slice):
            return tuple(self._one(ordinal) for ordinal in range(
                *index.indices(self._count)
            ))
        return self._one(index)

    def __iter__(self) -> Iterator[object]:
        with closing(sqlite3.connect(self._path)) as connection:
            self._check_finalized(connection)
            cursor = connection.execute(
                f"SELECT {self._order_column()},parent_id,presentation_id,"
                f"branch_ordinal,authority FROM {self._table} "
                f"ORDER BY {self._order_column()}"
            )
            for row_id, parent_id, presentation_id, branch_ordinal, authority in cursor:
                yield self._decode_coordinate(
                    str(row_id), str(parent_id), str(presentation_id),
                    int(branch_ordinal), str(authority),
                )

    def get_by_id(self, row_id: str) -> object:
        with closing(sqlite3.connect(self._path)) as connection:
            self._check_finalized(connection)
            row = connection.execute(
                f"SELECT parent_id,presentation_id,branch_ordinal,authority "
                f"FROM {self._table} WHERE {self._order_column()}=?",
                (row_id,),
            ).fetchone()
        if row is None:
            raise KeyError(row_id)
        return self._decode_coordinate(
            row_id, str(row[0]), str(row[1]), int(row[2]), str(row[3]),
        )

    def iter_parent(self, parent_id: str) -> Iterator[object]:
        """Replay one local parent without constructing a global ID map."""

        with closing(sqlite3.connect(self._path)) as connection:
            self._check_finalized(connection)
            cursor = connection.execute(
                f"SELECT {self._order_column()},parent_id,presentation_id,"
                f"branch_ordinal,authority FROM {self._table} "
                f"WHERE parent_id = ? ORDER BY {self._order_column()}",
                (parent_id,),
            )
            coordinates = tuple(cursor)
        for row_id, stored_parent, presentation_id, branch_ordinal, authority in coordinates:
            yield self._decode_coordinate(
                str(row_id), str(stored_parent), str(presentation_id),
                int(branch_ordinal), str(authority),
            )

    def iter_compose_order(self) -> Iterator[object]:
        """Regenerate each fibre once and verify the physical projection."""

        if self._table == "prefix_replays":
            presentation_rows = _rows(
                self._presentations, "presentations", "joint_presentations", "rows",
            )
            grouped = getattr(presentation_rows, "iter_compose_order", None)
            source = grouped() if callable(grouped) else iter(presentation_rows)
            expected = (
                (replay, branch_ordinal)
                for presentation in source
                for branch_ordinal, replay in enumerate(
                    iter_plan27_presentation_replays(
                        self._handoff, presentation,
                    )
                )
            )
        else:
            _require(self._prefixes is not None,
                     "continuation projection has no prefix authority")
            expected = (
                (continuation, branch_ordinal)
                for prefix in self._prefixes.iter_compose_order()
                for branch_ordinal, continuation in enumerate(
                    iter_plan27_continuations(self._handoff, prefix)
                )
            )
        id_name = self._order_column()
        with closing(sqlite3.connect(self._path)) as connection:
            self._check_finalized(connection)
            coordinates = connection.execute(
                f"SELECT {id_name},parent_id,presentation_id,branch_ordinal,"
                f"authority "
                f"FROM {self._table} ORDER BY ordinal"
            )
            count = 0
            for count, (expected_row, coordinate) in enumerate(
                zip(expected, coordinates, strict=True), 1,
            ):
                result, expected_branch_ordinal = expected_row
                row_id, parent_id, presentation_id, branch_ordinal, authority = coordinate
                identifier = str(_field(result, id_name))
                _require(identifier == str(row_id)
                         and result.presentation_id == str(presentation_id)
                         and result.authority == str(authority)
                         and int(branch_ordinal) == expected_branch_ordinal,
                         "physical replay projection changed")
                if self._table == "prefix_replays":
                    _require(str(parent_id) == result.presentation_id,
                             "prefix projection changed its parent")
                else:
                    _require(str(parent_id)
                             == result.presentation_replay_id,
                             "continuation projection changed its parent")
                yield result
        _require(count == self._count,
                 "physical replay projection changed its row count")


@dataclass(frozen=True, slots=True)
class Plan27ReplayAtlas:
    presentation_atlas_id: str
    prefix_replays: Sequence[PresentationReplay]
    continuations: Sequence[ContinuationReplay]
    complete: bool
    atlas_id: str
    cached_summary: Mapping[str, object] | None = field(
        default=None, compare=False, repr=False,
    )
    spool_path: str | None = field(default=None, compare=False, repr=False)
    _temporary_directory: object | None = field(
        default=None, compare=False, repr=False,
    )

    @property
    def replays(self) -> Sequence[PresentationReplay]:
        return self.prefix_replays

    def _ids(self, predicate: object) -> tuple[str, ...]:
        return tuple(sorted({row.presentation_id for row in self.prefix_replays
                             if predicate(row)}))  # type: ignore[operator]

    @property
    def source_ready_presentation_ids(self) -> tuple[str, ...]:
        return self._ids(lambda row: row.source_ready)

    @property
    def materialized_presentation_ids(self) -> tuple[str, ...]:
        return self._ids(lambda row: row.materialized)

    @property
    def k4_commit_presentation_ids(self) -> tuple[str, ...]:
        return tuple(sorted({row.presentation_id for row in self.continuations
                             if row.k4_committed}))

    @property
    def success_route_ids(self) -> tuple[str, ...]:
        return tuple(sorted(row.continuation_id for row in self.continuations
                            if row.coordinate_success))

    @property
    def source_ready_count(self) -> int:
        if self.cached_summary is not None:
            return int(self.cached_summary["source_ready_count"])
        return len(self.source_ready_presentation_ids)

    @property
    def materialized_count(self) -> int:
        if self.cached_summary is not None:
            return int(self.cached_summary["materialized_count"])
        return len(self.materialized_presentation_ids)

    @property
    def k4_commit_count(self) -> int:
        if self.cached_summary is not None:
            return int(self.cached_summary["k4_commit_count"])
        return len(self.k4_commit_presentation_ids)

    @property
    def success_count(self) -> int:
        if self.cached_summary is not None:
            return int(self.cached_summary["success_count"])
        return len(self.success_route_ids)

    @property
    def authority_counts(self) -> Mapping[str, Mapping[str, int]]:
        if self.cached_summary is not None:
            return self.cached_summary["authority_counts"]  # type: ignore[return-value]
        result: dict[str, dict[str, int]] = {}
        for authority in AUTHORITIES:
            prefix = tuple(row for row in self.prefix_replays
                           if row.authority == authority)
            continuation = tuple(row for row in self.continuations
                                 if row.authority == authority)
            result[authority] = {
                "replay_rows": len(prefix),
                "source_ready": len({row.presentation_id for row in prefix
                                     if row.source_ready}),
                "materialized": len({row.presentation_id for row in prefix
                                     if row.materialized}),
                "k4_commits": len({row.presentation_id for row in continuation
                                    if row.k4_committed}),
                "success_routes": sum(row.coordinate_success
                                      for row in continuation),
            }
        return result

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        cached = self.cached_summary or {}
        failure_counts = (
            cached["failure_counts"] if "failure_counts" in cached
            else dict(sorted(Counter(
                row.first_failure or "materialized"
                for row in self.prefix_replays
            ).items()))
        )
        continuation_failure_counts = (
            cached["continuation_failure_counts"]
            if "continuation_failure_counts" in cached
            else dict(sorted(Counter(
                row.first_failure or "success" for row in self.continuations
            ).items()))
        )
        prefix_hash = (
            cached["prefix_rows_sha256"]
            if "prefix_rows_sha256" in cached
            else stable_digest([row.to_data() for row in self.prefix_replays])
        )
        continuation_hash = (
            cached["continuation_rows_sha256"]
            if "continuation_rows_sha256" in cached
            else stable_digest([row.to_data() for row in self.continuations])
        )
        return {
            "schema": "plan27_replay_atlas_v1",
            "identity_protocol": "plan27_replay_atlas_identity_v1",
            "presentation_atlas_id": self.presentation_atlas_id,
            "complete": self.complete,
            "prefix_replay_count": len(self.prefix_replays),
            "continuation_count": len(self.continuations),
            "source_ready_count": self.source_ready_count,
            "materialized_count": self.materialized_count,
            "k4_commit_count": self.k4_commit_count,
            "success_count": self.success_count,
            "authority_counts": self.authority_counts,
            "failure_counts": failure_counts,
            "continuation_failure_counts": continuation_failure_counts,
            "prefix_replays": ([row.to_data() for row in self.prefix_replays]
                               if include_rows else []),
            "continuations": ([row.to_data() for row in self.continuations]
                              if include_rows else []),
            "prefix_rows_sha256": prefix_hash,
            "continuation_rows_sha256": continuation_hash,
            "atlas_id": self.atlas_id,
        }

    def close(self) -> None:
        """Release a standalone temporary spool; caller-owned paths survive."""

        temporary = self._temporary_directory
        if temporary is not None:
            temporary.cleanup()  # type: ignore[attr-defined]

    def __enter__(self) -> "Plan27ReplayAtlas":
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()


def iter_plan27_presentation_replays(
    handoff: object, presentation: object,
) -> Iterator[PresentationReplay]:
    """Yield the exact prefix branches for one compact presentation."""

    yield from _prefix_replays(_plan26_handoff(handoff), presentation)


def iter_plan27_continuations(
    handoff: object, replay: PresentationReplay,
) -> Iterator[ContinuationReplay]:
    """Yield the unchanged twelve-context tail only for a ready prefix."""

    if not (replay.materialized and replay.collapsed_boundary_ready):
        return
    base = _plan26_handoff(handoff)
    contexts = tuple(sorted(_field(base, "contexts", ()),
                            key=lambda row: str(_field(row, "context_id"))))
    _require(len(contexts) == 12,
             "unchanged Plan-26 tail lost one of its 12 contexts")
    for context in contexts:
        yield _continuation(base, replay, context)


def _row_stream_digest(hasher: object, row: object) -> str:
    data = row.to_data()  # type: ignore[attr-defined]
    digest = stable_digest(data)
    hasher.update(digest.encode("ascii"))  # type: ignore[attr-defined]
    hasher.update(b"\0")  # type: ignore[attr-defined]
    return digest


def _canonical_json_bytes(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    ).encode("ascii")


def _stable_sql_list_digest(
    connection: sqlite3.Connection, table: str, id_column: str,
) -> str:
    """Compute ``stable_digest([row.to_data(), ...])`` without the list."""

    digest = hashlib.sha256()
    digest.update(b"[")
    first = True
    for (payload,) in connection.execute(
        f"SELECT data_blob FROM {table} ORDER BY {id_column}"
    ):
        if not first:
            digest.update(b",")
        first = False
        digest.update(_canonical_json_bytes(
            pickle.loads(zlib.decompress(payload))
        ))
    digest.update(b"]")
    return digest.hexdigest()


def _stable_replay_atlas_id(
    connection: sqlite3.Connection, presentation_atlas_id: str,
) -> str:
    """Stream the pre-existing in-memory atlas identity byte-for-byte."""

    digest = hashlib.sha256()
    digest.update(b'{"complete":true,"continuation_ids":[')
    first = True
    for (identifier,) in connection.execute(
        "SELECT continuation_id FROM continuations ORDER BY continuation_id"
    ):
        if not first:
            digest.update(b",")
        first = False
        digest.update(_canonical_json_bytes(identifier))
    digest.update(b'],"prefix_replay_ids":[')
    first = True
    for (identifier,) in connection.execute(
        "SELECT replay_id FROM prefix_replays ORDER BY replay_id"
    ):
        if not first:
            digest.update(b",")
        first = False
        digest.update(_canonical_json_bytes(identifier))
    digest.update(b'],"presentation_atlas_id":')
    digest.update(_canonical_json_bytes(presentation_atlas_id))
    digest.update(b',"schema":"plan27_replay_atlas_identity_v1"}')
    return digest.hexdigest()


def _prepare_replay_spool(
    spool_path: str | None,
) -> tuple[str, object | None]:
    temporary = None
    if spool_path is None:
        temporary = tempfile.TemporaryDirectory(prefix="plan27-replay-")
        spool_path = os.path.join(temporary.name, "replay.sqlite3")
    path = os.path.abspath(spool_path)
    parent = os.path.dirname(path)
    _require(os.path.isdir(parent), "replay spool parent directory is absent")
    _require(not os.path.exists(path) or os.path.getsize(path) == 0,
             "replay spool path is not fresh")
    return path, temporary


def compile_plan27_replay_spooled(
    handoff: object, presentations: object, *, spool_path: str | None = None,
) -> Plan27ReplayAtlas:
    """Stream presentations into a repeatable, memory-bounded SQLite atlas.

    A caller-supplied path is caller-owned and is never removed here.  The
    standalone fallback keeps its TemporaryDirectory alive through the atlas
    and releases it on ``close()``.
    """

    base = _plan26_handoff(handoff)
    _require(
        bool(_field(presentations, "complete", True))
        and _field(presentations, "cursor") is None,
        "cannot spool an incomplete joint-presentation cursor",
    )
    path, temporary = _prepare_replay_spool(spool_path)
    presentation_atlas_id = str(_field(
        presentations, "atlas_id", _field(
            presentations, "presentation_atlas_id", "",
        ),
    ))
    synthetic_atlas_reference = not _valid_id(presentation_atlas_id)
    presentation_reference_hash = hashlib.sha256(b'{"presentation_ids":[')
    first_presentation_reference = True
    failure_counts: Counter[str] = Counter()
    continuation_failure_counts: Counter[str] = Counter()
    authority_counts = {
        authority: {
            "replay_rows": 0, "source_ready": 0, "materialized": 0,
            "k4_commits": 0, "success_routes": 0,
        } for authority in AUTHORITIES
    }
    prefix_count = continuation_count = 0
    source_ready_count = materialized_count = k4_commit_count = success_count = 0
    previous_presentation_id: str | None = None
    connection = sqlite3.connect(path)
    try:
        connection.execute("PRAGMA temp_store=FILE")
        connection.execute("PRAGMA cache_size=-8192")
        connection.executescript("""
            CREATE TABLE prefix_replays(
                ordinal INTEGER PRIMARY KEY,
                parent_id TEXT NOT NULL,
                presentation_id TEXT NOT NULL,
                replay_id TEXT NOT NULL,
                authority TEXT NOT NULL,
                branch_ordinal INTEGER NOT NULL
            );
            CREATE TABLE continuations(
                ordinal INTEGER PRIMARY KEY,
                parent_id TEXT NOT NULL,
                presentation_id TEXT NOT NULL,
                continuation_id TEXT NOT NULL,
                authority TEXT NOT NULL,
                branch_ordinal INTEGER NOT NULL
            );
            CREATE TABLE metadata(key TEXT PRIMARY KEY, value BLOB NOT NULL);
            CREATE TEMP TABLE prefix_hash_rows(
                replay_id TEXT NOT NULL, data_blob BLOB NOT NULL
            );
            CREATE TEMP TABLE continuation_hash_rows(
                continuation_id TEXT NOT NULL, data_blob BLOB NOT NULL
            );
        """)
        register_append_tables(
            connection, ("prefix_replays", "continuations"),
        )
        presentation_rows = _rows(
            presentations, "presentations", "joint_presentations", "rows",
        )
        grouped = getattr(presentation_rows, "iter_compose_order", None)
        presentation_stream = (
            grouped() if callable(grouped) and not synthetic_atlas_reference
            else iter(presentation_rows)
        )
        for presentation in presentation_stream:
            presentation_id = _presentation_id(presentation)
            if synthetic_atlas_reference:
                _require(
                    previous_presentation_id is None
                    or previous_presentation_id < presentation_id,
                    "synthetic presentation stream is not canonical/unique",
                )
            previous_presentation_id = presentation_id
            if synthetic_atlas_reference:
                if not first_presentation_reference:
                    presentation_reference_hash.update(b",")
                first_presentation_reference = False
                presentation_reference_hash.update(
                    _canonical_json_bytes(presentation_id)
                )
            authority = _authority(presentation)
            presentation_source_ready = False
            presentation_materialized = False
            presentation_k4 = False
            presentation_success = 0
            for replay_ordinal, replay in enumerate(
                iter_plan27_presentation_replays(base, presentation)
            ):
                connection.execute(
                    "INSERT INTO prefix_replays VALUES(?,?,?,?,?,?)",
                    (prefix_count, replay.presentation_id,
                     replay.presentation_id, replay.replay_id,
                     replay.authority, replay_ordinal),
                )
                connection.execute(
                    "INSERT INTO prefix_hash_rows VALUES(?,?)", (
                        replay.replay_id,
                        sqlite3.Binary(zlib.compress(pickle.dumps(
                            replay.to_data(), protocol=5,
                        ), level=1)),
                    ),
                )
                prefix_count += 1
                failure_counts[replay.first_failure or "materialized"] += 1
                authority_counts[authority]["replay_rows"] += 1
                presentation_source_ready |= replay.source_ready
                presentation_materialized |= replay.materialized
                for continuation_ordinal, continuation in enumerate(
                    iter_plan27_continuations(base, replay)
                ):
                    connection.execute(
                        "INSERT INTO continuations VALUES(?,?,?,?,?,?)",
                        (continuation_count,
                         continuation.presentation_replay_id,
                         continuation.presentation_id,
                         continuation.continuation_id,
                         continuation.authority, continuation_ordinal),
                    )
                    connection.execute(
                        "INSERT INTO continuation_hash_rows VALUES(?,?)", (
                            continuation.continuation_id,
                            sqlite3.Binary(zlib.compress(pickle.dumps(
                                continuation.to_data(), protocol=5,
                            ), level=1)),
                        ),
                    )
                    continuation_count += 1
                    continuation_failure_counts[
                        continuation.first_failure or "success"
                    ] += 1
                    presentation_k4 |= continuation.k4_committed
                    presentation_success += int(
                        continuation.coordinate_success
                    )
            source_ready_count += int(presentation_source_ready)
            materialized_count += int(presentation_materialized)
            k4_commit_count += int(presentation_k4)
            success_count += presentation_success
            authority_counts[authority]["source_ready"] += int(
                presentation_source_ready
            )
            authority_counts[authority]["materialized"] += int(
                presentation_materialized
            )
            authority_counts[authority]["k4_commits"] += int(presentation_k4)
            authority_counts[authority]["success_routes"] += presentation_success
        finalized_counts = finalize_append_tables(connection, {
            "prefix_replays": (
                (("replay_id",),), (("parent_id", "replay_id"),),
            ),
            "continuations": (
                (("continuation_id",),),
                (("parent_id", "continuation_id"),),
            ),
        })
        _require(
            finalized_counts == (prefix_count, continuation_count),
            "replay append populations changed during finalization",
        )
        if synthetic_atlas_reference:
            presentation_reference_hash.update(
                b'],"schema":"plan27_synthetic_presentation_atlas_v1"}'
            )
            presentation_atlas_id = presentation_reference_hash.hexdigest()
        # Canonical readback preserves the established in-memory ordering and
        # therefore its scientific hashes exactly, while still holding one
        # payload at a time.
        prefix_rows_sha256 = _stable_sql_list_digest(
            connection, "prefix_hash_rows", "replay_id",
        )
        continuation_rows_sha256 = _stable_sql_list_digest(
            connection, "continuation_hash_rows", "continuation_id",
        )
        summary = {
            "source_ready_count": source_ready_count,
            "materialized_count": materialized_count,
            "k4_commit_count": k4_commit_count,
            "success_count": success_count,
            "authority_counts": authority_counts,
            "failure_counts": dict(sorted(failure_counts.items())),
            "continuation_failure_counts": dict(sorted(
                continuation_failure_counts.items()
            )),
            "prefix_rows_sha256": prefix_rows_sha256,
            "continuation_rows_sha256": continuation_rows_sha256,
        }
        atlas_id = _stable_replay_atlas_id(connection, presentation_atlas_id)
        for key, value in {
            "schema": "plan27_replay_spool_v2", "complete": True,
            "presentation_atlas_id": presentation_atlas_id,
            "atlas_id": atlas_id, "prefix_count": prefix_count,
            "continuation_count": continuation_count, "summary": summary,
        }.items():
            connection.execute(
                "INSERT INTO metadata VALUES(?,?)",
                (key, sqlite3.Binary(pickle.dumps(value, protocol=5))),
            )
        connection.commit()
    except BaseException:
        connection.close()
        if temporary is not None:
            temporary.cleanup()  # type: ignore[attr-defined]
        raise
    finally:
        connection.close()
    return Plan27ReplayAtlas(
        presentation_atlas_id,
        (prefix_view := _SQLiteReplaySequence(
            path, "prefix_replays", prefix_count, handoff=base,
            presentations=presentations,
        )),
        _SQLiteReplaySequence(
            path, "continuations", continuation_count, handoff=base,
            presentations=presentations, prefixes=prefix_view,
        ),
        True, atlas_id, summary, path, temporary,
    )


def load_plan27_replay_spooled(
    handoff: object, presentations: object, *, spool_path: str,
) -> Plan27ReplayAtlas:
    """Open one already finalized replay atlas without regenerating rows."""

    path = os.path.abspath(spool_path)
    _require(os.path.isfile(path) and os.path.getsize(path) > 0,
             "finalized replay spool is absent")
    with closing(sqlite3.connect(f"file:{path}?mode=ro", uri=True)) as connection:
        try:
            metadata = {
                str(key): pickle.loads(value.tobytes() if isinstance(
                    value, memoryview,
                ) else value)
                for key, value in connection.execute(
                    "SELECT key,value FROM metadata"
                )
            }
        except (sqlite3.Error, pickle.PickleError, EOFError, ValueError) as error:
            raise Plan27ReplayError(
                "finalized replay metadata is malformed"
            ) from error
    _require(
        metadata.get("schema") == "plan27_replay_spool_v2"
        and metadata.get("complete") is True,
        "replay spool is not a complete v2 atlas",
    )
    presentation_atlas_id = str(_field(
        presentations, "atlas_id", _field(
            presentations, "presentation_atlas_id", "",
        ),
    ))
    _require(
        metadata.get("presentation_atlas_id") == presentation_atlas_id,
        "finalized replay names a different presentation atlas",
    )
    prefix_count = int(metadata.get("prefix_count", -1))
    continuation_count = int(metadata.get("continuation_count", -1))
    _require(
        require_finalized_table(path, "prefix_replays")[1] == prefix_count
        and require_finalized_table(path, "continuations")[1]
        == continuation_count,
        "finalized replay populations changed after publication",
    )
    summary = metadata.get("summary")
    atlas_id = str(metadata.get("atlas_id", ""))
    _require(isinstance(summary, Mapping) and _valid_id(atlas_id),
             "finalized replay summary or identity is malformed")
    base = _plan26_handoff(handoff)
    prefix_view = _SQLiteReplaySequence(
        path, "prefix_replays", prefix_count, handoff=base,
        presentations=presentations,
    )
    return Plan27ReplayAtlas(
        presentation_atlas_id, prefix_view,
        _SQLiteReplaySequence(
            path, "continuations", continuation_count, handoff=base,
            presentations=presentations, prefixes=prefix_view,
        ),
        True, atlas_id, summary, path, None,
    )


def compile_plan27_replay(
    handoff: object, presentations: object, *, spool_path: str | None = None,
) -> Plan27ReplayAtlas:
    """Replay every exact Plan-27 presentation and its conditional old tail."""

    if spool_path is not None:
        return compile_plan27_replay_spooled(
            handoff, presentations, spool_path=spool_path,
        )
    base = _plan26_handoff(handoff)
    _require(bool(_field(presentations, "complete", True)),
             "cannot replay an incomplete joint-presentation cursor")
    rows = tuple(sorted(_rows(
        presentations, "presentations", "joint_presentations", "rows",
    ), key=_presentation_id))
    prefix = tuple(sorted((
        replay for presentation in rows
        for replay in _prefix_replays(base, presentation)
    ), key=lambda row: row.replay_id))
    contexts = tuple(sorted(_field(base, "contexts", ()),
                            key=lambda row: str(_field(row, "context_id"))))
    _require(len(contexts) == 12,
             "unchanged Plan-26 tail lost one of its 12 contexts")
    continuations = tuple(sorted((
        _continuation(base, replay, context)
        for replay in prefix
        if replay.materialized and replay.collapsed_boundary_ready
        for context in contexts
    ), key=lambda row: row.continuation_id))
    _require(len(continuations) == 12 * sum(
        row.materialized and row.collapsed_boundary_ready for row in prefix
    ), "conditional continuation product is incomplete")
    atlas_id = str(_field(presentations, "atlas_id", _field(
        presentations, "presentation_atlas_id", stable_digest({
            "schema": "plan27_synthetic_presentation_atlas_v1",
            "presentation_ids": [_presentation_id(row) for row in rows],
        }),
    )))
    _require(_valid_id(atlas_id), "presentation atlas has no bound identity")
    payload = {
        "schema": "plan27_replay_atlas_identity_v1",
        "presentation_atlas_id": atlas_id,
        "prefix_replay_ids": [row.replay_id for row in prefix],
        "continuation_ids": [row.continuation_id for row in continuations],
        "complete": True,
    }
    return Plan27ReplayAtlas(
        atlas_id, prefix, continuations, True, stable_digest(payload),
    )


compile_replay_atlas = compile_plan27_replay


__all__ = [
    "AUTHORITIES", "ContinuationReplay", "ExecutionUnit",
    "Plan27ReplayAtlas", "Plan27ReplayError", "PresentationReplay",
    "compile_plan27_replay", "compile_plan27_replay_spooled",
    "compile_replay_atlas", "iter_plan27_continuations",
    "iter_plan27_presentation_replays",
    "load_plan27_replay_spooled",
]
