#!/usr/bin/env python3
"""Endpoint-indexed one-service closure for Plan 24.

This module reuses Plan 23's executable ``ExistingService`` shelf unchanged.
It does not consult the compatibility-gated Plan-23 incidence table.  The
scientific schedule is instead rebuilt from positive Plan-24 residual
counters, expanded over the six declared causal seams, and represented by an
ordinal-addressable generator.  Concrete suffix replay is injected by the
lift/coordinator layer; the guards owned here are exact endpoint coverage,
source multiplicity, factor gauge, formal-hole separation, protected owners,
column collisions, circularity, and transaction-safe cursoring.
"""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass, field
import hashlib
import json
from types import MappingProxyType
from typing import Callable, Iterable, Mapping, Sequence

from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from plan24_records import (
    GaugeAdapter,
    InclusiveServiceCursor,
    RelativeOccurrence,
    ResidualDemand,
    SERVICE_JOIN_STATUSES,
    SERVICE_SEAMS,
    ServiceJoin,
    ServiceScheduleManifest,
    ServiceScheduleRow,
    valid_id,
)
from plan24_fixture_data import EXPECTED_PLAN23_INGRESS_ATLAS_ID
from u3_branch import stable_digest
from u3_plan23_ingress import compile_existing_ingress


MAX_SERVICE_JOIN_ATTEMPTS = 2_000_000
MAX_SERIALIZED_OUTPUT_BYTES = 1 << 30
SCHEDULE_ORDERING_RULE = (
    "residual_id,mode,atomic_variant_or_empty,seam_ordinal,context_id,"
    "service_id,produced_gauge_choice_id"
)


class Plan24IngressError(ValueError):
    """The endpoint index, service schedule, join, or cursor is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan24IngressError(message)


def _canonical_witnesses(
    values: Iterable[TermWitness],
) -> tuple[TermWitness, ...]:
    rows = tuple(sorted(values, key=lambda row: (
        row.term_key, full_witness_class_id(row), row.term_sha256,
    )))
    _require(all(type(row) is TermWitness for row in rows),
             "service side lost a literal full witness")
    return rows


def _operation_terms(service: object) -> tuple[
    tuple[TermWitness, ...], tuple[TermWitness, ...]
]:
    operation = getattr(service, "operation", None)
    required = _canonical_witnesses(tuple(
        getattr(operation, "required_terms", ())
    ))
    produced = _canonical_witnesses(tuple(
        getattr(operation, "produced_terms", ())
    ))
    _require(
        required and produced and term_sum(required) == term_sum(produced),
        "inherited service is not a nonempty exact literal equality",
    )
    return required, produced


def _service_id(service: object) -> str:
    identifier = getattr(service, "service_id", None)
    _require(valid_id(identifier), "inherited service has no stable ID")
    return str(identifier)


def _counter(values: Sequence[TermWitness]) -> Counter[str]:
    return Counter(full_witness_class_id(row) for row in values)


def _literal_counter(values: Sequence[TermWitness]) -> Counter[str]:
    return Counter(row.term_sha256 for row in values)


def _service_effect_id(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> str:
    return stable_digest({
        "schema": "plan24_service_effect_class_pair_v1",
        "required_counter": [list(row) for row in sorted(
            _counter(required).items()
        )],
        "produced_counter": [list(row) for row in sorted(
            _counter(produced).items()
        )],
    })


def _factor_signs(
    source: TermWitness, target: TermWitness,
) -> tuple[int, int, int]:
    signs = []
    for left, right in zip(source.factors, target.factors, strict=True):
        sign = next((
            candidate for candidate in (-1, 1)
            if tuple(candidate * value for value in left) == right
        ), None)
        _require(sign is not None,
                 "full-witness class match is not a sign gauge")
        signs.append(sign)
    result = tuple(signs)
    _require(len(result) == 3 and result[0] * result[1] * result[2] == 1,
             "factor adapter does not preserve the rank-one tensor")
    return result  # type: ignore[return-value]


def _gauge_adapter(source: TermWitness, target: TermWitness) -> GaugeAdapter:
    return GaugeAdapter.create(
        source_witness=source, target_witness=target,
        factor_signs=_factor_signs(source, target),
    )


@dataclass(frozen=True, slots=True)
class ProducedEndpointEntry:
    witness_class_id: str
    service_id: str
    multiplicity: int
    literal_witness_ids: tuple[str, ...]
    entry_id: str

    def __post_init__(self) -> None:
        payload = {
            "schema": "plan24_produced_endpoint_entry_v1",
            "witness_class_id": self.witness_class_id,
            "service_id": self.service_id,
            "multiplicity": self.multiplicity,
            "literal_witness_ids": list(self.literal_witness_ids),
        }
        _require(
            valid_id(self.witness_class_id) and valid_id(self.service_id)
            and type(self.multiplicity) is int and self.multiplicity > 0
            and self.literal_witness_ids
            == tuple(sorted(self.literal_witness_ids))
            and len(self.literal_witness_ids) == self.multiplicity
            and all(valid_id(row) for row in self.literal_witness_ids)
            and valid_id(self.entry_id)
            and self.entry_id == stable_digest(payload),
            "produced endpoint entry lost multiplicity or literals",
        )

    @classmethod
    def create(cls, **values: object) -> "ProducedEndpointEntry":
        payload = {
            "schema": "plan24_produced_endpoint_entry_v1",
            "witness_class_id": values["witness_class_id"],
            "service_id": values["service_id"],
            "multiplicity": values["multiplicity"],
            "literal_witness_ids": list(values["literal_witness_ids"]),
        }
        return cls(**values, entry_id=stable_digest(payload))  # type: ignore[arg-type]


@dataclass(frozen=True, slots=True)
class ProducedEndpointIndex:
    entries: tuple[ProducedEndpointEntry, ...]
    service_ids: tuple[str, ...]
    index_id: str
    _by_class: Mapping[str, tuple[ProducedEndpointEntry, ...]] = field(
        compare=False, repr=False,
    )
    _services: Mapping[str, object] = field(compare=False, repr=False)

    def services_for_class(self, witness_class_id: str) -> tuple[object, ...]:
        return tuple(
            self._services[row.service_id]
            for row in self._by_class.get(witness_class_id, ())
        )

    def service(self, service_id: str) -> object:
        _require(service_id in self._services,
                 "schedule references an unknown inherited service")
        return self._services[service_id]


def build_produced_endpoint_index(
    services: Sequence[object],
) -> ProducedEndpointIndex:
    rows = tuple(sorted(services, key=_service_id))
    identifiers = tuple(_service_id(row) for row in rows)
    _require(len(set(identifiers)) == len(identifiers),
             "inherited service shelf repeats a service ID")
    by_class: dict[str, list[ProducedEndpointEntry]] = {}
    entries = []
    for service in rows:
        _required, produced = _operation_terms(service)
        grouped: dict[str, list[TermWitness]] = {}
        for witness in produced:
            grouped.setdefault(full_witness_class_id(witness), []).append(witness)
        for class_id, witnesses in sorted(grouped.items()):
            entry = ProducedEndpointEntry.create(
                witness_class_id=class_id,
                service_id=_service_id(service),
                multiplicity=len(witnesses),
                literal_witness_ids=tuple(sorted(
                    row.term_sha256 for row in witnesses
                )),
            )
            entries.append(entry)
            by_class.setdefault(class_id, []).append(entry)
    entry_rows = tuple(sorted(entries, key=lambda row: (
        row.witness_class_id, row.service_id, row.entry_id,
    )))
    payload = {
        "schema": "plan24_produced_endpoint_index_v1",
        "service_ids": list(identifiers),
        "entry_ids": [row.entry_id for row in entry_rows],
    }
    index_id = stable_digest(payload)
    return ProducedEndpointIndex(
        entry_rows, identifiers, index_id,
        MappingProxyType({
            key: tuple(sorted(values, key=lambda row: row.service_id))
            for key, values in by_class.items()
        }),
        MappingProxyType(dict(zip(identifiers, rows, strict=True))),
    )


@dataclass(frozen=True, slots=True)
class IngressFoundation:
    ingress_atlas_id: str
    services: tuple[object, ...] = field(compare=False, repr=False)
    adaptations: tuple[object, ...] = field(compare=False, repr=False)
    endpoint_index: ProducedEndpointIndex
    live_census_checked: bool
    foundation_id: str


def compile_ingress_foundation(
    existing_ingress: object | None = None,
) -> IngressFoundation:
    """Reuse Plan 23's exact services/adaptations, never its incidences."""

    live = existing_ingress is None
    atlas = compile_existing_ingress() if existing_ingress is None else existing_ingress
    services = tuple(sorted(tuple(getattr(atlas, "services", ())), key=_service_id))
    adaptations = tuple(sorted(
        tuple(getattr(atlas, "adaptations", ())),
        key=lambda row: str(getattr(row, "adaptation_id", "")),
    ))
    atlas_id = getattr(atlas, "atlas_id", None)
    _require(valid_id(atlas_id) and services,
             "existing ingress atlas has no executable service shelf")
    index = build_produced_endpoint_index(services)
    if live:
        _require(
            atlas_id == EXPECTED_PLAN23_INGRESS_ATLAS_ID
            and len(services) == 37_030 and len(adaptations) == 66_020
            and sum(bool(getattr(row, "coordinate_executable", False))
                    for row in adaptations) == 65_882
            and sum(not bool(getattr(row, "coordinate_executable", False))
                    for row in adaptations) == 138,
            "live Plan-23 service/adaptation census changed",
        )
    payload = {
        "schema": "plan24_ingress_foundation_v1",
        "ingress_atlas_id": atlas_id,
        "service_ids": list(index.service_ids),
        "adaptation_ids": [
            str(getattr(row, "adaptation_id")) for row in adaptations
        ],
        "endpoint_index_id": index.index_id,
        "live_census_checked": live,
        "plan23_incidence_rows_used": False,
    }
    return IngressFoundation(
        str(atlas_id), services, adaptations, index, live,
        stable_digest(payload),
    )


