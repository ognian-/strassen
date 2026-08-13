#!/usr/bin/env python3
"""Exact factorization flips and bounded occurrence-causal seed fibres.

This module is intentionally smaller than a coordinate-chart engine.  Its
states are presentations of one fixed primitive seed.  They retain literal
signed rank-one terms, occurrence causality, named transport companion ports,
and operation history.  Exact equality can therefore discover a move without
silently granting coordinate applicability.

The expensive rooted replay is imported only by :func:`compile_factorization_atlas`.
All lower-level functions accept explicit records and are cheap to mutation
test.  A cap produces an inclusive first-unvisited cursor; no capped campaign
authorizes a component cut or an absence statement.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product
from typing import Iterable, Mapping, Sequence

from plan14_records import SparseEntries, add_sparse, negate_sparse
from plan17_records import (
    FactorizationFlip, ReplayAtlas, SeedFactorization, TermKey, TermWitness,
    term_sum,
)
from u3_branch import stable_digest


MAX_LOCAL_RADIUS = 3
MAX_PRESENTATION_COST = 6
MAX_JUNCTION_TERMS = 4
MAX_FIBER_STATES = 100_000
MAX_TRANSITION_REPLAYS = 500_000
MAX_THIRD_ARM_CHECKS = 100_000
DEFAULT_FIBER_STATES = MAX_FIBER_STATES
DEFAULT_TRANSITION_REPLAYS = MAX_TRANSITION_REPLAYS


class Plan17FactorizationError(ValueError):
    """An exact local move, fibre state, or finite cursor is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan17FactorizationError(message)


def _valid_id(value: object) -> bool:
    return (type(value) is str and len(value) == 64
            and all(character in "0123456789abcdef" for character in value))


def _term_data(term: TermKey) -> list[object]:
    return [term[0], [list(row) for row in term[1]]]


def _terms_data(terms: Iterable[TermKey]) -> list[object]:
    return [_term_data(row) for row in terms]


def _canonical_witnesses(
    values: Iterable[TermWitness],
) -> tuple[TermWitness, ...]:
    rows = tuple(sorted(values, key=lambda row: row.term_key))
    _require(len({row.term_key for row in rows}) == len(rows)
             and len({row.column for row in rows}) == len(rows),
             "a fibre side repeats an exact term or support column")
    return rows


def _canonical_candidates(
    values: Iterable[TermWitness],
) -> tuple[TermWitness, ...]:
    """Canonicalize a signing shell without conflating support and term.

    A dictionary column specifies three factor *supports*.  Different exact
    unit signings of those supports are different literal rank-one terms, so
    a completion shell may lawfully contain several witnesses at one column.
    A presentation side, by contrast, still goes through
    :func:`_canonical_witnesses` and may use a support column only once.
    """

    rows = tuple(sorted(values, key=lambda row: row.term_key))
    _require(len({row.term_key for row in rows}) == len(rows),
             "a completion shell repeats an exact signed term")
    return rows


def _witness_digest(
    column: int, entries: SparseEntries, factors: tuple[tuple[int, ...], ...],
    spatial: str, profile: str, flexible: bool,
) -> str:
    return stable_digest({
        "schema": "plan17_literal_term_witness_v1",
        "column": column,
        "entries": [list(row) for row in entries],
        "factors": [list(row) for row in factors],
        "spatial_class": spatial,
        "profile": profile,
        "flexible": flexible,
    })


def _term_witness_from_exact(term: object) -> TermWitness:
    """Convert one oriented presentation endpoint to its live operand."""

    from u3_anchor import spatial_class
    from u3_compiler import compile_columns
    from u3_flexible_lift import FLEXIBLE_PROFILES
    from u3_plan15_grammar import actual_term_key

    column, entries = actual_term_key(term)
    factors = tuple(tuple(row) for row in getattr(term, "factors"))
    record = compile_columns()[column]
    spatial = spatial_class(record)
    flexible = record.profile in FLEXIBLE_PROFILES
    return TermWitness(
        column, entries, factors, spatial, record.profile, flexible,
        _witness_digest(column, entries, factors, spatial, record.profile,
                        flexible),
    )


def _negate_witness(term: TermWitness) -> TermWitness:
    factors = (
        tuple(-value for value in term.factors[0]),
        term.factors[1], term.factors[2],
    )
    entries = negate_sparse(term.entries)
    return TermWitness(
        term.column, entries, factors, term.spatial_class, term.profile,
        term.flexible,
        _witness_digest(term.column, entries, factors, term.spatial_class,
                        term.profile, term.flexible),
    )


def _normalize_additive_side(
    values: Sequence[TermWitness],
) -> tuple[TermWitness, ...] | None:
    """Cancel literal ``t + (-t)`` pairs on one side of an equality.

    ``None`` denotes a remaining repeated support column.  Such a formal
    coefficient-two expression is a valid tensor equation but is not a
    support presentation in the bounded fiber chart.
    """

    pending: dict[TermKey, list[TermWitness]] = defaultdict(list)
    for row in values:
        inverse = (row.column, negate_sparse(row.entries))
        if pending.get(inverse):
            pending[inverse].pop()
            if not pending[inverse]:
                del pending[inverse]
        else:
            pending[row.term_key].append(row)
    rows = tuple(sorted(
        (row for bucket in pending.values() for row in bucket),
        key=lambda row: row.term_key,
    ))
    if len({row.column for row in rows}) != len(rows):
        return None
    return rows


def _counter(values: Iterable[TermWitness]) -> Counter[TermKey]:
    return Counter(row.term_key for row in values)


def _subtract_witnesses(
    live: Sequence[TermWitness], required: Sequence[TermWitness],
) -> tuple[TermWitness, ...] | None:
    """Remove a literal multiset side without weakening to support equality."""

    counts = _counter(live)
    needed = _counter(required)
    if any(counts[key] < count for key, count in needed.items()):
        return None
    for key, count in needed.items():
        counts[key] -= count
    by_key = {row.term_key: row for row in live}
    return tuple(
        by_key[key] for key in sorted(counts)
        for _ in range(counts[key])
    )


@dataclass(frozen=True, slots=True)
class FiberMove:
    """One exact local arrow with an explicit reverse authority."""

    move_id: str
    kind: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    boundary_entries: SparseEntries
    goal_pair: tuple[int, int] | None
    reverse_authority: str
    provenance_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        _require(_valid_id(self.move_id)
                 and self.kind in {
                     "factorization_collapse", "factorization_expansion",
                     "factorization_flip", "relative_exchange",
                     "targeted_zero_relation",
                     "open_forward", "stored_open_peel",
                 }, "fibre move identity or kind is malformed")
        required = _canonical_witnesses(self.required_terms)
        produced = _canonical_witnesses(self.produced_terms)
        _require(required and produced,
                 "fibre move has an empty exact side")
        expected = add_sparse(
            *(row.entries for row in produced),
            *(negate_sparse(row.entries) for row in required),
        )
        _require(expected == self.boundary_entries,
                 "fibre move boundary does not replay")
        _require(self.reverse_authority in {
                     "zero_relation_both_orientations",
                     "same_boundary_relative_exchange",
                     "forward_only_open",
                     "stored_derivation_edge_only",
                 }, "fibre move has unknown reverse authority")
        if self.reverse_authority in {
            "zero_relation_both_orientations",
            "same_boundary_relative_exchange",
        }:
            _require(not self.boundary_entries and self.goal_pair is None,
                     "reversible equality is not goal-neutral and zero-boundary")
        if self.reverse_authority == "forward_only_open":
            _require(bool(self.boundary_entries) and self.goal_pair is not None,
                     "open forward move lacks its boundary or goal token")
        if self.reverse_authority == "stored_derivation_edge_only":
            _require(self.goal_pair is not None,
                     "stored open peel lacks its restored goal token")
        _require(self.provenance_ids
                 == tuple(sorted(set(self.provenance_ids)))
                 and bool(self.provenance_ids),
                 "fibre move provenance is empty or noncanonical")

    @property
    def cost_change(self) -> int:
        return len(self.produced_terms) - len(self.required_terms)

    @property
    def is_zero_relation(self) -> bool:
        return not self.boundary_entries and self.goal_pair is None

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        return {
            "move_id": self.move_id,
            "kind": self.kind,
            "source_cost": len(self.required_terms),
            "target_cost": len(self.produced_terms),
            "cost_change": self.cost_change,
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pair": None if self.goal_pair is None else list(self.goal_pair),
            "reverse_authority": self.reverse_authority,
            "provenance_ids": list(self.provenance_ids),
            "required_terms": (_terms_data(row.term_key
                                            for row in self.required_terms)
                               if include_terms else []),
            "produced_terms": (_terms_data(row.term_key
                                            for row in self.produced_terms)
                               if include_terms else []),
        }


def _move_id(
    kind: str, required: Sequence[TermWitness],
    produced: Sequence[TermWitness], provenance: Sequence[str],
) -> str:
    return stable_digest({
        "schema": "plan17_exact_fiber_move_v1",
        "kind": kind,
        "required": _terms_data(row.term_key for row in required),
        "produced": _terms_data(row.term_key for row in produced),
        "provenance": list(provenance),
    })


def _zero_move(
    kind: str, required: Sequence[TermWitness],
    produced: Sequence[TermWitness], provenance: Sequence[str],
    *, relative: bool = False,
) -> FiberMove:
    required_rows = _canonical_witnesses(required)
    produced_rows = _canonical_witnesses(produced)
    _require(term_sum(required_rows) == term_sum(produced_rows),
             "claimed local equality is not coefficientwise zero")
    authority = ("same_boundary_relative_exchange" if relative
                 else "zero_relation_both_orientations")
    return FiberMove(
        _move_id(kind, required_rows, produced_rows, provenance), kind,
        required_rows, produced_rows, (), None, authority,
        tuple(sorted(set(provenance))),
    )


def reverse_fiber_move(
    move: FiberMove, *,
    stored_predecessor: "Plan17FiberState | None" = None,
    stored_result: "Plan17FiberState | None" = None,
) -> FiberMove:
    """Reverse an equality, or a particular stored open derivation edge.

    A generic nonzero-boundary open arrow is deliberately rejected.  A
    caller peeling a recorded edge must supply the exact predecessor ID; its
    boundary and goal token are retained in the resulting proof-carrying
    reverse record.
    """

    if move.reverse_authority in {
        "zero_relation_both_orientations",
        "same_boundary_relative_exchange",
    }:
        kind = ("factorization_expansion"
                if move.kind == "factorization_collapse"
                else "factorization_collapse"
                if move.kind == "factorization_expansion"
                else move.kind)
        provenance = move.provenance_ids + (f"reverse:{move.move_id}",)
        return FiberMove(
            _move_id(kind, move.produced_terms, move.required_terms,
                     provenance), kind, move.produced_terms,
            move.required_terms, (), None, move.reverse_authority,
            tuple(sorted(set(provenance))),
        )
    _require(move.reverse_authority == "forward_only_open",
             "only a forward open edge can be peeled")
    _require(isinstance(stored_predecessor, Plan17FiberState)
             and isinstance(stored_result, Plan17FiberState),
             "generic reverse-open application is forbidden")
    replayed, reason = apply_fiber_move(stored_predecessor, move)
    _require(reason == "applied" and replayed == stored_result
             and stored_result.history[-1:] == (move.move_id,)
             and stored_result.local_radius
             == stored_predecessor.local_radius + 1,
             "open peel is not bound to the supplied predecessor edge")
    predecessor_id = stored_predecessor.state_id
    provenance = move.provenance_ids + (
        f"stored-predecessor:{predecessor_id}",
        f"stored-result:{stored_result.state_id}",
        f"reverse:{move.move_id}",
    )
    boundary = negate_sparse(move.boundary_entries)
    return FiberMove(
        _move_id("stored_open_peel", move.produced_terms,
                 move.required_terms, provenance),
        "stored_open_peel", move.produced_terms, move.required_terms,
        boundary, move.goal_pair, "stored_derivation_edge_only",
        tuple(sorted(set(provenance))),
    )


