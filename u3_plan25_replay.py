#!/usr/bin/env python3
"""Canonical no-service seams and exact service readiness for Plan 25.

The objects in this module are deliberately semantic.  A seam retains the
actual immutable Plan-24 relative state from which a later one-service replay
can start.  Readiness is derived only from a complete required-witness
multiset at one of those reached states; interface overlap and aggregate
effect counters are not used.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from plan24_records import (
    AtomicVariant, RelativeOccurrence, RelativePostExpansionState,
    SuffixOperandRow,
)
from plan25_fixture_data import (
    EXCEPTIONAL_ARM_ID, EXPECTED_EXCEPTIONAL_ROOT_COUNT,
    EXPECTED_SERVICE_COUNT, PROTECTED_M_WITNESS_ID,
)
from u3_plan24_lift import apply_relative_operand, attach_chart_resources
from u3_plan24_service_lift import RelativePrefixSnapshot


EXPECTED_READY_ROOT_SERVICE_PAIR_COUNT = 2_151
EXPECTED_READY_COUNT_HISTOGRAM = Counter({41: 24, 97: 9, 98: 3})

SEAM_BEFORE_ENTRANCE = "before_formal_entrance"
SEAM_BEFORE_EXPANSION = "before_A_expansion"
SEAM_BEFORE_FIRST_PAIR = "before_first_pair_step"
SEAM_BETWEEN_PAIR = "between_pair_steps"
SEAM_BEFORE_ATOMIC = "before_atomic"
SEAM_BEFORE_REPAIR = "before_conditional_repair"


class Plan25ReplayError(ValueError):
    """A canonical seam or exact readiness partition is inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan25ReplayError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _witness_key(row: TermWitness) -> tuple[object, ...]:
    return row.term_key, full_witness_class_id(row), row.term_sha256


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
    witness_class = full_witness_class_id(witness)
    ordinals = tuple(
        row.instance_ordinal for row in rows
        if full_witness_class_id(row.witness) == witness_class
    )
    return 0 if not ordinals else max(ordinals) + 1


def _counter(
    witnesses: Iterable[TermWitness], *, classes: bool,
) -> tuple[tuple[str, int], ...]:
    key = full_witness_class_id if classes else lambda row: row.term_sha256
    return tuple(sorted(Counter(key(row) for row in witnesses).items()))


def _contains(
    available: Sequence[tuple[str, int]],
    required: Sequence[tuple[str, int]],
) -> bool:
    counts = dict(available)
    return all(counts.get(identifier, 0) >= multiplicity
               for identifier, multiplicity in required)


@dataclass(frozen=True, slots=True, order=True)
class RootKey:
    """The single semantic identity of an exceptional Plan-25 root."""

    consumer_operation_id: str
    chart_operation_id: str
    mode: str

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.consumer_operation_id)
            and _valid_id(self.chart_operation_id)
            and self.mode in {"R_then_X", "X_then_R", "atomic"},
            "root key lost its consumer, chart, or mode",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "consumer_operation_id": self.consumer_operation_id,
            "chart_operation_id": self.chart_operation_id,
            "mode": self.mode,
        }


@dataclass(frozen=True, slots=True)
class SeamKey:
    root: RootKey
    seam: str
    ordinal: int
    atomic_variant_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _require(
            self.seam in {
                SEAM_BEFORE_ENTRANCE, SEAM_BEFORE_EXPANSION,
                SEAM_BEFORE_FIRST_PAIR, SEAM_BETWEEN_PAIR,
                SEAM_BEFORE_ATOMIC, SEAM_BEFORE_REPAIR,
            }
            and type(self.ordinal) is int and self.ordinal >= 0
            and self.atomic_variant_ids
            == tuple(sorted(set(self.atomic_variant_ids)))
            and all(_valid_id(row) for row in self.atomic_variant_ids)
            and ((self.seam == SEAM_BEFORE_ATOMIC)
                 == bool(self.atomic_variant_ids)),
            "seam key lost its canonical ordinal or atomic variants",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "root": self.root.to_data(), "seam": self.seam,
            "ordinal": self.ordinal,
            "atomic_variant_ids": list(self.atomic_variant_ids),
        }


RelativeState = RelativePrefixSnapshot | RelativePostExpansionState


