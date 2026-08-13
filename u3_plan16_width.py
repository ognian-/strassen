#!/usr/bin/env python3
"""Occurrence-scoped endpoint/context graphs and width atlas for Plan 16.

No graph-library dependency is required in the producer.  Graphs are stored
as canonical node/arc/edge tuples; exact directed vertex cuts use a small
integer max-flow implementation, and constructive elimination decompositions
are validated before their width can license a later parser design.
"""

from __future__ import annotations

from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from u3_anchor import fixed_anchor, spatial_class
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_plan15_chart import MAX_DERIVATION_DEPTH, ChartState, compile_charts
from u3_plan15_grammar import TermKey
from u3_plan16_quotient import QuotientAtlas, compile_quotient


MAX_CONTEXT_GRAPH_VERTICES = 75_000
MAX_CONTEXT_GRAPH_EDGES = 500_000
PARSER_MAX_WIDTH = 11
PARSER_MAX_BAG_SIGNATURES = 50_000
PARSER_MAX_TOTAL_ROWS = 500_000
PARSER_MAX_PROJECTED_JOINS = 2_000_000
MAX_DECOMPOSITION_VERTICES = 512
MAX_EXACT_WIDTH_COMPONENT_VERTICES = 64
MAX_EXACT_WIDTH_SEARCH_NODES = 1_000_000
MAX_EXACT_CUT_CERTIFICATE_VERTICES = 4_096
INF_CAPACITY = 1 << 50


