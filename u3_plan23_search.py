#!/usr/bin/env python3
"""Literal supplier-to-repair continuation for Plan 23.

The scheduler is the finite Cartesian product named by the hole contracts.
It is not a graph search.  A supplier is first applied to the real
owner-coloured source, its checked poststate is wrapped at a fresh Plan-22
context boundary, and the unchanged `A -> X/R1 -> chart -> repair` suffix is
then replayed step by step.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from plan14_records import negate_sparse
from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from u3_anchor import fixed_anchor
from u3_branch import stable_digest
from u3_plan21_grammar import witness_class
from u3_plan20_ports import LiteralOperation
from u3_plan22_context import (
    ContextFoundation, ContextTransition, ExactContextState,
    apply_context_operation, apply_named_repair,
)
from u3_plan22_search import closed_target_state


MAX_SUPPLIER_ROUTE_ATTEMPTS = 160_000
MAX_SOURCE_READY_SUPPLIER_ARM_PAIRS = 10_000
MAX_PEAK_WEIGHT = 32


class Plan23SearchError(ValueError):
    """A supplier task, literal continuation, or cursor is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan23SearchError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _operation_id(value: object) -> str:
    for name in ("operation_id", "directed_id", "normal_form_id"):
        value_id = getattr(value, name, None)
        if _valid_id(value_id):
            return value_id
    raise Plan23SearchError("literal route object has no stable identity")


def _item_id(value: object) -> str:
    for name in ("item_id", "chart_item_id", "abstract_item_id"):
        value_id = getattr(value, name, None)
        if _valid_id(value_id):
            return value_id
    raise Plan23SearchError("one-hole chart has no stable identity")


def _chart_resource_ids(value: object) -> tuple[str, ...]:
    resources = []
    for leaf in tuple(getattr(value, "leaf_resources", ())):
        resources.extend(tuple(getattr(leaf, "resource_ids", ())))
    rows = tuple(sorted(set(resources)))
    _require(len(rows) == len(resources),
             "chart continuation repeats a resource")
    return rows


def _target_operation(candidate: object) -> LiteralOperation:
    candidate_id = str(getattr(candidate, "candidate_id"))
    shell_id = str(getattr(candidate, "shell_id"))
    required = tuple(getattr(candidate, "required_terms"))
    produced = tuple(getattr(candidate, "produced_terms"))
    return LiteralOperation(
        candidate_id, "tier1_producer_transport_composite", shell_id,
        required, produced, "plan23_target_incident_weight3_relation",
        None, candidate,
    )


def _endpoint_disposition(
    demanded: TermWitness, supplied: TermWitness,
) -> str | None:
    """Keep literal and harmless factor-gauge endpoint matches distinct."""

    if supplied == demanded:
        return "exact_full_witness"
    if (supplied.term_key == demanded.term_key
            and witness_class(supplied) == witness_class(demanded)):
        return "gauge_equivalent"
    return None


@dataclass(frozen=True, slots=True)
class GaugeNormalization:
    """One explicit state-local harmless factor-gauge adapter."""

    stage: str
    operation_id: str
    required_witness_id: str
    live_witness_id: str
    adapter_id: str

    def __post_init__(self) -> None:
        _require(
            self.stage in {"connector", "target"}
            and all(_valid_id(row) for row in (
                self.operation_id, self.required_witness_id,
                self.live_witness_id, self.adapter_id,
            ))
            and self.required_witness_id != self.live_witness_id
            and self.adapter_id == stable_digest(self._payload()),
            "connector gauge adapter is malformed or unbound",
        )

    @classmethod
    def create(
        cls, *, stage: str, operation_id: str,
        required: TermWitness, live: TermWitness,
    ) -> "GaugeNormalization":
        _require(
            type(required) is TermWitness and type(live) is TermWitness
            and required != live
            and _endpoint_disposition(required, live) == "gauge_equivalent",
            "gauge adapter endpoints are not harmlessly equivalent",
        )
        row = object.__new__(cls)
        object.__setattr__(row, "stage", stage)
        object.__setattr__(row, "operation_id", operation_id)
        object.__setattr__(row, "required_witness_id", required.term_sha256)
        object.__setattr__(row, "live_witness_id", live.term_sha256)
        object.__setattr__(row, "adapter_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_connector_gauge_normalization_v1",
            "stage": self.stage,
            "operation_id": self.operation_id,
            "required_witness_id": self.required_witness_id,
            "live_witness_id": self.live_witness_id,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "adapter_id": self.adapter_id}


@dataclass(frozen=True, slots=True)
class _PrefixTrace:
    live_terms: tuple[TermWitness, ...]
    peak_weight: int
    gauge_normalizations: tuple[GaugeNormalization, ...]


def _canonical_live_terms(
    values: Iterable[TermWitness],
) -> tuple[TermWitness, ...] | None:
    rows = tuple(sorted(values, key=lambda row: (
        row.term_key, full_witness_class_id(row), row.term_sha256,
    )))
    if (not rows or len({row.term_key for row in rows}) != len(rows)
            or len({row.column for row in rows}) != len(rows)):
        return None
    return rows


def _normalize_live_terms(
    values: Sequence[TermWitness], *, anchor_columns: set[int],
) -> tuple[TermWitness, ...] | None:
    pending: dict[tuple[int, tuple[tuple[int, int], ...]], list[TermWitness]] \
        = defaultdict(list)
    for witness in values:
        inverse = witness.column, negate_sparse(witness.entries)
        if pending.get(inverse):
            if witness.column in anchor_columns:
                return None
            pending[inverse].pop()
            if not pending[inverse]:
                del pending[inverse]
        else:
            pending[witness.term_key].append(witness)
    return _canonical_live_terms(
        witness for bucket in pending.values() for witness in bucket
    )


def _apply_prefix_operation(
    trace: _PrefixTrace, operation: LiteralOperation, *, stage: str,
) -> tuple[_PrefixTrace | None, str]:
    """Apply one exact equality to the named witness population only."""

    _require(stage in {"connector", "target"},
             "prefix stage is outside the bounded connector grammar")
    if term_sum(operation.required_terms) != term_sum(operation.produced_terms):
        return None, "open_tensor_relation"
    live = {row.term_key: row for row in trace.live_terms}
    selected = []
    adapters = []
    for required in operation.required_terms:
        present = live.get(required.term_key)
        if present is None:
            return None, "required_exact_source_absent"
        disposition = _endpoint_disposition(required, present)
        if disposition is None:
            return None, "required_exact_source_signing_mismatch"
        selected.append(present)
        if disposition == "gauge_equivalent":
            adapters.append(GaugeNormalization.create(
                stage=stage, operation_id=operation.operation_id,
                required=required, live=present,
            ))
    anchor_columns = set(fixed_anchor().indices)
    if any(row.column in anchor_columns for row in selected):
        return None, "sealed_anchor_consumption"
    selected_keys = {row.term_key for row in selected}
    remaining = tuple(row for row in trace.live_terms
                      if row.term_key not in selected_keys)
    peak = max(trace.peak_weight,
               len(remaining) + len(operation.produced_terms))
    if peak > MAX_PEAK_WEIGHT:
        return None, "positive_expansion_frontier"
    normalized = _normalize_live_terms(
        remaining + operation.produced_terms,
        anchor_columns=anchor_columns,
    )
    if normalized is None:
        return None, "repeated_support_column"
    if term_sum(normalized) != term_sum(trace.live_terms):
        return None, "open_tensor_boundary_changed"
    return _PrefixTrace(
        normalized, peak,
        trace.gauge_normalizations + tuple(adapters),
    ), "applied"