@dataclass(frozen=True, slots=True)
class SeamState:
    """One reached, legal, pre-checkpoint no-service state."""

    key: SeamKey
    state: RelativeState = field(compare=False, repr=False)
    chart_resource_ids: tuple[str, ...] = ()
    atomic_variants: tuple[AtomicVariant, ...] = field(
        default=(), compare=False, repr=False,
    )

    def __post_init__(self) -> None:
        variant_ids = tuple(sorted(row.variant_id
                                   for row in self.atomic_variants))
        _require(
            type(self.state) in {
                RelativePrefixSnapshot, RelativePostExpansionState
            }
            and self.chart_resource_ids
            == tuple(sorted(set(self.chart_resource_ids)))
            and variant_ids == self.key.atomic_variant_ids
            and len({row.variant_id for row in self.atomic_variants})
            == len(self.atomic_variants),
            "seam state lost its Plan-24 state or atomic variant shelf",
        )

    @property
    def live_occurrences(self) -> tuple[RelativeOccurrence, ...]:
        return tuple(self.state.live_occurrences)

    @property
    def formal_obligation(self) -> object:
        return self.state.formal_obligation

    @property
    def available_resource_ids(self) -> tuple[str, ...]:
        if type(self.state) is RelativePrefixSnapshot:
            return self.chart_resource_ids
        return tuple(self.state.remaining_resource_ids)

    @property
    def used_resource_ids(self) -> tuple[str, ...]:
        if type(self.state) is RelativePrefixSnapshot:
            return ()
        return tuple(self.state.used_resource_ids)

    @property
    def boundary_entries(self) -> tuple[tuple[int, int], ...]:
        return tuple(self.state.boundary_entries)

    @property
    def goal_pairs(self) -> tuple[tuple[int, int], ...]:
        return tuple(self.state.goal_pairs)

    @property
    def peak_weight(self) -> int:
        return self.state.peak_weight

    @property
    def live_weight(self) -> int:
        return len(self.live_occurrences)

    @property
    def executed_operation_ids(self) -> tuple[str, ...]:
        return tuple(self.state.path_ids)

    @property
    def available_literal_counter(self) -> tuple[tuple[str, int], ...]:
        return _counter(
            (row.witness for row in self.live_occurrences), classes=False,
        )

    @property
    def available_class_counter(self) -> tuple[tuple[str, int], ...]:
        return _counter(
            (row.witness for row in self.live_occurrences), classes=True,
        )

    def to_data(self) -> dict[str, object]:
        return {
            "key": self.key.to_data(),
            "state_id": self.state.state_id,
            "executed_operation_ids": list(self.executed_operation_ids),
            "live_occurrences": [row.to_data()
                                 for row in self.live_occurrences],
            "formal_obligation": self.formal_obligation.to_data(),
            "available_resource_ids": list(self.available_resource_ids),
            "used_resource_ids": list(self.used_resource_ids),
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pairs": [list(row) for row in self.goal_pairs],
            "live_weight": self.live_weight,
            "peak_weight": self.peak_weight,
        }


@dataclass(frozen=True, slots=True)
class RootSeams:
    root: RootKey
    pair_id: str
    states: tuple[SeamState, ...]
    first_restoration_operation_id: str | None
    first_failure: tuple[str, str] | None
    consumer: SuffixOperandRow = field(compare=False, repr=False)
    chart: SuffixOperandRow = field(compare=False, repr=False)
    source_snapshot: RelativePrefixSnapshot = field(compare=False, repr=False)
    entrance_snapshot: RelativePrefixSnapshot = field(compare=False, repr=False)
    post_expansion_prefix: RelativePostExpansionState = field(
        compare=False, repr=False,
    )

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.pair_id)
            and self.consumer.operation_id == self.root.consumer_operation_id
            and self.chart.operation_id == self.root.chart_operation_id
            and self.states
            and tuple(row.key.ordinal for row in self.states)
            == tuple(range(len(self.states)))
            and all(row.key.root == self.root for row in self.states)
            and (self.first_restoration_operation_id is None
                 or _valid_id(self.first_restoration_operation_id)),
            "root seam trace changed its root, order, or terminal event",
        )

    def state_at(self, seam: str) -> SeamState | None:
        return next((row for row in self.states if row.key.seam == seam), None)

    def to_data(self) -> dict[str, object]:
        return {
            "root": self.root.to_data(),
            "states": [row.to_data() for row in self.states],
            "first_restoration_operation_id": (
                self.first_restoration_operation_id
            ),
            "first_failure": (
                None if self.first_failure is None
                else list(self.first_failure)
            ),
        }