class Plan16WidthError(ValueError):
    """An endpoint graph, context occurrence, cut, or decomposition is bad."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan16WidthError(message)


def _node_id(kind: str, payload: object) -> str:
    return f"{kind}:{stable_digest({'kind': kind, 'payload': payload})}"


def _term_payload(term: TermKey) -> list[object]:
    return [term[0], [list(row) for row in term[1]]]


def _term_difference(
    produced: Sequence[TermKey], required: Sequence[TermKey],
) -> tuple[tuple[int, int], ...]:
    coefficients: Counter[int] = Counter()
    for sign, terms in ((1, produced), (-1, required)):
        for _, entries in terms:
            for cell, coefficient in entries:
                coefficients[cell] += sign * coefficient
                if coefficients[cell] == 0:
                    del coefficients[cell]
    return tuple(sorted(coefficients.items()))


def _factor_witness_sha256(production: object) -> str:
    witness = getattr(production, "grammar_production", production)
    return stable_digest({
        "schema": "plan16_endpoint_factor_witness_v1",
        "production_id": production.production_id,
        "terms": [{
            "presentation_sign": term.presentation_sign,
            "column_index": term.column_index,
            "factors": [list(factor) for factor in term.factors],
            "unsigned_entries": [list(row)
                                 for row in term.unsigned_entries],
        } for term in witness.terms],
    })


@dataclass(frozen=True, slots=True, order=True)
class TypedNode:
    node_id: str
    kind: str
    label_digest: str
    junction: bool = False
    value_digest: str = ""
    role: str = ""
    term_key: TermKey | None = None
    resource_column: int | None = None
    transition_id: str = ""
    state_id: str = ""
    production_id: str = ""


@dataclass(frozen=True, slots=True)
class EndpointHyperarc:
    arc_id: str
    cone_id: str
    production_id: str
    required_terms: tuple[TermKey, ...]
    produced_terms: tuple[TermKey, ...]
    kind: str
    deficit: int
    resource_columns: tuple[int, ...]
    boundary_entries: tuple[tuple[int, int], ...]
    source_cost: int
    target_cost: int
    goal_pair: tuple[int, int] | None
    provenance_ids: tuple[str, ...]
    factor_witness_sha256: str
    orientation: str = "required_to_produced"

    def __post_init__(self) -> None:
        _require(type(self.arc_id) is str and len(self.arc_id) == 64,
                 "endpoint hyperarc ID is malformed")
        _require(type(self.cone_id) is str and self.cone_id,
                 "endpoint hyperarc cone ID is empty")
        _require(type(self.production_id) is str
                 and len(self.production_id) == 64,
                 "endpoint hyperarc production ID is malformed")
        _require(self.required_terms
                 == tuple(sorted(self.required_terms))
                 and self.produced_terms
                 == tuple(sorted(self.produced_terms)),
                 "endpoint hyperarc sides are noncanonical")
        _require(self.source_cost == len(self.required_terms)
                 and self.target_cost == len(self.produced_terms)
                 and self.deficit == self.source_cost - self.target_cost,
                 "endpoint hyperarc costs or deficit disagree")
        _require(self.boundary_entries == _term_difference(
            self.produced_terms, self.required_terms,
        ), "endpoint hyperarc boundary does not replay")
        columns = tuple(sorted({column for column, _ in (
            self.required_terms + self.produced_terms
        )}))
        _require(self.resource_columns == columns,
                 "endpoint hyperarc resource columns do not bind its sides")
        _require(self.goal_pair is None or (
            type(self.goal_pair) is tuple and len(self.goal_pair) == 2
            and self.goal_pair[0] < self.goal_pair[1]
        ), "endpoint hyperarc goal pair is malformed")
        _require(self.provenance_ids
                 == tuple(sorted(set(self.provenance_ids)))
                 and bool(self.provenance_ids),
                 "endpoint hyperarc provenance is empty or noncanonical")
        _require(type(self.factor_witness_sha256) is str
                 and len(self.factor_witness_sha256) == 64,
                 "endpoint hyperarc factor witness digest is malformed")
        _require(self.orientation == "required_to_produced",
                 "endpoint hyperarc orientation is ambiguous")


@dataclass(frozen=True, slots=True)
class EndpointHypergraph:
    cone_id: str
    demand_term: TermKey
    vertices: tuple[TermKey, ...]
    hyperarcs: tuple[EndpointHyperarc, ...]
    complete: bool
    missing_production_ids: tuple[str, ...] = ()
    active: bool = True


@dataclass(frozen=True, slots=True)
class ContextGraph:
    cone_id: str
    demand_term: TermKey
    nodes: tuple[TypedNode, ...]
    directed_edges: tuple[tuple[str, str], ...]
    incidence_edges: tuple[tuple[str, str], ...]
    primal_edges: tuple[tuple[str, str], ...]
    factor_scopes: tuple[tuple[str, tuple[str, ...]], ...]
    root_terminal_id: str
    demand_terminal_id: str
    complete: bool
    frontier: dict[str, object] | None
    root_provenance_frontier: dict[str, object] | None = None
    active: bool = True

    @property
    def node_by_id(self) -> Mapping[str, TypedNode]:
        return {row.node_id: row for row in self.nodes}


@dataclass(frozen=True, slots=True)
class CutCertificate:
    direction: str
    value: int | None
    cut_nodes: tuple[str, ...]
    typed_profile: tuple[tuple[str, int], ...]
    disconnects: bool
    authority: str


@dataclass(frozen=True, slots=True)
class DecompositionCertificate:
    method: str
    graph_kind: str
    bags: tuple[tuple[str, ...], ...]
    tree_edges: tuple[tuple[int, int], ...]
    width: int
    valid: bool
    vertex_coverage: bool
    edge_coverage: bool
    factor_scope_coverage: bool
    running_intersection: bool
    exact_width: bool = False
    search_frontier: dict[str, object] | None = None


@dataclass(frozen=True, slots=True)
class DemandWidthRecord:
    cone_id: str
    demand_term: TermKey
    endpoint_vertex_count: int
    endpoint_hyperarc_count: int
    context_vertex_count: int
    context_edge_count: int
    directed_cut: CutCertificate
    undirected_cut: CutCertificate
    restricted_cuts: tuple[CutCertificate, ...]
    connected_component_count: int
    biconnected_component_count: int
    articulation_nodes: tuple[str, ...]
    incidence_upper: DecompositionCertificate | None
    primal_upper: DecompositionCertificate | None
    incidence_lower_bound: int | None
    primal_lower_bound: int | None
    max_exposed_interface: int
    max_exposed_junction_interface: int
    max_bag_signature_count: int | None
    projected_total_rows: int | None
    projected_joins: int | None
    distinct_interface_value_count: int | None
    projection_executed: bool
    projection_reason: str
    parser_license: bool
    license_reason: str
    frontiers: tuple[dict[str, object], ...] = ()


@dataclass(frozen=True, slots=True)
class WidthAtlas:
    endpoint_graphs: tuple[EndpointHypergraph, ...]
    context_graphs: tuple[ContextGraph, ...]
    records: tuple[DemandWidthRecord, ...]
    quotient_sha256: str
    frontiers: tuple[dict[str, object], ...]

    @property
    def frontier(self) -> dict[str, object] | None:
        """Compatibility view; authority lives in the complete ledger."""

        return None if not self.frontiers else self.frontiers[0]

    @property
    def complete(self) -> bool:
        return not self.frontiers

    def to_data(self, *, include_graphs: bool = False) -> dict[str, object]:
        licenses = [row for row in self.records if row.parser_license]
        measured_interfaces = [
            row for row in self.records
            if row.primal_upper is not None and row.primal_upper.valid
        ]
        compact_frontiers = tuple(
            _compact_frontier(row) for row in self.frontiers
        )
        output = {
            "kind": "plan16_occurrence_scoped_width_atlas",
            "status": "complete" if self.complete else "unknown_frontier",
            "demand_record_count": len(self.records),
            "endpoint_graph_count": len(self.endpoint_graphs),
            "context_graph_count": len(self.context_graphs),
            "context_vertex_count": sum(len(row.nodes)
                                        for row in self.context_graphs),
            "context_edge_count": sum(len(row.incidence_edges)
                                      for row in self.context_graphs),
            "context_campaign_caps": {
                "vertices": MAX_CONTEXT_GRAPH_VERTICES,
                "incidence_edges": MAX_CONTEXT_GRAPH_EDGES,
                "semantics": "cumulative_atomic_occurrence_prefix",
            },
            "inactive_endpoint_graph_count": sum(
                not row.active for row in self.endpoint_graphs
            ),
            "missing_root_provenance_graph_count": sum(
                row.root_provenance_frontier is not None
                for row in self.context_graphs
            ),
            "missing_root_provenance_state_count": sum(
                0 if row.root_provenance_frontier is None else int(
                    row.root_provenance_frontier["missing_state_count"]
                ) for row in self.context_graphs
            ),
            "parser_license_count": len(licenses),
            "licensed_cone_ids": [row.cone_id for row in licenses],
            "primal_width_upper_histogram": dict(sorted(Counter(
                row.primal_upper.width for row in self.records
                if row.primal_upper is not None
            ).items())),
            "incidence_width_upper_histogram": dict(sorted(Counter(
                row.incidence_upper.width for row in self.records
                if row.incidence_upper is not None
            ).items())),
            "incidence_degeneracy_lower_histogram": dict(sorted(Counter(
                row.incidence_lower_bound for row in self.records
                if row.incidence_lower_bound is not None
            ).items())),
            "primal_degeneracy_lower_histogram": dict(sorted(Counter(
                row.primal_lower_bound for row in self.records
                if row.primal_lower_bound is not None
            ).items())),
            "exact_term_bag_interface_histogram": dict(sorted(Counter(
                row.max_exposed_interface for row in measured_interfaces
            ).items())),
            "exact_junction_term_bag_interface_histogram": dict(sorted(Counter(
                row.max_exposed_junction_interface
                for row in measured_interfaces
            ).items())),
            "bag_interface_measured_record_count": len(measured_interfaces),
            "bag_interface_unmeasured_record_count": (
                len(self.records) - len(measured_interfaces)
            ),
            "connected_component_histogram": dict(sorted(Counter(
                row.connected_component_count for row in self.records
            ).items())),
            "biconnected_component_histogram": dict(sorted(Counter(
                row.biconnected_component_count for row in self.records
            ).items())),
            "articulation_node_count": sum(
                len(row.articulation_nodes) for row in self.records
            ),
            "width_authority": {
                "upper": "validated_constructive_min_fill_decomposition",
                "lower": "degeneracy_lower_bound",
                "exact_width_claim_count": sum(
                    row.primal_upper is not None
                    and row.primal_upper.exact_width
                    for row in self.records
                ),
                "exact_method": (
                    "bounded_elimination_branch_and_bound_on_components_"
                    "of_at_most_64_vertices"
                ),
            },
            "directed_cut_histogram": dict(sorted(Counter(
                row.directed_cut.value for row in self.records
                if row.directed_cut.value is not None
            ).items())),
            "frontier": (None if not compact_frontiers
                         else compact_frontiers[0]),
            "frontier_count": len(self.frontiers),
            "frontiers": list(compact_frontiers),
            "frontier_serialization": (
                "compact_default_full_exact_witnesses_retained_in_context_graphs"
            ),
            "quotient_sha256": self.quotient_sha256,
            "width_namespace": [
                "root_demand_separator", "incidence_treewidth",
                "parser_primal_width", "all_exact_term_bag_interface",
                "exact_junction_term_bag_interface",
                "bag_interface_population",
                "core_treewidth", "correlation_width",
                "tensor_network_contraction_width",
            ],
        }
        output["width_sha256"] = stable_digest(output)
        if include_graphs:
            output["records"] = [_record_data(row) for row in self.records]
            output["endpoint_graphs"] = [
                _endpoint_graph_data(row) for row in self.endpoint_graphs
            ]
            output["full_frontiers"] = list(self.frontiers)
        return output


def _compact_frontier(row: Mapping[str, object]) -> dict[str, object]:
    """Serialize a frontier without duplicating its potentially huge witness.

    The full missing-state population remains in ``ContextGraph`` and in the
    atlas's internal frontier ledger.  Default reports retain an inclusive
    cursor plus population/digest authentication; ``include_graphs=True``
    exposes the full ledger for explicit witness transport.
    """

    output = dict(row)
    if row.get("reason") != "missing_root_construction_provenance":
        return output
    missing = tuple(row.get("missing_state_ids", ()))
    _require(
        bool(missing) and missing == tuple(sorted(set(missing)))
        and row.get("missing_state_count") == len(missing)
        and row.get("missing_state_set_sha256") == stable_digest(list(missing))
        and row.get("first_missing_state_id") == missing[0]
        and row.get("cursor_convention") == "inclusive_first_missing_state",
        "missing-root frontier witness/cursor is malformed",
    )
    output.pop("missing_state_ids", None)
    return output


def _record_data(row: DemandWidthRecord) -> dict[str, object]:
    return {
        "cone_id": row.cone_id,
        "demand_column": row.demand_term[0],
        "endpoint_vertex_count": row.endpoint_vertex_count,
        "endpoint_hyperarc_count": row.endpoint_hyperarc_count,
        "context_vertex_count": row.context_vertex_count,
        "context_edge_count": row.context_edge_count,
        "directed_cut": _cut_data(row.directed_cut),
        "undirected_cut": _cut_data(row.undirected_cut),
        "restricted_cuts": [_cut_data(value)
                            for value in row.restricted_cuts],
        "connected_component_count": row.connected_component_count,
        "biconnected_component_count": row.biconnected_component_count,
        "articulation_nodes": list(row.articulation_nodes),
        "incidence_width_upper": (None if row.incidence_upper is None
                                  else row.incidence_upper.width),
        "incidence_width_exact": (False if row.incidence_upper is None
                                  else row.incidence_upper.exact_width),
        "incidence_width_search_frontier": (
            None if row.incidence_upper is None
            else row.incidence_upper.search_frontier
        ),
        "primal_width_upper": (None if row.primal_upper is None
                               else row.primal_upper.width),
        "primal_width_exact": (False if row.primal_upper is None
                               else row.primal_upper.exact_width),
        "primal_width_search_frontier": (
            None if row.primal_upper is None
            else row.primal_upper.search_frontier
        ),
        "incidence_lower_bound": row.incidence_lower_bound,
        "primal_lower_bound": row.primal_lower_bound,
        "max_exposed_interface": row.max_exposed_interface,
        "max_exposed_junction_interface": (
            row.max_exposed_junction_interface
        ),
        "max_bag_signature_count": row.max_bag_signature_count,
        "projected_total_rows": row.projected_total_rows,
        "projected_joins": row.projected_joins,
        "distinct_interface_value_count": row.distinct_interface_value_count,
        "projection_executed": row.projection_executed,
        "projection_reason": row.projection_reason,
        "parser_license": row.parser_license,
        "license_reason": row.license_reason,
        "frontiers": list(row.frontiers),
    }


def _endpoint_graph_data(row: EndpointHypergraph) -> dict[str, object]:
    return {
        "cone_id": row.cone_id,
        "demand_term": _term_payload(row.demand_term),
        "active": row.active,
        "status": (
            "inactive_endpoint_unreachable" if not row.active else
            "complete" if row.complete else "unknown_frontier"
        ),
        "complete": row.complete,
        "missing_production_ids": list(row.missing_production_ids),
        "hyperarcs": [{
            "arc_id": arc.arc_id,
            "production_id": arc.production_id,
            "orientation": arc.orientation,
            "required_terms": [_term_payload(term)
                               for term in arc.required_terms],
            "produced_terms": [_term_payload(term)
                               for term in arc.produced_terms],
            "boundary_entries": [list(value)
                                 for value in arc.boundary_entries],
            "source_cost": arc.source_cost,
            "target_cost": arc.target_cost,
            "deficit": arc.deficit,
            "goal_pair": (None if arc.goal_pair is None
                          else list(arc.goal_pair)),
            "resource_columns": list(arc.resource_columns),
            "provenance_ids": list(arc.provenance_ids),
            "factor_witness_sha256": arc.factor_witness_sha256,
        } for arc in row.hyperarcs],
    }


def _cut_data(row: CutCertificate) -> dict[str, object]:
    return {
        "direction": row.direction,
        "value": row.value,
        "cut_nodes": list(row.cut_nodes),
        "typed_profile": dict(row.typed_profile),
        "disconnects": row.disconnects,
        "authority": row.authority,
    }


def _cone_inputs() -> tuple[object | None, tuple[ChartState, ...]]:
    try:
        from u3_plan16_cones import compile_cone_atlas
        atlas = compile_cone_atlas()
    except (ImportError, NotImplementedError):
        charts = compile_charts()
        return None, tuple(sorted((*charts.forward_states,
                                   *charts.backward_states),
                                  key=lambda row: row.state_id))
    return atlas, atlas.exact_overlay_states


def build_endpoint_hypergraphs() -> tuple[EndpointHypergraph, ...]:
    from u3_plan16_resume import compile_g15_registry

    registry = compile_g15_registry()
    cone_atlas, _ = _cone_inputs()
    if cone_atlas is None:
        from u3_plan15_grammar import compile_grammar
        grammar = compile_grammar()
        reachable = set(grammar.structurally_reachable_demands)
        relevant_ids = tuple(row.production_id
                             for row in grammar.relevant_productions)
        cone_rows = [
            (stable_digest(("fallback_cone", demand)), demand,
             demand in reachable, False,
             relevant_ids if demand in reachable else ())
            for demand in registry.demands
        ]
    else:
        cone_rows = [
            (cone.cone_id, cone.demand_term, cone.active,
             cone.complete, cone.production_ids)
            for cone in cone_atlas.cones
        ]
    by_id = registry.by_id
    output = []
    for cone_id, demand, active, complete, production_ids in cone_rows:
        arcs = []
        vertices = {demand}
        missing = []
        for production_id in production_ids:
            production = by_id.get(production_id)
            if production is None:
                missing.append(production_id)
                continue
            vertices.update(production.required_terms)
            vertices.update(production.produced_terms)
            arcs.append(EndpointHyperarc(
                stable_digest((cone_id, production.production_id)), cone_id,
                production.production_id, production.required_terms,
                production.produced_terms, production.kind,
                production.deficit, production.resource_columns,
                production.boundary_entries, production.source_cost,
                production.target_cost, production.goal_pair,
                production.provenance_ids,
                _factor_witness_sha256(production),
            ))
        output.append(EndpointHypergraph(
            cone_id, demand, tuple(sorted(vertices)),
            tuple(sorted(arcs, key=lambda row: row.arc_id)),
            bool(active and complete and not missing), tuple(sorted(missing)),
            bool(active),
        ))
    return tuple(sorted(output, key=lambda row: row.cone_id))


def _add_node(
    nodes: dict[str, TypedNode], kind: str, payload: object, *,
    junction: bool = False, value: object | None = None, role: str = "",
    term_key: TermKey | None = None, resource_column: int | None = None,
    transition_id: str = "", state_id: str = "", production_id: str = "",
) -> str:
    node_id = _node_id(kind, payload)
    candidate = TypedNode(
        node_id, kind, stable_digest(payload), junction,
        "" if value is None else stable_digest(value),
        role, term_key, resource_column, transition_id, state_id,
        production_id,
    )
    old = nodes.setdefault(node_id, candidate)
    _require(old == candidate, "one typed-node ID acquired unequal semantics")
    return node_id


def _selected_states_and_root_provenance(
    cone: EndpointHypergraph, states: Sequence[ChartState],
    transitions: Sequence[object],
    production_by_id: Mapping[str, object] | None,
    literal_root_terms: tuple[TermKey, ...],
) -> tuple[set[str], dict[str, object] | None]:
    """Select H_ctx states and expose every state not constructed from root.

    Construction provenance is transitive.  An incoming edge is insufficient:
    a producer cycle disconnected from the literal signed coordinate root is
    still missing provenance.  Only exact, applied in-cone transition endpoints
    participate in the forward closure.
    """

    state_by_id = {state.state_id: state for state in states}
    selected_ids = {
        getattr(row, "source_state_id") for row in transitions
        if getattr(row, "cone_id", None) == cone.cone_id
    } | {
        getattr(row, "result_state_id") for row in transitions
        if getattr(row, "cone_id", None) == cone.cone_id
        and getattr(row, "result_state_id", None) is not None
    }
    selected_ids.update(
        state.state_id for state in states
        if state.direction == "forward" and state.depth == 0
    )
    selected_ids.update(
        state.state_id for state in states if cone.demand_term in state.terms
    )
    if not selected_ids:
        selected_ids = {state.state_id for state in states
                        if state.direction == "forward" and (
                            state.depth == 0 or cone.demand_term in state.terms
                        )}
    selected_ids &= set(state_by_id)
    root_state_ids = {
        state_id for state_id in selected_ids
        if _is_literal_coordinate_root(
            state_by_id[state_id], literal_root_terms,
        )
    }
    exact_edges: list[tuple[str, str]] = []
    for row in transitions:
        if (getattr(row, "cone_id", None) != cone.cone_id
                or getattr(row, "reason", None) != "applied"):
            continue
        source_id = getattr(row, "source_state_id", None)
        result_id = getattr(row, "result_state_id", None)
        production_id = getattr(row, "production_id", None)
        if (source_id not in selected_ids or result_id not in selected_ids
                or production_by_id is None
                or production_id not in production_by_id):
            continue
        if _transition_replays_exact_endpoint(
            state_by_id[source_id], state_by_id[result_id],
            production_by_id[production_id], literal_root_terms,
        ):
            exact_edges.append((source_id, result_id))
    successors: dict[str, set[str]] = defaultdict(set)
    for source_id, result_id in exact_edges:
        successors[source_id].add(result_id)
    root_reachable = set(root_state_ids)
    agenda = list(sorted(root_state_ids, reverse=True))
    while agenda:
        source_id = agenda.pop()
        for result_id in sorted(successors.get(source_id, ())):
            if result_id not in root_reachable:
                root_reachable.add(result_id)
                agenda.append(result_id)
    missing = tuple(sorted(
        selected_ids - root_reachable
    ))
    frontier = None if not missing else {
        "reason": "missing_root_construction_provenance",
        "missing_state_ids": list(missing),
        "missing_state_count": len(missing),
        "missing_state_set_sha256": stable_digest(list(missing)),
        "first_missing_state_id": missing[0],
        "cursor_convention": "inclusive_first_missing_state",
    }
    return selected_ids, frontier


def _is_literal_coordinate_root(
    state: ChartState, literal_root_terms: tuple[TermKey, ...],
) -> bool:
    """Recognize the one literal signed block root by its full application."""

    return (
        state.direction == "forward"
        and state.depth == 0
        and tuple(state.terms) == literal_root_terms
        and tuple(state.boundary_entries) == ()
        and tuple(state.goal_pairs) == ()
        and tuple(state.resource_columns) == ()
        and getattr(state, "demand_term", None) is None
        and getattr(state, "junction_component_count", 0) == 0
        and tuple(getattr(state, "derivation_contexts", ((),))) == ((),)
    )


def _transition_replays_exact_endpoint(
    source: ChartState, result: ChartState, production: object,
    literal_root_terms: tuple[TermKey, ...],
) -> bool:
    """Replay the provenance edge without trusting its serialized endpoints."""

    witness = getattr(production, "grammar_production", production)
    required = set(witness.required_terms)
    produced = set(witness.produced_terms)
    source_terms = set(source.terms)
    if (source.direction != "forward" or result.direction != "forward"
            or not required <= source_terms
            or any(column in set(fixed_anchor().indices)
                   for column, _ in required)):
        return False
    expected_terms = tuple(sorted((source_terms - required) | produced))
    if expected_terms != tuple(result.terms):
        return False
    if (_term_difference(source.terms, literal_root_terms)
            != tuple(source.boundary_entries)
            or _term_difference(result.terms, literal_root_terms)
            != tuple(result.boundary_entries)
            or _term_difference(witness.produced_terms, witness.required_terms)
            != tuple(witness.boundary_entries)):
        return False
    # Add sparse boundaries explicitly while retaining exact coefficients.
    coefficients: Counter[int] = Counter(dict(source.boundary_entries))
    coefficients.update(dict(witness.boundary_entries))
    expected_boundary = tuple(sorted(
        (cell, value) for cell, value in coefficients.items() if value
    ))
    if expected_boundary != tuple(result.boundary_entries):
        return False
    expected_pairs = tuple(source.goal_pairs)
    goal_pair = getattr(witness, "goal_pair", None)
    if goal_pair is not None:
        if set(goal_pair) & {goal for pair in expected_pairs for goal in pair}:
            return False
        expected_pairs = tuple(sorted(expected_pairs + (goal_pair,)))
    production_columns = {
        column for column, _ in (
            witness.required_terms + witness.produced_terms
        )
    }
    eligible_contexts = tuple(
        context for context in source.derivation_contexts
        if len(context) < MAX_DERIVATION_DEPTH
    )
    expected_contexts = {
        context + (witness.production_id,) for context in eligible_contexts
    }
    return (
        bool(expected_contexts)
        and expected_contexts <= set(result.derivation_contexts)
        and tuple(result.goal_pairs) == expected_pairs
        and tuple(result.resource_columns) == tuple(sorted(
            set(source.resource_columns) | production_columns
        ))
    )


def _context_graph_for_cone(
    cone: EndpointHypergraph, states: Sequence[ChartState],
    transitions: Sequence[object], quotient: QuotientAtlas,
    *, maximum_vertices: int,
    maximum_edges: int = MAX_CONTEXT_GRAPH_EDGES,
    production_by_id: Mapping[str, object] | None = None,
    literal_root_terms: tuple[TermKey, ...] | None = None,
) -> ContextGraph:
    nodes: dict[str, TypedNode] = {}
    directed: set[tuple[str, str]] = set()
    incidence: set[tuple[str, str]] = set()
    scopes: dict[str, set[str]] = defaultdict(set)
    records = compile_columns()
    if literal_root_terms is None:
        from u3_plan15_grammar import compile_grammar
        literal_root_terms = compile_grammar().root_terms
    root_terminal = _add_node(nodes, "root_terminal", cone.cone_id)
    demand_terminal = _add_node(nodes, "demand_terminal", cone.cone_id)
    state_by_id = {state.state_id: state for state in states}
    selected_ids, root_provenance_frontier = (
        _selected_states_and_root_provenance(
            cone, states, transitions, production_by_id, literal_root_terms,
        )
    )
    state_nodes: dict[str, str] = {}
    state_scopes: dict[str, set[str]] = defaultdict(set)
    state_term_ports: dict[tuple[str, TermKey], str] = {}

    def primal_edges() -> tuple[tuple[str, str], ...]:
        primal: set[tuple[str, str]] = set()
        for scope in scopes.values():
            values = sorted(scope)
            for index, left in enumerate(values):
                for right in values[index + 1:]:
                    primal.add((left, right))
        return tuple(sorted(primal))

    def capped_graph(reason: str, marker: str) -> ContextGraph:
        # Caps are checked before a complete state or transition occurrence is
        # committed.  Thus this prefix contains no sliced factor/state bundle.
        ordered = tuple(sorted(nodes.values()))
        return ContextGraph(
            cone.cone_id, cone.demand_term, ordered,
            tuple(sorted(directed)), tuple(sorted(incidence)),
            primal_edges(), tuple(sorted(
                (factor, tuple(sorted(values)))
                for factor, values in scopes.items()
            )),
            root_terminal, demand_terminal, False,
            {"reason": reason, "first_unvisited_id": marker},
            root_provenance_frontier,
            cone.active,
        )
    for state_id in sorted(selected_ids):
        state = state_by_id.get(state_id)
        if state is None:
            continue
        bundle_nodes: dict[str, TypedNode] = {}
        bundle_incidence: set[tuple[str, str]] = set()
        bundle_directed: set[tuple[str, str]] = set()
        bundle_scope: set[str] = set()
        bundle_ports: dict[tuple[str, TermKey], str] = {}
        sid = _add_node(bundle_nodes, "state", (cone.cone_id, state_id),
                        state_id=state_id)
        bundle_scope.add(sid)
        for ordinal, term in enumerate(state.terms):
            port = _add_node(
                bundle_nodes, "term_port",
                (cone.cone_id, state_id, ordinal, _term_payload(term)),
                junction=spatial_class(records[term[0]]) == "junction",
                value=_term_payload(term),
                role="live_endpoint", term_key=term, state_id=state_id,
            )
            bundle_incidence.add(tuple(sorted((sid, port))))
            bundle_scope.add(port)
            bundle_ports[(state_id, term)] = port
        for pair_index, pair in enumerate(state.goal_pairs):
            for goal in pair:
                token = _add_node(bundle_nodes, "goal_token",
                                  (cone.cone_id, state_id, pair_index, goal),
                                  value=("goal", goal), state_id=state_id)
                bundle_incidence.add(tuple(sorted((sid, token))))
                bundle_scope.add(token)
        endpoint_columns = {column for column, _ in state.terms}
        for column in state.resource_columns:
            role = ("live_exposed" if column in endpoint_columns
                    else "historical_frozen")
            token = _add_node(bundle_nodes, "resource_token",
                              (cone.cone_id, state_id, role, column),
                              value=(role, column), role=role,
                              resource_column=column, state_id=state_id)
            bundle_incidence.add(tuple(sorted((sid, token))))
            bundle_scope.add(token)
        if state.direction == "forward" and state.depth == 0:
            bundle_directed.add((root_terminal, sid))
            bundle_incidence.add(tuple(sorted((root_terminal, sid))))
        if cone.demand_term in state.terms:
            bundle_directed.add((sid, demand_terminal))
            bundle_incidence.add(tuple(sorted((sid, demand_terminal))))
        _require(not (set(bundle_nodes) & set(nodes)),
                 "state occurrence node collides with an earlier bundle")
        if len(nodes) + len(bundle_nodes) > maximum_vertices:
            return capped_graph("context_vertex_cap", state_id)
        if len(incidence | bundle_incidence) > maximum_edges:
            return capped_graph("context_edge_cap", state_id)
        nodes.update(bundle_nodes)
        incidence.update(bundle_incidence)
        directed.update(bundle_directed)
        state_nodes[state_id] = sid
        state_scopes[state_id].update(bundle_scope)
        state_term_ports.update(bundle_ports)

    for transition in sorted(transitions,
                             key=lambda row: getattr(row, "transition_id")):
        if getattr(transition, "cone_id", None) != cone.cone_id:
            continue
        source_id = getattr(transition, "source_state_id")
        result_id = getattr(transition, "result_state_id")
        if source_id not in state_nodes or result_id not in state_nodes:
            continue
        production = (None if production_by_id is None else
                      production_by_id.get(transition.production_id))
        if production is None:
            return capped_graph(
                "missing_registry_production", transition.production_id,
            )
        required_terms = tuple(production.required_terms)
        produced_terms = tuple(production.produced_terms)
        source = state_by_id[source_id]
        result = state_by_id[result_id]
        expected_result_terms = tuple(sorted(
            (set(source.terms) - set(required_terms)) | set(produced_terms)
        ))
        _require(set(required_terms) <= set(source.terms)
                 and expected_result_terms == tuple(result.terms),
                 "stored transition is not the exact production application")

        # Assemble the complete transition occurrence off-graph.  It is
        # committed as one unit only after both campaign budgets admit it.
        bundle_nodes: dict[str, TypedNode] = {}
        bundle_directed: set[tuple[str, str]] = set()
        bundle_incidence: set[tuple[str, str]] = set()
        bundle_scope: set[str] = set()
        witness_digest = _factor_witness_sha256(production)
        factor = _add_node(bundle_nodes, "factor", (
            cone.cone_id, transition.transition_id,
            transition.production_id, transition.reason,
            witness_digest,
        ), value=(transition.production_id, witness_digest),
            role="exact_production_witness",
            transition_id=transition.transition_id,
            production_id=transition.production_id)
        source_node, result_node = state_nodes[source_id], state_nodes[result_id]
        bundle_directed.update(((source_node, factor), (factor, result_node)))
        bundle_incidence.update((tuple(sorted((source_node, factor))),
                                 tuple(sorted((factor, result_node)))))
        bundle_scope.update(state_scopes[source_id] | state_scopes[result_id])
        retained_terms = set(source.terms) & set(result.terms)
        for ordinal, term in enumerate(sorted(retained_terms)):
            gluing = _add_node(bundle_nodes, "gluing", (
                cone.cone_id, transition.transition_id, ordinal,
                _term_payload(term),
            ), junction=spatial_class(records[term[0]]) == "junction",
                value=_term_payload(term), role="retained_live",
                term_key=term, transition_id=transition.transition_id,
                production_id=transition.production_id)
            bundle_incidence.update((tuple(sorted((factor, gluing))),
                                     tuple(sorted((source_node, gluing))),
                                     tuple(sorted((result_node, gluing)))))
            for state_id in (source_id, result_id):
                port = state_term_ports.get((state_id, term))
                _require(port is not None,
                         "retained live term lacks an occurrence port")
                bundle_incidence.add(tuple(sorted((gluing, port))))
                bundle_scope.add(port)
            bundle_scope.add(gluing)
        for role, terms in (("required", required_terms),
                            ("produced", produced_terms)):
            for term in sorted(terms):
                operation_port = _add_node(bundle_nodes, "term_port", (
                    cone.cone_id, transition.transition_id, role,
                    _term_payload(term),
                ), junction=spatial_class(records[term[0]]) == "junction",
                    value=_term_payload(term), role=role, term_key=term,
                    transition_id=transition.transition_id,
                    production_id=transition.production_id)
                state_id = source_id if role == "required" else result_id
                state_port = state_term_ports.get((state_id, term))
                equality = _add_node(bundle_nodes, "gluing", (
                    cone.cone_id, transition.transition_id, role,
                    _term_payload(term),
                ), junction=spatial_class(records[term[0]]) == "junction",
                    value=_term_payload(term), role=f"{role}_equality",
                    term_key=term, transition_id=transition.transition_id,
                    production_id=transition.production_id)
                bundle_incidence.update((
                    tuple(sorted((factor, operation_port))),
                    tuple(sorted((factor, equality))),
                    tuple(sorted((operation_port, equality))),
                ))
                bundle_scope.update((operation_port, equality))
                _require(state_port is not None,
                         f"{role} term lacks an exact state occurrence port")
                bundle_incidence.add(tuple(sorted((equality, state_port))))
                bundle_scope.add(state_port)
        required_columns = {column for column, _ in required_terms}
        produced_columns = {column for column, _ in produced_terms}
        retained_columns = {column for column, _ in retained_terms}
        historical_columns = set(source.resource_columns) - required_columns
        resource_roles = (
            ("historical_frozen", historical_columns),
            ("required", required_columns),
            ("produced", produced_columns),
            ("legally_shared", required_columns & set(source.resource_columns)),
            ("retained_live", retained_columns),
        )
        for resource_role, columns in resource_roles:
            for column in sorted(columns):
                token = _add_node(bundle_nodes, "resource_token", (
                    cone.cone_id, transition.transition_id,
                    resource_role, column,
                ), value=(resource_role, column), role=resource_role,
                    resource_column=column,
                    transition_id=transition.transition_id,
                    production_id=transition.production_id)
                bundle_incidence.add(tuple(sorted((factor, token))))
                bundle_scope.add(token)
        for scoped in bundle_scope:
            if scoped != factor:
                bundle_incidence.add(tuple(sorted((factor, scoped))))
        _require(not (set(bundle_nodes) & set(nodes)),
                 "transition occurrence node collides with an earlier bundle")
        if len(nodes) + len(bundle_nodes) > maximum_vertices:
            return capped_graph("context_vertex_cap", transition.transition_id)
        if len(incidence | bundle_incidence) > maximum_edges:
            return capped_graph("context_edge_cap", transition.transition_id)
        nodes.update(bundle_nodes)
        directed.update(bundle_directed)
        incidence.update(bundle_incidence)
        scopes[factor].update(bundle_scope)

    return ContextGraph(
        cone.cone_id, cone.demand_term, tuple(sorted(nodes.values())),
        tuple(sorted(directed)), tuple(sorted(incidence)),
        primal_edges(),
        tuple(sorted((factor, tuple(sorted(values)))
                     for factor, values in scopes.items())),
        root_terminal, demand_terminal,
        bool(cone.complete and root_provenance_frontier is None), None,
        root_provenance_frontier,
        cone.active,
    )


def build_context_graphs(
    endpoint_graphs: Sequence[EndpointHypergraph], quotient: QuotientAtlas,
) -> tuple[ContextGraph, ...]:
    from u3_plan16_resume import compile_g15_registry
    from u3_plan15_grammar import compile_grammar

    cone_atlas, states = _cone_inputs()
    production_by_id = compile_g15_registry().by_id
    literal_root_terms = compile_grammar().root_terms
    transitions = () if cone_atlas is None else cone_atlas.transitions
    transitions_by_cone: dict[str, list[object]] = defaultdict(list)
    for row in transitions:
        transitions_by_cone[row.cone_id].append(row)
    state_by_id = {row.state_id: row for row in states}
    cone_state_ids = ({cone.cone_id: cone.state_ids for cone in cone_atlas.cones}
                      if cone_atlas is not None else {})
    output = []
    used_vertices = 0
    used_edges = 0
    for cone in endpoint_graphs:
        remaining_vertices = MAX_CONTEXT_GRAPH_VERTICES - used_vertices
        remaining_edges = MAX_CONTEXT_GRAPH_EDGES - used_edges
        selected_states = tuple(
            state_by_id[state_id] for state_id in cone_state_ids.get(
                cone.cone_id, tuple(state_by_id)
            ) if state_id in state_by_id
        )
        cone_transitions = transitions_by_cone.get(cone.cone_id, ())
        if remaining_vertices < 2 or remaining_edges < 2:
            root = _node_id("root_terminal", cone.cone_id)
            demand = _node_id("demand_terminal", cone.cone_id)
            _, provenance_frontier = _selected_states_and_root_provenance(
                cone, selected_states, cone_transitions, production_by_id,
                literal_root_terms,
            )
            output.append(ContextGraph(
                cone.cone_id, cone.demand_term, (), (), (), (), (), root,
                demand, False, {"reason": (
                    "campaign_context_vertex_cap"
                    if remaining_vertices < 2 else
                    "campaign_context_edge_cap"
                )},
                provenance_frontier,
                cone.active,
            ))
            continue
        graph = _context_graph_for_cone(
            cone, selected_states, cone_transitions,
            quotient, maximum_vertices=remaining_vertices,
            maximum_edges=max(0, remaining_edges),
            production_by_id=production_by_id,
            literal_root_terms=literal_root_terms,
        )
        output.append(graph)
        used_vertices += len(graph.nodes)
        used_edges += len(graph.incidence_edges)
        _require(used_vertices <= MAX_CONTEXT_GRAPH_VERTICES
                 and used_edges <= MAX_CONTEXT_GRAPH_EDGES,
                 "context campaign exceeded its cumulative graph caps")
    return tuple(output)


def _adjacency(
    nodes: Iterable[str], edges: Iterable[tuple[str, str]], *,
    directed: bool = False,
) -> dict[str, set[str]]:
    output = {node: set() for node in nodes}
    for left, right in edges:
        output.setdefault(left, set()).add(right)
        if not directed:
            output.setdefault(right, set()).add(left)
    return output


def _reachable(
    adjacency: Mapping[str, set[str]], source: str,
    removed: set[str] | frozenset[str] = frozenset(),
) -> set[str]:
    if source in removed:
        return set()
    seen = {source}; agenda = [source]
    while agenda:
        node = agenda.pop()
        for other in adjacency.get(node, ()):
            if other not in removed and other not in seen:
                seen.add(other); agenda.append(other)
    return seen


def _connectivity_structure(
    nodes: Sequence[str], edges: Sequence[tuple[str, str]],
) -> tuple[int, int, tuple[str, ...]]:
    """Return components, vertex-biconnected blocks, and articulations."""

    adjacency = _adjacency(nodes, edges)
    discovery: dict[str, int] = {}
    low: dict[str, int] = {}
    parent: dict[str, str | None] = {}
    child_count: Counter[str] = Counter()
    articulation: set[str] = set()
    edge_stack: list[tuple[str, str]] = []
    biconnected = 0
    clock = 0
    components = 0
    for root in sorted(nodes):
        if root in discovery:
            continue
        components += 1
        clock += 1
        discovery[root] = low[root] = clock
        parent[root] = None
        stack: list[tuple[str, object]] = [(root, iter(sorted(adjacency[root])))]
        component_had_edge = False
        while stack:
            node, iterator = stack[-1]
            try:
                other = next(iterator)  # type: ignore[arg-type]
            except StopIteration:
                stack.pop()
                previous = parent[node]
                if previous is None:
                    if child_count[node] > 1:
                        articulation.add(node)
                    if edge_stack:
                        biconnected += 1; edge_stack.clear()
                    elif not component_had_edge:
                        biconnected += 1
                    continue
                low[previous] = min(low[previous], low[node])
                if low[node] >= discovery[previous]:
                    if parent[previous] is not None:
                        articulation.add(previous)
                    biconnected += 1
                    while edge_stack:
                        edge = edge_stack.pop()
                        if edge == (previous, node) or edge == (node, previous):
                            break
                continue
            if other not in discovery:
                component_had_edge = True
                parent[other] = node
                child_count[node] += 1
                edge_stack.append((node, other))
                clock += 1
                discovery[other] = low[other] = clock
                stack.append((other, iter(sorted(adjacency[other]))))
            elif other != parent[node] and discovery[other] < discovery[node]:
                low[node] = min(low[node], discovery[other])
                edge_stack.append((node, other))
    return components, biconnected, tuple(sorted(articulation))


def _max_flow_cut(
    graph: ContextGraph, *, directed: bool,
    cuttable_kind: str | None = None,
) -> CutCertificate:
    cut_name = (("directed" if directed else "undirected")
                + ("_all" if cuttable_kind is None else
                   f"_{cuttable_kind}_only"))
    if not graph.active:
        return CutCertificate(
            cut_name, None, (), (), False,
            "unavailable_inactive_endpoint_cone",
        )
    # The directed dependency spine records state -> factor -> state.  Typed
    # occurrence nodes decorate those applications through the undirected
    # incidence graph, but are deliberately not invented as causal steps.
    # A directed cut restricted to such decorations is therefore undefined,
    # not a separator of infinite size.
    if directed and cuttable_kind in {
        "term_port", "junction_port", "resource_token", "goal_token",
        "gluing",
    }:
        return CutCertificate(
            cut_name, None, (), (), False,
            "unavailable_typed_nodes_not_on_directed_transition_spine",
        )
    node_ids = [row.node_id for row in graph.nodes]
    exact_minimality_authorized = (
        graph.complete
        and len(node_ids) <= MAX_EXACT_CUT_CERTIFICATE_VERTICES
    )

    def authority(complete_graph_authority: str,
                  bounded_graph_authority: str) -> str:
        if not graph.complete:
            return (
                "diagnostic_incomplete_occurrence_graph:"
                + bounded_graph_authority
            )
        return (complete_graph_authority if exact_minimality_authorized
                else bounded_graph_authority)
    if (graph.root_terminal_id not in node_ids
            or graph.demand_terminal_id not in node_ids):
        return CutCertificate(
            cut_name, None, (), (), False,
            "unavailable_missing_superterminal",
        )
    edges = graph.directed_edges if directed else graph.incidence_edges
    adjacency = _adjacency(node_ids, edges, directed=directed)
    if graph.demand_terminal_id not in _reachable(
        adjacency, graph.root_terminal_id
    ):
        return CutCertificate(
            cut_name, 0, (), (), True,
            authority(
                "exact_no_path_in_declared_occurrence_graph",
                "constructive_no_path_minimality_unchecked",
            ),
        )
    capacity: dict[tuple[str, str], int] = defaultdict(int)
    residual_adj: dict[str, set[str]] = defaultdict(set)

    def add_edge(left: str, right: str, value: int) -> None:
        capacity[(left, right)] += value
        residual_adj[left].add(right); residual_adj[right].add(left)

    terminals = {graph.root_terminal_id, graph.demand_terminal_id}
    node_map = graph.node_by_id
    for node in node_ids:
        row = node_map[node]
        finite = cuttable_kind is None or (
            row.kind == cuttable_kind
            or (cuttable_kind == "junction_port"
                and row.kind in {"term_port", "gluing"}
                and row.junction)
        )
        add_edge(node + ":in", node + ":out",
                 INF_CAPACITY if node in terminals or not finite else 1)
    for left, right in edges:
        add_edge(left + ":out", right + ":in", INF_CAPACITY)
        if not directed:
            add_edge(right + ":out", left + ":in", INF_CAPACITY)
    source = graph.root_terminal_id + ":out"
    sink = graph.demand_terminal_id + ":in"
    flow: dict[tuple[str, str], int] = defaultdict(int)
    total = 0
    while True:
        parent = {source: None}; agenda = deque([source])
        while agenda and sink not in parent:
            left = agenda.popleft()
            for right in sorted(residual_adj[left]):
                if (right not in parent
                        and capacity[(left, right)] - flow[(left, right)] > 0):
                    parent[right] = left; agenda.append(right)
        if sink not in parent:
            break
        amount = INF_CAPACITY
        node = sink
        while parent[node] is not None:
            previous = parent[node]
            amount = min(amount, capacity[(previous, node)]
                         - flow[(previous, node)])
            node = previous
        node = sink
        while parent[node] is not None:
            previous = parent[node]
            flow[(previous, node)] += amount
            flow[(node, previous)] -= amount
            node = previous
        total += amount
        if total >= INF_CAPACITY:
            break
    residual = defaultdict(set)
    for left in residual_adj:
        for right in residual_adj[left]:
            if capacity[(left, right)] - flow[(left, right)] > 0:
                residual[left].add(right)
    source_side = _reachable(residual, source)
    if total >= INF_CAPACITY:
        return CutCertificate(
            cut_name,
            None, (), (), False,
            authority(
                "exact_no_finite_separator_in_declared_node_type",
                "constructive_no_finite_separator_minimality_unchecked",
            ),
        )
    cut = tuple(sorted(
        node for node in node_ids if node not in terminals
        and node + ":in" in source_side and node + ":out" not in source_side
    ))
    original = _adjacency(node_ids, edges, directed=directed)
    disconnects = graph.demand_terminal_id not in _reachable(
        original, graph.root_terminal_id, set(cut)
    )
    profile = Counter({
        "state": 0, "factor": 0, "term_port": 0,
        "junction_port": 0, "resource_token": 0,
        "goal_token": 0, "gluing": 0,
    })
    for node in cut:
        row = node_map[node]
        profile[row.kind] += 1
        if row.kind in {"term_port", "gluing"} and row.junction:
            profile["junction_port"] += 1
    value = len(cut)
    return CutCertificate(
        cut_name, value, cut,
        tuple(sorted(profile.items())), disconnects,
        authority(
            "exact_unit_vertex_cut_node_split_max_flow",
            "constructive_separator_minimality_unchecked",
        ),
    )


def _min_fill_order(
    nodes: Sequence[str], edges: Sequence[tuple[str, str]],
) -> tuple[tuple[str, ...], tuple[tuple[str, ...], ...], int]:
    adjacency = _adjacency(nodes, edges)
    order = []; bags = []; width = 0
    while adjacency:
        candidates = []
        for node, neighbors in adjacency.items():
            values = sorted(neighbors)
            missing = sum(
                right not in adjacency[left]
                for index, left in enumerate(values)
                for right in values[index + 1:]
            )
            candidates.append((missing, len(values), node))
        _, _, node = min(candidates)
        neighbors = sorted(adjacency[node])
        bag = tuple(sorted((node, *neighbors)))
        bags.append(bag); order.append(node); width = max(width, len(bag) - 1)
        for index, left in enumerate(neighbors):
            for right in neighbors[index + 1:]:
                adjacency[left].add(right); adjacency[right].add(left)
        for other in neighbors:
            adjacency[other].discard(node)
        del adjacency[node]
    return tuple(order), tuple(bags), width


def _certificate_from_order(
    nodes: Sequence[str], edges: Sequence[tuple[str, str]], *,
    graph_kind: str, order: Sequence[str], method: str,
    factor_scopes: Sequence[tuple[str, tuple[str, ...]]] = (),
    exact_width: bool = False,
    search_frontier: dict[str, object] | None = None,
) -> DecompositionCertificate:
    _require(len(order) == len(nodes) and set(order) == set(nodes),
             "elimination order is not a permutation of graph vertices")
    adjacency = _adjacency(nodes, edges)
    bags_list = []
    width = 0
    for node in order:
        neighbors = sorted(adjacency[node])
        bag = tuple(sorted((node, *neighbors)))
        bags_list.append(bag)
        width = max(width, len(bag) - 1)
        for index, left in enumerate(neighbors):
            for right in neighbors[index + 1:]:
                adjacency[left].add(right)
                adjacency[right].add(left)
        for other in neighbors:
            adjacency[other].discard(node)
        del adjacency[node]
    bags = tuple(bags_list)
    position = {node: index for index, node in enumerate(order)}
    tree_edges = []
    component_roots = []
    for index, bag in enumerate(bags):
        later = [node for node in bag if position[node] > index]
        if later:
            tree_edges.append((index, min(position[node] for node in later)))
        else:
            component_roots.append(index)
    # A tree decomposition of a disconnected graph may connect component
    # bag trees arbitrarily; the empty intersections preserve running
    # intersection and give one validated tree certificate.
    for left, right in zip(component_roots, component_roots[1:]):
        tree_edges.append((left, right))
    if bags:
        _require(all(0 <= left < len(bags) and 0 <= right < len(bags)
                     for left, right in tree_edges),
                 "decomposition parent index is invalid")
    covered_vertices = set().union(*(map(set, bags))) if bags else set()
    vertex_ok = covered_vertices == set(nodes)
    edge_ok = all(any({left, right} <= set(bag) for bag in bags)
                  for left, right in edges)
    scope_ok = (edge_ok if graph_kind == "incidence" else all(
        any(set(scope) <= set(bag) for bag in bags)
        for _, scope in factor_scopes
    ))
    tree_adj = _adjacency(range(len(bags)), tree_edges)
    running = True
    for vertex in nodes:
        containing = {index for index, bag in enumerate(bags) if vertex in bag}
        if containing:
            reached = _reachable(
                {index: set(values) & containing
                 for index, values in tree_adj.items() if index in containing},
                min(containing),
            )
            if reached != containing:
                running = False; break
    valid = vertex_ok and edge_ok and scope_ok and running
    return DecompositionCertificate(
        method, graph_kind, bags, tuple(tree_edges), width,
        valid, vertex_ok, edge_ok, scope_ok, running,
        exact_width, search_frontier,
    )


def _decomposition_from_elimination(
    nodes: Sequence[str], edges: Sequence[tuple[str, str]], *,
    graph_kind: str, factor_scopes: Sequence[tuple[str, tuple[str, ...]]] = (),
) -> DecompositionCertificate:
    order, _, _ = _min_fill_order(nodes, edges)
    return _certificate_from_order(
        nodes, edges, graph_kind=graph_kind, order=order,
        method="deterministic_min_fill", factor_scopes=factor_scopes,
    )


def _graph_components(
    nodes: Sequence[str], edges: Sequence[tuple[str, str]],
) -> tuple[tuple[str, ...], ...]:
    adjacency = _adjacency(nodes, edges)
    unseen = set(nodes)
    output = []
    while unseen:
        root = min(unseen)
        component = _reachable(adjacency, root) & unseen
        output.append(tuple(sorted(component)))
        unseen -= component
    return tuple(sorted(output, key=lambda row: (row[0], len(row))))


def _bitset_degeneracy(active: int, adjacency: Sequence[int]) -> int:
    """A replay-independent lower bound for one filled elimination state."""

    remaining = active
    work = list(adjacency)
    bound = 0
    while remaining:
        indices = [index for index in range(len(work))
                   if remaining & (1 << index)]
        node = min(indices, key=lambda index: (
            (work[index] & remaining).bit_count(), index,
        ))
        degree = (work[node] & remaining).bit_count()
        bound = max(bound, degree)
        remaining &= ~(1 << node)
        for other in indices:
            work[other] &= ~(1 << node)
    return bound


def _exact_component_order(
    component: Sequence[str], edges: Sequence[tuple[str, str]], *,
    maximum_search_nodes: int,
) -> tuple[tuple[str, ...], int, bool, dict[str, object] | None]:
    """Search all orders capable of improving a certified initial upper bound.

    Pruning uses only the current induced width, graph degeneracy, a repeated
    filled-state dominance table, and an already witnessed upper bound.  Thus
    exhaustion is an exact proof; reaching the node budget is only a bound.
    """

    labels = tuple(sorted(component))
    local_edges = tuple(edge for edge in edges if set(edge) <= set(labels))
    heuristic_order, _, heuristic_width = _min_fill_order(labels, local_edges)
    index = {node: ordinal for ordinal, node in enumerate(labels)}
    adjacency = [0] * len(labels)
    for left, right in local_edges:
        a, b = index[left], index[right]
        if a == b:
            continue
        adjacency[a] |= 1 << b
        adjacency[b] |= 1 << a
    all_active = (1 << len(labels)) - 1
    initial_lower = _bitset_degeneracy(all_active, adjacency)
    best_width = heuristic_width
    best_order = tuple(index[node] for node in heuristic_order)
    visited = 0
    memo: dict[tuple[int, tuple[int, ...]], int] = {}
    frontier: dict[str, object] | None = None

    def search(
        active: int, graph: tuple[int, ...], peak: int,
        prefix: tuple[int, ...],
    ) -> None:
        nonlocal best_width, best_order, visited, frontier
        if frontier is not None:
            return
        if visited >= maximum_search_nodes:
            active_labels = [labels[value] for value in range(len(labels))
                             if active & (1 << value)]
            frontier = {
                "reason": "exact_width_search_node_cap",
                "maximum_search_nodes": maximum_search_nodes,
                "visited_search_nodes": visited,
                "first_unvisited_prefix": [labels[value] for value in prefix],
                "active_vertex_count": len(active_labels),
                "active_state_sha256": stable_digest({
                    "active": active_labels,
                    "adjacency": [
                        [labels[other] for other in range(len(labels))
                         if graph[value] & active & (1 << other)]
                        for value in range(len(labels))
                        if active & (1 << value)
                    ],
                }),
            }
            return
        visited += 1
        if not active:
            if peak < best_width:
                best_width = peak
                best_order = prefix
            return
        lower = max(peak, _bitset_degeneracy(active, graph))
        if lower >= best_width:
            return
        key = (active, tuple(graph[value] & active
                             for value in range(len(labels))))
        prior = memo.get(key)
        if prior is not None and prior <= peak:
            return
        memo[key] = peak
        candidates = []
        for node in range(len(labels)):
            if not active & (1 << node):
                continue
            neighbors = graph[node] & active & ~(1 << node)
            degree = neighbors.bit_count()
            missing = 0
            scan = neighbors
            while scan:
                bit = scan & -scan
                other = bit.bit_length() - 1
                scan ^= bit
                missing += (neighbors & ~graph[other] & ~((1 << (other + 1)) - 1)).bit_count()
            candidates.append((missing, degree, labels[node], node))
        for _, degree, _, node in sorted(candidates):
            next_peak = max(peak, degree)
            if next_peak >= best_width:
                continue
            neighbors = graph[node] & active & ~(1 << node)
            next_active = active & ~(1 << node)
            updated = list(graph)
            scan = neighbors
            while scan:
                bit = scan & -scan
                other = bit.bit_length() - 1
                scan ^= bit
                updated[other] = (
                    (updated[other] | (neighbors & ~(1 << other)))
                    & next_active
                )
            updated[node] = 0
            search(next_active, tuple(updated), next_peak, prefix + (node,))
            if frontier is not None:
                return

    if initial_lower < best_width:
        search(all_active, tuple(adjacency), 0, ())
    exact = frontier is None
    if frontier is not None:
        frontier.update({
            "component_vertex_count": len(labels),
            "component_sha256": stable_digest(labels),
            "lower_bound": initial_lower,
            "upper_bound": best_width,
        })
    return tuple(labels[value] for value in best_order), best_width, exact, frontier


def _bounded_width_certificate(
    nodes: Sequence[str], edges: Sequence[tuple[str, str]], *,
    graph_kind: str, factor_scopes: Sequence[tuple[str, tuple[str, ...]]] = (),
) -> DecompositionCertificate:
    """Return the best witnessed order plus exact-search authority."""

    components = _graph_components(nodes, edges)
    too_large = next((row for row in components
                      if len(row) > MAX_EXACT_WIDTH_COMPONENT_VERTICES), None)
    if too_large is not None:
        order, _, width = _min_fill_order(nodes, edges)
        frontier = {
            "reason": "exact_width_component_vertex_limit",
            "component_vertex_count": len(too_large),
            "maximum_component_vertices": MAX_EXACT_WIDTH_COMPONENT_VERTICES,
            "component_sha256": stable_digest(too_large),
            "lower_bound": _degeneracy_lower_bound(nodes, edges),
            "upper_bound": width,
        }
        return _certificate_from_order(
            nodes, edges, graph_kind=graph_kind, order=order,
            method="deterministic_min_fill_exact_search_not_attempted",
            factor_scopes=factor_scopes, search_frontier=frontier,
        )
    orders = []
    first_frontier = None
    for component in components:
        local_edges = tuple(edge for edge in edges
                            if set(edge) <= set(component))
        order, _, exact, component_frontier = _exact_component_order(
            component, local_edges,
            maximum_search_nodes=MAX_EXACT_WIDTH_SEARCH_NODES,
        )
        orders.extend(order)
        if not exact and first_frontier is None:
            first_frontier = component_frontier
    return _certificate_from_order(
        nodes, edges, graph_kind=graph_kind, order=tuple(orders),
        method=("exact_elimination_branch_and_bound"
                if first_frontier is None else
                "bounded_elimination_branch_and_bound_frontier"),
        factor_scopes=factor_scopes,
        exact_width=first_frontier is None,
        search_frontier=first_frontier,
    )


def validate_decomposition(
    graph: ContextGraph, certificate: DecompositionCertificate,
) -> bool:
    edges = (graph.incidence_edges if certificate.graph_kind == "incidence"
             else graph.primal_edges)
    node_ids = {row.node_id for row in graph.nodes}
    bags = certificate.bags
    _require(all(set(bag) <= node_ids for bag in bags),
             "decomposition bag names an absent graph node")
    actual_width = max((len(bag) - 1 for bag in bags), default=0)
    _require(certificate.width == actual_width,
             "decomposition width disagrees with its bags")
    vertex_ok = set().union(*(map(set, bags))) == node_ids if bags else not node_ids
    edge_ok = all(any({left, right} <= set(bag) for bag in bags)
                  for left, right in edges)
    scope_ok = (edge_ok if certificate.graph_kind == "incidence" else all(
        any(set(scope) <= set(bag) for bag in bags)
        for _, scope in graph.factor_scopes
    ))
    tree_edges = certificate.tree_edges
    valid_indices = all(
        type(left) is int and type(right) is int and left != right
        and 0 <= left < len(bags) and 0 <= right < len(bags)
        for left, right in tree_edges
    )
    tree_adj = _adjacency(range(len(bags)), tree_edges) if valid_indices else {}
    tree_ok = (
        (not bags and not tree_edges)
        or (valid_indices and len(tree_edges) == len(bags) - 1
            and len(_reachable(tree_adj, 0)) == len(bags))
    )
    running = tree_ok
    if running:
        for vertex in node_ids:
            containing = {
                index for index, bag in enumerate(bags) if vertex in bag
            }
            induced = {
                index: set(tree_adj.get(index, ())) & containing
                for index in containing
            }
            if containing and _reachable(induced, min(containing)) != containing:
                running = False
                break
    actual_valid = vertex_ok and edge_ok and scope_ok and running and tree_ok
    _require(certificate.vertex_coverage == vertex_ok,
             "stored vertex-coverage flag is false")
    _require(certificate.edge_coverage == edge_ok,
             "stored edge-coverage flag is false")
    _require(certificate.factor_scope_coverage == scope_ok,
             "stored factor-scope flag is false")
    _require(certificate.running_intersection == running,
             "stored running-intersection flag is false")
    _require(certificate.valid == actual_valid,
             "stored decomposition validity is false")
    return actual_valid


def _degeneracy_lower_bound(
    nodes: Sequence[str], edges: Sequence[tuple[str, str]],
) -> int:
    adjacency = _adjacency(nodes, edges)
    bound = 0
    while adjacency:
        node = min(adjacency, key=lambda value: (len(adjacency[value]), value))
        bound = max(bound, len(adjacency[node]))
        for other in tuple(adjacency[node]):
            adjacency[other].discard(node)
        del adjacency[node]
    return bound


def _signature_projection(
    graph: ContextGraph, decomposition: DecompositionCertificate,
    quotient: QuotientAtlas,
) -> tuple[int, int, int, int]:
    """Return cone-local diagnostic populations without licensing a parser."""

    node_map = graph.node_by_id
    class_by_member = quotient.member_class
    projections = []
    interface_values: set[str] = set()
    for member in quotient.members:
        if member.cone_id != graph.cone_id:
            continue
        exposed_columns = {column for column, _ in member.terms}
        terms = frozenset(stable_digest(_term_payload(term))
                          for term in member.terms)
        goals = frozenset(stable_digest(("goal", goal))
                          for goal in (goal for pair in member.goal_pairs
                                       for goal in pair))
        resources = frozenset(stable_digest((
            "live_exposed" if column in exposed_columns
            else "historical_frozen", column,
        )) for column in member.resource_columns)
        projections.append((
            class_by_member[member.member_id],
            terms, goals, resources,
        ))
        interface_values.update(terms | goals | resources)
    counts = []
    for bag in decomposition.bags:
        term_values = frozenset(
            node_map[node].value_digest for node in bag
            if node_map[node].kind in {"term_port", "gluing"}
            and node_map[node].value_digest
        )
        goal_values = frozenset(
            node_map[node].value_digest for node in bag
            if node_map[node].kind == "goal_token"
            and node_map[node].value_digest
        )
        resource_values = frozenset(
            node_map[node].value_digest for node in bag
            if node_map[node].kind == "resource_token"
            and node_map[node].value_digest
        )
        exact = {
            (class_id, tuple(sorted(terms & term_values)),
             tuple(sorted(goals & goal_values)),
             tuple(sorted(resources & resource_values)))
            for class_id, terms, goals, resources in projections
        }
        counts.append(max(1, len(exact)))
    maximum = max(counts, default=0)
    rows = sum(counts)
    joins = sum(value * value for value in counts)
    return maximum, rows, joins, len(interface_values)


def _max_distinct_term_interface(
    graph: ContextGraph, certificate: DecompositionCertificate | None,
) -> int:
    """Count all exact TermKeys, never duplicate occurrence decorations."""

    if certificate is None:
        return 0
    node_by_id = graph.node_by_id
    return max((len({
        node_by_id[node].term_key for node in bag
        if node_by_id[node].kind in {"term_port", "gluing"}
        and node_by_id[node].term_key is not None
    }) for bag in certificate.bags), default=0)


def _max_distinct_junction_term_interface(
    graph: ContextGraph, certificate: DecompositionCertificate | None,
) -> int:
    """Count only exact junction TermKeys in a bag.

    This is the interface coordinate governed by Plan 16's ``<= 4`` parser
    gate.  It is intentionally distinct from the all-term bag population.
    """

    if certificate is None:
        return 0
    node_by_id = graph.node_by_id
    return max((len({
        node_by_id[node].term_key for node in bag
        if node_by_id[node].kind in {"term_port", "gluing"}
        and node_by_id[node].junction
        and node_by_id[node].term_key is not None
    }) for bag in certificate.bags), default=0)


@lru_cache(maxsize=1)
def compile_width_atlas() -> WidthAtlas:
    quotient = compile_quotient()
    endpoints = build_endpoint_hypergraphs()
    contexts = build_context_graphs(endpoints, quotient)
    records = []
    frontiers: list[dict[str, object]] = []
    for endpoint, graph in zip(endpoints, contexts):
        cone_frontiers: list[dict[str, object]] = []
        directed_cut = _max_flow_cut(graph, directed=True)
        undirected_cut = _max_flow_cut(graph, directed=False)
        restricted = tuple(
            _max_flow_cut(graph, directed=True, cuttable_kind=kind)
            for kind in (
                "state", "factor", "term_port", "junction_port",
                "resource_token", "goal_token", "gluing",
            )
        )
        node_ids = tuple(row.node_id for row in graph.nodes)
        components, biconnected, articulations = _connectivity_structure(
            node_ids, graph.incidence_edges,
        )
        can_decompose = (
            graph.complete and len(node_ids) <= MAX_DECOMPOSITION_VERTICES
        )
        incidence = (_bounded_width_certificate(
            node_ids, graph.incidence_edges, graph_kind="incidence",
            factor_scopes=graph.factor_scopes,
        ) if node_ids and can_decompose else None)
        primal = (_bounded_width_certificate(
            node_ids, graph.primal_edges, graph_kind="primal",
            factor_scopes=graph.factor_scopes,
        ) if node_ids and can_decompose else None)
        if incidence is not None:
            _require(validate_decomposition(graph, incidence),
                     "incidence decomposition failed validation")
        if primal is not None:
            _require(validate_decomposition(graph, primal),
                     "primal decomposition failed validation")
        max_interface = _max_distinct_term_interface(graph, primal)
        max_junction_interface = _max_distinct_junction_term_interface(
            graph, primal,
        )
        bag_signatures = total_rows = projected_joins = None
        distinct_interface_values = None
        preliminary = (
            graph.complete and quotient.complete_congruence
            and primal is not None and primal.valid
            and primal.width <= PARSER_MAX_WIDTH
            and max_junction_interface <= 4
        )
        if preliminary:
            (bag_signatures, total_rows, projected_joins,
             distinct_interface_values) = _signature_projection(
                 graph, primal, quotient,
             )
        # Projection counts are only diagnostics until an exact nice-tree
        # introduce/forget/join dry-run replays each retained cone member.
        # In particular, no aggregate population can authorize parsing.
        licensed = False
        if not endpoint.active:
            reason = "inactive_endpoint_unreachable"
        elif not graph.complete:
            reason = "incomplete_occurrence_graph"
        elif not quotient.complete_congruence:
            reason = "quotient_not_complete_compositional_congruence"
        elif primal is None or not primal.valid:
            reason = "no_valid_primal_decomposition"
        elif primal.width > PARSER_MAX_WIDTH:
            reason = "primal_width_gate"
        elif max_junction_interface > 4:
            reason = "exposed_junction_interface_gate"
        elif (bag_signatures is not None and (
            bag_signatures > PARSER_MAX_BAG_SIGNATURES
            or total_rows is None or total_rows > PARSER_MAX_TOTAL_ROWS
            or projected_joins is None
            or projected_joins > PARSER_MAX_PROJECTED_JOINS
        )):
            reason = "signature_or_projected_work_gate"
        else:
            reason = "nice_tree_projection_replay_not_executed"
        projection_reason = (
            "nice_tree_introduce_forget_join_projection_not_executed"
            if preliminary else f"projection_not_attempted:{reason}"
        )
        if graph.frontier is not None:
            cone_frontiers.append({
                "cone_id": graph.cone_id, "stage": "context_graph",
                **graph.frontier,
            })
        if graph.root_provenance_frontier is not None:
            cone_frontiers.append({
                "cone_id": graph.cone_id,
                "stage": "context_root_provenance",
                **graph.root_provenance_frontier,
            })
        if endpoint.active and not endpoint.complete:
            cone_frontiers.append({
                "reason": "endpoint_cone_frontier",
                "cone_id": endpoint.cone_id, "stage": "endpoint_graph",
                "missing_production_ids": list(
                    endpoint.missing_production_ids
                ),
            })
        if preliminary:
            cone_frontiers.append({
                "reason": "nice_tree_projection_replay_not_executed",
                "cone_id": graph.cone_id,
                "stage": "parser_projection",
                "convention": "inclusive_missing_whole_dry_run",
            })
        if graph.complete and not can_decompose:
            cone_frontiers.append({
                "reason": "decomposition_vertex_cap",
                "cone_id": graph.cone_id, "stage": "decomposition",
                "vertex_count": len(node_ids),
                "maximum_vertices": MAX_DECOMPOSITION_VERTICES,
            })
        for graph_kind, certificate in (("incidence", incidence),
                                        ("primal", primal)):
            if certificate is not None and certificate.search_frontier is not None:
                cone_frontiers.append({
                    "cone_id": graph.cone_id,
                    "stage": f"{graph_kind}_exact_width",
                    **certificate.search_frontier,
                })
        records.append(DemandWidthRecord(
            graph.cone_id, graph.demand_term, len(endpoint.vertices),
            len(endpoint.hyperarcs), len(graph.nodes),
            len(graph.incidence_edges), directed_cut, undirected_cut,
            restricted, components, biconnected, articulations,
            incidence, primal,
            (None if incidence is None else (
                incidence.width if incidence.exact_width else
                _degeneracy_lower_bound(node_ids, graph.incidence_edges)
            )),
            (None if primal is None else (
                primal.width if primal.exact_width else
                _degeneracy_lower_bound(node_ids, graph.primal_edges)
            )),
            max_interface, max_junction_interface,
            bag_signatures, total_rows, projected_joins,
            distinct_interface_values, False, projection_reason,
            licensed, reason, tuple(cone_frontiers),
        ))
        frontiers.extend(cone_frontiers)
    if quotient.frontier is not None:
        frontiers.append({"reason": "quotient_frontier",
                          **quotient.frontier.to_data()})
    if quotient.upstream_frontier is not None:
        frontiers.append({"reason": "quotient_upstream_frontier",
                          **quotient.upstream_frontier.to_data()})
    qdigest = quotient.to_data()["quotient_sha256"]
    return WidthAtlas(
        endpoints, contexts, tuple(records), qdigest, tuple(frontiers),
    )


def width_report() -> dict[str, object]:
    return compile_width_atlas().to_data(include_graphs=False)


__all__ = [
    "ContextGraph", "CutCertificate", "DecompositionCertificate",
    "DemandWidthRecord", "EndpointHyperarc", "EndpointHypergraph",
    "MAX_CONTEXT_GRAPH_VERTICES", "MAX_EXACT_WIDTH_COMPONENT_VERTICES",
    "MAX_EXACT_WIDTH_SEARCH_NODES", "PARSER_MAX_BAG_SIGNATURES",
    "PARSER_MAX_PROJECTED_JOINS", "PARSER_MAX_TOTAL_ROWS",
    "PARSER_MAX_WIDTH", "Plan16WidthError", "TypedNode", "WidthAtlas",
    "build_context_graphs", "build_endpoint_hypergraphs",
    "compile_width_atlas", "validate_decomposition", "width_report",
]
