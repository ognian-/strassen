#!/usr/bin/env python3
"""Strict literal records for Plan 19's finite context-demand foundation.

The fixture in :mod:`plan19_fixture_data` is deliberately a mathematical
payload rather than a cache of success booleans.  Constructors replay every
rank-one terminal equality, bind exact source/result witnesses, and keep the
old Plan-18 route labels only as non-authorizing annotations.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

from plan14_records import SparseEntries, negate_sparse
from plan17_records import TermKey, TermWitness, term_sum
from plan18_records import (
    SingleSeedTerminal, term_key_from_data, term_witness_from_data,
    term_witness_to_data,
)
from u3_branch import stable_digest


PLAN19_DEMAND_SCHEMA_VERSION = 1
EXPECTED_PLAN19_DEMAND_FIXTURE_SHA256 = (
    "81e91086023ca65a880f4dcca469850eed71b8ed48a0ae3a6cc08c94afd5a793"
)


class Plan19RecordError(ValueError):
    """A context-demand record is malformed or loses literal mathematics."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan19RecordError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _dict(value: object, label: str) -> dict[str, object]:
    _require(type(value) is dict and all(type(key) is str for key in value),
             f"serialized {label} must be a JSON object")
    return value  # type: ignore[return-value]


def _list(value: object, label: str) -> list[object]:
    _require(type(value) is list, f"serialized {label} must be a JSON array")
    return value  # type: ignore[return-value]


def _str(value: object, label: str) -> str:
    _require(type(value) is str, f"serialized {label} must be a string")
    return value


def _int(value: object, label: str) -> int:
    _require(type(value) is int, f"serialized {label} must be an integer")
    return value


def _strs(value: object, label: str) -> tuple[str, ...]:
    rows = _list(value, label)
    _require(all(type(row) is str for row in rows),
             f"serialized {label} contains a non-string")
    return tuple(rows)  # type: ignore[return-value]


def _ints(value: object, label: str) -> tuple[int, ...]:
    rows = _list(value, label)
    _require(all(type(row) is int for row in rows),
             f"serialized {label} contains a non-integer")
    return tuple(rows)  # type: ignore[return-value]


def _pairs(value: object, label: str) -> tuple[tuple[int, int], ...]:
    rows = []
    for row in _list(value, label):
        pair = _ints(row, label)
        _require(len(pair) == 2, f"serialized {label} pair is malformed")
        rows.append(pair)
    return tuple(rows)


def _triples(value: object, label: str) -> tuple[tuple[int, int, int], ...]:
    rows = []
    for row in _list(value, label):
        triple = _ints(row, label)
        _require(len(triple) == 3,
                 f"serialized {label} triple is malformed")
        rows.append(triple)
    return tuple(rows)


def _terms(value: object) -> tuple[TermWitness, ...]:
    return tuple(term_witness_from_data(row)
                 for row in _list(value, "literal term list"))


def _term_data(value: TermKey) -> list[object]:
    return [value[0], [list(row) for row in value[1]]]


def _canonical_terms(values: Iterable[TermWitness]) -> tuple[TermWitness, ...]:
    rows = tuple(sorted(values, key=lambda row: row.term_key))
    _require(
        rows and len({row.term_key for row in rows}) == len(rows)
        and len({row.column for row in rows}) == len(rows),
        "literal presentation is empty or repeats a term/support column",
    )
    return rows


def _json_exact(left: object, right: object) -> bool:
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return (left.keys() == right.keys()  # type: ignore[union-attr]
                and all(_json_exact(left[key], right[key])  # type: ignore[index]
                        for key in left))  # type: ignore[union-attr]
    if type(left) is list:
        return (len(left) == len(right)  # type: ignore[arg-type]
                and all(_json_exact(a, b)
                        for a, b in zip(left, right)))  # type: ignore[arg-type]
    return left == right


def _round_trip(supplied: dict[str, object], rebuilt: dict[str, object],
                label: str) -> None:
    _require(_json_exact(supplied, rebuilt),
             f"serialized {label} has a missing, extra, coerced, or stale field")


