#!/usr/bin/env python3
"""Independent semantic checker for the bounded Plan-27 campaign.

The checker rebuilds literal interfaces and target-rooted joins from raw
operations.  It does not consume producer posting maps, relevance labels,
success booleans, residual strata, or the final decision as authorities.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Sequence as RuntimeSequence
from dataclasses import dataclass
from itertools import groupby, permutations, product
import hashlib
import json
import sqlite3
import zlib
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness, term_sum
from u3_anchor import fixed_anchor
from plan27_fixture_data import (
    EXPECTED_EXACT_DEMAND_COUNT,
    EXPECTED_FIRST_STAGE_SEAM_PAIR_COUNT,
    EXPECTED_FIRST_STAGE_VARIANT_COUNT,
    EXPECTED_ONE_SERVICE_LOGICAL_ROWS,
    EXPECTED_SELECTOR_LIFT_COUNT,
    EXPECTED_SERVICE_COUNT,
    PLAN26_POPULATIONS,
    PLAN26_RECOMMENDATION,
    RAW_TWO_SERVICE_LOGICAL_ROWS,
)
from u3_branch import stable_digest
from u3_plan27_spool import (
    SQLiteRowView, SQLiteSpool,
)


class Plan27CheckError(ValueError):
    """An independently rebuilt Plan-27 fact disagrees with the producer."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan27CheckError(message)


def _finalize_checker_tables(
    connection: sqlite3.Connection,
    specifications: Mapping[
        str, tuple[Sequence[Sequence[str]], Sequence[Sequence[str]]]
    ],
) -> tuple[int, ...]:
    """Index phase-local TEMP tables and prove their populations stable."""

    counts = tuple(int(connection.execute(
        f"SELECT count(*) FROM {table}"
    ).fetchone()[0]) for table in specifications)
    try:
        for table, (unique_groups, lookup_groups) in specifications.items():
            for kind, groups in (("unique", unique_groups),
                                 ("lookup", lookup_groups)):
                for ordinal, columns in enumerate(groups):
                    column_sql = ",".join(columns)
                    unique = "UNIQUE " if kind == "unique" else ""
                    connection.execute(
                        f"CREATE {unique}INDEX temp."
                        f"checker_tmp_{table}_{kind}_{ordinal} "
                        f"ON {table}({column_sql})"
                    )
        connection.commit()
    except sqlite3.IntegrityError as error:
        raise Plan27CheckError(
            "checker phase-local table violates an exact uniqueness gate"
        ) from error
    after = tuple(int(connection.execute(
        f"SELECT count(*) FROM {table}"
    ).fetchone()[0]) for table in specifications)
    _require(after == counts,
             "checker phase-local population changed during indexing")
    return after


def _field(value: object, name: str, default: object = None) -> object:
    if isinstance(value, Mapping):
        return value.get(name, default)
    return getattr(value, name, default)


def _rows(value: object, *names: str) -> Sequence[object]:
    for name in names:
        result = _field(value, name)
        if (isinstance(result, RuntimeSequence)
                and not isinstance(result, (str, bytes, bytearray))):
            return result
    return ()


def _children(
    rows: Sequence[object], parent_id: str, *parent_names: str,
) -> Sequence[object]:
    """Return one exact parent fibre without materializing a spooled atlas."""

    parent_iterator = getattr(rows, "iter_parent", None)
    if callable(parent_iterator):
        return tuple(parent_iterator(parent_id))
    if isinstance(rows, SQLiteRowView):
        _require(rows.limit is None,
                 "complete checker cannot parent-filter a limited row view")
        predicate = "parent_id=?"
        parameters: tuple[object, ...] = (parent_id,)
        if rows.where_sql:
            predicate = f"({rows.where_sql}) AND parent_id=?"
            parameters = (*rows.where_parameters, parent_id)
        return SQLiteRowView(
            rows.path, rows.table, rows.decoder,
            where_sql=predicate, where_parameters=parameters,
        )
    names = parent_names or ("parent_id",)
    return tuple(row for row in rows if any(
        str(_field(row, name, "")) == parent_id for name in names
    ))


def _get_by_id(
    rows: Sequence[object], row_id: str, *identity_names: str,
) -> object:
    getter = getattr(rows, "get_by_id", None)
    if callable(getter):
        try:
            return getter(row_id)
        except KeyError as error:
            raise Plan27CheckError(f"unknown streamed row identity {row_id}") \
                from error
    for row in rows:
        if _identifier(row, *identity_names) == row_id:
            return row
    raise Plan27CheckError(f"unknown row identity {row_id}")


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _identifier(value: object, *names: str) -> str:
    for name in names:
        result = _field(value, name)
        if _valid_id(result):
            return str(result)
    raise Plan27CheckError(
        f"{type(value).__name__} has no exact identity in {names}"
    )


def _packed_identifier(identifier: str) -> sqlite3.Binary:
    _require(_valid_id(identifier), "checker cannot compact an invalid identity")
    return sqlite3.Binary(bytes.fromhex(identifier))


def _identifier_list_digest(
    identifiers: Iterable[str],
) -> tuple[int, str]:
    digest = hashlib.sha256(b"[")
    count = 0
    previous: str | None = None
    for identifier in identifiers:
        _require(previous is None or previous < identifier,
                 "checker frontier identities are not sorted and unique")
        if count:
            digest.update(b",")
        digest.update(json.dumps(
            identifier, sort_keys=True, separators=(",", ":"),
            ensure_ascii=True,
        ).encode("ascii"))
        previous = identifier
        count += 1
    digest.update(b"]")
    return count, digest.hexdigest()


def _operation(value: object) -> object:
    result = value
    seen = set()
    while id(result) not in seen:
        seen.add(id(result))
        nested = _field(result, "operation", result)
        if nested is result:
            break
        result = nested
    return result


def _terms(
    value: object, name: str, *, allow_empty: bool = False,
) -> tuple[TermWitness, ...]:
    result = tuple(_field(_operation(value), name, ()))
    _require(
        (allow_empty or bool(result))
        and all(type(row) is TermWitness for row in result),
        f"{name} lost complete TermWitness values",
    )
    return tuple(sorted(result, key=lambda row: (
        row.term_key, row.term_sha256,
    )))


def _counter(rows: Iterable[TermWitness]) -> Counter[TermWitness]:
    return Counter(rows)


def _counter_ids(rows: Iterable[TermWitness]) -> tuple[tuple[str, int], ...]:
    return tuple(sorted(Counter(row.term_sha256 for row in rows).items()))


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
    key = lambda row: (row.term_key, row.term_sha256)
    return tuple(sorted(pending, key=key)), tuple(sorted(missing, key=key))


def _base_handoff(handoff: object) -> object:
    return _field(handoff, "plan26_handoff", handoff)


def _services(handoff: object, interfaces: object) -> tuple[object, ...]:
    for value in (interfaces, handoff, _base_handoff(handoff)):
        rows = _rows(value, "services")
        if rows:
            result = tuple(sorted(rows, key=lambda row: _identifier(
                row, "service_id",
            )))
            _require(len({_identifier(row, "service_id") for row in result})
                     == len(result), "raw service shelf repeats an identity")
            return result
    raise Plan27CheckError("raw handoff has no inherited service shelf")


def _source_terms(handoff: object, interfaces: object) -> tuple[TermWitness, ...]:
    for value in (interfaces, handoff, _base_handoff(handoff)):
        rows = _rows(value, "source_terms")
        if rows:
            _require(all(type(row) is TermWitness for row in rows),
                     "interface source contains a non-witness")
            return tuple(sorted(rows, key=lambda row: (
                row.term_key, row.term_sha256,
            )))
    base = _base_handoff(handoff)
    bindings = _rows(base, "source_owner_bindings")
    _require(bindings, "raw handoff has no source occurrence bindings")
    return tuple(sorted((row.witness for row in bindings), key=lambda row: (
        row.term_key, row.term_sha256,
    )))


def _target(handoff: object) -> TermWitness:
    value = _field(_base_handoff(handoff), "target_witness")
    _require(type(value) is TermWitness, "raw handoff lost literal d602")
    return value


def _r2(handoff: object) -> TermWitness:
    base = _base_handoff(handoff)
    target = _target(handoff)
    required = list(_terms(_field(base, "collapsed_operation"), "required_terms"))
    matches = [index for index, row in enumerate(required) if row == target]
    _require(len(required) == 2 and len(matches) == 1,
             "raw collapsed K4 lost literal target plus R2")
    required.pop(matches[0])
    return required[0]


def _relations(handoff: object) -> tuple[object, ...]:
    shell = _field(handoff, "shell")
    rows = _rows(shell, "exact_toward_target")
    _require(len(rows) == EXPECTED_EXACT_DEMAND_COUNT,
             "raw shell no longer contains 15 target relations")
    return tuple(sorted(rows, key=lambda row: _identifier(
        row, "relation_id", "candidate_id",
    )))


def _selector_expectation(
    handoff: object, relation_id: str, all_service_ids: tuple[str, ...],
) -> dict[tuple[str, str], tuple[str, ...]]:
    connectors = _field(handoff, "connectors")
    coverage = next((row for row in _rows(connectors, "coverage")
                     if str(_field(row, "relation_id")) == relation_id), None)
    _require(coverage is not None, "raw connector atlas lost demand coverage")
    static = {
        str(reason): tuple(ids) for reason, ids in _rows(
            connectors, "static_excluded_service_ids_by_reason",
        )
    }
    dynamic = {
        str(reason): tuple(ids) for reason, ids in _rows(
            coverage, "dynamic_excluded_service_ids_by_reason",
        )
    }
    ready = {
        str(_field(row, "connector_service_id"))
        for row in _rows(connectors, "joins")
        if str(_field(row, "relation_id")) == relation_id
        and _field(row, "connector_service_id") is not None
    }
    excluded = {
        identifier for values in (*static.values(), *dynamic.values())
        for identifier in values
    } | ready
    result = {
        ("identity", "identity:" + str(_field(
            coverage, "identity_disposition",
        ))): (),
        **{("static_service_class", reason): tuple(sorted(ids))
           for reason, ids in static.items()},
        **{("dynamic_service_class", reason): tuple(sorted(ids))
           for reason, ids in dynamic.items()},
        (("default_service_class", str(_field(
            coverage, "default_exclusion_reason",
        )))): tuple(row for row in all_service_ids if row not in excluded),
    }
    _require(
        len(result) == 5
        and 1 + sum(len(ids) for ids in result.values())
        == EXPECTED_SERVICE_COUNT + 1,
        "raw Plan-26 coverage is not one five-stratum selector fibre",
    )
    return result


@dataclass(frozen=True, slots=True)
class _ServiceSummary:
    service_id: str
    operation_id: str
    service: object
    required: tuple[TermWitness, ...]
    produced: tuple[TermWitness, ...]
    required_counter: Counter[TermWitness]
    produced_counter: Counter[TermWitness]
    required_ids: frozenset[str]
    produced_ids: frozenset[str]


def _service_summaries(
    services: Sequence[object],
) -> tuple[_ServiceSummary, ...]:
    result = []
    for service in services:
        operation = _operation(service)
        service_id = _identifier(service, "service_id")
        operation_id = _identifier(operation, "operation_id", "relation_id")
        required = _terms(operation, "required_terms")
        produced = _terms(operation, "produced_terms")
        _require(term_sum(required) == term_sum(produced),
                 "raw service is not exact in 729 coordinates")
        result.append(_ServiceSummary(
            service_id, operation_id, service, required, produced,
            Counter(required), Counter(produced),
            frozenset(row.term_sha256 for row in required),
            frozenset(row.term_sha256 for row in produced),
        ))
    return tuple(result)


def _check_interfaces(
    handoff: object, interfaces: object,
) -> tuple[dict[str, object], tuple[_ServiceSummary, ...]]:
    services = _services(handoff, interfaces)
    summaries = _service_summaries(services)
    service_ids = tuple(row.service_id for row in summaries)
    _require(len(service_ids) == EXPECTED_SERVICE_COUNT,
             "raw service count changed")
    source = _source_terms(handoff, interfaces)
    target = _target(handoff)
    r2 = _r2(handoff)
    producer_interfaces = _rows(interfaces, "interfaces")
    producer_by_relation = {
        str(_field(row, "relation_id")): row for row in producer_interfaces
    }
    lifts = _rows(interfaces, "selector_lifts")
    _require(
        len(producer_by_relation) == EXPECTED_EXACT_DEMAND_COUNT
        and len(lifts) == EXPECTED_SELECTOR_LIFT_COUNT,
        "producer changed the 15-demand/75-selector population",
    )
    demand_ids = set()
    selector_rows = 0
    for relation in _relations(handoff):
        relation_id = _identifier(relation, "relation_id", "candidate_id")
        interface = producer_by_relation.get(relation_id)
        _require(interface is not None,
                 "producer omitted one raw target relation interface")
        required = _terms(relation, "required_terms")
        produced = _terms(relation, "produced_terms")
        _unused, missing = _consume(source, required)
        cooutputs = tuple(row for row in produced if row != target)
        _require(
            term_sum(required) == term_sum(produced)
            and sum(row == target for row in produced) == 1
            and not any(row == target for row in required)
            and tuple(_field(interface, "required_terms", ())) == required
            and tuple(_field(interface, "produced_terms", ())) == produced
            and tuple(_field(interface, "missing_companions", ())) == missing
            and Counter(_field(interface, "cooutputs", ())) == Counter(cooutputs)
            and _field(interface, "target_witness") == target
            and _field(interface, "r2_witness") == r2,
            "producer demand interface differs from raw literal sides",
        )
        demand_id = str(_field(interface, "demand_id"))
        _require(_valid_id(demand_id) and demand_id not in demand_ids,
                 "producer demand IDs are missing or duplicated")
        demand_ids.add(demand_id)
        expected = _selector_expectation(handoff, relation_id, service_ids)
        actual_rows = tuple(row for row in lifts
                            if str(_field(row, "relation_id")) == relation_id)
        actual = {
            (str(_field(row, "scope")), str(_field(row, "first_failure"))):
            tuple(_field(row, "service_ids", ()))
            for row in actual_rows
        }
        _require(
            len(actual_rows) == 5 and actual == expected
            and all(str(_field(row, "demand_id")) == demand_id
                    for row in actual_rows)
            and sum(int(_field(row, "logical_count", -1))
                    for row in actual_rows) == EXPECTED_SERVICE_COUNT + 1,
            "producer selector lift differs from raw Plan-26 partition",
        )
        selector_rows += len(actual_rows)

    postings = _field(interfaces, "postings")
    actual_ports = _rows(postings, "ports")
    expected_ports = set()
    expected_required: dict[str, set[tuple[object, ...]]] = defaultdict(set)
    expected_produced: dict[str, set[tuple[object, ...]]] = defaultdict(set)
    source_counter = Counter(source)
    expected_source_ready = []
    for summary in summaries:
        if not (summary.required_counter - source_counter):
            expected_source_ready.append(summary.service_id)
        for side, terms, index in (
            ("required", summary.required, expected_required),
            ("produced", summary.produced, expected_produced),
        ):
            multiplicity = Counter(terms)
            ordinals: Counter[TermWitness] = Counter()
            for witness in terms:
                ordinal = ordinals[witness]
                ordinals[witness] += 1
                key = (
                    summary.service_id, summary.operation_id, side,
                    witness.term_sha256, ordinal, multiplicity[witness],
                )
                expected_ports.add(key)
                index[witness.term_sha256].add(key)
    actual_by_id = {}
    actual_semantic = set()
    for port in actual_ports:
        key = (
            str(_field(port, "service_id")),
            str(_field(port, "operation_id")), str(_field(port, "side")),
            _field(port, "witness").term_sha256,
            int(_field(port, "port_ordinal")),
            int(_field(port, "side_multiplicity")),
        )
        actual_semantic.add(key)
        actual_by_id[str(_field(port, "port_id"))] = key
    _require(actual_semantic == expected_ports
             and len(actual_ports) == len(expected_ports),
             "producer literal port postings omit or alter a physical port")
    for name, expected in (
        ("required_postings", expected_required),
        ("produced_postings", expected_produced),
    ):
        supplied = dict(_field(postings, name, ()))
        rebuilt = {
            witness_id: {actual_by_id[identifier]
                         for identifier in supplied.get(witness_id, ())}
            for witness_id in expected
        }
        _require(rebuilt == {key: set(value) for key, value in expected.items()}
                 and set(supplied) == set(expected),
                 f"producer {name} differs from raw exact-side scan")
    _require(tuple(_field(
        postings, "source_applicable_service_ids", (),
    )) == tuple(sorted(expected_source_ready)),
             "source-applicable posting class was not rebuilt exactly")
    return ({
        "demand_count": len(demand_ids),
        "selector_lift_count": selector_rows,
        "service_count": len(summaries),
        "port_count": len(expected_ports),
        "source_applicable_service_count": len(expected_source_ready),
    }, summaries)


@dataclass(frozen=True, slots=True)
class _RawRoot:
    relation_id: str
    demand_id: str
    service_id: str
    cancellations: tuple[tuple[str, str, int], ...]
    external_required: tuple[TermWitness, ...]
    external_produced: tuple[TermWitness, ...]
    target_multiplicity: int
    target_from_g: bool

    @property
    def key(self) -> tuple[object, ...]:
        return (
            self.relation_id, self.service_id, self.cancellations,
            _counter_ids(self.external_required),
            _counter_ids(self.external_produced), self.target_multiplicity,
            self.target_from_g,
        )


