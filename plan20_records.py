#!/usr/bin/env python3
"""Small, strict interchange records for Plan 20.

Producer modules may keep richer live objects.  These rows are the compact
boundary shared with manifests and the independent checker: every field that
can change the mathematical or continuation meaning is digest-bound, while
discovery annotations are retained explicitly instead of being authority.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from u3_branch import stable_digest


MAX_CELLS = 729
MAX_WEIGHT = 32
MAX_STATES = 50_000
MAX_ATTEMPTS = 250_000


class Plan20RecordError(ValueError):
    """A Plan-20 interchange row is malformed or has a stale digest."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan20RecordError(message)


def _id(value: object) -> bool:
    return (type(value) is str and len(value) == 64
            and all(character in "0123456789abcdef" for character in value))


def _ids(values: tuple[str, ...], *, empty: bool = True) -> bool:
    return ((empty or bool(values)) and values == tuple(sorted(set(values)))
            and all(_id(value) for value in values))


def _labels(values: tuple[str, ...], *, empty: bool = True) -> bool:
    return ((empty or bool(values)) and values == tuple(sorted(set(values)))
            and all(type(value) is str and value for value in values))


def _id_sequence(values: tuple[str, ...], *, empty: bool = True) -> bool:
    return ((empty or bool(values)) and len(values) == len(set(values))
            and all(_id(value) for value in values))


def _cells(values: tuple[int, ...]) -> bool:
    return (values == tuple(sorted(set(values)))
            and all(type(value) is int and 0 <= value < MAX_CELLS
                    for value in values))


def _vector(values: tuple[int, ...], *, nonnegative: bool) -> bool:
    return (len(values) == MAX_CELLS
            and all(type(value) is int and (not nonnegative or value >= 0)
                    for value in values))


def _json_value(value: object) -> bool:
    if value is None or type(value) in {str, int, bool}:
        return True
    if type(value) is list:
        return all(_json_value(row) for row in value)  # type: ignore[arg-type]
    if type(value) is dict:
        return (all(type(key) is str for key in value)  # type: ignore[union-attr]
                and all(_json_value(row)
                        for row in value.values()))  # type: ignore[union-attr]
    return False


def _finish(row: object, payload: dict[str, object], digest_name: str) -> None:
    supplied = getattr(row, digest_name)
    if supplied == "":
        object.__setattr__(row, digest_name, stable_digest(payload))
        supplied = getattr(row, digest_name)
    _require(_id(supplied) and supplied == stable_digest(payload),
             f"{type(row).__name__} payload digest is stale")


def _data(payload: dict[str, object], name: str, value: str) -> dict[str, object]:
    return {**payload, name: value}


