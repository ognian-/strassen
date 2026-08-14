#!/usr/bin/env python3
"""Exact direct-coordinate contexts for Plan 19.

The Plan-18 rooted state quite correctly authenticates the historical route
that produced a terminal.  Plan 19 asks a different algebraic question: once
``sum(P) == T`` is known literally, can ``T`` be replaced by ``P`` at its
tagged coordinate occurrence?  This module implements that route-erased
theorem without weakening or modifying the Plan-18 validator.

Every state is replayed from its literal block root.  Joint terminal macros
reserve all primitive sources before inserting any endpoint, relations act on
exact signed occurrences, and normalization cancels only literal inverses.
Historical routes, actions, ancestry, and depth are annotations and are
therefore absent from :attr:`CoordinateState.future_key`.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import permutations
from typing import Iterable, Mapping, Sequence

from plan14_records import SparseEntries, add_sparse, negate_sparse
from plan17_records import TermKey, TermWitness, term_sum
from plan18_records import DirectedExactRelation
from plan19_records import (
    ContextCore, CoupledContextDemand, CrossContextDemand,
    ExactTerminalMacro,
)
from u3_anchor import fixed_anchor
from u3_branch import stable_digest
from u3_plan18_cover import (
    DefectProfile, TaggedTerm, _literal_root_terms,
    _normalize_with_cancellation, defect_profile, witness_from_rank_one,
)


class Plan19ContextError(ValueError):
    """A direct macro, exact occurrence, or transported context is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan19ContextError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _term_data(value: TermKey) -> list[object]:
    return [value[0], [list(row) for row in value[1]]]


def _canonical_witnesses(
    values: Iterable[TermWitness], *, allow_empty: bool = False,
    allow_support_collisions: bool = False,
) -> tuple[TermWitness, ...]:
    rows = tuple(sorted(values, key=lambda row: row.term_key))
    _require(
        (allow_empty or bool(rows))
        and all(type(row) is TermWitness for row in rows)
        and len({row.term_key for row in rows}) == len(rows)
        and (allow_support_collisions
             or len({row.column for row in rows}) == len(rows)),
        "literal side is empty, repeated, or support-colliding",
    )
    return rows


def _canonical_owners(values: Sequence[str]) -> tuple[str, ...]:
    rows = tuple(values)
    _require(
        rows and rows == tuple(sorted(set(rows)))
        and all(type(row) is str and row for row in rows),
        "owner occurrence set is empty, duplicated, or noncanonical",
    )
    return rows


def _owner_slot(owner: str) -> int | None:
    fields = owner.split(":")
    if len(fields) == 3 and fields[0] == "seed":
        try:
            return int(fields[1])
        except ValueError:
            return None
    return None


def _owner_seed_colors(owners: Iterable[str]) -> tuple[int, ...]:
    return tuple(sorted({slot for owner in owners
                         if (slot := _owner_slot(owner)) is not None}))


def _expected_seed_id(macro: ExactTerminalMacro) -> str:
    return stable_digest({
        "schema": "plan17_seed_fiber_v1",
        "seed": _term_data(macro.seed_term.term_key),
        "goal_pair": list(macro.goal_pair),
    })


def _expected_terminal_id(macro: ExactTerminalMacro) -> str:
    return stable_digest({
        "schema": "plan18_mathematical_seed_terminal_v1",
        "seed": _term_data(macro.seed_term.term_key),
        "goal_pair": list(macro.goal_pair),
        "endpoint": [_term_data(row.term_key)
                     for row in macro.endpoint_terms],
    })


@lru_cache(maxsize=1)
def _seed_goal_index() -> Mapping[int, tuple[int, int]]:
    from u3_plan14_molecules import open_seed_molecules
    return {row.seed_index: row.goal_pair for row in open_seed_molecules()}


@dataclass(frozen=True, slots=True)
class DirectMacroBinding:
    """One exact terminal equality bound to one root seed slot."""

    terminal_id: str
    seed_id: str
    seed_slot: int
    goal_pair: tuple[int, int]
    source_term: TermWitness
    endpoint_terms: tuple[TermWitness, ...]
    equality_sha256: str

    def __post_init__(self) -> None:
        endpoint = _canonical_witnesses(self.endpoint_terms)
        _require(
            _valid_id(self.terminal_id) and _valid_id(self.seed_id)
            and type(self.seed_slot) is int and 0 <= self.seed_slot < 3
            and self.goal_pair == tuple(sorted(set(self.goal_pair)))
            and len(self.goal_pair) == 2
            and type(self.source_term) is TermWitness
            and self.endpoint_terms == endpoint
            and term_sum(endpoint) == self.source_term.entries,
            "direct terminal binding lost its literal equality or slot type",
        )
        expected = stable_digest({
            "schema": "plan19_direct_macro_binding_v1",
            "terminal": self.terminal_id,
            "seed_id": self.seed_id,
            "slot": self.seed_slot,
            "goal_pair": list(self.goal_pair),
            "source": self.source_term.to_data(),
            "endpoint": [row.to_data() for row in endpoint],
        })
        _require(self.equality_sha256 == expected,
                 "direct terminal binding digest is stale")

    @classmethod
    def from_macro(
        cls, macro: ExactTerminalMacro, seed_slot: int,
    ) -> "DirectMacroBinding":
        _require(type(macro) is ExactTerminalMacro,
                 "direct binding needs an exact Plan-19 terminal macro")
        payload = {
            "schema": "plan19_direct_macro_binding_v1",
            "terminal": macro.terminal_id,
            "seed_id": macro.seed_id,
            "slot": seed_slot,
            "goal_pair": list(macro.goal_pair),
            "source": macro.seed_term.to_data(),
            "endpoint": [row.to_data() for row in macro.endpoint_terms],
        }
        return cls(
            macro.terminal_id, macro.seed_id, seed_slot, macro.goal_pair,
            macro.seed_term, macro.endpoint_terms, stable_digest(payload),
        )

    def to_data(self) -> dict[str, object]:
        return {
            "terminal_id": self.terminal_id,
            "seed_id": self.seed_id,
            "seed_slot": self.seed_slot,
            "goal_pair": list(self.goal_pair),
            "source_term": self.source_term.to_data(),
            "endpoint_terms": [row.to_data() for row in self.endpoint_terms],
            "equality_sha256": self.equality_sha256,
        }


