#!/usr/bin/env python3
"""Typed direct outcomes, residual antichains, and Plan-24 frontier logic.

This module is deliberately downstream of the relative lift interpreter.  It
does not replay an operand or invent a failure state.  Instead, it turns the
exact first-failure seam retained by that interpreter into a
``ResidualDemand`` and performs the two distinct minimisations from Plan 24:

* operational minimisation uses literal witness-multiset inclusion inside one
  fixed typed context;
* scientific minimisation is allowed only across an explicit, checked
  interface map and also accounts for context charges, provider readiness,
  and peak frontier.

Every ordered route and every nested atomic variant remains a separate
``DirectRouteOutcome`` even when several outcomes share one service query.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness
from plan22_records import full_witness_class_id
from plan24_records import (
    CooutputFate,
    PairModeAttempt,
    RelativePostExpansionState,
    ResidualDemand,
    ScientificFrontierRow,
    literal_witness_counter,
    valid_id,
)
from u3_branch import stable_digest


EXPECTED_DIRECT_LOGICAL_TRIALS = 252

_ROUTE_STATUSES = frozenset({
    "conditional_suffix", "blocked", "context_obstruction",
})
_READINESS_RANK = {
    "source_ready": 0,
    "context_blocked": 1,
    "no_provider": 2,
}


class Plan24ResidualError(ValueError):
    """A route ledger, residual context, or frontier map is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan24ResidualError(message)


def _canonical_cells(values: Iterable[int], label: str) -> tuple[int, ...]:
    rows = tuple(values)
    _require(
        rows == tuple(sorted(set(rows)))
        and all(type(row) is int and 0 <= row < 729 for row in rows),
        f"{label} is not a canonical 729-cell set",
    )
    return rows


@dataclass(frozen=True, slots=True)
class DirectDefectAnnotation:
    """Recomputed endpoint profile; never an equality or pruning key."""

    outcome_id: str
    source_v_cells: tuple[int, ...]
    source_u0_cells: tuple[int, ...]
    source_u1_cells: tuple[int, ...]
    seam_v_cells: tuple[int, ...]
    seam_u0_cells: tuple[int, ...]
    seam_u1_cells: tuple[int, ...]
    repaired_old_v_cells: tuple[int, ...]
    damaged_v_cells: tuple[int, ...]
    source_profile_id: str
    seam_profile_id: str
    annotation_id: str

    def __post_init__(self) -> None:
        for values, label in (
            (self.source_v_cells, "source V"),
            (self.source_u0_cells, "source U0"),
            (self.source_u1_cells, "source U1"),
            (self.seam_v_cells, "seam V"),
            (self.seam_u0_cells, "seam U0"),
            (self.seam_u1_cells, "seam U1"),
            (self.repaired_old_v_cells, "repaired old V"),
            (self.damaged_v_cells, "damaged V"),
        ):
            _canonical_cells(values, label)
        _require(
            valid_id(self.outcome_id)
            and valid_id(self.source_profile_id)
            and valid_id(self.seam_profile_id)
            and self.repaired_old_v_cells == tuple(sorted(
                set(self.source_v_cells) - set(self.seam_v_cells)
            ))
            and self.damaged_v_cells == tuple(sorted(
                set(self.seam_v_cells) - set(self.source_v_cells)
            ))
            and valid_id(self.annotation_id)
            and self.annotation_id == stable_digest(self._payload()),
            "direct defect annotation is stale or misstates old-V change",
        )

    @classmethod
    def create(
        cls, *, outcome_id: str, source_profile: object,
        seam_profile: object,
    ) -> "DirectDefectAnnotation":
        source_v = tuple(getattr(source_profile, "v_cells"))
        seam_v = tuple(getattr(seam_profile, "v_cells"))
        values = {
            "outcome_id": outcome_id,
            "source_v_cells": source_v,
            "source_u0_cells": tuple(getattr(source_profile, "u0_cells")),
            "source_u1_cells": tuple(getattr(source_profile, "u1_cells")),
            "seam_v_cells": seam_v,
            "seam_u0_cells": tuple(getattr(seam_profile, "u0_cells")),
            "seam_u1_cells": tuple(getattr(seam_profile, "u1_cells")),
            "repaired_old_v_cells": tuple(sorted(set(source_v) - set(seam_v))),
            "damaged_v_cells": tuple(sorted(set(seam_v) - set(source_v))),
            "source_profile_id": str(getattr(source_profile, "input_binding")),
            "seam_profile_id": str(getattr(seam_profile, "input_binding")),
        }
        provisional = object.__new__(cls)
        for name, value in values.items():
            object.__setattr__(provisional, name, value)
        object.__setattr__(
            provisional, "annotation_id", stable_digest(provisional._payload()),
        )
        provisional.__post_init__()
        return provisional

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_direct_defect_annotation_v1",
            "outcome_id": self.outcome_id,
            "source_V": list(self.source_v_cells),
            "source_U0": list(self.source_u0_cells),
            "source_U1": list(self.source_u1_cells),
            "seam_V": list(self.seam_v_cells),
            "seam_U0": list(self.seam_u0_cells),
            "seam_U1": list(self.seam_u1_cells),
            "repaired_old_V": list(self.repaired_old_v_cells),
            "damaged_V": list(self.damaged_v_cells),
            "source_profile_id": self.source_profile_id,
            "seam_profile_id": self.seam_profile_id,
            "annotation_only": True,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "annotation_id": self.annotation_id}


def _canonical_witnesses(
    values: Iterable[TermWitness],
) -> tuple[TermWitness, ...]:
    rows = tuple(sorted(values, key=lambda row: (
        row.term_key, full_witness_class_id(row), row.term_sha256,
    )))
    _require(all(type(row) is TermWitness for row in rows),
             "a residual side lost its literal full witness")
    return rows


def _canonical_ids(
    values: Iterable[str], *, stable: bool = True,
) -> tuple[str, ...]:
    rows = tuple(sorted(values))
    _require(
        len(rows) == len(set(rows)) and all(
            valid_id(row) if stable else type(row) is str and bool(row)
            for row in rows
        ),
        "an ID ledger is duplicated, malformed, or noncanonical",
    )
    return rows


def _canonical_pairs(
    values: Iterable[tuple[str, str]], *, stable: bool,
) -> tuple[tuple[str, str], ...]:
    rows = tuple(sorted(values))
    left = tuple(row[0] for row in rows)
    right = tuple(row[1] for row in rows)
    valid = valid_id if stable else lambda row: type(row) is str and bool(row)
    _require(
        len(rows) == len(set(rows))
        and len(left) == len(set(left)) and len(right) == len(set(right))
        and all(type(row) is tuple and len(row) == 2
                and valid(row[0]) and valid(row[1]) for row in rows),
        "an interface correspondence is not a canonical bijection",
    )
    return rows


def _subtract_literal(
    required: Sequence[TermWitness], missing: Sequence[TermWitness],
) -> tuple[TermWitness, ...]:
    pending = list(required)
    for absent in missing:
        index = next((
            position for position, wanted in enumerate(pending)
            if wanted.term_sha256 == absent.term_sha256
        ), None)
        _require(index is not None,
                 "a missing literal witness is not on the required side")
        pending.pop(index)
    return _canonical_witnesses(pending)


def _counter_leq(
    left: Sequence[tuple[str, int]], right: Sequence[tuple[str, int]],
) -> bool:
    left_counter = Counter(dict(left))
    right_counter = Counter(dict(right))
    return all(count <= right_counter[key]
               for key, count in left_counter.items())


def _counter_strictly_less(
    left: Sequence[tuple[str, int]], right: Sequence[tuple[str, int]],
) -> bool:
    return _counter_leq(left, right) and tuple(left) != tuple(right)


def _logical_trial_id(attempt: PairModeAttempt) -> str:
    return stable_digest({
        "schema": "plan24_direct_logical_trial_v1",
        "pair_id": attempt.pair_id,
        "mode": attempt.mode,
        "arm_id": attempt.arm_id,
    })


def _cooutput_rows(
    outcome: "DirectRouteOutcome",
) -> tuple[tuple[str, tuple[str, ...], str], ...]:
    return tuple(sorted((
        row.occurrence_id, row.stage_roles, row.terminal_disposition,
    ) for row in outcome.cooutput_fates))


