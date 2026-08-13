#!/usr/bin/env python3
"""Demand obligations, exact ``G15+`` cones, and bounded coordinate closure.

This module owns Plan 16's Phase-2/3 boundary.  Its public records are kept
small enough for the quotient/width layer to consume without importing the
producer's internal indexes.  All endpoint identities use literal signed
``TermKey`` values; support columns are annotations only.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from gadget_universe import build_universe
from plan14_records import SparseEntries, negate_sparse
from transition_presentation import _atom_sign_system, load_primary_atoms
from u3_branch import stable_digest
from u3_deficit_atlas import exact_anchor_stabilizer
from u3_moves import BASE_CORNER, corner_embedding, corners
from u3_plan14_atoms import DECLARED_CORNERS
from u3_plan15_chart import (
    MAX_DERIVATION_DEPTH, ChartState, _junction_count, compile_charts,
)
from u3_plan15_grammar import (
    TermKey, _presentation_sides, compile_grammar,
)
from u3_plan15_signing import compile_targeted_signings
from u3_plan16_resume import (
    G15Production, apply_g15_forward, compile_g15_registry,
    extended_interface_registry,
)


MAX_CONE_TRANSITION_REPLAYS = 2_000_000
MAX_CONE_NEW_STATES = 250_000
MAX_ACTIVE_ENDPOINT_HYPERARCS = 25_000


class Plan16ConeError(ValueError):
    """A demand obligation, cone, transition, or widening row is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan16ConeError(message)


def _term_data(term: TermKey) -> list[object]:
    return [term[0], [list(row) for row in term[1]]]


def _terms_data(terms: Sequence[TermKey]) -> list[list[object]]:
    return [_term_data(term) for term in terms]


def _valid_id(value: object) -> bool:
    return (type(value) is str and len(value) == 64
            and all(character in "0123456789abcdef" for character in value))


def _canonical_term_tuple(values: Iterable[TermKey]) -> tuple[TermKey, ...]:
    return tuple(sorted(values))


def _cone_id(demand: TermKey) -> str:
    return stable_digest({
        "schema": "plan16_exact_demand_cone_v1",
        "demand": _term_data(demand),
    })


@lru_cache(maxsize=1)
def _g15_application_sides() -> Mapping[
    str, tuple[tuple[TermKey, ...], tuple[TermKey, ...]]
]:
    return {
        production.production_id: (
            production.required_terms, production.produced_terms,
        )
        for production in compile_g15_registry().productions
    }


@dataclass(frozen=True, slots=True)
class EntryObligation:
    """One raw or exactly deduplicated demand-incidence obligation."""

    obligation_id: str
    raw_incidence_ids: tuple[str, ...]
    relation_ids: tuple[str, ...]
    demand_term: TermKey
    demand_transport_ids: tuple[str, ...]
    required_terms: tuple[TermKey, ...]
    produced_terms: tuple[TermKey, ...]
    application_production_id: str
    source_posting_counts: tuple[tuple[TermKey, int], ...]
    joint_state_ids: tuple[str, ...]
    applicable_state_ids: tuple[str, ...]
    applicable_result_state_ids: tuple[str, ...]
    applicable_witnesses: tuple[tuple[str, str], ...]
    rejection_histogram: tuple[tuple[str, int], ...]
    base_disposition: str
    g15_disposition: str
    post_closure_disposition: str
    missing_terms: tuple[TermKey, ...]
    predecessor_production_ids: tuple[str, ...]
    cone_id: str
    orbit_id: str
    priority_class: str

    def __post_init__(self) -> None:
        _require(_valid_id(self.obligation_id)
                 and self.raw_incidence_ids
                 and all(_valid_id(value) for value in self.raw_incidence_ids)
                 and self.raw_incidence_ids
                 == tuple(sorted(set(self.raw_incidence_ids))),
                 "obligation ID or raw incidence membership is malformed")
        _require(self.relation_ids == tuple(sorted(set(self.relation_ids)))
                 and self.relation_ids
                 and all(_valid_id(value) for value in self.relation_ids),
                 "obligation relation provenance is malformed")
        _require(self.demand_transport_ids
                 == tuple(sorted(set(self.demand_transport_ids)))
                 and self.demand_transport_ids
                 and all(_valid_id(value)
                         for value in self.demand_transport_ids),
                 "obligation demand provenance is malformed")
        _require(self.required_terms == tuple(sorted(self.required_terms))
                 and self.required_terms
                 and self.produced_terms == tuple(sorted(self.produced_terms))
                 and self.produced_terms
                 and self.demand_term in self.produced_terms,
                 "obligation does not bind canonical AND sides to its demand")
        _require(
            _valid_id(self.application_production_id)
            and _g15_application_sides().get(
                self.application_production_id
            ) == (self.required_terms, self.produced_terms),
            "obligation application production ID does not bind exact sides",
        )
        _require(self.source_posting_counts == tuple(sorted(
            self.source_posting_counts, key=lambda row: row[0]
        )) and tuple(term for term, _ in self.source_posting_counts)
        == self.required_terms
        and all(type(count) is int and count >= 0
                for _, count in self.source_posting_counts),
                 "obligation source postings do not cover every prerequisite")
        _require(self.joint_state_ids
                 == tuple(sorted(set(self.joint_state_ids)))
                 and self.applicable_state_ids
                 == tuple(sorted(set(self.applicable_state_ids)))
                 and set(self.applicable_state_ids) <= set(self.joint_state_ids)
                 and len(self.applicable_result_state_ids)
                 == len(self.applicable_state_ids)
                 and self.applicable_witnesses
                 == tuple(sorted(set(self.applicable_witnesses)))
                 and tuple(row[0] for row in self.applicable_witnesses)
                 == self.applicable_state_ids
                 and tuple(row[1] for row in self.applicable_witnesses)
                 == self.applicable_result_state_ids
                 and (not self.joint_state_ids or not self.missing_terms)
                 and (not self.applicable_witnesses or not self.missing_terms)
                 and all(_valid_id(value) for value in self.joint_state_ids)
                 and all(_valid_id(value)
                         for value in self.applicable_result_state_ids),
                 "obligation joint/applicable state populations are malformed")
        _require(self.rejection_histogram
                 == tuple(sorted(self.rejection_histogram))
                 and all(type(reason) is str and reason and count > 0
                         for reason, count in self.rejection_histogram),
                 "obligation rejection histogram is malformed")
        _require(self.base_disposition in {
            "outside_base_relevant_alphabet",
            "base_sources_not_individually_reached",
            "base_sources_individually_reached_context_unknown",
            "base_direct_entry",
        }, "obligation base disposition is invalid")
        _require(self.g15_disposition in {
            "source_absent_structurally_in_g15",
            "sources_endpoint_reachable_but_unseen_before_frontier",
            "sources_exist_only_in_different_retained_contexts",
            "sources_coexist_context_guard_fails",
            "production_applies_but_outside_declared_bounds",
            "coordinate_applicable_demand_entry",
        }, "obligation G15+ disposition is invalid")
        _require(self.post_closure_disposition in {
            "source_absent_structurally_in_g15",
            "sources_endpoint_reachable_but_unseen_before_frontier",
            "sources_exist_only_in_different_retained_contexts",
            "sources_coexist_context_guard_fails",
            "production_applies_but_outside_declared_bounds",
            "coordinate_applicable_demand_entry",
        }, "obligation post-closure disposition is invalid")
        _require(
            (self.post_closure_disposition
             == "coordinate_applicable_demand_entry")
            == bool(self.applicable_witnesses),
            "obligation post-closure disposition lost witness semantics",
        )
        _require(self.missing_terms == tuple(sorted(self.missing_terms))
                 and set(self.missing_terms) <= set(self.required_terms),
                 "obligation missing-source cut is malformed")
        _require(self.predecessor_production_ids
                 == tuple(sorted(set(self.predecessor_production_ids)))
                 and all(_valid_id(value)
                         for value in self.predecessor_production_ids)
                 and _valid_id(self.cone_id) and _valid_id(self.orbit_id),
                 "obligation predecessor/cone/orbit binding is malformed")
        _require(self.priority_class in {
            "old_joint_context_unknown", "old_missing_individual_source",
            "old_outside_relevant_alphabet", "direct_control",
        }, "obligation priority class is invalid")

    @property
    def signature(self) -> tuple[object, ...]:
        return self.demand_term, self.required_terms, self.produced_terms

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        return {
            "obligation_id": self.obligation_id,
            "raw_incidence_ids": list(self.raw_incidence_ids),
            "relation_ids": list(self.relation_ids),
            "demand_transport_ids": list(self.demand_transport_ids),
            "demanded_column": self.demand_term[0],
            "required_columns": [row[0] for row in self.required_terms],
            "produced_columns": [row[0] for row in self.produced_terms],
            "application_production_id": self.application_production_id,
            "required_terms": (_terms_data(self.required_terms)
                               if include_terms else []),
            "produced_terms": (_terms_data(self.produced_terms)
                               if include_terms else []),
            "source_posting_counts": [
                {"term": _term_data(term), "state_count": count}
                for term, count in self.source_posting_counts
            ],
            "joint_state_count": len(self.joint_state_ids),
            "applicable_state_count": len(self.applicable_state_ids),
            "applicable_result_state_count": len(
                self.applicable_result_state_ids
            ),
            "applicable_result_state_ids": list(
                self.applicable_result_state_ids
            ),
            "applicable_witnesses": [
                {"source_state_id": source_id,
                 "result_state_id": result_id}
                for source_id, result_id in self.applicable_witnesses
            ],
            "rejection_histogram": dict(self.rejection_histogram),
            "base_disposition": self.base_disposition,
            "g15_disposition": self.g15_disposition,
            "post_closure_disposition": self.post_closure_disposition,
            "missing_terms": (_terms_data(self.missing_terms)
                              if include_terms else []),
            "missing_columns": [row[0] for row in self.missing_terms],
            "predecessor_production_ids": list(
                self.predecessor_production_ids
            ),
            "cone_id": self.cone_id,
            "orbit_id": self.orbit_id,
            "priority_class": self.priority_class,
        }


@dataclass(frozen=True, slots=True)
class ConeFrontier:
    """Inclusive first-unvisited coordinate transition in one demand cone."""

    reason: str
    round_index: int
    cone_id: str
    state_id: str
    state_ordinal: int
    priority_class: str
    production_id: str
    production_ordinal: int
    global_transition_count: int

    def __post_init__(self) -> None:
        _require(self.reason in {
            "transition_replay_subcap", "new_state_cap",
            "active_endpoint_hyperarc_cap",
        } and type(self.round_index) is int and self.round_index >= 0
        and _valid_id(self.cone_id) and _valid_id(self.state_id)
        and _valid_id(self.production_id)
        and type(self.state_ordinal) is int and self.state_ordinal >= 0
        and type(self.production_ordinal) is int
        and self.production_ordinal >= 0
        and self.priority_class in {
            "closes_missing_source", "produces_demand",
            "strict_decrease", "equal_complexity_bridge",
            "endpoint_hyperarc",
        } and type(self.global_transition_count) is int
        and self.global_transition_count >= 0,
                 "cone frontier is malformed")

    def to_data(self) -> dict[str, object]:
        return {
            "reason": self.reason,
            "round_index": self.round_index,
            "cone_id": self.cone_id,
            "state_id": self.state_id,
            "state_ordinal": self.state_ordinal,
            "priority_class": self.priority_class,
            "production_id": self.production_id,
            "production_ordinal": self.production_ordinal,
            "global_transition_count": self.global_transition_count,
            "convention": "inclusive_first_unvisited",
        }