@dataclass(frozen=True, slots=True)
class EndpointMatch:
    residual_id: str
    service_id: str
    matched_produced_witness_ids: tuple[str, ...]
    gauge_adapters: tuple[GaugeAdapter, ...]
    extra_output_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    disposition: str
    choice_id: str

    def __post_init__(self) -> None:
        adapters = tuple(sorted(self.gauge_adapters,
                                key=lambda row: row.adapter_id))
        extras = _canonical_witnesses(self.extra_output_terms)
        payload = {
            "schema": "plan24_endpoint_match_v1",
            "residual_id": self.residual_id,
            "service_id": self.service_id,
            "matched_produced_witness_ids": list(
                self.matched_produced_witness_ids
            ),
            "gauge_adapter_ids": [row.adapter_id for row in adapters],
            "extra_output_witness_ids": [row.term_sha256 for row in extras],
            "disposition": self.disposition,
        }
        _require(
            valid_id(self.residual_id) and valid_id(self.service_id)
            and self.matched_produced_witness_ids
            == tuple(sorted(self.matched_produced_witness_ids))
            and all(valid_id(row) for row in self.matched_produced_witness_ids)
            and self.gauge_adapters == adapters
            and self.extra_output_terms == extras
            and self.disposition in {"exact_literal", "harmless_gauge"}
            and (not adapters) == (self.disposition == "exact_literal")
            and valid_id(self.choice_id)
            and self.choice_id == stable_digest(payload),
            "endpoint match lost full coverage, gauge direction, or extras",
        )


def _endpoint_matches(
    residual: ResidualDemand, service: object,
) -> tuple[EndpointMatch, ...]:
    """Enumerate every injective full cover of one residual endpoint.

    A literal-first greedy match is incomplete when one produced class has
    several literal representatives: choosing the exact representative or a
    gauge-equivalent representative can leave different cooutputs.  Those
    are different applicability questions, so the schedule freezes all of
    them.  Index-distinct copies of the same literal witness are symmetric;
    suppressing that symmetry cannot change the full choice payload.
    """

    _required, produced = _operation_terms(service)
    wanted_rows = tuple(residual.missing_terms)
    service_id = _service_id(service)
    choices: dict[str, EndpointMatch] = {}

    def retain(matched: tuple[tuple[int, TermWitness, TermWitness], ...]) -> None:
        matched_indices = {index for index, _actual, _wanted in matched}
        extras = _canonical_witnesses(
            row for index, row in enumerate(produced)
            if index not in matched_indices
        )
        adapters = tuple(sorted((
            _gauge_adapter(actual, wanted)
            for _index, actual, wanted in matched
            if actual != wanted
        ), key=lambda row: row.adapter_id))
        disposition = "harmless_gauge" if adapters else "exact_literal"
        payload = {
            "schema": "plan24_endpoint_match_v1",
            "residual_id": residual.residual_id,
            "service_id": service_id,
            "matched_produced_witness_ids": sorted(
                actual.term_sha256 for _index, actual, _wanted in matched
            ),
            "gauge_adapter_ids": [row.adapter_id for row in adapters],
            "extra_output_witness_ids": [
                row.term_sha256 for row in extras
            ],
            "disposition": disposition,
        }
        choice_id = stable_digest(payload)
        candidate = EndpointMatch(
            residual.residual_id, service_id,
            tuple(payload["matched_produced_witness_ids"]), adapters, extras,
            disposition, choice_id,
        )
        previous = choices.setdefault(choice_id, candidate)
        _require(
            previous == candidate,
            "endpoint choice digest aliases two full matching payloads",
        )

    def visit(
        wanted_ordinal: int, available_indices: tuple[int, ...],
        matched: tuple[tuple[int, TermWitness, TermWitness], ...],
    ) -> None:
        if wanted_ordinal == len(wanted_rows):
            retain(matched)
            return
        wanted = wanted_rows[wanted_ordinal]
        wanted_class = full_witness_class_id(wanted)
        seen_literal_ids: set[str] = set()
        for index in available_indices:
            actual = produced[index]
            if (full_witness_class_id(actual) != wanted_class
                    or actual.term_sha256 in seen_literal_ids):
                continue
            seen_literal_ids.add(actual.term_sha256)
            visit(
                wanted_ordinal + 1,
                tuple(row for row in available_indices if row != index),
                matched + ((index, actual, wanted),),
            )

    visit(0, tuple(range(len(produced))), ())
    return tuple(sorted(
        choices.values(), key=lambda row: (row.service_id, row.choice_id),
    ))


@dataclass(frozen=True, slots=True)
class CandidateCensus:
    residual_id: str
    bucket_union_service_count: int
    full_coverage_service_count: int
    full_coverage_choice_count: int
    partial_coverage_rejected_count: int
    zero_witness_excluded: bool


def endpoint_candidates(
    residual: ResidualDemand, index: ProducedEndpointIndex,
) -> tuple[tuple[EndpointMatch, ...], CandidateCensus]:
    if residual.zero_witness_context_obstruction:
        return (), CandidateCensus(residual.residual_id, 0, 0, 0, 0, True)
    union: dict[str, object] = {}
    for witness in residual.missing_terms:
        for service in index.services_for_class(full_witness_class_id(witness)):
            union[_service_id(service)] = service
    matches = tuple(
        match
        for service_id in sorted(union)
        for match in _endpoint_matches(residual, union[service_id])
    )
    covering_services = len({row.service_id for row in matches})
    return matches, CandidateCensus(
        residual.residual_id, len(union), covering_services, len(matches),
        len(union) - covering_services, False,
    )


@dataclass(frozen=True, slots=True)
class SeamOccurrence:
    occurrence_id: str
    witness: TermWitness = field(compare=False, repr=False)
    owners: tuple[str, ...]
    protected: bool = False

    def __post_init__(self) -> None:
        _require(
            valid_id(self.occurrence_id) and type(self.witness) is TermWitness
            and self.owners == tuple(sorted(set(self.owners)))
            and self.owners and all(type(row) is str and bool(row)
                                    for row in self.owners)
            and type(self.protected) is bool,
            "service seam occurrence is ownerless or malformed",
        )


@dataclass(frozen=True, slots=True)
class ServiceSeamContext:
    residual_id: str
    pair_id: str
    arm_id: str
    mode: str
    seam: str
    normal_form_id: str
    atomic_variant_id: str | None
    before_state_id: str
    live_occurrences: tuple[SeamOccurrence, ...]
    formal_hole_witness: TermWitness = field(compare=False, repr=False)
    later_output_class_ids: tuple[str, ...]
    circular_service_ids: tuple[str, ...]
    future_inverse_effect_ids: tuple[str, ...]
    forbidden_columns: tuple[int, ...]
    inherited_service_count: int
    peak_weight: int
    source_future_id: str
    boundary_entries: tuple[tuple[int, int], ...]
    goal_pairs: tuple[tuple[int, int], ...]
    remaining_resource_ids: tuple[str, ...]
    used_resource_ids: tuple[str, ...]
    context_id: str

    def __post_init__(self) -> None:
        occurrences = tuple(sorted(self.live_occurrences, key=lambda row: (
            row.witness.term_key, full_witness_class_id(row.witness),
            row.occurrence_id,
        )))
        payload = self._payload()
        _require(
            all(valid_id(row) for row in (
                self.residual_id, self.pair_id, self.arm_id,
                self.normal_form_id, self.before_state_id,
            ))
            and self.mode in {"R_then_X", "X_then_R", "atomic"}
            and self.seam in SERVICE_SEAMS
            and (self.atomic_variant_id is None if self.mode != "atomic"
                 else valid_id(self.atomic_variant_id))
            and self.live_occurrences == occurrences
            and len({row.occurrence_id for row in occurrences}) == len(occurrences)
            and len({row.witness.column for row in occurrences})
            == len(occurrences)
            and len({
                full_witness_class_id(row.witness) for row in occurrences
            }) == len(occurrences)
            and type(self.formal_hole_witness) is TermWitness
            and self.later_output_class_ids
            == tuple(sorted(set(self.later_output_class_ids)))
            and all(valid_id(row) for row in self.later_output_class_ids)
            and self.circular_service_ids
            == tuple(sorted(set(self.circular_service_ids)))
            and all(valid_id(row) for row in self.circular_service_ids)
            and self.future_inverse_effect_ids
            == tuple(sorted(set(self.future_inverse_effect_ids)))
            and all(valid_id(row) for row in self.future_inverse_effect_ids)
            and self.forbidden_columns == tuple(sorted(set(self.forbidden_columns)))
            and all(type(row) is int and 0 <= row < 91_125
                    for row in self.forbidden_columns)
            and self.inherited_service_count in {0, 1}
            and type(self.peak_weight) is int
            and self.peak_weight >= len(self.live_occurrences)
            and self.peak_weight <= 32
            and valid_id(self.source_future_id)
            and self.boundary_entries == tuple(sorted(
                self.boundary_entries
            ))
            and self.goal_pairs == tuple(sorted(set(self.goal_pairs)))
            and self.remaining_resource_ids
            == tuple(sorted(set(self.remaining_resource_ids)))
            and self.used_resource_ids
            == tuple(sorted(set(self.used_resource_ids)))
            and not (set(self.remaining_resource_ids)
                     & set(self.used_resource_ids))
            and valid_id(self.context_id)
            and self.context_id == stable_digest(payload),
            "service seam context loses its mode, owners, or guards",
        )

    @classmethod
    def create(cls, **values: object) -> "ServiceSeamContext":
        # Older bounded fixtures and contexts with no future inverse slot
        # legitimately have an empty exclusion ledger.
        values.setdefault("future_inverse_effect_ids", ())
        occurrences = values["live_occurrences"]
        payload = {
            "schema": "plan24_service_seam_context_v1",
            "residual_id": values["residual_id"],
            "pair_id": values["pair_id"], "arm_id": values["arm_id"],
            "mode": values["mode"], "seam": values["seam"],
            "normal_form_id": values["normal_form_id"],
            "atomic_variant_id": values["atomic_variant_id"],
            "before_state_id": values["before_state_id"],
            "live_occurrences": [[
                row.occurrence_id, row.witness.term_sha256,
                list(row.owners), row.protected,
            ] for row in occurrences],  # type: ignore[union-attr]
            "formal_hole_witness_id": values[
                "formal_hole_witness"
            ].term_sha256,  # type: ignore[union-attr]
            "later_output_class_ids": list(values["later_output_class_ids"]),
            "circular_service_ids": list(values["circular_service_ids"]),
            "future_inverse_effect_ids": list(values[
                "future_inverse_effect_ids"
            ]),
            "forbidden_columns": list(values["forbidden_columns"]),
            "inherited_service_count": values["inherited_service_count"],
            "peak_weight": values["peak_weight"],
            "source_future_id": values["source_future_id"],
            "boundary_entries": [list(row) for row in values[
                "boundary_entries"
            ]],
            "goal_pairs": [list(row) for row in values["goal_pairs"]],
            "remaining_resource_ids": list(values[
                "remaining_resource_ids"
            ]),
            "used_resource_ids": list(values["used_resource_ids"]),
        }
        return cls(**values, context_id=stable_digest(payload))  # type: ignore[arg-type]

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_service_seam_context_v1",
            "residual_id": self.residual_id, "pair_id": self.pair_id,
            "arm_id": self.arm_id, "mode": self.mode, "seam": self.seam,
            "normal_form_id": self.normal_form_id,
            "atomic_variant_id": self.atomic_variant_id,
            "before_state_id": self.before_state_id,
            "live_occurrences": [[
                row.occurrence_id, row.witness.term_sha256,
                list(row.owners), row.protected,
            ] for row in self.live_occurrences],
            "formal_hole_witness_id": self.formal_hole_witness.term_sha256,
            "later_output_class_ids": list(self.later_output_class_ids),
            "circular_service_ids": list(self.circular_service_ids),
            "future_inverse_effect_ids": list(
                self.future_inverse_effect_ids
            ),
            "forbidden_columns": list(self.forbidden_columns),
            "inherited_service_count": self.inherited_service_count,
            "peak_weight": self.peak_weight,
            "source_future_id": self.source_future_id,
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pairs": [list(row) for row in self.goal_pairs],
            "remaining_resource_ids": list(self.remaining_resource_ids),
            "used_resource_ids": list(self.used_resource_ids),
        }


