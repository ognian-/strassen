#!/usr/bin/env python3
"""Exact owner-coloured context states and replay for Plan 22.

This module is the single bridge between Plan 22's bounded route scheduler
and Plan 20's literal coordinate engine.  In particular, clients never need
Plan 20's private ``_state_view`` or ``_post_view`` helpers: source states and
accepted poststates are validated and advanced here, with the complete
729-cell profile, owner assignment, boundary, anchor, and future identity
replayed.

Open chart presentations are never accepted.  A chart item may enter only
through its closed external normal form, and the named repair has an explicit
preflight which rejects every live occurrence at column 61843.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from types import MappingProxyType
from typing import Iterable, Mapping, Sequence

from plan17_records import TermKey, TermWitness, term_sum
from u3_anchor import fixed_anchor
from u3_branch import stable_digest
from u3_plan18_cover import DefectProfile, TaggedTerm, defect_profile
from u3_plan20_ports import (
    ExactEffectRow,
    LiteralOperation,
    LiteralPostState,
    StateView,
    apply_literal_operation,
)
from u3_plan21_context import closed_candidate_from_operation
from u3_plan21_grammar import compile_named_bindings, witness_class


MAX_CONTEXT_OPERATIONS = 2
MAX_PEAK_WEIGHT = 32
REPAIR_COLLISION_COLUMN = 61_843


class Plan22ContextError(ValueError):
    """An exact state, operation, resource transition, or repair is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan22ContextError(message)


def _fraction_data(value: Fraction) -> list[int]:
    return [value.numerator, value.denominator]


def _profile_trace_sha256(profile: DefectProfile) -> str:
    return stable_digest({
        "schema": "plan20_full_defect_trace_v1",
        "input_binding": profile.input_binding,
        "incidence": list(profile.incidence_multiplicities),
        "flexible": list(profile.flexible_multiplicities),
        "residual": [_fraction_data(row)
                     for row in profile.nonlinear_residuals],
        "V": list(profile.v_cells),
        "U0": list(profile.u0_cells),
        "U1": list(profile.u1_cells),
    })


def _future_id(view: StateView, terms: Sequence[TaggedTerm]) -> str:
    return stable_digest({
        "schema": "plan19_algebraic_future_state_v1",
        "core": view.core_id,
        "lane": view.lane,
        "goal_pairs": [list(row) for row in view.goal_pairs],
        "boundary": [list(row) for row in view.boundary_entries],
        "terms": [[row.witness.term_sha256, list(row.owners)]
                  for row in terms],
        "sealed_anchor": list(sorted(fixed_anchor().indices)),
    })


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _sealed_anchor_map(
    terms: Sequence[TaggedTerm],
) -> dict[int, tuple[TermWitness, tuple[str, ...]]]:
    anchors = set(fixed_anchor().indices)
    return {
        row.witness.column: (row.witness, row.owners)
        for row in terms if row.witness.column in anchors
    }


