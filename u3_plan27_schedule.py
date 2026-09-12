#!/usr/bin/env python3
"""Sparse target-rooted schedule for Plan 27.

The scheduler never forms the ``service x service`` square.  It first
reconstructs every exact non-empty seam between a primary target relation
``G`` and one service execution, then asks literal full-witness postings for
the services which touch an exposed port (or provide the fixed ``R2`` port).

The module intentionally accepts duck-typed Plan-27 handoff/interface
objects.  The immutable rows below are the narrow public protocol consumed by
the composition and replay layers; richer record classes may wrap them.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
import os
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness
from u3_branch import stable_digest
from u3_plan27_spool import (
    SQLiteRowView, SQLiteSpool, decode_row, encode_row,
    streamed_stable_digest,
)


EXPECTED_LIVE_RELATIONS = 15
EXPECTED_LIVE_SERVICES = 37_030
EXPECTED_LIVE_SEAM_PAIRS = 1_108
EXPECTED_LIVE_ROOT_VARIANTS = 1_156


class Plan27ScheduleError(ValueError):
    """The exact service shelf, sparse schedule, or cursor is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan27ScheduleError(message)


def _field(value: object, name: str, default: object = None) -> object:
    if isinstance(value, Mapping):
        return value.get(name, default)
    return getattr(value, name, default)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _identifier(value: object, *names: str) -> str:
    for name in names:
        identifier = _field(value, name)
        if _valid_id(identifier):
            return str(identifier)
    raise Plan27ScheduleError(
        f"{type(value).__name__} has no exact stable identity"
    )


def _operation(value: object) -> object:
    return _field(value, "operation", value)


def _terms(value: object, name: str) -> tuple[TermWitness, ...]:
    rows = tuple(_field(_operation(value), name, ()))
    _require(rows and all(type(row) is TermWitness for row in rows),
             f"{name} lost literal TermWitness rows")
    return rows


def _witness_key(value: TermWitness) -> tuple[object, ...]:
    return value.term_key, value.term_sha256


def _canonical_terms(values: Iterable[TermWitness]) -> tuple[TermWitness, ...]:
    return tuple(sorted(values, key=_witness_key))


def _counter_data(values: Iterable[TermWitness]) -> tuple[tuple[str, int], ...]:
    return tuple(sorted(Counter(row.term_sha256 for row in values).items()))


def _witness_data(value: TermWitness) -> dict[str, object]:
    return value.to_data()


def _resource_ids(value: object) -> tuple[str, ...]:
    operation = _operation(value)
    rows = set()
    for candidate in (value, operation):
        for name in (
            "resource_ids", "linear_resource_ids", "consume_resource_ids",
            "remaining_resource_ids", "chart_resource_ids",
        ):
            raw = _field(candidate, name, ())
            if isinstance(raw, (tuple, list, set, frozenset)):
                rows.update(str(row) for row in raw if type(row) is str and row)
    return tuple(sorted(rows))


@dataclass(frozen=True, slots=True)
class SupplierPort:
    slot_id: str
    operation_id: str
    service_id: str | None
    side: str
    ordinal: int
    witness: TermWitness = field(compare=False, repr=False)
    port_id: str

    @classmethod
    def create(
        cls, *, slot_id: str, operation_id: str, service_id: str | None,
        side: str, ordinal: int, witness: TermWitness,
    ) -> "SupplierPort":
        _require(side in {"required", "produced"} and ordinal >= 0,
                 "supplier port side/ordinal is malformed")
        values = {
            "slot_id": slot_id, "operation_id": operation_id,
            "service_id": service_id, "side": side, "ordinal": ordinal,
            "witness": _witness_data(witness),
        }
        return cls(
            slot_id, operation_id, service_id, side, ordinal, witness,
            stable_digest({"schema": "plan27_supplier_port_v1", **values}),
        )

    def to_data(self) -> dict[str, object]:
        return {
            "slot_id": self.slot_id, "operation_id": self.operation_id,
            "service_id": self.service_id, "side": self.side,
            "ordinal": self.ordinal, "witness": self.witness.to_data(),
            "port_id": self.port_id,
        }


