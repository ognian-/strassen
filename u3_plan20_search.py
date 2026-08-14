#!/usr/bin/env python3
"""Plan-20 critical pairs and one-family localized microclosure.

The live campaign normally reaches this module through :func:`compile_microclosure`.
That entry point has an important, deliberately boring branch: when the complete
effect atlas contains no eligible family it emits a typed, digest-bound no-family
result and does *not* manufacture a search alphabet.  The reusable finite kernel
below is nevertheless complete, so a later atlas (and the focused synthetic
tests) can exercise the selected-family branch without changing its semantics.

The kernel is a level-synchronous transaction log.  A selected operation may be
used exactly once.  Afterwards no more than two frozen closers are scheduled,
and only when their literal sources consume a selected product, discharge a
named obligation, or belong to the declared economy critical pair.  Algebraic
future equality never erases family-use, obligation, or causal eligibility
colour.  Cursors are inclusive: the named proposal has not contributed an
attempt, outcome, or retained state.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
from typing import Callable, Iterable, Mapping, Sequence

from plan17_records import TermKey
from plan20_records import (
    CriticalPairRow, InclusiveMicroclosureCursor, MAX_ATTEMPTS, MAX_STATES,
    MAX_WEIGHT, RetainedMicroclosureRow,
)
from u3_branch import stable_digest


MAX_CLOSERS = 2
MAX_FAMILY_USES = 1


class Plan20SearchError(ValueError):
    """A selected family, exact application, schedule, or cursor is unsound."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan20SearchError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _canonical_ids(values: Iterable[str]) -> tuple[str, ...]:
    rows = tuple(sorted(set(values)))
    _require(all(_valid_id(row) for row in rows), "identity set is malformed")
    return rows


def _term_data(value: TermKey) -> list[object]:
    return [value[0], [list(row) for row in value[1]]]


def _canonical_terms(values: Iterable[TermKey]) -> tuple[TermKey, ...]:
    rows = tuple(sorted(set(values)))
    _require(
        all(type(row) is tuple and len(row) == 2 and type(row[0]) is int
            and type(row[1]) is tuple for row in rows),
        "operation has a malformed exact TermKey",
    )
    return rows


def _term_id(value: TermKey) -> str:
    return stable_digest({"schema": "plan20_term_resource_v1",
                          "term": _term_data(value)})


@dataclass(frozen=True, slots=True)
class ExactSearchSnapshot:
    """The exact fields the scheduler is allowed to inspect and bind."""

    algebraic_future_id: str
    certificate_state_id: str
    term_owners: tuple[tuple[TermKey, tuple[str, ...]], ...]
    boundary_entries: tuple[tuple[int, int], ...]
    anchor_sha256: str
    v_cells: tuple[int, ...]
    u0_cells: tuple[int, ...]
    u1_cells: tuple[int, ...]
    flexible_sha256: str
    nonlinear_sha256: str
    peak_weight: int
    target_kind: str = "M3_plus_BC"

    def __post_init__(self) -> None:
        keys = tuple(row[0] for row in self.term_owners)
        _require(
            _valid_id(self.algebraic_future_id)
            and _valid_id(self.certificate_state_id)
            and self.term_owners
            and keys == tuple(sorted(set(keys)))
            and all(owners == tuple(sorted(set(owners))) and owners
                    and all(type(owner) is str and owner for owner in owners)
                    for _, owners in self.term_owners)
            and self.boundary_entries == tuple(sorted(self.boundary_entries))
            and _valid_id(self.anchor_sha256)
            and _valid_id(self.flexible_sha256)
            and _valid_id(self.nonlinear_sha256)
            and all(cells == tuple(sorted(set(cells)))
                    and all(type(cell) is int and 0 <= cell < 729
                            for cell in cells)
                    for cells in (self.v_cells, self.u0_cells, self.u1_cells))
            and type(self.peak_weight) is int
            and len(self.term_owners) <= self.peak_weight <= MAX_WEIGHT
            and self.target_kind in {"M3_plus_BC", "M3"},
            "exact search snapshot is incomplete or noncanonical",
        )
        _require(
            self.target_kind != "M3" or not self.boundary_entries,
            "an open M3+B_C presentation was mislabeled as M3",
        )
        _require(
            self.target_kind != "M3_plus_BC" or bool(self.boundary_entries),
            "a closed M3 presentation was mislabeled as M3+B_C",
        )

    @property
    def weight(self) -> int:
        return len(self.term_owners)

    @property
    def terms(self) -> tuple[TermKey, ...]:
        return tuple(row[0] for row in self.term_owners)

    @property
    def term_owner_sha256(self) -> str:
        return stable_digest({
            "schema": "plan20_exact_term_owner_state_v1",
            "rows": [[_term_data(term), list(owners)]
                     for term, owners in self.term_owners],
        })

    @property
    def boundary_sha256(self) -> str:
        return stable_digest({"schema": "plan20_exact_open_boundary_v1",
                              "entries": [list(row)
                                          for row in self.boundary_entries]})

    @property
    def defect_sha256(self) -> str:
        return stable_digest({
            "schema": "plan20_exact_defect_state_v1",
            "V": list(self.v_cells), "U0": list(self.u0_cells),
            "U1": list(self.u1_cells),
            "flexible_sha256": self.flexible_sha256,
            "nonlinear_sha256": self.nonlinear_sha256,
        })

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "algebraic_future_id": self.algebraic_future_id,
            "certificate_state_id": self.certificate_state_id,
            "term_owner_sha256": self.term_owner_sha256,
            "boundary_sha256": self.boundary_sha256,
            "anchor_sha256": self.anchor_sha256,
            "defect_sha256": self.defect_sha256,
            "V": list(self.v_cells), "U0": list(self.u0_cells),
            "U1": list(self.u1_cells), "weight": self.weight,
            "peak_weight": self.peak_weight, "target_kind": self.target_kind,
        }
        if include_terms:
            data["term_owners"] = [
                [_term_data(term), list(owners)]
                for term, owners in self.term_owners
            ]
            data["boundary_entries"] = [list(row)
                                        for row in self.boundary_entries]
        return data


@dataclass(frozen=True, slots=True)
class MicroOperation:
    """One exact operation in the selected-family microgrammar."""

    operation_id: str
    operation_kind: str
    family_id: str
    required_terms: tuple[TermKey, ...]
    produced_terms: tuple[TermKey, ...]
    creates_obligation_ids: tuple[str, ...] = ()
    discharges_obligation_ids: tuple[str, ...] = ()
    hroot_action_id: str | None = None
    authority: str = "exact_literal_equality"

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.operation_id) and _valid_id(self.family_id)
            and self.operation_kind in {"economy", "selected_family", "closer"}
            and self.required_terms == _canonical_terms(self.required_terms)
            and self.required_terms
            and self.produced_terms == _canonical_terms(self.produced_terms)
            and self.produced_terms
            and self.creates_obligation_ids
            == _canonical_ids(self.creates_obligation_ids)
            and self.discharges_obligation_ids
            == _canonical_ids(self.discharges_obligation_ids)
            and (self.hroot_action_id is None
                 or _valid_id(self.hroot_action_id))
            and self.authority == "exact_literal_equality",
            "microclosure operation is malformed or lacks exact authority",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "operation_id": self.operation_id,
            "operation_kind": self.operation_kind,
            "family_id": self.family_id,
            "required_terms": [_term_data(row) for row in self.required_terms],
            "produced_terms": [_term_data(row) for row in self.produced_terms],
            "creates_obligation_ids": list(self.creates_obligation_ids),
            "discharges_obligation_ids": list(self.discharges_obligation_ids),
            "hroot_action_id": self.hroot_action_id,
            "authority": self.authority,
        }


@dataclass(frozen=True, slots=True)
class SelectedFamilyCertificate:
    """A selected family with every declared H_root image made explicit."""

    component_id: str
    family_id: str
    operation_ids: tuple[str, ...]
    effect_ids: tuple[str, ...]
    hroot_action_ids: tuple[str, ...]
    action_operation_rows: tuple[tuple[str, tuple[str, ...]], ...]
    component_digest: str
    operation_action_image_rows: tuple[tuple[str, str, str], ...] = ()
    family_digest: str = ""

    def __post_init__(self) -> None:
        payload = self._payload()
        _require(
            _valid_id(self.component_id) and _valid_id(self.family_id)
            and self.operation_ids == _canonical_ids(self.operation_ids)
            and self.operation_ids
            and self.effect_ids == _canonical_ids(self.effect_ids)
            and self.effect_ids
            and self.hroot_action_ids == _canonical_ids(self.hroot_action_ids)
            and self.hroot_action_ids
            and self.action_operation_rows
            == tuple(sorted(self.action_operation_rows))
            and tuple(row[0] for row in self.action_operation_rows)
            == self.hroot_action_ids
            and all(operation_ids == _canonical_ids(operation_ids)
                    and operation_ids
                    and set(operation_ids) <= set(self.operation_ids)
                    for _, operation_ids in self.action_operation_rows)
            and set().union(*(set(row[1]) for row in self.action_operation_rows))
            == set(self.operation_ids)
            and _valid_id(self.component_digest),
            "selected family is not a complete H_root-saturated certificate",
        )
        expected_pairs = {
            (action_id, operation_id)
            for action_id in self.hroot_action_ids
            for operation_id in self.operation_ids
        }
        _require(
            self.operation_action_image_rows
            == tuple(sorted(self.operation_action_image_rows))
            and {(action_id, source_id)
                 for action_id, source_id, _
                 in self.operation_action_image_rows} == expected_pairs
            and all(image_id in set(self.operation_ids)
                    for _, _, image_id in self.operation_action_image_rows)
            and all({image_id for row_action, _, image_id
                     in self.operation_action_image_rows
                     if row_action == action_id} == set(self.operation_ids)
                    for action_id in self.hroot_action_ids),
            "selected family lacks the literal H_root operation action table",
        )
        projected = tuple(sorted(
            (action_id, tuple(sorted(
                image_id for row_action, _, image_id
                in self.operation_action_image_rows
                if row_action == action_id
            ))) for action_id in self.hroot_action_ids
        ))
        _require(self.action_operation_rows == projected,
                 "H_root action rows disagree with literal operation images")
        if self.family_digest == "":
            object.__setattr__(self, "family_digest", stable_digest(payload))
        _require(self.family_digest == stable_digest(payload),
                 "selected-family certificate digest is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_hroot_saturated_selected_family_v1",
            "component_id": self.component_id, "family_id": self.family_id,
            "operation_ids": list(self.operation_ids),
            "effect_ids": list(self.effect_ids),
            "hroot_action_ids": list(self.hroot_action_ids),
            "action_operation_rows": [[action, list(operations)]
                                      for action, operations
                                      in self.action_operation_rows],
            "operation_action_image_rows": [list(row) for row in
                                              self.operation_action_image_rows],
            "component_digest": self.component_digest,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "family_digest": self.family_digest,
                "hroot_saturated": True}


