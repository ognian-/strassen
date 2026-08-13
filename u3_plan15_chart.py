#!/usr/bin/env python3
"""Bounded exact forward/backward set chart for Plan 15.

Forward states are literal coordinate-block live multisets.  Backward states
are exact arrows `F -> D`, seeded only by the raw identity `D -> D`.  The
implementation keeps application keys separate from boundary buckets and
records a deterministic first-unvisited frontier whenever a finite ceiling
interrupts traversal.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from exact_linalg import Z
from plan14_records import SparseEntries, add_sparse, negate_sparse
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_anchor import fixed_anchor, spatial_class
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_flexible_lift import FLEXIBLE_PROFILES
from u3_plan15_absorption import FixedSupportClosureRequest
from u3_plan15_grammar import (
    ExactGrammar,
    GrammarProduction,
    TermKey,
    actual_term_key,
    compile_grammar,
    literal_term_key,
)


MAX_CHART_KEYS_PER_DIRECTION = 100_000
MAX_TOTAL_CHART_KEYS = 200_000
MAX_GENERATED_PRODUCTION_JOINS = 1_000_000
MAX_DERIVATION_DEPTH = 4
MAX_MOLECULE_LEAVES = 3
MAX_CONSUMED_GOALS = 6
MAX_LIVE_JUNCTION_TERMS = 4
MAX_JUNCTION_COMPONENTS = 1


class Plan15ChartError(ValueError):
    """A chart state, production application, or exact meet is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan15ChartError(message)


def _term_sum(terms: Iterable[TermKey]) -> SparseEntries:
    return add_sparse(*(entries for _, entries in terms))


def _difference(
    positive: Iterable[TermKey], negative: Iterable[TermKey],
) -> SparseEntries:
    return add_sparse(
        *(entries for _, entries in positive),
        *(negate_sparse(entries) for _, entries in negative),
    )


def _canonical_pairs(
    supplied: Iterable[tuple[int, int]],
) -> tuple[tuple[int, int], ...]:
    pairs = tuple(sorted(supplied))
    _require(all(type(pair) is tuple and len(pair) == 2 and pair[0] < pair[1]
                 for pair in pairs), "chart goal pair is malformed")
    _require(len({goal for pair in pairs for goal in pair}) == 2 * len(pairs),
             "chart goal pairs overlap")
    return pairs


def _goal_mask(
    pairs: Iterable[tuple[int, int]],
) -> tuple[int, ...]:
    """Forget pair partition while retaining the exact consumed goal set."""

    canonical = _canonical_pairs(pairs)
    return tuple(sorted(goal for pair in canonical for goal in pair))


def _columns_distinct(terms: Sequence[TermKey]) -> bool:
    return len({column for column, _ in terms}) == len(terms)


def _junction_count(terms: Sequence[TermKey]) -> int:
    records = compile_columns()
    return sum(spatial_class(records[column]) == "junction"
               for column, _ in terms)


@lru_cache(maxsize=1)
def _base_production_interfaces() -> Mapping[
    str, tuple[frozenset[TermKey], bool]
]:
    records = compile_columns()
    return {
        production.production_id: (
            frozenset(production.required_terms + production.produced_terms),
            any(spatial_class(records[column]) == "junction"
                for column, _ in (production.required_terms
                                  + production.produced_terms)),
        )
        for production in compile_grammar().productions
    }


def _junction_component_count(
    derivation: Sequence[str],
    *, extra_production: GrammarProduction | None = None,
    extra_interfaces: Sequence[tuple[frozenset[TermKey], bool]] = (),
) -> int:
    """Count derivation components containing an exact junction endpoint."""

    interfaces = _base_production_interfaces()
    rows: list[tuple[frozenset[TermKey], bool]] = []
    for production_id in derivation:
        if production_id not in interfaces:
            _require(extra_production is not None
                     and production_id == extra_production.production_id,
                     "derivation names an absent base production")
            continue
        rows.append(interfaces[production_id])
    if extra_production is not None:
        cached = interfaces.get(extra_production.production_id)
        if cached is not None:
            rows.append(cached)
        else:
            records = compile_columns()
            endpoints = frozenset(
                extra_production.required_terms
                + extra_production.produced_terms
            )
            rows.append((endpoints, any(
                spatial_class(records[column]) == "junction"
                for column, _ in endpoints
            )))
    rows.extend(extra_interfaces)
    if not rows:
        return 0
    parent = list(range(len(rows)))

    def find(index: int) -> int:
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    for left in range(len(rows)):
        for right in range(left):
            if rows[left][0] & rows[right][0]:
                a, b = find(left), find(right)
                if a != b:
                    parent[a] = b
    return len({find(index) for index, (_, has_junction) in enumerate(rows)
                if has_junction})


@dataclass(frozen=True, slots=True)
class ChartState:
    direction: str
    terms: tuple[TermKey, ...]
    boundary_entries: SparseEntries
    goal_pairs: tuple[tuple[int, int], ...]
    molecule_leaf_count: int
    depth: int
    derivation: tuple[str, ...]
    junction_component_count: int = 0
    demand_term: TermKey | None = None
    identity_root: bool = False
    derivation_contexts: tuple[tuple[str, ...], ...] = ()
    resource_columns: tuple[int, ...] = ()

    def __post_init__(self) -> None:
        _require(self.direction in {"forward", "backward"},
                 "chart direction is invalid")
        _require(type(self.terms) is tuple and self.terms == tuple(sorted(
            self.terms
        )) and _columns_distinct(self.terms),
                 "chart terms are not a canonical distinct-column multiset")
        _canonical_pairs(self.goal_pairs)
        _require(type(self.molecule_leaf_count) is int
                 and 0 <= self.molecule_leaf_count <= MAX_MOLECULE_LEAVES
                 and self.molecule_leaf_count == len(self.goal_pairs),
                 "chart molecule-leaf count is malformed")
        _require(type(self.depth) is int and 0 <= self.depth <= MAX_DERIVATION_DEPTH
                 and type(self.derivation) is tuple
                 and len(self.derivation) == self.depth,
                 "chart depth and derivation disagree")
        contexts = self.derivation_contexts or (self.derivation,)
        canonical_contexts = tuple(sorted(
            set(contexts), key=lambda row: (len(row), row)
        ))
        _require(
            contexts == canonical_contexts
            and self.derivation == canonical_contexts[0]
            and all(
                type(context) is tuple
                and len(context) <= MAX_DERIVATION_DEPTH
                and all(type(value) is str and len(value) == 64
                        for value in context)
                for context in contexts
            ),
            "chart derivation contexts are empty or noncanonical",
        )
        if not self.derivation_contexts:
            object.__setattr__(self, "derivation_contexts", canonical_contexts)
        _require(
            type(self.resource_columns) is tuple
            and self.resource_columns
            == tuple(sorted(set(self.resource_columns)))
            and all(type(column) is int and column >= 0
                    for column in self.resource_columns),
            "chart resource history is malformed",
        )
        interfaces = _base_production_interfaces()
        for context in canonical_contexts:
            if all(production_id in interfaces for production_id in context):
                expected_resources = tuple(sorted({
                    column
                    for production_id in context
                    for column, _ in interfaces[production_id][0]
                }))
                _require(expected_resources == self.resource_columns,
                         "chart resource history does not replay")
        _require(type(self.junction_component_count) is int
                 and 0 <= self.junction_component_count
                 <= MAX_JUNCTION_COMPONENTS,
                 "chart junction-component signature is malformed")
        replayed_components = {
            _junction_component_count(context)
            for context in canonical_contexts
            if context and all(value in interfaces for value in context)
        }
        if replayed_components:
            _require(
                replayed_components == {self.junction_component_count},
                "chart junction-component signature does not replay",
            )
        _require((self.direction == "forward" and self.demand_term is None
                  and not self.identity_root)
                 or (self.direction == "backward"
                     and type(self.demand_term) is tuple),
                 "chart demand binding disagrees with direction")
        _require(not self.identity_root
                 or (self.direction == "backward" and self.depth == 0
                     and self.boundary_entries == ()
                     and self.terms == (self.demand_term,)),
                 "backward identity root is malformed")

    @property
    def application_key(self) -> tuple[object, ...]:
        return (
            self.direction, self.terms, self.boundary_entries,
            self.goal_pairs, self.molecule_leaf_count, self.demand_term,
            self.junction_component_count, self.resource_columns,
        )

    @property
    def boundary_bucket(self) -> tuple[object, ...]:
        # Coordinate-root and abstract demand-regression presentations may
        # have the same numerical boundary without representing the same
        # relative object.  The fixed root/demand binding is therefore part
        # of the ambiguity bucket, while the literal live terms remain only
        # in the finer application key.
        binding = ("coordinate_c0" if self.direction == "forward"
                   else ("abstract_demand", self.demand_term))
        return binding, _goal_mask(self.goal_pairs), self.boundary_entries

    @property
    def state_id(self) -> str:
        return stable_digest({
            "schema": "plan15_chart_application_state_v1",
            "direction": self.direction,
            "terms": [[column, [list(row) for row in entries]]
                      for column, entries in self.terms],
            "boundary": [list(row) for row in self.boundary_entries],
            "goal_pairs": [list(pair) for pair in self.goal_pairs],
            "demand": (None if self.demand_term is None else [
                self.demand_term[0],
                [list(row) for row in self.demand_term[1]],
            ]),
            "junction_component_count": self.junction_component_count,
            "resource_columns": list(self.resource_columns),
        })

    @property
    def deficit(self) -> int:
        if self.direction == "forward":
            return 26 - len(self.terms)
        _require(self.demand_term is not None,
                 "backward deficit requires a demand")
        return len(self.terms) - 1

    def to_data(self) -> dict[str, object]:
        return {
            "state_id": self.state_id,
            "direction": self.direction,
            "term_count": len(self.terms),
            "columns": [column for column, _ in self.terms],
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pairs": [list(pair) for pair in self.goal_pairs],
            "molecule_leaf_count": self.molecule_leaf_count,
            "depth": self.depth,
            "deficit": self.deficit,
            "junction_term_count": _junction_count(self.terms),
            "junction_component_count": self.junction_component_count,
            "derivation": list(self.derivation),
            "derivation_contexts": [list(row)
                                    for row in self.derivation_contexts],
            "identity_root": self.identity_root,
        }


