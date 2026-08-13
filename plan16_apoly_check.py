#!/usr/bin/env python3
"""Independent read-only SymPy/NetworkX controls for Plan 16.

The checker consumes literal compiler objects, never report dictionaries or
producer summary booleans.  It independently reconstructs the ``G15+``
orientation/dedup registry, the legacy checkpoint schedule, all entry AND
hyperarcs and endpoint cones, the retained-domain quotient refinement, and
the occurrence-graph cut/decomposition certificates.  Expensive rank-one
factor expansion and transition replay are deterministic spread samples; all
finite registry, obligation, cone, quotient-ledger, and decomposition rows
are checked exhaustively.

This module is meant to run in the already provisioned ``apoly`` environment.
The neighboring ``poly_complex`` checkout is snapshotted before and after and
is never written, installed into, or upgraded.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import json
from types import SimpleNamespace
from typing import Iterable, Mapping, Sequence

try:  # optional in the ordinary project interpreter
    import networkx as nx
    import sympy as sp
except ModuleNotFoundError:  # pragma: no cover - exercised by normal Python
    nx = None
    sp = None

from plan16_environment import (
    compare_environment_snapshots,
    environment_snapshot,
)
from plan16_records import (
    LEGACY_FEEDBACK_NEXT_PRODUCTION_ID,
    LEGACY_FEEDBACK_NEXT_STATE_ID,
    LEGACY_FEEDBACK_PROCESSED_PAIRS,
)
from u3_anchor import fixed_anchor, spatial_class
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_plan15_ambiguity import compile_ambiguities
from u3_plan15_chart import (
    MAX_CONSUMED_GOALS, MAX_DERIVATION_DEPTH, MAX_JUNCTION_COMPONENTS,
    MAX_LIVE_JUNCTION_TERMS, MAX_MOLECULE_LEAVES,
    compile_abstract_parallel_chart, compile_charts,
)
from u3_plan15_grammar import TermKey, actual_term_key, compile_grammar
from u3_plan15_signing import compile_targeted_signings
from u3_plan16_cones import compile_cone_atlas
from u3_plan16_quotient import compile_quotient
from u3_plan16_resume import compile_g15_registry, compile_resume_campaign
from u3_plan16_width import compile_width_atlas


SparseEntries = tuple[tuple[int, int], ...]
REGISTRY_FACTOR_SAMPLE = 128
TRANSITION_REPLAY_SAMPLE = 512
NETWORKX_EXACT_CUT_VERTEX_LIMIT = 4_096
LEGACY_SOURCE_GUARD_PROBE_STRIDE = 100_003
CHECK_MAX_CONTEXT_GRAPH_VERTICES = 75_000
CHECK_MAX_CONTEXT_GRAPH_EDGES = 500_000
CHECK_PARSER_MAX_WIDTH = 11
CHECK_PARSER_MAX_BAG_SIGNATURES = 50_000
CHECK_PARSER_MAX_TOTAL_ROWS = 500_000
CHECK_PARSER_MAX_PROJECTED_JOINS = 2_000_000


class Plan16ApolyCheckError(RuntimeError):
    """An independent Environment-A reconstruction disagrees."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan16ApolyCheckError(message)


def _require_apoly() -> None:
    _require(nx is not None and sp is not None,
             "run this checker in the existing read-only apoly environment")


def _term_data(term: TermKey) -> list[object]:
    return [term[0], [list(row) for row in term[1]]]


def _negate(entries: SparseEntries) -> SparseEntries:
    return tuple((cell, -coefficient) for cell, coefficient in entries)


def _sparse_sum(*values: Iterable[tuple[int, int]]) -> SparseEntries:
    coefficients: Counter[int] = Counter()
    for entries in values:
        for cell, coefficient in entries:
            coefficients[cell] += int(coefficient)
            if coefficients[cell] == 0:
                del coefficients[cell]
    return tuple(sorted(coefficients.items()))


def _difference(
    positive: Iterable[TermKey], negative: Iterable[TermKey],
) -> SparseEntries:
    return _sparse_sum(
        *(entries for _, entries in positive),
        *(_negate(entries) for _, entries in negative),
    )


def _spread_sample(rows: Sequence[object], count: int) -> tuple[object, ...]:
    if len(rows) <= count:
        return tuple(rows)
    _require(count >= 2, "spread sample needs at least two rows")
    indices = tuple((ordinal * (len(rows) - 1)) // (count - 1)
                    for ordinal in range(count))
    _require(len(set(indices)) == count, "spread sample indices collided")
    return tuple(rows[index] for index in indices)


def _stream_digest_row(hasher: object, row: object) -> None:
    """Independent length-framed canonical-JSON digest update."""

    payload = json.dumps(
        row, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    ).encode("ascii")
    hasher.update(len(payload).to_bytes(8, "big"))
    hasher.update(payload)


def _literal_presentation_sides(
    terms: Sequence[object],
) -> tuple[tuple[TermKey, ...], tuple[TermKey, ...]]:
    required = tuple(sorted(
        (term.column_index, _negate(term.signed_entries))
        for term in terms if term.presentation_sign == -1
    ))
    produced = tuple(sorted(
        (term.column_index, term.signed_entries)
        for term in terms if term.presentation_sign == 1
    ))
    _require(required and produced,
             "literal presentation has an empty oriented side")
    _require(_difference(produced, required) == _sparse_sum(*(
        term.signed_entries for term in terms
    )), "literal presentation orientation does not replay")
    return required, produced


def _sympy_expand_presentation_term(term: object) -> SparseEntries:
    _require_apoly()
    supports = [
        tuple((index, sp.Integer(value))
              for index, value in enumerate(factor) if value)
        for factor in term.factors
    ]
    output = []
    for ia, av in supports[0]:
        for ib, bv in supports[1]:
            for ic, cv in supports[2]:
                value = sp.expand(av * bv * cv)
                if value:
                    _require(value.is_Integer,
                             "rank-one expansion ceased to be integral")
                    output.append((81 * ia + 9 * ib + ic, int(value)))
    return tuple(sorted(output))


def _relation_orientations(relation: object) -> tuple[tuple[int, str, str], ...]:
    if relation.classification != "novel_in_scope_relation":
        return ()
    if relation.feedback_reason == "new_demanded_endpoint":
        return tuple((value, "learned_demand", "demand_producing")
                     for value in relation.feedback_orientations)
    if relation.feedback_reason == "strict_complexity_reduction":
        return tuple((value, "learned_strict", "strict_decrease")
                     for value in relation.feedback_orientations)
    _require(
        relation.feedback_reason == "report_only_no_well_founded_improvement"
        and not relation.feedback_orientations,
        "raw ambiguity relation has an unknown feedback discipline",
    )
    return (
        (-1, "learned_report_only", "equal_complexity_bridge"),
        (1, "learned_report_only", "equal_complexity_bridge"),
    )


def _oriented_relation_sides(
    relation: object, orientation: int,
) -> tuple[tuple[TermKey, ...], tuple[TermKey, ...]]:
    _require(orientation in {-1, 1}, "learned orientation is not signed")
    return ((relation.negative_terms, relation.positive_terms)
            if orientation == 1 else
            (relation.positive_terms, relation.negative_terms))


def _independent_registry_expectation() -> tuple[
    dict[str, dict[str, object]],
    Counter[str], int,
]:
    grammar = compile_grammar()
    ambiguity = compile_ambiguities()
    expected: dict[str, dict[str, object]] = {}
    base_sides: set[
        tuple[tuple[TermKey, ...], tuple[TermKey, ...]]
    ] = set()
    for production in grammar.productions:
        sides = (production.required_terms, production.produced_terms)
        # Plan 15 deduplicates complete production records, not the weaker
        # oriented endpoint pair.  Distinct goal-labelled/provenance routes
        # may intentionally share exact sides and remain different legal
        # operations, so the independent registry must preserve their IDs.
        _require(production.production_id not in expected,
                 "base grammar repeats one complete production ID")
        base_sides.add(sides)
        expected[production.production_id] = {
            "required": sides[0],
            "produced": sides[1],
            "kind": "base",
            "priority": "base",
            "provenance": tuple(sorted(set(production.provenance_ids))),
        }

    grouped: dict[tuple[object, ...], list[tuple[str, str, str]]] = defaultdict(list)
    population: Counter[str] = Counter()
    for relation in ambiguity.relations:
        for orientation, kind, priority in _relation_orientations(relation):
            population[kind] += 1
            required, produced = _oriented_relation_sides(relation, orientation)
            grouped[(required, produced)].append((
                f"ambiguity:{relation.relation_id}:{orientation}",
                kind, priority,
            ))
    priority_rank = {
        "demand_producing": 0,
        "strict_decrease": 1,
        "equal_complexity_bridge": 2,
    }
    kind_for_priority = {
        "demand_producing": "learned_demand",
        "strict_decrease": "learned_strict",
        "equal_complexity_bridge": "learned_report_only",
    }
    for sides, rows in grouped.items():
        primary = min(rows, key=lambda row: (priority_rank[row[2]], row[0]))
        provenance = tuple(sorted({row[0] for row in rows}))
        production_id = stable_digest({
            "schema": "plan16_g15_grouped_production_v1",
            "required": [_term_data(row) for row in sides[0]],
            "produced": [_term_data(row) for row in sides[1]],
            "provenance_ids": list(provenance),
        })
        _require(sides not in base_sides,
                 "learned G15+ sides duplicate an inherited base arrow")
        _require(production_id not in expected,
                 "learned G15+ ID duplicates another complete production")
        expected[production_id] = {
            "required": sides[0],
            "produced": sides[1],
            "kind": kind_for_priority[primary[2]],
            "priority": primary[2],
            "provenance": provenance,
        }
    return expected, population, sum(population.values())


def _legacy_rows() -> tuple[tuple[str, tuple[TermKey, ...], tuple[TermKey, ...]], ...]:
    output = []
    for relation in compile_ambiguities().relations:
        if (relation.classification != "novel_in_scope_relation"
                or relation.feedback_reason != "new_demanded_endpoint"):
            continue
        for orientation in relation.feedback_orientations:
            required, produced = _oriented_relation_sides(relation, orientation)
            production_id = stable_digest({
                "schema": "plan15_feedback_production_v1",
                "relation_id": relation.relation_id,
                "orientation": orientation,
            })
            output.append((production_id, required, produced))
    return tuple(sorted(output))


def _independent_legacy_accounting() -> dict[str, object]:
    state_id_pairs = tuple(sorted(
        ((row.state_id, row) for row in compile_charts().forward_states),
        key=lambda row: row[0],
    ))
    productions = _legacy_rows()
    by_required: dict[TermKey, list[tuple[str, tuple[TermKey, ...]]]] = defaultdict(list)
    required_by_id = {}
    required_set_by_id = {}
    for production_id, required, _ in productions:
        required_by_id[production_id] = required
        required_set_by_id[production_id] = frozenset(required)
        for term in required:
            by_required[term].append((production_id, required))
    # Keep this route independent of the producer's postings intersection,
    # but do not rebuild and re-hash the same literal state/production sets
    # for every one of the 14,008,313 logical worklist rows.  The immutable
    # sets are exact views of the literal compiler objects and therefore
    # preserve the first-guard semantics while making the exhaustive replay
    # practical.
    live_set_by_state_id = {
        state_id: frozenset(state.terms)
        for state_id, state in state_id_pairs
    }
    full_hasher = hashlib.sha256()
    prefix_hasher = hashlib.sha256()
    suffix_hasher = hashlib.sha256()
    agenda_hasher = hashlib.sha256()
    classification_hasher = hashlib.sha256()
    ordinal = 0
    suffix_count = source_complete_count = source_absent_count = 0
    next_row = None
    first_absent = last_absent = first_complete = last_complete = None
    guard_probes: dict[tuple[int, str, str], bool] = {}
    complete_rows: list[tuple[int, str, str]] = []
    for state_id, state in state_id_pairs:
        candidates = {
            production_id for term in state.terms
            for production_id, _ in by_required.get(term, ())
        }
        for production_id in sorted(candidates):
            row = (ordinal, state_id, production_id)
            payload = [row[0], row[1], row[2]]
            _stream_digest_row(full_hasher, payload)
            if ordinal < LEGACY_FEEDBACK_PROCESSED_PAIRS:
                _stream_digest_row(prefix_hasher, payload)
            else:
                if next_row is None:
                    next_row = row
                suffix_count += 1
                _stream_digest_row(suffix_hasher, payload)
                source_complete = (
                    required_set_by_id[production_id]
                    <= live_set_by_state_id[state_id]
                )
                _stream_digest_row(classification_hasher,
                                   payload + [source_complete])
                if ((ordinal - LEGACY_FEEDBACK_PROCESSED_PAIRS)
                        % LEGACY_SOURCE_GUARD_PROBE_STRIDE == 0):
                    guard_probes[row] = source_complete
                if source_complete:
                    source_complete_count += 1
                    complete_rows.append(row)
                    if first_complete is None:
                        first_complete = row
                        guard_probes[row] = True
                    last_complete = row
                    _stream_digest_row(agenda_hasher, payload)
                else:
                    source_absent_count += 1
                    if first_absent is None:
                        first_absent = row
                        guard_probes[row] = False
                    last_absent = row
            ordinal += 1
    if last_absent is not None:
        guard_probes[last_absent] = False
    if last_complete is not None:
        guard_probes[last_complete] = True
    return {
        "total_count": ordinal,
        "suffix_count": suffix_count,
        "source_complete_count": source_complete_count,
        "source_absent_count": source_absent_count,
        "next_row": next_row,
        "full_sha256": full_hasher.hexdigest(),
        "prefix_sha256": prefix_hasher.hexdigest(),
        "suffix_sha256": suffix_hasher.hexdigest(),
        "agenda_sha256": agenda_hasher.hexdigest(),
        "classification_sha256": classification_hasher.hexdigest(),
        "first_absent": first_absent, "last_absent": last_absent,
        "first_complete": first_complete, "last_complete": last_complete,
        "guard_probes": tuple(sorted(
            (row + (value,) for row, value in guard_probes.items()),
            key=lambda row: row[:3],
        )),
        "complete_rows": tuple(complete_rows),
    }


