#!/usr/bin/env python3
"""Immutable foundation records for Plan 27's two-supplier chart.

The records in this module preserve complete ``TermWitness`` objects and port
multiplicity.  Their hashes authenticate payloads; no hash is accepted as a
replacement for an operation side, selector population, or source binding.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness, term_sum
from plan22_records import SourceOwnerBinding
from plan27_fixture_data import (
    EXPECTED_EXACT_DEMAND_COUNT,
    EXPECTED_FIRST_STAGE_SEAM_PAIR_COUNT,
    EXPECTED_FIRST_STAGE_VARIANT_COUNT,
    EXPECTED_FIRST_STAGE_VIABLE_COUNT,
    EXPECTED_INCIDENT_SUPPORTS_PER_CORNER,
    EXPECTED_ONE_SERVICE_LOGICAL_ROWS,
    EXPECTED_SELECTOR_LIFT_COUNT,
    EXPECTED_SELECTOR_STRATA_PER_DEMAND,
    EXPECTED_SERVICE_COUNT,
    EXPECTED_SIGNED_RELATION_COUNT,
    EXPECTED_SUPPORT_SCHEDULE_COUNT,
    MAX_PREFIX_PEAK_WEIGHT,
    PLAN26_POPULATIONS,
    PLAN26_RECOMMENDATION,
)
from u3_branch import stable_digest


SELECTOR_SCOPES = (
    "identity", "static_service_class", "dynamic_service_class",
    "default_service_class",
)


class Plan27RecordError(ValueError):
    """A frozen handoff, exact interface, or posting record is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan27RecordError(message)


def valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _identifier(value: object, *names: str) -> str:
    for name in names:
        result = getattr(value, name, None)
        if valid_id(result):
            return str(result)
    raise Plan27RecordError(f"{type(value).__name__} has no stable identity")


def _witness_key(row: TermWitness) -> tuple[object, ...]:
    return row.term_key, row.term_sha256


def canonical_witnesses(rows: Iterable[TermWitness]) -> tuple[TermWitness, ...]:
    values = tuple(rows)
    _require(
        all(type(row) is TermWitness for row in values),
        "literal witness side lost complete TermWitness values",
    )
    return tuple(sorted(values, key=_witness_key))


def witness_counter(rows: Iterable[TermWitness]) -> tuple[tuple[str, int], ...]:
    values = tuple(rows)
    _require(all(type(row) is TermWitness for row in values),
             "witness Counter contains a non-TermWitness value")
    by_id: dict[str, TermWitness] = {}
    for row in values:
        previous = by_id.setdefault(row.term_sha256, row)
        _require(previous == row,
                 "one witness digest names two different full witnesses")
    return tuple(sorted(Counter(row.term_sha256 for row in values).items()))


def _freeze(value: object) -> object:
    if value is None or isinstance(value, (str, int, bool, float)):
        return value
    if isinstance(value, Mapping):
        return tuple(sorted((str(key), _freeze(item))
                            for key, item in value.items()))
    if isinstance(value, (tuple, list)):
        return tuple(_freeze(row) for row in value)
    method = getattr(value, "to_data", None)
    return _freeze(method()) if method is not None else repr(value)


