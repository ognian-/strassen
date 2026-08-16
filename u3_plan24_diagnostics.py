#!/usr/bin/env python3
"""Exact Phase-1/2 diagnostics for Plan 24.

This module is deliberately observational.  It reconstructs the seven arm
interfaces, binds the inherited star equalities, independently rebuilds the
seven-potential cocycle, and compares the three direct parse modes.  Any
parse ambiguity is emitted as a zero-difference comparison and is never fed
back into the grammar.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import combinations
from typing import Any, Iterable, Mapping, Sequence, TypeVar, cast

from plan14_records import SparseEntries, add_sparse, negate_sparse
from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from plan24_fixture_data import (
    PROTECTED_ANCHOR_COLUMNS,
    PROTECTED_M_COLUMN,
)
from u3_branch import stable_digest


EXPECTED_ARM_AUDITS = 7
EXPECTED_STAR_EQUALITIES = 21
EXPECTED_COCYCLE_IDENTITIES = 35
EXPECTED_COMPARISON_CELLS = 84

COMPARISON_VOCABULARY = frozenset({
    "commuting_same_typed_state",
    "same_tensor_different_owners_or_resources",
    "forced_R_then_X",
    "forced_X_then_R",
    "atomic_only",
    "same_boundary_distinct_presentation",
    "shared_input_conflict",
    "repeated_column_or_frontier_obstruction",
    "nonjoinable_with_exact_residual",
})

SignedCounter = tuple[tuple[str, int], ...]
OccurrenceKey = tuple[
    int, int, SparseEntries, tuple[tuple[int, ...], ...], str, str, bool,
    str, tuple[str, ...], str, str | None, tuple[str, ...], str,
]
ResourceKey = tuple[
    str,
    tuple[tuple[
        str, str, int, tuple[int, int], tuple[int, ...], tuple[str, ...],
        str, str,
    ], ...],
    tuple[str, ...],
]


class Plan24DiagnosticError(ValueError):
    """A diagnostic comparison lost a literal equality or typed field."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan24DiagnosticError(message)


T = TypeVar("T")


def _create_bound(
    cls: type[T], values: Mapping[str, object], identifier_field: str,
) -> T:
    """Construct one frozen record after binding its literal payload."""

    row = object.__new__(cls)
    for name, value in values.items():
        object.__setattr__(row, name, value)
    payload = cast(Any, row)._payload()
    object.__setattr__(row, identifier_field, stable_digest(payload))
    cast(Any, row).__post_init__()
    return row


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _canonical_witnesses(
    values: Iterable[TermWitness],
) -> tuple[TermWitness, ...]:
    rows = tuple(sorted(values, key=lambda row: (
        row.term_key, full_witness_class_id(row), row.term_sha256,
    )))
    _require(all(type(row) is TermWitness for row in rows),
             "diagnostic witness side lost a literal TermWitness")
    return rows


def _factor_signs(
    source: TermWitness, target: TermWitness,
) -> tuple[int, int, int]:
    signs = []
    for left, right in zip(source.factors, target.factors, strict=True):
        left_index = next(index for index, value in enumerate(left) if value)
        right_index = next(index for index, value in enumerate(right) if value)
        _require(left_index == right_index,
                 "directed gauge changes factor support")
        sign = 1 if left[left_index] == right[right_index] else -1
        _require(tuple(sign * value for value in left) == tuple(right),
                 "directed gauge is not a factor-sign redistribution")
        signs.append(sign)
    result = tuple(signs)
    _require(
        len(result) == 3 and result[0] * result[1] * result[2] == 1,
        "directed gauge changes the literal rank-one tensor",
    )
    return result  # type: ignore[return-value]


def _signed_counter(
    positive: Sequence[TermWitness], negative: Sequence[TermWitness],
) -> SignedCounter:
    values: Counter[str] = Counter(
        full_witness_class_id(row) for row in positive
    )
    values.subtract(full_witness_class_id(row) for row in negative)
    return tuple(sorted((key, value) for key, value in values.items() if value))


def _add_counters(*values: SignedCounter) -> SignedCounter:
    result: Counter[str] = Counter()
    for rows in values:
        result.update(dict(rows))
    return tuple(sorted((key, value) for key, value in result.items() if value))


def _negate_counter(value: SignedCounter) -> SignedCounter:
    return tuple((key, -coefficient) for key, coefficient in value)


def _counter_image(
    value: SignedCounter, representatives: Mapping[str, TermWitness],
) -> SparseEntries:
    pieces = []
    for witness_class, multiplicity in value:
        _require(witness_class in representatives,
                 "signed comparison has no literal class representative")
        pieces.append(tuple(
            (cell, multiplicity * coefficient)
            for cell, coefficient in representatives[witness_class].entries
        ))
    return add_sparse(*pieces)


@dataclass(frozen=True, slots=True)
class _AvailableOccurrence:
    witness: TermWitness
    owners: tuple[str, ...]
    occurrence_id: str | None


@dataclass(frozen=True, slots=True)
class WitnessSeamAudit:
    """One exact or directed-gauge occurrence-to-operation seam."""

    stage: str
    source_occurrence_id: str | None
    target_operation_id: str
    source_witness: TermWitness = field(compare=False, repr=False)
    target_witness: TermWitness = field(compare=False, repr=False)
    source_owners: tuple[str, ...]
    match_kind: str
    factor_signs: tuple[int, int, int] | None
    seam_id: str

    @classmethod
    def create(
        cls, *, stage: str, source_occurrence_id: str | None,
        target_operation_id: str, source_witness: TermWitness,
        target_witness: TermWitness, source_owners: Sequence[str],
    ) -> "WitnessSeamAudit":
        exact = source_witness == target_witness
        signs = None if exact else _factor_signs(source_witness, target_witness)
        values = {
            "stage": stage,
            "source_occurrence_id": source_occurrence_id,
            "target_operation_id": target_operation_id,
            "source_witness": source_witness,
            "target_witness": target_witness,
            "source_owners": tuple(sorted(set(source_owners))),
            "match_kind": "exact" if exact else "directed_gauge",
            "factor_signs": signs,
        }
        payload = cls._payload_from(values)
        return cls(**values, seam_id=stable_digest(payload))

    @staticmethod
    def _payload_from(values: Mapping[str, object]) -> dict[str, object]:
        source = values["source_witness"]
        target = values["target_witness"]
        assert type(source) is TermWitness and type(target) is TermWitness
        return {
            "schema": "plan24_witness_seam_audit_v1",
            "stage": values["stage"],
            "source_occurrence_id": values["source_occurrence_id"],
            "target_operation_id": values["target_operation_id"],
            "source_witness": source.to_data(),
            "target_witness": target.to_data(),
            "source_owners": list(values["source_owners"]),
            "match_kind": values["match_kind"],
            "factor_signs": (
                None if values["factor_signs"] is None
                else list(values["factor_signs"])
            ),
        }

    def __post_init__(self) -> None:
        values = {
            "stage": self.stage,
            "source_occurrence_id": self.source_occurrence_id,
            "target_operation_id": self.target_operation_id,
            "source_witness": self.source_witness,
            "target_witness": self.target_witness,
            "source_owners": self.source_owners,
            "match_kind": self.match_kind,
            "factor_signs": self.factor_signs,
        }
        _require(
            type(self.stage) is str and bool(self.stage)
            and (self.source_occurrence_id is None
                 or _valid_id(self.source_occurrence_id))
            and _valid_id(self.target_operation_id)
            and self.source_owners == tuple(sorted(set(self.source_owners)))
            and bool(self.source_owners)
            and full_witness_class_id(self.source_witness)
            == full_witness_class_id(self.target_witness)
            and self.source_witness.entries == self.target_witness.entries
            and (
                self.match_kind == "exact"
                and self.source_witness == self.target_witness
                and self.factor_signs is None
                or self.match_kind == "directed_gauge"
                and self.source_witness != self.target_witness
                and self.factor_signs
                == _factor_signs(self.source_witness, self.target_witness)
            )
            and self.seam_id == stable_digest(self._payload_from(values)),
            "witness seam loses exact/gauge direction or literal witness",
        )

    def to_data(self) -> dict[str, object]:
        values = {
            "stage": self.stage,
            "source_occurrence_id": self.source_occurrence_id,
            "target_operation_id": self.target_operation_id,
            "source_witness": self.source_witness,
            "target_witness": self.target_witness,
            "source_owners": self.source_owners,
            "match_kind": self.match_kind,
            "factor_signs": self.factor_signs,
        }
        return {**self._payload_from(values), "seam_id": self.seam_id}