@lru_cache(maxsize=1)
def registry_resume_independent_report() -> dict[str, object]:
    """Rebuild registry orientation/dedup and the exact checkpoint schedule."""

    _require_apoly()
    registry = compile_g15_registry()
    campaign = compile_resume_campaign()
    expected, population, pre_dedup = _independent_registry_expectation()
    actual = registry.by_id
    _require(len(actual) == len(registry.productions)
             and set(actual) == set(expected),
             "independent G15+ complete-production registry disagrees")
    for production_id, specification in expected.items():
        row = actual[production_id]
        _require(
            row.required_terms == specification["required"]
            and row.produced_terms == specification["produced"]
            and row.kind == specification["kind"]
            and row.priority_class == specification["priority"]
            and row.provenance_ids == specification["provenance"]
            and row.boundary_entries == _difference(
                row.produced_terms, row.required_terms
            ),
            "independent G15+ orientation/dedup row disagrees",
        )
    _require(Counter(dict(registry.learned_orientation_population)) == population
             and registry.learned_pre_dedup_count == pre_dedup,
             "G15+ pre-dedup orientation accounting disagrees")

    sampled = _spread_sample(registry.productions, REGISTRY_FACTOR_SAMPLE)
    expansions = 0
    for row in sampled:
        required, produced = _literal_presentation_sides(
            row.grammar_production.terms
        )
        _require((required, produced)
                 == (row.required_terms, row.produced_terms),
                 "sampled factor witness changed its exact arrow")
        signed = []
        for term in row.grammar_production.terms:
            expanded = _sympy_expand_presentation_term(term)
            _require(expanded == term.unsigned_entries,
                     "SymPy expansion disagrees with a G15+ factor witness")
            signed.append(expanded if term.presentation_sign == 1
                          else _negate(expanded))
            expansions += 1
        _require(_sparse_sum(*signed) == row.boundary_entries,
                 "SymPy expansion changed a G15+ boundary")

    accounting = _independent_legacy_accounting()
    checkpoint = campaign.checkpoint
    forward_states = compile_charts().forward_states
    independent_chart_state_digest = stable_digest(
        [row.state_id for row in forward_states]
    )
    independent_chart_provenance_digest = stable_digest([
        stable_digest({
            "state_id": row.state_id,
            "derivation_contexts": [list(context)
                                    for context in row.derivation_contexts],
            "resource_columns": list(row.resource_columns),
        }) for row in forward_states
    ])
    next_row = accounting["next_row"]
    _require(next_row == (
        LEGACY_FEEDBACK_PROCESSED_PAIRS,
        LEGACY_FEEDBACK_NEXT_STATE_ID,
        LEGACY_FEEDBACK_NEXT_PRODUCTION_ID,
    ), "independent legacy cursor is off by one")
    _require(
        checkpoint.ordered_worklist_sha256 == accounting["full_sha256"]
        and checkpoint.processed_prefix_sha256 == accounting["prefix_sha256"]
        and checkpoint.chart_state_set_sha256
        == independent_chart_state_digest
        and checkpoint.chart_provenance_sha256
        == independent_chart_provenance_digest
        and checkpoint.next_state_id == next_row[1]
        and checkpoint.next_production_id == next_row[2],
        "independent checkpoint/worklist digest disagrees",
    )
    logical = campaign.logical
    _require(
        logical.total_pair_count == accounting["total_count"]
        and logical.suffix_pair_count == accounting["suffix_count"]
        and logical.suffix_source_complete_count
        == accounting["source_complete_count"]
        and logical.suffix_source_absent_count
        == accounting["source_absent_count"]
        and logical.full_worklist_sha256 == accounting["full_sha256"]
        and logical.suffix_sha256 == accounting["suffix_sha256"]
        and logical.source_complete_agenda_sha256
        == accounting["agenda_sha256"]
        and logical.source_classification_sha256
        == accounting["classification_sha256"]
        and logical.first_source_absent_pair == accounting["first_absent"]
        and logical.last_source_absent_pair == accounting["last_absent"]
        and logical.first_source_complete_pair == accounting["first_complete"]
        and logical.last_source_complete_pair == accounting["last_complete"]
        and logical.source_guard_probes == accounting["guard_probes"],
        "independent logical suffix accounting disagrees",
    )
    control = campaign.control
    control_complete = set(required_by_id := dict(
        (production_id, required)
        for production_id, required, _ in _legacy_rows()
    )[control.production_id]) <= set(dict(
        (row.state_id, row) for row in compile_charts().forward_states
    )[control.state_id].terms)
    dense_control_ordinal = (accounting["complete_rows"].index(next_row)
                             if control_complete else None)
    _require(control.application_count == 1
             and control.source_complete == control_complete
             and control.dense_source_complete_ordinal
             == dense_control_ordinal,
             "resume boundary control multiplicity/dense ordinal disagrees")
    replayed = accounting["complete_rows"][:campaign.transitions.replayed_count]
    _require(campaign.transitions.first_replayed_pair
             == (replayed[0] if replayed else None)
             and campaign.transitions.last_replayed_pair
             == (replayed[-1] if replayed else None),
             "dense transition prefix endpoints disagree")
    if campaign.transitions.cursor is not None:
        cursor = campaign.transitions.cursor
        expected_cursor = accounting["complete_rows"][
            campaign.transitions.replayed_count
        ]
        _require((cursor.processed_transition_count,
                  cursor.next_transition_ordinal)
                 == (len(replayed), len(replayed))
                 and (cursor.legacy_ordinal, cursor.state_id,
                      cursor.production_id) == expected_cursor,
                 "dense transition inclusive cursor disagrees")
    # Rebuild every visited legacy transition—not a sample—and retain every
    # exact signed demand-bearing result.  This is the independent source of
    # truth for the entry-union handoff.
    from u3_plan16_resume import legacy_feedback_production_aliases

    legacy_by_id, legacy_aliases = legacy_feedback_production_aliases(
        registry
    )
    interfaces = {
        row.production_id: (
            frozenset(row.required_terms + row.produced_terms),
            row.has_junction,
        ) for row in registry.productions
    }
    for production_id, production in legacy_by_id.items():
        alias_ids = legacy_aliases[production_id]
        _require(alias_ids and all(
            (registry.by_id[alias].required_terms,
             registry.by_id[alias].produced_terms)
            == (production.required_terms, production.produced_terms)
            for alias in alias_ids
        ), "legacy feedback alias sides disagree")
        interfaces[production_id] = (
            frozenset(production.required_terms + production.produced_terms),
            registry.by_id[alias_ids[0]].has_junction,
        )
    state_by_id = {row.state_id: row for row in forward_states}
    demands = set(registry.demands)
    independent_hits = []
    for legacy_ordinal, state_id, production_id in replayed:
        result, reason = _independent_forward_apply(
            state_by_id[state_id], legacy_by_id[production_id],
            interfaces=interfaces,
        )
        if result is None:
            _require(reason != "required_exact_source_absent",
                     "dense I row failed its first guard independently")
            continue
        hit_terms = tuple(sorted(set(result["terms"]) & demands))
        if hit_terms:
            independent_hits.append({
                "legacy_ordinal": legacy_ordinal,
                "source_state_id": state_id,
                "production_id": production_id,
                "result_state_id": result["state_id"],
                "demand_terms": [_term_data(term) for term in hit_terms],
            })
    actual_hits = [
        row.to_data() for row in campaign.transitions.demand_hits
    ]
    _require(
        actual_hits == independent_hits
        and campaign.transitions.first_demand_hit
        == (None if not independent_hits else independent_hits[0])
        and campaign.transitions.demand_hit_set_sha256
        == stable_digest(independent_hits)
        and campaign.transitions.reached_demand_count == len({
            term for row in campaign.transitions.demand_hits
            for term in row.demand_terms
        }),
        "independent exhaustive legacy demand-hit ledger disagrees",
    )
    chart_state_lookup = {row.state_id: row for row in forward_states}
    entry_seed_by_key: dict[tuple[object, ...], object] = {}
    for hit, witness in zip(
        campaign.transitions.demand_hits, independent_hits,
    ):
        result, reason = _independent_forward_apply(
            chart_state_lookup[hit.source_state_id],
            legacy_by_id[hit.production_id], interfaces=interfaces,
        )
        _require(result is not None and reason == "applied"
                 and result["state_id"] == witness["result_state_id"],
                 "legacy entry seed failed independent replay")
        key = (
            result["direction"], result["terms"],
            result["boundary_entries"], result["goal_pairs"],
            len(result["goal_pairs"]), result["demand_term"],
            result["junction_component_count"],
            result["resource_columns"],
        )
        entry_seed_by_key.setdefault(key, SimpleNamespace(
            **result, application_key=key,
        ))
    entry_context_count, entry_context_digest = (
        _independent_validate_entry_derivations(
            tuple(entry_seed_by_key.values()), registry, compile_grammar(),
        )
    )
    rows = {
        "kind": "plan16_apoly_registry_resume_control",
        "status": "passed",
        "production_count": len(actual),
        "base_production_count": len(registry.base_productions),
        "base_oriented_side_pair_count": len({
            (row.required_terms, row.produced_terms)
            for row in registry.base_productions
        }),
        "base_shared_side_extra_operation_count": (
            len(registry.base_productions) - len({
                (row.required_terms, row.produced_terms)
                for row in registry.base_productions
            })
        ),
        "learned_production_count": len(registry.learned_productions),
        "learned_pre_dedup_count": pre_dedup,
        "learned_orientation_population": dict(sorted(population.items())),
        "registry_factor_sample_count": len(sampled),
        "registry_factor_expansion_count": expansions,
        "legacy_worklist_count": accounting["total_count"],
        "legacy_processed_prefix_count": LEGACY_FEEDBACK_PROCESSED_PAIRS,
        "legacy_suffix_count": accounting["suffix_count"],
        "legacy_source_complete_suffix_count": accounting[
            "source_complete_count"
        ],
        "legacy_demand_hit_witness_count": len(independent_hits),
        "legacy_entry_derivation_context_count": entry_context_count,
        "legacy_entry_derivation_context_set_sha256": entry_context_digest,
        "checkpoint_next_pair": list(next_row),
        "production_report_dictionary_imported": False,
    }
    _require(
        rows["base_oriented_side_pair_count"] == 29_658
        and rows["base_shared_side_extra_operation_count"] == 24,
        "base complete-operation/endpoint-pair multiplicity changed",
    )
    rows["control_sha256"] = stable_digest(rows)
    return rows


def _raw_incidence_signature(incidence: object) -> tuple[
    TermKey, tuple[TermKey, ...], tuple[TermKey, ...]
]:
    required, produced = _literal_presentation_sides(incidence.terms)
    demand_candidates = tuple(
        term for term in produced
        if term[0] == incidence.demanded_column
    )
    _require(len(demand_candidates) == 1,
             "raw incidence has no unique produced demand")
    return demand_candidates[0], required, produced


def _independent_context_guard_witness(
    obligation: object, state: object, production: object,
    rejection_reason: str,
) -> dict[str, object]:
    live = set(state.terms)
    required = set(production.required_terms)
    produced = set(production.produced_terms)
    remaining = live - required
    old_goals = {goal for pair in state.goal_pairs for goal in pair}
    production_goals = set(
        () if production.goal_pair is None else production.goal_pair
    )
    payload = {
        "schema": "plan16_context_guard_witness_v1",
        "obligation_id": obligation.obligation_id,
        "source_state_id": state.state_id,
        "production_id": production.production_id,
        "source_terms": [_term_data(term) for term in state.terms],
        "source_boundary_entries": [list(row)
                                    for row in state.boundary_entries],
        "source_goal_pairs": [list(row) for row in state.goal_pairs],
        "source_derivation_contexts": [
            list(row) for row in state.derivation_contexts
        ],
        "source_resource_columns": list(state.resource_columns),
        "live_required_terms": [
            _term_data(term) for term in sorted(live & required)
        ],
        "remaining_live_terms": [
            _term_data(term) for term in sorted(remaining)
        ],
        "exact_target_overlap_terms": [
            _term_data(term) for term in sorted(produced & remaining)
        ],
        "target_collision_columns": sorted(
            {column for column, _ in produced}
            & {column for column, _ in remaining}
        ),
        "goal_overlap": sorted(production_goals & old_goals),
        "junction_term_count": _junction_count(state.terms),
        "junction_component_count": state.junction_component_count,
        "depth": state.depth,
        "remaining_depth": MAX_DERIVATION_DEPTH - state.depth,
        "deficit": state.deficit,
        "remaining_deficit": 3 - state.deficit,
        "rejection_reason": rejection_reason,
    }
    return {"witness_id": stable_digest(payload), **payload}


def _independent_endpoint_closure(
    productions: Sequence[object], roots: Sequence[TermKey], *, depth: int = 4,
) -> tuple[TermKey, ...]:
    seen = set(roots)
    for _ in range(depth):
        added = {
            term for production in productions
            if set(production.required_terms) <= seen
            for term in production.produced_terms if term not in seen
        }
        seen.update(added)
    return tuple(sorted(seen))


def _independent_reverse_closure(
    productions: Sequence[object], demand: TermKey, *, depth: int = 4,
) -> tuple[TermKey, ...]:
    seen = {demand}
    for _ in range(depth):
        added = {
            term for production in productions
            if set(production.produced_terms) & seen
            for term in production.required_terms if term not in seen
        }
        seen.update(added)
    return tuple(sorted(seen))


def _independent_cone_id(demand: TermKey) -> str:
    return stable_digest({
        "schema": "plan16_exact_demand_cone_v1",
        "demand": _term_data(demand),
    })