@dataclass(frozen=True, slots=True)
class Plan27Handoff:
    plan26_handoff_id: str
    shell_result_id: str
    connector_atlas_id: str
    replay_atlas_id: str
    analysis_id: str
    decision_id: str
    plan26_populations: tuple[tuple[str, int], ...]
    plan26_recommendation: str
    support_schedule_count: int
    signed_relation_count: int
    incident_support_count: int
    exact_relation_ids: tuple[str, ...]
    demand_ids: tuple[str, ...]
    service_ids: tuple[str, ...]
    one_service_logical_rows: int
    first_stage_seam_pair_count: int
    first_stage_variant_count: int
    first_stage_viable_count: int
    selector_residual_ids: tuple[str, ...]
    peak_ceiling: int
    plan26_handoff: object = field(compare=False, repr=False)
    shell: object = field(compare=False, repr=False)
    connectors: object = field(compare=False, repr=False)
    replay: object = field(compare=False, repr=False)
    analysis: object = field(compare=False, repr=False)
    handoff_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "Plan27Handoff":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "handoff_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "handoff_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        _require(
            all(valid_id(row) for row in (
                self.plan26_handoff_id, self.shell_result_id,
                self.connector_atlas_id, self.replay_atlas_id,
                self.analysis_id, self.decision_id,
            ))
            and self.plan26_handoff_id
            == getattr(self.plan26_handoff, "handoff_id", None)
            and self.shell_result_id == getattr(self.shell, "result_id", None)
            and self.connector_atlas_id
            == getattr(self.connectors, "atlas_id", None)
            and self.replay_atlas_id == getattr(self.replay, "atlas_id", None)
            and self.analysis_id == getattr(self.analysis, "analysis_id", None)
            and self.decision_id
            == getattr(getattr(self.analysis, "decision", None),
                       "decision_id", None)
            and self.plan26_populations == PLAN26_POPULATIONS
            and self.plan26_recommendation == PLAN26_RECOMMENDATION
            and self.support_schedule_count == EXPECTED_SUPPORT_SCHEDULE_COUNT
            and self.signed_relation_count == EXPECTED_SIGNED_RELATION_COUNT
            and self.incident_support_count
            == EXPECTED_INCIDENT_SUPPORTS_PER_CORNER
            and self.exact_relation_ids
            == tuple(sorted(set(self.exact_relation_ids)))
            and len(self.exact_relation_ids) == EXPECTED_EXACT_DEMAND_COUNT
            and all(valid_id(row) for row in self.exact_relation_ids)
            and self.demand_ids == tuple(sorted(set(self.demand_ids)))
            and len(self.demand_ids) == EXPECTED_EXACT_DEMAND_COUNT
            and all(valid_id(row) for row in self.demand_ids)
            and self.service_ids == tuple(sorted(set(self.service_ids)))
            and len(self.service_ids) == EXPECTED_SERVICE_COUNT
            and all(valid_id(row) for row in self.service_ids)
            and self.one_service_logical_rows
            == EXPECTED_ONE_SERVICE_LOGICAL_ROWS
            and self.first_stage_seam_pair_count
            == EXPECTED_FIRST_STAGE_SEAM_PAIR_COUNT
            and self.first_stage_variant_count
            == EXPECTED_FIRST_STAGE_VARIANT_COUNT
            and self.first_stage_viable_count
            == EXPECTED_FIRST_STAGE_VIABLE_COUNT
            and self.selector_residual_ids
            == tuple(sorted(set(self.selector_residual_ids)))
            and len(self.selector_residual_ids) == EXPECTED_SELECTOR_LIFT_COUNT
            and all(valid_id(row) for row in self.selector_residual_ids)
            and self.peak_ceiling == MAX_PREFIX_PEAK_WEIGHT
            and self.handoff_id == stable_digest(self._payload()),
            "Plan-27 handoff lost a frozen Plan-26 count, object, or decision",
        )

    @property
    def services(self) -> tuple[object, ...]:
        return tuple(getattr(self.plan26_handoff, "services", ()))

    @property
    def source_bindings(self) -> tuple[SourceOwnerBinding, ...]:
        return tuple(getattr(
            self.plan26_handoff, "source_owner_bindings", (),
        ))

    @property
    def source_terms(self) -> tuple[TermWitness, ...]:
        return canonical_witnesses(row.witness for row in self.source_bindings)

    @property
    def target_witness(self) -> TermWitness:
        return getattr(self.plan26_handoff, "target_witness")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan27_handoff_v1",
            "plan26_handoff_id": self.plan26_handoff_id,
            "shell_result_id": self.shell_result_id,
            "connector_atlas_id": self.connector_atlas_id,
            "replay_atlas_id": self.replay_atlas_id,
            "analysis_id": self.analysis_id,
            "decision_id": self.decision_id,
            "plan26_populations": [list(row)
                                    for row in self.plan26_populations],
            "plan26_recommendation": self.plan26_recommendation,
            "support_schedule_count": self.support_schedule_count,
            "signed_relation_count": self.signed_relation_count,
            "incident_support_count": self.incident_support_count,
            "exact_relation_ids": list(self.exact_relation_ids),
            "demand_ids": list(self.demand_ids),
            "service_ids": list(self.service_ids),
            "one_service_logical_rows": self.one_service_logical_rows,
            "first_stage_seam_pair_count": self.first_stage_seam_pair_count,
            "first_stage_variant_count": self.first_stage_variant_count,
            "first_stage_viable_count": self.first_stage_viable_count,
            "selector_residual_ids": list(self.selector_residual_ids),
            "peak_ceiling": self.peak_ceiling,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "handoff_id": self.handoff_id}


