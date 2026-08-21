#!/usr/bin/env python3
"""Immutable records for literal-d602 grounding in Plan 26.

These records preserve literal witnesses and complete signed factors.  Stable
digests are content addresses only; constructors replay the mathematical
equalities before accepting a row.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Mapping, Sequence

from plan14_records import add_sparse
from plan17_records import TermWitness, term_sum
from plan22_records import SourceOwnerBinding, full_witness_class_id
from u3_branch import stable_digest
from u3_plan14_atoms import ExactPresentationTerm


MATCH_DISPOSITIONS = (
    "exact_full_witness", "gauge_equivalent", "termkey_only",
    "support_only", "no_incidence",
)
DECISION_RECOMMENDATIONS = {
    "P": "plan27_resume_literal_d602_grounding_cursor",
    "A": "plan27_integrate_complete_cominimal_grounded_k4_family",
    "B": "plan27_solve_grounded_post_k4_tail_frontier",
    "C": "plan27_solve_grounded_k4_input_frontier",
    "D": "plan27_test_bounded_supplier_k4_fused_critical_pairs",
    "E": "plan27_add_one_target_restricted_supplier_layer",
    "F": "plan27_test_rational_nonunit_d602_coefficient_fiber",
    "G": "plan27_widen_one_measured_d602_geometric_axis",
}
POPULATION_ORDER = ("I", "E", "S", "M", "K", "Z")
Corner = tuple[tuple[int, int], tuple[int, int], tuple[int, int]]


class Plan26RecordError(ValueError):
    """A grounding handoff, signed relation, or decision is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan26RecordError(message)


def valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _witness_key(row: TermWitness) -> tuple[object, ...]:
    return row.term_key, full_witness_class_id(row), row.term_sha256


def canonical_witnesses(
    rows: Sequence[TermWitness], *, allow_empty: bool = True,
) -> tuple[TermWitness, ...]:
    values = tuple(rows)
    _require(
        (allow_empty or bool(values))
        and all(type(row) is TermWitness for row in values)
        and values == tuple(sorted(values, key=_witness_key)),
        "full-witness multiset is empty or noncanonical",
    )
    return values


def _operation_id(operation: object) -> str:
    value = getattr(operation, "operation_id", None)
    _require(valid_id(value), "operation has no exact stable identity")
    return str(value)


def _operation_side(operation: object, name: str) -> tuple[TermWitness, ...]:
    rows = tuple(getattr(operation, name, ()))
    return canonical_witnesses(rows, allow_empty=False)


@dataclass(frozen=True, slots=True)
class NativeContext:
    root_id: str
    chart_operation_id: str
    consumer_operation_id: str
    pair_id: str
    mode: str
    context_id: str

    def __post_init__(self) -> None:
        _require(
            all(valid_id(row) for row in (
                self.root_id, self.chart_operation_id,
                self.consumer_operation_id, self.pair_id,
            ))
            and self.mode in {"R_then_X", "X_then_R", "atomic"}
            and self.context_id == stable_digest(self._payload()),
            "native chart/mode context is malformed",
        )

    @classmethod
    def create(cls, root: object) -> "NativeContext":
        values = {
            "root_id": str(getattr(root, "root_id")),
            "chart_operation_id": str(getattr(root, "chart_operation_id")),
            "consumer_operation_id": str(getattr(root, "consumer_operation_id")),
            "pair_id": str(getattr(root, "pair_id")),
            "mode": str(getattr(root, "mode")),
        }
        return cls(**values, context_id=stable_digest({
            "schema": "plan26_native_context_v1", **values,
        }))

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan26_native_context_v1",
            "root_id": self.root_id,
            "chart_operation_id": self.chart_operation_id,
            "consumer_operation_id": self.consumer_operation_id,
            "pair_id": self.pair_id,
            "mode": self.mode,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "context_id": self.context_id}


