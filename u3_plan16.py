#!/usr/bin/env python3
"""Deterministic coordinator for Plan 16's exact interface campaign.

``status`` is producer-free.  ``report`` and ``check`` run the frozen finite
campaign and choose one next scope from live evidence; a retained cursor is a
scientific unknown, never an absence result.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import is_dataclass, replace
from functools import lru_cache
import json
from types import SimpleNamespace
from typing import Callable, Iterable, Mapping, Sequence

from plan16_records import PLAN16_SCHEMA_VERSION
from u3_branch import stable_digest


APOLY_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B -m unittest -v test_plan16_apoly.py"
)
MAX_SERIALIZED_OUTPUT_BYTES = 1 << 30
MAX_ENTRY_TRANSPORT_TRANSITION_REPLAYS = 250_000

EXPECTED_PLAN15_DIGESTS = {
    "manifest_sha256": "c5decb796b3d182a2cd5b4c6f2f43d7b1745e4f42c579998949f7482a6e2db22",
    "report_sha256": "57ee481866673775cb53967c9d9466049fa1b17aa09448b8940e061c29c5e744",
    "overlay_sha256": "a13958efe40eacf5ddd40f10a72dd3524c5fb4c67cc2a3e6758e1165af29fa9f",
    "census_sha256": "6227c165a4834bad66cd33a199b1a0ce6b97aa5fb8ac0ec30ad921870b156e47",
    "grammar_sha256": "ec7cc6b594a954df8ba903d34003f88b76b43ea30510d991024a62e09f2a4aac",
    "chart_atlas_sha256": "7ea520c68c6380a6d20098b003072187d6a5e6721df610586161f732b0c57128",
    "ambiguity_sha256": "674c3b847b25d14c8594f79eb5c2ab4d6df6b48456c12745386077596869d6fe",
}


class Plan16CoordinatorError(ValueError):
    """A frozen campaign identity or steering invariant changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan16CoordinatorError(message)


def manifest_report() -> dict[str, object]:
    """Return the frozen Plan-16 contract without starting a producer."""

    from u3_plan16_cones import (
        MAX_ACTIVE_ENDPOINT_HYPERARCS,
        MAX_CONE_NEW_STATES,
        MAX_CONE_TRANSITION_REPLAYS,
    )
    from u3_plan16_quotient import (
        MAX_OPERATION_SIGNATURES,
        MAX_QUOTIENT_MEMBERS,
    )
    from u3_plan16_resume import MAX_LEGACY_SUFFIX_TRANSITION_REPLAYS
    from u3_plan16_width import (
        MAX_CONTEXT_GRAPH_EDGES,
        MAX_CONTEXT_GRAPH_VERTICES,
        MAX_DECOMPOSITION_VERTICES,
        PARSER_MAX_BAG_SIGNATURES,
        PARSER_MAX_PROJECTED_JOINS,
        PARSER_MAX_TOTAL_ROWS,
        PARSER_MAX_WIDTH,
    )

    payload = {
        "kind": "plan16_manifest",
        "schema_version": PLAN16_SCHEMA_VERSION,
        "status": "frozen_finite_contract",
        "active_family": (
            "signed_c0_block26_96_demands_plan15_states_g15_plus"
        ),
        "expected": {
            "base_productions": 29_682,
            "learned_pre_dedup_arrows": 10_244,
            "learned_demand_arrows": 641,
            "learned_strict_arrows": 2_727,
            "learned_report_only_arrows": 6_876,
            "raw_entry_obligations": 1_440,
            "demand_cones": 96,
            "base_reachable_demands": 30,
        },
        "caps": {
            "legacy_suffix_transition_replays": (
                MAX_LEGACY_SUFFIX_TRANSITION_REPLAYS
            ),
            "cone_transition_replays": MAX_CONE_TRANSITION_REPLAYS,
            "cone_new_states": MAX_CONE_NEW_STATES,
            "active_endpoint_hyperarcs": MAX_ACTIVE_ENDPOINT_HYPERARCS,
            "entry_transport_transition_replays": (
                MAX_ENTRY_TRANSPORT_TRANSITION_REPLAYS
            ),
            "quotient_members": MAX_QUOTIENT_MEMBERS,
            "operation_signatures": MAX_OPERATION_SIGNATURES,
            "context_graph_vertices": MAX_CONTEXT_GRAPH_VERTICES,
            "context_graph_edges": MAX_CONTEXT_GRAPH_EDGES,
            "decomposition_vertices": MAX_DECOMPOSITION_VERTICES,
            "parser_primal_width": PARSER_MAX_WIDTH,
            "parser_bag_signatures": PARSER_MAX_BAG_SIGNATURES,
            "parser_total_rows": PARSER_MAX_TOTAL_ROWS,
            "parser_projected_joins": PARSER_MAX_PROJECTED_JOINS,
            "serialized_output_bytes": MAX_SERIALIZED_OUTPUT_BYTES,
        },
        "frontier_semantics": (
            "inclusive first exact unvisited item; affected lane remains unknown"
        ),
        "excluded": [
            "unrestricted_subset_chart",
            "new_ambiguity_mining",
            "full_weight4_signing_fibres",
            "native_u3_kernel_enumeration",
            "generic_tree_parser",
            "global_nonlinear_solve",
            "h_greater_than_8",
            "rank23_completeness",
            "generation_confluence_or_lower_bound_claim",
        ],
        "apoly": {
            "command": APOLY_COMMAND,
            "setup": "/home/ogi/github/poly_complex/SETUP.md",
            "mode": "read_only_independent_checker",
            "neighbor_writes_allowed": False,
        },
        "producer_started": False,
    }
    payload["manifest_sha256"] = stable_digest(payload)
    return payload