@dataclass(frozen=True, slots=True)
class MicroclosureOrigin:
    """One exact component source and its own defect-comparison baseline."""

    state: object = field(compare=False, repr=False)
    source_future_id: str
    component_id: str
    root_action_ids: tuple[str, ...]
    baseline_v_cells: tuple[int, ...]
    seed_effect_ids: tuple[str, ...]
    source_provenance_ids: tuple[str, ...]
    origin_id: str = ""

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.source_future_id) and _valid_id(self.component_id)
            and self.root_action_ids == _canonical_ids(self.root_action_ids)
            and self.root_action_ids
            and self.baseline_v_cells
            == tuple(sorted(set(self.baseline_v_cells)))
            and all(type(cell) is int and 0 <= cell < 729
                    for cell in self.baseline_v_cells)
            and self.seed_effect_ids == _canonical_ids(self.seed_effect_ids)
            and self.seed_effect_ids
            and self.source_provenance_ids
            == _canonical_ids(self.source_provenance_ids)
            and self.source_provenance_ids,
            "microclosure origin lost its action, baseline, or exact effects",
        )
        if self.origin_id == "":
            object.__setattr__(self, "origin_id", stable_digest(self._payload()))
        _require(self.origin_id == stable_digest(self._payload()),
                 "microclosure origin digest is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_microclosure_origin_v1",
            "source_future_id": self.source_future_id,
            "component_id": self.component_id,
            "root_action_ids": list(self.root_action_ids),
            "root_action_identity": self.root_action_identity,
            "baseline_V": list(self.baseline_v_cells),
            "seed_effect_ids": list(self.seed_effect_ids),
            "source_provenance_ids": list(self.source_provenance_ids),
        }

    @property
    def root_action_identity(self) -> str:
        return stable_digest({
            "schema": "plan20_origin_root_action_identity_v1",
            "component_id": self.component_id,
            "source_future_id": self.source_future_id,
            "root_action_ids": list(self.root_action_ids),
        })

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "origin_id": self.origin_id}


@dataclass(frozen=True, slots=True)
class MissingInterfaceDisposition:
    """The smallest literal hole after a complete zero-family census."""

    disposition_kind: str
    source_future_id: str | None
    operation_id: str | None
    transport_id: str | None
    producer_id: str | None
    missing_term_ids: tuple[str, ...]
    missing_terms: tuple[TermKey, ...]
    support_shadow_cells: tuple[int, ...]
    reason: str
    source_disposition_id: str | None
    coverage_summary_id: str | None
    interface_id: str = ""

    def __post_init__(self) -> None:
        _require(
            self.disposition_kind in {
                "registered_direction_source_gap", "literal_source_hole",
                "support_shadow_only", "no_repair_in_frozen_alphabet",
            }
            and all(row is None or _valid_id(row) for row in (
                self.source_future_id, self.operation_id, self.transport_id,
                self.producer_id, self.source_disposition_id,
                self.coverage_summary_id,
            ))
            and self.missing_term_ids == _canonical_ids(self.missing_term_ids)
            and self.missing_terms == _canonical_terms(self.missing_terms)
            and self.missing_term_ids
            == _canonical_ids(_term_id(row) for row in self.missing_terms)
            and ((self.disposition_kind in {
                    "registered_direction_source_gap", "literal_source_hole",
                 } and bool(self.missing_terms))
                 or (self.disposition_kind in {
                    "support_shadow_only", "no_repair_in_frozen_alphabet",
                 } and not self.missing_terms))
            and ((self.disposition_kind
                  == "registered_direction_source_gap"
                  and self.coverage_summary_id is not None)
                 or (self.disposition_kind
                     != "registered_direction_source_gap"
                     and self.coverage_summary_id is None))
            and self.support_shadow_cells
            == tuple(sorted(set(self.support_shadow_cells)))
            and all(type(row) is int and 0 <= row < 729
                    for row in self.support_shadow_cells)
            and type(self.reason) is str and self.reason,
            "smallest missing interface is malformed",
        )
        if self.interface_id == "":
            object.__setattr__(self, "interface_id",
                               stable_digest(self._payload()))
        _require(self.interface_id == stable_digest(self._payload()),
                 "smallest missing-interface digest is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_smallest_missing_interface_v2",
            "disposition_kind": self.disposition_kind,
            "source_future_id": self.source_future_id,
            "operation_id": self.operation_id,
            "transport_id": self.transport_id,
            "producer_id": self.producer_id,
            "missing_term_ids": list(self.missing_term_ids),
            "missing_terms": [_term_data(row) for row in self.missing_terms],
            "support_shadow_cells": list(self.support_shadow_cells),
            "reason": self.reason,
            "source_disposition_id": self.source_disposition_id,
            "coverage_summary_id": self.coverage_summary_id,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "interface_id": self.interface_id}


@dataclass(frozen=True, slots=True)
class SupportFeasibleHook:
    continuation_id: str
    algebraic_future_id: str
    target_kind: str
    weight: int
    peak_weight: int
    u0_cells: tuple[int, ...]
    u1_cells: tuple[int, ...]
    route: str
    hook_id: str = ""

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.continuation_id)
            and _valid_id(self.algebraic_future_id)
            and self.target_kind in {"M3_plus_BC", "M3"}
            and 0 < self.weight <= self.peak_weight <= MAX_WEIGHT
            and self.u0_cells == tuple(sorted(set(self.u0_cells)))
            and self.u1_cells == tuple(sorted(set(self.u1_cells)))
            and self.route in {
                "open_support_feasible_only", "absorption_candidate",
                "bounded_nonlinear_handoff", "coefficient_brent_finalizer",
            }, "support-feasible routing hook is malformed")
        if self.hook_id == "":
            object.__setattr__(self, "hook_id", stable_digest(self._payload()))
        _require(self.hook_id == stable_digest(self._payload()),
                 "support-feasible routing hook digest is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_support_feasible_route_v1",
            "continuation_id": self.continuation_id,
            "algebraic_future_id": self.algebraic_future_id,
            "target_kind": self.target_kind, "weight": self.weight,
            "peak_weight": self.peak_weight,
            "U0": list(self.u0_cells), "U1": list(self.u1_cells),
            "route": self.route,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "hook_id": self.hook_id}


@dataclass(frozen=True, slots=True)
class _Node:
    state: object = field(compare=False, repr=False)
    snapshot: ExactSearchSnapshot
    component_id: str
    family_id: str
    origin_ids: tuple[str, ...]
    family_use_count: int
    companion_obligation_ids: tuple[str, ...]
    causal_colors: tuple[str, ...]
    selected_operation_id: str | None
    closer_operation_ids: tuple[str, ...]
    provenance_ids: tuple[str, ...]

    @property
    def continuation_id(self) -> str:
        return self.to_record().continuation_id

    def to_record(self) -> RetainedMicroclosureRow:
        return RetainedMicroclosureRow(
            self.snapshot.algebraic_future_id,
            self.snapshot.certificate_state_id,
            self.component_id, self.family_id, self.family_use_count,
            self.companion_obligation_ids, self.causal_colors,
            self.selected_operation_id, self.closer_operation_ids,
            self.snapshot.term_owner_sha256,
            self.snapshot.boundary_sha256, self.snapshot.anchor_sha256,
            self.snapshot.defect_sha256, self.snapshot.weight,
            self.snapshot.peak_weight, self.provenance_ids,
        )


@dataclass(frozen=True, slots=True)
class _Proposal:
    source_continuation_id: str
    operation_id: str
    role: str
    level: int
    source_family_use_count: int
    source_obligation_ids: tuple[str, ...]
    source_causal_colors: tuple[str, ...]
    proposal_id: str = ""

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.source_continuation_id)
            and _valid_id(self.operation_id)
            and self.role in {"selected_family", "causal_closer"}
            and type(self.level) is int and 0 <= self.level <= 2
            and self.source_family_use_count in (0, 1)
            and self.source_obligation_ids
            == _canonical_ids(self.source_obligation_ids)
            and self.source_causal_colors
            == tuple(sorted(set(self.source_causal_colors))),
            "microclosure proposal is malformed",
        )
        if self.proposal_id == "":
            object.__setattr__(self, "proposal_id", stable_digest(self._payload()))
        _require(self.proposal_id == stable_digest(self._payload()),
                 "microclosure proposal digest is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_microclosure_proposal_v1",
            "source_continuation_id": self.source_continuation_id,
            "operation_id": self.operation_id, "role": self.role,
            "level": self.level,
            "source_family_use_count": self.source_family_use_count,
            "source_obligation_ids": list(self.source_obligation_ids),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(),
                "source_causal_colors": list(self.source_causal_colors),
                "proposal_id": self.proposal_id}