def same_boundary_relative_exchange(
    left_id: str, left_terms: Sequence[TermWitness],
    left_boundary: SparseEntries, left_goal_pair: tuple[int, int],
    right_id: str, right_terms: Sequence[TermWitness],
    right_boundary: SparseEntries, right_goal_pair: tuple[int, int],
) -> FiberMove:
    """Subtract two open presentations only under identical typed binding."""

    _require(left_boundary == right_boundary,
             "unequal-boundary open presentations cannot be exchanged")
    _require(left_goal_pair == right_goal_pair,
             "unequal-goal open presentations cannot be exchanged")
    left_counts, right_counts = _counter(left_terms), _counter(right_terms)
    for key in tuple(left_counts.keys() & right_counts.keys()):
        count = min(left_counts[key], right_counts[key])
        left_counts[key] -= count
        right_counts[key] -= count
    left_by_key = {row.term_key: row for row in left_terms}
    right_by_key = {row.term_key: row for row in right_terms}
    left = tuple(left_by_key[key] for key in sorted(left_counts)
                 for _ in range(left_counts[key]))
    right = tuple(right_by_key[key] for key in sorted(right_counts)
                  for _ in range(right_counts[key]))
    _require(left and right,
             "relative exchange canceled to a coherence-only identity")
    return _zero_move(
        "relative_exchange", left, right,
        (f"open:{left_id}", f"open:{right_id}"), relative=True,
    )


def _relative_arrow_exchange(
    left_id: str,
    left_source: Sequence[TermWitness],
    left_target: Sequence[TermWitness],
    left_boundary: SparseEntries,
    left_goal_pair: tuple[int, int],
    right_id: str,
    right_source: Sequence[TermWitness],
    right_target: Sequence[TermWitness],
    right_boundary: SparseEntries,
    right_goal_pair: tuple[int, int],
) -> FiberMove:
    """Subtract ``target-source`` arrows after literal side normalization."""

    _require(left_boundary == right_boundary,
             "unequal-boundary arrows cannot define a relative exchange")
    _require(left_goal_pair == right_goal_pair,
             "unequal-goal arrows cannot define a relative exchange")
    # target_L - source_L = target_R - source_R, hence
    # target_L + source_R = target_R + source_L.
    left = _normalize_additive_side(tuple(left_target) + tuple(right_source))
    right = _normalize_additive_side(tuple(right_target) + tuple(left_source))
    _require(left is not None and right is not None,
             "relative exchange has a repeated live support column")
    return same_boundary_relative_exchange(
        left_id, left, left_boundary, left_goal_pair,
        right_id, right, right_boundary, right_goal_pair,
    )


@dataclass(frozen=True, slots=True)
class RelativeExchangeObstruction:
    """Why one primitive/entry boundary did not yield a transport exchange."""

    entry_id: str
    factorization_id: str
    transport_id: str
    goal_agreement: bool
    boundary_agreement: bool
    correction_boundary: SparseEntries
    primitive_exchange_move_id: str | None
    entry_exchange_move_id: str | None
    disposition: str

    @property
    def obstruction_id(self) -> str:
        return stable_digest({
            "schema": "plan17_relative_exchange_obstruction_v1",
            "entry": self.entry_id,
            "factorization": self.factorization_id,
            "transport": self.transport_id,
            "goals": self.goal_agreement,
            "boundary": self.boundary_agreement,
            "correction": [list(row) for row in self.correction_boundary],
            "primitive_move": self.primitive_exchange_move_id,
            "entry_move": self.entry_exchange_move_id,
            "disposition": self.disposition,
        })

    def to_data(self) -> dict[str, object]:
        return {
            "obstruction_id": self.obstruction_id,
            "entry_id": self.entry_id,
            "factorization_id": self.factorization_id,
            "transport_id": self.transport_id,
            "goal_agreement": self.goal_agreement,
            "boundary_agreement": self.boundary_agreement,
            "correction_boundary": [list(row)
                                    for row in self.correction_boundary],
            "primitive_exchange_move_id": self.primitive_exchange_move_id,
            "entry_exchange_move_id": self.entry_exchange_move_id,
            "disposition": self.disposition,
        }


def compile_transport_relative_moves(
    replay_atlas: ReplayAtlas, transports: Sequence[object],
) -> tuple[tuple[FiberMove, ...],
           tuple[RelativeExchangeObstruction, ...]]:
    """Compile every lawful primitive/entry-vs-transport difference.

    The 480 factorization/transport comparisons are exhaustive.  A mismatch
    remains an exact correction-boundary record; it is never rounded into a
    zero relation.  For a match we independently derive both the local
    primitive comparison and the full root-relative entry comparison.  The
    latter can cancel context that the former cannot and is therefore not
    treated as redundant.
    """

    entries = {row.entry_id: row for row in replay_atlas.entries}
    moves: dict[str, FiberMove] = {}
    rows = []
    for factorization in sorted(
        replay_atlas.factorizations,
        key=lambda row: row.factorization_id,
    ):
        entry = entries[factorization.entry_id]
        for transport in sorted(transports,
                                key=lambda row: row.transport_id):
            boundary = tuple(transport.boundary_entries)
            correction = add_sparse(
                boundary, negate_sparse(factorization.boundary_entries),
            )
            goal_ok = tuple(transport.goal_pair) == factorization.goal_pair
            boundary_ok = not correction
            primitive_move = None
            entry_move = None
            if goal_ok and boundary_ok:
                source = tuple(_term_witness_from_exact(row)
                               for row in transport.source_terms)
                target = tuple(_term_witness_from_exact(row)
                               for row in transport.target_terms)
                failures = []
                try:
                    primitive_move = _relative_arrow_exchange(
                        f"primitive:{factorization.factorization_id}",
                        factorization.source_singletons,
                        (factorization.seed_term,),
                        factorization.boundary_entries,
                        factorization.goal_pair,
                        f"transport:{transport.transport_id}",
                        source, target, boundary, tuple(transport.goal_pair),
                    )
                    moves[primitive_move.move_id] = primitive_move
                except Plan17FactorizationError as exc:
                    failures.append("primitive:" + str(exc))
                try:
                    entry_move = _relative_arrow_exchange(
                        f"entry:{entry.entry_id}", replay_atlas.root_terms,
                        entry.result_terms, entry.relative_boundary,
                        entry.goal_pair,
                        f"transport:{transport.transport_id}",
                        source, target, boundary, tuple(transport.goal_pair),
                    )
                    moves[entry_move.move_id] = entry_move
                except Plan17FactorizationError as exc:
                    failures.append("entry:" + str(exc))
                disposition = ("lawful_relative_exchanges"
                               if not failures else
                               "matched_but_not_fiber_presentable:" +
                               "|".join(failures))
            elif not goal_ok and not boundary_ok:
                disposition = "goal_and_correction_boundary_mismatch"
            elif not goal_ok:
                disposition = "goal_binding_mismatch"
            else:
                disposition = "nonzero_correction_boundary"
            rows.append(RelativeExchangeObstruction(
                entry.entry_id, factorization.factorization_id,
                transport.transport_id, goal_ok, boundary_ok, correction,
                None if primitive_move is None else primitive_move.move_id,
                None if entry_move is None else entry_move.move_id,
                disposition,
            ))
    _require(len(rows) == len(replay_atlas.factorizations) * len(transports),
             "relative comparison ledger is not exhaustive")
    return (tuple(sorted(moves.values(), key=lambda row: row.move_id)),
            tuple(sorted(rows, key=lambda row: (
                row.entry_id, row.transport_id,
            ))))


def compile_compact_zero_moves(replay_atlas: ReplayAtlas) -> tuple[FiberMove, ...]:
    """Import one orientation of each zero relation used by the five paths.

    :func:`compile_moves` installs the reverse exactly once.  Keeping this
    helper single-oriented avoids manufacturing new application histories by
    repeatedly reversing an already reversed record.
    """

    output: dict[str, FiberMove] = {}
    for operation in replay_atlas.fixture.operations:
        if operation.kind != "targeted_zero_relation":
            continue
        _require(not operation.boundary_entries
                 and operation.goal_pair is None,
                 "compact targeted relation is not zero-boundary")
        forward = _zero_move(
            "targeted_zero_relation", operation.required_terms,
            operation.produced_terms,
            (f"fixture-operation:{operation.production_id}",),
        )
        output[forward.move_id] = forward
    return tuple(sorted(output.values(), key=lambda row: row.move_id))


def compile_moves(
    factorizations: Sequence[SeedFactorization],
    flips: Sequence[FactorizationFlip],
    relative_moves: Sequence[FiberMove] = (),
    inherited_zero_moves: Sequence[FiberMove] = (),
) -> tuple[FiberMove, ...]:
    """Compile both exact orientations of every declared fibre equality."""

    output: dict[str, FiberMove] = {}
    for row in sorted(factorizations, key=lambda value: value.factorization_id):
        collapse = _zero_move(
            "factorization_collapse", row.refinement_terms,
            (row.seed_term,), (f"factorization:{row.factorization_id}",),
        )
        for move in (collapse, reverse_fiber_move(collapse)):
            output[move.move_id] = move
    for row in sorted(flips, key=lambda value: value.flip_id):
        forward = _zero_move(
            "factorization_flip", row.left_terms, row.right_terms,
            (f"flip:{row.flip_id}",), relative=True,
        )
        for move in (forward, reverse_fiber_move(forward)):
            output[move.move_id] = move
    for row in tuple(relative_moves) + tuple(inherited_zero_moves):
        _require(row.is_zero_relation,
                 "local relation alphabet contains a nonzero open arrow")
        output[row.move_id] = row
        reverse = reverse_fiber_move(row)
        output[reverse.move_id] = reverse
    return tuple(sorted(output.values(), key=lambda row: row.move_id))


def saturate_moves_under_root(
    moves: Sequence[FiberMove], group: Sequence[object] | None = None,
) -> tuple[FiberMove, ...]:
    """Act the bounded exact zero alphabet through ``H_root``.

    This transports relation semantics, not registry provenance.  Every
    image is re-expanded as literal factor-bearing witnesses and checked as a
    zero relation before it can enter a fiber.
    """

    from u3_plan17_orbits import derive_root_stabilizer

    derived = derive_root_stabilizer()
    if group is None:
        group = derived
    else:
        _require(set(group) == set(derived) and len(group) == len(derived),
                 "claimed root saturation did not use exactly H_root")
    from u3_plan17_orbits import symmetry_id, transform_sparse

    output: dict[str, FiberMove] = {}
    for move in moves:
        _require(move.is_zero_relation,
                 "root saturation received a nonzero open move")
        for element in group:
            required = _canonical_witnesses(
                _transform_witness(term, element)
                for term in move.required_terms
            )
            produced = _canonical_witnesses(
                _transform_witness(term, element)
                for term in move.produced_terms
            )
            provenance = tuple(sorted(set(move.provenance_ids + (
                f"root-symmetry:{symmetry_id(element)}",
            ))))
            image = FiberMove(
                _move_id(move.kind, required, produced, provenance),
                move.kind, required, produced,
                transform_sparse(move.boundary_entries, element), None,
                move.reverse_authority, provenance,
            )
            output[image.move_id] = image
    return tuple(sorted(output.values(), key=lambda row: row.move_id))


@dataclass(frozen=True, slots=True)
class ThirdArmCursor:
    convention: str
    checked_triples: int
    next_combination_index: int
    next_triple_terms: tuple[TermKey, TermKey, TermKey]

    def __post_init__(self) -> None:
        _require(self.convention == "inclusive_first_unvisited_zero_based"
                 and self.checked_triples >= 0
                 and self.next_combination_index >= self.checked_triples
                 and self.next_triple_terms
                 == tuple(sorted(self.next_triple_terms))
                 and len(self.next_triple_terms) == 3,
                 "third-arm cursor is malformed")