LEGAL_SEAMS = {
    "R_then_X": tuple(row for row in SERVICE_SEAMS if row != "before_atomic"),
    "X_then_R": tuple(row for row in SERVICE_SEAMS if row != "before_atomic"),
    "atomic": tuple(row for row in SERVICE_SEAMS if row not in {
        "before_first_pair_step", "between_pair_steps",
    }),
}


@dataclass(frozen=True, slots=True)
class _ScheduleGroup:
    residual: ResidualDemand = field(compare=False, repr=False)
    context: ServiceSeamContext = field(compare=False, repr=False)
    matches: tuple[EndpointMatch, ...] = field(compare=False, repr=False)
    start_ordinal: int


def _descriptor(
    residual: ResidualDemand, context: ServiceSeamContext,
    match: EndpointMatch,
) -> dict[str, object]:
    return {
        "residual_id": residual.residual_id,
        "pair_id": residual.pair_id,
        "arm_id": residual.arm_id,
        "mode": residual.mode,
        "atomic_variant_id": context.atomic_variant_id,
        "seam": context.seam,
        "context_id": context.context_id,
        "service_id": match.service_id,
        "produced_gauge_choice_id": match.choice_id,
    }


def _stream_digest(schema: str, rows: Iterable[Mapping[str, object]]) -> str:
    digest = hashlib.sha256()
    digest.update(schema.encode("utf-8"))
    digest.update(b"\n")
    for row in rows:
        digest.update(json.dumps(
            dict(row), sort_keys=True, separators=(",", ":"),
        ).encode("utf-8"))
        digest.update(b"\n")
    return digest.hexdigest()


@dataclass(frozen=True, slots=True)
class OrdinalServiceSchedule:
    manifest: ServiceScheduleManifest
    groups: tuple[_ScheduleGroup, ...] = field(compare=False, repr=False)
    group_ends: tuple[int, ...]
    candidate_census: tuple[CandidateCensus, ...]
    foundation: IngressFoundation = field(compare=False, repr=False)

    def __len__(self) -> int:
        return self.manifest.total_rows

    def _locate(self, ordinal: int) -> tuple[_ScheduleGroup, int]:
        _require(type(ordinal) is int and 0 <= ordinal < len(self),
                 "service schedule ordinal is outside the frozen manifest")
        group_index = bisect_right(self.group_ends, ordinal)
        group = self.groups[group_index]
        return group, ordinal - group.start_ordinal

    def descriptor_at(self, ordinal: int) -> dict[str, object]:
        group, offset = self._locate(ordinal)
        return _descriptor(group.residual, group.context, group.matches[offset])

    def row_at(self, ordinal: int) -> ServiceScheduleRow:
        group, offset = self._locate(ordinal)
        match = group.matches[offset]
        return ServiceScheduleRow.create(
            schedule_manifest_id=self.manifest.manifest_id,
            ordinal=ordinal, residual_id=group.residual.residual_id,
            pair_id=group.residual.pair_id, arm_id=group.residual.arm_id,
            mode=group.residual.mode,
            atomic_variant_id=group.context.atomic_variant_id,
            seam=group.context.seam, service_id=match.service_id,
            produced_gauge_choice_id=match.choice_id,
        )

    def objects_at(self, ordinal: int) -> tuple[
        ResidualDemand, ServiceSeamContext, EndpointMatch, object
    ]:
        group, offset = self._locate(ordinal)
        match = group.matches[offset]
        return (
            group.residual, group.context, match,
            self.foundation.endpoint_index.service(match.service_id),
        )


def compile_service_schedule(
    *, residuals: Sequence[ResidualDemand],
    seam_contexts: Sequence[ServiceSeamContext],
    foundation: IngressFoundation,
    static_manifest_id: str, atomic_variant_manifest_id: str,
    residual_atlas_id: str,
) -> OrdinalServiceSchedule:
    for identifier in (
        static_manifest_id, atomic_variant_manifest_id, residual_atlas_id,
    ):
        _require(valid_id(identifier), "schedule input manifest ID is malformed")
    residual_rows = tuple(sorted(residuals, key=lambda row: row.residual_id))
    _require(len({row.residual_id for row in residual_rows}) == len(residual_rows),
             "schedule repeats a residual")
    residual_by_id = {row.residual_id: row for row in residual_rows}
    contexts = tuple(sorted(seam_contexts, key=lambda row: (
        row.residual_id, row.mode,
        "" if row.atomic_variant_id is None else row.atomic_variant_id,
        SERVICE_SEAMS.index(row.seam), row.context_id,
    )))
    for context in contexts:
        _require(context.residual_id in residual_by_id,
                 "service seam references an unknown residual")
        residual = residual_by_id[context.residual_id]
        _require(
            context.pair_id == residual.pair_id
            and context.arm_id == residual.arm_id
            and context.mode == residual.mode
            and context.seam in LEGAL_SEAMS[residual.mode]
            and context.inherited_service_count == 0,
            "service seam is mode-incompatible or already used one service",
        )
    matches_by_residual: dict[str, tuple[EndpointMatch, ...]] = {}
    census = []
    for residual in residual_rows:
        matches, row_census = endpoint_candidates(
            residual, foundation.endpoint_index,
        )
        matches_by_residual[residual.residual_id] = matches
        census.append(row_census)
    groups = []
    ordinal = 0
    for context in contexts:
        matches = matches_by_residual[context.residual_id]
        if not matches:
            continue
        residual = residual_by_id[context.residual_id]
        groups.append(_ScheduleGroup(residual, context, matches, ordinal))
        ordinal += len(matches)
    group_rows = tuple(groups)

    def descriptors() -> Iterable[dict[str, object]]:
        for group in group_rows:
            for match in group.matches:
                yield _descriptor(group.residual, group.context, match)

    ordering_digest = _stream_digest(
        "plan24_service_schedule_order_v1",
        ({"ordinal": index, "key": list(row.values())}
         for index, row in enumerate(descriptors())),
    )
    payload_digest = _stream_digest(
        "plan24_service_schedule_payload_v1", descriptors(),
    )
    manifest = ServiceScheduleManifest.create(
        static_manifest_id=static_manifest_id,
        atomic_variant_manifest_id=atomic_variant_manifest_id,
        residual_atlas_id=residual_atlas_id,
        ingress_atlas_id=foundation.ingress_atlas_id,
        total_rows=ordinal, ordering_rule=SCHEDULE_ORDERING_RULE,
        ordering_digest=ordering_digest, payload_digest=payload_digest,
        seam_names=SERVICE_SEAMS,
    )
    ends = tuple(group.start_ordinal + len(group.matches)
                 for group in group_rows)
    return OrdinalServiceSchedule(
        manifest, group_rows, ends, tuple(census), foundation,
    )


@dataclass(frozen=True, slots=True)
class _AppliedOccurrence:
    witness: TermWitness = field(compare=False, repr=False)
    owners: tuple[str, ...]
    source_occurrence_id: str | None


@dataclass(frozen=True, slots=True)
class AppliedServiceState:
    state_id: str
    live_occurrences: tuple[_AppliedOccurrence, ...] = field(compare=False, repr=False)
    peak_weight: int


@dataclass(frozen=True, slots=True)
class _ServiceApplicationOutcome:
    state: AppliedServiceState | None
    guard_status: str | None
    conflict_ids: tuple[str, ...]
    missing_terms: tuple[TermWitness, ...]
    required_adapters: tuple[GaugeAdapter, ...]
    selected_occurrence_ids: tuple[str, ...]

    def __iter__(self):
        # Preserve the private five-tuple diagnostic surface used by the
        # bounded service-lift regression while retaining the new trace data.
        yield self.state
        yield self.guard_status
        yield self.conflict_ids
        yield self.missing_terms
        yield self.required_adapters


def _canonical_relative_occurrences(
    values: Iterable[RelativeOccurrence],
) -> tuple[RelativeOccurrence, ...]:
    rows = tuple(sorted(values, key=lambda row: (
        row.witness.term_key, full_witness_class_id(row.witness),
        row.instance_ordinal, row.occurrence_id,
    )))
    _require(
        all(type(row) is RelativeOccurrence for row in rows)
        and len({row.occurrence_id for row in rows}) == len(rows),
        "suffix trace occurrence ledger is malformed",
    )
    return rows