ApplyOperation = Callable[[object, MicroOperation, int], tuple[object | None, str]]
SnapshotState = Callable[[object], ExactSearchSnapshot]


def _operation_relation(economy: MicroOperation,
                        repair: MicroOperation) -> str:
    """Return the structural class before exact branch replay."""

    e_req, e_out = set(economy.required_terms), set(economy.produced_terms)
    p_req, p_out = set(repair.required_terms), set(repair.produced_terms)
    if p_req & e_out:
        return "product_consuming"
    if p_out & e_req:
        return "precursor_producing"
    if e_req & p_req:
        return "overlapping_unjoined"
    # A disjoint source square can still fail because one output collides with
    # the other branch's live terms.  Exact replay below is authoritative.
    return "disjoint_commuting"


def classify_critical_pair(
    *, component_id: str, family: SelectedFamilyCertificate,
    economy_edge_id: str, economy_operation: MicroOperation,
    repair_operation: MicroOperation, economy_source: object,
    apply_operation: ApplyOperation, snapshot_state: SnapshotState,
    closing_operations: Sequence[MicroOperation] = (),
    maximum_weight: int = MAX_WEIGHT,
) -> CriticalPairRow:
    """Replay a repair/economy placement law, including bounded joins."""

    _require(_valid_id(economy_edge_id)
             and economy_operation.operation_kind == "economy"
             and repair_operation.operation_kind == "selected_family"
             and repair_operation.operation_id in family.operation_ids,
             "critical pair is not bound to its exact economy/family data")
    structural = _operation_relation(economy_operation, repair_operation)
    branches: list[tuple[tuple[str, ...], object]] = []
    failures = []

    def replay(order: Sequence[MicroOperation]) -> tuple[object | None, str]:
        current = economy_source
        for operation in order:
            current, reason = apply_operation(current, operation, maximum_weight)
            if current is None:
                return None, reason
        return current, "applied"

    if structural == "product_consuming":
        orders = ((economy_operation, repair_operation),)
    elif structural == "precursor_producing":
        orders = ((repair_operation, economy_operation),)
    elif structural == "overlapping_unjoined":
        orders = ((economy_operation,), (repair_operation,))
    else:
        orders = ((economy_operation, repair_operation),
                  (repair_operation, economy_operation))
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
            futures = {snapshot_state(row[1]).algebraic_future_id
                       for row in branches}
            if len(futures) == 1:
                canonical_join = next(iter(futures))
            else:
                pair_class = "overlapping_unjoined"
    elif structural == "overlapping_unjoined" and len(branches) == 2:
        # One exact closer per branch is sufficient for the pair diagram; the
        # general microclosure may subsequently use a second causal closer.
        joins_by_branch: list[dict[str, tuple[object, str]]] = []
        for _, branch in branches:
            joins: dict[str, tuple[object, str]] = {}
            for closer in sorted(closing_operations,
                                 key=lambda row: row.operation_id):
                result, _ = apply_operation(branch, closer, maximum_weight)
                if result is not None:
                    future = snapshot_state(result).algebraic_future_id
                    joins.setdefault(future, (result, closer.operation_id))
            joins_by_branch.append(joins)
        common = (set(joins_by_branch[0]) & set(joins_by_branch[1])
                  if len(joins_by_branch) == 2 else set())
        if common:
            canonical_join = min(common)
            left = joins_by_branch[0][canonical_join]
            right = joins_by_branch[1][canonical_join]
            closing_ids.update((left[1], right[1]))
        if canonical_join is not None:
            pair_class = "overlapping_joinable"
            joined = (
                joins_by_branch[0][canonical_join],
                joins_by_branch[1][canonical_join],
            )
            branches = [
                (operations + (joined[index][1],), joined[index][0])
                for index, (operations, _) in enumerate(branches)
            ]
    if not branches:
        pair_class = "collision"
    exact = bool(branches) and not failures
    branch_futures = tuple(snapshot_state(row[1]).algebraic_future_id
                           for row in branches)
    branch_operations = tuple(row[0] for row in branches)
    if pair_class in {"product_consuming", "precursor_producing"}:
        canonical_join = None
    if pair_class == "collision" and not branches:
        # The strict record requires a replay branch.  Bind the failed first
        # operation as a collision endpoint at its unchanged exact source.
        branch_operations = ((orders[0][0].operation_id,),)
        branch_futures = (snapshot_state(economy_source).algebraic_future_id,)
    return CriticalPairRow(
        component_id, family.family_id, economy_edge_id,
        repair_operation.operation_id, pair_class, branch_operations,
        branch_futures, tuple(sorted(closing_ids)), exact, canonical_join,
    )


def _causal_reasons(node: _Node, closer: MicroOperation,
                    selected_by_id: Mapping[str, MicroOperation],
                    critical_pair_closers: Mapping[
                        str, frozenset[str]
                    ]) -> tuple[str, ...]:
    if node.selected_operation_id is None:
        return ()
    selected = selected_by_id[node.selected_operation_id]
    reasons = []
    consumed = set(closer.required_terms)
    if consumed & set(selected.produced_terms):
        reasons.append("consumes_selected_product")
    if set(closer.discharges_obligation_ids) & set(
            node.companion_obligation_ids):
        reasons.append("fills_named_companion_obligation")
    if closer.operation_id in critical_pair_closers.get(
            node.selected_operation_id, frozenset()):
        reasons.append("declared_critical_pair_closer")
    return tuple(sorted(reasons))


def _schedule_level(
    frontier: Sequence[_Node], selected_operations: Sequence[MicroOperation],
    closers: Sequence[MicroOperation], level: int,
    critical_pair_closers: Mapping[str, frozenset[str]],
) -> tuple[_Proposal, ...]:
    selected_by_id = {row.operation_id: row for row in selected_operations}
    proposals = []
    for node in sorted(frontier, key=lambda row: row.continuation_id):
        live = set(node.snapshot.terms)
        if node.family_use_count == 0:
            for operation in selected_operations:
                if set(operation.required_terms) <= live:
                    proposals.append(_Proposal(
                        node.continuation_id, operation.operation_id,
                        "selected_family", level, 0,
                        node.companion_obligation_ids, node.causal_colors,
                    ))
        elif len(node.closer_operation_ids) < MAX_CLOSERS:
            for operation in closers:
                # The interchange row records distinct directed closer IDs.
                # Reusing one ID would hide an application multiplicity, so it
                # is outside this two-closer microgrammar.
                if operation.operation_id in node.closer_operation_ids:
                    continue
                reasons = _causal_reasons(
                    node, operation, selected_by_id,
                    critical_pair_closers,
                )
                if reasons and set(operation.required_terms) <= live:
                    proposals.append(_Proposal(
                        node.continuation_id, operation.operation_id,
                        "causal_closer", level, 1,
                        node.companion_obligation_ids,
                        tuple(sorted(set(node.causal_colors) | set(reasons))),
                    ))
    return tuple(sorted(proposals, key=lambda row: (
        row.source_continuation_id, row.role, row.operation_id,
        row.proposal_id,
    )))


def _make_node(
    state: object, snapshot: ExactSearchSnapshot, *, component_id: str,
    family_id: str, origin_ids: Iterable[str], family_use_count: int,
    companion_obligation_ids: Iterable[str], causal_colors: Iterable[str],
    selected_operation_id: str | None,
    closer_operation_ids: Iterable[str], provenance_ids: Iterable[str],
) -> _Node:
    obligations = _canonical_ids(companion_obligation_ids)
    closers = _canonical_ids(closer_operation_ids)
    provenance = _canonical_ids(provenance_ids)
    origin_rows = _canonical_ids(origin_ids)
    _require(origin_rows, "microclosure node lost every exact origin")
    colors = tuple(sorted(set(causal_colors)))
    _require(provenance and len(closers) <= MAX_CLOSERS,
             "microclosure node lost provenance or exceeded closer budget")
    return _Node(
        state, snapshot, component_id, family_id, origin_rows,
        family_use_count,
        obligations, colors, selected_operation_id, closers, provenance,
    )


def _merge_nodes(left: _Node, right: _Node) -> _Node:
    _require(left.continuation_id == right.continuation_id,
             "microclosure merge crossed a continuation identity")
    base = min((left, right), key=lambda row: (
        row.snapshot.peak_weight, row.snapshot.certificate_state_id,
    ))
    # Origins, causal discovery labels, and provenance are annotations.  The
    # operation/obligation state which actually controls eligibility was
    # already compared through continuation_id.
    return replace(
        base,
        origin_ids=_canonical_ids((*left.origin_ids, *right.origin_ids)),
        causal_colors=tuple(sorted(set(left.causal_colors)
                                   | set(right.causal_colors))),
        provenance_ids=_canonical_ids(
            (*left.provenance_ids, *right.provenance_ids)
        ),
    )


@dataclass(frozen=True, slots=True)
class TradeoffFrontier:
    minimum_weight_by_v: tuple[tuple[int, int], ...]
    minimum_peak_by_v_weight: tuple[tuple[int, int, int], ...]
    minimum_u0_by_v: tuple[tuple[int, int], ...]
    exact_rows: tuple[tuple[str, str, str, int, int, int, int, int,
                            tuple[int, ...], tuple[int, ...]], ...]
    frontier_sha256: str = ""

    def __post_init__(self) -> None:
        _require(self.minimum_weight_by_v == tuple(sorted(
                     self.minimum_weight_by_v))
                 and self.minimum_peak_by_v_weight == tuple(sorted(
                     self.minimum_peak_by_v_weight))
                 and self.minimum_u0_by_v == tuple(sorted(
                     self.minimum_u0_by_v))
                 and self.exact_rows == tuple(sorted(self.exact_rows)),
                 "tradeoff tables are noncanonical")
        if self.frontier_sha256 == "":
            object.__setattr__(self, "frontier_sha256",
                               stable_digest(self._payload()))
        _require(self.frontier_sha256 == stable_digest(self._payload()),
                 "tradeoff frontier digest is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_exact_tradeoff_frontier_v1",
            "minimum_weight_by_V": [list(row)
                                    for row in self.minimum_weight_by_v],
            "minimum_peak_by_V_weight": [list(row)
                                          for row in self.minimum_peak_by_v_weight],
            "minimum_U0_by_V": [list(row) for row in self.minimum_u0_by_v],
            "exact_rows": [[*row[:8], list(row[8]), list(row[9])]
                           for row in self.exact_rows],
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "frontier_sha256": self.frontier_sha256}