def _raw_roots(
    handoff: object, interfaces: object,
    summaries: Sequence[_ServiceSummary],
) -> tuple[_RawRoot, ...]:
    target = _target(handoff)
    interface_by_relation = {
        str(_field(row, "relation_id")): row
        for row in _rows(interfaces, "interfaces")
    }
    roots = []
    for relation in _relations(handoff):
        relation_id = _identifier(relation, "relation_id")
        demand_id = str(_field(interface_by_relation[relation_id], "demand_id"))
        gr = Counter(_terms(relation, "required_terms"))
        gp = Counter(_terms(relation, "produced_terms"))
        for summary in summaries:
            axes = []
            for direction, common in (
                ("G_to_C", gp & summary.required_counter),
                ("C_to_G", summary.produced_counter & gr),
            ):
                for witness, maximum in sorted(
                    common.items(), key=lambda row: row[0].term_sha256,
                ):
                    axes.append((direction, witness, maximum))
            if not axes:
                continue
            for counts in product(*(range(maximum + 1)
                                    for _direction, _witness, maximum in axes)):
                if not any(counts):
                    continue
                g_to_c: Counter[TermWitness] = Counter()
                c_to_g: Counter[TermWitness] = Counter()
                cancellation = []
                for (direction, witness, _maximum), count in zip(
                    axes, counts, strict=True,
                ):
                    if count:
                        (g_to_c if direction == "G_to_C" else c_to_g)[witness] \
                            = count
                        cancellation.append((direction, witness.term_sha256,
                                             count))
                required = (gr - c_to_g) + (
                    summary.required_counter - g_to_c
                )
                produced = (gp - g_to_c) + (
                    summary.produced_counter - c_to_g
                )
                required_terms = tuple(sorted((
                    witness for witness, count in required.items()
                    for _ordinal in range(count)
                ), key=lambda row: (row.term_key, row.term_sha256)))
                produced_terms = tuple(sorted((
                    witness for witness, count in produced.items()
                    for _ordinal in range(count)
                ), key=lambda row: (row.term_key, row.term_sha256)))
                target_from_g = bool(
                    (gp - g_to_c)[target] == 1
                    and produced[target] == 1
                )
                roots.append(_RawRoot(
                    relation_id, demand_id, summary.service_id,
                    tuple(sorted(cancellation)), required_terms, produced_terms,
                    produced[target], target_from_g,
                ))
    return tuple(roots)


def _producer_root_key(root: object) -> tuple[object, ...]:
    slots = _rows(root, "slots")
    roles = {str(_field(row, "slot_id")): str(_field(row, "role"))
             for row in slots}
    counts: Counter[tuple[str, str]] = Counter()
    for edge in _rows(root, "cancellation_edges"):
        producer = _field(edge, "producer")
        consumer = _field(edge, "consumer")
        direction = (
            "G_to_C" if roles[str(_field(producer, "slot_id"))] == "G"
            else "C_to_G"
        )
        counts[(direction, _field(producer, "witness").term_sha256)] += 1
    cancellation = tuple(sorted((direction, witness, count)
                                for (direction, witness), count in counts.items()))
    return (
        str(_field(root, "relation_id")), str(_field(root, "first_service_id")),
        cancellation,
        _counter_ids(_field(root, "external_required_terms", ())),
        _counter_ids(_field(root, "external_produced_terms", ())),
        int(_field(root, "target_external_multiplicity")),
        bool(_field(root, "target_from_g")),
    )


def _check_schedule(
    handoff: object, interfaces: object, schedule: object,
    summaries: Sequence[_ServiceSummary],
) -> tuple[dict[str, object], dict[str, _RawRoot]]:
    _require(bool(_field(schedule, "complete", False))
             and _field(schedule, "cursor") is None,
             "two-hop schedule is incomplete")
    raw_roots = _raw_roots(handoff, interfaces, summaries)
    producer_roots = _rows(schedule, "root_presentations")
    raw_by_key = {row.key: row for row in raw_roots}
    producer_by_key = {_producer_root_key(row): row for row in producer_roots}
    _require(
        len(raw_roots) == len(raw_by_key) == EXPECTED_FIRST_STAGE_VARIANT_COUNT
        and len({(row.relation_id, row.service_id) for row in raw_roots})
        == EXPECTED_FIRST_STAGE_SEAM_PAIR_COUNT
        and set(producer_by_key) == set(raw_by_key)
        and len(producer_roots) == len(producer_by_key),
        "producer root seam population differs from direct count scan",
    )
    root_by_id = {
        str(_field(producer_by_key[key], "root_id")): raw_by_key[key]
        for key in raw_by_key
    }
    candidate_rows = _rows(schedule, "candidates")
    r2_id = _r2(handoff).term_sha256
    r2 = _r2(handoff)
    source_counter = Counter(_source_terms(handoff, interfaces))
    expected_total = 0
    complements = _rows(schedule, "complements")
    complement_by_root = {str(_field(row, "root_id")): row
                          for row in complements}
    _require(set(complement_by_root) == set(root_by_id),
             "schedule complement omitted or duplicated a root")
    all_service_ids = tuple(row.service_id for row in summaries)
    for root_id, root in root_by_id.items():
        exposed_required = frozenset(
            row.term_sha256 for row in root.external_required
        )
        exposed_produced = frozenset(
            row.term_sha256 for row in root.external_produced
        )
        expected = {}
        root_required = Counter(root.external_required)
        root_produced = Counter(root.external_produced)
        r2_needed = (
            source_counter[r2] - root_required[r2] + root_produced[r2] <= 0
        )
        # Deliberately scan every service rather than consulting either the
        # producer posting map or its scheduled service set.
        for service in summaries:
            reasons = []
            if not service.produced_ids.isdisjoint(exposed_required):
                reasons.append("produces_exposed_requirement")
            if not service.required_ids.isdisjoint(exposed_produced):
                reasons.append("consumes_exposed_output")
            if r2_needed and r2_id in service.produced_ids:
                reasons.append("provides_exact_r2_boundary")
            if reasons:
                expected[service.service_id] = tuple(sorted(reasons))
        actual: dict[str, tuple[str, ...]] = {}
        for row in _children(candidate_rows, root_id, "root_id"):
            _require(str(_field(row, "root_id")) == root_id,
                     "candidate parent index changed its reconstructed root")
            service_id = str(_field(row, "second_service_id"))
            _require(service_id not in actual,
                     "one root repeats a scheduled second supplier")
            actual[service_id] = tuple(_field(
                row, "relevance_reasons", (),
            ))
        _require(actual == expected,
                 "producer candidate labels/set differ from full shelf scan")
        expected_total += len(expected)
        row = complement_by_root[root_id]
        scheduled = tuple(sorted(expected))
        unscheduled = tuple(item for item in all_service_ids
                            if item not in expected)
        _require(
            int(_field(row, "service_universe_count")) == len(all_service_ids)
            and int(_field(row, "scheduled_service_count")) == len(scheduled)
            and int(_field(row, "unscheduled_service_count")) == len(unscheduled)
            and str(_field(row, "scheduled_service_ids_sha256"))
            == stable_digest(scheduled)
            and str(_field(row, "unscheduled_service_ids_sha256"))
            == stable_digest(unscheduled)
            and bool(_field(row, "deletion_safe")),
            "schedule complement is not the exact unscheduled partition",
        )
    _require(
        int(_field(schedule, "candidate_universe_count")) == expected_total
        and len(candidate_rows) == expected_total
        and int(_field(schedule, "raw_square_count"))
        == RAW_TWO_SERVICE_LOGICAL_ROWS,
        "schedule totals or raw-square diagnostic changed",
    )
    return ({
        "seam_pair_count": EXPECTED_FIRST_STAGE_SEAM_PAIR_COUNT,
        "root_variant_count": len(raw_roots),
        "candidate_count": expected_total,
        "complement_count": len(complements),
        "raw_square_count": RAW_TWO_SERVICE_LOGICAL_ROWS,
    }, root_by_id)


def _presentation_rows(presentations: object) -> tuple[object, ...]:
    return _rows(presentations, "presentations", "joint_presentations", "rows")


def _grouped_stream(rows: Sequence[object]) -> Iterable[object]:
    """Use the exact physical fibre stream when compact rows provide it."""

    grouped = getattr(rows, "iter_compose_order", None)
    return grouped() if callable(grouped) else iter(rows)


def _port_graph(
    slots: Sequence[object], edges: Sequence[object],
) -> tuple[
    dict[str, object], tuple[object, ...], tuple[object, ...],
    tuple[str, ...], tuple[str, ...],
]:
    """Rebuild a presentation exterior without producer graph helpers."""

    port_by_id: dict[str, object] = {}
    required_ports = []
    produced_ports = []
    for slot in slots:
        operation = _operation(slot)
        required = tuple(_field(operation, "required_terms", ()))
        produced = tuple(_field(operation, "produced_terms", ()))
        _require(
            all(type(row) is TermWitness for row in (*required, *produced))
            and term_sum(required) == term_sum(produced),
            "presentation contains a nonexact operation slot",
        )
        slot_required = _rows(slot, "required_ports")
        slot_produced = _rows(slot, "produced_ports")
        _require(
            tuple(_field(port, "witness") for port in slot_required) == required
            and tuple(_field(port, "witness") for port in slot_produced)
            == produced,
            "presentation slot ports differ from its literal operation",
        )
        for expected_side, rows in (
            ("required", slot_required), ("produced", slot_produced),
        ):
            for ordinal, port in enumerate(rows):
                port_id = str(_field(port, "port_id"))
                _require(
                    _valid_id(port_id) and port_id not in port_by_id
                    and str(_field(port, "side")) == expected_side
                    and int(_field(port, "ordinal", -1)) == ordinal
                    and str(_field(port, "slot_id"))
                    == str(_field(slot, "slot_id")),
                    "presentation has a malformed or repeated physical port",
                )
                port_by_id[port_id] = port
        required_ports.extend(slot_required)
        produced_ports.extend(slot_produced)

    consumed_outputs: set[str] = set()
    supplied_inputs: set[str] = set()
    for edge in edges:
        producer = _field(edge, "producer")
        consumer = _field(edge, "consumer")
        producer_id = str(_field(producer, "port_id"))
        consumer_id = str(_field(consumer, "port_id"))
        _require(
            producer_id in port_by_id and consumer_id in port_by_id
            and str(_field(producer, "side")) == "produced"
            and str(_field(consumer, "side")) == "required"
            and _field(producer, "witness") == _field(consumer, "witness")
            and str(_field(producer, "slot_id"))
            != str(_field(consumer, "slot_id"))
            and producer_id not in consumed_outputs
            and consumer_id not in supplied_inputs,
            "joint cancellation edge is nonliteral or reuses a port",
        )
        consumed_outputs.add(producer_id)
        supplied_inputs.add(consumer_id)
    external_required = tuple(
        port for port in required_ports
        if str(_field(port, "port_id")) not in supplied_inputs
    )
    external_produced = tuple(
        port for port in produced_ports
        if str(_field(port, "port_id")) not in consumed_outputs
    )
    return (
        port_by_id, external_required, external_produced,
        tuple(sorted(consumed_outputs)), tuple(sorted(supplied_inputs)),
    )


def _role_maps(slots: Sequence[object]) -> tuple[dict[str, str], dict[str, object]]:
    role_by_id = {
        str(_field(row, "slot_id")): str(_field(row, "role")) for row in slots
    }
    slot_by_role = {str(_field(row, "role")): row for row in slots}
    _require(
        len(slots) == 3
        and Counter(role_by_id.values()) == Counter({"G": 1, "C1": 1, "C2": 1})
        and len(slot_by_role) == 3,
        "presentation changed G/C1/C2 slot multiplicity",
    )
    return role_by_id, slot_by_role


def _edge_count_signature(
    edges: Sequence[object], role_by_id: Mapping[str, str], *, c2_only: bool,
) -> tuple[tuple[str, str, str, int], ...]:
    counts: Counter[tuple[str, str, str]] = Counter()
    for edge in edges:
        producer = _field(edge, "producer")
        consumer = _field(edge, "consumer")
        left = role_by_id[str(_field(producer, "slot_id"))]
        right = role_by_id[str(_field(consumer, "slot_id"))]
        if c2_only and "C2" not in {left, right}:
            continue
        counts[(left, right, _field(producer, "witness").term_sha256)] += 1
    return tuple(sorted((*key, count) for key, count in counts.items()))


def _expected_added_signatures_with_r2(
    candidate: object, r2: TermWitness, source: Sequence[TermWitness],
) -> set[
    tuple[tuple[str, str, str, int], ...]
]:
    """Enumerate count matrices, independently of physical port ordering."""

    root = _field(candidate, "root")
    root_slots = _rows(root, "slots")
    root_roles = {str(_field(row, "slot_id")): str(_field(row, "role"))
                  for row in root_slots}
    c2_required = Counter(_terms(_field(candidate, "second_service"),
                                 "required_terms"))
    c2_produced = Counter(_terms(_field(candidate, "second_service"),
                                 "produced_terms"))
    exposed_required: dict[str, Counter[TermWitness]] = defaultdict(Counter)
    exposed_produced: dict[str, Counter[TermWitness]] = defaultdict(Counter)
    for port in _rows(root, "external_required_ports"):
        exposed_required[root_roles[str(_field(port, "slot_id"))]][
            _field(port, "witness")
        ] += 1
    for port in _rows(root, "external_produced_ports"):
        exposed_produced[root_roles[str(_field(port, "slot_id"))]][
            _field(port, "witness")
        ] += 1
    axes: list[tuple[str, str, TermWitness, int]] = []
    for role, values in sorted(exposed_required.items()):
        for witness, maximum in sorted(
            (values & c2_produced).items(), key=lambda item: item[0].term_sha256,
        ):
            axes.append(("C2", role, witness, maximum))
    for role, values in sorted(exposed_produced.items()):
        for witness, maximum in sorted(
            (values & c2_required).items(), key=lambda item: item[0].term_sha256,
        ):
            axes.append((role, "C2", witness, maximum))
    root_required = Counter(
        _field(port, "witness")
        for port in _rows(root, "external_required_ports")
    )
    root_produced = Counter(
        _field(port, "witness")
        for port in _rows(root, "external_produced_ports")
    )
    r2_needed = (
        Counter(source)[r2] - root_required[r2] + root_produced[r2] <= 0
    )
    allow_empty = r2_needed and c2_produced[r2] > 0
    if not axes:
        return {()} if allow_empty else set()
    results = set()
    for values in product(*(range(axis[3] + 1) for axis in axes)):
        if not any(values) and not allow_empty:
            continue
        outgoing: Counter[TermWitness] = Counter()
        incoming: Counter[TermWitness] = Counter()
        for (left, _right, witness, _maximum), count in zip(
            axes, values, strict=True,
        ):
            (outgoing if left == "C2" else incoming)[witness] += count
        if outgoing - c2_produced or incoming - c2_required:
            continue
        results.add(tuple(sorted(
            (left, right, witness.term_sha256, count)
            for (left, right, witness, _maximum), count in zip(
                axes, values, strict=True,
            ) if count
        )))
    return results


def _components(
    slots: Sequence[object], edges: Sequence[object],
) -> tuple[tuple[str, ...], ...]:
    adjacent = {str(_field(row, "slot_id")): set() for row in slots}
    for edge in edges:
        left = str(_field(_field(edge, "producer"), "slot_id"))
        right = str(_field(_field(edge, "consumer"), "slot_id"))
        adjacent[left].add(right)
        adjacent[right].add(left)
    output = []
    unseen = set(adjacent)
    while unseen:
        stack = [min(unseen)]
        component = set()
        while stack:
            item = stack.pop()
            if item in component:
                continue
            component.add(item)
            stack.extend(adjacent[item] - component)
        unseen -= component
        output.append(tuple(sorted(component)))
    return tuple(sorted(output))


def _apply_terms(
    state: Counter[TermWitness], required: Sequence[TermWitness],
    produced: Sequence[TermWitness],
) -> tuple[Counter[TermWitness] | None, tuple[TermWitness, ...]]:
    missing = Counter(required) - state
    if missing:
        return None, tuple(sorted((
            witness for witness, count in missing.items()
            for _ordinal in range(count)
        ), key=lambda row: (row.term_key, row.term_sha256)))
    result = state.copy()
    result.subtract(required)
    result += Counter(produced)
    result += Counter()
    return result, ()


def _counter_terms(counter: Counter[TermWitness]) -> tuple[TermWitness, ...]:
    return tuple(
        witness for witness, count in counter.items()
        for _ordinal in range(max(0, count))
    )


def _collisions(counter: Counter[TermWitness]) -> tuple[int, ...]:
    counts = Counter(row.column for row in _counter_terms(counter))
    return tuple(sorted(column for column, count in counts.items() if count > 1))


