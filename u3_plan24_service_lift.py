#!/usr/bin/env python3
"""Exact causal seam contexts and suffix replay for Plan 24 services.

``u3_plan24_ingress`` owns service selection and application.  This module
owns the complementary route question: at which of the six declared seams is
an operational positive residual actually reachable, and does an already
applied service survive the *whole* remaining relative route?

The two seams preceding the direct A expansion need a small relative-prefix
bridge because :class:`RelativePostExpansionState` intentionally cannot
represent them.  The bridge below never inserts the formal witness.  It
replays the source side of the entrance with a distinct formal owner, applies
the direct expansion, and then delegates pair and repair work to the public
Plan-24 lift APIs.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Iterable, Mapping, Sequence

from plan14_records import add_sparse
from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from plan24_fixture_data import MAX_PEAK_WEIGHT
from plan24_records import (
    AtomicVariant, PrefixAdmissibility, RelativeOccurrence,
    RelativePostExpansionState,
    ResidualDemand, ServiceScheduleRow, SuffixOperandRow, valid_id,
)
from u3_branch import stable_digest
from u3_plan22_context import literal_context_operation
from u3_plan24_ingress import (
    AppliedServiceState, EndpointMatch, ReplayOutcome, SeamOccurrence,
    ServiceSeamContext, ServiceSuffixStepTrace, ServiceSuffixTrace,
    _service_effect_id,
)
from u3_plan24_lift import (
    _normalize_occurrences,
    apply_atomic_variant, apply_relative_operand, attach_chart_resources,
    conditional_repair_preflight, replay_ordered_arm_detail,
)
from u3_plan24_residuals import DirectResidualAtlas, DirectRouteOutcome


class Plan24ServiceLiftError(ValueError):
    """A service seam or its exact relative replay is inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan24ServiceLiftError(message)


def _canonical_occurrences(
    values: Iterable[RelativeOccurrence],
) -> tuple[RelativeOccurrence, ...]:
    return tuple(sorted(values, key=lambda row: (
        row.witness.term_key, full_witness_class_id(row.witness),
        row.instance_ordinal, row.occurrence_id,
    )))


def _canonical_witnesses(
    values: Iterable[TermWitness],
) -> tuple[TermWitness, ...]:
    return tuple(sorted(values, key=lambda row: (
        row.term_key, full_witness_class_id(row), row.term_sha256,
    )))


def _stable_provenance(
    operation_id: str, *ledgers: Iterable[str],
) -> tuple[str, ...]:
    """Filter legacy labels while retaining a replayable operation root."""

    identifiers = {operation_id}
    for ledger in ledgers:
        identifiers.update(ledger)
    rows = tuple(sorted(
        identifier for identifier in identifiers if valid_id(identifier)
    ))
    _require(
        operation_id in rows,
        "relative service operation has no stable provenance root",
    )
    return rows


def _next_ordinal(
    values: Sequence[RelativeOccurrence], witness: TermWitness,
) -> int:
    wanted = full_witness_class_id(witness)
    values_for_class = tuple(
        row.instance_ordinal for row in values
        if full_witness_class_id(row.witness) == wanted
    )
    return 0 if not values_for_class else max(values_for_class) + 1


def _normalize(
    values: Sequence[RelativeOccurrence],
) -> tuple[
    tuple[RelativeOccurrence, ...] | None,
    tuple[int, ...], tuple[int, ...],
]:
    """Use the same maximal, owner-unambiguous reduction as direct replay."""

    normalized, _canceled, collisions, ambiguities = \
        _normalize_occurrences(values)
    return normalized, collisions, ambiguities


def _select(
    live: Sequence[RelativeOccurrence], required: Sequence[TermWitness],
) -> tuple[tuple[RelativeOccurrence, ...], tuple[TermWitness, ...]]:
    pending = list(live)
    selected = []
    missing = []
    for wanted in _canonical_witnesses(required):
        index = next((
            position for position, actual in enumerate(pending)
            if actual.witness == wanted
        ), None)
        if index is None:
            wanted_class = full_witness_class_id(wanted)
            index = next((
                position for position, actual in enumerate(pending)
                if full_witness_class_id(actual.witness) == wanted_class
            ), None)
        if index is None:
            missing.append(wanted)
        else:
            selected.append(pending.pop(index))
    return tuple(selected), _canonical_witnesses(missing)


@dataclass(frozen=True, slots=True)
class RelativePrefixSnapshot:
    """A source or post-entrance state before the mandatory A expansion."""

    phase: str
    arm_id: str
    source_future_id: str
    live_occurrences: tuple[RelativeOccurrence, ...]
    formal_obligation: object = field(compare=False, repr=False)
    source_tensor_entries: tuple[tuple[int, int], ...]
    current_tensor_entries: tuple[tuple[int, int], ...]
    boundary_entries: tuple[tuple[int, int], ...]
    goal_pairs: tuple[tuple[int, int], ...]
    path_ids: tuple[str, ...]
    step_kinds: tuple[str, ...]
    step_roles: tuple[str, ...]
    peak_weight: int
    state_id: str

    def __post_init__(self) -> None:
        rows = _canonical_occurrences(self.live_occurrences)
        formal = getattr(self.formal_obligation, "witness", None)
        expected = self.source_tensor_entries
        if self.phase == "before_A_expansion":
            expected = add_sparse(expected, formal.entries)
        payload = self._payload()
        _require(
            self.phase in {"before_formal_entrance", "before_A_expansion"}
            and valid_id(self.arm_id) and valid_id(self.source_future_id)
            and type(formal) is TermWitness
            and getattr(self.formal_obligation, "cut_id", None) == self.arm_id
            and self.live_occurrences == rows
            and len({row.occurrence_id for row in rows}) == len(rows)
            and all(full_witness_class_id(row.witness)
                    != full_witness_class_id(formal) for row in rows)
            and term_sum(tuple(row.witness for row in rows))
            == self.current_tensor_entries == expected
            and len(self.path_ids) == len(self.step_kinds)
            == len(self.step_roles)
            and self.step_roles.count("inherited_service") <= 1
            and type(self.peak_weight) is int
            and len(rows) <= self.peak_weight <= MAX_PEAK_WEIGHT
            and valid_id(self.state_id)
            and self.state_id == stable_digest(payload),
            "relative prefix snapshot materialises its hole or loses a path",
        )

    @classmethod
    def create(cls, **values: object) -> "RelativePrefixSnapshot":
        provisional = object.__new__(cls)
        for name in (
            "phase", "arm_id", "source_future_id", "live_occurrences",
            "formal_obligation", "source_tensor_entries",
            "current_tensor_entries", "boundary_entries", "goal_pairs",
            "path_ids", "step_kinds", "step_roles", "peak_weight",
        ):
            object.__setattr__(provisional, name, values[name])
        object.__setattr__(
            provisional, "state_id", stable_digest(provisional._payload()),
        )
        provisional.__post_init__()
        return provisional

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_relative_service_prefix_v1",
            "phase": self.phase, "arm_id": self.arm_id,
            "source_future_id": self.source_future_id,
            "occurrences": [row.to_data() for row in self.live_occurrences],
            "formal_obligation_id": getattr(
                self.formal_obligation, "obligation_id", None,
            ),
            "source_tensor_entries": [list(row)
                                      for row in self.source_tensor_entries],
            "current_tensor_entries": [list(row)
                                       for row in self.current_tensor_entries],
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pairs": [list(row) for row in self.goal_pairs],
            "path_ids": list(self.path_ids),
            "step_kinds": list(self.step_kinds),
            "step_roles": list(self.step_roles),
            "peak_weight": self.peak_weight,
            "formal_obligation_is_live": False,
        }


@dataclass(frozen=True, slots=True)
class ServiceRouteBinding:
    """One exact seam and enough immutable data to replay its route."""

    context: ServiceSeamContext
    outcome_id: str
    pair_id: str
    mode: str
    seam_state: RelativePrefixSnapshot | RelativePostExpansionState = field(
        compare=False, repr=False,
    )
    source_prefix: RelativePostExpansionState = field(
        compare=False, repr=False,
    )
    prefix_admissibility: PrefixAdmissibility = field(
        compare=False, repr=False,
    )
    consumer: SuffixOperandRow = field(compare=False, repr=False)
    chart: SuffixOperandRow = field(compare=False, repr=False)
    variant: AtomicVariant | None = field(compare=False, repr=False)
    cut: object = field(compare=False, repr=False)
    foundation: object = field(compare=False, repr=False)
    common_trace_id: str | None
    protected_occurrence_ids: tuple[str, ...]
    binding_id: str

    def __post_init__(self) -> None:
        payload = self._payload()
        _require(
            valid_id(self.outcome_id) and valid_id(self.pair_id)
            and self.context.pair_id == self.pair_id
            and self.context.mode == self.mode
            and self.context.before_state_id == self.seam_state.state_id
            and self.prefix_admissibility.arm_id == self.source_prefix.arm_id
            and self.prefix_admissibility.prefix_state_id
            == self.source_prefix.state_id
            and self.prefix_admissibility.status == "admissible"
            and self.source_prefix.arm_id == self.context.arm_id
            and self.mode in {"R_then_X", "X_then_R", "atomic"}
            and (self.variant is None) == (self.mode != "atomic")
            and (
                self.mode == "atomic" and self.common_trace_id is None
                or self.mode != "atomic" and valid_id(self.common_trace_id)
            )
            and self.protected_occurrence_ids
            == tuple(sorted(set(self.protected_occurrence_ids)))
            and valid_id(self.binding_id)
            and self.binding_id == stable_digest(payload),
            "service route binding no longer names one exact causal seam",
        )

    @classmethod
    def create(cls, **values: object) -> "ServiceRouteBinding":
        payload = {
            "schema": "plan24_service_route_binding_v1",
            "context_id": values["context"].context_id,
            "outcome_id": values["outcome_id"],
            "pair_id": values["pair_id"], "mode": values["mode"],
            "seam_state_id": values["seam_state"].state_id,
            "source_prefix_state_id": values["source_prefix"].state_id,
            "prefix_admissibility_id": (
                values["prefix_admissibility"].admissibility_id
            ),
            "consumer_row_id": values["consumer"].row_id,
            "chart_row_id": values["chart"].row_id,
            "variant_id": (
                None if values["variant"] is None
                else values["variant"].variant_id
            ),
            "common_trace_id": values["common_trace_id"],
            "protected_occurrence_ids": list(
                values["protected_occurrence_ids"]
            ),
        }
        return cls(
            **values, binding_id=stable_digest(payload),
        )  # type: ignore[arg-type]

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_service_route_binding_v1",
            "context_id": self.context.context_id,
            "outcome_id": self.outcome_id, "pair_id": self.pair_id,
            "mode": self.mode, "seam_state_id": self.seam_state.state_id,
            "source_prefix_state_id": self.source_prefix.state_id,
            "prefix_admissibility_id": (
                self.prefix_admissibility.admissibility_id
            ),
            "consumer_row_id": self.consumer.row_id,
            "chart_row_id": self.chart.row_id,
            "variant_id": (
                None if self.variant is None else self.variant.variant_id
            ),
            "common_trace_id": self.common_trace_id,
            "protected_occurrence_ids": list(
                self.protected_occurrence_ids
            ),
        }