@dataclass(frozen=True, slots=True)
class SelectorStratumLift:
    relation_id: str
    demand_id: str
    residual_id: str
    scope: str
    first_failure: str
    logical_count: int
    service_ids: tuple[str, ...]
    service_selector: tuple[object, ...]
    missing_companion_ids: tuple[str, ...]
    cooutput_ids: tuple[str, ...]
    residual: object = field(compare=False, repr=False)
    lift_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "SelectorStratumLift":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "lift_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "lift_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        _require(
            all(valid_id(row) for row in (
                self.relation_id, self.demand_id, self.residual_id,
            ))
            and self.scope in SELECTOR_SCOPES
            and type(self.first_failure) is str and self.first_failure
            and type(self.logical_count) is int and self.logical_count > 0
            and self.service_ids == tuple(sorted(set(self.service_ids)))
            and all(valid_id(row) for row in self.service_ids)
            and ((self.scope == "identity" and self.logical_count == 1
                  and not self.service_ids)
                 or (self.scope != "identity"
                     and self.logical_count == len(self.service_ids)))
            and type(self.service_selector) is tuple
            and self.missing_companion_ids
            == tuple(sorted(self.missing_companion_ids))
            and self.cooutput_ids == tuple(sorted(self.cooutput_ids))
            and all(valid_id(row) for row in (
                *self.missing_companion_ids, *self.cooutput_ids,
            ))
            and self.lift_id == stable_digest(self._payload()),
            "selector lift lost its exact demand or service population",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan27_selector_stratum_lift_v1",
            "relation_id": self.relation_id, "demand_id": self.demand_id,
            "residual_id": self.residual_id, "scope": self.scope,
            "first_failure": self.first_failure,
            "logical_count": self.logical_count,
            "service_ids": list(self.service_ids),
            "service_selector": _freeze(self.service_selector),
            "missing_companion_ids": list(self.missing_companion_ids),
            "cooutput_ids": list(self.cooutput_ids),
        }

    def to_data(self, *, include_service_ids: bool = True) -> dict[str, object]:
        result = {**self._payload(), "lift_id": self.lift_id}
        if not include_service_ids:
            result["service_ids_sha256"] = stable_digest(result["service_ids"])
            result["service_ids"] = []
        return result


