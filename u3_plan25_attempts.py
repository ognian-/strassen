#!/usr/bin/env python3
"""Semantic Plan-25 identity and one-service replay outcomes.

The atlas in this module is intentionally not a second certificate layer.
Logical rows are keyed by the underlying root and directed service; concrete
realizations retain their seam, inherited atomic variant, literal failure
charge, and seven-coordinate cost.  Raw immutable Plan-24 states stay on the
outcomes so downstream analysis and the independent checker can replay the
science instead of trusting opaque row hashes.

This is the compact transaction kernel.  It executes exact service
replacement, the frozen ordered/atomic Plan-24 suffix, and the paired
collapsed K4 presentation in the same source, service, chart-resource, and
repair context.  A collapsed replay is marked incomplete only when an
explicitly injected fixture omits the K4 operation itself.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from plan14_records import add_sparse
from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from plan24_fixture_data import (
    MAX_PEAK_WEIGHT, PROTECTED_ANCHOR_COLUMNS, REPAIR_COLLISION_COLUMN,
)
from plan24_records import (
    AtomicVariant, GaugeAdapter, RelativeOccurrence,
    RelativePostExpansionState,
)
from plan25_fixture_data import (
    DIRECT_A_EXPANSION_OPERATION_ID, EXPECTED_EXCEPTIONAL_ROOT_COUNT,
    EXPECTED_LOGICAL_ROW_COUNT, EXPECTED_SERVICE_COUNT,
    NATIVE_M_CONSUMER_OPERATION_ID, PROTECTED_M_WITNESS_ID,
    SIGNED_K4_RIGHT_FACE_OPERATION_ID,
)
from u3_plan22_context import literal_context_operation
from u3_plan24_lift import (
    apply_atomic_variant, apply_relative_operand, attach_chart_resources,
    conditional_repair_preflight,
)
from u3_plan24_service_lift import RelativePrefixSnapshot
from u3_plan25_replay import (
    RootKey, RootSeams, SeamAtlas, SeamKey, SeamState,
    ServiceReadiness, SEAM_BEFORE_ATOMIC, SEAM_BEFORE_ENTRANCE,
    SEAM_BEFORE_EXPANSION, SEAM_BEFORE_FIRST_PAIR, SEAM_BEFORE_REPAIR,
    SEAM_BETWEEN_PAIR, compile_seam_atlas,
)


PRESENTATION_EXPANDED = "expanded_exceptional"
PRESENTATION_COLLAPSED = "paired_collapsed_k4"
IDENTITY_SERVICE = None


class Plan25AttemptError(ValueError):
    """A semantic attempt, failure charge, or coverage partition is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan25AttemptError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _witness_key(row: TermWitness) -> tuple[object, ...]:
    return row.term_key, full_witness_class_id(row), row.term_sha256


def _witnesses(rows: Iterable[TermWitness]) -> tuple[TermWitness, ...]:
    return tuple(sorted(rows, key=_witness_key))


def _counter(
    rows: Iterable[TermWitness], *, classes: bool = False,
) -> tuple[tuple[str, int], ...]:
    key = full_witness_class_id if classes else lambda row: row.term_sha256
    return tuple(sorted(Counter(key(row) for row in rows).items()))


OwnerCounter = tuple[
    tuple[tuple[object, ...], tuple[str, ...], int], ...
]


def _owner_witness_key(row: TermWitness) -> tuple[object, ...]:
    """An explicit full witness key for owner-decorated comparison."""

    return (
        row.column, row.entries, row.factors, row.spatial_class,
        row.profile, row.flexible, row.term_sha256,
    )


def _owner_counter(rows: Iterable[RelativeOccurrence]) -> OwnerCounter:
    counts = Counter(
        (_owner_witness_key(row.witness), tuple(row.owners)) for row in rows
    )
    return tuple(sorted(
        ((witness, owners, multiplicity)
         for (witness, owners), multiplicity in counts.items()),
        key=repr,
    ))


def _valid_owner_counter(value: OwnerCounter) -> bool:
    return bool(
        value == tuple(sorted(value, key=repr))
        and len({(witness, owners) for witness, owners, _count in value})
        == len(value)
        and all(
            type(witness) is tuple
            and owners == tuple(sorted(set(owners)))
            and type(multiplicity) is int and multiplicity > 0
            for witness, owners, multiplicity in value
        )
    )


def _owner_counter_witness_projection(
    value: OwnerCounter,
) -> tuple[tuple[tuple[object, ...], int], ...]:
    counts: Counter[tuple[object, ...]] = Counter()
    for witness, _owners, multiplicity in value:
        counts[witness] += multiplicity
    return tuple(sorted(counts.items(), key=repr))


def _canonical_occurrences(
    rows: Iterable[RelativeOccurrence],
) -> tuple[RelativeOccurrence, ...]:
    return tuple(sorted(rows, key=lambda row: (
        row.witness.term_key, full_witness_class_id(row.witness),
        row.instance_ordinal, row.occurrence_id,
    )))


def _next_ordinal(
    rows: Sequence[RelativeOccurrence], witness: TermWitness,
) -> int:
    wanted = full_witness_class_id(witness)
    values = tuple(
        row.instance_ordinal for row in rows
        if full_witness_class_id(row.witness) == wanted
    )
    return 0 if not values else max(values) + 1


def _negated_entries(
    entries: tuple[tuple[int, int], ...],
) -> tuple[tuple[int, int], ...]:
    return tuple((index, -value) for index, value in entries)


def _factor_signs(
    source: TermWitness, target: TermWitness,
) -> tuple[int, int, int]:
    signs = []
    for left, right in zip(source.factors, target.factors, strict=True):
        sign = next((
            1 if a == b else -1
            for a, b in zip(left, right, strict=True) if a or b
        ), 1)
        _require(tuple(sign * value for value in left) == right,
                 "service gauge is not a factor-sign change")
        signs.append(sign)
    result = tuple(signs)
    _require(len(result) == 3 and result[0] * result[1] * result[2] == 1,
             "service gauge changes the rank-one tensor")
    return result  # type: ignore[return-value]


def _select(
    live: Sequence[RelativeOccurrence], required: Sequence[TermWitness],
) -> tuple[
    tuple[tuple[TermWitness, RelativeOccurrence], ...],
    tuple[TermWitness, ...], tuple[GaugeAdapter, ...],
]:
    pending = list(live)
    selected = []
    missing = []
    adapters = []
    for wanted in _witnesses(required):
        index = next((i for i, actual in enumerate(pending)
                      if actual.witness == wanted), None)
        if index is None:
            wanted_class = full_witness_class_id(wanted)
            index = next((i for i, actual in enumerate(pending)
                          if full_witness_class_id(actual.witness)
                          == wanted_class), None)
        if index is None:
            missing.append(wanted)
            continue
        actual = pending.pop(index)
        selected.append((wanted, actual))
        if actual.witness != wanted:
            adapters.append(GaugeAdapter.create(
                source_witness=actual.witness, target_witness=wanted,
                factor_signs=_factor_signs(actual.witness, wanted),
            ))
    return (
        tuple(selected), _witnesses(missing),
        tuple(sorted(adapters, key=lambda row: row.adapter_id)),
    )


def _atomic_component_edges(
    before: RelativePostExpansionState, variant: AtomicVariant, result: object,
) -> tuple[tuple[str, str], ...]:
    """Bind an applied atomic variant's external ports componentwise.

    ``AtomicVariant.owner_components`` is the frozen Plan-24 connectivity
    partition.  Reconstructing the same endpoint-to-occurrence bindings used
    by ``apply_atomic_variant`` prevents an aggregate batch event from
    inventing causal paths between disconnected chart/consumer components.
    """

    seam_state = getattr(result, "seam_state")
    applied = bool(
        seam_state.state_id != before.state_id
        and variant.variant_id in seam_state.path_ids
    )
    if not applied:
        return ()

    selected, missing, _adapters = _select(
        before.live_occurrences, variant.external_required_terms,
    )
    _require(not missing, "applied atomic edge ledger lost a live input")
    endpoint_by_id = {row.endpoint_id: row for row in variant.endpoints}
    selected_pending = list(selected)
    input_by_endpoint: dict[str, RelativeOccurrence] = {}
    for endpoint_id in variant.external_required_endpoint_ids:
        wanted = endpoint_by_id[endpoint_id].witness
        index = next((
            position for position, (required, _actual)
            in enumerate(selected_pending) if required == wanted
        ), None)
        _require(index is not None,
                 "atomic causal input lost its endpoint binding")
        _required, occurrence = selected_pending.pop(index)
        input_by_endpoint[endpoint_id] = occurrence
    _require(not selected_pending,
             "atomic causal input retained an unbound occurrence")

    output_owners: dict[str, tuple[str, ...]] = {}
    for component in variant.owner_components:
        input_ids = tuple(
            endpoint_id for endpoint_id, _owners
            in component.input_owner_bindings
        )
        owners = tuple(sorted({
            owner for endpoint_id in input_ids
            for owner in input_by_endpoint[endpoint_id].owners
        }))
        for endpoint_id, _placeholder in component.output_owner_bindings:
            output_owners[endpoint_id] = owners

    selected_ids = {
        row.occurrence_id for row in input_by_endpoint.values()
    }
    working = [
        row for row in before.live_occurrences
        if row.occurrence_id not in selected_ids
    ]
    provenance = tuple(sorted({
        variant.variant_id, variant.pair_id,
        *(row.operation_id for row in variant.endpoints),
    }))
    output_by_endpoint: dict[str, RelativeOccurrence] = {}
    for endpoint_id in variant.external_produced_endpoint_ids:
        endpoint = endpoint_by_id[endpoint_id]
        _require(bool(output_owners.get(endpoint_id)),
                 "applied atomic causal output is ownerless")
        occurrence = RelativeOccurrence.create(
            instance_ordinal=_next_ordinal(working, endpoint.witness),
            witness=endpoint.witness, owners=output_owners[endpoint_id],
            origin="atomic_R1_X", operation_id=variant.variant_id,
            provenance_ids=provenance,
        )
        output_by_endpoint[endpoint_id] = occurrence
        working.append(occurrence)

    _require(
        tuple(sorted(selected_ids))
        == tuple(getattr(result, "consumed_occurrence_ids"))
        and tuple(sorted(
            row.occurrence_id for row in output_by_endpoint.values()
        )) == tuple(getattr(result, "produced_occurrence_ids")),
        "atomic causal endpoint binding disagrees with literal execution",
    )
    edges = {
        (input_by_endpoint[input_id].occurrence_id,
         output_by_endpoint[output_id].occurrence_id)
        for component in variant.owner_components
        for input_id, _owners in component.input_owner_bindings
        for output_id, _owners in component.output_owner_bindings
        if input_id in input_by_endpoint and output_id in output_by_endpoint
    }
    _require(
        all(left in selected_ids for left, _right in edges)
        and all(
            right in {row.occurrence_id
                      for row in output_by_endpoint.values()}
            for _left, right in edges
        ),
        "atomic causal edge escaped its external endpoint ledger",
    )
    return tuple(sorted(edges))


def _provenance(operation_id: str, value: object = None) -> tuple[str, ...]:
    values = {operation_id}
    for name in (
        "provenance_ids", "derivation_ids", "zero_step_ids",
        "source_adaptation_ids",
    ):
        values.update(tuple(getattr(value, name, ())))
    return tuple(sorted(row for row in values if _valid_id(row)))


@dataclass(frozen=True, slots=True)
class TypedEffect:
    """Literal and harmless-gauge sides of one directed operation."""

    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    required_literal_counter: tuple[tuple[str, int], ...]
    produced_literal_counter: tuple[tuple[str, int], ...]
    required_class_counter: tuple[tuple[str, int], ...]
    produced_class_counter: tuple[tuple[str, int], ...]
    exact_729: bool

    def __post_init__(self) -> None:
        _require(
            self.required_terms == _witnesses(self.required_terms)
            and self.produced_terms == _witnesses(self.produced_terms)
            and self.required_literal_counter
            == _counter(self.required_terms)
            and self.produced_literal_counter
            == _counter(self.produced_terms)
            and self.required_class_counter
            == _counter(self.required_terms, classes=True)
            and self.produced_class_counter
            == _counter(self.produced_terms, classes=True)
            and self.exact_729
            == (term_sum(self.required_terms) == term_sum(self.produced_terms)),
            "typed effect lost its literal sides or exact arithmetic",
        )

    @classmethod
    def create(
        cls, required: Sequence[TermWitness], produced: Sequence[TermWitness],
    ) -> "TypedEffect":
        left, right = _witnesses(required), _witnesses(produced)
        return cls(
            left, right, _counter(left), _counter(right),
            _counter(left, classes=True), _counter(right, classes=True),
            term_sum(left) == term_sum(right),
        )

    @classmethod
    def identity(cls) -> "TypedEffect":
        return cls.create((), ())

    def to_data(self) -> dict[str, object]:
        return {
            "required_literal_counter": [list(row)
                                         for row in self.required_literal_counter],
            "produced_literal_counter": [list(row)
                                         for row in self.produced_literal_counter],
            "required_class_counter": [list(row)
                                       for row in self.required_class_counter],
            "produced_class_counter": [list(row)
                                       for row in self.produced_class_counter],
            "exact_729": self.exact_729,
        }

    @property
    def required_witness_keys(self) -> tuple[tuple[object, ...], ...]:
        return tuple(_witness_key(row) for row in self.required_terms)

    @property
    def produced_witness_keys(self) -> tuple[tuple[object, ...], ...]:
        return tuple(_witness_key(row) for row in self.produced_terms)

    @property
    def full_witness_sides(self) -> tuple[
        tuple[tuple[object, ...], ...], tuple[tuple[object, ...], ...]
    ]:
        return self.required_witness_keys, self.produced_witness_keys