@dataclass(frozen=True, slots=True)
class OperationSlot:
    slot_id: str
    role: str
    operation_id: str
    service_id: str | None
    operation: object = field(compare=False, repr=False)
    required_ports: tuple[SupplierPort, ...]
    produced_ports: tuple[SupplierPort, ...]
    resource_ids: tuple[str, ...]

    @classmethod
    def create(
        cls, *, role: str, operation: object, service_id: str | None = None,
        execution_ordinal: int = 0,
    ) -> "OperationSlot":
        _require(role in {"G", "C1", "C2"}, "unknown Plan-27 slot role")
        operation_id = _identifier(
            _operation(operation), "operation_id", "relation_id",
        )
        slot_id = stable_digest({
            "schema": "plan27_operation_slot_v1", "role": role,
            "operation_id": operation_id, "service_id": service_id,
            "execution_ordinal": execution_ordinal,
        })
        required = tuple(SupplierPort.create(
            slot_id=slot_id, operation_id=operation_id, service_id=service_id,
            side="required", ordinal=ordinal, witness=witness,
        ) for ordinal, witness in enumerate(_terms(operation, "required_terms")))
        produced = tuple(SupplierPort.create(
            slot_id=slot_id, operation_id=operation_id, service_id=service_id,
            side="produced", ordinal=ordinal, witness=witness,
        ) for ordinal, witness in enumerate(_terms(operation, "produced_terms")))
        return cls(
            slot_id, role, operation_id, service_id, operation,
            required, produced, _resource_ids(operation),
        )

    @property
    def required_terms(self) -> tuple[TermWitness, ...]:
        return tuple(row.witness for row in self.required_ports)

    @property
    def produced_terms(self) -> tuple[TermWitness, ...]:
        return tuple(row.witness for row in self.produced_ports)

    def to_data(self) -> dict[str, object]:
        return {
            "slot_id": self.slot_id, "role": self.role,
            "operation_id": self.operation_id, "service_id": self.service_id,
            "required_ports": [row.to_data() for row in self.required_ports],
            "produced_ports": [row.to_data() for row in self.produced_ports],
            "resource_ids": list(self.resource_ids),
        }


@dataclass(frozen=True, slots=True)
class CancellationEdge:
    producer: SupplierPort
    consumer: SupplierPort
    edge_id: str

    @classmethod
    def create(
        cls, producer: SupplierPort, consumer: SupplierPort,
    ) -> "CancellationEdge":
        _require(
            producer.side == "produced" and consumer.side == "required"
            and producer.witness == consumer.witness
            and producer.slot_id != consumer.slot_id,
            "cancellation edge is not one exact output/input seam",
        )
        values = {
            "producer_port_id": producer.port_id,
            "consumer_port_id": consumer.port_id,
            "witness_id": producer.witness.term_sha256,
        }
        return cls(producer, consumer, stable_digest({
            "schema": "plan27_cancellation_edge_v1", **values,
        }))

    def to_data(self) -> dict[str, object]:
        return {
            "producer_port_id": self.producer.port_id,
            "consumer_port_id": self.consumer.port_id,
            "producer_slot_id": self.producer.slot_id,
            "consumer_slot_id": self.consumer.slot_id,
            "producer_ordinal": self.producer.ordinal,
            "consumer_ordinal": self.consumer.ordinal,
            "witness_id": self.producer.witness.term_sha256,
            "edge_id": self.edge_id,
        }


def _external_ports(
    slots: Sequence[OperationSlot], edges: Sequence[CancellationEdge],
) -> tuple[tuple[SupplierPort, ...], tuple[SupplierPort, ...]]:
    consumed_outputs = {row.producer.port_id for row in edges}
    supplied_inputs = {row.consumer.port_id for row in edges}
    required = tuple(sorted((
        port for slot in slots for port in slot.required_ports
        if port.port_id not in supplied_inputs
    ), key=lambda row: (row.witness.term_sha256, row.slot_id, row.ordinal)))
    produced = tuple(sorted((
        port for slot in slots for port in slot.produced_ports
        if port.port_id not in consumed_outputs
    ), key=lambda row: (row.witness.term_sha256, row.slot_id, row.ordinal)))
    return required, produced


def _seam_axes(
    left_slots: Sequence[OperationSlot], right_slots: Sequence[OperationSlot],
    *, exposed_required: Sequence[SupplierPort] | None = None,
    exposed_produced: Sequence[SupplierPort] | None = None,
) -> tuple[tuple[OperationSlot, OperationSlot, str, int], ...]:
    """Return count-vector axes, with shared-port capacity checked later."""

    required_filter = None if exposed_required is None else {
        row.port_id for row in exposed_required
    }
    produced_filter = None if exposed_produced is None else {
        row.port_id for row in exposed_produced
    }
    axes = []
    for producer in left_slots:
        for consumer in right_slots:
            outputs = tuple(row for row in producer.produced_ports
                            if produced_filter is None
                            or row.port_id in produced_filter)
            inputs = tuple(row for row in consumer.required_ports
                           if required_filter is None
                           or row.port_id in required_filter)
            for witness in sorted(set(row.witness for row in outputs)
                                  & set(row.witness for row in inputs),
                                  key=_witness_key):
                maximum = min(sum(row.witness == witness for row in outputs),
                              sum(row.witness == witness for row in inputs))
                axes.append((producer, consumer, witness.term_sha256, maximum))
    return tuple(sorted(axes, key=lambda row: (
        row[0].slot_id, row[1].slot_id, row[2], row[3],
    )))


