#!/usr/bin/env python3
"""Owner-safe coordinate application for closed Plan-21 candidates.

Abstract presentations enter this module only after their complete external
boundary is zero.  Application then delegates exact cancellation, anchor
protection, collision checks, and all 729 defect cells to Plan 20's literal
effect service, while adding the protected-owner ledger needed at the named
repair port.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from typing import Iterable, Sequence

from exact_linalg import Z
from plan14_records import SparseEntries
from plan17_records import TermKey, TermWitness, term_sum
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_plan18_cover import TaggedTerm, witness_from_rank_one
from u3_plan20_ports import (
    ExactEffectRow, LiteralOperation, LiteralPostState, StateView,
    _post_view, _state_view, apply_literal_operation,
)

from u3_plan21_grammar import (
    NamedBindings, WitnessClass, ZeroClosureAtlas, ZeroClosureTier,
    ZeroOperation, compile_named_bindings, compile_zero_closures,
    witness_class,
)


class Plan21ContextError(ValueError):
    """A candidate or protected coordinate application is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan21ContextError(message)


def _term_data(value: TermKey) -> list[object]:
    return [value[0], [list(row) for row in value[1]]]


def _canonical_witnesses(
    values: Iterable[TermWitness], *, allow_empty: bool = False,
) -> tuple[TermWitness, ...]:
    rows = tuple(sorted(values, key=lambda row: (
        row.term_key, witness_class(row).canonical_factors,
    )))
    _require((allow_empty or bool(rows))
             and all(type(row) is TermWitness for row in rows),
             "candidate endpoint lacks a literal TermWitness")
    return rows


def _as_witness(value: object) -> TermWitness:
    """Adapt a strict Plan-21 WitnessOperand without accepting a bare key."""

    if type(value) is TermWitness:
        return value
    key = getattr(value, "term_key", None)
    factors = getattr(value, "factors", None)
    _require(
        type(key) is tuple and len(key) == 2
        and type(factors) is tuple and len(factors) == 3,
        "candidate endpoint has a TermKey but no resolvable factor witness",
    )
    witness = witness_from_rank_one(
        int(key[0]),
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), factors),
    )
    _require(witness.term_key == key,
             "candidate operand factors disagree with their TermKey")
    return witness


@dataclass(frozen=True, slots=True)
class ProtectedOccurrence:
    witness: TermWitness
    owners: tuple[str, ...]
    origin: str
    protected_cells: tuple[int, ...]

    @property
    def term_key(self) -> TermKey:
        return self.witness.term_key

    def to_data(self) -> dict[str, object]:
        return {
            "witness": self.witness.to_data(),
            "owners": list(self.owners),
            "origin": self.origin,
            "protected_cells": list(self.protected_cells),
        }


@dataclass(frozen=True, slots=True)
class ProtectedCellRow:
    cell: int
    source_incidence: int
    occurrences: tuple[ProtectedOccurrence, ...]

    def to_data(self) -> dict[str, object]:
        return {
            "cell": self.cell,
            "source_incidence": self.source_incidence,
            "occurrences": [row.to_data() for row in self.occurrences],
        }


@dataclass(frozen=True, slots=True)
class ProtectedOwnerLedger:
    source_future_id: str
    protected_cells: tuple[int, ...]
    target_shadow_cells: tuple[int, ...]
    occurrences: tuple[ProtectedOccurrence, ...]
    cells: tuple[ProtectedCellRow, ...]
    m_occurrence: ProtectedOccurrence
    source_incidence: tuple[int, ...]

    def to_data(self, *, include_trace: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "schema": "plan21_protected_owner_ledger_v1",
            "source_future_id": self.source_future_id,
            "protected_cells": list(self.protected_cells),
            "target_shadow_cells": list(self.target_shadow_cells),
            "occurrence_count": len(self.occurrences),
            "occurrences": [row.to_data() for row in self.occurrences],
            "cells": [row.to_data() for row in self.cells],
            "m_occurrence": self.m_occurrence.to_data(),
        }
        if include_trace:
            data["source_incidence"] = list(self.source_incidence)
        data["ledger_sha256"] = stable_digest(data)
        return data