@lru_cache(maxsize=1)
def obligations_cones_independent_report() -> dict[str, object]:
    """Rebuild all 1,440 AND obligations and all 96 endpoint cones."""

    _require_apoly()
    atlas = compile_cone_atlas()
    registry = compile_g15_registry()
    grammar = compile_grammar()
    incidences = tuple(sorted(
        compile_targeted_signings().incidences,
        key=lambda row: row.incidence_id,
    ))
    _require(len(incidences) == 1_440,
             "independent raw incidence population changed")
    producer_raw = {
        row.raw_incidence_ids[0]: row for row in atlas.obligations
    }
    _require(len(producer_raw) == len(incidences),
             "producer lost or duplicated a raw incidence obligation")
    groups: dict[tuple[object, ...], list[str]] = defaultdict(list)
    demands = set(registry.demands)
    records = compile_columns()
    incidence_graph = nx.DiGraph()
    for incidence in incidences:
        signature = _raw_incidence_signature(incidence)
        demand, required, produced = signature
        _require(demand in demands,
                 "raw incidence demand is absent from the exact demand set")
        groups[signature].append(incidence.incidence_id)
        row = producer_raw[incidence.incidence_id]
        _require(
            row.signature == signature
            and row.raw_incidence_ids == (incidence.incidence_id,)
            and row.relation_ids == (incidence.relation_id,)
            and row.demand_transport_ids == (incidence.demand_transport_id,)
            and row.cone_id == _independent_cone_id(demand),
            "raw AND obligation does not bind its literal incidence",
        )
        _require(_difference(produced, required) == ()
                 and _sparse_sum(*(
                     term.signed_entries for term in incidence.terms
                 )) == (),
                 "raw AND hyperarc does not replay its zero boundary")
        operation = ("obligation", incidence.incidence_id)
        incidence_graph.add_node(operation, bipartite="operation")
        for term in required:
            term_node = ("term", term)
            incidence_graph.add_edge(term_node, operation, role="required")
        for term in produced:
            term_node = ("term", term)
            incidence_graph.add_edge(operation, term_node, role="produced")
    unique = {row.signature: row for row in atlas.unique_obligations}
    _require(set(unique) == set(groups),
             "unique obligation dedup does not match exact AND sides")
    for signature, incidence_ids in groups.items():
        row = unique[signature]
        _require(row.raw_incidence_ids == tuple(sorted(incidence_ids)),
                 "unique obligation lost raw incidence provenance")

    base_forward = tuple(sorted({
        *grammar.root_terms,
        *(term for layer in grammar.forward_layers for term in layer),
    }))
    g15_forward = _independent_endpoint_closure(
        registry.productions, grammar.root_terms,
    )
    _require(base_forward == atlas.base_forward_terms
             and g15_forward == atlas.g15_forward_terms,
             "independent endpoint forward closure disagrees")
    forward = set(g15_forward)
    state_by_id = atlas.state_by_id
    production_by_id = registry.by_id
    postings: dict[TermKey, set[str]] = defaultdict(set)
    for state_id, state in state_by_id.items():
        for term in state.terms:
            postings[term].add(state_id)
    interfaces = {
        production.production_id: (
            frozenset(production.required_terms
                      + production.produced_terms),
            production.has_junction,
        ) for production in registry.productions
    }
    produced_by_term: dict[TermKey, set[str]] = defaultdict(set)
    for production in registry.productions:
        for term in production.produced_terms:
            produced_by_term[term].add(production.production_id)

    def smallest_missing(required: tuple[TermKey, ...]) -> tuple[TermKey, ...]:
        candidates = set().union(*(postings.get(term, set())
                                   for term in required))
        if not candidates:
            return required
        present_by_state: dict[str, set[TermKey]] = defaultdict(set)
        for term in required:
            for state_id in postings.get(term, set()):
                present_by_state[state_id].add(term)
        return min(
            (tuple(sorted(set(required) - present))
             for present in present_by_state.values()),
            key=lambda values: (len(values), values),
        )

    independent_obligation_witness_count = 0
    entry_derivation_seeds: list[object] = []
    for row in atlas.unique_obligations:
        production = production_by_id[row.application_production_id]
        _require((production.required_terms, production.produced_terms)
                 == (row.required_terms, row.produced_terms),
                 "obligation application ID does not bind its exact sides")
        source_sets = [postings.get(term, set())
                       for term in row.required_terms]
        joint = (() if not source_sets or any(not values for values in source_sets)
                 else tuple(sorted(set.intersection(
                     *(set(values) for values in source_sets)
                 ))))
        rejection: Counter[str] = Counter()
        witnesses = []
        for state_id in joint:
            result, reason = _independent_forward_apply(
                state_by_id[state_id], production, interfaces=interfaces,
            )
            if result is None:
                _require(reason != "required_exact_source_absent",
                         "joint obligation failed its literal first guard")
                rejection[reason] += 1
            else:
                witnesses.append((state_id, result["state_id"]))
                if row.demand_term in set(result["terms"]):
                    entry_derivation_seeds.append(
                        SimpleNamespace(**result)
                    )
        witnesses = sorted(witnesses)
        missing = () if joint else smallest_missing(row.required_terms)
        if any(term not in forward for term in row.required_terms):
            disposition = "source_absent_structurally_in_g15"
        elif any(not postings.get(term) for term in row.required_terms):
            disposition = (
                "sources_endpoint_reachable_but_unseen_before_frontier"
            )
        elif not joint:
            disposition = "sources_exist_only_in_different_retained_contexts"
        elif witnesses:
            disposition = "coordinate_applicable_demand_entry"
        else:
            bound_reasons = {
                "molecule_leaf_cap", "deficit_cap",
                "junction_interface_cap", "depth_cap",
                "junction_component_cap",
            }
            disposition = (
                "production_applies_but_outside_declared_bounds"
                if rejection and set(rejection) <= bound_reasons else
                "sources_coexist_context_guard_fails"
            )
        predecessors = tuple(sorted({
            production_id for term in missing
            for production_id in produced_by_term.get(term, set())
        }))
        if not predecessors and not missing:
            predecessors = (production.production_id,)
        _require(
            row.source_posting_counts == tuple(
                (term, len(postings.get(term, set())))
                for term in row.required_terms
            )
            and row.joint_state_ids == joint
            and row.applicable_witnesses == tuple(witnesses)
            and row.applicable_state_ids
            == tuple(source_id for source_id, _ in witnesses)
            and row.applicable_result_state_ids
            == tuple(result_id for _, result_id in witnesses)
            and row.rejection_histogram == tuple(sorted(rejection.items()))
            and row.post_closure_disposition == disposition
            and row.missing_terms == missing
            and row.predecessor_production_ids == predecessors,
            "independent exhaustive obligation replay disagrees",
        )
        independent_obligation_witness_count += len(witnesses)
    expected_full: dict[TermKey, tuple[str, ...]] = {}
    reverse_counts = {}
    for demand in registry.demands:
        backward = _independent_reverse_closure(registry.productions, demand)
        reverse_counts[demand] = len(backward)
        backward_set = set(backward)
        expected_full[demand] = tuple(sorted(
            row.production_id for row in registry.productions
            if set(row.required_terms) <= forward
            and bool(set(row.produced_terms) & backward_set)
        ))
    active_demands = tuple(demand for demand in registry.demands
                           if demand in forward)
    full_union = tuple(sorted({production_id for demand in active_demands
                               for production_id in expected_full[demand]}))
    selected_union = full_union[:atlas.hyperarc_cap]
    selected_set = set(selected_union)
    _require(atlas.active_production_ids == selected_union,
             "active endpoint-hyperarc cap/prefix disagrees")
    cone_by_demand = {row.demand_term: row for row in atlas.cones}
    _require(set(cone_by_demand) == set(registry.demands),
             "cone atlas does not cover all exact demands")
    endpoint_graph = nx.DiGraph()
    obligations_by_demand: dict[TermKey, list[object]] = defaultdict(list)
    for obligation in atlas.unique_obligations:
        obligations_by_demand[obligation.demand_term].append(obligation)
    priority_rank = {
        "old_joint_context_unknown": 0,
        "old_missing_individual_source": 1,
        "old_outside_relevant_alphabet": 2,
        "direct_control": 3,
    }
    missing_cut_check_count = 0
    for demand in registry.demands:
        cone = cone_by_demand[demand]
        selected = tuple(value for value in expected_full[demand]
                         if value in selected_set)
        _require(
            cone.cone_id == _independent_cone_id(demand)
            and cone.base_reachable == (demand in set(base_forward))
            and cone.g15_reachable == (demand in forward)
            and cone.active == cone.g15_reachable
            and cone.production_ids == selected,
            "independent endpoint cone flags/arcs disagree",
        )
        literal_hits = tuple(sorted(
            state_id for state_id in cone.state_ids
            if demand in set(state_by_id[state_id].terms)
        ))
        _require(cone.hit_state_ids == literal_hits,
                 "cone hit population is not literal retained membership")
        entry_derivation_seeds.extend(
            state_by_id[state_id] for state_id in literal_hits
        )
        cone_obligations = tuple(sorted(
            obligations_by_demand.get(demand, ()),
            key=lambda row: (priority_rank[row.priority_class],
                             row.obligation_id),
        ))
        application_witnesses = {
            result_id for obligation in cone_obligations
            for _, result_id in obligation.applicable_witnesses
        }
        if literal_hits or application_witnesses:
            _require(cone.missing_cut is None,
                     "coordinate/application witness retained a missing cut")
        elif not cone_obligations:
            _require(cone.missing_cut is not None,
                     "unwitnessed cone lacks a missing-cut record")
            expected = (
                (), (), (), (), (), (), stable_digest([]),
                "no_incidence_obligation",
            )
            actual_cut = cone.missing_cut
            _require((actual_cut.missing_terms, actual_cut.obligation_ids,
                      actual_cut.predecessor_production_ids,
                      actual_cut.guard_profile,
                      actual_cut.joint_source_ids,
                      actual_cut.guard_witnesses,
                      actual_cut.guard_witness_set_sha256,
                      actual_cut.status) == expected,
                     "empty-obligation missing cut disagrees")
            missing_cut_check_count += 1
        else:
            selected_obligation = min(cone_obligations, key=lambda row: (
                len(row.missing_terms), priority_rank[row.priority_class],
                row.missing_terms, row.obligation_id,
            ))
            missing = selected_obligation.missing_terms
            ids = tuple(sorted(row.obligation_id for row in cone_obligations
                               if row.missing_terms == missing))
            predecessors = tuple(sorted({
                value for row in cone_obligations
                if row.missing_terms == missing
                for value in row.predecessor_production_ids
            }))
            guards: Counter[str] = Counter()
            for obligation in cone_obligations:
                if obligation.missing_terms == missing:
                    guards.update(dict(obligation.rejection_histogram))
            guard_profile = tuple(sorted(guards.items()))
            selected_rows = tuple(
                row for row in cone_obligations
                if row.missing_terms == missing
            )
            joint_source_ids = tuple(sorted({
                source_id for row in selected_rows
                for source_id in row.joint_state_ids
            }))
            guard_witnesses = []
            for obligation in selected_rows:
                production = production_by_id[
                    obligation.application_production_id
                ]
                for source_id in obligation.joint_state_ids:
                    source = state_by_id[source_id]
                    result, reason = _independent_forward_apply(
                        source, production, interfaces=interfaces,
                    )
                    _require(
                        result is None
                        and reason != "required_exact_source_absent",
                        "independent cut guard is applicable or non-joint",
                    )
                    guard_witnesses.append(
                        _independent_context_guard_witness(
                            obligation, source, production, reason,
                        )
                    )
            guard_witnesses = sorted(
                guard_witnesses,
                key=lambda row: (
                    row["obligation_id"], row["source_state_id"],
                    row["production_id"], row["witness_id"],
                ),
            )
            _require(
                Counter(row["rejection_reason"]
                        for row in guard_witnesses)
                == Counter(dict(guard_profile)),
                "independent guard witnesses disagree with histogram",
            )
            guard_witness_digest = stable_digest(guard_witnesses)
            status = ("observed_frontier_cut" if cone.frontier is not None
                      else "joint_sources_context_guard"
                      if selected_obligation.joint_state_ids
                      else "exact_source_cut")
            expected_id = stable_digest({
                "schema": "plan16_missing_interface_cut_v3",
                "cone_id": cone.cone_id, "demand": _term_data(demand),
                "missing": [_term_data(term) for term in missing],
                "obligations": list(ids),
                "predecessors": list(predecessors),
                "guards": list(guard_profile),
                "joint_source_ids": list(joint_source_ids),
                "guard_witness_set_sha256": guard_witness_digest,
                "status": status,
            })
            cut = cone.missing_cut
            _require(cut is not None
                     and cut.cut_id == expected_id
                     and cut.missing_terms == missing
                     and cut.obligation_ids == ids
                     and cut.predecessor_production_ids == predecessors
                     and cut.guard_profile == guard_profile
                     and cut.joint_source_ids == joint_source_ids
                     and [row.to_data() for row in cut.guard_witnesses]
                     == guard_witnesses
                     and cut.guard_witness_set_sha256
                     == guard_witness_digest
                     and cut.status == status,
                     "independent missing interface cut disagrees")
            missing_cut_check_count += 1
        for production_id in selected:
            row = production_by_id[production_id]
            operation = (cone.cone_id, production_id)
            endpoint_graph.add_node(operation, bipartite="operation")
            for term in row.required_terms:
                endpoint_graph.add_edge((cone.cone_id, term), operation)
            for term in row.produced_terms:
                endpoint_graph.add_edge(operation, (cone.cone_id, term))

    # Replay deterministic spread rows without trusting transition reasons.
    transition_sample = _spread_sample(
        atlas.transitions, TRANSITION_REPLAY_SAMPLE,
    )
    for transition in transition_sample:
        source = state_by_id[transition.source_state_id]
        production = production_by_id[transition.production_id]
        result, reason = _independent_forward_apply(
            source, production, interfaces=interfaces,
        )
        _require(
            reason == transition.reason
            and (None if result is None else result["state_id"])
            == transition.result_state_id,
            "sampled cone transition does not replay literally",
        )
    # Independently add every exact resume hit to the same seed population;
    # then replay every distinct complete derivation context from the literal
    # signed block-26 root.
    resume = compile_resume_campaign()
    from u3_plan16_resume import legacy_feedback_production_aliases

    legacy, aliases = legacy_feedback_production_aliases(registry)
    resume_interfaces = dict(interfaces)
    for production_id, production in legacy.items():
        resume_interfaces[production_id] = (
            frozenset(production.required_terms + production.produced_terms),
            production_by_id[aliases[production_id][0]].has_junction,
        )
    plan15_states = {
        row.state_id: row for row in compile_charts().forward_states
    }
    for hit in resume.transitions.demand_hits:
        result, reason = _independent_forward_apply(
            plan15_states[hit.source_state_id], legacy[hit.production_id],
            interfaces=resume_interfaces,
        )
        _require(
            result is not None and reason == "applied"
            and result["state_id"] == hit.result_state_id
            and tuple(sorted(set(result["terms"]) & set(registry.demands)))
            == hit.demand_terms,
            "resume entry hit failed independent exact replay",
        )
        entry_derivation_seeds.append(SimpleNamespace(**result))
    entry_context_count, entry_context_digest = (
        _independent_validate_entry_derivations(
            entry_derivation_seeds, registry, grammar,
        )
    )
    rows = {
        "kind": "plan16_apoly_obligation_cone_control",
        "status": "passed",
        "raw_obligation_count": len(incidences),
        "unique_obligation_count": len(groups),
        "demand_cone_count": len(cone_by_demand),
        "base_reachable_demand_count": sum(
            demand in set(base_forward) for demand in registry.demands
        ),
        "g15_reachable_demand_count": len(active_demands),
        "active_endpoint_hyperarc_count": len(selected_union),
        "full_active_endpoint_hyperarc_count": len(full_union),
        "obligation_incidence_graph_node_count": incidence_graph.number_of_nodes(),
        "obligation_incidence_graph_edge_count": incidence_graph.number_of_edges(),
        "endpoint_cone_graph_node_count": endpoint_graph.number_of_nodes(),
        "endpoint_cone_graph_edge_count": endpoint_graph.number_of_edges(),
        "reverse_closure_size_histogram": dict(sorted(Counter(
            reverse_counts.values()
        ).items())),
        "transition_replay_sample_count": len(transition_sample),
        "unique_obligation_replay_count": len(atlas.unique_obligations),
        "obligation_application_witness_count": (
            independent_obligation_witness_count
        ),
        "missing_cut_check_count": missing_cut_check_count,
        "entry_derivation_seed_source_count": len(entry_derivation_seeds),
        "entry_derivation_context_count": entry_context_count,
        "entry_derivation_context_set_sha256": entry_context_digest,
        "production_report_dictionary_imported": False,
    }
    rows["control_sha256"] = stable_digest(rows)
    return rows


def _independent_seed_key(member: object) -> tuple[object, ...]:
    """Rebuild Q_app observables without invoking producer key helpers."""

    records = compile_columns()
    exposed = tuple(sorted(
        term for term in member.terms
        if (spatial_class(records[term[0]]) != "margin"
            or term in member.consumable_terms)
    ))
    exposed_columns = tuple(sorted({column for column, _ in exposed}))
    historical = tuple(
        column for column in member.resource_columns
        if column not in set(exposed_columns)
    )
    goal_mask = tuple(sorted(goal for pair in member.goal_pairs for goal in pair))
    junction_terms = tuple(sorted(
        term for term in member.terms
        if spatial_class(records[term[0]]) == "junction"
    ))
    binding = (
        member.cone_id, member.cone_demand_term,
        "coordinate_root" if member.direction == "forward"
        else ("backward_demand", member.demand_term),
    )
    q_eq = (
        binding, member.direction, member.anchor_binding, goal_mask,
        member.boundary_entries, junction_terms,
    )
    deficit = (26 - len(member.terms)
               if member.direction == "forward" else len(member.terms) - 1)
    from u3_plan15_chart import (
        MAX_CONSUMED_GOALS, MAX_DERIVATION_DEPTH, MAX_JUNCTION_COMPONENTS,
        MAX_LIVE_JUNCTION_TERMS, MAX_MOLECULE_LEAVES,
    )
    limits = (
        member.depth, MAX_DERIVATION_DEPTH - member.depth,
        len(member.goal_pairs), MAX_MOLECULE_LEAVES - len(member.goal_pairs),
        len(goal_mask), MAX_CONSUMED_GOALS - len(goal_mask),
        deficit, 3 - deficit, len(junction_terms),
        MAX_LIVE_JUNCTION_TERMS - len(junction_terms),
        member.junction_component_count,
        MAX_JUNCTION_COMPONENTS - member.junction_component_count,
    )
    resource_contract = (
        ("historical_frozen_internal", historical),
        (("forward_live_source" if member.direction == "forward"
          else "backward_live_frontier"), exposed_columns),
        ("legally_shareable_exact_interface", exposed_columns),
    )
    return (
        q_eq, exposed, member.goal_pairs, len(member.terms), deficit,
        member.junction_component_count, limits, resource_contract,
    )


def _independent_partition(
    members: Sequence[object], keys: Mapping[str, object],
) -> tuple[tuple[str, ...], ...]:
    groups: dict[object, list[str]] = defaultdict(list)
    for member in members:
        groups[keys[member.member_id]].append(member.member_id)
    return tuple(sorted((tuple(sorted(values)) for values in groups.values()),
                        key=lambda row: row))


def _canonical_pairs(values: Iterable[tuple[int, int]]) -> tuple[
    tuple[int, int], ...
]:
    return tuple(sorted((min(left, right), max(left, right))
                        for left, right in values))


def _columns_distinct(terms: Iterable[TermKey]) -> bool:
    columns = [column for column, _ in terms]
    return len(columns) == len(set(columns))


def _junction_count(terms: Iterable[TermKey]) -> int:
    records = compile_columns()
    return sum(spatial_class(records[column]) == "junction"
               for column, _ in terms)


def _independent_component_count(
    derivation: Sequence[str], interfaces: Mapping[
        str, tuple[frozenset[TermKey], bool]
    ],
) -> int:
    rows = [interfaces[production_id] for production_id in derivation]
    _require(len(rows) == len(derivation),
             "checker component replay lost an interface")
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
    return len({find(index) for index, (_, junction) in enumerate(rows)
                if junction})


def _independent_state_id(result: Mapping[str, object]) -> str:
    return stable_digest({
        "schema": "plan15_chart_application_state_v1",
        "direction": result["direction"],
        "terms": [_term_data(term) for term in result["terms"]],
        "boundary": [list(row) for row in result["boundary_entries"]],
        "goal_pairs": [list(pair) for pair in result["goal_pairs"]],
        "demand": (None if result["demand_term"] is None else
                   _term_data(result["demand_term"])),
        "junction_component_count": result["junction_component_count"],
        "resource_columns": list(result["resource_columns"]),
    })


