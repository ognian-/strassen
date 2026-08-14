#!/usr/bin/env python3
"""Bounded deterministic J/C/B route scheduler for Plan 22.

The search space is a finite product of already compiled exact interfaces.
It is not a word-space BFS.  Every proposal names one of the three declared
templates, at most two contextual zero operations, at most one signed-K4
path, one closed chart item, and one repair.  Tensor-equal K4 paths remain
different proposals and exact owner/resource poststates remain different
retained states.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness
from u3_anchor import fixed_anchor
from u3_branch import stable_digest
from u3_plan22_context import (
    ContextFoundation,
    ContextTransition,
    ExactContextState,
    MAX_CONTEXT_OPERATIONS,
    MAX_PEAK_WEIGHT,
    Plan22ContextError,
    apply_context_operation,
    apply_named_repair,
    compile_context_foundation,
    literal_context_operation,
)


MAX_PROPOSALS = 50_000
MAX_RETAINED_STATES = 10_000
CUT_SCORE_COORDINATES = (
    "missing_prerequisite_count",
    "sealed_anchor_owner_damage",
    "protected_m_owner_loss",
    "damaged_old_V_count",
    "current_weight",
    "peak_weight",
)
POSITIVE_SCORE_COORDINATES = (
    "remaining_old_V_count",
    "negative_repaired_old_V_count",
    "damaged_old_V_count",
    "result_weight",
    "peak_weight",
)


def _caps_within_declared_box(
    maximum_proposals: object,
    maximum_retained_states: object,
    maximum_context_operations: object,
    maximum_peak_weight: object,
) -> bool:
    """Return whether four literal integer caps lie in the Plan-22 box."""

    values = (
        maximum_proposals, maximum_retained_states,
        maximum_context_operations, maximum_peak_weight,
    )
    return (
        all(type(value) is int for value in values)
        and 0 <= maximum_proposals <= MAX_PROPOSALS
        and 0 <= maximum_retained_states <= MAX_RETAINED_STATES
        and 0 <= maximum_context_operations <= MAX_CONTEXT_OPERATIONS
        and 0 <= maximum_peak_weight <= MAX_PEAK_WEIGHT
    )


class Plan22SearchError(ValueError):
    """A route template, replay, bound, or inclusive cursor is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan22SearchError(message)


def closed_target_state(state: object | None) -> bool:
    """Independently require a literal closed M3 decomposition.

    Support feasibility (``V`` empty) is only the first check.  Boundary,
    fixed-locus diagnostics, and all 729 Brent coefficients must also close.
    """

    if state is None:
        return False
    view = getattr(state, "view", None)
    profile = getattr(view, "profile", None)
    residuals = tuple(getattr(profile, "nonlinear_residuals", ()))
    if (
        view is None
        or profile is None
        or tuple(getattr(view, "boundary_entries", ()))
        or tuple(getattr(profile, "v_cells", ()))
        or tuple(getattr(profile, "u_c_cells", ()))
        or tuple(getattr(profile, "u0_cells", ()))
        or tuple(getattr(profile, "u1_cells", ()))
        or len(residuals) != 729
        or any(value != 0 for value in residuals)
    ):
        return False
    from brent import check_brent, matrix_multiplication_target
    from exact_linalg import Z
    from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm

    matrix_format = MatrixFormat(3, 3, 3)
    space = matrix_format.tensor_space(Z)
    try:
        decomposition = Decomposition(space, tuple(
            RankOneTerm(space, row.witness.factors) for row in view.terms
        ))
        return (
            decomposition.is_nonzero_presentation
            and check_brent(
                decomposition,
                matrix_multiplication_target(matrix_format, Z),
            ).valid
        )
    except (AttributeError, TypeError, ValueError):
        return False


def _item_id(value: object) -> str:
    for name in ("item_id", "chart_item_id", "abstract_item_id"):
        identifier = getattr(value, name, None)
        if type(identifier) is str:
            return identifier
    raise Plan22SearchError("chart item has no stable ID")


def _operation_id(value: object) -> str:
    for name in ("operation_id", "directed_id"):
        identifier = getattr(value, name, None)
        if type(identifier) is str:
            return identifier
    registry = getattr(value, "registry_object", None)
    if registry is not None:
        return _operation_id(registry)
    raise Plan22SearchError("interface operation has no stable ID")


def _row_operation_id(value: object) -> str:
    identifier = getattr(value, "operation_id", None)
    return identifier if type(identifier) is str else _operation_id(value)


def _chart_resource_ids(value: object) -> tuple[str, ...]:
    values = []
    for leaf in tuple(getattr(value, "leaf_resources", ())):
        values.extend(tuple(getattr(leaf, "resource_ids", ())))
    rows = tuple(sorted(set(values)))
    _require(len(rows) == len(values),
             "chart item reuses a leaf resource internally")
    return rows