@dataclass(frozen=True, slots=True)
class ReadinessMatch:
    seam: SeamKey
    literal_ready: bool
    class_ready: bool

    def __post_init__(self) -> None:
        _require(self.literal_ready or self.class_ready,
                 "readiness match has no exact or class source match")


@dataclass(frozen=True, slots=True)
class ServiceReadiness:
    service_id: str
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    required_literal_counter: tuple[tuple[str, int], ...]
    required_class_counter: tuple[tuple[str, int], ...]
    matches: tuple[ReadinessMatch, ...]

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.service_id) and bool(self.matches)
            and self.required_literal_counter
            == _counter(self.required_terms, classes=False)
            and self.required_class_counter
            == _counter(self.required_terms, classes=True),
            "ready service lost its complete required multiset or seams",
        )


@dataclass(frozen=True, slots=True)
class ReadinessPartition:
    root: RootKey
    included: tuple[ServiceReadiness, ...]
    excluded_service_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        included_ids = tuple(row.service_id for row in self.included)
        _require(
            included_ids == tuple(sorted(set(included_ids)))
            and self.excluded_service_ids
            == tuple(sorted(set(self.excluded_service_ids)))
            and not set(included_ids) & set(self.excluded_service_ids),
            "readiness partition is noncanonical or overlapping",
        )

    @property
    def included_service_ids(self) -> tuple[str, ...]:
        return tuple(row.service_id for row in self.included)

    @property
    def included_count(self) -> int:
        return len(self.included)

    @property
    def excluded_count(self) -> int:
        return len(self.excluded_service_ids)

    def to_data(self) -> dict[str, object]:
        return {
            "root": self.root.to_data(),
            "included_service_ids": list(self.included_service_ids),
            "excluded_service_ids": list(self.excluded_service_ids),
            "ready_seams_by_service": {
                row.service_id: [match.seam.to_data()
                                 for match in row.matches]
                for row in self.included
            },
        }


@dataclass(frozen=True, slots=True)
class SeamAtlas:
    roots: tuple[RootSeams, ...]
    partitions: tuple[ReadinessPartition, ...]
    service_ids: tuple[str, ...]
    exceptional_prefix: RelativePostExpansionState = field(
        compare=False, repr=False,
    )
    alias_atlas: object = field(compare=False, repr=False)
    service_shelf: object = field(compare=False, repr=False)

    def __post_init__(self) -> None:
        root_keys = tuple(row.root for row in self.roots)
        _require(
            root_keys == tuple(sorted(set(root_keys)))
            and tuple(row.root for row in self.partitions) == root_keys
            and self.service_ids == tuple(sorted(set(self.service_ids)))
            and all(
                row.included_count + row.excluded_count == len(self.service_ids)
                for row in self.partitions
            ),
            "seam atlas lost root order or exact service coverage",
        )

    @property
    def included_pair_count(self) -> int:
        return sum(row.included_count for row in self.partitions)

    @property
    def included_count_histogram(self) -> Counter[int]:
        return Counter(row.included_count for row in self.partitions)

    def seams_for(self, root: RootKey) -> RootSeams:
        rows = tuple(row for row in self.roots if row.root == root)
        _require(len(rows) == 1, "semantic root has no unique seam trace")
        return rows[0]

    def partition_for(self, root: RootKey) -> ReadinessPartition:
        rows = tuple(row for row in self.partitions if row.root == root)
        _require(len(rows) == 1, "semantic root has no unique readiness partition")
        return rows[0]

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        result: dict[str, object] = {
            "schema": "plan25_semantic_seam_atlas_v1",
            "root_count": len(self.roots),
            "service_count": len(self.service_ids),
            "reached_seam_count": sum(len(row.states) for row in self.roots),
            "included_pair_count": self.included_pair_count,
            "excluded_pair_count": (
                len(self.roots) * len(self.service_ids)
                - self.included_pair_count
            ),
            "included_count_histogram": {
                str(key): value
                for key, value in sorted(self.included_count_histogram.items())
            },
            "atomic_service_placement": "immediately_before_envelope",
            "service_dependent_atomic_variants": False,
        }
        if include_rows:
            result["roots"] = [row.to_data() for row in self.roots]
            result["partitions"] = [row.to_data() for row in self.partitions]
        return result


