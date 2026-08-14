#!/usr/bin/env python3
"""Literal rooted exchanges and exact 729-cell defect calculus for Plan 18.

This layer is intentionally independent of search order.  It reconstructs a
three-seed open core from the *signed* coordinate block fixture, applies one
exact local substitution by tagged occurrence, cancels only literal inverse
terms, and recomputes both the universal support defect ``V`` and the exact
fixed-locus flexible defects ``U0/U1``.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from plan14_records import add_sparse, flatten_tensor_entries, negate_sparse
from plan17_records import SparseEntries, TermKey, TermWitness, term_sum
from plan18_records import (
    DirectedExactRelation,
    SingleSeedTerminal,
    TerminalRoute,
)
from tensor_scheme import RankOneTerm
from u3_anchor import fixed_anchor, spatial_class
from u3_branch import stable_digest
from u3_compiler import compile_columns, raw_dictionary
from u3_flexible_lift import FLEXIBLE_PROFILES
from u3_plan14_blocks import coordinate_block26_control
from u3_plan17_compose import ThreeSeedCore, _canonical_seed_terms


class Plan18CoverError(ValueError):
    """A root, exact substitution, owner ledger, or defect claim is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan18CoverError(message)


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


def witness_from_rank_one(column: int, term: RankOneTerm) -> TermWitness:
    """Make one literal witness without changing the supplied signing."""

    records = compile_columns()
    record = records[column]
    entries = flatten_tensor_entries(term.expand())
    factors = tuple(tuple(int(value) for value in factor)
                    for factor in term.factors)
    spatial = spatial_class(record)
    flexible = record.profile in FLEXIBLE_PROFILES
    return TermWitness(
        column, entries, factors, spatial, record.profile, flexible,
        _witness_digest(column, entries, factors, spatial, record.profile,
                        flexible),
    )


def negate_witness(term: TermWitness) -> TermWitness:
    """Return the literal additive inverse by negating one factor."""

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


def _valid_digest(value: object) -> bool:
    return (type(value) is str and len(value) == 64
            and all(character in "0123456789abcdef" for character in value))


def _term_key_data(value: TermKey) -> list[object]:
    return [value[0], [list(row) for row in value[1]]]


def _canonical_term_keys(
    values: Sequence[TermKey], *, allow_empty: bool = True,
) -> bool:
    rows = tuple(values)
    return (
        (allow_empty or bool(rows))
        and rows == tuple(sorted(set(rows)))
        and all(
            type(column) is int and 0 <= column < 91_125
            and entries == tuple(sorted(entries))
            and len({cell for cell, _ in entries}) == len(entries)
            and all(type(cell) is int and 0 <= cell < 729
                    and type(coefficient) is int and coefficient
                    for cell, coefficient in entries)
            for column, entries in rows
        )
    )


@dataclass(frozen=True, slots=True)
class TaggedTerm:
    """One exact live occurrence and every seed/fringe owner it inherited."""

    witness: TermWitness
    owners: tuple[str, ...]
    origin: str

    def __post_init__(self) -> None:
        _require(type(self.witness) is TermWitness
                 and self.owners == tuple(sorted(set(self.owners)))
                 and self.owners
                 and type(self.origin) is str and self.origin,
                 "tagged term lost its witness, owner, or origin")

    @property
    def term_key(self) -> TermKey:
        return self.witness.term_key

    def to_data(self) -> dict[str, object]:
        return {
            "term": self.witness.to_data(),
            "owners": list(self.owners),
            "origin": self.origin,
        }


@dataclass(frozen=True, slots=True)
class ExchangePathStep:
    step_kind: str
    operation_id: str
    route_id: str | None
    common_action_id: str
    consumed_term_keys: tuple[TermKey, ...]
    produced_term_keys: tuple[TermKey, ...]
    owner_assignment: tuple[tuple[TermKey, tuple[str, ...]], ...]
    canceled_pairs: tuple[tuple[TermKey, TermKey], ...]
    consumed_seed_slots: tuple[int, ...]
    fringe_cancellation_columns: tuple[int, ...]
    resource_columns_added: tuple[int, ...]
    companion_ports_added: tuple[TermKey, ...]
    pre_normalization_weight: int
    path_peak_weight: int

    def __post_init__(self) -> None:
        _require(
            self.step_kind in {"seed_terminal", "exact_relation"}
            and _valid_digest(self.operation_id)
            and ((self.step_kind == "seed_terminal"
                  and _valid_digest(self.route_id))
                 or (self.step_kind == "exact_relation"
                     and self.route_id is None))
            and type(self.common_action_id) is str and self.common_action_id
            and _canonical_term_keys(self.consumed_term_keys,
                                     allow_empty=False)
            and _canonical_term_keys(self.produced_term_keys,
                                     allow_empty=False)
            and self.owner_assignment == tuple(sorted(
                self.owner_assignment, key=lambda row: row[0]
            ))
            and tuple(row[0] for row in self.owner_assignment)
            == self.consumed_term_keys
            and all(owners == tuple(sorted(set(owners))) and owners
                    and all(type(owner) is str and owner for owner in owners)
                    for _, owners in self.owner_assignment)
            and self.canceled_pairs == tuple(sorted(self.canceled_pairs))
            and all(
                left[0] == right[0]
                and left[1] == negate_sparse(right[1])
                for left, right in self.canceled_pairs
            )
            and self.consumed_seed_slots
            == tuple(sorted(set(self.consumed_seed_slots)))
            and all(type(slot) is int and 0 <= slot < 3
                    for slot in self.consumed_seed_slots)
            and self.fringe_cancellation_columns
            == tuple(sorted(set(self.fringe_cancellation_columns)))
            and self.resource_columns_added
            == tuple(sorted(set(self.resource_columns_added)))
            and self.companion_ports_added
            == tuple(sorted(set(self.companion_ports_added)))
            and _canonical_term_keys(self.companion_ports_added)
            and type(self.pre_normalization_weight) is int
            and self.pre_normalization_weight >= 0
            and type(self.path_peak_weight) is int
            and self.path_peak_weight >= self.pre_normalization_weight,
            "exchange step ledger is malformed",
        )

    @property
    def relation_id(self) -> str:
        """Compatibility alias for callers that index path operations."""

        return self.operation_id

    def to_data(self) -> dict[str, object]:
        return {
            "step_kind": self.step_kind,
            "operation_id": self.operation_id,
            "route_id": self.route_id,
            "common_action_id": self.common_action_id,
            "consumed": [_term_key_data(row)
                         for row in self.consumed_term_keys],
            "produced": [_term_key_data(row)
                         for row in self.produced_term_keys],
            "owner_assignment": [
                [_term_key_data(term), list(owners)]
                for term, owners in self.owner_assignment
            ],
            "canceled_pairs": [
                [_term_key_data(left), _term_key_data(right)]
                for left, right in self.canceled_pairs
            ],
            "consumed_seed_slots": list(self.consumed_seed_slots),
            "fringe_cancellation_columns": list(
                self.fringe_cancellation_columns
            ),
            "resource_columns_added": list(self.resource_columns_added),
            "companion_ports_added": [
                _term_key_data(row) for row in self.companion_ports_added
            ],
            "pre_normalization_weight": self.pre_normalization_weight,
            "path_peak_weight": self.path_peak_weight,
        }