@dataclass(frozen=True, slots=True)
class GroundingHandoff:
    """Exact Plan-25/23 boundary plus runtime objects needed downstream."""

    alias_atlas_id: str
    ingress_foundation_id: str
    cut_id: str
    target_witness: TermWitness
    formal_obligation_id: str
    formal_owner_id: str
    minimum_overlap_word: str
    supporting_corners: tuple[Corner, ...]
    source_owner_bindings: tuple[SourceOwnerBinding, ...]
    protected_m_witness: TermWitness
    protected_m_owner: str
    protected_source_occurrence_id: str
    source_future_id: str
    source_state_id: str
    source_core_id: str
    source_lane: str
    source_boundary_entries: tuple[tuple[int, int], ...]
    source_goal_pairs: tuple[tuple[int, int], ...]
    source_peak_weight: int
    plan25_formal_control_ids: tuple[str, ...]
    plan25_control_operation_ids: tuple[str, ...]
    plan25_control_prefix_ids: tuple[tuple[str, str], ...]
    plan25_reclassification_root_ids: tuple[str, ...]
    collapsed_operation_id: str
    expanded_operation_ids: tuple[str, str, str]
    chart_operation_ids: tuple[str, ...]
    repair_operation_id: str
    contexts: tuple[NativeContext, ...]
    service_ids: tuple[str, ...]
    repair_input_witness: TermWitness
    # Runtime-only authorities.  The payload above is sufficient to detect
    # accidental substitution but downstream replay uses these literal rows.
    cut: object = field(compare=False, repr=False)
    formal_obligation: object = field(compare=False, repr=False)
    source_state: object = field(compare=False, repr=False)
    collapsed_operation: object = field(compare=False, repr=False)
    expanded_operations: tuple[object, object, object] = field(
        compare=False, repr=False,
    )
    chart_operations: tuple[object, ...] = field(compare=False, repr=False)
    repair_operation: object = field(compare=False, repr=False)
    services: tuple[object, ...] = field(compare=False, repr=False)
    chart_operands: tuple[object, ...] = field(compare=False, repr=False)
    owner_no_go: object = field(compare=False, repr=False)
    protected_source_occurrence: object = field(compare=False, repr=False)
    plan25_formal_controls: tuple[object, ...] = field(compare=False, repr=False)
    plan25_control_operations: tuple[object, ...] = field(compare=False, repr=False)
    plan25_control_prefixes: tuple[object, ...] = field(compare=False, repr=False)
    plan25_reclassification_roots: tuple[object, ...] = field(
        compare=False, repr=False,
    )
    handoff_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "GroundingHandoff":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "handoff_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "handoff_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        source = tuple(sorted(self.source_owner_bindings, key=lambda row: (
            _witness_key(row.witness), row.owners, row.origin,
        )))
        corners = tuple(sorted(set(self.supporting_corners)))
        collapsed_required = _operation_side(
            self.collapsed_operation, "required_terms",
        )
        collapsed_produced = _operation_side(
            self.collapsed_operation, "produced_terms",
        )
        source_view = getattr(self.source_state, "view", self.source_state)
        tagged_source = tuple(getattr(source_view, "terms", ()))
        _require(
            all(valid_id(row) for row in (
                self.alias_atlas_id, self.ingress_foundation_id, self.cut_id,
                self.target_witness.term_sha256, self.formal_obligation_id,
                self.collapsed_operation_id, self.repair_operation_id,
                self.protected_source_occurrence_id, self.source_future_id,
                self.source_state_id,
            ))
            and type(self.formal_owner_id) is str and self.formal_owner_id
            and type(self.minimum_overlap_word) is str
            and self.minimum_overlap_word == "221"
            and self.supporting_corners == corners and corners
            and self.source_owner_bindings == source and source
            and self.target_witness
            == getattr(self.formal_obligation, "witness", None)
            == getattr(self.cut, "missing_witness", None)
            and self.formal_obligation_id
            == getattr(self.formal_obligation, "obligation_id", None)
            and self.formal_owner_id
            == getattr(self.formal_obligation, "formal_owner_id", None)
            and all(
                row.witness != self.target_witness
                and row.witness.column != self.target_witness.column
                for row in source
            )
            and self.protected_m_witness.term_sha256
            != self.target_witness.term_sha256
            and self.protected_m_owner
            in next(row.owners for row in source
                    if row.witness == self.protected_m_witness)
            and self.protected_source_occurrence_id
            == getattr(self.protected_source_occurrence, "occurrence_id", None)
            and getattr(self.protected_source_occurrence, "witness", None)
            == self.protected_m_witness
            and tuple(getattr(
                self.protected_source_occurrence, "owners", (),
            )) == (self.protected_m_owner,)
            and type(self.source_core_id) is str and self.source_core_id
            and type(self.source_lane) is str and self.source_lane
            and self.source_boundary_entries
            == tuple(sorted(self.source_boundary_entries))
            and self.source_goal_pairs
            == tuple(sorted(set(self.source_goal_pairs)))
            and type(self.source_peak_weight) is int
            and self.source_peak_weight >= len(source)
            and (
                not tagged_source
                or Counter((row.witness.term_sha256, tuple(row.owners))
                           for row in tagged_source)
                == Counter((row.witness.term_sha256, tuple(row.owners))
                           for row in source)
                and self.source_future_id
                == getattr(source_view, "source_future_id", None)
                and self.source_state_id
                == getattr(source_view, "source_state_id", None)
                and self.source_core_id
                == getattr(source_view, "core_id", None)
                and self.source_lane
                == getattr(source_view, "lane", None)
                and self.source_boundary_entries
                == tuple(getattr(source_view, "boundary_entries", ()))
                and self.source_goal_pairs
                == tuple(getattr(source_view, "goal_pairs", ()))
                and self.source_peak_weight
                == int(getattr(source_view, "peak_weight", -1))
            )
            and self.plan25_formal_control_ids == tuple(sorted(set(
                self.plan25_formal_control_ids
            )))
            and self.plan25_control_operation_ids == tuple(sorted(set(
                self.plan25_control_operation_ids
            )))
            and self.plan25_formal_control_ids == tuple(sorted(
                str(getattr(row, "control_id"))
                for row in self.plan25_formal_controls
            ))
            and self.plan25_control_operation_ids == tuple(sorted(
                _operation_id(row) for row in self.plan25_control_operations
            ))
            and self.plan25_control_prefix_ids == tuple(sorted(
                (str(getattr(row, "arm_id")), str(getattr(row, "state_id")))
                for row in self.plan25_control_prefixes
            ))
            and len(self.plan25_control_prefix_ids) == (
                6 if self.plan25_formal_control_ids else 0
            )
            and len({arm_id for arm_id, _state_id
                     in self.plan25_control_prefix_ids})
            == len(self.plan25_control_prefix_ids)
            and self.plan25_reclassification_root_ids == tuple(sorted(
                str(getattr(row, "root_id"))
                for row in self.plan25_reclassification_roots
            ))
            and len(self.plan25_reclassification_root_ids) == (
                24 if self.plan25_formal_control_ids else 0
            )
            and all(getattr(row, "mode") in {"R_then_X", "X_then_R"}
                    for row in self.plan25_reclassification_roots)
            and self.collapsed_operation_id
            == _operation_id(self.collapsed_operation)
            and sum(row == self.target_witness for row in collapsed_required) == 1
            and len(collapsed_required) == 2 and len(collapsed_produced) == 1
            and term_sum(collapsed_required) == term_sum(collapsed_produced)
            and self.expanded_operation_ids
            == tuple(_operation_id(row) for row in self.expanded_operations)
            and self.chart_operation_ids
            == tuple(sorted(_operation_id(row) for row in self.chart_operations))
            and len(self.chart_operation_ids) == 4
            and self.repair_operation_id == _operation_id(self.repair_operation)
            and tuple(sorted(
                _operation_id(row) for row in self.chart_operands
            )) == self.chart_operation_ids
            and bool(getattr(
                self.owner_no_go, "singleton_restoration_impossible", False,
            ))
            and self.contexts == tuple(sorted(
                self.contexts, key=lambda row: row.context_id,
            )) and len(self.contexts) == 12
            and {row.chart_operation_id for row in self.contexts}
            == set(self.chart_operation_ids)
            and self.service_ids == tuple(sorted(set(self.service_ids)))
            and len(self.service_ids) == len(self.services)
            and self.service_ids == tuple(sorted(
                str(getattr(row, "service_id")) for row in self.services
            ))
            and self.repair_input_witness.column == self.target_witness.column
            and self.repair_input_witness != self.target_witness
            and self.handoff_id == stable_digest(self._payload()),
            "literal grounding handoff changed an identity or temporal fact",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan26_grounding_handoff_v1",
            "alias_atlas_id": self.alias_atlas_id,
            "ingress_foundation_id": self.ingress_foundation_id,
            "cut_id": self.cut_id,
            "target_witness": self.target_witness.to_data(),
            "formal_obligation_id": self.formal_obligation_id,
            "formal_owner_id": self.formal_owner_id,
            "minimum_overlap_word": self.minimum_overlap_word,
            "supporting_corners": [
                [list(pair) for pair in corner]
                for corner in self.supporting_corners
            ],
            "source_owner_bindings": [
                row.to_data() for row in self.source_owner_bindings
            ],
            "protected_m_witness": self.protected_m_witness.to_data(),
            "protected_m_owner": self.protected_m_owner,
            "protected_source_occurrence_id": (
                self.protected_source_occurrence_id
            ),
            "source_future_id": self.source_future_id,
            "source_state_id": self.source_state_id,
            "source_core_id": self.source_core_id,
            "source_lane": self.source_lane,
            "source_boundary_entries": [
                list(row) for row in self.source_boundary_entries
            ],
            "source_goal_pairs": [list(row) for row in self.source_goal_pairs],
            "source_peak_weight": self.source_peak_weight,
            "plan25_formal_control_ids": list(
                self.plan25_formal_control_ids
            ),
            "plan25_control_operation_ids": list(
                self.plan25_control_operation_ids
            ),
            "plan25_control_prefix_ids": [list(row)
                                          for row in self.plan25_control_prefix_ids],
            "plan25_reclassification_root_ids": list(
                self.plan25_reclassification_root_ids
            ),
            "collapsed_operation_id": self.collapsed_operation_id,
            "expanded_operation_ids": list(self.expanded_operation_ids),
            "chart_operation_ids": list(self.chart_operation_ids),
            "repair_operation_id": self.repair_operation_id,
            "contexts": [row.to_data() for row in self.contexts],
            "service_ids": list(self.service_ids),
            "repair_input_witness": self.repair_input_witness.to_data(),
        }

    def to_data(self, *, include_source: bool = False) -> dict[str, object]:
        data = {**self._payload(), "handoff_id": self.handoff_id,
                "source_count": len(self.source_owner_bindings),
                "service_count": len(self.service_ids),
                "context_count": len(self.contexts)}
        if not include_source:
            data["source_owner_bindings_sha256"] = stable_digest(
                data["source_owner_bindings"]
            )
            data["source_owner_bindings"] = []
        return data

    @property
    def fixed_repair(self) -> object:
        """Compatibility name used by the bounded connector/replay layers."""

        return self.repair_operation