def _edges_from_counts(
    axes: Sequence[tuple[OperationSlot, OperationSlot, str, int]],
    counts: Sequence[int], *, exposed_port_ids: frozenset[str] | None = None,
) -> tuple[CancellationEdge, ...] | None:
    used_outputs: set[str] = set()
    used_inputs: set[str] = set()
    edges = []
    for (producer, consumer, witness_id, maximum), count in zip(
        axes, counts, strict=True,
    ):
        if count < 0 or count > maximum:
            return None
        outputs = tuple(row for row in producer.produced_ports
                        if row.witness.term_sha256 == witness_id
                        and row.port_id not in used_outputs
                        and (exposed_port_ids is None
                             or row.port_id in exposed_port_ids))
        inputs = tuple(row for row in consumer.required_ports
                       if row.witness.term_sha256 == witness_id
                       and row.port_id not in used_inputs
                       and (exposed_port_ids is None
                            or row.port_id in exposed_port_ids))
        if len(outputs) < count or len(inputs) < count:
            return None
        for producer_port, consumer_port in zip(
            outputs[:count], inputs[:count], strict=True,
        ):
            used_outputs.add(producer_port.port_id)
            used_inputs.add(consumer_port.port_id)
            edges.append(CancellationEdge.create(producer_port, consumer_port))
    return tuple(sorted(edges, key=lambda row: row.edge_id))


def _all_count_edges(
    axes: Sequence[tuple[OperationSlot, OperationSlot, str, int]], *,
    allow_empty: bool, exposed_port_ids: frozenset[str] | None = None,
) -> tuple[tuple[CancellationEdge, ...], ...]:
    if not axes:
        return ((),) if allow_empty else ()
    # Enumerate injective *physical-port* matchings.  A count-vector-only
    # greedy allocation is incomplete when equal-witness ports are shared by
    # two axes (for example C2 can feed equal G and C1 inputs).  Port ordinals
    # are provenance and cannot be quotiented without an owner/resource proof.
    possible: dict[str, CancellationEdge] = {}
    for producer, consumer, witness_id, _maximum in axes:
        outputs = tuple(row for row in producer.produced_ports
                        if row.witness.term_sha256 == witness_id
                        and (exposed_port_ids is None
                             or row.port_id in exposed_port_ids))
        inputs = tuple(row for row in consumer.required_ports
                       if row.witness.term_sha256 == witness_id
                       and (exposed_port_ids is None
                            or row.port_id in exposed_port_ids))
        for output in outputs:
            for input_port in inputs:
                edge = CancellationEdge.create(output, input_port)
                possible[edge.edge_id] = edge
    ordered = tuple(possible[key] for key in sorted(possible))
    result: dict[tuple[str, ...], tuple[CancellationEdge, ...]] = {}

    def visit(
        ordinal: int, chosen: tuple[CancellationEdge, ...],
        used_outputs: frozenset[str], used_inputs: frozenset[str],
    ) -> None:
        if ordinal == len(ordered):
            if allow_empty or chosen:
                result[tuple(row.edge_id for row in chosen)] = chosen
            return
        visit(ordinal + 1, chosen, used_outputs, used_inputs)
        edge = ordered[ordinal]
        if (edge.producer.port_id not in used_outputs
                and edge.consumer.port_id not in used_inputs):
            visit(
                ordinal + 1, (*chosen, edge),
                used_outputs | {edge.producer.port_id},
                used_inputs | {edge.consumer.port_id},
            )

    visit(0, (), frozenset(), frozenset())
    return tuple(result[key] for key in sorted(result))


@dataclass(frozen=True, slots=True)
class RootSeamPresentation:
    demand_id: str
    relation_id: str
    relation: object = field(compare=False, repr=False)
    first_service_id: str
    first_service: object = field(compare=False, repr=False)
    slots: tuple[OperationSlot, OperationSlot]
    cancellation_edges: tuple[CancellationEdge, ...]
    external_required_ports: tuple[SupplierPort, ...]
    external_produced_ports: tuple[SupplierPort, ...]
    target_external_multiplicity: int
    target_from_g: bool
    root_id: str

    @property
    def external_required_terms(self) -> tuple[TermWitness, ...]:
        return tuple(row.witness for row in self.external_required_ports)

    @property
    def external_produced_terms(self) -> tuple[TermWitness, ...]:
        return tuple(row.witness for row in self.external_produced_ports)

    def to_data(self) -> dict[str, object]:
        return {
            "demand_id": self.demand_id, "relation_id": self.relation_id,
            "first_service_id": self.first_service_id,
            "slot_ids": [row.slot_id for row in self.slots],
            "cancellation_edges": [row.to_data()
                                    for row in self.cancellation_edges],
            "external_required_counter": [list(row) for row in
                                            _counter_data(self.external_required_terms)],
            "external_produced_counter": [list(row) for row in
                                            _counter_data(self.external_produced_terms)],
            "target_external_multiplicity": self.target_external_multiplicity,
            "target_from_g": self.target_from_g, "root_id": self.root_id,
        }


