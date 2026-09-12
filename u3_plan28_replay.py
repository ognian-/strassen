#!/usr/bin/env python3
"""Variable-node occurrence replay for bounded Plan-28 bridge candidates.

Plan 27's exact three-slot replayer is intentionally unchanged.  This module
extends only the bounded prefix to one target operation plus at most three
supplier nodes, then delegates a ready checkpoint to the unchanged twelve
Plan-26/27 continuation contexts.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Iterable

from brent import matrix_multiplication_target
from exact_linalg import Z
from plan14_records import flatten_tensor_entries
from plan17_records import TermWitness, term_sum
from plan28_fixture_data import MAX_BRIDGE_NODES
from tensor_scheme import MatrixFormat
from u3_branch import stable_digest
from u3_plan26_replay import (
    GroundingStage, GroundingState,
    _anchors_live, _collision_columns, _protected_live,
    _source_state, _target_checkpoint,
)
from u3_plan27_replay import (
    ExecutionUnit, _apply_unit, _unit, iter_plan27_continuations,
)


class Plan28ReplayError(ValueError):
    """A bridge changed literal occurrence, authority, or endpoint semantics."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28ReplayError(message)


def _field(row: object, name: str, default: object = None) -> object:
    return row.get(name, default) if isinstance(row, Mapping) else getattr(
        row, name, default,
    )


def _rows(row: object, *names: str) -> tuple[object, ...]:
    for name in names:
        value = _field(row, name)
        if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
            return tuple(value)
    return ()


def _id(row: object, *names: str) -> str:
    for name in names:
        value = _field(row, name)
        if type(value) is str and len(value) == 64:
            return value
    raise Plan28ReplayError(f"bridge object lacks an identity in {names}")


def _base_handoff(handoff: object) -> object:
    return _field(handoff, "plan26_handoff", handoff)


@dataclass(frozen=True, slots=True)
class Plan28PrefixReplay:
    bridge_id: str
    presentation_id: str
    relation_id: str
    demand_id: str
    authority: str
    source_ready: bool
    occurrence_applicable: bool
    materialized: bool
    collapsed_boundary_ready: bool
    first_failure: str | None
    target_occurrence_id: str | None
    protected_m_preserved: bool
    anchor_preserved: bool
    collision_columns: tuple[int, ...]
    supplier_resource_ids: tuple[str, ...]
    stages: tuple[GroundingStage, ...]
    checkpoint: GroundingState | None = field(compare=False, repr=False)
    replay_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "Plan28PrefixReplay":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "replay_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "replay_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        _require(self.authority == "sequential_bounded_bridge",
                 "Plan-28 prefix has an undeclared authority")
        _require(not self.materialized or (
            self.source_ready and self.occurrence_applicable
            and self.checkpoint is not None
            and self.protected_m_preserved and self.anchor_preserved
            and not self.collision_columns
        ), "materialized prefix lost an occurrence-level gate")
        _require(self.replay_id == stable_digest(self._payload()),
                 "Plan-28 prefix digest does not bind its semantics")

    @property
    def collapsed_boundary_failure(self) -> str | None:
        return None if self.collapsed_boundary_ready else "exact_r2_absent"

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_prefix_replay_v1", "bridge_id": self.bridge_id,
            "presentation_id": self.presentation_id,
            "relation_id": self.relation_id, "demand_id": self.demand_id,
            "authority": self.authority, "source_ready": self.source_ready,
            "occurrence_applicable": self.occurrence_applicable,
            "materialized": self.materialized,
            "collapsed_boundary_ready": self.collapsed_boundary_ready,
            "first_failure": self.first_failure,
            "target_occurrence_id": self.target_occurrence_id,
            "protected_m_preserved": self.protected_m_preserved,
            "anchor_preserved": self.anchor_preserved,
            "collision_columns": list(self.collision_columns),
            "supplier_resource_ids": list(self.supplier_resource_ids),
            "stage_ids": [row.to_data() for row in self.stages],
            "checkpoint_state_id": (
                None if self.checkpoint is None else self.checkpoint.state_id
            ),
        }

    def to_data(self, *, include_state: bool = False) -> dict[str, object]:
        return {
            **self._payload(), "replay_id": self.replay_id,
            "checkpoint": (
                self.checkpoint.to_data(include_occurrences=True)
                if include_state and self.checkpoint is not None else None
            ),
        }


