#!/usr/bin/env python3
"""Strict immutable records for Plan 24's conditional suffix diamond.

The schema deliberately separates non-live formal obligations, literal live
occurrences, chart resources, abstract operation composition, arm-context
applicability, and inherited-service replay.  Digests index complete payloads;
they never replace factor witnesses, multiplicities, owners, or replay data.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from typing import Any, Mapping, Sequence, TypeVar, cast

from plan14_records import SparseEntries, add_sparse, negate_sparse
from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from plan24_fixture_data import MAX_PEAK_WEIGHT
from u3_branch import stable_digest


PLAN24_SCHEMA_VERSION = 1

OCCURRENCE_ORIGINS = frozenset({
    "named_source", "formal_arm", "A_expansion", "arm_cooutput",
    "R1_consumer", "X_chart", "atomic_R1_X", "inherited_service",
    "fixed_repair",
})
MODE_NAMES = frozenset({"R_then_X", "X_then_R", "atomic"})
SERVICE_SEAMS = (
    "before_formal_entrance", "before_A_expansion", "before_first_pair_step",
    "between_pair_steps", "before_atomic", "before_conditional_repair",
)


class Plan24RecordError(ValueError):
    """A conditional suffix, residual, service, or cursor row is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan24RecordError(message)


def valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def canonical_sparse(value: object, label: str = "sparse entries") -> SparseEntries:
    _require(type(value) in {tuple, list}, f"{label} is not an array")
    rows = tuple(tuple(row) for row in cast(Sequence[Sequence[object]], value))
    _require(
        rows == tuple(sorted(rows))
        and len({row[0] for row in rows}) == len(rows)
        and all(
            len(row) == 2 and type(row[0]) is int and 0 <= row[0] < 729
            and type(row[1]) is int and row[1] != 0
            for row in rows
        ),
        f"{label} is noncanonical",
    )
    return cast(SparseEntries, rows)


def _canonical_ids(
    values: Sequence[str], *, allow_empty: bool = True,
    stable_only: bool = True, label: str = "ID ledger",
) -> tuple[str, ...]:
    rows = tuple(values)
    _require(
        (allow_empty or bool(rows)) and rows == tuple(sorted(set(rows)))
        and all(
            valid_id(value) if stable_only else type(value) is str and bool(value)
            for value in rows
        ),
        f"{label} is empty, duplicated, or noncanonical",
    )
    return rows


def _canonical_witnesses(
    values: Sequence[TermWitness], *, allow_empty: bool = False,
) -> tuple[TermWitness, ...]:
    rows = tuple(values)
    expected = tuple(sorted(rows, key=lambda row: (
        row.term_key, full_witness_class_id(row), row.term_sha256,
    )))
    _require(
        (allow_empty or bool(rows)) and rows == expected
        and all(type(row) is TermWitness for row in rows),
        "full-witness multiset is empty or noncanonical",
    )
    return rows


def witness_class_counter(
    values: Sequence[TermWitness],
) -> tuple[tuple[str, int], ...]:
    """Return a canonical multiplicity-bearing full-witness-class counter."""

    return tuple(sorted(Counter(full_witness_class_id(row) for row in values).items()))


def literal_witness_counter(
    values: Sequence[TermWitness],
) -> tuple[tuple[str, int], ...]:
    return tuple(sorted(Counter(row.term_sha256 for row in values).items()))


def _canonical_counter(
    values: Sequence[tuple[str, int]], *, label: str,
) -> tuple[tuple[str, int], ...]:
    rows = tuple(values)
    _require(
        rows == tuple(sorted(rows)) and len({key for key, _ in rows}) == len(rows)
        and all(valid_id(key) and type(count) is int and count > 0
                for key, count in rows),
        f"{label} is not a canonical positive counter",
    )
    return rows


def _goal_pairs(values: Sequence[tuple[int, int]]) -> tuple[tuple[int, int], ...]:
    rows = tuple(values)
    _require(
        rows == tuple(sorted(set(rows)))
        and all(
            type(row) is tuple and len(row) == 2
            and all(type(cell) is int and 0 <= cell < 729 for cell in row)
            and row[0] < row[1]
            for row in rows
        ),
        "goal-pair ledger is noncanonical",
    )
    return rows


T = TypeVar("T")


def _create_record(
    cls: type[T], identifier_field: str, fields: Sequence[str],
    values: Mapping[str, object],
) -> T:
    row = object.__new__(cls)
    for name in fields:
        object.__setattr__(row, name, values[name])
    payload = cast(Any, row)._payload()
    object.__setattr__(row, identifier_field, stable_digest(payload))
    cast(Any, row).__post_init__()
    return row


@dataclass(frozen=True, slots=True)
class FormalObligation:
    """One demanded arm witness which is explicitly not a live occurrence."""

    witness: TermWitness
    formal_owner_id: str
    cut_id: str
    entrance_operation_id: str
    provenance_ids: tuple[str, ...]
    obligation_id: str

    def __post_init__(self) -> None:
        _canonical_ids(self.provenance_ids, allow_empty=False)
        _require(
            type(self.witness) is TermWitness
            and type(self.formal_owner_id) is str and bool(self.formal_owner_id)
            and valid_id(self.cut_id) and valid_id(self.entrance_operation_id)
            and valid_id(self.obligation_id)
            and self.obligation_id == stable_digest(self._payload()),
            "formal obligation is malformed or no longer payload-bound",
        )

    @classmethod
    def create(cls, **values: object) -> "FormalObligation":
        return _create_record(cls, "obligation_id", (
            "witness", "formal_owner_id", "cut_id", "entrance_operation_id",
            "provenance_ids",
        ), values)

    @property
    def witness_class_id(self) -> str:
        return full_witness_class_id(self.witness)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_formal_obligation_v1",
            "witness": self.witness.to_data(),
            "witness_class_id": self.witness_class_id,
            "formal_owner_id": self.formal_owner_id,
            "cut_id": self.cut_id,
            "entrance_operation_id": self.entrance_operation_id,
            "provenance_ids": list(self.provenance_ids),
            "live": False,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "obligation_id": self.obligation_id}


@dataclass(frozen=True, slots=True)
class RelativeOccurrence:
    """One multiplicity-bearing live occurrence with explicit owner colour."""

    instance_ordinal: int
    witness: TermWitness
    owners: tuple[str, ...]
    origin: str
    operation_id: str | None
    provenance_ids: tuple[str, ...]
    occurrence_id: str

    def __post_init__(self) -> None:
        _canonical_ids(self.owners, allow_empty=False, stable_only=False,
                       label="owner ledger")
        _canonical_ids(self.provenance_ids)
        _require(
            type(self.instance_ordinal) is int and self.instance_ordinal >= 0
            and type(self.witness) is TermWitness
            and self.origin in OCCURRENCE_ORIGINS
            and (
                self.operation_id is None and self.origin == "named_source"
                or valid_id(self.operation_id)
            )
            and valid_id(self.occurrence_id)
            and self.occurrence_id == stable_digest(self._payload()),
            "relative occurrence is malformed or ownerless",
        )

    @classmethod
    def create(cls, **values: object) -> "RelativeOccurrence":
        return _create_record(cls, "occurrence_id", (
            "instance_ordinal", "witness", "owners", "origin",
            "operation_id", "provenance_ids",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_relative_occurrence_v1",
            "instance_ordinal": self.instance_ordinal,
            "witness": self.witness.to_data(),
            "witness_class_id": full_witness_class_id(self.witness),
            "owners": list(self.owners),
            "origin": self.origin,
            "operation_id": self.operation_id,
            "provenance_ids": list(self.provenance_ids),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "occurrence_id": self.occurrence_id}


@dataclass(frozen=True, slots=True)
class PrefixAdmissibility:
    """Coordinate-context judgment for one algebraically exact arm prefix."""

    arm_id: str
    prefix_state_id: str
    entrance_operation_id: str
    source_protected_bindings: tuple[
        tuple[TermWitness, tuple[str, ...]], ...
    ]
    post_protected_bindings: tuple[
        tuple[TermWitness, tuple[str, ...]], ...
    ]
    changed_protected_columns: tuple[int, ...]
    status: str
    reason: str
    admissibility_id: str

    def __post_init__(self) -> None:
        def validate_bindings(
            rows: tuple[tuple[TermWitness, tuple[str, ...]], ...],
        ) -> bool:
            return (
                rows == tuple(sorted(rows, key=lambda row: row[0].column))
                and len({row[0].column for row in rows}) == len(rows)
                and all(
                    type(witness) is TermWitness
                    and owners == tuple(sorted(set(owners))) and owners
                    for witness, owners in rows
                )
            )

        source = {
            witness.column: (witness, owners)
            for witness, owners in self.source_protected_bindings
        }
        post = {
            witness.column: (witness, owners)
            for witness, owners in self.post_protected_bindings
        }
        changed = tuple(sorted(
            column for column in set(source) | set(post)
            if source.get(column) != post.get(column)
        ))
        _require(
            valid_id(self.arm_id) and valid_id(self.prefix_state_id)
            and valid_id(self.entrance_operation_id)
            and validate_bindings(self.source_protected_bindings)
            and validate_bindings(self.post_protected_bindings)
            and self.changed_protected_columns == changed
            and self.status in {"admissible", "context_blocked"}
            and type(self.reason) is str and bool(self.reason)
            and (
                self.status == "admissible"
                and self.reason == "ready"
                and not changed
                or self.status == "context_blocked"
                and self.reason != "ready"
                and bool(changed)
            )
            and valid_id(self.admissibility_id)
            and self.admissibility_id == stable_digest(self._payload()),
            "prefix admissibility is not bound to one exact protected delta",
        )

    @classmethod
    def create(cls, **values: object) -> "PrefixAdmissibility":
        return _create_record(cls, "admissibility_id", (
            "arm_id", "prefix_state_id", "entrance_operation_id",
            "source_protected_bindings", "post_protected_bindings",
            "changed_protected_columns", "status", "reason",
        ), values)

    @staticmethod
    def _binding_data(
        rows: tuple[tuple[TermWitness, tuple[str, ...]], ...],
    ) -> list[dict[str, object]]:
        return [{
            "witness": witness.to_data(), "owners": list(owners),
        } for witness, owners in rows]

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_prefix_admissibility_v1",
            "arm_id": self.arm_id,
            "prefix_state_id": self.prefix_state_id,
            "entrance_operation_id": self.entrance_operation_id,
            "source_protected_bindings": self._binding_data(
                self.source_protected_bindings
            ),
            "post_protected_bindings": self._binding_data(
                self.post_protected_bindings
            ),
            "changed_protected_columns": list(
                self.changed_protected_columns
            ),
            "status": self.status,
            "reason": self.reason,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "admissibility_id": self.admissibility_id}