@dataclass(frozen=True, slots=True)
class ExactContextStep:
    """One atomic terminal group or named exact relation in a certificate."""

    step_kind: str
    operation_ids: tuple[str, ...]
    terminal_bindings: tuple[DirectMacroBinding, ...]
    consumed_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    owner_assignment: tuple[tuple[TermKey, tuple[str, ...]], ...]
    produced_owner_assignment: tuple[
        tuple[TermKey, tuple[str, ...]], ...
    ]
    canceled_pairs: tuple[tuple[TermKey, TermKey], ...]
    pre_normalization_weight: int
    result_weight: int
    path_peak_weight: int
    interaction_kinds: tuple[str, ...] = ()
    interaction_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        consumed = _canonical_witnesses(self.consumed_terms)
        produced = _canonical_witnesses(
            self.produced_terms, allow_support_collisions=True,
        )
        consumed_keys = tuple(row.term_key for row in consumed)
        produced_keys = tuple(row.term_key for row in produced)
        _require(
            self.step_kind in {"direct_terminal_macro", "exact_relation"}
            and self.operation_ids == tuple(sorted(set(self.operation_ids)))
            and self.operation_ids
            and all(_valid_id(row) for row in self.operation_ids)
            and self.consumed_terms == consumed
            and self.produced_terms == produced
            and term_sum(consumed) == term_sum(produced),
            "context step is not a canonical exact equality",
        )
        _require(
            self.owner_assignment == tuple(sorted(self.owner_assignment))
            and tuple(key for key, _ in self.owner_assignment) == consumed_keys
            and self.produced_owner_assignment
            == tuple(sorted(self.produced_owner_assignment))
            and tuple(key for key, _ in self.produced_owner_assignment)
            == produced_keys
            and all(owners == _canonical_owners(owners)
                    for _, owners in self.owner_assignment
                    + self.produced_owner_assignment),
            "context step owner occurrence ledger is malformed",
        )
        _require(
            self.canceled_pairs == tuple(sorted(self.canceled_pairs))
            and all(left[0] == right[0]
                    and left[1] == negate_sparse(right[1])
                    for left, right in self.canceled_pairs)
            and type(self.pre_normalization_weight) is int
            and type(self.result_weight) is int
            and type(self.path_peak_weight) is int
            and self.pre_normalization_weight >= 0
            and self.result_weight >= 0
            and self.path_peak_weight >= self.pre_normalization_weight,
            "context step cancellation or weight ledger is malformed",
        )
        _require(
            self.interaction_kinds
            == tuple(sorted(set(self.interaction_kinds)))
            and all(row in {"cross", "coupled", "descendant"}
                    for row in self.interaction_kinds)
            and self.interaction_ids == tuple(sorted(set(
                self.interaction_ids
            )))
            and all(_valid_id(row) for row in self.interaction_ids),
            "context interaction annotations are malformed",
        )
        if self.step_kind == "direct_terminal_macro":
            bindings = tuple(sorted(
                self.terminal_bindings,
                key=lambda row: (row.seed_slot, row.terminal_id),
            ))
            _require(
                self.terminal_bindings == bindings
                and len({row.seed_slot for row in bindings}) == len(bindings)
                and self.operation_ids
                == tuple(sorted(row.terminal_id for row in bindings))
                and consumed_keys
                == tuple(sorted(row.source_term.term_key for row in bindings))
                and produced_keys == tuple(sorted(
                    term.term_key for row in bindings
                    for term in row.endpoint_terms
                )),
                "joint terminal step lost its atomic binding partition",
            )
        else:
            _require(not self.terminal_bindings
                     and len(self.operation_ids) == 1,
                     "exact relation step carries terminal bindings")

    def to_data(self) -> dict[str, object]:
        return {
            "step_kind": self.step_kind,
            "operation_ids": list(self.operation_ids),
            "terminal_bindings": [row.to_data()
                                  for row in self.terminal_bindings],
            "consumed_terms": [row.to_data() for row in self.consumed_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "owner_assignment": [[_term_data(key), list(owners)]
                                 for key, owners in self.owner_assignment],
            "produced_owner_assignment": [
                [_term_data(key), list(owners)]
                for key, owners in self.produced_owner_assignment
            ],
            "canceled_pairs": [[_term_data(left), _term_data(right)]
                               for left, right in self.canceled_pairs],
            "pre_normalization_weight": self.pre_normalization_weight,
            "result_weight": self.result_weight,
            "path_peak_weight": self.path_peak_weight,
            "interaction_kinds": list(self.interaction_kinds),
            "interaction_ids": list(self.interaction_ids),
        }


@dataclass(frozen=True, slots=True)
class CompactDefectProjection:
    """Future-useful masks plus a digest binding the complete 729-cell trace."""

    v_cells: tuple[int, ...]
    u_c_cells: tuple[int, ...]
    u0_cells: tuple[int, ...]
    u1_cells: tuple[int, ...]
    trace_sha256: str
    input_binding: str

    def __post_init__(self) -> None:
        _require(
            all(rows == tuple(sorted(set(rows)))
                and all(type(cell) is int and 0 <= cell < 729
                        for cell in rows)
                for rows in (self.v_cells, self.u_c_cells,
                             self.u0_cells, self.u1_cells))
            and _valid_id(self.trace_sha256)
            and _valid_id(self.input_binding),
            "compact defect projection is malformed",
        )

    @property
    def private_cells(self) -> tuple[int, ...]:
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

    def to_data(self) -> dict[str, object]:
        return {
            "v_cells": list(self.v_cells),
            "u_c_cells": list(self.u_c_cells),
            "u0_cells": list(self.u0_cells),
            "u1_cells": list(self.u1_cells),
            "score": list(self.score),
            "trace_sha256": self.trace_sha256,
            "input_binding": self.input_binding,
        }


def compact_defect_projection(profile: DefectProfile) -> CompactDefectProjection:
    """Drop the bulky trace only after binding every one of its 729 entries."""

    _require(type(profile) is DefectProfile,
             "compact projection needs a complete Plan-18 defect trace")
    trace = stable_digest({
        "schema": "plan19_compact_defect_trace_v1",
        "incidence": list(profile.incidence_multiplicities),
        "flexible": list(profile.flexible_multiplicities),
        "nonlinear": [[row.numerator, row.denominator]
                      for row in profile.nonlinear_residuals],
        "input_binding": profile.input_binding,
    })
    return CompactDefectProjection(
        profile.v_cells, profile.u_c_cells, profile.u0_cells,
        profile.u1_cells, trace, profile.input_binding,
    )


@lru_cache(maxsize=60_000)
def _cached_defect_projection(
    terms: tuple[TaggedTerm, ...], boundary_entries: SparseEntries,
) -> CompactDefectProjection:
    """Cache the exact 729-cell projection by algebraic future data.

    The affected shell often reaches one future through several derivations.
    Its defect is a function of the literal terms and boundary, not of path or
    provenance, so recomputing the same 729 cells before canonical merging is
    pure duplicate work.  The cache retains the compact projection only; full
    traces are still reconstructed for audit rows and independent checks.
    """

    return compact_defect_projection(defect_profile(
        terms, boundary_entries=boundary_entries,
    ))


@dataclass(frozen=True, slots=True)
class CoordinateState:
    """One route-erased exact presentation in a literal raw root frame."""

    core_id: str
    lane: str
    goal_pairs: tuple[tuple[int, int], ...]
    boundary_entries: SparseEntries
    root_seed_columns: tuple[int, int, int]
    root_removed_singletons: tuple[int, ...]
    root_support_indices: tuple[int, ...]
    root_known_indices: tuple[int, ...]
    terms: tuple[TaggedTerm, ...]
    steps: tuple[ExactContextStep, ...]
    peak_weight: int
    relation_depth: int
    authority: str
    demand_ids: tuple[str, ...]
    teacher_ids: tuple[str, ...]
    interaction_kinds: tuple[str, ...]
    action_ids: tuple[str, ...]
    defect: CompactDefectProjection

    def __post_init__(self) -> None:
        _validate_coordinate_state(self)

    @property
    def witnesses(self) -> tuple[TermWitness, ...]:
        return tuple(row.witness for row in self.terms)

    @property
    def future_key(self) -> tuple[object, ...]:
        """All and only data that can change future exact applicability."""

        return (
            self.core_id, self.lane, self.goal_pairs, self.boundary_entries,
            tuple((row.witness.term_sha256, row.owners)
                  for row in self.terms),
            tuple(sorted(fixed_anchor().indices)),
        )

    @property
    def continuation_key(self) -> tuple[object, ...]:
        return self.future_key

    @property
    def future_id(self) -> str:
        return stable_digest({
            "schema": "plan19_algebraic_future_state_v1",
            "core": self.core_id,
            "lane": self.lane,
            "goal_pairs": [list(row) for row in self.goal_pairs],
            "boundary": [list(row) for row in self.boundary_entries],
            "terms": [[row.witness.term_sha256, list(row.owners)]
                      for row in self.terms],
            "sealed_anchor": list(sorted(fixed_anchor().indices)),
        })

    @property
    def state_id(self) -> str:
        return stable_digest(self.to_data())

    @property
    def discovery_id(self) -> str:
        return self.future_id

    @property
    def rooted_context_id(self) -> str:
        return self.core_id

    @property
    def path_ids(self) -> tuple[str, ...]:
        return tuple(operation for step in self.steps
                     for operation in step.operation_ids)

    def to_data(self, *, include_full_trace: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "schema": "plan19_coordinate_state_v1",
            "core_id": self.core_id,
            "lane": self.lane,
            "goal_pairs": [list(row) for row in self.goal_pairs],
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "root_seed_columns": list(self.root_seed_columns),
            "root_removed_singletons": list(self.root_removed_singletons),
            "root_support_indices": list(self.root_support_indices),
            "root_known_indices": list(self.root_known_indices),
            "terms": [row.to_data() for row in self.terms],
            "steps": [row.to_data() for row in self.steps],
            "peak_weight": self.peak_weight,
            "relation_depth": self.relation_depth,
            "authority": self.authority,
            "demand_ids": list(self.demand_ids),
            "teacher_ids": list(self.teacher_ids),
            "interaction_kinds": list(self.interaction_kinds),
            "action_ids": list(self.action_ids),
            "defect": self.defect.to_data(),
            "future_id": self.future_id,
        }
        if include_full_trace:
            data["full_defect"] = full_defect_profile(self).to_data(
                include_trace=True,
            )
        return data


@lru_cache(maxsize=10_530)
def _expected_context_core(
    lane: str, seeds: tuple[int, int, int],
) -> ContextCore:
    from u3_plan17_compose import _catalogs, _make_core

    molecules, _, _ = _catalogs()
    return ContextCore.from_core(_make_core(lane, seeds, molecules))


def _context_core(state: CoordinateState) -> ContextCore:
    return _expected_context_core(state.lane, state.root_seed_columns)


def _replay_steps(state: CoordinateState) -> tuple[TaggedTerm, ...]:
    live = _literal_root_terms(
        state.root_seed_columns, state.root_removed_singletons,
    )
    peak = 23
    anchor_columns = set(fixed_anchor().indices)
    for step in state.steps:
        _validate_step_registry(step)
        by_key = {row.term_key: row for row in live}
        consumed_keys = tuple(row.term_key for row in step.consumed_terms)
        _require(all(key in by_key for key in consumed_keys),
                 "certificate step consumes an absent literal occurrence")
        _require(all(by_key[row.term_key].witness == row
                     for row in step.consumed_terms),
                 "certificate step source factors changed")
        expected_owners = tuple(
            (key, by_key[key].owners) for key in consumed_keys
        )
        _require(step.owner_assignment == expected_owners,
                 "certificate step source owner assignment changed")
        remaining = tuple(row for row in live
                          if row.term_key not in set(consumed_keys))
        produced_owner = dict(step.produced_owner_assignment)
        origin = (
            "macro:" + stable_digest(list(step.operation_ids))
            if step.step_kind == "direct_terminal_macro"
            else "relation:" + step.operation_ids[0]
        )
        produced = tuple(TaggedTerm(
            row, produced_owner[row.term_key], origin,
        ) for row in step.produced_terms)
        _require(step.pre_normalization_weight
                 == len(remaining) + len(produced),
                 "certificate pre-normalization weight changed")
        normalized, canceled, _, _ = _normalize_with_cancellation(
            remaining + produced, anchor_columns=anchor_columns,
        )
        _require(canceled == step.canceled_pairs
                 and len(normalized) == step.result_weight,
                 "certificate cancellation/result ledger does not replay")
        peak = max(peak, step.pre_normalization_weight)
        _require(step.path_peak_weight == peak,
                 "certificate peak weight does not replay")
        live = normalized
    return live


def _validate_step_registry(step: ExactContextStep) -> None:
    """Resolve certificate authority from literal frozen registry rows."""

    if step.step_kind == "direct_terminal_macro":
        registry = _full_terminal_macro_registry()
        for binding in step.terminal_bindings:
            macro = registry.get(binding.terminal_id)
            _require(
                macro is not None
                and binding.seed_id == macro.seed_id
                and binding.source_term == macro.seed_term
                and binding.goal_pair == macro.goal_pair
                and binding.endpoint_terms == macro.endpoint_terms,
                "certificate terminal binding is outside the frozen literal registry",
            )
        _require(step.operation_ids == tuple(sorted(
            row.terminal_id for row in step.terminal_bindings
        )), "certificate terminal operation IDs do not resolve")
        return
    relation = _relation_by_id().get(step.operation_ids[0])
    _require(
        relation is not None
        and step.consumed_terms == relation.required_terms
        and step.produced_terms == relation.produced_terms,
        "certificate relation is outside the frozen 516-row literal registry",
    )


def _validate_coordinate_state(state: CoordinateState) -> None:
    _require(
        _valid_id(state.core_id)
        and state.lane in {"observed_orbit_triple", "mixed_high_low_low"}
        and state.goal_pairs == tuple(sorted(set(state.goal_pairs)))
        and len(state.goal_pairs) == 3
        and state.boundary_entries == tuple(sorted(state.boundary_entries))
        and state.root_seed_columns
        == tuple(sorted(set(state.root_seed_columns)))
        and len(state.root_seed_columns) == 3
        and state.root_removed_singletons
        == tuple(sorted(set(state.root_removed_singletons)))
        and state.root_support_indices
        == tuple(sorted(set(state.root_support_indices)))
        and state.root_known_indices
        == tuple(sorted(set(state.root_known_indices))),
        "coordinate state root context is malformed",
    )
    core = _context_core(state)
    _require(
        (state.core_id, state.goal_pairs, state.boundary_entries,
         state.root_removed_singletons, state.root_support_indices,
         state.root_known_indices)
        == (core.core_id, core.goal_pairs, core.boundary_entries,
            core.removed_singletons, core.support_indices,
            core.known_indices),
        "coordinate state differs from its exact three-seed raw core",
    )
    _require(
        state.terms == tuple(sorted(state.terms,
                                    key=lambda row: row.term_key))
        and len({row.term_key for row in state.terms}) == len(state.terms)
        and len({row.witness.column for row in state.terms}) == len(state.terms),
        "coordinate state repeats an exact term or support column",
    )
    allowed = {
        *(f"anchor:{column}" for column in fixed_anchor().indices),
        *(f"seed:{slot}:{column}"
          for slot, column in enumerate(state.root_seed_columns)),
        *(f"fringe:{column}" for column in state.root_support_indices
          if column not in set(fixed_anchor().indices)
          and column not in set(state.root_seed_columns)),
    }
    _require(all(row.owners == tuple(sorted(set(row.owners)))
                 and row.owners and set(row.owners) <= allowed
                 for row in state.terms),
             "coordinate state owner occurrence left its root universe")
    replayed = _replay_steps(state)
    _require(replayed == state.terms,
             "coordinate certificate does not replay its live endpoint")
    anchor_by_column = {
        row.witness.column: row.witness for row in state.terms
        if row.witness.column in set(fixed_anchor().indices)
    }
    root_anchor = {
        row.witness.column: row.witness for row in _literal_root_terms(
            state.root_seed_columns, state.root_removed_singletons,
        ) if row.witness.column in set(fixed_anchor().indices)
    }
    _require(anchor_by_column == root_anchor,
             "coordinate certificate changed the sealed anchor factor point")
    from u3_plan18_cover import _target_entries

    _require(add_sparse(term_sum(state.witnesses),
                        negate_sparse(_target_entries()))
             == state.boundary_entries,
             "coordinate certificate changed its exact open boundary")
    _require(
        type(state.peak_weight) is int
        and state.peak_weight == max(
            (23, *(row.path_peak_weight for row in state.steps))
        )
        and type(state.relation_depth) is int
        and state.relation_depth == sum(
            row.step_kind == "exact_relation" for row in state.steps
        )
        and state.authority in {"literal_block_root", "direct_coordinate_macro"}
        and state.authority
        == ("literal_block_root" if not state.steps
            else "direct_coordinate_macro"),
        "coordinate state authority, peak, or relation depth is malformed",
    )
    for values in (state.demand_ids, state.teacher_ids, state.action_ids):
        _require(values == tuple(sorted(set(values)))
                 and all(_valid_id(row) for row in values),
                 "coordinate annotation IDs are noncanonical")
    _require(state.interaction_kinds
             == tuple(sorted(set(state.interaction_kinds)))
             and all(row in {"cross", "coupled", "descendant"}
                     for row in state.interaction_kinds),
             "coordinate interaction kinds are malformed")
    expected = _cached_defect_projection(
        state.terms, state.boundary_entries,
    )
    _require(type(state.defect) is CompactDefectProjection
             and state.defect == expected,
             "coordinate compact defect does not replay all 729 cells")


@lru_cache(maxsize=10_530)
def reconstruct_coordinate_root(core: object) -> CoordinateState:
    """Adapt one exact Plan-17/Plan-19 core to a route-erased root state."""

    if type(core) is ContextCore:
        core = core.as_three_seed_core()
    from u3_plan17_compose import ThreeSeedCore
    from u3_plan18_cover import reconstruct_root

    _require(type(core) is ThreeSeedCore,
             "coordinate reconstruction needs an exact three-seed core")
    rooted = reconstruct_root(core)
    return CoordinateState(
        rooted.core_id, rooted.lane, rooted.goal_pairs,
        rooted.boundary_entries, rooted.root_seed_columns,
        rooted.root_removed_singletons, rooted.root_support_indices,
        rooted.root_known_indices, rooted.terms, (), 23, 0,
        "literal_block_root", (), (), (), (),
        compact_defect_projection(rooted.defect),
    )


def full_defect_profile(state: CoordinateState) -> DefectProfile:
    """Reconstruct the complete trace for audit rows and coefficient gates."""

    _require(type(state) is CoordinateState,
             "full defect replay needs a coordinate state")
    result = defect_profile(state.terms,
                            boundary_entries=state.boundary_entries)
    _require(compact_defect_projection(result) == state.defect,
             "full and compact defect traces disagree")
    return result


def _make_state(
    source: CoordinateState, terms: tuple[TaggedTerm, ...],
    step: ExactContextStep, *, demand_ids: Sequence[str] = (),
    teacher_ids: Sequence[str] = (), interaction_kinds: Sequence[str] = (),
) -> CoordinateState:
    all_demands = tuple(sorted(set(source.demand_ids) | set(demand_ids)))
    all_teachers = tuple(sorted(set(source.teacher_ids) | set(teacher_ids)))
    all_kinds = tuple(sorted(set(source.interaction_kinds)
                             | set(interaction_kinds)))
    projection = _cached_defect_projection(
        terms, source.boundary_entries,
    )
    return CoordinateState(
        source.core_id, source.lane, source.goal_pairs,
        source.boundary_entries, source.root_seed_columns,
        source.root_removed_singletons, source.root_support_indices,
        source.root_known_indices, terms, source.steps + (step,),
        step.path_peak_weight,
        source.relation_depth + (step.step_kind == "exact_relation"),
        "direct_coordinate_macro", all_demands, all_teachers, all_kinds,
        source.action_ids, projection,
    )


def apply_direct_macros(
    state: CoordinateState, macros: Sequence[ExactTerminalMacro], *,
    maximum_weight: int = 32,
) -> tuple[CoordinateState | None, str]:
    """Apply distinct seed-terminal equalities as one atomic coordinate step.

    All exact primitive sources are reserved and removed before any endpoint
    is inserted.  This is the authoritative commutative operation; sequential
    order replay is exposed separately as a diagnostic.
    """

    _require(
        type(state) is CoordinateState and macros
        and all(type(row) is ExactTerminalMacro for row in macros)
        and type(maximum_weight) is int and maximum_weight >= 0,
        "direct macro input is malformed",
    )
    by_key = {row.term_key: row for row in state.terms}
    bindings = []
    selected: dict[TermKey, TaggedTerm] = {}
    used_slots = set()
    for macro in macros:
        if (macro.seed_id != _expected_seed_id(macro)
                or macro.terminal_id != _expected_terminal_id(macro)):
            return None, "terminal_literal_identity_mismatch"
        key = macro.seed_term.term_key
        if key not in by_key:
            return None, "primitive_seed_source_absent"
        source = by_key[key]
        slots = _owner_seed_colors(source.owners)
        if len(slots) != 1:
            return None, "primitive_seed_owner_malformed"
        slot = slots[0]
        if slot in used_slots or key in selected:
            return None, "primitive_seed_occurrence_reused"
        if source.witness != macro.seed_term:
            return None, "primitive_seed_literal_mismatch"
        if state.root_seed_columns[slot] != macro.seed_term.column:
            return None, "primitive_seed_slot_mismatch"
        expected_goal = _seed_goal_index().get(macro.seed_term.column)
        if (expected_goal != macro.goal_pair
                or expected_goal not in state.goal_pairs):
            return None, "primitive_seed_goal_mismatch"
        used_slots.add(slot)
        selected[key] = source
        bindings.append(DirectMacroBinding.from_macro(macro, slot))
    bindings_tuple = tuple(sorted(
        bindings, key=lambda row: (row.seed_slot, row.terminal_id),
    ))
    consumed = _canonical_witnesses(
        row.witness for row in selected.values()
    )
    consumed_keys = {row.term_key for row in consumed}
    remaining = tuple(row for row in state.terms
                      if row.term_key not in consumed_keys)
    produced_rows = []
    produced_owner_rows = []
    for binding in bindings_tuple:
        source = selected[binding.source_term.term_key]
        for witness in binding.endpoint_terms:
            produced_rows.append(witness)
            produced_owner_rows.append((witness.term_key, source.owners))
    try:
        produced = _canonical_witnesses(
            produced_rows, allow_support_collisions=True,
        )
    except Plan19ContextError:
        return None, "joint_macro_endpoint_collision"
    produced_owner = tuple(sorted(produced_owner_rows))
    if len({key for key, _ in produced_owner}) != len(produced_owner):
        return None, "joint_macro_endpoint_reused"
    origin = "macro:" + stable_digest(
        sorted(row.terminal_id for row in bindings_tuple)
    )
    inserted = tuple(TaggedTerm(
        witness, dict(produced_owner)[witness.term_key], origin,
    ) for witness in produced)
    pre_weight = len(remaining) + len(inserted)
    peak = max(state.peak_weight, pre_weight)
    if peak > maximum_weight:
        return None, "positive_expansion_frontier"
    try:
        normalized, canceled, _, _ = _normalize_with_cancellation(
            remaining + inserted,
            anchor_columns=set(fixed_anchor().indices),
        )
    except ValueError as exc:
        return None, str(exc)
    if add_sparse(term_sum(tuple(row.witness for row in normalized)),
                  negate_sparse(_target_entries_cached())) \
            != state.boundary_entries:
        return None, "open_tensor_boundary_changed"
    owner_assignment = tuple(sorted(
        (key, selected[key].owners) for key in consumed_keys
    ))
    step = ExactContextStep(
        "direct_terminal_macro",
        tuple(sorted(row.terminal_id for row in bindings_tuple)),
        bindings_tuple, consumed, produced, owner_assignment,
        produced_owner, canceled, pre_weight, len(normalized), peak,
    )
    return _make_state(state, normalized, step), "applied"


@lru_cache(maxsize=1)
def _target_entries_cached() -> SparseEntries:
    from u3_plan18_cover import _target_entries
    return _target_entries()


def sequential_macro_regression(
    root: CoordinateState, macros: Sequence[ExactTerminalMacro], *,
    maximum_weight: int = 32,
) -> tuple[tuple[tuple[int, ...], str, str | None], ...]:
    """Replay every slot order without using it as application authority."""

    _require(type(root) is CoordinateState and macros,
             "sequential regression needs a coordinate root and macros")
    rows = []
    slot_macros = []
    live = {row.term_key: row for row in root.terms}
    for macro in macros:
        source = live.get(macro.seed_term.term_key)
        _require(source is not None,
                 "sequential regression macro source is absent")
        slots = _owner_seed_colors(source.owners)
        _require(len(slots) == 1,
                 "sequential regression source has no unique seed slot")
        slot_macros.append((slots[0], macro))
    for order in permutations(sorted(slot for slot, _ in slot_macros)):
        state: CoordinateState | None = root
        disposition = "applied"
        by_slot = dict(slot_macros)
        for slot in order:
            assert state is not None
            state, disposition = apply_direct_macros(
                state, (by_slot[slot],), maximum_weight=maximum_weight,
            )
            if state is None:
                break
        rows.append((order, disposition,
                     None if state is None else state.future_id))
    return tuple(rows)


@lru_cache(maxsize=1)
def _relation_by_id() -> Mapping[str, DirectedExactRelation]:
    from u3_plan18_terminals import compile_terminal_atlas
    atlas = compile_terminal_atlas()
    return {row.directed_id: row for row in atlas.directed_relations}


@lru_cache(maxsize=1)
def _relation_by_sides() -> Mapping[
    tuple[tuple[TermKey, ...], tuple[TermKey, ...]], DirectedExactRelation
]:
    return {
        (tuple(row.term_key for row in relation.required_terms),
         tuple(row.term_key for row in relation.produced_terms)): relation
        for relation in _relation_by_id().values()
    }


def resolve_directed_relation(
    relation: str | DirectedExactRelation,
) -> DirectedExactRelation:
    if type(relation) is DirectedExactRelation:
        registered = _relation_by_id().get(relation.directed_id)
        _require(registered == relation,
                 "supplied exact relation differs from the 516-row registry")
        return relation
    _require(type(relation) is str and relation in _relation_by_id(),
             "named exact relation is outside the 516-row registry")
    return _relation_by_id()[relation]


def apply_named_relation(
    state: CoordinateState, relation: str | DirectedExactRelation, *,
    expected_required_owners: Mapping[TermKey, Sequence[str]] | None = None,
    interaction_kind: str = "descendant",
    interaction_id: str | None = None,
    maximum_weight: int = 32,
) -> tuple[CoordinateState | None, str]:
    """Apply one frozen exact relation to exact live owner occurrences."""

    _require(
        type(state) is CoordinateState
        and interaction_kind in {"cross", "coupled", "descendant"}
        and (interaction_id is None or _valid_id(interaction_id))
        and type(maximum_weight) is int and maximum_weight >= 0,
        "named relation input is malformed",
    )
    relation = resolve_directed_relation(relation)
    by_key = {row.term_key: row for row in state.terms}
    required = relation.required_terms
    required_keys = tuple(row.term_key for row in required)
    if any(key not in by_key for key in required_keys):
        present = sum(key in by_key for key in required_keys)
        return None, ("required_exact_source_absent" if not present
                      else "required_exact_source_partial")
    selected = tuple(by_key[key] for key in required_keys)
    if any(row.witness != witness
           for row, witness in zip(selected, required)):
        return None, "required_exact_source_signing_mismatch"
    if expected_required_owners is not None:
        if set(expected_required_owners) != set(required_keys):
            return None, "tagged_owner_assignment_domain_mismatch"
        if any(tuple(expected_required_owners[row.term_key]) != row.owners
               for row in selected):
            return None, "tagged_owner_assignment_mismatch"
    if any(row.witness.column in set(fixed_anchor().indices)
           for row in selected):
        return None, "sealed_anchor_consumption"
    inherited = tuple(sorted({owner for row in selected
                              for owner in row.owners}))
    if not inherited:
        return None, "tagged_owner_assignment_empty"
    remaining = tuple(row for row in state.terms
                      if row.term_key not in set(required_keys))
    produced = relation.produced_terms
    produced_tagged = tuple(TaggedTerm(
        row, inherited, f"relation:{relation.directed_id}",
    ) for row in produced)
    pre_weight = len(remaining) + len(produced_tagged)
    peak = max(state.peak_weight, pre_weight)
    if peak > maximum_weight:
        return None, "positive_expansion_frontier"
    try:
        normalized, canceled, _, _ = _normalize_with_cancellation(
            remaining + produced_tagged,
            anchor_columns=set(fixed_anchor().indices),
        )
    except ValueError as exc:
        return None, str(exc)
    if add_sparse(term_sum(tuple(row.witness for row in normalized)),
                  negate_sparse(_target_entries_cached())) \
            != state.boundary_entries:
        return None, "open_tensor_boundary_changed"
    step = ExactContextStep(
        "exact_relation", (relation.directed_id,), (), required, produced,
        tuple((row.term_key, row.owners) for row in selected),
        tuple((row.term_key, inherited) for row in produced),
        canceled, pre_weight, len(normalized), peak,
        (interaction_kind,), (() if interaction_id is None
                              else (interaction_id,)),
    )
    demands = ((interaction_id,) if interaction_kind == "cross"
               and interaction_id is not None else ())
    teachers = ((interaction_id,) if interaction_kind == "coupled"
                and interaction_id is not None else ())
    return _make_state(
        state, normalized, step, demand_ids=demands,
        teacher_ids=teachers, interaction_kinds=(interaction_kind,),
    ), "applied"


def apply_cross_demand(
    root: CoordinateState, demand: CrossContextDemand,
    terminal_by_id: Mapping[str, ExactTerminalMacro], *,
    maximum_weight: int = 32,
) -> tuple[CoordinateState | None, str]:
    """Construct and replay one of the frozen 368 cross interactions."""

    _require(type(demand) is CrossContextDemand,
             "cross replay needs a strict context-demand row")
    if root.core_id != demand.core_id:
        return None, "cross_core_mismatch"
    try:
        macros = tuple(terminal_by_id[row] for row in demand.terminal_ids)
    except KeyError:
        return None, "cross_terminal_absent"
    context, reason = apply_direct_macros(
        root, macros, maximum_weight=maximum_weight,
    )
    if context is None:
        return None, reason
    if context.witnesses != demand.source_terms:
        return None, "cross_source_projection_mismatch"
    expected_owners = dict(demand.owner_assignment)
    result, reason = apply_named_relation(
        context, demand.directed_relation_id,
        expected_required_owners=expected_owners,
        interaction_kind="cross", interaction_id=demand.demand_id,
        maximum_weight=maximum_weight,
    )
    if result is None:
        return None, reason
    if result.witnesses != demand.result_terms:
        return None, "cross_result_projection_mismatch"
    if len(result.steps[-1].canceled_pairs):
        return None, "cross_unexpected_inverse_cancellation"
    colors = _owner_seed_colors(
        owner for _, owners in result.steps[-1].owner_assignment
        for owner in owners
    )
    if len(colors) != 2:
        return None, "cross_owner_color_mismatch"
    return result, "applied"


@lru_cache(maxsize=1)
def _coupled_teacher_registry() -> Mapping[str, object]:
    from u3_plan18_terminals import compile_terminal_atlas
    atlas = compile_terminal_atlas()
    return {row.application_id: row for row in atlas.coupled_applications}


def _owned_state_digest(state: CoordinateState) -> str:
    return stable_digest({
        "schema": "plan19_exact_owned_context_state_v1",
        "core": state.core_id,
        "terms": [[row.witness.term_sha256, list(row.owners)]
                  for row in state.terms],
    })


def coupled_teacher_owner_assignment(
    root: CoordinateState, demand: CoupledContextDemand,
) -> tuple[tuple[TermKey, tuple[str, ...]], ...]:
    """Rebind abstract teacher state owners to exact raw seed occurrences."""

    _require(type(root) is CoordinateState
             and type(demand) is CoupledContextDemand
             and root.core_id == demand.core_id,
             "coupled owner binding needs its exact demanded raw core")
    teacher = _coupled_teacher_registry().get(demand.application_id)
    _require(teacher is not None,
             "coupled demand names a teacher outside the frozen registry")
    from u3_plan18_terminals import compile_terminal_atlas
    atlas = compile_terminal_atlas()
    route_rows = {
        route.route_id: (terminal, route)
        for terminal in atlas.terminals for route in terminal.routes
    }
    try:
        selected = tuple(route_rows[row]
                         for row in teacher.source_route_ids)
    except KeyError as exc:
        raise Plan19ContextError(
            "coupled teacher source route left the frozen terminal registry"
        ) from exc
    state_to_terminal = {
        route.application_state_id: terminal
        for terminal, route in selected
    }
    _require(
        set(state_to_terminal) == set(teacher.source_state_ids)
        and {route.seed_id for _, route in selected}
        == set(teacher.source_seed_ids)
        and tuple(sorted(terminal.terminal_id for terminal, _ in selected))
        == demand.source_terminal_ids,
        "coupled demand terminal IDs do not bind its teacher source routes",
    )
    relation = resolve_directed_relation(demand.directed_relation_id)
    _require(
        demand.move_id == teacher.move_id
        and teacher.move_id in relation.move_ids
        and tuple(sorted(row.term_key for row in relation.required_terms))
        == tuple(sorted(key for key, _ in teacher.required_term_owners)),
        "coupled teacher move or required owner domain changed",
    )
    source_by_key = {row.term_key: row for row in teacher.source_terms}
    result_by_key = {row.term_key: row for row in teacher.result_terms}
    _require(
        all(source_by_key.get(row.term_key) == row
            for row in relation.required_terms)
        and all(result_by_key.get(row.term_key) == row
                for row in relation.produced_terms),
        "coupled teacher literal local sides differ from its named relation",
    )
    assignment = []
    for key, owner_state_id in teacher.required_term_owners:
        _require(owner_state_id in state_to_terminal,
                 "coupled required owner is outside its source routes")
        terminal = state_to_terminal[owner_state_id]
        column = terminal.seed_term.column
        _require(column in root.root_seed_columns,
                 "coupled source route seed is absent from the raw core")
        slot = root.root_seed_columns.index(column)
        assignment.append((key, (f"seed:{slot}:{column}",)))
    result = tuple(sorted(assignment))
    _require(len({key for key, _ in result}) == len(result)
             and len(_owner_seed_colors(
                 owner for _, owners in result for owner in owners
             )) >= 2,
             "coupled exact owner binding lost its multi-seed occurrence type")
    return result


def apply_coupled_relation(
    root: CoordinateState, demand: CoupledContextDemand,
    terminal_by_id: Mapping[str, ExactTerminalMacro], *,
    maximum_weight: int = 32,
) -> tuple[CoordinateState | None, str]:
    """Construct a teacher source by direct macros and apply its named move."""

    _require(type(demand) is CoupledContextDemand,
             "coupled replay needs a strict context-demand row")
    if root.core_id != demand.core_id:
        return None, "coupled_core_mismatch"
    try:
        expected_owners = coupled_teacher_owner_assignment(root, demand)
    except Plan19ContextError as exc:
        return None, str(exc)
    try:
        macros = tuple(terminal_by_id[row]
                       for row in demand.source_terminal_ids)
    except KeyError:
        return None, "coupled_terminal_absent"
    context, reason = apply_direct_macros(
        root, macros, maximum_weight=maximum_weight,
    )
    if context is None:
        return None, reason
    if len(context.terms) != demand.source_weight:
        return None, "coupled_source_weight_mismatch"
    if _owned_state_digest(context) != demand.source_state_sha256:
        return None, "coupled_source_fixture_digest_mismatch"
    result, reason = apply_named_relation(
        context, demand.directed_relation_id,
        expected_required_owners=dict(expected_owners),
        interaction_kind="coupled", interaction_id=demand.application_id,
        maximum_weight=maximum_weight,
    )
    if result is None:
        return None, reason
    if len(result.terms) != demand.result_weight:
        return None, "coupled_result_weight_mismatch"
    if _owned_state_digest(result) != demand.result_state_sha256:
        return None, "coupled_result_fixture_digest_mismatch"
    return result, "applied"


@lru_cache(maxsize=200_000)
def _transport_witness(witness: TermWitness, element: object) -> TermWitness:
    """Act on literal factors while retaining a canonical overall minus sign."""

    from exact_linalg import Z
    from tensor_scheme import MatrixFormat, RankOneTerm
    from u3_plan14_atoms import ExactPresentationTerm
    from u3_plan17_orbits import transform_exact_term
    from u3_symmetry import U3Symmetry

    _require(type(witness) is TermWitness and type(element) is U3Symmetry,
             "witness transport needs a literal term and U3 symmetry")
    exact = ExactPresentationTerm.from_factors(
        1, witness.column, witness.factors,
    )
    image = transform_exact_term(exact, element)
    signed_factors = (
        tuple(image.presentation_sign * value for value in image.factors[0]),
        image.factors[1], image.factors[2],
    )
    return witness_from_rank_one(
        image.column_index,
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), signed_factors),
    )