@dataclass(frozen=True, slots=True)
class SignedTargetRelation:
    shell_id: str
    target_witness: TermWitness
    schedule_row_id: str
    schedule_ordinal: int
    corner: Corner
    overlap_word: str
    local_atom_index: int
    signing_class_id: str
    signing_ordinal: int
    representative_solution: int
    variable_count: int
    equation_rank: int
    operational_orientation: int
    presentation_terms: tuple[
        ExactPresentationTerm, ExactPresentationTerm, ExactPresentationTerm
    ]
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    endpoint_disposition: str
    target_side: str
    target_multiplicity: int
    source_present: tuple[SourceOwnerBinding, ...]
    missing_from_source: tuple[TermWitness, ...]
    extra_produced_terms: tuple[TermWitness, ...]
    exact_zero: bool
    provenance_ids: tuple[str, ...]
    relation_id: str

    @classmethod
    def create(cls, **values: object) -> "SignedTargetRelation":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "relation_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "relation_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        required = canonical_witnesses(self.required_terms, allow_empty=False)
        produced = canonical_witnesses(self.produced_terms, allow_empty=False)
        missing = canonical_witnesses(self.missing_from_source)
        extras = canonical_witnesses(self.extra_produced_terms)
        required_counts = Counter(row.term_sha256 for row in required)
        present_counts = Counter(
            row.witness.term_sha256 for row in self.source_present
        )
        missing_counts = Counter(row.term_sha256 for row in missing)
        from u3_plan23_synthesis import classify_endpoint

        target_endpoints = tuple(
            row for row in required + produced
            if row.column == self.target_witness.column
        )
        target_terms = tuple(
            row for row in self.presentation_terms
            if row.column_index == self.target_witness.column
        )
        _require(
            valid_id(self.shell_id) and valid_id(self.schedule_row_id)
            and type(self.target_witness) is TermWitness
            and type(self.schedule_ordinal) is int and self.schedule_ordinal >= 0
            and self.overlap_word == "221"
            and type(self.local_atom_index) is int
            and 0 <= self.local_atom_index < 3_000
            and valid_id(self.signing_class_id)
            and self.signing_ordinal >= 0
            and self.representative_solution >= 0
            and 0 <= self.equation_rank < self.variable_count
            and self.operational_orientation in {-1, 1}
            and len(self.presentation_terms) == 3
            and not add_sparse(*(
                row.signed_entries for row in self.presentation_terms
            ))
            and self.required_terms == required
            and self.produced_terms == produced
            and term_sum(required) == term_sum(produced)
            and self.endpoint_disposition in MATCH_DISPOSITIONS[:-1]
            and len(target_endpoints) == 1
            and self.endpoint_disposition
            == classify_endpoint(self.target_witness, target_endpoints[0])
            and self.target_side in {"required", "produced"}
            and (target_endpoints[0] in produced)
            == (self.target_side == "produced")
            and self.target_multiplicity == 1
            and self.source_present == tuple(sorted(
                self.source_present,
                key=lambda row: (_witness_key(row.witness), row.owners),
            ))
            and present_counts + missing_counts == required_counts
            and self.missing_from_source == missing
            and self.extra_produced_terms == extras
            and self.exact_zero
            and self.provenance_ids == tuple(sorted(set(self.provenance_ids)))
            and self.provenance_ids
            and target_terms
            and self.relation_id == stable_digest(self._payload()),
            "signed target relation lost factors, sides, or source multiplicity",
        )

    @property
    def orientation(self) -> str:
        return "toward_target" if self.target_side == "produced" else "away_from_target"

    @property
    def literal_target_producer(self) -> bool:
        return (
            self.endpoint_disposition == "exact_full_witness"
            and self.target_side == "produced"
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan26_signed_target_relation_v1",
            "shell_id": self.shell_id,
            "target_witness": self.target_witness.to_data(),
            "schedule_row_id": self.schedule_row_id,
            "schedule_ordinal": self.schedule_ordinal,
            "corner": [list(pair) for pair in self.corner],
            "overlap_word": self.overlap_word,
            "local_atom_index": self.local_atom_index,
            "signing_class_id": self.signing_class_id,
            "signing_ordinal": self.signing_ordinal,
            "representative_solution": self.representative_solution,
            "variable_count": self.variable_count,
            "equation_rank": self.equation_rank,
            "operational_orientation": self.operational_orientation,
            "presentation_terms": [row.to_data() for row in self.presentation_terms],
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "endpoint_disposition": self.endpoint_disposition,
            "target_side": self.target_side,
            "target_multiplicity": self.target_multiplicity,
            "source_present": [row.to_data() for row in self.source_present],
            "missing_from_source": [row.to_data() for row in self.missing_from_source],
            "extra_produced_terms": [row.to_data() for row in self.extra_produced_terms],
            "exact_zero": self.exact_zero,
            "provenance_ids": list(self.provenance_ids),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "orientation": self.orientation,
                "literal_target_producer": self.literal_target_producer,
                "relation_id": self.relation_id}


