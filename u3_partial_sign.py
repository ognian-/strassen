"""Exact partial-word sign projection for the Plan-7 U3 search.

The fixed-support solver in :mod:`signed_incidence` owns completed words.
This module supplies the smaller incremental contract needed by search:

* every selected box keeps its complete rectangle-flatness rows;
* a cell demand is installed only after the active-domain service proves the
  cell closed; and
* internal closed-cell occurrences are eliminated exactly, leaving a system
  on the open boundary occurrences.

An inconsistent projection carries a charged dependency in the *original*
row order.  Verification is deliberately elementary: XOR the named rows and
their demands and check ``0 = 1``.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import hashlib
import json
from typing import Iterable, Mapping, Sequence


PARTIAL_SIGN_SCHEMA_VERSION = 1


class U3PartialSignError(ValueError):
    """A partial sign term, closure claim, or certificate is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise U3PartialSignError(message)


def _stable_digest(value: object) -> str:
    try:
        payload = json.dumps(
            value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
        ).encode("ascii")
    except (TypeError, ValueError, UnicodeError) as exc:
        raise U3PartialSignError("partial-sign data is not canonical JSON") from exc
    return hashlib.sha256(payload).hexdigest()


def _sha256(value: object, label: str) -> str:
    _require(
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value),
        f"{label} must be a lowercase SHA-256 digest",
    )
    return value


def _row_rank(rows: Iterable[int]) -> int:
    """Return the exact GF(2) rank of a small packed-row family."""

    basis: dict[int, int] = {}
    for supplied in rows:
        value = supplied
        while value:
            pivot = value.bit_length() - 1
            if pivot in basis:
                value ^= basis[pivot]
            else:
                basis[pivot] = value
                break
    return len(basis)


@dataclass(frozen=True, order=True, slots=True)
class PartialOccurrence:
    """One occurrence variable in canonical ``term, local`` order."""

    term_label: int
    local_index: int
    cell: int

    def __post_init__(self) -> None:
        _require(type(self.term_label) is int and self.term_label >= 0,
                 "term label must be a nonnegative exact integer")
        _require(type(self.local_index) is int and self.local_index >= 0,
                 "local occurrence index must be nonnegative")
        _require(type(self.cell) is int and self.cell >= 0,
                 "cell label must be a nonnegative exact integer")

    def to_data(self) -> list[int]:
        return [self.term_label, self.local_index, self.cell]


@dataclass(frozen=True, order=True, slots=True)
class LocalSignState:
    """One locally liftable occurrence state and its minimum entry cost."""

    occurrence_mask: int
    minimum_entry_weight: int

    def __post_init__(self) -> None:
        _require(type(self.occurrence_mask) is int and self.occurrence_mask >= 0,
                 "local occurrence mask is malformed")
        _require(type(self.minimum_entry_weight) is int
                 and self.minimum_entry_weight >= 0,
                 "local minimum entry weight is malformed")


@dataclass(frozen=True, slots=True)
class PartialSignTerm:
    """Search-facing sign data for one selected box."""

    label: int
    cells: tuple[int, ...]
    rectangle_rows: tuple[int, ...]
    local_states: tuple[LocalSignState, ...]

    def __post_init__(self) -> None:
        _require(type(self.label) is int and self.label >= 0,
                 "partial sign term label must be nonnegative")
        _require(type(self.cells) is tuple and bool(self.cells)
                 and all(type(cell) is int and cell >= 0 for cell in self.cells),
                 "partial sign term cells are malformed")
        _require(len(set(self.cells)) == len(self.cells),
                 "one partial sign term repeats a cell")
        width = len(self.cells)
        _require(type(self.rectangle_rows) is tuple
                 and all(type(row) is int and 0 < row < (1 << width)
                         for row in self.rectangle_rows),
                 "partial sign rectangle rows are malformed")
        _require(type(self.local_states) is tuple and bool(self.local_states)
                 and all(type(state) is LocalSignState for state in self.local_states),
                 "partial sign local-state table is malformed")
        masks = tuple(state.occurrence_mask for state in self.local_states)
        _require(masks == tuple(sorted(set(masks)))
                 and all(mask < (1 << width) for mask in masks),
                 "partial sign local states are noncanonical or out of range")
        _require(all(not ((row & state.occurrence_mask).bit_count() & 1)
                         for row in self.rectangle_rows
                         for state in self.local_states),
                 "a local sign state violates rectangle flatness")
        # This cardinality check is important for the energy bound.  Merely
        # accepting a nonempty subset of flat states could raise the reported
        # local minimum and cease to be a lower bound.  Since every supplied
        # mask already annihilates every row and masks are distinct, equality
        # with the nullspace cardinality proves the table is complete.
        rectangle_rank = _row_rank(self.rectangle_rows)
        _require(len(self.local_states) == 1 << (width - rectangle_rank),
                 "partial sign local-state table is not the complete flat nullspace")

    def to_data(self) -> dict[str, object]:
        return {
            "label": self.label,
            "cells": list(self.cells),
            "rectangle_rows_hex": [hex(row) for row in self.rectangle_rows],
            "local_states": [
                [hex(state.occurrence_mask), state.minimum_entry_weight]
                for state in self.local_states
            ],
        }


