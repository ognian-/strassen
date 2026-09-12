#!/usr/bin/env python3
"""Existing exact ingress audit for the seven Plan-23 entrance holes.

This is an endpoint cross-index, not another closure search.  Every closed
service already built by Plans 15--22 is inspected in both orientations.  A
row is called source-ready only when its entire literal source is present in
the named owner-coloured state and it does not consume a hole contract's
protected context.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Iterable, Sequence

from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from u3_branch import stable_digest
from u3_anchor import fixed_anchor
from u3_plan18_cover import negate_witness
from u3_plan20_ports import LiteralOperation
from u3_plan21_context import closed_candidate_from_operation
from u3_plan22_context import (
    ContextFoundation, ExactContextState, apply_context_operation,
)


class Plan23IngressError(ValueError):
    """An existing-service ingress row lost exact source or endpoint data."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan23IngressError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _canonical_multiset(
    values: Iterable[TermWitness],
) -> tuple[TermWitness, ...]:
    """Sort a literal side without erasing multiplicity or collisions."""

    rows = tuple(sorted(values, key=lambda row: (
        row.term_key, full_witness_class_id(row), row.term_sha256,
    )))
    _require(all(type(row) is TermWitness for row in rows),
             "existing service side lost a literal full witness")
    return rows


def _side_id(values: Sequence[TermWitness]) -> str:
    return stable_digest({
        "schema": "plan23_existing_ingress_side_v1",
        "witnesses": [row.to_data() for row in values],
    })


SHAPE_DISPOSITIONS = {
    "coordinate_executable",
    "identity_control",
    "empty_nonidentity_endpoint",
    "repeated_required_endpoint_not_coordinate_applicable",
    "repeated_produced_endpoint_collision",
}


def _legacy_provenance_id(raw_handle: str) -> str:
    return stable_digest({
        "schema": "plan23_legacy_provenance_handle_v1",
        "raw_handle": raw_handle,
    })


def _normalize_provenance_handles(
    values: Iterable[object],
) -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    """Retain native IDs and explicitly map every legacy string handle."""

    normalized = set()
    bindings: dict[str, str] = {}
    for value in values:
        _require(type(value) is str and bool(value),
                 "existing service provenance handle is empty or non-string")
        if _valid_id(value):
            normalized.add(value)
            continue
        stable_id = _legacy_provenance_id(value)
        old = bindings.setdefault(value, stable_id)
        _require(old == stable_id,
                 "one legacy provenance handle acquired two stable IDs")
        normalized.add(stable_id)
    return tuple(sorted(normalized)), tuple(sorted(bindings.items()))