@dataclass(frozen=True, slots=True)
class AcceptedEdgeRow:
    """One genuine accepted edge; never a merged reachability label."""

    source_future_id: str
    result_future_id: str
    source_state_id: str
    result_state_id: str
    operation_id: str
    operation_kind: str
    consumed_term_ids: tuple[str, ...]
    produced_term_ids: tuple[str, ...]
    source_owner_sha256: str
    result_owner_sha256: str
    source_depth: int
    result_depth: int
    source_weight: int
    result_weight: int
    peak_weight: int
    boundary_sha256: str
    source_defect_sha256: str
    result_defect_sha256: str
    entrance_ids: tuple[str, ...]
    action_ids: tuple[str, ...]
    producer_proposal_ids: tuple[str, ...]
    new_state: bool
    edge_id: str = ""

    def __post_init__(self) -> None:
        _require(all(_id(row) for row in (
            self.source_future_id, self.result_future_id,
            self.source_state_id, self.result_state_id, self.operation_id,
            self.source_owner_sha256, self.result_owner_sha256,
            self.boundary_sha256, self.source_defect_sha256,
            self.result_defect_sha256,
        )), "accepted edge has a malformed exact binding")
        _require(self.operation_kind in {
            "exact_relation", "forward_macro", "junction_transport",
            "missing_source_composite",
        }, "accepted edge operation kind is invalid")
        _require(_ids(self.consumed_term_ids, empty=False)
                 and _ids(self.produced_term_ids, empty=False),
                 "accepted edge sides are empty or noncanonical")
        _require(type(self.source_depth) is int and self.source_depth >= 0
                 and type(self.result_depth) is int
                 and self.result_depth == self.source_depth + 1,
                 "accepted edge depths do not form one literal edge")
        _require(type(self.source_weight) is int and self.source_weight >= 1
                 and type(self.result_weight) is int and self.result_weight >= 1
                 and type(self.peak_weight) is int
                 and self.peak_weight >= max(self.source_weight,
                                             self.result_weight),
                 "accepted edge weights are invalid")
        _require(_ids(self.entrance_ids) and _ids(self.action_ids)
                 and _ids(self.producer_proposal_ids)
                 and type(self.new_state) is bool,
                 "accepted edge annotations are noncanonical")
        _finish(self, self._payload(), "edge_id")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_accepted_edge_v1",
            "source_future_id": self.source_future_id,
            "result_future_id": self.result_future_id,
            "source_state_id": self.source_state_id,
            "result_state_id": self.result_state_id,
            "operation_id": self.operation_id,
            "operation_kind": self.operation_kind,
            "consumed_term_ids": list(self.consumed_term_ids),
            "produced_term_ids": list(self.produced_term_ids),
            "source_owner_sha256": self.source_owner_sha256,
            "result_owner_sha256": self.result_owner_sha256,
            "source_depth": self.source_depth,
            "result_depth": self.result_depth,
            "source_weight": self.source_weight,
            "result_weight": self.result_weight,
            "peak_weight": self.peak_weight,
            "boundary_sha256": self.boundary_sha256,
            "source_defect_sha256": self.source_defect_sha256,
            "result_defect_sha256": self.result_defect_sha256,
            "entrance_ids": list(self.entrance_ids),
            "action_ids": list(self.action_ids),
            "producer_proposal_ids": list(self.producer_proposal_ids),
            "new_state": self.new_state,
        }

    def to_data(self) -> dict[str, object]:
        _finish(self, self._payload(), "edge_id")
        return _data(self._payload(), "edge_id", self.edge_id)


@dataclass(frozen=True, slots=True)
class TiedComponentRow:
    """One complete H_root-stable economy component of the 25-term tie."""

    endpoint_future_ids: tuple[str, ...]
    endpoint_state_ids: tuple[str, ...]
    hroot_action_ids: tuple[str, ...]
    stabilizer_action_ids: tuple[str, ...]
    economy_family_id: str
    economy_operation_ids: tuple[str, ...]
    economy_orientation: int
    dag_vertex_ids: tuple[str, ...]
    dag_edge_ids: tuple[str, ...]
    entrance_future_ids: tuple[str, ...]
    minimal_depth: int
    dag_type_sha256: str
    v_orbit_sha256: str
    component_id: str = ""

    def __post_init__(self) -> None:
        _require(_ids(self.endpoint_future_ids, empty=False)
                 and _id_sequence(self.endpoint_state_ids, empty=False)
                 and len(self.endpoint_future_ids) == len(self.endpoint_state_ids),
                 "tied component endpoints are incomplete or noncanonical")
        _require(_ids(self.hroot_action_ids, empty=False)
                 and _ids(self.stabilizer_action_ids)
                 and set(self.stabilizer_action_ids) <= set(self.hroot_action_ids),
                 "tied component action/stabilizer data is malformed")
        _require(_id(self.economy_family_id)
                 and _ids(self.economy_operation_ids, empty=False)
                 and self.economy_orientation in (-1, 1)
                 and _ids(self.dag_vertex_ids, empty=False)
                 and _ids(self.dag_edge_ids, empty=False)
                 and set(self.endpoint_future_ids) <= set(self.dag_vertex_ids)
                 and _ids(self.entrance_future_ids, empty=False)
                 and set(self.entrance_future_ids) <= set(self.dag_vertex_ids),
                 "tied component DAG/family binding is malformed")
        _require(type(self.minimal_depth) is int and self.minimal_depth >= 1
                 and _id(self.dag_type_sha256) and _id(self.v_orbit_sha256),
                 "tied component classification is malformed")
        _finish(self, self._payload(), "component_id")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_tied_component_v1",
            "endpoint_future_ids": list(self.endpoint_future_ids),
            "endpoint_state_ids": list(self.endpoint_state_ids),
            "hroot_action_ids": list(self.hroot_action_ids),
            "stabilizer_action_ids": list(self.stabilizer_action_ids),
            "economy_family_id": self.economy_family_id,
            "economy_operation_ids": list(self.economy_operation_ids),
            "economy_orientation": self.economy_orientation,
            "dag_vertex_ids": list(self.dag_vertex_ids),
            "dag_edge_ids": list(self.dag_edge_ids),
            "entrance_future_ids": list(self.entrance_future_ids),
            "minimal_depth": self.minimal_depth,
            "dag_type_sha256": self.dag_type_sha256,
            "v_orbit_sha256": self.v_orbit_sha256,
        }

    def to_data(self) -> dict[str, object]:
        _finish(self, self._payload(), "component_id")
        return _data(self._payload(), "component_id", self.component_id)