@dataclass(frozen=True, slots=True)
class ServiceSuffixStepTrace:
    """One literal remaining-route transaction after service injection."""

    step_role: str
    operation_id: str
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    relative_formal_witness: TermWitness | None = field(
        compare=False, repr=False,
    )
    before_state_id: str
    before_occurrences: tuple[RelativeOccurrence, ...] = field(
        compare=False, repr=False,
    )
    selected_occurrence_ids: tuple[str, ...]
    missing_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    gauge_adapters: tuple[GaugeAdapter, ...] = field(compare=False, repr=False)
    produced_occurrences: tuple[RelativeOccurrence, ...] = field(
        compare=False, repr=False,
    )
    canceled_occurrence_pairs: tuple[tuple[str, str], ...]
    after_occurrences: tuple[RelativeOccurrence, ...] | None = field(
        compare=False, repr=False,
    )
    after_state_id: str | None
    remaining_resource_ids_before: tuple[str, ...]
    used_resource_ids_before: tuple[str, ...]
    remaining_resource_ids_after: tuple[str, ...] | None
    used_resource_ids_after: tuple[str, ...] | None
    status: str
    reason: str

    def __post_init__(self) -> None:
        before = _canonical_relative_occurrences(self.before_occurrences)
        produced = _canonical_relative_occurrences(self.produced_occurrences)
        after = (
            None if self.after_occurrences is None
            else _canonical_relative_occurrences(self.after_occurrences)
        )
        canceled = tuple(sorted(set(tuple(sorted(pair))
                                    for pair in self.canceled_occurrence_pairs)))

        # Rebuild the exact-first, then harmless-gauge source selection.  A
        # blocked transaction may inspect a partial source side, but it never
        # commits that partial selection.
        pending = list(before)
        tentative_selected: list[RelativeOccurrence] = []
        expected_missing: list[TermWitness] = []
        expected_adapters: list[GaugeAdapter] = []
        for wanted in self.required_terms:
            found = next((
                index for index, actual in enumerate(pending)
                if actual.witness.term_sha256 == wanted.term_sha256
            ), None)
            if found is None:
                wanted_class = full_witness_class_id(wanted)
                found = next((
                    index for index, actual in enumerate(pending)
                    if full_witness_class_id(actual.witness) == wanted_class
                ), None)
            if found is None:
                expected_missing.append(wanted)
                continue
            actual = pending.pop(found)
            tentative_selected.append(actual)
            if actual.witness != wanted:
                expected_adapters.append(_gauge_adapter(
                    actual.witness, wanted,
                ))
        expected_selected_ids = tuple(sorted(
            row.occurrence_id for row in tentative_selected
        ))
        expected_missing_rows = _canonical_witnesses(expected_missing)
        expected_adapter_rows = tuple(sorted(
            expected_adapters, key=lambda row: row.adapter_id,
        ))

        selected_set = set(self.selected_occurrence_ids)
        attempted_rows = {
            row.occurrence_id: row for row in before
            if row.occurrence_id not in selected_set
        }
        for row in produced:
            _require(
                row.occurrence_id not in attempted_rows,
                "remaining-route output reuses a live occurrence ID",
            )
            attempted_rows[row.occurrence_id] = row
        canceled_ids: set[str] = set()
        cancellation_ok = True
        for left_id, right_id in canceled:
            if (left_id == right_id or left_id in canceled_ids
                    or right_id in canceled_ids
                    or left_id not in attempted_rows
                    or right_id not in attempted_rows):
                cancellation_ok = False
                break
            left = attempted_rows[left_id].witness
            right = attempted_rows[right_id].witness
            if (left.column != right.column
                    or term_sum((left, right))):
                cancellation_ok = False
                break
            canceled_ids.update((left_id, right_id))
        reconstructed_after = _canonical_relative_occurrences(
            row for occurrence_id, row in attempted_rows.items()
            if occurrence_id not in canceled_ids
        )

        produced_witnesses = _canonical_witnesses(
            row.witness for row in produced
        )
        produced_ledger_ok = (
            not produced
            or produced_witnesses == self.produced_terms
            and all(row.operation_id == self.operation_id for row in produced)
        )
        source_owner_union = {
            owner for row in tentative_selected for owner in row.owners
        }
        owner_flow_ok = True
        if produced:
            produced_owner_sets = {row.owners for row in produced}
            if self.step_role == "formal_A_entrance":
                owner_flow_ok = (
                    len(produced_owner_sets) == 1
                    and source_owner_union < set(next(iter(
                        produced_owner_sets
                    )))
                    and len(
                        set(next(iter(produced_owner_sets)))
                        - source_owner_union
                    ) == 1
                )
            elif self.step_role != "atomic_R1_X":
                owner_flow_ok = produced_owner_sets == {
                    tuple(sorted(source_owner_union))
                }

        before_witnesses = tuple(row.witness for row in before)
        after_witnesses = (
            () if after is None else tuple(row.witness for row in after)
        )
        formal_live_ok = True
        live_tensor_ok = True
        if self.step_role == "formal_A_entrance":
            formal = self.relative_formal_witness
            if type(formal) is not TermWitness:
                formal_live_ok = False
                live_tensor_ok = False
            else:
                formal_class = full_witness_class_id(formal)
                formal_live_ok = not any(
                    row.witness.column == formal.column
                    or full_witness_class_id(row.witness) == formal_class
                    for row in before + (() if after is None else after)
                )
                if after is not None:
                    live_tensor_ok = term_sum(
                        before_witnesses + (formal,)
                    ) == term_sum(after_witnesses)
        elif after is not None:
            live_tensor_ok = (
                term_sum(before_witnesses) == term_sum(after_witnesses)
            )

        selection_ok = (
            self.missing_terms == expected_missing_rows
            and self.gauge_adapters == expected_adapter_rows
            and (
                not expected_missing_rows
                and (
                    self.selected_occurrence_ids == expected_selected_ids
                    or self.status == "blocked"
                    and not self.selected_occurrence_ids
                    and not produced and not canceled
                )
                or bool(expected_missing_rows)
                and not self.selected_occurrence_ids
                and not produced and not canceled
            )
        )
        _require(
            valid_id(self.operation_id)
            and self.required_terms == _canonical_witnesses(self.required_terms)
            and self.produced_terms == _canonical_witnesses(self.produced_terms)
            and (
                self.step_role == "formal_A_entrance"
                and type(self.relative_formal_witness) is TermWitness
                and term_sum(self.required_terms + (
                    self.relative_formal_witness,
                )) == term_sum(self.produced_terms)
                or self.step_role != "formal_A_entrance"
                and self.relative_formal_witness is None
                and term_sum(self.required_terms) == term_sum(self.produced_terms)
            )
            and valid_id(self.before_state_id)
            and self.before_occurrences == before
            and self.selected_occurrence_ids
            == tuple(sorted(set(self.selected_occurrence_ids)))
            and set(self.selected_occurrence_ids)
            <= {row.occurrence_id for row in before}
            and self.missing_terms == _canonical_witnesses(self.missing_terms)
            and self.gauge_adapters == tuple(sorted(
                self.gauge_adapters, key=lambda row: row.adapter_id,
            ))
            and self.produced_occurrences == produced
            and self.canceled_occurrence_pairs == canceled
            and selection_ok and produced_ledger_ok
            and cancellation_ok and owner_flow_ok
            and formal_live_ok and live_tensor_ok
            and (after is None or self.after_occurrences == after)
            and (
                self.status == "applied" and valid_id(self.after_state_id)
                or self.status == "blocked" and self.after_state_id is None
            )
            and self.remaining_resource_ids_before
            == tuple(sorted(set(self.remaining_resource_ids_before)))
            and self.used_resource_ids_before
            == tuple(sorted(set(self.used_resource_ids_before)))
            and self.remaining_resource_ids_after == (
                None if self.remaining_resource_ids_after is None else
                tuple(sorted(set(self.remaining_resource_ids_after)))
            )
            and self.used_resource_ids_after == (
                None if self.used_resource_ids_after is None else
                tuple(sorted(set(self.used_resource_ids_after)))
            )
            and self.status in {"applied", "blocked"}
            and bool(self.reason)
            and (
                self.status == "applied" and after is not None
                and self.selected_occurrence_ids == expected_selected_ids
                and not expected_missing_rows
                and produced_witnesses == self.produced_terms
                and after == reconstructed_after
                and self.remaining_resource_ids_after is not None
                and self.used_resource_ids_after is not None
                or self.status == "blocked" and after is None
                and self.remaining_resource_ids_after is None
                and self.used_resource_ids_after is None
            ),
            "remaining-route step is not a lossless transaction",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "step_role": self.step_role,
            "operation_id": self.operation_id,
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "relative_formal_witness": (
                None if self.relative_formal_witness is None
                else self.relative_formal_witness.to_data()
            ),
            "before_state_id": self.before_state_id,
            "before_occurrences": [
                row.to_data() for row in self.before_occurrences
            ],
            "selected_occurrence_ids": list(self.selected_occurrence_ids),
            "missing_terms": [row.to_data() for row in self.missing_terms],
            "gauge_adapters": [row.to_data() for row in self.gauge_adapters],
            "produced_occurrences": [
                row.to_data() for row in self.produced_occurrences
            ],
            "canceled_occurrence_pairs": [
                list(row) for row in self.canceled_occurrence_pairs
            ],
            "after_occurrences": (
                None if self.after_occurrences is None else [
                    row.to_data() for row in self.after_occurrences
                ]
            ),
            "after_state_id": self.after_state_id,
            "resource_before": {
                "remaining_resource_ids": list(
                    self.remaining_resource_ids_before
                ),
                "used_resource_ids": list(self.used_resource_ids_before),
            },
            "resource_after": (
                None if self.remaining_resource_ids_after is None else {
                    "remaining_resource_ids": list(
                        self.remaining_resource_ids_after
                    ),
                    "used_resource_ids": list(
                        self.used_resource_ids_after or ()
                    ),
                }
            ),
            "status": self.status,
            "reason": self.reason,
        }