@lru_cache(maxsize=1)
def compile_protected_owner_ledger() -> ProtectedOwnerLedger:
    """Bind every old-V incidence to literal source occurrences and owners."""

    from plan21_fixture_data import TARGET_SHADOW_CELLS

    bindings = compile_named_bindings()
    view = _state_view(bindings.source_state)
    protected = tuple(view.profile.v_cells)
    records = compile_columns()
    rows = []
    for tagged in view.terms:
        hits = tuple(sorted(set(records[tagged.witness.column].box_cells)
                            & set(protected)))
        if hits:
            rows.append(ProtectedOccurrence(
                tagged.witness, tagged.owners, tagged.origin, hits,
            ))
    occurrences = tuple(sorted(rows, key=lambda row: row.term_key))
    cells = tuple(ProtectedCellRow(
        cell, view.profile.incidence_multiplicities[cell],
        tuple(row for row in occurrences if cell in row.protected_cells),
    ) for cell in protected)
    m_occurrence = next(row for row in occurrences
                        if row.witness == bindings.m)
    _require(
        protected == tuple(getattr(bindings.source_state, "defect").v_cells)
        and set(TARGET_SHADOW_CELLS) <= set(protected)
        and m_occurrence.owners == ("seed:0:61933",)
        and all(row.occurrences for row in cells),
        "old-V protected-owner reconstruction is incomplete",
    )
    return ProtectedOwnerLedger(
        view.source_future_id, protected, TARGET_SHADOW_CELLS,
        occurrences, cells, m_occurrence,
        view.profile.incidence_multiplicities,
    )


@dataclass(frozen=True, slots=True)
class ClosedCandidate:
    candidate_id: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    boundary_entries: SparseEntries
    provenance_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        _require(
            type(self.candidate_id) is str and self.candidate_id
            and self.required_terms and self.produced_terms
            and self.boundary_entries == ()
            and term_sum(self.required_terms) == term_sum(self.produced_terms)
            and self.provenance_ids
            == tuple(sorted(set(self.provenance_ids))),
            "coordinate candidate is not a closed literal equality",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "candidate_id": self.candidate_id,
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "boundary_entries": [],
            "provenance_ids": list(self.provenance_ids),
        }


def closed_candidate_from_operation(value: object) -> ClosedCandidate:
    """Adapt a full-witness zero-boundary operation without losing factors."""

    boundary = tuple(getattr(value, "boundary_entries", ()))
    _require(not boundary, "raw open presentation is not a coordinate equality")
    raw_required = getattr(value, "required_operands", None)
    raw_produced = getattr(value, "produced_operands", None)
    if raw_required is None:
        raw_required = getattr(value, "required_terms")
    if raw_produced is None:
        raw_produced = getattr(value, "produced_terms")
    required = _canonical_witnesses(_as_witness(row)
                                    for row in tuple(raw_required))
    produced = _canonical_witnesses(_as_witness(row)
                                    for row in tuple(raw_produced))
    identifier = getattr(value, "operation_id", None)
    if identifier is None:
        identifier = getattr(value, "production_id", None)
    if identifier is None:
        identifier = getattr(value, "normal_form_id", None)
    payload = {
        "schema": "plan21_closed_candidate_adapter_v1",
        "source_id": identifier,
        "required": [row.to_data() for row in required],
        "produced": [row.to_data() for row in produced],
    }
    candidate_id = (str(identifier) if type(identifier) is str and identifier
                    else stable_digest(payload))
    provenance_values = tuple(getattr(value, "provenance_ids", ()))
    provenance_values += tuple(
        f"leaf:{row}:{sign}"
        for row, sign in tuple(getattr(value, "leaf_orientations", ()))
    )
    provenance_values += tuple(
        f"zero:{row}" for row in tuple(getattr(value, "zero_step_ids", ()))
    )
    provenance = tuple(sorted(set(provenance_values + (candidate_id,))))
    return ClosedCandidate(candidate_id, required, produced, (), provenance)