@dataclass(frozen=True, slots=True)
class CompanionAudit:
    consumer_row_id: str
    distinguished_required_class_id: str
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    matched_seam_ids: tuple[str, ...]
    missing_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    audit_id: str

    def __post_init__(self) -> None:
        payload = {
            "schema": "plan24_companion_audit_v1",
            "consumer_row_id": self.consumer_row_id,
            "distinguished_required_class_id": self.distinguished_required_class_id,
            "required_terms": [row.to_data() for row in self.required_terms],
            "matched_seam_ids": list(self.matched_seam_ids),
            "missing_terms": [row.to_data() for row in self.missing_terms],
        }
        _require(
            _valid_id(self.consumer_row_id)
            and _valid_id(self.distinguished_required_class_id)
            and self.distinguished_required_class_id in {
                full_witness_class_id(row) for row in self.required_terms
            }
            and self.matched_seam_ids == tuple(sorted(self.matched_seam_ids))
            and all(_valid_id(row) for row in self.matched_seam_ids)
            and len(self.matched_seam_ids) + len(self.missing_terms)
            == len(self.required_terms)
            and self.audit_id == stable_digest(payload),
            "companion audit loses required multiplicity or its R1 marker",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan24_companion_audit_v1",
            "consumer_row_id": self.consumer_row_id,
            "distinguished_required_class_id": self.distinguished_required_class_id,
            "required_terms": [row.to_data() for row in self.required_terms],
            "matched_seam_ids": list(self.matched_seam_ids),
            "missing_terms": [row.to_data() for row in self.missing_terms],
            "present_count": len(self.matched_seam_ids),
            "missing_count": len(self.missing_terms),
            "audit_id": self.audit_id,
        }


@dataclass(frozen=True, slots=True)
class ArmContextAudit:
    arm_id: str
    prefix_admissibility_id: str
    prefix_admissibility_status: str
    prefix_admissibility_reason: str
    cut_operation_id: str
    expansion_operation_id: str
    formal_obligation_id: str
    live_occurrences: tuple[object, ...] = field(compare=False, repr=False)
    seam_audits: tuple[WitnessSeamAudit, ...]
    companion_audits: tuple[CompanionAudit, ...]
    named_source_occurrence_ids: tuple[str, ...]
    protected_anchor_occurrence_ids: tuple[str, ...]
    protected_m_occurrence_ids: tuple[str, ...]
    repair_seam_ids: tuple[str, ...]
    repair_missing_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    column_multiplicities: tuple[tuple[int, int], ...]
    cooutput_occurrence_ids: tuple[str, ...]
    boundary_entries: SparseEntries
    goal_pairs: tuple[tuple[int, int], ...]
    conditional_tensor_entries: SparseEntries
    exact_729_replay: bool
    audit_id: str

    def __post_init__(self) -> None:
        occurrence_ids = tuple(
            str(getattr(row, "occurrence_id")) for row in self.live_occurrences
        )
        _require(
            _valid_id(self.arm_id) and _valid_id(self.cut_operation_id)
            and _valid_id(self.prefix_admissibility_id)
            and self.prefix_admissibility_status
            in {"admissible", "context_blocked"}
            and type(self.prefix_admissibility_reason) is str
            and bool(self.prefix_admissibility_reason)
            and (
                self.prefix_admissibility_status == "admissible"
                and self.prefix_admissibility_reason == "ready"
                and len(self.protected_m_occurrence_ids) == 1
                or self.prefix_admissibility_status == "context_blocked"
                and self.prefix_admissibility_reason
                == "protected_m_consumed_by_entrance"
                and not self.protected_m_occurrence_ids
            )
            and _valid_id(self.expansion_operation_id)
            and _valid_id(self.formal_obligation_id)
            and len(occurrence_ids) == len(set(occurrence_ids))
            and self.seam_audits == tuple(sorted(
                self.seam_audits, key=lambda row: row.seam_id,
            ))
            and self.companion_audits == tuple(sorted(
                self.companion_audits, key=lambda row: row.consumer_row_id,
            ))
            and len(self.companion_audits) == 3
            and self.column_multiplicities == tuple(sorted(
                self.column_multiplicities
            ))
            and all(count > 0 for _column, count in self.column_multiplicities)
            and self.exact_729_replay
            and term_sum(tuple(
                getattr(row, "witness") for row in self.live_occurrences
            )) == self.conditional_tensor_entries
            and self.audit_id == stable_digest(self._payload()),
            "arm audit lost a companion, incidence, or exact conditional tensor",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_arm_context_audit_v1",
            "arm_id": self.arm_id,
            "prefix_admissibility_id": self.prefix_admissibility_id,
            "prefix_admissibility_status": self.prefix_admissibility_status,
            "prefix_admissibility_reason": self.prefix_admissibility_reason,
            "cut_operation_id": self.cut_operation_id,
            "expansion_operation_id": self.expansion_operation_id,
            "formal_obligation_id": self.formal_obligation_id,
            "live_occurrences": [
                row.to_data() for row in self.live_occurrences
            ],
            "seam_audits": [row.to_data() for row in self.seam_audits],
            "companion_audits": [row.to_data() for row in self.companion_audits],
            "named_source_occurrence_ids": list(self.named_source_occurrence_ids),
            "protected_anchor_occurrence_ids": list(
                self.protected_anchor_occurrence_ids
            ),
            "protected_m_occurrence_ids": list(self.protected_m_occurrence_ids),
            "repair_seam_ids": list(self.repair_seam_ids),
            "repair_missing_terms": [
                row.to_data() for row in self.repair_missing_terms
            ],
            "column_multiplicities": [list(row) for row in self.column_multiplicities],
            "cooutput_occurrence_ids": list(self.cooutput_occurrence_ids),
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pairs": [list(row) for row in self.goal_pairs],
            "conditional_tensor_entries": [
                list(row) for row in self.conditional_tensor_entries
            ],
            "exact_729_replay": self.exact_729_replay,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "audit_id": self.audit_id}


@dataclass(frozen=True, slots=True)
class StarEqualityAudit:
    relation_id: str
    cut_ids: tuple[str, str]
    left_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    right_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    algebraic_classification: str
    exact_729_replay: bool
    executable: bool
    audit_id: str

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.relation_id)
            and self.cut_ids == tuple(sorted(set(self.cut_ids)))
            and len(self.cut_ids) == 2
            and term_sum(self.left_terms) == term_sum(self.right_terms)
            and self.exact_729_replay and not self.executable
            and self.audit_id == stable_digest(self._payload()),
            "inherited star comparison changed equality or became executable",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_star_equality_audit_v1",
            "relation_id": self.relation_id,
            "cut_ids": list(self.cut_ids),
            "left_terms": [row.to_data() for row in self.left_terms],
            "right_terms": [row.to_data() for row in self.right_terms],
            "algebraic_classification": self.algebraic_classification,
            "exact_729_replay": self.exact_729_replay,
            "executable": self.executable,
            "role": "comparison_only",
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "audit_id": self.audit_id}


@dataclass(frozen=True, slots=True)
class CocycleIdentity:
    cut_ids: tuple[str, str, str]
    edge_ids: tuple[str, str, str]
    composed_counter: SignedCounter
    direct_counter: SignedCounter
    tensor_difference_entries: SparseEntries
    exact_729_replay: bool
    executable: bool
    cocycle_id: str

    def __post_init__(self) -> None:
        _require(
            self.cut_ids == tuple(sorted(set(self.cut_ids)))
            and len(self.cut_ids) == 3
            and len(set(self.edge_ids)) == 3
            and self.composed_counter == self.direct_counter
            and not self.tensor_difference_entries
            and self.exact_729_replay and not self.executable
            and self.cocycle_id == stable_digest(self._payload()),
            "potential triangle failed its signed or 729-cell cocycle",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_potential_cocycle_identity_v1",
            "cut_ids": list(self.cut_ids),
            "edge_ids": list(self.edge_ids),
            "composed_counter": [list(row) for row in self.composed_counter],
            "direct_counter": [list(row) for row in self.direct_counter],
            "tensor_difference_entries": [
                list(row) for row in self.tensor_difference_entries
            ],
            "exact_729_replay": self.exact_729_replay,
            "executable": self.executable,
            "role": "comparison_only",
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "cocycle_id": self.cocycle_id}


def _occurrence_key(row: object) -> OccurrenceKey:
    witness = getattr(row, "witness")
    _require(type(witness) is TermWitness,
             "typed state contains a nonliteral occurrence witness")
    return (
        int(getattr(row, "instance_ordinal")), witness.column,
        tuple(witness.entries), tuple(tuple(factor) for factor in witness.factors),
        str(witness.spatial_class), str(witness.profile), bool(witness.flexible),
        witness.term_sha256, tuple(getattr(row, "owners")),
        str(getattr(row, "origin")), getattr(row, "operation_id"),
        tuple(getattr(row, "provenance_ids")), str(getattr(row, "occurrence_id")),
    )


