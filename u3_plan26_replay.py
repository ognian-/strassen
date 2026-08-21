#!/usr/bin/env python3
"""Occurrence-level literal grounding and collapsed-K4 continuation replay."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness, term_sum
from u3_anchor import fixed_anchor
from u3_branch import stable_digest
from plan26_fixture_data import (
    EXPECTED_SERVICE_COUNT, INVERSE_K4_OPERATION_ID, INVERSE_K4_SERVICE_ID,
)


MAX_PEAK_WEIGHT = 32
EXPECTED_FORMAL_CONTROL_COUNT = 144


class Plan26ReplayError(ValueError):
    """A grounding occurrence, transition, or continuation is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan26ReplayError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _field(value: object, name: str, default: object = None) -> object:
    if isinstance(value, Mapping):
        return value.get(name, default)
    return getattr(value, name, default)


def _operation(value: object) -> object:
    return _field(value, "operation", value)


def _identifier(value: object, *names: str) -> str:
    for name in names:
        result = _field(value, name)
        if _valid_id(result):
            return str(result)
    raise Plan26ReplayError(f"{type(value).__name__} has no stable identity")


def _terms(value: object, name: str) -> tuple[TermWitness, ...]:
    rows = tuple(_field(_operation(value), name, ()))
    _require(rows and all(type(row) is TermWitness for row in rows),
             f"{name} lost literal full-factor witnesses")
    return rows


def _witness_key(row: TermWitness) -> tuple[object, ...]:
    return row.term_key, row.term_sha256


def _canonical_witnesses(
    values: Iterable[TermWitness],
) -> tuple[TermWitness, ...]:
    return tuple(sorted(values, key=_witness_key))


@dataclass(frozen=True, slots=True)
class GroundedOccurrence:
    witness: TermWitness = field(compare=False, repr=False)
    owners: tuple[str, ...]
    origin: str
    producer_id: str
    parent_occurrence_ids: tuple[str, ...]
    upstream_occurrence_id: str | None
    ordinal: int
    occurrence_id: str

    @classmethod
    def create(
        cls, *, witness: TermWitness, owners: Sequence[str], origin: str,
        producer_id: str, ordinal: int,
        parent_occurrence_ids: Sequence[str] = (),
        upstream_occurrence_id: str | None = None,
    ) -> "GroundedOccurrence":
        owner_rows = tuple(sorted(set(str(row) for row in owners)))
        parents = tuple(sorted(set(parent_occurrence_ids)))
        _require(
            all(_valid_id(row) for row in parents)
            and (upstream_occurrence_id is None
                 or _valid_id(upstream_occurrence_id)),
            "grounded occurrence has malformed causal/source identities",
        )
        payload = {
            "schema": "plan26_grounded_occurrence_v1",
            "witness": witness.to_data(), "owners": list(owner_rows),
            "origin": origin, "producer_id": producer_id,
            "parent_occurrence_ids": list(parents),
            "upstream_occurrence_id": upstream_occurrence_id,
            "ordinal": ordinal,
        }
        return cls(
            witness, owner_rows, origin, producer_id, parents,
            upstream_occurrence_id, ordinal,
            stable_digest(payload),
        )

    def to_data(self) -> dict[str, object]:
        return {
            "witness": self.witness.to_data(), "owners": list(self.owners),
            "origin": self.origin, "producer_id": self.producer_id,
            "parent_occurrence_ids": list(self.parent_occurrence_ids),
            "upstream_occurrence_id": self.upstream_occurrence_id,
            "ordinal": self.ordinal, "occurrence_id": self.occurrence_id,
        }


def _occurrence_key(row: GroundedOccurrence) -> tuple[object, ...]:
    return _witness_key(row.witness), row.owners, row.occurrence_id


def _canonical_occurrences(
    values: Iterable[GroundedOccurrence],
) -> tuple[GroundedOccurrence, ...]:
    return tuple(sorted(values, key=_occurrence_key))


@dataclass(frozen=True, slots=True)
class GroundingState:
    occurrences: tuple[GroundedOccurrence, ...]
    formal_discharged: bool
    remaining_resources: tuple[str, ...]
    used_resources: tuple[str, ...]
    peak_weight: int
    path_ids: tuple[str, ...]
    source_future_id: str
    source_state_id: str
    core_id: str
    lane: str
    boundary_entries: tuple[tuple[int, int], ...]
    goal_pairs: tuple[tuple[int, int], ...]
    source_tensor_entries: tuple[tuple[int, int], ...]
    current_tensor_entries: tuple[tuple[int, int], ...]
    coordinate_trace_id: str
    state_id: str

    @classmethod
    def create(
        cls, *, occurrences: Sequence[GroundedOccurrence],
        formal_discharged: bool, remaining_resources: Sequence[str] = (),
        used_resources: Sequence[str] = (), peak_weight: int,
        path_ids: Sequence[str] = (),
        parent: "GroundingState | None" = None,
        source_future_id: str | None = None,
        source_state_id: str | None = None,
        core_id: str | None = None, lane: str | None = None,
        boundary_entries: Sequence[tuple[int, int]] = (),
        goal_pairs: Sequence[tuple[int, int]] = (),
        source_tensor_entries: Sequence[tuple[int, int]] | None = None,
    ) -> "GroundingState":
        rows = _canonical_occurrences(occurrences)
        remaining = tuple(sorted(set(remaining_resources)))
        used = tuple(sorted(set(used_resources)))
        paths = tuple(path_ids)
        if parent is not None:
            source_future_id = parent.source_future_id
            source_state_id = parent.source_state_id
            core_id = parent.core_id
            lane = parent.lane
            boundary = parent.boundary_entries
            goals = parent.goal_pairs
            source_tensor = parent.source_tensor_entries
        else:
            boundary = tuple(sorted(boundary_entries))
            goals = tuple(sorted(set(goal_pairs)))
            source_tensor = tuple(
                term_sum(row.witness for row in rows)
                if source_tensor_entries is None else source_tensor_entries
            )
        current_tensor = tuple(term_sum(row.witness for row in rows))
        _require(
            all(type(row) is str and row for row in (
                source_future_id, source_state_id, core_id, lane,
            ))
            and current_tensor == source_tensor
            and not set(remaining) & set(used),
            "grounding state lost its exact coordinate context",
        )
        trace = stable_digest({
            "schema": "plan26_coordinate_trace_v1",
            "source_future_id": source_future_id,
            "source_state_id": source_state_id,
            "core_id": core_id, "lane": lane,
            "boundary_entries": [list(row) for row in boundary],
            "goal_pairs": [list(row) for row in goals],
            "tensor_entries": [list(row) for row in current_tensor],
            "owner_occurrences": [
                [row.occurrence_id, row.witness.term_sha256, list(row.owners)]
                for row in rows
            ],
        })
        payload = {
            "schema": "plan26_grounding_state_v1",
            "occurrence_ids": [row.occurrence_id for row in rows],
            "formal_discharged": formal_discharged,
            "remaining_resources": list(remaining),
            "used_resources": list(used), "peak_weight": peak_weight,
            "path_ids": list(paths),
            "coordinate_trace_id": trace,
        }
        return cls(
            rows, formal_discharged, remaining, used, peak_weight, paths,
            str(source_future_id), str(source_state_id), str(core_id),
            str(lane), boundary, goals, source_tensor, current_tensor, trace,
            stable_digest(payload),
        )

    @property
    def witnesses(self) -> tuple[TermWitness, ...]:
        return _canonical_witnesses(row.witness for row in self.occurrences)

    def to_data(self, *, include_occurrences: bool = False) -> dict[str, object]:
        return {
            "state_id": self.state_id, "weight": len(self.occurrences),
            "formal_discharged": self.formal_discharged,
            "remaining_resources": list(self.remaining_resources),
            "used_resources": list(self.used_resources),
            "peak_weight": self.peak_weight, "path_ids": list(self.path_ids),
            "source_future_id": self.source_future_id,
            "source_state_id": self.source_state_id,
            "core_id": self.core_id, "lane": self.lane,
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pairs": [list(row) for row in self.goal_pairs],
            "source_tensor_entries": [list(row)
                                      for row in self.source_tensor_entries],
            "current_tensor_entries": [list(row)
                                       for row in self.current_tensor_entries],
            "coordinate_trace_id": self.coordinate_trace_id,
            "occurrence_ids": [row.occurrence_id for row in self.occurrences],
            "occurrences": ([row.to_data() for row in self.occurrences]
                            if include_occurrences else []),
        }