def _shape_disposition(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> str:
    """Classify a multiset equality using Plan 21's published precedence."""

    if not required and not produced:
        return "identity_control"
    if not required or not produced:
        return "empty_nonidentity_endpoint"
    if (len({row.term_key for row in required}) != len(required)
            or len({row.column for row in required}) != len(required)):
        return "repeated_required_endpoint_not_coordinate_applicable"
    if (len({row.term_key for row in produced}) != len(produced)
            or len({row.column for row in produced}) != len(produced)):
        return "repeated_produced_endpoint_collision"
    return "coordinate_executable"


def _column_multiplicities(
    values: Sequence[TermWitness],
) -> tuple[tuple[int, int], ...]:
    """Return only support columns whose literal multiplicity exceeds one."""

    return tuple(sorted(
        (column, multiplicity)
        for column, multiplicity in Counter(row.column for row in values).items()
        if multiplicity > 1
    ))


def _cancel_opposite_full_witnesses(
    values: Sequence[TermWitness], *, side: str,
) -> tuple[tuple[TermWitness, ...], tuple[tuple[str, str, str], ...]]:
    """Cancel exact opposite full-witness classes, retaining every pair ID.

    This is a separately replayed quotient of the raw Plan-21 multiset.  It
    does not alter the raw shape disposition and never cancels equal-sign
    multiplicity merely because two witnesses share a TermKey or column.
    """

    rows = _canonical_multiset(values)
    live = [True] * len(rows)
    classes = tuple(full_witness_class_id(row) for row in rows)
    opposite = tuple(
        full_witness_class_id(negate_witness(row)) for row in rows
    )
    pairs: list[tuple[str, str, str]] = []
    for index, row in enumerate(rows):
        if not live[index]:
            continue
        match = next((
            candidate for candidate in range(index + 1, len(rows))
            if live[candidate] and classes[candidate] == opposite[index]
        ), None)
        if match is None:
            continue
        live[index] = False
        live[match] = False
        pairs.append((side, row.term_sha256, rows[match].term_sha256))
    reduced = _canonical_multiset(
        row for index, row in enumerate(rows) if live[index]
    )
    _require(
        term_sum(rows) == term_sum(reduced),
        "opposite full-witness cancellation changed a 729-coordinate side",
    )
    return reduced, tuple(sorted(pairs))


def _raw_closed_sides(
    value: object,
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    """Recover a closed literal multiset, including the empty identity."""

    raw_required = getattr(value, "required_operands", None)
    raw_produced = getattr(value, "produced_operands", None)
    if raw_required is None:
        raw_required = getattr(value, "required_terms", None)
    if raw_produced is None:
        raw_produced = getattr(value, "produced_terms", None)
    _require(raw_required is not None and raw_produced is not None,
             "existing service has no closed literal sides")
    if not tuple(raw_required) and not tuple(raw_produced):
        _require(
            not tuple(getattr(value, "boundary_entries", ()))
            and bool(getattr(value, "identity", False)),
            "an empty inherited equality is not an explicit identity",
        )
        return (), ()
    closed = closed_candidate_from_operation(value)
    return (
        _canonical_multiset(closed.required_terms),
        _canonical_multiset(closed.produced_terms),
    )


def _source_operation_id(
    value: object, required: Sequence[TermWitness],
    produced: Sequence[TermWitness],
) -> str:
    for name in (
        "operation_id", "directed_id", "normal_form_id", "production_id",
        "candidate_id",
    ):
        identifier = getattr(value, name, None)
        if type(identifier) is str and identifier:
            return identifier if _valid_id(identifier) else stable_digest({
                "schema": "plan23_existing_source_identity_v1",
                "source_identifier": identifier,
                "required": [row.to_data() for row in required],
                "produced": [row.to_data() for row in produced],
            })
    return stable_digest({
        "schema": "plan23_existing_source_identity_v1",
        "required": [row.to_data() for row in required],
        "produced": [row.to_data() for row in produced],
    })


def _class_literal_operation(
    required: tuple[TermWitness, ...], produced: tuple[TermWitness, ...],
) -> LiteralOperation:
    operation_id = stable_digest({
        "schema": "plan23_reduced_existing_operation_class_v1",
        "required": [row.to_data() for row in required],
        "produced": [row.to_data() for row in produced],
    })
    family_id = stable_digest({
        "schema": "plan23_reduced_existing_operation_family_v1",
        "required_classes": [full_witness_class_id(row) for row in required],
        "produced_classes": [full_witness_class_id(row) for row in produced],
    })
    return LiteralOperation(
        operation_id, "tier1_producer_transport_composite", family_id,
        required, produced, "plan23_reduced_existing_operation_class",
    )


def _service_class_id(operation: LiteralOperation) -> str:
    return stable_digest({
        "schema": "plan23_existing_service_class_v1",
        "operation_id": operation.operation_id,
        "required_side_id": _side_id(operation.required_terms),
        "produced_side_id": _side_id(operation.produced_terms),
    })


@dataclass(frozen=True, slots=True)
class ExistingServiceAdaptation:
    """One oriented inherited source before and after the exact-side quotient."""

    adaptation_id: str
    source_id: str
    source_kind: str
    orientation: int
    raw_required_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    raw_produced_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    reduced_required_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    reduced_produced_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    raw_required_side_id: str
    raw_produced_side_id: str
    reduced_required_side_id: str
    reduced_produced_side_id: str
    raw_required_collision_columns: tuple[tuple[int, int], ...]
    raw_produced_collision_columns: tuple[tuple[int, int], ...]
    reduced_required_collision_columns: tuple[tuple[int, int], ...]
    reduced_produced_collision_columns: tuple[tuple[int, int], ...]
    canceled_opposite_witness_pairs: tuple[tuple[str, str, str], ...]
    raw_shape_disposition: str
    reduced_shape_disposition: str
    service_id: str | None
    legacy_provenance_bindings: tuple[tuple[str, str], ...]
    provenance_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        raw_required = _canonical_multiset(self.raw_required_terms)
        raw_produced = _canonical_multiset(self.raw_produced_terms)
        reduced_required, required_pairs = _cancel_opposite_full_witnesses(
            raw_required, side="required",
        )
        reduced_produced, produced_pairs = _cancel_opposite_full_witnesses(
            raw_produced, side="produced",
        )
        expected_pairs = tuple(sorted(required_pairs + produced_pairs))
        executable = self.reduced_shape_disposition == "coordinate_executable"
        expected_service_id = (
            _service_class_id(_class_literal_operation(
                reduced_required, reduced_produced,
            )) if executable else None
        )
        _require(
            _valid_id(self.adaptation_id) and _valid_id(self.source_id)
            and self.source_kind in {
                "z1_z2", "plan20_relation", "plan19_active_macro",
                "plan18_terminal_shelf",
                "plan21_same_boundary_difference",
                "plan21_closed_normal_form",
            }
            and self.orientation in {-1, 1}
            and raw_required == self.raw_required_terms
            and raw_produced == self.raw_produced_terms
            and reduced_required == self.reduced_required_terms
            and reduced_produced == self.reduced_produced_terms
            and term_sum(raw_required) == term_sum(raw_produced)
            and term_sum(reduced_required) == term_sum(reduced_produced)
            and self.raw_required_side_id == _side_id(raw_required)
            and self.raw_produced_side_id == _side_id(raw_produced)
            and self.reduced_required_side_id == _side_id(reduced_required)
            and self.reduced_produced_side_id == _side_id(reduced_produced)
            and self.raw_required_collision_columns
            == _column_multiplicities(raw_required)
            and self.raw_produced_collision_columns
            == _column_multiplicities(raw_produced)
            and self.reduced_required_collision_columns
            == _column_multiplicities(reduced_required)
            and self.reduced_produced_collision_columns
            == _column_multiplicities(reduced_produced)
            and self.canceled_opposite_witness_pairs == expected_pairs
            and self.raw_shape_disposition
            == _shape_disposition(raw_required, raw_produced)
            and self.reduced_shape_disposition
            == _shape_disposition(reduced_required, reduced_produced)
            and self.raw_shape_disposition in SHAPE_DISPOSITIONS
            and self.reduced_shape_disposition in SHAPE_DISPOSITIONS
            and self.service_id == expected_service_id
            and self.legacy_provenance_bindings
            == tuple(sorted(set(self.legacy_provenance_bindings)))
            and all(
                type(raw) is str and bool(raw) and not _valid_id(raw)
                and _valid_id(stable_id)
                and stable_id == _legacy_provenance_id(raw)
                and stable_id in self.provenance_ids
                for raw, stable_id in self.legacy_provenance_bindings
            )
            and self.provenance_ids
            == tuple(sorted(set(self.provenance_ids)))
            and all(_valid_id(row) for row in self.provenance_ids)
            and self.adaptation_id == stable_digest(self._payload()),
            "existing service adaptation is malformed",
        )

    @property
    def coordinate_executable(self) -> bool:
        return self.service_id is not None

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_existing_service_adaptation_v2",
            "source_id": self.source_id,
            "source_kind": self.source_kind,
            "orientation": self.orientation,
            "raw_required_side_id": self.raw_required_side_id,
            "raw_produced_side_id": self.raw_produced_side_id,
            "reduced_required_side_id": self.reduced_required_side_id,
            "reduced_produced_side_id": self.reduced_produced_side_id,
            "raw_required_witness_ids": [
                row.term_sha256 for row in self.raw_required_terms
            ],
            "raw_produced_witness_ids": [
                row.term_sha256 for row in self.raw_produced_terms
            ],
            "reduced_required_witness_ids": [
                row.term_sha256 for row in self.reduced_required_terms
            ],
            "reduced_produced_witness_ids": [
                row.term_sha256 for row in self.reduced_produced_terms
            ],
            "raw_required_collision_columns": [
                list(row) for row in self.raw_required_collision_columns
            ],
            "raw_produced_collision_columns": [
                list(row) for row in self.raw_produced_collision_columns
            ],
            "reduced_required_collision_columns": [
                list(row) for row in self.reduced_required_collision_columns
            ],
            "reduced_produced_collision_columns": [
                list(row) for row in self.reduced_produced_collision_columns
            ],
            "canceled_opposite_witness_pairs": [
                list(row) for row in self.canceled_opposite_witness_pairs
            ],
            "raw_shape_disposition": self.raw_shape_disposition,
            "reduced_shape_disposition": self.reduced_shape_disposition,
            "exact_729_replay": True,
            "service_id": self.service_id,
            "legacy_provenance_bindings": [
                list(row) for row in self.legacy_provenance_bindings
            ],
            "provenance_ids": list(self.provenance_ids),
        }

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        data = {**self._payload(), "adaptation_id": self.adaptation_id}
        if include_terms:
            data.update({
                "raw_required_terms": [
                    row.to_data() for row in self.raw_required_terms
                ],
                "raw_produced_terms": [
                    row.to_data() for row in self.raw_produced_terms
                ],
                "reduced_required_terms": [
                    row.to_data() for row in self.reduced_required_terms
                ],
                "reduced_produced_terms": [
                    row.to_data() for row in self.reduced_produced_terms
                ],
            })
        return data


@dataclass(frozen=True, slots=True)
class ExistingService:
    """One executable reduced-side class, routed exactly once."""

    service_id: str
    source_id: str
    source_kind: str
    orientation: int
    operation: LiteralOperation = field(compare=False, repr=False)
    required_side_id: str
    produced_side_id: str
    provenance_ids: tuple[str, ...]
    source_adaptation_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _require(
            all(_valid_id(row) for row in (
                self.service_id, self.source_id, self.required_side_id,
                self.produced_side_id,
            ))
            and self.source_kind in {
                "z1_z2", "plan20_relation", "plan19_active_macro",
                "plan18_terminal_shelf",
                "plan21_same_boundary_difference",
                "plan21_closed_normal_form",
                "operation_class",
            }
            and self.orientation in {-1, 1}
            and type(self.operation) is LiteralOperation
            and self.required_side_id == _side_id(self.operation.required_terms)
            and self.produced_side_id == _side_id(self.operation.produced_terms)
            and self.provenance_ids
            == tuple(sorted(set(self.provenance_ids)))
            and all(_valid_id(row) for row in self.provenance_ids)
            and self.source_adaptation_ids
            == tuple(sorted(set(self.source_adaptation_ids)))
            and all(_valid_id(row) for row in self.source_adaptation_ids)
            and self.service_id == _service_class_id(self.operation),
            "existing service row is malformed",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_existing_service_class_v1",
            "source_id": self.source_id,
            "source_kind": self.source_kind,
            "orientation": self.orientation,
            "operation_id": self.operation.operation_id,
            "required_side_id": self.required_side_id,
            "produced_side_id": self.produced_side_id,
            "provenance_ids": list(self.provenance_ids),
            "source_adaptation_ids": list(self.source_adaptation_ids),
        }

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        data = {**self._payload(), "service_id": self.service_id}
        if include_terms:
            data["required_terms"] = [
                row.to_data() for row in self.operation.required_terms
            ]
            data["produced_terms"] = [
                row.to_data() for row in self.operation.produced_terms
            ]
        return data


@dataclass(frozen=True, slots=True)
class ExistingIngressIncidence:
    incidence_id: str
    cut_id: str
    contract_ids: tuple[str, ...]
    missing_witness: TermWitness = field(compare=False, repr=False)
    service: ExistingService = field(compare=False, repr=False)
    endpoint_classification: str
    source_status: str
    missing_source_witness_ids: tuple[str, ...]
    protected_context_conflict_ids: tuple[str, ...]
    circular_downstream_witness_ids: tuple[str, ...]
    source_gauge_resolutions: tuple[tuple[str, str], ...]
    context_application_reason: str
    extra_produced_witness_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.incidence_id) and _valid_id(self.cut_id)
            and self.contract_ids == tuple(sorted(set(self.contract_ids)))
            and all(_valid_id(row) for row in self.contract_ids)
            and type(self.missing_witness) is TermWitness
            and type(self.service) is ExistingService
            and self.endpoint_classification
            in {"exact_full_witness", "gauge_equivalent_full_witness"}
            and self.source_status in {
                "source_ready", "source_missing", "protected_context_conflict",
                "circular_downstream_dependency", "coordinate_context_blocked",
            }
            and self.missing_source_witness_ids
            == tuple(sorted(set(self.missing_source_witness_ids)))
            and self.protected_context_conflict_ids
            == tuple(sorted(set(self.protected_context_conflict_ids)))
            and self.circular_downstream_witness_ids
            == tuple(sorted(set(self.circular_downstream_witness_ids)))
            and self.source_gauge_resolutions
            == tuple(sorted(set(self.source_gauge_resolutions)))
            and all(
                len(row) == 2 and all(_valid_id(value) for value in row)
                and row[0] != row[1]
                for row in self.source_gauge_resolutions
            )
            and type(self.context_application_reason) is str
            and bool(self.context_application_reason)
            and self.extra_produced_witness_ids
            == tuple(sorted(set(self.extra_produced_witness_ids)))
            and all(_valid_id(row) for row in self.extra_produced_witness_ids)
            and self.source_status == (
                "circular_downstream_dependency"
                if self.circular_downstream_witness_ids
                else "protected_context_conflict"
                if self.protected_context_conflict_ids
                else "source_missing"
                if self.missing_source_witness_ids
                else "coordinate_context_blocked"
                if self.context_application_reason != "applied"
                else "source_ready"
            )
            and self.incidence_id == stable_digest(self._payload()),
            "existing ingress incidence is malformed",
        )

    @property
    def source_ready(self) -> bool:
        return self.source_status == "source_ready"

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_existing_ingress_incidence_v1",
            "cut_id": self.cut_id,
            "contract_ids": list(self.contract_ids),
            "missing_witness_id": self.missing_witness.term_sha256,
            "service_id": self.service.service_id,
            "endpoint_classification": self.endpoint_classification,
            "source_status": self.source_status,
            "missing_source_witness_ids": list(self.missing_source_witness_ids),
            "protected_context_conflict_ids": list(
                self.protected_context_conflict_ids
            ),
            "circular_downstream_witness_ids": list(
                self.circular_downstream_witness_ids
            ),
            "source_gauge_resolutions": [
                list(row) for row in self.source_gauge_resolutions
            ],
            "context_application_reason": self.context_application_reason,
            "extra_produced_witness_ids": list(
                self.extra_produced_witness_ids
            ),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "incidence_id": self.incidence_id}