def _profile_difference(
    old: Sequence[int], new: Sequence[int],
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    return (
        tuple(sorted(set(old) - set(new))),
        tuple(sorted(set(new) - set(old))),
    )


def _validated_view(
    *, future_id: object, state_id: object, core_id: object, lane: object,
    goal_pairs: Sequence[tuple[int, int]], boundary: Sequence[tuple[int, int]],
    terms: Sequence[TaggedTerm], peak_weight: object,
    claimed_profile: DefectProfile | None, claimed_trace: str | None,
    coordinate_state: object,
) -> StateView:
    rows = tuple(terms)
    boundary_entries = tuple(boundary)
    goals = tuple(goal_pairs)
    _require(
        rows and all(type(row) is TaggedTerm for row in rows)
        and rows == tuple(sorted(rows, key=lambda row: row.term_key))
        and len({row.term_key for row in rows}) == len(rows)
        and len({row.witness.column for row in rows}) == len(rows),
        "state terms are not canonical or repeat a TermKey/support column",
    )
    _require(
        _valid_id(future_id) and _valid_id(state_id)
        and type(core_id) is str and core_id
        and type(lane) is str and lane
        and type(peak_weight) is int and peak_weight >= len(rows),
        "state identity, lane, or peak is malformed",
    )
    profile = defect_profile(rows, boundary_entries=boundary_entries)
    trace = _profile_trace_sha256(profile)
    _require(
        (claimed_profile is None or claimed_profile == profile)
        and (claimed_trace is None or claimed_trace == trace),
        "state has a stale 729-cell profile or trace",
    )
    provisional = StateView(
        future_id, state_id, core_id, lane, goals, boundary_entries, rows,
        peak_weight, profile, trace, coordinate_state,
    )
    _require(
        _future_id(provisional, rows) == future_id,
        "state future ID does not bind witnesses and owners",
    )
    return provisional


def exact_state_view(state: object | StateView) -> StateView:
    """Publicly adapt a live exact state to a fully checked Plan-20 view."""

    if type(state) is StateView:
        return _validated_view(
            future_id=state.source_future_id,
            state_id=state.source_state_id,
            core_id=state.core_id, lane=state.lane,
            goal_pairs=state.goal_pairs,
            boundary=state.boundary_entries, terms=state.terms,
            peak_weight=state.peak_weight,
            claimed_profile=state.profile,
            claimed_trace=state.trace_sha256,
            coordinate_state=state.coordinate_state,
        )

    terms = tuple(getattr(state, "terms", ()))
    boundary = tuple(getattr(state, "boundary_entries", ()))
    compact = getattr(state, "defect", None)
    view = _validated_view(
        future_id=getattr(state, "future_id", None),
        state_id=getattr(state, "state_id",
                         getattr(state, "future_id", None)),
        core_id=getattr(state, "core_id", None),
        lane=getattr(state, "lane", None),
        goal_pairs=tuple(getattr(state, "goal_pairs", ())),
        boundary=boundary, terms=terms,
        peak_weight=getattr(state, "peak_weight", None),
        claimed_profile=None, claimed_trace=None,
        coordinate_state=state,
    )
    if compact is not None:
        _require(
            tuple(getattr(compact, "v_cells")) == view.profile.v_cells
            and tuple(getattr(compact, "u0_cells")) == view.profile.u0_cells
            and tuple(getattr(compact, "u1_cells")) == view.profile.u1_cells,
            "source compact defect disagrees with its 729-cell profile",
        )
    return view


def advance_exact_state(
    parent: object | StateView,
    accepted: ExactEffectRow | LiteralPostState,
) -> StateView:
    """Advance an exact state through an already accepted literal poststate.

    The adapter deliberately accepts only the rich Plan-20 effect/poststate
    types.  It does not accept a list of terms, a support set, or a claimed
    future ID.
    """

    view = exact_state_view(parent)
    effect: ExactEffectRow | None = None
    if type(accepted) is ExactEffectRow:
        effect = accepted
        _require(
            accepted.source_future_id == view.source_future_id,
            "effect source does not equal the parent exact future",
        )
        post = accepted.poststate
    else:
        _require(type(accepted) is LiteralPostState,
                 "state advance requires an accepted exact effect/poststate")
        post = accepted
    _require(
        type(post) is LiteralPostState,
        "accepted effect does not carry a literal poststate",
    )
    _require(
        post.source_future_id == view.source_future_id
        and post.boundary_entries == view.boundary_entries
        and post.terms
        and post.terms == tuple(sorted(post.terms,
                                       key=lambda row: row.term_key))
        and len({row.term_key for row in post.terms}) == len(post.terms)
        and len({row.witness.column for row in post.terms}) == len(post.terms),
        "accepted poststate does not preserve its exact parent context",
    )
    _require(
        term_sum(tuple(row.witness for row in post.terms))
        == term_sum(tuple(row.witness for row in view.terms)),
        "accepted poststate changes the exact tensor sum",
    )
    _require(
        _sealed_anchor_map(post.terms) == _sealed_anchor_map(view.terms),
        "accepted poststate changes a sealed anchor witness or owner",
    )
    profile = defect_profile(
        post.terms, boundary_entries=post.boundary_entries,
    )
    trace_sha256 = _profile_trace_sha256(profile)
    _require(
        profile == post.profile and trace_sha256 == post.trace_sha256,
        "accepted poststate has a stale 729-cell replay",
    )
    if effect is not None:
        repaired_v, damaged_v = _profile_difference(
            view.profile.v_cells, profile.v_cells,
        )
        repaired_u0, damaged_u0 = _profile_difference(
            view.profile.u0_cells, profile.u0_cells,
        )
        repaired_u1, damaged_u1 = _profile_difference(
            view.profile.u1_cells, profile.u1_cells,
        )
        trace = effect.cell_trace
        live_owners = {row.term_key: row.owners for row in view.terms}
        _require(
            set(effect.consumed_terms) <= set(live_owners),
            "accepted effect consumes an occurrence absent from its source",
        )
        expected_owner_assignment = tuple(
            (key, live_owners[key]) for key in effect.consumed_terms
        )
        _require(
            effect.result_future_id == post.result_future_id
            and effect.source_trace_sha256 == view.trace_sha256
            and effect.result_trace_sha256 == trace_sha256
            and effect.source_profile == view.profile
            and effect.source_v_cells == view.profile.v_cells
            and effect.result_v_cells == profile.v_cells
            and effect.repaired_v_cells == repaired_v
            and effect.damaged_v_cells == damaged_v
            and effect.source_u0_cells == view.profile.u0_cells
            and effect.result_u0_cells == profile.u0_cells
            and effect.repaired_u0_cells == repaired_u0
            and effect.damaged_u0_cells == damaged_u0
            and effect.source_u1_cells == view.profile.u1_cells
            and effect.result_u1_cells == profile.u1_cells
            and effect.repaired_u1_cells == repaired_u1
            and effect.damaged_u1_cells == damaged_u1
            and effect.source_weight == view.weight
            and effect.result_weight == len(post.terms)
            and effect.peak_weight == post.peak_weight
            and effect.owner_assignment == expected_owner_assignment
            and effect.effect_trace_id == trace.trace_id
            and trace.operation_id == effect.operation_id
            and trace.incidence_delta == tuple(
                new - old for old, new in zip(
                    view.profile.incidence_multiplicities,
                    profile.incidence_multiplicities,
                )
            )
            and trace.flexible_delta == tuple(
                new - old for old, new in zip(
                    view.profile.flexible_multiplicities,
                    profile.flexible_multiplicities,
                )
            )
            and trace.nonlinear_residual_delta == tuple(
                new - old for old, new in zip(
                    view.profile.nonlinear_residuals,
                    profile.nonlinear_residuals,
                )
            ),
            "accepted effect metadata does not bind its exact poststate",
        )
    expected_future = _future_id(view, post.terms)
    _require(
        expected_future == post.result_future_id,
        "accepted poststate future ID does not bind terms and owners",
    )
    coordinate = (
        post.coordinate_result
        if post.coordinate_result is not None else post
    )
    state_id = getattr(coordinate, "state_id", post.result_future_id)
    return _validated_view(
        future_id=post.result_future_id, state_id=state_id,
        core_id=view.core_id, lane=view.lane,
        goal_pairs=view.goal_pairs, boundary=view.boundary_entries,
        terms=post.terms, peak_weight=post.peak_weight,
        claimed_profile=profile, claimed_trace=trace_sha256,
        coordinate_state=coordinate,
    )


def _operation_id(value: object) -> str:
    for name in ("operation_id", "directed_id", "normal_form_id",
                 "production_id", "candidate_id"):
        identifier = getattr(value, name, None)
        if type(identifier) is str and identifier:
            return identifier
    raise Plan22ContextError("exact operation has no stable identifier")


def literal_context_operation(value: object) -> LiteralOperation:
    """Adapt a closed full-witness equality to a generic literal operation."""

    if type(value) is LiteralOperation:
        return value
    closed = closed_candidate_from_operation(value)
    source_operation_id = _operation_id(value)
    operation_id = (
        source_operation_id
        if len(source_operation_id) == 64
        and all(character in "0123456789abcdef"
                for character in source_operation_id)
        else stable_digest({
            "schema": "plan22_literal_context_operation_v1",
            "source_operation": source_operation_id,
            "required": [row.to_data() for row in closed.required_terms],
            "produced": [row.to_data() for row in closed.produced_terms],
        })
    )
    family_source = getattr(value, "relation_family_id", None)
    if family_source is None:
        family_source = getattr(value, "family_id", None)
    family_id = (
        family_source
        if type(family_source) is str and len(family_source) == 64
        else stable_digest({
            "schema": "plan22_literal_context_family_v1",
            "required_classes": [witness_class(row).to_data()
                                 for row in closed.required_terms],
            "produced_classes": [witness_class(row).to_data()
                                 for row in closed.produced_terms],
        })
    )
    return LiteralOperation(
        operation_id, "tier1_producer_transport_composite", family_id,
        closed.required_terms, closed.produced_terms,
        "plan22_closed_full_witness_context", None, value,
    )


def _state_key(
    view: StateView, remaining_resources: Sequence[str],
    used_resources: Sequence[str],
) -> str:
    return stable_digest({
        "schema": "plan22_owner_resource_state_v1",
        "future": view.source_future_id,
        "owners": [
            [row.witness.term_sha256, list(row.owners)] for row in view.terms
        ],
        "remaining_resources": list(remaining_resources),
        "used_resources": list(used_resources),
    })


@dataclass(frozen=True, slots=True)
class ExactContextState:
    """One exact state plus the route-local resource and path colours."""

    view: StateView = field(compare=False, repr=False)
    remaining_resource_ids: tuple[str, ...]
    used_resource_ids: tuple[str, ...]
    path_ids: tuple[str, ...]
    step_kinds: tuple[str, ...]
    context_operation_count: int
    macro_count: int
    chart_count: int
    repair_count: int
    state_key_id: str
    derivation_id: str

    def __post_init__(self) -> None:
        valid_kinds = {"context", "macro", "macro_member", "chart", "repair"}
        seen_macro = False
        macro_member_count = 0
        macro_members_well_formed = True
        for kind in self.step_kinds:
            if kind == "macro":
                seen_macro = True
            elif kind == "macro_member":
                macro_member_count += 1
                macro_members_well_formed &= seen_macro
        _require(
            type(self.view) is StateView
            and self.remaining_resource_ids
            == tuple(sorted(set(self.remaining_resource_ids)))
            and self.used_resource_ids
            == tuple(sorted(set(self.used_resource_ids)))
            and not (set(self.remaining_resource_ids)
                     & set(self.used_resource_ids))
            and len(self.path_ids) == len(self.step_kinds)
            and all(_valid_id(row) for row in self.path_ids)
            and set(self.step_kinds) <= valid_kinds
            and all(type(row) is int for row in (
                self.context_operation_count, self.macro_count,
                self.chart_count, self.repair_count,
            ))
            and self.context_operation_count
            == self.step_kinds.count("context") <= MAX_CONTEXT_OPERATIONS
            and self.macro_count == self.step_kinds.count("macro") <= 1
            and self.chart_count == self.step_kinds.count("chart") <= 1
            and self.repair_count == self.step_kinds.count("repair") <= 1
            and macro_member_count <= 1 and macro_members_well_formed
            and (not self.repair_count or self.step_kinds[-1] == "repair")
            and self.state_key_id == _state_key(
                self.view, self.remaining_resource_ids,
                self.used_resource_ids,
            )
            and self.derivation_id == stable_digest({
                "schema": "plan22_context_derivation_v1",
                "state_key": self.state_key_id,
                "path": list(self.path_ids),
                "step_kinds": list(self.step_kinds),
            }),
            "owner/resource context state or counters are malformed",
        )

    @classmethod
    def create(
        cls, state: object | StateView, *,
        remaining_resource_ids: Sequence[str] = (),
        used_resource_ids: Sequence[str] = (),
        path_ids: Sequence[str] = (),
        step_kinds: Sequence[str] = (),
        context_operation_count: int = 0,
        macro_count: int = 0,
        chart_count: int = 0,
        repair_count: int = 0,
    ) -> "ExactContextState":
        view = exact_state_view(state)
        remaining = tuple(sorted(set(remaining_resource_ids)))
        used = tuple(sorted(set(used_resource_ids)))
        paths = tuple(path_ids)
        kinds = tuple(step_kinds)
        key = _state_key(view, remaining, used)
        derivation = stable_digest({
            "schema": "plan22_context_derivation_v1",
            "state_key": key,
            "path": list(paths),
            "step_kinds": list(kinds),
        })
        return cls(
            view, remaining, used, paths, kinds,
            context_operation_count, macro_count, chart_count, repair_count,
            key, derivation,
        )

    @property
    def weight(self) -> int:
        return self.view.weight

    @property
    def peak_weight(self) -> int:
        return self.view.peak_weight

    @property
    def owner_assignment(self) -> tuple[tuple[TermKey, tuple[str, ...]], ...]:
        return tuple((row.term_key, row.owners) for row in self.view.terms)

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "state_key_id": self.state_key_id,
            "derivation_id": self.derivation_id,
            "future_id": self.view.source_future_id,
            "source_state_id": self.view.source_state_id,
            "weight": self.weight,
            "peak_weight": self.peak_weight,
            "V": list(self.view.profile.v_cells),
            "U0": list(self.view.profile.u0_cells),
            "U1": list(self.view.profile.u1_cells),
            "remaining_resource_ids": list(self.remaining_resource_ids),
            "used_resource_ids": list(self.used_resource_ids),
            "path_ids": list(self.path_ids),
            "step_kinds": list(self.step_kinds),
            "context_operation_count": self.context_operation_count,
            "macro_count": self.macro_count,
            "chart_count": self.chart_count,
            "repair_count": self.repair_count,
        }
        if include_terms:
            data["terms"] = [row.to_data() for row in self.view.terms]
        return data