@dataclass(frozen=True, slots=True)
class RouteProposal:
    template: str
    entrance_kind: str
    context_operation_ids: tuple[str, ...]
    context_order: tuple[int, ...]
    macro_path_id: str | None
    macro_operation_ids: tuple[str, ...]
    chart_item_id: str
    chart_kind: str
    chart_resource_ids: tuple[str, ...]
    proposal_id: str

    def __post_init__(self) -> None:
        shape_ok = (
            self.template == "J"
            and self.entrance_kind == "joint_macro"
            and len(self.context_operation_ids) == 1
            and self.context_order == (0,)
            and 1 <= len(self.macro_operation_ids) <= 2
            and self.macro_path_id is not None
            and self.chart_kind == "joint"
        ) or (
            self.template == "B"
            and self.entrance_kind == "T_R2_bypass"
            and 1 <= len(self.context_operation_ids) <= 2
            and self.context_order in {(0,), (0, 1), (1, 0)}
            and not self.macro_operation_ids
            and self.macro_path_id is None
            and self.chart_kind == "bypass"
        ) or (
            self.template == "C"
            and self.entrance_kind in {"direct_A", "T_m_macro"}
            and len(self.context_operation_ids) == 2
            and self.context_order == (0, 1)
            and 1 <= len(self.macro_operation_ids) <= 2
            and self.macro_path_id is not None
            and self.chart_kind == "one_hole_X"
        )
        _require(
            self.template in {"J", "C", "B"}
            and self.entrance_kind in {
                "joint_macro", "direct_A", "T_m_macro", "T_R2_bypass",
            }
            and 1 <= len(self.context_operation_ids) <= 2
            and sorted(self.context_order)
            == list(range(len(self.context_operation_ids)))
            and len(self.macro_operation_ids) <= 2
            and ((self.macro_operation_ids and self.macro_path_id is not None)
                 or (not self.macro_operation_ids
                     and self.macro_path_id is None))
            and self.chart_kind in {"joint", "one_hole_X", "bypass"}
            and self.chart_resource_ids
            == tuple(sorted(set(self.chart_resource_ids)))
            and shape_ok
            and self.proposal_id == stable_digest(self._payload()),
            "bounded route proposal is malformed",
        )

    @classmethod
    def create(
        cls, *, template: str, entrance_kind: str,
        context_operation_ids: Sequence[str], context_order: Sequence[int],
        macro_path_id: str | None, macro_operation_ids: Sequence[str],
        chart_item_id: str, chart_kind: str,
        chart_resource_ids: Sequence[str],
    ) -> "RouteProposal":
        values = (
            template, entrance_kind, tuple(context_operation_ids),
            tuple(context_order), macro_path_id, tuple(macro_operation_ids),
            chart_item_id, chart_kind,
            tuple(sorted(set(chart_resource_ids))),
        )
        payload = {
            "schema": "plan22_route_proposal_v1",
            "template": values[0], "entrance_kind": values[1],
            "context_operation_ids": list(values[2]),
            "context_order": list(values[3]),
            "macro_path_id": values[4],
            "macro_operation_ids": list(values[5]),
            "chart_item_id": values[6], "chart_kind": values[7],
            "chart_resource_ids": list(values[8]),
        }
        return cls(*values, stable_digest(payload))

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan22_route_proposal_v1",
            "template": self.template,
            "entrance_kind": self.entrance_kind,
            "context_operation_ids": list(self.context_operation_ids),
            "context_order": list(self.context_order),
            "macro_path_id": self.macro_path_id,
            "macro_operation_ids": list(self.macro_operation_ids),
            "chart_item_id": self.chart_item_id,
            "chart_kind": self.chart_kind,
            "chart_resource_ids": list(self.chart_resource_ids),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "proposal_id": self.proposal_id}


@dataclass(frozen=True, slots=True)
class RouteReplay:
    proposal_id: str
    template: str
    entrance_kind: str
    reason: str
    failed_stage: str | None
    transitions: tuple[ContextTransition, ...] = field(compare=False, repr=False)
    retained_state_key_ids: tuple[str, ...]
    missing_required_witness_ids: tuple[str, ...]
    repaired_old_v_cells: tuple[int, ...]
    damaged_v_cells: tuple[int, ...]
    result_weight: int | None
    peak_weight: int
    strict_old_v_repair: bool
    final_state: ExactContextState | None = field(compare=False, repr=False)
    replay_id: str = ""

    def __post_init__(self) -> None:
        payload = self._payload()
        _require(
            self.template in {"J", "C", "B"}
            and self.retained_state_key_ids
            == tuple(dict.fromkeys(self.retained_state_key_ids))
            and self.missing_required_witness_ids
            == tuple(sorted(set(self.missing_required_witness_ids)))
            and self.repaired_old_v_cells
            == tuple(sorted(set(self.repaired_old_v_cells)))
            and self.damaged_v_cells
            == tuple(sorted(set(self.damaged_v_cells)))
            and self.peak_weight <= MAX_PEAK_WEIGHT
            and self.replay_id == stable_digest(payload),
            "route replay summary is malformed",
        )

    @property
    def final_effect(self) -> object | None:
        """The accepted repair effect, when this is a complete route."""

        if not self.transitions or self.final_state is None:
            return None
        return self.transitions[-1].effect

    @property
    def effect(self) -> object | None:
        """Compatibility alias used by the post-hit coordinator."""

        return self.final_effect

    @property
    def closed_target(self) -> bool:
        return closed_target_state(self.final_state)

    @classmethod
    def create(
        cls, proposal: RouteProposal, transitions: Sequence[ContextTransition],
        *, reason: str, failed_stage: str | None,
        source: ExactContextState, final_state: ExactContextState | None,
        missing_required_witness_ids: Sequence[str] = (),
    ) -> "RouteReplay":
        applied_states = tuple(
            row.after for row in transitions if row.after is not None
        )
        retained = tuple(dict.fromkeys(
            row.state_key_id for row in applied_states
        ))
        final = final_state
        if final is None:
            repaired = damaged = ()
            result_weight = None
            peak = max((row.peak_weight for row in applied_states),
                       default=source.peak_weight)
            strict = False
        else:
            repaired = tuple(sorted(
                set(source.view.profile.v_cells)
                - set(final.view.profile.v_cells)
            ))
            damaged = tuple(sorted(
                set(final.view.profile.v_cells)
                - set(source.view.profile.v_cells)
            ))
            result_weight = final.weight
            peak = final.peak_weight
            from u3_plan21_grammar import compile_named_bindings
            bindings = compile_named_bindings()
            source_m = next(
                row for row in source.view.terms
                if row.term_key == bindings.m.term_key
            )
            final_m = next(
                (row for row in final.view.terms
                 if row.term_key == bindings.m.term_key), None,
            )
            strict = (
                bool(repaired) and final.repair_count == 1
                and final_m is not None
                and (final_m.witness, final_m.owners)
                == (source_m.witness, source_m.owners)
            )
        values = {
            "proposal_id": proposal.proposal_id,
            "template": proposal.template,
            "entrance_kind": proposal.entrance_kind,
            "reason": reason,
            "failed_stage": failed_stage,
            "transition_ids": [
                [row.operation_id, row.step_kind, row.reason]
                for row in transitions
            ],
            "retained_state_key_ids": list(retained),
            "missing_required_witness_ids": list(sorted(set(
                missing_required_witness_ids
            ))),
            "repaired_old_V": list(repaired),
            "damaged_V": list(damaged),
            "result_weight": result_weight,
            "peak_weight": peak,
            "strict_old_V_repair": strict,
            "final_state_key_id": (
                None if final is None else final.state_key_id
            ),
        }
        return cls(
            proposal.proposal_id, proposal.template,
            proposal.entrance_kind, reason, failed_stage,
            tuple(transitions), retained,
            tuple(sorted(set(missing_required_witness_ids))),
            repaired, damaged, result_weight, peak, strict, final,
            stable_digest({"schema": "plan22_route_replay_v1", **values}),
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan22_route_replay_v1",
            "proposal_id": self.proposal_id,
            "template": self.template,
            "entrance_kind": self.entrance_kind,
            "reason": self.reason,
            "failed_stage": self.failed_stage,
            "transition_ids": [
                [row.operation_id, row.step_kind, row.reason]
                for row in self.transitions
            ],
            "retained_state_key_ids": list(self.retained_state_key_ids),
            "missing_required_witness_ids": list(
                self.missing_required_witness_ids
            ),
            "repaired_old_V": list(self.repaired_old_v_cells),
            "damaged_V": list(self.damaged_v_cells),
            "result_weight": self.result_weight,
            "peak_weight": self.peak_weight,
            "strict_old_V_repair": self.strict_old_v_repair,
            "final_state_key_id": (
                None if self.final_state is None
                else self.final_state.state_key_id
            ),
        }

    def to_data(self, *, include_transitions: bool = False) -> dict[str, object]:
        data = {**self._payload(), "replay_id": self.replay_id}
        data["closed_target"] = (
            self.closed_target if self.strict_old_v_repair else False
        )
        if include_transitions:
            data["transitions"] = [row.to_data(include_state=False)
                                   for row in self.transitions]
        return data