@dataclass(frozen=True, slots=True)
class ExistingIngressAtlas:
    cut_atlas_id: str
    contract_atlas_id: str
    source_future_id: str
    services: tuple[ExistingService, ...]
    adaptations: tuple[ExistingServiceAdaptation, ...]
    incidences: tuple[ExistingIngressIncidence, ...]
    raw_source_counts: tuple[tuple[str, int], ...]
    atlas_id: str

    def __post_init__(self) -> None:
        _require(
            all(_valid_id(row) for row in (
                self.cut_atlas_id, self.contract_atlas_id,
                self.source_future_id, self.atlas_id,
            ))
            and self.services
            == tuple(sorted(self.services, key=lambda row: row.service_id))
            and len({row.service_id for row in self.services})
            == len(self.services)
            and self.adaptations
            == tuple(sorted(
                self.adaptations, key=lambda row: row.adaptation_id,
            ))
            and len({row.adaptation_id for row in self.adaptations})
            == len(self.adaptations)
            and self.incidences
            == tuple(sorted(self.incidences, key=lambda row: row.incidence_id))
            and len({row.incidence_id for row in self.incidences})
            == len(self.incidences)
            and all(
                any(row.service == service for service in self.services)
                for row in self.incidences
            )
            and self.raw_source_counts == tuple(sorted(self.raw_source_counts))
            and self._adaptation_mapping_valid()
            and self.atlas_id == stable_digest(self._payload()),
            "existing ingress atlas is malformed",
        )

    def _adaptation_mapping_valid(self) -> bool:
        if not self.adaptations:
            # The only adaptation-free construction is the explicit focused
            # unit-test seam.  A production shelf cannot shed its ledger.
            return self.raw_source_counts == (("synthetic", len(self.services)),)
        expected_count = 2 * sum(value for _kind, value in self.raw_source_counts)
        if len(self.adaptations) != expected_count:
            return False
        counts = Counter(row.source_kind for row in self.adaptations)
        if any(counts[kind] != 2 * value
               for kind, value in self.raw_source_counts):
            return False
        legacy_bindings: dict[str, str] = {}
        for adaptation in self.adaptations:
            for raw_handle, stable_id in adaptation.legacy_provenance_bindings:
                old = legacy_bindings.setdefault(raw_handle, stable_id)
                if old != stable_id:
                    return False
        service_ids = {row.service_id for row in self.services}
        executable_service_ids = {
            row.service_id for row in self.adaptations
            if row.service_id is not None
        }
        if service_ids != executable_service_ids:
            return False
        if any(
            (row.service_id in service_ids) != row.coordinate_executable
            for row in self.adaptations
        ):
            return False
        # Build the inverse ledger once.  The previous validation rescanned
        # all 66,020 adaptations for each of 37,030 services (more than two
        # billion predicate evaluations) even though the same partition had
        # already been established above.  This linear grouping checks the
        # identical semantic condition and makes downstream bounded campaigns
        # able to reconstruct the inherited shelf without a hardware-sized
        # historical prelude.
        rows_by_service: dict[str, list[ExistingServiceAdaptation]] = {
            service_id: [] for service_id in service_ids
        }
        for adaptation in self.adaptations:
            if adaptation.service_id is not None:
                rows_by_service[adaptation.service_id].append(adaptation)
        expected_by_service = {
            service_id: tuple(sorted(
                row.adaptation_id for row in source_rows
            ))
            for service_id, source_rows in rows_by_service.items()
        }
        for service in self.services:
            source_rows = tuple(rows_by_service[service.service_id])
            adaptation_ids = expected_by_service[service.service_id]
            source_ids = tuple(sorted(set(
                row.source_id for row in source_rows
            )))
            provenance = tuple(sorted(set(
                value for row in source_rows for value in row.provenance_ids
            )))
            aggregate_source_id = stable_digest({
                "schema": "plan23_existing_service_source_class_v1",
                "service_id": service.service_id,
                "source_ids": list(source_ids),
                "adaptation_ids": list(adaptation_ids),
            })
            if not (
                service.source_adaptation_ids == adaptation_ids
                and service.source_id == aggregate_source_id
                and service.source_kind == "operation_class"
                and service.orientation == 1
                and service.provenance_ids == provenance
            ):
                return False
        return True

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_existing_ingress_atlas_v1",
            "cut_atlas_id": self.cut_atlas_id,
            "contract_atlas_id": self.contract_atlas_id,
            "source_future_id": self.source_future_id,
            "service_ids": [row.service_id for row in self.services],
            "adaptation_ids": [
                row.adaptation_id for row in self.adaptations
            ],
            "incidence_ids": [row.incidence_id for row in self.incidences],
            "raw_source_counts": [list(row) for row in self.raw_source_counts],
        }

    @property
    def source_ready(self) -> tuple[ExistingIngressIncidence, ...]:
        return tuple(row for row in self.incidences if row.source_ready)

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        endpoint = Counter(row.endpoint_classification for row in self.incidences)
        statuses = Counter(row.source_status for row in self.incidences)
        raw_shapes = Counter(
            row.raw_shape_disposition for row in self.adaptations
        )
        reduced_shapes = Counter(
            row.reduced_shape_disposition for row in self.adaptations
        )
        return {
            **self._payload(), "atlas_id": self.atlas_id,
            "deduplicated_service_count": len(self.services),
            "oriented_source_adaptation_count": len(self.adaptations),
            "coordinate_executable_adaptation_count": sum(
                row.coordinate_executable for row in self.adaptations
            ),
            "coordinate_blocked_adaptation_count": sum(
                not row.coordinate_executable for row in self.adaptations
            ),
            "raw_shape_disposition_histogram": dict(sorted(raw_shapes.items())),
            "reduced_shape_disposition_histogram": dict(
                sorted(reduced_shapes.items())
            ),
            "target_incidence_count": len(self.incidences),
            "cut_coverage_count": len({row.cut_id for row in self.incidences}),
            "source_ready_count": len(self.source_ready),
            "endpoint_histogram": dict(sorted(endpoint.items())),
            "source_status_histogram": dict(sorted(statuses.items())),
            "closure_search_performed": False,
            "raw_open_presentation_promoted": False,
            "services": ([row.to_data() for row in self.services]
                         if include_rows else []),
            "adaptations": ([
                row.to_data(include_terms=True) for row in self.adaptations
            ] if include_rows else []),
            "incidences": ([row.to_data() for row in self.incidences]
                           if include_rows else []),
        }