@dataclass(frozen=True, slots=True)
class DefectProfile:
    """Exact masks and residual trace for one discovery coefficient point."""

    v_cells: tuple[int, ...]
    u_c_cells: tuple[int, ...]
    u0_cells: tuple[int, ...]
    u1_cells: tuple[int, ...]
    incidence_multiplicities: tuple[int, ...]
    flexible_multiplicities: tuple[int, ...]
    nonlinear_residuals: tuple[Fraction, ...]
    input_binding: str

    def __post_init__(self) -> None:
        cell_sets = (self.v_cells, self.u_c_cells,
                     self.u0_cells, self.u1_cells)
        _require(
            all(values == tuple(sorted(set(values)))
                and all(type(cell) is int and 0 <= cell < 729
                        for cell in values)
                for values in cell_sets)
            and len(self.incidence_multiplicities) == 729
            and len(self.flexible_multiplicities) == 729
            and len(self.nonlinear_residuals) == 729
            and all(type(value) is int and value >= 0
                    for value in self.incidence_multiplicities)
            and all(type(value) is int and value >= 0
                    for value in self.flexible_multiplicities)
            and all(flexible <= incidence for flexible, incidence in zip(
                self.flexible_multiplicities,
                self.incidence_multiplicities,
            ))
            and all(type(value) is Fraction
                    for value in self.nonlinear_residuals)
            and _valid_digest(self.input_binding),
            "defect profile does not cover 729 exact cells",
        )
        _, _, target_mask, _ = raw_dictionary()
        expected_v = tuple(
            cell for cell, count in enumerate(self.incidence_multiplicities)
            if (((target_mask >> cell) & 1) and count == 0)
            or (not ((target_mask >> cell) & 1) and count == 1)
        )
        expected_u0 = tuple(
            cell for cell, (count, residual) in enumerate(zip(
                self.flexible_multiplicities, self.nonlinear_residuals,
            )) if count == 0 and residual != 0
        )
        expected_u1 = tuple(
            cell for cell, (count, residual) in enumerate(zip(
                self.flexible_multiplicities, self.nonlinear_residuals,
            )) if count == 1 and residual == 0
        )
        _require(self.v_cells == expected_v
                 and self.u0_cells == expected_u0
                 and self.u1_cells == expected_u1,
                 "defect masks do not replay their exact traces")

    @property
    def private_cells(self) -> tuple[int, ...]:
        """Compatibility alias for the exact open-boundary defect ``U_C``."""

        return self.u_c_cells

    @property
    def score(self) -> tuple[int, int]:
        return len(self.u0_cells), len(self.u1_cells)

    @property
    def support_feasible(self) -> bool:
        return not self.v_cells

    @property
    def fixed_locus_feasible(self) -> bool:
        return not self.u0_cells and not self.u1_cells

    def to_data(self, *, include_trace: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "v_cells": list(self.v_cells),
            "u_c_cells": list(self.u_c_cells),
            "private_cells": list(self.u_c_cells),
            "u0_cells": list(self.u0_cells),
            "u1_cells": list(self.u1_cells),
            "score": list(self.score),
            "support_feasible": self.support_feasible,
            "fixed_locus_feasible": self.fixed_locus_feasible,
        }
        if include_trace:
            data["incidence_multiplicities"] = list(
                self.incidence_multiplicities
            )
            data["flexible_multiplicities"] = list(
                self.flexible_multiplicities
            )
            data["nonlinear_residuals"] = [
                [value.numerator, value.denominator]
                for value in self.nonlinear_residuals
            ]
        return data


@dataclass(frozen=True, slots=True)
class RootedExchangeState:
    """One exact open presentation in the fixed block-root context."""

    core_id: str
    lane: str
    goal_pairs: tuple[tuple[int, int], ...]
    boundary_entries: SparseEntries
    root_seed_columns: tuple[int, int, int]
    root_removed_singletons: tuple[int, ...]
    root_support_indices: tuple[int, ...]
    root_known_indices: tuple[int, ...]
    terms: tuple[TaggedTerm, ...]
    consumed_seed_slots: tuple[int, ...]
    terminal_ids: tuple[str, ...]
    route_ids: tuple[str, ...]
    path: tuple[ExchangePathStep, ...]
    peak_weight: int
    authority: str
    origin_entry_ids: tuple[str, ...]
    resource_columns: tuple[int, ...]
    causal_terms: tuple[TermKey, ...]
    companion_ports: tuple[TermKey, ...]
    common_action_id: str
    defect: DefectProfile

    def __post_init__(self) -> None:
        _validate_rooted_state(self)

    @property
    def witnesses(self) -> tuple[TermWitness, ...]:
        return tuple(row.witness for row in self.terms)

    @property
    def support_indices(self) -> tuple[int, ...]:
        return tuple(sorted(row.witness.column for row in self.terms))

    @property
    def state_key(self) -> tuple[object, ...]:
        return (self.state_id,)

    @property
    def continuation_key(self) -> tuple[object, ...]:
        return (
            self.core_id, self.lane, self.goal_pairs,
            tuple((row.witness.term_sha256, row.owners, row.origin)
                  for row in self.terms),
            self.consumed_seed_slots, self.terminal_ids, self.route_ids,
            self.origin_entry_ids, self.resource_columns,
            self.causal_terms, self.companion_ports, self.common_action_id,
            self.peak_weight, len(self.path), self.authority,
        )

    @property
    def state_id(self) -> str:
        return stable_digest({
            "schema": "plan18_rooted_exchange_state_v1",
            "core": self.core_id,
            "lane": self.lane,
            "goal_pairs": [list(row) for row in self.goal_pairs],
            "boundary": [list(row) for row in self.boundary_entries],
            "root_seed_columns": list(self.root_seed_columns),
            "root_removed_singletons": list(self.root_removed_singletons),
            "root_support_indices": list(self.root_support_indices),
            "root_known_indices": list(self.root_known_indices),
            "terms": [row.to_data() for row in self.terms],
            "consumed_seed_slots": list(self.consumed_seed_slots),
            "terminals": list(self.terminal_ids),
            "routes": list(self.route_ids),
            "path": [row.to_data() for row in self.path],
            "peak_weight": self.peak_weight,
            "authority": self.authority,
            "origin_entry_ids": list(self.origin_entry_ids),
            "resource_columns": list(self.resource_columns),
            "causal_terms": [_term_key_data(row) for row in self.causal_terms],
            "companion_ports": [_term_key_data(row)
                                for row in self.companion_ports],
            "common_action_id": self.common_action_id,
        })

    @property
    def discovery_id(self) -> str:
        return self.state_id

    @property
    def rooted_context_id(self) -> str:
        return self.core_id

    @property
    def path_ids(self) -> tuple[str, ...]:
        return tuple(step.operation_id for step in self.path)