def _resource_key(context: object | None) -> ResourceKey | None:
    if context is None:
        return None
    leaves = tuple(sorted((
        str(leaf.leaf_id), str(leaf.presentation_id), int(leaf.orientation),
        tuple(leaf.goal_pair), tuple(leaf.active_columns),
        tuple(leaf.resource_ids), str(leaf.source_context_id), str(leaf.effect),
    ) for leaf in tuple(getattr(context, "leaves"))))
    return (
        str(getattr(context, "chart_item_id")), leaves,
        tuple(getattr(context, "resource_ids")),
    )


@dataclass(frozen=True, slots=True)
class TypedStateKey:
    """Literal state key with semantic and presentation-enriched layers."""

    arm_id: str
    formal_obligation_id: str
    live_occurrence_rows: tuple[OccurrenceKey, ...]
    remaining_resource_ids: tuple[str, ...]
    used_resource_ids: tuple[str, ...]
    chart_resource_key: ResourceKey | None
    boundary_entries: SparseEntries
    goal_pairs: tuple[tuple[int, int], ...]
    tensor_entries: SparseEntries
    path_ids: tuple[str, ...]
    step_kinds: tuple[str, ...]
    step_roles: tuple[str, ...]
    tensor_image_id: str
    semantic_state_id: str
    presentation_state_id: str

    def __post_init__(self) -> None:
        values = {
            "arm_id": self.arm_id,
            "formal_obligation_id": self.formal_obligation_id,
            "live_occurrence_rows": self.live_occurrence_rows,
            "remaining_resource_ids": self.remaining_resource_ids,
            "used_resource_ids": self.used_resource_ids,
            "chart_resource_key": self.chart_resource_key,
            "boundary_entries": self.boundary_entries,
            "goal_pairs": self.goal_pairs,
            "tensor_entries": self.tensor_entries,
        }
        semantic_id = stable_digest(self._semantic_payload(values))
        presentation_id = stable_digest({
            "schema": "plan24_presentation_enriched_state_v1",
            "semantic_state_id": semantic_id,
            "literal_occurrence_presentations": [
                {
                    "instance_ordinal": row[0], "origin": row[9],
                    "operation_id": row[10],
                    "provenance_ids": list(row[11]),
                    "occurrence_id": row[12],
                }
                for row in self.live_occurrence_rows
            ],
            "path_ids": list(self.path_ids),
            "step_kinds": list(self.step_kinds),
            "step_roles": list(self.step_roles),
        })
        tensor_id = stable_digest({
            "schema": "plan24_typed_state_tensor_image_v1",
            "entries": [list(row) for row in self.tensor_entries],
        })
        _require(
            _valid_id(self.arm_id) and _valid_id(self.formal_obligation_id)
            and self.remaining_resource_ids
            == tuple(sorted(set(self.remaining_resource_ids)))
            and self.used_resource_ids == tuple(sorted(set(self.used_resource_ids)))
            and not (set(self.remaining_resource_ids) & set(self.used_resource_ids))
            and len(self.path_ids) == len(self.step_kinds) == len(self.step_roles)
            and self.tensor_image_id == tensor_id
            and self.semantic_state_id == semantic_id
            and self.presentation_state_id == presentation_id,
            "typed state key loses a literal, owner, resource, or presentation",
        )

    @classmethod
    def from_state(
        cls, state: object, *, chart_resources: object | None = None,
    ) -> "TypedStateKey":
        occurrences = tuple(sorted(
            (_occurrence_key(row)
             for row in tuple(getattr(state, "live_occurrences"))),
            key=lambda row: (row[1], row[2], row[7], row[0], row[12]),
        ))
        obligation = getattr(state, "formal_obligation")
        values = {
            "arm_id": str(getattr(state, "arm_id")),
            "formal_obligation_id": str(getattr(obligation, "obligation_id")),
            "live_occurrence_rows": occurrences,
            "remaining_resource_ids": tuple(getattr(state, "remaining_resource_ids")),
            "used_resource_ids": tuple(getattr(state, "used_resource_ids")),
            "chart_resource_key": _resource_key(chart_resources),
            "boundary_entries": tuple(getattr(state, "boundary_entries")),
            "goal_pairs": tuple(getattr(state, "goal_pairs")),
            "tensor_entries": tuple(getattr(state, "conditional_tensor_entries")),
            "path_ids": tuple(getattr(state, "path_ids")),
            "step_kinds": tuple(getattr(state, "step_kinds")),
            "step_roles": tuple(getattr(state, "step_roles")),
        }
        tensor_id = stable_digest({
            "schema": "plan24_typed_state_tensor_image_v1",
            "entries": [list(row) for row in values["tensor_entries"]],
        })
        semantic_payload = cls._semantic_payload(values)
        semantic_id = stable_digest(semantic_payload)
        presentation_id = stable_digest({
            "schema": "plan24_presentation_enriched_state_v1",
            "semantic_state_id": semantic_id,
            "literal_occurrence_presentations": [
                {
                    "instance_ordinal": row[0], "origin": row[9],
                    "operation_id": row[10],
                    "provenance_ids": list(row[11]),
                    "occurrence_id": row[12],
                }
                for row in occurrences
            ],
            "path_ids": list(values["path_ids"]),
            "step_kinds": list(values["step_kinds"]),
            "step_roles": list(values["step_roles"]),
        })
        return cls(
            **values, tensor_image_id=tensor_id,
            semantic_state_id=semantic_id,
            presentation_state_id=presentation_id,
        )

    @staticmethod
    def _semantic_payload(values: Mapping[str, object]) -> dict[str, object]:
        occurrence_rows = []
        for row in values["live_occurrence_rows"]:
            occurrence_rows.append({
                "column": row[1],
                "entries": [list(cell) for cell in row[2]],
                "factors": [list(factor) for factor in row[3]],
                "spatial_class": row[4], "profile": row[5],
                "flexible": row[6], "term_sha256": row[7],
                "owners": list(row[8]),
            })
        occurrence_rows.sort(key=lambda row: stable_digest(row))
        resource = values["chart_resource_key"]
        resource_payload = None
        if resource is not None:
            resource_payload = {
                "chart_item_id": resource[0],
                "leaves": [
                    {
                        "leaf_id": leaf[0], "presentation_id": leaf[1],
                        "orientation": leaf[2], "goal_pair": list(leaf[3]),
                        "active_columns": list(leaf[4]),
                        "resource_ids": list(leaf[5]),
                        "source_context_id": leaf[6], "effect": leaf[7],
                    }
                    for leaf in resource[1]
                ],
                "resource_ids": list(resource[2]),
            }
        return {
            "schema": "plan24_owner_resource_boundary_state_v1",
            "arm_id": values["arm_id"],
            "formal_obligation_id": values["formal_obligation_id"],
            "live_occurrences": occurrence_rows,
            "remaining_resource_ids": list(values["remaining_resource_ids"]),
            "used_resource_ids": list(values["used_resource_ids"]),
            "chart_resource": resource_payload,
            "boundary_entries": [list(row) for row in values["boundary_entries"]],
            "goal_pairs": [list(row) for row in values["goal_pairs"]],
            "tensor_entries": [list(row) for row in values["tensor_entries"]],
        }

    def to_data(self) -> dict[str, object]:
        values = {
            "arm_id": self.arm_id,
            "formal_obligation_id": self.formal_obligation_id,
            "live_occurrence_rows": self.live_occurrence_rows,
            "remaining_resource_ids": self.remaining_resource_ids,
            "used_resource_ids": self.used_resource_ids,
            "chart_resource_key": self.chart_resource_key,
            "boundary_entries": self.boundary_entries,
            "goal_pairs": self.goal_pairs,
            "tensor_entries": self.tensor_entries,
        }
        return {
            **self._semantic_payload(values),
            "literal_occurrence_presentations": [
                {
                    "instance_ordinal": row[0], "origin": row[9],
                    "operation_id": row[10],
                    "provenance_ids": list(row[11]),
                    "occurrence_id": row[12],
                }
                for row in self.live_occurrence_rows
            ],
            "path_ids": list(self.path_ids),
            "step_kinds": list(self.step_kinds),
            "step_roles": list(self.step_roles),
            "tensor_image_id": self.tensor_image_id,
            "semantic_state_id": self.semantic_state_id,
            "presentation_state_id": self.presentation_state_id,
        }