@dataclass(frozen=True, slots=True)
class SecondSupplierCandidate:
    demand_id: str
    relation_id: str
    root_id: str
    first_service_id: str
    second_service_id: str
    root: RootSeamPresentation = field(compare=False, repr=False)
    second_service: object = field(compare=False, repr=False)
    relevance_reasons: tuple[str, ...]
    candidate_id: str

    def to_data(self) -> dict[str, object]:
        return {
            "demand_id": self.demand_id, "relation_id": self.relation_id,
            "root_id": self.root_id,
            "first_service_id": self.first_service_id,
            "second_service_id": self.second_service_id,
            "relevance_reasons": list(self.relevance_reasons),
            "candidate_id": self.candidate_id,
        }


@dataclass(frozen=True, slots=True)
class ScheduleComplement:
    root_id: str
    service_universe_count: int
    scheduled_service_count: int
    unscheduled_service_count: int
    scheduled_service_ids_sha256: str
    unscheduled_service_ids_sha256: str
    reason: str
    deletion_safe: bool
    complement_id: str

    def to_data(self) -> dict[str, object]:
        return {
            "root_id": self.root_id,
            "service_universe_count": self.service_universe_count,
            "scheduled_service_count": self.scheduled_service_count,
            "unscheduled_service_count": self.unscheduled_service_count,
            "scheduled_service_ids_sha256": self.scheduled_service_ids_sha256,
            "unscheduled_service_ids_sha256": self.unscheduled_service_ids_sha256,
            "reason": self.reason, "deletion_safe": self.deletion_safe,
            "complement_id": self.complement_id,
        }


@dataclass(frozen=True, slots=True)
class SupplierCursor:
    offset: int
    total: int
    next_candidate_id: str | None
    universe_id: str
    cursor_id: str

    @classmethod
    def create(
        cls, *, offset: int, total: int, next_candidate_id: str | None,
        universe_id: str,
    ) -> "SupplierCursor":
        values = {
            "offset": offset, "total": total,
            "next_candidate_id": next_candidate_id,
            "universe_id": universe_id,
        }
        return cls(offset, total, next_candidate_id, universe_id,
                   stable_digest({"schema": "plan27_supplier_cursor_v1", **values}))

    def to_data(self) -> dict[str, object]:
        return {
            "offset": self.offset, "total": self.total,
            "next_candidate_id": self.next_candidate_id,
            "universe_id": self.universe_id, "cursor_id": self.cursor_id,
        }


@dataclass(frozen=True, slots=True)
class TwoHopSchedule:
    root_presentations: tuple[RootSeamPresentation, ...]
    candidates: Sequence[SecondSupplierCandidate]
    complements: tuple[ScheduleComplement, ...]
    services: tuple[object, ...] = field(compare=False, repr=False)
    service_ids: tuple[str, ...]
    seam_pair_count: int
    candidate_universe_count: int
    raw_square_count: int
    complete: bool
    cursor: SupplierCursor | None
    universe_id: str
    schedule_id: str

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        spooled = bool(getattr(self.candidates, "is_spooled", False))
        demand_by_root = {
            row.root_id: row.demand_id for row in self.root_presentations
        }
        closure: dict[str, dict[str, object]] = {}
        for root in self.root_presentations:
            values = closure.setdefault(root.demand_id, {
                "demand_id": root.demand_id,
                "one_hop_root_presentation_count": 0,
                "two_hop_candidate_count": 0,
                "scheduled_services_per_root": [],
            })
            values["one_hop_root_presentation_count"] = int(
                values["one_hop_root_presentation_count"]
            ) + 1
        for complement in self.complements:
            demand_id = demand_by_root[complement.root_id]
            values = closure[demand_id]
            values["two_hop_candidate_count"] = int(
                values["two_hop_candidate_count"]
            ) + complement.scheduled_service_count
            services_per_root = values["scheduled_services_per_root"]
            assert isinstance(services_per_root, list)
            services_per_root.append(complement.scheduled_service_count)
        closure_summary = []
        for demand_id, values in sorted(closure.items()):
            per_root = tuple(values.pop("scheduled_services_per_root"))
            closure_summary.append({
                **values,
                "scheduled_services_per_root_min": min(per_root),
                "scheduled_services_per_root_max": max(per_root),
            })
        _require(
            sum(int(row["two_hop_candidate_count"])
                for row in closure_summary)
            == self.candidate_universe_count,
            "per-demand closure summary lost a scheduled candidate",
        )
        return {
            "schema": "plan27_two_hop_schedule_v1",
            "identity_protocol": "plan27_two_hop_schedule_identity_v1",
            "root_presentation_count": len(self.root_presentations),
            "seam_pair_count": self.seam_pair_count,
            "candidate_count": len(self.candidates),
            "candidate_universe_count": self.candidate_universe_count,
            "raw_square_count": self.raw_square_count,
            "complete": self.complete,
            "cursor": None if self.cursor is None else self.cursor.to_data(),
            "universe_id": self.universe_id,
            "root_ids": [row.root_id for row in self.root_presentations],
            "candidate_ids": (
                [] if spooled and not include_rows
                else [row.candidate_id for row in self.candidates]
            ),
            "candidate_ids_elided": spooled and not include_rows,
            "complement_ids": [row.complement_id for row in self.complements],
            "roots": ([row.to_data() for row in self.root_presentations]
                      if include_rows else []),
            "candidate_rows": ([row.to_data() for row in self.candidates]
                               if include_rows else []),
            "complements": ([row.to_data() for row in self.complements]
                            if include_rows else []),
            "per_demand_closure_summary": closure_summary,
            "schedule_id": self.schedule_id,
        }