def _merge_chart_states(left: ChartState, right: ChartState) -> ChartState:
    """Retain every derivation of one exact coordinate application state."""

    _require(left.application_key == right.application_key,
             "cannot merge unequal chart application states")
    contexts = tuple(sorted(
        set(left.derivation_contexts + right.derivation_contexts),
        key=lambda row: (len(row), row),
    ))
    primary = contexts[0]
    return ChartState(
        left.direction, left.terms, left.boundary_entries, left.goal_pairs,
        left.molecule_leaf_count, len(primary), primary,
        left.junction_component_count, left.demand_term,
        left.identity_root and right.identity_root, contexts,
        left.resource_columns,
    )


def _extend_chart_contexts(
    state: ChartState, production_id: str,
) -> tuple[tuple[str, ...], ...]:
    return tuple(sorted(
        {context + (production_id,)
         for context in state.derivation_contexts},
        key=lambda row: (len(row), row),
    ))


@dataclass(frozen=True, slots=True)
class ChartMeet:
    meet_id: str
    forward_state_id: str
    backward_state_id: str
    demand_term: TermKey
    live_terms: tuple[TermKey, ...]
    boundary_entries: SparseEntries
    goal_pairs: tuple[tuple[int, int], ...]
    depth: int
    resource_columns: tuple[int, ...] = ()

    @property
    def deficit(self) -> int:
        return 26 - len(self.live_terms)

    def to_data(self) -> dict[str, object]:
        return {
            "meet_id": self.meet_id,
            "forward_state_id": self.forward_state_id,
            "backward_state_id": self.backward_state_id,
            "demanded_column": self.demand_term[0],
            "live_term_count": len(self.live_terms),
            "live_columns": [column for column, _ in self.live_terms],
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pairs": [list(pair) for pair in self.goal_pairs],
            "depth": self.depth,
            "deficit": self.deficit,
            "resource_columns": list(self.resource_columns),
        }


@dataclass(frozen=True, slots=True)
class ChartFrontier:
    direction: str
    reason: str
    first_state_id: str
    first_production_id: str | None
    generated_joins: int

    def to_data(self) -> dict[str, object]:
        return {
            "direction": self.direction,
            "reason": self.reason,
            "first_state_id": self.first_state_id,
            "first_production_id": self.first_production_id,
            "generated_joins": self.generated_joins,
        }


def _dag_terminal_multiset(dag: tuple[object, ...]) -> tuple[str, ...]:
    """Extract terminal-node multiplicity from a recursive derivation DAG."""

    _require(type(dag) is tuple and dag,
             "abstract derivation DAG is empty")
    if dag[0] == "terminal":
        _require(len(dag) == 2 and type(dag[1]) is str
                 and len(dag[1]) == 64,
                 "abstract terminal DAG is malformed")
        return (dag[1],)
    if dag[0] == "parallel":
        _require(len(dag) == 3,
                 "abstract parallel DAG is malformed")
        return tuple(sorted(
            _dag_terminal_multiset(dag[1])
            + _dag_terminal_multiset(dag[2])
        ))
    if dag[0] == "sequential":
        _require(len(dag) == 3 and type(dag[2]) is str
                 and len(dag[2]) == 64,
                 "abstract sequential DAG is malformed")
        return tuple(sorted(
            _dag_terminal_multiset(dag[1]) + (dag[2],)
        ))
    raise Plan15ChartError("abstract derivation DAG has an unknown operator")


@dataclass(frozen=True, slots=True)
class AbstractProvenance:
    """One inseparable flattened-terminal / recursive-DAG witness pair."""

    terminal_multiset: tuple[str, ...]
    derivation_dag: tuple[object, ...]

    def __post_init__(self) -> None:
        _require(
            type(self.terminal_multiset) is tuple
            and self.terminal_multiset == tuple(sorted(self.terminal_multiset))
            and all(type(value) is str and len(value) == 64
                    for value in self.terminal_multiset)
            and self.terminal_multiset
            == _dag_terminal_multiset(self.derivation_dag),
            "abstract flattened provenance does not match its derivation DAG",
        )

    @property
    def sort_key(self) -> tuple[object, ...]:
        return self.terminal_multiset, repr(self.derivation_dag)


def _canonical_provenances(
    values: Iterable[AbstractProvenance],
) -> tuple[AbstractProvenance, ...]:
    return tuple(sorted(set(values), key=lambda row: row.sort_key))


@dataclass(frozen=True, slots=True)
class AbstractParallelItem:
    """One root-independent exact macro assembled by strict parallel union."""

    required_terms: tuple[TermKey, ...]
    produced_terms: tuple[TermKey, ...]
    boundary_entries: SparseEntries
    goal_pairs: tuple[tuple[int, int], ...]
    provenances: tuple[AbstractProvenance, ...]
    depth: int
    junction_component_count: int
    resource_columns: tuple[int, ...]
    anchor_binding: str = "signed_c0"

    def __post_init__(self) -> None:
        _require(
            type(self.required_terms) is tuple
            and self.required_terms == tuple(sorted(self.required_terms))
            and _columns_distinct(self.required_terms)
            and type(self.produced_terms) is tuple
            and self.produced_terms == tuple(sorted(self.produced_terms))
            and _columns_distinct(self.produced_terms),
            "abstract item endpoints are not canonical distinct-column sets",
        )
        _canonical_pairs(self.goal_pairs)
        _require(
            self.boundary_entries
            == _difference(self.produced_terms, self.required_terms),
            "abstract item does not replay its exact relative boundary",
        )
        _require(
            type(self.provenances) is tuple and self.provenances
            and self.provenances == _canonical_provenances(self.provenances)
            and all(len(row.terminal_multiset) >= len(self.goal_pairs)
                    for row in self.provenances),
            "abstract paired provenance is empty or noncanonical",
        )
        _require(
            type(self.depth) is int
            and 1 <= self.depth <= MAX_DERIVATION_DEPTH
            and type(self.junction_component_count) is int
            and 0 <= self.junction_component_count <= MAX_JUNCTION_COMPONENTS
            and self.anchor_binding == "signed_c0",
            "abstract item resource signature is invalid",
        )
        endpoint_columns = {
            column for column, _ in (
                self.required_terms + self.produced_terms
            )
        }
        _require(
            type(self.resource_columns) is tuple
            and self.resource_columns
            == tuple(sorted(set(self.resource_columns)))
            and endpoint_columns <= set(self.resource_columns),
            "abstract item resource history is malformed",
        )
        _require(
            self.deficit <= 3
            and self.leaf_count <= MAX_MOLECULE_LEAVES
            and len({goal for pair in self.goal_pairs for goal in pair})
            <= MAX_CONSUMED_GOALS
            and self.junction_term_count <= MAX_LIVE_JUNCTION_TERMS,
            "abstract item exceeds a frozen Plan-15 bound",
        )

    @property
    def leaf_count(self) -> int:
        return len(self.goal_pairs)

    @property
    def deficit(self) -> int:
        return len(self.required_terms) - len(self.produced_terms)

    @property
    def occupied_columns(self) -> tuple[int, ...]:
        return self.resource_columns

    @property
    def junction_term_count(self) -> int:
        return _junction_count(
            self.required_terms + self.produced_terms
        )

    @property
    def application_key(self) -> tuple[object, ...]:
        return (
            self.anchor_binding, self.goal_pairs, self.required_terms,
            self.produced_terms, self.occupied_columns,
            self.junction_component_count,
        )

    @property
    def boundary_bucket(self) -> tuple[object, ...]:
        return (
            "abstract_parallel", self.anchor_binding,
            _goal_mask(self.goal_pairs), self.boundary_entries,
        )

    @property
    def terminal_sets(self) -> tuple[tuple[str, ...], ...]:
        """Compatibility view; indices stay paired with ``derivation_dags``."""

        return tuple(row.terminal_multiset for row in self.provenances)

    @property
    def derivation_dags(self) -> tuple[tuple[object, ...], ...]:
        """Compatibility view; indices stay paired with ``terminal_sets``."""

        return tuple(row.derivation_dag for row in self.provenances)

    @property
    def item_id(self) -> str:
        return stable_digest({
            "schema": "plan15_abstract_parallel_item_v1",
            "anchor_binding": self.anchor_binding,
            "goal_pairs": [list(pair) for pair in self.goal_pairs],
            "required": [[column, [list(row) for row in entries]]
                         for column, entries in self.required_terms],
            "produced": [[column, [list(row) for row in entries]]
                         for column, entries in self.produced_terms],
            "depth": self.depth,
            "junction_component_count": self.junction_component_count,
            "resource_columns": list(self.resource_columns),
        })

    def to_data(self) -> dict[str, object]:
        return {
            "item_id": self.item_id,
            "required_columns": [column for column, _ in self.required_terms],
            "produced_columns": [column for column, _ in self.produced_terms],
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pairs": [list(pair) for pair in self.goal_pairs],
            "leaf_count": self.leaf_count,
            "deficit": self.deficit,
            "depth": self.depth,
            "junction_term_count": self.junction_term_count,
            "junction_component_count": self.junction_component_count,
            "occupied_columns": list(self.occupied_columns),
            "terminal_sets": [list(values) for values in self.terminal_sets],
            "derivation_dags": [list(values)
                                for values in self.derivation_dags],
            "paired_provenances": [{
                "terminal_multiset": list(row.terminal_multiset),
                "derivation_dag": row.derivation_dag,
            } for row in self.provenances],
            "anchor_binding": self.anchor_binding,
        }


@dataclass(frozen=True, slots=True)
class AbstractParallelFrontier:
    reason: str
    layer: int
    left_id: str
    right_id: str
    generated_joins: int
    result_application_key_sha256: str | None
    operator: str = "parallel"

    def to_data(self) -> dict[str, object]:
        return {
            "reason": self.reason,
            "layer": self.layer,
            "left_id": self.left_id,
            "right_id": self.right_id,
            "generated_joins": self.generated_joins,
            "result_application_key_sha256": (
                self.result_application_key_sha256
            ),
            "operator": self.operator,
        }


