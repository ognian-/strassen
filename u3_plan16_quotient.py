#!/usr/bin/env python3
"""Exact, member-preserving relative-margin quotient for Plan 16.

The quotient in this module is intentionally conservative.  A coarse
``Q_eq`` key is useful for measuring same-boundary multiplicity, but never
authorizes an application.  ``Q_app`` begins from every field which the
bounded Plan-15/16 operations can observe and is then refined by a complete
indexed observation ledger.  If the ledger ceiling is reached, the result is
only a diagnostic partition and cannot license quotient-level parsing.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
import hashlib
import json
from typing import Iterable, Mapping, Sequence

from plan14_records import add_sparse
from u3_anchor import fixed_anchor, spatial_class
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_plan15_chart import (
    ChartState,
    MAX_CONSUMED_GOALS,
    MAX_DERIVATION_DEPTH,
    MAX_JUNCTION_COMPONENTS,
    MAX_LIVE_JUNCTION_TERMS,
    MAX_MOLECULE_LEAVES,
    ParallelBackwardResult,
    ParallelCoordinateResult,
    _apply_forward,
    _canonical_pairs,
    _columns_distinct,
    _difference,
    _junction_count,
    _junction_component_count,
    _term_registry,
    compile_abstract_parallel_chart,
    compile_charts,
)
from u3_plan15_grammar import GrammarProduction, TermKey, compile_grammar
from u3_flexible_lift import FLEXIBLE_PROFILES
from u3_plan15_absorption import (
    FixedSupportClosureRequest, attempt_fixed_support_closure,
)


MAX_QUOTIENT_MEMBERS = 351_000
MAX_OPERATION_SIGNATURES = 1_000_000


class Plan16QuotientError(ValueError):
    """A relative-margin member, operation, or refinement is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan16QuotientError(message)


def _streaming_list_digest(rows: Iterable[object]) -> str:
    """Hash a canonical JSON list without materializing the whole list."""

    hasher = hashlib.sha256()
    hasher.update(b"[")
    first = True
    for row in rows:
        if not first:
            hasher.update(b",")
        first = False
        hasher.update(json.dumps(
            row, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
        ).encode("ascii"))
    hasher.update(b"]")
    return hasher.hexdigest()


def _goal_mask(pairs: Sequence[tuple[int, int]]) -> tuple[int, ...]:
    return tuple(sorted(goal for pair in pairs for goal in pair))


def _term_data(term: TermKey) -> list[object]:
    return [term[0], [list(row) for row in term[1]]]


def _production_registry() -> tuple[object, ...]:
    """Consume Plan 16's full registry when it exists, otherwise base G15.

    This fallback keeps the module independently testable while the producer
    modules are assembled in parallel.  A Plan-16 report records which
    registry was actually consumed.
    """

    try:
        from u3_plan16_resume import compile_g15_registry
    except ImportError:
        return compile_grammar().relevant_productions
    registry = compile_g15_registry()
    return tuple(registry.productions)


def _apply(
    state: ChartState, production: object,
) -> tuple[ChartState | None, str]:
    if state.direction == "forward":
        try:
            from u3_plan16_resume import apply_g15_forward
        except ImportError:
            return _apply_forward(state, production, compile_grammar())
        return apply_g15_forward(state, production, compile_grammar())
    return _apply_g15_backward(state, production)


def _extended_context_observations(
    contexts: Iterable[Sequence[str]],
) -> tuple[set[int], set[tuple[int, ...]]]:
    """Replay component and resource observations on exact contexts."""

    from u3_plan16_resume import (
        _component_count_extended, extended_interface_registry,
    )

    interfaces = extended_interface_registry()
    rows = tuple(tuple(context) for context in contexts)
    _require(rows, "extended context observation has an empty domain")
    _require(all(production_id in interfaces
                 for context in rows for production_id in context),
             "extended context names an absent production")
    return (
        {_component_count_extended(context, interfaces)
         for context in rows},
        {tuple(sorted({
            column for production_id in context
            for column, _ in interfaces[production_id][0]
        })) for context in rows},
    )


def _apply_g15_backward(
    state: ChartState, production: object,
) -> tuple[ChartState | None, str]:
    """Exact G15+ regression with extended resource/component validation."""

    witness = getattr(production, "grammar_production", production)
    frontier = set(state.terms)
    produced = set(witness.produced_terms)
    if not produced <= frontier:
        return None, "produced_interface_not_contained"
    production_columns = {
        column for column, _ in (
            witness.required_terms + witness.produced_terms
        )
    }
    pairs = state.goal_pairs
    if witness.goal_pair is not None:
        if set(witness.goal_pair) & set(_goal_mask(pairs)):
            return None, "residual_goal_overlap"
        pairs = _canonical_pairs(pairs + (witness.goal_pair,))
    if len(pairs) > MAX_MOLECULE_LEAVES:
        return None, "molecule_leaf_cap"
    remaining = frontier - produced
    if ({column for column, _ in remaining}
            & {column for column, _ in witness.required_terms}):
        return None, "backward_frontier_collision"
    new_frontier = tuple(sorted(remaining | set(witness.required_terms)))
    if not _columns_distinct(new_frontier):
        return None, "backward_support_collision"
    if len(new_frontier) - 1 > 3:
        return None, "deficit_cap"
    if _junction_count(new_frontier) > MAX_LIVE_JUNCTION_TERMS:
        return None, "junction_interface_cap"
    parent_contexts = tuple(
        context for context in state.derivation_contexts
        if len(context) < MAX_DERIVATION_DEPTH
    )
    if not parent_contexts:
        return None, "depth_cap"
    contexts = tuple(sorted(
        {context + (witness.production_id,)
         for context in parent_contexts},
        key=lambda row: (len(row), row),
    ))
    primary = contexts[0]
    component_counts, replayed_resources = (
        _extended_context_observations(contexts)
    )
    _require(len(component_counts) == 1,
             "backward extended contexts change component signature")
    components = next(iter(component_counts))
    if components > MAX_JUNCTION_COMPONENTS:
        return None, "junction_component_cap"
    boundary = add_sparse(state.boundary_entries, witness.boundary_entries)
    _require(state.demand_term is not None,
             "backward state lost its fixed demand")
    if _difference((state.demand_term,), new_frontier) != boundary:
        return None, "literal_backward_boundary_mismatch"
    resources = tuple(sorted(set(state.resource_columns)
                             | production_columns))
    _require(replayed_resources == {resources},
             "extended backward resource history does not replay")
    return ChartState(
        "backward", new_frontier, boundary, pairs, len(pairs), len(primary),
        primary, components, state.demand_term, False, contexts, resources,
    ), "applied"