@dataclass(frozen=True, slots=True)
class ServiceContextAtlas:
    direct_residual_atlas_id: str
    composition_atlas_id: str
    interface_atlas_id: str
    operational_positive_residual_ids: tuple[str, ...]
    contexts: tuple[ServiceSeamContext, ...]
    bindings: tuple[ServiceRouteBinding, ...] = field(compare=False, repr=False)
    atlas_id: str

    def __post_init__(self) -> None:
        payload = self._payload()
        _require(
            all(valid_id(row) for row in (
                self.direct_residual_atlas_id, self.composition_atlas_id,
                self.interface_atlas_id,
            ))
            and self.operational_positive_residual_ids
            == tuple(sorted(set(self.operational_positive_residual_ids)))
            and self.contexts == tuple(sorted(self.contexts, key=lambda row: (
                row.residual_id, row.mode,
                "" if row.atomic_variant_id is None else row.atomic_variant_id,
                row.seam, row.context_id,
            )))
            and len({row.context_id for row in self.contexts})
            == len(self.contexts) == len(self.bindings)
            and {row.context.context_id for row in self.bindings}
            == {row.context_id for row in self.contexts}
            and set(self.operational_positive_residual_ids)
            == {row.residual_id for row in self.contexts}
            and valid_id(self.atlas_id)
            and self.atlas_id == stable_digest(payload),
            "service context atlas drops a positive residual or causal seam",
        )
        _validate_complete_causal_seams(self.bindings)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_service_context_atlas_v1",
            "direct_residual_atlas_id": self.direct_residual_atlas_id,
            "composition_atlas_id": self.composition_atlas_id,
            "interface_atlas_id": self.interface_atlas_id,
            "operational_positive_residual_ids": list(
                self.operational_positive_residual_ids
            ),
            "context_ids": [row.context_id for row in self.contexts],
            "binding_ids": sorted(row.binding_id for row in self.bindings),
        }

    def to_data(self, *, include_contexts: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            **self._payload(), "atlas_id": self.atlas_id,
            "context_count": len(self.contexts),
        }
        if include_contexts:
            data["contexts"] = [row._payload() | {"context_id": row.context_id}
                                for row in self.contexts]
        return data


def _source_snapshot(
    prefix: RelativePostExpansionState, foundation: object,
) -> RelativePrefixSnapshot:
    view = foundation.source_state.view
    rows = []
    ordinals: Counter[str] = Counter()
    for source in tuple(view.terms):
        witness_class = full_witness_class_id(source.witness)
        rows.append(RelativeOccurrence.create(
            instance_ordinal=ordinals[witness_class],
            witness=source.witness, owners=tuple(source.owners),
            origin="named_source", operation_id=None, provenance_ids=(),
        ))
        ordinals[witness_class] += 1
    occurrences = _canonical_occurrences(rows)
    source_entries = term_sum(tuple(row.witness for row in occurrences))
    _require(source_entries == prefix.source_tensor_entries,
             "named source and conditional prefix disagree")
    return RelativePrefixSnapshot.create(
        phase="before_formal_entrance", arm_id=prefix.arm_id,
        source_future_id=prefix.source_future_id,
        live_occurrences=occurrences,
        formal_obligation=prefix.formal_obligation,
        source_tensor_entries=source_entries,
        current_tensor_entries=source_entries,
        boundary_entries=prefix.boundary_entries,
        goal_pairs=prefix.goal_pairs, path_ids=(), step_kinds=(),
        # This snapshot is the start of the declared Plan-24 route.  Carry
        # its peak forward through every later seam, but do not import an
        # unrelated historical peak from the upstream Plan-21 source view.
        step_roles=(), peak_weight=len(occurrences),
    )


def _relative_replace(
    snapshot: RelativePrefixSnapshot,
    *, required: Sequence[TermWitness], produced: Sequence[TermWitness],
    operation_id: str, origin: str, step_kind: str, step_role: str,
    formal_owner: bool = False, a_plus: TermWitness | None = None,
    provenance_ids: Sequence[str] | None = None,
) -> tuple[RelativePrefixSnapshot | RelativePostExpansionState | None,
           tuple[TermWitness, ...], str]:
    selected, missing = _select(snapshot.live_occurrences, required)
    if missing:
        return None, missing, "required_exact_source_absent"
    selected_ids = {row.occurrence_id for row in selected}
    working = [row for row in snapshot.live_occurrences
               if row.occurrence_id not in selected_ids]
    owners = {owner for row in selected for owner in row.owners}
    if formal_owner:
        owners.add(snapshot.formal_obligation.formal_owner_id)
    _require(bool(owners), "relative prefix operation has no owner source")
    provenance = _stable_provenance(
        operation_id,
        tuple(getattr(snapshot.formal_obligation, "provenance_ids", ()))
        if provenance_ids is None else tuple(provenance_ids),
    )
    frontier = len(working) + len(tuple(produced))
    if frontier > MAX_PEAK_WEIGHT:
        return None, (), "positive_expansion_frontier"
    for witness in _canonical_witnesses(produced):
        if full_witness_class_id(witness) \
                == snapshot.formal_obligation.witness_class_id:
            return None, (), "formal_obligation_contamination"
        row_origin = origin
        if a_plus is not None and witness != a_plus:
            row_origin = "arm_cooutput"
        working.append(RelativeOccurrence.create(
            instance_ordinal=_next_ordinal(working, witness),
            witness=witness, owners=tuple(sorted(owners)),
            origin=row_origin, operation_id=operation_id,
            provenance_ids=provenance,
        ))
    normalized, collisions, ambiguities = _normalize(working)
    if normalized is None:
        marker = (
            "ambiguous_owner_cancellation"
            if ambiguities else "column_collision"
        )
        return None, (), marker + ":" + ",".join(map(str, collisions))
    next_path = snapshot.path_ids + (operation_id,)
    next_kinds = snapshot.step_kinds + (step_kind,)
    next_roles = snapshot.step_roles + (step_role,)
    peak = max(snapshot.peak_weight, frontier, len(normalized))
    if step_role == "formal_A_entrance":
        current = term_sum(tuple(row.witness for row in normalized))
        expected = add_sparse(
            snapshot.source_tensor_entries,
            snapshot.formal_obligation.witness.entries,
        )
        _require(current == expected,
                 "relative entrance changed source-plus-hole tensor")
        return RelativePrefixSnapshot.create(
            phase="before_A_expansion", arm_id=snapshot.arm_id,
            source_future_id=snapshot.source_future_id,
            live_occurrences=normalized,
            formal_obligation=snapshot.formal_obligation,
            source_tensor_entries=snapshot.source_tensor_entries,
            current_tensor_entries=current,
            boundary_entries=snapshot.boundary_entries,
            goal_pairs=snapshot.goal_pairs, path_ids=next_path,
            step_kinds=next_kinds, step_roles=next_roles,
            peak_weight=peak,
        ), (), "applied"
    _require(step_role == "direct_A_expansion",
             "relative prefix bridge supports only entrance and expansion")
    conditional = term_sum(tuple(row.witness for row in normalized))
    return RelativePostExpansionState.create(
        arm_id=snapshot.arm_id,
        source_future_id=snapshot.source_future_id,
        live_occurrences=normalized,
        formal_obligation=snapshot.formal_obligation,
        source_tensor_entries=snapshot.source_tensor_entries,
        conditional_tensor_entries=conditional,
        boundary_entries=snapshot.boundary_entries,
        goal_pairs=snapshot.goal_pairs, remaining_resource_ids=(),
        used_resource_ids=(), path_ids=next_path,
        step_kinds=next_kinds, step_roles=next_roles,
        peak_weight=peak,
    ), (), "applied"


def _apply_entrance(
    source: RelativePrefixSnapshot, cut: object,
) -> tuple[RelativePrefixSnapshot | None, tuple[TermWitness, ...], str]:
    required = tuple(row.witness for row in tuple(cut.source_present))
    result, missing, reason = _relative_replace(
        source, required=required, produced=tuple(cut.produced_terms),
        operation_id=str(cut.operation_id), origin="formal_arm",
        step_kind="relative", step_role="formal_A_entrance",
        formal_owner=True, a_plus=cut.a_plus_witness,
        provenance_ids=tuple(getattr(
            source.formal_obligation, "provenance_ids", (),
        )),
    )
    _require(result is None or type(result) is RelativePrefixSnapshot,
             "formal entrance skipped directly to a post-expansion state")
    return result, missing, reason  # type: ignore[return-value]


def _apply_expansion(
    entrance: RelativePrefixSnapshot, foundation: object,
) -> tuple[RelativePostExpansionState | None, tuple[TermWitness, ...], str]:
    raw = foundation.operation_by_id[
        foundation.direct_a_expansion_operation_id
    ]
    expansion = literal_context_operation(raw)
    provenance = _stable_provenance(
        expansion.operation_id,
        tuple(getattr(raw, "provenance_ids", ())),
        tuple(getattr(raw, "derivation_ids", ())),
        tuple(getattr(raw, "zero_step_ids", ())),
    )
    result, missing, reason = _relative_replace(
        entrance, required=expansion.required_terms,
        produced=expansion.produced_terms,
        operation_id=expansion.operation_id, origin="A_expansion",
        step_kind="macro", step_role="direct_A_expansion",
        provenance_ids=provenance,
    )
    _require(result is None or type(result) is RelativePostExpansionState,
             "direct expansion did not reach a post-expansion state")
    return result, missing, reason  # type: ignore[return-value]