@dataclass(frozen=True, slots=True)
class DirectRouteOutcome:
    """One exact ordered route or one exact nested atomic-variant route."""

    attempt: PairModeAttempt
    seam_state: RelativePostExpansionState
    atomic_variant_id: str | None
    route_status: str
    failing_stage: str | None
    failure_reason: str | None
    required_terms: tuple[TermWitness, ...]
    present_terms: tuple[TermWitness, ...]
    missing_terms: tuple[TermWitness, ...]
    extra_terms: tuple[TermWitness, ...]
    remaining_suffix_roles: tuple[str, ...]
    repair_required_terms: tuple[TermWitness, ...]
    protected_occurrence_ids: tuple[str, ...]
    forbidden_columns: tuple[int, ...]
    context_obstruction_charges: tuple[str, ...]
    cooutput_fates: tuple[CooutputFate, ...]
    frontier_weight: int
    result_state_id: str | None
    replay_result_id: str
    exact_729_replay: bool
    outcome_id: str

    def __post_init__(self) -> None:
        required = _canonical_witnesses(self.required_terms)
        present = _canonical_witnesses(self.present_terms)
        missing = _canonical_witnesses(self.missing_terms)
        extra = _canonical_witnesses(self.extra_terms)
        repair = _canonical_witnesses(self.repair_required_terms)
        protected = _canonical_ids(self.protected_occurrence_ids)
        charges = _canonical_ids(
            self.context_obstruction_charges, stable=False,
        )
        fates = tuple(sorted(self.cooutput_fates, key=lambda row: row.fate_id))
        success = self.route_status == "conditional_suffix"
        required_counter = Counter(
            row.term_sha256 for row in self.required_terms
        )
        accounted_counter = Counter(
            row.term_sha256 for row in self.present_terms + self.missing_terms
        )
        _require(
            type(self.attempt) is PairModeAttempt
            and type(self.seam_state) is RelativePostExpansionState
            and self.seam_state.arm_id == self.attempt.arm_id
            and self.seam_state.formal_obligation.obligation_id
            == self.attempt.formal_obligation_id
            and self.route_status in _ROUTE_STATUSES
            and required == self.required_terms
            and present == self.present_terms
            and missing == self.missing_terms
            and extra == self.extra_terms
            and repair == self.repair_required_terms
            and all(count <= required_counter[key]
                    for key, count in accounted_counter.items())
            and self.protected_occurrence_ids == protected
            and self.forbidden_columns
            == tuple(sorted(set(self.forbidden_columns)))
            and all(type(row) is int and 0 <= row < 91_125
                    for row in self.forbidden_columns)
            and self.context_obstruction_charges == charges
            and self.cooutput_fates == fates
            and len({row.occurrence_id for row in fates}) == len(fates)
            and type(self.frontier_weight) is int
            and self.frontier_weight >= self.seam_state.weight
            and len(self.remaining_suffix_roles)
            == len(set(self.remaining_suffix_roles))
            and all(type(row) is str and bool(row)
                    for row in self.remaining_suffix_roles)
            and type(self.exact_729_replay) is bool
            and self.exact_729_replay
            and (
                self.attempt.mode == "atomic"
                and valid_id(self.atomic_variant_id)
                and self.atomic_variant_id in self.attempt.atomic_variant_ids
                or self.attempt.mode != "atomic"
                and self.atomic_variant_id is None
            )
            and (
                success and self.failing_stage is None
                and self.failure_reason is None and not missing
                and not charges and not self.remaining_suffix_roles
                and valid_id(self.result_state_id)
                or not success and type(self.failing_stage) is str
                and bool(self.failing_stage)
                and type(self.failure_reason) is str
                and bool(self.failure_reason)
                and self.result_state_id is None
                and (bool(missing) or bool(charges))
            )
            and valid_id(self.replay_result_id)
            and valid_id(self.outcome_id)
            and self.outcome_id == stable_digest(self._payload()),
            "direct route outcome merged a variant or lost its exact seam",
        )

    @classmethod
    def create(
        cls, *, attempt: PairModeAttempt,
        seam_state: RelativePostExpansionState,
        required_terms: Sequence[TermWitness] = (),
        present_terms: Sequence[TermWitness] | None = None,
        missing_terms: Sequence[TermWitness] | None = None,
        extra_terms: Sequence[TermWitness] = (),
        remaining_suffix_roles: Sequence[str] = (),
        repair_required_terms: Sequence[TermWitness] = (),
        protected_occurrence_ids: Sequence[str] = (),
        forbidden_columns: Sequence[int] = (),
        context_obstruction_charges: Sequence[str] = (),
        atomic_variant_id: str | None = None,
        route_status: str | None = None,
        failing_stage: str | None = None,
        failure_reason: str | None = None,
        cooutput_fates: Sequence[CooutputFate] | None = None,
        frontier_weight: int | None = None,
        result_state_id: str | None = None,
        replay_result_id: str | None = None,
        exact_729_replay: bool | None = None,
    ) -> "DirectRouteOutcome":
        status = attempt.status if route_status is None else route_status
        missing = _canonical_witnesses(
            attempt.missing_terms if missing_terms is None else missing_terms
        )
        required = _canonical_witnesses(required_terms)
        present = (
            _subtract_literal(required, missing)
            if present_terms is None
            else _canonical_witnesses(present_terms)
        )
        charges = tuple(sorted(set(context_obstruction_charges)))
        if status != "conditional_suffix" and not missing and not charges:
            _require(type(failure_reason) is str and bool(failure_reason),
                     "a zero-witness failure needs an explicit context charge")
            charges = (f"reason:{failure_reason}",)
        values = {
            "attempt": attempt,
            "seam_state": seam_state,
            "atomic_variant_id": atomic_variant_id,
            "route_status": status,
            "failing_stage": (
                attempt.failed_stage if failing_stage is None
                and status != "conditional_suffix" else failing_stage
            ),
            "failure_reason": failure_reason,
            "required_terms": required,
            "present_terms": present,
            "missing_terms": missing,
            "extra_terms": _canonical_witnesses(extra_terms),
            "remaining_suffix_roles": tuple(remaining_suffix_roles),
            "repair_required_terms": _canonical_witnesses(
                repair_required_terms
            ),
            "protected_occurrence_ids": tuple(sorted(
                set(protected_occurrence_ids)
            )),
            "forbidden_columns": tuple(sorted(set(forbidden_columns))),
            "context_obstruction_charges": tuple(sorted(set(charges))),
            "cooutput_fates": tuple(sorted(
                attempt.cooutput_fates if cooutput_fates is None
                else cooutput_fates,
                key=lambda row: row.fate_id,
            )),
            "frontier_weight": max(
                seam_state.peak_weight,
                attempt.pre_frontier_weight if frontier_weight is None
                else frontier_weight,
            ),
            "result_state_id": (
                attempt.after_state_id if result_state_id is None
                and status == "conditional_suffix" else result_state_id
            ),
            "replay_result_id": (
                attempt.attempt_id if replay_result_id is None
                else replay_result_id
            ),
            "exact_729_replay": (
                attempt.exact_729_replay if exact_729_replay is None
                else exact_729_replay
            ),
        }
        provisional = object.__new__(cls)
        for name, value in values.items():
            object.__setattr__(provisional, name, value)
        object.__setattr__(
            provisional, "outcome_id", stable_digest(provisional._payload()),
        )
        provisional.__post_init__()
        return provisional

    @property
    def logical_trial_id(self) -> str:
        return _logical_trial_id(self.attempt)

    @property
    def success(self) -> bool:
        return self.route_status == "conditional_suffix"

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_direct_route_outcome_v1",
            "attempt_id": self.attempt.attempt_id,
            "prefix_admissibility_id": (
                self.attempt.prefix_admissibility_id
            ),
            "seam_state_id": self.seam_state.state_id,
            "logical_trial_id": self.logical_trial_id,
            "atomic_variant_id": self.atomic_variant_id,
            "route_status": self.route_status,
            "failing_stage": self.failing_stage,
            "failure_reason": self.failure_reason,
            "required_terms": [row.to_data() for row in self.required_terms],
            "present_terms": [row.to_data() for row in self.present_terms],
            "missing_terms": [row.to_data() for row in self.missing_terms],
            "extra_terms": [row.to_data() for row in self.extra_terms],
            "remaining_suffix_roles": list(self.remaining_suffix_roles),
            "repair_required_terms": [
                row.to_data() for row in self.repair_required_terms
            ],
            "protected_occurrence_ids": list(self.protected_occurrence_ids),
            "forbidden_columns": list(self.forbidden_columns),
            "context_obstruction_charges": list(
                self.context_obstruction_charges
            ),
            "cooutput_fate_ids": [row.fate_id for row in self.cooutput_fates],
            "frontier_weight": self.frontier_weight,
            "result_state_id": self.result_state_id,
            "replay_result_id": self.replay_result_id,
            "exact_729_replay": self.exact_729_replay,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "success": self.success,
                "outcome_id": self.outcome_id}

    def to_residual(self) -> ResidualDemand:
        _require(not self.success, "a direct success is not a residual demand")
        owner_bindings = tuple(sorted(
            (row.occurrence_id, row.owners)
            for row in self.seam_state.live_occurrences
        ))
        live_columns = tuple(sorted({
            row.witness.column for row in self.seam_state.live_occurrences
        }))
        return ResidualDemand.create(
            attempt_id=self.attempt.attempt_id,
            pair_id=self.attempt.pair_id,
            mode=self.attempt.mode,
            arm_id=self.attempt.arm_id,
            failing_stage=str(self.failing_stage),
            present_terms=self.present_terms,
            required_terms=self.required_terms,
            missing_terms=self.missing_terms,
            extra_terms=self.extra_terms,
            owner_bindings=owner_bindings,
            remaining_resource_ids=self.seam_state.remaining_resource_ids,
            used_resource_ids=self.seam_state.used_resource_ids,
            live_columns=live_columns,
            forbidden_columns=self.forbidden_columns,
            protected_occurrence_ids=self.protected_occurrence_ids,
            boundary_entries=self.seam_state.boundary_entries,
            goal_pairs=self.seam_state.goal_pairs,
            frontier_weight=self.frontier_weight,
            live_weight=self.seam_state.weight,
            remaining_suffix_roles=self.remaining_suffix_roles,
            repair_required_terms=self.repair_required_terms,
            context_obstruction_charges=self.context_obstruction_charges,
        )