def _independent_forward_apply(
    state: object, production: object, *,
    interfaces: Mapping[str, tuple[frozenset[TermKey], bool]],
) -> tuple[dict[str, object] | None, str]:
    """Checker-local literal G15 application; no producer semantic helper."""

    witness = getattr(production, "grammar_production", production)
    live = set(state.terms)
    required = set(witness.required_terms)
    if not required <= live:
        return None, "required_exact_source_absent"
    if any(column in set(fixed_anchor().indices) for column, _ in required):
        return None, "fixed_anchor_source_forbidden"
    pairs = state.goal_pairs
    if witness.goal_pair is not None:
        old_goals = {goal for pair in pairs for goal in pair}
        if set(witness.goal_pair) & old_goals:
            return None, "residual_goal_overlap"
        pairs = _canonical_pairs(pairs + (witness.goal_pair,))
    if len(pairs) > MAX_MOLECULE_LEAVES:
        return None, "molecule_leaf_cap"
    remaining = live - required
    produced = set(witness.produced_terms)
    if len(produced) != len(witness.produced_terms):
        return None, "duplicate_exact_target"
    if ({column for column, _ in remaining}
            & {column for column, _ in produced}):
        return None, "target_column_collision"
    terms = tuple(sorted(remaining | produced))
    if not _columns_distinct(terms):
        return None, "target_support_collision"
    if 26 - len(terms) > 3:
        return None, "deficit_cap"
    if _junction_count(terms) > MAX_LIVE_JUNCTION_TERMS:
        return None, "junction_interface_cap"
    parent_contexts = tuple(context for context in state.derivation_contexts
                            if len(context) < MAX_DERIVATION_DEPTH)
    if not parent_contexts:
        return None, "depth_cap"
    contexts = tuple(sorted(
        {context + (witness.production_id,) for context in parent_contexts},
        key=lambda row: (len(row), row),
    ))
    component_rows: dict[int, list[tuple[str, ...]]] = defaultdict(list)
    for context in contexts:
        component_rows[_independent_component_count(
            context, interfaces,
        )].append(context)
    component_signatures = tuple(sorted(component_rows))
    _require(len(component_signatures) == 1,
             "checker found component-signature divergence")
    components = component_signatures[0]
    if components > MAX_JUNCTION_COMPONENTS:
        return None, "junction_component_cap"
    contexts = tuple(sorted(component_rows[components],
                            key=lambda row: (len(row), row)))
    boundary = _sparse_sum(state.boundary_entries,
                           witness.boundary_entries)
    if _difference(terms, compile_grammar().root_terms) != boundary:
        return None, "literal_forward_boundary_mismatch"
    production_columns = {
        column for column, _ in (witness.required_terms
                                 + witness.produced_terms)
    }
    resources = tuple(sorted(set(state.resource_columns)
                             | production_columns))
    replayed = {
        tuple(sorted({column for production_id in context
                      for column, _ in interfaces[production_id][0]}))
        for context in contexts
    }
    _require(replayed == {resources},
             "checker resource history does not replay")
    result = {
        "direction": "forward", "terms": terms,
        "boundary_entries": boundary, "goal_pairs": pairs,
        "depth": len(contexts[0]),
        "junction_component_count": components,
        "demand_term": None, "derivation_contexts": contexts,
        "resource_columns": resources,
    }
    result["state_id"] = _independent_state_id(result)
    return result, "applied"


def _independent_validate_entry_derivations(
    seeds: Sequence[object], registry: object, grammar: object,
) -> tuple[int, str]:
    """Replay every supplied entry provenance from the literal root."""

    from u3_plan16_resume import legacy_feedback_production_aliases

    legacy, aliases = legacy_feedback_production_aliases(registry)
    productions = dict(registry.by_id)
    productions.update(legacy)
    interfaces = {
        row.production_id: (
            frozenset(row.required_terms + row.produced_terms),
            row.has_junction,
        ) for row in registry.productions
    }
    for production_id, production in legacy.items():
        interfaces[production_id] = (
            frozenset(production.required_terms + production.produced_terms),
            registry.by_id[aliases[production_id][0]].has_junction,
        )
    root = SimpleNamespace(
        direction="forward", terms=grammar.root_terms,
        boundary_entries=(), goal_pairs=(), depth=0,
        derivation_contexts=((),), resource_columns=(),
        junction_component_count=0, demand_term=None,
    )
    root.state_id = _independent_state_id({
        "direction": root.direction, "terms": root.terms,
        "boundary_entries": root.boundary_entries,
        "goal_pairs": root.goal_pairs,
        "demand_term": root.demand_term,
        "junction_component_count": root.junction_component_count,
        "resource_columns": root.resource_columns,
    })

    def value(row: object, name: str) -> object:
        return row[name] if isinstance(row, Mapping) else getattr(row, name)

    rows = []
    seen = set()
    for seed in seeds:
        for context in value(seed, "derivation_contexts"):
            identity = (value(seed, "state_id"), context)
            if identity in seen:
                continue
            seen.add(identity)
            current = root
            for production_id in context:
                _require(production_id in productions,
                         "entry derivation names an absent exact production")
                result, reason = _independent_forward_apply(
                    current, productions[production_id],
                    interfaces=interfaces,
                )
                _require(result is not None and reason == "applied",
                         "entry derivation fails ordered root replay")
                current = SimpleNamespace(**result)
            expected_key = (
                value(seed, "direction"), value(seed, "terms"),
                value(seed, "boundary_entries"), value(seed, "goal_pairs"),
                len(value(seed, "goal_pairs")), None,
                value(seed, "junction_component_count"),
                value(seed, "resource_columns"),
            )
            actual_key = (
                current.direction, current.terms, current.boundary_entries,
                current.goal_pairs, len(current.goal_pairs),
                current.demand_term, current.junction_component_count,
                current.resource_columns,
            )
            _require(
                actual_key == expected_key
                and current.state_id == value(seed, "state_id"),
                "entry derivation does not reconstruct exact application key",
            )
            rows.append({
                "state_id": current.state_id,
                "context": list(context),
                "application_key_sha256": stable_digest(actual_key),
            })
    rows.sort(key=lambda row: (row["state_id"], row["context"]))
    return len(rows), stable_digest(rows)


def _independent_backward_apply(
    member: object, production: object, *,
    interfaces: Mapping[str, tuple[frozenset[TermKey], bool]],
) -> tuple[dict[str, object] | None, str]:
    witness = getattr(production, "grammar_production", production)
    frontier = set(member.terms)
    produced = set(witness.produced_terms)
    if not produced <= frontier:
        return None, "produced_interface_not_contained"
    pairs = member.goal_pairs
    if witness.goal_pair is not None:
        if set(witness.goal_pair) & {goal for pair in pairs for goal in pair}:
            return None, "residual_goal_overlap"
        pairs = _canonical_pairs(pairs + (witness.goal_pair,))
    if len(pairs) > MAX_MOLECULE_LEAVES:
        return None, "molecule_leaf_cap"
    remaining = frontier - produced
    if ({column for column, _ in remaining}
            & {column for column, _ in witness.required_terms}):
        return None, "backward_frontier_collision"
    terms = tuple(sorted(remaining | set(witness.required_terms)))
    if not _columns_distinct(terms):
        return None, "backward_support_collision"
    if len(terms) - 1 > 3:
        return None, "deficit_cap"
    if _junction_count(terms) > MAX_LIVE_JUNCTION_TERMS:
        return None, "junction_interface_cap"
    parent_contexts = tuple(
        context for context in member.derivation_contexts
        if len(context) < MAX_DERIVATION_DEPTH
    )
    if not parent_contexts:
        return None, "depth_cap"
    contexts = tuple(sorted(
        {context + (witness.production_id,)
         for context in parent_contexts},
        key=lambda row: (len(row), row),
    ))
    component_values = {_independent_component_count(row, interfaces)
                        for row in contexts}
    _require(len(component_values) == 1,
             "checker backward component signature diverges")
    components = next(iter(component_values))
    if components > MAX_JUNCTION_COMPONENTS:
        return None, "junction_component_cap"
    boundary = _sparse_sum(member.boundary_entries,
                           witness.boundary_entries)
    if _difference((member.demand_term,), terms) != boundary:
        return None, "literal_backward_boundary_mismatch"
    resources = tuple(sorted(set(member.resource_columns) | {
        column for column, _ in (witness.required_terms
                                 + witness.produced_terms)
    }))
    replayed_resources = {
        tuple(sorted({
            column for production_id in context
            for column, _ in interfaces[production_id][0]
        })) for context in contexts
    }
    _require(replayed_resources == {resources},
             "checker backward resource history does not replay")
    result = {
        "direction": "backward", "terms": terms,
        "boundary_entries": boundary, "goal_pairs": pairs,
        "depth": len(contexts[0]),
        "junction_component_count": components,
        "demand_term": member.demand_term,
        "derivation_contexts": contexts,
        "resource_columns": resources,
    }
    result["state_id"] = _independent_state_id(result)
    return result, "applied"


def _independent_result_seed(result: Mapping[str, object], source: object) -> tuple[
    object, ...
]:
    proxy = type("IndependentResult", (), result)()
    proxy.cone_id = source.cone_id
    proxy.cone_demand_term = source.cone_demand_term
    proxy.anchor_binding = source.anchor_binding
    proxy.consumable_terms = source.consumable_terms
    return _independent_seed_key(proxy)


def _independent_context_member_id(
    result: Mapping[str, object], source: object,
) -> str:
    return stable_digest({
        "schema": "plan16_context_member_v1",
        "state_id": result["state_id"],
        "derivation_contexts": [list(row)
                                for row in result["derivation_contexts"]],
        "resource_columns": list(result["resource_columns"]),
        "cone_id": source.cone_id,
        "cone_demand": (None if source.cone_demand_term is None else
                        _term_data(source.cone_demand_term)),
        "anchor_binding": source.anchor_binding,
    })


def _independent_application_key(row: object) -> tuple[object, ...]:
    """Reconstruct the provenance-free chart application key literally."""

    get = (row.__getitem__ if isinstance(row, Mapping)
           else lambda name: getattr(row, name))
    goal_pairs = get("goal_pairs")
    return (
        get("direction"), get("terms"), get("boundary_entries"), goal_pairs,
        len(goal_pairs), get("demand_term"),
        get("junction_component_count"), get("resource_columns"),
    )


def _independent_parallel_apply(
    member: object, item: object, *,
    interfaces: Mapping[str, tuple[frozenset[TermKey], bool]],
) -> tuple[dict[str, object] | None, str]:
    forward = member.direction == "forward"
    live = set(member.terms)
    consumed = set(item.required_terms if forward else item.produced_terms)
    absent = ("macro_required_exact_source_absent" if forward else
              "backward_macro_produced_interface_absent")
    if not consumed <= live:
        return None, absent
    consumed_columns = {column for column, _ in consumed}
    collision = (set(item.resource_columns) - consumed_columns) \
        & set(member.resource_columns)
    if collision:
        return None, ("macro_resource_history_collision" if forward else
                      "backward_macro_resource_history_collision")
    if forward and any(column in set(fixed_anchor().indices)
                       for column, _ in consumed):
        return None, "macro_fixed_anchor_source_forbidden"
    old_goals = {goal for pair in member.goal_pairs for goal in pair}
    if any(goal in old_goals for pair in item.goal_pairs for goal in pair):
        return None, ("macro_residual_goal_overlap" if forward else
                      "backward_macro_goal_overlap")
    pairs = _canonical_pairs(member.goal_pairs + item.goal_pairs)
    if len(pairs) > MAX_MOLECULE_LEAVES:
        return None, ("macro_molecule_leaf_cap" if forward else
                      "backward_macro_leaf_cap")
    replacement = set(item.produced_terms if forward
                      else item.required_terms)
    remaining = live - consumed
    if ({column for column, _ in remaining}
            & {column for column, _ in replacement}):
        return None, ("macro_target_column_collision" if forward else
                      "backward_macro_source_collision")
    terms = tuple(sorted(remaining | replacement))
    if not _columns_distinct(terms):
        return None, ("macro_target_support_collision" if forward else
                      "backward_macro_support_collision")
    deficit = 26 - len(terms) if forward else len(terms) - 1
    if deficit > 3:
        return None, ("macro_deficit_cap" if forward else
                      "backward_macro_deficit_cap")
    if _junction_count(terms) > MAX_LIVE_JUNCTION_TERMS:
        return None, ("macro_junction_interface_cap" if forward else
                      "backward_macro_junction_cap")
    eligible = tuple(
        (context, provenance)
        for context in member.derivation_contexts
        for provenance in item.provenances
        if len(context) + item.depth <= MAX_DERIVATION_DEPTH
    )
    if not eligible:
        return None, ("macro_depth_cap" if forward else
                      "backward_macro_depth_cap")
    depth = min(len(context) + item.depth
                for context, _ in eligible)
    derivations = tuple(
        context + provenance.terminal_multiset
        for context, provenance in eligible
    )
    component_values = {_independent_component_count(row, interfaces)
                        for row in derivations}
    _require(len(component_values) == 1,
             "checker macro component signature diverges")
    components = next(iter(component_values))
    if components > MAX_JUNCTION_COMPONENTS:
        return None, ("macro_junction_component_cap" if forward else
                      "backward_macro_component_cap")
    boundary = _sparse_sum(member.boundary_entries, item.boundary_entries)
    expected = (_difference(terms, compile_grammar().root_terms) if forward
                else _difference((member.demand_term,), terms))
    if expected != boundary:
        return None, ("macro_literal_boundary_mismatch" if forward else
                      "backward_macro_boundary_mismatch")
    resources = tuple(sorted(set(member.resource_columns)
                             | set(item.resource_columns)))
    replayed_resources = {
        tuple(sorted({
            column for production_id in context
            for column, _ in interfaces[production_id][0]
        })) for context in derivations
    }
    _require(replayed_resources == {resources},
             "checker macro resource history does not replay")
    result = {
        "direction": "forward" if forward else "backward",
        "terms": terms, "boundary_entries": boundary,
        "goal_pairs": pairs, "depth": depth,
        "junction_component_count": components,
        "demand_term": None if forward else member.demand_term,
        "resource_columns": resources,
        "_result_type": ("ParallelCoordinateResult" if forward else
                         "ParallelBackwardResult"),
    }
    if forward:
        result["result_id"] = stable_digest({
            "schema": "plan15_parallel_coordinate_result_v1",
            "source_state_id": member.state_id, "item_id": item.item_id,
            "terms": [_term_data(term) for term in terms],
            "boundary": [list(row) for row in boundary],
            "goal_pairs": [list(pair) for pair in pairs], "depth": depth,
            "junction_component_count": components,
            "resource_columns": list(resources),
        })
    else:
        result["result_id"] = stable_digest({
            "schema": "plan15_parallel_backward_result_v1",
            "source_state_id": member.state_id, "item_id": item.item_id,
            "demand_term": _term_data(member.demand_term),
            "frontier_terms": [_term_data(term) for term in terms],
            "boundary": [list(row) for row in boundary],
            "goal_pairs": [list(pair) for pair in pairs], "depth": depth,
            "junction_component_count": components,
            "resource_columns": list(resources),
        })
    return result, "applied"


def _independent_operation_result(
    result: Mapping[str, object] | None, source: object, operation_id: str,
    retained_by_application: Mapping[
        tuple[str, str, tuple[object, ...]], object
    ],
) -> tuple[str | None, str | None, str | None]:
    if result is None:
        return None, None, None
    seed = _independent_result_seed(result, source)
    seed_digest = stable_digest(seed)
    if "derivation_contexts" in result:
        application_id = _independent_context_member_id(result, source)
        retained = retained_by_application.get((
            source.cone_id, str(result["state_id"]),
            _independent_application_key(result),
        ))
        retained_id = None
        if retained is not None:
            _require(
                _independent_application_key(retained)
                == _independent_application_key(result),
                "retained result lookup changed its application key",
            )
            child_contexts = set(result["derivation_contexts"])
            retained_contexts = set(retained.derivation_contexts)
            if child_contexts <= retained_contexts:
                retained_id = retained.member_id
        return seed_digest, application_id, retained_id
    application_id = stable_digest({
        "schema": "plan16_external_operation_application_v1",
        "source_member_id": source.member_id,
        "operation_id": operation_id,
        "result_type": result["_result_type"],
        "literal_result_id": result["result_id"],
        "result_seed": repr(seed),
    })
    return seed_digest, application_id, None