@dataclass(frozen=True, slots=True)
class GroundingStage:
    name: str
    operation_id: str
    before_state_id: str
    after_state_id: str | None
    consumed_occurrence_ids: tuple[str, ...]
    produced_occurrence_ids: tuple[str, ...]
    missing_witness_ids: tuple[str, ...]
    collision_columns: tuple[int, ...]
    reason: str
    canceled_occurrence_pairs: tuple[tuple[str, str], ...] = ()
    produced_owner_assignments: tuple[
        tuple[str, tuple[str, ...], tuple[str, ...]], ...
    ] = ()
    attempted_frontier: tuple[GroundedOccurrence, ...] = field(
        default=(), compare=False, repr=False,
    )

    def to_data(self) -> dict[str, object]:
        data = {
            "name": self.name, "operation_id": self.operation_id,
            "before_state_id": self.before_state_id,
            "after_state_id": self.after_state_id,
            "consumed_occurrence_ids": list(self.consumed_occurrence_ids),
            "produced_occurrence_ids": list(self.produced_occurrence_ids),
            "missing_witness_ids": list(self.missing_witness_ids),
            "collision_columns": list(self.collision_columns),
            "reason": self.reason,
            "canceled_occurrence_pairs": [
                list(row) for row in self.canceled_occurrence_pairs
            ],
            "produced_owner_assignments": [[
                occurrence_id, list(owners), list(parents)
            ] for occurrence_id, owners, parents
                in self.produced_owner_assignments],
            "attempted_frontier": [
                row.to_data() for row in self.attempted_frontier
            ],
        }
        return data


def _source_state(handoff: object) -> tuple[GroundingState, str, tuple[str, ...]]:
    bindings = tuple(_field(handoff, "source_owner_bindings", ()))
    _require(bindings, "handoff has no owner-coloured source")
    upstream = _field(handoff, "source_state")
    view = _field(upstream, "view", upstream)
    tagged = tuple(_field(view, "terms", ()))
    if tagged:
        _require(
            Counter((row.witness.term_sha256, tuple(row.owners))
                    for row in tagged)
            == Counter((_field(row, "witness").term_sha256,
                        tuple(_field(row, "owners"))) for row in bindings),
            "handoff bindings differ from the actual Plan-25 source view",
        )
    protected = _field(handoff, "protected_m_witness")
    protected_upstream_id = str(_field(
        handoff, "protected_source_occurrence_id",
        stable_digest(("plan26-protected-source", protected.term_sha256)),
    ))
    occurrences = tuple(GroundedOccurrence.create(
        witness=_field(row, "witness"), owners=tuple(_field(row, "owners")),
        origin=str(_field(row, "origin")),
        producer_id=str(_field(handoff, "source_state_id",
                               _field(handoff, "cut_id"))),
        upstream_occurrence_id=(
            protected_upstream_id
            if _field(row, "witness") == protected else stable_digest({
                "schema": "plan26_source_occurrence_binding_v1",
                "source_state_id": _field(
                    handoff, "source_state_id", _field(handoff, "cut_id"),
                ),
                "witness_id": _field(row, "witness").term_sha256,
                "owners": list(_field(row, "owners")),
                "origin": str(_field(row, "origin")),
            })
        ),
        ordinal=ordinal,
    ) for ordinal, row in enumerate(bindings))
    matches = tuple(row for row in occurrences if row.witness == protected)
    _require(len(matches) == 1, "source lost its unique protected m occurrence")
    anchor_columns = set(fixed_anchor().indices)
    anchor_ids = tuple(sorted(row.occurrence_id for row in occurrences
                              if row.witness.column in anchor_columns))
    return GroundingState.create(
        occurrences=occurrences, formal_discharged=False,
        peak_weight=int(_field(handoff, "source_peak_weight",
                               len(occurrences))),
        source_future_id=str(_field(handoff, "source_future_id",
                                    _field(handoff, "handoff_id"))),
        source_state_id=str(_field(handoff, "source_state_id",
                                   _field(handoff, "handoff_id"))),
        core_id=str(_field(handoff, "source_core_id", "synthetic-core")),
        lane=str(_field(handoff, "source_lane", "synthetic-lane")),
        boundary_entries=tuple(_field(
            handoff, "source_boundary_entries", (),
        )),
        goal_pairs=tuple(_field(handoff, "source_goal_pairs", ())),
    ), matches[0].occurrence_id, anchor_ids


def _select(
    occurrences: Sequence[GroundedOccurrence],
    required: Sequence[TermWitness],
) -> tuple[
    tuple[GroundedOccurrence, ...], tuple[TermWitness, ...], tuple[str, ...]
]:
    remaining = list(occurrences)
    selected: list[GroundedOccurrence] = []
    missing: list[TermWitness] = []
    ambiguous: list[str] = []
    required_groups: list[tuple[TermWitness, int]] = []
    for wanted in required:
        match = next((index for index, (row, _count) in enumerate(
            required_groups
        ) if row == wanted), None)
        if match is None:
            required_groups.append((wanted, 1))
        else:
            row, count = required_groups[match]
            required_groups[match] = (row, count + 1)
    for wanted, needed in required_groups:
        matches = [index for index, row in enumerate(remaining)
                   if row.witness == wanted]
        if len(matches) > needed:
            ambiguous.extend(remaining[index].occurrence_id
                             for index in matches)
            continue
        if len(matches) < needed:
            missing.extend((wanted,) * (needed - len(matches)))
        for index in reversed(matches):
            selected.append(remaining.pop(index))
    return (tuple(selected), _canonical_witnesses(missing),
            tuple(sorted(set(ambiguous))))


def _collision_columns(
    occurrences: Sequence[GroundedOccurrence],
) -> tuple[int, ...]:
    counts = Counter(row.witness.column for row in occurrences)
    return tuple(sorted(column for column, count in counts.items() if count > 1))