@dataclass(frozen=True, slots=True)
class LiteralShellCursor:
    domain_id: str
    schedule_id: str
    next_ordinal: int
    next_relation_id: str
    processed_prefix_id: str
    maximum_candidates: int
    cursor_id: str

    def __post_init__(self) -> None:
        _require(
            all(valid_id(row) for row in (
                self.domain_id, self.schedule_id, self.next_relation_id,
                self.processed_prefix_id,
            ))
            and self.next_ordinal >= 0
            and self.maximum_candidates == self.next_ordinal
            and self.cursor_id == stable_digest(self._payload()),
            "literal shell cursor is not an inclusive bound prefix",
        )

    @classmethod
    def create(cls, **values: object) -> "LiteralShellCursor":
        payload = {"schema": "plan26_literal_shell_cursor_v1", **values}
        return cls(**values, cursor_id=stable_digest(payload))

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan26_literal_shell_cursor_v1",
            "domain_id": self.domain_id,
            "schedule_id": self.schedule_id,
            "next_ordinal": self.next_ordinal,
            "next_relation_id": self.next_relation_id,
            "processed_prefix_id": self.processed_prefix_id,
            "maximum_candidates": self.maximum_candidates,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "cursor_id": self.cursor_id}


@dataclass(frozen=True, slots=True)
class LiteralShellResult:
    handoff_id: str
    shell_id: str
    target_witness: TermWitness
    support_schedule: tuple[object, ...]
    support_schedule_id: str
    relations: tuple[SignedTargetRelation, ...]
    total_relation_count: int
    disposition_counts: tuple[tuple[str, int], ...]
    cursor: LiteralShellCursor | None
    result_id: str

    @classmethod
    def create(cls, **values: object) -> "LiteralShellResult":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "result_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "result_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        _require(
            valid_id(self.handoff_id) and valid_id(self.shell_id)
            and valid_id(self.support_schedule_id)
            and self.support_schedule_id == stable_digest([
                getattr(row, "to_data")() for row in self.support_schedule
            ])
            and self.relations == tuple(sorted(
                self.relations, key=lambda row: row.schedule_ordinal,
            ))
            and len({row.relation_id for row in self.relations})
            == len(self.relations)
            and all(row.shell_id == self.shell_id for row in self.relations)
            and self.total_relation_count >= len(self.relations)
            and self.disposition_counts == tuple(sorted(self.disposition_counts))
            and {name for name, _ in self.disposition_counts}
            == set(MATCH_DISPOSITIONS)
            and all(type(count) is int and count >= 0
                    for _, count in self.disposition_counts)
            and ((self.cursor is None
                  and len(self.relations) == self.total_relation_count)
                 or (self.cursor is not None
                     and len(self.relations) == self.cursor.next_ordinal
                     < self.total_relation_count))
            and self.result_id == stable_digest(self._payload()),
            "literal shell result has incomplete or inconsistent coverage",
        )

    @property
    def complete(self) -> bool:
        return self.cursor is None

    @property
    def incident_supports(self) -> tuple[object, ...]:
        return tuple(row for row in self.support_schedule
                     if getattr(row, "target_support_incident", False))

    @property
    def exact_toward_target(self) -> tuple[SignedTargetRelation, ...]:
        return tuple(row for row in self.relations if row.literal_target_producer)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan26_literal_shell_result_v1",
            "handoff_id": self.handoff_id,
            "shell_id": self.shell_id,
            "target_witness": self.target_witness.to_data(),
            "support_schedule_id": self.support_schedule_id,
            "support_row_ids": [getattr(row, "row_id")
                                for row in self.support_schedule],
            "relations": [row.to_data() for row in self.relations],
            "total_relation_count": self.total_relation_count,
            "disposition_counts": [list(row) for row in self.disposition_counts],
            "cursor": None if self.cursor is None else self.cursor.to_data(),
        }

    def to_data(self, *, include_rows: bool = True) -> dict[str, object]:
        data = {**self._payload(), "complete": self.complete,
                "support_schedule_count": len(self.support_schedule),
                "incident_support_count": len(self.incident_supports),
                "exact_toward_target_count": len(self.exact_toward_target),
                "result_id": self.result_id}
        if not include_rows:
            data["relation_rows_sha256"] = stable_digest(data["relations"])
            data["relations"] = []
        return data