@dataclass(frozen=True, slots=True)
class RelativePostExpansionState:
    """A conditional live state paired with exactly one non-live arm debt."""

    arm_id: str
    source_future_id: str
    live_occurrences: tuple[RelativeOccurrence, ...]
    formal_obligation: FormalObligation
    source_tensor_entries: SparseEntries
    conditional_tensor_entries: SparseEntries
    boundary_entries: SparseEntries
    goal_pairs: tuple[tuple[int, int], ...]
    remaining_resource_ids: tuple[str, ...]
    used_resource_ids: tuple[str, ...]
    path_ids: tuple[str, ...]
    step_kinds: tuple[str, ...]
    step_roles: tuple[str, ...]
    peak_weight: int
    state_id: str

    def __post_init__(self) -> None:
        occurrences = tuple(sorted(self.live_occurrences, key=lambda row: (
            row.witness.term_key, full_witness_class_id(row.witness),
            row.instance_ordinal, row.occurrence_id,
        )))
        source = canonical_sparse(self.source_tensor_entries, "source tensor")
        conditional = canonical_sparse(
            self.conditional_tensor_entries, "conditional tensor",
        )
        canonical_sparse(self.boundary_entries, "boundary")
        _goal_pairs(self.goal_pairs)
        _canonical_ids(self.remaining_resource_ids, stable_only=False,
                       label="remaining resource ledger")
        _canonical_ids(self.used_resource_ids, stable_only=False,
                       label="used resource ledger")
        _require(
            bool(self.path_ids) and all(valid_id(row) for row in self.path_ids),
            "relative path ledger is empty or malformed",
        )
        roles = self.step_roles
        kinds = self.step_kinds
        valid_roles = {
            "formal_A_entrance", "direct_A_expansion", "R1_consumer",
            "inherited_service", "atomic_R1_X", "X_chart",
            "conditional_repair_preflight",
        }
        valid_kinds = {"relative", "macro", "context", "chart", "preflight"}
        entrance_positions = tuple(i for i, role in enumerate(roles)
                                   if role == "formal_A_entrance")
        expansion_positions = tuple(i for i, role in enumerate(roles)
                                    if role == "direct_A_expansion")
        collision_columns = self.collision_columns
        _require(
            valid_id(self.arm_id) and valid_id(self.source_future_id)
            and type(self.formal_obligation) is FormalObligation
            and self.formal_obligation.cut_id == self.arm_id
            and self.live_occurrences == occurrences
            and len({row.occurrence_id for row in occurrences}) == len(occurrences)
            and all(
                full_witness_class_id(row.witness)
                != self.formal_obligation.witness_class_id
                for row in occurrences
            )
            and term_sum(tuple(row.witness for row in occurrences)) == conditional
            and add_sparse(source, self.formal_obligation.witness.entries)
            == conditional
            and not (set(self.remaining_resource_ids)
                     & set(self.used_resource_ids))
            and len(self.path_ids) == len(kinds) == len(roles)
            and set(kinds) <= valid_kinds and set(roles) <= valid_roles
            and entrance_positions and len(entrance_positions) == 1
            and expansion_positions and len(expansion_positions) == 1
            and entrance_positions[0] < expansion_positions[0]
            and kinds[entrance_positions[0]] == "relative"
            and kinds[expansion_positions[0]] == "macro"
            and kinds.count("context") <= 2 and kinds.count("macro") == 1
            and kinds.count("chart") <= 1
            and roles.count("inherited_service") <= 1
            and not (
                "atomic_R1_X" in roles
                and ("R1_consumer" in roles or "X_chart" in roles)
            )
            and (
                "conditional_repair_preflight" not in roles
                or roles[-1] == "conditional_repair_preflight"
            )
            and type(self.peak_weight) is int
            and len(occurrences) <= self.peak_weight <= MAX_PEAK_WEIGHT
            and not collision_columns
            and valid_id(self.state_id)
            and self.state_id == stable_digest(self._payload()),
            "relative post-expansion state violates its formal/live invariant",
        )

    @classmethod
    def create(cls, **values: object) -> "RelativePostExpansionState":
        return _create_record(cls, "state_id", (
            "arm_id", "source_future_id", "live_occurrences",
            "formal_obligation", "source_tensor_entries",
            "conditional_tensor_entries", "boundary_entries", "goal_pairs",
            "remaining_resource_ids", "used_resource_ids", "path_ids",
            "step_kinds", "step_roles", "peak_weight",
        ), values)

    @property
    def weight(self) -> int:
        return len(self.live_occurrences)

    @property
    def collision_columns(self) -> tuple[int, ...]:
        counts = Counter(row.witness.column for row in self.live_occurrences)
        return tuple(sorted(column for column, count in counts.items() if count > 1))

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_relative_post_expansion_state_v1",
            "arm_id": self.arm_id,
            "source_future_id": self.source_future_id,
            "live_occurrences": [row.to_data() for row in self.live_occurrences],
            "formal_obligation": self.formal_obligation.to_data(),
            "source_tensor_entries": [list(row) for row in self.source_tensor_entries],
            "conditional_tensor_entries": [
                list(row) for row in self.conditional_tensor_entries
            ],
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pairs": [list(row) for row in self.goal_pairs],
            "remaining_resource_ids": list(self.remaining_resource_ids),
            "used_resource_ids": list(self.used_resource_ids),
            "path_ids": list(self.path_ids),
            "step_kinds": list(self.step_kinds),
            "step_roles": list(self.step_roles),
            "peak_weight": self.peak_weight,
            "formal_obligation_is_live": False,
        }

    def to_data(self) -> dict[str, object]:
        return {
            **self._payload(), "weight": self.weight,
            "collision_columns": list(self.collision_columns),
            "state_id": self.state_id,
        }


@dataclass(frozen=True, slots=True)
class ChartLeafResource:
    """One chart leaf typed as a consumable resource, never a tensor term."""

    presentation_id: str
    orientation: int
    goal_pair: tuple[int, int]
    active_columns: tuple[int, ...]
    resource_ids: tuple[str, ...]
    source_context_id: str
    effect: str
    leaf_id: str

    def __post_init__(self) -> None:
        _goal_pairs((self.goal_pair,))
        _canonical_ids(self.resource_ids, allow_empty=False, stable_only=False,
                       label="leaf resource ledger")
        _require(
            valid_id(self.presentation_id) and self.orientation in {-1, 1}
            and self.active_columns == tuple(sorted(set(self.active_columns)))
            and all(type(column) is int and 0 <= column < 91_125
                    for column in self.active_columns)
            and valid_id(self.source_context_id)
            and self.effect == "consume_once"
            and valid_id(self.leaf_id)
            and self.leaf_id == stable_digest(self._payload()),
            "chart leaf resource is malformed",
        )

    @classmethod
    def create(cls, **values: object) -> "ChartLeafResource":
        return _create_record(cls, "leaf_id", (
            "presentation_id", "orientation", "goal_pair", "active_columns",
            "resource_ids", "source_context_id", "effect",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_chart_leaf_resource_v1",
            "presentation_id": self.presentation_id,
            "orientation": self.orientation,
            "goal_pair": list(self.goal_pair),
            "active_columns": list(self.active_columns),
            "resource_ids": list(self.resource_ids),
            "source_context_id": self.source_context_id,
            "effect": self.effect,
            "tensor_endpoint": False,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "leaf_id": self.leaf_id}


@dataclass(frozen=True, slots=True)
class ChartResourceContext:
    chart_item_id: str
    leaves: tuple[ChartLeafResource, ...]
    remaining_resource_ids: tuple[str, ...]
    used_resource_ids: tuple[str, ...]
    transaction_status: str
    resource_context_id: str

    def __post_init__(self) -> None:
        leaves = tuple(sorted(self.leaves, key=lambda row: (
            row.presentation_id, row.orientation, row.leaf_id,
        )))
        all_resources = tuple(sorted(set(
            resource for leaf in leaves for resource in leaf.resource_ids
        )))
        resource_occurrences = tuple(
            resource for leaf in leaves for resource in leaf.resource_ids
        )
        _canonical_ids(self.remaining_resource_ids, stable_only=False,
                       label="remaining chart resources")
        _canonical_ids(self.used_resource_ids, stable_only=False,
                       label="used chart resources")
        _require(
            valid_id(self.chart_item_id) and bool(leaves) and self.leaves == leaves
            and len({row.leaf_id for row in leaves}) == len(leaves)
            and len(resource_occurrences) == len(all_resources)
            and not (set(self.remaining_resource_ids)
                     & set(self.used_resource_ids))
            and tuple(sorted(self.remaining_resource_ids + self.used_resource_ids))
            == all_resources
            and self.transaction_status in {"available", "committed", "blocked"}
            and (
                self.transaction_status not in {"available", "blocked"}
                or (self.remaining_resource_ids == all_resources
                    and not self.used_resource_ids)
            )
            and (
                self.transaction_status != "committed"
                or (not self.remaining_resource_ids
                    and self.used_resource_ids == all_resources)
            )
            and valid_id(self.resource_context_id)
            and self.resource_context_id == stable_digest(self._payload()),
            "chart resource transaction is not available, blocked, or committed exactly once",
        )

    @classmethod
    def create(cls, **values: object) -> "ChartResourceContext":
        return _create_record(cls, "resource_context_id", (
            "chart_item_id", "leaves", "remaining_resource_ids",
            "used_resource_ids", "transaction_status",
        ), values)

    @property
    def resource_ids(self) -> tuple[str, ...]:
        return tuple(sorted(set(
            resource for leaf in self.leaves for resource in leaf.resource_ids
        )))

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_chart_resource_context_v1",
            "chart_item_id": self.chart_item_id,
            "leaves": [row.to_data() for row in self.leaves],
            "remaining_resource_ids": list(self.remaining_resource_ids),
            "used_resource_ids": list(self.used_resource_ids),
            "transaction_status": self.transaction_status,
        }

    def to_data(self) -> dict[str, object]:
        return {
            **self._payload(), "resource_ids": list(self.resource_ids),
            "resource_context_id": self.resource_context_id,
        }