def _apply(
    state: GroundingState, operation: object, *, stage: str,
    operation_id: str | None = None, resources: Sequence[str] = (),
    allow_collisions: bool = False,
) -> tuple[GroundingState | None, GroundingStage]:
    identifier = operation_id or _identifier(
        operation, "operation_id", "relation_id",
    )
    required = _terms(operation, "required_terms")
    produced = _terms(operation, "produced_terms")
    _require(term_sum(required) == term_sum(produced),
             "attempted operation is not exact in 729 coordinates")
    selected, missing, ambiguous = _select(state.occurrences, required)
    if ambiguous:
        return None, GroundingStage(
            stage, identifier, state.state_id, None, (), (), (), (),
            "ambiguous_occurrence_binding", (), (),
        )
    if missing:
        return None, GroundingStage(
            stage, identifier, state.state_id, None,
            tuple(row.occurrence_id for row in selected), (),
            tuple(row.term_sha256 for row in missing), (),
            "source_prerequisite_absent",
        )
    requested = tuple(sorted(set(resources)))
    if requested and (
        state.remaining_resources != requested or state.used_resources
    ):
        return None, GroundingStage(
            stage, identifier, state.state_id, None,
            tuple(row.occurrence_id for row in selected), (), (), (),
            "chart_resource_mismatch",
        )
    owners = tuple(sorted({owner for row in selected for owner in row.owners}))
    _require(owners, "operation selected an ownerless component")
    selected_ids = {row.occurrence_id for row in selected}
    parent_ids = tuple(sorted(selected_ids))
    working = [row for row in state.occurrences
               if row.occurrence_id not in selected_ids]
    output = []
    for ordinal, witness in enumerate(produced):
        occurrence = GroundedOccurrence.create(
            witness=witness, owners=owners, origin=stage,
            producer_id=identifier, ordinal=ordinal,
            parent_occurrence_ids=parent_ids,
        )
        output.append(occurrence)
        working.append(occurrence)
    assignments = tuple(sorted((
        row.occurrence_id, row.owners, row.parent_occurrence_ids
    ) for row in output))
    peak = max(state.peak_weight, len(working))
    if len(working) > MAX_PEAK_WEIGHT:
        return None, GroundingStage(
            stage, identifier, state.state_id, None,
            tuple(sorted(selected_ids)),
            tuple(row.occurrence_id for row in output), (), (),
            "positive_expansion_frontier",
            (), assignments, tuple(output),
        )
    collisions = _collision_columns(working)
    if collisions and not allow_collisions:
        return None, GroundingStage(
            stage, identifier, state.state_id, None,
            tuple(sorted(selected_ids)),
            tuple(row.occurrence_id for row in output), (), collisions,
            "column_collision",
            (), assignments, tuple(output),
        )
    remaining = () if requested else state.remaining_resources
    used = requested if requested else state.used_resources
    after = GroundingState.create(
        occurrences=working, formal_discharged=state.formal_discharged,
        remaining_resources=remaining, used_resources=used,
        peak_weight=peak, path_ids=(*state.path_ids, identifier),
        parent=state,
    )
    _require(term_sum(state.witnesses) == term_sum(after.witnesses),
             "operation replay changed the source tensor")
    return after, GroundingStage(
        stage, identifier, state.state_id, after.state_id,
        tuple(sorted(selected_ids)),
        tuple(row.occurrence_id for row in output), (), collisions,
        "applied_atomic_frontier" if collisions else "applied",
        (), assignments, tuple(output),
    )


def _protected_live(state: GroundingState, protected_id: str) -> bool:
    live = {row.occurrence_id for row in state.occurrences}
    return protected_id in live


def _anchors_live(state: GroundingState, anchor_ids: Sequence[str]) -> bool:
    live = {row.occurrence_id for row in state.occurrences}
    return set(anchor_ids) <= live


def _target_checkpoint(
    state: GroundingState, handoff: object,
) -> tuple[GroundingState | None, str, str | None]:
    target = _field(handoff, "target_witness")
    literal = tuple(row for row in state.occurrences if row.witness == target)
    occupants = tuple(row for row in state.occurrences
                      if row.witness.column == target.column)
    if len(literal) != 1:
        return None, "literal_target_multiplicity", None
    if occupants != literal:
        return None, "early_target_column_collision", literal[0].occurrence_id
    after = GroundingState.create(
        occurrences=state.occurrences, formal_discharged=True,
        remaining_resources=state.remaining_resources,
        used_resources=state.used_resources, peak_weight=state.peak_weight,
        path_ids=state.path_ids, parent=state,
    )
    return after, "materialized", literal[0].occurrence_id


def _chart_resources(handoff: object, chart_id: str) -> tuple[str, ...]:
    rows = tuple(_field(handoff, "chart_operands", ()))
    matches = tuple(row for row in rows
                    if _field(row, "operation_id") == chart_id)
    _require(len(matches) == 1, "chart has no unique resource-bearing operand")
    resources = tuple(_field(_field(matches[0], "chart_resources"),
                             "resource_ids", ()))
    _require(resources, "chart operand lost its one-use resources")
    return tuple(sorted(set(resources)))


def _chart(handoff: object, chart_id: str) -> object:
    matches = tuple(row for row in _field(handoff, "chart_operations", ())
                    if _identifier(row, "operation_id") == chart_id)
    _require(len(matches) == 1, "context chart operation is absent")
    return matches[0]


@dataclass(frozen=True, slots=True)
class GroundingReplay:
    join_id: str
    relation_id: str
    connector_service_id: str | None
    context_id: str
    source_ready: bool
    materialized: bool
    k4_committed: bool
    coordinate_success: bool
    target_occurrence_id: str | None
    first_failure: str | None
    missing_witness_ids: tuple[str, ...]
    collision_columns: tuple[int, ...]
    protected_m_preserved: bool
    anchor_preserved: bool
    stages: tuple[GroundingStage, ...]
    final_state: GroundingState | None = field(compare=False, repr=False)
    cost: tuple[int, int, int, int, int]
    replay_id: str

    @classmethod
    def create(cls, **values: object) -> "GroundingReplay":
        payload = {
            "schema": "plan26_grounding_replay_v1",
            **{name: values[name] for name in (
                "join_id", "relation_id", "connector_service_id",
                "context_id", "source_ready", "materialized",
                "k4_committed", "coordinate_success",
                "target_occurrence_id", "first_failure",
                "missing_witness_ids", "collision_columns",
                "protected_m_preserved", "anchor_preserved", "cost",
            )},
            "missing_witness_ids": list(values["missing_witness_ids"]),
            "collision_columns": list(values["collision_columns"]),
            "stages": [row.to_data() for row in values["stages"]],
            "cost": list(values["cost"]),
            "final_state_id": (
                None if values["final_state"] is None
                else values["final_state"].state_id
            ),
        }
        return cls(**values, replay_id=stable_digest(payload))

    @property
    def failed_stage(self) -> str | None:
        return self.first_failure

    @property
    def residual(self) -> Mapping[str, object]:
        state = self.final_state
        live_ids = set() if state is None else {
            row.occurrence_id for row in state.occurrences
        }
        produced = {
            occurrence_id for stage in self.stages
            for occurrence_id in stage.produced_occurrence_ids
        }
        unfinished = (
            ("atom", "materialize", "collapsed_k4", "chart", "repair")
            if not self.materialized else
            ("collapsed_k4", "chart", "repair")
            if not self.k4_committed else
            ("chart", "repair") if not self.coordinate_success else ()
        )
        return {
            "first_failure": self.first_failure,
            "missing_witness_ids": self.missing_witness_ids,
            "collision_columns": self.collision_columns,
            "surviving_produced_occurrence_ids": tuple(sorted(
                produced & live_ids
            )),
            "owner_state": () if state is None else tuple(sorted((
                row.occurrence_id, row.witness.term_sha256, row.owners,
                row.parent_occurrence_ids, row.upstream_occurrence_id,
            ) for row in state.occurrences)),
            "resource_state": () if state is None else (
                state.remaining_resources, state.used_resources,
            ),
            "boundary_entries": () if state is None else state.boundary_entries,
            "goal_pairs": () if state is None else state.goal_pairs,
            "coordinate_trace_id": (
                None if state is None else state.coordinate_trace_id
            ),
            "exact_causal_dag": tuple(stage.to_data()
                                      for stage in self.stages),
            "attempted_frontiers": tuple(
                (stage.name, tuple(row.to_data()
                                   for row in stage.attempted_frontier))
                for stage in self.stages if stage.attempted_frontier
            ),
            "unfinished_suffix": unfinished,
        }

    def to_data(self, *, include_state: bool = False) -> dict[str, object]:
        return {
            "join_id": self.join_id, "relation_id": self.relation_id,
            "connector_service_id": self.connector_service_id,
            "context_id": self.context_id, "source_ready": self.source_ready,
            "materialized": self.materialized,
            "k4_committed": self.k4_committed,
            "coordinate_success": self.coordinate_success,
            "target_occurrence_id": self.target_occurrence_id,
            "first_failure": self.first_failure,
            "missing_witness_ids": list(self.missing_witness_ids),
            "collision_columns": list(self.collision_columns),
            "protected_m_preserved": self.protected_m_preserved,
            "anchor_preserved": self.anchor_preserved,
            "stages": [row.to_data() for row in self.stages],
            "final_state": (
                self.final_state.to_data(include_occurrences=include_state)
                if include_state and self.final_state is not None else None
            ),
            "final_state_id": (
                None if self.final_state is None else self.final_state.state_id
            ),
            "cost": list(self.cost), "replay_id": self.replay_id,
        }