def _source_snapshot(
    prefix: RelativePostExpansionState, foundation: object,
) -> RelativePrefixSnapshot:
    view = foundation.source_state.view
    rows = []
    ordinals: Counter[str] = Counter()
    for source in tuple(view.terms):
        witness_class = full_witness_class_id(source.witness)
        rows.append(RelativeOccurrence.create(
            instance_ordinal=ordinals[witness_class], witness=source.witness,
            owners=tuple(source.owners), origin="named_source",
            operation_id=None, provenance_ids=(),
        ))
        ordinals[witness_class] += 1
    occurrences = _canonical_occurrences(rows)
    source_entries = term_sum(tuple(row.witness for row in occurrences))
    _require(source_entries == prefix.source_tensor_entries,
             "named source differs from the exceptional prefix")
    return RelativePrefixSnapshot.create(
        phase=SEAM_BEFORE_ENTRANCE, arm_id=prefix.arm_id,
        source_future_id=prefix.source_future_id,
        live_occurrences=occurrences,
        formal_obligation=prefix.formal_obligation,
        source_tensor_entries=source_entries,
        current_tensor_entries=source_entries,
        boundary_entries=prefix.boundary_entries,
        goal_pairs=prefix.goal_pairs, path_ids=(), step_kinds=(),
        step_roles=(), peak_weight=len(occurrences),
    )


def _entrance_snapshot(
    source: RelativePrefixSnapshot, cut: object,
) -> RelativePrefixSnapshot:
    pending = list(source.live_occurrences)
    selected = []
    for binding in tuple(getattr(cut, "source_present")):
        wanted = binding.witness
        index = next((i for i, row in enumerate(pending)
                      if row.witness == wanted), None)
        if index is None:
            wanted_class = full_witness_class_id(wanted)
            index = next((i for i, row in enumerate(pending)
                          if full_witness_class_id(row.witness)
                          == wanted_class), None)
        _require(index is not None,
                 "exceptional entrance lacks a named-source occurrence")
        selected.append(pending.pop(index))
    owners = tuple(sorted({
        source.formal_obligation.formal_owner_id,
        *(owner for row in selected for owner in row.owners),
    }))
    operation_id = str(getattr(cut, "operation_id"))
    provenance = tuple(sorted({
        operation_id,
        *(row for row in source.formal_obligation.provenance_ids
          if _valid_id(row)),
    }))
    working = list(pending)
    a_plus = getattr(cut, "a_plus_witness")
    for witness in sorted(tuple(getattr(cut, "produced_terms")),
                          key=_witness_key):
        working.append(RelativeOccurrence.create(
            instance_ordinal=_next_ordinal(working, witness),
            witness=witness, owners=owners,
            origin="formal_arm" if witness == a_plus else "arm_cooutput",
            operation_id=operation_id, provenance_ids=provenance,
        ))
    occurrences = _canonical_occurrences(working)
    current_entries = term_sum(tuple(row.witness for row in occurrences))
    return RelativePrefixSnapshot.create(
        phase=SEAM_BEFORE_EXPANSION, arm_id=source.arm_id,
        source_future_id=source.source_future_id,
        live_occurrences=occurrences,
        formal_obligation=source.formal_obligation,
        source_tensor_entries=source.source_tensor_entries,
        current_tensor_entries=current_entries,
        boundary_entries=source.boundary_entries,
        goal_pairs=source.goal_pairs,
        path_ids=(operation_id,), step_kinds=("relative",),
        step_roles=("formal_A_entrance",),
        peak_weight=max(source.peak_weight, len(occurrences)),
    )


def _exact_protected_increase(
    before: RelativeState, after: RelativePostExpansionState,
) -> bool:
    left = Counter(row.witness.term_sha256 for row in before.live_occurrences)
    right = Counter(row.witness.term_sha256 for row in after.live_occurrences)
    return right[PROTECTED_M_WITNESS_ID] > left[PROTECTED_M_WITNESS_ID]


