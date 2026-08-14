#!/usr/bin/env python3
"""Exact, cursor-bound scheduling for the Plan-18 exchange campaign.

The independent mathematical census is finite and complete on the 1,757
decorated representatives.  History routes are not collapsed to one arbitrary
path: each mathematical terminal keeps every class that can change future
resource, companion-port, authority, or peak-weight behaviour.  Work limits
are transactional and every unfinished stage returns the literal first
unvisited proposal in a replay-checked cursor.

Raw-core promotion and coupled-teacher reconstruction are separate scientific
obligations.  They never become ``complete`` merely because representative
work or an abstract equality has been seen.
"""

from __future__ import annotations

from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from typing import Mapping, Sequence, TypeVar

from plan17_records import TermKey
from plan18_records import DirectedExactRelation, SingleSeedTerminal, TerminalRoute
from u3_branch import stable_digest
from u3_plan18_coefficients import (
    NonlinearFiberHandoff, Plan18CoefficientRequest,
    coefficient_request, nonlinear_fiber_handoff,
)
from u3_plan18_cover import (
    RootedExchangeState, apply_exact_substitution, apply_seed_terminal,
    coefficient_discovery, defect_profile, reconstruct_root,
)
from plan14_records import add_sparse, negate_sparse
from plan17_records import term_sum


MAX_INDEPENDENT_REP_PRODUCTS = 48_328
MAX_CROSS_EXCHANGE_DEPTH = 3
MAX_TRANSIENT_WEIGHT = 32
MAX_RELATION_PLACEMENT_ATTEMPTS = 1_000_000
MAX_RETAINED_EXACT_STATES = 100_000
MAX_LINKED_COUPLED_PROPOSALS = 100_000


class Plan18SearchError(ValueError):
    """The deterministic scheduler, cursor, or exact state is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan18SearchError(message)


def _hex(value: object) -> bool:
    return (type(value) is str and len(value) == 64
            and all(character in "0123456789abcdef" for character in value))


def _term_data(value: TermKey) -> list[object]:
    return [value[0], [list(row) for row in value[1]]]


@dataclass(frozen=True, slots=True)
class IndependentProposal:
    core_id: str
    lane: str
    terminal_ids: tuple[str, ...]
    proposal_id: str

    def __post_init__(self) -> None:
        expected = stable_digest({
            "schema": "plan18_independent_terminal_product_v2",
            "core": self.core_id,
            "terminal_ids": list(self.terminal_ids),
        })
        _require(
            _hex(self.core_id)
            and self.lane in {
                "observed_orbit_triple", "mixed_high_low_low",
            }
            and type(self.terminal_ids) is tuple
            and self.terminal_ids
            and all(_hex(row) for row in self.terminal_ids)
            and _hex(self.proposal_id)
            and self.proposal_id == expected,
            "independent proposal is malformed or unbound",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "independent_terminal_product",
            "core_id": self.core_id,
            "lane": self.lane,
            "terminal_ids": list(self.terminal_ids),
            "proposal_id": self.proposal_id,
        }


@dataclass(frozen=True, slots=True)
class RouteContextProposal:
    independent_proposal_id: str
    core_id: str
    lane: str
    terminal_route_pairs: tuple[tuple[str, str], ...]
    proposal_id: str

    def __post_init__(self) -> None:
        expected = stable_digest({
            "schema": "plan18_independent_route_context_v1",
            "independent": self.independent_proposal_id,
            "core": self.core_id,
            "pairs": [list(row) for row in self.terminal_route_pairs],
        })
        _require(
            _hex(self.independent_proposal_id) and _hex(self.core_id)
            and self.lane in {
                "observed_orbit_triple", "mixed_high_low_low",
            }
            and type(self.terminal_route_pairs) is tuple
            and self.terminal_route_pairs
            == tuple(sorted(self.terminal_route_pairs))
            and all(len(row) == 2 and _hex(row[0]) and _hex(row[1])
                    for row in self.terminal_route_pairs)
            and self.proposal_id == expected,
            "route-context proposal is malformed or unbound",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "independent_route_context",
            "independent_proposal_id": self.independent_proposal_id,
            "core_id": self.core_id,
            "lane": self.lane,
            "terminal_route_pairs": [
                list(row) for row in self.terminal_route_pairs
            ],
            "proposal_id": self.proposal_id,
        }


@dataclass(frozen=True, slots=True)
class RawReplayProposal:
    representative_core_id: str
    raw_core_id: str
    lane: str
    independent_proposal_id: str
    transport_element_id: str
    representative_terminal_ids: tuple[str, ...]
    raw_terminal_ids: tuple[str, ...]
    proposal_id: str

    def __post_init__(self) -> None:
        expected = stable_digest({
            "schema": "plan18_raw_independent_replay_v2",
            "representative": self.representative_core_id,
            "raw_core": self.raw_core_id,
            "independent": self.independent_proposal_id,
            "transport": self.transport_element_id,
            "representative_terminals": list(
                self.representative_terminal_ids
            ),
            "raw_terminals": list(self.raw_terminal_ids),
        })
        _require(
            _hex(self.representative_core_id) and _hex(self.raw_core_id)
            and _hex(self.independent_proposal_id)
            and _hex(self.transport_element_id)
            and self.lane in {
                "observed_orbit_triple", "mixed_high_low_low",
            }
            and self.representative_terminal_ids
            and self.representative_terminal_ids
            == tuple(sorted(self.representative_terminal_ids))
            and self.raw_terminal_ids
            and self.raw_terminal_ids == tuple(sorted(self.raw_terminal_ids))
            and all(_hex(row) for row in (
                self.representative_terminal_ids + self.raw_terminal_ids
            ))
            and self.proposal_id == expected,
            "raw replay proposal is malformed or unbound",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "raw_independent_replay",
            "representative_core_id": self.representative_core_id,
            "raw_core_id": self.raw_core_id,
            "lane": self.lane,
            "independent_proposal_id": self.independent_proposal_id,
            "transport_element_id": self.transport_element_id,
            "representative_terminal_ids": list(
                self.representative_terminal_ids
            ),
            "raw_terminal_ids": list(self.raw_terminal_ids),
            "proposal_id": self.proposal_id,
        }


@dataclass(frozen=True, slots=True)
class ExchangeProposal:
    source_state_id: str
    relation_id: str
    owner_assignment: tuple[tuple[TermKey, tuple[str, ...]], ...]
    depth: int
    lane: str
    cross_ancestry: bool
    proposal_id: str

    def __post_init__(self) -> None:
        payload = {
            "schema": "plan18_exact_relation_placement_v2",
            "state": self.source_state_id,
            "relation": self.relation_id,
            "owners": [[_term_data(key), list(values)]
                       for key, values in self.owner_assignment],
            "depth": self.depth,
            "cross_ancestry": self.cross_ancestry,
        }
        _require(
            _hex(self.source_state_id) and _hex(self.relation_id)
            and self.owner_assignment == tuple(sorted(self.owner_assignment))
            and all(values == tuple(sorted(set(values))) and values
                    for _, values in self.owner_assignment)
            and type(self.depth) is int
            and 1 <= self.depth <= MAX_CROSS_EXCHANGE_DEPTH
            and self.lane in {
                "observed_orbit_triple", "mixed_high_low_low",
            }
            and type(self.cross_ancestry) is bool
            and self.proposal_id == stable_digest(payload),
            "exchange proposal is malformed or unbound",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "exact_relation_placement",
            "source_state_id": self.source_state_id,
            "relation_id": self.relation_id,
            "owner_assignment": [
                [_term_data(key), list(owners)]
                for key, owners in self.owner_assignment
            ],
            "depth": self.depth,
            "lane": self.lane,
            "cross_ancestry": self.cross_ancestry,
            "proposal_id": self.proposal_id,
        }


@dataclass(frozen=True, slots=True)
class SearchCursor:
    convention: str
    stage: str
    ordering_sha256: str
    processed_prefix_sha256: str
    next_index: int
    next_proposal: dict[str, object]
    replay_checkpoint_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _require(
            self.convention == "inclusive_first_unvisited_zero_based"
            and self.stage in {
                "independent_terminal_product", "independent_route_context",
                "raw_core_replay", "exact_relation_placement",
                "route_retained_state_cap", "placement_retained_state_cap",
            }
            and _hex(self.ordering_sha256)
            and _hex(self.processed_prefix_sha256)
            and type(self.next_index) is int
            and self.next_index >= 0
            and type(self.next_proposal) is dict
            and _hex(self.next_proposal.get("proposal_id"))
            and type(self.replay_checkpoint_ids) is tuple
            and len(self.replay_checkpoint_ids) <= 16
            and all(_hex(row) for row in self.replay_checkpoint_ids),
            "search cursor is not a strict inclusive prefix",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "convention": self.convention,
            "stage": self.stage,
            "ordering_sha256": self.ordering_sha256,
            "processed_count": self.next_index,
            "processed_prefix_sha256": self.processed_prefix_sha256,
            "next_index": self.next_index,
            "next_proposal": self.next_proposal,
            "replay_checkpoint_ids": list(self.replay_checkpoint_ids),
        }


@dataclass(frozen=True, slots=True)
class PrefixRun:
    processed_count: int
    processed_prefix_sha256: str
    visited_indices: tuple[int, ...]
    cursor: SearchCursor | None


ProposalT = TypeVar("ProposalT")


def _prefix_seed(stage: str) -> str:
    return stable_digest({
        "schema": "plan18_scheduler_prefix_v1", "stage": stage,
    })


def _prefix_add(prefix: str, proposal_id: str) -> str:
    return stable_digest({
        "schema": "plan18_scheduler_prefix_step_v1",
        "prefix": prefix, "proposal_id": proposal_id,
    })


def _prefix_digest(stage: str, proposal_ids: Sequence[str]) -> str:
    value = _prefix_seed(stage)
    for proposal_id in proposal_ids:
        value = _prefix_add(value, proposal_id)
    return value


def _proposal_id(row: object) -> str:
    value = getattr(row, "proposal_id", None)
    _require(_hex(value), "scheduled proposal has no exact identity")
    return value


def _validate_cursor(
    cursor: SearchCursor, stage: str, proposals: Sequence[object],
) -> int:
    ids = tuple(_proposal_id(row) for row in proposals)
    _require(cursor.stage == stage,
             "resume cursor belongs to another scheduler stage")
    _require(cursor.ordering_sha256 == stable_digest(list(ids)),
             "resume cursor ordering differs from rebuilt work order")
    _require(cursor.next_index < len(proposals),
             "resume cursor points past a completed work order")
    _require(cursor.processed_prefix_sha256
             == _prefix_digest(stage, ids[:cursor.next_index]),
             "resume cursor processed prefix is not literal")
    _require(cursor.next_proposal
             == getattr(proposals[cursor.next_index], "to_data")(),
             "resume cursor does not name the first unvisited proposal")
    return cursor.next_index


def _run_prefix(
    stage: str, proposals: Sequence[ProposalT], maximum_visits: int, *,
    cursor: SearchCursor | None = None,
) -> PrefixRun:
    """Schedule one transactional prefix; useful for real and synthetic work."""

    _require(type(maximum_visits) is int and maximum_visits >= 0,
             "scheduler visit cap is invalid")
    ids = tuple(_proposal_id(row) for row in proposals)
    _require(len(ids) == len(set(ids)),
             "scheduler proposal identity collision")
    start = 0 if cursor is None else _validate_cursor(cursor, stage, proposals)
    stop = min(len(proposals), start + maximum_visits)
    visited = tuple(range(start, stop))
    processed = ids[:stop]
    next_cursor = None
    if stop < len(proposals):
        next_cursor = SearchCursor(
            "inclusive_first_unvisited_zero_based", stage,
            stable_digest(list(ids)), _prefix_digest(stage, processed), stop,
            getattr(proposals[stop], "to_data")(), processed[-16:],
        )
    return PrefixRun(
        stop, _prefix_digest(stage, processed), visited, next_cursor,
    )


def _fair_interleave(
    buckets: Mapping[tuple[object, ...], Sequence[ProposalT]], *,
    preserve_bucket_order: bool = False,
) -> tuple[ProposalT, ...]:
    """Round-robin deterministic queues; no lane/core monopolizes a prefix."""

    queues = {
        key: deque(values if preserve_bucket_order
                   else sorted(values, key=_proposal_id))
        for key, values in sorted(buckets.items()) if values
    }
    by_lane: dict[object, deque[tuple[object, ...]]] = defaultdict(deque)
    for key in queues:
        by_lane[key[0]].append(key)
    output = []
    while queues:
        for lane in sorted(tuple(by_lane)):
            lane_keys = by_lane[lane]
            if not lane_keys:
                del by_lane[lane]
                continue
            key = lane_keys.popleft()
            output.append(queues[key].popleft())
            if queues[key]:
                lane_keys.append(key)
            else:
                del queues[key]
            if not lane_keys:
                del by_lane[lane]
    _require(len({_proposal_id(row) for row in output}) == len(output),
             "fair scheduler merged two exact proposals")
    return tuple(output)


def _route_context_key(route: TerminalRoute) -> tuple[object, ...]:
    """Exactly the route data that can affect this search's future."""

    return (
        route.origin_authority, route.peak_cost, route.origin_entry_ids,
        route.resource_columns, route.causal_terms, route.companion_ports,
        route.local_depth,
    )