@dataclass(frozen=True, slots=True)
class ExactEffectRow:
    """A literal 729-cell before/delta/after effect, not a footprint hint."""

    source_future_id: str
    result_future_id: str
    operation_id: str
    source_incidence: tuple[int, ...]
    incidence_delta: tuple[int, ...]
    result_incidence: tuple[int, ...]
    old_v_cells: tuple[int, ...]
    new_v_cells: tuple[int, ...]
    old_u0_cells: tuple[int, ...]
    new_u0_cells: tuple[int, ...]
    old_u1_cells: tuple[int, ...]
    new_u1_cells: tuple[int, ...]
    repaired_cells: tuple[int, ...]
    damaged_cells: tuple[int, ...]
    source_flexible_sha256: str
    result_flexible_sha256: str
    source_nonlinear_sha256: str
    result_nonlinear_sha256: str
    source_weight: int
    result_weight: int
    peak_weight: int
    inverse_cancellation_count: int
    collision_columns: tuple[int, ...]
    repeated_term_disposition: str
    anchor_unchanged: bool
    boundary_unchanged: bool
    effect_id: str = ""

    def __post_init__(self) -> None:
        _require(all(_id(row) for row in (
            self.source_future_id, self.result_future_id, self.operation_id,
            self.source_flexible_sha256, self.result_flexible_sha256,
            self.source_nonlinear_sha256, self.result_nonlinear_sha256,
        )), "exact effect bindings are malformed")
        _require(_vector(self.source_incidence, nonnegative=True)
                 and _vector(self.incidence_delta, nonnegative=False)
                 and _vector(self.result_incidence, nonnegative=True)
                 and all(a + d == b for a, d, b in zip(
                     self.source_incidence, self.incidence_delta,
                     self.result_incidence,
                 )), "exact effect does not replay all 729 incidence cells")
        sets = (self.old_v_cells, self.new_v_cells, self.old_u0_cells,
                self.new_u0_cells, self.old_u1_cells, self.new_u1_cells,
                self.repaired_cells, self.damaged_cells)
        _require(all(_cells(row) for row in sets)
                 and self.repaired_cells == tuple(sorted(
                     set(self.old_v_cells) - set(self.new_v_cells)))
                 and self.damaged_cells == tuple(sorted(
                     set(self.new_v_cells) - set(self.old_v_cells))),
                 "exact effect hides a repaired or newly damaged cell")
        _require(type(self.source_weight) is int and self.source_weight >= 1
                 and type(self.result_weight) is int and self.result_weight >= 1
                 and type(self.peak_weight) is int
                 and self.peak_weight >= max(self.source_weight,
                                             self.result_weight)
                 and type(self.inverse_cancellation_count) is int
                 and self.inverse_cancellation_count >= 0,
                 "exact effect costs are malformed")
        _require(self.collision_columns == tuple(sorted(set(
                     self.collision_columns)))
                 and all(type(row) is int and 0 <= row < 91_125
                         for row in self.collision_columns)
                 and self.repeated_term_disposition in {
                     "none", "rejected_repeated_term", "inverse_cancelled",
                 }
                 and type(self.anchor_unchanged) is bool
                 and type(self.boundary_unchanged) is bool,
                 "exact effect collision or invariance ledger is malformed")
        _finish(self, self._payload(), "effect_id")

    @property
    def net_saving(self) -> int:
        return self.source_weight - self.result_weight

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_exact_effect_v1",
            "source_future_id": self.source_future_id,
            "result_future_id": self.result_future_id,
            "operation_id": self.operation_id,
            "source_incidence": list(self.source_incidence),
            "incidence_delta": list(self.incidence_delta),
            "result_incidence": list(self.result_incidence),
            "old_v_cells": list(self.old_v_cells),
            "new_v_cells": list(self.new_v_cells),
            "old_u0_cells": list(self.old_u0_cells),
            "new_u0_cells": list(self.new_u0_cells),
            "old_u1_cells": list(self.old_u1_cells),
            "new_u1_cells": list(self.new_u1_cells),
            "repaired_cells": list(self.repaired_cells),
            "damaged_cells": list(self.damaged_cells),
            "source_flexible_sha256": self.source_flexible_sha256,
            "result_flexible_sha256": self.result_flexible_sha256,
            "source_nonlinear_sha256": self.source_nonlinear_sha256,
            "result_nonlinear_sha256": self.result_nonlinear_sha256,
            "source_weight": self.source_weight,
            "result_weight": self.result_weight,
            "peak_weight": self.peak_weight,
            "net_saving": self.net_saving,
            "inverse_cancellation_count": self.inverse_cancellation_count,
            "collision_columns": list(self.collision_columns),
            "repeated_term_disposition": self.repeated_term_disposition,
            "anchor_unchanged": self.anchor_unchanged,
            "boundary_unchanged": self.boundary_unchanged,
        }

    def to_data(self) -> dict[str, object]:
        _finish(self, self._payload(), "effect_id")
        return _data(self._payload(), "effect_id", self.effect_id)