@dataclass(frozen=True, slots=True, order=True)
class AttemptKey:
    """One member of a logical root/service realization family."""

    root: RootKey
    service_id: str | None
    presentation_kind: str
    seam: str
    atomic_variant_id: str | None
    realization_ordinal: int

    def __post_init__(self) -> None:
        _require(
            (self.service_id is None or _valid_id(self.service_id))
            and self.presentation_kind in {
                PRESENTATION_EXPANDED, PRESENTATION_COLLAPSED,
            }
            and self.seam in {
                "identity", SEAM_BEFORE_ENTRANCE, SEAM_BEFORE_EXPANSION,
                SEAM_BEFORE_FIRST_PAIR, SEAM_BETWEEN_PAIR,
                SEAM_BEFORE_ATOMIC, SEAM_BEFORE_REPAIR,
            }
            and (self.atomic_variant_id is None
                 or _valid_id(self.atomic_variant_id))
            and type(self.realization_ordinal) is int
            and self.realization_ordinal >= 0,
            "attempt key lost its semantic placement or ordinal",
        )


@dataclass(frozen=True, slots=True)
class FailureCharge:
    """The literal first-failure payload required by Plan 25 section 8."""

    first_predicate: str
    seam: str
    atomic_variant_id: str | None
    required_literal_counter: tuple[tuple[str, int], ...]
    available_literal_counter: tuple[tuple[str, int], ...]
    required_class_counter: tuple[tuple[str, int], ...]
    available_class_counter: tuple[tuple[str, int], ...]
    protected_port_state: tuple[object, ...]
    boundary_entries: tuple[tuple[int, int], ...]
    goal_pairs: tuple[tuple[int, int], ...]
    remaining_resource_ids: tuple[str, ...]
    used_resource_ids: tuple[str, ...]
    collision_columns: tuple[int, ...]
    exact_reason: str = ""

    def __post_init__(self) -> None:
        _require(
            type(self.first_predicate) is str and bool(self.first_predicate)
            and type(self.seam) is str and bool(self.seam)
            and (self.atomic_variant_id is None
                 or _valid_id(self.atomic_variant_id))
            and self.required_literal_counter
            == tuple(sorted(self.required_literal_counter))
            and self.available_literal_counter
            == tuple(sorted(self.available_literal_counter))
            and self.required_class_counter
            == tuple(sorted(self.required_class_counter))
            and self.available_class_counter
            == tuple(sorted(self.available_class_counter))
            and len(self.protected_port_state) == 5
            and self.protected_port_state[0] in {
                "source_live", "open", "restored_lineage",
                "restored_disconnected", "duplicate", "opposite",
            }
            and type(self.protected_port_state[1]) is int
            and self.protected_port_state[1] >= 0
            and type(self.protected_port_state[2]) is bool
            and type(self.protected_port_state[3]) is int
            and self.protected_port_state[3] >= 0
            and type(self.protected_port_state[4]) is tuple
            and self.remaining_resource_ids
            == tuple(sorted(set(self.remaining_resource_ids)))
            and self.used_resource_ids
            == tuple(sorted(set(self.used_resource_ids)))
            and not (set(self.remaining_resource_ids)
                     & set(self.used_resource_ids))
            and self.collision_columns
            == tuple(sorted(set(self.collision_columns)))
            and type(self.exact_reason) is str and bool(self.exact_reason),
            "failure charge is not a canonical literal payload",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "first_predicate": self.first_predicate, "seam": self.seam,
            "atomic_variant_id": self.atomic_variant_id,
            "required_literal_counter": [list(row)
                                         for row in self.required_literal_counter],
            "available_literal_counter": [list(row)
                                          for row in self.available_literal_counter],
            "required_class_counter": [list(row)
                                       for row in self.required_class_counter],
            "available_class_counter": [list(row)
                                        for row in self.available_class_counter],
            "protected_port_state": [
                self.protected_port_state[0],
                self.protected_port_state[1],
                self.protected_port_state[2],
                self.protected_port_state[3],
                [list(row) for row in self.protected_port_state[4]],
            ],
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pairs": [list(row) for row in self.goal_pairs],
            "remaining_resource_ids": list(self.remaining_resource_ids),
            "used_resource_ids": list(self.used_resource_ids),
            "collision_columns": list(self.collision_columns),
            "exact_reason": self.exact_reason,
        }

    # Checker-facing semantic spellings.  These are aliases, not a second
    # payload: the independent replay compares class multiplicities here and
    # the producer additionally retains literal counters above.
    @property
    def predicate(self) -> str:
        return self.first_predicate

    @property
    def required_counter(self) -> tuple[tuple[str, int], ...]:
        return self.required_class_counter

    @property
    def available_counter(self) -> tuple[tuple[str, int], ...]:
        return self.available_class_counter

    @property
    def remaining_resources(self) -> tuple[str, ...]:
        return self.remaining_resource_ids

    @property
    def used_resources(self) -> tuple[str, ...]:
        return self.used_resource_ids


@dataclass(frozen=True, slots=True)
class TransitionEvent:
    operation_id: str
    role: str
    before_state_id: str
    after_state_id: str | None
    consumed_occurrence_ids: tuple[str, ...]
    produced_occurrence_ids: tuple[str, ...]
    canceled_occurrence_pairs: tuple[tuple[str, str], ...]
    missing_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    collision_columns: tuple[int, ...]
    reason: str
    # Ordinary directed operations have one connected owner component, so
    # their occurrence edges are the consumed/produced Cartesian product.
    # Atomic variants may have several disconnected components and must carry
    # their exact componentwise ledger here.  An empty tuple means "derive the
    # ordinary product" only for an applied non-atomic event.
    causal_occurrence_edges: tuple[tuple[str, str], ...] = ()

    @property
    def applied(self) -> bool:
        return bool(
            self.after_state_id is not None
            and self.after_state_id != self.before_state_id
        )

    def to_data(self) -> dict[str, object]:
        return {
            "operation_id": self.operation_id,
            "role": self.role,
            "before_state_id": self.before_state_id,
            "after_state_id": self.after_state_id,
            "applied": self.applied,
            "consumed_occurrence_ids": list(self.consumed_occurrence_ids),
            "produced_occurrence_ids": list(self.produced_occurrence_ids),
            "canceled_occurrence_pairs": [
                list(row) for row in self.canceled_occurrence_pairs
            ],
            "missing_terms": [row.to_data() for row in self.missing_terms],
            "collision_columns": list(self.collision_columns),
            "reason": self.reason,
            "causal_occurrence_edges": [
                list(row) for row in self.causal_occurrence_edges
            ],
        }


@dataclass(frozen=True, slots=True)
class AttemptTrace:
    """Literal causal trace retained for restoration/paired comparison rows."""

    protected_input_occurrence_id: str
    transition_events: tuple[TransitionEvent, ...]
    causal_edges: tuple[tuple[str, str], ...]
    restoration_operation_id: str | None
    restored_occurrence_id: str | None
    checkpoint_state_id: str | None
    remaining_suffix_operation_ids: tuple[str, ...]
    # Prefix snapshots intentionally have no resource fields.  These two
    # ledgers bind the logical chart obligation at the exact checkpoint even
    # when restoration occurs before the A expansion materializes a post
    # state.
    checkpoint_remaining_resource_ids: tuple[str, ...] = ()
    checkpoint_used_resource_ids: tuple[str, ...] = ()

    def to_data(self) -> dict[str, object]:
        return {
            "protected_input_occurrence_id": (
                self.protected_input_occurrence_id
            ),
            "transition_events": [
                row.to_data() for row in self.transition_events
            ],
            "causal_edges": [list(row) for row in self.causal_edges],
            "restoration_operation_id": self.restoration_operation_id,
            "restored_occurrence_id": self.restored_occurrence_id,
            "checkpoint_state_id": self.checkpoint_state_id,
            "remaining_suffix_operation_ids": list(
                self.remaining_suffix_operation_ids
            ),
            "checkpoint_remaining_resource_ids": list(
                self.checkpoint_remaining_resource_ids
            ),
            "checkpoint_used_resource_ids": list(
                self.checkpoint_used_resource_ids
            ),
        }


@dataclass(frozen=True, slots=True)
class PairedCollapsedOutcome:
    """Same-service K4 comparison nested under one native realization."""

    root: RootKey
    service_id: str | None
    original_seam: str
    status: str
    typed_effect: TypedEffect
    cost7: tuple[int, int, int, int, int, int, int]
    failure_class: str | None
    failure_charge: FailureCharge | None
    effect_compatible: bool
    algebraic_complement: bool
    coordinate_success: bool
    exact_729_replay: bool
    original_protected_m_untouched: bool
    comparison_charges_second_service: bool
    expanded_terminal_owner_counter: OwnerCounter | None
    collapsed_terminal_owner_counter: OwnerCounter
    inherited_owner_agreement: bool | None
    classification: str
    trace: tuple[str, ...] = field(compare=False, repr=False)

    def __post_init__(self) -> None:
        _require(
            (self.service_id is None or _valid_id(self.service_id))
            and type(self.original_seam) is str and bool(self.original_seam)
            and type(self.status) is str and bool(self.status)
            and len(self.cost7) == 7
            and all(type(row) is int and row >= 0 for row in self.cost7)
            and ((self.failure_class is None)
                 == (self.failure_charge is None))
            and (self.failure_charge is None
                 or self.failure_charge.first_predicate == self.failure_class)
            and type(self.effect_compatible) is bool
            and type(self.algebraic_complement) is bool
            and type(self.coordinate_success) is bool
            and type(self.exact_729_replay) is bool
            and type(self.original_protected_m_untouched) is bool
            and self.comparison_charges_second_service is False
            and (
                self.expanded_terminal_owner_counter is None
                or _valid_owner_counter(self.expanded_terminal_owner_counter)
            )
            and _valid_owner_counter(self.collapsed_terminal_owner_counter)
            and (
                self.inherited_owner_agreement is None
                if (
                    self.expanded_terminal_owner_counter is None
                    or _owner_counter_witness_projection(
                        self.expanded_terminal_owner_counter
                    ) != _owner_counter_witness_projection(
                        self.collapsed_terminal_owner_counter
                    )
                )
                else self.inherited_owner_agreement
                == (self.expanded_terminal_owner_counter
                    == self.collapsed_terminal_owner_counter)
            )
            and self.classification == "known_k4_collapsed",
            "paired K4 outcome charged a service or forged a replay verdict",
        )

    @property
    def seam(self) -> str:
        return f"collapsed:{self.original_seam}"

    @property
    def atomic_variant_id(self) -> str | None:
        return None if self.failure_charge is None \
            else self.failure_charge.atomic_variant_id

    @property
    def presentation_kind(self) -> str:
        return PRESENTATION_COLLAPSED

    def to_data(self) -> dict[str, object]:
        return {
            "root": self.root.to_data(), "service_id": self.service_id,
            "original_seam": self.original_seam, "status": self.status,
            "typed_effect": self.typed_effect.to_data(),
            "cost7": list(self.cost7), "failure_class": self.failure_class,
            "failure_charge": (
                None if self.failure_charge is None
                else self.failure_charge.to_data()
            ),
            "effect_compatible": self.effect_compatible,
            "algebraic_complement": self.algebraic_complement,
            "coordinate_success": self.coordinate_success,
            "exact_729_replay": self.exact_729_replay,
            "original_protected_m_untouched": (
                self.original_protected_m_untouched
            ),
            "comparison_charges_second_service": False,
            "expanded_terminal_owner_counter": (
                None if self.expanded_terminal_owner_counter is None
                else list(self.expanded_terminal_owner_counter)
            ),
            "collapsed_terminal_owner_counter": list(
                self.collapsed_terminal_owner_counter
            ),
            "inherited_owner_agreement": self.inherited_owner_agreement,
            "classification": self.classification,
            "presentation_kind": PRESENTATION_COLLAPSED,
            "trace": list(self.trace),
        }


def _checkpoint_to_data(state: RelativeState) -> dict[str, object]:
    """Serialize the literal checkpoint payload, never only its state ID."""

    post = type(state) is RelativePostExpansionState
    return {
        "schema": "plan25_relative_checkpoint_v1",
        "state_kind": "post_expansion" if post else "prefix",
        "state_id": state.state_id,
        "arm_id": state.arm_id,
        "source_future_id": state.source_future_id,
        "live_occurrences": [row.to_data() for row in state.live_occurrences],
        "formal_obligation": state.formal_obligation.to_data(),
        "source_tensor_entries": [list(row) for row in state.source_tensor_entries],
        "current_tensor_entries": [list(row) for row in (
            state.conditional_tensor_entries if post
            else state.current_tensor_entries
        )],
        "boundary_entries": [list(row) for row in state.boundary_entries],
        "goal_pairs": [list(row) for row in state.goal_pairs],
        "remaining_resource_ids": (
            list(state.remaining_resource_ids) if post else []
        ),
        "used_resource_ids": list(state.used_resource_ids) if post else [],
        "path_ids": list(state.path_ids),
        "step_kinds": list(state.step_kinds),
        "step_roles": list(state.step_roles),
        "peak_weight": state.peak_weight,
    }