def _source_prefix_trace(
    source_terms: Sequence[TermWitness],
    steps: Sequence[tuple[str, LiteralOperation]],
) -> tuple[_PrefixTrace | None, str]:
    canonical = _canonical_live_terms(source_terms)
    if canonical is None:
        return None, "named_source_is_not_a_literal_support_state"
    trace = _PrefixTrace(canonical, len(canonical), ())
    for stage, operation in steps:
        trace, reason = _apply_prefix_operation(
            trace, operation, stage=stage,
        )
        if trace is None:
            return None, f"{stage}:{reason}"
    return trace, "applied"


@dataclass(frozen=True, slots=True)
class ConnectorJoin:
    """One source-ready ExistingService -> target-atom prefix."""

    candidate_id: str
    connector_service_id: str
    connector_operation: LiteralOperation = field(compare=False, repr=False)
    target_operation: LiteralOperation = field(compare=False, repr=False)
    residual_witness_id: str
    connector_endpoint_witness_id: str
    endpoint_disposition: str
    target_match_disposition: str
    extra_produced_witness_ids: tuple[str, ...]
    gauge_normalizations: tuple[GaugeNormalization, ...]
    provenance_ids: tuple[str, ...]
    source_population_sha256: str
    result_population_sha256: str
    peak_weight: int
    join_id: str

    def __post_init__(self) -> None:
        _require(
            all(_valid_id(row) for row in (
                self.candidate_id, self.connector_service_id,
                self.connector_operation.operation_id,
                self.target_operation.operation_id, self.residual_witness_id,
                self.connector_endpoint_witness_id,
                self.source_population_sha256,
                self.result_population_sha256, self.join_id,
            ))
            and self.endpoint_disposition
            in {"exact_full_witness", "gauge_equivalent"}
            and self.target_match_disposition
            in {"exact_full_witness", "gauge_equivalent"}
            and self.extra_produced_witness_ids
            == tuple(sorted(set(self.extra_produced_witness_ids)))
            and all(_valid_id(row) for row in self.extra_produced_witness_ids)
            and self.gauge_normalizations
            == tuple(sorted(self.gauge_normalizations,
                            key=lambda row: row.adapter_id))
            and len({row.adapter_id for row in self.gauge_normalizations})
            == len(self.gauge_normalizations)
            and self.provenance_ids == tuple(sorted(set(self.provenance_ids)))
            and self.provenance_ids
            and all(_valid_id(row) for row in self.provenance_ids)
            and type(self.peak_weight) is int
            and 0 <= self.peak_weight <= MAX_PEAK_WEIGHT
            and term_sum(self.connector_operation.required_terms)
            == term_sum(self.connector_operation.produced_terms)
            and term_sum(self.target_operation.required_terms)
            == term_sum(self.target_operation.produced_terms)
            and self.join_id == stable_digest(self._payload()),
            "one-connector join is malformed, open, or unbound",
        )

    @classmethod
    def create(cls, **values: object) -> "ConnectorJoin":
        row = object.__new__(cls)
        for name in (
            "candidate_id", "connector_service_id", "connector_operation",
            "target_operation", "residual_witness_id",
            "connector_endpoint_witness_id", "endpoint_disposition",
            "target_match_disposition", "extra_produced_witness_ids",
            "gauge_normalizations", "provenance_ids",
            "source_population_sha256", "result_population_sha256",
            "peak_weight",
        ):
            object.__setattr__(row, name, values[name])
        object.__setattr__(row, "join_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_one_connector_join_v1",
            "candidate_id": self.candidate_id,
            "connector_service_id": self.connector_service_id,
            "operation_ids": [
                self.connector_operation.operation_id,
                self.target_operation.operation_id,
            ],
            "residual_witness_id": self.residual_witness_id,
            "connector_endpoint_witness_id": (
                self.connector_endpoint_witness_id
            ),
            "endpoint_disposition": self.endpoint_disposition,
            "target_match_disposition": self.target_match_disposition,
            "extra_produced_witness_ids": list(
                self.extra_produced_witness_ids
            ),
            "gauge_normalizations": [
                row.to_data() for row in self.gauge_normalizations
            ],
            "provenance_ids": list(self.provenance_ids),
            "source_population_sha256": self.source_population_sha256,
            "result_population_sha256": self.result_population_sha256,
            "peak_weight": self.peak_weight,
            "source_ready": True,
            "exact_zero_replayed": True,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "join_id": self.join_id}


def _population_digest(values: Sequence[TermWitness], *, role: str) -> str:
    return stable_digest({
        "schema": "plan23_connector_population_v1",
        "role": role,
        "witness_ids": sorted(row.term_sha256 for row in values),
    })


def _one_connector_join(
    candidate: object, service: object,
    source_terms: Sequence[TermWitness],
) -> ConnectorJoin | None:
    """Return the unique grounded one-edge join, or reject it literally."""

    if (getattr(candidate, "match_disposition", None)
            not in {"exact_full_witness", "gauge_equivalent"}
            or getattr(candidate, "orientation", None) != "toward_target"
            or getattr(candidate, "exact_zero", None) is not True
            or getattr(candidate, "relation_weight", None) != 3):
        return None
    missing = tuple(getattr(candidate, "missing_from_source", ()))
    if len(missing) != 1 or type(missing[0]) is not TermWitness:
        return None
    residual = missing[0]
    connector = getattr(service, "operation", None)
    if type(connector) is not LiteralOperation:
        return None
    target = _target_operation(candidate)
    if (term_sum(connector.required_terms) != term_sum(connector.produced_terms)
            or term_sum(target.required_terms) != term_sum(target.produced_terms)):
        return None

    endpoint_matches = tuple(
        (row, _endpoint_disposition(residual, row))
        for row in connector.produced_terms
        if _endpoint_disposition(residual, row) is not None
    )
    if len(endpoint_matches) != 1:
        return None
    endpoint, endpoint_disposition = endpoint_matches[0]
    assert endpoint_disposition is not None

    # The connector must supply the sole *missing* companion.  It may also
    # pass through or reproduce a target prerequisite which was already live;
    # that is still one connector, not a second interface edge.  Exact
    # sequential replay below decides whether all such outputs coexist and
    # remain consumable, and every non-residual output stays explicit.

    target_witness = getattr(candidate, "target_witness", None)
    if type(target_witness) is not TermWitness:
        return None
    target_matches = tuple(
        (row, _endpoint_disposition(target_witness, row))
        for row in target.produced_terms
        if _endpoint_disposition(target_witness, row) is not None
    )
    if len(target_matches) != 1:
        return None
    target_endpoint, target_disposition = target_matches[0]
    assert target_disposition is not None
    if target_disposition != getattr(candidate, "match_disposition"):
        return None

    trace, reason = _source_prefix_trace(source_terms, (
        ("connector", connector), ("target", target),
    ))
    if trace is None or reason != "applied":
        return None
    if not any(
        _endpoint_disposition(target_witness, row) is not None
        for row in trace.live_terms
    ):
        return None

    extra_ids = tuple(sorted(set(
        row.term_sha256 for row in connector.produced_terms
        if row != endpoint
    ) | {
        row.term_sha256
        for row in tuple(getattr(candidate, "extra_produced_terms", ()))
    }))
    provenance = {
        str(getattr(candidate, "candidate_id")),
        str(getattr(candidate, "support_id")),
        str(getattr(service, "service_id")),
        str(getattr(service, "source_id")),
        connector.operation_id,
        target.operation_id,
    }
    provenance.update(tuple(getattr(candidate, "provenance_ids", ())))
    provenance.update(tuple(getattr(service, "provenance_ids", ())))
    if not provenance or not all(_valid_id(row) for row in provenance):
        return None
    return ConnectorJoin.create(
        candidate_id=str(getattr(candidate, "candidate_id")),
        connector_service_id=str(getattr(service, "service_id")),
        connector_operation=connector,
        target_operation=target,
        residual_witness_id=residual.term_sha256,
        connector_endpoint_witness_id=endpoint.term_sha256,
        endpoint_disposition=endpoint_disposition,
        target_match_disposition=target_disposition,
        extra_produced_witness_ids=extra_ids,
        gauge_normalizations=tuple(sorted(
            trace.gauge_normalizations, key=lambda row: row.adapter_id,
        )),
        provenance_ids=tuple(sorted(provenance)),
        source_population_sha256=_population_digest(
            source_terms, role="named_source",
        ),
        result_population_sha256=_population_digest(
            trace.live_terms, role="joined_prefix_result",
        ),
        peak_weight=trace.peak_weight,
    )