@dataclass(frozen=True, slots=True)
class ParseObservation:
    pair_id: str
    arm_id: str
    mode: str
    atomic_variant_id: str | None
    status: str
    before_key: TypedStateKey
    endpoint_key: TypedStateKey
    parse_path_ids: tuple[str, ...]
    missing_witness_ids: tuple[str, ...]
    collision_columns: tuple[int, ...]
    failure_reason: str | None
    exact_729_replay: bool
    observation_id: str

    @property
    def successful(self) -> bool:
        return self.status == "conditional_suffix"

    @classmethod
    def create(cls, **values: object) -> "ParseObservation":
        payload = cls._payload_from(values)
        return cls(**values, observation_id=stable_digest(payload))

    @staticmethod
    def _payload_from(values: Mapping[str, object]) -> dict[str, object]:
        before = values["before_key"]
        endpoint = values["endpoint_key"]
        assert type(before) is TypedStateKey and type(endpoint) is TypedStateKey
        return {
            "schema": "plan24_parse_observation_v1",
            "pair_id": values["pair_id"], "arm_id": values["arm_id"],
            "mode": values["mode"],
            "atomic_variant_id": values["atomic_variant_id"],
            "status": values["status"],
            "before_semantic_state_id": before.semantic_state_id,
            "before_presentation_state_id": before.presentation_state_id,
            "endpoint_semantic_state_id": endpoint.semantic_state_id,
            "endpoint_presentation_state_id": endpoint.presentation_state_id,
            "parse_path_ids": list(values["parse_path_ids"]),
            "missing_witness_ids": list(values["missing_witness_ids"]),
            "collision_columns": list(values["collision_columns"]),
            "failure_reason": values["failure_reason"],
            "exact_729_replay": values["exact_729_replay"],
        }

    def __post_init__(self) -> None:
        values = {
            "pair_id": self.pair_id, "arm_id": self.arm_id,
            "mode": self.mode, "atomic_variant_id": self.atomic_variant_id,
            "status": self.status, "before_key": self.before_key,
            "endpoint_key": self.endpoint_key,
            "parse_path_ids": self.parse_path_ids,
            "missing_witness_ids": self.missing_witness_ids,
            "collision_columns": self.collision_columns,
            "failure_reason": self.failure_reason,
            "exact_729_replay": self.exact_729_replay,
        }
        _require(
            _valid_id(self.pair_id) and _valid_id(self.arm_id)
            and self.mode in {"R_then_X", "X_then_R", "atomic"}
            and (
                self.mode == "atomic" and _valid_id(self.atomic_variant_id)
                or self.mode != "atomic" and self.atomic_variant_id is None
            )
            and self.status in {
                "conditional_suffix", "blocked", "context_obstruction",
            }
            and self.parse_path_ids == tuple(self.parse_path_ids)
            and all(_valid_id(row) for row in self.parse_path_ids)
            and self.missing_witness_ids == tuple(sorted(self.missing_witness_ids))
            and self.collision_columns == tuple(sorted(set(self.collision_columns)))
            and self.exact_729_replay
            and add_sparse(
                self.endpoint_key.tensor_entries,
                negate_sparse(self.before_key.tensor_entries),
            ) == ()
            and (
                self.successful and self.failure_reason is None
                and not self.missing_witness_ids
                or not self.successful and type(self.failure_reason) is str
                and bool(self.failure_reason)
            )
            and self.observation_id == stable_digest(self._payload_from(values)),
            "parse observation loses an exact state or failure mechanism",
        )

    def to_data(self) -> dict[str, object]:
        values = {
            "pair_id": self.pair_id, "arm_id": self.arm_id,
            "mode": self.mode, "atomic_variant_id": self.atomic_variant_id,
            "status": self.status, "before_key": self.before_key,
            "endpoint_key": self.endpoint_key,
            "parse_path_ids": self.parse_path_ids,
            "missing_witness_ids": self.missing_witness_ids,
            "collision_columns": self.collision_columns,
            "failure_reason": self.failure_reason,
            "exact_729_replay": self.exact_729_replay,
        }
        return {**self._payload_from(values), "observation_id": self.observation_id}


@dataclass(frozen=True, slots=True)
class ComparisonCell:
    pair_id: str
    arm_id: str
    observation_ids: tuple[str, ...]
    classifications: tuple[str, ...]
    successful_observation_ids: tuple[str, ...]
    exact_729_replay: bool
    cell_id: str
    observations: tuple[ParseObservation, ...] = field(compare=False, repr=False)

    def __post_init__(self) -> None:
        modes = Counter(row.mode for row in self.observations)
        _require(
            _valid_id(self.pair_id) and _valid_id(self.arm_id)
            and modes["R_then_X"] == modes["X_then_R"] == 1
            and modes["atomic"] >= 1
            and all(
                row.pair_id == self.pair_id and row.arm_id == self.arm_id
                for row in self.observations
            )
            and self.observation_ids == tuple(sorted(
                row.observation_id for row in self.observations
            ))
            and self.classifications == tuple(sorted(set(self.classifications)))
            and set(self.classifications) <= COMPARISON_VOCABULARY
            and self.successful_observation_ids == tuple(sorted(
                row.observation_id for row in self.observations
                if row.successful
            ))
            and self.exact_729_replay
            and all(row.exact_729_replay for row in self.observations)
            and self.cell_id == stable_digest(self._payload()),
            "comparison cell drops a mode, variant, or supported classification",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_pair_arm_comparison_v1",
            "pair_id": self.pair_id, "arm_id": self.arm_id,
            "observation_ids": list(self.observation_ids),
            "classifications": list(self.classifications),
            "successful_observation_ids": list(self.successful_observation_ids),
            "exact_729_replay": self.exact_729_replay,
        }

    def to_data(self, *, include_observations: bool = False) -> dict[str, object]:
        data = {**self._payload(), "cell_id": self.cell_id}
        if include_observations:
            data["observations"] = [row.to_data() for row in self.observations]
        return data


@dataclass(frozen=True, slots=True)
class AmbiguityRelation:
    pair_id: str
    arm_id: str
    left_observation_id: str
    right_observation_id: str
    common_before_semantic_state_id: str
    common_endpoint_semantic_state_id: str
    left_presentation_state_id: str
    right_presentation_state_id: str
    left_path_ids: tuple[str, ...]
    right_path_ids: tuple[str, ...]
    zero_difference_entries: SparseEntries
    exact_729_replay: bool
    executable: bool
    fed_back_into_grammar: bool
    relation_id: str

    def __post_init__(self) -> None:
        _require(
            self.left_observation_id < self.right_observation_id
            and self.left_presentation_state_id
            != self.right_presentation_state_id
            and not self.zero_difference_entries
            and self.exact_729_replay
            and not self.executable and not self.fed_back_into_grammar
            and self.relation_id == stable_digest(self._payload()),
            "ambiguity is not a replayable observational zero difference",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_zero_difference_ambiguity_v1",
            "pair_id": self.pair_id, "arm_id": self.arm_id,
            "left_observation_id": self.left_observation_id,
            "right_observation_id": self.right_observation_id,
            "common_before_semantic_state_id": (
                self.common_before_semantic_state_id
            ),
            "common_endpoint_semantic_state_id": (
                self.common_endpoint_semantic_state_id
            ),
            "left_presentation_state_id": self.left_presentation_state_id,
            "right_presentation_state_id": self.right_presentation_state_id,
            "left_path_ids": list(self.left_path_ids),
            "right_path_ids": list(self.right_path_ids),
            "zero_difference_entries": [
                list(row) for row in self.zero_difference_entries
            ],
            "exact_729_replay": self.exact_729_replay,
            "executable": self.executable,
            "fed_back_into_grammar": self.fed_back_into_grammar,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "relation_id": self.relation_id}


def _match_occurrences(
    required: Sequence[TermWitness], available: Sequence[object], *,
    stage: str, operation_id: str,
) -> tuple[
    tuple[WitnessSeamAudit, ...], tuple[TermWitness, ...],
]:
    pending = list(available)
    seams = []
    missing = []
    for wanted in _canonical_witnesses(required):
        index = next((i for i, row in enumerate(pending)
                      if getattr(row, "witness") == wanted), None)
        if index is None:
            wanted_class = full_witness_class_id(wanted)
            index = next((i for i, row in enumerate(pending)
                          if full_witness_class_id(getattr(row, "witness"))
                          == wanted_class), None)
        if index is None:
            missing.append(wanted)
            continue
        actual = pending.pop(index)
        seams.append(WitnessSeamAudit.create(
            stage=stage,
            source_occurrence_id=getattr(actual, "occurrence_id", None),
            target_operation_id=operation_id,
            source_witness=getattr(actual, "witness"),
            target_witness=wanted,
            source_owners=tuple(getattr(actual, "owners")),
        ))
    return (
        tuple(sorted(seams, key=lambda row: row.seam_id)),
        _canonical_witnesses(missing),
    )