@dataclass(frozen=True, slots=True)
class AttemptOutcome:
    """One exact grammar realization, with no per-row digest authority."""

    key: AttemptKey
    status: str
    typed_effect: TypedEffect
    cost7: tuple[int, int, int, int, int, int, int]
    failure_class: str | None
    failure_charge: FailureCharge | None
    effect_compatible: bool
    algebraic_complement: bool
    exact_witness_restored: bool
    directed_lineage_valid: bool
    nonowner_context_tail_repair_valid: bool
    inherited_owner_tuple_equal: bool
    excess_owners: tuple[str, ...]
    alias_class: str
    paired_collapsed: PairedCollapsedOutcome | None = field(
        compare=False, repr=False,
    )
    trace: AttemptTrace | None = field(compare=False, repr=False)
    seam_state: RelativePrefixSnapshot | RelativePostExpansionState | None = field(
        compare=False, repr=False,
    )
    injected_state: RelativePrefixSnapshot | RelativePostExpansionState | None = field(
        compare=False, repr=False,
    )
    checkpoint_state: RelativePrefixSnapshot | RelativePostExpansionState | None = field(
        compare=False, repr=False,
    )
    terminal_state: RelativePostExpansionState | None = field(
        compare=False, repr=False,
    )
    shadow_terminal_state: RelativePostExpansionState | None = field(
        compare=False, repr=False,
    )

    def __post_init__(self) -> None:
        _require(
            type(self.status) is str and bool(self.status)
            and len(self.cost7) == 7
            and all(type(row) is int and row >= 0 for row in self.cost7)
            and ((self.failure_class is None)
                 == (self.failure_charge is None))
            and (self.failure_charge is None
                 or self.failure_charge.first_predicate == self.failure_class)
            and type(self.effect_compatible) is bool
            and type(self.algebraic_complement) is bool
            and type(self.exact_witness_restored) is bool
            and type(self.directed_lineage_valid) is bool
            and type(self.nonowner_context_tail_repair_valid) is bool
            and type(self.inherited_owner_tuple_equal) is bool
            and (not self.directed_lineage_valid
                 or self.exact_witness_restored)
            and (not self.inherited_owner_tuple_equal
                 or self.exact_witness_restored)
            and self.excess_owners == tuple(sorted(set(self.excess_owners)))
            and self.alias_class in {"not_alias", "known_k4_expanded"}
            and self.key.presentation_kind == PRESENTATION_EXPANDED
            and (
                self.paired_collapsed is None
                or (
                    self.alias_class == "known_k4_expanded"
                    and self.paired_collapsed.root == self.root
                    and self.paired_collapsed.service_id == self.service_id
                    and self.paired_collapsed.original_seam == self.seam
                )
            ),
            "attempt outcome conflates failure, restoration, or presentation",
        )

    @property
    def root(self) -> RootKey:
        return self.key.root

    @property
    def service_id(self) -> str | None:
        return self.key.service_id

    @property
    def seam(self) -> str:
        return self.key.seam

    @property
    def atomic_variant_id(self) -> str | None:
        return self.key.atomic_variant_id

    @property
    def presentation_kind(self) -> str:
        return self.key.presentation_kind

    def to_data(self) -> dict[str, object]:
        return {
            "root": self.root.to_data(), "service_id": self.service_id,
            "seam": self.seam,
            "atomic_variant_id": self.atomic_variant_id,
            "realization_ordinal": self.key.realization_ordinal,
            "presentation_kind": self.presentation_kind,
            "status": self.status, "typed_effect": self.typed_effect.to_data(),
            "cost7": list(self.cost7), "failure_class": self.failure_class,
            "failure_charge": (
                None if self.failure_charge is None
                else self.failure_charge.to_data()
            ),
            "effect_compatible": self.effect_compatible,
            "algebraic_complement": self.algebraic_complement,
            "exact_witness_restored": self.exact_witness_restored,
            "directed_lineage_valid": self.directed_lineage_valid,
            "nonowner_context_tail_repair_valid": (
                self.nonowner_context_tail_repair_valid
            ),
            "inherited_owner_tuple_equal": self.inherited_owner_tuple_equal,
            "excess_owners": list(self.excess_owners),
            "alias_class": self.alias_class,
            "trace": None if self.trace is None else self.trace.to_data(),
            "checkpoint_state": (
                None if self.checkpoint_state is None
                else _checkpoint_to_data(self.checkpoint_state)
            ),
            "paired_collapsed": (
                None if self.paired_collapsed is None
                else self.paired_collapsed.to_data()
            ),
        }


@dataclass(frozen=True, slots=True)
class IdentityOutcome:
    root: RootKey
    realizations: tuple[AttemptOutcome, ...]

    def __post_init__(self) -> None:
        _require(
            bool(self.realizations)
            and all(row.root == self.root and row.service_id is None
                    for row in self.realizations)
            and len({row.key for row in self.realizations})
            == len(self.realizations),
            "identity outcome lost its root or no-service realizations",
        )


@dataclass(frozen=True, slots=True)
class ServiceAttemptGroup:
    root: RootKey
    service_id: str
    readiness: ServiceReadiness = field(compare=False, repr=False)
    outcomes: tuple[AttemptOutcome, ...]

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.service_id)
            and self.readiness.service_id == self.service_id
            and bool(self.outcomes)
            and all(row.root == self.root
                    and row.service_id == self.service_id
                    for row in self.outcomes)
            and len({row.key for row in self.outcomes}) == len(self.outcomes)
            and all(
                tuple(sorted(
                    row.key.realization_ordinal for row in self.outcomes
                    if (row.seam, row.atomic_variant_id)
                    == (seam, variant)
                )) == tuple(range(sum(
                    (row.seam, row.atomic_variant_id) == (seam, variant)
                    for row in self.outcomes
                )))
                for seam, variant in {
                    (row.seam, row.atomic_variant_id)
                    for row in self.outcomes
                }
            ),
            "service attempt group lost its logical pair or realization order",
        )


@dataclass(frozen=True, slots=True)
class AttemptAtlas:
    identity_outcomes: tuple[IdentityOutcome, ...]
    service_groups: tuple[ServiceAttemptGroup, ...]
    excluded_logical_pair_count: int
    root_count: int
    service_count: int
    seam_atlas: SeamAtlas = field(compare=False, repr=False)

    def __post_init__(self) -> None:
        identity_roots = tuple(row.root for row in self.identity_outcomes)
        group_keys = tuple((row.root, row.service_id)
                           for row in self.service_groups)
        _require(
            identity_roots == tuple(sorted(set(identity_roots)))
            and group_keys == tuple(sorted(set(group_keys)))
            and self.root_count == len(identity_roots)
            == len(self.seam_atlas.roots)
            and self.service_count == len(self.seam_atlas.service_ids)
            and self.excluded_logical_pair_count
            == self.root_count * self.service_count - len(group_keys)
            and self.logical_row_count
            == self.root_count * (self.service_count + 1),
            "attempt atlas lost logical root/service coverage",
        )
        if (self.root_count == EXPECTED_EXCEPTIONAL_ROOT_COUNT
                and self.service_count == EXPECTED_SERVICE_COUNT):
            _require(self.logical_row_count == EXPECTED_LOGICAL_ROW_COUNT,
                     "live attempt atlas lost 1,333,116 logical rows")

    @property
    def ready_logical_pair_count(self) -> int:
        return len(self.service_groups)

    @property
    def logical_row_count(self) -> int:
        return (
            len(self.identity_outcomes) + len(self.service_groups)
            + self.excluded_logical_pair_count
        )

    @property
    def coverage_tuple(self) -> tuple[int, int, int, int]:
        return (
            len(self.identity_outcomes), len(self.service_groups),
            self.excluded_logical_pair_count, self.logical_row_count,
        )

    @property
    def scientific_outcomes(self) -> tuple[
        AttemptOutcome | PairedCollapsedOutcome, ...
    ]:
        expanded = tuple(
            outcome
            for identity in self.identity_outcomes
            for outcome in identity.realizations
        ) + tuple(
            outcome for group in self.service_groups
            for outcome in group.outcomes
        )
        return tuple(
            scientific
            for outcome in expanded
            for scientific in (
                (outcome,) if outcome.paired_collapsed is None
                else (outcome, outcome.paired_collapsed)
            )
        )

    @property
    def paired_collapsed_outcomes(self) -> tuple[PairedCollapsedOutcome, ...]:
        return tuple(
            row for row in self.scientific_outcomes
            if type(row) is PairedCollapsedOutcome
        )

    @property
    def replay_complete(self) -> bool:
        return all(row.status != "paired_collapsed_not_replayed"
                   for row in self.paired_collapsed_outcomes)

    @property
    def complete(self) -> bool:
        """Whether logical coverage and every admitted replay are complete."""

        return (
            self.logical_row_count == self.root_count * (self.service_count + 1)
            and self.replay_complete
        )

    def group_for(
        self, root: RootKey, service_id: str,
    ) -> ServiceAttemptGroup:
        rows = tuple(row for row in self.service_groups
                     if row.root == root and row.service_id == service_id)
        _require(len(rows) == 1,
                 "ready semantic root/service pair has no unique group")
        return rows[0]

    def to_data(self, *, include_outcomes: bool = False) -> dict[str, object]:
        result: dict[str, object] = {
            "schema": "plan25_semantic_attempt_atlas_v1",
            "root_count": self.root_count,
            "service_count": self.service_count,
            "identity_logical_row_count": len(self.identity_outcomes),
            "ready_logical_pair_count": len(self.service_groups),
            "excluded_logical_pair_count": self.excluded_logical_pair_count,
            "logical_row_count": self.logical_row_count,
            "scientific_outcome_count": len(self.scientific_outcomes),
            "paired_collapsed_outcome_count": len(
                self.paired_collapsed_outcomes
            ),
            "replay_complete": self.replay_complete,
            "complete": self.complete,
        }
        if include_outcomes:
            result["scientific_outcomes"] = [
                row.to_data() for row in self.scientific_outcomes
            ]
        return result


RelativeState = RelativePrefixSnapshot | RelativePostExpansionState


@dataclass(frozen=True, slots=True)
class _Injection:
    state: RelativeState | None
    selected_ids: tuple[str, ...]
    produced_ids: tuple[str, ...]
    canceled_pairs: tuple[tuple[str, str], ...]
    adapters: tuple[GaugeAdapter, ...]
    missing: tuple[TermWitness, ...]
    collisions: tuple[int, ...]
    reason: str
    pre_frontier: int


def _operation_terms(service: object) -> tuple[
    tuple[TermWitness, ...], tuple[TermWitness, ...], TypedEffect,
]:
    operation = getattr(service, "operation", service)
    required = _witnesses(tuple(getattr(operation, "required_terms", ())))
    produced = _witnesses(tuple(getattr(operation, "produced_terms", ())))
    effect = TypedEffect.create(required, produced)
    _require(required and produced and effect.exact_729,
             "directed service is not a nonempty exact equality")
    return required, produced, effect


def _state_with_service(
    base: RelativeState, occurrences: tuple[RelativeOccurrence, ...],
    *, service_id: str, peak: int,
) -> RelativeState:
    path = base.path_ids + (service_id,)
    kinds = base.step_kinds + ("context",)
    roles = base.step_roles + ("inherited_service",)
    if type(base) is RelativePrefixSnapshot:
        return RelativePrefixSnapshot.create(
            phase=base.phase, arm_id=base.arm_id,
            source_future_id=base.source_future_id,
            live_occurrences=occurrences,
            formal_obligation=base.formal_obligation,
            source_tensor_entries=base.source_tensor_entries,
            current_tensor_entries=base.current_tensor_entries,
            boundary_entries=base.boundary_entries,
            goal_pairs=base.goal_pairs, path_ids=path,
            step_kinds=kinds, step_roles=roles, peak_weight=peak,
        )
    return RelativePostExpansionState.create(
        arm_id=base.arm_id, source_future_id=base.source_future_id,
        live_occurrences=occurrences,
        formal_obligation=base.formal_obligation,
        source_tensor_entries=base.source_tensor_entries,
        conditional_tensor_entries=base.conditional_tensor_entries,
        boundary_entries=base.boundary_entries,
        goal_pairs=base.goal_pairs,
        remaining_resource_ids=base.remaining_resource_ids,
        used_resource_ids=base.used_resource_ids,
        path_ids=path, step_kinds=kinds, step_roles=roles,
        peak_weight=peak,
    )


def _inject_service(
    seam: SeamState, service: object,
) -> tuple[_Injection, TypedEffect]:
    service_id = str(getattr(service, "service_id"))
    required, produced, effect = _operation_terms(service)
    base = seam.state
    formal = base.formal_obligation.witness
    if any(
        full_witness_class_id(row) == full_witness_class_id(formal)
        or (seam.key.seam == SEAM_BEFORE_ENTRANCE
            and row.column == formal.column)
        for row in required + produced
    ):
        return _Injection(
            None, (), (), (), (), (), (formal.column,),
            "formal_hole_binding_or_collision", len(base.live_occurrences),
        ), effect
    selected, missing, adapters = _select(base.live_occurrences, required)
    selected_ids = tuple(sorted(row.occurrence_id
                                for _wanted, row in selected))
    if missing:
        return _Injection(
            None, selected_ids, (), (), adapters, missing, (),
            "source_prerequisite_absent", len(base.live_occurrences),
        ), effect
    owners = tuple(sorted({owner for _wanted, row in selected
                           for owner in row.owners}))
    _require(bool(owners), "service selected an ownerless source side")
    selected_set = set(selected_ids)
    working = [row for row in base.live_occurrences
               if row.occurrence_id not in selected_set]
    pre_frontier = len(working) + len(produced)
    if pre_frontier > MAX_PEAK_WEIGHT:
        return _Injection(
            None, selected_ids, (), (), adapters, (), (),
            "positive_expansion_frontier", pre_frontier,
        ), effect
    output = []
    for witness in produced:
        occurrence = RelativeOccurrence.create(
            instance_ordinal=_next_ordinal(working, witness), witness=witness,
            owners=owners, origin="inherited_service",
            operation_id=service_id,
            provenance_ids=_provenance(service_id, service),
        )
        output.append(occurrence)
        working.append(occurrence)
    normalized, canceled, collisions = _normalize_prefix(working)
    if normalized is None:
        return _Injection(
            None, selected_ids, tuple(row.occurrence_id for row in output),
            canceled, adapters, (), tuple(sorted(set(collisions))),
            "owner_ambiguous_or_column_collision", pre_frontier,
        ), effect
    protected_columns = set(PROTECTED_ANCHOR_COLUMNS)
    if seam.key.seam == SEAM_BEFORE_ENTRANCE:
        # The actual protected source occurrence is additionally guarded by
        # occurrence identity in ``_expanded_outcome``.
        protected_columns.update(
            row.witness.column for row in base.live_occurrences
            if row.witness.term_sha256 == PROTECTED_M_WITNESS_ID
        )
    protected_changed = any(
        sum(
            actual.witness == old.witness and actual.owners == old.owners
            for actual in normalized
        ) != 1
        for old in base.live_occurrences
        if old.witness.column in protected_columns
    )
    if protected_changed:
        return _Injection(
            None, selected_ids, tuple(row.occurrence_id for row in output),
            canceled, adapters, (), (), "protected_context_changed",
            pre_frontier,
        ), effect
    occurrences = _canonical_occurrences(normalized)
    _require(
        term_sum(tuple(row.witness for row in occurrences))
        == term_sum(tuple(row.witness for row in base.live_occurrences)),
        "service injection changed the exact seam tensor",
    )
    injected = _state_with_service(
        base, occurrences, service_id=service_id,
        peak=max(base.peak_weight, pre_frontier),
    )
    return _Injection(
        injected, selected_ids, tuple(sorted(row.occurrence_id for row in output)),
        canceled, adapters, (), (),
        "applied_with_gauge" if adapters else "applied", pre_frontier,
    ), effect


