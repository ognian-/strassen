#!/usr/bin/env python3
"""Producer-free exact replay of Plan 17's five seed refinements.

The default path decodes a compact checked fixture.  It never imports the
Plan-16 cone/quotient/width producers and never reads ``/tmp``.  The optional
``reconcile_profiles`` function accepts a caller-supplied Plan-16 payload.
"""

from __future__ import annotations

from collections import Counter
from functools import lru_cache
from itertools import combinations
from typing import Mapping, Sequence

from exact_linalg import rational_rank
from plan14_records import (
    SparseEntries,
    add_sparse,
    flatten_tensor_entries,
    negate_sparse,
)
from plan17_fixture_data import load_literal_fixture
from plan17_records import (
    DerivationDiamond,
    FactorizationFlip,
    OperationWitness,
    Plan17EntryFixture,
    ReplayAtlas,
    RootedEntryReplay,
    RootedPatch,
    SeedFactorization,
    TermKey,
    TermWitness,
    term_columns,
    term_sum,
)
from u3_anchor import fixed_anchor, spatial_class
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_flexible_lift import FLEXIBLE_PROFILES


EXPECTED_PROFILE_SET_SHA256 = (
    "61769c25714f3c79bec9619d56f4b1aafc09ac65688f09a01c7b74b5a6847f85"
)
EXPECTED_FIXTURE_SHA256 = (
    "dfb215e9ec122c547c1d7e709a1c5383e004b8b825d2ca923b2c0fa1af39a7b0"
)
EXPECTED_K21_SHA256 = (
    "1b3930dcd866bfbca138d95bd009230293e6a2cb362e707e52db95db527af2db"
)
ROOT_COLUMNS = (
    92, 874, 2252, 4320, 4366, 4412, 6170, 8330, 8606, 10398,
    10444, 10490, 12156, 12202, 12248, 14316, 14362, 14408,
    16476, 16522, 16568, 18414, 22684, 24852, 39825, 60780,
)
SEED_BY_GOAL_PAIR = {
    (20, 128): 19419,
    (20, 266): 23381,
    (226, 472): 53344,
}