def _root_context_id(state: RootedExchangeState) -> str:
    records = compile_columns()
    target_cells = set(_target_entries())
    target_cell_ids = {cell for cell, _ in target_cells}
    private = tuple(sorted(
        (cell, coefficient, owners[0])
        for cell, coefficient in state.boundary_entries
        for owners in (tuple(
            column for column in state.root_support_indices
            if cell in records[column].box_cells
        ),)
        if cell not in target_cell_ids and coefficient == 1
        and len(owners) == 1 and owners[0] in state.root_seed_columns
    ))
    return stable_digest({
        "schema": "plan17_three_seed_open_core_v1",
        "lane": state.lane,
        "seeds": list(state.root_seed_columns),
        "goal_pairs": [list(pair) for pair in state.goal_pairs],
        "removed_singletons": list(state.root_removed_singletons),
        "support": list(state.root_support_indices),
        "known": list(state.root_known_indices),
        "boundary": [list(row) for row in state.boundary_entries],
        "private_zero_target_cells": [list(row) for row in private],
    })


@lru_cache(maxsize=1)
def _sealed_anchor_digests() -> tuple[tuple[int, str], ...]:
    anchor = fixed_anchor()
    return tuple(
        (column, witness_from_rank_one(column, term).term_sha256)
        for column, term in zip(anchor.indices, anchor.decomposition.terms)
    )


@lru_cache(maxsize=4_096)
def _literal_root_terms(
    seed_columns: tuple[int, int, int],
    removed_singletons: tuple[int, ...],
) -> tuple[TaggedTerm, ...]:
    """Rebuild the immutable block-root occurrence ledger once per core."""

    block = coordinate_block26_control()
    block_terms = {
        column: witness_from_rank_one(column, term)
        for column, term in zip(block.indices, block.decomposition.terms)
    }
    seed_terms = {
        column: witness_from_rank_one(column, term)
        for column, term in _canonical_seed_terms(seed_columns).items()
    }
    anchor_columns = set(fixed_anchor().indices)
    removed = set(removed_singletons)
    rows = []
    for column, witness in sorted(block_terms.items()):
        if column in removed:
            continue
        kind = "anchor" if column in anchor_columns else "fringe"
        origin = f"{kind}:{column}"
        rows.append(TaggedTerm(witness, (origin,), origin))
    for slot, column in enumerate(seed_columns):
        origin = f"seed:{slot}:{column}"
        rows.append(TaggedTerm(seed_terms[column], (origin,), origin))
    return _canonical_tagged(rows)


def _operation_digest(
    step_kind: str, consumed: tuple[TermKey, ...],
    produced: tuple[TermKey, ...], *, goal_pair: tuple[int, int] | None,
) -> str:
    if step_kind == "exact_relation":
        return stable_digest({
            "schema": "plan18_directed_exact_relation_v1",
            "required": [_term_key_data(row) for row in consumed],
            "produced": [_term_key_data(row) for row in produced],
        })
    _require(len(consumed) == 1 and goal_pair is not None,
             "terminal path step lost its primitive seed or goal pair")
    return stable_digest({
        "schema": "plan18_mathematical_seed_terminal_v1",
        "seed": _term_key_data(consumed[0]),
        "goal_pair": list(goal_pair),
        "endpoint": [_term_key_data(row) for row in produced],
    })


@lru_cache(maxsize=1)
def _declared_atlas_indices() -> tuple[
    Mapping[str, SingleSeedTerminal],
    Mapping[str, tuple[SingleSeedTerminal, TerminalRoute]],
    Mapping[str, DirectedExactRelation],
]:
    """Load the authenticated grammar lazily, outside the import cycle."""

    from u3_plan18_terminals import compile_terminal_atlas

    atlas = compile_terminal_atlas()
    terminals = {row.terminal_id: row for row in atlas.terminals}
    routes = {
        route.route_id: (terminal, route)
        for terminal in atlas.terminals for route in terminal.routes
    }
    relations = {
        row.directed_id: row for row in atlas.directed_relations
    }
    _require(
        len(terminals) == len(atlas.terminals)
        and len(routes) == sum(len(row.routes) for row in atlas.terminals)
        and len(relations) == len(atlas.directed_relations),
        "authenticated terminal atlas indices are not injective",
    )
    return terminals, routes, relations


@lru_cache(maxsize=1)
def _relation_companion_index() -> Mapping[TermKey, tuple[TermKey, ...]]:
    """Rebuild the companion-port semantics used by Plan 17 moves."""

    from u3_plan15_signing import regenerated_junction_transports
    from u3_plan17_factorizations import transport_companion_index

    return transport_companion_index(regenerated_junction_transports())


def _relation_context_additions(
    relation: DirectedExactRelation, *, existing_resources: set[int],
    existing_companions: set[TermKey],
) -> tuple[tuple[int, ...], tuple[TermKey, ...]]:
    footprint = {
        row.column
        for row in relation.required_terms + relation.produced_terms
    }
    companion_index = _relation_companion_index()
    companions = {
        port for row in relation.produced_terms
        for port in companion_index.get(row.term_key, ())
    }
    return (
        tuple(sorted(footprint - existing_resources)),
        tuple(sorted(companions - existing_companions)),
    )