def _seam_occurrences(
    state: RelativePrefixSnapshot | RelativePostExpansionState,
    protected_columns: frozenset[int],
) -> tuple[SeamOccurrence, ...]:
    return tuple(sorted((
        SeamOccurrence(
            row.occurrence_id, row.witness, row.owners,
            row.witness.column in protected_columns,
        ) for row in state.live_occurrences
    ), key=lambda row: (
        row.witness.term_key, full_witness_class_id(row.witness),
        row.occurrence_id,
    )))


def _future_output_classes(
    seam: str, *, cut: object, expansion: object,
    consumer: SuffixOperandRow, chart: SuffixOperandRow,
    variant: AtomicVariant | None, repair: object,
    mode: str, live: Sequence[RelativeOccurrence],
) -> tuple[str, ...]:
    rows: list[TermWitness] = []
    if seam == "before_formal_entrance":
        rows.extend(tuple(cut.produced_terms))
    if seam in {"before_formal_entrance", "before_A_expansion"}:
        rows.extend(tuple(expansion.produced_terms))
    if seam in {
        "before_formal_entrance", "before_A_expansion",
        "before_first_pair_step", "before_atomic",
    }:
        if mode == "atomic":
            assert variant is not None
            rows.extend(variant.external_produced_terms)
        else:
            rows.extend(consumer.produced_terms + chart.produced_terms)
    elif seam == "between_pair_steps":
        second = chart if mode == "R_then_X" else consumer
        rows.extend(second.produced_terms)
    rows.extend(tuple(repair.produced_terms))
    already_live = {
        full_witness_class_id(row.witness) for row in live
    }
    return tuple(sorted({
        full_witness_class_id(row) for row in rows
        if full_witness_class_id(row) not in already_live
    }))


def _future_operation_sides(
    seam: str, *, cut: object, expansion: object,
    consumer: SuffixOperandRow, chart: SuffixOperandRow,
    variant: AtomicVariant | None, repair: object, mode: str,
) -> tuple[tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]], ...]:
    """Return the literal future operations reached from one causal seam."""

    rows: list[tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]] = []

    def add(operation: object) -> None:
        rows.append((
            _canonical_witnesses(tuple(getattr(operation, "required_terms"))),
            _canonical_witnesses(tuple(getattr(operation, "produced_terms"))),
        ))

    # The formal entrance is relative to the non-live hole and is therefore
    # not itself an exact inherited service side.  Its outputs still enter
    # ``later_output_class_ids`` above, but no reversal is fabricated here.
    if seam in {"before_formal_entrance", "before_A_expansion"}:
        add(expansion)
    if seam in {
        "before_formal_entrance", "before_A_expansion",
        "before_first_pair_step", "before_atomic",
    }:
        if mode == "atomic":
            _require(variant is not None,
                     "atomic future operation lost its variant")
            rows.append((
                _canonical_witnesses(variant.external_required_terms),
                _canonical_witnesses(variant.external_produced_terms),
            ))
        else:
            first, second = (
                (consumer, chart) if mode == "R_then_X"
                else (chart, consumer)
            )
            add(first)
            add(second)
    elif seam == "between_pair_steps":
        add(chart if mode == "R_then_X" else consumer)
    add(repair)
    return tuple(rows)


def _future_inverse_service_ids(
    seam: str, *, cut: object, expansion: object,
    consumer: SuffixOperandRow, chart: SuffixOperandRow,
    variant: AtomicVariant | None, repair: object, mode: str,
) -> tuple[str, ...]:
    """Name inherited service classes that merely undo a future step."""

    from u3_plan23_ingress import _class_literal_operation, _service_class_id

    return tuple(sorted({
        _service_class_id(_class_literal_operation(produced, required))
        for required, produced in _future_operation_sides(
            seam, cut=cut, expansion=expansion,
            consumer=consumer, chart=chart, variant=variant,
            repair=repair, mode=mode,
        )
    }))


def _future_inverse_effect_ids(
    seam: str, *, cut: object, expansion: object,
    consumer: SuffixOperandRow, chart: SuffixOperandRow,
    variant: AtomicVariant | None, repair: object, mode: str,
) -> tuple[str, ...]:
    return tuple(sorted({
        _service_effect_id(produced, required)
        for required, produced in _future_operation_sides(
            seam, cut=cut, expansion=expansion,
            consumer=consumer, chart=chart, variant=variant,
            repair=repair, mode=mode,
        )
    }))


def _context(
    *, residual: ResidualDemand, outcome: DirectRouteOutcome,
    state: RelativePrefixSnapshot | RelativePostExpansionState,
    seam: str, normal_form_id: str, variant: AtomicVariant | None,
    protected_columns: frozenset[int], later_outputs: Sequence[str],
    circular_service_ids: Sequence[str],
    future_inverse_effect_ids: Sequence[str],
) -> ServiceSeamContext:
    occurrences = _seam_occurrences(state, protected_columns)
    return ServiceSeamContext.create(
        residual_id=residual.residual_id, pair_id=residual.pair_id,
        arm_id=residual.arm_id, mode=residual.mode, seam=seam,
        normal_form_id=normal_form_id,
        atomic_variant_id=(None if variant is None else variant.variant_id),
        before_state_id=state.state_id, live_occurrences=occurrences,
        formal_hole_witness=outcome.seam_state.formal_obligation.witness,
        later_output_class_ids=tuple(sorted(set(later_outputs))),
        circular_service_ids=tuple(sorted(set(circular_service_ids))),
        future_inverse_effect_ids=tuple(sorted(set(
            future_inverse_effect_ids
        ))),
        forbidden_columns=residual.forbidden_columns,
        inherited_service_count=sum(
            role == "inherited_service" for role in state.step_roles
        ),
        peak_weight=state.peak_weight,
        source_future_id=state.source_future_id,
        boundary_entries=state.boundary_entries,
        goal_pairs=state.goal_pairs,
        remaining_resource_ids=tuple(getattr(
            state, "remaining_resource_ids", (),
        )),
        used_resource_ids=tuple(getattr(state, "used_resource_ids", ())),
    )


def _clear_pair_interface(
    state: RelativePostExpansionState, consumer: SuffixOperandRow,
    chart: SuffixOperandRow,
) -> bool:
    forbidden = {
        consumer.distinguished_required_class_id,
        chart.distinguished_required_class_id,
    }
    return not any(
        full_witness_class_id(row.witness) in forbidden
        for row in state.live_occurrences
    )


def _validate_complete_causal_seams(
    bindings: Sequence[ServiceRouteBinding],
) -> None:
    """Rebuild every reached seam so omission cannot be hidden by a new ID."""

    grouped: dict[str, list[ServiceRouteBinding]] = {}
    for binding in bindings:
        grouped.setdefault(binding.outcome_id, []).append(binding)
    for outcome_id, route_rows in grouped.items():
        by_seam = {row.context.seam: row for row in route_rows}
        _require(
            len(by_seam) == len(route_rows),
            "one service route duplicates a causal seam",
        )
        first = route_rows[0]
        baseline = {
            "before_formal_entrance", "before_A_expansion",
            "before_atomic" if first.mode == "atomic"
            else "before_first_pair_step",
        }
        _require(
            baseline <= set(by_seam),
            "service context atlas omits an entrance or pair causal seam",
        )
        _require(all(
            row.pair_id == first.pair_id and row.mode == first.mode
            and row.consumer.row_id == first.consumer.row_id
            and row.chart.row_id == first.chart.row_id
            and row.cut.cut_id == first.cut.cut_id
            and row.foundation is first.foundation
            and row.variant == first.variant
            for row in route_rows
        ), "one outcome's causal seams changed their route binding")
        expansion = literal_context_operation(
            first.foundation.operation_by_id[
                first.foundation.direct_a_expansion_operation_id
            ]
        )
        repair = literal_context_operation(
            first.foundation.operation_by_id[
                first.foundation.repair_operation_id
            ]
        )
        for row in route_rows:
            expected_circular = _future_inverse_service_ids(
                row.context.seam, cut=first.cut, expansion=expansion,
                consumer=first.consumer, chart=first.chart,
                variant=first.variant, repair=repair, mode=first.mode,
            )
            _require(
                row.context.circular_service_ids == expected_circular,
                "causal seam dropped an expansion/inverse circular control",
            )
            expected_effects = _future_inverse_effect_ids(
                row.context.seam, cut=first.cut, expansion=expansion,
                consumer=first.consumer, chart=first.chart,
                variant=first.variant, repair=repair, mode=first.mode,
            )
            _require(
                row.context.future_inverse_effect_ids == expected_effects,
                "causal seam dropped a gauge-class inverse effect control",
            )

        source = by_seam["before_formal_entrance"].seam_state
        entrance, missing, reason = _apply_entrance(source, first.cut)
        _require(
            entrance is not None and not missing and reason == "applied"
            and entrance.state_id
            == by_seam["before_A_expansion"].seam_state.state_id,
            "before-A seam does not replay from the formal entrance",
        )
        expanded, missing, reason = _apply_expansion(
            entrance, first.foundation,
        )
        _require(
            expanded is not None and not missing and reason == "applied",
            "pair seam does not replay from the direct expansion",
        )
        pair_start = attach_chart_resources(expanded, first.chart)
        pair_seam = (
            "before_atomic" if first.mode == "atomic"
            else "before_first_pair_step"
        )
        _require(
            pair_start.state_id == by_seam[pair_seam].seam_state.state_id,
            "pair causal seam is not the reached expanded state",
        )

        expected = set(baseline)
        if first.mode == "atomic":
            _require(first.variant is not None,
                     "atomic causal seam lost its frozen variant")
            result = apply_atomic_variant(
                pair_start, first.variant, foundation=first.foundation,
                forbidden_live_class_ids=(
                    first.consumer.distinguished_required_class_id,
                    first.chart.distinguished_required_class_id,
                ),
            )
            if result.repair is not None:
                expected.add("before_conditional_repair")
                _require(
                    "before_conditional_repair" in by_seam
                    and result.seam_state.state_id
                    == by_seam[
                        "before_conditional_repair"
                    ].seam_state.state_id,
                    "atomic route omits or mutates its reached repair seam",
                )
        else:
            sequence = (
                ((first.consumer, "R1_consumer"),
                 (first.chart, "X_chart"))
                if first.mode == "R_then_X" else
                ((first.chart, "X_chart"),
                 (first.consumer, "R1_consumer"))
            )
            first_step = apply_relative_operand(
                pair_start, sequence[0][0], step_role=sequence[0][1],
            )
            if first_step.after is not None:
                expected.add("between_pair_steps")
                _require(
                    "between_pair_steps" in by_seam
                    and first_step.after.state_id
                    == by_seam["between_pair_steps"].seam_state.state_id,
                    "ordered route omits or mutates its between-step seam",
                )
                second_step = apply_relative_operand(
                    first_step.after, sequence[1][0],
                    step_role=sequence[1][1],
                )
                if (
                    second_step.after is not None
                    and _clear_pair_interface(
                        second_step.after, first.consumer, first.chart,
                    )
                ):
                    expected.add("before_conditional_repair")
                    _require(
                        "before_conditional_repair" in by_seam
                        and second_step.after.state_id
                        == by_seam[
                            "before_conditional_repair"
                        ].seam_state.state_id,
                        "ordered route omits or mutates its reached repair seam",
                    )
        _require(
            set(by_seam) == expected,
            f"service route {outcome_id} contains a noncausal seam",
        )