@dataclass(frozen=True, slots=True)
class SupplierBinding:
    supplier_kind: str
    supplier_id: str
    cut_id: str
    contract_id: str
    operation: LiteralOperation = field(compare=False, repr=False)
    target_witness_id: str
    target_endpoint_witness_id: str
    target_match_disposition: str
    binding_id: str
    connector_join: ConnectorJoin | None = field(
        default=None, compare=False, repr=False,
    )

    def __post_init__(self) -> None:
        _require(
            self.supplier_kind in {
                "existing_service", "weight3_atom",
                "weight3_atom_one_connector",
            }
            and all(_valid_id(row) for row in (
                self.supplier_id, self.cut_id, self.contract_id,
                self.target_witness_id, self.target_endpoint_witness_id,
                self.binding_id,
            ))
            and self.target_match_disposition
            in {"exact_full_witness", "gauge_equivalent"}
            and type(self.operation) is LiteralOperation
            and (
                (self.supplier_kind == "weight3_atom_one_connector"
                 and type(self.connector_join) is ConnectorJoin
                 and self.supplier_id == self.connector_join.join_id
                 and self.operation
                 == self.connector_join.target_operation
                 and self.target_match_disposition
                 == self.connector_join.target_match_disposition)
                or (self.supplier_kind != "weight3_atom_one_connector"
                    and self.connector_join is None)
            )
            and self.binding_id == stable_digest(self._payload()),
            "supplier/contract binding is malformed",
        )

    @classmethod
    def create(
        cls, *, supplier_kind: str, supplier_id: str, cut_id: str,
        contract_id: str, operation: LiteralOperation,
        target_witness_id: str, target_endpoint_witness_id: str,
        target_match_disposition: str,
        connector_join: ConnectorJoin | None = None,
    ) -> "SupplierBinding":
        row = object.__new__(cls)
        for name, value in (
            ("supplier_kind", supplier_kind), ("supplier_id", supplier_id),
            ("cut_id", cut_id), ("contract_id", contract_id),
            ("operation", operation),
            ("target_witness_id", target_witness_id),
            ("target_endpoint_witness_id", target_endpoint_witness_id),
            ("target_match_disposition", target_match_disposition),
            ("connector_join", connector_join),
        ):
            object.__setattr__(row, name, value)
        object.__setattr__(row, "binding_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    @property
    def route_kind(self) -> str:
        return {
            "existing_service": "direct_existing_service",
            "weight3_atom": "direct_weight3_atom",
            "weight3_atom_one_connector": "one_connector_then_weight3_atom",
        }[self.supplier_kind]

    @property
    def operation_sequence(self) -> tuple[LiteralOperation, ...]:
        if self.connector_join is None:
            return (self.operation,)
        return (
            self.connector_join.connector_operation,
            self.connector_join.target_operation,
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_supplier_contract_binding_v2",
            "supplier_kind": self.supplier_kind,
            "route_kind": self.route_kind,
            "supplier_id": self.supplier_id,
            "cut_id": self.cut_id,
            "contract_id": self.contract_id,
            "operation_id": self.operation.operation_id,
            "operation_ids": [row.operation_id
                              for row in self.operation_sequence],
            "target_witness_id": self.target_witness_id,
            "target_endpoint_witness_id": self.target_endpoint_witness_id,
            "target_match_disposition": self.target_match_disposition,
            "connector_join_id": (
                None if self.connector_join is None
                else self.connector_join.join_id
            ),
        }

    def to_data(self) -> dict[str, object]:
        return {
            **self._payload(),
            "connector_join": (
                None if self.connector_join is None
                else self.connector_join.to_data()
            ),
            "binding_id": self.binding_id,
        }


@dataclass(frozen=True, slots=True)
class RouteStage:
    stage: str
    operation_id: str
    reason: str
    source_state_key_id: str
    result_state_key_id: str | None
    missing_witness_ids: tuple[str, ...]
    gauge_resolutions: tuple[tuple[str, str], ...]

    def __post_init__(self) -> None:
        _require(
            self.stage in {
                "supplier", "supplier_connector", "supplier_target",
                "A_entrance", "A_expansion", "R1_consumer", "X_chart",
                "repair",
            }
            and _valid_id(self.operation_id)
            and type(self.reason) is str and self.reason
            and _valid_id(self.source_state_key_id)
            and (self.result_state_key_id is None
                 or _valid_id(self.result_state_key_id))
            and self.missing_witness_ids
            == tuple(sorted(set(self.missing_witness_ids)))
            and self.gauge_resolutions
            == tuple(sorted(set(self.gauge_resolutions)))
            and all(len(row) == 2 and all(_valid_id(value) for value in row)
                    and row[0] != row[1]
                    for row in self.gauge_resolutions),
            "supplier-route stage is malformed",
        )

    @classmethod
    def from_transition(
        cls, stage: str, transition: ContextTransition,
    ) -> "RouteStage":
        return cls(
            stage, transition.operation_id, transition.reason,
            transition.before.state_key_id,
            None if transition.after is None
            else transition.after.state_key_id,
            tuple(transition.missing_required_witness_ids),
            tuple(sorted(transition.gauge_resolutions)),
        )

    def to_data(self) -> dict[str, object]:
        return {
            "stage": self.stage, "operation_id": self.operation_id,
            "reason": self.reason,
            "source_state_key_id": self.source_state_key_id,
            "result_state_key_id": self.result_state_key_id,
            "missing_witness_ids": list(self.missing_witness_ids),
            "gauge_resolutions": [list(row)
                                  for row in self.gauge_resolutions],
        }


@dataclass(frozen=True, slots=True)
class SupplierRouteReplay:
    binding_id: str
    supplier_kind: str
    supplier_id: str
    cut_id: str
    contract_id: str
    outcome: str
    failed_stage: str | None
    stages: tuple[RouteStage, ...]
    entrance_cooutput_witness_ids: tuple[str, ...]
    entrance_surviving_cooutput_witness_ids: tuple[str, ...]
    entrance_cooutput_fate: str
    entrance_failure_reason: str | None
    prefix_state_key_id: str | None
    final_state: ExactContextState | None = field(compare=False, repr=False)
    repaired_old_v_cells: tuple[int, ...]
    damaged_v_cells: tuple[int, ...]
    result_weight: int | None
    peak_weight: int
    prefix_sealed_anchor_preserved: bool
    prefix_protected_m_preserved: bool
    strict_old_v_repair: bool
    closed_target: bool
    replay_id: str

    def __post_init__(self) -> None:
        _require(
            all(_valid_id(row) for row in (
                self.binding_id, self.supplier_id, self.cut_id,
                self.contract_id, self.replay_id,
            ))
            and self.supplier_kind in {
                "existing_service", "weight3_atom",
                "weight3_atom_one_connector",
            }
            and self.outcome in {
                "applied", "prefix_blocked", "protected_m_changed",
                "suffix_blocked", "known_R1_inverse_loop",
            }
            and (self.failed_stage is None
                 or self.failed_stage in {
                     "supplier", "supplier_connector", "supplier_target",
                     "A_entrance", "A_expansion", "R1_consumer",
                     "X_chart", "repair",
                 })
            and self.entrance_cooutput_witness_ids
            == tuple(sorted(set(self.entrance_cooutput_witness_ids)))
            and self.entrance_surviving_cooutput_witness_ids
            == tuple(sorted(set(
                self.entrance_surviving_cooutput_witness_ids
            )))
            and set(self.entrance_surviving_cooutput_witness_ids)
            <= set(self.entrance_cooutput_witness_ids)
            and all(_valid_id(row) for row in (
                self.entrance_cooutput_witness_ids
                + self.entrance_surviving_cooutput_witness_ids
            ))
            and self.entrance_cooutput_fate in {
                "no_visible_cooutputs", "not_reached", "entrance_blocked",
                "all_survive", "partially_canceled", "all_canceled",
            }
            and (
                self.entrance_cooutput_fate == "entrance_blocked"
            ) == bool(self.entrance_failure_reason)
            and (
                self.entrance_cooutput_fate != "all_survive"
                or self.entrance_surviving_cooutput_witness_ids
                == self.entrance_cooutput_witness_ids
            )
            and (
                self.entrance_cooutput_fate != "all_canceled"
                or (
                    self.entrance_cooutput_witness_ids
                    and not self.entrance_surviving_cooutput_witness_ids
                )
            )
            and (
                self.entrance_cooutput_fate != "partially_canceled"
                or 0 < len(self.entrance_surviving_cooutput_witness_ids)
                < len(self.entrance_cooutput_witness_ids)
            )
            and self.repaired_old_v_cells
            == tuple(sorted(set(self.repaired_old_v_cells)))
            and self.damaged_v_cells
            == tuple(sorted(set(self.damaged_v_cells)))
            and self.peak_weight <= MAX_PEAK_WEIGHT
            and type(self.prefix_sealed_anchor_preserved) is bool
            and type(self.prefix_protected_m_preserved) is bool
            and type(self.strict_old_v_repair) is bool
            and type(self.closed_target) is bool
            and self.replay_id == stable_digest(self._payload()),
            "supplier route replay is malformed",
        )

    @property
    def route_kind(self) -> str:
        return {
            "existing_service": "direct_existing_service",
            "weight3_atom": "direct_weight3_atom",
            "weight3_atom_one_connector": "one_connector_then_weight3_atom",
        }[self.supplier_kind]

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_supplier_route_replay_v1",
            "binding_id": self.binding_id,
            "supplier_kind": self.supplier_kind,
            "route_kind": self.route_kind,
            "supplier_id": self.supplier_id,
            "cut_id": self.cut_id,
            "contract_id": self.contract_id,
            "outcome": self.outcome,
            "failed_stage": self.failed_stage,
            "stages": [row.to_data() for row in self.stages],
            "entrance_cooutput_witness_ids": list(
                self.entrance_cooutput_witness_ids
            ),
            "entrance_surviving_cooutput_witness_ids": list(
                self.entrance_surviving_cooutput_witness_ids
            ),
            "entrance_cooutput_fate": self.entrance_cooutput_fate,
            "entrance_failure_reason": self.entrance_failure_reason,
            "prefix_state_key_id": self.prefix_state_key_id,
            "final_state_key_id": (
                None if self.final_state is None
                else self.final_state.state_key_id
            ),
            "repaired_old_v_cells": list(self.repaired_old_v_cells),
            "damaged_v_cells": list(self.damaged_v_cells),
            "result_weight": self.result_weight,
            "peak_weight": self.peak_weight,
            "prefix_sealed_anchor_preserved": (
                self.prefix_sealed_anchor_preserved
            ),
            "prefix_protected_m_preserved": (
                self.prefix_protected_m_preserved
            ),
            "strict_old_v_repair": self.strict_old_v_repair,
            "closed_target": self.closed_target,
        }

    def to_data(self, *, include_state: bool = False) -> dict[str, object]:
        data = {**self._payload(), "replay_id": self.replay_id}
        if include_state:
            data["final_state"] = (
                None if self.final_state is None
                else self.final_state.to_data(include_terms=True)
            )
        return data