def _replay_exchange_path(
    state: RootedExchangeState, root_terms: tuple[TaggedTerm, ...],
    seed_goals: Mapping[int, tuple[int, int]],
) -> None:
    """Replay exact live keys, owners, cancellations, and aggregate ledgers."""

    terminal_by_id, route_by_id, relation_by_id = _declared_atlas_indices()
    live: dict[
        TermKey, tuple[TermWitness, tuple[str, ...], str]
    ] = {
        row.term_key: (row.witness, row.owners, row.origin)
        for row in root_terms
    }
    causal = {
        row.term_key for row in root_terms if row.origin.startswith("seed:")
    }
    consumed_slots: set[int] = set()
    resources: set[int] = set()
    companions: set[TermKey] = set()
    origins: set[str] = set()
    peak = 23
    authority = "literal_block_root"
    anchor_columns = set(fixed_anchor().indices)
    _require(state.common_action_id == "identity",
             "fixed-root common action is not the derived identity")

    for step in state.path:
        consumed = step.consumed_term_keys
        produced = step.produced_term_keys
        _require(all(key in live for key in consumed),
                 "exchange path consumes an absent exact source")
        expected_assignment = tuple(
            (key, live[key][1]) for key in consumed
        )
        _require(step.owner_assignment == expected_assignment,
                 "exchange path owner assignment lost exact provenance")

        if step.step_kind == "seed_terminal":
            _require(step.operation_id in terminal_by_id
                     and step.route_id in route_by_id,
                     "exchange terminal/route is outside the declared atlas")
            terminal = terminal_by_id[step.operation_id]
            route_terminal, route = route_by_id[step.route_id]
            _require(route_terminal == terminal
                     and len(consumed) == 1
                     and consumed[0][0] in seed_goals
                     and terminal.goal_pair == seed_goals[consumed[0][0]],
                     "terminal route migrated outside its rooted seed/goal")
            required_witnesses = (terminal.seed_term,)
            produced_witnesses = terminal.endpoint_terms
            _require(
                step.resource_columns_added == route.resource_columns
                and step.companion_ports_added == route.companion_ports
                and set(route.causal_terms)
                == {row.term_key for row in produced_witnesses},
                "terminal path differs from its route occurrence ledgers",
            )
            origins.update(route.origin_entry_ids)
            authority = (
                "declared_grammar_rooted"
                if route.declared_grammar_rooted and authority in {
                    "literal_block_root", "declared_grammar_rooted",
                } else "exact_local_substitution"
            )
        else:
            _require(step.operation_id in relation_by_id,
                     "exchange relation is outside the declared exact atlas")
            relation = relation_by_id[step.operation_id]
            required_witnesses = relation.required_terms
            produced_witnesses = relation.produced_terms
            relation_resources, relation_companions = (
                _relation_context_additions(
                    relation, existing_resources=resources,
                    existing_companions=companions,
                )
            )
            _require(
                step.resource_columns_added == relation_resources
                and step.companion_ports_added == relation_companions,
                "relation path differs from its derived move context",
            )
            authority = (
                "declared_grammar_rooted"
                if authority in {
                    "literal_block_root", "declared_grammar_rooted",
                } else "exact_local_substitution"
            )
        _require(
            consumed == tuple(row.term_key for row in required_witnesses)
            and produced == tuple(row.term_key for row in produced_witnesses)
            and step.operation_id == _operation_digest(
                step.step_kind, consumed, produced,
                goal_pair=(terminal.goal_pair
                           if step.step_kind == "seed_terminal" else None),
            ),
            "exchange operation ID does not bind its exact atlas sides",
        )
        _require(all(
            live[row.term_key][0] == row for row in required_witnesses
        ), "exchange source changed its authenticated literal factors")

        inherited = tuple(sorted({
            owner for _, owners in expected_assignment for owner in owners
        }))
        origin = (f"terminal:{step.operation_id}"
                  if step.step_kind == "seed_terminal"
                  else f"relation:{step.operation_id}")
        remaining = [
            (witness, owners, old_origin)
            for key, (witness, owners, old_origin) in sorted(live.items())
            if key not in set(consumed)
        ]
        pending: dict[
            TermKey, list[tuple[TermWitness, tuple[str, ...], str]]
        ] = defaultdict(list)
        canceled = []
        canceled_occurrences = []
        pre_rows = remaining + [
            (witness, inherited, origin) for witness in produced_witnesses
        ]
        _require(step.pre_normalization_weight == len(pre_rows),
                 "exchange step pre-normalization cost does not replay")
        for row in pre_rows:
            key = row[0].term_key
            inverse = (key[0], negate_sparse(key[1]))
            if pending.get(inverse):
                other = pending[inverse].pop()
                if not pending[inverse]:
                    del pending[inverse]
                _require(key[0] not in anchor_columns,
                         "exchange path cancels a sealed anchor term")
                canceled.append((other[0].term_key, key))
                canceled_occurrences.extend((other, row))
            else:
                pending[key].append(row)
        expected_canceled = tuple(sorted(canceled))
        _require(step.canceled_pairs == expected_canceled,
                 "exchange path inverse-cancellation ledger does not replay")

        next_rows = tuple(
            row for bucket in pending.values() for row in bucket
        )
        _require(
            len({row[0] for row in next_rows}) == len(next_rows)
            and len({row[0].column for row in next_rows}) == len(next_rows),
            "exchange path retains a repeated term/support column",
        )
        live = {
            row[0].term_key: (row[0], row[1], row[2]) for row in next_rows
        }

        for _, owners in expected_assignment:
            for owner in owners:
                slot = _seed_slot(owner)
                if slot is not None:
                    consumed_slots.add(slot)
        fringe = set()
        for witness, owners, _ in canceled_occurrences:
            for owner in owners:
                slot = _seed_slot(owner)
                if slot is not None:
                    consumed_slots.add(slot)
                elif owner.startswith("fringe:"):
                    fringe.add(witness.column)
        _require(step.consumed_seed_slots == tuple(sorted(consumed_slots))
                 and step.fringe_cancellation_columns
                 == tuple(sorted(fringe)),
                 "exchange path seed/fringe consumption does not replay")

        _require(not (resources & set(step.resource_columns_added)),
                 "exchange path repeats a newly-added resource column")
        resources.update(step.resource_columns_added)
        companions.update(step.companion_ports_added)
        causal.difference_update(consumed)
        causal.update(produced)
        causal.intersection_update(live)

        expected_peak = max(peak, step.pre_normalization_weight)
        if step.step_kind == "seed_terminal":
            expected_peak = max(
                expected_peak,
                len(pre_rows) - len(produced_witnesses) + route.peak_cost,
            )
        _require(step.path_peak_weight == expected_peak,
                 "exchange path peak does not replay its exact route")
        peak = step.path_peak_weight

    expected_terms = tuple(sorted((
        TaggedTerm(witness, owners, origin)
        for witness, owners, origin in live.values()
    ), key=lambda row: row.term_key))
    _require(state.terms == expected_terms,
             "exchange path does not reconstruct the final occurrence word")
    _require(state.causal_terms == tuple(sorted(causal))
             and state.companion_ports == tuple(sorted(companions))
             and state.resource_columns == tuple(sorted(resources))
             and state.origin_entry_ids == tuple(sorted(origins))
             and state.consumed_seed_slots == tuple(sorted(consumed_slots))
             and state.peak_weight == peak
             and state.authority == authority,
             "exchange path aggregate ledgers do not replay")