def _tradeoffs(
    nodes: Sequence[_Node], origin_by_id: Mapping[str, MicroclosureOrigin],
) -> TradeoffFrontier:
    by_v_weight: dict[int, int] = {}
    by_v_u0: dict[int, int] = {}
    peaks: dict[tuple[int, int], int] = {}
    exact = []
    for node in nodes:
        snapshot = node.snapshot
        v = len(snapshot.v_cells)
        by_v_weight[v] = min(by_v_weight.get(v, snapshot.weight), snapshot.weight)
        by_v_u0[v] = min(by_v_u0.get(v, len(snapshot.u0_cells)),
                          len(snapshot.u0_cells))
        key = (v, snapshot.weight)
        peaks[key] = min(peaks.get(key, snapshot.peak_weight),
                         snapshot.peak_weight)
        for origin_id in node.origin_ids:
            _require(origin_id in origin_by_id,
                     "retained continuation names an unknown origin")
            origin = origin_by_id[origin_id]
            old = set(origin.baseline_v_cells)
            repaired = tuple(sorted(old - set(snapshot.v_cells)))
            damaged = tuple(sorted(set(snapshot.v_cells) - old))
            exact.append((
                node.continuation_id, origin.origin_id,
                origin.root_action_identity,
                v, len(snapshot.u0_cells), len(snapshot.u1_cells),
                snapshot.weight, snapshot.peak_weight, repaired, damaged,
            ))
    return TradeoffFrontier(
        tuple(sorted(by_v_weight.items())),
        tuple(sorted((v, weight, peak)
                     for (v, weight), peak in peaks.items())),
        tuple(sorted(by_v_u0.items())), tuple(sorted(exact)),
    )


def _support_hooks(nodes: Sequence[_Node]) -> tuple[SupportFeasibleHook, ...]:
    hooks = []
    for node in nodes:
        snapshot = node.snapshot
        if snapshot.v_cells:
            continue
        if snapshot.target_kind == "M3_plus_BC":
            route = "open_support_feasible_only"
        elif snapshot.u1_cells:
            route = "bounded_nonlinear_handoff"
        elif snapshot.u0_cells:
            route = "absorption_candidate"
        else:
            route = "coefficient_brent_finalizer"
        hooks.append(SupportFeasibleHook(
            node.continuation_id, snapshot.algebraic_future_id,
            snapshot.target_kind, snapshot.weight, snapshot.peak_weight,
            snapshot.u0_cells, snapshot.u1_cells, route,
        ))
    return tuple(sorted(hooks, key=lambda row: row.hook_id))


@dataclass(frozen=True, slots=True)
class MicroclosureCampaign:
    status: str
    selected_component_id: str | None
    selected_family_id: str | None
    family_certificate: SelectedFamilyCertificate | None
    critical_pairs: tuple[CriticalPairRow, ...]
    origins: tuple[MicroclosureOrigin, ...]
    retained_nodes: tuple[_Node, ...] = field(compare=False, repr=False)
    retained_rows: tuple[RetainedMicroclosureRow, ...]
    attempt_count: int
    disposition_histogram: tuple[tuple[str, int], ...]
    tradeoff_frontier: TradeoffFrontier | None
    support_feasible_hooks: tuple[SupportFeasibleHook, ...]
    smallest_missing_interface: MissingInterfaceDisposition | None
    cursor: InclusiveMicroclosureCursor | None
    input_binding_sha256: str = ""
    campaign_sha256: str = ""

    def __post_init__(self) -> None:
        _require(
            self.status in {
                "complete_no_eligible_family", "complete_selected_family",
                "unknown_frontier",
            }
            and type(self.attempt_count) is int
            and 0 <= self.attempt_count <= MAX_ATTEMPTS
            and self.disposition_histogram
            == tuple(sorted(self.disposition_histogram)),
            "microclosure campaign status/counters are malformed",
        )
        if self.status == "complete_no_eligible_family":
            _require(
                self.selected_component_id is None
                and self.selected_family_id is None
                and self.family_certificate is None
                and not self.critical_pairs and not self.origins
                and not self.retained_rows
                and self.attempt_count == 0 and self.cursor is None
                and self.tradeoff_frontier is None
                and not self.support_feasible_hooks
                and self.smallest_missing_interface is not None,
                "no-family result fabricated a selected-family search",
            )
        else:
            _require(
                self.selected_component_id is not None
                and self.selected_family_id is not None
                and self.family_certificate is not None
                and self.origins and self.retained_rows
                and self.tradeoff_frontier is not None
                and self.smallest_missing_interface is None
                and ((self.status == "unknown_frontier")
                     == (self.cursor is not None)),
                "selected-family result lost its exact finite-search data",
            )
            origin_ids = {row.origin_id for row in self.origins}
            _require(
                len(origin_ids) == len(self.origins)
                and len(self.retained_nodes) == len(self.retained_rows)
                and all(node.origin_ids
                        and set(node.origin_ids) <= origin_ids
                        for node in self.retained_nodes),
                "selected-family continuation/origin annotations are stale",
            )
        if self.input_binding_sha256 == "":
            object.__setattr__(self, "input_binding_sha256", stable_digest({
                "schema": "plan20_microclosure_input_binding_v1",
                "status": self.status,
                "component": self.selected_component_id,
                "family": self.selected_family_id,
                "missing_interface": (
                    None if self.smallest_missing_interface is None
                    else self.smallest_missing_interface.interface_id
                ),
            }))
        _require(_valid_id(self.input_binding_sha256),
                 "microclosure campaign has no exact input binding")
        if self.campaign_sha256 == "":
            object.__setattr__(self, "campaign_sha256",
                               stable_digest(self._payload()))
        _require(self.campaign_sha256 == stable_digest(self._payload()),
                 "microclosure campaign digest is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_selected_family_microclosure_v1",
            "input_binding_sha256": self.input_binding_sha256,
            "status": self.status,
            "selected_component_id": self.selected_component_id,
            "selected_family_id": self.selected_family_id,
            "family_certificate": (None if self.family_certificate is None
                                   else self.family_certificate.to_data()),
            "critical_pairs": [row.to_data() for row in self.critical_pairs],
            "origins": [row.to_data() for row in self.origins],
            "continuation_origin_rows": [
                [row.continuation_id, list(row.origin_ids)]
                for row in self.retained_nodes
            ],
            "retained_rows": [row.to_data() for row in self.retained_rows],
            "attempt_count": self.attempt_count,
            "disposition_histogram": [list(row)
                                      for row in self.disposition_histogram],
            "tradeoff_frontier": (None if self.tradeoff_frontier is None
                                  else self.tradeoff_frontier.to_data()),
            "support_feasible_hooks": [row.to_data()
                                       for row in self.support_feasible_hooks],
            "smallest_missing_interface": (
                None if self.smallest_missing_interface is None
                else self.smallest_missing_interface.to_data()
            ),
            "cursor": None if self.cursor is None else self.cursor.to_data(),
            "selected_family_uses_allowed": 1,
            "causally_linked_closers_allowed": 2,
            "pareto_pruning": False,
            "open_target_label": "M3+B_C",
        }

    def to_data(self, *, include_states: bool = False) -> dict[str, object]:
        data = {**self._payload(), "campaign_sha256": self.campaign_sha256}
        if include_states:
            data["exact_state_snapshots"] = [
                row.snapshot.to_data(include_terms=True)
                for row in self.retained_nodes
            ]
        return data


def _make_cursor(
    *, family: SelectedFamilyCertificate, frontier: Sequence[_Node],
    retained: Mapping[str, _Node], schedule: Sequence[_Proposal],
    next_index: int, attempts: int, outcomes: Sequence[tuple[str, str]],
    next_proposal: _Proposal, stop_reason: str, maximum_attempts: int,
    maximum_states: int, maximum_weight: int,
) -> InclusiveMicroclosureCursor:
    continuation_ids = tuple(sorted(retained))
    source_rows = tuple(sorted(
        (row.continuation_id, row.origin_ids, row.causal_colors)
        for row in frontier
    ))
    retained_rows = tuple(
        (continuation_id, retained[continuation_id].origin_ids,
         retained[continuation_id].causal_colors)
        for continuation_id in continuation_ids
    )
    return InclusiveMicroclosureCursor(
        family.component_digest, family.family_digest,
        stable_digest([[row, list(origins), list(colors)]
                       for row, origins, colors in source_rows]),
        stable_digest([[row, list(origins), list(colors)]
                       for row, origins, colors in retained_rows]),
        stable_digest([row.to_data() for row in schedule]),
        stable_digest([list(row) for row in outcomes]),
        next_index, attempts, next_proposal.to_data(),
        next_proposal.source_family_use_count,
        next_proposal.source_obligation_ids,
        next_proposal.source_causal_colors, stop_reason,
        maximum_attempts, maximum_states, maximum_weight,
        MAX_CLOSERS, MAX_FAMILY_USES, len(retained),
        continuation_ids[-min(16, len(continuation_ids)):], True,
    )