def _service(
    value: object, *, source_kind: str, orientation: int,
) -> ExistingService:
    adaptation = _adapt_service_source(
        value, source_kind=source_kind, orientation=orientation,
    )
    _require(
        adaptation.coordinate_executable,
        "coordinate-inapplicable source has no executable service class",
    )
    return _service_classes((adaptation,))[0]


def _direct_provenance_handles(value: object) -> tuple[object, ...]:
    """Return lineage fields carried literally by one registry object."""

    # ExternalNormalForm keeps its primitive derivation sources as signed
    # leaf orientations.  The sign belongs to the normal-form derivation, but
    # the stable leaf IDs themselves are provenance and must survive either
    # ingress orientation alongside the normal-form and zero-step IDs.
    leaf_ids = tuple(
        row[0] for row in getattr(value, "leaf_orientations", ())
    )
    return (
        tuple(getattr(value, "provenance_ids", ()))
        + leaf_ids
        + tuple(getattr(value, "zero_step_ids", ()))
    )


def _declared_provenance_handles(value: object) -> tuple[object, ...]:
    """Collect wrapper lineage together with its literal registry lineage."""

    direct = _direct_provenance_handles(value)
    registry = getattr(value, "registry_object", None)
    if registry is None or registry is value:
        return direct
    # LiteralOperation deliberately erases historical routes from its
    # executable identity, but its registry object remains the provenance
    # authority.  Keep both channels; canonical normalization below removes
    # repeated spellings without preferring or weakening either one.
    return direct + _direct_provenance_handles(registry)