def _shells(cones: dict[str, object]) -> dict[str, dict[str, object]]:
    return {
        row["shell_id"]: row
        for row in cones["widening"]["shells"]
    }


def _term_data(term: object) -> list[object]:
    """Serialize one exact signed term without weakening it to a column."""

    column, entries = term
    return [column, [list(row) for row in entries]]


def _demand_cone_id(term: object) -> str:
    return stable_digest({
        "schema": "plan16_exact_demand_cone_v1",
        "demand": _term_data(term),
    })


def _coordinate_entry_cone_ids(
    atlas: object, resume_hits: Sequence[object] = (),
) -> tuple[str, ...]:
    """Union retained, obligation, and legacy-suffix entry cones."""

    retained = {
        cone.cone_id for cone in atlas.cones if cone.hit_state_ids
    }
    witnessed = {
        obligation.cone_id for obligation in atlas.unique_obligations
        if obligation.applicable_witnesses
    }
    resumed = {
        _demand_cone_id(demand)
        for hit in resume_hits for demand in hit.demand_terms
    }
    return tuple(sorted(retained | witnessed | resumed))


def _reconstruct_entry_seed_states(
    atlas: object, registry: object, grammar: object, interfaces: object,
    *, apply_forward: Callable[..., tuple[object | None, str]],
    merge_states: Callable[..., object],
    resume_hits: Sequence[object] = (),
    legacy_productions: Mapping[str, object] | None = None,
    legacy_aliases: Mapping[str, tuple[str, ...]] | None = None,
    demand_terms: Iterable[object] = (),
) -> tuple[tuple[object, ...], tuple[dict[str, object], ...], dict[str, int]]:
    """Replay every exact entry witness and collect all literal hit seeds."""

    state_by_id = atlas.state_by_id
    by_id = dict(registry.by_id)
    legacy_productions = ({} if legacy_productions is None
                          else dict(legacy_productions))
    legacy_aliases = ({} if legacy_aliases is None
                      else dict(legacy_aliases))
    exact_demand_set = set(demand_terms)
    by_id.update(legacy_productions)
    bindings: list[dict[str, object]] = []
    seeds_by_key: dict[object, object] = {}
    retained_result_ids = set(state_by_id)

    def retain(state: object) -> None:
        old = seeds_by_key.get(state.application_key)
        if old is None:
            seeds_by_key[state.application_key] = state
        else:
            seeds_by_key[state.application_key] = merge_states(
                old, state, interfaces=interfaces,
            )

    retained_binding_count = 0
    for cone in sorted(atlas.cones, key=lambda row: row.cone_id):
        for state_id in cone.hit_state_ids:
            _require(state_id in state_by_id,
                     "retained coordinate hit names an absent exact state")
            state = state_by_id[state_id]
            _require(cone.demand_term in set(state.terms),
                     "retained coordinate hit lacks its literal demand")
            retain(state)
            retained_binding_count += 1
            bindings.append({
                "kind": "retained_literal_hit",
                "cone_id": cone.cone_id,
                "demand_term": _term_data(cone.demand_term),
                "source_state_id": state_id,
                "application_production_id": None,
                "result_state_id": state_id,
            })

    witness_count = 0
    unretained_witness_count = 0
    for obligation in sorted(
        atlas.unique_obligations, key=lambda row: row.obligation_id,
    ):
        production_id = obligation.application_production_id
        _require(production_id in by_id,
                 "entry obligation names an absent G15+ production")
        production = by_id[production_id]
        _require(
            (production.required_terms, production.produced_terms)
            == (obligation.required_terms, obligation.produced_terms),
            "entry obligation changed its exact application sides",
        )
        for source_id, expected_result_id in obligation.applicable_witnesses:
            _require(source_id in state_by_id,
                     "entry witness names an absent exact source state")
            result, reason = apply_forward(
                state_by_id[source_id], production, grammar,
                interface_registry=interfaces,
            )
            _require(result is not None and reason == "applied",
                     "entry witness no longer applies under exact guards")
            _require(result.state_id == expected_result_id,
                     "entry witness result identity changed on replay")
            _require(obligation.demand_term in set(result.terms),
                     "entry witness result lacks its literal demand")
            retained = state_by_id.get(expected_result_id)
            if retained is not None:
                _require(retained.application_key == result.application_key,
                         "retained entry result changed its application key")
                result = merge_states(
                    retained, result, interfaces=interfaces,
                )
            else:
                unretained_witness_count += 1
            retain(result)
            witness_count += 1
            bindings.append({
                "kind": "exact_application_witness",
                "cone_id": obligation.cone_id,
                "obligation_id": obligation.obligation_id,
                "demand_term": _term_data(obligation.demand_term),
                "source_state_id": source_id,
                "application_production_id": production_id,
                "result_state_id": expected_result_id,
                "result_was_retained": expected_result_id in retained_result_ids,
            })

    resume_hit_count = 0
    unretained_resume_hit_count = 0
    for hit in sorted(resume_hits, key=lambda row: row.ordering_key):
        _require(hit.source_state_id in state_by_id,
                 "legacy suffix hit names an absent exact source state")
        _require(hit.production_id in legacy_productions,
                 "legacy suffix hit names an absent production alias")
        _require(hit.production_id in legacy_aliases
                 and legacy_aliases[hit.production_id],
                 "legacy suffix hit lacks its G15+ aliases")
        production = legacy_productions[hit.production_id]
        result, reason = apply_forward(
            state_by_id[hit.source_state_id], production, grammar,
            interface_registry=interfaces,
        )
        _require(result is not None and reason == "applied",
                 "legacy suffix demand hit no longer applies")
        _require(result.state_id == hit.result_state_id,
                 "legacy suffix demand-hit result identity changed")
        exact_hits = tuple(sorted(set(result.terms) & exact_demand_set))
        _require(exact_hits == hit.demand_terms,
                 "legacy suffix hit changed its exact signed demand set")
        retained = state_by_id.get(hit.result_state_id)
        if retained is not None:
            _require(retained.application_key == result.application_key,
                     "retained legacy hit changed its application key")
            result = merge_states(
                retained, result, interfaces=interfaces,
            )
        else:
            unretained_resume_hit_count += 1
        retain(result)
        resume_hit_count += 1
        bindings.append({
            "kind": "legacy_suffix_demand_hit",
            "legacy_ordinal": hit.legacy_ordinal,
            "cone_ids": [
                _demand_cone_id(term) for term in hit.demand_terms
            ],
            "cone_id": min(
                _demand_cone_id(term) for term in hit.demand_terms
            ),
            "demand_terms": [
                _term_data(term) for term in hit.demand_terms
            ],
            "source_state_id": hit.source_state_id,
            "application_production_id": hit.production_id,
            "production_alias_ids": list(
                legacy_aliases[hit.production_id]
            ),
            "result_state_id": hit.result_state_id,
            "result_was_retained": hit.result_state_id in retained_result_ids,
        })

    seeds = tuple(sorted(
        seeds_by_key.values(), key=lambda row: (row.depth, row.state_id),
    ))
    ordered_bindings = tuple(sorted(
        bindings,
        key=lambda row: (
            row["cone_id"], row["result_state_id"], row["kind"],
            row.get("obligation_id", ""),
            row.get("legacy_ordinal", -1), row["source_state_id"],
        ),
    ))
    counts = {
        "retained_literal_hit_binding_count": retained_binding_count,
        "exact_application_witness_count": witness_count,
        "unretained_application_witness_count": unretained_witness_count,
        "legacy_suffix_demand_hit_witness_count": resume_hit_count,
        "unretained_legacy_suffix_hit_count": unretained_resume_hit_count,
        "exact_entry_seed_count": len(seeds),
    }
    return seeds, ordered_bindings, counts