@dataclass(frozen=True, slots=True)
class CandidateFamilyRow:
    """One exact eligible H_root family and its frozen selection key."""

    tier: int
    operation_ids: tuple[str, ...]
    component_ids: tuple[str, ...]
    effect_ids: tuple[str, ...]
    new_generator_orbit_count: int
    missing_source_count: int
    post_v_count: int
    post_u0_count: int
    post_u1_count: int
    final_weight: int
    peak_weight: int
    damaged_cells: tuple[int, ...]
    repaired_cells: tuple[int, ...]
    orbit_size: int
    family_id: str = ""

    def __post_init__(self) -> None:
        _require(type(self.tier) is int and self.tier in (0, 1)
                 and _ids(self.operation_ids, empty=False)
                 and _ids(self.component_ids, empty=False)
                 and _ids(self.effect_ids, empty=False),
                 "candidate family identity is malformed")
        growth_ok = (
            (self.new_generator_orbit_count, self.missing_source_count)
            == (0, 0) if self.tier == 0 else
            self.new_generator_orbit_count == 1
            and type(self.missing_source_count) is int
            and self.missing_source_count >= 1
        )
        _require(growth_ok,
                 "candidate family violates its exact tier budget")
        _require(all(type(row) is int and row >= 0 for row in (
            self.post_v_count, self.post_u0_count, self.post_u1_count,
            self.final_weight, self.peak_weight, self.orbit_size,
        )) and self.peak_weight >= self.final_weight and self.orbit_size >= 1,
                 "candidate family costs are malformed")
        _require(_cells(self.damaged_cells) and _cells(self.repaired_cells)
                 and bool(self.repaired_cells),
                 "candidate family is not literally repair-eligible")
        _finish(self, self._payload(), "family_id")

    @property
    def selection_key(self) -> tuple[object, ...]:
        return (
            self.tier, self.new_generator_orbit_count,
            self.missing_source_count, self.post_v_count,
            self.post_u0_count, self.post_u1_count, self.final_weight,
            self.peak_weight, len(self.damaged_cells),
            -len(self.repaired_cells), self.orbit_size, self.family_id,
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_candidate_family_v1", "tier": self.tier,
            "operation_ids": list(self.operation_ids),
            "component_ids": list(self.component_ids),
            "effect_ids": list(self.effect_ids),
            "new_generator_orbit_count": self.new_generator_orbit_count,
            "missing_source_count": self.missing_source_count,
            "post_v_count": self.post_v_count,
            "post_u0_count": self.post_u0_count,
            "post_u1_count": self.post_u1_count,
            "final_weight": self.final_weight, "peak_weight": self.peak_weight,
            "damaged_cells": list(self.damaged_cells),
            "repaired_cells": list(self.repaired_cells),
            "orbit_size": self.orbit_size,
        }

    def to_data(self) -> dict[str, object]:
        _finish(self, self._payload(), "family_id")
        return {**self._payload(), "selection_key": list(self.selection_key),
                "family_id": self.family_id}