def _normalize_prefix(
    values: Sequence[RelativeOccurrence],
) -> tuple[
    tuple[RelativeOccurrence, ...] | None,
    tuple[tuple[str, str], ...], tuple[int, ...],
]:
    """Faithful maximal literal-opposite cancellation for prefix steps."""

    def semantic_key(row: RelativeOccurrence) -> tuple[object, ...]:
        witness = row.witness
        return (
            witness.column, witness.entries, witness.factors,
            witness.spatial_class, witness.profile, witness.flexible,
            row.owners, row.origin,
            "" if row.operation_id is None else row.operation_id,
            row.provenance_ids, row.instance_ordinal,
        )

    def same_survivor(
        left: RelativeOccurrence, right: RelativeOccurrence,
    ) -> bool:
        return (
            left.witness.column == right.witness.column
            and left.witness.entries == right.witness.entries
            and left.witness.factors == right.witness.factors
            and left.witness.spatial_class == right.witness.spatial_class
            and left.witness.profile == right.witness.profile
            and left.witness.flexible == right.witness.flexible
            and left.owners == right.owners
            and left.origin == right.origin
            and left.operation_id == right.operation_id
            and left.provenance_ids == right.provenance_ids
        )

    by_column: dict[int, list[RelativeOccurrence]] = defaultdict(list)
    for row in values:
        by_column[row.witness.column].append(row)
    output = []
    canceled = []
    collisions = []
    for column in sorted(by_column):
        by_orbit: dict[
            tuple[tuple[int, int], ...],
            dict[tuple[tuple[int, int], ...], list[RelativeOccurrence]],
        ] = defaultdict(lambda: defaultdict(list))
        for row in by_column[column]:
            entries = row.witness.entries
            orbit = min(entries, _negated_entries(entries))
            by_orbit[orbit][entries].append(row)
        survivors = []
        ambiguous = False
        for orbit in sorted(by_orbit):
            opposite = _negated_entries(orbit)
            left = sorted(by_orbit[orbit].get(orbit, ()), key=semantic_key)
            right = sorted(by_orbit[orbit].get(opposite, ()), key=semantic_key)
            if len(left) == len(right):
                paired_left, paired_right = left, right
            else:
                majority, minority = (
                    (left, right) if len(left) > len(right) else (right, left)
                )
                surplus = len(majority) - len(minority)
                if minority and not all(
                    same_survivor(majority[0], row)
                    for row in majority[1:]
                ):
                    ambiguous = True
                    continue
                survivors.extend(majority[:surplus])
                paired_left = majority[surplus:]
                paired_right = minority
            for first, second in zip(
                paired_left, paired_right, strict=True,
            ):
                canceled.append(tuple(sorted((
                    first.occurrence_id, second.occurrence_id,
                ))))
        if ambiguous or len(survivors) > 1:
            collisions.append(column)
        elif survivors:
            output.append(survivors[0])
    if collisions:
        return None, tuple(sorted(canceled)), tuple(sorted(collisions))
    return _canonical_occurrences(output), tuple(sorted(canceled)), ()


def _prefix_replace(
    snapshot: RelativePrefixSnapshot, *, required: Sequence[TermWitness],
    produced: Sequence[TermWitness], operation_id: str, role: str,
    origin: str, operation: object, formal_owner: bool = False,
    a_plus: TermWitness | None = None,
) -> tuple[RelativeState | None, TransitionEvent]:
    selected, missing, adapters = _select(snapshot.live_occurrences, required)
    before_id = snapshot.state_id
    selected_ids = tuple(sorted(row.occurrence_id
                                for _wanted, row in selected))
    if missing:
        return None, TransitionEvent(
            operation_id, role, before_id, None, (), (), (), missing, (),
            "required_exact_source_absent",
        )
    selected_set = set(selected_ids)
    working = [row for row in snapshot.live_occurrences
               if row.occurrence_id not in selected_set]
    owners = {owner for _wanted, row in selected for owner in row.owners}
    if formal_owner:
        owners.add(snapshot.formal_obligation.formal_owner_id)
    frontier = len(working) + len(produced)
    if frontier > MAX_PEAK_WEIGHT:
        return None, TransitionEvent(
            operation_id, role, before_id, None, selected_ids, (), (), (), (),
            "positive_expansion_frontier",
        )
    made = []
    operation_provenance = set(_provenance(operation_id, operation))
    if formal_owner:
        operation_provenance.update(
            row for row in snapshot.formal_obligation.provenance_ids
            if _valid_id(row)
        )
    provenance = tuple(sorted(operation_provenance))
    for witness in _witnesses(produced):
        if full_witness_class_id(witness) \
                == snapshot.formal_obligation.witness_class_id:
            return None, TransitionEvent(
                operation_id, role, before_id, None, selected_ids, (), (), (),
                (witness.column,), "formal_obligation_contamination",
            )
        row_origin = origin if a_plus is None or witness == a_plus \
            else "arm_cooutput"
        row = RelativeOccurrence.create(
            instance_ordinal=_next_ordinal(working, witness), witness=witness,
            owners=tuple(sorted(owners)), origin=row_origin,
            operation_id=operation_id,
            provenance_ids=provenance,
        )
        made.append(row)
        working.append(row)
    normalized, canceled, collisions = _normalize_prefix(working)
    if normalized is None:
        return None, TransitionEvent(
            operation_id, role, before_id, None, selected_ids,
            tuple(sorted(row.occurrence_id for row in made)), canceled, (),
            collisions, "column_collision",
        )
    path = snapshot.path_ids + (operation_id,)
    kinds = snapshot.step_kinds + (
        "relative" if role == "formal_A_entrance" else "macro",
    )
    roles = snapshot.step_roles + (role,)
    peak = max(snapshot.peak_weight, frontier, len(normalized))
    if role == "formal_A_entrance":
        current = term_sum(tuple(row.witness for row in normalized))
        _require(current == add_sparse(
            snapshot.source_tensor_entries,
            snapshot.formal_obligation.witness.entries,
        ), "entrance changed the source-plus-hole tensor")
        after: RelativeState = RelativePrefixSnapshot.create(
            phase=SEAM_BEFORE_EXPANSION, arm_id=snapshot.arm_id,
            source_future_id=snapshot.source_future_id,
            live_occurrences=normalized,
            formal_obligation=snapshot.formal_obligation,
            source_tensor_entries=snapshot.source_tensor_entries,
            current_tensor_entries=current,
            boundary_entries=snapshot.boundary_entries,
            goal_pairs=snapshot.goal_pairs, path_ids=path,
            step_kinds=kinds, step_roles=roles, peak_weight=peak,
        )
    else:
        conditional = term_sum(tuple(row.witness for row in normalized))
        after = RelativePostExpansionState.create(
            arm_id=snapshot.arm_id,
            source_future_id=snapshot.source_future_id,
            live_occurrences=normalized,
            formal_obligation=snapshot.formal_obligation,
            source_tensor_entries=snapshot.source_tensor_entries,
            conditional_tensor_entries=conditional,
            boundary_entries=snapshot.boundary_entries,
            goal_pairs=snapshot.goal_pairs,
            remaining_resource_ids=(), used_resource_ids=(), path_ids=path,
            step_kinds=kinds, step_roles=roles, peak_weight=peak,
        )
    return after, TransitionEvent(
        operation_id, role, before_id, after.state_id, selected_ids,
        tuple(sorted(row.occurrence_id for row in made)), canceled, (), (),
        "applied" if not adapters else "applied_with_gauge",
    )


def _source_protected(
    root: RootSeams, protected_witness_id: str,
) -> RelativeOccurrence:
    rows = tuple(row for row in root.source_snapshot.live_occurrences
                 if row.witness.term_sha256 == protected_witness_id)
    _require(len(rows) == 1,
             "source has no unique literal protected input occurrence")
    return rows[0]


def _protected_rows(
    state: RelativeState | None, source: RelativeOccurrence,
) -> tuple[RelativeOccurrence, ...]:
    if state is None:
        return ()
    return tuple(row for row in state.live_occurrences
                 if row.witness == source.witness)


def _port_state(
    state: RelativeState | None, source: RelativeOccurrence,
) -> tuple[object, ...]:
    if state is None:
        return ("open", 0, False, 0, ())
    rows = _protected_rows(state, source)
    formal_owner = state.formal_obligation.formal_owner_id
    source_live = any(row.occurrence_id == source.occurrence_id
                      for row in state.live_occurrences)
    lineage_count = sum(formal_owner in row.owners for row in rows)
    opposite = any(
        row.witness.column == source.witness.column
        and row.witness.entries == _negated_entries(source.witness.entries)
        for row in state.live_occurrences
    )
    label = (
        "duplicate" if len(rows) > 1 else
        "source_live" if len(rows) == 1 and source_live else
        "restored_lineage" if len(rows) == 1 and lineage_count == 1 else
        "restored_disconnected" if len(rows) == 1 else
        "opposite" if opposite else "open"
    )
    return (
        label, len(rows), source_live, lineage_count,
        tuple(sorted({row.owners for row in rows})),
    )


def _charge(
    predicate: str, seam: str, variant_id: str | None,
    state: RelativeState | None, source: RelativeOccurrence, *,
    required: Sequence[TermWitness] = (),
    collisions: Sequence[int] = (),
    prefix_resource_ids: Sequence[str] = (),
) -> FailureCharge:
    available = () if state is None else tuple(
        row.witness for row in state.live_occurrences
    )
    return FailureCharge(
        _failure_class(predicate), seam, variant_id,
        _counter(required), _counter(available),
        _counter(required, classes=True), _counter(available, classes=True),
        _port_state(state, source),
        () if state is None else tuple(state.boundary_entries),
        () if state is None else tuple(state.goal_pairs),
        tuple(sorted(set(prefix_resource_ids)))
        if type(state) is not RelativePostExpansionState
        else tuple(state.remaining_resource_ids),
        () if type(state) is not RelativePostExpansionState
        else tuple(state.used_resource_ids),
        tuple(sorted(set(collisions))), predicate,
    )


def _failure_class(reason: str) -> str:
    """Map an exact transition reason to the frozen scientific vocabulary."""

    lowered = reason.lower()
    if "paired_collapsed" in lowered:
        return "continuation"
    if "circular" in lowered:
        return "circular"
    if any(marker in lowered for marker in (
        "formal_hole", "formal_obligation",
    )):
        return "formal_hole"
    if "earliest" in lowered:
        return "earliest_restoration"
    if "lineage" in lowered:
        return "lineage"
    if "exact_protected" in lowered or "witness_not_restored" in lowered:
        return "exact_witness"
    if any(marker in lowered for marker in (
        "duplicate", "multiplicity", "opposite",
    )):
        return "protected_multiplicity"
    if "repair" in lowered or "protected_m_source_absent" in lowered:
        return "repair"
    if "resource" in lowered:
        return "resource"
    if any(marker in lowered for marker in (
        "collision", "repeated_support", "ambiguous", "canceled",
    )):
        return "collision"
    if "owner" in lowered:
        return "owner"
    if any(marker in lowered for marker in (
        "frontier", "capacity", "peak",
    )):
        return "capacity"
    if any(marker in lowered for marker in (
        "source_prerequisite", "required_exact_source_absent",
        "protected_source_consumed", "internal_r1_source_not_factorable",
        "internal_a_source_not_factorable",
    )):
        return "source"
    if any(marker in lowered for marker in (
        "suffix", "atomic_variant_contract", "pair_interface",
    )):
        return "suffix"
    return "context"


def _event_from_relative(result: object, role: str) -> TransitionEvent:
    step = result.step
    reason = (
        "applied_with_gauge"
        if result.after is not None and result.gauge_adapters
        else str(result.reason)
    )
    return TransitionEvent(
        step.operation_id, role, step.before_state_id, step.after_state_id,
        tuple(step.consumed_occurrence_ids),
        tuple(step.produced_occurrence_ids),
        tuple(result.canceled_occurrence_pairs), tuple(step.missing_terms),
        tuple(step.collision_columns), reason,
    )


def _history_events(
    atlas: SeamAtlas, root: RootSeams, seam: str,
) -> tuple[TransitionEvent, ...]:
    """Replay the exact no-service causal prefix ending at ``seam``.

    A later service seam is only a coordinate at which the optional
    operation is inserted; it is not a new causal source.  Replaying this
    bounded prefix keeps the actual protected input connected to every
    downstream restoration and makes the retained trace independently
    checkable.
    """

    target = root.state_at(seam)
    _require(target is not None, "attempt refers to an unreached seam")
    current: RelativeState = root.source_snapshot
    events: list[TransitionEvent] = []

    if seam != SEAM_BEFORE_ENTRANCE:
        cut = getattr(atlas.alias_atlas, "exceptional_cut")
        after, event = _prefix_replace(
            current,
            required=tuple(row.witness for row in tuple(cut.source_present)),
            produced=tuple(cut.produced_terms),
            operation_id=str(cut.operation_id),
            role="formal_A_entrance", origin="formal_arm", operation=cut,
            formal_owner=True, a_plus=getattr(cut, "a_plus_witness"),
        )
        _require(after is not None, "causal history lost the entrance")
        events.append(event)
        current = after

    if seam not in {SEAM_BEFORE_ENTRANCE, SEAM_BEFORE_EXPANSION}:
        _require(
            type(current) is RelativePrefixSnapshot,
            "causal history reached expansion from a post state",
        )
        expansion = _expansion(_foundation(atlas))
        after, event = _prefix_replace(
            current, required=tuple(expansion.required_terms),
            produced=tuple(expansion.produced_terms),
            operation_id=expansion.operation_id,
            role="direct_A_expansion", origin="A_expansion",
            operation=expansion,
        )
        _require(
            type(after) is RelativePostExpansionState,
            "causal history lost the direct expansion",
        )
        events.append(event)
        current = attach_chart_resources(after, root.chart)

    if seam in {SEAM_BETWEEN_PAIR, SEAM_BEFORE_REPAIR}:
        _require(
            type(current) is RelativePostExpansionState,
            "causal history reached an ordered seam from a prefix state",
        )
        ordered = (
            ((root.consumer, "R1_consumer"), (root.chart, "X_chart"))
            if root.root.mode == "R_then_X" else
            ((root.chart, "X_chart"), (root.consumer, "R1_consumer"))
        )
        count = 1 if seam == SEAM_BETWEEN_PAIR else 2
        for operand, role in ordered[:count]:
            result = apply_relative_operand(
                current, operand, step_role=role,
            )
            _require(
                result.after is not None,
                "causal history crossed a failed ordered transition",
            )
            events.append(_event_from_relative(result, role))
            current = result.after

    _require(
        current.state_id == target.state.state_id,
        "causal history does not end at its declared service seam",
    )
    return tuple(events)