def _match_produced_occurrences(
    produced: Sequence[TermWitness], available: Sequence[object], *,
    stage: str, operation_id: str,
) -> tuple[
    tuple[WitnessSeamAudit, ...], tuple[TermWitness, ...],
]:
    """Match declared outputs to live occurrences in producer direction."""

    pending = list(available)
    seams = []
    missing = []
    for source in _canonical_witnesses(produced):
        index = next((i for i, row in enumerate(pending)
                      if getattr(row, "witness") == source), None)
        if index is None:
            source_class = full_witness_class_id(source)
            index = next((i for i, row in enumerate(pending)
                          if full_witness_class_id(getattr(row, "witness"))
                          == source_class), None)
        if index is None:
            missing.append(source)
            continue
        target = pending.pop(index)
        seams.append(WitnessSeamAudit.create(
            stage=stage,
            source_occurrence_id=getattr(target, "occurrence_id", None),
            target_operation_id=operation_id,
            source_witness=source,
            target_witness=getattr(target, "witness"),
            source_owners=tuple(getattr(target, "owners")),
        ))
    return (
        tuple(sorted(seams, key=lambda row: row.seam_id)),
        _canonical_witnesses(missing),
    )


def audit_arm_contexts(interface: object) -> tuple[ArmContextAudit, ...]:
    """Reconstruct all seven source/entrance/expansion companion audits."""

    from u3_plan22_context import literal_context_operation

    foundation = getattr(interface, "foundation")
    cut_atlas = getattr(interface, "source_cut_atlas")
    cuts = {str(cut.cut_id): cut for cut in tuple(cut_atlas.cuts)}
    prefixes = tuple(getattr(interface, "prefixes"))
    admissibilities = {
        row.arm_id: row
        for row in tuple(getattr(interface, "prefix_admissibilities"))
    }
    consumers = tuple(getattr(interface, "consumer_operands"))
    _require(
        len(prefixes) == len(cuts) == len(admissibilities)
        == EXPECTED_ARM_AUDITS
        and len(consumers) == 3,
        "arm diagnostic domain is not seven cuts by three consumers",
    )
    source_rows = tuple(foundation.source_state.view.terms)
    source_occurrences = tuple(
        _AvailableOccurrence(
            row.witness, tuple(row.owners), stable_digest({
                "schema": "plan24_source_audit_occurrence_v1",
                "ordinal": ordinal,
                "witness": row.witness.to_data(),
                "owners": list(row.owners),
                "origin": getattr(row, "origin", "named_source"),
            }),
        )
        for ordinal, row in enumerate(source_rows)
    )
    expansion_raw = foundation.operation_by_id[
        foundation.direct_a_expansion_operation_id
    ]
    expansion = literal_context_operation(expansion_raw)
    repair = literal_context_operation(
        foundation.operation_by_id[foundation.repair_operation_id]
    )
    audits = []
    for prefix in sorted(prefixes, key=lambda row: row.arm_id):
        cut = cuts[prefix.arm_id]
        admissibility = admissibilities[prefix.arm_id]
        _require(
            admissibility.prefix_state_id == prefix.state_id
            and admissibility.entrance_operation_id == cut.operation_id,
            "arm audit received a rebound prefix admissibility",
        )
        seams = []

        source_pending = list(source_occurrences)
        for binding in tuple(cut.source_present):
            source_seams, missing = _match_occurrences(
                (binding.witness,), source_pending,
                stage="source_to_entrance", operation_id=cut.operation_id,
            )
            _require(not missing and len(source_seams) == 1,
                     "entrance source seam is not literally available")
            seam = source_seams[0]
            matched_index = next(
                index for index, row in enumerate(source_pending)
                if row.occurrence_id == seam.source_occurrence_id
            )
            source_pending.pop(matched_index)
            seams.append(seam)

        a_source = _AvailableOccurrence(
            cut.a_plus_witness,
            (prefix.formal_obligation.formal_owner_id,),
            None,
        )
        a_seams, a_missing = _match_occurrences(
            expansion.required_terms, (a_source,),
            stage="entrance_to_expansion",
            operation_id=expansion.operation_id,
        )
        _require(not a_missing and len(a_seams) == 1,
                 "entrance A output does not feed direct expansion")
        seams.extend(a_seams)

        expansion_occurrences = tuple(
            row for row in prefix.live_occurrences
            if row.origin == "A_expansion"
        )
        expansion_seams, expansion_missing = _match_produced_occurrences(
            expansion.produced_terms, expansion_occurrences,
            stage="expansion_to_live_prefix",
            operation_id=expansion.operation_id,
        )
        _require(not expansion_missing,
                 "direct expansion output disappeared from the live prefix")
        seams.extend(expansion_seams)

        companion_rows = []
        for consumer in consumers:
            consumer_seams, missing = _match_occurrences(
                consumer.required_terms, prefix.live_occurrences,
                stage=f"prefix_to_consumer:{consumer.row_id}",
                operation_id=consumer.operation_id,
            )
            seams.extend(consumer_seams)
            payload = {
                "schema": "plan24_companion_audit_v1",
                "consumer_row_id": consumer.row_id,
                "distinguished_required_class_id": (
                    consumer.distinguished_required_class_id
                ),
                "required_terms": [
                    row.to_data() for row in consumer.required_terms
                ],
                "matched_seam_ids": [
                    row.seam_id for row in consumer_seams
                ],
                "missing_terms": [row.to_data() for row in missing],
            }
            companion_rows.append(CompanionAudit(
                consumer.row_id,
                consumer.distinguished_required_class_id,
                consumer.required_terms,
                tuple(row.seam_id for row in consumer_seams),
                missing,
                stable_digest(payload),
            ))

        repair_seams, repair_missing = _match_occurrences(
            repair.required_terms, prefix.live_occurrences,
            stage="prefix_to_repair_port", operation_id=repair.operation_id,
        )
        seams.extend(repair_seams)
        counts = Counter(
            row.witness.column for row in prefix.live_occurrences
        )
        protected_anchor = tuple(sorted(
            row.occurrence_id for row in prefix.live_occurrences
            if row.witness.column in set(PROTECTED_ANCHOR_COLUMNS)
        ))
        protected_m = tuple(sorted(
            row.occurrence_id for row in prefix.live_occurrences
            if row.witness.column == PROTECTED_M_COLUMN
        ))
        source_by_column = {
            row.witness.column: row for row in source_rows
        }
        live_by_column = {
            row.witness.column: row for row in prefix.live_occurrences
        }
        for column in PROTECTED_ANCHOR_COLUMNS:
            source_row = source_by_column.get(column)
            live_row = live_by_column.get(column)
            _require(
                source_row is not None and live_row is not None
                and source_row.witness == live_row.witness
                and tuple(source_row.owners) == tuple(live_row.owners),
                "protected anchor/m incidence changed witness or owner",
            )
        source_m = source_by_column.get(PROTECTED_M_COLUMN)
        live_m = live_by_column.get(PROTECTED_M_COLUMN)
        _require(source_m is not None,
                 "named source lost its protected m occurrence")
        protected_columns = set(PROTECTED_ANCHOR_COLUMNS) | {
            PROTECTED_M_COLUMN
        }
        expected_source_bindings = tuple(sorted((
            (row.witness, tuple(row.owners)) for row in source_rows
            if row.witness.column in protected_columns
        ), key=lambda row: row[0].column))
        expected_post_bindings = tuple(sorted((
            (row.witness, tuple(row.owners))
            for row in prefix.live_occurrences
            if row.witness.column in protected_columns
        ), key=lambda row: row[0].column))
        _require(
            admissibility.source_protected_bindings
            == expected_source_bindings
            and admissibility.post_protected_bindings
            == expected_post_bindings,
            "arm audit found a forged protected-shelf judgment",
        )
        if admissibility.status == "admissible":
            _require(
                live_m is not None
                and source_m.witness == live_m.witness
                and tuple(source_m.owners) == tuple(live_m.owners)
                and not admissibility.changed_protected_columns,
                "admissible arm changed protected m",
            )
        else:
            _require(
                admissibility.reason
                == "protected_m_consumed_by_entrance"
                and admissibility.changed_protected_columns
                == (PROTECTED_M_COLUMN,)
                and live_m is None,
                "blocked arm is not the exact protected-m entrance cut",
            )
        named = tuple(sorted(
            row.occurrence_id for row in prefix.live_occurrences
            if row.origin == "named_source"
        ))
        cooutputs = tuple(sorted(
            row.occurrence_id for row in prefix.live_occurrences
            if row.origin == "arm_cooutput"
        ))
        values = {
            "arm_id": prefix.arm_id,
            "prefix_admissibility_id": admissibility.admissibility_id,
            "prefix_admissibility_status": admissibility.status,
            "prefix_admissibility_reason": admissibility.reason,
            "cut_operation_id": cut.operation_id,
            "expansion_operation_id": expansion.operation_id,
            "formal_obligation_id": prefix.formal_obligation.obligation_id,
            "live_occurrences": prefix.live_occurrences,
            "seam_audits": tuple(sorted(seams, key=lambda row: row.seam_id)),
            "companion_audits": tuple(sorted(
                companion_rows, key=lambda row: row.consumer_row_id,
            )),
            "named_source_occurrence_ids": named,
            "protected_anchor_occurrence_ids": protected_anchor,
            "protected_m_occurrence_ids": protected_m,
            "repair_seam_ids": tuple(
                row.seam_id for row in repair_seams
            ),
            "repair_missing_terms": repair_missing,
            "column_multiplicities": tuple(sorted(counts.items())),
            "cooutput_occurrence_ids": cooutputs,
            "boundary_entries": prefix.boundary_entries,
            "goal_pairs": prefix.goal_pairs,
            "conditional_tensor_entries": prefix.conditional_tensor_entries,
            "exact_729_replay": (
                term_sum(tuple(
                    row.witness for row in prefix.live_occurrences
                )) == prefix.conditional_tensor_entries
            ),
        }
        audits.append(_create_bound(ArmContextAudit, values, "audit_id"))
    rows = tuple(sorted(audits, key=lambda row: row.arm_id))
    _require(
        len(rows) == EXPECTED_ARM_AUDITS
        and Counter(len(row.cooutput_occurrence_ids) for row in rows)
        == Counter({0: 1, 1: 6}),
        # The seven-arm algebraic star has exactly one coordinate-context
        # block: d540 consumes the protected m occurrence at its entrance.
        # Keep that arm visible while preventing pair execution.
        "arm audit changed the exact 1+6 cooutput partition",
    )
    _require(
        Counter(row.prefix_admissibility_status for row in rows)
        == Counter({"admissible": 6, "context_blocked": 1}),
        "arm audit changed the measured 6+1 prefix partition",
    )
    return rows