def _validate_entry_seed_derivations(
    seeds: Sequence[object], productions: Mapping[str, object],
    grammar: object, interfaces: object, *,
    apply_forward: Callable[..., tuple[object | None, str]],
    root_state: object | None = None,
) -> dict[str, object]:
    """Replay every retained seed context from the literal signed root."""

    if root_state is None:
        from u3_plan15_chart import ChartState

        root_state = ChartState(
            "forward", grammar.root_terms, (), (), 0, 0, (), 0,
            None, False, ((),), (),
        )
    rows = []
    for seed in sorted(seeds, key=lambda row: row.state_id):
        _require(seed.direction == "forward",
                 "entry seed derivation is not coordinate-forward")
        for context in seed.derivation_contexts:
            current = root_state
            for ordinal, production_id in enumerate(context):
                _require(production_id in productions,
                         "entry seed derivation names an absent production")
                result, reason = apply_forward(
                    current, productions[production_id], grammar,
                    interface_registry=interfaces,
                )
                _require(
                    result is not None and reason == "applied",
                    "entry seed derivation fails literal ordered replay",
                )
                _require(
                    result.derivation_contexts == (
                        context[:ordinal + 1],
                    ),
                    "entry seed derivation replay changed its ordered prefix",
                )
                current = result
            _require(
                current.application_key == seed.application_key
                and current.state_id == seed.state_id
                and current.resource_columns == seed.resource_columns
                and current.junction_component_count
                == seed.junction_component_count,
                "entry seed derivation does not reconstruct its exact state",
            )
            rows.append({
                "state_id": seed.state_id,
                "context": list(context),
                "application_key_sha256": stable_digest(
                    current.application_key
                ),
                "resource_columns": list(current.resource_columns),
                "junction_component_count": (
                    current.junction_component_count
                ),
            })
    _require(
        len(rows) == sum(len(seed.derivation_contexts) for seed in seeds),
        "entry seed derivation validation lost a context",
    )
    return {
        "status": "passed_literal_root_replay",
        "seed_count": len(seeds),
        "derivation_context_count": len(rows),
        "derivation_context_set_sha256": stable_digest(rows),
    }


