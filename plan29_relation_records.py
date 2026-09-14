#!/usr/bin/env python3
"""Exact, supplier-free records for Plan 29's ambiguity relation basis.

These records describe equal-state *network rewrites*.  They deliberately do
not import or expose :class:`plan28_bridge_records.BridgeNode`: a relation is
not a source-free service and becomes oriented only after it is embedded in a
literal host.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Iterable, Mapping, Sequence

from u3_branch import stable_digest


CounterRows = tuple[tuple[str, int], ...]
VertexRows = tuple[tuple[str, CounterRows], ...]

AMBIGUITY_CLASSES = (
    "order_only", "provenance_alias", "nontrivial_critical_pair",
)
REDUCTION_CLASSES = (
    "presentation_alias", "target_scoped_relation",
    "typed_local_relative_relation", "context_blocked_relation",
)


class Plan29RelationRecordError(ValueError):
    """A finite relation-basis record is malformed or overclaims authority."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan29RelationRecordError(message)


def valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def canonical_counter(
    values: Mapping[str, int] | Iterable[tuple[str, int]],
) -> CounterRows:
    """Return a positive canonical digest counter, preserving multiplicity."""

    rows = values.items() if isinstance(values, Mapping) else values
    total: Counter[str] = Counter()
    for identifier, count in rows:
        _require(valid_id(identifier), "relation counter has a malformed ID")
        _require(type(count) is int, "relation counter is not integral")
        total[identifier] += count
    _require(all(count >= 0 for count in total.values()),
             "relation counter has negative multiplicity")
    return tuple(sorted((identifier, count) for identifier, count in total.items()
                        if count))


def _counter_ok(values: CounterRows, *, empty: bool = True) -> bool:
    return (
        type(values) is tuple
        and (empty or bool(values))
        and values == tuple(sorted(values))
        and len({identifier for identifier, _count in values}) == len(values)
        and all(valid_id(identifier) and type(count) is int and count > 0
                for identifier, count in values)
    )


def _counter_add(*values: CounterRows) -> CounterRows:
    result: Counter[str] = Counter()
    for rows in values:
        result.update(dict(rows))
    return canonical_counter(result)


def _counter_size(values: CounterRows) -> int:
    return sum(count for _identifier, count in values)


def _make(cls: type, values: Mapping[str, object], id_name: str):
    row = object.__new__(cls)
    for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
        if name != id_name:
            object.__setattr__(row, name, values[name])
    object.__setattr__(row, id_name, stable_digest(row._payload()))
    row.__post_init__()
    return row