@dataclass(frozen=True, slots=True)
class ExactTerminalMacro:
    """One route-erased exact coordinate macro ``T_s -> P``."""

    terminal_id: str
    seed_id: str
    seed_term: TermWitness
    goal_pair: tuple[int, int]
    endpoint_terms: tuple[TermWitness, ...]
    historical_route_ids: tuple[str, ...]
    old_declared_route_ids: tuple[str, ...]
    equality_sha256: str
    construction_mode: str = "direct_coordinate_macro"

    def __post_init__(self) -> None:
        endpoint = _canonical_terms(self.endpoint_terms)
        _require(
            _valid_id(self.terminal_id) and _valid_id(self.seed_id)
            and type(self.seed_term) is TermWitness
            and self.goal_pair == tuple(sorted(set(self.goal_pair)))
            and len(self.goal_pair) == 2
            and self.endpoint_terms == endpoint
            and term_sum(endpoint) == self.seed_term.entries,
            "exact terminal macro lost its literal seed equality",
        )
        _require(
            self.historical_route_ids
            == tuple(sorted(set(self.historical_route_ids)))
            and all(_valid_id(row) for row in self.historical_route_ids)
            and self.old_declared_route_ids
            == tuple(sorted(set(self.old_declared_route_ids)))
            and set(self.old_declared_route_ids) <= set(self.historical_route_ids)
            and self.construction_mode == "direct_coordinate_macro",
            "terminal discovery routes were malformed or promoted",
        )
        expected = stable_digest({
            "schema": "plan19_exact_terminal_macro_v1",
            "terminal": self.terminal_id,
            "seed_id": self.seed_id,
            "seed": self.seed_term.to_data(),
            "goal_pair": list(self.goal_pair),
            "endpoint": [row.to_data() for row in endpoint],
            "construction_mode": "direct_coordinate_macro",
        })
        _require(self.equality_sha256 == expected,
                 "terminal macro equality digest is stale")

    @property
    def cost(self) -> int:
        return len(self.endpoint_terms)

    @property
    def old_route_missing(self) -> bool:
        return not self.old_declared_route_ids

    @classmethod
    def from_terminal(cls, terminal: SingleSeedTerminal) -> "ExactTerminalMacro":
        _require(type(terminal) is SingleSeedTerminal,
                 "direct macro compiler needs a Plan-18 terminal")
        payload = {
            "schema": "plan19_exact_terminal_macro_v1",
            "terminal": terminal.terminal_id,
            "seed_id": terminal.seed_id,
            "seed": terminal.seed_term.to_data(),
            "goal_pair": list(terminal.goal_pair),
            "endpoint": [row.to_data() for row in terminal.endpoint_terms],
            "construction_mode": "direct_coordinate_macro",
        }
        return cls(
            terminal.terminal_id, terminal.seed_id, terminal.seed_term,
            terminal.goal_pair, terminal.endpoint_terms,
            tuple(sorted(route.route_id for route in terminal.routes)),
            tuple(sorted(route.route_id for route in terminal.routes
                         if route.declared_grammar_rooted)),
            stable_digest(payload),
        )

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan19_exact_terminal_macro",
            "terminal_id": self.terminal_id,
            "seed_id": self.seed_id,
            "seed_term": term_witness_to_data(self.seed_term),
            "goal_pair": list(self.goal_pair),
            "endpoint_terms": [term_witness_to_data(row)
                               for row in self.endpoint_terms],
            "historical_route_ids": list(self.historical_route_ids),
            "old_declared_route_ids": list(self.old_declared_route_ids),
            "equality_sha256": self.equality_sha256,
            "construction_mode": self.construction_mode,
        }

    @classmethod
    def from_data(cls, value: object) -> "ExactTerminalMacro":
        data = _dict(value, "exact terminal macro")
        goal = _ints(data.get("goal_pair"), "macro goal pair")
        result = cls(
            _str(data.get("terminal_id"), "macro terminal ID"),
            _str(data.get("seed_id"), "macro seed ID"),
            term_witness_from_data(data.get("seed_term")),
            goal, _terms(data.get("endpoint_terms")),  # type: ignore[arg-type]
            _strs(data.get("historical_route_ids"), "macro route IDs"),
            _strs(data.get("old_declared_route_ids"), "macro rooted IDs"),
            _str(data.get("equality_sha256"), "macro equality digest"),
            _str(data.get("construction_mode"), "macro construction mode"),
        )
        _round_trip(data, result.to_data(), "exact terminal macro")
        return result


