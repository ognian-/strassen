#!/usr/bin/env python3
"""Compile Plan 28's quadratic ambiguities into a canonical exact forest.

The compiler reads only the frozen Plan-28 JSON artifact.  It validates the
literal rank-one payloads, reconstructs presentation node multisets, evaluates
every same-fiber pair, and keeps one deterministic Kruskal tree per fiber.
The resulting objects are undirected network equalities, never executable
``BridgeNode`` suppliers.
"""

from __future__ import annotations

from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from functools import lru_cache
import hashlib
from itertools import combinations
import json
import mmap
from pathlib import Path
from typing import Hashable, Iterable, Mapping

from plan29_relation_records import (
    ClosedLoopRecord, CounterRows, FiberRelationBasis, RelationBasisAtlas,
    RelationBasisEdge, SynthesizedRelation, canonical_counter, valid_id,
)
from u3_branch import stable_digest


DEFAULT_PLAN28_ARTIFACT = Path("artifacts/plan28/plan28.json")
PLAN28_ARTIFACT_SHA256 = (
    "b52fa4ce51389d073e5c4aaab21cb01eda0e321554ce183e925d4711f1e0923c"
)
PLAN28_BRIDGE_ATLAS_ID = (
    "4ea332f24b1794f6eb85254bdf8c4947af433a612b9e8537893d503f42a8a825"
)
PLAN28_CHART_ATLAS_ID = (
    "eb960b0d256f690a52b50b9a4756af51b465b1e4d20484076c1f856867af66b9"
)