@dataclass(frozen=True, slots=True)
class ConeTransition:
    """One literally replayed application occurrence in a demand agenda."""

    transition_id: str
    round_index: int
    cone_id: str
    source_state_id: str
    production_id: str
    result_state_id: str | None
    reason: str
    priority_class: str

    def __post_init__(self) -> None:
        _require(_valid_id(self.transition_id)
                 and _valid_id(self.cone_id)
                 and _valid_id(self.source_state_id)
                 and _valid_id(self.production_id)
                 and (self.result_state_id is None
                      or _valid_id(self.result_state_id))
                 and type(self.round_index) is int and self.round_index >= 0
                 and type(self.reason) is str and self.reason
                 and self.priority_class in {
                     "closes_missing_source", "produces_demand",
                     "strict_decrease", "equal_complexity_bridge",
                 }, "cone transition is malformed")

    def to_data(self) -> dict[str, object]:
        return {
            "transition_id": self.transition_id,
            "round_index": self.round_index,
            "cone_id": self.cone_id,
            "source_state_id": self.source_state_id,
            "production_id": self.production_id,
            "result_state_id": self.result_state_id,
            "reason": self.reason,
            "priority_class": self.priority_class,
        }


@dataclass(frozen=True, slots=True)
class ContextGuardWitness:
    """Replayable exact source context for one rejected obligation arrow."""

    witness_id: str
    obligation_id: str
    source_state_id: str
    production_id: str
    source_terms: tuple[TermKey, ...]
    source_boundary_entries: SparseEntries
    source_goal_pairs: tuple[tuple[int, int], ...]
    source_derivation_contexts: tuple[tuple[str, ...], ...]
    source_resource_columns: tuple[int, ...]
    live_required_terms: tuple[TermKey, ...]
    remaining_live_terms: tuple[TermKey, ...]
    exact_target_overlap_terms: tuple[TermKey, ...]
    target_collision_columns: tuple[int, ...]
    goal_overlap: tuple[int, ...]
    junction_term_count: int
    junction_component_count: int
    depth: int
    remaining_depth: int
    deficit: int
    remaining_deficit: int
    rejection_reason: str

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan16_context_guard_witness_v1",
            "obligation_id": self.obligation_id,
            "source_state_id": self.source_state_id,
            "production_id": self.production_id,
            "source_terms": _terms_data(self.source_terms),
            "source_boundary_entries": [
                list(row) for row in self.source_boundary_entries
            ],
            "source_goal_pairs": [list(row) for row in self.source_goal_pairs],
            "source_derivation_contexts": [
                list(row) for row in self.source_derivation_contexts
            ],
            "source_resource_columns": list(self.source_resource_columns),
            "live_required_terms": _terms_data(self.live_required_terms),
            "remaining_live_terms": _terms_data(self.remaining_live_terms),
            "exact_target_overlap_terms": _terms_data(
                self.exact_target_overlap_terms
            ),
            "target_collision_columns": list(self.target_collision_columns),
            "goal_overlap": list(self.goal_overlap),
            "junction_term_count": self.junction_term_count,
            "junction_component_count": self.junction_component_count,
            "depth": self.depth,
            "remaining_depth": self.remaining_depth,
            "deficit": self.deficit,
            "remaining_deficit": self.remaining_deficit,
            "rejection_reason": self.rejection_reason,
        }

    def __post_init__(self) -> None:
        _require(
            all(_valid_id(value) for value in (
                self.witness_id, self.obligation_id,
                self.source_state_id, self.production_id,
            ))
            and self.witness_id == stable_digest(self._payload()),
            "context guard witness identity does not replay",
        )
        _require(
            self.source_terms == tuple(sorted(self.source_terms))
            and self.source_goal_pairs == tuple(sorted(self.source_goal_pairs))
            and self.source_derivation_contexts == tuple(sorted(
                set(self.source_derivation_contexts),
                key=lambda row: (len(row), row),
            ))
            and self.source_resource_columns
            == tuple(sorted(set(self.source_resource_columns)))
            and self.live_required_terms
            == tuple(sorted(self.live_required_terms))
            and self.remaining_live_terms
            == tuple(sorted(self.remaining_live_terms))
            and self.exact_target_overlap_terms
            == tuple(sorted(self.exact_target_overlap_terms))
            and self.target_collision_columns
            == tuple(sorted(set(self.target_collision_columns)))
            and self.goal_overlap == tuple(sorted(set(self.goal_overlap))),
            "context guard witness exact source fields are noncanonical",
        )
        _require(
            bool(self.source_derivation_contexts)
            and all(
                type(context) is tuple and len(context) <= MAX_DERIVATION_DEPTH
                and all(_valid_id(value) for value in context)
                for context in self.source_derivation_contexts
            ),
            "context guard witness derivation contexts are malformed",
        )
        _require(
            set(self.live_required_terms) <= set(self.source_terms)
            and set(self.remaining_live_terms) <= set(self.source_terms)
            and set(self.exact_target_overlap_terms)
            <= set(self.remaining_live_terms)
            and type(self.junction_term_count) is int
            and self.junction_term_count >= 0
            and type(self.junction_component_count) is int
            and self.junction_component_count >= 0
            and type(self.depth) is int and 0 <= self.depth
            <= MAX_DERIVATION_DEPTH
            and self.remaining_depth == MAX_DERIVATION_DEPTH - self.depth
            # The declared forward domain caps savings, not expansions:
            # ``26 - |W| <= 3`` permits negative deficit for words with more
            # than 26 live terms.  ``remaining_deficit`` is therefore the
            # nonnegative savings headroom and may exceed three.
            and type(self.deficit) is int
            and self.deficit == 26 - len(self.source_terms)
            and self.deficit <= 3
            and type(self.remaining_deficit) is int
            and self.remaining_deficit == 3 - self.deficit
            and self.remaining_deficit >= 0
            and type(self.rejection_reason) is str
            and self.rejection_reason
            and self.rejection_reason != "applied",
            "context guard witness bounds or rejection are malformed",
        )

    def to_data(self) -> dict[str, object]:
        return {"witness_id": self.witness_id, **self._payload()}

    @classmethod
    def from_rejection(
        cls, obligation_id: str, state: ChartState,
        production: G15Production, rejection_reason: str,
    ) -> "ContextGuardWitness":
        live = set(state.terms)
        required = set(production.required_terms)
        produced = set(production.produced_terms)
        remaining = live - required
        remaining_columns = {column for column, _ in remaining}
        produced_columns = {column for column, _ in produced}
        old_goals = {
            goal for pair in state.goal_pairs for goal in pair
        }
        production_goals = set(
            () if production.goal_pair is None else production.goal_pair
        )
        values = {
            "obligation_id": obligation_id,
            "source_state_id": state.state_id,
            "production_id": production.production_id,
            "source_terms": tuple(state.terms),
            "source_boundary_entries": state.boundary_entries,
            "source_goal_pairs": tuple(state.goal_pairs),
            "source_derivation_contexts": tuple(
                state.derivation_contexts
            ),
            "source_resource_columns": tuple(state.resource_columns),
            "live_required_terms": tuple(sorted(live & required)),
            "remaining_live_terms": tuple(sorted(remaining)),
            "exact_target_overlap_terms": tuple(sorted(produced & remaining)),
            "target_collision_columns": tuple(sorted(
                produced_columns & remaining_columns
            )),
            "goal_overlap": tuple(sorted(production_goals & old_goals)),
            "junction_term_count": _junction_count(state.terms),
            "junction_component_count": state.junction_component_count,
            "depth": state.depth,
            "remaining_depth": MAX_DERIVATION_DEPTH - state.depth,
            "deficit": state.deficit,
            "remaining_deficit": 3 - state.deficit,
            "rejection_reason": rejection_reason,
        }
        payload = {
            "schema": "plan16_context_guard_witness_v1",
            "obligation_id": values["obligation_id"],
            "source_state_id": values["source_state_id"],
            "production_id": values["production_id"],
            "source_terms": _terms_data(values["source_terms"]),
            "source_boundary_entries": [
                list(row) for row in values["source_boundary_entries"]
            ],
            "source_goal_pairs": [
                list(row) for row in values["source_goal_pairs"]
            ],
            "source_derivation_contexts": [
                list(row) for row in values["source_derivation_contexts"]
            ],
            "source_resource_columns": list(
                values["source_resource_columns"]
            ),
            "live_required_terms": _terms_data(
                values["live_required_terms"]
            ),
            "remaining_live_terms": _terms_data(
                values["remaining_live_terms"]
            ),
            "exact_target_overlap_terms": _terms_data(
                values["exact_target_overlap_terms"]
            ),
            "target_collision_columns": list(
                values["target_collision_columns"]
            ),
            "goal_overlap": list(values["goal_overlap"]),
            "junction_term_count": values["junction_term_count"],
            "junction_component_count": values[
                "junction_component_count"
            ],
            "depth": values["depth"],
            "remaining_depth": values["remaining_depth"],
            "deficit": values["deficit"],
            "remaining_deficit": values["remaining_deficit"],
            "rejection_reason": values["rejection_reason"],
        }
        return cls(stable_digest(payload), **values)