@dataclass(frozen=True, slots=True)
class SupplierRouteCursor:
    schedule_sha256: str
    next_ordinal: int
    next_binding_id: str
    processed_prefix_sha256: str
    processed_result_prefix_sha256: str
    maximum_attempts: int
    cursor_id: str

    def __post_init__(self) -> None:
        _require(
            all(_valid_id(row) for row in (
                self.schedule_sha256, self.next_binding_id,
                self.processed_prefix_sha256,
                self.processed_result_prefix_sha256, self.cursor_id,
            ))
            and self.next_ordinal >= 0
            and self.maximum_attempts == self.next_ordinal
            and self.cursor_id == stable_digest(self._payload()),
            "supplier-route cursor is not an inclusive exact-next boundary",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_supplier_route_cursor_v1",
            "schedule_sha256": self.schedule_sha256,
            "next_ordinal": self.next_ordinal,
            "next_binding_id": self.next_binding_id,
            "processed_prefix_sha256": self.processed_prefix_sha256,
            "processed_result_prefix_sha256": (
                self.processed_result_prefix_sha256
            ),
            "maximum_attempts": self.maximum_attempts,
        }

    @classmethod
    def create(
        cls, schedule_sha256: str, next_ordinal: int,
        next_binding_id: str, processed_ids: Sequence[str],
        processed_result_pairs: Sequence[tuple[str, str]],
        maximum_attempts: int,
    ) -> "SupplierRouteCursor":
        pair_rows = tuple(tuple(row) for row in processed_result_pairs)
        _require(
            len(processed_ids) == len(pair_rows) == next_ordinal
            and tuple(processed_ids) == tuple(row[0] for row in pair_rows)
            and all(len(row) == 2 and all(_valid_id(value) for value in row)
                    for row in pair_rows),
            "supplier-route cursor result prefix does not bind its attempts",
        )
        prefix = stable_digest(list(processed_ids))
        result_prefix = stable_digest([list(row) for row in pair_rows])
        payload = {
            "schema": "plan23_supplier_route_cursor_v1",
            "schedule_sha256": schedule_sha256,
            "next_ordinal": next_ordinal,
            "next_binding_id": next_binding_id,
            "processed_prefix_sha256": prefix,
            "processed_result_prefix_sha256": result_prefix,
            "maximum_attempts": maximum_attempts,
        }
        return cls(
            schedule_sha256, next_ordinal, next_binding_id, prefix,
            result_prefix, maximum_attempts, stable_digest(payload),
        )

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "cursor_id": self.cursor_id}