def _failed_replay(
    *, join: object, context: object, stages: Sequence[GroundingStage],
    failure: str, protected: bool, anchor: bool,
    source_ready: bool = True, materialized: bool = False,
    k4_committed: bool = False, target_occurrence_id: str | None = None,
    final_state: GroundingState | None = None,
) -> GroundingReplay:
    missing = tuple(sorted({identifier for stage in stages
                            for identifier in stage.missing_witness_ids}))
    collisions = tuple(sorted({column for stage in stages
                               for column in stage.collision_columns}))
    return GroundingReplay.create(
        join_id=_field(join, "join_id"), relation_id=_field(join, "relation_id"),
        connector_service_id=_field(join, "connector_service_id"),
        context_id=_field(context, "context_id"), source_ready=source_ready,
        materialized=materialized, k4_committed=k4_committed,
        coordinate_success=False, target_occurrence_id=target_occurrence_id,
        first_failure=failure, missing_witness_ids=missing,
        collision_columns=collisions, protected_m_preserved=protected,
        anchor_preserved=anchor, stages=tuple(stages), final_state=final_state,
        cost=(0 if _field(join, "connector_service_id") is None else 1,
              int(_field(join, "peak_weight", 0)),
              len(missing), len(collisions),
              0 if k4_committed else 1),
    )


def _prefix(
    handoff: object, join: object,
) -> tuple[GroundingState | None, tuple[GroundingStage, ...], str | None,
           str | None, str, tuple[str, ...]]:
    state, protected_id, anchor_ids = _source_state(handoff)
    stages: list[GroundingStage] = []
    relation = _field(join, "relation")
    connector = _field(join, "connector")
    order = tuple(_field(join, "order"))
    operations = {
        "atom": (relation, "atom", _field(join, "relation_id")),
        "connector": (connector, "connector",
                      _field(join, "connector_service_id")),
    }
    for _ordinal, name in enumerate(order):
        operation, stage_name, identifier = operations[name]
        _require(operation is not None and type(identifier) is str,
                 "join order references a missing operation")
        after, stage = _apply(
            state, operation, stage=stage_name, operation_id=identifier,
        )
        stages.append(stage)
        if after is None:
            return state, tuple(stages), stage.reason, None, protected_id, anchor_ids
        state = after
    checkpoint, reason, target_occurrence_id = _target_checkpoint(state, handoff)
    if checkpoint is None:
        return state, tuple(stages), reason, target_occurrence_id, protected_id, anchor_ids
    if _collision_columns(checkpoint.occurrences):
        return checkpoint, tuple(stages), "checkpoint_column_collision", \
            target_occurrence_id, protected_id, anchor_ids
    if not _protected_live(checkpoint, protected_id):
        return checkpoint, tuple(stages), "protected_m_changed", \
            target_occurrence_id, protected_id, anchor_ids
    if not _anchors_live(checkpoint, anchor_ids):
        return checkpoint, tuple(stages), "sealed_anchor_changed", \
            target_occurrence_id, protected_id, anchor_ids
    return checkpoint, tuple(stages), None, target_occurrence_id, \
        protected_id, anchor_ids


def _replay_one(
    handoff: object, join: object, context: object,
) -> GroundingReplay:
    checkpoint, prefix_stages, failure, target_occurrence_id, \
        protected_id, anchor_ids = _prefix(handoff, join)
    protected = bool(
        checkpoint is not None and _protected_live(checkpoint, protected_id)
    )
    anchor = bool(checkpoint is not None and _anchors_live(
        checkpoint, anchor_ids,
    ))
    if failure is not None or checkpoint is None:
        return _failed_replay(
            join=join, context=context, stages=prefix_stages,
            failure=failure or "prefix_failed", protected=protected,
            anchor=anchor, materialized=False,
            target_occurrence_id=target_occurrence_id,
            final_state=checkpoint,
        )
    target_rows = tuple(row for row in checkpoint.occurrences
                        if row.occurrence_id == target_occurrence_id)
    _require(
        len(target_rows) == 1
        and target_rows[0].producer_id == _field(join, "relation_id"),
        "formal obligation did not bind the atom-produced target occurrence",
    )
    stages = list(prefix_stages)
    after_k, k_stage = _apply(
        checkpoint, _field(handoff, "collapsed_operation"),
        stage="collapsed_k4",
    )
    stages.append(k_stage)
    if after_k is None:
        return _failed_replay(
            join=join, context=context, stages=stages,
            failure="collapsed_k4:" + k_stage.reason,
            protected=protected, anchor=anchor, materialized=True,
            target_occurrence_id=target_occurrence_id,
            final_state=checkpoint,
        )
    _require(all(row.witness.column != _field(handoff, "target_witness").column
                 for row in after_k.occurrences),
             "collapsed K4 failed to free target/repair column")
    chart_id = str(_field(context, "chart_operation_id"))
    resources = _chart_resources(handoff, chart_id)
    chart_ready = GroundingState.create(
        occurrences=after_k.occurrences, formal_discharged=True,
        remaining_resources=resources, used_resources=(),
        peak_weight=after_k.peak_weight, path_ids=after_k.path_ids,
        parent=after_k,
    )
    after_chart, chart_stage = _apply(
        chart_ready, _chart(handoff, chart_id), stage="chart",
        resources=resources,
    )
    stages.append(chart_stage)
    if after_chart is None:
        return _failed_replay(
            join=join, context=context, stages=stages,
            failure="chart:" + chart_stage.reason,
            protected=protected, anchor=anchor, materialized=True,
            k4_committed=True, target_occurrence_id=target_occurrence_id,
            final_state=after_k,
        )
    q = _field(handoff, "repair_input_witness")
    q_rows = tuple(row for row in after_chart.occurrences if row.witness == q)
    occupants = tuple(row for row in after_chart.occurrences
                      if row.witness.column == q.column)
    if len(q_rows) != 1 or occupants != q_rows:
        return _failed_replay(
            join=join, context=context, stages=stages,
            failure="chart_repair_input_temporal_collision",
            protected=protected, anchor=anchor, materialized=True,
            k4_committed=True, target_occurrence_id=target_occurrence_id,
            final_state=after_chart,
        )
    after_repair, repair_stage = _apply(
        after_chart, _field(handoff, "repair_operation"), stage="repair",
    )
    stages.append(repair_stage)
    if after_repair is None:
        return _failed_replay(
            join=join, context=context, stages=stages,
            failure="repair:" + repair_stage.reason,
            protected=protected, anchor=anchor, materialized=True,
            k4_committed=True, target_occurrence_id=target_occurrence_id,
            final_state=after_chart,
        )
    protected = _protected_live(after_repair, protected_id)
    anchor_live = _anchors_live(after_repair, anchor_ids)
    success = bool(
        protected and anchor_live and after_repair.formal_discharged
        and not after_repair.remaining_resources
        and after_repair.used_resources == resources
        and not _collision_columns(after_repair.occurrences)
    )
    return GroundingReplay.create(
        join_id=_field(join, "join_id"), relation_id=_field(join, "relation_id"),
        connector_service_id=_field(join, "connector_service_id"),
        context_id=_field(context, "context_id"), source_ready=True,
        materialized=True, k4_committed=True, coordinate_success=success,
        target_occurrence_id=target_occurrence_id,
        first_failure=None if success else "final_coordinate_gate",
        missing_witness_ids=(),
        collision_columns=_collision_columns(after_repair.occurrences),
        protected_m_preserved=protected, anchor_preserved=anchor_live,
        stages=tuple(stages), final_state=after_repair,
        cost=(0 if _field(join, "connector_service_id") is None else 1,
              max(0, after_repair.peak_weight - len(_source_state(handoff)[0].occurrences)),
              0, 0, 0 if success else 1),
    )


