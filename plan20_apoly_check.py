#!/usr/bin/env python3
"""Independent, read-only exact controls for Plan 20.

The producer modules schedule a finite experiment.  This module reconstructs
the mathematical payload a second way from the frozen Plan 14--19 objects:
compact recipes are evaluated from literal roots, equalities are expanded
from factors, group images act on factors and occurrence owners, and every
reported support effect is checked in all 729 coordinates.  Producer status
or success booleans are never used as evidence.  In particular, a Plan-15
transport remains an open relative presentation; only a registered
zero-boundary ``relative_exchange`` direction is executable.
"""

from __future__ import annotations

from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

try:  # optional in the ordinary project interpreter
    import networkx as nx
    import sympy as sp
except ModuleNotFoundError:  # pragma: no cover - exercised outside apoly
    nx = None
    sp = None

from plan20_environment import (
    EXPECTED_SETUP_SHA256, PINNED_SETUP_COMMIT,
    compare_environment_snapshots, environment_snapshot,
)
from u3_branch import stable_digest


class Plan20ApolyCheckError(RuntimeError):
    """An independently reconstructed Plan-20 fact disagreed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan20ApolyCheckError(message)


def _require_apoly() -> None:
    _require(
        sp is not None and nx is not None,
        "run this checker in the existing read-only apoly environment",
    )


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _term_data(value: object) -> list[object]:
    column, entries = value  # type: ignore[misc]
    return [column, [list(row) for row in entries]]


def _fraction_data(value: object) -> list[int]:
    row = Fraction(value)  # type: ignore[arg-type]
    return [row.numerator, row.denominator]


def _sparse_add(*values: Sequence[Sequence[int]]) -> tuple[tuple[int, int], ...]:
    output: dict[int, int] = defaultdict(int)
    for rows in values:
        for cell, coefficient in rows:
            output[int(cell)] += int(coefficient)
    return tuple(sorted((cell, value) for cell, value in output.items() if value))


def _sparse_negate(values: Sequence[Sequence[int]]) -> tuple[tuple[int, int], ...]:
    return tuple((int(cell), -int(value)) for cell, value in values)


def _sum_entries(witnesses: Iterable[object]) -> tuple[tuple[int, int], ...]:
    return _sparse_add(*(getattr(row, "entries") for row in witnesses))


@lru_cache(maxsize=1)
def _plan19_literal_fixture() -> object:
    from plan19_fixture_data import fixture_data
    from plan19_records import Plan19DemandFixture

    return Plan19DemandFixture.from_data(fixture_data())


@lru_cache(maxsize=1)
def _literal_registries() -> tuple[
    Mapping[str, object], Mapping[str, object], Mapping[str, object], object,
]:
    """Return frozen rows, not any Plan-20 producer report."""

    from plan19_records import ExactTerminalMacro
    from u3_plan18_terminals import compile_terminal_atlas

    fixture = _plan19_literal_fixture()
    atlas = compile_terminal_atlas()
    relations = {row.directed_id: row for row in atlas.directed_relations}
    active = {row.terminal_id: row for row in fixture.macros}
    shelf = {
        row.terminal_id: row
        for row in (ExactTerminalMacro.from_terminal(value)
                    for value in atlas.terminals)
    }
    _require(len(relations) == 516 and len(active) == 99 and len(shelf) == 138,
             "inherited exact relation or terminal shelf population changed")
    return relations, active, shelf, atlas


def _operation_data(
    operation_id: str, kind: str, family_id: str,
    required: Sequence[object], produced: Sequence[object], authority: str,
    goal_pair: Sequence[int] | None,
) -> dict[str, object]:
    return {
        "operation_id": operation_id,
        "operation_kind": kind,
        "family_id": family_id,
        "required_terms": [row.to_data() for row in required],
        "produced_terms": [row.to_data() for row in produced],
        "authority": authority,
        "goal_pair": None if goal_pair is None else list(goal_pair),
        "source_cost": len(required),
        "target_cost": len(produced),
    }


def _relation_data(row: object) -> dict[str, object]:
    return _operation_data(
        row.directed_id, "directed_relation", row.relation_id,
        row.required_terms, row.produced_terms,
        "frozen_516_directed_exact_relation", None,
    )


def _macro_data(row: object) -> dict[str, object]:
    return _operation_data(
        row.terminal_id, "forward_terminal_macro", row.terminal_id,
        (row.seed_term,), row.endpoint_terms,
        "direct_coordinate_forward_equality", row.goal_pair,
    )


def _presentation_witness(term: object) -> object:
    """Reconstruct the positive live operand of one signed presentation row."""

    from exact_linalg import Z
    from tensor_scheme import MatrixFormat, RankOneTerm
    from plan19_apoly_check import _expanded_witness, _witness_from_rank_one

    factors = tuple(tuple(int(value) for value in row)
                    for row in getattr(term, "factors"))
    witness = _witness_from_rank_one(
        int(getattr(term, "column_index")),
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), factors),
    )
    _expanded_witness(witness)
    _require(
        witness.entries == tuple(getattr(term, "unsigned_entries")),
        "open-transport factors do not reconstruct their unsigned operand",
    )
    return witness


@dataclass(frozen=True)
class _TransportControl:
    transport_id: str
    lift_id: str
    source_terms: tuple[object, ...]
    target_terms: tuple[object, ...]
    boundary_entries: tuple[tuple[int, int], ...]
    goal_pair: tuple[int, int]
    registered_direction_ids: tuple[str, ...]
    raw: object

    def to_data(self) -> dict[str, object]:
        return {
            "transport_id": self.transport_id,
            "lift_id": self.lift_id,
            "source_terms": [row.to_data() for row in self.source_terms],
            "target_terms": [row.to_data() for row in self.target_terms],
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pair": list(self.goal_pair),
            "registered_direction_ids": list(self.registered_direction_ids),
            "raw_arrow_is_zero_boundary": False,
            "raw_arrow_promoted_to_equality": False,
        }


@dataclass(frozen=True)
class _FoundationControl:
    relations: tuple[object, ...]
    active_macros: tuple[object, ...]
    terminal_shelf: tuple[object, ...]
    inactive_macro_ids: tuple[str, ...]
    transports: tuple[_TransportControl, ...]
    report: Mapping[str, object]


@lru_cache(maxsize=1)
def _foundation_control() -> _FoundationControl:
    """Reconstruct the 516/99/138/96 shelves and transport linkage."""

    _require_apoly()
    relations_by_id, active_by_id, shelf_by_id, _ = _literal_registries()
    relations = tuple(relations_by_id[key] for key in sorted(relations_by_id))
    active = tuple(active_by_id[key] for key in sorted(active_by_id))
    shelf = tuple(shelf_by_id[key] for key in sorted(shelf_by_id))
    inactive = tuple(sorted(set(shelf_by_id) - set(active_by_id)))
    _require(len(inactive) == 39 and set(active_by_id) < set(shelf_by_id),
             "39-row inactive shelf is not the literal terminal complement")

    relation_payloads = tuple(_relation_data(row) for row in relations)
    active_payloads = tuple(_macro_data(row) for row in active)
    shelf_payloads = tuple(_macro_data(row) for row in shelf)
    inactive_payloads = tuple(_macro_data(shelf_by_id[row]) for row in inactive)
    for row in relation_payloads + shelf_payloads:
        required = tuple(row["required_terms"])
        produced = tuple(row["produced_terms"])
        _require(required and produced,
                 "independent forward shelf contains an empty side")

    from plan15_records import relation_key
    from u3_plan15_signing import regenerated_junction_transports
    from u3_plan17_orbits import (
        derive_root_stabilizer, symmetry_id, transform_exact_terms,
        transform_sparse,
    )

    raw_transports = tuple(sorted(
        regenerated_junction_transports(), key=lambda row: row.transport_id,
    ))
    _require(len(raw_transports) == 96,
             "signed open-transport population changed")

    def signature(row: object) -> tuple[object, ...]:
        return (
            tuple(row.goal_pair), tuple(row.boundary_entries),
            relation_key(tuple(row.terms)),
        )

    by_id = {row.transport_id: row for row in raw_transports}
    by_signature = {signature(row): row.transport_id for row in raw_transports}
    _require(len(by_id) == len(by_signature) == 96,
             "open transports have duplicate IDs or exact signatures")
    actions = {symmetry_id(row): row for row in derive_root_stabilizer()}
    _require(len(actions) == 6, "derived H_root order changed")
    linked: dict[str, set[str]] = defaultdict(set)
    linked_direction_rows = 0
    for relation in relations:
        base_ids = tuple(value.split(":", 2)[2]
                         for value in relation.provenance_ids
                         if value.startswith("open:transport:"))
        if not base_ids:
            continue
        _require(tuple(relation.kinds) == ("relative_exchange",),
                 "transport provenance names a non-relative relation")
        action_ids = tuple(value.split(":", 1)[1]
                           for value in relation.provenance_ids
                           if value.startswith("root-symmetry:"))
        for base_id in base_ids:
            _require(base_id in by_id,
                     "relative relation names an absent open transport")
            if not action_ids:
                linked[base_id].add(relation.directed_id)
                continue
            base = by_id[base_id]
            for action_id in action_ids:
                _require(action_id in actions,
                         "relative provenance escaped derived H_root")
                action = actions[action_id]
                image_terms = transform_exact_terms(base.terms, action)
                permutation = action.cell_permutation()
                image_goal = tuple(sorted(permutation[cell]
                                          for cell in base.goal_pair))
                image_boundary = transform_sparse(base.boundary_entries, action)
                target = by_signature.get((
                    image_goal, image_boundary, relation_key(image_terms),
                ))
                _require(target is not None,
                         "acted transport provenance left the 96-row shelf")
                linked[target].add(relation.directed_id)

    controls = []
    for row in raw_transports:
        source = tuple(sorted(
            (_presentation_witness(value) for value in row.source_terms),
            key=lambda value: value.term_key,
        ))
        target = tuple(sorted(
            (_presentation_witness(value) for value in row.target_terms),
            key=lambda value: value.term_key,
        ))
        boundary = _sparse_add(
            _sum_entries(target), _sparse_negate(_sum_entries(source)),
        )
        _require(boundary == tuple(row.boundary_entries) and boundary,
                 "open transport boundary failed exact signed replay")
        # A second check uses the presentation signs rather than the
        # source/target partition.  This guards endpoint-sign mutations.
        signed = _sparse_add(*(tuple(value.signed_entries)
                               for value in row.terms))
        _require(signed == boundary,
                 "transport presentation signs disagree with its boundary")
        directions = tuple(sorted(linked.get(row.transport_id, ())))
        for direction in directions:
            relation = relations_by_id[direction]
            _require(
                _sum_entries(relation.required_terms)
                == _sum_entries(relation.produced_terms),
                "registered relative direction is not a zero-boundary equality",
            )
        linked_direction_rows += len(directions)
        controls.append(_TransportControl(
            row.transport_id, row.lift_id, source, target, boundary,
            tuple(row.goal_pair), directions, row,
        ))
    transports = tuple(controls)
    histogram = tuple(sorted(Counter(
        len(row.registered_direction_ids) for row in transports
    ).items()))
    _require(histogram == ((0, 60), (4, 12), (6, 24))
             and sum(bool(row.registered_direction_ids) for row in transports) == 36
             and linked_direction_rows == 192,
             "transport-to-relative-exchange mapping changed")

    transport_payloads = tuple(row.to_data() for row in transports)
    payload: dict[str, object] = {
        "schema": "plan20_port_foundation_v1",
        "relation_count": len(relations),
        "relation_order_sha256": stable_digest([row.directed_id
                                                 for row in relations]),
        "relation_payload_sha256": stable_digest(list(relation_payloads)),
        "active_macro_count": len(active),
        "active_macro_order_sha256": stable_digest([row.terminal_id
                                                     for row in active]),
        "terminal_shelf_count": len(shelf),
        "terminal_shelf_order_sha256": stable_digest([row.terminal_id
                                                       for row in shelf]),
        "terminal_shelf_payload_sha256": stable_digest(list(shelf_payloads)),
        "inactive_macro_count": len(inactive),
        "inactive_macro_order_sha256": stable_digest(list(inactive)),
        "inactive_macro_payload_sha256": stable_digest(list(inactive_payloads)),
        "transport_count": len(transports),
        "transport_with_registered_direction_count": 36,
        "registered_transport_direction_count": linked_direction_rows,
        "transport_direction_histogram": dict(histogram),
        "transport_order_sha256": stable_digest([row.transport_id
                                                  for row in transports]),
        "transport_payload_sha256": stable_digest(list(transport_payloads)),
        "reverse_terminal_macros_added": 0,
        "companion_annotations_promoted": 0,
    }
    report = {
        "kind": "plan20_apoly_independent_foundation",
        "status": "passed",
        **payload,
        "foundation_sha256": stable_digest(payload),
        "raw_transport_zero_boundary_count": 0,
        "raw_transport_promoted_count": 0,
        "producer_success_booleans_imported": False,
    }
    report["control_sha256"] = stable_digest(report)
    return _FoundationControl(relations, active, shelf, inactive,
                              transports, report)


def independent_foundation_report(
    port_foundation: object | None = None,
) -> dict[str, object]:
    """Return the independently rebuilt finite shelves and compare a producer."""

    control = _foundation_control()
    report = dict(control.report)
    if port_foundation is not None:
        producer = port_foundation.to_data(include_inactive_ids=True)
        for key, value in report.items():
            if key in producer:
                _require(producer[key] == value,
                         f"producer port foundation differs at {key}")
        _require(tuple(producer["inactive_macro_ids"])
                 == control.inactive_macro_ids,
                 "producer omitted or reordered an inactive terminal")
        producer_transports = {
            row.transport_id: row for row in port_foundation.transports
        }
        _require(set(producer_transports)
                 == {row.transport_id for row in control.transports},
                 "producer transport shelf differs independently")
        for row in control.transports:
            actual = producer_transports[row.transport_id]
            _require(actual.to_data() == row.to_data(),
                     "producer open-transport boundary/direction binding changed")
        report["producer_boundary_compared"] = True
    else:
        report["producer_boundary_compared"] = False
    report["control_sha256"] = stable_digest({
        key: value for key, value in report.items()
        if key != "control_sha256"
    })
    return report


@dataclass(frozen=True)
class _IndependentState:
    core: object
    rows: tuple[tuple[object, tuple[str, ...]], ...]
    relation_depth: int
    peak_weight: int
    operation_ids: tuple[str, ...]
    final_relation_id: str | None
    future_id: str
    profile: Mapping[str, object]


def _future_id(core: object,
               rows: Sequence[tuple[object, tuple[str, ...]]]) -> str:
    from u3_anchor import fixed_anchor

    return stable_digest({
        "schema": "plan19_algebraic_future_state_v1",
        "core": core.core_id,
        "lane": core.lane,
        "goal_pairs": [list(row) for row in core.goal_pairs],
        "boundary": [list(row) for row in core.boundary_entries],
        "terms": [[witness.term_sha256, list(owners)]
                  for witness, owners in rows],
        "sealed_anchor": list(sorted(fixed_anchor().indices)),
    })


def _normalize_owned(
    rows: Sequence[tuple[object, tuple[str, ...]]],
) -> tuple[tuple[tuple[object, tuple[str, ...]], ...],
           tuple[tuple[object, object], ...]]:
    """Independent literal inverse cancellation with sealed-anchor checks."""

    from u3_anchor import fixed_anchor

    anchor = set(fixed_anchor().indices)
    pending: dict[object, list[tuple[object, tuple[str, ...]]]] = defaultdict(list)
    canceled = []
    for witness, owners in rows:
        _require(owners == tuple(sorted(set(owners))) and bool(owners),
                 "independent exact occurrence has malformed owners")
        inverse = (witness.column, _sparse_negate(witness.entries))
        if pending.get(inverse):
            other = pending[inverse].pop()
            if not pending[inverse]:
                del pending[inverse]
            _require(witness.column not in anchor,
                     "exact exchange attempted to cancel a sealed anchor term")
            canceled.append((other[0].term_key, witness.term_key))
        else:
            pending[witness.term_key].append((witness, owners))
    result = tuple(sorted(
        (row for bucket in pending.values() for row in bucket),
        key=lambda row: row[0].term_key,
    ))
    _require(len({row[0].term_key for row in result}) == len(result),
             "live exact term is repeated")
    _require(len({row[0].column for row in result}) == len(result),
             "remaining support column is repeated")
    return result, tuple(sorted(canceled))


def _independent_profile(
    rows: Sequence[tuple[object, tuple[str, ...]]], core: object,
) -> Mapping[str, object]:
    from plan19_apoly_check import _independent_defect

    return _independent_defect(
        tuple(witness for witness, _ in rows), core.boundary_entries,
    )


def _apply_macro_group(
    rows: Sequence[tuple[object, tuple[str, ...]]], macros: Sequence[object],
    core: object,
) -> tuple[tuple[tuple[object, tuple[str, ...]], ...],
           tuple[tuple[object, object], ...], int]:
    live = {witness.term_key: (witness, owners) for witness, owners in rows}
    selected = {}
    slots = set()
    for macro in macros:
        key = macro.seed_term.term_key
        _require(key in live and live[key][0] == macro.seed_term,
                 "compact macro consumes an absent signed primitive")
        owners = live[key][1]
        seed_owners = tuple(owner for owner in owners
                            if owner.startswith("seed:"))
        _require(len(seed_owners) == 1,
                 "compact macro primitive owner is not unique")
        fields = seed_owners[0].split(":")
        _require(len(fields) == 3 and fields[1].isdigit(),
                 "compact macro seed owner is malformed")
        slot = int(fields[1])
        _require(0 <= slot < 3 and core.seed_indices[slot] == macro.seed_term.column
                 and macro.goal_pair in core.goal_pairs,
                 "compact macro seed/goal typing changed")
        _require(slot not in slots and key not in selected,
                 "compact macro reuses one primitive occurrence")
        slots.add(slot)
        selected[key] = live[key]
    remaining = [value for key, value in live.items() if key not in selected]
    inserted = []
    for macro in sorted(macros, key=lambda row: row.terminal_id):
        owners = selected[macro.seed_term.term_key][1]
        inserted.extend((witness, owners) for witness in macro.endpoint_terms)
        _require(_sum_entries(macro.endpoint_terms) == macro.seed_term.entries,
                 "compact macro stopped being an exact equality")
    pre_weight = len(remaining) + len(inserted)
    result, canceled = _normalize_owned((*remaining, *inserted))
    return result, canceled, pre_weight


def _apply_relation_rows(
    rows: Sequence[tuple[object, tuple[str, ...]]], relation: object,
) -> tuple[tuple[tuple[object, tuple[str, ...]], ...],
           tuple[tuple[object, object], ...], int,
           tuple[tuple[object, tuple[str, ...]], ...]]:
    live = {witness.term_key: (witness, owners) for witness, owners in rows}
    required = tuple(row.term_key for row in relation.required_terms)
    _require(all(key in live for key in required)
             and all(live[row.term_key][0] == row
                     for row in relation.required_terms),
             "compact relation consumes an absent signed occurrence")
    assignments = tuple((key, live[key][1]) for key in required)
    inherited = tuple(sorted({owner for _, owners in assignments
                              for owner in owners}))
    remaining = [value for key, value in live.items() if key not in set(required)]
    inserted = [(witness, inherited) for witness in relation.produced_terms]
    pre_weight = len(remaining) + len(inserted)
    result, canceled = _normalize_owned((*remaining, *inserted))
    _require(_sum_entries(relation.required_terms)
             == _sum_entries(relation.produced_terms),
             "compact registered relation is not an exact equality")
    return result, canceled, pre_weight, assignments


def _replay_compact_recipe(recipe: Mapping[str, object]) -> _IndependentState:
    """Evaluate a five-field T25 recipe without Plan-20 replay helpers."""

    _require_apoly()
    _require(set(recipe) == {"lane", "seeds", "steps", "future", "weight"},
             "compact T25 recipe schema changed")
    lane = recipe["lane"]
    seeds = tuple(recipe["seeds"])  # type: ignore[arg-type]
    _require(type(lane) is str and len(seeds) == 3
             and seeds == tuple(sorted(set(seeds))),
             "compact recipe lane/seeds are malformed")
    fixture = _plan19_literal_fixture()
    core = next((row for row in fixture.cores
                 if row.lane == lane and row.seed_indices == seeds), None)
    _require(core is not None,
             "compact recipe root is outside the frozen 72 cores")
    from plan19_apoly_check import _root_rows, _dense_sum

    rows = _root_rows(core)
    root_dense = _dense_sum(witness for witness, _ in rows)
    peak = len(rows)
    depth = 0
    all_ids = []
    final_relation = None
    # Frozen ancestry certificates may name any of the 138 literal terminal
    # rows.  The 99-row active subset is an authority restriction on Plan 20's
    # *new effect census*, not a license to erase historical recipe steps.
    relations, _, macros, _ = _literal_registries()
    for raw in recipe["steps"]:  # type: ignore[union-attr]
        _require(type(raw) is list and len(raw) == 2,
                 "compact T25 recipe step is malformed")
        kind, ids_raw = raw
        ids = tuple(ids_raw)
        _require(ids and all(_valid_id(row) for row in ids),
                 "compact recipe operation ID is malformed")
        if kind == "direct_terminal_macro":
            _require(all(row in macros for row in ids),
                     "compact recipe names an unknown terminal-shelf macro")
            rows, _, pre_weight = _apply_macro_group(
                rows, tuple(macros[row] for row in ids), core,
            )
        else:
            _require(kind == "exact_relation" and len(ids) == 1
                     and ids[0] in relations,
                     "compact recipe names an unknown exact relation")
            relation = relations[ids[0]]
            rows, _, pre_weight, _ = _apply_relation_rows(rows, relation)
            depth += 1
            final_relation = ids[0]
        peak = max(peak, pre_weight)
        all_ids.extend(ids)
        _require(_dense_sum(witness for witness, _ in rows) == root_dense,
                 "compact recipe changed its exact open tensor")
    future = _future_id(core, rows)
    _require(future == recipe["future"] and len(rows) == recipe["weight"],
             "compact recipe endpoint future/weight differs independently")
    profile = _independent_profile(rows, core)
    return _IndependentState(
        core, rows, depth, peak, tuple(all_ids), final_relation, future, profile,
    )


def _replay_global_recipe(recipe: Mapping[str, object]) -> _IndependentState:
    """Evaluate one full compact global-ancestry recipe from literal rows."""

    _require_apoly()
    required_fields = {
        "actions", "core", "defect", "demands", "depth", "future",
        "kinds", "lane", "peak", "seeds", "state", "steps",
        "teachers", "weight",
    }
    _require(set(recipe) == required_fields,
             "global ancestry recipe schema changed")
    fixture = _plan19_literal_fixture()
    core = next((row for row in fixture.cores
                 if row.core_id == recipe["core"]), None)
    _require(core is not None and core.lane == recipe["lane"]
             and tuple(core.seed_indices) == tuple(recipe["seeds"]),
             "global recipe left the frozen core fixture")
    from plan19_apoly_check import _dense_sum, _root_rows

    rows = _root_rows(core)
    root_dense = _dense_sum(witness for witness, _ in rows)
    relations, _, macros, _ = _literal_registries()
    peak = len(rows)
    depth = 0
    all_ids = []
    final_relation = None
    for raw in recipe["steps"]:
        _require(type(raw) is list and len(raw) == 4,
                 "global recipe step is malformed")
        kind, raw_ids, _, _ = raw
        ids = tuple(raw_ids)
        if kind == "direct_terminal_macro":
            _require(ids and all(row in macros for row in ids),
                     "global recipe names an unknown terminal-shelf macro")
            rows, _, pre_weight = _apply_macro_group(
                rows, tuple(macros[row] for row in ids), core,
            )
        else:
            _require(kind == "exact_relation" and len(ids) == 1
                     and ids[0] in relations,
                     "global recipe names an unknown directed relation")
            rows, _, pre_weight, _ = _apply_relation_rows(
                rows, relations[ids[0]],
            )
            depth += 1
            final_relation = ids[0]
        peak = max(peak, pre_weight)
        all_ids.extend(ids)
        _require(_dense_sum(witness for witness, _ in rows) == root_dense,
                 "global ancestry recipe changed its exact open tensor")
    future = _future_id(core, rows)
    profile = _independent_profile(rows, core)
    defect = tuple(tuple(row) for row in recipe["defect"])
    _require(future == recipe["future"]
             and len(rows) == recipe["weight"]
             and depth == recipe["depth"] and peak == recipe["peak"]
             and defect == tuple(profile[name] for name in
                                  ("v_cells", "u0_cells", "u1_cells")),
             "global recipe endpoint/cost/defect differs independently")
    return _IndependentState(
        core, rows, depth, peak, tuple(all_ids), final_relation, future, profile,
    )


def _state_rows(state: object) -> tuple[tuple[object, tuple[str, ...]], ...]:
    return tuple((row.witness, tuple(row.owners)) for row in state.terms)


def _compare_state(independent: _IndependentState, state: object) -> None:
    _require(independent.future_id == state.future_id
             and independent.core.core_id == state.core_id
             and independent.rows == _state_rows(state)
             and tuple(independent.core.boundary_entries)
             == tuple(state.boundary_entries),
             "producer state differs from independently replayed recipe")
    profile = independent.profile
    compact = state.defect
    _require(
        tuple(compact.v_cells) == profile["v_cells"]
        and tuple(compact.u0_cells) == profile["u0_cells"]
        and tuple(compact.u1_cells) == profile["u1_cells"]
        and tuple(compact.u_c_cells) == profile["u_c_cells"]
        and compact.input_binding == profile["input_binding"],
        "producer compact defect differs from independent 729-cell replay",
    )


def _reverse_dag_control(
    replay: object, endpoint: str,
) -> dict[str, object]:
    states = {row.future_id: row for row in replay.retained_states}
    _require(endpoint in states and states[endpoint].relation_depth == 3,
             "independent reverse DAG endpoint is not depth three")
    incoming: dict[str, list[object]] = defaultdict(list)
    for edge in replay.accepted_edges:
        incoming[edge.result_future_id].append(edge)
    vertices = {endpoint}
    selected = {}
    queue = deque((endpoint,))
    while queue:
        target = queue.popleft()
        depth = states[target].relation_depth
        if depth == 1:
            continue
        parents = tuple(sorted((row for row in incoming.get(target, ())
                                if row.source_depth == depth - 1),
                               key=lambda row: row.edge_id))
        _require(parents,
                 "independent reverse minimum-depth DAG found an orphan")
        for edge in parents:
            selected[edge.edge_id] = edge
            if edge.source_future_id not in vertices:
                vertices.add(edge.source_future_id)
                queue.append(edge.source_future_id)
    edges = tuple(selected[key] for key in sorted(selected))
    entrances = tuple(sorted(row for row in vertices
                             if states[row].relation_depth == 1))
    exact = stable_digest({
        "endpoint": endpoint,
        "vertices": sorted(vertices),
        "edges": [row.to_data() for row in edges],
    })
    parent_rows = []
    for parent in sorted(row for row in vertices
                         if states[row].relation_depth == 2):
        parent_rows.append((
            tuple(sorted((row.relation_family_id, len(row.required_terms),
                          len(row.produced_terms))
                         for row in edges if row.result_future_id == parent)),
            tuple(sorted((row.relation_family_id, len(row.required_terms),
                          len(row.produced_terms))
                         for row in edges if row.source_future_id == parent)),
        ))
    iso = stable_digest({
        "schema": "plan20_layered_reverse_dag_isomorphism_v1",
        "depth_counts": [sum(states[row].relation_depth == depth
                             for row in vertices) for depth in (1, 2, 3)],
        "edge_depth_counts": [sum(row.source_depth == depth for row in edges)
                              for depth in (1, 2)],
        "parent_colored_degrees": sorted(parent_rows, key=repr),
        "entrance_outdegrees": sorted(sum(
            edge.source_future_id == entrance for edge in edges
        ) for entrance in entrances),
    })
    return {
        "endpoint_future_id": endpoint,
        "entrance_future_ids": entrances,
        "vertex_future_ids": tuple(sorted(vertices)),
        "edge_ids": tuple(row.edge_id for row in edges),
        "exact_dag_sha256": exact,
        "isomorphism_signature": iso,
    }


def _factor_action_key(witness: object) -> object:
    """Canonical signed rank-one key, quotienting only bond-factor gauge."""

    from u3_plan14_atoms import ExactPresentationTerm

    return ExactPresentationTerm.from_factors(
        1, getattr(witness, "column"), getattr(witness, "factors"),
    ).canonical_key


def _canonical_action_state_key(
    core_id: str,
    rows: Sequence[tuple[object, tuple[str, ...]]],
) -> tuple[object, ...]:
    """Identify an acted state modulo only rank-one factor gauge."""

    return (
        core_id,
        tuple((witness.term_key, _factor_action_key(witness), owners)
              for witness, owners in rows),
    )


def _canonical_action_registry(
    states: Sequence[_IndependentState],
) -> Mapping[tuple[object, ...], _IndependentState]:
    rows: dict[tuple[object, ...], _IndependentState] = {}
    for state in states:
        key = _canonical_action_state_key(state.core.core_id, state.rows)
        _require(key not in rows,
                 "canonical factor-action state index is not injective")
        rows[key] = state
    _require(len(rows) == len(states),
             "canonical factor-action state index lost a state")
    return rows


def _independent_image(
    state: _IndependentState, action: object,
    registry: Mapping[tuple[object, ...], _IndependentState],
) -> tuple[str, tuple[tuple[object, tuple[str, ...]], ...],
           tuple[tuple[int, int], ...], tuple[int, ...], str]:
    from plan19_apoly_check import _transform_owner, _transform_witness

    fixture = _plan19_literal_fixture()
    old_seeds = state.core.seed_indices
    new_seeds = tuple(sorted(action.column_image(row) for row in old_seeds))
    new_core = next((row for row in fixture.cores
                     if row.lane == state.core.lane
                     and row.seed_indices == new_seeds), None)
    _require(new_core is not None,
             "whole-certificate H_root image left the frozen roots")
    acted_rows = tuple(sorted((
        (_transform_witness(witness, action), tuple(sorted(
            _transform_owner(owner, action, old_seeds, new_seeds)
            for owner in owners
        ))) for witness, owners in state.rows
    ), key=lambda row: row[0].term_key))
    permutation = action.cell_permutation()
    boundary = tuple(sorted((permutation[cell], value)
                            for cell, value in state.core.boundary_entries))
    _require(boundary == tuple(new_core.boundary_entries),
             "whole-certificate action changed the open-boundary law")
    profile = _independent_profile(acted_rows, new_core)
    expected_v = tuple(sorted(permutation[cell]
                              for cell in state.profile["v_cells"]))
    _require(profile["v_cells"] == expected_v,
             "H_root transformed factors but not V cells")
    # ``transform_exact_term`` fixes an abstract rank-one gauge, whereas the
    # frozen operation registries replay into their own canonical literal
    # representatives.  Literal term hashes therefore cannot identify an
    # action image directly.  Resolve through the full factor-action key;
    # TermKey-only matching would omit the factor-presentation/gauge datum
    # required by the whole-certificate action contract.
    key = _canonical_action_state_key(new_core.core_id, acted_rows)
    target = registry.get(key)
    _require(target is not None,
             "whole-certificate factor action left the rebuilt state ledger")
    _require(target.core.core_id == new_core.core_id
             and tuple(target.core.boundary_entries) == boundary
             and target.profile["v_cells"] == expected_v,
             "factor-gauge-resolved action image changed core or defect")
    return (target.future_id, target.rows, boundary, expected_v,
            new_core.core_id)


def independent_component_report(
    component_campaign: object, fixture: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Rebuild all T25 recipes, local edges/DAGs, and H_root controls."""

    _require_apoly()
    if fixture is None:
        from plan20_fixture_data import component_fixture
        literal = component_fixture()
    else:
        literal = dict(fixture)
    from plan20_fixture_data import FIXTURE_SHA256

    _require(stable_digest(literal) == FIXTURE_SHA256,
             "compact component fixture digest changed")
    recipes = literal.get("t25")
    _require(type(recipes) is list and len(recipes) == 288,
             "independent component check requires all 288 tied recipes")
    rebuilt = tuple(sorted((_replay_compact_recipe(row) for row in recipes),
                           key=lambda row: row.future_id))
    _require(len({row.future_id for row in rebuilt}) == 288
             and all(len(row.rows) == 25 and row.relation_depth == 3
                     and tuple(len(row.profile[name]) for name in
                               ("v_cells", "u0_cells", "u1_cells"))
                     == (18, 18, 0) for row in rebuilt),
             "independent T25 algebra/defect population changed")
    endpoints = tuple(component_campaign.tied_endpoints)
    by_future = {row.state.future_id: row for row in endpoints}
    _require(len(endpoints) == len(by_future) == 288
             and set(by_future) == {row.future_id for row in rebuilt},
             "producer tied frontier omitted or duplicated a future")
    for row in rebuilt:
        endpoint = by_future[row.future_id]
        _compare_state(row, endpoint.state)
        relation = _literal_registries()[0][row.final_relation_id]
        _require((len(relation.required_terms), len(relation.produced_terms))
                 == (4, 1)
                 and endpoint.economy_relation_id == relation.directed_id
                 and endpoint.economy_family_id == relation.relation_id
                 and endpoint.economy_orientation == (4, 1),
                 "T25 endpoint did not end in its literal 4-to-1 economy edge")

    # Derive the action table directly on factors and occurrence owners.
    from u3_plan17_orbits import derive_root_stabilizer, symmetry_id
    actions = tuple(derive_root_stabilizer())
    _require(len(actions) == 6, "derived H_root order changed")
    independent_by_future = {row.future_id: row for row in rebuilt}
    tied_action_registry = _canonical_action_registry(rebuilt)
    orbit_members = {}
    orbit_stabilizers = {}
    orbit_action_tables = {}
    action_pair_count = 0
    for source in rebuilt:
        images = []
        action_table = []
        stabilizer = []
        for action in actions:
            action_id = symmetry_id(action)
            image_future, image_rows, _, image_v, _ = _independent_image(
                source, action, tied_action_registry,
            )
            _require(image_future in independent_by_future
                     and independent_by_future[image_future].rows == image_rows
                     and independent_by_future[image_future].profile["v_cells"]
                     == image_v,
                     "T25 omitted a whole-certificate H_root image")
            images.append(image_future)
            action_table.append((action_id, image_future))
            if image_future == source.future_id:
                stabilizer.append(action_id)
            action_pair_count += 1
        orbit = tuple(sorted(set(images)))
        orbit_members[source.future_id] = orbit
        orbit_stabilizers[source.future_id] = tuple(sorted(stabilizer))
        orbit_action_tables[source.future_id] = tuple(sorted(action_table))
        endpoint = by_future[source.future_id]
        _require(endpoint.orbit_size == len(orbit)
                 and endpoint.stabilizer_action_ids
                 == orbit_stabilizers[source.future_id]
                 and len(orbit) * len(stabilizer) == 6,
                 "producer orbit/stabilizer differs from factor action")
    for orbit in sorted(set(orbit_members.values())):
        representative = min(orbit)
        orbit_id = stable_digest({
            "schema": "plan20_whole_certificate_orbit_v1",
            "members": list(orbit),
            "action_table": list(orbit_action_tables[representative]),
        })
        _require(all(by_future[future].orbit_id == orbit_id
                     for future in orbit),
                 "producer orbit ID is not bound to its canonical action table")

    # Every materialized local accepted edge is replayed from its signed
    # source.  Duplicate/new annotations are not used to establish equality.
    replay = component_campaign.local_replay
    local_states = {row.future_id: row for row in replay.retained_states}
    edge_replays = 0
    for edge in replay.accepted_edges:
        _require(edge.source_future_id in local_states
                 and edge.result_future_id in local_states,
                 "accepted edge names a nonmaterialized local state")
        source = local_states[edge.source_future_id]
        target = local_states[edge.result_future_id]
        relation = _literal_registries()[0].get(edge.directed_relation_id)
        _require(relation is not None
                 and tuple(row.term_key for row in relation.required_terms)
                 == edge.required_terms
                 and tuple(row.term_key for row in relation.produced_terms)
                 == edge.produced_terms,
                 "accepted edge left the frozen relation registry")
        result, _, _, assignment = _apply_relation_rows(
            _state_rows(source), relation,
        )
        _require(assignment == edge.owner_assignment
                 and result == _state_rows(target)
                 and _future_id(next(row for row in _plan19_literal_fixture().cores
                                     if row.core_id == source.core_id), result)
                 == target.future_id,
                 "accepted edge factors/owners/result differ independently")
        source_profile = _independent_profile(
            _state_rows(source), next(row for row in
                                      _plan19_literal_fixture().cores
                                      if row.core_id == source.core_id),
        )
        target_profile = _independent_profile(
            result, next(row for row in _plan19_literal_fixture().cores
                         if row.core_id == target.core_id),
        )
        _require(tuple(len(source_profile[name]) for name in
                       ("v_cells", "u0_cells", "u1_cells"))
                 == edge.source_defect
                 and tuple(len(target_profile[name]) for name in
                           ("v_cells", "u0_cells", "u1_cells"))
                 == edge.result_defect,
                 "accepted edge defect signature differs independently")
        edge_replays += 1
    _require(edge_replays == 656
             and len(local_states) == 352
             and len(replay.entrances) == 32
             and replay.indexed_attempt_count == 2_992
             and len(replay.accepted_edges) - (len(local_states) - 32) == 336,
             "localized component population/edge accounting changed")

    local_dag_rows = []
    for row in component_campaign.local_reverse_dags:
        control = _reverse_dag_control(replay, row.endpoint_future_id)
        _require(row.to_data()["entrance_future_ids"]
                 == list(control["entrance_future_ids"])
                 and row.to_data()["vertex_future_ids"]
                 == list(control["vertex_future_ids"])
                 and row.to_data()["edge_ids"] == list(control["edge_ids"])
                 and row.exact_dag_sha256 == control["exact_dag_sha256"]
                 and row.isomorphism_signature
                 == control["isomorphism_signature"],
                 "local reverse accepted-edge DAG differs independently")
        local_dag_rows.append(control)
    _require(len(local_dag_rows) == 4,
             "selected local component no longer has four economy ties")

    # Rebuild every one of the 864 globally retained certificates and every
    # one of the 576 literal accepted edges.  The fixture's frozen membership
    # hashes are comparison inputs, never substitutes for these replays.
    raw_global = literal.get("global_component")
    _require(type(raw_global) is dict,
             "global component fixture is absent")
    global_recipes = tuple(raw_global.get("state_recipes", ()))
    raw_edges = tuple(raw_global.get("accepted_edges", ()))
    _require(len(global_recipes) == 864 and len(raw_edges) == 576,
             "global ancestry fixture population changed")
    global_independent = tuple(sorted(
        (_replay_global_recipe(row) for row in global_recipes),
        key=lambda row: row.future_id,
    ))
    independent_global_by_future = {row.future_id: row
                                    for row in global_independent}
    global_action_registry = _canonical_action_registry(global_independent)
    global_replay = component_campaign.global_replay
    global_live_by_future = {row.future_id: row
                             for row in global_replay.retained_states}
    recipe_by_future = {row["future"]: row for row in global_recipes}
    _require(len(independent_global_by_future)
             == len(global_live_by_future) == len(recipe_by_future) == 864
             and set(independent_global_by_future) == set(global_live_by_future)
             and tuple(global_replay.endpoint_future_ids)
             == tuple(raw_global["endpoint_future_ids"]),
             "global materialized ancestry omitted or duplicated a state")
    for future, independent in independent_global_by_future.items():
        live = global_live_by_future[future]
        _compare_state(independent, live)
        recipe = recipe_by_future[future]
        _require(live.state_id == recipe["state"]
                 and live.relation_depth == recipe["depth"]
                 and live.peak_weight == recipe["peak"],
                 "global live certificate metadata differs from its recipe")

    global_edges = {row.edge_id: row for row in global_replay.accepted_edges}
    raw_edge_by_id = {row["edge"]["edge_id"]: row for row in raw_edges}
    _require(len(global_edges) == len(raw_edge_by_id) == 576
             and set(global_edges) == set(raw_edge_by_id),
             "global accepted-edge set is incomplete")
    global_edge_replays = 0
    for edge_id in sorted(global_edges):
        edge = global_edges[edge_id]
        raw = raw_edge_by_id[edge_id]
        _require(edge.to_data() == raw["edge"]
                 and raw["source_recipe"]["future"]
                 == edge.source_future_id
                 and raw["producer_result_recipe"]["future"]
                 == edge.result_future_id,
                 "global edge fixture/live metadata differ")
        source = independent_global_by_future[edge.source_future_id]
        target = independent_global_by_future[edge.result_future_id]
        relation = _literal_registries()[0].get(edge.directed_relation_id)
        _require(relation is not None,
                 "global edge names an unknown exact relation")
        result, _, _, assignment = _apply_relation_rows(
            source.rows, relation,
        )
        _require(result == target.rows
                 and assignment == edge.owner_assignment
                 and _future_id(source.core, result) == target.future_id
                 and edge.required_terms
                 == _term_key_rows(relation.required_terms)
                 and edge.produced_terms
                 == _term_key_rows(relation.produced_terms),
                 "global accepted edge fails independent factor/owner replay")
        global_edge_replays += 1

    global_dags_fixture = literal.get("global_dags")
    _require(type(global_dags_fixture) is dict
             and len(global_dags_fixture) == 288,
             "global reverse-DAG fixture is incomplete")
    live_global_dags = {row.endpoint_future_id: row
                        for row in component_campaign.global_reverse_dags}
    _require(len(live_global_dags) == 288
             and set(live_global_dags) == set(global_dags_fixture),
             "producer omitted a global reverse DAG")
    global_dag_controls = {}
    for endpoint in sorted(live_global_dags):
        control = _reverse_dag_control(global_replay, endpoint)
        global_dag_controls[endpoint] = control
        _require(live_global_dags[endpoint].to_data()
                 == global_dags_fixture[endpoint]
                 and live_global_dags[endpoint].to_data() == {
                     "schema": "plan20_reverse_minimum_depth_dag_v1",
                     "endpoint_future_id": control["endpoint_future_id"],
                     "entrance_future_ids": list(control["entrance_future_ids"]),
                     "vertex_future_ids": list(control["vertex_future_ids"]),
                     "edge_ids": list(control["edge_ids"]),
                     "exact_dag_sha256": control["exact_dag_sha256"],
                     "isomorphism_signature": control["isomorphism_signature"],
                 },
                 "global reverse DAG differs from accepted-edge ancestry")
    for row in local_dag_rows:
        global_row = global_dag_controls[row["endpoint_future_id"]]
        _require(global_row == row,
                 "global/local reverse-DAG exact seam changed")

    # Independently rebuild the component payloads from endpoint action
    # orbits and the verified global DAGs.
    action_ids = tuple(sorted(symmetry_id(row) for row in actions))
    expected_components = []
    for orbit_id in sorted({row.orbit_id for row in endpoints}):
        members = tuple(sorted(
            (row for row in endpoints if row.orbit_id == orbit_id),
            key=lambda row: row.state.future_id,
        ))
        member_dags = tuple(global_dag_controls[row.state.future_id]
                            for row in members)
        family_ids = tuple(sorted({row.economy_family_id for row in members}))
        operation_ids = tuple(sorted({row.economy_relation_id
                                      for row in members}))
        dag_types = tuple(sorted({row.reverse_dag_isomorphism
                                  for row in members}))
        payload = {
            "schema": "plan20_tied_component_v1",
            "endpoint_future_ids": [row.state.future_id for row in members],
            "endpoint_state_ids": [row.state.state_id for row in members],
            "hroot_action_ids": list(action_ids),
            "stabilizer_action_ids": list(members[0].stabilizer_action_ids),
            "economy_family_id": stable_digest({
                "schema": "plan20_hroot_economy_family_orbit_v1",
                "literal_family_ids": list(family_ids),
                "directed_operation_ids": list(operation_ids),
            }),
            "economy_operation_ids": list(operation_ids),
            "economy_orientation": 1,
            "dag_vertex_ids": sorted({value for dag in member_dags
                                       for value in dag["vertex_future_ids"]}),
            "dag_edge_ids": sorted({value for dag in member_dags
                                     for value in dag["edge_ids"]}),
            "entrance_future_ids": sorted({value for dag in member_dags
                                            for value in dag[
                                                "entrance_future_ids"
                                            ]}),
            "minimal_depth": 3,
            "dag_type_sha256": stable_digest({
                "schema": "plan20_hroot_dag_type_orbit_v1",
                "member_type_ids": list(dag_types),
            }),
            "v_orbit_sha256": stable_digest(sorted(
                [list(row.state.defect.v_cells) for row in members]
            )),
        }
        expected_components.append({
            **payload, "component_id": stable_digest(payload),
        })
    expected_components.sort(key=lambda row: row["component_id"])
    _require([row.to_data() for row in component_campaign.tied_components]
             == expected_components,
             "producer economy-component partition differs independently")
    expected_memberships: dict[str, set[str]] = defaultdict(set)
    for component in expected_components:
        for future in component["dag_vertex_ids"]:
            expected_memberships[future].add(component["component_id"])
    membership_rows = tuple(
        (future, tuple(sorted(values)))
        for future, values in sorted(expected_memberships.items())
    )
    _require(membership_rows == component_campaign.source_component_memberships
             and set(expected_memberships) == set(global_live_by_future),
             "source-to-component memberships differ independently")

    # Reconstruct every whole-DAG H_root image, including transformed owners
    # and the unique literal accepted edge realizing each acted relation.
    from plan19_apoly_check import _transform_witness

    relation_by_sides = {
        (tuple((value.term_key, _factor_action_key(value))
               for value in row.required_terms),
         tuple((value.term_key, _factor_action_key(value))
               for value in row.produced_terms)): row
        for row in _literal_registries()[0].values()
    }
    _require(len(relation_by_sides) == 516,
             "factor-aware directed-relation side index collided")
    edge_lookup: dict[
        tuple[str, str, str, tuple[tuple[object, tuple[str, ...]], ...]],
        list[object],
    ] = defaultdict(list)
    for edge in global_replay.accepted_edges:
        edge_lookup[(edge.source_future_id, edge.result_future_id,
                     edge.directed_relation_id,
                     edge.owner_assignment)].append(edge)
    identity_action = symmetry_id(type(actions[0]).identity())
    expected_closures = []
    for component in expected_components:
        representative = min(component["endpoint_future_ids"])
        dag = global_dag_controls[representative]
        action_rows = []
        orbit_endpoints = set()
        union_vertices = set()
        union_edges = set()
        image_digests = {}
        for action in actions:
            action_id = symmetry_id(action)
            vertex_images = {}
            image_rows_by_source = {}
            for future in dag["vertex_future_ids"]:
                image_future, image_rows, _, _, _ = _independent_image(
                    independent_global_by_future[future], action,
                    global_action_registry,
                )
                _require(image_future in independent_global_by_future
                         and independent_global_by_future[image_future].rows
                         == image_rows,
                         "whole-DAG action left the global state ledger")
                vertex_images[future] = image_future
                image_rows_by_source[future] = {
                    witness.term_key: (witness, owners)
                    for witness, owners in image_rows
                }
            edge_images = []
            for edge_id in dag["edge_ids"]:
                edge = global_edges[edge_id]
                relation = _literal_registries()[0][
                    edge.directed_relation_id
                ]
                required = tuple(sorted(
                    (_transform_witness(row, action)
                     for row in relation.required_terms),
                    key=lambda row: row.term_key,
                ))
                produced = tuple(sorted(
                    (_transform_witness(row, action)
                     for row in relation.produced_terms),
                    key=lambda row: row.term_key,
                ))
                image_relation = relation_by_sides.get((
                    tuple((row.term_key, _factor_action_key(row))
                          for row in required),
                    tuple((row.term_key, _factor_action_key(row))
                          for row in produced),
                ))
                _require(image_relation is not None,
                         "whole-DAG acted relation left the 516 registry")
                image_live = image_rows_by_source[edge.source_future_id]
                assignment = tuple(
                    (row.term_key, image_live[row.term_key][1])
                    for row in image_relation.required_terms
                )
                candidates = edge_lookup.get((
                    vertex_images[edge.source_future_id],
                    vertex_images[edge.result_future_id],
                    image_relation.directed_id, assignment,
                ), ())
                _require(len(candidates) == 1,
                         "whole-DAG acted edge lacks one literal owner image")
                edge_images.append(candidates[0].edge_id)
            image_endpoint = vertex_images[representative]
            target_dag = global_dag_controls.get(image_endpoint)
            image_vertices = set(vertex_images.values())
            _require(target_dag is not None
                     and image_vertices == set(target_dag["vertex_future_ids"])
                     and set(edge_images) == set(target_dag["edge_ids"]),
                     "whole-DAG action differs from its materialized image")
            image_digest = stable_digest({
                "schema": "plan20_hroot_reverse_dag_image_v1",
                "endpoint": image_endpoint,
                "vertices": sorted(image_vertices),
                "edges": sorted(edge_images),
            })
            image_digests[action_id] = image_digest
            orbit_endpoints.add(image_endpoint)
            union_vertices |= image_vertices
            union_edges |= set(edge_images)
            action_rows.append((action_id, image_endpoint, image_digest,
                                len(image_vertices), len(edge_images)))
        identity_digest = image_digests[identity_action]
        stabilizer = tuple(sorted(action_id for action_id, digest
                                  in image_digests.items()
                                  if digest == identity_digest))
        closure_payload = {
            "schema": "plan20_hroot_reverse_dag_closure_v1",
            "endpoint_future_id": representative,
            "action_rows": [list(row) for row in sorted(action_rows)],
            "orbit_endpoint_ids": sorted(orbit_endpoints),
            "union_vertex_future_ids": sorted(union_vertices),
            "union_edge_image_ids": sorted(union_edges),
            "stabilizer_action_ids": list(stabilizer),
        }
        expected_closures.append({
            **closure_payload,
            "closure_sha256": stable_digest(closure_payload),
        })
    _require([row.to_data() for row
              in component_campaign.global_component_closures]
             == expected_closures,
             "producer whole-DAG H_root closures differ independently")

    report: dict[str, object] = {
        "kind": "plan20_apoly_independent_component",
        "status": "passed",
        "fixture_sha256": FIXTURE_SHA256,
        "tied_endpoint_count": len(rebuilt),
        "tied_future_sha256": stable_digest([row.future_id for row in rebuilt]),
        "recipe_equalities_replayed": sum(len(row.operation_ids)
                                           for row in rebuilt),
        "recipe_factor_coordinates_replayed": 729 * len(rebuilt),
        "h_root_order": len(actions),
        "h_root_action_pairs_replayed": action_pair_count,
        "orbit_count": len({orbit for orbit in orbit_members.values()}),
        "local_entrance_count": len(replay.entrances),
        "local_state_count": len(local_states),
        "local_edge_count": edge_replays,
        "local_duplicate_edge_count": 336,
        "local_indexed_attempt_count": replay.indexed_attempt_count,
        "local_reverse_dag_count": len(local_dag_rows),
        "local_reverse_dag_sha256": stable_digest(local_dag_rows),
        "global_state_count": len(global_independent),
        "global_edge_count": global_edge_replays,
        "global_reverse_dag_fixture_count": len(global_dags_fixture),
        "global_reverse_dag_live_replay_count": len(global_dag_controls),
        "component_count": len(expected_components),
        "source_component_membership_count": len(membership_rows),
        "global_component_closure_count": len(expected_closures),
        "global_component_closure_action_count": (
            len(expected_closures) * len(actions)
        ),
        "whole_factor_owner_boundary_action_checked": True,
        "causality_inferred_from_mixed_labels": False,
        "producer_success_booleans_imported": False,
    }
    report["control_sha256"] = stable_digest(report)
    return report