def _terminal_signature(
    source: TermWitness, goal_pair: tuple[int, int],
    endpoint: Sequence[TermWitness],
) -> tuple[object, ...]:
    return (
        source.term_key, goal_pair,
        tuple(row.term_key for row in _canonical_witnesses(endpoint)),
    )


@lru_cache(maxsize=1)
def _full_terminal_macro_registry() -> Mapping[str, ExactTerminalMacro]:
    """The frozen 138-terminal atlas, with routes erased after compilation."""

    from u3_plan18_terminals import compile_terminal_atlas
    return {
        row.terminal_id: ExactTerminalMacro.from_terminal(row)
        for row in compile_terminal_atlas().terminals
    }


def _factor_action_signature(witness: TermWitness) -> tuple[object, ...]:
    """Gauge-canonical signed factor signature used by the symmetry action."""

    from u3_plan14_atoms import ExactPresentationTerm
    row = ExactPresentationTerm.from_factors(
        1, witness.column, witness.factors,
    )
    return row.canonical_key


@lru_cache(maxsize=1)
def _full_terminal_signature_registry() -> Mapping[
    tuple[object, ...], ExactTerminalMacro
]:
    rows = {
        _terminal_signature(row.seed_term, row.goal_pair, row.endpoint_terms): row
        for row in _full_terminal_macro_registry().values()
    }
    _require(len(rows) == len(_full_terminal_macro_registry()),
             "full terminal registry signature collision")
    return rows