@dataclass(frozen=True, slots=True)
class _PostingIndex:
    required: Mapping[str, tuple[str, ...]]
    produced: Mapping[str, tuple[str, ...]]
    service_by_id: Mapping[str, object]


def _services(handoff: object, interfaces: object) -> tuple[object, ...]:
    for candidate in (interfaces, handoff, _field(handoff, "plan26_handoff")):
        rows = _field(candidate, "services", ()) if candidate is not None else ()
        if rows:
            result = tuple(sorted(tuple(rows), key=lambda row: _identifier(
                row, "service_id",
            )))
            _require(len({_identifier(row, "service_id") for row in result})
                     == len(result), "service shelf repeats an identity")
            return result
    raise Plan27ScheduleError("Plan-27 handoff has no inherited services")


def _interface_rows(interfaces: object) -> tuple[object, ...]:
    rows = tuple(_field(interfaces, "interfaces", interfaces))
    _require(rows, "Plan-27 demand interface atlas is empty")
    return tuple(sorted(rows, key=lambda row: str(_field(
        row, "demand_id", _field(row, "relation_id", ""),
    ))))


def _relation(interface: object) -> object:
    value = _field(interface, "relation", _field(
        interface, "primary_relation",
    ))
    _require(value is not None, "demand interface lost its primary relation")
    return value


def _target(interface: object, handoff: object) -> TermWitness:
    for candidate in (
        _field(interface, "target_witness"), _field(handoff, "target_witness"),
        _field(_field(handoff, "plan26_handoff"), "target_witness"),
    ):
        if type(candidate) is TermWitness:
            return candidate
    raise Plan27ScheduleError("Plan-27 domain lost literal target witness")


def _r2(interface: object, handoff: object) -> TermWitness:
    for candidate in (
        _field(interface, "r2_witness"), _field(handoff, "r2_witness"),
        _field(_field(handoff, "plan26_handoff"), "r2_witness"),
    ):
        if type(candidate) is TermWitness:
            return candidate
    raw = _field(handoff, "plan26_handoff", handoff)
    collapsed = _field(raw, "collapsed_operation")
    target = _target(interface, handoff)
    if collapsed is not None:
        rows = tuple(row for row in _terms(collapsed, "required_terms")
                     if row != target)
        if len(rows) == 1:
            return rows[0]
    raise Plan27ScheduleError("Plan-27 domain lost exact R2 witness")


def _postings(services: Sequence[object]) -> _PostingIndex:
    required: dict[str, set[str]] = defaultdict(set)
    produced: dict[str, set[str]] = defaultdict(set)
    service_by_id = {}
    for service in services:
        service_id = _identifier(service, "service_id")
        service_by_id[service_id] = service
        for row in _terms(service, "required_terms"):
            required[row.term_sha256].add(service_id)
        for row in _terms(service, "produced_terms"):
            produced[row.term_sha256].add(service_id)
    return _PostingIndex(
        {key: tuple(sorted(value)) for key, value in required.items()},
        {key: tuple(sorted(value)) for key, value in produced.items()},
        service_by_id,
    )