def _validate_rooted_state(state: RootedExchangeState) -> None:
    _require(
        _valid_digest(state.core_id)
        and state.lane in {
            "observed_orbit_triple", "mixed_high_low_low",
        }
        and state.goal_pairs == tuple(sorted(set(state.goal_pairs)))
        and len(state.goal_pairs) == 3
        and all(len(pair) == 2 and pair[0] < pair[1]
                and all(type(cell) is int and 0 <= cell < 729
                        for cell in pair)
                for pair in state.goal_pairs)
        and len({cell for pair in state.goal_pairs for cell in pair}) == 6
        and state.boundary_entries == tuple(sorted(state.boundary_entries))
        and state.boundary_entries
        and len({cell for cell, _ in state.boundary_entries})
        == len(state.boundary_entries)
        and all(type(cell) is int and 0 <= cell < 729
                and type(coefficient) is int and coefficient
                for cell, coefficient in state.boundary_entries)
        and state.root_seed_columns
        == tuple(sorted(set(state.root_seed_columns)))
        and len(state.root_seed_columns) == 3
        and state.root_removed_singletons
        == tuple(sorted(set(state.root_removed_singletons)))
        and len(state.root_removed_singletons) == 6
        and state.root_support_indices
        == tuple(sorted(set(state.root_support_indices)))
        and len(state.root_support_indices) == 23
        and state.root_known_indices
        == tuple(sorted(set(state.root_known_indices)))
        and len(state.root_known_indices) == 10,
        "rooted exchange context is malformed",
    )
    block = coordinate_block26_control()
    anchor = fixed_anchor()
    _require(
        state.root_support_indices == tuple(sorted(
            (set(block.indices) - set(state.root_removed_singletons))
            | set(state.root_seed_columns)
        ))
        and state.root_known_indices
        == tuple(sorted(anchor.indices + state.root_seed_columns)),
        "rooted exchange context differs from the block-26 construction",
    )
    from u3_plan14_molecules import (
        open_seed_molecules,
        singleton_index_by_goal,
    )
    molecule_by_seed = {row.seed_index: row for row in open_seed_molecules()}
    singleton_by_goal = singleton_index_by_goal()
    _require(
        all(seed in molecule_by_seed for seed in state.root_seed_columns)
        and state.goal_pairs == tuple(sorted(
            molecule_by_seed[seed].goal_pair
            for seed in state.root_seed_columns
        ))
        and state.root_removed_singletons == tuple(sorted(
            singleton_by_goal[goal]
            for pair in state.goal_pairs for goal in pair
        )),
        "root seed, goal, and removed-singleton context disagree",
    )
    root_terms = _literal_root_terms(
        state.root_seed_columns, state.root_removed_singletons,
    )
    _require(_root_context_id(state) == state.core_id,
             "root context fields do not bind the core ID")
    _require(
        state.terms == tuple(sorted(state.terms,
                                    key=lambda row: row.term_key))
        and state.terms
        and len({row.term_key for row in state.terms}) == len(state.terms)
        and len({row.witness.column for row in state.terms})
        == len(state.terms)
        and all(type(row) is TaggedTerm for row in state.terms),
        "rooted exchange terms are empty, duplicated, or noncanonical",
    )
    anchor_columns = set(anchor.indices)
    root_owner_by_column = {
        column: ((f"anchor:{column}",) if column in anchor_columns
                 else (f"seed:{state.root_seed_columns.index(column)}:{column}",)
                 if column in state.root_seed_columns
                 else (f"fringe:{column}",))
        for column in state.root_support_indices
    }
    allowed_owners = {
        owner for owners in root_owner_by_column.values() for owner in owners
    }
    _require(
        all(set(row.owners) <= allowed_owners for row in state.terms)
        and all(
            row.origin in allowed_owners
            or (row.origin.startswith("terminal:")
                and _valid_digest(row.origin.removeprefix("terminal:")))
            or (row.origin.startswith("relation:")
                and _valid_digest(row.origin.removeprefix("relation:")))
            for row in state.terms
        ),
        "live occurrence owner or origin left the rooted owner universe",
    )
    expected_anchor = dict(_sealed_anchor_digests())
    live = {row.witness.column: row.witness for row in state.terms}
    _require(all(column in live
                 and live[column].term_sha256 == digest
                 for column, digest in expected_anchor.items()),
             "sealed anchor factor point changed")
    _require(
        state.consumed_seed_slots
        == tuple(sorted(set(state.consumed_seed_slots)))
        and all(type(slot) is int and 0 <= slot < 3
                for slot in state.consumed_seed_slots)
        and len(state.consumed_seed_slots) <= 3
        and state.terminal_ids == tuple(sorted(set(state.terminal_ids)))
        and all(_valid_digest(value) for value in state.terminal_ids)
        and state.route_ids == tuple(sorted(set(state.route_ids)))
        and all(_valid_digest(value) for value in state.route_ids)
        and state.origin_entry_ids
        == tuple(sorted(set(state.origin_entry_ids)))
        and all(_valid_digest(value) for value in state.origin_entry_ids)
        and state.resource_columns
        == tuple(sorted(set(state.resource_columns)))
        and all(type(column) is int and 0 <= column < 91_125
                for column in state.resource_columns)
        and _canonical_term_keys(state.causal_terms)
        and set(state.causal_terms) <= {row.term_key for row in state.terms}
        and _canonical_term_keys(state.companion_ports)
        and type(state.common_action_id) is str and state.common_action_id
        and type(state.peak_weight) is int
        and state.peak_weight >= len(state.terms)
        and state.authority in {
            "literal_block_root", "exact_local_substitution",
            "declared_grammar_rooted",
        },
        "rooted exchange ledgers are malformed",
    )
    _require(
        all(type(step) is ExchangePathStep
            and step.common_action_id == state.common_action_id
            for step in state.path)
        and tuple(sorted(
            step.operation_id for step in state.path
            if step.step_kind == "seed_terminal"
        )) == state.terminal_ids
        and tuple(sorted(
            step.route_id for step in state.path
            if step.step_kind == "seed_terminal"
        )) == state.route_ids
        and state.resource_columns == tuple(sorted({
            column for step in state.path
            for column in step.resource_columns_added
        }))
        and set(state.companion_ports) == {
            port for step in state.path for port in step.companion_ports_added
        }
        and state.peak_weight == max(
            (23, *(step.path_peak_weight for step in state.path))
        ),
        "rooted exchange path and aggregate ledgers disagree",
    )
    _replay_exchange_path(
        state, root_terms,
        {seed: molecule_by_seed[seed].goal_pair
         for seed in state.root_seed_columns},
    )
    if state.path:
        _require(state.consumed_seed_slots
                 == state.path[-1].consumed_seed_slots,
                 "consumed seed slots do not match the path ledger")
    _require(
        add_sparse(term_sum(state.witnesses), negate_sparse(_target_entries()))
        == state.boundary_entries,
        "rooted exchange no longer replays M3 plus its boundary",
    )
    _require(type(state.defect) is DefectProfile,
             "stored defect has the wrong record type")
    expected_defect = defect_profile(
        state.terms, boundary_entries=state.boundary_entries,
    )
    _require(state.defect == expected_defect,
             "stored defect does not exactly replay the literal state")
    _require(state.defect.v_cells == state.defect.u_c_cells,
             "exact endpoint violates V(W)=U_C(W)")
    if not state.path:
        _require(not state.terminal_ids and not state.route_ids
                 and not state.consumed_seed_slots
                 and not state.origin_entry_ids
                 and not state.resource_columns
                 and not state.companion_ports
                 and state.authority == "literal_block_root"
                 and state.peak_weight == 23,
                 "literal root carries derived path authority")
        _require(all(
            row.owners == root_owner_by_column[row.witness.column]
            and row.origin == row.owners[0]
            for row in state.terms
        ), "literal root occurrence ownership changed")


