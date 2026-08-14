#!/usr/bin/env python3
"""Independent exact controls for the bounded Plan-21 constructor campaign.

The Plan-21 producer organizes a target-specific grammar.  This checker does
not import its success flags.  It replays the named source from the inherited
literal fixtures, expands rank-one factors directly, rebuilds the finite
relation and boundary alphabets, computes both all-prerequisite closures, and
reconstructs external normal forms and schedule controls from their literal
rows.  It also exhausts the signed middle-factor K4, replays its critical-pair
macro, and keeps algebraic saturation separate from owner-aware coordinate
effects.  Open presentations remain boundary-bearing syntax; only a closed
external equality is eligible for coordinate replay.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
import hashlib
from itertools import combinations, product
import json
from typing import Iterable, Mapping, Sequence

try:  # intentionally unavailable in the ordinary project interpreter
    import networkx as nx
    import sympy as sp
except ModuleNotFoundError:  # pragma: no cover - exercised outside apoly
    nx = None
    sp = None

from plan21_environment import (
    EXPECTED_SETUP_SHA256, PINNED_SETUP_COMMIT,
    compare_environment_snapshots, environment_snapshot,
)
from plan21_fixture_data import (
    A_COLUMN, A_TERM_SHA256, COMPONENT_ID, EXPECTED_OLD_V_CELLS,
    M_COLUMN, M_TERM_SHA256, REPAIR_DIRECTION_ID, SOURCE_CORE_ID,
    SOURCE_FUTURE_ID, SOURCE_STATE_ID, T_COLUMN, TARGET_BOUNDARY,
    TARGET_TRANSPORT_ID, T_TERM_SHA256, source_recipe,
)
from u3_branch import stable_digest


class Plan21ApolyCheckError(RuntimeError):
    """An independently reconstructed Plan-21 fact disagreed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan21ApolyCheckError(message)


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


def _sparse_add(
    *values: Iterable[Sequence[int]],
) -> tuple[tuple[int, int], ...]:
    output: dict[int, int] = defaultdict(int)
    for rows in values:
        for cell, coefficient in rows:
            output[int(cell)] += int(coefficient)
    return tuple(sorted((cell, value) for cell, value in output.items() if value))


def _sparse_negate(
    values: Iterable[Sequence[int]],
) -> tuple[tuple[int, int], ...]:
    return tuple((int(cell), -int(value)) for cell, value in values)


def _sum_keys(values: Iterable[object]) -> tuple[tuple[int, int], ...]:
    return _sparse_add(*(row[1] for row in values))  # type: ignore[index]


def _sum_witnesses(values: Iterable[object]) -> tuple[tuple[int, int], ...]:
    return _sparse_add(*(getattr(row, "entries") for row in values))


def _expanded_factors(
    factors: Sequence[Sequence[int]],
) -> tuple[tuple[int, int], ...]:
    """Expand a 9 x 9 x 9 rank-one tensor without producer helpers."""

    _require(
        len(factors) == 3 and all(len(row) == 9 for row in factors),
        "rank-one factor triple is malformed",
    )
    output = []
    for first, a in enumerate(factors[0]):
        for second, b in enumerate(factors[1]):
            for third, c in enumerate(factors[2]):
                coefficient = int(a) * int(b) * int(c)
                if coefficient:
                    output.append((81 * first + 9 * second + third,
                                   coefficient))
    return tuple(output)


def _check_witness(witness: object) -> None:
    _require(
        _expanded_factors(getattr(witness, "factors"))
        == tuple(getattr(witness, "entries")),
        "literal TermWitness factors do not expand to its entries",
    )


def _cancel_sides(
    required: Iterable[object], produced: Iterable[object],
) -> tuple[tuple[object, ...], tuple[object, ...]]:
    """Cancel exact endpoint multisets, retaining multiplicity."""

    negative = Counter(required)
    positive = Counter(produced)
    for term in tuple(negative.keys() & positive.keys()):
        count = min(negative[term], positive[term])
        negative[term] -= count
        positive[term] -= count
    return (
        tuple(sorted(term for term, count in negative.items()
                     for _ in range(count))),
        tuple(sorted(term for term, count in positive.items()
                     for _ in range(count))),
    )


def _operation_sides(operation: object) -> tuple[tuple[object, ...], tuple[object, ...]]:
    return (
        tuple(row.term_key for row in getattr(operation, "required_terms")),
        tuple(row.term_key for row in getattr(operation, "produced_terms")),
    )


def _to_data(value: object, **kwargs: object) -> object:
    method = getattr(value, "to_data", None)
    if method is None:
        return value
    try:
        return method(**kwargs)
    except TypeError:
        return method()


@lru_cache(maxsize=1)
def _independent_source() -> object:
    """Replay the full compact source recipe without Plan-21 code."""

    from plan20_apoly_check import _replay_global_recipe

    state = _replay_global_recipe(source_recipe())
    _require(
        state.future_id == SOURCE_FUTURE_ID
        and state.core.core_id == SOURCE_CORE_ID
        and len(state.rows) == 25
        and state.profile["v_cells"] == EXPECTED_OLD_V_CELLS
        and state.profile["u0_cells"] == EXPECTED_OLD_V_CELLS
        and state.profile["u1_cells"] == (),
        "named source recipe changed independently",
    )
    return state


@lru_cache(maxsize=1)
def _literal_foundation() -> tuple[tuple[object, ...], tuple[object, ...], object]:
    """Return the inherited 516 relations, 138 macros, and transport control."""

    from plan20_apoly_check import _foundation_control, _literal_registries

    relations_by_id, _, shelf_by_id, _ = _literal_registries()
    foundation = _foundation_control()
    relations = tuple(relations_by_id[key] for key in sorted(relations_by_id))
    macros = tuple(shelf_by_id[key] for key in sorted(shelf_by_id))
    _require(len(relations) == 516 and len(macros) == 138,
             "inherited 516+138 shelf population changed")
    transport = next((row for row in foundation.transports
                      if row.transport_id == TARGET_TRANSPORT_ID), None)
    _require(transport is not None,
             "target open transport left the inherited foundation")
    return relations, macros, transport


@lru_cache(maxsize=1)
def _named_witnesses() -> tuple[object, object, object, object]:
    """Resolve A, m, T and the repair direction from literal registry rows."""

    relations, _, _ = _literal_foundation()
    repair = next((row for row in relations
                   if row.directed_id == REPAIR_DIRECTION_ID), None)
    _require(repair is not None and len(repair.required_terms) == 1,
             "registered repair direction changed")
    target = repair.required_terms[0]
    line = next((row for row in relations
                 if tuple(value.column for value in row.required_terms)
                 == (A_COLUMN, M_COLUMN)
                 and tuple(value.column for value in row.produced_terms)
                 == (T_COLUMN,)), None)
    _require(line is not None,
             "literal factor-line relation A+m=T is absent")
    a, m = line.required_terms
    t = line.produced_terms[0]
    for row in (a, m, t):
        _check_witness(row)
    _require(
        (a.term_sha256, m.term_sha256, t.term_sha256)
        == (A_TERM_SHA256, M_TERM_SHA256, T_TERM_SHA256)
        and t == target
        and _sparse_add(a.entries, m.entries) == t.entries,
        "A, m, T literal factor-line identity changed",
    )
    return a, m, t, repair


def independent_binding_report(bindings: object | None = None) -> dict[str, object]:
    """Rebuild the literal named source, factors, and open boundary."""

    source = _independent_source()
    a, m, t, repair = _named_witnesses()
    _, _, transport = _literal_foundation()
    source_live = {row.term_key: owners for row, owners in source.rows}
    _require(
        m.term_key in source_live and source_live[m.term_key]
        == ("seed:0:61933",)
        and a.term_key not in source_live and t.term_key not in source_live,
        "named source A/m/T occurrences or owners changed",
    )
    boundary = _sparse_add(
        _sum_witnesses(transport.target_terms),
        _sparse_negate(_sum_witnesses(transport.source_terms)),
    )
    _require(
        boundary == TARGET_BOUNDARY
        and tuple(transport.boundary_entries) == TARGET_BOUNDARY
        and tuple(row.column for row in transport.source_terms)
        == (6_170, 8_330, A_COLUMN)
        and tuple(row.column for row in transport.target_terms) == (T_COLUMN,),
        "target relative presentation or boundary changed",
    )
    report: dict[str, object] = {
        "kind": "plan21_independent_named_bindings",
        "status": "passed",
        "source_future_id": source.future_id,
        "source_state_id": SOURCE_STATE_ID,
        "source_core_id": source.core.core_id,
        "component_id": COMPONENT_ID,
        "source_weight": len(source.rows),
        "source_peak_weight": source.peak_weight,
        "source_boundary": [list(row) for row in source.core.boundary_entries],
        "source_v_cells": list(source.profile["v_cells"]),
        "a_term": a.to_data(), "m_term": m.to_data(), "t_term": t.to_data(),
        "m_owners": list(source_live[m.term_key]),
        "target_boundary": [list(row) for row in boundary],
        "target_transport_id": transport.transport_id,
        "repair_direction_id": repair.directed_id,
        "raw_transport_promoted": False,
    }
    if bindings is not None:
        producer_source = getattr(bindings, "source_state", None)
        if producer_source is not None:
            producer_rows = tuple(
                (row.witness, tuple(row.owners)) for row in producer_source.terms
            )
            _require(
                producer_source.future_id == source.future_id
                and producer_rows == source.rows,
                "producer named source differs from independent replay",
            )
            _require(
                producer_source.state_id == SOURCE_STATE_ID
                and producer_source.state_id
                == stable_digest(producer_source.to_data())
                and producer_source.core_id == SOURCE_CORE_ID,
                "producer named source state/core ID does not bind its payload",
            )
        for name, expected in (("A", a), ("m", m), ("T", t)):
            actual = getattr(bindings, name, None)
            if actual is not None:
                _require(actual == expected,
                         f"producer {name} witness differs independently")
    report["control_sha256"] = stable_digest(report)
    return report


def _compose_via_target(
    producer: object, repair: object,
) -> tuple[tuple[object, ...], tuple[object, ...]]:
    required = tuple(row.term_key for row in producer.required_terms)
    produced = list(row.term_key for row in producer.produced_terms)
    target = repair.required_terms[0].term_key
    _require(target in produced,
             "T producer does not produce the repair's exact source")
    produced.remove(target)
    produced.extend(row.term_key for row in repair.produced_terms)
    return _cancel_sides(required, produced)


def independent_constructor_report(quotient: object | None = None) -> dict[str, object]:
    """Rebuild the frozen A/T producer slice and absorption aliases."""

    _require_apoly()
    relations, macros, _ = _literal_foundation()
    a, _, t, repair = _named_witnesses()
    a_producers = tuple(row for row in relations
                        if a.term_key in tuple(value.term_key
                                               for value in row.produced_terms))
    t_producers = tuple(row for row in relations
                        if t.term_key in tuple(value.term_key
                                               for value in row.produced_terms))
    source = _independent_source()
    live = {row.term_key for row, _ in source.rows}
    relation_index = {_operation_sides(row): row.directed_id for row in relations}
    macro_index = {
        ((row.seed_term.term_key,),
         tuple(value.term_key for value in row.endpoint_terms)): row.terminal_id
        for row in macros
    }
    rows = []
    factor_normal_forms: dict[str, tuple[tuple[object, ...],
                                         tuple[object, ...]]] = {}
    novel = 0
    for producer in sorted(t_producers, key=lambda row: row.directed_id):
        required, produced = _compose_via_target(producer, repair)
        factor_required, factor_produced = _cancel_sides(
            tuple((row.term_key, _canonical_expanding_factors(row.factors))
                  for row in producer.required_terms)
            + tuple((row.term_key, _canonical_expanding_factors(row.factors))
                    for row in repair.required_terms),
            tuple((row.term_key, _canonical_expanding_factors(row.factors))
                  for row in producer.produced_terms)
            + tuple((row.term_key, _canonical_expanding_factors(row.factors))
                    for row in repair.produced_terms),
        )
        factor_normal_forms[producer.directed_id] = (
            factor_required, factor_produced,
        )
        _require(
            not required and not produced
            or _sum_keys(required) == _sum_keys(produced),
            "producer-to-repair external normal form is not zero",
        )
        alias = "identity" if not required and not produced else (
            relation_index.get((required, produced))
            or macro_index.get((required, produced))
        )
        if alias is None:
            novel += 1
        missing = tuple(row.term_key for row in producer.required_terms
                        if row.term_key not in live)
        rows.append({
            "producer_id": producer.directed_id,
            "required_columns": [row.column for row in producer.required_terms],
            "missing_columns": [row[0] for row in missing],
            "normal_required_columns": [row[0] for row in required],
            "normal_produced_columns": [row[0] for row in produced],
            "alias": alias,
        })
    aliases = {row["alias"] for row in rows}
    _require(
        len(a_producers) == len(t_producers) == 3
        and novel == 0
        and aliases == {
            "identity",
            "0a9dbacd3219d9f9a581ae3d1c5e970a441c90bd9aacc14feebeb78bbfda42d3",
            "37baabcc507228eaf2f8c62d12b0ae9116a19fc9e6c510ed9dfaa3f62ac9e832",
        },
        "frozen constructor absorption quotient changed",
    )

    # SCC membership is only a diagnostic.  Recompute it independently of
    # the all-prerequisite hypergraph closure so a projected cycle cannot be
    # imported as a derivation.
    graph = nx.DiGraph()
    foundation_rows = tuple(
        _IndependentZeroRow.from_literal(row)
        for row in relations + macros
    )
    for operation in foundation_rows:
        graph.add_nodes_from(operation.required_keys
                             + operation.produced_keys)
        graph.add_edges_from(
            (left, right) for left in operation.required_keys
            for right in operation.produced_keys
        )
    named_scc = next(
        component for component in nx.strongly_connected_components(graph)
        if a.term_key in component
    )
    layers, fixed, grounded = _and_closure(
        foundation_rows,
        tuple(row.term_key for row, _ in source.rows),
    )
    named_grounded = tuple(sorted(named_scc & set(fixed)))
    named_live = tuple(sorted(
        named_scc & {row.term_key for row, _ in source.rows}
    ))
    _require(
        len(named_scc) == 38 and len(named_live) == 1
        and len(named_grounded) == 16
        and tuple(len(row) for row in layers) == (32, 4, 5, 0)
        and len(fixed) == 66,
        "exact directed TermKey SCC/AND control changed",
    )

    report: dict[str, object] = {
        "kind": "plan21_independent_constructor_quotient",
        "status": "passed",
        "relation_count": len(relations),
        "terminal_macro_count": len(macros),
        "a_producer_count": len(a_producers),
        "t_producer_count": len(t_producers),
        "grounded_a_producer_count": sum(
            all(value.term_key in live for value in row.required_terms)
            for row in a_producers
        ),
        "novel_producer_repair_normal_form_count": novel,
        "producer_repair_rows": rows,
        "projected_named_scc_term_count": len(named_scc),
        "projected_named_scc_live_term_count": len(named_live),
        "projected_named_scc_grounded_term_count": len(named_grounded),
        "foundation_and_layer_counts": [len(row) for row in layers],
        "foundation_and_fixed_term_count": len(fixed),
        "foundation_grounded_operation_count": len(grounded),
        "projected_scc_treated_as_derivation": False,
        "historical_lossy_1232_diagnostic_used": False,
        "lossy_scc_used_as_exact_claim": False,
    }
    # Producer comparison is deliberately structural and optional: reports
    # are allowed to use richer records but may not contradict these counts.
    if quotient is not None:
        data = _to_data(quotient)
        if isinstance(data, Mapping):
            for key, expected in (
                ("a_producer_count", len(a_producers)),
                ("t_producer_count", len(t_producers)),
            ):
                if key in data:
                    _require(data[key] == expected,
                             f"producer quotient {key} differs independently")
        _require(
            {row.operation_id for row in quotient.operations}
            == {row.directed_id for row in relations}
            | {row.terminal_id for row in macros}
            and tuple(quotient.named_scc) == tuple(sorted(named_scc))
            and tuple(quotient.named_scc_live_terms) == named_live
            and tuple(quotient.and_layers) == layers
            and tuple(quotient.and_fixed_terms) == fixed
            and tuple(quotient.grounded_operation_ids) == grounded,
            "producer exact SCC/AND hypergraph differs independently",
        )
        raw_operations = {
            **{row.directed_id: (row.required_terms, row.produced_terms)
               for row in relations},
            **{row.terminal_id: ((row.seed_term,), row.endpoint_terms)
               for row in macros},
        }
        for actual in quotient.operations:
            raw_required, raw_produced = raw_operations[actual.operation_id]
            for actual_side, raw_side in (
                (actual.required_terms, raw_required),
                (actual.produced_terms, raw_produced),
            ):
                _require(
                    tuple((row.term_key,
                           _canonical_expanding_factors(row.factors))
                          for row in actual_side)
                    == tuple((row.term_key,
                              _canonical_expanding_factors(row.factors))
                             for row in raw_side),
                    "producer foundation operation factors differ independently",
                )
        actual_forms = {row.producer_id: row
                        for row in quotient.producer_repair_normal_forms}
        _require(set(actual_forms) == set(factor_normal_forms),
                 "producer absorption normal-form population changed")
        for producer_id, (required, produced) in factor_normal_forms.items():
            actual = actual_forms[producer_id]
            actual_required = tuple(
                (row.term_key, _canonical_expanding_factors(row.factors))
                for row in actual.required_terms
            )
            actual_produced = tuple(
                (row.term_key, _canonical_expanding_factors(row.factors))
                for row in actual.produced_terms
            )
            _require(actual_required == required
                     and actual_produced == produced,
                     "producer absorption factors differ independently")
    report["control_sha256"] = stable_digest(report)
    return report


@dataclass(frozen=True, slots=True)
class _IndependentZeroRow:
    """A literal oriented equality rebuilt without Plan-21 adapters."""

    operation_id: str
    tier: str
    required: tuple[object, ...]
    produced: tuple[object, ...]
    required_keys: tuple[object, ...]
    produced_keys: tuple[object, ...]
    provenance_ids: tuple[str, ...]

    @classmethod
    def from_literal(
        cls, row: object, tier: str = "foundation",
    ) -> "_IndependentZeroRow":
        if hasattr(row, "required_terms"):
            required = tuple(getattr(row, "required_terms"))
            produced = tuple(getattr(row, "produced_terms"))
            operation_id = str(getattr(
                row, "directed_id", getattr(
                    row, "terminal_id", getattr(row, "operation_id", "")),
            ))
            return cls(
                operation_id, tier, required, produced,
                tuple(value.term_key for value in required),
                tuple(value.term_key for value in produced), (),
            )
        if hasattr(row, "seed_term") and hasattr(row, "endpoint_terms"):
            required = (getattr(row, "seed_term"),)
            produced = tuple(getattr(row, "endpoint_terms"))
            return cls(
                str(getattr(row, "terminal_id")), tier, required, produced,
                tuple(value.term_key for value in required),
                tuple(value.term_key for value in produced), (),
            )
        raise Plan21ApolyCheckError("literal operation sides are absent")


def _literal_presentation_row(
    value: object, tier: str,
) -> _IndependentZeroRow:
    """Expand every presentation factor and recover its live arrow sides."""

    grammar = getattr(value, "grammar_production", value)
    terms = tuple(getattr(grammar, "terms"))
    required_rows: list[tuple[object, object]] = []
    produced_rows: list[tuple[object, object]] = []
    signed = []
    for term in terms:
        unsigned = _expanded_factors(term.factors)
        _require(unsigned == tuple(term.unsigned_entries),
                 "presentation operand does not expand from its factors")
        key = (int(term.column_index), unsigned)
        signed.append(unsigned if term.presentation_sign == 1
                      else _sparse_negate(unsigned))
        row = (key, term)
        (produced_rows if term.presentation_sign == 1
         else required_rows).append(row)
    required_rows.sort(key=lambda row: row[0])
    produced_rows.sort(key=lambda row: row[0])
    required = tuple(row[1] for row in required_rows)
    produced = tuple(row[1] for row in produced_rows)
    required_keys = tuple(row[0] for row in required_rows)
    produced_keys = tuple(row[0] for row in produced_rows)
    boundary = _sparse_add(*signed)
    _require(
        required and produced
        and boundary == tuple(getattr(value, "boundary_entries")),
        "presentation factor expansion changed its exact boundary",
    )
    return _IndependentZeroRow(
        str(getattr(value, "production_id")), tier, required, produced,
        required_keys, produced_keys,
        tuple(getattr(value, "provenance_ids")),
    )


def _and_closure(
    operations: Sequence[_IndependentZeroRow], roots: Sequence[object],
) -> tuple[tuple[tuple[object, ...], ...], tuple[object, ...], tuple[str, ...]]:
    """Compute a synchronous all-prerequisite closure from literal sides."""

    seen = set(roots)
    grounded: set[str] = set()
    layers = []
    while True:
        eligible = tuple(row for row in operations
                         if set(row.required_keys) <= seen)
        grounded.update(row.operation_id for row in eligible)
        added = tuple(sorted({key for row in eligible
                              for key in row.produced_keys if key not in seen}))
        layers.append(added)
        if not added:
            break
        seen.update(added)
    return tuple(layers), tuple(sorted(seen)), tuple(sorted(grounded))