def _apply_g15_parallel_forward(
    state: ChartState, item: object,
) -> tuple[ParallelCoordinateResult | None, str]:
    """Apply a Plan-15 macro to an extended G15+ derivation context."""

    live = set(state.terms)
    required = set(item.required_terms)
    if not required <= live:
        return None, "macro_required_exact_source_absent"
    required_columns = {column for column, _ in required}
    if ((set(item.resource_columns) - required_columns)
            & set(state.resource_columns)):
        return None, "macro_resource_history_collision"
    if any(column in set(fixed_anchor().indices) for column, _ in required):
        return None, "macro_fixed_anchor_source_forbidden"
    old_goals = set(_goal_mask(state.goal_pairs))
    if any(goal in old_goals for pair in item.goal_pairs for goal in pair):
        return None, "macro_residual_goal_overlap"
    pairs = _canonical_pairs(state.goal_pairs + item.goal_pairs)
    if len(pairs) > MAX_MOLECULE_LEAVES:
        return None, "macro_molecule_leaf_cap"
    remaining = live - required
    if ({column for column, _ in remaining}
            & {column for column, _ in item.produced_terms}):
        return None, "macro_target_column_collision"
    terms = tuple(sorted(remaining | set(item.produced_terms)))
    if not _columns_distinct(terms):
        return None, "macro_target_support_collision"
    if 26 - len(terms) > 3:
        return None, "macro_deficit_cap"
    if _junction_count(terms) > MAX_LIVE_JUNCTION_TERMS:
        return None, "macro_junction_interface_cap"
    eligible = tuple(
        (state_context, provenance)
        for state_context in state.derivation_contexts
        for provenance in item.provenances
        if len(state_context) + item.depth <= MAX_DERIVATION_DEPTH
    )
    if not eligible:
        return None, "macro_depth_cap"
    depth = min(len(state_context) + item.depth
                for state_context, _ in eligible)
    combined_contexts = tuple(
        state_context + provenance.terminal_multiset
        for state_context, provenance in eligible
    )
    component_counts, replayed_resources = (
        _extended_context_observations(combined_contexts)
    )
    _require(len(component_counts) == 1,
             "extended macro contexts change component signature")
    components = next(iter(component_counts))
    if components > MAX_JUNCTION_COMPONENTS:
        return None, "macro_junction_component_cap"
    boundary = add_sparse(state.boundary_entries, item.boundary_entries)
    if _difference(terms, compile_grammar().root_terms) != boundary:
        return None, "macro_literal_boundary_mismatch"
    resources = tuple(sorted(
        set(state.resource_columns) | set(item.resource_columns)
    ))
    _require(replayed_resources == {resources},
             "extended macro resource history does not replay")
    return ParallelCoordinateResult(
        state.state_id, item.item_id, terms, boundary, pairs, depth,
        components, resources,
    ), "applied"


def _apply_g15_parallel_backward(
    state: ChartState, item: object,
) -> tuple[ParallelBackwardResult | None, str]:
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
    old_goals = set(_goal_mask(state.goal_pairs))
    if any(goal in old_goals for pair in item.goal_pairs for goal in pair):
        return None, "backward_macro_goal_overlap"
    pairs = _canonical_pairs(state.goal_pairs + item.goal_pairs)
    if len(pairs) > MAX_MOLECULE_LEAVES:
        return None, "backward_macro_leaf_cap"
    remaining = frontier - produced
    if ({column for column, _ in remaining}
            & {column for column, _ in item.required_terms}):
        return None, "backward_macro_source_collision"
    terms = tuple(sorted(remaining | set(item.required_terms)))
    if not _columns_distinct(terms):
        return None, "backward_macro_support_collision"
    if len(terms) - 1 > 3:
        return None, "backward_macro_deficit_cap"
    if _junction_count(terms) > MAX_LIVE_JUNCTION_TERMS:
        return None, "backward_macro_junction_cap"
    eligible = tuple(
        (state_context, provenance)
        for state_context in state.derivation_contexts
        for provenance in item.provenances
        if len(state_context) + item.depth <= MAX_DERIVATION_DEPTH
    )
    if not eligible:
        return None, "backward_macro_depth_cap"
    depth = min(len(state_context) + item.depth
                for state_context, _ in eligible)
    combined_contexts = tuple(
        state_context + provenance.terminal_multiset
        for state_context, provenance in eligible
    )
    component_counts, replayed_resources = (
        _extended_context_observations(combined_contexts)
    )
    _require(len(component_counts) == 1,
             "extended backward macro contexts change component signature")
    components = next(iter(component_counts))
    if components > MAX_JUNCTION_COMPONENTS:
        return None, "backward_macro_component_cap"
    boundary = add_sparse(state.boundary_entries, item.boundary_entries)
    if _difference((state.demand_term,), terms) != boundary:
        return None, "backward_macro_boundary_mismatch"
    resources = tuple(sorted(
        set(state.resource_columns) | set(item.resource_columns)
    ))
    _require(replayed_resources == {resources},
             "extended backward macro resource history does not replay")
    return ParallelBackwardResult(
        state.state_id, item.item_id, state.demand_term, terms, boundary,
        pairs, depth, components, resources,
    ), "applied"


def _junction_terms(terms: Iterable[TermKey]) -> tuple[TermKey, ...]:
    records = compile_columns()
    return tuple(sorted(term for term in terms
                        if spatial_class(records[term[0]]) == "junction"))


def _q_eq_signature(
    cone_id: str, cone_demand_term: TermKey | None,
    direction: str, demand_term: TermKey | None, anchor_binding: str,
    terms: tuple[TermKey, ...], boundary_entries: tuple[tuple[int, int], ...],
    goal_pairs: tuple[tuple[int, int], ...],
) -> tuple[object, ...]:
    binding = (
        cone_id, cone_demand_term,
        "coordinate_root" if direction == "forward"
        else ("backward_demand", demand_term),
    )
    return (
        binding, direction, anchor_binding, _goal_mask(goal_pairs),
        boundary_entries, _junction_terms(terms),
    )