@dataclass(frozen=True, slots=True)
class AbstractParallelAtlas:
    items: tuple[AbstractParallelItem, ...]
    generated_parallel_joins: int
    generated_sequential_joins: int
    duplicate_application_count: int
    rejection_histogram: tuple[tuple[str, int], ...]
    frontier: AbstractParallelFrontier | None
    key_capacity: int

    @property
    def complete(self) -> bool:
        return self.frontier is None

    def to_data(self, *, include_samples: bool = True) -> dict[str, object]:
        return {
            "kind": "plan15_abstract_parallel_set_chart",
            "status": "complete" if self.complete else "unknown_frontier",
            "application_key_count": len(self.items),
            "key_capacity": self.key_capacity,
            "generated_parallel_joins": self.generated_parallel_joins,
            "generated_sequential_joins": self.generated_sequential_joins,
            "generated_total_joins": (
                self.generated_parallel_joins
                + self.generated_sequential_joins
            ),
            "duplicate_application_count": self.duplicate_application_count,
            "derivation_context_count": sum(
                len(item.terminal_sets) for item in self.items
            ),
            "leaf_histogram": dict(sorted(Counter(
                item.leaf_count for item in self.items
            ).items())),
            "depth_histogram": dict(sorted(Counter(
                item.depth for item in self.items
            ).items())),
            "junction_component_histogram": dict(sorted(Counter(
                item.junction_component_count for item in self.items
            ).items())),
            "junction_item_count": sum(
                item.junction_term_count > 0 for item in self.items
            ),
            "rejection_histogram": dict(self.rejection_histogram),
            "frontier": None if self.frontier is None else self.frontier.to_data(),
            "item_set_sha256": stable_digest(
                [item.item_id for item in self.items]
            ),
            "provenance_set_sha256": stable_digest([
                stable_digest({
                    "item_id": item.item_id,
                    "paired_provenances": [{
                        "terminal_multiset": list(row.terminal_multiset),
                        "derivation_dag": repr(row.derivation_dag),
                    } for row in item.provenances],
                }) for item in self.items
            ]),
            "samples": ([item.to_data() for item in self.items[:16]]
                        if include_samples else []),
            "coordinate_applicability_claimed": False,
        }


def _abstract_terminal(
    production: GrammarProduction,
) -> AbstractParallelItem:
    _require(production.goal_pair is not None
             and production.molecule_leaf_count == 1,
             "abstract terminal is not one open goal-bearing production")
    components = 1 if _junction_count(
        production.required_terms + production.produced_terms
    ) else 0
    return AbstractParallelItem(
        production.required_terms, production.produced_terms,
        production.boundary_entries, (production.goal_pair,),
        (AbstractProvenance(
            (production.production_id,),
            ("terminal", production.production_id),
        ),), 1, components,
        tuple(sorted({column for column, _ in (
            production.required_terms + production.produced_terms
        )})),
    )


def _apply_abstract_zero_relation(
    item: AbstractParallelItem, relation: GrammarProduction,
) -> tuple[AbstractParallelItem | None, str]:
    """Sequentially rewrite one abstract target endpoint by an exact zero rule."""

    required = set(relation.required_terms)
    live = set(item.produced_terms)
    if not required <= live:
        return None, "abstract_zero_source_absent"
    remaining = live - required
    produced = set(relation.produced_terms)
    if ({column for column, _ in remaining}
            & {column for column, _ in produced}):
        return None, "abstract_zero_target_collision"
    new_produced = tuple(sorted(remaining | produced))
    if not _columns_distinct(new_produced):
        return None, "abstract_zero_support_collision"
    if len(item.required_terms) - len(new_produced) > 3:
        return None, "abstract_zero_deficit_cap"
    if _junction_count(item.required_terms + new_produced) > MAX_LIVE_JUNCTION_TERMS:
        return None, "abstract_zero_junction_cap"
    depth = item.depth + 1
    if depth > MAX_DERIVATION_DEPTH:
        return None, "abstract_zero_depth_cap"
    provenances = _canonical_provenances(
        AbstractProvenance(
            tuple(sorted(row.terminal_multiset
                         + (relation.production_id,))),
            ("sequential", row.derivation_dag, relation.production_id),
        )
        for row in item.provenances
    )
    component_counts = {
        _junction_component_count(row.terminal_multiset)
        for row in provenances
    }
    _require(len(component_counts) == 1,
             "one application key acquired incompatible component histories")
    components = next(iter(component_counts))
    if components > MAX_JUNCTION_COMPONENTS:
        return None, "abstract_zero_junction_component_cap"
    boundary = add_sparse(item.boundary_entries, relation.boundary_entries)
    resources = tuple(sorted(set(item.resource_columns) | {
        column for column, _ in (
            relation.required_terms + relation.produced_terms
        )
    }))
    result = AbstractParallelItem(
        item.required_terms, new_produced, boundary, item.goal_pairs,
        provenances, depth, components, resources,
    )
    return result, "applied"


def _apply_abstract_open_relation(
    item: AbstractParallelItem, production: GrammarProduction,
) -> tuple[AbstractParallelItem | None, str]:
    """Compose a second goal-bearing arrow through an exact live interface."""

    _require(production.goal_pair is not None,
             "open sequential composition requires an open production")
    required = set(production.required_terms)
    live = set(item.produced_terms)
    if not required <= live:
        return None, "abstract_open_source_absent"
    old_goals = {goal for pair in item.goal_pairs for goal in pair}
    if set(production.goal_pair) & old_goals:
        return None, "abstract_open_goal_overlap"
    pairs = _canonical_pairs(item.goal_pairs + (production.goal_pair,))
    if len(pairs) > MAX_MOLECULE_LEAVES:
        return None, "abstract_open_leaf_cap"
    remaining = live - required
    produced = set(production.produced_terms)
    if ({column for column, _ in remaining}
            & {column for column, _ in produced}):
        return None, "abstract_open_target_collision"
    new_produced = tuple(sorted(remaining | produced))
    if not _columns_distinct(new_produced):
        return None, "abstract_open_support_collision"
    if len(item.required_terms) - len(new_produced) > 3:
        return None, "abstract_open_deficit_cap"
    if _junction_count(item.required_terms + new_produced) \
            > MAX_LIVE_JUNCTION_TERMS:
        return None, "abstract_open_junction_cap"
    depth = item.depth + 1
    if depth > MAX_DERIVATION_DEPTH:
        return None, "abstract_open_depth_cap"
    provenances = _canonical_provenances(
        AbstractProvenance(
            tuple(sorted(row.terminal_multiset
                         + (production.production_id,))),
            ("sequential", row.derivation_dag, production.production_id),
        )
        for row in item.provenances
    )
    component_counts = {
        _junction_component_count(row.terminal_multiset)
        for row in provenances
    }
    _require(len(component_counts) == 1,
             "open sequential contexts change component signature")
    components = next(iter(component_counts))
    if components > MAX_JUNCTION_COMPONENTS:
        return None, "abstract_open_component_cap"
    boundary = add_sparse(item.boundary_entries,
                          production.boundary_entries)
    resources = tuple(sorted(set(item.resource_columns) | {
        column for column, _ in (
            production.required_terms + production.produced_terms
        )
    }))
    return AbstractParallelItem(
        item.required_terms, new_produced, boundary, pairs, provenances,
        depth, components, resources,
    ), "applied"


def _parallel_union(
    left: AbstractParallelItem, right: AbstractParallelItem,
) -> tuple[AbstractParallelItem | None, str]:
    """Strict commutative parallel law; it never cancels a cross-interface."""

    if left.anchor_binding != right.anchor_binding:
        return None, "anchor_binding_mismatch"
    if ({goal for pair in left.goal_pairs for goal in pair}
            & {goal for pair in right.goal_pairs for goal in pair}):
        return None, "parallel_goal_overlap"
    if set(left.occupied_columns) & set(right.occupied_columns):
        return None, "parallel_resource_collision"
    provenances = _canonical_provenances(
        AbstractProvenance(
            tuple(sorted(
                left_row.terminal_multiset + right_row.terminal_multiset
            )),
            ("parallel",) + tuple(sorted(
                (left_row.derivation_dag, right_row.derivation_dag),
                key=repr,
            )),
        )
        for left_row in left.provenances
        for right_row in right.provenances
        if not (set(left_row.terminal_multiset)
                & set(right_row.terminal_multiset))
    )
    if not provenances:
        return None, "parallel_terminal_overlap"
    pairs = _canonical_pairs(left.goal_pairs + right.goal_pairs)
    if len(pairs) > MAX_MOLECULE_LEAVES:
        return None, "parallel_leaf_cap"
    required = tuple(sorted(left.required_terms + right.required_terms))
    produced = tuple(sorted(left.produced_terms + right.produced_terms))
    if not _columns_distinct(required) or not _columns_distinct(produced):
        return None, "parallel_endpoint_collision"
    deficit = len(required) - len(produced)
    if deficit > 3:
        return None, "parallel_deficit_cap"
    if _junction_count(required + produced) > MAX_LIVE_JUNCTION_TERMS:
        return None, "parallel_junction_interface_cap"
    component_counts = {
        _junction_component_count(row.terminal_multiset)
        for row in provenances
    }
    _require(len(component_counts) == 1,
             "parallel provenance changes its component signature")
    components = next(iter(component_counts))
    if components > MAX_JUNCTION_COMPONENTS:
        return None, "parallel_junction_component_cap"
    depth = 1 + max(left.depth, right.depth)
    if depth > MAX_DERIVATION_DEPTH:
        return None, "parallel_depth_cap"
    boundary = add_sparse(left.boundary_entries, right.boundary_entries)
    item = AbstractParallelItem(
        required, produced, boundary, pairs, provenances, depth,
        components,
        tuple(sorted(set(left.resource_columns) | set(right.resource_columns))),
    )
    return item, "applied"