@dataclass(frozen=True, slots=True)
class MissingInterfaceCut:
    """Smallest observed exact source conjunction still blocking a demand."""

    cut_id: str
    cone_id: str
    demand_term: TermKey
    missing_terms: tuple[TermKey, ...]
    obligation_ids: tuple[str, ...]
    predecessor_production_ids: tuple[str, ...]
    guard_profile: tuple[tuple[str, int], ...]
    joint_source_ids: tuple[str, ...]
    guard_witnesses: tuple[ContextGuardWitness, ...]
    guard_witness_set_sha256: str
    status: str

    def __post_init__(self) -> None:
        _require(_valid_id(self.cut_id) and _valid_id(self.cone_id)
                 and self.missing_terms == tuple(sorted(self.missing_terms))
                 and self.obligation_ids
                 == tuple(sorted(set(self.obligation_ids)))
                 and self.predecessor_production_ids
                 == tuple(sorted(set(self.predecessor_production_ids)))
                 and self.guard_profile == tuple(sorted(self.guard_profile))
                 and all(type(reason) is str and reason and count > 0
                         for reason, count in self.guard_profile)
                 and self.joint_source_ids
                 == tuple(sorted(set(self.joint_source_ids)))
                 and all(_valid_id(value) for value in self.joint_source_ids)
                 and self.guard_witnesses == tuple(sorted(
                     self.guard_witnesses,
                     key=lambda row: (
                         row.obligation_id, row.source_state_id,
                         row.production_id, row.witness_id,
                     ),
                 ))
                 and len({row.witness_id for row in self.guard_witnesses})
                 == len(self.guard_witnesses)
                 and {row.source_state_id for row in self.guard_witnesses}
                 <= set(self.joint_source_ids)
                 and Counter(row.rejection_reason
                             for row in self.guard_witnesses)
                 == Counter(dict(self.guard_profile))
                 and self.guard_witness_set_sha256 == stable_digest([
                     row.to_data() for row in self.guard_witnesses
                 ])
                 and self.status in {
                     "exact_source_cut", "joint_sources_context_guard",
                     "observed_frontier_cut", "no_incidence_obligation",
                 }, "missing interface cut is malformed")

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        return {
            "cut_id": self.cut_id,
            "cone_id": self.cone_id,
            "demanded_column": self.demand_term[0],
            "missing_columns": [row[0] for row in self.missing_terms],
            "missing_terms": (_terms_data(self.missing_terms)
                              if include_terms else []),
            "obligation_ids": list(self.obligation_ids),
            "predecessor_production_ids": list(
                self.predecessor_production_ids
            ),
            "guard_profile": dict(self.guard_profile),
            "joint_source_ids": list(self.joint_source_ids),
            "guard_witness_count": len(self.guard_witnesses),
            "guard_witnesses": [
                row.to_data() for row in self.guard_witnesses
            ],
            "guard_witness_set_sha256": self.guard_witness_set_sha256,
            "status": self.status,
        }


@dataclass(frozen=True, slots=True)
class DemandCone:
    """One endpoint cone and its bounded coordinate-applicability overlay."""

    cone_id: str
    demand_term: TermKey
    base_reachable: bool
    g15_reachable: bool
    active: bool
    endpoint_terms: tuple[TermKey, ...]
    production_ids: tuple[str, ...]
    seed_state_ids: tuple[str, ...]
    state_ids: tuple[str, ...]
    transition_ids: tuple[str, ...]
    obligation_ids: tuple[str, ...]
    hit_state_ids: tuple[str, ...]
    frontier: ConeFrontier | None
    missing_cut: MissingInterfaceCut | None

    def __post_init__(self) -> None:
        _require(_valid_id(self.cone_id)
                 and self.cone_id == _cone_id(self.demand_term)
                 and type(self.base_reachable) is bool
                 and type(self.g15_reachable) is bool
                 and type(self.active) is bool
                 and self.active == self.g15_reachable,
                 "demand cone identity or reachability flags are malformed")
        for label, values in (
            ("endpoint terms", self.endpoint_terms),
            ("production IDs", self.production_ids),
            ("seed state IDs", self.seed_state_ids),
            ("state IDs", self.state_ids),
            ("transition IDs", self.transition_ids),
            ("obligation IDs", self.obligation_ids),
            ("hit state IDs", self.hit_state_ids),
        ):
            _require(values == tuple(sorted(set(values))),
                     f"demand cone {label} are duplicated or noncanonical")
        _require(set(self.seed_state_ids) <= set(self.state_ids)
                 and set(self.hit_state_ids) <= set(self.state_ids)
                 and (self.frontier is None
                      or self.frontier.cone_id == self.cone_id)
                 and (self.missing_cut is None
                      or self.missing_cut.cone_id == self.cone_id),
                 "demand cone state/frontier/cut binding is malformed")

    @property
    def complete(self) -> bool:
        return self.active and self.frontier is None

    @property
    def status(self) -> str:
        if not self.active:
            return "inactive_endpoint_unreachable"
        if self.frontier is not None:
            return "unknown_frontier"
        if self.hit_state_ids:
            return "complete_with_coordinate_hit"
        return "complete_no_coordinate_hit_in_declared_cone"

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        return {
            "cone_id": self.cone_id,
            "demanded_column": self.demand_term[0],
            "demand_term": (_term_data(self.demand_term)
                            if include_terms else []),
            "status": self.status,
            "base_reachable": self.base_reachable,
            "g15_reachable": self.g15_reachable,
            "active": self.active,
            "endpoint_term_count": len(self.endpoint_terms),
            "production_count": len(self.production_ids),
            "seed_state_count": len(self.seed_state_ids),
            "state_count": len(self.state_ids),
            "transition_count": len(self.transition_ids),
            "obligation_count": len(self.obligation_ids),
            "coordinate_hit_count": len(self.hit_state_ids),
            "frontier": None if self.frontier is None else self.frontier.to_data(),
            "missing_cut": (None if self.missing_cut is None else
                            self.missing_cut.to_data(include_terms=include_terms)),
        }


@dataclass(frozen=True, slots=True)
class WideningShell:
    """Read-only support-level sizing for one possible Plan-17 shell."""

    shell_id: str
    relation_weight: int
    overlap_type: str
    corner_count: int
    incident_record_count: int
    unique_support_count: int
    one_demand_record_count: int
    two_demand_record_count: int
    support_direct_entry_count: int
    orbit_count: int
    sign_variable_histogram: tuple[tuple[int, int], ...]
    sign_system_histogram: tuple[tuple[tuple[int, int, int], int], ...]
    estimated_sign_class_count: int
    support_covered_cut_ids: tuple[str, ...]
    affine_signings_enumerated: bool = False

    def __post_init__(self) -> None:
        _require(self.shell_id in {
            "weight4_221", "weight3_211", "weight4_211",
        } and self.relation_weight in {3, 4}
        and self.overlap_type in {"221", "211"}
        and self.corner_count in {6, 12},
                 "widening shell type is malformed")
        integers = (
            self.incident_record_count, self.unique_support_count,
            self.one_demand_record_count, self.two_demand_record_count,
            self.support_direct_entry_count, self.orbit_count,
            self.estimated_sign_class_count,
        )
        _require(all(type(value) is int and value >= 0 for value in integers)
                 and self.incident_record_count
                 == self.one_demand_record_count
                 + self.two_demand_record_count
                 and self.unique_support_count <= self.incident_record_count
                 and self.support_direct_entry_count
                 <= self.incident_record_count
                 and self.orbit_count <= self.unique_support_count,
                 "widening shell population accounting is malformed")
        _require(self.sign_variable_histogram
                 == tuple(sorted(self.sign_variable_histogram))
                 and sum(count for _, count in self.sign_variable_histogram)
                 == self.incident_record_count
                 and self.sign_system_histogram
                 == tuple(sorted(self.sign_system_histogram))
                 and sum(count for _, count in self.sign_system_histogram)
                 == self.incident_record_count,
                 "widening signing-workload histograms are malformed")
        _require(self.support_covered_cut_ids
                 == tuple(sorted(set(self.support_covered_cut_ids)))
                 and self.affine_signings_enumerated is False,
                 "widening control overclaims sign enumeration")

    def to_data(self) -> dict[str, object]:
        return {
            "shell_id": self.shell_id,
            "relation_weight": self.relation_weight,
            "overlap_type": self.overlap_type,
            "corner_count": self.corner_count,
            "incident_record_count": self.incident_record_count,
            "unique_support_count": self.unique_support_count,
            "one_demand_record_count": self.one_demand_record_count,
            "two_demand_record_count": self.two_demand_record_count,
            "support_direct_entry_count": self.support_direct_entry_count,
            "orbit_count": self.orbit_count,
            "sign_variable_histogram": dict(self.sign_variable_histogram),
            "sign_system_histogram": [
                {"variables": shape[0], "rank": shape[1],
                 "nullity": shape[2], "record_count": count}
                for shape, count in self.sign_system_histogram
            ],
            "estimated_sign_class_count": self.estimated_sign_class_count,
            "support_covered_cut_count": len(self.support_covered_cut_ids),
            "support_covered_cut_ids": list(self.support_covered_cut_ids),
            "affine_signings_enumerated": False,
            "direct_entry_authority": "support_level_negative_control_only",
        }


@dataclass(frozen=True, slots=True)
class WideningCalibration:
    shells: tuple[WideningShell, ...]
    calibration_sha256: str

    def __post_init__(self) -> None:
        _require(tuple(row.shell_id for row in self.shells)
                 == ("weight4_221", "weight3_211", "weight4_211")
                 and _valid_id(self.calibration_sha256),
                 "widening calibration shell order or digest is malformed")

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan16_support_widening_calibration",
            "status": "complete_without_affine_sign_enumeration",
            "scope": "support_projection_only",
            "coordinate_applicability_claimed": False,
            "shells": [row.to_data() for row in self.shells],
            "calibration_sha256": self.calibration_sha256,
            "affine_signings_enumerated": False,
        }