@dataclass(frozen=True, slots=True)
class PartialChargedDependency:
    """A combination of original rows proving ``0 = 1``."""

    row_bits: int
    system_digest: str
    active_domain_digest: str
    row_order_digest: str
    retained_variable_digest: str
    schema_version: int = PARTIAL_SIGN_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(self.schema_version == PARTIAL_SIGN_SCHEMA_VERSION,
                 "partial dependency schema version changed")
        _require(type(self.row_bits) is int and self.row_bits > 0,
                 "partial dependency must charge at least one row")
        _sha256(self.system_digest, "partial sign system digest")
        _sha256(self.active_domain_digest, "active-domain digest")
        _sha256(self.row_order_digest, "row-order digest")
        _sha256(self.retained_variable_digest, "retained-variable digest")

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "u3_partial_sign_charged_dependency",
            "row_bits_hex": hex(self.row_bits),
            "system_sha256": self.system_digest,
            "active_domain_sha256": self.active_domain_digest,
            "row_order_sha256": self.row_order_digest,
            "retained_variable_sha256": self.retained_variable_digest,
        }


@dataclass(frozen=True, slots=True)
class ProjectedSignState:
    """Exact existential projection onto the open boundary occurrences."""

    terms: tuple[PartialSignTerm, ...]
    goal_cells: tuple[int, ...]
    closed_cells: tuple[int, ...]
    occurrences: tuple[PartialOccurrence, ...]
    retained_occurrence_indices: tuple[int, ...]
    original_rows: tuple[int, ...]
    original_rhs: tuple[int, ...]
    row_labels: tuple[str, ...]
    projected_rows: tuple[int, ...]
    projected_rhs: tuple[int, ...]
    rank: int
    feasible: bool
    active_domain_digest: str
    branch_digest: str
    row_order_digest: str
    retained_variable_digest: str
    system_digest: str
    charged_dependency: PartialChargedDependency | None

    @property
    def variable_count(self) -> int:
        return len(self.occurrences)

    @property
    def retained_variable_count(self) -> int:
        return len(self.retained_occurrence_indices)

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": PARTIAL_SIGN_SCHEMA_VERSION,
            "kind": "u3_exact_projected_partial_sign_state",
            "active_domain_sha256": self.active_domain_digest,
            "branch_sha256": self.branch_digest,
            "system_sha256": self.system_digest,
            "row_order_sha256": self.row_order_digest,
            "retained_variable_sha256": self.retained_variable_digest,
            "selected_terms": [term.label for term in self.terms],
            "closed_cells": list(self.closed_cells),
            "variable_count": self.variable_count,
            "retained_variable_count": self.retained_variable_count,
            "original_row_count": len(self.original_rows),
            "projected_rows_hex": [hex(row) for row in self.projected_rows],
            "projected_rhs": list(self.projected_rhs),
            "rank": self.rank,
            "feasible": self.feasible,
            "charged_dependency": (
                None if self.charged_dependency is None
                else self.charged_dependency.to_data()
            ),
        }