@dataclass(frozen=True, slots=True)
class DemandInterface:
    relation_id: str
    demand_id: str
    relation: object = field(compare=False, repr=False)
    target_witness: TermWitness
    r2_witness: TermWitness
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    source_bindings: tuple[SourceOwnerBinding, ...]
    missing_companions: tuple[TermWitness, ...]
    cooutputs: tuple[TermWitness, ...]
    selector_lift_ids: tuple[str, ...]
    protected_m_witness_id: str
    protected_source_occurrence_id: str
    sealed_anchor_witness_ids: tuple[str, ...]
    peak_ceiling: int
    interface_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "DemandInterface":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "interface_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "interface_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        required = canonical_witnesses(self.required_terms)
        produced = canonical_witnesses(self.produced_terms)
        missing = canonical_witnesses(self.missing_companions)
        cooutputs = canonical_witnesses(self.cooutputs)
        bound = canonical_witnesses(row.witness for row in self.source_bindings)
        _require(
            valid_id(self.relation_id) and valid_id(self.demand_id)
            and self.relation_id
            == _identifier(self.relation, "relation_id", "candidate_id")
            and self.required_terms == required and required
            and self.produced_terms == produced and produced
            and term_sum(required) == term_sum(produced)
            and sum(row == self.target_witness for row in produced) == 1
            and not any(row == self.target_witness for row in required)
            and Counter(bound) + Counter(missing) == Counter(required)
            and self.missing_companions == missing
            and self.cooutputs == cooutputs
            and Counter(cooutputs)
            == Counter(produced) - Counter((self.target_witness,))
            and all(type(row) is SourceOwnerBinding and row.owners
                    for row in self.source_bindings)
            and self.selector_lift_ids
            == tuple(sorted(set(self.selector_lift_ids)))
            and len(self.selector_lift_ids)
            == EXPECTED_SELECTOR_STRATA_PER_DEMAND
            and all(valid_id(row) for row in self.selector_lift_ids)
            and valid_id(self.protected_m_witness_id)
            and valid_id(self.protected_source_occurrence_id)
            and self.sealed_anchor_witness_ids
            == tuple(sorted(set(self.sealed_anchor_witness_ids)))
            and all(valid_id(row) for row in self.sealed_anchor_witness_ids)
            and self.peak_ceiling == MAX_PREFIX_PEAK_WEIGHT
            and self.interface_id == stable_digest(self._payload()),
            "demand interface lost exact sides, target, source, or selectors",
        )

    @property
    def primary_relation(self) -> object:
        return self.relation

    @property
    def missing_terms(self) -> tuple[TermWitness, ...]:
        return self.missing_companions

    @property
    def source_present(self) -> tuple[SourceOwnerBinding, ...]:
        return self.source_bindings

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan27_demand_interface_v1",
            "relation_id": self.relation_id, "demand_id": self.demand_id,
            "target_witness": self.target_witness.to_data(),
            "r2_witness": self.r2_witness.to_data(),
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "source_bindings": [row.to_data() for row in self.source_bindings],
            "missing_companions": [row.to_data()
                                     for row in self.missing_companions],
            "cooutputs": [row.to_data() for row in self.cooutputs],
            "selector_lift_ids": list(self.selector_lift_ids),
            "protected_m_witness_id": self.protected_m_witness_id,
            "protected_source_occurrence_id": (
                self.protected_source_occurrence_id
            ),
            "sealed_anchor_witness_ids": list(self.sealed_anchor_witness_ids),
            "peak_ceiling": self.peak_ceiling,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "interface_id": self.interface_id,
                "required_counter": [list(row)
                                     for row in witness_counter(self.required_terms)],
                "produced_counter": [list(row)
                                     for row in witness_counter(self.produced_terms)]}


@dataclass(frozen=True, slots=True)
class SupplierPort:
    service_id: str
    operation_id: str
    side: str
    witness: TermWitness
    port_ordinal: int
    side_multiplicity: int
    port_id: str

    @classmethod
    def create(
        cls, *, service_id: str, operation_id: str, side: str,
        witness: TermWitness, port_ordinal: int, side_multiplicity: int,
    ) -> "SupplierPort":
        payload = {
            "schema": "plan27_supplier_port_v1", "service_id": service_id,
            "operation_id": operation_id, "side": side,
            "witness": witness.to_data(), "port_ordinal": port_ordinal,
            "side_multiplicity": side_multiplicity,
        }
        return cls(
            service_id, operation_id, side, witness, port_ordinal,
            side_multiplicity, stable_digest(payload),
        )

    def __post_init__(self) -> None:
        _require(
            valid_id(self.service_id) and valid_id(self.operation_id)
            and self.side in {"required", "produced"}
            and type(self.witness) is TermWitness
            and 0 <= self.port_ordinal < self.side_multiplicity
            and self.side_multiplicity > 0
            and self.port_id == stable_digest(self._payload()),
            "supplier port lost its exact witness, side, or multiplicity",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan27_supplier_port_v1",
            "service_id": self.service_id, "operation_id": self.operation_id,
            "side": self.side, "witness": self.witness.to_data(),
            "port_ordinal": self.port_ordinal,
            "side_multiplicity": self.side_multiplicity,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "port_id": self.port_id}