@dataclass(frozen=True, slots=True)
class ConeAtlas:
    """Public Phase-2/3 artifact consumed by quotient and width analysis."""

    obligations: tuple[EntryObligation, ...]
    unique_obligations: tuple[EntryObligation, ...]
    cones: tuple[DemandCone, ...]
    overlay_states: tuple[ChartState, ...]
    transitions: tuple[ConeTransition, ...]
    frontiers: tuple[ConeFrontier, ...]
    widening: WideningCalibration
    base_forward_terms: tuple[TermKey, ...]
    g15_forward_terms: tuple[TermKey, ...]
    active_production_ids: tuple[str, ...]
    transition_replay_cap: int
    new_state_cap: int
    hyperarc_cap: int
    atlas_sha256: str

    def __post_init__(self) -> None:
        _require(len(self.obligations) == 1_440
                 and len({row.raw_incidence_ids[0]
                          for row in self.obligations}) == 1_440,
                 "cone atlas lost a raw Plan-15 incidence")
        _require(self.unique_obligations == tuple(sorted(
            self.unique_obligations, key=lambda row: row.obligation_id
        )) and len({row.signature for row in self.unique_obligations})
        == len(self.unique_obligations),
                 "cone atlas exact obligation deduplication is malformed")
        _require(len(self.cones) == 96
                 and self.cones == tuple(sorted(
                     self.cones, key=lambda row: row.demand_term
                 )) and len({row.demand_term for row in self.cones}) == 96,
                 "cone atlas does not cover all exact demands")
        _require(self.overlay_states == tuple(sorted(
            self.overlay_states, key=lambda row: row.state_id
        )) and len({row.application_key for row in self.overlay_states})
        == len(self.overlay_states),
                 "cone overlay states are duplicated or noncanonical")
        _require(self.frontiers == tuple(sorted(
            self.frontiers, key=lambda row: row.cone_id
        )) and {row.cone_id for row in self.frontiers}
        == {row.cone_id for row in self.cones if row.frontier is not None},
                 "cone atlas frontier index is incomplete")
        _require(len(self.transitions) <= self.transition_replay_cap
                 and len(self.overlay_states) - 100_000 <= self.new_state_cap
                 and len(self.active_production_ids) <= self.hyperarc_cap
                 and _valid_id(self.atlas_sha256),
                 "cone atlas exceeds a frozen finite ceiling")

    @property
    def exact_overlay_states(self) -> tuple[ChartState, ...]:
        return self.overlay_states

    @property
    def complete(self) -> bool:
        return not self.frontiers

    @property
    def status(self) -> str:
        return "complete" if self.complete else "unknown_frontier"

    @property
    def obligation_by_signature(self) -> Mapping[
        tuple[object, ...], EntryObligation
    ]:
        return {row.signature: row for row in self.unique_obligations}

    @property
    def obligations_by_demand(self) -> Mapping[TermKey, tuple[EntryObligation, ...]]:
        output: dict[TermKey, list[EntryObligation]] = {}
        for row in self.unique_obligations:
            output.setdefault(row.demand_term, []).append(row)
        return {key: tuple(sorted(values, key=lambda row: row.obligation_id))
                for key, values in output.items()}

    @property
    def state_by_id(self) -> Mapping[str, ChartState]:
        return {row.state_id: row for row in self.overlay_states}

    @property
    def transition_by_id(self) -> Mapping[str, ConeTransition]:
        return {row.transition_id: row for row in self.transitions}

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        base_dispositions = Counter(
            row.base_disposition for row in self.obligations
        )
        g15_dispositions = Counter(
            row.post_closure_disposition for row in self.obligations
        )
        rejection_histogram = Counter(
            transition.reason for transition in self.transitions
            if transition.result_state_id is None
        )
        application_result_ids = {
            result_id for row in self.unique_obligations
            for result_id in row.applicable_result_state_ids
        }
        retained_hit_cones = {
            row.cone_id for row in self.cones if row.hit_state_ids
        }
        witnessed_entry_cones = {
            row.cone_id for row in self.unique_obligations
            if row.applicable_witnesses
        }
        return {
            "kind": "plan16_exact_demand_cone_atlas",
            "status": self.status,
            "raw_obligation_count": len(self.obligations),
            "unique_obligation_count": len(self.unique_obligations),
            "obligation_orbit_count": len({row.orbit_id
                                             for row in self.obligations}),
            "base_disposition_counts": dict(sorted(base_dispositions.items())),
            "g15_disposition_counts": dict(sorted(g15_dispositions.items())),
            "pre_closure_g15_disposition_counts": dict(sorted(Counter(
                row.g15_disposition for row in self.obligations
            ).items())),
            "demand_cone_count": len(self.cones),
            "base_reachable_demand_count": sum(
                row.base_reachable for row in self.cones
            ),
            "g15_reachable_demand_count": sum(
                row.g15_reachable for row in self.cones
            ),
            "learned_promoted_demand_count": sum(
                row.g15_reachable and not row.base_reachable
                for row in self.cones
            ),
            "active_cone_count": sum(row.active for row in self.cones),
            "complete_active_cone_count": sum(
                row.complete for row in self.cones
            ),
            "coordinate_hit_cone_count": sum(
                bool(row.hit_state_ids) for row in self.cones
            ),
            "coordinate_entry_cone_count": len(
                retained_hit_cones | witnessed_entry_cones
            ),
            "coordinate_entry_cone_ids": sorted(
                retained_hit_cones | witnessed_entry_cones
            ),
            "coordinate_entry_witness_result_count": len(
                application_result_ids
            ),
            "coordinate_entry_witness_count": sum(
                len(row.applicable_witnesses)
                for row in self.unique_obligations
            ),
            "coordinate_entry_witness_cone_count": len(
                witnessed_entry_cones
            ),
            "base_forward_term_count": len(self.base_forward_terms),
            "g15_forward_term_count": len(self.g15_forward_terms),
            "active_endpoint_hyperarc_count": len(
                self.active_production_ids
            ),
            "overlay_state_count": len(self.overlay_states),
            "new_overlay_state_count": len(self.overlay_states) - 100_000,
            "transition_replay_count": len(self.transitions),
            "transition_rejection_histogram": dict(sorted(
                rejection_histogram.items()
            )),
            "frontier_count": len(self.frontiers),
            "caps": {
                "transition_replays": self.transition_replay_cap,
                "new_states": self.new_state_cap,
                "active_hyperarcs": self.hyperarc_cap,
            },
            "obligation_set_sha256": stable_digest(
                [row.obligation_id for row in self.obligations]
            ),
            "unique_obligation_set_sha256": stable_digest(
                [row.obligation_id for row in self.unique_obligations]
            ),
            "coordinate_entry_witness_set_sha256": stable_digest([
                {"obligation_id": row.obligation_id,
                 "application_production_id": (
                     row.application_production_id
                 ),
                 "witnesses": [list(pair)
                               for pair in row.applicable_witnesses]}
                for row in self.unique_obligations
            ]),
            "cone_set_sha256": stable_digest([
                {"cone_id": row.cone_id,
                 "productions": list(row.production_ids),
                 "states": list(row.state_ids),
                 "hits": list(row.hit_state_ids),
                 "transitions": list(row.transition_ids),
                 "frontier": (None if row.frontier is None
                              else row.frontier.to_data()),
                 "cut": (None if row.missing_cut is None
                         else row.missing_cut.cut_id)}
                for row in self.cones
            ]),
            "overlay_state_set_sha256": stable_digest(
                [row.state_id for row in self.overlay_states]
            ),
            "transition_set_sha256": stable_digest(
                [row.transition_id for row in self.transitions]
            ),
            "widening": self.widening.to_data(),
            "atlas_sha256": self.atlas_sha256,
            "obligations": ([row.to_data(include_terms=True)
                             for row in self.obligations]
                            if include_rows else []),
            "unique_obligations": ([row.to_data(include_terms=True)
                                    for row in self.unique_obligations]
                                   if include_rows else []),
            "cones": [row.to_data(include_terms=include_rows)
                      for row in self.cones],
            "transitions": ([row.to_data() for row in self.transitions]
                            if include_rows else []),
        }


def _endpoint_forward(
    productions: Sequence[G15Production], root: Sequence[TermKey],
    *, depth: int = 4,
) -> tuple[tuple[TermKey, ...], tuple[tuple[TermKey, ...], ...]]:
    """Bounded all-required-source endpoint closure."""

    seen = set(root)
    layers = []
    for _ in range(depth):
        added = {
            term
            for production in productions
            if set(production.required_terms) <= seen
            for term in production.produced_terms
            if term not in seen
        }
        layer = tuple(sorted(added))
        layers.append(layer)
        seen.update(added)
    return tuple(sorted(seen)), tuple(layers)


def _reverse_terms(
    productions: Sequence[G15Production], demand: TermKey,
    *, depth: int = 4,
) -> tuple[TermKey, ...]:
    seen = {demand}
    for _ in range(depth):
        added = {
            term
            for production in productions
            if set(production.produced_terms) & seen
            for term in production.required_terms
            if term not in seen
        }
        seen.update(added)
    return tuple(sorted(seen))


def _state_ids(
    states: Iterable[ChartState],
) -> dict[tuple[object, ...], str]:
    """Compute each expensive content ID once per exact application key."""

    return {state.application_key: state.state_id for state in states}


def _posting_index(
    states: Iterable[ChartState],
    state_ids: Mapping[tuple[object, ...], str] | None = None,
) -> dict[TermKey, set[str]]:
    rows = tuple(states)
    ids = _state_ids(rows) if state_ids is None else state_ids
    output: dict[TermKey, set[str]] = defaultdict(set)
    for state in rows:
        state_id = ids[state.application_key]
        for term in state.terms:
            output[term].add(state_id)
    return output


def _joint_postings(
    required: Sequence[TermKey], postings: Mapping[TermKey, set[str]],
) -> tuple[str, ...]:
    rows = [postings.get(term, set()) for term in required]
    if not rows or any(not row for row in rows):
        return ()
    return tuple(sorted(set.intersection(*(set(row) for row in rows))))


def _smallest_missing_terms(
    required: tuple[TermKey, ...], postings: Mapping[TermKey, set[str]],
) -> tuple[TermKey, ...]:
    candidates = set().union(*(postings.get(term, set()) for term in required))
    if not candidates:
        return required
    by_state: dict[str, set[TermKey]] = defaultdict(set)
    for term in required:
        for state_id in postings.get(term, set()):
            by_state[state_id].add(term)
    return min(
        (tuple(sorted(set(required) - present))
         for present in by_state.values()),
        key=lambda row: (len(row), row),
    )


def _transform_term_key(term: TermKey, element: object) -> TermKey:
    column, entries = term
    permutation = element.cell_permutation()
    return (
        element.column_image(column),
        tuple(sorted((permutation[cell], coefficient)
                     for cell, coefficient in entries)),
    )


def _obligation_orbit_id(
    demand: TermKey, required: tuple[TermKey, ...],
    produced: tuple[TermKey, ...],
) -> str:
    images = []
    for element in exact_anchor_stabilizer():
        images.append((
            _transform_term_key(demand, element),
            tuple(sorted(_transform_term_key(term, element)
                         for term in required)),
            tuple(sorted(_transform_term_key(term, element)
                         for term in produced)),
        ))
    canonical = min(images)
    return stable_digest({
        "schema": "plan16_entry_obligation_stabilizer_orbit_v1",
        "demand": _term_data(canonical[0]),
        "required": _terms_data(canonical[1]),
        "produced": _terms_data(canonical[2]),
    })


def _obligation_id(
    demand: TermKey, required: tuple[TermKey, ...],
    produced: tuple[TermKey, ...], *, raw_incidence_id: str | None = None,
) -> str:
    return stable_digest({
        "schema": ("plan16_raw_entry_obligation_v1"
                   if raw_incidence_id is not None
                   else "plan16_unique_entry_obligation_v1"),
        "raw_incidence_id": raw_incidence_id,
        "demand": _term_data(demand),
        "required": _terms_data(required),
        "produced": _terms_data(produced),
    })


def _old_priority(
    required: tuple[TermKey, ...], base_alphabet: set[TermKey],
    retained_terms: set[TermKey], direct: bool,
) -> tuple[str, str]:
    if direct:
        return "base_direct_entry", "direct_control"
    if not set(required) <= base_alphabet:
        return (
            "outside_base_relevant_alphabet",
            "old_outside_relevant_alphabet",
        )
    if set(required) <= retained_terms:
        return (
            "base_sources_individually_reached_context_unknown",
            "old_joint_context_unknown",
        )
    return (
        "base_sources_not_individually_reached",
        "old_missing_individual_source",
    )


def _priority_rank(priority: str) -> int:
    return {
        "old_joint_context_unknown": 0,
        "old_missing_individual_source": 1,
        "old_outside_relevant_alphabet": 2,
        "direct_control": 3,
    }[priority]