@dataclass(frozen=True, slots=True)
class CriticalPairRow:
    """Exact placement law between one economy edge and repair operation."""

    component_id: str
    family_id: str
    economy_edge_id: str
    repair_operation_id: str
    pair_class: str
    branch_operation_ids: tuple[tuple[str, ...], ...]
    branch_result_future_ids: tuple[str, ...]
    closing_operation_ids: tuple[str, ...]
    exact_replay: bool
    canonical_join_future_id: str | None
    pair_id: str = ""

    def __post_init__(self) -> None:
        _require(all(_id(row) for row in (
            self.component_id, self.family_id, self.economy_edge_id,
            self.repair_operation_id,
        )), "critical-pair binding is malformed")
        _require(self.pair_class in {
            "disjoint_commuting", "product_consuming", "precursor_producing",
            "overlapping_joinable", "overlapping_unjoined", "collision",
        }, "critical-pair class is invalid")
        _require(self.branch_operation_ids
                 and all(_id_sequence(row, empty=False)
                         for row in self.branch_operation_ids)
                 and len(self.branch_operation_ids)
                 == len(self.branch_result_future_ids)
                 and all(_id(row) for row in self.branch_result_future_ids)
                 and _ids(self.closing_operation_ids)
                 and type(self.exact_replay) is bool
                 and (self.canonical_join_future_id is None
                      or _id(self.canonical_join_future_id)),
                 "critical-pair branches are malformed")
        joined = self.pair_class in {"disjoint_commuting",
                                     "overlapping_joinable"}
        _require(not joined or (self.exact_replay
                 and self.canonical_join_future_id is not None
                 and set(self.branch_result_future_ids)
                 == {self.canonical_join_future_id}),
                 "critical-pair diamond lacks one exact canonical join")
        _require(self.pair_class != "overlapping_unjoined"
                 or self.canonical_join_future_id is None,
                 "an unjoined pair reports a fabricated join")
        _finish(self, self._payload(), "pair_id")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_critical_pair_v1",
            "component_id": self.component_id, "family_id": self.family_id,
            "economy_edge_id": self.economy_edge_id,
            "repair_operation_id": self.repair_operation_id,
            "pair_class": self.pair_class,
            "branch_operation_ids": [list(row)
                                     for row in self.branch_operation_ids],
            "branch_result_future_ids": list(self.branch_result_future_ids),
            "closing_operation_ids": list(self.closing_operation_ids),
            "exact_replay": self.exact_replay,
            "canonical_join_future_id": self.canonical_join_future_id,
        }

    def to_data(self) -> dict[str, object]:
        _finish(self, self._payload(), "pair_id")
        return _data(self._payload(), "pair_id", self.pair_id)