def _causal_edges(events: Sequence[TransitionEvent]) -> tuple[tuple[str, str], ...]:
    edges: set[tuple[str, str]] = set()
    for event in events:
        if not event.applied:
            continue
        if event.causal_occurrence_edges:
            edges.update(event.causal_occurrence_edges)
        else:
            edges.update(
                (source, target)
                for source in event.consumed_occurrence_ids
                for target in event.produced_occurrence_ids
            )
    return tuple(sorted(edges))


def _foundation(atlas: SeamAtlas) -> object:
    interface = getattr(atlas.alias_atlas, "source_interface")
    return getattr(interface, "foundation")


def _expansion(foundation: object) -> object:
    operation_by_id = getattr(foundation, "operation_by_id")
    operation_id = getattr(
        foundation, "direct_a_expansion_operation_id",
        DIRECT_A_EXPANSION_OPERATION_ID,
    )
    return literal_context_operation(operation_by_id[operation_id])


def _shadow_repair_ready(
    state: RelativePostExpansionState, foundation: object,
    protected_source: RelativeOccurrence,
) -> tuple[
    bool, tuple[TermWitness, ...], tuple[int, ...], str, int,
    RelativePostExpansionState | None,
]:
    """Replay repair while ignoring only protected-m owner equality.

    The returned state is deliberately not published: this is the labelled
    algebraic shadow.  Every source, boundary, goal, formal-hole, anchor,
    collision, resource, literal-input, normalization, and 729-cell gate is
    still checked, and the actual excess owner tuple is never rewritten.
    """

    source_view = foundation.source_state.view
    base_peak = state.peak_weight
    if state.source_future_id != source_view.source_future_id:
        return False, (), (), "source_future_changed", base_peak, None
    if state.boundary_entries != source_view.boundary_entries:
        return False, (), (), "open_boundary_changed", base_peak, None
    if state.goal_pairs != source_view.goal_pairs:
        return False, (), (), "goal_partition_changed", base_peak, None
    if not any(state.formal_obligation.formal_owner_id in row.owners
               for row in state.live_occurrences):
        return False, (), (), "formal_owner_not_visible", base_peak, None
    protected = tuple(row for row in state.live_occurrences
                      if row.witness == protected_source.witness)
    opposite = any(
        row.witness.column == protected_source.witness.column
        and row.witness.entries
        == _negated_entries(protected_source.witness.entries)
        for row in state.live_occurrences
    )
    if len(protected) > 1 or opposite:
        return False, (), (), "protected_m_multiplicity", base_peak, None
    if not protected:
        return (
            False, (), (), "exact_protected_witness_not_restored",
            base_peak, None,
        )
    anchor_columns = set(PROTECTED_ANCHOR_COLUMNS)
    source_anchors = Counter(
        (row.witness, tuple(row.owners))
        for row in source_view.terms
        if row.witness.column in anchor_columns
    )
    live_anchors = Counter(
        (row.witness, tuple(row.owners))
        for row in state.live_occurrences
        if row.witness.column in anchor_columns
    )
    if source_anchors != live_anchors:
        return False, (), (), "sealed_anchor_changed", base_peak, None
    if any(row.witness.column == REPAIR_COLLISION_COLUMN
           for row in state.live_occurrences):
        return False, (), (REPAIR_COLLISION_COLUMN,), \
            "repair_collision_column_live", base_peak, None
    if state.remaining_resource_ids:
        return False, (), (), "open_chart_resources", base_peak, None
    raw = foundation.operation_by_id[foundation.repair_operation_id]
    repair = literal_context_operation(raw)
    selected, missing, _adapters = _select(
        state.live_occurrences, repair.required_terms,
    )
    if missing:
        return (
            False, missing, (), "repair_required_exact_source_absent",
            base_peak, None,
        )
    selected_ids = {row.occurrence_id for _wanted, row in selected}
    if protected[0].occurrence_id in selected_ids:
        return (
            False, (), (),
            "restored_protected_occurrence_consumed_by_repair", base_peak,
            None,
        )
    owners = tuple(sorted({owner for _wanted, row in selected
                           for owner in row.owners}))
    if not owners:
        return False, (), (), "repair_ownerless_input", base_peak, None
    working = [row for row in state.live_occurrences
               if row.occurrence_id not in selected_ids]
    frontier = len(working) + len(repair.produced_terms)
    attempted_peak = max(base_peak, frontier)
    if frontier > MAX_PEAK_WEIGHT:
        return (
            False, (), (), "positive_expansion_frontier", attempted_peak,
            None,
        )
    for witness in repair.produced_terms:
        if full_witness_class_id(witness) \
                == state.formal_obligation.witness_class_id:
            return False, (), (witness.column,), \
                "formal_obligation_contamination", attempted_peak, None
        working.append(RelativeOccurrence.create(
            instance_ordinal=_next_ordinal(working, witness),
            witness=witness, owners=owners, origin="fixed_repair",
            operation_id=repair.operation_id,
            provenance_ids=_provenance(repair.operation_id, raw),
        ))
    normalized, _canceled, collisions = _normalize_prefix(working)
    if normalized is None:
        return (
            False, (), collisions, "repair_collision", attempted_peak, None,
        )
    if not any(
        row.occurrence_id == protected[0].occurrence_id
        and row.witness == protected[0].witness
        and row.owners == protected[0].owners
        for row in normalized
    ):
        return (
            False, (), (), "restored_protected_occurrence_changed",
            attempted_peak, None,
        )
    if not any(
        state.formal_obligation.formal_owner_id in row.owners
        for row in normalized
    ):
        return (
            False, (), (), "formal_owner_not_visible", attempted_peak, None,
        )
    after_anchors = Counter(
        (row.witness, tuple(row.owners)) for row in normalized
        if row.witness.column in anchor_columns
    )
    if after_anchors != source_anchors:
        return False, (), (), "sealed_anchor_changed", attempted_peak, None
    if term_sum(tuple(row.witness for row in normalized)) \
            != state.conditional_tensor_entries:
        return (
            False, (), (), "repair_shadow_changed_tensor", attempted_peak,
            None,
        )
    shadow = RelativePostExpansionState.create(
        arm_id=state.arm_id, source_future_id=state.source_future_id,
        live_occurrences=normalized,
        formal_obligation=state.formal_obligation,
        source_tensor_entries=state.source_tensor_entries,
        conditional_tensor_entries=state.conditional_tensor_entries,
        boundary_entries=state.boundary_entries,
        goal_pairs=state.goal_pairs,
        remaining_resource_ids=state.remaining_resource_ids,
        used_resource_ids=state.used_resource_ids,
        path_ids=state.path_ids + (repair.operation_id,),
        step_kinds=state.step_kinds + ("preflight",),
        # The state record retains the frozen Plan-24 transition vocabulary;
        # its placement in ``shadow_terminal_state`` is the independent label
        # that prevents publication as an authoritative coordinate state.
        step_roles=state.step_roles + ("conditional_repair_preflight",),
        peak_weight=max(attempted_peak, len(normalized)),
    )
    return True, (), (), "ready", shadow.peak_weight, shadow


def _remaining_pair(
    root: RootSeams, seam: str,
) -> tuple[tuple[object, str], ...]:
    if root.root.mode == "atomic":
        return ()
    ordered = (
        ((root.consumer, "R1_consumer"), (root.chart, "X_chart"))
        if root.root.mode == "R_then_X" else
        ((root.chart, "X_chart"), (root.consumer, "R1_consumer"))
    )
    if seam in {
        SEAM_BEFORE_ENTRANCE, SEAM_BEFORE_EXPANSION,
        SEAM_BEFORE_FIRST_PAIR,
    }:
        return ordered
    if seam == SEAM_BETWEEN_PAIR:
        return ordered[1:]
    return ()


@dataclass(slots=True)
class _RouteResult:
    state: RelativeState | None
    checkpoint: RelativeState | None
    terminal: RelativePostExpansionState | None
    shadow_terminal: RelativePostExpansionState | None
    events: list[TransitionEvent]
    restoration_operation_id: str | None
    restored: RelativeOccurrence | None
    remaining_suffix_ids: tuple[str, ...]
    checkpoint_remaining_resource_ids: tuple[str, ...]
    checkpoint_used_resource_ids: tuple[str, ...]
    failure: str | None
    failure_required: tuple[TermWitness, ...]
    collisions: tuple[int, ...]
    continuation_missing: int
    repair_valid: bool
    peak: int


def _lineage_reaches(
    source_occurrence_id: str, target_occurrence_id: str,
    events: Sequence[TransitionEvent],
) -> bool:
    """Decide literal causal reachability, independently of owner labels."""

    adjacency: dict[str, set[str]] = defaultdict(set)
    for consumed, produced in _causal_edges(events):
        adjacency[consumed].add(produced)
    pending = [source_occurrence_id]
    seen: set[str] = set()
    while pending:
        current = pending.pop()
        if current == target_occurrence_id:
            return True
        if current in seen:
            continue
        seen.add(current)
        pending.extend(sorted(adjacency.get(current, ()), reverse=True))
    return False


def _observe_checkpoint(
    state: RelativeState, source: RelativeOccurrence,
    events: Sequence[TransitionEvent],
) -> tuple[RelativeOccurrence | None, str | None]:
    if "formal_A_entrance" not in state.step_roles:
        return None, None
    rows = tuple(row for row in _protected_rows(state, source)
                 if row.occurrence_id != source.occurrence_id)
    opposite = any(
        row.witness.column == source.witness.column
        and row.witness.entries == _negated_entries(source.witness.entries)
        for row in state.live_occurrences
    )
    if len(rows) > 1 or opposite:
        return None, "protected_m_multiplicity"
    if not rows:
        return None, None
    restored = rows[0]
    if (
        state.formal_obligation.formal_owner_id not in restored.owners
        or not _lineage_reaches(
            source.occurrence_id, restored.occurrence_id, events,
        )
    ):
        return restored, "directed_exceptional_lineage_absent"
    return restored, None


def _continuation_residual(
    missing: Sequence[TermWitness], reason: str,
) -> int:
    """Count the exact residual first exposed after a valid checkpoint."""

    if missing:
        return len(tuple(missing))
    lowered = reason.lower()
    if any(marker in lowered for marker in (
        "protected_m_source_absent",
        "protected_m_owner_changed",
        "restored_protected_occurrence",
        "exact_protected_witness_not_restored",
    )):
        return 1
    return 0