def _q_app_signature(
    cone_id: str, cone_demand_term: TermKey | None,
    direction: str, demand_term: TermKey | None, anchor_binding: str,
    terms: tuple[TermKey, ...], boundary_entries: tuple[tuple[int, int], ...],
    goal_pairs: tuple[tuple[int, int], ...], depth: int,
    junction_component_count: int, resource_columns: tuple[int, ...],
    consumable_terms: frozenset[TermKey],
) -> tuple[object, ...]:
    exposed = _exposed_terms(terms, consumable_terms)
    exposed_columns = {column for column, _ in exposed}
    historical_internal = tuple(
        column for column in resource_columns if column not in exposed_columns
    )
    deficit = 26 - len(terms) if direction == "forward" else len(terms) - 1
    limits = (
        depth, MAX_DERIVATION_DEPTH - depth,
        len(goal_pairs), MAX_MOLECULE_LEAVES - len(goal_pairs),
        len(_goal_mask(goal_pairs)),
        MAX_CONSUMED_GOALS - len(_goal_mask(goal_pairs)),
        deficit, 3 - deficit,
        _junction_count(terms), MAX_LIVE_JUNCTION_TERMS - _junction_count(terms),
        junction_component_count,
        MAX_JUNCTION_COMPONENTS - junction_component_count,
    )
    exposed_columns_tuple = tuple(sorted(exposed_columns))
    resource_contract = (
        ("historical_frozen_internal", historical_internal),
        (("forward_live_source" if direction == "forward"
          else "backward_live_frontier"), exposed_columns_tuple),
        ("legally_shareable_exact_interface", exposed_columns_tuple),
    )
    return (
        _q_eq_signature(
            cone_id, cone_demand_term, direction, demand_term,
            anchor_binding, terms, boundary_entries, goal_pairs,
        ),
        exposed, goal_pairs, len(terms), deficit, junction_component_count,
        limits, resource_contract,
    )


def _exposed_terms(
    terms: Iterable[TermKey], consumable_terms: frozenset[TermKey],
) -> tuple[TermKey, ...]:
    records = compile_columns()
    return tuple(sorted(term for term in terms
                        if (spatial_class(records[term[0]]) != "margin"
                            or term in consumable_terms)))


@dataclass(frozen=True, slots=True)
class ContextMember:
    """One inseparable exact coordinate context in the candidate quotient."""

    member_id: str
    direction: str
    demand_term: TermKey | None
    terms: tuple[TermKey, ...]
    boundary_entries: tuple[tuple[int, int], ...]
    goal_pairs: tuple[tuple[int, int], ...]
    depth: int
    junction_component_count: int
    resource_columns: tuple[int, ...]
    derivation_contexts: tuple[tuple[str, ...], ...]
    cone_id: str = "global"
    cone_demand_term: TermKey | None = None
    consumable_terms: frozenset[TermKey] = frozenset()
    allowed_production_ids: frozenset[str] = frozenset()
    allowed_macro_ids: frozenset[str] = frozenset()
    anchor_binding: str = "signed_c0"

    def __post_init__(self) -> None:
        _require(self.direction in {"forward", "backward"},
                 "quotient member direction is invalid")
        _require(self.terms == tuple(sorted(self.terms))
                 and _columns_distinct(self.terms),
                 "quotient member terms are not canonical")
        _require(self.goal_pairs == tuple(sorted(self.goal_pairs))
                 and len(_goal_mask(self.goal_pairs))
                 == len(set(_goal_mask(self.goal_pairs))),
                 "quotient member goal pairing is malformed")
        _require(self.resource_columns
                 == tuple(sorted(set(self.resource_columns))),
                 "quotient member resource history is malformed")
        _require(self.derivation_contexts
                 and self.derivation_contexts == tuple(sorted(
                     set(self.derivation_contexts),
                     key=lambda row: (len(row), row),
                 )), "quotient member provenance is not inseparable/canonical")
        _require(self.depth == len(self.derivation_contexts[0]),
                 "quotient member depth does not bind its primary context")
        _require(self.anchor_binding == "signed_c0",
                 "quotient member anchor binding is invalid")
        _require(self.member_id == self.expected_id,
                 "quotient member ID does not bind its exact context")

    @classmethod
    def from_state(
        cls, state: ChartState, *,
        cone_id: str = "global",
        cone_demand_term: TermKey | None = None,
        consumable_terms: frozenset[TermKey] = frozenset(),
        allowed_production_ids: frozenset[str] = frozenset(),
        allowed_macro_ids: frozenset[str] = frozenset(),
    ) -> "ContextMember":
        payload = {
            "schema": "plan16_context_member_v1",
            "state_id": state.state_id,
            "derivation_contexts": [list(row)
                                    for row in state.derivation_contexts],
            "resource_columns": list(state.resource_columns),
            "cone_id": cone_id,
            "cone_demand": (None if cone_demand_term is None else
                            _term_data(cone_demand_term)),
            "anchor_binding": "signed_c0",
        }
        return cls(
            stable_digest(payload), state.direction, state.demand_term,
            state.terms, state.boundary_entries, state.goal_pairs, state.depth,
            state.junction_component_count, state.resource_columns,
            state.derivation_contexts, cone_id, cone_demand_term,
            consumable_terms, allowed_production_ids, allowed_macro_ids,
        )

    @property
    def expected_id(self) -> str:
        state_like = self.state_id
        return stable_digest({
            "schema": "plan16_context_member_v1",
            "state_id": state_like,
            "derivation_contexts": [list(row)
                                    for row in self.derivation_contexts],
            "resource_columns": list(self.resource_columns),
            "cone_id": self.cone_id,
            "cone_demand": (None if self.cone_demand_term is None else
                            _term_data(self.cone_demand_term)),
            "anchor_binding": self.anchor_binding,
        })

    @property
    def state_id(self) -> str:
        return stable_digest({
            "schema": "plan15_chart_application_state_v1",
            "direction": self.direction,
            "terms": [_term_data(term) for term in self.terms],
            "boundary": [list(row) for row in self.boundary_entries],
            "goal_pairs": [list(pair) for pair in self.goal_pairs],
            "demand": (None if self.demand_term is None
                       else _term_data(self.demand_term)),
            "junction_component_count": self.junction_component_count,
            "resource_columns": list(self.resource_columns),
        })

    @property
    def cone_binding(self) -> object:
        return (self.cone_id, self.cone_demand_term,
                "coordinate_root" if self.direction == "forward"
                else ("backward_demand", self.demand_term))

    @property
    def deficit(self) -> int:
        return (26 - len(self.terms) if self.direction == "forward"
                else len(self.terms) - 1)

    @property
    def q_eq(self) -> tuple[object, ...]:
        return _q_eq_signature(
            self.cone_id, self.cone_demand_term,
            self.direction, self.demand_term, self.anchor_binding, self.terms,
            self.boundary_entries, self.goal_pairs,
        )

    @property
    def q_app_seed(self) -> tuple[object, ...]:
        return _q_app_signature(
            self.cone_id, self.cone_demand_term,
            self.direction, self.demand_term, self.anchor_binding, self.terms,
            self.boundary_entries, self.goal_pairs, self.depth,
            self.junction_component_count, self.resource_columns,
            self.consumable_terms,
        )

    def as_state(self) -> ChartState:
        primary = self.derivation_contexts[0]
        return ChartState(
            self.direction, self.terms, self.boundary_entries,
            self.goal_pairs, len(self.goal_pairs), len(primary), primary,
            self.junction_component_count, self.demand_term,
            self.direction == "backward" and not primary,
            self.derivation_contexts, self.resource_columns,
        )