def _execute_microclosure(
    *, initial_states: Sequence[object], family: SelectedFamilyCertificate,
    origins: Sequence[MicroclosureOrigin] | None,
    selected_operations: Sequence[MicroOperation],
    closer_operations: Sequence[MicroOperation],
    apply_operation: ApplyOperation, snapshot_state: SnapshotState,
    critical_pairs: Sequence[CriticalPairRow], maximum_attempts: int,
    maximum_states: int, maximum_weight: int,
) -> MicroclosureCampaign:
    _require(0 <= maximum_attempts <= MAX_ATTEMPTS
             and 1 <= maximum_states <= MAX_STATES
             and 1 <= maximum_weight <= MAX_WEIGHT,
             "microclosure caps exceed the declared finite experiment")
    selected = tuple(sorted(selected_operations,
                            key=lambda row: row.operation_id))
    closers = tuple(sorted(closer_operations,
                           key=lambda row: row.operation_id))
    _require(
        selected and {row.operation_id for row in selected}
        == set(family.operation_ids)
        and all(row.operation_kind == "selected_family"
                and row.family_id == family.family_id for row in selected)
        and all(row.operation_kind == "closer" for row in closers)
        and len({row.operation_id for row in (*selected, *closers)})
        == len(selected) + len(closers),
        "microclosure alphabet is incomplete, duplicated, or crosses families",
    )
    selected_ids = {row.operation_id for row in selected}
    closer_ids = {row.operation_id for row in closers}
    critical_sets: dict[str, set[str]] = defaultdict(set)
    for row in critical_pairs:
        _require(
            row.component_id == family.component_id
            and row.family_id == family.family_id
            and row.repair_operation_id in selected_ids,
            "critical pair escaped its selected component or operation",
        )
        branch_operations = {
            operation_id for branch in row.branch_operation_ids
            for operation_id in branch
        }
        _require(set(row.closing_operation_ids) <= branch_operations,
                 "critical-pair closer is absent from its exact branches")
        legal_after_repair = set()
        for branch in row.branch_operation_ids:
            if row.repair_operation_id not in branch:
                continue
            _require(branch.count(row.repair_operation_id) == 1,
                     "critical-pair branch repeats the selected repair")
            index = branch.index(row.repair_operation_id)
            legal_after_repair.update(branch[index + 1:])
        _require(legal_after_repair <= closer_ids,
                 "critical-pair suffix escaped the causal closer alphabet")
        critical_sets[row.repair_operation_id].update(legal_after_repair)
    critical_closers = {
        repair_id: frozenset(operation_ids)
        for repair_id, operation_ids in critical_sets.items()
    }
    retained: dict[str, _Node] = {}
    initial = []
    if origins is None:
        generated = []
        for index, state in enumerate(initial_states):
            snapshot = snapshot_state(state)
            action_id = stable_digest({
                "schema": "plan20_synthetic_root_action_v1",
                "component": family.component_id, "index": index,
                "future": snapshot.algebraic_future_id,
            })
            effect_id = stable_digest({
                "schema": "plan20_synthetic_seed_effect_v1",
                "family": family.family_id, "index": index,
            })
            generated.append(MicroclosureOrigin(
                state, snapshot.algebraic_future_id, family.component_id,
                (action_id,), snapshot.v_cells, (effect_id,),
                (snapshot.certificate_state_id,),
            ))
        origins_tuple = tuple(generated)
    else:
        origins_tuple = tuple(sorted(origins, key=lambda row: row.origin_id))
        supplied_futures = tuple(sorted(
            snapshot_state(row).algebraic_future_id for row in initial_states
        ))
        origin_futures = tuple(sorted(
            row.source_future_id for row in origins_tuple
        ))
        _require(not initial_states or supplied_futures == origin_futures,
                 "explicit origins disagree with the initial-state order")
    _require(origins_tuple
             and len({row.origin_id for row in origins_tuple})
             == len(origins_tuple)
             and all(row.component_id == family.component_id
                     for row in origins_tuple),
             "selected-family origins are empty, duplicated, or cross-component")
    for origin in origins_tuple:
        state = origin.state
        snapshot = snapshot_state(state)
        _require(snapshot.algebraic_future_id == origin.source_future_id,
                 "origin source future differs from its exact state")
        _require(snapshot.v_cells == origin.baseline_v_cells,
                 "origin baseline V differs from its exact state")
        _require(snapshot.weight <= maximum_weight,
                 "microclosure root exceeds the transient-weight cap")
        provenance = stable_digest({
            "schema": "plan20_microclosure_root_provenance_v1",
            "future": snapshot.algebraic_future_id,
            "component": family.component_id, "origin": origin.origin_id,
        })
        node = _make_node(
            state, snapshot, component_id=family.component_id,
            family_id=family.family_id, origin_ids=(origin.origin_id,),
            family_use_count=0,
            companion_obligation_ids=(), causal_colors=(),
            selected_operation_id=None, closer_operation_ids=(),
            provenance_ids=(provenance,),
        )
        old = retained.get(node.continuation_id)
        retained[node.continuation_id] = node if old is None else _merge_nodes(
            old, node,
        )
    initial = [retained[key] for key in sorted(retained)]
    _require(initial, "microclosure has no exact selected-component roots")
    _require(len(retained) <= maximum_states,
             "retained-state cap is below the frozen root frontier")

    frontier = tuple(initial)
    attempts = 0
    outcomes: list[tuple[str, str]] = []
    histogram: Counter[str] = Counter()
    cursor = None
    operation_by_id = {row.operation_id: row
                       for row in (*selected, *closers)}
    for level in range(3):
        schedule = _schedule_level(
            frontier, selected, closers, level, critical_closers,
        )
        if not schedule:
            break
        source_by_id = {row.continuation_id: row for row in frontier}
        next_frontier: dict[str, _Node] = {}
        for index, proposal in enumerate(schedule):
            if attempts >= maximum_attempts:
                cursor = _make_cursor(
                    family=family, frontier=frontier, retained=retained,
                    schedule=schedule, next_index=index, attempts=attempts,
                    outcomes=outcomes, next_proposal=proposal,
                    stop_reason="attempt_cap",
                    maximum_attempts=maximum_attempts,
                    maximum_states=maximum_states,
                    maximum_weight=maximum_weight,
                )
                break
            source = source_by_id[proposal.source_continuation_id]
            operation = operation_by_id[proposal.operation_id]
            result, reason = apply_operation(
                source.state, operation, maximum_weight,
            )
            if result is None:
                attempts += 1
                histogram[reason] += 1
                outcomes.append((proposal.proposal_id, reason))
                continue
            snapshot = snapshot_state(result)
            if snapshot.weight > maximum_weight \
                    or snapshot.peak_weight > maximum_weight:
                attempts += 1
                histogram["positive_expansion_frontier"] += 1
                outcomes.append((proposal.proposal_id,
                                 "positive_expansion_frontier"))
                continue
            if proposal.role == "selected_family":
                obligations = tuple(sorted(
                    set(source.companion_obligation_ids)
                    | set(operation.creates_obligation_ids)
                ))
                colors = tuple(sorted({
                    *("selected_product:" + _term_id(row)
                      for row in operation.produced_terms),
                    "selected_family_applied",
                }))
                selected_id = operation.operation_id
                closer_ids: tuple[str, ...] = ()
                use_count = 1
            else:
                _require(source.family_use_count == 1
                         and len(source.closer_operation_ids) < MAX_CLOSERS,
                         "scheduler attempted an illegal closer")
                obligations = tuple(sorted(
                    (set(source.companion_obligation_ids)
                     | set(operation.creates_obligation_ids))
                    - set(operation.discharges_obligation_ids)
                ))
                reasons = _causal_reasons(
                    source, operation,
                    {row.operation_id: row for row in selected},
                    critical_closers,
                )
                _require(reasons, "an unrelated closer reached application")
                colors = tuple(sorted(set(source.causal_colors)
                                      | set(reasons)))
                selected_id = source.selected_operation_id
                closer_ids = _canonical_ids((
                    *source.closer_operation_ids, operation.operation_id,
                ))
                use_count = 1
            provenance = _canonical_ids((
                *source.provenance_ids, proposal.proposal_id,
            ))
            child = _make_node(
                result, snapshot, component_id=family.component_id,
                family_id=family.family_id, origin_ids=source.origin_ids,
                family_use_count=use_count,
                companion_obligation_ids=obligations,
                causal_colors=colors, selected_operation_id=selected_id,
                closer_operation_ids=closer_ids,
                provenance_ids=provenance,
            )
            old = retained.get(child.continuation_id)
            if old is None and len(retained) >= maximum_states:
                # Transactional cap: do not count, report, or commit the
                # successful proposal that would exceed the retained bound.
                cursor = _make_cursor(
                    family=family, frontier=frontier, retained=retained,
                    schedule=schedule, next_index=index, attempts=attempts,
                    outcomes=outcomes, next_proposal=proposal,
                    stop_reason="retained_state_cap",
                    maximum_attempts=maximum_attempts,
                    maximum_states=maximum_states,
                    maximum_weight=maximum_weight,
                )
                break
            attempts += 1
            if old is None:
                retained[child.continuation_id] = child
                next_frontier[child.continuation_id] = child
                disposition = "accepted_new"
            else:
                merged = _merge_nodes(old, child)
                retained[child.continuation_id] = merged
                next_frontier[child.continuation_id] = merged
                disposition = "accepted_duplicate_continuation"
            histogram[disposition] += 1
            outcomes.append((proposal.proposal_id, disposition))
        if cursor is not None:
            break
        frontier = tuple(next_frontier[key] for key in sorted(next_frontier))

    nodes = tuple(retained[key] for key in sorted(retained))
    records = tuple(row.to_record() for row in nodes)
    return MicroclosureCampaign(
        "unknown_frontier" if cursor is not None
        else "complete_selected_family",
        family.component_id, family.family_id, family,
        tuple(sorted(critical_pairs, key=lambda row: row.pair_id)),
        origins_tuple, nodes, records, attempts,
        tuple(sorted(histogram.items())),
        _tradeoffs(nodes, {row.origin_id: row for row in origins_tuple}),
        _support_hooks(nodes), None, cursor,
    )