@dataclass(frozen=True, slots=True)
class RetainedMicroclosureRow:
    """One exact state with its future-relevant family/obligation color."""

    algebraic_future_id: str
    certificate_state_id: str
    component_id: str
    family_id: str
    family_use_count: int
    companion_obligation_ids: tuple[str, ...]
    causal_colors: tuple[str, ...]
    selected_operation_id: str | None
    closer_operation_ids: tuple[str, ...]
    term_owner_sha256: str
    boundary_sha256: str
    anchor_sha256: str
    defect_sha256: str
    weight: int
    peak_weight: int
    provenance_ids: tuple[str, ...]
    continuation_id: str = ""
    row_id: str = ""

    def __post_init__(self) -> None:
        _require(all(_id(row) for row in (
            self.algebraic_future_id, self.certificate_state_id,
            self.component_id, self.family_id, self.term_owner_sha256,
            self.boundary_sha256, self.anchor_sha256, self.defect_sha256,
        )), "microclosure row binding is malformed")
        _require(type(self.family_use_count) is int
                 and self.family_use_count in (0, 1)
                 and _ids(self.companion_obligation_ids)
                 and _labels(self.causal_colors)
                 and ((self.family_use_count == 0
                       and self.selected_operation_id is None)
                      or (self.family_use_count == 1
                          and _id(self.selected_operation_id)))
                 and _ids(self.closer_operation_ids)
                 and len(self.closer_operation_ids) <= 2,
                 "microclosure row exceeds family/closer continuation budget")
        _require(type(self.weight) is int and 0 < self.weight <= MAX_WEIGHT
                 and type(self.peak_weight) is int
                 and self.weight <= self.peak_weight <= MAX_WEIGHT
                 and _ids(self.provenance_ids),
                 "microclosure row weight or annotations are malformed")
        _finish(self, self._continuation_payload(), "continuation_id")
        _finish(self, self._payload(), "row_id")

    def _continuation_payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_microclosure_continuation_v1",
            "algebraic_future_id": self.algebraic_future_id,
            "component_id": self.component_id, "family_id": self.family_id,
            "family_use_count": self.family_use_count,
            "companion_obligation_ids": list(self.companion_obligation_ids),
            "selected_operation_id": self.selected_operation_id,
            "closer_operation_ids": list(self.closer_operation_ids),
            "term_owner_sha256": self.term_owner_sha256,
            "boundary_sha256": self.boundary_sha256,
            "anchor_sha256": self.anchor_sha256,
            "defect_sha256": self.defect_sha256,
            "weight": self.weight, "peak_weight": self.peak_weight,
        }

    def _payload(self) -> dict[str, object]:
        return {**self._continuation_payload(),
                "schema": "plan20_retained_microclosure_row_v1",
                "certificate_state_id": self.certificate_state_id,
                "causal_colors": list(self.causal_colors),
                "provenance_ids": list(self.provenance_ids),
                "continuation_id": self.continuation_id}

    def to_data(self) -> dict[str, object]:
        _finish(self, self._continuation_payload(), "continuation_id")
        _finish(self, self._payload(), "row_id")
        return _data(self._payload(), "row_id", self.row_id)