@dataclass(frozen=True, slots=True, order=True)
class OperationSignature:
    member_id: str
    family: str
    operation_id: str
    guard: str
    result_seed_digest: str | None
    result_application_id: str | None = None
    result_member_id: str | None = None
    partner_member_id: str | None = None


@dataclass(frozen=True, slots=True, order=True)
class RefinementSplit:
    round_index: int
    source_class_id: str
    result_class_ids: tuple[str, ...]
    left_member_id: str
    right_member_id: str
    distinguishing_family: str
    distinguishing_operation_id: str
    left_guard: str
    right_guard: str


@dataclass(frozen=True, slots=True)
class QuotientFrontier:
    family: str
    member_id: str
    operation_id: str
    checked: int

    def to_data(self) -> dict[str, object]:
        return {
            "family": self.family,
            "member_id": self.member_id,
            "operation_id": self.operation_id,
            "checked": self.checked,
        }


@lru_cache(maxsize=1)
def _obligation_rows() -> tuple[object, ...] | None:
    try:
        from u3_plan16_cones import compile_cone_atlas
        campaign = compile_cone_atlas()
    except (ImportError, NotImplementedError):
        return None
    return tuple(campaign.unique_obligations)


@lru_cache(maxsize=1)
def _obligation_index() -> tuple[
    Mapping[str, object], Mapping[TermKey, tuple[str, ...]],
    Mapping[TermKey, tuple[str, ...]],
] | None:
    rows = _obligation_rows()
    if rows is None:
        return None
    by_id = {row.obligation_id: row for row in rows}
    by_term: dict[TermKey, list[str]] = defaultdict(list)
    by_demand: dict[TermKey, list[str]] = defaultdict(list)
    for row in rows:
        by_demand[row.demand_term].append(row.obligation_id)
        for term in row.required_terms:
            by_term[term].append(row.obligation_id)
    return (
        by_id,
        {term: tuple(sorted(values)) for term, values in by_term.items()},
        {term: tuple(sorted(values)) for term, values in by_demand.items()},
    )


def _obligation_signature(member: ContextMember) -> tuple[str, str | None]:
    index = _obligation_index()
    if index is None:
        return "obligation_api_unavailable", None
    by_id, by_term, by_demand = index
    matching = []
    live = set(member.terms)
    candidate_ids = {
        obligation_id for term in live for obligation_id in by_term.get(term, ())
    }
    tested_demand = (member.demand_term if member.demand_term is not None
                     else member.cone_demand_term)
    if tested_demand is not None:
        candidate_ids.update(by_demand.get(tested_demand, ()))
    for obligation_id in sorted(candidate_ids):
        row = by_id[obligation_id]
        if row.cone_id != member.cone_id:
            continue
        demand = row.demand_term
        required = set(row.required_terms)
        if demand == tested_demand or required & live:
            matching.append((row.obligation_id, required <= live))
    return "tested", stable_digest(matching)


def _absorption_signature(member: ContextMember) -> tuple[str, str | None]:
    typed = (member.direction == "forward" and member.deficit == 3
             and len(member.goal_pairs) == 3 and len(member.terms) == 23)
    if not typed:
        return "not_typed", None
    registry = _term_registry(compile_grammar())
    records = compile_columns()
    known = tuple(sorted(
        (column, registry[(column, entries)])
        for column, entries in member.terms
        if records[column].profile not in FLEXIBLE_PROFILES
        and (column, entries) in registry
    ))
    request = FixedSupportClosureRequest(
        stable_digest(("plan16_absorption_member", member.member_id)), 26,
        tuple(sorted(column for column, _ in member.terms)),
        tuple(column for column, _ in known),
        tuple(term for _, term in known), member.goal_pairs, 3,
    )
    result = attempt_fixed_support_closure(request)
    return str(result["status"]), stable_digest(result)


def _result_seed(result: object, source: ContextMember) -> tuple[object, ...]:
    terms = getattr(result, "terms", getattr(result, "frontier_terms", None))
    _require(type(terms) is tuple,
             "operation result has no exact term/frontier tuple")
    direction = ("backward" if hasattr(result, "frontier_terms") else
                 str(getattr(result, "direction", "forward")))
    demand = getattr(result, "demand_term", None)
    return _q_app_signature(
        source.cone_id, source.cone_demand_term, direction, demand,
        source.anchor_binding, terms, getattr(result, "boundary_entries"),
        getattr(result, "goal_pairs"), getattr(result, "depth"),
        getattr(result, "junction_component_count"),
        getattr(result, "resource_columns"), source.consumable_terms,
    )


