#!/usr/bin/env python3
"""Plan-25 Phase 5: global signed effects and committed macro ambiguities.

This module is deliberately downstream of the literal attempt replay.  It
does not add an operation, a service placement, or a transaction outcome.
It performs two finite analyses which were not represented by the old
presentation-kind histogram:

* every unique consumer is convolved with every inherited directed service,
  whether or not that service is ready at a legal seam; and
* exact, lineage-valid expanded outcomes are cut at their first protected
  checkpoint, deduplicated as committed causal presentations, and compared
  whenever their literal exterior arrows agree.

The paired collapsed K4 rows remain mandatory comparison controls.  They are
never inserted into the operation grammar.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
from itertools import combinations
from typing import Iterable, Mapping, Sequence

from plan14_records import add_sparse, negate_sparse
from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from plan24_records import RelativeOccurrence
from plan25_fixture_data import (
    NATIVE_M_CONSUMER_OPERATION_ID,
    SIGNED_K4_RIGHT_FACE_OPERATION_ID,
)
from u3_plan25_attempts import (
    AttemptAtlas, AttemptKey, AttemptOutcome, AttemptTrace,
    PairedCollapsedOutcome, TransitionEvent, compile_attempt_atlas,
)
from u3_plan25_replay import RootKey, RootSeams, SeamAtlas


SignedCounter = tuple[tuple[str, int], ...]
ExteriorCounter = tuple[tuple[str, int], ...]
TaggedPortCounter = tuple[tuple[str, str, int], ...]
FixedFormalBoundary = tuple[str, str, int]


class Plan25Phase5Error(ValueError):
    """A signed-effect or committed-presentation replay is inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan25Phase5Error(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _operation(value: object) -> object:
    return getattr(value, "operation", value)


def _operation_id(value: object) -> str:
    operation = _operation(value)
    identifier = getattr(operation, "operation_id", None)
    # Some inherited directed-service wrappers deliberately use the service
    # address as the executable address and expose an anonymous equation.
    # That is still a literal identity, not a synthesized digest.
    if not _valid_id(identifier):
        identifier = getattr(value, "service_id", None)
    _require(_valid_id(identifier), "operation has no literal identity")
    return str(identifier)


def _service_id(value: object) -> str:
    identifier = getattr(value, "service_id", None)
    _require(_valid_id(identifier), "service has no directed identity")
    return str(identifier)


def _terms(value: object, side: str) -> tuple[TermWitness, ...]:
    rows = tuple(getattr(_operation(value), side, ()))
    _require(
        all(type(row) is TermWitness for row in rows),
        "operation side lost a literal TermWitness",
    )
    return rows


def _canonical_counter(values: Mapping[str, int] | Counter[str]) -> SignedCounter:
    return tuple(sorted(
        (identifier, multiplicity)
        for identifier, multiplicity in values.items() if multiplicity
    ))


def _signed_effect(
    required: Iterable[TermWitness], produced: Iterable[TermWitness],
) -> SignedCounter:
    values: Counter[str] = Counter(
        row.term_sha256 for row in produced
    )
    values.subtract(row.term_sha256 for row in required)
    return _canonical_counter(values)


def _class_effect(
    required: Iterable[TermWitness], produced: Iterable[TermWitness],
) -> SignedCounter:
    values: Counter[str] = Counter(full_witness_class_id(row) for row in produced)
    values.subtract(full_witness_class_id(row) for row in required)
    return _canonical_counter(values)


def _add_effects(*values: SignedCounter) -> SignedCounter:
    result: Counter[str] = Counter()
    for value in values:
        result.update(dict(value))
    return _canonical_counter(result)


def _relative_sides(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
    formal_witness_id: str,
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    pending = list(required)
    index = next((
        ordinal for ordinal, row in enumerate(pending)
        if row.term_sha256 == formal_witness_id
    ), None)
    _require(index is not None,
             "root exterior lacks its fixed formal-hole representative")
    pending.pop(index)
    return tuple(pending), tuple(produced)


def _l1(value: SignedCounter) -> int:
    return sum(abs(multiplicity) for _identifier, multiplicity in value)


def _split_exterior(value: SignedCounter) -> tuple[ExteriorCounter, ExteriorCounter]:
    required = tuple(
        (identifier, -multiplicity)
        for identifier, multiplicity in value if multiplicity < 0
    )
    produced = tuple(
        (identifier, multiplicity)
        for identifier, multiplicity in value if multiplicity > 0
    )
    return required, produced


def _side_class_counter(
    values: Iterable[TermWitness],
) -> tuple[tuple[str, int], ...]:
    return tuple(sorted(Counter(
        full_witness_class_id(row) for row in values
    ).items()))


def _witness_semantic(row: TermWitness) -> tuple[object, ...]:
    return (
        row.column, row.entries, row.factors, row.spatial_class,
        row.profile, row.flexible, row.term_sha256,
    )


def _occurrence_semantic(row: RelativeOccurrence) -> tuple[object, ...]:
    return (
        _witness_semantic(row.witness), tuple(row.owners), row.origin,
        row.operation_id, tuple(row.provenance_ids), row.instance_ordinal,
    )


def _register_witnesses(
    catalog: dict[str, TermWitness], values: Iterable[TermWitness],
) -> None:
    for row in values:
        existing = catalog.get(row.term_sha256)
        _require(
            existing is None or _witness_semantic(existing) == _witness_semantic(row),
            "one literal witness ID names two factor presentations",
        )
        catalog[row.term_sha256] = row


def _effect_tensor_zero(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> bool:
    return term_sum(tuple(required)) == term_sum(tuple(produced))


def _witness_sort_key(row: TermWitness) -> tuple[object, ...]:
    return row.term_key, full_witness_class_id(row), row.term_sha256


def _negated_entries(
    entries: tuple[tuple[int, int], ...],
) -> tuple[tuple[int, int], ...]:
    return tuple((index, -value) for index, value in entries)


def _literal_affine_side_pairs(
    pairs: Sequence[tuple[Sequence[TermWitness], Sequence[TermWitness]]],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    required: dict[str, list[TermWitness]] = defaultdict(list)
    produced: dict[str, list[TermWitness]] = defaultdict(list)
    for left, right in pairs:
        for witness in left:
            required[witness.term_sha256].append(witness)
        for witness in right:
            produced[witness.term_sha256].append(witness)
    exterior_required = []
    exterior_produced = []
    for identifier in sorted(set(required) | set(produced)):
        left = sorted(required.get(identifier, ()), key=_witness_sort_key)
        right = sorted(produced.get(identifier, ()), key=_witness_sort_key)
        cancel = min(len(left), len(right))
        exterior_required.extend(left[cancel:])
        exterior_produced.extend(right[cancel:])
    return (
        tuple(sorted(exterior_required, key=_witness_sort_key)),
        tuple(sorted(exterior_produced, key=_witness_sort_key)),
    )


def _literal_external_sides(
    operations: Sequence[object],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    pairs = tuple(
        (_terms(value, "required_terms"), _terms(value, "produced_terms"))
        for value in operations
    )
    _require(
        all(_effect_tensor_zero(left, right) for left, right in pairs),
        "literal exterior contains a non-exact operation",
    )
    left, right = _literal_affine_side_pairs(pairs)
    _require(_effect_tensor_zero(left, right),
             "literal cancellation changed the exact tensor")
    return left, right


@dataclass(frozen=True, slots=True)
class ServiceEffect:
    service_id: str
    operation_id: str
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    signed_effect: SignedCounter
    class_effect: SignedCounter
    exact_729: bool

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.service_id) and _valid_id(self.operation_id)
            and self.signed_effect
            == _signed_effect(self.required_terms, self.produced_terms)
            and self.class_effect
            == _class_effect(self.required_terms, self.produced_terms)
            and self.exact_729
            == _effect_tensor_zero(self.required_terms, self.produced_terms)
            and self.exact_729,
            "service effect lost its literal sides or exact equality",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "service_id": self.service_id,
            "operation_id": self.operation_id,
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "signed_effect": [list(row) for row in self.signed_effect],
            "class_effect": [list(row) for row in self.class_effect],
            "exact_729": self.exact_729,
        }


@dataclass(frozen=True, slots=True)
class ConsumerEffect:
    consumer_operation_id: str
    formal_witness_id: str
    formal_witness_class_id: str
    operation_ids: tuple[str, ...]
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    full_effect: SignedCounter
    relative_effect: SignedCounter
    full_class_effect: SignedCounter
    relative_class_effect: SignedCounter
    protected_input_witness_id: str
    protected_input_class_id: str
    protected_output_witness_ids: tuple[str, ...]
    protected_output_class_ids: tuple[str, ...]
    exact_through_port: bool
    strict_protected_port_charge: TaggedPortCounter
    fixed_formal_boundary: FixedFormalBoundary
    known_collapsed_k4_normal_form: bool

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.consumer_operation_id)
            and _valid_id(self.formal_witness_id)
            and _valid_id(self.formal_witness_class_id)
            and len(self.operation_ids) == 3
            and all(_valid_id(row) for row in self.operation_ids)
            and self.full_effect
            == _signed_effect(self.required_terms, self.produced_terms)
            and self.full_class_effect
            == _class_effect(self.required_terms, self.produced_terms)
            and self.relative_effect == _signed_effect(*_relative_sides(
                self.required_terms, self.produced_terms,
                self.formal_witness_id,
            ))
            and self.relative_class_effect == _class_effect(*_relative_sides(
                self.required_terms, self.produced_terms,
                self.formal_witness_id,
            ))
            and _valid_id(self.protected_input_witness_id)
            and _valid_id(self.protected_input_class_id)
            and self.protected_output_witness_ids
            == tuple(sorted(self.protected_output_witness_ids))
            and self.protected_output_class_ids
            == tuple(sorted(self.protected_output_class_ids))
            and self.exact_through_port
            == (self.protected_input_witness_id
                in self.protected_output_witness_ids)
            and self.strict_protected_port_charge
            == tuple(sorted((
                ("m_in", self.protected_input_witness_id, -1),
                *(("m_out", identifier, 1)
                  for identifier in self.protected_output_witness_ids),
            )))
            and _valid_id(self.fixed_formal_boundary[0])
            and self.fixed_formal_boundary
            == (
                self.fixed_formal_boundary[0],
                self.formal_witness_class_id, -1,
            ),
            "consumer affine effect is not its literal three-operation sum",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "consumer_operation_id": self.consumer_operation_id,
            "formal_witness_id": self.formal_witness_id,
            "formal_witness_class_id": self.formal_witness_class_id,
            "operation_ids": list(self.operation_ids),
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "full_effect": [list(row) for row in self.full_effect],
            "relative_effect": [list(row) for row in self.relative_effect],
            "full_class_effect": [list(row)
                                  for row in self.full_class_effect],
            "relative_class_effect": [list(row)
                                      for row in self.relative_class_effect],
            "protected_input_witness_id": self.protected_input_witness_id,
            "protected_input_class_id": self.protected_input_class_id,
            "protected_output_witness_ids": list(
                self.protected_output_witness_ids
            ),
            "protected_output_class_ids": list(
                self.protected_output_class_ids
            ),
            "exact_through_port": self.exact_through_port,
            "strict_protected_port_charge": [
                list(row) for row in self.strict_protected_port_charge
            ],
            "fixed_formal_boundary": list(self.fixed_formal_boundary),
            "known_collapsed_k4_normal_form": (
                self.known_collapsed_k4_normal_form
            ),
        }


@dataclass(frozen=True, slots=True, order=True)
class ReadyPlacement:
    root: RootKey
    seam: str
    ordinal: int
    atomic_variant_ids: tuple[str, ...] = ()

    def to_data(self) -> dict[str, object]:
        return {
            "root": self.root.to_data(), "seam": self.seam,
            "ordinal": self.ordinal,
            "atomic_variant_ids": list(self.atomic_variant_ids),
        }


@dataclass(frozen=True, slots=True)
class GlobalEffectRow:
    consumer_operation_id: str
    service_id: str
    full_combined_effect: SignedCounter
    relative_combined_effect: SignedCounter
    full_combined_class_effect: SignedCounter
    relative_combined_class_effect: SignedCounter
    strict_protected_port_charge: TaggedPortCounter
    exact_through_port: bool
    fixed_formal_boundary: FixedFormalBoundary
    harmless_gauge_full_zero: bool
    harmless_gauge_relative_zero: bool
    formal_port_delta: int
    root_relative_l1: int
    combined_relative_l1: int
    relative_effect_compatible: bool
    strict_full_complement: bool
    formal_port_relative_complement: bool
    ready_placements: tuple[ReadyPlacement, ...]

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.consumer_operation_id)
            and _valid_id(self.service_id)
            and type(self.formal_port_delta) is int
            and self.root_relative_l1 >= 0
            and self.combined_relative_l1 >= 0
            and self.harmless_gauge_full_zero
            == (not self.full_combined_class_effect)
            and self.harmless_gauge_relative_zero
            == (not self.relative_combined_class_effect)
            and self.strict_full_complement == (
                not self.full_combined_effect
                and not self.strict_protected_port_charge
                and not self.fixed_formal_boundary
            )
            and self.formal_port_relative_complement
            == (
                self.exact_through_port
                and not self.relative_combined_effect
            )
            and self.relative_effect_compatible
            == (
                self.formal_port_relative_complement
                or self.combined_relative_l1 < self.root_relative_l1
            )
            and self.ready_placements
            == tuple(sorted(set(self.ready_placements))),
            "global effect row conflates full, relative, or readiness data",
        )

    @property
    def ready_root_count(self) -> int:
        return len({row.root for row in self.ready_placements})

    @property
    def ready_placement_count(self) -> int:
        return len(self.ready_placements)

    def to_data(self) -> dict[str, object]:
        return {
            "consumer_operation_id": self.consumer_operation_id,
            "service_id": self.service_id,
            "full_combined_effect": [list(row)
                                     for row in self.full_combined_effect],
            "relative_combined_effect": [list(row)
                                         for row in self.relative_combined_effect],
            "full_combined_class_effect": [
                list(row) for row in self.full_combined_class_effect
            ],
            "relative_combined_class_effect": [
                list(row) for row in self.relative_combined_class_effect
            ],
            "strict_protected_port_charge": [
                list(row) for row in self.strict_protected_port_charge
            ],
            "exact_through_port": self.exact_through_port,
            "fixed_formal_boundary": list(self.fixed_formal_boundary),
            "harmless_gauge_full_zero": self.harmless_gauge_full_zero,
            "harmless_gauge_relative_zero": (
                self.harmless_gauge_relative_zero
            ),
            "formal_port_delta": self.formal_port_delta,
            "root_relative_l1": self.root_relative_l1,
            "combined_relative_l1": self.combined_relative_l1,
            "relative_effect_compatible": self.relative_effect_compatible,
            "strict_full_complement": self.strict_full_complement,
            "formal_port_relative_complement": (
                self.formal_port_relative_complement
            ),
            "ready_root_count": self.ready_root_count,
            "ready_placement_count": self.ready_placement_count,
            "ready_placements": [row.to_data() for row in self.ready_placements],
        }