@dataclass(frozen=True, slots=True)
class ParallelCoordinateResult:
    """Literal result of applying one abstract macro to one live context."""

    source_state_id: str
    item_id: str
    terms: tuple[TermKey, ...]
    boundary_entries: SparseEntries
    goal_pairs: tuple[tuple[int, int], ...]
    depth: int
    junction_component_count: int
    resource_columns: tuple[int, ...]

    @property
    def application_key(self) -> tuple[object, ...]:
        return (
            "forward", self.terms, self.boundary_entries, self.goal_pairs,
            len(self.goal_pairs), None, self.junction_component_count,
            self.resource_columns,
        )

    @property
    def result_id(self) -> str:
        return stable_digest({
            "schema": "plan15_parallel_coordinate_result_v1",
            "source_state_id": self.source_state_id,
            "item_id": self.item_id,
            "terms": [[column, [list(row) for row in entries]]
                      for column, entries in self.terms],
            "boundary": [list(row) for row in self.boundary_entries],
            "goal_pairs": [list(pair) for pair in self.goal_pairs],
            "depth": self.depth,
            "junction_component_count": self.junction_component_count,
            "resource_columns": list(self.resource_columns),
        })


@dataclass(frozen=True, slots=True)
class ParallelBackwardResult:
    """Exact regression of one demand frontier through an abstract macro."""

    source_state_id: str
    item_id: str
    demand_term: TermKey
    frontier_terms: tuple[TermKey, ...]
    boundary_entries: SparseEntries
    goal_pairs: tuple[tuple[int, int], ...]
    depth: int
    junction_component_count: int
    resource_columns: tuple[int, ...]

    @property
    def application_key(self) -> tuple[object, ...]:
        return (
            "backward", self.frontier_terms, self.boundary_entries,
            self.goal_pairs, len(self.goal_pairs), self.demand_term,
            self.junction_component_count,
            self.resource_columns,
        )

    @property
    def result_id(self) -> str:
        return stable_digest({
            "schema": "plan15_parallel_backward_result_v1",
            "source_state_id": self.source_state_id,
            "item_id": self.item_id,
            "demand_term": [self.demand_term[0], [list(row)
                                                   for row in self.demand_term[1]]],
            "frontier_terms": [[column, [list(row) for row in entries]]
                               for column, entries in self.frontier_terms],
            "boundary": [list(row) for row in self.boundary_entries],
            "goal_pairs": [list(pair) for pair in self.goal_pairs],
            "depth": self.depth,
            "junction_component_count": self.junction_component_count,
            "resource_columns": list(self.resource_columns),
        })


def _apply_parallel_backward_macro(
    state: ChartState, item: AbstractParallelItem,
) -> tuple[ParallelBackwardResult | None, str]:
    """Regress ``F -> D`` through ``R- -> R+`` without root context."""

    _require(state.direction == "backward" and state.demand_term is not None,
             "backward macro requires a fixed-demand regression state")
    frontier = set(state.terms)
    produced = set(item.produced_terms)
    if not produced <= frontier:
        return None, "backward_macro_produced_interface_absent"
    produced_columns = {column for column, _ in produced}
    if ((set(item.resource_columns) - produced_columns)
            & set(state.resource_columns)):
        return None, "backward_macro_resource_history_collision"
    old_goals = {goal for pair in state.goal_pairs for goal in pair}
    if any(goal in old_goals for pair in item.goal_pairs for goal in pair):
        return None, "backward_macro_goal_overlap"
    pairs = _canonical_pairs(state.goal_pairs + item.goal_pairs)
    if len(pairs) > MAX_MOLECULE_LEAVES:
        return None, "backward_macro_leaf_cap"
    remaining = frontier - produced
    remaining_columns = {column for column, _ in remaining}
    if any(column in remaining_columns for column, _ in item.required_terms):
        return None, "backward_macro_source_collision"
    new_frontier = tuple(sorted(remaining | set(item.required_terms)))
    if not _columns_distinct(new_frontier):
        return None, "backward_macro_support_collision"
    if len(new_frontier) - 1 > 3:
        return None, "backward_macro_deficit_cap"
    if _junction_count(new_frontier) > MAX_LIVE_JUNCTION_TERMS:
        return None, "backward_macro_junction_cap"
    depth = state.depth + item.depth
    if depth > MAX_DERIVATION_DEPTH:
        return None, "backward_macro_depth_cap"
    component_counts = {
        _junction_component_count(state_context
                                  + provenance.terminal_multiset)
        for state_context in state.derivation_contexts
        for provenance in item.provenances
    }
    _require(len(component_counts) == 1,
             "backward macro contexts change component signature")
    components = next(iter(component_counts))
    if components > MAX_JUNCTION_COMPONENTS:
        return None, "backward_macro_component_cap"
    boundary = add_sparse(state.boundary_entries, item.boundary_entries)
    if _difference((state.demand_term,), new_frontier) != boundary:
        return None, "backward_macro_boundary_mismatch"
    return ParallelBackwardResult(
        state.state_id, item.item_id, state.demand_term, new_frontier,
        boundary, pairs, depth, components,
        tuple(sorted(set(state.resource_columns)
                     | set(item.resource_columns))),
    ), "applied"


def _apply_parallel_macro(
    state: ChartState, item: AbstractParallelItem,
    grammar: ExactGrammar,
) -> tuple[ParallelCoordinateResult | None, str]:
    """Bridge one abstract macro into literal coordinate context."""

    live = set(state.terms)
    required = set(item.required_terms)
    if not required <= live:
        return None, "macro_required_exact_source_absent"
    required_columns = {column for column, _ in required}
    if ((set(item.resource_columns) - required_columns)
            & set(state.resource_columns)):
        return None, "macro_resource_history_collision"
    anchor_columns = set(fixed_anchor().indices)
    if any(column in anchor_columns for column, _ in required):
        return None, "macro_fixed_anchor_source_forbidden"
    old_goals = {goal for pair in state.goal_pairs for goal in pair}
    if any(goal in old_goals for pair in item.goal_pairs for goal in pair):
        return None, "macro_residual_goal_overlap"
    pairs = _canonical_pairs(state.goal_pairs + item.goal_pairs)
    if len(pairs) > MAX_MOLECULE_LEAVES:
        return None, "macro_molecule_leaf_cap"
    remaining = live - required
    remaining_columns = {column for column, _ in remaining}
    if any(column in remaining_columns for column, _ in item.produced_terms):
        return None, "macro_target_column_collision"
    new_terms = tuple(sorted(remaining | set(item.produced_terms)))
    if not _columns_distinct(new_terms):
        return None, "macro_target_support_collision"
    if 26 - len(new_terms) > 3:
        return None, "macro_deficit_cap"
    if _junction_count(new_terms) > MAX_LIVE_JUNCTION_TERMS:
        return None, "macro_junction_interface_cap"
    depth = state.depth + item.depth
    if depth > MAX_DERIVATION_DEPTH:
        return None, "macro_depth_cap"
    context = next(iter(item.terminal_sets))
    component_counts = {
        _junction_component_count(state_context
                                  + provenance.terminal_multiset)
        for state_context in state.derivation_contexts
        for provenance in item.provenances
    }
    _require(len(component_counts) == 1,
             "coordinate macro contexts change component signature")
    combined_components = next(iter(component_counts))
    if combined_components > MAX_JUNCTION_COMPONENTS:
        return None, "macro_junction_component_cap"
    boundary = add_sparse(state.boundary_entries, item.boundary_entries)
    if _difference(new_terms, grammar.root_terms) != boundary:
        return None, "macro_literal_boundary_mismatch"
    return ParallelCoordinateResult(
        state.state_id, item.item_id, new_terms, boundary, pairs, depth,
        combined_components,
        tuple(sorted(set(state.resource_columns)
                     | set(item.resource_columns))),
    ), "applied"


def _sequential_parallel_replay(
    state: ChartState, item: AbstractParallelItem, grammar: ExactGrammar,
) -> bool | None:
    """Compare a pure parallel macro with ordinary unary substitutions.

    Items containing a sequential zero-relation closure have no canonical
    topological order in the commutative provenance set and are intentionally
    omitted from this comparison.  Their literal macro boundary is still
    replayed by :func:`_apply_parallel_macro`.
    """

    context = next(iter(item.terminal_sets))
    lookup = {row.production_id: row for row in grammar.productions}
    if any(lookup[value].goal_pair is None for value in context):
        return None
    current = state
    for production_id in context:
        current, reason = _apply_forward(
            current, lookup[production_id], grammar,
        )
        if current is None:
            # Disjoint parallel leaves commute, so try the reverse canonical
            # order before diagnosing a bridge mismatch.
            current = state
            for reverse_id in reversed(context):
                current, _ = _apply_forward(
                    current, lookup[reverse_id], grammar,
                )
                if current is None:
                    return False
            break
    macro, _ = _apply_parallel_macro(state, item, grammar)
    if macro is None or current is None:
        return False
    return (
        current.terms == macro.terms
        and current.boundary_entries == macro.boundary_entries
        and current.goal_pairs == macro.goal_pairs
        and current.depth == macro.depth
        and current.junction_component_count == macro.junction_component_count
        and current.resource_columns == macro.resource_columns
    )