def _eliminate(
    rows: Sequence[int],
    rhs: Sequence[int],
    columns: Sequence[int],
    combinations: Sequence[int] | None = None,
) -> tuple[list[int], list[int], list[int], int]:
    """RREF the named columns and retain original-row combinations."""

    work_rows = list(rows)
    work_rhs = list(rhs)
    work_combinations = (
        [1 << index for index in range(len(work_rows))]
        if combinations is None else list(combinations)
    )
    rank = 0
    for column in columns:
        pivot = next(
            (row for row in range(rank, len(work_rows))
             if (work_rows[row] >> column) & 1),
            None,
        )
        if pivot is None:
            continue
        for values in (work_rows, work_rhs, work_combinations):
            values[rank], values[pivot] = values[pivot], values[rank]
        for row in range(len(work_rows)):
            if row != rank and ((work_rows[row] >> column) & 1):
                work_rows[row] ^= work_rows[rank]
                work_rhs[row] ^= work_rhs[rank]
                work_combinations[row] ^= work_combinations[rank]
        rank += 1
    return work_rows, work_rhs, work_combinations, rank


def _project(
    rows: tuple[int, ...],
    rhs: tuple[int, ...],
    variable_count: int,
    retained: tuple[int, ...],
) -> tuple[tuple[int, ...], tuple[int, ...], int, int | None]:
    retained_set = set(retained)
    internal = tuple(index for index in range(variable_count)
                     if index not in retained_set)
    work_rows, work_rhs, combinations, internal_rank = _eliminate(
        rows, rhs, internal
    )
    residual_rows = work_rows[internal_rank:]
    residual_rhs = work_rhs[internal_rank:]
    residual_combinations = combinations[internal_rank:]
    reduced_rows, reduced_rhs, reduced_combinations, boundary_rank = _eliminate(
        residual_rows, residual_rhs, retained, residual_combinations
    )
    dependency = next(
        (combination for row, value, combination in zip(
            reduced_rows[boundary_rank:],
            reduced_rhs[boundary_rank:],
            reduced_combinations[boundary_rank:],
        ) if row == 0 and value),
        None,
    )
    retained_position = {source: target for target, source in enumerate(retained)}
    projected_rows = []
    projected_rhs = []
    for row, value in zip(reduced_rows[:boundary_rank], reduced_rhs[:boundary_rank]):
        dense = 0
        for source, target in retained_position.items():
            if (row >> source) & 1:
                dense ^= 1 << target
        _require(dense != 0, "projected pivot row lost its retained variable")
        projected_rows.append(dense)
        projected_rhs.append(value)
    return (
        tuple(projected_rows), tuple(projected_rhs),
        internal_rank + boundary_rank, dependency,
    )