class Plan17ReplayError(ValueError):
    """A compact fixture or literal rooted replay failed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan17ReplayError(message)


def _term_key(value: object) -> TermKey:
    _require(type(value) in {list, tuple} and len(value) == 2,
             "serialized exact term is malformed")
    column, entries = value
    return int(column), tuple(tuple(row) for row in entries)  # type: ignore[arg-type,return-value]


def _sparse(value: object) -> SparseEntries:
    return tuple(tuple(row) for row in value)  # type: ignore[arg-type,return-value]


def _term_payload(term: TermWitness) -> list[object]:
    return [term.column, [list(row) for row in term.entries]]


def _term_digest(terms: Sequence[TermWitness]) -> str:
    return stable_digest([_term_payload(row) for row in terms])


def _make_term(row: Mapping[str, object]) -> TermWitness:
    column = int(row["column"])
    entries = _sparse(row["entries"])
    factors = tuple(tuple(int(value) for value in vector)
                    for vector in row["factors"])  # type: ignore[arg-type]
    record = compile_columns()[column]
    kind = spatial_class(record)
    profile = record.profile
    flexible = profile in FLEXIBLE_PROFILES
    payload = {
        "schema": "plan17_literal_term_witness_v1",
        "column": column,
        "entries": [list(value) for value in entries],
        "factors": [list(value) for value in factors],
        "spatial_class": kind,
        "profile": profile,
        "flexible": flexible,
    }
    return TermWitness(
        column, entries, factors, kind, profile, flexible,
        stable_digest(payload),
    )  # type: ignore[arg-type]


def _make_operation(
    row: Mapping[str, object], terms: Mapping[TermKey, TermWitness],
) -> OperationWitness:
    required = tuple(sorted(
        (terms[_term_key(value)] for value in row["required_terms"]),
        key=lambda term: term.term_key,
    ))
    produced = tuple(sorted(
        (terms[_term_key(value)] for value in row["produced_terms"]),
        key=lambda term: term.term_key,
    ))
    goal = row["goal_pair"]
    return OperationWitness(
        str(row["production_id"]), str(row["kind"]), required, produced,
        _sparse(row["boundary_entries"]),
        None if goal is None else tuple(goal),  # type: ignore[arg-type]
        int(row["molecule_leaf_count"]),
        tuple(sorted(str(value) for value in row["provenance_ids"])),
    )


def _fixture() -> tuple[
    Plan17EntryFixture, tuple[Mapping[str, object], ...]
]:
    raw = load_literal_fixture()
    witnesses = tuple(sorted(
        (_make_term(row) for row in raw["witnesses"]),
        key=lambda term: term.term_key,
    ))
    by_key = {row.term_key: row for row in witnesses}
    operations = tuple(sorted(
        (_make_operation(row, by_key) for row in raw["operations"]),
        key=lambda row: row.production_id,
    ))
    profiles = tuple(raw["profiles"])
    profile_digest = stable_digest(profiles)
    # The inherited digest binds Plan-16's richer profile serialization.  This
    # compact digest separately binds the intentionally reduced literal rows.
    fixture_payload = {
        "schema": "plan17_compact_entry_fixture_v1",
        "inherited_profile_set_sha256": EXPECTED_PROFILE_SET_SHA256,
        "compact_profile_sha256": profile_digest,
        "term_witness_sha256": stable_digest([
            row.to_data() for row in witnesses
        ]),
        "operation_semantics": [{
            "production_id": row.production_id,
            "kind": row.kind,
            "required": [_term_payload(value)
                         for value in row.required_terms],
            "produced": [_term_payload(value)
                         for value in row.produced_terms],
            "boundary": [list(value) for value in row.boundary_entries],
            "goal_pair": (None if row.goal_pair is None
                          else list(row.goal_pair)),
            "provenance_ids": list(row.provenance_ids),
        } for row in operations],
    }
    fixture = Plan17EntryFixture(
        EXPECTED_PROFILE_SET_SHA256, witnesses, operations,
        stable_digest(fixture_payload),
    )
    _require(fixture.fixture_sha256 == EXPECTED_FIXTURE_SHA256,
             "embedded literal fixture changed without reconciliation")
    return fixture, profiles


def _rank(terms: Sequence[TermWitness]) -> int:
    matrix = [[0] * len(terms) for _ in range(729)]
    for column, term in enumerate(terms):
        for cell, coefficient in term.entries:
            matrix[cell][column] = coefficient
    return rational_rank(matrix)


def _minimal_circuit(terms: Sequence[TermWitness]) -> bool:
    total_rank = _rank(terms)
    return (total_rank == len(terms) - 1
            and all(_rank(subset) == len(subset)
                    for subset in combinations(terms, len(terms) - 1)))


def _replay_context(
    root: Sequence[TermWitness], context: Sequence[str],
    operations: Mapping[str, OperationWitness],
) -> tuple[
    tuple[TermWitness, ...], SparseEntries, tuple[tuple[int, int], ...],
    tuple[int, ...], tuple[TermWitness, ...], SparseEntries,
    tuple[tuple[int, int], ...], tuple[int, ...],
]:
    live = {row.term_key: row for row in root}
    boundary: SparseEntries = ()
    goals: tuple[tuple[int, int], ...] = ()
    resources: set[int] = set()
    source: tuple[TermWitness, ...] | None = None
    source_boundary: SparseEntries | None = None
    source_goals: tuple[tuple[int, int], ...] | None = None
    source_resources: tuple[int, ...] | None = None
    for ordinal, production_id in enumerate(context):
        _require(production_id in operations,
                 "rooted context names an absent compact operation")
        operation = operations[production_id]
        required = {row.term_key for row in operation.required_terms}
        _require(required <= set(live),
                 "rooted operation lacks an exact source")
        remaining = set(live) - required
        produced = {row.term_key for row in operation.produced_terms}
        _require(not ({column for column, _ in remaining}
                      & {column for column, _ in produced}),
                 "rooted operation collides with an untouched column")
        live = {key: live[key] for key in remaining}
        live.update({row.term_key: row for row in operation.produced_terms})
        boundary = add_sparse(boundary, operation.boundary_entries)
        if operation.goal_pair is not None:
            _require(not (set(operation.goal_pair)
                          & {goal for pair in goals for goal in pair}),
                     "rooted operation overlaps a consumed goal")
            goals = tuple(sorted(goals + (operation.goal_pair,)))
        resources.update(operation.resource_columns)
        if ordinal == len(context) - 2:
            source = tuple(sorted(live.values(), key=lambda row: row.term_key))
            source_boundary = boundary
            source_goals = goals
            source_resources = tuple(sorted(resources))
    _require(source is not None and source_boundary is not None
             and source_goals is not None and source_resources is not None,
             "rooted context has no three-step source ledger")
    return (
        tuple(sorted(live.values(), key=lambda row: row.term_key)),
        boundary, goals, tuple(sorted(resources)), source,
        source_boundary, source_goals, source_resources,
    )


def rooted_entry_step_ledgers(
    entry: RootedEntryReplay, atlas: ReplayAtlas | None = None,
) -> tuple[dict[str, object], ...]:
    """Replay every stored coordinate edge with its exact before/after state.

    This is the only lawful home for peeling a nonzero open operation.  A
    fixed-seed fiber cannot contain such an arrow because its tensor sum
    changes.  The returned predecessor is therefore bound to the literal
    root, operation ordinal, and complete boundary/goal/resource history.
    """

    atlas = compile_replay_atlas() if atlas is None else atlas
    _require(entry in atlas.entries,
             "rooted edge peel names an entry outside the replay atlas")
    live = {row.term_key: row for row in atlas.root_terms}
    boundary: SparseEntries = ()
    goals: tuple[tuple[int, int], ...] = ()
    resources: set[int] = set()
    rows = []
    operations = atlas.fixture.operation_by_id
    for ordinal, production_id in enumerate(entry.result_derivation_ids):
        _require(production_id in operations,
                 "rooted edge peel names an absent operation")
        operation = operations[production_id]
        before_terms = tuple(sorted(live.values(),
                                    key=lambda row: row.term_key))
        before_boundary = boundary
        before_goals = goals
        before_resources = tuple(sorted(resources))
        required = {row.term_key for row in operation.required_terms}
        _require(required <= set(live),
                 "rooted edge peel lacks the operation source")
        remaining = set(live) - required
        produced = {row.term_key for row in operation.produced_terms}
        _require(not ({column for column, _ in remaining}
                      & {column for column, _ in produced}),
                 "rooted edge peel hits a target-column collision")
        live = {key: live[key] for key in remaining}
        live.update({row.term_key: row for row in operation.produced_terms})
        boundary = add_sparse(boundary, operation.boundary_entries)
        if operation.goal_pair is not None:
            _require(not (set(operation.goal_pair)
                          & {goal for pair in goals for goal in pair}),
                     "rooted edge peel overlaps a consumed goal")
            goals = tuple(sorted(goals + (operation.goal_pair,)))
        resources.update(operation.resource_columns)
        after_terms = tuple(sorted(live.values(),
                                   key=lambda row: row.term_key))
        rows.append({
            "ordinal": ordinal,
            "production_id": production_id,
            "operation_kind": operation.kind,
            "operation_boundary": operation.boundary_entries,
            "predecessor_terms": before_terms,
            "predecessor_boundary": before_boundary,
            "predecessor_goal_pairs": before_goals,
            "predecessor_resource_columns": before_resources,
            "result_terms": after_terms,
            "result_boundary": boundary,
            "result_goal_pairs": goals,
            "result_resource_columns": tuple(sorted(resources)),
            "history": entry.result_derivation_ids[:ordinal + 1],
        })
    _require(tuple(sorted(live.values(), key=lambda row: row.term_key))
             == entry.result_terms
             and boundary == entry.relative_boundary
             and goals == (entry.goal_pair,)
             and tuple(sorted(resources)) == entry.resource_columns,
             "rooted edge peel did not reconstruct the bound result")
    return tuple(rows)


def peel_rooted_entry_step(
    entry: RootedEntryReplay, ordinal: int,
    atlas: ReplayAtlas | None = None,
) -> dict[str, object]:
    """Return the exact predecessor ledger of one stored derivation edge."""

    rows = rooted_entry_step_ledgers(entry, atlas)
    _require(type(ordinal) is int and 0 <= ordinal < len(rows),
             "rooted edge peel ordinal is outside the stored derivation")
    row = rows[ordinal]
    return {
        "kind": "plan17_rooted_stored_edge_peel",
        "entry_id": entry.entry_id,
        "ordinal": ordinal,
        "production_id": row["production_id"],
        "operation_kind": row["operation_kind"],
        "predecessor_terms": row["predecessor_terms"],
        "predecessor_boundary": row["predecessor_boundary"],
        "predecessor_goal_pairs": row["predecessor_goal_pairs"],
        "predecessor_resource_columns": row[
            "predecessor_resource_columns"
        ],
        "bound_result_terms": row["result_terms"],
        "bound_result_boundary": row["result_boundary"],
        "bound_result_goal_pairs": row["result_goal_pairs"],
        "bound_result_resource_columns": row["result_resource_columns"],
        "stored_edge_only": True,
    }


def _literal_coordinate_root(
    fixture: Plan17EntryFixture,
) -> tuple[TermWitness, ...]:
    """Match all 26 root terms by column, factors, and signed expansion."""

    from u3_plan14_blocks import coordinate_block26_control

    control = coordinate_block26_control()
    matches = []
    for column, control_term in zip(
        control.indices, control.decomposition.terms,
    ):
        entries = flatten_tensor_entries(control_term.expand())
        candidates = tuple(
            row for row in fixture.term_witnesses
            if row.column == column
            and row.factors == control_term.factors
            and row.entries == entries
        )
        _require(len(candidates) == 1,
                 "coordinate root term has no unique literal fixture match")
        matches.append(candidates[0])
    root = tuple(sorted(matches, key=lambda row: row.term_key))
    target = flatten_tensor_entries(control.decomposition.expand())
    _require(len(root) == len({row.term_key for row in root}) == 26
             and term_columns(root) == tuple(sorted(control.indices))
             and term_sum(root) == target,
             "literal coordinate root does not replay its control tensor")
    return root


def _state_id(
    terms: Sequence[TermWitness], boundary: SparseEntries,
    goals: Sequence[tuple[int, int]], context: Sequence[str],
    resources: Sequence[int],
) -> str:
    return stable_digest({
        "schema": "plan15_chart_application_state_v1",
        "direction": "forward",
        "terms": [_term_payload(row) for row in terms],
        "boundary": [list(row) for row in boundary],
        "goal_pairs": [list(row) for row in goals],
        "demand": None,
        "junction_component_count": 1,
        "resource_columns": list(resources),
    })


def _replay_payload(
    replay: RootedEntryReplay, *, include_terms: bool,
) -> dict[str, object]:
    row: dict[str, object] = {
        "entry_id": replay.entry_id,
        "result_state_id": replay.result_state_id,
        "source_state_id": replay.source_state_id,
        "cone_id": replay.cone_id,
        "obligation_id": replay.obligation_id,
        "application_production_id": replay.application_production_id,
        "source_derivation_ids": list(replay.source_derivation_ids),
        "result_derivation_ids": list(replay.result_derivation_ids),
        "demand_column": replay.demand_term.column,
        "source_term_count": len(replay.source_terms),
        "source_boundary_entries": [list(value)
                                    for value in replay.source_boundary_entries],
        "source_goal_pairs": [list(value)
                              for value in replay.source_goal_pairs],
        "source_resource_columns": list(replay.source_resource_columns),
        "result_term_count": len(replay.result_terms),
        "goal_pair": list(replay.goal_pair),
        "relative_boundary": [list(value)
                              for value in replay.relative_boundary],
        "resource_columns": list(replay.resource_columns),
        "relative_equations_checked": replay.relative_equations_checked,
        "replay_sha256": replay.replay_sha256,
    }
    row["result_terms"] = (
        [value.to_data() for value in replay.result_terms]
        if include_terms else []
    )
    return row


@lru_cache(maxsize=1)
def compile_replay_atlas() -> ReplayAtlas:
    fixture, profiles = _fixture()
    by_key = fixture.term_by_key
    operations = fixture.operation_by_id
    root = _literal_coordinate_root(fixture)
    _require(term_columns(root) == ROOT_COLUMNS,
             "coordinate-control root columns changed")
    root_target = term_sum(root)

    profile_terms = [tuple(sorted(
        (by_key[_term_key(value)] for value in profile["exact_terms"]),
        key=lambda row: row.term_key,
    )) for profile in profiles]
    common_counter = Counter(row.term_key for row in profile_terms[0])
    for rows in profile_terms[1:]:
        common_counter &= Counter(row.term_key for row in rows)
    common_keys = tuple(common_counter.elements())
    k21 = tuple(sorted((by_key[key] for key in common_keys),
                       key=lambda row: row.term_key))
    _require(len(k21) == 21 and _term_digest(k21) == EXPECTED_K21_SHA256,
             "five-entry common spine changed")
    anchor = set(fixed_anchor().indices)
    _require(sum(row.column in anchor and row.spatial_class == "pure"
                 for row in k21) == 7
             and sum(row.flexible and row.spatial_class == "margin"
                     and row.profile == "111" for row in k21) == 14,
             "K21 is not anchor7 plus fourteen flexible margins")

    entries = []
    patches = []
    factorizations = []
    diamonds = []
    root_keys = {row.term_key for row in root}
    primitive_by_goal = {
        operation.goal_pair: operation
        for operation in fixture.operations
        if operation.kind == "primitive_open"
    }
    for ordinal, (profile, result_terms) in enumerate(zip(
        profiles, profile_terms,
    )):
        context = tuple(profile["derivation_contexts"][0])
        _require(len(context) == 4,
                 "Plan-16 entry context is not three prefix plus application")
        (result, boundary, goals, resources, source, source_boundary,
         source_goals, source_resources) = _replay_context(
            root, context, operations,
        )
        expected_result = str(profile["state_id"])
        expected_source = str(profile["source_state_ids"][0])
        _require(result == result_terms
                 and boundary == _sparse(profile["boundary_entries"])
                 and goals == (tuple(profile["exact_goal_pairs"][0]),)
                 and resources == tuple(profile["resource_columns"])
                 and _state_id(result, boundary, goals, context, resources)
                 == expected_result
                 and _state_id(
                     source, source_boundary, source_goals,
                     context[:3], source_resources,
                 ) == expected_source,
                 "compact rooted derivation does not replay a Plan-16 state")
        demand = by_key[_term_key(profile["demand_terms"][0])]
        entry_id = stable_digest({
            "schema": "plan17_rooted_entry_replay_v1",
            "result_state_id": expected_result,
            "context": list(context),
        })
        replay_base = {
            "schema": "plan17_rooted_entry_replay_v1",
            "entry_id": entry_id,
            "source_state_id": expected_source,
            "result_state_id": expected_result,
            "source_terms": [_term_payload(row) for row in source],
            "source_boundary": [list(row) for row in source_boundary],
            "source_goal_pairs": [list(row) for row in source_goals],
            "source_resources": list(source_resources),
            "terms": [_term_payload(row) for row in result],
            "boundary": [list(row) for row in boundary],
            "goal_pair": list(goals[0]),
            "resources": list(resources),
            "context": list(context),
        }
        replay = RootedEntryReplay(
            entry_id, expected_result, expected_source,
            str(profile["demand_cone_ids"][0]),
            str(profile["obligation_ids"][0]),
            str(profile["application_production_ids"][0]),
            context[:3], context, demand, source, source_boundary,
            source_goals, source_resources, result, root_target,
            boundary, goals[0], resources, True, True, 729,
            stable_digest(replay_base),
        )
        entries.append(replay)

        result_keys = {row.term_key for row in result}
        missing_keys = root_keys - result_keys
        added_keys = result_keys - root_keys
        _require(len(missing_keys) == 2 and len(added_keys) == 4,
                 "entry is not a two-singleton to four-term refinement")
        missing = tuple(sorted((by_key[key] for key in missing_keys),
                               key=lambda row: row.term_key))
        refinement = tuple(sorted((by_key[key] for key in added_keys),
                                  key=lambda row: row.term_key))
        goal_pair = goals[0]
        primitive = primitive_by_goal[goal_pair]
        _require(len(primitive.required_terms) == 2
                 and len(primitive.produced_terms) == 1,
                 "primitive seed operation has the wrong arity")
        seed = primitive.produced_terms[0]
        _require(seed.column == SEED_BY_GOAL_PAIR[goal_pair]
                 and missing == primitive.required_terms
                 and primitive.boundary_entries == add_sparse(
                     seed.entries,
                     *(negate_sparse(row.entries) for row in missing),
                 )
                 and term_sum(refinement) == seed.entries,
                 "four-term refinement does not sum to its primitive seed")
        factorization_base = {
            "schema": "plan17_seed_factorization_v1",
            "entry_id": entry_id,
            "source": [_term_payload(row) for row in missing],
            "seed": _term_payload(seed),
            "refinement": [_term_payload(row) for row in refinement],
        }
        factorization_id = stable_digest(factorization_base)
        five_terms = refinement + (seed,)
        factorization = SeedFactorization(
            factorization_id, entry_id, goal_pair, missing, seed, refinement,
            add_sparse(seed.entries, *(negate_sparse(row.entries)
                                       for row in missing)),
            _rank(refinement), _rank(five_terms),
            _minimal_circuit(five_terms), 729,
            stable_digest({**factorization_base, "diagnostic": {
                "refinement_rank": _rank(refinement),
                "relation_rank": _rank(five_terms),
                "minimal_circuit": _minimal_circuit(five_terms),
            }}),
        )
        factorizations.append(factorization)

        patch_terms = tuple(sorted(
            (row for row in result if row.term_key not in common_keys),
            key=lambda row: row.term_key,
        ))
        spatial = tuple(sorted(Counter(
            row.spatial_class for row in patch_terms
        ).items()))
        flexibility = tuple(sorted(Counter(
            "flexible" if row.flexible else "core" for row in patch_terms
        ).items()))
        _require(spatial == (("junction", 3), ("margin", 4))
                 and flexibility == (("core", 4), ("flexible", 3)),
                 "seven-term patch typing changed")
        patch_base = {
            "schema": "plan17_rooted_patch_v1",
            "entry_id": entry_id,
            "k21": [_term_payload(row) for row in k21],
            "patch": [_term_payload(row) for row in patch_terms],
            "missing": [_term_payload(row) for row in missing],
            "seed": _term_payload(seed),
            "demand": _term_payload(demand),
        }
        patch_id = stable_digest(patch_base)
        patches.append(RootedPatch(
            patch_id, entry_id, k21, patch_terms, missing, seed, demand,
            spatial, flexibility,
            stable_digest({**patch_base, "typing": [spatial, flexibility]}),
        ))

        primitive_terms = tuple(sorted(
            tuple(row for row in root if row.term_key not in missing_keys)
            + (seed,), key=lambda row: row.term_key,
        ))
        short_resources = primitive.resource_columns
        long_resources = tuple(sorted(set(resources) | {seed.column}))
        collapse_id = stable_digest({
            "schema": "plan17_factorization_collapse_operation_v1",
            "factorization_id": factorization_id,
            "required": [_term_payload(row) for row in refinement],
            "produced": _term_payload(seed),
        })
        diamond_base = {
            "schema": "plan17_derivation_diamond_v1",
            "entry_id": entry_id,
            "primitive_state": [_term_payload(row) for row in primitive_terms],
            "short": [primitive.production_id],
            "long": list(context) + [collapse_id],
            "short_resources": list(short_resources),
            "long_resources": list(long_resources),
        }
        diamond_id = stable_digest(diamond_base)
        diamonds.append(DerivationDiamond(
            diamond_id, entry_id, primitive_terms,
            factorization.boundary_entries, goal_pair,
            (primitive.production_id,), context + (collapse_id,),
            short_resources, long_resources, True, False,
            stable_digest({**diamond_base, "q_eq_equal": True,
                           "q_app_equal": False}),
        ))

    # A flip compares exactly the paired factorizations of one seed.
    flips = []
    grouped: dict[TermKey, list[SeedFactorization]] = {}
    for factorization in factorizations:
        grouped.setdefault(factorization.seed_term.term_key, []).append(
            factorization
        )
    for rows in sorted(grouped.values(),
                       key=lambda values: values[0].seed_term.term_key):
        if len(rows) != 2:
            continue
        left, right = sorted(rows, key=lambda row: row.factorization_id)
        common_keys = ({row.term_key for row in left.refinement_terms}
                       & {row.term_key for row in right.refinement_terms})
        common = tuple(sorted((fixture.term_by_key[key]
                               for key in common_keys),
                              key=lambda row: row.term_key))
        left_only = tuple(row for row in left.refinement_terms
                          if row.term_key not in common_keys)
        right_only = tuple(row for row in right.refinement_terms
                           if row.term_key not in common_keys)
        four = left_only + right_only
        flip_base = {
            "schema": "plan17_factorization_flip_v1",
            "left_entry_id": left.entry_id,
            "right_entry_id": right.entry_id,
            "common": [_term_payload(row) for row in common],
            "left": [_term_payload(row) for row in left_only],
            "right": [_term_payload(row) for row in right_only],
        }
        flip_id = stable_digest(flip_base)
        flips.append(FactorizationFlip(
            flip_id, left.entry_id, right.entry_id, common,
            left_only, right_only, _rank(four), _minimal_circuit(four), 729,
            stable_digest({**flip_base, "relation_rank": _rank(four),
                           "minimal_circuit": _minimal_circuit(four)}),
        ))
    _require(len(flips) == 2, "known entry pairs did not yield two flips")

    entries = tuple(sorted(entries, key=lambda row: row.entry_id))
    patches = tuple(sorted(patches, key=lambda row: row.entry_id))
    factorizations = tuple(sorted(factorizations,
                                  key=lambda row: row.entry_id))
    flips = tuple(sorted(flips, key=lambda row: row.flip_id))
    diamonds = tuple(sorted(diamonds, key=lambda row: row.entry_id))
    atlas_payload = {
        "schema": "plan17_replay_atlas_v1",
        "root": [_term_payload(row) for row in root],
        "k21": [_term_payload(row) for row in k21],
        "fixture_sha256": fixture.fixture_sha256,
        "entry_sha256": [row.replay_sha256 for row in entries],
        "patch_sha256": [row.patch_sha256 for row in patches],
        "factorization_sha256": [row.factorization_sha256
                                  for row in factorizations],
        "flip_sha256": [row.flip_sha256 for row in flips],
        "diamond_sha256": [row.diamond_sha256 for row in diamonds],
    }
    return ReplayAtlas(
        root, k21, fixture, entries, patches, factorizations, flips,
        diamonds, stable_digest(atlas_payload),
    )


def verify_replay_atlas(atlas: ReplayAtlas | None = None) -> bool:
    """Replay the atlas from literal operations, not its acceptance flags."""

    atlas = compile_replay_atlas() if atlas is None else atlas
    try:
        expected_fixture, profiles = _fixture()
        _require(atlas.fixture == expected_fixture,
                 "atlas fixture differs from its embedded literal source")
        endpoint_keys = {
            term.term_key
            for operation in atlas.fixture.operations
            for term in operation.required_terms + operation.produced_terms
        }
        _require(endpoint_keys <= set(atlas.fixture.term_by_key),
                 "operation endpoint lacks a literal factor witness")
        _require(atlas.root_terms == _literal_coordinate_root(atlas.fixture),
                 "atlas root differs from the exact coordinate control")
        root_target = term_sum(atlas.root_terms)

        common = Counter(row.term_key for row in atlas.entries[0].result_terms)
        for entry in atlas.entries[1:]:
            common &= Counter(row.term_key for row in entry.result_terms)
        expected_k21 = tuple(sorted(
            (atlas.fixture.term_by_key[key] for key in common.elements()),
            key=lambda row: row.term_key,
        ))
        _require(atlas.k21_terms == expected_k21
                 and len(expected_k21) == 21
                 and _term_digest(expected_k21) == EXPECTED_K21_SHA256,
                 "atlas K21 is not the signed-multiset intersection")

        operations = atlas.fixture.operation_by_id
        profiles_by_state = {str(row["state_id"]): row for row in profiles}
        factors_by_entry = {row.entry_id: row
                            for row in atlas.factorizations}
        patches_by_entry = {row.entry_id: row for row in atlas.patches}
        diamonds_by_entry = {row.entry_id: row for row in atlas.diamonds}
        entry_ids = {row.entry_id for row in atlas.entries}
        _require(set(factors_by_entry) == set(patches_by_entry)
                 == set(diamonds_by_entry) == entry_ids,
                 "atlas child records do not bind the five entries")
        root_keys = {row.term_key for row in atlas.root_terms}
        k21_keys = Counter(row.term_key for row in atlas.k21_terms)

        for entry in atlas.entries:
            profile = profiles_by_state[entry.result_state_id]
            context = entry.result_derivation_ids
            (result, boundary, goals, resources, source, source_boundary,
             source_goals, source_resources) = _replay_context(
                atlas.root_terms, context, operations,
            )
            _require(entry.source_derivation_ids == context[:3]
                     and entry.entry_id == stable_digest({
                         "schema": "plan17_rooted_entry_replay_v1",
                         "result_state_id": entry.result_state_id,
                         "context": list(context),
                     })
                     and entry.application_production_id == context[-1]
                     and entry.application_production_id
                     == str(profile["application_production_ids"][0])
                     and entry.cone_id == str(profile["demand_cone_ids"][0])
                     and entry.obligation_id == str(profile["obligation_ids"][0])
                     and result == entry.result_terms
                     and source == entry.source_terms
                     and source_boundary == entry.source_boundary_entries
                     and source_goals == entry.source_goal_pairs
                     and source_resources == entry.source_resource_columns
                     and boundary == entry.relative_boundary
                     and goals == (entry.goal_pair,)
                     and resources == entry.resource_columns
                     and entry.root_target_entries == root_target
                     and add_sparse(term_sum(result), negate_sparse(root_target))
                     == boundary
                     and _state_id(result, boundary, goals, context, resources)
                     == entry.result_state_id
                     and _state_id(source, source_boundary, source_goals,
                                   context[:3], source_resources)
                     == entry.source_state_id,
                     "entry failed literal prefix/application replay")
            application = operations[entry.application_production_id]
            _require(entry.demand_term in application.produced_terms
                     and entry.demand_term not in application.required_terms,
                     "entry demand is not created by its bound application")
            replay_base = {
                "schema": "plan17_rooted_entry_replay_v1",
                "entry_id": entry.entry_id,
                "source_state_id": entry.source_state_id,
                "result_state_id": entry.result_state_id,
                "source_terms": [_term_payload(row) for row in source],
                "source_boundary": [list(row) for row in source_boundary],
                "source_goal_pairs": [list(row) for row in source_goals],
                "source_resources": list(source_resources),
                "terms": [_term_payload(row) for row in result],
                "boundary": [list(row) for row in boundary],
                "goal_pair": list(entry.goal_pair),
                "resources": list(resources),
                "context": list(context),
            }
            _require(entry.replay_sha256 == stable_digest(replay_base),
                     "entry replay digest does not bind its literal ledger")

            result_keys = {row.term_key for row in result}
            missing_keys = root_keys - result_keys
            added_keys = result_keys - root_keys
            factorization = factors_by_entry[entry.entry_id]
            missing = tuple(sorted(
                (atlas.fixture.term_by_key[key] for key in missing_keys),
                key=lambda row: row.term_key,
            ))
            refinement = tuple(sorted(
                (atlas.fixture.term_by_key[key] for key in added_keys),
                key=lambda row: row.term_key,
            ))
            primitive = next(
                row for row in atlas.fixture.operations
                if row.kind == "primitive_open"
                and row.goal_pair == entry.goal_pair
            )
            seed = primitive.produced_terms[0]
            _require(len(missing_keys) == 2 and len(added_keys) == 4
                     and missing == factorization.source_singletons
                     == primitive.required_terms
                     and refinement == factorization.refinement_terms
                     and seed == factorization.seed_term
                     and factorization.goal_pair == entry.goal_pair
                     and factorization.boundary_entries
                     == primitive.boundary_entries == boundary
                     and term_sum(refinement) == seed.entries
                     and factorization.refinement_rank == _rank(refinement)
                     and factorization.relation_rank
                     == _rank(refinement + (seed,))
                     and factorization.minimal_circuit
                     == _minimal_circuit(refinement + (seed,)),
                     "entry factorization is not its exact root difference")
            factorization_base = {
                "schema": "plan17_seed_factorization_v1",
                "entry_id": entry.entry_id,
                "source": [_term_payload(row) for row in missing],
                "seed": _term_payload(seed),
                "refinement": [_term_payload(row) for row in refinement],
            }
            _require(factorization.factorization_id
                     == stable_digest(factorization_base)
                     and factorization.factorization_sha256 == stable_digest({
                         **factorization_base, "diagnostic": {
                             "refinement_rank": factorization.refinement_rank,
                             "relation_rank": factorization.relation_rank,
                             "minimal_circuit": factorization.minimal_circuit,
                         },
                     }), "factorization digest does not bind its relation")

            patch = patches_by_entry[entry.entry_id]
            patch_terms = tuple(sorted(
                (row for row in result
                 if k21_keys[row.term_key] == 0),
                key=lambda row: row.term_key,
            ))
            spatial = tuple(sorted(Counter(
                row.spatial_class for row in patch_terms
            ).items()))
            flexibility = tuple(sorted(Counter(
                "flexible" if row.flexible else "core"
                for row in patch_terms
            ).items()))
            _require(patch.k21_terms == atlas.k21_terms
                     and patch.patch_terms == patch_terms
                     and patch.missing_singletons == missing
                     and patch.seed_term == seed
                     and patch.demand_term == entry.demand_term
                     and patch.spatial_inventory == spatial
                     and patch.flexibility_inventory == flexibility,
                     "rooted seven-term patch does not replay")
            patch_base = {
                "schema": "plan17_rooted_patch_v1",
                "entry_id": entry.entry_id,
                "k21": [_term_payload(row) for row in atlas.k21_terms],
                "patch": [_term_payload(row) for row in patch_terms],
                "missing": [_term_payload(row) for row in missing],
                "seed": _term_payload(seed),
                "demand": _term_payload(entry.demand_term),
            }
            _require(patch.patch_id == stable_digest(patch_base)
                     and patch.patch_sha256 == stable_digest({
                         **patch_base,
                         "typing": [spatial, flexibility],
                     }), "patch digest does not bind its exact split")

            diamond = diamonds_by_entry[entry.entry_id]
            primitive_terms = tuple(sorted(
                tuple(row for row in atlas.root_terms
                      if row.term_key not in missing_keys) + (seed,),
                key=lambda row: row.term_key,
            ))
            collapse_id = stable_digest({
                "schema": "plan17_factorization_collapse_operation_v1",
                "factorization_id": factorization.factorization_id,
                "required": [_term_payload(row) for row in refinement],
                "produced": _term_payload(seed),
            })
            _require(diamond.primitive_state_terms == primitive_terms
                     and term_sum(primitive_terms)
                     == add_sparse(root_target, boundary)
                     and diamond.relative_boundary == boundary
                     and diamond.goal_pair == entry.goal_pair
                     and diamond.short_operation_ids
                     == (primitive.production_id,)
                     and diamond.long_operation_ids == context + (collapse_id,)
                     and diamond.short_resource_columns
                     == primitive.resource_columns
                     and diamond.long_resource_columns
                     == tuple(sorted(set(resources) | {seed.column}))
                     and diamond.q_eq_equal is True
                     and diamond.q_app_equal is False,
                     "short/long derivation diamond lost an exact ledger")
            diamond_base = {
                "schema": "plan17_derivation_diamond_v1",
                "entry_id": entry.entry_id,
                "primitive_state": [_term_payload(row)
                                    for row in primitive_terms],
                "short": [primitive.production_id],
                "long": list(context) + [collapse_id],
                "short_resources": list(primitive.resource_columns),
                "long_resources": list(diamond.long_resource_columns),
            }
            _require(diamond.diamond_id == stable_digest(diamond_base)
                     and diamond.diamond_sha256 == stable_digest({
                         **diamond_base,
                         "q_eq_equal": True,
                         "q_app_equal": False,
                     }), "diamond digest does not bind both exact histories")

        for flip in atlas.flips:
            left = factors_by_entry[flip.left_entry_id]
            right = factors_by_entry[flip.right_entry_id]
            shared = ({row.term_key for row in left.refinement_terms}
                      & {row.term_key for row in right.refinement_terms})
            common_terms = tuple(sorted(
                (atlas.fixture.term_by_key[key] for key in shared),
                key=lambda row: row.term_key,
            ))
            left_only = tuple(row for row in left.refinement_terms
                              if row.term_key not in shared)
            right_only = tuple(row for row in right.refinement_terms
                               if row.term_key not in shared)
            relation = left_only + right_only
            _require(left.seed_term == right.seed_term
                     and flip.common_terms == common_terms
                     and flip.left_terms == left_only
                     and flip.right_terms == right_only
                     and term_sum(left_only) == term_sum(right_only)
                     and flip.relation_rank == _rank(relation)
                     and flip.minimal_circuit == _minimal_circuit(relation),
                     "factorization flip does not derive from its parents")
            flip_base = {
                "schema": "plan17_factorization_flip_v1",
                "left_entry_id": left.entry_id,
                "right_entry_id": right.entry_id,
                "common": [_term_payload(row) for row in common_terms],
                "left": [_term_payload(row) for row in left_only],
                "right": [_term_payload(row) for row in right_only],
            }
            _require(flip.flip_id == stable_digest(flip_base)
                     and flip.flip_sha256 == stable_digest({
                         **flip_base,
                         "relation_rank": flip.relation_rank,
                         "minimal_circuit": flip.minimal_circuit,
                     }), "flip digest does not bind its exact parent relation")

        atlas_payload = {
            "schema": "plan17_replay_atlas_v1",
            "root": [_term_payload(row) for row in atlas.root_terms],
            "k21": [_term_payload(row) for row in atlas.k21_terms],
            "fixture_sha256": atlas.fixture.fixture_sha256,
            "entry_sha256": [row.replay_sha256 for row in atlas.entries],
            "patch_sha256": [row.patch_sha256 for row in atlas.patches],
            "factorization_sha256": [row.factorization_sha256
                                      for row in atlas.factorizations],
            "flip_sha256": [row.flip_sha256 for row in atlas.flips],
            "diamond_sha256": [row.diamond_sha256 for row in atlas.diamonds],
        }
        _require(atlas.atlas_sha256 == stable_digest(atlas_payload),
                 "atlas digest does not bind its exact children")
        return True
    except (KeyError, StopIteration, TypeError, ValueError):
        return False


def reconcile_profiles(payload: Mapping[str, object]) -> dict[str, object]:
    """Compare a caller-supplied Plan-16 entry payload without producing it."""

    rows = payload.get("entry_seed_profiles")
    supplied_digest = payload.get("entry_seed_profile_set_sha256")
    _require(type(rows) is list and supplied_digest == EXPECTED_PROFILE_SET_SHA256,
             "external Plan-16 profile payload has the wrong identity")
    raw = load_literal_fixture()
    fields = (
        "state_id", "source_state_ids", "application_production_ids",
        "obligation_ids", "demand_cone_ids", "demand_terms",
        "boundary_entries", "exact_goal_pairs", "resource_columns",
        "exact_terms", "derivation_contexts", "seed_profile_sha256",
    )

    def json_value(value: object) -> object:
        if type(value) in {tuple, list}:
            return [json_value(row) for row in value]  # type: ignore[arg-type]
        if type(value) is dict:
            return {str(key): json_value(row)
                    for key, row in value.items()}  # type: ignore[union-attr]
        return value

    def projection(row: object) -> dict[str, object]:
        _require(isinstance(row, Mapping)
                 and all(field in row for field in fields),
                 "external Plan-16 profile lacks a compact replay field")
        return {field: json_value(row[field]) for field in fields}

    supplied = tuple(sorted(
        (projection(row) for row in rows), key=lambda row: str(row["state_id"]),
    ))
    expected = tuple(sorted(
        (projection(row) for row in raw["profiles"]),
        key=lambda row: str(row["state_id"]),
    ))
    _require(supplied == expected,
             "external Plan-16 profiles differ from the literal replay fixture")
    atlas = compile_replay_atlas()
    supplied_states = tuple(str(row["state_id"]) for row in supplied)
    return {
        "status": "matched",
        "profile_set_sha256": supplied_digest,
        "state_ids": list(supplied_states),
        "replay_atlas_sha256": atlas.atlas_sha256,
        "producer_started": False,
    }


def replay_report(*, include_rows: bool = False) -> dict[str, object]:
    atlas = compile_replay_atlas()
    payload = {
        "kind": "plan17_rooted_seed_factorization_replay",
        "status": "complete",
        "fixture_sha256": atlas.fixture.fixture_sha256,
        "inherited_profile_set_sha256": (
            atlas.fixture.profile_set_sha256
        ),
        "root_term_count": len(atlas.root_terms),
        "k21_term_count": len(atlas.k21_terms),
        "k21_sha256": _term_digest(atlas.k21_terms),
        "entry_count": len(atlas.entries),
        "seed_count": len({row.seed_term.term_key
                           for row in atlas.factorizations}),
        "factorization_count": len(atlas.factorizations),
        "flip_count": len(atlas.flips),
        "diamond_count": len(atlas.diamonds),
        "factorization_minimal_circuit_count": sum(
            row.minimal_circuit for row in atlas.factorizations
        ),
        "flip_minimal_circuit_count": sum(
            row.minimal_circuit for row in atlas.flips
        ),
        "all_relative_equations_checked": all(
            row.relative_equations_checked == 729 for row in atlas.entries
        ),
        "all_seed_identities_checked": all(
            row.equations_checked == 729 for row in atlas.factorizations
        ),
        "all_flip_identities_checked": all(
            row.equations_checked == 729 for row in atlas.flips
        ),
        "collapsed_state_term_count": 25,
        "collapsed_state_deficit": 1,
        "collapsed_states_are_open": True,
        "rank23_algorithm_claimed": False,
        "producer_started": False,
        "atlas_sha256": atlas.atlas_sha256,
        "entries": ([_replay_payload(row, include_terms=include_rows)
                     for row in atlas.entries] if include_rows else []),
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


__all__ = [
    "EXPECTED_K21_SHA256", "EXPECTED_PROFILE_SET_SHA256",
    "Plan17ReplayError", "ROOT_COLUMNS", "SEED_BY_GOAL_PAIR",
    "compile_replay_atlas", "reconcile_profiles", "replay_report",
    "peel_rooted_entry_step", "rooted_entry_step_ledgers",
    "verify_replay_atlas",
]