def _state(
    root: RootKey, seam: str, ordinal: int, state: RelativeState, *,
    resource_ids: Sequence[str], variants: Sequence[AtomicVariant] = (),
) -> SeamState:
    variant_rows = tuple(sorted(variants, key=lambda row: row.variant_id))
    return SeamState(
        SeamKey(root, seam, ordinal,
                tuple(row.variant_id for row in variant_rows)),
        state, tuple(sorted(set(resource_ids))), variant_rows,
    )


def _root_seams(
    root_row: object, *, prefix: RelativePostExpansionState,
    source: RelativePrefixSnapshot, entrance: RelativePrefixSnapshot,
    consumer: SuffixOperandRow, chart: SuffixOperandRow,
    variants: Sequence[AtomicVariant],
) -> RootSeams:
    root = RootKey(
        str(getattr(root_row, "consumer_operation_id")),
        str(getattr(root_row, "chart_operation_id")),
        str(getattr(root_row, "mode")),
    )
    resource_ids = tuple(chart.chart_resources.resource_ids)
    current = attach_chart_resources(prefix, chart)
    states = [
        _state(root, SEAM_BEFORE_ENTRANCE, 0, source,
               resource_ids=resource_ids),
        _state(root, SEAM_BEFORE_EXPANSION, 1, entrance,
               resource_ids=resource_ids),
    ]
    restoration = None
    failure = None
    if root.mode == "atomic":
        # One service may run here, after an inherited atomic variant has
        # been selected.  There is deliberately no service seam inside the
        # envelope and readiness is not multiplied by its variants.
        states.append(_state(
            root, SEAM_BEFORE_ATOMIC, 2, current,
            resource_ids=resource_ids, variants=variants,
        ))
    else:
        states.append(_state(
            root, SEAM_BEFORE_FIRST_PAIR, 2, current,
            resource_ids=resource_ids,
        ))
        ordered = (
            ((consumer, "R1_consumer"), (chart, "X_chart"))
            if root.mode == "R_then_X" else
            ((chart, "X_chart"), (consumer, "R1_consumer"))
        )
        before = current
        first = apply_relative_operand(
            current, ordered[0][0], step_role=ordered[0][1],
        )
        if first.after is None:
            failure = (states[-1].key.seam, first.reason)
        elif _exact_protected_increase(before, first.after):
            restoration = ordered[0][0].operation_id
        else:
            current = first.after
            states.append(_state(
                root, SEAM_BETWEEN_PAIR, len(states), current,
                resource_ids=resource_ids,
            ))
            before = current
            second = apply_relative_operand(
                current, ordered[1][0], step_role=ordered[1][1],
            )
            if second.after is None:
                failure = (states[-1].key.seam, second.reason)
            elif _exact_protected_increase(before, second.after):
                restoration = ordered[1][0].operation_id
            else:
                current = second.after
                states.append(_state(
                    root, SEAM_BEFORE_REPAIR, len(states), current,
                    resource_ids=resource_ids,
                ))
    return RootSeams(
        root, str(getattr(root_row, "pair_id")), tuple(states), restoration,
        failure, consumer, chart, source, entrance, prefix,
    )


def _service_rows(service_shelf: object) -> tuple[object, ...]:
    rows = tuple(getattr(service_shelf, "services", ()))
    if not rows and type(service_shelf) in {tuple, list}:
        rows = tuple(service_shelf)  # type: ignore[arg-type]
    result = tuple(sorted(rows, key=lambda row: str(row.service_id)))
    _require(result and len({row.service_id for row in result}) == len(result),
             "directed service shelf is empty or repeats an identity")
    return result


def _readiness_partition(
    root: RootSeams, services: Sequence[object],
) -> ReadinessPartition:
    included = []
    excluded = []
    for service in services:
        operation = getattr(service, "operation", service)
        required = tuple(getattr(operation, "required_terms"))
        literal_required = _counter(required, classes=False)
        class_required = _counter(required, classes=True)
        matches = []
        for seam in root.states:
            literal = _contains(
                seam.available_literal_counter, literal_required,
            )
            classes = _contains(
                seam.available_class_counter, class_required,
            )
            if literal or classes:
                matches.append(ReadinessMatch(seam.key, literal, classes))
        service_id = str(getattr(service, "service_id"))
        if matches:
            included.append(ServiceReadiness(
                service_id, required, literal_required, class_required,
                tuple(matches),
            ))
        else:
            excluded.append(service_id)
    return ReadinessPartition(
        root.root, tuple(included), tuple(sorted(excluded)),
    )