def _arrow_priority(
    production: G15Production, demand: TermKey,
    missing_sources: set[TermKey],
) -> tuple[int, str]:
    produced = set(production.produced_terms)
    if produced & missing_sources:
        return 0, "closes_missing_source"
    if demand in produced:
        return 1, "produces_demand"
    if (production.priority_class == "strict_decrease"
            or production.deficit > 0):
        return 2, "strict_decrease"
    return 3, "equal_complexity_bridge"


def _live_missing_sources(
    obligations: Sequence[EntryObligation],
    postings: Mapping[TermKey, set[str]],
) -> frozenset[TermKey]:
    """Recompute obligation cuts from the currently retained exact states."""

    missing = set()
    for obligation in obligations:
        if _joint_postings(obligation.required_terms, postings):
            continue
        missing.update(_smallest_missing_terms(
            obligation.required_terms, postings,
        ))
    return frozenset(missing)


def _literal_demand_hit_ids(
    demand: TermKey, candidate_ids: Iterable[str],
    state_by_id: Mapping[str, ChartState],
) -> tuple[str, ...]:
    """Return exactly the retained candidate states containing ``demand``."""

    return tuple(sorted({
        state_id for state_id in candidate_ids
        if state_id in state_by_id
        and demand in set(state_by_id[state_id].terms)
    }))


def _next_priority_candidate(
    candidates: Sequence[G15Production], demand: TermKey,
    obligations: Sequence[EntryObligation],
    postings: Mapping[TermKey, set[str]],
    processed_depths: Mapping[tuple[str, str], int],
    state: ChartState, state_id: str,
) -> tuple[int, G15Production, str] | None:
    """Select the deterministic next pair under the current live cuts."""

    missing = set(_live_missing_sources(obligations, postings))
    ordered = sorted(candidates, key=lambda row: (
        _arrow_priority(row, demand, missing)[0], row.production_id,
    ))
    for ordinal, production in enumerate(ordered):
        if _pair_requires_replay(
            processed_depths, state, production.production_id,
            state_id=state_id,
        ):
            return ordinal, production, _arrow_priority(
                production, demand, missing,
            )[1]
    return None


def _gf2_rank(equations: Sequence[tuple[int, int]]) -> int:
    basis: dict[int, int] = {}
    for row, _ in equations:
        value = row
        while value:
            pivot = value.bit_length() - 1
            if pivot not in basis:
                basis[pivot] = value
                break
            value ^= basis[pivot]
    return len(basis)


def _support_orbit_key(
    support: tuple[int, ...], group: Sequence[object],
) -> tuple[int, ...]:
    return min(tuple(sorted(element.column_image(column)
                            for column in support))
               for element in group)


def _compile_widening_shell(
    shell_id: str, relation_weight: int, overlap_type: str,
    shell_corners: Sequence[object], demand_terms: Sequence[TermKey],
    cuts: Sequence[MissingInterfaceCut],
) -> WideningShell:
    atoms = load_primary_atoms()
    low, high = ((0, 3_000) if relation_weight == 3
                 else (3_000, len(atoms)))
    demand_columns = {column for column, _ in demand_terms}
    root_columns = set(compile_grammar().root_terms)
    root_support = {column for column, _ in root_columns}
    group = exact_anchor_stabilizer()
    gadgets, *_ = build_universe(2, cap=2)
    sign_cache: dict[int, tuple[int, int, int, int]] = {}
    hit_histogram: Counter[int] = Counter()
    variable_histogram: Counter[int] = Counter()
    sign_system_histogram: Counter[tuple[int, int, int]] = Counter()
    supports: set[tuple[int, ...]] = set()
    orbit_keys = set()
    records: list[tuple[tuple[int, ...], tuple[int, ...]]] = []
    direct = 0
    estimated_classes = 0
    for corner in shell_corners:
        embedding = corner_embedding(corner)
        for atom_index in range(low, high):
            support = tuple(sorted(embedding[index]
                                   for index in atoms[atom_index]))
            hits = set(support) & demand_columns
            if not hits:
                continue
            _require(len(hits) in {1, 2},
                     "widening atom touches more than two declared demands")
            hit_histogram[len(hits)] += 1
            supports.add(support)
            orbit_keys.add(_support_orbit_key(support, group))
            records.append((tuple(sorted(hits)), support))
            if any(set(support) - {demand} <= root_support
                   for demand in hits):
                direct += 1
            if atom_index not in sign_cache:
                equations, _, variables = _atom_sign_system(
                    atoms[atom_index], gadgets,
                )
                rank = _gf2_rank(equations)
                nullity = variables - rank
                _require(nullity >= 1,
                         "widening sign system lost whole reversal")
                sign_cache[atom_index] = (
                    variables, rank, nullity, 1 << (nullity - 1),
                )
            variables, rank, nullity, classes = sign_cache[atom_index]
            variable_histogram[variables] += 1
            sign_system_histogram[(variables, rank, nullity)] += 1
            estimated_classes += classes
    covered = []
    for cut in cuts:
        if not cut.missing_terms:
            continue
        required_columns = {cut.demand_term[0]} | {
            column for column, _ in cut.missing_terms
        }
        if any(cut.demand_term[0] in hits
               and required_columns <= set(support)
               for hits, support in records):
            covered.append(cut.cut_id)
    return WideningShell(
        shell_id, relation_weight, overlap_type, len(shell_corners),
        len(records), len(supports), hit_histogram[1], hit_histogram[2],
        direct, len(orbit_keys), tuple(sorted(variable_histogram.items())),
        tuple(sorted(sign_system_histogram.items())), estimated_classes,
        tuple(sorted(covered)), False,
    )


def _compile_widening(
    demands: Sequence[TermKey], cuts: Sequence[MissingInterfaceCut],
) -> WideningCalibration:
    corners_211 = tuple(
        corner for corner in corners()
        if sum(pair == base for pair, base in zip(corner, BASE_CORNER)) == 1
    )
    _require(len(DECLARED_CORNERS[1:]) == 6 and len(corners_211) == 12,
             "widening corner shells changed")
    shells = (
        _compile_widening_shell(
            "weight4_221", 4, "221", DECLARED_CORNERS[1:], demands, cuts,
        ),
        _compile_widening_shell(
            "weight3_211", 3, "211", corners_211, demands, cuts,
        ),
        _compile_widening_shell(
            "weight4_211", 4, "211", corners_211, demands, cuts,
        ),
    )
    payload = [row.to_data() for row in shells]
    return WideningCalibration(shells, stable_digest(payload))


def _incidence_descriptors() -> tuple[dict[str, object], ...]:
    registry = compile_g15_registry()
    demands = set(registry.demands)
    output = []
    for incidence in compile_targeted_signings().incidences:
        required, produced = _presentation_sides(incidence.terms)
        demand_candidates = tuple(
            term for term in produced
            if term[0] == incidence.demanded_column and term in demands
        )
        _require(len(demand_candidates) == 1,
                 "raw incidence has no unique exact produced demand")
        demand = demand_candidates[0]
        output.append({
            "incidence_id": incidence.incidence_id,
            "relation_id": incidence.relation_id,
            "transport_id": incidence.demand_transport_id,
            "demand": demand,
            "required": required,
            "produced": produced,
            "direct": incidence.classification == "direct_entry",
        })
    result = tuple(sorted(output, key=lambda row: row["incidence_id"]))
    _require(len(result) == 1_440,
             "raw Plan-15 incidence population changed")
    return result


def _build_obligations(
    states: Sequence[ChartState], g15_forward: set[TermKey],
    base_alphabet: set[TermKey],
    state_ids: Mapping[tuple[object, ...], str] | None = None,
) -> tuple[tuple[EntryObligation, ...], tuple[EntryObligation, ...]]:
    registry = compile_g15_registry()
    grammar = compile_grammar()
    interfaces = extended_interface_registry(registry)
    ids = _state_ids(states) if state_ids is None else state_ids
    state_by_id = {ids[state.application_key]: state for state in states}
    production_by_id = registry.by_id
    postings = _posting_index(states, ids)
    retained_terms = set(postings)
    by_sides: dict[
        tuple[tuple[TermKey, ...], tuple[TermKey, ...]], list[G15Production]
    ] = defaultdict(list)
    produced_by_term: dict[TermKey, set[str]] = defaultdict(set)
    for production in registry.productions:
        by_sides[(production.required_terms,
                  production.produced_terms)].append(production)
        for term in production.produced_terms:
            produced_by_term[term].add(production.production_id)

    descriptors = _incidence_descriptors()
    grouped: dict[tuple[object, ...], list[dict[str, object]]] = defaultdict(list)
    for row in descriptors:
        grouped[(row["demand"], row["required"], row["produced"])].append(row)

    shared: dict[tuple[object, ...], dict[str, object]] = {}
    for signature, rows in grouped.items():
        demand, required, produced = signature
        required = tuple(required)
        produced = tuple(produced)
        candidates = by_sides.get((required, produced), ())
        _require(candidates,
                 "entry obligation has no exact oriented G15+ production")
        production = min(candidates, key=lambda item: (
            item.kind != "base", item.production_id,
        ))
        joint = _joint_postings(required, postings)
        rejection = Counter()
        applicable = []
        applicable_witnesses = []
        for state_id in joint:
            result, reason = apply_g15_forward(
                state_by_id[state_id], production, grammar,
                interface_registry=interfaces,
            )
            if result is None:
                _require(reason != "required_exact_source_absent",
                         "AND-complete obligation failed its first guard")
                rejection[reason] += 1
            else:
                applicable.append(state_id)
                applicable_witnesses.append((state_id, result.state_id))
        structural_missing = tuple(
            term for term in required if term not in g15_forward
        )
        missing = (tuple(sorted(structural_missing)) if structural_missing
                   else (() if joint else
                         _smallest_missing_terms(required, postings)))
        if structural_missing:
            disposition = "source_absent_structurally_in_g15"
        elif any(not postings.get(term) for term in required):
            disposition = (
                "sources_endpoint_reachable_but_unseen_before_frontier"
            )
        elif not joint:
            disposition = "sources_exist_only_in_different_retained_contexts"
        elif applicable:
            disposition = "coordinate_applicable_demand_entry"
        else:
            bound_reasons = {
                "molecule_leaf_cap", "deficit_cap",
                "junction_interface_cap", "depth_cap",
                "junction_component_cap",
            }
            disposition = (
                "production_applies_but_outside_declared_bounds"
                if rejection and set(rejection) <= bound_reasons
                else "sources_coexist_context_guard_fails"
            )
        base_disposition, priority = _old_priority(
            required, base_alphabet, retained_terms,
            any(bool(row["direct"]) for row in rows),
        )
        predecessors = tuple(sorted({
            production_id
            for term in missing
            for production_id in produced_by_term.get(term, set())
        }))
        if not predecessors and not missing:
            predecessors = (production.production_id,)
        shared[signature] = {
            "application_production_id": production.production_id,
            "source_posting_counts": tuple(
                (term, len(postings.get(term, set()))) for term in required
            ),
            "joint_state_ids": joint,
            "applicable_state_ids": tuple(
                source_id for source_id, _ in sorted(applicable_witnesses)
            ),
            "applicable_result_state_ids": tuple(
                result_id for _, result_id in sorted(applicable_witnesses)
            ),
            "applicable_witnesses": tuple(sorted(applicable_witnesses)),
            "rejection_histogram": tuple(sorted(rejection.items())),
            "base_disposition": base_disposition,
            "g15_disposition": disposition,
            "post_closure_disposition": disposition,
            "missing_terms": tuple(missing),
            "predecessor_production_ids": predecessors,
            "cone_id": _cone_id(demand),
            "orbit_id": _obligation_orbit_id(demand, required, produced),
            "priority_class": priority,
        }

    raw = []
    unique = []
    for signature, rows in grouped.items():
        demand, required, produced = signature
        common = shared[signature]
        for row in rows:
            raw.append(EntryObligation(
                _obligation_id(
                    demand, required, produced,
                    raw_incidence_id=row["incidence_id"],
                ),
                (row["incidence_id"],), (row["relation_id"],), demand,
                (row["transport_id"],), required, produced,
                **common,
            ))
        unique.append(EntryObligation(
            _obligation_id(demand, required, produced),
            tuple(sorted(row["incidence_id"] for row in rows)),
            tuple(sorted({row["relation_id"] for row in rows})), demand,
            tuple(sorted({row["transport_id"] for row in rows})),
            required, produced, **common,
        ))
    raw_tuple = tuple(sorted(raw, key=lambda row: row.raw_incidence_ids[0]))
    unique_tuple = tuple(sorted(unique, key=lambda row: row.obligation_id))
    old_counts = Counter(row.base_disposition for row in raw_tuple)
    _require(old_counts == Counter({
        "outside_base_relevant_alphabet": 1_098,
        "base_sources_not_individually_reached": 339,
        "base_sources_individually_reached_context_unknown": 3,
    }), "Plan-15 incidence priority partition did not replay")
    _require(sum(len(row.raw_incidence_ids) for row in unique_tuple) == 1_440,
             "unique obligation groups lost raw incidence provenance")
    return raw_tuple, unique_tuple