# ---------------------------------------------------------------------------
# Independent exact-effect and compact-census reconstruction


@dataclass(frozen=True)
class _IndependentLive:
    core: object
    rows: tuple[tuple[object, tuple[str, ...]], ...]
    peak_weight: int
    future_id: str
    profile: Mapping[str, object]


@dataclass(frozen=True)
class _IndependentEffect:
    incidence_id: str
    source_future_id: str
    result_future_id: str
    operation_id: str
    operation_kind: str
    family_id: str
    trace_id: str
    owners: tuple[tuple[object, tuple[str, ...]], ...]
    consumed: tuple[object, ...]
    produced: tuple[object, ...]
    source_profile: Mapping[str, object]
    result_profile: Mapping[str, object]
    source_weight: int
    result_weight: int
    peak_weight: int
    canceled: tuple[tuple[object, object], ...]
    result_live: _IndependentLive
    producer_id: str | None = None
    transport_direction_id: str | None = None

    @property
    def repaired_v(self) -> tuple[int, ...]:
        return tuple(sorted(set(self.source_profile["v_cells"])
                            - set(self.result_profile["v_cells"])))

    @property
    def damaged_v(self) -> tuple[int, ...]:
        return tuple(sorted(set(self.result_profile["v_cells"])
                            - set(self.source_profile["v_cells"])))

    @property
    def rank_prefix(self) -> tuple[int, int, int, int, int, int, int]:
        return (
            len(self.result_profile["v_cells"]),
            len(self.result_profile["u0_cells"]),
            len(self.result_profile["u1_cells"]),
            self.result_weight, self.peak_weight, len(self.damaged_v),
            -len(self.repaired_v),
        )