@dataclass(frozen=True, slots=True)
class Plan26Decision:
    code: str
    recommendation: str
    populations: tuple[tuple[str, int], ...]
    frontier_ids: tuple[str, ...]
    complete: bool
    decision_id: str

    def __post_init__(self) -> None:
        _require(
            self.code in DECISION_RECOMMENDATIONS
            and self.recommendation == DECISION_RECOMMENDATIONS[self.code]
            and tuple(name for name, _ in self.populations)
            == POPULATION_ORDER
            and all(type(count) is int and count >= 0
                    for _, count in self.populations)
            and self.frontier_ids == tuple(sorted(set(self.frontier_ids)))
            and all(valid_id(row) for row in self.frontier_ids)
            and type(self.complete) is bool
            and (self.code == "P") == (not self.complete)
            and self.decision_id == stable_digest(self._payload()),
            "Plan-26 decision does not implement the total I/E/S/M/K/Z ladder",
        )

    @classmethod
    def create(cls, **values: object) -> "Plan26Decision":
        payload = {"schema": "plan26_decision_v1", **values}
        return cls(**values, decision_id=stable_digest(payload))

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan26_decision_v1",
            "code": self.code,
            "recommendation": self.recommendation,
            "populations": [list(row) for row in self.populations],
            "frontier_ids": list(self.frontier_ids),
            "complete": self.complete,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "decision_id": self.decision_id}