@dataclass(frozen=True, slots=True)
class ThirdArmResult:
    seed_term: TermWitness
    candidate_term_count: int
    checked_triple_count: int
    arms: tuple[tuple[TermWitness, ...], ...]
    novel_arms: tuple[tuple[TermWitness, ...], ...]
    cursor: ThirdArmCursor | None
    shell_authority: str
    typed_bijection_count: int = 0
    residual_rank_one_hit_count: int = 0
    portable_source_factorization_count: int = 0

    @property
    def complete(self) -> bool:
        return self.cursor is None

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        def arm_data(arm: Sequence[TermWitness]) -> object:
            return (_terms_data(row.term_key for row in arm)
                    if include_terms else [row.column for row in arm])
        return {
            "seed_column": self.seed_term.column,
            "candidate_term_count": self.candidate_term_count,
            "checked_triple_count": self.checked_triple_count,
            "arm_count": len(self.arms),
            "novel_arm_count": len(self.novel_arms),
            "arms": [arm_data(row) for row in self.arms],
            "novel_arms": [arm_data(row) for row in self.novel_arms],
            "complete": self.complete,
            "cursor": (None if self.cursor is None else {
                "convention": self.cursor.convention,
                "checked_triples": self.cursor.checked_triples,
                "next_combination_index": self.cursor.next_combination_index,
                "next_triple_terms": _terms_data(
                    self.cursor.next_triple_terms
                ),
            }),
            "shell_authority": self.shell_authority,
            "typed_bijection_count": self.typed_bijection_count,
            "residual_rank_one_hit_count": self.residual_rank_one_hit_count,
            "portable_source_factorization_count": (
                self.portable_source_factorization_count
            ),
        }


def complete_third_arm(
    seed_term: TermWitness, candidates: Sequence[TermWitness],
    known_arms: Sequence[Sequence[TermWitness]] = (), *,
    maximum_checks: int = MAX_THIRD_ARM_CHECKS,
    shell_authority: str = "caller_declared_exact_term_shell",
) -> ThirdArmResult:
    """Find exact fourth summands by residual tensor lookup.

    For each three-term choice the residual is computed over the integral
    729-coordinate tensor.  It is accepted only when an existing literal
    witness has those entries and a distinct support column.  A complete miss
    is authoritative only for ``shell_authority``.
    """

    _require(type(maximum_checks) is int and 0 <= maximum_checks
             <= MAX_THIRD_ARM_CHECKS,
             "third-arm check cap is invalid")
    rows = _canonical_candidates(candidates)
    by_entries: dict[SparseEntries, list[TermWitness]] = defaultdict(list)
    for row in rows:
        by_entries[row.entries].append(row)
    arms: dict[tuple[TermKey, ...], tuple[TermWitness, ...]] = {}
    cursor = None
    checked = 0
    admissible_index = 0
    for triple in combinations(rows, 3):
        if len({row.column for row in triple}) < 3:
            continue
        if checked >= maximum_checks:
            cursor = ThirdArmCursor(
                "inclusive_first_unvisited_zero_based", checked,
                admissible_index, tuple(row.term_key for row in triple),
            )
            break
        checked += 1
        admissible_index += 1
        residual = add_sparse(
            seed_term.entries,
            *(negate_sparse(row.entries) for row in triple),
        )
        used = {row.column for row in triple}
        for fourth in by_entries.get(residual, ()):
            if fourth.column in used:
                continue
            arm = _canonical_witnesses(triple + (fourth,))
            if len(arm) == 4 and term_sum(arm) == seed_term.entries:
                arms[tuple(row.term_key for row in arm)] = arm
    known = {
        tuple(row.term_key for row in _canonical_witnesses(arm))
        for arm in known_arms
    }
    ordered = tuple(arms[key] for key in sorted(arms))
    novel = tuple(arms[key] for key in sorted(set(arms) - known))
    return ThirdArmResult(
        seed_term, len(rows), checked, ordered, novel, cursor,
        shell_authority,
    )


def _signed_exact_term(term: TermWitness) -> object:
    from u3_plan14_atoms import ExactPresentationTerm

    exact = ExactPresentationTerm.from_factors(
        1, term.column, term.factors,
    )
    _require(exact.signed_entries == term.entries,
             "witness cannot be rehydrated in canonical signed gauge")
    return exact


def _witness_from_signed_exact(term: object) -> TermWitness:
    """Preserve a signed exact tensor while moving sign into one factor."""

    from u3_anchor import spatial_class
    from u3_compiler import compile_columns
    from u3_flexible_lift import FLEXIBLE_PROFILES

    factors = tuple(tuple(row) for row in getattr(term, "factors"))
    if getattr(term, "presentation_sign") == -1:
        factors = (tuple(-value for value in factors[0]),
                   factors[1], factors[2])
    entries = tuple(getattr(term, "signed_entries"))
    column = int(getattr(term, "column_index"))
    record = compile_columns()[column]
    spatial = spatial_class(record)
    flexible = record.profile in FLEXIBLE_PROFILES
    return TermWitness(
        column, entries, factors, spatial, record.profile, flexible,
        _witness_digest(column, entries, factors, spatial, record.profile,
                        flexible),
    )


def _signed_factor_signature(term: TermWitness) -> tuple[object, ...]:
    exact = _signed_exact_term(term)
    return (getattr(exact, "presentation_sign"), term.column,
            getattr(exact, "factors"), term.entries)


@lru_cache(maxsize=1)
def _column_by_support_masks() -> Mapping[tuple[int, int, int], int]:
    from u3_compiler import compile_columns

    return {row.factor_support_masks: row.index for row in compile_columns()}