def _result_observation(
    result: object | None, source: ContextMember,
    retained_by_application: Mapping[
        tuple[str, str, tuple[object, ...]], ContextMember
    ], *, operation_id: str,
) -> tuple[str | None, str | None, str | None]:
    """Bind a transition to one concrete retained or external application.

    A seed digest is only a diagnostic observable.  Refinement follows the
    exact result member when it is retained; otherwise it follows an explicit
    immutable external application ID, so later splits can never be collapsed
    through a digest-to-set lookup.
    """

    if result is None:
        return None, None, None
    seed = _result_seed(result, source)
    seed_digest = stable_digest(seed)
    if isinstance(result, ChartState):
        candidate = ContextMember.from_state(
            result, cone_id=source.cone_id,
            cone_demand_term=source.cone_demand_term,
            consumable_terms=source.consumable_terms,
            allowed_production_ids=source.allowed_production_ids,
            allowed_macro_ids=source.allowed_macro_ids,
        )
        application_id = candidate.member_id
        retained = retained_by_application.get((
            source.cone_id, result.state_id, result.application_key,
        ))
        # Chart construction merges all exact derivations of one application
        # key.  A freshly replayed child therefore normally has fewer
        # provenance contexts than the retained member it reaches.  Member-ID
        # equality would misclassify that edge as external and prevent a
        # downstream class split from propagating to its predecessor.  The
        # literal application key identifies the state; provenance containment
        # proves that this concrete application is represented by the merged
        # retained member.  A non-contained derivation remains an external
        # application rather than being silently folded into the quotient.
        retained_id = None
        if retained is not None:
            child_contexts = set(result.derivation_contexts)
            retained_contexts = set(retained.derivation_contexts)
            if child_contexts <= retained_contexts:
                retained_id = retained.member_id
        return seed_digest, application_id, retained_id
    result_id = getattr(result, "result_id", None)
    application_id = stable_digest({
        "schema": "plan16_external_operation_application_v1",
        "source_member_id": source.member_id,
        "operation_id": operation_id,
        "result_type": type(result).__name__,
        "literal_result_id": result_id,
        "result_seed": repr(seed),
    })
    return seed_digest, application_id, None


def _meet_signature(
    forward: ContextMember, backward: ContextMember,
    consumable_terms: frozenset[TermKey] | None = None,
) -> tuple[str, str | None]:
    guard, seed_digest, _, _ = _meet_observation(
        forward, backward, consumable_terms,
    )
    return guard, seed_digest


def _meet_observation(
    forward: ContextMember, backward: ContextMember,
    consumable_terms: frozenset[TermKey] | None = None,
) -> tuple[str, str | None, str | None, str | None]:
    if forward.direction != "forward" or backward.direction != "backward":
        return "direction_mismatch", None, None, None
    if ((forward.cone_id, forward.cone_demand_term)
            != (backward.cone_id, backward.cone_demand_term)):
        return "cone_mismatch", None, None, None
    if any(column in set(fixed_anchor().indices)
           for column, _ in backward.terms):
        return "backward_frontier_consumes_fixed_anchor", None, None, None
    if not set(backward.terms) <= set(forward.terms):
        return "frontier_not_live", None, None, None
    allowed = {column for column, _ in backward.terms}
    if ((set(forward.resource_columns) & set(backward.resource_columns))
            - allowed):
        return "resource_overlap", None, None, None
    if set(_goal_mask(forward.goal_pairs)) & set(_goal_mask(backward.goal_pairs)):
        return "goal_overlap", None, None, None
    goal_pairs = _canonical_pairs(
        forward.goal_pairs + backward.goal_pairs
    )
    if len(goal_pairs) > MAX_MOLECULE_LEAVES:
        return "leaf_cap", None, None, None
    eligible_contexts = tuple(
        left + right
        for left in forward.derivation_contexts
        for right in backward.derivation_contexts
        if len(left) + len(right) <= MAX_DERIVATION_DEPTH
    )
    if not eligible_contexts:
        return "depth_cap", None, None, None
    demand = backward.demand_term
    _require(demand is not None, "backward quotient member lost demand")
    remaining = set(forward.terms) - set(backward.terms)
    if any(column == demand[0] for column, _ in remaining):
        return "demand_target_collision", None, None, None
    result = tuple(sorted(remaining | {demand}))
    if not _columns_distinct(result):
        return "support_collision", None, None, None
    if 26 - len(result) > 3:
        return "deficit_cap", None, None, None
    boundary = add_sparse(
        forward.boundary_entries, backward.boundary_entries,
    )
    if _difference(result, compile_grammar().root_terms) != boundary:
        return "boundary_mismatch", None, None, None
    component_counts, replayed_resources = (
        _extended_context_observations(eligible_contexts)
    )
    if len(component_counts) != 1:
        return "context_component_divergence", None, None, None
    components = next(iter(component_counts))
    if components > MAX_JUNCTION_COMPONENTS:
        return "junction_component_cap", None, None, None
    resources = tuple(sorted(set(forward.resource_columns)
                             | set(backward.resource_columns)))
    _require(replayed_resources == {resources},
             "extended meet resource history does not replay")
    depth = min(len(context) for context in eligible_contexts)
    seed = _q_app_signature(
        forward.cone_id, forward.cone_demand_term,
        "forward", None, forward.anchor_binding, result, boundary, goal_pairs,
        depth, components, resources,
        (forward.consumable_terms if consumable_terms is None
         else consumable_terms),
    )
    application_id = stable_digest({
        "schema": "plan16_exact_meet_application_v1",
        "forward_member_id": forward.member_id,
        "backward_member_id": backward.member_id,
        "result_seed": repr(seed),
    })
    return "compatible", stable_digest(seed), application_id, None


def _implicit_signature(
    member: ContextMember, family: str,
) -> OperationSignature:
    """Bind the complete absent-operation complement by exposed observables.

    Unary and macro ledgers enumerate only source-incident candidates.  Since
    every future-consumable exact term is exposed in ``Q_app``, all omitted
    operations have the same literal first-guard disposition
    (source/interface absent) for every member of a seed class.  This row
    records that complement instead of silently mistaking an index for
    exhaustive coverage.
    """

    digest = stable_digest(member.q_app_seed)
    return OperationSignature(
        member.member_id, family, "implicit_complement:" + digest,
        ("required_exact_source_absent" if family == "unary" else
         "macro_interface_absent"), None,
    )