def _route_contexts(terminal: SingleSeedTerminal) -> tuple[TerminalRoute, ...]:
    by_context: dict[tuple[object, ...], TerminalRoute] = {}
    for route in terminal.routes:
        key = _route_context_key(route)
        old = by_context.get(key)
        if old is None or route.route_id < old.route_id:
            by_context[key] = route
    result = tuple(sorted(by_context.values(), key=lambda row: row.route_id))
    _require(result, "mathematical terminal lost every route context")
    return result


def _terminal_pools(
    core: object,
    by_seed_column: Mapping[int, tuple[SingleSeedTerminal, ...]],
) -> tuple[tuple[SingleSeedTerminal, ...], ...]:
    pools = []
    core_goals = set(getattr(core, "goal_pairs"))
    for seed in getattr(core, "seed_indices"):
        rows = by_seed_column.get(seed, ())
        if not rows:
            pools.append(())
            continue
        _require(all(row.goal_pair in core_goals for row in rows),
                 "terminal seed/goal binding left its rooted core")
        # The unique cost-one row is the unchanged primitive choice.  Adding a
        # separate ``None`` choice would duplicate it and corrupt the census.
        _require(sum(row.cost == 1 for row in rows) == 1,
                 "terminal seed lacks one exact primitive identity")
        pools.append(rows)
    return tuple(pools)


def _terminal_combinations(
    core: object,
    by_seed_column: Mapping[int, tuple[SingleSeedTerminal, ...]],
) -> tuple[tuple[SingleSeedTerminal, ...], ...]:
    pools = _terminal_pools(core, by_seed_column)
    active = tuple(pool for pool in pools if pool)
    _require(active, "rooted core contains no terminal-bearing seed")
    return tuple(product(*active))


def _replay_abstract_product(
    choices: Sequence[SingleSeedTerminal],
) -> None:
    """Replay a mathematical product without claiming coordinate authority."""

    _require(choices, "abstract product has no terminal identities")
    source = add_sparse(*(row.seed_term.entries for row in choices))
    target = add_sparse(*(term_sum(row.endpoint_terms) for row in choices))
    _require(source == target,
             "independent mathematical terminal product changed its tensor")


def _abstract_endpoint(
    core: object, choices: Sequence[SingleSeedTerminal],
) -> tuple[object | None, str]:
    """Score simultaneous exact terminal replacement without route authority.

    The endpoint is a literal factor-bearing presentation of ``M3+B_C``.  It
    deliberately carries no fabricated rooted route: semantic terminals may
    propose supports even when no coordinate history has been reconstructed.
    """

    details, reason = _abstract_endpoint_details(core, choices)
    if details is None:
        return None, reason
    normalized, boundary, _owners = details
    return defect_profile(normalized, boundary_entries=boundary), str(len(normalized))


def _abstract_endpoint_details(
    core: object, choices: Sequence[SingleSeedTerminal],
) -> tuple[
    tuple[tuple[object, ...], object, Mapping[TermKey, tuple[str, ...]]] | None,
    str,
]:
    """Return literal endpoint witnesses and seed-owner colors."""

    state = reconstruct_root(core)
    from u3_anchor import fixed_anchor
    anchor_columns = set(fixed_anchor().indices)
    by_seed = {row.seed_term.column: row for row in choices}
    rows = []
    for tagged in state.terms:
        terminal = by_seed.get(tagged.witness.column)
        if terminal is None:
            rows.append((tagged.witness, tagged.owners))
        else:
            rows.extend((row, tagged.owners) for row in terminal.endpoint_terms)
    pending: dict[TermKey, list[tuple[object, tuple[str, ...]]]] = defaultdict(list)
    for witness, owners in rows:
        inverse = (witness.column, negate_sparse(witness.entries))
        if pending.get(inverse):
            _require(witness.column not in anchor_columns,
                     "abstract endpoint attempted sealed-anchor cancellation")
            pending[inverse].pop()
            if not pending[inverse]:
                del pending[inverse]
        else:
            pending[witness.term_key].append((witness, owners))
    tagged_normalized = tuple(sorted(
        (row for bucket in pending.values() for row in bucket),
        key=lambda row: row[0].term_key,
    ))
    normalized = tuple(row[0] for row in tagged_normalized)
    if len({row.term_key for row in normalized}) != len(normalized):
        return None, "live exact term is repeated"
    if len({row.column for row in normalized}) != len(normalized):
        return None, "live exact term is repeated"
    _require(
        add_sparse(term_sum(normalized), negate_sparse(
            add_sparse(term_sum(state.witnesses),
                       negate_sparse(state.boundary_entries))
        )) == state.boundary_entries,
        "abstract endpoint changed the open tensor",
    )
    owner_by_key = {row.term_key: owners
                    for row, owners in tagged_normalized}
    return (normalized, state.boundary_entries, owner_by_key), "accepted"


def _rooted_route_contexts(
    terminal: SingleSeedTerminal,
) -> tuple[TerminalRoute, ...]:
    rows = tuple(
        route for route in _route_contexts(terminal)
        if route.declared_grammar_rooted
    )
    return rows


def _independent_proposal(
    core: object, choices: Sequence[SingleSeedTerminal],
) -> IndependentProposal:
    terminal_ids = tuple(sorted(row.terminal_id for row in choices))
    payload = {
        "schema": "plan18_independent_terminal_product_v2",
        "core": getattr(core, "core_id"),
        "terminal_ids": list(terminal_ids),
    }
    return IndependentProposal(
        getattr(core, "core_id"), getattr(core, "lane"), terminal_ids,
        stable_digest(payload),
    )


def _route_proposal(
    independent: IndependentProposal,
    terminal_routes: Sequence[tuple[SingleSeedTerminal, TerminalRoute]],
) -> RouteContextProposal:
    pairs = tuple(sorted(
        (terminal.terminal_id, route.route_id)
        for terminal, route in terminal_routes
    ))
    payload = {
        "schema": "plan18_independent_route_context_v1",
        "independent": independent.proposal_id,
        "core": independent.core_id,
        "pairs": [list(row) for row in pairs],
    }
    return RouteContextProposal(
        independent.proposal_id, independent.core_id, independent.lane,
        pairs, stable_digest(payload),
    )


def _owner_assignment(
    state: RootedExchangeState, relation: DirectedExactRelation,
) -> tuple[tuple[TermKey, tuple[str, ...]], ...] | None:
    by_key = {row.term_key: row for row in state.terms}
    if any(row.term_key not in by_key for row in relation.required_terms):
        return None
    return tuple(sorted(
        (row.term_key, by_key[row.term_key].owners)
        for row in relation.required_terms
    ))


def _seed_colors(
    owners: Sequence[tuple[TermKey, tuple[str, ...]]],
) -> frozenset[str]:
    return frozenset(
        owner for _, values in owners for owner in values
        if owner.startswith("seed:")
    )


def _has_cross_ancestry(state: RootedExchangeState) -> bool:
    return any(
        step.step_kind == "exact_relation"
        and len(_seed_colors(step.owner_assignment)) >= 2
        for step in state.path
    )


def _exchange_proposal(
    state: RootedExchangeState, relation: DirectedExactRelation,
    owners: tuple[tuple[TermKey, tuple[str, ...]], ...], depth: int,
) -> ExchangeProposal:
    ancestry = _has_cross_ancestry(state)
    payload = {
        "schema": "plan18_exact_relation_placement_v2",
        "state": state.state_id,
        "relation": relation.directed_id,
        "owners": [[_term_data(key), list(values)] for key, values in owners],
        "depth": depth,
        "cross_ancestry": ancestry,
    }
    return ExchangeProposal(
        state.state_id, relation.directed_id, owners, depth, state.lane,
        ancestry, stable_digest(payload),
    )


def _relation_proposal(
    state: RootedExchangeState, relation: DirectedExactRelation, depth: int,
) -> ExchangeProposal:
    """Bind one raw placement attempt, including an absent-source attempt."""

    owners = _owner_assignment(state, relation) or ()
    ancestry = _has_cross_ancestry(state)
    payload = {
        "schema": "plan18_exact_relation_placement_v2",
        "state": state.state_id,
        "relation": relation.directed_id,
        "owners": [[_term_data(key), list(values)] for key, values in owners],
        "depth": depth,
        "cross_ancestry": ancestry,
    }
    return ExchangeProposal(
        state.state_id, relation.directed_id, owners, depth, state.lane,
        ancestry, stable_digest(payload),
    )