def bind_star_equalities(interface: object) -> tuple[StarEqualityAudit, ...]:
    rows = []
    for relation in tuple(getattr(interface.source_cut_atlas, "relations")):
        values = {
            "relation_id": relation.relation_id,
            "cut_ids": relation.cut_ids,
            "left_terms": relation.left_terms,
            "right_terms": relation.right_terms,
            "algebraic_classification": relation.algebraic_classification,
            "exact_729_replay": (
                term_sum(relation.left_terms) == term_sum(relation.right_terms)
            ),
            "executable": False,
        }
        rows.append(_create_bound(StarEqualityAudit, values, "audit_id"))
    result = tuple(sorted(rows, key=lambda row: row.cut_ids))
    _require(len(result) == EXPECTED_STAR_EQUALITIES,
             "inherited star ledger is not the complete 21-edge nerve")
    return result


def derive_cocycle_identities(
    cuts: Sequence[object],
) -> tuple[CocycleIdentity, ...]:
    """Independently rebuild the seven potentials and all 35 triangles."""

    ordered = tuple(sorted(cuts, key=lambda row: str(row.cut_id)))
    _require(len(ordered) == len({row.cut_id for row in ordered}) == 7,
             "cocycle derivation needs exactly seven literal cuts")
    representatives: dict[str, TermWitness] = {}
    potentials: dict[str, SignedCounter] = {}
    common_a_entries = tuple(ordered[0].a_plus_witness.entries)
    for cut in ordered:
        _require(tuple(cut.a_plus_witness.entries) == common_a_entries,
                 "cocycle cuts do not share the literal A tensor")
        for witness in tuple(cut.required_terms) + tuple(
            cut.visible_cooutput_terms
        ):
            witness_class = full_witness_class_id(witness)
            old = representatives.setdefault(witness_class, witness)
            _require(old.entries == witness.entries,
                     "one cocycle witness class changes tensor image")
        potential = _signed_counter(
            tuple(cut.required_terms), tuple(cut.visible_cooutput_terms),
        )
        _require(_counter_image(potential, representatives) == common_a_entries,
                 "one cut potential does not replay to A")
        potentials[str(cut.cut_id)] = potential

    edge_rows: dict[tuple[str, str], tuple[str, SignedCounter, SparseEntries]] = {}
    for left, right in combinations(tuple(potentials), 2):
        counter = _add_counters(
            potentials[left], _negate_counter(potentials[right]),
        )
        image = _counter_image(counter, representatives)
        _require(not image, "potential edge has nonzero 729-cell image")
        edge_id = stable_digest({
            "schema": "plan24_potential_edge_v1",
            "cut_ids": [left, right],
            "signed_counter": [list(row) for row in counter],
            "tensor_entries": [list(row) for row in image],
            "executable": False,
        })
        edge_rows[(left, right)] = (edge_id, counter, image)

    output = []
    for left, middle, right in combinations(tuple(potentials), 3):
        ij = edge_rows[(left, middle)]
        jk = edge_rows[(middle, right)]
        ik = edge_rows[(left, right)]
        composed = _add_counters(ij[1], jk[1])
        difference = _counter_image(
            _add_counters(composed, _negate_counter(ik[1])),
            representatives,
        )
        values = {
            "cut_ids": (left, middle, right),
            "edge_ids": (ij[0], jk[0], ik[0]),
            "composed_counter": composed,
            "direct_counter": ik[1],
            "tensor_difference_entries": difference,
            "exact_729_replay": not difference and composed == ik[1],
            "executable": False,
        }
        output.append(_create_bound(CocycleIdentity, values, "cocycle_id"))
    result = tuple(sorted(output, key=lambda row: row.cut_ids))
    _require(
        len(edge_rows) == EXPECTED_STAR_EQUALITIES
        and len(result) == EXPECTED_COCYCLE_IDENTITIES,
        "independent potential ledger lost an edge or triangle",
    )
    return result


def _comparison_classifications(
    pair: object, observations: Sequence[ParseObservation],
) -> tuple[str, ...]:
    def literal_multiset(key: TypedStateKey) -> tuple[tuple[object, ...], ...]:
        return tuple(sorted(
            (
                row[1], row[2], row[3], row[4], row[5], row[6], row[7],
            )
            for row in key.live_occurrence_rows
        ))

    def owner_resource_signature(key: TypedStateKey) -> tuple[object, ...]:
        return (
            tuple(sorted((row[7], row[8]) for row in key.live_occurrence_rows)),
            key.remaining_resource_ids, key.used_resource_ids,
            key.chart_resource_key,
        )

    labels = set()
    successful = tuple(row for row in observations if row.successful)
    committed = tuple(row for row in observations if (
        row.exact_729_replay
        and row.endpoint_key.semantic_state_id
        != row.before_key.semantic_state_id
    ))
    ordered_success = {
        row.mode: row for row in successful if row.mode != "atomic"
    }
    if {"R_then_X", "X_then_R"} <= set(ordered_success):
        left = ordered_success["R_then_X"]
        right = ordered_success["X_then_R"]
        if left.endpoint_key.semantic_state_id \
                == right.endpoint_key.semantic_state_id:
            labels.add("commuting_same_typed_state")
    for left, right in combinations(committed, 2):
        if left.endpoint_key.semantic_state_id \
                == right.endpoint_key.semantic_state_id:
            if left.endpoint_key.presentation_state_id \
                    != right.endpoint_key.presentation_state_id:
                labels.add("same_boundary_distinct_presentation")
        elif (
            left.endpoint_key.tensor_image_id == right.endpoint_key.tensor_image_id
            and literal_multiset(left.endpoint_key)
            == literal_multiset(right.endpoint_key)
            and owner_resource_signature(left.endpoint_key)
            != owner_resource_signature(right.endpoint_key)
        ):
            labels.add("same_tensor_different_owners_or_resources")
    if any(row.mode == "atomic" for row in successful) \
            and not any(row.mode != "atomic" for row in successful):
        labels.add("atomic_only")
    forced = str(getattr(pair, "forced_order"))
    if forced in {"R_then_X", "X_then_R"}:
        labels.add(f"forced_{forced}")
    if tuple(getattr(pair, "shared_unique_input_class_ids")):
        labels.add("shared_input_conflict")
    collision_markers = (
        "repeated_support_column", "ambiguous_owner_cancellation",
        "positive_expansion_frontier",
        "repeated_column", "frontier",
    )
    if tuple(getattr(pair, "collision_columns")) or any(
        row.collision_columns
        or row.failure_reason is not None
        and any(marker in row.failure_reason for marker in collision_markers)
        for row in observations
    ):
        labels.add("repeated_column_or_frontier_obstruction")
    if any(not row.successful and row.missing_witness_ids
           for row in observations):
        labels.add("nonjoinable_with_exact_residual")
    return tuple(sorted(labels))