def compile_service_context_atlas(
    direct: DirectResidualAtlas, composition: object,
    interface: object | None = None,
) -> ServiceContextAtlas:
    """Build every causally reachable seam for operational positive rows."""

    _require(type(direct) is DirectResidualAtlas,
             "service lifting requires a typed direct residual atlas")
    _require(not direct.success_outcome_ids,
             "one-service contexts are unreachable after direct closure")
    source_interface = getattr(composition, "source_interface", None)
    if interface is None:
        interface = source_interface
    _require(interface is not None and source_interface is interface,
             "composition and suffix-interface objects are not identical")
    foundation = interface.foundation
    prefixes = {row.arm_id: row for row in interface.prefixes}
    prefix_admissibilities = {
        row.arm_id: row for row in interface.prefix_admissibilities
    }
    cuts = {str(row.cut_id): row for row in interface.source_cut_atlas.cuts}
    pairs = {row.pair_id: row for row in interface.pair_cells}
    consumers = {row.row_id: row for row in interface.consumer_operands}
    charts = {row.row_id: row for row in interface.chart_operands}
    traces = {(row.pair_id, row.order): row
              for row in composition.ordered_traces}
    slots = {row.pair_id: row for row in composition.pair_slots}
    repair = literal_context_operation(
        foundation.operation_by_id[foundation.repair_operation_id]
    )
    expansion = literal_context_operation(foundation.operation_by_id[
        foundation.direct_a_expansion_operation_id
    ])

    residuals = {row.residual_id: row for row in direct.residuals}
    positive_ids = tuple(sorted(
        row_id for row_id in direct.operational_residual_ids
        if residuals[row_id].missing_terms
    ))
    outcomes_by_residual: dict[str, list[DirectRouteOutcome]] = {}
    for outcome in direct.outcomes:
        if outcome.success:
            continue
        residual_id = outcome.to_residual().residual_id
        if residual_id in positive_ids:
            outcomes_by_residual.setdefault(residual_id, []).append(outcome)
    _require(
        set(outcomes_by_residual) == set(positive_ids),
        "an operational positive residual has no retained direct outcome",
    )

    bindings: dict[str, ServiceRouteBinding] = {}
    for residual_id in positive_ids:
        residual = residuals[residual_id]
        for outcome in sorted(
            outcomes_by_residual[residual_id], key=lambda row: row.outcome_id,
        ):
            prefix = prefixes[residual.arm_id]
            cut = cuts[residual.arm_id]
            pair = pairs[residual.pair_id]
            consumer = consumers[pair.consumer_row_id]
            chart = charts[pair.chart_row_id]
            variant = None
            common_trace_id = None
            if residual.mode == "atomic":
                variants = {row.variant_id: row
                            for row in slots[residual.pair_id].variants}
                _require(outcome.atomic_variant_id in variants,
                         "atomic residual lost its nested variant")
                variant = variants[str(outcome.atomic_variant_id)]
                normal_form_id = variant.normal_form_id
            else:
                trace = traces[(residual.pair_id, residual.mode)]
                common_trace_id = trace.trace_id
                normal_form_id = trace.trace_id

            protected_ids = set(residual.protected_occurrence_ids)
            protected_columns = frozenset(
                row.witness.column for row in prefix.live_occurrences
                if row.occurrence_id in protected_ids
            )
            _require(len(protected_columns) == len(protected_ids),
                     "protected occurrence is absent from its arm prefix")
            source = _source_snapshot(prefix, foundation)
            entrance, entrance_missing, entrance_reason = _apply_entrance(
                source, cut,
            )
            _require(
                entrance is not None and not entrance_missing
                and entrance_reason == "applied",
                "unserviced formal entrance is no longer reachable",
            )
            expanded, expansion_missing, expansion_reason = _apply_expansion(
                entrance, foundation,
            )
            _require(
                expanded is not None and not expansion_missing
                and expansion_reason == "applied"
                and expanded.state_id == prefix.state_id,
                "relative prefix bridge disagrees with the interface arm",
            )

            seam_states: list[tuple[str, object]] = [
                ("before_formal_entrance", source),
                ("before_A_expansion", entrance),
            ]
            pair_start = attach_chart_resources(prefix, chart)
            if residual.mode == "atomic":
                seam_states.append(("before_atomic", pair_start))
                assert variant is not None
                direct_result = apply_atomic_variant(
                    pair_start, variant, foundation=foundation,
                    forbidden_live_class_ids=(
                        consumer.distinguished_required_class_id,
                        chart.distinguished_required_class_id,
                    ),
                )
                if direct_result.repair is not None:
                    seam_states.append((
                        "before_conditional_repair", direct_result.seam_state,
                    ))
            else:
                seam_states.append(("before_first_pair_step", pair_start))
                sequence = (
                    ((consumer, "R1_consumer"), (chart, "X_chart"))
                    if residual.mode == "R_then_X" else
                    ((chart, "X_chart"), (consumer, "R1_consumer"))
                )
                first = apply_relative_operand(
                    pair_start, sequence[0][0], step_role=sequence[0][1],
                )
                if first.after is not None:
                    seam_states.append(("between_pair_steps", first.after))
                    second = apply_relative_operand(
                        first.after, sequence[1][0], step_role=sequence[1][1],
                    )
                    if (second.after is not None
                            and _clear_pair_interface(
                                second.after, consumer, chart,
                            )):
                        seam_states.append((
                            "before_conditional_repair", second.after,
                        ))

            for seam, raw_state in seam_states:
                state = raw_state
                assert isinstance(
                    state, (RelativePrefixSnapshot,
                            RelativePostExpansionState),
                )
                later = _future_output_classes(
                    seam, cut=cut, expansion=expansion,
                    consumer=consumer, chart=chart, variant=variant,
                    repair=repair, mode=residual.mode,
                    live=state.live_occurrences,
                )
                circular_ids = _future_inverse_service_ids(
                    seam, cut=cut, expansion=expansion,
                    consumer=consumer, chart=chart, variant=variant,
                    repair=repair, mode=residual.mode,
                )
                inverse_effect_ids = _future_inverse_effect_ids(
                    seam, cut=cut, expansion=expansion,
                    consumer=consumer, chart=chart, variant=variant,
                    repair=repair, mode=residual.mode,
                )
                context = _context(
                    residual=residual, outcome=outcome, state=state,
                    seam=seam, normal_form_id=normal_form_id,
                    variant=variant, protected_columns=protected_columns,
                    later_outputs=later,
                    circular_service_ids=circular_ids,
                    future_inverse_effect_ids=inverse_effect_ids,
                )
                binding = ServiceRouteBinding.create(
                    context=context, outcome_id=outcome.outcome_id,
                    pair_id=residual.pair_id, mode=residual.mode,
                    seam_state=state, source_prefix=prefix,
                    prefix_admissibility=prefix_admissibilities[
                        residual.arm_id
                    ],
                    consumer=consumer, chart=chart,
                    variant=variant, cut=cut, foundation=foundation,
                    common_trace_id=common_trace_id,
                    protected_occurrence_ids=tuple(sorted(
                        row.occurrence_id for row in context.live_occurrences
                        if row.protected
                    )),
                )
                previous = bindings.setdefault(context.context_id, binding)
                _require(previous.binding_id == binding.binding_id,
                         "one service context names two different routes")

    binding_rows = tuple(sorted(
        bindings.values(), key=lambda row: row.context.context_id,
    ))
    contexts = tuple(sorted(
        (row.context for row in binding_rows), key=lambda row: (
            row.residual_id, row.mode,
            "" if row.atomic_variant_id is None else row.atomic_variant_id,
            row.seam, row.context_id,
        ),
    ))
    payload = {
        "schema": "plan24_service_context_atlas_v1",
        "direct_residual_atlas_id": direct.atlas_id,
        "composition_atlas_id": composition.atlas_id,
        "interface_atlas_id": interface.atlas_id,
        "operational_positive_residual_ids": list(positive_ids),
        "context_ids": [row.context_id for row in contexts],
        "binding_ids": sorted(row.binding_id for row in binding_rows),
    }
    return ServiceContextAtlas(
        direct.atlas_id, composition.atlas_id, interface.atlas_id,
        positive_ids, contexts, binding_rows, stable_digest(payload),
    )


def _conflict(label: str, **values: object) -> str:
    return stable_digest({
        "schema": "plan24_service_lift_conflict_v1",
        "label": label, **values,
    })