@dataclass(frozen=True, slots=True)
class Plan28BridgeReplay:
    bridge_id: str
    prefixes: tuple[Plan28PrefixReplay, ...]
    continuations: tuple[object, ...] = field(compare=False, repr=False)
    source_tensor_is_m3: bool
    all_coordinate_successes_replay_729: bool
    branch_exhausted: bool
    replay_atlas_id: str

    @property
    def search_complete(self) -> bool:
        return not self.branch_exhausted

    @property
    def resource_exhausted(self) -> bool:
        return self.branch_exhausted

    @property
    def resource_exit_kind(self) -> str | None:
        return "replay_branch_limit" if self.branch_exhausted else None

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        return {
            "schema": "plan28_bridge_replay_atlas_v1",
            "bridge_id": self.bridge_id,
            "prefix_count": len(self.prefixes),
            "source_ready_count": sum(row.source_ready for row in self.prefixes),
            "materialized_count": sum(row.materialized for row in self.prefixes),
            "continuation_count": len(self.continuations),
            "coordinate_success_count": sum(bool(getattr(
                row, "coordinate_success", False,
            )) for row in self.continuations),
            "source_tensor_is_m3": self.source_tensor_is_m3,
            "all_coordinate_successes_replay_729": (
                self.all_coordinate_successes_replay_729
            ),
            "branch_exhausted": self.branch_exhausted,
            "search_complete": self.search_complete,
            "resource_exhausted": self.resource_exhausted,
            "resource_exit_kind": self.resource_exit_kind,
            "prefixes": [row.to_data(include_state=True) for row in self.prefixes]
            if include_rows else [],
            "continuations": [row.to_data(include_state=True)
                              for row in self.continuations]
            if include_rows else [],
            "replay_atlas_id": self.replay_atlas_id,
        }


def _ordered_units(bridge: object) -> tuple[ExecutionUnit, ...]:
    nodes = _rows(bridge, "execution_nodes", "nodes", "operations")
    _require(nodes and len(nodes) <= MAX_BRIDGE_NODES + 1,
             "bridge must contain G plus at most three supplier nodes")
    units = tuple(_unit(row, ordinal) for ordinal, row in enumerate(nodes))
    by_id = {row.unit_id: row for row in units}
    raw_order = tuple(str(row) for row in _field(
        bridge, "execution_order", _field(bridge, "order", ()),
    ))
    if not raw_order:
        raw_order = tuple(row.unit_id for row in units)
    _require(len(raw_order) == len(set(raw_order)) == len(units)
             and set(raw_order) == set(by_id),
             "bridge execution order does not bijectively name its nodes")
    return tuple(by_id[row] for row in raw_order)


def _source_is_m3(state: GroundingState) -> bool:
    target = flatten_tensor_entries(matrix_multiplication_target(
        MatrixFormat(3, 3, 3), Z,
    ).tensor)
    return state.source_tensor_entries == target


def _coordinate_replay(row: object, source_is_m3: bool) -> bool:
    if not bool(getattr(row, "coordinate_success", False)):
        return True
    state = getattr(row, "final_state", None)
    if state is None or state.current_tensor_entries != state.source_tensor_entries:
        return False
    if not source_is_m3:
        return True
    target = flatten_tensor_entries(matrix_multiplication_target(
        MatrixFormat(3, 3, 3), Z,
    ).tensor)
    return state.current_tensor_entries == target