@dataclass(frozen=True, slots=True)
class SupplierRouteCampaign:
    cut_atlas_id: str
    contract_atlas_id: str
    existing_ingress_atlas_id: str
    synthesis_result_id: str
    bindings: tuple[SupplierBinding, ...]
    replays: tuple[SupplierRouteReplay, ...]
    cursor: SupplierRouteCursor | None
    upstream_synthesis_complete: bool
    campaign_id: str

    def __post_init__(self) -> None:
        _require(
            all(_valid_id(row) for row in (
                self.cut_atlas_id, self.contract_atlas_id,
                self.existing_ingress_atlas_id, self.synthesis_result_id,
                self.campaign_id,
            ))
            and self.bindings
            == tuple(sorted(self.bindings, key=lambda row: row.binding_id))
            and len({row.binding_id for row in self.bindings})
            == len(self.bindings)
            and self.replays
            == tuple(sorted(self.replays, key=lambda row: row.binding_id))
            and len({row.binding_id for row in self.replays})
            == len(self.replays)
            and set(row.binding_id for row in self.replays)
            <= set(row.binding_id for row in self.bindings)
            and type(self.upstream_synthesis_complete) is bool
            and self.campaign_id == stable_digest(self._payload()),
            "supplier-route campaign is malformed",
        )

    @property
    def complete(self) -> bool:
        return self.cursor is None and self.upstream_synthesis_complete

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_supplier_route_campaign_v1",
            "cut_atlas_id": self.cut_atlas_id,
            "contract_atlas_id": self.contract_atlas_id,
            "existing_ingress_atlas_id": self.existing_ingress_atlas_id,
            "synthesis_result_id": self.synthesis_result_id,
            "binding_ids": [row.binding_id for row in self.bindings],
            "replay_ids": [row.replay_id for row in self.replays],
            "cursor": None if self.cursor is None else self.cursor.to_data(),
            "upstream_synthesis_complete": self.upstream_synthesis_complete,
        }

    @property
    def strict_repairs(self) -> tuple[SupplierRouteReplay, ...]:
        return tuple(row for row in self.replays if row.strict_old_v_repair)

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        outcomes = Counter(row.outcome for row in self.replays)
        stages = Counter(str(row.failed_stage) for row in self.replays
                         if row.failed_stage is not None)
        binding_kinds = Counter(row.route_kind for row in self.bindings)
        replay_kinds = Counter(row.route_kind for row in self.replays)
        connector_dispositions = Counter(
            row.connector_join.endpoint_disposition
            for row in self.bindings if row.connector_join is not None
        )
        pair_contracts: dict[tuple[str, str, str], set[str]] = defaultdict(set)
        for row in self.bindings:
            pair_contracts[(
                row.supplier_kind, row.supplier_id, row.cut_id,
            )].add(row.contract_id)
        pair_schedule = [
            {
                "supplier_kind": key[0], "supplier_id": key[1],
                "cut_id": key[2], "contract_ids": sorted(contract_ids),
            }
            for key, contract_ids in sorted(pair_contracts.items())
        ]

        return {
            **self._payload(), "campaign_id": self.campaign_id,
            "complete": self.complete,
            "binding_count": len(self.bindings),
            "processed_binding_count": len(self.replays),
            "outcome_histogram": dict(sorted(outcomes.items())),
            "failed_stage_histogram": dict(sorted(stages.items())),
            "binding_route_kind_histogram": dict(sorted(
                binding_kinds.items()
            )),
            "replay_route_kind_histogram": dict(sorted(
                replay_kinds.items()
            )),
            "one_connector_binding_count": sum(
                row.connector_join is not None for row in self.bindings
            ),
            "source_ready_supplier_arm_pair_count": len(pair_schedule),
            "supplier_arm_pair_schedule_sha256": stable_digest(
                pair_schedule
            ),
            "maximum_contracts_per_supplier_arm_pair": max(
                (len(row["contract_ids"]) for row in pair_schedule),
                default=0,
            ),
            "one_connector_replay_count": sum(
                row.supplier_kind == "weight3_atom_one_connector"
                for row in self.replays
            ),
            "connector_endpoint_histogram": dict(sorted(
                connector_dispositions.items()
            )),
            "declared_connector_gauge_adapter_count": sum(
                len(row.connector_join.gauge_normalizations)
                for row in self.bindings if row.connector_join is not None
            ),
            "applied_route_gauge_resolution_count": sum(
                len(stage.gauge_resolutions)
                for row in self.replays for stage in row.stages
            ),
            "strict_repair_count": len(self.strict_repairs),
            "closed_target_count": sum(row.closed_target for row in self.replays),
            # The compact report exposes which scientific routes were
            # attempted so a checker can reconstruct them from raw objects.
            # Full owner-coloured states stay out of the report.
            "binding_summary_rows": [
                {
                    "supplier_kind": row.supplier_kind,
                    "route_kind": row.route_kind,
                    "supplier_id": row.supplier_id,
                    "cut_id": row.cut_id,
                    "contract_id": row.contract_id,
                    "operation_id": row.operation.operation_id,
                    "operation_ids": [operation.operation_id
                                      for operation in row.operation_sequence],
                    "target_match_disposition": (
                        row.target_match_disposition
                    ),
                    "target_endpoint_witness_id": (
                        row.target_endpoint_witness_id
                    ),
                    "connector_join_id": (
                        None if row.connector_join is None
                        else row.connector_join.join_id
                    ),
                    "connector_service_id": (
                        None if row.connector_join is None
                        else row.connector_join.connector_service_id
                    ),
                    "connector_endpoint_disposition": (
                        None if row.connector_join is None
                        else row.connector_join.endpoint_disposition
                    ),
                    "connector_extra_output_count": (
                        0 if row.connector_join is None else len(
                            row.connector_join.extra_produced_witness_ids
                        )
                    ),
                }
                for row in self.bindings
            ],
            "replay_summary_rows": [
                {
                    "binding_id": row.binding_id,
                    "supplier_kind": row.supplier_kind,
                    "route_kind": row.route_kind,
                    "cut_id": row.cut_id,
                    "contract_id": row.contract_id,
                    "outcome": row.outcome,
                    "failed_stage": row.failed_stage,
                    "entrance_cooutput_count": len(
                        row.entrance_cooutput_witness_ids
                    ),
                    "entrance_cooutput_witness_ids": list(
                        row.entrance_cooutput_witness_ids
                    ),
                    "entrance_surviving_cooutput_witness_ids": list(
                        row.entrance_surviving_cooutput_witness_ids
                    ),
                    "entrance_cooutput_fate": (
                        row.entrance_cooutput_fate
                    ),
                    "entrance_failure_reason": (
                        row.entrance_failure_reason
                    ),
                    "prefix_applied": row.prefix_state_key_id is not None,
                    "supplier_stage_count": sum(
                        stage.stage.startswith("supplier")
                        for stage in row.stages
                    ),
                    "gauge_resolution_count": sum(
                        len(stage.gauge_resolutions) for stage in row.stages
                    ),
                    "result_weight": row.result_weight,
                    "peak_weight": row.peak_weight,
                    "prefix_sealed_anchor_preserved": (
                        row.prefix_sealed_anchor_preserved
                    ),
                    "prefix_protected_m_preserved": (
                        row.prefix_protected_m_preserved
                    ),
                    "strict_old_v_repair": row.strict_old_v_repair,
                    "closed_target": row.closed_target,
                }
                for row in self.replays
            ],
            "bindings": ([row.to_data() for row in self.bindings]
                         if include_rows else []),
            "replays": ([row.to_data() for row in self.replays]
                        if include_rows else []),
        }