def _operational_context_id(
    outcome: DirectRouteOutcome, residual: ResidualDemand,
) -> str:
    """Bind every fixed context coordinate, but deliberately omit missing."""

    return stable_digest({
        "schema": "plan24_operational_residual_context_v1",
        "pair_id": residual.pair_id,
        "mode": residual.mode,
        "arm_id": residual.arm_id,
        "failing_stage": residual.failing_stage,
        "required_literal_counter": [
            list(row) for row in literal_witness_counter(residual.required_terms)
        ],
        "extra_literal_counter": [
            list(row) for row in literal_witness_counter(residual.extra_terms)
        ],
        "owner_bindings": [
            [row, list(owners)] for row, owners in residual.owner_bindings
        ],
        "remaining_resource_ids": list(residual.remaining_resource_ids),
        "used_resource_ids": list(residual.used_resource_ids),
        "forbidden_columns": list(residual.forbidden_columns),
        "protected_occurrence_ids": list(residual.protected_occurrence_ids),
        "boundary_entries": [list(row) for row in residual.boundary_entries],
        "goal_pairs": [list(row) for row in residual.goal_pairs],
        "remaining_suffix_roles": list(residual.remaining_suffix_roles),
        "repair_literal_counter": [
            list(row)
            for row in literal_witness_counter(residual.repair_required_terms)
        ],
        "context_obstruction_charges": list(
            residual.context_obstruction_charges
        ),
        "cooutput_fates": [
            [occurrence, list(roles), disposition]
            for occurrence, roles, disposition in _cooutput_rows(outcome)
        ],
    })


@dataclass(frozen=True, slots=True)
class OperationalAntichainCell:
    operational_context_id: str
    literal_missing_counter: tuple[tuple[str, int], ...]
    residual_ids: tuple[str, ...]
    outcome_ids: tuple[str, ...]
    dominated_residual_ids: tuple[str, ...]
    query_id: str

    def __post_init__(self) -> None:
        residuals = _canonical_ids(self.residual_ids)
        outcomes = _canonical_ids(self.outcome_ids)
        dominated = _canonical_ids(self.dominated_residual_ids)
        _require(
            valid_id(self.operational_context_id)
            and self.literal_missing_counter
            == tuple(sorted(self.literal_missing_counter))
            and len({row for row, _count in self.literal_missing_counter})
            == len(self.literal_missing_counter)
            and all(valid_id(row) and type(count) is int and count > 0
                    for row, count in self.literal_missing_counter)
            and self.residual_ids == residuals and bool(residuals)
            and self.outcome_ids == outcomes and bool(outcomes)
            and self.dominated_residual_ids == dominated
            and not (set(residuals) & set(dominated))
            and valid_id(self.query_id)
            and self.query_id == stable_digest(self._payload()),
            "operational antichain cell merged contexts or lost a route",
        )

    @classmethod
    def create(cls, **values: object) -> "OperationalAntichainCell":
        provisional = object.__new__(cls)
        for name, value in values.items():
            object.__setattr__(provisional, name, value)
        object.__setattr__(
            provisional, "query_id", stable_digest(provisional._payload()),
        )
        provisional.__post_init__()
        return provisional

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_operational_antichain_cell_v1",
            "operational_context_id": self.operational_context_id,
            "literal_missing_counter": [
                list(row) for row in self.literal_missing_counter
            ],
            "residual_ids": list(self.residual_ids),
            "outcome_ids": list(self.outcome_ids),
            "dominated_residual_ids": list(self.dominated_residual_ids),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "query_id": self.query_id}


@dataclass(frozen=True, slots=True)
class ResidualInterfaceDescriptor:
    residual_id: str
    remaining_suffix_roles: tuple[str, ...]
    repair_literal_counter: tuple[tuple[str, int], ...]
    owner_bindings: tuple[tuple[str, tuple[str, ...]], ...]
    remaining_resource_ids: tuple[str, ...]
    used_resource_ids: tuple[str, ...]
    protected_occurrence_ids: tuple[str, ...]
    live_columns: tuple[int, ...]
    forbidden_columns: tuple[int, ...]
    boundary_entries: tuple[tuple[int, int], ...]
    goal_pairs: tuple[tuple[int, int], ...]
    cooutput_fates: tuple[tuple[str, tuple[str, ...], str], ...]
    interface_id: str

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_residual_interface_descriptor_v1",
            "residual_id": self.residual_id,
            "remaining_suffix_roles": list(self.remaining_suffix_roles),
            "repair_literal_counter": [
                list(row) for row in self.repair_literal_counter
            ],
            "owner_bindings": [
                [row, list(owners)] for row, owners in self.owner_bindings
            ],
            "remaining_resource_ids": list(self.remaining_resource_ids),
            "used_resource_ids": list(self.used_resource_ids),
            "protected_occurrence_ids": list(self.protected_occurrence_ids),
            "live_columns": list(self.live_columns),
            "forbidden_columns": list(self.forbidden_columns),
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pairs": [list(row) for row in self.goal_pairs],
            "cooutput_fates": [
                [occurrence, list(roles), disposition]
                for occurrence, roles, disposition in self.cooutput_fates
            ],
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "interface_id": self.interface_id}


def _interface_descriptor(
    residual: ResidualDemand, outcome: DirectRouteOutcome,
) -> ResidualInterfaceDescriptor:
    values = {
        "residual_id": residual.residual_id,
        "remaining_suffix_roles": residual.remaining_suffix_roles,
        "repair_literal_counter": literal_witness_counter(
            residual.repair_required_terms
        ),
        "owner_bindings": residual.owner_bindings,
        "remaining_resource_ids": residual.remaining_resource_ids,
        "used_resource_ids": residual.used_resource_ids,
        "protected_occurrence_ids": residual.protected_occurrence_ids,
        "live_columns": residual.live_columns,
        "forbidden_columns": residual.forbidden_columns,
        "boundary_entries": residual.boundary_entries,
        "goal_pairs": residual.goal_pairs,
        "cooutput_fates": _cooutput_rows(outcome),
    }
    provisional = object.__new__(ResidualInterfaceDescriptor)
    for name, value in values.items():
        object.__setattr__(provisional, name, value)
    object.__setattr__(
        provisional, "interface_id", stable_digest(provisional._payload()),
    )
    return provisional