def _source_provenance(
    value: object, source_id: str,
) -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    raw_provenance = _declared_provenance_handles(value) + (source_id,)
    return _normalize_provenance_handles(raw_provenance)


def _adapt_service_source(
    value: object, *, source_kind: str, orientation: int,
) -> ExistingServiceAdaptation:
    """Bind one oriented raw source and its explicit opposite-pair quotient."""

    _require(orientation in {-1, 1}, "existing source orientation is invalid")
    _require(all(
        type(row) is str and bool(row)
        for row in _declared_provenance_handles(value)
    ), "existing service provenance handle is empty or non-string")
    forward_required, forward_produced = _raw_closed_sides(value)
    source_id = _source_operation_id(
        value, forward_required, forward_produced,
    )
    if orientation == 1:
        raw_required, raw_produced = forward_required, forward_produced
    else:
        raw_required, raw_produced = forward_produced, forward_required
    reduced_required, required_pairs = _cancel_opposite_full_witnesses(
        raw_required, side="required",
    )
    reduced_produced, produced_pairs = _cancel_opposite_full_witnesses(
        raw_produced, side="produced",
    )
    canceled_pairs = tuple(sorted(required_pairs + produced_pairs))
    raw_disposition = _shape_disposition(raw_required, raw_produced)
    reduced_disposition = _shape_disposition(
        reduced_required, reduced_produced,
    )
    operation = (
        _class_literal_operation(reduced_required, reduced_produced)
        if reduced_disposition == "coordinate_executable" else None
    )
    service_id = None if operation is None else _service_class_id(operation)
    provenance, legacy_bindings = _source_provenance(value, source_id)
    raw_required_side_id = _side_id(raw_required)
    raw_produced_side_id = _side_id(raw_produced)
    reduced_required_side_id = _side_id(reduced_required)
    reduced_produced_side_id = _side_id(reduced_produced)
    raw_required_collisions = _column_multiplicities(raw_required)
    raw_produced_collisions = _column_multiplicities(raw_produced)
    reduced_required_collisions = _column_multiplicities(reduced_required)
    reduced_produced_collisions = _column_multiplicities(reduced_produced)
    payload = {
        "schema": "plan23_existing_service_adaptation_v2",
        "source_id": source_id,
        "source_kind": source_kind,
        "orientation": orientation,
        "raw_required_side_id": raw_required_side_id,
        "raw_produced_side_id": raw_produced_side_id,
        "reduced_required_side_id": reduced_required_side_id,
        "reduced_produced_side_id": reduced_produced_side_id,
        "raw_required_witness_ids": [
            row.term_sha256 for row in raw_required
        ],
        "raw_produced_witness_ids": [
            row.term_sha256 for row in raw_produced
        ],
        "reduced_required_witness_ids": [
            row.term_sha256 for row in reduced_required
        ],
        "reduced_produced_witness_ids": [
            row.term_sha256 for row in reduced_produced
        ],
        "raw_required_collision_columns": [
            list(row) for row in raw_required_collisions
        ],
        "raw_produced_collision_columns": [
            list(row) for row in raw_produced_collisions
        ],
        "reduced_required_collision_columns": [
            list(row) for row in reduced_required_collisions
        ],
        "reduced_produced_collision_columns": [
            list(row) for row in reduced_produced_collisions
        ],
        "canceled_opposite_witness_pairs": [
            list(row) for row in canceled_pairs
        ],
        "raw_shape_disposition": raw_disposition,
        "reduced_shape_disposition": reduced_disposition,
        "exact_729_replay": True,
        "service_id": service_id,
        "legacy_provenance_bindings": [
            list(row) for row in legacy_bindings
        ],
        "provenance_ids": list(provenance),
    }
    return ExistingServiceAdaptation(
        stable_digest(payload), source_id, source_kind, orientation,
        raw_required, raw_produced, reduced_required, reduced_produced,
        raw_required_side_id, raw_produced_side_id,
        reduced_required_side_id, reduced_produced_side_id,
        raw_required_collisions, raw_produced_collisions,
        reduced_required_collisions, reduced_produced_collisions,
        canceled_pairs, raw_disposition, reduced_disposition, service_id,
        legacy_bindings, provenance,
    )