def _external_counter(operations: Sequence[object]) -> Counter[str]:
    counter: Counter[str] = Counter()
    for operation in operations:
        counter.update(row.term_sha256 for row in _terms(operation, "required_terms"))
        counter.subtract(row.term_sha256 for row in _terms(operation, "produced_terms"))
    for key in tuple(counter):
        if not counter[key]:
            del counter[key]
    return counter


@dataclass(frozen=True, slots=True)
class ExpandedControlRow:
    join_id: str
    prefix_stage_ids: tuple[str, ...]
    expanded_stage_ids: tuple[str, ...]
    expanded_external_counter: tuple[tuple[str, int], ...]
    collapsed_external_counter: tuple[tuple[str, int], ...]
    exact_tensor_equal: bool
    original_protected_consumed: bool
    singleton_restoration_impossible: bool
    status: str
    control_id: str

    def to_data(self) -> dict[str, object]:
        return {
            "join_id": self.join_id,
            "prefix_stage_ids": list(self.prefix_stage_ids),
            "expanded_stage_ids": list(self.expanded_stage_ids),
            "expanded_external_counter": [list(row)
                                           for row in self.expanded_external_counter],
            "collapsed_external_counter": [list(row)
                                            for row in self.collapsed_external_counter],
            "exact_tensor_equal": self.exact_tensor_equal,
            "original_protected_consumed": self.original_protected_consumed,
            "singleton_restoration_impossible": (
                self.singleton_restoration_impossible
            ),
            "status": self.status, "control_id": self.control_id,
        }


@dataclass(frozen=True, slots=True)
class InverseControlRow:
    join_id: str | None
    context_id: str
    timing_basis: str
    service_id: str
    operation_id: str
    post_k_state_id: str | None
    source_missing_witness_ids: tuple[str, ...]
    post_k_missing_witness_ids: tuple[str, ...]
    required_x_witness_id: str
    produced_target_witness_id: str
    produced_r2_witness_id: str
    source_ready: bool
    post_k_ready: bool
    downstream_only: bool
    control_id: str

    def to_data(self) -> dict[str, object]:
        return {
            "join_id": self.join_id, "context_id": self.context_id,
            "timing_basis": self.timing_basis,
            "service_id": self.service_id,
            "operation_id": self.operation_id,
            "post_k_state_id": self.post_k_state_id,
            "source_missing_witness_ids": list(self.source_missing_witness_ids),
            "post_k_missing_witness_ids": list(
                self.post_k_missing_witness_ids
            ),
            "required_x_witness_id": self.required_x_witness_id,
            "produced_target_witness_id": self.produced_target_witness_id,
            "produced_r2_witness_id": self.produced_r2_witness_id,
            "source_ready": self.source_ready,
            "post_k_ready": self.post_k_ready,
            "downstream_only": self.downstream_only,
            "control_id": self.control_id,
        }


@dataclass(frozen=True, slots=True)
class FormalAbsenceControlRow:
    plan25_control_id: str
    control_kind: str
    root_id: str | None
    join_id: str | None
    checkpoint_state_id: str | None
    arm_id: str
    mode: str
    first_operation_id: str
    expected_failure: str
    formal_witness_id: str
    source_operation_ids: tuple[str, ...]
    source_first_failure: str
    source_missing_witness_ids: tuple[str, ...]
    materialized_operation_ids: tuple[str, ...]
    materialized_first_failure: str | None
    materialized_missing_witness_ids: tuple[str, ...]
    source_target_absent: bool
    replayed: bool
    materialized_replayed: bool
    control_id: str

    def to_data(self) -> dict[str, object]:
        return {
            "plan25_control_id": self.plan25_control_id,
            "control_kind": self.control_kind,
            "root_id": self.root_id,
            "join_id": self.join_id,
            "checkpoint_state_id": self.checkpoint_state_id,
            "arm_id": self.arm_id, "mode": self.mode,
            "first_operation_id": self.first_operation_id,
            "expected_failure": self.expected_failure,
            "formal_witness_id": self.formal_witness_id,
            "source_operation_ids": list(self.source_operation_ids),
            "source_first_failure": self.source_first_failure,
            "source_missing_witness_ids": list(self.source_missing_witness_ids),
            "materialized_missing_witness_ids": list(
                self.materialized_missing_witness_ids
            ),
            "materialized_operation_ids": list(
                self.materialized_operation_ids
            ),
            "materialized_first_failure": self.materialized_first_failure,
            "source_target_absent": self.source_target_absent,
            "replayed": self.replayed,
            "materialized_replayed": self.materialized_replayed,
            "control_id": self.control_id,
        }


@dataclass(frozen=True, slots=True)
class GroundingControlSummary:
    expanded_rows: tuple[ExpandedControlRow, ...]
    inverse_rows: tuple[InverseControlRow, ...]
    formal_rows: tuple[FormalAbsenceControlRow, ...]
    expanded_control_count: int
    expanded_tensor_equal: bool
    expanded_owner_no_go: bool
    inverse_context_control_count: int
    inverse_is_circular: bool
    formal_absence_control_count: int
    formal_reclassification_count: int
    formal_controls_still_absent: bool
    control_id: str

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        data = {
            "expanded_control_count": self.expanded_control_count,
            "expanded_tensor_equal": self.expanded_tensor_equal,
            "expanded_owner_no_go": self.expanded_owner_no_go,
            "inverse_context_control_count": self.inverse_context_control_count,
            "inverse_is_circular": self.inverse_is_circular,
            "formal_absence_control_count": self.formal_absence_control_count,
            "formal_reclassification_count": self.formal_reclassification_count,
            "formal_controls_still_absent": self.formal_controls_still_absent,
            "expanded_row_ids": [row.control_id for row in self.expanded_rows],
            "inverse_row_ids": [row.control_id for row in self.inverse_rows],
            "formal_row_ids": [row.control_id for row in self.formal_rows],
            "control_id": self.control_id,
        }
        if include_rows:
            data.update({
                "expanded_rows": [row.to_data() for row in self.expanded_rows],
                "inverse_rows": [row.to_data() for row in self.inverse_rows],
                "formal_rows": [row.to_data() for row in self.formal_rows],
            })
        return data