@dataclass(frozen=True, slots=True)
class ResidualInterfaceMap:
    """An explicit typed bijection between two remaining suffix interfaces."""

    source_residual_id: str
    destination_residual_id: str
    source_interface_id: str
    destination_interface_id: str
    occurrence_pairs: tuple[tuple[str, str], ...]
    owner_pairs: tuple[tuple[str, str], ...]
    resource_pairs: tuple[tuple[str, str], ...]
    cooutput_pairs: tuple[tuple[str, str], ...]
    map_id: str

    def __post_init__(self) -> None:
        _require(
            all(valid_id(row) for row in (
                self.source_residual_id, self.destination_residual_id,
                self.source_interface_id, self.destination_interface_id,
            ))
            and self.source_residual_id != self.destination_residual_id
            and self.occurrence_pairs
            == _canonical_pairs(self.occurrence_pairs, stable=True)
            and self.owner_pairs == _canonical_pairs(
                self.owner_pairs, stable=False,
            )
            and self.resource_pairs == _canonical_pairs(
                self.resource_pairs, stable=False,
            )
            and self.cooutput_pairs
            == _canonical_pairs(self.cooutput_pairs, stable=True)
            and valid_id(self.map_id)
            and self.map_id == stable_digest(self._payload()),
            "residual interface map is not an explicit typed bijection",
        )

    @classmethod
    def create(
        cls, *, source: ResidualInterfaceDescriptor,
        destination: ResidualInterfaceDescriptor,
        occurrence_pairs: Sequence[tuple[str, str]],
        owner_pairs: Sequence[tuple[str, str]],
        resource_pairs: Sequence[tuple[str, str]],
        cooutput_pairs: Sequence[tuple[str, str]],
    ) -> "ResidualInterfaceMap":
        values = {
            "source_residual_id": source.residual_id,
            "destination_residual_id": destination.residual_id,
            "source_interface_id": source.interface_id,
            "destination_interface_id": destination.interface_id,
            "occurrence_pairs": _canonical_pairs(
                occurrence_pairs, stable=True,
            ),
            "owner_pairs": _canonical_pairs(owner_pairs, stable=False),
            "resource_pairs": _canonical_pairs(resource_pairs, stable=False),
            "cooutput_pairs": _canonical_pairs(cooutput_pairs, stable=True),
        }
        provisional = object.__new__(cls)
        for name, value in values.items():
            object.__setattr__(provisional, name, value)
        object.__setattr__(
            provisional, "map_id", stable_digest(provisional._payload()),
        )
        provisional.__post_init__()
        _validate_interface_map(provisional, source, destination)
        return provisional

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_residual_interface_map_v1",
            "source_residual_id": self.source_residual_id,
            "destination_residual_id": self.destination_residual_id,
            "source_interface_id": self.source_interface_id,
            "destination_interface_id": self.destination_interface_id,
            "occurrence_pairs": [list(row) for row in self.occurrence_pairs],
            "owner_pairs": [list(row) for row in self.owner_pairs],
            "resource_pairs": [list(row) for row in self.resource_pairs],
            "cooutput_pairs": [list(row) for row in self.cooutput_pairs],
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "map_id": self.map_id}


def _translate(values: Iterable[str], pairs: Sequence[tuple[str, str]]) -> set[str]:
    mapping = dict(pairs)
    _require(set(values) <= set(mapping),
             "an interface map omits a typed source coordinate")
    return {mapping[row] for row in values}


def _validate_interface_map(
    row: ResidualInterfaceMap,
    source: ResidualInterfaceDescriptor,
    destination: ResidualInterfaceDescriptor,
) -> None:
    _require(
        row.source_residual_id == source.residual_id
        and row.destination_residual_id == destination.residual_id
        and row.source_interface_id == source.interface_id
        and row.destination_interface_id == destination.interface_id,
        "an interface map is stale for the residual atlas",
    )
    _require(
        source.remaining_suffix_roles == destination.remaining_suffix_roles
        and source.repair_literal_counter == destination.repair_literal_counter
        and source.live_columns == destination.live_columns
        and source.forbidden_columns == destination.forbidden_columns
        and source.boundary_entries == destination.boundary_entries
        and source.goal_pairs == destination.goal_pairs,
        "an interface map changes the exact suffix, repair, or coordinate seam",
    )

    source_owner_rows = dict(source.owner_bindings)
    destination_owner_rows = dict(destination.owner_bindings)
    source_cooutputs = {row[0]: row[1:] for row in source.cooutput_fates}
    destination_cooutputs = {
        row[0]: row[1:] for row in destination.cooutput_fates
    }
    source_occurrences = (
        set(source_owner_rows) | set(source.protected_occurrence_ids)
        | set(source_cooutputs)
    )
    destination_occurrences = (
        set(destination_owner_rows) | set(destination.protected_occurrence_ids)
        | set(destination_cooutputs)
    )
    occurrence_map = dict(row.occurrence_pairs)
    _require(
        set(occurrence_map) == source_occurrences
        and set(occurrence_map.values()) == destination_occurrences,
        "an interface map drops a live, protected, or cooutput occurrence",
    )

    source_owners = {
        owner for owners in source_owner_rows.values() for owner in owners
    }
    destination_owners = {
        owner for owners in destination_owner_rows.values() for owner in owners
    }
    owner_map = dict(row.owner_pairs)
    _require(
        set(owner_map) == source_owners
        and set(owner_map.values()) == destination_owners,
        "an interface map drops an owner colour",
    )
    for occurrence, owners in source_owner_rows.items():
        target = occurrence_map[occurrence]
        _require(
            target in destination_owner_rows
            and _translate(owners, row.owner_pairs)
            == set(destination_owner_rows[target]),
            "an interface map does not preserve occurrence owner flow",
        )

    source_resources = set(
        source.remaining_resource_ids + source.used_resource_ids
    )
    destination_resources = set(
        destination.remaining_resource_ids + destination.used_resource_ids
    )
    resource_map = dict(row.resource_pairs)
    _require(
        set(resource_map) == source_resources
        and set(resource_map.values()) == destination_resources
        and _translate(source.remaining_resource_ids, row.resource_pairs)
        == set(destination.remaining_resource_ids)
        and _translate(source.used_resource_ids, row.resource_pairs)
        == set(destination.used_resource_ids),
        "an interface map changes resource availability or one-use status",
    )
    _require(
        _translate(source.protected_occurrence_ids, row.occurrence_pairs)
        == set(destination.protected_occurrence_ids),
        "an interface map does not preserve the protected source set",
    )
    cooutput_map = dict(row.cooutput_pairs)
    _require(
        set(cooutput_map) == set(source_cooutputs)
        and set(cooutput_map.values()) == set(destination_cooutputs)
        and all(
            source_cooutputs[left] == destination_cooutputs[right]
            and occurrence_map[left] == right
            for left, right in row.cooutput_pairs
        ),
        "an interface map changes an arm cooutput fate",
    )