def _cap_two_residual_witness(
    entries: SparseEntries,
) -> TermWitness | None:
    """Recognize an exact unit-signed rank-one cap-two residual.

    This is a direct sparse factor test, followed by a dictionary support
    lookup and an independent :class:`TermWitness` reconstruction.  It avoids
    materializing the roughly million-element global signed dictionary.
    """

    if not entries or any(coefficient not in (-1, 1)
                          for _, coefficient in entries):
        return None
    cells = {(cell // 81, (cell // 9) % 9, cell % 9): coefficient
             for cell, coefficient in entries}
    a_support = tuple(sorted({key[0] for key in cells}))
    b_support = tuple(sorted({key[1] for key in cells}))
    c_support = tuple(sorted({key[2] for key in cells}))
    if (not all(1 <= len(row) <= 2 for row in (
            a_support, b_support, c_support))
            or len(cells) != len(a_support) * len(b_support) * len(c_support)):
        return None
    a0, b0, c0 = a_support[0], b_support[0], c_support[0]
    base = cells.get((a0, b0, c0))
    if base not in (-1, 1):
        return None
    a_sign = {a: cells.get((a, b0, c0)) for a in a_support}
    b_sign = {b: cells.get((a0, b, c0), 0) * base for b in b_support}
    c_sign = {c: cells.get((a0, b0, c), 0) * base for c in c_support}
    if any(value not in (-1, 1)
           for value in (*a_sign.values(), *b_sign.values(),
                         *c_sign.values())):
        return None
    if any(cells.get((a, b, c)) != a_sign[a] * b_sign[b] * c_sign[c]
           for a, b, c in product(a_support, b_support, c_support)):
        return None
    factors = []
    for support, signs in ((a_support, a_sign), (b_support, b_sign),
                           (c_support, c_sign)):
        vector = [0] * 9
        for index in support:
            vector[index] = signs[index]
        factors.append(tuple(vector))
    masks = tuple(sum(1 << index for index in support)
                  for support in (a_support, b_support, c_support))
    from u3_compiler import compile_columns

    column = _column_by_support_masks().get(masks)
    if column is None:
        return None
    from u3_anchor import spatial_class
    from u3_flexible_lift import FLEXIBLE_PROFILES

    record = compile_columns()[column]
    spatial = spatial_class(record)
    flexible = record.profile in FLEXIBLE_PROFILES
    factor_tuple = tuple(factors)
    return TermWitness(
        column, entries, factor_tuple, spatial, record.profile, flexible,
        _witness_digest(column, entries, factor_tuple, spatial,
                        record.profile, flexible),
    )


def complete_transported_third_arm(
    target_rows: Sequence[SeedFactorization],
    all_factorizations: Sequence[SeedFactorization], *,
    maximum_checks: int = MAX_THIRD_ARM_CHECKS,
) -> ThirdArmResult:
    """Run the two-method typed completion shell required by Plan 17.

    Method one transports every observed arm through the complete target
    symmetry group, retaining only bijections that land on the exact target
    seed, exact singleton goal ports, exact goal cells, and preserve every
    spatial role.  Method two scans triples from that transported typed shell
    and recognizes the fourth term directly in the full cap-two support
    dictionary by exact sparse rank-one factorization.
    """

    _require(target_rows, "transported third-arm target is empty")
    _require(type(maximum_checks) is int and 0 <= maximum_checks
             <= MAX_THIRD_ARM_CHECKS,
             "transported third-arm check cap is invalid")
    targets = tuple(sorted(target_rows,
                           key=lambda row: row.factorization_id))
    seed = targets[0].seed_term
    goal = targets[0].goal_pair
    ports = tuple(sorted(_signed_factor_signature(row)
                         for row in targets[0].source_singletons))
    _require(all(row.seed_term.term_key == seed.term_key
                 and row.goal_pair == goal
                 and tuple(sorted(_signed_factor_signature(term)
                                  for term in row.source_singletons)) == ports
                 for row in targets),
             "third-arm target rows do not share one rooted seed context")

    from u3_plan17_orbits import transform_exact_term
    from u3_symmetry import symmetry_group

    target_seed_signature = _signed_factor_signature(seed)
    transported_arms: dict[
        tuple[TermKey, ...], tuple[TermWitness, ...]
    ] = {}
    shell: dict[TermKey, TermWitness] = {}
    typed_bijections = 0
    portable_sources: set[str] = set()
    for source in sorted(all_factorizations,
                         key=lambda row: row.factorization_id):
        source_context = (source.seed_term,) + source.source_singletons \
            + source.refinement_terms
        for element in symmetry_group():
            seed_image = _witness_from_signed_exact(transform_exact_term(
                _signed_exact_term(source.seed_term), element,
            ))
            if _signed_factor_signature(seed_image) != target_seed_signature:
                continue
            port_images = tuple(sorted(_signed_factor_signature(
                _witness_from_signed_exact(transform_exact_term(
                    _signed_exact_term(term), element,
                ))) for term in source.source_singletons))
            if port_images != ports:
                continue
            action = element.cell_permutation()
            goal_image = tuple(sorted((action[source.goal_pair[0]],
                                       action[source.goal_pair[1]])))
            if goal_image != goal:
                continue
            # The fixed-corner interface is represented here by exact
            # corner/junction/margin roles for every bound object.
            images = tuple(_witness_from_signed_exact(transform_exact_term(
                _signed_exact_term(term), element,
            )) for term in source_context)
            if any(before.spatial_class != after.spatial_class
                   for before, after in zip(source_context, images)):
                continue
            arm = _canonical_witnesses(images[3:])
            _require(term_sum(arm) == seed.entries,
                     "typed transport did not preserve the seed identity")
            typed_bijections += 1
            portable_sources.add(source.factorization_id)
            transported_arms[tuple(row.term_key for row in arm)] = arm
            for term in arm:
                shell[term.term_key] = term
    # Preserve the literal target arms even if an implementation changes the
    # ambient symmetry iterator's identity ordering.
    for row in targets:
        arm = _canonical_witnesses(row.refinement_terms)
        transported_arms[tuple(term.term_key for term in arm)] = arm
        for term in arm:
            shell[term.term_key] = term

    candidates = _canonical_candidates(shell.values())
    arms = dict(transported_arms)
    cursor = None
    checked = 0
    residual_hits = 0
    admissible_index = 0
    for triple in combinations(candidates, 3):
        if len({row.column for row in triple}) < 3:
            continue
        if checked >= maximum_checks:
            cursor = ThirdArmCursor(
                "inclusive_first_unvisited_zero_based", checked,
                admissible_index, tuple(sorted(row.term_key for row in triple)),
            )
            break
        checked += 1
        admissible_index += 1
        residual = add_sparse(
            seed.entries,
            *(negate_sparse(row.entries) for row in triple),
        )
        fourth = _cap_two_residual_witness(residual)
        if fourth is None or fourth.column in {row.column for row in triple}:
            continue
        residual_hits += 1
        arm = _canonical_witnesses(triple + (fourth,))
        if term_sum(arm) == seed.entries:
            arms[tuple(row.term_key for row in arm)] = arm
    known = {tuple(term.term_key for term in
                   _canonical_witnesses(row.refinement_terms))
             for row in targets}
    ordered = tuple(arms[key] for key in sorted(arms))
    novel = tuple(arms[key] for key in sorted(set(arms) - known))
    authority = (
        "complete_full_target_symmetry_context_stabilizer_plus_exact_"
        "cap_two_residual_over_transported_typed_term_shell"
        if cursor is None else
        "capped_full_target_symmetry_context_stabilizer_plus_exact_"
        "cap_two_residual_over_transported_typed_term_shell"
    )
    return ThirdArmResult(
        seed, len(candidates), checked, ordered, novel, cursor, authority,
        typed_bijections, residual_hits, len(portable_sources),
    )


def _derived_arm_move(
    seed: TermWitness, arm: Sequence[TermWitness], goal_pair: tuple[int, int],
    provenance: str,
) -> FiberMove:
    arm_rows = _canonical_witnesses(arm)
    _require(term_sum(arm_rows) == seed.entries,
             "derived third arm does not present its seed")
    return _zero_move(
        "factorization_collapse", arm_rows, (seed,),
        (f"derived-third-arm:{provenance}",),
    )


def _third_arm_base_moves(
    results: Sequence[ThirdArmResult],
    by_seed: Mapping[TermKey, Sequence[SeedFactorization]],
) -> tuple[FiberMove, ...]:
    output = []
    for result in results:
        context = by_seed[result.seed_term.term_key][0]
        for arm in result.arms:
            provenance = stable_digest({
                "schema": "plan17_derived_third_arm_v1",
                "seed": _term_data(result.seed_term.term_key),
                "goal": list(context.goal_pair),
                "arm": _terms_data(term.term_key for term in arm),
                "shell": result.shell_authority,
            })
            output.append(_derived_arm_move(
                result.seed_term, arm, context.goal_pair, provenance,
            ))
    return tuple(sorted({row.move_id: row for row in output}.values(),
                        key=lambda row: row.move_id))


@dataclass(frozen=True, slots=True)
class Plan17FiberState:
    """One occurrence-colored presentation of a fixed primitive seed."""

    seed_id: str
    orbit_family_id: str
    origin_authority: str
    seed_term: TermWitness
    goal_pair: tuple[int, int]
    terms: tuple[TermWitness, ...]
    causal_terms: tuple[TermKey, ...]
    companion_ports: tuple[TermKey, ...]
    resource_columns: tuple[int, ...]
    origin_entry_ids: tuple[str, ...]
    inherited_global_depth: int
    local_radius: int
    history: tuple[str, ...]

    def __post_init__(self) -> None:
        terms = _canonical_witnesses(self.terms)
        live = {row.term_key for row in terms}
        _require(_valid_id(self.seed_id) and _valid_id(self.orbit_family_id)
                 and self.origin_authority in {
                     "fixture_identity_rooted",
                     "H_root_semantic_only",
                 }
                 and term_sum(terms) == self.seed_term.entries,
                 "fibre state does not present its bound primitive seed")
        _require(self.goal_pair[0] < self.goal_pair[1],
                 "fibre goal pair is malformed")
        _require(self.causal_terms
                 == tuple(sorted(set(self.causal_terms)))
                 and set(self.causal_terms) <= live,
                 "fibre causal occurrences are absent or noncanonical")
        _require(self.companion_ports
                 == tuple(sorted(set(self.companion_ports))),
                 "fibre companion ports are noncanonical")
        _require(self.resource_columns
                 == tuple(sorted(set(self.resource_columns)))
                 and self.origin_entry_ids
                 == tuple(sorted(set(self.origin_entry_ids)))
                 and all(_valid_id(value) for value in self.origin_entry_ids),
                 "fibre resource/origin ledger is malformed")
        _require(self.inherited_global_depth == 4
                 and type(self.local_radius) is int
                 and self.local_radius >= 0
                 and len(self.history) == self.local_radius
                 and all(_valid_id(value) for value in self.history),
                 "local radius was conflated with inherited depth")

    @property
    def application_key(self) -> tuple[object, ...]:
        return (
            self.seed_id, self.orbit_family_id, self.origin_authority,
            self.goal_pair,
            tuple(row.term_key for row in self.terms), self.causal_terms,
            self.companion_ports, self.resource_columns,
            self.origin_entry_ids, self.inherited_global_depth,
            self.local_radius, self.history,
        )

    @property
    def state_id(self) -> str:
        return stable_digest({
            "schema": "plan17_occurrence_causal_fiber_state_v1",
            "seed_id": self.seed_id,
            "orbit_family_id": self.orbit_family_id,
            "origin_authority": self.origin_authority,
            "goal_pair": list(self.goal_pair),
            "terms": _terms_data(row.term_key for row in self.terms),
            "causal": _terms_data(self.causal_terms),
            "companion_ports": _terms_data(self.companion_ports),
            "resources": list(self.resource_columns),
            "origins": list(self.origin_entry_ids),
            "inherited_global_depth": self.inherited_global_depth,
            "local_radius": self.local_radius,
            "history": list(self.history),
        })

    @property
    def cost(self) -> int:
        return len(self.terms)

    @property
    def junction_count(self) -> int:
        return sum(row.spatial_class == "junction" for row in self.terms)

    @property
    def missing_companion_count(self) -> int:
        live = {row.term_key for row in self.terms}
        return sum(row not in live for row in self.companion_ports)

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        return {
            "state_id": self.state_id,
            "seed_id": self.seed_id,
            "orbit_family_id": self.orbit_family_id,
            "origin_authority": self.origin_authority,
            "seed_column": self.seed_term.column,
            "goal_pair": list(self.goal_pair),
            "cost": self.cost,
            "junction_count": self.junction_count,
            "missing_companion_count": self.missing_companion_count,
            "causal_term_count": len(self.causal_terms),
            "companion_port_count": len(self.companion_ports),
            "resource_columns": list(self.resource_columns),
            "origin_entry_ids": list(self.origin_entry_ids),
            "inherited_global_depth": self.inherited_global_depth,
            "local_radius": self.local_radius,
            "history": list(self.history),
            "terms": (_terms_data(row.term_key for row in self.terms)
                      if include_terms else []),
        }


def _seed_id(seed: TermWitness, goal_pair: tuple[int, int]) -> str:
    return stable_digest({
        "schema": "plan17_seed_fiber_v1",
        "seed": _term_data(seed.term_key),
        "goal_pair": list(goal_pair),
    })


def _transform_witness(term: TermWitness, element: object) -> TermWitness:
    from u3_plan17_orbits import transform_exact_term

    return _witness_from_signed_exact(transform_exact_term(
        _signed_exact_term(term), element,
    ))


def make_fiber_starts(
    atlas: ReplayAtlas, transports: Sequence[object] = (),
    *, saturate_root_symmetry: bool = True,
    additional_arms: Mapping[
        TermKey, Sequence[Sequence[TermWitness]]
    ] | None = None,
) -> tuple[Plan17FiberState, ...]:
    """Make the literal arms or at most 72 root-stabilizer acted starts."""

    entry_by_id = {row.entry_id: row for row in atlas.entries}
    from u3_symmetry import U3Symmetry
    if saturate_root_symmetry:
        from u3_plan17_orbits import derive_root_stabilizer
        group = derive_root_stabilizer()
    else:
        group = (U3Symmetry.identity(),)
    companion_index = transport_companion_index(transports)
    starts: dict[str, Plan17FiberState] = {}
    source_rows: list[tuple[SeedFactorization, tuple[TermWitness, ...], str]] = [
        (row, row.refinement_terms, row.factorization_id)
        for row in sorted(atlas.factorizations,
                          key=lambda value: value.factorization_id)
    ]
    # Derived arms deliberately do not become radius-zero rooted starts.
    # They are reached lawfully by observed arm -> seed -> derived expansion;
    # ``additional_arms`` is accepted only to assert that those expansion
    # endpoints are known to the caller's compiled alphabet.
    if additional_arms:
        observed = {
            tuple(term.term_key for term in row.refinement_terms)
            for row in atlas.factorizations
        }
        _require(all(
            term_sum(_canonical_witnesses(arm)) == seed_key[1]
            for seed_key, arms in additional_arms.items() for arm in arms
            if tuple(term.term_key for term in
                     _canonical_witnesses(arm)) not in observed
        ), "additional arm endpoint does not replay its mathematical seed")
    for row, refinement_terms, arm_origin in sorted(
        source_rows, key=lambda value: value[2],
    ):
        entry = entry_by_id[row.entry_id]
        family_id = _seed_id(row.seed_term, row.goal_pair)
        for element in group:
            from u3_plan17_orbits import symmetry_id

            seed = _transform_witness(row.seed_term, element)
            terms = _canonical_witnesses(
                _transform_witness(term, element)
                for term in refinement_terms
            )
            action = element.cell_permutation()
            goal = tuple(sorted((action[row.goal_pair[0]],
                                 action[row.goal_pair[1]])))
            causal = tuple(sorted(term.term_key for term in terms))
            live = set(causal)
            companion: set[TermKey] = set()
            for key in live:
                companion.update(companion_index.get(key, ()))
            origin = stable_digest({
                "schema": "plan17_acted_factorization_origin_v1",
                "entry": arm_origin,
                "symmetry": symmetry_id(element),
            })
            state = Plan17FiberState(
                _seed_id(seed, goal), family_id,
                ("fixture_identity_rooted"
                 if element == U3Symmetry.identity()
                 else "H_root_semantic_only"),
                seed, goal, terms, causal,
                tuple(sorted(companion)), tuple(sorted(
                    element.column_image(column)
                    for column in entry.resource_columns
                )), (origin,), 4, 0, (),
            )
            starts[state.state_id] = state
    _require(len(starts) <= 72,
             "root-stabilizer start saturation exceeded twelve by six")
    return tuple(sorted(starts.values(), key=lambda state: (
        state.orbit_family_id, state.seed_id, state.state_id,
    )))


def apply_fiber_move(
    state: Plan17FiberState, move: FiberMove, *,
    maximum_presentation_cost: int = MAX_PRESENTATION_COST,
    maximum_junction_terms: int = MAX_JUNCTION_TERMS,
    maximum_local_radius: int = MAX_LOCAL_RADIUS,
    companion_by_junction: Mapping[TermKey, Sequence[TermKey]] | None = None,
) -> tuple[Plan17FiberState | None, str]:
    """Apply one exact occurrence-facing equality under all local caps."""

    if move.reverse_authority == "stored_derivation_edge_only":
        return None, "stored_edge_peel_requires_bound_predecessor_api"

    remaining = _subtract_witnesses(state.terms, move.required_terms)
    if remaining is None:
        return None, "required_exact_source_absent"
    required_keys = {row.term_key for row in move.required_terms}
    produced_keys = {row.term_key for row in move.produced_terms}
    fills_port = bool(produced_keys & set(state.companion_ports))
    consumes_causal = bool(required_keys & set(state.causal_terms))
    if not (consumes_causal or fills_port):
        return None, "not_occurrence_causal_or_companion_filling"
    remaining_columns = {row.column for row in remaining}
    if any(row.column in remaining_columns for row in move.produced_terms):
        return None, "target_column_collision"
    terms = _canonical_witnesses(remaining + move.produced_terms)
    if len(terms) > maximum_presentation_cost:
        return None, "presentation_cost_cap"
    if sum(row.spatial_class == "junction" for row in terms) \
            > maximum_junction_terms:
        return None, "junction_term_cap"
    radius = state.local_radius + 1
    if radius > maximum_local_radius:
        return None, "local_radius_cap"
    if term_sum(terms) != state.seed_term.entries:
        return None, "seed_tensor_mismatch"
    surviving_causal = set(state.causal_terms) - required_keys
    # Every produced occurrence on a causally licensed arrow remains causal;
    # this is occurrence propagation, not a support-profile inference.
    causal = tuple(sorted(surviving_causal | produced_keys))
    companions = set(state.companion_ports)
    if companion_by_junction:
        for key in produced_keys:
            companions.update(companion_by_junction.get(key, ()))
    resources = tuple(sorted(set(state.resource_columns) | {
        row.column for row in move.required_terms + move.produced_terms
    }))
    result = Plan17FiberState(
        state.seed_id, state.orbit_family_id, state.origin_authority,
        state.seed_term,
        state.goal_pair, terms, causal,
        tuple(sorted(companions)), resources, state.origin_entry_ids,
        state.inherited_global_depth, radius, state.history + (move.move_id,),
    )
    return result, "applied"


def peel_stored_edge(
    move: FiberMove, predecessor: Plan17FiberState,
    result: Plan17FiberState,
) -> Plan17FiberState:
    """Return the exact predecessor of one replayed, bound open edge."""

    _require(move.reverse_authority == "forward_only_open",
             "stored peel requires the original forward-open move")
    replayed, reason = apply_fiber_move(predecessor, move)
    _require(reason == "applied" and replayed == result
             and result.history[-1:] == (move.move_id,)
             and result.local_radius == predecessor.local_radius + 1,
             "supplied states are not the exact stored open edge")
    return predecessor


def peel_rooted_entry_edge(
    entry: object, operation: object,
) -> dict[str, object]:
    """Peel the exact stored terminal entry edge to its literal predecessor.

    General nonzero open-step peeling lives in
    :func:`u3_plan17_replay.peel_rooted_entry_step`; neither operation is a
    freely applicable reverse move inside a fixed-sum seed fiber.
    """

    _require(getattr(entry, "application_production_id", None)
             == getattr(operation, "production_id", None)
             and tuple(getattr(entry, "result_derivation_ids"))[-1:]
             == (operation.production_id,)
             and tuple(getattr(entry, "result_derivation_ids"))[:-1]
             == tuple(getattr(entry, "source_derivation_ids")),
             "operation is not the stored terminal entry edge")
    result_terms = tuple(getattr(entry, "result_terms"))
    source_terms = tuple(getattr(entry, "source_terms"))
    remaining = _subtract_witnesses(result_terms,
                                    operation.produced_terms)
    _require(remaining is not None,
             "stored entry result lacks the operation target side")
    restored = _canonical_witnesses(remaining + operation.required_terms)
    _require(restored == source_terms
             and add_sparse(
                 getattr(entry, "relative_boundary"),
                 negate_sparse(operation.boundary_entries),
             ) == getattr(entry, "source_boundary_entries"),
             "stored entry peel did not restore exact terms/boundary")
    resources = tuple(getattr(entry, "source_resource_columns"))
    _require(set(operation.resource_columns) <= set(
        getattr(entry, "resource_columns")
    ), "stored operation resources are absent from result history")
    return {
        "entry_id": entry.entry_id,
        "source_state_id": entry.source_state_id,
        "terms": restored,
        "boundary_entries": entry.source_boundary_entries,
        "goal_pairs": entry.source_goal_pairs,
        "derivation_ids": entry.source_derivation_ids,
        "resource_columns": resources,
        "peeled_operation_id": operation.production_id,
        "authority": "exact_stored_rooted_entry_edge",
    }


@dataclass(frozen=True, slots=True)
class FiberTransition:
    source_state_id: str
    move_id: str
    result_state_id: str | None
    reason: str

    @property
    def transition_id(self) -> str:
        return stable_digest({
            "schema": "plan17_fiber_transition_v1",
            "source": self.source_state_id,
            "move": self.move_id,
            "result": self.result_state_id,
            "reason": self.reason,
        })


@dataclass(frozen=True, slots=True)
class FiberCursor:
    convention: str
    processed_transition_count: int
    next_seed_id: str
    next_state_id: str
    next_move_id: str
    next_application_key_sha256: str
    next_history: tuple[str, ...]
    processed_prefix_sha256: str

    def __post_init__(self) -> None:
        _require(self.convention == "inclusive_first_unvisited_zero_based"
                 and self.processed_transition_count >= 0
                 and all(_valid_id(row) for row in (
                     self.next_seed_id, self.next_state_id,
                     self.next_move_id, self.next_application_key_sha256,
                     self.processed_prefix_sha256,
                 )) and all(_valid_id(row) for row in self.next_history),
                 "fibre cursor is malformed")


@dataclass(frozen=True, slots=True)
class ParetoStage:
    completed_radius: int
    state_count: int
    nondominated_state_ids: tuple[str, ...]
    signatures: tuple[tuple[int, int, int], ...]

    def to_data(self) -> dict[str, object]:
        return {
            "completed_radius": self.completed_radius,
            "state_count": self.state_count,
            "nondominated_state_ids": list(self.nondominated_state_ids),
            "signatures": [list(row) for row in self.signatures],
        }


@dataclass(frozen=True, slots=True)
class FiberCampaign:
    states: tuple[Plan17FiberState, ...]
    transitions: tuple[FiberTransition, ...]
    cursor: FiberCursor | None
    pareto_stages: tuple[ParetoStage, ...]
    rejection_histogram: tuple[tuple[str, int], ...]
    maximum_local_radius: int
    maximum_presentation_cost: int
    maximum_junction_terms: int
    maximum_states: int
    maximum_transition_replays: int

    @property
    def complete(self) -> bool:
        return self.cursor is None

    @property
    def campaign_sha256(self) -> str:
        return stable_digest(self.to_data(include_rows=False))

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        return {
            "kind": "plan17_bounded_occurrence_causal_seed_fibers",
            "status": "complete" if self.complete else "unknown_frontier",
            "state_count": len(self.states),
            "transition_replay_count": len(self.transitions),
            "seed_count": len({row.seed_id for row in self.states}),
            "seed_family_count": len({row.orbit_family_id
                                      for row in self.states}),
            "cost_histogram": dict(sorted(Counter(
                row.cost for row in self.states
            ).items())),
            "radius_histogram": dict(sorted(Counter(
                row.local_radius for row in self.states
            ).items())),
            "rejection_histogram": dict(self.rejection_histogram),
            "pareto_stages": [row.to_data() for row in self.pareto_stages],
            "cursor": None if self.cursor is None else {
                "convention": self.cursor.convention,
                "processed_transition_count": (
                    self.cursor.processed_transition_count
                ),
                "next_seed_id": self.cursor.next_seed_id,
                "next_state_id": self.cursor.next_state_id,
                "next_move_id": self.cursor.next_move_id,
                "next_application_key_sha256": (
                    self.cursor.next_application_key_sha256
                ),
                "next_history": list(self.cursor.next_history),
                "processed_prefix_sha256": (
                    self.cursor.processed_prefix_sha256
                ),
            },
            "caps": {
                "local_radius": self.maximum_local_radius,
                "presentation_cost": self.maximum_presentation_cost,
                "junction_terms": self.maximum_junction_terms,
                "states": self.maximum_states,
                "transition_replays": self.maximum_transition_replays,
            },
            "component_cut_authority": False,
            "absence_claimed": False,
            "states": ([row.to_data(include_terms=True)
                        for row in self.states] if include_rows else []),
            "transitions": ([{
                "transition_id": row.transition_id,
                "source_state_id": row.source_state_id,
                "move_id": row.move_id,
                "result_state_id": row.result_state_id,
                "reason": row.reason,
            } for row in self.transitions] if include_rows else []),
        }


def _pareto(states: Sequence[Plan17FiberState], radius: int) -> ParetoStage:
    eligible = tuple(row for row in states if row.local_radius <= radius)
    signatures = {
        row.state_id: (row.cost, row.missing_companion_count,
                       row.junction_count)
        for row in eligible
    }
    keep = tuple(sorted(
        state_id for state_id, signature in signatures.items()
        if not any(
            other != state_id
            and all(a <= b for a, b in zip(other_signature, signature))
            and any(a < b for a, b in zip(other_signature, signature))
            for other, other_signature in signatures.items()
        )
    ))
    return ParetoStage(
        radius, len(eligible), keep,
        tuple(signatures[state_id] for state_id in keep),
    )


def explore_seed_fibers(
    starts: Sequence[Plan17FiberState], moves: Sequence[FiberMove], *,
    maximum_local_radius: int = MAX_LOCAL_RADIUS,
    maximum_presentation_cost: int = MAX_PRESENTATION_COST,
    maximum_junction_terms: int = MAX_JUNCTION_TERMS,
    maximum_states: int = MAX_FIBER_STATES,
    maximum_transition_replays: int = MAX_TRANSITION_REPLAYS,
    companion_by_junction: Mapping[TermKey, Sequence[TermKey]] | None = None,
) -> FiberCampaign:
    """Close the declared local fibres under exact fair deterministic caps."""

    _require(0 <= maximum_local_radius <= MAX_LOCAL_RADIUS
             and 1 <= maximum_presentation_cost <= MAX_PRESENTATION_COST
             and 0 <= maximum_junction_terms <= MAX_JUNCTION_TERMS
             and 0 <= maximum_states <= MAX_FIBER_STATES
             and 0 <= maximum_transition_replays <= MAX_TRANSITION_REPLAYS,
             "fibre campaign cap exceeds its frozen ceiling")
    ordered_moves = tuple(sorted(moves, key=lambda row: row.move_id))
    grouped_starts: dict[str, list[Plan17FiberState]] = defaultdict(list)
    for state in starts:
        _require(state.local_radius == 0,
                 "fibre campaign start has nonzero local radius")
        grouped_starts[state.orbit_family_id].append(state)
    for values in grouped_starts.values():
        values.sort(key=lambda row: (row.seed_id, row.state_id))
    fair_starts = []
    for offset in range(max((len(row) for row in grouped_starts.values()),
                            default=0)):
        for family in sorted(grouped_starts):
            if offset < len(grouped_starts[family]):
                fair_starts.append(grouped_starts[family][offset])
    ordered_starts = tuple(fair_starts)
    families = tuple(sorted(grouped_starts))
    if len(ordered_starts) <= maximum_states:
        extra = maximum_states - len(ordered_starts)
        family_quotas = {
            family: len(grouped_starts[family]) + extra // len(families)
            + (index < extra % len(families))
            for index, family in enumerate(families)
        } if families else {}
    else:
        family_quotas = {
            family: maximum_states // len(families)
            + (index < maximum_states % len(families))
            for index, family in enumerate(families)
        } if families else {}
    state_by_id: dict[str, Plan17FiberState] = {}
    family_state_counts: Counter[str] = Counter()
    retained_starts = []
    skipped_start = None
    for state in ordered_starts:
        if family_state_counts[state.orbit_family_id] >= family_quotas[
            state.orbit_family_id
        ]:
            if skipped_start is None:
                skipped_start = state
            continue
        state_by_id[state.state_id] = state
        retained_starts.append(state)
        family_state_counts[state.orbit_family_id] += 1
    pending = set(state_by_id)
    transitions: list[FiberTransition] = []
    rejections: Counter[str] = Counter()
    cursor = None
    if skipped_start is not None:
        _require(ordered_moves,
                 "state cap cut starts but no move identifies the cursor")
        first = skipped_start
        cursor = FiberCursor(
            "inclusive_first_unvisited_zero_based", 0, first.seed_id,
            first.state_id, ordered_moves[0].move_id,
            stable_digest(first.application_key), first.history,
            stable_digest([]),
        )
    completed_radius = -1
    processed_by_family: Counter[str] = Counter()
    while pending and cursor is None:
        state_id = min(pending, key=lambda value: (
            state_by_id[value].local_radius,
            processed_by_family[state_by_id[value].orbit_family_id],
            state_by_id[value].cost,
            state_by_id[value].missing_companion_count,
            state_by_id[value].orbit_family_id,
            state_by_id[value].seed_id, value,
        ))
        pending.remove(state_id)
        state = state_by_id[state_id]
        processed_by_family[state.orbit_family_id] += 1
        if state.local_radius >= maximum_local_radius:
            continue
        for move in ordered_moves:
            if len(transitions) >= maximum_transition_replays:
                cursor = FiberCursor(
                    "inclusive_first_unvisited_zero_based",
                    len(transitions), state.seed_id, state.state_id,
                    move.move_id, stable_digest(state.application_key),
                    state.history, stable_digest([
                        row.transition_id for row in transitions
                    ]),
                )
                break
            result, reason = apply_fiber_move(
                state, move,
                maximum_presentation_cost=maximum_presentation_cost,
                maximum_junction_terms=maximum_junction_terms,
                maximum_local_radius=maximum_local_radius,
                companion_by_junction=companion_by_junction,
            )
            transition = FiberTransition(
                state.state_id, move.move_id,
                None if result is None else result.state_id, reason,
            )
            if result is not None and result.state_id not in state_by_id:
                family = result.orbit_family_id
                if family_state_counts[family] >= family_quotas[family]:
                    cursor = FiberCursor(
                        "inclusive_first_unvisited_zero_based",
                        len(transitions), state.seed_id, state.state_id,
                        move.move_id, stable_digest(state.application_key),
                        state.history, stable_digest([
                            row.transition_id for row in transitions
                        ]),
                    )
                    break
                state_by_id[result.state_id] = result
                family_state_counts[family] += 1
                pending.add(result.state_id)
            transitions.append(transition)
            if result is None:
                rejections[reason] += 1
        if cursor is None and not any(
            state_by_id[value].local_radius == state.local_radius
            for value in pending
        ):
            completed_radius = max(completed_radius, state.local_radius)
    states = tuple(sorted(state_by_id.values(), key=lambda row: (
        row.local_radius, row.cost, row.seed_id, row.state_id,
    )))
    stage_limit = maximum_local_radius if cursor is None else completed_radius
    pareto = tuple(_pareto(states, radius)
                   for radius in range(max(-1, stage_limit) + 1))
    return FiberCampaign(
        states, tuple(transitions), cursor, pareto,
        tuple(sorted(rejections.items())), maximum_local_radius,
        maximum_presentation_cost, maximum_junction_terms,
        maximum_states, maximum_transition_replays,
    )


def _transport_side(transport: object, side: str) -> tuple[TermKey, ...]:
    from u3_plan15_grammar import actual_term_key

    values = getattr(transport, side + "_terms")
    return tuple(sorted(
        row.term_key if isinstance(row, TermWitness)
        else actual_term_key(row) for row in values
    ))


def _transport_junction_source(transport: object) -> TermKey:
    source = _transport_side(transport, "source")
    entries = getattr(transport, "junction_source_entries", None)
    if entries is not None:
        # The presentation-side source contribution is negative; the live
        # operand used by coordinate application has the opposite sign.
        candidates = tuple(row for row in source
                           if row[1] == negate_sparse(entries))
        if len(candidates) == 1:
            return candidates[0]
    from u3_anchor import spatial_class
    from u3_compiler import compile_columns
    candidates = tuple(row for row in source
                       if spatial_class(compile_columns()[row[0]])
                       == "junction")
    _require(len(candidates) == 1,
             "transport lacks a unique exact junction source")
    return candidates[0]


def _transport_junction_target(transport: object) -> TermKey:
    target = _transport_side(transport, "target")
    entries = getattr(transport, "junction_target_entries", None)
    if entries is not None:
        candidates = tuple(row for row in target if row[1] == entries)
        if len(candidates) == 1:
            return candidates[0]
    from u3_anchor import spatial_class
    from u3_compiler import compile_columns
    candidates = tuple(row for row in target
                       if spatial_class(compile_columns()[row[0]])
                       == "junction")
    _require(len(candidates) == 1,
             "transport lacks a unique exact junction target")
    return candidates[0]


def transport_companion_index(
    transports: Sequence[object],
) -> Mapping[TermKey, tuple[TermKey, ...]]:
    """Map either exact junction endpoint to all other required sources."""

    output: dict[TermKey, set[TermKey]] = defaultdict(set)
    for transport in transports:
        source = _transport_side(transport, "source")
        target = _transport_side(transport, "target")
        junction_source = _transport_junction_source(transport)
        source_companions = set(source) - {junction_source}
        output[junction_source].update(source_companions)
        output[_transport_junction_target(transport)].update(source_companions)
    return {key: tuple(sorted(values)) for key, values in output.items()}


@dataclass(frozen=True, slots=True)
class TransportReadinessObligation:
    state_id: str
    entry_id: str
    transport_id: str
    authority: str
    entry_facing: bool
    junction_source: TermKey
    source_terms: tuple[TermKey, ...]
    target_terms: tuple[TermKey, ...]
    present_source_terms: tuple[TermKey, ...]
    missing_source_terms: tuple[TermKey, ...]
    source_cost: int
    target_cost: int
    hypothetical_result_cost: int | None
    goal_agreement: bool
    orientation_agreement: bool
    anchor_guard: bool
    collision_guard: bool
    resource_guard: bool
    component_guard: bool | None
    disposition: str

    @property
    def obligation_id(self) -> str:
        return stable_digest({
            "schema": "plan17_transport_readiness_obligation_v1",
            "state": self.state_id,
            "entry": self.entry_id,
            "transport": self.transport_id,
            "authority": self.authority,
            "disposition": self.disposition,
            "missing": _terms_data(self.missing_source_terms),
        })

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        return {
            "obligation_id": self.obligation_id,
            "state_id": self.state_id,
            "entry_id": self.entry_id,
            "transport_id": self.transport_id,
            "authority": self.authority,
            "entry_facing": self.entry_facing,
            "junction_source_column": self.junction_source[0],
            "present_source_count": len(self.present_source_terms),
            "missing_source_count": len(self.missing_source_terms),
            "source_cost": self.source_cost,
            "target_cost": self.target_cost,
            "hypothetical_result_cost": self.hypothetical_result_cost,
            "goal_agreement": self.goal_agreement,
            "orientation_agreement": self.orientation_agreement,
            "anchor_guard": self.anchor_guard,
            "collision_guard": self.collision_guard,
            "resource_guard": self.resource_guard,
            "component_guard": self.component_guard,
            "disposition": self.disposition,
            "source_terms": (_terms_data(self.source_terms)
                             if include_terms else []),
            "target_terms": (_terms_data(self.target_terms)
                             if include_terms else []),
            "missing_source_terms": (_terms_data(self.missing_source_terms)
                                     if include_terms else []),
        }


def _readiness_state(row: object) -> tuple[
    str, str, tuple[TermKey, ...], tuple[int, int], tuple[int, ...],
    str, bool,
]:
    if isinstance(row, Plan17FiberState):
        return (row.state_id, row.origin_entry_ids[0],
                tuple(term.term_key for term in row.terms), row.goal_pair,
                row.resource_columns,
                "abstract_seed_fiber_exact_source_and_collision_only", False)
    terms = tuple(term.term_key for term in row.result_terms)
    return (row.result_state_id, row.entry_id, terms, row.goal_pair,
            row.resource_columns,
            "coordinate_root_relative_entry_guard_replay", True)


def transport_readiness_ledger(
    states: Sequence[object], transports: Sequence[object],
) -> tuple[TransportReadinessObligation, ...]:
    """Emit one exhaustive exact guard disposition for every state/transport."""

    from u3_anchor import fixed_anchor

    _require(len({getattr(row, "transport_id") for row in transports})
             == len(transports), "transport readiness input repeats an ID")
    anchor = set(fixed_anchor().indices)
    output = []
    for supplied in states:
        state_id, entry_id, terms, goal_pair, resources, authority, rooted = \
            _readiness_state(supplied)
        live = set(terms)
        live_columns = {row[0] for row in live}
        for transport in sorted(transports,
                                key=lambda row: row.transport_id):
            source = _transport_side(transport, "source")
            target = _transport_side(transport, "target")
            junction = _transport_junction_source(transport)
            junction_target = _transport_junction_target(transport)
            present = tuple(sorted(set(source) & live))
            missing = tuple(sorted(set(source) - live))
            entry_facing = junction in live or junction_target in live
            goal_agreement = tuple(transport.goal_pair) == tuple(goal_pair)
            orientation = junction in live
            anchor_ok = not ({row[0] for row in source} & anchor)
            remaining_columns = live_columns - {row[0] for row in source}
            collision_ok = not (remaining_columns
                                & {row[0] for row in target})
            # Sequential G15 forward semantics accumulates resources; it
            # does not reject a reused column merely because it is historic.
            # Component replay requires the complete rooted derivation DAG,
            # which a seed-fiber state deliberately does not carry.
            resource_ok = True
            component_ok = None
            materialized_live = live | set(missing)
            materialized_remaining_columns = {
                row[0] for row in materialized_live - set(source)
            }
            materialized_collision_ok = not (
                materialized_remaining_columns & {row[0] for row in target}
            )
            hypothetical_cost = (
                len(materialized_live) - len(source) + len(target)
                if entry_facing and materialized_collision_ok else None
            )
            if not entry_facing:
                disposition = "not_entry_facing"
            elif not orientation:
                disposition = "target_facing_reverse_not_authorized"
            elif missing:
                disposition = "missing_exact_companion_sources"
            elif not goal_agreement:
                disposition = "goal_binding_mismatch"
            elif not anchor_ok:
                disposition = "fixed_anchor_source_forbidden"
            elif not collision_ok:
                disposition = "target_column_collision"
            elif not resource_ok:
                disposition = "resource_history_collision"
            elif component_ok is None:
                disposition = "abstract_ready_coordinate_context_unchecked"
            else:
                disposition = "coordinate_guard_ready"
            output.append(TransportReadinessObligation(
                state_id=state_id, entry_id=entry_id,
                transport_id=transport.transport_id, authority=authority,
                entry_facing=entry_facing, junction_source=junction,
                source_terms=source, target_terms=target,
                present_source_terms=present, missing_source_terms=missing,
                source_cost=len(source), target_cost=len(target),
                hypothetical_result_cost=hypothetical_cost,
                goal_agreement=goal_agreement,
                orientation_agreement=orientation,
                anchor_guard=anchor_ok, collision_guard=collision_ok,
                resource_guard=resource_ok, component_guard=component_ok,
                disposition=disposition,
            ))
    return tuple(sorted(output, key=lambda row: (
        row.entry_id, row.state_id, row.transport_id,
    )))


@dataclass(frozen=True, slots=True)
class CrossSeedCompatibility:
    state_ids: tuple[str, ...]
    seed_ids: tuple[str, ...]
    compatible: bool
    reason: str
    independent_normal_cost: int
    joint_cost: int | None
    strict_synergy: bool
    mathematical_compatibility: bool = False
    resource_disjoint_screen: bool = False
    interface_changed_at_primitive_cost: bool = False

    @property
    def row_id(self) -> str:
        return stable_digest({
            "schema": "plan17_cross_seed_compatibility_v1",
            "states": list(self.state_ids),
            "seeds": list(self.seed_ids),
            "compatible": self.compatible,
            "reason": self.reason,
            "baseline": self.independent_normal_cost,
            "joint": self.joint_cost,
            "mathematical": self.mathematical_compatibility,
            "resource_disjoint_screen": self.resource_disjoint_screen,
            "interface_changed": self.interface_changed_at_primitive_cost,
        })


@dataclass(frozen=True, slots=True)
class CoupledSearchCursor:
    convention: str
    cursor_stage: str
    processed_attempt_count: int
    next_move_id: str
    next_state_ids: tuple[str, ...]
    next_required_owner_state_ids: tuple[str, ...]
    next_joint_state_id: str
    processed_prefix_sha256: str

    def __post_init__(self) -> None:
        _require(self.convention == "inclusive_first_unvisited_zero_based"
                 and self.cursor_stage in {
                     "raw_state_combo_before_owner_matching",
                     "independent_raw_state_combo",
                 }
                 and self.processed_attempt_count >= 0
                 and _valid_id(self.next_move_id)
                 and len(self.next_state_ids) in (2, 3)
                 and self.next_state_ids
                 == tuple(sorted(self.next_state_ids))
                 and all(_valid_id(row) for row in self.next_state_ids)
                 and all(_valid_id(row)
                         for row in self.next_required_owner_state_ids)
                 and _valid_id(self.next_joint_state_id)
                 and _valid_id(self.processed_prefix_sha256),
                 "coupled search cursor is malformed")


@dataclass(frozen=True, slots=True)
class CoupledRelationApplication:
    move_id: str
    source_state_ids: tuple[str, ...]
    source_seed_ids: tuple[str, ...]
    required_term_owners: tuple[tuple[TermKey, str], ...]
    source_joint_terms: tuple[TermWitness, ...]
    result_joint_terms: tuple[TermWitness, ...]
    source_cost: int
    result_cost: int
    independent_primitive_cost: int
    mathematical_compatible: bool
    resource_disjoint_screen: bool
    interface_changed_at_primitive_cost: bool
    strict_cost_reduction: bool

    @property
    def application_id(self) -> str:
        return stable_digest({
            "schema": "plan17_coupled_relation_application_v1",
            "move": self.move_id,
            "states": list(self.source_state_ids),
            "owners": [[_term_data(term), owner]
                       for term, owner in self.required_term_owners],
            "source": _terms_data(row.term_key
                                  for row in self.source_joint_terms),
            "result": _terms_data(row.term_key
                                  for row in self.result_joint_terms),
        })


MAX_COUPLED_ATTEMPTS = 100_000
MAX_INDEPENDENT_COMPATIBILITY_ATTEMPTS = 100_000


def _joint_state_id(states: Sequence[Plan17FiberState],
                    terms: Sequence[TermWitness]) -> str:
    return stable_digest({
        "schema": "plan17_joint_seed_state_v1",
        "states": sorted(row.state_id for row in states),
        "terms": _terms_data(row.term_key for row in terms),
    })


def coupled_relation_search(
    campaign: FiberCampaign, moves: Sequence[FiberMove], *,
    maximum_attempts: int = MAX_COUPLED_ATTEMPTS,
) -> tuple[tuple[CoupledRelationApplication, ...],
           CoupledSearchCursor | None, int]:
    """Apply one exact relation whose required side spans 2--3 seed states.

    Candidate generation is relation-first: an inverted exact-term index
    finds states that can jointly supply a move side.  This is a genuine
    radius-one coupled closure, not the Cartesian independent-state screen.
    """

    _require(type(maximum_attempts) is int
             and 0 <= maximum_attempts <= MAX_COUPLED_ATTEMPTS,
             "coupled-attempt cap is invalid")
    by_math: dict[tuple[object, ...], Plan17FiberState] = {}
    for row in campaign.states:
        key = (row.seed_id, row.goal_pair,
               tuple(term.term_key for term in row.terms))
        old = by_math.get(key)
        if old is None or (row.local_radius, row.state_id) < (
            old.local_radius, old.state_id
        ):
            by_math[key] = row
    representatives = tuple(sorted(by_math.values(), key=lambda row: (
        row.seed_id, row.cost, row.state_id,
    )))
    term_index: dict[TermKey, tuple[Plan17FiberState, ...]] = {}
    buckets: dict[TermKey, list[Plan17FiberState]] = defaultdict(list)
    for state in representatives:
        for term in state.terms:
            buckets[term.term_key].append(state)
    term_index = {key: tuple(sorted(values, key=lambda row: row.state_id))
                  for key, values in buckets.items()}

    output = []
    processed_ids = []
    cursor = None
    stop = False
    for move in sorted(moves, key=lambda row: row.move_id):
        required = tuple(term.term_key for term in move.required_terms)
        if len(required) < 2 or any(key not in term_index for key in required):
            continue
        incident = tuple(sorted({
            state.state_id: state for key in required
            for state in term_index[key]
        }.values(), key=lambda row: row.state_id))
        for size in (2, 3):
          for states in combinations(incident, size):
            state_ids = tuple(row.state_id for row in states)
            if len(processed_ids) >= maximum_attempts:
                cursor = CoupledSearchCursor(
                    "inclusive_first_unvisited_zero_based",
                    "raw_state_combo_before_owner_matching",
                    len(processed_ids), move.move_id, state_ids, (),
                    stable_digest({"raw_joint_states": list(state_ids)}),
                    stable_digest(processed_ids),
                )
                stop = True
                break
            raw_id = stable_digest([move.move_id, list(state_ids)])
            processed_ids.append(raw_id)
            if len({row.seed_id for row in states}) != len(states):
                continue
            live_by_state = [
                {term.term_key for term in state.terms} for state in states
            ]
            choices = tuple(tuple(index for index, live in enumerate(
                live_by_state) if key in live) for key in required)
            if any(not row for row in choices):
                continue
            # Canonical small bipartite assignment using at least two state
            # owners.  Required terms are distinct on a move side, so no
            # per-state multiplicity ambiguity remains.
            owner_indices = next((assignment for assignment in product(*choices)
                                  if len(set(assignment)) == size), None)
            if owner_indices is None:
                continue
            assignment = tuple(states[index] for index in owner_indices)
            owner_ids = tuple(row.state_id for row in assignment)
            source_terms = _normalize_additive_side(tuple(
                term for state in states for term in state.terms
            ))
            if source_terms is None:
                continue
            processed_ids[-1] = stable_digest(
                [move.move_id, list(state_ids), list(owner_ids)]
            )
            goals = [goal for state in states for goal in state.goal_pair]
            if len(goals) != len(set(goals)):
                continue
            owners = tuple(sorted(
                (term.term_key, owner.state_id)
                for term, owner in zip(move.required_terms, assignment)
            ))
            if len({owner for _, owner in owners}) < 2:
                continue
            remaining = _subtract_witnesses(source_terms, move.required_terms)
            if remaining is None:
                continue
            remaining_columns = {row.column for row in remaining}
            if any(row.column in remaining_columns
                   for row in move.produced_terms):
                continue
            result = _canonical_witnesses(remaining + move.produced_terms)
            _require(term_sum(source_terms) == term_sum(result),
                     "coupled relation application changed the exact tensor")
            resources_overlap = any(
                set(left.resource_columns) & set(right.resource_columns)
                for index, left in enumerate(states)
                for right in states[:index]
            )
            baseline = len(states)
            primitive_terms = tuple(sorted(
                state.seed_term.term_key for state in states
            ))
            result_keys = tuple(row.term_key for row in result)
            interface = (len(result) <= baseline
                         and result_keys != primitive_terms)
            output.append(CoupledRelationApplication(
                move.move_id, state_ids,
                tuple(state.seed_id for state in states), owners,
                source_terms, result, len(source_terms), len(result),
                baseline, True, not resources_overlap, interface,
                len(result) < baseline,
            ))
          if stop:
            break
        if stop:
            break
    return tuple(output), cursor, len(processed_ids)


@dataclass(frozen=True, slots=True)
class CrossSeedDiagnostics:
    rows: tuple[CrossSeedCompatibility, ...]
    pair_count: int
    triple_count: int
    compatible_count: int
    strict_synergy_count: int
    primitive_triple_lane_closed: bool
    primitive_triple_literal_count: int
    primitive_triple_orbit_count: int
    primitive_triple_fixed_core_negative_count: int
    coupled_applications: tuple[CoupledRelationApplication, ...] = ()
    coupled_cursor: CoupledSearchCursor | None = None
    coupled_attempt_count: int = 0
    coupled_radius_completed: int = 1
    independent_cursor: CoupledSearchCursor | None = None
    independent_attempt_count: int = 0

    @property
    def diagnostics_sha256(self) -> str:
        return stable_digest(self.to_data(include_rows=False))

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        return {
            "kind": "plan17_cross_seed_independent_compatibility_screen",
            "pair_count": self.pair_count,
            "triple_count": self.triple_count,
            "compatible_count": self.compatible_count,
            "strict_synergy_count": self.strict_synergy_count,
            "primitive_triple_lane_closed": (
                self.primitive_triple_lane_closed
            ),
            "primitive_triple_literal_count": (
                self.primitive_triple_literal_count
            ),
            "primitive_triple_orbit_count": (
                self.primitive_triple_orbit_count
            ),
            "primitive_triple_fixed_core_negative_count": (
                self.primitive_triple_fixed_core_negative_count
            ),
            "joint_relation_application_explored": True,
            "independent_compatibility_attempt_count": (
                self.independent_attempt_count
            ),
            "independent_compatibility_cursor": (
                None if self.independent_cursor is None else {
                    "convention": self.independent_cursor.convention,
                    "cursor_stage": self.independent_cursor.cursor_stage,
                    "processed_attempt_count": (
                        self.independent_cursor.processed_attempt_count
                    ),
                    "next_state_ids": list(
                        self.independent_cursor.next_state_ids
                    ),
                    "next_joint_state_id": (
                        self.independent_cursor.next_joint_state_id
                    ),
                    "processed_prefix_sha256": (
                        self.independent_cursor.processed_prefix_sha256
                    ),
                }
            ),
            "coupled_radius_completed": self.coupled_radius_completed,
            "coupled_attempt_count": self.coupled_attempt_count,
            "coupled_application_count": len(self.coupled_applications),
            "coupled_mathematical_payoff_count": sum(
                row.strict_cost_reduction
                or row.interface_changed_at_primitive_cost
                for row in self.coupled_applications
            ),
            "coupled_coordinate_payoff_count": 0,
            "coupled_coordinate_reconstruction_completed": False,
            "coupled_cursor": (None if self.coupled_cursor is None else {
                "convention": self.coupled_cursor.convention,
                "cursor_stage": self.coupled_cursor.cursor_stage,
                "processed_attempt_count": (
                    self.coupled_cursor.processed_attempt_count
                ),
                "next_move_id": self.coupled_cursor.next_move_id,
                "next_state_ids": list(self.coupled_cursor.next_state_ids),
                "next_required_owner_state_ids": list(
                    self.coupled_cursor.next_required_owner_state_ids
                ),
                "next_joint_state_id": self.coupled_cursor.next_joint_state_id,
                "processed_prefix_sha256": (
                    self.coupled_cursor.processed_prefix_sha256
                ),
            }),
            "joint_normal_form_completeness_claimed": False,
            "joint_search_frontier": (
                "radius_two_coupled_relation_closure_from_radius_one_results"
            ),
            "refinement_count_alone_is_not_rank_progress": True,
            "coupled_applications": ([{
                "application_id": row.application_id,
                "move_id": row.move_id,
                "source_state_ids": list(row.source_state_ids),
                "source_seed_ids": list(row.source_seed_ids),
                "source_cost": row.source_cost,
                "result_cost": row.result_cost,
                "independent_primitive_cost": row.independent_primitive_cost,
                "mathematical_compatible": row.mathematical_compatible,
                "resource_disjoint_screen": row.resource_disjoint_screen,
                "interface_changed_at_primitive_cost": (
                    row.interface_changed_at_primitive_cost
                ),
                "strict_cost_reduction": row.strict_cost_reduction,
            } for row in self.coupled_applications] if include_rows else []),
            "rows": ([{
                "row_id": row.row_id,
                "state_ids": list(row.state_ids),
                "seed_ids": list(row.seed_ids),
                "compatible": row.compatible,
                "reason": row.reason,
                "independent_normal_cost": row.independent_normal_cost,
                "joint_cost": row.joint_cost,
                "strict_synergy": row.strict_synergy,
                "mathematical_compatibility": (
                    row.mathematical_compatibility
                ),
                "resource_disjoint_screen": row.resource_disjoint_screen,
                "coordinate_context_replayed": False,
                "interface_changed_at_primitive_cost": (
                    row.interface_changed_at_primitive_cost
                ),
            } for row in self.rows] if include_rows else []),
        }


def cross_seed_diagnostics(
    campaign: FiberCampaign, *, moves: Sequence[FiberMove] = (),
    primitive_triple_report: Mapping[str, object] | None = None,
    maximum_coupled_attempts: int = MAX_COUPLED_ATTEMPTS,
    maximum_independent_attempts: int = MAX_INDEPENDENT_COMPATIBILITY_ATTEMPTS,
) -> CrossSeedDiagnostics:
    """Screen independent pair/triple unions; never claim a joint search.

    The independent rows are followed by a genuine exact radius-one coupled
    relation closure.  Deeper coupled normal forms remain a named frontier.
    """

    # One cheapest representative per mathematical fibre presentation keeps
    # this finite diagnostic from counting reversible-history cycles as new
    # mechanisms.  The original Q_app states remain in ``campaign.states``.
    by_math: dict[tuple[object, ...], Plan17FiberState] = {}
    for row in campaign.states:
        key = (row.seed_id, tuple(term.term_key for term in row.terms),
               row.goal_pair)
        old = by_math.get(key)
        if old is None or (row.local_radius, row.state_id) < (
            old.local_radius, old.state_id
        ):
            by_math[key] = row
    representatives = tuple(sorted(by_math.values(), key=lambda row: (
        row.seed_id, row.cost, row.state_id,
    )))
    _require(type(maximum_independent_attempts) is int
             and 0 <= maximum_independent_attempts
             <= MAX_INDEPENDENT_COMPATIBILITY_ATTEMPTS,
             "independent compatibility cap is invalid")
    rows = []
    independent_ids = []
    independent_cursor = None
    pair_count = triple_count = 0
    stop = False
    for size in (2, 3):
        for combo in combinations(representatives, size):
            state_ids = tuple(sorted(row.state_id for row in combo))
            if len(independent_ids) >= maximum_independent_attempts:
                # The all-zero synthetic move ID explicitly marks this as a
                # combination cursor rather than a relation cursor.
                independent_cursor = CoupledSearchCursor(
                    "inclusive_first_unvisited_zero_based",
                    "independent_raw_state_combo",
                    len(independent_ids), "0" * 64, state_ids,
                    (),
                    stable_digest({"states": list(state_ids)}),
                    stable_digest(independent_ids),
                )
                stop = True
                break
            independent_ids.append(stable_digest(list(state_ids)))
            if len({row.seed_id for row in combo}) != size:
                continue
            normalized_for_cursor = _normalize_additive_side(tuple(
                term for row in combo for term in row.terms
            ))
            if size == 2:
                pair_count += 1
            else:
                triple_count += 1
            goals = [goal for row in combo for goal in row.goal_pair]
            normalized = normalized_for_cursor
            mathematical = (len(goals) == len(set(goals))
                            and normalized is not None)
            resource_collision = any(
                set(left.resource_columns) & set(right.resource_columns)
                for index, left in enumerate(combo)
                for right in combo[:index]
            )
            rooted = mathematical and not resource_collision
            if len(goals) != len(set(goals)):
                compatible, reason = False, "goal_overlap"
            elif normalized is None:
                compatible, reason = False, "uncancelled_support_collision"
            elif resource_collision:
                compatible, reason = False, "resource_history_collision"
            else:
                compatible, reason = True, "exactly_compatible"
            baseline = size  # each independent seed collapses to one term
            joint = None if normalized is None else len(normalized)
            primitive_terms = tuple(sorted(
                row.seed_term.term_key for row in combo
            ))
            normalized_keys = (() if normalized is None else tuple(
                row.term_key for row in normalized
            ))
            interface_changed = bool(
                mathematical and joint is not None and joint <= baseline
                and normalized_keys != primitive_terms
            )
            synergy = False
            rows.append(CrossSeedCompatibility(
                tuple(row.state_id for row in combo),
                tuple(row.seed_id for row in combo), compatible, reason,
                baseline, joint, synergy, mathematical, rooted,
                interface_changed,
            ))
        if stop:
            break
    report = {} if primitive_triple_report is None \
        else dict(primitive_triple_report)
    literal = int(report.get("raw_core_count", 0))
    orbits = int(report.get("orbit_representative_count", 0))
    negatives = int(report.get("absorption_queries_visited", 0))
    closed = bool(report.get("status") in {
                      "complete_declared_lanes_fixed_core_negative",
                      "complete_declared_lanes_support_word_excluded",
                  }
                  and literal == 10_530 and orbits == 1_757
                  and negatives == orbits)
    coupled, coupled_cursor, coupled_attempts = coupled_relation_search(
        campaign, moves, maximum_attempts=maximum_coupled_attempts,
    )
    coupled_synergy = 0
    return CrossSeedDiagnostics(
        tuple(rows), pair_count, triple_count,
        sum(row.compatible for row in rows),
        coupled_synergy, closed, literal, orbits, negatives,
        coupled, coupled_cursor, coupled_attempts, 1,
        independent_cursor, len(independent_ids),
    )


@dataclass(frozen=True, slots=True)
class FactorizationAtlas:
    replay_atlas_sha256: str
    moves: tuple[FiberMove, ...]
    third_arm_results: tuple[ThirdArmResult, ...]
    relative_exchange_ledger: tuple[RelativeExchangeObstruction, ...]
    fibers: FiberCampaign
    entry_readiness: tuple[TransportReadinessObligation, ...]
    fiber_readiness: tuple[TransportReadinessObligation, ...]
    cross_seed: CrossSeedDiagnostics
    status: str

    @property
    def atlas_sha256(self) -> str:
        return stable_digest(self.to_data(include_rows=False))

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        entry_dispositions = Counter(
            row.disposition for row in self.entry_readiness
        )
        fiber_dispositions = Counter(
            row.disposition for row in self.fiber_readiness
        )
        return {
            "kind": "plan17_factorization_and_seed_fiber_atlas",
            "status": self.status,
            "replay_atlas_sha256": self.replay_atlas_sha256,
            "move_count": len(self.moves),
            "move_kind_histogram": dict(sorted(Counter(
                row.kind for row in self.moves
            ).items())),
            "third_arm_seed_count": len(self.third_arm_results),
            "third_arm_novel_count": sum(
                len(row.novel_arms) for row in self.third_arm_results
            ),
            "third_arm_all_declared_shells_complete": all(
                row.complete for row in self.third_arm_results
            ),
            "relative_exchange_comparison_count": len(
                self.relative_exchange_ledger
            ),
            "relative_exchange_disposition_histogram": dict(sorted(Counter(
                row.disposition for row in self.relative_exchange_ledger
            ).items())),
            "fibers": self.fibers.to_data(include_rows=include_rows),
            "entry_transport_readiness_row_count": len(self.entry_readiness),
            "entry_transport_readiness_disposition_histogram": dict(sorted(
                entry_dispositions.items()
            )),
            "entry_coordinate_guard_ready_count": entry_dispositions[
                "coordinate_guard_ready"
            ],
            "fiber_transport_readiness_row_count": len(self.fiber_readiness),
            "fiber_transport_readiness_disposition_histogram": dict(sorted(
                fiber_dispositions.items()
            )),
            "fiber_coordinate_ready_claimed": False,
            "cross_seed": self.cross_seed.to_data(include_rows=include_rows),
            "cross_seed_synergy_count": (
                self.cross_seed.strict_synergy_count
            ),
            "frontier": {
                "fiber_cursor": self.fibers.to_data(
                    include_rows=False
                )["cursor"],
                "coupled_cursor": self.cross_seed.to_data(
                    include_rows=False
                )[
                    "coupled_cursor"
                ],
                "independent_compatibility_cursor": (
                    self.cross_seed.to_data(include_rows=False)[
                        "independent_compatibility_cursor"
                    ]
                ),
                "coupled_radius_completed": (
                    self.cross_seed.coupled_radius_completed
                ),
                "deeper_coupled_normal_forms": "unknown",
            },
            "moves": ([row.to_data(include_terms=True)
                       for row in self.moves] if include_rows else []),
            "third_arm_results": [
                row.to_data(include_terms=include_rows)
                for row in self.third_arm_results
            ],
            "relative_exchange_ledger": (
                [row.to_data() for row in self.relative_exchange_ledger]
                if include_rows else []
            ),
            "entry_readiness": ([row.to_data(include_terms=True)
                                 for row in self.entry_readiness]
                                if include_rows else []),
            "fiber_readiness": ([row.to_data(include_terms=True)
                                 for row in self.fiber_readiness]
                                if include_rows else []),
            "rank23_algorithm_claimed": False,
            "global_fiber_completeness_claimed": False,
        }


def _compose_report_for_cross_seed() -> Mapping[str, object]:
    """Consume the measured primitive triple lane without creating a cycle."""

    try:
        from u3_plan17_compose import compile_three_seed_campaign
    except ImportError:
        return {}
    return compile_three_seed_campaign().report


@lru_cache(maxsize=1)
def compile_factorization_atlas(
    replay_atlas: ReplayAtlas | None = None, *,
    maximum_local_radius: int = MAX_LOCAL_RADIUS,
    maximum_presentation_cost: int = MAX_PRESENTATION_COST,
    maximum_junction_terms: int = MAX_JUNCTION_TERMS,
    maximum_states: int = DEFAULT_FIBER_STATES,
    maximum_transition_replays: int = DEFAULT_TRANSITION_REPLAYS,
) -> FactorizationAtlas:
    """Run the exact finite factorization and local-fibre campaign."""

    if replay_atlas is None:
        from u3_plan17_replay import compile_replay_atlas
        replay_atlas = compile_replay_atlas()
    from u3_plan15_signing import regenerated_junction_transports

    transports = regenerated_junction_transports()
    by_seed: dict[TermKey, list[SeedFactorization]] = defaultdict(list)
    for row in replay_atlas.factorizations:
        by_seed[row.seed_term.term_key].append(row)
    third = tuple(
        complete_transported_third_arm(
            rows, replay_atlas.factorizations,
        )
        for _, rows in sorted(by_seed.items())
    )
    relative_moves, relative_ledger = compile_transport_relative_moves(
        replay_atlas, transports,
    )
    compact_zero_moves = compile_compact_zero_moves(replay_atlas)
    third_moves = _third_arm_base_moves(third, by_seed)
    base_moves = compile_moves(
        replay_atlas.factorizations, replay_atlas.flips,
        relative_moves + third_moves, compact_zero_moves,
    )
    moves = saturate_moves_under_root(base_moves)
    starts = make_fiber_starts(
        replay_atlas, transports,
        additional_arms={row.seed_term.term_key: row.arms for row in third},
    )
    fibers = explore_seed_fibers(
        starts, moves, maximum_local_radius=maximum_local_radius,
        maximum_presentation_cost=maximum_presentation_cost,
        maximum_junction_terms=maximum_junction_terms,
        maximum_states=maximum_states,
        maximum_transition_replays=maximum_transition_replays,
        companion_by_junction=transport_companion_index(transports),
    )
    readiness = transport_readiness_ledger(
        replay_atlas.entries, transports,
    )
    _require(len(readiness) == 5 * 96,
             "entry transport-readiness ledger is not five by 96")
    fiber_readiness = transport_readiness_ledger(
        fibers.states, transports,
    )
    _require(len(fiber_readiness) == len(fibers.states) * 96,
             "fiber readiness is not exhaustive over Q_app states")
    cross = cross_seed_diagnostics(
        fibers, moves=moves,
        primitive_triple_report=_compose_report_for_cross_seed(),
    )
    status = "unknown_deeper_coupled_normal_form_frontier"
    return FactorizationAtlas(
        replay_atlas.atlas_sha256, moves, third, relative_ledger, fibers,
        readiness, fiber_readiness, cross, status,
    )


def factorization_report(*, include_rows: bool = False) -> dict[str, object]:
    atlas = compile_factorization_atlas()
    payload = atlas.to_data(include_rows=include_rows)
    payload["atlas_sha256"] = atlas.atlas_sha256
    payload["report_sha256"] = stable_digest(payload)
    return payload


__all__ = [
    "DEFAULT_FIBER_STATES", "DEFAULT_TRANSITION_REPLAYS",
    "MAX_FIBER_STATES", "MAX_JUNCTION_TERMS", "MAX_LOCAL_RADIUS",
    "MAX_PRESENTATION_COST", "MAX_THIRD_ARM_CHECKS",
    "MAX_TRANSITION_REPLAYS", "CrossSeedCompatibility",
    "CrossSeedDiagnostics", "CoupledRelationApplication",
    "CoupledSearchCursor", "FactorizationAtlas", "FiberCampaign",
    "FiberCursor", "FiberMove", "FiberTransition", "ParetoStage",
    "Plan17FactorizationError", "Plan17FiberState",
    "RelativeExchangeObstruction", "ThirdArmCursor",
    "ThirdArmResult", "TransportReadinessObligation",
    "apply_fiber_move", "compile_compact_zero_moves",
    "compile_factorization_atlas", "compile_moves",
    "compile_transport_relative_moves", "complete_third_arm",
    "complete_transported_third_arm", "coupled_relation_search",
    "cross_seed_diagnostics",
    "explore_seed_fibers", "factorization_report", "make_fiber_starts",
    "peel_rooted_entry_edge", "peel_stored_edge", "reverse_fiber_move",
    "same_boundary_relative_exchange",
    "saturate_moves_under_root", "transport_companion_index",
    "transport_readiness_ledger",
]