@dataclass(frozen=True)
class _EffectControlContext:
    effects: Mapping[str, _IndependentEffect]
    dispositions: tuple[Mapping[str, object], ...]
    coverage_summaries: tuple[Mapping[str, object], ...]
    composite_attempts: tuple[Mapping[str, object], ...]
    candidate_rows: tuple[Mapping[str, object], ...]
    report: Mapping[str, object]


def _operation_fields(row: object, kind: str) -> tuple[
    str, str, tuple[object, ...], tuple[object, ...], tuple[int, int] | None,
]:
    if kind == "directed_relation":
        return (row.directed_id, row.relation_id,
                tuple(row.required_terms), tuple(row.produced_terms), None)
    _require(kind == "forward_terminal_macro",
             "independent operation kind is unknown")
    return (row.terminal_id, row.terminal_id, (row.seed_term,),
            tuple(row.endpoint_terms), tuple(row.goal_pair))


def _profile_trace(profile: Mapping[str, object]) -> str:
    return stable_digest({
        "schema": "plan20_full_defect_trace_v1",
        "input_binding": profile["input_binding"],
        "incidence": list(profile["incidence_multiplicities"]),
        "flexible": list(profile["flexible_multiplicities"]),
        "residual": [_fraction_data(row)
                     for row in profile["nonlinear_residuals"]],
        "V": list(profile["v_cells"]),
        "U0": list(profile["u0_cells"]),
        "U1": list(profile["u1_cells"]),
    })