@dataclass(frozen=True, slots=True)
class ContextTransition:
    operation_id: str
    step_kind: str
    reason: str
    before: ExactContextState = field(compare=False, repr=False)
    after: ExactContextState | None = field(compare=False, repr=False)
    effect: ExactEffectRow | None = field(compare=False, repr=False)
    missing_required_witness_ids: tuple[str, ...] = ()
    gauge_resolutions: tuple[tuple[str, str], ...] = ()

    @property
    def applied(self) -> bool:
        return self.reason == "applied" and self.after is not None

    def to_data(self, *, include_state: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "operation_id": self.operation_id,
            "step_kind": self.step_kind,
            "reason": self.reason,
            "applied": self.applied,
            "source_state_key_id": self.before.state_key_id,
            "result_state_key_id": (
                None if self.after is None else self.after.state_key_id
            ),
            "missing_required_witness_ids": list(
                self.missing_required_witness_ids
            ),
            "gauge_resolutions": [list(row) for row in self.gauge_resolutions],
        }
        if include_state:
            data["after"] = (
                None if self.after is None
                else self.after.to_data(include_terms=True)
            )
            data["effect"] = (
                None if self.effect is None
                else self.effect.to_data(include_terms=True)
            )
        return data


def _missing_witness_ids(
    state: ExactContextState, operation: LiteralOperation,
) -> tuple[str, ...]:
    live = {row.term_key: row for row in state.view.terms}
    missing = []
    for witness in operation.required_terms:
        row = live.get(witness.term_key)
        if row is None or row.witness != witness:
            missing.append(witness.term_sha256)
    return tuple(sorted(missing))