def _endpoint_cone_specs(
    max_active_hyperarcs: int,
) -> tuple[
    tuple[TermKey, ...], tuple[TermKey, ...], dict[TermKey, dict[str, object]],
    tuple[str, ...], tuple[str, ...],
]:
    grammar = compile_grammar()
    registry = compile_g15_registry()
    base_forward = tuple(sorted({
        *grammar.root_terms,
        *(term for layer in grammar.forward_layers for term in layer),
    }))
    g15_forward, _ = _endpoint_forward(
        registry.productions, grammar.root_terms,
    )
    forward_set = set(g15_forward)
    full: dict[TermKey, tuple[str, ...]] = {}
    back_terms: dict[TermKey, tuple[TermKey, ...]] = {}
    for demand in registry.demands:
        backward = _reverse_terms(registry.productions, demand)
        back_terms[demand] = backward
        backward_set = set(backward)
        full[demand] = tuple(sorted(
            production.production_id
            for production in registry.productions
            if set(production.required_terms) <= forward_set
            and bool(set(production.produced_terms) & backward_set)
        ))
    active_demands = tuple(
        demand for demand in registry.demands if demand in forward_set
    )
    full_union = tuple(sorted({
        production_id for demand in active_demands
        for production_id in full[demand]
    }))
    selected_union = full_union[:max_active_hyperarcs]
    selected_set = set(selected_union)
    by_id = registry.by_id
    specs = {}
    for demand in registry.demands:
        selected = tuple(pid for pid in full[demand] if pid in selected_set)
        endpoints = tuple(sorted({
            term for pid in selected
            for term in (by_id[pid].required_terms + by_id[pid].produced_terms)
        }))
        excluded = tuple(pid for pid in full[demand] if pid not in selected_set)
        specs[demand] = {
            "base_reachable": demand in set(base_forward),
            "g15_reachable": demand in forward_set,
            "full_production_ids": full[demand],
            "production_ids": selected,
            "endpoint_terms": endpoints,
            "first_excluded_production_id": (
                None if not excluded else excluded[0]
            ),
            "backward_terms": back_terms[demand],
        }
    return (
        base_forward, g15_forward, specs, selected_union, full_union,
    )


def _merge_extended_states(
    left: ChartState, right: ChartState, *,
    interfaces: Mapping[
        str, tuple[frozenset[TermKey], bool]
    ] | None = None,
) -> ChartState:
    """Merge exact application states, retaining a newly shorter provenance."""

    _require(left.application_key == right.application_key,
             "cannot merge unequal G15+ coordinate states")
    contexts = tuple(sorted(
        set(left.derivation_contexts + right.derivation_contexts),
        key=lambda row: (len(row), row),
    ))
    identity_root = left.identity_root and right.identity_root
    if (contexts == left.derivation_contexts
            and identity_root == left.identity_root):
        return left
    if (contexts == right.derivation_contexts
            and identity_root == right.identity_root):
        return right
    primary = contexts[0]
    # ChartState's constructor validates every ordinary application field.
    # Extended learned IDs intentionally bypass only its private base-ID
    # resource replay, so first construct a base-valid shadow with the
    # original context, then replace the provenance fields under explicit
    # G15+ interface/component checks below.
    interfaces = (extended_interface_registry()
                  if interfaces is None else interfaces)
    all_columns = tuple(sorted({
        column for context in contexts for production_id in context
        for column, _ in interfaces[production_id][0]
    }))
    _require(all_columns == left.resource_columns,
             "merged G15+ provenance changed resource history")
    from u3_plan16_resume import _component_count_extended

    components = {
        _component_count_extended(context, interfaces) for context in contexts
    }
    _require(components == {left.junction_component_count},
             "merged G15+ provenance changed junction components")
    # ChartState performs every generic record check.  It intentionally skips
    # its private base-only resource/component replay when a learned ID occurs;
    # the explicit complete G15+ checks immediately above own that extension.
    return ChartState(
        left.direction, left.terms, left.boundary_entries,
        left.goal_pairs, left.molecule_leaf_count, len(primary), primary,
        left.junction_component_count, left.demand_term,
        identity_root, contexts,
        left.resource_columns,
    )


def _pair_requires_replay(
    processed_depths: Mapping[tuple[str, str], int],
    state: ChartState, production_id: str, *, state_id: str | None = None,
) -> bool:
    # ChartState IDs exclude depth.  The producer passes its cached ID; the
    # optional fallback keeps this gate independently mutation-testable.
    identifier = state.state_id if state_id is None else state_id
    previous = processed_depths.get((identifier, production_id))
    return previous is None or state.depth < previous


def _transition_id(
    round_index: int, cone_id: str, state_id: str,
    production_id: str, reason: str, result_state_id: str | None,
) -> str:
    return stable_digest({
        "schema": "plan16_cone_transition_v1",
        "round": round_index,
        "cone_id": cone_id,
        "state_id": state_id,
        "production_id": production_id,
        "reason": reason,
        "result_state_id": result_state_id,
    })


def _rollback_state_cap_peek(
    processed_depths: dict[tuple[str, str], int],
    pair: tuple[str, str], transitions: list[ConeTransition],
    transition_ids: list[str], *, round_index: int, cone_id: str,
    state_id: str, state_ordinal: int, priority: str,
    production_id: str, production_ordinal: int,
    global_transition_count: int,
) -> tuple[ConeFrontier, int]:
    """Undo a cap-discovering peek and retain its pair as the frontier."""

    _require(pair in processed_depths and transitions and transition_ids,
             "state-cap peek rollback has no committed transition")
    transition = transitions.pop()
    transition_id = transition_ids.pop()
    _require(transition.transition_id == transition_id
             and transition.cone_id == cone_id
             and transition.source_state_id == state_id
             and transition.production_id == production_id,
             "state-cap peek rollback does not name the ledger tail")
    processed_depths.pop(pair)
    remaining_count = global_transition_count - 1
    _require(remaining_count >= 0,
             "state-cap peek rollback underflowed the global count")
    return ConeFrontier(
        "new_state_cap", round_index, cone_id, state_id, state_ordinal,
        priority, production_id, production_ordinal, remaining_count,
    ), remaining_count


def _missing_cut(
    demand: TermKey, obligations: Sequence[EntryObligation],
    *, frontier: ConeFrontier | None, has_coordinate_witness: bool = False,
    state_by_id: Mapping[str, ChartState] | None = None,
    registry: object | None = None,
    grammar: object | None = None,
    interfaces: Mapping[
        str, tuple[frozenset[TermKey], bool]
    ] | None = None,
) -> MissingInterfaceCut | None:
    if has_coordinate_witness:
        return None
    if not obligations:
        status = "no_incidence_obligation"
        missing: tuple[TermKey, ...] = ()
        ids: tuple[str, ...] = ()
        predecessors: tuple[str, ...] = ()
        guards: tuple[tuple[str, int], ...] = ()
        joint_source_ids: tuple[str, ...] = ()
        guard_witnesses: tuple[ContextGuardWitness, ...] = ()
    else:
        selected = min(obligations, key=lambda row: (
            len(row.missing_terms), _priority_rank(row.priority_class),
            row.missing_terms, row.obligation_id,
        ))
        missing = selected.missing_terms
        ids = tuple(sorted(
            row.obligation_id for row in obligations
            if row.missing_terms == missing
        ))
        predecessors = tuple(sorted({
            value for row in obligations if row.missing_terms == missing
            for value in row.predecessor_production_ids
        }))
        selected_rows = tuple(
            row for row in obligations if row.missing_terms == missing
        )
        guard_counts: Counter[str] = Counter()
        for row in selected_rows:
            guard_counts.update(dict(row.rejection_histogram))
        guards = tuple(sorted(guard_counts.items()))
        joint_source_ids = tuple(sorted({
            source_id for row in selected_rows
            for source_id in row.joint_state_ids
        }))
        guard_rows = []
        if joint_source_ids:
            _require(
                state_by_id is not None and registry is not None,
                "joint-source cut lacks exact guard replay inputs",
            )
            grammar = compile_grammar() if grammar is None else grammar
            interfaces = (extended_interface_registry(registry)
                          if interfaces is None else interfaces)
            for row in selected_rows:
                production = registry.by_id.get(
                    row.application_production_id
                )
                _require(production is not None,
                         "guard witness names an absent production")
                for source_id in row.joint_state_ids:
                    _require(source_id in state_by_id,
                             "guard witness names an absent source state")
                    source = state_by_id[source_id]
                    result, reason = apply_g15_forward(
                        source, production, grammar,
                        interface_registry=interfaces,
                    )
                    _require(
                        result is None
                        and reason != "required_exact_source_absent",
                        "missing cut retained an applicable or non-joint source",
                    )
                    guard_rows.append(ContextGuardWitness.from_rejection(
                        row.obligation_id, source, production, reason,
                    ))
        guard_witnesses = tuple(sorted(
            guard_rows,
            key=lambda row: (
                row.obligation_id, row.source_state_id,
                row.production_id, row.witness_id,
            ),
        ))
        _require(
            Counter(row.rejection_reason for row in guard_witnesses)
            == guard_counts,
            "exact guard witnesses disagree with rejection histogram",
        )
        if frontier is not None:
            status = "observed_frontier_cut"
        elif selected.joint_state_ids:
            status = "joint_sources_context_guard"
        else:
            status = "exact_source_cut"
    cone_id = _cone_id(demand)
    guard_witness_set_sha256 = stable_digest([
        row.to_data() for row in guard_witnesses
    ])
    cut_id = stable_digest({
        "schema": "plan16_missing_interface_cut_v3",
        "cone_id": cone_id,
        "demand": _term_data(demand),
        "missing": _terms_data(missing),
        "obligations": list(ids),
        "predecessors": list(predecessors),
        "guards": list(guards),
        "joint_source_ids": list(joint_source_ids),
        "guard_witness_set_sha256": guard_witness_set_sha256,
        "status": status,
    })
    return MissingInterfaceCut(
        cut_id, cone_id, demand, missing, ids, predecessors, guards,
        joint_source_ids, guard_witnesses, guard_witness_set_sha256, status,
    )