@dataclass(frozen=True, slots=True)
class GlobalEffectCensus:
    services: tuple[ServiceEffect, ...]
    consumers: tuple[ConsumerEffect, ...]
    rows: tuple[GlobalEffectRow, ...]
    witness_catalog: tuple[TermWitness, ...] = field(compare=False, repr=False)

    def __post_init__(self) -> None:
        service_ids = tuple(row.service_id for row in self.services)
        consumer_ids = tuple(row.consumer_operation_id for row in self.consumers)
        _require(
            service_ids == tuple(sorted(set(service_ids)))
            and consumer_ids == tuple(sorted(set(consumer_ids)))
            and len(self.rows) == len(self.services) * len(self.consumers)
            and tuple((row.consumer_operation_id, row.service_id)
                      for row in self.rows)
            == tuple(sorted(set(
                (row.consumer_operation_id, row.service_id)
                for row in self.rows
            )))
            and len({row.term_sha256 for row in self.witness_catalog})
            == len(self.witness_catalog),
            "global effect census is not the complete consumer/service product",
        )

    @property
    def strict_complements(self) -> tuple[GlobalEffectRow, ...]:
        return tuple(row for row in self.rows if row.strict_full_complement)

    @property
    def relative_complements(self) -> tuple[GlobalEffectRow, ...]:
        return tuple(
            row for row in self.rows if row.formal_port_relative_complement
        )

    def to_data(self, *, include_rows: bool = True) -> dict[str, object]:
        consumer_ids = tuple(row.consumer_operation_id for row in self.consumers)
        strict_by_consumer: dict[str, list[str]] = {
            identifier: [] for identifier in consumer_ids
        }
        relative_by_consumer: dict[str, list[str]] = {
            identifier: [] for identifier in consumer_ids
        }
        absent_by_consumer: dict[str, list[str]] = {
            identifier: [] for identifier in consumer_ids
        }
        compatible_by_consumer: Counter[str] = Counter({
            identifier: 0 for identifier in consumer_ids
        })
        for row in self.rows:
            if row.strict_full_complement:
                strict_by_consumer[row.consumer_operation_id].append(
                    row.service_id
                )
            if row.formal_port_relative_complement:
                relative_by_consumer[row.consumer_operation_id].append(
                    row.service_id
                )
                if not row.ready_placements:
                    absent_by_consumer[row.consumer_operation_id].append(
                        row.service_id
                    )
            if row.relative_effect_compatible:
                compatible_by_consumer[row.consumer_operation_id] += 1
        result: dict[str, object] = {
            "schema": "plan25_global_effect_census_v1",
            "service_count": len(self.services),
            "consumer_count": len(self.consumers),
            "row_count": len(self.rows),
            "services": [row.to_data() for row in self.services],
            "consumers": [row.to_data() for row in self.consumers],
            "witness_catalog": [row.to_data() for row in self.witness_catalog],
            "strict_full_complement_service_ids_by_consumer": {
                key: sorted(values) for key, values
                in sorted(strict_by_consumer.items())
            },
            "formal_port_relative_complement_service_ids_by_consumer": {
                key: sorted(values) for key, values
                in sorted(relative_by_consumer.items())
            },
            "all_seam_absent_relative_complement_service_ids_by_consumer": {
                key: sorted(values) for key, values
                in sorted(absent_by_consumer.items())
            },
            "relative_effect_compatible_count_by_consumer": dict(sorted(
                compatible_by_consumer.items()
            )),
        }
        if include_rows:
            result["rows"] = [row.to_data() for row in self.rows]
        return result


def _service_rows(seams: SeamAtlas) -> tuple[object, ...]:
    shelf = seams.service_shelf
    rows = tuple(getattr(shelf, "services", ()))
    if not rows and isinstance(shelf, (tuple, list)):
        rows = tuple(shelf)
    result = tuple(sorted(rows, key=_service_id))
    _require(
        tuple(_service_id(row) for row in result) == seams.service_ids,
        "full service shelf differs from the seam-atlas partition",
    )
    return result


def _raw_operation_map(seams: SeamAtlas) -> dict[str, object]:
    result: dict[str, object] = dict(
        getattr(seams.alias_atlas, "operation_by_id", {})
    )
    interface = getattr(seams.alias_atlas, "source_interface", None)
    foundation = getattr(interface, "foundation", None)
    result.update(getattr(foundation, "operation_by_id", {}))
    for root in seams.roots:
        result[root.consumer.operation_id] = root.consumer
        result[root.chart.operation_id] = root.chart
        for state in root.states:
            for variant in state.atomic_variants:
                result[variant.variant_id] = variant
    if seams.roots:
        root = seams.roots[0]
        entrance_id = (
            root.source_snapshot.formal_obligation.entrance_operation_id
        )
        if entrance_id not in result:
            cut = seams.alias_atlas.exceptional_cut
            result[entrance_id] = _LiteralOperation(
                entrance_id,
                tuple(row.witness for row in tuple(cut.source_present)) + (
                    root.source_snapshot.formal_obligation.witness,
                ),
                tuple(cut.produced_terms),
            )
    return result


@dataclass(frozen=True, slots=True)
class _LiteralOperation:
    operation_id: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]


def _expansion_id(
    seams: SeamAtlas, root: RootSeams, operations: Mapping[str, object],
) -> str:
    identifier = getattr(seams.alias_atlas, "expansion_operation_id", None)
    if not _valid_id(identifier):
        interface = getattr(seams.alias_atlas, "source_interface", None)
        foundation = getattr(interface, "foundation", None)
        identifier = getattr(
            foundation, "direct_a_expansion_operation_id", None,
        )
    if not _valid_id(identifier):
        candidates = tuple(
            value for value in root.post_expansion_prefix.path_ids
            if value != root.source_snapshot.formal_obligation.entrance_operation_id
            and value in operations
        )
        _require(len(candidates) == 1,
                 "root has no unique literal A-expansion operation")
        identifier = candidates[0]
    _require(identifier in operations,
             "A-expansion identity is absent from the operation registry")
    return str(identifier)