def _root_presentations(
    handoff: object, interfaces: object, services: Sequence[object],
    index: _PostingIndex,
) -> tuple[tuple[RootSeamPresentation, ...], int]:
    roots = []
    seam_pairs = set()
    for interface in _interface_rows(interfaces):
        relation = _relation(interface)
        relation_id = _identifier(
            relation, "relation_id", "candidate_id", "signed_relation_id",
        )
        demand_id = str(_field(interface, "demand_id", stable_digest({
            "schema": "plan27_synthetic_demand_id_v1",
            "relation_id": relation_id,
        })))
        target = _target(interface, handoff)
        g = OperationSlot.create(role="G", operation=relation)
        candidate_ids = set()
        for port in g.produced_ports:
            candidate_ids.update(index.required.get(
                port.witness.term_sha256, (),
            ))
        for port in g.required_ports:
            candidate_ids.update(index.produced.get(
                port.witness.term_sha256, (),
            ))
        for service_id in sorted(candidate_ids):
            service = index.service_by_id[service_id]
            c1 = OperationSlot.create(
                role="C1", operation=service, service_id=service_id,
                execution_ordinal=1,
            )
            axes = (
                *_seam_axes((g,), (c1,)),
                *_seam_axes((c1,), (g,)),
            )
            variants = _all_count_edges(axes, allow_empty=False)
            if not variants:
                continue
            seam_pairs.add((relation_id, service_id))
            for edges in variants:
                required, produced = _external_ports((g, c1), edges)
                target_ports = tuple(row for row in produced
                                     if row.witness == target)
                target_from_g = bool(
                    len(target_ports) == 1
                    and target_ports[0].slot_id == g.slot_id
                )
                values = {
                    "demand_id": demand_id, "relation_id": relation_id,
                    "first_service_id": service_id,
                    "slot_ids": [g.slot_id, c1.slot_id],
                    "edge_ids": [row.edge_id for row in edges],
                    "external_required": [row.port_id for row in required],
                    "external_produced": [row.port_id for row in produced],
                    "target_external_multiplicity": len(target_ports),
                    "target_from_g": target_from_g,
                }
                roots.append(RootSeamPresentation(
                    demand_id, relation_id, relation, service_id, service,
                    (g, c1), edges, required, produced, len(target_ports),
                    target_from_g, stable_digest({
                        "schema": "plan27_root_seam_presentation_v1", **values,
                    }),
                ))
    return tuple(sorted(roots, key=lambda row: row.root_id)), len(seam_pairs)


def _candidate_reasons(
    root: RootSeamPresentation, service: object, *, r2: TermWitness,
    r2_needed: bool,
) -> tuple[str, ...]:
    required = Counter(_terms(service, "required_terms"))
    produced = Counter(_terms(service, "produced_terms"))
    reasons = set()
    for port in root.external_required_ports:
        if produced[port.witness]:
            reasons.add("produces_exposed_requirement")
    for port in root.external_produced_ports:
        if required[port.witness]:
            reasons.add("consumes_exposed_output")
    if r2_needed and produced[r2]:
        reasons.add("provides_exact_r2_boundary")
    return tuple(sorted(reasons))


def _enumerate_candidate_rows(
    handoff: object, interfaces: object, roots: Sequence[RootSeamPresentation],
    services: Sequence[object], index: _PostingIndex,
    emit: Callable[[SecondSupplierCandidate], None],
) -> tuple[ScheduleComplement, ...]:
    interface_by_demand = {
        str(_field(row, "demand_id", stable_digest({
            "schema": "plan27_synthetic_demand_id_v1",
            "relation_id": _identifier(_relation(row), "relation_id"),
        }))): row for row in _interface_rows(interfaces)
    }
    service_ids = tuple(sorted(index.service_by_id))
    source = ()
    for candidate in (
        interfaces, handoff, _field(handoff, "plan26_handoff"),
    ):
        rows = tuple(_field(candidate, "source_terms", ())) \
            if candidate is not None else ()
        if rows and all(type(row) is TermWitness for row in rows):
            source = rows
            break
        bindings = tuple(_field(candidate, "source_owner_bindings", ())) \
            if candidate is not None else ()
        if bindings:
            source = tuple(_field(row, "witness") for row in bindings)
            break
    _require(source and all(type(row) is TermWitness for row in source),
             "sparse schedule has no literal source multiset")
    source_counter = Counter(source)
    complements = []
    for root in roots:
        candidate_ids = set()
        for port in root.external_required_ports:
            candidate_ids.update(index.produced.get(
                port.witness.term_sha256, (),
            ))
        for port in root.external_produced_ports:
            candidate_ids.update(index.required.get(
                port.witness.term_sha256, (),
            ))
        r2 = _r2(interface_by_demand[root.demand_id], handoff)
        root_required = Counter(row.witness for row
                                in root.external_required_ports)
        root_produced = Counter(row.witness for row
                                in root.external_produced_ports)
        r2_needed = (
            source_counter[r2] - root_required[r2] + root_produced[r2] <= 0
        )
        if r2_needed:
            candidate_ids.update(index.produced.get(r2.term_sha256, ()))
        scheduled = []
        for service_id in sorted(candidate_ids):
            service = index.service_by_id[service_id]
            reasons = _candidate_reasons(
                root, service, r2=r2, r2_needed=r2_needed,
            )
            if not reasons:
                continue
            values = {
                "demand_id": root.demand_id,
                "relation_id": root.relation_id,
                "root_id": root.root_id,
                "first_service_id": root.first_service_id,
                "second_service_id": service_id,
                "relevance_reasons": list(reasons),
            }
            emit(SecondSupplierCandidate(
                root.demand_id, root.relation_id, root.root_id,
                root.first_service_id, service_id, root, service, reasons,
                stable_digest({
                    "schema": "plan27_second_supplier_candidate_v1", **values,
                }),
            ))
            scheduled.append(service_id)
        scheduled_set = set(scheduled)
        unscheduled = tuple(row for row in service_ids
                            if row not in scheduled_set)
        values = {
            "root_id": root.root_id,
            "service_universe_count": len(service_ids),
            "scheduled_service_count": len(scheduled_set),
            "unscheduled_service_count": len(unscheduled),
            "scheduled_service_ids_sha256": stable_digest(sorted(scheduled_set)),
            "unscheduled_service_ids_sha256": stable_digest(unscheduled),
            "reason": "no_exact_exposed_port_or_r2_incidence",
            "deletion_safe": True,
        }
        complements.append(ScheduleComplement(
            **values, complement_id=stable_digest({
                "schema": "plan27_schedule_complement_v1", **values,
            }),
        ))
    return tuple(sorted(complements, key=lambda row: row.root_id))