@lru_cache(maxsize=1)
def _plan21_service_families() -> tuple[
    tuple[object, ...], tuple[object, ...]
]:
    """Return the two distinct closed-equality shelves inherited from Plan 21.

    The 595 raw same-boundary differences are a larger population than the
    constructor chart's 34 target-relative roots.  The chart then closes those
    roots under its bounded unary grammar and materializes 684 abstract items,
    three of which are already-known aliases.  Plan 23 needs the complete 595
    difference shelf and exactly the 681 nonalias chart descendants; neither
    population is a substitute for the other.
    """

    from u3_plan21_boundary import (
        EXPECTED_TARGET_COMPARISONS, compile_boundary_atlas,
    )
    from u3_plan21_context import compile_protected_owner_ledger
    from u3_plan21_grammar import compile_named_bindings, compile_zero_closures
    from u3_plan21_search import run_constructor_chart

    boundary = compile_boundary_atlas()
    zero = compile_zero_closures()
    chart = run_constructor_chart(
        boundary, zero, compile_named_bindings(),
        compile_protected_owner_ledger(),
    )
    abstract = tuple(getattr(chart, "abstract_items"))
    attempts = tuple(getattr(chart, "coordinate_attempts"))
    attempt_by_item = {
        str(getattr(row, "abstract_item_id")): row for row in attempts
    }
    _require(
        getattr(chart, "complete", False)
        and len(boundary.comparisons) == EXPECTED_TARGET_COMPARISONS == 595
        and len(attempt_by_item) == len(abstract)
        and set(attempt_by_item)
        == {str(getattr(row, "item_id")) for row in abstract}
        and getattr(chart, "nonalias_abstract_count") == 681,
        "complete Plan-21 difference/normal-form service sets changed",
    )
    differences = tuple(sorted(
        (row.normal_form for row in boundary.comparisons),
        key=lambda row: row.normal_form_id,
    ))
    descendants = tuple(sorted((
        row.normal_form for row in abstract
        if getattr(attempt_by_item[str(row.item_id)], "reason")
        != "known_external_equality_alias"
    ), key=lambda row: row.normal_form_id))
    _require(
        len(differences) == 595 and len(descendants) == 681,
        "Plan-21 ingress shelves lost their complete 595/681 populations",
    )
    return differences, descendants


def _retain_source_distinct_services(
    rows: Iterable[ExistingService],
) -> tuple[ExistingService, ...]:
    """Collapse only identical reduced-side classes; adaptations stay distinct."""

    unique: dict[str, ExistingService] = {}
    for row in rows:
        current = unique.get(row.service_id)
        if current is None:
            unique[row.service_id] = row
        else:
            _require(
                current.operation.required_terms
                == row.operation.required_terms
                and current.operation.produced_terms
                == row.operation.produced_terms,
                "one reduced-side service ID names two literal operations",
            )
    return tuple(sorted(unique.values(), key=lambda row: row.service_id))


def _service_classes(
    adaptations: Sequence[ExistingServiceAdaptation],
) -> tuple[ExistingService, ...]:
    """Quotient executable source rows by complete oriented reduced sides."""

    grouped: dict[str, list[ExistingServiceAdaptation]] = {}
    for row in adaptations:
        if row.service_id is not None:
            grouped.setdefault(row.service_id, []).append(row)
    services = []
    for service_id, source_rows in sorted(grouped.items()):
        first = source_rows[0]
        operation = _class_literal_operation(
            first.reduced_required_terms, first.reduced_produced_terms,
        )
        _require(
            service_id == _service_class_id(operation)
            and all(
                row.reduced_required_terms == operation.required_terms
                and row.reduced_produced_terms == operation.produced_terms
                for row in source_rows
            ),
            "reduced-side service quotient merged unequal operations",
        )
        adaptation_ids = tuple(sorted(row.adaptation_id for row in source_rows))
        source_ids = tuple(sorted(set(row.source_id for row in source_rows)))
        provenance = tuple(sorted(set(
            value for row in source_rows for value in row.provenance_ids
        )))
        aggregate_source_id = stable_digest({
            "schema": "plan23_existing_service_source_class_v1",
            "service_id": service_id,
            "source_ids": list(source_ids),
            "adaptation_ids": list(adaptation_ids),
        })
        services.append(ExistingService(
            service_id, aggregate_source_id, "operation_class", 1,
            operation, _side_id(operation.required_terms),
            _side_id(operation.produced_terms), provenance, adaptation_ids,
        ))
    return tuple(services)