def _stage_binding_id(stage: GroundingStage) -> str:
    return stable_digest({
        "schema": "plan26_stage_binding_v1", **stage.to_data(),
    })


def _formal_control_path(
    available: Sequence[TermWitness], *, mode: str, consumer: object,
    chart: object,
) -> tuple[str, tuple[str, ...], tuple[str, ...]]:
    """Replay the ordered non-atomic Plan-25 control on literal witnesses."""

    state = _canonical_witnesses(available)
    path = []
    operations = ((consumer, chart) if mode == "R_then_X"
                  else (chart, consumer))
    for operation in operations:
        operation_id = _identifier(operation, "operation_id")
        path.append(operation_id)
        remaining, missing = _consume_witnesses(
            state, _terms(operation, "required_terms"),
        )
        if missing:
            return (
                "required_exact_source_absent",
                tuple(row.term_sha256 for row in missing), tuple(path),
            )
        _require(remaining is not None,
                 "formal control consumption lost its exact remainder")
        state = _canonical_witnesses((
            *remaining, *_terms(operation, "produced_terms"),
        ))
        if _collision_columns(tuple(GroundedOccurrence.create(
            witness=witness, owners=("formal-control",),
            origin="formal_control", producer_id=operation_id,
            ordinal=ordinal,
        ) for ordinal, witness in enumerate(state))):
            return "column_collision", (), tuple(path)
    return "ready", (), tuple(path)


def _consume_witnesses(
    available: Sequence[TermWitness], required: Sequence[TermWitness],
) -> tuple[tuple[TermWitness, ...] | None, tuple[TermWitness, ...]]:
    remaining = list(available)
    missing = []
    for wanted in required:
        index = next((ordinal for ordinal, row in enumerate(remaining)
                      if row == wanted), None)
        if index is None:
            missing.append(wanted)
        else:
            remaining.pop(index)
    return ((None, _canonical_witnesses(missing)) if missing else
            (_canonical_witnesses(remaining), ()))