def _resolve_required_gauges(
    state: ExactContextState, operation: LiteralOperation,
) -> tuple[LiteralOperation, tuple[tuple[str, str], ...]]:
    """Resolve only gauge-equivalent required witnesses to live literals."""

    live = {row.term_key: row.witness for row in state.view.terms}
    required = []
    resolutions = []
    for witness in operation.required_terms:
        present = live.get(witness.term_key)
        if (present is not None and present != witness
                and witness_class(present) == witness_class(witness)):
            required.append(present)
            resolutions.append((witness.term_sha256, present.term_sha256))
        else:
            required.append(witness)
    if not resolutions:
        return operation, ()
    required_tuple = tuple(sorted(required, key=lambda row: row.term_key))
    resolution_id = stable_digest({
        "schema": "plan22_state_local_gauge_resolution_v1",
        "source_operation": operation.operation_id,
        "source_future": state.view.source_future_id,
        "required": [row.to_data() for row in required_tuple],
        "resolutions": [list(row) for row in resolutions],
    })
    resolved = LiteralOperation(
        resolution_id, "tier1_producer_transport_composite",
        operation.family_id, required_tuple, operation.produced_terms,
        "plan22_state_local_required_gauge_resolution",
        operation.goal_pair, operation,
    )
    return resolved, tuple(resolutions)