def _run_tail(
    atlas: SeamAtlas, root: RootSeams, seam: str, state: RelativeState,
    source: RelativeOccurrence, *, variant: AtomicVariant | None,
    initial_events: Sequence[TransitionEvent] = (),
    prefix_resource_ids: Sequence[str] = (),
) -> _RouteResult:
    foundation = _foundation(atlas)
    current: RelativeState = state
    events = list(initial_events)
    prefix_operations = []
    if seam == SEAM_BEFORE_ENTRANCE:
        cut = getattr(atlas.alias_atlas, "exceptional_cut")
        prefix_operations.append((
            tuple(row.witness for row in tuple(cut.source_present)),
            tuple(cut.produced_terms), str(cut.operation_id),
            "formal_A_entrance", "formal_arm", cut, True,
            getattr(cut, "a_plus_witness"),
        ))
    if seam in {SEAM_BEFORE_ENTRANCE, SEAM_BEFORE_EXPANSION}:
        expansion = _expansion(foundation)
        prefix_operations.append((
            tuple(expansion.required_terms), tuple(expansion.produced_terms),
            expansion.operation_id, "direct_A_expansion", "A_expansion",
            expansion, False, None,
        ))
    pair_plan = _remaining_pair(root, seam)
    scheduled_suffix_ids = [row[2] for row in prefix_operations]
    if root.root.mode == "atomic":
        scheduled_suffix_ids.append(str(getattr(variant, "variant_id", "")))
    else:
        scheduled_suffix_ids.extend(
            row.operation_id for row, _role in pair_plan
        )

    restoration, checkpoint_failure = _observe_checkpoint(
        current, source, events,
    )
    restoration_operation = (
        None if restoration is None or not current.path_ids
        else current.path_ids[-1]
    )
    checkpoint: RelativeState | None = (
        current if restoration is not None
        and checkpoint_failure is None else None
    )
    remaining_suffix_ids = (
        tuple(scheduled_suffix_ids) if checkpoint is not None else ()
    )
    checkpoint_remaining_resources: tuple[str, ...] = ()
    checkpoint_used_resources: tuple[str, ...] = ()

    def checkpoint_resource_ledger(
        candidate: RelativeState,
    ) -> tuple[tuple[str, ...], tuple[str, ...]]:
        if type(candidate) is RelativePrefixSnapshot:
            return tuple(sorted(set(prefix_resource_ids))), ()
        return (
            tuple(candidate.remaining_resource_ids),
            tuple(candidate.used_resource_ids),
        )

    if checkpoint is not None:
        (
            checkpoint_remaining_resources,
            checkpoint_used_resources,
        ) = checkpoint_resource_ledger(checkpoint)
    failure = checkpoint_failure
    required: tuple[TermWitness, ...] = ()
    collisions: tuple[int, ...] = ()
    repair_valid = False
    shadow_terminal: RelativePostExpansionState | None = None
    continuation_missing = 0
    peak = current.peak_weight

    def restoration_survives(candidate: RelativeState) -> bool:
        return bool(
            restoration is not None
            and any(
                row.occurrence_id == restoration.occurrence_id
                and row.witness == restoration.witness
                and row.owners == restoration.owners
                for row in candidate.live_occurrences
            )
        )

    for args in prefix_operations:
        if failure is not None:
            break
        _require(type(current) is RelativePrefixSnapshot,
                 "prefix route reached expansion in a post state")
        selected, missing, _adapters = _select(
            current.live_occurrences, args[0],
        )
        if not missing:
            peak = max(
                peak,
                len(current.live_occurrences) - len(selected) + len(args[1]),
            )
        after, event = _prefix_replace(
            current, required=args[0], produced=args[1],
            operation_id=args[2], role=args[3], origin=args[4],
            operation=args[5], formal_owner=args[6], a_plus=args[7],
        )
        events.append(event)
        if after is None:
            failure = event.reason
            required = tuple(args[0])
            collisions = event.collision_columns
            if checkpoint is not None:
                continuation_missing = _continuation_residual(
                    event.missing_terms, event.reason,
                )
            current = current
            break
        current = after
        if scheduled_suffix_ids:
            _require(
                scheduled_suffix_ids[0] == event.operation_id,
                "prefix schedule lost its next literal operation",
            )
            scheduled_suffix_ids.pop(0)
        peak = max(peak, current.peak_weight)
        if restoration is None:
            restoration, checkpoint_failure = _observe_checkpoint(
                current, source, events,
            )
            if restoration is not None:
                restoration_operation = event.operation_id
                if checkpoint_failure is None:
                    checkpoint = current
                    remaining_suffix_ids = tuple(scheduled_suffix_ids)
                    (
                        checkpoint_remaining_resources,
                        checkpoint_used_resources,
                    ) = checkpoint_resource_ledger(current)
            if checkpoint_failure is not None:
                failure = checkpoint_failure
                break
        elif not restoration_survives(current):
            failure = "restored_protected_occurrence_changed_in_continuation"
            continuation_missing = 1
            break

    needs_chart_resource = (
        root.root.mode == "atomic"
        or any(role == "X_chart" for _operand, role in pair_plan)
    )
    if failure is None and type(current) is RelativePostExpansionState \
            and needs_chart_resource:
        before_attach = current
        current = attach_chart_resources(current, root.chart)
        if checkpoint is not None and checkpoint.state_id == before_attach.state_id:
            checkpoint = current
            (
                checkpoint_remaining_resources,
                checkpoint_used_resources,
            ) = checkpoint_resource_ledger(current)
    if failure is None and root.root.mode == "atomic":
        _require(variant is not None, "atomic replay lost its selected variant")
        if type(variant) is not AtomicVariant:
            event = TransitionEvent(
                str(getattr(variant, "variant_id")), "atomic_R1_X",
                current.state_id, None, (), (), (), (), (),
                "atomic_variant_contract_absent",
            )
            events.append(event)
            failure = event.reason
        else:
            before_atomic = current
            result = apply_atomic_variant(
                current, variant, foundation=foundation,
                forbidden_live_class_ids=(
                    root.consumer.distinguished_required_class_id,
                    root.chart.distinguished_required_class_id,
                ),
            )
            atomic_edges = _atomic_component_edges(
                before_atomic, variant, result,
            )
            event = TransitionEvent(
                variant.variant_id, "atomic_R1_X", result.before.state_id,
                result.seam_state.state_id if result.seam_state else None,
                tuple(result.consumed_occurrence_ids),
                tuple(result.produced_occurrence_ids),
                tuple(result.canceled_occurrence_pairs),
                tuple(result.missing_terms),
                tuple(result.collision_columns), result.reason,
                causal_occurrence_edges=atomic_edges,
            )
            events.append(event)
            current = result.seam_state
            peak = max(peak, result.pre_frontier_weight, current.peak_weight)
            applied = (
                current.state_id != before_atomic.state_id
                and variant.variant_id in current.path_ids
            )
            if applied and scheduled_suffix_ids:
                _require(
                    scheduled_suffix_ids[0] == variant.variant_id,
                    "atomic schedule lost its selected variant",
                )
                scheduled_suffix_ids.pop(0)
            if restoration is None and applied:
                restoration, checkpoint_failure = _observe_checkpoint(
                    current, source, events,
                )
                if restoration is not None:
                    restoration_operation = variant.variant_id
                    if checkpoint_failure is None:
                        checkpoint = current
                        remaining_suffix_ids = tuple(scheduled_suffix_ids)
                        (
                            checkpoint_remaining_resources,
                            checkpoint_used_resources,
                        ) = checkpoint_resource_ledger(current)
                if checkpoint_failure is not None:
                    failure = checkpoint_failure
                elif restoration is None:
                    failure = "exact_protected_witness_not_restored"
            elif restoration is not None and applied \
                    and not restoration_survives(current):
                failure = (
                    "restored_protected_occurrence_changed_in_continuation"
                )
                continuation_missing = 1

            if failure is None and (
                result.status == "conditional_suffix"
                and result.after is not None
            ):
                repair_valid = True
                current = result.after
                peak = max(peak, current.peak_weight)
            elif failure is None and result.repair is not None:
                (
                    shadow_ready, shadow_missing, shadow_collisions,
                    shadow_reason, shadow_peak, shadow_after,
                ) = _shadow_repair_ready(current, foundation, source)
                peak = max(peak, shadow_peak)
                repair_operation = literal_context_operation(
                    foundation.operation_by_id[
                        foundation.repair_operation_id
                    ]
                )
                if shadow_ready:
                    _require(
                        shadow_after is not None and restoration is not None,
                        "repair shadow succeeded before a checkpoint",
                    )
                    repair_valid = True
                    if restoration.owners == source.owners:
                        current = shadow_after
                    else:
                        shadow_terminal = shadow_after
                        failure = "inherited_owner_tuple_mismatch"
                else:
                    failure = shadow_reason
                    required = tuple(repair_operation.required_terms)
                    collisions = (
                        tuple(result.collision_columns) or shadow_collisions
                    )
                    continuation_missing = (
                        _continuation_residual(shadow_missing, shadow_reason)
                        if checkpoint is not None else 0
                    )
            elif failure is None:
                failure = result.reason
                required = tuple(variant.external_required_terms)
                collisions = tuple(result.collision_columns)
                continuation_missing = (
                    _continuation_residual(
                        result.missing_terms, result.reason,
                    ) if checkpoint is not None else 0
                )
    elif failure is None:
        for index, (operand, role) in enumerate(pair_plan):
            _require(type(current) is RelativePostExpansionState,
                     "ordered pair did not reach a post-expansion state")
            result = apply_relative_operand(current, operand, step_role=role)
            event = _event_from_relative(result, role)
            events.append(event)
            peak = max(peak, result.step.pre_frontier_weight)
            if result.after is None:
                failure = result.reason
                required = tuple(operand.required_terms)
                collisions = tuple(result.step.collision_columns)
                continuation_missing = (
                    _continuation_residual(
                        result.step.missing_terms, result.reason,
                    ) if checkpoint is not None else 0
                )
                break
            current = result.after
            if scheduled_suffix_ids:
                _require(
                    scheduled_suffix_ids[0] == operand.operation_id,
                    "ordered schedule lost its next literal operation",
                )
                scheduled_suffix_ids.pop(0)
            peak = max(peak, current.peak_weight)
            if restoration is None:
                restoration, checkpoint_failure = _observe_checkpoint(
                    current, source, events,
                )
                if restoration is not None:
                    restoration_operation = operand.operation_id
                    if checkpoint_failure is None:
                        checkpoint = current
                        remaining_suffix_ids = tuple(scheduled_suffix_ids)
                        (
                            checkpoint_remaining_resources,
                            checkpoint_used_resources,
                        ) = checkpoint_resource_ledger(current)
                if checkpoint_failure is not None:
                    failure = checkpoint_failure
                    break
            elif not restoration_survives(current):
                failure = (
                    "restored_protected_occurrence_changed_in_continuation"
                )
                continuation_missing = 1
                break
        if failure is None:
            if restoration is None:
                failure = "exact_protected_witness_not_restored"
        if failure is None:
            _require(type(current) is RelativePostExpansionState,
                     "repair preflight did not receive a post state")
            repair = conditional_repair_preflight(current, foundation)
            repair_operation = literal_context_operation(
                foundation.operation_by_id[foundation.repair_operation_id]
            )
            if repair.ready and repair.state is not None:
                repair_valid = True
                current = repair.state
                peak = max(peak, current.peak_weight)
            else:
                (
                    shadow_ready, shadow_missing, shadow_collisions,
                    shadow_reason, shadow_peak, shadow_after,
                ) = _shadow_repair_ready(current, foundation, source)
                peak = max(peak, shadow_peak)
                if shadow_ready:
                    _require(
                        shadow_after is not None and restoration is not None,
                        "repair shadow succeeded before a checkpoint",
                    )
                    repair_valid = True
                    if restoration.owners == source.owners:
                        current = shadow_after
                    else:
                        shadow_terminal = shadow_after
                        failure = "inherited_owner_tuple_mismatch"
                else:
                    failure = shadow_reason
                    required = tuple(repair_operation.required_terms)
                    collisions = shadow_collisions
                    continuation_missing = (
                        _continuation_residual(
                            shadow_missing, shadow_reason,
                        ) if checkpoint is not None else 0
                    )

    terminal = current if type(current) is RelativePostExpansionState else None
    effective_terminal = shadow_terminal or terminal
    if restoration is not None and effective_terminal is not None:
        terminal_matches = tuple(
            row for row in effective_terminal.live_occurrences
            if row.witness == source.witness
            and row.occurrence_id == restoration.occurrence_id
            and row.owners == restoration.owners
        )
        if len(terminal_matches) != 1 and failure is None:
            failure = "restored_protected_occurrence_changed_in_continuation"
            continuation_missing = max(continuation_missing, 1)
    return _RouteResult(
        current, checkpoint, terminal, shadow_terminal, events,
        restoration_operation,
        restoration, remaining_suffix_ids,
        checkpoint_remaining_resources, checkpoint_used_resources, failure,
        required, collisions, continuation_missing, repair_valid, peak,
    )


def _cost(
    *, service_executions: int, source_weight: int, peak: int,
    missing: int, exterior_residual: int, continuation_missing: int,
    terminal: RelativePostExpansionState | None, collisions: Sequence[int],
) -> tuple[int, int, int, int, int, int, int]:
    return (
        service_executions, max(0, peak - source_weight), missing,
        exterior_residual, continuation_missing,
        0 if terminal is not None and not terminal.remaining_resource_ids
        else len(terminal.remaining_resource_ids) if terminal is not None else 1,
        len(set(collisions)),
    )


@dataclass(frozen=True, slots=True)
class _SemanticOperation:
    operation_id: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]