def run_selected_family_microclosure(
    *, initial_states: Sequence[object], family: SelectedFamilyCertificate,
    origins: Sequence[MicroclosureOrigin] | None = None,
    selected_operations: Sequence[MicroOperation],
    closer_operations: Sequence[MicroOperation],
    apply_operation: ApplyOperation, snapshot_state: SnapshotState,
    critical_pairs: Sequence[CriticalPairRow] = (),
    maximum_attempts: int = MAX_ATTEMPTS,
    maximum_states: int = MAX_STATES,
    maximum_weight: int = MAX_WEIGHT,
    cursor: InclusiveMicroclosureCursor | None = None,
) -> MicroclosureCampaign:
    """Run or resume the deterministic one-family finite microclosure.

    Resume is verified by replaying the old bounded prefix.  This is cheap for
    the localized experiment and makes every cursor field, including the
    uncommitted cap proposal, independently consequential.
    """

    if cursor is not None:
        cursor.validate()
        _require(cursor.component_digest == family.component_digest
                 and cursor.family_digest == family.family_digest,
                 "cursor belongs to another component or selected family")
        old = _execute_microclosure(
            initial_states=initial_states, family=family,
            origins=origins,
            selected_operations=selected_operations,
            closer_operations=closer_operations,
            apply_operation=apply_operation, snapshot_state=snapshot_state,
            critical_pairs=critical_pairs,
            maximum_attempts=cursor.maximum_attempts,
            maximum_states=cursor.maximum_states,
            maximum_weight=cursor.maximum_weight,
        )
        _require(old.cursor is not None
                 and old.cursor.to_data() == cursor.to_data(),
                 "inclusive cursor failed exact bounded-prefix replay")
        _require(maximum_attempts >= cursor.maximum_attempts
                 and maximum_states >= cursor.maximum_states
                 and maximum_weight >= cursor.maximum_weight,
                 "resume caps cannot shrink below the verified checkpoint")
    return _execute_microclosure(
        initial_states=initial_states, family=family,
        origins=origins,
        selected_operations=selected_operations,
        closer_operations=closer_operations,
        apply_operation=apply_operation, snapshot_state=snapshot_state,
        critical_pairs=critical_pairs,
        maximum_attempts=maximum_attempts, maximum_states=maximum_states,
        maximum_weight=maximum_weight,
    )


def _smallest_missing_interface(effect_atlas: object) -> MissingInterfaceDisposition:
    """Select one typed literal hole without promoting an annotation."""

    summaries = tuple(getattr(effect_atlas, "tier1_coverage_summaries", ()))
    composite = tuple(getattr(effect_atlas,
                              "tier1_composite_dispositions", ()))
    if summaries:
        exactly_closed = {
            (row.source_future_id, row.transport_id,
             row.transport_direction_id)
            for row in composite if row.composite_effect_id is not None
        }
        open_summaries = tuple(row for row in summaries if (
            row.source_future_id, row.transport_id,
            row.transport_direction_id,
        ) not in exactly_closed)
        if not open_summaries:
            return MissingInterfaceDisposition(
                "no_repair_in_frozen_alphabet", None, None, None, None,
                (), (), (),
                "all_registered_direction_gaps_close_exactly_but_none_repairs_V",
                None, None,
            )
        summary = min(open_summaries, key=lambda row: (
            len(row.missing_transport_sources),
            -len(row.missing_transport_v_hit_cells),
            row.source_future_id, row.transport_id,
            row.transport_direction_id, row.summary_id,
        ))
        attempts = tuple(row for row in composite
                         if row.source_future_id == summary.source_future_id
                         and row.transport_id == summary.transport_id
                         and row.transport_direction_id
                         == summary.transport_direction_id)
        absent_covering = tuple(row for row in attempts
                                if row.producer_missing_sources)
        covering_failures = tuple(
            row for row in attempts
            if not row.producer_missing_sources
            and row.composite_effect_id is None
        )
        if absent_covering:
            row = min(absent_covering, key=lambda value: (
                len(value.producer_missing_sources),
                -len(value.producer_source_v_hit_cells),
                value.producer_id, value.disposition_id,
            ))
            producer_id = row.producer_id
            missing = row.producer_missing_sources
            shadow = row.producer_source_v_hit_cells
            reason = row.disposition
            source_disposition_id = row.disposition_id
        elif covering_failures:
            row = min(covering_failures, key=lambda value: (
                value.disposition, value.producer_id, value.disposition_id,
            ))
            producer_id = row.producer_id
            missing = summary.missing_transport_sources
            shadow = summary.missing_transport_v_hit_cells
            reason = row.disposition
            source_disposition_id = row.disposition_id
        else:
            _require(not summary.covering_producer_ids,
                     "static covering producer lacks a recorded attempt")
            producer_id = None
            missing = summary.missing_transport_sources
            shadow = summary.missing_transport_v_hit_cells
            reason = "no_frozen_producer_supplies_missing_sources"
            source_disposition_id = summary.summary_id
        return MissingInterfaceDisposition(
            "registered_direction_source_gap", summary.source_future_id,
            summary.transport_direction_id, summary.transport_id,
            producer_id, tuple(sorted(_term_id(row) for row in missing)),
            tuple(sorted(missing)), shadow, reason, source_disposition_id,
            summary.summary_id,
        )
    if composite:
        # A composite attempt without its complete static-coverage summary is
        # not sufficient evidence for a smallest-interface statement.
        raise Plan20SearchError(
            "tier-1 attempt ledger omitted its static coverage summary"
        )
    dispositions = tuple(getattr(effect_atlas, "dispositions", ()))
    # Raw signed transports have nonzero relative boundary.  Their missing
    # operands and support shadows are readiness diagnostics only, never a
    # coordinate missing-interface candidate.  Tier-1 rows above already
    # encode every lawful registered relative-exchange direction.
    holes = tuple(row for row in dispositions
                  if getattr(row, "operation_kind", None)
                  == "directed_relation"
                  and getattr(row, "missing_source_terms", ()))
    if holes:
        row = min(holes, key=lambda value: (
            len(value.missing_source_terms),
            0 if value.disposition == "one_companion_hole" else 1,
            -len(value.support_shadow_v_cells), value.operation_id,
            value.source_future_id, value.disposition_id,
        ))
        return MissingInterfaceDisposition(
            "literal_source_hole", row.source_future_id, row.operation_id,
            None,
            None, tuple(sorted(
                _term_id(term) for term in row.missing_source_terms
            )),
            tuple(sorted(row.missing_source_terms)),
            row.support_shadow_v_cells, row.disposition, row.disposition_id,
            None,
        )
    shadows = tuple(row for row in dispositions
                    if getattr(row, "operation_kind", None)
                    == "directed_relation"
                    and getattr(row, "support_shadow_v_cells", ()))
    if shadows:
        row = min(shadows, key=lambda value: (
            -len(value.support_shadow_v_cells), value.operation_id,
            value.source_future_id, value.disposition_id,
        ))
        return MissingInterfaceDisposition(
            "support_shadow_only", row.source_future_id, row.operation_id,
            None,
            None, (), (), row.support_shadow_v_cells, row.disposition,
            row.disposition_id, None,
        )
    return MissingInterfaceDisposition(
        "no_repair_in_frozen_alphabet", None, None, None, None, (), (), (),
        "complete census contains no exact repair and no typed source shadow",
        None, None,
    )


def _live_state_snapshot(state: object) -> ExactSearchSnapshot:
    """Recompute a strict snapshot from a live CoordinateState certificate."""

    coordinate = getattr(state, "coordinate_result", None) or state
    terms = tuple(getattr(coordinate, "terms", ()))
    _require(terms, "live selected-family state lost its exact terms")
    term_owners = tuple(sorted(
        (row.term_key, tuple(row.owners)) for row in terms
    ))
    boundary = tuple(getattr(coordinate, "boundary_entries", ()))
    from u3_plan18_cover import defect_profile
    profile = defect_profile(terms, boundary_entries=boundary)
    compact = getattr(coordinate, "defect", None)
    if compact is not None:
        _require(
            tuple(compact.v_cells) == tuple(profile.v_cells)
            and tuple(compact.u0_cells) == tuple(profile.u0_cells)
            and tuple(compact.u1_cells) == tuple(profile.u1_cells),
            "live compact defect differs from exact 729-cell replay",
        )
    future = getattr(coordinate, "future_id", None)
    if future is None:
        future = getattr(state, "result_future_id", None)
    certificate = getattr(coordinate, "state_id", future)
    from u3_anchor import fixed_anchor
    anchor_columns = frozenset(fixed_anchor().indices)
    anchor_payload = [
        [row.witness.term_sha256, list(row.owners)] for row in terms
        if row.witness.column in anchor_columns
    ]
    anchor_sha256 = stable_digest({
        "schema": "plan20_live_sealed_anchor_v1",
        "columns": sorted(anchor_columns), "live": anchor_payload,
    })
    flexible_sha256 = stable_digest({
        "schema": "plan20_live_flexible_trace_v1",
        "multiplicities": list(profile.flexible_multiplicities),
    })
    nonlinear_sha256 = stable_digest({
        "schema": "plan20_live_nonlinear_trace_v1",
        "residuals": [[row.numerator, row.denominator]
                      for row in profile.nonlinear_residuals],
    })
    return ExactSearchSnapshot(
        future, certificate, term_owners, boundary, anchor_sha256,
        tuple(profile.v_cells), tuple(profile.u0_cells),
        tuple(profile.u1_cells), flexible_sha256, nonlinear_sha256,
        int(getattr(coordinate, "peak_weight")),
        "M3" if not boundary else "M3_plus_BC",
    )