@dataclass(frozen=True, slots=True)
class RelationBasisEdge:
    """One undirected, exactly replayed tree edge in an equal-state fiber."""

    item_id: str
    view: str
    endpoint_preimage_ids: tuple[str, str]
    ambiguity_classification: str
    reduction_classification: str
    common_node_counter: CounterRows
    left_node_counter: CounterRows
    right_node_counter: CounterRows
    effect_required_counter: CounterRows
    effect_produced_counter: CounterRows
    literal_left_counter: CounterRows
    literal_right_counter: CounterRows
    support_columns: tuple[int, ...]
    interface_width: int
    locality_key: tuple[int, ...]
    exact_effect_equal: bool
    equations_verified: int
    orientation: str
    host_orientation_required: bool
    application_authority: str
    free_supplier: bool
    edge_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "RelationBasisEdge":
        return _make(cls, values, "edge_id")

    def __post_init__(self) -> None:
        left, right = self.endpoint_preimage_ids
        _require(
            valid_id(self.item_id) and valid_id(left) and valid_id(right)
            and left < right
            and self.view in {"abstract", "applicable"}
            and self.ambiguity_classification in AMBIGUITY_CLASSES
            and self.reduction_classification in REDUCTION_CLASSES
            and _counter_ok(self.common_node_counter)
            and _counter_ok(self.left_node_counter)
            and _counter_ok(self.right_node_counter)
            and _counter_ok(self.effect_required_counter)
            and _counter_ok(self.effect_produced_counter)
            and _counter_ok(self.literal_left_counter)
            and _counter_ok(self.literal_right_counter)
            and not (Counter(dict(self.common_node_counter))
                     & Counter(dict(self.left_node_counter)))
            and not (Counter(dict(self.common_node_counter))
                     & Counter(dict(self.right_node_counter)))
            and self.support_columns == tuple(sorted(set(self.support_columns)))
            and all(type(column) is int and 0 <= column < 91_125
                    for column in self.support_columns)
            and type(self.interface_width) is int
            and 0 <= self.interface_width <= 4
            and type(self.locality_key) is tuple and self.locality_key
            and all(type(value) is int and value >= 0
                    for value in self.locality_key)
            and self.exact_effect_equal is True
            and self.equations_verified == 729
            and self.orientation == "undirected_host_required"
            and self.host_orientation_required is True
            and self.application_authority == "none_without_exact_host"
            and self.free_supplier is False
            and valid_id(self.edge_id)
            and self.edge_id == stable_digest(self._payload()),
            "relation edge lost multiplicity, exact replay, or host authority",
        )

    @property
    def residual_node_count(self) -> int:
        return _counter_size(self.left_node_counter) + _counter_size(
            self.right_node_counter,
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan29_relation_basis_edge_v1",
            "item_id": self.item_id, "view": self.view,
            "endpoint_preimage_ids": list(self.endpoint_preimage_ids),
            "ambiguity_classification": self.ambiguity_classification,
            "reduction_classification": self.reduction_classification,
            "common_node_counter": [list(row) for row in self.common_node_counter],
            "left_node_counter": [list(row) for row in self.left_node_counter],
            "right_node_counter": [list(row) for row in self.right_node_counter],
            "effect_required_counter": [list(row)
                                         for row in self.effect_required_counter],
            "effect_produced_counter": [list(row)
                                         for row in self.effect_produced_counter],
            "literal_left_counter": [list(row)
                                      for row in self.literal_left_counter],
            "literal_right_counter": [list(row)
                                       for row in self.literal_right_counter],
            "support_columns": list(self.support_columns),
            "interface_width": self.interface_width,
            "locality_key": list(self.locality_key),
            "exact_effect_equal": self.exact_effect_equal,
            "equations_verified": self.equations_verified,
            "orientation": self.orientation,
            "host_orientation_required": self.host_orientation_required,
            "application_authority": self.application_authority,
            "free_supplier": self.free_supplier,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "edge_id": self.edge_id,
                "residual_node_count": self.residual_node_count}