class Plan29RelationBasisError(ValueError):
    """The frozen artifact or its reconstructed relation basis is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan29RelationBasisError(message)


def _rows(value: object, label: str) -> tuple[object, ...]:
    _require(type(value) is list, f"{label} is not a JSON array")
    return tuple(value)


def _counter(value: object, label: str, *, empty: bool = True) -> CounterRows:
    rows = _rows(value, label)
    parsed: list[tuple[str, int]] = []
    for ordinal, row in enumerate(rows):
        _require(type(row) is list and len(row) == 2,
                 f"{label}[{ordinal}] is not an ID/count pair")
        identifier, count = row
        _require(valid_id(identifier) and type(count) is int and count > 0,
                 f"{label}[{ordinal}] is malformed")
        parsed.append((identifier, count))
    result = tuple(parsed)
    _require(result == tuple(sorted(result))
             and len({identifier for identifier, _count in result})
             == len(result) and (empty or bool(result)),
             f"{label} is not a canonical counter")
    return result


def _add_counters(*rows: CounterRows) -> CounterRows:
    result: Counter[str] = Counter()
    for value in rows:
        result.update(dict(value))
    return canonical_counter(result)


def _expanded(rows: CounterRows) -> tuple[str, ...]:
    return tuple(identifier for identifier, count in rows
                 for _ordinal in range(count))


def _subtract_common(
    left: CounterRows, right: CounterRows,
) -> tuple[CounterRows, CounterRows, CounterRows]:
    left_counter = Counter(dict(left))
    right_counter = Counter(dict(right))
    common = left_counter & right_counter
    return (
        canonical_counter(common), canonical_counter(left_counter - common),
        canonical_counter(right_counter - common),
    )


def _signed_difference(left: CounterRows, right: CounterRows) -> Counter[str]:
    result: Counter[str] = Counter(dict(left))
    result.subtract(dict(right))
    return Counter({identifier: count for identifier, count in result.items()
                    if count})


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _extract_object(mapped: mmap.mmap, key: str) -> object:
    """Extract one pinned top-level object without loading the other 70 MB."""

    marker = (json.dumps(key) + ":").encode("ascii")
    start = mapped.find(marker)
    _require(start >= 0, f"Plan-28 artifact lacks top-level {key!r}")
    start += len(marker)
    _require(start < len(mapped) and mapped[start] in (ord("{"), ord("[")),
             f"Plan-28 {key!r} section is not an object or array")
    depth = 0
    inside_string = False
    escaped = False
    end = -1
    for offset in range(start, len(mapped)):
        byte = mapped[offset]
        if inside_string:
            if escaped:
                escaped = False
            elif byte == ord("\\"):
                escaped = True
            elif byte == ord('"'):
                inside_string = False
            continue
        if byte == ord('"'):
            inside_string = True
        elif byte in (ord("{"), ord("[")):
            depth += 1
        elif byte in (ord("}"), ord("]")):
            depth -= 1
            _require(depth >= 0, f"Plan-28 {key!r} section is unbalanced")
            if depth == 0:
                end = offset + 1
                break
    _require(end > start and not inside_string,
             f"Plan-28 {key!r} section is truncated")
    return json.loads(mapped[start:end])


def _load_sections(path: Path) -> tuple[Mapping[str, object], Mapping[str, object]]:
    _require(path.is_file(), f"Plan-28 artifact is absent: {path}")
    _require(_sha256(path) == PLAN28_ARTIFACT_SHA256,
             "Plan-28 artifact SHA-256 differs from the frozen input")
    with path.open("rb") as stream:
        with mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as mapped:
            bridges = _extract_object(mapped, "bridges")
            chart = _extract_object(mapped, "chart")
    _require(type(bridges) is dict and type(chart) is dict,
             "Plan-28 sections are not JSON objects")
    _require(bridges.get("schema") == "plan28_bridge_atlas_v2"
             and bridges.get("atlas_id") == PLAN28_BRIDGE_ATLAS_ID,
             "Plan-28 bridge atlas identity changed")
    _require(chart.get("schema") == "plan28_filtered_chart_atlas_v1"
             and chart.get("atlas_id") == PLAN28_CHART_ATLAS_ID,
             "Plan-28 chart atlas identity changed")
    return bridges, chart


@dataclass(frozen=True, slots=True)
class _Term:
    identifier: str
    column: int
    entries: tuple[tuple[int, int], ...]


@dataclass(frozen=True, slots=True)
class _Node:
    identifier: str
    operation_id: str
    role: str
    required: CounterRows
    produced: CounterRows
    resource_ids: tuple[str, ...]
    provenance_ids: tuple[str, ...]
    represented_service_ids: tuple[str, ...]
    observational_byproducts: tuple[str, ...]
    physical_cooutputs: CounterRows
    joint_realization_id: str | None
    interface_width: int
    execution_ordinal: int
    family_id: str | None
    decoder_id: str | None
    source_parameters: tuple[tuple[int, int], ...]
    target_parameters: tuple[tuple[int, int], ...]

    @property
    def complete_shape(self) -> tuple[Hashable, ...]:
        return (
            self.role, self.required, self.produced, self.resource_ids,
            self.represented_service_ids, self.observational_byproducts,
            self.physical_cooutputs, self.joint_realization_id,
            self.interface_width, self.family_id, self.decoder_id,
            self.source_parameters, self.target_parameters,
        )

    @property
    def provenance_shape(self) -> tuple[Hashable, ...]:
        # This exactly mirrors Plan 28's ambiguity classifier.
        return (
            self.role, self.required, self.produced, self.resource_ids,
            self.physical_cooutputs, self.interface_width, self.family_id,
            self.source_parameters, self.target_parameters,
        )


@dataclass(frozen=True, slots=True)
class _Presentation:
    identifier: str
    demand_id: str
    relation_id: str
    selector_ids: tuple[str, ...]
    node_counter: CounterRows
    execution_order: tuple[str, ...]
    external_required: CounterRows
    external_produced: CounterRows
    missing_source: CounterRows
    supplier_cost: int
    peak_weight: int
    order_signature: tuple[Hashable, ...]
    provenance_signature: tuple[Hashable, ...]


@dataclass(frozen=True, slots=True)
class _Preimage:
    identifier: str
    presentation_ids: tuple[str, ...]
    node_counter: CounterRows
    supplier_cost: int
    peak_weight: int
    order_semantics: tuple[tuple[tuple[Hashable, ...], int], ...]
    provenance_semantics: tuple[tuple[tuple[Hashable, ...], int], ...]


@dataclass(frozen=True, slots=True)
class _Fiber:
    item_id: str
    view: str
    preimages: tuple[_Preimage, ...]


@dataclass(frozen=True, slots=True)
class _Context:
    terms: Mapping[str, _Term]
    nodes: Mapping[str, _Node]
    presentations: Mapping[str, _Presentation]
    fibers: tuple[_Fiber, ...]
    serialized_ambiguity_count: int


def _string_tuple(value: object, label: str, *, ids: bool = False,
                  unique: bool = False) -> tuple[str, ...]:
    rows = _rows(value, label)
    result = tuple(rows)
    _require(all(type(row) is str and (valid_id(row) if ids else bool(row))
                 for row in result), f"{label} contains a malformed string")
    if unique:
        _require(result == tuple(sorted(set(result))),
                 f"{label} is not a sorted set")
    return result  # type: ignore[return-value]


def _parameter_point(value: object, label: str) -> tuple[tuple[int, int], ...]:
    result = []
    for ordinal, row in enumerate(_rows(value, label)):
        _require(type(row) is list and len(row) == 2
                 and type(row[0]) is int and type(row[1]) is int
                 and row[1] > 0,
                 f"{label}[{ordinal}] is not a rational pair")
        numerator, denominator = row
        from math import gcd
        _require(gcd(numerator, denominator) == 1,
                 f"{label}[{ordinal}] is not reduced")
        result.append((numerator, denominator))
    return tuple(result)


def _register_term(
    row: object, registry: dict[str, _Term], label: str,
) -> str:
    _require(type(row) is dict, f"{label} is not a literal term object")
    identifier = row.get("term_sha256")
    column = row.get("column")
    _require(valid_id(identifier) and type(column) is int
             and 0 <= column < 91_125, f"{label} identity/column is malformed")
    raw_entries = _rows(row.get("entries"), f"{label}.entries")
    entries: list[tuple[int, int]] = []
    for ordinal, entry in enumerate(raw_entries):
        _require(type(entry) is list and len(entry) == 2
                 and type(entry[0]) is int and 0 <= entry[0] < 729
                 and type(entry[1]) is int and entry[1] != 0,
                 f"{label}.entries[{ordinal}] is malformed")
        entries.append((entry[0], entry[1]))
    entries_tuple = tuple(entries)
    _require(entries_tuple == tuple(sorted(entries_tuple))
             and len({cell for cell, _coefficient in entries_tuple})
             == len(entries_tuple), f"{label}.entries is noncanonical")
    raw_factors = _rows(row.get("factors"), f"{label}.factors")
    _require(len(raw_factors) == 3, f"{label} does not have three factors")
    factors: list[tuple[int, ...]] = []
    for axis, factor in enumerate(raw_factors):
        values = _rows(factor, f"{label}.factors[{axis}]")
        _require(len(values) == 9 and any(values)
                 and all(type(value) is int for value in values),
                 f"{label}.factors[{axis}] is malformed")
        factors.append(values)  # type: ignore[arg-type]
    expanded: list[tuple[int, int]] = []
    for first, a in enumerate(factors[0]):
        if not a:
            continue
        for second, b in enumerate(factors[1]):
            if not b:
                continue
            for third, c in enumerate(factors[2]):
                coefficient = a * b * c
                if coefficient:
                    expanded.append(((first * 9 + second) * 9 + third,
                                     coefficient))
    _require(tuple(expanded) == entries_tuple,
             f"{label} factors do not expand to its 729-coordinate term")
    spatial_class = row.get("spatial_class")
    profile = row.get("profile")
    flexible = row.get("flexible")
    _require(type(spatial_class) is str and bool(spatial_class)
             and type(profile) is str and bool(profile)
             and type(flexible) is bool, f"{label} typing is malformed")
    expected = stable_digest({
        "schema": "plan17_literal_term_witness_v1", "column": column,
        "entries": [list(value) for value in entries_tuple],
        "factors": [list(value) for value in factors],
        "spatial_class": spatial_class, "profile": profile,
        "flexible": flexible,
    })
    _require(identifier == expected, f"{label} digest does not bind its term")
    term = _Term(identifier, column, entries_tuple)
    known = registry.get(identifier)
    _require(known is None or known == term,
             f"{label} changes an already registered term")
    registry.setdefault(identifier, term)
    return identifier


def _term_counter(
    rows: object, registry: dict[str, _Term], label: str,
) -> CounterRows:
    identifiers = [_register_term(row, registry, f"{label}[{ordinal}]")
                   for ordinal, row in enumerate(_rows(rows, label))]
    return canonical_counter(Counter(identifiers))


def _tensor_entries(
    counter: CounterRows, terms: Mapping[str, _Term],
) -> tuple[tuple[int, int], ...]:
    result: Counter[int] = Counter()
    for identifier, multiplicity in counter:
        term = terms.get(identifier)
        _require(term is not None, "literal effect references an unknown term")
        for cell, coefficient in term.entries:
            result[cell] += multiplicity * coefficient
    return tuple(sorted((cell, coefficient) for cell, coefficient
                        in result.items() if coefficient))


def _dense_entries(counter: CounterRows, terms: Mapping[str, _Term]) -> tuple[int, ...]:
    values = [0] * 729
    for cell, coefficient in _tensor_entries(counter, terms):
        values[cell] = coefficient
    return tuple(values)


def _register_node(
    row: object, terms: dict[str, _Term], registry: dict[str, _Node], label: str,
) -> _Node:
    _require(type(row) is dict and row.get("schema") == "plan28_bridge_node_v2",
             f"{label} has the wrong bridge-node schema")
    identifier = row.get("node_id")
    operation_id = row.get("operation_id")
    role = row.get("role")
    execution_ordinal = row.get("execution_ordinal")
    interface_width = row.get("interface_width")
    _require(valid_id(identifier) and valid_id(operation_id)
             and role in {"target_relation", "fixed_service", "decoded_family",
                          "relative_molecule", "zero_relation", "flexible_closure"}
             and type(execution_ordinal) is int and execution_ordinal >= 0
             and type(interface_width) is int and 0 <= interface_width <= 4,
             f"{label} identity or type is malformed")
    required = _term_counter(row.get("required_terms"), terms,
                             f"{label}.required_terms")
    produced = _term_counter(row.get("produced_terms"), terms,
                             f"{label}.produced_terms")
    _require(required == _counter(row.get("required_counter"),
                                  f"{label}.required_counter", empty=False)
             and produced == _counter(row.get("produced_counter"),
                                      f"{label}.produced_counter", empty=False),
             f"{label} counter does not bind its literal sides")
    physical = _counter(row.get("physical_cooutput_counter"),
                        f"{label}.physical_cooutput_counter")
    _require(not (Counter(dict(physical)) - Counter(dict(produced))),
             f"{label} physical cooutput is not produced")
    resource_ids = _string_tuple(row.get("resource_ids"),
                                 f"{label}.resource_ids", ids=True, unique=True)
    provenance_ids = _string_tuple(row.get("provenance_ids"),
                                   f"{label}.provenance_ids", ids=True, unique=True)
    represented = _string_tuple(row.get("represented_service_ids"),
                                f"{label}.represented_service_ids",
                                ids=True, unique=True)
    observations = _string_tuple(row.get("observational_byproducts"),
                                 f"{label}.observational_byproducts",
                                 unique=True)
    joint = row.get("joint_realization_id")
    family = row.get("family_id")
    decoder = row.get("decoder_id")
    _require(joint is None or valid_id(joint), f"{label} joint ID is malformed")
    _require(family is None or (type(family) is str and bool(family)),
             f"{label} family ID is malformed")
    _require(decoder is None or valid_id(decoder), f"{label} decoder is malformed")
    source = _parameter_point(row.get("source_parameters"),
                              f"{label}.source_parameters")
    target = _parameter_point(row.get("target_parameters"),
                              f"{label}.target_parameters")
    payload = {
        "schema": "plan28_bridge_node_v2", "operation_id": operation_id,
        "role": role, "required_counter": [list(value) for value in required],
        "produced_counter": [list(value) for value in produced],
        "resource_ids": list(resource_ids), "provenance_ids": list(provenance_ids),
        "represented_service_ids": list(represented),
        "observational_byproducts": list(observations),
        "physical_cooutput_counter": [list(value) for value in physical],
        "joint_realization_id": joint, "interface_width": interface_width,
        "execution_ordinal": execution_ordinal, "family_id": family,
        "decoder_id": decoder,
        "source_parameters": [list(value) for value in source],
        "target_parameters": [list(value) for value in target],
    }
    _require(identifier == stable_digest(payload),
             f"{label} digest does not bind its exact node")
    _require(_dense_entries(required, terms) == _dense_entries(produced, terms),
             f"{label} fails its 729-coordinate operation replay")
    node = _Node(
        identifier, operation_id, role, required, produced, resource_ids,
        provenance_ids, represented, observations, physical, joint,
        interface_width, execution_ordinal, family, decoder, source, target,
    )
    known = registry.get(identifier)
    _require(known is None or known == node,
             f"{label} changes an already registered node")
    registry.setdefault(identifier, node)
    return node


def _semantic_counter(
    values: Iterable[tuple[Hashable, ...]],
) -> tuple[tuple[tuple[Hashable, ...], int], ...]:
    counts = Counter(values)
    return tuple(sorted(counts.items(), key=lambda row: repr(row[0])))


def _register_presentation(
    row: object, terms: dict[str, _Term], nodes: dict[str, _Node],
    registry: dict[str, _Presentation], label: str,
) -> _Presentation:
    _require(type(row) is dict
             and row.get("schema") == "plan28_bridge_presentation_v2",
             f"{label} has the wrong presentation schema")
    identifier = row.get("bridge_id")
    demand_id, relation_id = row.get("demand_id"), row.get("relation_id")
    _require(valid_id(identifier) and valid_id(demand_id)
             and valid_id(relation_id), f"{label} IDs are malformed")
    selector_ids = _string_tuple(row.get("selector_ids"),
                                 f"{label}.selector_ids", ids=True, unique=True)
    node_rows = _rows(row.get("execution_nodes"), f"{label}.execution_nodes")
    parsed_nodes = tuple(_register_node(
        node, terms, nodes, f"{label}.execution_nodes[{ordinal}]",
    ) for ordinal, node in enumerate(node_rows))
    node_ids = tuple(node.identifier for node in parsed_nodes)
    _require(list(node_ids) == row.get("node_ids")
             and len(node_ids) == len(set(node_ids)),
             f"{label} execution node list is inconsistent")
    execution_order = _string_tuple(row.get("execution_order"),
                                    f"{label}.execution_order", ids=True)
    _require(len(execution_order) == len(set(execution_order))
             and set(execution_order) == set(node_ids),
             f"{label} execution order is not a node permutation")
    external_required = _term_counter(
        row.get("external_required_terms"), terms,
        f"{label}.external_required_terms",
    )
    external_produced = _term_counter(
        row.get("external_produced_terms"), terms,
        f"{label}.external_produced_terms",
    )
    _require(external_required == _counter(
        row.get("external_required_counter"),
        f"{label}.external_required_counter",
    ) and external_produced == _counter(
        row.get("external_produced_counter"),
        f"{label}.external_produced_counter",
    ), f"{label} exterior counter does not bind its terms")
    total_required = _add_counters(*(node.required for node in parsed_nodes))
    total_produced = _add_counters(*(node.produced for node in parsed_nodes))
    _internal, network_required, network_produced = _subtract_common(
        total_required, total_produced,
    )
    _require(network_required == external_required
             and network_produced == external_produced,
             f"{label} exterior is not the reduced node-network boundary")
    _require(_dense_entries(external_required, terms)
             == _dense_entries(external_produced, terms),
             f"{label} exterior fails 729-coordinate replay")
    missing = _counter(row.get("missing_source_counter"),
                       f"{label}.missing_source_counter")
    peak = row.get("peak_weight")
    _require(type(peak) is int and peak >= 0, f"{label} peak is malformed")
    payload = {
        "schema": "plan28_bridge_presentation_v2",
        "demand_id": demand_id, "relation_id": relation_id,
        "selector_ids": list(selector_ids), "node_ids": list(node_ids),
        "execution_order": list(execution_order),
        "external_required_counter": [list(value)
                                      for value in external_required],
        "external_produced_counter": [list(value)
                                      for value in external_produced],
        "missing_source_counter": [list(value) for value in missing],
        "collision_columns": row.get("collision_columns"),
        "resource_ids": row.get("resource_ids"),
        "resource_reuse": row.get("resource_reuse"),
        "peak_weight": peak,
        "target_external_multiplicity": row.get("target_external_multiplicity"),
        "target_from_g": row.get("target_from_g"),
        "protected_preserved": row.get("protected_preserved"),
        "anchor_preserved": row.get("anchor_preserved"),
        "r2_ready": row.get("r2_ready"),
        "execution_ready": row.get("execution_ready"),
        "source_ready": row.get("source_ready"),
        "decoded_side_data_ids": row.get("decoded_side_data_ids"),
        "unresolved_bag": row.get("unresolved_bag"),
        "interface_width": row.get("interface_width"),
    }
    _require(identifier == stable_digest(payload),
             f"{label} digest does not bind its presentation")
    _require(sum(node.role == "target_relation" for node in parsed_nodes) == 1
             and any(node.role == "target_relation"
                     and node.operation_id == relation_id for node in parsed_nodes),
             f"{label} lost its unique target operation")
    node_counter = canonical_counter(Counter(node_ids))
    order_signature: tuple[Hashable, ...] = (
        demand_id, relation_id, selector_ids, tuple(sorted(node_ids)),
        external_required, external_produced, missing,
    )
    provenance_signature: tuple[Hashable, ...] = (
        demand_id,
        tuple(sorted((node.provenance_shape for node in parsed_nodes), key=repr)),
        external_required, external_produced, missing,
    )
    presentation = _Presentation(
        identifier, demand_id, relation_id, selector_ids, node_counter,
        execution_order, external_required, external_produced, missing,
        sum(node.role != "target_relation" for node in parsed_nodes), peak,
        order_signature, provenance_signature,
    )
    known = registry.get(identifier)
    _require(known is None or known == presentation,
             f"{label} changes an already registered presentation")
    registry.setdefault(identifier, presentation)
    return presentation


def _build_context(path: Path) -> _Context:
    bridge_data, chart_data = _load_sections(path)
    terms: dict[str, _Term] = {}
    nodes: dict[str, _Node] = {}
    presentations: dict[str, _Presentation] = {}
    retained = _rows(bridge_data.get("bridges"), "bridges.bridges")
    frontiers = _rows(bridge_data.get("closest_frontiers"),
                      "bridges.closest_frontiers")
    for ordinal, row in enumerate(retained):
        _register_presentation(row, terms, nodes, presentations,
                               f"bridges.bridges[{ordinal}]")
    for ordinal, frontier in enumerate(frontiers):
        _require(type(frontier) is dict and "presentation" in frontier,
                 f"bridges.closest_frontiers[{ordinal}] lost its presentation")
        _register_presentation(
            frontier["presentation"], terms, nodes, presentations,
            f"bridges.closest_frontiers[{ordinal}].presentation",
        )
    _require(len(presentations) == 3_342,
             "frozen Plan-28 terminal presentation count changed")

    fibers: list[_Fiber] = []
    for view, key in (("abstract", "abstract_items"),
                      ("applicable", "applicable_items")):
        for ordinal, item in enumerate(_rows(chart_data.get(key), f"chart.{key}")):
            label = f"chart.{key}[{ordinal}]"
            _require(type(item) is dict and item.get("view") == view
                     and item.get("applicable") == (view == "applicable")
                     and item.get("schema") == "plan28_filtered_chart_item_v1",
                     f"{label} has the wrong chart view")
            item_id = item.get("item_id")
            _require(valid_id(item_id) and item_id == stable_digest({
                "schema": "plan28_filtered_chart_item_v1", "view": view,
                "key": item.get("key"),
            }), f"{label} digest does not bind its exact-state key")
            preimages: list[_Preimage] = []
            for preimage_ordinal, raw in enumerate(_rows(
                item.get("preimages"), f"{label}.preimages",
            )):
                preimage_label = f"{label}.preimages[{preimage_ordinal}]"
                _require(type(raw) is dict, f"{preimage_label} is not an object")
                preimage_id = raw.get("preimage_id")
                presentation_ids = _string_tuple(
                    raw.get("presentation_ids"),
                    f"{preimage_label}.presentation_ids", ids=True,
                )
                _require(presentation_ids == tuple(sorted(presentation_ids))
                         and bool(presentation_ids)
                         and all(identifier in presentations
                                 for identifier in presentation_ids),
                         f"{preimage_label} references an unknown presentation")
                dag = raw.get("derivation_dag")
                _require(valid_id(preimage_id) and preimage_id == stable_digest({
                    "schema": "plan28_chart_preimage_v1",
                    "presentations": list(presentation_ids), "dag": dag,
                }), f"{preimage_label} digest does not bind its derivation")
                selected = tuple(presentations[identifier]
                                 for identifier in presentation_ids)
                node_counter = _add_counters(*(row.node_counter
                                               for row in selected))
                order_semantics = _semantic_counter(
                    row.order_signature for row in selected
                )
                provenance_semantics = _semantic_counter(
                    row.provenance_signature for row in selected
                )
                preimages.append(_Preimage(
                    preimage_id, presentation_ids, node_counter,
                    sum(row.supplier_cost for row in selected),
                    sum(row.peak_weight for row in selected),
                    order_semantics, provenance_semantics,
                ))
            preimages_tuple = tuple(sorted(preimages,
                                           key=lambda row: row.identifier))
            _require(len({row.identifier for row in preimages_tuple})
                     == len(preimages_tuple), f"{label} repeats a preimage")
            chart_required = _counter(item.get("required_counter"),
                                      f"{label}.required_counter")
            chart_produced = _counter(item.get("produced_counter"),
                                      f"{label}.produced_counter")
            for preimage in preimages_tuple:
                selected = tuple(presentations[identifier]
                                 for identifier in preimage.presentation_ids)
                _require(_add_counters(*(row.external_required
                                         for row in selected)) == chart_required
                         and _add_counters(*(row.external_produced
                                            for row in selected)) == chart_produced,
                         f"{preimage_label} is not in its serialized exact fiber")
            fibers.append(_Fiber(item_id, view, preimages_tuple))
    fibers_tuple = tuple(sorted(fibers, key=lambda row: (row.view, row.item_id)))
    _require(len(fibers_tuple) == 236
             and sum(len(row.preimages) for row in fibers_tuple) == 3_342,
             "frozen Plan-28 fiber/vertex counts changed")
    _require(not any(row.view == "applicable" for row in fibers_tuple),
             "frozen Plan-28 unexpectedly gained applicable chart states")
    fiber_by_item = {row.item_id: row for row in fibers_tuple}
    ambiguity_rows = _rows(chart_data.get("ambiguities"),
                           "chart.ambiguities")
    seen_ambiguities: set[str] = set()
    for ordinal, ambiguity in enumerate(ambiguity_rows):
        label = f"chart.ambiguities[{ordinal}]"
        _require(type(ambiguity) is dict
                 and ambiguity.get("schema") == "plan28_chart_ambiguity_v1",
                 f"{label} has the wrong ambiguity schema")
        ambiguity_id = ambiguity.get("ambiguity_id")
        item_id = ambiguity.get("item_id")
        left_id = ambiguity.get("left_preimage_id")
        right_id = ambiguity.get("right_preimage_id")
        classification = ambiguity.get("classification")
        presentation_ids = _string_tuple(
            ambiguity.get("presentation_ids"),
            f"{label}.presentation_ids", ids=True, unique=True,
        )
        payload = {
            "schema": "plan28_chart_ambiguity_v1", "item_id": item_id,
            "left_preimage_id": left_id, "right_preimage_id": right_id,
            "presentation_ids": list(presentation_ids),
            "classification": classification,
            "exact_difference_zero": ambiguity.get("exact_difference_zero"),
        }
        _require(valid_id(ambiguity_id)
                 and ambiguity_id == stable_digest(payload)
                 and ambiguity_id not in seen_ambiguities
                 and valid_id(item_id) and item_id in fiber_by_item
                 and valid_id(left_id) and valid_id(right_id)
                 and left_id < right_id
                 and ambiguity.get("exact_difference_zero") is True,
                 f"{label} identity or exactness is malformed")
        seen_ambiguities.add(ambiguity_id)
        fiber = fiber_by_item[item_id]
        preimage_by_id = {row.identifier: row for row in fiber.preimages}
        _require(left_id in preimage_by_id and right_id in preimage_by_id
                 and classification == _ambiguity_class(
                     preimage_by_id[left_id], preimage_by_id[right_id],
                 )
                 and presentation_ids == tuple(sorted(set(
                     preimage_by_id[left_id].presentation_ids
                     + preimage_by_id[right_id].presentation_ids
                 ))), f"{label} is not a pair in its reconstructed fiber")
    _require(len(ambiguity_rows) == chart_data.get("ambiguity_count") == 20_000
             and list(sorted(seen_ambiguities))
             == chart_data.get("ambiguity_ids"),
             "serialized Plan-28 ambiguity census changed")
    return _Context(
        terms, nodes, presentations, fibers_tuple, len(ambiguity_rows),
    )


@lru_cache(maxsize=1)
def _context(path_text: str) -> _Context:
    return _build_context(Path(path_text))


def _node_boundary(
    node_counter: CounterRows, nodes: Mapping[str, _Node],
) -> tuple[CounterRows, CounterRows]:
    required = _add_counters(*(
        nodes[identifier].required for identifier in _expanded(node_counter)
    ))
    produced = _add_counters(*(
        nodes[identifier].produced for identifier in _expanded(node_counter)
    ))
    return required, produced


@dataclass(frozen=True, slots=True)
class _RelationParts:
    common_nodes: CounterRows
    left_nodes: CounterRows
    right_nodes: CounterRows
    effect_required: CounterRows
    effect_produced: CounterRows
    literal_left: CounterRows
    literal_right: CounterRows
    support_columns: tuple[int, ...]
    interface_width: int


def _relation_parts(
    left: CounterRows, right: CounterRows, context: _Context,
    *, replay: bool,
) -> _RelationParts:
    common_nodes, left_nodes, right_nodes = _subtract_common(left, right)
    left_required_raw, left_produced_raw = _node_boundary(
        left_nodes, context.nodes,
    )
    right_required_raw, right_produced_raw = _node_boundary(
        right_nodes, context.nodes,
    )
    _left_internal, left_required, left_produced = _subtract_common(
        left_required_raw, left_produced_raw,
    )
    _right_internal, right_required, right_produced = _subtract_common(
        right_required_raw, right_produced_raw,
    )
    _require(left_required == right_required
             and left_produced == right_produced,
             "same-fiber residual networks have unequal literal effects")
    cross_left = _add_counters(left_required, right_produced)
    cross_right = _add_counters(left_produced, right_required)
    _common_terms, literal_left, literal_right = _subtract_common(
        cross_left, cross_right,
    )
    if replay:
        dense_left = _dense_entries(literal_left, context.terms)
        dense_right = _dense_entries(literal_right, context.terms)
        _require(len(dense_left) == len(dense_right) == 729
                 and all(left_value == right_value for left_value, right_value
                         in zip(dense_left, dense_right, strict=True)),
                 "same-fiber network relation fails 729-coordinate replay")
    term_ids = {identifier for identifier, _count in (
        left_required + left_produced + literal_left + literal_right
    )}
    columns = tuple(sorted({context.terms[identifier].column
                            for identifier in term_ids}))
    node_ids = {identifier for identifier, _count
                in left_nodes + right_nodes}
    width = max((context.nodes[identifier].interface_width
                 for identifier in node_ids), default=0)
    return _RelationParts(
        common_nodes, left_nodes, right_nodes, left_required, left_produced,
        literal_left, literal_right, columns, width,
    )


def _ambiguity_class(left: _Preimage, right: _Preimage) -> str:
    if left.order_semantics == right.order_semantics:
        return "order_only"
    if left.provenance_semantics == right.provenance_semantics:
        return "provenance_alias"
    return "nontrivial_critical_pair"


def _shape_counter(rows: CounterRows, context: _Context) -> Counter[Hashable]:
    return Counter(context.nodes[identifier].complete_shape
                   for identifier in _expanded(rows))


def _has_resource_reuse(rows: CounterRows, context: _Context) -> bool:
    resources = tuple(resource for identifier in _expanded(rows)
                      for resource in context.nodes[identifier].resource_ids)
    return len(resources) != len(set(resources))


def _reduction_class(parts: _RelationParts, context: _Context) -> str:
    if _shape_counter(parts.left_nodes, context) == _shape_counter(
        parts.right_nodes, context,
    ):
        return "presentation_alias"
    residual_ids = _expanded(_add_counters(parts.left_nodes, parts.right_nodes))
    if any(context.nodes[identifier].role == "target_relation"
           for identifier in residual_ids):
        return "target_scoped_relation"
    # The empty reduced literal boundary is a complete relative interface,
    # not missing data: it is precisely a closed network exchange.  What is
    # not a two-sided rewrite is an empty residual *node* side, which remains
    # deletion-only/context-bound.
    complete_two_sided = bool(parts.left_nodes and parts.right_nodes)
    # Physical cooutputs are literal typed interface data, not evaporation
    # hazards by their mere presence.  They become blockers only if a host
    # cannot retain them.  Likewise a column occurring on the two temporal
    # sides of one exact operation is not a simultaneous live collision.
    if (complete_two_sided
            and not _has_resource_reuse(parts.left_nodes, context)
            and not _has_resource_reuse(parts.right_nodes, context)
    ):
        return "typed_local_relative_relation"
    return "context_blocked_relation"


@dataclass(frozen=True, slots=True)
class _Candidate:
    left: _Preimage
    right: _Preimage
    parts: _RelationParts
    ambiguity_classification: str
    reduction_classification: str
    locality_key: tuple[int, ...]

    @property
    def sort_key(self) -> tuple[object, ...]:
        return self.locality_key + (self.left.identifier, self.right.identifier)


def _candidate(left: _Preimage, right: _Preimage, context: _Context) -> _Candidate:
    _require(left.identifier < right.identifier,
             "candidate endpoints are not canonically ordered")
    parts = _relation_parts(left.node_counter, right.node_counter,
                            context, replay=False)
    # Equal chart states imply tensor equality, but never term-ID equality.
    _require(_tensor_entries(parts.literal_left, context.terms)
             == _tensor_entries(parts.literal_right, context.terms),
             "same-fiber pair has a nonzero exact tensor difference")
    residual_count = sum(count for _identifier, count
                         in parts.left_nodes + parts.right_nodes)
    literal_difference = sum(count for _identifier, count
                             in parts.effect_required + parts.effect_produced)
    locality_key = (
        residual_count, literal_difference, len(parts.support_columns),
        parts.interface_width,
        abs(left.supplier_cost - right.supplier_cost),
        abs(left.peak_weight - right.peak_weight),
    )
    return _Candidate(
        left, right, parts, _ambiguity_class(left, right),
        _reduction_class(parts, context), locality_key,
    )


def _edge(candidate: _Candidate, fiber: _Fiber, context: _Context) -> RelationBasisEdge:
    replayed = _relation_parts(
        candidate.left.node_counter, candidate.right.node_counter,
        context, replay=True,
    )
    _require(replayed == candidate.parts,
             "selected relation changed during coefficientwise replay")
    return RelationBasisEdge.create(
        item_id=fiber.item_id, view=fiber.view,
        endpoint_preimage_ids=(candidate.left.identifier,
                               candidate.right.identifier),
        ambiguity_classification=candidate.ambiguity_classification,
        reduction_classification=candidate.reduction_classification,
        common_node_counter=replayed.common_nodes,
        left_node_counter=replayed.left_nodes,
        right_node_counter=replayed.right_nodes,
        effect_required_counter=replayed.effect_required,
        effect_produced_counter=replayed.effect_produced,
        literal_left_counter=replayed.literal_left,
        literal_right_counter=replayed.literal_right,
        support_columns=replayed.support_columns,
        interface_width=replayed.interface_width,
        locality_key=candidate.locality_key,
        exact_effect_equal=True, equations_verified=729,
        orientation="undirected_host_required",
        host_orientation_required=True,
        application_authority="none_without_exact_host",
        free_supplier=False,
    )


def _fiber_basis(fiber: _Fiber, context: _Context) -> FiberRelationBasis:
    candidates = [_candidate(left, right, context)
                  for left, right in combinations(fiber.preimages, 2)]
    parent = {row.identifier: row.identifier for row in fiber.preimages}
    rank = {row.identifier: 0 for row in fiber.preimages}

    def find(identifier: str) -> str:
        while parent[identifier] != identifier:
            parent[identifier] = parent[parent[identifier]]
            identifier = parent[identifier]
        return identifier

    selected: list[_Candidate] = []
    for candidate in sorted(candidates, key=lambda row: row.sort_key):
        left_root = find(candidate.left.identifier)
        right_root = find(candidate.right.identifier)
        if left_root == right_root:
            continue
        if rank[left_root] < rank[right_root]:
            left_root, right_root = right_root, left_root
        parent[right_root] = left_root
        if rank[left_root] == rank[right_root]:
            rank[left_root] += 1
        selected.append(candidate)
        if len(selected) == len(fiber.preimages) - 1:
            break
    _require(len(selected) == len(fiber.preimages) - 1,
             "Kruskal forest failed to span an exact-state fiber")
    edges = tuple(sorted((_edge(row, fiber, context) for row in selected),
                         key=lambda row: row.edge_id))
    vertices = tuple((row.identifier, row.node_counter)
                     for row in fiber.preimages)
    return FiberRelationBasis.create(
        item_id=fiber.item_id, view=fiber.view, vertices=vertices,
        evaluated_pair_count=len(candidates), formal_rank=len(edges),
        edges=edges, connected=True, acyclic=True,
        saturated_vertex_lattice_basis=True,
    )


def _is_subcounter(left: CounterRows, right: CounterRows) -> bool:
    return not (Counter(dict(left)) - Counter(dict(right)))


def _closed_loops(context: _Context) -> tuple[ClosedLoopRecord, ...]:
    candidates: set[CounterRows] = set()
    for fiber in context.fibers:
        for preimage in fiber.preimages:
            supplier_ids = tuple(identifier for identifier
                                 in _expanded(preimage.node_counter)
                                 if context.nodes[identifier].role
                                 != "target_relation")
            # The pinned Plan-28 grammar admits at most three supplier nodes.
            _require(len(supplier_ids) <= 3,
                     "closed-loop census exceeded the frozen supplier bound")
            for size in range(1, len(supplier_ids) + 1):
                for selected in combinations(range(len(supplier_ids)), size):
                    rows = canonical_counter(Counter(
                        supplier_ids[index] for index in selected
                    ))
                    required, produced = _node_boundary(rows, context.nodes)
                    if required == produced:
                        candidates.add(rows)
    minimal: list[CounterRows] = []
    for rows in sorted(candidates, key=lambda value: (
        sum(count for _identifier, count in value), value,
    )):
        if any(previous != rows and _is_subcounter(previous, rows)
               for previous in minimal):
            continue
        minimal.append(rows)
    result = []
    for rows in minimal:
        identifiers = _expanded(rows)
        required, produced = _node_boundary(rows, context.nodes)
        _require(required == produced
                 and _dense_entries(required, context.terms)
                 == _dense_entries(produced, context.terms),
                 "closed loop fails its complete 729-coordinate effect")
        physical = sum(sum(count for _term, count
                           in context.nodes[identifier].physical_cooutputs)
                       for identifier in identifiers)
        parameterized = sum(
            context.nodes[identifier].family_id is not None
            or context.nodes[identifier].decoder_id is not None
            for identifier in identifiers
        )
        result.append(ClosedLoopRecord.create(
            node_counter=rows, node_count=len(identifiers),
            roles=tuple(sorted(context.nodes[identifier].role
                               for identifier in identifiers)),
            support_minimal=True, exact_complete_effect_zero=True,
            equations_verified=729, physical_cooutput_count=physical,
            parameterized_node_count=parameterized,
            use_mode="delete_only_after_full_host_multiset_match",
            free_supplier=False,
        ))
    return tuple(sorted(result, key=lambda row: row.loop_id))


@lru_cache(maxsize=1)
def _compile(path_text: str) -> RelationBasisAtlas:
    context = _context(path_text)
    fibers = tuple(_fiber_basis(fiber, context) for fiber in context.fibers)
    loops = _closed_loops(context)
    edge_rows = tuple(edge for fiber in fibers for edge in fiber.edges)
    atlas = RelationBasisAtlas.create(
        source_artifact_sha256=PLAN28_ARTIFACT_SHA256,
        source_bridge_atlas_id=PLAN28_BRIDGE_ATLAS_ID,
        source_chart_atlas_id=PLAN28_CHART_ATLAS_ID,
        fibers=fibers, closed_loops=loops,
        evaluated_pair_count=sum(row.evaluated_pair_count for row in fibers),
        retained_edge_count=len(edge_rows),
        vertex_count=sum(len(row.vertices) for row in fibers),
        serialized_ambiguity_count=context.serialized_ambiguity_count,
        serialized_ambiguities_factored=True,
        all_pair_paths_certified=True,
        classification_counts=tuple(sorted(Counter(
            row.ambiguity_classification for row in edge_rows
        ).items())),
        reduction_classification_counts=tuple(sorted(Counter(
            row.reduction_classification for row in edge_rows
        ).items())),
        closed_loop_size_counts=tuple(sorted(Counter(
            row.node_count for row in loops
        ).items())),
        orientation_policy="undirected_basis_host_pareto_orientation_only",
        application_authority="none_without_exact_host",
        free_bridge_node_count=0, complete=True,
    )
    _require(
        len(atlas.fibers) == 236 and atlas.vertex_count == 3_342
        and atlas.evaluated_pair_count == 45_739
        and atlas.retained_edge_count == 3_106
        and len(atlas.closed_loops) == 290
        and atlas.closed_loop_size_counts == ((2, 277), (3, 13)),
        "Plan-29 frozen relation-basis census changed",
    )
    return atlas


def compile_relation_basis(
    path: str | Path = DEFAULT_PLAN28_ARTIFACT,
) -> RelationBasisAtlas:
    """Build the complete deterministic Plan-29 forest from frozen JSON."""

    return _compile(str(Path(path).resolve()))


def verify_relation_basis(
    atlas: RelationBasisAtlas,
    path: str | Path = DEFAULT_PLAN28_ARTIFACT,
) -> bool:
    """Fail closed unless ``atlas`` is exactly the canonical frozen rebuild."""

    _require(type(atlas) is RelationBasisAtlas,
             "relation-basis verifier requires its strict atlas record")
    expected = compile_relation_basis(path)
    _require(atlas == expected and atlas.atlas_id == expected.atlas_id,
             "relation-basis record differs from canonical Kruskal rebuild")
    return True


def _fiber_by_id(atlas: RelationBasisAtlas, item_id: str) -> FiberRelationBasis:
    matches = tuple(row for row in atlas.fibers if row.item_id == item_id)
    _require(len(matches) == 1, "relation synthesis item is absent or ambiguous")
    return matches[0]


def synthesize_relation(
    atlas: RelationBasisAtlas, item_id: str,
    source_preimage_id: str, target_preimage_id: str,
    path: str | Path = DEFAULT_PLAN28_ARTIFACT,
) -> SynthesizedRelation:
    """Telescope the unique forest path and replay the direct endpoint rule.

    The requested source/target order is retained only as an algebraic path
    orientation.  The returned record has no authority to orient or apply the
    rewrite in a coordinate host.
    """

    _require(type(atlas) is RelationBasisAtlas
             and atlas.source_artifact_sha256 == PLAN28_ARTIFACT_SHA256,
             "relation synthesis requires the pinned strict atlas")
    verify_relation_basis(atlas, path)
    fiber = _fiber_by_id(atlas, item_id)
    vertices = dict(fiber.vertices)
    _require(source_preimage_id in vertices and target_preimage_id in vertices
             and source_preimage_id != target_preimage_id,
             "relation synthesis endpoints are not distinct vertices in one fiber")
    edge_by_id = {row.edge_id: row for row in fiber.edges}
    adjacency: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for edge in fiber.edges:
        left, right = edge.endpoint_preimage_ids
        adjacency[left].append((right, edge.edge_id))
        adjacency[right].append((left, edge.edge_id))
    queue = deque((source_preimage_id,))
    parent: dict[str, tuple[str, str] | None] = {source_preimage_id: None}
    while queue and target_preimage_id not in parent:
        current = queue.popleft()
        for neighbor, edge_id in sorted(adjacency[current]):
            if neighbor in parent:
                continue
            parent[neighbor] = (current, edge_id)
            queue.append(neighbor)
    _require(target_preimage_id in parent,
             "relation forest has no path between same-fiber endpoints")
    reversed_path: list[tuple[str, int]] = []
    current = target_preimage_id
    while current != source_preimage_id:
        previous, edge_id = parent[current]  # type: ignore[misc]
        edge = edge_by_id[edge_id]
        direction = 1 if edge.endpoint_preimage_ids == (previous, current) else -1
        reversed_path.append((edge_id, direction))
        current = previous
    directed_path = tuple(reversed(reversed_path))

    telescoped: Counter[str] = Counter()
    for edge_id, direction in directed_path:
        edge = edge_by_id[edge_id]
        left_full = _add_counters(edge.common_node_counter,
                                  edge.left_node_counter)
        right_full = _add_counters(edge.common_node_counter,
                                   edge.right_node_counter)
        delta = _signed_difference(right_full, left_full)
        telescoped.update({identifier: direction * count
                           for identifier, count in delta.items()})
    expected_delta = _signed_difference(vertices[target_preimage_id],
                                        vertices[source_preimage_id])
    _require(Counter({key: value for key, value in telescoped.items() if value})
             == expected_delta,
             "unique forest path does not telescope to its endpoint difference")

    context = _context(str(Path(path).resolve()))
    parts = _relation_parts(vertices[source_preimage_id],
                            vertices[target_preimage_id], context, replay=True)
    return SynthesizedRelation.create(
        atlas_id=atlas.atlas_id, item_id=item_id, view=fiber.view,
        source_preimage_id=source_preimage_id,
        target_preimage_id=target_preimage_id, path=directed_path,
        common_node_counter=parts.common_nodes,
        source_node_counter=parts.left_nodes,
        target_node_counter=parts.right_nodes,
        effect_required_counter=parts.effect_required,
        effect_produced_counter=parts.effect_produced,
        literal_left_counter=parts.literal_left,
        literal_right_counter=parts.literal_right,
        exact_effect_equal=True, equations_verified=729,
        orientation="source_to_target_request_only",
        application_authority="none_without_exact_host",
        free_supplier=False,
    )


__all__ = [
    "DEFAULT_PLAN28_ARTIFACT", "PLAN28_ARTIFACT_SHA256",
    "PLAN28_BRIDGE_ATLAS_ID", "PLAN28_CHART_ATLAS_ID",
    "Plan29RelationBasisError", "compile_relation_basis",
    "synthesize_relation", "verify_relation_basis",
]