def _entry_seed_profiles(
    seeds: Sequence[object], bindings: Sequence[Mapping[str, object]],
) -> tuple[dict[str, object], ...]:
    """Serialize each exact entry seed as one replayable micro-atlas row.

    A state ID deliberately omits provenance.  These rows therefore retain
    every exact context and every binding which led to that state; profiles
    are never coalesced merely because their demands or source columns agree.
    """

    seed_by_id: dict[str, object] = {}
    for seed in seeds:
        _require(seed.state_id not in seed_by_id,
                 "entry seed profiles repeat one exact state ID")
        seed_by_id[seed.state_id] = seed
    bindings_by_result: dict[str, list[dict[str, object]]] = defaultdict(list)
    for binding in bindings:
        row = dict(binding)
        result_state_id = str(row["result_state_id"])
        _require(result_state_id in seed_by_id,
                 "entry binding has no corresponding exact seed")
        binding_id = stable_digest({
            "schema": "plan16_coordinate_entry_binding_v1",
            "binding": row,
        })
        bindings_by_result[result_state_id].append({
            "entry_binding_id": binding_id, **row,
        })

    profiles = []
    for state_id, seed in sorted(seed_by_id.items()):
        associated = tuple(sorted(
            bindings_by_result.get(state_id, ()),
            key=lambda row: row["entry_binding_id"],
        ))
        _require(associated,
                 "entry seed lacks an exact retained/application binding")
        cone_ids = tuple(sorted({
            cone_id
            for row in associated
            for cone_id in row.get("cone_ids", (row["cone_id"],))
        }))
        demand_rows: dict[str, object] = {}
        for row in associated:
            values = row.get("demand_terms")
            if values is None:
                values = (row["demand_term"],)
            for demand in values:
                demand_rows[stable_digest(demand)] = demand
        exact_terms = [_term_data(term) for term in seed.terms]
        boundary = [list(row) for row in seed.boundary_entries]
        contexts = [list(row) for row in seed.derivation_contexts]
        sources = tuple(sorted({
            str(row["source_state_id"]) for row in associated
        }))
        production_ids = tuple(sorted({
            str(row["application_production_id"])
            for row in associated
            if row.get("application_production_id") is not None
        }))
        obligation_ids = tuple(sorted({
            str(row["obligation_id"]) for row in associated
            if row.get("obligation_id") is not None
        }))
        legacy_ordinals = tuple(sorted({
            int(row["legacy_ordinal"]) for row in associated
            if row.get("legacy_ordinal") is not None
        }))
        deficit = getattr(seed, "deficit", 26 - len(seed.terms))
        profile = {
            "kind": "plan16_coordinate_entry_seed_profile",
            "state_id": state_id,
            "direction": seed.direction,
            "exact_term_count": len(seed.terms),
            "deficit": deficit,
            "depth": seed.depth,
            "exact_goal_pairs": [list(pair) for pair in seed.goal_pairs],
            "goal_pair_count": len(seed.goal_pairs),
            "junction_component_count": seed.junction_component_count,
            "resource_columns": list(seed.resource_columns),
            "resource_column_count": len(seed.resource_columns),
            "exact_terms": exact_terms,
            "exact_term_set_sha256": stable_digest(exact_terms),
            "boundary_entries": boundary,
            "boundary_sha256": stable_digest(boundary),
            "application_key_sha256": stable_digest(seed.application_key),
            "derivation_contexts": contexts,
            "derivation_context_count": len(contexts),
            "derivation_context_set_sha256": stable_digest(contexts),
            "demand_cone_ids": list(cone_ids),
            "demand_terms": [demand_rows[key]
                             for key in sorted(demand_rows)],
            "associated_entry_binding_count": len(associated),
            "associated_entry_binding_ids": [
                row["entry_binding_id"] for row in associated
            ],
            "associated_entry_bindings": list(associated),
            "source_state_ids": list(sources),
            "source_state_count": len(sources),
            "application_production_ids": list(production_ids),
            "application_production_count": len(production_ids),
            "obligation_ids": list(obligation_ids),
            "legacy_ordinals": list(legacy_ordinals),
        }
        profile["seed_profile_sha256"] = stable_digest(profile)
        profiles.append(profile)
    _require(
        sum(row["associated_entry_binding_count"] for row in profiles)
        == len(bindings),
        "entry seed profiles lost or duplicated an exact binding",
    )
    return tuple(profiles)