def _coordinate_parallel_bridge(
    abstract: AbstractParallelAtlas,
    forward: Sequence[ChartState], grammar: ExactGrammar,
    *, maximum_checks: int,
) -> dict[str, object]:
    """Demand-first diagnostic bridge; never promotes abstract equality."""

    demand = set(grammar.demanded_terms)
    candidates = tuple(sorted(
        (item for item in abstract.items if item.leaf_count >= 2),
        key=lambda row: _abstract_priority(row, frozenset(demand)),
    ))
    states = tuple(sorted(forward, key=lambda row: row.state_id))
    states_by_term: dict[TermKey, set[int]] = defaultdict(set)
    for ordinal, state in enumerate(states):
        for term in state.terms:
            states_by_term[term].add(ordinal)
    existing = {state.application_key for state in forward}
    checks = 0
    duplicates = 0
    rejections: Counter[str] = Counter()
    frontier = None
    sequential_comparison_count = 0
    sequential_comparison_failures = 0
    root = _root_state(grammar)
    sequential_probe = next((
        (item, _sequential_parallel_replay(root, item, grammar))
        for item in candidates
        if set(item.required_terms) <= set(root.terms)
    ), None)
    if sequential_probe is not None and sequential_probe[1] is not None:
        sequential_comparison_count += 1
        sequential_comparison_failures += not sequential_probe[1]
    for item in candidates:
        ordinals: set[int] | None = None
        for term in item.required_terms:
            values = states_by_term.get(term, set())
            ordinals = set(values) if ordinals is None else ordinals & values
        for ordinal in sorted(ordinals or ()):
            state = states[ordinal]
            if checks >= maximum_checks:
                frontier = {
                    "reason": "shared_production_join_cap",
                    "item_id": item.item_id,
                    "state_id": state.state_id,
                    "checks": checks,
                }
                break
            checks += 1
            result, reason = _apply_parallel_macro(state, item, grammar)
            if result is None:
                rejections[reason] += 1
                continue
            if sequential_comparison_count < 64:
                comparison = _sequential_parallel_replay(
                    state, item, grammar
                )
                if comparison is not None:
                    sequential_comparison_count += 1
                    sequential_comparison_failures += not comparison
            if result.application_key in existing:
                duplicates += 1
                continue
            frontier = {
                "reason": "shared_forward_application_key_cap",
                "item_id": item.item_id,
                "state_id": state.state_id,
                "result_state_id": result.result_id,
                "result_application_key_sha256": stable_digest(
                    result.application_key
                ),
                "result_reaches_demand": bool(set(result.terms) & demand),
                "checks": checks,
            }
            break
        if frontier is not None:
            break
    return {
        "status": (
            "unknown_forward_key_frontier" if frontier is not None
            else "complete_against_retained_forward_states"
        ),
        "candidate_macro_count": len(candidates),
        "application_checks": checks,
        "retained_key_duplicates": duplicates,
        "sequential_equivalence_comparisons": sequential_comparison_count,
        "sequential_equivalence_failures": sequential_comparison_failures,
        "rejection_histogram": dict(sorted(rejections.items())),
        "frontier": frontier,
        "new_state_retained": False,
        "coordinate_entry_claimed": False,
    }


def _backward_parallel_bridge(
    abstract: AbstractParallelAtlas, backward: Sequence[ChartState],
    *, maximum_checks: int,
) -> dict[str, object]:
    """Exact root-independent macro regression into the demand chart."""

    items_by_produced: dict[TermKey, list[AbstractParallelItem]] = defaultdict(list)
    for item in abstract.items:
        if item.leaf_count >= 2:
            for term in item.produced_terms:
                items_by_produced[term].append(item)
    checks = 0
    applicable = {}
    existing = {state.application_key for state in backward}
    rejections: Counter[str] = Counter()
    frontier = None
    for state in sorted(backward, key=lambda row: row.state_id):
        candidates = {
            item.item_id: item for term in state.terms
            for item in items_by_produced.get(term, ())
        }
        for item in sorted(candidates.values(), key=lambda row: row.item_id):
            if checks >= maximum_checks:
                frontier = {
                    "reason": "shared_production_join_cap",
                    "item_id": item.item_id,
                    "state_id": state.state_id,
                    "checks": checks,
                }
                break
            checks += 1
            result, reason = _apply_parallel_backward_macro(state, item)
            if result is None:
                rejections[reason] += 1
                continue
            if result.application_key not in existing:
                frontier = {
                    "reason": "shared_backward_application_key_cap",
                    "item_id": item.item_id,
                    "state_id": state.state_id,
                    "result_state_id": result.result_id,
                    "result_application_key_sha256": stable_digest(
                        result.application_key
                    ),
                    "checks": checks,
                }
                break
            applicable.setdefault(result.result_id, result)
        if frontier is not None:
            break
    return {
        "status": (
            "unknown_backward_frontier" if frontier is not None
            else "complete_against_retained_backward_states"
        ),
        "application_checks": checks,
        "applicable_result_count": len(applicable),
        "rejection_histogram": dict(sorted(rejections.items())),
        "result_set_sha256": stable_digest(sorted(applicable)),
        "frontier": frontier,
        "coordinate_entry_claimed": False,
    }


def _abstract_priority(
    item: AbstractParallelItem, demands: frozenset[TermKey],
) -> tuple[object, ...]:
    endpoints = set(item.required_terms) | set(item.produced_terms)
    return (
        0 if endpoints & demands else 1,
        0 if item.junction_term_count else 1,
        item.goal_pairs,
        item.item_id,
    )


def replay_abstract_derivation_dag(
    dag: tuple[object, ...], grammar: ExactGrammar | None = None,
) -> AbstractParallelItem:
    """Reconstruct one abstract item recursively from literal productions."""

    if grammar is None:
        grammar = compile_grammar()
    lookup = {row.production_id: row for row in grammar.productions}
    _require(type(dag) is tuple and dag, "abstract derivation DAG is empty")
    operator = dag[0]
    if operator == "terminal":
        _require(len(dag) == 2 and dag[1] in lookup,
                 "abstract terminal DAG names an absent production")
        return _abstract_terminal(lookup[dag[1]])
    if operator == "parallel":
        _require(len(dag) == 3,
                 "abstract parallel DAG does not have two children")
        left = replay_abstract_derivation_dag(dag[1], grammar)
        right = replay_abstract_derivation_dag(dag[2], grammar)
        result, reason = _parallel_union(left, right)
        _require(result is not None,
                 f"abstract parallel DAG failed replay: {reason}")
        return result
    if operator == "sequential":
        _require(len(dag) == 3 and dag[2] in lookup,
                 "abstract sequential DAG names an absent production")
        parent = replay_abstract_derivation_dag(dag[1], grammar)
        production = lookup[dag[2]]
        apply = (_apply_abstract_open_relation
                 if production.goal_pair is not None
                 else _apply_abstract_zero_relation)
        result, reason = apply(parent, production)
        _require(result is not None,
                 f"abstract sequential DAG failed replay: {reason}")
        return result
    raise Plan15ChartError("abstract derivation DAG has an unknown operator")


def _replay_abstract_signature(
    dag: tuple[object, ...], lookup: Mapping[str, GrammarProduction],
    cache: dict[tuple[object, ...], tuple[object, ...]],
) -> tuple[object, ...]:
    """Fast literal replay used to validate every retained paired witness."""

    cached = cache.get(dag)
    if cached is not None:
        return cached
    operator = dag[0]
    if operator == "terminal":
        production = lookup.get(dag[1])
        _require(production is not None and production.goal_pair is not None,
                 "paired terminal DAG names no open production")
        required = production.required_terms
        produced = production.produced_terms
        boundary = production.boundary_entries
        goals = (production.goal_pair,)
        depth = 1
        resources = tuple(sorted({
            column for column, _ in required + produced
        }))
    elif operator == "parallel":
        left = _replay_abstract_signature(dag[1], lookup, cache)
        right = _replay_abstract_signature(dag[2], lookup, cache)
        left_required, left_produced, left_boundary, left_goals, \
            left_depth, _, left_resources = left
        right_required, right_produced, right_boundary, right_goals, \
            right_depth, _, right_resources = right
        _require(not (set(left_resources) & set(right_resources)),
                 "paired parallel DAG has a resource collision")
        required = tuple(sorted(left_required + right_required))
        produced = tuple(sorted(left_produced + right_produced))
        _require(_columns_distinct(required) and _columns_distinct(produced),
                 "paired parallel DAG has an endpoint collision")
        boundary = add_sparse(left_boundary, right_boundary)
        goals = _canonical_pairs(left_goals + right_goals)
        depth = 1 + max(left_depth, right_depth)
        resources = tuple(sorted(set(left_resources) | set(right_resources)))
    elif operator == "sequential":
        parent = _replay_abstract_signature(dag[1], lookup, cache)
        required0, produced0, boundary0, goals0, depth0, _, resources0 = parent
        production = lookup.get(dag[2])
        _require(production is not None,
                 "paired sequential DAG names an absent production")
        required_step = set(production.required_terms)
        live = set(produced0)
        _require(required_step <= live,
                 "paired sequential DAG source is absent")
        remaining = live - required_step
        produced_step = set(production.produced_terms)
        _require(not ({column for column, _ in remaining}
                      & {column for column, _ in produced_step}),
                 "paired sequential DAG target collides")
        required = required0
        produced = tuple(sorted(remaining | produced_step))
        _require(_columns_distinct(produced),
                 "paired sequential DAG support collides")
        boundary = add_sparse(boundary0, production.boundary_entries)
        goals = goals0
        if production.goal_pair is not None:
            goals = _canonical_pairs(goals + (production.goal_pair,))
        depth = depth0 + 1
        resources = tuple(sorted(
            set(resources0) | {
                column for column, _ in (
                    production.required_terms + production.produced_terms
                )
            }
        ))
    else:
        raise Plan15ChartError(
            "paired abstract derivation DAG has an unknown operator"
        )
    _require(boundary == _difference(produced, required),
             "paired abstract DAG boundary does not replay")
    components = _junction_component_count(_dag_terminal_multiset(dag))
    signature = (
        required, produced, boundary, goals, depth, components, resources,
    )
    cache[dag] = signature
    return signature