def _supplier_bindings(
    cut_atlas: object, contract_atlas: object,
    existing_ingress: object, synthesis: object,
) -> tuple[SupplierBinding, ...]:
    cuts = {str(getattr(row, "cut_id")): row
            for row in getattr(cut_atlas, "cuts")}
    contracts = {str(getattr(row, "contract_id")): row
                 for row in getattr(contract_atlas, "contracts")
                 if bool(getattr(row, "suffix_compatible"))}
    contracts_by_cut: dict[str, list[str]] = {}
    for contract_id, contract in contracts.items():
        contracts_by_cut.setdefault(str(getattr(contract, "cut_id")), []).append(
            contract_id
        )
    source_terms = tuple(getattr(cut_atlas, "source_terms", ()))
    _require(
        _canonical_live_terms(source_terms) is not None,
        "connector join has no canonical named-source witness population",
    )

    def target_endpoint(
        operation: LiteralOperation, target: TermWitness,
    ) -> tuple[TermWitness, str] | None:
        matches = tuple(
            (row, _endpoint_disposition(target, row))
            for row in operation.produced_terms
            if _endpoint_disposition(target, row) is not None
        )
        if len(matches) != 1:
            return None
        witness, disposition = matches[0]
        assert disposition is not None
        return witness, disposition

    rows = []
    for incidence in getattr(existing_ingress, "source_ready"):
        cut_id = str(getattr(incidence, "cut_id"))
        if cut_id not in cuts:
            continue
        service = getattr(incidence, "service")
        operation = getattr(service, "operation")
        target = getattr(cuts[cut_id], "missing_witness")
        endpoint = target_endpoint(operation, target)
        if endpoint is None:
            continue
        endpoint_witness, endpoint_disposition = endpoint
        allowed = set(getattr(incidence, "contract_ids"))
        for contract_id in sorted(set(contracts_by_cut.get(cut_id, ())) & allowed):
            rows.append(SupplierBinding.create(
                supplier_kind="existing_service",
                supplier_id=str(getattr(service, "service_id")),
                cut_id=cut_id,
                contract_id=contract_id,
                operation=operation,
                target_witness_id=target.term_sha256,
                target_endpoint_witness_id=endpoint_witness.term_sha256,
                target_match_disposition=endpoint_disposition,
            ))
    # A capped signing prefix is diagnostic evidence, not a scientifically
    # complete supplier alphabet.  Existing indexed services remain usable,
    # but generated atoms enter route replay only after their finite shell is
    # exhausted.
    generated = (
        tuple(getattr(synthesis, "constructors", ()))
        if bool(getattr(synthesis, "complete")) else ()
    )
    for candidate in generated:
        operation = _target_operation(candidate)
        for cut_id in tuple(getattr(candidate, "cut_ids")):
            if cut_id not in cuts:
                continue
            target = getattr(cuts[cut_id], "missing_witness")
            endpoint = target_endpoint(operation, target)
            if endpoint is None:
                continue
            endpoint_witness, endpoint_disposition = endpoint
            for contract_id in sorted(contracts_by_cut.get(cut_id, ())):
                rows.append(SupplierBinding.create(
                    supplier_kind="weight3_atom",
                    supplier_id=str(getattr(candidate, "candidate_id")),
                    cut_id=cut_id,
                    contract_id=contract_id,
                    operation=operation,
                    target_witness_id=target.term_sha256,
                    target_endpoint_witness_id=(
                        endpoint_witness.term_sha256
                    ),
                    target_match_disposition=endpoint_disposition,
                ))

    # The only composite production in Plan 23 is a single already-built
    # service feeding the sole missing companion of one weight-three atom.
    # Reverse indexing avoids a service x candidate Cartesian scan.
    if bool(getattr(synthesis, "complete")):
        services_by_output: dict[
            tuple[int, tuple[tuple[int, int], ...]], list[object]
        ] = defaultdict(list)
        for service in tuple(getattr(existing_ingress, "services", ())):
            operation = getattr(service, "operation", None)
            if type(operation) is not LiteralOperation:
                continue
            for produced in operation.produced_terms:
                services_by_output[produced.term_key].append(service)
        join_candidates = tuple(
            row for row in getattr(synthesis, "candidates", ())
            if getattr(row, "match_disposition", None)
            in {"exact_full_witness", "gauge_equivalent"}
            and getattr(row, "orientation", None) == "toward_target"
            and getattr(row, "exact_zero", None) is True
            and len(tuple(getattr(row, "missing_from_source", ()))) == 1
        )
        joins: dict[str, ConnectorJoin] = {}
        for candidate in join_candidates:
            residual = tuple(getattr(candidate, "missing_from_source"))[0]
            for service in services_by_output.get(residual.term_key, ()):
                join = _one_connector_join(candidate, service, source_terms)
                if join is not None:
                    joins.setdefault(join.join_id, join)
        for join in sorted(joins.values(), key=lambda row: row.join_id):
            candidate = next(
                row for row in join_candidates
                if getattr(row, "candidate_id") == join.candidate_id
            )
            for cut_id in tuple(getattr(candidate, "cut_ids")):
                if cut_id not in cuts:
                    continue
                target = getattr(cuts[cut_id], "missing_witness")
                endpoint = target_endpoint(join.target_operation, target)
                if endpoint is None:
                    continue
                endpoint_witness, endpoint_disposition = endpoint
                for contract_id in sorted(contracts_by_cut.get(cut_id, ())):
                    rows.append(SupplierBinding.create(
                        supplier_kind="weight3_atom_one_connector",
                        supplier_id=join.join_id,
                        cut_id=cut_id,
                        contract_id=contract_id,
                        operation=join.target_operation,
                        target_witness_id=target.term_sha256,
                        target_endpoint_witness_id=(
                            endpoint_witness.term_sha256
                        ),
                        target_match_disposition=endpoint_disposition,
                        connector_join=join,
                    ))
    unique = {row.binding_id: row for row in rows}
    return tuple(sorted(unique.values(), key=lambda row: row.binding_id))