def _service_rows(foundation: ContextFoundation) -> tuple[
    tuple[ExistingService, ...], tuple[ExistingServiceAdaptation, ...],
    tuple[tuple[str, int], ...],
]:
    from u3_plan20_ports import compile_port_foundation

    port = compile_port_foundation()
    same_boundary, closed_descendants = _plan21_service_families()
    raw: list[tuple[str, Sequence[object]]] = [
        ("z1_z2", tuple(foundation.operation_by_id.values())),
        ("plan20_relation", port.relations),
        ("plan19_active_macro", port.active_macros),
        ("plan18_terminal_shelf", port.terminal_shelf),
        ("plan21_same_boundary_difference", same_boundary),
        ("plan21_closed_normal_form", closed_descendants),
    ]
    adaptation_rows = []
    raw_counts = []
    for kind, values in raw:
        raw_counts.append((kind, len(values)))
        for value in values:
            adaptation_rows.extend((
                _adapt_service_source(
                    value, source_kind=kind, orientation=1,
                ),
                _adapt_service_source(
                    value, source_kind=kind, orientation=-1,
                ),
            ))
    adaptations = tuple(sorted(
        adaptation_rows, key=lambda row: row.adaptation_id,
    ))
    _require(
        len(adaptations) == 2 * sum(len(values) for _kind, values in raw)
        and len({
            (row.source_kind, row.source_id, row.orientation)
            for row in adaptations
        }) == len(adaptations),
        "oriented raw-source adaptation ledger lost or merged a source row",
    )
    return _service_classes(adaptations), adaptations, tuple(sorted(raw_counts))


def _endpoint_classification(
    target: TermWitness, value: TermWitness,
) -> str | None:
    if value == target:
        return "exact_full_witness"
    if full_witness_class_id(value) == full_witness_class_id(target):
        return "gauge_equivalent_full_witness"
    return None


def _context_application_reason(
    foundation: ContextFoundation, service: ExistingService,
    contract: object,
) -> str:
    """Apply one candidate ingress to the literal owner-coloured source."""

    resources = tuple(sorted(set(getattr(contract, "chart_resource_ids", ()))))
    source = ExactContextState.create(
        foundation.source_state.view, remaining_resource_ids=resources,
    )
    transition = apply_context_operation(
        source, service.operation, step_kind="context",
        maximum_context_operations=2, maximum_peak_weight=32,
    )
    if transition.after is None:
        return transition.reason
    after = transition.after
    source_by_key = {row.term_key: row for row in source.view.terms}
    after_by_key = {row.term_key: row for row in after.view.terms}
    from u3_plan21_grammar import compile_named_bindings

    m = compile_named_bindings().m
    if (m.term_key not in after_by_key
            or (after_by_key[m.term_key].witness,
                after_by_key[m.term_key].owners)
            != (source_by_key[m.term_key].witness,
                source_by_key[m.term_key].owners)):
        return "protected_m_owner_changed"
    anchor_columns = set(fixed_anchor().indices)
    source_anchor = {
        row.witness.column: (row.witness, row.owners)
        for row in source.view.terms if row.witness.column in anchor_columns
    }
    after_anchor = {
        row.witness.column: (row.witness, row.owners)
        for row in after.view.terms if row.witness.column in anchor_columns
    }
    if source_anchor != after_anchor:
        return "sealed_anchor_changed"
    protected_ids = set(getattr(contract, "protected_source_witness_ids", ()))
    source_protected = tuple(
        row for row in source.view.terms
        if row.witness.term_sha256 in protected_ids
    )
    if len(source_protected) != len(protected_ids):
        return "protected_source_contract_mismatch"
    for expected in source_protected:
        images = tuple(
            row for row in after.view.terms
            if row.witness.term_key == expected.witness.term_key
            and full_witness_class_id(row.witness)
            == full_witness_class_id(expected.witness)
        )
        if (len(images) != 1
                or tuple(images[0].owners) != tuple(expected.owners)):
            return "protected_source_owner_changed"
    return "applied"