def apply_context_operation(
    state: ExactContextState,
    operation: object,
    *,
    step_kind: str,
    consume_resource_ids: Sequence[str] = (),
    maximum_context_operations: int = MAX_CONTEXT_OPERATIONS,
    maximum_peak_weight: int = MAX_PEAK_WEIGHT,
) -> ContextTransition:
    """Apply one closed equality while preserving route colours and caps."""

    _require(
        step_kind in {"context", "macro", "macro_member", "chart", "repair"}
        and 0 <= maximum_context_operations <= MAX_CONTEXT_OPERATIONS
        and 0 <= maximum_peak_weight <= MAX_PEAK_WEIGHT,
        "context transition caps or kind are outside Plan 22",
    )
    try:
        literal = literal_context_operation(operation)
    except (AttributeError, TypeError, ValueError) as exc:
        identifier = getattr(operation, "operation_id", "unresolved")
        return ContextTransition(
            str(identifier), step_kind, f"operation_rejected:{exc}",
            state, None, None,
        )
    literal, gauge_resolutions = _resolve_required_gauges(state, literal)
    context_count = state.context_operation_count + (step_kind == "context")
    macro_count = state.macro_count + (step_kind == "macro")
    chart_count = state.chart_count + (step_kind == "chart")
    repair_count = state.repair_count + (step_kind == "repair")
    if step_kind == "macro_member" and state.macro_count != 1:
        return ContextTransition(
            literal.operation_id, step_kind, "macro_member_without_path",
            state, None, None, (), gauge_resolutions,
        )
    if context_count > maximum_context_operations:
        return ContextTransition(
            literal.operation_id, step_kind, "context_operation_cap",
            state, None, None, (), gauge_resolutions,
        )
    if macro_count > 1 or chart_count > 1 or repair_count > 1:
        return ContextTransition(
            literal.operation_id, step_kind, f"{step_kind}_count_cap",
            state, None, None, (), gauge_resolutions,
        )
    resources = tuple(sorted(set(consume_resource_ids)))
    if len(resources) != len(tuple(consume_resource_ids)):
        return ContextTransition(
            literal.operation_id, step_kind, "duplicate_resource_request",
            state, None, None, (), gauge_resolutions,
        )
    if not set(resources) <= set(state.remaining_resource_ids):
        return ContextTransition(
            literal.operation_id, step_kind, "resource_not_available",
            state, None, None, (), gauge_resolutions,
        )
    effect, reason = apply_literal_operation(
        state.view, literal, maximum_weight=maximum_peak_weight,
    )
    if effect is None:
        return ContextTransition(
            literal.operation_id, step_kind, reason, state, None, None,
            _missing_witness_ids(state, literal), gauge_resolutions,
        )
    view = advance_exact_state(state.view, effect)
    remaining = tuple(sorted(
        set(state.remaining_resource_ids) - set(resources)
    ))
    used = tuple(sorted(set(state.used_resource_ids) | set(resources)))
    after = ExactContextState.create(
        view,
        remaining_resource_ids=remaining,
        used_resource_ids=used,
        path_ids=state.path_ids + (literal.operation_id,),
        step_kinds=state.step_kinds + (step_kind,),
        context_operation_count=context_count,
        macro_count=macro_count,
        chart_count=chart_count,
        repair_count=repair_count,
    )
    return ContextTransition(
        literal.operation_id, step_kind, "applied", state, after, effect,
        (), gauge_resolutions,
    )