@dataclass(frozen=True, slots=True)
class ExchangeCampaign:
    representative_core_count: int
    raw_core_count: int
    independent_proposal_count: int
    independent_route_context_count: int
    independent_route_context_complete: bool
    mathematical_independent_complete: bool
    abstract_mathematical_replay_count: int
    semantic_context_blocked_count: int
    abstract_endpoint_count: int
    abstract_endpoint_rejection_histogram: tuple[tuple[str, int], ...]
    abstract_score_histogram: tuple[tuple[tuple[int, int], int], ...]
    abstract_v_histogram: tuple[tuple[int, int], ...]
    abstract_weight_histogram: tuple[tuple[int, int], ...]
    abstract_best_proposal_id: str | None
    abstract_best_score: tuple[int, int, int] | None
    abstract_one_exchange_candidate_count: int
    abstract_one_exchange_full_source_count: int
    abstract_one_exchange_partial_source_count: int
    abstract_cross_exchange_count: int
    abstract_cross_exchange_score_histogram: tuple[
        tuple[tuple[int, int, int], int], ...
    ]
    abstract_cross_exchange_weight_histogram: tuple[tuple[int, int], ...]
    abstract_cross_exchange_lane_histogram: tuple[tuple[str, int], ...]
    abstract_cross_exchange_cancellation_count: int
    abstract_one_exchange_complete: bool
    abstract_one_exchange_sha256: str | None
    raw_replay_proposal_count: int
    raw_replay_count: int
    raw_replay_disposition_histogram: tuple[tuple[str, int], ...]
    independent_state_count: int
    rooted_route_context_attempt_count: int
    rooted_route_context_applied_count: int
    rooted_route_context_rejection_histogram: tuple[tuple[str, int], ...]
    rooted_route_context_lane_histogram: tuple[tuple[str, int], ...]
    rooted_route_context_ordering_sha256: str | None
    rooted_route_context_state_sha256: str | None
    placement_attempt_count: int
    rooted_depth_one_complete: bool
    rooted_depth_two_status: str
    rooted_depth_three_status: str
    rooted_depth_one_candidate_count: int
    rooted_depth_one_full_source_count: int
    rooted_depth_one_partial_source_count: int
    rooted_depth_one_ordering_sha256: str | None
    rooted_cross_applied_count: int
    rooted_cross_source_count: int
    exact_state_count: int
    states: tuple[RootedExchangeState, ...]
    rejection_histogram: tuple[tuple[str, int], ...]
    stage_histogram: tuple[tuple[str, int], ...]
    score_histogram: tuple[tuple[tuple[int, int], int], ...]
    weight_histogram: tuple[tuple[int, int], ...]
    coefficient_requests: tuple[Plan18CoefficientRequest, ...]
    nonlinear_handoffs: tuple[NonlinearFiberHandoff, ...]
    cursor: SearchCursor | None
    independent_complete: bool
    raw_replay_complete: bool
    declared_shell_complete: bool
    coupled_teacher_count: int
    coupled_triggered: bool
    coupled_disposition: str
    coupled_trigger_port_count: int
    coupled_eligible_teacher_count: int
    coupled_context_blocked_teacher_count: int
    coupled_rooted_route_availability_histogram: tuple[tuple[str, int], ...]
    coupled_context_sha256: str | None
    mathematical_context_blocked_count: int
    raw_replay_sha256: str | None
    raw_replay_ordering_sha256: str | None
    stable_fixed_locus_defect_port: tuple[int, ...] | None

    @property
    def campaign_sha256(self) -> str:
        return self.to_data(include_states=False)["campaign_sha256"]  # type: ignore[return-value]

    def to_data(self, *, include_states: bool = False) -> dict[str, object]:
        support_obstructed = sum(
            not row.defect.support_feasible for row in self.states
        )
        support_feasible_u = sum(
            row.defect.support_feasible
            and not row.defect.fixed_locus_feasible
            and len(row.terms) <= 23 for row in self.states
        )
        positive_overhead = sum(
            row.defect.fixed_locus_feasible and len(row.terms) > 23
            for row in self.states
        )
        data: dict[str, object] = {
            "kind": "plan18_bounded_exact_exchange_search",
            "status": ("complete" if self.declared_shell_complete
                       else "unknown_frontier"),
            "representative_core_count": self.representative_core_count,
            "raw_core_count": self.raw_core_count,
            "independent_proposal_count": self.independent_proposal_count,
            "independent_route_context_count": (
                self.independent_route_context_count
            ),
            "independent_route_context_complete": (
                self.independent_route_context_complete
            ),
            "mathematical_independent_complete": (
                self.mathematical_independent_complete
            ),
            "abstract_mathematical_replay_count": (
                self.abstract_mathematical_replay_count
            ),
            "semantic_context_blocked_count": (
                self.semantic_context_blocked_count
            ),
            "abstract_endpoint_count": self.abstract_endpoint_count,
            "abstract_endpoint_rejection_histogram": dict(
                self.abstract_endpoint_rejection_histogram
            ),
            "abstract_score_histogram": {
                f"{a},{b}": count
                for (a, b), count in self.abstract_score_histogram
            },
            "abstract_v_histogram": dict(self.abstract_v_histogram),
            "abstract_weight_histogram": dict(
                self.abstract_weight_histogram
            ),
            "abstract_best_proposal_id": self.abstract_best_proposal_id,
            "abstract_best_score": (
                None if self.abstract_best_score is None
                else list(self.abstract_best_score)
            ),
            "abstract_one_exchange_candidate_count": (
                self.abstract_one_exchange_candidate_count
            ),
            "abstract_one_exchange_cartesian_count": (
                self.abstract_endpoint_count * 516
                if self.abstract_one_exchange_complete else 0
            ),
            "abstract_one_exchange_all_source_absent_count": (
                self.abstract_endpoint_count * 516
                - self.abstract_one_exchange_candidate_count
                if self.abstract_one_exchange_complete else 0
            ),
            "abstract_one_exchange_full_source_count": (
                self.abstract_one_exchange_full_source_count
            ),
            "abstract_one_exchange_partial_source_count": (
                self.abstract_one_exchange_partial_source_count
            ),
            "abstract_cross_exchange_count": self.abstract_cross_exchange_count,
            "abstract_cross_exchange_score_histogram": {
                f"{u0},{u1},{v}": count for (u0, u1, v), count
                in self.abstract_cross_exchange_score_histogram
            },
            "abstract_cross_exchange_weight_histogram": dict(
                self.abstract_cross_exchange_weight_histogram
            ),
            "abstract_cross_exchange_lane_histogram": dict(
                self.abstract_cross_exchange_lane_histogram
            ),
            "abstract_cross_exchange_cancellation_count": (
                self.abstract_cross_exchange_cancellation_count
            ),
            "abstract_one_exchange_complete": self.abstract_one_exchange_complete,
            "abstract_one_exchange_sha256": self.abstract_one_exchange_sha256,
            "raw_replay_proposal_count": self.raw_replay_proposal_count,
            "raw_lane_histogram": {
                "observed_orbit_triple": 396,
                "mixed_high_low_low": 10_134,
            },
            "raw_replay_count": self.raw_replay_count,
            "raw_replay_disposition_histogram": dict(
                self.raw_replay_disposition_histogram
            ),
            "raw_replay_sha256": self.raw_replay_sha256,
            "raw_replay_ordering_sha256": self.raw_replay_ordering_sha256,
            "independent_state_count": self.independent_state_count,
            "rooted_route_context_attempt_count": (
                self.rooted_route_context_attempt_count
            ),
            "rooted_route_context_applied_count": (
                self.rooted_route_context_applied_count
            ),
            "rooted_route_context_rejection_histogram": dict(
                self.rooted_route_context_rejection_histogram
            ),
            "rooted_route_context_lane_histogram": dict(
                self.rooted_route_context_lane_histogram
            ),
            "rooted_route_context_ordering_sha256": (
                self.rooted_route_context_ordering_sha256
            ),
            "rooted_route_context_state_sha256": (
                self.rooted_route_context_state_sha256
            ),
            "placement_attempt_count": self.placement_attempt_count,
            "rooted_depth_one_complete": self.rooted_depth_one_complete,
            "rooted_depth_two_status": self.rooted_depth_two_status,
            "rooted_depth_three_status": self.rooted_depth_three_status,
            "rooted_depth_one_candidate_count": (
                self.rooted_depth_one_candidate_count
            ),
            "rooted_depth_one_cartesian_count": (
                self.independent_state_count * 516
                if self.rooted_depth_one_complete else 0
            ),
            "rooted_depth_one_all_source_absent_count": (
                self.independent_state_count * 516
                - self.rooted_depth_one_candidate_count
                if self.rooted_depth_one_complete else 0
            ),
            "rooted_depth_one_full_source_count": (
                self.rooted_depth_one_full_source_count
            ),
            "rooted_depth_one_partial_source_count": (
                self.rooted_depth_one_partial_source_count
            ),
            "rooted_depth_one_ordering_sha256": (
                self.rooted_depth_one_ordering_sha256
            ),
            "rooted_cross_applied_count": self.rooted_cross_applied_count,
            "rooted_cross_source_count": self.rooted_cross_source_count,
            "exact_state_count": self.exact_state_count,
            "rejection_histogram": dict(self.rejection_histogram),
            "stage_histogram": dict(self.stage_histogram),
            "score_histogram": {f"{a},{b}": count
                                for (a, b), count in self.score_histogram},
            "weight_histogram": dict(self.weight_histogram),
            "coefficient_request_count": len(self.coefficient_requests),
            "nonlinear_handoff_count": len(self.nonlinear_handoffs),
            "support_obstructed_state_count": support_obstructed,
            "support_feasible_fixed_locus_obstructed_count": support_feasible_u,
            "positive_overhead_fixed_locus_feasible_count": positive_overhead,
            "mathematical_context_blocked_count": (
                self.mathematical_context_blocked_count
            ),
            "cursor": None if self.cursor is None else self.cursor.to_data(),
            "cursor_can_change_steering": self.cursor is not None,
            "independent_complete": self.independent_complete,
            "raw_replay_complete": self.raw_replay_complete,
            "declared_shell_complete": self.declared_shell_complete,
            "coupled_teacher_count": self.coupled_teacher_count,
            "coupled_triggered": self.coupled_triggered,
            "coupled_disposition": self.coupled_disposition,
            "coupled_trigger_port_count": self.coupled_trigger_port_count,
            "coupled_eligible_teacher_count": (
                self.coupled_eligible_teacher_count
            ),
            "coupled_context_blocked_teacher_count": (
                self.coupled_context_blocked_teacher_count
            ),
            "coupled_rooted_route_availability_histogram": dict(
                self.coupled_rooted_route_availability_histogram
            ),
            "coupled_context_sha256": self.coupled_context_sha256,
            "stable_fixed_locus_defect_port": (
                None if self.stable_fixed_locus_defect_port is None
                else list(self.stable_fixed_locus_defect_port)
            ),
            "lossy_pareto_pruning_used": False,
            "global_rank23_absence_claimed": False,
        }
        if include_states:
            data["states"] = [{
                "state_id": row.state_id, "core_id": row.core_id,
                "lane": row.lane, "weight": len(row.terms),
                "peak_weight": row.peak_weight,
                "depth": len(row.path), "score": list(row.defect.score),
                "v_count": len(row.defect.v_cells),
                "authority": row.authority,
            } for row in self.states]
        data["campaign_sha256"] = stable_digest(data)
        return data