@dataclass(frozen=True, slots=True)
class ServiceSuffixTrace:
    """Complete literal route from service injection through repair."""

    injection_status: str
    injection_reason: str
    injected_phase: str | None
    injected_state_id: str | None
    injected_occurrences: tuple[RelativeOccurrence, ...] | None = field(
        compare=False, repr=False,
    )
    injected_remaining_resource_ids: tuple[str, ...] | None
    injected_used_resource_ids: tuple[str, ...] | None
    extra_output_witness_ids: tuple[str, ...]
    extra_output_occurrence_ids: tuple[str, ...]
    steps: tuple[ServiceSuffixStepTrace, ...] = field(compare=False, repr=False)
    repair: ServiceSuffixStepTrace | None = field(compare=False, repr=False)
    final_state_id: str | None
    final_occurrences: tuple[RelativeOccurrence, ...] | None = field(
        compare=False, repr=False,
    )
    final_remaining_resource_ids: tuple[str, ...] | None
    final_used_resource_ids: tuple[str, ...] | None
    extra_output_fates: tuple[tuple[str, str | None, str], ...]
    status: str
    after_state_id: str | None

    def __post_init__(self) -> None:
        injected = (
            None if self.injected_occurrences is None
            else _canonical_relative_occurrences(self.injected_occurrences)
        )
        final = (
            None if self.final_occurrences is None
            else _canonical_relative_occurrences(self.final_occurrences)
        )
        materialized_fate_ids = tuple(sorted(
            str(occurrence_id)
            for _witness_id, occurrence_id, _fate in self.extra_output_fates
            if occurrence_id is not None
        ))
        current_occurrences = injected
        current_state_id = self.injected_state_id
        current_remaining = self.injected_remaining_resource_ids
        current_used = self.injected_used_resource_ids
        blocked = False
        chain_ok = True
        for step in self.steps:
            if (blocked or current_occurrences is None
                    or step.before_state_id != current_state_id
                    or step.before_occurrences != current_occurrences
                    or step.remaining_resource_ids_before != current_remaining
                    or step.used_resource_ids_before != current_used):
                chain_ok = False
                break
            if step.status == "applied":
                current_state_id = step.after_state_id
                current_occurrences = step.after_occurrences
                current_remaining = step.remaining_resource_ids_after
                current_used = step.used_resource_ids_after
            else:
                blocked = True
        if self.repair is not None:
            repair = self.repair
            if (blocked or current_occurrences is None
                    or repair.before_state_id != current_state_id
                    or repair.before_occurrences != current_occurrences
                    or repair.remaining_resource_ids_before != current_remaining
                    or repair.used_resource_ids_before != current_used):
                chain_ok = False
            elif repair.status == "applied":
                current_state_id = repair.after_state_id
                current_occurrences = repair.after_occurrences
                current_remaining = repair.remaining_resource_ids_after
                current_used = repair.used_resource_ids_after
            else:
                blocked = True
        fate_witness_ids = tuple(sorted(
            witness_id for witness_id, _occurrence_id, _fate
            in self.extra_output_fates
        ))
        final_ids = set() if final is None else {
            row.occurrence_id for row in final
        }
        injected_by_id = {} if injected is None else {
            row.occurrence_id: row for row in injected
        }
        fate_semantics = all(
            (
                occurrence_id is None and fate == "not_materialized"
                or occurrence_id is not None
                and occurrence_id in injected_by_id
                and injected_by_id[
                    occurrence_id
                ].witness.term_sha256 == witness_id
                and fate == (
                    "live_at_injection" if final is None else
                    "survives" if occurrence_id in final_ids else
                    "consumed_or_canceled"
                )
            )
            for witness_id, occurrence_id, fate in self.extra_output_fates
        )
        _require(
            self.injection_status in {"applied", "blocked"}
            and bool(self.injection_reason)
            and self.extra_output_witness_ids
            == tuple(sorted(self.extra_output_witness_ids))
            and all(valid_id(row) for row in self.extra_output_witness_ids)
            and self.extra_output_occurrence_ids
            == tuple(sorted(set(self.extra_output_occurrence_ids)))
            and materialized_fate_ids == self.extra_output_occurrence_ids
            and fate_witness_ids == self.extra_output_witness_ids
            and (
                self.injection_status == "applied"
                and len(materialized_fate_ids)
                == len(self.extra_output_fates)
                or self.injection_status == "blocked"
                and not materialized_fate_ids
            )
            and self.extra_output_fates == tuple(sorted(
                self.extra_output_fates,
                key=lambda row: (row[0], "" if row[1] is None else row[1], row[2]),
            ))
            and all(
                valid_id(witness_id)
                and (occurrence_id is None or valid_id(occurrence_id))
                and fate in {
                    "not_materialized", "live_at_injection", "survives",
                    "consumed_or_canceled",
                }
                for witness_id, occurrence_id, fate in self.extra_output_fates
            )
            and self.status in SERVICE_JOIN_STATUSES
            and self.after_state_id == self.final_state_id
            and (
                self.injection_status == "applied"
                and valid_id(self.injected_state_id)
                and self.injected_phase is not None
                and injected is not None
                and self.injected_remaining_resource_ids is not None
                and self.injected_used_resource_ids is not None
                or self.injection_status == "blocked"
                and self.injected_state_id is None
                and self.injected_phase is None
                and injected is None
                and self.injected_remaining_resource_ids is None
                and self.injected_used_resource_ids is None
            )
            and (
                final is None and self.final_state_id is None
                and self.final_remaining_resource_ids is None
                and self.final_used_resource_ids is None
                or final is not None and valid_id(self.final_state_id)
                and self.final_remaining_resource_ids is not None
                and self.final_used_resource_ids is not None
            )
            and ((self.injection_status == "applied") == (final is not None))
            and chain_ok and fate_semantics
            and (
                final is None
                or final == current_occurrences
                and self.final_state_id == current_state_id
                and self.final_remaining_resource_ids == current_remaining
                and self.final_used_resource_ids == current_used
            )
            and (
                (self.status == "conditional_suffix")
                == (
                    self.repair is not None
                    and self.repair.status == "applied"
                    and final is not None
                    and not self.final_remaining_resource_ids
                    and all(fate == "survives"
                            for _witness_id, _occurrence_id, fate
                            in self.extra_output_fates)
                )
            ),
            "service suffix trace loses injection, extras, or endpoint state",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "injection_status": self.injection_status,
            "injection_reason": self.injection_reason,
            "injected_phase": self.injected_phase,
            "injected_state_id": self.injected_state_id,
            "injected_occurrences": (
                None if self.injected_occurrences is None else [
                    row.to_data() for row in self.injected_occurrences
                ]
            ),
            "injected_resource_state": (
                None if self.injected_remaining_resource_ids is None else {
                    "remaining_resource_ids": list(
                        self.injected_remaining_resource_ids
                    ),
                    "used_resource_ids": list(
                        self.injected_used_resource_ids or ()
                    ),
                }
            ),
            "extra_output_witness_ids": list(self.extra_output_witness_ids),
            "extra_output_occurrence_ids": list(
                self.extra_output_occurrence_ids
            ),
            "steps": [row.to_data() for row in self.steps],
            "repair": None if self.repair is None else self.repair.to_data(),
            "final_state_id": self.final_state_id,
            "final_occurrences": (
                None if self.final_occurrences is None else [
                    row.to_data() for row in self.final_occurrences
                ]
            ),
            "final_resource_state": (
                None if self.final_remaining_resource_ids is None else {
                    "remaining_resource_ids": list(
                        self.final_remaining_resource_ids
                    ),
                    "used_resource_ids": list(
                        self.final_used_resource_ids or ()
                    ),
                }
            ),
            "extra_output_fates": [{
                "witness_id": witness_id,
                "occurrence_id": occurrence_id,
                "fate": fate,
            } for witness_id, occurrence_id, fate in self.extra_output_fates],
            "status": self.status,
            "after_state_id": self.after_state_id,
        }


@dataclass(frozen=True, slots=True)
class ServiceJoinTrace:
    """Lossless source-application transaction retained beside one join."""

    join_id: str
    selected_occurrence_ids: tuple[str, ...]
    source_missing_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    required_gauge_adapters: tuple[GaugeAdapter, ...] = field(
        compare=False, repr=False,
    )
    source_transaction_status: str
    applied_occurrences: tuple[_AppliedOccurrence, ...] = field(
        compare=False, repr=False,
    )
    applied_state_id: str | None
    applied_peak_weight: int | None
    remaining_resource_ids_before: tuple[str, ...]
    remaining_resource_ids_after: tuple[str, ...]
    used_resource_ids_before: tuple[str, ...]
    used_resource_ids_after: tuple[str, ...]
    suffix_trace: ServiceSuffixTrace | None = field(compare=False, repr=False)

    def __post_init__(self) -> None:
        _require(
            valid_id(self.join_id)
            and self.selected_occurrence_ids
            == tuple(sorted(set(self.selected_occurrence_ids)))
            and self.source_missing_terms == _canonical_witnesses(
                self.source_missing_terms
            )
            and self.required_gauge_adapters == tuple(sorted(
                self.required_gauge_adapters,
                key=lambda row: row.adapter_id,
            ))
            and self.source_transaction_status in {"committed", "rolled_back"}
            and self.remaining_resource_ids_before
            == tuple(sorted(set(self.remaining_resource_ids_before)))
            and self.remaining_resource_ids_after
            == tuple(sorted(set(self.remaining_resource_ids_after)))
            and self.used_resource_ids_before
            == tuple(sorted(set(self.used_resource_ids_before)))
            and self.used_resource_ids_after
            == tuple(sorted(set(self.used_resource_ids_after)))
            and not (set(self.remaining_resource_ids_before)
                     & set(self.used_resource_ids_before))
            and not (set(self.remaining_resource_ids_after)
                     & set(self.used_resource_ids_after))
            and (self.suffix_trace is None
                 or self.source_transaction_status == "committed"
                 and type(self.suffix_trace) is ServiceSuffixTrace)
            and (
                self.source_transaction_status == "committed"
                and valid_id(self.applied_state_id)
                and type(self.applied_peak_weight) is int
                and self.applied_peak_weight >= len(self.applied_occurrences)
                or self.source_transaction_status == "rolled_back"
                and not self.applied_occurrences
                and self.applied_state_id is None
                and self.applied_peak_weight is None
            ),
            "service source trace loses selection, rollback, or resources",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "selected_occurrence_ids": list(self.selected_occurrence_ids),
            # The in-memory witnesses retain semantic term order; the wire
            # field is an opaque-ID multiset and therefore uses lexical ID
            # order without deduplicating repeated requirements.
            "source_missing_witness_ids": sorted(
                row.term_sha256 for row in self.source_missing_terms
            ),
            "required_gauge_adapters": [{
                "source_witness_id": row.source_witness.term_sha256,
                "target_witness_id": row.target_witness.term_sha256,
                "adapter_id": row.adapter_id,
            } for row in self.required_gauge_adapters],
            "source_transaction_status": self.source_transaction_status,
            "applied_occurrences": [{
                "witness": row.witness.to_data(),
                "owners": list(row.owners),
                "source_occurrence_id": row.source_occurrence_id,
            } for row in self.applied_occurrences],
            "applied_state_id": self.applied_state_id,
            "applied_peak_weight": self.applied_peak_weight,
            "remaining_resource_ids_before": list(
                self.remaining_resource_ids_before
            ),
            "remaining_resource_ids_after": list(
                self.remaining_resource_ids_after
            ),
            "used_resource_ids_before": list(self.used_resource_ids_before),
            "used_resource_ids_after": list(self.used_resource_ids_after),
            "suffix_trace": (
                None if self.suffix_trace is None
                else self.suffix_trace.to_data()
            ),
        }