@dataclass(frozen=True, slots=True)
class RouteCursor:
    foundation_id: str
    schedule_sha256: str
    next_proposal_index: int
    next_proposal_id: str
    next_proposal_payload: tuple[tuple[str, object], ...]
    processed_proposal_count: int
    processed_prefix_sha256: str
    retained_state_count: int
    retained_state_sha256: str
    maximum_proposals: int
    maximum_retained_states: int
    maximum_context_operations: int
    maximum_peak_weight: int
    stop_reason: str
    cursor_id: str

    def __post_init__(self) -> None:
        _require(
            type(self.next_proposal_index) is int
            and type(self.processed_proposal_count) is int
            and type(self.retained_state_count) is int
            and 0 <= self.next_proposal_index
            == self.processed_proposal_count
            and 0 <= self.retained_state_count
            and _caps_within_declared_box(
                self.maximum_proposals, self.maximum_retained_states,
                self.maximum_context_operations, self.maximum_peak_weight,
            )
            and self.processed_proposal_count <= self.maximum_proposals
            and self.retained_state_count <= self.maximum_retained_states
            and (
                self.stop_reason != "maximum_proposals"
                or self.processed_proposal_count == self.maximum_proposals
            )
            and self.stop_reason in {
                "maximum_proposals", "maximum_retained_states",
            }
            and self.cursor_id == stable_digest(self._payload()),
            "inclusive route cursor is malformed",
        )

    @classmethod
    def create(
        cls, foundation_id: str, schedule_sha256: str,
        next_index: int, proposal: RouteProposal,
        processed_ids: Sequence[str], retained_ids: Sequence[str],
        *, maximum_proposals: int, maximum_retained_states: int,
        maximum_context_operations: int, maximum_peak_weight: int,
        stop_reason: str,
    ) -> "RouteCursor":
        prefix = stable_digest(list(processed_ids))
        retained = stable_digest(sorted(set(retained_ids)))
        proposal_payload = tuple(sorted(proposal.to_data().items()))
        values = (
            foundation_id, schedule_sha256, next_index,
            proposal.proposal_id, proposal_payload, len(processed_ids),
            prefix, len(set(retained_ids)), retained, maximum_proposals,
            maximum_retained_states, maximum_context_operations,
            maximum_peak_weight, stop_reason,
        )
        payload = {
            "schema": "plan22_inclusive_route_cursor_v1",
            "foundation_id": values[0],
            "schedule_sha256": values[1],
            "next_proposal_index": values[2],
            "next_proposal_id": values[3],
            "next_proposal_payload": dict(values[4]),
            "processed_proposal_count": values[5],
            "processed_prefix_sha256": values[6],
            "retained_state_count": values[7],
            "retained_state_sha256": values[8],
            "maximum_proposals": values[9],
            "maximum_retained_states": values[10],
            "maximum_context_operations": values[11],
            "maximum_peak_weight": values[12],
            "stop_reason": values[13],
        }
        return cls(*values, stable_digest(payload))

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan22_inclusive_route_cursor_v1",
            "foundation_id": self.foundation_id,
            "schedule_sha256": self.schedule_sha256,
            "next_proposal_index": self.next_proposal_index,
            "next_proposal_id": self.next_proposal_id,
            "next_proposal_payload": dict(self.next_proposal_payload),
            "processed_proposal_count": self.processed_proposal_count,
            "processed_prefix_sha256": self.processed_prefix_sha256,
            "retained_state_count": self.retained_state_count,
            "retained_state_sha256": self.retained_state_sha256,
            "maximum_proposals": self.maximum_proposals,
            "maximum_retained_states": self.maximum_retained_states,
            "maximum_context_operations": self.maximum_context_operations,
            "maximum_peak_weight": self.maximum_peak_weight,
            "stop_reason": self.stop_reason,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "cursor_id": self.cursor_id}


def _rows(values: Iterable[object], direction: str) -> tuple[object, ...]:
    return tuple(sorted(
        (row for row in values
         if getattr(row, "direction", direction) == direction),
        key=_row_operation_id,
    ))