def _finish(
    composition: object, atlas: object, independent_count: int,
    route_context_count: int, route_context_complete: bool,
    mathematical_complete: bool, mathematical_replay_count: int,
    semantic_blocked_count: int, abstract_endpoint_count: int,
    abstract_rejection: Counter[str], abstract_scores: Counter[tuple[int, int]],
    abstract_v: Counter[int], abstract_weights: Counter[int],
    abstract_best_id: str | None,
    abstract_best_score: tuple[int, int, int] | None,
    abstract_exchange: Mapping[str, object] | None,
    raw_proposal_count: int, raw_replay_count: int,
    raw_dispositions: Counter[str],
    raw_digest: str | None, raw_ordering: str | None,
    stages: Counter[str], rejection: Counter[str],
    states: Sequence[RootedExchangeState], attempts: int,
    cursor: SearchCursor | None, independent_complete: bool,
    raw_complete: bool, declared_complete: bool,
    coupled_disposition: str, context_blocked: int, *,
    coupled_trigger_port_count: int = 0,
    coupled_eligible_teacher_count: int = 0,
    coupled_context_blocked_teacher_count: int = 0,
    coupled_rooted_route_availability: Counter[str] | None = None,
    coupled_context_sha256: str | None = None,
    route_attempts: int = 0, route_applied: int = 0,
    route_rejection: Counter[str] | None = None,
    route_lane: Counter[str] | None = None,
    route_ordering: str | None = None,
    route_state_digest: str | None = None,
    depth_one_complete: bool = False,
    depth_two_status: str = "not_started",
    depth_three_status: str = "not_started",
    depth_one_candidates: int = 0, depth_one_full: int = 0,
    depth_one_partial: int = 0,
    depth_one_ordering: str | None = None,
    rooted_cross_applied: int = 0, rooted_cross_sources: int = 0,
) -> ExchangeCampaign:
    ordered = tuple(sorted(states, key=lambda row: row.state_id))
    requests = []
    handoffs = []
    for state in ordered:
        if len(state.terms) > 23 or not state.defect.support_feasible:
            continue
        discovery = coefficient_discovery(state)
        if state.defect.fixed_locus_feasible:
            requests.append(coefficient_request(discovery))
        else:
            handoffs.append(nonlinear_fiber_handoff(discovery))
    score_hist = Counter(row.defect.score for row in ordered)
    weight_hist = Counter(len(row.terms) for row in ordered)
    best = min(ordered, key=lambda row: (
        len(row.defect.u0_cells), len(row.defect.u1_cells),
        len(row.defect.v_cells), len(row.terms), row.state_id,
    )) if ordered else None
    # A support obstruction V is not a fixed-locus defect.  The steering
    # field for Plan 18.D may name only a support-feasible state whose supplied
    # nonlinear point still has a U0/U1 obstruction; otherwise it would mask
    # the distinct mathematical-context cut in Plan 18.E.
    fixed_locus_obstructed = tuple(
        row for row in ordered
        if row.defect.support_feasible
        and not row.defect.fixed_locus_feasible
    )
    stable_source = min(fixed_locus_obstructed, key=lambda row: (
        len(row.defect.u0_cells), len(row.defect.u1_cells),
        len(row.terms), row.state_id,
    )) if fixed_locus_obstructed else None
    stable_port = None if stable_source is None else tuple(
        (stable_source.defect.u0_cells or stable_source.defect.u1_cells)[:8]
    )
    return ExchangeCampaign(
        len(getattr(composition, "orbit_representatives")),
        len(getattr(composition, "cores")), independent_count,
        route_context_count, route_context_complete,
        mathematical_complete, mathematical_replay_count,
        semantic_blocked_count, abstract_endpoint_count,
        tuple(sorted(abstract_rejection.items())),
        tuple(sorted(abstract_scores.items())),
        tuple(sorted(abstract_v.items())),
        tuple(sorted(abstract_weights.items())), abstract_best_id,
        abstract_best_score,
        (0 if abstract_exchange is None else int(
            abstract_exchange["candidate_count"])),
        (0 if abstract_exchange is None else int(
            abstract_exchange["full_source_count"])),
        (0 if abstract_exchange is None else int(
            abstract_exchange["partial_source_count"])),
        (0 if abstract_exchange is None else int(
            abstract_exchange["cross_exchange_count"])),
        (() if abstract_exchange is None else tuple(sorted(
            abstract_exchange["cross_score_histogram"].items()
        ))),
        (() if abstract_exchange is None else tuple(sorted(
            abstract_exchange["cross_weight_histogram"].items()
        ))),
        (() if abstract_exchange is None else tuple(sorted(
            abstract_exchange["cross_lane_histogram"].items()
        ))),
        (0 if abstract_exchange is None else int(
            abstract_exchange["cancellation_count"])),
        abstract_exchange is not None,
        (None if abstract_exchange is None else str(
            abstract_exchange["summary_sha256"])),
        raw_proposal_count, raw_replay_count,
        tuple(sorted(raw_dispositions.items())),
        stages["independent_state"], route_attempts, route_applied,
        tuple(sorted((route_rejection or Counter()).items())),
        tuple(sorted((route_lane or Counter()).items())),
        route_ordering, route_state_digest,
        attempts, depth_one_complete, depth_two_status, depth_three_status,
        depth_one_candidates, depth_one_full, depth_one_partial,
        depth_one_ordering, rooted_cross_applied, rooted_cross_sources,
        len(ordered), ordered,
        tuple(sorted(rejection.items())), tuple(sorted(stages.items())),
        tuple(sorted(score_hist.items())), tuple(sorted(weight_hist.items())),
        tuple(sorted(requests, key=lambda row: row.request_id)),
        tuple(sorted(handoffs, key=lambda row: row.handoff_id)), cursor,
        independent_complete, raw_complete, declared_complete,
        len(getattr(atlas, "coupled_applications")),
        coupled_disposition.startswith("triggered"), coupled_disposition,
        coupled_trigger_port_count,
        coupled_eligible_teacher_count, coupled_context_blocked_teacher_count,
        tuple(sorted((coupled_rooted_route_availability or Counter()).items())),
        coupled_context_sha256,
        context_blocked, raw_digest, raw_ordering, stable_port,
    )


def _transport_witness(witness: object, element: object) -> object:
    """Apply one H_root element without losing the exact presentation sign."""

    from exact_linalg import Z
    from tensor_scheme import MatrixFormat, RankOneTerm
    from u3_plan14_atoms import ExactPresentationTerm
    from u3_plan17_orbits import transform_exact_term
    from u3_plan18_cover import witness_from_rank_one

    exact = ExactPresentationTerm.from_factors(
        1, witness.column, witness.factors,
    )
    image = transform_exact_term(exact, element)
    # ``ExactPresentationTerm`` canonicalizes an overall minus sign into
    # ``presentation_sign``.  Rebuilding only ``image.factors`` silently
    # changes negative witnesses into positive ones, even for the identity.
    signed_factors = (
        tuple(image.presentation_sign * value for value in image.factors[0]),
        image.factors[1], image.factors[2],
    )
    return witness_from_rank_one(
        image.column_index,
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), signed_factors),
    )


def _raw_replay_schedule(
    composition: object, independent_by_core: Mapping[
        str, Sequence[tuple[IndependentProposal, Sequence[SingleSeedTerminal]]]
    ], terminal_by_math: Mapping[tuple[object, ...], SingleSeedTerminal],
) -> tuple[
    tuple[RawReplayProposal, ...],
    Mapping[str, tuple[object, object, tuple[SingleSeedTerminal, ...]]],
]:
    """Transport every representative endpoint through an explicit H_root map."""

    from u3_plan17_orbits import derive_root_stabilizer, symmetry_id

    group = derive_root_stabilizer()
    rep_by_seed = {
        tuple(core.seed_indices): core
        for core in composition.orbit_representatives
    }

    def terminal_key(
        seed: object, goal: tuple[int, int], endpoint: Sequence[object],
    ) -> tuple[object, ...]:
        return (seed.term_key, goal, tuple(sorted(
            row.term_key for row in endpoint
        )))

    output = []
    replay_payload = {}
    terminal_images: dict[tuple[str, str], SingleSeedTerminal] = {}
    for raw in composition.cores:
        candidates = []
        for element in group:
            image = tuple(sorted(element.column_image(seed)
                                 for seed in raw.seed_indices))
            if image in rep_by_seed:
                # We need representative -> raw below.
                candidates.append(element.inverse())
        _require(candidates, "raw core has no explicit H_root transport")
        element = min(candidates, key=symmetry_id)
        rep_seed = tuple(sorted(element.inverse().column_image(seed)
                                for seed in raw.seed_indices))
        representative = rep_by_seed[rep_seed]
        for independent, terminals in independent_by_core[
            representative.core_id
        ]:
            raw_terminals = []
            for terminal in terminals:
                cache_key = (terminal.terminal_id, symmetry_id(element))
                match = terminal_images.get(cache_key)
                if match is None:
                    seed = _transport_witness(terminal.seed_term, element)
                    endpoint = tuple(sorted(
                        (_transport_witness(row, element)
                         for row in terminal.endpoint_terms),
                        key=lambda row: row.term_key,
                    ))
                    action = element.cell_permutation()
                    goal = tuple(sorted(action[cell]
                                        for cell in terminal.goal_pair))
                    match = terminal_by_math.get(terminal_key(
                        seed, goal, endpoint,
                    ))
                    _require(match is not None,
                             "H_root image has no mathematical terminal")
                    terminal_images[cache_key] = match
                raw_terminals.append(match)
            raw_terminals = tuple(sorted(
                raw_terminals, key=lambda row: row.terminal_id,
            ))
            rep_ids = tuple(sorted(row.terminal_id for row in terminals))
            raw_ids = tuple(row.terminal_id for row in raw_terminals)
            payload = {
                "schema": "plan18_raw_independent_replay_v2",
                "representative": representative.core_id,
                "raw_core": raw.core_id,
                "independent": independent.proposal_id,
                "transport": symmetry_id(element),
                "representative_terminals": list(rep_ids),
                "raw_terminals": list(raw_ids),
            }
            proposal = RawReplayProposal(
                representative.core_id, raw.core_id, raw.lane,
                independent.proposal_id, symmetry_id(element), rep_ids,
                raw_ids, stable_digest(payload),
            )
            _require(proposal.proposal_id not in replay_payload,
                     "raw replay proposal identity collision")
            replay_payload[proposal.proposal_id] = (
                raw, element, raw_terminals,
            )
            output.append(proposal)
    buckets: dict[tuple[object, ...], list[RawReplayProposal]] = defaultdict(list)
    for row in output:
        buckets[(row.lane, row.raw_core_id)].append(row)
    return _fair_interleave(buckets), replay_payload


def _foundation() -> tuple[object, object, tuple[IndependentProposal, ...],
                           Mapping[str, tuple[object, tuple[SingleSeedTerminal, ...]]],
                           Mapping[str, Sequence[tuple[IndependentProposal,
                                                       Sequence[SingleSeedTerminal]]]],
                           Mapping[tuple[object, ...], SingleSeedTerminal]]:
    from u3_plan17_compose import compile_three_seed_campaign
    from u3_plan18_terminals import compile_terminal_atlas

    composition = compile_three_seed_campaign()
    atlas = compile_terminal_atlas()
    by_seed: dict[int, list[SingleSeedTerminal]] = defaultdict(list)
    by_math = {}
    for terminal in atlas.terminals:
        by_seed[terminal.seed_term.column].append(terminal)
        key = (terminal.seed_term.term_key, terminal.goal_pair,
               tuple(row.term_key for row in terminal.endpoint_terms))
        _require(key not in by_math, "mathematical terminal key collision")
        by_math[key] = terminal
    terminal_index = {key: tuple(sorted(values, key=lambda row: row.terminal_id))
                      for key, values in by_seed.items()}
    buckets = defaultdict(list)
    row_by_id = {}
    by_core = defaultdict(list)
    for core in composition.orbit_representatives:
        for choices in _terminal_combinations(core, terminal_index):
            proposal = _independent_proposal(core, choices)
            _require(proposal.proposal_id not in row_by_id,
                     "independent proposal identity collision")
            choices = tuple(choices)
            row_by_id[proposal.proposal_id] = (core, choices)
            by_core[core.core_id].append((proposal, choices))
            buckets[(core.lane, core.core_id)].append(proposal)
    order = _fair_interleave(buckets)
    _require(len(order) == 44_113, "independent mathematical census changed")
    return composition, atlas, order, row_by_id, by_core, by_math