@dataclass(frozen=True, slots=True)
class ReplayOutcome:
    status: str
    after_state_id: str | None
    missing_terms: tuple[TermWitness, ...] = ()
    context_conflict_ids: tuple[str, ...] = ()
    suffix_trace: ServiceSuffixTrace | None = field(compare=False, repr=False,
                                                    default=None)

    def __post_init__(self) -> None:
        _require(
            self.status in SERVICE_JOIN_STATUSES
            and (self.after_state_id is None or valid_id(self.after_state_id))
            and all(type(row) is TermWitness for row in self.missing_terms)
            and self.context_conflict_ids
            == tuple(sorted(set(self.context_conflict_ids)))
            and all(valid_id(row) for row in self.context_conflict_ids)
            and (self.suffix_trace is None
                 or type(self.suffix_trace) is ServiceSuffixTrace
                 and self.suffix_trace.status == self.status
                 and self.suffix_trace.after_state_id == self.after_state_id)
            and (self.status != "conditional_suffix"
                 or self.after_state_id is not None and not self.missing_terms),
            "suffix replay outcome is malformed",
        )


ReplayCallback = Callable[[
    ServiceScheduleRow, ServiceSeamContext, ResidualDemand,
    AppliedServiceState, EndpointMatch,
], ReplayOutcome]


def _conflict_id(label: str, **values: object) -> str:
    return stable_digest({
        "schema": "plan24_service_context_conflict_v1",
        "label": label, **values,
    })


def _formal_conflicts(
    context: ServiceSeamContext, required: Sequence[TermWitness],
    produced: Sequence[TermWitness],
) -> tuple[str, ...]:
    formal = context.formal_hole_witness
    formal_class = full_witness_class_id(formal)
    conflicts = []
    for side, rows in (("required", required), ("produced", produced)):
        for row in rows:
            binds_formal = full_witness_class_id(row) == formal_class
            pre_entrance_collision = (
                context.seam == "before_formal_entrance"
                and row.column == formal.column
            )
            if binds_formal or pre_entrance_collision:
                conflicts.append(_conflict_id(
                    "formal_hole_binding_or_collision", side=side,
                    witness_id=row.term_sha256,
                    formal_witness_id=formal.term_sha256,
                    seam=context.seam,
                ))
    if context.seam == "before_formal_entrance":
        for row in context.live_occurrences:
            if row.witness.column == formal.column:
                conflicts.append(_conflict_id(
                    "hypothetical_formal_hole_insertion_collision",
                    live_witness_id=row.witness.term_sha256,
                    formal_witness_id=formal.term_sha256,
                ))
    return tuple(sorted(set(conflicts)))


def _match_required_occurrences(
    context: ServiceSeamContext, required: Sequence[TermWitness],
) -> tuple[
    tuple[tuple[int, SeamOccurrence, TermWitness], ...],
    tuple[TermWitness, ...], tuple[GaugeAdapter, ...],
]:
    pending = list(enumerate(context.live_occurrences))
    selected = []
    missing = []
    adapters = []
    for wanted in required:
        found = next((
            position for position, (_index, actual) in enumerate(pending)
            if actual.witness.term_sha256 == wanted.term_sha256
        ), None)
        if found is None:
            wanted_class = full_witness_class_id(wanted)
            found = next((
                position for position, (_index, actual) in enumerate(pending)
                if full_witness_class_id(actual.witness) == wanted_class
            ), None)
        if found is None:
            missing.append(wanted)
            continue
        index, actual = pending.pop(found)
        selected.append((index, actual, wanted))
        if actual.witness != wanted:
            # The seam owns ``actual``; record the consumed representative's
            # direction into the service's literal required representative.
            adapters.append(_gauge_adapter(actual.witness, wanted))
    return (
        tuple(selected), _canonical_witnesses(missing),
        tuple(sorted(adapters, key=lambda row: row.adapter_id)),
    )


def _apply_service(
    context: ServiceSeamContext, residual: ResidualDemand,
    service: object,
) -> _ServiceApplicationOutcome:
    required, produced = _operation_terms(service)
    formal_conflicts = _formal_conflicts(context, required, produced)
    if formal_conflicts:
        return _ServiceApplicationOutcome(
            None, "protected_context_conflict", formal_conflicts,
            residual.missing_terms, (), (),
        )
    if (
        _service_id(service) in set(context.circular_service_ids)
        or _service_effect_id(required, produced)
        in set(context.future_inverse_effect_ids)
    ):
        conflict = _conflict_id(
            "circular_downstream_dependency", service_id=_service_id(service),
            residual_id=residual.residual_id, seam=context.seam,
        )
        return _ServiceApplicationOutcome(
            None, "circular_dependency", (conflict,),
            residual.missing_terms, (), (),
        )
    selected, missing, required_adapters = _match_required_occurrences(
        context, required,
    )
    selected_ids = tuple(sorted(
        row.occurrence_id for _index, row, _wanted in selected
    ))
    if missing:
        # A later suffix output is circular only when it is needed to cover
        # an *actual source shortfall*.  A class which is already live at the
        # seam remains a lawful independent prerequisite even when a later
        # operation happens to produce another occurrence of that class.
        if {
            full_witness_class_id(row) for row in missing
        } & set(context.later_output_class_ids):
            conflict = _conflict_id(
                "circular_downstream_dependency",
                service_id=_service_id(service),
                residual_id=residual.residual_id, seam=context.seam,
            )
            return _ServiceApplicationOutcome(
                None, "circular_dependency", (conflict,), missing,
                required_adapters, selected_ids,
            )
        return _ServiceApplicationOutcome(
            None, "source_prerequisite_absent", (), missing,
            required_adapters, selected_ids,
        )
    selected_indices = {index for index, _row, _wanted in selected}
    inherited_owners = tuple(sorted({
        owner for _index, row, _wanted in selected for owner in row.owners
    }))
    _require(inherited_owners,
             "service application selected an ownerless source side")
    live = [
        _AppliedOccurrence(row.witness, row.owners, row.occurrence_id)
        for index, row in enumerate(context.live_occurrences)
        if index not in selected_indices
    ]
    pre_frontier = (
        len(context.live_occurrences) - len(required) + len(produced)
    )
    if pre_frontier > 32:
        conflict = _conflict_id(
            "positive_expansion_frontier", service_id=_service_id(service),
            context_id=context.context_id, frontier=pre_frontier,
        )
        return _ServiceApplicationOutcome(
            None, "extra_output_obstruction", (conflict,), (),
            required_adapters, selected_ids,
        )
    from u3_plan18_cover import negate_witness

    collision = False
    for witness in produced:
        opposite = full_witness_class_id(negate_witness(witness))
        cancel_index = next((
            index for index, row in enumerate(live)
            if row.witness.column == witness.column
            and full_witness_class_id(row.witness) == opposite
        ), None)
        if cancel_index is not None:
            conflict = _conflict_id(
                "produced_endpoint_canceled_at_service_seam",
                service_id=_service_id(service),
                context_id=context.context_id,
                produced_witness_id=witness.term_sha256,
                opposite_witness_id=live[cancel_index].witness.term_sha256,
            )
            return _ServiceApplicationOutcome(
                None, "extra_output_obstruction", (conflict,), (),
                required_adapters, selected_ids,
            )
        if any(row.witness.column == witness.column for row in live):
            collision = True
            break
        live.append(_AppliedOccurrence(witness, inherited_owners, None))
    if not collision and any(
        row.witness.column in set(context.forbidden_columns) for row in live
    ):
        collision = True
    if collision:
        conflict = _conflict_id(
            "same_or_forbidden_column", service_id=_service_id(service),
            context_id=context.context_id,
        )
        return _ServiceApplicationOutcome(
            None, "column_collision", (conflict,), (),
            required_adapters, selected_ids,
        )

    protected = tuple(
        row for row in context.live_occurrences
        if row.protected or row.occurrence_id in set(
            residual.protected_occurrence_ids
        )
    )
    protected_conflicts = []
    for old in protected:
        restored = tuple(
            row for row in live
            if row.witness == old.witness and row.owners == old.owners
        )
        if len(restored) != 1:
            protected_conflicts.append(_conflict_id(
                "protected_owner_not_exactly_restored",
                occurrence_id=old.occurrence_id,
                service_id=_service_id(service),
            ))
    if protected_conflicts:
        return _ServiceApplicationOutcome(
            None, "protected_context_conflict",
            tuple(sorted(protected_conflicts)), (), required_adapters,
            selected_ids,
        )
    grounded_peak = max(context.peak_weight, pre_frontier, len(live))
    if context.seam == "before_formal_entrance":
        # The hole is non-live in the checker state but must be insertable in
        # the conditional route immediately after this service.
        grounded_peak = max(grounded_peak, len(live) + 1)
    if grounded_peak > 32:
        conflict = _conflict_id(
            "formal_prefix_peak", service_id=_service_id(service),
            context_id=context.context_id, peak=grounded_peak,
        )
        return _ServiceApplicationOutcome(
            None, "extra_output_obstruction", (conflict,), (),
            required_adapters, selected_ids,
        )
    ordered = tuple(sorted(live, key=lambda row: (
        row.witness.term_key, full_witness_class_id(row.witness),
        "" if row.source_occurrence_id is None else row.source_occurrence_id,
        row.owners,
    )))
    _require(
        term_sum(tuple(row.witness for row in ordered))
        == term_sum(tuple(row.witness for row in context.live_occurrences)),
        "service application changed the 729-coordinate tensor",
    )
    before_interface = Counter(
        (full_witness_class_id(row.witness), row.owners)
        for row in context.live_occurrences
    )
    after_interface = Counter(
        (full_witness_class_id(row.witness), row.owners)
        for row in ordered
    )
    if before_interface == after_interface:
        conflict = _conflict_id(
            "circular_same_typed_interface",
            service_id=_service_id(service),
            residual_id=residual.residual_id, seam=context.seam,
        )
        return _ServiceApplicationOutcome(
            None, "circular_dependency", (conflict,), (),
            required_adapters, selected_ids,
        )
    payload = {
        "schema": "plan24_applied_service_state_v1",
        "before_state_id": context.before_state_id,
        "service_id": _service_id(service),
        "terms": [[
            row.witness.term_sha256, list(row.owners), row.source_occurrence_id,
        ] for row in ordered],
    }
    state = AppliedServiceState(
        stable_digest(payload), ordered,
        grounded_peak,
    )
    return _ServiceApplicationOutcome(
        state, None, (), (), required_adapters, selected_ids,
    )