def _compose_entry_transport_component(
    seeds: Sequence[object], transports: Sequence[object], grammar: object,
    interfaces: object, *,
    apply_forward: Callable[..., tuple[object | None, str]],
    merge_states: Callable[..., object],
    maximum_transition_replays: int,
) -> tuple[tuple[object, ...], dict[str, object]]:
    """Close entry seeds under base junction transports with an exact cursor."""

    _require(
        type(maximum_transition_replays) is int
        and 0 <= maximum_transition_replays
        <= MAX_ENTRY_TRANSPORT_TRANSITION_REPLAYS,
        "entry transport replay cap is invalid",
    )
    ordered_transports = tuple(sorted(
        transports, key=lambda row: row.production_id,
    ))
    _require(
        all(row.kind == "base"
            and row.grammar_production.kind == "junction_transport"
            for row in ordered_transports),
        "entry transport closure received a non-base transport arrow",
    )
    postings: dict[object, list[object]] = defaultdict(list)
    for production in ordered_transports:
        for term in production.required_terms:
            postings[term].append(production)

    states: dict[object, object] = {}

    def retain(state: object) -> tuple[object, bool]:
        old = states.get(state.application_key)
        if old is None:
            states[state.application_key] = state
            return state, True
        merged = merge_states(old, state, interfaces=interfaces)
        changed = (
            merged.depth != old.depth
            or merged.derivation_contexts != old.derivation_contexts
        )
        states[state.application_key] = merged
        return merged, changed

    pending: dict[object, object] = {}
    for seed in sorted(seeds, key=lambda row: (row.depth, row.state_id)):
        retained, changed = retain(seed)
        if changed:
            pending[retained.application_key] = retained

    # A state ID omits provenance.  Track the exact context set already
    # replayed for each pair so same-depth provenance growth is not lost.
    processed_contexts: dict[tuple[str, str], frozenset[tuple[str, ...]]] = {}
    rejection_histogram: Counter[str] = Counter()
    transition_rows: list[dict[str, object]] = []
    applied_count = 0
    frontier = None
    while pending and frontier is None:
        key = min(
            pending,
            key=lambda value: (
                states[value].depth, states[value].state_id,
            ),
        )
        pending.pop(key)
        state = states[key]
        live = set(state.terms)
        candidates = {
            production.production_id: production
            for term in state.terms
            for production in postings.get(term, ())
            if set(production.required_terms) <= live
        }
        for production in sorted(
            candidates.values(), key=lambda row: row.production_id,
        ):
            pair = (state.state_id, production.production_id)
            contexts = frozenset(state.derivation_contexts)
            previously_replayed = processed_contexts.get(pair, frozenset())
            pending_contexts = tuple(sorted(
                contexts - previously_replayed,
                key=lambda row: (len(row), row),
            ))
            if not pending_contexts:
                continue
            if len(transition_rows) >= maximum_transition_replays:
                frontier = {
                    "reason": "transport_transition_replay_cap",
                    "source_state_id": state.state_id,
                    "production_id": production.production_id,
                    "pending_source_contexts": [
                        list(row) for row in pending_contexts
                    ],
                    "pending_source_context_set_sha256": stable_digest(
                        [list(row) for row in pending_contexts]
                    ),
                    "transition_ordinal": len(transition_rows),
                    "convention": "inclusive_first_unvisited",
                    "replay_unit": (
                        "exact_source_state_production_pending_context_batch"
                    ),
                    "processed_prefix_sha256": stable_digest(
                        transition_rows
                    ),
                    "resume_semantics": (
                        "deterministically replay the bound prefix, then "
                        "apply this exact pending context batch inclusively"
                    ),
                }
                break
            # Replay only the newly pending provenance witnesses.  Replaying
            # the full merged state would both duplicate old work and obscure
            # the exact resumable cursor when same-depth contexts arrive.
            if pending_contexts == state.derivation_contexts:
                replay_source = state
            elif is_dataclass(state):
                replay_source = replace(
                    state, depth=len(pending_contexts[0]),
                    derivation=pending_contexts[0],
                    derivation_contexts=pending_contexts,
                )
            else:
                replay_source = SimpleNamespace(
                    **{
                        **vars(state),
                        "depth": len(pending_contexts[0]),
                        "derivation": pending_contexts[0],
                        "derivation_contexts": pending_contexts,
                    }
                )
            result, reason = apply_forward(
                replay_source, production, grammar,
                interface_registry=interfaces,
            )
            result_id = None if result is None else result.state_id
            transition = {
                "source_state_id": state.state_id,
                "pending_source_contexts": [
                    list(row) for row in pending_contexts
                ],
                "pending_source_context_set_sha256": stable_digest(
                    [list(row) for row in pending_contexts]
                ),
                "production_id": production.production_id,
                "result_state_id": result_id,
                "reason": reason,
            }
            if result is None:
                processed_contexts[pair] = (
                    previously_replayed | frozenset(pending_contexts)
                )
                transition_rows.append(transition)
                rejection_histogram[reason] += 1
                continue
            _require(reason == "applied",
                     "transport application returned an inconsistent reason")
            retained, changed = retain(result)
            processed_contexts[pair] = (
                previously_replayed | frozenset(pending_contexts)
            )
            transition_rows.append(transition)
            applied_count += 1
            if changed:
                pending[retained.application_key] = retained

    ordered_states = tuple(sorted(
        states.values(), key=lambda row: (row.depth, row.state_id),
    ))
    metadata = {
        "status": "complete" if frontier is None else "unknown_frontier",
        "transport_production_count": len(ordered_transports),
        "transition_replay_cap": maximum_transition_replays,
        "transition_replay_count": len(transition_rows),
        "applied_transition_count": applied_count,
        "rejection_histogram": dict(sorted(rejection_histogram.items())),
        "closure_state_count": len(ordered_states),
        "new_transport_state_count": len(ordered_states) - len({
            seed.application_key for seed in seeds
        }),
        "frontier": frontier,
        "transition_set_sha256": stable_digest(transition_rows),
        "closure_state_set_sha256": stable_digest([
            {"state_id": row.state_id,
             "contexts": [list(value)
                          for value in row.derivation_contexts]}
            for row in ordered_states
        ]),
    }
    return ordered_states, metadata


def _typed_entry_closure_requests(
    states: Iterable[object], records: Sequence[object],
    factor_registry: Mapping[object, object],
    flexible_profiles: frozenset[str], *, request_type: Callable[..., object],
) -> tuple[tuple[object, ...], dict[str, int]]:
    """Convert only complete, exact 23-term entry cores into lift requests."""

    requests: dict[str, object] = {}
    rejected: Counter[str] = Counter()
    for state in sorted(states, key=lambda row: row.state_id):
        if state.direction != "forward":
            rejected["not_forward"] += 1
            continue
        if len(state.terms) != 23 or state.deficit != 3:
            rejected["not_exact_23_term_deficit3"] += 1
            continue
        if len(state.goal_pairs) != 3:
            rejected["not_three_goal_pairs"] += 1
            continue
        support = tuple(sorted(column for column, _ in state.terms))
        if len(set(support)) != 23:
            rejected["support_collision"] += 1
            continue
        nonflexible = tuple(
            term for term in state.terms
            if records[term[0]].profile not in flexible_profiles
        )
        if any(term not in factor_registry for term in nonflexible):
            rejected["untyped_nonflexible_factor"] += 1
            continue
        known = tuple(sorted(
            (term[0], factor_registry[term]) for term in nonflexible
        ))
        candidate_id = stable_digest({
            "schema": "plan16_coordinate_entry_typed_core_v1",
            "state_id": state.state_id,
            "support": list(support),
            "known_columns": [column for column, _ in known],
            "goal_pairs": [list(pair) for pair in state.goal_pairs],
        })
        requests[candidate_id] = request_type(
            candidate_id, 26, tuple(sorted(support)),
            tuple(column for column, _ in known),
            tuple(term for _, term in known), state.goal_pairs, 3,
        )
    return (
        tuple(sorted(requests.values(), key=lambda row: row.candidate_id)),
        dict(sorted(rejected.items())),
    )