def _phase_a_summary(
    order: Sequence[IndependentProposal],
    row_by_id: Mapping[str, tuple[object, tuple[SingleSeedTerminal, ...]]],
    stop: int,
) -> dict[str, object]:
    rejections: Counter[str] = Counter()
    scores: Counter[tuple[int, int]] = Counter()
    v_hist: Counter[int] = Counter()
    weights: Counter[int] = Counter()
    lane_accepted: Counter[str] = Counter()
    semantic_blocked = 0
    accepted = 0
    best: tuple[tuple[int, int, int, str], str] | None = None
    for proposal in order[:stop]:
        core, choices = row_by_id[proposal.proposal_id]
        _replay_abstract_product(choices)
        if not all(_rooted_route_contexts(row) for row in choices):
            semantic_blocked += 1
        defect, disposition = _abstract_endpoint(core, choices)
        if defect is None:
            rejections[disposition] += 1
            continue
        accepted += 1
        weight = int(disposition)
        score = defect.score
        scores[score] += 1
        v_hist[len(defect.v_cells)] += 1
        weights[weight] += 1
        lane_accepted[proposal.lane] += 1
        key = (score[0], score[1], weight, proposal.proposal_id)
        if best is None or key < best[0]:
            best = (key, proposal.proposal_id)
    return {
        "visited": stop, "accepted": accepted,
        "rejections": rejections, "scores": scores, "v_hist": v_hist,
        "weights": weights,
        "lane_accepted": lane_accepted,
        "semantic_blocked": semantic_blocked,
        "best_id": None if best is None else best[1],
        "best_score": None if best is None else best[0][:3],
    }


def regenerate_phase_a_census() -> dict[str, object]:
    """Independently rebuild every exact representative endpoint statistic."""

    _, _, order, row_by_id, _, _ = _foundation()
    summary = _phase_a_summary(order, row_by_id, len(order))
    _require(
        summary["accepted"] == 43_929
        and summary["rejections"] == Counter({"live exact term is repeated": 184})
        and summary["scores"] == Counter({(18, 0): 30_980, (10, 0): 12_949})
        and summary["v_hist"] == Counter({18: 30_980, 10: 12_949})
        and summary["weights"] == Counter({
            23: 1_757, 24: 1_893, 25: 3_367, 26: 8_336,
            27: 2_580, 28: 4_200, 29: 6_372, 30: 5_640,
            31: 5_528, 32: 4_256,
        })
        and summary["lane_accepted"] == Counter({
            "observed_orbit_triple": 30_980,
            "mixed_high_low_low": 12_949,
        })
        and summary["semantic_blocked"] == 41_577,
        "Phase-A exact endpoint census changed",
    )
    payload = {
        "kind": "plan18_phase_a_exact_endpoint_census",
        "proposal_count": len(order),
        "accepted_endpoint_count": summary["accepted"],
        "rejection_histogram": dict(summary["rejections"]),
        "score_histogram": {f"{a},{b}": count
                            for (a, b), count in summary["scores"].items()},
        "v_histogram": dict(summary["v_hist"]),
        "weight_histogram": dict(summary["weights"]),
        "lane_accepted_histogram": dict(summary["lane_accepted"]),
        "semantic_context_blocked_count": summary["semantic_blocked"],
        "ordering_sha256": stable_digest([row.proposal_id for row in order]),
        "support_feasible_count": 0,
        "fixed_locus_feasible_count": 0,
    }
    payload["census_sha256"] = stable_digest(payload)
    return payload


def _abstract_one_exchange_summary(
    order: Sequence[IndependentProposal],
    row_by_id: Mapping[str, tuple[object, tuple[SingleSeedTerminal, ...]]],
    relations: Sequence[DirectedExactRelation],
) -> dict[str, object]:
    """Complete the inverted-index Phase-B census on abstract endpoints."""

    relation_by_term: dict[TermKey, list[DirectedExactRelation]] = defaultdict(list)
    from u3_anchor import fixed_anchor
    anchor_columns = set(fixed_anchor().indices)
    for relation in relations:
        for required in relation.required_terms:
            relation_by_term[required.term_key].append(relation)
    candidate_count = full_count = partial_count = cross_count = 0
    cross_scores: Counter[tuple[int, int, int]] = Counter()
    cross_weights: Counter[int] = Counter()
    cross_lanes: Counter[str] = Counter()
    cancellations = 0
    digest_rows = []
    for proposal in order:
        core, choices = row_by_id[proposal.proposal_id]
        details, reason = _abstract_endpoint_details(core, choices)
        if details is None:
            _require(reason == "live exact term is repeated",
                     "abstract endpoint failed unexpectedly")
            continue
        witnesses, boundary, owners = details
        live = {row.term_key: row for row in witnesses}
        candidate_relations = {
            relation.directed_id: relation
            for key in live for relation in relation_by_term.get(key, ())
        }
        for relation in sorted(candidate_relations.values(),
                               key=lambda row: row.directed_id):
            candidate_count += 1
            required = tuple(row.term_key for row in relation.required_terms)
            if not all(key in live for key in required):
                partial_count += 1
                continue
            full_count += 1
            _require(not any(key[0] in anchor_columns for key in required),
                     "abstract exchange attempted sealed-anchor consumption")
            colors = _seed_colors(tuple((key, owners[key]) for key in required))
            if len(colors) < 2:
                continue
            cross_count += 1
            remaining = [row for key, row in live.items() if key not in required]
            pending = {row.term_key: row for row in remaining}
            before = len(remaining) + len(relation.produced_terms)
            for produced in relation.produced_terms:
                inverse = (produced.column, negate_sparse(produced.entries))
                if inverse in pending:
                    _require(produced.column not in anchor_columns,
                             "abstract exchange canceled a sealed anchor")
                    del pending[inverse]
                    cancellations += 1
                else:
                    _require(produced.term_key not in pending,
                             "cross exchange repeated an exact term")
                    pending[produced.term_key] = produced
            result = tuple(sorted(pending.values(), key=lambda row: row.term_key))
            _require(len({row.column for row in result}) == len(result)
                     and add_sparse(term_sum(result), negate_sparse(
                         add_sparse(term_sum(witnesses), negate_sparse(boundary))
                     )) == boundary,
                     "abstract cross exchange failed exact replay")
            defect = defect_profile(result, boundary_entries=boundary)
            cross_scores[(len(defect.u0_cells), len(defect.u1_cells),
                          len(defect.v_cells))] += 1
            cross_weights[len(result)] += 1
            cross_lanes[proposal.lane] += 1
            digest_rows.append(stable_digest({
                "schema": "plan18_abstract_cross_exchange_v1",
                "proposal": proposal.proposal_id,
                "relation": relation.directed_id,
                "result_terms": [row.term_sha256 for row in result],
                "pre_normalization_weight": before,
                "score": list(defect.score) + [len(defect.v_cells)],
            }))
    _require(
        candidate_count == 806_411 and full_count == 251_194
        and partial_count == 555_217 and cross_count == 368
        and cross_scores == Counter({(18, 0, 18): 368})
        and cross_weights == Counter({28: 48, 29: 48, 30: 80, 31: 192})
        and cross_lanes == Counter({"observed_orbit_triple": 368})
        and cancellations == 0,
        "abstract one-exchange census changed",
    )
    payload: dict[str, object] = {
        "candidate_count": candidate_count,
        "full_source_count": full_count,
        "partial_source_count": partial_count,
        "cross_exchange_count": cross_count,
        "cross_score_histogram": cross_scores,
        "cross_weight_histogram": cross_weights,
        "cross_lane_histogram": cross_lanes,
        "cancellation_count": cancellations,
        "cross_exchange_sha256": stable_digest(digest_rows),
    }
    payload["summary_sha256"] = stable_digest({
        "candidate_count": candidate_count,
        "full_source_count": full_count,
        "partial_source_count": partial_count,
        "cross_exchange_count": cross_count,
        "cross_scores": {str(key): value for key, value in cross_scores.items()},
        "cross_weights": dict(cross_weights),
        "cross_lanes": dict(cross_lanes),
        "cancellation_count": cancellations,
        "cross_exchange_sha256": payload["cross_exchange_sha256"],
    })
    return payload


def regenerate_abstract_one_exchange_summary() -> dict[str, object]:
    _, atlas, order, row_by_id, _, _ = _foundation()
    summary = _abstract_one_exchange_summary(
        order, row_by_id, atlas.directed_relations,
    )
    payload = {
        "kind": "plan18_abstract_one_exchange_census",
        **{
            key: (dict(value) if isinstance(value, Counter) else value)
            for key, value in summary.items()
        },
    }
    payload["cartesian_count"] = 43_929 * 516
    payload["all_source_absent_count"] = (
        payload["cartesian_count"] - payload["candidate_count"]
    )
    return payload


def regenerate_raw_replay_summary() -> dict[str, object]:
    """Rebuild the full H_root mathematical-promotion order and rolling digest."""

    composition, _, _, _, by_core, by_math = _foundation()
    raw_order, raw_payload = _raw_replay_schedule(
        composition, by_core, by_math,
    )
    prefix = _prefix_seed("raw_core_replay")
    dispositions: Counter[str] = Counter()
    for proposal in raw_order:
        raw_core, _element, terminals = raw_payload[proposal.proposal_id]
        _replay_abstract_product(terminals)
        defect, disposition = _abstract_endpoint(raw_core, terminals)
        outcome = "accepted" if defect is not None else disposition
        dispositions[outcome] += 1
        prefix = _prefix_add(prefix, stable_digest({
            "proposal_id": proposal.proposal_id,
            "disposition": outcome,
            "score": (None if defect is None else list(defect.score)),
            "v_count": (None if defect is None else len(defect.v_cells)),
            "weight": (None if defect is None else int(disposition)),
        }))
    payload = {
        "kind": "plan18_raw_mathematical_replay_summary",
        "proposal_count": len(raw_order),
        "ordering_sha256": stable_digest([
            row.proposal_id for row in raw_order
        ]),
        "replay_sha256": prefix,
        "disposition_histogram": dict(dispositions),
        "raw_lane_histogram": {
            "observed_orbit_triple": 396,
            "mixed_high_low_low": 10_134,
        },
        "exact_h_root_transport": True,
    }
    payload["summary_sha256"] = stable_digest(payload)
    return payload


def _route_schedule(
    order: Sequence[IndependentProposal],
    row_by_id: Mapping[str, tuple[object, tuple[SingleSeedTerminal, ...]]],
) -> tuple[tuple[RouteContextProposal, ...], Mapping[str, tuple[object, object]]]:
    buckets = defaultdict(list)
    payload = {}
    for independent in order:
        core, choices = row_by_id[independent.proposal_id]
        pools = tuple(tuple((terminal, route)
                            for route in _rooted_route_contexts(terminal))
                      for terminal in choices)
        if any(not pool for pool in pools):
            continue
        for terminal_routes in product(*pools):
            proposal = _route_proposal(independent, terminal_routes)
            _require(proposal.proposal_id not in payload,
                     "route-context proposal identity collision")
            payload[proposal.proposal_id] = (core, tuple(terminal_routes))
            buckets[(proposal.lane, proposal.core_id)].append(proposal)
    result = _fair_interleave(buckets)
    _require(len(result) == 12_734,
             "rooted route-context census changed")
    return result, payload