@dataclass(frozen=True, slots=True)
class ExactSideSignature:
    service_id: str
    operation_id: str
    required_counter: tuple[tuple[str, int], ...]
    produced_counter: tuple[tuple[str, int], ...]
    signature_id: str

    @classmethod
    def create(
        cls, *, service_id: str, operation_id: str,
        required: Sequence[TermWitness], produced: Sequence[TermWitness],
    ) -> "ExactSideSignature":
        values = {
            "service_id": service_id, "operation_id": operation_id,
            "required_counter": witness_counter(required),
            "produced_counter": witness_counter(produced),
        }
        payload = {
            "schema": "plan27_exact_side_signature_v1", **values,
            "required_counter": [list(row)
                                 for row in values["required_counter"]],
            "produced_counter": [list(row)
                                 for row in values["produced_counter"]],
        }
        return cls(**values, signature_id=stable_digest(payload))

    def __post_init__(self) -> None:
        _require(
            valid_id(self.service_id) and valid_id(self.operation_id)
            and self.required_counter == tuple(sorted(self.required_counter))
            and self.produced_counter == tuple(sorted(self.produced_counter))
            and bool(self.required_counter) and bool(self.produced_counter)
            and self.signature_id == stable_digest(self._payload()),
            "service side signature is incomplete or noncanonical",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan27_exact_side_signature_v1",
            "service_id": self.service_id, "operation_id": self.operation_id,
            "required_counter": [list(row) for row in self.required_counter],
            "produced_counter": [list(row) for row in self.produced_counter],
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "signature_id": self.signature_id}


