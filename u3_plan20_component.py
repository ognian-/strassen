#!/usr/bin/env python3
"""Exact Plan-20 tied-frontier and economy-component reconstruction.

This module deliberately does not call the Plan-19 coordinator.  Its normal
path replays compact root-relative recipes, then reruns only the 32-entrance
best-core shell while recording every literal accepted edge.  The complete
288-row cohort remains an explicit classification universe.
"""

from __future__ import annotations

from collections import Counter, defaultdict, deque
from dataclasses import dataclass, replace
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from plan20_fixture_data import (
    BEST_CORE_ID, BEST_ECONOMY_FAMILY_ID, BEST_ECONOMY_OPERATION_ID,
    BEST_ECONOMY_RELATION_ID, BEST_PERSISTENT_V_CELLS, BEST_SEED_COLUMNS,
    FIXTURE_SHA256, component_fixture,
)
from u3_branch import stable_digest


class Plan20ComponentError(ValueError):
    """A compact recipe, literal edge, orbit, or ancestry is inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan20ComponentError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _term_key_data(value: object) -> list[object]:
    column, entries = value  # type: ignore[misc]
    return [column, [list(row) for row in entries]]


def _term_key_from_data(value: object) -> tuple[
    int, tuple[tuple[int, int], ...]
]:
    _require(type(value) is list and len(value) == 2,
             "literal edge term key is malformed")
    column, raw_entries = value
    _require(type(column) is int and type(raw_entries) is list,
             "literal edge term key has malformed fields")
    entries = tuple((int(row[0]), int(row[1])) for row in raw_entries
                    if type(row) is list and len(row) == 2)
    _require(len(entries) == len(raw_entries)
             and entries == tuple(sorted(entries)),
             "literal edge sparse entries are malformed")
    return column, entries


def _defect_signature(state: object) -> tuple[int, int, int]:
    defect = getattr(state, "defect")
    return tuple(len(tuple(getattr(defect, name)))
                 for name in ("v_cells", "u0_cells", "u1_cells"))  # type: ignore[return-value]


def _recipe_steps(state: object) -> tuple[tuple[object, ...], ...]:
    return tuple((
        step.step_kind, tuple(step.operation_ids),
        tuple(step.interaction_kinds), tuple(step.interaction_ids),
    ) for step in getattr(state, "steps"))


def state_recipe(state: object) -> dict[str, object]:
    """Return the compact replay recipe used by the frozen fixture."""

    return {
        "lane": getattr(state, "lane"),
        "seeds": list(getattr(state, "root_seed_columns")),
        "steps": [[kind, list(operations), list(kinds), list(interactions)]
                  for kind, operations, kinds, interactions
                  in _recipe_steps(state)],
        "demands": list(getattr(state, "demand_ids")),
        "teachers": list(getattr(state, "teacher_ids")),
        "kinds": list(getattr(state, "interaction_kinds")),
        "actions": list(getattr(state, "action_ids")),
        "future": getattr(state, "future_id"),
        "state": getattr(state, "state_id"),
        "core": getattr(state, "core_id"),
        "defect": [list(getattr(getattr(state, "defect"), name))
                   for name in ("v_cells", "u0_cells", "u1_cells")],
        "peak": getattr(state, "peak_weight"),
        "depth": getattr(state, "relation_depth"),
        "weight": len(getattr(state, "terms")),
    }


def compact_state_recipe(state: object) -> dict[str, object]:
    """Return the route recipe sufficient to rebuild algebraic future data."""

    return {
        "lane": getattr(state, "lane"),
        "seeds": list(getattr(state, "root_seed_columns")),
        "steps": [[kind, list(operations)]
                  for kind, operations, _, _ in _recipe_steps(state)],
        "future": getattr(state, "future_id"),
        "weight": len(getattr(state, "terms")),
    }


def replay_recipe(value: Mapping[str, object]) -> object:
    """Rebuild one coordinate certificate from the literal signed root."""

    from u3_plan17_compose import _catalogs, _make_core
    from u3_plan19_context import (
        _full_terminal_macro_registry, apply_direct_macros,
        apply_named_relation, reconstruct_coordinate_root,
    )

    full_required = {
        "lane", "seeds", "steps", "demands", "teachers", "kinds",
        "actions", "future", "state", "core", "defect", "peak", "depth",
        "weight",
    }
    compact_required = {"lane", "seeds", "steps", "future", "weight"}
    _require(frozenset(value) in {frozenset(full_required),
                                  frozenset(compact_required)},
             "compact state recipe schema changed")
    is_full = set(value) == full_required
    lane = value["lane"]
    seeds = tuple(value["seeds"])  # type: ignore[arg-type]
    _require(type(lane) is str and lane and len(seeds) == 3
             and seeds == tuple(sorted(set(seeds)))
             and all(type(row) is int for row in seeds),
             "compact recipe has malformed lane/seeds")
    molecules, _, _ = _catalogs()
    state = reconstruct_coordinate_root(_make_core(lane, seeds, molecules))
    macros = _full_terminal_macro_registry()
    for raw_step in value["steps"]:  # type: ignore[union-attr]
        _require(type(raw_step) is list
                 and len(raw_step) == (4 if is_full else 2),
                 "compact recipe step is malformed")
        if is_full:
            kind, operation_rows, kind_rows, interaction_rows = raw_step
        else:
            kind, operation_rows = raw_step
            kind_rows = ([] if kind == "direct_terminal_macro"
                         else ["descendant"])
            interaction_rows = []
        operations = tuple(operation_rows)
        kinds = tuple(kind_rows)
        interactions = tuple(interaction_rows)
        _require(operations and all(_valid_id(row) for row in operations),
                 "compact recipe operation ID is malformed")
        if kind == "direct_terminal_macro":
            _require(not kinds and not interactions
                     and all(row in macros for row in operations),
                     "compact recipe terminal group is not frozen")
            state, reason = apply_direct_macros(
                state, tuple(macros[row] for row in operations),
            )
        else:
            _require(kind == "exact_relation" and len(operations) == 1
                     and len(kinds) == 1 and len(interactions) <= 1,
                     "compact recipe exact-relation step is malformed")
            state, reason = apply_named_relation(
                state, operations[0], interaction_kind=kinds[0],
                interaction_id=(None if not interactions
                                else interactions[0]),
            )
        _require(state is not None and reason == "applied",
                 f"compact recipe stopped at {reason}")
    assert state is not None
    if is_full:
        state = replace(
            state,
            demand_ids=tuple(value["demands"]),  # type: ignore[arg-type]
            teacher_ids=tuple(value["teachers"]),  # type: ignore[arg-type]
            interaction_kinds=tuple(value["kinds"]),  # type: ignore[arg-type]
            action_ids=tuple(value["actions"]),  # type: ignore[arg-type]
        )
        _require(state_recipe(state) == dict(value),
                 "full compact recipe failed exact certificate replay")
    else:
        _require(compact_state_recipe(state) == dict(value),
                 "compact recipe failed exact algebraic-future replay")
    return state


@dataclass(frozen=True, slots=True)
class ComponentEdge:
    """One literal accepted Plan-19 edge, including duplicate reachability."""

    source_future_id: str
    source_state_id: str
    result_future_id: str
    producer_result_state_id: str
    proposal_id: str
    directed_relation_id: str
    relation_family_id: str
    required_terms: tuple[tuple[int, tuple[tuple[int, int], ...]], ...]
    produced_terms: tuple[tuple[int, tuple[tuple[int, int], ...]], ...]
    owner_assignment: tuple[tuple[
        tuple[int, tuple[tuple[int, int], ...]], tuple[str, ...]
    ], ...]
    source_depth: int
    result_depth: int
    source_weight: int
    result_weight: int
    source_peak_weight: int
    result_peak_weight: int
    source_defect: tuple[int, int, int]
    result_defect: tuple[int, int, int]
    duplicate_future: bool
    edge_id: str

    def __post_init__(self) -> None:
        _require(
            all(_valid_id(row) for row in (
                self.source_future_id, self.source_state_id,
                self.result_future_id, self.producer_result_state_id,
                self.proposal_id, self.directed_relation_id,
                self.relation_family_id, self.edge_id,
            ))
            and self.result_depth == self.source_depth + 1
            and self.source_depth in {1, 2}
            and self.required_terms == tuple(sorted(set(self.required_terms)))
            and self.produced_terms == tuple(sorted(set(self.produced_terms)))
            and self.owner_assignment == tuple(sorted(self.owner_assignment))
            and tuple(row[0] for row in self.owner_assignment)
            == self.required_terms
            and all(row[1] == tuple(sorted(set(row[1]))) and row[1]
                    for row in self.owner_assignment)
            and self.source_weight >= 1 and self.result_weight >= 1
            and len(self.source_defect) == len(self.result_defect) == 3
            and type(self.duplicate_future) is bool
            and self.edge_id == stable_digest(self._payload()),
            "literal component edge is malformed or unbound",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_literal_accepted_edge_v1",
            "source_future_id": self.source_future_id,
            "source_state_id": self.source_state_id,
            "result_future_id": self.result_future_id,
            "producer_result_state_id": self.producer_result_state_id,
            "proposal_id": self.proposal_id,
            "directed_relation_id": self.directed_relation_id,
            "relation_family_id": self.relation_family_id,
            "required_terms": [_term_key_data(row)
                               for row in self.required_terms],
            "produced_terms": [_term_key_data(row)
                               for row in self.produced_terms],
            "owner_assignment": [
                [_term_key_data(key), list(owners)]
                for key, owners in self.owner_assignment
            ],
            "source_depth": self.source_depth,
            "result_depth": self.result_depth,
            "source_weight": self.source_weight,
            "result_weight": self.result_weight,
            "source_peak_weight": self.source_peak_weight,
            "result_peak_weight": self.result_peak_weight,
            "source_defect": list(self.source_defect),
            "result_defect": list(self.result_defect),
            "duplicate_future": self.duplicate_future,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "edge_id": self.edge_id}

    @classmethod
    def from_data(cls, value: Mapping[str, object]) -> "ComponentEdge":
        """Decode one frozen edge while rechecking its content digest."""

        required_keys = {
            "schema", "source_future_id", "source_state_id",
            "result_future_id", "producer_result_state_id", "proposal_id",
            "directed_relation_id", "relation_family_id", "required_terms",
            "produced_terms", "owner_assignment", "source_depth",
            "result_depth", "source_weight", "result_weight",
            "source_peak_weight", "result_peak_weight", "source_defect",
            "result_defect", "duplicate_future", "edge_id",
        }
        _require(set(value) == required_keys
                 and value.get("schema")
                 == "plan20_literal_accepted_edge_v1",
                 "literal component edge fixture schema changed")
        required = tuple(_term_key_from_data(row)
                         for row in value["required_terms"])  # type: ignore[index]
        produced = tuple(_term_key_from_data(row)
                         for row in value["produced_terms"])  # type: ignore[index]
        owner_rows = tuple(
            (_term_key_from_data(row[0]), tuple(row[1]))
            for row in value["owner_assignment"]  # type: ignore[index]
        )
        return cls(
            str(value["source_future_id"]), str(value["source_state_id"]),
            str(value["result_future_id"]),
            str(value["producer_result_state_id"]),
            str(value["proposal_id"]), str(value["directed_relation_id"]),
            str(value["relation_family_id"]), required, produced, owner_rows,
            int(value["source_depth"]), int(value["result_depth"]),
            int(value["source_weight"]), int(value["result_weight"]),
            int(value["source_peak_weight"]),
            int(value["result_peak_weight"]),
            tuple(value["source_defect"]),  # type: ignore[arg-type]
            tuple(value["result_defect"]),  # type: ignore[arg-type]
            value["duplicate_future"],  # type: ignore[arg-type]
            str(value["edge_id"]),
        )


def _make_edge(parent: object, result: object, proposal: object,
               relation: object, duplicate: bool) -> ComponentEdge:
    required = tuple(row.term_key for row in relation.required_terms)
    produced = tuple(row.term_key for row in relation.produced_terms)
    owners = dict(proposal.matched_owner_assignment)
    owner_rows = tuple((key, tuple(owners[key])) for key in required)
    payload = {
        "schema": "plan20_literal_accepted_edge_v1",
        "source_future_id": parent.future_id,
        "source_state_id": parent.state.state_id,
        "result_future_id": result.future_id,
        "producer_result_state_id": result.state_id,
        "proposal_id": proposal.proposal_id,
        "directed_relation_id": relation.directed_id,
        "relation_family_id": relation.relation_id,
        "required_terms": [_term_key_data(row) for row in required],
        "produced_terms": [_term_key_data(row) for row in produced],
        "owner_assignment": [[_term_key_data(key), list(owners[key])]
                             for key in required],
        "source_depth": proposal.source_depth,
        "result_depth": proposal.result_depth,
        "source_weight": len(parent.state.terms),
        "result_weight": len(result.terms),
        "source_peak_weight": parent.state.peak_weight,
        "result_peak_weight": result.peak_weight,
        "source_defect": list(_defect_signature(parent.state)),
        "result_defect": list(_defect_signature(result)),
        "duplicate_future": duplicate,
    }
    return ComponentEdge(
        parent.future_id, parent.state.state_id, result.future_id,
        result.state_id, proposal.proposal_id, relation.directed_id,
        relation.relation_id, required, produced, owner_rows,
        proposal.source_depth, proposal.result_depth,
        len(parent.state.terms), len(result.terms),
        parent.state.peak_weight, result.peak_weight,
        _defect_signature(parent.state), _defect_signature(result),
        duplicate, stable_digest(payload),
    )


@dataclass(frozen=True, slots=True)
class LocalComponentReplay:
    entrances: tuple[object, ...]
    retained_states: tuple[object, ...]
    accepted_edges: tuple[ComponentEdge, ...]
    indexed_attempt_count: int
    disposition_histogram: tuple[tuple[str, int], ...]
    replay_sha256: str

    def to_data(self, *, include_edges: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "schema": "plan20_local_component_replay_v1",
            "entrance_count": len(self.entrances),
            "retained_state_count": len(self.retained_states),
            "depth_histogram": dict(sorted(Counter(
                state.relation_depth for state in self.retained_states
            ).items())),
            "weight_25_count": sum(len(state.terms) == 25
                                   for state in self.retained_states),
            "accepted_edge_count": len(self.accepted_edges),
            "duplicate_edge_count": sum(row.duplicate_future
                                        for row in self.accepted_edges),
            "indexed_attempt_count": self.indexed_attempt_count,
            "disposition_histogram": dict(self.disposition_histogram),
            "entrance_future_sha256": stable_digest([
                state.future_id for state in self.entrances
            ]),
            "retained_future_sha256": stable_digest([
                state.future_id for state in self.retained_states
            ]),
            "edge_sha256": stable_digest([
                row.to_data() for row in self.accepted_edges
            ]),
        }
        if include_edges:
            data["edges"] = [row.to_data() for row in self.accepted_edges]
        return {**data, "replay_sha256": self.replay_sha256}


@dataclass(frozen=True, slots=True)
class GlobalComponentReplay:
    """Materialized union of all 288 minimum-depth endpoint ancestries."""

    retained_states: tuple[object, ...]
    accepted_edges: tuple[ComponentEdge, ...]
    endpoint_future_ids: tuple[str, ...]
    replay_sha256: str

    @property
    def entrances(self) -> tuple[object, ...]:
        return tuple(row for row in self.retained_states
                     if row.relation_depth == 1)

    def to_data(self, *, include_edges: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "schema": "plan20_global_component_replay_v1",
            "state_count": len(self.retained_states),
            "depth_histogram": dict(sorted(Counter(
                row.relation_depth for row in self.retained_states
            ).items())),
            "edge_count": len(self.accepted_edges),
            "endpoint_count": len(self.endpoint_future_ids),
            "state_future_sha256": stable_digest([
                row.future_id for row in self.retained_states
            ]),
            "state_certificate_sha256": stable_digest([
                row.state_id for row in self.retained_states
            ]),
            "accepted_edge_sha256": stable_digest([
                row.to_data() for row in self.accepted_edges
            ]),
            "endpoint_future_sha256": stable_digest(
                list(self.endpoint_future_ids)
            ),
        }
        if include_edges:
            data["edges"] = [row.to_data() for row in self.accepted_edges]
        return {**data, "replay_sha256": self.replay_sha256}


def _replay_global_component(
    fixture: Mapping[str, object],
) -> GlobalComponentReplay:
    """Replay every frozen global ancestry state and literal accepted edge."""

    from u3_plan19_context import apply_named_relation, resolve_directed_relation

    raw = fixture.get("global_component")
    _require(type(raw) is dict, "global component ledger is absent")
    required = {
        "state_recipes", "accepted_edges", "endpoint_future_ids",
        "state_future_sha256", "accepted_edge_sha256",
    }
    _require(set(raw) == required,
             "global component ledger schema changed")
    recipes = raw["state_recipes"]
    raw_edges = raw["accepted_edges"]
    raw_endpoints = raw["endpoint_future_ids"]
    _require(type(recipes) is list and len(recipes) == 864
             and type(raw_edges) is list and len(raw_edges) == 576
             and type(raw_endpoints) is list and len(raw_endpoints) == 288,
             "global component ledger collections are malformed")
    replay_cache: dict[str, object] = {}
    state_rows = []
    for recipe in recipes:
        state = replay_recipe(recipe)
        replay_cache[stable_digest(recipe)] = state
        state_rows.append(state)
    states = tuple(sorted(state_rows, key=lambda row: row.future_id))
    state_by_future = {row.future_id: row for row in states}
    endpoints = tuple(raw_endpoints)
    _require(len(states) == len(state_by_future)
             and len(endpoints) == len(set(endpoints)) == 288
             and set(endpoints) <= set(state_by_future),
             "global component states/endpoints are missing or duplicated")
    _require(stable_digest([row.future_id for row in states])
             == raw["state_future_sha256"],
             "global component state order digest changed")

    edge_certificates = {}
    decoded_edges = []
    for bundle in raw_edges:
        _require(type(bundle) is dict and set(bundle) == {
            "edge", "source_recipe", "producer_result_recipe",
        }, "global accepted-edge certificate bundle is malformed")
        edge = ComponentEdge.from_data(bundle["edge"])

        def replay_bound(recipe: Mapping[str, object]) -> object:
            key = stable_digest(recipe)
            state = replay_cache.get(key)
            if state is None:
                state = replay_recipe(recipe)
                replay_cache[key] = state
            return state

        source_certificate = replay_bound(bundle["source_recipe"])
        producer_certificate = replay_bound(
            bundle["producer_result_recipe"]
        )
        _require(source_certificate.state_id == edge.source_state_id
                 and source_certificate.future_id == edge.source_future_id
                 and producer_certificate.state_id
                 == edge.producer_result_state_id
                 and producer_certificate.future_id == edge.result_future_id,
                 "global accepted-edge certificate recipes changed")
        decoded_edges.append(edge)
        edge_certificates[edge.edge_id] = (
            source_certificate, producer_certificate,
        )
    edges = tuple(sorted(decoded_edges, key=lambda row: row.edge_id))
    _require(len(edges) == len({row.edge_id for row in edges})
             and stable_digest(raw_edges)
             == raw["accepted_edge_sha256"],
             "global component accepted-edge ledger changed")
    for edge in edges:
        _require(edge.source_future_id in state_by_future
                 and edge.result_future_id in state_by_future,
                 "global accepted edge names an absent materialized state")
        canonical_source = state_by_future[edge.source_future_id]
        target = state_by_future[edge.result_future_id]
        source, producer = edge_certificates[edge.edge_id]
        relation = resolve_directed_relation(edge.directed_relation_id)
        _require(source.future_id == canonical_source.future_id
                 and source.terms == canonical_source.terms
                 and source.boundary_entries
                 == canonical_source.boundary_entries,
                 "global accepted edge source differs from retained future")
        _require(relation.relation_id == edge.relation_family_id,
                 "global accepted edge relation family changed")
        _require(tuple(row.term_key for row in relation.required_terms)
                 == edge.required_terms,
                 "global accepted edge required side changed")
        _require(tuple(row.term_key for row in relation.produced_terms)
                 == edge.produced_terms,
                 "global accepted edge produced side changed")
        result, reason = apply_named_relation(
            source, relation,
            expected_required_owners=dict(edge.owner_assignment),
            interaction_kind="descendant", interaction_id=edge.proposal_id,
        )
        _require(result is not None and reason == "applied"
                 and result.state_id == edge.producer_result_state_id
                 and result == producer
                 and result.future_id == target.future_id
                 and result.terms == target.terms
                 and result.boundary_entries == target.boundary_entries
                 and result.core_id == target.core_id
                 and len(source.terms) == edge.source_weight
                 and len(result.terms) == edge.result_weight
                 and source.peak_weight == edge.source_peak_weight
                 and result.peak_weight == edge.result_peak_weight
                 and _defect_signature(source) == edge.source_defect
                 and _defect_signature(result) == edge.result_defect,
                 "global accepted edge failed literal source-to-result replay")

    compact_rows = fixture.get("t25")
    _require(type(compact_rows) is list and len(compact_rows) == 288,
             "compact endpoint index lost one of the 288 tied endpoints")
    compact_by_future = {row.get("future"): row for row in compact_rows}
    _require(set(compact_by_future) == set(endpoints)
             and all(compact_state_recipe(state_by_future[future])
                     == compact_by_future[future] for future in endpoints),
             "compact endpoint index differs from materialized states")
    base = GlobalComponentReplay(
        states, edges, tuple(sorted(endpoints)), "0" * 64,
    )
    result = replace(base, replay_sha256=stable_digest(base.to_data()))
    _require(all(state_by_future[row].relation_depth == 3
                 and len(state_by_future[row].terms) == 25
                 and _defect_signature(state_by_future[row]) == (18, 18, 0)
                 for row in endpoints),
             "materialized global endpoint population changed")
    return result


@lru_cache(maxsize=1)
def replay_best_core() -> LocalComponentReplay:
    """Replay the 32-entry best raw core and retain every accepted edge."""

    from u3_plan18_terminals import compile_terminal_atlas
    from u3_plan19_context import apply_named_relation, merge_equivalent_states
    from u3_plan19_search import (
        RetainedState, _child_retained, _merge_retained, _proposal_order,
    )

    fixture = component_fixture()
    raw = fixture.get("local_entrances")
    _require(type(raw) is list and len(raw) == 32,
             "compact fixture lost the 32 best-core entrances")
    entrances = tuple(sorted((replay_recipe(row) for row in raw),
                             key=lambda row: row.future_id))
    _require(len({row.future_id for row in entrances}) == 32
             and {row.core_id for row in entrances} == {BEST_CORE_ID},
             "best-core entrance fixture is duplicated or crossed cores")
    states: dict[str, RetainedState] = {}
    search_rows = fixture.get("local_search_rows")
    _require(type(search_rows) is dict and len(search_rows) == 32,
             "compact fixture lost exact local search annotations")
    for state in entrances:
        search = search_rows.get(state.future_id)
        _require(type(search) is dict
                 and _valid_id(search.get("entrance_id")),
                 "local search annotation does not bind its entrance")
        retained = RetainedState(
            state, 1, (search["entrance_id"],),
            tuple(search["interaction_kinds"]),
            tuple(search["lift_tiers"]), tuple(search["action_ids"]),
            tuple(search["provenance_ids"]), (),
        )
        states[state.future_id] = retained
    relations = compile_terminal_atlas().directed_relations
    edges: list[ComponentEdge] = []
    dispositions: Counter[str] = Counter()
    attempts = 0
    for depth in (1, 2):
        frontier = tuple(sorted(
            (row for row in states.values() if row.minimum_depth == depth),
            key=lambda row: row.future_id,
        ))
        order, payload = _proposal_order(frontier, relations, depth)
        for proposal in order:
            attempts += 1
            parent, relation = payload[proposal.proposal_id]
            if proposal.source_class == "partial":
                dispositions["required_exact_source_partial"] += 1
                continue
            result, reason = apply_named_relation(
                parent.state, relation,
                expected_required_owners=dict(
                    proposal.matched_owner_assignment
                ),
                interaction_kind="descendant",
                interaction_id=proposal.proposal_id,
            )
            if result is None:
                dispositions[reason] += 1
                continue
            child = _child_retained(parent, result, proposal)
            old = states.get(child.future_id)
            edges.append(_make_edge(
                parent, result, proposal, relation, old is not None,
            ))
            states[child.future_id] = child if old is None else _merge_retained(
                old, child, merge_equivalent_states,
            )
            dispositions["merged_duplicate" if old is not None
                         else "retained"] += 1
    ordered_states = tuple(row.state for row in sorted(
        states.values(), key=lambda row: row.future_id,
    ))
    ordered_edges = tuple(sorted(edges, key=lambda row: row.edge_id))
    base = LocalComponentReplay(
        entrances, ordered_states, ordered_edges, attempts,
        tuple(sorted(dispositions.items())), "0" * 64,
    )
    digest = stable_digest(base.to_data())
    result = replace(base, replay_sha256=digest)
    _require(
        len(ordered_states) == 352 and attempts == 2_992
        and Counter(state.relation_depth for state in ordered_states)
        == Counter({1: 32, 2: 64, 3: 256})
        and len(ordered_edges) == 656
        and sum(row.duplicate_future for row in ordered_edges) == 336
        and sum(len(row.terms) == 25 for row in ordered_states) == 4,
        "best-core literal replay changed its measured population",
    )
    return result


@dataclass(frozen=True, slots=True)
class ReverseDag:
    endpoint_future_id: str
    entrance_future_ids: tuple[str, ...]
    vertex_future_ids: tuple[str, ...]
    edge_ids: tuple[str, ...]
    exact_dag_sha256: str
    isomorphism_signature: str

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan20_reverse_minimum_depth_dag_v1",
            "endpoint_future_id": self.endpoint_future_id,
            "entrance_future_ids": list(self.entrance_future_ids),
            "vertex_future_ids": list(self.vertex_future_ids),
            "edge_ids": list(self.edge_ids),
            "exact_dag_sha256": self.exact_dag_sha256,
            "isomorphism_signature": self.isomorphism_signature,
        }


def reverse_minimum_depth_dag(
    replay: LocalComponentReplay, endpoint_future_id: str,
) -> ReverseDag:
    """Collect all and only literal parents on minimum-depth accepted paths."""

    states = {row.future_id: row for row in replay.retained_states}
    _require(endpoint_future_id in states
             and states[endpoint_future_id].relation_depth == 3,
             "reverse DAG endpoint is not a retained depth-three state")
    incoming: dict[str, list[ComponentEdge]] = defaultdict(list)
    for edge in replay.accepted_edges:
        incoming[edge.result_future_id].append(edge)
    vertices = {endpoint_future_id}
    selected: dict[str, ComponentEdge] = {}
    queue = deque((endpoint_future_id,))
    while queue:
        target = queue.popleft()
        depth = states[target].relation_depth
        if depth == 1:
            continue
        parents = tuple(sorted(
            (row for row in incoming.get(target, ())
             if row.source_depth == depth - 1),
            key=lambda row: row.edge_id,
        ))
        _require(parents, "reverse minimum-depth DAG has an orphan vertex")
        for edge in parents:
            selected[edge.edge_id] = edge
            if edge.source_future_id not in vertices:
                vertices.add(edge.source_future_id)
                queue.append(edge.source_future_id)
    entrances = tuple(sorted(row for row in vertices
                             if states[row].relation_depth == 1))
    edge_rows = tuple(sorted(selected.values(), key=lambda row: row.edge_id))
    exact_payload = {
        "endpoint": endpoint_future_id,
        "vertices": sorted(vertices),
        "edges": [row.to_data() for row in edge_rows],
    }
    # Coordinate-free layered incidence invariant.  Exact equality is kept
    # separately, while this signature classifies the small three-level DAG.
    parent_rows = []
    for parent in sorted(row for row in vertices
                         if states[row].relation_depth == 2):
        incoming_rows = [row for row in edge_rows
                         if row.result_future_id == parent]
        outgoing_rows = [row for row in edge_rows
                         if row.source_future_id == parent]
        parent_rows.append((
            tuple(sorted((row.relation_family_id,
                          len(row.required_terms), len(row.produced_terms))
                         for row in incoming_rows)),
            tuple(sorted((row.relation_family_id,
                          len(row.required_terms), len(row.produced_terms))
                         for row in outgoing_rows)),
        ))
    iso_payload = {
        "schema": "plan20_layered_reverse_dag_isomorphism_v1",
        "depth_counts": [sum(states[row].relation_depth == depth
                             for row in vertices) for depth in (1, 2, 3)],
        "edge_depth_counts": [sum(row.source_depth == depth
                                  for row in edge_rows) for depth in (1, 2)],
        "parent_colored_degrees": sorted(parent_rows, key=repr),
        "entrance_outdegrees": sorted(sum(
            edge.source_future_id == entrance for edge in edge_rows
        ) for entrance in entrances),
    }
    return ReverseDag(
        endpoint_future_id, entrances, tuple(sorted(vertices)),
        tuple(row.edge_id for row in edge_rows), stable_digest(exact_payload),
        stable_digest(iso_payload),
    )


def accepted_edge_records(
    replay: LocalComponentReplay,
) -> tuple[object, ...]:
    """Project rich edges to the shared strict Plan-20 interchange schema."""

    from plan20_records import AcceptedEdgeRow
    from u3_plan19_context import resolve_directed_relation

    states = {row.future_id: row for row in replay.retained_states}
    fixture = component_fixture()
    search_rows = fixture["local_search_rows"]
    entrances: dict[str, set[str]] = {}
    producers: dict[str, set[str]] = {}
    for depth in (1, 2, 3):
        for future in sorted(row for row in states
                             if states[row].relation_depth == depth):
            if depth == 1:
                entrances[future] = {search_rows[future]["entrance_id"]}
                producers[future] = set()
                continue
            parents = [row for row in replay.accepted_edges
                       if row.result_future_id == future
                       and row.source_depth == depth - 1]
            entrances[future] = set().union(*(
                entrances[row.source_future_id] for row in parents
            ))
            producers[future] = set().union(*(
                producers[row.source_future_id] | {row.proposal_id}
                for row in parents
            ))

    output = []
    for edge in replay.accepted_edges:
        source = states[edge.source_future_id]
        result = states[edge.result_future_id]
        relation = resolve_directed_relation(edge.directed_relation_id)
        source_owner = stable_digest([
            [row.witness.term_sha256, list(row.owners)]
            for row in source.terms
        ])
        result_owner = stable_digest([
            [row.witness.term_sha256, list(row.owners)]
            for row in result.terms
        ])
        output.append(AcceptedEdgeRow(
            edge.source_future_id, edge.result_future_id,
            edge.source_state_id, edge.producer_result_state_id,
            edge.proposal_id, "exact_relation",
            tuple(sorted({row.term_sha256
                          for row in relation.required_terms})),
            tuple(sorted({row.term_sha256
                          for row in relation.produced_terms})),
            source_owner, result_owner, edge.source_depth,
            edge.result_depth, edge.source_weight, edge.result_weight,
            edge.result_peak_weight, stable_digest(list(
                source.boundary_entries
            )), stable_digest(source.defect.to_data()),
            stable_digest(result.defect.to_data()),
            tuple(sorted(entrances[edge.source_future_id])),
            tuple(sorted(set(source.action_ids))),
            tuple(sorted(producers[edge.source_future_id])),
            not edge.duplicate_future,
        ))
    return tuple(sorted(output, key=lambda row: row.edge_id))


@dataclass(frozen=True, slots=True)
class TiedEndpoint:
    state: object
    orbit_id: str
    orbit_size: int
    stabilizer_action_ids: tuple[str, ...]
    economy_relation_id: str
    economy_family_id: str
    economy_orientation: tuple[int, int]
    reverse_dag_sha256: str
    reverse_dag_isomorphism: str
    endpoint_id: str

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan20_tied_endpoint_v1",
            "future_id": self.state.future_id,
            "state_id": self.state.state_id,
            "core_id": self.state.core_id,
            "root_seed_columns": list(self.state.root_seed_columns),
            "weight": len(self.state.terms),
            "defect": list(_defect_signature(self.state)),
            "v_cells": list(self.state.defect.v_cells),
            "orbit_id": self.orbit_id,
            "orbit_size": self.orbit_size,
            "stabilizer_action_ids": list(self.stabilizer_action_ids),
            "economy_relation_id": self.economy_relation_id,
            "economy_family_id": self.economy_family_id,
            "economy_orientation": list(self.economy_orientation),
            "reverse_dag_sha256": self.reverse_dag_sha256,
            "reverse_dag_isomorphism": self.reverse_dag_isomorphism,
            "endpoint_id": self.endpoint_id,
        }


@dataclass(frozen=True, slots=True)
class HRootDagClosure:
    """Derived whole-certificate images of one reverse economy DAG."""

    endpoint_future_id: str
    action_rows: tuple[tuple[str, str, str, int, int], ...]
    orbit_endpoint_ids: tuple[str, ...]
    union_vertex_future_ids: tuple[str, ...]
    union_edge_image_ids: tuple[str, ...]
    stabilizer_action_ids: tuple[str, ...]
    closure_sha256: str

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan20_hroot_reverse_dag_closure_v1",
            "endpoint_future_id": self.endpoint_future_id,
            "action_rows": [list(row) for row in self.action_rows],
            "orbit_endpoint_ids": list(self.orbit_endpoint_ids),
            "union_vertex_future_ids": list(self.union_vertex_future_ids),
            "union_edge_image_ids": list(self.union_edge_image_ids),
            "stabilizer_action_ids": list(self.stabilizer_action_ids),
            "closure_sha256": self.closure_sha256,
        }


def close_reverse_dag_under_hroot(
    replay: object, dag: ReverseDag, *,
    expected_dags: Mapping[str, ReverseDag] | None = None,
) -> HRootDagClosure:
    """Act on literal factors/owners/relations and derive the DAG orbit."""

    from u3_plan17_orbits import derive_root_stabilizer, symmetry_id
    from u3_plan19_context import (
        _relation_by_sides, _transport_witness, apply_named_relation,
        resolve_directed_relation, transport_coordinate_state,
    )

    state_by_future = {row.future_id: row for row in replay.retained_states}
    edge_by_id = {row.edge_id: row for row in replay.accepted_edges}
    _require(set(dag.vertex_future_ids) <= set(state_by_future)
             and set(dag.edge_ids) <= set(edge_by_id),
             "reverse DAG closure lost literal states or edges")
    group = derive_root_stabilizer()
    action_rows = []
    all_vertices = set()
    all_edges = set()
    orbit_endpoints = set()
    image_digests = set()
    for element in group:
        action_id = symmetry_id(element)
        vertex_images = {}
        for future in dag.vertex_future_ids:
            image, reason = transport_coordinate_state(
                state_by_future[future], element,
            )
            _require(image is not None and reason == "applied",
                     "H_root failed on a reverse-DAG vertex")
            vertex_images[future] = image.future_id
            expected_v = tuple(sorted(
                element.cell_permutation()[cell]
                for cell in state_by_future[future].defect.v_cells
            ))
            _require(tuple(image.defect.v_cells) == expected_v,
                     "H_root transformed terms but not V cells")
        edge_images = []
        for edge_id in dag.edge_ids:
            edge = edge_by_id[edge_id]
            source_image, reason = transport_coordinate_state(
                state_by_future[edge.source_future_id], element,
            )
            _require(source_image is not None and reason == "applied",
                     "H_root failed on an accepted-edge source")
            old_relation = resolve_directed_relation(
                edge.directed_relation_id
            )
            required_image = tuple(sorted(
                (_transport_witness(row, element)
                 for row in old_relation.required_terms),
                key=lambda row: row.term_key,
            ))
            produced_image = tuple(sorted(
                (_transport_witness(row, element)
                 for row in old_relation.produced_terms),
                key=lambda row: row.term_key,
            ))
            relation = _relation_by_sides().get((
                tuple(row.term_key for row in required_image),
                tuple(row.term_key for row in produced_image),
            ))
            _require(relation is not None,
                     "H_root edge relation left the 516-row registry")
            result, reason = apply_named_relation(
                source_image, relation, interaction_kind="descendant",
                interaction_id=stable_digest({
                    "schema": "plan20_transformed_edge_application_v1",
                    "edge": edge.edge_id, "action": action_id,
                }),
            )
            _require(result is not None and reason == "applied"
                     and result.future_id
                     == vertex_images[edge.result_future_id],
                     "H_root accepted edge does not commute exactly")
            required_keys = {
                witness.term_key for witness in relation.required_terms
            }
            required_owners = tuple(
                (row.term_key, tuple(row.owners))
                for row in source_image.terms
                if row.term_key in required_keys
            )
            if expected_dags is None:
                edge_image = stable_digest({
                    "schema": "plan20_hroot_edge_image_v1",
                    "source": source_image.future_id,
                    "result": result.future_id,
                    "relation": relation.directed_id,
                    "required_owners": [
                        [_term_key_data(key), list(owners)]
                        for key, owners in required_owners
                    ],
                })
            else:
                candidates = tuple(row for row in replay.accepted_edges
                                   if row.source_future_id
                                   == source_image.future_id
                                   and row.result_future_id == result.future_id
                                   and row.directed_relation_id
                                   == relation.directed_id
                                   and row.owner_assignment
                                   == required_owners)
                _require(len(candidates) == 1,
                         "H_root edge image lacks one literal global edge")
                edge_image = candidates[0].edge_id
            edge_images.append(edge_image)
        image_endpoint = vertex_images[dag.endpoint_future_id]
        orbit_endpoints.add(image_endpoint)
        image_vertices = set(vertex_images.values())
        all_vertices |= image_vertices
        all_edges |= set(edge_images)
        if expected_dags is not None:
            expected = expected_dags.get(image_endpoint)
            _require(expected is not None
                     and image_vertices == set(expected.vertex_future_ids)
                     and set(edge_images) == set(expected.edge_ids),
                     "H_root image differs from its materialized member DAG")
        image_digest = stable_digest({
            "schema": "plan20_hroot_reverse_dag_image_v1",
            "endpoint": image_endpoint,
            "vertices": sorted(image_vertices),
            "edges": sorted(edge_images),
        })
        image_digests.add(image_digest)
        action_rows.append((
            action_id, image_endpoint, image_digest,
            len(image_vertices), len(edge_images),
        ))
    identity_action = symmetry_id(type(group[0]).identity())
    identity_images = [row[2] for row in action_rows
                       if row[0] == identity_action]
    _require(len(identity_images) == 1,
             "reverse DAG closure lost the identity action")
    stabilizer = [row[0] for row in action_rows
                  if row[2] == identity_images[0]]
    _require(len(image_digests) * len(stabilizer) == len(group)
             and len(image_digests) == len(orbit_endpoints),
             "whole-certificate reverse DAG orbit/stabilizer law failed")
    payload = {
        "schema": "plan20_hroot_reverse_dag_closure_v1",
        "endpoint_future_id": dag.endpoint_future_id,
        "action_rows": [list(row) for row in sorted(action_rows)],
        "orbit_endpoint_ids": sorted(orbit_endpoints),
        "union_vertex_future_ids": sorted(all_vertices),
        "union_edge_image_ids": sorted(all_edges),
        "stabilizer_action_ids": sorted(stabilizer),
    }
    return HRootDagClosure(
        dag.endpoint_future_id, tuple(sorted(action_rows)),
        tuple(sorted(orbit_endpoints)), tuple(sorted(all_vertices)),
        tuple(sorted(all_edges)), tuple(sorted(stabilizer)),
        stable_digest(payload),
    )


def _last_relation(state: object) -> object:
    from u3_plan19_context import resolve_directed_relation

    steps = tuple(state.steps)
    _require(steps and steps[-1].step_kind == "exact_relation"
             and len(steps[-1].operation_ids) == 1,
             "weight-25 endpoint has no literal final relation")
    return resolve_directed_relation(steps[-1].operation_ids[0])


@dataclass(frozen=True, slots=True)
class ComponentCampaign:
    local_replay: LocalComponentReplay
    global_replay: GlobalComponentReplay
    tied_endpoints: tuple[TiedEndpoint, ...]
    local_reverse_dags: tuple[ReverseDag, ...]
    global_reverse_dags: tuple[ReverseDag, ...]
    hroot_dag_closures: tuple[HRootDagClosure, ...]
    global_component_closures: tuple[HRootDagClosure, ...]
    tied_components: tuple[object, ...]
    source_component_memberships: tuple[
        tuple[str, tuple[str, ...]], ...
    ]
    h_root_order: int
    orbit_count: int
    component_count: int
    campaign_sha256: str

    def to_data(self, *, include_endpoints: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "schema": "plan20_component_campaign_v1",
            "fixture_sha256": FIXTURE_SHA256,
            "local_replay": self.local_replay.to_data(),
            "global_replay": self.global_replay.to_data(),
            "tied_endpoint_count": len(self.tied_endpoints),
            "tied_endpoint_sha256": stable_digest([
                row.to_data() for row in self.tied_endpoints
            ]),
            "local_reverse_dags": [row.to_data()
                                   for row in self.local_reverse_dags],
            "global_reverse_dag_count": len(self.global_reverse_dags),
            "global_reverse_dag_sha256": stable_digest([
                row.to_data() for row in self.global_reverse_dags
            ]),
            "hroot_dag_closures": [row.to_data()
                                    for row in self.hroot_dag_closures],
            "global_component_closures": [
                row.to_data() for row in self.global_component_closures
            ],
            "tied_components": [row.to_data()
                                for row in self.tied_components],
            "source_component_memberships": [
                {"source_future_id": future,
                 "component_ids": list(component_ids)}
                for future, component_ids
                in self.source_component_memberships
            ],
            "h_root_order": self.h_root_order,
            "orbit_count": self.orbit_count,
            "component_count": self.component_count,
        }
        if include_endpoints:
            data["tied_endpoints"] = [row.to_data()
                                      for row in self.tied_endpoints]
        return {**data, "campaign_sha256": self.campaign_sha256}


@lru_cache(maxsize=1)
def compile_component_campaign() -> ComponentCampaign:
    """Replay/classify all 288 ties and the full selected-core edge spine."""

    from u3_plan17_orbits import derive_root_stabilizer, symmetry_id

    fixture = component_fixture()
    _require(stable_digest(fixture) == FIXTURE_SHA256,
             "compact component fixture digest changed")
    global_replay = _replay_global_component(fixture)
    global_state_by_future = {
        row.future_id: row for row in global_replay.retained_states
    }
    states = tuple(global_state_by_future[row]
                   for row in global_replay.endpoint_future_ids)
    by_future = {row.future_id: row for row in states}
    _require(len(by_future) == 288 and all(
        len(row.terms) == 25 and _defect_signature(row) == (18, 18, 0)
        for row in states
    ), "replayed global tied frontier changed algebra or defect")

    global_dags = tuple(
        reverse_minimum_depth_dag(global_replay, row.future_id)
        for row in states
    )
    global_dag_by_future = {
        row.endpoint_future_id: row for row in global_dags
    }
    frozen_dags = fixture.get("global_dags")
    _require(type(frozen_dags) is dict and len(frozen_dags) == 288
             and set(frozen_dags) == set(global_dag_by_future)
             and all(global_dag_by_future[future].to_data() == value
                     for future, value in frozen_dags.items()),
             "materialized global reverse DAGs differ from frozen membership")
    used_vertices = {
        future for row in global_dags for future in row.vertex_future_ids
    }
    used_edges = {edge for row in global_dags for edge in row.edge_ids}
    _require(used_vertices == set(global_state_by_future)
             and used_edges
             == {row.edge_id for row in global_replay.accepted_edges},
             "global component ledger contains unused or missing ancestry")

    group = derive_root_stabilizer()
    _require(len(group) == 6, "derived H_root order changed")
    action_ids = {element: symmetry_id(element) for element in group}
    action_by_id = {value: key for key, value in action_ids.items()}
    unseen = set(by_future)
    orbit_by_future: dict[str, tuple[str, int, tuple[str, ...]]] = {}
    global_closures = []
    while unseen:
        source_id = min(unseen)
        closure = close_reverse_dag_under_hroot(
            global_replay, global_dag_by_future[source_id],
            expected_dags=global_dag_by_future,
        )
        global_closures.append(closure)
        images = {row[0]: row[1] for row in closure.action_rows}
        images_by_element = {
            action_by_id[action_id]: future
            for action_id, future in images.items()
        }
        orbit = closure.orbit_endpoint_ids
        stabilizer = closure.stabilizer_action_ids
        orbit_id = stable_digest({
            "schema": "plan20_whole_certificate_orbit_v1",
            "members": list(orbit),
            "action_table": sorted(images.items()),
        })
        for future in orbit:
            # If ``future = g(source)``, then applying ``h`` gives
            # ``h(g(source)) = (g.then(h))(source)``.  The six literal
            # transports above therefore determine every member's
            # stabilizer exactly; replaying all six factor transports a
            # second time at every member would add no evidence.
            representative = min(
                (element for element, image_future
                 in images_by_element.items() if image_future == future),
                key=lambda element: action_ids[element],
            )
            row_stabilizer = [
                action_ids[element] for element in group
                if images_by_element[representative.then(element)] == future
            ]
            orbit_by_future[future] = (
                orbit_id, len(orbit), tuple(sorted(row_stabilizer)),
            )
        unseen -= set(orbit)
    global_component_closures = tuple(sorted(
        global_closures, key=lambda row: row.endpoint_future_id,
    ))

    local = replay_best_core()
    local_ties = tuple(sorted(
        (row for row in local.retained_states if len(row.terms) == 25),
        key=lambda row: row.future_id,
    ))
    dags = tuple(reverse_minimum_depth_dag(local, row.future_id)
                 for row in local_ties)
    closures = tuple(close_reverse_dag_under_hroot(local, row)
                     for row in dags)
    dag_by_future = {row.endpoint_future_id: row for row in dags}

    endpoints = []
    for state in states:
        relation = _last_relation(state)
        orbit_id, orbit_size, stabilizer = orbit_by_future[state.future_id]
        live_dag = global_dag_by_future[state.future_id]
        local_dag = dag_by_future.get(state.future_id)
        if local_dag is not None:
            _require(live_dag.exact_dag_sha256
                     == local_dag.exact_dag_sha256
                     and live_dag.isomorphism_signature
                     == local_dag.isomorphism_signature,
                     "selected-core live DAG differs from frozen global DAG")
        payload = {
            "schema": "plan20_tied_endpoint_v1",
            "future_id": state.future_id, "state_id": state.state_id,
            "core_id": state.core_id,
            "root_seed_columns": list(state.root_seed_columns),
            "weight": 25, "defect": [18, 18, 0],
            "v_cells": list(state.defect.v_cells),
            "orbit_id": orbit_id, "orbit_size": orbit_size,
            "stabilizer_action_ids": list(stabilizer),
            "economy_relation_id": relation.directed_id,
            "economy_family_id": relation.relation_id,
            "economy_orientation": [len(relation.required_terms),
                                    len(relation.produced_terms)],
            "reverse_dag_sha256": live_dag.exact_dag_sha256,
            "reverse_dag_isomorphism": live_dag.isomorphism_signature,
        }
        endpoints.append(TiedEndpoint(
            state, orbit_id, orbit_size, stabilizer,
            relation.directed_id, relation.relation_id,
            (len(relation.required_terms), len(relation.produced_terms)),
            live_dag.exact_dag_sha256, live_dag.isomorphism_signature,
            stable_digest(payload),
        ))
    endpoint_rows = tuple(sorted(endpoints, key=lambda row: row.state.future_id))
    from plan20_records import TiedComponentRow

    components = []
    for orbit_id in sorted({row.orbit_id for row in endpoint_rows}):
        members = tuple(row for row in endpoint_rows
                        if row.orbit_id == orbit_id)
        representative = members[0]
        member_dags = tuple(global_dag_by_future[
            row.state.future_id
        ] for row in members)
        family_ids = {row.economy_family_id for row in members}
        orientations = {row.economy_orientation for row in members}
        dag_types = {row.reverse_dag_isomorphism for row in members}
        operation_ids = tuple(sorted({
            row.economy_relation_id for row in members
        }))
        _require(family_ids and dag_types and orientations == {(4, 1)},
                 "one H_root endpoint orbit split its economy decoration")
        family_orbit_id = stable_digest({
            "schema": "plan20_hroot_economy_family_orbit_v1",
            "literal_family_ids": sorted(family_ids),
            "directed_operation_ids": list(operation_ids),
        })
        dag_type_orbit_id = stable_digest({
            "schema": "plan20_hroot_dag_type_orbit_v1",
            "member_type_ids": sorted(dag_types),
        })
        vertex_ids = tuple(sorted({
            future for dag in member_dags
            for future in dag.vertex_future_ids
        }))
        edge_ids = tuple(sorted({
            edge for dag in member_dags for edge in dag.edge_ids
        }))
        entrance_ids = tuple(sorted({
            future for dag in member_dags
            for future in dag.entrance_future_ids
        }))
        components.append(TiedComponentRow(
            endpoint_future_ids=tuple(row.state.future_id
                                      for row in members),
            endpoint_state_ids=tuple(row.state.state_id for row in members),
            hroot_action_ids=tuple(sorted(action_ids.values())),
            stabilizer_action_ids=representative.stabilizer_action_ids,
            economy_family_id=family_orbit_id,
            economy_operation_ids=operation_ids,
            economy_orientation=1,
            dag_vertex_ids=vertex_ids, dag_edge_ids=edge_ids,
            entrance_future_ids=entrance_ids, minimal_depth=3,
            dag_type_sha256=dag_type_orbit_id,
            v_orbit_sha256=stable_digest(sorted(
                [list(row.state.defect.v_cells) for row in members]
            )),
        ))
    tied_components = tuple(sorted(components,
                                   key=lambda row: row.component_id))
    closure_by_members = {
        frozenset(row.orbit_endpoint_ids): row
        for row in global_component_closures
    }
    _require(len(closure_by_members) == len(global_component_closures)
             == len(tied_components)
             and all(frozenset(component.endpoint_future_ids)
                     in closure_by_members for component in tied_components),
             "global whole-DAG closures do not bind explicit components")
    global_component_closures = tuple(
        closure_by_members[frozenset(component.endpoint_future_ids)]
        for component in tied_components
    )
    memberships: dict[str, set[str]] = defaultdict(set)
    for component in tied_components:
        for future in component.dag_vertex_ids:
            memberships[future].add(component.component_id)
    source_memberships = tuple(
        (future, tuple(sorted(component_ids)))
        for future, component_ids in sorted(memberships.items())
    )
    _require(set(memberships) == set(global_state_by_future)
             and all(component_ids for _, component_ids
                     in source_memberships)
             and {future for component in tied_components
                  for future in component.endpoint_future_ids}
             == set(by_future),
             "explicit economy components omit a tied endpoint or source")
    base = ComponentCampaign(
        local, global_replay, endpoint_rows, dags, global_dags, closures,
        global_component_closures, tied_components, source_memberships,
        len(group),
        len({row.orbit_id for row in endpoint_rows}),
        len(tied_components), "0" * 64,
    )
    result = replace(base, campaign_sha256=stable_digest(base.to_data()))
    _require(
        {row.future_id for row in local_ties}
        <= {row.state.future_id for row in endpoint_rows}
        and all(row.economy_orientation == (4, 1)
                for row in endpoint_rows)
        and all(row.orbit_size * len(row.stabilizer_action_ids) == 6
                for row in endpoint_rows),
        "tied-frontier economy/orbit classification changed",
    )
    # Published best witness must be one literal final edge, never inferred
    # from a merged `mixed` annotation.
    best_edges = [row for row in local.accepted_edges
                  if row.proposal_id == BEST_ECONOMY_OPERATION_ID]
    _require(len(best_edges) == 1
             and best_edges[0].directed_relation_id
             == BEST_ECONOMY_RELATION_ID
             and best_edges[0].relation_family_id
             == BEST_ECONOMY_FAMILY_ID
             and best_edges[0].source_weight == 28
             and best_edges[0].result_weight == 25,
             "published best economy edge did not replay literally")
    return result


__all__ = [
    "ComponentCampaign", "ComponentEdge", "GlobalComponentReplay",
    "HRootDagClosure", "LocalComponentReplay", "Plan20ComponentError", "ReverseDag",
    "TiedEndpoint", "accepted_edge_records",
    "close_reverse_dag_under_hroot",
    "compile_component_campaign", "replay_best_core", "replay_recipe",
    "compact_state_recipe", "reverse_minimum_depth_dag", "state_recipe",
]