def _reconstruct_route_states(
    route_order: Sequence[RouteContextProposal],
    route_payload: Mapping[str, tuple[object, object]], *,
    maximum_weight: int,
) -> tuple[dict[tuple[object, ...], RootedExchangeState], Counter[str]]:
    states = {}
    rejection: Counter[str] = Counter()
    for proposal in route_order:
        core, terminal_routes = route_payload[proposal.proposal_id]
        state = reconstruct_root(core)
        for terminal, route in terminal_routes:
            state, reason = apply_seed_terminal(
                state, terminal, route=route, maximum_weight=maximum_weight,
            )
            if state is None:
                rejection[reason] += 1
                break
        if state is None:
            continue
        if state.continuation_key in states:
            rejection["duplicate_continuation_key"] += 1
        else:
            states[state.continuation_key] = state
    return states, rejection


@lru_cache(maxsize=1)
def _rooted_replay_bundle() -> tuple[
    tuple[RouteContextProposal, ...],
    Mapping[str, tuple[object, object]],
    Mapping[tuple[object, ...], RootedExchangeState],
    tuple[tuple[str, int], ...],
]:
    """Cache only a replay rebuilt from frozen literal inputs."""

    _, _, order, row_by_id, _, _ = _foundation()
    route_order, route_payload = _route_schedule(order, row_by_id)
    states, rejection = _reconstruct_route_states(
        route_order, route_payload, maximum_weight=MAX_TRANSIENT_WEIGHT,
    )
    return route_order, route_payload, states, tuple(sorted(rejection.items()))


@lru_cache(maxsize=1)
def regenerate_rooted_route_context_summary() -> dict[str, object]:
    """Independently replay the complete future-distinct rooted route lane."""

    route_order, _route_payload, states, rejection_rows = _rooted_replay_bundle()
    rejection = Counter(dict(rejection_rows))
    _require(len(route_order) == len(states) == 12_734 and not rejection,
             "rooted route-context replay changed")
    payload = {
        "kind": "plan18_rooted_route_context_summary",
        "proposal_count": len(route_order),
        "applied_count": len(states),
        "rejection_histogram": dict(rejection),
        "lane_histogram": dict(Counter(row.lane for row in route_order)),
        "ordering_sha256": stable_digest([
            row.proposal_id for row in route_order
        ]),
        "state_sha256": stable_digest(sorted(
            row.state_id for row in states.values()
        )),
        "future_key_includes_local_depth": True,
    }
    payload["summary_sha256"] = stable_digest(payload)
    return payload


def _coupled_teacher_context_summary(atlas: object) -> dict[str, object]:
    """Derive rooted source availability before any coupled port match."""

    terminals = tuple(getattr(atlas, "terminals"))
    teachers = tuple(getattr(atlas, "coupled_applications"))
    terminal_by_id = {row.terminal_id: row for row in terminals}
    by_application_state: dict[str, set[str]] = defaultdict(set)
    for terminal in terminals:
        for route in terminal.routes:
            by_application_state[route.application_state_id].add(
                terminal.terminal_id
            )
    availability_histogram: Counter[tuple[int, ...]] = Counter()
    eligible_ids = []
    for teacher in teachers:
        # Be deliberately generous: a source is root-liftable when any route
        # to the same mathematical terminal is rooted, not only the route
        # recorded by the abstract coupled teacher.
        availability = tuple(
            sum(
                route.declared_grammar_rooted
                for terminal_id in by_application_state.get(state_id, ())
                for route in terminal_by_id[terminal_id].routes
            )
            for state_id in teacher.source_state_ids
        )
        availability_histogram[availability] += 1
        if availability and all(availability):
            eligible_ids.append(teacher.application_id)
    expected = Counter({
        (0, 0): 16, (0, 31): 4, (31, 0): 2,
        (0, 18): 1, (18, 0): 1,
    })
    _require(
        len(teachers) == 24 and availability_histogram == expected
        and not eligible_ids,
        "coupled rooted-source prerequisite changed",
    )
    payload: dict[str, object] = {
        "teacher_count": len(teachers),
        "eligible_teacher_count": len(eligible_ids),
        "context_blocked_teacher_count": len(teachers) - len(eligible_ids),
        "rooted_route_availability_histogram": {
            ",".join(map(str, key)): value
            for key, value in sorted(availability_histogram.items())
        },
        "eligible_teacher_ids": sorted(eligible_ids),
    }
    payload["context_sha256"] = stable_digest(payload)
    return payload


@lru_cache(maxsize=1)
def regenerate_rooted_phase_b_summary() -> dict[str, object]:
    """Rebuild the complete rooted depth-one and coupled-trigger boundary.

    This is deliberately separate from ``compile_exchange_campaign``: it
    starts from the frozen literal route replay, derives the inverted source
    order, applies every full-source relation, and computes the coupled port
    intersection without accepting any producer summary as input.
    """

    _, atlas, _, _, _, _ = _foundation()
    _route_order, _route_payload, initial, rejection_rows = (
        _rooted_replay_bundle()
    )
    _require(not rejection_rows, "rooted replay has an unresolved rejection")
    relations = tuple(sorted(atlas.directed_relations,
                             key=lambda row: row.directed_id))
    source_states = _fair_source_states(tuple(initial.values()))
    order, placement = _candidate_placement_order(source_states, relations, 1)
    states = dict(initial)
    full = partial = applied = cross_applied = 0
    dispositions: Counter[str] = Counter()
    for proposal in order:
        state, relation = placement[proposal.proposal_id]
        owners = _owner_assignment(state, relation)
        if owners is None:
            partial += 1
            dispositions["required_exact_source_absent"] += 1
            continue
        full += 1
        result, reason = apply_exact_substitution(
            state, relation, required_owners=dict(owners),
            maximum_weight=MAX_TRANSIENT_WEIGHT,
        )
        if result is None:
            dispositions[reason] += 1
            continue
        applied += 1
        if len(_seed_colors(owners)) >= 2:
            cross_applied += 1
        if result.continuation_key in states:
            dispositions["duplicate_continuation_key"] += 1
        else:
            states[result.continuation_key] = result
            dispositions["retained"] += 1

    coupled_context = _coupled_teacher_context_summary(atlas)
    eligible_ids = set(coupled_context["eligible_teacher_ids"])
    eligible_teachers = tuple(
        teacher for teacher in atlas.coupled_applications
        if teacher.application_id in eligible_ids
    )
    coupled_products = {
        port for state in states.values()
        for step in state.path if step.step_kind == "exact_relation"
        for port in step.produced_term_keys + step.companion_ports_added
    }
    teacher_ports = {
        row.term_key for teacher in eligible_teachers
        for row in teacher.result_terms
    }
    trigger_matches = coupled_products & teacher_ports
    cross_sources = tuple(
        row for row in states.values() if _has_cross_ancestry(row)
    )
    measured = {
        "candidate_count": len(order),
        "full_source_count": full,
        "partial_source_count": partial,
        "applied_count": applied,
        "cross_applied_count": cross_applied,
        "cross_source_count": len(cross_sources),
        "coupled_product_port_count": len(coupled_products),
        "coupled_teacher_port_count": len(teacher_ports),
        "coupled_eligible_teacher_count": len(eligible_teachers),
        "coupled_context_blocked_teacher_count": coupled_context[
            "context_blocked_teacher_count"
        ],
        "coupled_trigger_port_count": len(trigger_matches),
        "coupled_trigger_port_sha256": stable_digest([
            _term_data(row) for row in sorted(trigger_matches)
        ]),
    }
    _require(
        len(order) == 111_382 and full == 37_254 and partial == 74_128
        and cross_applied == 0 and not cross_sources and not trigger_matches,
        "rooted Phase-B or coupled-trigger boundary changed: "
        + repr(measured),
    )
    payload: dict[str, object] = {
        "kind": "plan18_rooted_phase_b_summary",
        "cartesian_count": len(source_states) * len(relations),
        "all_source_absent_count": (
            len(source_states) * len(relations) - len(order)
        ),
        "candidate_count": len(order),
        "full_source_count": full,
        "partial_source_count": partial,
        "applied_count": applied,
        "cross_applied_count": cross_applied,
        "cross_source_count": len(cross_sources),
        "disposition_histogram": dict(dispositions),
        "ordering_sha256": stable_digest([
            row.proposal_id for row in order
        ]),
        "result_state_sha256": stable_digest(sorted(
            row.state_id for row in states.values()
        )),
        "coupled_teacher_count": len(atlas.coupled_applications),
        "coupled_eligible_teacher_count": len(eligible_teachers),
        "coupled_context_blocked_teacher_count": (
            len(atlas.coupled_applications) - len(eligible_teachers)
        ),
        "coupled_rooted_route_availability_histogram": coupled_context[
            "rooted_route_availability_histogram"
        ],
        "coupled_context_sha256": coupled_context["context_sha256"],
        "coupled_trigger_port_count": len(trigger_matches),
        "coupled_triggered": bool(trigger_matches),
        "eligible_teacher_result_and_companion_ports_checked": True,
        "depth_two_frontier_empty": not cross_sources,
        "depth_three_frontier_empty_by_predecessor": not cross_sources,
    }
    payload["summary_sha256"] = stable_digest(payload)
    return payload


def _fair_source_states(
    values: Sequence[RootedExchangeState],
) -> tuple[RootedExchangeState, ...]:
    buckets = defaultdict(list)
    for state in values:
        buckets[(state.lane, state.core_id)].append(state)
    queues = {
        key: deque(sorted(rows, key=lambda row: row.state_id))
        for key, rows in sorted(buckets.items())
    }
    output = []
    while queues:
        for key in tuple(queues):
            output.append(queues[key].popleft())
            if not queues[key]:
                del queues[key]
    return tuple(output)


def _candidate_placement_order(
    source_states: Sequence[RootedExchangeState],
    relations: Sequence[DirectedExactRelation], depth: int, *,
    cross_only: bool = False,
) -> tuple[
    tuple[ExchangeProposal, ...],
    Mapping[str, tuple[RootedExchangeState, DirectedExactRelation]],
]:
    """Exact inverted-source candidates, fairly interleaved by lane/core."""

    by_term: dict[TermKey, list[DirectedExactRelation]] = defaultdict(list)
    for relation in relations:
        for witness in relation.required_terms:
            by_term[witness.term_key].append(relation)
    buckets = defaultdict(list)
    payload = {}
    for state in _fair_source_states(source_states):
        candidates = {
            relation.directed_id: relation
            for tagged in state.terms
            for relation in by_term.get(tagged.term_key, ())
        }
        for relation in sorted(candidates.values(),
                               key=lambda row: row.directed_id):
            proposal = _relation_proposal(state, relation, depth)
            owners = _owner_assignment(state, relation)
            if cross_only and (
                owners is None or len(_seed_colors(owners)) < 2
            ):
                continue
            _require(proposal.proposal_id not in payload,
                     "placement proposal identity collision")
            payload[proposal.proposal_id] = (state, relation)
            buckets[(state.lane, state.core_id)].append(proposal)
    # Exchange count is fixed by this invocation.  Within each fair lane/core
    # queue follow the plan's exact defect, peak, then stable-ID order.
    ordered_buckets = {
        key: tuple(sorted(rows, key=lambda proposal: (
            payload[proposal.proposal_id][0].defect.score,
            payload[proposal.proposal_id][0].peak_weight,
            proposal.proposal_id,
        )))
        for key, rows in buckets.items()
    }
    return _fair_interleave(ordered_buckets, preserve_bucket_order=True), payload


def _validate_placement_cursor(
    cursor: SearchCursor, proposals: Sequence[ExchangeProposal],
) -> int:
    normalized = (_retag_stage(cursor, "exact_relation_placement")
                  if cursor.stage == "placement_retained_state_cap" else cursor)
    return _validate_cursor(normalized, "exact_relation_placement", proposals)