def _protected_m(state: ExactContextState) -> tuple[TermWitness, tuple[str, ...]]:
    from u3_plan21_grammar import compile_named_bindings

    m = compile_named_bindings().m
    rows = tuple(row for row in state.view.terms
                 if row.witness.term_key == m.term_key)
    _require(len(rows) == 1 and rows[0].witness == m,
             "route source lost protected m")
    return rows[0].witness, rows[0].owners


def _same_protected_m(
    state: ExactContextState, expected: tuple[TermWitness, tuple[str, ...]],
) -> bool:
    rows = tuple(row for row in state.view.terms
                 if row.witness.term_key == expected[0].term_key)
    return len(rows) == 1 and (rows[0].witness, rows[0].owners) == expected


def _same_sealed_anchor(
    state: ExactContextState, source: ExactContextState,
) -> bool:
    columns = set(fixed_anchor().indices)
    def rows(value: ExactContextState) -> dict[int, tuple[TermWitness, tuple[str, ...]]]:
        return {
            row.witness.column: (row.witness, row.owners)
            for row in value.view.terms if row.witness.column in columns
        }
    return rows(state) == rows(source)


def _known_r1_inverse(
    foundation: ContextFoundation, operation: object,
) -> bool:
    atlas = foundation.interface_atlas
    required = tuple(getattr(operation, "required_terms"))
    produced = tuple(getattr(operation, "produced_terms"))
    X = atlas.witness_for("X_plus")
    R1 = atlas.witness_for("R1_minus")
    A = atlas.witness_for("A_plus")
    return (
        required == tuple(sorted((X, R1), key=lambda row: row.term_key))
        and produced == (A,)
    )


def _entrance_cooutput_fate(
    cut: object, transition: ContextTransition | None,
) -> tuple[tuple[str, ...], tuple[str, ...], str, str | None]:
    """Read literal E survival from the immediate post-entrance state."""

    demanded = tuple(sorted(
        row.term_sha256
        for row in tuple(getattr(cut, "visible_cooutput_terms", ()))
    ))
    if transition is None:
        return demanded, (), "not_reached", None
    if transition.after is None:
        return demanded, (), "entrance_blocked", transition.reason
    live_ids = {
        row.witness.term_sha256 for row in transition.after.view.terms
    }
    surviving = tuple(sorted(set(demanded) & live_ids))
    if not demanded:
        fate = "no_visible_cooutputs"
    elif len(surviving) == len(demanded):
        fate = "all_survive"
    elif surviving:
        fate = "partially_canceled"
    else:
        fate = "all_canceled"
    return demanded, surviving, fate, None


def _replay(
    binding: SupplierBinding, cut: object, contract: object,
    foundation: ContextFoundation,
) -> SupplierRouteReplay:
    chart_by_id = {_item_id(row): row for row in foundation.one_hole_x_items}
    chart = chart_by_id[str(getattr(contract, "chart_item_id"))]
    resources = _chart_resource_ids(chart)
    source = ExactContextState.create(
        foundation.source_state.view, remaining_resource_ids=resources,
    )
    source_m = _protected_m(source)
    transitions: list[tuple[str, ContextTransition]] = []

    def apply(
        state: ExactContextState, operation: object, stage: str,
        kind: str, consume: Sequence[str] = (),
    ) -> ContextTransition:
        transition = apply_context_operation(
            state, operation, step_kind=kind,
            consume_resource_ids=consume,
            maximum_context_operations=2,
            maximum_peak_weight=MAX_PEAK_WEIGHT,
        )
        transitions.append((stage, transition))
        return transition

    failure = None
    outcome = "applied"
    final = None
    if binding.connector_join is None:
        supplier_steps = ((binding.operation, "supplier"),)
    else:
        supplier_steps = (
            (binding.connector_join.connector_operation,
             "supplier_connector"),
            (binding.connector_join.target_operation, "supplier_target"),
        )
    state = source
    prefix_state = None
    for operation, stage in supplier_steps:
        transition = apply(state, operation, stage, "context")
        if transition.after is None:
            failure, outcome = stage, "prefix_blocked"
            break
        state = transition.after
        if not _same_protected_m(state, source_m):
            failure, outcome = stage, "protected_m_changed"
            break
    else:
        prefix_state = state

    if prefix_state is not None:
        # The prefix is recorded above; only the inherited suffix counters are
        # reset.  The checked tensor/owners/peak in the view are not reset.
        state = ExactContextState.create(
            prefix_state.view, remaining_resource_ids=resources,
        )
        sequence = (
            (getattr(cut, "registry_object"), "A_entrance", "context", ()),
            (foundation.operation_by_id[
                foundation.direct_a_expansion_operation_id
            ], "A_expansion", "macro", ()),
            (foundation.operation_by_id[
                str(getattr(contract, "r1_consumer_operation_id"))
            ], "R1_consumer", "context", ()),
            (getattr(chart, "normal_form"), "X_chart", "chart", resources),
        )
        for operation, stage, kind, consume in sequence:
            if stage == "R1_consumer" and _known_r1_inverse(
                    foundation, operation):
                failure, outcome = stage, "known_R1_inverse_loop"
                break
            transition = apply(state, operation, stage, kind, consume)
            if (stage == "A_entrance"
                    and binding.target_match_disposition
                    == "gauge_equivalent"):
                expected = (
                    binding.target_witness_id,
                    binding.target_endpoint_witness_id,
                )
                _require(
                    expected in transition.gauge_resolutions,
                    "gauge-equivalent supplier reached A without its "
                    "explicit harmless-gauge adapter",
                )
            if transition.after is None:
                failure, outcome = stage, "suffix_blocked"
                break
            state = transition.after
        else:
            repair = apply_named_repair(
                state, maximum_peak_weight=MAX_PEAK_WEIGHT,
            )
            transitions.append(("repair", repair))
            if repair.after is None:
                failure, outcome = "repair", "suffix_blocked"
            else:
                final = repair.after

    stages = tuple(RouteStage.from_transition(stage, transition)
                   for stage, transition in transitions)
    entrance_transitions = tuple(
        transition for stage, transition in transitions
        if stage == "A_entrance"
    )
    (cooutput_ids, surviving_cooutput_ids, entrance_cooutput_fate,
     entrance_failure_reason) = _entrance_cooutput_fate(
        cut, entrance_transitions[-1] if entrance_transitions else None,
    )
    # These are prefix facts.  A later suffix transition may intentionally
    # alter the working state, so never derive them from the last suffix
    # state merely because it happens to remain in the local variable.
    prefix_anchor_preserved = (
        prefix_state is not None
        and _same_sealed_anchor(prefix_state, source)
    )
    prefix_m_preserved = (
        prefix_state is not None
        and _same_protected_m(prefix_state, source_m)
    )
    old_v = set(source.view.profile.v_cells)
    if final is None:
        repaired = damaged = ()
        result_weight = None
        peak = max((
            transition.after.peak_weight
            for _, transition in transitions
            if transition.after is not None
        ), default=source.peak_weight)
        strict = closed = False
    else:
        new_v = set(final.view.profile.v_cells)
        repaired = tuple(sorted(old_v - new_v))
        damaged = tuple(sorted(new_v - old_v))
        result_weight = final.weight
        peak = final.peak_weight
        strict = bool(repaired) and _same_protected_m(final, source_m)
        closed = closed_target_state(final)
    values = {
        "binding_id": binding.binding_id,
        "supplier_kind": binding.supplier_kind,
        "route_kind": binding.route_kind,
        "supplier_id": binding.supplier_id,
        "cut_id": binding.cut_id,
        "contract_id": binding.contract_id,
        "outcome": outcome,
        "failed_stage": failure,
        "stages": [row.to_data() for row in stages],
        "entrance_cooutput_witness_ids": list(cooutput_ids),
        "entrance_surviving_cooutput_witness_ids": list(
            surviving_cooutput_ids
        ),
        "entrance_cooutput_fate": entrance_cooutput_fate,
        "entrance_failure_reason": entrance_failure_reason,
        "prefix_state_key_id": (
            None if prefix_state is None else prefix_state.state_key_id
        ),
        "final_state_key_id": None if final is None else final.state_key_id,
        "repaired_old_v_cells": list(repaired),
        "damaged_v_cells": list(damaged),
        "result_weight": result_weight,
        "peak_weight": peak,
        "prefix_sealed_anchor_preserved": prefix_anchor_preserved,
        "prefix_protected_m_preserved": prefix_m_preserved,
        "strict_old_v_repair": strict,
        "closed_target": closed,
    }
    return SupplierRouteReplay(
        binding.binding_id, binding.supplier_kind, binding.supplier_id,
        binding.cut_id, binding.contract_id, outcome, failure, stages,
        cooutput_ids, surviving_cooutput_ids, entrance_cooutput_fate,
        entrance_failure_reason,
        values["prefix_state_key_id"], final, repaired, damaged,
        result_weight, peak, prefix_anchor_preserved, prefix_m_preserved,
        strict, closed,
        stable_digest({"schema": "plan23_supplier_route_replay_v1",
                       **values}),
    )