def _compile(
    cut_atlas: object, contract_atlas: object,
    foundation: ContextFoundation,
) -> ExistingIngressAtlas:
    services, adaptations, raw_counts = _service_rows(foundation)
    source = tuple(foundation.source_state.view.terms)
    live = {row.witness.term_key: row for row in source}
    contracts_by_cut: dict[str, list[object]] = {}
    for contract in getattr(contract_atlas, "contracts"):
        if getattr(contract, "suffix_compatible"):
            contracts_by_cut.setdefault(getattr(contract, "cut_id"), []).append(
                contract
            )
    downstream_role_classes = {
        full_witness_class_id(foundation.interface_atlas.witness_for(name))
        for name in ("A_plus", "X_plus", "R1_minus")
    }
    incidences = []
    for cut in getattr(cut_atlas, "cuts"):
        cut_id = str(getattr(cut, "cut_id"))
        contracts = tuple(contracts_by_cut.get(cut_id, ()))
        if not contracts:
            continue
        target = getattr(cut, "missing_witness")
        for service in services:
            classifications = tuple(filter(None, (
                _endpoint_classification(target, row)
                for row in service.operation.produced_terms
            )))
            if not classifications:
                continue
            classification = (
                "exact_full_witness"
                if "exact_full_witness" in classifications
                else "gauge_equivalent_full_witness"
            )
            extra_outputs = tuple(sorted({
                row.term_sha256 for row in service.operation.produced_terms
                if _endpoint_classification(target, row) is None
            }))
            source_resolution = tuple(
                (required, live.get(required.term_key))
                for required in service.operation.required_terms
            )
            missing_sources = tuple(sorted(
                required.term_sha256 for required, actual in source_resolution
                if actual is None
                or full_witness_class_id(actual.witness)
                != full_witness_class_id(required)
            ))
            source_gauge_resolutions = tuple(sorted(
                (required.term_sha256, actual.witness.term_sha256)
                for required, actual in source_resolution
                if actual is not None
                and full_witness_class_id(actual.witness)
                == full_witness_class_id(required)
                and actual.witness != required
            ))
            circular = tuple(sorted(
                row.term_sha256 for row in service.operation.required_terms
                if full_witness_class_id(row) in downstream_role_classes
            ))
            # Protection is suffix-local.  Group only contracts which induce
            # the same exact status fields; a conflict in one of the sixteen
            # continuations must not suppress a different compatible suffix.
            grouped_contracts: dict[
                tuple[
                    str, tuple[str, ...], tuple[str, ...], tuple[str, ...],
                    tuple[tuple[str, str], ...], str, tuple[str, ...],
                ],
                list[str],
            ] = {}
            for contract in contracts:
                protected = set(getattr(
                    contract, "protected_source_witness_ids",
                ))
                protected_conflict_rows = []
                for required, actual in source_resolution:
                    resolved = (
                        actual.witness
                        if actual is not None
                        and full_witness_class_id(actual.witness)
                        == full_witness_class_id(required)
                        else required
                    )
                    if resolved.term_sha256 not in protected:
                        continue
                    restored = any(
                        produced.term_key == resolved.term_key
                        and full_witness_class_id(produced)
                        == full_witness_class_id(resolved)
                        for produced in service.operation.produced_terms
                    )
                    if not restored:
                        protected_conflict_rows.append(resolved.term_sha256)
                protected_conflicts = tuple(sorted(set(
                    protected_conflict_rows
                )))
                if circular:
                    status = "circular_downstream_dependency"
                elif protected_conflicts:
                    status = "protected_context_conflict"
                elif missing_sources:
                    status = "source_missing"
                else:
                    context_reason = (
                        _context_application_reason(
                            foundation, service, contract,
                        )
                        if type(foundation.source_state) is ExactContextState
                        else "applied"
                    )
                    status = (
                        "source_ready" if context_reason == "applied"
                        else "coordinate_context_blocked"
                    )
                if status != "source_ready" and status != "coordinate_context_blocked":
                    context_reason = f"not_run:{status}"
                key = (
                    status, missing_sources, protected_conflicts, circular,
                    source_gauge_resolutions, context_reason, extra_outputs,
                )
                grouped_contracts.setdefault(key, []).append(
                    str(getattr(contract, "contract_id"))
                )
            for values, contract_id_rows in sorted(
                grouped_contracts.items(), key=lambda row: row[0],
            ):
                (
                    status, missing, protected_conflicts, circular_rows,
                    gauge_rows, context_reason, extra_outputs_rows,
                ) = values
                contract_ids = tuple(sorted(set(contract_id_rows)))
                payload = {
                    "schema": "plan23_existing_ingress_incidence_v1",
                    "cut_id": cut_id,
                    "contract_ids": list(contract_ids),
                    "missing_witness_id": target.term_sha256,
                    "service_id": service.service_id,
                    "endpoint_classification": classification,
                    "source_status": status,
                    "missing_source_witness_ids": list(missing),
                    "protected_context_conflict_ids": list(
                        protected_conflicts
                    ),
                    "circular_downstream_witness_ids": list(circular_rows),
                    "source_gauge_resolutions": [list(row)
                                                 for row in gauge_rows],
                    "context_application_reason": context_reason,
                    "extra_produced_witness_ids": list(extra_outputs_rows),
                }
                incidences.append(ExistingIngressIncidence(
                    stable_digest(payload), cut_id, contract_ids, target,
                    service, classification, status, missing,
                    protected_conflicts, circular_rows, gauge_rows,
                    context_reason,
                    extra_outputs_rows,
                ))
    service_tuple = tuple(sorted(services, key=lambda row: row.service_id))
    incidence_tuple = tuple(sorted(incidences,
                                   key=lambda row: row.incidence_id))
    cut_atlas_id = str(getattr(cut_atlas, "atlas_id"))
    contract_atlas_id = str(getattr(contract_atlas, "atlas_id"))
    source_id = foundation.source_state.view.source_future_id
    payload = {
        "schema": "plan23_existing_ingress_atlas_v1",
        "cut_atlas_id": cut_atlas_id,
        "contract_atlas_id": contract_atlas_id,
        "source_future_id": source_id,
        "service_ids": [row.service_id for row in service_tuple],
        "adaptation_ids": [
            row.adaptation_id for row in adaptations
        ],
        "incidence_ids": [row.incidence_id for row in incidence_tuple],
        "raw_source_counts": [list(row) for row in raw_counts],
    }
    return ExistingIngressAtlas(
        cut_atlas_id, contract_atlas_id, source_id, service_tuple,
        adaptations, incidence_tuple, raw_counts, stable_digest(payload),
    )


@lru_cache(maxsize=1)
def _compile_default() -> ExistingIngressAtlas:
    from u3_plan22_actions import compile_action_census
    from u3_plan22_context import compile_context_foundation
    from u3_plan22_interfaces import compile_interface_atlas
    from u3_plan23_contracts import compile_hole_contracts
    from u3_plan23_cuts import compile_cut_atlas

    interface = compile_interface_atlas()
    foundation = compile_context_foundation(interface, compile_action_census())
    cuts = compile_cut_atlas(
        interface_atlas=interface, source_state=foundation.source_state,
    )
    contracts = compile_hole_contracts(cuts, foundation)
    return _compile(cuts, contracts, foundation)


def compile_existing_ingress(
    cut_atlas: object | None = None,
    contract_atlas: object | None = None,
    foundation: ContextFoundation | None = None,
) -> ExistingIngressAtlas:
    if cut_atlas is None and contract_atlas is None and foundation is None:
        return _compile_default()
    if foundation is None:
        from u3_plan22_actions import compile_action_census
        from u3_plan22_context import compile_context_foundation
        from u3_plan22_interfaces import compile_interface_atlas

        interface = compile_interface_atlas()
        foundation = compile_context_foundation(interface, compile_action_census())
    if cut_atlas is None:
        from u3_plan23_cuts import compile_cut_atlas

        cut_atlas = compile_cut_atlas(
            interface_atlas=foundation.interface_atlas,
            source_state=foundation.source_state,
        )
    if contract_atlas is None:
        from u3_plan23_contracts import compile_hole_contracts

        contract_atlas = compile_hole_contracts(cut_atlas, foundation)
    return _compile(cut_atlas, contract_atlas, foundation)


def existing_ingress_report(*, include_rows: bool = False) -> dict[str, object]:
    return compile_existing_ingress().to_data(include_rows=include_rows)


__all__ = [
    "ExistingIngressAtlas", "ExistingIngressIncidence", "ExistingService",
    "ExistingServiceAdaptation",
    "Plan23IngressError", "compile_existing_ingress",
    "existing_ingress_report",
]