def _candidate_operation(
    candidate: ClosedCandidate, view: StateView,
) -> tuple[LiteralOperation | None, str]:
    """Resolve required gauges to live occurrences before Plan-20 replay."""

    live_by_key = {row.term_key: row for row in view.terms}
    required = []
    for witness in candidate.required_terms:
        live = live_by_key.get(witness.term_key)
        if live is not None:
            if witness_class(live.witness) != witness_class(witness):
                return None, "required_exact_source_signing_mismatch"
            required.append(live.witness)
        else:
            required.append(witness)
    required_tuple = _canonical_witnesses(required)
    produced_tuple = _canonical_witnesses(candidate.produced_terms)
    if (len({row.term_key for row in required_tuple}) != len(required_tuple)
            or len({row.column for row in required_tuple}) != len(required_tuple)):
        return None, "repeated_required_endpoint_not_coordinate_applicable"
    if (len({row.term_key for row in produced_tuple}) != len(produced_tuple)
            or len({row.column for row in produced_tuple}) != len(produced_tuple)):
        return None, "repeated_produced_endpoint_collision"
    operation_payload = {
        "schema": "plan21_atomic_closed_operation_v1",
        "candidate": candidate.candidate_id,
        "required": [row.to_data() for row in required_tuple],
        "produced": [row.to_data() for row in produced_tuple],
    }
    operation_id = stable_digest(operation_payload)
    family_id = stable_digest({
        "schema": "plan21_closed_candidate_family_v1",
        "required_classes": [witness_class(row).to_data()
                             for row in required_tuple],
        "produced_classes": [witness_class(row).to_data()
                             for row in produced_tuple],
    })
    try:
        operation = LiteralOperation(
            operation_id, "tier1_producer_transport_composite", family_id,
            required_tuple, produced_tuple,
            "plan21_closed_external_equality", None, candidate,
        )
    except ValueError as exc:
        return None, str(exc)
    return operation, "resolved"


@dataclass(frozen=True, slots=True)
class ProtectedDisposition:
    consumed: tuple[ProtectedOccurrence, ...]
    restored_same_owner: tuple[ProtectedOccurrence, ...]
    lost: tuple[ProtectedOccurrence, ...]
    owner_transfers: tuple[tuple[TermKey, tuple[str, ...]], ...]
    incidence_before: tuple[int, ...]
    incidence_delta: tuple[int, ...]
    incidence_after: tuple[int, ...]
    protected_cell_rows: tuple[tuple[int, int, int, int], ...]

    @property
    def m_lost(self) -> bool:
        return any(row.witness.column == 61_933 for row in self.lost)

    def to_data(self, *, include_trace: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "consumed": [row.to_data() for row in self.consumed],
            "restored_same_owner": [row.to_data()
                                    for row in self.restored_same_owner],
            "lost": [row.to_data() for row in self.lost],
            "owner_transfers": [
                [_term_data(key), list(owners)]
                for key, owners in self.owner_transfers
            ],
            "protected_cell_rows": [list(row)
                                    for row in self.protected_cell_rows],
            "m_lost": self.m_lost,
        }
        if include_trace:
            data.update({
                "incidence_before": list(self.incidence_before),
                "incidence_delta": list(self.incidence_delta),
                "incidence_after": list(self.incidence_after),
            })
        return data


def _protected_disposition(
    ledger: ProtectedOwnerLedger, consumed_keys: Sequence[TermKey],
    poststate: LiteralPostState, incidence_before: Sequence[int],
) -> ProtectedDisposition:
    consumed_set = set(consumed_keys)
    consumed = tuple(row for row in ledger.occurrences
                     if row.term_key in consumed_set)
    post = {row.term_key: row for row in poststate.terms}
    restored = tuple(row for row in consumed
                     if row.term_key in post
                     and post[row.term_key].witness == row.witness
                     and post[row.term_key].owners == row.owners)
    lost = tuple(row for row in consumed if row not in set(restored))
    source_keys = {row.term_key for row in ledger.occurrences}
    consumed_owners = {owner for row in consumed for owner in row.owners}
    transfers = tuple(sorted(
        (row.term_key, row.owners) for row in poststate.terms
        if row.term_key not in source_keys
        and bool(set(row.owners) & consumed_owners)
    ))
    before = tuple(incidence_before)
    after = poststate.profile.incidence_multiplicities
    delta = tuple(new - old for old, new in zip(before, after))
    rows = tuple(
        (cell, before[cell], delta[cell], after[cell])
        for cell in ledger.protected_cells
    )
    _require(
        len(before) == len(delta) == len(after) == 729
        and tuple(old + change for old, change in zip(before, delta)) == after,
        "protected incidence before/delta/after does not replay",
    )
    return ProtectedDisposition(
        consumed, restored, lost, transfers, before, delta, after, rows,
    )