def _default_replay(
    _row: ServiceScheduleRow, _context: ServiceSeamContext,
    _residual: ResidualDemand, state: AppliedServiceState,
    _match: EndpointMatch,
) -> ReplayOutcome:
    return ReplayOutcome("suffix_replay_failure", state.state_id)


def _evaluate_service_join_detail(
    schedule: OrdinalServiceSchedule, ordinal: int, *,
    replay: ReplayCallback | None = None,
) -> tuple[ServiceJoin, ServiceJoinTrace]:
    row = schedule.row_at(ordinal)
    residual, context, match, service = schedule.objects_at(ordinal)
    _require(
        row.service_id == match.service_id
        and row.produced_gauge_choice_id == match.choice_id,
        "schedule row and endpoint match disagree",
    )
    required, produced = _operation_terms(service)
    _selected, source_missing, _source_adapters = (
        _match_required_occurrences(context, required)
    )
    application = _apply_service(context, residual, service)
    state = application.state
    adapters = tuple(sorted(
        application.required_adapters + match.gauge_adapters,
        key=lambda adapter: adapter.adapter_id,
    ))
    if state is None:
        status = application.guard_status or "suffix_replay_failure"
        outcome_state = None
        outcome_missing = application.missing_terms
        outcome_conflicts = application.conflict_ids
    else:
        outcome = (replay or _default_replay)(
            row, context, residual, state, match,
        )
        status = outcome.status
        outcome_state = outcome.after_state_id
        outcome_missing = _canonical_witnesses(outcome.missing_terms)
        outcome_conflicts = tuple(sorted(set(outcome.context_conflict_ids)))
    suffix_trace = None if state is None else outcome.suffix_trace
    _require(status in SERVICE_JOIN_STATUSES,
             "suffix replay returned an unknown compact join status")
    circular = status == "circular_dependency"
    join = ServiceJoin.create(
        schedule_row_id=row.row_id, schedule_ordinal=ordinal,
        service_id=row.service_id, seam=row.seam,
        required_terms=required, produced_terms=produced,
        gauge_adapter_ids=tuple(sorted({row.adapter_id for row in adapters})),
        before_state_id=context.before_state_id,
        after_state_id=outcome_state,
        missing_terms=outcome_missing,
        extra_output_terms=match.extra_output_terms,
        context_conflict_ids=outcome_conflicts,
        status=status, circular=circular, exact_729_replay=True,
        conditional_suffix_success=status == "conditional_suffix",
    )
    committed = state is not None
    final_remaining_resources = context.remaining_resource_ids
    final_used_resources = context.used_resource_ids
    if suffix_trace is not None \
            and suffix_trace.final_remaining_resource_ids is not None:
        final_remaining_resources = (
            suffix_trace.final_remaining_resource_ids
        )
        final_used_resources = suffix_trace.final_used_resource_ids or ()
    trace = ServiceJoinTrace(
        join_id=join.join_id,
        selected_occurrence_ids=application.selected_occurrence_ids,
        source_missing_terms=source_missing,
        required_gauge_adapters=application.required_adapters,
        source_transaction_status=("committed" if committed else "rolled_back"),
        applied_occurrences=(
            () if state is None else state.live_occurrences
        ),
        applied_state_id=None if state is None else state.state_id,
        applied_peak_weight=None if state is None else state.peak_weight,
        remaining_resource_ids_before=context.remaining_resource_ids,
        remaining_resource_ids_after=final_remaining_resources,
        used_resource_ids_before=context.used_resource_ids,
        used_resource_ids_after=final_used_resources,
        suffix_trace=suffix_trace,
    )
    return join, trace


def evaluate_service_join(
    schedule: OrdinalServiceSchedule, ordinal: int, *,
    replay: ReplayCallback | None = None,
) -> ServiceJoin:
    return _evaluate_service_join_detail(
        schedule, ordinal, replay=replay,
    )[0]


@dataclass(frozen=True, slots=True)
class ExecutionBindings:
    cut_atlas_id: str
    contract_atlas_id: str
    environment_id: str

    def __post_init__(self) -> None:
        _require(all(valid_id(row) for row in (
            self.cut_atlas_id, self.contract_atlas_id, self.environment_id,
        )), "service execution binding ID is malformed")


@dataclass(frozen=True, slots=True)
class ServiceExecutionResult:
    schedule_manifest_id: str
    total_schedule_rows: int
    joins: tuple[ServiceJoin, ...]
    join_traces: tuple[ServiceJoinTrace, ...]
    cursor: InclusiveServiceCursor | None
    complete: bool
    next_ordinal: int
    invocation_start_ordinal: int
    invocation_attempt_count: int
    prior_processed_prefix_digest: str
    processed_prefix_digest: str
    retained_result_ids: tuple[str, ...]
    retained_residual_ids: tuple[str, ...]
    serialized_output_bytes: int
    result_id: str

    def __post_init__(self) -> None:
        payload = self._payload()
        _require(
            valid_id(self.schedule_manifest_id)
            and type(self.total_schedule_rows) is int
            and self.total_schedule_rows >= 0
            and self.joins == tuple(self.joins)
            and self.join_traces == tuple(self.join_traces)
            and len(self.joins) == len(self.join_traces)
            and all(type(row) is ServiceJoin for row in self.joins)
            and all(type(row) is ServiceJoinTrace
                    for row in self.join_traces)
            and all(
                trace.join_id == join.join_id
                for join, trace in zip(self.joins, self.join_traces)
            )
            and type(self.complete) is bool
            and type(self.next_ordinal) is int
            and 0 <= self.next_ordinal <= self.total_schedule_rows
            and type(self.invocation_start_ordinal) is int
            and 0 <= self.invocation_start_ordinal <= self.next_ordinal
            and type(self.invocation_attempt_count) is int
            and self.invocation_attempt_count == len(self.joins)
            == self.next_ordinal - self.invocation_start_ordinal
            and tuple(row.schedule_ordinal for row in self.joins)
            == tuple(range(self.invocation_start_ordinal, self.next_ordinal))
            and valid_id(self.prior_processed_prefix_digest)
            and valid_id(self.processed_prefix_digest)
            and self.processed_prefix_digest == _extend_prefix_digest(
                self.schedule_manifest_id,
                self.prior_processed_prefix_digest,
                self.invocation_start_ordinal, self.joins,
            )
            and self.retained_result_ids
            == tuple(sorted(set(self.retained_result_ids)))
            and self.retained_residual_ids
            == tuple(sorted(set(self.retained_residual_ids)))
            and all(valid_id(row) for row in (
                self.retained_result_ids + self.retained_residual_ids
            ))
            and {
                row.join_id for row in self.joins
                if row.conditional_suffix_success
            } <= set(self.retained_result_ids)
            and type(self.serialized_output_bytes) is int
            and self.serialized_output_bytes == sum(
                _join_size(join, trace)
                for join, trace in zip(self.joins, self.join_traces)
            )
            and (
                self.complete and self.cursor is None
                and self.next_ordinal == self.total_schedule_rows
                or not self.complete and self.cursor is not None
                and self.next_ordinal == self.cursor.next_service_ordinal
                and self.total_schedule_rows == self.cursor.total_schedule_rows
                and self.schedule_manifest_id
                == self.cursor.service_schedule_manifest_id
                and self.processed_prefix_digest
                == self.cursor.processed_prefix_digest
                and self.retained_result_ids
                == self.cursor.retained_result_ids
                and self.retained_residual_ids
                == self.cursor.retained_residual_ids
                and self.invocation_start_ordinal
                == self.cursor.invocation_start_ordinal
                and self.invocation_attempt_count
                == self.cursor.invocation_attempt_count
                and self.serialized_output_bytes
                == self.cursor.serialized_output_bytes
            )
            and valid_id(self.result_id)
            and self.result_id == stable_digest(payload),
            "service execution result is stale, skipped, or outside its chunk",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_service_execution_result_v2",
            "schedule_manifest_id": self.schedule_manifest_id,
            "total_schedule_rows": self.total_schedule_rows,
            "join_ids": [row.join_id for row in self.joins],
            "join_trace_digests": [
                stable_digest(row.to_data()) for row in self.join_traces
            ],
            "cursor_id": None if self.cursor is None else self.cursor.cursor_id,
            "complete": self.complete, "next_ordinal": self.next_ordinal,
            "invocation_start_ordinal": self.invocation_start_ordinal,
            "invocation_attempt_count": self.invocation_attempt_count,
            "prior_processed_prefix_digest": (
                self.prior_processed_prefix_digest
            ),
            "processed_prefix_digest": self.processed_prefix_digest,
            "retained_result_ids": list(self.retained_result_ids),
            "retained_residual_ids": list(self.retained_residual_ids),
            "serialized_output_bytes": self.serialized_output_bytes,
            "chunk_local_rows": True,
        }


def _prefix_digest(
    schedule: OrdinalServiceSchedule, joins: Sequence[ServiceJoin],
) -> str:
    digest = stable_digest({
        "schema": "plan24_service_processed_prefix_v1",
        "schedule_manifest_id": schedule.manifest.manifest_id,
        "empty": True,
    })
    return _extend_prefix_digest(
        schedule.manifest.manifest_id, digest, 0, joins,
    )


def _extend_prefix_digest(
    schedule_manifest_id: str, prior_digest: str, start_ordinal: int,
    joins: Sequence[ServiceJoin],
) -> str:
    digest = prior_digest
    for offset, join in enumerate(joins):
        ordinal = start_ordinal + offset
        _require(
            join.schedule_ordinal == ordinal,
            "processed-prefix digest received a skipped service join",
        )
        digest = stable_digest({
            "schema": "plan24_service_processed_prefix_link_v1",
            "schedule_manifest_id": schedule_manifest_id,
            "previous_digest": digest,
            "schedule_ordinal": ordinal,
            "join_id": join.join_id,
        })
    return digest


def _join_size(join: ServiceJoin, trace: ServiceJoinTrace) -> int:
    return len(json.dumps(
        {**join.to_data(), **trace.to_data()},
        sort_keys=True, separators=(",", ":"),
    ).encode("utf-8"))