@lru_cache(maxsize=1)
def _independent_zero_alphabet() -> tuple[
    tuple[_IndependentZeroRow, ...], tuple[_IndependentZeroRow, ...],
]:
    """Recompile the inherited Z1 and learned Z2 literal registries."""

    from u3_plan15_grammar import compile_grammar
    from u3_plan16_resume import compile_g15_registry

    z1 = tuple(sorted((
        _literal_presentation_row(row, "Z1")
        for row in compile_grammar().productions
        if row.kind == "targeted_zero_relation" and not row.boundary_entries
    ), key=lambda row: row.operation_id))
    learned = tuple(sorted((
        _literal_presentation_row(row, "Z2-learned")
        for row in compile_g15_registry().learned_productions
        if not row.boundary_entries
    ), key=lambda row: row.operation_id))
    _require(
        len(z1) == 20_736 and len(learned) == 10_244
        and len({row.operation_id for row in z1 + learned}) == 30_980,
        "independent Z1/Z2 literal population changed",
    )
    return z1, learned


def _zero_coordinate_disposition(
    row: _IndependentZeroRow,
) -> dict[str, object]:
    """Replay a source-ready zero row with owners and 729-cell guards."""

    from u3_anchor import fixed_anchor
    from u3_plan17_factorizations import _term_witness_from_exact
    from plan20_apoly_check import _independent_profile, _normalize_owned

    source = _independent_source()
    live = {witness.term_key: (witness, owners)
            for witness, owners in source.rows}
    required = tuple(_term_witness_from_exact(term) for term in row.required)
    produced = tuple(_term_witness_from_exact(term) for term in row.produced)
    for witness in required + produced:
        _check_witness(witness)
    _require(tuple(w.term_key for w in required) == row.required_keys
             and tuple(w.term_key for w in produced) == row.produced_keys,
             "zero-row witness conversion changed a literal endpoint")
    _require(all(w.term_key in live for w in required),
             "claimed source-ready zero row has an absent prerequisite")
    if any(live[w.term_key][0] != w for w in required):
        return {"operation_id": row.operation_id,
                "disposition": "factor_witness_mismatch"}
    if any(w.column in set(fixed_anchor().indices) for w in required):
        return {"operation_id": row.operation_id,
                "disposition": "sealed_anchor_consumption"}
    assignments = tuple((w.term_key, live[w.term_key][1]) for w in required)
    inherited = tuple(sorted({owner for _, owners in assignments
                              for owner in owners}))
    remaining = tuple(value for key, value in live.items()
                      if key not in set(row.required_keys))
    pre_weight = len(remaining) + len(produced)
    try:
        result, canceled = _normalize_owned((
            *remaining, *((witness, inherited) for witness in produced),
        ))
    except Exception as exc:  # retain the inherited exact guard vocabulary
        return {"operation_id": row.operation_id,
                "disposition": str(exc)}
    _require(_sum_keys(row.required_keys) == _sum_keys(row.produced_keys),
             "source-ready zero row is not coefficientwise exact")
    before = source.profile
    after = _independent_profile(result, source.core)
    return {
        "operation_id": row.operation_id,
        "disposition": "applied",
        "source_weight": len(source.rows),
        "pre_normalization_weight": pre_weight,
        "peak_weight": max(source.peak_weight, pre_weight),
        "result_weight": len(result),
        "canceled_pair_count": len(canceled),
        "source_v_cells": list(before["v_cells"]),
        "result_v_cells": list(after["v_cells"]),
        "repaired_v_cells": sorted(set(before["v_cells"])
                                    - set(after["v_cells"])),
        "damaged_v_cells": sorted(set(after["v_cells"])
                                   - set(before["v_cells"])),
        "result_u0_cells": list(after["u0_cells"]),
        "result_u1_cells": list(after["u1_cells"]),
        "result_terms": [
            {
                "term_sha256": witness.term_sha256,
                "term_key": [witness.column,
                             [list(value) for value in witness.entries]],
                "owners": list(owners),
            }
            for witness, owners in result
        ],
    }


def independent_zero_closure_report(
    zero_closures: object | None = None,
    source_ready_replay: object | None = None,
) -> dict[str, object]:
    """Recompute complete Z1/Z2 AND closures and direct ready effects."""

    z1, learned = _independent_zero_alphabet()
    source = _independent_source()
    roots = tuple(witness.term_key for witness, _ in source.rows)
    z1_layers, z1_fixed, z1_grounded = _and_closure(z1, roots)
    z2_rows = tuple(sorted(z1 + learned, key=lambda row: row.operation_id))
    z2_layers, z2_fixed, z2_grounded = _and_closure(z2_rows, roots)
    initially_ready = tuple(row for row in z1
                            if set(row.required_keys) <= set(roots))
    a, _, t, _ = _named_witnesses()

    def producer_rows(
        operations: Sequence[_IndependentZeroRow], target: object,
        fixed_terms: Sequence[object],
    ) -> tuple[dict[str, object], ...]:
        fixed_set = set(fixed_terms)
        output = []
        for row in operations:
            if target not in row.produced_keys:
                continue
            missing = tuple(sorted(set(row.required_keys) - fixed_set))
            output.append({
                "operation_id": row.operation_id,
                "required_columns": [key[0] for key in row.required_keys],
                "missing_columns": [key[0] for key in missing],
                "endpoint_reachable": not missing,
            })
        return tuple(sorted(output, key=lambda value: value["operation_id"]))

    z1_a = producer_rows(z1, a.term_key, z1_fixed)
    z1_t = producer_rows(z1, t.term_key, z1_fixed)
    z2_a = producer_rows(z2_rows, a.term_key, z2_fixed)
    z2_t = producer_rows(z2_rows, t.term_key, z2_fixed)
    _require(
        tuple(len(layer) for layer in z1_layers)
        == tuple(len(layer) for layer in z2_layers)
        == (9, 78, 97, 200, 185, 108, 18, 5, 1, 0)
        and z1_fixed == z2_fixed and len(z1_fixed) == 726
        and len(initially_ready) == 5
        and len(z1_a) == len(z2_a) == 15
        and len(z1_t) == len(z2_t) == 4
        and not any(row["endpoint_reachable"] for row in z1_a + z1_t)
        and not any(row.tier == "Z2-learned" and
                    (a.term_key in row.produced_keys
                     or t.term_key in row.produced_keys)
                    for row in learned),
        "independent Z1/Z2 closure or named producer cut changed",
    )
    dispositions = tuple(_zero_coordinate_disposition(row)
                         for row in initially_ready)
    applied_dispositions = tuple(row for row in dispositions
                                 if row["disposition"] == "applied")
    blocked_dispositions = tuple(row for row in dispositions
                                 if row["disposition"] != "applied")
    _require(
        len(applied_dispositions) == 4
        and Counter(row["result_weight"] for row in applied_dispositions)
        == {24: 1, 26: 3}
        and all(row["peak_weight"] == 28
                and not row["repaired_v_cells"]
                and not row["damaged_v_cells"]
                for row in applied_dispositions)
        and len(blocked_dispositions) == 1
        and blocked_dispositions[0]["disposition"]
        == "remaining support column is repeated",
        "source-ready Z1 coordinate dispositions changed",
    )
    report: dict[str, object] = {
        "kind": "plan21_independent_zero_closures",
        "status": "passed",
        "z1_operation_count": len(z1),
        "z2_learned_operation_count": len(learned),
        "z2_operation_count": len(z2_rows),
        "z1_layer_counts": [len(row) for row in z1_layers],
        "z2_layer_counts": [len(row) for row in z2_layers],
        "z1_fixed_term_count": len(z1_fixed),
        "z2_fixed_term_count": len(z2_fixed),
        "z1_grounded_operation_count": len(z1_grounded),
        "z2_grounded_operation_count": len(z2_grounded),
        "z2_adds_reached_terms": z2_fixed != z1_fixed,
        "source_ready_z1_operation_count": len(initially_ready),
        "source_ready_coordinate_dispositions": list(dispositions),
        "z1_a_producer_cut": list(z1_a),
        "z1_t_producer_cut": list(z1_t),
        "z2_a_producer_count": len(z2_a),
        "z2_t_producer_count": len(z2_t),
        "first_grounding_tier": None,
        "all_prerequisites_required": True,
        "producer_success_booleans_imported": False,
    }
    if zero_closures is not None:
        z1_actual = getattr(zero_closures, "z1", None)
        z2_actual = getattr(zero_closures, "z2", None)
        _require(
            z1_actual is not None and z2_actual is not None
            and tuple(z1_actual.layer_counts)
            == tuple(len(row) for row in z1_layers)
            and tuple(z2_actual.layer_counts)
            == tuple(len(row) for row in z2_layers)
            and tuple(z1_actual.fixed_terms) == z1_fixed
            and tuple(z2_actual.fixed_terms) == z2_fixed
            and {row.operation_id for row in z1_actual.operations}
            == {row.operation_id for row in z1}
            and {row.operation_id for row in z2_actual.new_operations}
            == {row.operation_id for row in learned},
            "producer Z1/Z2 closure differs independently",
        )
        independent_rows = {row.operation_id: row for row in z2_rows}
        producer_rows = {row.operation_id: row
                         for row in z2_actual.operations}
        for operation_id, expected in independent_rows.items():
            actual = producer_rows[operation_id]
            actual_required = tuple(
                (row.term_key, _canonical_expanding_factors(row.factors))
                for row in actual.required_terms
            )
            actual_produced = tuple(
                (row.term_key, _canonical_expanding_factors(row.factors))
                for row in actual.produced_terms
            )
            expected_required = tuple(
                (key, _canonical_expanding_factors(term.factors))
                for key, term in zip(expected.required_keys,
                                     expected.required)
            )
            expected_produced = tuple(
                (key, _canonical_expanding_factors(term.factors))
                for key, term in zip(expected.produced_keys,
                                     expected.produced)
            )
            _require(
                actual_required == expected_required
                and actual_produced == expected_produced
                and actual.tier == expected.tier
                and tuple(actual.provenance_ids) == expected.provenance_ids,
                "producer zero row factors/provenance differ independently",
            )
    if source_ready_replay is not None:
        actual_rows = {row.candidate_id: row
                       for row in source_ready_replay.z1}
        _require(
            set(actual_rows) == {row["operation_id"] for row in dispositions}
            and not tuple(source_ready_replay.z2_learned),
            "producer source-ready replay population differs independently",
        )
        for expected in dispositions:
            actual = actual_rows[expected["operation_id"]]
            if expected["disposition"] != "applied":
                _require(not actual.applied
                         and actual.reason == expected["disposition"],
                         "producer applied an independently blocked zero row")
                continue
            effect = actual.effect
            _require(
                actual.applied and actual.reason == "applied"
                and effect is not None
                and effect.source_weight == expected["source_weight"]
                and effect.result_weight == expected["result_weight"]
                and effect.peak_weight == expected["peak_weight"]
                and len(effect.canceled_pairs)
                == expected["canceled_pair_count"]
                and list(effect.source_v_cells)
                == expected["source_v_cells"]
                and list(effect.result_v_cells)
                == expected["result_v_cells"]
                and list(effect.repaired_v_cells)
                == expected["repaired_v_cells"]
                and list(effect.damaged_v_cells)
                == expected["damaged_v_cells"]
                and list(effect.result_u0_cells)
                == expected["result_u0_cells"]
                and list(effect.result_u1_cells)
                == expected["result_u1_cells"],
                "producer source-ready coordinate effect differs independently",
            )
            actual_terms = [
                {
                    "term_sha256": row.witness.term_sha256,
                    "term_key": [row.witness.column,
                                 [list(value) for value in row.witness.entries]],
                    "owners": list(row.owners),
                }
                for row in effect.poststate.terms
            ]
            _require(actual_terms == expected["result_terms"],
                     "producer zero-row result factors/owners differ independently")
        report["producer_source_ready_replay_compared"] = True
    else:
        report["producer_source_ready_replay_compared"] = False
    report["control_sha256"] = stable_digest(report)
    return report