def _live_from_state(state: object) -> _IndependentLive:
    fixture = _plan19_literal_fixture()
    core = next((row for row in fixture.cores
                 if row.core_id == state.core_id), None)
    _require(core is not None, "effect source left the frozen core fixture")
    rows = _state_rows(state)
    profile = _independent_profile(rows, core)
    _require(_future_id(core, rows) == state.future_id,
             "effect source future differs independently")
    return _IndependentLive(core, rows, int(state.peak_weight),
                            state.future_id, profile)


def _delta(left: Sequence[object], right: Sequence[object]) -> tuple[object, ...]:
    return tuple(b - a for a, b in zip(left, right))


def _effect_trace_id(operation_id: str,
                     source: Mapping[str, object],
                     result: Mapping[str, object]) -> str:
    incidence = _delta(source["incidence_multiplicities"],
                       result["incidence_multiplicities"])
    flexible = _delta(source["flexible_multiplicities"],
                      result["flexible_multiplicities"])
    residual = _delta(source["nonlinear_residuals"],
                      result["nonlinear_residuals"])
    return stable_digest({
        "schema": "plan20_729_cell_effect_trace_v1",
        "operation_id": operation_id,
        "incidence_delta": list(incidence),
        "flexible_delta": list(flexible),
        "nonlinear_residual_delta": [_fraction_data(row) for row in residual],
    })


@lru_cache(maxsize=1)
def _independent_seed_goals() -> Mapping[int, tuple[int, int]]:
    from u3_plan14_molecules import open_seed_molecules

    return {row.seed_index: tuple(row.goal_pair)
            for row in open_seed_molecules()}


def _apply_independent_operation(
    live: _IndependentLive, operation: object, kind: str, *,
    maximum_weight: int = 32,
) -> tuple[_IndependentEffect | None, str]:
    """Apply a literal row without importing Plan-20 effect helpers."""

    from u3_anchor import fixed_anchor

    (operation_id, family_id, required_witnesses, produced_witnesses,
     goal_pair) = _operation_fields(operation, kind)
    by_key = {witness.term_key: (witness, owners)
              for witness, owners in live.rows}
    required = tuple(row.term_key for row in required_witnesses)
    present = tuple(key for key in required if key in by_key)
    if len(present) != len(required):
        return None, ("required_exact_source_absent" if not present
                      else "required_exact_source_partial")
    selected = tuple(by_key[key] for key in required)
    if any(witness != expected for (witness, _), expected
           in zip(selected, required_witnesses)):
        return None, "required_exact_source_signing_mismatch"
    if any(witness.column in set(fixed_anchor().indices)
           for witness, _ in selected):
        return None, "sealed_anchor_consumption"
    owners = tuple((key, by_key[key][1]) for key in required)
    inherited = tuple(sorted({owner for _, values in owners
                              for owner in values}))
    _require(inherited, "independent effect inherited no owners")
    remaining = [value for key, value in by_key.items()
                 if key not in set(required)]
    inserted = [(witness, inherited) for witness in produced_witnesses]
    pre_weight = len(remaining) + len(inserted)
    peak = max(live.peak_weight, pre_weight)
    if peak > maximum_weight:
        return None, "positive_expansion_frontier"
    try:
        rows, canceled = _normalize_owned((*remaining, *inserted))
    except Plan20ApolyCheckError as exc:
        # The disposition vocabulary is scientific output.  Preserve the
        # independently raised exact normalization reason instead of hiding
        # distinct collision modes behind a checker-only label.
        return None, str(exc)
    _require(_sum_entries(required_witnesses)
             == _sum_entries(produced_witnesses),
             "independent operation is not an exact equality")
    result_profile = _independent_profile(rows, live.core)
    if kind == "forward_terminal_macro":
        # Reconstruct the public single-macro occurrence contract without
        # calling its application helper.  Generic exact replacement happens
        # first in the producer as well; these checks decide whether that
        # algebraic replacement is an authorized rooted macro application.
        source_owners = selected[0][1]
        seed_slots = set()
        for owner in source_owners:
            fields = owner.split(":")
            if len(fields) == 3 and fields[0] == "seed":
                try:
                    seed_slots.add(int(fields[1]))
                except ValueError:
                    pass
        if len(seed_slots) != 1:
            return None, "primitive_seed_owner_malformed"
        slot = next(iter(seed_slots))
        seeds = tuple(live.core.seed_indices)
        if not (0 <= slot < len(seeds)
                and seeds[slot] == required_witnesses[0].column):
            return None, "primitive_seed_slot_mismatch"
        if (_independent_seed_goals().get(
                required_witnesses[0].column) != goal_pair
                or goal_pair not in tuple(live.core.goal_pairs)):
            return None, "primitive_seed_goal_mismatch"
    result_future = _future_id(live.core, rows)
    trace_id = _effect_trace_id(operation_id, live.profile, result_profile)
    payload = {
        "schema": "plan20_exact_effect_incidence_v1",
        "source": live.future_id,
        "result": result_future,
        "operation": operation_id,
        "owners": [[_term_data(key), list(values)] for key, values in owners],
        "effect_trace": trace_id,
    }
    result_live = _IndependentLive(
        live.core, rows, peak, result_future, result_profile,
    )
    return _IndependentEffect(
        stable_digest(payload), live.future_id, result_future, operation_id,
        kind, family_id, trace_id, owners, required,
        tuple(row.term_key for row in produced_witnesses), live.profile,
        result_profile, len(live.rows), len(rows), peak, canceled, result_live,
    ), "applied"


def _box_hits(keys: Sequence[object], cells: Sequence[int]) -> tuple[int, ...]:
    from u3_compiler import compile_columns

    records = compile_columns()
    wanted = set(cells)
    return tuple(sorted({cell for key in keys
                         for cell in records[key[0]].box_cells
                         if cell in wanted}))


def _term_key_rows(rows: Sequence[object]) -> tuple[object, ...]:
    return tuple(row.term_key for row in rows)


def _compare_effect(actual: object, expected: _IndependentEffect) -> None:
    source = expected.source_profile
    result = expected.result_profile
    repaired_u0 = tuple(sorted(set(source["u0_cells"])
                               - set(result["u0_cells"])))
    damaged_u0 = tuple(sorted(set(result["u0_cells"])
                              - set(source["u0_cells"])))
    repaired_u1 = tuple(sorted(set(source["u1_cells"])
                               - set(result["u1_cells"])))
    damaged_u1 = tuple(sorted(set(result["u1_cells"])
                              - set(source["u1_cells"])))
    _require(
        actual.incidence_id == expected.incidence_id
        and actual.source_future_id == expected.source_future_id
        and actual.result_future_id == expected.result_future_id
        and actual.operation_id == expected.operation_id
        and actual.operation_kind == expected.operation_kind
        and actual.family_id == expected.family_id
        and actual.effect_trace_id == expected.trace_id
        and actual.source_trace_sha256 == _profile_trace(source)
        and actual.result_trace_sha256 == _profile_trace(result)
        and actual.owner_assignment == expected.owners
        and actual.consumed_terms == expected.consumed
        and actual.produced_terms == expected.produced
        and actual.source_v_cells == source["v_cells"]
        and actual.result_v_cells == result["v_cells"]
        and actual.repaired_v_cells == expected.repaired_v
        and actual.damaged_v_cells == expected.damaged_v
        and actual.source_u0_cells == source["u0_cells"]
        and actual.result_u0_cells == result["u0_cells"]
        and actual.repaired_u0_cells == repaired_u0
        and actual.damaged_u0_cells == damaged_u0
        and actual.source_u1_cells == source["u1_cells"]
        and actual.result_u1_cells == result["u1_cells"]
        and actual.repaired_u1_cells == repaired_u1
        and actual.damaged_u1_cells == damaged_u1
        and actual.source_weight == expected.source_weight
        and actual.result_weight == expected.result_weight
        and actual.peak_weight == expected.peak_weight
        and actual.canceled_pairs == expected.canceled,
        "producer exact effect differs from independent 729-cell replay",
    )
    record = actual.as_record()
    _require(
        record.source_incidence == source["incidence_multiplicities"]
        and record.incidence_delta
        == _delta(source["incidence_multiplicities"],
                  result["incidence_multiplicities"])
        and record.result_incidence == result["incidence_multiplicities"]
        and record.source_flexible_sha256
        == stable_digest(list(source["flexible_multiplicities"]))
        and record.result_flexible_sha256
        == stable_digest(list(result["flexible_multiplicities"]))
        and record.source_nonlinear_sha256 == stable_digest([
            _fraction_data(row) for row in source["nonlinear_residuals"]
        ])
        and record.result_nonlinear_sha256 == stable_digest([
            _fraction_data(row) for row in result["nonlinear_residuals"]
        ])
        and record.anchor_unchanged and record.boundary_unchanged,
        "producer interchange effect hides a 729-cell or invariant change",
    )


@lru_cache(maxsize=1)
def _independent_companion_index() -> Mapping[object, tuple[object, ...]]:
    from u3_plan15_signing import regenerated_junction_transports
    from u3_plan17_factorizations import transport_companion_index

    return transport_companion_index(regenerated_junction_transports())


def _disposition_control(
    live: _IndependentLive, scope: str, operation: object, kind: str,
) -> tuple[Mapping[str, object], _IndependentEffect | None]:
    operation_id, _, required_rows, produced_rows, _ = _operation_fields(
        operation, kind,
    )
    live_keys = {witness.term_key for witness, _ in live.rows}
    required = _term_key_rows(required_rows)
    present = tuple(key for key in required if key in live_keys)
    missing = tuple(sorted(set(required) - set(present)))
    shadow = _box_hits(required, live.profile["v_cells"])
    companions: tuple[object, ...] = ()
    if kind == "directed_relation":
        companions = tuple(sorted({
            companion for produced in produced_rows
            for companion in _independent_companion_index().get(
                produced.term_key, (),
            )
        }))
    companion_hits = _box_hits(companions, live.profile["v_cells"])
    effect = None
    if len(present) == len(required):
        effect, reason = _apply_independent_operation(live, operation, kind)
        disposition = ("exact_applied" if effect is not None
                       else "full_but_invalid:" + reason)
    elif present:
        disposition = "partial"
    elif shadow:
        disposition = "support_shadow_only"
    else:
        disposition = "absent"
    effect_ids = () if effect is None else (effect.incidence_id,)
    payload: dict[str, object] = {
        "schema": "plan20_port_disposition_v1",
        "source": live.future_id,
        "scope": scope,
        "operation": operation_id,
        "kind": kind,
        "disposition": disposition,
        "present_source_count": len(present),
        "required_source_count": len(required),
        "missing": [_term_data(row) for row in missing],
        "support_shadow_V": list(shadow),
        "diagnostic_raw_companions": [_term_data(row) for row in companions],
        "diagnostic_raw_companion_V_hits": list(companion_hits),
        "exact_effect_id": None if effect is None else effect.incidence_id,
        "related_effect_ids": list(effect_ids),
        "ready_direction_ids": [],
    }
    return ({
        **payload, "disposition_id": stable_digest(payload),
        "missing_source_terms": missing,
        "support_shadow_v_cells": shadow,
        "companion_terms": companions,
        "companion_v_hit_cells": companion_hits,
    }, effect)


def _transport_disposition_control(
    live: _IndependentLive, scope: str, spec: _TransportControl,
    relations: Mapping[str, object],
) -> tuple[Mapping[str, object], tuple[_IndependentEffect, ...]]:
    live_keys = {witness.term_key for witness, _ in live.rows}
    raw_required = _term_key_rows(spec.source_terms)
    junction = tuple(row.term_key for row in spec.source_terms
                     if row.spatial_class == "junction")
    _require(len(junction) == 1,
             "independent transport lost its unique junction operand")
    companions = tuple(sorted(set(raw_required) - set(junction)))
    companion_hits = _box_hits(companions, live.profile["v_cells"])
    ready_directions = []
    ready_effects: dict[str, _IndependentEffect] = {}
    direction_invalid = False
    direction_sources = []
    for direction_id in spec.registered_direction_ids:
        relation = relations[direction_id]
        required = _term_key_rows(relation.required_terms)
        present = tuple(key for key in required if key in live_keys)
        missing = tuple(sorted(set(required) - set(present)))
        direction_sources.append((direction_id, required, present, missing))
        if spec.goal_pair in tuple(live.core.goal_pairs) and not missing:
            effect, _ = _apply_independent_operation(
                live, relation, "directed_relation",
            )
            if effect is None:
                direction_invalid = True
            else:
                ready_directions.append(direction_id)
                ready_effects[effect.incidence_id] = effect
    preferred = min(direction_sources,
                    key=lambda row: (len(row[3]), row[0]), default=None)
    if preferred is None:
        required = present = missing = ()
    else:
        _, required, present, missing = preferred
    shadow = _box_hits(required, live.profile["v_cells"])
    effects = tuple(ready_effects[key] for key in sorted(ready_effects))
    effect_ids = tuple(row.incidence_id for row in effects)
    if not spec.registered_direction_ids:
        disposition = "transport_direction_unregistered"
    elif effects:
        disposition = (
            "defect_inert_exact_application"
            if all(row.result_profile["v_cells"]
                   == row.source_profile["v_cells"] for row in effects)
            else "exact_context_ready"
        )
    elif spec.goal_pair not in tuple(live.core.goal_pairs):
        disposition = "collision_or_owner_conflict"
    elif direction_invalid:
        disposition = "collision_or_owner_conflict"
    elif len(missing) == 1:
        disposition = "one_companion_hole"
    elif present:
        disposition = "multiple_exact_source_holes"
    elif shadow:
        disposition = "support_shadow_only"
    else:
        disposition = "absent"
    payload: dict[str, object] = {
        "schema": "plan20_port_disposition_v1",
        "source": live.future_id, "scope": scope,
        "operation": spec.transport_id, "kind": "signed_transport",
        "disposition": disposition,
        "present_source_count": len(present),
        "required_source_count": len(required),
        "missing": [_term_data(row) for row in missing],
        "support_shadow_V": list(shadow),
        "diagnostic_raw_companions": [_term_data(row) for row in companions],
        "diagnostic_raw_companion_V_hits": list(companion_hits),
        "exact_effect_id": None if not effect_ids else effect_ids[0],
        "related_effect_ids": list(effect_ids),
        "ready_direction_ids": sorted(ready_directions),
    }
    return ({
        **payload, "disposition_id": stable_digest(payload),
        "missing_source_terms": missing,
        "support_shadow_v_cells": shadow,
        "companion_terms": companions,
        "companion_v_hit_cells": companion_hits,
    }, effects)


def _composite_effect(
    source: _IndependentLive, producer: object, direction: object,
    producer_effect: _IndependentEffect,
    direction_effect: _IndependentEffect,
) -> _IndependentEffect:
    operation_id = stable_digest({
        "schema": "plan20_tier1_composite_operation_v1",
        "producer": producer.terminal_id,
        "transport": direction.directed_id,
        "missing_source_supplied": True,
    })
    family_id = stable_digest({
        "schema": "plan20_tier1_composite_family_v1",
        "producer_family": producer.terminal_id,
        "transport_family": direction.relation_id,
    })
    final = direction_effect.result_live
    trace_id = _effect_trace_id(operation_id, source.profile, final.profile)
    owners = producer_effect.owners + direction_effect.owners
    payload = {
        "schema": "plan20_exact_effect_incidence_v1",
        "source": source.future_id, "result": final.future_id,
        "operation": operation_id,
        "owners": [[_term_data(key), list(values)] for key, values in owners],
        "effect_trace": trace_id,
    }
    return _IndependentEffect(
        stable_digest(payload), source.future_id, final.future_id,
        operation_id, "tier1_producer_transport_composite", family_id,
        trace_id, owners,
        producer_effect.consumed + direction_effect.consumed,
        producer_effect.produced + direction_effect.produced,
        source.profile, final.profile, len(source.rows), len(final.rows),
        max(producer_effect.peak_weight, direction_effect.peak_weight),
        producer_effect.canceled + direction_effect.canceled, final,
        producer.terminal_id, direction.directed_id,
    )