@dataclass(frozen=True, slots=True)
class ContextCore:
    """Compact literal form of one Plan-17 three-seed core."""

    lane: str
    seed_indices: tuple[int, int, int]
    goal_pairs: tuple[tuple[int, int], ...]
    removed_singletons: tuple[int, ...]
    support_indices: tuple[int, ...]
    known_indices: tuple[int, ...]
    boundary_entries: SparseEntries
    private_zero_target_cells: tuple[tuple[int, int, int], ...]
    first_uncovered_boundary_cell: int
    core_id: str

    def __post_init__(self) -> None:
        _require(
            self.lane == "observed_orbit_triple"
            and self.seed_indices == tuple(sorted(set(self.seed_indices)))
            and len(self.seed_indices) == 3
            and self.goal_pairs == tuple(sorted(self.goal_pairs))
            and len(self.goal_pairs) == 3
            and len({cell for pair in self.goal_pairs for cell in pair}) == 6
            and self.removed_singletons
            == tuple(sorted(set(self.removed_singletons)))
            and len(self.removed_singletons) == 6
            and self.support_indices == tuple(sorted(set(self.support_indices)))
            and len(self.support_indices) == 23
            and self.known_indices == tuple(sorted(set(self.known_indices)))
            and len(self.known_indices) == 10
            and set(self.known_indices) <= set(self.support_indices),
            "compact context core has malformed support typing",
        )
        _require(
            self.boundary_entries == tuple(sorted(self.boundary_entries))
            and len({cell for cell, _ in self.boundary_entries})
            == len(self.boundary_entries)
            and self.private_zero_target_cells
            == tuple(sorted(self.private_zero_target_cells))
            and tuple((cell, coefficient) for cell, coefficient, _
                      in self.private_zero_target_cells)
            == self.boundary_entries
            and all(owner in self.seed_indices
                    for _, _, owner in self.private_zero_target_cells)
            and self.first_uncovered_boundary_cell
            == self.private_zero_target_cells[0][0],
            "compact context core lost its exact private boundary",
        )
        expected = stable_digest({
            "schema": "plan17_three_seed_open_core_v1",
            "lane": self.lane,
            "seeds": list(self.seed_indices),
            "goal_pairs": [list(row) for row in self.goal_pairs],
            "removed_singletons": list(self.removed_singletons),
            "support": list(self.support_indices),
            "known": list(self.known_indices),
            "boundary": [list(row) for row in self.boundary_entries],
            "private_zero_target_cells": [
                list(row) for row in self.private_zero_target_cells
            ],
        })
        _require(self.core_id == expected,
                 "compact context core ID does not bind its literal payload")

    @classmethod
    def from_core(cls, core: object) -> "ContextCore":
        return cls(
            getattr(core, "lane"), getattr(core, "seed_indices"),
            getattr(core, "goal_pairs"), getattr(core, "removed_singletons"),
            getattr(core, "support_indices"), getattr(core, "known_indices"),
            getattr(core, "boundary_entries"),
            getattr(core, "private_zero_target_cells"),
            getattr(core, "first_uncovered_boundary_cell"),
            getattr(core, "core_id"),
        )

    def as_three_seed_core(self) -> object:
        from u3_plan17_compose import ThreeSeedCore
        return ThreeSeedCore(
            self.lane, self.seed_indices, self.goal_pairs,
            self.removed_singletons, self.support_indices, self.known_indices,
            self.boundary_entries, self.private_zero_target_cells,
            self.first_uncovered_boundary_cell, self.core_id,
        )

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan19_context_core",
            "lane": self.lane,
            "seed_indices": list(self.seed_indices),
            "goal_pairs": [list(row) for row in self.goal_pairs],
            "removed_singletons": list(self.removed_singletons),
            "support_indices": list(self.support_indices),
            "known_indices": list(self.known_indices),
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "private_zero_target_cells": [
                list(row) for row in self.private_zero_target_cells
            ],
            "first_uncovered_boundary_cell": self.first_uncovered_boundary_cell,
            "core_id": self.core_id,
        }

    @classmethod
    def from_data(cls, value: object) -> "ContextCore":
        data = _dict(value, "context core")
        seeds = _ints(data.get("seed_indices"), "core seed indices")
        result = cls(
            _str(data.get("lane"), "core lane"), seeds,  # type: ignore[arg-type]
            _pairs(data.get("goal_pairs"), "core goal pairs"),
            _ints(data.get("removed_singletons"), "removed singletons"),
            _ints(data.get("support_indices"), "support indices"),
            _ints(data.get("known_indices"), "known indices"),
            _pairs(data.get("boundary_entries"), "boundary entries"),
            _triples(data.get("private_zero_target_cells"), "private cells"),
            _int(data.get("first_uncovered_boundary_cell"), "first cell"),
            _str(data.get("core_id"), "core ID"),
        )
        _round_trip(data, result.to_data(), "context core")
        return result