def _proposal_schedule(foundation: ContextFoundation) -> tuple[RouteProposal, ...]:
    atlas = foundation.interface_atlas
    t_producers = _rows(getattr(atlas, "t_minus_producers", ()), "producer")
    a_producers = _rows(getattr(atlas, "a_plus_producers", ()), "producer")
    r1_consumers = _rows(getattr(atlas, "r1_consumers", ()), "consumer")
    r2_suppliers = _rows(getattr(atlas, "clean_r2_suppliers", ()), "producer")
    joint_items = tuple(sorted(getattr(atlas, "joint_x_r1_items", ()),
                               key=_item_id))
    bypass_items = tuple(sorted(getattr(atlas, "bypass_t_r2_items", ()),
                                key=_item_id))
    one_hole = tuple(sorted(foundation.one_hole_x_items, key=_item_id))
    proposals = []

    # J: the empty expected join remains executable if the live atlas changes.
    for entrance in t_producers:
        for path in foundation.macro_paths:
            for chart in joint_items:
                proposals.append(RouteProposal.create(
                    template="J", entrance_kind="joint_macro",
                    context_operation_ids=(_row_operation_id(entrance),),
                    context_order=(0,),
                    macro_path_id=getattr(path, "path_id"),
                    macro_operation_ids=getattr(path, "operation_ids"),
                    chart_item_id=_item_id(chart), chart_kind="joint",
                    chart_resource_ids=_chart_resource_ids(chart),
                ))

    # Schedule order is only deterministic presentation order.  Scientific
    # cut ranking is performed later from exact failed poststates.
    for entrance in t_producers:
        for supplier in r2_suppliers:
            entrance_id = _row_operation_id(entrance)
            supplier_id = _row_operation_id(supplier)
            operation_ids = (
                (entrance_id,) if entrance_id == supplier_id
                else (entrance_id, supplier_id)
            )
            orders = ((0,),) if len(operation_ids) == 1 else (
                (0, 1), (1, 0),
            )
            for order in orders:
                for chart in bypass_items:
                    proposals.append(RouteProposal.create(
                        template="B", entrance_kind="T_R2_bypass",
                        context_operation_ids=operation_ids,
                        context_order=order, macro_path_id=None,
                        macro_operation_ids=(),
                        chart_item_id=_item_id(chart), chart_kind="bypass",
                        chart_resource_ids=_chart_resource_ids(chart),
                    ))

    direct_macro = (foundation.direct_a_expansion_operation_id,)
    direct_path_id = stable_digest({
        "schema": "plan22_direct_A_path_v1",
        "operations": list(direct_macro),
    })
    for entrance in a_producers:
        for consumer in r1_consumers:
            for chart in one_hole:
                proposals.append(RouteProposal.create(
                    template="C", entrance_kind="direct_A",
                    context_operation_ids=(
                        _row_operation_id(entrance),
                        _row_operation_id(consumer),
                    ),
                    context_order=(0, 1), macro_path_id=direct_path_id,
                    macro_operation_ids=direct_macro,
                    chart_item_id=_item_id(chart), chart_kind="one_hole_X",
                    chart_resource_ids=_chart_resource_ids(chart),
                ))
    for entrance in t_producers:
        for consumer in r1_consumers:
            for path in foundation.macro_paths:
                for chart in one_hole:
                    proposals.append(RouteProposal.create(
                        template="C", entrance_kind="T_m_macro",
                        context_operation_ids=(
                            _row_operation_id(entrance),
                            _row_operation_id(consumer),
                        ),
                        context_order=(0, 1),
                        macro_path_id=getattr(path, "path_id"),
                        macro_operation_ids=getattr(path, "operation_ids"),
                        chart_item_id=_item_id(chart),
                        chart_kind="one_hole_X",
                        chart_resource_ids=_chart_resource_ids(chart),
                    ))
    priority = {"J": 0, "C": 1, "B": 2}
    return tuple(sorted(proposals, key=lambda row: (
        priority[row.template], row.proposal_id,
    )))


def _chart_by_id(foundation: ContextFoundation) -> Mapping[str, object]:
    return {
        _item_id(row): row for row in (
            foundation.one_hole_x_items + foundation.two_hole_items
        )
    }


def _known_inverse_loop(
    foundation: ContextFoundation, operation_id: str,
) -> bool:
    atlas = foundation.interface_atlas
    operation = foundation.operation_by_id[operation_id]
    X = atlas.witness_for("X_plus")
    R1 = atlas.witness_for("R1_minus")
    A = atlas.witness_for("A_plus")
    return (
        tuple(getattr(operation, "required_terms", ()))
        == tuple(sorted((X, R1), key=lambda row: row.term_key))
        and tuple(getattr(operation, "produced_terms", ())) == (A,)
    )