def _coordinate_entry_campaign(
    atlas: object, registry: object, *, resume_campaign: object | None = None,
    maximum_transition_replays: int = (
        MAX_ENTRY_TRANSPORT_TRANSITION_REPLAYS
    ),
) -> tuple[dict[str, object], dict[str, object]]:
    """Replay exact entries, transport them, and run eligible absorption."""

    from u3_compiler import compile_columns
    from u3_flexible_lift import FLEXIBLE_PROFILES
    from u3_plan15_absorption import (
        FixedSupportClosureRequest, absorption_campaign,
    )
    from u3_plan15_chart import _term_registry
    from u3_plan15_grammar import compile_grammar
    from u3_plan16_cones import _merge_extended_states
    from u3_plan16_resume import (
        apply_g15_forward, extended_interface_registry,
        legacy_feedback_production_aliases,
    )

    grammar = compile_grammar()
    interfaces = extended_interface_registry(registry)
    legacy_productions, legacy_aliases = (
        legacy_feedback_production_aliases(registry)
    )
    for production_id, production in legacy_productions.items():
        alias = registry.by_id[legacy_aliases[production_id][0]]
        interfaces[production_id] = (
            frozenset(
                production.required_terms + production.produced_terms
            ),
            alias.has_junction,
        )
    resume_hits = (() if resume_campaign is None
                   else resume_campaign.transitions.demand_hits)
    cone_ids = _coordinate_entry_cone_ids(atlas, resume_hits)
    seeds, bindings, seed_counts = _reconstruct_entry_seed_states(
        atlas, registry, grammar, interfaces,
        apply_forward=apply_g15_forward,
        merge_states=_merge_extended_states,
        resume_hits=resume_hits,
        legacy_productions=legacy_productions,
        legacy_aliases=legacy_aliases,
        demand_terms=registry.demands,
    )
    _require(bool(cone_ids) == bool(bindings),
             "entry-cone union and exact seed bindings disagree")
    complete_productions = dict(registry.by_id)
    complete_productions.update(legacy_productions)
    derivation_validation = _validate_entry_seed_derivations(
        seeds, complete_productions, grammar, interfaces,
        apply_forward=apply_g15_forward,
    )
    seed_profiles = _entry_seed_profiles(seeds, bindings)
    _require(len(seed_profiles) == seed_counts["exact_entry_seed_count"],
             "entry seed profile count changed during serialization")
    transports = tuple(
        row for row in registry.base_productions
        if row.grammar_production.kind == "junction_transport"
    )
    closure_states, transport = _compose_entry_transport_component(
        seeds, transports, grammar, interfaces,
        apply_forward=apply_g15_forward,
        merge_states=_merge_extended_states,
        maximum_transition_replays=maximum_transition_replays,
    )
    requests, typed_rejections = _typed_entry_closure_requests(
        closure_states, compile_columns(), _term_registry(grammar),
        FLEXIBLE_PROFILES, request_type=FixedSupportClosureRequest,
    )
    absorption = absorption_campaign(requests)
    if not cone_ids:
        status = "complete_no_coordinate_entries"
    elif transport["frontier"] is not None:
        status = "unknown_transport_frontier"
    elif absorption["first_unvisited_candidate_id"] is not None:
        status = "unknown_absorption_query_frontier"
    elif requests:
        status = "complete_entries_with_typed_cores"
    else:
        status = "complete_entries_no_typed_cores"
    payload = {
        "kind": "plan16_coordinate_entry_handling",
        "status": status,
        "coordinate_entry_cone_count": len(cone_ids),
        "coordinate_entry_cone_ids": list(cone_ids),
        **seed_counts,
        "entry_binding_set_sha256": stable_digest(bindings),
        "entry_bindings": list(bindings),
        "entry_seed_profile_count": len(seed_profiles),
        "entry_seed_profile_set_sha256": stable_digest(seed_profiles),
        "entry_seed_profiles": list(seed_profiles),
        "derivation_validation": derivation_validation,
        "transport": transport,
        "eligible_typed_core_count": len(requests),
        "typed_core_rejection_histogram": typed_rejections,
        "typed_core_request_set_sha256": stable_digest([
            row.request_sha256 for row in requests
        ]),
        "absorption_campaign_sha256": absorption["campaign_sha256"],
        "empty_absorption_is_control_only": not bool(requests),
        "coordinate_entry_absence_claimed": False,
    }
    payload["entry_handling_sha256"] = stable_digest(payload)
    return payload, absorption


def _known_coordinate_entry_handling_completed(
    entry_handling: Mapping[str, object], absorption: Mapping[str, object],
) -> bool:
    """Whether every currently known entry seed finished its bounded lane."""

    eligible = entry_handling["eligible_typed_core_count"]
    return bool(
        entry_handling["coordinate_entry_cone_count"]
        and entry_handling["transport"]["status"] == "complete"
        and entry_handling["derivation_validation"]["status"]
        == "passed_literal_root_replay"
        and entry_handling["status"] in {
            "complete_entries_with_typed_cores",
            "complete_entries_no_typed_cores",
        }
        and absorption["first_unvisited_candidate_id"] is None
        and absorption["supplied_typed_core_count"] == eligible
        and absorption["queries_visited"] == eligible
    )