@dataclass(frozen=True, slots=True)
class CrossContextDemand:
    """One exact Plan-18 cross-owner placement needing direct macros."""

    demand_id: str
    core_id: str
    lane: str
    independent_proposal_id: str
    terminal_ids: tuple[str, ...]
    missing_terminal_ids: tuple[str, ...]
    directed_relation_id: str
    owner_assignment: tuple[tuple[TermKey, tuple[str, ...]], ...]
    source_terms: tuple[TermWitness, ...]
    result_terms: tuple[TermWitness, ...]
    relation_shape: tuple[int, int]
    pre_normalization_weight: int
    source_state_sha256: str
    result_state_sha256: str

    def __post_init__(self) -> None:
        source = _canonical_terms(self.source_terms)
        result = _canonical_terms(self.result_terms)
        _require(
            all(_valid_id(row) for row in (
                self.demand_id, self.core_id, self.independent_proposal_id,
                self.directed_relation_id,
            ))
            and self.lane == "observed_orbit_triple"
            and self.terminal_ids == tuple(sorted(set(self.terminal_ids)))
            and len(self.terminal_ids) == 3
            and self.missing_terminal_ids
            == tuple(sorted(set(self.missing_terminal_ids)))
            and set(self.missing_terminal_ids) <= set(self.terminal_ids)
            and len(self.missing_terminal_ids) in (1, 2)
            and self.source_terms == source and self.result_terms == result
            and term_sum(source) == term_sum(result)
            and _valid_id(self.source_state_sha256)
            and _valid_id(self.result_state_sha256),
            "cross context demand lost its exact endpoint identity",
        )
        _require(
            self.owner_assignment == tuple(sorted(self.owner_assignment))
            and len(self.owner_assignment) == self.relation_shape[0]
            and all(owners == tuple(sorted(set(owners))) and owners
                    for _, owners in self.owner_assignment)
            and all(key in {row.term_key for row in source}
                    for key, _ in self.owner_assignment)
            and len({owner for _, owners in self.owner_assignment
                     for owner in owners if owner.startswith("seed:")}) == 2
            and self.relation_shape in {(2, 1), (2, 2)}
            and self.pre_normalization_weight
            == len(source) - self.relation_shape[0] + self.relation_shape[1],
            "cross relation shape, owners, or weight is malformed",
        )
        payload = {
            "schema": "plan19_cross_context_demand_v1",
            "core": self.core_id,
            "independent": self.independent_proposal_id,
            "terminals": list(self.terminal_ids),
            "missing": list(self.missing_terminal_ids),
            "relation": self.directed_relation_id,
            "owners": [[_term_data(key), list(owners)]
                       for key, owners in self.owner_assignment],
            "source": [row.term_sha256 for row in source],
            "result": [row.term_sha256 for row in result],
            "shape": list(self.relation_shape),
            "pre_normalization_weight": self.pre_normalization_weight,
            "source_state": self.source_state_sha256,
            "result_state": self.result_state_sha256,
        }
        _require(self.demand_id == stable_digest(payload),
                 "cross context demand ID is stale")

    @property
    def lift_cost(self) -> int:
        return len(self.missing_terminal_ids)

    @property
    def source_weight(self) -> int:
        return len(self.source_terms)

    @property
    def result_weight(self) -> int:
        return len(self.result_terms)

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan19_cross_context_demand",
            "demand_id": self.demand_id,
            "core_id": self.core_id,
            "lane": self.lane,
            "independent_proposal_id": self.independent_proposal_id,
            "terminal_ids": list(self.terminal_ids),
            "missing_terminal_ids": list(self.missing_terminal_ids),
            "directed_relation_id": self.directed_relation_id,
            "owner_assignment": [[_term_data(key), list(owners)]
                                 for key, owners in self.owner_assignment],
            "source_terms": [term_witness_to_data(row)
                             for row in self.source_terms],
            "result_terms": [term_witness_to_data(row)
                             for row in self.result_terms],
            "relation_shape": list(self.relation_shape),
            "pre_normalization_weight": self.pre_normalization_weight,
            "source_state_sha256": self.source_state_sha256,
            "result_state_sha256": self.result_state_sha256,
        }

    @classmethod
    def from_data(cls, value: object) -> "CrossContextDemand":
        data = _dict(value, "cross context demand")
        owners = []
        for row in _list(data.get("owner_assignment"), "owner assignment"):
            pair = _list(row, "owner assignment row")
            _require(len(pair) == 2, "serialized owner assignment is malformed")
            owners.append((term_key_from_data(pair[0]),
                           _strs(pair[1], "owner names")))
        shape = _ints(data.get("relation_shape"), "relation shape")
        result = cls(
            _str(data.get("demand_id"), "demand ID"),
            _str(data.get("core_id"), "demand core ID"),
            _str(data.get("lane"), "demand lane"),
            _str(data.get("independent_proposal_id"), "proposal ID"),
            _strs(data.get("terminal_ids"), "terminal IDs"),
            _strs(data.get("missing_terminal_ids"), "missing terminal IDs"),
            _str(data.get("directed_relation_id"), "relation ID"),
            tuple(owners), _terms(data.get("source_terms")),
            _terms(data.get("result_terms")), shape,  # type: ignore[arg-type]
            _int(data.get("pre_normalization_weight"), "pre weight"),
            _str(data.get("source_state_sha256"), "source state digest"),
            _str(data.get("result_state_sha256"), "result state digest"),
        )
        _round_trip(data, result.to_data(), "cross context demand")
        return result