@dataclass(frozen=True, slots=True)
class RepairBoundaryCheck:
    ok: bool
    reason: str
    t_owner_ids: tuple[str, ...]
    collision_witness_ids: tuple[str, ...]
    open_resource_ids: tuple[str, ...]

    def to_data(self) -> dict[str, object]:
        return {
            "ok": self.ok,
            "reason": self.reason,
            "T_owner_ids": list(self.t_owner_ids),
            "collision_witness_ids": list(self.collision_witness_ids),
            "open_resource_ids": list(self.open_resource_ids),
            "column_61843_clear": not self.collision_witness_ids,
        }


def check_repair_boundary(state: ExactContextState) -> RepairBoundaryCheck:
    """Check the named repair port before any repair operation is attempted."""

    bindings = compile_named_bindings()
    source = exact_state_view(bindings.source_state)
    live = {row.term_key: row for row in state.view.terms}
    t_row = live.get(bindings.T.term_key)
    t_owners = (
        () if t_row is None or t_row.witness != bindings.T else t_row.owners
    )
    collisions = tuple(sorted(
        row.witness.term_sha256 for row in state.view.terms
        if row.witness.column == REPAIR_COLLISION_COLUMN
    ))
    m_row = live.get(bindings.m.term_key)
    source_m = next(row for row in source.terms
                    if row.term_key == bindings.m.term_key)
    old_anchor = _sealed_anchor_map(source.terms)
    new_anchor = _sealed_anchor_map(state.view.terms)
    if not t_owners:
        reason = "named_T_absent_or_wrong_signing"
    elif collisions:
        reason = "live_repair_output_column_61843"
    elif m_row is None or (
        m_row.witness, m_row.owners
    ) != (source_m.witness, source_m.owners):
        reason = "named_m_owner_not_restored"
    elif state.remaining_resource_ids:
        reason = "open_chart_resources"
    elif state.view.boundary_entries != source.boundary_entries:
        reason = "open_boundary_changed"
    elif old_anchor != new_anchor:
        reason = "sealed_anchor_changed"
    elif state.view.goal_pairs != source.goal_pairs:
        reason = "goal_partition_changed"
    else:
        reason = "ready"
    return RepairBoundaryCheck(
        reason == "ready", reason, tuple(t_owners), collisions,
        state.remaining_resource_ids,
    )