@dataclass(frozen=True, slots=True)
class InclusiveMicroclosureCursor:
    """Inclusive first-unvisited boundary for the localized microclosure."""

    component_digest: str
    family_digest: str
    source_frontier_sha256: str
    retained_state_sha256: str
    schedule_sha256: str
    processed_outcome_sha256: str
    next_index: int
    cumulative_attempt_count: int
    next_proposal: dict[str, object]
    next_family_use_count: int
    next_companion_obligation_ids: tuple[str, ...]
    next_causal_colors: tuple[str, ...]
    stop_reason: str
    maximum_attempts: int
    maximum_states: int
    maximum_weight: int
    maximum_closers: int
    maximum_family_uses: int
    checkpoint_state_count: int
    checkpoint_continuation_ids: tuple[str, ...]
    cap_triggering_proposal_uncommitted: bool
    convention: str = "inclusive_first_unvisited_zero_based"
    stage: str = "selected_family_microclosure"
    cursor_id: str = ""

    def __post_init__(self) -> None:
        if self.cursor_id == "":
            object.__setattr__(self, "cursor_id", stable_digest(self._payload()))
        self.validate()

    def validate(self) -> None:
        attempt_stop = (self.stop_reason == "attempt_cap"
                        and self.cumulative_attempt_count
                        == self.maximum_attempts
                        and self.checkpoint_state_count <= self.maximum_states)
        state_stop = (self.stop_reason == "retained_state_cap"
                      and self.checkpoint_state_count == self.maximum_states
                      and self.cumulative_attempt_count < self.maximum_attempts)
        _require(self.convention == "inclusive_first_unvisited_zero_based"
                 and self.stage == "selected_family_microclosure"
                 and all(_id(row) for row in (
                     self.component_digest, self.family_digest,
                     self.source_frontier_sha256, self.retained_state_sha256,
                     self.schedule_sha256, self.processed_outcome_sha256,
                 )), "microclosure cursor has malformed frozen bindings")
        _require(type(self.next_index) is int and self.next_index >= 0
                 and type(self.cumulative_attempt_count) is int
                 and self.cumulative_attempt_count >= self.next_index
                 and type(self.next_proposal) is dict
                 and _json_value(self.next_proposal)
                 and _id(self.next_proposal.get("proposal_id")),
                 "microclosure cursor next proposal is not exact JSON")
        _require(type(self.next_family_use_count) is int
                 and self.next_family_use_count in (0, 1)
                 and _ids(self.next_companion_obligation_ids)
                 and _labels(self.next_causal_colors)
                 and type(self.maximum_attempts) is int
                 and 0 <= self.maximum_attempts <= MAX_ATTEMPTS
                 and type(self.maximum_states) is int
                 and 0 <= self.maximum_states <= MAX_STATES
                 and type(self.maximum_weight) is int
                 and 0 < self.maximum_weight <= MAX_WEIGHT
                 and self.maximum_closers == 2
                 and self.maximum_family_uses == 1,
                 "microclosure cursor caps or continuation color changed")
        _require(type(self.checkpoint_state_count) is int
                 and self.checkpoint_state_count >= 1
                 and _ids(self.checkpoint_continuation_ids, empty=False)
                 and len(self.checkpoint_continuation_ids)
                 == min(16, self.checkpoint_state_count)
                 and (attempt_stop or state_stop)
                 and self.cap_triggering_proposal_uncommitted is True,
                 "microclosure cursor is not an inclusive cap boundary")
        _require(_id(self.cursor_id)
                 and self.cursor_id == stable_digest(self._payload()),
                 "InclusiveMicroclosureCursor payload digest is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_inclusive_microclosure_cursor_v1",
            "convention": self.convention, "stage": self.stage,
            "component_digest": self.component_digest,
            "family_digest": self.family_digest,
            "source_frontier_sha256": self.source_frontier_sha256,
            "retained_state_sha256": self.retained_state_sha256,
            "schedule_sha256": self.schedule_sha256,
            "processed_outcome_sha256": self.processed_outcome_sha256,
            "next_index": self.next_index,
            "cumulative_attempt_count": self.cumulative_attempt_count,
            "next_proposal": self.next_proposal,
            "next_family_use_count": self.next_family_use_count,
            "next_companion_obligation_ids": list(
                self.next_companion_obligation_ids),
            "next_causal_colors": list(self.next_causal_colors),
            "stop_reason": self.stop_reason,
            "maximum_attempts": self.maximum_attempts,
            "maximum_states": self.maximum_states,
            "maximum_weight": self.maximum_weight,
            "maximum_closers": self.maximum_closers,
            "maximum_family_uses": self.maximum_family_uses,
            "checkpoint_state_count": self.checkpoint_state_count,
            "checkpoint_continuation_ids": list(
                self.checkpoint_continuation_ids),
            "cap_triggering_proposal_uncommitted":
                self.cap_triggering_proposal_uncommitted,
        }

    def to_data(self) -> dict[str, object]:
        self.validate()
        return _data(self._payload(), "cursor_id", self.cursor_id)


__all__ = [
    "AcceptedEdgeRow", "CandidateFamilyRow", "CriticalPairRow",
    "ExactEffectRow", "InclusiveMicroclosureCursor", "MAX_ATTEMPTS",
    "MAX_CELLS", "MAX_STATES", "MAX_WEIGHT", "Plan20RecordError",
    "RetainedMicroclosureRow", "TiedComponentRow",
]