def independent_next_context_report(
    next_context_steering: object | None = None,
    chart_result: object | None = None,
) -> dict[str, object]:
    """Cross-index the exact 61258 chart obstruction against both alphabets."""

    from exact_linalg import Z
    from tensor_scheme import MatrixFormat, RankOneTerm
    from u3_plan17_factorizations import _term_witness_from_exact
    from u3_plan18_cover import witness_from_rank_one

    space = MatrixFormat(3, 3, 3).tensor_space(Z)
    obstruction_factors = (
        (0, 0, 0, 1, 1, 0, 0, 0, 0),
        (1, 0, 0, 1, 0, 0, 0, 0, 0),
        (1, 0, 0, 0, 0, 1, 0, 0, 0),
    )
    obstruction = witness_from_rank_one(
        61_258, RankOneTerm(space, obstruction_factors),
    )
    _require(
        obstruction.term_sha256
        == "7f8b17c141cae0251a39ad77b53b09e6f1a4afe10e2773743b68fb4e5c694ddb",
        "independent 61258 obstruction witness changed",
    )
    obstruction_class = _canonical_expanding_factors(obstruction.factors)

    def operand_witness(operand: _Operand) -> object:
        value = witness_from_rank_one(
            operand[0][0], RankOneTerm(space, operand[1]),
        )
        _require(value.term_key == operand[0],
                 "context-incidence factors changed their TermKey")
        return value

    def exact(value: object) -> bool:
        return (
            value.term_key == obstruction.term_key
            and _canonical_expanding_factors(value.factors)
            == obstruction_class
        )

    def full_class(value: object) -> tuple[object, ...]:
        """Rebuild WitnessClass without importing the Plan-21 adapter."""

        factors = tuple(tuple(int(entry) for entry in row)
                        for row in value.factors)
        leading = tuple(next(entry for entry in row if entry)
                        for row in factors)
        _require(all(entry in {-1, 1} for entry in leading),
                 "zero-interface factor class has nonunit gauge")
        canonical = tuple(tuple(sign * entry for entry in row)
                          for sign, row in zip(leading, factors))
        tensor_sign = leading[0] * leading[1] * leading[2]
        unsigned = _expanded_factors(canonical)
        signed = (unsigned if tensor_sign == 1
                  else _sparse_negate(unsigned))
        _require(signed == tuple(value.entries),
                 "zero-interface factor class changed its signed tensor")
        return (
            int(value.column), tuple(value.entries), tensor_sign, canonical,
        )

    def class_data(value: tuple[object, ...]) -> dict[str, object]:
        column, entries, tensor_sign, canonical = value
        return {
            "column": column,
            "entries": [list(row) for row in entries],
            "tensor_sign": tensor_sign,
            "canonical_factors": [list(row) for row in canonical],
        }

    def side_class(values: Sequence[object]) -> tuple[tuple[object, ...], ...]:
        return tuple(sorted(full_class(row) for row in values))

    incidences = []
    mismatch_ids = set()

    def inspect(
        relation_id: str, family: str, kind: str,
        required: tuple[object, ...], produced: tuple[object, ...],
        boundary: Sequence[Sequence[int]],
        goal_pair: tuple[int, int] | None,
        provenance: Sequence[str],
    ) -> None:
        for side_name, side in (("required", required),
                                ("produced", produced)):
            keyed = tuple(row for row in side
                          if row.term_key == obstruction.term_key)
            if not keyed:
                continue
            exact_rows = tuple(row for row in keyed if exact(row))
            if len(exact_rows) != len(keyed):
                mismatch_ids.add(relation_id)
            if exact_rows:
                incidences.append({
                    "relation_id": relation_id,
                    "family": family,
                    "kind": kind,
                    "side": side_name,
                    "required_terms": [row.to_data() for row in required],
                    "produced_terms": [row.to_data() for row in produced],
                    "boundary_entries": [list(row) for row in boundary],
                    "goal_pair": (None if goal_pair is None
                                  else list(goal_pair)),
                    "provenance_ids": list(sorted(provenance)),
                })

    open_rows = _independent_open_alphabet()
    for presentation in open_rows:
        required = tuple(operand_witness(row)
                         for row in presentation.required)
        produced = tuple(operand_witness(row)
                         for row in presentation.produced)
        inspect(
            presentation.presentation_id, "open", presentation.kind,
            required, produced, presentation.boundary,
            presentation.goal_pair, presentation.provenance_ids,
        )

    z1, learned = _independent_zero_alphabet()
    operations = tuple(sorted(z1 + learned,
                              key=lambda row: row.operation_id))
    zero_by_id = {row.operation_id: row for row in operations}
    zero_witnesses: dict[str, tuple[tuple[object, ...],
                                    tuple[object, ...]]] = {}
    for row in operations:
        required = tuple(_term_witness_from_exact(value)
                         for value in row.required)
        produced = tuple(_term_witness_from_exact(value)
                         for value in row.produced)
        zero_witnesses[row.operation_id] = (required, produced)
        inspect(
            row.operation_id, "zero", row.tier, required, produced,
            (), None, row.provenance_ids,
        )
    incidences.sort(key=lambda row: (
        row["family"], row["relation_id"], row["side"],
    ))
    open_incidences = tuple(row for row in incidences
                            if row["family"] == "open")
    zero_incidences = tuple(row for row in incidences
                            if row["family"] == "zero")

    roots = tuple(witness.term_key
                  for witness, _ in _independent_source().rows)
    _, fixed, _ = _and_closure(operations, roots)
    fixed_set = set(fixed)
    a, _, t, repair_direction = _named_witnesses()
    a_cut_ids = []
    for row in operations:
        if a.term_key not in row.produced_keys:
            continue
        missing = set(row.required_keys) - fixed_set
        required, _ = zero_witnesses[row.operation_id]
        if obstruction.term_key in missing and any(exact(value)
                                                   for value in required):
            a_cut_ids.append(row.operation_id)
    a_cut_ids = sorted(set(a_cut_ids))

    # Quotient the eight directed incidences by their complete unordered
    # endpoint WitnessClass sides.  Provenance is checked only after this
    # algebraic grouping, so it cannot manufacture the inverse pairing.
    inverse_groups: dict[
        tuple[tuple[tuple[object, ...], ...],
              tuple[tuple[object, ...], ...]],
        list[Mapping[str, object]],
    ] = defaultdict(list)
    for incidence in zero_incidences:
        required, produced = zero_witnesses[incidence["relation_id"]]
        directed = side_class(required), side_class(produced)
        inverse_groups[min(directed, tuple(reversed(directed)))].append(
            incidence
        )

    named_classes = {
        "A": full_class(a), "T": full_class(t),
        "61258": full_class(obstruction),
    }
    pair_controls = []
    for unoriented_sides, group in inverse_groups.items():
        producers = tuple(row for row in group if row["side"] == "produced")
        consumers = tuple(row for row in group if row["side"] == "required")
        _require(len(producers) == len(consumers) == 1,
                 "independent 61258 quotient is not an inverse pair")
        producer, consumer = producers[0], consumers[0]
        producer_required, producer_produced = zero_witnesses[
            producer["relation_id"]
        ]
        consumer_required, consumer_produced = zero_witnesses[
            consumer["relation_id"]
        ]
        _require(
            side_class(producer_required) == side_class(consumer_produced)
            and side_class(producer_produced) == side_class(consumer_required),
            "independent zero-interface orientations are not exact inverses",
        )
        pair_payload = {
            "schema": "plan21_unoriented_zero_interface_pair_v1",
            "endpoint_sides": [
                [class_data(row) for row in side]
                for side in unoriented_sides
            ],
        }
        pair_id = stable_digest(pair_payload)
        producer_row = zero_by_id[producer["relation_id"]]
        consumer_row = zero_by_id[consumer["relation_id"]]
        provenance = (tuple(producer_row.provenance_ids)
                      + tuple(consumer_row.provenance_ids))
        _require(all(":" in value for value in provenance),
                 "independent inverse pair lost orientation provenance")
        family_ids = {value.rsplit(":", 1)[0] for value in provenance}
        orientations = {value.rsplit(":", 1)[1] for value in provenance}
        _require(len(family_ids) == 1 and orientations == {"-1", "1"},
                 "independent inverse pair provenance disagrees")
        relation_family_id = next(iter(family_ids))
        missing = tuple(sorted(
            (row for row in producer_required
             if row.term_key not in fixed_set),
            key=lambda row: row.term_key,
        ))
        dependencies = tuple(sorted(
            name for name, target_class in named_classes.items()
            if any(full_class(row) == target_class
                   for row in producer_required)
        ))
        paired_a_cut = consumer["relation_id"] in set(a_cut_ids)
        target_independent = not dependencies and not paired_a_cut
        pair_controls.append({
            "pair_id": pair_id,
            "relation_family_id": relation_family_id,
            "producer_id": producer["relation_id"],
            "consumer_id": consumer["relation_id"],
            "producer_required_columns": [row.column
                                            for row in producer_required],
            "producer_produced_columns": [row.column
                                            for row in producer_produced],
            "missing_prerequisites": [row.to_data() for row in missing],
            "missing_prerequisite_count": len(missing),
            "grounding_depth": None,
            "endpoint_reachable": False,
            "immediate_named_dependencies": list(dependencies),
            "paired_consumer_is_a_cut": paired_a_cut,
            "target_independent_at_immediate_cut": target_independent,
        })
    pair_controls.sort(key=lambda row: row["pair_id"])
    independent_producer_ids = sorted(
        row["producer_id"] for row in pair_controls
        if row["target_independent_at_immediate_cut"]
    )
    dependent_producer_ids = sorted(
        row["producer_id"] for row in pair_controls
        if not row["target_independent_at_immediate_cut"]
    )
    grounded_supplier_ids = sorted(
        row["producer_id"] for row in pair_controls
        if not row["missing_prerequisites"]
    )

    # The common outer factors turn six dictionary columns into the complete
    # signed edge set of a middle-factor K4.  Rebuild that object from every
    # literal Z1/Z2 row rather than trusting the producer's local selection of
    # rows incident to X.  In particular, each edge has two signings and each
    # triangular face has four unoriented equality families.
    face_specs = (
        ("outer_A_m_T", (0, 2, 5),
         (("A", 61_213), ("m", 61_933), ("T", 61_348))),
        ("left_A_X_R1", (0, 2, 3),
         (("A", 61_213), ("X", 61_258), ("R1", 61_843))),
        ("right_T_X_R2", (0, 3, 5),
         (("T", 61_348), ("X", 61_258), ("R2", 62_158))),
        ("remaining_m_R1_R2", (2, 3, 5),
         (("m", 61_933), ("R1", 61_843), ("R2", 62_158))),
    )
    role_by_column = {
        column: role for _, _, rows in face_specs for role, column in rows
    }
    vertices_by_role = {
        "A": (0, 2), "m": (2, 5), "T": (0, 5),
        "X": (0, 3), "R1": (2, 3), "R2": (3, 5),
    }
    face_by_columns = {
        frozenset(column for _, column in rows): (name, vertices, rows)
        for name, vertices, rows in face_specs
    }
    common_outer = (obstruction_class[0], obstruction_class[2])

    def middle_sign(value: object) -> int:
        canonical = full_class(value)[3]
        middle = canonical[1]
        support = tuple(index for index, coefficient in enumerate(middle)
                        if coefficient)
        _require(
            support == vertices_by_role[role_by_column[value.column]]
            and middle[support[0]] == 1
            and middle[support[1]] in {-1, 1},
            "signed K4 edge has a non-binary middle-factor signing",
        )
        return int(middle[support[1]])

    face_rows: dict[str, list[tuple[
        _IndependentZeroRow, tuple[object, ...], tuple[object, ...],
    ]]] = defaultdict(list)
    edge_witness_by_class: dict[
        tuple[object, ...], object,
    ] = {}
    for operation in operations:
        required, produced = zero_witnesses[operation.operation_id]
        witnesses = required + produced
        if len(witnesses) != 3:
            continue
        spec = face_by_columns.get(frozenset(row.column for row in witnesses))
        if spec is None or len({row.column for row in witnesses}) != 3:
            continue
        if any(
            (full_class(row)[3][0], full_class(row)[3][2])
            != common_outer for row in witnesses
        ):
            continue
        name, _, _ = spec
        face_rows[name].append((operation, required, produced))
        for witness in witnesses:
            edge_witness_by_class[full_class(witness)] = witness

    signed_faces = []
    family_by_face_and_signs: dict[
        tuple[str, tuple[tuple[str, int], ...]], Mapping[str, object],
    ] = {}
    for face_name, vertices, role_columns in face_specs:
        grouped: dict[
            tuple[tuple[tuple[object, ...], ...],
                  tuple[tuple[object, ...], ...]],
            list[tuple[_IndependentZeroRow, tuple[object, ...],
                       tuple[object, ...]]],
        ] = defaultdict(list)
        for operation, required, produced in face_rows[face_name]:
            directed = side_class(required), side_class(produced)
            grouped[min(directed, tuple(reversed(directed)))].append(
                (operation, required, produced)
            )
        families = []
        for endpoint_sides, rows in grouped.items():
            _require(len(rows) == 2,
                     "signed K4 family lacks exactly two orientations")
            directions = []
            family_ids = set()
            witnesses_for_family: dict[str, object] = {}
            for operation, required, produced in rows:
                provenance = tuple(operation.provenance_ids)
                _require(provenance and all(":" in value
                                            for value in provenance),
                         "signed K4 orientation lost provenance")
                family_ids.update(value.rsplit(":", 1)[0]
                                  for value in provenance)
                for witness in required + produced:
                    witnesses_for_family[role_by_column[witness.column]] = witness
                directions.append({
                    "operation_id": operation.operation_id,
                    "tier": operation.tier,
                    "required_witness_ids": [row.term_sha256
                                             for row in required],
                    "produced_witness_ids": [row.term_sha256
                                             for row in produced],
                    "required_arity": len(required),
                    "produced_arity": len(produced),
                    "is_contraction": (
                        len(required) == 2 and len(produced) == 1
                    ),
                    "is_expansion": (
                        len(required) == 1 and len(produced) == 2
                    ),
                    "provenance_ids": list(provenance),
                })
            _require(
                len(family_ids) == 1
                and {row["is_contraction"] for row in directions}
                == {False, True}
                and {row["is_expansion"] for row in directions}
                == {False, True}
                and set(witnesses_for_family)
                == {role for role, _ in role_columns},
                "signed K4 inverse family has malformed orientations",
            )
            signs = tuple(sorted(
                (role, middle_sign(witness))
                for role, witness in witnesses_for_family.items()
            ))
            role_for_edge = {
                vertices_by_role[role]: role for role, _ in role_columns
            }
            a_vertex, b_vertex, c_vertex = vertices
            s_ab = dict(signs)[role_for_edge[(a_vertex, b_vertex)]]
            s_ac = dict(signs)[role_for_edge[(a_vertex, c_vertex)]]
            s_bc = dict(signs)[role_for_edge[(b_vertex, c_vertex)]]
            _require(s_ac == -s_ab * s_bc,
                     "signed K4 face violates the exact triangle sign law")
            pair_payload = {
                "schema": "plan21_unoriented_zero_interface_pair_v1",
                "endpoint_sides": [
                    [class_data(value) for value in side]
                    for side in endpoint_sides
                ],
            }
            family = {
                "relation_pair_id": stable_digest(pair_payload),
                "relation_family_id": next(iter(family_ids)),
                "edge_signs": dict(signs),
                "witness_ids": {
                    role: witness.term_sha256
                    for role, witness in sorted(witnesses_for_family.items())
                },
                "directions": sorted(
                    directions, key=lambda row: row["operation_id"]
                ),
                "triangle_sign_law_replayed": True,
            }
            families.append(family)
            family_by_face_and_signs[(face_name, signs)] = family
        families.sort(key=lambda row: row["relation_pair_id"])
        signed_faces.append({
            "name": face_name,
            "vertices": list(vertices),
            "edge_roles": [role for role, _ in role_columns],
            "families": families,
            "family_count": len(families),
            "directed_operation_count": sum(
                len(row["directions"]) for row in families
            ),
        })

    edge_rows = []
    witness_by_role_sign: dict[tuple[str, int], object] = {}
    for role, column in (
        ("A", 61_213), ("m", 61_933), ("T", 61_348),
        ("X", 61_258), ("R1", 61_843), ("R2", 62_158),
    ):
        witnesses = tuple(sorted(
            (row for row in edge_witness_by_class.values()
             if row.column == column),
            key=lambda row: row.term_sha256,
        ))
        signed = tuple(sorted((middle_sign(row), row) for row in witnesses))
        _require(len(signed) == 2 and tuple(value for value, _ in signed)
                 == (-1, 1),
                 "signed K4 edge does not have both exact sign variants")
        for sign, witness in signed:
            witness_by_role_sign[(role, sign)] = witness
        edge_rows.append({
            "role": role,
            "vertices": list(vertices_by_role[role]),
            "column": column,
            "witnesses": [
                {"middle_sign": sign, **witness.to_data()}
                for sign, witness in signed
            ],
            "witness_count": len(signed),
        })

    face_role_sets = {
        name: tuple(role for role, _ in rows)
        for name, _, rows in face_specs
    }

    def flat(sign_map: Mapping[str, int]) -> bool:
        for face_name, vertices, role_columns in face_specs:
            role_for_edge = {
                vertices_by_role[role]: role for role, _ in role_columns
            }
            a_vertex, b_vertex, c_vertex = vertices
            if sign_map[role_for_edge[(a_vertex, c_vertex)]] != -(
                sign_map[role_for_edge[(a_vertex, b_vertex)]]
                * sign_map[role_for_edge[(b_vertex, c_vertex)]]
            ):
                return False
        return True

    role_order = ("A", "m", "T", "X", "R1", "R2")
    all_assignments = tuple(
        dict(zip(role_order, values)) for values in product((-1, 1), repeat=6)
    )
    face_defect_patterns = set()
    for assignment in all_assignments:
        defects = []
        for _, vertices, role_columns in face_specs:
            role_for_edge = {
                vertices_by_role[role]: role for role, _ in role_columns
            }
            a_vertex, b_vertex, c_vertex = vertices
            defects.append(-(
                assignment[role_for_edge[(a_vertex, b_vertex)]]
                * assignment[role_for_edge[(b_vertex, c_vertex)]]
                * assignment[role_for_edge[(a_vertex, c_vertex)]]
            ))
        face_defect_patterns.add(tuple(defects))
    vertex_order = (0, 2, 3, 5)
    switching_representatives = set()
    for assignment in all_assignments:
        orbit = []
        for vertex_values in product((-1, 1), repeat=4):
            vertex_sign = dict(zip(vertex_order, vertex_values))
            orbit.append(tuple(
                assignment[role]
                * vertex_sign[vertices_by_role[role][0]]
                * vertex_sign[vertices_by_role[role][1]]
                for role in role_order
            ))
        switching_representatives.add(min(orbit))
    flat_assignments = tuple(row for row in all_assignments if flat(row))
    flat_switching_representatives = set()
    for assignment in flat_assignments:
        orbit = []
        for vertex_values in product((-1, 1), repeat=4):
            vertex_sign = dict(zip(vertex_order, vertex_values))
            orbit.append(tuple(
                assignment[role]
                * vertex_sign[vertices_by_role[role][0]]
                * vertex_sign[vertices_by_role[role][1]]
                for role in role_order
            ))
        flat_switching_representatives.add(min(orbit))
    pinned_sectors = tuple(
        row for row in flat_assignments if row["m"] == row["X"] == 1
    )
    sector_rows = [{
        "edge_signs": dict(row),
        "witness_ids": {
            role: witness_by_role_sign[(role, row[role])].term_sha256
            for role in role_order
        },
    } for row in pinned_sectors]
    sector_rows.sort(key=lambda row: tuple(row["edge_signs"].values()))
    _require(
        len(all_assignments) == 64
        and len(face_defect_patterns) == 8
        and len(switching_representatives) == 8
        and len(flat_assignments) == 8
        and len(flat_switching_representatives) == 1
        and [row["edge_signs"] for row in sector_rows] == [
            {"A": -1, "m": 1, "T": 1, "X": 1,
             "R1": 1, "R2": -1},
            {"A": 1, "m": 1, "T": -1, "X": 1,
             "R1": -1, "R2": 1},
        ],
        "signed K4 flat-sector census changed",
    )

    pinned_family_ids_by_face = {}
    for face in signed_faces:
        pinned = []
        for family in face["families"]:
            signs = family["edge_signs"]
            if (("m" not in signs or signs["m"] == 1)
                    and ("X" not in signs or signs["X"] == 1)):
                pinned.append(family["relation_family_id"])
        pinned_family_ids_by_face[face["name"]] = sorted(pinned)
    expected_pinned_family_ids = {
        "outer_A_m_T": sorted((
            "12538d7cf2e0a876b97e127b51637b2268cbc9f4cde90076c2b4fe9ba53109c4",
            "aa019b2366bf540cacaa88e75d6b34ac251576900b7b50adf4134c7d429d448e",
        )),
        "left_A_X_R1": sorted((
            "1983a9f260e500a4087497fbf786f94776cc42aac25dc58be7e27ee899325d81",
            "f7258b6b2f4578a0c4b7149b330b807bfe7f8cdbdfbb8e2f960ae12c0e06a4b6",
        )),
        "right_T_X_R2": sorted((
            "4d1f31b0ccaed064b7bded23b71704f8a92ee1ed06705c41a43b91d2ddbfaec5",
            "dd3a0dbe86234496fdfec5d12ee5f060469a9f64b32d671b5000a815506b15f6",
        )),
        "remaining_m_R1_R2": sorted((
            "6372beef9f792bee56a992f0da62eb45e6f6c4f908a5e688700620647117b18c",
            "a5941779ab9a93ad735d30c45a4a9c70735df97513f560b2f916de3d7e62bb3b",
        )),
    }
    expected_full_family_ids = {
        "outer_A_m_T": sorted((
            "12538d7cf2e0a876b97e127b51637b2268cbc9f4cde90076c2b4fe9ba53109c4",
            "3fd27a643fbafed80db29ada7f76f2acae3e0af6214d84a365907219d661e756",
            "aa019b2366bf540cacaa88e75d6b34ac251576900b7b50adf4134c7d429d448e",
            "fdf4274d7175ea795794fc1d0576ffa414e4d0b5d482a3a78d211272d3f7964f",
        )),
        "left_A_X_R1": sorted((
            "1983a9f260e500a4087497fbf786f94776cc42aac25dc58be7e27ee899325d81",
            "6b42f3f88ce2fd84ae04a9f913a5f9eac7ac76a35bccad4389d076a60ab7c7d3",
            "6db84c20d79d6d792ac25757463269585f48447c8d6ba10681b5966fe7189644",
            "f7258b6b2f4578a0c4b7149b330b807bfe7f8cdbdfbb8e2f960ae12c0e06a4b6",
        )),
        "right_T_X_R2": sorted((
            "3720588afe61043268e7f5a182987b6e3723bc1debee50bd9feb9d1183c2f70d",
            "4d1f31b0ccaed064b7bded23b71704f8a92ee1ed06705c41a43b91d2ddbfaec5",
            "7534319efb04774cb6135d211bf4b8fe05eb2f8e472bf67c941c8f5a55af477c",
            "dd3a0dbe86234496fdfec5d12ee5f060469a9f64b32d671b5000a815506b15f6",
        )),
        "remaining_m_R1_R2": sorted((
            "6372beef9f792bee56a992f0da62eb45e6f6c4f908a5e688700620647117b18c",
            "8065ffbb6a82b22820dba343ef139dd5c4434cac658fa2feec4076415ecb17dd",
            "a5941779ab9a93ad735d30c45a4a9c70735df97513f560b2f916de3d7e62bb3b",
            "c1b4dd39caa04d7a5369c80fb60252c250e2676b0c3ddc5c6229e1b3134f170f",
        )),
    }
    actual_full_family_ids = {
        face["name"]: sorted(row["relation_family_id"]
                             for row in face["families"])
        for face in signed_faces
    }
    _require(actual_full_family_ids == expected_full_family_ids
             and pinned_family_ids_by_face == expected_pinned_family_ids,
             "pinned m+/X+ face-family slice changed")

    # Record the two coherent derivations of the genuinely derived 2<->2
    # macro.  No literal row may be mistaken for this critical-pair result.
    macro_required = (
        witness_by_role_sign[("T", -1)],
        witness_by_role_sign[("m", 1)],
    )
    macro_produced = (
        witness_by_role_sign[("X", 1)],
        witness_by_role_sign[("R1", -1)],
    )
    macro_required_classes = side_class(macro_required)
    macro_produced_classes = side_class(macro_produced)
    literal_macro_ids = []
    macro_columns = {61_258, 61_348, 61_843, 61_933}
    for operation in operations:
        required, produced = zero_witnesses[operation.operation_id]
        if (len(required) != 2 or len(produced) != 2
                or {row.column for row in required + produced}
                != macro_columns):
            continue
        directed = side_class(required), side_class(produced)
        if directed in {
            (macro_required_classes, macro_produced_classes),
            (macro_produced_classes, macro_required_classes),
        }:
            literal_macro_ids.append(operation.operation_id)
    literal_macro_ids.sort()

    def direction_id(
        face_name: str, required_roles: Sequence[tuple[str, int]],
        produced_roles: Sequence[tuple[str, int]],
    ) -> str:
        signs = tuple(sorted((*required_roles, *produced_roles)))
        family = family_by_face_and_signs[(face_name, signs)]
        required_ids = sorted(witness_by_role_sign[row].term_sha256
                              for row in required_roles)
        produced_ids = sorted(witness_by_role_sign[row].term_sha256
                              for row in produced_roles)
        matches = tuple(
            row["operation_id"] for row in family["directions"]
            if sorted(row["required_witness_ids"]) == required_ids
            and sorted(row["produced_witness_ids"]) == produced_ids
        )
        _require(len(matches) == 1,
                 "signed K4 macro path lacks one literal orientation")
        return matches[0]

    outer_to_a = direction_id(
        "outer_A_m_T", (("T", -1), ("m", 1)), (("A", 1),),
    )
    a_to_left = direction_id(
        "left_A_X_R1", (("A", 1),),
        (("X", 1), ("R1", -1)),
    )
    m_to_remaining = direction_id(
        "remaining_m_R1_R2", (("m", 1),),
        (("R1", -1), ("R2", 1)),
    )
    right_to_x = direction_id(
        "right_T_X_R2", (("T", -1), ("R2", 1)), (("X", 1),),
    )
    left_to_a = direction_id(
        "left_A_X_R1", (("X", 1), ("R1", -1)), (("A", 1),),
    )
    a_to_outer = direction_id(
        "outer_A_m_T", (("A", 1),), (("T", -1), ("m", 1)),
    )
    x_to_right = direction_id(
        "right_T_X_R2", (("X", 1),),
        (("T", -1), ("R2", 1)),
    )
    remaining_to_m = direction_id(
        "remaining_m_R1_R2", (("R1", -1), ("R2", 1)),
        (("m", 1),),
    )
    _require(
        _sparse_add(*(row.entries for row in macro_required))
        == _sparse_add(*(row.entries for row in macro_produced))
        and not literal_macro_ids,
        "pinned K4 critical pair is not a new exact derived macro",
    )
    derived_macro = {
        "schema": "plan21_pinned_k4_critical_pair_macro_v1",
        "required_witness_ids": sorted(row.term_sha256
                                       for row in macro_required),
        "produced_witness_ids": sorted(row.term_sha256
                                       for row in macro_produced),
        "literal_z1_z2_operation_ids": literal_macro_ids,
        "literal_z1_z2_operation_count": len(literal_macro_ids),
        "derivation_paths": [
            {"name": "outer_then_left",
             "operation_ids": [outer_to_a, a_to_left],
             "local_live_arity_trace": [2, 1, 2],
             "maximum_local_live_arity": 2},
            {"name": "remaining_then_right",
             "operation_ids": [m_to_remaining, right_to_x],
             "local_live_arity_trace": [2, 3, 2],
             "maximum_local_live_arity": 3},
        ],
        "inverse_derivation_paths": [
            {"name": "left_then_outer",
             "operation_ids": [left_to_a, a_to_outer],
             "local_live_arity_trace": [2, 1, 2],
             "maximum_local_live_arity": 2},
            {"name": "right_then_remaining",
             "operation_ids": [x_to_right, remaining_to_m],
             "local_live_arity_trace": [2, 3, 2],
             "maximum_local_live_arity": 3},
        ],
        "reversible_from_registered_inverse_orientations": True,
        "symbolic_owner_transport": {
            "input_owner_symbols": ["O_T_minus", "O_m_plus"],
            "outer_then_left": {
                "X_plus": ["O_T_minus", "O_m_plus"],
                "R1_minus": ["O_T_minus", "O_m_plus"],
            },
            "remaining_then_right": {
                "X_plus": ["O_T_minus", "O_m_plus"],
                "R1_minus": ["O_m_plus"],
            },
            "path_dependent_output_roles": ["R1_minus"],
            "owner_transport_path_dependent": True,
            "owner_enrichment_unresolved": True,
        },
        "coefficientwise_replayed": True,
        "authorizes_coordinate_application": False,
    }
    derived_macro["macro_id"] = stable_digest(derived_macro)

    # A monotone all-direction closure is useful as an algebraic saturation
    # diagnostic, but it retains consumed prerequisites.  Keep it explicitly
    # separate from contractions and from the one live owner-aware replay.
    k4_operation_ids = {
        row["operation_id"]
        for face in signed_faces for family in face["families"]
        for row in family["directions"]
    }
    k4_arcs = tuple(
        (operation.operation_id,
         tuple(full_class(row) for row in zero_witnesses[operation.operation_id][0]),
         tuple(full_class(row) for row in zero_witnesses[operation.operation_id][1]))
        for operation in operations if operation.operation_id in k4_operation_ids
    )

    def monotone_closure(
        seed_classes: Sequence[tuple[object, ...]], *, contractions_only: bool,
    ) -> tuple[tuple[object, ...], ...]:
        reached = set(seed_classes)
        while True:
            added = set()
            for _, required_classes, produced_classes in k4_arcs:
                if contractions_only and not (
                    len(required_classes) == 2 and len(produced_classes) == 1
                ):
                    continue
                if set(required_classes) <= reached:
                    added.update(set(produced_classes) - reached)
            if not added:
                return tuple(sorted(reached))
            reached.update(added)

    all_k4_classes = tuple(sorted(edge_witness_by_class))
    singleton_closures = []
    for witness_class_key in all_k4_classes:
        reached = monotone_closure((witness_class_key,),
                                   contractions_only=False)
        singleton_closures.append({
            "seed_witness_id": edge_witness_by_class[
                witness_class_key
            ].term_sha256,
            "reached_witness_ids": sorted(
                edge_witness_by_class[row].term_sha256 for row in reached
            ),
            "reached_count": len(reached),
        })
    singleton_closures.sort(key=lambda row: row["seed_witness_id"])
    singleton_group_map: dict[tuple[str, ...], list[str]] = defaultdict(list)
    for row in singleton_closures:
        singleton_group_map[tuple(row["reached_witness_ids"])].append(
            row["seed_witness_id"]
        )
    singleton_closure_groups = [{
        "seed_witness_ids": sorted(seed_ids),
        "seed_count": len(seed_ids),
        "reached_witness_ids": list(reached_ids),
        "reached_count": len(reached_ids),
    } for reached_ids, seed_ids in sorted(singleton_group_map.items())]

    baseline = (full_class(witness_by_role_sign[("m", 1)]),)
    contraction_baseline_reached = monotone_closure(
        baseline, contractions_only=True,
    )
    contraction_seed_rows = []
    for role in role_order:
        for sign in (-1, 1):
            witness = witness_by_role_sign[(role, sign)]
            seed = full_class(witness)
            reached = monotone_closure(
                tuple(sorted(set(baseline + (seed,)))),
                contractions_only=True,
            )
            reached_set = set(reached)
            contraction_seed_rows.append({
                "seed_role": role,
                "seed_middle_sign": sign,
                "seed_witness_id": witness.term_sha256,
                "reached_count": len(reached),
                "reaches_A_plus": (
                    full_class(witness_by_role_sign[("A", 1)])
                    in reached_set
                ),
                "reaches_T_minus": (
                    full_class(witness_by_role_sign[("T", -1)])
                    in reached_set
                ),
                "reaches_X_plus": (
                    full_class(witness_by_role_sign[("X", 1)])
                    in reached_set
                ),
                "reached_witness_ids": sorted(
                    edge_witness_by_class[row].term_sha256 for row in reached
                ),
            })

    source_ready_k4_ids = sorted(
        operation_id for operation_id in k4_operation_ids
        if set(zero_by_id[operation_id].required_keys) <= set(roots)
    )
    expansion_id = (
        "937c02851711781fbb7b14fc7764d5fb1cfaa6c872eef80a8b6681deb9171dcf"
    )
    _require(source_ready_k4_ids == [expansion_id],
             "named source has an unexpected signed K4 entrance")
    source_expansion = _zero_coordinate_disposition(zero_by_id[expansion_id])
    produced_ids = {
        witness_by_role_sign[("R1", -1)].term_sha256,
        witness_by_role_sign[("R2", 1)].term_sha256,
    }
    produced_rows = tuple(
        row for row in source_expansion.get("result_terms", ())
        if row["term_sha256"] in produced_ids
    )
    _require(
        source_expansion.get("disposition") == "applied"
        and source_expansion.get("source_weight") == 25
        and source_expansion.get("result_weight") == 26
        and source_expansion.get("peak_weight") == 28
        and len(produced_rows) == 2
        and all(row["owners"] == ["seed:0:61933"]
                for row in produced_rows)
        and not any(row["term_sha256"]
                    == witness_by_role_sign[("m", 1)].term_sha256
                    for row in source_expansion["result_terms"]),
        "named m+ expansion lost its live owner/resource semantics",
    )

    r1_minus = witness_by_role_sign[("R1", -1)]
    repair_r1_rows = tuple(
        row for row in repair_direction.produced_terms
        if row.column == r1_minus.column
    )
    _require(
        len(repair_r1_rows) == 1
        and full_class(repair_r1_rows[0]) == full_class(r1_minus)
        and repair_r1_rows[0].term_sha256
        == "7aa3ff0e5eeb1e17c49a0ea9acb1b0c954a8f3be5ea172627e3d4e8ba2d429a9",
        "named repair no longer reproduces the macro-residual R1-minus",
    )
    chart_repair_rows = []
    if chart_result is not None:
        chart_items = {
            row.item_id: row for row in getattr(chart_result, "abstract_items")
        }

        def chart_witness(value: object) -> object:
            witness = witness_from_rank_one(
                value.column, RankOneTerm(space, value.factors),
            )
            _require(witness.term_key == value.term_key,
                     "one-hole chart operand changed its literal tensor")
            return witness

        one_hole_item_ids = (
            tuple(row.item_id for row in next_context_steering.chart_rows)
            if next_context_steering is not None else (
                "1cfce39f39dc6777fbd5f0174bfca69e9904758ee5ea75705924f9cee932c90a",
                "82e719d33b032976f747c49dcb000dd42ed9a589ec29d4314545ed8706beab35",
                "bba60ca744238093e683a0de0cf2835dc56fafecf0ba79cdbd225d5efdf1acb7",
                "e22d0b95b39fd7739fa83f1133b9a6a2c39a6a21555712e56950cf49beef66dd",
            )
        )
        for item_id in one_hole_item_ids:
            item = chart_items[item_id]
            normal = item.normal_form
            required_chart = tuple(chart_witness(row)
                                   for row in normal.required_operands)
            produced_chart = tuple(chart_witness(row)
                                   for row in normal.produced_operands)
            _require(
                len(required_chart) == 1
                and full_class(required_chart[0]) == full_class(obstruction),
                "one-hole macro collision check lost its X-only input",
            )
            at_r1_column = tuple(
                row for row in produced_chart if row.column == r1_minus.column
            )
            if not at_r1_column:
                disposition = "retained_R1_minus_then_repair_duplicate"
            elif (len(at_r1_column) == 1
                  and at_r1_column[0].entries
                  == _sparse_negate(r1_minus.entries)):
                disposition = "R1_minus_canceled_before_repair"
            else:
                disposition = "constructor_R1_column_collision"
            chart_repair_rows.append({
                "item_id": item.item_id,
                "normal_form_id": normal.normal_form_id,
                "produces_named_T": any(
                    full_class(row) == full_class(t) for row in produced_chart
                ),
                "produced_R1_column_terms": [
                    row.to_data() for row in at_r1_column
                ],
                "disposition": disposition,
            })
        chart_repair_rows.sort(key=lambda row: row["item_id"])
        _require(
            len(chart_repair_rows) == 4
            and all(row["produces_named_T"] for row in chart_repair_rows)
            and Counter(row["disposition"] for row in chart_repair_rows)
            == {"retained_R1_minus_then_repair_duplicate": 4},
            f"one-hole R1-minus repair dispositions changed: "
            f"{chart_repair_rows!r}",
        )
    macro_repair_gate = {
        "schema": "plan21_signed_k4_macro_repair_gate_v1",
        "R1_minus": r1_minus.to_data(),
        "R1_minus_witness_class_id": stable_digest({
            "schema": "plan21_signed_k4_witness_class_v1",
            "witness_class": class_data(full_class(r1_minus)),
        }),
        "repair_direction_id": REPAIR_DIRECTION_ID,
        "repair_produced_R1_minus": repair_r1_rows[0].to_data(),
        "repair_produces_same_full_witness": True,
        "chart_residual_disposition_resolved": chart_result is not None,
        "chart_rows": chart_repair_rows,
        "chart_row_count": len(chart_repair_rows),
        "chart_must_consume_or_cancel_R1_minus_before_repair": True,
        "authorizes_macro_coordinate_application": False,
    }
    closure_authority = {
        "schema": "plan21_signed_k4_closure_authority_v1",
        "all_registered_direction_count": len(k4_arcs),
        "all_registered_operation_ids": sorted(k4_operation_ids),
        "contraction_direction_count": sum(
            len(required_classes) == 2 and len(produced_classes) == 1
            for _, required_classes, produced_classes in k4_arcs
        ),
        "contraction_operation_ids": sorted(
            operation_id
            for operation_id, required_classes, produced_classes in k4_arcs
            if len(required_classes) == 2 and len(produced_classes) == 1
        ),
        "monotone_full_class_singleton_closures": singleton_closures,
        "monotone_full_class_singleton_closure_groups": (
            singleton_closure_groups
        ),
        "contraction_only_baseline_witness_ids": [
            witness_by_role_sign[("m", 1)].term_sha256
        ],
        "contraction_only_baseline_reached_witness_ids": sorted(
            edge_witness_by_class[row].term_sha256
            for row in contraction_baseline_reached
        ),
        "contraction_only_single_seed_rows": contraction_seed_rows,
        "named_state_sequential_replay": {
            **source_expansion,
            "consumes_m_plus": True,
            "m_plus_preserved": False,
            "produced_R1_minus_R2_plus": True,
            "m_owner_transferred_to_both_outputs": True,
        },
        "monotone_closure_authorizes_application": False,
        "inverse_expansion_is_not_contraction_authority": True,
    }

    signed_k4_control = {
        "schema": "plan21_independent_signed_middle_factor_k4_v2",
        "middle_vertices": [0, 2, 3, 5],
        "middle_vertex_labels": ["00", "02", "10", "12"],
        "common_outer_factors": [list(row) for row in common_outer],
        "edges": edge_rows,
        "faces": signed_faces,
        "edge_count": len(edge_rows),
        "face_count": len(signed_faces),
        "full_edge_witness_count": len(edge_witness_by_class),
        "full_face_family_count": sum(row["family_count"]
                                      for row in signed_faces),
        "full_directed_operation_count": sum(
            row["directed_operation_count"] for row in signed_faces
        ),
        "directed_operation_tier_histogram": dict(sorted(Counter(
            direction["tier"]
            for face in signed_faces for family in face["families"]
            for direction in family["directions"]
        ).items())),
        "raw_edge_sign_assignment_count": len(all_assignments),
        "face_defect_pattern_count": len(face_defect_patterns),
        "all_signing_switch_orbit_count": len(switching_representatives),
        "flat_sector_switch_orbit_count": len(
            flat_switching_representatives
        ),
        "globally_flat_assignment_count": len(flat_assignments),
        "pinned_X_term_sha256": obstruction.term_sha256,
        "pinned_m_term_sha256": witness_by_role_sign[("m", 1)].term_sha256,
        "pinned_face_family_ids_by_face": pinned_family_ids_by_face,
        "pinned_face_family_count": sum(
            len(row) for row in pinned_family_ids_by_face.values()
        ),
        "pinned_flat_sectors": sector_rows,
        "pinned_flat_sector_count": len(sector_rows),
        "derived_critical_pair_macro": derived_macro,
        "macro_repair_gate": macro_repair_gate,
        "closure_authority": closure_authority,
        "full_registry_complete": True,
    }
    _require(
        len(edge_rows) == 6 and len(edge_witness_by_class) == 12
        and len(signed_faces) == 4
        and sum(row["family_count"] for row in signed_faces) == 16
        and sum(row["directed_operation_count"] for row in signed_faces) == 32
        and signed_k4_control["directed_operation_tier_histogram"]
        == {"Z1": 32}
        and sum(len(row) for row in pinned_family_ids_by_face.values()) == 8
        and len(k4_arcs) == 32
        and closure_authority["contraction_direction_count"] == 16,
        "independent complete signed K4 census changed",
    )
    next_action = (
        "materialize_owner_valid_repair_compatible_X_at_pinned_k4_interface"
    )

    common_leaves = [
        "13d9326281684f5e7880b56614cb9ed219937a10cb413b1968ae1f036ed76384",
        "14319a4d7e937394759ce545facf617093f9d7f527f18179c6f85b6ce2969c14",
    ]
    common_zero = (
        "aafdd58f3757345f5c047dad8c767c845b15ead3b2bd4006cb39680065c6174d"
    )
    chart_rows = (
        (
            "1cfce39f39dc6777fbd5f0174bfca69e9904758ee5ea75705924f9cee932c90a",
            "3ffe230f3ee3a7b8cf9e59f0e45f980f160cad29a60b9ec1672b83b92848bb4c",
            "9bc5a4486537547d6f8f2b1a4933188e9facbfb414f54a92e9d9d11a6ed00f18",
            "9e386c7994b79a1614133b39b3349b96c2ed90457d585cb6888896c02e86192b",
        ),
        (
            "82e719d33b032976f747c49dcb000dd42ed9a589ec29d4314545ed8706beab35",
            "99c59b6c1b0b276e72c374813e27ecb98d51c5d922f5feda8f48ac0f324e9e1b",
            "911b82c850599e301e99e178a5a48f074fd85b200a04a326e4f8d6481d87986d",
            "292fab6344daef2f0fa64a2c8156c725c079eb688ec6dd145ca5508f9be1cd83",
        ),
        (
            "bba60ca744238093e683a0de0cf2835dc56fafecf0ba79cdbd225d5efdf1acb7",
            "fc8439d156e7b1f6c4799e1c63e6c3f97c67303e2390c4244ef27552e1f98dbc",
            "3607d9b6c1b5fd06bb4eb0c52d08a39e45a7a175f15971999fad87e75ecc93e0",
            "f4bcbf44e8a96f21da19301da6d2ff59ae62a14c4ad13154772d01ecfca1848f",
        ),
        (
            "e22d0b95b39fd7739fa83f1133b9a6a2c39a6a21555712e56950cf49beef66dd",
            "2a3751298ff9a1516b2d6800cbeb6cec4d86cb93a174109638f6ec0d89a23683",
            "ec56926b7782109adccd99829c4bb272714854c00721f6d4e0011c9d1861005b",
            "3ee1c352e2645c5eddc94681dfbf5bb586a6759b6cc454c103e2feba7a60be92",
        ),
    )
    expected_chart_rows = [{
        "item_id": item,
        "context_result_id": context,
        "normal_form_id": normal,
        "open_leaf_ids": common_leaves,
        "zero_step_ids": [first_zero, common_zero],
        "required_side_size": 1,
        "zero_step_depth": 2,
        "reason": "required_exact_source_absent",
    } for item, context, normal, first_zero in chart_rows]

    incidence_summaries = []
    for row in incidences:
        operation = zero_by_id.get(row["relation_id"])
        missing = (() if operation is None else tuple(sorted(
            set(operation.required_keys) - fixed_set
        )))
        incidence_summaries.append({
            "relation_id": row["relation_id"],
            "family": row["family"],
            "kind": row["kind"],
            "side": row["side"],
            "obstruction_role": (
                "producer" if row["side"] == "produced" else "consumer"
            ),
            "required_columns": [value["column"]
                                 for value in row["required_terms"]],
            "produced_columns": [value["column"]
                                 for value in row["produced_terms"]],
            "missing_prerequisite_count": (
                None if operation is None else len(missing)
            ),
            "missing_prerequisite_columns": (
                [] if operation is None else [value[0] for value in missing]
            ),
            "endpoint_reachable": (
                None if operation is None else not missing
            ),
        })
    producer_incidences = tuple(
        row for row in incidence_summaries
        if row["family"] == "zero" and row["obstruction_role"] == "producer"
    )
    smallest_producer = (None if not producer_incidences else min(
        producer_incidences, key=lambda row: (
            row["missing_prerequisite_count"],
            len(row["required_columns"]), row["relation_id"],
        ),
    ))
    pair_by_producer = {row["producer_id"]: row for row in pair_controls}
    _require(
        len(open_incidences) == 0 and len(zero_incidences) == 8
        and len(producer_incidences) == 4
        and sum(row["obstruction_role"] == "consumer"
                for row in incidence_summaries
                if row["family"] == "zero") == 4
        and not mismatch_ids and len(a_cut_ids) == 1
        and len(pair_controls) == 4 and not grounded_supplier_ids
        and independent_producer_ids == [
            "1b5d4c84059130fe6e46824e76395ddbb6f26b60ca06efc45235da3602e44108",
            "f375f54b395c052b6d56e50383ef6aa4b3006193e7ded0ee268d9cf4bf2bd051",
        ]
        and dependent_producer_ids == [
            "6396821f36505ce2b5290f91a135b74ad92a5ac0d392c47f1e40f0d3232af199",
            "aa1fbf93571e6dbe81458f6fb61454e91ba90da22566d5728859eb7611e9599c",
        ]
        and pair_by_producer[
            "6396821f36505ce2b5290f91a135b74ad92a5ac0d392c47f1e40f0d3232af199"
        ]["immediate_named_dependencies"] == ["T"]
        and pair_by_producer[
            "aa1fbf93571e6dbe81458f6fb61454e91ba90da22566d5728859eb7611e9599c"
        ]["immediate_named_dependencies"] == ["A"]
        and pair_by_producer[
            "aa1fbf93571e6dbe81458f6fb61454e91ba90da22566d5728859eb7611e9599c"
        ]["paired_consumer_is_a_cut"] is True
        and all(row["missing_prerequisite_count"] == 1
                for row in pair_controls)
        and {
            row["producer_id"]:
            row["missing_prerequisites"][0]["term_sha256"]
            for row in pair_controls
            if row["target_independent_at_immediate_cut"]
        } == {
            "1b5d4c84059130fe6e46824e76395ddbb6f26b60ca06efc45235da3602e44108":
            "8e01a3236eff72dc2065dcdab8815ac15ede93a452453036bcc5b5dc64453457",
            "f375f54b395c052b6d56e50383ef6aa4b3006193e7ded0ee268d9cf4bf2bd051":
            "d6029da89ea9a04a68df9c3b2e6e5d479dda9c6f6f06fd5853110830727721a7",
        }
        and next_action
        == "materialize_owner_valid_repair_compatible_X_at_pinned_k4_interface",
        "independent 61258 context census changed",
    )

    if next_context_steering is not None:
        producer_k4 = next_context_steering.signed_k4_context.to_data()

        def independent_k4_witness_class_id(value: object) -> str:
            return stable_digest({
                "schema": "plan21_signed_k4_witness_class_v1",
                "witness_class": class_data(full_class(value)),
            })

        actual_edge_by_role = {
            row["role"]: row for row in producer_k4.get("edges", ())
        }
        _require(set(actual_edge_by_role) == set(role_order),
                 "producer signed K4 edge roles differ independently")
        for expected_edge in edge_rows:
            actual_edge = actual_edge_by_role[expected_edge["role"]]
            expected_signed = {
                row["middle_sign"]: row
                for row in expected_edge["witnesses"]
            }
            actual_signed = {
                row["edge_sign"]: row
                for row in actual_edge.get("signed_witnesses", ())
            }
            _require(
                actual_edge.get("vertices") == expected_edge["vertices"]
                and actual_edge.get("column") == expected_edge["column"]
                and actual_edge.get("witness_count") == 2
                and set(actual_signed) == {-1, 1},
                "producer signed K4 edge support differs independently",
            )
            for sign, expected_witness in expected_signed.items():
                actual_witness = actual_signed[sign]
                independent_witness = witness_by_role_sign[
                    (expected_edge["role"], sign)
                ]
                _require(
                    actual_witness.get("witness")
                    == independent_witness.to_data()
                    and actual_witness.get("witness_class_id")
                    == independent_k4_witness_class_id(independent_witness),
                    "producer signed K4 full witness class differs independently",
                )

        actual_face_by_name = {
            row["name"]: row for row in producer_k4.get("faces", ())
        }
        _require(set(actual_face_by_name) == set(face_role_sets),
                 "producer signed K4 face names differ independently")
        expected_pinned_pair_ids = []
        for expected_face in signed_faces:
            actual_face = actual_face_by_name[expected_face["name"]]
            expected_family_by_pair = {
                row["relation_pair_id"]: row
                for row in expected_face["families"]
            }
            actual_family_by_pair = {
                row["relation_pair_id"]: row
                for row in actual_face.get("families", ())
            }
            _require(
                actual_face.get("vertices") == expected_face["vertices"]
                and set(actual_face.get("edge_roles", ()))
                == set(expected_face["edge_roles"])
                and set(actual_family_by_pair) == set(expected_family_by_pair),
                "producer signed K4 face-family population differs independently",
            )
            pinned_family_ids = set(
                pinned_family_ids_by_face[expected_face["name"]]
            )
            for pair_id, expected_family in expected_family_by_pair.items():
                actual_family = actual_family_by_pair[pair_id]
                contractions = sorted(
                    row["operation_id"] for row in expected_family["directions"]
                    if row["is_contraction"]
                )
                expansions = sorted(
                    row["operation_id"] for row in expected_family["directions"]
                    if row["is_expansion"]
                )
                _require(
                    dict(actual_family.get("edge_signs", ()))
                    == expected_family["edge_signs"]
                    and actual_family.get("relation_family_ids")
                    == [expected_family["relation_family_id"]]
                    and actual_family.get("forward_operation_ids")
                    == contractions
                    and actual_family.get("reverse_operation_ids")
                    == expansions,
                    "producer signed K4 face orientation differs independently",
                )
                if expected_family["relation_family_id"] in pinned_family_ids:
                    expected_pinned_pair_ids.append(pair_id)

        expected_flat_by_signs = {}
        for assignment in flat_assignments:
            sign_key = tuple((role, assignment[role]) for role in role_order)
            pinned_label = None
            if assignment == {
                "A": -1, "m": 1, "T": 1, "X": 1,
                "R1": 1, "R2": -1,
            }:
                pinned_label = "base"
            elif assignment == {
                "A": 1, "m": 1, "T": -1, "X": 1,
                "R1": -1, "R2": 1,
            }:
                pinned_label = "alternate"
            witness_ids = tuple(
                (role, independent_k4_witness_class_id(
                    witness_by_role_sign[(role, assignment[role])]
                ))
                for role in role_order
            )
            sector_payload = {
                "schema": "plan21_signed_k4_flat_sector_v1",
                "edge_signs": [list(row) for row in sign_key],
                "witness_class_ids": [list(row) for row in witness_ids],
                "pinned_label": pinned_label,
            }
            expected_flat_by_signs[sign_key] = {
                "edge_signs": sector_payload["edge_signs"],
                "witness_class_ids": sector_payload["witness_class_ids"],
                "pinned_label": pinned_label,
                "sector_id": stable_digest(sector_payload),
            }
        actual_flat_by_signs = {
            tuple((str(role), int(sign))
                  for role, sign in row["edge_signs"]): row
            for row in producer_k4.get("flat_sectors", ())
        }

        def expected_macro_path(
            name: str, direction: str, operation_ids: Sequence[str],
            trace: Sequence[int],
            owner_sources: Sequence[tuple[str, Sequence[str]]],
        ) -> dict[str, object]:
            ordered_owners = tuple(sorted(
                (role, tuple(sorted(set(sources))))
                for role, sources in owner_sources
            ))
            payload = {
                "schema": "plan21_signed_k4_macro_path_v1",
                "name": name,
                "direction": direction,
                "operation_ids": list(operation_ids),
                "term_count_trace": list(trace),
                "output_owner_sources": [
                    [role, list(sources)]
                    for role, sources in ordered_owners
                ],
            }
            return {
                "name": name,
                "direction": direction,
                "operation_ids": list(operation_ids),
                "term_count_trace": list(trace),
                "peak_local_arity": max(trace),
                "output_owner_sources": payload["output_owner_sources"],
                "path_id": stable_digest(payload),
            }

        expected_forward_paths = [
            expected_macro_path(
                "outer_then_left", "forward", (outer_to_a, a_to_left),
                (2, 1, 2), (("X", ("T", "m")),
                            ("R1", ("T", "m"))),
            ),
            expected_macro_path(
                "remaining_then_right", "forward",
                (m_to_remaining, right_to_x), (2, 3, 2),
                (("X", ("T", "m")), ("R1", ("m",))),
            ),
        ]
        expected_reverse_paths = [
            expected_macro_path(
                "left_then_outer_inverse", "reverse",
                (left_to_a, a_to_outer), (2, 1, 2),
                (("T", ("R1", "X")), ("m", ("R1", "X"))),
            ),
            expected_macro_path(
                "right_then_remaining_inverse", "reverse",
                (x_to_right, remaining_to_m), (2, 3, 2),
                (("T", ("X",)), ("m", ("R1", "X"))),
            ),
        ]
        producer_macro_payload = {
            "schema": "plan21_signed_k4_derived_macro_v1",
            "required_witness_class_ids": [
                independent_k4_witness_class_id(row)
                for row in macro_required
            ],
            "produced_witness_class_ids": [
                independent_k4_witness_class_id(row)
                for row in macro_produced
            ],
            "forward_path_ids": [row["path_id"]
                                 for row in expected_forward_paths],
            "reverse_path_ids": [row["path_id"]
                                 for row in expected_reverse_paths],
            "literal_registry_operation_ids": literal_macro_ids,
            "source_expansion_operation_id": m_to_remaining,
            "owner_transport_path_dependent": True,
        }
        expected_producer_macro = {
            "schema": "plan21_signed_k4_derived_macro_v1",
            "required_terms": [row.to_data() for row in macro_required],
            "produced_terms": [row.to_data() for row in macro_produced],
            "forward_paths": expected_forward_paths,
            "reverse_paths": expected_reverse_paths,
            "literal_registry_operation_ids": literal_macro_ids,
            "literal_registry_operation_count": len(literal_macro_ids),
            "source_expansion_operation_id": m_to_remaining,
            "coefficientwise_replayed": True,
            "owner_transport_path_dependent": True,
            "authorizes_coordinate_application": False,
            "macro_id": stable_digest(producer_macro_payload),
        }
        _require(
            actual_flat_by_signs == expected_flat_by_signs
            and producer_k4.get("schema")
            == "plan21_signed_middle_factor_k4_v2"
            and producer_k4.get("middle_vertices") == [0, 2, 3, 5]
            and producer_k4.get("middle_vertex_labels")
            == ["00", "02", "10", "12"]
            and producer_k4.get("common_outer_factors")
            == [list(row) for row in common_outer]
            and producer_k4.get("face_count") == 4
            and producer_k4.get("edge_witness_count") == 12
            and producer_k4.get("registered_face_family_count") == 16
            and producer_k4.get("registered_oriented_operation_count") == 32
            and producer_k4.get("pinned_family_pair_ids")
            == sorted(expected_pinned_pair_ids)
            and producer_k4.get("pinned_face_family_count") == 8
            and producer_k4.get("raw_edge_signing_count") == 64
            and producer_k4.get("face_defect_pattern_count") == 8
            and producer_k4.get("all_signing_switch_orbit_count")
            == len(switching_representatives) == 8
            and producer_k4.get("flat_sector_switch_orbit_count")
            == len(flat_switching_representatives) == 1
            and producer_k4.get("flat_sector_count") == 8
            and producer_k4.get("pinned_flat_sector_count") == 2
            and producer_k4.get("pinned_sector_switch_vertices") == [0, 3]
            and producer_k4.get("switching_is_annotation_only") is True
            and producer_k4.get(
                "operational_switching_quotient_authorized"
            ) is False
            and producer_k4.get("derived_critical_pair_macro")
            == expected_producer_macro
            and producer_k4.get("complete_k4_support") is True
            and producer_k4.get("complete_literal_face_registry") is True,
            "producer complete signed K4 atlas differs independently",
        )
        _require(
            next_context_steering.obstruction == obstruction
            and next_context_steering.obstruction_operand_id
            == "96f7d51da9f1909765cffa2778d2e4bc87668c71c7eae88b8c38217cd1d00bad"
            and [row.to_data() for row in next_context_steering.chart_rows]
            == expected_chart_rows
            and next_context_steering.minimal_item_id
            == expected_chart_rows[0]["item_id"]
            and next_context_steering.nonalias_chart_count == 681
            and next_context_steering.open_presentation_count == len(open_rows)
            and next_context_steering.zero_operation_count == len(operations)
            and [row.to_data() for row
                 in next_context_steering.open_incidences]
            == list(open_incidences)
            and [row.to_data() for row
                 in next_context_steering.zero_incidences]
            == list(zero_incidences)
            and [row.to_data() for row
                 in next_context_steering.zero_interface_pairs]
            == pair_controls
            and list(next_context_steering.termkey_factor_mismatch_ids)
            == sorted(mismatch_ids)
            and list(next_context_steering.a_cut_operation_ids) == a_cut_ids
            and next_context_steering.next_action == next_action,
            "producer next-context cross-index differs independently",
        )
        data = next_context_steering.to_data()
        supplied = data.get("steering_sha256")
        _require(_valid_id(supplied)
                 and supplied == stable_digest({
                     key: value for key, value in data.items()
                     if key != "steering_sha256"
                 })
                 and data.get("schema")
                 == "plan21_next_context_steering_v4"
                 and data.get("decision") == "E"
                 and data.get("zero_interface_pairs") == pair_controls
                 and data.get("zero_interface_pair_count") == 4
                 and data.get("grounded_zero_supplier_ids")
                 == grounded_supplier_ids
                 and data.get("grounded_zero_supplier_count") == 0
                 and data.get("target_independent_zero_producer_ids")
                 == independent_producer_ids
                 and data.get("target_dependent_zero_producer_ids")
                 == dependent_producer_ids
                 and data.get("authorizes_coordinate_application") is False
                 and data.get("authorizes_shell_expansion") is False
                 and data.get("new_shell_expanded") is False,
                 "next-context steering digest/scope guard is stale")

    report: dict[str, object] = {
        "kind": "plan21_independent_next_context_steering",
        "status": "passed",
        "decision": "E",
        "obstruction": obstruction.to_data(),
        "obstruction_operand_id": (
            "96f7d51da9f1909765cffa2778d2e4bc87668c71c7eae88b8c38217cd1d00bad"
        ),
        "chart_one_hole_count": len(expected_chart_rows),
        "minimal_item_id": expected_chart_rows[0]["item_id"],
        "nonalias_chart_count": 681,
        "open_presentation_count": len(open_rows),
        "zero_operation_count": len(operations),
        "open_incidence_count": len(open_incidences),
        "zero_incidence_count": len(zero_incidences),
        "incidences": incidence_summaries,
        "zero_producer_incidence_count": len(producer_incidences),
        "smallest_zero_producer_context": smallest_producer,
        "zero_interface_pairs": pair_controls,
        "zero_interface_pair_count": len(pair_controls),
        "grounded_zero_supplier_ids": grounded_supplier_ids,
        "grounded_zero_supplier_count": len(grounded_supplier_ids),
        "target_independent_zero_producer_ids": independent_producer_ids,
        "target_dependent_zero_producer_ids": dependent_producer_ids,
        "signed_k4_context": signed_k4_control,
        "termkey_factor_mismatch_count": len(mismatch_ids),
        "a_cut_incidence_count": len(a_cut_ids),
        "next_action": next_action,
        "authorizes_coordinate_application": False,
        "authorizes_shell_expansion": False,
        "new_shell_expanded": False,
        "factor_side_cross_index_replayed": True,
        "producer_success_booleans_imported": False,
    }
    report["control_sha256"] = stable_digest(report)
    return report