def _tier1_controls(
    live: _IndependentLive, scope: str, foundation: _FoundationControl,
) -> tuple[tuple[Mapping[str, object], ...],
           tuple[Mapping[str, object], ...],
           tuple[_IndependentEffect, ...]]:
    relations = {row.directed_id: row for row in foundation.relations}
    shelf = {row.terminal_id: row for row in foundation.terminal_shelf}
    inactive = tuple(shelf[row] for row in foundation.inactive_macro_ids)
    live_keys = {witness.term_key for witness, _ in live.rows}
    summaries = []
    attempts = []
    effects = []
    for spec in foundation.transports:
        if spec.goal_pair not in tuple(live.core.goal_pairs):
            continue
        for direction_id in spec.registered_direction_ids:
            direction = relations[direction_id]
            required = _term_key_rows(direction.required_terms)
            missing = tuple(key for key in required if key not in live_keys)
            if not missing:
                continue
            missing_set = set(missing)
            hits = _box_hits(missing, live.profile["v_cells"])
            checks = tuple((row.terminal_id, missing_set <= {
                witness.term_key for witness in row.endpoint_terms
            }) for row in inactive)
            covering = tuple(operation_id for operation_id, yes in checks if yes)
            coverage_sha = stable_digest({
                "schema": "plan20_tier1_static_coverage_census_v1",
                "source": live.future_id, "transport": spec.transport_id,
                "direction": direction_id,
                "missing": [_term_data(row) for row in missing],
                "checks": [[operation_id, yes]
                           for operation_id, yes in checks],
            })
            summary_payload: dict[str, object] = {
                "schema": "plan20_tier1_static_coverage_summary_v1",
                "source": live.future_id, "scope": scope,
                "transport": spec.transport_id,
                "transport_direction": direction_id,
                "missing_transport_sources": [
                    _term_data(row) for row in missing
                ],
                "missing_transport_V_hits": list(hits),
                "producer_shelf_count": len(inactive),
                "covering_producer_ids": list(covering),
                "coverage_payload_sha256": coverage_sha,
            }
            summary = {
                **summary_payload, "summary_id": stable_digest(summary_payload),
                "source_future_id": live.future_id,
                "transport_id": spec.transport_id,
                "transport_direction_id": direction_id,
                "missing_transport_sources": missing,
                "missing_transport_v_hit_cells": hits,
                "covering_producer_ids": covering,
            }
            summaries.append(summary)
            for producer_id in covering:
                producer = shelf[producer_id]
                producer_key = producer.seed_term.term_key
                producer_missing = (() if producer_key in live_keys
                                    else (producer_key,))
                producer_hits = _box_hits(
                    producer_missing, live.profile["v_cells"],
                )
                producer_effect = direction_effect = composite = None
                if producer_missing:
                    disposition = ("producer_source_shadow_only"
                                   if producer_hits
                                   else "producer_source_absent")
                else:
                    producer_effect, _ = _apply_independent_operation(
                        live, producer, "forward_terminal_macro",
                    )
                    if producer_effect is None:
                        disposition = "producer_invalid"
                    elif not missing_set <= {
                        witness.term_key
                        for witness, _ in producer_effect.result_live.rows
                    }:
                        disposition = "producer_output_cancelled"
                    else:
                        direction_effect, _ = _apply_independent_operation(
                            producer_effect.result_live, direction,
                            "directed_relation",
                        )
                        if direction_effect is None:
                            after = {witness.term_key for witness, _
                                     in producer_effect.result_live.rows}
                            disposition = (
                                "producer_destroys_required_transport_source"
                                if not set(required) <= after
                                else "transport_owner_or_collision_failure"
                            )
                        else:
                            composite = _composite_effect(
                                live, producer, direction, producer_effect,
                                direction_effect,
                            )
                            disposition = "exact_composite_applied"
                            effects.append(composite)
                attempt_payload: dict[str, object] = {
                    "schema": "plan20_tier1_composite_disposition_v1",
                    "source": live.future_id, "scope": scope,
                    "transport": spec.transport_id,
                    "transport_direction": direction_id,
                    "producer": producer_id,
                    "missing_transport_sources": [
                        _term_data(row) for row in missing
                    ],
                    "missing_transport_V_hits": list(hits),
                    "producer_missing_sources": [
                        _term_data(row) for row in producer_missing
                    ],
                    "producer_source_V_hits": list(producer_hits),
                    "disposition": disposition,
                    "producer_effect_id": (
                        None if producer_effect is None
                        else producer_effect.incidence_id
                    ),
                    "transport_effect_id": (
                        None if direction_effect is None
                        else direction_effect.incidence_id
                    ),
                    "composite_effect_id": (
                        None if composite is None else composite.incidence_id
                    ),
                }
                attempts.append({
                    **attempt_payload,
                    "disposition_id": stable_digest(attempt_payload),
                    "source_future_id": live.future_id,
                    "transport_id": spec.transport_id,
                    "transport_direction_id": direction_id,
                    "producer_id": producer_id,
                    "missing_transport_sources": missing,
                    "missing_transport_v_hit_cells": hits,
                    "producer_missing_sources": producer_missing,
                    "producer_source_v_hit_cells": producer_hits,
                })
    return tuple(summaries), tuple(attempts), tuple(effects)


def _census_ledger(
    kind: str, row_ids: Sequence[str], retained_count: int,
    disposition_histogram: Counter[str], row_kind_histogram: Counter[str],
) -> Mapping[str, object]:
    rolling = stable_digest({
        "schema": "plan20_streaming_census_seed_v1", "kind": kind,
    })
    for index, row_id in enumerate(row_ids):
        rolling = stable_digest({
            "schema": "plan20_streaming_census_step_v1", "kind": kind,
            "prefix": rolling, "index": index, "row_id": row_id,
        })
    payload: dict[str, object] = {
        "schema": "plan20_streaming_census_ledger_v1",
        "census_kind": kind, "total_count": len(row_ids),
        "retained_count": retained_count,
        "disposition_histogram": dict(sorted(disposition_histogram.items())),
        "row_kind_histogram": dict(sorted(row_kind_histogram.items())),
        "rolling_sha256": rolling,
    }
    return {**payload, "ledger_id": stable_digest(payload)}


def _register_effect(
    output: dict[str, _IndependentEffect], effect: _IndependentEffect,
) -> None:
    old = output.setdefault(effect.incidence_id, effect)
    _require(old == effect,
             "one exact effect identity has two independent replays")


def _operation_orbits_control(
    foundation: _FoundationControl,
    effects: Mapping[str, _IndependentEffect],
) -> Mapping[str, tuple[str, ...]]:
    """Act on literal signed sides; do not import producer orbit tables."""

    from plan19_apoly_check import _transform_witness
    from u3_plan17_orbits import derive_root_stabilizer

    literal: dict[str, tuple[object, str]] = {}
    by_sides = {}
    for row in foundation.relations:
        literal[row.directed_id] = (row, "directed_relation")
        by_sides[(_term_key_rows(row.required_terms),
                  _term_key_rows(row.produced_terms))] = row.directed_id
    for row in foundation.terminal_shelf:
        literal[row.terminal_id] = (row, "forward_terminal_macro")
        by_sides[((row.seed_term.term_key,),
                  _term_key_rows(row.endpoint_terms))] = row.terminal_id
    actions = tuple(derive_root_stabilizer())

    def image_id(operation_id: str, action: object) -> str:
        row, kind = literal[operation_id]
        _, _, required, produced, _ = _operation_fields(row, kind)
        image_required = tuple(sorted(
            (_transform_witness(value, action) for value in required),
            key=lambda value: value.term_key,
        ))
        image_produced = tuple(sorted(
            (_transform_witness(value, action) for value in produced),
            key=lambda value: value.term_key,
        ))
        result = by_sides.get((_term_key_rows(image_required),
                               _term_key_rows(image_produced)))
        _require(result is not None,
                 "independent H_root operation image left the shelves")
        return result

    output = {
        operation_id: tuple(sorted({image_id(operation_id, action)
                                    for action in actions}))
        for operation_id in literal
    }
    for effect in effects.values():
        if effect.operation_kind != "tier1_producer_transport_composite":
            continue
        _require(effect.producer_id is not None
                 and effect.transport_direction_id is not None,
                 "independent composite lost its literal constituents")
        images = tuple(sorted({stable_digest({
            "schema": "plan20_tier1_composite_operation_v1",
            "producer": image_id(effect.producer_id, action),
            "transport": image_id(effect.transport_direction_id, action),
            "missing_source_supplied": True,
        }) for action in actions}))
        old = output.setdefault(effect.operation_id, images)
        _require(old == images,
                 "composite operation orbit is not well-defined")
    return output


def _candidate_controls(
    effects: Mapping[str, _IndependentEffect],
    foundation: _FoundationControl,
    component_campaign: object,
    missing_by_effect: Mapping[str, int],
) -> tuple[Mapping[str, object], ...]:
    eligible = tuple(row for row in effects.values() if row.repaired_v)
    if not eligible:
        return ()
    memberships = dict(component_campaign.source_component_memberships)
    component_ids = {row.component_id
                     for row in component_campaign.tied_components}
    _require(all(row.source_future_id in memberships for row in eligible),
             "eligible independent effect lacks a component membership")
    orbits = _operation_orbits_control(foundation, effects)
    seed_keys = set()
    for effect in eligible:
        orbit = orbits.get(effect.operation_id)
        _require(orbit is not None,
                 "eligible independent effect lacks an operation orbit")
        for component_id in memberships[effect.source_future_id]:
            _require(component_id in component_ids,
                     "effect membership names an unknown component")
            seed_keys.add((component_id, effect.operation_kind, orbit))
    grouped: dict[tuple[str, str, tuple[str, ...]], list[_IndependentEffect]] \
        = defaultdict(list)
    for effect in effects.values():
        orbit = orbits.get(effect.operation_id)
        if orbit is None:
            continue
        for component_id in memberships.get(effect.source_future_id, ()):
            key = (component_id, effect.operation_kind, orbit)
            if key in seed_keys:
                grouped[key].append(effect)
    output = []
    for (component_id, kind, orbit), rows in sorted(grouped.items()):
        tier = (0 if kind in {"directed_relation",
                              "forward_terminal_macro"} else 1)
        eligible_rows = [row for row in rows if row.repaired_v]
        _require(eligible_rows,
                 "independent decorated family lost its repair witness")
        eligible_rows.sort(key=lambda row: (
            0 if tier == 0 else missing_by_effect[row.incidence_id],
            *row.rank_prefix, row.incidence_id,
        ))
        best = eligible_rows[0]
        effect_ids = tuple(sorted(row.incidence_id for row in rows))
        family_ids = tuple(sorted({row.family_id for row in rows}))
        algebraic = stable_digest({
            "schema": "plan20_hroot_algebraic_family_orbit_v1",
            "families": list(family_ids),
        })
        orbit_id = stable_digest({
            "schema": "plan20_hroot_operation_orbit_v1",
            "operations": list(orbit),
        })
        missing_count = (0 if tier == 0
                         else missing_by_effect[best.incidence_id])
        payload = {
            "schema": "plan20_decorated_effect_family_v1",
            "component": component_id, "kind": kind,
            "operation_orbit": orbit_id,
            "algebraic_family": algebraic,
            "operations": list(orbit), "effects": list(effect_ids),
        }
        family_id = stable_digest(payload)
        output.append({
            "decorated_family_id": family_id,
            "component_ids": (component_id,),
            "operation_orbit_id": orbit_id, "operation_kind": kind,
            "algebraic_family_id": algebraic, "operation_ids": orbit,
            "effect_ids": effect_ids, "best_effect_id": best.incidence_id,
            "tier": tier, "missing_source_count": missing_count,
            "rank_key": (
                tier, 0 if tier == 0 else 1, missing_count,
                *best.rank_prefix, len(orbit), family_id,
            ),
        })
    return tuple(sorted(output, key=lambda row: row["rank_key"]))


def _effect_control(
    effect_atlas: object, component_campaign: object,
) -> _EffectControlContext:
    _require_apoly()
    foundation = _foundation_control()
    relations = {row.directed_id: row for row in foundation.relations}
    tied_ids = {row.state.future_id for row in component_campaign.tied_endpoints}
    state_by_future = {row.future_id: row
                       for row in component_campaign.global_replay.retained_states}
    _require(len(tied_ids) == 288 and len(state_by_future) == 864
             and tied_ids <= set(state_by_future),
             "independent effect locus is not the complete global component")
    ordered_states = (
        *(('tied', state_by_future[key]) for key in sorted(tied_ids)),
        *(('ancestry', state_by_future[key])
          for key in sorted(set(state_by_future) - tied_ids)),
    )
    _require(tuple(effect_atlas.tied_state_ids) == tuple(sorted(tied_ids))
             and tuple(effect_atlas.ancestry_state_ids)
             == tuple(sorted(set(state_by_future) - tied_ids)),
             "producer effect atlas omitted or rescaled its exact locus")

    effects: dict[str, _IndependentEffect] = {}
    port_ids = []
    port_hist: Counter[str] = Counter()
    port_kinds: Counter[str] = Counter()
    retained_dispositions = {}
    best_shadow = None
    coverage_ids = []
    coverage_hist: Counter[str] = Counter()
    retained_coverage = {}
    best_uncovered = None
    attempt_ids = []
    attempt_hist: Counter[str] = Counter()
    retained_attempts = []
    operations = (
        *((row, "directed_relation") for row in foundation.relations),
        *((row, "forward_terminal_macro") for row in foundation.active_macros),
    )
    best_relation_rows = None

    for scope, state in ordered_states:
        live = _live_from_state(state)
        state_relation_rows = []
        steps = tuple(getattr(state, "steps", ()))
        is_recorded_best = (
            state.core_id
            == "08792ab6d915aff2247570617aacf14773070704ab53a057dd2c0732df597e72"
            and live.profile["v_cells"] == (
                262, 276, 277, 285, 286, 289, 293, 330, 331,
                339, 340, 343, 347, 370, 493, 501, 601, 609,
            )
            and bool(steps)
            and "acf1cab7fc484af7f8ee60b5e3f3e7ec8f5ccafbd47688fb2137bc0e16a94a22"
            in tuple(getattr(steps[-1], "operation_ids", ()))
            and "7aa9a105213148e9ccab26848ba04da864bf0eb5e59330762cfd302077210751"
            in tuple(getattr(steps[-1], "interaction_ids", ()))
        )
        for operation, kind in operations:
            disposition, effect = _disposition_control(
                live, scope, operation, kind,
            )
            disposition_id = str(disposition["disposition_id"])
            port_ids.append(disposition_id)
            port_hist[str(disposition["disposition"])] += 1
            port_kinds[kind] += 1
            if disposition["disposition"] not in {
                "absent", "support_shadow_only",
            }:
                retained_dispositions[disposition_id] = disposition
            elif kind == "directed_relation" \
                    and disposition["support_shadow_v_cells"]:
                rank = (
                    len(disposition["missing_source_terms"]),
                    -len(disposition["support_shadow_v_cells"]),
                    live.future_id, disposition["operation"], disposition_id,
                )
                if best_shadow is None or rank < best_shadow[0]:
                    best_shadow = (rank, disposition)
            if kind == "directed_relation" and is_recorded_best:
                state_relation_rows.append(disposition)
            if effect is not None:
                _register_effect(effects, effect)
        if state_relation_rows:
            _require(best_relation_rows is None,
                     "recorded best endpoint appeared twice independently")
            best_relation_rows = tuple(state_relation_rows)

        for spec in foundation.transports:
            disposition, rows = _transport_disposition_control(
                live, scope, spec, relations,
            )
            disposition_id = str(disposition["disposition_id"])
            port_ids.append(disposition_id)
            port_hist[str(disposition["disposition"])] += 1
            port_kinds["signed_transport"] += 1
            if disposition["exact_effect_id"] is not None:
                retained_dispositions[disposition_id] = disposition
            for effect in rows:
                _register_effect(effects, effect)

        summaries, attempts, composite_effects = _tier1_controls(
            live, scope, foundation,
        )
        for summary in summaries:
            summary_id = str(summary["summary_id"])
            coverage_ids.append(summary_id)
            covering = tuple(summary["covering_producer_ids"])
            coverage_hist[("covering_producer_present" if covering
                           else "no_covering_producer")] += 1
            if covering:
                retained_coverage[summary_id] = summary
            else:
                rank = (
                    len(summary["missing_transport_sources"]),
                    -len(summary["missing_transport_v_hit_cells"]),
                    summary["source_future_id"], summary["transport_id"],
                    summary["transport_direction_id"], summary_id,
                )
                if best_uncovered is None or rank < best_uncovered[0]:
                    best_uncovered = (rank, summary)
        for attempt in attempts:
            attempt_ids.append(str(attempt["disposition_id"]))
            attempt_hist[str(attempt["disposition"])] += 1
            retained_attempts.append(attempt)
        for effect in composite_effects:
            _register_effect(effects, effect)

    if best_shadow is not None:
        retained_dispositions[str(best_shadow[1]["disposition_id"])] = \
            best_shadow[1]
    if best_uncovered is not None:
        retained_coverage[str(best_uncovered[1]["summary_id"])] = \
            best_uncovered[1]
    disposition_rows = tuple(sorted(
        retained_dispositions.values(), key=lambda row: (
            row["source"], row["kind"], row["operation"],
        ),
    ))
    coverage_rows = tuple(sorted(
        retained_coverage.values(), key=lambda row: (
            row["source_future_id"], row["transport_id"],
            row["transport_direction_id"],
        ),
    ))
    attempt_rows = tuple(sorted(retained_attempts, key=lambda row: (
        row["source_future_id"], row["transport_id"],
        row["transport_direction_id"], row["producer_id"],
    )))
    port_ledger = _census_ledger(
        "port_dispositions", port_ids, len(disposition_rows),
        port_hist, port_kinds,
    )
    coverage_ledger = _census_ledger(
        "tier1_static_coverage_groups", coverage_ids, len(coverage_rows),
        coverage_hist, Counter({"registered_direction_gap": len(coverage_ids)}),
    )
    attempt_ledger = _census_ledger(
        "tier1_covering_producer_attempts", attempt_ids, len(attempt_rows),
        attempt_hist, (Counter({"covering_producer_attempt": len(attempt_ids)})
                       if attempt_ids else Counter()),
    )
    for label, actual, expected in (
        ("port", effect_atlas.port_census.to_data(), port_ledger),
        ("tier1 coverage", effect_atlas.tier1_coverage_census.to_data(),
         coverage_ledger),
        ("tier1 attempt", effect_atlas.tier1_attempt_census.to_data(),
         attempt_ledger),
    ):
        differing = tuple(sorted(
            key for key in set(actual) | set(expected)
            if actual.get(key) != expected.get(key)
        ))
        if differing:
            detail = {key: {
                "producer": actual.get(key), "independent": expected.get(key),
            } for key in differing}
            raise Plan20ApolyCheckError(
                f"producer {label} census ledger differs independently: "
                f"{detail}"
            )
    _require(tuple(row.disposition_id for row in effect_atlas.dispositions)
             == tuple(row["disposition_id"] for row in disposition_rows)
             and tuple(row.summary_id
                       for row in effect_atlas.tier1_coverage_summaries)
             == tuple(row["summary_id"] for row in coverage_rows)
             and tuple(row.disposition_id
                       for row in effect_atlas.tier1_composite_dispositions)
             == tuple(row["disposition_id"] for row in attempt_rows),
             "producer compact witness retention differs independently")
    actual_effects = {row.incidence_id: row for row in effect_atlas.effects}
    _require(set(actual_effects) == set(effects),
             "producer exact-effect incidence set is incomplete")
    for effect_id, expected in effects.items():
        _compare_effect(actual_effects[effect_id], expected)

    missing_by_effect = {
        row["composite_effect_id"]: len(row["missing_transport_sources"])
        for row in attempt_rows if row["composite_effect_id"] is not None
    }
    candidates = list(_candidate_controls(
        effects, foundation, component_campaign, missing_by_effect,
    ))
    actual_candidates = tuple(effect_atlas.candidate_families)
    _require(len(actual_candidates) == len(candidates),
             "producer candidate-family population differs independently")
    for actual, expected in zip(actual_candidates, candidates):
        _require(
            actual.decorated_family_id == expected["decorated_family_id"]
            and actual.component_ids == expected["component_ids"]
            and actual.operation_orbit_id == expected["operation_orbit_id"]
            and actual.operation_kind == expected["operation_kind"]
            and actual.algebraic_family_id == expected["algebraic_family_id"]
            and actual.operation_ids == expected["operation_ids"]
            and actual.effect_ids == expected["effect_ids"]
            and actual.best_effect_id == expected["best_effect_id"]
            and actual.tier == expected["tier"]
            and actual.missing_source_count == expected["missing_source_count"]
            and actual.rank_key == expected["rank_key"],
            "producer component-decorated family/rank differs independently",
        )
    expected_selected = (None if not candidates
                         else candidates[0]["decorated_family_id"])
    _require(effect_atlas.selected_family_id == expected_selected,
             "producer selected another decorated family")

    regression = effect_atlas.best_endpoint_regression
    _require(best_relation_rows is not None and regression is not None,
             "recorded best endpoint regression disappeared")
    full = tuple(row for row in best_relation_rows
                 if row["present_source_count"]
                 == row["required_source_count"])
    partial = tuple(row for row in best_relation_rows
                    if 0 < row["present_source_count"]
                    < row["required_source_count"])
    companions = tuple(sorted({key for row in full
                               for key in row["companion_terms"]}))
    from u3_compiler import compile_columns
    box_count = sum(len(compile_columns()[key[0]].box_cells)
                    for key in companions)
    hits = tuple(sorted({cell for row in full
                         for cell in row["companion_v_hit_cells"]}))
    _require((len(full), len(partial), len(companions), box_count, hits)
             == (12, 12, 8, 8, ())
             and regression.full_existing_port_count == len(full)
             and regression.partial_existing_port_count == len(partial)
             and regression.full_results_with_identical_v_count == 12,
             "best endpoint negative port regression differs independently")

    report: dict[str, object] = {
        "kind": "plan20_apoly_independent_effects", "status": "passed",
        "state_count": len(ordered_states),
        "port_disposition_count": len(port_ids),
        "retained_port_witness_count": len(disposition_rows),
        "tier1_coverage_group_count": len(coverage_ids),
        "tier1_static_producer_check_count": 39 * len(coverage_ids),
        "tier1_attempt_count": len(attempt_ids),
        "exact_effect_count": len(effects),
        "effect_coordinates_replayed": 729 * len(effects),
        "eligible_effect_count": len(tuple(row for row in effects.values()
                                            if row.repaired_v)),
        "candidate_family_count": len(candidates),
        "selected_family_id": expected_selected,
        "port_census_ledger_id": port_ledger["ledger_id"],
        "coverage_census_ledger_id": coverage_ledger["ledger_id"],
        "attempt_census_ledger_id": attempt_ledger["ledger_id"],
        "raw_transport_zero_boundary_count": 0,
        "raw_transport_promoted_count": 0,
        "producer_success_booleans_imported": False,
    }
    report["control_sha256"] = stable_digest(report)
    return _EffectControlContext(
        effects, disposition_rows, coverage_rows, attempt_rows,
        tuple(candidates), report,
    )