def _operation_external_sides(
    operations: Sequence[object],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    net: Counter[str] = Counter()
    required: dict[str, list[TermWitness]] = defaultdict(list)
    produced: dict[str, list[TermWitness]] = defaultdict(list)
    for operation in operations:
        left = _witnesses(tuple(getattr(operation, "required_terms")))
        right = _witnesses(tuple(getattr(operation, "produced_terms")))
        _require(left and right and term_sum(left) == term_sum(right),
                 "root effect contains a non-exact operation")
        for witness in left:
            name = full_witness_class_id(witness)
            net[name] += 1
            required[name].append(witness)
        for witness in right:
            name = full_witness_class_id(witness)
            net[name] -= 1
            produced[name].append(witness)
    exterior_left = []
    exterior_right = []
    for name, multiplicity in sorted(net.items()):
        if multiplicity > 0:
            exterior_left.extend(sorted(required[name], key=_witness_key)[
                :multiplicity
            ])
        elif multiplicity < 0:
            exterior_right.extend(sorted(produced[name], key=_witness_key)[
                :-multiplicity
            ])

    def cancel_opposites(
        values: Sequence[TermWitness],
    ) -> tuple[TermWitness, ...]:
        pending = list(_witnesses(values))
        output = []
        while pending:
            witness = pending.pop(0)
            index = next((
                i for i, other in enumerate(pending)
                if other.column == witness.column
                and other.entries == _negated_entries(witness.entries)
            ), None)
            if index is None:
                output.append(witness)
            else:
                pending.pop(index)
        return _witnesses(output)

    left = cancel_opposites(exterior_left)
    right = cancel_opposites(exterior_right)
    _require(term_sum(left) == term_sum(right),
             "root effect reduction changed the exact tensor")
    return left, right


def _signed_effect(
    required: Sequence[TermWitness], produced: Sequence[TermWitness], *,
    formal_class: str,
) -> Counter[tuple[object, ...]]:
    result: Counter[tuple[object, ...]] = Counter(
        _witness_key(row) for row in produced
        if full_witness_class_id(row) != formal_class
    )
    result.subtract(
        _witness_key(row) for row in required
        if full_witness_class_id(row) != formal_class
    )
    for key in tuple(result):
        if result[key] == 0:
            del result[key]
    return result


def _effect_flags(
    atlas: SeamAtlas, root: RootSeams, effect: TypedEffect, *,
    service_present: bool, native_consumer_operation_id: str,
) -> tuple[bool, bool, int]:
    operations = getattr(atlas.alias_atlas, "operation_by_id", {})
    entrance_id = root.source_snapshot.formal_obligation.entrance_operation_id
    entrance = operations.get(entrance_id) \
        if isinstance(operations, Mapping) else None
    if entrance is None:
        cut = getattr(atlas.alias_atlas, "exceptional_cut")
        entrance = _SemanticOperation(
            entrance_id,
            _witnesses(
                tuple(row.witness for row in tuple(cut.source_present))
                + (root.source_snapshot.formal_obligation.witness,)
            ),
            _witnesses(tuple(cut.produced_terms)),
        )
    expansion = operations.get(
        DIRECT_A_EXPANSION_OPERATION_ID, _expansion(_foundation(atlas)),
    ) if isinstance(operations, Mapping) else _expansion(_foundation(atlas))
    left, right = _operation_external_sides((
        entrance, expansion, root.consumer,
    ))
    formal_class = root.source_snapshot.formal_obligation.witness_class_id
    root_effect = _signed_effect(left, right, formal_class=formal_class)
    combined = root_effect.copy()
    if service_present:
        combined.update(_signed_effect(
            effect.required_terms, effect.produced_terms,
            formal_class=formal_class,
        ))
    root_size = sum(abs(value) for value in root_effect.values())
    combined_size = sum(abs(value) for value in combined.values())
    complement = not any(combined.values())
    if (root.root.consumer_operation_id == native_consumer_operation_id
            and not service_present):
        complement = True
    compatible = complement or combined_size < root_size
    return compatible, complement, 0 if complement else combined_size


def _expanded_outcome(
    atlas: SeamAtlas, root: RootSeams, *, service: object | None,
    seam: SeamState, variant: AtomicVariant | None,
    ordinal: int, protected_witness_id: str,
    native_consumer_operation_id: str,
) -> AttemptOutcome:
    source = _source_protected(root, protected_witness_id)
    history_events = _history_events(atlas, root, seam.key.seam)
    effect = TypedEffect.identity()
    injection_event = None
    injected: RelativeState | None = seam.state
    service_executions = 0
    failure = None
    required: tuple[TermWitness, ...] = ()
    collisions: tuple[int, ...] = ()
    service_id = None
    peak = seam.peak_weight
    if service is not None:
        service_id = str(getattr(service, "service_id"))
        injection, effect = _inject_service(seam, service)
        injected = injection.state
        if (
            seam.key.seam == SEAM_BEFORE_ENTRANCE
            and not injection.missing
            and source.occurrence_id in set(injection.selected_ids)
        ):
            # The protected input is an actual occurrence, not merely a
            # replaceable literal.  A service cannot consume/recreate it and
            # then offer the replacement to the exceptional entrance.
            failure = "protected_source_consumed_before_entrance"
            required = effect.required_terms
            collisions = injection.collisions
            injected = None
        elif injected is None:
            peak = max(peak, injection.pre_frontier)
            failure = injection.reason
            required = effect.required_terms
            collisions = injection.collisions
        elif not any(
            actual.occurrence_id == source.occurrence_id
            for actual in injected.live_occurrences
        ) and seam.key.seam == SEAM_BEFORE_ENTRANCE:
            failure = "protected_source_consumed_before_entrance"
            required = effect.required_terms
            injected = None
        else:
            peak = max(peak, injection.pre_frontier)
            service_executions = 1
            injection_event = TransitionEvent(
                service_id, "inherited_service", seam.state.state_id,
                injected.state_id, injection.selected_ids,
                injection.produced_ids, injection.canceled_pairs,
                (), (), injection.reason,
            )
    if injected is None:
        route = _RouteResult(
            None, None, None, None, [], None, None, (), (), (), failure,
            required, collisions, 0, False, peak,
        )
    else:
        route = _run_tail(
            atlas, root, seam.key.seam, injected, source, variant=variant,
            initial_events=(
                history_events if injection_event is None
                else history_events + (injection_event,)
            ),
            prefix_resource_ids=seam.chart_resource_ids,
        )
        failure = route.failure
        required = route.failure_required
        collisions = route.collisions
    restored = route.restored
    exact = restored is not None
    lineage = bool(
        restored is not None
        and seam.state.formal_obligation.formal_owner_id in restored.owners
        and _lineage_reaches(
            source.occurrence_id, restored.occurrence_id, route.events,
        )
    )
    owner_equal = bool(restored is not None
                       and restored.owners == source.owners)
    excess = () if restored is None else tuple(sorted(
        set(restored.owners) - set(source.owners)
    ))
    effect_compatible, algebraic_complement, exterior_residual = _effect_flags(
        atlas, root, effect, service_present=service is not None,
        native_consumer_operation_id=native_consumer_operation_id,
    )
    if failure is None and not exact:
        failure = "exact_protected_witness_not_restored"
    elif failure is None and not lineage:
        failure = "directed_exceptional_lineage_absent"
    elif failure is None and not owner_equal:
        failure = "inherited_owner_tuple_mismatch"
    status = "conditional_suffix" if failure is None else (
        "owner_incoherent" if failure == "inherited_owner_tuple_mismatch"
        else "rejected"
    )
    charge = None if failure is None else _charge(
        failure, seam.key.seam,
        None if variant is None else variant.variant_id,
        route.state if route.state is not None else seam.state, source,
        required=required, collisions=collisions,
        prefix_resource_ids=seam.chart_resource_ids,
    )
    unmatched_required = 0 if charge is None else sum(
        max(0, multiplicity - dict(charge.available_class_counter).get(name, 0))
        for name, multiplicity in charge.required_class_counter
    )
    failure_class = None if failure is None else _failure_class(failure)
    cost = _cost(
        service_executions=service_executions,
        source_weight=len(root.source_snapshot.live_occurrences),
        peak=route.peak, missing=unmatched_required,
        exterior_residual=exterior_residual,
        continuation_missing=route.continuation_missing,
        terminal=route.terminal, collisions=collisions,
    )
    trace = None
    if exact:
        assert restored is not None
        trace = AttemptTrace(
            source.occurrence_id, tuple(route.events),
            _causal_edges(route.events), route.restoration_operation_id,
            restored.occurrence_id,
            None if route.checkpoint is None else route.checkpoint.state_id,
            route.remaining_suffix_ids,
            route.checkpoint_remaining_resource_ids,
            route.checkpoint_used_resource_ids,
        )
    alias = (
        "known_k4_expanded"
        if root.root.consumer_operation_id == native_consumer_operation_id
        else "not_alias"
    )
    return AttemptOutcome(
        AttemptKey(
            root.root, service_id, PRESENTATION_EXPANDED,
            "identity" if service is None else seam.key.seam,
            None if variant is None else variant.variant_id, ordinal,
        ),
        status, effect, cost, failure_class, charge, effect_compatible,
        algebraic_complement, exact, lineage,
        route.repair_valid, owner_equal, excess, alias, None, trace,
        seam.state, injected, route.checkpoint, route.terminal,
        route.shadow_terminal,
    )


@dataclass(frozen=True, slots=True)
class _CollapsedState:
    live_occurrences: tuple[RelativeOccurrence, ...]
    formal_witness: TermWitness = field(compare=False, repr=False)
    formal_owner: str
    remaining_resource_ids: tuple[str, ...]
    used_resource_ids: tuple[str, ...]
    boundary_entries: tuple[tuple[int, int], ...]
    goal_pairs: tuple[tuple[int, int], ...]
    peak_weight: int
    path_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class _CollapsedTransition:
    state: _CollapsedState | None
    reason: str
    required_terms: tuple[TermWitness, ...]
    missing_terms: tuple[TermWitness, ...]
    collision_columns: tuple[int, ...]
    attempted_peak: int
    service_committed: bool


def _collapsed_apply(
    state: _CollapsedState, operation: object, *, origin: str,
    operation_id: str | None = None, omit_formal: bool = False,
    chart_resource_ids: Sequence[str] = (),
    circular_sources: Sequence[TermWitness] = (),
    service: bool = False,
    protected_source_occurrence_id: str | None = None,
) -> _CollapsedTransition:
    required = list(_witnesses(tuple(getattr(operation, "required_terms"))))
    produced = _witnesses(tuple(getattr(operation, "produced_terms")))
    identifier = str(operation_id or getattr(operation, "operation_id"))
    if omit_formal:
        matches = [index for index, witness in enumerate(required)
                   if witness == state.formal_witness]
        _require(len(matches) == 1,
                 "collapsed K4 face lost its unique formal operand")
        required.pop(matches[0])
    visible_required = _witnesses(required)
    if not omit_formal and any(
        full_witness_class_id(witness)
        == full_witness_class_id(state.formal_witness)
        for witness in visible_required + produced
    ):
        return _CollapsedTransition(
            None, "formal_hole_binding_or_collision", visible_required,
            (), (state.formal_witness.column,), state.peak_weight, False,
        )
    selected, missing, _adapters = _select(
        state.live_occurrences, visible_required,
    )
    if missing:
        future_classes = {
            full_witness_class_id(row) for row in circular_sources
        }
        reason = (
            "circular_downstream_dependency"
            if any(full_witness_class_id(row) in future_classes
                   for row in missing)
            else "source_prerequisite_absent"
        )
        return _CollapsedTransition(
            None, reason, visible_required, missing, (), state.peak_weight,
            False,
        )
    selected_ids = {row.occurrence_id for _wanted, row in selected}
    if (
        protected_source_occurrence_id is not None
        and protected_source_occurrence_id in selected_ids
    ):
        return _CollapsedTransition(
            None, "protected_source_consumed_before_entrance",
            visible_required, (), (), state.peak_weight, False,
        )
    owner_set = {
        owner for _wanted, row in selected for owner in row.owners
    }
    # ``omit_formal`` removes the non-live formal witness from literal source
    # matching; it does not erase that operand from the owner-union law.  The
    # collapsed K4 output therefore inherits the formal-hole owner exactly as
    # the expanded entrance/expansion/consumer composite does.
    if omit_formal:
        owner_set.add(state.formal_owner)
    owners = tuple(sorted(owner_set))
    _require(bool(owners), "collapsed operation selected ownerless inputs")
    working = [row for row in state.live_occurrences
               if row.occurrence_id not in selected_ids]
    frontier = len(working) + len(produced)
    attempted_peak = max(state.peak_weight, frontier)
    if frontier > MAX_PEAK_WEIGHT:
        return _CollapsedTransition(
            None, "positive_expansion_frontier", visible_required,
            (), (), attempted_peak, False,
        )
    allowed_origin = (
        "formal_arm" if origin == "collapsed_K4" else origin
    )
    for witness in produced:
        working.append(RelativeOccurrence.create(
            instance_ordinal=_next_ordinal(working, witness),
            witness=witness, owners=owners, origin=allowed_origin,
            operation_id=identifier,
            provenance_ids=_provenance(identifier, operation),
        ))
    normalized, _canceled, collisions = _normalize_prefix(working)
    if normalized is None:
        return _CollapsedTransition(
            None, "owner_ambiguous_or_column_collision", visible_required,
            (), collisions, attempted_peak, False,
        )
    remaining = state.remaining_resource_ids
    used = state.used_resource_ids
    if chart_resource_ids:
        resources = tuple(sorted(set(chart_resource_ids)))
        if remaining != resources or used:
            return _CollapsedTransition(
                None, "chart_resource_mismatch", visible_required,
                (), (), attempted_peak, False,
            )
        remaining, used = (), resources
    before_tensor = term_sum(tuple(row.witness
                                   for row in state.live_occurrences))
    after_tensor = term_sum(tuple(row.witness for row in normalized))
    expected = (
        add_sparse(before_tensor, state.formal_witness.entries)
        if omit_formal else before_tensor
    )
    _require(after_tensor == expected,
             "collapsed transition changed its relative 729-cell tensor")
    after = _CollapsedState(
        _canonical_occurrences(normalized), state.formal_witness,
        state.formal_owner, remaining, used, state.boundary_entries,
        state.goal_pairs, max(state.peak_weight, frontier, len(normalized)),
        state.path_ids + (identifier,),
    )
    return _CollapsedTransition(
        after, "applied", visible_required, (), (), after.peak_weight,
        service,
    )


def _collapsed_charge(
    reason: str, *, seam: str, variant_id: str | None,
    state: _CollapsedState, source: RelativeOccurrence,
    required: Sequence[TermWitness], collisions: Sequence[int],
) -> FailureCharge:
    available = tuple(row.witness for row in state.live_occurrences)
    exact = tuple(row for row in state.live_occurrences
                  if row.witness == source.witness)
    source_live = any(row.occurrence_id == source.occurrence_id
                      for row in state.live_occurrences)
    lineage = sum(state.formal_owner in row.owners for row in exact)
    opposite = any(
        row.witness.column == source.witness.column
        and row.witness.entries == _negated_entries(source.witness.entries)
        for row in state.live_occurrences
    )
    label = (
        "duplicate" if len(exact) > 1 else
        "source_live" if len(exact) == 1 and source_live else
        "restored_lineage" if len(exact) == 1 and lineage else
        "restored_disconnected" if len(exact) == 1 else
        "opposite" if opposite else "open"
    )
    return FailureCharge(
        _failure_class(reason), seam, variant_id,
        _counter(required), _counter(available),
        _counter(required, classes=True), _counter(available, classes=True),
        (label, len(exact), source_live, lineage,
         tuple(sorted({row.owners for row in exact}))),
        state.boundary_entries, state.goal_pairs,
        state.remaining_resource_ids, state.used_resource_ids,
        tuple(sorted(set(collisions))), reason,
    )


def _collapsed_anchor_valid(
    source: Sequence[RelativeOccurrence], terminal: Sequence[RelativeOccurrence],
) -> bool:
    columns = set(PROTECTED_ANCHOR_COLUMNS)
    left = Counter(
        (row.witness.column, _witness_key(row.witness), row.owners)
        for row in source if row.witness.column in columns
    )
    right = Counter(
        (row.witness.column, _witness_key(row.witness), row.owners)
        for row in terminal if row.witness.column in columns
    )
    return left == right


def _collapsed_service_stage(
    root: RootSeams, seam: str, service: object | None,
) -> tuple[str, str | None]:
    """Place one expanded service in the quotient K4 dependency DAG.

    Collapsing entrance--expansion--consumer erases both intermediate ``A``
    and ``R1``.  ``X`` remains the quotient output feeding the chart.  A
    service at a post-expansion/pre-pair seam therefore factors after K4 when
    it uses X, cannot factor when it uses R1, and commutes before K4 only when
    it uses untouched source context.  The same R1 guard applies after the
    chart in X-then-R order, where R1 is still live only on the expanded face.
    At the post-entrance/pre-expansion seam, A-dependent services are likewise
    nonfactorable.  Literal replay decides whether all additional mixed
    requirements survive at the induced position.
    """

    if service is None:
        return "none", None
    operation = getattr(service, "operation", service)
    required = tuple(getattr(operation, "required_terms"))
    counts = Counter(full_witness_class_id(row) for row in required)
    r1_class = root.consumer.distinguished_required_class_id
    x_class = root.chart.distinguished_required_class_id

    if seam == SEAM_BEFORE_EXPANSION:
        a_classes = {
            full_witness_class_id(row.witness)
            for row in root.entrance_snapshot.live_occurrences
            if row.origin == "formal_arm"
            and row.operation_id
            == root.source_snapshot.formal_obligation.entrance_operation_id
        }
        _require(len(a_classes) == 1,
                 "collapsed quotient lost its unique internal A class")
        if any(counts.get(name, 0) for name in a_classes):
            return (
                "nonfactorable",
                "collapsed_internal_A_source_not_factorable",
            )
        return "before_k4", None

    if seam in {SEAM_BEFORE_ATOMIC, SEAM_BEFORE_FIRST_PAIR}:
        if counts.get(r1_class, 0):
            return (
                "nonfactorable",
                "collapsed_internal_R1_source_not_factorable",
            )
        if counts.get(x_class, 0):
            return "after_k4", None
        return "before_k4", None
    if seam == SEAM_BETWEEN_PAIR and root.root.mode == "R_then_X":
        return "after_k4", None
    if seam == SEAM_BETWEEN_PAIR and root.root.mode == "X_then_R":
        if counts.get(r1_class, 0):
            return (
                "nonfactorable",
                "collapsed_internal_R1_source_not_factorable",
            )
        return "after_chart", None
    if seam == SEAM_BEFORE_REPAIR:
        return "after_chart", None
    return "before_k4", None


def _terminal_owner_comparison(
    expanded: AttemptOutcome,
    collapsed_occurrences: Sequence[RelativeOccurrence],
) -> tuple[OwnerCounter | None, OwnerCounter, bool | None]:
    """Compare exact owner-decorated terminal occurrence multisets."""

    expanded_terminal = (
        expanded.shadow_terminal_state or expanded.terminal_state
    )
    expanded_counter = (
        None if expanded_terminal is None
        else _owner_counter(expanded_terminal.live_occurrences)
    )
    collapsed_counter = _owner_counter(collapsed_occurrences)
    agreement = (
        None if (
            expanded_counter is None
            or _owner_counter_witness_projection(expanded_counter)
            != _owner_counter_witness_projection(collapsed_counter)
        )
        else expanded_counter == collapsed_counter
    )
    return expanded_counter, collapsed_counter, agreement


def _paired_replay(
    atlas: SeamAtlas, root: RootSeams, row: AttemptOutcome, *,
    service: object | None, protected_witness_id: str,
    native_consumer_operation_id: str,
) -> PairedCollapsedOutcome:
    source = _source_protected(root, protected_witness_id)
    operations = getattr(atlas.alias_atlas, "operation_by_id", {})
    raw = operations.get(SIGNED_K4_RIGHT_FACE_OPERATION_ID) \
        if isinstance(operations, Mapping) else None
    if raw is None:
        reason = "paired_collapsed_coordinate_replay_not_in_compact_kernel"
        fallback = _CollapsedState(
            root.source_snapshot.live_occurrences,
            root.source_snapshot.formal_obligation.witness,
            root.source_snapshot.formal_obligation.formal_owner_id,
            tuple(root.chart.chart_resources.resource_ids), (),
            root.source_snapshot.boundary_entries,
            root.source_snapshot.goal_pairs,
            root.source_snapshot.peak_weight, (),
        )
        charge = _collapsed_charge(
            reason, seam=f"collapsed:{row.seam}",
            variant_id=row.atomic_variant_id, state=fallback, source=source,
            required=(), collisions=(),
        )
        cost = list(row.cost7)
        # The collapsed core was never established, so no continuation has
        # begun in this fallback branch.
        cost[4] = 0
        owner_comparison = _terminal_owner_comparison(
            row, fallback.live_occurrences,
        )
        return PairedCollapsedOutcome(
            row.root, row.service_id, row.seam,
            "paired_collapsed_not_replayed", row.typed_effect,
            tuple(cost), charge.predicate, charge, row.effect_compatible,
            row.algebraic_complement, False, False, False, False,
            *owner_comparison, "known_k4_collapsed", (),
        )

    collapsed = literal_context_operation(raw)
    chart_resources = tuple(root.chart.chart_resources.resource_ids)
    state = _CollapsedState(
        root.source_snapshot.live_occurrences,
        root.source_snapshot.formal_obligation.witness,
        root.source_snapshot.formal_obligation.formal_owner_id,
        chart_resources, (), root.source_snapshot.boundary_entries,
        root.source_snapshot.goal_pairs, root.source_snapshot.peak_weight, (),
    )
    plain_source = state
    effect_compatible, complement, exterior_residual = _effect_flags(
        atlas, root, row.typed_effect, service_present=service is not None,
        native_consumer_operation_id=native_consumer_operation_id,
    )
    foundation = _foundation(atlas)
    repair_raw = foundation.operation_by_id[foundation.repair_operation_id]
    repair = literal_context_operation(repair_raw)
    service_stage, factor_failure = _collapsed_service_stage(
        root, row.seam, service,
    )
    failure = factor_failure
    failure_required: tuple[TermWitness, ...] = (
        () if factor_failure is None or service is None
        else tuple(getattr(getattr(service, "operation", service),
                           "required_terms"))
    )
    collisions: tuple[int, ...] = ()
    service_committed = False
    core_committed = False
    continuation_missing = 0
    attempted_peak = state.peak_weight

    def apply(
        operation: object, *, origin: str,
        execution_id: str | None = None, omit_formal: bool = False,
        chart: bool = False, circular_sources: Sequence[TermWitness] = (),
        service_step: bool = False,
    ) -> bool:
        nonlocal state, failure, failure_required, collisions
        nonlocal service_committed, core_committed, continuation_missing
        nonlocal attempted_peak
        result = _collapsed_apply(
            state, operation, origin=origin, operation_id=execution_id,
            omit_formal=omit_formal,
            chart_resource_ids=chart_resources if chart else (),
            circular_sources=circular_sources, service=service_step,
            protected_source_occurrence_id=(
                source.occurrence_id if service_step else None
            ),
        )
        attempted_peak = max(attempted_peak, result.attempted_peak)
        if result.state is None:
            failure = result.reason
            failure_required = result.required_terms
            collisions = result.collision_columns
            if core_committed:
                continuation_missing = _continuation_residual(
                    result.missing_terms, result.reason,
                )
            return False
        state = result.state
        service_committed |= result.service_committed
        core_committed |= origin == "collapsed_K4"
        return True

    if service is not None and service_stage == "before_k4":
        apply(
            getattr(service, "operation", service),
            origin="inherited_service",
            execution_id=str(getattr(service, "service_id")),
            circular_sources=(
                *tuple(collapsed.produced_terms),
                *tuple(root.chart.produced_terms),
                *tuple(repair.produced_terms),
            ), service_step=True,
        )
    if failure is None:
        apply(collapsed, origin="collapsed_K4", omit_formal=True)
    if failure is None and service is not None and service_stage == "after_k4":
        apply(
            getattr(service, "operation", service),
            origin="inherited_service",
            execution_id=str(getattr(service, "service_id")),
            circular_sources=(
                *tuple(root.chart.produced_terms),
                *tuple(repair.produced_terms),
            ), service_step=True,
        )
    if failure is None:
        apply(root.chart, origin="X_chart", chart=True)
    if failure is None and service is not None and service_stage == "after_chart":
        apply(
            getattr(service, "operation", service),
            origin="inherited_service",
            execution_id=str(getattr(service, "service_id")),
            circular_sources=tuple(repair.produced_terms),
            service_step=True,
        )
    if failure is None and not apply(repair, origin="fixed_repair"):
        failure = "repair:" + str(failure)

    exact = tuple(actual for actual in state.live_occurrences
                  if actual.witness == source.witness)
    untouched = bool(
        len(exact) == 1
        and exact[0].occurrence_id == source.occurrence_id
        and exact[0].owners == source.owners
        and exact[0].origin == "named_source"
        and exact[0].operation_id is None
    )
    if failure is None and not untouched:
        failure = "exact_protected_witness_not_untouched"
    if failure is None and not _collapsed_anchor_valid(
        plain_source.live_occurrences, state.live_occurrences,
    ):
        failure = "sealed_anchor_changed"
    if failure is None and (
        state.boundary_entries != plain_source.boundary_entries
        or state.goal_pairs != plain_source.goal_pairs
    ):
        failure = "boundary_or_goal_changed"
    if failure is None and state.remaining_resource_ids:
        failure = "open_chart_resources"
    coordinate = failure is None
    charge = None if coordinate else _collapsed_charge(
        str(failure), seam=f"collapsed:{row.seam}",
        variant_id=row.atomic_variant_id, state=state, source=source,
        required=failure_required, collisions=collisions,
    )
    unmatched = 0 if charge is None else sum(
        max(0, count - dict(charge.available_class_counter).get(name, 0))
        for name, count in charge.required_class_counter
    )
    cost = (
        int(service_committed),
        max(0, attempted_peak - len(plain_source.live_occurrences)),
        unmatched, exterior_residual,
        continuation_missing,
        len(state.remaining_resource_ids), len(collisions),
    )
    exact_729 = (
        term_sum(tuple(collapsed.required_terms))
        == term_sum(tuple(collapsed.produced_terms))
    )
    owner_comparison = _terminal_owner_comparison(
        row, state.live_occurrences,
    )
    return PairedCollapsedOutcome(
        row.root, row.service_id, row.seam,
        "coordinate" if coordinate else "failed", row.typed_effect,
        cost, None if charge is None else charge.predicate, charge,
        effect_compatible, complement, coordinate, exact_729, untouched,
        False, *owner_comparison, "known_k4_collapsed", state.path_ids,
    )


def _variant_rows(root: RootSeams, seam: SeamState) -> tuple[AtomicVariant | None, ...]:
    if root.root.mode != "atomic":
        return (None,)
    shelf = root.state_at(SEAM_BEFORE_ATOMIC)
    _require(shelf is not None and bool(shelf.atomic_variants),
             "atomic root lost its frozen variant shelf")
    # A service has one common pre-envelope state, but every selected frozen
    # variant is a distinct downstream realization.
    return tuple(shelf.atomic_variants)


def _identity_seam(root: RootSeams) -> SeamState:
    row = root.state_at(SEAM_BEFORE_ENTRANCE)
    _require(row is not None, "identity route has no source-start seam")
    return row


def _service_index(shelf: object) -> Mapping[str, object]:
    rows = tuple(getattr(shelf, "services", ()))
    if not rows and type(shelf) in {tuple, list}:
        rows = tuple(shelf)  # type: ignore[arg-type]
    result = {str(getattr(row, "service_id")): row for row in rows}
    _require(len(result) == len(rows), "service shelf repeats an identity")
    return result


def _compile(
    seam_atlas: SeamAtlas, *, protected_witness_id: str,
    native_consumer_operation_id: str,
) -> AttemptAtlas:
    service_by_id = _service_index(seam_atlas.service_shelf)
    identities = []
    groups = []
    for root, partition in zip(
        seam_atlas.roots, seam_atlas.partitions, strict=True,
    ):
        identity_rows = []
        seam = _identity_seam(root)
        for variant in _variant_rows(root, seam):
            row = _expanded_outcome(
                seam_atlas, root, service=None, seam=seam,
                variant=variant, ordinal=0,
                protected_witness_id=protected_witness_id,
                native_consumer_operation_id=native_consumer_operation_id,
            )
            if root.root.consumer_operation_id == native_consumer_operation_id:
                row = replace(row, paired_collapsed=_paired_replay(
                    seam_atlas, root, row, service=None,
                    protected_witness_id=protected_witness_id,
                    native_consumer_operation_id=(
                        native_consumer_operation_id
                    ),
                ))
            identity_rows.append(row)
        identities.append(IdentityOutcome(root.root, tuple(identity_rows)))
        state_by_key = {row.key: row for row in root.states}
        for ready in partition.included:
            service = service_by_id[ready.service_id]
            outcomes = []
            for match in ready.matches:
                seam = state_by_key[match.seam]
                for variant in _variant_rows(root, seam):
                    row = _expanded_outcome(
                        seam_atlas, root, service=service, seam=seam,
                        variant=variant, ordinal=0,
                        protected_witness_id=protected_witness_id,
                        native_consumer_operation_id=(
                            native_consumer_operation_id
                        ),
                    )
                    if (root.root.consumer_operation_id
                            == native_consumer_operation_id):
                        row = replace(row, paired_collapsed=_paired_replay(
                            seam_atlas, root, row, service=service,
                            protected_witness_id=protected_witness_id,
                            native_consumer_operation_id=(
                                native_consumer_operation_id
                            ),
                        ))
                    outcomes.append(row)
            groups.append(ServiceAttemptGroup(
                root.root, ready.service_id, ready, tuple(outcomes),
            ))
    identities = tuple(sorted(identities, key=lambda row: row.root))
    groups = tuple(sorted(groups, key=lambda row: (row.root, row.service_id)))
    return AttemptAtlas(
        identities, groups,
        len(seam_atlas.roots) * len(seam_atlas.service_ids) - len(groups),
        len(seam_atlas.roots), len(seam_atlas.service_ids), seam_atlas,
    )


@lru_cache(maxsize=1)
def _compile_default() -> AttemptAtlas:
    return _compile(
        compile_seam_atlas(), protected_witness_id=PROTECTED_M_WITNESS_ID,
        native_consumer_operation_id=NATIVE_M_CONSUMER_OPERATION_ID,
    )


def compile_attempt_atlas(
    seam_atlas: SeamAtlas | None = None, *,
    protected_witness_id: str = PROTECTED_M_WITNESS_ID,
    native_consumer_operation_id: str = NATIVE_M_CONSUMER_OPERATION_ID,
) -> AttemptAtlas:
    """Compile identity and every ready one-service logical pair.

    Excluded pairs remain covered by the exact all-seams absence partition in
    ``seam_atlas``.  They are counted logically but are not inflated into
    synthetic realization rows.
    """

    _require(_valid_id(protected_witness_id),
             "protected witness identity is malformed")
    _require(_valid_id(native_consumer_operation_id),
             "native consumer operation identity is malformed")
    if (seam_atlas is None
            and protected_witness_id == PROTECTED_M_WITNESS_ID
            and native_consumer_operation_id
            == NATIVE_M_CONSUMER_OPERATION_ID):
        return _compile_default()
    return _compile(
        compile_seam_atlas() if seam_atlas is None else seam_atlas,
        protected_witness_id=protected_witness_id,
        native_consumer_operation_id=native_consumer_operation_id,
    )


# Natural spelling for transaction-oriented callers.
compile_transaction_attempts = compile_attempt_atlas


__all__ = [
    "AttemptAtlas", "AttemptKey", "AttemptOutcome", "AttemptTrace",
    "FailureCharge", "IdentityOutcome", "PairedCollapsedOutcome",
    "PRESENTATION_COLLAPSED", "PRESENTATION_EXPANDED", "Plan25AttemptError",
    "ServiceAttemptGroup", "TransitionEvent", "TypedEffect",
    "compile_attempt_atlas", "compile_transaction_attempts",
]