def build_projected_sign_state(
    terms: Sequence[PartialSignTerm],
    goal_cells: Iterable[int],
    closed_cells: Iterable[int],
    *,
    active_domain_digest: str,
    branch_digest: str,
    closed_demand_overrides: Mapping[int, int] | None = None,
) -> ProjectedSignState:
    """Build the exact closed-demand projection for one partial support.

    ``closed_cells`` must come from the active-domain closure service.  The
    function intentionally cannot infer closure from multiplicity.  The
    optional demand overrides exist for explicit algebraic negative controls;
    production live search uses the canonical goal-zero/junk-one demands.
    """

    canonical_terms = tuple(terms)
    _require(all(type(term) is PartialSignTerm for term in canonical_terms),
             "partial projection terms must be exact sign-term records")
    _require(tuple(term.label for term in canonical_terms)
             == tuple(sorted(set(term.label for term in canonical_terms))),
             "partial sign terms must have sorted distinct labels")
    goals = tuple(sorted(set(goal_cells)))
    closed = tuple(sorted(set(closed_cells)))
    _require(all(type(cell) is int and cell >= 0 for cell in goals + closed),
             "goal and closed cell labels must be nonnegative integers")
    active_sha = _sha256(active_domain_digest, "active-domain digest")
    branch_sha = _sha256(branch_digest, "branch digest")
    overrides = {} if closed_demand_overrides is None else dict(
        closed_demand_overrides
    )
    _require(all(type(cell) is int and cell >= 0
                 and type(value) is int and value in (0, 1)
                 for cell, value in overrides.items()),
             "closed demand overrides must map cells to binary values")

    occurrences: list[PartialOccurrence] = []
    by_cell: dict[int, list[int]] = {}
    by_term: dict[int, tuple[int, ...]] = {}
    for term in canonical_terms:
        local_indices = []
        for local_index, cell in enumerate(term.cells):
            occurrence_index = len(occurrences)
            occurrences.append(PartialOccurrence(term.label, local_index, cell))
            local_indices.append(occurrence_index)
            by_cell.setdefault(cell, []).append(occurrence_index)
        by_term[term.label] = tuple(local_indices)

    rows: list[int] = []
    rhs: list[int] = []
    labels: list[str] = []
    for term in canonical_terms:
        global_indices = by_term[term.label]
        for rectangle_ordinal, local_row in enumerate(term.rectangle_rows):
            row = 0
            for local_index, global_index in enumerate(global_indices):
                if (local_row >> local_index) & 1:
                    row ^= 1 << global_index
            rows.append(row)
            rhs.append(0)
            labels.append(f"rectangle:{term.label}:{rectangle_ordinal}")

    goal_set = set(goals)
    touched = set(by_cell)
    _require(set(overrides) <= (set(closed) & touched),
             "a closed demand override names an open or untouched cell")
    for cell in closed:
        occurrence_indices = by_cell.get(cell, ())
        multiplicity = len(occurrence_indices)
        if cell in goal_set:
            _require(multiplicity == 1,
                     "a closed goal cell must have multiplicity one")
            demand = overrides.get(cell, 0)
            kind = "goal"
        else:
            if multiplicity == 0:
                continue
            _require(multiplicity == 2,
                     "a touched closed junk cell must have multiplicity two")
            demand = overrides.get(cell, 1)
            kind = "junk"
        row = sum(1 << occurrence for occurrence in occurrence_indices)
        rows.append(row)
        rhs.append(demand)
        labels.append(f"closed-{kind}:{cell}")

    # A declared goal outside the selected support may legitimately remain
    # open.  A closed one may not: that is a structural impossibility rather
    # than a sign equation with no variables.
    _require(not ((goal_set & set(closed)) - touched),
             "a closed goal cell has no selected occurrence")
    occurrence_tuple = tuple(occurrences)
    retained = tuple(
        index for index, occurrence in enumerate(occurrence_tuple)
        if occurrence.cell not in set(closed)
    )
    row_tuple = tuple(rows)
    rhs_tuple = tuple(rhs)
    label_tuple = tuple(labels)
    row_order_digest = _stable_digest({
        "row_labels": list(label_tuple),
        "rows_hex": [hex(row) for row in row_tuple],
        "rhs": list(rhs_tuple),
    })
    retained_digest = _stable_digest([
        occurrence_tuple[index].to_data() for index in retained
    ])
    system_digest = _stable_digest({
        "schema_version": PARTIAL_SIGN_SCHEMA_VERSION,
        "terms": [term.to_data() for term in canonical_terms],
        "goal_cells": list(goals),
        "closed_cells": list(closed),
        "occurrences": [occurrence.to_data() for occurrence in occurrence_tuple],
        "rows_hex": [hex(row) for row in row_tuple],
        "rhs": list(rhs_tuple),
        "active_domain_sha256": active_sha,
        "branch_sha256": branch_sha,
    })
    projected_rows, projected_rhs, rank, dependency_bits = _project(
        row_tuple, rhs_tuple, len(occurrence_tuple), retained
    )
    dependency = None
    if dependency_bits is not None:
        dependency = PartialChargedDependency(
            dependency_bits,
            system_digest,
            active_sha,
            row_order_digest,
            retained_digest,
        )
    state = ProjectedSignState(
        canonical_terms, goals, closed, occurrence_tuple, retained,
        row_tuple, rhs_tuple, label_tuple, projected_rows, projected_rhs,
        rank, dependency is None, active_sha, branch_sha, row_order_digest,
        retained_digest, system_digest, dependency,
    )
    if dependency is not None:
        verify_partial_dependency(state, dependency)
    return state


def verify_partial_dependency(
    state: ProjectedSignState,
    certificate: PartialChargedDependency,
) -> bool:
    """Independently XOR a charged dependency against a rebuilt state."""

    _require(type(state) is ProjectedSignState
             and type(certificate) is PartialChargedDependency,
             "partial dependency verification requires exact typed values")
    _require(not state.feasible and state.charged_dependency is not None,
             "a feasible projected state has no charged dependency")
    _require(certificate.system_digest == state.system_digest
             and certificate.active_domain_digest == state.active_domain_digest
             and certificate.row_order_digest == state.row_order_digest
             and certificate.retained_variable_digest
             == state.retained_variable_digest,
             "partial dependency bindings differ from the rebuilt state")
    _require(certificate.row_bits < (1 << len(state.original_rows)),
             "partial dependency names a row outside the system")
    row = 0
    demand = 0
    for index, (source_row, source_rhs) in enumerate(
        zip(state.original_rows, state.original_rhs)
    ):
        if (certificate.row_bits >> index) & 1:
            row ^= source_row
            demand ^= source_rhs
    _require(row == 0 and demand == 1,
             "partial dependency does not verify M^T y=0, y.b=1")
    return True