def _unit_semantics(
    unit: object, slots: Sequence[object], edges: Sequence[object],
) -> tuple[frozenset[str], tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    slot_by_id = {str(_field(row, "slot_id")): row for row in slots}
    members = frozenset(str(row) for row in _field(unit, "member_slot_ids", ()))
    _require(members and members <= set(slot_by_id),
             "execution unit names an unknown or empty slot component")
    member_slots = tuple(slot_by_id[row] for row in sorted(members))
    member_edges = tuple(
        edge for edge in edges
        if str(_field(_field(edge, "producer"), "slot_id")) in members
        and str(_field(_field(edge, "consumer"), "slot_id")) in members
    )
    _ports, required_ports, produced_ports, _used_o, _used_i = _port_graph(
        member_slots, member_edges,
    )
    required = tuple(_field(row, "witness") for row in required_ports)
    produced = tuple(_field(row, "witness") for row in produced_ports)
    _require(
        Counter(required) == Counter(_field(unit, "required_terms", ()))
        and Counter(produced) == Counter(_field(unit, "produced_terms", ())),
        "execution unit exterior differs from its member-slot graph",
    )
    expected_resources = sorted(
        str(resource) for slot in member_slots
        for resource in _field(slot, "resource_ids", ())
    )
    _require(tuple(sorted(_field(unit, "resource_ids", ())))
             == tuple(expected_resources),
             "execution unit changed linear-resource provenance")
    return members, required, produced


def _deletion_profile(
    source: Sequence[TermWitness], slots: Sequence[object], edges: Sequence[object],
    delete_slot_id: str, target: TermWitness, r2: TermWitness,
    protected: TermWitness | None,
) -> dict[str, object]:
    kept = tuple(row for row in slots
                 if str(_field(row, "slot_id")) != delete_slot_id)
    kept_ids = {str(_field(row, "slot_id")) for row in kept}
    kept_edges = tuple(
        row for row in edges
        if str(_field(_field(row, "producer"), "slot_id")) in kept_ids
        and str(_field(_field(row, "consumer"), "slot_id")) in kept_ids
    )
    _ports, required_ports, produced_ports, _uo, _ui = _port_graph(
        kept, kept_edges,
    )
    produced_target = tuple(row for row in produced_ports
                            if _field(row, "witness") == target)
    g_id = next((str(_field(row, "slot_id")) for row in kept
                 if str(_field(row, "role")) == "G"), None)
    services_touch_target = any(
        _field(port, "witness") == target for slot in kept
        if str(_field(slot, "role")) != "G"
        for port in (*_rows(slot, "required_ports"),
                     *_rows(slot, "produced_ports"))
    )
    target_valid = bool(
        len(produced_target) == 1 and g_id is not None
        and str(_field(produced_target[0], "slot_id")) == g_id
        and not services_touch_target
    )
    required = tuple(_field(row, "witness") for row in required_ports)
    produced = tuple(_field(row, "witness") for row in produced_ports)
    state, _missing = _apply_terms(
        Counter(source), required, produced,
    )
    components = _components(kept, kept_edges)
    required_slots = Counter(str(_field(port, "slot_id"))
                             for port in required_ports)
    produced_slots = Counter(str(_field(port, "slot_id"))
                             for port in produced_ports)
    r2_roots = {str(_field(port, "slot_id")) for port in produced_ports
                if _field(port, "witness") == r2}
    rooted = all(g_id in component or bool(set(component) & r2_roots)
                 for component in components)
    ownerless = any(
        any(produced_slots[item] for item in component)
        and not any(required_slots[item] for item in component)
        for component in components
    )
    resources = [str(value) for slot in kept
                 for value in _field(slot, "resource_ids", ())]
    source_anchor = tuple(row for row in source
                          if row.column in set(fixed_anchor().indices))
    return {
        "target_valid": target_valid, "source_ready": state is not None,
        "r2_ready": bool(state is not None and state[r2] > 0),
        "protected": not (type(protected) is TermWitness
                           and protected in required),
        "anchor": not any(row in required for row in source_anchor),
        "rooted": rooted, "ownerless": ownerless,
        "resource_reuse": len(resources) != len(set(resources)),
        "collisions": () if state is None else _collisions(state),
        "peak": len(source) if state is None
        else max(len(source), sum(state.values())),
    }


def _expected_failure(
    *, exact: bool, target_valid: bool, essential: tuple[bool, bool],
    rooted: bool, ownerless: bool, resources: bool, cycle: bool,
    ready: bool, missing: Sequence[TermWitness], protected: bool, anchor: bool,
    collisions: Sequence[int], peak: int, r2_ready: bool,
) -> str | None:
    checks = (
        (not exact, "nonzero_external_tensor"),
        (not target_valid, "target_provenance_or_multiplicity"),
        (not all(essential), "disconnected_or_deletable_spectator"),
        (not rooted, "not_target_or_r2_rooted"),
        (ownerless, "ownerless_atomic_component"),
        (resources, "linear_resource_reuse"),
        (cycle, "directed_cycle_not_sequential"),
        (not ready or bool(missing), "external_source_multiset_absent"),
        (not protected, "consumes_original_protected_m"),
        (not anchor, "consumes_sealed_anchor"),
        (bool(collisions), "checkpoint_column_collision"),
        (peak > 32, "positive_expansion_frontier"),
        (not r2_ready, "exact_r2_absent"),
    )
    return next((reason for failed, reason in checks if failed), None)


def _check_presentations(
    handoff: object, schedule: object, presentations: object,
    *, connection: sqlite3.Connection | None = None,
) -> dict[str, object]:
    _require(bool(_field(presentations, "complete", False))
             and _field(presentations, "cursor") is None,
             "joint-presentation atlas is incomplete")
    target = _target(handoff)
    r2 = _r2(handoff)
    source = _source_terms(handoff, SimpleSourceProxy(handoff))
    source_counter = Counter(source)
    protected = _field(_base_handoff(handoff), "protected_m_witness")
    anchor_columns = set(fixed_anchor().indices)
    source_anchor = tuple(row for row in source if row.column in anchor_columns)
    candidate_rows = _rows(schedule, "candidates")
    candidates = (None if isinstance(candidate_rows, SQLiteRowView) else {
        _identifier(row, "candidate_id"): row for row in candidate_rows
    })
    authority_counts: Counter[str] = Counter()
    presentation_ids: set[str] | None = set() if connection is None else None
    presentation_count = 0
    semantic_groups: dict[
        tuple[str, tuple[tuple[str, str, str, int], ...]],
        dict[str, list[tuple[tuple[str, ...], ...]]],
    ] | None = (defaultdict(lambda: defaultdict(list))
                if connection is None else None)
    if connection is not None:
        connection.executescript(
            "DROP TABLE IF EXISTS checker_presentation_ids;"
            "DROP TABLE IF EXISTS checker_semantic_groups;"
            "DROP TABLE IF EXISTS checker_expected_groups;"
            "CREATE TEMP TABLE checker_presentation_ids("
            "ordinal INTEGER PRIMARY KEY,presentation_id TEXT NOT NULL);"
            "CREATE TEMP TABLE checker_semantic_groups("
            "ordinal INTEGER PRIMARY KEY,"
            "group_id TEXT NOT NULL, candidate_id TEXT NOT NULL, "
            "signature TEXT NOT NULL, authority TEXT NOT NULL, "
            "role_groups TEXT NOT NULL, presentation_id TEXT NOT NULL);"
            "CREATE TEMP TABLE checker_expected_groups("
            "ordinal INTEGER PRIMARY KEY,group_id TEXT NOT NULL);"
        )
    failures: Counter[str] = Counter()
    cached_candidate_id: str | None = None
    cached_candidate: object | None = None
    candidate_iterator = iter(candidate_rows) if candidates is None else None
    for row in _grouped_stream(_presentation_rows(presentations)):
        identifier = _identifier(row, "presentation_id", "join_id")
        if connection is None:
            assert presentation_ids is not None
            _require(identifier not in presentation_ids,
                     "joint-presentation atlas repeats an identity")
            presentation_ids.add(identifier)
        else:
            connection.execute(
                "INSERT INTO checker_presentation_ids VALUES(?,?)",
                (presentation_count, identifier),
            )
        presentation_count += 1
        authority = str(_field(row, "authority"))
        _require(authority in {
            "sequential", "atomic_pair_plus_service", "fully_atomic",
        }, "presentation authority is undeclared")
        authority_counts[authority] += 1
        candidate_id = str(_field(row, "candidate_id"))
        if candidates is None:
            if cached_candidate_id != candidate_id:
                assert candidate_iterator is not None
                cached_candidate = next(candidate_iterator, None)
                _require(
                    cached_candidate is not None
                    and _identifier(cached_candidate, "candidate_id")
                    == candidate_id,
                    "physical presentation fibres changed schedule order",
                )
                cached_candidate_id = candidate_id
            assert cached_candidate is not None
            candidate = cached_candidate
        else:
            _require(candidate_id in candidates,
                     "presentation names a non-scheduled candidate")
            candidate = candidates[candidate_id]
        slots = _rows(row, "operation_slots", "slots", "operations")
        role_by_id, slot_by_role = _role_maps(slots)
        edges = _rows(row, "cancellation_edges", "edges")
        raw_by_role = {
            str(_field(slot, "role")): slot
            for slot in _rows(_field(candidate, "root"), "slots")
        }
        raw_by_role["C2"] = _field(candidate, "second_service")
        for role in ("G", "C1", "C2"):
            _require(
                Counter(_field(_operation(slot_by_role[role]),
                               "required_terms", ()))
                == Counter(_field(_operation(raw_by_role[role]),
                                  "required_terms", ()))
                and Counter(_field(_operation(slot_by_role[role]),
                                   "produced_terms", ()))
                == Counter(_field(_operation(raw_by_role[role]),
                                  "produced_terms", ())),
                "presentation slot changed its scheduled raw operation",
            )
        _ports, external_required_ports, external_produced_ports, _uo, _ui = \
            _port_graph(slots, edges)
        external_required = tuple(sorted((
            _field(port, "witness") for port in external_required_ports
        ), key=lambda witness: (witness.term_key, witness.term_sha256)))
        external_produced = tuple(sorted((
            _field(port, "witness") for port in external_produced_ports
        ), key=lambda witness: (witness.term_key, witness.term_sha256)))
        _require(
            Counter(external_required) == Counter(_field(
                row, "external_required_terms", (),
            ))
            and Counter(external_produced) == Counter(_field(
                row, "external_produced_terms", (),
            ))
            and term_sum(external_required) == term_sum(external_produced),
            "presentation exterior differs from its physical port graph",
        )
        target_ports = tuple(port for port in external_produced_ports
                             if _field(port, "witness") == target)
        g_slot_id = str(_field(slot_by_role["G"], "slot_id"))
        service_touches_target = any(
            _field(port, "witness") == target
            for role in ("C1", "C2")
            for port in (*_rows(slot_by_role[role], "required_ports"),
                         *_rows(slot_by_role[role], "produced_ports"))
        )
        target_valid = (
            len(target_ports) == 1
            and str(_field(target_ports[0], "slot_id")) == g_slot_id
            and not service_touches_target
        )
        _require(
            str(_field(row, "target_producer_relation_id",
                       _field(row, "relation_id")))
            == str(_field(row, "relation_id"))
            and str(_field(slot_by_role["G"], "operation_id"))
            == str(_field(row, "relation_id")),
            "presentation changed the designated G target producer",
        )
        service_ids = (str(_field(slot_by_role["C1"], "service_id")),
                       str(_field(slot_by_role["C2"], "service_id")))
        _require(all(_valid_id(value) for value in service_ids)
                 and service_ids == (
                     str(_field(candidate, "first_service_id")),
                     str(_field(candidate, "second_service_id")),
                 ),
                 "presentation lost one of its two execution slots")

        # Rebuild component roots and essentiality from the graph.
        components = _components(slots, edges)
        required_slots = Counter(str(_field(port, "slot_id"))
                                 for port in external_required_ports)
        produced_slots = Counter(str(_field(port, "slot_id"))
                                 for port in external_produced_ports)
        r2_roots = {str(_field(port, "slot_id"))
                    for port in external_produced_ports
                    if _field(port, "witness") == r2}
        rooted = all(
            g_slot_id in component or bool(set(component) & r2_roots)
            for component in components
        )
        ownerless = any(
            any(produced_slots[item] for item in component)
            and not any(required_slots[item] for item in component)
            for component in components
        )
        resource_rows = [str(resource) for slot in slots
                         for resource in _field(slot, "resource_ids", ())]
        resource_reuse = len(resource_rows) != len(set(resource_rows))
        first_deleted = _deletion_profile(
            source, slots, edges,
            str(_field(slot_by_role["C1"], "slot_id")), target, r2,
            protected if type(protected) is TermWitness else None,
        )
        second_deleted = _deletion_profile(
            source, slots, edges,
            str(_field(slot_by_role["C2"], "slot_id")), target, r2,
            protected if type(protected) is TermWitness else None,
        )

        units = _rows(row, "execution_units")
        unit_by_id = {_identifier(unit, "unit_id"): unit for unit in units}
        _require(len(unit_by_id) == len(units),
                 "presentation repeats an execution unit")
        unit_data = {identifier: _unit_semantics(unit, slots, edges)
                     for identifier, unit in unit_by_id.items()}
        order = tuple(str(value) for value in _field(row, "order", ()))
        _require(len(order) == len(units) and set(order) == set(unit_by_id),
                 "presentation order loses or duplicates an execution unit")
        ordered_data = tuple(unit_data[identifier] for identifier in order)
        ordered_role_groups = tuple(tuple(sorted(
            role_by_id[slot_id] for slot_id in members
        )) for members, _required, _produced in ordered_data)
        if authority == "sequential":
            _require(len(units) == 3 and all(len(row[0]) == 1
                                            for row in ordered_data),
                     "sequential authority does not retain three operations")
        elif authority == "atomic_pair_plus_service":
            _require(len(units) == 2 and {row[0] for row in ordered_data}
                     == {frozenset((str(_field(slot_by_role["G"], "slot_id")),
                                    str(_field(slot_by_role["C1"], "slot_id")))),
                           frozenset((str(_field(slot_by_role["C2"], "slot_id")),))},
                     "atomic-pair authority changed its G/C1 component")
        else:
            _require(len(units) == 1 and ordered_data[0][0]
                     == frozenset(str(_field(slot, "slot_id")) for slot in slots),
                     "fully atomic authority is not the full three-slot exterior")

        # Exact Counter replay is independent of producer readiness flags.
        replay_state = source_counter.copy()
        replay_ready = True
        replay_missing: tuple[TermWitness, ...] = ()
        replay_peak = len(source)
        replay_collisions: set[int] = set()
        for _members, required, produced in ordered_data:
            after, missing = _apply_terms(replay_state, required, produced)
            if after is None:
                replay_ready = False
                replay_missing = missing
                break
            replay_state = after
            replay_peak = max(replay_peak, sum(replay_state.values()))
            replay_collisions.update(_collisions(replay_state))
        positions = {
            next(iter(members)): ordinal
            for ordinal, (members, _required, _produced) in enumerate(ordered_data)
            if len(members) == 1
        }
        cycle = authority == "sequential" and any(
            positions[str(_field(_field(edge, "producer"), "slot_id"))]
            >= positions[str(_field(_field(edge, "consumer"), "slot_id"))]
            for edge in edges
        )
        if cycle:
            # The declared sequential replay rejects the graph before an
            # operation; this changes the reported transient diagnostics.
            replay_ready, replay_missing = False, ()
            replay_peak, replay_collisions = len(source), set()
        exterior_state, exterior_missing = _apply_terms(
            source_counter, external_required, external_produced,
        )
        exterior_ready = exterior_state is not None
        missing = replay_missing if replay_missing else exterior_missing
        state_terms = Counter() if exterior_state is None else exterior_state
        collision_columns = tuple(sorted(
            set(_collisions(state_terms)) | replay_collisions
        ))
        peak = max(replay_peak, len(source) if exterior_state is None
                   else sum(exterior_state.values()))
        r2_ready = exterior_state is not None and exterior_state[r2] > 0
        protected_preserved = not (
            type(protected) is TermWitness and protected in external_required
        )
        anchor_preserved = not any(row in external_required
                                   for row in source_anchor)
        exact = term_sum(external_required) == term_sum(external_produced)
        ready = exterior_ready and replay_ready
        full_profile = {
            "target_valid": target_valid, "source_ready": ready,
            "r2_ready": r2_ready, "protected": protected_preserved,
            "anchor": anchor_preserved, "rooted": rooted,
            "ownerless": ownerless, "resource_reuse": resource_reuse,
            "collisions": collision_columns, "peak": peak,
        }
        def lost_by_deletion(deleted: Mapping[str, object]) -> bool:
            return bool(
                full_profile["target_valid"] and not deleted["target_valid"]
                or full_profile["source_ready"] and not deleted["source_ready"]
                or full_profile["r2_ready"] and not deleted["r2_ready"]
                or not full_profile["collisions"] and deleted["collisions"]
                or int(full_profile["peak"]) <= 32 < int(deleted["peak"])
                or full_profile["protected"] and not deleted["protected"]
                or full_profile["anchor"] and not deleted["anchor"]
                or full_profile["rooted"] and not deleted["rooted"]
                or not full_profile["ownerless"] and deleted["ownerless"]
                or not full_profile["resource_reuse"]
                and deleted["resource_reuse"]
            )
        essential = (
            lost_by_deletion(first_deleted),
            lost_by_deletion(second_deleted),
        )
        failure = _expected_failure(
            exact=exact, target_valid=target_valid, essential=essential,
            rooted=rooted, ownerless=ownerless, resources=resource_reuse,
            cycle=cycle, ready=ready, missing=missing,
            protected=protected_preserved, anchor=anchor_preserved,
            collisions=collision_columns, peak=peak, r2_ready=r2_ready,
        )
        expected_flags = {
            "exact_exterior": exact,
            "target_external_multiplicity": len(target_ports),
            "target_from_g": target_valid, "r2_ready": r2_ready,
            "first_service_essential": essential[0],
            "second_service_essential": essential[1],
            "protected_preserved": protected_preserved,
            "anchor_preserved": anchor_preserved,
            "component_rooted": rooted, "ownerless_component": ownerless,
            "resource_reuse": resource_reuse,
            "collision_columns": collision_columns, "peak_weight": peak,
            "minimum_sequential_peak": (
                replay_peak if authority == "sequential" and replay_ready
                else None
            ),
            "missing_source_terms": tuple(sorted(missing, key=lambda item: (
                item.term_key, item.term_sha256,
            ))),
            "first_failure": failure,
            "source_ready": bool(
                exact and target_valid and all(essential) and rooted
                and not ownerless and not cycle and exterior_ready
                and replay_ready
            ),
        }
        for name, value in expected_flags.items():
            supplied = _field(row, name)
            if name == "missing_source_terms":
                supplied = tuple(sorted(supplied or (), key=lambda item: (
                    item.term_key, item.term_sha256,
                )))
            _require(supplied == value,
                     f"producer presentation flag {name} was not rebuilt")
        failures[failure or "source_ready"] += 1

        added_signature = _edge_count_signature(
            edges, role_by_id, c2_only=True,
        )
        root_signature = _edge_count_signature(
            _rows(_field(candidate, "root"), "cancellation_edges"),
            {str(_field(slot, "slot_id")): str(_field(slot, "role"))
             for slot in _rows(_field(candidate, "root"), "slots")},
            c2_only=False,
        )
        _require(
            _edge_count_signature(edges, role_by_id, c2_only=False)
            == tuple(sorted((*root_signature, *added_signature))),
            "presentation changed its scheduled G/C1 root seam",
        )
        if connection is None:
            assert semantic_groups is not None
            semantic_groups[(candidate_id, added_signature)][authority].append(
                ordered_role_groups
            )
        else:
            signature_json = json.dumps(
                added_signature, separators=(",", ":"),
            )
            role_json = json.dumps(
                ordered_role_groups, separators=(",", ":"),
            )
            group_id = stable_digest({
                "schema": "plan27_checker_joint_group_v1",
                "candidate_id": candidate_id,
                "added_signature": added_signature,
            })
            connection.execute(
                "INSERT INTO checker_semantic_groups VALUES(?,?,?,?,?,?,?)",
                (presentation_count - 1, group_id, candidate_id,
                 signature_json, authority,
                 role_json, identifier),
            )

    if candidate_iterator is not None:
        _require(next(candidate_iterator, None) is None,
                 "presentation fibres omit a scheduled candidate suffix")

    # Every independently enumerated count vector must have all nine declared
    # authorities: six sequential orders, two atomic-pair orders, one fused.
    expected_group_keys: set[
        tuple[str, tuple[tuple[str, str, str, int], ...]]
    ] | None = set() if connection is None else None
    expected_group_count = 0
    expected_group_ordinal = 0
    for candidate in candidate_rows:
        candidate_id = _identifier(candidate, "candidate_id")
        # R2-only candidates admit the empty added seam.  This is derived from
        # the literal service output, not from candidate relevance labels.
        expected = _expected_added_signatures_with_r2(candidate, r2, source)
        expected_group_count += len(expected)
        if expected_group_keys is not None:
            expected_group_keys.update((candidate_id, signature)
                                       for signature in expected)
        else:
            assert connection is not None
            rows = tuple(
                (expected_group_ordinal + offset, stable_digest({
                    "schema": "plan27_checker_joint_group_v1",
                    "candidate_id": candidate_id,
                    "added_signature": signature,
                })) for offset, signature in enumerate(expected)
            )
            connection.executemany(
                "INSERT INTO checker_expected_groups VALUES(?,?)", rows,
            )
            expected_group_ordinal += len(rows)
    sequential_orders = set(permutations((("G",), ("C1",), ("C2",))))
    if connection is None:
        assert semantic_groups is not None and expected_group_keys is not None
        _require(set(semantic_groups) == expected_group_keys,
                 "joint count-vector population is incomplete or maximal-only")
        groups: Iterable[tuple[
            tuple[str, tuple[tuple[str, str, str, int], ...]],
            dict[str, list[tuple[tuple[str, ...], ...]]],
        ]] = semantic_groups.items()
    else:
        finalized_checker_counts = _finalize_checker_tables(connection, {
            "checker_presentation_ids": (
                (("presentation_id",),), (),
            ),
            "checker_semantic_groups": (
                (("presentation_id",),), (("group_id", "presentation_id"),),
            ),
            "checker_expected_groups": (
                (("group_id",),), (),
            ),
        })
        _require(
            finalized_checker_counts
            == (presentation_count, presentation_count,
                expected_group_ordinal),
            "checker presentation tables changed during finalization",
        )
        actual_group_count = int(connection.execute(
            "SELECT COUNT(DISTINCT group_id) FROM checker_semantic_groups"
        ).fetchone()[0])
        missing_group = connection.execute(
            "SELECT group_id FROM checker_expected_groups EXCEPT "
            "SELECT group_id FROM checker_semantic_groups LIMIT 1"
        ).fetchone()
        extra_group = connection.execute(
            "SELECT group_id FROM checker_semantic_groups EXCEPT "
            "SELECT group_id FROM checker_expected_groups LIMIT 1"
        ).fetchone()
        _require(
            actual_group_count == expected_group_count
            and missing_group is None and extra_group is None,
                 "joint count-vector population is incomplete or maximal-only")

        def disk_groups() -> Iterable[tuple[
            tuple[str, tuple[tuple[str, str, str, int], ...]],
            dict[str, list[tuple[tuple[str, ...], ...]]],
        ]]:
            rows = connection.execute(
                "SELECT group_id,candidate_id,signature,authority,"
                "role_groups FROM checker_semantic_groups "
                "ORDER BY group_id,presentation_id"
            )
            for group_id, fibre in groupby(rows, key=lambda value: value[0]):
                first = next(fibre, None)
                _require(first is not None,
                         "checker semantic group is unexpectedly empty")
                assert first is not None
                _first_group_id, candidate_id, signature_json, authority, \
                    role_json = first
                signature = tuple(tuple(value) for value in json.loads(
                    str(signature_json)
                ))
                group: dict[
                    str, list[tuple[tuple[str, ...], ...]]
                ] = defaultdict(list)
                for row_candidate_id, row_signature, row_authority, \
                        row_roles in ((candidate_id, signature_json,
                                       authority, role_json), *(
                            (row[1], row[2], row[3], row[4]) for row in fibre
                        )):
                    _require(
                        row_candidate_id == candidate_id
                        and row_signature == signature_json,
                        "checker group identity aliases distinct semantics",
                    )
                    group[str(row_authority)].append(tuple(
                        tuple(str(item) for item in values)
                        for values in json.loads(str(row_roles))
                    ))
                yield (str(candidate_id), signature), group

        groups = disk_groups()
    joint_vector_count = 0
    for (_candidate_id, signature), group in groups:
        joint_vector_count += 1
        root_to_c2 = any(left != "C2" and right == "C2"
                         for left, right, _witness, _count in signature)
        c2_to_root = any(left == "C2" and right != "C2"
                         for left, right, _witness, _count in signature)
        expected_pair_orders = set()
        if not c2_to_root:
            expected_pair_orders.add((("C1", "G"), ("C2",)))
        if not root_to_c2:
            expected_pair_orders.add((("C2",), ("C1", "G")))
        expected_authorities = {"sequential", "fully_atomic"}
        if expected_pair_orders:
            expected_authorities.add("atomic_pair_plus_service")
        _require(
            set(group) == expected_authorities
            and set(group["sequential"]) == sequential_orders
            and len(group["sequential"]) == 6
            and set(group.get("atomic_pair_plus_service", ()))
            == expected_pair_orders
            and len(group.get("atomic_pair_plus_service", ()))
            == len(expected_pair_orders)
            and group["fully_atomic"] == [(('C1', 'C2', 'G'),)],
            "one joint vector lost an authority or legal execution order",
        )

    residuals = _rows(presentations, "residuals")
    residual_by_presentation = None
    grouped_residuals = getattr(residuals, "iter_compose_order", None)
    residual_stream = iter(grouped_residuals()) if callable(
        grouped_residuals
    ) else None
    next_residual = next(residual_stream, None) if residual_stream is not None else None
    if residual_stream is None and not callable(getattr(residuals, "iter_parent", None)):
        residual_by_presentation = defaultdict(list)
        for residual in residuals:
            residual_by_presentation[str(_field(
                residual, "presentation_id",
            ))].append(residual)
    for row in _grouped_stream(_presentation_rows(presentations)):
        presentation_id = _identifier(row, "presentation_id", "join_id")
        if residual_stream is not None:
            values = []
            while (next_residual is not None and str(_field(
                next_residual, "presentation_id", "",
            )) == presentation_id):
                values.append(next_residual)
                next_residual = next(residual_stream, None)
        else:
            values = (
                tuple(_children(residuals, presentation_id, "presentation_id"))
                if residual_by_presentation is None
                else residual_by_presentation.get(presentation_id, [])
            )
        failure = _field(row, "first_failure")
        _require(
            (not values if failure is None else len(values) == 1
             and str(_field(values[0], "first_failure")) == failure
             and tuple(_field(values[0], "collision_columns", ()))
             == tuple(_field(row, "collision_columns", ()))),
            "composition residual atlas omits or forges a failed row",
        )
    _require(next_residual is None,
             "composition residual projection has an orphan physical row")
    _require(len(residuals) == sum(value != "source_ready" for value in
                                   failures.elements()),
             "composition residual total differs from semantic failures")
    _require(int(_field(presentations, "candidate_count", -1))
             == len(candidate_rows)
             and int(_field(presentations, "presentation_universe_count", -1))
             == presentation_count,
             "composition atlas totals differ from complete semantic rows")
    if connection is not None:
        connection.commit()
    return {
        "presentation_count": presentation_count,
        "authority_counts": dict(sorted(authority_counts.items())),
        "failure_counts": dict(sorted(failures.items())),
        "joint_vector_count": joint_vector_count,
    }


def _check_replay_spooled(
    handoff: object, presentations: object, replay: object,
    *, connection: sqlite3.Connection,
) -> dict[str, object]:
    """Rebuild replay one presentation fibre at a time from exact spools."""

    _require(bool(_field(replay, "complete", False)),
             "Plan-27 occurrence replay is incomplete")
    presentation_rows = _presentation_rows(presentations)
    prefixes = _rows(replay, "prefix_replays", "replays")
    continuations = _rows(replay, "continuations")
    _require(
        bool(getattr(presentation_rows, "is_spooled", False))
        and callable(getattr(prefixes, "iter_parent", None))
        and callable(getattr(continuations, "iter_parent", None)),
        "streamed replay checker requires three repeatable exact row views",
    )
    base = _base_handoff(handoff)
    source = _source_terms(handoff, SimpleSourceProxy(handoff))
    source_counter = Counter(source)
    target = _target(handoff)
    r2 = _r2(handoff)
    protected_occurrence_id, anchor_occurrence_ids = _source_occurrence_ids(base)
    contexts = {str(_field(row, "context_id")): row
                for row in _rows(base, "contexts")}
    _require(len(contexts) == 12,
             "unchanged Plan-26 continuation shelf lost a context")

    connection.executescript(
        "DROP TABLE IF EXISTS checker_prefix_ids;"
        "DROP TABLE IF EXISTS checker_continuation_ids;"
        "CREATE TEMP TABLE checker_prefix_ids("
        "ordinal INTEGER PRIMARY KEY,replay_id TEXT NOT NULL,"
        "data_blob BLOB NOT NULL);"
        "CREATE TEMP TABLE checker_continuation_ids("
        "ordinal INTEGER PRIMARY KEY,continuation_id TEXT NOT NULL,"
        "data_blob BLOB NOT NULL);"
    )

    source_ready_count = 0
    materialized_count = 0
    k4_count = 0
    success_count = 0
    expected_continuations = 0
    processed_prefixes = 0
    processed_continuations = 0
    prefix_grouped = getattr(prefixes, "iter_compose_order", None)
    _require(callable(prefix_grouped),
             "compact replay lacks a grouped exact prefix stream")
    prefix_fibres = groupby(
        prefix_grouped(), key=lambda row: str(_field(row, "presentation_id")),
    )
    continuation_grouped = getattr(continuations, "iter_compose_order", None)
    _require(callable(continuation_grouped),
             "compact replay lacks a grouped exact continuation stream")
    continuation_fibres = iter(groupby(
        continuation_grouped(),
        key=lambda row: str(_field(row, "presentation_replay_id")),
    ))
    next_continuation_fibre = next(continuation_fibres, None)
    for presentation, (group_presentation_id, group) in zip(
        _grouped_stream(presentation_rows), prefix_fibres, strict=True,
    ):
        presentation_id = _identifier(
            presentation, "presentation_id", "join_id",
        )
        _require(group_presentation_id == presentation_id,
                 "physical prefix fibre changed presentation order")
        values = tuple(group)
        _require(values, "replay omitted every branch of a presentation")
        processed_prefixes += len(values)
        connection.executemany(
            "INSERT INTO checker_prefix_ids VALUES(?,?,?)",
            ((processed_prefixes - len(values) + ordinal,
              _identifier(row, "replay_id"), sqlite3.Binary(zlib.compress(
                  _json_key(row.to_data()).encode("ascii"), level=1,
              )))
             for ordinal, row in enumerate(values)),
        )
        _require(all(
            str(_field(row, "presentation_id")) == presentation_id
            and str(_field(row, "relation_id"))
            == str(_field(presentation, "relation_id"))
            and str(_field(row, "demand_id"))
            == str(_field(presentation, "demand_id"))
            and str(_field(row, "authority"))
            == str(_field(presentation, "authority"))
            for row in values
        ), "occurrence replay changed presentation provenance")
        required = Counter(_field(
            presentation, "external_required_terms", (),
        ))
        exterior_ready = not (required - source_counter)
        ready = bool(_field(presentation, "source_ready"))
        target_valid = (
            int(_field(presentation, "target_external_multiplicity", 0)) == 1
            and bool(_field(presentation, "target_from_g"))
        )
        missing = tuple(sorted(
            witness.term_sha256 for witness, count in
            (required - source_counter).items() for _ordinal in range(count)
        ))
        _require(all(bool(_field(row, "source_ready")) == ready
                     for row in values),
                 "replay source-ready flag differs from literal source Counter")
        if not target_valid:
            _require(
                len(values) == 1
                and not bool(_field(values[0], "occurrence_applicable"))
                and not bool(_field(values[0], "materialized"))
                and not bool(_field(values[0], "collapsed_boundary_ready"))
                and str(_field(values[0], "first_failure"))
                == "target_provenance_or_multiplicity"
                and not _field(values[0], "missing_witness_ids", ())
                and not _rows(values[0], "stages"),
                "Phase-3 target-invalid replay crossed into Phase 4",
            )
        elif not exterior_ready:
            _require(
                len(values) == 1
                and not bool(_field(values[0], "occurrence_applicable"))
                and not bool(_field(values[0], "materialized"))
                and not bool(_field(values[0], "collapsed_boundary_ready"))
                and str(_field(values[0], "first_failure"))
                == "external_source_prerequisite_absent"
                and tuple(_field(values[0], "missing_witness_ids", ()))
                == missing
                and not _rows(values[0], "stages"),
                "Counter-inapplicable replay forged a later occurrence gate",
            )
        elif not ready:
            structural_failure = (
                "disconnected_or_deletable_spectator"
                if (not bool(_field(presentation, "first_service_essential"))
                    or not bool(_field(presentation,
                                       "second_service_essential")))
                else "not_target_or_r2_rooted"
                if not bool(_field(presentation, "component_rooted"))
                else "ownerless_atomic_component"
                if bool(_field(presentation, "ownerless_component"))
                else "directed_cycle_not_sequential"
            )
            _require(
                len(values) == 1
                and not bool(_field(values[0], "materialized"))
                and str(_field(values[0], "first_failure"))
                == structural_failure,
                "structurally inapplicable replay changed the exact S gate",
            )
        for value in values:
            _check_prefix_state(
                value, presentation=presentation, source=source,
                target=target, r2=r2,
                protected_occurrence_id=protected_occurrence_id,
                anchor_occurrence_ids=anchor_occurrence_ids,
            )
        producer_ready = any(bool(_field(row, "source_ready"))
                             for row in values)
        _require(producer_ready == ready,
                 "replay source-ready presentation population changed")
        source_ready_count += int(producer_ready)
        materialized_count += int(any(bool(_field(row, "materialized"))
                                      for row in values))
        presentation_k4 = False
        for prefix in values:
            replay_id = _identifier(prefix, "replay_id")
            if (next_continuation_fibre is not None
                    and next_continuation_fibre[0] == replay_id):
                tails = tuple(next_continuation_fibre[1])
                next_continuation_fibre = next(continuation_fibres, None)
            else:
                tails = ()
            processed_continuations += len(tails)
            connection.executemany(
                "INSERT INTO checker_continuation_ids VALUES(?,?,?)",
                ((processed_continuations - len(tails) + ordinal,
                  _identifier(row, "continuation_id"),
                  sqlite3.Binary(zlib.compress(
                      _json_key(row.to_data()).encode("ascii"), level=1,
                  )))
                 for ordinal, row in enumerate(tails)),
            )
            eligible = bool(_field(prefix, "materialized")) and bool(
                _field(prefix, "collapsed_boundary_ready")
            )
            if eligible:
                expected_continuations += 12
                _require(
                    len(tails) == 12
                    and {str(_field(row, "context_id")) for row in tails}
                    == set(contexts),
                    "conditional 12-context continuation product is incomplete",
                )
            else:
                _require(not tails,
                         "ineligible prefix unexpectedly entered old tail")
            for tail in tails:
                context_id = str(_field(tail, "context_id"))
                _require(
                    context_id in contexts
                    and str(_field(tail, "presentation_replay_id"))
                    == replay_id
                    and str(_field(tail, "presentation_id"))
                    == presentation_id
                    and str(_field(tail, "authority"))
                    == str(_field(prefix, "authority")),
                    "continuation entered the old tail from an invalid prefix",
                )
                _check_continuation_state(
                    base, tail, contexts[context_id],
                    protected_occurrence_id=protected_occurrence_id,
                    anchor_occurrence_ids=anchor_occurrence_ids,
                )
            presentation_k4 |= any(bool(_field(row, "k4_committed"))
                                   for row in tails)
            success_count += sum(bool(_field(row, "coordinate_success"))
                                 for row in tails)
        k4_count += int(presentation_k4)
    _require(
        processed_prefixes == len(prefixes)
        and processed_continuations == len(continuations)
        == expected_continuations
        and next_continuation_fibre is None,
        "replay spool contains an orphan or incomplete exact fibre",
    )
    finalized_replay_counts = _finalize_checker_tables(connection, {
        "checker_prefix_ids": ((("replay_id",),), ()),
        "checker_continuation_ids": ((("continuation_id",),), ()),
    })
    _require(
        finalized_replay_counts
        == (processed_prefixes, processed_continuations),
        "checker replay identity tables changed during finalization",
    )

    def row_list_digest(table: str, id_column: str) -> str:
        digest = hashlib.sha256(b"[")
        first = True
        for (blob,) in connection.execute(
            f"SELECT data_blob FROM {table} ORDER BY {id_column}"
        ):
            if not first:
                digest.update(b",")
            first = False
            digest.update(zlib.decompress(blob))
        digest.update(b"]")
        return digest.hexdigest()

    cached = _field(replay, "cached_summary", {})
    _require(
        isinstance(cached, Mapping)
        and cached.get("prefix_rows_sha256")
        == row_list_digest("checker_prefix_ids", "replay_id")
        and cached.get("continuation_rows_sha256")
        == row_list_digest("checker_continuation_ids", "continuation_id"),
        "replay canonical row-list hashes differ from independent rebuild",
    )
    _require(
        int(_field(replay, "source_ready_count", source_ready_count))
        == source_ready_count
        and int(_field(replay, "materialized_count", materialized_count))
        == materialized_count
        and int(_field(replay, "k4_commit_count", k4_count)) == k4_count
        and int(_field(replay, "success_count", success_count)) == success_count,
        "replay aggregate counts do not match its literal rows",
    )
    return {
        "prefix_replay_count": len(prefixes),
        "source_ready_count": source_ready_count,
        "materialized_count": materialized_count,
        "k4_commit_count": k4_count,
        "success_count": success_count,
        "continuation_count": len(continuations),
    }


def _check_replay(
    handoff: object, presentations: object, replay: object,
    *, connection: sqlite3.Connection | None = None,
) -> dict[str, object]:
    if callable(getattr(
        _rows(replay, "prefix_replays", "replays"), "iter_parent", None,
    )):
        _require(connection is not None,
                 "spooled replay checking requires its campaign spool")
        return _check_replay_spooled(
            handoff, presentations, replay, connection=connection,
        )
    _require(bool(_field(replay, "complete", False)),
             "Plan-27 occurrence replay is incomplete")
    base = _base_handoff(handoff)
    source = _source_terms(handoff, SimpleSourceProxy(handoff))
    source_counter = Counter(source)
    target = _target(handoff)
    r2 = _r2(handoff)
    protected_occurrence_id, anchor_occurrence_ids = _source_occurrence_ids(base)
    presentation_by_id = {
        _identifier(row, "presentation_id", "join_id"): row
        for row in _presentation_rows(presentations)
    }
    rows = _rows(replay, "prefix_replays", "replays")
    by_presentation: dict[str, list[object]] = defaultdict(list)
    replay_ids = set()
    for row in rows:
        replay_id = _identifier(row, "replay_id")
        _require(replay_id not in replay_ids,
                 "occurrence replay repeats a branch identity")
        replay_ids.add(replay_id)
        identifier = str(_field(row, "presentation_id"))
        _require(identifier in presentation_by_id,
                 "replay names a nonexisting presentation")
        presentation = presentation_by_id[identifier]
        _require(
            str(_field(row, "relation_id"))
            == str(_field(presentation, "relation_id"))
            and str(_field(row, "demand_id"))
            == str(_field(presentation, "demand_id"))
            and str(_field(row, "authority"))
            == str(_field(presentation, "authority")),
            "occurrence replay changed presentation provenance",
        )
        by_presentation[identifier].append(row)
    _require(set(by_presentation) == set(presentation_by_id)
             or not presentation_by_id,
             "replay omitted every branch of a presentation")
    independently_source_ready = set()
    for identifier, presentation in presentation_by_id.items():
        required = Counter(_field(presentation, "external_required_terms", ()))
        exterior_ready = not (required - source_counter)
        # The composition checker has already rebuilt this flag from exact
        # exterior, target provenance, deletion-essentiality, roots and the
        # declared authority's acyclicity.  Replay S is that structural gate;
        # resources, owners, collisions, peak and R2 belong to M/K.
        ready = bool(_field(presentation, "source_ready"))
        target_valid = (
            int(_field(presentation, "target_external_multiplicity", 0)) == 1
            and bool(_field(presentation, "target_from_g"))
        )
        missing = tuple(sorted(
            witness.term_sha256 for witness, count in
            (required - source_counter).items() for _ordinal in range(count)
        ))
        if ready:
            independently_source_ready.add(identifier)
        values = by_presentation.get(identifier, ())
        _require(all(bool(_field(row, "source_ready")) == ready for row in values),
                 "replay source-ready flag differs from literal source Counter")
        if not target_valid:
            _require(
                len(values) == 1
                and not bool(_field(values[0], "occurrence_applicable"))
                and not bool(_field(values[0], "materialized"))
                and not bool(_field(values[0], "collapsed_boundary_ready"))
                and str(_field(values[0], "first_failure"))
                == "target_provenance_or_multiplicity"
                and not _field(values[0], "missing_witness_ids", ())
                and not _rows(values[0], "stages"),
                "Phase-3 target-invalid replay crossed into Phase 4",
            )
        elif not exterior_ready:
            _require(
                len(values) == 1
                and not bool(_field(values[0], "occurrence_applicable"))
                and not bool(_field(values[0], "materialized"))
                and not bool(_field(values[0], "collapsed_boundary_ready"))
                and str(_field(values[0], "first_failure"))
                == "external_source_prerequisite_absent"
                and tuple(_field(values[0], "missing_witness_ids", ())) == missing
                and not _rows(values[0], "stages"),
                "Counter-inapplicable replay forged a later occurrence gate",
            )
        elif not ready:
            structural_failure = (
                "disconnected_or_deletable_spectator"
                if (not bool(_field(presentation, "first_service_essential"))
                    or not bool(_field(presentation,
                                       "second_service_essential")))
                else "not_target_or_r2_rooted"
                if not bool(_field(presentation, "component_rooted"))
                else "ownerless_atomic_component"
                if bool(_field(presentation, "ownerless_component"))
                else "directed_cycle_not_sequential"
            )
            _require(
                len(values) == 1
                and not bool(_field(values[0], "materialized"))
                and str(_field(values[0], "first_failure"))
                == structural_failure,
                "structurally inapplicable replay changed the exact S gate",
            )
        for value in values:
            _check_prefix_state(
                value, presentation=presentation, source=source,
                target=target, r2=r2,
                protected_occurrence_id=protected_occurrence_id,
                anchor_occurrence_ids=anchor_occurrence_ids,
            )
    producer_source_ready = {
        identifier for identifier, values in by_presentation.items()
        if any(bool(_field(row, "source_ready")) for row in values)
    }
    _require(producer_source_ready == independently_source_ready,
             "replay source-ready presentation population changed")
    materialized_ids = {
        identifier for identifier, values in by_presentation.items()
        if any(bool(_field(row, "materialized")) for row in values)
    }
    continuations = _rows(replay, "continuations")
    continuation_ids = {_identifier(row, "continuation_id")
                        for row in continuations}
    _require(len(continuation_ids) == len(continuations),
             "continuation replay repeats an identity")
    prefix_by_replay_id = {
        _identifier(row, "replay_id"): row for row in rows
    }
    contexts = {str(_field(row, "context_id")): row
                for row in _rows(base, "contexts")}
    _require(len(contexts) == 12,
             "unchanged Plan-26 continuation shelf lost a context")
    continuations_by_prefix: dict[str, list[object]] = defaultdict(list)
    for row in continuations:
        replay_id = str(_field(row, "presentation_replay_id"))
        _require(replay_id in prefix_by_replay_id,
                 "continuation has no occurrence checkpoint parent")
        prefix = prefix_by_replay_id[replay_id]
        context_id = str(_field(row, "context_id"))
        _require(
            bool(_field(prefix, "materialized"))
            and bool(_field(prefix, "collapsed_boundary_ready"))
            and context_id in contexts
            and str(_field(row, "presentation_id"))
            == str(_field(prefix, "presentation_id"))
            and str(_field(row, "authority"))
            == str(_field(prefix, "authority")),
            "continuation entered the old tail from an invalid prefix",
        )
        continuations_by_prefix[replay_id].append(row)
        _check_continuation_state(
            base, row, contexts[context_id],
            protected_occurrence_id=protected_occurrence_id,
            anchor_occurrence_ids=anchor_occurrence_ids,
        )
    expected_prefix_ids = {
        _identifier(row, "replay_id") for row in rows
        if bool(_field(row, "materialized"))
        and bool(_field(row, "collapsed_boundary_ready"))
    }
    _require(set(continuations_by_prefix) == expected_prefix_ids
             and all({str(_field(row, "context_id")) for row in values}
                     == set(contexts)
                     and len(values) == 12
                     for values in continuations_by_prefix.values()),
             "conditional 12-context continuation product is incomplete")
    k4_ids = {str(_field(row, "presentation_id")) for row in continuations
              if bool(_field(row, "k4_committed"))}
    success = tuple(row for row in continuations
                    if bool(_field(row, "coordinate_success")))
    _require(
        int(_field(replay, "source_ready_count", len(producer_source_ready)))
        == len(producer_source_ready)
        and int(_field(replay, "materialized_count", len(materialized_ids)))
        == len(materialized_ids)
        and int(_field(replay, "k4_commit_count", len(k4_ids))) == len(k4_ids)
        and int(_field(replay, "success_count", len(success))) == len(success),
        "replay aggregate counts do not match its literal rows",
    )
    return {
        "prefix_replay_count": len(rows),
        "source_ready_count": len(producer_source_ready),
        "materialized_count": len(materialized_ids),
        "k4_commit_count": len(k4_ids),
        "success_count": len(success),
        "continuation_count": len(continuations),
    }


def _source_occurrence_ids(base: object) -> tuple[str, frozenset[str]]:
    bindings = _rows(base, "source_owner_bindings")
    protected = _field(base, "protected_m_witness")
    protected_upstream = str(_field(
        base, "protected_source_occurrence_id",
        stable_digest(("plan27-protected-source", protected.term_sha256)),
    ))
    producer_id = str(_field(base, "source_state_id", _field(base, "cut_id")))
    anchor_columns = set(fixed_anchor().indices)
    protected_id = None
    anchor_ids = set()
    for ordinal, binding in enumerate(bindings):
        witness = _field(binding, "witness")
        owners = tuple(sorted(set(_field(binding, "owners", ()))))
        origin = str(_field(binding, "origin"))
        upstream = protected_upstream if witness == protected else stable_digest({
            "schema": "plan26_source_occurrence_binding_v1",
            "source_state_id": producer_id,
            "witness_id": witness.term_sha256,
            "owners": list(_field(binding, "owners", ())),
            "origin": origin,
        })
        identifier = stable_digest({
            "schema": "plan26_grounded_occurrence_v1",
            "witness": witness.to_data(), "owners": list(owners),
            "origin": origin, "producer_id": producer_id,
            "parent_occurrence_ids": [],
            "upstream_occurrence_id": upstream, "ordinal": ordinal,
        })
        if witness == protected:
            _require(protected_id is None,
                     "source contains repeated protected occurrence")
            protected_id = identifier
        if witness.column in anchor_columns:
            anchor_ids.add(identifier)
    _require(protected_id is not None,
             "source occurrence identities lost the protected binding")
    return protected_id, frozenset(anchor_ids)


def _checkpoint_invariants(
    state: object, *, protected_occurrence_id: str,
    anchor_occurrence_ids: frozenset[str],
) -> tuple[bool, bool, tuple[int, ...]]:
    occurrences = _rows(state, "occurrences")
    ids = {str(_field(row, "occurrence_id")) for row in occurrences}
    collisions = tuple(sorted(
        column for column, count in Counter(
            _field(row, "witness").column for row in occurrences
        ).items() if count > 1
    ))
    _require(
        len(ids) == len(occurrences)
        and tuple(_field(state, "current_tensor_entries", ()))
        == tuple(term_sum(_field(row, "witness") for row in occurrences))
        and tuple(_field(state, "source_tensor_entries", ()))
        == tuple(_field(state, "current_tensor_entries", ())),
        "grounding checkpoint is not an exact distinct-occurrence state",
    )
    return (
        protected_occurrence_id in ids,
        anchor_occurrence_ids <= ids,
        collisions,
    )


def _check_prefix_state(
    row: object, *, presentation: object, source: Sequence[TermWitness],
    target: TermWitness, r2: TermWitness, protected_occurrence_id: str,
    anchor_occurrence_ids: frozenset[str],
) -> None:
    ready = bool(_field(row, "source_ready"))
    materialized = bool(_field(row, "materialized"))
    applicable = bool(_field(row, "occurrence_applicable"))
    boundary_ready = bool(_field(row, "collapsed_boundary_ready"))
    checkpoint = _field(row, "checkpoint")
    stages = _rows(row, "stages")
    _require(not materialized or ready,
             "materialized replay was not externally source-ready")
    if not materialized:
        _require(not applicable and not boundary_ready,
                 "failed occurrence replay crossed a later gate")
        return
    _require(
        applicable and checkpoint is not None and _field(row, "first_failure") is None
        and not tuple(_field(row, "missing_witness_ids", ()))
        and stages,
        "materialized replay lacks its exact occurrence derivation",
    )
    protected, anchor, collisions = _checkpoint_invariants(
        checkpoint, protected_occurrence_id=protected_occurrence_id,
        anchor_occurrence_ids=anchor_occurrence_ids,
    )
    occurrences = _rows(checkpoint, "occurrences")
    target_id = str(_field(row, "target_occurrence_id"))
    target_rows = tuple(value for value in occurrences
                        if str(_field(value, "occurrence_id")) == target_id)
    _require(
        len(target_rows) == 1
        and _field(target_rows[0], "witness") == target
        and str(_field(target_rows[0], "producer_id"))
        == str(_field(presentation, "relation_id"))
        and bool(_field(row, "protected_m_preserved")) == protected
        and bool(_field(row, "anchor_preserved")) == anchor
        and tuple(_field(row, "collision_columns", ())) == collisions
        and not collisions and protected and anchor
        and boundary_ready
        == any(_field(value, "witness") == r2 for value in occurrences)
        and str(_field(stages[-1], "after_state_id"))
        == str(_field(checkpoint, "state_id")),
        "materialization checkpoint failed target/owner/boundary replay",
    )
    _require(
        tuple(_field(checkpoint, "source_tensor_entries", ()))
        == tuple(term_sum(source)),
        "materialized checkpoint changed the frozen source tensor",
    )


def _check_continuation_state(
    base: object, row: object, context: object, *,
    protected_occurrence_id: str, anchor_occurrence_ids: frozenset[str],
) -> None:
    stages = _rows(row, "stages")
    collapsed_id = _identifier(_field(base, "collapsed_operation"),
                               "operation_id", "relation_id")
    expected_stage_ids = [collapsed_id]
    if len(stages) >= 2:
        expected_stage_ids.append(str(_field(context, "chart_operation_id")))
    if len(stages) >= 3:
        expected_stage_ids.append(_identifier(
            _field(base, "repair_operation"), "operation_id", "relation_id",
        ))
    _require(
        1 <= len(stages) <= 3
        and [str(_field(stage, "operation_id")) for stage in stages]
        == expected_stage_ids,
        "continuation reordered or replaced the frozen K4/chart/repair tail",
    )
    applied = [str(_field(stage, "reason")) == "applied"
               and _field(stage, "after_state_id") is not None
               for stage in stages]
    k4_committed = applied[0]
    final_state = _field(row, "final_state")
    success = bool(
        len(stages) == 3 and all(applied) and final_state is not None
    )
    if final_state is not None:
        protected, anchor, collisions = _checkpoint_invariants(
            final_state, protected_occurrence_id=protected_occurrence_id,
            anchor_occurrence_ids=anchor_occurrence_ids,
        )
        success = bool(success and protected and anchor and not collisions
                       and not tuple(_field(final_state,
                                            "remaining_resources", ())))
        _require(str(_field(stages[-1], "after_state_id"))
                 == str(_field(final_state, "state_id")) or not applied[-1],
                 "continuation final state is not its final applied stage")
    _require(
        bool(_field(row, "k4_committed")) == k4_committed
        and bool(_field(row, "coordinate_success")) == success
        and (_field(row, "first_failure") is None) == success,
        "continuation success/K4 flag was not rebuilt from exact stages",
    )


class SimpleSourceProxy:
    """Expose raw source bindings to the generic source helper only."""

    def __init__(self, handoff: object):
        self.source_terms = tuple(
            row.witness for row in _rows(
                _base_handoff(handoff), "source_owner_bindings",
            )
        )


_STRATA = (
    "depth_three", "alphabet_hole", "peak_only", "interface_conflict",
    "no_target_rooted_two_hop_path",
)

_RECOMMENDATIONS = {
    "P": "plan28_resume_target_rooted_two_supplier_cursor",
    "A": "plan28_integrate_complete_cominimal_two_supplier_routes",
    "B": "plan28_solve_two_supplier_post_k4_frontier",
    "C": "plan28_solve_two_supplier_collapsed_k4_input_frontier",
    "D": "plan28_resolve_two_supplier_occurrence_materialization_frontier",
    "E": "plan28_add_one_third_demand_indexed_supplier_layer",
    "F": "plan28_test_one_measured_peak_ceiling_increase",
    "G": "plan28_synthesize_one_exact_missing_interface_atom",
    "H": "plan28_resolve_smallest_two_supplier_interface_conflict",
    "I": "plan28_replace_blind_depth_with_demand_targeted_atom_alphabet",
}


def _analysis_ambiguities(
    presentations: object, replay: object,
) -> tuple[dict[str, object], ...]:
    presentation_by_id = {
        _identifier(row, "presentation_id", "join_id"): row
        for row in _presentation_rows(presentations)
    }
    groups: dict[str, list[object]] = defaultdict(list)
    for row in _rows(replay, "prefix_replays", "replays"):
        state = _field(row, "checkpoint")
        if state is None or not bool(_field(row, "materialized")):
            continue
        target_occurrence_id = str(_field(row, "target_occurrence_id", ""))
        target_producers = tuple(sorted(str(_field(item, "producer_id", ""))
                                        for item in _rows(state, "occurrences")
                                        if str(_field(item, "occurrence_id", ""))
                                        == target_occurrence_id))
        _require(target_producers == (str(_field(row, "relation_id")),),
                 "ambiguity checkpoint lost designated target provenance")
        key = stable_digest({
            "schema": "plan27_same_boundary_state_v1",
            "target_relation_id": str(_field(row, "relation_id", "")),
            "target_producer_ids": list(target_producers),
            "terms": sorted((
                _field(item, "witness").term_sha256,
                list(_field(item, "owners", ())),
            ) for item in _rows(state, "occurrences")),
            "remaining_resources": list(_field(
                state, "remaining_resources", (),
            )),
            "used_resources": list(_field(state, "used_resources", ())),
            "boundary_entries": [list(item) for item in _field(
                state, "boundary_entries", (),
            )],
            "goal_pairs": [list(item) for item in _field(
                state, "goal_pairs", (),
            )],
            "formal_discharged": bool(_field(
                state, "formal_discharged", False,
            )),
        })
        groups[key].append(row)
    output = []
    for state_key, rows in sorted(groups.items()):
        presentation_ids = tuple(sorted({str(_field(
            row, "presentation_id",
        )) for row in rows}))
        if len(presentation_ids) < 2:
            continue
        replay_ids = tuple(sorted(_identifier(row, "replay_id") for row in rows))
        preimages = tuple(sorted((
            _identifier(row, "replay_id"),
            str(_field(row, "presentation_id")),
        ) for row in rows))
        preimage_pairs = tuple(
            (*left, *right)
            for left_index, left in enumerate(preimages)
            for right in preimages[left_index + 1:]
            if left[1] != right[1]
        )
        for _left_replay, left_id, _right_replay, right_id in preimage_pairs:
            _require(left_id in presentation_by_id and right_id in presentation_by_id,
                     "ambiguity preimage names an unknown presentation")
            left = presentation_by_id[left_id]
            right = presentation_by_id[right_id]
            left_delta = (
                tuple(term_sum(_field(left, "external_produced_terms", ()))),
                tuple(term_sum(_field(left, "external_required_terms", ()))),
            )
            right_delta = (
                tuple(term_sum(_field(right, "external_produced_terms", ()))),
                tuple(term_sum(_field(right, "external_required_terms", ()))),
            )
            _require(left_delta[0] == left_delta[1]
                     and right_delta[0] == right_delta[1],
                     "ambiguity signed preimage difference is nonzero")
        authorities = tuple(sorted({str(_field(row, "authority"))
                                    for row in rows}))
        paths = {
            tuple(str(_field(stage, "operation_id"))
                  for stage in _rows(row, "stages"))
            for row in rows
        }
        if len(authorities) > 1:
            classification = "atomic_versus_sequential_comparison"
        elif len(paths) == 1:
            classification = "provenance_alias"
        elif authorities == ("sequential",) and len({
            tuple(sorted(Counter(path).items())) for path in paths
        }) == 1:
            classification = "order_only_sequential_ambiguity"
        else:
            classification = "nontrivial_critical_pair"
        output.append({
            "state_key": state_key, "presentation_ids": presentation_ids,
            "replay_ids": replay_ids, "preimage_pairs": preimage_pairs,
            "authorities": authorities,
            "classification": classification, "exact_difference_zero": True,
        })
    return tuple(output)


def _analysis_populations(
    interfaces: object, schedule: object, presentations: object, replay: object,
    ambiguities: Sequence[Mapping[str, object]],
) -> dict[str, int]:
    prefixes = _rows(replay, "prefix_replays", "replays")
    continuations = _rows(replay, "continuations")
    return {
        "D": len(_rows(interfaces, "interfaces")),
        "A": len(_rows(schedule, "root_presentations")),
        "Q": len(_presentation_rows(presentations)),
        "S": len({str(_field(row, "presentation_id")) for row in prefixes
                  if bool(_field(row, "source_ready"))}),
        "M": len({str(_field(row, "presentation_id")) for row in prefixes
                  if bool(_field(row, "materialized"))}),
        "K": len({str(_field(row, "presentation_id"))
                  for row in continuations if bool(_field(row, "k4_committed"))}),
        "Z": sum(bool(_field(row, "coordinate_success"))
                 for row in continuations),
        "L": sum(row["classification"] == "nontrivial_critical_pair"
                 for row in ambiguities),
    }


def _analysis_residuals(
    interfaces: object, presentations: object, replay: object,
) -> tuple[dict[str, object], ...]:
    baselines = {
        str(_field(row, "demand_id")): tuple(sorted(
            witness.term_sha256 for witness in _field(
                row, "missing_companions", (),
            )
        )) for row in _rows(interfaces, "interfaces")
    }
    producer_ids = frozenset(
        witness.term_sha256 for service in _rows(interfaces, "services")
        for witness in _field(_operation(service), "produced_terms", ())
    )
    raw = []
    for row in _presentation_rows(presentations):
        failure = _field(row, "first_failure")
        if failure is None:
            continue
        missing = tuple(sorted(witness.term_sha256 for witness in _field(
            row, "missing_source_terms", (),
        )))
        collisions = tuple(_field(row, "collision_columns", ()))
        peak_excess = max(0, int(_field(row, "peak_weight", 0)) - 32)
        raw.append({
            "source_id": _composition_residual_source_id(row),
            "relation_id": str(_field(row, "relation_id")),
            "demand_id": str(_field(row, "demand_id")),
            "authority": str(_field(row, "authority")),
            "first_failure": str(failure), "missing": missing,
            "collisions": collisions, "peak_excess": peak_excess,
            "cost": (2, len(missing), len(collisions), peak_excess, 1),
        })
    presentation_by_id = {
        _identifier(row, "presentation_id", "join_id"): row
        for row in _presentation_rows(presentations)
    }
    for row in _rows(replay, "prefix_replays", "replays"):
        materialized = bool(_field(row, "materialized"))
        boundary_ready = bool(_field(row, "collapsed_boundary_ready"))
        if materialized and boundary_ready:
            continue
        raw.append({
            "source_id": _identifier(row, "replay_id"),
            "relation_id": str(_field(row, "relation_id", "")),
            "demand_id": str(_field(row, "demand_id", "")),
            "authority": str(_field(row, "authority", "")),
            "first_failure": (
                str(_field(row, "collapsed_boundary_failure",
                           "exact_r2_absent")) if materialized
                else str(_field(row, "first_failure", ""))
            ),
            "missing": (() if materialized else tuple(sorted(
                _field(row, "missing_witness_ids", ()),
            ))),
            "collisions": tuple(_field(row, "collision_columns", ())),
            "peak_excess": int(_field(row, "peak_excess", 0) or 0),
            "cost": tuple(_field(row, "cost", ())),
        })
    for row in _rows(replay, "continuations"):
        if bool(_field(row, "coordinate_success")):
            continue
        presentation = presentation_by_id.get(str(_field(
            row, "presentation_id", "",
        )))
        raw.append({
            "source_id": _identifier(row, "continuation_id"),
            "relation_id": "" if presentation is None else str(_field(
                presentation, "relation_id", "",
            )),
            "demand_id": "" if presentation is None else str(_field(
                presentation, "demand_id", "",
            )),
            "authority": str(_field(row, "authority", "")),
            "first_failure": str(_field(row, "first_failure", "")),
            "missing": tuple(sorted(_field(row, "missing_witness_ids", ()))),
            "collisions": tuple(_field(row, "collision_columns", ())),
            "peak_excess": int(_field(row, "peak_excess", 0) or 0),
            "cost": (2, 0, 0, 0, 1),
        })
    output = []
    for row in raw:
        baseline = Counter(baselines.get(str(row["demand_id"]), ()))
        missing_counter = Counter(row["missing"])
        improvement = bool(
            baseline and missing_counter != baseline
            and not (missing_counter - baseline)
        )
        failure = str(row["first_failure"])
        missing = tuple(row["missing"])
        collisions = tuple(row["collisions"])
        peak_excess = int(row["peak_excess"])
        if peak_excess > 0 and not missing and not collisions:
            stratum = "peak_only"
        elif missing:
            stratum = ("depth_three" if all(value in producer_ids
                                            for value in missing)
                       else "alphabet_hole")
        elif collisions or any(word in failure for word in (
            "target", "protected", "anchor", "owner", "cycle", "circular",
            "resource", "collision", "provenance", "multiplicity", "essential",
        )):
            stratum = "interface_conflict"
        else:
            stratum = "no_target_rooted_two_hop_path"
        cost = tuple(row["cost"]) or (
            2, len(missing), len(collisions), peak_excess,
            0 if improvement else 1,
        )
        enriched = {
            **row, "strict_improvement": improvement,
            "steering_stratum": stratum, "cost": cost,
        }
        semantic = _residual_semantic(enriched)
        enriched["residual_id"] = _residual_identity(
            str(enriched["source_id"]), semantic,
        )
        output.append(enriched)
    return tuple(output)


def _residual_semantic(row: Mapping[str, object] | object) -> tuple[object, ...]:
    missing = tuple(row["missing"]) if isinstance(row, Mapping) else tuple(
        _field(row, "missing_witness_ids", ())
    )
    return (
        str(row["relation_id"] if isinstance(row, Mapping)
            else _field(row, "relation_id", "")),
        str(row["demand_id"] if isinstance(row, Mapping)
            else _field(row, "demand_id", "")),
        str(row["authority"] if isinstance(row, Mapping)
            else _field(row, "authority", "")),
        str(row["first_failure"] if isinstance(row, Mapping)
            else _field(row, "first_failure", "")),
        tuple(sorted(missing)),
        tuple(row["collisions"] if isinstance(row, Mapping)
              else _field(row, "collision_columns", ())),
        int(row["peak_excess"] if isinstance(row, Mapping)
            else _field(row, "peak_excess", 0)),
        bool(row["strict_improvement"] if isinstance(row, Mapping)
             else _field(row, "strict_improvement", False)),
        str(row["steering_stratum"] if isinstance(row, Mapping)
            else _field(row, "steering_stratum", "")),
        tuple(row["cost"] if isinstance(row, Mapping)
              else _field(row, "cost", ())),
    )


def _residual_identity(
    source_id: str, semantic: tuple[object, ...],
) -> str:
    """Independently bind one analysis residual to its literal source row."""

    _require(_valid_id(source_id), "analysis residual source identity is invalid")
    (relation_id, demand_id, authority, first_failure, missing, collisions,
     peak_excess, strict, stratum, cost) = semantic
    return stable_digest({
        "schema": "plan27_supplier_residual_v1",
        "source_id": source_id,
        "relation_id": relation_id,
        "demand_id": demand_id,
        "authority": authority,
        "first_failure": first_failure,
        "missing_witness_ids": missing,
        "collision_columns": collisions,
        "peak_excess": peak_excess,
        "strict_improvement": strict,
        "steering_stratum": stratum,
        "cost": cost,
    })


def _composition_residual_source_id(presentation: object) -> str:
    """Rebuild the composition-residual ID from the checked presentation."""

    missing_counter = tuple(sorted(Counter(
        witness.term_sha256 for witness in _field(
            presentation, "missing_source_terms", (),
        )
    ).items()))
    values = {
        "presentation_id": _identifier(
            presentation, "presentation_id", "join_id",
        ),
        "demand_id": str(_field(presentation, "demand_id")),
        "authority": str(_field(presentation, "authority")),
        "first_failure": str(_field(presentation, "first_failure")),
        "missing_source_counter": missing_counter,
        "collision_columns": tuple(_field(
            presentation, "collision_columns", (),
        )),
    }
    return stable_digest({
        "schema": "plan27_composition_residual_v1", **values,
    })


def _co_minimal(rows: Sequence[Mapping[str, object]]) -> tuple[
    Mapping[str, object], ...
]:
    groups: dict[tuple[object, ...], list[Mapping[str, object]]] = defaultdict(list)
    for row in rows:
        groups[(row["relation_id"], row["demand_id"], row["authority"],
                row["first_failure"], row["missing"], row["collisions"])].append(row)
    output = []
    for values in groups.values():
        for row in values:
            cost = tuple(row["cost"])
            dominated = any(
                other is not row and len(tuple(other["cost"])) == len(cost)
                and all(left <= right for left, right
                        in zip(tuple(other["cost"]), cost))
                and any(left < right for left, right
                        in zip(tuple(other["cost"]), cost))
                for other in values
            )
            if not dominated:
                output.append(row)
    return tuple(output)


def _json_key(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _count_key(
    connection: sqlite3.Connection, table: str, key: str, count: int = 1,
) -> None:
    connection.execute(
        f"INSERT INTO {table}(semantic,row_count) VALUES(?,?) "
        "ON CONFLICT(semantic) DO UPDATE SET "
        "row_count=row_count+excluded.row_count",
        (key, count),
    )


def _check_analysis_spooled(
    interfaces: object, schedule: object, presentations: object,
    replay: object, analysis: object, *, connection: sqlite3.Connection,
) -> dict[str, object]:
    """Rebuild populations, residual fronts, and ambiguities on disk."""

    presentation_rows = _presentation_rows(presentations)
    prefixes = _rows(replay, "prefix_replays", "replays")
    continuations = _rows(replay, "continuations")
    actual_residuals = _rows(analysis, "residuals")
    actual_frontier = _rows(analysis, "frontier")
    actual_ambiguities = _rows(
        analysis, "ambiguities", "discovery_relations",
    )
    _require(
        bool(getattr(presentation_rows, "is_spooled", False))
        and callable(getattr(prefixes, "iter_parent", None))
        and callable(getattr(continuations, "iter_parent", None))
        and callable(getattr(actual_residuals, "iter_parent", None)),
        "streamed analysis checker lost a repeatable exact row view",
    )
    connection.executescript(
        "DROP TABLE IF EXISTS checker_expected_residuals;"
        "DROP TABLE IF EXISTS checker_expected_frontier;"
        "DROP TABLE IF EXISTS checker_actual_residuals;"
        "DROP TABLE IF EXISTS checker_actual_frontier;"
        "DROP TABLE IF EXISTS checker_ambiguity_preimages;"
        "DROP TABLE IF EXISTS checker_expected_ambiguities;"
        "DROP TABLE IF EXISTS checker_actual_ambiguities;"
        "CREATE TEMP TABLE checker_expected_residuals("
        "semantic TEXT PRIMARY KEY, "
        "group_key TEXT NOT NULL, "
        "cost TEXT NOT NULL, stratum TEXT NOT NULL, strict INTEGER NOT NULL, "
        "row_count INTEGER NOT NULL);"
        "CREATE TEMP TABLE checker_expected_residual_coordinates("
        "residual_id BLOB NOT NULL,source_id BLOB NOT NULL,"
        "row_count INTEGER NOT NULL,PRIMARY KEY(residual_id,source_id)"
        ") WITHOUT ROWID;"
        "CREATE TEMP TABLE checker_expected_frontier("
        "semantic TEXT PRIMARY KEY, "
        "row_count INTEGER NOT NULL);"
        "CREATE TEMP TABLE checker_actual_residuals("
        "semantic TEXT PRIMARY KEY, "
        "row_count INTEGER NOT NULL);"
        "CREATE TEMP TABLE checker_actual_residual_coordinates("
        "residual_id BLOB NOT NULL,source_id BLOB NOT NULL,"
        "row_count INTEGER NOT NULL,PRIMARY KEY(residual_id,source_id)"
        ") WITHOUT ROWID;"
        "CREATE TEMP TABLE checker_actual_frontier("
        "semantic TEXT PRIMARY KEY, "
        "row_count INTEGER NOT NULL);"
        "CREATE TEMP TABLE checker_actual_frontier_ids("
        "residual_id BLOB PRIMARY KEY);"
        "CREATE TEMP TABLE checker_ambiguity_preimages("
        "ordinal INTEGER PRIMARY KEY,state_key TEXT NOT NULL, "
        "replay_id TEXT NOT NULL, "
        "presentation_id TEXT NOT NULL, authority TEXT NOT NULL, "
        "path TEXT NOT NULL);"
        "CREATE TEMP TABLE checker_expected_ambiguities("
        "semantic TEXT PRIMARY KEY, "
        "row_count INTEGER NOT NULL);"
        "CREATE TEMP TABLE checker_actual_ambiguities("
        "semantic TEXT PRIMARY KEY, "
        "row_count INTEGER NOT NULL);"
    )
    baselines = {
        str(_field(row, "demand_id")): tuple(sorted(
            witness.term_sha256 for witness in _field(
                row, "missing_companions", (),
            )
        )) for row in _rows(interfaces, "interfaces")
    }
    producer_ids = frozenset(
        witness.term_sha256 for service in _rows(interfaces, "services")
        for witness in _field(_operation(service), "produced_terms", ())
    )

    def emit(raw: Mapping[str, object]) -> None:
        demand_id = str(raw["demand_id"])
        baseline = Counter(baselines.get(demand_id, ()))
        missing = tuple(raw["missing"])
        missing_counter = Counter(missing)
        declared_improvement = raw.get("strict_improvement")
        improvement = (
            bool(declared_improvement) if declared_improvement is not None
            else bool(
                baseline and missing_counter != baseline
                and not (missing_counter - baseline)
            )
        )
        failure = str(raw["first_failure"])
        collisions = tuple(raw["collisions"])
        peak_excess = int(raw["peak_excess"])
        declared_stratum = str(raw.get("steering_stratum", ""))
        if declared_stratum:
            _require(declared_stratum in _STRATA,
                     "residual declares an unknown steering stratum")
            stratum = declared_stratum
        elif peak_excess > 0 and not missing and not collisions:
            stratum = "peak_only"
        elif missing:
            stratum = ("depth_three" if all(value in producer_ids
                                             for value in missing)
                       else "alphabet_hole")
        elif collisions or any(word in failure for word in (
            "target", "protected", "anchor", "owner", "cycle", "circular",
            "resource", "collision", "provenance", "multiplicity", "essential",
        )):
            stratum = "interface_conflict"
        else:
            stratum = "no_target_rooted_two_hop_path"
        cost = tuple(raw["cost"]) or (
            2, len(missing), len(collisions), peak_excess,
            0 if improvement else 1,
        )
        row = {
            **raw, "strict_improvement": improvement,
            "steering_stratum": stratum, "cost": cost,
        }
        semantic = _json_key(_residual_semantic(row))
        source_id = str(raw["source_id"])
        residual_id = _residual_identity(
            source_id, _residual_semantic(row),
        )
        group_key = _json_key((
            str(raw["relation_id"]), demand_id, str(raw["authority"]),
            failure, tuple(sorted(missing)), collisions,
        ))
        connection.execute(
            "INSERT INTO checker_expected_residuals"
            "(semantic,group_key,cost,stratum,strict,row_count) "
            "VALUES(?,?,?,?,?,1) ON CONFLICT(semantic) DO UPDATE SET "
            "row_count=row_count+1",
            (semantic, group_key, _json_key(cost), stratum, int(improvement)),
        )
        connection.execute(
            "INSERT INTO checker_expected_residual_coordinates "
            "VALUES(?,?,1) ON CONFLICT(residual_id,source_id) DO UPDATE SET "
            "row_count=row_count+1",
            (_packed_identifier(residual_id), _packed_identifier(source_id)),
        )

    authority_names = (
        "sequential", "atomic_pair_plus_service", "fully_atomic",
    )
    authority_populations = {
        name: Counter({key: 0 for key in ("Q", "S", "M", "K", "Z")})
        for name in authority_names
    }
    for row in _grouped_stream(presentation_rows):
        row_authority = str(_field(row, "authority"))
        _require(row_authority in authority_populations,
                 "analysis input has an unknown presentation authority")
        authority_populations[row_authority]["Q"] += 1
        failure = _field(row, "first_failure")
        if failure is None:
            continue
        missing = tuple(sorted(witness.term_sha256 for witness in _field(
            row, "missing_source_terms", (),
        )))
        collisions = tuple(_field(row, "collision_columns", ()))
        peak_excess = max(0, int(_field(row, "peak_weight", 0)) - 32)
        emit({
            "source_id": _composition_residual_source_id(row),
            "relation_id": str(_field(row, "relation_id")),
            "demand_id": str(_field(row, "demand_id")),
            "authority": str(_field(row, "authority")),
            "first_failure": str(failure), "missing": missing,
            "collisions": collisions, "peak_excess": peak_excess,
            "cost": (2, len(missing), len(collisions), peak_excess, 1),
        })
    ambiguity_preimage_ordinal = 0
    source_count = materialized_count = 0
    prefix_parent: str | None = None
    prefix_authority: str | None = None
    parent_source_ready = parent_materialized = False

    def flush_prefix_population() -> None:
        nonlocal source_count, materialized_count
        source_count += int(parent_source_ready)
        materialized_count += int(parent_materialized)
        assert prefix_authority is not None
        authority_populations[prefix_authority]["S"] += int(
            parent_source_ready
        )
        authority_populations[prefix_authority]["M"] += int(
            parent_materialized
        )

    for row in _grouped_stream(prefixes):
        presentation_id = str(_field(row, "presentation_id", ""))
        if prefix_parent is not None and presentation_id != prefix_parent:
            flush_prefix_population()
            parent_source_ready = parent_materialized = False
            prefix_authority = None
        prefix_parent = presentation_id
        row_authority = str(_field(row, "authority"))
        _require(row_authority in authority_populations,
                 "prefix has an unknown authority")
        if prefix_authority is not None:
            _require(prefix_authority == row_authority,
                     "one prefix fibre mixes authorities")
        prefix_authority = row_authority
        parent_source_ready |= bool(_field(row, "source_ready"))
        parent_materialized |= bool(_field(row, "materialized"))
        materialized = bool(_field(row, "materialized"))
        boundary_ready = bool(_field(row, "collapsed_boundary_ready"))
        if not (materialized and boundary_ready):
            emit({
                "source_id": _identifier(row, "replay_id"),
                "relation_id": str(_field(row, "relation_id", "")),
                "demand_id": str(_field(row, "demand_id", "")),
                "authority": str(_field(row, "authority", "")),
                "first_failure": (
                    str(_field(row, "collapsed_boundary_failure",
                               "exact_r2_absent")) if materialized
                    else str(_field(row, "first_failure", ""))
                ),
                "missing": (() if materialized else tuple(sorted(
                    _field(row, "missing_witness_ids", ()),
                ))),
                "collisions": tuple(_field(row, "collision_columns", ())),
                "peak_excess": int(_field(row, "peak_excess", 0) or 0),
                "cost": tuple(_field(row, "cost", ())),
            })

        state = _field(row, "checkpoint")
        if state is None or not materialized:
            continue
        target_occurrence_id = str(_field(row, "target_occurrence_id", ""))
        target_producers = tuple(sorted(
            str(_field(item, "producer_id", ""))
            for item in _rows(state, "occurrences")
            if str(_field(item, "occurrence_id", ""))
            == target_occurrence_id
        ))
        _require(target_producers == (str(_field(row, "relation_id")),),
                 "ambiguity checkpoint lost designated target provenance")
        state_key = stable_digest({
            "schema": "plan27_same_boundary_state_v1",
            "target_relation_id": str(_field(row, "relation_id", "")),
            "target_producer_ids": list(target_producers),
            "terms": sorted((
                _field(item, "witness").term_sha256,
                list(_field(item, "owners", ())),
            ) for item in _rows(state, "occurrences")),
            "remaining_resources": list(_field(
                state, "remaining_resources", (),
            )),
            "used_resources": list(_field(state, "used_resources", ())),
            "boundary_entries": [list(item) for item in _field(
                state, "boundary_entries", (),
            )],
            "goal_pairs": [list(item) for item in _field(
                state, "goal_pairs", (),
            )],
            "formal_discharged": bool(_field(
                state, "formal_discharged", False,
            )),
        })
        connection.execute(
            "INSERT INTO checker_ambiguity_preimages VALUES(?,?,?,?,?,?)",
            (ambiguity_preimage_ordinal, state_key,
             _identifier(row, "replay_id"), presentation_id,
             str(_field(row, "authority")), _json_key(tuple(
                 str(_field(stage, "operation_id"))
                 for stage in _rows(row, "stages")
             ))),
        )
        ambiguity_preimage_ordinal += 1
    if prefix_parent is not None:
        flush_prefix_population()

    presentation_iterator: object | None = None
    current_presentation: object | None = None

    def advance_presentation(wanted_id: str) -> object:
        nonlocal current_presentation, presentation_iterator
        if presentation_iterator is None:
            presentation_iterator = iter(_grouped_stream(presentation_rows))
            current_presentation = next(presentation_iterator, None)
        while current_presentation is not None and _identifier(
            current_presentation, "presentation_id", "join_id",
        ) != wanted_id:
            assert presentation_iterator is not None
            current_presentation = next(presentation_iterator, None)
        _require(current_presentation is not None,
                 "continuation names a non-streamed presentation")
        return current_presentation

    previous_presentation_id = ""
    previous_presentation: object | None = None
    continuation_parent: str | None = None
    continuation_authority: str | None = None
    parent_k4 = False
    k4_count = z_count = 0

    def flush_continuation_population() -> None:
        nonlocal k4_count
        k4_count += int(parent_k4)
        assert continuation_authority is not None
        authority_populations[continuation_authority]["K"] += int(parent_k4)

    for row in _grouped_stream(continuations):
        presentation_id = str(_field(row, "presentation_id", ""))
        if (continuation_parent is not None
                and presentation_id != continuation_parent):
            flush_continuation_population()
            parent_k4 = False
            continuation_authority = None
        continuation_parent = presentation_id
        row_authority = str(_field(row, "authority"))
        _require(row_authority in authority_populations,
                 "continuation has an unknown authority")
        if continuation_authority is not None:
            _require(continuation_authority == row_authority,
                     "one continuation fibre mixes authorities")
        continuation_authority = row_authority
        parent_k4 |= bool(_field(row, "k4_committed"))
        coordinate_success = bool(_field(row, "coordinate_success"))
        z_count += int(coordinate_success)
        authority_populations[row_authority]["Z"] += int(coordinate_success)
        if coordinate_success:
            continue
        if presentation_id != previous_presentation_id:
            previous_presentation = advance_presentation(presentation_id)
            previous_presentation_id = presentation_id
        assert previous_presentation is not None
        presentation = previous_presentation
        emit({
            "source_id": _identifier(row, "continuation_id"),
            "relation_id": str(_field(presentation, "relation_id", "")),
            "demand_id": str(_field(presentation, "demand_id", "")),
            "authority": str(_field(row, "authority", "")),
            "first_failure": str(_field(row, "first_failure", "")),
            "missing": tuple(sorted(_field(
                row, "missing_witness_ids", (),
            ))),
            "collisions": tuple(_field(row, "collision_columns", ())),
            "peak_excess": int(_field(row, "peak_excess", 0) or 0),
            "cost": (2, 0, 0, 0, 1),
        })
    if continuation_parent is not None:
        flush_continuation_population()
    close_presentations = getattr(presentation_iterator, "close", None)
    if callable(close_presentations):
        close_presentations()
    residual_rows_so_far = int(connection.execute(
        "SELECT COALESCE(SUM(row_count),0) "
        "FROM checker_expected_residuals"
    ).fetchone()[0])
    if residual_rows_so_far == 0 and len(presentation_rows) == 0:
        for interface in _rows(interfaces, "interfaces", "demands"):
            synthetic_source = {
                "relation_id": str(_field(interface, "relation_id")),
                "demand_id": str(_field(interface, "demand_id")),
                "first_failure": "no_target_rooted_two_hop_path",
                "strict_improvement": False,
                "steering_stratum": "no_target_rooted_two_hop_path",
            }
            source_id = stable_digest(tuple(sorted(
                (str(key), value) for key, value in synthetic_source.items()
            )))
            emit({
                **synthetic_source, "source_id": source_id,
                "authority": "", "missing": (), "collisions": (),
                "peak_excess": 0, "cost": (),
            })
    expected_residual_count, expected_coordinate_count = \
        _finalize_checker_tables(connection, {
        "checker_expected_residuals": (
            (), (("group_key", "semantic"),),
        ),
        "checker_expected_residual_coordinates": ((), ()),
    })
    _require(
        int(connection.execute(
            "SELECT COALESCE(sum(row_count),0) FROM "
            "checker_expected_residual_coordinates"
        ).fetchone()[0])
        == int(connection.execute(
            "SELECT COALESCE(sum(row_count),0) FROM "
            "checker_expected_residuals"
        ).fetchone()[0]),
        "expected residual provenance count differs from semantic count",
    )

    source_rows = connection.execute(
        "SELECT group_key,semantic,cost,stratum,strict,sum(row_count) "
        "FROM checker_expected_residuals "
        "GROUP BY group_key,semantic,cost,stratum,strict "
        "ORDER BY group_key,semantic"
    )
    strata: Counter[str] = Counter()
    any_improvement = False
    frontier_count = 0
    for _group_key, values_iter in groupby(source_rows, key=lambda row: row[0]):
        values = tuple(values_iter)
        for _key, semantic, cost_json, stratum, strict, count in values:
            cost = tuple(json.loads(str(cost_json)))
            dominated = any(
                other_semantic != semantic
                and len(tuple(json.loads(str(other_cost)))) == len(cost)
                and all(left <= right for left, right in zip(
                    tuple(json.loads(str(other_cost))), cost,
                ))
                and any(left < right for left, right in zip(
                    tuple(json.loads(str(other_cost))), cost,
                ))
                for _other_key, other_semantic, other_cost,
                _other_stratum, _other_strict, _other_count in values
            )
            if dominated:
                continue
            _count_key(
                connection, "checker_expected_frontier",
                str(semantic), int(count),
            )
            frontier_count += int(count)
            strata[str(stratum)] += int(count)
            any_improvement |= bool(strict)

    for row in actual_residuals:
        _count_key(
            connection, "checker_actual_residuals",
            _json_key(_residual_semantic(row)),
        )
        actual_source_id = str(_field(row, "source_id", ""))
        actual_residual_id = _identifier(row, "residual_id")
        _require(
            actual_residual_id == _residual_identity(
                actual_source_id, _residual_semantic(row),
            ),
            "analysis residual identity is not bound to its source",
        )
        connection.execute(
            "INSERT INTO checker_actual_residual_coordinates VALUES(?,?,1) "
            "ON CONFLICT(residual_id,source_id) DO UPDATE SET "
            "row_count=row_count+1",
            (_packed_identifier(actual_residual_id),
             _packed_identifier(actual_source_id)),
        )
    for row in actual_frontier:
        _count_key(
            connection, "checker_actual_frontier",
            _json_key(_residual_semantic(row)),
        )
        connection.execute(
            "INSERT INTO checker_actual_frontier_ids VALUES(?)",
            (_packed_identifier(_identifier(row, "residual_id")),),
        )
    _finalize_checker_tables(connection, {
        "checker_expected_frontier": ((), (("semantic",),)),
        "checker_actual_residuals": ((), (("semantic",),)),
        "checker_actual_residual_coordinates": ((), ()),
        "checker_actual_frontier": ((), (("semantic",),)),
        "checker_actual_frontier_ids": ((), ()),
    })
    for expected_table, actual_table, message in (
        ("checker_expected_residuals", "checker_actual_residuals",
         "analysis residual population differs from raw failed rows"),
        ("checker_expected_frontier", "checker_actual_frontier",
         "analysis dropped a co-minimal residual tie"),
    ):
        missing = connection.execute(
            f"SELECT semantic,sum(row_count) FROM {expected_table} "
            f"GROUP BY semantic EXCEPT SELECT semantic,sum(row_count) "
            f"FROM {actual_table} GROUP BY semantic LIMIT 1"
        ).fetchone()
        extra = connection.execute(
            f"SELECT semantic,sum(row_count) FROM {actual_table} "
            f"GROUP BY semantic EXCEPT SELECT semantic,sum(row_count) "
            f"FROM {expected_table} GROUP BY semantic LIMIT 1"
        ).fetchone()
        _require(missing is None and extra is None, message)

    provenance_missing = connection.execute(
        "SELECT residual_id,source_id,row_count FROM "
        "checker_expected_residual_coordinates EXCEPT SELECT "
        "residual_id,source_id,row_count FROM "
        "checker_actual_residual_coordinates LIMIT 1"
    ).fetchone()
    provenance_extra = connection.execute(
        "SELECT residual_id,source_id,row_count FROM "
        "checker_actual_residual_coordinates EXCEPT SELECT "
        "residual_id,source_id,row_count FROM "
        "checker_expected_residual_coordinates LIMIT 1"
    ).fetchone()
    _require(
        provenance_missing is None and provenance_extra is None,
        "analysis residual provenance differs from literal failed rows",
    )

    finalized_preimages, = _finalize_checker_tables(connection, {
        "checker_ambiguity_preimages": (
            (("replay_id",),), (("state_key", "replay_id"),),
        ),
    })
    _require(finalized_preimages == ambiguity_preimage_ordinal,
             "checker ambiguity preimages changed during finalization")
    ambiguity_count = 0
    l_count = 0
    for state_key, in connection.execute(
        "SELECT state_key FROM checker_ambiguity_preimages "
        "GROUP BY state_key HAVING COUNT(DISTINCT presentation_id)>=2 "
        "ORDER BY state_key"
    ):
        rows = tuple(connection.execute(
            "SELECT replay_id,presentation_id,authority,path "
            "FROM checker_ambiguity_preimages WHERE state_key=? "
            "ORDER BY replay_id", (state_key,),
        ))
        presentation_ids = tuple(sorted({str(row[1]) for row in rows}))
        replay_ids = tuple(str(row[0]) for row in rows)
        preimages = tuple((str(row[0]), str(row[1])) for row in rows)
        preimage_pairs = tuple(
            (*left, *right)
            for left_index, left in enumerate(preimages)
            for right in preimages[left_index + 1:]
            if left[1] != right[1]
        )
        for presentation_id in presentation_ids:
            presentation = _get_by_id(
                presentation_rows, presentation_id,
                "presentation_id", "join_id",
            )
            delta = (
                tuple(term_sum(_field(
                    presentation, "external_produced_terms", (),
                ))),
                tuple(term_sum(_field(
                    presentation, "external_required_terms", (),
                ))),
            )
            _require(delta[0] == delta[1],
                     "ambiguity signed preimage difference is nonzero")
        authorities = tuple(sorted({str(row[2]) for row in rows}))
        paths = {tuple(json.loads(str(row[3]))) for row in rows}
        if len(authorities) > 1:
            classification = "atomic_versus_sequential_comparison"
        elif len(paths) == 1:
            classification = "provenance_alias"
        elif authorities == ("sequential",) and len({
            tuple(sorted(Counter(path).items())) for path in paths
        }) == 1:
            classification = "order_only_sequential_ambiguity"
        else:
            classification = "nontrivial_critical_pair"
        semantic = _json_key((
            str(state_key), presentation_ids, replay_ids, preimage_pairs,
            authorities, classification, True,
        ))
        _count_key(connection, "checker_expected_ambiguities", semantic)
        ambiguity_count += 1
        l_count += int(classification == "nontrivial_critical_pair")
    for row in actual_ambiguities:
        semantic = _json_key((
            str(_field(row, "state_key")),
            tuple(_field(row, "presentation_ids", ())),
            tuple(_field(row, "replay_ids", ())),
            tuple(tuple(value) for value in _field(
                row, "preimage_pairs", (),
            )),
            tuple(_field(row, "authorities", ())),
            str(_field(row, "classification")),
            bool(_field(row, "exact_difference_zero")),
        ))
        _count_key(connection, "checker_actual_ambiguities", semantic)
    _finalize_checker_tables(connection, {
        "checker_expected_ambiguities": ((), (("semantic",),)),
        "checker_actual_ambiguities": ((), (("semantic",),)),
    })
    ambiguity_missing = connection.execute(
        "SELECT semantic,sum(row_count) FROM checker_expected_ambiguities "
        "GROUP BY semantic EXCEPT SELECT semantic,sum(row_count) FROM "
        "checker_actual_ambiguities GROUP BY semantic LIMIT 1"
    ).fetchone()
    ambiguity_extra = connection.execute(
        "SELECT semantic,sum(row_count) FROM checker_actual_ambiguities "
        "GROUP BY semantic EXCEPT SELECT semantic,sum(row_count) FROM "
        "checker_expected_ambiguities GROUP BY semantic LIMIT 1"
    ).fetchone()
    _require(ambiguity_missing is None and ambiguity_extra is None,
             "ambiguity differences were not rebuilt from identical checkpoints")

    expected = {
        "D": len(_rows(interfaces, "interfaces")),
        "A": len(_rows(schedule, "root_presentations")),
        "Q": len(presentation_rows), "S": source_count,
        "M": materialized_count, "K": k4_count, "Z": z_count,
        "L": l_count,
    }
    supplied_raw = _field(analysis, "populations", ())
    supplied = dict(supplied_raw) if not isinstance(supplied_raw, Mapping) \
        else dict(supplied_raw)
    _require(supplied == expected,
             "analysis populations differ from independently counted rows")
    supplied_authority = {
        str(name): dict(values) for name, values in _field(
            analysis, "authority_populations", (),
        )
    }
    expected_authority = {
        name: {key: int(authority_populations[name][key])
               for key in ("Q", "S", "M", "K", "Z")}
        for name in authority_names
    }
    _require(supplied_authority == expected_authority,
             "analysis authority populations differ from grouped replay")
    expected_strata = {name: strata[name] for name in _STRATA}
    _require(dict(_field(analysis, "stratum_counts", ())) == expected_strata,
             "analysis steering strata differ from independent classification")
    complete = bool(
        _field(interfaces, "complete", True)
        and _field(schedule, "complete", False)
        and _field(schedule, "cursor") is None
        and _field(presentations, "complete", False)
        and _field(presentations, "cursor") is None
        and _field(replay, "complete", False)
    )
    _require(bool(_field(analysis, "complete", False)) == complete,
             "analysis completeness differs from phase cursors")
    if not complete:
        expected_code = "P"
    elif expected["Z"]:
        expected_code = "A"
    elif expected["K"]:
        expected_code = "B"
    elif expected["M"]:
        expected_code = "C"
    elif expected["S"]:
        expected_code = "D"
    elif expected_strata["depth_three"]:
        expected_code = "E"
    elif frontier_count and expected_strata["peak_only"] == frontier_count:
        expected_code = "F"
    elif expected_strata["alphabet_hole"]:
        expected_code = "G"
    elif expected["Q"] and expected_strata["interface_conflict"]:
        expected_code = "H"
    else:
        _require(expected["Q"] == 0 or not any_improvement,
                 "improved frontier reached no total negative decision branch")
        expected_code = "I"
    decision = _field(analysis, "decision")
    actual_code = str(_field(decision, "code", _field(
        decision, "decision", "",
    )))
    recommendation = str(_field(decision, "recommendation", ""))
    actual_frontier_id_count, actual_frontier_id_sha256 = \
        _identifier_list_digest(
            bytes(row[0]).hex() for row in connection.execute(
                "SELECT residual_id FROM checker_actual_frontier_ids "
                "ORDER BY residual_id"
            )
        )
    _require(
        actual_code == expected_code
        and recommendation == _RECOMMENDATIONS[expected_code]
        and bool(_field(decision, "complete", complete)) == complete
        and dict(_field(decision, "populations", ())) == expected
        and dict(_field(decision, "stratum_counts", ())) == expected_strata
        and int(_field(decision, "frontier_count", -1))
        == actual_frontier_id_count == frontier_count
        and str(_field(decision, "frontier_id_sha256", ""))
        == actual_frontier_id_sha256,
        "analysis decision is not the independently rebuilt unique handoff",
    )
    residual_count = int(connection.execute(
        "SELECT COALESCE(SUM(row_count),0) "
        "FROM checker_expected_residuals"
    ).fetchone()[0])
    connection.commit()
    return {
        "populations": expected, "decision": actual_code,
        "recommendation": recommendation, "complete": complete,
        "stratum_counts": expected_strata,
        "residual_count": residual_count,
        "frontier_count": frontier_count,
        "ambiguity_count": ambiguity_count,
    }


def _check_analysis(
    interfaces: object, schedule: object, presentations: object,
    replay: object, analysis: object,
    *, connection: sqlite3.Connection | None = None,
) -> dict[str, object]:
    if callable(getattr(_rows(analysis, "residuals"), "iter_parent", None)):
        _require(connection is not None,
                 "spooled analysis checking requires its campaign spool")
        return _check_analysis_spooled(
            interfaces, schedule, presentations, replay, analysis,
            connection=connection,
        )
    rebuilt_ambiguities = _analysis_ambiguities(presentations, replay)
    expected = _analysis_populations(
        interfaces, schedule, presentations, replay, rebuilt_ambiguities,
    )
    supplied_raw = _field(analysis, "populations", ())
    supplied = dict(supplied_raw) if not isinstance(supplied_raw, Mapping) \
        else dict(supplied_raw)
    _require(supplied == expected,
             "analysis populations differ from independently counted rows")
    actual_ambiguities = _rows(analysis, "ambiguities", "discovery_relations")
    ambiguity_semantic = lambda row: (
        str(_field(row, "state_key")),
        tuple(_field(row, "presentation_ids", ())),
        tuple(_field(row, "replay_ids", ())),
        tuple(tuple(value) for value in _field(row, "preimage_pairs", ())),
        tuple(_field(row, "authorities", ())),
        str(_field(row, "classification")),
        bool(_field(row, "exact_difference_zero")),
    )
    _require(
        Counter(ambiguity_semantic(row) for row in actual_ambiguities)
        == Counter((row["state_key"], row["presentation_ids"],
                    row["replay_ids"], row["preimage_pairs"], row["authorities"],
                    row["classification"], row["exact_difference_zero"])
                   for row in rebuilt_ambiguities),
        "ambiguity differences were not rebuilt from identical checkpoints",
    )
    rebuilt_residuals = _analysis_residuals(interfaces, presentations, replay)
    actual_residuals = _rows(analysis, "residuals")
    _require(Counter(_residual_semantic(row) for row in actual_residuals)
             == Counter(_residual_semantic(row) for row in rebuilt_residuals),
             "analysis residual population differs from raw failed rows")
    expected_coordinates = Counter(
        (str(row["residual_id"]), str(row["source_id"]))
        for row in rebuilt_residuals
    )
    actual_coordinates: Counter[tuple[str, str]] = Counter()
    for row in actual_residuals:
        source_id = str(_field(row, "source_id", ""))
        residual_id = _identifier(row, "residual_id")
        _require(
            residual_id == _residual_identity(
                source_id, _residual_semantic(row),
            ),
            "analysis residual identity is not bound to its source",
        )
        actual_coordinates[(residual_id, source_id)] += 1
    _require(
        actual_coordinates == expected_coordinates,
        "analysis residual provenance differs from literal failed rows",
    )
    rebuilt_frontier = _co_minimal(rebuilt_residuals)
    actual_frontier = _rows(analysis, "frontier")
    _require(Counter(_residual_semantic(row) for row in actual_frontier)
             == Counter(_residual_semantic(row) for row in rebuilt_frontier),
             "analysis dropped a co-minimal residual tie")
    strata = Counter(str(row["steering_stratum"])
                     for row in rebuilt_frontier)
    expected_strata = {name: strata[name] for name in _STRATA}
    _require(dict(_field(analysis, "stratum_counts", ())) == expected_strata,
             "analysis steering strata differ from independent classification")
    complete = bool(
        _field(interfaces, "complete", True)
        and _field(schedule, "complete", False)
        and _field(schedule, "cursor") is None
        and _field(presentations, "complete", False)
        and _field(presentations, "cursor") is None
        and _field(replay, "complete", False)
    )
    _require(bool(_field(analysis, "complete", False)) == complete,
             "analysis completeness differs from phase cursors")
    decision = _field(analysis, "decision")
    _require(decision is not None, "analysis omitted its total decision")
    if not complete:
        expected_code = "P"
    elif expected["Z"]:
        expected_code = "A"
    elif expected["K"]:
        expected_code = "B"
    elif expected["M"]:
        expected_code = "C"
    elif expected["S"]:
        expected_code = "D"
    elif expected_strata["depth_three"]:
        expected_code = "E"
    elif sum(expected_strata.values()) and (
        expected_strata["peak_only"] == sum(expected_strata.values())
    ):
        expected_code = "F"
    elif expected_strata["alphabet_hole"]:
        expected_code = "G"
    elif expected["Q"] and expected_strata["interface_conflict"]:
        expected_code = "H"
    else:
        _require(expected["Q"] == 0 or not any(
            bool(row["strict_improvement"]) for row in rebuilt_frontier
        ), "improved frontier reached no total negative decision branch")
        expected_code = "I"
    actual_code = str(_field(decision, "code", _field(
        decision, "decision", "",
    )))
    _require(actual_code == expected_code,
             "analysis decision violates the first applicable positive branch")
    recommendation = str(_field(decision, "recommendation", ""))
    actual_frontier_ids = tuple(sorted({
        _identifier(row, "residual_id") for row in actual_frontier
    }))
    actual_frontier_count, actual_frontier_id_sha256 = \
        _identifier_list_digest(iter(actual_frontier_ids))
    _require(
        recommendation == _RECOMMENDATIONS[expected_code]
        and bool(_field(decision, "complete", complete)) == complete
        and dict(_field(decision, "populations", ())) == expected
        and dict(_field(decision, "stratum_counts", ())) == expected_strata
        and int(_field(decision, "frontier_count", -1))
        == actual_frontier_count
        and str(_field(decision, "frontier_id_sha256", ""))
        == actual_frontier_id_sha256,
        "analysis decision is not the independently rebuilt unique handoff",
    )
    return {
        "populations": expected, "decision": actual_code,
        "recommendation": recommendation, "complete": complete,
        "stratum_counts": expected_strata,
        "residual_count": len(rebuilt_residuals),
        "frontier_count": len(rebuilt_frontier),
        "ambiguity_count": len(rebuilt_ambiguities),
    }


def check_plan27_atlases(
    handoff: object, interfaces: object, schedule: object,
    presentations: object, replay: object, analysis: object,
    *, spool_path: str | None = None,
) -> dict[str, object]:
    """Independently rebuild every implemented Plan-27 phase."""

    if spool_path is not None:
        with SQLiteSpool(spool_path) as spool:
            spool.reset("checker_rows")
            spool.set_meta(
                "checker", complete=False,
                schema="plan27_spooled_independent_check_v1",
            )
    connection = None if spool_path is None else sqlite3.connect(spool_path)
    if connection is not None:
        connection.execute("PRAGMA journal_mode=OFF")
        connection.execute("PRAGMA synchronous=OFF")
        connection.execute("PRAGMA temp_store=FILE")
        connection.execute("PRAGMA cache_size=-8192")
    try:
        interface_report, summaries = _check_interfaces(handoff, interfaces)
        schedule_report, _root_by_id = _check_schedule(
            handoff, interfaces, schedule, summaries,
        )
        presentation_report = _check_presentations(
            handoff, schedule, presentations, connection=connection,
        )
        if connection is not None:
            connection.executescript(
                "DROP TABLE IF EXISTS temp.checker_presentation_ids;"
                "DROP TABLE IF EXISTS temp.checker_semantic_groups;"
                "DROP TABLE IF EXISTS temp.checker_expected_groups;"
            )
        replay_report = _check_replay(
            handoff, presentations, replay, connection=connection,
        )
        if connection is not None:
            connection.executescript(
                "DROP TABLE IF EXISTS temp.checker_prefix_ids;"
                "DROP TABLE IF EXISTS temp.checker_continuation_ids;"
            )
        analysis_report = _check_analysis(
            interfaces, schedule, presentations, replay, analysis,
            connection=connection,
        )
        if connection is not None:
            connection.executescript(
                "DROP TABLE IF EXISTS temp.checker_expected_residuals;"
                "DROP TABLE IF EXISTS temp.checker_expected_residual_coordinates;"
                "DROP TABLE IF EXISTS temp.checker_expected_frontier;"
                "DROP TABLE IF EXISTS temp.checker_actual_residuals;"
                "DROP TABLE IF EXISTS temp.checker_actual_residual_coordinates;"
                "DROP TABLE IF EXISTS temp.checker_actual_frontier;"
                "DROP TABLE IF EXISTS temp.checker_actual_frontier_ids;"
                "DROP TABLE IF EXISTS temp.checker_ambiguity_preimages;"
                "DROP TABLE IF EXISTS temp.checker_expected_ambiguities;"
                "DROP TABLE IF EXISTS temp.checker_actual_ambiguities;"
            )
    finally:
        if connection is not None:
            connection.close()
    payload = {
        "schema": "plan27_independent_check_v1",
        "handoff_id": str(_field(handoff, "handoff_id")),
        "interface_report": interface_report,
        "schedule_report": schedule_report,
        "presentation_report": presentation_report,
        "replay_report": replay_report,
        "analysis_report": analysis_report,
        "plan26_populations": dict(PLAN26_POPULATIONS),
        "plan26_recommendation": PLAN26_RECOMMENDATION,
    }
    report = {
        "kind": "plan27_independent_check",
        "passed": True, "complete": bool(analysis_report["complete"]),
        "decision": analysis_report["decision"],
        "populations": analysis_report["populations"],
        **payload, "report_sha256": stable_digest(payload),
        "identity_protocol": "plan27_independent_check_report_v1",
    }
    if spool_path is not None:
        with SQLiteSpool(spool_path) as spool:
            spool.finalize("checker_rows")
            spool.set_meta(
                "checker", complete=True,
                report_sha256=report["report_sha256"],
            )
    return report


check_campaign = check_plan27_atlases


__all__ = [
    "Plan27CheckError", "check_campaign", "check_plan27_atlases",
]