def build_comparison_cells(
    pairs: Sequence[object], observations: Sequence[ParseObservation],
) -> tuple[ComparisonCell, ...]:
    pair_by_id = {str(row.pair_id): row for row in pairs}
    grouped: dict[tuple[str, str], list[ParseObservation]] = defaultdict(list)
    for row in observations:
        grouped[(row.pair_id, row.arm_id)].append(row)
    output = []
    for (pair_id, arm_id), rows in sorted(grouped.items()):
        _require(pair_id in pair_by_id,
                 "parse observation references an unknown pair")
        ordered = tuple(sorted(rows, key=lambda row: (
            row.mode, "" if row.atomic_variant_id is None
            else row.atomic_variant_id, row.observation_id,
        )))
        values = {
            "pair_id": pair_id, "arm_id": arm_id,
            "observation_ids": tuple(sorted(
                row.observation_id for row in ordered
            )),
            "classifications": _comparison_classifications(
                pair_by_id[pair_id], ordered,
            ),
            "successful_observation_ids": tuple(sorted(
                row.observation_id for row in ordered if row.successful
            )),
            "exact_729_replay": all(row.exact_729_replay for row in ordered),
            "observations": ordered,
        }
        output.append(_create_bound(ComparisonCell, values, "cell_id"))
    return tuple(sorted(output, key=lambda row: (row.pair_id, row.arm_id)))


def discover_ambiguities(
    cells: Sequence[ComparisonCell],
) -> tuple[AmbiguityRelation, ...]:
    output = []
    for cell in cells:
        # A parse can commit a real owner/resource/boundary transition and
        # then fail at a later suffix stage.  Such an endpoint still supplies
        # a genuine critical-pair presentation.  Exclude only attempts that
        # made no semantic progress; final suffix success is not the gate.
        committed = tuple(
            row for row in cell.observations
            if row.exact_729_replay
            and row.endpoint_key.semantic_state_id
            != row.before_key.semantic_state_id
        )
        for left, right in combinations(committed, 2):
            if (
                left.before_key.semantic_state_id
                != right.before_key.semantic_state_id
                or left.endpoint_key.semantic_state_id
                != right.endpoint_key.semantic_state_id
                or left.endpoint_key.presentation_state_id
                == right.endpoint_key.presentation_state_id
            ):
                continue
            left_delta = add_sparse(
                left.endpoint_key.tensor_entries,
                negate_sparse(left.before_key.tensor_entries),
            )
            right_delta = add_sparse(
                right.endpoint_key.tensor_entries,
                negate_sparse(right.before_key.tensor_entries),
            )
            difference = add_sparse(left_delta, negate_sparse(right_delta))
            first, second = sorted(
                (left, right), key=lambda row: row.observation_id,
            )
            values = {
                "pair_id": cell.pair_id, "arm_id": cell.arm_id,
                "left_observation_id": first.observation_id,
                "right_observation_id": second.observation_id,
                "common_before_semantic_state_id": (
                    first.before_key.semantic_state_id
                ),
                "common_endpoint_semantic_state_id": (
                    first.endpoint_key.semantic_state_id
                ),
                "left_presentation_state_id": (
                    first.endpoint_key.presentation_state_id
                ),
                "right_presentation_state_id": (
                    second.endpoint_key.presentation_state_id
                ),
                "left_path_ids": first.parse_path_ids,
                "right_path_ids": second.parse_path_ids,
                "zero_difference_entries": difference,
                "exact_729_replay": not difference,
                "executable": False,
                "fed_back_into_grammar": False,
            }
            output.append(_create_bound(
                AmbiguityRelation, values, "relation_id",
            ))
    return tuple(sorted(output, key=lambda row: row.relation_id))


def _collect_parse_observations(composition: object) -> tuple[ParseObservation, ...]:
    from u3_plan24_lift import (
        prefix_context_block_attempt, replay_atomic_arm,
        replay_ordered_arm_detail,
    )

    interface = composition.source_interface
    foundation = interface.foundation
    consumers = {row.row_id: row for row in interface.consumer_operands}
    charts = {row.row_id: row for row in interface.chart_operands}
    traces = {
        (row.pair_id, row.order): row for row in composition.ordered_traces
    }
    slots = {row.pair_id: row for row in composition.pair_slots}
    admissibilities = {
        row.arm_id: row for row in interface.prefix_admissibilities
    }
    output = []
    for pair in sorted(interface.pair_cells, key=lambda row: row.pair_id):
        consumer = consumers[pair.consumer_row_id]
        chart = charts[pair.chart_row_id]
        for prefix in sorted(interface.prefixes, key=lambda row: row.arm_id):
            admissibility = admissibilities[prefix.arm_id]
            if admissibility.status == "context_blocked":
                state_key = TypedStateKey.from_state(
                    prefix, chart_resources=None,
                )
                for mode in ("R_then_X", "X_then_R"):
                    trace = traces[(pair.pair_id, mode)]
                    attempt = prefix_context_block_attempt(
                        prefix, admissibility, chart,
                        pair_id=pair.pair_id, mode=mode,
                        common_trace_id=trace.trace_id,
                        foundation=foundation,
                    )
                    token = stable_digest({
                        "schema": "plan24_blocked_prefix_parse_v1",
                        "prefix_admissibility_id": (
                            admissibility.admissibility_id
                        ),
                        "attempt_id": attempt.attempt_id,
                    })
                    output.append(ParseObservation.create(
                        pair_id=pair.pair_id, arm_id=prefix.arm_id,
                        mode=mode, atomic_variant_id=None,
                        status="context_obstruction",
                        before_key=state_key, endpoint_key=state_key,
                        parse_path_ids=tuple(prefix.path_ids) + (token,),
                        missing_witness_ids=(), collision_columns=(),
                        failure_reason=admissibility.reason,
                        exact_729_replay=attempt.exact_729_replay,
                    ))
                slot = slots[pair.pair_id]
                attempt = prefix_context_block_attempt(
                    prefix, admissibility, chart,
                    pair_id=pair.pair_id, mode="atomic",
                    atomic_slot=slot, foundation=foundation,
                )
                for variant in slot.variants:
                    token = stable_digest({
                        "schema": "plan24_blocked_prefix_parse_v1",
                        "prefix_admissibility_id": (
                            admissibility.admissibility_id
                        ),
                        "attempt_id": attempt.attempt_id,
                        "variant_id": variant.variant_id,
                    })
                    output.append(ParseObservation.create(
                        pair_id=pair.pair_id, arm_id=prefix.arm_id,
                        mode="atomic",
                        atomic_variant_id=variant.variant_id,
                        status="context_obstruction",
                        before_key=state_key, endpoint_key=state_key,
                        parse_path_ids=tuple(prefix.path_ids) + (token,),
                        missing_witness_ids=(), collision_columns=(),
                        failure_reason=admissibility.reason,
                        exact_729_replay=variant.exact_729_replay,
                    ))
                continue
            for mode in ("R_then_X", "X_then_R"):
                detail = replay_ordered_arm_detail(
                    prefix, consumer, chart, order=mode,
                    pair_id=pair.pair_id,
                    common_trace_id=traces[(pair.pair_id, mode)].trace_id,
                    prefix_admissibility=admissibility,
                    foundation=foundation,
                )
                success = detail.attempt.status == "conditional_suffix"
                endpoint = (
                    detail.repair.state if success and detail.repair is not None
                    else detail.seam_state
                )
                _require(endpoint is not None,
                         "successful ordered parse lost its endpoint state")
                presentation_token = stable_digest({
                    "schema": "plan24_ordered_parse_presentation_v1",
                    "trace_id": traces[(pair.pair_id, mode)].trace_id,
                    "step_ids": list(detail.attempt.step_ids),
                    "gauge_adapter_ids": list(
                        detail.attempt.gauge_adapter_ids
                    ),
                })
                parse_ids = tuple(endpoint.path_ids) + (presentation_token,)
                output.append(ParseObservation.create(
                    pair_id=pair.pair_id, arm_id=prefix.arm_id,
                    mode=mode, atomic_variant_id=None,
                    status=detail.attempt.status,
                    before_key=TypedStateKey.from_state(
                        detail.before, chart_resources=chart.chart_resources,
                    ),
                    endpoint_key=TypedStateKey.from_state(
                        endpoint, chart_resources=chart.chart_resources,
                    ),
                    parse_path_ids=parse_ids,
                    missing_witness_ids=tuple(sorted(
                        row.term_sha256 for row in detail.attempt.missing_terms
                    )),
                    collision_columns=detail.attempt.collision_columns,
                    failure_reason=(
                        None if success else next((
                            row.reason for row in detail.transitions
                            if row.step.status == "blocked"
                        ), detail.repair.reason if detail.repair is not None
                           else detail.attempt.failed_stage)
                    ),
                    exact_729_replay=detail.attempt.exact_729_replay,
                ))

            slot = slots[pair.pair_id]
            replay = replay_atomic_arm(
                prefix, slot, chart, pair_id=pair.pair_id,
                prefix_admissibility=admissibility,
                foundation=foundation,
            )
            for result in replay.variants:
                success = result.status == "conditional_suffix"
                endpoint = result.after if success else result.seam_state
                _require(endpoint is not None,
                         "successful atomic variant lost its endpoint state")
                variant = next(
                    row for row in slot.variants
                    if row.variant_id == result.variant_id
                )
                presentation_token = stable_digest({
                    "schema": "plan24_atomic_parse_presentation_v1",
                    "slot_id": slot.slot_id,
                    "variant_id": result.variant_id,
                    "result_id": result.result_id,
                    "gauge_adapter_ids": [
                        row.adapter_id for row in result.gauge_adapters
                    ],
                    "cancellation_edge_ids": [
                        row.edge_id for row in variant.cancellation_edges
                    ],
                })
                parse_ids = tuple(endpoint.path_ids) + (presentation_token,)
                output.append(ParseObservation.create(
                    pair_id=pair.pair_id, arm_id=prefix.arm_id,
                    mode="atomic", atomic_variant_id=result.variant_id,
                    status=result.status,
                    before_key=TypedStateKey.from_state(
                        replay.before, chart_resources=chart.chart_resources,
                    ),
                    endpoint_key=TypedStateKey.from_state(
                        endpoint, chart_resources=chart.chart_resources,
                    ),
                    parse_path_ids=parse_ids,
                    missing_witness_ids=tuple(sorted(
                        row.term_sha256 for row in result.missing_terms
                    )),
                    collision_columns=result.collision_columns,
                    failure_reason=None if success else result.reason,
                    exact_729_replay=variant.exact_729_replay,
                ))
    return tuple(sorted(output, key=lambda row: row.observation_id))