@dataclass(frozen=True, slots=True)
class DirectResidualAtlas:
    outcomes: tuple[DirectRouteOutcome, ...]
    logical_trial_ids: tuple[str, ...]
    success_outcome_ids: tuple[str, ...]
    residuals: tuple[ResidualDemand, ...]
    operational_antichain: tuple[OperationalAntichainCell, ...]
    interfaces: tuple[ResidualInterfaceDescriptor, ...]
    defect_annotations: tuple[DirectDefectAnnotation, ...]
    atlas_id: str

    def __post_init__(self) -> None:
        outcomes = tuple(sorted(self.outcomes, key=lambda row: row.outcome_id))
        residuals = tuple(sorted(
            self.residuals, key=lambda row: row.residual_id,
        ))
        antichain = tuple(sorted(
            self.operational_antichain, key=lambda row: row.query_id,
        ))
        interfaces = tuple(sorted(
            self.interfaces, key=lambda row: row.residual_id,
        ))
        failure_rows = tuple(row for row in outcomes if not row.success)
        expected_residuals: dict[str, ResidualDemand] = {}
        outcome_by_residual: dict[str, list[DirectRouteOutcome]] = defaultdict(list)
        context_by_residual: dict[str, str] = {}
        for outcome in failure_rows:
            residual = outcome.to_residual()
            previous = expected_residuals.setdefault(
                residual.residual_id, residual,
            )
            _require(previous == residual,
                     "one residual ID names two exact demands")
            outcome_by_residual[residual.residual_id].append(outcome)
            context_id = _operational_context_id(outcome, residual)
            previous_context = context_by_residual.setdefault(
                residual.residual_id, context_id,
            )
            _require(previous_context == context_id,
                     "equal residuals disagree on exact context")

        grouped: dict[str, dict[
            tuple[tuple[str, int], ...], list[ResidualDemand]
        ]] = defaultdict(lambda: defaultdict(list))
        for residual in expected_residuals.values():
            grouped[context_by_residual[residual.residual_id]][
                residual.literal_missing_counter
            ].append(residual)
        expected_cells: dict[
            tuple[str, tuple[tuple[str, int], ...]],
            tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]],
        ] = {}
        for context_id, by_counter in grouped.items():
            counters = tuple(sorted(by_counter))
            minimal = tuple(counter for counter in counters if not any(
                _counter_strictly_less(other, counter)
                for other in counters
            ))
            for counter in minimal:
                residual_ids = tuple(sorted(
                    row.residual_id for row in by_counter[counter]
                ))
                expected_cells[(context_id, counter)] = (
                    residual_ids,
                    tuple(sorted(
                        outcome.outcome_id
                        for residual_id in residual_ids
                        for outcome in outcome_by_residual[residual_id]
                    )),
                    tuple(sorted(
                        row.residual_id
                        for other in counters
                        if _counter_strictly_less(counter, other)
                        for row in by_counter[other]
                    )),
                )
        actual_cells = {
            (row.operational_context_id, row.literal_missing_counter): (
                row.residual_ids, row.outcome_ids,
                row.dominated_residual_ids,
            )
            for row in antichain
        }

        interface_by_residual = {
            row.residual_id: row for row in interfaces
        }
        expected_interfaces = {}
        for residual_id, residual in expected_residuals.items():
            rows = tuple(
                _interface_descriptor(residual, outcome)
                for outcome in outcome_by_residual[residual_id]
            )
            _require(all(row == rows[0] for row in rows),
                     "equal residuals disagree on exact interfaces")
            expected_interfaces[residual_id] = rows[0]

        _require(
            self.outcomes == outcomes
            and len({row.outcome_id for row in outcomes}) == len(outcomes)
            and all(type(row) is DirectRouteOutcome for row in outcomes)
            and self.logical_trial_ids == tuple(sorted({
                row.logical_trial_id for row in outcomes
            }))
            and self.success_outcome_ids == tuple(sorted(
                row.outcome_id for row in outcomes if row.success
            ))
            and self.residuals == residuals
            and len({row.residual_id for row in residuals}) == len(residuals)
            and {row.residual_id: row for row in residuals}
            == expected_residuals
            and self.operational_antichain == antichain
            and len({row.query_id for row in antichain}) == len(antichain)
            and actual_cells == expected_cells
            and self.interfaces == interfaces
            and len(interface_by_residual) == len(interfaces)
            and interface_by_residual == expected_interfaces
            and self.defect_annotations == tuple(sorted(
                self.defect_annotations, key=lambda row: row.outcome_id,
            ))
            and len({row.outcome_id for row in self.defect_annotations})
            == len(self.defect_annotations)
            and (
                not self.defect_annotations
                or {row.outcome_id for row in self.defect_annotations}
                == {row.outcome_id for row in self.outcomes}
            )
            and valid_id(self.atlas_id)
            and self.atlas_id == stable_digest(self._payload()),
            "direct residual atlas drops or mutates a typed route ledger",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_direct_residual_atlas_v1",
            "outcome_ids": [row.outcome_id for row in self.outcomes],
            "logical_trial_ids": list(self.logical_trial_ids),
            "success_outcome_ids": list(self.success_outcome_ids),
            "residual_ids": [row.residual_id for row in self.residuals],
            "operational_query_ids": [
                row.query_id for row in self.operational_antichain
            ],
            "interface_ids": [row.interface_id for row in self.interfaces],
            "defect_annotation_ids": [
                row.annotation_id for row in self.defect_annotations
            ],
        }

    @property
    def complete_plan24_domain(self) -> bool:
        return len(self.logical_trial_ids) == EXPECTED_DIRECT_LOGICAL_TRIALS

    @property
    def operational_residual_ids(self) -> tuple[str, ...]:
        return tuple(sorted({
            residual_id for row in self.operational_antichain
            for residual_id in row.residual_ids
        }))

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            **self._payload(),
            "complete_plan24_domain": self.complete_plan24_domain,
            "atlas_id": self.atlas_id,
        }
        if include_rows:
            data.update({
                "outcomes": [row.to_data() for row in self.outcomes],
                "residuals": [row.to_data() for row in self.residuals],
                "operational_antichain": [
                    row.to_data() for row in self.operational_antichain
                ],
                "interfaces": [row.to_data() for row in self.interfaces],
                "defect_annotations": [
                    row.to_data() for row in self.defect_annotations
                ],
            })
        return data


def compile_direct_residual_atlas(
    outcomes: Sequence[DirectRouteOutcome], *,
    expected_logical_trials: int | None = None,
    defect_annotations: Sequence[DirectDefectAnnotation] = (),
) -> DirectResidualAtlas:
    """Compile direct failures without dropping routes or atomic variants."""

    rows = tuple(sorted(outcomes, key=lambda row: row.outcome_id))
    _require(rows and all(type(row) is DirectRouteOutcome for row in rows),
             "the direct route ledger is empty or untyped")
    _require(len({row.outcome_id for row in rows}) == len(rows),
             "the direct route ledger duplicates an outcome")
    by_trial: dict[str, list[DirectRouteOutcome]] = defaultdict(list)
    for row in rows:
        by_trial[row.logical_trial_id].append(row)
    for trial_rows in by_trial.values():
        modes = {row.attempt.mode for row in trial_rows}
        _require(len(modes) == 1,
                 "one logical direct trial merged multiple modes")
        if next(iter(modes)) != "atomic":
            _require(len(trial_rows) == 1,
                     "an ordered logical trial has duplicate outcomes")
        else:
            variant_ids = tuple(row.atomic_variant_id for row in trial_rows)
            _require(len(variant_ids) == len(set(variant_ids)),
                     "an atomic logical trial repeats or drops variant identity")
    logical_ids = tuple(sorted(by_trial))
    if expected_logical_trials is not None:
        _require(
            type(expected_logical_trials) is int
            and expected_logical_trials >= 0
            and len(logical_ids) == expected_logical_trials,
            "the direct logical-trial population is incomplete",
        )

    success_ids = tuple(sorted(
        row.outcome_id for row in rows if row.success
    ))
    failure_rows = tuple(row for row in rows if not row.success)
    residual_by_id: dict[str, ResidualDemand] = {}
    outcome_residual: dict[str, str] = {}
    outcome_by_residual: dict[str, list[DirectRouteOutcome]] = defaultdict(list)
    context_by_residual: dict[str, str] = {}
    for outcome in failure_rows:
        residual = outcome.to_residual()
        previous = residual_by_id.setdefault(residual.residual_id, residual)
        _require(previous == residual,
                 "one residual ID names two different exact demands")
        outcome_residual[outcome.outcome_id] = residual.residual_id
        outcome_by_residual[residual.residual_id].append(outcome)
        context_id = _operational_context_id(outcome, residual)
        previous_context = context_by_residual.setdefault(
            residual.residual_id, context_id,
        )
        _require(previous_context == context_id,
                 "equal residuals disagree on cooutput context")
    residuals = tuple(sorted(
        residual_by_id.values(), key=lambda row: row.residual_id,
    ))

    grouped: dict[str, dict[
        tuple[tuple[str, int], ...], list[ResidualDemand]
    ]] = defaultdict(lambda: defaultdict(list))
    for residual in residuals:
        grouped[context_by_residual[residual.residual_id]][
            residual.literal_missing_counter
        ].append(residual)

    antichain = []
    for context_id, by_counter in sorted(grouped.items()):
        counters = tuple(sorted(by_counter))
        minimal = tuple(counter for counter in counters if not any(
            _counter_strictly_less(other, counter)
            for other in counters
        ))
        for counter in minimal:
            residual_ids = tuple(sorted(
                row.residual_id for row in by_counter[counter]
            ))
            outcome_ids = tuple(sorted(
                outcome.outcome_id
                for residual_id in residual_ids
                for outcome in outcome_by_residual[residual_id]
            ))
            dominated_ids = tuple(sorted(
                row.residual_id
                for other in counters
                if _counter_strictly_less(counter, other)
                for row in by_counter[other]
            ))
            antichain.append(OperationalAntichainCell.create(
                operational_context_id=context_id,
                literal_missing_counter=counter,
                residual_ids=residual_ids,
                outcome_ids=outcome_ids,
                dominated_residual_ids=dominated_ids,
            ))
    antichain_rows = tuple(sorted(antichain, key=lambda row: row.query_id))

    interfaces = []
    for residual in residuals:
        outcome_rows = outcome_by_residual[residual.residual_id]
        descriptors = tuple(
            _interface_descriptor(residual, outcome) for outcome in outcome_rows
        )
        first = descriptors[0]
        _require(all(row == first for row in descriptors),
                 "shared residual outcomes disagree on their exact interface")
        interfaces.append(first)
    interface_rows = tuple(sorted(interfaces, key=lambda row: row.residual_id))
    annotation_rows = tuple(sorted(
        defect_annotations, key=lambda row: row.outcome_id,
    ))
    _require(
        all(type(row) is DirectDefectAnnotation for row in annotation_rows)
        and len({row.outcome_id for row in annotation_rows})
        == len(annotation_rows)
        and (
            not annotation_rows
            or {row.outcome_id for row in annotation_rows}
            == {row.outcome_id for row in rows}
        ),
        "direct defect annotations do not cover the outcome ledger",
    )

    payload = {
        "schema": "plan24_direct_residual_atlas_v1",
        "outcome_ids": [row.outcome_id for row in rows],
        "logical_trial_ids": list(logical_ids),
        "success_outcome_ids": list(success_ids),
        "residual_ids": [row.residual_id for row in residuals],
        "operational_query_ids": [row.query_id for row in antichain_rows],
        "interface_ids": [row.interface_id for row in interface_rows],
        "defect_annotation_ids": [
            row.annotation_id for row in annotation_rows
        ],
    }
    return DirectResidualAtlas(
        rows, logical_ids, success_ids, residuals, antichain_rows,
        interface_rows, annotation_rows, stable_digest(payload),
    )