def _transform_owner(
    owner: str, element: object,
    old_seeds: tuple[int, int, int], new_seeds: tuple[int, int, int],
) -> str:
    fields = owner.split(":")
    _require(len(fields) in {2, 3}, "transport saw a malformed owner label")
    if fields[0] in {"anchor", "fringe"} and len(fields) == 2:
        old_column = int(fields[1])
        return f"{fields[0]}:{element.column_image(old_column)}"
    if fields[0] == "seed" and len(fields) == 3:
        old_slot, old_column = int(fields[1]), int(fields[2])
        _require(0 <= old_slot < 3 and old_seeds[old_slot] == old_column,
                 "transported seed owner disagrees with its old root slot")
        new_column = element.column_image(old_column)
        _require(new_column in new_seeds,
                 "transported seed owner left the new root seed set")
        return f"seed:{new_seeds.index(new_column)}:{new_column}"
    raise Plan19ContextError("transport saw an unknown owner label")


def transport_coordinate_state(
    state: CoordinateState, element: object, *,
    terminal_by_id: Mapping[str, ExactTerminalMacro] | None = None,
    maximum_weight: int = 32,
) -> tuple[CoordinateState | None, str]:
    """Replay one entire certificate under one common ``H_root`` element.

    Terminal and relation IDs are resolved from transformed literal sides;
    they are never assumed invariant.  Seed owner slots are reindexed only
    after the three transformed root columns are sorted.
    """

    from u3_plan17_compose import _catalogs, _make_core
    from u3_plan17_orbits import derive_root_stabilizer, symmetry_id
    from u3_symmetry import U3Symmetry

    _require(type(state) is CoordinateState and type(element) is U3Symmetry,
             "whole-context transport input is malformed")
    if element not in derive_root_stabilizer():
        return None, "action_outside_H_root"
    # Whole-orbit images may use a terminal outside the 99 incident
    # representative macros while remaining inside the already-frozen
    # 138-terminal atlas.  This is registry resolution, not alphabet growth.
    if terminal_by_id is not None and any(
        _full_terminal_macro_registry().get(key) != value
        for key, value in terminal_by_id.items()
    ):
        return None, "terminal_registry_literal_drift"
    terminal_index = _full_terminal_signature_registry()
    new_seeds = tuple(sorted(
        element.column_image(column) for column in state.root_seed_columns
    ))
    molecules, _, _ = _catalogs()
    target_core = _make_core(state.lane, new_seeds, molecules)
    current = reconstruct_coordinate_root(target_core)
    action = element.cell_permutation()
    for old_step in state.steps:
        if old_step.step_kind == "direct_terminal_macro":
            images = []
            for binding in old_step.terminal_bindings:
                source = _transport_witness(binding.source_term, element)
                endpoint = tuple(sorted(
                    (_transport_witness(row, element)
                     for row in binding.endpoint_terms),
                    key=lambda row: row.term_key,
                ))
                goal = tuple(sorted(action[cell]
                                    for cell in binding.goal_pair))
                macro = terminal_index.get(_terminal_signature(
                    source, goal, endpoint,
                ))
                if macro is None:
                    return None, "transported_terminal_outside_registry"
                images.append(macro)
            current, reason = apply_direct_macros(
                current, tuple(images), maximum_weight=maximum_weight,
            )
        else:
            required = tuple(sorted(
                (_transport_witness(row, element)
                 for row in old_step.consumed_terms),
                key=lambda row: row.term_key,
            ))
            produced = tuple(sorted(
                (_transport_witness(row, element)
                 for row in old_step.produced_terms),
                key=lambda row: row.term_key,
            ))
            relation = _relation_by_sides().get((
                tuple(row.term_key for row in required),
                tuple(row.term_key for row in produced),
            ))
            if relation is None:
                return None, "transported_relation_outside_516_registry"
            if (
                tuple(_factor_action_signature(row) for row in required)
                != tuple(_factor_action_signature(row)
                         for row in relation.required_terms)
                or tuple(_factor_action_signature(row) for row in produced)
                != tuple(_factor_action_signature(row)
                         for row in relation.produced_terms)
            ):
                return None, "transported_relation_factor_registry_mismatch"
            kind = (old_step.interaction_kinds[0]
                    if old_step.interaction_kinds else "descendant")
            interaction_id = (old_step.interaction_ids[0]
                              if len(old_step.interaction_ids) == 1 else None)
            current, reason = apply_named_relation(
                current, relation, interaction_kind=kind,
                interaction_id=interaction_id,
                maximum_weight=maximum_weight,
            )
        if current is None:
            return None, reason
    expected = tuple(sorted([
        (
            _transport_witness(row.witness, element).term_key,
            _factor_action_signature(_transport_witness(
                row.witness, element,
            )),
            tuple(sorted(_transform_owner(
                owner, element, state.root_seed_columns, new_seeds,
            ) for owner in row.owners)),
        ) for row in state.terms
    ], key=lambda row: row[0]))
    actual = tuple((
        row.witness.term_key, _factor_action_signature(row.witness), row.owners,
    ) for row in current.terms)
    if actual != expected:
        return None, "whole_certificate_owner_or_factor_transport_mismatch"
    from u3_plan17_orbits import transform_sparse
    if current.boundary_entries != transform_sparse(
        state.boundary_entries, element,
    ):
        return None, "whole_certificate_boundary_transport_mismatch"
    current = replace(
        current,
        demand_ids=tuple(sorted(set(current.demand_ids)
                                | set(state.demand_ids))),
        teacher_ids=tuple(sorted(set(current.teacher_ids)
                                 | set(state.teacher_ids))),
        interaction_kinds=tuple(sorted(set(current.interaction_kinds)
                                       | set(state.interaction_kinds))),
        action_ids=tuple(sorted(set(state.action_ids)
                                | {symmetry_id(element)})),
    )
    return current, "applied"