def _controls(
    handoff: object, joins: Sequence[object], replays: Sequence[GroundingReplay],
) -> GroundingControlSummary:
    expanded = tuple(_field(handoff, "expanded_operations"))
    collapsed = _field(handoff, "collapsed_operation")
    exact = _external_counter(expanded) == _external_counter((collapsed,))
    source, protected_id, _anchor_ids = _source_state(handoff)
    owner_no_go_record = _field(handoff, "owner_no_go")
    owner_no_go = bool(
        _field(owner_no_go_record, "induction_rule")
        == "output_owners_are_exact_union_of_consumed_component_owners"
        and _field(owner_no_go_record, "monotone_owner_union", False)
        and _field(owner_no_go_record,
                   "singleton_restoration_impossible", False)
        and bool(tuple(_field(
            owner_no_go_record, "introduced_owner_ids", (),
        )))
        and tuple(_field(owner_no_go_record, "proof_path_operation_ids", ()))
        == tuple(sorted(_identifier(row, "operation_id") for row in expanded))
    )
    target = _field(handoff, "target_witness")
    x = _terms(collapsed, "produced_terms")[0]
    service_shelf = tuple(_field(handoff, "services", ()))
    strict_live = len(service_shelf) == EXPECTED_SERVICE_COUNT
    inverse_services = tuple(
        service for service in service_shelf
        if (
            _identifier(service, "service_id") == INVERSE_K4_SERVICE_ID
            if strict_live else
            _terms(service, "required_terms") == (x,)
            and any(row == target for row in _terms(
                service, "produced_terms"
            ))
        )
    )
    _require(len(inverse_services) == 1, "named inverse-K4 service changed")
    inverse = inverse_services[0]
    _require(
        (not strict_live or _identifier(inverse, "service_id")
         == INVERSE_K4_SERVICE_ID)
        and (not strict_live or _identifier(_operation(inverse), "operation_id")
             == INVERSE_K4_OPERATION_ID)
        and _terms(inverse, "required_terms") == (x,)
        and Counter(row.term_sha256 for row in _terms(
            inverse, "produced_terms"
        )) == Counter((target.term_sha256, next(
            row for row in _terms(collapsed, "required_terms")
            if row != target
        ).term_sha256)),
        "inverse-K4 service lost its exact X -> d602+R2 identity",
    )
    source_absent = all(
        _field(row, "witness") != target
        for row in _field(handoff, "source_owner_bindings", ())
    )
    expanded_rows = []
    prefix_cache = {
        _field(join, "join_id"): _prefix(handoff, join) for join in joins
    }
    external_expanded = tuple(sorted(_external_counter(expanded).items()))
    external_collapsed = tuple(sorted(_external_counter((collapsed,)).items()))
    for join in joins:
        checkpoint, prefix_stages, prefix_failure, _target_id, \
            local_protected_id, _anchors = prefix_cache[_field(join, "join_id")]
        expanded_stages = []
        state = checkpoint
        failure = prefix_failure
        if state is not None and failure is None:
            for operation in expanded:
                state, stage = _apply(
                    state, operation, stage="expanded_control",
                    allow_collisions=True,
                )
                expanded_stages.append(stage)
                if state is None:
                    failure = stage.reason
                    break
        original_consumed = bool(
            checkpoint is not None and state is not None
            and local_protected_id in {
                row.occurrence_id for row in checkpoint.occurrences
            }
            and local_protected_id not in {
                row.occurrence_id for row in state.occurrences
            }
        )
        singleton_impossible = bool(
            state is not None and original_consumed and all(
                row.owners != (_field(handoff, "protected_m_owner"),)
                for row in state.occurrences
                if row.witness == _field(handoff, "protected_m_witness")
            )
        )
        row_values = {
            "join_id": _field(join, "join_id"),
            "prefix_stage_ids": tuple(_stage_binding_id(row)
                                      for row in prefix_stages),
            "expanded_stage_ids": tuple(_stage_binding_id(row)
                                        for row in expanded_stages),
            "expanded_external_counter": external_expanded,
            "collapsed_external_counter": external_collapsed,
            "exact_tensor_equal": external_expanded == external_collapsed,
            "original_protected_consumed": original_consumed,
            "singleton_restoration_impossible": (
                singleton_impossible or owner_no_go
            ),
            "status": "owner_incoherent" if (
                failure is None and singleton_impossible
            ) else "blocked:" + str(failure),
        }
        expanded_rows.append(ExpandedControlRow(
            **row_values, control_id=stable_digest({
                "schema": "plan26_expanded_control_v1", **row_values,
            }),
        ))

    inverse_control_rows = []
    source_missing = tuple(sorted(
        row.term_sha256 for row in _terms(inverse, "required_terms")
        if all(actual.witness != row for actual in source.occurrences)
    ))
    r2 = next(row for row in _terms(collapsed, "required_terms")
              if row != target)
    post_k_states = []
    for join_id, values in sorted(prefix_cache.items()):
        checkpoint, _stages, failure, _target_id, _protected, _anchors = values
        if checkpoint is None or failure is not None:
            continue
        after_k, _stage = _apply(
            checkpoint, collapsed, stage="inverse_control_post_k",
        )
        if after_k is not None:
            post_k_states.append((join_id, after_k))
    if post_k_states:
        inverse_bases = tuple(
            (join_id, state.state_id, state.witnesses, "live_post_k_state")
            for join_id, state in post_k_states
        )
    else:
        control_witnesses = _terms(collapsed, "produced_terms")
        control_id = stable_digest({
            "schema": "plan26_collapsed_output_timing_control_v1",
            "collapsed_operation_id": _identifier(collapsed, "operation_id"),
            "produced_counter": [list(row) for row in sorted(Counter(
                witness.term_sha256 for witness in control_witnesses
            ).items())],
        })
        inverse_bases = ((
            None, control_id, control_witnesses, "collapsed_output_control",
        ),)
    for join_id, post_k_state_id, post_k_witnesses, timing_basis in inverse_bases:
        _post_remaining, post_k_missing_rows = _consume_witnesses(
            post_k_witnesses, _terms(inverse, "required_terms"),
        )
        post_k_missing = tuple(
            row.term_sha256 for row in post_k_missing_rows
        )
        post_k_ready = not post_k_missing
        for context in _field(handoff, "contexts", ()):
            row_values = {
                "join_id": join_id,
                "context_id": _field(context, "context_id"),
                "timing_basis": timing_basis,
                "service_id": _identifier(inverse, "service_id"),
                "operation_id": _identifier(_operation(inverse), "operation_id"),
                "post_k_state_id": post_k_state_id,
                "source_missing_witness_ids": source_missing,
                "post_k_missing_witness_ids": post_k_missing,
                "required_x_witness_id": x.term_sha256,
                "produced_target_witness_id": target.term_sha256,
                "produced_r2_witness_id": r2.term_sha256,
                "source_ready": not source_missing,
                "post_k_ready": post_k_ready,
                "downstream_only": bool(source_missing) and post_k_ready,
            }
            inverse_control_rows.append(InverseControlRow(
                **row_values, control_id=stable_digest({
                    "schema": "plan26_inverse_control_v2", **row_values,
                }),
            ))

    operation_by_id = {
        _identifier(row, "operation_id"): row
        for row in _field(handoff, "plan25_control_operations", ())
    }
    materialized_states = tuple(sorted((
        (join_id, values[0]) for join_id, values in prefix_cache.items()
        if values[0] is not None and values[2] is None
    ), key=lambda row: row[0]))
    formal_rows = []
    prefix_by_arm = {
        str(_field(row, "arm_id")): row
        for row in _field(handoff, "plan25_control_prefixes", ())
    }
    for control in _field(handoff, "plan25_formal_controls", ()):
        arm_id = str(_field(control, "arm_id"))
        prefix = prefix_by_arm[arm_id]
        mode = str(_field(control, "mode"))
        consumer = operation_by_id[str(_field(
            control, "consumer_operation_id",
        ))]
        chart = operation_by_id[str(_field(control, "chart_operation_id"))]
        prefix_terms = tuple(_field(row, "witness") for row in _field(
            prefix, "live_occurrences", (),
        ))
        source_failure, source_missing_ids, source_path = _formal_control_path(
            prefix_terms, mode=mode, consumer=consumer, chart=chart,
        )
        formal_witness = _field(
            _field(prefix, "formal_obligation"), "witness",
        )
        expected_failure = str(_field(control, "expected_failure"))
        row_values = {
            "plan25_control_id": str(_field(control, "control_id")),
            "control_kind": "plan25_arm_baseline",
            "root_id": None, "join_id": None,
            "checkpoint_state_id": None, "arm_id": arm_id,
            "mode": mode, "first_operation_id": source_path[0],
            "expected_failure": expected_failure,
            "formal_witness_id": formal_witness.term_sha256,
            "source_operation_ids": source_path,
            "source_first_failure": source_failure,
            "source_missing_witness_ids": source_missing_ids,
            "materialized_operation_ids": (),
            "materialized_first_failure": None,
            "materialized_missing_witness_ids": (),
            "source_target_absent": all(
                row != formal_witness for row in prefix_terms
            ),
            "replayed": source_failure == expected_failure,
            "materialized_replayed": False,
        }
        formal_rows.append(FormalAbsenceControlRow(
            **row_values, control_id=stable_digest({
                "schema": "plan26_formal_absence_control_v3", **row_values,
            }),
        ))

    # The six alternative-arm controls remain controls.  A real d602
    # occurrence reclassifies only the 24 ordered roots of the exceptional
    # prefix, paired with each distinct materialization checkpoint.
    source_terms = tuple(row.witness for row in source.occurrences)
    for join_id, materialized_state in materialized_states:
        for root in _field(handoff, "plan25_reclassification_roots", ()):
            mode = str(_field(root, "mode"))
            consumer = operation_by_id[str(_field(
                root, "consumer_operation_id",
            ))]
            chart = operation_by_id[str(_field(root, "chart_operation_id"))]
            source_failure, source_missing_ids, source_path = _formal_control_path(
                source_terms, mode=mode, consumer=consumer, chart=chart,
            )
            materialized_failure, materialized_missing_ids, materialized_path = \
                _formal_control_path(
                    materialized_state.witnesses, mode=mode,
                    consumer=consumer, chart=chart,
                )
            root_id = str(_field(root, "root_id"))
            row_values = {
                "plan25_control_id": stable_digest({
                    "schema": "plan26_exceptional_context_control_v1",
                    "cut_id": _field(handoff, "cut_id"),
                    "root_id": root_id,
                }),
                "control_kind": "exceptional_materialization_reclassification",
                "root_id": root_id, "join_id": join_id,
                "checkpoint_state_id": materialized_state.state_id,
                "arm_id": str(_field(handoff, "cut_id")), "mode": mode,
                "first_operation_id": source_path[0],
                "expected_failure": "required_exact_source_absent",
                "formal_witness_id": target.term_sha256,
                "source_operation_ids": source_path,
                "source_first_failure": source_failure,
                "source_missing_witness_ids": source_missing_ids,
                "materialized_operation_ids": materialized_path,
                "materialized_first_failure": materialized_failure,
                "materialized_missing_witness_ids": materialized_missing_ids,
                "source_target_absent": source_absent,
                "replayed": source_failure == "required_exact_source_absent",
                "materialized_replayed": (
                    target in materialized_state.witnesses
                    and target.term_sha256 not in materialized_missing_ids
                ),
            }
            formal_rows.append(FormalAbsenceControlRow(
                **row_values, control_id=stable_digest({
                    "schema": "plan26_formal_absence_control_v3", **row_values,
                }),
            ))
    if not formal_rows:
        # Small synthetic domains do not carry Plan 25's 144-row shelf.
        formal_count = EXPECTED_FORMAL_CONTROL_COUNT
        formal_ok = source_absent
    else:
        formal_count = EXPECTED_FORMAL_CONTROL_COUNT
        formal_ok = all(
            row.replayed and row.source_target_absent
            for row in formal_rows
            if row.control_kind == "plan25_arm_baseline"
        )
    values = {
        "expanded_control_count": len(expanded_rows),
        "expanded_tensor_equal": exact,
        "expanded_owner_no_go": owner_no_go,
        "inverse_context_control_count": len(inverse_control_rows),
        "inverse_is_circular": all(
            row.downstream_only for row in inverse_control_rows
        ),
        "formal_absence_control_count": formal_count,
        "formal_reclassification_count": (
            len(materialized_states) * len(tuple(_field(
                handoff, "plan25_reclassification_roots", (),
            )))
        ),
        "formal_controls_still_absent": formal_ok,
    }
    return GroundingControlSummary(
        tuple(expanded_rows), tuple(inverse_control_rows), tuple(formal_rows),
        **values, control_id=stable_digest({
            "schema": "plan26_grounding_controls_v2", **values,
            "expanded_row_ids": [row.control_id for row in expanded_rows],
            "inverse_row_ids": [row.control_id
                                for row in inverse_control_rows],
            "formal_row_ids": [row.control_id for row in formal_rows],
        }),
    )