@dataclass(frozen=True, slots=True)
class CandidateApplication:
    candidate_id: str
    reason: str
    candidate: ClosedCandidate | None = field(compare=False, repr=False)
    effect: ExactEffectRow | None = field(compare=False, repr=False)
    protected: ProtectedDisposition | None = field(compare=False, repr=False)

    @property
    def applied(self) -> bool:
        return self.effect is not None and self.reason == "applied"

    def to_data(
        self, *, include_terms: bool = True, include_trace: bool = False,
    ) -> dict[str, object]:
        effect_data = (None if self.effect is None else
                       self.effect.to_data(include_terms=include_terms))
        if effect_data is not None and include_trace:
            effect_data.update({
                "cell_trace": self.effect.cell_trace.to_data(
                    include_entries=True,
                ),
                "source_profile": self.effect.source_profile.to_data(
                    include_trace=True,
                ),
                "result_profile": self.effect.poststate.profile.to_data(
                    include_trace=True,
                ),
            })
        return {
            "candidate_id": self.candidate_id,
            "reason": self.reason,
            "applied": self.applied,
            "candidate": (None if self.candidate is None
                          else self.candidate.to_data()),
            "effect": effect_data,
            "protected": (None if self.protected is None else
                          self.protected.to_data(include_trace=include_trace)),
        }


def apply_closed_candidate(
    candidate: ClosedCandidate | object, state: object | StateView | None = None,
    *, maximum_weight: int = 32,
) -> CandidateApplication:
    """Apply one zero-boundary equality atomically in an exact coordinate state."""

    candidate_id = str(
        getattr(candidate, "candidate_id",
                getattr(candidate, "operation_id",
                        getattr(candidate, "production_id",
                                getattr(candidate, "normal_form_id",
                                        "unresolved"))))
    )
    if tuple(getattr(candidate, "boundary_entries", ())):
        return CandidateApplication(
            candidate_id, "raw_open_boundary_rejected", None, None, None,
        )
    try:
        closed = (candidate if type(candidate) is ClosedCandidate
                  else closed_candidate_from_operation(candidate))
    except (AttributeError, TypeError, ValueError) as exc:
        return CandidateApplication(
            candidate_id, f"candidate_rejected:{exc}", None, None, None,
        )
    bindings = compile_named_bindings()
    supplied_state = bindings.source_state if state is None else state
    try:
        view = (supplied_state if type(supplied_state) is StateView
                else _state_view(supplied_state))
    except ValueError as exc:
        return CandidateApplication(
            closed.candidate_id, f"state_rejected:{exc}", closed, None, None,
        )
    operation, reason = _candidate_operation(closed, view)
    if operation is None:
        return CandidateApplication(
            closed.candidate_id, reason, closed, None, None,
        )
    effect, reason = apply_literal_operation(
        view, operation, maximum_weight=maximum_weight,
    )
    if effect is None:
        return CandidateApplication(
            closed.candidate_id, reason, closed, None, None,
        )
    ledger = compile_protected_owner_ledger()
    protected = (_protected_disposition(
        ledger, effect.consumed_terms, effect.poststate,
        view.profile.incidence_multiplicities,
    ) if view.source_future_id == ledger.source_future_id else None)
    return CandidateApplication(
        closed.candidate_id, "applied", closed, effect, protected,
    )