def merge_equivalent_states(
    left: CoordinateState, right: CoordinateState,
) -> CoordinateState:
    """Merge only reporting annotations of one algebraic future state."""

    _require(type(left) is CoordinateState and type(right) is CoordinateState
             and left.future_key == right.future_key,
             "cannot merge continuation-distinct coordinate states")
    # Keep the shallower/less-peaked replay as the canonical certificate.
    base = min((left, right), key=lambda row: (
        row.relation_depth, row.peak_weight, row.state_id,
    ))
    return replace(
        base,
        demand_ids=tuple(sorted(set(left.demand_ids) | set(right.demand_ids))),
        teacher_ids=tuple(sorted(set(left.teacher_ids)
                                 | set(right.teacher_ids))),
        interaction_kinds=tuple(sorted(set(left.interaction_kinds)
                                       | set(right.interaction_kinds))),
        action_ids=tuple(sorted(set(left.action_ids) | set(right.action_ids))),
    )


def coefficient_discovery(state: CoordinateState) -> object:
    """Adapt exact factors to the unchanged Plan-18 coefficient service."""

    from u3_plan18_coefficients import CoefficientDiscoveryPoint
    _require(type(state) is CoordinateState,
             "coefficient adapter needs a coordinate state")
    return CoefficientDiscoveryPoint(
        state.discovery_id, state.witnesses, state.rooted_context_id,
        state.goal_pairs, state.path_ids,
    )