def _candidate_rows(
    handoff: object, interfaces: object, roots: Sequence[RootSeamPresentation],
    services: Sequence[object], index: _PostingIndex,
) -> tuple[tuple[SecondSupplierCandidate, ...], tuple[ScheduleComplement, ...]]:
    candidates: list[SecondSupplierCandidate] = []
    complements = _enumerate_candidate_rows(
        handoff, interfaces, roots, services, index, candidates.append,
    )
    return tuple(sorted(candidates, key=lambda row: row.candidate_id)), complements


def _candidate_recipe(row: SecondSupplierCandidate) -> tuple[object, ...]:
    return (
        row.demand_id, row.relation_id, row.root_id, row.first_service_id,
        row.second_service_id, row.relevance_reasons, row.candidate_id,
    )


def _candidate_decoder(
    roots: Mapping[str, RootSeamPresentation], services: Mapping[str, object],
) -> Callable[[bytes], SecondSupplierCandidate]:
    def decode(payload: bytes) -> SecondSupplierCandidate:
        values = decode_row(payload)
        _require(
            type(values) is tuple and len(values) == 7,
            "spooled supplier candidate recipe is malformed",
        )
        demand_id, relation_id, root_id, first_id, second_id, reasons, row_id = values
        root = roots[str(root_id)]
        service = services[str(second_id)]
        row = SecondSupplierCandidate(
            str(demand_id), str(relation_id), str(root_id), str(first_id),
            str(second_id), root, service, tuple(reasons), str(row_id),
        )
        _require(row.candidate_id == str(row_id),
                 "spooled supplier candidate identity changed")
        return row
    return decode


def _cursor_start(cursor: object | None, universe_id: str, total: int) -> int:
    if cursor is None:
        return 0
    _require(
        int(_field(cursor, "offset", -1)) >= 0
        and int(_field(cursor, "offset")) <= total
        and int(_field(cursor, "total", -1)) == total
        and str(_field(cursor, "universe_id", "")) == universe_id,
        "supplier cursor does not bind this exact candidate universe",
    )
    return int(_field(cursor, "offset"))