def _decision(
    resume: dict[str, object], cones: dict[str, object],
    quotient: dict[str, object], width: dict[str, object], *,
    entry_handling: Mapping[str, object] | None = None,
    absorption: Mapping[str, object] | None = None,
) -> str:
    entry_cones = (None if entry_handling is None else
                   entry_handling.get("coordinate_entry_cone_count"))
    if entry_cones is None:
        entry_cones = cones.get("coordinate_entry_cone_count")
    if entry_cones is None:
        entry_cones = (
            cones["coordinate_hit_cone_count"]
            + cones.get("coordinate_entry_witness_cone_count", 0)
        )
    if (not entry_cones
            and resume.get("transition_ledger", {}).get(
                "demand_hit_witness_count", 0
            )):
        entry_cones = 1
    if entry_cones:
        if (entry_handling is not None and absorption is not None
                and _known_coordinate_entry_handling_completed(
                    entry_handling, absorption,
                )
                and not absorption.get("rank23_presentation_count", 0)):
            return (
                "plan17_classify_coordinate_entry_micro_atlas_and_"
                "smallest_core_fringe_obstruction"
            )
        return "plan17_validate_coordinate_entry_transport_and_absorption"
    if resume["transition_ledger"]["status"] != "complete":
        return "plan17_resume_exact_source_complete_feedback_cursor"
    if cones["frontier_count"]:
        return "plan17_resume_smallest_exact_demand_cone_frontier"
    if quotient["frontier"] is not None:
        return "plan17_resume_exact_quotient_operation_frontier"
    if width["parser_license_count"]:
        return "plan17_bounded_tree_parser_on_licensed_demand_cones"
    shells = _shells(cones)
    cut_cover = {
        name: row["support_covered_cut_count"]
        for name, row in shells.items()
    }
    if any(cut_cover.values()):
        candidates = [
            (row["estimated_sign_class_count"],
             row["incident_record_count"], name)
            for name, row in shells.items()
            if row["support_covered_cut_count"]
        ]
        return "plan17_sign_smallest_cut_covering_" + min(candidates)[2]
    if quotient["upstream_frontier"] is not None:
        return "plan17_complete_exact_cone_domain_before_parser_design"
    return "plan17_redesign_interface_grammar_from_smallest_typed_cut"


def _learned_summary(
    entry_handling: Mapping[str, object],
    absorption: Mapping[str, object], cones: Mapping[str, object],
    quotient: Mapping[str, object], width: Mapping[str, object],
) -> dict[str, object]:
    """Name the measured entry unit accurately and retain claim boundaries."""

    return {
        "rank23_candidate_found": bool(
            entry_handling["coordinate_entry_cone_count"]
            and absorption["rank23_presentation_count"]
        ),
        "coordinate_entry_cone_count": entry_handling[
            "coordinate_entry_cone_count"
        ],
        "coordinate_entry_seed_count": entry_handling[
            "exact_entry_seed_count"
        ],
        "eligible_typed_entry_core_count": entry_handling[
            "eligible_typed_core_count"
        ],
        "known_coordinate_entry_handling_completed": (
            _known_coordinate_entry_handling_completed(
                entry_handling, absorption,
            )
        ),
        "same_alphabet_cone_closure_complete": (
            cones["frontier_count"] == 0
        ),
        "quotient_composition_licensed": quotient[
            "quotient_authorizes_composition"
        ],
        "parser_license_count": width["parser_license_count"],
    }