_Operand = tuple[object, tuple[tuple[int, ...], ...]]


def _operand_sort_key(value: _Operand) -> tuple[object, str]:
    """Mirror ``WitnessOperand`` ordering without importing its constructor."""

    term_key, factors = value
    column, entries = term_key
    witness_id = stable_digest({
        "schema": "plan21_witness_operand_v1",
        "term": [column, [list(row) for row in entries]],
        "factors": [list(row) for row in factors],
    })
    return term_key, witness_id


def _canonical_expanding_factors(
    factors: Sequence[Sequence[int]],
) -> tuple[tuple[int, ...], ...]:
    """Resolve bond gauge while preserving the expanded tensor sign."""

    supplied = tuple(tuple(int(value) for value in row) for row in factors)
    _require(len(supplied) == 3 and all(len(row) == 9 and any(row)
                                       for row in supplied),
             "factor gauge is malformed")
    signs = tuple(next(value for value in row if value) for row in supplied)
    _require(all(value in {-1, 1} for value in signs),
             "factor gauge has a nonunit leading coefficient")
    rows = tuple(tuple(sign * value for value in row)
                 for sign, row in zip(signs, supplied))
    if signs[0] * signs[1] * signs[2] == -1:
        rows = (tuple(-value for value in rows[0]), rows[1], rows[2])
    _require(_expanded_factors(rows) == _expanded_factors(supplied),
             "factor gauge resolution changed the rank-one tensor")
    return rows