@dataclass(frozen=True, slots=True)
class QuotientAtlas:
    members: tuple[ContextMember, ...]
    q_eq_classes: tuple[tuple[str, ...], ...]
    q_app_classes: tuple[tuple[str, ...], ...]
    operation_ledger: tuple[OperationSignature, ...]
    refinement_rounds: int
    split_ledger: tuple[RefinementSplit, ...]
    frontier: QuotientFrontier | None
    upstream_frontier: QuotientFrontier | None
    registry_kind: str

    @property
    def complete_congruence(self) -> bool:
        return self.frontier is None and self.upstream_frontier is None

    @property
    def stable_on_retained_domain(self) -> bool:
        return self.frontier is None

    @property
    def member_class(self) -> Mapping[str, int]:
        return {member_id: ordinal
                for ordinal, members in enumerate(self.q_app_classes)
                for member_id in members}

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        q_eq_hist = Counter(len(row) for row in self.q_eq_classes)
        q_app_hist = Counter(len(row) for row in self.q_app_classes)
        families = Counter(row.family for row in self.operation_ledger)
        output = {
            "kind": "plan16_exact_relative_margin_quotient",
            "status": ("complete_declared_compositional_congruence"
                       if self.complete_congruence else
                       ("stable_on_retained_domain_only"
                        if self.stable_on_retained_domain else
                        "candidate_annotation_at_operation_frontier")),
            "registry_kind": self.registry_kind,
            "member_count": len(self.members),
            "q_eq_class_count": len(self.q_eq_classes),
            "q_app_class_count": len(self.q_app_classes),
            "q_eq_size_histogram": dict(sorted(q_eq_hist.items())),
            "q_app_size_histogram": dict(sorted(q_app_hist.items())),
            "compression_ratio": (len(self.members) / len(self.q_app_classes)
                                  if self.q_app_classes else 0),
            "operation_signature_count": len(self.operation_ledger),
            "operation_family_counts": dict(sorted(families.items())),
            "complete_transition_ledger": self.frontier is None,
            "refinement_rounds": self.refinement_rounds,
            "refinement_split_count": len(self.split_ledger),
            "frontier": None if self.frontier is None else self.frontier.to_data(),
            "upstream_frontier": (None if self.upstream_frontier is None else
                                  self.upstream_frontier.to_data()),
            "q_eq_authorizes_application": False,
            "quotient_authorizes_composition": self.complete_congruence,
            "member_set_sha256": _streaming_list_digest(
                member.member_id for member in self.members
            ),
            "class_set_sha256": stable_digest(self.q_app_classes),
            "operation_ledger_sha256": _streaming_list_digest(
                (row.member_id, row.family, row.operation_id,
                 row.guard, row.result_seed_digest,
                 row.result_application_id, row.result_member_id,
                 row.partner_member_id)
                for row in self.operation_ledger
            ),
            "split_ledger_sha256": _streaming_list_digest(
                (row.round_index, row.source_class_id,
                 row.result_class_ids, row.left_member_id,
                 row.right_member_id, row.distinguishing_family,
                 row.distinguishing_operation_id,
                 row.left_guard, row.right_guard)
                for row in self.split_ledger
            ),
        }
        output["quotient_sha256"] = stable_digest(output)
        if include_rows:
            output["classes"] = [list(row) for row in self.q_app_classes]
            output["operation_ledger"] = [
                {
                    "member_id": row.member_id,
                    "family": row.family,
                    "operation_id": row.operation_id,
                    "guard": row.guard,
                    "result_seed_digest": row.result_seed_digest,
                    "result_application_id": row.result_application_id,
                    "result_member_id": row.result_member_id,
                    "partner_member_id": row.partner_member_id,
                } for row in self.operation_ledger
            ]
            output["split_ledger"] = [
                {
                    "round_index": row.round_index,
                    "source_class_id": row.source_class_id,
                    "result_class_ids": list(row.result_class_ids),
                    "left_member_id": row.left_member_id,
                    "right_member_id": row.right_member_id,
                    "distinguishing_family": row.distinguishing_family,
                    "distinguishing_operation_id": (
                        row.distinguishing_operation_id
                    ),
                    "left_guard": row.left_guard,
                    "right_guard": row.right_guard,
                } for row in self.split_ledger
            ]
        return output


def _classes(
    members: Sequence[ContextMember], keys: Mapping[str, object],
) -> tuple[tuple[str, ...], ...]:
    grouped: dict[object, list[str]] = defaultdict(list)
    for member in members:
        grouped[keys[member.member_id]].append(member.member_id)
    return tuple(sorted((tuple(sorted(values)) for values in grouped.values()),
                        key=lambda row: row))


def _id_classes(
    member_ids: Sequence[str], keys: Mapping[str, object],
) -> tuple[tuple[str, ...], ...]:
    grouped: dict[object, list[str]] = defaultdict(list)
    for member_id in member_ids:
        grouped[keys[member_id]].append(member_id)
    return tuple(sorted((tuple(sorted(values)) for values in grouped.values()),
                        key=lambda row: row))


def _operation_observation(
    row: OperationSignature, class_by_member: Mapping[str, int],
) -> tuple[object, ...]:
    if row.result_member_id is not None:
        _require(row.result_member_id in class_by_member,
                 "operation result member is absent from retained partition")
        result: object = (
            "retained_member_class", class_by_member[row.result_member_id]
        )
    elif row.result_application_id is not None:
        result = ("external_application", row.result_application_id)
    else:
        result = None
    partner = (None if row.partner_member_id is None else
               ("partner_member_class",
                class_by_member[row.partner_member_id]))
    return (
        row.family, row.operation_id, row.guard, result, partner,
    )


def _refine_operation_classes(
    member_ids: Sequence[str], seed_keys: Mapping[str, object],
    ledger: Sequence[OperationSignature],
) -> tuple[tuple[tuple[str, ...], ...], int, tuple[RefinementSplit, ...]]:
    """Refine exact member classes and retain every round's first split guard."""

    ordered_ids = tuple(sorted(member_ids))
    current = _id_classes(ordered_ids, seed_keys)
    grouped: dict[str, list[OperationSignature]] = defaultdict(list)
    for row in ledger:
        grouped[row.member_id].append(row)
    _require(set(grouped) == set(ordered_ids),
             "complete quotient ledger does not cover every retained member")
    splits: list[RefinementSplit] = []
    rounds = 0
    while True:
        rounds += 1
        class_by_member = {
            member_id: ordinal for ordinal, values in enumerate(current)
            for member_id in values
        }
        observations = {
            member_id: tuple(
                _operation_observation(row, class_by_member)
                for row in sorted(grouped[member_id])
            ) for member_id in ordered_ids
        }
        keys = {member_id: (seed_keys[member_id], observations[member_id])
                for member_id in ordered_ids}
        refined = _id_classes(ordered_ids, keys)
        if refined == current:
            break
        refined_class = {
            member_id: values for values in refined for member_id in values
        }
        for source in current:
            children = tuple(sorted({refined_class[value] for value in source}))
            if len(children) <= 1:
                continue
            left = children[0][0]
            right = next(values[0] for values in children[1:])
            left_rows = observations[left]
            right_rows = observations[right]
            differing = next(
                (pair for pair in zip(left_rows, right_rows)
                 if pair[0] != pair[1]),
                (("seed", "seed", "seed", None, None),
                 ("seed", "seed", "seed", None, None)),
            )
            splits.append(RefinementSplit(
                rounds, stable_digest(source),
                tuple(stable_digest(values) for values in children),
                left, right, str(differing[0][0]), str(differing[0][1]),
                str(differing[0][2]), str(differing[1][2]),
            ))
        current = refined
        _require(rounds <= len(ordered_ids),
                 "quotient refinement did not terminate")
    return current, rounds, tuple(splits)