def _run(
    cut_atlas: object, contract_atlas: object, existing_ingress: object,
    synthesis: object, foundation: ContextFoundation, *,
    maximum_attempts: int,
) -> SupplierRouteCampaign:
    _require(type(maximum_attempts) is int
             and 0 <= maximum_attempts <= MAX_SUPPLIER_ROUTE_ATTEMPTS,
             "supplier-route attempt cap is outside Plan 23")
    bindings = _supplier_bindings(
        cut_atlas, contract_atlas, existing_ingress, synthesis,
    )
    supplier_arm_pairs: dict[tuple[str, str, str], set[str]] = defaultdict(set)
    for row in bindings:
        supplier_arm_pairs[(
            row.supplier_kind, row.supplier_id, row.cut_id,
        )].add(row.contract_id)
    _require(
        len(supplier_arm_pairs) <= MAX_SOURCE_READY_SUPPLIER_ARM_PAIRS,
        "source-ready supplier/arm pair ceiling exceeded before route replay",
    )
    _require(
        all(len(contract_ids) <= 16
            for contract_ids in supplier_arm_pairs.values()),
        "supplier/arm pair exceeds the sixteen declared continuations",
    )
    schedule = stable_digest([row.to_data() for row in bindings])
    cuts = {str(getattr(row, "cut_id")): row
            for row in getattr(cut_atlas, "cuts")}
    contracts = {str(getattr(row, "contract_id")): row
                 for row in getattr(contract_atlas, "contracts")}
    replays = []
    cursor = None
    for ordinal, binding in enumerate(bindings):
        if ordinal >= maximum_attempts:
            cursor = SupplierRouteCursor.create(
                schedule, ordinal, binding.binding_id,
                [row.binding_id for row in replays],
                [(row.binding_id, row.replay_id) for row in replays],
                maximum_attempts,
            )
            break
        replays.append(_replay(
            binding, cuts[binding.cut_id], contracts[binding.contract_id],
            foundation,
        ))
    replay_tuple = tuple(sorted(replays, key=lambda row: row.binding_id))
    cut_id = str(getattr(cut_atlas, "atlas_id"))
    contract_id = str(getattr(contract_atlas, "atlas_id"))
    ingress_id = str(getattr(existing_ingress, "atlas_id"))
    synthesis_id = str(getattr(synthesis, "result_id"))
    upstream_complete = bool(getattr(synthesis, "complete"))
    payload = {
        "schema": "plan23_supplier_route_campaign_v1",
        "cut_atlas_id": cut_id,
        "contract_atlas_id": contract_id,
        "existing_ingress_atlas_id": ingress_id,
        "synthesis_result_id": synthesis_id,
        "binding_ids": [row.binding_id for row in bindings],
        "replay_ids": [row.replay_id for row in replay_tuple],
        "cursor": None if cursor is None else cursor.to_data(),
        "upstream_synthesis_complete": upstream_complete,
    }
    return SupplierRouteCampaign(
        cut_id, contract_id, ingress_id, synthesis_id, bindings,
        replay_tuple, cursor, upstream_complete, stable_digest(payload),
    )


def compile_supplier_routes(
    cut_atlas: object | None = None, contract_atlas: object | None = None,
    existing_ingress: object | None = None, synthesis: object | None = None,
    foundation: ContextFoundation | None = None, *,
    maximum_attempts: int = MAX_SUPPLIER_ROUTE_ATTEMPTS,
    resume_cursor: SupplierRouteCursor | None = None,
) -> SupplierRouteCampaign:
    """Replay every source-ready supplier through its fixed hole contract."""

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
    if existing_ingress is None:
        from u3_plan23_ingress import compile_existing_ingress

        existing_ingress = compile_existing_ingress(
            cut_atlas, contract_atlas, foundation,
        )
    if synthesis is None:
        from u3_plan23_synthesis import compile_synthesis_shell

        synthesis = compile_synthesis_shell(
            cut_atlas, contract_atlas,
        )
    if resume_cursor is not None:
        _require(type(resume_cursor) is SupplierRouteCursor,
                 "route resume object has the wrong type")
        old = _run(
            cut_atlas, contract_atlas, existing_ingress, synthesis, foundation,
            maximum_attempts=resume_cursor.maximum_attempts,
        )
        _require(old.cursor == resume_cursor,
                 "route cursor does not replay its exact prefix")
        _require(maximum_attempts >= resume_cursor.maximum_attempts,
                 "route resume cap cannot retreat")
    return _run(
        cut_atlas, contract_atlas, existing_ingress, synthesis, foundation,
        maximum_attempts=maximum_attempts,
    )


def supplier_route_report(*, include_rows: bool = False) -> dict[str, object]:
    return compile_supplier_routes().to_data(include_rows=include_rows)


__all__ = [
    "MAX_PEAK_WEIGHT", "MAX_SOURCE_READY_SUPPLIER_ARM_PAIRS",
    "MAX_SUPPLIER_ROUTE_ATTEMPTS", "ConnectorJoin",
    "GaugeNormalization", "Plan23SearchError", "RouteStage",
    "SupplierBinding", "SupplierRouteCampaign", "SupplierRouteCursor",
    "SupplierRouteReplay", "compile_supplier_routes",
    "supplier_route_report",
]