def _literal_operation_spec(operation: object, *, kind: str,
                            family_id: str,
                            action_id: str | None = None) -> MicroOperation:
    return MicroOperation(
        operation.operation_id, kind, family_id,
        tuple(row.term_key for row in operation.required_terms),
        tuple(row.term_key for row in operation.produced_terms),
        (), (), action_id,
    )


def _composite_operation_id(producer_id: str, transport_id: str) -> str:
    return stable_digest({
        "schema": "plan20_tier1_composite_operation_v1",
        "producer": producer_id, "transport": transport_id,
        "missing_source_supplied": True,
    })


def _composite_operation_spec(
    producer: object, transport: object, *, operation_id: str, family_id: str,
) -> MicroOperation:
    """Form the fixed equality behind a sequential producer/transport row."""

    coefficients: Counter[TermKey] = Counter()
    for term in producer.required_terms:
        coefficients[term.term_key] -= 1
    for term in producer.produced_terms:
        coefficients[term.term_key] += 1
    for term in transport.required_terms:
        coefficients[term.term_key] -= 1
    for term in transport.produced_terms:
        coefficients[term.term_key] += 1
    _require(all(value in {-1, 0, 1} for value in coefficients.values()),
             "tier-1 composite has a non-set-valued literal side")
    required = tuple(sorted(term for term, value in coefficients.items()
                            if value == -1))
    produced = tuple(sorted(term for term, value in coefficients.items()
                            if value == 1))
    return MicroOperation(
        operation_id, "selected_family", family_id, required, produced,
    )


def _source_provenance_ids(state: object) -> tuple[str, ...]:
    values = {getattr(state, "state_id")}
    for name in ("demand_ids", "teacher_ids", "interaction_ids", "path_ids"):
        values.update(getattr(state, name, ()))
    for step in getattr(state, "steps", ()):
        values.update(getattr(step, "operation_ids", ()))
        values.update(getattr(step, "interaction_ids", ()))
    return _canonical_ids(values)


@dataclass(frozen=True, slots=True)
class _LiveSelectedBundle:
    family: SelectedFamilyCertificate
    origins: tuple[MicroclosureOrigin, ...]
    selected_operations: tuple[MicroOperation, ...]
    closer_operations: tuple[MicroOperation, ...]
    critical_pairs: tuple[CriticalPairRow, ...]
    apply_operation: ApplyOperation = field(compare=False, repr=False)
    snapshot_state: SnapshotState = field(compare=False, repr=False,
                                          default=_live_state_snapshot)


def _compile_live_selected_bundle(component_campaign: object,
                                  effect_atlas: object,
                                  selected_candidate: object,
                                  maximum_weight: int) -> _LiveSelectedBundle:
    """Bind every exact incidence of one component/operation-orbit family."""

    _require(len(selected_candidate.component_ids) == 1,
             "one decorated family must belong to one explicit component")
    component_id = selected_candidate.component_ids[0]
    components = {row.component_id: row
                  for row in component_campaign.tied_components}
    _require(component_id in components,
             "selected family names an unknown explicit component")
    component = components[component_id]
    component_vertices = set(component.dag_vertex_ids)
    memberships = dict(effect_atlas.source_component_memberships)
    effects = {row.incidence_id: row for row in effect_atlas.effects}
    _require(len(effects) == len(effect_atlas.effects)
             and selected_candidate.best_effect_id in effects,
             "selected family lost or duplicated an exact effect")
    selected_effect_ids = _canonical_ids(selected_candidate.effect_ids)
    selected_effects = tuple(effects[row] for row in selected_effect_ids)
    operation_ids = _canonical_ids(selected_candidate.operation_ids)
    expected_effect_ids = {
        row.incidence_id for row in effect_atlas.effects
        if component_id in memberships.get(row.source_future_id, ())
        and row.operation_kind == selected_candidate.operation_kind
        and row.operation_id in set(operation_ids)
    }
    _require(
        set(selected_effect_ids) == expected_effect_ids
        and all(row.source_future_id in component_vertices
                and component_id in memberships.get(row.source_future_id, ())
                and row.operation_id in set(operation_ids)
                for row in selected_effects),
        "selected family omitted an exact applicable component incidence",
    )

    from u3_plan17_orbits import (
        derive_root_stabilizer, symmetry_id, transform_term_key,
    )
    from u3_plan19_context import transport_coordinate_state
    from u3_plan20_ports import apply_literal_operation, _state_view
    from u3_symmetry import U3Symmetry
    group = tuple(derive_root_stabilizer())
    action_by_id = {symmetry_id(element): element for element in group}
    _require(len(group) == getattr(component_campaign, "h_root_order")
             and tuple(sorted(action_by_id)) == component.hroot_action_ids,
             "selected family H_root order disagrees with component campaign")
    literal_operations = (
        *effect_atlas.foundation.relations,
        *effect_atlas.foundation.terminal_shelf,
    )
    literal_by_id = {row.operation_id: row for row in literal_operations}
    _require(len(literal_by_id) == len(literal_operations),
             "literal Plan-20 shelves collide")
    literal_by_sides = {
        (tuple(row.term_key for row in operation.required_terms),
         tuple(row.term_key for row in operation.produced_terms)):
        operation.operation_id for operation in literal_operations
    }
    _require(len(literal_by_sides) == len(literal_operations),
             "literal operation sides do not identify their operation")

    def literal_image(operation_id: str, element: object) -> str:
        operation = literal_by_id[operation_id]
        sides = (
            tuple(sorted(transform_term_key(row.term_key, element)
                         for row in operation.required_terms)),
            tuple(sorted(transform_term_key(row.term_key, element)
                         for row in operation.produced_terms)),
        )
        image = literal_by_sides.get(sides)
        _require(image is not None,
                 "literal H_root image left the frozen operation shelves")
        return image

    composite_parts: dict[str, tuple[str, str]] = {}
    for disposition in effect_atlas.tier1_composite_dispositions:
        if disposition.composite_effect_id is None:
            continue
        _require(disposition.transport_direction_id is not None,
                 "exact tier-1 effect lost its registered direction")
        operation_id = _composite_operation_id(
            disposition.producer_id, disposition.transport_direction_id,
        )
        old = composite_parts.setdefault(operation_id, (
            disposition.producer_id, disposition.transport_direction_id,
        ))
        _require(old == (disposition.producer_id,
                         disposition.transport_direction_id),
                 "one composite operation has two literal factorizations")
    # Some orbit images may have no applicable source in this component.  Its
    # exact producer/direction image still defines the selected alphabet.
    for operation_id, (producer_id, transport_id) in tuple(
            composite_parts.items()):
        if operation_id not in set(operation_ids):
            continue
        for element in group:
            producer_image = literal_image(producer_id, element)
            transport_image = literal_image(transport_id, element)
            image_id = _composite_operation_id(
                producer_image, transport_image,
            )
            old = composite_parts.setdefault(
                image_id, (producer_image, transport_image),
            )
            _require(old == (producer_image, transport_image),
                     "H_root composite image factorization is ambiguous")

    def operation_image(operation_id: str, element: object) -> str:
        if operation_id in literal_by_id:
            return literal_image(operation_id, element)
        _require(operation_id in composite_parts,
                 "selected operation has no literal composite factors")
        producer_id, transport_id = composite_parts[operation_id]
        return _composite_operation_id(
            literal_image(producer_id, element),
            literal_image(transport_id, element),
        )

    selected_specs = {}
    for operation_id in operation_ids:
        if operation_id in literal_by_id:
            spec = _literal_operation_spec(
                literal_by_id[operation_id], kind="selected_family",
                family_id=selected_candidate.decorated_family_id,
            )
        else:
            _require(operation_id in composite_parts,
                     "selected tier-1 orbit lacks its literal factors")
            producer_id, transport_id = composite_parts[operation_id]
            spec = _composite_operation_spec(
                literal_by_id[producer_id], literal_by_id[transport_id],
                operation_id=operation_id,
                family_id=selected_candidate.decorated_family_id,
            )
        selected_specs[operation_id] = spec
    operations = tuple(selected_specs[row] for row in operation_ids)

    state_by_future = {row.future_id: row for row in
                       component_campaign.global_replay.retained_states}
    _require(set(component_vertices) <= set(state_by_future),
             "selected component vertex left the global replay")
    precomputed: dict[tuple[str, str], object] = {}
    effect_signature: dict[tuple[str, str, str], list[str]] = defaultdict(list)
    seed_effects_by_source: dict[str, list[str]] = defaultdict(list)
    baseline_by_source: dict[str, tuple[int, ...]] = {}
    for exact_effect in selected_effects:
        source = state_by_future[exact_effect.source_future_id]
        result = (exact_effect.poststate.coordinate_result
                  or exact_effect.poststate)
        result_snapshot = _live_state_snapshot(result)
        _require(result_snapshot.algebraic_future_id
                 == exact_effect.result_future_id,
                 "selected incidence poststate future is stale")
        key = (exact_effect.source_future_id, exact_effect.operation_id)
        old_result = precomputed.setdefault(key, result)
        _require(_live_state_snapshot(old_result).algebraic_future_id
                 == exact_effect.result_future_id,
                 "one source/operation has two exact result futures")
        effect_signature[(exact_effect.source_future_id,
                          exact_effect.operation_id,
                          exact_effect.result_future_id)].append(
                              exact_effect.incidence_id)
        seed_effects_by_source[exact_effect.source_future_id].append(
            exact_effect.incidence_id)
        old_baseline = baseline_by_source.setdefault(
            exact_effect.source_future_id,
            tuple(exact_effect.source_v_cells),
        )
        _require(old_baseline == tuple(exact_effect.source_v_cells)
                 == _live_state_snapshot(source).v_cells,
                 "one origin source has inconsistent baseline V")

    action_rows = []
    action_image_rows = []
    for action_id, element in sorted(action_by_id.items()):
        images = []
        for operation_id in operation_ids:
            image_id = operation_image(operation_id, element)
            _require(image_id in set(operation_ids),
                     "selected operation orbit is not H_root-closed")
            images.append(image_id)
            action_image_rows.append((action_id, operation_id, image_id))
        _require(set(images) == set(operation_ids),
                 "one H_root action is not a permutation of the family")
        action_rows.append((action_id, tuple(sorted(images))))
        for effect in selected_effects:
            source_image, reason = transport_coordinate_state(
                state_by_future[effect.source_future_id], element,
                maximum_weight=maximum_weight,
            )
            result = effect.poststate.coordinate_result or effect.poststate
            result_image, result_reason = transport_coordinate_state(
                result, element, maximum_weight=maximum_weight,
            )
            _require(source_image is not None and reason == "applied"
                     and result_image is not None
                     and result_reason == "applied",
                     "H_root failed on an exact selected incidence")
            image_operation_id = operation_image(effect.operation_id, element)
            matches = effect_signature.get((
                source_image.future_id, image_operation_id,
                result_image.future_id,
            ), ())
            _require(len(matches) == 1,
                     "literal operation action failed incidence commutation")

    component_digest = stable_digest({
        "schema": "plan20_selected_component_binding_v3",
        "component": component.to_data(),
        "campaign_sha256": component_campaign.campaign_sha256,
        "selected_family_id": selected_candidate.decorated_family_id,
        "operation_action_image_rows": [list(row)
                                         for row in action_image_rows],
    })
    family = SelectedFamilyCertificate(
        component_id, selected_candidate.decorated_family_id,
        operation_ids, selected_effect_ids, component.hroot_action_ids,
        tuple(sorted(action_rows)), component_digest,
        tuple(sorted(action_image_rows)),
    )

    identity_action_id = symmetry_id(U3Symmetry.identity())
    origins = []
    for source_future_id in sorted(seed_effects_by_source):
        source = state_by_future[source_future_id]
        root_action_ids = tuple(sorted(set(getattr(source, "action_ids", ()))))
        if not root_action_ids:
            root_action_ids = (identity_action_id,)
        _require(set(root_action_ids) <= set(component.hroot_action_ids),
                 "component source carries an action outside H_root")
        origins.append(MicroclosureOrigin(
            source, source_future_id, component_id, root_action_ids,
            baseline_by_source[source_future_id],
            _canonical_ids(seed_effects_by_source[source_future_id]),
            _source_provenance_ids(source),
        ))
    _require({effect_id for origin in origins
              for effect_id in origin.seed_effect_ids}
             == set(selected_effect_ids),
             "origin annotations omitted a selected exact incidence")

    closer_literals = tuple(row for row in effect_atlas.foundation.relations
                            if row.operation_id not in set(family.operation_ids))
    closer_specs = tuple(_literal_operation_spec(
        row, kind="closer", family_id=row.family_id,
    ) for row in closer_literals)
    literal_apply = {row.operation_id: row for row in closer_literals}
    literal_apply.update({row.operation_id: literal_by_id[row.operation_id]
                          for row in operations
                          if row.operation_id in literal_by_id})

    def apply_live(state: object, operation: MicroOperation,
                   cap: int) -> tuple[object | None, str]:
        exact = precomputed.get((getattr(state, "future_id", None),
                                 operation.operation_id))
        if exact is not None:
            return exact, "applied"
        literal_operation = literal_apply.get(operation.operation_id)
        if literal_operation is None:
            return None, "exact_selected_occurrence_absent"
        effect, reason = apply_literal_operation(
            _state_view(state), literal_operation, maximum_weight=cap,
        )
        if effect is None:
            return None, reason
        result = effect.poststate.coordinate_result or effect.poststate
        return result, "applied"

    # Critical-pair rows use only literal accepted global ancestry edges.
    global_edge_by_id = {
        row.edge_id: row for row in component_campaign.global_replay.accepted_edges
    }
    _require(set(component.dag_edge_ids) <= set(global_edge_by_id),
             "selected component names a non-global ancestry edge")
    economy_edges = tuple(sorted((
        global_edge_by_id[edge_id] for edge_id in component.dag_edge_ids
        if global_edge_by_id[edge_id].result_future_id
        in set(component.endpoint_future_ids)
        and global_edge_by_id[edge_id].directed_relation_id
        in set(component.economy_operation_ids)
        and global_edge_by_id[edge_id].source_weight == 28
        and global_edge_by_id[edge_id].result_weight == 25
    ), key=lambda row: row.edge_id))
    _require(economy_edges
             and {row.result_future_id for row in economy_edges}
             == set(component.endpoint_future_ids),
             "selected component lost literal economy parents/endpoints")
    pairs = []
    for edge in economy_edges:
        _require(edge.source_future_id in state_by_future
                 and edge.result_future_id in state_by_future
                 and edge.directed_relation_id in literal_by_id,
                 "literal economy edge lost a global endpoint or operation")
        parent = state_by_future[edge.source_future_id]
        endpoint = state_by_future[edge.result_future_id]
        economy_literal = literal_by_id[edge.directed_relation_id]
        _require(tuple(row.term_key for row in economy_literal.required_terms)
                 == edge.required_terms
                 and tuple(row.term_key for row in economy_literal.produced_terms)
                 == edge.produced_terms,
                 "global economy edge sides differ from its literal relation")
        literal_apply[edge.directed_relation_id] = economy_literal
        economy = _literal_operation_spec(
            economy_literal, kind="economy",
            family_id=component.economy_family_id,
        )
        replayed_endpoint, reason = apply_live(
            parent, economy, maximum_weight,
        )
        _require(replayed_endpoint is not None and reason == "applied"
                 and _live_state_snapshot(replayed_endpoint).algebraic_future_id
                 == endpoint.future_id,
                 "literal economy edge does not replay its global endpoint")
        for repair in operations:
            pairs.append(classify_critical_pair(
                component_id=component_id, family=family,
                economy_edge_id=edge.edge_id, economy_operation=economy,
                repair_operation=repair, economy_source=parent,
                apply_operation=apply_live, snapshot_state=_live_state_snapshot,
                closing_operations=closer_specs,
                maximum_weight=maximum_weight,
            ))

    return _LiveSelectedBundle(
        family, tuple(sorted(origins, key=lambda row: row.origin_id)),
        operations, closer_specs,
        tuple(sorted(pairs, key=lambda row: row.pair_id)), apply_live,
        _live_state_snapshot,
    )