@dataclass(frozen=True, slots=True)
class SequentialApplication:
    candidate_id: str
    reason: str
    constructor: CandidateApplication
    repair_effect: ExactEffectRow | None = field(compare=False, repr=False)
    final_protected: ProtectedDisposition | None = field(compare=False, repr=False)

    @property
    def applied(self) -> bool:
        return self.reason == "applied" and self.repair_effect is not None

    @property
    def repaired_old_v_cells(self) -> tuple[int, ...]:
        """Old source defects removed by the complete two-step replay."""

        if (not self.applied or self.constructor.effect is None
                or self.repair_effect is None):
            return ()
        return tuple(sorted(
            set(self.constructor.effect.source_v_cells)
            - set(self.repair_effect.result_v_cells)
        ))

    @property
    def damaged_v_cells(self) -> tuple[int, ...]:
        """Final defects that were not present before the constructor."""

        if (not self.applied or self.constructor.effect is None
                or self.repair_effect is None):
            return ()
        return tuple(sorted(
            set(self.repair_effect.result_v_cells)
            - set(self.constructor.effect.source_v_cells)
        ))

    @property
    def strict_old_v_repair(self) -> bool:
        return (
            bool(self.repaired_old_v_cells)
            and self.final_protected is not None
            and not self.final_protected.m_lost
        )

    @property
    def protected_owner_context_preserved(self) -> bool:
        return (
            self.final_protected is not None
            and not self.final_protected.m_lost
        )

    @property
    def result_weight(self) -> int | None:
        return (None if self.repair_effect is None
                else self.repair_effect.result_weight)

    @property
    def peak_weight(self) -> int | None:
        if self.constructor.effect is None or self.repair_effect is None:
            return None
        return max(
            self.constructor.effect.peak_weight,
            self.repair_effect.peak_weight,
        )

    @property
    def closed_target(self) -> bool:
        """Replay all 729 Brent equations for a boundary-free final state."""

        if not self.applied or self.repair_effect is None:
            return False
        post = self.repair_effect.poststate
        profile = post.profile
        if (post.boundary_entries or profile.v_cells or profile.u_c_cells
                or profile.u0_cells or profile.u1_cells):
            return False
        from brent import check_brent, matrix_multiplication_target
        from tensor_scheme import Decomposition

        matrix_format = MatrixFormat(3, 3, 3)
        space = matrix_format.tensor_space(Z)
        decomposition = Decomposition(space, tuple(
            RankOneTerm(space, row.witness.factors) for row in post.terms
        ))
        return (
            decomposition.is_nonzero_presentation
            and check_brent(
                decomposition,
                matrix_multiplication_target(matrix_format, Z),
            ).valid
        )

    def to_data(self, *, include_trace: bool = False) -> dict[str, object]:
        repair_data = (None if self.repair_effect is None else
                       self.repair_effect.to_data(include_terms=True))
        closed_target = self.closed_target
        if repair_data is not None and include_trace:
            repair_data.update({
                "cell_trace": self.repair_effect.cell_trace.to_data(
                    include_entries=True,
                ),
                "source_profile": self.repair_effect.source_profile.to_data(
                    include_trace=True,
                ),
                "result_profile": self.repair_effect.poststate.profile.to_data(
                    include_trace=True,
                ),
            })
        return {
            "candidate_id": self.candidate_id,
            "reason": self.reason,
            "applied": self.applied,
            "strict_old_V_repair": self.strict_old_v_repair,
            "protected_owner_context_preserved": (
                self.protected_owner_context_preserved
            ),
            "repaired_old_V": list(self.repaired_old_v_cells),
            "damaged_V": list(self.damaged_v_cells),
            "result_weight": self.result_weight,
            "peak_weight": self.peak_weight,
            "closed_target": closed_target,
            "brent_equations_verified": closed_target,
            "constructor": self.constructor.to_data(
                include_terms=True, include_trace=include_trace,
            ),
            "repair_effect": repair_data,
            "final_protected": (None if self.final_protected is None else
                                self.final_protected.to_data(
                                    include_trace=include_trace,
                                )),
        }