@dataclass(frozen=True, slots=True)
class FiberRelationBasis:
    """A canonical tree basis for one complete chart equality fiber."""

    item_id: str
    view: str
    vertices: VertexRows
    evaluated_pair_count: int
    formal_rank: int
    edges: tuple[RelationBasisEdge, ...]
    connected: bool
    acyclic: bool
    saturated_vertex_lattice_basis: bool
    fiber_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "FiberRelationBasis":
        return _make(cls, values, "fiber_id")

    def __post_init__(self) -> None:
        identifiers = tuple(identifier for identifier, _counter in self.vertices)
        vertex_by_id = dict(self.vertices)
        _require(
            valid_id(self.item_id)
            and self.view in {"abstract", "applicable"}
            and type(self.vertices) is tuple and bool(self.vertices)
            and identifiers == tuple(sorted(identifiers))
            and len(set(identifiers)) == len(identifiers)
            and all(valid_id(identifier) and _counter_ok(counter, empty=False)
                    for identifier, counter in self.vertices)
            and type(self.evaluated_pair_count) is int
            and self.evaluated_pair_count
            == len(self.vertices) * (len(self.vertices) - 1) // 2
            and self.formal_rank == len(self.vertices) - 1
            and self.edges == tuple(sorted(self.edges,
                                           key=lambda row: row.edge_id))
            and len(self.edges) == self.formal_rank
            and len({row.edge_id for row in self.edges}) == len(self.edges)
            and all(row.item_id == self.item_id and row.view == self.view
                    and set(row.endpoint_preimage_ids) <= set(identifiers)
                    for row in self.edges)
            and all(
                _counter_add(row.common_node_counter, row.left_node_counter)
                == vertex_by_id[row.endpoint_preimage_ids[0]]
                and _counter_add(row.common_node_counter, row.right_node_counter)
                == vertex_by_id[row.endpoint_preimage_ids[1]]
                for row in self.edges
            )
            and self.connected is True and self.acyclic is True
            and self.saturated_vertex_lattice_basis is True
            and valid_id(self.fiber_id)
            and self.fiber_id == stable_digest(self._payload()),
            "fiber relation basis is not the declared spanning tree",
        )
        parent = {identifier: identifier for identifier in identifiers}

        def find(identifier: str) -> str:
            while parent[identifier] != identifier:
                parent[identifier] = parent[parent[identifier]]
                identifier = parent[identifier]
            return identifier

        for edge in self.edges:
            left, right = edge.endpoint_preimage_ids
            left_root, right_root = find(left), find(right)
            _require(left_root != right_root,
                     "fiber relation edges contain a cycle")
            parent[right_root] = left_root
        _require(len({find(identifier) for identifier in identifiers}) == 1,
                 "fiber relation edges do not connect every preimage")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan29_fiber_relation_basis_v1",
            "item_id": self.item_id, "view": self.view,
            "vertices": [[identifier, [list(row) for row in counter]]
                         for identifier, counter in self.vertices],
            "evaluated_pair_count": self.evaluated_pair_count,
            "formal_rank": self.formal_rank,
            "edge_ids": [row.edge_id for row in self.edges],
            "connected": self.connected, "acyclic": self.acyclic,
            "saturated_vertex_lattice_basis": (
                self.saturated_vertex_lattice_basis
            ),
        }

    def to_data(self, *, include_edges: bool = True) -> dict[str, object]:
        return {
            **self._payload(), "fiber_id": self.fiber_id,
            "vertex_count": len(self.vertices),
            "edges": [row.to_data() for row in self.edges]
            if include_edges else [],
        }


@dataclass(frozen=True, slots=True)
class ClosedLoopRecord:
    """A support-minimal present-node deletion rule, never an empty source."""

    node_counter: CounterRows
    node_count: int
    roles: tuple[str, ...]
    support_minimal: bool
    exact_complete_effect_zero: bool
    equations_verified: int
    physical_cooutput_count: int
    parameterized_node_count: int
    use_mode: str
    free_supplier: bool
    loop_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "ClosedLoopRecord":
        return _make(cls, values, "loop_id")

    def __post_init__(self) -> None:
        _require(
            _counter_ok(self.node_counter, empty=False)
            and self.node_count == _counter_size(self.node_counter)
            and type(self.roles) is tuple and len(self.roles) == self.node_count
            and self.roles == tuple(sorted(self.roles))
            and all(type(role) is str and bool(role) for role in self.roles)
            and self.support_minimal is True
            and self.exact_complete_effect_zero is True
            and self.equations_verified == 729
            and self.physical_cooutput_count == 0
            and self.parameterized_node_count == 0
            and self.use_mode == "delete_only_after_full_host_multiset_match"
            and self.free_supplier is False
            and valid_id(self.loop_id)
            and self.loop_id == stable_digest(self._payload()),
            "closed loop was promoted beyond a matched host deletion rule",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan29_closed_loop_v1",
            "node_counter": [list(row) for row in self.node_counter],
            "node_count": self.node_count, "roles": list(self.roles),
            "support_minimal": self.support_minimal,
            "exact_complete_effect_zero": self.exact_complete_effect_zero,
            "equations_verified": self.equations_verified,
            "physical_cooutput_count": self.physical_cooutput_count,
            "parameterized_node_count": self.parameterized_node_count,
            "use_mode": self.use_mode, "free_supplier": self.free_supplier,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "loop_id": self.loop_id}