def compile_microclosure(component_campaign: object,
                         effect_atlas: object, *,
                         maximum_attempts: int = MAX_ATTEMPTS,
                         maximum_states: int = MAX_STATES,
                         maximum_weight: int = MAX_WEIGHT,
                         cursor: InclusiveMicroclosureCursor | None = None,
                         ) -> MicroclosureCampaign:
    """Compile the live Plan-20 microclosure or its complete no-family result.

    A positive atlas is saturated by transporting its complete exact source
    and result certificates under the derived ``H_root``.  No producer flag or
    support footprint is accepted in place of these transported applications.
    """

    candidates = tuple(getattr(effect_atlas, "candidate_families", ()))
    selected_id = getattr(effect_atlas, "selected_family_id", None)
    _require((selected_id is None) == (not candidates),
             "effect atlas selection disagrees with its eligible families")
    _require(_valid_id(getattr(component_campaign, "campaign_sha256", None))
             and _valid_id(getattr(effect_atlas, "atlas_sha256", None)),
             "live microclosure inputs lack exact campaign/atlas bindings")
    if not candidates:
        input_binding = stable_digest({
            "schema": "plan20_no_family_complete_census_binding_v1",
            "component_campaign_sha256": component_campaign.campaign_sha256,
            "effect_atlas_sha256": effect_atlas.atlas_sha256,
        })
        return MicroclosureCampaign(
            status="complete_no_eligible_family",
            selected_component_id=None, selected_family_id=None,
            family_certificate=None, critical_pairs=(), origins=(),
            retained_nodes=(), retained_rows=(), attempt_count=0,
            disposition_histogram=(), tradeoff_frontier=None,
            support_feasible_hooks=(),
            smallest_missing_interface=_smallest_missing_interface(effect_atlas),
            cursor=None,
            input_binding_sha256=input_binding,
        )
    selected = tuple(row for row in candidates
                     if row.decorated_family_id == selected_id)
    _require(len(selected) == 1 and selected[0] == candidates[0],
             "live selected family does not follow the frozen candidate order")
    bundle = _compile_live_selected_bundle(
        component_campaign, effect_atlas, selected[0], maximum_weight,
    )
    result = run_selected_family_microclosure(
        initial_states=tuple(row.state for row in bundle.origins),
        family=bundle.family, origins=bundle.origins,
        selected_operations=bundle.selected_operations,
        closer_operations=bundle.closer_operations,
        apply_operation=bundle.apply_operation,
        snapshot_state=bundle.snapshot_state,
        critical_pairs=bundle.critical_pairs,
        maximum_attempts=maximum_attempts, maximum_states=maximum_states,
        maximum_weight=maximum_weight, cursor=cursor,
    )
    live_binding = stable_digest({
        "schema": "plan20_live_selected_microclosure_binding_v1",
        "component_campaign_sha256": component_campaign.campaign_sha256,
        "effect_atlas_sha256": effect_atlas.atlas_sha256,
        "family_digest": bundle.family.family_digest,
    })
    return replace(result, input_binding_sha256=live_binding,
                   campaign_sha256="")


__all__ = [
    "ExactSearchSnapshot", "MicroOperation", "MicroclosureCampaign",
    "MicroclosureOrigin", "MissingInterfaceDisposition", "Plan20SearchError",
    "SelectedFamilyCertificate", "SupportFeasibleHook", "TradeoffFrontier",
    "classify_critical_pair", "compile_microclosure",
    "run_selected_family_microclosure",
]