@dataclass(frozen=True, slots=True)
class _IndependentOpenRow:
    presentation_id: str
    kind: str
    boundary: tuple[tuple[int, int], ...]
    goal_pair: tuple[int, int]
    required: tuple[_Operand, ...]
    produced: tuple[_Operand, ...]
    provenance_ids: tuple[str, ...]


def _open_presentation(value: object) -> _IndependentOpenRow:
    literal = _literal_presentation_row(value, "open")
    _require(bool(getattr(value, "boundary_entries"))
             and getattr(value, "goal_pair") is not None,
             "open row lacks a boundary or goal pair")

    def operand(term: object) -> _Operand:
        unsigned = _expanded_factors(term.factors)
        return ((int(term.column_index), unsigned),
                _canonical_expanding_factors(term.factors))

    required = tuple(sorted((operand(term) for term in literal.required),
                            key=_operand_sort_key))
    produced = tuple(sorted((operand(term) for term in literal.produced),
                            key=_operand_sort_key))
    return _IndependentOpenRow(
        literal.operation_id, str(getattr(value, "kind")),
        tuple(getattr(value, "boundary_entries")),
        tuple(getattr(value, "goal_pair")), required, produced,
        tuple(getattr(value, "provenance_ids")),
    )


def _cancel_operands(
    required: Iterable[_Operand], produced: Iterable[_Operand],
) -> tuple[tuple[_Operand, ...], tuple[_Operand, ...]]:
    return _cancel_sides(required, produced)  # type: ignore[return-value]


def _open_difference(
    positive: _IndependentOpenRow, negative: _IndependentOpenRow,
) -> tuple[tuple[_Operand, ...], tuple[_Operand, ...]]:
    _require(positive.boundary == negative.boundary,
             "boundary comparison used unequal classes")
    required, produced = _cancel_operands(
        positive.required + negative.produced,
        positive.produced + negative.required,
    )
    _require(
        _sparse_add(
            _sum_keys(row[0] for row in produced),
            _sparse_negate(_sum_keys(row[0] for row in required)),
        ) == (),
        "same-boundary difference is not a coefficientwise equality",
    )
    return required, produced


@lru_cache(maxsize=1)
def _independent_base_alias_index() -> Mapping[
    tuple[tuple[_Operand, ...], tuple[_Operand, ...]], tuple[str, ...]
]:
    """Index Z1 and 516+138 aliases by complete factor operands."""

    aliases: dict[
        tuple[tuple[_Operand, ...], tuple[_Operand, ...]], set[str]
    ] = defaultdict(set)

    def witness_operand(value: object) -> _Operand:
        _check_witness(value)
        return (getattr(value, "term_key"),
                _canonical_expanding_factors(getattr(value, "factors")))

    relations, macros, _ = _literal_foundation()
    for row in relations:
        required = tuple(sorted((witness_operand(value)
                                 for value in row.required_terms),
                                key=_operand_sort_key))
        produced = tuple(sorted((witness_operand(value)
                                 for value in row.produced_terms),
                                key=_operand_sort_key))
        aliases[(required, produced)].add(row.directed_id)
    for row in macros:
        required = (witness_operand(row.seed_term),)
        produced = tuple(sorted((witness_operand(value)
                                 for value in row.endpoint_terms),
                                key=_operand_sort_key))
        aliases[(required, produced)].add(row.terminal_id)
    z1, _ = _independent_zero_alphabet()
    for row in z1:
        required = tuple(sorted((
            (key, _canonical_expanding_factors(term.factors))
            for key, term in zip(row.required_keys, row.required)
        ), key=_operand_sort_key))
        produced = tuple(sorted((
            (key, _canonical_expanding_factors(term.factors))
            for key, term in zip(row.produced_keys, row.produced)
        ), key=_operand_sort_key))
        aliases[(required, produced)].add(row.operation_id)
    return {key: tuple(sorted(value)) for key, value in aliases.items()}


@lru_cache(maxsize=1)
def _independent_open_alphabet() -> tuple[_IndependentOpenRow, ...]:
    from u3_plan15_grammar import compile_grammar

    rows = tuple(sorted((
        _open_presentation(row) for row in compile_grammar().productions
        if row.boundary_entries
    ), key=lambda row: row.presentation_id))
    _require(len(rows) == len({row.presentation_id for row in rows}) == 8_946,
             "independent open presentation alphabet changed")
    return rows


def _boundary_census(
    boundaries: Sequence[tuple[tuple[int, int], ...]],
) -> dict[str, object]:
    """Exhaust the class-level signed three-leaf schedule literally."""

    target = TARGET_BOUNDARY
    boundary_id = {
        row: stable_digest({
            "schema": "plan21_boundary_class_key_v1",
            "boundary": [list(value) for value in row],
        }) for row in boundaries
    }
    ordered = tuple(sorted(boundaries, key=lambda row: boundary_id[row]))
    processed = hashlib.sha256()
    algebraic = trivial = 0
    solutions = []
    scheduled = 0
    for first_index, first in enumerate(ordered):
        for second in ordered[first_index:]:
            for first_sign in (-1, 1):
                for second_sign in (-1, 1):
                    row = (
                        boundary_id[first], first_sign,
                        boundary_id[second], second_sign,
                    )
                    encoded = json.dumps(
                        row, separators=(",", ":"), sort_keys=False,
                    ).encode("utf-8")
                    processed.update(len(encoded).to_bytes(4, "big"))
                    processed.update(encoded)
                    scheduled += 1
                    value = _sparse_add(
                        target,
                        first if first_sign == 1 else _sparse_negate(first),
                        second if second_sign == 1 else _sparse_negate(second),
                    )
                    if value:
                        continue
                    algebraic += 1
                    padded = first == second and first_sign == -second_sign
                    if padded:
                        trivial += 1
                    else:
                        solutions.append(row)
    return {
        "boundary_class_count": len(boundaries),
        "scheduled_equation_count": scheduled,
        "algebraic_solution_count": algebraic,
        "trivial_inverse_padding_count": trivial,
        "nontrivial_solution_count": len(solutions),
        "solutions": solutions,
        "processed_ledger_sha256": processed.hexdigest(),
    }


def _compare_open_operand(actual: object, expected: _Operand) -> None:
    actual_key = tuple(getattr(actual, "term_key"))
    actual_factors = tuple(tuple(row) for row in getattr(actual, "factors"))
    _require(
        actual_key == expected[0]
        and actual_factors == expected[1]
        and _expanded_factors(actual_factors) == expected[0][1],
        "producer open operand differs from literal factor expansion: "
        f"actual={(actual_key, actual_factors)!r}, expected={expected!r}",
    )


def independent_boundary_report(
    boundary_atlas: object | None = None,
) -> dict[str, object]:
    """Rebuild every open factor row, target pair, and signed leaf slot."""

    rows = _independent_open_alphabet()
    classes: dict[tuple[tuple[int, int], ...], list[_IndependentOpenRow]] = \
        defaultdict(list)
    for row in rows:
        classes[row.boundary].append(row)
    _require(len(classes) == 531, "open rows left their 531 boundary classes")
    target_rows = tuple(sorted(classes[TARGET_BOUNDARY],
                               key=lambda row: row.presentation_id))
    kinds = Counter(row.kind for row in target_rows)
    _require(
        len(target_rows) == 35
        and kinds == {"primitive_open": 1, "plan14_open_variant": 32,
                      "junction_transport": 2},
        "independent target boundary fiber changed",
    )
    target = next((row for row in target_rows
                   if row.presentation_id.startswith("14319a4d")), None)
    primitive = next((row for row in target_rows
                      if row.presentation_id.startswith("05a782bc")), None)
    _require(target is not None and primitive is not None,
             "target or primitive boundary row is absent")
    live = {witness.term_key for witness, _ in _independent_source().rows}
    pair_rows = []
    target_rows_by_other: dict[str, dict[str, object]] = {}
    for left, right in combinations(target_rows, 2):
        required, produced = _open_difference(left, right)
        pair_rows.append((left.presentation_id, right.presentation_id,
                          required, produced))
        if target.presentation_id in {left.presentation_id,
                                      right.presentation_id}:
            other = right if left is target else left
            target_required, target_produced = _open_difference(target, other)
            missing = tuple(sorted({row[0] for row in target_required} - live))
            target_rows_by_other[other.presentation_id] = {
                "other_presentation_id": other.presentation_id,
                "required_columns": [row[0][0] for row in target_required],
                "produced_columns": [row[0][0] for row in target_produced],
                "missing_columns": [row[0] for row in missing],
                "required": target_required,
                "produced": target_produced,
            }
    one_hole = tuple(value for value in target_rows_by_other.values()
                     if len(value["missing_columns"]) == 1)
    _require(
        len(pair_rows) == 595 and len(target_rows_by_other) == 34
        and len(one_hole) == 1
        and one_hole[0]["other_presentation_id"] == primitive.presentation_id
        and one_hole[0]["missing_columns"] == [A_COLUMN]
        and one_hole[0]["required_columns"] == [A_COLUMN, M_COLUMN]
        and one_hole[0]["produced_columns"] == [T_COLUMN],
        "target-relative source-gap census changed",
    )
    signed = _boundary_census(tuple(classes))
    _require(
        signed["scheduled_equation_count"] == 564_984
        and signed["nontrivial_solution_count"] == 0
        and signed["algebraic_solution_count"] == 0,
        "signed three-open-leaf boundary skeleton changed",
    )
    aliases = _independent_base_alias_index()
    for value in target_rows_by_other.values():
        value["alias_operation_ids"] = list(aliases.get((
            value["required"], value["produced"],
        ), ()))

    if boundary_atlas is not None:
        actual_rows = {row.presentation_id: row
                       for row in boundary_atlas.presentations}
        _require(set(actual_rows) == {row.presentation_id for row in rows},
                 "producer open alphabet differs independently")
        for row in rows:
            actual = actual_rows[row.presentation_id]
            _require(
                actual.kind == row.kind
                and tuple(actual.boundary_entries) == row.boundary
                and tuple(actual.goal_pair) == row.goal_pair
                and tuple(actual.provenance_ids) == row.provenance_ids
                and len(actual.required_operands) == len(row.required)
                and len(actual.produced_operands) == len(row.produced),
                "producer open presentation metadata changed",
            )
            for actual_operand, expected_operand in zip(
                    actual.required_operands, row.required):
                _compare_open_operand(actual_operand, expected_operand)
            for actual_operand, expected_operand in zip(
                    actual.produced_operands, row.produced):
                _compare_open_operand(actual_operand, expected_operand)
        actual_comparisons = {
            (row.left_presentation_id, row.right_presentation_id): row
            for row in boundary_atlas.comparisons
        }
        _require(len(actual_comparisons) == len(pair_rows),
                 "producer comparison population changed")
        for left, right, required, produced in pair_rows:
            comparison = actual_comparisons[(left, right)]
            actual = comparison.normal_form
            actual_required = tuple((row.term_key, row.factors)
                                    for row in actual.required_operands)
            actual_produced = tuple((row.term_key, row.factors)
                                    for row in actual.produced_operands)
            _require(actual_required == required
                     and actual_produced == produced,
                     "producer same-boundary normal form differs independently")
            if target.presentation_id in {left, right}:
                other_id = right if left == target.presentation_id else left
                expected = target_rows_by_other[other_id]
                target_normal = comparison.target_normal_form
                _require(target_normal is not None,
                         "producer target comparison lacks target orientation")
                target_required = tuple((row.term_key, row.factors)
                                        for row in target_normal.required_operands)
                target_produced = tuple((row.term_key, row.factors)
                                        for row in target_normal.produced_operands)
                _require(
                    target_required == expected["required"]
                    and target_produced == expected["produced"]
                    and [row[0] for row in comparison.missing_required_terms]
                    == expected["missing_columns"]
                    and list(comparison.alias_operation_ids)
                    == expected["alias_operation_ids"],
                    "producer target-relative gap/alias differs independently",
                )
        actual_signed = boundary_atlas.signed_boundary_census
        _require(
            actual_signed.scheduled_equation_count
            == signed["scheduled_equation_count"]
            and actual_signed.algebraic_solution_count
            == signed["algebraic_solution_count"]
            and actual_signed.trivial_inverse_padding_count
            == signed["trivial_inverse_padding_count"]
            and actual_signed.processed_ledger_sha256
            == signed["processed_ledger_sha256"]
            and not actual_signed.solutions,
            "producer signed boundary schedule differs independently",
        )
    report: dict[str, object] = {
        "kind": "plan21_independent_boundary_atlas",
        "status": "passed",
        "open_presentation_count": len(rows),
        "boundary_class_count": len(classes),
        "target_presentation_count": len(target_rows),
        "target_kind_counts": dict(sorted(kinds.items())),
        "same_boundary_pair_count": len(pair_rows),
        "target_relative_comparison_count": len(target_rows_by_other),
        "target_one_source_hole_count": len(one_hole),
        "target_one_source_hole_column": A_COLUMN,
        "target_primitive_presentation_id": primitive.presentation_id,
        "signed_three_leaf_census": signed,
        "open_row_promoted_to_coordinate_operation": False,
        "factor_rows_expanded_independently": len(rows),
        "producer_success_booleans_imported": False,
    }
    report["control_sha256"] = stable_digest(report)
    return report