@lru_cache(maxsize=1)
def compile_abstract_parallel_chart() -> AbstractParallelAtlas:
    grammar = compile_grammar()
    base = compile_charts()
    key_capacity = max(0, MAX_TOTAL_CHART_KEYS - (
        len(base.forward_states) + len(base.backward_states)
    ))
    used_base_joins = (
        base.forward_generated_joins
        + base.backward_generated_joins
        + base.meet_checks
    )
    remaining_join_budget = max(
        0, MAX_GENERATED_PRODUCTION_JOINS - used_base_joins
    )
    terminals = tuple(
        _abstract_terminal(production)
        for production in grammar.relevant_productions
        if production.goal_pair is not None
    )
    by_key: dict[tuple[object, ...], AbstractParallelItem] = {}
    duplicates = 0
    for item in terminals:
        old = by_key.get(item.application_key)
        if old is None:
            by_key[item.application_key] = item
        else:
            duplicates += 1
            _require(old.resource_columns == item.resource_columns,
                     "one application key changed resource history")
            by_key[item.application_key] = AbstractParallelItem(
                old.required_terms, old.produced_terms,
                old.boundary_entries, old.goal_pairs,
                _canonical_provenances(
                    old.provenances + item.provenances
                ),
                min(old.depth, item.depth),
                min(old.junction_component_count,
                    item.junction_component_count), old.resource_columns,
            )
    _require(len(by_key) <= key_capacity,
             "abstract terminal alphabet exceeds the shared key budget")
    demands = frozenset(grammar.demanded_terms)
    layers: dict[int, list[AbstractParallelItem]] = defaultdict(list)
    for item in by_key.values():
        layers[item.leaf_count].append(item)
    for values in layers.values():
        values.sort(key=lambda row: _abstract_priority(row, demands))
    parallel_joins = 0
    sequential_joins = 0
    rejections: Counter[str] = Counter()
    frontier = None
    # Demand-first exact set parsing: only 1+1 and 1+2 unions are needed for
    # the frozen at-most-three-leaf family.
    for target_leaves, left_size, right_size in ((2, 1, 1), (3, 1, 2)):
        left_rows = layers.get(left_size, ())
        right_rows = layers.get(right_size, ())
        for left_ordinal, left in enumerate(left_rows):
            for right_ordinal, right in enumerate(right_rows):
                if left_size == right_size and right_ordinal <= left_ordinal:
                    continue
                if parallel_joins + sequential_joins >= remaining_join_budget:
                    frontier = AbstractParallelFrontier(
                        "shared_production_join_cap", target_leaves,
                        left.item_id, right.item_id,
                        parallel_joins + sequential_joins, None,
                    )
                    break
                parallel_joins += 1
                item, reason = _parallel_union(left, right)
                if item is None:
                    rejections[reason] += 1
                    continue
                key = item.application_key
                old = by_key.get(key)
                if old is not None:
                    duplicates += 1
                    _require(old.resource_columns == item.resource_columns,
                             "parallel duplicate changed resource history")
                    by_key[key] = AbstractParallelItem(
                        old.required_terms, old.produced_terms,
                        old.boundary_entries, old.goal_pairs,
                        _canonical_provenances(
                            old.provenances + item.provenances
                        ),
                        min(old.depth, item.depth),
                        min(old.junction_component_count,
                            item.junction_component_count),
                        old.resource_columns,
                    )
                    continue
                if len(by_key) >= key_capacity:
                    frontier = AbstractParallelFrontier(
                        "shared_application_key_cap", target_leaves,
                        left.item_id, right.item_id,
                        parallel_joins + sequential_joins,
                        stable_digest(item.application_key),
                    )
                    break
                by_key[key] = item
                layers[target_leaves].append(item)
            if frontier is not None:
                break
        if frontier is not None:
            break
        layers[target_leaves].sort(
            key=lambda row: _abstract_priority(row, demands)
        )

    # Zero relations are sequential productions, not independent leaves.
    # Apply them after the pure parallel kernel so an abundant unary alphabet
    # cannot consume the entire shared budget before parallel(P,Q) is tested.
    # The status/frontier states this deterministic schedule explicitly.
    if frontier is None:
        sequential_productions = tuple(sorted(
            grammar.relevant_productions,
            key=lambda row: (
                0 if set(row.required_terms + row.produced_terms) & demands
                else 1,
                row.production_id,
            ),
        ))
        relation_index: dict[TermKey, list[GrammarProduction]] = defaultdict(list)
        for relation in sequential_productions:
            for term in relation.required_terms:
                relation_index[term].append(relation)
        pending = list(sorted(
            by_key.values(), key=lambda row: _abstract_priority(row, demands)
        ))
        pending_index = 0
        while pending_index < len(pending):
            item = pending[pending_index]
            pending_index += 1
            candidate_map = {
                relation.production_id: relation
                for term in item.produced_terms
                for relation in relation_index.get(term, ())
            }
            for relation in sorted(
                candidate_map.values(), key=lambda row: row.production_id
            ):
                if relation.goal_pair is not None:
                    old_goals = {
                        goal for pair in item.goal_pairs for goal in pair
                    }
                    if set(relation.goal_pair) & old_goals:
                        rejections["abstract_open_goal_overlap"] += 1
                        continue
                    # This is a genuinely in-scope open-open sequential
                    # composition.  Record the exact first unvisited item;
                    # the saturated parallel allocation leaves no key room.
                    pairs = _canonical_pairs(
                        item.goal_pairs + (relation.goal_pair,)
                    )
                    if len(pairs) <= MAX_MOLECULE_LEAVES:
                        trial, reason = _apply_abstract_open_relation(
                            item, relation
                        )
                        if trial is not None:
                            frontier = AbstractParallelFrontier(
                                "shared_application_key_cap_open_sequential",
                                trial.leaf_count, item.item_id,
                                relation.production_id,
                                parallel_joins + sequential_joins,
                                stable_digest(trial.application_key),
                                "sequential_open",
                            )
                            break
                        rejections[reason] += 1
                    continue
                if parallel_joins + sequential_joins >= remaining_join_budget:
                    frontier = AbstractParallelFrontier(
                        "shared_production_join_cap_after_parallel", 0,
                        item.item_id, relation.production_id,
                        parallel_joins + sequential_joins, None,
                        "sequential_zero",
                    )
                    break
                sequential_joins += 1
                result, reason = _apply_abstract_zero_relation(item, relation)
                if result is None:
                    rejections[reason] += 1
                    continue
                old = by_key.get(result.application_key)
                if old is not None:
                    duplicates += 1
                    _require(
                        old.resource_columns == result.resource_columns,
                        "sequential duplicate changed resource history",
                    )
                    by_key[result.application_key] = AbstractParallelItem(
                        old.required_terms, old.produced_terms,
                        old.boundary_entries, old.goal_pairs,
                        _canonical_provenances(
                            old.provenances + result.provenances
                        ),
                        old.depth, old.junction_component_count,
                        old.resource_columns,
                    )
                    continue
                if len(by_key) >= key_capacity:
                    frontier = AbstractParallelFrontier(
                        "shared_application_key_cap_after_parallel", 0,
                        item.item_id, relation.production_id,
                        parallel_joins + sequential_joins,
                        stable_digest(result.application_key),
                        "sequential_zero",
                    )
                    break
                by_key[result.application_key] = result
                pending.append(result)
            if frontier is not None:
                break
    items = tuple(sorted(by_key.values(), key=lambda row: row.item_id))
    # Replay every paired witness, not merely a sample or the canonical one.
    # This is deliberately after enumeration so replay construction cannot
    # perturb the chart schedule or its finite frontier.
    lookup = {row.production_id: row for row in grammar.productions}
    replay_cache: dict[tuple[object, ...], tuple[object, ...]] = {}
    for item in items:
        provenance_depths = []
        for provenance in item.provenances:
            signature = _replay_abstract_signature(
                provenance.derivation_dag, lookup, replay_cache,
            )
            provenance_depths.append(signature[4])
            _require(signature[:4] + signature[5:] == (
                item.required_terms, item.produced_terms,
                item.boundary_entries, item.goal_pairs,
                item.junction_component_count,
                item.resource_columns,
            ), "paired abstract provenance does not replay its item")
        _require(item.depth == min(provenance_depths),
                 "abstract item depth is not its shortest provenance")
    return AbstractParallelAtlas(
        items, parallel_joins, sequential_joins, duplicates,
        tuple(sorted(rejections.items())),
        frontier, key_capacity,
    )


def _root_state(grammar: ExactGrammar) -> ChartState:
    state = ChartState("forward", grammar.root_terms, (), (), 0, 0, (), 0)
    _require(_difference(state.terms, grammar.root_terms) == (),
             "forward root has a nonzero relative boundary")
    return state


def _actual_rank_one(term) -> RankOneTerm:
    key = actual_term_key(term)
    factors = [list(factor) for factor in term.factors]
    if key[1] == term.unsigned_entries:
        pass
    elif key[1] == negate_sparse(term.unsigned_entries):
        factors[0] = [-value for value in factors[0]]
    else:  # pragma: no cover - guarded by ExactPresentationTerm
        raise Plan15ChartError("actual term is not plus or minus its factors")
    result = RankOneTerm(
        MatrixFormat(3, 3, 3).tensor_space(Z),
        tuple(tuple(vector) for vector in factors),
    )
    from plan14_records import flatten_tensor_entries

    _require(flatten_tensor_entries(result.expand()) == key[1],
             "actual term factors do not replay its live tensor")
    return result


def _literal_rank_one(term) -> RankOneTerm:
    """Rebuild a decomposition slot, retaining its extracted global sign."""

    key = literal_term_key(term)
    factors = [list(factor) for factor in term.factors]
    if term.presentation_sign == -1:
        factors[0] = [-value for value in factors[0]]
    result = RankOneTerm(
        MatrixFormat(3, 3, 3).tensor_space(Z),
        tuple(tuple(vector) for vector in factors),
    )
    from plan14_records import flatten_tensor_entries

    _require(flatten_tensor_entries(result.expand()) == key[1],
             "literal root factors lost their global coefficient")
    return result


def _term_registry(
    grammar: ExactGrammar,
) -> Mapping[TermKey, RankOneTerm]:
    from plan6_fixtures import block26_u3_fixture
    from u3_plan14_atoms import ExactPresentationTerm

    registry: dict[TermKey, RankOneTerm] = {}
    fixture = block26_u3_fixture()
    for column, term in zip(fixture.indices, fixture.decomposition.terms):
        exact = ExactPresentationTerm.from_factors(1, column, term.factors)
        registry[literal_term_key(exact)] = _literal_rank_one(exact)
    for production in grammar.productions:
        for term in production.terms:
            key = actual_term_key(term)
            value = _actual_rank_one(term)
            # A column can occur with the opposite literal coefficient in
            # the fixed root.  Those are distinct TermKeys, so the positive
            # arrow operand is still registered independently.
            if key not in registry:
                registry[key] = value
    return registry