def _canonical_tagged(values: Iterable[TaggedTerm]) -> tuple[TaggedTerm, ...]:
    rows = tuple(sorted(values, key=lambda row: row.term_key))
    _require(len({row.term_key for row in rows}) == len(rows),
             "live exact term is repeated")
    _require(len({row.witness.column for row in rows}) == len(rows),
             "remaining support column is repeated")
    return rows


def _target_entries() -> SparseEntries:
    _, _, target, _ = raw_dictionary()
    return tuple((cell, 1) for cell in range(729) if (target >> cell) & 1)


def _defect_input_binding(
    witnesses: Sequence[TermWitness], boundary_entries: SparseEntries,
) -> str:
    return stable_digest({
        "schema": "plan18_defect_input_v1",
        "terms": [row.term_sha256 for row in witnesses],
        "boundary": [list(row) for row in boundary_entries],
    })


def defect_profile(
    terms: Sequence[TaggedTerm] | Sequence[TermWitness],
    *, boundary_entries: SparseEntries = (),
) -> DefectProfile:
    """Compute literal ``V``, private diagnostics, residuals and ``U0/U1``."""

    witnesses = tuple(
        row.witness if isinstance(row, TaggedTerm) else row for row in terms
    )
    _require(witnesses and all(type(row) is TermWitness for row in witnesses)
             and len({row.term_key for row in witnesses}) == len(witnesses)
             and len({row.column for row in witnesses}) == len(witnesses),
             "defect input is not a distinct exact-support word")
    records = compile_columns()
    _, _, target_mask, _ = raw_dictionary()
    incidence = [0] * 729
    flexible = [0] * 729
    nonlinear_sum = [Fraction(0)] * 729
    for witness in witnesses:
        record = records[witness.column]
        _require(
            witness.support_masks == record.factor_support_masks
            and witness.profile == record.profile
            and witness.flexible == (record.profile in FLEXIBLE_PROFILES)
            and {cell for cell, _ in witness.entries}
            == set(record.box_cells),
            "defect witness changed its factor support or flexible type",
        )
        for cell in record.box_cells:
            incidence[cell] += 1
            if witness.flexible:
                flexible[cell] += 1
        if not witness.flexible:
            for cell, value in witness.entries:
                nonlinear_sum[cell] += Fraction(value)
    residual = tuple(
        Fraction((target_mask >> cell) & 1) - nonlinear_sum[cell]
        for cell in range(729)
    )
    v = tuple(cell for cell in range(729)
              if (((target_mask >> cell) & 1) and incidence[cell] == 0)
              or (not ((target_mask >> cell) & 1) and incidence[cell] == 1))
    private = tuple(cell for cell, coefficient in boundary_entries
                    if coefficient and incidence[cell] == 1)
    u0 = tuple(cell for cell in range(729)
               if flexible[cell] == 0 and residual[cell] != 0)
    u1 = tuple(cell for cell in range(729)
               if flexible[cell] == 1 and residual[cell] == 0)
    return DefectProfile(
        v, private, u0, u1, tuple(incidence), tuple(flexible), residual,
        _defect_input_binding(witnesses, boundary_entries),
    )