def apply_named_repair(
    state: ExactContextState, *, maximum_peak_weight: int = MAX_PEAK_WEIGHT,
) -> ContextTransition:
    """Apply the registered repair only after the explicit port preflight."""

    check = check_repair_boundary(state)
    bindings = compile_named_bindings()
    registered = bindings.repair_direction
    if not check.ok:
        return ContextTransition(
            _operation_id(registered), "repair",
            f"repair_boundary:{check.reason}", state, None, None,
        )
    return apply_context_operation(
        state, registered, step_kind="repair",
        maximum_peak_weight=maximum_peak_weight,
    )


@dataclass(frozen=True, slots=True)
class ContextFoundation:
    source_state: ExactContextState
    interface_atlas: object = field(compare=False, repr=False)
    action_census: object = field(compare=False, repr=False)
    one_hole_x_items: tuple[object, ...] = field(compare=False, repr=False)
    two_hole_items: tuple[object, ...] = field(compare=False, repr=False)
    operation_by_id: Mapping[str, object] = field(compare=False, repr=False)
    macro_paths: tuple[object, ...] = field(compare=False, repr=False)
    direct_a_expansion_operation_id: str
    repair_operation_id: str
    foundation_id: str

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "schema": "plan22_context_foundation_v1",
            "foundation_id": self.foundation_id,
            "source_state": self.source_state.to_data(include_terms=False),
            "one_hole_X_item_count": len(self.one_hole_x_items),
            "two_hole_item_count": len(self.two_hole_items),
            "operation_count": len(self.operation_by_id),
            "macro_path_count": len(self.macro_paths),
            "direct_A_expansion_operation_id": (
                self.direct_a_expansion_operation_id
            ),
            "repair_operation_id": self.repair_operation_id,
            "action_full_port_lift_count": len(tuple(getattr(
                self.action_census, "full_port_lifts", (),
            ))),
        }
        if include_rows:
            data["operation_ids"] = sorted(self.operation_by_id)
            data["one_hole_X_item_ids"] = [
                _item_id(row) for row in self.one_hole_x_items
            ]
            data["two_hole_item_ids"] = [
                _item_id(row) for row in self.two_hole_items
            ]
        return data


def _item_id(value: object) -> str:
    for name in ("item_id", "chart_item_id", "abstract_item_id"):
        identifier = getattr(value, name, None)
        if type(identifier) is str:
            return identifier
    normal = getattr(value, "normal_form", None)
    identifier = getattr(normal, "normal_form_id", None)
    _require(type(identifier) is str, "chart item has no stable identifier")
    return identifier