@dataclass(frozen=True, slots=True)
class SuffixOperandRow:
    """One exact consumer/chart operand row before pair composition."""

    operation_id: str
    operand_kind: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    distinguished_required_class_id: str
    orientation: int
    chart_resources: ChartResourceContext | None
    provenance_ids: tuple[str, ...]
    row_id: str

    def __post_init__(self) -> None:
        required = _canonical_witnesses(self.required_terms)
        produced = _canonical_witnesses(self.produced_terms)
        _canonical_ids(self.provenance_ids)
        _require(
            valid_id(self.operation_id)
            and self.operand_kind in {"R1_consumer", "X_chart", "R1_inverse"}
            and required == self.required_terms and produced == self.produced_terms
            and term_sum(required) == term_sum(produced)
            and valid_id(self.distinguished_required_class_id)
            and self.distinguished_required_class_id
            in {full_witness_class_id(row) for row in required}
            and self.orientation in {-1, 1}
            and (
                self.operand_kind == "X_chart"
                and len(required) == 1
                and type(self.chart_resources) is ChartResourceContext
                and self.chart_resources.transaction_status == "available"
                or self.operand_kind != "X_chart" and self.chart_resources is None
            )
            and valid_id(self.row_id)
            and self.row_id == stable_digest(self._payload()),
            "suffix operand lost an exact side, distinguished input, or resource type",
        )

    @classmethod
    def create(cls, **values: object) -> "SuffixOperandRow":
        return _create_record(cls, "row_id", (
            "operation_id", "operand_kind", "required_terms", "produced_terms",
            "distinguished_required_class_id", "orientation",
            "chart_resources", "provenance_ids",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_suffix_operand_row_v1",
            "operation_id": self.operation_id,
            "operand_kind": self.operand_kind,
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "distinguished_required_class_id": self.distinguished_required_class_id,
            "orientation": self.orientation,
            "chart_resources": (
                None if self.chart_resources is None
                else self.chart_resources.to_data()
            ),
            "provenance_ids": list(self.provenance_ids),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "row_id": self.row_id}


@dataclass(frozen=True, slots=True)
class PairCell:
    """One descriptive cell of the complete 3-by-4 dependency matrix."""

    consumer_row_id: str
    chart_row_id: str
    shared_prerequisite_counts: tuple[tuple[str, int], ...]
    chart_feeds_consumer_counts: tuple[tuple[str, int], ...]
    consumer_feeds_chart_counts: tuple[tuple[str, int], ...]
    forced_order: str
    shared_unique_input_class_ids: tuple[str, ...]
    collision_columns: tuple[int, ...]
    repair_facing_witness_ids: tuple[str, ...]
    resource_interaction: str
    baseline_r_then_x_missing: tuple[TermWitness, ...]
    baseline_x_then_r_missing: tuple[TermWitness, ...]
    pair_id: str

    def __post_init__(self) -> None:
        for values, label in (
            (self.shared_prerequisite_counts, "shared prerequisites"),
            (self.chart_feeds_consumer_counts, "chart-to-consumer feed"),
            (self.consumer_feeds_chart_counts, "consumer-to-chart feed"),
        ):
            _canonical_counter(values, label=label)
        _canonical_ids(self.shared_unique_input_class_ids)
        _canonical_ids(self.repair_facing_witness_ids)
        _canonical_witnesses(self.baseline_r_then_x_missing, allow_empty=True)
        _canonical_witnesses(self.baseline_x_then_r_missing, allow_empty=True)
        _require(
            valid_id(self.consumer_row_id) and valid_id(self.chart_row_id)
            and self.forced_order in {"none", "R_then_X", "X_then_R", "conflict"}
            and self.collision_columns == tuple(sorted(set(self.collision_columns)))
            and all(type(column) is int and 0 <= column < 91_125
                    for column in self.collision_columns)
            and self.resource_interaction in {"chart_only", "disjoint", "conflict"}
            and valid_id(self.pair_id)
            and self.pair_id == stable_digest(self._payload()),
            "pair dependency cell is malformed",
        )

    @classmethod
    def create(cls, **values: object) -> "PairCell":
        return _create_record(cls, "pair_id", (
            "consumer_row_id", "chart_row_id", "shared_prerequisite_counts",
            "chart_feeds_consumer_counts", "consumer_feeds_chart_counts",
            "forced_order", "shared_unique_input_class_ids",
            "collision_columns", "repair_facing_witness_ids",
            "resource_interaction", "baseline_r_then_x_missing",
            "baseline_x_then_r_missing",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_pair_cell_v1",
            "consumer_row_id": self.consumer_row_id,
            "chart_row_id": self.chart_row_id,
            "shared_prerequisite_counts": [list(row) for row in self.shared_prerequisite_counts],
            "chart_feeds_consumer_counts": [list(row) for row in self.chart_feeds_consumer_counts],
            "consumer_feeds_chart_counts": [list(row) for row in self.consumer_feeds_chart_counts],
            "forced_order": self.forced_order,
            "shared_unique_input_class_ids": list(self.shared_unique_input_class_ids),
            "collision_columns": list(self.collision_columns),
            "repair_facing_witness_ids": list(self.repair_facing_witness_ids),
            "resource_interaction": self.resource_interaction,
            "baseline_r_then_x_missing": [row.to_data() for row in self.baseline_r_then_x_missing],
            "baseline_x_then_r_missing": [row.to_data() for row in self.baseline_x_then_r_missing],
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "pair_id": self.pair_id}


@dataclass(frozen=True, slots=True)
class CancellationEndpoint:
    """One occurrence on a raw composed-operation side."""

    operation_id: str
    operation_role: str
    side: str
    ordinal: int
    witness: TermWitness
    endpoint_id: str

    def __post_init__(self) -> None:
        _require(
            valid_id(self.operation_id)
            and self.operation_role in {
                "consumer", "chart", "service", "entrance", "expansion",
                "repair",
            }
            and self.side in {"required", "produced"}
            and type(self.ordinal) is int and self.ordinal >= 0
            and type(self.witness) is TermWitness
            and valid_id(self.endpoint_id)
            and self.endpoint_id == stable_digest(self._payload()),
            "cancellation endpoint is malformed",
        )

    @classmethod
    def create(cls, **values: object) -> "CancellationEndpoint":
        return _create_record(cls, "endpoint_id", (
            "operation_id", "operation_role", "side", "ordinal", "witness",
        ), values)

    @property
    def equation_sign(self) -> int:
        return -1 if self.side == "required" else 1

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_cancellation_endpoint_v1",
            "operation_id": self.operation_id,
            "operation_role": self.operation_role,
            "side": self.side,
            "ordinal": self.ordinal,
            "witness": self.witness.to_data(),
            "witness_class_id": full_witness_class_id(self.witness),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "endpoint_id": self.endpoint_id}


@dataclass(frozen=True, slots=True)
class GaugeAdapter:
    """An explicit harmless redistribution of signs across three factors."""

    source_witness: TermWitness
    target_witness: TermWitness
    factor_signs: tuple[int, int, int]
    adapter_id: str

    def __post_init__(self) -> None:
        expected = tuple(
            tuple(sign * coefficient for coefficient in factor)
            for sign, factor in zip(
                self.factor_signs, self.source_witness.factors, strict=True,
            )
        )
        _require(
            type(self.source_witness) is TermWitness
            and type(self.target_witness) is TermWitness
            and type(self.factor_signs) is tuple and len(self.factor_signs) == 3
            and all(sign in {-1, 1} for sign in self.factor_signs)
            and self.factor_signs[0] * self.factor_signs[1]
            * self.factor_signs[2] == 1
            and self.source_witness.term_key == self.target_witness.term_key
            and self.source_witness != self.target_witness
            and expected == self.target_witness.factors
            and full_witness_class_id(self.source_witness)
            == full_witness_class_id(self.target_witness)
            and valid_id(self.adapter_id)
            and self.adapter_id == stable_digest(self._payload()),
            "gauge adapter does not preserve the literal rank-one tensor",
        )

    @classmethod
    def create(cls, **values: object) -> "GaugeAdapter":
        return _create_record(cls, "adapter_id", (
            "source_witness", "target_witness", "factor_signs",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_gauge_adapter_v1",
            "source_witness": self.source_witness.to_data(),
            "target_witness": self.target_witness.to_data(),
            "factor_signs": list(self.factor_signs),
            "direction": [
                self.source_witness.term_sha256,
                self.target_witness.term_sha256,
            ],
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "adapter_id": self.adapter_id}


@dataclass(frozen=True, slots=True)
class CancellationEdge:
    left_endpoint_id: str
    right_endpoint_id: str
    kind: str
    gauge_adapter: GaugeAdapter | None
    edge_id: str

    def __post_init__(self) -> None:
        _require(
            valid_id(self.left_endpoint_id) and valid_id(self.right_endpoint_id)
            and self.left_endpoint_id < self.right_endpoint_id
            and self.kind in {
                "internal_exact", "internal_gauge", "same_side_opposite",
            }
            and (
                self.kind == "internal_gauge"
                and type(self.gauge_adapter) is GaugeAdapter
                or self.kind != "internal_gauge" and self.gauge_adapter is None
            )
            and valid_id(self.edge_id)
            and self.edge_id == stable_digest(self._payload()),
            "cancellation edge is malformed or unoriented canonically",
        )

    @classmethod
    def create(cls, **values: object) -> "CancellationEdge":
        return _create_record(cls, "edge_id", (
            "left_endpoint_id", "right_endpoint_id", "kind", "gauge_adapter",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_cancellation_edge_v1",
            "left_endpoint_id": self.left_endpoint_id,
            "right_endpoint_id": self.right_endpoint_id,
            "kind": self.kind,
            "gauge_adapter": (
                None if self.gauge_adapter is None
                else self.gauge_adapter.to_data()
            ),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "edge_id": self.edge_id}


def maximum_legal_cancellation_pairings(
    endpoints: Sequence[CancellationEndpoint],
) -> tuple[tuple[tuple[str, str], ...], ...]:
    """Enumerate every maximum disjoint cancellation pairing.

    A producer-to-consumer seam is causal only across the two constituent
    operations.  An exact opposite pair is instead a zero contribution on one
    raw equation side; it remains legal within or across operations but must
    occupy one literal support column.  Endpoint IDs retain multiplicity.
    """

    rows = tuple(sorted(endpoints, key=lambda row: row.endpoint_id))
    _require(
        all(type(row) is CancellationEndpoint for row in rows)
        and len({row.endpoint_id for row in rows}) == len(rows),
        "cancellation pairing domain is malformed or duplicated",
    )
    candidates = []
    for left, right in combinations(rows, 2):
        if left.side != right.side:
            legal = (
                left.operation_id != right.operation_id
                and full_witness_class_id(left.witness)
                == full_witness_class_id(right.witness)
            )
        else:
            legal = (
                left.witness.column == right.witness.column
                and add_sparse(left.witness.entries, right.witness.entries) == ()
            )
        if legal:
            candidates.append(tuple(sorted((
                left.endpoint_id, right.endpoint_id,
            ))))
    candidate_pairs = tuple(sorted(set(candidates)))
    incident: dict[str, tuple[tuple[str, str], ...]] = {
        row.endpoint_id: tuple(
            pair for pair in candidate_pairs if row.endpoint_id in pair
        )
        for row in rows
    }

    @lru_cache(maxsize=None)
    def maximum_count(remaining: tuple[str, ...]) -> int:
        if not remaining:
            return 0
        pivot = remaining[0]
        remaining_set = set(remaining)
        best = maximum_count(remaining[1:])
        for pair in incident[pivot]:
            if set(pair) <= remaining_set:
                reduced = tuple(row for row in remaining if row not in pair)
                best = max(best, 1 + maximum_count(reduced))
        return best

    @lru_cache(maxsize=None)
    def enumerate_maximum(
        remaining: tuple[str, ...],
    ) -> tuple[tuple[tuple[str, str], ...], ...]:
        if not remaining:
            return ((),)
        target = maximum_count(remaining)
        pivot = remaining[0]
        remaining_set = set(remaining)
        output = []
        unmatched = remaining[1:]
        if maximum_count(unmatched) == target:
            output.extend(enumerate_maximum(unmatched))
        for pair in incident[pivot]:
            if set(pair) <= remaining_set:
                reduced = tuple(row for row in remaining if row not in pair)
                if 1 + maximum_count(reduced) != target:
                    continue
                output.extend(tuple(sorted((pair, *matching)))
                              for matching in enumerate_maximum(reduced))
        return tuple(sorted(set(output)))

    return enumerate_maximum(tuple(row.endpoint_id for row in rows))


def _owner_bindings(
    values: Sequence[tuple[str, tuple[str, ...]]], *, label: str,
) -> tuple[tuple[str, tuple[str, ...]], ...]:
    rows = tuple(values)
    _require(
        rows == tuple(sorted(rows))
        and len({endpoint for endpoint, _ in rows}) == len(rows)
        and all(
            valid_id(endpoint)
            and owners == tuple(sorted(set(owners))) and bool(owners)
            and all(type(owner) is str and bool(owner) for owner in owners)
            for endpoint, owners in rows
        ),
        f"{label} owner bindings are malformed",
    )
    return rows


@dataclass(frozen=True, slots=True)
class OwnerFlowComponent:
    """One connected cancellation component and its lawful owner image."""

    endpoint_ids: tuple[str, ...]
    input_owner_bindings: tuple[tuple[str, tuple[str, ...]], ...]
    output_owner_bindings: tuple[tuple[str, tuple[str, ...]], ...]
    component_id: str

    def __post_init__(self) -> None:
        _canonical_ids(self.endpoint_ids, allow_empty=False)
        inputs = _owner_bindings(self.input_owner_bindings, label="input")
        outputs = _owner_bindings(self.output_owner_bindings, label="output")
        reachable = tuple(sorted(set(
            owner for _endpoint, owners in inputs for owner in owners
        )))
        _require(
            set(endpoint for endpoint, _ in inputs + outputs)
            <= set(self.endpoint_ids)
            and not (set(endpoint for endpoint, _ in inputs)
                     & set(endpoint for endpoint, _ in outputs))
            and (
                not outputs
                or bool(inputs) and all(owners == reachable for _, owners in outputs)
            )
            and valid_id(self.component_id)
            and self.component_id == stable_digest(self._payload()),
            "owner component teleports or loses reachable owners",
        )

    @classmethod
    def create(cls, **values: object) -> "OwnerFlowComponent":
        return _create_record(cls, "component_id", (
            "endpoint_ids", "input_owner_bindings", "output_owner_bindings",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_owner_flow_component_v1",
            "endpoint_ids": list(self.endpoint_ids),
            "input_owner_bindings": [
                [endpoint, list(owners)]
                for endpoint, owners in self.input_owner_bindings
            ],
            "output_owner_bindings": [
                [endpoint, list(owners)]
                for endpoint, owners in self.output_owner_bindings
            ],
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "component_id": self.component_id}


def atomic_normal_form_id(
    pair_id: str, required_terms: Sequence[TermWitness],
    produced_terms: Sequence[TermWitness],
) -> str:
    """Bind one unique multiplicity-bearing external counter for a pair."""

    _require(valid_id(pair_id), "atomic normal form needs a valid pair ID")
    required = _canonical_witnesses(required_terms, allow_empty=True)
    produced = _canonical_witnesses(produced_terms, allow_empty=True)
    _require(term_sum(required) == term_sum(produced),
             "atomic external counter is not an exact equality")
    return stable_digest({
        "schema": "plan24_atomic_external_counter_v1",
        "pair_id": pair_id,
        "required_literal_counter": [list(row) for row in literal_witness_counter(required)],
        "produced_literal_counter": [list(row) for row in literal_witness_counter(produced)],
        "required_class_counter": [list(row) for row in witness_class_counter(required)],
        "produced_class_counter": [list(row) for row in witness_class_counter(produced)],
    })


@dataclass(frozen=True, slots=True)
class AtomicVariant:
    pair_id: str
    normal_form_id: str
    endpoints: tuple[CancellationEndpoint, ...]
    cancellation_edges: tuple[CancellationEdge, ...]
    external_required_endpoint_ids: tuple[str, ...]
    external_produced_endpoint_ids: tuple[str, ...]
    owner_components: tuple[OwnerFlowComponent, ...]
    resource_before: ChartResourceContext | None
    resource_after: ChartResourceContext | None
    pre_normalization_frontier: int
    reduced_live_weight: int
    status: str
    obstruction_reasons: tuple[str, ...]
    exact_729_replay: bool
    variant_id: str

    def __post_init__(self) -> None:
        endpoints = tuple(sorted(self.endpoints, key=lambda row: row.endpoint_id))
        edges = tuple(sorted(self.cancellation_edges, key=lambda row: row.edge_id))
        components = tuple(sorted(self.owner_components,
                                  key=lambda row: row.component_id))
        _require(
            len(set(self.external_required_endpoint_ids))
            == len(self.external_required_endpoint_ids)
            and len(set(self.external_produced_endpoint_ids))
            == len(self.external_produced_endpoint_ids)
            and all(valid_id(row) for row in (
                self.external_required_endpoint_ids
                + self.external_produced_endpoint_ids
            )),
            "external endpoint ledger is duplicated or malformed",
        )
        _canonical_ids(self.obstruction_reasons, stable_only=False,
                       label="atomic obstruction ledger")
        by_id = {row.endpoint_id: row for row in endpoints}
        paired_ids: list[str] = []
        semantic_edges = True
        for edge in edges:
            left = by_id.get(edge.left_endpoint_id)
            right = by_id.get(edge.right_endpoint_id)
            if left is None or right is None:
                semantic_edges = False
                continue
            paired_ids.extend((left.endpoint_id, right.endpoint_id))
            if edge.kind == "internal_exact":
                required = left if left.side == "required" else right
                produced = left if left.side == "produced" else right
                semantic_edges &= (
                    left.side != right.side
                    and left.operation_id != right.operation_id
                    and produced.witness == required.witness
                )
            elif edge.kind == "internal_gauge":
                adapter = edge.gauge_adapter
                required = left if left.side == "required" else right
                produced = left if left.side == "produced" else right
                semantic_edges &= (
                    left.side != right.side
                    and left.operation_id != right.operation_id
                    and adapter is not None
                    and adapter.source_witness == produced.witness
                    and adapter.target_witness == required.witness
                    and full_witness_class_id(left.witness)
                    == full_witness_class_id(right.witness)
                )
            else:
                semantic_edges &= (
                    left.side == right.side
                    and left.witness.column == right.witness.column
                    and add_sparse(left.witness.entries, right.witness.entries) == ()
                )
        external_required = tuple(
            by_id[row].witness for row in self.external_required_endpoint_ids
            if row in by_id
        )
        external_produced = tuple(
            by_id[row].witness for row in self.external_produced_endpoint_ids
            if row in by_id
        )
        required = _canonical_witnesses(external_required, allow_empty=True)
        produced = _canonical_witnesses(external_produced, allow_empty=True)
        all_ids = set(by_id)
        external_ids = (
            set(self.external_required_endpoint_ids)
            | set(self.external_produced_endpoint_ids)
        )
        output_owner_ids = tuple(
            endpoint for component in components
            for endpoint, _owners in component.output_owner_bindings
        )
        input_owner_ids = tuple(
            endpoint for component in components
            for endpoint, _owners in component.input_owner_bindings
        )
        coordinate_unique = (
            len({row.term_key for row in required}) == len(required)
            and len({row.column for row in required}) == len(required)
            and len({row.term_key for row in produced}) == len(produced)
            and len({row.column for row in produced}) == len(produced)
        )
        resource_transaction = (
            self.resource_before is not None and self.resource_after is not None
            and self.resource_before.chart_item_id == self.resource_after.chart_item_id
            and self.resource_before.leaves == self.resource_after.leaves
            and self.resource_before.resource_ids == self.resource_after.resource_ids
            and self.resource_before.transaction_status == "available"
            and self.resource_before.remaining_resource_ids
            == self.resource_before.resource_ids
            and not self.resource_before.used_resource_ids
            and self.resource_after.transaction_status == "committed"
            and not self.resource_after.remaining_resource_ids
            and self.resource_after.used_resource_ids
            == self.resource_before.resource_ids
        )
        maximum_pairings = maximum_legal_cancellation_pairings(endpoints)
        edge_pairing = tuple(sorted(
            (row.left_endpoint_id, row.right_endpoint_id) for row in edges
        ))
        adjacency = {row.endpoint_id: set() for row in endpoints}
        by_operation: dict[str, list[str]] = {}
        for endpoint in endpoints:
            by_operation.setdefault(endpoint.operation_id, []).append(
                endpoint.endpoint_id
            )
        for operation_endpoint_ids in by_operation.values():
            for endpoint_id in operation_endpoint_ids:
                adjacency[endpoint_id].update(
                    other for other in operation_endpoint_ids
                    if other != endpoint_id
                )
        for edge in edges:
            if edge.left_endpoint_id in adjacency and edge.right_endpoint_id in adjacency:
                adjacency[edge.left_endpoint_id].add(edge.right_endpoint_id)
                adjacency[edge.right_endpoint_id].add(edge.left_endpoint_id)
        expected_components: set[frozenset[str]] = set()
        unseen = set(adjacency)
        while unseen:
            stack = [min(unseen)]
            members: set[str] = set()
            while stack:
                current = stack.pop()
                if current in members:
                    continue
                members.add(current)
                stack.extend(adjacency[current] - members)
            unseen -= members
            expected_components.add(frozenset(members))
        actual_components = {
            frozenset(row.endpoint_ids) for row in components
        }
        _require(
            valid_id(self.pair_id) and valid_id(self.normal_form_id)
            and self.endpoints == endpoints
            and len(by_id) == len(endpoints)
            and self.cancellation_edges == edges
            and len({row.edge_id for row in edges}) == len(edges)
            and len(paired_ids) == len(set(paired_ids)) and semantic_edges
            and edge_pairing in maximum_pairings
            and external_ids.isdisjoint(paired_ids)
            and external_ids | set(paired_ids) == all_ids
            and all(by_id[row].side == "required"
                    for row in self.external_required_endpoint_ids)
            and all(by_id[row].side == "produced"
                    for row in self.external_produced_endpoint_ids)
            and required == external_required and produced == external_produced
            and term_sum(required) == term_sum(produced)
            and self.normal_form_id
            == atomic_normal_form_id(self.pair_id, required, produced)
            and self.owner_components == components
            and len({row.component_id for row in components}) == len(components)
            and all(set(row.endpoint_ids) <= all_ids for row in components)
            and actual_components == expected_components
            and set(input_owner_ids) == set(self.external_required_endpoint_ids)
            and set(output_owner_ids) <= set(self.external_produced_endpoint_ids)
            and resource_transaction
            and type(self.pre_normalization_frontier) is int
            and type(self.reduced_live_weight) is int
            and self.pre_normalization_frontier >= self.reduced_live_weight >= 0
            and self.status in {"abstract", "executable", "obstructed"}
            and type(self.exact_729_replay) is bool and self.exact_729_replay
            and (
                self.status != "executable"
                or bool(required) and bool(produced) and coordinate_unique
                and not self.obstruction_reasons
                and set(output_owner_ids) == set(self.external_produced_endpoint_ids)
            )
            and (
                set(output_owner_ids) == set(self.external_produced_endpoint_ids)
                or self.status == "obstructed"
                and "ownerless_external_output_component"
                in self.obstruction_reasons
            )
            and (self.status != "obstructed" or bool(self.obstruction_reasons))
            and valid_id(self.variant_id)
            and self.variant_id == stable_digest(self._payload()),
            "atomic variant loses an endpoint, multiplicity, owner component, or resource effect",
        )

    @classmethod
    def create(cls, **values: object) -> "AtomicVariant":
        return _create_record(cls, "variant_id", (
            "pair_id", "normal_form_id", "endpoints", "cancellation_edges",
            "external_required_endpoint_ids", "external_produced_endpoint_ids",
            "owner_components", "resource_before", "resource_after",
            "pre_normalization_frontier", "reduced_live_weight", "status",
            "obstruction_reasons", "exact_729_replay",
        ), values)

    @property
    def external_required_terms(self) -> tuple[TermWitness, ...]:
        by_id = {row.endpoint_id: row for row in self.endpoints}
        return tuple(by_id[row].witness for row in self.external_required_endpoint_ids)

    @property
    def external_produced_terms(self) -> tuple[TermWitness, ...]:
        by_id = {row.endpoint_id: row for row in self.endpoints}
        return tuple(by_id[row].witness for row in self.external_produced_endpoint_ids)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_atomic_variant_v1",
            "pair_id": self.pair_id,
            "normal_form_id": self.normal_form_id,
            "endpoints": [row.to_data() for row in self.endpoints],
            "cancellation_edges": [row.to_data() for row in self.cancellation_edges],
            "external_required_endpoint_ids": list(self.external_required_endpoint_ids),
            "external_produced_endpoint_ids": list(self.external_produced_endpoint_ids),
            "owner_components": [row.to_data() for row in self.owner_components],
            "resource_before": (
                None if self.resource_before is None else self.resource_before.to_data()
            ),
            "resource_after": (
                None if self.resource_after is None else self.resource_after.to_data()
            ),
            "pre_normalization_frontier": self.pre_normalization_frontier,
            "reduced_live_weight": self.reduced_live_weight,
            "status": self.status,
            "obstruction_reasons": list(self.obstruction_reasons),
            "exact_729_replay": self.exact_729_replay,
        }

    def to_data(self) -> dict[str, object]:
        return {
            **self._payload(),
            "external_required_terms": [
                row.to_data() for row in self.external_required_terms
            ],
            "external_produced_terms": [
                row.to_data() for row in self.external_produced_terms
            ],
            "variant_id": self.variant_id,
        }


@dataclass(frozen=True, slots=True)
class AtomicPairSlot:
    pair_id: str
    consumer_row_id: str
    chart_row_id: str
    raw_required_terms: tuple[TermWitness, ...]
    raw_produced_terms: tuple[TermWitness, ...]
    external_required_terms: tuple[TermWitness, ...]
    external_produced_terms: tuple[TermWitness, ...]
    normal_form_id: str
    variants: tuple[AtomicVariant, ...]
    slot_id: str

    def __post_init__(self) -> None:
        raw_required = _canonical_witnesses(self.raw_required_terms)
        raw_produced = _canonical_witnesses(self.raw_produced_terms)
        external_required = _canonical_witnesses(
            self.external_required_terms, allow_empty=True,
        )
        external_produced = _canonical_witnesses(
            self.external_produced_terms, allow_empty=True,
        )
        variants = tuple(sorted(self.variants, key=lambda row: row.variant_id))
        raw_required_from_variants = tuple(
            row.witness for row in variants[0].endpoints
            if row.side == "required"
        ) if variants else ()
        raw_produced_from_variants = tuple(
            row.witness for row in variants[0].endpoints
            if row.side == "produced"
        ) if variants else ()
        raw_required_from_variants = tuple(sorted(
            raw_required_from_variants, key=lambda row: (
                row.term_key, full_witness_class_id(row), row.term_sha256,
            ),
        ))
        raw_produced_from_variants = tuple(sorted(
            raw_produced_from_variants, key=lambda row: (
                row.term_key, full_witness_class_id(row), row.term_sha256,
            ),
        ))
        expected_pairings = (
            maximum_legal_cancellation_pairings(variants[0].endpoints)
            if variants else ()
        )
        actual_pairings = tuple(sorted(
            tuple(sorted(
                (edge.left_endpoint_id, edge.right_endpoint_id)
                for edge in variant.cancellation_edges
            ))
            for variant in variants
        ))
        _require(
            valid_id(self.pair_id) and valid_id(self.consumer_row_id)
            and valid_id(self.chart_row_id)
            and term_sum(raw_required) == term_sum(raw_produced)
            and term_sum(external_required) == term_sum(external_produced)
            and self.normal_form_id == atomic_normal_form_id(
                self.pair_id, external_required, external_produced,
            )
            and bool(variants) and self.variants == variants
            and len({row.variant_id for row in variants}) == len(variants)
            and actual_pairings == expected_pairings
            and raw_required_from_variants == raw_required
            and raw_produced_from_variants == raw_produced
            and all(row.endpoints == variants[0].endpoints for row in variants)
            and all(
                row.pair_id == self.pair_id
                and row.normal_form_id == self.normal_form_id
                and row.external_required_terms == external_required
                and row.external_produced_terms == external_produced
                for row in variants
            )
            and valid_id(self.slot_id)
            and self.slot_id == stable_digest(self._payload()),
            "atomic pair slot changed its unique external counter or variant ledger",
        )

    @classmethod
    def create(cls, **values: object) -> "AtomicPairSlot":
        return _create_record(cls, "slot_id", (
            "pair_id", "consumer_row_id", "chart_row_id",
            "raw_required_terms", "raw_produced_terms",
            "external_required_terms", "external_produced_terms",
            "normal_form_id", "variants",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_atomic_pair_slot_v1",
            "pair_id": self.pair_id,
            "consumer_row_id": self.consumer_row_id,
            "chart_row_id": self.chart_row_id,
            "raw_required_terms": [row.to_data() for row in self.raw_required_terms],
            "raw_produced_terms": [row.to_data() for row in self.raw_produced_terms],
            "external_required_terms": [row.to_data() for row in self.external_required_terms],
            "external_produced_terms": [row.to_data() for row in self.external_produced_terms],
            "normal_form_id": self.normal_form_id,
            "variants": [row.to_data() for row in self.variants],
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "slot_id": self.slot_id}


@dataclass(frozen=True, slots=True)
class CausalStep:
    operation_id: str
    step_role: str
    status: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    missing_terms: tuple[TermWitness, ...]
    consumed_occurrence_ids: tuple[str, ...]
    produced_occurrence_ids: tuple[str, ...]
    gauge_adapter_ids: tuple[str, ...]
    resource_before: ChartResourceContext | None
    resource_after: ChartResourceContext | None
    before_state_id: str
    after_state_id: str | None
    pre_frontier_weight: int
    post_live_weight: int | None
    collision_columns: tuple[int, ...]
    step_id: str

    def __post_init__(self) -> None:
        required = _canonical_witnesses(self.required_terms)
        produced = _canonical_witnesses(self.produced_terms)
        missing = _canonical_witnesses(self.missing_terms, allow_empty=True)
        for rows, label in (
            (self.consumed_occurrence_ids, "consumed occurrence"),
            (self.produced_occurrence_ids, "produced occurrence"),
            (self.gauge_adapter_ids, "gauge adapter"),
        ):
            _canonical_ids(rows, label=label)
        required_counts = Counter(full_witness_class_id(row) for row in required)
        missing_counts = Counter(full_witness_class_id(row) for row in missing)
        chart_resource_valid = True
        if self.step_role == "X_chart":
            if self.resource_before is None:
                chart_resource_valid = False
            elif self.status == "applied":
                chart_resource_valid = (
                    self.resource_after is not None
                    and self.resource_before.chart_item_id
                    == self.resource_after.chart_item_id
                    and self.resource_before.leaves
                    == self.resource_after.leaves
                    and self.resource_before.resource_ids
                    == self.resource_after.resource_ids
                    and self.resource_before.remaining_resource_ids
                    == self.resource_before.resource_ids
                    and not self.resource_before.used_resource_ids
                    and not self.resource_after.remaining_resource_ids
                    and self.resource_after.used_resource_ids
                    == self.resource_after.resource_ids
                    and self.resource_before.transaction_status == "available"
                    and self.resource_after.transaction_status == "committed"
                )
            else:
                chart_resource_valid = self.resource_after is None
        else:
            chart_resource_valid = (
                self.resource_before is None and self.resource_after is None
            )
        _require(
            valid_id(self.operation_id)
            and self.step_role in {"R1_consumer", "X_chart"}
            and self.status in {"applied", "blocked", "not_reached"}
            and term_sum(required) == term_sum(produced)
            and all(missing_counts[key] <= required_counts[key]
                    for key in missing_counts)
            and valid_id(self.before_state_id)
            and (self.after_state_id is None or valid_id(self.after_state_id))
            and type(self.pre_frontier_weight) is int
            and self.pre_frontier_weight >= 0
            and (
                self.post_live_weight is None
                or type(self.post_live_weight) is int
                and 0 <= self.post_live_weight <= self.pre_frontier_weight
            )
            and self.collision_columns == tuple(sorted(set(self.collision_columns)))
            and all(type(row) is int and 0 <= row < 91_125
                    for row in self.collision_columns)
            and chart_resource_valid
            and (
                self.status == "applied"
                and not missing and self.after_state_id is not None
                and self.post_live_weight is not None
                or self.status == "blocked"
                and self.after_state_id is None and self.post_live_weight is None
                or self.status == "not_reached"
                and self.after_state_id is None and self.post_live_weight is None
                and not self.consumed_occurrence_ids
                and not self.produced_occurrence_ids
            )
            and valid_id(self.step_id)
            and self.step_id == stable_digest(self._payload()),
            "causal step loses exact sides, failure position, or resource atomicity",
        )

    @classmethod
    def create(cls, **values: object) -> "CausalStep":
        return _create_record(cls, "step_id", (
            "operation_id", "step_role", "status", "required_terms",
            "produced_terms", "missing_terms", "consumed_occurrence_ids",
            "produced_occurrence_ids", "gauge_adapter_ids", "resource_before",
            "resource_after", "before_state_id", "after_state_id",
            "pre_frontier_weight", "post_live_weight", "collision_columns",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_causal_step_v1",
            "operation_id": self.operation_id,
            "step_role": self.step_role,
            "status": self.status,
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "missing_terms": [row.to_data() for row in self.missing_terms],
            "consumed_occurrence_ids": list(self.consumed_occurrence_ids),
            "produced_occurrence_ids": list(self.produced_occurrence_ids),
            "gauge_adapter_ids": list(self.gauge_adapter_ids),
            "resource_before": (
                None if self.resource_before is None else self.resource_before.to_data()
            ),
            "resource_after": (
                None if self.resource_after is None else self.resource_after.to_data()
            ),
            "before_state_id": self.before_state_id,
            "after_state_id": self.after_state_id,
            "pre_frontier_weight": self.pre_frontier_weight,
            "post_live_weight": self.post_live_weight,
            "collision_columns": list(self.collision_columns),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "step_id": self.step_id}


@dataclass(frozen=True, slots=True)
class OrderedCommonTrace:
    """One of the 24 arm-independent two-step causal presentations."""

    pair_id: str
    order: str
    starting_prerequisites: tuple[TermWitness, ...]
    steps: tuple[CausalStep, CausalStep]
    first_blocked_step: str | None
    raw_required_terms: tuple[TermWitness, ...]
    raw_produced_terms: tuple[TermWitness, ...]
    reduced_required_terms: tuple[TermWitness, ...]
    reduced_produced_terms: tuple[TermWitness, ...]
    cancellation_endpoints: tuple[CancellationEndpoint, ...]
    cancellation_edges: tuple[CancellationEdge, ...]
    resource_effect_ids: tuple[str, ...]
    complete_missing_terms: tuple[TermWitness, ...]
    intermediate_frontier: int
    classifications: tuple[str, ...]
    status: str
    trace_id: str

    def __post_init__(self) -> None:
        starting = _canonical_witnesses(self.starting_prerequisites)
        raw_required = _canonical_witnesses(self.raw_required_terms)
        raw_produced = _canonical_witnesses(self.raw_produced_terms)
        reduced_required = _canonical_witnesses(
            self.reduced_required_terms, allow_empty=True,
        )
        reduced_produced = _canonical_witnesses(
            self.reduced_produced_terms, allow_empty=True,
        )
        missing = _canonical_witnesses(self.complete_missing_terms,
                                       allow_empty=True)
        endpoints = tuple(sorted(self.cancellation_endpoints,
                                 key=lambda row: row.endpoint_id))
        edges = tuple(sorted(self.cancellation_edges, key=lambda row: row.edge_id))
        _canonical_ids(self.resource_effect_ids, stable_only=False,
                       label="resource effect ledger")
        _canonical_ids(self.classifications, stable_only=False,
                       label="trace classification ledger")
        expected_roles = (
            ("R1_consumer", "X_chart") if self.order == "R_then_X"
            else ("X_chart", "R1_consumer")
        )
        blocked = tuple(row for row in self.steps if row.status == "blocked")
        _require(
            valid_id(self.pair_id) and self.order in {"R_then_X", "X_then_R"}
            and tuple(row.step_role for row in self.steps) == expected_roles
            and term_sum(raw_required) == term_sum(raw_produced)
            and term_sum(reduced_required) == term_sum(reduced_produced)
            and self.cancellation_endpoints == endpoints
            and self.cancellation_edges == edges
            and type(self.intermediate_frontier) is int
            and self.intermediate_frontier >= 0
            and self.status in {"completed", "blocked", "obstructed"}
            and (
                self.status == "completed" and not blocked
                and all(row.status == "applied" for row in self.steps)
                and self.first_blocked_step is None and not missing
                or self.status in {"blocked", "obstructed"}
                and len(blocked) == 1
                and self.first_blocked_step == blocked[0].step_role
                and missing == blocked[0].missing_terms
                and all(
                    row.status == "not_reached"
                    for row in self.steps[self.steps.index(blocked[0]) + 1:]
                )
            )
            and valid_id(self.trace_id)
            and self.trace_id == stable_digest(self._payload()),
            "ordered common trace is incomplete or mislabels its first block",
        )

    @classmethod
    def create(cls, **values: object) -> "OrderedCommonTrace":
        return _create_record(cls, "trace_id", (
            "pair_id", "order", "starting_prerequisites", "steps",
            "first_blocked_step", "raw_required_terms", "raw_produced_terms",
            "reduced_required_terms", "reduced_produced_terms",
            "cancellation_endpoints", "cancellation_edges",
            "resource_effect_ids", "complete_missing_terms",
            "intermediate_frontier", "classifications", "status",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_ordered_common_trace_v1",
            "pair_id": self.pair_id,
            "order": self.order,
            "starting_prerequisites": [row.to_data() for row in self.starting_prerequisites],
            "steps": [row.to_data() for row in self.steps],
            "first_blocked_step": self.first_blocked_step,
            "raw_required_terms": [row.to_data() for row in self.raw_required_terms],
            "raw_produced_terms": [row.to_data() for row in self.raw_produced_terms],
            "reduced_required_terms": [row.to_data() for row in self.reduced_required_terms],
            "reduced_produced_terms": [row.to_data() for row in self.reduced_produced_terms],
            "cancellation_endpoints": [row.to_data() for row in self.cancellation_endpoints],
            "cancellation_edges": [row.to_data() for row in self.cancellation_edges],
            "resource_effect_ids": list(self.resource_effect_ids),
            "complete_missing_terms": [row.to_data() for row in self.complete_missing_terms],
            "intermediate_frontier": self.intermediate_frontier,
            "classifications": list(self.classifications),
            "status": self.status,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "trace_id": self.trace_id}


@dataclass(frozen=True, slots=True)
class CooutputFate:
    occurrence_id: str
    stage_roles: tuple[str, ...]
    terminal_disposition: str
    fate_id: str

    def __post_init__(self) -> None:
        valid_stage_roles = {
            "available_companion", "consumed_input", "catalyst",
            "internal_cancellation_partner", "transient_collision",
            "owner_resource_obstruction", "untouched",
        }
        _require(
            valid_id(self.occurrence_id) and bool(self.stage_roles)
            and len(set(self.stage_roles)) == len(self.stage_roles)
            and set(self.stage_roles) <= valid_stage_roles
            and self.terminal_disposition in {
                "survives", "consumed", "canceled", "blocks",
            }
            and valid_id(self.fate_id)
            and self.fate_id == stable_digest(self._payload()),
            "cooutput fate lost its staged mechanism or terminal disposition",
        )

    @classmethod
    def create(cls, **values: object) -> "CooutputFate":
        return _create_record(cls, "fate_id", (
            "occurrence_id", "stage_roles", "terminal_disposition",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_cooutput_fate_v1",
            "occurrence_id": self.occurrence_id,
            "stage_roles": list(self.stage_roles),
            "terminal_disposition": self.terminal_disposition,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "fate_id": self.fate_id}


@dataclass(frozen=True, slots=True)
class PairModeAttempt:
    """One arm-level lift of an ordered trace or atomic pair slot."""

    pair_id: str
    arm_id: str
    prefix_admissibility_id: str
    mode: str
    before_state_id: str
    after_state_id: str | None
    formal_obligation_id: str
    common_trace_id: str | None
    atomic_slot_id: str | None
    atomic_variant_ids: tuple[str, ...]
    step_ids: tuple[str, ...]
    missing_terms: tuple[TermWitness, ...]
    extra_terms: tuple[TermWitness, ...]
    cancellation_edge_ids: tuple[str, ...]
    gauge_adapter_ids: tuple[str, ...]
    resource_before_id: str | None
    resource_after_id: str | None
    cooutput_fates: tuple[CooutputFate, ...]
    failed_stage: str | None
    collision_columns: tuple[int, ...]
    pre_frontier_weight: int
    reduced_live_weight: int
    status: str
    conditional_repair_ready: bool
    exact_729_replay: bool
    inverse_control: bool
    attempt_id: str

    def __post_init__(self) -> None:
        for rows, label in (
            (self.atomic_variant_ids, "atomic variant"),
            (self.cancellation_edge_ids, "cancellation edge"),
            (self.gauge_adapter_ids, "gauge adapter"),
        ):
            _canonical_ids(rows, label=label)
        _require(all(valid_id(row) for row in self.step_ids),
                 "ordered step ledger is malformed")
        _canonical_witnesses(self.missing_terms, allow_empty=True)
        _canonical_witnesses(self.extra_terms, allow_empty=True)
        fates = tuple(sorted(self.cooutput_fates, key=lambda row: row.fate_id))
        _require(
            all(valid_id(row) for row in (
                self.pair_id, self.arm_id, self.before_state_id,
                self.formal_obligation_id, self.prefix_admissibility_id,
            ))
            and (self.after_state_id is None or valid_id(self.after_state_id))
            and self.mode in MODE_NAMES
            and (
                self.mode == "atomic"
                and self.common_trace_id is None
                and valid_id(self.atomic_slot_id)
                and bool(self.atomic_variant_ids)
                or self.mode != "atomic"
                and valid_id(self.common_trace_id)
                and self.atomic_slot_id is None and not self.atomic_variant_ids
            )
            and (self.resource_before_id is None
                 or valid_id(self.resource_before_id))
            and (self.resource_after_id is None
                 or valid_id(self.resource_after_id))
            and self.cooutput_fates == fates
            and len({row.occurrence_id for row in fates}) == len(fates)
            and self.collision_columns == tuple(sorted(set(self.collision_columns)))
            and all(type(row) is int and 0 <= row < 91_125
                    for row in self.collision_columns)
            and type(self.pre_frontier_weight) is int
            and type(self.reduced_live_weight) is int
            and self.pre_frontier_weight >= self.reduced_live_weight >= 0
            and self.status in {
                "conditional_suffix", "blocked", "context_obstruction",
            }
            and type(self.conditional_repair_ready) is bool
            and type(self.exact_729_replay) is bool
            and type(self.inverse_control) is bool
            and (
                self.status == "conditional_suffix"
                and self.after_state_id is not None
                and self.failed_stage is None and not self.missing_terms
                and self.conditional_repair_ready and self.exact_729_replay
                or self.status != "conditional_suffix"
                and self.after_state_id is None
                and type(self.failed_stage) is str and bool(self.failed_stage)
                and not self.conditional_repair_ready
            )
            and valid_id(self.attempt_id)
            and self.attempt_id == stable_digest(self._payload()),
            "pair-mode arm attempt merges modes or loses its conditional status",
        )

    @classmethod
    def create(cls, **values: object) -> "PairModeAttempt":
        return _create_record(cls, "attempt_id", (
            "pair_id", "arm_id", "prefix_admissibility_id", "mode",
            "before_state_id", "after_state_id",
            "formal_obligation_id", "common_trace_id", "atomic_slot_id",
            "atomic_variant_ids", "step_ids", "missing_terms", "extra_terms",
            "cancellation_edge_ids", "gauge_adapter_ids", "resource_before_id",
            "resource_after_id", "cooutput_fates", "failed_stage",
            "collision_columns", "pre_frontier_weight", "reduced_live_weight",
            "status", "conditional_repair_ready", "exact_729_replay",
            "inverse_control",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_pair_mode_attempt_v1",
            "pair_id": self.pair_id, "arm_id": self.arm_id, "mode": self.mode,
            "prefix_admissibility_id": self.prefix_admissibility_id,
            "before_state_id": self.before_state_id,
            "after_state_id": self.after_state_id,
            "formal_obligation_id": self.formal_obligation_id,
            "common_trace_id": self.common_trace_id,
            "atomic_slot_id": self.atomic_slot_id,
            "atomic_variant_ids": list(self.atomic_variant_ids),
            "step_ids": list(self.step_ids),
            "missing_terms": [row.to_data() for row in self.missing_terms],
            "extra_terms": [row.to_data() for row in self.extra_terms],
            "cancellation_edge_ids": list(self.cancellation_edge_ids),
            "gauge_adapter_ids": list(self.gauge_adapter_ids),
            "resource_before_id": self.resource_before_id,
            "resource_after_id": self.resource_after_id,
            "cooutput_fates": [row.to_data() for row in self.cooutput_fates],
            "failed_stage": self.failed_stage,
            "collision_columns": list(self.collision_columns),
            "pre_frontier_weight": self.pre_frontier_weight,
            "reduced_live_weight": self.reduced_live_weight,
            "status": self.status,
            "conditional_repair_ready": self.conditional_repair_ready,
            "exact_729_replay": self.exact_729_replay,
            "inverse_control": self.inverse_control,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "attempt_id": self.attempt_id}


@dataclass(frozen=True, slots=True)
class LegacyInverseRegression:
    contract_id: str
    cut_id: str
    chart_item_id: str
    consumer_operation_id: str
    failed_stage: str
    reason: str
    cooutput_occurrence_ids: tuple[str, ...]
    regression_id: str

    def __post_init__(self) -> None:
        _canonical_ids(self.cooutput_occurrence_ids)
        _require(
            all(valid_id(row) for row in (
                self.contract_id, self.cut_id, self.chart_item_id,
                self.consumer_operation_id,
            ))
            and self.failed_stage == "X_chart"
            and self.reason == "required_exact_source_absent"
            and valid_id(self.regression_id)
            and self.regression_id == stable_digest(self._payload()),
            "legacy inverse regression no longer binds the Plan-23 loss of X+",
        )

    @classmethod
    def create(cls, **values: object) -> "LegacyInverseRegression":
        return _create_record(cls, "regression_id", (
            "contract_id", "cut_id", "chart_item_id", "consumer_operation_id",
            "failed_stage", "reason", "cooutput_occurrence_ids",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_legacy_inverse_regression_v1",
            "contract_id": self.contract_id, "cut_id": self.cut_id,
            "chart_item_id": self.chart_item_id,
            "consumer_operation_id": self.consumer_operation_id,
            "failed_stage": self.failed_stage, "reason": self.reason,
            "cooutput_occurrence_ids": list(self.cooutput_occurrence_ids),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "regression_id": self.regression_id}


@dataclass(frozen=True, slots=True)
class InverseControlDescriptor:
    arm_id: str
    chart_item_id: str
    consumer_operation_id: str
    mode: str
    expected_disposition: str
    legacy_regression_ids: tuple[str, ...]
    descriptor_id: str

    def __post_init__(self) -> None:
        _canonical_ids(self.legacy_regression_ids)
        _require(
            all(valid_id(row) for row in (
                self.arm_id, self.chart_item_id, self.consumer_operation_id,
            ))
            and self.mode in MODE_NAMES
            and self.expected_disposition in {
                "known_X_loss", "missing_second_X", "shared_input_defect",
            }
            and valid_id(self.descriptor_id)
            and self.descriptor_id == stable_digest(self._payload()),
            "inverse control is malformed or promoted beyond control status",
        )

    @classmethod
    def create(cls, **values: object) -> "InverseControlDescriptor":
        return _create_record(cls, "descriptor_id", (
            "arm_id", "chart_item_id", "consumer_operation_id", "mode",
            "expected_disposition", "legacy_regression_ids",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_inverse_control_descriptor_v1",
            "arm_id": self.arm_id, "chart_item_id": self.chart_item_id,
            "consumer_operation_id": self.consumer_operation_id,
            "mode": self.mode,
            "expected_disposition": self.expected_disposition,
            "legacy_regression_ids": list(self.legacy_regression_ids),
            "scientific_candidate": False,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "descriptor_id": self.descriptor_id}


@dataclass(frozen=True, slots=True)
class InverseControlReplay:
    """Observed arm-level replay of one expanded inverse control.

    The descriptor is only the frozen expectation.  This row binds the
    literal relative states, owner/resource ledgers, causal steps (or atomic
    slot), missing multiplicity, and the disposition actually observed.
    """

    descriptor_id: str
    expected_disposition: str
    observed_disposition: str
    attempt: PairModeAttempt
    before_state: RelativePostExpansionState
    seam_state: RelativePostExpansionState
    causal_steps: tuple[CausalStep, ...]
    failure_reason: str
    atomic_required_x_multiplicity: int | None
    exact_729_replay: bool
    replay_id: str

    def __post_init__(self) -> None:
        mapping = {
            "R_then_X": "known_X_loss",
            "X_then_R": "shared_input_defect",
            "atomic": "missing_second_X",
        }
        steps = tuple(self.causal_steps)
        ordered = self.attempt.mode != "atomic"
        expected_roles = (
            ("R1_consumer", "X_chart")
            if self.attempt.mode == "R_then_X"
            else ("X_chart", "R1_consumer")
        )
        _require(
            valid_id(self.descriptor_id)
            and self.expected_disposition == mapping[self.attempt.mode]
            and self.observed_disposition == self.expected_disposition
            and self.attempt.inverse_control is True
            and self.attempt.status == "blocked"
            and not self.attempt.conditional_repair_ready
            and self.attempt.after_state_id is None
            and len(self.attempt.missing_terms) == 1
            and self.before_state.arm_id == self.attempt.arm_id
            and self.seam_state.arm_id == self.attempt.arm_id
            and self.before_state.formal_obligation.obligation_id
            == self.attempt.formal_obligation_id
            and self.seam_state.formal_obligation.obligation_id
            == self.attempt.formal_obligation_id
            and self.before_state.conditional_tensor_entries
            == self.seam_state.conditional_tensor_entries
            and (
                ordered
                and self.atomic_required_x_multiplicity is None
                and len(steps) == 2
                and tuple(row.step_role for row in steps) == expected_roles
                and steps[0].status == "applied"
                and steps[1].status == "blocked"
                and set(self.attempt.step_ids)
                == {row.step_id for row in steps}
                and self.attempt.atomic_slot_id is None
                and not self.attempt.atomic_variant_ids
                or not ordered
                and self.atomic_required_x_multiplicity == 2
                and not steps and valid_id(self.attempt.atomic_slot_id)
                and bool(self.attempt.atomic_variant_ids)
                and not self.attempt.step_ids
            )
            and type(self.failure_reason) is str and bool(self.failure_reason)
            and self.exact_729_replay is True
            and self.attempt.exact_729_replay is True
            and valid_id(self.replay_id)
            and self.replay_id == stable_digest(self._payload()),
            "inverse control expectation was not established by literal replay",
        )

    @classmethod
    def create(cls, **values: object) -> "InverseControlReplay":
        return _create_record(cls, "replay_id", (
            "descriptor_id", "expected_disposition", "observed_disposition",
            "attempt", "before_state", "seam_state", "causal_steps",
            "failure_reason", "atomic_required_x_multiplicity",
            "exact_729_replay",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_inverse_control_replay_v1",
            "descriptor_id": self.descriptor_id,
            "expected_disposition": self.expected_disposition,
            "observed_disposition": self.observed_disposition,
            "attempt": self.attempt.to_data(),
            # Full relative-state serialization deliberately retains literal
            # witnesses, owners, resources, boundary, goals, and path identity.
            "before_state": self.before_state.to_data(),
            "seam_state": self.seam_state.to_data(),
            "causal_steps": [row.to_data() for row in self.causal_steps],
            "failure_reason": self.failure_reason,
            "missing_literal_counter": [
                list(row) for row in literal_witness_counter(
                    self.attempt.missing_terms
                )
            ],
            "atomic_required_x_multiplicity": (
                self.atomic_required_x_multiplicity
            ),
            "exact_729_replay": self.exact_729_replay,
            "inverse_control": True,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "replay_id": self.replay_id}


def _resource_ledger(values: Sequence[str], label: str) -> tuple[str, ...]:
    return _canonical_ids(values, stable_only=False, label=label)


@dataclass(frozen=True, slots=True)
class ResidualDemand:
    """One exact first-failure seam; missing witnesses are never live terms."""

    attempt_id: str
    pair_id: str
    mode: str
    arm_id: str
    failing_stage: str
    present_terms: tuple[TermWitness, ...]
    required_terms: tuple[TermWitness, ...]
    missing_terms: tuple[TermWitness, ...]
    extra_terms: tuple[TermWitness, ...]
    owner_bindings: tuple[tuple[str, tuple[str, ...]], ...]
    remaining_resource_ids: tuple[str, ...]
    used_resource_ids: tuple[str, ...]
    live_columns: tuple[int, ...]
    forbidden_columns: tuple[int, ...]
    protected_occurrence_ids: tuple[str, ...]
    boundary_entries: SparseEntries
    goal_pairs: tuple[tuple[int, int], ...]
    frontier_weight: int
    live_weight: int
    remaining_suffix_roles: tuple[str, ...]
    repair_required_terms: tuple[TermWitness, ...]
    context_obstruction_charges: tuple[str, ...]
    typed_context_id: str
    residual_id: str

    def __post_init__(self) -> None:
        present = _canonical_witnesses(self.present_terms, allow_empty=True)
        required = _canonical_witnesses(self.required_terms, allow_empty=True)
        missing = _canonical_witnesses(self.missing_terms, allow_empty=True)
        extra = _canonical_witnesses(self.extra_terms, allow_empty=True)
        repair = _canonical_witnesses(self.repair_required_terms, allow_empty=True)
        _owner_bindings(self.owner_bindings, label="residual")
        _resource_ledger(self.remaining_resource_ids, "remaining residual resources")
        _resource_ledger(self.used_resource_ids, "used residual resources")
        _canonical_ids(self.protected_occurrence_ids)
        _canonical_ids(self.context_obstruction_charges, stable_only=False,
                       label="context-obstruction ledger")
        canonical_sparse(self.boundary_entries, "residual boundary")
        _goal_pairs(self.goal_pairs)
        required_counts = Counter(full_witness_class_id(row) for row in required)
        missing_counts = Counter(full_witness_class_id(row) for row in missing)
        context_payload = {
            "schema": "plan24_typed_residual_context_v1",
            "pair_id": self.pair_id, "mode": self.mode, "arm_id": self.arm_id,
            "failing_stage": self.failing_stage,
            "owner_bindings": [
                [row, list(owners)] for row, owners in self.owner_bindings
            ],
            "remaining_resource_ids": list(self.remaining_resource_ids),
            "used_resource_ids": list(self.used_resource_ids),
            "forbidden_columns": list(self.forbidden_columns),
            "context_obstruction_charges": list(self.context_obstruction_charges),
        }
        _require(
            all(valid_id(row) for row in (
                self.attempt_id, self.pair_id, self.arm_id,
            ))
            and self.mode in MODE_NAMES
            and type(self.failing_stage) is str and bool(self.failing_stage)
            and all(missing_counts[key] <= required_counts[key]
                    for key in missing_counts)
            and not (set(self.remaining_resource_ids)
                     & set(self.used_resource_ids))
            and self.live_columns == tuple(sorted(set(self.live_columns)))
            and self.forbidden_columns == tuple(sorted(set(self.forbidden_columns)))
            and all(type(row) is int and 0 <= row < 91_125
                    for row in self.live_columns + self.forbidden_columns)
            and type(self.frontier_weight) is int
            and type(self.live_weight) is int
            and self.frontier_weight >= self.live_weight >= 0
            and all(type(row) is str and bool(row)
                    for row in self.remaining_suffix_roles)
            and len(set(self.remaining_suffix_roles))
            == len(self.remaining_suffix_roles)
            and (bool(missing) or bool(self.context_obstruction_charges))
            and valid_id(self.typed_context_id)
            and self.typed_context_id == stable_digest(context_payload)
            and valid_id(self.residual_id)
            and self.residual_id == stable_digest(self._payload()),
            "residual demand fabricates a witness or loses its typed obstruction",
        )

    @classmethod
    def create(cls, **values: object) -> "ResidualDemand":
        provisional = dict(values)
        provisional["typed_context_id"] = stable_digest({
            "schema": "plan24_typed_residual_context_v1",
            "pair_id": values["pair_id"], "mode": values["mode"],
            "arm_id": values["arm_id"], "failing_stage": values["failing_stage"],
            "owner_bindings": [
                [row, list(owners)]
                for row, owners in cast(
                    Sequence[tuple[str, tuple[str, ...]]], values["owner_bindings"]
                )
            ],
            "remaining_resource_ids": list(cast(Sequence[str], values["remaining_resource_ids"])),
            "used_resource_ids": list(cast(Sequence[str], values["used_resource_ids"])),
            "forbidden_columns": list(cast(Sequence[int], values["forbidden_columns"])),
            "context_obstruction_charges": list(cast(
                Sequence[str], values["context_obstruction_charges"],
            )),
        })
        return _create_record(cls, "residual_id", (
            "attempt_id", "pair_id", "mode", "arm_id", "failing_stage",
            "present_terms", "required_terms", "missing_terms", "extra_terms",
            "owner_bindings", "remaining_resource_ids", "used_resource_ids",
            "live_columns", "forbidden_columns", "protected_occurrence_ids",
            "boundary_entries", "goal_pairs", "frontier_weight", "live_weight",
            "remaining_suffix_roles", "repair_required_terms",
            "context_obstruction_charges", "typed_context_id",
        ), provisional)

    @property
    def literal_missing_counter(self) -> tuple[tuple[str, int], ...]:
        return literal_witness_counter(self.missing_terms)

    @property
    def gauge_missing_counter(self) -> tuple[tuple[str, int], ...]:
        return witness_class_counter(self.missing_terms)

    @property
    def zero_witness_context_obstruction(self) -> bool:
        return not self.missing_terms

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_residual_demand_v1",
            "attempt_id": self.attempt_id, "pair_id": self.pair_id,
            "mode": self.mode, "arm_id": self.arm_id,
            "failing_stage": self.failing_stage,
            "present_terms": [row.to_data() for row in self.present_terms],
            "required_terms": [row.to_data() for row in self.required_terms],
            "missing_terms": [row.to_data() for row in self.missing_terms],
            "extra_terms": [row.to_data() for row in self.extra_terms],
            "literal_missing_counter": [list(row) for row in self.literal_missing_counter],
            "gauge_missing_counter": [list(row) for row in self.gauge_missing_counter],
            "owner_bindings": [[row, list(owners)] for row, owners in self.owner_bindings],
            "remaining_resource_ids": list(self.remaining_resource_ids),
            "used_resource_ids": list(self.used_resource_ids),
            "live_columns": list(self.live_columns),
            "forbidden_columns": list(self.forbidden_columns),
            "protected_occurrence_ids": list(self.protected_occurrence_ids),
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pairs": [list(row) for row in self.goal_pairs],
            "frontier_weight": self.frontier_weight, "live_weight": self.live_weight,
            "remaining_suffix_roles": list(self.remaining_suffix_roles),
            "repair_required_terms": [row.to_data() for row in self.repair_required_terms],
            "context_obstruction_charges": list(self.context_obstruction_charges),
            "typed_context_id": self.typed_context_id,
        }

    def to_data(self) -> dict[str, object]:
        return {
            **self._payload(),
            "zero_witness_context_obstruction": self.zero_witness_context_obstruction,
            "residual_id": self.residual_id,
        }


@dataclass(frozen=True, slots=True)
class ScientificFrontierRow:
    residual_id: str
    interface_map_ids: tuple[str, ...]
    missing_count: int
    context_obstruction_charges: tuple[str, ...]
    provider_readiness: str
    frontier_peak: int
    dominates_residual_ids: tuple[str, ...]
    incomparable_residual_ids: tuple[str, ...]
    frontier_id: str

    def __post_init__(self) -> None:
        for rows, label in (
            (self.interface_map_ids, "interface map"),
            (self.dominates_residual_ids, "dominated residual"),
            (self.incomparable_residual_ids, "incomparable residual"),
        ):
            _canonical_ids(rows, label=label)
        _canonical_ids(self.context_obstruction_charges, stable_only=False,
                       label="frontier obstruction")
        _require(
            valid_id(self.residual_id)
            and type(self.missing_count) is int and self.missing_count >= 0
            and self.provider_readiness in {
                "source_ready", "context_blocked", "no_provider",
                "not_queried_zero_witness",
            }
            and type(self.frontier_peak) is int and self.frontier_peak >= 0
            and self.residual_id not in set(
                self.dominates_residual_ids + self.incomparable_residual_ids
            )
            and not (set(self.dominates_residual_ids)
                     & set(self.incomparable_residual_ids))
            and (
                self.missing_count != 0
                or self.provider_readiness == "not_queried_zero_witness"
            )
            and valid_id(self.frontier_id)
            and self.frontier_id == stable_digest(self._payload()),
            "scientific frontier row conflates incomparable contexts or providers",
        )

    @classmethod
    def create(cls, **values: object) -> "ScientificFrontierRow":
        return _create_record(cls, "frontier_id", (
            "residual_id", "interface_map_ids", "missing_count",
            "context_obstruction_charges", "provider_readiness",
            "frontier_peak", "dominates_residual_ids",
            "incomparable_residual_ids",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_scientific_frontier_row_v1",
            "residual_id": self.residual_id,
            "interface_map_ids": list(self.interface_map_ids),
            "missing_count": self.missing_count,
            "context_obstruction_charges": list(self.context_obstruction_charges),
            "provider_readiness": self.provider_readiness,
            "frontier_peak": self.frontier_peak,
            "dominates_residual_ids": list(self.dominates_residual_ids),
            "incomparable_residual_ids": list(self.incomparable_residual_ids),
            "co_minimal": True,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "frontier_id": self.frontier_id}


def _named_counts(
    values: Sequence[tuple[str, int]], *, label: str, positive: bool = False,
) -> tuple[tuple[str, int], ...]:
    rows = tuple(values)
    _require(
        rows == tuple(sorted(rows)) and len({name for name, _ in rows}) == len(rows)
        and all(type(name) is str and bool(name) and type(value) is int
                and value >= (1 if positive else 0) for name, value in rows),
        f"{label} is malformed",
    )
    return rows


@dataclass(frozen=True, slots=True)
class StaticExperimentManifest:
    upstream_ids: tuple[tuple[str, str], ...]
    structural_counts: tuple[tuple[str, int], ...]
    caps: tuple[tuple[str, int], ...]
    negative_control_ids: tuple[str, ...]
    manifest_id: str

    def __post_init__(self) -> None:
        _require(
            self.upstream_ids == tuple(sorted(self.upstream_ids))
            and len({name for name, _ in self.upstream_ids}) == len(self.upstream_ids)
            and all(type(name) is str and bool(name) and valid_id(value)
                    for name, value in self.upstream_ids),
            "static upstream binding is malformed",
        )
        _named_counts(self.structural_counts, label="structural counts")
        _named_counts(self.caps, label="caps", positive=True)
        _canonical_ids(self.negative_control_ids)
        _require(valid_id(self.manifest_id)
                 and self.manifest_id == stable_digest(self._payload()),
                 "static experiment manifest is stale")

    @classmethod
    def create(cls, **values: object) -> "StaticExperimentManifest":
        return _create_record(cls, "manifest_id", (
            "upstream_ids", "structural_counts", "caps", "negative_control_ids",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_static_experiment_manifest_v1",
            "upstream_ids": [list(row) for row in self.upstream_ids],
            "structural_counts": [list(row) for row in self.structural_counts],
            "caps": [list(row) for row in self.caps],
            "negative_control_ids": list(self.negative_control_ids),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "manifest_id": self.manifest_id}


@dataclass(frozen=True, slots=True)
class AtomicVariantManifest:
    static_manifest_id: str
    slot_ids: tuple[str, ...]
    normal_form_ids: tuple[str, ...]
    variant_ids: tuple[str, ...]
    manifest_id: str

    def __post_init__(self) -> None:
        _canonical_ids(self.slot_ids, allow_empty=False)
        _canonical_ids(self.normal_form_ids, allow_empty=False)
        _canonical_ids(self.variant_ids, allow_empty=False)
        _require(
            valid_id(self.static_manifest_id)
            and len(self.slot_ids) == len(self.normal_form_ids)
            and valid_id(self.manifest_id)
            and self.manifest_id == stable_digest(self._payload()),
            "atomic variant manifest is incomplete or stale",
        )

    @classmethod
    def create(cls, **values: object) -> "AtomicVariantManifest":
        return _create_record(cls, "manifest_id", (
            "static_manifest_id", "slot_ids", "normal_form_ids", "variant_ids",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_atomic_variant_manifest_v1",
            "static_manifest_id": self.static_manifest_id,
            "slot_ids": list(self.slot_ids),
            "normal_form_ids": list(self.normal_form_ids),
            "variant_ids": list(self.variant_ids),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "manifest_id": self.manifest_id}


@dataclass(frozen=True, slots=True)
class ServiceScheduleManifest:
    static_manifest_id: str
    atomic_variant_manifest_id: str
    residual_atlas_id: str
    ingress_atlas_id: str
    total_rows: int
    ordering_rule: str
    ordering_digest: str
    payload_digest: str
    seam_names: tuple[str, ...]
    manifest_id: str

    def __post_init__(self) -> None:
        _require(
            all(valid_id(row) for row in (
                self.static_manifest_id, self.atomic_variant_manifest_id,
                self.residual_atlas_id, self.ingress_atlas_id,
                self.ordering_digest, self.payload_digest,
            ))
            and type(self.total_rows) is int and self.total_rows >= 0
            and type(self.ordering_rule) is str and bool(self.ordering_rule)
            and self.seam_names == SERVICE_SEAMS
            and valid_id(self.manifest_id)
            and self.manifest_id == stable_digest(self._payload()),
            "service schedule manifest is not complete and ordinal-addressable",
        )

    @classmethod
    def create(cls, **values: object) -> "ServiceScheduleManifest":
        return _create_record(cls, "manifest_id", (
            "static_manifest_id", "atomic_variant_manifest_id",
            "residual_atlas_id", "ingress_atlas_id", "total_rows",
            "ordering_rule", "ordering_digest", "payload_digest", "seam_names",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_service_schedule_manifest_v1",
            "static_manifest_id": self.static_manifest_id,
            "atomic_variant_manifest_id": self.atomic_variant_manifest_id,
            "residual_atlas_id": self.residual_atlas_id,
            "ingress_atlas_id": self.ingress_atlas_id,
            "total_rows": self.total_rows, "ordering_rule": self.ordering_rule,
            "ordering_digest": self.ordering_digest,
            "payload_digest": self.payload_digest,
            "seam_names": list(self.seam_names),
            "materialized_schedule_required": False,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "manifest_id": self.manifest_id}


@dataclass(frozen=True, slots=True)
class ServiceScheduleRow:
    schedule_manifest_id: str
    ordinal: int
    residual_id: str
    pair_id: str
    arm_id: str
    mode: str
    atomic_variant_id: str | None
    seam: str
    service_id: str
    produced_gauge_choice_id: str
    row_id: str

    def __post_init__(self) -> None:
        _require(
            all(valid_id(row) for row in (
                self.schedule_manifest_id, self.residual_id, self.pair_id,
                self.arm_id, self.service_id, self.produced_gauge_choice_id,
            ))
            and type(self.ordinal) is int and self.ordinal >= 0
            and self.mode in MODE_NAMES
            and (self.atomic_variant_id is None
                 if self.mode != "atomic" else valid_id(self.atomic_variant_id))
            and self.seam in SERVICE_SEAMS
            and valid_id(self.row_id)
            and self.row_id == stable_digest(self._payload()),
            "service schedule row is malformed",
        )

    @classmethod
    def create(cls, **values: object) -> "ServiceScheduleRow":
        return _create_record(cls, "row_id", (
            "schedule_manifest_id", "ordinal", "residual_id", "pair_id",
            "arm_id", "mode", "atomic_variant_id", "seam", "service_id",
            "produced_gauge_choice_id",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_service_schedule_row_v1",
            "schedule_manifest_id": self.schedule_manifest_id,
            "ordinal": self.ordinal, "residual_id": self.residual_id,
            "pair_id": self.pair_id, "arm_id": self.arm_id,
            "mode": self.mode, "atomic_variant_id": self.atomic_variant_id,
            "seam": self.seam, "service_id": self.service_id,
            "produced_gauge_choice_id": self.produced_gauge_choice_id,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "row_id": self.row_id}


SERVICE_JOIN_STATUSES = frozenset({
    "conditional_suffix", "endpoint_absent", "multiplicity_short",
    "source_prerequisite_absent", "protected_context_conflict",
    "owner_resource_mismatch", "column_collision", "circular_dependency",
    "extra_output_obstruction", "suffix_replay_failure",
    "repair_replay_failure",
})


@dataclass(frozen=True, slots=True)
class ServiceJoin:
    schedule_row_id: str
    schedule_ordinal: int
    service_id: str
    seam: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    gauge_adapter_ids: tuple[str, ...]
    before_state_id: str
    after_state_id: str | None
    missing_terms: tuple[TermWitness, ...]
    extra_output_terms: tuple[TermWitness, ...]
    context_conflict_ids: tuple[str, ...]
    status: str
    circular: bool
    exact_729_replay: bool
    conditional_suffix_success: bool
    join_id: str

    def __post_init__(self) -> None:
        required = _canonical_witnesses(self.required_terms)
        produced = _canonical_witnesses(self.produced_terms)
        _canonical_witnesses(self.missing_terms, allow_empty=True)
        _canonical_witnesses(self.extra_output_terms, allow_empty=True)
        _canonical_ids(self.gauge_adapter_ids)
        _canonical_ids(self.context_conflict_ids)
        _require(
            valid_id(self.schedule_row_id) and valid_id(self.service_id)
            and type(self.schedule_ordinal) is int and self.schedule_ordinal >= 0
            and self.seam in SERVICE_SEAMS
            and term_sum(required) == term_sum(produced)
            and valid_id(self.before_state_id)
            and (self.after_state_id is None or valid_id(self.after_state_id))
            and self.status in SERVICE_JOIN_STATUSES
            and type(self.circular) is bool
            and type(self.exact_729_replay) is bool and self.exact_729_replay
            and type(self.conditional_suffix_success) is bool
            and (
                self.conditional_suffix_success
                == (self.status == "conditional_suffix")
            )
            and (
                not self.conditional_suffix_success
                or self.after_state_id is not None
                and not self.missing_terms and not self.circular
            )
            and valid_id(self.join_id)
            and self.join_id == stable_digest(self._payload()),
            "service join loses its complete sides, extras, or circularity status",
        )

    @classmethod
    def create(cls, **values: object) -> "ServiceJoin":
        return _create_record(cls, "join_id", (
            "schedule_row_id", "schedule_ordinal", "service_id", "seam",
            "required_terms", "produced_terms", "gauge_adapter_ids",
            "before_state_id", "after_state_id", "missing_terms",
            "extra_output_terms", "context_conflict_ids", "status", "circular",
            "exact_729_replay", "conditional_suffix_success",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_service_join_v1",
            "schedule_row_id": self.schedule_row_id,
            "schedule_ordinal": self.schedule_ordinal,
            "service_id": self.service_id, "seam": self.seam,
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "gauge_adapter_ids": list(self.gauge_adapter_ids),
            "before_state_id": self.before_state_id,
            "after_state_id": self.after_state_id,
            "missing_terms": [row.to_data() for row in self.missing_terms],
            "extra_output_terms": [row.to_data() for row in self.extra_output_terms],
            "context_conflict_ids": list(self.context_conflict_ids),
            "status": self.status, "circular": self.circular,
            "exact_729_replay": self.exact_729_replay,
            "conditional_suffix_success": self.conditional_suffix_success,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "join_id": self.join_id}


@dataclass(frozen=True, slots=True)
class InclusiveServiceCursor:
    cut_atlas_id: str
    contract_atlas_id: str
    ingress_atlas_id: str
    environment_id: str
    static_manifest_id: str
    atomic_variant_manifest_id: str
    service_schedule_manifest_id: str
    pair_id: str
    normal_form_id: str
    atomic_variant_id: str | None
    residual_id: str
    arm_id: str
    mode: str
    seam: str
    produced_gauge_choice_id: str
    total_schedule_rows: int
    ordering_digest: str
    payload_digest: str
    next_schedule_row_id: str
    next_service_id: str
    next_service_ordinal: int
    processed_count: int
    invocation_start_ordinal: int
    invocation_attempt_count: int
    processed_prefix_digest: str
    retained_result_ids: tuple[str, ...]
    retained_residual_ids: tuple[str, ...]
    maximum_attempts: int
    maximum_output_bytes: int
    serialized_output_bytes: int
    stop_reason: str
    cursor_id: str

    def __post_init__(self) -> None:
        required_ids = (
            self.cut_atlas_id, self.contract_atlas_id, self.ingress_atlas_id,
            self.environment_id, self.static_manifest_id,
            self.atomic_variant_manifest_id, self.service_schedule_manifest_id,
            self.pair_id, self.normal_form_id, self.residual_id, self.arm_id,
            self.produced_gauge_choice_id, self.ordering_digest,
            self.payload_digest, self.next_schedule_row_id,
            self.next_service_id, self.processed_prefix_digest,
        )
        _canonical_ids(self.retained_result_ids)
        _canonical_ids(self.retained_residual_ids)
        _require(
            all(valid_id(row) for row in required_ids)
            and (self.atomic_variant_id is None
                 if self.mode != "atomic" else valid_id(self.atomic_variant_id))
            and self.mode in MODE_NAMES and self.seam in SERVICE_SEAMS
            and type(self.total_schedule_rows) is int
            and 0 < self.total_schedule_rows
            and type(self.next_service_ordinal) is int
            and 0 <= self.next_service_ordinal < self.total_schedule_rows
            and self.processed_count == self.next_service_ordinal
            and type(self.invocation_start_ordinal) is int
            and 0 <= self.invocation_start_ordinal
            <= self.next_service_ordinal
            and type(self.invocation_attempt_count) is int
            and type(self.maximum_attempts) is int and self.maximum_attempts > 0
            and 0 <= self.invocation_attempt_count <= self.maximum_attempts
            and self.invocation_attempt_count
            == self.next_service_ordinal - self.invocation_start_ordinal
            and type(self.maximum_output_bytes) is int
            and self.maximum_output_bytes > 0
            and type(self.serialized_output_bytes) is int
            and 0 <= self.serialized_output_bytes <= self.maximum_output_bytes
            and self.stop_reason in {
                "attempt_cap", "output_byte_cap", "attempt_and_output_caps",
            }
            and (
                "attempt" not in self.stop_reason
                or self.invocation_attempt_count == self.maximum_attempts
            )
            and valid_id(self.cursor_id)
            and self.cursor_id == stable_digest(self._payload()),
            "service cursor is stale, exclusive, skipped, or outside its caps",
        )

    @classmethod
    def create(cls, **values: object) -> "InclusiveServiceCursor":
        return _create_record(cls, "cursor_id", (
            "cut_atlas_id", "contract_atlas_id", "ingress_atlas_id",
            "environment_id", "static_manifest_id", "atomic_variant_manifest_id",
            "service_schedule_manifest_id", "pair_id", "normal_form_id",
            "atomic_variant_id", "residual_id", "arm_id", "mode", "seam",
            "produced_gauge_choice_id", "total_schedule_rows",
            "ordering_digest", "payload_digest", "next_schedule_row_id",
            "next_service_id", "next_service_ordinal", "processed_count",
            "invocation_start_ordinal", "invocation_attempt_count",
            "processed_prefix_digest",
            "retained_result_ids", "retained_residual_ids", "maximum_attempts",
            "maximum_output_bytes", "serialized_output_bytes", "stop_reason",
        ), values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_inclusive_service_cursor_v1",
            "cut_atlas_id": self.cut_atlas_id,
            "contract_atlas_id": self.contract_atlas_id,
            "ingress_atlas_id": self.ingress_atlas_id,
            "environment_id": self.environment_id,
            "static_manifest_id": self.static_manifest_id,
            "atomic_variant_manifest_id": self.atomic_variant_manifest_id,
            "service_schedule_manifest_id": self.service_schedule_manifest_id,
            "pair_id": self.pair_id, "normal_form_id": self.normal_form_id,
            "atomic_variant_id": self.atomic_variant_id,
            "residual_id": self.residual_id, "arm_id": self.arm_id,
            "mode": self.mode, "seam": self.seam,
            "produced_gauge_choice_id": self.produced_gauge_choice_id,
            "total_schedule_rows": self.total_schedule_rows,
            "ordering_digest": self.ordering_digest,
            "payload_digest": self.payload_digest,
            "next_schedule_row_id": self.next_schedule_row_id,
            "next_service_id": self.next_service_id,
            "next_service_ordinal": self.next_service_ordinal,
            "processed_count": self.processed_count,
            "invocation_start_ordinal": self.invocation_start_ordinal,
            "invocation_attempt_count": self.invocation_attempt_count,
            "processed_prefix_digest": self.processed_prefix_digest,
            "retained_result_ids": list(self.retained_result_ids),
            "retained_residual_ids": list(self.retained_residual_ids),
            "maximum_attempts": self.maximum_attempts,
            "maximum_output_bytes": self.maximum_output_bytes,
            "serialized_output_bytes": self.serialized_output_bytes,
            "stop_reason": self.stop_reason,
            "inclusive_first_unvisited": True,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "cursor_id": self.cursor_id}


# Compatibility spelling for producer code which uses the shorter plan term.
ServiceCursor = InclusiveServiceCursor


__all__ = [
    "AtomicPairSlot", "AtomicVariant", "AtomicVariantManifest",
    "CancellationEdge", "CancellationEndpoint", "CausalStep",
    "ChartLeafResource", "ChartResourceContext", "CooutputFate",
    "FormalObligation", "GaugeAdapter", "InclusiveServiceCursor",
    "InverseControlDescriptor", "InverseControlReplay",
    "LegacyInverseRegression", "MODE_NAMES",
    "OCCURRENCE_ORIGINS", "OrderedCommonTrace", "OwnerFlowComponent",
    "PLAN24_SCHEMA_VERSION", "PairCell", "PairModeAttempt",
    "Plan24RecordError", "PrefixAdmissibility", "RelativeOccurrence",
    "RelativePostExpansionState",
    "ResidualDemand", "SERVICE_JOIN_STATUSES", "SERVICE_SEAMS",
    "ScientificFrontierRow", "ServiceCursor", "ServiceJoin",
    "ServiceScheduleManifest", "ServiceScheduleRow", "StaticExperimentManifest",
    "SuffixOperandRow", "atomic_normal_form_id", "canonical_sparse",
    "literal_witness_counter", "maximum_legal_cancellation_pairings",
    "valid_id", "witness_class_counter",
]