def compile_two_hop_schedule(
    handoff: object, interface_atlas: object, *, cursor: object | None = None,
    max_rows: int | None = None,
    spool_path: str | os.PathLike[str] | None = None,
) -> TwoHopSchedule:
    """Compile the complete sparse two-hop candidate schedule.

    Resumed calls return the cumulative prefix through the new cursor.  A
    final resumed result is therefore byte-identical to a one-shot result.
    """

    _require(max_rows is None or type(max_rows) is int and max_rows > 0,
             "max_rows must be a positive integer")
    services = _services(handoff, interface_atlas)
    interfaces = _interface_rows(interface_atlas)
    index = _postings(services)
    roots, seam_pair_count = _root_presentations(
        handoff, interface_atlas, services, index,
    )
    root_values = [row.root_id for row in roots]
    service_values = sorted(index.service_by_id)
    if spool_path is None:
        all_candidates, complements = _candidate_rows(
            handoff, interface_atlas, roots, services, index,
        )
        total = len(all_candidates)
        universe_id = stable_digest({
            "schema": "plan27_two_hop_candidate_universe_v1",
            "root_ids": root_values,
            "candidate_ids": [row.candidate_id for row in all_candidates],
            "service_ids": service_values,
        })
        start = _cursor_start(cursor, universe_id, total)
        stop = total if max_rows is None else min(total, start + max_rows)
        emitted: Sequence[SecondSupplierCandidate] = all_candidates[:stop]
        next_id = (
            None if stop == total else all_candidates[stop].candidate_id
        )
    else:
        root_by_id = {row.root_id: row for row in roots}
        service_by_id = dict(index.service_by_id)
        with SQLiteSpool(spool_path) as spool:
            spool.reset("schedule_candidates")
            spool.set_meta(
                "schedule", complete=False,
                schema="plan27_spooled_schedule_v1",
            )
            emitted_count = 0

            def write_candidate(row: SecondSupplierCandidate) -> None:
                nonlocal emitted_count
                spool.insert(
                    "schedule_candidates", row_id=row.candidate_id,
                    parent_id=row.root_id, payload=encode_row(
                        _candidate_recipe(row),
                    ),
                )
                emitted_count += 1
                if emitted_count % 4096 == 0:
                    spool.commit()

            complements = _enumerate_candidate_rows(
                handoff, interface_atlas, roots, services, index,
                write_candidate,
            )
            spool.commit()
            spool.finalize("schedule_candidates")
        all_view = SQLiteRowView(
            spool_path, "schedule_candidates",
            _candidate_decoder(root_by_id, service_by_id),
        )
        total = len(all_view)
        universe_id = streamed_stable_digest(
            {
                "schema": "plan27_two_hop_candidate_universe_v1",
                "root_ids": root_values, "service_ids": service_values,
            },
            sequences={"candidate_ids": lambda: all_view.ids()},
        )
        start = _cursor_start(cursor, universe_id, total)
        stop = total if max_rows is None else min(total, start + max_rows)
        emitted = SQLiteRowView(
            spool_path, "schedule_candidates",
            _candidate_decoder(root_by_id, service_by_id),
            limit=None if stop == total else stop,
        )
        next_id = None if stop == total else all_view.id_at(stop)
    next_cursor = None if stop == total else SupplierCursor.create(
        offset=stop, total=total, next_candidate_id=next_id,
        universe_id=universe_id,
    )
    complete = next_cursor is None
    live = len(interfaces) == EXPECTED_LIVE_RELATIONS \
        and len(services) == EXPECTED_LIVE_SERVICES
    if live:
        _require(
            seam_pair_count == EXPECTED_LIVE_SEAM_PAIRS
            and len(roots) == EXPECTED_LIVE_ROOT_VARIANTS,
            "live G/service seam calibration changed from Plan 26",
        )
    raw_square = len(interfaces) * len(services) * len(services)
    payload = {
        "schema": "plan27_two_hop_schedule_identity_v1",
        "root_ids": root_values,
        "complement_ids": [row.complement_id for row in complements],
        "service_ids": service_values,
        "seam_pair_count": seam_pair_count,
        "candidate_universe_count": total,
        "raw_square_count": raw_square, "complete": complete,
        "cursor": None if next_cursor is None else next_cursor.to_data(),
        "universe_id": universe_id,
    }
    schedule_id = (
        stable_digest({
            **payload,
            "candidate_ids": [row.candidate_id for row in emitted],
        }) if spool_path is None else streamed_stable_digest(
            payload,
            sequences={"candidate_ids": emitted.ids},  # type: ignore[attr-defined]
        )
    )
    if spool_path is not None:
        with SQLiteSpool(spool_path) as spool:
            spool.set_meta(
                "schedule", complete=complete, enumeration_complete=True,
                scientific_complete=complete, row_count=total,
                emitted_count=stop, universe_id=universe_id,
                schedule_id=schedule_id,
            )
    return TwoHopSchedule(
        roots, emitted, complements, services,
        tuple(sorted(index.service_by_id)), seam_pair_count,
        total, raw_square, complete, next_cursor, universe_id, schedule_id,
    )


compile_supplier_schedule = compile_two_hop_schedule


def compile_two_hop_schedule_spooled(
    handoff: object, interface_atlas: object, *,
    spool_path: str | os.PathLike[str], cursor: object | None = None,
    max_rows: int | None = None,
) -> TwoHopSchedule:
    return compile_two_hop_schedule(
        handoff, interface_atlas, cursor=cursor, max_rows=max_rows,
        spool_path=spool_path,
    )


__all__ = [
    "CancellationEdge", "OperationSlot", "Plan27ScheduleError",
    "RootSeamPresentation", "ScheduleComplement", "SecondSupplierCandidate",
    "SupplierCursor", "SupplierPort", "TwoHopSchedule",
    "compile_supplier_schedule", "compile_two_hop_schedule",
    "compile_two_hop_schedule_spooled",
]