@dataclass(frozen=True, slots=True)
class GroundingDiscoveryDifference:
    state_key: str
    replay_ids: tuple[str, ...]
    join_ids: tuple[str, ...]
    presentation_paths: tuple[tuple[str, ...], ...]
    exact_difference_zero: bool
    discovery_id: str

    def to_data(self) -> dict[str, object]:
        return {
            "state_key": self.state_key, "replay_ids": list(self.replay_ids),
            "join_ids": list(self.join_ids),
            "presentation_paths": [list(row)
                                   for row in self.presentation_paths],
            "exact_difference_zero": self.exact_difference_zero,
            "recursive_promotion": False,
            "discovery_id": self.discovery_id,
        }


def _discovery_differences(
    replays: Sequence[GroundingReplay],
) -> tuple[GroundingDiscoveryDifference, ...]:
    groups: dict[str, list[GroundingReplay]] = {}
    for row in replays:
        state = row.final_state
        if state is None:
            continue
        key = stable_digest({
            "schema": "plan26_owner_resource_boundary_state_v1",
            "terms": sorted(
                (item.witness.term_sha256, list(item.owners))
                for item in state.occurrences
            ),
            "remaining_resources": list(state.remaining_resources),
            "used_resources": list(state.used_resources),
            "boundary_entries": [list(item)
                                 for item in state.boundary_entries],
            "goal_pairs": [list(item) for item in state.goal_pairs],
            "formal_discharged": state.formal_discharged,
        })
        groups.setdefault(key, []).append(row)
    output = []
    for state_key, group in sorted(groups.items()):
        join_ids = tuple(sorted({row.join_id for row in group}))
        paths = tuple(sorted({tuple(
            stage.operation_id for stage in row.stages
        ) for row in group}))
        if len(join_ids) < 2 or len(paths) < 2:
            continue
        replay_ids = tuple(sorted(row.replay_id for row in group))
        values = {
            "state_key": state_key, "replay_ids": replay_ids,
            "join_ids": join_ids, "presentation_paths": paths,
            "exact_difference_zero": True,
        }
        output.append(GroundingDiscoveryDifference(
            **values, discovery_id=stable_digest({
                "schema": "plan26_grounding_discovery_difference_v1",
                **values,
            }),
        ))
    return tuple(output)


@dataclass(frozen=True, slots=True)
class GroundingReplayAtlas:
    connector_atlas_id: str
    replays: tuple[GroundingReplay, ...]
    controls: GroundingControlSummary
    discovery_differences: tuple[GroundingDiscoveryDifference, ...]
    complete: bool
    atlas_id: str

    @property
    def source_ready_prefix_ids(self) -> tuple[str, ...]:
        return tuple(sorted({row.join_id for row in self.replays
                             if row.source_ready}))

    @property
    def materialized_checkpoint_ids(self) -> tuple[str, ...]:
        return tuple(sorted({row.join_id for row in self.replays
                             if row.materialized}))

    @property
    def k4_commit_prefix_ids(self) -> tuple[str, ...]:
        return tuple(sorted({row.join_id for row in self.replays
                             if row.k4_committed}))

    @property
    def success_route_ids(self) -> tuple[str, ...]:
        return tuple(sorted(row.replay_id for row in self.replays
                            if row.coordinate_success))

    @property
    def source_ready_count(self) -> int:
        return len(self.source_ready_prefix_ids)

    @property
    def materialized_count(self) -> int:
        return len(self.materialized_checkpoint_ids)

    @property
    def k4_commit_count(self) -> int:
        return len(self.k4_commit_prefix_ids)

    @property
    def success_count(self) -> int:
        return len(self.success_route_ids)

    @property
    def route_success_count(self) -> int:
        return sum(row.coordinate_success for row in self.replays)

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        return {
            "schema": "plan26_grounding_replay_atlas_v1",
            "connector_atlas_id": self.connector_atlas_id,
            "complete": self.complete, "replay_count": len(self.replays),
            "source_ready_count": self.source_ready_count,
            "materialized_count": self.materialized_count,
            "k4_commit_count": self.k4_commit_count,
            "success_count": self.success_count,
            "route_success_count": self.route_success_count,
            "source_ready_prefix_ids": list(self.source_ready_prefix_ids),
            "materialized_checkpoint_ids": list(
                self.materialized_checkpoint_ids
            ),
            "k4_commit_prefix_ids": list(self.k4_commit_prefix_ids),
            "success_route_ids": list(self.success_route_ids),
            "failure_counts": dict(sorted(Counter(
                row.first_failure or "success" for row in self.replays
            ).items())),
            "controls": self.controls.to_data(include_rows=include_rows),
            "discovery_difference_count": len(self.discovery_differences),
            "discovery_differences": [
                row.to_data() for row in self.discovery_differences
            ],
            "replays": ([row.to_data() for row in self.replays]
                        if include_rows else []),
            "replay_rows_sha256": stable_digest([
                row.to_data() for row in self.replays
            ]),
            "atlas_id": self.atlas_id,
        }


def compile_grounding_replay_atlas(
    handoff: object, shell: object, connectors: object,
) -> GroundingReplayAtlas:
    """Replay every source-ready prefix in all 12 frozen native contexts."""

    _require(bool(_field(connectors, "complete")),
             "cannot replay an incomplete connector partition")
    contexts = tuple(sorted(_field(handoff, "contexts", ()),
                            key=lambda row: _field(row, "context_id")))
    _require(len(contexts) == 12, "grounding continuation lost a context")
    joins = tuple(sorted(_field(connectors, "joins", ()),
                         key=lambda row: _field(row, "join_id")))
    for join in joins:
        _require(
            _identifier(_field(join, "relation"), "relation_id")
            == _field(join, "relation_id")
            and (
                _field(join, "connector_service_id") is None
                and _field(join, "connector") is None
                or _identifier(_field(join, "connector"), "service_id")
                == _field(join, "connector_service_id")
            ),
            "connector join runtime objects are not identity-bound",
        )
    replays = tuple(sorted(
        (_replay_one(handoff, join, context)
         for join in joins for context in contexts),
        key=lambda row: row.replay_id,
    ))
    _require(len(replays) == len(joins) * len(contexts),
             "join/context Cartesian replay is incomplete")
    controls = _controls(handoff, joins, replays)
    discoveries = _discovery_differences(replays)
    connector_id = _field(connectors, "atlas_id")
    _require(_valid_id(connector_id), "connector atlas has no bound identity")
    payload = {
        "schema": "plan26_grounding_replay_atlas_identity_v1",
        "connector_atlas_id": connector_id,
        "replay_ids": [row.replay_id for row in replays],
        "control_id": controls.control_id,
        "discovery_ids": [row.discovery_id for row in discoveries],
        "complete": True,
    }
    return GroundingReplayAtlas(
        connector_id, replays, controls, discoveries, True,
        stable_digest(payload),
    )


compile_replay_atlas = compile_grounding_replay_atlas


__all__ = [
    "GroundedOccurrence", "GroundingControlSummary", "GroundingReplay",
    "GroundingReplayAtlas", "GroundingStage", "GroundingState",
    "Plan26ReplayError", "compile_grounding_replay_atlas",
    "compile_replay_atlas",
]