def reconstruct_root(core: ThreeSeedCore) -> RootedExchangeState:
    """Rebuild ``R26 - six singletons + three seeds`` with exact signings."""

    _require(type(core) is ThreeSeedCore, "root reconstruction needs a core")
    rows = _literal_root_terms(core.seed_indices, core.removed_singletons)
    _require(tuple(sorted(row.witness.column for row in rows))
             == core.support_indices, "root support differs from core")
    _require(add_sparse(term_sum(tuple(row.witness for row in rows)),
                        negate_sparse(_target_entries()))
             == core.boundary_entries,
             "literal rooted core does not replay M3 plus its boundary")
    defects = defect_profile(rows, boundary_entries=core.boundary_entries)
    _require(defects.v_cells == tuple(cell for cell, _ in core.boundary_entries)
             and defects.private_cells == defects.v_cells
             and defects.u0_cells == defects.v_cells
             and not defects.u1_cells,
             "primitive root did not reproduce exact 18/10 fixed defects")
    return RootedExchangeState(
        core.core_id, core.lane, core.goal_pairs, core.boundary_entries,
        core.seed_indices, core.removed_singletons, core.support_indices,
        core.known_indices, rows, (), (), (), (), len(rows),
        "literal_block_root", (), (), tuple(sorted(
            row.term_key for row in rows if row.origin.startswith("seed:")
        )), (), "identity", defects,
    )


def _seed_slot(owner: str) -> int | None:
    if not owner.startswith("seed:"):
        return None
    fields = owner.split(":")
    return int(fields[1]) if len(fields) == 3 else None


def _normalize_with_cancellation(
    values: Sequence[TaggedTerm], *, anchor_columns: set[int],
) -> tuple[tuple[TaggedTerm, ...], tuple[tuple[TermKey, TermKey], ...],
           tuple[int, ...], tuple[int, ...]]:
    pending: dict[TermKey, list[TaggedTerm]] = defaultdict(list)
    canceled = []
    consumed_slots: set[int] = set()
    fringe: set[int] = set()
    for row in values:
        inverse = (row.witness.column, negate_sparse(row.witness.entries))
        if pending.get(inverse):
            other = pending[inverse].pop()
            if not pending[inverse]:
                del pending[inverse]
            _require(row.witness.column not in anchor_columns,
                     "exact exchange attempted to cancel a sealed anchor term")
            canceled.append((other.term_key, row.term_key))
            for tagged in (other, row):
                for owner in tagged.owners:
                    slot = _seed_slot(owner)
                    if slot is not None:
                        consumed_slots.add(slot)
                    elif owner.startswith("fringe:"):
                        fringe.add(tagged.witness.column)
        else:
            pending[row.term_key].append(row)
    rows = tuple(row for bucket in pending.values() for row in bucket)
    return (_canonical_tagged(rows), tuple(sorted(canceled)),
            tuple(sorted(consumed_slots)), tuple(sorted(fringe)))


def apply_exact_substitution(
    state: RootedExchangeState, relation: DirectedExactRelation, *,
    required_owners: Mapping[TermKey, Sequence[str]],
    common_action_id: str | None = None,
    resource_columns: Sequence[int] = (),
    companion_ports: Sequence[TermKey] = (),
    maximum_weight: int = 32,
) -> tuple[RootedExchangeState | None, str]:
    """Apply one literal relation or return its exact rejection disposition."""

    _require(
        type(state) is RootedExchangeState
        and type(relation) is DirectedExactRelation
        and isinstance(required_owners, Mapping)
        and type(maximum_weight) is int and maximum_weight >= 0,
        "exact substitution input is malformed",
    )
    by_key = {row.term_key: row for row in state.terms}
    required_keys = tuple(row.term_key for row in relation.required_terms)
    if any(key not in by_key for key in required_keys):
        return None, "required_exact_source_absent"
    selected = tuple(by_key[key] for key in required_keys)
    if set(required_owners) != set(required_keys):
        return None, "tagged_owner_assignment_domain_mismatch"
    assignments: dict[TermKey, tuple[str, ...]] = {}
    for row in selected:
        supplied = tuple(required_owners[row.term_key])
        expected = tuple(sorted(set(supplied)))
        if supplied != expected or expected != row.owners:
            return None, "tagged_owner_assignment_mismatch"
        assignments[row.term_key] = expected
    active_action = state.common_action_id if common_action_id is None \
        else common_action_id
    if type(active_action) is not str or not active_action:
        return None, "common_action_malformed"
    if active_action != state.common_action_id:
        return None, "common_action_mismatch"
    supplied_resources = tuple(resource_columns)
    if supplied_resources != tuple(sorted(set(supplied_resources))) or any(
        type(column) is not int or not 0 <= column < 91_125
        for column in supplied_resources
    ):
        return None, "resource_ledger_malformed"
    supplied_companions = tuple(companion_ports)
    if not _canonical_term_keys(supplied_companions):
        return None, "companion_port_ledger_malformed"
    resources, companions = _relation_context_additions(
        relation, existing_resources=set(state.resource_columns),
        existing_companions=set(state.companion_ports),
    )
    if supplied_resources and supplied_resources != resources:
        return None, "relation_resource_assertion_mismatch"
    if supplied_companions and supplied_companions != companions:
        return None, "relation_companion_assertion_mismatch"
    anchor_columns = set(fixed_anchor().indices)
    if any(row.witness.column in anchor_columns for row in selected):
        return None, "sealed_anchor_consumption"
    inherited = tuple(sorted({owner for owners in assignments.values()
                              for owner in owners}))
    if not inherited:
        return None, "tagged_owner_assignment_empty"
    remaining = tuple(row for row in state.terms
                      if row.term_key not in set(required_keys))
    produced = tuple(TaggedTerm(
        witness, inherited, f"relation:{relation.directed_id}",
    ) for witness in relation.produced_terms)
    pre_normalization_weight = len(remaining) + len(produced)
    path_peak = max(state.peak_weight, pre_normalization_weight)
    if path_peak > maximum_weight:
        return None, "positive_expansion_frontier"
    try:
        normalized, canceled, extra_slots, fringe = _normalize_with_cancellation(
            remaining + produced, anchor_columns=anchor_columns,
        )
    except Plan18CoverError as exc:
        return None, str(exc)
    consumed = set(state.consumed_seed_slots) | set(extra_slots)
    for owners in assignments.values():
        for owner in owners:
            slot = _seed_slot(owner)
            if slot is not None:
                consumed.add(slot)
    if len(consumed) > 3:
        return None, "consumed_seed_slot_cap"
    if add_sparse(term_sum(tuple(row.witness for row in normalized)),
                  negate_sparse(_target_entries())) != state.boundary_entries:
        return None, "open_tensor_boundary_changed"
    assignment = tuple(sorted(assignments.items()))
    step = ExchangePathStep(
        "exact_relation", relation.directed_id, None, active_action,
        required_keys,
        tuple(row.term_key for row in relation.produced_terms), assignment,
        canceled, tuple(sorted(consumed)), fringe, resources, companions,
        pre_normalization_weight, path_peak,
    )
    defects = defect_profile(normalized,
                             boundary_entries=state.boundary_entries)
    return RootedExchangeState(
        state.core_id, state.lane, state.goal_pairs, state.boundary_entries,
        state.root_seed_columns, state.root_removed_singletons,
        state.root_support_indices, state.root_known_indices,
        normalized, tuple(sorted(consumed)), state.terminal_ids,
        state.route_ids, state.path + (step,), path_peak,
        ("declared_grammar_rooted" if state.authority in {
            "literal_block_root", "declared_grammar_rooted",
        } else "exact_local_substitution"), state.origin_entry_ids,
        tuple(sorted(set(state.resource_columns) | set(resources))),
        tuple(sorted(((set(state.causal_terms) - set(required_keys))
                      | {row.term_key for row in produced})
                     & {row.term_key for row in normalized})),
        tuple(sorted(set(state.companion_ports) | set(companions))),
        active_action, defects,
    ), "applied"