def independent_owner_report(
    owner_ledger: object | None = None,
) -> dict[str, object]:
    """Rebuild the protected old-V occurrence/resource ledger literally."""

    from u3_compiler import compile_columns

    source = _independent_source()
    records = compile_columns()
    protected = tuple(source.profile["v_cells"])
    rows = []
    for witness, owners in source.rows:
        _check_witness(witness)
        hits = tuple(sorted(set(records[witness.column].box_cells)
                            & set(protected)))
        if hits:
            rows.append((witness, tuple(owners), hits))
    rows.sort(key=lambda row: row[0].term_key)
    by_cell = tuple((cell, source.profile["incidence_multiplicities"][cell],
                     tuple(row[0].term_key for row in rows if cell in row[2]))
                    for cell in protected)
    _, m, _, _ = _named_witnesses()
    m_row = next(row for row in rows if row[0] == m)
    _require(
        protected == EXPECTED_OLD_V_CELLS
        and m_row[1] == ("seed:0:61933",)
        and all(row[2] for row in by_cell),
        "independent protected occurrence ledger changed",
    )
    if owner_ledger is not None:
        actual = tuple((row.witness, tuple(row.owners),
                        tuple(row.protected_cells))
                       for row in owner_ledger.occurrences)
        actual_cells = tuple((row.cell, row.source_incidence,
                              tuple(value.term_key
                                    for value in row.occurrences))
                             for row in owner_ledger.cells)
        _require(
            owner_ledger.source_future_id == source.future_id
            and tuple(owner_ledger.protected_cells) == protected
            and actual == tuple(rows)
            and actual_cells == by_cell
            and owner_ledger.m_occurrence.witness == m
            and tuple(owner_ledger.m_occurrence.owners) == m_row[1]
            and tuple(owner_ledger.source_incidence)
            == tuple(source.profile["incidence_multiplicities"]),
            "producer protected-owner ledger differs independently",
        )
    report: dict[str, object] = {
        "kind": "plan21_independent_protected_owner_ledger",
        "status": "passed",
        "source_future_id": source.future_id,
        "protected_cells": list(protected),
        "target_shadow_cells": [288, 293, 369],
        "protected_occurrence_count": len(rows),
        "protected_cell_row_count": len(by_cell),
        "m_term_sha256": m.term_sha256,
        "m_owners": list(m_row[1]),
        "m_consumption_may_not_count_as_repair": True,
        "producer_success_booleans_imported": False,
    }
    report["control_sha256"] = stable_digest(report)
    return report


def _independent_apply_witness_sides(
    rows: Sequence[tuple[object, tuple[str, ...]]],
    required: Sequence[object], produced: Sequence[object],
    *, operation_id: str, core: object, prior_peak: int,
) -> tuple[tuple[tuple[object, tuple[str, ...]], ...],
           Mapping[str, object], dict[str, object]]:
    """Apply one closed full-factor equality without Plan-21 context code."""

    from u3_anchor import fixed_anchor
    from plan20_apoly_check import _independent_profile, _normalize_owned

    for witness in tuple(required) + tuple(produced):
        _check_witness(witness)
    _require(_sum_witnesses(required) == _sum_witnesses(produced),
             "selected operation is not an exact coefficientwise equality")
    live = {witness.term_key: (witness, owners) for witness, owners in rows}
    required_keys = tuple(witness.term_key for witness in required)
    _require(len(required_keys) == len(set(required_keys))
             and all(key in live for key in required_keys),
             "selected operation consumes absent or repeated endpoints")
    _require(all(live[witness.term_key][0] == witness for witness in required),
             "selected operation required factor gauge differs from live source")
    _require(not any(witness.column in set(fixed_anchor().indices)
                     for witness in required),
             "selected operation consumes a sealed anchor occurrence")
    assignments = tuple((key, live[key][1]) for key in required_keys)
    inherited = tuple(sorted({owner for _, owners in assignments
                              for owner in owners}))
    _require(bool(inherited), "selected operation inherited no source owner")
    remaining = tuple(value for key, value in live.items()
                      if key not in set(required_keys))
    pre_weight = len(remaining) + len(produced)
    result, canceled = _normalize_owned((
        *remaining, *((witness, inherited) for witness in produced),
    ))
    profile = _independent_profile(result, core)
    control = {
        "operation_id": operation_id,
        "owner_assignments": assignments,
        "consumed_terms": required_keys,
        "produced_terms": tuple(witness.term_key for witness in produced),
        "pre_normalization_weight": pre_weight,
        "peak_weight": max(prior_peak, pre_weight),
        "result_weight": len(result),
        "canceled_pairs": canceled,
    }
    return result, profile, control


def _compare_exact_effect(
    actual: object, source_profile: Mapping[str, object],
    result_profile: Mapping[str, object], control: Mapping[str, object],
) -> None:
    repaired_v = tuple(sorted(set(source_profile["v_cells"])
                              - set(result_profile["v_cells"])))
    damaged_v = tuple(sorted(set(result_profile["v_cells"])
                             - set(source_profile["v_cells"])))
    _require(
        actual is not None
        and tuple(actual.owner_assignment) == control["owner_assignments"]
        and tuple(actual.consumed_terms) == control["consumed_terms"]
        and tuple(actual.produced_terms) == control["produced_terms"]
        and actual.result_weight == control["result_weight"]
        and actual.peak_weight == control["peak_weight"]
        and tuple(actual.canceled_pairs) == control["canceled_pairs"]
        and tuple(actual.source_v_cells) == tuple(source_profile["v_cells"])
        and tuple(actual.result_v_cells) == tuple(result_profile["v_cells"])
        and tuple(actual.repaired_v_cells) == repaired_v
        and tuple(actual.damaged_v_cells) == damaged_v
        and tuple(actual.result_u0_cells) == tuple(result_profile["u0_cells"])
        and tuple(actual.result_u1_cells) == tuple(result_profile["u1_cells"]),
        "producer selected exact effect differs independently",
    )


def _independent_final_protected_disposition(
    source: object,
    final_rows: Sequence[tuple[object, tuple[str, ...]]],
    final_profile: Mapping[str, object], consumed_keys: Sequence[object],
    actual: object | None,
) -> bool:
    """Rebuild the two-stage protected-owner result, including lost ``m``."""

    from u3_compiler import compile_columns

    protected_cells = tuple(source.profile["v_cells"])
    protected_set = set(protected_cells)
    columns = compile_columns()
    occurrences = tuple(sorted((
        (witness, tuple(owners), tuple(sorted(
            set(columns[witness.column].box_cells) & protected_set
        )))
        for witness, owners in source.rows
        if set(columns[witness.column].box_cells) & protected_set
    ), key=lambda row: row[0].term_key))
    consumed_set = set(consumed_keys)
    consumed = tuple(row for row in occurrences
                     if row[0].term_key in consumed_set)
    post = {witness.term_key: (witness, tuple(owners))
            for witness, owners in final_rows}
    restored = tuple(row for row in consumed
                     if post.get(row[0].term_key) == row[:2])
    lost = tuple(row for row in consumed if row not in set(restored))
    source_keys = {row[0].term_key for row in occurrences}
    consumed_owners = {owner for _, owners, _ in consumed for owner in owners}
    transfers = tuple(sorted(
        (witness.term_key, tuple(owners))
        for witness, owners in final_rows
        if witness.term_key not in source_keys
        and bool(set(owners) & consumed_owners)
    ))
    before = tuple(source.profile["incidence_multiplicities"])
    after = tuple(final_profile["incidence_multiplicities"])
    delta = tuple(new - old for old, new in zip(before, after))
    cell_rows = tuple((cell, before[cell], delta[cell], after[cell])
                      for cell in protected_cells)

    def occurrence_key(value: object) -> tuple[object, tuple[str, ...], tuple[int, ...]]:
        return (
            getattr(value, "witness"), tuple(getattr(value, "owners")),
            tuple(getattr(value, "protected_cells")),
        )

    expected_m_lost = any(witness.column == M_COLUMN
                          for witness, _, _ in lost)
    data = _to_data(actual, include_trace=False)
    _require(
        actual is not None and isinstance(data, Mapping)
        and tuple(occurrence_key(row) for row in actual.consumed) == consumed
        and tuple(occurrence_key(row)
                  for row in actual.restored_same_owner) == restored
        and tuple(occurrence_key(row) for row in actual.lost) == lost
        and tuple(actual.owner_transfers) == transfers
        and tuple(actual.incidence_before) == before
        and tuple(actual.incidence_delta) == delta
        and tuple(actual.incidence_after) == after
        and tuple(actual.protected_cell_rows) == cell_rows
        and actual.m_lost is expected_m_lost
        and data.get("m_lost") is expected_m_lost,
        "sequential protected-owner disposition differs independently",
    )
    return not expected_m_lost


def _compare_sequential_summary(
    actual: object, *, repaired_old_v_cells: Sequence[int],
    damaged_v_cells: Sequence[int], result_weight: int | None,
    peak_weight: int | None, closed_target: bool,
    brent_equations_verified: bool,
    protected_owner_context_preserved: bool,
) -> None:
    """Bind the public positive-path routing fields to literal replay.

    Plan-21's outer decision consumes the compact serialization rather than
    the nested Plan-20 effect row.  Checking only the nested row would let an
    exact repair be silently routed as if no repair existed, so both the live
    object properties and their deliberately cased interchange keys are part
    of the independent contract.
    """

    repaired = tuple(sorted(int(row) for row in repaired_old_v_cells))
    damaged = tuple(sorted(int(row) for row in damaged_v_cells))
    strict = bool(repaired) and protected_owner_context_preserved
    data = _to_data(actual, include_trace=False)
    _require(
        isinstance(data, Mapping)
        and getattr(actual, "strict_old_v_repair", None) is strict
        and tuple(getattr(actual, "repaired_old_v_cells", ())) == repaired
        and tuple(getattr(actual, "damaged_v_cells", ())) == damaged
        and getattr(actual, "result_weight", None) == result_weight
        and getattr(actual, "peak_weight", None) == peak_weight
        and getattr(actual, "closed_target", None) is closed_target
        and getattr(actual, "protected_owner_context_preserved", None)
        is protected_owner_context_preserved
        and data.get("strict_old_V_repair") is strict
        and data.get("protected_owner_context_preserved")
        is protected_owner_context_preserved
        and tuple(data.get("repaired_old_V", ())) == repaired
        and tuple(data.get("damaged_V", ())) == damaged
        and data.get("result_weight") == result_weight
        and data.get("peak_weight") == peak_weight
        and data.get("closed_target") is closed_target
        and data.get("brent_equations_verified")
        is brent_equations_verified,
        "sequential effect routing summary differs from literal replay",
    )


def _independent_m3_brent_replay(
    witnesses: Sequence[object],
) -> bool:
    """Evaluate the 729 ``<3,3,3>`` equations without Brent helpers."""

    dense = [0] * 729
    nonzero_presentation = True
    for witness in witnesses:
        factors = tuple(tuple(int(value) for value in factor)
                        for factor in getattr(witness, "factors"))
        _require(len(factors) == 3 and all(len(row) == 9 for row in factors),
                 "Brent replay received malformed literal factors")
        nonzero_presentation &= all(any(value for value in row)
                                    for row in factors)
        for cell, coefficient in _expanded_factors(factors):
            dense[cell] += coefficient
    for first in range(9):
        i, j = divmod(first, 3)
        for second in range(9):
            j_prime, k = divmod(second, 3)
            for third in range(9):
                i_prime, k_prime = divmod(third, 3)
                expected = int(j == j_prime and i == i_prime and k == k_prime)
                cell = 81 * first + 9 * second + third
                if dense[cell] != expected:
                    return False
    return bool(nonzero_presentation)


def independent_effect_report(
    effect_result: object | None, chart_result: object | None = None,
) -> dict[str, object]:
    """Replay every available selected stage and classify its eligibility.

    Selection is deliberately weaker than success.  A closed constructor can
    apply exactly and still lose ``T``, block the registered repair, or finish
    without repairing an old ``V`` cell.  Those are measured, ineligible
    outcomes rather than checker failures; only a claimed literal stage that
    disagrees with the independent replay is an acceptance failure.
    """

    def finish(**values: object) -> dict[str, object]:
        values.setdefault("closed_target", False)
        values.setdefault("brent_equations_verified", False)
        values.setdefault("protected_owner_context_preserved", False)
        report: dict[str, object] = {
            "kind": "plan21_independent_selected_effect",
            "status": "passed",
            "producer_success_booleans_imported": False,
            **values,
        }
        report["control_sha256"] = stable_digest(report)
        return report

    if effect_result is None:
        if chart_result is not None:
            _require(getattr(chart_result, "selected_effect", None) is None,
                     "chart hides a selected effect from the checker")
            _require(getattr(chart_result, "selected_item_id", None) is None,
                     "chart names a selected item without its replay")
        return finish(
            selected=False,
            constructor_replays=0,
            repair_replays=0,
            replay_disposition="no_coordinate_applicable_selection",
            eligible_for_orbit_microclosure=False,
            strict_old_v_repair=False,
        )

    if chart_result is not None:
        chart_effect = getattr(chart_result, "selected_effect", None)
        _require(
            chart_effect is effect_result
            or (chart_effect is not None
                and _to_data(chart_effect, include_trace=False)
                == _to_data(effect_result, include_trace=False)),
            "checker received a different selected effect from the chart",
        )
        _require(getattr(chart_result, "selected_item_id", None)
                 == getattr(effect_result, "candidate_id", None),
                 "selected effect does not belong to the selected chart item")

    constructor = effect_result.constructor
    candidate = constructor.candidate
    _require(candidate is not None,
             "selected effect omitted its closed literal constructor")
    _require(
        not tuple(candidate.boundary_entries)
        and _sum_witnesses(candidate.required_terms)
        == _sum_witnesses(candidate.produced_terms),
        "selected constructor is not a literal closed equality",
    )
    source = _independent_source()
    try:
        constructor_rows, constructor_profile, constructor_control = \
            _independent_apply_witness_sides(
                source.rows, tuple(candidate.required_terms),
                tuple(candidate.produced_terms),
                operation_id=(
                    getattr(constructor.effect, "operation_id", None)
                    or stable_digest({
                        "schema": "plan21_atomic_closed_operation_v1",
                        "candidate": candidate.candidate_id,
                        "required": [row.to_data()
                                     for row in candidate.required_terms],
                        "produced": [row.to_data()
                                     for row in candidate.produced_terms],
                    })
                ),
                core=source.core, prior_peak=source.peak_weight,
            )
    except (Plan21ApolyCheckError, ValueError) as exc:
        _require(
            constructor.effect is None and not constructor.applied
            and str(getattr(effect_result, "reason", "")).startswith(
                "constructor_not_applied:"
            ),
            "producer claims a constructor stage rejected independently",
        )
        _compare_sequential_summary(
            effect_result, repaired_old_v_cells=(), damaged_v_cells=(),
            result_weight=None, peak_weight=None, closed_target=False,
            brent_equations_verified=False,
            protected_owner_context_preserved=False,
        )
        return finish(
            selected=True,
            candidate_id=candidate.candidate_id,
            constructor_replays=1,
            repair_replays=0,
            constructor_completed=False,
            repair_completed=False,
            replay_disposition="ineligible_constructor_blocked",
            independent_constructor_block=str(exc),
            eligible_for_orbit_microclosure=False,
            repaired_old_v_cells=[],
            damaged_v_cells=[],
            strict_old_v_repair=False,
        )

    _require(constructor.effect is not None and constructor.applied,
             "independent constructor applies but producer reports a block")
    _compare_exact_effect(
        constructor.effect, source.profile, constructor_profile,
        constructor_control,
    )
    actual_constructor = tuple(
        (row.witness, tuple(row.owners))
        for row in constructor.effect.poststate.terms
    )
    _require(actual_constructor == constructor_rows,
             "selected constructor factor/owner state differs independently")
    _, _, t, repair = _named_witnesses()
    constructor_live = {witness.term_key: witness
                        for witness, _ in constructor_rows}
    if constructor_live.get(t.term_key) != t:
        _require(
            effect_result.repair_effect is None
            and not effect_result.applied
            and effect_result.reason == "constructed_T_did_not_survive",
            "producer did not classify an independently absorbed T",
        )
        _compare_sequential_summary(
            effect_result, repaired_old_v_cells=(), damaged_v_cells=(),
            result_weight=None, peak_weight=None, closed_target=False,
            brent_equations_verified=False,
            protected_owner_context_preserved=False,
        )
        return finish(
            selected=True,
            candidate_id=candidate.candidate_id,
            constructor_replays=1,
            repair_replays=0,
            constructor_completed=True,
            repair_completed=False,
            source_weight=len(source.rows),
            result_weight=len(constructor_rows),
            peak_weight=constructor_control["peak_weight"],
            replay_disposition="exact_constructor_ineligible_target_absorbed",
            eligible_for_orbit_microclosure=False,
            source_v_cells=list(source.profile["v_cells"]),
            result_v_cells=list(constructor_profile["v_cells"]),
            repaired_old_v_cells=[],
            damaged_v_cells=list(sorted(
                set(constructor_profile["v_cells"])
                - set(source.profile["v_cells"])
            )),
            strict_old_v_repair=False,
        )

    repair_operation_id = (
        getattr(effect_result.repair_effect, "operation_id", None)
        or stable_digest({
            "schema": "plan21_generic_named_repair_v1",
            "registered_direction": repair.directed_id,
        })
    )
    try:
        final_rows, final_profile, repair_control = \
            _independent_apply_witness_sides(
                constructor_rows, tuple(repair.required_terms),
                tuple(repair.produced_terms),
                operation_id=repair_operation_id,
                core=source.core,
                prior_peak=constructor_control["peak_weight"],
            )
    except (Plan21ApolyCheckError, ValueError) as exc:
        _require(
            effect_result.repair_effect is None
            and not effect_result.applied
            and str(effect_result.reason).startswith("repair_not_applied:"),
            "producer claims a repair stage rejected independently",
        )
        _compare_sequential_summary(
            effect_result, repaired_old_v_cells=(), damaged_v_cells=(),
            result_weight=None, peak_weight=None, closed_target=False,
            brent_equations_verified=False,
            protected_owner_context_preserved=False,
        )
        return finish(
            selected=True,
            candidate_id=candidate.candidate_id,
            constructor_replays=1,
            repair_replays=1,
            constructor_completed=True,
            repair_completed=False,
            source_weight=len(source.rows),
            result_weight=len(constructor_rows),
            peak_weight=constructor_control["peak_weight"],
            replay_disposition="exact_constructor_ineligible_repair_blocked",
            independent_repair_block=str(exc),
            eligible_for_orbit_microclosure=False,
            source_v_cells=list(source.profile["v_cells"]),
            result_v_cells=list(constructor_profile["v_cells"]),
            repaired_old_v_cells=[],
            damaged_v_cells=list(sorted(
                set(constructor_profile["v_cells"])
                - set(source.profile["v_cells"])
            )),
            strict_old_v_repair=False,
        )

    _require(
        effect_result.repair_effect is not None
        and effect_result.applied and effect_result.reason == "applied",
        "independent repair applies but producer reports a block",
    )
    _compare_exact_effect(
        effect_result.repair_effect, constructor_profile, final_profile,
        repair_control,
    )
    repaired_old = tuple(sorted(set(source.profile["v_cells"])
                                - set(final_profile["v_cells"])))
    damaged = tuple(sorted(set(final_profile["v_cells"])
                           - set(source.profile["v_cells"])))
    actual_final = tuple((row.witness, tuple(row.owners))
                         for row in effect_result.repair_effect.poststate.terms)
    _require(actual_final == final_rows,
             "selected final factor/owner state differs independently")
    mask_closed = bool(
        not tuple(source.core.boundary_entries)
        and not tuple(final_profile["v_cells"])
        and not tuple(final_profile["u_c_cells"])
        and not tuple(final_profile["u0_cells"])
        and not tuple(final_profile["u1_cells"])
    )
    brent_equations_verified = _independent_m3_brent_replay(
        tuple(witness for witness, _ in final_rows)
    )
    closed_target = bool(mask_closed and brent_equations_verified)
    protected_preserved = _independent_final_protected_disposition(
        source, final_rows, final_profile,
        tuple(constructor_control["consumed_terms"])
        + tuple(repair_control["consumed_terms"]),
        effect_result.final_protected,
    )
    strict_repair = bool(repaired_old) and protected_preserved
    _compare_sequential_summary(
        effect_result, repaired_old_v_cells=repaired_old,
        damaged_v_cells=damaged, result_weight=len(final_rows),
        peak_weight=repair_control["peak_weight"],
        closed_target=closed_target,
        brent_equations_verified=closed_target,
        protected_owner_context_preserved=protected_preserved,
    )
    return finish(
        selected=True,
        candidate_id=candidate.candidate_id,
        constructor_replays=1,
        repair_replays=1,
        constructor_completed=True,
        repair_completed=True,
        source_weight=len(source.rows),
        result_weight=len(final_rows),
        peak_weight=repair_control["peak_weight"],
        source_v_cells=list(source.profile["v_cells"]),
        result_v_cells=list(final_profile["v_cells"]),
        repaired_old_v_cells=list(repaired_old),
        damaged_v_cells=list(damaged),
        replay_disposition=(
            "strict_old_v_repair"
            if strict_repair else (
                "exact_ineligible_protected_owner_loss"
                if repaired_old else "exact_ineligible_no_old_v_repair"
            )
        ),
        eligible_for_orbit_microclosure=strict_repair,
        strict_old_v_repair=strict_repair,
        protected_owner_context_preserved=protected_preserved,
        closed_target=closed_target,
        brent_equations_verified=closed_target,
    )


