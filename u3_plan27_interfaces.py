#!/usr/bin/env python3
"""Exact 15-demand interfaces, 75-selector lift, and service port postings."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Iterable, Sequence

from plan17_records import TermWitness, term_sum
from plan27_fixture_data import (
    EXPECTED_EXACT_DEMAND_COUNT,
    EXPECTED_SELECTOR_LIFT_COUNT,
    EXPECTED_SELECTOR_STRATA_PER_DEMAND,
    EXPECTED_SERVICE_COUNT,
    MAX_PREFIX_PEAK_WEIGHT,
)
from plan27_records import (
    DemandInterface,
    DemandInterfaceAtlas,
    ExactPortPostings,
    ExactSideSignature,
    Plan27Handoff,
    SelectorStratumLift,
    SupplierPort,
    canonical_witnesses,
    valid_id,
)
from u3_anchor import fixed_anchor


class Plan27InterfaceError(ValueError):
    """A demand, selector population, or exact service posting is incomplete."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan27InterfaceError(message)


def _identifier(row: object, *names: str) -> str:
    for name in names:
        value = getattr(row, name, None)
        if valid_id(value):
            return str(value)
    raise Plan27InterfaceError(f"{type(row).__name__} has no stable identity")


def _operation(row: object) -> object:
    return getattr(row, "operation", row)


def _terms(row: object, name: str) -> tuple[TermWitness, ...]:
    values = tuple(getattr(_operation(row), name, ()))
    _require(all(type(value) is TermWitness for value in values) and values,
             f"{name} lost its complete TermWitness side")
    return canonical_witnesses(values)