def apply_seed_terminal(
    state: RootedExchangeState, terminal: SingleSeedTerminal, *,
    route: TerminalRoute,
    common_action_id: str = "identity",
    maximum_weight: int = 32,
) -> tuple[RootedExchangeState | None, str]:
    """Replace one literal primitive seed by a mathematical terminal."""

    _require(
        type(state) is RootedExchangeState
        and type(terminal) is SingleSeedTerminal
        and type(route) is TerminalRoute
        and type(common_action_id) is str and common_action_id
        and type(maximum_weight) is int and maximum_weight >= 0,
        "seed-terminal input is malformed",
    )
    if route not in terminal.routes or route.seed_id != terminal.seed_id:
        return None, "terminal_route_mismatch"
    if common_action_id != state.common_action_id:
        return None, "common_action_mismatch"
    if set(route.resource_columns) & set(state.resource_columns):
        return None, "resource_history_collision"
    by_key = {row.term_key: row for row in state.terms}
    key = terminal.seed_term.term_key
    if key not in by_key:
        return None, "primitive_seed_source_absent"
    source = by_key[key]
    slots = tuple(sorted(slot for owner in source.owners
                         if (slot := _seed_slot(owner)) is not None))
    if len(slots) != 1:
        return None, "primitive_seed_owner_malformed"
    if slots[0] in state.consumed_seed_slots:
        return None, "primitive_seed_slot_already_consumed"
    remaining = tuple(row for row in state.terms if row.term_key != key)
    produced = tuple(TaggedTerm(
        witness, source.owners, f"terminal:{terminal.terminal_id}",
    ) for witness in terminal.endpoint_terms)
    pre_normalization_weight = len(remaining) + len(produced)
    path_peak = max(
        state.peak_weight,
        len(state.terms) - 1 + route.peak_cost,
        pre_normalization_weight,
    )
    if path_peak > maximum_weight:
        return None, "positive_expansion_frontier"
    try:
        normalized, canceled, extra_slots, fringe = _normalize_with_cancellation(
            remaining + produced, anchor_columns=set(fixed_anchor().indices),
        )
    except Plan18CoverError as exc:
        return None, str(exc)
    consumed = set(state.consumed_seed_slots) | set(slots) | set(extra_slots)
    if len(consumed) > 3:
        return None, "consumed_seed_slot_cap"
    if add_sparse(term_sum(tuple(row.witness for row in normalized)),
                  negate_sparse(_target_entries())) != state.boundary_entries:
        return None, "open_tensor_boundary_changed"
    step = ExchangePathStep(
        "seed_terminal", terminal.terminal_id, route.route_id,
        common_action_id, (key,),
        tuple(row.term_key for row in terminal.endpoint_terms),
        ((key, source.owners),), canceled, tuple(sorted(consumed)), fringe,
        route.resource_columns, route.companion_ports,
        pre_normalization_weight, path_peak,
    )
    defects = defect_profile(normalized,
                             boundary_entries=state.boundary_entries)
    authority = (
        "declared_grammar_rooted"
        if route.declared_grammar_rooted
        and state.authority in {
            "literal_block_root", "declared_grammar_rooted",
        } else "exact_local_substitution"
    )
    return RootedExchangeState(
        state.core_id, state.lane, state.goal_pairs, state.boundary_entries,
        state.root_seed_columns, state.root_removed_singletons,
        state.root_support_indices, state.root_known_indices,
        normalized, tuple(sorted(consumed)),
        tuple(sorted(set(state.terminal_ids) | {terminal.terminal_id})),
        tuple(sorted(set(state.route_ids) | {route.route_id})),
        state.path + (step,), path_peak, authority,
        tuple(sorted(set(state.origin_entry_ids)
                     | set(route.origin_entry_ids))),
        tuple(sorted(set(state.resource_columns)
                     | set(route.resource_columns))),
        tuple(sorted(((set(state.causal_terms) - {key})
                      | {row.term_key for row in produced}
                      | set(route.causal_terms))
                     & {row.term_key for row in normalized})),
        tuple(sorted(set(state.companion_ports)
                     | set(route.companion_ports))),
        common_action_id, defects,
    ), "applied"


def coefficient_discovery(state: RootedExchangeState) -> object:
    """Adapt an exact exchange endpoint to the coefficient-lane record."""

    _require(type(state) is RootedExchangeState,
             "coefficient discovery requires a rooted exchange state")
    from u3_plan18_coefficients import CoefficientDiscoveryPoint

    return CoefficientDiscoveryPoint(
        state.discovery_id, state.witnesses, state.rooted_context_id,
        state.goal_pairs, state.path_ids,
    )


def pareto_signature(state: RootedExchangeState) -> tuple[int, ...]:
    """Report-only signature; it never authorizes state deletion."""

    return (
        len(state.defect.u0_cells), len(state.defect.u1_cells),
        len(state.defect.v_cells), len(state.defect.private_cells),
        len(state.terms), state.peak_weight, len(state.consumed_seed_slots),
        len(state.path),
        sum(not row.witness.flexible for row in state.terms),
        sum(row.witness.spatial_class == "junction" for row in state.terms),
    )


__all__ = [
    "DefectProfile", "ExchangePathStep", "Plan18CoverError",
    "RootedExchangeState", "TaggedTerm", "apply_exact_substitution",
    "apply_seed_terminal", "coefficient_discovery", "defect_profile",
    "negate_witness",
    "pareto_signature", "reconstruct_root", "witness_from_rank_one",
]