def independent_effect_report(
    effect_atlas: object, component_campaign: object,
) -> dict[str, object]:
    """Rebuild complete ledgers, all exact effects, and family ranking."""

    return dict(_effect_control(effect_atlas, component_campaign).report)


def _term_resource_id(term: object) -> str:
    return stable_digest({
        "schema": "plan20_term_resource_v1", "term": _term_data(term),
    })


def _missing_interface_control(
    context: _EffectControlContext,
) -> Mapping[str, object]:
    summaries = context.coverage_summaries
    attempts = context.composite_attempts
    if summaries:
        exactly_closed = {
            (row["source_future_id"], row["transport_id"],
             row["transport_direction_id"])
            for row in attempts if row["composite_effect_id"] is not None
        }
        open_rows = tuple(row for row in summaries if (
            row["source_future_id"], row["transport_id"],
            row["transport_direction_id"],
        ) not in exactly_closed)
        if not open_rows:
            fields = (
                "no_repair_in_frozen_alphabet", None, None, None, None,
                (), (),
                "all_registered_direction_gaps_close_exactly_but_none_repairs_V",
                None, None,
            )
        else:
            summary = min(open_rows, key=lambda row: (
                len(row["missing_transport_sources"]),
                -len(row["missing_transport_v_hit_cells"]),
                row["source_future_id"], row["transport_id"],
                row["transport_direction_id"], row["summary_id"],
            ))
            relevant = tuple(row for row in attempts
                             if row["source_future_id"]
                             == summary["source_future_id"]
                             and row["transport_id"]
                             == summary["transport_id"]
                             and row["transport_direction_id"]
                             == summary["transport_direction_id"])
            absent = tuple(row for row in relevant
                           if row["producer_missing_sources"])
            failures = tuple(row for row in relevant
                             if not row["producer_missing_sources"]
                             and row["composite_effect_id"] is None)
            if absent:
                attempt = min(absent, key=lambda row: (
                    len(row["producer_missing_sources"]),
                    -len(row["producer_source_v_hit_cells"]),
                    row["producer_id"], row["disposition_id"],
                ))
                producer = attempt["producer_id"]
                missing = attempt["producer_missing_sources"]
                shadow = attempt["producer_source_v_hit_cells"]
                reason = attempt["disposition"]
                source_id = attempt["disposition_id"]
            elif failures:
                attempt = min(failures, key=lambda row: (
                    row["disposition"], row["producer_id"],
                    row["disposition_id"],
                ))
                producer = attempt["producer_id"]
                missing = summary["missing_transport_sources"]
                shadow = summary["missing_transport_v_hit_cells"]
                reason = attempt["disposition"]
                source_id = attempt["disposition_id"]
            else:
                _require(not summary["covering_producer_ids"],
                         "covering producer lacks an independent attempt")
                producer = None
                missing = summary["missing_transport_sources"]
                shadow = summary["missing_transport_v_hit_cells"]
                reason = "no_frozen_producer_supplies_missing_sources"
                source_id = summary["summary_id"]
            fields = (
                "registered_direction_source_gap",
                summary["source_future_id"],
                summary["transport_direction_id"], summary["transport_id"],
                producer, tuple(sorted(missing)), tuple(shadow),
                reason, source_id, summary["summary_id"],
            )
    else:
        holes = tuple(row for row in context.dispositions
                      if row["kind"] == "directed_relation"
                      and row["missing_source_terms"])
        if holes:
            row = min(holes, key=lambda value: (
                len(value["missing_source_terms"]),
                0 if value["disposition"] == "one_companion_hole" else 1,
                -len(value["support_shadow_v_cells"]), value["operation"],
                value["source"], value["disposition_id"],
            ))
            fields = (
                "literal_source_hole", row["source"], row["operation"],
                None, None, tuple(sorted(row["missing_source_terms"])),
                tuple(row["support_shadow_v_cells"]), row["disposition"],
                row["disposition_id"], None,
            )
        else:
            shadows = tuple(row for row in context.dispositions
                            if row["kind"] == "directed_relation"
                            and row["support_shadow_v_cells"])
            if shadows:
                row = min(shadows, key=lambda value: (
                    -len(value["support_shadow_v_cells"]), value["operation"],
                    value["source"], value["disposition_id"],
                ))
                fields = (
                    "support_shadow_only", row["source"], row["operation"],
                    None, None, (), tuple(row["support_shadow_v_cells"]),
                    row["disposition"], row["disposition_id"], None,
                )
            else:
                fields = (
                    "no_repair_in_frozen_alphabet", None, None, None, None,
                    (), (),
                    "complete census contains no exact repair and no typed source shadow",
                    None, None,
                )
    (kind, source, operation, transport, producer, missing_terms,
     shadow_cells, reason, source_id, coverage_summary_id) = fields
    missing_ids = tuple(sorted(_term_resource_id(row)
                               for row in missing_terms))
    payload: dict[str, object] = {
        "schema": "plan20_smallest_missing_interface_v2",
        "disposition_kind": kind, "source_future_id": source,
        "operation_id": operation, "transport_id": transport,
        "producer_id": producer, "missing_term_ids": list(missing_ids),
        "missing_terms": [_term_data(row) for row in missing_terms],
        "support_shadow_cells": list(shadow_cells), "reason": reason,
        "source_disposition_id": source_id,
        "coverage_summary_id": coverage_summary_id,
    }
    return {**payload, "interface_id": stable_digest(payload)}


def _independent_snapshot(state: object) -> Mapping[str, object]:
    coordinate = getattr(state, "coordinate_result", None) or state
    live = _live_from_state(coordinate)
    from plan19_apoly_check import _dense_sum, _sparse_dense, _target_dense
    from u3_anchor import fixed_anchor

    tensor_boundary = tuple(a - b for a, b in zip(
        _dense_sum(witness for witness, _ in live.rows), _target_dense(),
    ))
    _require(tensor_boundary == _sparse_dense(coordinate.boundary_entries),
             "microclosure state changed its exact tensor boundary")

    anchor = set(fixed_anchor().indices)
    term_owners = tuple(sorted((witness.term_key, owners)
                               for witness, owners in live.rows))
    anchor_payload = [[witness.term_sha256, list(owners)]
                      for witness, owners in live.rows
                      if witness.column in anchor]
    return {
        "algebraic_future_id": live.future_id,
        "certificate_state_id": coordinate.state_id,
        "term_owners": term_owners,
        "term_owner_sha256": stable_digest({
            "schema": "plan20_exact_term_owner_state_v1",
            "rows": [[_term_data(term), list(owners)]
                     for term, owners in term_owners],
        }),
        "boundary_sha256": stable_digest({
            "schema": "plan20_exact_open_boundary_v1",
            "entries": [list(row) for row in coordinate.boundary_entries],
        }),
        "anchor_sha256": stable_digest({
            "schema": "plan20_live_sealed_anchor_v1",
            "columns": sorted(anchor), "live": anchor_payload,
        }),
        "V": live.profile["v_cells"], "U0": live.profile["u0_cells"],
        "U1": live.profile["u1_cells"],
        "flexible_sha256": stable_digest({
            "schema": "plan20_live_flexible_trace_v1",
            "multiplicities": list(live.profile[
                "flexible_multiplicities"
            ]),
        }),
        "nonlinear_sha256": stable_digest({
            "schema": "plan20_live_nonlinear_trace_v1",
            "residuals": [_fraction_data(row) for row in
                          live.profile["nonlinear_residuals"]],
        }),
        "weight": len(live.rows), "peak_weight": live.peak_weight,
        "target_kind": ("M3" if not coordinate.boundary_entries
                         else "M3_plus_BC"),
    }


@dataclass(frozen=True)
class _CheckSearchOperation:
    operation_id: str
    required: tuple[object, ...]
    produced: tuple[object, ...]
    kind: str
    literal: object | None
    constituent_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class _CheckSearchNode:
    live: _IndependentLive
    origin_ids: tuple[str, ...]
    family_use_count: int
    causal_colors: tuple[str, ...]
    selected_operation_id: str | None
    closer_operation_ids: tuple[str, ...]
    provenance_ids: tuple[str, ...]
    continuation_id: str


def _search_snapshot_from_live(live: _IndependentLive) -> Mapping[str, object]:
    from u3_anchor import fixed_anchor

    anchor = set(fixed_anchor().indices)
    term_owners = tuple(sorted((witness.term_key, owners)
                               for witness, owners in live.rows))
    term_owner_sha = stable_digest({
        "schema": "plan20_exact_term_owner_state_v1",
        "rows": [[_term_data(term), list(owners)]
                 for term, owners in term_owners],
    })
    boundary_sha = stable_digest({
        "schema": "plan20_exact_open_boundary_v1",
        "entries": [list(row) for row in live.core.boundary_entries],
    })
    anchor_sha = stable_digest({
        "schema": "plan20_live_sealed_anchor_v1",
        "columns": sorted(anchor),
        "live": [[witness.term_sha256, list(owners)]
                 for witness, owners in live.rows
                 if witness.column in anchor],
    })
    flexible_sha = stable_digest({
        "schema": "plan20_live_flexible_trace_v1",
        "multiplicities": list(live.profile["flexible_multiplicities"]),
    })
    nonlinear_sha = stable_digest({
        "schema": "plan20_live_nonlinear_trace_v1",
        "residuals": [_fraction_data(row)
                      for row in live.profile["nonlinear_residuals"]],
    })
    defect_sha = stable_digest({
        "schema": "plan20_exact_defect_state_v1",
        "V": list(live.profile["v_cells"]),
        "U0": list(live.profile["u0_cells"]),
        "U1": list(live.profile["u1_cells"]),
        "flexible_sha256": flexible_sha,
        "nonlinear_sha256": nonlinear_sha,
    })
    return {
        "term_owners": term_owners, "term_owner_sha256": term_owner_sha,
        "boundary_sha256": boundary_sha, "anchor_sha256": anchor_sha,
        "defect_sha256": defect_sha,
        "V": live.profile["v_cells"], "U0": live.profile["u0_cells"],
        "U1": live.profile["u1_cells"], "weight": len(live.rows),
        "peak_weight": live.peak_weight,
    }


def _search_continuation_id(
    live: _IndependentLive, component_id: str, family_id: str,
    family_use_count: int, causal_colors: Sequence[str],
    selected_operation_id: str | None, closer_ids: Sequence[str],
) -> str:
    snapshot = _search_snapshot_from_live(live)
    payload = {
        "schema": "plan20_microclosure_continuation_v1",
        "algebraic_future_id": live.future_id,
        "component_id": component_id, "family_id": family_id,
        "family_use_count": family_use_count,
        "companion_obligation_ids": [],
        "selected_operation_id": selected_operation_id,
        "closer_operation_ids": list(sorted(set(closer_ids))),
        "term_owner_sha256": snapshot["term_owner_sha256"],
        "boundary_sha256": snapshot["boundary_sha256"],
        "anchor_sha256": snapshot["anchor_sha256"],
        "defect_sha256": snapshot["defect_sha256"],
        "weight": snapshot["weight"], "peak_weight": snapshot["peak_weight"],
    }
    return stable_digest(payload)


def _search_operations(
    candidate: Mapping[str, object], context: _EffectControlContext,
) -> tuple[Mapping[str, _CheckSearchOperation],
           Mapping[str, _CheckSearchOperation]]:
    foundation = _foundation_control()
    literal = {}
    for row in foundation.relations:
        literal[row.directed_id] = _CheckSearchOperation(
            row.directed_id, _term_key_rows(row.required_terms),
            _term_key_rows(row.produced_terms), "directed_relation", row,
        )
    for row in foundation.terminal_shelf:
        literal[row.terminal_id] = _CheckSearchOperation(
            row.terminal_id, (row.seed_term.term_key,),
            _term_key_rows(row.endpoint_terms),
            "forward_terminal_macro", row,
        )
    parts = {}
    for effect in context.effects.values():
        if effect.operation_kind == "tier1_producer_transport_composite":
            parts[effect.operation_id] = (
                effect.producer_id, effect.transport_direction_id,
            )
    if parts:
        from plan19_apoly_check import _transform_witness
        from u3_plan17_orbits import derive_root_stabilizer

        by_sides = {}
        for operation_id, operation in literal.items():
            by_sides[(operation.required, operation.produced)] = operation_id

        def literal_image(operation_id: str, action: object) -> str:
            operation = literal[operation_id]
            _, _, required_rows, produced_rows, _ = _operation_fields(
                operation.literal,
                ("directed_relation" if hasattr(operation.literal,
                                                  "directed_id")
                 else "forward_terminal_macro"),
            )
            required = tuple(sorted(
                (_transform_witness(row, action) for row in required_rows),
                key=lambda row: row.term_key,
            ))
            produced = tuple(sorted(
                (_transform_witness(row, action) for row in produced_rows),
                key=lambda row: row.term_key,
            ))
            image = by_sides.get((_term_key_rows(required),
                                  _term_key_rows(produced)))
            _require(image is not None,
                     "selected composite factor left literal shelves")
            return image

        for _, (producer_id, direction_id) in tuple(parts.items()):
            for action in derive_root_stabilizer():
                producer_image = literal_image(producer_id, action)
                direction_image = literal_image(direction_id, action)
                image_id = stable_digest({
                    "schema": "plan20_tier1_composite_operation_v1",
                    "producer": producer_image,
                    "transport": direction_image,
                    "missing_source_supplied": True,
                })
                parts.setdefault(image_id, (producer_image, direction_image))
    selected = {}
    for operation_id in candidate["operation_ids"]:
        if operation_id in literal:
            operation = literal[operation_id]
            selected[operation_id] = _CheckSearchOperation(
                operation_id, operation.required, operation.produced,
                "selected_family", operation.literal,
            )
            continue
        _require(operation_id in parts,
                 "selected composite lacks independent literal factors")
        producer_id, direction_id = parts[operation_id]
        producer = literal[producer_id]
        direction = literal[direction_id]
        coefficients: Counter[object] = Counter()
        for key in producer.required:
            coefficients[key] -= 1
        for key in producer.produced:
            coefficients[key] += 1
        for key in direction.required:
            coefficients[key] -= 1
        for key in direction.produced:
            coefficients[key] += 1
        _require(all(value in {-1, 0, 1}
                     for value in coefficients.values()),
                 "independent composite side is not set-valued")
        selected[operation_id] = _CheckSearchOperation(
            operation_id,
            tuple(sorted(key for key, value in coefficients.items()
                         if value == -1)),
            tuple(sorted(key for key, value in coefficients.items()
                         if value == 1)),
            "selected_family", None, (producer_id, direction_id),
        )
    closers = {
        operation_id: operation for operation_id, operation in literal.items()
        if operation.kind == "directed_relation"
        and operation_id not in set(candidate["operation_ids"])
    }
    return selected, closers