@lru_cache(maxsize=1)
def compile_quotient() -> QuotientAtlas:
    charts = compile_charts()
    overlay_complete = False
    overlay_marker = "cone_overlay_api_unavailable"
    try:
        from u3_plan16_cones import compile_cone_atlas
        cone_atlas = compile_cone_atlas()
    except (ImportError, NotImplementedError):
        cone_atlas = None
    state_map = {
        state.state_id: state for state in (
            *charts.forward_states, *charts.backward_states,
            *((() if cone_atlas is None else
               cone_atlas.exact_overlay_states)),
        )
    }
    if cone_atlas is not None:
        overlay_complete = cone_atlas.complete
        overlay_marker = ("cone_overlay_complete" if overlay_complete else
                          "cone_overlay_frontier")
    productions = tuple(sorted(_production_registry(),
                               key=lambda row: row.production_id))
    production_by_id = {
        production.production_id: production for production in productions
    }
    abstract = compile_abstract_parallel_chart()
    specs: dict[tuple[str, str], tuple[
        ChartState, str, TermKey | None, frozenset[TermKey],
        frozenset[str], frozenset[str]
    ]] = {}
    if cone_atlas is None:
        allowed = frozenset(production_by_id)
        macros = frozenset(row.item_id for row in abstract.items)
        consumable = frozenset(
            term for production in productions
            for term in (production.required_terms + production.produced_terms)
        ) | frozenset(
            term for macro in abstract.items
            for term in macro.required_terms + macro.produced_terms
        ) | frozenset(
            term for state in charts.backward_states for term in state.terms
        )
        for state in state_map.values():
            cone_id = ("fallback_coordinate_global"
                       if state.direction == "forward" else
                       stable_digest(("fallback_demand", state.demand_term)))
            cone_demand = state.demand_term
            specs[(cone_id, state.state_id)] = (
                state, cone_id, cone_demand, consumable, allowed, macros,
            )
    else:
        obligations_by_demand = cone_atlas.obligations_by_demand
        backwards_by_demand: dict[TermKey, list[ChartState]] = defaultdict(list)
        for state in charts.backward_states:
            _require(state.demand_term is not None,
                     "backward state has no demand binding")
            backwards_by_demand[state.demand_term].append(state)
        for cone in cone_atlas.cones:
            allowed = frozenset(cone.production_ids)
            endpoint_terms = set(cone.endpoint_terms)
            relevant_macros = tuple(
                macro for macro in abstract.items
                if endpoint_terms & set(
                    macro.required_terms + macro.produced_terms
                )
            )
            macro_ids = frozenset(macro.item_id for macro in relevant_macros)
            consumable = frozenset(
                term for production_id in allowed
                if production_id in production_by_id
                for term in (
                    production_by_id[production_id].required_terms
                    + production_by_id[production_id].produced_terms
                )
            ) | frozenset(
                term for macro in relevant_macros
                for term in macro.required_terms + macro.produced_terms
            ) | frozenset(
                term for obligation in obligations_by_demand.get(
                    cone.demand_term, ()
                ) for term in obligation.required_terms
            ) | frozenset(
                term for state in backwards_by_demand.get(cone.demand_term, ())
                for term in state.terms
            )
            selected_ids = set(cone.state_ids)
            selected_ids.update(
                state.state_id
                for state in backwards_by_demand.get(cone.demand_term, ())
            )
            for state_id in sorted(selected_ids):
                state = state_map.get(state_id)
                if state is None:
                    continue
                specs[(cone.cone_id, state_id)] = (
                    state, cone.cone_id, cone.demand_term, consumable,
                    allowed, macro_ids,
                )
    ordered_specs = tuple(sorted(specs.values(), key=lambda row: (
        row[1], row[0].state_id,
    )))
    retained_specs = ordered_specs[:MAX_QUOTIENT_MEMBERS]
    members = tuple(ContextMember.from_state(
        state, cone_id=cone_id, cone_demand_term=cone_demand,
        consumable_terms=consumable, allowed_production_ids=allowed,
        allowed_macro_ids=macro_ids,
    ) for state, cone_id, cone_demand, consumable, allowed, macro_ids
                    in retained_specs)
    member_by_id = {row.member_id: row for row in members}
    retained_by_application: dict[
        tuple[str, str, tuple[object, ...]], ContextMember
    ] = {}
    for member in members:
        state = member.as_state()
        key = (member.cone_id, state.state_id, state.application_key)
        _require(key not in retained_by_application,
                 "retained quotient repeats a cone/application key")
        retained_by_application[key] = member
    q_eq = _classes(members, {row.member_id: row.q_eq for row in members})
    seed_keys = {row.member_id: row.q_app_seed for row in members}
    current = _classes(members, seed_keys)
    registry_kind = ("g15_plus" if any(
        production.production_id not in {
            row.production_id for row in compile_grammar().productions
        } for production in productions
    ) else "plan15_base_fallback")

    # Exact inverted indices avoid a member x production Cartesian product.
    forward_index: dict[TermKey, list[GrammarProduction]] = defaultdict(list)
    backward_index: dict[TermKey, list[GrammarProduction]] = defaultdict(list)
    for production in productions:
        for term in production.required_terms:
            forward_index[term].append(production)
        for term in production.produced_terms:
            backward_index[term].append(production)

    ledger: list[OperationSignature] = []
    if len(retained_specs) < len(ordered_specs):
        (next_state, next_cone_id, next_cone_demand, next_consumable,
         next_allowed, next_macros) = ordered_specs[len(retained_specs)]
        upstream_frontier = QuotientFrontier(
                    "members", ContextMember.from_state(
                        next_state, cone_id=next_cone_id,
                        cone_demand_term=next_cone_demand,
                        consumable_terms=next_consumable,
                        allowed_production_ids=next_allowed,
                        allowed_macro_ids=next_macros,
                    ).member_id, "include_member", 0,
                )
    elif not overlay_complete:
        upstream_frontier = QuotientFrontier(
            "cone_overlay", members[0].member_id if members else "0" * 64,
            overlay_marker, 0,
        )
    else:
        upstream_frontier = None
    frontier = None

    def append(
        member_id: str, family: str, operation_id: str,
        guard: str, result_seed_digest: str | None,
        result_application_id: str | None = None,
        result_member_id: str | None = None,
        partner_member_id: str | None = None,
    ) -> bool:
        nonlocal frontier
        if len(ledger) >= MAX_OPERATION_SIGNATURES:
            frontier = QuotientFrontier(
                family, member_id, operation_id, len(ledger)
            )
            return False
        ledger.append(OperationSignature(
            member_id, family, operation_id, guard, result_seed_digest,
            result_application_id, result_member_id, partner_member_id,
        ))
        return True

    # Every retained concrete member receives a complete operation family.
    # Singleton seed classes are not exempt: an operation can enter a class
    # which splits only in a later refinement round.
    for member in (() if frontier is not None else members):
        index = forward_index if member.direction == "forward" else backward_index
        candidate = {production.production_id: production
                     for term in member.terms for production in index.get(term, ())
                     if production.production_id
                     in member.allowed_production_ids}
        for production in sorted(candidate.values(),
                                 key=lambda row: row.production_id):
            result, guard = _apply(member.as_state(), production)
            result_digest, application_id, result_member_id = (
                _result_observation(
                    result, member, retained_by_application,
                    operation_id=production.production_id,
                )
            )
            if not append(member.member_id, "unary", production.production_id,
                          guard, result_digest, application_id,
                          result_member_id):
                break
        if frontier is not None:
            break
        implicit = _implicit_signature(member, "unary")
        if not append(implicit.member_id, implicit.family,
                      implicit.operation_id, implicit.guard,
                      implicit.result_seed_digest):
            break
        guard, result = _obligation_signature(member)
        if not append(member.member_id, "obligation", "all", guard, result):
            break
        guard, result = _absorption_signature(member)
        if not append(member.member_id, "absorption", "typed", guard, result):
            break

    # Parallel observations are exact applications of root-independent
    # abstract macros, not unions of two coordinate roots.  Source-absent
    # macros are implicit in the fully exposed observable-term set; every
    # source-contained macro is replayed and appears in the ledger.
    if frontier is None:
        macros = abstract.items
        forward_macros: dict[TermKey, list[object]] = defaultdict(list)
        backward_macros: dict[TermKey, list[object]] = defaultdict(list)
        for macro in macros:
            for term in macro.required_terms:
                forward_macros[term].append(macro)
            for term in macro.produced_terms:
                backward_macros[term].append(macro)
        for member in members:
            state = member.as_state()
            live = set(member.terms)
            index = (forward_macros if member.direction == "forward"
                     else backward_macros)
            candidates = {
                macro.item_id: macro
                for term in member.terms for macro in index.get(term, ())
                if (macro.item_id in member.allowed_macro_ids
                    and ((set(macro.required_terms) <= live)
                    if member.direction == "forward"
                    else (set(macro.produced_terms) <= live)))
            }
            for macro in sorted(candidates.values(),
                                key=lambda row: row.item_id):
                if member.direction == "forward":
                    result, guard = _apply_g15_parallel_forward(state, macro)
                else:
                    result, guard = _apply_g15_parallel_backward(state, macro)
                result_digest, application_id, result_member_id = (
                    _result_observation(
                        result, member, retained_by_application,
                        operation_id=macro.item_id,
                    )
                )
                if not append(member.member_id, "parallel", macro.item_id,
                              guard, result_digest, application_id,
                              result_member_id):
                    break
            if frontier is not None:
                break
            implicit = _implicit_signature(member, "parallel")
            if not append(implicit.member_id, implicit.family,
                          implicit.operation_id, implicit.guard,
                          implicit.result_seed_digest):
                break

    if frontier is None:
        forwards = [row for row in members if row.direction == "forward"]
        backwards = [row for row in members if row.direction == "backward"]
        f_index: dict[tuple[str, TermKey], set[str]] = defaultdict(set)
        b_index: dict[tuple[str, TermKey], set[str]] = defaultdict(set)
        for row in forwards:
            for term in row.terms:
                f_index[(row.cone_id, term)].add(row.member_id)
        for row in backwards:
            for term in row.terms:
                b_index[(row.cone_id, term)].add(row.member_id)
        for member in members:
            if member.direction == "forward":
                candidate_ids = {
                    member_id for term in member.terms
                    for member_id in b_index.get((member.cone_id, term), ())
                    if set(member_by_id[member_id].terms) <= set(member.terms)
                }
            else:
                candidate_ids: set[str] | None = None
                for term in member.terms:
                    values = f_index.get((member.cone_id, term), set())
                    candidate_ids = (set(values) if candidate_ids is None
                                     else candidate_ids & values)
                candidate_ids = candidate_ids or set()
            for partner_id in sorted(candidate_ids):
                partner = member_by_id[partner_id]
                forward, backward = (
                    (member, partner) if member.direction == "forward"
                    else (partner, member)
                )
                guard, result, application_id, result_member_id = (
                    _meet_observation(forward, backward)
                )
                if not append(
                    member.member_id, "meet", partner.member_id, guard, result,
                    application_id, result_member_id, partner.member_id,
                ):
                    break
            if frontier is not None:
                break

    if frontier is None:
        # Meet candidates are complete intersections of every backward
        # frontier term posting.  The exposed term/resource/goal signature
        # binds the omitted non-containing complement just as for unary and
        # macro operations.
        for member in members:
            implicit = _implicit_signature(member, "meet")
            if not append(implicit.member_id, implicit.family,
                          implicit.operation_id, "frontier_not_live", None):
                break

    # A capped ledger is deliberately not used to refine/authorize anything.
    if frontier is not None:
        return QuotientAtlas(
            members, q_eq, current, tuple(sorted(ledger)), 0, (), frontier,
            upstream_frontier, registry_kind,
        )

    current, rounds, splits = _refine_operation_classes(
        tuple(member_by_id), seed_keys, tuple(ledger),
    )
    return QuotientAtlas(
        members, q_eq, current, tuple(sorted(ledger)), rounds, splits, None,
        upstream_frontier, registry_kind,
    )


def quotient_report() -> dict[str, object]:
    return compile_quotient().to_data(include_rows=False)


__all__ = [
    "ContextMember", "MAX_OPERATION_SIGNATURES", "MAX_QUOTIENT_MEMBERS",
    "OperationSignature", "Plan16QuotientError", "QuotientAtlas",
    "RefinementSplit",
    "QuotientFrontier", "compile_quotient", "quotient_report",
]