def _compile(alias_atlas: object, service_shelf: object) -> SeamAtlas:
    interface = getattr(alias_atlas, "source_interface")
    prefix_rows = tuple(getattr(interface, "prefixes"))
    prefix_id = str(getattr(alias_atlas, "exceptional_prefix_id"))
    prefixes = tuple(row for row in prefix_rows if row.state_id == prefix_id)
    _require(
        len(prefixes) == 1 and type(prefixes[0]) is RelativePostExpansionState,
        "alias does not expose its full exceptional relative prefix",
    )
    prefix = prefixes[0]
    _require(prefix.arm_id == EXCEPTIONAL_ARM_ID,
             "exceptional prefix is bound to another cut")
    source = _source_snapshot(prefix, interface.foundation)
    entrance = _entrance_snapshot(source, getattr(alias_atlas, "exceptional_cut"))
    consumers = {row.operation_id: row
                 for row in tuple(getattr(interface, "consumer_operands"))}
    charts = {row.operation_id: row
              for row in tuple(getattr(interface, "chart_operands"))}
    slots = {row.pair_id: row for row in tuple(
        getattr(getattr(alias_atlas, "source_composition"), "pair_slots")
    )}
    root_rows = tuple(getattr(alias_atlas, "roots"))
    roots = []
    for row in root_rows:
        pair_id = str(getattr(row, "pair_id"))
        _require(pair_id in slots, "root has no inherited atomic slot")
        roots.append(_root_seams(
            row, prefix=prefix, source=source, entrance=entrance,
            consumer=consumers[row.consumer_operation_id],
            chart=charts[row.chart_operation_id],
            variants=slots[pair_id].variants,
        ))
    root_seams = tuple(sorted(roots, key=lambda row: row.root))
    services = _service_rows(service_shelf)
    partitions = tuple(
        _readiness_partition(root, services) for root in root_seams
    )
    atlas = SeamAtlas(
        root_seams, partitions,
        tuple(str(row.service_id) for row in services), prefix,
        alias_atlas, service_shelf,
    )
    if (len(root_seams) == EXPECTED_EXCEPTIONAL_ROOT_COUNT
            and len(services) == EXPECTED_SERVICE_COUNT):
        _require(
            atlas.included_pair_count
            == EXPECTED_READY_ROOT_SERVICE_PAIR_COUNT
            and atlas.included_count_histogram
            == EXPECTED_READY_COUNT_HISTOGRAM,
            "live readiness lost the 24x41 + 9x97 + 3x98 census",
        )
    return atlas


@lru_cache(maxsize=1)
def _compile_default() -> SeamAtlas:
    from u3_plan24_ingress import compile_ingress_foundation
    from u3_plan25_alias import compile_alias_atlas

    return _compile(compile_alias_atlas(), compile_ingress_foundation())


def compile_seam_atlas(
    alias_atlas: object | None = None, service_shelf: object | None = None,
) -> SeamAtlas:
    """Compile reached no-service seams and the exact 36-root partition.

    ``service_shelf`` may be the Plan-24 ingress foundation, the Plan-25
    effect object (used only for its ``services`` shelf), or a service tuple.
    Its older broad effect partitions are intentionally ignored.
    """

    if alias_atlas is None and service_shelf is None:
        return _compile_default()
    if alias_atlas is None:
        from u3_plan25_alias import compile_alias_atlas
        alias_atlas = compile_alias_atlas()
    if service_shelf is None:
        from u3_plan24_ingress import compile_ingress_foundation
        service_shelf = compile_ingress_foundation()
    return _compile(alias_atlas, service_shelf)


# Compatibility spelling for callers that name the phase rather than object.
compile_replay_atlas = compile_seam_atlas


__all__ = [
    "EXPECTED_READY_COUNT_HISTOGRAM",
    "EXPECTED_READY_ROOT_SERVICE_PAIR_COUNT", "Plan25ReplayError",
    "ReadinessMatch", "ReadinessPartition", "RootKey", "RootSeams",
    "SeamAtlas", "SeamKey", "SeamState", "ServiceReadiness",
    "compile_replay_atlas", "compile_seam_atlas",
]