def _selected_family_control(
    family: object, candidate: Mapping[str, object],
    context: _EffectControlContext, component_campaign: object,
) -> tuple[Mapping[str, _CheckSearchOperation],
           Mapping[str, _CheckSearchOperation]]:
    """Rebuild the selected operation action table from literal sides."""

    from u3_plan17_orbits import (
        derive_root_stabilizer, symmetry_id, transform_term_key,
    )

    selected, closers = _search_operations(candidate, context)
    foundation = _foundation_control()
    literal_specs = {}
    for row, kind in (
        *((row, "directed_relation") for row in foundation.relations),
        *((row, "forward_terminal_macro")
          for row in foundation.terminal_shelf),
    ):
        operation_id, _, required, produced, _ = _operation_fields(row, kind)
        literal_specs[operation_id] = (required, produced)
    literal_by_sides = {
        (_term_key_rows(required), _term_key_rows(produced)): operation_id
        for operation_id, (required, produced) in literal_specs.items()
    }
    _require(len(literal_specs) == (len(foundation.relations)
                                    + len(foundation.terminal_shelf))
             and len(literal_by_sides) == len(literal_specs),
             "literal shelf does not identify exact operation sides")

    def literal_image(operation_id: str, action: object) -> str:
        sides_rows = literal_specs.get(operation_id)
        _require(sides_rows is not None,
                 "selected action table names a nonliteral constituent")
        required, produced = sides_rows
        sides = (
            tuple(sorted(transform_term_key(term.term_key, action)
                         for term in required)),
            tuple(sorted(transform_term_key(term.term_key, action)
                         for term in produced)),
        )
        image = literal_by_sides.get(sides)
        _require(image is not None,
                 "literal action image left the frozen shelves")
        return image

    actions = tuple(sorted(
        ((symmetry_id(action), action) for action in derive_root_stabilizer()),
        key=lambda row: row[0],
    ))
    action_ids = tuple(row[0] for row in actions)
    _require(action_ids == family.hroot_action_ids,
             "selected family reports another root-stabilizer action set")
    image_rows = []
    action_rows = []
    selected_ids = set(selected)
    for action_id, action in actions:
        images = []
        for operation_id in sorted(selected):
            operation = selected[operation_id]
            if operation.constituent_ids:
                _require(len(operation.constituent_ids) == 2,
                         "tier-1 selected operation lost its two factors")
                producer_id, transport_id = operation.constituent_ids
                image_id = stable_digest({
                    "schema": "plan20_tier1_composite_operation_v1",
                    "producer": literal_image(producer_id, action),
                    "transport": literal_image(transport_id, action),
                    "missing_source_supplied": True,
                })
            else:
                image_id = literal_image(operation_id, action)
            _require(image_id in selected_ids,
                     "selected operation family is not H_root-closed")
            images.append(image_id)
            image_rows.append((action_id, operation_id, image_id))
        _require(set(images) == selected_ids,
                 "one selected-family action is not a permutation")
        action_rows.append((action_id, tuple(sorted(images))))

    components = {row.component_id: row
                  for row in component_campaign.tied_components}
    component_id = candidate["component_ids"][0]
    _require(component_id in components,
             "selected family names an absent economy component")
    image_rows_tuple = tuple(sorted(image_rows))
    component_digest = stable_digest({
        "schema": "plan20_selected_component_binding_v3",
        "component": components[component_id].to_data(),
        "campaign_sha256": component_campaign.campaign_sha256,
        "selected_family_id": candidate["decorated_family_id"],
        "operation_action_image_rows": [list(row)
                                         for row in image_rows_tuple],
    })
    payload = {
        "schema": "plan20_hroot_saturated_selected_family_v1",
        "component_id": component_id,
        "family_id": candidate["decorated_family_id"],
        "operation_ids": list(candidate["operation_ids"]),
        "effect_ids": list(candidate["effect_ids"]),
        "hroot_action_ids": list(action_ids),
        "action_operation_rows": [
            [action_id, list(operation_ids)]
            for action_id, operation_ids in sorted(action_rows)
        ],
        "operation_action_image_rows": [list(row)
                                          for row in image_rows_tuple],
        "component_digest": component_digest,
    }
    expected = {
        **payload, "family_digest": stable_digest(payload),
        "hroot_saturated": True,
    }
    _require(family.to_data() == expected,
             "selected-family action images or digest differ independently")
    return selected, closers


def _apply_search_operation(
    live: _IndependentLive, operation: _CheckSearchOperation,
    context: _EffectControlContext,
) -> tuple[_IndependentLive | None, str]:
    matching = tuple(row for row in context.effects.values()
                     if row.source_future_id == live.future_id
                     and row.operation_id == operation.operation_id)
    if matching:
        _require(len({row.result_future_id for row in matching}) == 1,
                 "selected source/operation has two independent results")
        return matching[0].result_live, "applied"
    if operation.literal is None:
        return None, "exact_selected_occurrence_absent"
    kind = ("directed_relation" if hasattr(operation.literal, "directed_id")
            else "forward_terminal_macro")
    effect, reason = _apply_independent_operation(
        live, operation.literal, kind,
    )
    return (None if effect is None else effect.result_live), reason


def _critical_pair_payload(
    *, component_id: str, family_id: str, edge: object,
    economy: _CheckSearchOperation, repair: _CheckSearchOperation,
    source: _IndependentLive,
    closers: Mapping[str, _CheckSearchOperation],
    context: _EffectControlContext, maximum_weight: int,
) -> Mapping[str, object]:
    """Replay one economy/repair pair without trusting its producer row."""

    economy_required, economy_produced = (set(economy.required),
                                           set(economy.produced))
    repair_required, repair_produced = (set(repair.required),
                                         set(repair.produced))
    if repair_required & economy_produced:
        structural = "product_consuming"
    elif repair_produced & economy_required:
        structural = "precursor_producing"
    elif economy_required & repair_required:
        structural = "overlapping_unjoined"
    else:
        structural = "disjoint_commuting"

    def replay(
        order: Sequence[_CheckSearchOperation],
    ) -> tuple[_IndependentLive | None, str]:
        current = source
        for operation in order:
            next_live, reason = _apply_search_operation(
                current, operation, context,
            )
            if next_live is None:
                return None, reason
            if (len(next_live.rows) > maximum_weight
                    or next_live.peak_weight > maximum_weight):
                return None, "positive_expansion_frontier"
            current = next_live
        return current, "applied"

    if structural == "product_consuming":
        orders = ((economy, repair),)
    elif structural == "precursor_producing":
        orders = ((repair, economy),)
    elif structural == "overlapping_unjoined":
        orders = ((economy,), (repair,))
    else:
        orders = ((economy, repair), (repair, economy))
    branches: list[tuple[tuple[str, ...], _IndependentLive]] = []
    failures = []
    for order in orders:
        result, reason = replay(order)
        if result is None:
            failures.append(reason)
        else:
            branches.append((tuple(row.operation_id for row in order), result))

    pair_class = structural
    closing_ids: set[str] = set()
    canonical_join = None
    if structural == "disjoint_commuting":
        if len(branches) != 2:
            pair_class = "collision"
        else:
            futures = {row[1].future_id for row in branches}
            if len(futures) == 1:
                canonical_join = next(iter(futures))
            else:
                pair_class = "overlapping_unjoined"
    elif structural == "overlapping_unjoined" and len(branches) == 2:
        join_rows = []
        for _, branch in branches:
            joins = {}
            for closer_id in sorted(closers):
                result, _ = _apply_search_operation(
                    branch, closers[closer_id], context,
                )
                if result is None or len(result.rows) > maximum_weight \
                        or result.peak_weight > maximum_weight:
                    continue
                joins.setdefault(result.future_id, (result, closer_id))
            join_rows.append(joins)
        common = (set(join_rows[0]) & set(join_rows[1])
                  if len(join_rows) == 2 else set())
        if common:
            canonical_join = min(common)
            joined = (join_rows[0][canonical_join],
                      join_rows[1][canonical_join])
            closing_ids.update((joined[0][1], joined[1][1]))
            pair_class = "overlapping_joinable"
            branches = [
                (operations + (joined[index][1],), joined[index][0])
                for index, (operations, _) in enumerate(branches)
            ]
    if not branches:
        pair_class = "collision"
    exact_replay = bool(branches) and not failures
    branch_operations = tuple(row[0] for row in branches)
    branch_futures = tuple(row[1].future_id for row in branches)
    if pair_class in {"product_consuming", "precursor_producing"}:
        canonical_join = None
    if pair_class == "collision" and not branches:
        branch_operations = ((orders[0][0].operation_id,),)
        branch_futures = (source.future_id,)
    payload: dict[str, object] = {
        "schema": "plan20_critical_pair_v1",
        "component_id": component_id, "family_id": family_id,
        "economy_edge_id": edge.edge_id,
        "repair_operation_id": repair.operation_id,
        "pair_class": pair_class,
        "branch_operation_ids": [list(row) for row in branch_operations],
        "branch_result_future_ids": list(branch_futures),
        "closing_operation_ids": list(sorted(closing_ids)),
        "exact_replay": exact_replay,
        "canonical_join_future_id": canonical_join,
    }
    return {**payload, "pair_id": stable_digest(payload)}


def _critical_pairs_control(
    microclosure: object, candidate: Mapping[str, object],
    context: _EffectControlContext, component_campaign: object,
    selected: Mapping[str, _CheckSearchOperation],
    closers: Mapping[str, _CheckSearchOperation],
) -> int:
    """Reconstruct the declared economy parents, both orders, and joins."""

    family = microclosure.family_certificate
    component_id = candidate["component_ids"][0]
    component = next(row for row in component_campaign.tied_components
                     if row.component_id == component_id)
    global_edges = {row.edge_id: row
                    for row in component_campaign.global_replay.accepted_edges}
    states = {row.future_id: row
              for row in component_campaign.global_replay.retained_states}
    relations = {row.directed_id: row
                 for row in _foundation_control().relations}
    endpoint_ids = set(component.endpoint_future_ids)
    economy_ids = set(component.economy_operation_ids)
    economy_edges = tuple(sorted((
        global_edges[edge_id] for edge_id in component.dag_edge_ids
        if (global_edges[edge_id].result_future_id in endpoint_ids
            and global_edges[edge_id].directed_relation_id in economy_ids
            and global_edges[edge_id].source_weight == 28
            and global_edges[edge_id].result_weight == 25)
    ), key=lambda row: row.edge_id))
    _require(economy_edges
             and {row.result_future_id for row in economy_edges}
             == endpoint_ids,
             "independent critical-pair locus lost an economy parent")
    maximum_weight = (microclosure.cursor.maximum_weight
                      if microclosure.cursor is not None else 32)
    expected = []
    for edge in economy_edges:
        relation = relations.get(edge.directed_relation_id)
        _require(relation is not None
                 and _term_key_rows(relation.required_terms)
                 == edge.required_terms
                 and _term_key_rows(relation.produced_terms)
                 == edge.produced_terms,
                 "critical economy edge differs from its literal relation")
        economy = _CheckSearchOperation(
            edge.directed_relation_id, edge.required_terms,
            edge.produced_terms, "economy", relation,
        )
        source = _live_from_state(states[edge.source_future_id])
        endpoint, reason = _apply_search_operation(source, economy, context)
        _require(endpoint is not None and reason == "applied"
                 and endpoint.future_id == edge.result_future_id,
                 "critical economy edge fails independent replay")
        for repair_id in sorted(selected):
            expected.append(_critical_pair_payload(
                component_id=component_id, family_id=family.family_id,
                edge=edge, economy=economy, repair=selected[repair_id],
                source=source, closers=closers, context=context,
                maximum_weight=maximum_weight,
            ))
    expected.sort(key=lambda row: row["pair_id"])
    _require([row.to_data() for row in microclosure.critical_pairs] == expected,
             "critical-pair orders, collisions, or joins differ independently")
    return len(expected)


def _source_provenance_control(state: object) -> tuple[str, ...]:
    values = {state.state_id}
    for name in ("demand_ids", "teacher_ids", "interaction_ids", "path_ids"):
        values.update(getattr(state, name, ()))
    for step in getattr(state, "steps", ()):
        values.update(getattr(step, "operation_ids", ()))
        values.update(getattr(step, "interaction_ids", ()))
    return tuple(sorted(values))


def _proposal_control(
    source: _CheckSearchNode, operation_id: str, role: str, level: int,
) -> Mapping[str, object]:
    payload: dict[str, object] = {
        "schema": "plan20_microclosure_proposal_v1",
        "source_continuation_id": source.continuation_id,
        "operation_id": operation_id, "role": role, "level": level,
        "source_family_use_count": source.family_use_count,
        "source_obligation_ids": [],
    }
    return {
        **payload, "source_causal_colors": list(source.causal_colors),
        "proposal_id": stable_digest(payload),
    }


def _merge_check_nodes(
    left: _CheckSearchNode, right: _CheckSearchNode,
) -> _CheckSearchNode:
    _require(left.continuation_id == right.continuation_id
             and left.live.rows == right.live.rows,
             "independent search tried to merge unequal continuations")
    return _CheckSearchNode(
        left.live, tuple(sorted(set(left.origin_ids) | set(right.origin_ids))),
        left.family_use_count,
        tuple(sorted(set(left.causal_colors) | set(right.causal_colors))),
        left.selected_operation_id, left.closer_operation_ids,
        tuple(sorted(set(left.provenance_ids) | set(right.provenance_ids))),
        left.continuation_id,
    )


def _replay_search_schedule(
    microclosure: object, candidate: Mapping[str, object],
    context: _EffectControlContext,
) -> Mapping[str, object]:
    """Independently replay the frozen three-level one-family scheduler."""

    from plan20_records import MAX_ATTEMPTS, MAX_STATES, MAX_WEIGHT

    family = microclosure.family_certificate
    selected, closers = _search_operations(candidate, context)
    critical_sets: dict[str, set[str]] = defaultdict(set)
    for row in microclosure.critical_pairs:
        branch_ids = {operation_id for branch in row.branch_operation_ids
                      for operation_id in branch}
        _require(set(row.closing_operation_ids) <= branch_ids,
                 "critical-pair closer is absent from its replay branch")
        legal_after_repair = set()
        for branch in row.branch_operation_ids:
            if row.repair_operation_id not in branch:
                continue
            _require(branch.count(row.repair_operation_id) == 1,
                     "critical-pair branch repeats the selected repair")
            repair_index = branch.index(row.repair_operation_id)
            legal_after_repair.update(branch[repair_index + 1:])
        _require(legal_after_repair <= set(closers),
                 "critical-pair suffix escaped the closer alphabet")
        critical_sets[row.repair_operation_id].update(legal_after_repair)
    critical_closers = {
        repair_id: frozenset(operation_ids)
        for repair_id, operation_ids in critical_sets.items()
    }
    if microclosure.cursor is None:
        maximum_attempts, maximum_states, maximum_weight = (
            MAX_ATTEMPTS, MAX_STATES, MAX_WEIGHT,
        )
    else:
        maximum_attempts = microclosure.cursor.maximum_attempts
        maximum_states = microclosure.cursor.maximum_states
        maximum_weight = microclosure.cursor.maximum_weight
    retained: dict[str, _CheckSearchNode] = {}
    origins = tuple(sorted(microclosure.origins,
                           key=lambda row: row.origin_id))
    for origin in origins:
        _require(origin.source_provenance_ids
                 == _source_provenance_control(origin.state),
                 "origin source provenance differs independently")
        live = _live_from_state(origin.state)
        continuation = _search_continuation_id(
            live, family.component_id, family.family_id, 0, (), None, (),
        )
        provenance = stable_digest({
            "schema": "plan20_microclosure_root_provenance_v1",
            "future": live.future_id, "component": family.component_id,
            "origin": origin.origin_id,
        })
        node = _CheckSearchNode(
            live, (origin.origin_id,), 0, (), None, (), (provenance,),
            continuation,
        )
        retained[continuation] = (
            node if continuation not in retained
            else _merge_check_nodes(retained[continuation], node)
        )
    _require(retained and len(retained) <= maximum_states,
             "independent root frontier exceeds state cap")
    frontier = tuple(retained[key] for key in sorted(retained))
    attempts = 0
    histogram: Counter[str] = Counter()
    outcomes = []
    expected_cursor = None
    for level in range(3):
        proposals = []
        for node in sorted(frontier, key=lambda row: row.continuation_id):
            live_keys = {witness.term_key for witness, _ in node.live.rows}
            if node.family_use_count == 0:
                for operation in selected.values():
                    if set(operation.required) <= live_keys:
                        proposals.append(_proposal_control(
                            node, operation.operation_id,
                            "selected_family", level,
                        ))
            elif len(node.closer_operation_ids) < 2:
                selected_operation = selected[node.selected_operation_id]
                for operation in closers.values():
                    if operation.operation_id in node.closer_operation_ids:
                        continue
                    reasons = []
                    if set(operation.required) & set(
                            selected_operation.produced):
                        reasons.append("consumes_selected_product")
                    if operation.operation_id in critical_closers.get(
                            node.selected_operation_id, frozenset()):
                        reasons.append("declared_critical_pair_closer")
                    if reasons and set(operation.required) <= live_keys:
                        colored = _CheckSearchNode(
                            node.live, node.origin_ids, node.family_use_count,
                            tuple(sorted(set(node.causal_colors)
                                         | set(reasons))),
                            node.selected_operation_id,
                            node.closer_operation_ids, node.provenance_ids,
                            node.continuation_id,
                        )
                        proposals.append(_proposal_control(
                            colored, operation.operation_id,
                            "causal_closer", level,
                        ))
        schedule = tuple(sorted(proposals, key=lambda row: (
            row["source_continuation_id"], row["role"],
            row["operation_id"], row["proposal_id"],
        )))
        if not schedule:
            break
        source_by_id = {row.continuation_id: row for row in frontier}
        next_frontier: dict[str, _CheckSearchNode] = {}
        for index, proposal in enumerate(schedule):
            if attempts >= maximum_attempts:
                expected_cursor = (
                    "attempt_cap", schedule, index, proposal, frontier,
                )
                break
            source = source_by_id[proposal["source_continuation_id"]]
            operation = (selected[proposal["operation_id"]]
                         if proposal["role"] == "selected_family"
                         else closers[proposal["operation_id"]])
            result, reason = _apply_search_operation(
                source.live, operation, context,
            )
            if result is None:
                attempts += 1
                histogram[reason] += 1
                outcomes.append((proposal["proposal_id"], reason))
                continue
            if len(result.rows) > maximum_weight \
                    or result.peak_weight > maximum_weight:
                attempts += 1
                histogram["positive_expansion_frontier"] += 1
                outcomes.append((proposal["proposal_id"],
                                 "positive_expansion_frontier"))
                continue
            if proposal["role"] == "selected_family":
                colors = tuple(sorted({
                    *("selected_product:" + _term_resource_id(row)
                      for row in operation.produced),
                    "selected_family_applied",
                }))
                selected_id = operation.operation_id
                closer_ids = ()
            else:
                selected_operation = selected[source.selected_operation_id]
                reasons = []
                if set(operation.required) & set(selected_operation.produced):
                    reasons.append("consumes_selected_product")
                if operation.operation_id in critical_closers.get(
                        source.selected_operation_id, frozenset()):
                    reasons.append("declared_critical_pair_closer")
                colors = tuple(sorted(set(source.causal_colors)
                                      | set(reasons)))
                selected_id = source.selected_operation_id
                closer_ids = tuple(sorted({*source.closer_operation_ids,
                                           operation.operation_id}))
            continuation = _search_continuation_id(
                result, family.component_id, family.family_id, 1, colors,
                selected_id, closer_ids,
            )
            child = _CheckSearchNode(
                result, source.origin_ids, 1, colors, selected_id,
                closer_ids,
                tuple(sorted({*source.provenance_ids,
                              proposal["proposal_id"]})), continuation,
            )
            old = retained.get(continuation)
            if old is None and len(retained) >= maximum_states:
                expected_cursor = (
                    "retained_state_cap", schedule, index, proposal, frontier,
                )
                break
            attempts += 1
            if old is None:
                retained[continuation] = child
                merged = child
                disposition = "accepted_new"
            else:
                merged = _merge_check_nodes(old, child)
                retained[continuation] = merged
                disposition = "accepted_duplicate_continuation"
            next_frontier[continuation] = (
                merged if continuation not in next_frontier else
                _merge_check_nodes(next_frontier[continuation], merged)
            )
            histogram[disposition] += 1
            outcomes.append((proposal["proposal_id"], disposition))
        if expected_cursor is not None:
            break
        frontier = tuple(next_frontier[key] for key in sorted(next_frontier))

    actual_nodes = {row.continuation_id: row
                    for row in microclosure.retained_nodes}
    _require(set(actual_nodes) == set(retained),
             "microclosure omitted or invented a scheduled continuation")
    for continuation, expected in retained.items():
        actual = actual_nodes[continuation]
        actual_live = _live_from_state(
            getattr(actual.state, "coordinate_result", None) or actual.state
        )
        _require(actual_live.rows == expected.live.rows
                 and actual.origin_ids == expected.origin_ids
                 and actual.family_use_count == expected.family_use_count
                 and not actual.companion_obligation_ids
                 and actual.causal_colors == expected.causal_colors
                 and actual.selected_operation_id
                 == expected.selected_operation_id
                 and actual.closer_operation_ids
                 == expected.closer_operation_ids
                 and actual.provenance_ids == expected.provenance_ids,
                 "retained continuation transition differs independently")
    _require(microclosure.attempt_count == attempts
             and dict(microclosure.disposition_histogram) == dict(histogram),
             "microclosure attempt schedule/outcomes differ independently")

    if expected_cursor is None:
        _require(microclosure.cursor is None,
                 "completed independent schedule gained a cursor")
    else:
        _require(microclosure.cursor is not None,
                 "capped independent schedule omitted its inclusive cursor")
        stop, schedule, index, proposal, frozen_frontier = expected_cursor
        cursor = microclosure.cursor
        continuation_ids = tuple(sorted(retained))
        source_rows = tuple(sorted(
            (row.continuation_id, row.origin_ids, row.causal_colors)
            for row in frozen_frontier
        ))
        retained_rows = tuple(
            (key, retained[key].origin_ids, retained[key].causal_colors)
            for key in continuation_ids
        )
        _require(
            cursor.stop_reason == stop and cursor.next_index == index
            and cursor.cumulative_attempt_count == attempts
            and cursor.next_proposal == proposal
            and cursor.source_frontier_sha256 == stable_digest([
                [row, list(origins), list(colors)]
                for row, origins, colors in source_rows
            ])
            and cursor.retained_state_sha256 == stable_digest([
                [row, list(origins), list(colors)]
                for row, origins, colors in retained_rows
            ])
            and cursor.schedule_sha256
            == stable_digest(list(schedule))
            and cursor.processed_outcome_sha256
            == stable_digest([list(row) for row in outcomes])
            and cursor.next_family_use_count
            == proposal["source_family_use_count"]
            and cursor.next_companion_obligation_ids == ()
            and cursor.next_causal_colors
            == tuple(proposal["source_causal_colors"])
            and cursor.maximum_closers == 2
            and cursor.maximum_family_uses == 1
            and cursor.checkpoint_state_count == len(retained)
            and cursor.checkpoint_continuation_ids
            == continuation_ids[-min(16, len(continuation_ids)):]
            and cursor.cap_triggering_proposal_uncommitted,
            "inclusive cursor prefix differs independently",
        )
    return {
        "attempt_count": attempts,
        "retained_state_count": len(retained),
        "cursor_present": expected_cursor is not None,
        "disposition_histogram": dict(sorted(histogram.items())),
    }