def _apply_forward(
    state: ChartState, production: GrammarProduction,
    grammar: ExactGrammar,
) -> tuple[ChartState | None, str]:
    live = set(state.terms)
    required = set(production.required_terms)
    if not required <= live:
        return None, "required_exact_source_absent"
    production_columns = {
        column for column, _ in (
            production.required_terms + production.produced_terms
        )
    }
    anchor_columns = set(fixed_anchor().indices)
    if any(column in anchor_columns for column, _ in required):
        return None, "fixed_anchor_source_forbidden"
    pairs = state.goal_pairs
    if production.goal_pair is not None:
        if set(production.goal_pair) & {goal for pair in pairs for goal in pair}:
            return None, "residual_goal_overlap"
        pairs = _canonical_pairs(pairs + (production.goal_pair,))
    if len(pairs) > MAX_MOLECULE_LEAVES:
        return None, "molecule_leaf_cap"
    remaining = live - required
    remaining_columns = {column for column, _ in remaining}
    produced = set(production.produced_terms)
    if len(produced) != len(production.produced_terms):
        return None, "duplicate_exact_target"
    if any(column in remaining_columns for column, _ in produced):
        return None, "target_column_collision"
    new_terms = tuple(sorted(remaining | produced))
    if not _columns_distinct(new_terms):
        return None, "target_support_collision"
    deficit = 26 - len(new_terms)
    if deficit > 3:
        return None, "deficit_cap"
    if _junction_count(new_terms) > MAX_LIVE_JUNCTION_TERMS:
        return None, "junction_interface_cap"
    if state.depth + 1 > MAX_DERIVATION_DEPTH:
        return None, "depth_cap"
    component_count = _junction_component_count(
        state.derivation, extra_production=production,
    )
    if component_count > MAX_JUNCTION_COMPONENTS:
        return None, "junction_component_cap"
    boundary = add_sparse(state.boundary_entries, production.boundary_entries)
    if _difference(new_terms, grammar.root_terms) != boundary:
        return None, "literal_forward_boundary_mismatch"
    return ChartState(
        "forward", new_terms, boundary, pairs, len(pairs), state.depth + 1,
        state.derivation + (production.production_id,),
        component_count, None, False,
        _extend_chart_contexts(state, production.production_id),
        tuple(sorted(set(state.resource_columns) | production_columns)),
    ), "applied"


def _apply_backward(
    state: ChartState, production: GrammarProduction,
    grammar: ExactGrammar | None = None,
) -> tuple[ChartState | None, str]:
    frontier = set(state.terms)
    produced = set(production.produced_terms)
    # Exact F->D regression composes only a complete produced interface.
    if not produced <= frontier:
        return None, "produced_interface_not_contained"
    production_columns = {
        column for column, _ in (
            production.required_terms + production.produced_terms
        )
    }
    pairs = state.goal_pairs
    if production.goal_pair is not None:
        if set(production.goal_pair) & {goal for pair in pairs for goal in pair}:
            return None, "residual_goal_overlap"
        pairs = _canonical_pairs(pairs + (production.goal_pair,))
    if len(pairs) > MAX_MOLECULE_LEAVES:
        return None, "molecule_leaf_cap"
    remaining = frontier - produced
    remaining_columns = {column for column, _ in remaining}
    required = set(production.required_terms)
    if any(column in remaining_columns for column, _ in required):
        return None, "backward_frontier_collision"
    new_frontier = tuple(sorted(remaining | required))
    if not _columns_distinct(new_frontier):
        return None, "backward_support_collision"
    if len(new_frontier) - 1 > 3:
        return None, "deficit_cap"
    if _junction_count(new_frontier) > MAX_LIVE_JUNCTION_TERMS:
        return None, "junction_interface_cap"
    if state.depth + 1 > MAX_DERIVATION_DEPTH:
        return None, "depth_cap"
    component_count = _junction_component_count(
        state.derivation, extra_production=production,
    )
    if component_count > MAX_JUNCTION_COMPONENTS:
        return None, "junction_component_cap"
    boundary = add_sparse(state.boundary_entries, production.boundary_entries)
    _require(state.demand_term is not None,
             "backward state lost its fixed demand")
    if _difference((state.demand_term,), new_frontier) != boundary:
        return None, "literal_backward_boundary_mismatch"
    return ChartState(
        "backward", new_frontier, boundary, pairs, len(pairs),
        state.depth + 1, state.derivation + (production.production_id,),
        component_count, state.demand_term, False,
        _extend_chart_contexts(state, production.production_id),
        tuple(sorted(set(state.resource_columns) | production_columns)),
    ), "applied"


def _compile_direction(
    grammar: ExactGrammar, direction: str, *, maximum_keys: int,
    remaining_join_budget: int,
) -> tuple[tuple[ChartState, ...], int, int, ChartFrontier | None,
           Counter[str]]:
    productions = grammar.relevant_productions
    if direction == "forward":
        roots = (_root_state(grammar),)
        index: dict[TermKey, list[GrammarProduction]] = defaultdict(list)
        for production in productions:
            for term in production.required_terms:
                index[term].append(production)
        apply = lambda state, production: _apply_forward(
            state, production, grammar
        )
    else:
        roots = tuple(ChartState(
            "backward", (demand,), (), (), 0, 0, (), 0, demand, True,
        ) for demand in grammar.demanded_terms)
        index = defaultdict(list)
        for production in productions:
            for term in production.produced_terms:
                index[term].append(production)
        apply = lambda state, production: _apply_backward(
            state, production, grammar
        )

    by_key = {state.application_key: state for state in roots}
    layers = [tuple(sorted(roots, key=lambda row: row.state_id))]
    joins = 0
    coherence_duplicates = 0
    rejections: Counter[str] = Counter()
    frontier = None
    for _depth in range(MAX_DERIVATION_DEPTH):
        next_states: dict[tuple[object, ...], ChartState] = {}
        for state in layers[-1]:
            candidate_map = {
                production.production_id: production
                for term in state.terms for production in index.get(term, ())
            }
            for production in sorted(candidate_map.values(),
                                     key=lambda row: row.production_id):
                if joins >= remaining_join_budget:
                    frontier = ChartFrontier(
                        direction, "production_join_cap", state.state_id,
                        production.production_id, joins,
                    )
                    break
                joins += 1
                result, reason = apply(state, production)
                if result is None:
                    rejections[reason] += 1
                    continue
                key = result.application_key
                if key in by_key or key in next_states:
                    coherence_duplicates += 1
                    if key in next_states:
                        next_states[key] = _merge_chart_states(
                            next_states[key], result
                        )
                    else:
                        by_key[key] = _merge_chart_states(by_key[key], result)
                    continue
                if len(by_key) + len(next_states) >= maximum_keys:
                    frontier = ChartFrontier(
                        direction, "application_key_cap", state.state_id,
                        production.production_id, joins,
                    )
                    break
                next_states[key] = result
            if frontier is not None:
                break
        if next_states:
            layer = tuple(sorted(next_states.values(), key=lambda row: row.state_id))
            layers.append(layer)
            by_key.update(next_states)
        if frontier is not None or not next_states:
            break
    return (
        tuple(sorted(by_key.values(), key=lambda row: row.state_id)), joins,
        coherence_duplicates, frontier, rejections,
    )


def _compile_meets(
    grammar: ExactGrammar, forward: Sequence[ChartState],
    backward: Sequence[ChartState], maximum_checks: int,
) -> tuple[tuple[ChartMeet, ...], int, ChartFrontier | None, Counter[str]]:
    forward_by_term: dict[TermKey, set[int]] = defaultdict(set)
    for ordinal, state in enumerate(forward):
        for term in state.terms:
            forward_by_term[term].add(ordinal)
    checks = 0
    meets = {}
    frontier = None
    rejections: Counter[str] = Counter()
    for back in sorted(backward, key=lambda row: row.state_id):
        anchor_columns = set(fixed_anchor().indices)
        if any(column in anchor_columns for column, _ in back.terms):
            rejections["backward_frontier_consumes_fixed_anchor"] += 1
            continue
        candidate_ordinals: set[int] | None = None
        for term in back.terms:
            values = forward_by_term.get(term, set())
            candidate_ordinals = (set(values) if candidate_ordinals is None
                                  else candidate_ordinals & values)
        for ordinal in sorted(candidate_ordinals or ()):
            forward_state = forward[ordinal]
            if checks >= maximum_checks:
                frontier = ChartFrontier(
                    "meet", "meet_check_cap", forward_state.state_id,
                    back.state_id, checks,
                )
                break
            checks += 1
            allowed_overlap = {column for column, _ in back.terms}
            if ((set(forward_state.resource_columns)
                 & set(back.resource_columns)) - allowed_overlap):
                rejections["combined_resource_history_collision"] += 1
                continue
            if forward_state.depth + back.depth > MAX_DERIVATION_DEPTH:
                rejections["combined_depth_cap"] += 1
                continue
            if _junction_component_count(
                forward_state.derivation + back.derivation
            ) > MAX_JUNCTION_COMPONENTS:
                rejections["combined_junction_component_cap"] += 1
                continue
            old_goals = {goal for pair in forward_state.goal_pairs for goal in pair}
            if any(goal in old_goals for pair in back.goal_pairs for goal in pair):
                rejections["combined_goal_overlap"] += 1
                continue
            pairs = _canonical_pairs(
                forward_state.goal_pairs + back.goal_pairs
            )
            if len(pairs) > MAX_MOLECULE_LEAVES:
                rejections["combined_leaf_cap"] += 1
                continue
            live = set(forward_state.terms)
            front = set(back.terms)
            if not front <= live:
                rejections["backward_frontier_not_live"] += 1
                continue
            _require(back.demand_term is not None,
                     "backward meet has no fixed demand")
            remaining = live - front
            if any(column == back.demand_term[0]
                   for column, _ in remaining):
                rejections["demand_target_collision"] += 1
                continue
            result_terms = tuple(sorted(remaining | {back.demand_term}))
            if not _columns_distinct(result_terms):
                rejections["combined_support_collision"] += 1
                continue
            if 26 - len(result_terms) > 3:
                rejections["combined_deficit_cap"] += 1
                continue
            boundary = add_sparse(
                forward_state.boundary_entries, back.boundary_entries,
            )
            if _difference(result_terms, grammar.root_terms) != boundary:
                rejections["combined_boundary_mismatch"] += 1
                continue
            meet_id = stable_digest({
                "schema": "plan15_exact_chart_meet_v1",
                "forward": forward_state.state_id,
                "backward": back.state_id,
                "live": [[column, [list(row) for row in entries]]
                         for column, entries in result_terms],
                "boundary": [list(row) for row in boundary],
            })
            meets.setdefault(meet_id, ChartMeet(
                meet_id, forward_state.state_id, back.state_id,
                back.demand_term, result_terms, boundary, pairs,
                forward_state.depth + back.depth,
                tuple(sorted(set(forward_state.resource_columns)
                             | set(back.resource_columns))),
            ))
        if frontier is not None:
            break
    return tuple(sorted(meets.values(), key=lambda row: row.meet_id)), checks, frontier, rejections