def _refresh_obligations(
    raw: Sequence[EntryObligation], unique: Sequence[EntryObligation],
    states: Sequence[ChartState], registry: object,
    g15_forward_terms: set[TermKey],
    state_ids: Mapping[tuple[object, ...], str] | None = None,
) -> tuple[tuple[EntryObligation, ...], tuple[EntryObligation, ...]]:
    """Recompute exact context dispositions against the completed overlay."""

    ids = _state_ids(states) if state_ids is None else state_ids
    postings = _posting_index(states, ids)
    state_by_id = {ids[state.application_key]: state for state in states}
    production_by_id = registry.by_id
    produced_by_term: dict[TermKey, set[str]] = defaultdict(set)
    for production in registry.productions:
        for term in production.produced_terms:
            produced_by_term[term].add(production.production_id)
    interfaces = extended_interface_registry(registry)
    grammar = compile_grammar()

    def refresh(row: EntryObligation) -> EntryObligation:
        joint = _joint_postings(row.required_terms, postings)
        production = production_by_id[row.application_production_id]
        _require(
            (production.required_terms, production.produced_terms)
            == (row.required_terms, row.produced_terms),
            "obligation application production changed exact sides",
        )
        rejection = Counter()
        applicable = []
        applicable_witnesses = []
        for state_id in joint:
            result, reason = apply_g15_forward(
                state_by_id[state_id], production, grammar,
                interface_registry=interfaces,
            )
            if result is None:
                rejection[reason] += 1
            else:
                applicable.append(state_id)
                applicable_witnesses.append((state_id, result.state_id))
        missing = (() if joint else
                   _smallest_missing_terms(row.required_terms, postings))
        if any(term not in g15_forward_terms for term in row.required_terms):
            disposition = "source_absent_structurally_in_g15"
        elif any(not postings.get(term) for term in row.required_terms):
            disposition = "sources_endpoint_reachable_but_unseen_before_frontier"
        elif not joint:
            disposition = "sources_exist_only_in_different_retained_contexts"
        elif applicable:
            disposition = "coordinate_applicable_demand_entry"
        else:
            bound_reasons = {
                "molecule_leaf_cap", "deficit_cap",
                "junction_interface_cap", "depth_cap",
                "junction_component_cap",
            }
            disposition = (
                "production_applies_but_outside_declared_bounds"
                if rejection and set(rejection) <= bound_reasons
                else "sources_coexist_context_guard_fails"
            )
        predecessors = tuple(sorted({
            production_id for term in missing
            for production_id in produced_by_term.get(term, set())
        }))
        if not predecessors and not missing:
            predecessors = (production.production_id,)
        return replace(
            row,
            source_posting_counts=tuple(
                (term, len(postings.get(term, set())))
                for term in row.required_terms
            ),
            joint_state_ids=joint,
            applicable_state_ids=tuple(
                source_id for source_id, _ in sorted(applicable_witnesses)
            ),
            applicable_result_state_ids=tuple(
                result_id for _, result_id in sorted(applicable_witnesses)
            ),
            applicable_witnesses=tuple(sorted(applicable_witnesses)),
            rejection_histogram=tuple(sorted(rejection.items())),
            post_closure_disposition=disposition,
            missing_terms=tuple(missing),
            predecessor_production_ids=predecessors,
        )

    return (
        tuple(refresh(row) for row in raw),
        tuple(refresh(row) for row in unique),
    )


def _atlas_digest_payload(
    obligations: Sequence[EntryObligation], cones: Sequence[DemandCone],
    states: Sequence[ChartState], transitions: Sequence[ConeTransition],
    active_production_ids: Sequence[str], widening: WideningCalibration,
    caps: tuple[int, int, int],
    state_ids: Mapping[tuple[object, ...], str] | None = None,
) -> dict[str, object]:
    identifiers = _state_ids(states) if state_ids is None else state_ids
    return {
        "schema": "plan16_cone_atlas_v2",
        "obligations": [{
            "obligation_id": row.obligation_id,
            "application_production_id": row.application_production_id,
            "post_closure_disposition": row.post_closure_disposition,
            "missing_terms": _terms_data(row.missing_terms),
            "applicable_witnesses": [list(pair)
                                     for pair in row.applicable_witnesses],
        } for row in obligations],
        "cones": [{
            "cone_id": row.cone_id,
            "state_ids": list(row.state_ids),
            "transition_ids": list(row.transition_ids),
            "hit_state_ids": list(row.hit_state_ids),
            "frontier": (None if row.frontier is None
                         else row.frontier.to_data()),
            "cut": (None if row.missing_cut is None
                    else row.missing_cut.cut_id),
        } for row in cones],
        "states": [identifiers[row.application_key] for row in states],
        "transitions": [row.transition_id for row in transitions],
        "active_productions": list(active_production_ids),
        "widening": widening.calibration_sha256,
        "caps": list(caps),
    }