def rebuild_and_verify_partial_dependency(
    terms: Sequence[PartialSignTerm],
    goal_cells: Iterable[int],
    closed_cells: Iterable[int],
    *,
    active_domain_digest: str,
    branch_digest: str,
    certificate: PartialChargedDependency,
    closed_demand_overrides: Mapping[int, int] | None = None,
) -> bool:
    """Rebuild closure-to-projection data before accepting a search prune."""

    rebuilt = build_projected_sign_state(
        terms,
        goal_cells,
        closed_cells,
        active_domain_digest=active_domain_digest,
        branch_digest=branch_digest,
        closed_demand_overrides=closed_demand_overrides,
    )
    return verify_partial_dependency(rebuilt, certificate)


def _system_feasible(
    rows: Sequence[int], rhs: Sequence[int], variable_count: int
) -> bool:
    reduced_rows, reduced_rhs, _, rank = _eliminate(
        rows, rhs, tuple(range(variable_count))
    )
    return not any(row == 0 and value
                   for row, value in zip(reduced_rows[rank:], reduced_rhs[rank:]))


def feasible_with_assignment(
    state: ProjectedSignState,
    assignments: Mapping[int, int],
) -> bool:
    """Test an exact occurrence assignment against the existential system."""

    _require(type(state) is ProjectedSignState,
             "assignment feasibility requires ProjectedSignState")
    supplied = dict(assignments)
    _require(all(type(index) is int and 0 <= index < state.variable_count
                 and type(value) is int and value in (0, 1)
                 for index, value in supplied.items()),
             "occurrence assignments require in-range variables and binary values")
    rows = list(state.original_rows)
    rhs = list(state.original_rhs)
    for index, value in sorted(supplied.items()):
        rows.append(1 << index)
        rhs.append(value)
    return _system_feasible(rows, rhs, state.variable_count)


def local_energy_lower_bound(state: ProjectedSignState) -> tuple[int, tuple[int, ...]]:
    """Return the existentially relaxed ``L(S)`` and local set sizes.

    Each term is optimized over *all* locally liftable occurrence states that
    extend to the current global projection.  Couplings between different
    terms are relaxed only after these exact marginal sets are computed.
    """

    _require(type(state) is ProjectedSignState and state.feasible,
             "local energy requires a feasible projected sign state")
    occurrence_index = {
        (occurrence.term_label, occurrence.local_index): index
        for index, occurrence in enumerate(state.occurrences)
    }
    total = 0
    sizes = []
    for term in state.terms:
        allowed = []
        for local_state in term.local_states:
            assignment = {
                occurrence_index[(term.label, local_index)]:
                (local_state.occurrence_mask >> local_index) & 1
                for local_index in range(len(term.cells))
            }
            if feasible_with_assignment(state, assignment):
                allowed.append(local_state)
        _require(allowed, "feasible projection lost every local state for one term")
        sizes.append(len(allowed))
        total += min(item.minimum_entry_weight for item in allowed)
    return total, tuple(sizes)


@lru_cache(maxsize=91_125)
def term_from_column_record(record: object) -> PartialSignTerm:
    """Adapt one compiled U3 ``ColumnRecord`` without importing it eagerly."""

    try:
        label = record.index
        cells = tuple(record.box_cells)
        rectangles = tuple(record.local_rectangle_rows)
        states = tuple(
            LocalSignState(state.occurrence_mask, state.minimum_entry_weight)
            for state in record.local_states
        )
    except (AttributeError, TypeError) as exc:
        raise U3PartialSignError("object is not a compiled U3 column record") from exc
    return PartialSignTerm(label, cells, rectangles, states)


__all__ = [
    "PARTIAL_SIGN_SCHEMA_VERSION",
    "LocalSignState",
    "PartialChargedDependency",
    "PartialOccurrence",
    "PartialSignTerm",
    "ProjectedSignState",
    "U3PartialSignError",
    "build_projected_sign_state",
    "feasible_with_assignment",
    "local_energy_lower_bound",
    "rebuild_and_verify_partial_dependency",
    "term_from_column_record",
    "verify_partial_dependency",
]