def _applied_state_id(
    row: ServiceScheduleRow, context: ServiceSeamContext,
    state: AppliedServiceState,
) -> str:
    return stable_digest({
        "schema": "plan24_applied_service_state_v1",
        "before_state_id": context.before_state_id,
        "service_id": row.service_id,
        "terms": [[
            occurrence.witness.term_sha256, list(occurrence.owners),
            occurrence.source_occurrence_id,
        ] for occurrence in state.live_occurrences],
    })


def _inject_service(
    binding: ServiceRouteBinding, row: ServiceScheduleRow,
    state: AppliedServiceState, match: EndpointMatch,
) -> tuple[
    RelativePrefixSnapshot | RelativePostExpansionState | None,
    tuple[str, ...], ReplayOutcome | None,
]:
    context = binding.context
    base = binding.seam_state
    _require(type(state) is AppliedServiceState,
             "service replay did not receive the applied-state contract")
    _require(
        state.state_id == _applied_state_id(row, context, state)
        and len(state.live_occurrences) <= state.peak_weight
        <= MAX_PEAK_WEIGHT,
        "applied service state is stale or exceeds the frontier cap",
    )
    _require(
        context.inherited_service_count == 0
        and "inherited_service" not in base.step_roles
        and not any(row.origin == "inherited_service"
                    for row in base.live_occurrences),
        "a second inherited service reached the replay binding",
    )
    base_by_id = {row.occurrence_id: row for row in base.live_occurrences}
    output = []
    pending_service_outputs = []
    for applied in state.live_occurrences:
        if applied.source_occurrence_id is not None:
            source = base_by_id.get(applied.source_occurrence_id)
            _require(
                source is not None and source.witness == applied.witness
                and source.owners == applied.owners,
                "applied service changed a surviving source occurrence",
            )
            output.append(source)
            continue
        pending_service_outputs.append(applied)
    service_outputs = []
    for applied in pending_service_outputs:
        occurrence = RelativeOccurrence.create(
            instance_ordinal=_next_ordinal(output, applied.witness),
            witness=applied.witness, owners=applied.owners,
            origin="inherited_service", operation_id=row.service_id,
            provenance_ids=_stable_provenance(
                row.service_id, (context.context_id,),
            ),
        )
        output.append(occurrence)
        service_outputs.append(occurrence)
    output_rows = _canonical_occurrences(output)
    _require(
        term_sum(tuple(row.witness for row in output_rows))
        == term_sum(tuple(row.witness for row in base.live_occurrences)),
        "applied service changed the exact seam tensor",
    )
    formal = context.formal_hole_witness
    if any(
        full_witness_class_id(row.witness) == full_witness_class_id(formal)
        or row.witness.column == formal.column
        for row in output_rows
    ):
        return None, (), ReplayOutcome(
            "protected_context_conflict", None, (), (_conflict(
                "formal_hole_live_or_collided", context_id=context.context_id,
                service_id=row.service_id,
            ),),
        )
    protected = tuple(
        (row.witness, row.owners)
        for row in context.live_occurrences if row.protected
    )
    if any(sum(
        actual.witness == witness and actual.owners == owners
        for actual in state.live_occurrences
    ) != 1 for witness, owners in protected):
        return None, (), ReplayOutcome(
            "protected_context_conflict", None, (), (_conflict(
                "protected_owner_not_restored", context_id=context.context_id,
                service_id=row.service_id,
            ),),
        )

    pending_outputs = list(service_outputs)
    extra_ids = []
    for extra in match.extra_output_terms:
        index = next((
            position for position, actual in enumerate(pending_outputs)
            if actual.witness == extra
        ), None)
        if index is None:
            wanted_class = full_witness_class_id(extra)
            index = next((
                position for position, actual in enumerate(pending_outputs)
                if full_witness_class_id(actual.witness) == wanted_class
            ), None)
        if index is None:
            return None, (), ReplayOutcome(
                "extra_output_obstruction", None, (extra,), (_conflict(
                    "extra_output_not_live_after_service",
                    context_id=context.context_id,
                    service_id=row.service_id,
                    witness_id=extra.term_sha256,
                ),),
            )
        extra_ids.append(pending_outputs.pop(index).occurrence_id)

    next_path = base.path_ids + (row.service_id,)
    next_kinds = base.step_kinds + ("context",)
    next_roles = base.step_roles + ("inherited_service",)
    peak = max(base.peak_weight, state.peak_weight, len(output_rows))
    if type(base) is RelativePrefixSnapshot:
        injected = RelativePrefixSnapshot.create(
            phase=base.phase, arm_id=base.arm_id,
            source_future_id=base.source_future_id,
            live_occurrences=output_rows,
            formal_obligation=base.formal_obligation,
            source_tensor_entries=base.source_tensor_entries,
            current_tensor_entries=base.current_tensor_entries,
            boundary_entries=base.boundary_entries,
            goal_pairs=base.goal_pairs, path_ids=next_path,
            step_kinds=next_kinds, step_roles=next_roles,
            peak_weight=peak,
        )
    else:
        injected = RelativePostExpansionState.create(
            arm_id=base.arm_id, source_future_id=base.source_future_id,
            live_occurrences=output_rows,
            formal_obligation=base.formal_obligation,
            source_tensor_entries=base.source_tensor_entries,
            conditional_tensor_entries=base.conditional_tensor_entries,
            boundary_entries=base.boundary_entries,
            goal_pairs=base.goal_pairs,
            remaining_resource_ids=base.remaining_resource_ids,
            used_resource_ids=base.used_resource_ids,
            path_ids=next_path, step_kinds=next_kinds,
            step_roles=next_roles, peak_weight=peak,
        )
    return injected, tuple(sorted(extra_ids)), None


def _prefix_to_expanded(
    binding: ServiceRouteBinding,
    state: RelativePrefixSnapshot | RelativePostExpansionState,
) -> tuple[RelativePostExpansionState | None, ReplayOutcome | None]:
    if type(state) is RelativePostExpansionState:
        return state, None
    current = state
    if current.phase == "before_formal_entrance":
        entrance, missing, reason = _apply_entrance(current, binding.cut)
        if entrance is None:
            return None, ReplayOutcome(
                "suffix_replay_failure", current.state_id, missing,
                (_conflict("formal_entrance:" + reason,
                           binding_id=binding.binding_id),),
            )
        current = entrance
    expanded, missing, reason = _apply_expansion(
        current, binding.foundation,
    )
    if expanded is None:
        status = (
            "column_collision" if reason.startswith((
                "column_collision", "ambiguous_owner_cancellation",
            ))
            else "extra_output_obstruction"
            if reason == "positive_expansion_frontier"
            else "protected_context_conflict"
            if reason == "formal_obligation_contamination"
            else "suffix_replay_failure"
        )
        return None, ReplayOutcome(
            status, current.state_id, missing,
            (_conflict("direct_expansion:" + reason,
                       binding_id=binding.binding_id),),
        )
    return expanded, None


def _repair_outcome(
    state: RelativePostExpansionState, binding: ServiceRouteBinding,
) -> tuple[ReplayOutcome, RelativePostExpansionState | None]:
    if not _clear_pair_interface(state, binding.consumer, binding.chart):
        return ReplayOutcome(
            "suffix_replay_failure", state.state_id, (), (_conflict(
                "unconsumed_pair_prerequisite",
                binding_id=binding.binding_id,
            ),),
        ), None
    repair = conditional_repair_preflight(state, binding.foundation)
    if not repair.ready or repair.state is None:
        return ReplayOutcome(
            "repair_replay_failure", state.state_id,
            repair.missing_terms, (_conflict(
                "repair:" + repair.reason, binding_id=binding.binding_id,
            ),),
        ), None
    return ReplayOutcome("conditional_suffix", repair.state.state_id), repair.state


def _extras_survive(
    final: RelativePostExpansionState | None, extra_ids: Sequence[str],
    binding: ServiceRouteBinding, service_id: str,
) -> ReplayOutcome | None:
    if final is None:
        return None
    live = {row.occurrence_id for row in final.live_occurrences}
    missing = tuple(sorted(set(extra_ids) - live))
    if not missing:
        return None
    return ReplayOutcome(
        "extra_output_obstruction", final.state_id, (), tuple(
            _conflict(
                "extra_output_consumed_or_canceled",
                binding_id=binding.binding_id, service_id=service_id,
                occurrence_id=occurrence_id,
            ) for occurrence_id in missing
        ),
    )


def _trace_factor_signs(
    source: TermWitness, target: TermWitness,
) -> tuple[int, int, int]:
    signs = []
    for left, right in zip(source.factors, target.factors, strict=True):
        sign = next((candidate for candidate in (-1, 1)
                     if tuple(candidate * value for value in left) == right),
                    None)
        _require(sign is not None,
                 "suffix trace gauge representatives are incompatible")
        signs.append(sign)
    result = tuple(signs)
    _require(len(result) == 3 and result[0] * result[1] * result[2] == 1,
             "suffix trace gauge changes a rank-one tensor")
    return result  # type: ignore[return-value]


def _trace_select(
    live: Sequence[RelativeOccurrence], required: Sequence[TermWitness],
) -> tuple[
    tuple[tuple[TermWitness, RelativeOccurrence], ...],
    tuple[TermWitness, ...], tuple[GaugeAdapter, ...],
]:
    pending = list(live)
    selected = []
    missing = []
    adapters = []
    for wanted in _canonical_witnesses(required):
        index = next((position for position, actual in enumerate(pending)
                      if actual.witness == wanted), None)
        if index is None:
            wanted_class = full_witness_class_id(wanted)
            index = next((
                position for position, actual in enumerate(pending)
                if full_witness_class_id(actual.witness) == wanted_class
            ), None)
        if index is None:
            missing.append(wanted)
            continue
        actual = pending.pop(index)
        selected.append((wanted, actual))
        if actual.witness != wanted:
            adapters.append(GaugeAdapter.create(
                source_witness=actual.witness, target_witness=wanted,
                factor_signs=_trace_factor_signs(actual.witness, wanted),
            ))
    return (
        tuple(selected), _canonical_witnesses(missing),
        tuple(sorted(adapters, key=lambda row: row.adapter_id)),
    )