@lru_cache(maxsize=4)
def compile_cone_atlas(
    max_transition_replays: int = MAX_CONE_TRANSITION_REPLAYS,
    max_new_states: int = MAX_CONE_NEW_STATES,
    max_active_hyperarcs: int = MAX_ACTIVE_ENDPOINT_HYPERARCS,
) -> ConeAtlas:
    """Compile the exact obligation ledger and demand-sliced closure."""

    _require(type(max_transition_replays) is int
             and 0 <= max_transition_replays
             <= MAX_CONE_TRANSITION_REPLAYS
             and type(max_new_states) is int
             and 0 <= max_new_states <= MAX_CONE_NEW_STATES
             and type(max_active_hyperarcs) is int
             and 0 <= max_active_hyperarcs
             <= MAX_ACTIVE_ENDPOINT_HYPERARCS,
             "cone compiler cap is invalid")
    registry = compile_g15_registry()
    grammar = compile_grammar()
    chart = compile_charts()
    seed_states = tuple(chart.forward_states)
    _require(len(seed_states) == 100_000,
             "Plan-15 forward seed-state population changed")
    (
        base_forward, g15_forward, specs, active_ids, full_active_ids,
    ) = _endpoint_cone_specs(max_active_hyperarcs)
    base_alphabet = {
        term for production in grammar.relevant_productions
        for term in production.required_terms + production.produced_terms
    }
    seed_state_ids = _state_ids(seed_states)
    seed_states = tuple(sorted(
        seed_states, key=lambda row: seed_state_ids[row.application_key]
    ))
    raw, unique = _build_obligations(
        seed_states, set(g15_forward), base_alphabet, seed_state_ids,
    )
    obligations_by_demand: dict[TermKey, list[EntryObligation]] = defaultdict(list)
    for obligation in unique:
        obligations_by_demand[obligation.demand_term].append(obligation)

    by_id = registry.by_id
    interfaces = extended_interface_registry(registry)
    global_by_key = {state.application_key: state for state in seed_states}
    global_state_ids = dict(seed_state_ids)
    live_postings = _posting_index(seed_states, seed_state_ids)
    transitions = []
    transition_ids_by_cone: dict[str, list[str]] = defaultdict(list)
    state_ids_by_cone: dict[str, set[str]] = defaultdict(set)
    hit_ids_by_cone: dict[str, set[str]] = defaultdict(set)
    frontiers: dict[str, ConeFrontier] = {}
    # State IDs deliberately exclude depth/provenance.  Record the best
    # source depth at which each pair was processed so a depth-lowering merge
    # is replayed with its newly enlarged remaining-depth allowance.
    processed_by_cone: dict[
        str, dict[tuple[str, str], int]
    ] = defaultdict(dict)
    pending: dict[str, list[ChartState]] = {}
    production_ids_by_cone = {
        _cone_id(demand): tuple(specs[demand]["production_ids"])
        for demand in registry.demands
    }
    cone_demands = {
        _cone_id(demand): demand for demand in registry.demands
    }
    production_required_sets = {
        production.production_id: frozenset(production.required_terms)
        for production in registry.productions
    }
    production_postings_by_cone: dict[
        str, Mapping[TermKey, tuple[G15Production, ...]]
    ] = {}
    endpoint_sets_by_cone: dict[str, frozenset[TermKey]] = {}
    endpoint_cones_by_term: dict[TermKey, set[str]] = defaultdict(set)
    for demand in registry.demands:
        cone_id = _cone_id(demand)
        endpoint_set = frozenset(specs[demand]["endpoint_terms"])
        endpoint_sets_by_cone[cone_id] = endpoint_set
        if specs[demand]["g15_reachable"]:
            for term in endpoint_set:
                endpoint_cones_by_term[term].add(cone_id)
        posting_rows: dict[TermKey, list[G15Production]] = defaultdict(list)
        for production_id in production_ids_by_cone[cone_id]:
            production = by_id[production_id]
            for term in production.required_terms:
                posting_rows[term].append(production)
        production_postings_by_cone[cone_id] = {
            term: tuple(sorted(rows, key=lambda row: row.production_id))
            for term, rows in posting_rows.items()
        }

    # Each active cone starts with retained Plan-15 states touching its exact
    # reverse endpoint cone.  This is a seed/cache reuse, not a completeness
    # claim about the global Plan-15 state universe.
    for demand in registry.demands:
        cone_id = _cone_id(demand)
        if not specs[demand]["g15_reachable"]:
            pending[cone_id] = []
            continue
        endpoint_set = endpoint_sets_by_cone[cone_id]
        seeds = [state for state in seed_states
                 if set(state.terms) & endpoint_set]
        if not seeds:
            seeds = [seed_states[0]]
        pending[cone_id] = sorted(
            seeds, key=lambda state: (
                state.depth, state.deficit,
                global_state_ids[state.application_key],
            )
        )
        state_ids_by_cone[cone_id].update(
            global_state_ids[state.application_key] for state in seeds
        )
        hit_ids_by_cone[cone_id].update(
            global_state_ids[state.application_key] for state in seeds
            if demand in set(state.terms)
        )

    global_transition_count = 0
    round_index = 0
    while True:
        any_pending = False
        next_pending: dict[str, dict[str, ChartState]] = defaultdict(dict)
        for demand in registry.demands:
            cone_id = _cone_id(demand)
            if cone_id in frontiers or not specs[demand]["g15_reachable"]:
                continue
            states = pending.get(cone_id, [])
            if not states:
                continue
            any_pending = True
            production_postings = production_postings_by_cone[cone_id]
            ordered_states = sorted(states, key=lambda row: (
                row.depth, row.deficit,
                global_state_ids[row.application_key],
            ))
            for state_ordinal, state in enumerate(ordered_states):
                # A shared merge may have lowered this key's primary depth
                # since the round snapshot was formed.
                state = global_by_key.get(state.application_key, state)
                state_id = global_state_ids[state.application_key]
                live_terms = set(state.terms)
                candidates = {
                    production.production_id: production
                    for term in state.terms
                    for production in production_postings.get(term, ())
                    if production_required_sets[production.production_id]
                    <= live_terms
                }
                while True:
                    # Obligation cuts are live scheduler state: a newly
                    # retained exact state may satisfy one source, create a
                    # joint posting, and therefore change the next priority.
                    selected = _next_priority_candidate(
                        tuple(candidates.values()), demand,
                        obligations_by_demand.get(demand, ()), live_postings,
                        processed_by_cone[cone_id], state, state_id,
                    )
                    if selected is None:
                        break
                    production_ordinal, production, priority = selected
                    pair = (state_id, production.production_id)
                    if global_transition_count >= max_transition_replays:
                        frontiers[cone_id] = ConeFrontier(
                            "transition_replay_subcap", round_index,
                            cone_id, state_id, state_ordinal, priority,
                            production.production_id, production_ordinal,
                            global_transition_count,
                        )
                        break
                    processed_by_cone[cone_id][pair] = state.depth
                    result, reason = apply_g15_forward(
                        state, production, grammar,
                        interface_registry=interfaces,
                    )
                    old = (None if result is None else
                           global_by_key.get(result.application_key))
                    result_id = (
                        None if result is None else
                        (global_state_ids[result.application_key]
                         if old is not None else result.state_id)
                    )
                    transition_id = _transition_id(
                        round_index, cone_id, state_id,
                        production.production_id, reason,
                        result_id,
                    )
                    transition = ConeTransition(
                        transition_id, round_index, cone_id, state_id,
                        production.production_id,
                        result_id,
                        reason, priority,
                    )
                    transitions.append(transition)
                    transition_ids_by_cone[cone_id].append(transition_id)
                    global_transition_count += 1
                    if result is None:
                        continue
                    _require(result_id is not None,
                             "applied transition lost its exact result ID")
                    was_in_cone = result_id in state_ids_by_cone[cone_id]
                    shortened = False
                    if old is None:
                        if len(global_by_key) - len(seed_states) >= max_new_states:
                            # This application is an uncommitted peek used to
                            # learn that its novel result exceeds the state
                            # cap.  Roll back the transition and processed
                            # mark so the inclusive frontier remains exactly
                            # the pair a resumed campaign must replay.
                            (
                                frontiers[cone_id], global_transition_count,
                            ) = _rollback_state_cap_peek(
                                processed_by_cone[cone_id], pair,
                                transitions,
                                transition_ids_by_cone[cone_id],
                                round_index=round_index, cone_id=cone_id,
                                state_id=state_id,
                                state_ordinal=state_ordinal,
                                priority=priority,
                                production_id=production.production_id,
                                production_ordinal=production_ordinal,
                                global_transition_count=(
                                    global_transition_count
                                ),
                            )
                            break
                        global_by_key[result.application_key] = result
                        global_state_ids[result.application_key] = result_id
                        retained = result
                        for term in retained.terms:
                            live_postings[term].add(result_id)
                    else:
                        old_depth = old.depth
                        merged = _merge_extended_states(
                            old, result, interfaces=interfaces,
                        )
                        global_by_key[result.application_key] = merged
                        # State IDs are functions of the shared application
                        # key, not provenance depth; preserve the cached ID.
                        global_state_ids[merged.application_key] = result_id
                        retained = merged
                        shortened = merged.depth < old_depth
                    state_ids_by_cone[cone_id].add(result_id)
                    if demand in set(retained.terms):
                        hit_ids_by_cone[cone_id].add(result_id)
                    # A state first entering this cone, or one whose shortest
                    # provenance improved, has a genuinely unvisited agenda.
                    if not was_in_cone or shortened:
                        next_pending[cone_id][result_id] = retained
                    # Share a newly created exact state with every active
                    # reverse cone it touches, while preserving per-cone
                    # transition ledgers and cursors.
                    touched_cones = set().union(*(
                        endpoint_cones_by_term.get(term, set())
                        for term in retained.terms
                    ))
                    for other_cone in sorted(touched_cones):
                        if other_cone == cone_id or other_cone in frontiers:
                            continue
                        was_in_other = (
                            result_id in state_ids_by_cone[other_cone]
                        )
                        state_ids_by_cone[other_cone].add(result_id)
                        other_demand = cone_demands[other_cone]
                        if other_demand in set(retained.terms):
                            hit_ids_by_cone[other_cone].add(result_id)
                        if not was_in_other or shortened:
                            next_pending[other_cone][result_id] = retained
                if cone_id in frontiers:
                    break
        if not any_pending:
            break
        pending = {
            cone_id: sorted(values.values(), key=lambda row: (
                row.depth, row.deficit,
                global_state_ids[row.application_key],
            ))
            for cone_id, values in next_pending.items()
        }
        if not pending:
            break
        round_index += 1

    overlay_states = tuple(sorted(global_by_key.values(),
                                  key=lambda row: global_state_ids[
                                      row.application_key
                                  ]))
    raw, unique = _refresh_obligations(
        raw, unique, overlay_states, registry, set(g15_forward),
        global_state_ids,
    )
    obligations_by_demand.clear()
    for obligation in unique:
        obligations_by_demand[obligation.demand_term].append(obligation)

    overlay_state_by_id = {
        global_state_ids[state.application_key]: state
        for state in overlay_states
    }
    # Reconstruct hits from the literal retained membership of each cone;
    # this covers seeds, locally generated states, and states shared from a
    # different demand agenda without relying on transition provenance.
    for demand in registry.demands:
        cone_id = _cone_id(demand)
        hit_ids_by_cone[cone_id] = set(_literal_demand_hit_ids(
            demand, state_ids_by_cone.get(cone_id, set()),
            overlay_state_by_id,
        ))

    # A truncated endpoint-hyperarc union makes every active cone whose full
    # slice was not selected explicitly unknown even if no transition ran.
    if len(active_ids) < len(full_active_ids):
        for demand in registry.demands:
            cone_id = _cone_id(demand)
            excluded = specs[demand]["first_excluded_production_id"]
            if specs[demand]["g15_reachable"] and excluded is not None \
                    and cone_id not in frontiers:
                frontiers[cone_id] = ConeFrontier(
                    "active_endpoint_hyperarc_cap", 0, cone_id,
                    seed_state_ids[seed_states[0].application_key],
                    0, "endpoint_hyperarc", excluded,
                    tuple(specs[demand]["full_production_ids"]).index(
                        excluded
                    ),
                    global_transition_count,
                )

    cone_rows = []
    cuts = []
    for demand in registry.demands:
        cone_id = _cone_id(demand)
        cone_obligations = tuple(sorted(
            obligations_by_demand.get(demand, ()),
            key=lambda row: (_priority_rank(row.priority_class),
                             row.obligation_id),
        ))
        frontier = frontiers.get(cone_id)
        application_witness_ids = tuple(sorted({
            result_id for obligation in cone_obligations
            for result_id in obligation.applicable_result_state_ids
        }))
        cut = _missing_cut(
            demand, cone_obligations, frontier=frontier,
            has_coordinate_witness=(
                bool(hit_ids_by_cone.get(cone_id, set()))
                or bool(application_witness_ids)
            ),
            state_by_id=overlay_state_by_id,
            registry=registry,
            grammar=grammar,
            interfaces=interfaces,
        )
        if cut is not None:
            cuts.append(cut)
        state_ids = tuple(sorted(state_ids_by_cone.get(cone_id, set())))
        seed_ids = tuple(sorted(set(state_ids) & {
            seed_state_ids[row.application_key] for row in seed_states
        }))
        cone_rows.append(DemandCone(
            cone_id, demand, bool(specs[demand]["base_reachable"]),
            bool(specs[demand]["g15_reachable"]),
            bool(specs[demand]["g15_reachable"]),
            tuple(specs[demand]["endpoint_terms"]),
            tuple(specs[demand]["production_ids"]), seed_ids, state_ids,
            tuple(sorted(transition_ids_by_cone.get(cone_id, ()))),
            tuple(sorted(row.obligation_id for row in cone_obligations)),
            tuple(sorted(hit_ids_by_cone.get(cone_id, set()))),
            frontier, cut,
        ))
    cones = tuple(sorted(cone_rows, key=lambda row: row.demand_term))
    transitions_tuple = tuple(transitions)
    frontiers_tuple = tuple(sorted(frontiers.values(),
                                   key=lambda row: row.cone_id))
    widening = _compile_widening(registry.demands, cuts)
    caps = (max_transition_replays, max_new_states,
            max_active_hyperarcs)
    payload = _atlas_digest_payload(
        raw, cones, overlay_states, transitions_tuple, active_ids,
        widening, caps, global_state_ids,
    )
    return ConeAtlas(
        raw, unique, cones, overlay_states, transitions_tuple,
        frontiers_tuple, widening, base_forward, g15_forward, active_ids,
        *caps, stable_digest(payload),
    )


def cone_status() -> dict[str, object]:
    return {
        "kind": "plan16_cone_status",
        "status": ("compiled" if compile_cone_atlas.cache_info().currsize
                   else "producer_not_started"),
        "producer_started": bool(compile_cone_atlas.cache_info().currsize),
        "maximum_transition_replays": MAX_CONE_TRANSITION_REPLAYS,
        "maximum_new_states": MAX_CONE_NEW_STATES,
        "maximum_active_endpoint_hyperarcs": (
            MAX_ACTIVE_ENDPOINT_HYPERARCS
        ),
    }


def cone_report() -> dict[str, object]:
    return compile_cone_atlas().to_data(include_rows=False)


__all__ = [
    "ConeAtlas", "ConeFrontier", "ConeTransition",
    "ContextGuardWitness", "DemandCone",
    "EntryObligation", "MAX_ACTIVE_ENDPOINT_HYPERARCS",
    "MAX_CONE_NEW_STATES", "MAX_CONE_TRANSITION_REPLAYS",
    "MissingInterfaceCut", "Plan16ConeError", "WideningCalibration",
    "WideningShell", "compile_cone_atlas", "cone_report", "cone_status",
]
