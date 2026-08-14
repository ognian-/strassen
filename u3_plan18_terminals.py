#!/usr/bin/env python3
"""Compile and replay Plan 18's compact exact macro-terminal foundation.

The default path decodes a literal fixture and never starts the expensive
Plan-17 producer.  :func:`extract_live_terminal_fixture` is the one explicit
integration path used to create or reconcile that fixture.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
from typing import Mapping, Sequence

from plan17_records import TermKey, TermWitness, term_sum
from plan18_records import (
    EXPECTED_TERMINAL_FIXTURE_SHA256,
    PLAN17_ARTIFACT_DIGESTS,
    PLAN18_TERMINAL_SCHEMA_VERSION,
    CoupledTeacherApplication,
    DirectedExactRelation,
    ExactRelation,
    ParkedPlan17Cursor,
    Plan18RecordError,
    Plan18TerminalFixture,
    PremiseMeasurements,
    SingleSeedTerminal,
    TerminalAtlas,
    TerminalRoute,
    TerminalStep,
)
from u3_branch import stable_digest


class Plan18TerminalError(ValueError):
    """The live terminal producer or compact fixture failed exact replay."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan18TerminalError(message)


def _term_data(term: TermKey) -> list[object]:
    return [term[0], [list(row) for row in term[1]]]


def _side_data(terms: Sequence[TermWitness]) -> list[object]:
    return [_term_data(row.term_key) for row in terms]


def _terminal_id(
    seed: TermWitness, goal_pair: tuple[int, int],
    endpoint: Sequence[TermWitness],
) -> str:
    return stable_digest({
        "schema": "plan18_mathematical_seed_terminal_v1",
        "seed": _term_data(seed.term_key),
        "goal_pair": list(goal_pair),
        "endpoint": _side_data(endpoint),
    })