def replay_cross_contexts(
    foundation: object | None = None, *, maximum_weight: int = 32,
) -> tuple[tuple[CoordinateState, ...], tuple[tuple[str, str], ...]]:
    """Pure producer-free replay of all frozen cross demands."""

    if foundation is None:
        from u3_plan19_demands import compile_context_demands
        foundation = compile_context_demands()
    output = []
    dispositions = []
    roots: dict[str, CoordinateState] = {}
    for demand in getattr(foundation, "cross_demands"):
        if demand.core_id not in roots:
            roots[demand.core_id] = reconstruct_coordinate_root(
                getattr(foundation, "core_by_id")[demand.core_id],
            )
        root = roots[demand.core_id]
        result, reason = apply_cross_demand(
            root, demand, getattr(foundation, "terminal_by_id"),
            maximum_weight=maximum_weight,
        )
        dispositions.append((demand.demand_id, reason))
        if result is not None:
            output.append(result)
    return tuple(output), tuple(dispositions)


def replay_coupled_contexts(
    foundation: object | None = None, *, maximum_weight: int = 32,
) -> tuple[tuple[CoordinateState, ...], tuple[tuple[str, str], ...]]:
    """Pure producer-free replay of all frozen coupled teacher placements."""

    if foundation is None:
        from u3_plan19_demands import compile_context_demands
        foundation = compile_context_demands()
    output = []
    dispositions = []
    roots: dict[str, CoordinateState] = {}
    for demand in getattr(foundation, "coupled_demands"):
        if demand.core_id not in roots:
            roots[demand.core_id] = reconstruct_coordinate_root(
                getattr(foundation, "core_by_id")[demand.core_id],
            )
        root = roots[demand.core_id]
        result, reason = apply_coupled_relation(
            root, demand, getattr(foundation, "terminal_by_id"),
            maximum_weight=maximum_weight,
        )
        dispositions.append((demand.placement_id, reason))
        if result is not None:
            output.append(result)
    return tuple(output), tuple(dispositions)