def apply_constructor_then_repair(
    candidate: ClosedCandidate | object, *, maximum_weight: int = 32,
) -> SequentialApplication:
    """Replay a closed constructor and then the named repair direction."""

    constructor = apply_closed_candidate(
        candidate, maximum_weight=maximum_weight,
    )
    if not constructor.applied:
        return SequentialApplication(
            constructor.candidate_id,
            f"constructor_not_applied:{constructor.reason}",
            constructor, None, None,
        )
    assert constructor.effect is not None
    bindings = compile_named_bindings()
    post_by_key = {row.term_key: row
                   for row in constructor.effect.poststate.terms}
    live_T = post_by_key.get(bindings.T.term_key)
    if (live_T is None
            or witness_class(live_T.witness) != witness_class(bindings.T)):
        return SequentialApplication(
            constructor.candidate_id, "constructed_T_did_not_survive",
            constructor, None, None,
        )
    source_view = _state_view(bindings.source_state)
    intermediate = _post_view(source_view, constructor.effect.poststate)
    registered = bindings.repair_direction
    # The intermediate is a generic exact poststate rather than a Plan-19
    # route object.  Clone the same registered equality as a generic closed
    # operation so Plan 20 runs its coefficient/collision/anchor checks
    # without asking Plan 19 to reconstruct a route that never existed.
    repair = LiteralOperation(
        stable_digest({
            "schema": "plan21_generic_named_repair_v1",
            "registered_direction": registered.operation_id,
        }),
        "tier1_producer_transport_composite", registered.family_id,
        registered.required_terms, registered.produced_terms,
        "plan21_exact_clone_of_registered_repair", None, registered,
    )
    repair_effect, reason = apply_literal_operation(
        intermediate, repair, maximum_weight=maximum_weight,
    )
    if repair_effect is None:
        return SequentialApplication(
            constructor.candidate_id, f"repair_not_applied:{reason}",
            constructor, None, None,
        )
    ledger = compile_protected_owner_ledger()
    consumed = constructor.effect.consumed_terms + repair_effect.consumed_terms
    final_protected = _protected_disposition(
        ledger, consumed, repair_effect.poststate,
        source_view.profile.incidence_multiplicities,
    )
    return SequentialApplication(
        constructor.candidate_id, "applied", constructor,
        repair_effect, final_protected,
    )


@dataclass(frozen=True, slots=True)
class SourceReadyReplay:
    z1: tuple[CandidateApplication, ...]
    z2_learned: tuple[CandidateApplication, ...]

    def to_data(self, *, include_trace: bool = False) -> dict[str, object]:
        return {
            "schema": "plan21_source_ready_zero_replay_v1",
            "z1_count": len(self.z1),
            "z1_applied_count": sum(row.applied for row in self.z1),
            "z2_learned_count": len(self.z2_learned),
            "z2_learned_applied_count": sum(row.applied
                                            for row in self.z2_learned),
            "z1": [row.to_data(include_trace=include_trace) for row in self.z1],
            "z2_learned": [row.to_data(include_trace=include_trace)
                            for row in self.z2_learned],
        }


@lru_cache(maxsize=1)
def replay_source_ready_zero_relations() -> SourceReadyReplay:
    """Directly test every operation ready at rank zero in Z1 and new Z2."""

    closures = compile_zero_closures()
    roots = set(closures.z2.source_terms)
    z2_ready = tuple(row for row in closures.z2.new_operations
                     if set(row.required_term_keys) <= roots)
    result = SourceReadyReplay(
        tuple(apply_closed_candidate(row)
              for row in closures.z1.source_ready_operations),
        tuple(apply_closed_candidate(row) for row in z2_ready),
    )
    applied = tuple(row for row in result.z1 if row.applied)
    blocked = tuple(row for row in result.z1 if not row.applied)
    _require(
        len(result.z1) == 5 and len(applied) == 4 and len(blocked) == 1
        and not result.z2_learned
        and tuple(sorted(
            (row.effect.source_weight, row.effect.result_weight,
             row.effect.peak_weight)
            for row in applied if row.effect is not None
        )) == ((25, 24, 28), (25, 26, 28), (25, 26, 28), (25, 26, 28))
        and all(row.effect is not None
                and not row.effect.repaired_v_cells
                and not row.effect.damaged_v_cells
                and not row.effect.canceled_pairs for row in applied)
        and blocked[0].reason == "remaining support column is repeated",
        "source-ready Z1 coordinate replay changed",
    )
    return result


__all__ = [
    "CandidateApplication", "ClosedCandidate", "Plan21ContextError",
    "ProtectedCellRow", "ProtectedDisposition", "ProtectedOccurrence",
    "ProtectedOwnerLedger", "SequentialApplication", "SourceReadyReplay",
    "apply_closed_candidate", "apply_constructor_then_repair",
    "closed_candidate_from_operation", "compile_protected_owner_ledger",
    "replay_source_ready_zero_relations",
]