def _consumer_operation_sum(
    seams: SeamAtlas, root: RootSeams,
) -> tuple[tuple[str, ...], tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    operations = _raw_operation_map(seams)
    entrance_id = root.source_snapshot.formal_obligation.entrance_operation_id
    entrance = operations.get(entrance_id)
    _require(entrance is not None,
             "formal entrance is absent after literal synthesis")
    expansion_id = _expansion_id(seams, root, operations)
    expansion = operations[expansion_id]
    trio = (entrance, expansion, root.consumer)
    required, produced = _literal_external_sides(trio)
    return tuple(_operation_id(row) for row in trio), required, produced


def _protected_source_witness(seams: SeamAtlas) -> TermWitness:
    protected = getattr(
        getattr(seams.alias_atlas, "protected_source_occurrence", None),
        "witness", None,
    )
    if type(protected) is TermWitness:
        return protected
    native_roots = tuple(
        row for row in seams.roots
        if row.root.consumer_operation_id == NATIVE_M_CONSUMER_OPERATION_ID
    )
    _require(native_roots, "seam atlas has no native protected-m root")
    root = native_roots[0]
    source_by_id = {
        row.witness.term_sha256: row.witness
        for row in root.source_snapshot.live_occurrences
    }
    matches = tuple(
        source_by_id[row.term_sha256]
        for row in _terms(root.consumer, "produced_terms")
        if row.term_sha256 in source_by_id
    )
    _require(len(matches) == 1,
             "native consumer does not identify one protected source witness")
    return matches[0]


def compile_global_effect_census(seams: SeamAtlas) -> GlobalEffectCensus:
    """Convolve every unique consumer with the complete directed shelf."""

    catalog: dict[str, TermWitness] = {}
    service_values = []
    for row in _service_rows(seams):
        required = tuple(sorted(
            _terms(row, "required_terms"), key=_witness_sort_key,
        ))
        produced = tuple(sorted(
            _terms(row, "produced_terms"), key=_witness_sort_key,
        ))
        service_values.append(ServiceEffect(
            _service_id(row), _operation_id(row), required, produced,
            _signed_effect(required, produced),
            _class_effect(required, produced),
            _effect_tensor_zero(required, produced),
        ))
    services = tuple(service_values)
    for row in services:
        _register_witnesses(catalog, (*row.required_terms, *row.produced_terms))

    roots_by_consumer: dict[str, list[RootSeams]] = defaultdict(list)
    for root in seams.roots:
        roots_by_consumer[root.root.consumer_operation_id].append(root)
    protected_input = _protected_source_witness(seams)
    protected_input_class = full_witness_class_id(protected_input)
    consumers = []
    for consumer_id, roots in sorted(roots_by_consumer.items()):
        reference = roots[0]
        operation_ids, required, produced = _consumer_operation_sum(
            seams, reference,
        )
        effect = _signed_effect(required, produced)
        formal_id = reference.source_snapshot.formal_obligation.witness.term_sha256
        formal_class_id = full_witness_class_id(
            reference.source_snapshot.formal_obligation.witness
        )
        semantic = (
            operation_ids, effect, formal_id, formal_class_id,
        )
        for root in roots[1:]:
            other_ids, other_required, other_produced = _consumer_operation_sum(
                seams, root,
            )
            _require(
                (other_ids, _signed_effect(other_required, other_produced),
                 root.source_snapshot.formal_obligation.witness.term_sha256,
                 full_witness_class_id(
                     root.source_snapshot.formal_obligation.witness
                 ))
                == semantic,
                "chart/mode changed one consumer's affine root effect",
            )
        _register_witnesses(catalog, (*required, *produced))
        port_outputs = tuple(sorted((
            row for row in _terms(reference.consumer, "produced_terms")
            if row.column == protected_input.column
        ), key=_witness_sort_key))
        output_ids = tuple(sorted(row.term_sha256 for row in port_outputs))
        output_classes = tuple(sorted(
            full_witness_class_id(row) for row in port_outputs
        ))
        port_charge: TaggedPortCounter = tuple(sorted((
            ("m_in", protected_input.term_sha256, -1),
            *(("m_out", identifier, 1) for identifier in output_ids),
        )))
        exact_through = protected_input.term_sha256 in output_ids
        relative_required, relative_produced = _relative_sides(
            required, produced, formal_id,
        )
        consumers.append(ConsumerEffect(
            consumer_id, formal_id, formal_class_id, operation_ids,
            required, produced, effect,
            _signed_effect(relative_required, relative_produced),
            _class_effect(required, produced),
            _class_effect(relative_required, relative_produced),
            protected_input.term_sha256, protected_input_class,
            output_ids, output_classes, exact_through, port_charge,
            (
                reference.source_snapshot.formal_obligation.cut_id,
                formal_class_id, -1,
            ),
            consumer_id == NATIVE_M_CONSUMER_OPERATION_ID,
        ))
    consumer_rows = tuple(consumers)

    readiness: dict[tuple[str, str], list[ReadyPlacement]] = defaultdict(list)
    for partition in seams.partitions:
        consumer_id = partition.root.consumer_operation_id
        for included in partition.included:
            for match in included.matches:
                readiness[(consumer_id, included.service_id)].append(
                    ReadyPlacement(
                        partition.root, match.seam.seam, match.seam.ordinal,
                        match.seam.atomic_variant_ids,
                    )
                )

    rows = []
    for consumer in consumer_rows:
        root_relative_l1 = _l1(consumer.relative_effect)
        root_operation = _LiteralOperation(
            consumer.consumer_operation_id,
            consumer.required_terms, consumer.produced_terms,
        )
        projected_required, projected_produced = _relative_sides(
            consumer.required_terms, consumer.produced_terms,
            consumer.formal_witness_id,
        )
        projected_root_operation = _LiteralOperation(
            consumer.consumer_operation_id,
            projected_required, projected_produced,
        )
        for service in services:
            service_operation = _LiteralOperation(
                service.operation_id,
                service.required_terms, service.produced_terms,
            )
            combined_required, combined_produced = _literal_external_sides((
                root_operation, service_operation,
            ))
            combined = _signed_effect(combined_required, combined_produced)
            combined_class = _class_effect(
                combined_required, combined_produced,
            )
            # Project the one fixed formal-hole representative before the
            # service convolution.  This cannot accidentally cancel a
            # service occurrence of the same witness, and it never quotients
            # an entire harmless-gauge class.
            relative_required, relative_produced = _literal_affine_side_pairs((
                (projected_root_operation.required_terms,
                 projected_root_operation.produced_terms),
                (service_operation.required_terms,
                 service_operation.produced_terms),
            ))
            relative = _signed_effect(relative_required, relative_produced)
            relative_class = _class_effect(
                relative_required, relative_produced,
            )
            formal_delta = dict(combined_class).get(
                consumer.formal_witness_class_id, 0,
            )
            combined_l1 = _l1(relative)
            relative_complement = (
                consumer.exact_through_port and not relative
            )
            _register_witnesses(
                catalog, (*combined_required, *combined_produced,
                          *relative_required, *relative_produced),
            )
            rows.append(GlobalEffectRow(
                consumer.consumer_operation_id, service.service_id,
                combined, relative, combined_class, relative_class,
                consumer.strict_protected_port_charge,
                consumer.exact_through_port,
                consumer.fixed_formal_boundary,
                not combined_class, not relative_class,
                formal_delta, root_relative_l1,
                combined_l1,
                relative_complement or combined_l1 < root_relative_l1,
                not combined and not consumer.strict_protected_port_charge
                and not consumer.fixed_formal_boundary,
                relative_complement,
                tuple(sorted(set(readiness.get((
                    consumer.consumer_operation_id, service.service_id,
                ), ())))),
            ))
    return GlobalEffectCensus(
        services, consumer_rows,
        tuple(sorted(rows, key=lambda row: (
            row.consumer_operation_id, row.service_id,
        ))),
        tuple(sorted(catalog.values(), key=lambda row: row.term_sha256)),
    )


def _attempt_key_data(key: AttemptKey) -> dict[str, object]:
    return {
        "root": key.root.to_data(), "service_id": key.service_id,
        "presentation_kind": key.presentation_kind, "seam": key.seam,
        "atomic_variant_id": key.atomic_variant_id,
        "realization_ordinal": key.realization_ordinal,
    }


def _attempt_sort_key(key: AttemptKey) -> tuple[object, ...]:
    return (
        key.root.consumer_operation_id, key.root.chart_operation_id,
        key.root.mode, "" if key.service_id is None else key.service_id,
        key.presentation_kind, key.seam,
        "" if key.atomic_variant_id is None else key.atomic_variant_id,
        key.realization_ordinal,
    )


def _factor_signs(
    source: TermWitness, target: TermWitness,
) -> tuple[int, int, int]:
    signs = []
    for left, right in zip(source.factors, target.factors, strict=True):
        sign = next((
            1 if left_value == right_value else -1
            for left_value, right_value in zip(left, right, strict=True)
            if left_value or right_value
        ), 1)
        _require(
            tuple(sign * value for value in left) == right,
            "actual input is not a factor-sign gauge of its declared side",
        )
        signs.append(sign)
    result = tuple(signs)
    _require(
        len(result) == 3 and result[0] * result[1] * result[2] == 1,
        "input gauge changes the rank-one tensor",
    )
    return result  # type: ignore[return-value]


def _provenance(operation_id: str, value: object = None) -> tuple[str, ...]:
    values = {operation_id}
    for name in (
        "provenance_ids", "derivation_ids", "zero_step_ids",
        "source_adaptation_ids",
    ):
        values.update(tuple(getattr(value, name, ())))
    return tuple(sorted(row for row in values if _valid_id(row)))


@dataclass(frozen=True, slots=True)
class AppliedInputBinding:
    declared_witness: TermWitness = field(compare=False, repr=False)
    actual_occurrence: RelativeOccurrence = field(compare=False, repr=False)
    factor_signs: tuple[int, int, int]

    @property
    def occurrence_id(self) -> str:
        return self.actual_occurrence.occurrence_id

    @property
    def actual_witness(self) -> TermWitness:
        return self.actual_occurrence.witness

    def __post_init__(self) -> None:
        _require(
            type(self.actual_occurrence) is RelativeOccurrence
            and full_witness_class_id(self.declared_witness)
            == full_witness_class_id(self.actual_witness)
            and self.factor_signs
            == _factor_signs(self.actual_witness, self.declared_witness),
            "committed input binding lost its actual gauge representative",
        )

    @property
    def gauge_adapted(self) -> bool:
        return self.actual_witness != self.declared_witness

    @property
    def semantic_key(self) -> tuple[object, ...]:
        return (
            self.occurrence_id,
            _witness_semantic(self.declared_witness),
            _witness_semantic(self.actual_witness), self.factor_signs,
        )

    @property
    def normalized_semantic_key(self) -> tuple[object, ...]:
        return (
            _witness_semantic(self.declared_witness),
            _witness_semantic(self.actual_witness), self.factor_signs,
            tuple(self.actual_occurrence.owners),
            self.actual_occurrence.origin,
            self.actual_occurrence.operation_id,
            tuple(self.actual_occurrence.provenance_ids),
            self.actual_occurrence.instance_ordinal,
        )

    def to_data(self) -> dict[str, object]:
        return {
            "occurrence_id": self.occurrence_id,
            "declared_witness": self.declared_witness.to_data(),
            "actual_witness": self.actual_witness.to_data(),
            "actual_occurrence": self.actual_occurrence.to_data(),
            "factor_signs": list(self.factor_signs),
            "gauge_adapted": self.gauge_adapted,
        }


@dataclass(frozen=True, slots=True)
class CommittedOperation:
    execution_id: str
    operation_id: str
    role: str
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    input_bindings: tuple[AppliedInputBinding, ...]
    unbound_formal_required_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    produced_occurrences: tuple[RelativeOccurrence, ...] = field(
        compare=False, repr=False,
    )
    consumed_occurrence_ids: tuple[str, ...]
    produced_occurrence_ids: tuple[str, ...]
    canceled_occurrence_pairs: tuple[tuple[str, str], ...]
    canceled_occurrence_bindings: tuple[
        tuple[RelativeOccurrence, RelativeOccurrence], ...
    ] = field(compare=False, repr=False)
    causal_occurrence_edges: tuple[tuple[str, str], ...]
    exact_729: bool

    def __post_init__(self) -> None:
        bound_ids = tuple(row.occurrence_id for row in self.input_bindings)
        _require(
            _valid_id(self.execution_id) and _valid_id(self.operation_id)
            and tuple(sorted(bound_ids))
            == tuple(sorted(self.consumed_occurrence_ids))
            and len(bound_ids) == len(set(bound_ids))
            and len(self.input_bindings)
            + len(self.unbound_formal_required_terms)
            == len(self.required_terms)
            and tuple(sorted(
                row.occurrence_id for row in self.produced_occurrences
            )) == tuple(sorted(self.produced_occurrence_ids))
            and tuple(sorted(
                tuple(sorted((left.occurrence_id, right.occurrence_id)))
                for left, right in self.canceled_occurrence_bindings
            )) == tuple(sorted(self.canceled_occurrence_pairs))
            and self.exact_729
            == _effect_tensor_zero(self.required_terms, self.produced_terms),
            "committed operation lost an executed input or literal equation",
        )

    @property
    def semantic_key(self) -> tuple[object, ...]:
        return (
            self.execution_id, self.operation_id, self.role,
            tuple(_witness_semantic(row) for row in self.required_terms),
            tuple(_witness_semantic(row) for row in self.produced_terms),
            tuple(row.semantic_key for row in self.input_bindings),
            tuple(_witness_semantic(row)
                  for row in self.unbound_formal_required_terms),
            tuple(_occurrence_semantic(row)
                  for row in self.produced_occurrences),
            self.consumed_occurrence_ids, self.produced_occurrence_ids,
            self.canceled_occurrence_pairs, self.causal_occurrence_edges,
        )

    @property
    def normalized_semantic_key(self) -> tuple[object, ...]:
        binding_by_id = {
            row.occurrence_id: row.normalized_semantic_key
            for row in self.input_bindings
        }
        neighborhoods: dict[str, list[tuple[object, ...]]] = defaultdict(list)
        for left, right in self.causal_occurrence_edges:
            if left in binding_by_id:
                neighborhoods[right].append(binding_by_id[left])
        component_signature = tuple(sorted((
            tuple(sorted(values, key=repr))
            for values in neighborhoods.values()
        ), key=repr))
        consumed_set = set(self.consumed_occurrence_ids)
        produced_set = set(self.produced_occurrence_ids)
        cancellation_signature = tuple(sorted((
            tuple(sorted((
                _occurrence_semantic(left),
                _occurrence_semantic(right),
            ), key=repr))
            for left, right in self.canceled_occurrence_bindings
        ), key=repr))
        output_signature = []
        for output in self.produced_occurrences:
            causal_inputs = tuple(sorted((
                binding_by_id[left]
                for left, right in self.causal_occurrence_edges
                if right == output.occurrence_id and left in binding_by_id
            ), key=repr))
            cancellation_partners = tuple(sorted((
                _occurrence_semantic(
                    right if left.occurrence_id == output.occurrence_id
                    else left
                )
                for left, right in self.canceled_occurrence_bindings
                if output.occurrence_id
                in {left.occurrence_id, right.occurrence_id}
            ), key=repr))
            output_signature.append((
                _occurrence_semantic(output), causal_inputs,
                cancellation_partners,
            ))
        return (
            self.execution_id, self.operation_id, self.role,
            tuple(_witness_semantic(row) for row in self.required_terms),
            tuple(_witness_semantic(row) for row in self.produced_terms),
            tuple(sorted((row.normalized_semantic_key
                          for row in self.input_bindings), key=repr)),
            tuple(_witness_semantic(row)
                  for row in self.unbound_formal_required_terms),
            len(self.consumed_occurrence_ids),
            len(self.produced_occurrence_ids),
            cancellation_signature, component_signature,
            tuple(sorted(output_signature, key=repr)),
        )

    def to_data(self) -> dict[str, object]:
        return {
            "execution_id": self.execution_id,
            "operation_id": self.operation_id, "role": self.role,
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "input_bindings": [row.to_data() for row in self.input_bindings],
            "unbound_formal_required_terms": [
                row.to_data() for row in self.unbound_formal_required_terms
            ],
            "produced_occurrences": [
                row.to_data() for row in self.produced_occurrences
            ],
            "consumed_occurrence_ids": list(self.consumed_occurrence_ids),
            "produced_occurrence_ids": list(self.produced_occurrence_ids),
            "canceled_occurrence_pairs": [
                list(row) for row in self.canceled_occurrence_pairs
            ],
            "canceled_occurrence_bindings": [[
                left.to_data(), right.to_data()
            ] for left, right in self.canceled_occurrence_bindings],
            "causal_occurrence_edges": [
                list(row) for row in self.causal_occurrence_edges
            ],
            "exact_729": self.exact_729,
        }


CheckpointOwnerCounter = tuple[tuple[str, tuple[str, ...], int], ...]


def _checkpoint_owner_counter(state: object) -> CheckpointOwnerCounter:
    values: Counter[tuple[str, tuple[str, ...]]] = Counter(
        (row.witness.term_sha256, tuple(row.owners))
        for row in tuple(getattr(state, "live_occurrences"))
    )
    return tuple(sorted(
        (identifier, owners, multiplicity)
        for (identifier, owners), multiplicity in values.items()
    ))


@dataclass(frozen=True, slots=True)
class MacroPresentation:
    ordinal: int
    preimage_keys: tuple[AttemptKey, ...]
    source_arm_id: str
    consumer_operation_id: str
    chart_operation_id: str
    operations: tuple[CommittedOperation, ...]
    raw_external_required_counter: ExteriorCounter
    raw_external_produced_counter: ExteriorCounter
    external_required_counter: ExteriorCounter
    external_produced_counter: ExteriorCounter
    external_required_class_counter: ExteriorCounter
    external_produced_class_counter: ExteriorCounter
    protected_port_state: tuple[object, ...]
    protected_witness_id: str
    protected_witness_class_id: str
    formal_port_delta: int
    checkpoint_owner_counter: CheckpointOwnerCounter
    checkpoint_boundary_entries: tuple[tuple[int, int], ...]
    checkpoint_goal_pairs: tuple[tuple[int, int], ...]
    checkpoint_remaining_resource_ids: tuple[str, ...]
    checkpoint_used_resource_ids: tuple[str, ...]
    remaining_suffix_operation_ids: tuple[str, ...]
    alias_classes: tuple[str, ...]
    exact_729: bool

    def __post_init__(self) -> None:
        raw = _split_exterior(_add_effects(*(
            _signed_effect(row.required_terms, row.produced_terms)
            for row in self.operations
        )))
        causal_terms = _causal_external_sides(self.operations)
        causal = _split_exterior(_signed_effect(*causal_terms))
        _require(
            self.preimage_keys == tuple(sorted(set(self.preimage_keys)))
            and _valid_id(self.source_arm_id)
            and _valid_id(self.consumer_operation_id)
            and _valid_id(self.chart_operation_id)
            and bool(self.operations)
            and raw == (
                self.raw_external_required_counter,
                self.raw_external_produced_counter,
            )
            and causal == (
                self.external_required_counter,
                self.external_produced_counter,
            )
            and self.external_required_class_counter
            == _side_class_counter(causal_terms[0])
            and self.external_produced_class_counter
            == _side_class_counter(causal_terms[1])
            and len(self.protected_port_state) == 4
            and all(_valid_id(row)
                    for row in self.protected_port_state[:3])
            and self.protected_port_state[3] is True
            and _valid_id(self.protected_witness_id)
            and _valid_id(self.protected_witness_class_id)
            and self.alias_classes
            == tuple(sorted(set(self.alias_classes)))
            and self.exact_729
            == _effect_tensor_zero(*causal_terms),
            "macro presentation lost its literal trace or reduced exterior",
        )

    @property
    def protected_port_orientation(self) -> tuple[object, ...]:
        # Occurrence IDs and the restoring operation remain in the literal
        # record, but are provenance rather than the algebraic port type.
        return (
            "m_in", "m_out", self.protected_witness_id,
            self.protected_witness_class_id,
            "forward_exact_full_witness_lineage",
        )

    @property
    def algebraic_group_key(self) -> tuple[object, ...]:
        return (
            self.source_arm_id, self.consumer_operation_id,
            self.chart_operation_id, self.external_required_counter,
            self.external_produced_counter, self.protected_port_orientation,
            self.formal_port_delta,
        )

    @property
    def decorated_interface_key(self) -> tuple[object, ...]:
        return (
            self.checkpoint_owner_counter,
            self.checkpoint_boundary_entries, self.checkpoint_goal_pairs,
            self.checkpoint_remaining_resource_ids,
            self.checkpoint_used_resource_ids,
            self.remaining_suffix_operation_ids,
        )

    @property
    def semantic_key(self) -> tuple[object, ...]:
        return (
            self.source_arm_id,
            self.consumer_operation_id, self.chart_operation_id,
            tuple(row.normalized_semantic_key for row in self.operations),
            self.raw_external_required_counter,
            self.raw_external_produced_counter,
            self.external_required_counter, self.external_produced_counter,
            self.external_required_class_counter,
            self.external_produced_class_counter,
            self.protected_port_orientation, self.formal_port_delta,
            self.decorated_interface_key, self.exact_729,
        )

    def to_data(self) -> dict[str, object]:
        return {
            "ordinal": self.ordinal,
            "preimage_keys": [_attempt_key_data(row)
                              for row in self.preimage_keys],
            "source_arm_id": self.source_arm_id,
            "consumer_operation_id": self.consumer_operation_id,
            "chart_operation_id": self.chart_operation_id,
            "operations": [row.to_data() for row in self.operations],
            "raw_external_required_counter": [
                list(row) for row in self.raw_external_required_counter
            ],
            "raw_external_produced_counter": [
                list(row) for row in self.raw_external_produced_counter
            ],
            "external_required_counter": [list(row)
                                           for row in self.external_required_counter],
            "external_produced_counter": [list(row)
                                           for row in self.external_produced_counter],
            "external_required_class_counter": [
                list(row) for row in self.external_required_class_counter
            ],
            "external_produced_class_counter": [
                list(row) for row in self.external_produced_class_counter
            ],
            "protected_port_state": list(self.protected_port_state),
            "protected_witness_id": self.protected_witness_id,
            "protected_witness_class_id": self.protected_witness_class_id,
            "protected_port_orientation": list(
                self.protected_port_orientation
            ),
            "formal_port_delta": self.formal_port_delta,
            "checkpoint_owner_counter": [
                [identifier, list(owners), multiplicity]
                for identifier, owners, multiplicity
                in self.checkpoint_owner_counter
            ],
            "checkpoint_boundary_entries": [
                list(row) for row in self.checkpoint_boundary_entries
            ],
            "checkpoint_goal_pairs": [
                list(row) for row in self.checkpoint_goal_pairs
            ],
            "checkpoint_remaining_resource_ids": list(
                self.checkpoint_remaining_resource_ids
            ),
            "checkpoint_used_resource_ids": list(
                self.checkpoint_used_resource_ids
            ),
            "remaining_suffix_operation_ids": list(
                self.remaining_suffix_operation_ids
            ),
            "alias_classes": list(self.alias_classes),
            "exact_729": self.exact_729,
        }


@dataclass(frozen=True, slots=True)
class AmbiguityDifference:
    left_presentation_ordinal: int
    right_presentation_ordinal: int
    external_required_counter: ExteriorCounter
    external_produced_counter: ExteriorCounter
    left_operations: tuple[CommittedOperation, ...] = field(
        compare=False, repr=False,
    )
    right_operations: tuple[CommittedOperation, ...] = field(
        compare=False, repr=False,
    )
    left_residual_operations: tuple[CommittedOperation, ...] = field(
        compare=False, repr=False,
    )
    right_residual_operations: tuple[CommittedOperation, ...] = field(
        compare=False, repr=False,
    )
    coefficient_difference: tuple[tuple[int, int], ...]
    decorated_interfaces_equal: bool
    classification_basis: str
    classification: str

    def __post_init__(self) -> None:
        residual = _cancel_common_operation_context(
            self.left_operations, self.right_operations,
        )
        valid_classification = {
            "registered_signed_relation": "known_relation_or_signed_inverse",
            "raw_k4_cell": "known_k4_whiskering_or_absorption",
            "common_context_reordering": "same_tensor_new_typed_presentation",
            "decorated_interface_equal": "same_tensor_new_typed_presentation",
            "unregistered_residual": "new_external_normal_form_candidate",
        }
        _require(
            self.left_presentation_ordinal < self.right_presentation_ordinal
            and not self.coefficient_difference
            and residual == (
                self.left_residual_operations,
                self.right_residual_operations,
            )
            and self.classification_basis in valid_classification
            and self.classification
            == valid_classification[self.classification_basis]
            and (
                self.classification_basis != "common_context_reordering"
                or (not self.left_residual_operations
                    and not self.right_residual_operations)
            )
            and (
                self.classification_basis != "decorated_interface_equal"
                or (
                    self.decorated_interfaces_equal
                    and bool(self.left_residual_operations
                             or self.right_residual_operations)
                )
            ),
            "ambiguity difference is nonzero or unclassified",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "left_presentation_ordinal": self.left_presentation_ordinal,
            "right_presentation_ordinal": self.right_presentation_ordinal,
            "external_required_counter": [list(row)
                                           for row in self.external_required_counter],
            "external_produced_counter": [list(row)
                                           for row in self.external_produced_counter],
            # Literal sides are repeated here intentionally: an ambiguity is
            # replayable without chasing presentation IDs.
            "left_operations": [row.to_data() for row in self.left_operations],
            "right_operations": [row.to_data() for row in self.right_operations],
            "left_residual_operations": [
                row.to_data() for row in self.left_residual_operations
            ],
            "right_residual_operations": [
                row.to_data() for row in self.right_residual_operations
            ],
            "coefficient_difference": [list(row)
                                       for row in self.coefficient_difference],
            "decorated_interfaces_equal": self.decorated_interfaces_equal,
            "classification_basis": self.classification_basis,
            "classification": self.classification,
        }


@dataclass(frozen=True, slots=True)
class K4PairedControl:
    attempt_key: AttemptKey
    expanded_operation_ids: tuple[str, ...]
    collapsed_operation_id: str
    service_id: str | None
    service_operation_id: str | None
    service_required_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    service_produced_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    expanded_required_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    expanded_produced_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    collapsed_required_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    collapsed_produced_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    literal_exterior_equal: bool
    harmless_gauge_exterior_equal: bool
    required_boundary_difference: tuple[tuple[int, int], ...]
    produced_boundary_difference: tuple[tuple[int, int], ...]
    coefficient_difference: tuple[tuple[int, int], ...]
    expanded_trace: AttemptTrace | None = field(compare=False, repr=False)
    collapsed_outcome: PairedCollapsedOutcome = field(
        compare=False, repr=False,
    )
    expanded_failure_class: str | None
    collapsed_failure_class: str | None
    collapsed_original_m_untouched: bool
    collapsed_coordinate_success: bool
    classification: str

    def __post_init__(self) -> None:
        pair = self.collapsed_outcome
        _require(
            len(self.expanded_operation_ids) == 3
            and all(_valid_id(row) for row in self.expanded_operation_ids)
            and self.collapsed_operation_id
            == SIGNED_K4_RIGHT_FACE_OPERATION_ID
            and ((self.service_id is None)
                 == (self.service_operation_id is None))
            and (self.service_id is None or _valid_id(self.service_id))
            and (self.service_operation_id is None
                 or _valid_id(self.service_operation_id))
            and ((self.service_id is None)
                 == (not self.service_required_terms
                     and not self.service_produced_terms))
            and self.literal_exterior_equal == (
                _signed_effect(
                    self.expanded_required_terms,
                    self.collapsed_required_terms,
                ) == ()
                and _signed_effect(
                    self.expanded_produced_terms,
                    self.collapsed_produced_terms,
                ) == ()
            )
            and self.harmless_gauge_exterior_equal
            == (
                _side_class_counter(self.expanded_required_terms)
                == _side_class_counter(self.collapsed_required_terms)
                and _side_class_counter(self.expanded_produced_terms)
                == _side_class_counter(self.collapsed_produced_terms)
            )
            and self.harmless_gauge_exterior_equal
            and not self.required_boundary_difference
            and not self.produced_boundary_difference
            and not self.coefficient_difference
            and pair.root == self.attempt_key.root
            and pair.service_id == self.service_id
            and pair.service_id == self.attempt_key.service_id
            and pair.original_seam == self.attempt_key.seam
            and pair.failure_class == self.collapsed_failure_class
            and pair.original_protected_m_untouched
            == self.collapsed_original_m_untouched
            and pair.coordinate_success == self.collapsed_coordinate_success
            and pair.exact_729_replay
            and pair.comparison_charges_second_service is False
            and pair.classification == "known_k4_collapsed"
            and self.classification == "known_k4_whiskering_or_absorption",
            "paired K4 control is not its literal zero-difference replay",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "attempt_key": _attempt_key_data(self.attempt_key),
            "expanded_operation_ids": list(self.expanded_operation_ids),
            "collapsed_operation_id": self.collapsed_operation_id,
            "service_id": self.service_id,
            "service_operation_id": self.service_operation_id,
            "service_required_terms": [
                row.to_data() for row in self.service_required_terms
            ],
            "service_produced_terms": [
                row.to_data() for row in self.service_produced_terms
            ],
            "expanded_required_terms": [row.to_data()
                                        for row in self.expanded_required_terms],
            "expanded_produced_terms": [row.to_data()
                                        for row in self.expanded_produced_terms],
            "collapsed_required_terms": [row.to_data()
                                         for row in self.collapsed_required_terms],
            "collapsed_produced_terms": [row.to_data()
                                         for row in self.collapsed_produced_terms],
            "literal_exterior_equal": self.literal_exterior_equal,
            "harmless_gauge_exterior_equal": (
                self.harmless_gauge_exterior_equal
            ),
            "required_boundary_difference": [
                list(row) for row in self.required_boundary_difference
            ],
            "produced_boundary_difference": [
                list(row) for row in self.produced_boundary_difference
            ],
            "coefficient_difference": [list(row)
                                       for row in self.coefficient_difference],
            "expanded_trace": (
                None if self.expanded_trace is None
                else self.expanded_trace.to_data()
            ),
            "collapsed_outcome": self.collapsed_outcome.to_data(),
            "expanded_failure_class": self.expanded_failure_class,
            "collapsed_failure_class": self.collapsed_failure_class,
            "collapsed_original_m_untouched": (
                self.collapsed_original_m_untouched
            ),
            "collapsed_coordinate_success": self.collapsed_coordinate_success,
            "classification": self.classification,
        }


@dataclass(frozen=True, slots=True)
class MacroAtlas:
    eligible_outcome_count: int
    presentations: tuple[MacroPresentation, ...]
    ambiguities: tuple[AmbiguityDifference, ...]
    paired_k4_controls: tuple[K4PairedControl, ...]

    def __post_init__(self) -> None:
        _require(
            self.eligible_outcome_count
            == sum(len(row.preimage_keys) for row in self.presentations)
            and tuple(row.ordinal for row in self.presentations)
            == tuple(range(len(self.presentations)))
            and len({row.semantic_key for row in self.presentations})
            == len(self.presentations)
            and all(not row.coefficient_difference for row in self.ambiguities)
            and len({row.attempt_key for row in self.paired_k4_controls})
            == len(self.paired_k4_controls),
            "macro atlas lost eligibility, deduplication, or K4 controls",
        )

    def to_data(self) -> dict[str, object]:
        classifications = Counter(row.classification for row in self.ambiguities)
        return {
            "schema": "plan25_committed_macro_atlas_v1",
            "eligibility": (
                "expanded outcomes with exact witness restoration, directed "
                "exceptional lineage, a literal trace, and a checkpoint"
            ),
            "eligible_outcome_count": self.eligible_outcome_count,
            "deduplicated_presentation_count": len(self.presentations),
            "ambiguity_difference_count": len(self.ambiguities),
            "ambiguity_classification_histogram": dict(sorted(
                classifications.items()
            )),
            "paired_k4_control_count": len(self.paired_k4_controls),
            "presentations": [row.to_data() for row in self.presentations],
            "ambiguity_differences": [row.to_data()
                                      for row in self.ambiguities],
            "paired_k4_controls": [row.to_data()
                                   for row in self.paired_k4_controls],
        }


def _expanded_outcomes(attempts: AttemptAtlas) -> tuple[AttemptOutcome, ...]:
    return tuple(
        row
        for identity in attempts.identity_outcomes
        for row in identity.realizations
    ) + tuple(
        row for group in attempts.service_groups for row in group.outcomes
    )


def _variant_operation(variant: object) -> tuple[
    str, tuple[TermWitness, ...], tuple[TermWitness, ...]
]:
    identifier = str(getattr(variant, "variant_id"))
    return (
        identifier,
        tuple(getattr(variant, "external_required_terms")),
        tuple(getattr(variant, "external_produced_terms")),
    )


def _occurrence_sort_key(row: RelativeOccurrence) -> tuple[object, ...]:
    return (
        row.witness.term_key, full_witness_class_id(row.witness),
        row.instance_ordinal, row.occurrence_id,
    )


def _next_occurrence_ordinal(
    values: Sequence[RelativeOccurrence], witness: TermWitness,
) -> int:
    witness_class = full_witness_class_id(witness)
    ordinals = tuple(
        row.instance_ordinal for row in values
        if full_witness_class_id(row.witness) == witness_class
    )
    return 0 if not ordinals else max(ordinals) + 1


def _event_equation(
    event: TransitionEvent, *, operations: Mapping[str, object],
    services: Mapping[str, object], variants: Mapping[str, object],
) -> tuple[object, str, tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    execution_id = event.operation_id
    if execution_id in services:
        value = services[execution_id]
        operation_id = _operation_id(value)
        required = _terms(value, "required_terms")
        produced = _terms(value, "produced_terms")
    elif execution_id in variants:
        value = variants[execution_id]
        operation_id, required, produced = _variant_operation(value)
    else:
        _require(execution_id in operations,
                 "committed trace names no raw operation")
        value = operations[execution_id]
        operation_id = _operation_id(value)
        required = _terms(value, "required_terms")
        produced = _terms(value, "produced_terms")
    return (
        value, operation_id,
        tuple(sorted(required, key=_witness_sort_key)),
        tuple(sorted(produced, key=_witness_sort_key)),
    )


def _deterministic_input_bindings(
    event: TransitionEvent, required: Sequence[TermWitness], *,
    working: Sequence[RelativeOccurrence], formal_class_id: str,
) -> tuple[tuple[AppliedInputBinding, ...], tuple[TermWitness, ...]]:
    pending = list(sorted(working, key=_occurrence_sort_key))
    bindings = []
    unbound = []
    for declared in sorted(required, key=_witness_sort_key):
        index = next((
            ordinal for ordinal, actual in enumerate(pending)
            if actual.witness == declared
        ), None)
        if index is None:
            declared_class = full_witness_class_id(declared)
            index = next((
                ordinal for ordinal, actual in enumerate(pending)
                if full_witness_class_id(actual.witness) == declared_class
            ), None)
        if index is None:
            unbound.append(declared)
            continue
        actual = pending.pop(index)
        bindings.append(AppliedInputBinding(
            declared, actual, _factor_signs(actual.witness, declared),
        ))
    _require(
        tuple(sorted(row.occurrence_id for row in bindings))
        == tuple(sorted(event.consumed_occurrence_ids))
        and all(full_witness_class_id(row) == formal_class_id
                for row in unbound)
        and (not unbound or event.role == "formal_A_entrance"),
        "deterministic input selection differs from the committed event",
    )
    return (
        tuple(sorted(bindings, key=lambda row: row.occurrence_id)),
        tuple(sorted(unbound, key=_witness_sort_key)),
    )


def _ordinary_output_metadata(
    event: TransitionEvent, value: object,
    bindings: Sequence[AppliedInputBinding], witness: TermWitness, *,
    formal_owner_id: str, formal_provenance_ids: Sequence[str],
    formal_a_plus_witness: TermWitness | None,
) -> tuple[tuple[str, ...], str, tuple[str, ...]]:
    owners = {
        owner for binding in bindings
        for owner in binding.actual_occurrence.owners
    }
    provenance = set(_provenance(event.operation_id, value))
    if event.role == "formal_A_entrance":
        owners.add(formal_owner_id)
        provenance.update(formal_provenance_ids)
        origin = (
            "formal_arm"
            if formal_a_plus_witness is None or witness == formal_a_plus_witness
            else "arm_cooutput"
        )
    else:
        origin = {
            "direct_A_expansion": "A_expansion",
            "inherited_service": "inherited_service",
            "R1_consumer": "R1_consumer",
            "X_chart": "X_chart",
        }.get(event.role, event.role)
    _require(bool(owners), "committed output has no deterministic owners")
    return tuple(sorted(owners)), origin, tuple(sorted(provenance))


def _deterministic_outputs(
    event: TransitionEvent, value: object, produced: Sequence[TermWitness], *,
    bindings: Sequence[AppliedInputBinding],
    remaining: Sequence[RelativeOccurrence], formal_owner_id: str,
    formal_provenance_ids: Sequence[str],
    formal_a_plus_witness: TermWitness | None,
) -> tuple[RelativeOccurrence, ...]:
    working = list(remaining)
    output = []
    if event.role == "atomic_R1_X":
        endpoint_by_id = {
            endpoint.endpoint_id: endpoint
            for endpoint in tuple(getattr(value, "endpoints"))
        }
        pending_bindings = list(bindings)
        input_by_endpoint = {}
        for endpoint_id in tuple(
            getattr(value, "external_required_endpoint_ids")
        ):
            wanted = endpoint_by_id[endpoint_id].witness
            index = next((
                ordinal for ordinal, binding
                in enumerate(pending_bindings)
                if binding.declared_witness == wanted
            ), None)
            _require(index is not None,
                     "atomic endpoint lost its deterministic input")
            input_by_endpoint[endpoint_id] = pending_bindings.pop(index)
        _require(not pending_bindings,
                 "atomic endpoint retained an unbound input")
        output_owners = {}
        for component in tuple(getattr(value, "owner_components")):
            input_ids = tuple(
                endpoint_id for endpoint_id, _owners
                in component.input_owner_bindings
            )
            owners = tuple(sorted({
                owner for endpoint_id in input_ids
                for owner in input_by_endpoint[
                    endpoint_id
                ].actual_occurrence.owners
            }))
            for endpoint_id, _owners in component.output_owner_bindings:
                output_owners[endpoint_id] = owners
        provenance = tuple(sorted({
            value.variant_id, value.pair_id,
            *(endpoint.operation_id for endpoint in value.endpoints),
        }))
        output_rows = tuple(
            (
                endpoint_by_id[endpoint_id].witness,
                output_owners[endpoint_id], "atomic_R1_X", provenance,
            )
            for endpoint_id in value.external_produced_endpoint_ids
        )
    else:
        output_rows = tuple(
            (
                witness,
                *_ordinary_output_metadata(
                    event, value, bindings, witness,
                    formal_owner_id=formal_owner_id,
                    formal_provenance_ids=formal_provenance_ids,
                    formal_a_plus_witness=formal_a_plus_witness,
                ),
            )
            for witness in sorted(produced, key=_witness_sort_key)
        )
    for witness, owners, origin, provenance in output_rows:
        occurrence = RelativeOccurrence.create(
            instance_ordinal=_next_occurrence_ordinal(working, witness),
            witness=witness, owners=owners, origin=origin,
            operation_id=event.operation_id, provenance_ids=provenance,
        )
        output.append(occurrence)
        working.append(occurrence)
    _require(
        tuple(sorted(row.occurrence_id for row in output))
        == tuple(sorted(event.produced_occurrence_ids)),
        "deterministic occurrence construction differs from the event",
    )
    return tuple(sorted(output, key=_occurrence_sort_key))


def _replay_committed_operations(
    events: Sequence[TransitionEvent], *, root: RootSeams,
    checkpoint: object, operations: Mapping[str, object],
    services: Mapping[str, object], variants: Mapping[str, object],
    formal_cut: object,
) -> tuple[CommittedOperation, ...]:
    formal = root.source_snapshot.formal_obligation
    formal_class_id = full_witness_class_id(formal.witness)
    working = tuple(root.source_snapshot.live_occurrences)
    output = []
    for event in events:
        value, operation_id, required, produced = _event_equation(
            event, operations=operations, services=services,
            variants=variants,
        )
        execution_value = formal_cut \
            if event.role == "formal_A_entrance" else value
        bindings, unbound = _deterministic_input_bindings(
            event, required, working=working,
            formal_class_id=formal_class_id,
        )
        consumed_ids = set(event.consumed_occurrence_ids)
        remaining = tuple(
            row for row in working
            if row.occurrence_id not in consumed_ids
        )
        produced_occurrences = _deterministic_outputs(
            event, execution_value, produced, bindings=bindings,
            remaining=remaining, formal_owner_id=formal.formal_owner_id,
            formal_provenance_ids=formal.provenance_ids,
            formal_a_plus_witness=getattr(formal_cut, "a_plus_witness", None),
        )
        after_by_id = {
            row.occurrence_id: row
            for row in (*remaining, *produced_occurrences)
        }
        canceled_bindings = []
        produced_ids = set(event.produced_occurrence_ids)
        for left_id, right_id in event.canceled_occurrence_pairs:
            _require(
                left_id in after_by_id and right_id in after_by_id
                and bool({left_id, right_id} & produced_ids),
                "cancellation lacks its produced/ambient binding",
            )
            left_occurrence = after_by_id[left_id]
            right_occurrence = after_by_id[right_id]
            _require(
                left_occurrence.witness.column
                == right_occurrence.witness.column
                and left_occurrence.witness.entries
                == _negated_entries(right_occurrence.witness.entries),
                "cancellation binding is not a literal opposite pair",
            )
            canceled_bindings.append((
                left_occurrence, right_occurrence,
            ))
            del after_by_id[left_id]
            del after_by_id[right_id]
        causal_edges = event.causal_occurrence_edges
        if not causal_edges and event.role != "atomic_R1_X":
            causal_edges = tuple(sorted(
                (left, right)
                for left in event.consumed_occurrence_ids
                for right in event.produced_occurrence_ids
            ))
        _require(
            all(left in consumed_ids and right in produced_ids
                for left, right in causal_edges),
            "causal component edge escapes its operation",
        )
        output.append(CommittedOperation(
            event.operation_id, operation_id, event.role,
            required, produced, bindings, unbound, produced_occurrences,
            event.consumed_occurrence_ids, event.produced_occurrence_ids,
            event.canceled_occurrence_pairs, tuple(canceled_bindings),
            causal_edges, _effect_tensor_zero(required, produced),
        ))
        working = tuple(sorted(after_by_id.values(), key=_occurrence_sort_key))
    checkpoint_ids = tuple(sorted(
        row.occurrence_id
        for row in tuple(getattr(checkpoint, "live_occurrences"))
    ))
    _require(
        tuple(sorted(row.occurrence_id for row in working)) == checkpoint_ids,
        "deterministic event replay does not reach the checkpoint ledger",
    )
    return tuple(output)


def _cut_events(trace: AttemptTrace) -> tuple[TransitionEvent, ...]:
    restored_id = trace.restored_occurrence_id
    _require(restored_id is not None,
             "eligible trace has no restored occurrence")
    output = []
    found = False
    for event in trace.transition_events:
        if event.applied:
            output.append(event)
        if restored_id in event.produced_occurrence_ids:
            found = True
            break
    _require(found and output,
             "eligible trace does not produce its checkpoint occurrence")
    return tuple(output)


def _causal_external_sides(
    operations: Sequence[CommittedOperation],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    produced_by_id = {
        row.occurrence_id: row
        for operation in operations for row in operation.produced_occurrences
    }
    consumed_ids = {
        binding.occurrence_id
        for operation in operations for binding in operation.input_bindings
    }
    canceled_ids = {
        row.occurrence_id
        for operation in operations
        for pair in operation.canceled_occurrence_bindings for row in pair
    }
    required = [
        binding.actual_witness
        for operation in operations for binding in operation.input_bindings
        if binding.occurrence_id not in produced_by_id
    ]
    required.extend(
        witness for operation in operations
        for witness in operation.unbound_formal_required_terms
    )
    ambient_canceled: dict[str, RelativeOccurrence] = {}
    for operation in operations:
        for left, right in operation.canceled_occurrence_bindings:
            for occurrence in (left, right):
                if occurrence.occurrence_id not in produced_by_id:
                    ambient_canceled[occurrence.occurrence_id] = occurrence
    required.extend(
        row.witness for row in ambient_canceled.values()
    )
    produced = [
        occurrence.witness
        for occurrence_id, occurrence in produced_by_id.items()
        if occurrence_id not in consumed_ids and occurrence_id not in canceled_ids
    ]
    left = tuple(sorted(required, key=_witness_sort_key))
    right = tuple(sorted(produced, key=_witness_sort_key))
    _require(_effect_tensor_zero(left, right),
             "actual causal boundary changed the 729-cell tensor")
    return left, right


def _presentation_difference(
    left: Sequence[CommittedOperation], right: Sequence[CommittedOperation],
) -> tuple[tuple[int, int], ...]:
    values = []
    for operation in left:
        values.extend(row.entries for row in operation.produced_terms)
        values.extend(negate_sparse(row.entries)
                      for row in operation.required_terms)
    for operation in right:
        values.extend(row.entries for row in operation.required_terms)
        values.extend(negate_sparse(row.entries)
                      for row in operation.produced_terms)
    return add_sparse(*values)


def _presentation_seed(
    row: AttemptOutcome, *, root: RootSeams,
    operations: Mapping[str, object], services: Mapping[str, object],
    variants: Mapping[str, object], formal_cut: object,
) -> MacroPresentation:
    trace = row.trace
    checkpoint = row.checkpoint_state
    _require(
        trace is not None and checkpoint is not None
        and row.exact_witness_restored and row.directed_lineage_valid,
        "macro eligibility bypassed restoration, lineage, or checkpoint",
    )
    formal_class_id = full_witness_class_id(
        root.source_snapshot.formal_obligation.witness
    )
    committed = _replay_committed_operations(
        _cut_events(trace), root=root, checkpoint=checkpoint,
        operations=operations, services=services, variants=variants,
        formal_cut=formal_cut,
    )
    _require(all(operation.exact_729 for operation in committed),
             "committed presentation contains a non-exact operation")
    raw_effect = _add_effects(*(
        _signed_effect(operation.required_terms, operation.produced_terms)
        for operation in committed
    ))
    raw_required, raw_produced = _split_exterior(raw_effect)
    external_required_terms, external_produced_terms = \
        _causal_external_sides(committed)
    external_effect = _signed_effect(
        external_required_terms, external_produced_terms,
    )
    required, produced = _split_exterior(external_effect)
    witness_by_id = {
        witness.term_sha256: witness
        for operation in committed
        for witness in (*operation.required_terms, *operation.produced_terms)
    }
    witness_by_id.update({
        witness.term_sha256: witness
        for witness in (*external_required_terms, *external_produced_terms)
    })
    required_terms = tuple(
        witness_by_id[identifier]
        for identifier, multiplicity in required for _ in range(multiplicity)
    )
    produced_terms = tuple(
        witness_by_id[identifier]
        for identifier, multiplicity in produced for _ in range(multiplicity)
    )
    _require(
        _effect_tensor_zero(required_terms, produced_terms),
        "committed exterior does not replay coefficientwise",
    )
    formal_delta = dict(_class_effect(
        external_required_terms, external_produced_terms,
    )).get(formal_class_id, 0)
    occurrence_by_id = {
        row.occurrence_id: row.witness
        for row in root.source_snapshot.live_occurrences
    }
    occurrence_by_id.update({
        row.occurrence_id: row.witness
        for operation in committed for row in operation.produced_occurrences
    })
    protected_input = occurrence_by_id.get(trace.protected_input_occurrence_id)
    restored_output = occurrence_by_id.get(trace.restored_occurrence_id)
    _require(
        protected_input is not None and restored_output is not None
        and protected_input.term_sha256 == restored_output.term_sha256,
        "protected port orientation lacks its identical literal witness",
    )
    return MacroPresentation(
        -1, (row.key,), root.source_snapshot.arm_id,
        root.root.consumer_operation_id, root.root.chart_operation_id,
        committed, raw_required, raw_produced, required, produced,
        _side_class_counter(external_required_terms),
        _side_class_counter(external_produced_terms),
        (
            trace.protected_input_occurrence_id,
            trace.restored_occurrence_id,
            trace.restoration_operation_id,
            True,
        ),
        protected_input.term_sha256, full_witness_class_id(protected_input),
        formal_delta,
        _checkpoint_owner_counter(checkpoint),
        tuple(checkpoint.boundary_entries), tuple(checkpoint.goal_pairs),
        tuple(trace.checkpoint_remaining_resource_ids),
        tuple(trace.checkpoint_used_resource_ids),
        tuple(trace.remaining_suffix_operation_ids), (row.alias_class,), True,
    )


def _deduplicate_presentations(
    values: Sequence[MacroPresentation],
) -> tuple[MacroPresentation, ...]:
    groups: dict[tuple[object, ...], list[MacroPresentation]] = defaultdict(list)
    for row in values:
        groups[row.semantic_key].append(row)
    output = []
    for ordinal, key in enumerate(sorted(groups, key=repr)):
        rows = groups[key]
        first = rows[0]
        preimages = tuple(sorted(
            (key for row in rows for key in row.preimage_keys)
        , key=_attempt_sort_key))
        aliases = tuple(sorted({alias for row in rows
                                for alias in row.alias_classes}))
        output.append(MacroPresentation(
            ordinal, preimages, first.source_arm_id,
            first.consumer_operation_id, first.chart_operation_id,
            first.operations,
            first.raw_external_required_counter,
            first.raw_external_produced_counter,
            first.external_required_counter,
            first.external_produced_counter,
            first.external_required_class_counter,
            first.external_produced_class_counter,
            first.protected_port_state,
            first.protected_witness_id, first.protected_witness_class_id,
            first.formal_port_delta, first.checkpoint_owner_counter,
            first.checkpoint_boundary_entries, first.checkpoint_goal_pairs,
            first.checkpoint_remaining_resource_ids,
            first.checkpoint_used_resource_ids,
            first.remaining_suffix_operation_ids, aliases, first.exact_729,
        ))
    return tuple(output)


def _operation_factor_key(
    row: CommittedOperation,
) -> tuple[object, ...]:
    """Equation-level factor used only to cancel shared ambiguity context."""

    return (
        row.execution_id, row.operation_id, row.role,
        tuple(_witness_semantic(value) for value in row.required_terms),
        tuple(_witness_semantic(value) for value in row.produced_terms),
    )


def _cancel_common_operation_context(
    left: Sequence[CommittedOperation], right: Sequence[CommittedOperation],
) -> tuple[tuple[CommittedOperation, ...], tuple[CommittedOperation, ...]]:
    """Cancel a common operation multiset while preserving residual order."""

    unmatched_right = list(enumerate(right))
    left_residual = []
    for operation in left:
        key = _operation_factor_key(operation)
        match = next((
            ordinal for ordinal, (_index, candidate)
            in enumerate(unmatched_right)
            if _operation_factor_key(candidate) == key
        ), None)
        if match is None:
            left_residual.append(operation)
        else:
            unmatched_right.pop(match)
    return (
        tuple(left_residual),
        tuple(operation for _index, operation in unmatched_right),
    )


def _known_k4_operation_cells(
    seams: SeamAtlas,
) -> set[tuple[tuple[str, ...], str]]:
    result = {
        (
            tuple(sorted(comparison.expanded_operation_ids)),
            comparison.collapsed_operation_id,
        )
        for comparison in tuple(getattr(
            seams.alias_atlas, "k4_comparisons", (),
        ))
    }
    if not result:
        for root in seams.roots:
            if root.root.consumer_operation_id == NATIVE_M_CONSUMER_OPERATION_ID:
                operation_ids, _required, _produced = _consumer_operation_sum(
                    seams, root,
                )
                result.add((
                    tuple(sorted(operation_ids)),
                    SIGNED_K4_RIGHT_FACE_OPERATION_ID,
                ))
    return result


def _is_raw_k4_residual(
    left: Sequence[CommittedOperation], right: Sequence[CommittedOperation],
    cells: set[tuple[tuple[str, ...], str]],
) -> bool:
    left_ids = tuple(sorted(row.operation_id for row in left))
    right_ids = tuple(sorted(row.operation_id for row in right))
    return any(
        (left_ids == expanded and right_ids == (collapsed,))
        or (right_ids == expanded and left_ids == (collapsed,))
        for expanded, collapsed in cells
    )


def _ambiguities(
    presentations: Sequence[MacroPresentation], *, seams: SeamAtlas,
) -> tuple[AmbiguityDifference, ...]:
    by_group: dict[tuple[object, ...], list[MacroPresentation]] = defaultdict(list)
    for row in presentations:
        by_group[row.algebraic_group_key].append(row)
    known_k4_cells = _known_k4_operation_cells(seams)
    output = []
    for rows in by_group.values():
        for left, right in combinations(sorted(rows, key=lambda row: row.ordinal), 2):
            difference = _presentation_difference(
                left.operations, right.operations,
            )
            _require(not difference,
                     "equal exterior presentations have nonzero 729 difference")
            left_residual, right_residual = \
                _cancel_common_operation_context(
                    left.operations, right.operations,
                )
            raw_k4 = _is_raw_k4_residual(
                left_residual, right_residual, known_k4_cells,
            )
            if raw_k4:
                classification_basis = "raw_k4_cell"
                classification = "known_k4_whiskering_or_absorption"
            elif not left_residual and not right_residual:
                classification_basis = "common_context_reordering"
                classification = "same_tensor_new_typed_presentation"
            elif left.decorated_interface_key == right.decorated_interface_key:
                classification_basis = "decorated_interface_equal"
                classification = "same_tensor_new_typed_presentation"
            else:
                classification_basis = "unregistered_residual"
                classification = "new_external_normal_form_candidate"
            output.append(AmbiguityDifference(
                left.ordinal, right.ordinal,
                left.external_required_counter,
                left.external_produced_counter,
                left.operations, right.operations,
                left_residual, right_residual, difference,
                left.decorated_interface_key == right.decorated_interface_key,
                classification_basis,
                classification,
            ))
    return tuple(output)


def _k4_difference(
    expanded_required: Sequence[TermWitness],
    expanded_produced: Sequence[TermWitness],
    collapsed_required: Sequence[TermWitness],
    collapsed_produced: Sequence[TermWitness],
) -> tuple[tuple[int, int], ...]:
    return add_sparse(
        *(row.entries for row in expanded_produced),
        *(negate_sparse(row.entries) for row in expanded_required),
        *(row.entries for row in collapsed_required),
        *(negate_sparse(row.entries) for row in collapsed_produced),
    )


def _side_difference(
    left: Sequence[TermWitness], right: Sequence[TermWitness],
) -> tuple[tuple[int, int], ...]:
    return add_sparse(
        *(row.entries for row in left),
        *(negate_sparse(row.entries) for row in right),
    )


def _paired_controls(
    outcomes: Sequence[AttemptOutcome], *, seams: SeamAtlas,
) -> tuple[K4PairedControl, ...]:
    operations = _raw_operation_map(seams)
    collapsed = operations.get(SIGNED_K4_RIGHT_FACE_OPERATION_ID)
    _require(collapsed is not None, "paired controls lost the raw K4 face")
    collapsed_required = _terms(collapsed, "required_terms")
    collapsed_produced = _terms(collapsed, "produced_terms")
    roots = {row.root: row for row in seams.roots}
    services = {_service_id(row): row for row in _service_rows(seams)}
    native = tuple(
        row for row in outcomes
        if row.root.consumer_operation_id == NATIVE_M_CONSUMER_OPERATION_ID
    )
    _require(
        all(row.paired_collapsed is not None for row in native),
        "native expanded outcome lacks its mandatory paired K4 control",
    )
    output = []
    for row in outcomes:
        pair = row.paired_collapsed
        if pair is None:
            continue
        _require(
            row.root.consumer_operation_id == NATIVE_M_CONSUMER_OPERATION_ID
            and pair.service_id == row.service_id,
            "paired K4 row changed its native root or optional service",
        )
        root = roots[row.root]
        operation_ids, expanded_required, expanded_produced = \
            _consumer_operation_sum(seams, root)
        expanded_operations: list[object] = [_LiteralOperation(
            root.root.consumer_operation_id,
            expanded_required, expanded_produced,
        )]
        collapsed_operations: list[object] = [_LiteralOperation(
            SIGNED_K4_RIGHT_FACE_OPERATION_ID,
            collapsed_required, collapsed_produced,
        )]
        service_operation_id = None
        service_required: tuple[TermWitness, ...] = ()
        service_produced: tuple[TermWitness, ...] = ()
        if row.service_id is not None:
            _require(row.service_id in services,
                     "paired K4 row names no inherited service")
            service = services[row.service_id]
            service_operation_id = _operation_id(service)
            service_required = _terms(service, "required_terms")
            service_produced = _terms(service, "produced_terms")
            service_equation = _LiteralOperation(
                service_operation_id,
                service_required, service_produced,
            )
            expanded_operations.append(service_equation)
            collapsed_operations.append(service_equation)
        expanded_required, expanded_produced = _literal_external_sides(
            tuple(expanded_operations)
        )
        paired_required, paired_produced = _literal_external_sides(
            tuple(collapsed_operations)
        )
        difference = _k4_difference(
            expanded_required, expanded_produced,
            paired_required, paired_produced,
        )
        required_difference = _side_difference(
            expanded_required, paired_required,
        )
        produced_difference = _side_difference(
            expanded_produced, paired_produced,
        )
        literal_equal = (
            _signed_effect(expanded_required, paired_required) == ()
            and _signed_effect(expanded_produced, paired_produced) == ()
        )
        gauge_equal = (
            _side_class_counter(expanded_required)
            == _side_class_counter(paired_required)
            and _side_class_counter(expanded_produced)
            == _side_class_counter(paired_produced)
        )
        _require(
            not difference and not required_difference
            and not produced_difference and gauge_equal
            and pair.exact_729_replay,
                 "paired K4 comparison failed literal coefficient replay")
        output.append(K4PairedControl(
            row.key, operation_ids, SIGNED_K4_RIGHT_FACE_OPERATION_ID,
            row.service_id, service_operation_id,
            service_required, service_produced,
            expanded_required, expanded_produced,
            paired_required, paired_produced,
            literal_equal, gauge_equal,
            required_difference, produced_difference, difference,
            row.trace, pair,
            row.failure_class, pair.failure_class,
            pair.original_protected_m_untouched,
            pair.coordinate_success,
            "known_k4_whiskering_or_absorption",
        ))
    return tuple(sorted(
        output, key=lambda value: _attempt_sort_key(value.attempt_key),
    ))


def compile_macro_atlas(attempts: AttemptAtlas) -> MacroAtlas:
    """Compile the bounded committed-presentation and K4 comparison atlas."""

    seams = attempts.seam_atlas
    operations = _raw_operation_map(seams)
    services = {_service_id(row): row for row in _service_rows(seams)}
    variants = {
        variant.variant_id: variant
        for root in seams.roots for state in root.states
        for variant in state.atomic_variants
    }
    roots = {row.root: row for row in seams.roots}
    expanded = _expanded_outcomes(attempts)
    eligible = tuple(
        row for row in expanded
        if row.exact_witness_restored and row.directed_lineage_valid
        and row.trace is not None and row.checkpoint_state is not None
    )
    seeds = tuple(
        _presentation_seed(
            row, root=roots[row.root], operations=operations,
            services=services, variants=variants,
            formal_cut=seams.alias_atlas.exceptional_cut,
        ) for row in eligible
    )
    presentations = _deduplicate_presentations(seeds)
    return MacroAtlas(
        len(eligible), presentations,
        _ambiguities(presentations, seams=seams),
        _paired_controls(expanded, seams=seams),
    )


@dataclass(frozen=True, slots=True)
class Phase5Atlas:
    global_effect_census: GlobalEffectCensus
    macro_atlas: MacroAtlas

    def to_data(self, *, include_effect_rows: bool = True) -> dict[str, object]:
        return {
            "schema": "plan25_phase5_atlas_v1",
            "global_effect_census": self.global_effect_census.to_data(
                include_rows=include_effect_rows,
            ),
            "macro_atlas": self.macro_atlas.to_data(),
        }


def compile_phase5_atlas(attempts: AttemptAtlas) -> Phase5Atlas:
    """Compile both Phase-5 surfaces without changing attempt coverage."""

    return Phase5Atlas(
        compile_global_effect_census(attempts.seam_atlas),
        compile_macro_atlas(attempts),
    )


def compile_phase5(attempts: AttemptAtlas) -> Phase5Atlas:
    """Coordinator-facing spelling for the complete Phase-5 compiler."""

    return compile_phase5_atlas(attempts)


@lru_cache(maxsize=1)
def _compile_default() -> Phase5Atlas:
    return compile_phase5_atlas(compile_attempt_atlas())


def phase5_report(*, include_effect_rows: bool = False) -> dict[str, object]:
    return _compile_default().to_data(include_effect_rows=include_effect_rows)


__all__ = [
    "AmbiguityDifference", "CommittedOperation", "ConsumerEffect",
    "GlobalEffectCensus", "GlobalEffectRow", "K4PairedControl",
    "MacroAtlas", "MacroPresentation", "Phase5Atlas",
    "Plan25Phase5Error", "ReadyPlacement", "ServiceEffect",
    "compile_global_effect_census", "compile_macro_atlas",
    "compile_phase5", "compile_phase5_atlas", "phase5_report",
]