@dataclass(frozen=True, slots=True)
class ContextCampaign:
    """Complete representative/raw entrance foundation for the search shell."""

    cross_states: tuple[CoordinateState, ...]
    cross_images: tuple[CoordinateState, ...]
    coupled_states: tuple[CoordinateState, ...]
    coupled_representatives: tuple[CoordinateState, ...]
    coupled_saturation_images: tuple[CoordinateState, ...]
    raw_entrances: tuple[CoordinateState, ...]
    cross_dispositions: tuple[tuple[str, str], ...]
    coupled_dispositions: tuple[tuple[str, str], ...]
    transport_dispositions: tuple[tuple[str, str, str], ...]
    campaign_sha256: str

    def __post_init__(self) -> None:
        coupled_labels = {
            (row.core_id, row.future_id): row.teacher_ids
            for row in self.coupled_states
        }
        saturation_labels = {
            (row.core_id, row.future_id): row.teacher_ids
            for row in self.coupled_saturation_images
        }
        cross_futures = {row.future_id for row in self.cross_images}
        coupled_futures = {row.future_id for row in self.coupled_states}
        entrance_futures = {row.future_id for row in self.raw_entrances}
        _require(
            len(self.cross_states) == 368
            and len(self.coupled_states) == 288
            and all(type(row) is CoordinateState
                    for rows in (
                        self.cross_states, self.cross_images,
                        self.coupled_states, self.coupled_representatives,
                        self.coupled_saturation_images, self.raw_entrances,
                    ) for row in rows)
            and len({row.future_id for row in self.raw_entrances})
            == len(self.raw_entrances)
            and len(coupled_labels) == len(self.coupled_states)
            and saturation_labels == coupled_labels
            and coupled_futures <= cross_futures
            and entrance_futures == cross_futures | coupled_futures
            and all(reason == "applied"
                    for _, reason in self.cross_dispositions
                    + self.coupled_dispositions)
            and all(reason == "applied"
                    for _, _, reason in self.transport_dispositions)
            and _valid_id(self.campaign_sha256),
            "context campaign is incomplete or malformed",
        )
        _require(self.campaign_sha256 == stable_digest(
            self._digest_payload()
        ), "context campaign digest is stale")

    def _digest_payload(self) -> dict[str, object]:
        return _context_campaign_payload(
            self.cross_states, self.cross_images, self.coupled_states,
            self.coupled_representatives, self.coupled_saturation_images,
            self.raw_entrances, self.cross_dispositions,
            self.coupled_dispositions, self.transport_dispositions,
        )

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan19_context_campaign",
            "cross_state_count": len(self.cross_states),
            "cross_image_count": len(self.cross_images),
            "cross_raw_future_count": len({row.future_id
                                           for row in self.cross_images}),
            "coupled_state_count": len(self.coupled_states),
            "coupled_representative_count": len(self.coupled_representatives),
            "coupled_saturation_image_count": len(
                self.coupled_saturation_images
            ),
            "coupled_saturation_raw_future_count": len({
                row.future_id for row in self.coupled_saturation_images
            }),
            "raw_entrance_count": len(self.raw_entrances),
            "cross_disposition_histogram": _disposition_histogram(
                self.cross_dispositions,
            ),
            "coupled_disposition_histogram": _disposition_histogram(
                self.coupled_dispositions,
            ),
            "transport_disposition_histogram": _disposition_histogram(
                tuple((left + right, reason)
                      for left, right, reason in self.transport_dispositions),
            ),
            "campaign_sha256": self.campaign_sha256,
        }