@dataclass(frozen=True, slots=True)
class SynthesizedRelation:
    """The direct endpoint rewrite certified by a unique signed tree path."""

    atlas_id: str
    item_id: str
    view: str
    source_preimage_id: str
    target_preimage_id: str
    path: tuple[tuple[str, int], ...]
    common_node_counter: CounterRows
    source_node_counter: CounterRows
    target_node_counter: CounterRows
    effect_required_counter: CounterRows
    effect_produced_counter: CounterRows
    literal_left_counter: CounterRows
    literal_right_counter: CounterRows
    exact_effect_equal: bool
    equations_verified: int
    orientation: str
    application_authority: str
    free_supplier: bool
    relation_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "SynthesizedRelation":
        return _make(cls, values, "relation_id")

    def __post_init__(self) -> None:
        _require(
            all(valid_id(value) for value in (
                self.atlas_id, self.item_id, self.source_preimage_id,
                self.target_preimage_id,
            ))
            and self.source_preimage_id != self.target_preimage_id
            and self.view in {"abstract", "applicable"}
            and type(self.path) is tuple and bool(self.path)
            and all(valid_id(edge_id) and direction in {-1, 1}
                    for edge_id, direction in self.path)
            and _counter_ok(self.common_node_counter)
            and _counter_ok(self.source_node_counter)
            and _counter_ok(self.target_node_counter)
            and _counter_ok(self.effect_required_counter)
            and _counter_ok(self.effect_produced_counter)
            and _counter_ok(self.literal_left_counter)
            and _counter_ok(self.literal_right_counter)
            and self.exact_effect_equal is True
            and self.equations_verified == 729
            and self.orientation == "source_to_target_request_only"
            and self.application_authority == "none_without_exact_host"
            and self.free_supplier is False
            and valid_id(self.relation_id)
            and self.relation_id == stable_digest(self._payload()),
            "synthesized path relation lost its exact endpoint scope",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan29_synthesized_relation_v1",
            "atlas_id": self.atlas_id, "item_id": self.item_id,
            "view": self.view,
            "source_preimage_id": self.source_preimage_id,
            "target_preimage_id": self.target_preimage_id,
            "path": [[edge_id, direction] for edge_id, direction in self.path],
            "common_node_counter": [list(row) for row in self.common_node_counter],
            "source_node_counter": [list(row)
                                    for row in self.source_node_counter],
            "target_node_counter": [list(row)
                                    for row in self.target_node_counter],
            "effect_required_counter": [list(row)
                                         for row in self.effect_required_counter],
            "effect_produced_counter": [list(row)
                                         for row in self.effect_produced_counter],
            "literal_left_counter": [list(row)
                                      for row in self.literal_left_counter],
            "literal_right_counter": [list(row)
                                       for row in self.literal_right_counter],
            "exact_effect_equal": self.exact_effect_equal,
            "equations_verified": self.equations_verified,
            "orientation": self.orientation,
            "application_authority": self.application_authority,
            "free_supplier": self.free_supplier,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "relation_id": self.relation_id}