@dataclass(frozen=True, slots=True)
class Plan24DiagnosticAtlas:
    interface_atlas_id: str
    composition_atlas_id: str
    arm_audits: tuple[ArmContextAudit, ...]
    star_equalities: tuple[StarEqualityAudit, ...]
    cocycle_identities: tuple[CocycleIdentity, ...]
    comparison_cells: tuple[ComparisonCell, ...]
    ambiguity_relations: tuple[AmbiguityRelation, ...]
    atlas_id: str

    def __post_init__(self) -> None:
        pair_arm_keys = {
            (row.pair_id, row.arm_id) for row in self.comparison_cells
        }
        _require(
            _valid_id(self.interface_atlas_id)
            and _valid_id(self.composition_atlas_id)
            and len(self.arm_audits) == EXPECTED_ARM_AUDITS
            and len(self.star_equalities) == EXPECTED_STAR_EQUALITIES
            and len(self.cocycle_identities) == EXPECTED_COCYCLE_IDENTITIES
            and len(self.comparison_cells) == EXPECTED_COMPARISON_CELLS
            and len(pair_arm_keys) == EXPECTED_COMPARISON_CELLS
            and len({pair for pair, _arm in pair_arm_keys}) == 12
            and len({arm for _pair, arm in pair_arm_keys}) == 7
            and sum(len(row.companion_audits) for row in self.arm_audits) == 21
            and all(not row.executable for row in self.star_equalities)
            and all(not row.executable for row in self.cocycle_identities)
            and all(
                not row.executable and not row.fed_back_into_grammar
                for row in self.ambiguity_relations
            )
            and self.atlas_id == stable_digest(self._payload()),
            "diagnostic atlas lost a fixed row family or observational boundary",
        )

    @property
    def parse_observation_count(self) -> int:
        return sum(len(row.observations) for row in self.comparison_cells)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_diagnostic_atlas_v1",
            "interface_atlas_id": self.interface_atlas_id,
            "composition_atlas_id": self.composition_atlas_id,
            "arm_audit_ids": [row.audit_id for row in self.arm_audits],
            "star_equality_ids": [row.audit_id for row in self.star_equalities],
            "cocycle_ids": [row.cocycle_id for row in self.cocycle_identities],
            "comparison_cell_ids": [row.cell_id for row in self.comparison_cells],
            "ambiguity_relation_ids": [
                row.relation_id for row in self.ambiguity_relations
            ],
        }

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        classifications = Counter(
            label for row in self.comparison_cells
            for label in row.classifications
        )
        seam_kinds = Counter(
            seam.match_kind for arm in self.arm_audits
            for seam in arm.seam_audits
        )
        cooutputs = Counter(
            len(row.cooutput_occurrence_ids) for row in self.arm_audits
        )
        parse_modes = Counter(
            observation.mode for row in self.comparison_cells
            for observation in row.observations
        )
        data = {
            **self._payload(),
            "arm_audit_count": len(self.arm_audits),
            "companion_audit_count": sum(
                len(row.companion_audits) for row in self.arm_audits
            ),
            "arm_seam_count": sum(
                len(row.seam_audits) for row in self.arm_audits
            ),
            "arm_seam_match_histogram": dict(sorted(seam_kinds.items())),
            "visible_cooutput_count_histogram": {
                str(key): value for key, value in sorted(cooutputs.items())
            },
            "star_equality_count": len(self.star_equalities),
            "potential_edge_count": EXPECTED_STAR_EQUALITIES,
            "cocycle_identity_count": len(self.cocycle_identities),
            "comparison_cell_count": len(self.comparison_cells),
            "parse_observation_count": self.parse_observation_count,
            "parse_mode_histogram": dict(sorted(parse_modes.items())),
            "ambiguity_relation_count": len(self.ambiguity_relations),
            "ambiguity_status": (
                "replayable_zero_differences"
                if self.ambiguity_relations else "none_observed"
            ),
            "classification_histogram": dict(sorted(classifications.items())),
            "ambiguities_feed_grammar": False,
            "atlas_id": self.atlas_id,
        }
        if include_rows:
            data.update({
                "arm_audits": [row.to_data() for row in self.arm_audits],
                "star_equalities": [row.to_data() for row in self.star_equalities],
                "cocycle_identities": [
                    row.to_data() for row in self.cocycle_identities
                ],
                "comparison_cells": [
                    row.to_data(include_observations=True)
                    for row in self.comparison_cells
                ],
                "ambiguity_relations": [
                    row.to_data() for row in self.ambiguity_relations
                ],
            })
        return data


def compile_diagnostic_atlas(
    composition: object | None = None,
) -> Plan24DiagnosticAtlas:
    """Compile the full live diagnostic atlas; callers may share a cache."""

    if composition is None:
        from u3_plan24_composition import compile_composition_atlas
        composition = compile_composition_atlas()
    interface = getattr(composition, "source_interface")
    arm_audits = audit_arm_contexts(interface)
    stars = bind_star_equalities(interface)
    cocycles = derive_cocycle_identities(interface.source_cut_atlas.cuts)
    observations = _collect_parse_observations(composition)
    comparisons = build_comparison_cells(interface.pair_cells, observations)
    _require(
        len(comparisons) == EXPECTED_COMPARISON_CELLS
        and {row.arm_id for row in comparisons}
        == {row.arm_id for row in interface.prefixes},
        "comparison chart is not the complete 12-pair by seven-arm product",
    )
    ambiguities = discover_ambiguities(comparisons)
    values = {
        "interface_atlas_id": interface.atlas_id,
        "composition_atlas_id": composition.atlas_id,
        "arm_audits": arm_audits,
        "star_equalities": stars,
        "cocycle_identities": cocycles,
        "comparison_cells": comparisons,
        "ambiguity_relations": ambiguities,
    }
    return _create_bound(Plan24DiagnosticAtlas, values, "atlas_id")


def diagnostic_report(*, include_rows: bool = False) -> dict[str, object]:
    return compile_diagnostic_atlas().to_data(include_rows=include_rows)


__all__ = [
    "AmbiguityRelation", "ArmContextAudit", "COMPARISON_VOCABULARY",
    "CocycleIdentity", "ComparisonCell", "CompanionAudit",
    "EXPECTED_ARM_AUDITS", "EXPECTED_COCYCLE_IDENTITIES",
    "EXPECTED_COMPARISON_CELLS", "EXPECTED_STAR_EQUALITIES",
    "ParseObservation", "Plan24DiagnosticAtlas", "Plan24DiagnosticError",
    "StarEqualityAudit", "TypedStateKey", "WitnessSeamAudit",
    "audit_arm_contexts", "bind_star_equalities", "build_comparison_cells",
    "compile_diagnostic_atlas", "derive_cocycle_identities",
    "diagnostic_report", "discover_ambiguities",
]