@lru_cache(maxsize=1)
def steering_report() -> dict[str, object]:
    from u3_plan16_cones import compile_cone_atlas
    from u3_plan16_quotient import quotient_report
    from u3_plan16_resume import compile_g15_registry, compile_resume_campaign
    from u3_plan16_width import width_report
    from u3_plan15 import check_report as plan15_check_report

    inherited = plan15_check_report()
    _require(
        all(inherited.get(key) == value
            for key, value in EXPECTED_PLAN15_DIGESTS.items()),
        "published Plan-15 artifact digests did not replay",
    )
    registry_object = compile_g15_registry()
    registry = registry_object.to_data(include_rows=False)
    registry["registry_sha256"] = stable_digest(registry)
    resume_campaign = compile_resume_campaign()
    resume = resume_campaign.to_data()
    resume["resume_sha256"] = stable_digest(resume)
    cone_atlas = compile_cone_atlas()
    cones = cone_atlas.to_data(include_rows=False)
    quotient = quotient_report()
    width = width_report()
    entry_handling, absorption = _coordinate_entry_campaign(
        cone_atlas, registry_object, resume_campaign=resume_campaign,
    )
    orientation = registry["learned_orientation_population"]
    shells = _shells(cones)
    _require(
        registry["base_production_count"] == 29_682
        and registry["learned_pre_dedup_count"] == 10_244
        and orientation == {
            "learned_demand": 641,
            "learned_report_only": 6_876,
            "learned_strict": 2_727,
        }
        and cones["raw_obligation_count"] == 1_440
        and cones["demand_cone_count"] == 96
        and cones["base_reachable_demand_count"] == 30
        and entry_handling["coordinate_entry_cone_count"]
        == len(set(cones.get("coordinate_entry_cone_ids", ())) | {
            _demand_cone_id(term)
            for hit in resume_campaign.transitions.demand_hits
            for term in hit.demand_terms
        })
        and shells["weight4_221"]["incident_record_count"] == 11_232
        and shells["weight3_211"]["incident_record_count"] == 432
        and shells["weight4_211"]["incident_record_count"] == 6_000
        and all(not row["affine_signings_enumerated"]
                for row in shells.values()),
        "Plan-16 registry, obligation, or widening calibration changed",
    )
    decision = _decision(
        resume, cones, quotient, width,
        entry_handling=entry_handling,
        absorption=absorption,
    )
    payload = {
        "kind": "plan16_steering_report",
        "status": "complete_declared_plan16_phases_with_exact_frontiers",
        "manifest": manifest_report(),
        "inherited_plan15_check": inherited,
        "g15_plus": registry,
        "feedback_resume": resume,
        "demand_cones": cones,
        "relative_margin_quotient": quotient,
        "width_atlas": width,
        "coordinate_entry_handling": entry_handling,
        "absorption": absorption,
        "decision": decision,
        "decision_count": 1,
        "learned": _learned_summary(
            entry_handling, absorption, cones, quotient, width,
        ),
        "do_not_infer": [
            "same_alphabet_absence_when_any_frontier_remains",
            "rank23_absence",
            "native_u3_relation_completeness",
            "generation_or_confluence",
            "treewidth_lower_bound_from_a_heuristic_upper_bound",
        ],
        "rank23_algorithm_claimed": False,
        "generation_or_confluence_claimed": False,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


report = steering_report


def status_report() -> dict[str, object]:
    if steering_report.cache_info().currsize:
        payload = steering_report()
        return {
            "kind": "plan16_status",
            "status": payload["status"],
            "decision": payload["decision"],
            "report_sha256": payload["report_sha256"],
            "producer_started_by_status": False,
        }
    from u3_plan16_cones import compile_cone_atlas
    from u3_plan16_quotient import compile_quotient
    from u3_plan16_resume import compile_resume_campaign
    from u3_plan16_width import compile_width_atlas

    started = any(builder.cache_info().currsize for builder in (
        compile_resume_campaign, compile_cone_atlas,
        compile_quotient, compile_width_atlas,
    ))
    manifest = manifest_report()
    return {
        "kind": "plan16_status",
        "status": "producer_in_progress" if started else "producer_not_started",
        "decision": None,
        "manifest_sha256": manifest["manifest_sha256"],
        "report_sha256": None,
        "producer_started_by_status": False,
    }


def check_report() -> dict[str, object]:
    payload = steering_report()
    _require(payload["decision_count"] == 1,
             "Plan 16 did not choose exactly one next scope")
    _require(
        payload["feedback_resume"]["checkpoint"]["next_ordinal"] == 301_266,
        "Plan-15 inclusive feedback checkpoint changed",
    )
    _require(
        not payload["relative_margin_quotient"][
            "q_eq_authorizes_application"
        ]
        and not payload["rank23_algorithm_claimed"],
        "Plan-16 authority boundary changed",
    )
    return {
        "kind": "plan16_check",
        "status": "passed",
        "manifest_sha256": payload["manifest"]["manifest_sha256"],
        "report_sha256": payload["report_sha256"],
        "registry_sha256": payload["g15_plus"]["registry_sha256"],
        "resume_sha256": payload["feedback_resume"]["resume_sha256"],
        "cone_atlas_sha256": payload["demand_cones"]["atlas_sha256"],
        "entry_handling_sha256": payload["coordinate_entry_handling"][
            "entry_handling_sha256"
        ],
        "quotient_sha256": payload["relative_margin_quotient"][
            "quotient_sha256"
        ],
        "width_sha256": payload["width_atlas"]["width_sha256"],
        "decision": payload["decision"],
        "frontiers_retained": True,
        "known_coordinate_entry_handling_completed": (
            _known_coordinate_entry_handling_completed(
                payload["coordinate_entry_handling"], payload["absorption"],
            )
        ),
        # A bounded pass over currently known entries is not a complete
        # rank-23 search, especially while any upstream cone frontier remains.
        "rank23_search_completed": False,
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", nargs="?", default="status",
        choices=(
            "manifest", "registry", "resume", "cones", "quotient",
            "width", "report", "status", "check",
        ),
    )
    return parser


def main() -> None:
    from u3_plan16_cones import cone_report
    from u3_plan16_quotient import quotient_report
    from u3_plan16_resume import g15_registry_report, resume_report
    from u3_plan16_width import width_report

    args = _parser().parse_args()
    commands: dict[str, Callable[[], dict[str, object]]] = {
        "manifest": manifest_report,
        "registry": g15_registry_report,
        "resume": resume_report,
        "cones": cone_report,
        "quotient": quotient_report,
        "width": width_report,
        "report": steering_report,
        "status": status_report,
        "check": check_report,
    }
    try:
        payload = commands[args.command]()
    except (Plan16CoordinatorError, ValueError) as exc:
        raise SystemExit(f"Plan-16 error: {exc}") from exc
    serialized = json.dumps(
        payload, sort_keys=True, indent=2, ensure_ascii=True,
    )
    if len(serialized.encode("ascii")) > MAX_SERIALIZED_OUTPUT_BYTES:
        raise SystemExit("Plan-16 error: serialized output cap exceeded")
    print(serialized)


if __name__ == "__main__":
    main()


__all__ = [
    "APOLY_COMMAND", "EXPECTED_PLAN15_DIGESTS",
    "MAX_ENTRY_TRANSPORT_TRANSITION_REPLAYS", "Plan16CoordinatorError",
    "_compose_entry_transport_component", "_coordinate_entry_campaign",
    "_coordinate_entry_cone_ids", "_entry_seed_profiles",
    "_learned_summary", "_reconstruct_entry_seed_states",
    "_validate_entry_seed_derivations",
    "_known_coordinate_entry_handling_completed",
    "_typed_entry_closure_requests",
    "check_report", "main",
    "manifest_report", "report", "status_report", "steering_report",
]