def _validate_resume(
    schedule: OrdinalServiceSchedule, cursor: InclusiveServiceCursor,
    joins: Sequence[ServiceJoin], traces: Sequence[ServiceJoinTrace],
    bindings: ExecutionBindings,
    maximum_attempts: int, maximum_output_bytes: int,
) -> int:
    ordinal = cursor.next_service_ordinal
    row = schedule.row_at(ordinal)
    residual, context, match, _service = schedule.objects_at(ordinal)
    _require(
        cursor.service_schedule_manifest_id == schedule.manifest.manifest_id
        and cursor.cut_atlas_id == bindings.cut_atlas_id
        and cursor.contract_atlas_id == bindings.contract_atlas_id
        and cursor.environment_id == bindings.environment_id
        and cursor.ingress_atlas_id == schedule.manifest.ingress_atlas_id
        and cursor.static_manifest_id == schedule.manifest.static_manifest_id
        and cursor.atomic_variant_manifest_id
        == schedule.manifest.atomic_variant_manifest_id
        and cursor.total_schedule_rows == len(schedule)
        and cursor.ordering_digest == schedule.manifest.ordering_digest
        and cursor.payload_digest == schedule.manifest.payload_digest
        and cursor.next_schedule_row_id == row.row_id
        and cursor.next_service_id == row.service_id
        and cursor.processed_count == ordinal == len(joins)
        and cursor.processed_prefix_digest == _prefix_digest(schedule, joins)
        and cursor.pair_id == residual.pair_id
        and cursor.normal_form_id == context.normal_form_id
        and cursor.atomic_variant_id == context.atomic_variant_id
        and cursor.residual_id == residual.residual_id
        and cursor.arm_id == residual.arm_id and cursor.mode == residual.mode
        and cursor.seam == context.seam
        and cursor.produced_gauge_choice_id == match.choice_id
        and cursor.maximum_attempts == maximum_attempts
        and cursor.maximum_output_bytes == maximum_output_bytes
        and len(traces) == len(joins)
        and all(
            trace.join_id == join.join_id
            for join, trace in zip(joins, traces)
        )
        and cursor.serialized_output_bytes == sum(
            _join_size(joins[index], traces[index])
            for index in range(
                cursor.invocation_start_ordinal,
                cursor.next_service_ordinal,
            )
        )
        and all(
            join.schedule_row_id == schedule.row_at(index).row_id
            and join.service_id == schedule.row_at(index).service_id
            and join.seam == schedule.row_at(index).seam
            for index, join in enumerate(joins)
        )
        and cursor.retained_result_ids == tuple(sorted(
            join.join_id for join in joins
            if join.conditional_suffix_success
        ))
        and cursor.retained_residual_ids == tuple(sorted(
            row.residual_id for row in schedule.candidate_census
        )),
        "service cursor is stale or not the inclusive first-unvisited row",
    )
    return ordinal


def _make_cursor(
    *, schedule: OrdinalServiceSchedule, ordinal: int,
    joins: Sequence[ServiceJoin], bindings: ExecutionBindings,
    invocation_start_ordinal: int, invocation_attempt_count: int,
    serialized_output_bytes: int,
    maximum_attempts: int, maximum_output_bytes: int, stop_reason: str,
) -> InclusiveServiceCursor:
    row = schedule.row_at(ordinal)
    residual, context, match, _service = schedule.objects_at(ordinal)
    return InclusiveServiceCursor.create(
        cut_atlas_id=bindings.cut_atlas_id,
        contract_atlas_id=bindings.contract_atlas_id,
        ingress_atlas_id=schedule.manifest.ingress_atlas_id,
        environment_id=bindings.environment_id,
        static_manifest_id=schedule.manifest.static_manifest_id,
        atomic_variant_manifest_id=schedule.manifest.atomic_variant_manifest_id,
        service_schedule_manifest_id=schedule.manifest.manifest_id,
        pair_id=residual.pair_id, normal_form_id=context.normal_form_id,
        atomic_variant_id=context.atomic_variant_id,
        residual_id=residual.residual_id, arm_id=residual.arm_id,
        mode=residual.mode, seam=context.seam,
        produced_gauge_choice_id=match.choice_id,
        total_schedule_rows=len(schedule),
        ordering_digest=schedule.manifest.ordering_digest,
        payload_digest=schedule.manifest.payload_digest,
        next_schedule_row_id=row.row_id, next_service_id=row.service_id,
        next_service_ordinal=ordinal, processed_count=ordinal,
        invocation_start_ordinal=invocation_start_ordinal,
        invocation_attempt_count=invocation_attempt_count,
        processed_prefix_digest=_prefix_digest(schedule, joins),
        retained_result_ids=tuple(sorted(
            row.join_id for row in joins if row.conditional_suffix_success
        )),
        retained_residual_ids=tuple(sorted(
            row.residual_id for row in schedule.candidate_census
        )),
        maximum_attempts=maximum_attempts,
        maximum_output_bytes=maximum_output_bytes,
        serialized_output_bytes=serialized_output_bytes,
        stop_reason=stop_reason,
    )


def execute_service_schedule(
    schedule: OrdinalServiceSchedule, *, bindings: ExecutionBindings,
    replay: ReplayCallback | None = None,
    prior_joins: Sequence[ServiceJoin] = (),
    prior_join_traces: Sequence[ServiceJoinTrace] = (),
    resume_cursor: InclusiveServiceCursor | None = None,
    maximum_attempts: int = MAX_SERVICE_JOIN_ATTEMPTS,
    maximum_output_bytes: int = MAX_SERIALIZED_OUTPUT_BYTES,
) -> ServiceExecutionResult:
    _require(
        type(maximum_attempts) is int and maximum_attempts > 0
        and type(maximum_output_bytes) is int and maximum_output_bytes > 0,
        "service execution caps must be positive integers",
    )
    previous = tuple(prior_joins)
    supplied_traces = tuple(prior_join_traces)
    _require(
        all(type(row) is ServiceJoin and row.schedule_ordinal == index
            for index, row in enumerate(previous)),
        "prior service joins are not a complete ordinal prefix",
    )
    _require(
        len(previous) == len(supplied_traces)
        and all(type(row) is ServiceJoinTrace for row in supplied_traces)
        and all(
            trace.join_id == join.join_id
            for join, trace in zip(previous, supplied_traces)
        ),
        "prior service joins and traces are not one lossless prefix",
    )
    previous_traces = []
    for index, prior in enumerate(previous):
        replayed, trace = _evaluate_service_join_detail(
            schedule, index, replay=replay,
        )
        _require(
            replayed == prior
            and trace.to_data() == supplied_traces[index].to_data(),
            "prior join or trace differs from lossless source replay",
        )
        previous_traces.append(trace)
    if resume_cursor is None:
        _require(not previous,
                 "prior joins require their inclusive resume cursor")
        ordinal = 0
    else:
        ordinal = _validate_resume(
            schedule, resume_cursor, previous, previous_traces, bindings,
            maximum_attempts, maximum_output_bytes,
        )
    invocation_start = ordinal
    prior_digest = _prefix_digest(schedule, previous)
    prefix_joins = list(previous)
    joins = []
    traces = []
    invocation_count = 0
    serialized = 0
    cursor = None
    while ordinal < len(schedule):
        if invocation_count >= maximum_attempts:
            cursor = _make_cursor(
                schedule=schedule, ordinal=ordinal, joins=prefix_joins,
                bindings=bindings,
                invocation_start_ordinal=invocation_start,
                invocation_attempt_count=invocation_count,
                serialized_output_bytes=serialized,
                maximum_attempts=maximum_attempts,
                maximum_output_bytes=maximum_output_bytes,
                stop_reason="attempt_cap",
            )
            break
        candidate, trace = _evaluate_service_join_detail(
            schedule, ordinal, replay=replay,
        )
        candidate_size = _join_size(candidate, trace)
        if serialized + candidate_size > maximum_output_bytes:
            cursor = _make_cursor(
                schedule=schedule, ordinal=ordinal, joins=prefix_joins,
                bindings=bindings,
                invocation_start_ordinal=invocation_start,
                invocation_attempt_count=invocation_count,
                serialized_output_bytes=serialized,
                maximum_attempts=maximum_attempts,
                maximum_output_bytes=maximum_output_bytes,
                stop_reason="output_byte_cap",
            )
            break
        joins.append(candidate)
        traces.append(trace)
        prefix_joins.append(candidate)
        invocation_count += 1
        serialized += candidate_size
        ordinal += 1
    complete = ordinal == len(schedule)
    processed_digest = _prefix_digest(schedule, prefix_joins)
    retained_results = tuple(sorted(
        row.join_id for row in prefix_joins
        if row.conditional_suffix_success
    ))
    retained_residuals = tuple(sorted(
        row.residual_id for row in schedule.candidate_census
    ))
    values = {
        "schedule_manifest_id": schedule.manifest.manifest_id,
        "total_schedule_rows": len(schedule),
        "joins": tuple(joins), "join_traces": tuple(traces),
        "cursor": cursor, "complete": complete,
        "next_ordinal": ordinal,
        "invocation_start_ordinal": invocation_start,
        "invocation_attempt_count": invocation_count,
        "prior_processed_prefix_digest": prior_digest,
        "processed_prefix_digest": processed_digest,
        "retained_result_ids": retained_results,
        "retained_residual_ids": retained_residuals,
        "serialized_output_bytes": serialized,
    }
    provisional = object.__new__(ServiceExecutionResult)
    for name, value in values.items():
        object.__setattr__(provisional, name, value)
    object.__setattr__(
        provisional, "result_id", stable_digest(provisional._payload()),
    )
    provisional.__post_init__()
    return provisional


__all__ = [
    "AppliedServiceState", "CandidateCensus", "EndpointMatch",
    "ExecutionBindings", "IngressFoundation", "LEGAL_SEAMS",
    "MAX_SERIALIZED_OUTPUT_BYTES", "MAX_SERVICE_JOIN_ATTEMPTS",
    "OrdinalServiceSchedule", "Plan24IngressError",
    "ProducedEndpointEntry", "ProducedEndpointIndex", "ReplayOutcome",
    "SCHEDULE_ORDERING_RULE", "SeamOccurrence", "ServiceExecutionResult",
    "ServiceJoinTrace", "ServiceSeamContext", "ServiceSuffixStepTrace",
    "ServiceSuffixTrace", "build_produced_endpoint_index",
    "compile_ingress_foundation", "compile_service_schedule",
    "endpoint_candidates", "evaluate_service_join",
    "execute_service_schedule",
]