def _check_external_normal_form(value: object) -> None:
    required = tuple(getattr(value, "required_operands"))
    produced = tuple(getattr(value, "produced_operands"))
    for operand in required + produced:
        _require(
            _expanded_factors(operand.factors) == operand.term_key[1]
            and _canonical_expanding_factors(operand.factors)
            == tuple(operand.factors),
            "chart normal form contains an unresolved factor operand",
        )
    boundary = _sparse_add(
        _sum_keys(row.term_key for row in produced),
        _sparse_negate(_sum_keys(row.term_key for row in required)),
    )
    _require(boundary == tuple(getattr(value, "boundary_entries")),
             "chart normal form does not replay its literal boundary")
    _require(not (Counter(required) & Counter(produced)),
             "chart normal form failed exact multiset cancellation")
    _require(len(tuple(getattr(value, "leaf_orientations"))) <= 3
             and len(tuple(getattr(value, "zero_step_ids"))) <= 2,
             "chart normal form escaped its leaf/zero-step budget")


def _control_operand(value: object) -> _Operand:
    if hasattr(value, "term_key") and hasattr(value, "factors"):
        key = getattr(value, "term_key")
        factors = _canonical_expanding_factors(getattr(value, "factors"))
    else:
        key, factors = value
        factors = _canonical_expanding_factors(factors)
    _require(_expanded_factors(factors) == key[1],
             "chart control operand factors changed its TermKey")
    return key, factors


def _control_operand_id(value: _Operand) -> str:
    return stable_digest({
        "schema": "plan21_witness_operand_v1",
        "term": [value[0][0], [list(row) for row in value[0][1]]],
        "factors": [list(row) for row in value[1]],
    })


def _control_operand_data(value: _Operand) -> dict[str, object]:
    return {
        "term": [value[0][0], [list(row) for row in value[0][1]]],
        "factors": [list(row) for row in value[1]],
        "witness_id": _control_operand_id(value),
    }


def _control_operand_sort(value: _Operand) -> tuple[object, str]:
    return value[0], _control_operand_id(value)


def _control_operands(values: Iterable[object]) -> tuple[_Operand, ...]:
    return tuple(sorted((_control_operand(row) for row in values),
                        key=_control_operand_sort))


def _control_equality_id(
    required: Sequence[_Operand], produced: Sequence[_Operand],
) -> str:
    return stable_digest({
        "schema": "plan21_external_equality_key_v1",
        "boundary": [],
        "required": [_control_operand_data(row) for row in required],
        "produced": [_control_operand_data(row) for row in produced],
    })


def _control_proposal(
    stage: str, payload: tuple[object, ...],
) -> tuple[str, str, tuple[object, ...]]:
    return stable_digest({
        "schema": "plan21_constructor_proposal_v1",
        "stage": stage, "payload": list(payload),
    }), stage, payload


def _control_replace(
    values: Sequence[_Operand], source: Sequence[_Operand],
    replacement: Sequence[_Operand],
) -> tuple[_Operand, ...] | None:
    have = Counter(values)
    need = Counter(source)
    if any(have[row] < count for row, count in need.items()):
        return None
    have.subtract(need)
    have.update(replacement)
    return tuple(sorted((row for row, count in have.items()
                         for _ in range(count)), key=_control_operand_sort))


def _control_cancel(
    required: Iterable[_Operand], produced: Iterable[_Operand],
) -> tuple[tuple[_Operand, ...], tuple[_Operand, ...]]:
    left, right = _cancel_sides(required, produced)
    return (tuple(sorted(left, key=_control_operand_sort)),
            tuple(sorted(right, key=_control_operand_sort)))


def _control_normal_data(
    required: Sequence[_Operand], produced: Sequence[_Operand],
    leaves: Sequence[tuple[str, int]], zero_steps: Sequence[str],
) -> dict[str, object]:
    payload: dict[str, object] = {
        "schema": "plan21_external_normal_form_v1",
        "boundary": [],
        "required": [_control_operand_data(row) for row in required],
        "produced": [_control_operand_data(row) for row in produced],
        "leaf_orientations": [[row, sign] for row, sign in leaves],
        "zero_step_ids": list(zero_steps),
    }
    return {**payload, "normal_form_id": stable_digest(payload)}


@dataclass(slots=True)
class _ChartStateControl:
    equality_id: str
    required: tuple[_Operand, ...]
    produced: tuple[_Operand, ...]
    leaves: tuple[tuple[str, int], ...]
    zero_steps: tuple[str, ...]
    depth: int
    derivations: set[str]
    aliases: set[str]


@dataclass(frozen=True, slots=True)
class _ChartRewriteControl:
    operation_id: str
    tier: str
    orientation: int
    source: tuple[_Operand, ...]
    replacement: tuple[_Operand, ...]


def _control_junction_count(
    required: Sequence[_Operand], produced: Sequence[_Operand],
) -> int:
    from u3_anchor import spatial_class
    from u3_compiler import compile_columns

    columns = compile_columns()
    return sum(spatial_class(columns[row[0][0]]) == "junction"
               for row in tuple(required) + tuple(produced))


def _control_abstract_data(state: _ChartStateControl) -> dict[str, object]:
    normal = _control_normal_data(
        state.required, state.produced, state.leaves, state.zero_steps,
    )
    payload: dict[str, object] = {
        "schema": "plan21_abstract_constructor_item_v1",
        "normal_form": normal,
        "open_leaf_ids": sorted(row for row, _ in state.leaves),
        "zero_step_descriptors": list(state.zero_steps),
        "junction_witness_count": _control_junction_count(
            state.required, state.produced,
        ),
        "depth": state.depth,
        "derivation_ids": sorted(state.derivations),
    }
    return {**payload, "item_id": stable_digest(payload)}


def _control_coordinate_item(
    state: _ChartStateControl, abstract_data: Mapping[str, object],
    owner_ledger: object,
) -> dict[str, object] | None:
    """Independently test one closed equality in the named coordinate state."""

    from exact_linalg import Z
    from tensor_scheme import MatrixFormat, RankOneTerm
    from u3_anchor import fixed_anchor
    from u3_plan18_cover import witness_from_rank_one
    from plan20_apoly_check import (
        _effect_trace_id, _future_id, _independent_profile, _normalize_owned,
    )

    space = MatrixFormat(3, 3, 3).tensor_space(Z)

    def witness(operand: _Operand) -> object:
        value = witness_from_rank_one(
            operand[0][0], RankOneTerm(space, operand[1]),
        )
        _require(value.term_key == operand[0],
                 "chart coordinate operand reconstruction changed TermKey")
        return value

    required = tuple(witness(row) for row in state.required)
    produced = tuple(witness(row) for row in state.produced)
    source = _independent_source()
    live = {row.term_key: (row, owners) for row, owners in source.rows}
    required_keys = tuple(row.term_key for row in required)
    if (len(required_keys) != len(set(required_keys))
            or len({row.column for row in required}) != len(required)
            or any(key not in live for key in required_keys)):
        return None
    if any(_canonical_expanding_factors(live[row.term_key][0].factors)
           != _canonical_expanding_factors(row.factors) for row in required):
        return None
    if (len({row.term_key for row in produced}) != len(produced)
            or len({row.column for row in produced}) != len(produced)
            or any(row.column in set(fixed_anchor().indices)
                   for row in required)):
        return None
    assignments = tuple((key, live[key][1]) for key in required_keys)
    inherited = tuple(sorted({owner for _, owners in assignments
                              for owner in owners}))
    if not inherited:
        return None
    remaining = tuple(value for key, value in live.items()
                      if key not in set(required_keys))
    pre_weight = len(remaining) + len(produced)
    if max(source.peak_weight, pre_weight) > 32:
        return None
    try:
        result, _ = _normalize_owned((
            *remaining, *((row, inherited) for row in produced),
        ))
    except Exception:
        return None
    _require(_sum_witnesses(required) == _sum_witnesses(produced),
             "coordinate chart candidate is not a closed exact equality")
    result_profile = _independent_profile(result, source.core)
    candidate_id = str(abstract_data["item_id"])
    operation_payload = {
        "schema": "plan21_atomic_closed_operation_v1",
        "candidate": candidate_id,
        "required": [row.to_data() for row in required],
        "produced": [row.to_data() for row in produced],
    }
    operation_id = stable_digest(operation_payload)
    result_future = _future_id(source.core, result)
    trace_id = _effect_trace_id(operation_id, source.profile, result_profile)
    incidence_id = stable_digest({
        "schema": "plan20_exact_effect_incidence_v1",
        "source": source.future_id,
        "result": result_future,
        "operation": operation_id,
        "owners": [
            [[key[0], [list(value) for value in key[1]]], list(owners)]
            for key, owners in assignments
        ],
        "effect_trace": trace_id,
    })
    protected_by_key = {row.witness.term_key: row
                        for row in owner_ledger.occurrences}
    consumed = tuple(sorted(set(required_keys) & set(protected_by_key)))
    post = {row.term_key: (row, owners) for row, owners in result}
    restored = tuple(sorted(
        key for key in consumed if key in post
        and post[key][0] == protected_by_key[key].witness
        and post[key][1] == protected_by_key[key].owners
    ))
    payload: dict[str, object] = {
        "schema": "plan21_applicable_constructor_item_v1",
        "abstract_item_id": candidate_id,
        "source_future_id": source.future_id,
        "owner_assignments": [
            [[key[0], [list(value) for value in key[1]]], list(owners)]
            for key, owners in assignments
        ],
        "protected_consumed": [
            [key[0], [list(value) for value in key[1]]]
            for key in consumed
        ],
        "protected_restored": [
            [key[0], [list(value) for value in key[1]]]
            for key in restored
        ],
        "context_result_id": incidence_id,
    }
    return {**payload, "item_id": stable_digest(payload)}


def _control_coordinate_attempt(
    state: _ChartStateControl, abstract_data: Mapping[str, object],
    owner_ledger: object,
) -> tuple[dict[str, object] | None, dict[str, object]]:
    """Rebuild one default coordinate attempt without its disposition flag.

    All rows in the declared Plan-21 box stop before an exact coordinate
    effect: either an oriented equality is an inherited alias, or its literal
    sides fail an endpoint/resource guard.  Reconstructing the complete
    blocked ``CandidateApplication`` payload binds both the precise reason
    and its context digest, while ``missing_required_terms`` records the
    resource obstruction independently of that reason's precedence.
    """

    from exact_linalg import Z
    from tensor_scheme import MatrixFormat, RankOneTerm
    from u3_plan18_cover import witness_from_rank_one

    space = MatrixFormat(3, 3, 3).tensor_space(Z)

    def witness(operand: _Operand) -> object:
        value = witness_from_rank_one(
            operand[0][0], RankOneTerm(space, operand[1]),
        )
        _require(value.term_key == operand[0],
                 "coordinate-attempt factors changed their TermKey")
        return value

    required = tuple(sorted(
        (witness(row) for row in state.required),
        key=lambda row: (row.term_key,
                         _canonical_expanding_factors(row.factors)),
    ))
    produced = tuple(sorted(
        (witness(row) for row in state.produced),
        key=lambda row: (row.term_key,
                         _canonical_expanding_factors(row.factors)),
    ))
    source = _independent_source()
    live = {row.term_key: (row, owners) for row, owners in source.rows}
    missing = tuple(sorted(set(row.term_key for row in required) - set(live)))
    missing_by_term: dict[object, _Operand] = {}
    for row in state.required:
        if row[0] not in set(missing):
            continue
        old = missing_by_term.setdefault(row[0], row)
        _require(old == row,
                 "one missing TermKey acquired conflicting factor witnesses")
    missing_operands = tuple(sorted(
        missing_by_term.values(), key=_control_operand_sort,
    ))

    candidate_id = str(abstract_data["item_id"])
    candidate_data = {
        "candidate_id": candidate_id,
        "required_terms": [row.to_data() for row in required],
        "produced_terms": [row.to_data() for row in produced],
        "boundary_entries": [],
        "provenance_ids": list(abstract_data["derivation_ids"]),
    }

    reason = None
    for row in required:
        live_row = live.get(row.term_key)
        if (live_row is not None
                and _canonical_expanding_factors(live_row[0].factors)
                != _canonical_expanding_factors(row.factors)):
            reason = "required_exact_source_signing_mismatch"
            break
    required_keys = tuple(row.term_key for row in required)
    if reason is None and (
        len(required_keys) != len(set(required_keys))
        or len({row.column for row in required}) != len(required)
    ):
        reason = "repeated_required_endpoint_not_coordinate_applicable"
    if reason is None and (
        len({row.term_key for row in produced}) != len(produced)
        or len({row.column for row in produced}) != len(produced)
    ):
        reason = "repeated_produced_endpoint_collision"
    if reason is None and missing:
        present = len(required) - sum(row.term_key in set(missing)
                                      for row in required)
        reason = ("required_exact_source_absent" if present == 0
                  else "required_exact_source_partial")

    applicable = _control_coordinate_item(state, abstract_data, owner_ledger)
    _require(
        (reason is None) == (applicable is not None),
        "manual endpoint/resource guards disagree with exact application",
    )
    _require(reason is not None,
             "declared Plan-21 box unexpectedly contains an applicable row")
    application = {
        "candidate_id": candidate_id,
        "reason": reason,
        "applied": False,
        "candidate": candidate_data,
        "effect": None,
        "protected": None,
    }
    context_result_id = stable_digest({
        "schema": "plan21_coordinate_attempt_v1",
        "application": application,
    })
    attempt = {
        "abstract_item_id": candidate_id,
        "reason": reason,
        "context_result_id": context_result_id,
        "missing_required_terms": [
            [row[0], [list(value) for value in row[1]]] for row in missing
        ],
        "missing_required_operands": [
            _control_operand_data(row) for row in missing_operands
        ],
        "alias_operation_ids": [],
    }
    return applicable, attempt


def _independent_chart_schedule(
    chart_result: object, boundary_atlas: object,
    zero_closures: object, owner_ledger: object,
) -> dict[str, object]:
    """Regenerate the bounded level-synchronous proposal agenda."""

    operations = tuple(sorted(zero_closures.z2.operations,
                              key=lambda row: row.operation_id))
    operation_ids = tuple(row.operation_id for row in operations)
    _, _, target_witness, _ = _named_witnesses()
    target = _control_operand(target_witness)
    leaf_contexts = []
    for row in _independent_open_alphabet():
        if row.boundary != TARGET_BOUNDARY:
            continue
        payload = {
            "schema": "plan21_open_leaf_context_v1",
            "presentation_id": row.presentation_id,
            "goal_pair": list(row.goal_pair),
            "active_columns": sorted({
                value[0][0] for value in row.required + row.produced
            }),
            "resource_ids": list(row.provenance_ids),
        }
        leaf_contexts.append({
            **payload, "context_id": stable_digest(payload),
        })
    leaf_contexts.sort(key=lambda row: row["presentation_id"])
    _require(len(leaf_contexts) == 35,
             "independent target leaf-context population changed")
    source_atlas_id = stable_digest({
        "schema": "plan21_constructor_chart_source_v1",
        "boundary_atlas_id": boundary_atlas.atlas_id,
        "zero_operation_ids": list(operation_ids),
        "target_operand": _control_operand_data(target),
        "source_future_id": SOURCE_FUTURE_ID,
    })

    alias_index: dict[
        tuple[tuple[_Operand, ...], tuple[_Operand, ...]], set[str]
    ] = defaultdict(set)
    inherited = tuple(_literal_foundation()[0]) + tuple(_literal_foundation()[1])
    for row in tuple(operations) + inherited:
        if hasattr(row, "required_terms"):
            required_values = tuple(row.required_terms)
            produced_values = tuple(row.produced_terms)
            identifier = getattr(
                row, "operation_id", getattr(row, "directed_id", None),
            )
        else:
            required_values = (row.seed_term,)
            produced_values = tuple(row.endpoint_terms)
            identifier = row.terminal_id
        required = _control_operands(required_values)
        produced = _control_operands(produced_values)
        _require(_valid_id(identifier), "chart alias lacks an exact ID")
        alias_index[(required, produced)].add(identifier)
        alias_index[(produced, required)].add(identifier)

    states: dict[
        tuple[tuple[_Operand, ...], tuple[_Operand, ...]], _ChartStateControl
    ] = {}
    frontier = []
    for comparison in boundary_atlas.target_relative_comparisons:
        normal = comparison.target_normal_form
        _require(normal is not None and not normal.boundary_entries,
                 "target comparison is not a closed equality")
        required = _control_operands(normal.required_operands)
        produced = _control_operands(normal.produced_operands)
        if sum(row == target for row in produced) != 1:
            continue
        key = (required, produced)
        derivation = stable_digest({
            "schema": "plan21_base_comparison_derivation_v1",
            "comparison_id": comparison.comparison_id,
        })
        aliases = set(comparison.alias_operation_ids)
        aliases.update(alias_index.get(key, ()))
        old = states.get(key)
        if old is None:
            old = _ChartStateControl(
                _control_equality_id(required, produced), required, produced,
                tuple(normal.leaf_orientations), tuple(normal.zero_step_ids),
                0, {derivation}, aliases,
            )
            states[key] = old
            frontier.append(old)
        else:
            old.derivations.add(derivation)
            old.aliases.update(aliases)

    rewrites = []
    rewrite_index: dict[_Operand, list[_ChartRewriteControl]] = defaultdict(list)
    for row in operations:
        required = _control_operands(row.required_terms)
        produced = _control_operands(row.produced_terms)
        for orientation, source, replacement in (
            (1, required, produced), (-1, produced, required),
        ):
            rewrite = _ChartRewriteControl(
                row.operation_id, row.tier, orientation, source, replacement,
            )
            rewrites.append(rewrite)
            rewrite_index[min(source, key=_control_operand_sort)].append(rewrite)

    cursor = getattr(chart_result, "cursor", None)
    maximum_proposals = (500_000 if cursor is None
                         else cursor.maximum_proposals)
    maximum_abstract = (100_000 if cursor is None
                        else cursor.maximum_abstract_items)
    maximum_applicable = (50_000 if cursor is None
                          else cursor.maximum_applicable_items)
    maximum_normal_form_replays = (
        25_000 if cursor is None else cursor.maximum_normal_form_replays
    )
    schedule: list[tuple[str, str, tuple[object, ...]]] = []
    processed = []
    outcomes: Counter[str] = Counter()
    normal_form_replays = 0
    ambiguity = 0
    descriptors: dict[str, dict[str, object]] = {}
    expected_cursor: tuple[
        str, tuple[str, str, tuple[object, ...]],
        tuple[dict[str, object], ...], tuple[dict[str, object], ...]
    ] | None = None

    def materialize() -> tuple[dict[str, object], ...]:
        return tuple(sorted((_control_abstract_data(row)
                             for row in states.values()),
                            key=lambda row: row["item_id"]))

    for depth in range(2):
        candidates: dict[
            str, tuple[_ChartStateControl, _ChartRewriteControl, str,
                       tuple[str, str, tuple[object, ...]]]
        ] = {}
        for state in sorted(frontier, key=lambda row: row.equality_id):
            for side_name, side in (("required", state.required),
                                    ("produced", state.produced)):
                for anchor in set(side):
                    for rewrite in rewrite_index.get(anchor, ()):
                        if _control_replace(side, rewrite.source,
                                            rewrite.replacement) is None:
                            continue
                        payload = (
                            "substitute", depth + 1, rewrite.tier,
                            state.equality_id, rewrite.operation_id,
                            rewrite.orientation, side_name,
                        )
                        proposal = _control_proposal("substitute", payload)
                        candidates[proposal[0]] = (
                            state, rewrite, side_name, proposal,
                        )
        rank = tuple(sorted(candidates.values(),
                            key=lambda row: row[3][2]))
        schedule.extend(row[3] for row in rank)
        next_frontier = []
        for state, rewrite, side_name, proposal in rank:
            if len(processed) >= maximum_proposals:
                expected_cursor = (
                    "maximum_proposals", proposal, materialize(), (),
                )
                break
            if normal_form_replays >= maximum_normal_form_replays:
                expected_cursor = (
                    "maximum_normal_form_replays", proposal, materialize(), (),
                )
                break
            normal_form_replays += 1
            required, produced = state.required, state.produced
            if side_name == "required":
                replaced = _control_replace(
                    required, rewrite.source, rewrite.replacement,
                )
                _require(replaced is not None, "scheduled rewrite vanished")
                required, produced = _control_cancel(replaced, produced)
            else:
                replaced = _control_replace(
                    produced, rewrite.source, rewrite.replacement,
                )
                _require(replaced is not None, "scheduled rewrite vanished")
                required, produced = _control_cancel(required, replaced)
            descriptor = stable_digest({
                "schema": "plan21_zero_step_descriptor_v1",
                "operation_id": rewrite.operation_id,
                "tier": rewrite.tier,
                "orientation": rewrite.orientation,
                "side": side_name,
            })
            descriptor_payload: dict[str, object] = {
                "schema": "plan21_zero_step_descriptor_v1",
                "operation_id": rewrite.operation_id,
                "tier": rewrite.tier,
                "orientation": rewrite.orientation,
                "side": side_name,
            }
            descriptors[descriptor] = {
                **descriptor_payload, "descriptor_id": descriptor,
            }
            zero_steps = state.zero_steps + (descriptor,)
            if bool(required) != bool(produced):
                processed.append(proposal[0])
                outcomes["empty_side_rejected"] += 1
                continue
            if sum(row == target for row in produced) != 1:
                processed.append(proposal[0])
                outcomes["target_multiplicity_rejected"] += 1
                continue
            if _control_junction_count(required, produced) > 8:
                processed.append(proposal[0])
                outcomes["junction_cap_rejected"] += 1
                continue
            key = (required, produced)
            old = states.get(key)
            new_derivations = {
                stable_digest({
                    "schema": "plan21_unary_derivation_v1",
                    "parent": parent, "proposal_id": proposal[0],
                }) for parent in state.derivations
            }
            novel = (new_derivations if old is None
                     else new_derivations - old.derivations)
            ambiguity_added = max(0, len(novel) - (old is None))
            if old is None and len(states) >= maximum_abstract:
                expected_cursor = (
                    "maximum_abstract_items", proposal, materialize(), (),
                )
                break
            if old is None:
                old = _ChartStateControl(
                    _control_equality_id(required, produced),
                    required, produced, state.leaves, zero_steps, depth + 1,
                    set(novel), set(alias_index.get(key, ())),
                )
                states[key] = old
                next_frontier.append(old)
                outcomes["new_equality"] += 1
            elif novel:
                old.derivations.update(novel)
                outcomes["ambiguity"] += 1
            else:
                outcomes["duplicate_derivation"] += 1
            ambiguity += ambiguity_added
            processed.append(proposal[0])
        if expected_cursor is not None:
            break
        frontier = next_frontier
        if not frontier:
            break

    abstract = materialize()
    applicable: list[dict[str, object]] = []
    attempts: list[dict[str, object]] = []
    if expected_cursor is None:
        state_by_equality = {row.equality_id: row for row in states.values()}
        coordinate = []
        for item in abstract:
            normal = item["normal_form"]
            required = tuple(
                _control_operand((
                    (row["term"][0], tuple(tuple(value)
                                           for value in row["term"][1])),
                    tuple(tuple(value) for value in row["factors"]),
                )) for row in normal["required"]
            )
            produced = tuple(
                _control_operand((
                    (row["term"][0], tuple(tuple(value)
                                           for value in row["term"][1])),
                    tuple(tuple(value) for value in row["factors"]),
                )) for row in normal["produced"]
            )
            state = state_by_equality[_control_equality_id(required, produced)]
            if state.aliases or (not required and not produced):
                outcomes["known_alias_rejected"] += 1
                aliases = tuple(sorted(state.aliases))
                context_result_id = stable_digest({
                    "schema": "plan21_known_alias_coordinate_stop_v1",
                    "item_id": item["item_id"],
                    "alias_operation_ids": list(aliases),
                })
                attempts.append({
                    "abstract_item_id": item["item_id"],
                    "reason": "known_external_equality_alias",
                    "context_result_id": context_result_id,
                    "missing_required_terms": [],
                    "missing_required_operands": [],
                    "alias_operation_ids": list(aliases),
                })
                continue
            proposal = _control_proposal(
                "coordinate", ("coordinate", item["item_id"]),
            )
            coordinate.append((proposal, state, item))
        schedule.extend(row[0] for row in coordinate)
        for proposal, state, item in coordinate:
            if len(processed) >= maximum_proposals:
                expected_cursor = (
                    "maximum_proposals", proposal, abstract,
                    tuple(applicable),
                )
                break
            result, attempt = _control_coordinate_attempt(
                state, item, owner_ledger,
            )
            if result is not None and len(applicable) >= maximum_applicable:
                expected_cursor = (
                    "maximum_applicable_items", proposal, abstract,
                    tuple(applicable),
                )
                break
            processed.append(proposal[0])
            attempts.append(attempt)
            if result is None:
                outcomes["coordinate_blocked"] += 1
            else:
                applicable.append(result)
                outcomes["coordinate_applied"] += 1

    return {
        "source_atlas_id": source_atlas_id,
        "operation_ids": operation_ids,
        "target": target,
        "base_comparison_count": len(boundary_atlas.target_relative_comparisons),
        "base_equality_count": len({
            (_control_operands(row.target_normal_form.required_operands),
             _control_operands(row.target_normal_form.produced_operands))
            for row in boundary_atlas.target_relative_comparisons
            if row.target_normal_form is not None
            and sum(value == target for value in _control_operands(
                row.target_normal_form.produced_operands)) == 1
        }),
        "leaf_contexts": tuple(leaf_contexts),
        "schedule": tuple(schedule),
        "processed": tuple(processed),
        "outcomes": tuple(sorted(outcomes.items())),
        "descriptors": tuple(sorted(descriptors.values(),
                                    key=lambda row: row["descriptor_id"])),
        "normal_form_replays": normal_form_replays,
        "abstract": abstract,
        "applicable": tuple(sorted(applicable,
                                    key=lambda row: row["item_id"])),
        "attempts": tuple(sorted(
            attempts,
            key=lambda row: (row["abstract_item_id"],
                             row["context_result_id"]),
        )),
        "ambiguity": ambiguity,
        "cursor": expected_cursor,
        "selection_status": (
            "chart_capped" if expected_cursor is not None
            else ("no_nonalias_coordinate_applicable" if not applicable
                  else "selected_replay_unchecked")
        ),
        "maximum_proposals": maximum_proposals,
        "maximum_abstract": maximum_abstract,
        "maximum_applicable": maximum_applicable,
        "maximum_normal_form_replays": maximum_normal_form_replays,
    }