def replay_bridge(
    handoff: object, bridge: object, *, max_branches: int = 256,
) -> Plan28BridgeReplay:
    """Replay one bounded variable-node bridge and its unchanged tail."""

    _require(type(max_branches) is int and max_branches > 0,
             "branch limit must be a positive integer")
    base = _base_handoff(handoff)
    bridge_id = _id(bridge, "bridge_id", "presentation_id")
    relation_id = _id(bridge, "relation_id")
    demand_id = _id(bridge, "demand_id")
    target_node_id = _id(bridge, "target_node_id", "g_node_id", "relation_id")
    units = _ordered_units(bridge)
    _require(target_node_id in {
        member for unit in units for member in unit.member_slot_ids
    } or target_node_id in {row.unit_id for row in units},
             "target node is absent from the bridge execution order")
    target = _field(base, "target_witness")
    _require(type(target) is TermWitness, "handoff lost its target witness")
    g_units = tuple(unit for unit in units if target_node_id == unit.unit_id
                    or target_node_id in unit.member_slot_ids)
    _require(len(g_units) == 1,
             "bridge has no unique target-producing execution node")
    raw_nodes = _rows(bridge, "execution_nodes", "nodes", "operations")
    raw_g = tuple(row for row in raw_nodes if target_node_id in {
        str(_field(row, "unit_id", "")), str(_field(row, "node_id", "")),
        *tuple(str(value) for value in _field(row, "member_slot_ids", ())),
    })
    _require(len(raw_g) == 1, "target node has no unique raw operation")
    g_operation = _field(raw_g[0], "operation", raw_g[0])
    g_operation_id = str(_field(
        g_operation, "operation_id", _field(g_operation, "relation_id", ""),
    ))
    _require(g_operation_id == relation_id
             and sum(row == target for row in g_units[0].produced_terms) == 1,
             "target node does not literally bind the declared G relation")
    source, protected_id, anchor_ids = _source_state(base)
    branches: list[tuple[GroundingState, tuple[GroundingStage, ...], frozenset[str]]] = [
        (source, (), frozenset())
    ]
    branch_exhausted = False
    failure = None
    for unit in units:
        next_rows = []
        unit_exhausted = False
        for state, stages, resources in branches:
            for after, stage, used in _apply_unit(
                state, unit, authority="sequential", target=target,
                relation_id=relation_id, g_slot_id=target_node_id,
                used_supplier_resources=resources,
            ):
                next_rows.append((after, (*stages, stage), used))
                if len(next_rows) > max_branches:
                    unit_exhausted = True
                    break
            if unit_exhausted:
                break
        branch_exhausted |= unit_exhausted
        branches = next_rows[:max_branches]
        if not branches:
            failure = "occurrence_or_resource_application_failed"
            break

    prefixes = []
    if not branches:
        prefixes.append(Plan28PrefixReplay.create(
            bridge_id=bridge_id, presentation_id=bridge_id,
            relation_id=relation_id, demand_id=demand_id,
            authority="sequential_bounded_bridge", source_ready=False,
            occurrence_applicable=False, materialized=False,
            collapsed_boundary_ready=False, first_failure=failure,
            target_occurrence_id=None,
            protected_m_preserved=_protected_live(source, protected_id),
            anchor_preserved=_anchors_live(source, anchor_ids),
            collision_columns=(), supplier_resource_ids=(), stages=(),
            checkpoint=source,
        ))
    else:
        collapsed = _field(base, "collapsed_operation")
        required = tuple(_field(collapsed, "required_terms", ()))
        r2_rows = tuple(row for row in required if row != target)
        _require(len(r2_rows) == 1, "collapsed K4 lost its exact R2 input")
        r2 = r2_rows[0]
        for state, stages, resources in branches:
            checkpoint, reason, target_occurrence_id = _target_checkpoint(state, base)
            protected = _protected_live(state, protected_id)
            anchors = _anchors_live(state, anchor_ids)
            collisions = _collision_columns(state.occurrences)
            provenance = tuple(
                row for row in state.occurrences
                if row.occurrence_id == target_occurrence_id
            )
            target_from_g = (
                len(provenance) == 1 and provenance[0].producer_id == relation_id
            )
            applicable = bool(
                checkpoint is not None and protected and anchors
                and not collisions and target_from_g
            )
            boundary_ready = applicable and any(
                row.witness == r2 for row in state.occurrences
            )
            first_failure = None
            if checkpoint is None:
                first_failure = reason
            elif not target_from_g:
                first_failure = "target_not_produced_by_designated_G"
            elif not protected:
                first_failure = "protected_m_changed"
            elif not anchors:
                first_failure = "sealed_anchor_changed"
            elif collisions:
                first_failure = "checkpoint_column_collision"
            prefixes.append(Plan28PrefixReplay.create(
                bridge_id=bridge_id, presentation_id=bridge_id,
                relation_id=relation_id, demand_id=demand_id,
                authority="sequential_bounded_bridge", source_ready=True,
                occurrence_applicable=applicable, materialized=applicable,
                collapsed_boundary_ready=boundary_ready,
                first_failure=first_failure,
                target_occurrence_id=target_occurrence_id,
                protected_m_preserved=protected, anchor_preserved=anchors,
                collision_columns=collisions,
                supplier_resource_ids=tuple(sorted(resources)),
                stages=stages, checkpoint=checkpoint if applicable else state,
            ))
    prefixes = sorted(prefixes, key=lambda row: row.replay_id)
    continuations = tuple(
        continuation for prefix in prefixes
        for continuation in iter_plan27_continuations(base, prefix)
    )
    source_is_m3 = _source_is_m3(source)
    successful = tuple(row for row in continuations
                       if bool(getattr(row, "coordinate_success", False)))
    all_729 = not successful or (
        source_is_m3
        and all(_coordinate_replay(row, source_is_m3) for row in successful)
    )
    payload = {
        "schema": "plan28_bridge_replay_atlas_v1", "bridge_id": bridge_id,
        "prefix_ids": [row.replay_id for row in prefixes],
        "continuation_ids": [getattr(row, "continuation_id")
                             for row in continuations],
        "source_tensor_is_m3": source_is_m3,
        "all_coordinate_successes_replay_729": all_729,
        "branch_exhausted": branch_exhausted,
    }
    return Plan28BridgeReplay(
        bridge_id, tuple(prefixes), continuations, source_is_m3, all_729,
        branch_exhausted, stable_digest(payload),
    )


__all__ = [
    "Plan28BridgeReplay", "Plan28PrefixReplay", "Plan28ReplayError",
    "replay_bridge",
]