def _normalized_external_sides(
    values: Sequence[object],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    required: Counter[TermWitness] = Counter()
    produced: Counter[TermWitness] = Counter()
    for value in values:
        operation = literal_context_operation(value)
        required.update(operation.required_terms)
        produced.update(operation.produced_terms)
    common = required & produced
    required.subtract(common)
    produced.subtract(common)
    key = lambda row: (row.term_key, row.factors, row.term_sha256)
    return (
        tuple(sorted(required.elements(), key=key)),
        tuple(sorted(produced.elements(), key=key)),
    )


def _bypass_is_one_hole_alias(
    foundation: ContextFoundation, proposal: RouteProposal,
    chart: object,
) -> bool:
    """Detect the shared ``X -> {T-,R2+}`` inverse-padding control."""

    if proposal.template != "B" or len(proposal.context_operation_ids) != 1:
        return False
    supplier = foundation.operation_by_id[
        proposal.context_operation_ids[0]
    ]
    composed = _normalized_external_sides((
        supplier, getattr(chart, "normal_form"),
    ))
    known = {
        _normalized_external_sides((getattr(row, "normal_form"),))
        for row in foundation.one_hole_x_items
    }
    return composed in known


def _shared_bypass_requires_x(
    foundation: ContextFoundation, proposal: RouteProposal,
) -> bool:
    if proposal.template != "B" or len(proposal.context_operation_ids) != 1:
        return False
    operation = literal_context_operation(
        foundation.operation_by_id[proposal.context_operation_ids[0]]
    )
    X = foundation.interface_atlas.witness_for("X_plus")
    return X in operation.required_terms


def _replay_proposal(
    foundation: ContextFoundation, proposal: RouteProposal, *,
    maximum_context_operations: int, maximum_peak_weight: int,
) -> RouteReplay:
    state = ExactContextState.create(
        foundation.source_state.view,
        remaining_resource_ids=proposal.chart_resource_ids,
    )
    source = state
    transitions: list[ContextTransition] = []
    operations = foundation.operation_by_id
    chart = _chart_by_id(foundation)[proposal.chart_item_id]

    if _bypass_is_one_hole_alias(foundation, proposal, chart):
        return RouteReplay.create(
            proposal, (), reason="known_one_hole_inverse_padding_alias",
            failed_stage="bypass_alias_control", source=source,
            final_state=None,
        )
    if _shared_bypass_requires_x(foundation, proposal):
        return RouteReplay.create(
            proposal, (), reason="joint_supplier_requires_X_control",
            failed_stage="bypass_X_dependency_control", source=source,
            final_state=None,
        )

    def apply(operation_id: str, kind: str,
              resources: Sequence[str] = ()) -> bool:
        nonlocal state
        transition = apply_context_operation(
            state, operations[operation_id], step_kind=kind,
            consume_resource_ids=resources,
            maximum_context_operations=maximum_context_operations,
            maximum_peak_weight=maximum_peak_weight,
        )
        transitions.append(transition)
        if transition.after is not None:
            state = transition.after
            return True
        return False

    def blocked(stage: str) -> RouteReplay:
        last = transitions[-1]
        return RouteReplay.create(
            proposal, transitions, reason=last.reason, failed_stage=stage,
            source=source, final_state=None,
            missing_required_witness_ids=last.missing_required_witness_ids,
        )

    # The first contextual operation is the entrance in C/J.  In B the
    # explicit order is retained because one supplier may ground the other.
    if proposal.template == "B":
        for position in proposal.context_order:
            if not apply(proposal.context_operation_ids[position], "context"):
                return blocked(f"context:{position}")
    else:
        if not apply(proposal.context_operation_ids[0], "context"):
            return blocked("entrance")

    # One macro path may contain two literal face operations.  The second is
    # a macro member, not a second macro for cap accounting.
    for index, operation_id in enumerate(proposal.macro_operation_ids):
        if not apply(operation_id, "macro" if index == 0 else "macro_member"):
            return blocked(f"macro:{index}")

    if proposal.template == "C":
        consumer_id = proposal.context_operation_ids[1]
        if _known_inverse_loop(foundation, consumer_id):
            return RouteReplay.create(
                proposal, transitions, reason="known_left_face_inverse_loop",
                failed_stage="R1_absorption", source=source,
                final_state=None,
            )
        if not apply(consumer_id, "context"):
            return blocked("R1_absorption")

    # Chart normal forms are closed exact equalities.  Their leaf resources
    # are consumed atomically here; no raw open leaf reaches coordinates.
    chart_transition = apply_context_operation(
        state, getattr(chart, "normal_form"), step_kind="chart",
        consume_resource_ids=proposal.chart_resource_ids,
        maximum_context_operations=maximum_context_operations,
        maximum_peak_weight=maximum_peak_weight,
    )
    transitions.append(chart_transition)
    if chart_transition.after is None:
        return blocked("chart")
    state = chart_transition.after

    repair = apply_named_repair(
        state, maximum_peak_weight=maximum_peak_weight,
    )
    transitions.append(repair)
    if repair.after is None:
        return blocked("repair")
    state = repair.after
    return RouteReplay.create(
        proposal, transitions, reason="applied", failed_stage=None,
        source=source, final_state=state,
    )


def _failed_operation_id(
    proposal: RouteProposal, failed_stage: str | None,
) -> str | None:
    """Resolve a failed route stage to its literal operation or chart ID."""

    stage = failed_stage or ""
    if stage == "entrance":
        return proposal.context_operation_ids[0]
    if stage == "R1_absorption":
        return proposal.context_operation_ids[1]
    if stage.startswith("context:"):
        return proposal.context_operation_ids[int(stage.split(":")[1])]
    if stage.startswith("macro:"):
        return proposal.macro_operation_ids[int(stage.split(":")[1])]
    if stage == "chart":
        return proposal.chart_item_id
    return None


def _literal_cut_kind(
    foundation: ContextFoundation, proposal: RouteProposal,
    failed_stage: str | None,
) -> str:
    """Name a prerequisite cut from its typed lane and failed operation."""

    stage = failed_stage or ""
    if proposal.template == "B":
        failed = _failed_operation_id(proposal, stage)
        t_ids = {
            _row_operation_id(row) for row in _rows(
                getattr(foundation.interface_atlas,
                        "t_minus_producers", ()), "producer",
            )
        }
        if stage.startswith("context:"):
            return ("T_minus_entrance" if failed in t_ids
                    else "clean_R2_plus_supplier")
        return "T_minus_R2_plus_joint_context"
    if stage == "entrance":
        return ("A_plus_entrance" if proposal.entrance_kind == "direct_A"
                else "T_minus_entrance")
    if stage == "R1_absorption":
        return "R1_minus_absorption"
    return "signed_K4_or_X_chart_context"


def _co_minimal_cut_groups(
    foundation: ContextFoundation, proposals: Sequence[RouteProposal],
    replays: Sequence[RouteReplay], tied_proposal_ids: Sequence[str],
) -> tuple[dict[str, object], ...]:
    """Quotient equal-score presentations by literal failed cut data."""

    tied = set(tied_proposal_ids)
    proposal_by_id = {row.proposal_id: row for row in proposals}
    grouped: dict[
        tuple[str, str, tuple[str, ...]], list[tuple[RouteProposal, RouteReplay]]
    ] = {}
    for replay in replays:
        if replay.proposal_id not in tied:
            continue
        proposal = proposal_by_id[replay.proposal_id]
        operation = _failed_operation_id(proposal, replay.failed_stage)
        _require(operation is not None and replay.missing_required_witness_ids,
                 "co-minimal prerequisite cut has no literal failed operation")
        kind = _literal_cut_kind(
            foundation, proposal, replay.failed_stage,
        )
        key = (kind, operation, replay.missing_required_witness_ids)
        grouped.setdefault(key, []).append((proposal, replay))

    rows = []
    for (kind, operation, witnesses), members in sorted(grouped.items()):
        embeddings = Counter(
            (proposal.template, proposal.entrance_kind,
             str(replay.failed_stage))
            for proposal, replay in members
        )
        payload: dict[str, object] = {
            "schema": "plan22_co_minimal_literal_cut_v1",
            "kind": kind,
            "operation_id": operation,
            "witness_ids": list(witnesses),
            "proposal_count": len(members),
            "proposal_ids": sorted(
                proposal.proposal_id for proposal, _ in members
            ),
            "embeddings": [
                {
                    "template": template,
                    "entrance_kind": entrance_kind,
                    "failed_stage": failed_stage,
                    "proposal_count": count,
                }
                for (template, entrance_kind, failed_stage), count
                in sorted(embeddings.items())
            ],
        }
        rows.append({**payload, "cut_id": stable_digest(payload)})
    return tuple(rows)


@dataclass(frozen=True, slots=True)
class RouteCampaignResult:
    foundation: ContextFoundation = field(compare=False, repr=False)
    proposals: tuple[RouteProposal, ...]
    processed_proposal_ids: tuple[str, ...]
    replays: tuple[RouteReplay, ...]
    retained_states: tuple[ExactContextState, ...] = field(compare=False, repr=False)
    outcome_counts: tuple[tuple[str, int], ...]
    cursor: RouteCursor | None
    selected_route: RouteReplay | None = field(compare=False, repr=False)
    decision: str
    next_cut_witness_ids: tuple[str, ...]
    selected_cut_kind: str | None
    selected_cut_proposal_id: str | None
    selected_cut_failed_stage: str | None
    selected_cut_score: tuple[int, ...] | None
    selected_cut_tied_proposal_ids: tuple[str, ...]
    selected_route_score: tuple[int, ...] | None
    selected_route_tied_replay_ids: tuple[str, ...]
    action_full_port_lift_count: int
    action_minimum_damage_row_ids: tuple[str, ...]
    maximum_proposals: int
    maximum_retained_states: int
    maximum_context_operations: int
    maximum_peak_weight: int
    campaign_id: str

    @property
    def complete(self) -> bool:
        return self.cursor is None

    @property
    def selected_cut_operation_id(self) -> str | None:
        if self.selected_cut_proposal_id is None:
            return None
        proposal = next(
            row for row in self.proposals
            if row.proposal_id == self.selected_cut_proposal_id
        )
        return _failed_operation_id(proposal, self.selected_cut_failed_stage)

    @property
    def co_minimal_cut_groups(self) -> tuple[dict[str, object], ...]:
        return _co_minimal_cut_groups(
            self.foundation, self.proposals, self.replays,
            self.selected_cut_tied_proposal_ids,
        )

    @property
    def selected_cut_group_id(self) -> str | None:
        selected = self.selected_cut_proposal_id
        if selected is None:
            return None
        matches = tuple(
            str(row["cut_id"]) for row in self.co_minimal_cut_groups
            if selected in row["proposal_ids"]
        )
        _require(len(matches) == 1,
                 "selected prerequisite presentation has no unique cut group")
        return matches[0]

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        cut_groups = self.co_minimal_cut_groups
        data: dict[str, object] = {
            "schema": "plan22_route_campaign_v1",
            "campaign_id": self.campaign_id,
            "foundation_id": self.foundation.foundation_id,
            "complete": self.complete,
            "proposal_count": len(self.proposals),
            "processed_proposal_count": len(self.processed_proposal_ids),
            "replay_count": len(self.replays),
            "retained_state_count": len(self.retained_states),
            "outcome_counts": dict(self.outcome_counts),
            "cursor": None if self.cursor is None else self.cursor.to_data(),
            "selected_route_id": (
                None if self.selected_route is None
                else self.selected_route.replay_id
            ),
            "selected_route_score": (
                None if self.selected_route_score is None
                else list(self.selected_route_score)
            ),
            "selected_route_score_coordinates": list(
                POSITIVE_SCORE_COORDINATES
            ),
            "selected_route_scientific_tie_count": len(
                self.selected_route_tied_replay_ids
            ),
            "selected_route_scientific_tie_ids_sha256": stable_digest(
                list(self.selected_route_tied_replay_ids)
            ),
            "selected_route_tied_replay_ids": list(
                self.selected_route_tied_replay_ids
            ),
            "strict_old_V_repair_count": sum(
                row.strict_old_v_repair for row in self.replays
            ),
            "repair_boundary_61843_rejection_count": sum(
                row.reason == "repair_boundary:live_repair_output_column_61843"
                for row in self.replays
            ),
            "known_one_hole_inverse_padding_alias_count": sum(
                row.reason == "known_one_hole_inverse_padding_alias"
                for row in self.replays
            ),
            "joint_T_R2_one_operation_proposal_count": sum(
                row.template == "B" and len(row.context_operation_ids) == 1
                for row in self.proposals
            ),
            "joint_supplier_X_dependent_control_count": sum(
                row.reason == "joint_supplier_requires_X_control"
                for row in self.replays
            ),
            "state_local_gauge_resolution_count": sum(
                len(transition.gauge_resolutions)
                for row in self.replays for transition in row.transitions
            ),
            "decision": self.decision,
            "next_cut_witness_ids": list(self.next_cut_witness_ids),
            "co_minimal_literal_cut_count": len(cut_groups),
            "co_minimal_literal_cut_embedding_count": sum(
                len(row["embeddings"]) for row in cut_groups
            ),
            "co_minimal_literal_cuts": list(cut_groups),
            "selected_cut": {
                "kind": self.selected_cut_kind,
                "decision": self.decision,
                "proposal_id": self.selected_cut_proposal_id,
                "cut_id": self.selected_cut_group_id,
                "operation_id": self.selected_cut_operation_id,
                "failed_stage": self.selected_cut_failed_stage,
                "witness_ids": list(self.next_cut_witness_ids),
                "score": (None if self.selected_cut_score is None
                          else list(self.selected_cut_score)),
                "score_coordinates": list(CUT_SCORE_COORDINATES),
                "scientific_tie_count": len(
                    self.selected_cut_tied_proposal_ids
                ),
                "scientific_tie_ids_sha256": stable_digest(
                    list(self.selected_cut_tied_proposal_ids)
                ),
                "tied_proposal_ids": list(
                    self.selected_cut_tied_proposal_ids
                ),
                "selection_authority": (
                    "policy_lane_then_stable_representative_not_unique_cut"
                    if cut_groups else None
                ),
            },
            "action_full_port_lift_count": self.action_full_port_lift_count,
            "action_minimum_damage_row_ids": list(
                self.action_minimum_damage_row_ids
            ),
            "maximum_proposals": self.maximum_proposals,
            "maximum_retained_states": self.maximum_retained_states,
            "maximum_context_operations": self.maximum_context_operations,
            "maximum_peak_weight": self.maximum_peak_weight,
            "raw_open_presentation_promoted": False,
            "termkey_only_match_promoted": False,
            "live_R1_at_repair_accepted": False,
            "strict_repair_count": sum(
                row.strict_old_v_repair for row in self.replays
            ),
        }
        if include_rows:
            data["proposals"] = [row.to_data() for row in self.proposals]
            data["processed_proposal_ids"] = list(
                self.processed_proposal_ids
            )
            data["replays"] = [row.to_data(include_transitions=True)
                               for row in self.replays]
            data["retained_states"] = [row.to_data(include_terms=False)
                                       for row in self.retained_states]
        return data


def _positive_score(row: RouteReplay) -> tuple[int, int, int, int, int]:
    _require(row.final_state is not None,
             "positive ranking requires a final exact state")
    return (
        len(row.final_state.view.profile.v_cells),
        -len(row.repaired_old_v_cells),
        len(row.damaged_v_cells),
        row.result_weight if row.result_weight is not None else 10**9,
        row.peak_weight,
    )


def _cut_score(
    foundation: ContextFoundation, row: RouteReplay,
) -> tuple[int, int, int, int, int, int]:
    _require(row.missing_required_witness_ids and row.transitions,
             "negative cut score requires a literal failed transition")
    current = row.transitions[-1].before
    source = foundation.source_state
    anchors = set(fixed_anchor().indices)
    source_anchor = {
        (term.witness, term.owners) for term in source.view.terms
        if term.witness.column in anchors
    }
    current_anchor = {
        (term.witness, term.owners) for term in current.view.terms
        if term.witness.column in anchors
    }
    anchor_damage = len(source_anchor ^ current_anchor)
    from u3_plan21_grammar import compile_named_bindings
    bindings = compile_named_bindings()
    source_m = next(term for term in source.view.terms
                    if term.term_key == bindings.m.term_key)
    current_m = next((term for term in current.view.terms
                      if term.term_key == bindings.m.term_key), None)
    m_owner_loss = int(
        current_m is None
        or (current_m.witness, current_m.owners)
        != (source_m.witness, source_m.owners)
    )
    damaged_v = len(
        set(current.view.profile.v_cells) - set(source.view.profile.v_cells)
    )
    return (
        len(row.missing_required_witness_ids), anchor_damage, m_owner_loss,
        damaged_v, current.weight, current.peak_weight,
    )


def _decision(
    complete: bool, cursor: RouteCursor | None,
    replays: Sequence[RouteReplay], foundation: ContextFoundation,
) -> tuple[
    str, tuple[str, ...], RouteReplay | None, str | None, str | None,
    tuple[int, ...] | None, tuple[str, ...],
    tuple[int, ...] | None, tuple[str, ...],
]:
    if not complete:
        return (
            "H_resume_inclusive_cursor", (), None, None, None,
            None, (), None, (),
        )
    successes = tuple(row for row in replays if row.strict_old_v_repair)
    if successes:
        A = tuple(row for row in successes
                  if (row.result_weight or 10**9) <= 23
                  and row.closed_target)
        B = tuple(row for row in successes
                  if row not in A and (row.result_weight or 10**9) <= 25)
        C = tuple(row for row in successes if row not in A and row not in B)
        for label, population in (
            ("A_closed_M3_weight_at_most_23", A),
            ("B_strict_repair_weight_at_most_25", B),
            ("C_strict_repair_weight_at_least_26", C),
        ):
            if not population:
                continue
            score = min(_positive_score(row) for row in population)
            tied = tuple(sorted(
                (row for row in population if _positive_score(row) == score),
                key=lambda row: row.replay_id,
            ))
            return (
                label, (), tied[0], None, None,
                score, tuple(row.replay_id for row in tied), None, (),
            )

    cuts = tuple(row for row in replays if row.missing_required_witness_ids)
    if cuts:
        score = min(_cut_score(foundation, row) for row in cuts)
        tied = tuple(row for row in cuts
                     if _cut_score(foundation, row) == score)
        # D before E is a scientific policy tie-break only after every
        # measured cut coordinate ties.  Stable ID resolves presentation only.
        priority = {"C": 0, "J": 0, "B": 1}
        best = min(tied, key=lambda row: (
            priority[row.template], row.replay_id,
        ))
        label = (
            "E_T_or_clean_R2_prerequisite_cut"
            if best.template == "B"
            else "D_A_or_R1_absorption_prerequisite_cut"
        )
        proposal = next(row for row in _proposal_schedule(foundation)
                        if row.proposal_id == best.proposal_id)
        if best.template == "B":
            if str(best.failed_stage).startswith("context:"):
                failed_position = int(
                    str(best.failed_stage).rsplit(":", 1)[-1]
                )
                failed_operation = proposal.context_operation_ids[
                    failed_position
                ]
                t_ids = {_row_operation_id(row) for row in _rows(
                    getattr(foundation.interface_atlas,
                            "t_minus_producers", ()), "producer",
                )}
                cut_kind = (
                    "T_minus_entrance" if failed_operation in t_ids
                    else "clean_R2_plus_supplier"
                )
            else:
                cut_kind = "T_minus_R2_plus_joint_context"
        elif best.failed_stage == "entrance":
            cut_kind = (
                "A_plus_entrance"
                if best.entrance_kind == "direct_A"
                else "T_minus_entrance"
            )
        elif best.failed_stage == "R1_absorption":
            cut_kind = "R1_minus_absorption"
        else:
            cut_kind = "signed_K4_or_X_chart_context"
        return (
            label, best.missing_required_witness_ids, None,
            cut_kind, best.proposal_id, None, (), score,
            tuple(sorted(row.proposal_id for row in tied)),
        )
    action_census = foundation.action_census
    minimum = tuple(getattr(action_census, "minimum_damage_rows", ()))
    if (minimum and getattr(
            action_census, "minimum_damage_authorizes_synthesis", False
    ) is True):
        return ("F_minimum_full_action_damage_cut", (), None,
                "outside_k4_action_damage", None,
                None, (), None, ())
    return ("G_target_restricted_corner_relative_222", (), None,
            "corner_relative_222_shell", None,
            None, (), None, ())


def _run_campaign(
    foundation: ContextFoundation, *, maximum_proposals: int,
    maximum_retained_states: int, maximum_context_operations: int,
    maximum_peak_weight: int,
) -> RouteCampaignResult:
    proposals = _proposal_schedule(foundation)
    schedule_sha256 = stable_digest([
        row.to_data() for row in proposals
    ])
    processed: list[str] = []
    replays: list[RouteReplay] = []
    retained: dict[str, ExactContextState] = {}
    cursor = None
    for index, proposal in enumerate(proposals):
        if len(processed) >= maximum_proposals:
            cursor = RouteCursor.create(
                foundation.foundation_id, schedule_sha256, index, proposal,
                processed, tuple(retained),
                maximum_proposals=maximum_proposals,
                maximum_retained_states=maximum_retained_states,
                maximum_context_operations=maximum_context_operations,
                maximum_peak_weight=maximum_peak_weight,
                stop_reason="maximum_proposals",
            )
            break
        replay = _replay_proposal(
            foundation, proposal,
            maximum_context_operations=maximum_context_operations,
            maximum_peak_weight=maximum_peak_weight,
        )
        new_states = {
            transition.after.state_key_id: transition.after
            for transition in replay.transitions
            if transition.after is not None
            and transition.after.state_key_id not in retained
        }
        if len(retained) + len(new_states) > maximum_retained_states:
            cursor = RouteCursor.create(
                foundation.foundation_id, schedule_sha256, index, proposal,
                processed, tuple(retained),
                maximum_proposals=maximum_proposals,
                maximum_retained_states=maximum_retained_states,
                maximum_context_operations=maximum_context_operations,
                maximum_peak_weight=maximum_peak_weight,
                stop_reason="maximum_retained_states",
            )
            break
        processed.append(proposal.proposal_id)
        replays.append(replay)
        retained.update(new_states)
    outcomes = tuple(sorted(Counter(row.reason for row in replays).items()))
    complete = cursor is None
    (
        decision,
        cut,
        selected,
        cut_kind,
        cut_proposal_id,
        selected_route_score,
        selected_route_ties,
        selected_cut_score,
        selected_cut_ties,
    ) = _decision(complete, cursor, replays, foundation)
    cut_failed_stage = (
        None if cut_proposal_id is None else next(
            row.failed_stage for row in replays
            if row.proposal_id == cut_proposal_id
        )
    )
    minimum_ids = tuple(sorted(
        getattr(row, "row_id")
        for row in tuple(getattr(
            foundation.action_census, "minimum_damage_rows", (),
        ))
    ))
    cut_groups = _co_minimal_cut_groups(
        foundation, proposals, replays, selected_cut_ties,
    )
    selected_cut_group_id = (
        None if cut_proposal_id is None else next(
            str(row["cut_id"]) for row in cut_groups
            if cut_proposal_id in row["proposal_ids"]
        )
    )
    payload = {
        "schema": "plan22_route_campaign_v1",
        "foundation_id": foundation.foundation_id,
        "proposal_ids": [row.proposal_id for row in proposals],
        "processed_proposal_ids": processed,
        "replay_ids": [row.replay_id for row in replays],
        "retained_state_key_ids": sorted(retained),
        "outcome_counts": [list(row) for row in outcomes],
        "cursor_id": None if cursor is None else cursor.cursor_id,
        "selected_route_id": None if selected is None else selected.replay_id,
        "decision": decision,
        "next_cut_witness_ids": list(cut),
        "selected_cut_kind": cut_kind,
        "selected_cut_proposal_id": cut_proposal_id,
        "selected_cut_group_id": selected_cut_group_id,
        "selected_cut_failed_stage": cut_failed_stage,
        "selected_cut_score": (
            None if selected_cut_score is None
            else list(selected_cut_score)
        ),
        "selected_cut_tied_proposal_ids": list(selected_cut_ties),
        "co_minimal_literal_cuts": list(cut_groups),
        "selected_route_score": (
            None if selected_route_score is None
            else list(selected_route_score)
        ),
        "selected_route_tied_replay_ids": list(selected_route_ties),
        "action_full_port_lift_count": len(tuple(getattr(
            foundation.action_census, "full_port_lifts", (),
        ))),
        "action_minimum_damage_row_ids": list(minimum_ids),
        "maximum_proposals": maximum_proposals,
        "maximum_retained_states": maximum_retained_states,
        "maximum_context_operations": maximum_context_operations,
        "maximum_peak_weight": maximum_peak_weight,
    }
    return RouteCampaignResult(
        foundation, proposals, tuple(processed), tuple(replays),
        tuple(retained[key] for key in sorted(retained)), outcomes, cursor,
        selected, decision, cut, cut_kind, cut_proposal_id,
        cut_failed_stage, selected_cut_score, selected_cut_ties,
        selected_route_score, selected_route_ties,
        len(tuple(getattr(foundation.action_census, "full_port_lifts", ()))),
        minimum_ids, maximum_proposals, maximum_retained_states,
        maximum_context_operations, maximum_peak_weight,
        stable_digest(payload),
    )


def compile_route_campaign(
    foundation: ContextFoundation | None = None, *,
    maximum_proposals: int = MAX_PROPOSALS,
    maximum_retained_states: int = MAX_RETAINED_STATES,
    maximum_context_operations: int = MAX_CONTEXT_OPERATIONS,
    maximum_peak_weight: int = MAX_PEAK_WEIGHT,
    resume_cursor: RouteCursor | None = None,
) -> RouteCampaignResult:
    """Run or inclusively resume the complete bounded J/C/B schedule."""

    _require(
        _caps_within_declared_box(
            maximum_proposals, maximum_retained_states,
            maximum_context_operations, maximum_peak_weight,
        ),
        "route campaign caps exceed the declared Plan-22 box",
    )
    if foundation is None:
        foundation = compile_context_foundation()
    if resume_cursor is not None:
        _require(type(resume_cursor) is RouteCursor,
                 "resume boundary is not a strict Plan-22 cursor")
        _require(
            _caps_within_declared_box(
                resume_cursor.maximum_proposals,
                resume_cursor.maximum_retained_states,
                resume_cursor.maximum_context_operations,
                resume_cursor.maximum_peak_weight,
            ),
            "inclusive cursor caps exceed the declared Plan-22 box",
        )
        old = _run_campaign(
            foundation,
            maximum_proposals=resume_cursor.maximum_proposals,
            maximum_retained_states=resume_cursor.maximum_retained_states,
            maximum_context_operations=resume_cursor.maximum_context_operations,
            maximum_peak_weight=resume_cursor.maximum_peak_weight,
        )
        _require(old.cursor == resume_cursor,
                 "inclusive cursor does not replay its exact prefix")
        _require(
            maximum_proposals >= resume_cursor.maximum_proposals
            and maximum_retained_states
            >= resume_cursor.maximum_retained_states
            and maximum_context_operations
            >= resume_cursor.maximum_context_operations
            and maximum_peak_weight >= resume_cursor.maximum_peak_weight,
            "resume bounds retreat behind the cursor",
        )
    return _run_campaign(
        foundation, maximum_proposals=maximum_proposals,
        maximum_retained_states=maximum_retained_states,
        maximum_context_operations=maximum_context_operations,
        maximum_peak_weight=maximum_peak_weight,
    )


def route_campaign_report(
    foundation: ContextFoundation | None = None, **kwargs: object,
) -> dict[str, object]:
    return compile_route_campaign(foundation, **kwargs).to_data(
        include_rows=False,
    )


__all__ = [
    "CUT_SCORE_COORDINATES", "MAX_PROPOSALS", "MAX_RETAINED_STATES",
    "POSITIVE_SCORE_COORDINATES", "Plan22SearchError",
    "RouteCampaignResult", "RouteCursor", "RouteProposal", "RouteReplay",
    "closed_target_state", "compile_route_campaign", "route_campaign_report",
]