@dataclass(frozen=True, slots=True)
class ExactPortPostings:
    service_ids: tuple[str, ...]
    ports: tuple[SupplierPort, ...]
    side_signatures: tuple[ExactSideSignature, ...]
    required_postings: tuple[tuple[str, tuple[str, ...]], ...]
    produced_postings: tuple[tuple[str, tuple[str, ...]], ...]
    source_applicable_service_ids: tuple[str, ...]
    postings_id: str

    @classmethod
    def create(cls, **values: object) -> "ExactPortPostings":
        payload = {
            "schema": "plan27_exact_port_postings_v1",
            "service_ids": list(values["service_ids"]),
            "port_ids": [row.port_id for row in values["ports"]],
            "side_signature_ids": [row.signature_id
                                   for row in values["side_signatures"]],
            "required_postings": [[key, list(ids)]
                                  for key, ids in values["required_postings"]],
            "produced_postings": [[key, list(ids)]
                                  for key, ids in values["produced_postings"]],
            "source_applicable_service_ids": list(
                values["source_applicable_service_ids"]
            ),
        }
        return cls(**values, postings_id=stable_digest(payload))

    def __post_init__(self) -> None:
        port_ids = {row.port_id for row in self.ports}
        service_id_set = set(self.service_ids)
        posting_ids = {
            identifier
            for _key, identifiers in (
                *self.required_postings, *self.produced_postings,
            )
            for identifier in identifiers
        }
        _require(
            self.service_ids == tuple(sorted(set(self.service_ids)))
            and all(valid_id(row) for row in self.service_ids)
            and len(self.side_signatures) == len(self.service_ids)
            and tuple(row.service_id for row in self.side_signatures)
            == self.service_ids
            and len(port_ids) == len(self.ports)
            and all(row.service_id in service_id_set
                    for row in self.ports)
            and self.required_postings
            == tuple(sorted(self.required_postings))
            and self.produced_postings
            == tuple(sorted(self.produced_postings))
            and all(ids == tuple(sorted(set(ids)))
                    for _key, ids in (
                        *self.required_postings, *self.produced_postings,
                    ))
            and posting_ids == port_ids
            and self.source_applicable_service_ids
            == tuple(sorted(set(self.source_applicable_service_ids)))
            and set(self.source_applicable_service_ids)
            <= set(self.service_ids)
            and self.postings_id == stable_digest(self._payload()),
            "exact service postings lost a service, port, or multiplicity",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan27_exact_port_postings_v1",
            "service_ids": list(self.service_ids),
            "port_ids": [row.port_id for row in self.ports],
            "side_signature_ids": [row.signature_id
                                   for row in self.side_signatures],
            "required_postings": [[key, list(ids)]
                                  for key, ids in self.required_postings],
            "produced_postings": [[key, list(ids)]
                                  for key, ids in self.produced_postings],
            "source_applicable_service_ids": list(
                self.source_applicable_service_ids
            ),
        }

    def required_for(self, witness: TermWitness | str) -> tuple[SupplierPort, ...]:
        key = witness if isinstance(witness, str) else witness.term_sha256
        ids = dict(self.required_postings).get(key, ())
        index = {row.port_id: row for row in self.ports}
        return tuple(index[row] for row in ids)

    def produced_for(self, witness: TermWitness | str) -> tuple[SupplierPort, ...]:
        key = witness if isinstance(witness, str) else witness.term_sha256
        ids = dict(self.produced_postings).get(key, ())
        index = {row.port_id: row for row in self.ports}
        return tuple(index[row] for row in ids)

    def to_data(self, *, include_ports: bool = False) -> dict[str, object]:
        port_index = self._port_index()
        signature_multiplicities = Counter(
            (row.required_counter, row.produced_counter)
            for row in self.side_signatures
        )
        signature_histogram = Counter(signature_multiplicities.values())
        required_degrees = Counter(
            len({port_index[identifier].service_id
                 for identifier in identifiers})
            for _witness_id, identifiers in self.required_postings
        )
        produced_degrees = Counter(
            len({port_index[identifier].service_id
                 for identifier in identifiers})
            for _witness_id, identifiers in self.produced_postings
        )
        return {
            **self._payload(), "postings_id": self.postings_id,
            "port_count": len(self.ports),
            "required_witness_count": len(self.required_postings),
            "produced_witness_count": len(self.produced_postings),
            "source_applicable_service_count": len(
                self.source_applicable_service_ids
            ),
            "required_service_degree_histogram": [
                [degree, count]
                for degree, count in sorted(required_degrees.items())
            ],
            "produced_service_degree_histogram": [
                [degree, count]
                for degree, count in sorted(produced_degrees.items())
            ],
            "exact_side_signature_class_count": len(
                signature_multiplicities
            ),
            "exact_side_signature_multiplicity_histogram": [
                [multiplicity, count]
                for multiplicity, count in sorted(
                    signature_histogram.items()
                )
            ],
            "exact_side_signature_multiplicities_sha256": stable_digest([
                {
                    "required_counter": [list(item) for item in required],
                    "produced_counter": [list(item) for item in produced],
                    "multiplicity": multiplicity,
                }
                for (required, produced), multiplicity in sorted(
                    signature_multiplicities.items()
                )
            ]),
            "ports": [row.to_data() for row in self.ports]
            if include_ports else [],
        }

    def _port_index(self) -> dict[str, SupplierPort]:
        return {row.port_id: row for row in self.ports}