def _present_at_seam(
    required: Sequence[TermWitness], state: RelativePostExpansionState,
) -> tuple[TermWitness, ...]:
    """Project the available literal/gauge prerequisites without applying."""

    pending = list(state.live_occurrences)
    present = []
    for wanted in _canonical_witnesses(required):
        index = next((
            position for position, actual in enumerate(pending)
            if actual.witness == wanted
        ), None)
        if index is None:
            wanted_class = full_witness_class_id(wanted)
            index = next((
                position for position, actual in enumerate(pending)
                if full_witness_class_id(actual.witness) == wanted_class
            ), None)
        if index is not None:
            pending.pop(index)
            present.append(wanted)
    return _canonical_witnesses(present)


def _pair_extras_at_seam(
    state: RelativePostExpansionState,
    present_terms: Sequence[TermWitness],
) -> tuple[TermWitness, ...]:
    """Retain pair-produced live byproducts not serving the blocked side."""

    pending = [
        row.witness for row in state.live_occurrences
        if row.origin in {"R1_consumer", "X_chart", "atomic_R1_X"}
    ]
    for wanted in _canonical_witnesses(present_terms):
        index = next((
            position for position, actual in enumerate(pending)
            if actual == wanted
        ), None)
        if index is None:
            wanted_class = full_witness_class_id(wanted)
            index = next((
                position for position, actual in enumerate(pending)
                if full_witness_class_id(actual) == wanted_class
            ), None)
        if index is not None:
            pending.pop(index)
    return _canonical_witnesses(pending)


def _protected_source_occurrences(
    prefix: RelativePostExpansionState,
) -> tuple[str, ...]:
    from u3_anchor import fixed_anchor
    from u3_plan21_grammar import compile_named_bindings

    protected_columns = set(fixed_anchor().indices)
    protected_columns.add(compile_named_bindings().m.column)
    return tuple(sorted(
        row.occurrence_id for row in prefix.live_occurrences
        if row.witness.column in protected_columns
    ))


def _context_charges(
    reason: str | None, collision_columns: Sequence[int],
    state: RelativePostExpansionState, *, missing: Sequence[TermWitness],
) -> tuple[str, ...]:
    if missing:
        return ()
    _require(type(reason) is str and bool(reason),
             "a zero-witness failure has no context mechanism")
    charges = {f"reason:{reason}"}
    charges.update(f"collision_column:{row}" for row in collision_columns)
    if reason == "open_chart_resources":
        charges.update(
            f"open_resource:{row}" for row in state.remaining_resource_ids
        )
    return tuple(sorted(charges))


def collect_direct_route_outcomes(
    composition: object | None = None,
) -> tuple[DirectRouteOutcome, ...]:
    """Run the complete direct layer through the public detailed lift APIs."""

    from plan24_fixture_data import REPAIR_COLLISION_COLUMN
    from u3_plan22_context import literal_context_operation
    from u3_plan24_composition import compile_composition_atlas
    from u3_plan24_lift import (
        prefix_context_block_attempt, replay_atomic_arm,
        replay_ordered_arm_detail,
    )

    atlas = (
        compile_composition_atlas() if composition is None else composition
    )
    interface = getattr(atlas, "source_interface", None)
    _require(interface is not None,
             "the composition atlas lost its suffix-interface source")
    foundation = interface.foundation
    repair = literal_context_operation(
        foundation.operation_by_id[foundation.repair_operation_id]
    )
    consumers = {row.row_id: row for row in interface.consumer_operands}
    charts = {row.row_id: row for row in interface.chart_operands}
    pairs = {row.pair_id: row for row in interface.pair_cells}
    traces = {
        (row.pair_id, row.order): row for row in atlas.ordered_traces
    }
    slots = {row.pair_id: row for row in atlas.pair_slots}
    admissibilities = {
        row.arm_id: row for row in interface.prefix_admissibilities
    }
    _require(
        set(admissibilities) == {row.arm_id for row in interface.prefixes},
        "direct collection lost a prefix-admissibility judgment",
    )
    _require(
        set(pairs) == set(slots)
        and set(traces) == {
            (pair_id, order) for pair_id in pairs
            for order in ("R_then_X", "X_then_R")
        },
        "the composition atlas is incomplete at direct collection",
    )

    outcomes = []
    for pair_id, pair in sorted(pairs.items()):
        consumer = consumers[pair.consumer_row_id]
        chart = charts[pair.chart_row_id]
        for order in ("R_then_X", "X_then_R"):
            trace = traces[(pair_id, order)]
            sequence = (
                ("R1_consumer", "X_chart") if order == "R_then_X"
                else ("X_chart", "R1_consumer")
            )
            for prefix in sorted(interface.prefixes, key=lambda row: row.arm_id):
                admissibility = admissibilities[prefix.arm_id]
                if admissibility.status == "context_blocked":
                    attempt = prefix_context_block_attempt(
                        prefix, admissibility, chart,
                        pair_id=pair_id, mode=order,
                        common_trace_id=trace.trace_id,
                        foundation=foundation,
                    )
                    outcomes.append(DirectRouteOutcome.create(
                        attempt=attempt, seam_state=prefix,
                        required_terms=(), present_terms=(), missing_terms=(),
                        extra_terms=(),
                        remaining_suffix_roles=(
                            "prefix_context_admissibility", *sequence,
                            "conditional_repair_preflight",
                        ),
                        repair_required_terms=repair.required_terms,
                        protected_occurrence_ids=(
                            _protected_source_occurrences(prefix)
                        ),
                        forbidden_columns=(REPAIR_COLLISION_COLUMN,),
                        context_obstruction_charges=(
                            f"reason:{admissibility.reason}",
                        ),
                        route_status="context_obstruction",
                        failing_stage="prefix_context_admissibility",
                        failure_reason=admissibility.reason,
                        replay_result_id=attempt.attempt_id,
                    ))
                    continue
                detail = replay_ordered_arm_detail(
                    prefix, consumer, chart, order=order, pair_id=pair_id,
                    common_trace_id=trace.trace_id, foundation=foundation,
                    prefix_admissibility=admissibility,
                )
                attempt = detail.attempt
                if attempt.status == "conditional_suffix":
                    required: tuple[TermWitness, ...] = ()
                    present: tuple[TermWitness, ...] = ()
                    remaining: tuple[str, ...] = ()
                    reason = None
                    stage = None
                    result_state_id = attempt.after_state_id
                elif attempt.failed_stage == "conditional_repair_preflight":
                    _require(detail.repair is not None,
                             "repair failure lost its exact preflight result")
                    required = repair.required_terms
                    present = _present_at_seam(required, detail.seam_state)
                    remaining = ("conditional_repair_preflight",)
                    reason = detail.repair.reason
                    stage = "conditional_repair_preflight"
                    result_state_id = None
                elif attempt.failed_stage == "pair_interface_clearance":
                    _require(
                        all(row.step.status == "applied"
                            for row in detail.transitions),
                        "pair-interface obstruction hides a blocked step",
                    )
                    required = ()
                    present = ()
                    remaining = (
                        "pair_interface_clearance",
                        "conditional_repair_preflight",
                    )
                    reason = "unconsumed_pair_prerequisite"
                    stage = "pair_interface_clearance"
                    result_state_id = None
                else:
                    blocked = tuple(
                        row for row in detail.transitions
                        if row.step.status == "blocked"
                    )
                    _require(len(blocked) == 1,
                             "ordered failure lost its unique first seam")
                    transition = blocked[0]
                    required = transition.step.required_terms
                    present = _present_at_seam(required, detail.seam_state)
                    failed_index = sequence.index(transition.step.step_role)
                    remaining = tuple(sequence[failed_index:]) + (
                        "conditional_repair_preflight",
                    )
                    reason = transition.reason
                    stage = transition.step.step_role
                    result_state_id = None
                missing = attempt.missing_terms
                collision_columns = attempt.collision_columns
                outcomes.append(DirectRouteOutcome.create(
                    attempt=attempt, seam_state=detail.seam_state,
                    required_terms=required, present_terms=present,
                    missing_terms=missing,
                    extra_terms=_pair_extras_at_seam(
                        detail.seam_state, present,
                    ),
                    remaining_suffix_roles=remaining,
                    repair_required_terms=(
                        () if attempt.status == "conditional_suffix"
                        else repair.required_terms
                    ),
                    protected_occurrence_ids=(
                        _protected_source_occurrences(prefix)
                    ),
                    forbidden_columns=tuple(sorted({
                        REPAIR_COLLISION_COLUMN, *collision_columns,
                    })),
                    context_obstruction_charges=_context_charges(
                        reason, collision_columns, detail.seam_state,
                        missing=missing,
                    ) if attempt.status != "conditional_suffix" else (),
                    route_status=attempt.status, failing_stage=stage,
                    failure_reason=reason,
                    result_state_id=result_state_id,
                    replay_result_id=attempt.attempt_id,
                    cooutput_fates=attempt.cooutput_fates,
                ))

        slot = slots[pair_id]
        chart = charts[pair.chart_row_id]
        variants = {row.variant_id: row for row in slot.variants}
        for prefix in sorted(interface.prefixes, key=lambda row: row.arm_id):
            admissibility = admissibilities[prefix.arm_id]
            if admissibility.status == "context_blocked":
                attempt = prefix_context_block_attempt(
                    prefix, admissibility, chart,
                    pair_id=pair_id, mode="atomic", atomic_slot=slot,
                    foundation=foundation,
                )
                for variant in slot.variants:
                    outcomes.append(DirectRouteOutcome.create(
                        attempt=attempt, seam_state=prefix,
                        atomic_variant_id=variant.variant_id,
                        required_terms=(), present_terms=(), missing_terms=(),
                        extra_terms=(),
                        remaining_suffix_roles=(
                            "prefix_context_admissibility", "atomic_R1_X",
                            "conditional_repair_preflight",
                        ),
                        repair_required_terms=repair.required_terms,
                        protected_occurrence_ids=(
                            _protected_source_occurrences(prefix)
                        ),
                        forbidden_columns=(REPAIR_COLLISION_COLUMN,),
                        context_obstruction_charges=(
                            f"reason:{admissibility.reason}",
                        ),
                        route_status="context_obstruction",
                        failing_stage="prefix_context_admissibility",
                        failure_reason=admissibility.reason,
                        replay_result_id=attempt.attempt_id,
                        exact_729_replay=variant.exact_729_replay,
                    ))
                continue
            replay = replay_atomic_arm(
                prefix, slot, chart, pair_id=pair_id,
                prefix_admissibility=admissibility,
                foundation=foundation,
            )
            for result in replay.variants:
                variant = variants[result.variant_id]
                success = result.status == "conditional_suffix"
                if success:
                    required = ()
                    remaining = ()
                    stage = None
                    reason = None
                    result_state_id = (
                        None if result.after is None else result.after.state_id
                    )
                elif result.repair is not None:
                    required = repair.required_terms
                    remaining = ("conditional_repair_preflight",)
                    stage = "conditional_repair_preflight"
                    reason = result.reason
                    result_state_id = None
                elif result.reason == "unconsumed_pair_prerequisite":
                    required = ()
                    remaining = (
                        "pair_interface_clearance",
                        "conditional_repair_preflight",
                    )
                    stage = "pair_interface_clearance"
                    reason = result.reason
                    result_state_id = None
                else:
                    required = variant.external_required_terms
                    remaining = (
                        "atomic_R1_X", "conditional_repair_preflight",
                    )
                    stage = "atomic_R1_X"
                    reason = result.reason
                    result_state_id = None
                present = _present_at_seam(required, result.seam_state)
                outcomes.append(DirectRouteOutcome.create(
                    attempt=replay.attempt, seam_state=result.seam_state,
                    atomic_variant_id=result.variant_id,
                    route_status=result.status, failing_stage=stage,
                    failure_reason=reason, required_terms=required,
                    present_terms=present, missing_terms=result.missing_terms,
                    extra_terms=_pair_extras_at_seam(
                        result.seam_state, present,
                    ),
                    remaining_suffix_roles=remaining,
                    repair_required_terms=(
                        () if success else repair.required_terms
                    ),
                    protected_occurrence_ids=(
                        _protected_source_occurrences(prefix)
                    ),
                    forbidden_columns=tuple(sorted({
                        REPAIR_COLLISION_COLUMN, *result.collision_columns,
                    })),
                    context_obstruction_charges=(
                        () if success else _context_charges(
                            reason, result.collision_columns,
                            result.seam_state, missing=result.missing_terms,
                        )
                    ),
                    cooutput_fates=result.cooutput_fates,
                    frontier_weight=result.pre_frontier_weight,
                    result_state_id=result_state_id,
                    replay_result_id=result.result_id,
                    exact_729_replay=variant.exact_729_replay,
                ))
    return tuple(sorted(outcomes, key=lambda row: row.outcome_id))