def independent_chart_report(
    chart_result: object, boundary_atlas: object,
    zero_closures: object, owner_ledger: object,
) -> dict[str, object]:
    """Validate every retained chart item from factors and source context.

    The deterministic proposal/cursor replay is filled from the public chart
    schedule below; no producer ``complete`` or ``applicable`` boolean is an
    acceptance input.
    """

    control = _independent_chart_schedule(
        chart_result, boundary_atlas, zero_closures, owner_ledger,
    )
    abstract = tuple(getattr(chart_result, "abstract_items", ()))
    applicable = tuple(getattr(chart_result, "applicable_items", ()))
    cursor = getattr(chart_result, "cursor", None)
    presentation_ids = {row.presentation_id
                        for row in boundary_atlas.presentations}
    presentation_by_id = {row.presentation_id: row
                          for row in boundary_atlas.presentations}
    abstract_by_id = {row.item_id: row for row in abstract}
    _require(len(abstract_by_id) == len(abstract),
             "chart repeats an abstract item ID")
    _require(
        chart_result.boundary_atlas_id == boundary_atlas.atlas_id
        and chart_result.source_atlas_id == control["source_atlas_id"]
        and tuple(chart_result.zero_operation_ids)
        == control["operation_ids"]
        and _control_operand(chart_result.target_operand) == control["target"]
        and chart_result.base_comparison_count
        == control["base_comparison_count"]
        and chart_result.base_equality_count == control["base_equality_count"]
        and [row.to_data() for row in chart_result.leaf_contexts]
        == list(control["leaf_contexts"]),
        "chart source alphabet/base fiber differs independently",
    )
    for item in abstract:
        _check_external_normal_form(item.normal_form)
        leaf_rows = tuple(presentation_by_id[row]
                          for row in item.open_leaf_ids)
        _require(
            set(item.open_leaf_ids) <= presentation_ids
            and leaf_rows
            and {tuple(row.goal_pair) for row in leaf_rows} == {(266, 374)}
            and all(tuple(row.provenance_ids) for row in leaf_rows)
            and item.depth == len(item.zero_step_descriptors) <= 2
            and len(item.open_leaf_ids) <= 3
            and item.junction_witness_count <= 8,
            "abstract chart item escaped its literal grammar/context/budgets",
        )
    _require(
        [row.to_data() for row in abstract] == list(control["abstract"]),
        "retained abstract chart states differ independently",
    )
    live = {witness.term_key: (witness, owners)
            for witness, owners in _independent_source().rows}
    for item in applicable:
        _require(item.abstract_item_id in abstract_by_id
                 and item.source_future_id == SOURCE_FUTURE_ID,
                 "coordinate item names an absent abstract/source state")
        normal = abstract_by_id[item.abstract_item_id].normal_form
        assignments = dict(item.owner_assignments)
        required = tuple(row.term_key for row in normal.required_operands)
        _require(
            set(assignments) == set(required)
            and all(key in live and tuple(assignments[key]) == live[key][1]
                    for key in required)
            and all(_canonical_expanding_factors(
                        live[row.term_key][0].factors
                    ) == tuple(row.factors)
                    for row in normal.required_operands),
            "coordinate item does not bind literal live factors and owners",
        )
    _require(
        [row.to_data() for row in applicable] == list(control["applicable"]),
        "coordinate-applicable chart items differ independently",
    )
    attempts = tuple(getattr(chart_result, "coordinate_attempts", ()))
    _require(
        [row.to_data() for row in attempts] == list(control["attempts"]),
        "coordinate attempt reasons/resources differ independently",
    )
    actual_schedule = tuple((row.proposal_id, row.stage, tuple(row.payload))
                            for row in chart_result.proposal_schedule)
    _require(
        actual_schedule == control["schedule"]
        and tuple(chart_result.processed_proposal_ids) == control["processed"]
        and tuple(chart_result.outcome_counts) == control["outcomes"]
        and [row.to_data() for row in chart_result.zero_step_descriptors]
        == list(control["descriptors"])
        and chart_result.normal_form_replay_count
        == control["normal_form_replays"]
        and chart_result.ambiguity_replay_count == control["ambiguity"],
        "constructor proposal schedule/prefix/outcomes differ independently",
    )
    expected_cursor = control["cursor"]
    if expected_cursor is not None:
        stop_reason, next_proposal, retained_abstract, retained_applicable = \
            expected_cursor
        _require(cursor is not None,
                 "capped independent schedule lacks an inclusive cursor")
        _require(
            cursor.source_atlas_id == control["source_atlas_id"]
            and cursor.next_proposal_id == next_proposal[0]
            and tuple(cursor.next_proposal_payload) == next_proposal[2]
            and cursor.processed_proposal_count == len(control["processed"])
            and cursor.processed_prefix_sha256 == stable_digest({
                "schema": "plan21_processed_prefix_v1",
                "ids": list(control["processed"]),
            })
            and cursor.retained_abstract_count == len(retained_abstract)
            and cursor.retained_abstract_sha256 == stable_digest({
                "schema": "plan21_retained_abstract_v1",
                "ids": [row["item_id"] for row in retained_abstract],
            })
            and cursor.retained_applicable_count == len(retained_applicable)
            and cursor.retained_applicable_sha256 == stable_digest({
                "schema": "plan21_retained_applicable_v1",
                "ids": [row["item_id"] for row in retained_applicable],
            })
            and cursor.maximum_proposals == control["maximum_proposals"]
            and cursor.maximum_abstract_items == control["maximum_abstract"]
            and cursor.maximum_applicable_items
            == control["maximum_applicable"]
            and cursor.maximum_normal_form_replays
            == control["maximum_normal_form_replays"]
            and cursor.maximum_zero_steps == 2
            and cursor.stop_reason == stop_reason
            and chart_result.coordinate_status == "capped",
            "inclusive chart cursor does not bind its retained checkpoint",
        )
    else:
        _require(cursor is None and chart_result.coordinate_status == "complete",
                 "completed chart acquired a false cursor/status")
    _require(
        chart_result.selection_status == control["selection_status"]
        and chart_result.selected_item_id is None
        and chart_result.selected_effect is None,
        "chart selected an independently absent coordinate constructor",
    )

    blocked_attempts = tuple(row for row in attempts
                             if row.reason
                             != "known_external_equality_alias")
    reason_histogram = dict(sorted(Counter(
        row.reason for row in blocked_attempts
    ).items()))
    missing_histogram = dict(sorted(Counter(
        len(row.missing_required_terms) for row in blocked_attempts
    ).items()))

    def obstruction_data(row: object) -> dict[str, object]:
        item = abstract_by_id[row.abstract_item_id]
        return {
            **row.to_data(),
            "required_side_size": len(item.normal_form.required_operands),
            "zero_step_depth": item.depth,
            "normal_form_id": item.normal_form.normal_form_id,
            "open_leaf_ids": list(item.open_leaf_ids),
            "zero_step_descriptors": list(item.zero_step_descriptors),
            "derivation_ids": list(item.derivation_ids),
            "external_normal_form": item.normal_form.to_data(),
        }

    minimal = None
    if blocked_attempts:
        row = min(blocked_attempts, key=lambda value: (
            len(value.missing_required_terms),
            len(abstract_by_id[value.abstract_item_id]
                .normal_form.required_operands),
            abstract_by_id[value.abstract_item_id].depth,
            value.abstract_item_id,
        ))
        minimal = obstruction_data(row)
    one_hole = tuple(obstruction_data(row) for row in sorted(
        (value for value in blocked_attempts
         if len(value.missing_required_operands) == 1),
        key=lambda value: (
            len(abstract_by_id[value.abstract_item_id]
                .normal_form.required_operands),
            abstract_by_id[value.abstract_item_id].depth,
            value.abstract_item_id,
        ),
    ))
    _require(
        getattr(chart_result, "blocked_reason_histogram") == reason_histogram
        and getattr(chart_result, "minimal_blocked_obstruction") == minimal
        and tuple(getattr(chart_result, "one_hole_obstructions")) == one_hole,
        "compact coordinate obstruction summary differs independently",
    )
    expected_one_hole = (
        (
            "1cfce39f39dc6777fbd5f0174bfca69e9904758ee5ea75705924f9cee932c90a",
            "9bc5a4486537547d6f8f2b1a4933188e9facbfb414f54a92e9d9d11a6ed00f18",
            "9e386c7994b79a1614133b39b3349b96c2ed90457d585cb6888896c02e86192b",
        ),
        (
            "82e719d33b032976f747c49dcb000dd42ed9a589ec29d4314545ed8706beab35",
            "911b82c850599e301e99e178a5a48f074fd85b200a04a326e4f8d6481d87986d",
            "292fab6344daef2f0fa64a2c8156c725c079eb688ec6dd145ca5508f9be1cd83",
        ),
        (
            "bba60ca744238093e683a0de0cf2835dc56fafecf0ba79cdbd225d5efdf1acb7",
            "3607d9b6c1b5fd06bb4eb0c52d08a39e45a7a175f15971999fad87e75ecc93e0",
            "f4bcbf44e8a96f21da19301da6d2ff59ae62a14c4ad13154772d01ecfca1848f",
        ),
        (
            "e22d0b95b39fd7739fa83f1133b9a6a2c39a6a21555712e56950cf49beef66dd",
            "ec56926b7782109adccd99829c4bb272714854c00721f6d4e0011c9d1861005b",
            "3ee1c352e2645c5eddc94681dfbf5bb586a6759b6cc454c103e2feba7a60be92",
        ),
    )
    common_leaf_ids = (
        "13d9326281684f5e7880b56614cb9ed219937a10cb413b1968ae1f036ed76384",
        "14319a4d7e937394759ce545facf617093f9d7f527f18179c6f85b6ce2969c14",
    )
    common_second_step = (
        "aafdd58f3757345f5c047dad8c767c845b15ead3b2bd4006cb39680065c6174d"
    )
    expected_operand = {
        "term": [61258, [[243, 1], [248, 1], [270, 1], [275, 1],
                         [324, 1], [329, 1], [351, 1], [356, 1]]],
        "factors": [
            [0, 0, 0, 1, 1, 0, 0, 0, 0],
            [1, 0, 0, 1, 0, 0, 0, 0, 0],
            [1, 0, 0, 0, 0, 1, 0, 0, 0],
        ],
        "witness_id": (
            "96f7d51da9f1909765cffa2778d2e4bc87668c71c7eae88b8c38217cd1d00bad"
        ),
    }
    _require(
        len(one_hole) == 4
        and tuple((row["abstract_item_id"], row["normal_form_id"],
                   row["zero_step_descriptors"][0]) for row in one_hole)
        == expected_one_hole
        and all(tuple(row["open_leaf_ids"]) == common_leaf_ids
                and tuple(row["zero_step_descriptors"])[1]
                == common_second_step
                and row["reason"] == "required_exact_source_absent"
                and row["required_side_size"] == 1
                and row["zero_step_depth"] == 2
                and row["missing_required_operands"] == [expected_operand]
                for row in one_hole),
        "the four exact 61258 one-hole obstructions changed",
    )
    report: dict[str, object] = {
        "kind": "plan21_independent_constructor_chart",
        "status": "passed",
        "abstract_item_count": len(abstract),
        "applicable_item_count": len(applicable),
        "cursor_present": cursor is not None,
        "proposal_count": len(control["schedule"]),
        "processed_proposal_count": len(control["processed"]),
        "normal_form_replay_count": control["normal_form_replays"],
        "ambiguity_replay_count": control["ambiguity"],
        "coordinate_attempt_count": len(blocked_attempts),
        "alias_attempt_count": len(attempts) - len(blocked_attempts),
        "coordinate_block_reason_histogram": reason_histogram,
        "missing_required_count_histogram": missing_histogram,
        "minimal_blocked_obstruction": minimal,
        "one_hole_obstruction_count": len(one_hole),
        "one_hole_missing_operand": expected_operand,
        "one_hole_item_ids": [row["abstract_item_id"] for row in one_hole],
        "schedule_replayed": True,
        "inclusive_cursor_replayed": cursor is not None,
        "literal_normal_forms_replayed": len(abstract),
        "leaf_contexts_replayed": len(control["leaf_contexts"]),
        "coordinate_owner_contexts_replayed": len(attempts),
        "goal_resource_contexts_replayed": len(attempts),
        "open_row_promoted_to_coordinate_operation": False,
        "producer_success_booleans_imported": False,
    }
    report["control_sha256"] = stable_digest(report)
    return report


def _validate_environment_snapshot(snapshot: Mapping[str, object]) -> None:
    _require(
        snapshot.get("kind") == "plan21_read_only_environment_snapshot"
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
        "supplied Plan-21 read-only environment snapshot is malformed",
    )


def apoly_report(
    *, bindings: object, constructor_quotient: object,
    zero_closures: object, owner_ledger: object,
    source_ready_replay: object, boundary_atlas: object,
    chart_result: object, next_context_steering: object | None = None,
    effect_result: object | None = None,
    environment_before: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Run all Plan-21 independent controls between read-only snapshots."""

    _require_apoly()
    before = (environment_snapshot() if environment_before is None
              else dict(environment_before))
    _validate_environment_snapshot(before)
    binding = independent_binding_report(bindings)
    constructor = independent_constructor_report(constructor_quotient)
    zero = independent_zero_closure_report(
        zero_closures, source_ready_replay,
    )
    next_context = independent_next_context_report(
        next_context_steering, chart_result,
    )
    owner = independent_owner_report(owner_ledger)
    boundary = independent_boundary_report(boundary_atlas)
    chart = independent_chart_report(
        chart_result, boundary_atlas, zero_closures, owner_ledger,
    )
    effect = independent_effect_report(effect_result, chart_result)
    after = environment_snapshot()
    _validate_environment_snapshot(after)
    comparison = compare_environment_snapshots(before, after)
    _require(
        comparison["setup_binding_unchanged"] is True
        and comparison["apoly_environment_unchanged"] is True,
        "read-only setup binding or apoly package inventory changed",
    )
    baseline = {
        key: before[key] for key in (
            "setup_binding_source", "setup_sha256",
            "worktree_setup_sha256", "worktree_setup_matches_binding",
            "status_rows", "status_sha256", "tracked_diff_sha256",
            "staged_diff_sha256", "untracked_list_sha256",
            "apoly_explicit_sha256", "access_mode",
        )
    }
    report: dict[str, object] = {
        "kind": "plan21_apoly_independent_report",
        "status": "passed",
        "environment": "apoly_read_only",
        "environment_baseline": baseline,
        "environment_before_sha256": stable_digest(before),
        "environment_after_sha256": stable_digest(after),
        "environment_comparison": comparison,
        "neighbor_repository_writes": False,
        "environment_install_or_upgrade_performed": False,
        "bindings": binding,
        "constructor_quotient": constructor,
        "zero_closures": zero,
        "next_context_steering": next_context,
        "owner_ledger": owner,
        "boundary_atlas": boundary,
        "chart": chart,
        "effect": effect,
    }
    report["report_sha256"] = stable_digest(report)
    return report


__all__ = [
    "Plan21ApolyCheckError", "apoly_report",
    "independent_binding_report", "independent_boundary_report",
    "independent_chart_report", "independent_constructor_report",
    "independent_effect_report", "independent_owner_report",
    "independent_next_context_report", "independent_zero_closure_report",
]