@dataclass(frozen=True, slots=True)
class CoupledContextDemand:
    """One exact teacher/core incidence before coordinate reconstruction."""

    placement_id: str
    application_id: str
    move_id: str
    directed_relation_id: str
    core_id: str
    source_terminal_ids: tuple[str, ...]
    missing_terminal_ids: tuple[str, ...]
    source_weight: int
    result_weight: int
    source_state_sha256: str
    result_state_sha256: str
    lane: str = "observed_orbit_triple"

    def __post_init__(self) -> None:
        _require(
            all(_valid_id(row) for row in (
                self.placement_id, self.application_id, self.move_id,
                self.directed_relation_id, self.core_id,
            ))
            and self.source_terminal_ids
            == tuple(sorted(set(self.source_terminal_ids)))
            and len(self.source_terminal_ids) == 2
            and self.missing_terminal_ids
            == tuple(sorted(set(self.missing_terminal_ids)))
            and set(self.missing_terminal_ids) <= set(self.source_terminal_ids)
            and self.source_weight in (28, 29)
            and self.result_weight == 28
            and _valid_id(self.source_state_sha256)
            and _valid_id(self.result_state_sha256)
            and self.lane == "observed_orbit_triple",
            "coupled context demand is malformed",
        )
        expected = stable_digest({
            "schema": "plan19_coupled_context_demand_v1",
            "application": self.application_id,
            "move": self.move_id,
            "relation": self.directed_relation_id,
            "core": self.core_id,
            "source_terminals": list(self.source_terminal_ids),
            "missing": list(self.missing_terminal_ids),
            "weights": [self.source_weight, self.result_weight],
            "source_state": self.source_state_sha256,
            "result_state": self.result_state_sha256,
        })
        _require(self.placement_id == expected,
                 "coupled context placement ID is stale")

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan19_coupled_context_demand",
            "placement_id": self.placement_id,
            "application_id": self.application_id,
            "move_id": self.move_id,
            "directed_relation_id": self.directed_relation_id,
            "core_id": self.core_id,
            "source_terminal_ids": list(self.source_terminal_ids),
            "missing_terminal_ids": list(self.missing_terminal_ids),
            "source_weight": self.source_weight,
            "result_weight": self.result_weight,
            "source_state_sha256": self.source_state_sha256,
            "result_state_sha256": self.result_state_sha256,
            "lane": self.lane,
        }

    @classmethod
    def from_data(cls, value: object) -> "CoupledContextDemand":
        data = _dict(value, "coupled context demand")
        result = cls(
            _str(data.get("placement_id"), "coupled placement ID"),
            _str(data.get("application_id"), "teacher application ID"),
            _str(data.get("move_id"), "teacher move ID"),
            _str(data.get("directed_relation_id"), "teacher relation ID"),
            _str(data.get("core_id"), "teacher core ID"),
            _strs(data.get("source_terminal_ids"), "teacher terminal IDs"),
            _strs(data.get("missing_terminal_ids"), "teacher missing IDs"),
            _int(data.get("source_weight"), "teacher source weight"),
            _int(data.get("result_weight"), "teacher result weight"),
            _str(data.get("source_state_sha256"), "teacher source state"),
            _str(data.get("result_state_sha256"), "teacher result state"),
            _str(data.get("lane"), "teacher lane"),
        )
        _round_trip(data, result.to_data(), "coupled context demand")
        return result