def validate_direct_population(
    outcomes: Sequence[DirectRouteOutcome], composition: object,
) -> None:
    """Reject count-preserving substitutions or dropped atomic variants."""

    interface = getattr(composition, "source_interface", None)
    _require(interface is not None,
             "direct population validation lost its suffix interface")
    pair_ids = tuple(sorted(row.pair_id for row in interface.pair_cells))
    arm_ids = tuple(sorted(row.arm_id for row in interface.prefixes))
    _require(
        pair_ids and len(pair_ids) == len(set(pair_ids))
        and arm_ids and len(arm_ids) == len(set(arm_ids)),
        "direct population source repeats a pair or arm",
    )
    expected_coordinates = {
        (pair_id, mode, arm_id)
        for pair_id in pair_ids
        for mode in ("R_then_X", "X_then_R", "atomic")
        for arm_id in arm_ids
    }
    grouped: dict[
        tuple[str, str, str], list[DirectRouteOutcome]
    ] = defaultdict(list)
    for outcome in outcomes:
        _require(
            type(outcome) is DirectRouteOutcome
            and not outcome.attempt.inverse_control,
            "an inverse control entered the scientific direct population",
        )
        grouped[(
            outcome.attempt.pair_id, outcome.attempt.mode,
            outcome.attempt.arm_id,
        )].append(outcome)
    _require(
        set(grouped) == expected_coordinates,
        "direct population is not the exact pair/mode/arm Cartesian product",
    )
    variants_by_pair = {
        row.pair_id: {variant.variant_id for variant in row.variants}
        for row in composition.pair_slots
    }
    _require(set(variants_by_pair) == set(pair_ids),
             "direct population lost an atomic pair slot")
    for (pair_id, mode, _arm_id), rows in grouped.items():
        if mode == "atomic":
            _require(
                {row.atomic_variant_id for row in rows}
                == variants_by_pair[pair_id]
                and len(rows) == len(variants_by_pair[pair_id]),
                "direct atomic trial dropped or substituted a frozen variant",
            )
        else:
            _require(
                len(rows) == 1 and rows[0].atomic_variant_id is None,
                "direct ordered trial is duplicated or variant-labelled",
            )


def compile_live_direct_residual_atlas(
    composition: object | None = None,
) -> DirectResidualAtlas:
    """Collect and require the complete 252-logical-trial direct domain."""

    from u3_plan24_composition import compile_composition_atlas

    atlas = compile_composition_atlas() if composition is None else composition
    outcomes = collect_direct_route_outcomes(atlas)
    validate_direct_population(outcomes, atlas)
    source_profile = atlas.source_interface.foundation.source_state.view.profile
    annotations = build_direct_defect_annotations(outcomes, source_profile)
    return compile_direct_residual_atlas(
        outcomes,
        expected_logical_trials=EXPECTED_DIRECT_LOGICAL_TRIALS,
        defect_annotations=annotations,
    )


def build_direct_defect_annotations(
    outcomes: Sequence[DirectRouteOutcome], source_profile: object,
) -> tuple[DirectDefectAnnotation, ...]:
    """Recompute endpoint masks without making them state identity keys."""

    from u3_plan18_cover import defect_profile

    rows = []
    for outcome in outcomes:
        seam_profile = defect_profile(
            tuple(row.witness for row in outcome.seam_state.live_occurrences),
            boundary_entries=outcome.seam_state.boundary_entries,
        )
        rows.append(DirectDefectAnnotation.create(
            outcome_id=outcome.outcome_id,
            source_profile=source_profile,
            seam_profile=seam_profile,
        ))
    return tuple(sorted(rows, key=lambda row: row.outcome_id))