def _consume(
    available: Sequence[TermWitness], required: Sequence[TermWitness],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    pending = list(available)
    missing = []
    for wanted in required:
        index = next((ordinal for ordinal, row in enumerate(pending)
                      if row == wanted), None)
        if index is None:
            missing.append(wanted)
        else:
            pending.pop(index)
    return canonical_witnesses(pending), canonical_witnesses(missing)


def compile_exact_postings(
    services: Iterable[object], source_terms: Sequence[TermWitness],
) -> ExactPortPostings:
    """Build literal required/produced postings with physical port ordinals."""

    rows = tuple(sorted(tuple(services), key=lambda row: _identifier(
        row, "service_id",
    )))
    service_ids = tuple(_identifier(row, "service_id") for row in rows)
    _require(len(service_ids) == len(set(service_ids)),
             "service posting input repeats a service identity")
    source_counter = Counter(canonical_witnesses(source_terms))
    ports = []
    signatures = []
    required_index: dict[str, list[str]] = defaultdict(list)
    produced_index: dict[str, list[str]] = defaultdict(list)
    source_applicable = []
    for service, service_id in zip(rows, service_ids, strict=True):
        operation = _operation(service)
        operation_id = _identifier(operation, "operation_id", "relation_id")
        required = _terms(operation, "required_terms")
        produced = _terms(operation, "produced_terms")
        _require(term_sum(required) == term_sum(produced),
                 "service posting input is not an exact 729-cell equality")
        signatures.append(ExactSideSignature.create(
            service_id=service_id, operation_id=operation_id,
            required=required, produced=produced,
        ))
        if not (Counter(required) - source_counter):
            source_applicable.append(service_id)
        for side, terms, posting in (
            ("required", required, required_index),
            ("produced", produced, produced_index),
        ):
            multiplicities = Counter(terms)
            ordinals: Counter[TermWitness] = Counter()
            for witness in terms:
                ordinal = ordinals[witness]
                ordinals[witness] += 1
                port = SupplierPort.create(
                    service_id=service_id, operation_id=operation_id,
                    side=side, witness=witness, port_ordinal=ordinal,
                    side_multiplicity=multiplicities[witness],
                )
                ports.append(port)
                posting[witness.term_sha256].append(port.port_id)
    port_rows = tuple(sorted(
        ports,
        key=lambda row: (
            row.service_id, row.side, row.witness.term_sha256,
            row.port_ordinal,
        ),
    ))
    signature_rows = tuple(sorted(signatures, key=lambda row: row.service_id))
    return ExactPortPostings.create(
        service_ids=service_ids,
        ports=port_rows,
        side_signatures=signature_rows,
        required_postings=tuple(
            (key, tuple(sorted(values)))
            for key, values in sorted(required_index.items())
        ),
        produced_postings=tuple(
            (key, tuple(sorted(values)))
            for key, values in sorted(produced_index.items())
        ),
        source_applicable_service_ids=tuple(sorted(source_applicable)),
    )


def _source_frontier(analysis: object) -> tuple[object, ...]:
    matches = tuple(
        tuple(rows) for name, rows
        in tuple(getattr(analysis, "frontiers_by_layer", ()))
        if name == "source_demand"
    )
    _require(len(matches) == 1 and len(matches[0]) == EXPECTED_SELECTOR_LIFT_COUNT,
             "analysis lost the complete 75-row source-demand frontier")
    return matches[0]


def _selector_service_ids(
    residual: object, *, coverage: object, connectors: object,
    all_service_ids: tuple[str, ...],
) -> tuple[str, ...]:
    scope = str(getattr(residual, "scope"))
    failure = str(getattr(residual, "first_failure"))
    static = {
        str(reason): tuple(ids) for reason, ids in tuple(getattr(
            connectors, "static_excluded_service_ids_by_reason", (),
        ))
    }
    dynamic = {
        str(reason): tuple(ids) for reason, ids in tuple(getattr(
            coverage, "dynamic_excluded_service_ids_by_reason", (),
        ))
    }
    join_ids = set(tuple(getattr(coverage, "join_ids", ())))
    joins = tuple(getattr(connectors, "joins", ()))
    ready = {
        str(getattr(row, "connector_service_id"))
        for row in joins
        if getattr(row, "join_id", None) in join_ids
        and getattr(row, "connector_service_id", None) is not None
    }
    if scope == "identity":
        return ()
    if scope == "static_service_class":
        return tuple(sorted(static.get(failure, ())))
    if scope == "dynamic_service_class":
        return tuple(sorted(dynamic.get(failure, ())))
    if scope == "default_service_class":
        excluded = {
            identifier for values in (*static.values(), *dynamic.values())
            for identifier in values
        } | ready
        return tuple(row for row in all_service_ids if row not in excluded)
    raise Plan27InterfaceError(f"unknown selector scope {scope!r}")


def _compile_selector_lifts(
    handoff: Plan27Handoff,
) -> tuple[SelectorStratumLift, ...]:
    connectors = handoff.connectors
    demands = {
        str(getattr(row, "relation_id")): row
        for row in tuple(getattr(connectors, "demands", ()))
    }
    coverages = {
        str(getattr(row, "relation_id")): row
        for row in tuple(getattr(connectors, "coverage", ()))
    }
    frontier = _source_frontier(handoff.analysis)
    rows = []
    for residual in frontier:
        relation_id = str(getattr(residual, "relation_id"))
        _require(relation_id in demands and relation_id in coverages,
                 "selector residual does not name a live demand/coverage")
        demand = demands[relation_id]
        demand_id = _identifier(demand, "demand_id")
        service_ids = _selector_service_ids(
            residual, coverage=coverages[relation_id], connectors=connectors,
            all_service_ids=handoff.service_ids,
        )
        logical_count = int(getattr(residual, "service_count"))
        _require(
            logical_count == (1 if getattr(residual, "scope") == "identity"
                              else len(service_ids)),
            "selector's compressed count disagrees with its exact service IDs",
        )
        missing_ids = tuple(sorted(row.term_sha256 for row in tuple(getattr(
            demand, "missing_companions", (),
        ))))
        cooutput_ids = tuple(sorted(row.term_sha256 for row in tuple(getattr(
            demand, "cooutputs", (),
        ))))
        _require(
            tuple(sorted(getattr(residual, "missing_companion_ids", ())))
            == missing_ids
            and tuple(sorted(getattr(residual, "cooutput_ids", ())))
            == cooutput_ids
            and getattr(residual, "demand_id", None) == demand_id,
            "selector residual changed its exact companion/cooutput demand",
        )
        rows.append(SelectorStratumLift.create(
            relation_id=relation_id, demand_id=demand_id,
            residual_id=_identifier(residual, "residual_id"),
            scope=str(getattr(residual, "scope")),
            first_failure=str(getattr(residual, "first_failure")),
            logical_count=logical_count, service_ids=service_ids,
            service_selector=tuple(getattr(residual, "service_selector", ())),
            missing_companion_ids=missing_ids, cooutput_ids=cooutput_ids,
            residual=residual,
        ))
    result = tuple(sorted(rows, key=lambda row: (row.demand_id, row.lift_id)))
    _require(
        len(result) == EXPECTED_SELECTOR_LIFT_COUNT
        and all(sum(row.demand_id == demand_id for row in result)
                == EXPECTED_SELECTOR_STRATA_PER_DEMAND
                for demand_id in handoff.demand_ids),
        "selector compilation is not a 75-to-15 incidence map",
    )
    for demand_id in handoff.demand_ids:
        fibre = tuple(row for row in result if row.demand_id == demand_id)
        service_sets = [set(row.service_ids) for row in fibre
                        if row.scope != "identity"]
        _require(
            sum(row.logical_count for row in fibre) == EXPECTED_SERVICE_COUNT + 1
            and set.union(*service_sets) == set(handoff.service_ids)
            and sum(len(row) for row in service_sets)
            == EXPECTED_SERVICE_COUNT,
            "one demand's five selectors overlap or omit a service row",
        )
    return result


def _r2(handoff: Plan27Handoff) -> TermWitness:
    operation = getattr(handoff.plan26_handoff, "collapsed_operation")
    required = list(_terms(operation, "required_terms"))
    target = handoff.target_witness
    index = next((ordinal for ordinal, row in enumerate(required)
                  if row == target), None)
    _require(index is not None and len(required) == 2,
             "collapsed K4 lost its exact target-plus-R2 side")
    required.pop(index)
    return required[0]


def compile_demand_interfaces(handoff: Plan27Handoff) -> DemandInterfaceAtlas:
    """Compile the exact 15 interfaces and their complete selector lift."""

    _require(type(handoff) is Plan27Handoff,
             "demand compiler requires the checked Plan-27 handoff")
    lifts = _compile_selector_lifts(handoff)
    relation_by_id = {
        _identifier(row, "relation_id"): row
        for row in tuple(getattr(handoff.shell, "exact_toward_target", ()))
    }
    demand_by_relation = {
        str(getattr(row, "relation_id")): row
        for row in tuple(getattr(handoff.connectors, "demands", ()))
    }
    source_bindings = handoff.source_bindings
    source_terms = handoff.source_terms
    target = handoff.target_witness
    r2 = _r2(handoff)
    anchor_columns = set(fixed_anchor().indices)
    anchor_ids = tuple(sorted({
        row.witness.term_sha256 for row in source_bindings
        if row.witness.column in anchor_columns
    }))
    interfaces = []
    for relation_id in handoff.exact_relation_ids:
        relation = relation_by_id[relation_id]
        demand = demand_by_relation[relation_id]
        required = _terms(relation, "required_terms")
        produced = _terms(relation, "produced_terms")
        remaining, missing = _consume(source_terms, required)
        del remaining
        demand_missing = canonical_witnesses(getattr(
            demand, "missing_companions", (),
        ))
        demand_cooutputs = canonical_witnesses(getattr(
            demand, "cooutputs", (),
        ))
        relation_bindings = tuple(getattr(relation, "source_present", ()))
        _require(
            required == canonical_witnesses(getattr(
                demand, "required_terms", (),
            ))
            and produced == canonical_witnesses(getattr(
                demand, "produced_terms", (),
            ))
            and missing == demand_missing
            and Counter(row.witness for row in relation_bindings)
            + Counter(missing) == Counter(required),
            "Plan-26 relation/demand/source split changed during lifting",
        )
        fibre = tuple(row for row in lifts if row.relation_id == relation_id)
        interfaces.append(DemandInterface.create(
            relation_id=relation_id,
            demand_id=_identifier(demand, "demand_id"), relation=relation,
            target_witness=target, r2_witness=r2,
            required_terms=required, produced_terms=produced,
            source_bindings=relation_bindings,
            missing_companions=missing, cooutputs=demand_cooutputs,
            selector_lift_ids=tuple(sorted(row.lift_id for row in fibre)),
            protected_m_witness_id=handoff.plan26_handoff.protected_m_witness.term_sha256,
            protected_source_occurrence_id=str(getattr(
                handoff.plan26_handoff, "protected_source_occurrence_id",
            )),
            sealed_anchor_witness_ids=anchor_ids,
            peak_ceiling=MAX_PREFIX_PEAK_WEIGHT,
        ))
    interface_rows = tuple(sorted(interfaces, key=lambda row: row.demand_id))
    _require(len(interface_rows) == EXPECTED_EXACT_DEMAND_COUNT,
             "demand lifting did not produce 15 interfaces")
    postings = compile_exact_postings(handoff.services, source_terms)
    _require(len(postings.service_ids) == EXPECTED_SERVICE_COUNT,
             "exact postings lost an inherited service")
    return DemandInterfaceAtlas.create(
        handoff_id=handoff.handoff_id, interfaces=interface_rows,
        selector_lifts=lifts, postings=postings,
        source_terms=source_terms, services=handoff.services, complete=True,
    )


compile_interfaces = compile_demand_interfaces


__all__ = [
    "Plan27InterfaceError", "compile_demand_interfaces",
    "compile_exact_postings", "compile_interfaces",
]