@dataclass(frozen=True, slots=True)
class Plan19DemandFixture:
    """Complete producer-free incident foundation for Plan 19."""

    schema_version: int
    macros: tuple[ExactTerminalMacro, ...]
    cores: tuple[ContextCore, ...]
    cross_demands: tuple[CrossContextDemand, ...]
    coupled_demands: tuple[CoupledContextDemand, ...]
    inherited_digests: tuple[tuple[str, str], ...]
    fixture_sha256: str

    def __post_init__(self) -> None:
        _require(self.schema_version == PLAN19_DEMAND_SCHEMA_VERSION,
                 "Plan-19 demand fixture schema changed")
        _require(
            self.macros == tuple(sorted(self.macros,
                                        key=lambda row: row.terminal_id))
            and len({row.terminal_id for row in self.macros}) == len(self.macros)
            and self.cores == tuple(sorted(self.cores,
                                           key=lambda row: row.core_id))
            and len({row.core_id for row in self.cores}) == len(self.cores)
            and self.cross_demands == tuple(sorted(
                self.cross_demands,
                key=lambda row: (row.lift_cost, row.missing_terminal_ids,
                                 row.core_id, row.independent_proposal_id,
                                 row.directed_relation_id, row.demand_id),
            ))
            and len({row.demand_id for row in self.cross_demands})
            == len(self.cross_demands)
            and self.coupled_demands == tuple(sorted(
                self.coupled_demands,
                key=lambda row: (row.application_id, row.core_id,
                                 row.placement_id),
            ))
            and len({row.placement_id for row in self.coupled_demands})
            == len(self.coupled_demands),
            "Plan-19 fixture rows are duplicated or noncanonical",
        )
        macro_ids = {row.terminal_id for row in self.macros}
        core_ids = {row.core_id for row in self.cores}
        _require(
            all(set(row.terminal_ids) <= macro_ids and row.core_id in core_ids
                for row in self.cross_demands)
            and all(set(row.source_terminal_ids) <= macro_ids
                    and row.core_id in core_ids for row in self.coupled_demands)
            and self.inherited_digests == tuple(sorted(self.inherited_digests))
            and len({name for name, _ in self.inherited_digests})
            == len(self.inherited_digests)
            and all(type(name) is str and name and _valid_id(digest)
                    for name, digest in self.inherited_digests),
            "Plan-19 fixture references an absent literal macro/core/digest",
        )
        expected = stable_digest(self._payload())
        _require(self.fixture_sha256 == expected,
                 "Plan-19 demand fixture digest is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "kind": "plan19_context_demand_fixture",
            "schema_version": self.schema_version,
            "macros": [row.to_data() for row in self.macros],
            "cores": [row.to_data() for row in self.cores],
            "cross_demands": [row.to_data() for row in self.cross_demands],
            "coupled_demands": [row.to_data() for row in self.coupled_demands],
            "inherited_digests": [list(row) for row in self.inherited_digests],
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "fixture_sha256": self.fixture_sha256}

    @classmethod
    def build(cls, macros: Sequence[ExactTerminalMacro],
              cores: Sequence[ContextCore],
              cross_demands: Sequence[CrossContextDemand],
              coupled_demands: Sequence[CoupledContextDemand],
              inherited_digests: Sequence[tuple[str, str]]) -> "Plan19DemandFixture":
        rows = cls.__new__(cls)
        object.__setattr__(rows, "schema_version", PLAN19_DEMAND_SCHEMA_VERSION)
        object.__setattr__(rows, "macros", tuple(sorted(
            macros, key=lambda row: row.terminal_id)))
        object.__setattr__(rows, "cores", tuple(sorted(
            cores, key=lambda row: row.core_id)))
        object.__setattr__(rows, "cross_demands", tuple(sorted(
            cross_demands,
            key=lambda row: (row.lift_cost, row.missing_terminal_ids,
                             row.core_id, row.independent_proposal_id,
                             row.directed_relation_id, row.demand_id),
        )))
        object.__setattr__(rows, "coupled_demands", tuple(sorted(
            coupled_demands,
            key=lambda row: (row.application_id, row.core_id,
                             row.placement_id),
        )))
        object.__setattr__(rows, "inherited_digests",
                           tuple(sorted(inherited_digests)))
        object.__setattr__(rows, "fixture_sha256", stable_digest(rows._payload()))
        rows.__post_init__()
        return rows

    @classmethod
    def from_data(cls, value: object) -> "Plan19DemandFixture":
        data = _dict(value, "Plan-19 demand fixture")
        inherited = []
        for row in _list(data.get("inherited_digests"), "inherited digests"):
            pair = _list(row, "inherited digest row")
            _require(len(pair) == 2,
                     "serialized inherited digest row is malformed")
            inherited.append((_str(pair[0], "digest name"),
                              _str(pair[1], "digest value")))
        result = cls(
            _int(data.get("schema_version"), "fixture schema"),
            tuple(ExactTerminalMacro.from_data(row) for row in
                  _list(data.get("macros"), "fixture macros")),
            tuple(ContextCore.from_data(row) for row in
                  _list(data.get("cores"), "fixture cores")),
            tuple(CrossContextDemand.from_data(row) for row in
                  _list(data.get("cross_demands"), "fixture cross demands")),
            tuple(CoupledContextDemand.from_data(row) for row in
                  _list(data.get("coupled_demands"), "fixture coupled demands")),
            tuple(inherited),
            _str(data.get("fixture_sha256"), "fixture digest"),
        )
        _round_trip(data, result.to_data(), "Plan-19 demand fixture")
        return result


__all__ = [
    "ContextCore", "CoupledContextDemand", "CrossContextDemand",
    "EXPECTED_PLAN19_DEMAND_FIXTURE_SHA256", "ExactTerminalMacro",
    "PLAN19_DEMAND_SCHEMA_VERSION", "Plan19DemandFixture",
    "Plan19RecordError",
]