@dataclass(frozen=True, slots=True)
class ChartAtlas:
    forward_states: tuple[ChartState, ...]
    backward_states: tuple[ChartState, ...]
    meets: tuple[ChartMeet, ...]
    forward_generated_joins: int
    backward_generated_joins: int
    meet_checks: int
    forward_coherence_duplicates: int
    backward_coherence_duplicates: int
    forward_frontier: ChartFrontier | None
    backward_frontier: ChartFrontier | None
    meet_frontier: ChartFrontier | None
    rejection_histogram: tuple[tuple[str, int], ...]
    closure_requests: tuple[FixedSupportClosureRequest, ...]

    @property
    def complete(self) -> bool:
        return (self.forward_frontier is None
                and self.backward_frontier is None
                and self.meet_frontier is None)

    @property
    def atlas_sha256(self) -> str:
        return stable_digest(self.to_data(include_samples=False))

    def to_data(self, *, include_samples: bool = True) -> dict[str, object]:
        direct_demands = {
            state.demand_term for state in self.backward_states
            if state.identity_root
        }
        forward_entries = tuple(
            state for state in self.forward_states
            if set(state.terms) & direct_demands
        )
        return {
            "kind": "plan15_bidirectional_exact_set_chart",
            "status": "complete" if self.complete else "unknown_frontier",
            "forward_application_key_count": len(self.forward_states),
            "backward_application_key_count": len(self.backward_states),
            "abstract_backward_state_count": len(self.backward_states),
            "coordinate_applicable_forward_state_count": len(self.forward_states),
            "abstract_backward_status": (
                "complete" if self.backward_frontier is None
                else "unknown_frontier"
            ),
            "coordinate_applicable_forward_status": (
                "complete" if self.forward_frontier is None
                else "unknown_frontier"
            ),
            "forward_generated_production_joins": self.forward_generated_joins,
            "backward_generated_production_joins": self.backward_generated_joins,
            "meet_checks": self.meet_checks,
            "exact_meet_count": len(self.meets),
            "forward_state_with_demand_count": len(forward_entries),
            "distinct_forward_reached_demand_count": len({
                demand for state in forward_entries for demand in direct_demands
                if demand in set(state.terms)
            }),
            "forward_coherence_duplicate_count": self.forward_coherence_duplicates,
            "backward_coherence_duplicate_count": self.backward_coherence_duplicates,
            "typed_core_candidate_count": len(self.closure_requests),
            "forward_application_state_set_sha256": stable_digest(
                [row.state_id for row in self.forward_states]
            ),
            "backward_application_state_set_sha256": stable_digest(
                [row.state_id for row in self.backward_states]
            ),
            "forward_derivation_provenance_sha256": stable_digest([
                stable_digest({
                    "state_id": row.state_id,
                    "derivation_contexts": [list(context)
                                            for context in row.derivation_contexts],
                    "resource_columns": list(row.resource_columns),
                }) for row in self.forward_states
            ]),
            "backward_derivation_provenance_sha256": stable_digest([
                stable_digest({
                    "state_id": row.state_id,
                    "derivation_contexts": [list(context)
                                            for context in row.derivation_contexts],
                    "resource_columns": list(row.resource_columns),
                }) for row in self.backward_states
            ]),
            "forward_derivation_context_count": sum(
                len(row.derivation_contexts) for row in self.forward_states
            ),
            "backward_derivation_context_count": sum(
                len(row.derivation_contexts) for row in self.backward_states
            ),
            "meet_set_sha256": stable_digest(
                [row.meet_id for row in self.meets]
            ),
            "frontiers": {
                "forward": (None if self.forward_frontier is None
                            else self.forward_frontier.to_data()),
                "backward": (None if self.backward_frontier is None
                             else self.backward_frontier.to_data()),
                "meet": (None if self.meet_frontier is None
                         else self.meet_frontier.to_data()),
            },
            "rejection_histogram": dict(self.rejection_histogram),
            "forward_depth_histogram": dict(sorted(Counter(
                row.depth for row in self.forward_states
            ).items())),
            "backward_depth_histogram": dict(sorted(Counter(
                row.depth for row in self.backward_states
            ).items())),
            "forward_junction_component_histogram": dict(sorted(Counter(
                row.junction_component_count
                for row in self.forward_states
            ).items())),
            "backward_junction_component_histogram": dict(sorted(Counter(
                row.junction_component_count
                for row in self.backward_states
            ).items())),
            "meet_deficit_histogram": dict(sorted(Counter(
                row.deficit for row in self.meets
            ).items())),
            "sample_meets": ([row.to_data() for row in self.meets[:32]]
                             if include_samples else []),
            "bulk_all_margin_pair_graph_enumerated": False,
            "rank23_claimed_by_chart": False,
        }


def _closure_requests(
    grammar: ExactGrammar, meets: Sequence[ChartMeet],
) -> tuple[FixedSupportClosureRequest, ...]:
    registry = _term_registry(grammar)
    records = compile_columns()
    requests = {}
    for meet in meets:
        if (meet.deficit != 3 or len(meet.live_terms) != 23
                or len(meet.goal_pairs) != 3):
            continue
        support = tuple(sorted(column for column, _ in meet.live_terms))
        if len(set(support)) != 23:
            continue
        known_pairs = tuple(sorted(
            (column, registry[(column, entries)])
            for column, entries in meet.live_terms
            if records[column].profile not in FLEXIBLE_PROFILES
        ))
        candidate_id = stable_digest({
            "schema": "plan15_typed_core_candidate_v1",
            "meet": meet.meet_id,
            "support": list(support),
            "known": [column for column, _ in known_pairs],
        })
        requests.setdefault(candidate_id, FixedSupportClosureRequest(
            candidate_id, 26, support,
            tuple(column for column, _ in known_pairs),
            tuple(term for _, term in known_pairs), meet.goal_pairs, 3,
        ))
    return tuple(sorted(requests.values(), key=lambda row: row.candidate_id))


@lru_cache(maxsize=1)
def compile_charts() -> ChartAtlas:
    grammar = compile_grammar()
    forward, f_joins, f_dups, f_frontier, f_rejections = _compile_direction(
        grammar, "forward", maximum_keys=MAX_CHART_KEYS_PER_DIRECTION,
        remaining_join_budget=MAX_GENERATED_PRODUCTION_JOINS,
    )
    remaining = MAX_GENERATED_PRODUCTION_JOINS - f_joins
    backward, b_joins, b_dups, b_frontier, b_rejections = _compile_direction(
        grammar, "backward", maximum_keys=MAX_CHART_KEYS_PER_DIRECTION,
        remaining_join_budget=remaining,
    )
    remaining -= b_joins
    meets, meet_checks, meet_frontier, meet_rejections = _compile_meets(
        grammar, forward, backward, max(0, remaining),
    )
    rejections = f_rejections + b_rejections + meet_rejections
    requests = _closure_requests(grammar, meets)
    return ChartAtlas(
        forward, backward, meets, f_joins, b_joins, meet_checks,
        f_dups, b_dups, f_frontier, b_frontier, meet_frontier,
        tuple(sorted(rejections.items())), requests,
    )


def typed_core_candidates() -> tuple[FixedSupportClosureRequest, ...]:
    return compile_charts().closure_requests


def chart_report() -> dict[str, object]:
    charts = compile_charts()
    abstract = compile_abstract_parallel_chart()
    grammar = compile_grammar()
    report = charts.to_data(include_samples=True)
    report["abstract_parallel_chart"] = abstract.to_data(
        include_samples=True
    )
    used = (
        charts.forward_generated_joins + charts.backward_generated_joins
        + charts.meet_checks + abstract.generated_parallel_joins
        + abstract.generated_sequential_joins
    )
    remaining = max(0, MAX_GENERATED_PRODUCTION_JOINS - used)
    report["parallel_coordinate_bridge"] = _coordinate_parallel_bridge(
        abstract, charts.forward_states, grammar, maximum_checks=remaining,
    )
    used += report["parallel_coordinate_bridge"]["application_checks"]
    remaining = max(0, MAX_GENERATED_PRODUCTION_JOINS - used)
    report["parallel_backward_bridge"] = _backward_parallel_bridge(
        abstract, charts.backward_states, maximum_checks=remaining,
    )
    base_status = report["status"]
    report["base_directional_status"] = base_status
    report["status"] = (
        "complete" if (
            charts.complete and abstract.complete
            and report["parallel_coordinate_bridge"]["status"]
            == "complete_against_retained_forward_states"
            and report["parallel_backward_bridge"]["status"]
            == "complete_against_retained_backward_states"
        ) else "unknown_frontier"
    )
    report["shared_finite_budgets"] = {
        "maximum_total_chart_keys": MAX_TOTAL_CHART_KEYS,
        "retained_total_chart_keys": (
            len(charts.forward_states) + len(charts.backward_states)
            + len(abstract.items)
        ),
        "maximum_generated_production_joins": (
            MAX_GENERATED_PRODUCTION_JOINS
        ),
        "generated_total_joins_and_meet_checks": (
            charts.forward_generated_joins
            + charts.backward_generated_joins
            + charts.meet_checks
            + abstract.generated_parallel_joins
            + abstract.generated_sequential_joins
            + report["parallel_coordinate_bridge"]["application_checks"]
            + report["parallel_backward_bridge"]["application_checks"]
        ),
    }
    report["atlas_sha256"] = stable_digest(report)
    return report


__all__ = [
    "AbstractParallelAtlas", "AbstractParallelFrontier",
    "AbstractProvenance",
    "AbstractParallelItem", "ChartAtlas", "ChartFrontier", "ChartMeet",
    "ChartState", "ParallelBackwardResult", "ParallelCoordinateResult",
    "MAX_CHART_KEYS_PER_DIRECTION", "MAX_DERIVATION_DEPTH",
    "MAX_GENERATED_PRODUCTION_JOINS", "MAX_LIVE_JUNCTION_TERMS",
    "MAX_JUNCTION_COMPONENTS", "MAX_MOLECULE_LEAVES", "Plan15ChartError",
    "chart_report", "compile_abstract_parallel_chart", "compile_charts",
    "replay_abstract_derivation_dag", "typed_core_candidates",
]