def _disposition_histogram(
    rows: Sequence[tuple[str, str]],
) -> dict[str, int]:
    output: dict[str, int] = {}
    for _, reason in rows:
        output[reason] = output.get(reason, 0) + 1
    return dict(sorted(output.items()))


def _context_campaign_payload(
    cross_states: Sequence[CoordinateState],
    cross_images: Sequence[CoordinateState],
    coupled_states: Sequence[CoordinateState],
    coupled_representatives: Sequence[CoordinateState],
    coupled_saturation: Sequence[CoordinateState],
    raw_entrances: Sequence[CoordinateState],
    cross_dispositions: Sequence[tuple[str, str]],
    coupled_dispositions: Sequence[tuple[str, str]],
    transport_dispositions: Sequence[tuple[str, str, str]],
) -> dict[str, object]:
    return {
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
                               for row in coupled_saturation],
        "raw_entrances": [row.future_id for row in raw_entrances],
        "cross_dispositions": [list(row) for row in cross_dispositions],
        "coupled_dispositions": [list(row) for row in coupled_dispositions],
        "transport_dispositions": [list(row)
                                   for row in transport_dispositions],
    }


@lru_cache(maxsize=1)
def compile_context_campaign() -> ContextCampaign:
    """Replay all mandated contexts and their complete raw orbit accounting."""

    from u3_plan17_orbits import derive_root_stabilizer, symmetry_id
    from u3_plan19_demands import compile_context_demands

    foundation = compile_context_demands()
    cross_states, cross_dispositions = replay_cross_contexts(foundation)
    coupled_states, coupled_dispositions = replay_coupled_contexts(foundation)

    cross_images = []
    transport_dispositions = []
    for state in cross_states:
        for element in derive_root_stabilizer():
            image, reason = transport_coordinate_state(
                state, element,
                terminal_by_id=foundation.terminal_by_id,
            )
            transport_dispositions.append((
                state.demand_ids[0], symmetry_id(element), reason,
            ))
            _require(image is not None and reason == "applied",
                     "cross whole-context image did not replay")
            cross_images.append(image)

    # The group acts on the complete teacher certificate, so its application
    # label need not remain fixed.  Resolve each exact image by its raw core
    # and algebraic future against the 288-row teacher registry, then inherit
    # the target teacher label.  This is the coupled analogue of resolving a
    # transformed relation inside the 516-row registry.
    expected_by_future = {
        (row.core_id, row.future_id): row for row in coupled_states
    }
    _require(len(expected_by_future) == len(coupled_states),
             "coupled raw future registry is not injective")
    unseen = set(expected_by_future)
    coupled_representative_rows = []
    saturated_by_key: dict[tuple[str, str, str], CoordinateState] = {}
    for source_key in sorted(expected_by_future):
        if source_key not in unseen:
            continue
        state = expected_by_future[source_key]
        coupled_representative_rows.append(state)
        orbit_keys = set()
        for element in derive_root_stabilizer():
            image, reason = transport_coordinate_state(
                state, element,
                terminal_by_id=foundation.terminal_by_id,
            )
            transport_dispositions.append((
                state.teacher_ids[0], symmetry_id(element), reason,
            ))
            _require(image is not None and reason == "applied",
                     "coupled whole-context image did not replay")
            target_key = (image.core_id, image.future_id)
            _require(target_key in expected_by_future,
                     "coupled whole-context image left the 288-row registry")
            target = expected_by_future[target_key]
            image = replace(image, teacher_ids=target.teacher_ids)
            orbit_keys.add(target_key)
            key = (target.teacher_ids[0], image.core_id, image.future_id)
            if key in saturated_by_key:
                saturated_by_key[key] = merge_equivalent_states(
                    saturated_by_key[key], image,
                )
            else:
                saturated_by_key[key] = image
        _require(source_key == min(orbit_keys)
                 and orbit_keys <= unseen,
                 "coupled raw action or representative order is malformed")
        unseen -= orbit_keys
    _require(not unseen, "coupled raw action omitted a teacher future")
    coupled_representatives = tuple(coupled_representative_rows)
    coupled_saturation = tuple(saturated_by_key[key]
                               for key in sorted(saturated_by_key))
    expected_coupled = {
        (row.teacher_ids[0], row.core_id, row.future_id)
        for row in coupled_states
    }
    _require(set(saturated_by_key) == expected_coupled,
             "coupled representative saturation did not reproduce 288 raw rows")

    raw_by_future: dict[str, CoordinateState] = {}
    for state in (*cross_images, *coupled_states):
        if state.future_id in raw_by_future:
            raw_by_future[state.future_id] = merge_equivalent_states(
                raw_by_future[state.future_id], state,
            )
        else:
            raw_by_future[state.future_id] = state
    raw_entrances = tuple(raw_by_future[key] for key in sorted(raw_by_future))
    values = (
        tuple(cross_states), tuple(cross_images), tuple(coupled_states),
        coupled_representatives, coupled_saturation, raw_entrances,
        cross_dispositions, coupled_dispositions,
        tuple(transport_dispositions),
    )
    return ContextCampaign(
        *values,
        stable_digest(_context_campaign_payload(*values)),
    )


__all__ = [
    "CompactDefectProjection", "ContextCampaign", "CoordinateState",
    "DirectMacroBinding",
    "ExactContextStep", "Plan19ContextError", "apply_coupled_relation",
    "apply_cross_demand", "apply_direct_macros", "apply_named_relation",
    "coefficient_discovery", "compact_defect_projection",
    "compile_context_campaign",
    "coupled_teacher_owner_assignment",
    "full_defect_profile", "merge_equivalent_states",
    "reconstruct_coordinate_root", "replay_coupled_contexts",
    "replay_cross_contexts", "resolve_directed_relation",
    "sequential_macro_regression", "transport_coordinate_state",
]