@dataclass(frozen=True, slots=True)
class DemandInterfaceAtlas:
    handoff_id: str
    interfaces: tuple[DemandInterface, ...]
    selector_lifts: tuple[SelectorStratumLift, ...]
    postings: ExactPortPostings
    source_terms: tuple[TermWitness, ...]
    services: tuple[object, ...] = field(compare=False, repr=False)
    complete: bool = True
    atlas_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "DemandInterfaceAtlas":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "atlas_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "atlas_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        relation_ids = tuple(row.relation_id for row in self.interfaces)
        demand_ids = tuple(row.demand_id for row in self.interfaces)
        lift_ids = {row.lift_id for row in self.selector_lifts}
        _require(
            valid_id(self.handoff_id)
            and self.interfaces
            == tuple(sorted(self.interfaces, key=lambda row: row.demand_id))
            and len(self.interfaces) == EXPECTED_EXACT_DEMAND_COUNT
            and len(set(relation_ids)) == len(set(demand_ids))
            == EXPECTED_EXACT_DEMAND_COUNT
            and self.selector_lifts == tuple(sorted(
                self.selector_lifts,
                key=lambda row: (row.demand_id, row.lift_id),
            ))
            and len(self.selector_lifts) == EXPECTED_SELECTOR_LIFT_COUNT
            and all(set(row.selector_lift_ids) <= lift_ids
                    for row in self.interfaces)
            and all(sum(lift.logical_count for lift in self.selector_lifts
                        if lift.demand_id == row.demand_id)
                    == EXPECTED_SERVICE_COUNT + 1
                    for row in self.interfaces)
            and len(self.services) == EXPECTED_SERVICE_COUNT
            and tuple(sorted(_identifier(row, "service_id")
                             for row in self.services))
            == self.postings.service_ids
            and self.source_terms == canonical_witnesses(self.source_terms)
            and self.complete is True
            and self.atlas_id == stable_digest(self._payload()),
            "demand-interface atlas lost the 15-demand/75-selector partition",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan27_demand_interface_atlas_v1",
            "handoff_id": self.handoff_id,
            "interface_ids": [row.interface_id for row in self.interfaces],
            "selector_lift_ids": [row.lift_id for row in self.selector_lifts],
            "postings_id": self.postings.postings_id,
            "source_counter": [list(row) for row in witness_counter(
                self.source_terms
            )],
            "complete": self.complete,
        }

    def interface(self, demand_id: str) -> DemandInterface:
        try:
            return next(row for row in self.interfaces
                        if row.demand_id == demand_id)
        except StopIteration as exc:
            raise Plan27RecordError("unknown Plan-27 demand ID") from exc

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        port_by_id = {row.port_id: row for row in self.postings.ports}
        required_postings = dict(self.postings.required_postings)
        produced_postings = dict(self.postings.produced_postings)

        def degrees(
            terms: Sequence[TermWitness],
            postings: Mapping[str, tuple[str, ...]],
        ) -> list[dict[str, object]]:
            multiplicities = Counter(terms)
            return [
                {
                    "witness_id": witness.term_sha256,
                    "demand_multiplicity": multiplicity,
                    "supplier_service_degree": len({
                        port_by_id[port_id].service_id
                        for port_id in postings.get(
                            witness.term_sha256, (),
                        )
                    }),
                }
                for witness, multiplicity in sorted(
                    multiplicities.items(),
                    key=lambda item: item[0].term_sha256,
                )
            ]

        demand_summaries = []
        for interface in self.interfaces:
            missing = degrees(
                interface.missing_companions, produced_postings,
            )
            cooutputs = degrees(interface.cooutputs, required_postings)
            relevant_services = {
                port_by_id[port_id].service_id
                for witness in interface.missing_companions
                for port_id in produced_postings.get(
                    witness.term_sha256, ()
                )
            } | {
                port_by_id[port_id].service_id
                for witness in interface.cooutputs
                for port_id in required_postings.get(
                    witness.term_sha256, ()
                )
            }
            demand_summaries.append({
                "demand_id": interface.demand_id,
                "missing_producer_degrees": missing,
                "cooutput_consumer_degrees": cooutputs,
                "one_hop_relevant_service_count": len(relevant_services),
            })
        return {
            **self._payload(), "atlas_id": self.atlas_id,
            "interface_count": len(self.interfaces),
            "selector_lift_count": len(self.selector_lifts),
            "service_count": len(self.services),
            "interfaces": [row.to_data() for row in self.interfaces]
            if include_rows else [],
            "selector_lifts": [row.to_data(include_service_ids=include_rows)
                               for row in self.selector_lifts]
            if include_rows else [],
            "postings": self.postings.to_data(include_ports=include_rows),
            "demand_port_degree_summaries": demand_summaries,
        }


__all__ = [
    "DemandInterface", "DemandInterfaceAtlas", "ExactPortPostings",
    "ExactSideSignature", "Plan27Handoff", "Plan27RecordError",
    "SELECTOR_SCOPES", "SelectorStratumLift", "SupplierPort",
    "canonical_witnesses", "valid_id", "witness_counter",
]