@dataclass(frozen=True, slots=True)
class GroundingAnalysis:
    shell_result_id: str
    connector_atlas_id: str
    replay_atlas_id: str
    population_ids: tuple[tuple[str, tuple[str, ...]], ...]
    failure_counts: tuple[tuple[str, int], ...]
    decision: Plan26Decision
    analysis_id: str

    def __post_init__(self) -> None:
        _require(
            all(valid_id(row) for row in (
                self.shell_result_id, self.connector_atlas_id,
                self.replay_atlas_id,
            ))
            and tuple(name for name, _ in self.population_ids)
            == POPULATION_ORDER
            and all(ids == tuple(sorted(set(ids)))
                    and all(valid_id(row) for row in ids)
                    for _, ids in self.population_ids)
            and self.failure_counts == tuple(sorted(self.failure_counts))
            and all(count >= 0 for _, count in self.failure_counts)
            and self.decision.populations == tuple(
                (name, len(ids)) for name, ids in self.population_ids
            )
            and self.analysis_id == stable_digest(self._payload()),
            "grounding analysis lost a population or decision binding",
        )

    @classmethod
    def create(cls, **values: object) -> "GroundingAnalysis":
        payload = {
            "schema": "plan26_grounding_analysis_v1",
            **values,
            "decision": values["decision"].to_data(),
            "population_ids": [
                [name, list(ids)] for name, ids in values["population_ids"]
            ],
            "failure_counts": [list(row) for row in values["failure_counts"]],
        }
        return cls(**values, analysis_id=stable_digest(payload))

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan26_grounding_analysis_v1",
            "shell_result_id": self.shell_result_id,
            "connector_atlas_id": self.connector_atlas_id,
            "replay_atlas_id": self.replay_atlas_id,
            "population_ids": [[name, list(ids)]
                               for name, ids in self.population_ids],
            "failure_counts": [list(row) for row in self.failure_counts],
            "decision": self.decision.to_data(),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "analysis_id": self.analysis_id}


__all__ = [
    "Corner", "DECISION_RECOMMENDATIONS", "GroundingAnalysis",
    "GroundingHandoff", "LiteralShellCursor", "LiteralShellResult",
    "MATCH_DISPOSITIONS", "NativeContext", "POPULATION_ORDER", "Plan26Decision",
    "Plan26RecordError", "SignedTargetRelation", "canonical_witnesses",
    "valid_id",
]