def _retag_stage(cursor: SearchCursor, stage: str) -> SearchCursor:
    return SearchCursor(
        cursor.convention, stage, cursor.ordering_sha256,
        cursor.processed_prefix_sha256, cursor.next_index,
        cursor.next_proposal, cursor.replay_checkpoint_ids,
    )


def _run_relation_prefix(
    initial_states: Mapping[tuple[object, ...], RootedExchangeState],
    proposals: Sequence[ExchangeProposal],
    payload: Mapping[
        str, tuple[RootedExchangeState, DirectedExactRelation]
    ],
    maximum_visits: int,
    maximum_states: int,
    *,
    maximum_weight: int = MAX_TRANSIENT_WEIGHT,
    cursor: SearchCursor | None = None,
) -> tuple[
    dict[tuple[object, ...], RootedExchangeState], Counter[str], Counter[str],
    int, SearchCursor | None, int,
]:
    """Replay and extend one transactional exact-relation prefix.

    A resume always rebuilds the literal prefix from ``initial_states``.  If a
    successful proposal would exceed the retention cap, that proposal remains
    the first unvisited row and none of its counters are committed.
    """

    _require(
        type(maximum_visits) is int and maximum_visits >= 0
        and type(maximum_states) is int
        and maximum_states >= len(initial_states)
        and type(maximum_weight) is int and maximum_weight >= 0,
        "relation-prefix cap is invalid",
    )
    proposal_ids = tuple(row.proposal_id for row in proposals)
    _require(len(proposal_ids) == len(set(proposal_ids)),
             "relation-prefix proposal identity collision")
    start = 0 if cursor is None else _validate_placement_cursor(
        cursor, proposals,
    )
    stop = min(len(proposals), start + maximum_visits)
    states = dict(initial_states)
    rejection: Counter[str] = Counter()
    stages: Counter[str] = Counter()
    cross_applied = 0
    prefix = _prefix_seed("exact_relation_placement")
    actual_stop = stop
    stopped_for_state_cap = False
    for index in range(stop):
        proposal = proposals[index]
        bound = payload.get(proposal.proposal_id)
        _require(bound is not None,
                 "relation-prefix proposal lost its literal payload")
        state, relation = bound
        owners = _owner_assignment(state, relation)
        if owners is None:
            rejection["required_exact_source_absent"] += 1
        else:
            result, reason = apply_exact_substitution(
                state, relation, required_owners=dict(owners),
                maximum_weight=maximum_weight,
            )
            if result is None:
                rejection[reason] += 1
            else:
                key = result.continuation_key
                if key in states:
                    rejection["duplicate_continuation_key"] += 1
                elif len(states) >= maximum_states:
                    actual_stop = index
                    stopped_for_state_cap = True
                    break
                else:
                    states[key] = result
                if len(_seed_colors(owners)) >= 2:
                    cross_applied += 1
                stages["one_exchange_applied"] += 1
        prefix = _prefix_add(prefix, proposal.proposal_id)

    _require(actual_stop >= start,
             "relation resume state cap regressed before cursor")
    next_cursor = None
    if actual_stop < len(proposals):
        next_proposal = proposals[actual_stop]
        next_cursor = SearchCursor(
            "inclusive_first_unvisited_zero_based",
            ("placement_retained_state_cap" if stopped_for_state_cap
             else "exact_relation_placement"),
            stable_digest(list(proposal_ids)), prefix, actual_stop,
            next_proposal.to_data(),
            proposal_ids[max(0, actual_stop - 16):actual_stop],
        )
    return (
        states, rejection, stages, actual_stop, next_cursor, cross_applied,
    )


def compile_exchange_campaign(
    *, maximum_independent_products: int = MAX_INDEPENDENT_REP_PRODUCTS,
    maximum_relation_attempts: int = MAX_RELATION_PLACEMENT_ATTEMPTS,
    maximum_states: int = MAX_RETAINED_EXACT_STATES,
    maximum_depth: int = MAX_CROSS_EXCHANGE_DEPTH,
    maximum_weight: int = MAX_TRANSIENT_WEIGHT,
    maximum_raw_replays: int | None = None,
    cursor: SearchCursor | None = None,
) -> ExchangeCampaign:
    """Run finite exact layers and retain the literal first unfinished row."""

    _require(
        type(maximum_independent_products) is int
        and 0 <= maximum_independent_products <= MAX_INDEPENDENT_REP_PRODUCTS
        and type(maximum_relation_attempts) is int
        and 0 <= maximum_relation_attempts <= MAX_RELATION_PLACEMENT_ATTEMPTS
        and type(maximum_states) is int
        and 0 <= maximum_states <= MAX_RETAINED_EXACT_STATES
        and type(maximum_depth) is int
        and 0 <= maximum_depth <= MAX_CROSS_EXCHANGE_DEPTH
        and type(maximum_weight) is int
        and 23 <= maximum_weight <= MAX_TRANSIENT_WEIGHT
        and (maximum_raw_replays is None or
             (type(maximum_raw_replays) is int and maximum_raw_replays >= 0)),
        "Plan-18 search cap exceeds its frozen ceiling",
    )
    composition, atlas, independent_order, row_by_id, by_core, by_math = (
        _foundation()
    )
    independent_cursor = cursor if cursor is not None and cursor.stage \
        == "independent_terminal_product" else None
    independent_run = _run_prefix(
        "independent_terminal_product", independent_order,
        maximum_independent_products, cursor=independent_cursor,
    )
    summary = _phase_a_summary(
        independent_order, row_by_id, independent_run.processed_count,
    )
    common = (
        composition, atlas, len(independent_order), 0, False,
        independent_run.cursor is None, summary["visited"],
        summary["semantic_blocked"], summary["accepted"],
        summary["rejections"], summary["scores"], summary["v_hist"],
        summary["weights"],
        summary["best_id"], summary["best_score"], None,
    )
    if independent_run.cursor is not None:
        return _finish(
            *common, 0, 0, Counter(), None, None, Counter(), Counter(), (), 0,
            independent_run.cursor, False, False, False,
            "not_reached_before_mathematical_census", 0,
        )

    route_order, route_payload = _route_schedule(independent_order, row_by_id)
    route_cursor = None
    if cursor is not None and cursor.stage in {
        "independent_route_context", "route_retained_state_cap",
    }:
        route_cursor = (_retag_stage(cursor, "independent_route_context")
                        if cursor.stage == "route_retained_state_cap" else cursor)
    elif cursor is not None:
        _require(cursor.stage in {"raw_core_replay", "exact_relation_placement",
                                  "placement_retained_state_cap"},
                 "resume cursor stage is unsupported")
    route_start = 0 if route_cursor is None else _validate_cursor(
        route_cursor, "independent_route_context", route_order,
    )
    # Resuming reconstructs the entire literal prefix/state memory first; the
    # cursor is an integrity boundary, not permission to jump over replay.
    _require(route_start <= len(route_order), "route resume index changed")
    states: dict[tuple[object, ...], RootedExchangeState] = {}
    rejection: Counter[str] = Counter()
    stages: Counter[str] = Counter()
    route_ids = tuple(row.proposal_id for row in route_order)
    for index, proposal in enumerate(route_order):
        core, terminal_routes = route_payload[proposal.proposal_id]
        state = reconstruct_root(core)
        for terminal, route in terminal_routes:
            state, reason = apply_seed_terminal(
                state, terminal, route=route, maximum_weight=maximum_weight,
            )
            if state is None:
                rejection[reason] += 1
                break
        if state is None:
            continue
        key = state.continuation_key
        if key in states:
            rejection["duplicate_continuation_key"] += 1
            continue
        if len(states) >= maximum_states:
            base = SearchCursor(
                "inclusive_first_unvisited_zero_based",
                "independent_route_context", stable_digest(list(route_ids)),
                _prefix_digest("independent_route_context", route_ids[:index]),
                index, proposal.to_data(), route_ids[max(0, index - 16):index],
            )
            return _finish(
                composition, atlas, len(independent_order), len(route_order),
                False, True, summary["visited"],
                summary["semantic_blocked"], summary["accepted"],
                summary["rejections"], summary["scores"], summary["v_hist"],
                summary["weights"],
                summary["best_id"], summary["best_score"], None,
                0, 0, Counter(), None, None,
                stages, rejection, tuple(states.values()), 0,
                _retag_stage(base, "route_retained_state_cap"), False, False,
                False,
                "not_reached_before_route_context_completion", 0,
            )
        states[key] = state
        stages["independent_state"] += 1
    route_rejection = Counter(rejection)
    raw_order, raw_payload = _raw_replay_schedule(composition, by_core, by_math)
    _require(len(raw_order) == 259_210,
             "raw independent replay population changed")
    raw_limit = len(raw_order) if maximum_raw_replays is None \
        else maximum_raw_replays
    raw_cursor = cursor if cursor is not None and cursor.stage \
        == "raw_core_replay" else None
    raw_start = 0 if raw_cursor is None else raw_cursor.next_index
    scheduler_raw_cursor = None
    if raw_cursor is not None:
        _require(raw_cursor.ordering_sha256 == stable_digest([
            row.proposal_id for row in raw_order
        ]) and raw_cursor.next_index < len(raw_order)
                 and raw_cursor.next_proposal
                 == raw_order[raw_cursor.next_index].to_data(),
                 "raw resume ordering or first-unvisited row changed")
        scheduler_raw_cursor = SearchCursor(
            raw_cursor.convention, raw_cursor.stage,
            raw_cursor.ordering_sha256,
            _prefix_digest("raw_core_replay", tuple(
                row.proposal_id for row in raw_order[:raw_cursor.next_index]
            )), raw_cursor.next_index, raw_cursor.next_proposal,
            raw_cursor.replay_checkpoint_ids,
        )
    raw_run = _run_prefix(
        "raw_core_replay", raw_order, raw_limit, cursor=scheduler_raw_cursor,
    )
    raw_prefix = _prefix_seed("raw_core_replay")
    raw_dispositions: Counter[str] = Counter()
    for index in range(raw_run.processed_count):
        proposal = raw_order[index]
        raw_core, _element, terminals = raw_payload[proposal.proposal_id]
        _replay_abstract_product(terminals)
        defect, disposition = _abstract_endpoint(raw_core, terminals)
        # Raw replay means the transported literal factors were reconstructed
        # and scored.  Repeated-column endpoints remain exact dispositions.
        _require(defect is not None or disposition == "live exact term is repeated",
                 "raw mathematical endpoint replay failed")
        outcome = ("accepted" if defect is not None else disposition)
        raw_dispositions[outcome] += 1
        raw_prefix = _prefix_add(raw_prefix, stable_digest({
            "proposal_id": proposal.proposal_id,
            "disposition": outcome,
            "score": (None if defect is None else list(defect.score)),
            "v_count": (None if defect is None else len(defect.v_cells)),
            "weight": (None if defect is None else int(disposition)),
        }))
        if raw_cursor is not None and index + 1 == raw_start:
            _require(raw_prefix == raw_cursor.processed_prefix_sha256,
                     "raw resume outcome prefix changed")
    _require(raw_start <= raw_run.processed_count,
             "raw replay resume moved backwards")
    if raw_cursor is not None and raw_start == 0:
        _require(raw_cursor.processed_prefix_sha256
                 == _prefix_seed("raw_core_replay"),
                 "raw zero cursor outcome prefix changed")
    raw_digest = raw_prefix
    raw_ordering = stable_digest([row.proposal_id for row in raw_order])
    if raw_run.cursor is not None:
        outcome_cursor = SearchCursor(
            raw_run.cursor.convention, raw_run.cursor.stage,
            raw_run.cursor.ordering_sha256, raw_digest,
            raw_run.cursor.next_index, raw_run.cursor.next_proposal,
            raw_run.cursor.replay_checkpoint_ids,
        )
        return _finish(
            composition, atlas, len(independent_order), len(route_order), True,
            True, summary["visited"], summary["semantic_blocked"],
            summary["accepted"], summary["rejections"], summary["scores"],
            summary["v_hist"], summary["weights"], summary["best_id"],
            summary["best_score"], None,
            len(raw_order), raw_run.processed_count, raw_dispositions,
            raw_digest, raw_ordering,
            stages,
            rejection, tuple(states.values()), 0, outcome_cursor, False,
            False, False, "not_reached_before_raw_replay_completion", 0,
        )

    abstract_exchange = _abstract_one_exchange_summary(
        independent_order, row_by_id, atlas.directed_relations,
    )

    # Phase B uses the plan's exact inverted source index.  A candidate shares
    # at least one literal required occurrence; partial-source rows retain a
    # disposition, while no all-absent Cartesian rows create artificial work.
    relations = tuple(sorted(atlas.directed_relations,
                             key=lambda row: row.directed_id))
    source_states = _fair_source_states(tuple(states.values()))
    placement_order, placement_payload = _candidate_placement_order(
        source_states, relations, 1,
    )
    _require(placement_order,
             "rooted inverted-index candidate census became empty")
    depth_one_full = sum(
        _owner_assignment(*placement_payload[row.proposal_id]) is not None
        for row in placement_order
    )
    depth_one_partial = len(placement_order) - depth_one_full
    _require(
        len(placement_order) == 111_382
        and depth_one_full == 37_254
        and depth_one_partial == 74_128,
        "rooted inverted-index Phase-B census changed",
    )
    placement_start = 0
    if cursor is not None and cursor.stage in {
        "exact_relation_placement", "placement_retained_state_cap",
    }:
        placement_start = _validate_placement_cursor(cursor, placement_order)
    remaining_campaign_budget = max(
        0, MAX_RELATION_PLACEMENT_ATTEMPTS - placement_start,
    )
    initial_states = dict(states)
    (
        states, placement_rejection, placement_stages, actual_stop,
        placement_cursor, rooted_cross_applied,
    ) = _run_relation_prefix(
        initial_states, placement_order, placement_payload,
        min(maximum_relation_attempts, remaining_campaign_budget),
        maximum_states, maximum_weight=maximum_weight,
        cursor=(cursor if cursor is not None and cursor.stage in {
            "exact_relation_placement", "placement_retained_state_cap",
        } else None),
    )
    rejection.update(placement_rejection)
    stages.update(placement_stages)
    depth_two_status = "not_started"
    depth_three_status = "not_started"
    # A completed depth-one lane may derive the next cross-ancestry worklist.
    # The current bounded run normally stops earlier on state retention; never
    # claim later depths from an unclosed predecessor.
    if placement_cursor is None and maximum_depth >= 2:
        cross_sources = tuple(
            row for row in states.values() if _has_cross_ancestry(row)
        )
        depth_two_status = (
            "empty_cross_ancestry_frontier" if not cross_sources
            else "derived_not_visited"
        )
        if maximum_depth >= 3:
            depth_three_status = (
                "empty_cross_ancestry_frontier"
                if not cross_sources
                else "not_started_before_depth_two_completion"
            )
    coupled_context = _coupled_teacher_context_summary(atlas)
    eligible_ids = set(coupled_context["eligible_teacher_ids"])
    eligible_teachers = tuple(
        teacher for teacher in atlas.coupled_applications
        if teacher.application_id in eligible_ids
    )
    _require(not eligible_teachers,
             "coupled teacher gained a fully rooted joint source context")
    coupled_products = {
        port for state in states.values()
        for step in state.path if step.step_kind == "exact_relation"
        for port in step.produced_term_keys + step.companion_ports_added
    }
    teacher_ports = {
        row.term_key for teacher in eligible_teachers
        for row in teacher.result_terms
    }
    coupled_triggered = bool(coupled_products & teacher_ports)
    coupled_trigger_matches = coupled_products & teacher_ports
    _require(not coupled_triggered,
             "coupled extension trigger now requires explicit traversal")
    if placement_cursor is None and depth_two_status == "derived_not_visited":
        cross_sources = tuple(sorted(
            (row for row in states.values() if _has_cross_ancestry(row)),
            key=lambda row: row.state_id,
        ))
        depth_two_order, _ = _candidate_placement_order(
            cross_sources, relations, 2, cross_only=True,
        )
        _require(not depth_two_order,
                 "nonempty depth-two frontier requires exact traversal")
        depth_two_status = "empty_cross_step_frontier"
        depth_three_status = "empty_predecessor_frontier"
    declared_complete = (
        placement_cursor is None
        and depth_two_status in {
            "empty_cross_ancestry_frontier", "empty_cross_step_frontier",
        }
        and depth_three_status in {
            "empty_cross_ancestry_frontier", "empty_predecessor_frontier",
        }
        and not coupled_triggered
    )
    return _finish(
        composition, atlas, len(independent_order), len(route_order), True,
        True, summary["visited"], summary["semantic_blocked"],
        summary["accepted"], summary["rejections"], summary["scores"],
        summary["v_hist"], summary["weights"], summary["best_id"],
        summary["best_score"], abstract_exchange,
        len(raw_order), len(raw_order), raw_dispositions,
        raw_digest, raw_ordering,
        stages, rejection,
        tuple(states.values()), actual_stop, placement_cursor, True,
        True, declared_complete,
        ("raw_complete_relation_placement_cursor_retained"
         if placement_cursor is not None
         else "not_triggered_no_fully_rooted_teacher_context"),
        (368 if rooted_cross_applied == 0 else 0),
        coupled_trigger_port_count=len(coupled_trigger_matches),
        coupled_eligible_teacher_count=coupled_context[
            "eligible_teacher_count"
        ],
        coupled_context_blocked_teacher_count=coupled_context[
            "context_blocked_teacher_count"
        ],
        coupled_rooted_route_availability=Counter(
            coupled_context["rooted_route_availability_histogram"]
        ),
        coupled_context_sha256=str(coupled_context["context_sha256"]),
        route_attempts=len(route_order), route_applied=stages["independent_state"],
        route_rejection=route_rejection,
        route_lane=Counter(row.lane for row in route_order),
        route_ordering=stable_digest([row.proposal_id for row in route_order]),
        route_state_digest=stable_digest(sorted(
            row.state_id for row in source_states
        )),
        depth_one_complete=placement_cursor is None,
        depth_two_status=depth_two_status,
        depth_three_status=depth_three_status,
        depth_one_candidates=len(placement_order),
        depth_one_full=depth_one_full,
        depth_one_partial=depth_one_partial,
        depth_one_ordering=stable_digest([
            row.proposal_id for row in placement_order
        ]),
        rooted_cross_applied=rooted_cross_applied,
        rooted_cross_sources=sum(
            _has_cross_ancestry(row) for row in states.values()
        ),
    )