def _directed_id(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> str:
    return stable_digest({
        "schema": "plan18_directed_exact_relation_v1",
        "required": _side_data(required),
        "produced": _side_data(produced),
    })


def _relation_id(
    left: Sequence[TermWitness], right: Sequence[TermWitness],
) -> str:
    return stable_digest({
        "schema": "plan18_unoriented_exact_relation_v1",
        "sides": sorted((_side_data(left), _side_data(right))),
    })


def _route_id_payload(
    state: object, start_id: str, state_path: Sequence[str],
    steps: Sequence[TerminalStep], peak_cost: int,
) -> dict[str, object]:
    return {
        "schema": "plan18_terminal_application_route_v1",
        "application_state_id": getattr(state, "state_id"),
        "start_state_id": start_id,
        "seed_id": getattr(state, "seed_id"),
        "orbit_family_id": getattr(state, "orbit_family_id"),
        "origin_authority": getattr(state, "origin_authority"),
        "origin_entry_ids": list(getattr(state, "origin_entry_ids")),
        "state_path_ids": list(state_path),
        "move_ids": [row.move_id for row in steps],
        "peak_cost": peak_cost,
        "resources": list(getattr(state, "resource_columns")),
        "causal": [_term_data(row) for row in getattr(state, "causal_terms")],
        "companions": [
            _term_data(row) for row in getattr(state, "companion_ports")
        ],
    }


def _compile_live_routes(
    states: Sequence[object], moves: Sequence[object],
) -> Mapping[str, TerminalRoute]:
    """Replay every history from its exact radius-zero start."""

    from u3_plan15_signing import regenerated_junction_transports
    from u3_plan17_factorizations import (
        apply_fiber_move, transport_companion_index,
    )

    by_id = {getattr(row, "state_id"): row for row in states}
    move_by_id = {getattr(row, "move_id"): row for row in moves}
    starts = {}
    for row in states:
        if getattr(row, "local_radius") != 0:
            continue
        key = (
            getattr(row, "seed_id"), getattr(row, "orbit_family_id"),
            getattr(row, "origin_authority"),
            tuple(getattr(row, "origin_entry_ids")),
        )
        _require(key not in starts, "a terminal route has two radius-zero starts")
        starts[key] = row
    companions = transport_companion_index(regenerated_junction_transports())
    replay_cache: dict[tuple[str, tuple[str, ...]], object] = {}
    route_by_state = {}
    for state in sorted(states, key=lambda row: getattr(row, "state_id")):
        key = (
            getattr(state, "seed_id"), getattr(state, "orbit_family_id"),
            getattr(state, "origin_authority"),
            tuple(getattr(state, "origin_entry_ids")),
        )
        _require(key in starts, "a terminal route lost its exact radius-zero start")
        start = starts[key]
        current = start
        path = [getattr(start, "state_id")]
        steps = []
        peak = int(getattr(start, "cost"))
        history = tuple(getattr(state, "history"))
        for offset, move_id in enumerate(history):
            prefix = history[:offset + 1]
            cache_key = (getattr(start, "state_id"), prefix)
            old = current
            if cache_key in replay_cache:
                result = replay_cache[cache_key]
            else:
                _require(move_id in move_by_id,
                         "terminal route names a move outside the fixture alphabet")
                result, reason = apply_fiber_move(
                    current, move_by_id[move_id],
                    companion_by_junction=companions,
                )
                _require(reason == "applied" and result is not None,
                         "terminal route exact move does not replay")
                replay_cache[cache_key] = result
            move = move_by_id[move_id]
            step = TerminalStep(
                move_id, getattr(old, "state_id"), getattr(result, "state_id"),
                tuple(row.term_key for row in getattr(move, "required_terms")),
                tuple(row.term_key for row in getattr(move, "produced_terms")),
                getattr(state, "seed_id"), int(getattr(old, "cost")),
                int(getattr(result, "cost")),
            )
            steps.append(step)
            current = result
            path.append(getattr(current, "state_id"))
            peak = max(peak, int(getattr(current, "cost")))
        _require(getattr(current, "state_id") == getattr(state, "state_id")
                 and current == state and all(value in by_id for value in path),
                 "terminal route did not reach its literal stored endpoint")
        payload = _route_id_payload(state, getattr(start, "state_id"), path,
                                    steps, peak)
        route = TerminalRoute(
            stable_digest(payload), getattr(state, "state_id"),
            getattr(start, "state_id"), getattr(state, "seed_id"),
            getattr(state, "orbit_family_id"),
            getattr(state, "origin_authority"),
            tuple(getattr(state, "origin_entry_ids")), tuple(path), tuple(steps),
            int(getattr(state, "inherited_global_depth")),
            int(getattr(state, "local_radius")), peak,
            tuple(getattr(state, "resource_columns")),
            tuple(getattr(state, "causal_terms")),
            tuple(getattr(state, "companion_ports")),
        )
        route_by_state[route.application_state_id] = route
    _require(len(route_by_state) == len(states),
             "terminal route compiler omitted an application state")
    return route_by_state


def _compile_live_terminals(
    states: Sequence[object], routes: Mapping[str, TerminalRoute],
) -> tuple[SingleSeedTerminal, ...]:
    grouped: dict[tuple[object, ...], list[object]] = defaultdict(list)
    for state in states:
        key = (
            getattr(state, "seed_id"), getattr(state, "goal_pair"),
            tuple(row.term_key for row in getattr(state, "terms")),
        )
        grouped[key].append(state)
    output = []
    for values in grouped.values():
        values.sort(key=lambda row: getattr(row, "state_id"))
        first = values[0]
        seed = getattr(first, "seed_term")
        terms = tuple(getattr(first, "terms"))
        _require(all(
            getattr(row, "seed_term") == seed
            and tuple(getattr(row, "terms")) == terms
            and getattr(row, "goal_pair") == getattr(first, "goal_pair")
            for row in values
        ), "one mathematical terminal grouped unequal literal witnesses")
        route_rows = tuple(sorted(
            (routes[getattr(row, "state_id")] for row in values),
            key=lambda row: row.route_id,
        ))
        output.append(SingleSeedTerminal(
            _terminal_id(seed, getattr(first, "goal_pair"), terms),
            getattr(first, "seed_id"), seed, getattr(first, "goal_pair"),
            terms, route_rows,
        ))
    result = tuple(sorted(output, key=lambda row: row.terminal_id))
    _require(len(result) == 138 and sum(len(row.routes) for row in result) == 2_526,
             "live mathematical-terminal population changed")
    return result


def _compile_live_relations(moves: Sequence[object]) -> tuple[ExactRelation, ...]:
    directed_groups: dict[tuple[object, ...], list[object]] = defaultdict(list)
    for move in moves:
        _require(getattr(move, "is_zero_relation"),
                 "Plan-18 relation alphabet contains a nonzero arrow")
        required = tuple(getattr(move, "required_terms"))
        produced = tuple(getattr(move, "produced_terms"))
        directed_groups[(
            tuple(row.term_key for row in required),
            tuple(row.term_key for row in produced),
        )].append(move)
    _require(len(directed_groups) == 516,
             "live directed exact-relation population changed")

    directional = {}
    for side_key, rows in directed_groups.items():
        rows.sort(key=lambda row: getattr(row, "move_id"))
        first = rows[0]
        required = tuple(getattr(first, "required_terms"))
        produced = tuple(getattr(first, "produced_terms"))
        _require(all(
            tuple(getattr(row, "required_terms")) == required
            and tuple(getattr(row, "produced_terms")) == produced
            for row in rows
        ), "one directed relation grouped unequal factor witnesses")
        inverse_key = (side_key[1], side_key[0])
        _require(inverse_key in directed_groups,
                 "directed exact relation lacks its literal inverse")
        rid = _relation_id(required, produced)
        directional[side_key] = DirectedExactRelation(
            _directed_id(required, produced), rid, required, produced,
            tuple(sorted(getattr(row, "move_id") for row in rows)),
            tuple(sorted({getattr(row, "kind") for row in rows})),
            tuple(sorted({value for row in rows
                          for value in getattr(row, "provenance_ids")})),
        )

    output = []
    visited = set()
    for side_key in sorted(directional):
        if side_key in visited:
            continue
        inverse = (side_key[1], side_key[0])
        left, right = directional[side_key], directional[inverse]
        if side_key > inverse:
            left, right = right, left
        output.append(ExactRelation(left.relation_id, left, right))
        visited.update((side_key, inverse))
    result = tuple(sorted(output, key=lambda row: row.relation_id))
    _require(len(result) == 258
             and sum(len(row.move_ids) for relation in result
                     for row in relation.directions) == 624,
             "live unoriented relation/move accounting changed")
    return result


def _compile_live_coupled(
    applications: Sequence[object], states: Sequence[object],
    routes: Mapping[str, TerminalRoute],
) -> tuple[CoupledTeacherApplication, ...]:
    state_by_id = {getattr(row, "state_id"): row for row in states}
    output = []
    for row in applications:
        state_ids = tuple(getattr(row, "source_state_ids"))
        source_states = tuple(state_by_id[value] for value in state_ids)
        output.append(CoupledTeacherApplication(
            getattr(row, "application_id"), getattr(row, "move_id"),
            state_ids, tuple(getattr(row, "source_seed_ids")),
            tuple(routes[value].route_id for value in state_ids),
            tuple(getattr(state, "origin_authority") for state in source_states),
            tuple(getattr(row, "required_term_owners")),
            tuple(getattr(row, "source_joint_terms")),
            tuple(getattr(row, "result_joint_terms")),
            int(getattr(row, "source_cost")), int(getattr(row, "result_cost")),
            int(getattr(row, "independent_primitive_cost")),
            bool(getattr(row, "resource_disjoint_screen")),
            bool(getattr(row, "interface_changed_at_primitive_cost")),
            bool(getattr(row, "strict_cost_reduction")),
        ))
    result = tuple(sorted(output, key=lambda value: value.application_id))
    _require(len(result) == 24, "live coupled teacher population changed")
    return result


def _parked_cursor(value: object) -> ParkedPlan17Cursor:
    _require(value is not None, "Plan-17 independent cursor disappeared")
    return ParkedPlan17Cursor(
        getattr(value, "convention"), getattr(value, "cursor_stage"),
        int(getattr(value, "processed_attempt_count")),
        getattr(value, "next_move_id"), tuple(getattr(value, "next_state_ids")),
        tuple(getattr(value, "next_required_owner_state_ids")),
        getattr(value, "next_joint_state_id"),
        getattr(value, "processed_prefix_sha256"),
    )


def extract_live_terminal_fixture(atlas: object | None = None) -> Plan18TerminalFixture:
    """Run the explicit cold Plan-17 integration path exactly once."""

    if atlas is None:
        from u3_plan17_factorizations import compile_factorization_atlas
        atlas = compile_factorization_atlas()
    expected_factorization = dict(PLAN17_ARTIFACT_DIGESTS)[
        "factorization_fibers"
    ]
    # The published binding is the compact factorization *report* digest,
    # not the internal atlas-object digest.  Rebuild the same report envelope
    # without materializing its 441,792 transition rows.
    factorization_payload = getattr(atlas, "to_data")(include_rows=False)
    factorization_payload["atlas_sha256"] = getattr(atlas, "atlas_sha256")
    factorization_payload["report_sha256"] = stable_digest(
        factorization_payload
    )
    _require(factorization_payload["report_sha256"] == expected_factorization,
             "live Plan-17 factorization report digest changed")
    fibers = getattr(atlas, "fibers")
    states = tuple(getattr(fibers, "states"))
    moves = tuple(getattr(atlas, "moves"))
    cross = getattr(atlas, "cross_seed")
    routes = _compile_live_routes(states, moves)
    terminals = _compile_live_terminals(states, routes)
    relations = _compile_live_relations(moves)
    coupled = _compile_live_coupled(
        tuple(getattr(cross, "coupled_applications")), states, routes,
    )
    premise = PremiseMeasurements(
        len(states), len(routes), len(terminals), len(moves),
        sum(len(row.directions) for row in relations), len(relations),
        len(coupled), max(row.cost for row in terminals),
        max(direction.cost_change for relation in relations
            for direction in relation.directions),
        max(route.local_depth for terminal in terminals
            for route in terminal.routes),
    )
    return Plan18TerminalFixture(
        PLAN18_TERMINAL_SCHEMA_VERSION, PLAN17_ARTIFACT_DIGESTS,
        terminals, relations, coupled, premise,
        _parked_cursor(getattr(cross, "independent_cursor")),
    )


def verify_terminal_fixture(
    fixture: Plan18TerminalFixture,
) -> Plan18TerminalFixture:
    """Authenticate the frozen fixture and replay its literal mathematics.

    The accepted whole-fixture digest is the authority for frozen Plan-17
    provenance metadata and route ledgers.  This function also independently
    replays the exact terminal, relation, route, and coupled equalities.  Use
    :func:`reconcile_terminal_fixture` when those provenance fields themselves
    must be independently re-derived from the live Plan-17 producer.
    """

    _require(type(fixture) is Plan18TerminalFixture,
             "terminal verifier requires the strict fixture record")
    _require(fixture.fixture_sha256 == EXPECTED_TERMINAL_FIXTURE_SHA256,
             "terminal fixture is not the accepted authenticated foundation")
    directed_by_move = {
        move_id: direction
        for relation in fixture.relations for direction in relation.directions
        for move_id in direction.move_ids
    }
    _require(len(directed_by_move) == 624,
             "terminal fixture move index omitted a Plan-17 move")
    route_by_id = {}
    route_by_state = {}
    for terminal in fixture.terminals:
        _require(term_sum(terminal.endpoint_terms) == terminal.seed_term.entries,
                 "terminal verifier found an unequal primitive presentation")
        for route in terminal.routes:
            route_by_id[route.route_id] = route
            route_by_state[route.application_state_id] = route
            _require(route.local_depth == len(route.steps)
                     and route.state_path_ids[-1] == route.application_state_id,
                     "terminal verifier found a broken route path")
            for step in route.steps:
                _require(step.move_id in directed_by_move,
                         "terminal route step is absent from relation fixture")
                direction = directed_by_move[step.move_id]
                _require(
                    step.required_terms
                    == tuple(row.term_key for row in direction.required_terms)
                    and step.produced_terms
                    == tuple(row.term_key for row in direction.produced_terms),
                    "terminal route step differs from its exact relation side",
                )
    _require(len(route_by_id) == len(route_by_state) == 2_526,
             "terminal verifier lost a history-bearing route")
    for relation in fixture.relations:
        for direction in relation.directions:
            _require(term_sum(direction.required_terms)
                     == term_sum(direction.produced_terms),
                     "terminal verifier found a nonzero relation")
    for coupled in fixture.coupled_applications:
        _require(all(value in route_by_id for value in coupled.source_route_ids)
                 and all(value in route_by_state
                         for value in coupled.source_state_ids),
                 "coupled teacher names an absent source route")
        _require(term_sum(coupled.source_terms) == term_sum(coupled.result_terms),
                 "terminal verifier found an unequal coupled teacher")
    return fixture


@lru_cache(maxsize=1)
def _load_verified_fixture() -> Plan18TerminalFixture:
    from plan18_fixture_data import load_literal_fixture

    fixture = verify_terminal_fixture(Plan18TerminalFixture.from_data(
        load_literal_fixture()
    ))
    _require(fixture.fixture_sha256 == EXPECTED_TERMINAL_FIXTURE_SHA256,
             "compact fixture differs from the accepted Plan-18 foundation")
    return fixture


def reconcile_terminal_fixture(
    fixture: Plan18TerminalFixture | None = None,
    live_atlas: object | None = None,
) -> dict[str, object]:
    """Compare every compact literal witness with the live Plan-17 producer."""

    compact = _load_verified_fixture() if fixture is None else verify_terminal_fixture(
        fixture
    )
    live = extract_live_terminal_fixture(live_atlas)
    verify_terminal_fixture(live)
    _require(compact.to_data(include_digest=False)
             == live.to_data(include_digest=False),
             "compact terminal fixture differs from live literal witnesses")
    return {
        "kind": "plan18_terminal_fixture_reconciliation",
        "status": "exact_literal_match",
        "fixture_sha256": compact.fixture_sha256,
        "live_fixture_sha256": live.fixture_sha256,
        "witnesses_compared": True,
        "digest_only_verification_used": False,
        "literal_fixture_authenticated": True,
        "literal_mathematics_replayed": True,
        "independent_live_provenance_reconciled": True,
        "route_ledgers_independently_derived": True,
        "provenance_mode": "independent_live_producer_reconciled",
    }


@lru_cache(maxsize=2)
def compile_terminal_atlas(*, reconcile_live: bool = False) -> TerminalAtlas:
    """Load the fast compact foundation; optionally run cold reconciliation."""

    fixture = _load_verified_fixture()
    if reconcile_live:
        reconcile_terminal_fixture(fixture)
    return TerminalAtlas(fixture, reconcile_live)


def terminal_atlas_report(
    *, include_rows: bool = False, reconcile_live: bool = False,
) -> dict[str, object]:
    return compile_terminal_atlas(reconcile_live=reconcile_live).to_data(
        include_rows=include_rows
    )


__all__ = [
    "Plan18TerminalError", "compile_terminal_atlas",
    "extract_live_terminal_fixture", "reconcile_terminal_fixture",
    "terminal_atlas_report", "verify_terminal_fixture",
]