def independent_search_report(
    microclosure: object, effect_atlas: object, component_campaign: object,
    *, effect_context: _EffectControlContext | None = None,
) -> dict[str, object]:
    """Check the no-family conclusion or every retained positive certificate."""

    context = (effect_context if effect_context is not None
               else _effect_control(effect_atlas, component_campaign))
    candidates = context.candidate_rows
    schedule_control: Mapping[str, object] | None = None
    if not candidates:
        expected_interface = _missing_interface_control(context)
        actual_interface = microclosure.smallest_missing_interface
        expected_binding = stable_digest({
            "schema": "plan20_no_family_complete_census_binding_v1",
            "component_campaign_sha256": component_campaign.campaign_sha256,
            "effect_atlas_sha256": effect_atlas.atlas_sha256,
        })
        _require(
            microclosure.status == "complete_no_eligible_family"
            and microclosure.selected_component_id is None
            and microclosure.selected_family_id is None
            and microclosure.family_certificate is None
            and not microclosure.critical_pairs and not microclosure.origins
            and not microclosure.retained_rows
            and microclosure.attempt_count == 0
            and microclosure.cursor is None
            and microclosure.tradeoff_frontier is None
            and not microclosure.support_feasible_hooks
            and actual_interface is not None
            and actual_interface.to_data() == expected_interface
            and microclosure.input_binding_sha256 == expected_binding,
            "producer no-family search/H disposition differs independently",
        )
        mode = "complete_no_eligible_family"
        state_count = pair_count = 0
    else:
        selected = candidates[0]
        family = microclosure.family_certificate
        _require(
            microclosure.selected_component_id
            == selected["component_ids"][0]
            and microclosure.selected_family_id
            == selected["decorated_family_id"]
            and family is not None
            and family.component_id == microclosure.selected_component_id
            and family.family_id == microclosure.selected_family_id
            and family.operation_ids == selected["operation_ids"]
            and family.effect_ids == selected["effect_ids"],
            "positive search selected another component/family incidence set",
        )
        selected_operations, closer_operations = _selected_family_control(
            family, selected, context, component_campaign,
        )
        controlled_pair_count = _critical_pairs_control(
            microclosure, selected, context, component_campaign,
            selected_operations, closer_operations,
        )
        schedule_control = _replay_search_schedule(
            microclosure, selected, context,
        )
        expected_positive_binding = stable_digest({
            "schema": "plan20_live_selected_microclosure_binding_v1",
            "component_campaign_sha256": component_campaign.campaign_sha256,
            "effect_atlas_sha256": effect_atlas.atlas_sha256,
            "family_digest": family.family_digest,
        })
        _require(microclosure.input_binding_sha256
                 == expected_positive_binding,
                 "positive microclosure input binding differs independently")
        effects = context.effects
        origin_ids = set()
        origin_effect_ids = set()
        from u3_plan17_orbits import symmetry_id
        from u3_symmetry import U3Symmetry
        identity_action_id = symmetry_id(U3Symmetry.identity())
        for origin in microclosure.origins:
            _require(set(origin.seed_effect_ids) <= set(effects),
                     "microclosure origin names an absent exact effect")
            _require(origin.component_id == family.component_id
                     and origin.source_future_id
                     in {effects[row].source_future_id
                         for row in origin.seed_effect_ids}
                     and set(origin.seed_effect_ids) <= set(family.effect_ids),
                     "microclosure origin is not an exact selected incidence")
            snapshot = _independent_snapshot(origin.state)
            expected_root_actions = tuple(sorted(set(
                getattr(origin.state, "action_ids", ())
            ))) or (identity_action_id,)
            expected_seed_effects = tuple(sorted(
                effect_id for effect_id in family.effect_ids
                if effects[effect_id].source_future_id
                == origin.source_future_id
            ))
            _require(snapshot["algebraic_future_id"]
                     == origin.source_future_id
                     and snapshot["V"] == origin.baseline_v_cells
                     and origin.root_action_ids == expected_root_actions
                     and origin.seed_effect_ids == expected_seed_effects
                     and origin.source_provenance_ids
                     == _source_provenance_control(origin.state),
                     "microclosure origin baseline differs independently")
            origin_ids.add(origin.origin_id)
            origin_effect_ids.update(origin.seed_effect_ids)
        _require(len(origin_ids) == len(microclosure.origins),
                 "microclosure origins are duplicated")
        _require(origin_effect_ids == set(family.effect_ids),
                 "microclosure origins omit a selected exact incidence")
        _require(len(microclosure.retained_nodes)
                 == len(microclosure.retained_rows)
                 and len({row.row_id for row in microclosure.retained_rows})
                 == len(microclosure.retained_rows),
                 "serialized retained-row population is incomplete")
        for node, record in zip(microclosure.retained_nodes,
                                microclosure.retained_rows):
            snapshot = _independent_snapshot(node.state)
            actual = node.snapshot
            _require(
                actual.algebraic_future_id == snapshot["algebraic_future_id"]
                and actual.certificate_state_id
                == snapshot["certificate_state_id"]
                and actual.term_owners == snapshot["term_owners"]
                and actual.term_owner_sha256 == snapshot["term_owner_sha256"]
                and actual.boundary_sha256 == snapshot["boundary_sha256"]
                and actual.anchor_sha256 == snapshot["anchor_sha256"]
                and actual.v_cells == snapshot["V"]
                and actual.u0_cells == snapshot["U0"]
                and actual.u1_cells == snapshot["U1"]
                and actual.flexible_sha256 == snapshot["flexible_sha256"]
                and actual.nonlinear_sha256 == snapshot["nonlinear_sha256"]
                and actual.weight == snapshot["weight"]
                and actual.peak_weight == snapshot["peak_weight"]
                and actual.target_kind == snapshot["target_kind"]
                and node.origin_ids and set(node.origin_ids) <= origin_ids
                and record.to_data() == node.to_record().to_data(),
                "retained microclosure state/defect/origin differs independently",
            )
        by_v_weight: dict[int, int] = {}
        by_v_u0: dict[int, int] = {}
        by_pair_peak: dict[tuple[int, int], int] = {}
        exact_rows = []
        hook_rows = []
        origin_by_id = {row.origin_id: row for row in microclosure.origins}
        for node in microclosure.retained_nodes:
            snapshot = node.snapshot
            v_count = len(snapshot.v_cells)
            by_v_weight[v_count] = min(
                by_v_weight.get(v_count, snapshot.weight), snapshot.weight,
            )
            by_v_u0[v_count] = min(
                by_v_u0.get(v_count, len(snapshot.u0_cells)),
                len(snapshot.u0_cells),
            )
            key = (v_count, snapshot.weight)
            by_pair_peak[key] = min(
                by_pair_peak.get(key, snapshot.peak_weight),
                snapshot.peak_weight,
            )
            for origin_id in node.origin_ids:
                _require(origin_id in origin_by_id,
                         "tradeoff row names an unknown origin")
                origin = origin_by_id[origin_id]
                old_v = set(origin.baseline_v_cells)
                exact_rows.append((
                    node.continuation_id, origin.origin_id,
                    origin.root_action_identity,
                    v_count, len(snapshot.u0_cells), len(snapshot.u1_cells),
                    snapshot.weight, snapshot.peak_weight,
                    tuple(sorted(old_v - set(snapshot.v_cells))),
                    tuple(sorted(set(snapshot.v_cells) - old_v)),
                ))
            if not snapshot.v_cells:
                route = (
                    "open_support_feasible_only"
                    if snapshot.target_kind == "M3_plus_BC"
                    else ("bounded_nonlinear_handoff" if snapshot.u1_cells
                          else ("absorption_candidate" if snapshot.u0_cells
                                else "coefficient_brent_finalizer"))
                )
                hook_rows.append((node.continuation_id,
                                  snapshot.algebraic_future_id,
                                  snapshot.target_kind, snapshot.weight,
                                  snapshot.peak_weight, snapshot.u0_cells,
                                  snapshot.u1_cells, route))
        frontier = microclosure.tradeoff_frontier
        _require(frontier is not None
                 and frontier.minimum_weight_by_v
                 == tuple(sorted(by_v_weight.items()))
                 and frontier.minimum_peak_by_v_weight == tuple(sorted(
                     (v, weight, peak)
                     for (v, weight), peak in by_pair_peak.items()
                 ))
                 and frontier.minimum_u0_by_v
                 == tuple(sorted(by_v_u0.items()))
                 and frontier.exact_rows == tuple(sorted(exact_rows)),
                 "microclosure tradeoff frontier differs independently")
        actual_hooks = tuple(sorted((
            row.continuation_id, row.algebraic_future_id, row.target_kind,
            row.weight, row.peak_weight, row.u0_cells, row.u1_cells, row.route,
        ) for row in microclosure.support_feasible_hooks))
        _require(actual_hooks == tuple(sorted(hook_rows)),
                 "support-feasible target routing differs independently")
        edge_ids = {row.edge_id
                    for row in component_campaign.global_replay.accepted_edges}
        for pair in microclosure.critical_pairs:
            _require(pair.component_id == family.component_id
                     and pair.family_id == family.family_id
                     and pair.economy_edge_id in edge_ids
                     and pair.repair_operation_id in family.operation_ids,
                     "critical pair lacks a literal economy/repair binding")
        cursor = microclosure.cursor
        if cursor is not None:
            cursor.validate()
            _require(cursor.component_digest == family.component_digest
                     and cursor.family_digest == family.family_digest
                     and cursor.cumulative_attempt_count
                     == microclosure.attempt_count
                     and cursor.next_proposal["proposal_id"] not in {
                         value for row in microclosure.retained_rows
                         for value in row.provenance_ids
                     }
                     and cursor.cap_triggering_proposal_uncommitted,
                     "inclusive cursor committed or escaped its schedule")
        mode = microclosure.status
        state_count = len(microclosure.retained_rows)
        pair_count = len(microclosure.critical_pairs)
        _require(pair_count == controlled_pair_count,
                 "critical-pair population differs independently")
    report: dict[str, object] = {
        "kind": "plan20_apoly_independent_search", "status": "passed",
        "mode": mode, "candidate_family_count": len(candidates),
        "retained_state_count": state_count,
        "critical_pair_count": pair_count,
        "attempt_count": microclosure.attempt_count,
        "cursor_present": microclosure.cursor is not None,
        "exact_retained_states_replayed": state_count,
        "target_points_replayed": len(microclosure.support_feasible_hooks),
        "schedule_replayed": schedule_control is not None,
        "scheduled_attempt_count": (
            0 if schedule_control is None
            else schedule_control["attempt_count"]
        ),
        "producer_success_booleans_imported": False,
    }
    report["control_sha256"] = stable_digest(report)
    return report


def _validate_environment_snapshot(snapshot: Mapping[str, object]) -> None:
    _require(
        snapshot.get("kind") == "plan20_read_only_environment_snapshot"
        and snapshot.get("setup_sha256") == EXPECTED_SETUP_SHA256
        and snapshot.get("setup_binding_source")
        == f"git_object:{PINNED_SETUP_COMMIT}:SETUP.md"
        and snapshot.get("access_mode") == "read_only"
        and snapshot.get("neighbor_writes_performed") is False
        and snapshot.get("environment_install_or_upgrade_performed") is False
        and all(key in snapshot for key in (
            "worktree_setup_sha256", "worktree_setup_matches_binding",
            "status_sha256", "tracked_diff_sha256", "staged_diff_sha256",
            "untracked_list_sha256", "apoly_explicit_sha256",
        )),
        "supplied read-only environment snapshot is malformed or unsafe",
    )


def apoly_report(
    *, component_campaign: object, effect_atlas: object,
    microclosure: object,
    environment_before: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Run all independent controls between two read-only snapshots."""

    _require_apoly()
    before = (environment_snapshot() if environment_before is None
              else dict(environment_before))
    _validate_environment_snapshot(before)
    component = independent_component_report(component_campaign)
    foundation = independent_foundation_report(effect_atlas.foundation)
    effect_context = _effect_control(effect_atlas, component_campaign)
    effects = dict(effect_context.report)
    search = independent_search_report(
        microclosure, effect_atlas, component_campaign,
        effect_context=effect_context,
    )
    after = environment_snapshot()
    _validate_environment_snapshot(after)
    comparison = compare_environment_snapshots(before, after)
    _require(comparison["setup_binding_unchanged"] is True
             and comparison["apoly_environment_unchanged"] is True,
             "read-only apoly setup or package inventory changed")
    baseline = {
        key: before[key] for key in (
            "setup_binding_source", "setup_sha256",
            "worktree_setup_sha256", "worktree_setup_matches_binding",
            "status_rows", "status_sha256", "tracked_diff_sha256",
            "staged_diff_sha256", "untracked_list_sha256",
            "apoly_explicit_sha256", "access_mode",
        )
    }
    payload: dict[str, object] = {
        "kind": "plan20_apoly_independent_report", "status": "passed",
        "environment": "apoly_read_only",
        "environment_baseline": baseline,
        "environment_before_sha256": stable_digest(before),
        "environment_after_sha256": stable_digest(after),
        "environment_comparison": comparison,
        "neighbor_repository_writes": False,
        "environment_install_or_upgrade_performed": False,
        "component": component, "foundation": foundation,
        "effects": effects, "search": search,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


__all__ = [
    "Plan20ApolyCheckError", "apoly_report",
    "independent_component_report", "independent_effect_report",
    "independent_foundation_report", "independent_search_report",
]
