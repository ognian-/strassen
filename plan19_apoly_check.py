#!/usr/bin/env python3
"""Independent read-only controls for the Plan-19 coordinate campaign.

The producer is allowed to arrange work and retain compact records.  This
module supplies the second implementation of the mathematics: it expands
literal factors, reconstructs the frozen block roots, performs direct macro
and exact-relation substitutions, rebuilds every 729-cell defect trace, and
checks finite search/cursor and coefficient witnesses.  Producer completion
or success booleans are never used as evidence.
"""

from __future__ import annotations

from collections import Counter, defaultdict, deque
from dataclasses import replace
from fractions import Fraction
from functools import lru_cache
from itertools import permutations, product
from typing import Iterable, Mapping, Sequence

try:  # deliberately optional in the ordinary project interpreter
    import networkx as nx
    import sympy as sp
except ModuleNotFoundError:  # pragma: no cover - exercised outside apoly
    nx = None
    sp = None

from plan19_environment import (
    compare_environment_snapshots, environment_snapshot,
)
from plan19_fixture_data import fixture_data
from plan19_records import (
    ContextCore, ExactTerminalMacro, Plan19DemandFixture,
)
from u3_branch import stable_digest


class Plan19ApolyCheckError(RuntimeError):
    """An independently reconstructed Plan-19 witness disagreed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan19ApolyCheckError(message)


def _require_apoly() -> None:
    _require(sp is not None and nx is not None,
             "run this checker in the existing read-only apoly environment")


def _rational(value: object) -> object:
    _require_apoly()
    fraction = Fraction(value)  # type: ignore[arg-type]
    return sp.Rational(fraction.numerator, fraction.denominator)


def _expanded_factors(
    factors: Sequence[Sequence[object]],
) -> dict[int, object]:
    """Expand one factor triple without ``TermWitness.entries`` helpers."""

    _require_apoly()
    _require(len(factors) == 3 and all(len(row) == 9 for row in factors),
             "independent factor triple has the wrong dimensions")
    supports = tuple(tuple(
        (index, _rational(value)) for index, value in enumerate(row)
        if _rational(value) != 0
    ) for row in factors)
    _require(all(supports), "independent factor triple contains a zero factor")
    result: dict[int, object] = {}
    for selected in product(*supports):
        indices = tuple(row[0] for row in selected)
        value = sp.prod(row[1] for row in selected)
        cell = (indices[0] * 9 + indices[1]) * 9 + indices[2]
        _require(value != 0 and cell not in result,
                 "independent rank-one expansion duplicated a coordinate")
        result[cell] = value
    return result


@lru_cache(maxsize=65_536)
def _expanded_witness(witness: object) -> dict[int, object]:
    expanded = _expanded_factors(getattr(witness, "factors"))
    _require(all(sp.denom(value) == 1 for value in expanded.values()),
             "Plan-19 literal witness became nonintegral")
    entries = tuple(sorted((cell, int(value))
                           for cell, value in expanded.items()))
    _require(entries == getattr(witness, "entries"),
             "literal factors do not expand to the retained entries")
    return expanded


def _dense_sum(witnesses: Iterable[object]) -> tuple[object, ...]:
    _require_apoly()
    result = [sp.Integer(0)] * 729
    for witness in witnesses:
        for cell, value in _expanded_witness(witness).items():
            result[cell] += value
    return tuple(result)


def _sparse_dense(entries: Sequence[Sequence[int]]) -> tuple[object, ...]:
    _require_apoly()
    result = [sp.Integer(0)] * 729
    for cell, value in entries:
        _require(type(cell) is int and 0 <= cell < 729
                 and type(value) is int and value,
                 "independent sparse tensor row is malformed")
        result[cell] += value
    return tuple(result)


def _factor_support_masks(factors: Sequence[Sequence[object]]) -> tuple[int, ...]:
    return tuple(sum(1 << index for index, value in enumerate(row)
                     if _rational(value) != 0) for row in factors)


def _witness_from_rank_one(column: int, term: object) -> object:
    """Rebuild a base witness, including its literal digest, independently."""

    from plan17_records import TermWitness
    from u3_anchor import spatial_class
    from u3_compiler import compile_columns
    from u3_flexible_lift import FLEXIBLE_PROFILES

    record = compile_columns()[column]
    factors = tuple(tuple(int(value) for value in row)
                    for row in getattr(term, "factors"))
    expanded = _expanded_factors(factors)
    _require(all(sp.denom(value) == 1 for value in expanded.values()),
             "base block factor is not integral")
    entries = tuple(sorted((cell, int(value))
                           for cell, value in expanded.items()))
    spatial = spatial_class(record)
    flexible = record.profile in FLEXIBLE_PROFILES
    digest = stable_digest({
        "schema": "plan17_literal_term_witness_v1",
        "column": column,
        "entries": [list(row) for row in entries],
        "factors": [list(row) for row in factors],
        "spatial_class": spatial,
        "profile": record.profile,
        "flexible": flexible,
    })
    return TermWitness(column, entries, factors, spatial, record.profile,
                       flexible, digest)


@lru_cache(maxsize=1)
def _target_dense() -> tuple[object, ...]:
    from u3_compiler import raw_dictionary
    _, _, mask, _ = raw_dictionary()
    return tuple(sp.Integer((mask >> cell) & 1) for cell in range(729))


@lru_cache(maxsize=4_096)
def _root_rows(core: ContextCore) -> tuple[tuple[object, tuple[str, ...]], ...]:
    """Reconstruct ``R26-six singletons+three seeds`` outside Plan-19."""

    from u3_anchor import fixed_anchor
    from u3_plan14_blocks import coordinate_block26_control
    from u3_plan17_compose import _canonical_seed_terms

    block = coordinate_block26_control()
    block_terms = {
        column: _witness_from_rank_one(column, term)
        for column, term in zip(block.indices, block.decomposition.terms)
    }
    seeds = {
        column: _witness_from_rank_one(column, term)
        for column, term in _canonical_seed_terms(core.seed_indices).items()
    }
    removed = set(core.removed_singletons)
    anchor = set(fixed_anchor().indices)
    rows: list[tuple[object, tuple[str, ...]]] = []
    for column, witness in sorted(block_terms.items()):
        if column in removed:
            continue
        owner = (f"anchor:{column}" if column in anchor
                 else f"fringe:{column}")
        rows.append((witness, (owner,)))
    for slot, column in enumerate(core.seed_indices):
        owner = f"seed:{slot}:{column}"
        rows.append((seeds[column], (owner,)))
    result = tuple(sorted(rows, key=lambda row: getattr(row[0], "term_key")))
    _require(len(result) == 23
             and tuple(sorted(getattr(row[0], "column") for row in result))
             == core.support_indices,
             "independent block root differs from the compact core support")
    boundary = tuple(a - b for a, b in zip(
        _dense_sum(row[0] for row in result), _target_dense(),
    ))
    _require(boundary == _sparse_dense(core.boundary_entries),
             "independent block root differs from its exact open boundary")
    return result


def _inverse_key(witness: object) -> tuple[object, ...]:
    return (getattr(witness, "column"),
            tuple((cell, -value)
                  for cell, value in getattr(witness, "entries")))


def _normalize(
    rows: Sequence[tuple[object, tuple[str, ...]]],
) -> tuple[tuple[tuple[object, tuple[str, ...]], ...], int]:
    """Literal inverse cancellation with no same-column quotienting."""

    from u3_anchor import fixed_anchor
    anchor = set(fixed_anchor().indices)
    pending: dict[object, tuple[object, tuple[str, ...]]] = {}
    canceled = 0
    for witness, owners in rows:
        key = getattr(witness, "term_key")
        inverse = _inverse_key(witness)
        _require(owners and owners == tuple(sorted(set(owners))),
                 "independent owner set is empty or noncanonical")
        if inverse in pending:
            _require(getattr(witness, "column") not in anchor,
                     "independent replay canceled a sealed anchor")
            del pending[inverse]
            canceled += 1
            continue
        _require(key not in pending,
                 "independent replay repeated an exact occurrence")
        _require(not any(existing[0] == getattr(witness, "column")
                         for existing in pending),
                 "independent replay retained unequal terms in one column")
        pending[key] = (witness, owners)
    return (tuple(sorted(pending.values(),
                         key=lambda row: getattr(row[0], "term_key"))),
            canceled)


def _macro_context(
    core: ContextCore, macros: Sequence[ExactTerminalMacro],
    root_cache: dict[str, tuple[tuple[object, tuple[str, ...]], ...]],
) -> tuple[tuple[object, tuple[str, ...]], ...]:
    if core.core_id not in root_cache:
        root_cache[core.core_id] = _root_rows(core)
    root = root_cache[core.core_id]
    selected = {row.seed_term.column: row for row in macros}
    _require(len(selected) == len(macros)
             and set(selected) <= set(core.seed_indices),
             "direct macro does not inject into distinct named seed slots")
    rows: list[tuple[object, tuple[str, ...]]] = []
    for witness, owners in root:
        macro = selected.get(getattr(witness, "column"))
        if macro is None:
            rows.append((witness, owners))
            continue
        _require(witness == macro.seed_term
                 and macro.goal_pair in core.goal_pairs,
                 "direct macro source signing or goal binding changed")
        rows.extend((endpoint, owners) for endpoint in macro.endpoint_terms)
    result, _ = _normalize(rows)
    _require(_dense_sum(row[0] for row in result)
             == _dense_sum(row[0] for row in root),
             "direct macro context changed the open tensor")
    return result


def _sequential_macro_orders(
    core: ContextCore, macros: Sequence[ExactTerminalMacro],
    root_cache: dict[str, tuple[tuple[object, tuple[str, ...]], ...]],
    *, maximum_weight: int = 32,
) -> int:
    """Replay all ordinary slot orders without treating them as authority."""

    if core.core_id not in root_cache:
        root_cache[core.core_id] = _root_rows(core)
    final = _macro_context(core, macros, root_cache)
    by_column = {row.seed_term.column: row for row in macros}
    ordered_columns = tuple(sorted(by_column))
    count = 0
    for order in permutations(ordered_columns):
        live = root_cache[core.core_id]
        peak = len(live)
        for column in order:
            macro = by_column[column]
            source_key = macro.seed_term.term_key
            by_key = {getattr(row, "term_key"): (row, owners)
                      for row, owners in live}
            _require(source_key in by_key
                     and by_key[source_key][0] == macro.seed_term,
                     "sequential macro order lost its primitive source")
            owners = by_key[source_key][1]
            rows = [value for key, value in by_key.items()
                    if key != source_key]
            rows.extend((row, owners) for row in macro.endpoint_terms)
            peak = max(peak, len(rows))
            _require(peak <= maximum_weight,
                     "sequential macro order crossed the frozen weight bound")
            live, _ = _normalize(rows)
        _require(live == final,
                 "sequential direct macros do not reach the atomic endpoint")
        count += 1
    return count


def _state_digest(
    core_id: str, rows: Sequence[tuple[object, tuple[str, ...]]],
) -> str:
    return stable_digest({
        "schema": "plan19_exact_owned_context_state_v1",
        "core": core_id,
        "terms": [[getattr(row, "term_sha256"), list(owners)]
                  for row, owners in rows],
    })


def _apply_relation(
    source: Sequence[tuple[object, tuple[str, ...]]], relation: object,
) -> tuple[tuple[tuple[object, tuple[str, ...]], ...], int,
           tuple[tuple[object, tuple[str, ...]], ...]]:
    live = {getattr(row, "term_key"): (row, owners)
            for row, owners in source}
    required_terms = tuple(getattr(relation, "required_terms"))
    required = tuple(getattr(row, "term_key") for row in required_terms)
    _require(all(key in live for key in required),
             "named exact relation lacks its complete literal source")
    _require(all(live[getattr(row, "term_key")][0] == row
                 for row in required_terms),
             "named relation required signing changed")
    assignment = tuple(sorted((key, live[key][1]) for key in required))
    inherited = tuple(sorted({owner for _, owners in assignment
                              for owner in owners}))
    remaining = [value for key, value in live.items() if key not in required]
    produced = [(row, inherited)
                for row in getattr(relation, "produced_terms")]
    result, canceled = _normalize(remaining + produced)
    _require(_dense_sum(row[0] for row in source)
             == _dense_sum(row[0] for row in result),
             "named relation changed the exact open tensor")
    return result, canceled, assignment


def _teacher_owner_assignment(
    demand: object, core: ContextCore, atlas: object, relation: object,
) -> tuple[tuple[object, tuple[str, ...]], ...]:
    """Independently bind teacher source routes to raw seed occurrences."""

    teachers = {row.application_id: row
                for row in getattr(atlas, "coupled_applications")}
    teacher = teachers.get(getattr(demand, "application_id"))
    _require(teacher is not None,
             "coupled demand names an absent frozen teacher")
    route_rows = {
        route.route_id: (terminal, route)
        for terminal in getattr(atlas, "terminals")
        for route in terminal.routes
    }
    _require(all(row in route_rows for row in teacher.source_route_ids),
             "coupled teacher source route left the terminal registry")
    selected = tuple(route_rows[row] for row in teacher.source_route_ids)
    by_state = {route.application_state_id: terminal
                for terminal, route in selected}
    _require(
        set(by_state) == set(teacher.source_state_ids)
        and {route.seed_id for _, route in selected}
        == set(teacher.source_seed_ids)
        and tuple(sorted(terminal.terminal_id for terminal, _ in selected))
        == demand.source_terminal_ids,
        "coupled source terminal IDs do not replay teacher routes",
    )
    _require(
        demand.move_id == teacher.move_id
        and teacher.move_id in relation.move_ids
        and tuple(sorted(row.term_key for row in relation.required_terms))
        == tuple(sorted(key for key, _ in teacher.required_term_owners)),
        "coupled teacher move or owner domain changed",
    )
    teacher_source = {row.term_key: row for row in teacher.source_terms}
    teacher_result = {row.term_key: row for row in teacher.result_terms}
    _require(
        all(teacher_source.get(row.term_key) == row
            for row in relation.required_terms)
        and all(teacher_result.get(row.term_key) == row
                for row in relation.produced_terms),
        "coupled teacher local literal sides changed",
    )
    assignment = []
    for key, state_id in teacher.required_term_owners:
        _require(state_id in by_state,
                 "coupled teacher owner left its source routes")
        column = by_state[state_id].seed_term.column
        _require(column in core.seed_indices,
                 "coupled teacher route seed is absent from its raw core")
        assignment.append((
            key, (f"seed:{core.seed_indices.index(column)}:{column}",),
        ))
    result = tuple(sorted(assignment))
    _require(len({owners[0] for _, owners in result}) >= 2,
             "coupled teacher lost its multi-owner coordinate binding")
    return result


@lru_cache(maxsize=1)
def _certificate_registries() -> tuple[Mapping[str, object], Mapping[str, object]]:
    from u3_plan18_terminals import compile_terminal_atlas
    atlas = compile_terminal_atlas()
    return (
        {row.terminal_id: row for row in atlas.terminals},
        {row.directed_id: row for row in atlas.directed_relations},
    )


def independent_foundation_report(
    fixture: Plan19DemandFixture | None = None,
) -> dict[str, object]:
    """Rebuild all 99 macros, 72 roots, 368 cross and 288 coupled rows."""

    _require_apoly()
    literal = (Plan19DemandFixture.from_data(fixture_data())
               if fixture is None else fixture)
    _require(type(literal) is Plan19DemandFixture,
             "independent foundation needs a strict literal fixture")

    # Import the inherited alphabet, never a Plan-19 producer report.
    from u3_plan18_terminals import compile_terminal_atlas
    atlas = compile_terminal_atlas()
    relations = {row.directed_id: row for row in atlas.directed_relations}
    macros = {row.terminal_id: row for row in literal.macros}
    cores = {row.core_id: row for row in literal.cores}

    unique_witnesses: dict[str, object] = {}
    for macro in literal.macros:
        for witness in (macro.seed_term, *macro.endpoint_terms):
            unique_witnesses[getattr(witness, "term_sha256")] = witness
        _require(_dense_sum(macro.endpoint_terms)
                 == _dense_sum((macro.seed_term,)),
                 "independent terminal macro equality failed")
        _require(macro.construction_mode == "direct_coordinate_macro",
                 "historical route metadata was promoted to macro authority")
    for witness in unique_witnesses.values():
        _expanded_witness(witness)

    root_cache: dict[str, tuple[tuple[object, tuple[str, ...]], ...]] = {}
    for core in literal.cores:
        root_cache[core.core_id] = _root_rows(core)

    cross_sources = []
    cross_results = []
    cross_cancellations = 0
    sequential_orders = 0
    for demand in literal.cross_demands:
        selected = tuple(macros[row] for row in demand.terminal_ids)
        sequential_orders += _sequential_macro_orders(
            cores[demand.core_id], selected, root_cache,
        )
        source = _macro_context(cores[demand.core_id], selected, root_cache)
        _require(tuple(row for row, _ in source) == demand.source_terms
                 and _state_digest(demand.core_id, source)
                 == demand.source_state_sha256,
                 "independent cross macro source differs from its fixture")
        relation = relations.get(demand.directed_relation_id)
        _require(relation is not None,
                 "cross demand relation is outside the inherited registry")
        result, canceled, assignment = _apply_relation(source, relation)
        cross_cancellations += canceled
        _require(assignment == demand.owner_assignment
                 and tuple(row for row, _ in result) == demand.result_terms
                 and _state_digest(demand.core_id, result)
                 == demand.result_state_sha256
                 and (len(getattr(relation, "required_terms")),
                      len(getattr(relation, "produced_terms")))
                 == demand.relation_shape,
                 "independent cross relation differs from its literal row")
        cross_sources.append(demand.source_state_sha256)
        cross_results.append(demand.result_state_sha256)

    coupled_sources = []
    coupled_results = []
    coupled_cancellations = 0
    for demand in literal.coupled_demands:
        selected = tuple(macros[row] for row in demand.source_terminal_ids)
        source = _macro_context(cores[demand.core_id], selected, root_cache)
        _require(len(source) == demand.source_weight
                 and _state_digest(demand.core_id, source)
                 == demand.source_state_sha256,
                 "independent coupled source differs from its fixture")
        relation = relations.get(demand.directed_relation_id)
        _require(relation is not None,
                 "coupled relation is outside the inherited registry")
        expected_owners = _teacher_owner_assignment(
            demand, cores[demand.core_id], atlas, relation,
        )
        result, canceled, assignment = _apply_relation(source, relation)
        coupled_cancellations += canceled
        _require(assignment == expected_owners
                 and len(result) == demand.result_weight
                 and _state_digest(demand.core_id, result)
                 == demand.result_state_sha256,
                 "independent coupled result differs from its fixture")
        coupled_sources.append(demand.source_state_sha256)
        coupled_results.append(demand.result_state_sha256)

    cross_terminals = {value for row in literal.cross_demands
                       for value in row.terminal_ids}
    missing = {value for row in literal.cross_demands
               for value in row.missing_terminal_ids}
    teacher_terminals = {value for row in literal.coupled_demands
                         for value in row.source_terminal_ids}
    payload: dict[str, object] = {
        "kind": "plan19_apoly_independent_foundation",
        "status": "passed",
        "fixture_sha256": literal.fixture_sha256,
        "macro_count": len(literal.macros),
        "context_core_count": len(literal.cores),
        "cross_demand_count": len(literal.cross_demands),
        "coupled_placement_count": len(literal.coupled_demands),
        "cross_terminal_count": len(cross_terminals),
        "cross_missing_terminal_count": len(missing),
        "teacher_terminal_count": len(teacher_terminals),
        "macro_equalities_replayed": len(literal.macros),
        "relation_equalities_replayed": (
            len(literal.cross_demands) + len(literal.coupled_demands)
        ),
        "coefficient_coordinates_replayed": 729 * (
            len(literal.macros) + len(literal.cross_demands)
            + len(literal.coupled_demands)
        ),
        "root_boundaries_replayed": len(literal.cores),
        "cross_inverse_cancellation_count": cross_cancellations,
        "coupled_inverse_cancellation_count": coupled_cancellations,
        "cross_sequential_slot_orders_replayed": sequential_orders,
        "unique_cross_source_state_count": len(set(cross_sources)),
        "unique_cross_result_state_count": len(set(cross_results)),
        "unique_coupled_source_state_count": len(set(coupled_sources)),
        "unique_coupled_result_state_count": len(set(coupled_results)),
        "cross_ordering_sha256": stable_digest([
            row.demand_id for row in literal.cross_demands
        ]),
        "cross_payload_sha256": stable_digest([
            row.to_data() for row in literal.cross_demands
        ]),
        "coupled_ordering_sha256": stable_digest([
            row.placement_id for row in literal.coupled_demands
        ]),
        "coupled_payload_sha256": stable_digest([
            row.to_data() for row in literal.coupled_demands
        ]),
        "producer_success_booleans_imported": False,
        "historical_route_authority_used": False,
    }
    _require(
        (payload["macro_count"], payload["context_core_count"],
         payload["cross_demand_count"], payload["coupled_placement_count"])
        == (99, 72, 368, 288)
        and payload["unique_cross_source_state_count"] == 368
        and payload["unique_cross_result_state_count"] == 368
        and payload["unique_coupled_source_state_count"] == 288
        and payload["unique_coupled_result_state_count"] == 288
        and sequential_orders == 368 * 6
        and cross_cancellations == coupled_cancellations == 0,
        "independent Plan-19 finite foundation counts changed",
    )
    payload["control_sha256"] = stable_digest(payload)
    return payload


@lru_cache(maxsize=65_536)
def _independent_defect(
    witnesses: Sequence[object], boundary_entries: Sequence[Sequence[int]],
) -> dict[str, object]:
    """Recompute all 729 incidence and exact fixed-locus coordinates."""

    from u3_compiler import compile_columns, raw_dictionary
    from u3_flexible_lift import FLEXIBLE_PROFILES

    records = compile_columns()
    _, _, target_mask, _ = raw_dictionary()
    incidence = [0] * 729
    flexible = [0] * 729
    nonlinear = [sp.Integer(0)] * 729
    for witness in witnesses:
        expanded = _expanded_witness(witness)
        column = getattr(witness, "column")
        record = records[column]
        _require(_factor_support_masks(getattr(witness, "factors"))
                 == record.factor_support_masks
                 and getattr(witness, "profile") == record.profile
                 and getattr(witness, "flexible")
                 == (record.profile in FLEXIBLE_PROFILES)
                 and set(expanded) == set(record.box_cells),
                 "independent defect input changed its dictionary support")
        for cell in record.box_cells:
            incidence[cell] += 1
            if getattr(witness, "flexible"):
                flexible[cell] += 1
        if not getattr(witness, "flexible"):
            for cell, value in expanded.items():
                nonlinear[cell] += value
    residual = tuple(sp.Integer((target_mask >> cell) & 1) - nonlinear[cell]
                     for cell in range(729))
    v = tuple(cell for cell in range(729)
              if (((target_mask >> cell) & 1) and incidence[cell] == 0)
              or (not ((target_mask >> cell) & 1) and incidence[cell] == 1))
    boundary = tuple((int(cell), int(value))
                     for cell, value in boundary_entries)
    private = tuple(cell for cell, value in boundary
                    if value and incidence[cell] == 1)
    u0 = tuple(cell for cell in range(729)
               if flexible[cell] == 0 and residual[cell] != 0)
    u1 = tuple(cell for cell in range(729)
               if flexible[cell] == 1 and residual[cell] == 0)
    input_binding = stable_digest({
        "schema": "plan18_defect_input_v1",
        "terms": [getattr(row, "term_sha256") for row in witnesses],
        "boundary": [list(row) for row in boundary],
    })
    trace_sha256 = stable_digest({
        "schema": "plan19_compact_defect_trace_v1",
        "incidence": incidence,
        "flexible": flexible,
        "nonlinear": [[int(value.p), int(value.q)]
                      for value in map(sp.Rational, residual)],
        "input_binding": input_binding,
    })
    return {
        "v_cells": v, "u_c_cells": private, "u0_cells": u0,
        "u1_cells": u1, "incidence_multiplicities": tuple(incidence),
        "flexible_multiplicities": tuple(flexible),
        "nonlinear_residuals": tuple(residual),
        "input_binding": input_binding, "trace_sha256": trace_sha256,
    }


def independent_coordinate_state_report(
    state: object, core: ContextCore,
) -> dict[str, object]:
    """Replay a producer coordinate certificate from its literal root."""

    _require_apoly()
    _require(getattr(state, "core_id", None) == core.core_id,
             "coordinate state is bound to the wrong compact core")
    live = _root_rows(core)
    peak = 23
    relation_depth = 0
    equality_count = 0
    terminals, relations = _certificate_registries()
    for step in tuple(getattr(state, "steps")):
        consumed = tuple(getattr(step, "consumed_terms"))
        produced = tuple(getattr(step, "produced_terms"))
        operation_ids = tuple(getattr(step, "operation_ids"))
        if getattr(step, "step_kind") == "direct_terminal_macro":
            bindings = tuple(getattr(step, "terminal_bindings"))
            _require(operation_ids == tuple(sorted(
                getattr(row, "terminal_id") for row in bindings
            )), "independent terminal operation IDs changed")
            for binding in bindings:
                terminal = terminals.get(getattr(binding, "terminal_id"))
                _require(
                    terminal is not None
                    and getattr(binding, "seed_id") == terminal.seed_id
                    and getattr(binding, "source_term") == terminal.seed_term
                    and getattr(binding, "goal_pair") == terminal.goal_pair
                    and getattr(binding, "endpoint_terms")
                    == terminal.endpoint_terms,
                    "independent certificate terminal is outside the frozen registry",
                )
        else:
            _require(len(operation_ids) == 1,
                     "independent relation step has multiple operation IDs")
            relation = relations.get(operation_ids[0])
            _require(
                relation is not None
                and consumed == relation.required_terms
                and produced == relation.produced_terms,
                "independent certificate relation is outside the frozen registry",
            )
        _require(_dense_sum(consumed) == _dense_sum(produced),
                 "independent certificate step is not an exact equality")
        by_key = {getattr(row, "term_key"): (row, owners)
                  for row, owners in live}
        consumed_keys = tuple(getattr(row, "term_key") for row in consumed)
        _require(all(key in by_key for key in consumed_keys)
                 and all(by_key[getattr(row, "term_key")][0] == row
                         for row in consumed),
                 "independent certificate consumes an absent signed term")
        assignment = tuple((key, by_key[key][1]) for key in consumed_keys)
        _require(assignment == tuple(getattr(step, "owner_assignment")),
                 "independent certificate owner assignment changed")
        remaining = [value for key, value in by_key.items()
                     if key not in set(consumed_keys)]
        produced_owners = dict(getattr(step, "produced_owner_assignment"))
        inserted = [(row, produced_owners[getattr(row, "term_key")])
                    for row in produced]
        _require(len(remaining) + len(inserted)
                 == getattr(step, "pre_normalization_weight"),
                 "independent certificate pre-weight changed")
        live, canceled = _normalize(remaining + inserted)
        _require(canceled == len(getattr(step, "canceled_pairs"))
                 and len(live) == getattr(step, "result_weight"),
                 "independent certificate cancellation ledger changed")
        peak = max(peak, getattr(step, "pre_normalization_weight"))
        _require(peak == getattr(step, "path_peak_weight"),
                 "independent certificate path peak changed")
        relation_depth += getattr(step, "step_kind") == "exact_relation"
        equality_count += 1
    state_rows = tuple((getattr(row, "witness"), tuple(getattr(row, "owners")))
                       for row in getattr(state, "terms"))
    _require(live == state_rows
             and peak == getattr(state, "peak_weight")
             and relation_depth == getattr(state, "relation_depth"),
             "independent certificate endpoint/depth differs from producer")
    tensor_boundary = tuple(a - b for a, b in zip(
        _dense_sum(row[0] for row in live), _target_dense(),
    ))
    _require(tensor_boundary == _sparse_dense(core.boundary_entries),
             "independent certificate changed its open boundary")
    defect = _independent_defect(
        tuple(row[0] for row in live), core.boundary_entries,
    )
    compact = getattr(state, "defect")
    _require(tuple(getattr(compact, "v_cells")) == defect["v_cells"]
             and tuple(getattr(compact, "u_c_cells")) == defect["u_c_cells"]
             and tuple(getattr(compact, "u0_cells")) == defect["u0_cells"]
             and tuple(getattr(compact, "u1_cells")) == defect["u1_cells"]
             and getattr(compact, "input_binding") == defect["input_binding"]
             and getattr(compact, "trace_sha256") == defect["trace_sha256"],
             "producer compact defect differs from independent 729-cell trace")
    payload: dict[str, object] = {
        "kind": "plan19_apoly_independent_coordinate_state",
        "status": "passed",
        "core_id": core.core_id,
        "future_id": getattr(state, "future_id"),
        "weight": len(live),
        "relation_depth": relation_depth,
        "path_peak_weight": peak,
        "step_equalities_replayed": equality_count,
        "coefficient_coordinates_replayed": 729 * (equality_count + 1),
        "v_count": len(defect["v_cells"]),
        "u0_count": len(defect["u0_cells"]),
        "u1_count": len(defect["u1_cells"]),
        "full_trace_reconstructed": True,
        "producer_success_boolean_imported": False,
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def _object_rows(value: object, *names: str) -> tuple[object, ...]:
    for name in names:
        rows = (value.get(name) if isinstance(value, Mapping)
                else getattr(value, name, None))
        if rows is not None:
            return tuple(rows)
    return ()


def _transform_witness(witness: object, element: object) -> object:
    """Act on factors through the inherited exact symmetry representation."""

    from exact_linalg import Z
    from tensor_scheme import MatrixFormat, RankOneTerm
    from u3_plan14_atoms import ExactPresentationTerm
    from u3_plan17_orbits import transform_exact_term

    exact = ExactPresentationTerm.from_factors(
        1, getattr(witness, "column"), getattr(witness, "factors"),
    )
    image = transform_exact_term(exact, element)
    factors = (
        tuple(image.presentation_sign * value for value in image.factors[0]),
        image.factors[1], image.factors[2],
    )
    return _witness_from_rank_one(
        image.column_index,
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), factors),
    )


def _factor_action_key(witness: object) -> object:
    from u3_plan14_atoms import ExactPresentationTerm
    return ExactPresentationTerm.from_factors(
        1, getattr(witness, "column"), getattr(witness, "factors"),
    ).canonical_key


def _transform_owner(
    owner: str, element: object, old_seeds: tuple[int, ...],
    new_seeds: tuple[int, ...],
) -> str:
    fields = owner.split(":")
    if len(fields) == 2 and fields[0] in {"anchor", "fringe"}:
        return f"{fields[0]}:{element.column_image(int(fields[1]))}"
    _require(len(fields) == 3 and fields[0] == "seed",
             "independent transport encountered an unknown owner label")
    slot, column = int(fields[1]), int(fields[2])
    _require(0 <= slot < 3 and old_seeds[slot] == column,
             "independent transport seed owner changed its old slot")
    new_column = element.column_image(column)
    _require(new_column in new_seeds,
             "independent transport seed owner left the root orbit")
    return f"seed:{new_seeds.index(new_column)}:{new_column}"


def independent_raw_report(
    representative_states: Iterable[object], raw_states: Iterable[object],
    fixture: Plan19DemandFixture | None = None,
    *, expected_teacher_labels: Mapping[
        tuple[str, str], tuple[str, ...]
    ] | None = None,
) -> dict[str, object]:
    """Check that one common ``H_root`` action transports whole certificates."""

    _require_apoly()
    literal = (Plan19DemandFixture.from_data(fixture_data())
               if fixture is None else fixture)
    cores = {row.core_id: row for row in literal.cores}
    representatives = tuple(representative_states)
    raw = tuple(raw_states)
    _require(representatives and raw,
             "raw replay needs literal representative and image states")
    from u3_plan17_orbits import derive_root_stabilizer, symmetry_id
    actions = {symmetry_id(row): row for row in derive_root_stabilizer()}
    _require(len(actions) == 6, "independent H_root no longer has six elements")

    def action_key(state: object) -> tuple[object, ...]:
        return (
            state.core_id,
            tuple((row.term_key, _factor_action_key(row.witness), row.owners)
                  for row in state.terms),
        )
    raw_by_action_key = {action_key(row): row for row in raw}
    _require(len(raw_by_action_key) == len(raw),
             "raw replay input repeats a gauge-canonical whole context")
    if expected_teacher_labels is not None:
        actual_labels = {
            (getattr(row, "core_id"), getattr(row, "future_id")):
            tuple(getattr(row, "teacher_ids", ())) for row in raw
        }
        _require(actual_labels == dict(expected_teacher_labels),
                 "raw whole-context teacher labels do not resolve")
    image_pairs = 0
    for state in raw:
        independent_coordinate_state_report(state, cores[getattr(state, "core_id")])
    for source in representatives:
        for action_id, element in sorted(actions.items()):
            old_seeds = tuple(getattr(source, "root_seed_columns"))
            new_seeds = tuple(sorted(element.column_image(row)
                                     for row in old_seeds))
            expected_core = next((core for core in literal.cores
                                  if core.lane == getattr(source, "lane")
                                  and core.seed_indices == new_seeds), None)
            _require(expected_core is not None,
                     "whole-context image left the frozen raw-core family")
            expected_terms = []
            for tagged in getattr(source, "terms"):
                witness = _transform_witness(getattr(tagged, "witness"), element)
                owners = tuple(sorted(_transform_owner(
                    owner, element, old_seeds, new_seeds,
                ) for owner in getattr(tagged, "owners")))
                expected_terms.append((witness, owners))
            expected_terms = sorted(expected_terms,
                                    key=lambda row: getattr(row[0], "term_key"))
            expected_key = (
                expected_core.core_id,
                tuple((row.term_key, _factor_action_key(row), owners)
                      for row, owners in expected_terms),
            )
            image = raw_by_action_key.get(expected_key)
            _require(image is not None,
                     "raw population omitted a whole-certificate H_root image")
            permutation = element.cell_permutation()
            expected_boundary = tuple(sorted(
                (permutation[cell], value)
                for cell, value in source.boundary_entries
            ))
            actual = tuple((getattr(row.witness, "term_key"),
                            _factor_action_key(row.witness), row.owners)
                           for row in getattr(image, "terms"))
            expected = tuple((getattr(row, "term_key"),
                              _factor_action_key(row), owners)
                             for row, owners in expected_terms)
            _require(actual == expected
                     and image.boundary_entries == expected_boundary
                     and (not getattr(image, "action_ids", ())
                          or action_id in getattr(image, "action_ids")),
                     "raw whole-certificate factors, owners, or action changed")
            image_pairs += 1
    payload: dict[str, object] = {
        "kind": "plan19_apoly_independent_raw_replay",
        "status": "passed",
        "representative_state_count": len(representatives),
        "raw_state_count": len(raw),
        "h_root_action_count": len(actions),
        "representative_action_pairs_replayed": image_pairs,
        "whole_factor_owner_boundary_action_checked": True,
        "teacher_label_mapping_checked": expected_teacher_labels is not None,
        "producer_transport_success_boolean_imported": False,
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def independent_context_report(
    context_campaign: object, fixture: Plan19DemandFixture | None = None,
) -> dict[str, object]:
    """Check every retained representative cross/coupled context witness."""

    _require_apoly()
    literal = (Plan19DemandFixture.from_data(fixture_data())
               if fixture is None else fixture)
    cores = {row.core_id: row for row in literal.cores}
    cross = _object_rows(context_campaign, "cross_states", "cross_results")
    coupled = _object_rows(context_campaign, "coupled_states",
                           "coupled_results")
    cross_images = _object_rows(context_campaign, "cross_images")
    coupled_representatives = _object_rows(
        context_campaign, "coupled_representatives",
    )
    coupled_images = _object_rows(
        context_campaign, "coupled_saturation_images",
    )
    raw_rows = _object_rows(
        context_campaign, "raw_entrances", "raw_states", "raw_images",
    )
    # Campaign rows may retain a typed state under ``state`` or ``result``.
    unwrap = lambda row: (getattr(row, "state", None)
                          or getattr(row, "result", None) or row)
    cross_states = tuple(unwrap(row) for row in cross)
    coupled_states = tuple(unwrap(row) for row in coupled)
    reports = tuple(independent_coordinate_state_report(
        state, cores[getattr(state, "core_id")],
    ) for state in cross_states + coupled_states)
    cross_ids = {value for state in cross_states
                 for value in getattr(state, "demand_ids", ())}
    coupled_keys = {(getattr(state, "core_id"), value)
                    for state in coupled_states
                    for value in getattr(state, "teacher_ids", ())}
    expected_coupled = {(row.core_id, row.application_id)
                        for row in literal.coupled_demands}
    _require(cross_ids == {row.demand_id for row in literal.cross_demands}
             and coupled_keys == expected_coupled,
             "context campaign omitted or duplicated a demanded interaction")
    raw_control = None
    if cross_images or coupled_images or raw_rows:
        _require(
            len(cross_images) == 2_208
            and len(coupled_representatives) == 48
            and len(coupled_images) == 288
            and len(raw_rows) == 2_208,
            "context campaign raw orbit population changed",
        )
        cross_raw = independent_raw_report(
            cross_states, tuple(unwrap(row) for row in cross_images), literal,
        )
        expected_teacher_labels = {
            (getattr(row, "core_id"), getattr(row, "future_id")):
            tuple(getattr(row, "teacher_ids"))
            for row in coupled_states
        }
        saturated_teacher_labels = {
            (getattr(unwrap(row), "core_id"),
             getattr(unwrap(row), "future_id")):
            tuple(getattr(unwrap(row), "teacher_ids"))
            for row in coupled_images
        }
        _require(saturated_teacher_labels == expected_teacher_labels,
                 "coupled H_root image teacher labels do not resolve against raw rows")
        coupled_raw = independent_raw_report(
            tuple(unwrap(row) for row in coupled_representatives),
            tuple(unwrap(row) for row in coupled_images), literal,
            expected_teacher_labels=expected_teacher_labels,
        )
        raw_futures = {getattr(unwrap(row), "future_id") for row in raw_rows}
        expected_raw = {
            getattr(unwrap(row), "future_id") for row in cross_images
        } | {getattr(row, "future_id") for row in coupled_states}
        cross_image_futures = {
            getattr(unwrap(row), "future_id") for row in cross_images
        }
        coupled_state_futures = {
            getattr(row, "future_id") for row in coupled_states
        }
        _require(raw_futures == expected_raw and len(raw_futures) == 2_208,
                 "canonical raw entrance union differs from orbit witnesses")
        _require(coupled_state_futures <= cross_image_futures,
                 "coupled raw futures are not contained in cross images")
        raw_control = {
            "cross": cross_raw, "coupled": coupled_raw,
            "canonical_raw_entrance_count": len(raw_futures),
            "coupled_futures_are_cross_image_subset": True,
            "coupled_teacher_label_mapping_checked": True,
        }
        raw_control["control_sha256"] = stable_digest(raw_control)
    campaign_payload = {
        "schema": "plan19_context_campaign_v1",
        "cross": [row.state_id for row in cross_states],
        "cross_images": [[row.core_id, row.future_id,
                          list(row.demand_ids), list(row.action_ids)]
                         for row in cross_images],
        "coupled": [row.state_id for row in coupled_states],
        "coupled_representatives": [row.state_id
                                    for row in coupled_representatives],
        "coupled_saturation": [[row.core_id, row.future_id,
                                list(row.teacher_ids), list(row.action_ids)]
                               for row in coupled_images],
        "raw_entrances": [row.future_id for row in raw_rows],
        "cross_dispositions": [list(row) for row in getattr(
            context_campaign, "cross_dispositions", (),
        )],
        "coupled_dispositions": [list(row) for row in getattr(
            context_campaign, "coupled_dispositions", (),
        )],
        "transport_dispositions": [list(row) for row in getattr(
            context_campaign, "transport_dispositions", (),
        )],
    }
    campaign_digest = getattr(context_campaign, "campaign_sha256", None)
    _require(campaign_digest == stable_digest(campaign_payload),
             "context campaign digest does not bind its literal witnesses")
    payload: dict[str, object] = {
        "kind": "plan19_apoly_independent_context_campaign",
        "status": "passed",
        "cross_state_count": len(cross_states),
        "coupled_state_count": len(coupled_states),
        "cross_demand_coverage_count": len(cross_ids),
        "coupled_placement_coverage_count": len(coupled_keys),
        "unique_future_state_count": len({getattr(row, "future_id")
                                           for row in cross_states
                                           + coupled_states}),
        "cross_image_count": len(cross_images),
        "coupled_representative_count": len(coupled_representatives),
        "coupled_saturation_image_count": len(coupled_images),
        "raw_entrance_count": len(raw_rows),
        "context_campaign_sha256": campaign_digest,
        "full_729_state_reports_replayed": len(reports),
        "state_control_sha256": stable_digest(list(reports)),
        "raw_replay": raw_control,
        "producer_completion_boolean_imported": False,
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def independent_coefficient_report(
    coefficient_campaign: object, *, requests: Iterable[object] = (),
    handoffs: Iterable[object] = (),
) -> dict[str, object]:
    """Delegate exact coefficient witness expansion to the Plan-18 control."""

    _require_apoly()
    from plan18_apoly_check import coefficient_independent_report
    request_rows = tuple(requests)
    handoff_rows = tuple(handoffs)
    dispositions = tuple(getattr(coefficient_campaign, "dispositions", ()))
    discoveries = tuple(row.discovery for row in request_rows)
    report = coefficient_independent_report(
        discoveries, requests=request_rows, dispositions=dispositions,
        nonlinear_handoffs=handoff_rows,
        campaigns=((coefficient_campaign,) if coefficient_campaign is not None
                   else ()),
    )
    payload: dict[str, object] = {
        "kind": "plan19_apoly_independent_coefficient",
        "status": "passed",
        "request_count": len(request_rows),
        "disposition_count": len(dispositions),
        "handoff_count": len(handoff_rows),
        "plan18_exact_control": report,
        "producer_success_booleans_imported": False,
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def _state_id(state: object) -> str:
    value = getattr(state, "state_id")
    _require(type(value) is str and len(value) == 64
             and value == stable_digest(state.to_data()),
             "search certificate state ID is not its literal payload digest")
    return value


def _defect_bucket(state: object) -> tuple[int, int, int]:
    defect = getattr(state, "defect")
    return tuple(len(tuple(getattr(defect, name)))
                 for name in ("v_cells", "u0_cells", "u1_cells"))  # type: ignore[return-value]


def _retained_data(row: Mapping[str, object]) -> dict[str, object]:
    state = row["state"]
    return {
        "future_id": getattr(state, "future_id"),
        "canonical_state_id": _state_id(state),
        "minimum_depth": row["minimum_depth"],
        "entrance_ids": sorted(row["entrance_ids"]),
        "interaction_kinds": sorted(row["interaction_kinds"]),
        "lift_tiers": sorted(row["lift_tiers"]),
        "action_ids": sorted(row["action_ids"]),
        "provenance_ids": sorted(row["provenance_ids"]),
        "producer_proposal_ids": sorted(row["producer_proposal_ids"]),
        "core_id": getattr(state, "core_id"),
        "weight": len(getattr(state, "terms")),
        "peak_weight": getattr(state, "peak_weight"),
        "defect": list(_defect_bucket(state)),
    }


def _merge_control(
    left: Mapping[str, object], right: Mapping[str, object],
) -> dict[str, object]:
    _require(
        getattr(left["state"], "future_id")
        == getattr(right["state"], "future_id")
        and getattr(left["state"], "future_key")
        == getattr(right["state"], "future_key"),
             "independent search merged continuation-distinct states")
    left_state = left["state"]
    right_state = right["state"]
    base = min((left_state, right_state), key=lambda state: (
        getattr(state, "relation_depth"), getattr(state, "peak_weight"),
        _state_id(state),
    ))
    # The producer's canonical certificate merges only these reporting
    # annotations when two derivations have the same algebraic future.  They
    # are excluded from future identity but included in ``state_id``; mirror
    # that explicit value operation so the independent retained witness binds
    # the same canonical certificate without importing the producer merge.
    merged_state = replace(
        base,
        demand_ids=tuple(sorted(
            set(getattr(left_state, "demand_ids"))
            | set(getattr(right_state, "demand_ids"))
        )),
        teacher_ids=tuple(sorted(
            set(getattr(left_state, "teacher_ids"))
            | set(getattr(right_state, "teacher_ids"))
        )),
        interaction_kinds=tuple(sorted(
            set(getattr(left_state, "interaction_kinds"))
            | set(getattr(right_state, "interaction_kinds"))
        )),
        action_ids=tuple(sorted(
            set(getattr(left_state, "action_ids"))
            | set(getattr(right_state, "action_ids"))
        )),
    )
    return {
        "state": merged_state,
        "minimum_depth": min(int(left["minimum_depth"]),
                             int(right["minimum_depth"])),
        **{name: set(left[name]) | set(right[name]) for name in (
            "entrance_ids", "interaction_kinds", "lift_tiers", "action_ids",
            "provenance_ids", "producer_proposal_ids",
        )},
    }


_ANNOTATION_FIELDS = (
    "entrance_ids", "interaction_kinds", "lift_tiers", "action_ids",
    "provenance_ids", "producer_proposal_ids",
)


def _annotation_key_control(row: Mapping[str, object]) -> tuple[object, ...]:
    return tuple(tuple(sorted(row[name])) for name in _ANNOTATION_FIELDS)


def _inherit_control(
    target: Mapping[str, object], source: Mapping[str, object],
) -> dict[str, object]:
    """Copy only derivation annotations across one accepted future edge."""

    return {
        "state": target["state"],
        "minimum_depth": target["minimum_depth"],
        **{name: set(target[name]) | set(source[name])
           for name in _ANNOTATION_FIELDS},
    }


def _propagate_ancestry_control(
    states: dict[str, dict[str, object]],
    adjacency: Mapping[str, set[str]], start_future_id: str,
) -> None:
    """Independently close annotations through known exact future edges."""

    queue = deque((start_future_id,))
    pending = {start_future_id}
    while queue:
        source_id = queue.popleft()
        pending.discard(source_id)
        source = states[source_id]
        for target_id in sorted(adjacency.get(source_id, set())):
            target = states[target_id]
            updated = _inherit_control(target, source)
            if _annotation_key_control(updated) == _annotation_key_control(target):
                continue
            states[target_id] = updated
            if target_id not in pending:
                queue.append(target_id)
                pending.add(target_id)


def _initial_control(entrances: Sequence[object]) -> dict[str, dict[str, object]]:
    states: dict[str, dict[str, object]] = {}
    for entrance in sorted(entrances, key=lambda row: row.entrance_id):
        state = entrance.state
        row: dict[str, object] = {
            "state": state, "minimum_depth": 1,
            "entrance_ids": {entrance.entrance_id},
            "interaction_kinds": set(entrance.interaction_kinds),
            "lift_tiers": set(entrance.lift_tiers),
            "action_ids": set(entrance.action_ids),
            "provenance_ids": set(entrance.provenance_ids),
            "producer_proposal_ids": set(),
        }
        future = getattr(state, "future_id")
        states[future] = (row if future not in states else
                          _merge_control(states[future], row))
    return states


def _retained_digest_control(rows: Iterable[Mapping[str, object]]) -> str:
    return stable_digest([
        _retained_data(row) for row in sorted(
            rows, key=lambda value: getattr(value["state"], "future_id"),
        )
    ])


def _term_key_data(key: object) -> list[object]:
    return [key[0], [list(row) for row in key[1]]]  # type: ignore[index]


def _proposal_order_control(
    frontier: Sequence[Mapping[str, object]], relations: Sequence[object],
    source_depth: int,
) -> tuple[tuple[dict[str, object], ...],
           dict[str, tuple[Mapping[str, object], object]]]:
    by_term: dict[object, list[object]] = defaultdict(list)
    for relation in relations:
        for witness in relation.required_terms:
            by_term[witness.term_key].append(relation)
    buckets: dict[tuple[object, ...], list[dict[str, object]]] = defaultdict(list)
    bindings: dict[str, tuple[Mapping[str, object], object]] = {}
    for retained in frontier:
        state = retained["state"]
        live = {row.term_key: row for row in state.terms}
        candidates = {relation.directed_id: relation
                      for key in live for relation in by_term.get(key, ())}
        for relation in sorted(candidates.values(),
                               key=lambda row: row.directed_id):
            required = tuple(row.term_key for row in relation.required_terms)
            matched = tuple(sorted(
                (key, tuple(live[key].owners))
                for key in required if key in live
            ))
            source_class = "full" if len(matched) == len(required) else "partial"
            identity = {
                "schema": "plan19_affected_relation_proposal_v1",
                "source_future": state.future_id,
                "raw_core": state.core_id,
                "source_depth": source_depth,
                "result_depth": source_depth + 1,
                "relation": relation.directed_id,
                "matched_owners": [[_term_key_data(key), list(owners)]
                                   for key, owners in matched],
                "required_count": len(required),
                "source_class": source_class,
            }
            proposal_id = stable_digest(identity)
            proposal = {
                "kind": "plan19_affected_relation_proposal", **identity,
                # Literal certificate annotation, excluded from the semantic ID.
                "source_state_id": _state_id(state),
                "lift_tier": min(retained["lift_tiers"]),
                "interaction_kinds": sorted(retained["interaction_kinds"]),
                "defect_bucket": list(_defect_bucket(state)),
                "source_weight": len(state.terms),
                "proposal_id": proposal_id,
            }
            bindings[proposal_id] = (retained, relation)
            bucket = (
                proposal["lift_tier"], tuple(proposal["interaction_kinds"]),
                state.core_id, source_depth,
                tuple(proposal["defect_bucket"]), proposal["source_weight"],
            )
            buckets[bucket].append(proposal)
    queues = {key: deque(sorted(rows, key=lambda row: row["proposal_id"]))
              for key, rows in sorted(buckets.items()) if rows}
    order = []
    while queues:
        for key in tuple(queues):
            order.append(queues[key].popleft())
            if not queues[key]:
                del queues[key]
    _require(len({row["proposal_id"] for row in order}) == len(order),
             "independent fair schedule merged literal proposals")
    return tuple(order), bindings


def _predict_and_construct(
    parent: object, relation: object, proposal: Mapping[str, object],
    maximum_weight: int, core: ContextCore,
) -> tuple[object | None, str, int]:
    """Independently predict algebra, then obtain and check a typed witness."""

    source = tuple((row.witness, row.owners) for row in parent.terms)
    required = tuple(row.term_key for row in relation.required_terms)
    live = {row.term_key: (row.witness, row.owners) for row in parent.terms}
    _require(all(key in live for key in required),
             "full indexed proposal lacks its source during control replay")
    remaining = [value for key, value in live.items() if key not in required]
    inherited = tuple(sorted({owner for key in required
                              for owner in live[key][1]}))
    rows = remaining + [(row, inherited) for row in relation.produced_terms]
    pre_weight = len(rows)
    predicted_reason = "applied"
    expected = None
    cancellations = 0
    if max(parent.peak_weight, pre_weight) > maximum_weight:
        predicted_reason = "positive_expansion_frontier"
    else:
        try:
            expected, cancellations = _normalize(rows)
        except Plan19ApolyCheckError as exc:
            message = str(exc)
            predicted_reason = (
                "exact exchange attempted to cancel a sealed anchor term"
                if "sealed anchor" in message else
                "live exact term is repeated"
                if "repeated an exact occurrence" in message else
                "remaining support column is repeated"
            )
    from u3_plan19_context import apply_named_relation
    result, reason = apply_named_relation(
        parent, relation,
        expected_required_owners=dict(proposal["matched_owners_control"]),
        interaction_kind="descendant",
        interaction_id=proposal["proposal_id"], maximum_weight=maximum_weight,
    )
    _require(reason == predicted_reason,
             "producer relation disposition differs from independent algebra")
    if expected is None:
        _require(result is None,
                 "independently rejected relation returned a result witness")
        return None, reason, 0
    _require(result is not None,
             "independently accepted relation omitted its result witness")
    actual = tuple((row.witness, row.owners) for row in result.terms)
    _require(actual == expected,
             "accepted result differs from independent signed normalization")
    independent_coordinate_state_report(result, core)
    return result, reason, cancellations


def _entrance_source_signature_control(
    state: object, core: ContextCore,
) -> tuple[tuple[int, int, int, int] | None, int]:
    steps = tuple(state.steps)
    if not steps:
        return None, 0
    step = steps[-1]
    cancellations = len(step.canceled_pairs)
    if step.step_kind != "exact_relation" or cancellations:
        return None, cancellations
    produced_keys = {row.term_key for row in step.produced_terms}
    live = tuple(row.witness for row in state.terms)
    if not produced_keys <= {row.term_key for row in live}:
        return None, cancellations
    source = tuple(sorted(
        tuple(row for row in live if row.term_key not in produced_keys)
        + tuple(step.consumed_terms), key=lambda row: row.term_key,
    ))
    if (len({row.term_key for row in source}) != len(source)
            or len({row.column for row in source}) != len(source)):
        return None, cancellations
    defect = _independent_defect(source, core.boundary_entries)
    return ((len(defect["v_cells"]), len(defect["u0_cells"]),
             len(defect["u1_cells"]), len(source)), cancellations)


def _hook_witness_data(witness: object) -> dict[str, object]:
    method = getattr(witness, "to_data", None)
    if callable(method):
        return method()
    return {"term_key": _term_key_data(getattr(witness, "term_key"))}


def _exact_state_hook_control(state: object) -> dict[str, object]:
    rows = tuple((row.witness, tuple(row.owners)) for row in state.terms)
    signature = _defect_bucket(state) + (len(rows),)
    payload: dict[str, object] = {
        "schema": "plan19_exact_improvement_state_hook_v1",
        "core_id": state.core_id,
        "lane": str(getattr(state, "lane", "synthetic")),
        "boundary_entries": [list(row) for row in
                             tuple(getattr(state, "boundary_entries", ()))],
        "term_rows": [[_hook_witness_data(witness), list(owners)]
                      for witness, owners in rows],
        "defect_signature": list(signature),
        "relation_depth": state.relation_depth,
        "peak_weight": state.peak_weight,
        "certificate_state_id": _state_id(state),
    }
    return {**payload, "hook_id": stable_digest(payload)}


def _entrance_source_hook_control(
    state: object, signature: tuple[int, int, int, int] | None,
) -> dict[str, object] | None:
    """Undo one uncancelled entrance step and bind its literal owner rows."""

    steps = tuple(state.steps)
    if (not steps or getattr(steps[-1], "step_kind", None) != "exact_relation"
            or tuple(getattr(steps[-1], "canceled_pairs", ()))):
        return None
    step = steps[-1]
    produced = {row.term_key for row in step.produced_terms}
    live = tuple(state.terms)
    if not produced <= {row.term_key for row in live}:
        return None
    rows = [(row.witness, tuple(row.owners))
            for row in live if row.term_key not in produced]
    owner_map = dict(step.owner_assignment)
    for witness in step.consumed_terms:
        if witness.term_key not in owner_map:
            return None
        rows.append((witness, tuple(owner_map[witness.term_key])))
    rows_tuple = tuple(sorted(rows, key=lambda row: row[0].term_key))
    if (signature is None
            or len({row.term_key for row, _ in rows_tuple}) != len(rows_tuple)):
        return None
    source_peak = max(
        23, len(rows_tuple),
        *(int(getattr(row, "path_peak_weight", 0)) for row in steps[:-1]),
    )
    payload: dict[str, object] = {
        "schema": "plan19_exact_improvement_state_hook_v1",
        "core_id": state.core_id,
        "lane": str(getattr(state, "lane", "synthetic")),
        "boundary_entries": [list(row) for row in
                             tuple(getattr(state, "boundary_entries", ()))],
        "term_rows": [[_hook_witness_data(witness), list(owners)]
                      for witness, owners in rows_tuple],
        "defect_signature": list(signature),
        "relation_depth": max(0, state.relation_depth - 1),
        "peak_weight": source_peak,
        # This identifies the certificate from which the source was undone.
        "certificate_state_id": _state_id(state),
    }
    return {**payload, "hook_id": stable_digest(payload)}


def _improvement_witness_control(
    stage: str, classification: str, operation_id: str,
    source: Mapping[str, object], result: Mapping[str, object],
    cancellation_pair_count: int,
) -> dict[str, object]:
    _require(tuple(result["defect_signature"])
             < tuple(source["defect_signature"]),
             "independent improvement hook is not a strict improvement")
    payload: dict[str, object] = {
        "schema": "plan19_strict_improvement_witness_v1",
        "stage": stage, "classification": classification,
        "operation_id": operation_id,
        "source": dict(source), "result": dict(result),
        "cancellation_pair_count": cancellation_pair_count,
    }
    return {**payload, "witness_id": stable_digest(payload)}


def _negate_entries_control(
    entries: Sequence[Sequence[int]],
) -> tuple[tuple[int, int], ...]:
    return tuple((int(cell), -int(value)) for cell, value in entries)


@lru_cache(maxsize=1)
def _companion_port_index_control(
) -> Mapping[object, tuple[object, ...]]:
    """Derive transport companions directly from the 96 signed transports."""

    from u3_plan15_signing import regenerated_junction_transports

    output: dict[object, set[object]] = defaultdict(set)
    for transport in regenerated_junction_transports():
        source = tuple(sorted(
            (row.column_index,
             (tuple(row.signed_entries) if row.presentation_sign == 1
              else _negate_entries_control(row.signed_entries)))
            for row in transport.source_terms
        ))
        target = tuple(sorted(
            (row.column_index,
             (tuple(row.signed_entries) if row.presentation_sign == 1
              else _negate_entries_control(row.signed_entries)))
            for row in transport.target_terms
        ))
        source_candidates = tuple(
            row for row in source
            if row[1] == _negate_entries_control(
                transport.junction_source_entries,
            )
        )
        target_candidates = tuple(
            row for row in target
            if row[1] == tuple(transport.junction_target_entries)
        )
        _require(len(source_candidates) == len(target_candidates) == 1,
                 "independent transport has no unique junction endpoint")
        source_port = source_candidates[0]
        companions = set(source) - {source_port}
        output[source_port].update(companions)
        output[target_candidates[0]].update(companions)
    return {key: tuple(sorted(values)) for key, values in output.items()}


def _seed_colors_control(
    assignments: Sequence[tuple[object, tuple[str, ...]]],
) -> tuple[str, ...]:
    colors = set()
    for _, owners in assignments:
        for owner in owners:
            fields = owner.split(":")
            if len(fields) == 3 and fields[0] == "seed" and fields[1].isdigit():
                colors.add(f"seed:{fields[1]}")
    return tuple(sorted(colors))


def _port_atlas_control(
    frontier: Sequence[Mapping[str, object]], relations: Sequence[object], *,
    scope: str, complete: bool,
) -> dict[str, object]:
    """Rebuild every exact full-source port incidence and aggregate type."""

    _require(scope in {"depth_one", "terminal"},
             "independent port atlas has unknown scope")
    by_term: dict[object, list[object]] = defaultdict(list)
    for relation in relations:
        for witness in relation.required_terms:
            by_term[witness.term_key].append(relation)
    use_companions = all(hasattr(row, "relation_id") for row in relations)
    companions = _companion_port_index_control() if use_companions else {}
    grouped: dict[tuple[object, ...], dict[str, object]] = {}
    incidence_ids: list[str] = []
    ordered_frontier = tuple(sorted(
        frontier, key=lambda row: row["state"].future_id,
    ))
    for retained in ordered_frontier:
        state = retained["state"]
        live = {row.term_key: row for row in state.terms}
        candidates = {relation.directed_id: relation
                      for key in live for relation in by_term.get(key, ())}
        for relation in sorted(candidates.values(),
                               key=lambda row: row.directed_id):
            required = tuple(relation.required_terms)
            required_keys = tuple(row.term_key for row in required)
            if any(key not in live for key in required_keys):
                continue
            owners = tuple(sorted(
                (key, tuple(live[key].owners)) for key in required_keys
            ))
            produced = tuple(relation.produced_terms)
            shape = (len(required), len(produced))
            direction = ("fusion" if shape[1] < shape[0]
                         else "fission" if shape[1] > shape[0]
                         else "neutral")
            family = getattr(relation, "relation_id", stable_digest({
                "synthetic_family": relation.directed_id,
            }))
            kinds = tuple(sorted(set(getattr(
                relation, "kinds", ("synthetic",),
            ))))
            move_ids = tuple(sorted(set(getattr(
                relation, "move_ids", (relation.directed_id,),
            ))))
            companion_ports = tuple(sorted({
                port for witness in produced
                for port in companions.get(witness.term_key, ())
            }))
            lane = str(getattr(state, "lane", "synthetic"))
            colors = _seed_colors_control(owners)
            type_key = (
                lane, colors, shape, direction, family, kinds, move_ids,
                companion_ports,
            )
            incidence_id = stable_digest({
                "schema": "plan19_exact_port_incidence_v1",
                "scope": scope, "source_future": state.future_id,
                "relation": relation.directed_id,
                "owners": [[_term_key_data(key), list(values)]
                           for key, values in owners],
            })
            incidence_ids.append(incidence_id)
            bucket = grouped.setdefault(type_key, {
                "incidences": [], "sources": set(), "directed": set(),
            })
            bucket["incidences"].append(incidence_id)
            bucket["sources"].add(state.future_id)
            bucket["directed"].add(relation.directed_id)
    _require(len(incidence_ids) == len(set(incidence_ids)),
             "independent exact port incidence identity collision")

    port_types = []
    for key, values in sorted(grouped.items(), key=lambda row: repr(row[0])):
        (lane, colors, shape, direction, family, kinds, move_ids,
         companion_ports) = key
        incidences = tuple(sorted(values["incidences"]))
        sources = tuple(sorted(values["sources"]))
        directed = tuple(sorted(values["directed"]))
        payload: dict[str, object] = {
            "schema": "plan19_exact_port_type_v1",
            "lane": lane, "owner_seed_colors": list(colors),
            "relation_shape": list(shape), "direction": direction,
            "relation_family_id": family, "relation_kinds": list(kinds),
            "relation_move_ids": list(move_ids),
            "companion_ports": [_term_key_data(row)
                                for row in companion_ports],
            "incidence_count": len(incidences),
            "source_count": len(sources),
            "incidence_sha256": stable_digest(list(incidences)),
            "first_source_future_id": sources[0],
            "first_directed_relation_id": directed[0],
        }
        port_types.append({**payload, "port_type_id": stable_digest(payload)})
    port_types.sort(key=lambda row: row["port_type_id"])
    frontier_sha = stable_digest([_retained_data(row)
                                  for row in ordered_frontier])
    sorted_incidences = sorted(incidence_ids)
    payload = {
        "schema": "plan19_exact_port_atlas_v1",
        "scope": scope, "frontier_count": len(ordered_frontier),
        "frontier_sha256": frontier_sha,
        "incidence_count": len(sorted_incidences),
        "incidence_sha256": stable_digest(sorted_incidences),
        "port_types": port_types, "complete": complete,
    }
    return {
        **payload, "atlas_sha256": stable_digest(payload),
        "incidence_ids": sorted_incidences,
    }


def independent_search_report(
    search_campaign: object, fixture: Plan19DemandFixture | None = None,
    context_campaign: object | None = None,
) -> dict[str, object]:
    """Rebuild the immutable levels, fair order, outcomes, and cursor."""

    _require_apoly()
    literal = (Plan19DemandFixture.from_data(fixture_data())
               if fixture is None else fixture)
    cores = {row.core_id: row for row in literal.cores}
    entrances = tuple(getattr(search_campaign, "entrances", ()))
    _require(entrances, "search campaign omitted its literal raw entrances")
    from u3_plan18_terminals import compile_terminal_atlas
    relations = tuple(sorted(
        compile_terminal_atlas().directed_relations,
        key=lambda row: row.directed_id,
    ))
    _require(len(relations) == search_campaign.relation_count == 516,
             "independent search relation alphabet changed")
    states = _initial_control(entrances)
    _require(len(states) <= search_campaign.maximum_states,
             "mandatory entrances exceed the retained-state cap")
    initial_frontier = tuple(sorted(
        states.values(), key=lambda row: row["state"].future_id,
    ))
    entrance_sha = stable_digest([
        row.to_data() for row in sorted(entrances,
                                        key=lambda value: value.entrance_id)
    ])
    _require(search_campaign.raw_entrance_count == len(entrances)
             and search_campaign.distinct_entrance_count == len(states)
             and search_campaign.entrance_sha256 == entrance_sha,
             "search entrance population or digest changed")

    certificate_states = {state.state_id: state for state in
                          (row.state for row in entrances)}
    if context_campaign is not None:
        for name in ("cross_images", "coupled_states"):
            for state in _object_rows(context_campaign, name):
                certificate_states[state.state_id] = state
    entrance_improvements: list[tuple[str, str]] = []
    improvement_witnesses: list[dict[str, object]] = []
    entrance_cancellation_pairs = 0
    entrance_cancellation_events = 0
    for entrance in entrances:
        result_signature = _defect_bucket(entrance.state) + (
            len(entrance.state.terms),
        )
        improving_kinds = set()
        improving_hooks: list[tuple[object, dict[str, object]]] = []
        for attribution in entrance.attributions:
            certificate = certificate_states.get(
                attribution.certificate_state_id
            )
            _require(certificate is not None,
                     "entrance attribution omitted its source certificate")
            signature, cancellations = _entrance_source_signature_control(
                certificate, cores[certificate.core_id],
            )
            _require(signature == attribution.source_signature
                     and cancellations == attribution.cancellation_pair_count,
                     "entrance attribution source signature differs independently")
            source_hook = _entrance_source_hook_control(certificate, signature)
            producer_hook = (None if attribution.source_hook is None
                             else attribution.source_hook.to_data())
            _require(source_hook == producer_hook,
                     "entrance attribution source hook differs independently")
            entrance_cancellation_pairs += cancellations
            entrance_cancellation_events += bool(cancellations)
            if signature is not None and result_signature < signature:
                improving_kinds.add(attribution.interaction_kind)
                if source_hook is not None:
                    improving_hooks.append((attribution, source_hook))
        if improving_kinds:
            classification = (
                "coupled" if improving_kinds == {"coupled"}
                else "cross" if improving_kinds == {"cross"} else "mixed"
            )
            entrance_improvements.append((entrance.entrance_id, classification))
            if improving_hooks:
                attribution, source_hook = min(
                    improving_hooks, key=lambda row: row[0].attribution_id,
                )
                improvement_witnesses.append(_improvement_witness_control(
                    "initial_interaction", classification,
                    attribution.attribution_id, source_hook,
                    _exact_state_hook_control(entrance.state),
                    attribution.cancellation_pair_count,
                ))

    attempts = 0
    summaries = []
    campaign_cursor: dict[str, object] | None = None
    accepted_state_controls = 0
    descendant_improvements: list[tuple[str, str]] = []
    descendant_witness_inputs: list[
        tuple[str, str, dict[str, object], dict[str, object], int]
    ] = []
    descendant_cancellation_events = 0
    adjacency: dict[str, set[str]] = defaultdict(set)
    for source_depth in range(1, search_campaign.maximum_depth):
        frontier = tuple(sorted(
            (row for row in states.values()
             if row["minimum_depth"] == source_depth),
            key=lambda row: (
                min(row["lift_tiers"]), tuple(sorted(row["interaction_kinds"])),
                row["state"].core_id, _defect_bucket(row["state"]),
                len(row["state"].terms), row["state"].future_id,
            ),
        ))
        frontier_sha = stable_digest([_retained_data(row) for row in frontier])
        order, bindings = _proposal_order_control(
            frontier, relations, source_depth,
        )
        ordering_sha = stable_digest([row["proposal_id"] for row in order])
        partial = sum(row["source_class"] == "partial" for row in order)
        full = len(order) - partial
        cartesian = len(frontier) * len(relations)
        absent = cartesian - len(order)
        outcome = stable_digest({
            "schema": "plan19_relation_outcome_prefix_v1",
            "source_depth": source_depth, "frontier": frontier_sha,
        })
        dispositions: Counter[str] = Counter()
        accepted = retained_new = merged_duplicate = cancellations = 0
        index = 0
        while index < len(order):
            if attempts >= search_campaign.maximum_attempts:
                campaign_cursor = {
                    "source_depth": source_depth, "next_index": index,
                    "next_proposal": order[index],
                    "frontier_sha256": frontier_sha,
                    "ordering_sha256": ordering_sha,
                    "processed_outcome_sha256": outcome,
                    "stop_reason": "attempt_cap",
                }
                break
            proposal = dict(order[index])
            parent, relation = bindings[proposal["proposal_id"]]
            result = None
            cancellation_count = 0
            if proposal["source_class"] == "partial":
                reason = "required_exact_source_partial"
            else:
                required = tuple(row.term_key for row in relation.required_terms)
                live = {row.term_key: row for row in parent["state"].terms}
                proposal["matched_owners_control"] = tuple(
                    (key, live[key].owners) for key in required
                )
                result, reason, cancellation_count = _predict_and_construct(
                    parent["state"], relation, proposal,
                    search_campaign.maximum_weight,
                    cores[parent["state"].core_id],
                )
                accepted_state_controls += result is not None
            child = None
            if result is not None:
                child = {
                    "state": result, "minimum_depth": source_depth + 1,
                    "entrance_ids": set(parent["entrance_ids"]),
                    "interaction_kinds": set(parent["interaction_kinds"]),
                    "lift_tiers": set(parent["lift_tiers"]),
                    "action_ids": (set(parent["action_ids"])
                                   | set(result.action_ids)),
                    "provenance_ids": set(parent["provenance_ids"]),
                    "producer_proposal_ids": (
                        set(parent["producer_proposal_ids"])
                        | {proposal["proposal_id"]}
                    ),
                }
            old = None if child is None else states.get(result.future_id)
            if child is not None and old is None \
                    and len(states) >= search_campaign.maximum_states:
                campaign_cursor = {
                    "source_depth": source_depth, "next_index": index,
                    "next_proposal": order[index],
                    "frontier_sha256": frontier_sha,
                    "ordering_sha256": ordering_sha,
                    "processed_outcome_sha256": outcome,
                    "stop_reason": "retained_state_cap",
                }
                break
            if child is not None:
                states[result.future_id] = (child if old is None else
                                            _merge_control(old, child))
                parent_future = parent["state"].future_id
                adjacency[parent_future].add(result.future_id)
                _propagate_ancestry_control(states, adjacency, parent_future)
                _propagate_ancestry_control(states, adjacency, result.future_id)
                accepted += 1
                retained_new += old is None
                merged_duplicate += old is not None
                cancellations += cancellation_count
                descendant_cancellation_events += bool(cancellation_count)
                if (_defect_bucket(result) + (len(result.terms),)
                        < _defect_bucket(parent["state"])
                          + (len(parent["state"].terms),)):
                    descendant_improvements.append((
                        proposal["proposal_id"], parent_future,
                    ))
                    descendant_witness_inputs.append((
                        proposal["proposal_id"], parent_future,
                        _exact_state_hook_control(parent["state"]),
                        _exact_state_hook_control(result), cancellation_count,
                    ))
                disposition = "retained" if old is None else "merged_duplicate"
            else:
                disposition = reason
            dispositions[disposition] += 1
            outcome = stable_digest({
                "schema": "plan19_relation_outcome_step_v1",
                "prefix": outcome,
                "outcome": {
                    "proposal_id": proposal["proposal_id"],
                    "disposition": disposition,
                    "result_future_id": (None if result is None
                                         else result.future_id),
                    "cancellation_pairs": cancellation_count,
                },
            })
            attempts += 1
            index += 1
        summary = {
            "source_depth": source_depth, "result_depth": source_depth + 1,
            "frontier_count": len(frontier), "frontier_sha256": frontier_sha,
            "cartesian_count": cartesian, "indexed_count": len(order),
            "all_source_absent_count": absent, "partial_count": partial,
            "full_count": full, "ordering_sha256": ordering_sha,
            "processed_count": index, "outcome_sha256": outcome,
            "accepted_count": accepted, "retained_new_count": retained_new,
            "merged_duplicate_count": merged_duplicate,
            "disposition_histogram": dict(sorted(dispositions.items())),
            "inverse_cancellation_pair_count": cancellations,
            "inverse_cancellation_amount": 2 * cancellations,
            "complete": index == len(order),
        }
        summaries.append(summary)
        if campaign_cursor is not None:
            break

    actual_summaries = [row.to_data() for row in search_campaign.depth_summaries]
    _require(summaries == actual_summaries,
             "finite level-synchronous summaries differ independently")
    _require(attempts == search_campaign.attempt_count,
             "independent cumulative search attempt count changed")
    cursor = search_campaign.cursor
    if campaign_cursor is None:
        _require(cursor is None,
                 "producer retained a cursor after independent exhaustion")
        cursor_boundary = None
    else:
        depth = int(campaign_cursor["source_depth"])
        index = int(campaign_cursor["next_index"])
        cursor_payload = {
            "schema": "plan19_affected_relation_cursor_v2",
            "convention": "inclusive_first_unvisited_zero_based",
            "stage": "affected_relation_closure",
            "source_depth": depth, "result_depth": depth + 1,
            "frontier_sha256": campaign_cursor["frontier_sha256"],
            "retained_state_sha256": _retained_digest_control(states.values()),
            "ordering_sha256": campaign_cursor["ordering_sha256"],
            "processed_outcome_sha256": (
                campaign_cursor["processed_outcome_sha256"]
            ),
            "next_index": index, "processed_count_at_depth": index,
            "cumulative_attempt_count": attempts,
            "next_proposal": campaign_cursor["next_proposal"],
            "stop_reason": campaign_cursor["stop_reason"],
            "maximum_attempts": search_campaign.maximum_attempts,
            "maximum_states": search_campaign.maximum_states,
            "maximum_weight": search_campaign.maximum_weight,
            "maximum_depth": search_campaign.maximum_depth,
            "checkpoint_state_count": len(states),
            "checkpoint_future_ids": sorted(states)[-16:],
        }
        cursor_boundary = {
            **cursor_payload, "cursor_id": stable_digest(cursor_payload),
        }
        _require(cursor is not None and cursor.to_data() == cursor_boundary,
                 "inclusive Plan-19 cursor differs from regenerated boundary")

    independent_rows = [_retained_data(row) for row in sorted(
        states.values(), key=lambda value: value["state"].future_id,
    )]
    producer_rows = [row.to_data() for row in search_campaign.retained_states]
    if independent_rows != producer_rows:
        first_index = next(
            index for index, pair in enumerate(zip(
                independent_rows, producer_rows, strict=True,
            )) if pair[0] != pair[1]
        )
        independent_row = independent_rows[first_index]
        producer_row = producer_rows[first_index]
        changed_fields = sorted(
            key for key in independent_row
            if independent_row[key] != producer_row.get(key)
        )
        raise Plan19ApolyCheckError(
            "retained algebraic states/annotations differ independently: "
            f"future={independent_row['future_id']} fields={changed_fields}"
        )
    defects = tuple(sorted(Counter(
        _defect_bucket(row["state"]) for row in states.values()
    ).items()))
    weights = tuple(sorted(Counter(
        len(row["state"].terms) for row in states.values()
    ).items()))
    peaks = tuple(sorted(Counter(
        row["state"].peak_weight for row in states.values()
    ).items()))
    _require(defects == search_campaign.defect_histogram
             and weights == search_campaign.weight_histogram
             and peaks == search_campaign.peak_weight_histogram,
             "retained defect/weight histogram differs independently")

    descendant_classified = []
    for proposal_id, source_future_id in descendant_improvements:
        kinds = tuple(sorted(states[source_future_id]["interaction_kinds"]))
        classification = (
            "coupled" if kinds == ("coupled",)
            else "cross" if kinds == ("cross",) else "mixed"
        )
        descendant_classified.append((proposal_id, classification))
    for (proposal_id, source_future_id, source_hook, result_hook,
         cancellation_count) in descendant_witness_inputs:
        kinds = tuple(sorted(states[source_future_id]["interaction_kinds"]))
        classification = (
            "coupled" if kinds == ("coupled",)
            else "cross" if kinds == ("cross",) else "mixed"
        )
        improvement_witnesses.append(_improvement_witness_control(
            "descendant", classification, proposal_id, source_hook,
            result_hook, cancellation_count,
        ))
    improvements = entrance_improvements + descendant_classified
    classifications = Counter(kind for _, kind in improvements)
    descendant_pairs = sum(
        row["inverse_cancellation_pair_count"] for row in summaries
    )
    _require(
        search_campaign.strict_improvement_count
        == len({row[0] for row in improvements})
        and search_campaign.initial_interaction_improvement_count
        == len({row[0] for row in entrance_improvements})
        and search_campaign.descendant_strict_improvement_count
        == len({row[0] for row in descendant_classified})
        and search_campaign.coupled_strict_improvement_count
        == classifications["coupled"]
        and search_campaign.cross_strict_improvement_count
        == classifications["cross"]
        and search_campaign.mixed_strict_improvement_count
        == classifications["mixed"]
        and search_campaign.other_strict_improvement_count
        == classifications["cross"] + classifications["mixed"]
        and search_campaign.first_improvement_proposal_id
        == (None if not improvements else improvements[0][0])
        and search_campaign.net_cancellation_count
        == entrance_cancellation_pairs + descendant_pairs
        and search_campaign.cancellation_interaction_count
        == entrance_cancellation_events + descendant_cancellation_events,
        "search improvement/cancellation steering differs independently",
    )

    first_witness = improvement_witnesses[0] if improvement_witnesses else None
    best_witness = min(
        improvement_witnesses,
        key=lambda row: (
            tuple(row["result"]["defect_signature"]),
            tuple(row["source"]["defect_signature"]), row["witness_id"],
        ),
    ) if improvement_witnesses else None
    producer_first = (None if search_campaign.first_improvement_witness is None
                      else search_campaign.first_improvement_witness.to_data())
    producer_best = (None if search_campaign.best_improvement_witness is None
                     else search_campaign.best_improvement_witness.to_data())
    _require(first_witness == producer_first and best_witness == producer_best,
             "literal first/best improvement witnesses differ independently")

    shell_complete = (
        campaign_cursor is None
        and len(summaries) == search_campaign.maximum_depth - 1
        and all(row["complete"] for row in summaries)
    )
    depth_one_atlas = _port_atlas_control(
        initial_frontier, relations, scope="depth_one", complete=True,
    )
    terminal_frontier = tuple(
        row for row in states.values()
        if row["minimum_depth"] == search_campaign.maximum_depth
    )
    terminal_atlas = _port_atlas_control(
        terminal_frontier, relations, scope="terminal",
        complete=shell_complete,
    )
    _require(
        depth_one_atlas
        == search_campaign.depth_one_port_atlas.to_data(
            include_incidence_ids=True,
        )
        and terminal_atlas
        == search_campaign.terminal_port_atlas.to_data(
            include_incidence_ids=True,
        ),
        "depth-one or terminal exact port atlas differs independently",
    )

    eligible = {row["state"].future_id for row in states.values()
                if not _defect_bucket(row["state"])[0]
                and len(row["state"].terms) <= 23}
    routed = {row.discovery.discovery_id
              for row in search_campaign.coefficient_requests} | {
        row.discovery.discovery_id for row in search_campaign.nonlinear_handoffs
    }
    _require(routed == eligible,
             "coefficient requests/handoffs do not partition eligible states")
    steering_metrics = {
        "strict_improvement_count": len({row[0] for row in improvements}),
        "initial_interaction_improvement_count": len({
            row[0] for row in entrance_improvements
        }),
        "descendant_strict_improvement_count": len({
            row[0] for row in descendant_classified
        }),
        "coupled_strict_improvement_count": classifications["coupled"],
        "cross_strict_improvement_count": classifications["cross"],
        "mixed_strict_improvement_count": classifications["mixed"],
        "other_strict_improvement_count": (
            classifications["cross"] + classifications["mixed"]
        ),
        "first_improvement_proposal_id": (
            None if not improvements else improvements[0][0]
        ),
        "first_improvement_witness": first_witness,
        "best_improvement_witness": best_witness,
        "net_cancellation_count": entrance_cancellation_pairs + descendant_pairs,
        "cancellation_interaction_count": (
            entrance_cancellation_events + descendant_cancellation_events
        ),
    }
    depth_one_summary = {
        key: value for key, value in depth_one_atlas.items()
        if key != "incidence_ids"
    }
    terminal_summary = {
        key: value for key, value in terminal_atlas.items()
        if key != "incidence_ids"
    }
    payload: dict[str, object] = {
        "kind": "plan19_apoly_independent_search",
        "status": "passed",
        "raw_entrance_count": len(entrances),
        "distinct_entrance_count": len(_initial_control(entrances)),
        "retained_state_count": len(states),
        "relation_count": len(relations),
        "depth_summary_count": len(summaries),
        "proposal_attempt_count": attempts,
        "accepted_state_full_controls": accepted_state_controls,
        "cursor_present": cursor is not None,
        "inclusive_cursor_replayed": cursor is not None,
        "cursor_boundary": cursor_boundary,
        "steering_metrics": steering_metrics,
        "depth_one_port_atlas": depth_one_summary,
        "terminal_port_atlas": terminal_summary,
        "depth_one_port_incidence_ids_replayed": len(
            depth_one_atlas["incidence_ids"]
        ),
        "terminal_port_incidence_ids_replayed": len(
            terminal_atlas["incidence_ids"]
        ),
        "accepted_future_edge_count": sum(map(len, adjacency.values())),
        "transitive_ancestry_closed": True,
        "coefficient_gate_count": len(eligible),
        "retained_state_sha256": _retained_digest_control(states.values()),
        "producer_summary_booleans_imported": False,
        "producer_search_regenerator_called": False,
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def apoly_report(
    *, fixture: Plan19DemandFixture | None = None,
    context_campaign: object, search_campaign: object,
    coefficient_campaign: object, requests: Iterable[object] = (),
    handoffs: Iterable[object] = (),
) -> dict[str, object]:
    """Run all Plan-19 controls between read-only environment snapshots."""

    _require_apoly()
    before = environment_snapshot()
    foundation = independent_foundation_report(fixture)
    context = independent_context_report(context_campaign, fixture)
    search = independent_search_report(
        search_campaign, fixture, context_campaign,
    )
    coefficient = independent_coefficient_report(
        coefficient_campaign, requests=tuple(requests),
        handoffs=tuple(handoffs),
    )
    after = environment_snapshot()
    comparison = compare_environment_snapshots(before, after)
    _require(comparison["apoly_environment_unchanged"],
             "shared apoly package inventory changed during Plan-19 check")
    payload: dict[str, object] = {
        "kind": "plan19_apoly_independent_report",
        "status": "passed",
        "environment": "apoly_read_only",
        "foundation": foundation,
        "context": context,
        "search": search,
        "coefficient": coefficient,
        "environment_before": before,
        "environment_after": after,
        "environment_comparison": comparison,
        "neighbor_repository_writes": False,
        "environment_install_or_upgrade_performed": False,
        "producer_report_dictionaries_imported": False,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


__all__ = [
    "Plan19ApolyCheckError", "apoly_report", "independent_coefficient_report",
    "independent_context_report", "independent_coordinate_state_report",
    "independent_foundation_report", "independent_raw_report",
    "independent_search_report", "nx", "sp",
]