@dataclass(frozen=True, slots=True)
class RelationBasisAtlas:
    """The complete deterministic forest and closed-loop census."""

    source_artifact_sha256: str
    source_bridge_atlas_id: str
    source_chart_atlas_id: str
    fibers: tuple[FiberRelationBasis, ...]
    closed_loops: tuple[ClosedLoopRecord, ...]
    evaluated_pair_count: int
    retained_edge_count: int
    vertex_count: int
    serialized_ambiguity_count: int
    serialized_ambiguities_factored: bool
    all_pair_paths_certified: bool
    classification_counts: tuple[tuple[str, int], ...]
    reduction_classification_counts: tuple[tuple[str, int], ...]
    closed_loop_size_counts: tuple[tuple[int, int], ...]
    orientation_policy: str
    application_authority: str
    free_bridge_node_count: int
    complete: bool
    atlas_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "RelationBasisAtlas":
        return _make(cls, values, "atlas_id")

    def __post_init__(self) -> None:
        edge_rows = tuple(edge for fiber in self.fibers for edge in fiber.edges)
        _require(
            valid_id(self.source_artifact_sha256)
            and valid_id(self.source_bridge_atlas_id)
            and valid_id(self.source_chart_atlas_id)
            and self.fibers == tuple(sorted(
                self.fibers, key=lambda row: (row.view, row.item_id),
            ))
            and len({(row.view, row.item_id) for row in self.fibers})
            == len(self.fibers)
            and self.closed_loops == tuple(sorted(
                self.closed_loops, key=lambda row: row.loop_id,
            ))
            and self.evaluated_pair_count
            == sum(row.evaluated_pair_count for row in self.fibers)
            and self.retained_edge_count == len(edge_rows)
            == sum(row.formal_rank for row in self.fibers)
            and self.vertex_count == sum(len(row.vertices)
                                         for row in self.fibers)
            and type(self.serialized_ambiguity_count) is int
            and self.serialized_ambiguity_count >= 0
            and self.serialized_ambiguities_factored is True
            and self.all_pair_paths_certified is True
            and self.classification_counts == tuple(sorted(
                Counter(row.ambiguity_classification
                        for row in edge_rows).items(),
            ))
            and self.reduction_classification_counts == tuple(sorted(
                Counter(row.reduction_classification
                        for row in edge_rows).items(),
            ))
            and self.closed_loop_size_counts == tuple(sorted(
                Counter(row.node_count for row in self.closed_loops).items(),
            ))
            and self.orientation_policy
            == "undirected_basis_host_pareto_orientation_only"
            and self.application_authority == "none_without_exact_host"
            and self.free_bridge_node_count == 0
            and self.complete is True
            and valid_id(self.atlas_id)
            and self.atlas_id == stable_digest(self._payload()),
            "relation atlas lost a fiber, replay, or authority boundary",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan29_relation_basis_atlas_v1",
            "source_artifact_sha256": self.source_artifact_sha256,
            "source_bridge_atlas_id": self.source_bridge_atlas_id,
            "source_chart_atlas_id": self.source_chart_atlas_id,
            "fiber_ids": [row.fiber_id for row in self.fibers],
            "closed_loop_ids": [row.loop_id for row in self.closed_loops],
            "evaluated_pair_count": self.evaluated_pair_count,
            "retained_edge_count": self.retained_edge_count,
            "vertex_count": self.vertex_count,
            "serialized_ambiguity_count": self.serialized_ambiguity_count,
            "serialized_ambiguities_factored": (
                self.serialized_ambiguities_factored
            ),
            "all_pair_paths_certified": self.all_pair_paths_certified,
            "classification_counts": [list(row)
                                      for row in self.classification_counts],
            "reduction_classification_counts": [list(row) for row in
                                                  self.reduction_classification_counts],
            "closed_loop_size_counts": [list(row)
                                        for row in self.closed_loop_size_counts],
            "orientation_policy": self.orientation_policy,
            "application_authority": self.application_authority,
            "free_bridge_node_count": self.free_bridge_node_count,
            "complete": self.complete,
        }

    def to_data(
        self, *, include_fibers: bool = True, include_edges: bool = True,
        include_loops: bool = True,
    ) -> dict[str, object]:
        return {
            **self._payload(), "atlas_id": self.atlas_id,
            "fiber_count": len(self.fibers),
            "closed_loop_count": len(self.closed_loops),
            "fibers": [row.to_data(include_edges=include_edges)
                       for row in self.fibers] if include_fibers else [],
            "closed_loops": [row.to_data() for row in self.closed_loops]
            if include_loops else [],
        }


__all__ = [
    "AMBIGUITY_CLASSES", "REDUCTION_CLASSES", "ClosedLoopRecord",
    "CounterRows", "FiberRelationBasis", "Plan29RelationRecordError",
    "RelationBasisAtlas", "RelationBasisEdge", "SynthesizedRelation",
    "canonical_counter", "valid_id",
]