def identity_interface_map(
    source: ResidualInterfaceDescriptor,
    destination: ResidualInterfaceDescriptor,
) -> ResidualInterfaceMap:
    """Build an explicit literal-identity map; never infer a renaming."""

    source_occurrences = sorted({
        *(row for row, _owners in source.owner_bindings),
        *source.protected_occurrence_ids,
        *(row[0] for row in source.cooutput_fates),
    })
    destination_occurrences = {
        *(row for row, _owners in destination.owner_bindings),
        *destination.protected_occurrence_ids,
        *(row[0] for row in destination.cooutput_fates),
    }
    _require(set(source_occurrences) == destination_occurrences,
             "the two interfaces need an explicit nonidentity occurrence map")
    source_owners = sorted({
        owner for _row, owners in source.owner_bindings for owner in owners
    })
    destination_owners = {
        owner for _row, owners in destination.owner_bindings for owner in owners
    }
    _require(set(source_owners) == destination_owners,
             "the two interfaces need an explicit nonidentity owner map")
    source_resources = sorted(set(
        source.remaining_resource_ids + source.used_resource_ids
    ))
    destination_resources = set(
        destination.remaining_resource_ids + destination.used_resource_ids
    )
    _require(set(source_resources) == destination_resources,
             "the two interfaces need an explicit nonidentity resource map")
    source_cooutputs = sorted(row[0] for row in source.cooutput_fates)
    destination_cooutputs = {row[0] for row in destination.cooutput_fates}
    _require(set(source_cooutputs) == destination_cooutputs,
             "the two interfaces need an explicit nonidentity cooutput map")
    return ResidualInterfaceMap.create(
        source=source, destination=destination,
        occurrence_pairs=tuple((row, row) for row in source_occurrences),
        owner_pairs=tuple((row, row) for row in source_owners),
        resource_pairs=tuple((row, row) for row in source_resources),
        cooutput_pairs=tuple((row, row) for row in source_cooutputs),
    )


@dataclass(frozen=True, slots=True)
class ScientificFrontierAtlas:
    direct_residual_atlas_id: str
    candidate_residual_ids: tuple[str, ...]
    interface_map_ids: tuple[str, ...]
    rows: tuple[ScientificFrontierRow, ...]
    dominated_residual_ids: tuple[str, ...]
    atlas_id: str

    @property
    def residual_ids(self) -> tuple[str, ...]:
        return tuple(sorted(row.residual_id for row in self.rows))

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "schema": "plan24_scientific_frontier_atlas_v1",
            "direct_residual_atlas_id": self.direct_residual_atlas_id,
            "candidate_residual_ids": list(self.candidate_residual_ids),
            "interface_map_ids": list(self.interface_map_ids),
            "frontier_ids": [row.frontier_id for row in self.rows],
            "residual_ids": list(self.residual_ids),
            "dominated_residual_ids": list(self.dominated_residual_ids),
            "atlas_id": self.atlas_id,
        }
        if include_rows:
            data["rows"] = [row.to_data() for row in self.rows]
        return data


def _dominates(
    left: ResidualDemand, right: ResidualDemand,
    readiness: Mapping[str, str],
) -> bool:
    left_zero = left.zero_witness_context_obstruction
    right_zero = right.zero_witness_context_obstruction
    if left_zero != right_zero:
        return False
    missing_ok = _counter_leq(
        left.literal_missing_counter, right.literal_missing_counter,
    )
    charges_ok = set(left.context_obstruction_charges) <= set(
        right.context_obstruction_charges
    )
    if left_zero:
        readiness_ok = True
        readiness_strict = False
    else:
        readiness_ok = (
            _READINESS_RANK[readiness[left.residual_id]]
            <= _READINESS_RANK[readiness[right.residual_id]]
        )
        readiness_strict = (
            _READINESS_RANK[readiness[left.residual_id]]
            < _READINESS_RANK[readiness[right.residual_id]]
        )
    peak_ok = left.frontier_weight <= right.frontier_weight
    strict = (
        left.literal_missing_counter != right.literal_missing_counter
        or set(left.context_obstruction_charges)
        != set(right.context_obstruction_charges)
        or readiness_strict
        or left.frontier_weight < right.frontier_weight
    )
    return missing_ok and charges_ok and readiness_ok and peak_ok and strict


def compile_scientific_frontier(
    direct: DirectResidualAtlas,
    interface_maps: Sequence[ResidualInterfaceMap], *,
    provider_readiness: Mapping[str, str],
) -> ScientificFrontierAtlas:
    """Project operational minima through explicit typed interface maps."""

    residual_by_id = {row.residual_id: row for row in direct.residuals}
    interface_by_residual = {
        row.residual_id: row for row in direct.interfaces
    }
    candidate_ids = direct.operational_residual_ids
    _require(candidate_ids,
             "a failed direct layer has no operational residual candidates")
    readiness: dict[str, str] = {}
    for residual_id in candidate_ids:
        residual = residual_by_id[residual_id]
        if residual.zero_witness_context_obstruction:
            readiness[residual_id] = "not_queried_zero_witness"
            continue
        _require(residual_id in provider_readiness,
                 "positive residual provider readiness was not measured")
        value = provider_readiness[residual_id]
        _require(value in _READINESS_RANK,
                 "positive residual has an unknown provider disposition")
        readiness[residual_id] = value

    maps = tuple(sorted(interface_maps, key=lambda row: row.map_id))
    _require(len({row.map_id for row in maps}) == len(maps),
             "the scientific frontier repeats an interface map")
    comparable: dict[frozenset[str], list[str]] = defaultdict(list)
    incident: dict[str, list[str]] = defaultdict(list)
    for row in maps:
        _require(
            row.source_residual_id in candidate_ids
            and row.destination_residual_id in candidate_ids,
            "an interface map references a nonminimal residual",
        )
        _validate_interface_map(
            row, interface_by_residual[row.source_residual_id],
            interface_by_residual[row.destination_residual_id],
        )
        key = frozenset((
            row.source_residual_id, row.destination_residual_id,
        ))
        comparable[key].append(row.map_id)
        incident[row.source_residual_id].append(row.map_id)
        incident[row.destination_residual_id].append(row.map_id)

    dominates: dict[str, set[str]] = defaultdict(set)
    dominated_by: dict[str, set[str]] = defaultdict(set)
    for index, left_id in enumerate(candidate_ids):
        for right_id in candidate_ids[index + 1:]:
            if frozenset((left_id, right_id)) not in comparable:
                continue
            left = residual_by_id[left_id]
            right = residual_by_id[right_id]
            if _dominates(left, right, readiness):
                dominates[left_id].add(right_id)
                dominated_by[right_id].add(left_id)
            elif _dominates(right, left, readiness):
                dominates[right_id].add(left_id)
                dominated_by[left_id].add(right_id)
    frontier_ids = tuple(
        row for row in candidate_ids if not dominated_by[row]
    )
    dominated_ids = tuple(sorted(set(candidate_ids) - set(frontier_ids)))
    rows = []
    for residual_id in frontier_ids:
        incomparable = tuple(sorted(
            other for other in candidate_ids
            if other != residual_id
            and other not in dominates[residual_id]
            and residual_id not in dominates[other]
        ))
        residual = residual_by_id[residual_id]
        rows.append(ScientificFrontierRow.create(
            residual_id=residual_id,
            interface_map_ids=tuple(sorted(set(incident[residual_id]))),
            missing_count=len(residual.missing_terms),
            context_obstruction_charges=(
                residual.context_obstruction_charges
            ),
            provider_readiness=readiness[residual_id],
            frontier_peak=residual.frontier_weight,
            dominates_residual_ids=tuple(sorted(dominates[residual_id])),
            incomparable_residual_ids=incomparable,
        ))
    frontier_rows = tuple(sorted(rows, key=lambda row: row.frontier_id))
    payload = {
        "schema": "plan24_scientific_frontier_atlas_v1",
        "direct_residual_atlas_id": direct.atlas_id,
        "candidate_residual_ids": list(candidate_ids),
        "interface_map_ids": [row.map_id for row in maps],
        "frontier_ids": [row.frontier_id for row in frontier_rows],
        "dominated_residual_ids": list(dominated_ids),
    }
    return ScientificFrontierAtlas(
        direct.atlas_id, candidate_ids,
        tuple(row.map_id for row in maps), frontier_rows, dominated_ids,
        stable_digest(payload),
    )


__all__ = [
    "DirectDefectAnnotation", "DirectResidualAtlas", "DirectRouteOutcome",
    "EXPECTED_DIRECT_LOGICAL_TRIALS", "OperationalAntichainCell",
    "Plan24ResidualError", "ResidualInterfaceDescriptor",
    "ResidualInterfaceMap", "ScientificFrontierAtlas",
    "build_direct_defect_annotations", "collect_direct_route_outcomes",
    "compile_direct_residual_atlas",
    "compile_live_direct_residual_atlas", "compile_scientific_frontier",
    "identity_interface_map", "validate_direct_population",
]