def _trace_resources(
    state: RelativePrefixSnapshot | RelativePostExpansionState,
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    return (
        tuple(getattr(state, "remaining_resource_ids", ())),
        tuple(getattr(state, "used_resource_ids", ())),
    )


def _trace_cancellations(
    working: Sequence[RelativeOccurrence],
) -> tuple[tuple[str, str], ...]:
    """Replay maximal cancellation without making an opaque-ID choice."""

    _normalized, canceled, _collisions, _ambiguities = \
        _normalize_occurrences(working)
    return canceled


def _trace_prefix_step(
    before: RelativePrefixSnapshot,
    after: RelativePrefixSnapshot | RelativePostExpansionState | None,
    *, required: Sequence[TermWitness], produced: Sequence[TermWitness],
    operation_id: str, step_role: str, origin: str, reason: str,
    formal_owner: bool = False, a_plus: TermWitness | None = None,
    provenance_ids: Sequence[str] = (),
) -> ServiceSuffixStepTrace:
    selected, missing, adapters = _trace_select(
        before.live_occurrences, required,
    )
    selected_ids = tuple(sorted(
        row.occurrence_id for _wanted, row in selected
    ))
    generated: list[RelativeOccurrence] = []
    canceled: tuple[tuple[str, str], ...] = ()
    if not missing:
        working = [row for row in before.live_occurrences
                   if row.occurrence_id not in set(selected_ids)]
        owners = {owner for _wanted, row in selected for owner in row.owners}
        if formal_owner:
            owners.add(before.formal_obligation.formal_owner_id)
        provenance = _stable_provenance(operation_id, provenance_ids)
        if (owners and len(working) + len(tuple(produced)) <= MAX_PEAK_WEIGHT
                and not any(
                    full_witness_class_id(witness)
                    == before.formal_obligation.witness_class_id
                    for witness in produced
                )):
            for witness in _canonical_witnesses(produced):
                row_origin = (
                    "arm_cooutput"
                    if a_plus is not None and witness != a_plus else origin
                )
                occurrence = RelativeOccurrence.create(
                    instance_ordinal=_next_ordinal(working, witness),
                    witness=witness, owners=tuple(sorted(owners)),
                    origin=row_origin, operation_id=operation_id,
                    provenance_ids=provenance,
                )
                generated.append(occurrence)
                working.append(occurrence)
            canceled = _trace_cancellations(working)
    before_resources = _trace_resources(before)
    after_resources = None if after is None else _trace_resources(after)
    return ServiceSuffixStepTrace(
        step_role=step_role, operation_id=operation_id,
        required_terms=_canonical_witnesses(required),
        produced_terms=_canonical_witnesses(produced),
        relative_formal_witness=(
            before.formal_obligation.witness
            if step_role == "formal_A_entrance" else None
        ),
        before_state_id=before.state_id,
        before_occurrences=before.live_occurrences,
        selected_occurrence_ids=(() if missing else selected_ids),
        missing_terms=missing, gauge_adapters=adapters,
        produced_occurrences=_canonical_occurrences(generated),
        canceled_occurrence_pairs=canceled,
        after_occurrences=(None if after is None else after.live_occurrences),
        after_state_id=None if after is None else after.state_id,
        remaining_resource_ids_before=before_resources[0],
        used_resource_ids_before=before_resources[1],
        remaining_resource_ids_after=(
            None if after_resources is None else after_resources[0]
        ),
        used_resource_ids_after=(
            None if after_resources is None else after_resources[1]
        ),
        status="applied" if after is not None else "blocked",
        reason=reason,
    )


def _trace_operand_step(
    before: RelativePostExpansionState, operand: SuffixOperandRow,
    transition: object, *, step_role: str,
) -> ServiceSuffixStepTrace:
    step = transition.step
    selected_ids = tuple(step.consumed_occurrence_ids)
    selected_set = set(selected_ids)
    generated = []
    if step.produced_occurrence_ids:
        working = [row for row in before.live_occurrences
                   if row.occurrence_id not in selected_set]
        owners = tuple(sorted({
            owner for row in before.live_occurrences
            if row.occurrence_id in selected_set for owner in row.owners
        }))
        provenance = _stable_provenance(
            operand.operation_id,
            tuple(getattr(operand, "provenance_ids", ())),
        )
        origin = "X_chart" if step_role == "X_chart" else "R1_consumer"
        for witness in operand.produced_terms:
            occurrence = RelativeOccurrence.create(
                instance_ordinal=_next_ordinal(working, witness),
                witness=witness, owners=owners, origin=origin,
                operation_id=operand.operation_id,
                provenance_ids=provenance,
            )
            generated.append(occurrence)
            working.append(occurrence)
        _require(
            tuple(sorted(row.occurrence_id for row in generated))
            == tuple(step.produced_occurrence_ids),
            "suffix trace did not reproduce operand output occurrences",
        )
    after = transition.after
    before_resources = _trace_resources(before)
    after_resources = None if after is None else _trace_resources(after)
    return ServiceSuffixStepTrace(
        step_role=step_role, operation_id=operand.operation_id,
        required_terms=operand.required_terms,
        produced_terms=operand.produced_terms,
        relative_formal_witness=None,
        before_state_id=step.before_state_id,
        before_occurrences=before.live_occurrences,
        selected_occurrence_ids=selected_ids,
        missing_terms=step.missing_terms,
        gauge_adapters=transition.gauge_adapters,
        produced_occurrences=_canonical_occurrences(generated),
        canceled_occurrence_pairs=transition.canceled_occurrence_pairs,
        after_occurrences=(None if after is None else after.live_occurrences),
        after_state_id=None if after is None else after.state_id,
        remaining_resource_ids_before=before_resources[0],
        used_resource_ids_before=before_resources[1],
        remaining_resource_ids_after=(
            None if after_resources is None else after_resources[0]
        ),
        used_resource_ids_after=(
            None if after_resources is None else after_resources[1]
        ),
        status="applied" if after is not None else "blocked",
        reason=transition.reason,
    )


def _trace_resource_attach(
    before: RelativePostExpansionState,
    after: RelativePostExpansionState,
    chart: SuffixOperandRow,
) -> ServiceSuffixStepTrace:
    before_resources = _trace_resources(before)
    after_resources = _trace_resources(after)
    _require(
        before.live_occurrences == after.live_occurrences
        and not before_resources[0] and not before_resources[1]
        and after_resources[0] and not after_resources[1],
        "chart resource attachment changes a tensor occurrence",
    )
    return ServiceSuffixStepTrace(
        step_role="chart_resource_attach",
        operation_id=chart.operation_id,
        required_terms=(), produced_terms=(),
        relative_formal_witness=None,
        before_state_id=before.state_id,
        before_occurrences=before.live_occurrences,
        selected_occurrence_ids=(), missing_terms=(), gauge_adapters=(),
        produced_occurrences=(), canceled_occurrence_pairs=(),
        after_occurrences=after.live_occurrences,
        after_state_id=after.state_id,
        remaining_resource_ids_before=before_resources[0],
        used_resource_ids_before=before_resources[1],
        remaining_resource_ids_after=after_resources[0],
        used_resource_ids_after=after_resources[1],
        status="applied", reason="chart_resources_attached",
    )


def _trace_repair_step(
    before: RelativePostExpansionState, binding: ServiceRouteBinding,
    result: object,
) -> ServiceSuffixStepTrace:
    source = binding.foundation.operation_by_id[
        binding.foundation.repair_operation_id
    ]
    operation = literal_context_operation(source)
    selected, missing, adapters = _trace_select(
        before.live_occurrences, operation.required_terms,
    )
    context_ok = result.reason not in {
        "source_future_changed", "open_boundary_changed",
        "goal_partition_changed", "formal_owner_not_visible",
        "protected_m_source_absent", "protected_m_owner_changed",
        "sealed_anchor_changed", "repair_collision_column_live",
        "open_chart_resources",
    }
    selected_ids: tuple[str, ...] = ()
    generated = []
    canceled: tuple[tuple[str, str], ...] = ()
    if not missing and context_ok:
        selected_ids = tuple(sorted(
            row.occurrence_id for _wanted, row in selected
        ))
        selected_set = set(selected_ids)
        working = [row for row in before.live_occurrences
                   if row.occurrence_id not in selected_set]
        owners = tuple(sorted({
            owner for _wanted, row in selected for owner in row.owners
        }))
        provenance = _stable_provenance(
            operation.operation_id,
            tuple(getattr(source, "provenance_ids", ())),
            tuple(getattr(source, "derivation_ids", ())),
            tuple(getattr(source, "zero_step_ids", ())),
            tuple(getattr(source, "source_adaptation_ids", ())),
        )
        if owners:
            for witness in operation.produced_terms:
                occurrence = RelativeOccurrence.create(
                    instance_ordinal=_next_ordinal(working, witness),
                    witness=witness, owners=owners, origin="fixed_repair",
                    operation_id=operation.operation_id,
                    provenance_ids=provenance,
                )
                generated.append(occurrence)
                working.append(occurrence)
            canceled = _trace_cancellations(working)
    after = result.state
    before_resources = _trace_resources(before)
    after_resources = None if after is None else _trace_resources(after)
    return ServiceSuffixStepTrace(
        step_role="conditional_repair_preflight",
        operation_id=operation.operation_id,
        required_terms=operation.required_terms,
        produced_terms=operation.produced_terms,
        relative_formal_witness=None,
        before_state_id=before.state_id,
        before_occurrences=before.live_occurrences,
        selected_occurrence_ids=selected_ids,
        missing_terms=result.missing_terms,
        gauge_adapters=result.gauge_adapters,
        produced_occurrences=_canonical_occurrences(generated),
        canceled_occurrence_pairs=canceled,
        after_occurrences=(None if after is None else after.live_occurrences),
        after_state_id=None if after is None else after.state_id,
        remaining_resource_ids_before=before_resources[0],
        used_resource_ids_before=before_resources[1],
        remaining_resource_ids_after=(
            None if after_resources is None else after_resources[0]
        ),
        used_resource_ids_after=(
            None if after_resources is None else after_resources[1]
        ),
        status="applied" if result.ready and after is not None else "blocked",
        reason=result.reason,
    )


def _trace_atomic_step(
    before: RelativePostExpansionState, binding: ServiceRouteBinding,
    result: object,
) -> ServiceSuffixStepTrace:
    variant = binding.variant
    assert variant is not None
    selected, _missing, _seam_adapters = _trace_select(
        before.live_occurrences, variant.external_required_terms,
    )
    selected_by_endpoint: dict[str, RelativeOccurrence] = {}
    selected_pending = list(selected)
    endpoint_by_id = {row.endpoint_id: row for row in variant.endpoints}
    for endpoint_id in variant.external_required_endpoint_ids:
        wanted = endpoint_by_id[endpoint_id].witness
        index = next((position for position, (required, _actual)
                      in enumerate(selected_pending) if required == wanted),
                     None)
        if index is None:
            break
        _required, actual = selected_pending.pop(index)
        selected_by_endpoint[endpoint_id] = actual
    generated = []
    if result.produced_occurrence_ids:
        output_owners: dict[str, tuple[str, ...]] = {}
        for component in variant.owner_components:
            reachable = tuple(sorted({
                owner
                for endpoint_id, _owners in component.input_owner_bindings
                if endpoint_id in selected_by_endpoint
                for owner in selected_by_endpoint[endpoint_id].owners
            }))
            for endpoint_id, _placeholder in component.output_owner_bindings:
                output_owners[endpoint_id] = reachable
        selected_ids = set(result.consumed_occurrence_ids)
        working = [row for row in before.live_occurrences
                   if row.occurrence_id not in selected_ids]
        provenance = _stable_provenance(
            variant.variant_id, (variant.pair_id,),
            tuple(row.operation_id for row in variant.endpoints),
        )
        for endpoint_id in variant.external_produced_endpoint_ids:
            endpoint = endpoint_by_id[endpoint_id]
            occurrence = RelativeOccurrence.create(
                instance_ordinal=_next_ordinal(working, endpoint.witness),
                witness=endpoint.witness,
                owners=output_owners[endpoint_id], origin="atomic_R1_X",
                operation_id=variant.variant_id,
                provenance_ids=provenance,
            )
            generated.append(occurrence)
            working.append(occurrence)
        _require(
            tuple(sorted(row.occurrence_id for row in generated))
            == tuple(result.produced_occurrence_ids),
            "suffix trace did not reproduce atomic output occurrences",
        )
    after = (
        result.seam_state
        if result.seam_state.state_id != before.state_id else None
    )
    before_resources = _trace_resources(before)
    after_resources = None if after is None else _trace_resources(after)
    return ServiceSuffixStepTrace(
        step_role="atomic_R1_X", operation_id=variant.variant_id,
        required_terms=variant.external_required_terms,
        produced_terms=variant.external_produced_terms,
        relative_formal_witness=None,
        before_state_id=before.state_id,
        before_occurrences=before.live_occurrences,
        selected_occurrence_ids=result.consumed_occurrence_ids,
        missing_terms=result.missing_terms,
        gauge_adapters=result.gauge_adapters,
        produced_occurrences=_canonical_occurrences(generated),
        canceled_occurrence_pairs=result.canceled_occurrence_pairs,
        after_occurrences=(None if after is None else after.live_occurrences),
        after_state_id=None if after is None else after.state_id,
        remaining_resource_ids_before=before_resources[0],
        used_resource_ids_before=before_resources[1],
        remaining_resource_ids_after=(
            None if after_resources is None else after_resources[0]
        ),
        used_resource_ids_after=(
            None if after_resources is None else after_resources[1]
        ),
        status="applied" if after is not None else "blocked",
        reason=result.reason,
    )


def _extra_fates(
    match: EndpointMatch,
    injected: RelativePrefixSnapshot | RelativePostExpansionState | None,
    extra_ids: Sequence[str],
    final: RelativePrefixSnapshot | RelativePostExpansionState | None,
) -> tuple[tuple[str, str | None, str], ...]:
    ids = list(sorted(extra_ids))
    by_id = {} if injected is None else {
        row.occurrence_id: row for row in injected.live_occurrences
    }
    final_ids = set() if final is None else {
        row.occurrence_id for row in final.live_occurrences
    }
    rows = []
    pending = [by_id[row] for row in ids if row in by_id]
    for witness in _canonical_witnesses(match.extra_output_terms):
        index = next((position for position, row in enumerate(pending)
                      if row.witness == witness), None)
        if index is None:
            wanted_class = full_witness_class_id(witness)
            index = next((position for position, row in enumerate(pending)
                          if full_witness_class_id(row.witness)
                          == wanted_class), None)
        occurrence_id = None
        if index is not None:
            occurrence_id = pending.pop(index).occurrence_id
        fate = (
            "not_materialized" if occurrence_id is None else
            "survives" if occurrence_id in final_ids else
            "live_at_injection" if final is None else
            "consumed_or_canceled"
        )
        rows.append((witness.term_sha256, occurrence_id, fate))
    return tuple(sorted(rows, key=lambda row: (
        row[0], "" if row[1] is None else row[1], row[2],
    )))


def _suffix_trace(
    *, match: EndpointMatch,
    injected: RelativePrefixSnapshot | RelativePostExpansionState | None,
    extra_ids: Sequence[str], steps: Sequence[ServiceSuffixStepTrace],
    repair: ServiceSuffixStepTrace | None,
    final: RelativePrefixSnapshot | RelativePostExpansionState | None,
    outcome: ReplayOutcome, injection_reason: str,
) -> ServiceSuffixTrace:
    injected_resources = (
        None if injected is None else _trace_resources(injected)
    )
    final_resources = None if final is None else _trace_resources(final)
    return ServiceSuffixTrace(
        injection_status="applied" if injected is not None else "blocked",
        injection_reason=injection_reason,
        injected_phase=None if injected is None else getattr(
            injected, "phase", "post_expansion",
        ),
        injected_state_id=None if injected is None else injected.state_id,
        injected_occurrences=(
            None if injected is None else injected.live_occurrences
        ),
        injected_remaining_resource_ids=(
            None if injected_resources is None else injected_resources[0]
        ),
        injected_used_resource_ids=(
            None if injected_resources is None else injected_resources[1]
        ),
        extra_output_witness_ids=tuple(sorted(
            row.term_sha256 for row in match.extra_output_terms
        )),
        extra_output_occurrence_ids=tuple(sorted(set(extra_ids))),
        steps=tuple(steps), repair=repair,
        final_state_id=None if final is None else final.state_id,
        final_occurrences=(None if final is None else final.live_occurrences),
        final_remaining_resource_ids=(
            None if final_resources is None else final_resources[0]
        ),
        final_used_resource_ids=(
            None if final_resources is None else final_resources[1]
        ),
        extra_output_fates=_extra_fates(
            match, injected, extra_ids, final,
        ),
        status=outcome.status, after_state_id=outcome.after_state_id,
    )


def _prefix_to_expanded_trace(
    binding: ServiceRouteBinding,
    state: RelativePrefixSnapshot | RelativePostExpansionState,
) -> tuple[
    RelativePostExpansionState | None, ReplayOutcome | None,
    tuple[ServiceSuffixStepTrace, ...],
    RelativePrefixSnapshot | RelativePostExpansionState,
]:
    if type(state) is RelativePostExpansionState:
        return state, None, (), state
    current = state
    steps = []
    if current.phase == "before_formal_entrance":
        entrance, missing, reason = _apply_entrance(current, binding.cut)
        steps.append(_trace_prefix_step(
            current, entrance,
            required=tuple(row.witness for row in binding.cut.source_present),
            produced=tuple(binding.cut.produced_terms),
            operation_id=str(binding.cut.operation_id),
            step_role="formal_A_entrance", origin="formal_arm",
            reason=reason, formal_owner=True,
            a_plus=binding.cut.a_plus_witness,
            provenance_ids=tuple(getattr(
                current.formal_obligation, "provenance_ids", (),
            )),
        ))
        if entrance is None:
            return None, ReplayOutcome(
                "suffix_replay_failure", current.state_id, missing,
                (_conflict("formal_entrance:" + reason,
                           binding_id=binding.binding_id),),
            ), tuple(steps), current
        current = entrance
    raw = binding.foundation.operation_by_id[
        binding.foundation.direct_a_expansion_operation_id
    ]
    expansion = literal_context_operation(raw)
    provenance = _stable_provenance(
        expansion.operation_id,
        tuple(getattr(raw, "provenance_ids", ())),
        tuple(getattr(raw, "derivation_ids", ())),
        tuple(getattr(raw, "zero_step_ids", ())),
    )
    expanded, missing, reason = _apply_expansion(
        current, binding.foundation,
    )
    steps.append(_trace_prefix_step(
        current, expanded,
        required=expansion.required_terms,
        produced=expansion.produced_terms,
        operation_id=expansion.operation_id,
        step_role="direct_A_expansion", origin="A_expansion",
        reason=reason, provenance_ids=provenance,
    ))
    if expanded is None:
        status = (
            "column_collision" if reason.startswith((
                "column_collision", "ambiguous_owner_cancellation",
            ))
            else "extra_output_obstruction"
            if reason == "positive_expansion_frontier"
            else "protected_context_conflict"
            if reason == "formal_obligation_contamination"
            else "suffix_replay_failure"
        )
        return None, ReplayOutcome(
            status, current.state_id, missing,
            (_conflict("direct_expansion:" + reason,
                       binding_id=binding.binding_id),),
        ), tuple(steps), current
    return expanded, None, tuple(steps), expanded


class ServiceReplayBindings:
    """Callable ingress replay contract backed by exact route bindings."""

    def __init__(self, atlas: ServiceContextAtlas):
        _require(type(atlas) is ServiceContextAtlas,
                 "service replay bindings require a context atlas")
        self.atlas_id = atlas.atlas_id
        self._bindings: Mapping[str, ServiceRouteBinding] = {
            row.context.context_id: row for row in atlas.bindings
        }

    def __call__(
        self, row: ServiceScheduleRow, context: ServiceSeamContext,
        residual: ResidualDemand, state: AppliedServiceState,
        match: EndpointMatch,
    ) -> ReplayOutcome:
        binding = self._bindings.get(context.context_id)
        _require(binding is not None,
                 "service schedule reached an unbound causal context")
        _require(
            binding.context.context_id == context.context_id
            and row.residual_id == residual.residual_id == context.residual_id
            and row.pair_id == residual.pair_id == context.pair_id
            and row.arm_id == residual.arm_id == context.arm_id
            and row.mode == residual.mode == context.mode == binding.mode
            and row.seam == context.seam
            and row.atomic_variant_id == context.atomic_variant_id
            and row.service_id == match.service_id
            and match.residual_id == residual.residual_id,
            "schedule, residual, endpoint, and route binding disagree",
        )
        injected, extra_ids, rejected = _inject_service(
            binding, row, state, match,
        )
        if rejected is not None:
            trace = _suffix_trace(
                match=match, injected=None, extra_ids=(), steps=(),
                repair=None, final=None, outcome=rejected,
                injection_reason=rejected.status,
            )
            return ReplayOutcome(
                rejected.status, rejected.after_state_id,
                rejected.missing_terms, rejected.context_conflict_ids,
                trace,
            )
        assert injected is not None
        expanded, rejected, prefix_steps, last_state = (
            _prefix_to_expanded_trace(binding, injected)
        )
        route_steps = list(prefix_steps)
        if rejected is not None:
            extra_failure = _extras_survive(
                last_state, extra_ids, binding, row.service_id,
            )
            if extra_failure is not None:
                rejected = extra_failure
            trace = _suffix_trace(
                match=match, injected=injected, extra_ids=extra_ids,
                steps=route_steps, repair=None, final=last_state,
                outcome=rejected, injection_reason="applied",
            )
            return ReplayOutcome(
                rejected.status, rejected.after_state_id,
                rejected.missing_terms, rejected.context_conflict_ids,
                trace,
            )
        assert expanded is not None

        final: RelativePostExpansionState | None = None
        repair_trace = None
        seam = context.seam
        if binding.mode == "atomic":
            if seam == "before_conditional_repair":
                repair_result = conditional_repair_preflight(
                    expanded, binding.foundation,
                )
                repair_trace = _trace_repair_step(
                    expanded, binding, repair_result,
                )
                if not repair_result.ready or repair_result.state is None:
                    outcome = ReplayOutcome(
                        "repair_replay_failure", expanded.state_id,
                        repair_result.missing_terms, (_conflict(
                            "repair:" + repair_result.reason,
                            binding_id=binding.binding_id,
                        ),),
                    )
                    final = expanded
                else:
                    final = repair_result.state
                    outcome = ReplayOutcome(
                        "conditional_suffix", final.state_id,
                    )
            else:
                _require(seam in {
                    "before_formal_entrance", "before_A_expansion",
                    "before_atomic",
                }, "atomic service was placed at an illegal seam")
                prepared = attach_chart_resources(expanded, binding.chart)
                if prepared.state_id != expanded.state_id:
                    route_steps.append(_trace_resource_attach(
                        expanded, prepared, binding.chart,
                    ))
                assert binding.variant is not None
                result = apply_atomic_variant(
                    prepared, binding.variant,
                    foundation=binding.foundation,
                    forbidden_live_class_ids=(
                        binding.consumer.distinguished_required_class_id,
                        binding.chart.distinguished_required_class_id,
                    ),
                )
                route_steps.append(_trace_atomic_step(
                    prepared, binding, result,
                ))
                if result.repair is not None:
                    repair_trace = _trace_repair_step(
                        result.seam_state, binding, result.repair,
                    )
                if result.status == "conditional_suffix" \
                        and result.after is not None:
                    outcome = ReplayOutcome(
                        "conditional_suffix", result.after.state_id,
                    )
                    final = result.after
                else:
                    status = (
                        "repair_replay_failure" if result.repair is not None
                        else "column_collision" if result.collision_columns
                        else "extra_output_obstruction"
                        if result.reason == "positive_expansion_frontier"
                        else "owner_resource_mismatch"
                        if "owner" in result.reason or "resource" in result.reason
                        else "suffix_replay_failure"
                    )
                    outcome = ReplayOutcome(
                        status, result.seam_state.state_id,
                        result.missing_terms, (_conflict(
                            "atomic:" + result.reason,
                            binding_id=binding.binding_id,
                        ),),
                    )
                    final = result.seam_state
        else:
            if seam in {
                "before_formal_entrance", "before_A_expansion",
                "before_first_pair_step",
            }:
                detail = replay_ordered_arm_detail(
                    expanded, binding.consumer, binding.chart,
                    order=binding.mode, pair_id=binding.pair_id,
                    common_trace_id=str(binding.common_trace_id),
                    prefix_admissibility=binding.prefix_admissibility,
                    foundation=binding.foundation,
                    admissibility_prefix=binding.source_prefix,
                )
                if detail.before.state_id != expanded.state_id:
                    route_steps.append(_trace_resource_attach(
                        expanded, detail.before, binding.chart,
                    ))
                current = detail.before
                operands = {
                    "R1_consumer": binding.consumer,
                    "X_chart": binding.chart,
                }
                for transition in detail.transitions:
                    role = transition.step.step_role
                    if transition.step.status == "not_reached":
                        continue
                    route_steps.append(_trace_operand_step(
                        current, operands[role], transition,
                        step_role=role,
                    ))
                    if transition.after is not None:
                        current = transition.after
                if detail.repair is not None:
                    repair_trace = _trace_repair_step(
                        detail.seam_state, binding, detail.repair,
                    )
                if detail.attempt.status == "conditional_suffix" \
                        and detail.repair is not None \
                        and detail.repair.state is not None:
                    final = detail.repair.state
                    outcome = ReplayOutcome(
                        "conditional_suffix", final.state_id,
                    )
                else:
                    status = (
                        "repair_replay_failure"
                        if detail.repair is not None else
                        "column_collision"
                        if detail.attempt.collision_columns else
                        "suffix_replay_failure"
                    )
                    outcome = ReplayOutcome(
                        status, detail.seam_state.state_id,
                        detail.attempt.missing_terms, (_conflict(
                            "ordered:" + str(detail.attempt.failed_stage),
                            binding_id=binding.binding_id,
                        ),),
                    )
                    final = detail.seam_state
            elif seam == "between_pair_steps":
                second, role = (
                    (binding.chart, "X_chart")
                    if binding.mode == "R_then_X" else
                    (binding.consumer, "R1_consumer")
                )
                transition = apply_relative_operand(
                    expanded, second, step_role=role,
                )
                route_steps.append(_trace_operand_step(
                    expanded, second, transition, step_role=role,
                ))
                if transition.after is None:
                    status = (
                        "column_collision" if transition.step.collision_columns
                        else "extra_output_obstruction"
                        if transition.reason == "positive_expansion_frontier"
                        else "suffix_replay_failure"
                    )
                    outcome = ReplayOutcome(
                        status, expanded.state_id,
                        transition.step.missing_terms, (_conflict(
                            "second_pair_step:" + transition.reason,
                            binding_id=binding.binding_id,
                        ),),
                    )
                    final = expanded
                else:
                    repair_result = conditional_repair_preflight(
                        transition.after, binding.foundation,
                    )
                    repair_trace = _trace_repair_step(
                        transition.after, binding, repair_result,
                    )
                    if not repair_result.ready \
                            or repair_result.state is None:
                        outcome = ReplayOutcome(
                            "repair_replay_failure",
                            transition.after.state_id,
                            repair_result.missing_terms, (_conflict(
                                "repair:" + repair_result.reason,
                                binding_id=binding.binding_id,
                            ),),
                        )
                        final = transition.after
                    else:
                        final = repair_result.state
                        outcome = ReplayOutcome(
                            "conditional_suffix", final.state_id,
                        )
            elif seam == "before_conditional_repair":
                repair_result = conditional_repair_preflight(
                    expanded, binding.foundation,
                )
                repair_trace = _trace_repair_step(
                    expanded, binding, repair_result,
                )
                if not repair_result.ready or repair_result.state is None:
                    outcome = ReplayOutcome(
                        "repair_replay_failure", expanded.state_id,
                        repair_result.missing_terms, (_conflict(
                            "repair:" + repair_result.reason,
                            binding_id=binding.binding_id,
                        ),),
                    )
                    final = expanded
                else:
                    final = repair_result.state
                    outcome = ReplayOutcome(
                        "conditional_suffix", final.state_id,
                    )
            else:
                raise Plan24ServiceLiftError(
                    "sequential service was placed at an illegal seam"
                )

        extra_failure = _extras_survive(
            final, extra_ids, binding, row.service_id,
        )
        if extra_failure is not None:
            outcome = extra_failure
        if outcome.status == "conditional_suffix":
            _require(final is not None and not final.remaining_resource_ids,
                     "successful service replay left a chart resource open")
            protected = tuple(
                (row.witness, row.owners)
                for row in context.live_occurrences if row.protected
            )
            if any(sum(
                actual.witness == witness and actual.owners == owners
                for actual in final.live_occurrences
            ) != 1 for witness, owners in protected):
                outcome = ReplayOutcome(
                    "protected_context_conflict", final.state_id, (), (
                        _conflict(
                            "protected_owner_changed_during_suffix",
                            binding_id=binding.binding_id,
                        ),
                    ),
                )
            _require(
                final.step_roles.count("inherited_service") == 1
                and all(full_witness_class_id(row.witness)
                        != final.formal_obligation.witness_class_id
                        for row in final.live_occurrences),
                "successful route lost its one-service/non-live-hole invariant",
            )
        trace = _suffix_trace(
            match=match, injected=injected, extra_ids=extra_ids,
            steps=route_steps, repair=repair_trace, final=final,
            outcome=outcome, injection_reason="applied",
        )
        return ReplayOutcome(
            outcome.status, outcome.after_state_id, outcome.missing_terms,
            outcome.context_conflict_ids, trace,
        )


def bind_service_replay(atlas: ServiceContextAtlas) -> ServiceReplayBindings:
    """Return the callback consumed by ``evaluate_service_join``/execution."""

    return ServiceReplayBindings(atlas)


# A name that reads naturally in the coordinator while keeping the more
# explicit compiler name above as the primary public API.
compile_service_lift_atlas = compile_service_context_atlas


__all__ = [
    "Plan24ServiceLiftError", "RelativePrefixSnapshot",
    "ServiceContextAtlas", "ServiceReplayBindings", "ServiceRouteBinding",
    "bind_service_replay", "compile_service_context_atlas",
    "compile_service_lift_atlas",
]