def _role_witness(atlas: object, name: str) -> TermWitness:
    getter = getattr(atlas, "witness_for", None)
    _require(callable(getter), "interface atlas has no role-witness lookup")
    witness = getter(name)
    _require(type(witness) is TermWitness,
             f"interface role {name} has no literal witness")
    return witness


def _matching_operation(
    operations: Iterable[object], required: Sequence[TermWitness],
    produced: Sequence[TermWitness],
) -> object:
    wanted_required = tuple(sorted(required, key=lambda row: row.term_key))
    wanted_produced = tuple(sorted(produced, key=lambda row: row.term_key))
    matches = tuple(row for row in operations
                    if tuple(getattr(row, "required_terms", ()))
                    == wanted_required
                    and tuple(getattr(row, "produced_terms", ()))
                    == wanted_produced)
    _require(len(matches) == 1,
             "signed K4 direct-A expansion is not uniquely registered")
    return matches[0]


def compile_context_foundation(
    interface_atlas: object | None = None,
    action_census: object | None = None,
) -> ContextFoundation:
    """Bind the small Plan-22 interfaces to literal replay objects."""

    if interface_atlas is None:
        from u3_plan22_interfaces import compile_interface_atlas
        interface_atlas = compile_interface_atlas()
    if action_census is None:
        from u3_plan22_actions import compile_action_census
        action_census = compile_action_census()
    bindings = compile_named_bindings()
    source = ExactContextState.create(bindings.source_state)
    from u3_plan21_grammar import compile_zero_closures
    closures = compile_zero_closures()
    operations = {
        row.operation_id: row for row in closures.z2.operations
    }
    for collection_name in (
        "r1_consumers", "r2_suppliers", "clean_r2_suppliers",
        "a_plus_producers", "t_minus_producers",
    ):
        for row in tuple(getattr(interface_atlas, collection_name, ())):
            registry = getattr(row, "registry_object", None)
            if registry is not None:
                operations[_operation_id(registry)] = registry
    macro_context = getattr(interface_atlas, "signed_k4_context")
    macro = getattr(macro_context, "derived_critical_pair_macro")
    macro_paths = tuple(getattr(macro, "forward_paths"))
    A_plus = _role_witness(interface_atlas, "A_plus")
    X_plus = _role_witness(interface_atlas, "X_plus")
    R1_minus = _role_witness(interface_atlas, "R1_minus")
    direct = _matching_operation(
        operations.values(), (A_plus,), (X_plus, R1_minus),
    )
    operations[_operation_id(bindings.repair_direction)] = (
        bindings.repair_direction
    )
    one_hole = tuple(getattr(interface_atlas, "one_hole_x_items"))
    two_hole = tuple(getattr(interface_atlas, "two_hole_items"))
    payload = {
        "schema": "plan22_context_foundation_v1",
        "source_state_key": source.state_key_id,
        "interface_atlas": str(getattr(
            interface_atlas, "atlas_id",
            getattr(interface_atlas, "interface_atlas_id", "unbound"),
        )),
        "action_census": str(getattr(action_census, "census_id", "unbound")),
        "one_hole_X_item_ids": [_item_id(row) for row in one_hole],
        "two_hole_item_ids": [_item_id(row) for row in two_hole],
        "operation_ids": sorted(operations),
        "macro_path_ids": [str(getattr(row, "path_id"))
                           for row in macro_paths],
        "direct_A_expansion": _operation_id(direct),
        "repair": _operation_id(bindings.repair_direction),
    }
    return ContextFoundation(
        source, interface_atlas, action_census, one_hole, two_hole,
        MappingProxyType(dict(sorted(operations.items()))), macro_paths,
        _operation_id(direct), _operation_id(bindings.repair_direction),
        stable_digest(payload),
    )


__all__ = [
    "ContextFoundation", "ContextTransition", "ExactContextState",
    "MAX_CONTEXT_OPERATIONS", "MAX_PEAK_WEIGHT", "Plan22ContextError",
    "REPAIR_COLLISION_COLUMN", "RepairBoundaryCheck",
    "advance_exact_state", "apply_context_operation", "apply_named_repair",
    "check_repair_boundary", "compile_context_foundation",
    "exact_state_view", "literal_context_operation",
]