def _independent_meet(
    forward: object, backward: object, *,
    interfaces: Mapping[str, tuple[frozenset[TermKey], bool]],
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
    if ({goal for pair in forward.goal_pairs for goal in pair}
            & {goal for pair in backward.goal_pairs for goal in pair}):
        return "goal_overlap", None, None, None
    pairs = tuple(sorted(forward.goal_pairs + backward.goal_pairs))
    if len(pairs) > MAX_MOLECULE_LEAVES:
        return "leaf_cap", None, None, None
    eligible_contexts = tuple(
        left + right
        for left in forward.derivation_contexts
        for right in backward.derivation_contexts
        if len(left) + len(right) <= MAX_DERIVATION_DEPTH
    )
    if not eligible_contexts:
        return "depth_cap", None, None, None
    _require(backward.demand_term is not None,
             "checker backward meet lost its fixed demand")
    remaining = set(forward.terms) - set(backward.terms)
    if any(column == backward.demand_term[0] for column, _ in remaining):
        return "demand_target_collision", None, None, None
    result_terms = tuple(sorted(remaining | {backward.demand_term}))
    if not _columns_distinct(result_terms):
        return "support_collision", None, None, None
    if 26 - len(result_terms) > 3:
        return "deficit_cap", None, None, None
    boundary = _sparse_sum(
        forward.boundary_entries, backward.boundary_entries,
    )
    if _difference(result_terms, compile_grammar().root_terms) != boundary:
        return "boundary_mismatch", None, None, None
    components = {_independent_component_count(context, interfaces)
                  for context in eligible_contexts}
    if len(components) != 1:
        return "context_component_divergence", None, None, None
    component = next(iter(components))
    if component > MAX_JUNCTION_COMPONENTS:
        return "junction_component_cap", None, None, None
    resources = tuple(sorted(set(forward.resource_columns)
                             | set(backward.resource_columns)))
    replayed_resources = {
        tuple(sorted({
            column for production_id in context
            for column, _ in interfaces[production_id][0]
        })) for context in eligible_contexts
    }
    _require(replayed_resources == {resources},
             "checker meet resource history does not replay")
    depth = min(len(context) for context in eligible_contexts)
    result = {
        "direction": "forward", "terms": result_terms,
        "boundary_entries": boundary, "goal_pairs": pairs,
        "depth": depth,
        "junction_component_count": component, "demand_term": None,
        "resource_columns": resources,
    }
    seed = _independent_result_seed(result, forward)
    application_id = stable_digest({
        "schema": "plan16_exact_meet_application_v1",
        "forward_member_id": forward.member_id,
        "backward_member_id": backward.member_id,
        "result_seed": repr(seed),
    })
    return "compatible", stable_digest(seed), application_id, None


@lru_cache(maxsize=1)
def _independent_rank_one_registry() -> Mapping[TermKey, object]:
    """Build exact coefficient points from literal factors, independently."""

    from exact_linalg import Z
    from plan14_records import flatten_tensor_entries
    from plan6_fixtures import block26_u3_fixture
    from tensor_scheme import MatrixFormat, RankOneTerm

    space = MatrixFormat(3, 3, 3).tensor_space(Z)
    output: dict[TermKey, object] = {}
    fixture = block26_u3_fixture()
    for column, term in zip(fixture.indices, fixture.decomposition.terms):
        output[(column, flatten_tensor_entries(term.expand()))] = term
    for production in compile_grammar().productions:
        for term in production.terms:
            output.setdefault(
                actual_term_key(term), RankOneTerm(space, term.factors),
            )
    return output


def _independent_absorption(member: object) -> tuple[str, str | None]:
    typed = (member.direction == "forward" and member.deficit == 3
             and len(member.goal_pairs) == 3 and len(member.terms) == 23)
    if not typed:
        return "not_typed", None
    from u3_flexible_lift import (
        FLEXIBLE_PROFILES, FlexibleLiftError, flexible_lift,
    )

    records = compile_columns()
    registry = _independent_rank_one_registry()
    known = tuple(sorted(
        (column, registry[(column, entries)])
        for column, entries in member.terms
        if records[column].profile not in FLEXIBLE_PROFILES
        and (column, entries) in registry
    ))
    candidate_id = stable_digest(("plan16_absorption_member",
                                  member.member_id))
    support = tuple(sorted(column for column, _ in member.terms))
    known_indices = tuple(column for column, _ in known)
    request_sha256 = stable_digest({
        "candidate_id": candidate_id, "start_weight": 26,
        "support_indices": list(support),
        "known_indices": list(known_indices),
        "known_factors": [[list(factor) for factor in term.factors]
                          for _, term in known],
        "goal_pairs": [list(pair) for pair in member.goal_pairs],
        "expected_net_deficit": 3,
    })
    try:
        lift = flexible_lift(support, known_terms=dict(known))
    except FlexibleLiftError as exc:
        result = {
            "kind": "plan15_fixed_support_absorption",
            "candidate_id": candidate_id,
            "request_sha256": request_sha256,
            "status": "complete_fixed_core_negative", "reason": str(exc),
            "start_weight": 26, "final_weight": len(support),
            "net_deficit": 3, "rank23_presentation": False,
            "claim_scope": (
                "this exact core point, support word, and flexible pool"
            ),
        }
    else:
        result = {
            "kind": "plan15_fixed_support_absorption",
            "candidate_id": candidate_id,
            "request_sha256": request_sha256,
            "status": "exact_rational_closure", "start_weight": 26,
            "final_weight": len(lift.indices), "net_deficit": 3,
            "goal_pair_count": len(member.goal_pairs),
            "rank23_presentation": len(lift.indices) == 23,
            "equations_verified": lift.equations_verified,
            "lift_sha256": lift.lift_sha256,
            "unit_coefficients": lift.unit_coefficients,
            "claim_scope": "this reconstructed exact support word",
        }
    return str(result["status"]), stable_digest(result)


def _independent_quotient_refinement(
    members: Sequence[object], seed_keys: Mapping[str, object],
    ledger: Sequence[object],
) -> tuple[tuple[tuple[str, ...], ...], int, tuple[tuple[object, ...], ...]]:
    member_ids = tuple(sorted(member.member_id for member in members))
    current = _independent_partition(members, seed_keys)
    grouped: dict[str, list[object]] = defaultdict(list)
    for row in ledger:
        grouped[row.member_id].append(row)
    _require(set(grouped) == set(member_ids),
             "complete operation ledger omits a retained member")
    splits = []
    rounds = 0
    while True:
        rounds += 1
        class_by_member = {
            member_id: ordinal for ordinal, values in enumerate(current)
            for member_id in values
        }

        def observation(row: object) -> tuple[object, ...]:
            if row.result_member_id is not None:
                result: object = (
                    "retained_member_class",
                    class_by_member[row.result_member_id],
                )
            elif row.result_application_id is not None:
                result = ("external_application", row.result_application_id)
            else:
                result = None
            partner = (None if row.partner_member_id is None else
                       ("partner_member_class",
                        class_by_member[row.partner_member_id]))
            return (row.family, row.operation_id, row.guard, result, partner)

        observations = {
            member_id: tuple(observation(row)
                             for row in sorted(grouped[member_id]))
            for member_id in member_ids
        }
        keys = {member_id: (seed_keys[member_id], observations[member_id])
                for member_id in member_ids}
        refined = _independent_partition(members, keys)
        if refined == current:
            break
        refined_class = {member_id: values for values in refined
                         for member_id in values}
        for source in current:
            children = tuple(sorted({refined_class[value] for value in source}))
            if len(children) <= 1:
                continue
            left = children[0][0]
            right = children[1][0]
            differing = next(
                (pair for pair in zip(observations[left], observations[right])
                 if pair[0] != pair[1]),
                (("seed", "seed", "seed", None, None),
                 ("seed", "seed", "seed", None, None)),
            )
            splits.append((
                rounds, stable_digest(source),
                tuple(stable_digest(values) for values in children),
                left, right, str(differing[0][0]), str(differing[0][1]),
                str(differing[0][2]), str(differing[1][2]),
            ))
        current = refined
        _require(rounds <= len(member_ids),
                 "checker quotient refinement did not terminate")
    return current, rounds, tuple(splits)


def _independent_operation_groups(
    members: Sequence[object], registry_rows: Sequence[object],
    macro_rows: Sequence[object],
) -> Iterable[tuple[str, str, tuple[str, ...]]]:
    """Yield the producer-independent deterministic operation schedule.

    Each yielded row is one contiguous schedule group
    ``(member_id, family, operation_ids)``.  Keeping the groups small lets the
    checker authenticate a million-row capped prefix without materializing a
    second million-entry key table.
    """

    forward_productions: dict[TermKey, set[str]] = defaultdict(set)
    backward_productions: dict[TermKey, set[str]] = defaultdict(set)
    for production in registry_rows:
        for term in production.required_terms:
            forward_productions[term].add(production.production_id)
        for term in production.produced_terms:
            backward_productions[term].add(production.production_id)
    # Unary, obligation, and absorption rows are interleaved per member.
    for member in members:
        index = (forward_productions if member.direction == "forward"
                 else backward_productions)
        operations = tuple(sorted({
            production_id for term in member.terms
            for production_id in index.get(term, ())
            if production_id in member.allowed_production_ids
        }))
        implicit = "implicit_complement:" + stable_digest(
            _independent_seed_key(member)
        )
        yield member.member_id, "unary", operations + (implicit,)
        yield member.member_id, "obligation", ("all",)
        yield member.member_id, "absorption", ("typed",)

    # Build later-phase indices only if the consumer reaches those phases.
    # A capped unary prefix closes this generator before either allocation.
    forward_macros: dict[TermKey, set[str]] = defaultdict(set)
    backward_macros: dict[TermKey, set[str]] = defaultdict(set)
    macro_by_id = {row.item_id: row for row in macro_rows}
    for macro in macro_rows:
        for term in macro.required_terms:
            forward_macros[term].add(macro.item_id)
        for term in macro.produced_terms:
            backward_macros[term].add(macro.item_id)

    # Root-independent parallel macros form the next complete phase.
    for member in members:
        index = (forward_macros if member.direction == "forward"
                 else backward_macros)
        live = set(member.terms)
        operations = tuple(sorted({
            macro_id for term in member.terms
            for macro_id in index.get(term, ())
            if macro_id in member.allowed_macro_ids
            and ((set(macro_by_id[macro_id].required_terms) <= live)
                 if member.direction == "forward" else
                 (set(macro_by_id[macro_id].produced_terms) <= live))
        }))
        implicit = "implicit_complement:" + stable_digest(
            _independent_seed_key(member)
        )
        yield member.member_id, "parallel", operations + (implicit,)

    forward_members_by_term: dict[tuple[str, TermKey], set[str]] = defaultdict(set)
    backward_members_by_term: dict[tuple[str, TermKey], set[str]] = defaultdict(set)
    member_by_id = {row.member_id: row for row in members}
    for member in members:
        index = (forward_members_by_term if member.direction == "forward"
                 else backward_members_by_term)
        for term in member.terms:
            index[(member.cone_id, term)].add(member.member_id)

    # Exact forward/backward meets are posted from both endpoints.
    for member in members:
        if member.direction == "forward":
            live = set(member.terms)
            operations = tuple(sorted({
                partner_id for term in member.terms
                for partner_id in backward_members_by_term.get(
                    (member.cone_id, term), ()
                )
                if set(member_by_id[partner_id].terms) <= live
            }))
        else:
            candidate: set[str] | None = None
            for term in member.terms:
                values = forward_members_by_term.get(
                    (member.cone_id, term), set()
                )
                candidate = (set(values) if candidate is None
                             else candidate & values)
            operations = tuple(sorted(candidate or set()))
        if operations:
            yield member.member_id, "meet", operations

    # The non-containing complement is a distinct final phase in the
    # producer schedule, even though it has the same operation family.
    for member in members:
        implicit = "implicit_complement:" + stable_digest(
            _independent_seed_key(member)
        )
        yield member.member_id, "meet", (implicit,)


def _authenticate_operation_schedule(
    quotient: object, members: Sequence[object],
    registry_rows: Sequence[object], macro_rows: Sequence[object],
    ledger_by_member: Mapping[str, Sequence[object]],
) -> dict[str, object]:
    """Prove that the stored rows are exactly the dense schedule prefix."""

    # The producer serializes the ledger canonically rather than in execution
    # order.  Its dataclass ordering starts with this exact key, so duplicate
    # schedule addresses would be adjacent and are rejected without a large
    # auxiliary set.
    previous_address: tuple[str, str, str] | None = None
    for row in quotient.operation_ledger:
        key = (row.member_id, row.family, row.operation_id)
        _require(previous_address is None or previous_address < key,
                 "quotient operation schedule is noncanonical or repeats an address")
        previous_address = key

    remaining = len(quotient.operation_ledger)
    matched = 0
    first_unvisited = None
    schedule_hasher = hashlib.sha256()
    for member_id, family, operation_ids in _independent_operation_groups(
        members, registry_rows, macro_rows,
    ):
        take = min(remaining, len(operation_ids))
        expected_prefix = operation_ids[:take]
        expected_set = set(operation_ids)
        actual = tuple(sorted(
            row.operation_id for row in ledger_by_member.get(member_id, ())
            if row.family == family and row.operation_id in expected_set
        ))
        _require(
            actual == tuple(sorted(expected_prefix)),
            "quotient operation ledger is not a dense deterministic prefix",
        )
        for operation_id in expected_prefix:
            _stream_digest_row(
                schedule_hasher, [member_id, family, operation_id],
            )
        remaining -= take
        matched += len(actual)
        if first_unvisited is None and take < len(operation_ids):
            first_unvisited = (
                family, member_id, operation_ids[take],
                len(quotient.operation_ledger) - remaining,
            )
        # Once the stored dense prefix is exhausted and its inclusive next
        # schedule address is bound, later groups cannot affect either the
        # prefix digest or the frontier proof.  Continuing to enumerate them
        # would expand the entire unvisited suffix of a deliberately capped
        # schedule and is neither additional evidence nor required work.
        if remaining == 0 and first_unvisited is not None:
            break

    _require(remaining == 0,
             "quotient ledger extends past the declared operation schedule")
    _require(matched == len(quotient.operation_ledger),
             "quotient ledger contains a row outside the exact schedule")
    if quotient.frontier is None:
        _require(first_unvisited is None,
                 "uncapped quotient omitted a scheduled operation")
    else:
        _require(first_unvisited is not None,
                 "capped quotient has no inclusive first-unvisited row")
        expected_family, expected_member, expected_operation, checked = (
            first_unvisited
        )
        _require(
            (quotient.frontier.family, quotient.frontier.member_id,
             quotient.frontier.operation_id, quotient.frontier.checked)
            == (expected_family, expected_member, expected_operation,
                checked)
            and checked == len(quotient.operation_ledger),
            "quotient frontier is not the exact inclusive first-unvisited row",
        )
    return {
        "schedule_prefix_count": len(quotient.operation_ledger),
        "schedule_prefix_sha256": schedule_hasher.hexdigest(),
        "first_unvisited": (None if first_unvisited is None else {
            "family": first_unvisited[0],
            "member_id": first_unvisited[1],
            "operation_id": first_unvisited[2],
            "checked": first_unvisited[3],
        }),
    }


@lru_cache(maxsize=1)
def quotient_independent_report() -> dict[str, object]:
    """Replay the complete claimed retained-domain quotient refinement."""

    _require_apoly()
    quotient = compile_quotient()
    members = quotient.members
    member_ids = {row.member_id for row in members}
    _require(len(member_ids) == len(members),
             "quotient repeats a concrete member")
    seed_keys = {row.member_id: _independent_seed_key(row) for row in members}
    for member in members:
        _require(member.q_app_seed == seed_keys[member.member_id],
                 "independent Q_app observables disagree")
    seed_partition = _independent_partition(members, seed_keys)
    ledger_by_member: dict[str, list[object]] = defaultdict(list)
    for row in quotient.operation_ledger:
        _require(row.member_id in member_ids,
                 "quotient ledger names an absent member")
        ledger_by_member[row.member_id].append(row)
    _require(not any(row.family == "singleton_vacuous_all"
                     for row in quotient.operation_ledger),
             "singleton-vacuous operation authorization survived")
    if quotient.frontier is None:
        for member in members:
            rows = ledger_by_member[member.member_id]
            families = {row.family for row in rows}
            _require({"unary", "parallel", "meet", "obligation", "absorption"}
                     <= families,
                     "complete ledger lacks an operation family")
        current, rounds, split_rows = _independent_quotient_refinement(
            members, seed_keys, quotient.operation_ledger,
        )
        actual_splits = tuple((
            row.round_index, row.source_class_id, row.result_class_ids,
            row.left_member_id, row.right_member_id,
            row.distinguishing_family, row.distinguishing_operation_id,
            row.left_guard, row.right_guard,
        ) for row in quotient.split_ledger)
        _require(current == quotient.q_app_classes
                 and rounds == quotient.refinement_rounds
                 and split_rows == actual_splits,
                 "independent exact-result refinement/split ledger disagrees")
    else:
        rounds = 0
        _require(quotient.q_app_classes == seed_partition
                 and quotient.refinement_rounds == 0
                 and not quotient.split_ledger
                 and not quotient.complete_congruence,
                 "incomplete operation ledger authorized/refined a quotient")

    # Rebuild the complete declared operation domain from exact postings, then
    # replay every stored operation row.  Only factor expansion is sampled in
    # this checker; the retained-domain quotient ledger is checked in full.
    member_by_id = {row.member_id: row for row in members}
    registry_rows = compile_g15_registry().productions
    registry = {row.production_id: row for row in registry_rows}
    macro_rows = compile_abstract_parallel_chart().items
    macros = {row.item_id: row for row in macro_rows}
    complete_domain = quotient.frontier is None
    forward_productions: dict[TermKey, set[str]] = defaultdict(set)
    backward_productions: dict[TermKey, set[str]] = defaultdict(set)
    forward_macros: dict[TermKey, set[str]] = defaultdict(set)
    backward_macros: dict[TermKey, set[str]] = defaultdict(set)
    forward_members_by_term: dict[tuple[str, TermKey], set[str]] = defaultdict(set)
    backward_members_by_term: dict[tuple[str, TermKey], set[str]] = defaultdict(set)
    # Coverage of every member/phase is authoritative only for an uncapped
    # ledger.  In the capped case the schedule-prefix proof below binds the
    # exact visited domain, so global indices for wholly unvisited phases
    # would merely allocate an unauthorized suffix.
    if complete_domain:
        for production in registry_rows:
            for term in production.required_terms:
                forward_productions[term].add(production.production_id)
            for term in production.produced_terms:
                backward_productions[term].add(production.production_id)
        for macro in macro_rows:
            for term in macro.required_terms:
                forward_macros[term].add(macro.item_id)
            for term in macro.produced_terms:
                backward_macros[term].add(macro.item_id)
        for member in members:
            index = (forward_members_by_term if member.direction == "forward"
                     else backward_members_by_term)
            for term in member.terms:
                index[(member.cone_id, term)].add(member.member_id)
    obligation_atlas = compile_cone_atlas()
    obligations_by_id = {row.obligation_id: row
                         for row in obligation_atlas.unique_obligations}
    obligations_by_term: dict[TermKey, set[str]] = defaultdict(set)
    obligations_by_demand: dict[TermKey, set[str]] = defaultdict(set)
    for obligation in obligations_by_id.values():
        obligations_by_demand[obligation.demand_term].add(
            obligation.obligation_id
        )
        for term in obligation.required_terms:
            obligations_by_term[term].add(obligation.obligation_id)
    interfaces = {
        row.production_id: (
            frozenset(row.required_terms + row.produced_terms),
            row.has_junction,
        ) for row in registry_rows
    }
    retained_by_application = {}
    for member in members:
        key = (
            member.cone_id, member.state_id,
            _independent_application_key(member),
        )
        _require(key not in retained_by_application,
                 "quotient repeats a cone/application key")
        retained_by_application[key] = member
    schedule = _authenticate_operation_schedule(
        quotient, members, registry_rows, macro_rows, ledger_by_member,
    )
    replayed = 0
    for member in (() if not complete_domain else members):
        rows = ledger_by_member[member.member_id]
        explicit_unary = {row.operation_id for row in rows
                          if row.family == "unary"
                          and not row.operation_id.startswith(
                              "implicit_complement:"
                          )}
        production_index = (forward_productions
                            if member.direction == "forward"
                            else backward_productions)
        expected_unary = {
            production_id for term in member.terms
            for production_id in production_index.get(term, ())
            if production_id in member.allowed_production_ids
        }
        _require(explicit_unary == expected_unary,
                 "quotient unary posting coverage is incomplete")
        live = set(member.terms)
        macro_index = (forward_macros if member.direction == "forward"
                       else backward_macros)
        expected_parallel = {
            macro_id for term in member.terms
            for macro_id in macro_index.get(term, ())
            if macro_id in member.allowed_macro_ids
            and ((set(macros[macro_id].required_terms) <= live)
                 if member.direction == "forward" else
                 (set(macros[macro_id].produced_terms) <= live))
        }
        explicit_parallel = {row.operation_id for row in rows
                             if row.family == "parallel"
                             and not row.operation_id.startswith(
                                 "implicit_complement:")}
        _require(explicit_parallel == expected_parallel,
                 "quotient macro posting coverage is incomplete")
        if member.direction == "forward":
            expected_meet = {
                partner_id for term in member.terms
                for partner_id in backward_members_by_term.get(
                    (member.cone_id, term), ()
                )
                if set(member_by_id[partner_id].terms) <= live
            }
        else:
            candidate: set[str] | None = None
            for term in member.terms:
                values = forward_members_by_term.get(
                    (member.cone_id, term), set()
                )
                candidate = set(values) if candidate is None else candidate & values
            expected_meet = candidate or set()
        explicit_meet = {row.operation_id for row in rows
                         if row.family == "meet"
                         and not row.operation_id.startswith(
                             "implicit_complement:")}
        _require(explicit_meet == expected_meet,
                 "quotient meet posting coverage is incomplete")

    for row in quotient.operation_ledger:
        member = member_by_id[row.member_id]
        if row.operation_id.startswith("implicit_complement:"):
            expected_id = "implicit_complement:" + stable_digest(
                seed_keys[member.member_id]
            )
            expected_guard = (
                "required_exact_source_absent" if row.family == "unary"
                else "macro_interface_absent"
            )
            if row.family == "meet":
                expected_guard = "frontier_not_live"
            _require(row.operation_id == expected_id
                     and row.guard == expected_guard
                     and row.result_seed_digest is None
                     and row.result_application_id is None
                     and row.result_member_id is None
                     and row.partner_member_id is None,
                     "implicit operation complement is malformed")
            replayed += 1
            continue
        if row.family == "unary":
            if member.direction == "forward":
                result, guard = _independent_forward_apply(
                    member, registry[row.operation_id], interfaces=interfaces,
                )
            else:
                result, guard = _independent_backward_apply(
                    member, registry[row.operation_id], interfaces=interfaces,
                )
            expected_result = _independent_operation_result(
                result, member, row.operation_id, retained_by_application,
            )
        elif row.family == "parallel":
            result, guard = _independent_parallel_apply(
                member, macros[row.operation_id], interfaces=interfaces,
            )
            expected_result = _independent_operation_result(
                result, member, row.operation_id, retained_by_application,
            )
        elif row.family == "meet":
            partner = member_by_id[row.operation_id]
            forward, backward = ((member, partner)
                                 if member.direction == "forward" else
                                 (partner, member))
            guard, digest, application_id, result_member_id = (
                _independent_meet(
                    forward, backward, interfaces=interfaces,
                )
            )
            expected_result = (digest, application_id, result_member_id)
            _require(row.partner_member_id == partner.member_id,
                     "meet row lost its exact partner member")
        elif row.family == "obligation":
            live = set(member.terms)
            tested_demand = (member.demand_term
                             if member.demand_term is not None else
                             member.cone_demand_term)
            candidate_ids = {
                obligation_id for term in live
                for obligation_id in obligations_by_term.get(term, ())
            }
            if tested_demand is not None:
                candidate_ids.update(obligations_by_demand.get(
                    tested_demand, ()
                ))
            matches = []
            for obligation_id in sorted(candidate_ids):
                obligation = obligations_by_id[obligation_id]
                if obligation.cone_id != member.cone_id:
                    continue
                required = set(obligation.required_terms)
                if obligation.demand_term == tested_demand or required & live:
                    matches.append((obligation_id, required <= live))
            guard, digest = "tested", stable_digest(matches)
            expected_result = (digest, None, None)
        elif row.family == "absorption":
            guard, digest = _independent_absorption(member)
            expected_result = (digest, None, None)
        else:
            raise Plan16ApolyCheckError(
                f"unknown quotient operation family: {row.family}"
            )
        if row.family != "meet":
            _require(row.partner_member_id is None,
                     "non-meet operation acquired a partner member")
        _require(
            (guard, *expected_result) == (
                row.guard, row.result_seed_digest,
                row.result_application_id, row.result_member_id,
            ),
                 "quotient operation row does not replay")
        replayed += 1
    rows = {
        "kind": "plan16_apoly_quotient_control",
        "status": "passed",
        "member_count": len(members),
        "q_eq_class_count": len(quotient.q_eq_classes),
        "q_app_class_count": len(quotient.q_app_classes),
        "operation_signature_count": len(quotient.operation_ledger),
        "operation_schedule_prefix_count": schedule[
            "schedule_prefix_count"
        ],
        "operation_schedule_prefix_sha256": schedule[
            "schedule_prefix_sha256"
        ],
        "operation_first_unvisited": schedule["first_unvisited"],
        "refinement_rounds": rounds,
        "operation_replay_count": replayed,
        "operation_frontier_present": quotient.frontier is not None,
        "upstream_frontier_present": quotient.upstream_frontier is not None,
        "retained_domain_stable": quotient.frontier is None,
        "complete_compositional_congruence": (
            quotient.frontier is None and quotient.upstream_frontier is None
        ),
        "production_report_dictionary_imported": False,
    }
    rows["control_sha256"] = stable_digest(rows)
    return rows


def _nx_graph(graph: object, *, directed: bool) -> object:
    output = nx.DiGraph() if directed else nx.Graph()
    output.add_nodes_from(row.node_id for row in graph.nodes)
    output.add_edges_from(graph.directed_edges if directed
                          else graph.incidence_edges)
    return output


def _nx_cut_profile(graph: object, nodes: Iterable[str]) -> tuple[
    tuple[str, int], ...
]:
    node_by_id = graph.node_by_id
    profile = Counter({
        "state": 0, "factor": 0, "term_port": 0,
        "junction_port": 0, "resource_token": 0,
        "goal_token": 0, "gluing": 0,
    })
    for node in nodes:
        row = node_by_id[node]
        profile[row.kind] += 1
        if row.kind in {"term_port", "gluing"} and row.junction:
            profile["junction_port"] += 1
    return tuple(sorted(profile.items()))


def _nx_exact_vertex_cut(
    graph: object, *, directed: bool, cuttable_kind: str | None = None,
) -> tuple[int | None, tuple[str, ...], bool]:
    network = _nx_graph(graph, directed=directed)
    source, target = graph.root_terminal_id, graph.demand_terminal_id
    if source not in network or target not in network:
        return None, (), False
    if not nx.has_path(network, source, target):
        return 0, (), True
    split = nx.DiGraph()
    terminals = {source, target}
    node_by_id = graph.node_by_id
    finite_nodes = []
    for node in network.nodes:
        row = node_by_id[node]
        finite = cuttable_kind is None or (
            row.kind == cuttable_kind
            or (cuttable_kind == "junction_port"
                and row.kind in {"term_port", "gluing"}
                and row.junction)
        )
        if node not in terminals and finite:
            finite_nodes.append(node)
        split.add_edge((node, "in"), (node, "out"),
                       capacity=(1 if node in finite_nodes else 10 ** 12))
    for left, right in network.edges:
        split.add_edge((left, "out"), (right, "in"), capacity=10 ** 12)
        if not directed:
            split.add_edge((right, "out"), (left, "in"), capacity=10 ** 12)
    value, partition = nx.minimum_cut(
        split, (source, "out"), (target, "in"), capacity="capacity",
    )
    if value >= 10 ** 12:
        return None, (), False
    source_side, _ = partition
    cut = tuple(sorted(
        node for node in finite_nodes
        if (node, "in") in source_side and (node, "out") not in source_side
    ))
    pruned = network.copy()
    pruned.remove_nodes_from(cut)
    disconnects = not nx.has_path(pruned, source, target)
    return int(value), cut, disconnects


def _check_decomposition(graph: object, certificate: object) -> dict[str, bool]:
    """Recompute every decomposition property solely with NetworkX."""

    node_ids = {row.node_id for row in graph.nodes}
    bags = tuple(map(set, certificate.bags))
    edges = (graph.incidence_edges if certificate.graph_kind == "incidence"
             else graph.primal_edges)
    vertex_ok = set().union(*bags) == node_ids if bags else not node_ids
    edge_ok = all(any({left, right} <= bag for bag in bags)
                  for left, right in edges)
    scope_ok = (edge_ok if certificate.graph_kind == "incidence" else all(
        any(set(scope) <= bag for bag in bags)
        for _, scope in graph.factor_scopes
    ))
    tree = nx.Graph()
    tree.add_nodes_from(range(len(bags)))
    tree.add_edges_from(certificate.tree_edges)
    tree_ok = (
        (not bags and not certificate.tree_edges)
        or (len(tree) == len(bags) and nx.is_tree(tree))
    )
    running = tree_ok
    if running:
        for vertex in node_ids:
            containing = [index for index, bag in enumerate(bags)
                          if vertex in bag]
            if containing and not nx.is_connected(tree.subgraph(containing)):
                running = False
                break
    return {
        "vertex_coverage": vertex_ok,
        "edge_coverage": edge_ok,
        "factor_scope_coverage": scope_ok,
        "running_intersection": running,
        "valid": vertex_ok and edge_ok and scope_ok and running,
    }


def _nx_degeneracy_lower_bound(
    nodes: Iterable[str], edges: Iterable[tuple[str, str]],
) -> int:
    """Independent peeling lower bound used to audit every width row."""

    graph = nx.Graph()
    graph.add_nodes_from(nodes)
    graph.add_edges_from(edges)
    bound = 0
    while graph:
        node, degree = min(graph.degree, key=lambda row: (row[1], row[0]))
        bound = max(bound, int(degree))
        graph.remove_node(node)
    return bound


def _exact_treewidth_small(
    nodes: Sequence[str], edges: Sequence[tuple[str, str]],
) -> int:
    """Independent exhaustive elimination control for small exact claims."""

    labels = tuple(sorted(nodes))
    _require(len(labels) <= 14,
             "exact-width claim lacks an independently checkable lower proof")
    index = {node: ordinal for ordinal, node in enumerate(labels)}
    adjacency = [0] * len(labels)
    for left, right in edges:
        a, b = index[left], index[right]
        adjacency[a] |= 1 << b
        adjacency[b] |= 1 << a
    memo: dict[tuple[int, tuple[int, ...]], int] = {}

    def solve(active: int, graph: tuple[int, ...]) -> int:
        if not active:
            return 0
        key = (active, tuple(row & active for row in graph))
        old = memo.get(key)
        if old is not None:
            return old
        best = len(labels) - 1
        for node in range(len(labels)):
            if not active & (1 << node):
                continue
            neighbors = graph[node] & active & ~(1 << node)
            updated = list(graph)
            scan = neighbors
            while scan:
                bit = scan & -scan
                other = bit.bit_length() - 1
                scan ^= bit
                updated[other] = (
                    updated[other] | (neighbors & ~(1 << other))
                ) & ~(1 << node)
            updated[node] = 0
            value = max(neighbors.bit_count(), solve(
                active & ~(1 << node), tuple(updated),
            ))
            best = min(best, value)
        memo[key] = best
        return best

    return solve((1 << len(labels)) - 1, tuple(adjacency))


def _check_width_authority(
    graph: object, certificate: object, stored_lower: int,
) -> int:
    """Check exact/search authority and return the independent lower bound."""

    edges = (graph.incidence_edges if certificate.graph_kind == "incidence"
             else graph.primal_edges)
    nodes = tuple(row.node_id for row in graph.nodes)
    lower = _nx_degeneracy_lower_bound(nodes, edges)
    _require(lower <= certificate.width,
             "width lower bound exceeds constructive upper bound")
    _require(stored_lower == (certificate.width
                              if certificate.exact_width else lower),
             "stored width lower bound disagrees with independent peeling")
    frontier = certificate.search_frontier
    if certificate.exact_width:
        _require(frontier is None
                 and certificate.method == "exact_elimination_branch_and_bound",
                 "exact-width flag has incomplete search authority")
        if lower < certificate.width:
            _require(_exact_treewidth_small(nodes, edges) == certificate.width,
                     "independent exact treewidth disagrees")
    elif frontier is not None:
        _require(frontier.get("reason") in {
            "exact_width_search_node_cap",
            "exact_width_component_vertex_limit",
        }, "width search frontier has an unknown reason")
        frontier_lower = frontier.get("lower_bound")
        frontier_upper = frontier.get("upper_bound")
        _require(type(frontier_lower) is int
                 and type(frontier_upper) is int
                 and 0 <= frontier_lower <= frontier_upper
                 and frontier_upper <= certificate.width,
                 "width search frontier has inconsistent bounds")
        if frontier["reason"] == "exact_width_search_node_cap":
            _require(0 <= frontier.get("visited_search_nodes", -1)
                     <= frontier.get("maximum_search_nodes", -1)
                     and type(frontier.get("first_unvisited_prefix")) is list
                     and type(frontier.get("active_state_sha256")) is str,
                     "exact-width search cursor is malformed")
        else:
            _require(frontier.get("component_vertex_count", 0)
                     > frontier.get("maximum_component_vertices", 0),
                     "component-limit width frontier is malformed")
    return lower


def _independent_max_exposed_interface(
    graph: object, certificate: object | None,
) -> int:
    if certificate is None:
        return 0
    node_map = graph.node_by_id
    return max((len({
        node_map[node].term_key for node in bag
        if node_map[node].kind in {"term_port", "gluing"}
        and node_map[node].term_key is not None
    }) for bag in certificate.bags), default=0)


def _independent_max_exposed_junction_interface(
    graph: object, certificate: object | None,
) -> int:
    """Independently count distinct exact junction TermKeys per bag."""

    if certificate is None:
        return 0
    node_map = graph.node_by_id
    return max((len({
        node_map[node].term_key for node in bag
        if node_map[node].kind in {"term_port", "gluing"}
        and node_map[node].junction
        and node_map[node].term_key is not None
    }) for bag in certificate.bags), default=0)


def _independent_projection(
    graph: object, certificate: object, quotient: object,
) -> tuple[int, int, int, int]:
    """Rebuild the producer's cone-local diagnostic bag projection."""

    node_map = graph.node_by_id
    projections = []
    values: set[str] = set()
    for member in quotient.members:
        if member.cone_id != graph.cone_id:
            continue
        exposed_columns = {column for column, _ in member.terms}
        terms = frozenset(stable_digest(_term_data(term))
                          for term in member.terms)
        goals = frozenset(stable_digest(("goal", goal))
                          for pair in member.goal_pairs for goal in pair)
        resources = frozenset(stable_digest((
            "live_exposed" if column in exposed_columns
            else "historical_frozen", column,
        )) for column in member.resource_columns)
        projections.append((quotient.member_class[member.member_id],
                            terms, goals, resources))
        values.update(terms | goals | resources)
    counts = []
    for bag in certificate.bags:
        term_values = frozenset(
            node_map[node].value_digest for node in bag
            if node_map[node].kind in {"term_port", "gluing"}
            and node_map[node].value_digest
        )
        goal_values = frozenset(
            node_map[node].value_digest for node in bag
            if node_map[node].kind == "goal_token"
            and node_map[node].value_digest
        )
        resource_values = frozenset(
            node_map[node].value_digest for node in bag
            if node_map[node].kind == "resource_token"
            and node_map[node].value_digest
        )
        rows = {
            (class_id, tuple(sorted(terms & term_values)),
             tuple(sorted(goals & goal_values)),
             tuple(sorted(resources & resource_values)))
            for class_id, terms, goals, resources in projections
        }
        counts.append(max(1, len(rows)))
    return (max(counts, default=0), sum(counts),
            sum(value * value for value in counts), len(values))


def _independent_factor_witness_digest(production: object) -> str:
    witness = production.grammar_production
    return stable_digest({
        "schema": "plan16_endpoint_factor_witness_v1",
        "production_id": production.production_id,
        "terms": [{
            "presentation_sign": term.presentation_sign,
            "column_index": term.column_index,
            "factors": [list(factor) for factor in term.factors],
            "unsigned_entries": [list(row) for row in term.unsigned_entries],
        } for term in witness.terms],
    })


def _check_context_occurrence_semantics(
    graph: object, transitions: Mapping[str, object],
    states: Mapping[str, object], productions: Mapping[str, object],
) -> bool:
    """Replay exact operation ports/resource roles from raw witnesses."""

    factors = [row for row in graph.nodes if row.kind == "factor"]
    nodes_by_state_id: dict[str, list[object]] = defaultdict(list)
    nodes_by_transition_id: dict[str, list[object]] = defaultdict(list)
    state_nodes = []
    for row in graph.nodes:
        if row.state_id:
            nodes_by_state_id[row.state_id].append(row)
        if row.transition_id:
            nodes_by_transition_id[row.transition_id].append(row)
        if row.kind == "state":
            state_nodes.append(row)
    node_by_id = graph.node_by_id
    incidence = {tuple(sorted(edge)) for edge in graph.incidence_edges}
    directed = set(graph.directed_edges)
    for state_node in state_nodes:
        _require(state_node.state_id in states,
                 "context state occurrence names an absent exact state")
        state = states[state_node.state_id]
        scoped = [row for row in nodes_by_state_id[state_node.state_id]
                  if row.kind != "state"]
        live_terms = tuple(sorted(
            row.term_key for row in scoped
            if row.kind == "term_port" and row.role == "live_endpoint"
        ))
        _require(live_terms == tuple(state.terms),
                 "retained state bundle lost or invented a live term port")
        expected_goals = Counter(
            stable_digest(("goal", goal))
            for pair in state.goal_pairs for goal in pair
        )
        actual_goals = Counter(
            row.value_digest for row in scoped if row.kind == "goal_token"
        )
        _require(actual_goals == expected_goals,
                 "retained state bundle lost or invented a goal token")
        endpoint_columns = {column for column, _ in state.terms}
        expected_resources = {
            ("live_exposed" if column in endpoint_columns
             else "historical_frozen", column)
            for column in state.resource_columns
        }
        actual_resources = {
            (row.role, row.resource_column) for row in scoped
            if row.kind == "resource_token" and not row.transition_id
        }
        _require(actual_resources == expected_resources,
                 "retained state bundle lost or invented a resource token")
        for occurrence in scoped:
            if occurrence.kind in {"term_port", "goal_token",
                                   "resource_token"}:
                _require(tuple(sorted((state_node.node_id,
                                       occurrence.node_id))) in incidence,
                         "state occurrence token lacks its incidence edge")
        root_edge = (graph.root_terminal_id, state_node.node_id)
        demand_edge = (state_node.node_id, graph.demand_terminal_id)
        _require((root_edge in directed) == (
            state.direction == "forward" and state.depth == 0
        ), "state root-superterminal incidence disagrees")
        _require((demand_edge in directed) == (
            graph.demand_term in state.terms
        ), "state demand-superterminal incidence disagrees")
    graph_state_ids = {row.state_id for row in state_nodes}
    factor_transition_ids = {row.transition_id for row in factors}
    expected_transition_ids = {
        transition.transition_id for transition in transitions.values()
        if transition.cone_id == graph.cone_id
        and transition.result_state_id is not None
        and transition.source_state_id in graph_state_ids
        and transition.result_state_id in graph_state_ids
    }
    if graph.complete:
        _require(factor_transition_ids == expected_transition_ids,
                 "complete context graph lost or invented an application")
    else:
        _require(factor_transition_ids <= expected_transition_ids,
                 "incomplete context graph invented an application")
    factor_witness_digests: dict[str, str] = {}
    for factor in factors:
        transition = transitions[factor.transition_id]
        production = productions[transition.production_id]
        source = states[transition.source_state_id]
        result = states[transition.result_state_id]
        witness_digest = factor_witness_digests.get(production.production_id)
        if witness_digest is None:
            witness_digest = _independent_factor_witness_digest(production)
            factor_witness_digests[production.production_id] = witness_digest
        _require(factor.production_id == production.production_id
                 and factor.value_digest == stable_digest((
                     production.production_id,
                     witness_digest,
                 )), "factor node does not bind its literal witness")
        nodes = nodes_by_transition_id[transition.transition_id]
        required_ports = tuple(sorted(
            row.term_key for row in nodes
            if row.kind == "term_port" and row.role == "required"
        ))
        produced_ports = tuple(sorted(
            row.term_key for row in nodes
            if row.kind == "term_port" and row.role == "produced"
        ))
        retained_ports = tuple(sorted(
            row.term_key for row in nodes
            if row.kind == "gluing" and row.role == "retained_live"
        ))
        _require(required_ports == production.required_terms
                 and produced_ports == production.produced_terms
                 and retained_ports == tuple(sorted(
                     set(source.terms) & set(result.terms)
                 )), "operation term ports do not bind exact application")
        resource_roles: dict[str, set[int]] = defaultdict(set)
        for node in nodes:
            if node.kind == "resource_token":
                _require(node.resource_column is not None,
                         "resource occurrence lacks a literal column")
                resource_roles[node.role].add(node.resource_column)
        required_columns = {column for column, _ in production.required_terms}
        produced_columns = {column for column, _ in production.produced_terms}
        retained_columns = {
            column for column, _ in set(source.terms) & set(result.terms)
        }
        expected_roles = {
            "historical_frozen": set(source.resource_columns)
                                 - required_columns,
            "required": required_columns,
            "produced": produced_columns,
            "legally_shared": required_columns & set(source.resource_columns),
            "retained_live": retained_columns,
        }
        _require({role: set(resource_roles.get(role, ()))
                  for role in expected_roles} == expected_roles,
                 "operation resource roles do not replay")
    return True


def _independent_root_provenance_frontier(
    graph: object, candidate_state_ids: Iterable[str],
    transitions: Mapping[str, object], states: Mapping[str, object],
    productions: Mapping[str, object],
    literal_root_terms: tuple[TermKey, ...] | None = None,
) -> dict[str, object] | None:
    """Derive missing H_ctx construction provenance from literal rows.

    This reconstruction intentionally does not consume ``graph.complete`` or
    the producer's frontier.  It repeats selection from the candidate states
    and exact in-cone transition records, then computes their forward closure
    from the literal signed coordinate root.  A disconnected producer cycle
    remains missing even though every member has an incoming occurrence.
    """

    if literal_root_terms is None:
        literal_root_terms = compile_grammar().root_terms
    available = {
        state_id for state_id in candidate_state_ids if state_id in states
    }
    cone_transitions = tuple(
        row for row in transitions.values()
        if row.cone_id == graph.cone_id
    )
    selected = {
        row.source_state_id for row in cone_transitions
    } | {
        row.result_state_id for row in cone_transitions
        if row.result_state_id is not None
    }
    selected.update(
        state_id for state_id in available
        if states[state_id].direction == "forward"
        and states[state_id].depth == 0
    )
    selected.update(
        state_id for state_id in available
        if graph.demand_term in states[state_id].terms
    )
    if not selected:
        selected = {
            state_id for state_id in available
            if states[state_id].direction == "forward"
            and (states[state_id].depth == 0
                 or graph.demand_term in states[state_id].terms)
        }
    selected &= available
    roots = {
        state_id for state_id in selected
        if _independent_is_literal_coordinate_root(
            states[state_id], literal_root_terms,
        )
    }
    successors: dict[str, set[str]] = defaultdict(set)
    for row in cone_transitions:
        if (getattr(row, "reason", None) != "applied"
                or row.source_state_id not in selected
                or row.result_state_id not in selected
                or row.production_id not in productions):
            continue
        if _independent_transition_replays_exact_endpoint(
            states[row.source_state_id], states[row.result_state_id],
            productions[row.production_id], literal_root_terms,
        ):
            successors[row.source_state_id].add(row.result_state_id)
    root_reachable = set(roots)
    agenda = list(sorted(roots, reverse=True))
    while agenda:
        source_id = agenda.pop()
        for result_id in sorted(successors.get(source_id, ())):
            if result_id not in root_reachable:
                root_reachable.add(result_id)
                agenda.append(result_id)
    missing = tuple(sorted(selected - root_reachable))
    if not missing:
        return None
    return {
        "reason": "missing_root_construction_provenance",
        "missing_state_ids": list(missing),
        "missing_state_count": len(missing),
        "missing_state_set_sha256": stable_digest(list(missing)),
        "first_missing_state_id": missing[0],
        "cursor_convention": "inclusive_first_missing_state",
    }


def _independent_is_literal_coordinate_root(
    state: object, literal_root_terms: tuple[TermKey, ...],
) -> bool:
    return (
        state.direction == "forward"
        and state.depth == 0
        and tuple(state.terms) == literal_root_terms
        and tuple(getattr(state, "boundary_entries", ())) == ()
        and tuple(getattr(state, "goal_pairs", ())) == ()
        and tuple(getattr(state, "resource_columns", ())) == ()
        and getattr(state, "demand_term", None) is None
        and getattr(state, "junction_component_count", 0) == 0
        and tuple(getattr(state, "derivation_contexts", ((),))) == ((),)
    )


def _independent_transition_replays_exact_endpoint(
    source: object, result: object, production: object,
    literal_root_terms: tuple[TermKey, ...],
) -> bool:
    witness = getattr(production, "grammar_production", production)
    required = set(witness.required_terms)
    produced = set(witness.produced_terms)
    source_terms = set(source.terms)
    if (source.direction != "forward" or result.direction != "forward"
            or not required <= source_terms
            or any(column in set(fixed_anchor().indices)
                   for column, _ in required)):
        return False
    expected_terms = tuple(sorted((source_terms - required) | produced))
    if expected_terms != tuple(result.terms):
        return False
    if (_difference(source.terms, literal_root_terms)
            != tuple(source.boundary_entries)
            or _difference(result.terms, literal_root_terms)
            != tuple(result.boundary_entries)
            or _difference(witness.produced_terms, witness.required_terms)
            != tuple(witness.boundary_entries)
            or _sparse_sum(source.boundary_entries, witness.boundary_entries)
            != tuple(result.boundary_entries)):
        return False
    expected_pairs = tuple(source.goal_pairs)
    if witness.goal_pair is not None:
        if set(witness.goal_pair) & {
            goal for pair in expected_pairs for goal in pair
        }:
            return False
        expected_pairs = tuple(sorted(expected_pairs + (witness.goal_pair,)))
    columns = {
        column for column, _ in (
            witness.required_terms + witness.produced_terms
        )
    }
    eligible_contexts = tuple(
        context for context in source.derivation_contexts
        if len(context) < MAX_DERIVATION_DEPTH
    )
    expected_contexts = {
        context + (witness.production_id,) for context in eligible_contexts
    }
    return (
        bool(expected_contexts)
        and expected_contexts <= set(result.derivation_contexts)
        and tuple(result.goal_pairs) == expected_pairs
        and tuple(result.resource_columns) == tuple(sorted(
            set(source.resource_columns) | columns
        ))
    )


def _check_context_root_provenance(
    graph: object, candidate_state_ids: Iterable[str],
    transitions: Mapping[str, object], states: Mapping[str, object],
    productions: Mapping[str, object],
    literal_root_terms: tuple[TermKey, ...] | None = None,
) -> int:
    expected = _independent_root_provenance_frontier(
        graph, candidate_state_ids, transitions, states, productions,
        literal_root_terms,
    )
    _require(
        graph.root_provenance_frontier == expected,
        "context root-provenance frontier disagrees with literal transitions",
    )
    if expected is not None:
        _require(not graph.complete,
                 "missing root provenance left a context graph complete")
    return 0 if expected is None else int(expected["missing_state_count"])


def _independent_compact_width_frontier(
    row: Mapping[str, object],
) -> dict[str, object]:
    """Rebuild the default compact serialization from the full witness."""

    output = dict(row)
    if row.get("reason") != "missing_root_construction_provenance":
        return output
    missing = tuple(row.get("missing_state_ids", ()))
    _require(
        bool(missing) and missing == tuple(sorted(set(missing)))
        and row.get("missing_state_count") == len(missing)
        and row.get("missing_state_set_sha256") == stable_digest(list(missing))
        and row.get("first_missing_state_id") == missing[0]
        and row.get("cursor_convention") == "inclusive_first_missing_state",
        "full root-provenance witness/cursor is malformed",
    )
    output.pop("missing_state_ids", None)
    return output


@lru_cache(maxsize=1)
def width_independent_report() -> dict[str, object]:
    """Rebuild occurrence connectivity, cuts, and decomposition validity."""

    _require_apoly()
    atlas = compile_width_atlas()
    _require(len(atlas.context_graphs) == len(atlas.records),
             "width records are not one-to-one with context graphs")
    quotient = compile_quotient()
    production_by_id = compile_g15_registry().by_id
    cone_atlas = compile_cone_atlas()
    transition_by_id = cone_atlas.transition_by_id
    cone_state_by_id = cone_atlas.state_by_id
    transitions_by_cone: dict[str, dict[str, object]] = defaultdict(dict)
    for transition_id, transition in transition_by_id.items():
        transitions_by_cone[transition.cone_id][transition_id] = transition
    cone_by_id = {row.cone_id: row for row in cone_atlas.cones}
    endpoint_arc_count = 0
    factor_witness_digests: dict[str, str] = {}
    for endpoint in atlas.endpoint_graphs:
        source_cone = cone_by_id[endpoint.cone_id]
        _require(endpoint.active == source_cone.active
                 and endpoint.complete == (
                     endpoint.active and source_cone.complete
                     and not endpoint.missing_production_ids
                 ), "endpoint activity/completeness disagrees")
        endpoint_frontiers = [
            row for row in atlas.frontiers
            if row.get("cone_id") == endpoint.cone_id
            and row.get("reason") == "endpoint_cone_frontier"
        ]
        _require(endpoint.active or not endpoint_frontiers,
                 "inactive endpoint was mislabeled as a frontier")
        for arc in endpoint.hyperarcs:
            production = production_by_id[arc.production_id]
            witness_digest = factor_witness_digests.get(
                production.production_id
            )
            if witness_digest is None:
                witness_digest = _independent_factor_witness_digest(production)
                factor_witness_digests[production.production_id] = witness_digest
            _require(
                arc.cone_id == endpoint.cone_id
                and arc.required_terms == production.required_terms
                and arc.produced_terms == production.produced_terms
                and arc.boundary_entries == _difference(
                    production.produced_terms, production.required_terms,
                )
                and arc.source_cost == len(production.required_terms)
                and arc.target_cost == len(production.produced_terms)
                and arc.deficit == (arc.source_cost - arc.target_cost)
                and arc.goal_pair == production.goal_pair
                and arc.resource_columns == production.resource_columns
                and arc.provenance_ids == production.provenance_ids
                and arc.factor_witness_sha256 == witness_digest
                and arc.orientation == "required_to_produced",
                "endpoint hyperarc lost exact production witness data",
            )
            endpoint_arc_count += 1
    record_by_cone = {row.cone_id: row for row in atlas.records}
    cut_checked = cut_deferred = decomposition_count = 0
    factor_scope_count = 0
    missing_root_provenance_count = 0
    missing_root_provenance_graph_count = 0
    literal_root_terms = compile_grammar().root_terms
    for graph in atlas.context_graphs:
        record = record_by_cone[graph.cone_id]
        cone = cone_by_id[graph.cone_id]
        cone_transitions = transitions_by_cone.get(graph.cone_id, {})
        missing_count = _check_context_root_provenance(
            graph, cone.state_ids, cone_transitions,
            cone_state_by_id, production_by_id,
            literal_root_terms,
        )
        missing_root_provenance_count += missing_count
        missing_root_provenance_graph_count += missing_count > 0
        if missing_count:
            expected_frontier = {
                "cone_id": graph.cone_id,
                "stage": "context_root_provenance",
                **graph.root_provenance_frontier,
            }
            _require(expected_frontier in atlas.frontiers,
                     "root-provenance frontier was not propagated")
        # A structural cap may omit later whole occurrences, but every
        # retained state/factor bundle remains independently replayable.
        _require(_check_context_occurrence_semantics(
            graph, cone_transitions, cone_state_by_id,
            production_by_id,
        ), "retained context occurrence semantics failed")
        network = _nx_graph(graph, directed=False)
        components = nx.number_connected_components(network)
        articulation = tuple(sorted(nx.articulation_points(network)))
        blocks = (sum(1 for _ in nx.biconnected_components(network))
                  + sum(network.degree(node) == 0 for node in network))
        _require(
            components == record.connected_component_count
            and articulation == record.articulation_nodes
            and blocks == record.biconnected_component_count,
            "NetworkX connectivity structure disagrees",
        )
        factor_scope_count += len(graph.factor_scopes)
        cut_rows = ((record.directed_cut, True, None),
                    (record.undirected_cut, False, None))
        kinds = (
            "state", "factor", "term_port", "junction_port",
            "resource_token", "goal_token", "gluing",
        )
        cut_rows += tuple((row, True, kind)
                          for row, kind in zip(record.restricted_cuts, kinds))
        for claimed, directed, kind in cut_rows:
            if claimed.authority in {
                "unavailable_inactive_endpoint_cone",
                "unavailable_typed_nodes_not_on_directed_transition_spine",
            }:
                _require(claimed.value is None and not claimed.cut_nodes
                         and not claimed.typed_profile
                         and claimed.disconnects is False,
                         "unavailable cut acquired a witness or value")
                cut_deferred += 1
                continue
            if claimed.authority == "unavailable_missing_superterminal":
                node_ids = {row.node_id for row in graph.nodes}
                _require((graph.root_terminal_id not in node_ids
                          or graph.demand_terminal_id not in node_ids)
                         and claimed.value is None
                         and not claimed.cut_nodes
                         and not claimed.typed_profile
                         and claimed.disconnects is False,
                         "unavailable cut does not match absent terminal")
                cut_deferred += 1
                continue
            exact_claim = claimed.authority.startswith("exact_")
            _require(graph.complete or not exact_claim,
                     "incomplete occurrence graph retained exact cut authority")
            _require(not exact_claim
                     or len(graph.nodes) <= NETWORKX_EXACT_CUT_VERTEX_LIMIT,
                     "producer made an unchecked large-graph exact cut claim")
            if exact_claim:
                value, cut, disconnects = _nx_exact_vertex_cut(
                    graph, directed=directed, cuttable_kind=kind,
                )
                _require(
                    value == claimed.value and disconnects == claimed.disconnects,
                    "NetworkX exact root-demand cut disagrees",
                )
                if value is not None:
                    claimed_network = _nx_graph(graph, directed=directed)
                    claimed_network.remove_nodes_from(claimed.cut_nodes)
                    claimed_disconnects = not nx.has_path(
                        claimed_network, graph.root_terminal_id,
                        graph.demand_terminal_id,
                    )
                    _require(
                        len(cut) == value
                        and len(claimed.cut_nodes) == value
                        and claimed_disconnects
                        and ((value == 0 and not claimed.typed_profile)
                             or (value > 0
                                 and _nx_cut_profile(
                                     graph, claimed.cut_nodes
                                 ) == claimed.typed_profile)),
                        "NetworkX cut witness/profile disagrees",
                    )
                cut_checked += 1
            else:
                network_row = _nx_graph(graph, directed=directed)
                network_row.remove_nodes_from(claimed.cut_nodes)
                disconnected = (
                    graph.root_terminal_id not in network_row
                    or graph.demand_terminal_id not in network_row
                    or not nx.has_path(network_row, graph.root_terminal_id,
                                       graph.demand_terminal_id)
                )
                _require(claimed.disconnects == disconnected
                         and (claimed.value is None
                              or claimed.value == len(claimed.cut_nodes))
                         and ((not claimed.cut_nodes
                               and not claimed.typed_profile)
                              or _nx_cut_profile(
                                  graph, claimed.cut_nodes
                              ) == claimed.typed_profile),
                         "constructive cut witness/profile does not replay")
                cut_deferred += 1
        for certificate in (record.incidence_upper, record.primal_upper):
            if certificate is None:
                continue
            checks = _check_decomposition(graph, certificate)
            _require(
                checks["vertex_coverage"] == certificate.vertex_coverage
                and checks["edge_coverage"] == certificate.edge_coverage
                and checks["factor_scope_coverage"]
                == certificate.factor_scope_coverage
                and checks["running_intersection"]
                == certificate.running_intersection
                and checks["valid"] == certificate.valid
                and certificate.width
                == max((len(bag) - 1 for bag in certificate.bags), default=0),
                "NetworkX decomposition replay disagrees",
            )
            stored_lower = (record.incidence_lower_bound
                            if certificate.graph_kind == "incidence" else
                            record.primal_lower_bound)
            _require(stored_lower is not None,
                     "width certificate lacks a lower-bound row")
            _check_width_authority(graph, certificate, stored_lower)
            decomposition_count += 1
        if not graph.complete:
            _require(
                record.incidence_upper is None
                and record.primal_upper is None
                and record.incidence_lower_bound is None
                and record.primal_lower_bound is None
                and record.max_bag_signature_count is None
                and record.projected_total_rows is None
                and record.projected_joins is None
                and record.distinct_interface_value_count is None
                and record.projection_executed is False
                and record.parser_license is False,
                "incomplete occurrence graph retained width/projection authority",
            )
        max_interface = _independent_max_exposed_interface(
            graph, record.primal_upper,
        )
        max_junction_interface = (
            _independent_max_exposed_junction_interface(
                graph, record.primal_upper,
            )
        )
        _require(max_interface == record.max_exposed_interface,
                 "distinct exact-term interface population disagrees")
        _require(
            max_junction_interface == record.max_exposed_junction_interface,
            "distinct exact-junction interface population disagrees",
        )
        preliminary = (
            graph.active and graph.complete
            and quotient.complete_congruence
            and record.primal_upper is not None
            and record.primal_upper.valid
            and record.primal_upper.width <= CHECK_PARSER_MAX_WIDTH
            and max_junction_interface <= 4
        )
        if not graph.active:
            expected_reason = "inactive_endpoint_unreachable"
        elif not graph.complete:
            expected_reason = "incomplete_occurrence_graph"
        elif not quotient.complete_congruence:
            expected_reason = "quotient_not_complete_compositional_congruence"
        elif record.primal_upper is None or not record.primal_upper.valid:
            expected_reason = "no_valid_primal_decomposition"
        elif record.primal_upper.width > CHECK_PARSER_MAX_WIDTH:
            expected_reason = "primal_width_gate"
        elif max_junction_interface > 4:
            expected_reason = "exposed_junction_interface_gate"
        elif (record.max_bag_signature_count is not None and (
            record.max_bag_signature_count > CHECK_PARSER_MAX_BAG_SIGNATURES
            or record.projected_total_rows is None
            or record.projected_total_rows > CHECK_PARSER_MAX_TOTAL_ROWS
            or record.projected_joins is None
            or record.projected_joins > CHECK_PARSER_MAX_PROJECTED_JOINS
        )):
            expected_reason = "signature_or_projected_work_gate"
        else:
            expected_reason = "nice_tree_projection_replay_not_executed"
        _require(record.license_reason == expected_reason
                 and record.parser_license is False
                 and record.projection_executed is False,
                 "parser license gates/reason do not independently replay")
        expected_projection_reason = (
            "nice_tree_introduce_forget_join_projection_not_executed"
            if preliminary else
            f"projection_not_attempted:{expected_reason}"
        )
        _require(record.projection_reason == expected_projection_reason,
                 "parser projection disposition does not replay")
        if preliminary:
            _require(any(
                row.get("cone_id") == graph.cone_id
                and row.get("reason")
                == "nice_tree_projection_replay_not_executed"
                for row in atlas.frontiers
            ), "eligible cone lacks an explicit projection frontier")
        if record.max_bag_signature_count is not None:
            _require(record.primal_upper is not None,
                     "projection counts lack a primal decomposition")
            projection = _independent_projection(
                graph, record.primal_upper, quotient,
            )
            _require(projection == (
                record.max_bag_signature_count,
                record.projected_total_rows, record.projected_joins,
                record.distinct_interface_value_count,
            ), "cone-local signature projection disagrees")
    summary = atlas.to_data(include_graphs=False)
    expected_primal_upper = dict(sorted(Counter(
        row.primal_upper.width for row in atlas.records
        if row.primal_upper is not None
    ).items()))
    expected_incidence_upper = dict(sorted(Counter(
        row.incidence_upper.width for row in atlas.records
        if row.incidence_upper is not None
    ).items()))
    expected_primal_lower = dict(sorted(Counter(
        row.primal_lower_bound for row in atlas.records
        if row.primal_lower_bound is not None
    ).items()))
    expected_incidence_lower = dict(sorted(Counter(
        row.incidence_lower_bound for row in atlas.records
        if row.incidence_lower_bound is not None
    ).items()))
    measured_interface_rows = tuple(
        row for row in atlas.records
        if row.primal_upper is not None and row.primal_upper.valid
    )
    expected_all_term_interface = dict(sorted(Counter(
        row.max_exposed_interface for row in measured_interface_rows
    ).items()))
    expected_junction_term_interface = dict(sorted(Counter(
        row.max_exposed_junction_interface for row in measured_interface_rows
    ).items()))
    expected_compact_frontiers = [
        _independent_compact_width_frontier(row) for row in atlas.frontiers
    ]
    _require(
        summary["primal_width_upper_histogram"] == expected_primal_upper
        and summary["incidence_width_upper_histogram"]
        == expected_incidence_upper
        and summary["primal_degeneracy_lower_histogram"]
        == expected_primal_lower
        and summary["incidence_degeneracy_lower_histogram"]
        == expected_incidence_lower
        and summary["exact_term_bag_interface_histogram"]
        == expected_all_term_interface
        and summary["exact_junction_term_bag_interface_histogram"]
        == expected_junction_term_interface
        and summary["bag_interface_measured_record_count"]
        == len(measured_interface_rows)
        and summary["bag_interface_unmeasured_record_count"]
        == len(atlas.records) - len(measured_interface_rows),
        "aggregate width histograms disagree with independently checked rows",
    )
    _require(
        summary["frontiers"] == expected_compact_frontiers
        and summary["frontier"] == (
            None if not expected_compact_frontiers
            else expected_compact_frontiers[0]
        )
        and summary["frontier_count"] == len(atlas.frontiers)
        and all("missing_state_ids" not in row
                for row in summary["frontiers"])
        and summary["frontier_serialization"]
        == "compact_default_full_exact_witnesses_retained_in_context_graphs",
        "default width frontier serialization is not independently compact",
    )
    total_vertices = sum(len(row.nodes) for row in atlas.context_graphs)
    total_edges = sum(len(row.incidence_edges)
                      for row in atlas.context_graphs)
    _require(total_vertices <= CHECK_MAX_CONTEXT_GRAPH_VERTICES
             and total_edges <= CHECK_MAX_CONTEXT_GRAPH_EDGES,
             "context graphs exceed the frozen cumulative campaign caps")
    rows = {
        "kind": "plan16_apoly_occurrence_width_control",
        "status": "passed",
        "context_graph_count": len(atlas.context_graphs),
        "context_vertex_count": total_vertices,
        "context_edge_count": total_edges,
        "factor_scope_count": factor_scope_count,
        "missing_root_provenance_graph_count": (
            missing_root_provenance_graph_count
        ),
        "missing_root_provenance_state_count": (
            missing_root_provenance_count
        ),
        "endpoint_hyperarc_check_count": endpoint_arc_count,
        "networkx_exact_cut_check_count": cut_checked,
        "large_graph_cut_deferral_count": cut_deferred,
        "decomposition_check_count": decomposition_count,
        "width_frontier_present": bool(atlas.frontiers),
        "width_frontier_count": len(atlas.frontiers),
        "parser_license_count": sum(row.parser_license
                                    for row in atlas.records),
        "production_report_dictionary_imported": False,
    }
    rows["control_sha256"] = stable_digest(rows)
    return rows


@lru_cache(maxsize=1)
def apoly_report() -> dict[str, object]:
    """Run every independent control between read-only state snapshots."""

    _require_apoly()
    before = environment_snapshot()
    registry_resume = registry_resume_independent_report()
    obligations_cones = obligations_cones_independent_report()
    quotient = quotient_independent_report()
    width = width_independent_report()
    after = environment_snapshot()
    comparison = compare_environment_snapshots(before, after)
    _require(comparison["apoly_environment_unchanged"],
             "shared apoly package inventory changed during the check")
    rows = {
        "kind": "plan16_apoly_independent_report",
        "status": "passed",
        "environment": "apoly_read_only",
        "registry_resume": registry_resume,
        "obligations_cones": obligations_cones,
        "quotient": quotient,
        "width": width,
        "environment_before": before,
        "environment_after": after,
        "environment_comparison": comparison,
        "neighbor_repository_writes": False,
        "environment_install_or_upgrade_performed": False,
        "producer_report_dictionaries_imported": False,
    }
    rows["report_sha256"] = stable_digest(rows)
    return rows


if __name__ == "__main__":
    import json as _json
    print(_json.dumps(apoly_report(), sort_keys=True, indent=2))


__all__ = [
    "NETWORKX_EXACT_CUT_VERTEX_LIMIT", "Plan16ApolyCheckError",
    "REGISTRY_FACTOR_SAMPLE", "TRANSITION_REPLAY_SAMPLE", "apoly_report", "nx",
    "_check_context_root_provenance",
    "_independent_compact_width_frontier",
    "_independent_max_exposed_junction_interface",
    "_independent_root_provenance_frontier",
    "obligations_cones_independent_report", "quotient_independent_report",
    "registry_resume_independent_report", "sp", "width_independent_report",
]