def regenerate_cursor_boundary(cursor: SearchCursor) -> dict[str, object]:
    """Rebuild a cursor boundary from frozen inputs, never caller worklists."""

    _require(type(cursor) is SearchCursor,
             "cursor regeneration needs a strict SearchCursor")
    composition, atlas, independent_order, row_by_id, by_core, by_math = (
        _foundation()
    )
    proposals: Sequence[object]
    stage = cursor.stage
    if stage == "independent_terminal_product":
        proposals = independent_order
        normalized = cursor
    elif stage in {"independent_route_context", "route_retained_state_cap"}:
        proposals, _ = _route_schedule(independent_order, row_by_id)
        normalized = (_retag_stage(cursor, "independent_route_context")
                      if stage == "route_retained_state_cap" else cursor)
        stage = "independent_route_context"
    elif stage == "raw_core_replay":
        raw_order, raw_payload = _raw_replay_schedule(
            composition, by_core, by_math,
        )
        _require(cursor.next_index < len(raw_order)
                 and cursor.ordering_sha256 == stable_digest([
                     row.proposal_id for row in raw_order
                 ]), "raw cursor ordering or index changed")
        prefix = _prefix_seed("raw_core_replay")
        for proposal in raw_order[:cursor.next_index]:
            raw_core, _element, terminals = raw_payload[proposal.proposal_id]
            _replay_abstract_product(terminals)
            defect, disposition = _abstract_endpoint(raw_core, terminals)
            outcome = "accepted" if defect is not None else disposition
            prefix = _prefix_add(prefix, stable_digest({
                "proposal_id": proposal.proposal_id,
                "disposition": outcome,
                "score": (None if defect is None else list(defect.score)),
                "v_count": (None if defect is None
                            else len(defect.v_cells)),
                "weight": (None if defect is None else int(disposition)),
            }))
        expected_next = raw_order[cursor.next_index].to_data()
        _require(cursor.processed_prefix_sha256 == prefix
                 and cursor.next_proposal == expected_next,
                 "raw cursor outcome prefix or first-unvisited row changed")
        return {
            "validated": True,
            "ordering_sha256": cursor.ordering_sha256,
            "processed_count": cursor.next_index,
            "processed_prefix_sha256": prefix,
            "next_proposal": expected_next,
        }
    elif stage in {"exact_relation_placement", "placement_retained_state_cap"}:
        _route_order, _route_payload, states, _rejection = (
            _rooted_replay_bundle()
        )
        source_states = _fair_source_states(tuple(states.values()))
        relations = tuple(sorted(atlas.directed_relations,
                                 key=lambda row: row.directed_id))
        proposals, _ = _candidate_placement_order(
            source_states, relations, 1,
        )
        _require(cursor.next_index < len(proposals),
                 "relation cursor points past depth-one work")
        index = _validate_placement_cursor(cursor, proposals)
        expected_ordering = stable_digest([
            row.proposal_id for row in proposals
        ])
        prefix = _prefix_digest(
            "exact_relation_placement",
            tuple(row.proposal_id for row in proposals[:index]),
        )
        expected_next = proposals[index].to_data()
        return {
            "validated": True, "ordering_sha256": expected_ordering,
            "processed_count": index,
            "processed_prefix_sha256": prefix,
            "next_proposal": expected_next,
        }
    else:
        raise Plan18SearchError(
            f"cursor stage {cursor.stage!r} has no completed regenerator"
        )
    index = _validate_cursor(normalized, stage, proposals)
    return {
        "validated": True,
        "ordering_sha256": normalized.ordering_sha256,
        "processed_count": index,
        "processed_prefix_sha256": normalized.processed_prefix_sha256,
        "next_proposal": normalized.next_proposal,
    }


@lru_cache(maxsize=1)
def exchange_report() -> dict[str, object]:
    return compile_exchange_campaign().to_data(include_states=False)


__all__ = [
    "ExchangeCampaign", "ExchangeProposal", "IndependentProposal",
    "Plan18SearchError", "PrefixRun", "RawReplayProposal",
    "RouteContextProposal", "SearchCursor", "compile_exchange_campaign",
    "exchange_report", "regenerate_cursor_boundary",
    "regenerate_abstract_one_exchange_summary", "regenerate_phase_a_census",
    "regenerate_raw_replay_summary", "regenerate_rooted_phase_b_summary",
    "regenerate_rooted_route_context_summary",
]
