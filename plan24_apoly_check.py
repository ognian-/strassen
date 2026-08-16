#!/usr/bin/env python3
"""Independent arithmetic scaffold for Plan 24.

The module deliberately owns the small pieces of mathematics which are most
likely to leak from a producer implementation: rank-one factor gauge,
multiplicity-bearing signed counters, atomic external composition, raw
inherited-service reduction, and the structural Plan-23 handoff census.

The live loaders at the bottom are intentionally lazy.  Cheap tests exercise
the same primitives on literal synthetic objects; the acceptance campaign can
later call the live loaders and compare their neutral summaries with producer
JSON without importing producer records.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache
import hashlib
from itertools import combinations, product
import json
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness
from u3_branch import stable_digest


Sparse = tuple[tuple[int, int], ...]
FactorTriple = tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]


class Plan24ApolyCheckError(ValueError):
    """An independently reconstructed literal claim is inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan24ApolyCheckError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def add_sparse(*values: Sequence[tuple[int, int]]) -> Sparse:
    coefficients: dict[int, int] = {}
    for rows in values:
        for cell, coefficient in rows:
            _require(
                type(cell) is int and 0 <= cell < 729
                and type(coefficient) is int,
                "sparse tensor entry is malformed",
            )
            coefficients[cell] = coefficients.get(cell, 0) + coefficient
    return tuple(sorted(
        (cell, coefficient)
        for cell, coefficient in coefficients.items() if coefficient
    ))


def negate_sparse(value: Sequence[tuple[int, int]]) -> Sparse:
    return tuple((int(cell), -int(coefficient))
                 for cell, coefficient in value)


def term_sum(values: Iterable[TermWitness]) -> Sparse:
    return add_sparse(*(tuple(row.entries) for row in values))


def zero_sides(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> bool:
    return not add_sparse(term_sum(produced), negate_sparse(term_sum(required)))


def expand_factor_triple(factors: Sequence[Sequence[int]]) -> Sparse:
    """Expand a 9x9x9 rank-one term without a tensor-library helper."""

    rows = tuple(tuple(value for value in factor) for factor in factors)
    _require(
        len(rows) == 3
        and all(len(factor) == 9 and any(factor) for factor in rows)
        and all(type(value) is int for factor in rows for value in factor),
        "rank-one factor triple is malformed",
    )
    entries = []
    for first, second, third in product(range(9), repeat=3):
        coefficient = (
            rows[0][first] * rows[1][second] * rows[2][third]
        )
        if coefficient:
            entries.append((((first * 9 + second) * 9 + third), coefficient))
    return tuple(entries)


def normalize_factor_gauge(
    factors: Sequence[Sequence[int]],
) -> tuple[int, FactorTriple]:
    """Return tensor sign and the positive-leading factor representative."""

    rows = tuple(tuple(value for value in factor) for factor in factors)
    _require(
        len(rows) == 3
        and all(len(factor) == 9 and any(factor) for factor in rows),
        "factor gauge needs three nonzero length-nine factors",
    )
    leading = tuple(next(value for value in factor if value) for factor in rows)
    _require(
        all(type(value) is int and value in {-1, 1} for value in leading),
        "factor gauge has a non-unit leading coefficient",
    )
    canonical: FactorTriple = tuple(
        tuple(sign * value for value in factor)
        for sign, factor in zip(leading, rows, strict=True)
    )  # type: ignore[assignment]
    tensor_sign = leading[0] * leading[1] * leading[2]
    return tensor_sign, canonical


def full_witness_class_payload(value: TermWitness) -> dict[str, object]:
    """Derive the signed full-factor class directly from literal factors."""

    _require(type(value) is TermWitness,
             "full-witness class requires a literal TermWitness")
    expanded = expand_factor_triple(value.factors)
    _require(expanded == value.entries,
             "literal witness factors do not replay in 729 coordinates")
    tensor_sign, canonical = normalize_factor_gauge(value.factors)
    canonical_entries = expand_factor_triple(canonical)
    signed_canonical = tuple(
        (cell, tensor_sign * coefficient)
        for cell, coefficient in canonical_entries
    )
    _require(signed_canonical == value.entries,
             "factor-gauge normalization changed the literal tensor")
    return {
        "column": value.column,
        "entries": [list(row) for row in value.entries],
        "tensor_sign": tensor_sign,
        "canonical_factors": [list(row) for row in canonical],
    }


def full_witness_class_id(value: TermWitness) -> str:
    return stable_digest({
        "schema": "plan21_signed_k4_witness_class_v1",
        "witness_class": full_witness_class_payload(value),
    })


def opposite_witness_class_id(value: TermWitness) -> str:
    payload = full_witness_class_payload(value)
    payload["entries"] = [
        [int(cell), -int(coefficient)] for cell, coefficient in value.entries
    ]
    payload["tensor_sign"] = -int(payload["tensor_sign"])
    return stable_digest({
        "schema": "plan21_signed_k4_witness_class_v1",
        "witness_class": payload,
    })


@dataclass(frozen=True, slots=True)
class GaugeRepresentative:
    representative_id: str
    factors: FactorTriple = field(compare=False, repr=False)


def enumerate_sign_gauges(value: TermWitness) -> tuple[GaugeRepresentative, ...]:
    """Enumerate the four sign redistributions preserving a rank-one tensor."""

    source_class = full_witness_class_id(value)
    rows = []
    for signs in product((-1, 1), repeat=3):
        if signs[0] * signs[1] * signs[2] != 1:
            continue
        factors: FactorTriple = tuple(
            tuple(sign * coefficient for coefficient in factor)
            for sign, factor in zip(signs, value.factors, strict=True)
        )  # type: ignore[assignment]
        _require(expand_factor_triple(factors) == value.entries,
                 "enumerated gauge changed the expanded tensor")
        sign, canonical = normalize_factor_gauge(factors)
        class_payload = {
            "column": value.column,
            "entries": [list(row) for row in value.entries],
            "tensor_sign": sign,
            "canonical_factors": [list(row) for row in canonical],
        }
        _require(stable_digest({
            "schema": "plan21_signed_k4_witness_class_v1",
            "witness_class": class_payload,
        }) == source_class, "enumerated gauge left its full-witness class")
        representative_id = stable_digest({
            "schema": "plan24_independent_sign_gauge_v1",
            "class_id": source_class,
            "factors": [list(row) for row in factors],
        })
        rows.append(GaugeRepresentative(representative_id, factors))
    result = tuple(sorted(rows, key=lambda row: row.representative_id))
    _require(len(result) == 4 and len({row.factors for row in result}) == 4,
             "rank-one sign-gauge ledger is not the expected four-set")
    return result


def gauge_adapter_id(source: TermWitness, target: TermWitness) -> str:
    _require(
        full_witness_class_id(source) == full_witness_class_id(target),
        "gauge adapter endpoints belong to different full-witness classes",
    )
    return stable_digest({
        "schema": "plan24_independent_factor_gauge_adapter_v1",
        "source_witness_id": source.term_sha256,
        "target_witness_id": target.term_sha256,
        "class_id": full_witness_class_id(source),
    })


def _witness_sort_key(value: TermWitness) -> tuple[object, ...]:
    return value.term_key, full_witness_class_id(value), value.term_sha256


def _canonical_multiset(values: Iterable[TermWitness]) -> tuple[TermWitness, ...]:
    rows = tuple(sorted(values, key=_witness_sort_key))
    _require(all(type(row) is TermWitness for row in rows),
             "literal side lost a full witness")
    return rows


@dataclass(frozen=True, slots=True)
class IndependentOperation:
    operation_id: str
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    provenance_ids: tuple[str, ...] = field(compare=False, repr=False)

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.operation_id)
            and self.required_terms == _canonical_multiset(self.required_terms)
            and self.produced_terms == _canonical_multiset(self.produced_terms),
            "independent operation is malformed or noncanonical",
        )
        _require(
            self.provenance_ids
            == tuple(sorted(set(self.provenance_ids)))
            and self.operation_id in self.provenance_ids
            and all(_valid_id(row) for row in self.provenance_ids),
            "independent operation has malformed exact provenance",
        )


def _operation_id(value: object) -> str:
    for name in (
        "operation_id", "directed_id", "normal_form_id", "item_id",
        "production_id", "candidate_id",
    ):
        identifier = getattr(value, name, None)
        if _valid_id(identifier):
            return str(identifier)
    required, produced = operation_sides(value)
    return stable_digest({
        "schema": "plan24_independent_operation_identity_v1",
        "required": [row.to_data() for row in required],
        "produced": [row.to_data() for row in produced],
    })


def operation_sides(
    value: object,
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    """Read literal sides, unwrapping only transparent registry wrappers."""

    current = value
    seen: set[int] = set()
    for _ in range(4):
        _require(id(current) not in seen,
                 "operation wrapper contains a cycle")
        seen.add(id(current))
        # Prefer factor-bearing operands over TermKey-only projections.  In
        # particular, Plan-21 external normal forms expose both interfaces:
        # ``required_terms`` is only ``(column, sparse_entries)``, whereas
        # ``required_operands`` retains the literal factor triple needed for
        # an independent full-witness reconstruction.
        required = getattr(current, "required_operands", None)
        produced = getattr(current, "produced_operands", None)
        if required is None:
            required = getattr(current, "required_terms", None)
        if produced is None:
            produced = getattr(current, "produced_terms", None)
        if required is not None and produced is not None:
            return (
                _canonical_multiset(_literal_witness(row) for row in required),
                _canonical_multiset(_literal_witness(row) for row in produced),
            )
        next_value = getattr(current, "normal_form", None)
        if next_value is None:
            next_value = getattr(current, "registry_object", None)
        _require(next_value is not None,
                 "operation has no independently readable literal sides")
        current = next_value
    raise Plan24ApolyCheckError("operation wrapper nesting is unbounded")


def independent_operation(value: object) -> IndependentOperation:
    required, produced = operation_sides(value)
    operation_id = _operation_id(value)
    provenance = {operation_id}
    for name in (
        "provenance_ids", "derivation_ids", "zero_step_ids",
        "source_adaptation_ids",
    ):
        provenance.update(
            row for row in tuple(getattr(value, name, ()))
            if _valid_id(row)
        )
    return IndependentOperation(
        operation_id, required, produced, tuple(sorted(provenance)),
    )


@dataclass(frozen=True, slots=True)
class AtomicExternalCounter:
    pair_id: str
    raw_required_class_counts: tuple[tuple[str, int], ...]
    raw_produced_class_counts: tuple[tuple[str, int], ...]
    required_class_counts: tuple[tuple[str, int], ...]
    produced_class_counts: tuple[tuple[str, int], ...]
    canceled_class_counts: tuple[tuple[str, int], ...]
    canonical_cancellation_pairs: tuple[tuple[str, str, str], ...]
    cancellation_pairing_count: int
    exact_729_replay: bool


def _counter_rows(values: Sequence[TermWitness]) -> tuple[tuple[str, int], ...]:
    return tuple(sorted(Counter(full_witness_class_id(row)
                                for row in values).items()))


@dataclass(frozen=True, slots=True)
class _CancellationEndpoint:
    """One independently addressed occurrence in a two-operation sum."""

    endpoint_id: str
    operation_id: str
    operation_role: str
    side: str
    ordinal: int
    witness: TermWitness = field(compare=False, repr=False)


def _cancellation_endpoints(
    left: IndependentOperation, right: IndependentOperation,
) -> tuple[_CancellationEndpoint, ...]:
    rows = []
    for role, operation in (("left", left), ("right", right)):
        for side, witnesses in (
            ("required", operation.required_terms),
            ("produced", operation.produced_terms),
        ):
            for ordinal, witness in enumerate(witnesses):
                payload = {
                    "schema": "plan24_independent_cancellation_endpoint_v1",
                    "operation_id": operation.operation_id,
                    "operation_role": role, "side": side,
                    "ordinal": ordinal, "witness": witness.to_data(),
                    "witness_class_id": full_witness_class_id(witness),
                }
                rows.append(_CancellationEndpoint(
                    stable_digest(payload), operation.operation_id, role,
                    side, ordinal, witness,
                ))
    result = tuple(sorted(rows, key=lambda row: row.endpoint_id))
    _require(len({row.endpoint_id for row in result}) == len(result),
             "literal cancellation endpoint IDs collide")
    return result


def _legal_cancellation_pair(
    left: _CancellationEndpoint, right: _CancellationEndpoint,
) -> bool:
    if left.side != right.side:
        # A causal seam only crosses constituent operations.  In particular,
        # an identity/pass-through occurrence cannot cancel itself away.
        return (
            left.operation_id != right.operation_id
            and full_witness_class_id(left.witness)
            == full_witness_class_id(right.witness)
        )
    # On one equation side, only a literal zero pair may disappear.
    return (
        left.witness.column == right.witness.column
        and add_sparse(left.witness.entries, right.witness.entries) == ()
    )


def _maximum_cancellation_matchings(
    endpoints: Sequence[_CancellationEndpoint],
) -> tuple[tuple[tuple[str, str], ...], ...]:
    """Enumerate every globally maximum disjoint legal endpoint matching."""

    rows = tuple(sorted(endpoints, key=lambda row: row.endpoint_id))
    candidates = tuple(sorted(
        (left.endpoint_id, right.endpoint_id)
        for left, right in combinations(rows, 2)
        if _legal_cancellation_pair(left, right)
    ))
    incident = {
        row.endpoint_id: tuple(
            pair for pair in candidates if row.endpoint_id in pair
        )
        for row in rows
    }

    @lru_cache(maxsize=None)
    def maximum_count(remaining: tuple[str, ...]) -> int:
        if not remaining:
            return 0
        pivot = remaining[0]
        remaining_set = set(remaining)
        best = maximum_count(remaining[1:])
        for pair in incident[pivot]:
            if set(pair) <= remaining_set:
                reduced = tuple(row for row in remaining if row not in pair)
                best = max(best, 1 + maximum_count(reduced))
        return best

    @lru_cache(maxsize=None)
    def enumerate_maximum(
        remaining: tuple[str, ...],
    ) -> tuple[tuple[tuple[str, str], ...], ...]:
        if not remaining:
            return ((),)
        target = maximum_count(remaining)
        pivot = remaining[0]
        remaining_set = set(remaining)
        output = []
        unmatched = remaining[1:]
        if maximum_count(unmatched) == target:
            output.extend(enumerate_maximum(unmatched))
        for pair in incident[pivot]:
            if set(pair) <= remaining_set:
                reduced = tuple(row for row in remaining if row not in pair)
                if 1 + maximum_count(reduced) == target:
                    output.extend(
                        tuple(sorted((pair, *matching)))
                        for matching in enumerate_maximum(reduced)
                    )
        return tuple(sorted(set(output)))

    return enumerate_maximum(tuple(row.endpoint_id for row in rows))


def _matching_exterior(
    endpoints: Sequence[_CancellationEndpoint],
    matching: Sequence[tuple[str, str]],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    paired = {endpoint for edge in matching for endpoint in edge}
    return (
        _canonical_multiset(
            row.witness for row in endpoints
            if row.side == "required" and row.endpoint_id not in paired
        ),
        _canonical_multiset(
            row.witness for row in endpoints
            if row.side == "produced" and row.endpoint_id not in paired
        ),
    )


def compose_atomic_counter(
    left: object, right: object, *, require_exact_inputs: bool = True,
) -> AtomicExternalCounter:
    """Add two literal equalities and enumerate their legal atomic exteriors."""

    left_op = independent_operation(left)
    right_op = independent_operation(right)
    if require_exact_inputs:
        _require(
            zero_sides(left_op.required_terms, left_op.produced_terms)
            and zero_sides(right_op.required_terms, right_op.produced_terms),
            "atomic operand is not an exact 729-coordinate equality",
        )
    raw_required = _canonical_multiset(
        left_op.required_terms + right_op.required_terms
    )
    raw_produced = _canonical_multiset(
        left_op.produced_terms + right_op.produced_terms
    )
    endpoints = _cancellation_endpoints(left_op, right_op)
    by_endpoint = {row.endpoint_id: row for row in endpoints}
    matchings = _maximum_cancellation_matchings(endpoints)
    _require(bool(matchings), "atomic cancellation enumeration is empty")
    reduced_required_tuple, reduced_produced_tuple = _matching_exterior(
        endpoints, matchings[0],
    )
    for matching in matchings[1:]:
        _require(
            _matching_exterior(endpoints, matching)
            == (reduced_required_tuple, reduced_produced_tuple),
            "maximum atomic matchings disagree on their literal exterior",
        )
    paired_ids = {
        endpoint for edge in matchings[0] for endpoint in edge
    }
    canceled = Counter(
        full_witness_class_id(by_endpoint[endpoint].witness)
        for endpoint in paired_ids
    )
    pairs = []
    for left_id, right_id in matchings[0]:
        left_endpoint = by_endpoint[left_id]
        right_endpoint = by_endpoint[right_id]
        kind = (
            "same_side_opposite"
            if left_endpoint.side == right_endpoint.side
            else "internal_full_witness"
        )
        pairs.append((kind, left_id, right_id))
    exact = zero_sides(reduced_required_tuple, reduced_produced_tuple)
    _require(not require_exact_inputs or exact,
             "atomic external reduction changed the 729-coordinate equality")
    payload = {
        "schema": "plan24_independent_atomic_external_counter_v1",
        "operations": sorted((left_op.operation_id, right_op.operation_id)),
        "raw_required": [list(row) for row in _counter_rows(raw_required)],
        "raw_produced": [list(row) for row in _counter_rows(raw_produced)],
        "required": [list(row) for row in _counter_rows(reduced_required_tuple)],
        "produced": [list(row) for row in _counter_rows(reduced_produced_tuple)],
        "canceled": [list(row) for row in sorted(canceled.items())],
        "maximum_matching_size": len(matchings[0]),
        "maximum_matching_count": len(matchings),
    }
    return AtomicExternalCounter(
        stable_digest(payload), _counter_rows(raw_required),
        _counter_rows(raw_produced), _counter_rows(reduced_required_tuple),
        _counter_rows(reduced_produced_tuple), tuple(sorted(canceled.items())),
        tuple(sorted(pairs)), len(matchings), exact,
    )


def _independent_witness_from_factors(
    column: int, factors: Sequence[Sequence[int]],
) -> TermWitness:
    """Construct a typed witness from raw factors without a witness helper."""

    from u3_anchor import spatial_class
    from u3_compiler import compile_columns
    from u3_flexible_lift import FLEXIBLE_PROFILES

    factor_rows: FactorTriple = tuple(
        tuple(int(value) for value in factor) for factor in factors
    )  # type: ignore[assignment]
    entries = expand_factor_triple(factor_rows)
    records = compile_columns()
    _require(0 <= column < len(records),
             "raw witness column is outside the compiled dictionary")
    record = records[column]
    support_masks = tuple(sum(
        1 << index for index, value in enumerate(factor) if value
    ) for factor in factor_rows)
    _require(support_masks == record.factor_support_masks,
             "raw witness factors disagree with their support column")
    kind = spatial_class(record)
    flexible = record.profile in FLEXIBLE_PROFILES
    payload = {
        "schema": "plan17_literal_term_witness_v1",
        "column": column,
        "entries": [list(row) for row in entries],
        "factors": [list(row) for row in factor_rows],
        "spatial_class": kind,
        "profile": record.profile,
        "flexible": flexible,
    }
    return TermWitness(
        column, entries, factor_rows, kind, record.profile, flexible,
        stable_digest(payload),
    )


def _literal_witness(value: object) -> TermWitness:
    if type(value) is TermWitness:
        full_witness_class_payload(value)
        return value
    if isinstance(value, Mapping):
        supplied = value
        column = supplied.get("column")
        factors = supplied.get("factors")
        _require(
            type(column) is int and type(factors) in {tuple, list}
            and len(factors) == 3,
            "serialized witness has no literal column/factor triple",
        )
        witness = _independent_witness_from_factors(column, factors)
        expected = witness.to_data()
        _require(
            dict(supplied) == expected,
            "serialized witness differs from its independently expanded data",
        )
        return witness
    nested = getattr(value, "witness", None)
    if type(nested) is TermWitness:
        full_witness_class_payload(nested)
        return nested
    factors = getattr(value, "factors", None)
    key = getattr(value, "term_key", None)
    column = getattr(value, "column", getattr(value, "column_index", None))
    expected_entries = None
    if type(key) is tuple and len(key) == 2:
        column = key[0]
        expected_entries = tuple(key[1])
    _require(
        type(column) is int and factors is not None,
        "raw operand has no independently reconstructible column/factors",
    )
    factor_rows = tuple(tuple(int(entry) for entry in row) for row in factors)
    expanded = expand_factor_triple(factor_rows)
    if expected_entries is not None and expanded != expected_entries:
        _require(negate_sparse(expanded) == expected_entries,
                 "raw operand factors disagree with its signed TermKey")
        factor_rows = (
            tuple(-entry for entry in factor_rows[0]),
            factor_rows[1], factor_rows[2],
        )
    return _independent_witness_from_factors(column, factor_rows)


def _side_id(values: Sequence[TermWitness]) -> str:
    return stable_digest({
        "schema": "plan23_existing_ingress_side_v1",
        "witnesses": [row.to_data() for row in values],
    })


def _column_multiplicities(
    values: Sequence[TermWitness],
) -> tuple[tuple[int, int], ...]:
    return tuple(sorted(
        (column, multiplicity)
        for column, multiplicity in Counter(row.column for row in values).items()
        if multiplicity > 1
    ))


def _shape_disposition(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> str:
    if not required and not produced:
        return "identity_control"
    if not required or not produced:
        return "empty_nonidentity_endpoint"
    if (len({row.term_key for row in required}) != len(required)
            or len({row.column for row in required}) != len(required)):
        return "repeated_required_endpoint_not_coordinate_applicable"
    if (len({row.term_key for row in produced}) != len(produced)
            or len({row.column for row in produced}) != len(produced)):
        return "repeated_produced_endpoint_collision"
    return "coordinate_executable"


def _cancel_side_opposites(
    values: Sequence[TermWitness], *, side: str,
) -> tuple[tuple[TermWitness, ...], tuple[tuple[str, str, str], ...]]:
    rows = _canonical_multiset(values)
    live = [True] * len(rows)
    classes = tuple(full_witness_class_id(row) for row in rows)
    opposites = tuple(opposite_witness_class_id(row) for row in rows)
    pairs = []
    for index, row in enumerate(rows):
        if not live[index]:
            continue
        match = next((
            candidate for candidate in range(index + 1, len(rows))
            if live[candidate] and classes[candidate] == opposites[index]
        ), None)
        if match is None:
            continue
        live[index] = False
        live[match] = False
        pairs.append((side, row.term_sha256, rows[match].term_sha256))
    reduced = _canonical_multiset(
        row for index, row in enumerate(rows) if live[index]
    )
    _require(term_sum(rows) == term_sum(reduced),
             "opposite-pair side reduction changed the exact tensor")
    return reduced, tuple(sorted(pairs))


def _raw_closed_sides(
    value: object,
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    required = getattr(value, "required_operands", None)
    produced = getattr(value, "produced_operands", None)
    if required is None:
        required = getattr(value, "required_terms", None)
    if produced is None:
        produced = getattr(value, "produced_terms", None)
    _require(required is not None and produced is not None,
             "inherited source has no literal sides")
    required_tuple = tuple(required)
    produced_tuple = tuple(produced)
    if not required_tuple and not produced_tuple:
        _require(
            not tuple(getattr(value, "boundary_entries", ()))
            and bool(getattr(value, "identity", False)),
            "empty inherited equality is not an explicit identity",
        )
        return (), ()
    _require(not tuple(getattr(value, "boundary_entries", ())),
             "open presentation entered the inherited-service shelf")
    required_rows = _canonical_multiset(_literal_witness(row)
                                        for row in required_tuple)
    produced_rows = _canonical_multiset(_literal_witness(row)
                                        for row in produced_tuple)
    _require(required_rows and produced_rows
             and zero_sides(required_rows, produced_rows),
             "inherited source is not a closed exact equality")
    return required_rows, produced_rows


def _source_id(
    value: object, required: Sequence[TermWitness],
    produced: Sequence[TermWitness],
) -> str:
    for name in (
        "operation_id", "directed_id", "normal_form_id", "production_id",
        "candidate_id",
    ):
        identifier = getattr(value, name, None)
        if type(identifier) is str and identifier:
            if _valid_id(identifier):
                return identifier
            return stable_digest({
                "schema": "plan23_existing_source_identity_v1",
                "source_identifier": identifier,
                "required": [row.to_data() for row in required],
                "produced": [row.to_data() for row in produced],
            })
    return stable_digest({
        "schema": "plan23_existing_source_identity_v1",
        "required": [row.to_data() for row in required],
        "produced": [row.to_data() for row in produced],
    })


def _legacy_provenance_id(raw_handle: str) -> str:
    return stable_digest({
        "schema": "plan23_legacy_provenance_handle_v1",
        "raw_handle": raw_handle,
    })


def _normalize_provenance(
    values: Iterable[object],
) -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    normalized = set()
    bindings: dict[str, str] = {}
    for value in values:
        _require(type(value) is str and bool(value),
                 "inherited provenance handle is empty or non-string")
        if _valid_id(value):
            normalized.add(value)
        else:
            stable_id = _legacy_provenance_id(value)
            bindings[value] = stable_id
            normalized.add(stable_id)
    return tuple(sorted(normalized)), tuple(sorted(bindings.items()))


def _declared_provenance(value: object) -> tuple[object, ...]:
    def direct(row: object) -> tuple[object, ...]:
        return (
            tuple(getattr(row, "provenance_ids", ()))
            + tuple(item[0] for item in getattr(row, "leaf_orientations", ()))
            + tuple(getattr(row, "zero_step_ids", ()))
        )

    registry = getattr(value, "registry_object", None)
    return direct(value) + (() if registry is None or registry is value
                            else direct(registry))


@dataclass(frozen=True, slots=True)
class IndependentServiceOperation:
    operation_id: str
    family_id: str
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)


def _service_operation(
    required: tuple[TermWitness, ...], produced: tuple[TermWitness, ...],
) -> IndependentServiceOperation:
    operation_id = stable_digest({
        "schema": "plan23_reduced_existing_operation_class_v1",
        "required": [row.to_data() for row in required],
        "produced": [row.to_data() for row in produced],
    })
    family_id = stable_digest({
        "schema": "plan23_reduced_existing_operation_family_v1",
        "required_classes": [full_witness_class_id(row) for row in required],
        "produced_classes": [full_witness_class_id(row) for row in produced],
    })
    return IndependentServiceOperation(
        operation_id, family_id, required, produced,
    )


def _service_class_id(operation: IndependentServiceOperation) -> str:
    return stable_digest({
        "schema": "plan23_existing_service_class_v1",
        "operation_id": operation.operation_id,
        "required_side_id": _side_id(operation.required_terms),
        "produced_side_id": _side_id(operation.produced_terms),
    })


@dataclass(frozen=True, slots=True)
class RawServiceAdaptation:
    adaptation_id: str
    source_id: str
    source_kind: str
    orientation: int
    raw_required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    raw_produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    reduced_required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    reduced_produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    raw_required_side_id: str
    raw_produced_side_id: str
    reduced_required_side_id: str
    reduced_produced_side_id: str
    raw_required_collision_columns: tuple[tuple[int, int], ...]
    raw_produced_collision_columns: tuple[tuple[int, int], ...]
    reduced_required_collision_columns: tuple[tuple[int, int], ...]
    reduced_produced_collision_columns: tuple[tuple[int, int], ...]
    canceled_opposite_witness_pairs: tuple[tuple[str, str, str], ...]
    raw_shape_disposition: str
    reduced_shape_disposition: str
    service_id: str | None
    legacy_provenance_bindings: tuple[tuple[str, str], ...]
    provenance_ids: tuple[str, ...]

    @property
    def coordinate_executable(self) -> bool:
        return self.service_id is not None


@dataclass(frozen=True, slots=True)
class IndependentServiceClass:
    service_id: str
    operation: IndependentServiceOperation = field(compare=False, repr=False)
    required_side_id: str
    produced_side_id: str
    aggregate_source_id: str
    provenance_ids: tuple[str, ...]
    source_adaptation_ids: tuple[str, ...]


def adapt_raw_service(
    value: object, source_kind: str, orientation: int,
) -> RawServiceAdaptation:
    _require(orientation in {-1, 1}, "service orientation is invalid")
    forward_required, forward_produced = _raw_closed_sides(value)
    source_id = _source_id(value, forward_required, forward_produced)
    raw_required, raw_produced = (
        (forward_required, forward_produced) if orientation == 1
        else (forward_produced, forward_required)
    )
    reduced_required, required_pairs = _cancel_side_opposites(
        raw_required, side="required",
    )
    reduced_produced, produced_pairs = _cancel_side_opposites(
        raw_produced, side="produced",
    )
    raw_disposition = _shape_disposition(raw_required, raw_produced)
    reduced_disposition = _shape_disposition(
        reduced_required, reduced_produced,
    )
    operation = (
        _service_operation(reduced_required, reduced_produced)
        if reduced_disposition == "coordinate_executable" else None
    )
    service_id = None if operation is None else _service_class_id(operation)
    provenance, legacy = _normalize_provenance(
        _declared_provenance(value) + (source_id,)
    )
    fields = {
        "raw_required_side_id": _side_id(raw_required),
        "raw_produced_side_id": _side_id(raw_produced),
        "reduced_required_side_id": _side_id(reduced_required),
        "reduced_produced_side_id": _side_id(reduced_produced),
        "raw_required_collision_columns": _column_multiplicities(raw_required),
        "raw_produced_collision_columns": _column_multiplicities(raw_produced),
        "reduced_required_collision_columns": _column_multiplicities(
            reduced_required
        ),
        "reduced_produced_collision_columns": _column_multiplicities(
            reduced_produced
        ),
    }
    canceled_pairs = tuple(sorted(required_pairs + produced_pairs))
    payload = {
        "schema": "plan23_existing_service_adaptation_v2",
        "source_id": source_id, "source_kind": source_kind,
        "orientation": orientation,
        **{key: value for key, value in fields.items()
           if key.endswith("side_id")},
        "raw_required_witness_ids": [row.term_sha256 for row in raw_required],
        "raw_produced_witness_ids": [row.term_sha256 for row in raw_produced],
        "reduced_required_witness_ids": [
            row.term_sha256 for row in reduced_required
        ],
        "reduced_produced_witness_ids": [
            row.term_sha256 for row in reduced_produced
        ],
        **{key: [list(row) for row in value]
           for key, value in fields.items() if key.endswith("columns")},
        "canceled_opposite_witness_pairs": [
            list(row) for row in canceled_pairs
        ],
        "raw_shape_disposition": raw_disposition,
        "reduced_shape_disposition": reduced_disposition,
        "exact_729_replay": True, "service_id": service_id,
        "legacy_provenance_bindings": [list(row) for row in legacy],
        "provenance_ids": list(provenance),
    }
    return RawServiceAdaptation(
        stable_digest(payload), source_id, source_kind, orientation,
        raw_required, raw_produced, reduced_required, reduced_produced,
        fields["raw_required_side_id"], fields["raw_produced_side_id"],
        fields["reduced_required_side_id"], fields["reduced_produced_side_id"],
        fields["raw_required_collision_columns"],
        fields["raw_produced_collision_columns"],
        fields["reduced_required_collision_columns"],
        fields["reduced_produced_collision_columns"], canceled_pairs,
        raw_disposition, reduced_disposition, service_id, legacy, provenance,
    )


def _service_classes(
    adaptations: Sequence[RawServiceAdaptation],
) -> tuple[IndependentServiceClass, ...]:
    grouped: dict[str, list[RawServiceAdaptation]] = {}
    for row in adaptations:
        if row.service_id is not None:
            grouped.setdefault(row.service_id, []).append(row)
    services = []
    for service_id, rows in sorted(grouped.items()):
        first = rows[0]
        operation = _service_operation(
            first.reduced_required_terms, first.reduced_produced_terms,
        )
        _require(
            service_id == _service_class_id(operation)
            and all(
                row.reduced_required_terms == operation.required_terms
                and row.reduced_produced_terms == operation.produced_terms
                for row in rows
            ), "service quotient merged unequal reduced literal sides",
        )
        adaptation_ids = tuple(sorted(row.adaptation_id for row in rows))
        source_ids = tuple(sorted({row.source_id for row in rows}))
        aggregate_source_id = stable_digest({
            "schema": "plan23_existing_service_source_class_v1",
            "service_id": service_id,
            "source_ids": list(source_ids),
            "adaptation_ids": list(adaptation_ids),
        })
        provenance = tuple(sorted({
            value for row in rows for value in row.provenance_ids
        }))
        services.append(IndependentServiceClass(
            service_id, operation, _side_id(operation.required_terms),
            _side_id(operation.produced_terms), aggregate_source_id,
            provenance, adaptation_ids,
        ))
    return tuple(services)


@dataclass(frozen=True, slots=True)
class ServiceQuotient:
    raw_source_counts: tuple[tuple[str, int], ...]
    adaptations: tuple[RawServiceAdaptation, ...] = field(compare=False, repr=False)
    services: tuple[IndependentServiceClass, ...] = field(compare=False, repr=False)
    raw_shape_histogram: tuple[tuple[str, int], ...]
    reduced_shape_histogram: tuple[tuple[str, int], ...]
    quotient_id: str

    def summary(self) -> dict[str, object]:
        return {
            "raw_source_counts": [list(row) for row in self.raw_source_counts],
            "raw_source_count": sum(row[1] for row in self.raw_source_counts),
            "oriented_adaptation_count": len(self.adaptations),
            "coordinate_executable_adaptation_count": sum(
                row.coordinate_executable for row in self.adaptations
            ),
            "coordinate_blocked_adaptation_count": sum(
                not row.coordinate_executable for row in self.adaptations
            ),
            "service_count": len(self.services),
            "adaptation_ids": [row.adaptation_id for row in self.adaptations],
            "service_ids": [row.service_id for row in self.services],
            "raw_shape_histogram": dict(self.raw_shape_histogram),
            "reduced_shape_histogram": dict(self.reduced_shape_histogram),
            "quotient_id": self.quotient_id,
        }


def reconstruct_service_quotient(
    families: Mapping[str, Sequence[object]], *,
    require_plan24_domain: bool = False,
) -> ServiceQuotient:
    rows = []
    raw_counts = []
    for source_kind in sorted(families):
        values = tuple(families[source_kind])
        raw_counts.append((source_kind, len(values)))
        for value in values:
            rows.extend((
                adapt_raw_service(value, source_kind, 1),
                adapt_raw_service(value, source_kind, -1),
            ))
    adaptations = tuple(sorted(rows, key=lambda row: row.adaptation_id))
    _require(
        len(adaptations) == 2 * sum(count for _kind, count in raw_counts),
        "oriented service adaptation census lost a raw source",
    )
    services = _service_classes(adaptations)
    raw_hist = tuple(sorted(Counter(
        row.raw_shape_disposition for row in adaptations
    ).items()))
    reduced_hist = tuple(sorted(Counter(
        row.reduced_shape_disposition for row in adaptations
    ).items()))
    payload = {
        "schema": "plan24_independent_service_quotient_v1",
        "raw_source_counts": [list(row) for row in sorted(raw_counts)],
        "adaptation_ids": [row.adaptation_id for row in adaptations],
        "service_ids": [row.service_id for row in services],
    }
    result = ServiceQuotient(
        tuple(sorted(raw_counts)), adaptations, services, raw_hist,
        reduced_hist, stable_digest(payload),
    )
    if require_plan24_domain:
        _require(
            sum(count for _kind, count in result.raw_source_counts) == 33_010
            and len(result.adaptations) == 66_020
            and sum(row.coordinate_executable for row in result.adaptations)
            == 65_882
            and sum(not row.coordinate_executable for row in result.adaptations)
            == 138
            and len(result.services) == 37_030,
            "live inherited-service quotient differs from 33010/66020/"
            "65882/138/37030",
        )
    return result


@dataclass(frozen=True, slots=True)
class EntranceRow:
    operation_id: str
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    source_present_witnesses: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    missing_witness: TermWitness = field(compare=False, repr=False)
    a_plus_witness: TermWitness = field(compare=False, repr=False)
    visible_cooutputs: tuple[TermWitness, ...] = field(compare=False, repr=False)
    provenance_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class RawSourceOccurrence:
    source_occurrence_id: str
    witness: TermWitness = field(compare=False, repr=False)
    owners: tuple[str, ...]
    protected: bool

    def to_data(self) -> dict[str, object]:
        return {
            "source_occurrence_id": self.source_occurrence_id,
            "witness": self.witness.to_data(),
            "owners": list(self.owners), "protected": self.protected,
        }


@dataclass(frozen=True, slots=True)
class ChartLeafContract:
    presentation_id: str
    orientation: int
    goal_pair: tuple[int, int]
    active_columns: tuple[int, ...]
    resource_ids: tuple[str, ...]
    source_context_id: str
    leaf_id: str

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan24_chart_leaf_resource_v1",
            "presentation_id": self.presentation_id,
            "orientation": self.orientation,
            "goal_pair": list(self.goal_pair),
            "active_columns": list(self.active_columns),
            "resource_ids": list(self.resource_ids),
            "source_context_id": self.source_context_id,
            "effect": "consume_once", "tensor_endpoint": False,
            "leaf_id": self.leaf_id,
        }


@dataclass(frozen=True, slots=True)
class ChartResourceContract:
    chart_id: str
    leaves: tuple[ChartLeafContract, ...]
    resource_ids: tuple[str, ...]
    contract_id: str

    def to_data(self) -> dict[str, object]:
        return {
            "chart_id": self.chart_id,
            "leaves": [row.to_data() for row in self.leaves],
            "resource_ids": list(self.resource_ids),
            "contract_id": self.contract_id,
        }


@dataclass(frozen=True, slots=True)
class RawHandoff:
    a_plus_witness: TermWitness = field(compare=False, repr=False)
    source_witnesses: tuple[TermWitness, ...] = field(compare=False, repr=False)
    source_occurrences: tuple[RawSourceOccurrence, ...] = field(
        compare=False, repr=False,
    )
    raw_a_producer_count: int
    entrances: tuple[EntranceRow, ...] = field(compare=False, repr=False)
    expansion_operation_id: str
    x_plus_class_id: str
    r1_minus_class_id: str
    noninverse_consumer_ids: tuple[str, ...]
    inverse_consumer_id: str
    chart_ids: tuple[str, ...]
    source_future_id: str
    source_boundary_entries: Sparse
    source_goal_pairs: tuple[tuple[int, int], ...]
    chart_resource_contracts: tuple[ChartResourceContract, ...] = field(
        compare=False, repr=False,
    )
    expansion_operation: IndependentOperation = field(compare=False, repr=False)
    consumer_operations: tuple[IndependentOperation, ...] = field(
        compare=False, repr=False,
    )
    chart_operations: tuple[IndependentOperation, ...] = field(
        compare=False, repr=False,
    )
    repair_operation: IndependentOperation = field(compare=False, repr=False)
    handoff_id: str

    def summary(self) -> dict[str, object]:
        histogram = dict(sorted(Counter(
            len(row.visible_cooutputs) for row in self.entrances
        ).items()))
        source_rows = [row.to_data() for row in self.source_occurrences]
        source_by_witness = {
            row.witness.term_sha256: row for row in self.source_occurrences
        }
        entrances = []
        for row in self.entrances:
            entrances.append({
                "cut_id": row.operation_id,
                "operation_id": row.operation_id,
                "required_terms": [
                    witness.to_data() for witness in row.required_terms
                ],
                "produced_terms": [
                    witness.to_data() for witness in row.produced_terms
                ],
                "source_present": [{
                    "witness": witness.to_data(),
                    "owners": list(source_by_witness[
                        witness.term_sha256
                    ].owners),
                    "source_occurrence_id": source_by_witness[
                        witness.term_sha256
                    ].source_occurrence_id,
                } for witness in row.source_present_witnesses],
                "missing_witness": row.missing_witness.to_data(),
                "a_plus_witness": row.a_plus_witness.to_data(),
                "visible_cooutput_terms": [
                    witness.to_data() for witness in row.visible_cooutputs
                ],
                "provenance_ids": list(row.provenance_ids),
            })
        entrances.sort(key=lambda row: str(row["cut_id"]))
        prefix_rows = _expected_prefix_admissibilities(self, {
            "source_by_id": {
                str(row["source_occurrence_id"]): row for row in source_rows
            },
            "entrance_by_cut": {
                str(row["cut_id"]): row for row in entrances
            },
        })
        prefix_digest = stable_digest({
            "schema": "plan24_prefix_admissibility_ledger_v1",
            "rows": prefix_rows,
        })
        admissible_prefix_count = sum(
            row["status"] == "admissible" for row in prefix_rows
        )
        blocked_prefix_count = sum(
            row["status"] == "context_blocked" for row in prefix_rows
        )
        operation_by_id = self.consumer_operation_by_id

        def operand_equation(
            operation: IndependentOperation, kind: str,
            distinguished_class: str,
        ) -> dict[str, object]:
            return {
                "operation_id": operation.operation_id,
                "operand_kind": kind,
                "required_terms": [
                    row.to_data() for row in operation.required_terms
                ],
                "produced_terms": [
                    row.to_data() for row in operation.produced_terms
                ],
                "distinguished_required_class_id": distinguished_class,
                "provenance_ids": list(operation.provenance_ids),
            }

        expansion_equation = {
            "operation_id": self.expansion_operation.operation_id,
            "required_terms": [
                row.to_data() for row in self.expansion_operation.required_terms
            ],
            "produced_terms": [
                row.to_data() for row in self.expansion_operation.produced_terms
            ],
            "provenance_ids": list(self.expansion_operation.provenance_ids),
        }
        consumer_equations = [
            operand_equation(
                operation_by_id[operation_id], "R1_consumer",
                self.r1_minus_class_id,
            ) for operation_id in self.noninverse_consumer_ids
        ]
        inverse_equation = operand_equation(
            operation_by_id[self.inverse_consumer_id], "R1_inverse",
            self.r1_minus_class_id,
        )
        chart_equations = [
            operand_equation(
                self.chart_operation_by_id[operation_id], "X_chart",
                self.x_plus_class_id,
            ) for operation_id in self.chart_ids
        ]
        result = {
            "raw_A_producer_count": self.raw_a_producer_count,
            "entrance_count": len(self.entrances),
            "entrance_operation_ids": [row.operation_id for row in self.entrances],
            "cooutput_count_histogram": {
                str(key): value for key, value in histogram.items()
            },
            "expansion_operation_id": self.expansion_operation_id,
            "expansion_equation": expansion_equation,
            "noninverse_consumer_ids": list(self.noninverse_consumer_ids),
            "consumer_equations": consumer_equations,
            "inverse_consumer_id": self.inverse_consumer_id,
            "inverse_equation": inverse_equation,
            "chart_ids": list(self.chart_ids),
            "chart_equations": chart_equations,
            "repair_operation_id": self.repair_operation.operation_id,
            "repair_required_terms": [
                row.to_data() for row in self.repair_operation.required_terms
            ],
            "repair_produced_terms": [
                row.to_data() for row in self.repair_operation.produced_terms
            ],
            "source_future_id": self.source_future_id,
            "source_boundary_entries": [
                list(row) for row in self.source_boundary_entries
            ],
            "source_goal_pairs": [list(row) for row in self.source_goal_pairs],
            "source_occurrences": source_rows,
            "entrances": entrances,
            "prefix_admissibilities": prefix_rows,
            "prefix_admissibility_count": len(prefix_rows),
            "admissible_prefix_count": admissible_prefix_count,
            "blocked_prefix_count": blocked_prefix_count,
            "prefix_admissibility_digest": prefix_digest,
            "chart_resource_contracts": [
                row.to_data() for row in self.chart_resource_contracts
            ],
            "pair_count": len(self.noninverse_consumer_ids) * len(self.chart_ids),
            "abstract_mode_count": (
                len(self.noninverse_consumer_ids) * len(self.chart_ids) * 3
            ),
            "direct_arm_trial_count": (
                len(self.noninverse_consumer_ids) * len(self.chart_ids) * 3 * 7
            ),
            "mode_expanded_inverse_control_count": len(self.chart_ids) * 3 * 7,
        }
        payload = {
            "schema": "plan24_independent_raw_handoff_v1",
            "A_plus_class_id": full_witness_class_id(self.a_plus_witness),
            "raw_A_producer_count": result["raw_A_producer_count"],
            "entrance_operation_ids": result["entrance_operation_ids"],
            "expansion_operation_id": result["expansion_operation_id"],
            "expansion_equation": expansion_equation,
            "X_plus_class_id": self.x_plus_class_id,
            "R1_minus_class_id": self.r1_minus_class_id,
            "noninverse_consumer_ids": result["noninverse_consumer_ids"],
            "consumer_equations": consumer_equations,
            "inverse_consumer_id": self.inverse_consumer_id,
            "inverse_equation": inverse_equation,
            "chart_ids": result["chart_ids"],
            "chart_equations": chart_equations,
            "source_future_id": result["source_future_id"],
            "source_boundary_entries": result["source_boundary_entries"],
            "source_goal_pairs": result["source_goal_pairs"],
            "source_occurrences": source_rows, "entrances": entrances,
            "prefix_admissibilities": prefix_rows,
            "prefix_admissibility_count": len(prefix_rows),
            "admissible_prefix_count": admissible_prefix_count,
            "blocked_prefix_count": blocked_prefix_count,
            "prefix_admissibility_digest": prefix_digest,
            "chart_resource_contracts": result["chart_resource_contracts"],
            "repair_operation_id": result["repair_operation_id"],
            "repair_required_terms": result["repair_required_terms"],
            "repair_produced_terms": result["repair_produced_terms"],
        }
        result["handoff_id"] = stable_digest(payload)
        return result

    @property
    def chart_contract_by_id(self) -> dict[str, ChartResourceContract]:
        return {row.chart_id: row for row in self.chart_resource_contracts}

    @property
    def consumer_operation_by_id(self) -> dict[str, IndependentOperation]:
        return {row.operation_id: row for row in self.consumer_operations}

    @property
    def chart_operation_by_id(self) -> dict[str, IndependentOperation]:
        return {row.operation_id: row for row in self.chart_operations}


def _chart_resource_contract(value: object) -> ChartResourceContract:
    chart_id = _operation_id(value)
    raw_leaves = getattr(value, "leaf_resources", None)
    if raw_leaves is None:
        context = getattr(value, "chart_resources", None)
        raw_leaves = () if context is None else getattr(context, "leaves", ())
    leaves = []
    for raw in tuple(raw_leaves):
        presentation_id = str(getattr(raw, "presentation_id"))
        orientation = int(getattr(raw, "orientation"))
        goal_pair = tuple(getattr(raw, "goal_pair"))
        active_columns = tuple(sorted(getattr(raw, "active_columns")))
        resource_ids = tuple(sorted(getattr(raw, "resource_ids")))
        source_context_id = str(getattr(
            raw, "context_id", getattr(raw, "source_context_id", ""),
        ))
        payload = {
            "schema": "plan24_chart_leaf_resource_v1",
            "presentation_id": presentation_id,
            "orientation": orientation, "goal_pair": list(goal_pair),
            "active_columns": list(active_columns),
            "resource_ids": list(resource_ids),
            "source_context_id": source_context_id,
            "effect": "consume_once", "tensor_endpoint": False,
        }
        leaf_id = stable_digest(payload)
        supplied_leaf_id = getattr(raw, "leaf_id", leaf_id)
        _require(
            _valid_id(presentation_id) and orientation in {-1, 1}
            and len(goal_pair) == 2
            and all(type(row) is int and 0 <= row < 91_125
                    for row in active_columns)
            and resource_ids and len(set(resource_ids)) == len(resource_ids)
            and all(type(row) is str and bool(row) for row in resource_ids)
            and _valid_id(source_context_id) and supplied_leaf_id == leaf_id,
            "raw chart leaf resource is malformed or changes its identity",
        )
        leaves.append(ChartLeafContract(
            presentation_id, orientation, goal_pair, active_columns,
            resource_ids, source_context_id, leaf_id,
        ))
    leaf_rows = tuple(sorted(
        leaves, key=lambda row: (
            row.presentation_id, row.orientation, row.leaf_id,
        ),
    ))
    resources = tuple(sorted(
        resource for row in leaf_rows for resource in row.resource_ids
    ))
    _require(
        len(resources) == len(set(resources)),
        "raw chart repeats a one-use resource across leaves",
    )
    payload = {
        "schema": "plan24_independent_chart_resource_contract_v1",
        "chart_id": chart_id,
        "leaves": [row.to_data() for row in leaf_rows],
        "resource_ids": list(resources),
    }
    return ChartResourceContract(
        chart_id, leaf_rows, resources, stable_digest(payload),
    )


def _alternate_a_plus(
    context: object, exposed_a_plus: TermWitness | None,
) -> TermWitness:
    alternates = tuple(
        row for row in tuple(getattr(context, "flat_sectors", ()))
        if getattr(row, "pinned_label", None) == "alternate"
    )
    _require(len(alternates) == 1,
             "signed K4 lost its unique alternate flat sector")
    signs = dict(tuple(getattr(alternates[0], "edge_signs", ())))
    _require(signs.get("A") == 1,
             "alternate flat sector does not pin the A+ edge")
    edges = tuple(
        row for row in tuple(getattr(context, "edges", ()))
        if getattr(row, "role", None) == "A"
    )
    _require(len(edges) == 1, "signed K4 lost its unique A edge")
    candidates = tuple(
        witness for sign, witness
        in tuple(getattr(edges[0], "signed_witnesses", ()))
        if sign == signs["A"]
    )
    _require(len(candidates) == 1 and type(candidates[0]) is TermWitness,
             "alternate signed K4 has no unique literal A+ witness")
    result = candidates[0]
    full_witness_class_payload(result)
    if exposed_a_plus is not None:
        _require(result == exposed_a_plus,
                 "exposed A+ disagrees with raw alternate signed K4")
    return result


def reconstruct_raw_handoff(
    *, source_terms: Sequence[object], signed_k4_context: object,
    z2_operations: Sequence[object], direct_expansion: object,
    r1_consumers: Sequence[object], charts: Sequence[object],
    exposed_a_plus: TermWitness | None = None,
    source_future_id: str | None = None,
    source_boundary_entries: Sequence[tuple[int, int]] = (),
    source_goal_pairs: Sequence[tuple[int, int]] = (),
    repair_operation: object | None = None,
    require_plan24_domain: bool = False,
) -> RawHandoff:
    raw_source = []
    for value in source_terms:
        witness = _literal_witness(value)
        owners = tuple(sorted(set(getattr(
            value, "owners", ("source:independent",),
        ))))
        _require(owners and all(type(row) is str and bool(row) for row in owners),
                 "raw source occurrence is ownerless")
        raw_source.append((witness, owners, str(getattr(value, "origin", ""))))
    raw_source.sort(key=lambda row: (
        _witness_sort_key(row[0]), row[1], row[2],
    ))
    source_occurrences = []
    for ordinal, (witness, owners, _origin) in enumerate(raw_source):
        payload = {
            "schema": "plan24_raw_source_occurrence_v1",
            "ordinal": ordinal, "witness": witness.to_data(),
            "owners": list(owners),
        }
        source_occurrences.append(RawSourceOccurrence(
            stable_digest(payload), witness, owners,
            witness.column in {*_PROTECTED_ANCHOR_COLUMNS,
                               _PROTECTED_M_COLUMN},
        ))
    source_occurrence_rows = tuple(source_occurrences)
    source_witnesses = tuple(row.witness for row in source_occurrence_rows)
    source_by_class = {
        full_witness_class_id(row): row for row in source_witnesses
    }
    _require(len(source_by_class) == len(source_witnesses),
             "source repeats a full-witness class")
    a_plus = _alternate_a_plus(signed_k4_context, exposed_a_plus)
    a_class = full_witness_class_id(a_plus)
    entrances = []
    producer_count = 0
    for value in z2_operations:
        operation = independent_operation(value)
        outputs = tuple(
            row for row in operation.produced_terms
            if full_witness_class_id(row) == a_class
        )
        if not outputs:
            continue
        _require(len(outputs) == 1,
                 "raw A producer has ambiguous A+ multiplicity")
        producer_count += 1
        missing = tuple(
            row for row in operation.required_terms
            if full_witness_class_id(row) not in source_by_class
        )
        if len(missing) != 1:
            continue
        _require(zero_sides(operation.required_terms, operation.produced_terms),
                 "one-hole A+ entrance is not an exact equality")
        cooutputs = tuple(
            row for row in operation.produced_terms if row is not outputs[0]
        )
        source_present = tuple(
            row for row in operation.required_terms
            if full_witness_class_id(row) in source_by_class
        )
        entrances.append(EntranceRow(
            operation.operation_id, operation.required_terms,
            operation.produced_terms, source_present,
            missing[0], outputs[0], cooutputs, operation.provenance_ids,
        ))
    entrance_rows = tuple(sorted(entrances,
                                 key=lambda row: row.operation_id))

    expansion = independent_operation(direct_expansion)
    _require(
        zero_sides(expansion.required_terms, expansion.produced_terms)
        and len(expansion.required_terms) == 1
        and full_witness_class_id(expansion.required_terms[0]) == a_class
        and len(expansion.produced_terms) == 2,
        "direct A+ expansion is not the exact one-to-two handoff",
    )
    chart_operations = tuple(independent_operation(row) for row in charts)
    chart_contracts = tuple(sorted(
        (_chart_resource_contract(row) for row in charts),
        key=lambda row: row.chart_id,
    ))
    _require(
        chart_operations
        and all(len(row.required_terms) == 1
                and zero_sides(row.required_terms, row.produced_terms)
                for row in chart_operations),
        "singleton-X chart shelf contains a non-singleton or nonexact row",
    )
    chart_required_classes = {
        full_witness_class_id(row.required_terms[0])
        for row in chart_operations
    }
    _require(len(chart_required_classes) == 1,
             "singleton charts disagree on the X+ full-witness class")
    x_class = next(iter(chart_required_classes))
    expansion_classes = Counter(
        full_witness_class_id(row) for row in expansion.produced_terms
    )
    _require(expansion_classes[x_class] == 1 and len(expansion_classes) == 2,
             "direct expansion does not expose one chart X+ and one R1-")
    r1_class = next(class_id for class_id in expansion_classes
                    if class_id != x_class)

    inverse = []
    noninverse = []
    expansion_required = _counter_rows(expansion.required_terms)
    expansion_produced = _counter_rows(expansion.produced_terms)
    for value in r1_consumers:
        operation = independent_operation(value)
        _require(zero_sides(operation.required_terms, operation.produced_terms),
                 "R1 consumer is not an exact equality")
        if (_counter_rows(operation.required_terms) == expansion_produced
                and _counter_rows(operation.produced_terms)
                == expansion_required):
            inverse.append(operation)
        else:
            _require(
                any(full_witness_class_id(row) == r1_class
                    for row in operation.required_terms),
                "noninverse R1 consumer does not consume the R1- class",
            )
            noninverse.append(operation)
    _require(len(inverse) == 1,
             "R1 shelf has no unique structural expansion inverse")
    repair = independent_operation(
        inverse[0] if repair_operation is None else repair_operation
    )
    _require(zero_sides(repair.required_terms, repair.produced_terms),
             "conditional repair operation is not an exact equality")
    boundary = _sparse_rows(source_boundary_entries, "raw source boundary")
    goals = _goal_rows(source_goal_pairs, "raw source goals")
    if source_future_id is None:
        source_future_id = stable_digest({
            "schema": "plan24_independent_anonymous_source_v1",
            "witness_ids": [row.term_sha256 for row in source_witnesses],
            "boundary_entries": [list(row) for row in boundary],
            "goal_pairs": [list(row) for row in goals],
        })
    _require(_valid_id(source_future_id),
             "raw source future has no stable identity")
    _require(
        tuple(row.chart_id for row in chart_contracts)
        == tuple(sorted(row.operation_id for row in chart_operations))
        and (not require_plan24_domain
             or all(row.leaves and row.resource_ids for row in chart_contracts)),
        "raw chart resource contracts do not cover the chart shelf",
    )
    payload = {
        "schema": "plan24_independent_raw_handoff_v1",
        "A_plus_class_id": a_class,
        "raw_A_producer_count": producer_count,
        "entrance_operation_ids": [row.operation_id for row in entrance_rows],
        "expansion_operation_id": expansion.operation_id,
        "X_plus_class_id": x_class, "R1_minus_class_id": r1_class,
        "noninverse_consumer_ids": sorted(row.operation_id for row in noninverse),
        "inverse_consumer_id": inverse[0].operation_id,
        "chart_ids": sorted(row.operation_id for row in chart_operations),
        "repair_operation_id": repair.operation_id,
        "repair_required_terms": [row.to_data() for row in repair.required_terms],
        "repair_produced_terms": [row.to_data() for row in repair.produced_terms],
        "source_future_id": source_future_id,
        "source_boundary_entries": [list(row) for row in boundary],
        "source_goal_pairs": [list(row) for row in goals],
        "chart_resource_contracts": [
            row.to_data() for row in chart_contracts
        ],
    }
    result = RawHandoff(
        a_plus, source_witnesses, source_occurrence_rows,
        producer_count, entrance_rows,
        expansion.operation_id,
        x_class, r1_class,
        tuple(sorted(row.operation_id for row in noninverse)),
        inverse[0].operation_id,
        tuple(sorted(row.operation_id for row in chart_operations)),
        source_future_id, boundary, goals, chart_contracts,
        expansion, tuple(sorted(
            (*noninverse, inverse[0]), key=lambda row: row.operation_id,
        )), tuple(sorted(
            chart_operations, key=lambda row: row.operation_id,
        )), repair,
        stable_digest(payload),
    )
    if require_plan24_domain:
        histogram = Counter(len(row.visible_cooutputs)
                            for row in result.entrances)
        _require(
            result.raw_a_producer_count == 15
            and len(result.entrances) == 7
            and histogram == Counter({0: 1, 1: 6})
            and len(result.noninverse_consumer_ids) == 3
            and len(result.chart_ids) == 4,
            "live Plan-24 handoff differs from 15/7/(1+6)/3/4",
        )
    return result


def _literal_counter_payload(
    values: Sequence[TermWitness],
) -> list[list[object]]:
    return [[key, count] for key, count in sorted(Counter(
        row.term_sha256 for row in values
    ).items())]


def _chart_resource_state(
    contract: ChartResourceContract, status: str,
) -> dict[str, object]:
    _require(status in {"available", "committed"},
             "independent chart resource status is unknown")
    payload = {
        "schema": "plan24_chart_resource_context_v1",
        "chart_item_id": contract.chart_id,
        "leaves": [row.to_data() for row in contract.leaves],
        "remaining_resource_ids": (
            list(contract.resource_ids) if status == "available" else []
        ),
        "used_resource_ids": (
            [] if status == "available" else list(contract.resource_ids)
        ),
        "transaction_status": status,
    }
    return {
        **payload, "resource_ids": list(contract.resource_ids),
        "resource_context_id": stable_digest(payload),
    }


def _producer_atomic_variant_rows(
    pair_id: str, consumer: IndependentOperation,
    chart: IndependentOperation, contract: ChartResourceContract,
) -> tuple[dict[str, object], ...]:
    """Rebuild every producer-format maximum matching and owner component."""

    endpoints = []
    endpoint_objects = []
    for role, operation in (("consumer", consumer), ("chart", chart)):
        for side, witnesses in (
            ("required", operation.required_terms),
            ("produced", operation.produced_terms),
        ):
            for ordinal, witness in enumerate(witnesses):
                payload = {
                    "schema": "plan24_cancellation_endpoint_v1",
                    "operation_id": operation.operation_id,
                    "operation_role": role, "side": side,
                    "ordinal": ordinal, "witness": witness.to_data(),
                    "witness_class_id": full_witness_class_id(witness),
                }
                endpoint_id = stable_digest(payload)
                endpoints.append({**payload, "endpoint_id": endpoint_id})
                endpoint_objects.append(_CancellationEndpoint(
                    endpoint_id, operation.operation_id, role, side,
                    ordinal, witness,
                ))
    endpoints.sort(key=lambda row: str(row["endpoint_id"]))
    endpoint_objects.sort(key=lambda row: row.endpoint_id)
    by_object = {row.endpoint_id: row for row in endpoint_objects}
    matchings = _maximum_cancellation_matchings(endpoint_objects)
    _require(matchings, "producer atomic variant shelf is empty")

    def exterior_ids(
        matching: Sequence[tuple[str, str]], side: str,
    ) -> tuple[str, ...]:
        paired = {row for edge in matching for row in edge}
        rows = [row for row in endpoint_objects
                if row.side == side and row.endpoint_id not in paired]
        rows.sort(key=lambda row: (
            row.witness.term_key, full_witness_class_id(row.witness),
            row.witness.term_sha256, row.endpoint_id,
        ))
        return tuple(row.endpoint_id for row in rows)

    first_required = exterior_ids(matchings[0], "required")
    first_produced = exterior_ids(matchings[0], "produced")
    required_terms = tuple(by_object[row].witness for row in first_required)
    produced_terms = tuple(by_object[row].witness for row in first_produced)
    normal_form_payload = {
        "schema": "plan24_atomic_external_counter_v1",
        "pair_id": pair_id,
        "required_literal_counter": _literal_counter_payload(required_terms),
        "produced_literal_counter": _literal_counter_payload(produced_terms),
        "required_class_counter": [list(row) for row in _counter_rows(
            required_terms
        )],
        "produced_class_counter": [list(row) for row in _counter_rows(
            produced_terms
        )],
    }
    normal_form_id = stable_digest(normal_form_payload)
    resource_before = _chart_resource_state(contract, "available")
    resource_after = _chart_resource_state(contract, "committed")
    variants = []
    for matching in matchings:
        required_ids = exterior_ids(matching, "required")
        produced_ids = exterior_ids(matching, "produced")
        _require(
            tuple(by_object[row].witness for row in required_ids)
            == required_terms
            and tuple(by_object[row].witness for row in produced_ids)
            == produced_terms,
            "producer atomic matchings disagree on the literal exterior",
        )
        edges = []
        for left_id, right_id in matching:
            left = by_object[left_id]
            right = by_object[right_id]
            adapter = None
            if left.side == right.side:
                kind = "same_side_opposite"
            else:
                required = left if left.side == "required" else right
                produced = left if left.side == "produced" else right
                if produced.witness == required.witness:
                    kind = "internal_exact"
                else:
                    signs = []
                    for source_factor, target_factor in zip(
                        produced.witness.factors, required.witness.factors,
                        strict=True,
                    ):
                        index = next(index for index, value
                                     in enumerate(source_factor) if value)
                        sign = (1 if source_factor[index]
                                == target_factor[index] else -1)
                        signs.append(sign)
                    adapter_payload = {
                        "schema": "plan24_gauge_adapter_v1",
                        "source_witness": produced.witness.to_data(),
                        "target_witness": required.witness.to_data(),
                        "factor_signs": signs,
                        "direction": [produced.witness.term_sha256,
                                      required.witness.term_sha256],
                    }
                    adapter = {
                        **adapter_payload,
                        "adapter_id": stable_digest(adapter_payload),
                    }
                    kind = "internal_gauge"
            edge_payload = {
                "schema": "plan24_cancellation_edge_v1",
                "left_endpoint_id": left_id,
                "right_endpoint_id": right_id,
                "kind": kind, "gauge_adapter": adapter,
            }
            edges.append({**edge_payload, "edge_id": stable_digest(edge_payload)})
        edges.sort(key=lambda row: str(row["edge_id"]))

        adjacency = {row.endpoint_id: set() for row in endpoint_objects}
        by_operation: dict[str, list[str]] = {}
        for row in endpoint_objects:
            by_operation.setdefault(row.operation_id, []).append(row.endpoint_id)
        for operation_ids in by_operation.values():
            for endpoint_id in operation_ids:
                adjacency[endpoint_id].update(
                    row for row in operation_ids if row != endpoint_id
                )
        for left_id, right_id in matching:
            adjacency[left_id].add(right_id)
            adjacency[right_id].add(left_id)
        components = []
        unseen = set(adjacency)
        owner_complete = True
        while unseen:
            stack = [min(unseen)]
            members = set()
            while stack:
                current = stack.pop()
                if current in members:
                    continue
                members.add(current)
                stack.extend(adjacency[current] - members)
            unseen -= members
            inputs = tuple(sorted(members & set(required_ids)))
            outputs = tuple(sorted(members & set(produced_ids)))
            owners = tuple(sorted(f"external:{row}" for row in inputs))
            if outputs and not inputs:
                owner_complete = False
            component_payload = {
                "schema": "plan24_owner_flow_component_v1",
                "endpoint_ids": sorted(members),
                "input_owner_bindings": [
                    [row, [f"external:{row}"]] for row in inputs
                ],
                "output_owner_bindings": (
                    [[row, list(owners)] for row in outputs] if owners else []
                ),
            }
            components.append({
                **component_payload,
                "component_id": stable_digest(component_payload),
            })
        components.sort(key=lambda row: str(row["component_id"]))
        obstructions = []
        if not required_terms:
            obstructions.append("empty_external_required_side")
        if not produced_terms:
            obstructions.append("empty_external_produced_side")
        for label, values in (
            ("required", required_terms), ("produced", produced_terms),
        ):
            if len({row.term_key for row in values}) != len(values):
                obstructions.append(f"repeated_{label}_term_key")
            if len({row.column for row in values}) != len(values):
                obstructions.append(f"repeated_{label}_column")
        if not owner_complete:
            obstructions.append("ownerless_external_output_component")
        obstruction_rows = sorted(set(obstructions))
        payload = {
            "schema": "plan24_atomic_variant_v1",
            "pair_id": pair_id, "normal_form_id": normal_form_id,
            "endpoints": endpoints, "cancellation_edges": edges,
            "external_required_endpoint_ids": list(required_ids),
            "external_produced_endpoint_ids": list(produced_ids),
            "owner_components": components,
            "resource_before": resource_before,
            "resource_after": resource_after,
            "pre_normalization_frontier": len(endpoints),
            "reduced_live_weight": len(required_terms) + len(produced_terms),
            "status": "obstructed" if obstruction_rows else "abstract",
            "obstruction_reasons": obstruction_rows,
            "exact_729_replay": True,
        }
        variants.append({
            **payload,
            "external_required_terms": [row.to_data()
                                         for row in required_terms],
            "external_produced_terms": [row.to_data()
                                         for row in produced_terms],
            "variant_id": stable_digest(payload),
        })
    return tuple(sorted(variants, key=lambda row: str(row["variant_id"])))


@dataclass(frozen=True, slots=True)
class IndependentAtomicPair:
    """One raw consumer/chart sum and its complete maximum matching count."""

    consumer_operation_id: str
    chart_operation_id: str
    counter: AtomicExternalCounter
    pair_key: str

    def summary(self) -> dict[str, object]:
        return {
            "consumer_operation_id": self.consumer_operation_id,
            "chart_operation_id": self.chart_operation_id,
            "raw_required_class_counts": [
                list(row) for row in self.counter.raw_required_class_counts
            ],
            "raw_produced_class_counts": [
                list(row) for row in self.counter.raw_produced_class_counts
            ],
            "required_class_counts": [
                list(row) for row in self.counter.required_class_counts
            ],
            "produced_class_counts": [
                list(row) for row in self.counter.produced_class_counts
            ],
            "canceled_class_counts": [
                list(row) for row in self.counter.canceled_class_counts
            ],
            "literal_cancellation_matching_count": (
                self.counter.cancellation_pairing_count
            ),
            "exact_729_replay": self.counter.exact_729_replay,
            "pair_key": self.pair_key,
        }


@dataclass(frozen=True, slots=True)
class IndependentDirectAlgebra:
    atomic_pairs: tuple[IndependentAtomicPair, ...]
    inverse_x_multiplicities: tuple[tuple[str, int], ...]
    arm_count: int
    algebra_id: str

    def summary(self) -> dict[str, object]:
        pair_count = len(self.atomic_pairs)
        return {
            "atomic_pairs": [row.summary() for row in self.atomic_pairs],
            "atomic_pair_count": pair_count,
            "literal_cancellation_matching_count": sum(
                row.counter.cancellation_pairing_count
                for row in self.atomic_pairs
            ),
            "ordered_mode_count": 2 * pair_count,
            "atomic_mode_count": pair_count,
            "abstract_mode_count": 3 * pair_count,
            "sequential_direct_trial_count": 2 * pair_count * self.arm_count,
            "atomic_direct_trial_count": pair_count * self.arm_count,
            "direct_logical_trial_count": 3 * pair_count * self.arm_count,
            "inverse_x_multiplicities": [
                list(row) for row in self.inverse_x_multiplicities
            ],
            "mode_expanded_inverse_control_count": (
                len(self.inverse_x_multiplicities) * 3 * self.arm_count
            ),
            "algebra_id": self.algebra_id,
        }


def _atomic_pair_row(
    consumer: IndependentOperation, chart: IndependentOperation,
) -> IndependentAtomicPair:
    counter = compose_atomic_counter(consumer, chart)
    payload = {
        "schema": "plan24_independent_atomic_pair_v1",
        "consumer_operation_id": consumer.operation_id,
        "chart_operation_id": chart.operation_id,
        "raw_required_class_counts": [
            list(row) for row in counter.raw_required_class_counts
        ],
        "raw_produced_class_counts": [
            list(row) for row in counter.raw_produced_class_counts
        ],
        "required_class_counts": [
            list(row) for row in counter.required_class_counts
        ],
        "produced_class_counts": [
            list(row) for row in counter.produced_class_counts
        ],
        "canceled_class_counts": [
            list(row) for row in counter.canceled_class_counts
        ],
        "literal_cancellation_matching_count": (
            counter.cancellation_pairing_count
        ),
    }
    return IndependentAtomicPair(
        consumer.operation_id, chart.operation_id, counter,
        stable_digest(payload),
    )


def reconstruct_direct_algebra(
    *, handoff: RawHandoff, r1_consumers: Sequence[object],
    charts: Sequence[object], direct_expansion: object,
) -> IndependentDirectAlgebra:
    """Rebuild 12 atomic counters, matching counts, and inverse controls."""

    consumers = tuple(independent_operation(row) for row in r1_consumers)
    chart_rows = tuple(independent_operation(row) for row in charts)
    by_consumer = {row.operation_id: row for row in consumers}
    by_chart = {row.operation_id: row for row in chart_rows}
    _require(
        len(by_consumer) == len(consumers)
        and len(by_chart) == len(chart_rows)
        and set(handoff.noninverse_consumer_ids) <= set(by_consumer)
        and handoff.inverse_consumer_id in by_consumer
        and set(handoff.chart_ids) == set(by_chart),
        "raw direct algebra disagrees with the reconstructed handoff IDs",
    )
    pairs = tuple(sorted((
        _atomic_pair_row(by_consumer[consumer_id], by_chart[chart_id])
        for consumer_id in handoff.noninverse_consumer_ids
        for chart_id in handoff.chart_ids
    ), key=lambda row: (
        row.consumer_operation_id, row.chart_operation_id,
    )))
    _require(
        len(pairs) == 12 and len({row.pair_key for row in pairs}) == 12
        and all(row.counter.exact_729_replay
                and row.counter.cancellation_pairing_count > 0
                for row in pairs),
        "raw direct algebra lost an atomic pair or cancellation matching",
    )

    expansion = independent_operation(direct_expansion)
    _require(
        len(expansion.produced_terms) == 2
        and handoff.x_plus_class_id in dict(
            _counter_rows(expansion.produced_terms)
        ),
        "direct expansion lost its X+ endpoint",
    )
    inverse = by_consumer[handoff.inverse_consumer_id]
    inverse_counts = []
    for chart_id in handoff.chart_ids:
        chart = by_chart[chart_id]
        required = Counter(full_witness_class_id(row) for row in (
            inverse.required_terms + chart.required_terms
        ))
        produced = Counter(full_witness_class_id(row) for row in (
            inverse.produced_terms + chart.produced_terms
        ))
        retained_x = max(
            0, required[handoff.x_plus_class_id]
            - produced[handoff.x_plus_class_id],
        )
        _require(retained_x == 2,
                 "inverse/chart control no longer retains two required X copies")
        inverse_counts.append((chart_id, retained_x))
    inverse_rows = tuple(sorted(inverse_counts))
    payload = {
        "schema": "plan24_independent_direct_algebra_v1",
        "pair_keys": [row.pair_key for row in pairs],
        "inverse_x_multiplicities": [list(row) for row in inverse_rows],
        "arm_count": len(handoff.entrances),
    }
    result = IndependentDirectAlgebra(
        pairs, inverse_rows, len(handoff.entrances), stable_digest(payload),
    )
    summary = result.summary()
    _require(
        summary["direct_logical_trial_count"] == 252
        and summary["mode_expanded_inverse_control_count"] == 84,
        "direct/inverse enumeration differs from 252/84",
    )
    return result


def compact_service_summary(value: ServiceQuotient) -> dict[str, object]:
    """Return the census and streaming ID commitments, not 103k raw IDs."""

    adaptation_ids = tuple(row.adaptation_id for row in value.adaptations)
    service_ids = tuple(row.service_id for row in value.services)
    return {
        "raw_source_counts": [list(row) for row in value.raw_source_counts],
        "raw_source_count": sum(count for _kind, count in value.raw_source_counts),
        "oriented_adaptation_count": len(value.adaptations),
        "coordinate_executable_adaptation_count": sum(
            row.coordinate_executable for row in value.adaptations
        ),
        "coordinate_blocked_adaptation_count": sum(
            not row.coordinate_executable for row in value.adaptations
        ),
        "service_count": len(value.services),
        "adaptation_ids_digest": stable_digest({
            "schema": "plan24_independent_adaptation_ids_v1",
            "ids": list(adaptation_ids),
        }),
        "service_ids_digest": stable_digest({
            "schema": "plan24_independent_service_ids_v1",
            "ids": list(service_ids),
        }),
        "raw_shape_histogram": dict(value.raw_shape_histogram),
        "reduced_shape_histogram": dict(value.reduced_shape_histogram),
        "quotient_id": value.quotient_id,
    }


def compare_handoff_payload(
    independent: RawHandoff, producer: Mapping[str, object],
) -> dict[str, object]:
    expected = independent.summary()
    supplied = producer.get("independent_handoff", producer)
    _require(isinstance(supplied, Mapping) and dict(supplied) == expected,
             "producer handoff payload differs from raw reconstruction")
    return expected


def compare_service_payload(
    independent: ServiceQuotient, producer: Mapping[str, object],
) -> dict[str, object]:
    expected = independent.summary()
    supplied = producer.get("independent_service_quotient", producer)
    _require(isinstance(supplied, Mapping) and dict(supplied) == expected,
             "producer service payload differs from raw reconstruction")
    return expected


# ``independent_evidence`` is a neutral JSON boundary.  It contains no
# producer record objects and no booleans which the checker treats as proof:
#
#   schema, raw_handoff, raw_direct_algebra, raw_service_quotient,
#   diagnostics={literal 7/21/35/84 observational atlas,...},
#   direct={pairs,outcomes,counts,digest},
#   residual={rows,interface_maps,frontier_ids,counts,digest},
#   schedule={candidate_sets,causal_seams,manifest,result_runs,cursor,
#             counts,digest}
#            or null after a direct success,
#   decision={code,...}, evidence_sha256.
#
# Witness-ID arrays are literal multisets (duplicates matter).  Schedule
# Candidate sets are factored from an all-six causal-seam ledger.  Only rows
# whose reachability follows from the first failed stage expand into schedule
# descriptors; mode-illegal and causally blocked seams remain explicit.


def _mapping(value: object, label: str) -> Mapping[str, object]:
    _require(isinstance(value, Mapping), f"{label} is not a mapping")
    return value


def _rows(value: object, label: str) -> tuple[Mapping[str, object], ...]:
    _require(type(value) in {tuple, list}, f"{label} is not an array")
    result = tuple(_mapping(row, label) for row in value)
    return result


def _id_rows(
    value: object, label: str, *, unique: bool,
) -> tuple[str, ...]:
    _require(type(value) in {tuple, list}, f"{label} is not an array")
    rows = tuple(value)
    _require(
        rows == tuple(sorted(rows))
        and (not unique or len(rows) == len(set(rows)))
        and all(_valid_id(row) for row in rows),
        f"{label} is malformed, noncanonical, or loses multiplicity",
    )
    return rows  # type: ignore[return-value]


def _id_pair_rows(
    value: object, label: str,
) -> tuple[tuple[str, str], ...]:
    """Decode a canonical shelf of unordered pairs of opaque IDs."""

    _require(type(value) in {tuple, list}, f"{label} is not an array")
    result: list[tuple[str, str]] = []
    for raw_pair in value:  # type: ignore[union-attr]
        _require(
            type(raw_pair) in {tuple, list} and len(raw_pair) == 2,
            f"{label} contains a non-pair row",
        )
        pair = tuple(raw_pair)
        _require(
            all(_valid_id(row) for row in pair)
            and pair[0] != pair[1]
            and pair == tuple(sorted(pair)),
            f"{label} contains a malformed or noncanonical pair",
        )
        result.append(pair)  # type: ignore[arg-type]
    rows = tuple(result)
    _require(
        rows == tuple(sorted(rows)) and len(rows) == len(set(rows)),
        f"{label} is unsorted or repeats a pair",
    )
    return rows


def _label_rows(value: object, label: str) -> tuple[str, ...]:
    _require(type(value) in {tuple, list}, f"{label} is not an array")
    rows = tuple(value)
    _require(
        rows == tuple(sorted(set(rows)))
        and all(type(row) is str and bool(row) for row in rows),
        f"{label} is duplicated or noncanonical",
    )
    return rows  # type: ignore[return-value]


def _ordered_labels(value: object, label: str) -> tuple[str, ...]:
    _require(type(value) in {tuple, list}, f"{label} is not an array")
    rows = tuple(value)
    _require(
        len(rows) == len(set(rows))
        and all(type(row) is str and bool(row) for row in rows),
        f"{label} is duplicated or malformed",
    )
    return rows  # type: ignore[return-value]


def _string_sequence(value: object, label: str) -> tuple[str, ...]:
    _require(type(value) in {tuple, list}, f"{label} is not an array")
    rows = tuple(value)
    _require(all(type(row) is str and bool(row) for row in rows),
             f"{label} is malformed")
    return rows  # type: ignore[return-value]


def _id_sequence(value: object, label: str) -> tuple[str, ...]:
    rows = _string_sequence(value, label)
    _require(all(_valid_id(row) for row in rows), f"{label} has a bad ID")
    return rows


def _expected_remaining_roles(mode: str, failing_stage: str) -> tuple[str, ...]:
    if failing_stage == "prefix_context_admissibility":
        sequence = (
            ("atomic_R1_X",) if mode == "atomic" else
            ("R1_consumer", "X_chart") if mode == "R_then_X" else
            ("X_chart", "R1_consumer")
        )
        return (
            "prefix_context_admissibility", *sequence,
            "conditional_repair_preflight",
        )
    if failing_stage == "conditional_repair_preflight":
        return ("conditional_repair_preflight",)
    if failing_stage == "pair_interface_clearance":
        return ("pair_interface_clearance", "conditional_repair_preflight")
    if mode == "atomic":
        _require(failing_stage == "atomic_R1_X",
                 "atomic outcome names an impossible failing stage")
        return ("atomic_R1_X", "conditional_repair_preflight")
    sequence = (
        ("R1_consumer", "X_chart") if mode == "R_then_X"
        else ("X_chart", "R1_consumer")
    )
    _require(failing_stage in sequence,
             "ordered outcome names an impossible failing stage")
    return sequence[sequence.index(failing_stage):] + (
        "conditional_repair_preflight",
    )


def _class_counter_payload(
    value: object, label: str,
) -> tuple[tuple[str, int], ...]:
    _require(type(value) in {tuple, list}, f"{label} is not an array")
    rows = tuple(tuple(row) for row in value)
    _require(
        rows == tuple(sorted(rows))
        and len({row[0] for row in rows}) == len(rows)
        and all(len(row) == 2 and _valid_id(row[0])
                and type(row[1]) is int and row[1] > 0 for row in rows),
        f"{label} is not a canonical positive counter",
    )
    return rows  # type: ignore[return-value]


def _stream_digest(schema: str, rows: Iterable[Mapping[str, object]]) -> str:
    digest = hashlib.sha256()
    digest.update(schema.encode("utf-8"))
    digest.update(b"\n")
    for row in rows:
        digest.update(json.dumps(
            dict(row), sort_keys=True, separators=(",", ":"),
        ).encode("utf-8"))
        digest.update(b"\n")
    return digest.hexdigest()


def _counter_leq(left: Sequence[str], right: Sequence[str]) -> bool:
    left_counts = Counter(left)
    right_counts = Counter(right)
    return all(count <= right_counts[key]
               for key, count in left_counts.items())


def _normalize_witness_registry(
    value: object, label: str,
) -> tuple[list[dict[str, object]], dict[str, TermWitness]]:
    by_id: dict[str, TermWitness] = {}
    normalized = []
    for raw in _rows(value, label):
        witness = _literal_witness(raw)
        _require(witness.term_sha256 not in by_id,
                 f"{label} repeats one literal witness")
        by_id[witness.term_sha256] = witness
        normalized.append(witness.to_data())
    normalized.sort(key=lambda row: str(row["term_sha256"]))
    _require(list(value) == normalized, f"{label} is noncanonical")
    return normalized, by_id


def _sparse_rows(value: object, label: str) -> Sparse:
    _require(type(value) in {tuple, list}, f"{label} is not an array")
    rows = tuple(tuple(row) for row in value)
    _require(
        all(len(row) == 2 and type(row[0]) is int
            and type(row[1]) is int and row[1] != 0 for row in rows),
        f"{label} has a malformed coefficient",
    )
    normalized = add_sparse(rows)
    _require(rows == normalized, f"{label} is noncanonical")
    return normalized


def _goal_rows(value: object, label: str) -> tuple[tuple[int, int], ...]:
    _require(type(value) in {tuple, list}, f"{label} is not an array")
    rows = tuple(tuple(row) for row in value)
    _require(
        rows == tuple(sorted(set(rows)))
        and all(len(row) == 2 and all(type(cell) is int and cell >= 0
                                     for cell in row) for row in rows),
        f"{label} is malformed or noncanonical",
    )
    return rows  # type: ignore[return-value]


def _normalize_occurrence_rows(
    value: object, witnesses: Mapping[str, TermWitness], label: str,
) -> tuple[list[dict[str, object]], dict[str, dict[str, object]]]:
    normalized = []
    by_id: dict[str, dict[str, object]] = {}
    for raw in _rows(value, label):
        protected = raw.get("protected")
        literal = {key: item for key, item in raw.items()
                   if key != "protected"}
        occurrence, witness = _normalize_relative_occurrence(literal, label)
        occurrence_id = occurrence["occurrence_id"]
        witness_id = witness.term_sha256
        protected = raw.get("protected")
        _require(
            _valid_id(occurrence_id) and occurrence_id not in by_id
            and witness_id in witnesses and witnesses[witness_id] == witness
            and type(protected) is bool
            and protected is (witness.column in {
                *_PROTECTED_ANCHOR_COLUMNS, _PROTECTED_M_COLUMN,
            }),
            f"{label} loses a witness, owner, origin, or occurrence ID",
        )
        row = {**occurrence, "protected": protected}
        normalized.append(row)
        by_id[str(occurrence_id)] = {**row, "witness_id": witness_id}
    normalized.sort(key=lambda row: str(row["occurrence_id"]))
    _require(list(value) == normalized, f"{label} is noncanonical")
    return normalized, by_id


def _relative_occurrence_row(
    *, witness: TermWitness, owners: Sequence[str], origin: str,
    operation_id: str | None, provenance_ids: Sequence[str],
    instance_ordinal: int,
) -> dict[str, object]:
    """Construct the independently replayed payload-bound occurrence row."""

    payload = {
        "schema": "plan24_relative_occurrence_v1",
        "instance_ordinal": instance_ordinal,
        "witness": witness.to_data(),
        "witness_class_id": full_witness_class_id(witness),
        "owners": list(tuple(sorted(set(owners)))), "origin": origin,
        "operation_id": operation_id,
        "provenance_ids": list(tuple(sorted(set(provenance_ids)))),
    }
    occurrence_id = stable_digest(payload)
    return {
        **payload, "occurrence_id": occurrence_id,
        "protected": witness.column in {
            *_PROTECTED_ANCHOR_COLUMNS, _PROTECTED_M_COLUMN,
        },
    }


def _expected_arm_prestate(
    *, cut_id: str, handoff: RawHandoff,
    raw_handoff: Mapping[str, object],
) -> tuple[list[dict[str, object]], str, tuple[str, ...]]:
    """Replay named source -> relative entrance -> direct A expansion.

    This is deliberately reconstructed from the raw literal source and cut,
    rather than accepting the producer's occurrence/owner/provenance labels.
    """

    entrance_by_cut = raw_handoff.get("entrance_by_cut")
    source_by_id = raw_handoff.get("source_by_id")
    _require(isinstance(entrance_by_cut, Mapping)
             and isinstance(source_by_id, Mapping)
             and cut_id in entrance_by_cut,
             "direct prestate has no grounded raw entrance")
    entrance = entrance_by_cut[cut_id]
    _require(isinstance(entrance, Mapping),
             "grounded entrance is not a mapping")
    operation_id = str(entrance["operation_id"])
    formal_owner = f"formal-hole:{cut_id}"

    # Match the actual source bindings to the literal entrance requirements.
    # The missing formal witness is not live and therefore never selected.
    missing = _literal_witness(entrance["missing_witness"])
    pending_required = list(_canonical_multiset(
        _literal_witness(row) for row in entrance["required_terms"]
        if _literal_witness(row) != missing
    ))
    consumed_source_ids = set()
    consumed_owners = {formal_owner}
    adapter_ids = []
    for binding in entrance["source_present"]:
        _require(isinstance(binding, Mapping),
                 "raw source-present row is not a mapping")
        actual = _literal_witness(binding["witness"])
        index = next((index for index, wanted in enumerate(pending_required)
                      if wanted == actual), None)
        if index is None:
            actual_class = full_witness_class_id(actual)
            index = next((index for index, wanted in enumerate(pending_required)
                          if full_witness_class_id(wanted) == actual_class), None)
        _require(index is not None,
                 "raw entrance source binding cannot satisfy its literal side")
        wanted = pending_required.pop(index)
        adapter = _producer_gauge_adapter_id(actual, wanted)
        if adapter is not None:
            adapter_ids.append(adapter)
        source_id = str(binding["source_occurrence_id"])
        _require(source_id in source_by_id,
                 "raw entrance consumes an unknown source occurrence")
        consumed_source_ids.add(source_id)
        consumed_owners.update(tuple(binding["owners"]))
    _require(not pending_required,
             "raw entrance source bindings do not cover its live side")

    staged: list[tuple[
        TermWitness, tuple[str, ...], str, str | None, tuple[str, ...]
    ]] = []
    for source_id, row in source_by_id.items():
        if source_id not in consumed_source_ids:
            _require(isinstance(row, Mapping),
                     "raw source occurrence is not a mapping")
            staged.append((
                _literal_witness(row["witness"]), tuple(row["owners"]),
                "named_source", None, (),
            ))

    cut_provenance = tuple(sorted({
        cut_id, operation_id, *tuple(entrance["provenance_ids"]),
        *adapter_ids,
    }))
    a_plus = _literal_witness(entrance["a_plus_witness"])
    a_class = full_witness_class_id(a_plus)
    entrance_outputs = _canonical_multiset(
        _literal_witness(row) for row in entrance["produced_terms"]
    )
    a_outputs = tuple(row for row in entrance_outputs
                      if full_witness_class_id(row) == a_class)
    _require(len(a_outputs) == 1,
             "raw entrance does not have one independently identified A+")
    entrance_owners = tuple(sorted(consumed_owners))
    for witness in entrance_outputs:
        staged.append((
            witness, entrance_owners,
            "formal_arm" if witness == a_outputs[0] else "arm_cooutput",
            operation_id, cut_provenance,
        ))

    expansion = handoff.expansion_operation
    a_index = next((index for index, row in enumerate(staged)
                    if row[0] == expansion.required_terms[0]), None)
    if a_index is None:
        required_class = full_witness_class_id(expansion.required_terms[0])
        a_index = next((index for index, row in enumerate(staged)
                        if full_witness_class_id(row[0]) == required_class), None)
    _require(a_index is not None,
             "direct expansion has no live A occurrence")
    a_row = staged.pop(a_index)
    direct_adapter = _producer_gauge_adapter_id(
        a_row[0], expansion.required_terms[0],
    )
    if direct_adapter is not None:
        adapter_ids.append(direct_adapter)
    direct_provenance = tuple(sorted({
        *expansion.provenance_ids, *adapter_ids,
    }))
    for witness in expansion.produced_terms:
        staged.append((
            witness, a_row[1], "A_expansion", expansion.operation_id,
            direct_provenance,
        ))

    staged.sort(key=lambda row: (
        row[0].term_key, full_witness_class_id(row[0]), row[0].term_sha256,
        row[2], "" if row[3] is None else row[3], row[1], row[4],
    ))
    ordinals: Counter[str] = Counter()
    rows = []
    for witness, owners, origin, source_operation_id, provenance in staged:
        witness_class = full_witness_class_id(witness)
        ordinal = ordinals[witness_class]
        ordinals[witness_class] += 1
        rows.append(_relative_occurrence_row(
            witness=witness, owners=owners, origin=origin,
            operation_id=source_operation_id,
            provenance_ids=provenance, instance_ordinal=ordinal,
        ))
    rows.sort(key=lambda row: str(row["occurrence_id"]))
    return rows, formal_owner, cut_provenance


def _expected_formal_obligation(
    *, cut_id: str, entrance: Mapping[str, object],
    formal_owner: str, provenance: Sequence[str],
) -> dict[str, object]:
    witness = _literal_witness(entrance["missing_witness"])
    payload = {
        "schema": "plan24_formal_obligation_v1",
        "witness": witness.to_data(),
        "witness_class_id": full_witness_class_id(witness),
        "formal_owner_id": formal_owner, "cut_id": cut_id,
        "entrance_operation_id": entrance["operation_id"],
        "provenance_ids": list(tuple(sorted(set(provenance)))),
        "live": False,
    }
    return {**payload, "obligation_id": stable_digest(payload)}


def _public_relative_rows(
    rows: Sequence[Mapping[str, object]],
) -> list[dict[str, object]]:
    result = [{key: value for key, value in row.items()
               if key != "protected"} for row in rows]
    result.sort(key=lambda row: (
        _witness_sort_key(_literal_witness(row["witness"])),
        int(row["instance_ordinal"]), str(row["occurrence_id"]),
    ))
    return result


def _expected_prefix_admissibilities(
    handoff: RawHandoff, raw_handoff: Mapping[str, object],
) -> list[dict[str, object]]:
    """Rebuild the exact protected source/post delta for every raw cut."""

    entrance_by_cut = raw_handoff.get("entrance_by_cut")
    source_by_id = raw_handoff.get("source_by_id")
    _require(isinstance(entrance_by_cut, Mapping)
             and isinstance(source_by_id, Mapping),
             "prefix admissibility lost the raw source/cut maps")
    protected_columns = set(_PROTECTED_ANCHOR_COLUMNS) | {
        _PROTECTED_M_COLUMN,
    }

    def protected_bindings(
        rows: Iterable[Mapping[str, object]],
    ) -> tuple[dict[int, dict[str, object]], list[dict[str, object]]]:
        by_column: dict[int, dict[str, object]] = {}
        for row in rows:
            witness = _literal_witness(row["witness"])
            if witness.column not in protected_columns:
                continue
            _require(witness.column not in by_column,
                     "prefix protected column has multiple occurrences")
            by_column[witness.column] = {
                "witness": witness.to_data(),
                "owners": list(_label_rows(
                    row["owners"], "prefix protected owners",
                )),
            }
        return by_column, [by_column[column] for column in sorted(by_column)]

    source_map, source_rows = protected_bindings(source_by_id.values())
    output = []
    for cut_id in sorted(str(row) for row in entrance_by_cut):
        entrance = entrance_by_cut[cut_id]
        _require(isinstance(entrance, Mapping),
                 "prefix admissibility has a malformed entrance")
        expected_pre, formal_owner, provenance = _expected_arm_prestate(
            cut_id=cut_id, handoff=handoff, raw_handoff=raw_handoff,
        )
        public_pre = _public_relative_rows(expected_pre)
        post_map, post_rows = protected_bindings(public_pre)
        changed = tuple(sorted(
            column for column in set(source_map) | set(post_map)
            if source_map.get(column) != post_map.get(column)
        ))
        _require(not (set(changed) & set(_PROTECTED_ANCHOR_COLUMNS)),
                 "prefix entrance changes a sealed anchor")
        if changed:
            _require(
                changed == (_PROTECTED_M_COLUMN,)
                and _PROTECTED_M_COLUMN in source_map
                and _PROTECTED_M_COLUMN not in post_map,
                "prefix protected delta is not the known m consumption",
            )
            status = "context_blocked"
            reason = "protected_m_consumed_by_entrance"
        else:
            status = "admissible"
            reason = "ready"
        formal = _expected_formal_obligation(
            cut_id=cut_id, entrance=entrance,
            formal_owner=formal_owner, provenance=provenance,
        )
        source_count = len(handoff.source_occurrences)
        source_binding_count = len(entrance["source_present"])
        entrance_output_count = len(entrance["produced_terms"])
        state_payload = {
            "schema": "plan24_relative_post_expansion_state_v1",
            "arm_id": cut_id,
            "source_future_id": handoff.source_future_id,
            "live_occurrences": public_pre,
            "formal_obligation": formal,
            "source_tensor_entries": [
                list(row) for row in term_sum(handoff.source_witnesses)
            ],
            "conditional_tensor_entries": [list(row) for row in term_sum(
                tuple(_literal_witness(item["witness"])
                      for item in public_pre)
            )],
            "boundary_entries": [
                list(row) for row in handoff.source_boundary_entries
            ],
            "goal_pairs": [list(row) for row in handoff.source_goal_pairs],
            "remaining_resource_ids": [], "used_resource_ids": [],
            "path_ids": [
                entrance["operation_id"],
                handoff.expansion_operation.operation_id,
            ],
            "step_kinds": ["relative", "macro"],
            "step_roles": [
                "formal_A_entrance", "direct_A_expansion",
            ],
            "peak_weight": max(
                source_count,
                source_count - source_binding_count + entrance_output_count,
                source_count - source_binding_count + entrance_output_count - 1
                + len(handoff.expansion_operation.produced_terms),
            ),
            "formal_obligation_is_live": False,
        }
        payload = {
            "schema": "plan24_prefix_admissibility_v1",
            "arm_id": cut_id,
            "prefix_state_id": stable_digest(state_payload),
            "entrance_operation_id": entrance["operation_id"],
            "source_protected_bindings": source_rows,
            "post_protected_bindings": post_rows,
            "changed_protected_columns": list(changed),
            "status": status, "reason": reason,
        }
        output.append({
            **payload, "admissibility_id": stable_digest(payload),
        })
    output.sort(key=lambda row: str(row["arm_id"]))
    return output


_RELATIVE_ORIGINS = frozenset({
    "named_source", "formal_arm", "A_expansion", "arm_cooutput",
    "R1_consumer", "X_chart", "atomic_R1_X", "inherited_service",
    "fixed_repair",
})


def _normalize_relative_occurrence(
    value: object, label: str,
) -> tuple[dict[str, object], TermWitness]:
    raw = _mapping(value, label)
    witness = _literal_witness(_mapping(raw.get("witness"), f"{label} witness"))
    owners = _label_rows(raw.get("owners"), f"{label} owners")
    provenance = _id_rows(
        raw.get("provenance_ids"), f"{label} provenance", unique=True,
    )
    ordinal = raw.get("instance_ordinal")
    origin = raw.get("origin")
    operation_id = raw.get("operation_id")
    payload = {
        "schema": "plan24_relative_occurrence_v1",
        "instance_ordinal": ordinal, "witness": witness.to_data(),
        "witness_class_id": full_witness_class_id(witness),
        "owners": list(owners), "origin": origin,
        "operation_id": operation_id, "provenance_ids": list(provenance),
    }
    _require(
        type(ordinal) is int and ordinal >= 0 and bool(owners)
        and origin in _RELATIVE_ORIGINS
        and (operation_id is None and origin == "named_source"
             or _valid_id(operation_id))
        and raw.get("occurrence_id") == stable_digest(payload),
        f"{label} is not a payload-bound literal occurrence",
    )
    normalized = {**payload, "occurrence_id": raw.get("occurrence_id")}
    _require(dict(raw) == normalized, f"{label} carries unchecked fields")
    return normalized, witness


def _normalize_formal_obligation(
    value: object, label: str,
) -> tuple[dict[str, object], TermWitness]:
    raw = _mapping(value, label)
    witness = _literal_witness(_mapping(raw.get("witness"), f"{label} witness"))
    provenance = _id_rows(
        raw.get("provenance_ids"), f"{label} provenance", unique=True,
    )
    payload = {
        "schema": "plan24_formal_obligation_v1",
        "witness": witness.to_data(),
        "witness_class_id": full_witness_class_id(witness),
        "formal_owner_id": raw.get("formal_owner_id"),
        "cut_id": raw.get("cut_id"),
        "entrance_operation_id": raw.get("entrance_operation_id"),
        "provenance_ids": list(provenance), "live": False,
    }
    _require(
        type(payload["formal_owner_id"]) is str
        and bool(payload["formal_owner_id"])
        and _valid_id(payload["cut_id"])
        and _valid_id(payload["entrance_operation_id"])
        and provenance
        and raw.get("obligation_id") == stable_digest(payload),
        f"{label} is not a payload-bound non-live obligation",
    )
    normalized = {**payload, "obligation_id": raw.get("obligation_id")}
    _require(dict(raw) == normalized, f"{label} carries unchecked fields")
    return normalized, witness


def _normalize_relative_state(
    value: object, label: str,
) -> tuple[dict[str, object], dict[str, tuple[dict[str, object], TermWitness]]]:
    raw = _mapping(value, label)
    occurrences = [
        _normalize_relative_occurrence(row, f"{label} occurrence")
        for row in _rows(raw.get("live_occurrences"), f"{label} occurrences")
    ]
    occurrences.sort(key=lambda item: (
        _witness_sort_key(item[1]), int(item[0]["instance_ordinal"]),
        str(item[0]["occurrence_id"]),
    ))
    occurrence_rows = [row for row, _witness in occurrences]
    _require(
        list(raw.get("live_occurrences", ())) == occurrence_rows
        and len({row["occurrence_id"] for row in occurrence_rows})
        == len(occurrence_rows),
        f"{label} occurrence registry is noncanonical",
    )
    formal, formal_witness = _normalize_formal_obligation(
        raw.get("formal_obligation"), f"{label} formal obligation",
    )
    source = _sparse_rows(raw.get("source_tensor_entries"), f"{label} source")
    conditional = _sparse_rows(
        raw.get("conditional_tensor_entries"), f"{label} conditional",
    )
    boundary = _sparse_rows(raw.get("boundary_entries"), f"{label} boundary")
    goals = _goal_rows(raw.get("goal_pairs"), f"{label} goals")
    remaining = _label_rows(
        raw.get("remaining_resource_ids"), f"{label} remaining resources",
    )
    used = _label_rows(raw.get("used_resource_ids"), f"{label} used resources")
    paths = _id_sequence(raw.get("path_ids"), f"{label} path IDs")
    kinds = _string_sequence(raw.get("step_kinds"), f"{label} step kinds")
    roles = _string_sequence(raw.get("step_roles"), f"{label} step roles")
    live_witnesses = tuple(witness for _row, witness in occurrences)
    collisions = tuple(sorted(
        column for column, count in Counter(
            row.column for row in live_witnesses
        ).items() if count > 1
    ))
    payload = {
        "schema": "plan24_relative_post_expansion_state_v1",
        "arm_id": raw.get("arm_id"),
        "source_future_id": raw.get("source_future_id"),
        "live_occurrences": occurrence_rows,
        "formal_obligation": formal,
        "source_tensor_entries": [list(row) for row in source],
        "conditional_tensor_entries": [list(row) for row in conditional],
        "boundary_entries": [list(row) for row in boundary],
        "goal_pairs": [list(row) for row in goals],
        "remaining_resource_ids": list(remaining),
        "used_resource_ids": list(used),
        "path_ids": list(paths), "step_kinds": list(kinds),
        "step_roles": list(roles), "peak_weight": raw.get("peak_weight"),
        "formal_obligation_is_live": False,
    }
    _require(
        _valid_id(payload["arm_id"]) and _valid_id(payload["source_future_id"])
        and formal["cut_id"] == payload["arm_id"]
        and all(full_witness_class_id(row) != full_witness_class_id(formal_witness)
                for row in live_witnesses)
        and term_sum(live_witnesses) == conditional
        and add_sparse(source, formal_witness.entries) == conditional
        and not (set(remaining) & set(used))
        and len(paths) == len(kinds) == len(roles)
        and roles.count("formal_A_entrance") == 1
        and roles.count("direct_A_expansion") == 1
        and roles.index("formal_A_entrance") < roles.index("direct_A_expansion")
        and type(payload["peak_weight"]) is int
        and len(occurrences) <= int(payload["peak_weight"]) <= 32
        and not collisions
        and raw.get("weight") == len(occurrences)
        and raw.get("collision_columns") == []
        and raw.get("state_id") == stable_digest(payload),
        f"{label} violates its literal state/formal/resource invariant",
    )
    normalized = {
        **payload, "weight": len(occurrences), "collision_columns": [],
        "state_id": raw.get("state_id"),
    }
    _require(dict(raw) == normalized, f"{label} carries unchecked fields")
    by_id = {
        str(row["occurrence_id"]): (row, witness)
        for row, witness in occurrences
    }
    return normalized, by_id


def _normalize_chart_resource_context(
    value: object, contract: ChartResourceContract, label: str,
) -> dict[str, object] | None:
    if value is None:
        return None
    raw = _mapping(value, label)
    status = raw.get("transaction_status")
    _require(status in {"available", "committed", "blocked"},
             f"{label} has an unknown status")
    expected_status = "available" if status == "blocked" else str(status)
    expected = _chart_resource_state(contract, expected_status)
    if status == "blocked":
        expected = dict(expected)
        expected["transaction_status"] = "blocked"
        payload = {key: expected[key] for key in (
            "schema", "chart_item_id", "leaves", "remaining_resource_ids",
            "used_resource_ids", "transaction_status",
        )}
        expected["resource_context_id"] = stable_digest(payload)
    _require(dict(raw) == expected,
             f"{label} differs from the raw chart resource contract")
    return expected


def _normalize_cooutput_fate(value: object) -> dict[str, object]:
    raw = _mapping(value, "inverse cooutput fate")
    roles = _ordered_labels(raw.get("stage_roles"), "cooutput fate roles")
    payload = {
        "schema": "plan24_cooutput_fate_v1",
        "occurrence_id": raw.get("occurrence_id"),
        "stage_roles": list(roles),
        "terminal_disposition": raw.get("terminal_disposition"),
    }
    _require(
        _valid_id(payload["occurrence_id"]) and roles
        and set(roles) <= {
            "available_companion", "consumed_input", "catalyst",
            "internal_cancellation_partner", "transient_collision",
            "owner_resource_obstruction", "untouched",
        }
        and payload["terminal_disposition"] in {
            "survives", "consumed", "canceled", "blocks",
        }
        and raw.get("fate_id") == stable_digest(payload),
        "inverse cooutput fate is not payload-bound",
    )
    normalized = {**payload, "fate_id": raw.get("fate_id")}
    _require(dict(raw) == normalized, "inverse cooutput fate has extra fields")
    return normalized


def _expected_occurrence_cooutput_fates(
    *, before_rows: Sequence[Mapping[str, object]],
    terminal_rows: Sequence[Mapping[str, object]],
    consumed_occurrence_ids: Sequence[str] = (),
    canceled_occurrence_pairs: Sequence[tuple[str, str]] = (),
    required_terms: Sequence[TermWitness] = (),
    collision_columns: Sequence[int] = (),
    owner_resource_blocked_occurrence_ids: Sequence[str] = (),
) -> list[dict[str, object]]:
    """Derive producer-format cooutput fates from occurrence transitions."""

    terminal_ids = {str(row["occurrence_id"]) for row in terminal_rows}
    consumed = set(consumed_occurrence_ids)
    canceled = {
        occurrence_id for pair in canceled_occurrence_pairs
        for occurrence_id in pair
    }
    required_classes = {
        full_witness_class_id(row) for row in required_terms
    }
    collisions = set(collision_columns)
    owner_resource_blocked = set(owner_resource_blocked_occurrence_ids)
    rows = []
    for occurrence in before_rows:
        if occurrence["origin"] != "arm_cooutput":
            continue
        occurrence_id = str(occurrence["occurrence_id"])
        witness = _literal_witness(occurrence["witness"])
        roles = ["available_companion"]
        if full_witness_class_id(witness) in required_classes:
            roles.append("catalyst")
        if occurrence_id in consumed:
            roles.append("consumed_input")
        if occurrence_id in canceled:
            roles.append("internal_cancellation_partner")
        if witness.column in collisions:
            roles.append("transient_collision")
        if occurrence_id in owner_resource_blocked:
            roles.append("owner_resource_obstruction")
        if occurrence_id in terminal_ids and len(roles) == 1:
            roles.append("untouched")
        disposition = (
            "canceled" if occurrence_id in canceled else
            "blocks" if (witness.column in collisions
                         or occurrence_id in owner_resource_blocked) else
            "consumed" if occurrence_id in consumed else "survives"
        )
        payload = {
            "schema": "plan24_cooutput_fate_v1",
            "occurrence_id": occurrence_id, "stage_roles": roles,
            "terminal_disposition": disposition,
        }
        rows.append({**payload, "fate_id": stable_digest(payload)})
    return sorted(rows, key=lambda row: str(row["fate_id"]))


def _normalize_pair_attempt(value: object) -> dict[str, object]:
    raw = _mapping(value, "inverse pair attempt")
    mode = raw.get("mode")
    missing = _canonical_multiset(_literal_witness(row) for row in _rows(
        raw.get("missing_terms"), "inverse attempt missing terms",
    ))
    extras = _canonical_multiset(_literal_witness(row) for row in _rows(
        raw.get("extra_terms"), "inverse attempt extra terms",
    ))
    fates = [_normalize_cooutput_fate(row) for row in _rows(
        raw.get("cooutput_fates"), "inverse cooutput fates",
    )]
    fates.sort(key=lambda row: str(row["fate_id"]))
    payload = {
        "schema": "plan24_pair_mode_attempt_v1",
        "pair_id": raw.get("pair_id"), "arm_id": raw.get("arm_id"),
        "prefix_admissibility_id": raw.get("prefix_admissibility_id"),
        "mode": mode, "before_state_id": raw.get("before_state_id"),
        "after_state_id": raw.get("after_state_id"),
        "formal_obligation_id": raw.get("formal_obligation_id"),
        "common_trace_id": raw.get("common_trace_id"),
        "atomic_slot_id": raw.get("atomic_slot_id"),
        "atomic_variant_ids": list(_id_rows(
            raw.get("atomic_variant_ids"), "inverse atomic variants", unique=True,
        )),
        "step_ids": list(_id_rows(
            raw.get("step_ids"), "inverse step IDs", unique=True,
        )),
        "missing_terms": [row.to_data() for row in missing],
        "extra_terms": [row.to_data() for row in extras],
        "cancellation_edge_ids": list(_id_rows(
            raw.get("cancellation_edge_ids"), "inverse cancellation edges",
            unique=True,
        )),
        "gauge_adapter_ids": list(_id_rows(
            raw.get("gauge_adapter_ids"), "inverse gauge adapters", unique=True,
        )),
        "resource_before_id": raw.get("resource_before_id"),
        "resource_after_id": raw.get("resource_after_id"),
        "cooutput_fates": fates, "failed_stage": raw.get("failed_stage"),
        "collision_columns": list(raw.get("collision_columns", ())),
        "pre_frontier_weight": raw.get("pre_frontier_weight"),
        "reduced_live_weight": raw.get("reduced_live_weight"),
        "status": raw.get("status"),
        "conditional_repair_ready": raw.get("conditional_repair_ready"),
        "exact_729_replay": raw.get("exact_729_replay"),
        "inverse_control": raw.get("inverse_control"),
    }
    _require(
        mode in {"R_then_X", "X_then_R", "atomic"}
        and all(_valid_id(payload[key]) for key in (
            "pair_id", "arm_id", "prefix_admissibility_id",
            "before_state_id", "formal_obligation_id",
        ))
        and payload["after_state_id"] is None
        and len(missing) == 1 and not extras
        and payload["status"] == "blocked"
        and payload["conditional_repair_ready"] is False
        and payload["exact_729_replay"] is True
        and payload["inverse_control"] is True
        and type(payload["failed_stage"]) is str
        and type(payload["pre_frontier_weight"]) is int
        and type(payload["reduced_live_weight"]) is int
        and int(payload["pre_frontier_weight"])
        >= int(payload["reduced_live_weight"]) >= 0
        and raw.get("attempt_id") == stable_digest(payload),
        "inverse attempt is not a literal blocked control replay",
    )
    normalized = {**payload, "attempt_id": raw.get("attempt_id")}
    _require(dict(raw) == normalized, "inverse attempt carries unchecked fields")
    normalized["missing_witnesses"] = missing
    return normalized


def _normalize_inverse_step(
    value: object, *, role: str, operation: IndependentOperation,
    contract: ChartResourceContract | None,
) -> dict[str, object]:
    raw = _mapping(value, "inverse causal step")
    required = _canonical_multiset(_literal_witness(row) for row in _rows(
        raw.get("required_terms"), "inverse step required terms",
    ))
    produced = _canonical_multiset(_literal_witness(row) for row in _rows(
        raw.get("produced_terms"), "inverse step produced terms",
    ))
    missing = _canonical_multiset(_literal_witness(row) for row in _rows(
        raw.get("missing_terms"), "inverse step missing terms",
    ))
    before_resource = _normalize_chart_resource_context(
        raw.get("resource_before"), contract,
        "inverse resource before",
    ) if contract is not None else None
    after_resource = _normalize_chart_resource_context(
        raw.get("resource_after"), contract,
        "inverse resource after",
    ) if contract is not None else None
    if contract is None:
        _require(raw.get("resource_before") is None
                 and raw.get("resource_after") is None,
                 "non-chart inverse step carries chart resources")
    payload = {
        "schema": "plan24_causal_step_v1",
        "operation_id": raw.get("operation_id"), "step_role": raw.get("step_role"),
        "status": raw.get("status"),
        "required_terms": [row.to_data() for row in required],
        "produced_terms": [row.to_data() for row in produced],
        "missing_terms": [row.to_data() for row in missing],
        "consumed_occurrence_ids": list(_id_rows(
            raw.get("consumed_occurrence_ids"), "inverse consumed IDs", unique=True,
        )),
        "produced_occurrence_ids": list(_id_rows(
            raw.get("produced_occurrence_ids"), "inverse produced IDs", unique=True,
        )),
        "gauge_adapter_ids": list(_id_rows(
            raw.get("gauge_adapter_ids"), "inverse step gauges", unique=True,
        )),
        "resource_before": before_resource, "resource_after": after_resource,
        "before_state_id": raw.get("before_state_id"),
        "after_state_id": raw.get("after_state_id"),
        "pre_frontier_weight": raw.get("pre_frontier_weight"),
        "post_live_weight": raw.get("post_live_weight"),
        "collision_columns": list(raw.get("collision_columns", ())),
    }
    _require(
        payload["step_role"] == role
        and payload["operation_id"] == operation.operation_id
        and required == operation.required_terms
        and produced == operation.produced_terms
        and term_sum(required) == term_sum(produced)
        and _valid_id(payload["before_state_id"])
        and payload["status"] in {"applied", "blocked"}
        and (payload["status"] == "applied" and not missing
             and _valid_id(payload["after_state_id"])
             and type(payload["post_live_weight"]) is int
             or payload["status"] == "blocked" and missing
             and payload["after_state_id"] is None
             and payload["post_live_weight"] is None)
        and raw.get("step_id") == stable_digest(payload),
        "inverse causal step changes a raw side, role, or transaction",
    )
    normalized = {**payload, "step_id": raw.get("step_id")}
    _require(dict(raw) == normalized, "inverse causal step has unchecked fields")
    normalized["missing_witnesses"] = missing
    return normalized


def _replay_inverse_applied_step(
    before_rows: Sequence[Mapping[str, object]],
    operation: IndependentOperation, *, origin: str,
) -> tuple[
    list[dict[str, object]], tuple[str, ...], tuple[str, ...],
    tuple[str, ...], tuple[tuple[str, str], ...], int,
]:
    """Replay one exact inverse-control first step at occurrence level."""

    selected, missing, adapters = _expected_trace_selection(
        before_rows, operation.required_terms,
    )
    _require(not missing,
             "inverse control's asserted first step is not source-applicable")
    selected_ids = tuple(sorted(
        str(actual["occurrence_id"])
        for _wanted, actual, _actual_witness in selected
    ))
    working = [dict(row) for row in before_rows
               if row["occurrence_id"] not in set(selected_ids)]
    owners = tuple(sorted({
        owner for _wanted, actual, _witness in selected
        for owner in actual["owners"]
    }))
    _require(owners, "inverse first step has no inherited owner")
    generated = []
    for witness in operation.produced_terms:
        witness_class = full_witness_class_id(witness)
        ordinals = [
            int(row["instance_ordinal"]) for row in working
            if full_witness_class_id(_literal_witness(row["witness"]))
            == witness_class
        ]
        row = _relative_occurrence_row(
            witness=witness, owners=owners, origin=origin,
            operation_id=operation.operation_id,
            provenance_ids=operation.provenance_ids,
            instance_ordinal=(0 if not ordinals else max(ordinals) + 1),
        )
        row.pop("protected")
        generated.append(row)
        working.append(row)
    cancellations, collisions, ambiguities, normalized = \
        _maximal_occurrence_cancellation(working)
    _require(not collisions and not ambiguities and normalized is not None,
             "inverse first step hits an unreported occurrence obstruction")
    return (
        list(normalized), selected_ids,
        tuple(sorted(str(row["occurrence_id"]) for row in generated)),
        tuple(sorted(str(row["adapter_id"]) for row in adapters)),
        cancellations,
        len(before_rows) - len(selected_ids) + len(generated),
    )


def _expected_post_expansion_state(
    before: Mapping[str, object], *, occurrences: Sequence[Mapping[str, object]],
    remaining: Sequence[str], used: Sequence[str], operation_id: str,
    step_kind: str, step_role: str, pre_frontier: int,
) -> dict[str, object]:
    rows = list(occurrences)
    payload = {
        "schema": "plan24_relative_post_expansion_state_v1",
        "arm_id": before["arm_id"],
        "source_future_id": before["source_future_id"],
        "live_occurrences": rows,
        "formal_obligation": before["formal_obligation"],
        "source_tensor_entries": before["source_tensor_entries"],
        "conditional_tensor_entries": before["conditional_tensor_entries"],
        "boundary_entries": before["boundary_entries"],
        "goal_pairs": before["goal_pairs"],
        "remaining_resource_ids": list(remaining),
        "used_resource_ids": list(used),
        "path_ids": [*before["path_ids"], operation_id],
        "step_kinds": [*before["step_kinds"], step_kind],
        "step_roles": [*before["step_roles"], step_role],
        "peak_weight": max(int(before["peak_weight"]), pre_frontier),
        "formal_obligation_is_live": False,
    }
    return {
        **payload, "weight": len(rows), "collision_columns": [],
        "state_id": stable_digest(payload),
    }


def _partition_required_multiset(
    *, required_ids: Sequence[str], present_occurrence_ids: Sequence[str],
    missing_ids: Sequence[str], occurrence_by_id: Mapping[str, Mapping[str, object]],
    witnesses: Mapping[str, TermWitness], supplied_adapters: object,
    label: str,
) -> list[dict[str, object]]:
    """Check required = present disjoint-union missing with gauge direction."""

    required = _canonical_multiset(witnesses[row] for row in required_ids)
    # The producer resolves an exact representative before considering a
    # same-class gauge representative, and it does so over the canonical live
    # occurrence order.  Mapping insertion order (and opaque occurrence-ID
    # order) is not that order when one class has several representatives.
    # Rebuild the exact producer order from literal fields before replaying the
    # selection.
    canonical_occurrences = tuple(sorted(
        occurrence_by_id.values(), key=lambda row: (
            _literal_witness(row["witness"]).term_key,
            full_witness_class_id(_literal_witness(row["witness"])),
            int(row["instance_ordinal"]), str(row["occurrence_id"]),
        ),
    ))
    expected_selected, expected_missing, expected_full_adapters = (
        _expected_trace_selection(canonical_occurrences, required)
    )
    expected_selected_ids = tuple(sorted(
        str(actual["occurrence_id"])
        for _wanted, actual, _actual_witness in expected_selected
    ))
    expected_missing_ids = tuple(sorted(
        row.term_sha256 for row in expected_missing
    ))
    expected_adapters = sorted(({
        "source_witness_id": row["source_witness"]["term_sha256"],
        "target_witness_id": row["target_witness"]["term_sha256"],
        "adapter_id": row["adapter_id"],
    } for row in expected_full_adapters), key=lambda row: str(
        row["adapter_id"]
    ))
    _require(
        tuple(present_occurrence_ids) == expected_selected_ids
        and tuple(missing_ids) == expected_missing_ids,
        f"{label} does not use the independently replayed exact-first "
        "selection",
    )
    # Do not repeat this as a global "all exact, then all gauge" pass.  That
    # changes multiplicity semantics when two required representatives share
    # a class: producer resolution is exact-then-gauge for *each* canonical
    # required witness, as replayed above.
    adapters = expected_adapters
    supplied = [dict(row) for row in _rows(
        supplied_adapters, f"{label} gauge adapters",
    )]
    _require(supplied == adapters == expected_adapters,
             f"{label} gauge adapter direction or identity differs")
    present_witnesses = tuple(
        witnesses[str(occurrence_by_id[row]["witness_id"])]
        for row in present_occurrence_ids
    )
    missing_witnesses = tuple(witnesses[row] for row in missing_ids)
    _require(
        term_sum(required)
        == add_sparse(term_sum(present_witnesses), term_sum(missing_witnesses)),
        f"{label} partition changes the 729-coordinate required tensor",
    )
    return adapters


def _independent_direct_step_disposition(
    *, step_role: str, required: Sequence[TermWitness],
    produced: Sequence[TermWitness], selected_ids: Sequence[str],
    missing_ids: Sequence[str],
    current_rows: Sequence[Mapping[str, object]],
    current_by_id: Mapping[str, Mapping[str, object]],
    operation_id: str, provenance_ids: Sequence[str],
    formal_witness: TermWitness,
    atomic_variant: Mapping[str, object] | None,
) -> tuple[str | None, tuple[int, ...]]:
    """Derive the first direct-step obstruction from literal state.

    This deliberately does not consume the producer's status, reason, output
    occurrence IDs, or collision ledger.  Failed direct steps do not publish
    their attempted outputs, so the checker reconstructs those outputs (and
    atomic owner flow) before applying the same bounded semantic gates.
    """

    if atomic_variant is not None and atomic_variant["status"] == "obstructed":
        reasons = tuple(str(row) for row in atomic_variant[
            "obstruction_reasons"
        ])
        return "atomic_structure:" + ",".join(reasons), ()
    if missing_ids:
        return (
            "atomic_required_exact_source_absent"
            if step_role == "atomic_R1_X"
            else "required_exact_source_absent"
        ), ()

    selected_set = set(selected_ids)
    working = [
        dict(row) for row in current_rows
        if str(row["occurrence_id"]) not in selected_set
    ]
    output_specs: list[tuple[TermWitness, tuple[str, ...]]] = []
    if atomic_variant is None:
        owners = tuple(sorted({
            owner for occurrence_id in selected_ids
            for owner in current_by_id[occurrence_id]["owners"]
        }))
        _require(owners, "ordered direct attempt has no consumed owner")
        output_specs.extend((witness, owners) for witness in produced)
        origin = step_role
    else:
        # Bind endpoint inputs through the exact-first selection itself.  The
        # endpoint graph is the authority for atomic output ownership; taking
        # a union over all selected inputs would erase ownerless components.
        canonical_current = tuple(sorted(current_rows, key=lambda row: (
            _literal_witness(row["witness"]).term_key,
            full_witness_class_id(_literal_witness(row["witness"])),
            int(row["instance_ordinal"]), str(row["occurrence_id"]),
        )))
        selected, independently_missing, _adapters = (
            _expected_trace_selection(canonical_current, required)
        )
        _require(
            not independently_missing
            and {str(actual["occurrence_id"])
                 for _wanted, actual, _actual_witness in selected}
            == selected_set,
            "atomic disposition lost its exact-first selected inputs",
        )
        endpoints = {
            str(row["endpoint_id"]): row
            for row in atomic_variant["endpoints"]
        }
        pending_selected = list(selected)
        selected_by_endpoint: dict[str, Mapping[str, object]] = {}
        for endpoint_id in atomic_variant["external_required_endpoint_ids"]:
            wanted = _literal_witness(endpoints[str(endpoint_id)]["witness"])
            match = next((
                index for index, (required_witness, _actual, _actual_witness)
                in enumerate(pending_selected)
                if required_witness == wanted
            ), None)
            _require(match is not None,
                     "atomic disposition lost an external input endpoint")
            _wanted, actual, _actual_witness = pending_selected.pop(match)
            selected_by_endpoint[str(endpoint_id)] = actual
        _require(not pending_selected,
                 "atomic disposition has an unbound selected input")
        output_owners: dict[str, tuple[str, ...]] = {}
        for component in atomic_variant["owner_components"]:
            reachable = tuple(sorted({
                owner
                for endpoint_id, _placeholder
                in component["input_owner_bindings"]
                for owner in selected_by_endpoint[str(endpoint_id)]["owners"]
            }))
            for endpoint_id, _placeholder in component[
                "output_owner_bindings"
            ]:
                output_owners[str(endpoint_id)] = reachable
        produced_endpoint_ids = tuple(str(row) for row in atomic_variant[
            "external_produced_endpoint_ids"
        ])
        if any(not output_owners.get(endpoint_id)
               for endpoint_id in produced_endpoint_ids):
            return "atomic_ownerless_external_output_component", ()
        output_specs.extend((
            _literal_witness(endpoints[endpoint_id]["witness"]),
            output_owners[endpoint_id],
        ) for endpoint_id in produced_endpoint_ids)
        provenance_ids = tuple(sorted({
            str(atomic_variant["variant_id"]),
            str(atomic_variant["pair_id"]),
            *(str(row["operation_id"])
              for row in atomic_variant["endpoints"]),
        }))
        origin = "atomic_R1_X"

    attempted_outputs = []
    for witness, owners in output_specs:
        witness_class = full_witness_class_id(witness)
        ordinals = [
            int(row["instance_ordinal"]) for row in working
            if full_witness_class_id(_literal_witness(row["witness"]))
            == witness_class
        ]
        row = _relative_occurrence_row(
            witness=witness, owners=owners, origin=origin,
            operation_id=operation_id, provenance_ids=provenance_ids,
            instance_ordinal=(0 if not ordinals else max(ordinals) + 1),
        )
        attempted_outputs.append(row)
        working.append(row)

    formal_class = full_witness_class_id(formal_witness)
    if any(full_witness_class_id(_literal_witness(row["witness"]))
           == formal_class for row in attempted_outputs):
        return "formal_obligation_contamination", (formal_witness.column,)
    pre_frontier = len(current_rows) - len(selected_ids) + len(
        attempted_outputs
    )
    _canceled, collision_columns, ambiguities, normalized = (
        _maximal_occurrence_cancellation(working)
    )
    if pre_frontier > 32 or normalized is None:
        reason = (
            "ambiguous_owner_cancellation" if ambiguities
            else "positive_expansion_frontier" if pre_frontier > 32
            else "repeated_support_column"
        )
        return reason, collision_columns

    protected_columns = tuple(sorted({
        *_PROTECTED_ANCHOR_COLUMNS, _PROTECTED_M_COLUMN,
    }))
    before_by_column = {
        _literal_witness(row["witness"]).column: row for row in current_rows
    }
    after_by_column = {
        _literal_witness(row["witness"]).column: row for row in normalized
    }
    changed = next((
        column for column in protected_columns
        if column in before_by_column and (
            column not in after_by_column
            or before_by_column[column]["witness"]
            != after_by_column[column]["witness"]
            or before_by_column[column]["owners"]
            != after_by_column[column]["owners"]
        )
    ), None)
    if changed is not None:
        return (
            "protected_m_owner_changed"
            if changed == _PROTECTED_M_COLUMN else "sealed_anchor_changed"
        ), ()
    return None, ()


def _independent_repair_disposition(
    *, attempted: bool, missing_ids: Sequence[str],
    present_ids: Sequence[str],
    live_rows: Sequence[Mapping[str, object]],
    live_by_id: Mapping[str, Mapping[str, object]],
    operation: IndependentOperation, formal_witness: TermWitness,
    formal_owner: str, remaining_ids: Sequence[str],
) -> tuple[bool, str | None]:
    """Replay fixed repair semantics and return its canonical disposition."""

    if not attempted:
        return False, None
    if missing_ids:
        return False, "repair_required_exact_source_absent"
    live_columns = {
        _literal_witness(row["witness"]).column for row in live_rows
    }
    if not any(formal_owner in row["owners"] for row in live_rows):
        return False, "formal_owner_not_visible"
    if 61_843 in live_columns:
        return False, "repair_collision_column_live"
    if remaining_ids:
        return False, "open_chart_resources"
    selected_set = set(present_ids)
    working = [
        dict(row) for occurrence_id, row in live_by_id.items()
        if occurrence_id not in selected_set
    ]
    owners = tuple(sorted({
        owner for occurrence_id in present_ids
        for owner in live_by_id[occurrence_id]["owners"]
    }))
    if not owners:
        return False, "repair_ownerless_input"
    outputs = []
    for witness in operation.produced_terms:
        witness_class = full_witness_class_id(witness)
        ordinals = [
            int(row["instance_ordinal"]) for row in working
            if full_witness_class_id(_literal_witness(row["witness"]))
            == witness_class
        ]
        output = _relative_occurrence_row(
            witness=witness, owners=owners, origin="fixed_repair",
            operation_id=operation.operation_id,
            provenance_ids=operation.provenance_ids,
            instance_ordinal=(0 if not ordinals else max(ordinals) + 1),
        )
        outputs.append(output)
        working.append(output)
    pre_frontier = len(live_rows) - len(present_ids) + len(outputs)
    formal_contamination = any(
        full_witness_class_id(_literal_witness(row["witness"]))
        == full_witness_class_id(formal_witness)
        for row in outputs
    )
    if formal_contamination:
        return False, "formal_obligation_contamination"
    if pre_frontier > 32:
        return False, "positive_expansion_frontier"
    _cancellations, collision_columns, ambiguities, after = (
        _maximal_occurrence_cancellation(working)
    )
    if after is None:
        marker = (
            "ambiguous_owner_cancellation"
            if ambiguities else "repeated_support_column"
        )
        return False, marker + ":" + ",".join(
            str(row) for row in collision_columns
        )
    protected_columns = tuple(sorted({
        *_PROTECTED_ANCHOR_COLUMNS, _PROTECTED_M_COLUMN,
    }))
    before_by_column = {
        _literal_witness(row["witness"]).column: row for row in live_rows
    }
    after_by_column = {
        _literal_witness(row["witness"]).column: row for row in after
    }
    changed = next((
        column for column in protected_columns
        if column in before_by_column and (
            column not in after_by_column
            or before_by_column[column]["witness"]
            != after_by_column[column]["witness"]
            or before_by_column[column]["owners"]
            != after_by_column[column]["owners"]
        )
    ), None)
    if changed is not None:
        return False, (
            "protected_m_owner_changed"
            if changed == _PROTECTED_M_COLUMN else "sealed_anchor_changed"
        )
    if not any(formal_owner in row["owners"] for row in after):
        return False, "formal_owner_not_visible"
    if term_sum(tuple(
        _literal_witness(row["witness"]) for row in after
    )) != term_sum(tuple(
        _literal_witness(row["witness"]) for row in live_rows
    )):
        return False, "repair_symbolic_replay_changed_tensor"
    return True, "ready"


def _independent_repair_ready(
    *, attempted: bool, missing_ids: Sequence[str],
    present_ids: Sequence[str],
    live_rows: Sequence[Mapping[str, object]],
    live_by_id: Mapping[str, Mapping[str, object]],
    operation: IndependentOperation, formal_witness: TermWitness,
    formal_owner: str, remaining_ids: Sequence[str],
) -> bool:
    """Compatibility projection of the independently replayed disposition."""

    ready, _reason = _independent_repair_disposition(
        attempted=attempted, missing_ids=missing_ids,
        present_ids=present_ids, live_rows=live_rows,
        live_by_id=live_by_id, operation=operation,
        formal_witness=formal_witness, formal_owner=formal_owner,
        remaining_ids=remaining_ids,
    )
    return ready


def _check_exact_direct_failure_contract(
    *, outcome: Mapping[str, object], expected_reason: str | None,
    expected_collision_columns: Sequence[int],
    expected_missing_ids: Sequence[str], remaining_resource_ids: Sequence[str],
    success: bool,
) -> None:
    """Require one exact locus-derived status/reason/charge projection."""

    expected_charges: set[str] = set()
    if expected_reason is not None and not expected_missing_ids:
        expected_charges.add(f"reason:{expected_reason}")
        expected_charges.update(
            f"collision_column:{column}"
            for column in expected_collision_columns
        )
        if expected_reason == "open_chart_resources":
            expected_charges.update(
                f"open_resource:{resource_id}"
                for resource_id in remaining_resource_ids
            )
    _require(
        outcome["failure_reason"] == expected_reason
        and tuple(outcome["context_obstruction_charges"])
        == tuple(sorted(expected_charges))
        and (
            success
            or outcome["status"] == (
                "blocked" if expected_missing_ids
                else "context_obstruction"
            )
        ),
        "direct failure reason or charge set differs from its exact locus",
    )


def _check_committed_direct_step_boundary(
    *, before_rows: Sequence[Mapping[str, object]],
    after_rows: Sequence[Mapping[str, object]],
    produced: Sequence[TermWitness], formal_witness: TermWitness,
) -> None:
    """Enforce non-transient formal and protected boundaries per step."""

    _require(
        not any(
            full_witness_class_id(witness)
            == full_witness_class_id(formal_witness)
            for witness in produced
        ),
        "committed direct step materializes the formal witness class",
    )
    protected = {*_PROTECTED_ANCHOR_COLUMNS, _PROTECTED_M_COLUMN}
    before_by_column = {
        _literal_witness(row["witness"]).column: row
        for row in before_rows
        if _literal_witness(row["witness"]).column in protected
    }
    after_by_column = {
        _literal_witness(row["witness"]).column: row
        for row in after_rows
        if _literal_witness(row["witness"]).column in protected
    }
    _require(all(
        column in after_by_column
        and (before["witness"], tuple(before["owners"])) == (
            after_by_column[column]["witness"],
            tuple(after_by_column[column]["owners"]),
        )
        for column, before in before_by_column.items()
    ), "committed direct step changes a protected witness owner")


def _normalize_direct_replay(
    value: object, *, outcome: Mapping[str, object],
    witnesses: Mapping[str, TermWitness], handoff: RawHandoff,
    expected_pre_occurrences: Sequence[Mapping[str, object]],
    expected_formal_owner: str,
    chart_contract: ChartResourceContract,
    consumer_operation: IndependentOperation,
    chart_operation: IndependentOperation,
    atomic_variant: Mapping[str, object] | None,
    prefix_admissibility: Mapping[str, object],
    expected_prefix_peak: int,
) -> dict[str, object]:
    """Recompute one bounded neutral first-failure/success seam snapshot."""

    raw = _mapping(value, "direct route replay")
    pre_rows, pre_by_id = _normalize_occurrence_rows(
        raw.get("pre_occurrences"), witnesses, "pre-transaction occurrences",
    )
    live_rows, live_by_id = _normalize_occurrence_rows(
        raw.get("live_occurrences"), witnesses, "live seam occurrences",
    )
    _require(
        pre_rows == list(expected_pre_occurrences),
        "direct prestate is not the raw source/entrance/expansion replay",
    )
    required_ids = _id_rows(
        raw.get("required_witness_ids"), "route required multiset",
        unique=False,
    )
    present_ids = _id_rows(
        raw.get("present_occurrence_ids"), "route present occurrences",
        unique=True,
    )
    missing_ids = _id_rows(
        raw.get("missing_witness_ids"), "route missing multiset",
        unique=False,
    )
    extra_ids = _id_rows(
        raw.get("extra_witness_ids"), "route extra multiset", unique=False,
    )
    _require(
        all(row in witnesses for row in required_ids + missing_ids + extra_ids)
        and all(row in live_by_id for row in present_ids)
        and list(missing_ids) == outcome["missing_witness_ids"],
        "direct replay references an unknown or different witness multiset",
    )
    adapters = _partition_required_multiset(
        required_ids=required_ids, present_occurrence_ids=present_ids,
        missing_ids=missing_ids, occurrence_by_id=live_by_id,
        witnesses=witnesses, supplied_adapters=raw.get("gauge_adapters"),
        label="direct route",
    )
    present_set = set(present_ids)
    derived_extras = tuple(sorted(
        str(row["witness_id"]) for occurrence_id, row in live_by_id.items()
        if occurrence_id not in present_set
    ))
    _require(derived_extras == extra_ids,
             "direct replay drops or invents a live extra output")

    # Replay the compact operation/transaction ledger independently.  Each
    # committed step is an exact equality; blocked or rolled-back attempts
    # leave the typed occurrence state unchanged.
    current = {key: dict(row) for key, row in pre_by_id.items()}
    normalized_steps = []
    independent_step_dispositions: list[
        tuple[str | None, tuple[int, ...]]
    ] = []
    step_attempted = set()
    step_committed = set()
    step_rolled_back = set()
    restored_committed_ids = set()
    attempted_rows_by_id: dict[str, dict[str, object]] = {}
    sanctioned_transient_columns = set()
    expected_column_states = [sorted(
        witnesses[str(row["witness_id"])].column
        for row in current.values()
    )]
    formal = _mapping(raw.get("formal_obligation"), "formal obligation")
    step_formal_witness_id = formal.get("witness_id")
    _require(step_formal_witness_id in witnesses,
             "direct replay formal witness is unknown")
    step_formal_witness = witnesses[str(step_formal_witness_id)]
    supplied_steps = _rows(raw.get("steps"), "direct transition steps")
    prefix_blocked = prefix_admissibility["status"] == "context_blocked"
    if prefix_blocked:
        _require(not supplied_steps,
                 "context-blocked prefix executed a pair step")
        expected_operations = ()
    elif outcome["mode"] == "atomic":
        _require(atomic_variant is not None and len(supplied_steps) == 1,
                 "atomic route does not contain one selected variant step")
        expected_operations = ((
            "atomic_R1_X", str(atomic_variant["variant_id"]),
            _canonical_multiset(_literal_witness(row) for row in
                                atomic_variant["external_required_terms"]),
            _canonical_multiset(_literal_witness(row) for row in
                                atomic_variant["external_produced_terms"]),
        ),)
    else:
        _require(atomic_variant is None and 1 <= len(supplied_steps) <= 2,
                 "ordered route has an invalid attempted-step prefix")
        sequence = (
            (("R1_consumer", consumer_operation),
             ("X_chart", chart_operation))
            if outcome["mode"] == "R_then_X" else
            (("X_chart", chart_operation),
             ("R1_consumer", consumer_operation))
        )
        expected_operations = tuple((
            role, operation.operation_id, operation.required_terms,
            operation.produced_terms,
        ) for role, operation in sequence[:len(supplied_steps)])
    for step_index, step in enumerate(supplied_steps):
        operation_id = step.get("operation_id")
        step_role = step.get("step_role")
        status = step.get("status")
        required = _id_rows(
            step.get("required_witness_ids"), "step required witnesses",
            unique=False,
        )
        produced = _id_rows(
            step.get("produced_witness_ids"), "step produced witnesses",
            unique=False,
        )
        selected = _id_rows(
            step.get("selected_occurrence_ids"), "step selected occurrences",
            unique=True,
        )
        missing = _id_rows(
            step.get("missing_witness_ids"), "step missing witnesses",
            unique=False,
        )
        expected_role, expected_operation_id, expected_required, expected_produced = (
            expected_operations[step_index]
        )
        if step_role == "atomic_R1_X":
            assert atomic_variant is not None
            expected_provenance = tuple(sorted({
                str(atomic_variant["variant_id"]),
                str(atomic_variant["pair_id"]),
                *(str(row["operation_id"])
                  for row in atomic_variant["endpoints"]),
            }))
        else:
            operation = (
                consumer_operation if step_role == "R1_consumer"
                else chart_operation
            )
            expected_provenance = operation.provenance_ids
        _require(
            _valid_id(operation_id)
            and step_role == expected_role
            and operation_id == expected_operation_id
            and _canonical_multiset(witnesses[row] for row in required)
            == expected_required
            and _canonical_multiset(witnesses[row] for row in produced)
            == expected_produced
            and status in {"committed", "blocked", "rolled_back"}
            and all(row in witnesses for row in required + produced + missing)
            and all(row in current for row in selected)
            and term_sum(tuple(witnesses[row] for row in required))
            == term_sum(tuple(witnesses[row] for row in produced)),
            "direct step is not an exact literal operation",
        )
        step_adapters = _partition_required_multiset(
            required_ids=required, present_occurrence_ids=selected,
            missing_ids=missing, occurrence_by_id=current,
            witnesses=witnesses,
            supplied_adapters=step.get("gauge_adapters"),
            label="direct transition step",
        )
        step_disposition = _independent_direct_step_disposition(
            step_role=str(step_role), required=expected_required,
            produced=expected_produced, selected_ids=selected,
            missing_ids=missing,
            current_rows=tuple(current.values()), current_by_id=current,
            operation_id=str(expected_operation_id),
            provenance_ids=expected_provenance,
            formal_witness=step_formal_witness,
            atomic_variant=atomic_variant,
        )
        expected_step_status = (
            "committed" if step_disposition == (None, ())
            else "blocked" if missing else "rolled_back"
        )
        _require(
            status == expected_step_status,
            "direct step status differs from its independently replayed gate",
        )
        independent_step_dispositions.append(step_disposition)
        transient_columns = sorted((
            witnesses[str(row["witness_id"])].column
            for occurrence_id, row in current.items()
            if occurrence_id not in set(selected)
        ))
        if not missing:
            transient_columns = sorted((
                *transient_columns,
                *(witnesses[witness_id].column for witness_id in produced),
            ))
        output_rows, output_by_id = _normalize_occurrence_rows(
            step.get("output_occurrences"), witnesses,
            "step output occurrences",
        )
        owner_sources = []
        for binding in _rows(
            step.get("output_owner_sources"), "step output owner sources",
        ):
            output_id = binding.get("output_occurrence_id")
            source_ids = _id_rows(
                binding.get("source_occurrence_ids"),
                "step output owner source IDs", unique=True,
            )
            _require(
                output_id in output_by_id and source_ids
                and set(source_ids) <= set(selected)
                and output_by_id[str(output_id)]["owners"] == sorted({
                    owner for source_id in source_ids
                    for owner in current[source_id]["owners"]
                }),
                "step output owners are not inherited from consumed inputs",
            )
            owner_sources.append({
                "output_occurrence_id": output_id,
                "source_occurrence_ids": list(source_ids),
            })
        owner_sources.sort(key=lambda row: str(row["output_occurrence_id"]))
        expected_owner_sources: dict[str, list[str]] = {}
        if status == "committed" and outcome["mode"] != "atomic":
            expected_owner_sources = {
                occurrence_id: list(selected)
                for occurrence_id in output_by_id
            }
        elif status == "committed":
            assert atomic_variant is not None
            endpoints = {
                str(row["endpoint_id"]): row
                for row in atomic_variant["endpoints"]
            }
            required_endpoint_ids = list(
                atomic_variant["external_required_endpoint_ids"]
            )
            produced_endpoint_ids = list(
                atomic_variant["external_produced_endpoint_ids"]
            )
            pending_selected = list(selected)
            endpoint_to_occurrence = {}
            for endpoint_id in required_endpoint_ids:
                wanted = _literal_witness(endpoints[str(endpoint_id)]["witness"])
                match = next((
                    index for index, occurrence_id
                    in enumerate(pending_selected)
                    if witnesses[str(current[occurrence_id]["witness_id"])]
                    == wanted
                ), None)
                if match is None:
                    wanted_class = full_witness_class_id(wanted)
                    match = next((
                        index for index, occurrence_id
                        in enumerate(pending_selected)
                        if full_witness_class_id(witnesses[str(
                            current[occurrence_id]["witness_id"]
                        )]) == wanted_class
                    ), None)
                _require(match is not None,
                         "atomic owner graph lost an external input")
                endpoint_to_occurrence[str(endpoint_id)] = (
                    pending_selected.pop(match)
                )
            pending_outputs = list(output_by_id)
            endpoint_to_output = {}
            for endpoint_id in produced_endpoint_ids:
                wanted = _literal_witness(endpoints[str(endpoint_id)]["witness"])
                match = next((
                    index for index, occurrence_id
                    in enumerate(pending_outputs)
                    if witnesses[str(output_by_id[occurrence_id]["witness_id"])]
                    == wanted
                ), None)
                _require(match is not None,
                         "atomic owner graph lost an external output")
                endpoint_to_output[str(endpoint_id)] = pending_outputs.pop(match)
            for component in atomic_variant["owner_components"]:
                source_ids = sorted(
                    endpoint_to_occurrence[str(endpoint_id)]
                    for endpoint_id, _owners
                    in component["input_owner_bindings"]
                )
                for endpoint_id, _owners in component[
                    "output_owner_bindings"
                ]:
                    expected_owner_sources[
                        endpoint_to_output[str(endpoint_id)]
                    ] = source_ids
        _require(
            set(row["output_occurrence_id"] for row in owner_sources)
            == set(output_by_id)
            and {
                str(row["output_occurrence_id"]): row["source_occurrence_ids"]
                for row in owner_sources
            } == expected_owner_sources
            and (
                status == "committed" and tuple(sorted(
                    str(row["witness"]["term_sha256"]) for row in output_rows
                )) == tuple(produced)
                or status != "committed" and not output_rows
            ),
            "step outputs do not realize the committed produced side",
        )
        _require(all(
            row["origin"] == step_role
            and row["operation_id"] == expected_operation_id
            and tuple(row["provenance_ids"]) == expected_provenance
            for row in output_rows
        ), "step output occurrence changes exact operation provenance")
        cancellation_pairs = []
        for pair in step.get("canceled_occurrence_pairs", ()):
            _require(type(pair) in {tuple, list} and len(pair) == 2,
                     "step cancellation pair is malformed")
            left_id, right_id = sorted(pair)
            cancellation_pairs.append((left_id, right_id))
        cancellation_pairs = sorted(set(cancellation_pairs))
        if status == "committed":
            cancellation_input = [
                dict(row) for occurrence_id, row in current.items()
                if occurrence_id not in set(selected)
            ] + [dict(row) for row in output_by_id.values()]
            expected_cancellations, cancellation_collisions, ambiguities, \
                normalized_after = _maximal_occurrence_cancellation(
                    cancellation_input,
                )
            _require(
                tuple(cancellation_pairs) == expected_cancellations
                and not cancellation_collisions and not ambiguities
                and normalized_after is not None,
                "committed direct step omits a maximal cancellation or "
                "silently chooses an ambiguous survivor",
            )
            _check_committed_direct_step_boundary(
                before_rows=tuple(current.values()),
                after_rows=normalized_after,
                produced=tuple(witnesses[witness_id]
                               for witness_id in produced),
                formal_witness=step_formal_witness,
            )
        else:
            _require(not cancellation_pairs,
                     "rolled-back direct step reports committed cancellation")
        step_attempted.update(selected)
        attempted_rows_by_id.update({
            occurrence_id: dict(current[occurrence_id])
            for occurrence_id in selected
        })
        if status == "committed":
            _require(not missing,
                     "committed direct step retains a missing prerequisite")
            for occurrence_id in selected:
                current.pop(occurrence_id)
            for occurrence_id, row in output_by_id.items():
                _require(occurrence_id not in current,
                         "step output collides with a surviving occurrence ID")
                current[occurrence_id] = row
            for left_id, right_id in cancellation_pairs:
                _require(left_id in current and right_id in current,
                         "step cancellation references a non-live occurrence")
                left_witness = witnesses[str(current[left_id]["witness_id"])]
                right_witness = witnesses[str(current[right_id]["witness_id"])]
                _require(
                    left_witness.column == right_witness.column
                    and add_sparse(
                        left_witness.entries, right_witness.entries,
                    ) == (),
                    "step cancels nonopposite literal occurrences",
                )
                sanctioned_transient_columns.add(left_witness.column)
                current.pop(left_id)
                current.pop(right_id)
            step_committed.update(selected)
            restored_committed_ids.update(set(selected) & set(output_by_id))
        else:
            _require(not output_rows and not owner_sources
                     and not cancellation_pairs,
                     "failed or rolled-back step changes the live state")
            step_rolled_back.update(selected)
        expected_column_states.append(transient_columns)
        expected_column_states.append(sorted(
            witnesses[str(row["witness_id"])].column
            for row in current.values()
        ))
        normalized_steps.append({
            "operation_id": operation_id, "step_role": step_role,
            "status": status,
            "required_witness_ids": list(required),
            "produced_witness_ids": list(produced),
            "selected_occurrence_ids": list(selected),
            "missing_witness_ids": list(missing),
            "gauge_adapters": step_adapters,
            "output_occurrences": output_rows,
            "output_owner_sources": owner_sources,
            "canceled_occurrence_pairs": [list(row)
                                            for row in cancellation_pairs],
        })
    step_statuses = tuple(str(row["status"]) for row in normalized_steps)
    step_roles = tuple(str(row["step_role"]) for row in normalized_steps)
    if prefix_blocked:
        _require(
            outcome["status"] == "context_obstruction"
            and outcome["failing_stage"] == "prefix_context_admissibility"
            and not normalized_steps,
            "blocked prefix is not a zero-step context obstruction",
        )
    elif outcome["status"] == "conditional_suffix":
        _require(
            len(normalized_steps) == len(expected_operations)
            and all(row == "committed" for row in step_statuses),
            "direct success skips or rolls back a required suffix step",
        )
    elif outcome["failing_stage"] == "pair_interface_clearance":
        _require(
            len(normalized_steps) == len(expected_operations)
            and all(row == "committed" for row in step_statuses),
            "pair-interface clearance failure hides a blocked pair step",
        )
    elif outcome["failing_stage"] == "conditional_repair_preflight":
        _require(
            len(normalized_steps) == len(expected_operations)
            and all(row == "committed" for row in step_statuses),
            "repair preflight failure did not reach the complete pair suffix",
        )
    else:
        _require(
            step_statuses[-1] in {"blocked", "rolled_back"}
            and all(row == "committed" for row in step_statuses[:-1])
            and step_roles[-1] == outcome["failing_stage"],
            "direct first-failure ledger disagrees with its attempted steps",
        )
    _require(current == live_by_id and (normalized_steps or prefix_blocked),
             "direct transition ledger does not reconstruct the live seam")
    _require(
        term_sum(tuple(_literal_witness(row["witness"])
                       for row in pre_rows))
        == term_sum(tuple(_literal_witness(row["witness"])
                          for row in live_rows)),
        "direct transition ledger changes the 729-coordinate tensor",
    )

    transaction = _mapping(raw.get("transaction"), "route transaction")
    attempted = _id_rows(
        transaction.get("attempted_occurrence_ids"),
        "attempted occurrence IDs", unique=True,
    )
    committed = _id_rows(
        transaction.get("committed_occurrence_ids"),
        "committed occurrence IDs", unique=True,
    )
    rolled_back = _id_rows(
        transaction.get("rolled_back_occurrence_ids"),
        "rolled-back occurrence IDs", unique=True,
    )
    _require(
        set(attempted) <= set(attempted_rows_by_id)
        and set(committed).isdisjoint(rolled_back)
        and set(attempted) == set(committed) | set(rolled_back)
        and (set(committed) & set(live_by_id)) <= restored_committed_ids
        and all(row in live_by_id
                and live_by_id[row] == attempted_rows_by_id[row]
                for row in rolled_back),
        "direct replay confuses attempted, committed, or rolled-back inputs",
    )
    _require(
        set(attempted) == step_attempted
        and set(committed) == step_committed
        and set(rolled_back) == step_rolled_back,
        "route transaction summary differs from literal transition steps",
    )

    resources = _mapping(raw.get("resources"), "route resources")
    universe = _id_rows(
        resources.get("universe_ids"), "resource universe", unique=True,
    )
    remaining = _id_rows(
        resources.get("remaining_ids"), "remaining resources", unique=True,
    )
    used = _id_rows(resources.get("used_ids"), "used resources", unique=True)
    resource_attempted = _id_rows(
        resources.get("attempted_ids"), "attempted resources", unique=True,
    )
    resource_committed = _id_rows(
        resources.get("committed_ids"), "committed resources", unique=True,
    )
    resource_rolled_back = _id_rows(
        resources.get("rolled_back_ids"), "rolled-back resources", unique=True,
    )
    resource_status = resources.get("status")
    resource_chart_id = resources.get("chart_id")
    resource_contract_id = resources.get("contract_id")
    _require(
        universe == chart_contract.resource_ids
        and resource_chart_id == chart_contract.chart_id
        and resource_contract_id == chart_contract.contract_id
        and set(resource_attempted) == (
            set(resource_committed) | set(resource_rolled_back)
        )
        and set(resource_committed).isdisjoint(resource_rolled_back)
        and (
            prefix_blocked and resource_status == "not_attached"
            and not remaining and not used and not resource_attempted
            and not resource_committed and not resource_rolled_back
            or not prefix_blocked
            and set(universe) == set(remaining) | set(used)
            and set(remaining).isdisjoint(used)
            and set(resource_committed) <= set(used)
            and set(resource_rolled_back) <= set(remaining)
            and (
                resource_status == "available" and remaining == universe
                and not used
                or resource_status == "committed" and used == universe
                and not remaining
            )
        ),
        "direct replay resource transaction is partial or falsely committed",
    )

    formal_witness_id = formal.get("witness_id")
    formal_owner = formal.get("owner")
    _require(
        formal_witness_id in witnesses and type(formal_owner) is str
        and formal_owner == expected_formal_owner
        and formal.get("visible") is True
        and any(formal_owner in row["owners"] for row in live_rows),
        "formal-hole owner is absent from the replay state",
    )
    formal_witness = witnesses[str(formal_witness_id)]
    _require(not any(
        _literal_witness(row["witness"]).column == formal_witness.column
        or full_witness_class_id(_literal_witness(row["witness"]))
        == full_witness_class_id(formal_witness)
        for row in live_rows
    ), "formal-hole witness is illicitly live or column-collided")

    protected_rows = [dict(row) for row in _rows(
        raw.get("protected_rows"), "protected owner rows",
    )]
    protected_rows.sort(key=lambda row: str(row.get("occurrence_id")))
    expected_multiset = Counter(
        (str(row["witness"]["term_sha256"]), tuple(row["owners"]))
        for row in pre_rows if row["protected"]
    )
    restored_candidates = [row for row in live_rows if (
        str(row["witness"]["term_sha256"]), tuple(row["owners"])
    ) in expected_multiset]
    restored_multiset = Counter(
        (str(row["witness"]["term_sha256"]), tuple(row["owners"]))
        for row in restored_candidates
    )
    restored_protected = sorted(({
        "occurrence_id": row["occurrence_id"],
        "witness_id": row["witness"]["term_sha256"], "owners": row["owners"],
    } for row in restored_candidates), key=lambda row: str(row["occurrence_id"]))
    _require(
        restored_multiset == expected_multiset
        and protected_rows == restored_protected,
        "protected witness/owner multiset was not restored exactly",
    )

    column_states_raw = raw.get("column_states")
    _require(type(column_states_raw) in {tuple, list} and column_states_raw,
             "direct replay has no frontier column trace")
    column_states = []
    for state in column_states_raw:
        _require(type(state) in {tuple, list}
                 and all(type(column) is int and 0 <= column < 91_125
                         for column in state),
                 "direct replay column trace is malformed")
        column_states.append(sorted(state))
    live_columns = sorted(
        _literal_witness(row["witness"]).column for row in live_rows
    )
    if expected_column_states[-1] != live_columns:
        expected_column_states.append(live_columns)
    _require(
        column_states == expected_column_states,
        "direct replay column trace differs from exact step replay",
    )
    if atomic_variant is not None:
        atomic_endpoints = {
            str(row["endpoint_id"]): row for row in atomic_variant["endpoints"]
        }
        for edge in atomic_variant["cancellation_edges"]:
            left = _literal_witness(atomic_endpoints[
                str(edge["left_endpoint_id"])
            ]["witness"])
            right = _literal_witness(atomic_endpoints[
                str(edge["right_endpoint_id"])
            ]["witness"])
            if left.column == right.column:
                sanctioned_transient_columns.add(left.column)
    collisions = tuple(sorted({
        column for state in column_states
        for column, count in Counter(state).items() if count > 1
    } - sanctioned_transient_columns))
    supplied_collisions = tuple(raw.get("collision_columns", ()))
    _require(
        supplied_collisions == collisions
        and all(type(row) is int for row in supplied_collisions),
        "direct replay hides a transient repeated column",
    )
    peak = max(
        max(len(state) for state in column_states),
        expected_prefix_peak,
        0 if atomic_variant is None or prefix_blocked
        else int(atomic_variant["pre_normalization_frontier"]),
    )
    _require(peak == outcome["frontier_peak"] and peak <= 32,
             "direct replay peak is false or exceeds 32")

    boundary = _sparse_rows(raw.get("boundary_entries"), "route boundary")
    goals = _goal_rows(raw.get("goal_pairs"), "route goal pairs")
    source_future_id = raw.get("source_future_id")
    _require(
        source_future_id == handoff.source_future_id
        and boundary == handoff.source_boundary_entries
        and goals == handoff.source_goal_pairs,
        "direct replay changes the raw source future, boundary, or goals",
    )

    repair = _mapping(raw.get("repair"), "repair replay")
    repair_attempted = repair.get("attempted")
    repair_operation_id = repair.get("operation_id")
    repair_required = _id_rows(
        repair.get("required_witness_ids"), "repair required multiset",
        unique=False,
    )
    repair_produced = _id_rows(
        repair.get("produced_witness_ids"), "repair produced multiset",
        unique=False,
    )
    repair_present = _id_rows(
        repair.get("present_occurrence_ids"), "repair present occurrences",
        unique=True,
    )
    repair_missing = _id_rows(
        repair.get("missing_witness_ids"), "repair missing multiset",
        unique=False,
    )
    _require(
        type(repair_attempted) is bool
        and repair_operation_id == handoff.repair_operation.operation_id
        and all(row in witnesses for row in (
            repair_required + repair_produced + repair_missing
        ))
        and all(row in live_by_id for row in repair_present),
        "repair replay references an unknown literal endpoint",
    )
    _require(
        _canonical_multiset(witnesses[row] for row in repair_required)
        == handoff.repair_operation.required_terms
        and _canonical_multiset(witnesses[row] for row in repair_produced)
        == handoff.repair_operation.produced_terms,
        "repair replay changes the raw repair operation sides",
    )
    repair_adapters = _partition_required_multiset(
        required_ids=repair_required,
        present_occurrence_ids=repair_present,
        missing_ids=repair_missing, occurrence_by_id=live_by_id,
        witnesses=witnesses,
        supplied_adapters=repair.get("gauge_adapters"),
        label="conditional repair",
    )
    repair_ready, repair_disposition_reason = _independent_repair_disposition(
        attempted=repair_attempted, missing_ids=repair_missing,
        present_ids=repair_present, live_rows=live_rows,
        live_by_id=live_by_id, operation=handoff.repair_operation,
        formal_witness=formal_witness, formal_owner=formal_owner,
        remaining_ids=remaining,
    )
    _require(repair.get("ready") is repair_ready,
             "repair readiness differs from its exact preflight payload")

    success = outcome["status"] == "conditional_suffix"
    live_classes = {
        full_witness_class_id(_literal_witness(row["witness"]))
        for row in live_rows
    }
    expected_failure_reason: str | None
    expected_failure_collisions: tuple[int, ...] = ()
    expected_failure_missing: tuple[str, ...] = ()
    if success:
        expected_failure_reason = None
        _require(
            not missing_ids and not outcome["context_obstruction_charges"]
            and handoff.x_plus_class_id not in live_classes
            and handoff.r1_minus_class_id not in live_classes
            and resource_status == "committed" and not remaining
            and not collisions and 61_843 not in live_columns
            and repair_ready,
            "reported direct success fails clearance, ownership, or repair",
        )
    elif prefix_blocked:
        expected_failure_reason = str(prefix_admissibility["reason"])
        _require(
            not missing_ids and not collisions
            and outcome["failing_stage"] == "prefix_context_admissibility"
            and not repair_attempted and not repair_ready,
            "blocked prefix entered pair composition or repair",
        )
    elif outcome["failing_stage"] == "pair_interface_clearance":
        expected_failure_reason = "unconsumed_pair_prerequisite"
        _require(
            bool({handoff.x_plus_class_id, handoff.r1_minus_class_id}
                 & live_classes)
            and not repair_attempted and not repair_ready
            and repair_disposition_reason is None
            and resource_status == "committed" and not remaining
            and used == universe and not collisions,
            "pair-interface failure has no live distinguished prerequisite",
        )
    elif outcome["failing_stage"] == "conditional_repair_preflight":
        expected_failure_reason = repair_disposition_reason
        expected_failure_missing = repair_missing
        _require(
            repair_attempted and not repair_ready
            and not ({handoff.x_plus_class_id,
                      handoff.r1_minus_class_id} & live_classes)
            and resource_status == "committed" and not remaining
            and used == universe
            and type(expected_failure_reason) is str
            and expected_failure_reason != "ready",
            "repair failure skips pair clearance or has no failed preflight",
        )
    else:
        _require(
            normalized_steps and independent_step_dispositions,
            "direct failure has no independently replayed terminal step",
        )
        expected_failure_reason, expected_failure_collisions = (
            independent_step_dispositions[-1]
        )
        expected_failure_missing = tuple(
            str(row) for row in normalized_steps[-1]["missing_witness_ids"]
        )
        _require(
            type(expected_failure_reason) is str
            and bool(expected_failure_reason)
            and not repair_attempted and not repair_ready
            and repair_disposition_reason is None,
            "terminal pair-step failure has no independent first-locus gate",
        )

    _check_exact_direct_failure_contract(
        outcome=outcome, expected_reason=expected_failure_reason,
        expected_collision_columns=expected_failure_collisions,
        expected_missing_ids=expected_failure_missing,
        remaining_resource_ids=remaining, success=success,
    )

    # The route-level demand is a projection of one independently checked
    # failure locus.  It is not a second producer-supplied description of the
    # same failure: allowing those two ledgers to differ lets a producer
    # replace the actual blocked-step witness with any absent registry witness
    # and thereby steer residual minimisation and provider enumeration.
    if (prefix_blocked or success
            or outcome["failing_stage"] == "pair_interface_clearance"):
        expected_route_required: tuple[str, ...] = ()
        expected_route_present: tuple[str, ...] = ()
        expected_route_missing: tuple[str, ...] = ()
        expected_route_adapters: list[dict[str, object]] = []
    elif outcome["failing_stage"] == "conditional_repair_preflight":
        expected_route_required = repair_required
        expected_route_present = repair_present
        expected_route_missing = repair_missing
        expected_route_adapters = repair_adapters
    else:
        _require(
            normalized_steps
            and normalized_steps[-1]["step_role"]
            == outcome["failing_stage"]
            and normalized_steps[-1]["status"] in {"blocked", "rolled_back"},
            "direct route has no checked terminal failure locus",
        )
        failed_step = normalized_steps[-1]
        expected_route_required = tuple(
            str(row) for row in failed_step["required_witness_ids"]
        )
        expected_route_present = tuple(
            str(row) for row in failed_step["selected_occurrence_ids"]
        )
        expected_route_missing = tuple(
            str(row) for row in failed_step["missing_witness_ids"]
        )
        expected_route_adapters = list(failed_step["gauge_adapters"])
    _require(
        required_ids == expected_route_required
        and present_ids == expected_route_present
        and missing_ids == expected_route_missing
        and adapters == expected_route_adapters,
        "direct route demand differs from its checked failure locus",
    )

    normalized = {
        "required_witness_ids": list(required_ids),
        "present_occurrence_ids": list(present_ids),
        "missing_witness_ids": list(missing_ids),
        "extra_witness_ids": list(extra_ids),
        "gauge_adapters": adapters,
        "pre_occurrences": pre_rows, "live_occurrences": live_rows,
        "steps": normalized_steps,
        "transaction": {
            "attempted_occurrence_ids": list(attempted),
            "committed_occurrence_ids": list(committed),
            "rolled_back_occurrence_ids": list(rolled_back),
        },
        "resources": {
            "chart_id": resource_chart_id,
            "contract_id": resource_contract_id,
            "universe_ids": list(universe), "remaining_ids": list(remaining),
            "used_ids": list(used), "attempted_ids": list(resource_attempted),
            "committed_ids": list(resource_committed),
            "rolled_back_ids": list(resource_rolled_back),
            "status": resource_status,
        },
        "formal_obligation": {
            "witness_id": formal_witness_id, "owner": formal_owner,
            "visible": True,
        },
        "protected_rows": protected_rows,
        "column_states": column_states,
        "collision_columns": list(collisions),
        "source_future_id": source_future_id,
        "boundary_entries": [list(row) for row in boundary],
        "goal_pairs": [list(row) for row in goals],
        "repair": {
            "attempted": repair_attempted,
            "operation_id": repair_operation_id,
            "required_witness_ids": list(repair_required),
            "produced_witness_ids": list(repair_produced),
            "present_occurrence_ids": list(repair_present),
            "missing_witness_ids": list(repair_missing),
            "gauge_adapters": repair_adapters, "ready": repair_ready,
        },
    }
    _require(dict(raw) == normalized,
             "direct replay payload is noncanonical or carries unchecked fields")
    normalized["contract_key"] = (
        source_future_id, boundary, goals, resource_contract_id,
    )
    return normalized


def _expected_direct_cooutput_fates(
    *, outcome: Mapping[str, object], replay: Mapping[str, object],
    witnesses: Mapping[str, TermWitness],
    atomic_variant: Mapping[str, object] | None,
) -> list[dict[str, object]]:
    """Derive the complete arm-cooutput ledger from the checked transition."""

    pre_rows = tuple(replay["pre_occurrences"])
    terminal_ids = {
        str(row["occurrence_id"]) for row in replay["live_occurrences"]
    }
    consumed = set(replay["transaction"]["committed_occurrence_ids"])
    canceled = {
        str(occurrence_id)
        for step in replay["steps"]
        for pair in step["canceled_occurrence_pairs"]
        for occurrence_id in pair
    }
    required_classes = {
        full_witness_class_id(witnesses[str(witness_id)])
        for step in replay["steps"]
        for witness_id in step["required_witness_ids"]
    }
    collision_columns = set(replay["collision_columns"])
    owner_resource_blocked: set[str] = set()
    if (outcome["failure_reason"]
            == "atomic_ownerless_external_output_component"):
        _require(atomic_variant is not None,
                 "atomic owner obstruction has no checked variant")
        pending = list(pre_rows)
        for wanted in _canonical_multiset(
            _literal_witness(row)
            for row in atomic_variant["external_required_terms"]
        ):
            index = next((index for index, actual in enumerate(pending)
                          if _literal_witness(actual["witness"]) == wanted), None)
            if index is None:
                wanted_class = full_witness_class_id(wanted)
                index = next((index for index, actual in enumerate(pending)
                              if full_witness_class_id(_literal_witness(
                                  actual["witness"]
                              )) == wanted_class), None)
            if index is not None:
                owner_resource_blocked.add(str(
                    pending.pop(index)["occurrence_id"]
                ))

    rows = []
    for occurrence in pre_rows:
        if occurrence["origin"] != "arm_cooutput":
            continue
        occurrence_id = str(occurrence["occurrence_id"])
        witness = _literal_witness(occurrence["witness"])
        roles = ["available_companion"]
        if full_witness_class_id(witness) in required_classes:
            roles.append("catalyst")
        if occurrence_id in consumed:
            roles.append("consumed_input")
        if occurrence_id in canceled:
            roles.append("internal_cancellation_partner")
        if witness.column in collision_columns:
            roles.append("transient_collision")
        if occurrence_id in owner_resource_blocked:
            roles.append("owner_resource_obstruction")
        if occurrence_id in terminal_ids and len(roles) == 1:
            roles.append("untouched")
        disposition = (
            "canceled" if occurrence_id in canceled else
            "blocks" if (witness.column in collision_columns
                         or occurrence_id in owner_resource_blocked) else
            "consumed" if occurrence_id in consumed else "survives"
        )
        payload = {
            "schema": "plan24_cooutput_fate_v1",
            "occurrence_id": occurrence_id, "stage_roles": roles,
            "terminal_disposition": disposition,
        }
        rows.append({**payload, "fate_id": stable_digest(payload)})
    return sorted(rows, key=lambda row: str(row["fate_id"]))


def _normalize_direct_evidence(
    value: object, algebra: IndependentDirectAlgebra, handoff: RawHandoff,
    raw_handoff: Mapping[str, object],
) -> dict[str, object]:
    supplied = _mapping(value, "direct evidence")
    normalized_witnesses, witness_by_id = _normalize_witness_registry(
        supplied.get("witnesses"), "direct witness registry",
    )
    pair_rows = _rows(supplied.get("pairs"), "direct pair evidence")
    independent_pairs = {
        (row.consumer_operation_id, row.chart_operation_id): row
        for row in algebra.atomic_pairs
    }
    normalized_pairs = []
    pair_variants: dict[str, tuple[str, ...]] = {}
    pair_variant_rows: dict[str, dict[str, dict[str, object]]] = {}
    pair_chart_ids: dict[str, str] = {}
    pair_consumer_ids: dict[str, str] = {}
    seen_operation_pairs = set()
    all_variant_ids = set()
    for raw in pair_rows:
        pair_id = raw.get("pair_id")
        consumer_id = raw.get("consumer_operation_id")
        chart_id = raw.get("chart_operation_id")
        _require(
            _valid_id(pair_id) and _valid_id(consumer_id)
            and _valid_id(chart_id),
            "direct pair evidence lost an exact operation ID",
        )
        operation_pair = (str(consumer_id), str(chart_id))
        _require(operation_pair in independent_pairs
                 and operation_pair not in seen_operation_pairs,
                 "direct pair evidence mutates or duplicates the 3x4 product")
        seen_operation_pairs.add(operation_pair)
        independent = independent_pairs[operation_pair]
        expected_variants = _producer_atomic_variant_rows(
            str(pair_id), handoff.consumer_operation_by_id[str(consumer_id)],
            handoff.chart_operation_by_id[str(chart_id)],
            handoff.chart_contract_by_id[str(chart_id)],
        )
        _require(
            raw.get("variants") == list(expected_variants),
            "atomic variant family differs from all maximum matchings",
        )
        variants = tuple(
            str(row["variant_id"]) for row in expected_variants
        )
        _require(
            raw.get("variant_ids") == list(variants),
            "atomic variant ID shelf differs from all maximum matchings",
        )
        _require(not (set(variants) & all_variant_ids),
                 "an atomic variant is shared between pair cells")
        all_variant_ids.update(variants)
        expected = independent.summary()
        matching_count = raw.get("literal_cancellation_matching_count")
        _require(
            matching_count == expected["literal_cancellation_matching_count"]
            and len(variants) == matching_count,
            "atomic variant count differs from literal cancellation matchings",
        )
        counters = {}
        for name in (
            "raw_required_class_counts", "raw_produced_class_counts",
            "required_class_counts", "produced_class_counts",
            "canceled_class_counts",
        ):
            counters[name] = _class_counter_payload(raw.get(name), name)
            _require(
                [list(row) for row in counters[name]] == expected[name],
                "atomic counter multiplicity differs from raw composition",
            )
        pair_variants[str(pair_id)] = variants
        pair_variant_rows[str(pair_id)] = {
            str(row["variant_id"]): row for row in expected_variants
        }
        pair_chart_ids[str(pair_id)] = str(chart_id)
        pair_consumer_ids[str(pair_id)] = str(consumer_id)
        normalized_pairs.append({
            "pair_id": pair_id,
            "consumer_operation_id": consumer_id,
            "chart_operation_id": chart_id,
            **{name: [list(row) for row in counters[name]]
               for name in counters},
            "literal_cancellation_matching_count": matching_count,
            "variant_ids": list(variants),
            "variants": list(expected_variants),
        })
    normalized_pairs.sort(key=lambda row: str(row["pair_id"]))
    _require(
        len(normalized_pairs) == 12
        and len(pair_variants) == 12
        and seen_operation_pairs == set(independent_pairs),
        "direct evidence does not contain all 12 atomic counters",
    )

    outcome_rows = _rows(supplied.get("outcomes"), "direct outcomes")
    normalized_outcomes = []
    outcome_by_id: dict[str, dict[str, object]] = {}
    logical: dict[tuple[str, str, str], list[dict[str, object]]] = {}
    arm_cooutputs: dict[str, int] = {}
    contract_keys = set()
    referenced_witness_ids = set()
    expected_prestates = {
        str(cut_id): _expected_arm_prestate(
            cut_id=str(cut_id), handoff=handoff,
            raw_handoff=raw_handoff,
        )
        for cut_id in raw_handoff["entrance_by_cut"]
    }
    prefix_by_arm = raw_handoff.get("prefix_admissibility_by_arm")
    _require(isinstance(prefix_by_arm, Mapping),
             "direct evidence lost the checked prefix ledger")
    for raw in outcome_rows:
        outcome_id = raw.get("outcome_id")
        pair_id = raw.get("pair_id")
        arm_id = raw.get("arm_id")
        mode = raw.get("mode")
        variant = raw.get("atomic_variant_id")
        status = raw.get("status")
        _require(
            _valid_id(outcome_id) and str(outcome_id) not in outcome_by_id
            and pair_id in pair_variants and _valid_id(arm_id)
            and mode in {"R_then_X", "X_then_R", "atomic"}
            and status in {
                "conditional_suffix", "blocked", "context_obstruction",
            },
            "direct outcome mutates a pair, mode, arm, or status",
        )
        _require(arm_id in prefix_by_arm,
                 "direct outcome names an unknown prefix admissibility")
        prefix_admissibility = prefix_by_arm[str(arm_id)]
        _require(isinstance(prefix_admissibility, Mapping),
                 "direct prefix admissibility is malformed")
        prefix_admissibility_id = raw.get("prefix_admissibility_id")
        prefix_admissibility_status = raw.get(
            "prefix_admissibility_status"
        )
        prefix_admissibility_reason = raw.get(
            "prefix_admissibility_reason"
        )
        _require(
            prefix_admissibility_id
            == prefix_admissibility["admissibility_id"]
            and prefix_admissibility_status
            == prefix_admissibility["status"]
            and prefix_admissibility_reason
            == prefix_admissibility["reason"],
            "direct outcome is rebound from its protected prefix fact",
        )
        if mode == "atomic":
            _require(_valid_id(variant)
                     and variant in pair_variants[str(pair_id)],
                     "atomic outcome has no literal cancellation variant")
            expected_atomic_arity = len(
                pair_variant_rows[str(pair_id)][str(variant)][
                    "external_required_terms"
                ]
            )
        else:
            _require(variant is None,
                     "ordered outcome carries an atomic variant")
            expected_atomic_arity = 0
        missing = _id_rows(
            raw.get("missing_witness_ids"), "direct missing multiset",
            unique=False,
        )
        baseline = _id_rows(
            raw.get("baseline_missing_witness_ids"),
            "direct baseline multiset", unique=False,
        )
        charges = _label_rows(
            raw.get("context_obstruction_charges"),
            "direct context charges",
        )
        baseline_charges = _label_rows(
            raw.get("baseline_context_obstruction_charges"),
            "direct baseline context charges",
        )
        failing_stage = raw.get("failing_stage")
        failure_reason = raw.get("failure_reason")
        remaining_roles = _ordered_labels(
            raw.get("remaining_suffix_roles"),
            "direct remaining suffix roles",
        )
        peak = raw.get("frontier_peak")
        cooutputs = raw.get("cooutput_count")
        cooutput_fates = [
            _normalize_cooutput_fate(item) for item in _rows(
                raw.get("cooutput_fates"), "direct cooutput fates",
            )
        ]
        cooutput_fates.sort(key=lambda item: str(item["fate_id"]))
        atomic_arity = raw.get("atomic_interface_arity")
        _require(
            type(peak) is int and peak >= 0
            and type(cooutputs) is int and cooutputs in {0, 1}
            and len(cooutput_fates) == cooutputs
            and atomic_arity == expected_atomic_arity
            and (
                status == "conditional_suffix" and not missing and not charges
                and failing_stage is None and failure_reason is None
                and not remaining_roles
                or status != "conditional_suffix"
                and (bool(missing) or bool(charges))
                and type(failing_stage) is str and bool(failing_stage)
                and type(failure_reason) is str and bool(failure_reason)
                and remaining_roles == _expected_remaining_roles(
                    str(mode), str(failing_stage),
                )
            ),
            "direct outcome loses its residual multiplicity or context charge",
        )
        if prefix_admissibility_status == "context_blocked":
            _require(
                status == "context_obstruction" and not missing
                and charges == (
                    f"reason:{prefix_admissibility_reason}",
                )
                and failing_stage == "prefix_context_admissibility"
                and failure_reason == prefix_admissibility_reason
                and not baseline
                and baseline_charges == charges,
                "blocked prefix entered pair composition or lost its charge",
            )
        previous = arm_cooutputs.setdefault(str(arm_id), cooutputs)
        _require(previous == cooutputs,
                 "one arm changes its cooutput context between modes")
        entrance_by_cut = raw_handoff["entrance_by_cut"]
        _require(
            isinstance(entrance_by_cut, Mapping) and arm_id in entrance_by_cut
            and cooutputs == len(entrance_by_cut[str(arm_id)][
                "visible_cooutput_terms"
            ]),
            "direct outcome is not bound to one raw entrance cut",
        )
        row = {
            "outcome_id": outcome_id, "pair_id": pair_id,
            "arm_id": arm_id, "mode": mode,
            "prefix_admissibility_id": prefix_admissibility_id,
            "prefix_admissibility_status": prefix_admissibility_status,
            "prefix_admissibility_reason": prefix_admissibility_reason,
            "atomic_variant_id": variant, "status": status,
            "missing_witness_ids": list(missing),
            "baseline_missing_witness_ids": list(baseline),
            "context_obstruction_charges": list(charges),
            "baseline_context_obstruction_charges": list(baseline_charges),
            "failing_stage": failing_stage,
            "failure_reason": failure_reason,
            "remaining_suffix_roles": list(remaining_roles),
            "frontier_peak": peak, "cooutput_count": cooutputs,
            "cooutput_fates": cooutput_fates,
            "atomic_interface_arity": atomic_arity,
        }
        replay = _normalize_direct_replay(
            raw.get("replay"), outcome=row, witnesses=witness_by_id,
            handoff=handoff, chart_contract=handoff.chart_contract_by_id[
                pair_chart_ids[str(pair_id)]
            ],
            expected_pre_occurrences=expected_prestates[str(arm_id)][0],
            expected_formal_owner=expected_prestates[str(arm_id)][1],
            consumer_operation=handoff.consumer_operation_by_id[
                pair_consumer_ids[str(pair_id)]
            ],
            chart_operation=handoff.chart_operation_by_id[
                pair_chart_ids[str(pair_id)]
            ],
            atomic_variant=(
                None if variant is None else
                pair_variant_rows[str(pair_id)][str(variant)]
            ),
            prefix_admissibility=prefix_admissibility,
            expected_prefix_peak=max(
                len(handoff.source_occurrences),
                len(handoff.source_occurrences)
                - len(entrance_by_cut[str(arm_id)]["source_present"])
                + len(entrance_by_cut[str(arm_id)]["produced_terms"]),
                len(handoff.source_occurrences)
                - len(entrance_by_cut[str(arm_id)]["source_present"])
                + len(entrance_by_cut[str(arm_id)]["produced_terms"])
                - 1 + len(handoff.expansion_operation.produced_terms),
            ),
        )
        _require(
            replay["formal_obligation"]["witness_id"]
            == entrance_by_cut[str(arm_id)]["missing_witness"]["term_sha256"],
            "direct route changes its raw cut's non-live formal witness",
        )
        _require(
            cooutput_fates == _expected_direct_cooutput_fates(
                outcome=row, replay=replay, witnesses=witness_by_id,
                atomic_variant=(
                    None if variant is None else
                    pair_variant_rows[str(pair_id)][str(variant)]
                ),
            ),
            "direct cooutput fates differ from the literal transition ledger",
        )
        contract_keys.add(replay.pop("contract_key"))
        row["replay"] = replay
        referenced_witness_ids.update(replay["required_witness_ids"])
        referenced_witness_ids.update(replay["missing_witness_ids"])
        referenced_witness_ids.update(replay["extra_witness_ids"])
        referenced_witness_ids.update(
            item["witness"]["term_sha256"] for name in (
                "pre_occurrences", "live_occurrences",
            ) for item in replay[name]
        )
        for step in replay["steps"]:
            referenced_witness_ids.update(step["required_witness_ids"])
            referenced_witness_ids.update(step["produced_witness_ids"])
            referenced_witness_ids.update(step["missing_witness_ids"])
            referenced_witness_ids.update(
                item["witness"]["term_sha256"]
                for item in step["output_occurrences"]
            )
        referenced_witness_ids.add(
            replay["formal_obligation"]["witness_id"]
        )
        referenced_witness_ids.update(
            replay["repair"]["required_witness_ids"]
        )
        referenced_witness_ids.update(
            replay["repair"]["produced_witness_ids"]
        )
        referenced_witness_ids.update(
            replay["repair"]["missing_witness_ids"]
        )
        outcome_by_id[str(outcome_id)] = row
        logical.setdefault(
            (str(pair_id), str(mode), str(arm_id)), [],
        ).append(row)
        normalized_outcomes.append(row)
    normalized_outcomes.sort(key=lambda row: str(row["outcome_id"]))

    # The scientific comparison baseline is the unique checked R_then_X
    # route for a fixed pair/arm context.  Rebuild it after every route has
    # been normalized; otherwise producer-controlled baseline counters can
    # manufacture or suppress strict improvements without changing a replay.
    baseline_by_pair_arm: dict[
        tuple[str, str], tuple[tuple[str, ...], tuple[str, ...]]
    ] = {}
    for row in normalized_outcomes:
        if row["mode"] != "R_then_X":
            continue
        key = (str(row["pair_id"]), str(row["arm_id"]))
        _require(key not in baseline_by_pair_arm,
                 "one pair/arm context has multiple ordered baselines")
        baseline_by_pair_arm[key] = (
            tuple(str(item) for item in row["missing_witness_ids"]),
            tuple(str(item)
                  for item in row["context_obstruction_charges"]),
        )
    _require(
        len(baseline_by_pair_arm) == len(pair_variants) * len(arm_cooutputs),
        "direct evidence has no unique ordered baseline per pair/arm",
    )
    for row in normalized_outcomes:
        expected_missing, expected_charges = baseline_by_pair_arm[
            (str(row["pair_id"]), str(row["arm_id"]))
        ]
        _require(
            tuple(str(item)
                  for item in row["baseline_missing_witness_ids"])
            == expected_missing
            and tuple(str(item) for item in row[
                "baseline_context_obstruction_charges"
            ]) == expected_charges,
            "direct baseline differs from the checked R_then_X route",
        )
    _require(
        len(contract_keys) == len(handoff.chart_ids)
        and set(witness_by_id) == referenced_witness_ids,
        "direct replays lose a chart resource contract or leave witnesses unbound",
    )
    _require(
        len(arm_cooutputs) == 7
        and Counter(arm_cooutputs.values()) == Counter({0: 1, 1: 6}),
        "direct evidence changed the seven-arm 1+6 cooutput split",
    )

    # Plan-18 defect masks are annotations only, but every row is recomputed
    # from the literal raw source and the checked seam occurrence state.
    from u3_plan18_cover import defect_profile

    source_profile = defect_profile(
        _canonical_multiset(handoff.source_witnesses),
        boundary_entries=handoff.source_boundary_entries,
    )
    expected_annotations = []
    for outcome in normalized_outcomes:
        seam_terms = _canonical_multiset(
            _literal_witness(row["witness"])
            for row in outcome["replay"]["live_occurrences"]
        )
        seam_profile = defect_profile(
            seam_terms, boundary_entries=handoff.source_boundary_entries,
        )
        source_v = tuple(source_profile.v_cells)
        seam_v = tuple(seam_profile.v_cells)
        payload = {
            "schema": "plan24_direct_defect_annotation_v1",
            "outcome_id": outcome["outcome_id"],
            "source_V": list(source_v),
            "source_U0": list(source_profile.u0_cells),
            "source_U1": list(source_profile.u1_cells),
            "seam_V": list(seam_v),
            "seam_U0": list(seam_profile.u0_cells),
            "seam_U1": list(seam_profile.u1_cells),
            "repaired_old_V": list(sorted(set(source_v) - set(seam_v))),
            "damaged_V": list(sorted(set(seam_v) - set(source_v))),
            "source_profile_id": source_profile.input_binding,
            "seam_profile_id": seam_profile.input_binding,
            "annotation_only": True,
        }
        expected_annotations.append({
            **payload, "annotation_id": stable_digest(payload),
        })
    expected_annotations.sort(key=lambda row: str(row["outcome_id"]))
    supplied_annotations = [dict(row) for row in _rows(
        supplied.get("defect_annotations"), "direct defect annotations",
    )]
    supplied_annotations.sort(key=lambda row: str(row.get("outcome_id")))
    _require(
        supplied_annotations == expected_annotations,
        "direct defect annotations differ from literal seam profiles",
    )
    expected_logical = {
        (pair_id, mode, arm_id)
        for pair_id in pair_variants
        for mode in ("R_then_X", "X_then_R", "atomic")
        for arm_id in arm_cooutputs
    }
    _require(set(logical) == expected_logical,
             "direct evidence does not contain the complete 252 trial product")
    for (pair_id, mode, _arm_id), rows in logical.items():
        if mode == "atomic":
            _require(
                {str(row["atomic_variant_id"]) for row in rows}
                == set(pair_variants[pair_id])
                and len(rows) == len(pair_variants[pair_id]),
                "atomic logical trial lost or duplicated a nested variant",
            )
        else:
            _require(len(rows) == 1,
                     "ordered logical trial is duplicated or missing")
    derived_counts = {
        "pair_count": len(pair_variants),
        "abstract_mode_count": 3 * len(pair_variants),
        "logical_trial_count": len(logical),
        "sequential_logical_trial_count": sum(
            mode != "atomic" for _pair, mode, _arm in logical
        ),
        "atomic_logical_trial_count": sum(
            mode == "atomic" for _pair, mode, _arm in logical
        ),
        "prefix_blocked_logical_trial_count": sum(
            prefix_by_arm[arm_id]["status"] == "context_blocked"
            for _pair, _mode, arm_id in logical
        ),
        "materialized_prefix_logical_trial_count": sum(
            prefix_by_arm[arm_id]["status"] == "admissible"
            for _pair, _mode, arm_id in logical
        ),
        "route_outcome_count": len(normalized_outcomes),
        "atomic_variant_outcome_count": sum(
            row["mode"] == "atomic" for row in normalized_outcomes
        ),
        "success_outcome_count": sum(
            row["status"] == "conditional_suffix"
            for row in normalized_outcomes
        ),
    }
    _require(
        derived_counts["logical_trial_count"] == 252
        and derived_counts["sequential_logical_trial_count"] == 168
        and derived_counts["atomic_logical_trial_count"] == 84
        and dict(_mapping(supplied.get("counts"), "direct counts"))
        == derived_counts,
        "direct stated counts differ from literal pair/mode/variant rows",
    )
    digest_payload = {
        "schema": "plan24_independent_direct_evidence_v1",
        "witnesses": normalized_witnesses,
        "pairs": normalized_pairs, "outcomes": normalized_outcomes,
        "defect_annotations": expected_annotations,
        "counts": derived_counts,
    }
    digest = stable_digest(digest_payload)
    _require(supplied.get("digest") == digest,
             "direct evidence digest differs from its literal payload")
    return {
        **digest_payload, "digest": digest,
        "outcome_by_id": outcome_by_id,
        "pair_variants": pair_variants,
        "pair_variant_rows": pair_variant_rows,
        "pair_chart_ids": pair_chart_ids,
        "pair_consumer_ids": pair_consumer_ids,
        "arm_cooutputs": arm_cooutputs,
        "witness_by_id": witness_by_id,
    }


def _normalize_inverse_controls(
    value: object, handoff: RawHandoff,
    raw_handoff: Mapping[str, object],
) -> dict[str, object]:
    supplied = _mapping(value, "inverse-control evidence")
    _require(
        supplied.get("schema")
        == "plan24_independent_inverse_control_evidence_v1",
        "inverse-control evidence has the wrong schema",
    )
    disposition_by_mode = {
        "R_then_X": "known_X_loss",
        "X_then_R": "shared_input_defect",
        "atomic": "missing_second_X",
    }
    operation_by_cut = raw_handoff["operation_by_cut"]
    entrance_by_cut = raw_handoff["entrance_by_cut"]
    prefix_by_arm = raw_handoff.get("prefix_admissibility_by_arm")
    _require(isinstance(operation_by_cut, Mapping)
             and isinstance(entrance_by_cut, Mapping)
             and isinstance(prefix_by_arm, Mapping),
             "raw cut map is unavailable to inverse controls")
    arm_ids = set(operation_by_cut)
    descriptor_by_id = {}
    descriptor_keys = set()
    normalized_descriptors = []
    legacy_by_arm_chart: dict[tuple[str, str], str] = {}
    for raw in _rows(supplied.get("descriptors"), "inverse descriptors"):
        mode = raw.get("mode")
        arm_id = raw.get("arm_id")
        chart_id = raw.get("chart_item_id")
        legacy_ids = _id_rows(
            raw.get("legacy_regression_ids"), "inverse legacy regression IDs",
            unique=True,
        )
        payload = {
            "schema": "plan24_inverse_control_descriptor_v1",
            "arm_id": arm_id, "chart_item_id": chart_id,
            "consumer_operation_id": raw.get("consumer_operation_id"),
            "mode": mode, "expected_disposition": raw.get(
                "expected_disposition"
            ),
            "legacy_regression_ids": list(legacy_ids),
            "scientific_candidate": False,
        }
        key = (str(arm_id), str(chart_id), str(mode))
        _require(
            arm_id in arm_ids and chart_id in handoff.chart_ids
            and raw.get("consumer_operation_id") == handoff.inverse_consumer_id
            and mode in disposition_by_mode
            and payload["expected_disposition"] == disposition_by_mode[mode]
            and len(legacy_ids) == 1 and key not in descriptor_keys
            and raw.get("descriptor_id") == stable_digest(payload),
            "inverse descriptor changes the 7x4x3 raw control design",
        )
        legacy_key = (str(arm_id), str(chart_id))
        prior = legacy_by_arm_chart.setdefault(legacy_key, legacy_ids[0])
        _require(prior == legacy_ids[0],
                 "inverse modes disagree on their inherited regression")
        descriptor_keys.add(key)
        normalized = {**payload, "descriptor_id": raw.get("descriptor_id")}
        descriptor_by_id[str(raw.get("descriptor_id"))] = normalized
        normalized_descriptors.append(normalized)
    normalized_descriptors.sort(key=lambda row: str(row["descriptor_id"]))
    _require(
        descriptor_keys == {
            (arm_id, chart_id, mode)
            for arm_id in arm_ids for chart_id in handoff.chart_ids
            for mode in disposition_by_mode
        }
        and len(set(legacy_by_arm_chart.values())) == 28,
        "inverse descriptors omit a control or collapse legacy regressions",
    )

    replay_by_descriptor = set()
    normalized_replays = []
    formal_by_arm: dict[str, dict[str, object]] = {}
    pair_by_chart: dict[str, str] = {}
    atomic_slot_by_chart: dict[str, str] = {}
    for raw in _rows(supplied.get("replays"), "inverse control replays"):
        descriptor_id = raw.get("descriptor_id")
        _require(descriptor_id in descriptor_by_id
                 and descriptor_id not in replay_by_descriptor,
                 "inverse replay duplicates or invents a descriptor")
        descriptor = descriptor_by_id[str(descriptor_id)]
        chart_id = str(descriptor["chart_item_id"])
        mode = str(descriptor["mode"])
        chart = handoff.chart_operation_by_id[chart_id]
        inverse = handoff.consumer_operation_by_id[handoff.inverse_consumer_id]
        attempt = _normalize_pair_attempt(raw.get("attempt"))
        missing_witnesses = tuple(attempt.pop("missing_witnesses"))
        before, before_occurrences = _normalize_relative_state(
            raw.get("before_state"), "inverse before state",
        )
        seam, seam_occurrences = _normalize_relative_state(
            raw.get("seam_state"), "inverse seam state",
        )
        expected_disposition = disposition_by_mode[mode]
        prefix_admissibility = prefix_by_arm[str(descriptor["arm_id"])]
        _require(isinstance(prefix_admissibility, Mapping)
                 and attempt["prefix_admissibility_id"]
                 == prefix_admissibility["admissibility_id"],
                 "inverse control is rebound from its prefix admissibility")
        _require(
            raw.get("expected_disposition") == expected_disposition
            and raw.get("observed_disposition") == expected_disposition
            and attempt["mode"] == mode
            and attempt["arm_id"] == descriptor["arm_id"]
            and attempt["before_state_id"] == before["state_id"]
            and attempt["formal_obligation_id"]
            == before["formal_obligation"]["obligation_id"]
            and before["arm_id"] == seam["arm_id"] == descriptor["arm_id"]
            and before["source_future_id"] == seam["source_future_id"]
            == handoff.source_future_id
            and before["boundary_entries"] == seam["boundary_entries"]
            == [list(row) for row in handoff.source_boundary_entries]
            and before["goal_pairs"] == seam["goal_pairs"]
            == [list(row) for row in handoff.source_goal_pairs]
            and before["conditional_tensor_entries"]
            == seam["conditional_tensor_entries"],
            "inverse replay changes its descriptor or exact relative state",
        )
        formal = before["formal_obligation"]
        raw_entrance = entrance_by_cut[str(descriptor["arm_id"])]
        _require(
            formal == seam["formal_obligation"]
            and formal["cut_id"] == descriptor["arm_id"]
            and formal["entrance_operation_id"]
            == operation_by_cut[str(descriptor["arm_id"])]
            and formal["witness"] == raw_entrance["missing_witness"],
            "inverse control changes its grounded cut obligation",
        )
        expected_pre, expected_owner, expected_cut_provenance = (
            _expected_arm_prestate(
                cut_id=str(descriptor["arm_id"]), handoff=handoff,
                raw_handoff=raw_handoff,
            )
        )
        expected_occurrences = _public_relative_rows(expected_pre)
        expected_formal = _expected_formal_obligation(
            cut_id=str(descriptor["arm_id"]), entrance=raw_entrance,
            formal_owner=expected_owner,
            provenance=expected_cut_provenance,
        )
        source_count = len(handoff.source_occurrences)
        source_binding_count = len(raw_entrance["source_present"])
        entrance_output_count = len(raw_entrance["produced_terms"])
        expected_peak = max(
            source_count,
            source_count - source_binding_count + entrance_output_count,
            source_count - source_binding_count + entrance_output_count - 1
            + len(handoff.expansion_operation.produced_terms),
        )
        _require(
            before["live_occurrences"] == expected_occurrences
            and before["formal_obligation"] == expected_formal
            and before["source_tensor_entries"]
            == [list(row) for row in term_sum(handoff.source_witnesses)]
            and before["conditional_tensor_entries"]
            == [list(row) for row in term_sum(tuple(
                _literal_witness(row["witness"])
                for row in expected_occurrences
            ))]
            and before["remaining_resource_ids"]
            == list(handoff.chart_contract_by_id[chart_id].resource_ids)
            and before["used_resource_ids"] == []
            and before["path_ids"] == [
                raw_entrance["operation_id"],
                handoff.expansion_operation.operation_id,
            ]
            and before["step_kinds"] == ["relative", "macro"]
            and before["step_roles"] == [
                "formal_A_entrance", "direct_A_expansion",
            ]
            and before["peak_weight"] == expected_peak,
            "inverse before-state is not the grounded raw arm prestate",
        )
        prior_formal = formal_by_arm.setdefault(
            str(descriptor["arm_id"]), formal,
        )
        _require(prior_formal == formal,
                 "one raw cut has multiple formal obligations")
        pair_prior = pair_by_chart.setdefault(chart_id, str(attempt["pair_id"]))
        _require(pair_prior == attempt["pair_id"],
                 "one inverse chart uses multiple control pair IDs")
        steps = []
        if mode != "atomic":
            sequence = (
                (("R1_consumer", inverse, None), ("X_chart", chart,
                                                   handoff.chart_contract_by_id[chart_id]))
                if mode == "R_then_X" else
                (("X_chart", chart, handoff.chart_contract_by_id[chart_id]),
                 ("R1_consumer", inverse, None))
            )
            raw_steps = _rows(raw.get("causal_steps"), "inverse causal steps")
            _require(len(raw_steps) == 2,
                     "ordered inverse replay is not a two-step observation")
            steps = [
                _normalize_inverse_step(
                    step, role=role, operation=operation, contract=contract,
                ) for step, (role, operation, contract)
                in zip(raw_steps, sequence, strict=True)
            ]
            step_missing = tuple(steps[1].pop("missing_witnesses"))
            first_role, first_operation, first_contract = sequence[0]
            expected_seam_rows, expected_consumed, expected_produced, \
                expected_gauges, _expected_canceled, expected_frontier = (
                    _replay_inverse_applied_step(
                        before["live_occurrences"], first_operation,
                        origin=("X_chart" if first_role == "X_chart"
                                else "R1_consumer"),
                    )
                )
            expected_remaining = (
                [] if first_role == "X_chart"
                else list(handoff.chart_contract_by_id[chart_id].resource_ids)
            )
            expected_used = (
                list(handoff.chart_contract_by_id[chart_id].resource_ids)
                if first_role == "X_chart" else []
            )
            expected_seam = _expected_post_expansion_state(
                before, occurrences=expected_seam_rows,
                remaining=expected_remaining, used=expected_used,
                operation_id=first_operation.operation_id,
                step_kind=("chart" if first_role == "X_chart" else "context"),
                step_role=first_role, pre_frontier=expected_frontier,
            )
            _selected_second, expected_second_missing, expected_second_gauges = (
                _expected_trace_selection(
                    expected_seam_rows, sequence[1][1].required_terms,
                )
            )
            expected_fates = _expected_occurrence_cooutput_fates(
                before_rows=before["live_occurrences"],
                terminal_rows=expected_seam_rows,
                consumed_occurrence_ids=expected_consumed,
                canceled_occurrence_pairs=_expected_canceled,
                required_terms=(
                    first_operation.required_terms
                    + sequence[1][1].required_terms
                ),
            )
            _require(not steps[0].pop("missing_witnesses")
                     and steps[0]["status"] == "applied"
                     and steps[1]["status"] == "blocked"
                     and steps[0]["before_state_id"] == before["state_id"]
                     and steps[0]["after_state_id"] == seam["state_id"]
                     and steps[1]["before_state_id"] == seam["state_id"]
                     and step_missing == missing_witnesses
                     and set(attempt["step_ids"])
                     == {str(row["step_id"]) for row in steps}
                     and attempt["common_trace_id"] == descriptor_id
                     and attempt["atomic_slot_id"] is None
                     and not attempt["atomic_variant_ids"]
                     and raw.get("atomic_required_x_multiplicity") is None,
                     "ordered inverse replay is not applied-then-blocked")
            _require(
                seam == expected_seam
                and tuple(steps[0]["consumed_occurrence_ids"])
                == expected_consumed
                and tuple(steps[0]["produced_occurrence_ids"])
                == expected_produced
                and tuple(steps[0]["gauge_adapter_ids"])
                == expected_gauges
                and steps[0]["pre_frontier_weight"] == expected_frontier
                and steps[0]["post_live_weight"] == len(expected_seam_rows)
                and tuple(row.term_sha256 for row in expected_second_missing)
                == tuple(row.term_sha256 for row in step_missing)
                and not steps[1]["consumed_occurrence_ids"]
                and not steps[1]["produced_occurrence_ids"]
                and tuple(steps[1]["gauge_adapter_ids"])
                == tuple(sorted(str(row["adapter_id"])
                                for row in expected_second_gauges)),
                "inverse causal steps do not replay their occurrence seam",
            )
        else:
            _require(raw.get("causal_steps") == []
                     and before == seam
                     and attempt["common_trace_id"] is None
                     and _valid_id(attempt["atomic_slot_id"])
                     and raw.get("atomic_required_x_multiplicity") == 2,
                     "atomic inverse replay lacks its unchanged two-X control")
            slot_prior = atomic_slot_by_chart.setdefault(
                chart_id, str(attempt["atomic_slot_id"]),
            )
            _require(slot_prior == attempt["atomic_slot_id"],
                     "one inverse chart uses multiple atomic slots")
            expected_variants = _producer_atomic_variant_rows(
                str(attempt["pair_id"]), inverse, chart,
                handoff.chart_contract_by_id[chart_id],
            )
            _require(
                attempt["atomic_variant_ids"]
                == sorted(str(row["variant_id"]) for row in expected_variants),
                "atomic inverse replay omits a maximum cancellation variant",
            )
            atomic_required = tuple(
                _literal_witness(row) for row in
                expected_variants[0]["external_required_terms"]
            )
            expected_fates = _expected_occurrence_cooutput_fates(
                before_rows=before["live_occurrences"],
                terminal_rows=before["live_occurrences"],
                required_terms=atomic_required,
            )
        _require(
            len(missing_witnesses) == 1
            and full_witness_class_id(missing_witnesses[0])
            == handoff.x_plus_class_id
            and attempt["failed_stage"] == (
                "X_chart" if mode == "R_then_X" else
                "R1_inverse" if mode == "X_then_R" else "atomic_R1_X"
            )
            and type(raw.get("failure_reason")) is str
            and bool(raw.get("failure_reason"))
            and raw.get("missing_literal_counter") == _literal_counter_payload(
                missing_witnesses
            )
            and raw.get("exact_729_replay") is True
            and raw.get("inverse_control") is True,
            "inverse replay loses its one-X failure mechanism",
        )
        _require(
            attempt["cooutput_fates"] == expected_fates,
            "inverse cooutput fates differ from the literal control replay",
        )
        replay_payload = {
            "schema": "plan24_inverse_control_replay_v1",
            "descriptor_id": descriptor_id,
            "expected_disposition": expected_disposition,
            "observed_disposition": expected_disposition,
            "attempt": attempt, "before_state": before, "seam_state": seam,
            "causal_steps": steps,
            "failure_reason": raw.get("failure_reason"),
            "missing_literal_counter": _literal_counter_payload(
                missing_witnesses
            ),
            "atomic_required_x_multiplicity": raw.get(
                "atomic_required_x_multiplicity"
            ),
            "exact_729_replay": True, "inverse_control": True,
        }
        _require(raw.get("replay_id") == stable_digest(replay_payload),
                 "inverse replay ID does not bind its full algebraic payload")
        normalized_replay = {**replay_payload, "replay_id": raw.get("replay_id")}
        _require(dict(raw) == normalized_replay,
                 "inverse replay carries unchecked fields")
        normalized_replays.append(normalized_replay)
        replay_by_descriptor.add(str(descriptor_id))
    normalized_replays.sort(key=lambda row: str(row["replay_id"]))
    _require(replay_by_descriptor == set(descriptor_by_id),
             "inverse controls are descriptors without 84 observed replays")
    coordinate_applicable_replay_count = sum(
        prefix_by_arm[str(row["attempt"]["arm_id"])]["status"]
        == "admissible"
        for row in normalized_replays
    )
    algebraic_only_replay_count = sum(
        prefix_by_arm[str(row["attempt"]["arm_id"])]["status"]
        == "context_blocked"
        for row in normalized_replays
    )
    derived_counts = {
        "descriptor_count": len(normalized_descriptors),
        "replay_count": len(normalized_replays),
        "coordinate_applicable_replay_count": (
            coordinate_applicable_replay_count
        ),
        "algebraic_only_replay_count": algebraic_only_replay_count,
        "mode_histogram": dict(sorted(Counter(
            str(row["attempt"]["mode"]) for row in normalized_replays
        ).items())),
        "expected_disposition_histogram": dict(sorted(Counter(
            str(row["expected_disposition"]) for row in normalized_replays
        ).items())),
        "observed_disposition_histogram": dict(sorted(Counter(
            str(row["observed_disposition"]) for row in normalized_replays
        ).items())),
        "failure_reason_histogram": dict(sorted(Counter(
            str(row["failure_reason"]) for row in normalized_replays
        ).items())),
    }
    expected_coordinate_count = 3 * len(handoff.chart_ids) * sum(
        row["status"] == "admissible" for row in prefix_by_arm.values()
    )
    expected_algebraic_count = 3 * len(handoff.chart_ids) * sum(
        row["status"] == "context_blocked"
        for row in prefix_by_arm.values()
    )
    _require(
        derived_counts["descriptor_count"] == 84
        and derived_counts["replay_count"] == 84
        and derived_counts["coordinate_applicable_replay_count"]
        == expected_coordinate_count
        and derived_counts["algebraic_only_replay_count"]
        == expected_algebraic_count
        and derived_counts["coordinate_applicable_replay_count"]
        + derived_counts["algebraic_only_replay_count"]
        == derived_counts["replay_count"]
        and derived_counts["mode_histogram"]
        == {"R_then_X": 28, "X_then_R": 28, "atomic": 28}
        and dict(_mapping(supplied.get("counts"), "inverse counts"))
        == derived_counts,
        "inverse-control counts differ from the rebuilt prefix split",
    )
    payload = {
        "schema": "plan24_independent_inverse_control_evidence_v1",
        "descriptors": normalized_descriptors, "replays": normalized_replays,
        "counts": derived_counts,
    }
    digest = stable_digest(payload)
    _require(supplied.get("digest") == digest,
             "inverse-control digest differs from the algebraic replay rows")
    return {**payload, "digest": digest,
            "legacy_by_arm_chart": legacy_by_arm_chart,
            "formal_by_arm": formal_by_arm}


def _expected_inherited_obstruction(
    *, cut_id: str, consumer_id: str, chart_id: str,
    handoff: RawHandoff, raw_handoff: Mapping[str, object],
) -> dict[str, object]:
    """Replay one legacy continuation until its first literal obstruction."""

    entrance_by_cut = raw_handoff["entrance_by_cut"]
    _require(isinstance(entrance_by_cut, Mapping)
             and cut_id in entrance_by_cut,
             "inherited replay names an unknown raw cut")
    entrance = entrance_by_cut[cut_id]
    _require(isinstance(entrance, Mapping),
             "inherited replay lost its raw entrance")
    consumer = handoff.consumer_operation_by_id[consumer_id]
    chart = handoff.chart_operation_by_id[chart_id]
    expected_pre, _owner, _provenance = _expected_arm_prestate(
        cut_id=cut_id, handoff=handoff, raw_handoff=raw_handoff,
    )
    before_rows = _public_relative_rows(expected_pre)
    cooutputs = tuple(sorted(
        str(row["term_sha256"])
        for row in entrance["visible_cooutput_terms"]
    ))

    selected, missing, _gauges = _expected_trace_selection(
        before_rows, consumer.required_terms,
    )
    if missing:
        seam_rows = before_rows
        failure_stage = "R1_consumer"
        reason = (
            "required_exact_source_partial" if selected
            else "required_exact_source_absent"
        )
    else:
        seam_rows, _consumed, _produced, _gauges, \
            _cancellations, _frontier = _replay_inverse_applied_step(
                before_rows, consumer, origin="R1_consumer",
            )
        chart_selected, chart_missing, _chart_gauges = (
            _expected_trace_selection(seam_rows, chart.required_terms)
        )
        _require(chart_missing,
                 "inherited continuation unexpectedly reaches its chart")
        failure_stage = "X_chart"
        reason = (
            "required_exact_source_partial" if chart_selected
            else "required_exact_source_absent"
        )
    live_witness_ids = {
        str(row["witness"]["term_sha256"]) for row in seam_rows
    }
    survivors = tuple(sorted(
        witness_id for witness_id in cooutputs
        if witness_id in live_witness_ids
    ))
    return {
        "failure_stage": failure_stage, "reason": reason,
        "cooutputs": cooutputs, "survivors": survivors,
        "fate": (
            "no_visible_cooutputs" if not cooutputs
            else "all_survive" if survivors == cooutputs
            else "some_consumed" if survivors else "all_consumed"
        ),
    }


def _normalize_inherited_contracts(
    value: object, handoff: RawHandoff,
    inverse: Mapping[str, object], raw_handoff: Mapping[str, object],
) -> dict[str, object]:
    supplied = _mapping(value, "inherited contract evidence")
    _require(
        supplied.get("schema") == "plan24_inherited_contract_evidence_v1",
        "inherited contract evidence has the wrong schema",
    )
    entrance_by_cut = raw_handoff["entrance_by_cut"]
    operation_by_cut = raw_handoff["operation_by_cut"]
    _require(isinstance(entrance_by_cut, Mapping)
             and isinstance(operation_by_cut, Mapping),
             "inherited contracts lost the raw cut map")
    consumers = set(handoff.noninverse_consumer_ids) | {
        handoff.inverse_consumer_id
    }
    expected_keys = {
        (arm_id, consumer_id, chart_id)
        for arm_id in entrance_by_cut for consumer_id in consumers
        for chart_id in handoff.chart_ids
    }
    normalized = []
    keys = set()
    contract_ids = set()
    for raw in _rows(supplied.get("rows"), "inherited contract rows"):
        cut_id = raw.get("cut_id")
        entrance_id = raw.get("entrance_operation_id")
        chart_id = raw.get("chart_item_id")
        consumer_id = raw.get("consumer_operation_id")
        cooutputs = _id_rows(
            raw.get("entrance_cooutput_witness_ids"),
            "inherited entrance cooutputs", unique=True,
        )
        survivors = _id_rows(
            raw.get("entrance_surviving_cooutput_witness_ids"),
            "inherited surviving cooutputs", unique=True,
        )
        contract_id = raw.get("contract_id")
        key = (str(cut_id), str(consumer_id), str(chart_id))
        expected = (
            _expected_inherited_obstruction(
                cut_id=str(cut_id), consumer_id=str(consumer_id),
                chart_id=str(chart_id), handoff=handoff,
                raw_handoff=raw_handoff,
            ) if key in expected_keys else None
        )
        expected_cooutputs = (
            () if expected is None else expected["cooutputs"]
        )
        expected_survivors = (
            () if expected is None else expected["survivors"]
        )
        inverse_row = consumer_id == handoff.inverse_consumer_id
        _require(
            _valid_id(contract_id) and contract_id not in contract_ids
            and key in expected_keys and key not in keys
            and entrance_id == operation_by_cut.get(str(cut_id))
            and cooutputs == expected_cooutputs
            and survivors == expected_survivors
            and raw.get("status") == "suffix_incompatible"
            and expected is not None
            and raw.get("failure_stage") == expected["failure_stage"]
            and raw.get("reason") == expected["reason"]
            and raw.get("entrance_cooutput_fate") == expected["fate"]
            and (
                inverse_row
                and expected["failure_stage"] == "X_chart"
                and expected["reason"] == "required_exact_source_absent"
                or not inverse_row
                and expected["failure_stage"] == "R1_consumer"
                and expected["reason"] == "required_exact_source_partial"
            ),
            "inherited contract row changes the raw 7x4x4 obstruction atlas",
        )
        row = {
            "contract_id": contract_id, "cut_id": cut_id,
            "entrance_operation_id": entrance_id,
            "chart_item_id": chart_id,
            "consumer_operation_id": consumer_id,
            "failure_stage": raw.get("failure_stage"),
            "reason": raw.get("reason"), "status": raw.get("status"),
            "entrance_cooutput_witness_ids": list(cooutputs),
            "entrance_surviving_cooutput_witness_ids": list(survivors),
            "entrance_cooutput_fate": raw.get("entrance_cooutput_fate"),
        }
        row_payload = {
            "schema": "plan24_inherited_contract_row_v1", **row,
        }
        _require(raw.get("row_binding_id") == stable_digest(row_payload),
                 "inherited contract row binding does not replay")
        row["row_binding_id"] = raw.get("row_binding_id")
        _require(dict(raw) == row,
                 "inherited contract row carries unchecked fields")
        normalized.append(row)
        keys.add(key)
        contract_ids.add(str(contract_id))
    normalized.sort(key=lambda row: str(row["contract_id"]))
    _require(list(supplied.get("rows", ())) == normalized
             and keys == expected_keys,
             "inherited contracts omit or duplicate a continuation cell")
    derived_counts = {
        "contract_count": len(normalized),
        "noninverse_failure_count": sum(
            row["consumer_operation_id"] != handoff.inverse_consumer_id
            for row in normalized
        ),
        "inverse_failure_count": sum(
            row["consumer_operation_id"] == handoff.inverse_consumer_id
            for row in normalized
        ),
        "surviving_cooutput_occurrence_count": sum(
            len(row["entrance_surviving_cooutput_witness_ids"])
            for row in normalized
        ),
    }
    _require(
        derived_counts == {
            "contract_count": 112, "noninverse_failure_count": 84,
            "inverse_failure_count": 28,
            "surviving_cooutput_occurrence_count": 96,
        }
        and dict(_mapping(supplied.get("counts"), "inherited contract counts"))
        == derived_counts
        and set(inverse["legacy_by_arm_chart"]) == {
            (str(row["cut_id"]), str(row["chart_item_id"]))
            for row in normalized
            if row["consumer_operation_id"] == handoff.inverse_consumer_id
        },
        "inherited contract 84/28 failures or 96 cooutputs changed",
    )
    payload = {
        "schema": "plan24_inherited_contract_evidence_v1",
        "rows": normalized, "counts": derived_counts,
    }
    digest = stable_digest(payload)
    _require(supplied.get("digest") == digest,
             "inherited contract digest differs from literal rows")
    return {**payload, "digest": digest}


def _normalize_raw_handoff_evidence(
    value: object, handoff: RawHandoff,
) -> dict[str, object]:
    """Ground producer cut labels in independently reconstructed operations."""

    raw = _mapping(value, "raw handoff evidence")
    expected = handoff.summary()
    scalar_keys = (
        "raw_A_producer_count", "entrance_count",
        "entrance_operation_ids", "cooutput_count_histogram",
        "expansion_operation_id", "expansion_equation",
        "noninverse_consumer_ids", "consumer_equations",
        "inverse_consumer_id", "inverse_equation", "chart_ids",
        "chart_equations", "repair_operation_id",
        "repair_required_terms", "repair_produced_terms",
        "source_future_id", "source_boundary_entries", "source_goal_pairs",
        "chart_resource_contracts", "pair_count", "abstract_mode_count",
        "direct_arm_trial_count", "mode_expanded_inverse_control_count",
    )
    _require(
        all(raw.get(key) == expected[key] for key in scalar_keys),
        "raw handoff scalar or literal operation shelf changed",
    )

    source_rows = []
    source_by_id: dict[str, dict[str, object]] = {}
    source_witness_ids = Counter(
        row.term_sha256 for row in handoff.source_witnesses
    )
    for ordinal, item in enumerate(_rows(
        raw.get("source_occurrences"), "raw source occurrences",
    )):
        witness = _literal_witness(item.get("witness"))
        owners = _label_rows(item.get("owners"), "raw source owners")
        protected = item.get("protected")
        payload = {
            "schema": "plan24_raw_source_occurrence_v1",
            "ordinal": ordinal, "witness": witness.to_data(),
            "owners": list(owners),
        }
        occurrence_id = item.get("source_occurrence_id")
        normalized = {
            "source_occurrence_id": occurrence_id,
            "witness": witness.to_data(), "owners": list(owners),
            "protected": protected,
        }
        _require(
            _valid_id(occurrence_id)
            and occurrence_id == stable_digest(payload)
            and occurrence_id not in source_by_id
            and type(protected) is bool
            and protected is (witness.column in {
                *_PROTECTED_ANCHOR_COLUMNS, _PROTECTED_M_COLUMN,
            })
            and dict(item) == normalized,
            "raw source occurrence loses its literal witness, owners, or anchor",
        )
        source_by_id[str(occurrence_id)] = normalized
        source_rows.append(normalized)
    _require(
        Counter(row["witness"]["term_sha256"] for row in source_rows)
        == source_witness_ids
        and source_rows == [
            row.to_data() for row in handoff.source_occurrences
        ]
        and source_rows == sorted(source_rows, key=lambda row: (
            _witness_sort_key(_literal_witness(row["witness"])),
            tuple(row["owners"]), str(row["source_occurrence_id"]),
        )),
        "raw source occurrence shelf changes a literal owner or is noncanonical",
    )

    entrance_by_operation = {
        row.operation_id: row for row in handoff.entrances
    }
    cut_by_operation: dict[str, str] = {}
    operation_by_cut: dict[str, str] = {}
    normalized_entrances = []
    for item in _rows(raw.get("entrances"), "raw entrance cuts"):
        cut_id = item.get("cut_id")
        operation_id = item.get("operation_id")
        _require(
            _valid_id(cut_id) and operation_id in entrance_by_operation
            and cut_id not in operation_by_cut
            and operation_id not in cut_by_operation,
            "raw entrance cut label is duplicated or unbound",
        )
        entrance = entrance_by_operation[str(operation_id)]
        required = _canonical_multiset(_literal_witness(row) for row in _rows(
            item.get("required_terms"), "entrance required terms",
        ))
        produced = _canonical_multiset(_literal_witness(row) for row in _rows(
            item.get("produced_terms"), "entrance produced terms",
        ))
        missing = _literal_witness(item.get("missing_witness"))
        a_plus = _literal_witness(item.get("a_plus_witness"))
        cooutputs = _canonical_multiset(_literal_witness(row) for row in _rows(
            item.get("visible_cooutput_terms"), "entrance cooutputs",
        ))
        provenance = _id_rows(
            item.get("provenance_ids"), "entrance provenance", unique=True,
        )
        present_rows = []
        present_witnesses = []
        for binding in _rows(
            item.get("source_present"), "entrance source-present bindings",
        ):
            witness = _literal_witness(binding.get("witness"))
            owners = _label_rows(
                binding.get("owners"), "entrance source-present owners",
            )
            occurrence_id = binding.get("source_occurrence_id")
            _require(
                occurrence_id in source_by_id
                and source_by_id[str(occurrence_id)]["witness"]
                == witness.to_data()
                and source_by_id[str(occurrence_id)]["owners"] == list(owners),
                "entrance source-present binding is not a named source row",
            )
            normalized_binding = {
                "witness": witness.to_data(), "owners": list(owners),
                "source_occurrence_id": occurrence_id,
            }
            _require(dict(binding) == normalized_binding,
                     "entrance source-present binding has unchecked fields")
            present_rows.append(normalized_binding)
            present_witnesses.append(witness)
        _require(
            required == entrance.required_terms
            and produced == entrance.produced_terms
            and tuple(sorted(present_witnesses, key=_witness_sort_key))
            == entrance.source_present_witnesses
            and missing == entrance.missing_witness
            and a_plus == entrance.a_plus_witness == handoff.a_plus_witness
            and cooutputs == entrance.visible_cooutputs
            and provenance == entrance.provenance_ids
            and term_sum(required) == term_sum(produced),
            "raw cut changes an entrance side, hole, A output, or cooutput",
        )
        normalized = {
            "cut_id": cut_id, "operation_id": operation_id,
            "required_terms": [row.to_data() for row in required],
            "produced_terms": [row.to_data() for row in produced],
            "source_present": present_rows,
            "missing_witness": missing.to_data(),
            "a_plus_witness": a_plus.to_data(),
            "visible_cooutput_terms": [row.to_data() for row in cooutputs],
            "provenance_ids": list(provenance),
        }
        _require(dict(item) == normalized,
                 "raw entrance cut carries unchecked fields")
        cut_by_operation[str(operation_id)] = str(cut_id)
        operation_by_cut[str(cut_id)] = str(operation_id)
        normalized_entrances.append(normalized)
    normalized_entrances.sort(key=lambda row: str(row["cut_id"]))
    _require(
        normalized_entrances == list(raw.get("entrances", ()))
        and set(cut_by_operation) == set(entrance_by_operation),
        "raw entrance cuts do not form a canonical seven-cut bijection",
    )
    raw_maps = {
        "source_by_id": source_by_id,
        "entrance_by_cut": {
            str(row["cut_id"]): row for row in normalized_entrances
        },
    }
    prefix_rows = _expected_prefix_admissibilities(handoff, raw_maps)
    prefix_digest = stable_digest({
        "schema": "plan24_prefix_admissibility_ledger_v1",
        "rows": prefix_rows,
    })
    _require(
        raw.get("prefix_admissibilities") == prefix_rows
        and raw.get("prefix_admissibility_count") == len(prefix_rows)
        and raw.get("admissible_prefix_count") == sum(
            row["status"] == "admissible" for row in prefix_rows
        )
        and raw.get("blocked_prefix_count") == sum(
            row["status"] == "context_blocked" for row in prefix_rows
        )
        and raw.get("prefix_admissibility_digest") == prefix_digest,
        "raw prefix admissibility ledger differs from its protected delta",
    )
    normalized = {
        key: expected[key] for key in scalar_keys
    }
    normalized["source_occurrences"] = source_rows
    normalized["entrances"] = normalized_entrances
    normalized["prefix_admissibilities"] = prefix_rows
    normalized["prefix_admissibility_count"] = len(prefix_rows)
    normalized["admissible_prefix_count"] = sum(
        row["status"] == "admissible" for row in prefix_rows
    )
    normalized["blocked_prefix_count"] = sum(
        row["status"] == "context_blocked" for row in prefix_rows
    )
    normalized["prefix_admissibility_digest"] = prefix_digest
    normalized["handoff_id"] = raw.get("handoff_id")
    identity_payload = {
        "schema": "plan24_independent_raw_handoff_v1",
        "A_plus_class_id": full_witness_class_id(handoff.a_plus_witness),
        "raw_A_producer_count": normalized["raw_A_producer_count"],
        "entrance_operation_ids": normalized["entrance_operation_ids"],
        "expansion_operation_id": normalized["expansion_operation_id"],
        "expansion_equation": normalized["expansion_equation"],
        "X_plus_class_id": handoff.x_plus_class_id,
        "R1_minus_class_id": handoff.r1_minus_class_id,
        "noninverse_consumer_ids": normalized["noninverse_consumer_ids"],
        "consumer_equations": normalized["consumer_equations"],
        "inverse_consumer_id": normalized["inverse_consumer_id"],
        "inverse_equation": normalized["inverse_equation"],
        "chart_ids": normalized["chart_ids"],
        "chart_equations": normalized["chart_equations"],
        "source_future_id": normalized["source_future_id"],
        "source_boundary_entries": normalized["source_boundary_entries"],
        "source_goal_pairs": normalized["source_goal_pairs"],
        "source_occurrences": source_rows, "entrances": normalized_entrances,
        "prefix_admissibilities": prefix_rows,
        "prefix_admissibility_count": normalized[
            "prefix_admissibility_count"
        ],
        "admissible_prefix_count": normalized["admissible_prefix_count"],
        "blocked_prefix_count": normalized["blocked_prefix_count"],
        "prefix_admissibility_digest": normalized[
            "prefix_admissibility_digest"
        ],
        "chart_resource_contracts": normalized["chart_resource_contracts"],
        "repair_operation_id": normalized["repair_operation_id"],
        "repair_required_terms": normalized["repair_required_terms"],
        "repair_produced_terms": normalized["repair_produced_terms"],
    }
    _require(normalized["handoff_id"] == stable_digest(identity_payload)
             and _valid_id(normalized["handoff_id"])
             and dict(raw) == normalized,
             "raw handoff contains unchecked or missing fields")
    normalized["source_by_id"] = source_by_id
    normalized["cut_by_operation"] = cut_by_operation
    normalized["operation_by_cut"] = operation_by_cut
    normalized["entrance_by_cut"] = {
        str(row["cut_id"]): row for row in normalized_entrances
    }
    normalized["prefix_admissibility_by_arm"] = {
        str(row["arm_id"]): row for row in prefix_rows
    }
    normalized["prefix_admissibility_by_id"] = {
        str(row["admissibility_id"]): row for row in prefix_rows
    }
    return normalized


_READINESS = {
    "source_ready": 0, "context_blocked": 1, "no_provider": 2,
}
_UNMEASURED_READINESS = {
    "pending_cursor", "not_queried_direct_success",
    "not_queried_dominated",
}


def _scientifically_dominates(
    left: Mapping[str, object], right: Mapping[str, object],
) -> bool:
    left_missing = tuple(left["missing_witness_ids"])
    right_missing = tuple(right["missing_witness_ids"])
    if bool(left_missing) != bool(right_missing):
        return False
    missing_ok = _counter_leq(left_missing, right_missing)
    left_charges = set(left["context_obstruction_charges"])
    right_charges = set(right["context_obstruction_charges"])
    charges_ok = left_charges <= right_charges
    if left_missing:
        if (left["provider_readiness"] in _UNMEASURED_READINESS
                or right["provider_readiness"] in _UNMEASURED_READINESS):
            return False
        readiness_ok = _READINESS[str(left["provider_readiness"])] \
            <= _READINESS[str(right["provider_readiness"])]
        readiness_strict = _READINESS[str(left["provider_readiness"])] \
            < _READINESS[str(right["provider_readiness"])]
    else:
        readiness_ok = True
        readiness_strict = False
    peak_ok = int(left["frontier_peak"]) <= int(right["frontier_peak"])
    strict = (
        Counter(left_missing) != Counter(right_missing)
        or left_charges != right_charges or readiness_strict
        or int(left["frontier_peak"]) < int(right["frontier_peak"])
    )
    return missing_ok and charges_ok and readiness_ok and peak_ok and strict


def _literal_id_counter(values: Sequence[str]) -> list[list[object]]:
    return [[key, count] for key, count in sorted(Counter(values).items())]


def _residual_extra_witness_ids(
    *, outcome: Mapping[str, object], replay: Mapping[str, object],
    witnesses: Mapping[str, TermWitness],
) -> tuple[str, ...]:
    """Derive semantic pair byproducts, not the replay's ambient extras."""

    pending = sorted((
        witnesses[str(row["witness"]["term_sha256"])]
        for row in replay["live_occurrences"]
        if row["origin"] in {"R1_consumer", "X_chart", "atomic_R1_X"}
    ), key=_witness_sort_key)
    missing = Counter(str(row) for row in outcome["missing_witness_ids"])
    present_required = []
    for witness_id in replay["required_witness_ids"]:
        witness_id = str(witness_id)
        if missing[witness_id]:
            missing[witness_id] -= 1
        else:
            present_required.append(witnesses[witness_id])
    _require(
        not +missing,
        "direct residual missing side escapes its required literal multiset",
    )
    for wanted in sorted(present_required, key=_witness_sort_key):
        index = next((
            position for position, actual in enumerate(pending)
            if actual == wanted
        ), None)
        if index is None:
            wanted_class = full_witness_class_id(wanted)
            index = next((
                position for position, actual in enumerate(pending)
                if full_witness_class_id(actual) == wanted_class
            ), None)
        if index is not None:
            pending.pop(index)
    return tuple(sorted(row.term_sha256 for row in pending))


def _expected_residual_descriptors(
    *, residual_id: str, outcome: Mapping[str, object],
    witnesses: Mapping[str, TermWitness],
) -> tuple[dict[str, object], dict[str, object]]:
    """Rebuild the two residual identity keys from a checked direct replay."""

    replay = _mapping(outcome.get("replay"), "checked residual replay")
    live_rows = tuple(replay["live_occurrences"])
    pre_rows = tuple(replay["pre_occurrences"])
    resources = _mapping(replay["resources"], "checked residual resources")
    repair = _mapping(replay["repair"], "checked residual repair")
    owner_bindings = sorted(
        [str(row["occurrence_id"]), list(row["owners"])]
        for row in live_rows
    )
    protected_ids = sorted(
        str(row["occurrence_id"]) for row in pre_rows if row["protected"]
    )
    live_columns = sorted({
        witnesses[str(row["witness"]["term_sha256"])].column
        for row in live_rows
    })
    forbidden_columns = sorted({
        61_843, *(int(row) for row in replay["collision_columns"]),
    })
    cooutput_fates = sorted([
        str(row["occurrence_id"]), list(row["stage_roles"]),
        str(row["terminal_disposition"]),
    ] for row in outcome["cooutput_fates"])
    remaining_roles = list(outcome["remaining_suffix_roles"])
    residual_extra_ids = _residual_extra_witness_ids(
        outcome=outcome, replay=replay, witnesses=witnesses,
    )
    repair_counter = _literal_id_counter(
        tuple(str(row) for row in repair["required_witness_ids"])
    )
    boundary = [list(row) for row in replay["boundary_entries"]]
    goals = [list(row) for row in replay["goal_pairs"]]
    remaining_resources = list(resources["remaining_ids"])
    used_resources = list(resources["used_ids"])

    context_payload = {
        "schema": "plan24_operational_residual_context_v1",
        "pair_id": outcome["pair_id"],
        "mode": outcome["mode"],
        "arm_id": outcome["arm_id"],
        "failing_stage": outcome["failing_stage"],
        "required_literal_counter": _literal_id_counter(
            tuple(str(row) for row in replay["required_witness_ids"])
        ),
        "extra_literal_counter": _literal_id_counter(
            residual_extra_ids
        ),
        "owner_bindings": owner_bindings,
        "remaining_resource_ids": remaining_resources,
        "used_resource_ids": used_resources,
        "forbidden_columns": forbidden_columns,
        "protected_occurrence_ids": protected_ids,
        "boundary_entries": boundary,
        "goal_pairs": goals,
        "remaining_suffix_roles": remaining_roles,
        "repair_literal_counter": repair_counter,
        "context_obstruction_charges": list(
            outcome["context_obstruction_charges"]
        ),
        "cooutput_fates": cooutput_fates,
    }
    operational_context = {
        **context_payload,
        "operational_context_id": stable_digest(context_payload),
    }
    interface_payload = {
        "schema": "plan24_residual_interface_descriptor_v1",
        "residual_id": residual_id,
        "remaining_suffix_roles": remaining_roles,
        "repair_literal_counter": repair_counter,
        "owner_bindings": owner_bindings,
        "remaining_resource_ids": remaining_resources,
        "used_resource_ids": used_resources,
        "protected_occurrence_ids": protected_ids,
        "live_columns": live_columns,
        "forbidden_columns": forbidden_columns,
        "boundary_entries": boundary,
        "goal_pairs": goals,
        "cooutput_fates": cooutput_fates,
    }
    interface = {
        **interface_payload, "interface_id": stable_digest(interface_payload),
    }
    return operational_context, interface


def _identity_residual_interface_map(
    source: Mapping[str, object], destination: Mapping[str, object],
) -> dict[str, object] | None:
    """Independently realize the producer's declared literal-identity map."""

    if any(source[name] != destination[name] for name in (
        "remaining_suffix_roles", "repair_literal_counter", "live_columns",
        "forbidden_columns", "boundary_entries", "goal_pairs",
    )):
        return None
    source_owners = {
        str(row): tuple(owners) for row, owners in source["owner_bindings"]
    }
    destination_owners = {
        str(row): tuple(owners)
        for row, owners in destination["owner_bindings"]
    }
    source_protected = set(source["protected_occurrence_ids"])
    destination_protected = set(destination["protected_occurrence_ids"])
    source_cooutputs = {
        str(row): (tuple(roles), disposition)
        for row, roles, disposition in source["cooutput_fates"]
    }
    destination_cooutputs = {
        str(row): (tuple(roles), disposition)
        for row, roles, disposition in destination["cooutput_fates"]
    }
    source_occurrences = (
        set(source_owners) | source_protected | set(source_cooutputs)
    )
    destination_occurrences = (
        set(destination_owners) | destination_protected
        | set(destination_cooutputs)
    )
    source_owner_ids = {
        owner for owners in source_owners.values() for owner in owners
    }
    destination_owner_ids = {
        owner for owners in destination_owners.values() for owner in owners
    }
    source_remaining = set(source["remaining_resource_ids"])
    destination_remaining = set(destination["remaining_resource_ids"])
    source_used = set(source["used_resource_ids"])
    destination_used = set(destination["used_resource_ids"])
    if not (
        source_occurrences == destination_occurrences
        and source_owner_ids == destination_owner_ids
        and source_remaining | source_used
        == destination_remaining | destination_used
        and set(source_cooutputs) == set(destination_cooutputs)
        and source_owners == destination_owners
        and source_protected == destination_protected
        and source_cooutputs == destination_cooutputs
        and source_remaining == destination_remaining
        and source_used == destination_used
    ):
        return None
    occurrence_pairs = [[row, row] for row in sorted(source_occurrences)]
    owner_pairs = [[row, row] for row in sorted(source_owner_ids)]
    resource_pairs = [[row, row] for row in sorted(
        source_remaining | source_used
    )]
    cooutput_pairs = [[row, row] for row in sorted(source_cooutputs)]
    payload = {
        "schema": "plan24_residual_interface_map_v1",
        "source_residual_id": source["residual_id"],
        "destination_residual_id": destination["residual_id"],
        "source_interface_id": source["interface_id"],
        "destination_interface_id": destination["interface_id"],
        "occurrence_pairs": occurrence_pairs,
        "owner_pairs": owner_pairs,
        "resource_pairs": resource_pairs,
        "cooutput_pairs": cooutput_pairs,
    }
    return {**payload, "map_id": stable_digest(payload)}


def _expected_residual_interface_maps(
    interfaces: Mapping[str, Mapping[str, object]],
    operational_ids: Iterable[str],
) -> list[dict[str, object]]:
    rows = []
    for left_id, right_id in combinations(sorted(operational_ids), 2):
        row = _identity_residual_interface_map(
            interfaces[left_id], interfaces[right_id],
        )
        if row is not None:
            rows.append(row)
    return sorted(rows, key=lambda row: str(row["map_id"]))


def _normalize_residual_interface_maps(
    value: object, *,
    interfaces: Mapping[str, Mapping[str, object]],
    operational_ids: Iterable[str], deferred: bool,
) -> list[dict[str, object]]:
    supplied = [dict(row) for row in _rows(value, "interface maps")]
    expected = (
        [] if deferred else _expected_residual_interface_maps(
            interfaces, operational_ids,
        )
    )
    _require(
        supplied == expected,
        "residual interface map inventory differs from independent replay",
    )
    return expected


def _normalize_residual_evidence(
    value: object, direct: Mapping[str, object],
) -> dict[str, object]:
    supplied = _mapping(value, "residual evidence")
    outcomes = direct["outcome_by_id"]
    _require(isinstance(outcomes, Mapping), "direct outcome index is malformed")
    witness_by_id = direct["witness_by_id"]
    _require(isinstance(witness_by_id, Mapping),
             "direct evidence lost its literal witness registry")
    failed_ids = {
        outcome_id for outcome_id, row in outcomes.items()
        if row["status"] != "conditional_suffix"
    }
    direct_has_success = any(
        row["status"] == "conditional_suffix" for row in outcomes.values()
    )
    residual_rows = _rows(supplied.get("rows"), "residual rows")
    normalized = []
    by_id: dict[str, dict[str, object]] = {}
    interfaces_by_residual: dict[str, dict[str, object]] = {}
    covered_outcomes = set()
    for raw in residual_rows:
        residual_id = raw.get("residual_id")
        route_ids = _id_rows(
            raw.get("outcome_ids"), "residual route IDs", unique=True,
        )
        _require(
            _valid_id(residual_id) and str(residual_id) not in by_id
            and route_ids and set(route_ids) <= failed_ids
            and not (set(route_ids) & covered_outcomes),
            "residual row is duplicated or does not partition direct failures",
        )
        covered_outcomes.update(route_ids)
        first = outcomes[route_ids[0]]
        pair_id = raw.get("pair_id")
        arm_id = raw.get("arm_id")
        mode = raw.get("mode")
        _require(
            pair_id == first["pair_id"] and arm_id == first["arm_id"]
            and mode == first["mode"]
            and all(
                outcomes[row]["pair_id"] == pair_id
                and outcomes[row]["arm_id"] == arm_id
                and outcomes[row]["mode"] == mode
                for row in route_ids
            ),
            "residual row merges incompatible direct routes",
        )
        missing = _id_rows(
            raw.get("missing_witness_ids"), "residual missing multiset",
            unique=False,
        )
        baseline = _id_rows(
            raw.get("baseline_missing_witness_ids"),
            "residual baseline multiset", unique=False,
        )
        charges = _label_rows(
            raw.get("context_obstruction_charges"),
            "residual context charges",
        )
        baseline_charges = _label_rows(
            raw.get("baseline_context_obstruction_charges"),
            "residual baseline context charges",
        )
        failing_stage = raw.get("failing_stage")
        failure_reason = raw.get("failure_reason")
        remaining_roles = _ordered_labels(
            raw.get("remaining_suffix_roles"),
            "residual remaining suffix roles",
        )
        _require(all(
            tuple(outcomes[row]["missing_witness_ids"]) == missing
            and tuple(outcomes[row]["baseline_missing_witness_ids"]) == baseline
            and tuple(outcomes[row]["context_obstruction_charges"]) == charges
            and tuple(outcomes[row][
                "baseline_context_obstruction_charges"
            ]) == baseline_charges
            and outcomes[row]["failing_stage"] == failing_stage
            and outcomes[row]["failure_reason"] == failure_reason
            and tuple(outcomes[row]["remaining_suffix_roles"])
            == remaining_roles
            for row in route_ids
        ), "residual row changes a direct route's literal demand")
        context_id = raw.get("operational_context_id")
        interface_id = raw.get("interface_id")
        expected_descriptors = tuple(
            _expected_residual_descriptors(
                residual_id=str(residual_id), outcome=outcomes[outcome_id],
                witnesses=witness_by_id,
            )
            for outcome_id in route_ids
        )
        expected_context, expected_interface = expected_descriptors[0]
        _require(
            all(row == expected_descriptors[0]
                for row in expected_descriptors)
            and dict(_mapping(
                raw.get("operational_context"),
                "residual operational context",
            )) == expected_context
            and dict(_mapping(
                raw.get("interface"), "residual interface descriptor",
            )) == expected_interface
            and context_id == expected_context["operational_context_id"]
            and interface_id == expected_interface["interface_id"],
            "residual context or interface differs from direct replay",
        )
        readiness = raw.get("provider_readiness")
        peak = raw.get("frontier_peak")
        provider_routes = _id_rows(
            raw.get("provider_route_ids"), "provider route IDs", unique=True,
        )
        provider_failures = _label_rows(
            raw.get("provider_first_failures"), "provider failures",
        )
        dominating_residual_id = raw.get("dominating_residual_id")
        atomic_arity = raw.get("atomic_interface_arity")
        _require(
            _valid_id(context_id) and _valid_id(interface_id)
            and type(peak) is int and peak >= 0
            and type(atomic_arity) is int and atomic_arity >= 0
            and (
                not missing and charges
                and readiness == "not_queried_zero_witness"
                and not provider_routes and not provider_failures
                or missing and readiness in (
                    set(_READINESS) | _UNMEASURED_READINESS
                )
                and (
                    readiness in _UNMEASURED_READINESS
                    and not provider_routes and not provider_failures
                    or readiness == "no_provider"
                    and not provider_routes and not provider_failures
                    or readiness == "source_ready"
                    and bool(provider_routes)
                    or readiness == "context_blocked"
                    and bool(provider_routes) and bool(provider_failures)
                )
                and (
                    direct_has_success
                    and readiness == "not_queried_direct_success"
                    or not direct_has_success
                    and readiness != "not_queried_direct_success"
                )
                and (
                    readiness == "not_queried_dominated"
                    and _valid_id(dominating_residual_id)
                    or readiness != "not_queried_dominated"
                    and dominating_residual_id is None
                )
            ),
            "residual provider state or zero-witness charge is malformed",
        )
        row = {
            "residual_id": residual_id, "outcome_ids": list(route_ids),
            "pair_id": pair_id, "arm_id": arm_id, "mode": mode,
            "operational_context_id": context_id,
            "interface_id": interface_id,
            "operational_context": expected_context,
            "interface": expected_interface,
            "missing_witness_ids": list(missing),
            "baseline_missing_witness_ids": list(baseline),
            "context_obstruction_charges": list(charges),
            "baseline_context_obstruction_charges": list(baseline_charges),
            "failing_stage": failing_stage,
            "failure_reason": failure_reason,
            "remaining_suffix_roles": list(remaining_roles),
            "provider_readiness": readiness,
            "provider_route_ids": list(provider_routes),
            "provider_first_failures": list(provider_failures),
            "dominating_residual_id": dominating_residual_id,
            "frontier_peak": peak,
            "atomic_interface_arity": atomic_arity,
        }
        by_id[str(residual_id)] = row
        interfaces_by_residual[str(residual_id)] = expected_interface
        normalized.append(row)
    normalized.sort(key=lambda row: str(row["residual_id"]))
    _require(covered_outcomes == failed_ids,
             "residual rows do not cover every failed direct outcome")
    referenced_witness_ids = {
        witness_id for row in normalized
        for name in ("missing_witness_ids", "baseline_missing_witness_ids")
        for witness_id in row[name]
    }
    _require(referenced_witness_ids <= set(witness_by_id),
             "residual references a missing witness outside direct evidence")

    by_context: dict[str, list[dict[str, object]]] = {}
    for row in normalized:
        by_context.setdefault(str(row["operational_context_id"]), []).append(row)
    operational = set()
    for rows in by_context.values():
        for row in rows:
            missing = tuple(row["missing_witness_ids"])
            if not any(
                _counter_leq(tuple(other["missing_witness_ids"]), missing)
                and Counter(other["missing_witness_ids"]) != Counter(missing)
                for other in rows
            ):
                operational.add(str(row["residual_id"]))
    for row in normalized:
        row_id = str(row["residual_id"])
        readiness = row["provider_readiness"]
        if readiness == "not_queried_dominated":
            dominator_id = str(row["dominating_residual_id"])
            _require(
                row_id not in operational and dominator_id in operational
                and by_id[dominator_id]["operational_context_id"]
                == row["operational_context_id"]
                and _counter_leq(
                    tuple(by_id[dominator_id]["missing_witness_ids"]),
                    tuple(row["missing_witness_ids"]),
                )
                and Counter(by_id[dominator_id]["missing_witness_ids"])
                != Counter(row["missing_witness_ids"]),
                "dominated residual has no strict operational dominator",
            )
        else:
            _require(
                row_id in operational or not row["missing_witness_ids"]
                or direct_has_success,
                "nonminimal positive residual is not labeled dominated",
            )

    deferred_science = any(
        row["provider_readiness"] in (
            _UNMEASURED_READINESS | {"source_ready"}
        )
        for row_id, row in by_id.items()
        if row_id in operational and row["missing_witness_ids"]
    )
    normalized_maps = _normalize_residual_interface_maps(
        supplied.get("interface_maps"),
        interfaces=interfaces_by_residual, operational_ids=operational,
        deferred=deferred_science,
    )
    comparable = set()
    for row in normalized_maps:
        comparable.add(frozenset((
            str(row["source_residual_id"]),
            str(row["destination_residual_id"]),
        )))
    dominated = set()
    operational_rows = {row: by_id[row] for row in operational}
    ordered_ids = tuple(sorted(operational))
    for index, left_id in enumerate(ordered_ids):
        for right_id in ordered_ids[index + 1:]:
            if frozenset((left_id, right_id)) not in comparable:
                continue
            if _scientifically_dominates(
                operational_rows[left_id], operational_rows[right_id],
            ):
                dominated.add(right_id)
            elif _scientifically_dominates(
                operational_rows[right_id], operational_rows[left_id],
            ):
                dominated.add(left_id)
    frontier = (() if deferred_science
                else tuple(sorted(operational - dominated)))
    supplied_frontier = _id_rows(
        supplied.get("scientific_frontier_ids"),
        "scientific frontier IDs", unique=True,
    )
    _require(
        supplied_frontier == frontier
        and (not deferred_science or not normalized_maps),
        "scientific frontier is asserted before provider evidence is complete",
    )
    strict_improvements = tuple(sorted(
        str(row["residual_id"]) for row in normalized
        if _counter_leq(
            tuple(row["missing_witness_ids"]),
            tuple(row["baseline_missing_witness_ids"]),
        )
        and set(row["context_obstruction_charges"])
        <= set(row["baseline_context_obstruction_charges"])
        and (
            Counter(row["missing_witness_ids"])
            != Counter(row["baseline_missing_witness_ids"])
            or set(row["context_obstruction_charges"])
            != set(row["baseline_context_obstruction_charges"])
        )
        and (
            row["mode"] != "R_then_X"
            or any(
                int(outcomes[outcome_id]["cooutput_count"]) > 0
                for outcome_id in row["outcome_ids"]
            )
        )
    ))
    derived_counts = {
        "residual_count": len(normalized),
        "operational_minimal_count": len(operational),
        "scientific_frontier_count": len(frontier),
        "positive_frontier_count": sum(
            bool(by_id[row]["missing_witness_ids"]) for row in frontier
        ),
        "zero_witness_frontier_count": sum(
            not by_id[row]["missing_witness_ids"] for row in frontier
        ),
        "strict_improvement_count": len(strict_improvements),
        "scientific_frontier_deferred": deferred_science,
    }
    _require(
        dict(_mapping(supplied.get("counts"), "residual counts"))
        == derived_counts
        and _id_rows(
            supplied.get("strict_improvement_ids"),
            "strict improvement IDs", unique=True,
        ) == strict_improvements,
        "residual counts or improvement IDs differ from literal rows",
    )
    digest_payload = {
        "schema": "plan24_independent_residual_evidence_v1",
        "rows": normalized, "interface_maps": normalized_maps,
        "scientific_frontier_ids": list(frontier),
        "strict_improvement_ids": list(strict_improvements),
        "counts": derived_counts,
    }
    digest = stable_digest(digest_payload)
    _require(supplied.get("digest") == digest,
             "residual evidence digest differs from its literal payload")
    return {
        **digest_payload, "digest": digest, "by_id": by_id,
        "operational_ids": tuple(sorted(operational)),
        "witness_by_id": witness_by_id,
    }


_SERVICE_SEAMS = (
    "before_formal_entrance", "before_A_expansion",
    "before_first_pair_step", "between_pair_steps", "before_atomic",
    "before_conditional_repair",
)
_LEGAL_SEAMS = {
    "R_then_X": tuple(row for row in _SERVICE_SEAMS
                      if row != "before_atomic"),
    "X_then_R": tuple(row for row in _SERVICE_SEAMS
                      if row != "before_atomic"),
    "atomic": tuple(row for row in _SERVICE_SEAMS if row not in {
        "before_first_pair_step", "between_pair_steps",
    }),
}
_JOIN_STATUSES = frozenset({
    "conditional_suffix", "endpoint_absent", "multiplicity_short",
    "source_prerequisite_absent", "protected_context_conflict",
    "owner_resource_mismatch", "column_collision", "circular_dependency",
    "extra_output_obstruction", "suffix_replay_failure",
    "repair_replay_failure",
})
_SCHEDULE_ORDERING_RULE = (
    "residual_id,mode,atomic_variant_or_empty,seam_ordinal,context_id,"
    "service_id,produced_gauge_choice_id"
)


def _producer_gauge_adapter_id(
    source: TermWitness, target: TermWitness,
) -> str | None:
    """Rebuild the producer-format harmless gauge edge from raw factors."""

    if source == target:
        return None
    _require(
        full_witness_class_id(source) == full_witness_class_id(target),
        "schedule gauge endpoints belong to different witness classes",
    )
    signs = []
    for source_factor, target_factor in zip(
        source.factors, target.factors, strict=True,
    ):
        index = next(index for index, value in enumerate(source_factor)
                     if value)
        source_value = source_factor[index]
        target_value = target_factor[index]
        _require(abs(source_value) == abs(target_value),
                 "schedule gauge has incompatible leading coefficients")
        sign = 1 if source_value == target_value else -1
        _require(
            tuple(sign * value for value in source_factor) == target_factor,
            "schedule gauge is not a pure factor-sign redistribution",
        )
        signs.append(sign)
    _require(signs[0] * signs[1] * signs[2] == 1,
             "schedule gauge changes the rank-one tensor sign")
    return stable_digest({
        "schema": "plan24_gauge_adapter_v1",
        "source_witness": source.to_data(),
        "target_witness": target.to_data(),
        "factor_signs": signs,
        "direction": [source.term_sha256, target.term_sha256],
    })


def _independent_endpoint_match_payloads(
    residual_id: str, missing: Sequence[TermWitness],
    service: IndependentServiceClass,
) -> tuple[dict[str, object], ...]:
    """Enumerate every distinct injective full produced-side cover."""

    produced = service.operation.produced_terms
    wanted_rows = _canonical_multiset(missing)
    choices: dict[str, dict[str, object]] = {}

    def retain(matched: tuple[tuple[int, TermWitness, TermWitness], ...]) -> None:
        matched_indices = {index for index, _actual, _wanted in matched}
        extras = _canonical_multiset(
            row for index, row in enumerate(produced)
            if index not in matched_indices
        )
        adapter_ids = sorted(
            adapter_id for _index, actual, wanted in matched
            if (adapter_id := _producer_gauge_adapter_id(actual, wanted))
            is not None
        )
        payload = {
            "schema": "plan24_endpoint_match_v1",
            "residual_id": residual_id, "service_id": service.service_id,
            "matched_produced_witness_ids": sorted(
                actual.term_sha256 for _index, actual, _wanted in matched
            ),
            "gauge_adapter_ids": adapter_ids,
            "extra_output_witness_ids": [row.term_sha256 for row in extras],
            "disposition": "harmless_gauge" if adapter_ids else "exact_literal",
        }
        choices.setdefault(stable_digest(payload), payload)

    def visit(
        wanted_ordinal: int, available: tuple[int, ...],
        matched: tuple[tuple[int, TermWitness, TermWitness], ...],
    ) -> None:
        if wanted_ordinal == len(wanted_rows):
            retain(matched)
            return
        wanted = wanted_rows[wanted_ordinal]
        wanted_class = full_witness_class_id(wanted)
        seen_literal_ids = set()
        for index in available:
            actual = produced[index]
            if (full_witness_class_id(actual) != wanted_class
                    or actual.term_sha256 in seen_literal_ids):
                continue
            seen_literal_ids.add(actual.term_sha256)
            visit(
                wanted_ordinal + 1,
                tuple(row for row in available if row != index),
                matched + ((index, actual, wanted),),
            )

    visit(0, tuple(range(len(produced))), ())
    return tuple(choices[key] for key in sorted(choices))


def _independent_endpoint_match_payload(
    residual_id: str, missing: Sequence[TermWitness],
    service: IndependentServiceClass,
) -> dict[str, object] | None:
    """Compatibility helper returning the first canonical full cover."""

    rows = _independent_endpoint_match_payloads(residual_id, missing, service)
    return None if not rows else rows[0]


def _independent_endpoint_choice_id(
    residual_id: str, missing: Sequence[TermWitness],
    service: IndependentServiceClass,
) -> str | None:
    payload = _independent_endpoint_match_payload(
        residual_id, missing, service,
    )
    return None if payload is None else stable_digest(payload)


def _independent_candidate_sets(
    residual: Mapping[str, object], services: ServiceQuotient,
) -> dict[str, tuple[tuple[str, str], ...]]:
    """Rebuild the complete service/choice shelf from literal endpoints."""

    witness_by_id = residual["witness_by_id"]
    residual_by_id = residual["by_id"]
    _require(isinstance(witness_by_id, Mapping)
             and isinstance(residual_by_id, Mapping),
             "schedule lost its literal residual indexes")
    by_service = {row.service_id: row for row in services.services}
    by_class: dict[str, set[str]] = {}
    for service in services.services:
        for witness in service.operation.produced_terms:
            by_class.setdefault(
                full_witness_class_id(witness), set(),
            ).add(service.service_id)
    output = {}
    for residual_id in residual["operational_ids"]:
        row = residual_by_id[residual_id]
        missing = tuple(
            witness_by_id[witness_id]
            for witness_id in row["missing_witness_ids"]
        )
        if not missing:
            continue
        service_ids = set()
        for witness in missing:
            service_ids.update(by_class.get(full_witness_class_id(witness), ()))
        matches = []
        for service_id in sorted(service_ids):
            payloads = _independent_endpoint_match_payloads(
                str(residual_id), missing, by_service[service_id],
            )
            matches.extend(
                (service_id, stable_digest(payload)) for payload in payloads
            )
        output[str(residual_id)] = tuple(matches)
    return output


def _independent_candidate_census(
    residual: Mapping[str, object], services: ServiceQuotient,
) -> dict[str, dict[str, object]]:
    """Recount endpoint prefilter loss separately from full covers.

    The per-member reverse-index union is only a candidate prefilter.  A
    service belongs to the executable schedule iff at least one injective
    full produced-side matching covers the complete missing multiset.  Keep
    the number of covering services distinct from the number of literal or
    harmless-gauge matching choices beneath those services.
    """

    witness_by_id = residual["witness_by_id"]
    residual_by_id = residual["by_id"]
    _require(isinstance(witness_by_id, Mapping)
             and isinstance(residual_by_id, Mapping),
             "candidate census lost its literal residual indexes")
    service_by_id = {row.service_id: row for row in services.services}
    by_class: dict[str, set[str]] = {}
    for service in services.services:
        for witness in service.operation.produced_terms:
            by_class.setdefault(
                full_witness_class_id(witness), set(),
            ).add(service.service_id)

    output: dict[str, dict[str, object]] = {}
    for residual_id in residual["operational_ids"]:
        row = residual_by_id[residual_id]
        missing = tuple(
            witness_by_id[witness_id]
            for witness_id in row["missing_witness_ids"]
        )
        if not missing:
            output[str(residual_id)] = {
                "bucket_union_service_count": 0,
                "full_coverage_service_count": 0,
                "full_coverage_choice_count": 0,
                "partial_coverage_rejected_count": 0,
                "zero_witness_excluded": True,
            }
            continue
        union = set()
        for witness in missing:
            union.update(by_class.get(full_witness_class_id(witness), ()))
        full_service_count = 0
        full_choice_count = 0
        for service_id in sorted(union):
            choices = _independent_endpoint_match_payloads(
                str(residual_id), missing, service_by_id[service_id],
            )
            if choices:
                full_service_count += 1
                full_choice_count += len(choices)
        output[str(residual_id)] = {
            "bucket_union_service_count": len(union),
            "full_coverage_service_count": full_service_count,
            "full_coverage_choice_count": full_choice_count,
            "partial_coverage_rejected_count": (
                len(union) - full_service_count
            ),
            "zero_witness_excluded": False,
        }
    return output


def _schedule_descriptors(
    contexts: Sequence[Mapping[str, object]],
    candidates: Mapping[str, tuple[tuple[str, str], ...]],
) -> Iterable[dict[str, object]]:
    for context in contexts:
        for service_id, choice_id in candidates[str(context["residual_id"])]:
            yield {
                "residual_id": context["residual_id"],
                "pair_id": context["pair_id"],
                "arm_id": context["arm_id"],
                "mode": context["mode"],
                "atomic_variant_id": context["atomic_variant_id"],
                "seam": context["seam"],
                "context_id": context["context_id"],
                "service_id": service_id,
                "produced_gauge_choice_id": choice_id,
            }


def _expected_seam_reachability(
    residual: Mapping[str, object], seam: str,
) -> tuple[str, str | None, str | None]:
    """Derive the monotone causal seam state from the first failed stage."""

    mode = str(residual["mode"])
    failing_stage = str(residual["failing_stage"])
    failure_reason = str(residual["failure_reason"])
    if mode == "atomic" and seam in {
        "before_first_pair_step", "between_pair_steps",
    }:
        return (
            "mode_illegal", None,
            "atomic_has_no_ordered_pair_step" if seam == "before_first_pair_step"
            else "atomic_has_no_between_pair_step",
        )
    if mode != "atomic" and seam == "before_atomic":
        return "mode_illegal", None, "ordered_has_no_atomic_step"
    if seam in {"before_formal_entrance", "before_A_expansion"}:
        return "reachable", None, None
    if mode == "atomic":
        if seam == "before_atomic":
            return "reachable", None, None
        _require(seam == "before_conditional_repair",
                 "atomic causal seam ledger has an unknown seam")
        if failing_stage == "conditional_repair_preflight":
            return "reachable", None, None
        return "unreachable", failing_stage, failure_reason
    if seam == "before_first_pair_step":
        return "reachable", None, None
    sequence = (
        ("R1_consumer", "X_chart") if mode == "R_then_X"
        else ("X_chart", "R1_consumer")
    )
    if seam == "between_pair_steps":
        if failing_stage == sequence[0]:
            return "unreachable", failing_stage, failure_reason
        return "reachable", None, None
    _require(seam == "before_conditional_repair",
             "ordered causal seam ledger has an unknown seam")
    if failing_stage == "conditional_repair_preflight":
        return "reachable", None, None
    return "unreachable", failing_stage, failure_reason


def _derived_occurrence_sort_key(
    row: Mapping[str, object],
) -> tuple[object, ...]:
    witness = _literal_witness(row["witness"])
    return (
        _witness_sort_key(witness), int(row["instance_ordinal"]),
        str(row["occurrence_id"]),
    )


def _canonical_derived_occurrences(
    rows: Sequence[Mapping[str, object]],
) -> list[dict[str, object]]:
    return [dict(row) for row in sorted(rows, key=_derived_occurrence_sort_key)]


def _normalize_derived_occurrences(
    rows: Sequence[Mapping[str, object]],
) -> list[dict[str, object]]:
    """Maximally reduce literal opposites without choosing an owner by ID."""

    by_column: dict[int, list[dict[str, object]]] = {}
    for raw in rows:
        row = dict(raw)
        witness = _literal_witness(row["witness"])
        by_column.setdefault(witness.column, []).append(row)
    output = []
    for column in sorted(by_column):
        by_orbit: dict[
            tuple[tuple[int, int], ...],
            dict[tuple[tuple[int, int], ...], list[dict[str, object]]],
        ] = {}
        for row in by_column[column]:
            entries = _literal_witness(row["witness"]).entries
            opposite = tuple((index, -value) for index, value in entries)
            orbit = min(entries, opposite)
            by_orbit.setdefault(orbit, {}).setdefault(entries, []).append(row)
        survivors = []
        for orbit in sorted(by_orbit):
            opposite = tuple((index, -value) for index, value in orbit)

            def semantic_key(row: Mapping[str, object]) -> tuple[object, ...]:
                return (
                    _literal_witness(row["witness"]).term_sha256,
                    tuple(row["owners"]), row["origin"],
                    "" if row["operation_id"] is None
                    else str(row["operation_id"]),
                    tuple(row["provenance_ids"]),
                    int(row["instance_ordinal"]),
                )

            left = sorted(by_orbit[orbit].get(orbit, ()), key=semantic_key)
            right = sorted(
                by_orbit[orbit].get(opposite, ()), key=semantic_key,
            )
            if len(left) == len(right):
                continue
            majority, minority = (
                (left, right) if len(left) > len(right) else (right, left)
            )
            survivor_semantics = {
                semantic_key(row)[:-1] for row in majority
            }
            _require(
                not minority or len(survivor_semantics) == 1,
                "derived seam has an owner-ambiguous cancellation",
            )
            survivors.extend(majority[:len(majority) - len(minority)])
        _require(len(survivors) <= 1,
                 "derived seam retains a repeated support column")
        output.extend(survivors)
    return _canonical_derived_occurrences(output)


def _formal_obligation_row(
    *, arm_id: str, entrance: Mapping[str, object], handoff: RawHandoff,
    raw_handoff: Mapping[str, object],
) -> dict[str, object]:
    _pre, formal_owner, provenance = _expected_arm_prestate(
        cut_id=arm_id, handoff=handoff, raw_handoff=raw_handoff,
    )
    witness = _literal_witness(entrance["missing_witness"])
    payload = {
        "schema": "plan24_formal_obligation_v1",
        "witness": witness.to_data(),
        "witness_class_id": full_witness_class_id(witness),
        "formal_owner_id": formal_owner, "cut_id": arm_id,
        "entrance_operation_id": entrance["operation_id"],
        "provenance_ids": list(provenance), "live": False,
    }
    return {**payload, "obligation_id": stable_digest(payload)}


def _prefix_state_id(
    *, phase: str, arm_id: str, handoff: RawHandoff,
    occurrences: Sequence[Mapping[str, object]],
    formal: Mapping[str, object], source: Sparse, current: Sparse,
    paths: Sequence[str], kinds: Sequence[str], roles: Sequence[str], peak: int,
) -> str:
    rows = _canonical_derived_occurrences(occurrences)
    payload = {
        "schema": "plan24_relative_service_prefix_v1",
        "phase": phase, "arm_id": arm_id,
        "source_future_id": handoff.source_future_id,
        "occurrences": [{key: value for key, value in row.items()
                         if key != "protected"} for row in rows],
        "formal_obligation_id": formal["obligation_id"],
        "source_tensor_entries": [list(row) for row in source],
        "current_tensor_entries": [list(row) for row in current],
        "boundary_entries": [list(row)
                             for row in handoff.source_boundary_entries],
        "goal_pairs": [list(row) for row in handoff.source_goal_pairs],
        "path_ids": list(paths), "step_kinds": list(kinds),
        "step_roles": list(roles), "peak_weight": peak,
        "formal_obligation_is_live": False,
    }
    return stable_digest(payload)


def _relative_state_id(
    *, arm_id: str, handoff: RawHandoff,
    occurrences: Sequence[Mapping[str, object]],
    formal: Mapping[str, object], source: Sparse, conditional: Sparse,
    remaining: Sequence[str], used: Sequence[str], paths: Sequence[str],
    kinds: Sequence[str], roles: Sequence[str], peak: int,
) -> str:
    rows = _canonical_derived_occurrences(occurrences)
    payload = {
        "schema": "plan24_relative_post_expansion_state_v1",
        "arm_id": arm_id, "source_future_id": handoff.source_future_id,
        "live_occurrences": [{key: value for key, value in row.items()
                              if key != "protected"} for row in rows],
        "formal_obligation": dict(formal),
        "source_tensor_entries": [list(row) for row in source],
        "conditional_tensor_entries": [list(row) for row in conditional],
        "boundary_entries": [list(row)
                             for row in handoff.source_boundary_entries],
        "goal_pairs": [list(row) for row in handoff.source_goal_pairs],
        "remaining_resource_ids": list(remaining),
        "used_resource_ids": list(used), "path_ids": list(paths),
        "step_kinds": list(kinds), "step_roles": list(roles),
        "peak_weight": peak, "formal_obligation_is_live": False,
    }
    return stable_digest(payload)


def _common_trace_state_id(
    occurrences: Sequence[Mapping[str, object]],
    resources: Mapping[str, object],
) -> str:
    return stable_digest({
        "schema": "plan24_common_causal_state_v1",
        "occurrences": sorted((
            str(row["occurrence_id"]),
            _literal_witness(row["witness"]).term_sha256,
            list(row["owners"]),
        ) for row in occurrences),
        "resource_context_id": resources["resource_context_id"],
    })


def _common_trace_step_payload(
    *, live: Sequence[Mapping[str, object]],
    operation: IndependentOperation, role: str,
    resources: Mapping[str, object], contract: ChartResourceContract,
) -> tuple[list[dict[str, object]], dict[str, object], dict[str, object]]:
    """Replay one arm-independent ordered-trace step from literal rows."""

    pending = [dict(row) for row in live]
    selected = []
    missing = []
    adapters = []
    for wanted in _canonical_multiset(operation.required_terms):
        index = next((index for index, row in enumerate(pending)
                      if _literal_witness(row["witness"]) == wanted), None)
        if index is None:
            wanted_class = full_witness_class_id(wanted)
            index = next((index for index, row in enumerate(pending)
                          if full_witness_class_id(_literal_witness(
                              row["witness"]
                          )) == wanted_class), None)
        if index is None:
            missing.append(wanted)
            continue
        actual = pending.pop(index)
        selected.append(actual)
        adapter = _producer_gauge_adapter_id(
            _literal_witness(actual["witness"]), wanted,
        )
        if adapter is not None:
            adapters.append(adapter)

    before_state_id = _common_trace_state_id(live, resources)
    resource_before = resources if role == "X_chart" else None
    if missing:
        missing = list(_canonical_multiset(missing))
        payload = {
            "schema": "plan24_causal_step_v1",
            "operation_id": operation.operation_id, "step_role": role,
            "status": "blocked",
            "required_terms": [row.to_data()
                               for row in operation.required_terms],
            "produced_terms": [row.to_data()
                               for row in operation.produced_terms],
            "missing_terms": [row.to_data() for row in missing],
            "consumed_occurrence_ids": [], "produced_occurrence_ids": [],
            "gauge_adapter_ids": [], "resource_before": resource_before,
            "resource_after": None, "before_state_id": before_state_id,
            "after_state_id": None, "pre_frontier_weight": len(live),
            "post_live_weight": None, "collision_columns": [],
        }
        return [dict(row) for row in live], dict(resources), {
            **payload, "step_id": stable_digest(payload),
        }

    selected_ids = {str(row["occurrence_id"]) for row in selected}
    owners = tuple(sorted({
        str(owner) for row in selected for owner in row["owners"]
    }))
    frontier = [dict(row) for row in live
                if str(row["occurrence_id"]) not in selected_ids]
    produced_rows = []
    for ordinal, witness in enumerate(operation.produced_terms):
        occurrence_id = stable_digest({
            "schema": "plan24_common_causal_occurrence_v1",
            "operation_id": operation.operation_id, "ordinal": ordinal,
            "witness_id": witness.term_sha256,
            "consumed_occurrence_ids": sorted(selected_ids),
            "owners": list(owners),
        })
        produced_rows.append({
            "occurrence_id": occurrence_id, "witness": witness.to_data(),
            "owners": list(owners),
        })
    frontier.extend(produced_rows)
    frontier.sort(key=lambda row: (
        _literal_witness(row["witness"]).term_key,
        full_witness_class_id(_literal_witness(row["witness"])),
        str(row["occurrence_id"]),
    ))
    column_counts = Counter(
        _literal_witness(row["witness"]).column for row in frontier
    )
    collisions = sorted(
        column for column, count in column_counts.items() if count > 1
    )
    if collisions:
        payload = {
            "schema": "plan24_causal_step_v1",
            "operation_id": operation.operation_id, "step_role": role,
            "status": "blocked",
            "required_terms": [row.to_data()
                               for row in operation.required_terms],
            "produced_terms": [row.to_data()
                               for row in operation.produced_terms],
            "missing_terms": [], "consumed_occurrence_ids": [],
            "produced_occurrence_ids": [], "gauge_adapter_ids": [],
            "resource_before": resource_before, "resource_after": None,
            "before_state_id": before_state_id, "after_state_id": None,
            "pre_frontier_weight": len(frontier),
            "post_live_weight": None, "collision_columns": collisions,
        }
        return [dict(row) for row in live], dict(resources), {
            **payload, "step_id": stable_digest(payload),
        }

    after_resources = (
        _chart_resource_state(contract, "committed")
        if role == "X_chart" else dict(resources)
    )
    after_state_id = _common_trace_state_id(frontier, after_resources)
    payload = {
        "schema": "plan24_causal_step_v1",
        "operation_id": operation.operation_id, "step_role": role,
        "status": "applied",
        "required_terms": [row.to_data() for row in operation.required_terms],
        "produced_terms": [row.to_data() for row in operation.produced_terms],
        "missing_terms": [],
        "consumed_occurrence_ids": sorted(selected_ids),
        "produced_occurrence_ids": sorted(
            str(row["occurrence_id"]) for row in produced_rows
        ),
        "gauge_adapter_ids": sorted(adapters),
        "resource_before": resource_before,
        "resource_after": after_resources if role == "X_chart" else None,
        "before_state_id": before_state_id, "after_state_id": after_state_id,
        "pre_frontier_weight": len(frontier),
        "post_live_weight": len(frontier), "collision_columns": [],
    }
    return frontier, after_resources, {
        **payload, "step_id": stable_digest(payload),
    }


def _common_trace_not_reached_payload(
    *, live: Sequence[Mapping[str, object]],
    operation: IndependentOperation, role: str,
    resources: Mapping[str, object],
) -> dict[str, object]:
    resource_before = resources if role == "X_chart" else None
    payload = {
        "schema": "plan24_causal_step_v1",
        "operation_id": operation.operation_id, "step_role": role,
        "status": "not_reached",
        "required_terms": [row.to_data() for row in operation.required_terms],
        "produced_terms": [row.to_data() for row in operation.produced_terms],
        "missing_terms": [], "consumed_occurrence_ids": [],
        "produced_occurrence_ids": [], "gauge_adapter_ids": [],
        "resource_before": resource_before, "resource_after": None,
        "before_state_id": _common_trace_state_id(live, resources),
        "after_state_id": None, "pre_frontier_weight": len(live),
        "post_live_weight": None, "collision_columns": [],
    }
    return {**payload, "step_id": stable_digest(payload)}


def _ordered_common_trace_id(
    *, pair_id: str, mode: str, handoff: RawHandoff,
    raw_handoff: Mapping[str, object], consumer: IndependentOperation,
    chart: IndependentOperation, contract: ChartResourceContract,
    variants: Mapping[str, Mapping[str, object]],
) -> str:
    """Rebuild the producer's arm-independent ordered normal form."""

    clean_cuts = [
        str(cut_id) for cut_id, row in raw_handoff["entrance_by_cut"].items()
        if not row["visible_cooutput_terms"]
    ]
    _require(len(clean_cuts) == 1,
             "ordered common trace has no unique raw clean arm")
    clean_rows = _canonical_derived_occurrences(_expected_arm_prestate(
        cut_id=clean_cuts[0], handoff=handoff, raw_handoff=raw_handoff,
    )[0])
    live = [{
        "occurrence_id": row["occurrence_id"],
        "witness": dict(row["witness"]), "owners": list(row["owners"]),
    } for row in clean_rows]
    starting = _canonical_multiset(
        _literal_witness(row["witness"]) for row in live
    )
    resources = _chart_resource_state(contract, "available")
    sequence = (
        ((consumer, "R1_consumer"), (chart, "X_chart"))
        if mode == "R_then_X" else
        ((chart, "X_chart"), (consumer, "R1_consumer"))
    )
    after_first, resources_after_first, first_step = \
        _common_trace_step_payload(
            live=live, operation=sequence[0][0], role=sequence[0][1],
            resources=resources, contract=contract,
        )
    if first_step["status"] == "applied":
        _after_second, _resources_after_second, second_step = \
            _common_trace_step_payload(
                live=after_first, operation=sequence[1][0],
                role=sequence[1][1], resources=resources_after_first,
                contract=contract,
            )
    else:
        second_step = _common_trace_not_reached_payload(
            live=live, operation=sequence[1][0], role=sequence[1][1],
            resources=resources,
        )
    steps = (first_step, second_step)
    blocked = next((row for row in steps if row["status"] == "blocked"), None)

    initial_counts = Counter(full_witness_class_id(row) for row in starting)
    consumer_required = Counter(
        full_witness_class_id(row) for row in consumer.required_terms
    )
    chart_required = Counter(
        full_witness_class_id(row) for row in chart.required_terms
    )
    shared = consumer_required & chart_required
    shared_unique = {
        key for key, count in (consumer_required + chart_required).items()
        if key in shared and count > initial_counts[key]
    }

    def has_missing(required: Sequence[TermWitness]) -> bool:
        counts = Counter(initial_counts)
        for witness in required:
            witness_class = full_witness_class_id(witness)
            if counts[witness_class]:
                counts[witness_class] -= 1
            else:
                return True
        return False

    consumer_missing = has_missing(consumer.required_terms)
    chart_missing = has_missing(chart.required_terms)
    forced_order = (
        "conflict" if shared_unique else
        "R_then_X" if not consumer_missing and chart_missing else
        "X_then_R" if not chart_missing and consumer_missing else "none"
    )
    classifications = []
    if blocked is not None:
        classifications.append(
            "repeated_column_or_frontier_obstruction"
            if blocked["collision_columns"] else
            "nonjoinable_with_exact_residual"
        )
    if forced_order == mode:
        classifications.append(f"forced_{mode}")
    if blocked is None:
        classifications.append("completed_causal_presentation")

    variant_rows = sorted(
        variants.values(), key=lambda row: str(row["variant_id"]),
    )
    _require(bool(variant_rows),
             "ordered common trace lost its maximum-matching exterior")
    variant = variant_rows[0]
    raw_required = _canonical_multiset(
        (*consumer.required_terms, *chart.required_terms)
    )
    raw_produced = _canonical_multiset(
        (*consumer.produced_terms, *chart.produced_terms)
    )
    reduced_required = _canonical_multiset(
        _literal_witness(row) for row in variant["external_required_terms"]
    )
    reduced_produced = _canonical_multiset(
        _literal_witness(row) for row in variant["external_produced_terms"]
    )
    payload = {
        "schema": "plan24_ordered_common_trace_v1", "pair_id": pair_id,
        "order": mode,
        "starting_prerequisites": [row.to_data() for row in starting],
        "steps": list(steps),
        "first_blocked_step": None if blocked is None
        else blocked["step_role"],
        "raw_required_terms": [row.to_data() for row in raw_required],
        "raw_produced_terms": [row.to_data() for row in raw_produced],
        "reduced_required_terms": [row.to_data()
                                   for row in reduced_required],
        "reduced_produced_terms": [row.to_data()
                                   for row in reduced_produced],
        "cancellation_endpoints": list(variant["endpoints"]),
        "cancellation_edges": list(variant["cancellation_edges"]),
        "resource_effect_ids": list(contract.resource_ids),
        "complete_missing_terms": [] if blocked is None
        else list(blocked["missing_terms"]),
        "intermediate_frontier": max(
            int(first_step["pre_frontier_weight"]),
            int(first_step["post_live_weight"] or 0),
            int(second_step["pre_frontier_weight"]),
            int(second_step["post_live_weight"] or 0),
        ),
        "classifications": sorted(set(classifications)),
        "status": (
            "completed" if blocked is None else
            "obstructed" if blocked["collision_columns"] else "blocked"
        ),
    }
    return stable_digest(payload)


def _future_service_sides(
    *, seam: str, mode: str, entrance: Mapping[str, object],
    handoff: RawHandoff, consumer: IndependentOperation,
    chart: IndependentOperation, atomic_variant: Mapping[str, object] | None,
) -> tuple[
    tuple[TermWitness, ...],
    tuple[tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]], ...],
]:
    later_outputs = []
    operations = []
    if seam == "before_formal_entrance":
        later_outputs.extend(
            _literal_witness(row) for row in entrance["produced_terms"]
        )
    if seam in {"before_formal_entrance", "before_A_expansion"}:
        later_outputs.extend(handoff.expansion_operation.produced_terms)
        operations.append((
            handoff.expansion_operation.required_terms,
            handoff.expansion_operation.produced_terms,
        ))
    if seam in {
        "before_formal_entrance", "before_A_expansion",
        "before_first_pair_step", "before_atomic",
    }:
        if mode == "atomic":
            _require(atomic_variant is not None,
                     "atomic seam has no independently rebuilt variant")
            required = _canonical_multiset(_literal_witness(row) for row in
                                           atomic_variant[
                                               "external_required_terms"
                                           ])
            produced = _canonical_multiset(_literal_witness(row) for row in
                                           atomic_variant[
                                               "external_produced_terms"
                                           ])
            later_outputs.extend(produced)
            operations.append((required, produced))
        else:
            first, second = (
                (consumer, chart) if mode == "R_then_X"
                else (chart, consumer)
            )
            later_outputs.extend(first.produced_terms)
            later_outputs.extend(second.produced_terms)
            operations.extend((
                (first.required_terms, first.produced_terms),
                (second.required_terms, second.produced_terms),
            ))
    elif seam == "between_pair_steps":
        second = chart if mode == "R_then_X" else consumer
        later_outputs.extend(second.produced_terms)
        operations.append((second.required_terms, second.produced_terms))
    later_outputs.extend(handoff.repair_operation.produced_terms)
    operations.append((
        handoff.repair_operation.required_terms,
        handoff.repair_operation.produced_terms,
    ))
    return _canonical_multiset(later_outputs), tuple(operations)


def _derive_service_context_snapshot(
    *, causal: Mapping[str, object], residual_row: Mapping[str, object],
    outcome: Mapping[str, object], handoff: RawHandoff,
    raw_handoff: Mapping[str, object], entrance: Mapping[str, object],
    consumer: IndependentOperation, chart: IndependentOperation,
    chart_contract: ChartResourceContract,
    atomic_variant: Mapping[str, object] | None,
    pair_variants: Mapping[str, Mapping[str, object]],
) -> dict[str, object]:
    """Rebuild one exact seam from the raw source and checked route ledger."""

    arm_id = str(causal["arm_id"])
    seam = str(causal["seam"])
    mode = str(causal["mode"])
    formal = _formal_obligation_row(
        arm_id=arm_id, entrance=entrance, handoff=handoff,
        raw_handoff=raw_handoff,
    )
    source = term_sum(handoff.source_witnesses)
    conditional = add_sparse(
        source, _literal_witness(entrance["missing_witness"]).entries,
    )

    ordinals: Counter[str] = Counter()
    source_rows = []
    for raw_source in handoff.source_occurrences:
        witness_class = full_witness_class_id(raw_source.witness)
        source_rows.append(_relative_occurrence_row(
            witness=raw_source.witness, owners=raw_source.owners,
            origin="named_source", operation_id=None, provenance_ids=(),
            instance_ordinal=ordinals[witness_class],
        ))
        ordinals[witness_class] += 1
    source_rows = _canonical_derived_occurrences(source_rows)

    pending = list(source_rows)
    selected = []
    for binding in entrance["source_present"]:
        wanted = _literal_witness(binding["witness"])
        index = next((index for index, row in enumerate(pending)
                      if _literal_witness(row["witness"]) == wanted), None)
        if index is None:
            wanted_class = full_witness_class_id(wanted)
            index = next((index for index, row in enumerate(pending)
                          if full_witness_class_id(_literal_witness(
                              row["witness"]
                          )) == wanted_class), None)
        _require(index is not None,
                 "derived formal entrance lacks a named-source occurrence")
        selected.append(pending.pop(index))
    entrance_owners = tuple(sorted({
        str(formal["formal_owner_id"]),
        *(owner for row in selected for owner in row["owners"]),
    }))
    entrance_rows = list(pending)
    a_plus = _literal_witness(entrance["a_plus_witness"])
    for witness in _canonical_multiset(
        _literal_witness(row) for row in entrance["produced_terms"]
    ):
        witness_class = full_witness_class_id(witness)
        same_class = [
            int(row["instance_ordinal"]) for row in entrance_rows
            if full_witness_class_id(_literal_witness(row["witness"]))
            == witness_class
        ]
        entrance_rows.append(_relative_occurrence_row(
            witness=witness, owners=entrance_owners,
            origin="formal_arm" if witness == a_plus else "arm_cooutput",
            operation_id=str(entrance["operation_id"]),
            provenance_ids=tuple(formal["provenance_ids"]),
            instance_ordinal=0 if not same_class else max(same_class) + 1,
        ))
    entrance_rows = _normalize_derived_occurrences(entrance_rows)

    post_rows = _canonical_derived_occurrences(
        _expected_arm_prestate(
            cut_id=arm_id, handoff=handoff, raw_handoff=raw_handoff,
        )[0]
    )
    replay = outcome["replay"]
    _require(
        post_rows == _canonical_derived_occurrences(replay["pre_occurrences"]),
        "service route does not start at the raw entrance/expansion prestate",
    )

    source_peak = len(source_rows)
    entrance_frontier = (
        len(source_rows) - len(selected)
        + len(tuple(entrance["produced_terms"]))
    )
    entrance_peak = max(source_peak, entrance_frontier, len(entrance_rows))
    expansion_frontier = (
        len(entrance_rows)
        - len(handoff.expansion_operation.required_terms)
        + len(handoff.expansion_operation.produced_terms)
    )
    post_peak = max(entrance_peak, expansion_frontier, len(post_rows))
    paths = [str(entrance["operation_id"]),
             handoff.expansion_operation.operation_id]
    kinds = ["relative", "macro"]
    roles = ["formal_A_entrance", "direct_A_expansion"]
    resources = list(chart_contract.resource_ids)
    states: dict[str, dict[str, object]] = {
        "before_formal_entrance": {
            "occurrences": source_rows, "remaining": [], "used": [],
            "paths": [], "kinds": [], "roles": [], "peak": source_peak,
            "state_id": _prefix_state_id(
                phase="before_formal_entrance", arm_id=arm_id,
                handoff=handoff, occurrences=source_rows, formal=formal,
                source=source, current=source, paths=(), kinds=(), roles=(),
                peak=source_peak,
            ),
        },
        "before_A_expansion": {
            "occurrences": entrance_rows, "remaining": [], "used": [],
            "paths": paths[:1], "kinds": kinds[:1], "roles": roles[:1],
            "peak": entrance_peak,
            "state_id": _prefix_state_id(
                phase="before_A_expansion", arm_id=arm_id, handoff=handoff,
                occurrences=entrance_rows, formal=formal, source=source,
                current=conditional, paths=paths[:1], kinds=kinds[:1],
                roles=roles[:1], peak=entrance_peak,
            ),
        },
    }
    pair_state = {
        "occurrences": post_rows, "remaining": resources, "used": [],
        "paths": list(paths), "kinds": list(kinds), "roles": list(roles),
        "peak": post_peak,
    }
    pair_state["state_id"] = _relative_state_id(
        arm_id=arm_id, handoff=handoff, occurrences=post_rows,
        formal=formal, source=source, conditional=conditional,
        remaining=resources, used=(), paths=paths, kinds=kinds,
        roles=roles, peak=post_peak,
    )
    pair_seam = "before_atomic" if mode == "atomic" \
        else "before_first_pair_step"
    states[pair_seam] = pair_state

    current = dict(pair_state)
    committed_count = 0
    for step in replay["steps"]:
        if step["status"] != "committed":
            break
        before_rows = {
            str(row["occurrence_id"]): dict(row)
            for row in current["occurrences"]
        }
        selected_ids = set(step["selected_occurrence_ids"])
        _require(selected_ids <= set(before_rows),
                 "derived service seam step consumes a non-live occurrence")
        for occurrence_id in selected_ids:
            before_rows.pop(occurrence_id)
        for row in step["output_occurrences"]:
            occurrence_id = str(row["occurrence_id"])
            _require(occurrence_id not in before_rows,
                     "derived service seam step repeats an occurrence ID")
            before_rows[occurrence_id] = dict(row)
        for left_id, right_id in step["canceled_occurrence_pairs"]:
            _require(left_id in before_rows and right_id in before_rows,
                     "derived service seam cancellation is not live")
            before_rows.pop(left_id)
            before_rows.pop(right_id)
        after_rows = _canonical_derived_occurrences(before_rows.values())
        role = str(step["step_role"])
        next_paths = [*current["paths"], str(step["operation_id"])]
        next_kinds = [
            *current["kinds"], "chart" if role == "X_chart" else "context",
        ]
        next_roles = [*current["roles"], role]
        next_remaining = list(current["remaining"])
        next_used = list(current["used"])
        if role in {"X_chart", "atomic_R1_X"}:
            next_remaining, next_used = [], resources
        frontier = (
            len(current["occurrences"])
            - len(selected_ids) + len(step["output_occurrences"])
        )
        next_peak = max(int(current["peak"]), frontier, len(after_rows))
        current = {
            "occurrences": after_rows, "remaining": next_remaining,
            "used": next_used, "paths": next_paths,
            "kinds": next_kinds, "roles": next_roles, "peak": next_peak,
        }
        current["state_id"] = _relative_state_id(
            arm_id=arm_id, handoff=handoff, occurrences=after_rows,
            formal=formal, source=source, conditional=conditional,
            remaining=next_remaining, used=next_used, paths=next_paths,
            kinds=next_kinds, roles=next_roles, peak=next_peak,
        )
        committed_count += 1
        if committed_count == 1 and mode != "atomic":
            states["between_pair_steps"] = dict(current)
    expected_step_count = 1 if mode == "atomic" else 2
    pair_interface_classes = {
        handoff.r1_minus_class_id, handoff.x_plus_class_id,
    }
    pair_interface_clear = not any(
        full_witness_class_id(_literal_witness(row["witness"]))
        in pair_interface_classes
        for row in current["occurrences"]
    )
    if committed_count == expected_step_count and pair_interface_clear:
        states["before_conditional_repair"] = dict(current)
    _require(seam in states,
             "reachable causal seam is absent from the raw route replay")
    state = states[seam]
    if seam in {"before_formal_entrance", "before_A_expansion"}:
        _require(not state["remaining"] and not state["used"],
                 "prefix seam acquired chart resources too early")

    later_outputs, future_operations = _future_service_sides(
        seam=seam, mode=mode, entrance=entrance, handoff=handoff,
        consumer=consumer, chart=chart, atomic_variant=atomic_variant,
    )
    live_classes = {
        full_witness_class_id(_literal_witness(row["witness"]))
        for row in state["occurrences"]
    }
    later = tuple(sorted({
        full_witness_class_id(row) for row in later_outputs
        if full_witness_class_id(row) not in live_classes
    }))
    circular = tuple(sorted({
        _service_class_id(_service_operation(
            _canonical_multiset(produced), _canonical_multiset(required),
        ))
        for required, produced in future_operations
    }))
    future_inverse = tuple(sorted({
        _service_effect_id(produced, required)
        for required, produced in future_operations
    }))
    context_occurrences = [{
        "occurrence_id": row["occurrence_id"],
        "witness": dict(row["witness"]), "owners": list(row["owners"]),
        "protected": bool(row["protected"]),
    } for row in sorted(state["occurrences"], key=lambda row: (
        _literal_witness(row["witness"]).term_key,
        full_witness_class_id(_literal_witness(row["witness"])),
        str(row["occurrence_id"]),
    ))]
    normal_form_id = (
        atomic_variant["normal_form_id"] if atomic_variant is not None else
        _ordered_common_trace_id(
            pair_id=str(causal["pair_id"]), mode=mode, handoff=handoff,
            raw_handoff=raw_handoff, consumer=consumer, chart=chart,
            contract=chart_contract, variants=pair_variants,
        )
    )
    return {
        "before_state_id": state["state_id"],
        "live_occurrences": context_occurrences,
        "formal_hole_witness": _literal_witness(
            entrance["missing_witness"]
        ).to_data(),
        "later_output_class_ids": list(later),
        "circular_service_ids": list(circular),
        "future_inverse_effect_ids": list(future_inverse),
        "forbidden_columns": sorted({
            61_843, *tuple(outcome["replay"]["collision_columns"]),
        }),
        "inherited_service_count": 0, "peak_weight": state["peak"],
        "source_future_id": handoff.source_future_id,
        "boundary_entries": [list(row)
                             for row in handoff.source_boundary_entries],
        "goal_pairs": [list(row) for row in handoff.source_goal_pairs],
        "remaining_resource_ids": list(state["remaining"]),
        "used_resource_ids": list(state["used"]),
        "normal_form_id": normal_form_id,
    }


def _normalize_service_context_snapshot(
    value: object, *, causal: Mapping[str, object], handoff: RawHandoff,
    expected: Mapping[str, object],
) -> dict[str, object]:
    raw = _mapping(value, "service context snapshot")
    occurrences = []
    compact_occurrences = []
    seen = set()
    for item in _rows(raw.get("live_occurrences"), "service seam occurrences"):
        occurrence_id = item.get("occurrence_id")
        witness = _literal_witness(item.get("witness"))
        owners = _label_rows(item.get("owners"), "service seam owners")
        protected = item.get("protected")
        _require(
            _valid_id(occurrence_id) and occurrence_id not in seen
            and owners and type(protected) is bool
            and protected is (witness.column in {
                *_PROTECTED_ANCHOR_COLUMNS, _PROTECTED_M_COLUMN,
            }),
            "service seam occurrence is duplicated or ownerless",
        )
        seen.add(str(occurrence_id))
        row = {
            "occurrence_id": occurrence_id, "witness": witness.to_data(),
            "owners": list(owners), "protected": protected,
        }
        occurrences.append(row)
        compact_occurrences.append([
            occurrence_id, witness.term_sha256, list(owners), protected,
        ])
    occurrences.sort(key=lambda row: (
        _literal_witness(row["witness"]).term_key,
        full_witness_class_id(_literal_witness(row["witness"])),
        str(row["occurrence_id"]),
    ))
    compact_occurrences = [[
        row["occurrence_id"], row["witness"]["term_sha256"],
        row["owners"], row["protected"],
    ] for row in occurrences]
    formal = _literal_witness(raw.get("formal_hole_witness"))
    later = _id_rows(
        raw.get("later_output_class_ids"), "later output classes", unique=True,
    )
    circular = _id_rows(
        raw.get("circular_service_ids"), "circular service IDs", unique=True,
    )
    future_inverse = _id_rows(
        raw.get("future_inverse_effect_ids"),
        "future inverse service effects", unique=True,
    )
    forbidden = tuple(raw.get("forbidden_columns", ()))
    inherited = raw.get("inherited_service_count")
    peak = raw.get("peak_weight")
    normal_form_id = raw.get("normal_form_id")
    before_state_id = raw.get("before_state_id")
    source_future_id = raw.get("source_future_id")
    boundary = _sparse_rows(raw.get("boundary_entries"), "service boundary")
    goals = _goal_rows(raw.get("goal_pairs"), "service goals")
    remaining = _label_rows(
        raw.get("remaining_resource_ids"), "seam remaining resources",
    )
    used = _label_rows(raw.get("used_resource_ids"), "seam used resources")
    _require(
        occurrences and _valid_id(normal_form_id) and _valid_id(before_state_id)
        and forbidden == tuple(sorted(set(forbidden)))
        and all(type(row) is int and 0 <= row < 91_125 for row in forbidden)
        and inherited in {0, 1} and type(peak) is int
        and len(occurrences) <= peak <= 32
        and not (set(remaining) & set(used))
        and len({_literal_witness(row["witness"]).column
                 for row in occurrences}) == len(occurrences)
        and len({full_witness_class_id(_literal_witness(row["witness"]))
                 for row in occurrences}) == len(occurrences)
        and source_future_id == handoff.source_future_id
        and boundary == handoff.source_boundary_entries
        and goals == handoff.source_goal_pairs
        and not any(
            _literal_witness(row["witness"]).column == formal.column
            or full_witness_class_id(_literal_witness(row["witness"]))
            == full_witness_class_id(formal)
            for row in occurrences
        ),
        "service seam snapshot changes the source or materializes its hole",
    )
    expected_normal_form = expected.get("normal_form_id")
    _require(
        occurrences == expected["live_occurrences"]
        and before_state_id == expected["before_state_id"]
        and formal.to_data() == expected["formal_hole_witness"]
        and list(later) == expected["later_output_class_ids"]
        and list(circular) == expected["circular_service_ids"]
        and list(future_inverse) == expected["future_inverse_effect_ids"]
        and list(forbidden) == expected["forbidden_columns"]
        and inherited == expected["inherited_service_count"]
        and peak == expected["peak_weight"]
        and source_future_id == expected["source_future_id"]
        and [list(row) for row in boundary] == expected["boundary_entries"]
        and [list(row) for row in goals] == expected["goal_pairs"]
        and list(remaining) == expected["remaining_resource_ids"]
        and list(used) == expected["used_resource_ids"]
        and (expected_normal_form is None
             or normal_form_id == expected_normal_form),
        "service seam snapshot differs from the raw causal route or future",
    )
    context_payload = {
        "schema": "plan24_service_seam_context_v1",
        "residual_id": causal["residual_id"], "pair_id": causal["pair_id"],
        "arm_id": causal["arm_id"], "mode": causal["mode"],
        "seam": causal["seam"], "normal_form_id": normal_form_id,
        "atomic_variant_id": causal["atomic_variant_id"],
        "before_state_id": before_state_id,
        "live_occurrences": compact_occurrences,
        "formal_hole_witness_id": formal.term_sha256,
        "later_output_class_ids": list(later),
        "circular_service_ids": list(circular),
        "future_inverse_effect_ids": list(future_inverse),
        "forbidden_columns": list(forbidden),
        "inherited_service_count": inherited, "peak_weight": peak,
        "source_future_id": source_future_id,
        "boundary_entries": [list(row) for row in boundary],
        "goal_pairs": [list(row) for row in goals],
        "remaining_resource_ids": list(remaining),
        "used_resource_ids": list(used),
    }
    _require(
        causal["context_id"] == stable_digest(context_payload),
        "service context ID does not replay from its literal snapshot",
    )
    normalized = {
        "normal_form_id": normal_form_id, "before_state_id": before_state_id,
        "live_occurrences": occurrences,
        "formal_hole_witness": formal.to_data(),
        "later_output_class_ids": list(later),
        "circular_service_ids": list(circular),
        "future_inverse_effect_ids": list(future_inverse),
        "forbidden_columns": list(forbidden),
        "inherited_service_count": inherited, "peak_weight": peak,
        "source_future_id": source_future_id,
        "boundary_entries": [list(row) for row in boundary],
        "goal_pairs": [list(row) for row in goals],
        "remaining_resource_ids": list(remaining),
        "used_resource_ids": list(used),
    }
    _require(dict(raw) == normalized,
             "service context snapshot is noncanonical or unchecked")
    return normalized


_PROVIDER_FAILURE_BY_JOIN_STATUS = {
    "endpoint_absent": "source_missing",
    "multiplicity_short": "source_missing",
    "source_prerequisite_absent": "source_missing",
    "protected_context_conflict": "protected_context_blocked",
    "owner_resource_mismatch": "protected_context_blocked",
    "column_collision": "collision",
    "circular_dependency": "later_pair_failure",
    "extra_output_obstruction": "extra_output_obstruction",
    "suffix_replay_failure": "later_pair_failure",
    "repair_replay_failure": "repair_failure",
}


def _service_effect_id(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> str:
    return stable_digest({
        "schema": "plan24_service_effect_class_pair_v1",
        "required_counter": [list(row) for row in sorted(Counter(
            full_witness_class_id(row) for row in required
        ).items())],
        "produced_counter": [list(row) for row in sorted(Counter(
            full_witness_class_id(row) for row in produced
        ).items())],
    })


def _normalize_full_gauge_adapter(value: object, label: str) -> dict[str, object]:
    raw = _mapping(value, label)
    source = _literal_witness(raw.get("source_witness"))
    target = _literal_witness(raw.get("target_witness"))
    signs = tuple(raw.get("factor_signs", ()))
    payload = {
        "schema": "plan24_gauge_adapter_v1",
        "source_witness": source.to_data(),
        "target_witness": target.to_data(),
        "factor_signs": list(signs),
        "direction": [source.term_sha256, target.term_sha256],
    }
    _require(
        len(signs) == 3 and all(row in {-1, 1} for row in signs)
        and signs[0] * signs[1] * signs[2] == 1
        and source != target
        and full_witness_class_id(source) == full_witness_class_id(target)
        and all(
            tuple(sign * coefficient for coefficient in source_factor)
            == target_factor
            for sign, source_factor, target_factor in zip(
                signs, source.factors, target.factors, strict=True,
            )
        )
        and raw.get("adapter_id") == stable_digest(payload),
        f"{label} changes the directed factor gauge",
    )
    normalized = {**payload, "adapter_id": raw.get("adapter_id")}
    _require(dict(raw) == normalized, f"{label} carries unchecked fields")
    return normalized


def _normalize_suffix_occurrences(
    value: object, label: str,
) -> tuple[list[dict[str, object]], dict[str, TermWitness]]:
    rows = []
    witnesses = {}
    for raw in _rows(value, label):
        normalized, witness = _normalize_relative_occurrence(raw, label)
        occurrence_id = str(normalized["occurrence_id"])
        _require(occurrence_id not in witnesses,
                 f"{label} repeats an occurrence")
        rows.append(normalized)
        witnesses[occurrence_id] = witness
    rows.sort(key=lambda row: (
        _witness_sort_key(_literal_witness(row["witness"])),
        int(row["instance_ordinal"]), str(row["occurrence_id"]),
    ))
    _require(list(value) == rows, f"{label} is noncanonical")
    return rows, witnesses


def _suffix_resource_state(
    value: object, label: str, *, allow_none: bool,
) -> tuple[list[str], list[str]] | None:
    if value is None:
        _require(allow_none, f"{label} is unexpectedly absent")
        return None
    raw = _mapping(value, label)
    remaining = _label_rows(
        raw.get("remaining_resource_ids"), f"{label} remaining",
    )
    used = _label_rows(raw.get("used_resource_ids"), f"{label} used")
    normalized = {
        "remaining_resource_ids": list(remaining),
        "used_resource_ids": list(used),
    }
    _require(not (set(remaining) & set(used)) and dict(raw) == normalized,
             f"{label} is overlapping or noncanonical")
    return list(remaining), list(used)


def _suffix_state_id(
    *, occurrences: Sequence[Mapping[str, object]], phase: str,
    arm_id: str, source_future_id: str,
    formal: Mapping[str, object], source: Sparse, boundary: Sparse,
    goals: Sequence[tuple[int, int]], remaining: Sequence[str],
    used: Sequence[str], paths: Sequence[str], kinds: Sequence[str],
    roles: Sequence[str], peak: int,
) -> str:
    witnesses = tuple(_literal_witness(row["witness"]) for row in occurrences)
    current = term_sum(witnesses)
    formal_witness = _literal_witness(formal["witness"])
    conditional = add_sparse(source, formal_witness.entries)
    _require(
        len(paths) == len(kinds) == len(roles)
        and len(occurrences) <= peak <= 32
        and not (set(remaining) & set(used))
        and all(
            full_witness_class_id(row) != full_witness_class_id(formal_witness)
            and row.column != formal_witness.column
            for row in witnesses
        ),
        "suffix state materializes its hole or loses its path/resource ledger",
    )
    if phase in {"before_formal_entrance", "before_A_expansion"}:
        _require(
            current == (source if phase == "before_formal_entrance"
                        else conditional)
            and not remaining and not used,
            "relative prefix suffix state changes source-plus-hole",
        )
        payload = {
            "schema": "plan24_relative_service_prefix_v1",
            "phase": phase, "arm_id": arm_id,
            "source_future_id": source_future_id,
            "occurrences": list(occurrences),
            "formal_obligation_id": formal["obligation_id"],
            "source_tensor_entries": [list(row) for row in source],
            "current_tensor_entries": [list(row) for row in current],
            "boundary_entries": [list(row) for row in boundary],
            "goal_pairs": [list(row) for row in goals],
            "path_ids": list(paths), "step_kinds": list(kinds),
            "step_roles": list(roles), "peak_weight": peak,
            "formal_obligation_is_live": False,
        }
    else:
        _require(current == conditional,
                 "post-expansion suffix state changes conditional tensor")
        payload = {
            "schema": "plan24_relative_post_expansion_state_v1",
            "arm_id": arm_id, "source_future_id": source_future_id,
            "live_occurrences": list(occurrences),
            "formal_obligation": dict(formal),
            "source_tensor_entries": [list(row) for row in source],
            "conditional_tensor_entries": [list(row) for row in conditional],
            "boundary_entries": [list(row) for row in boundary],
            "goal_pairs": [list(row) for row in goals],
            "remaining_resource_ids": list(remaining),
            "used_resource_ids": list(used),
            "path_ids": list(paths), "step_kinds": list(kinds),
            "step_roles": list(roles), "peak_weight": peak,
            "formal_obligation_is_live": False,
        }
    return stable_digest(payload)


def _suffix_initial_path(
    descriptor: Mapping[str, object], *, entrance_operation_id: str,
    expansion_operation_id: str, consumer_operation_id: str,
    chart_operation_id: str, atomic_variant_id: str | None,
) -> tuple[str, tuple[str, ...], tuple[str, ...], tuple[str, ...]]:
    seam = str(descriptor["seam"])
    mode = str(descriptor["mode"])
    paths: list[str] = []
    kinds: list[str] = []
    roles: list[str] = []
    phase = "before_formal_entrance"
    if seam != "before_formal_entrance":
        paths.append(entrance_operation_id)
        kinds.append("relative")
        roles.append("formal_A_entrance")
        phase = "before_A_expansion"
    if seam not in {"before_formal_entrance", "before_A_expansion"}:
        paths.append(expansion_operation_id)
        kinds.append("macro")
        roles.append("direct_A_expansion")
        phase = "post_expansion"
    if seam == "between_pair_steps":
        operation_id, role, kind = (
            (consumer_operation_id, "R1_consumer", "context")
            if mode == "R_then_X" else
            (chart_operation_id, "X_chart", "chart")
        )
        paths.append(operation_id); kinds.append(kind); roles.append(role)
    elif seam == "before_conditional_repair":
        if mode == "atomic":
            _require(atomic_variant_id is not None,
                     "atomic repair seam lost its variant")
            paths.append(atomic_variant_id)
            kinds.append("context"); roles.append("atomic_R1_X")
        else:
            sequence = (
                ((consumer_operation_id, "R1_consumer", "context"),
                 (chart_operation_id, "X_chart", "chart"))
                if mode == "R_then_X" else
                ((chart_operation_id, "X_chart", "chart"),
                 (consumer_operation_id, "R1_consumer", "context"))
            )
            for operation_id, role, kind in sequence:
                paths.append(operation_id); kinds.append(kind); roles.append(role)
    return phase, tuple(paths), tuple(kinds), tuple(roles)


def _expected_trace_selection(
    occurrences: Sequence[Mapping[str, object]],
    required: Sequence[TermWitness],
) -> tuple[list[tuple[TermWitness, Mapping[str, object], TermWitness]],
           tuple[TermWitness, ...], list[dict[str, object]]]:
    pending = list(occurrences)
    selected = []
    missing = []
    adapters = []
    for wanted in _canonical_multiset(required):
        index = next((position for position, actual in enumerate(pending)
                      if _literal_witness(actual["witness"]) == wanted), None)
        if index is None:
            wanted_class = full_witness_class_id(wanted)
            index = next((position for position, actual in enumerate(pending)
                          if full_witness_class_id(_literal_witness(
                              actual["witness"]
                          )) == wanted_class), None)
        if index is None:
            missing.append(wanted)
            continue
        actual = pending.pop(index)
        actual_witness = _literal_witness(actual["witness"])
        selected.append((wanted, actual, actual_witness))
        if actual_witness != wanted:
            signs = []
            for source_factor, target_factor in zip(
                actual_witness.factors, wanted.factors, strict=True,
            ):
                sign = next(sign for sign in (-1, 1)
                            if tuple(sign * value for value in source_factor)
                            == target_factor)
                signs.append(sign)
            payload = {
                "schema": "plan24_gauge_adapter_v1",
                "source_witness": actual_witness.to_data(),
                "target_witness": wanted.to_data(),
                "factor_signs": signs,
                "direction": [actual_witness.term_sha256,
                              wanted.term_sha256],
            }
            adapters.append({**payload, "adapter_id": stable_digest(payload)})
    adapters.sort(key=lambda row: str(row["adapter_id"]))
    return selected, _canonical_multiset(missing), adapters


def _occurrence_semantic_key(
    row: Mapping[str, object],
) -> tuple[object, ...]:
    witness = _literal_witness(row["witness"])
    return (
        witness.column, witness.entries, witness.factors,
        witness.spatial_class, witness.profile, witness.flexible,
        tuple(row["owners"]), row["origin"],
        "" if row["operation_id"] is None else row["operation_id"],
        tuple(row["provenance_ids"]), int(row["instance_ordinal"]),
    )


def _same_survivor_semantics(
    left: Mapping[str, object], right: Mapping[str, object],
) -> bool:
    left_witness = _literal_witness(left["witness"])
    right_witness = _literal_witness(right["witness"])
    return (
        left_witness == right_witness
        and tuple(left["owners"]) == tuple(right["owners"])
        and left["origin"] == right["origin"]
        and left["operation_id"] == right["operation_id"]
        and tuple(left["provenance_ids"]) == tuple(right["provenance_ids"])
    )


def _maximal_occurrence_cancellation(
    occurrences: Sequence[Mapping[str, object]],
) -> tuple[
    tuple[tuple[str, str], ...], tuple[int, ...], tuple[int, ...],
    tuple[dict[str, object], ...] | None,
]:
    """Cancel opposite literal orbits without opaque-ID tie breaking."""

    by_column: dict[int, list[Mapping[str, object]]] = {}
    for row in occurrences:
        witness = _literal_witness(row["witness"])
        by_column.setdefault(witness.column, []).append(row)
    canceled: list[tuple[str, str]] = []
    output: list[dict[str, object]] = []
    collisions = []
    ambiguities = []
    for column in sorted(by_column):
        by_orbit: dict[
            Sparse, dict[Sparse, list[Mapping[str, object]]]
        ] = {}
        for row in by_column[column]:
            entries = _literal_witness(row["witness"]).entries
            opposite = negate_sparse(entries)
            orbit = min(entries, opposite)
            by_orbit.setdefault(orbit, {}).setdefault(entries, []).append(row)
        survivors: list[Mapping[str, object]] = []
        ambiguous = False
        for orbit in sorted(by_orbit):
            opposite = negate_sparse(orbit)
            left = sorted(by_orbit[orbit].get(orbit, ()),
                          key=_occurrence_semantic_key)
            right = sorted(by_orbit[orbit].get(opposite, ()),
                           key=_occurrence_semantic_key)
            if len(left) == len(right):
                paired_left, paired_right = left, right
            else:
                majority, minority = (
                    (left, right) if len(left) > len(right) else (right, left)
                )
                surplus = len(majority) - len(minority)
                if minority and not all(
                    _same_survivor_semantics(majority[0], row)
                    for row in majority[1:]
                ):
                    ambiguous = True
                    continue
                survivors.extend(majority[:surplus])
                paired_left = majority[surplus:]
                paired_right = minority
            for left_row, right_row in zip(
                paired_left, paired_right, strict=True,
            ):
                canceled.append(tuple(sorted((
                    str(left_row["occurrence_id"]),
                    str(right_row["occurrence_id"]),
                ))))
        if ambiguous:
            ambiguities.append(column)
            collisions.append(column)
        elif len(survivors) > 1:
            collisions.append(column)
        elif survivors:
            output.append(dict(survivors[0]))
    if collisions:
        normalized = None
    else:
        output.sort(key=lambda row: (
            _witness_sort_key(_literal_witness(row["witness"])),
            int(row["instance_ordinal"]), str(row["occurrence_id"]),
        ))
        normalized = tuple(output)
    return (
        tuple(sorted(canceled)), tuple(sorted(set(collisions))),
        tuple(sorted(set(ambiguities))), normalized,
    )


def _expected_trace_cancellations(
    occurrences: Sequence[Mapping[str, object]],
) -> tuple[tuple[str, str], ...]:
    canceled, _collisions, _ambiguities, _normalized = \
        _maximal_occurrence_cancellation(occurrences)
    return canceled


def _normalize_suffix_step(
    value: object, *, state: Mapping[str, object], role: str,
    operation_id: str, required: Sequence[TermWitness],
    produced: Sequence[TermWitness], formal: Mapping[str, object],
    a_plus_witness: TermWitness | None,
    expected_provenance: Sequence[str],
    source: Sparse, boundary: Sparse, goals: Sequence[tuple[int, int]],
    resource_universe: Sequence[str], atomic_variant: Mapping[str, object] | None,
) -> tuple[dict[str, object], dict[str, object] | None]:
    raw = _mapping(value, "service suffix step")
    raw_required = _canonical_multiset(_literal_witness(row) for row in _rows(
        raw.get("required_terms"), "suffix required terms",
    ))
    raw_produced = _canonical_multiset(_literal_witness(row) for row in _rows(
        raw.get("produced_terms"), "suffix produced terms",
    ))
    relative_formal = raw.get("relative_formal_witness")
    formal_witness = _literal_witness(formal["witness"])
    _require(
        raw.get("step_role") == role and raw.get("operation_id") == operation_id
        and raw_required == _canonical_multiset(required)
        and raw_produced == _canonical_multiset(produced)
        and (
            role == "formal_A_entrance"
            and _literal_witness(relative_formal) == formal_witness
            and term_sum((*raw_required, formal_witness))
            == term_sum(raw_produced)
            or role != "formal_A_entrance" and relative_formal is None
            and term_sum(raw_required) == term_sum(raw_produced)
        ),
        "service suffix step changes a raw operation or relative entrance",
    )
    before_rows, _before_witnesses = _normalize_suffix_occurrences(
        raw.get("before_occurrences"), "suffix before occurrences",
    )
    _require(
        before_rows == state["occurrences"]
        and raw.get("before_state_id") == state["state_id"],
        "service suffix step is spliced onto another exact state",
    )
    resource_before = _suffix_resource_state(
        raw.get("resource_before"), "suffix resource before", allow_none=False,
    )
    _require(resource_before == (state["remaining"], state["used"]),
             "service suffix step changes its incoming resource ledger")

    selected, expected_missing, expected_adapters = _expected_trace_selection(
        before_rows, raw_required,
    )
    if role == "atomic_R1_X":
        _require(atomic_variant is not None,
                 "atomic suffix has no checked variant")
        expected_adapters.extend(
            _normalize_full_gauge_adapter(
                edge["gauge_adapter"], "atomic internal gauge adapter",
            )
            for edge in atomic_variant["cancellation_edges"]
            if edge["gauge_adapter"] is not None
        )
        expected_adapters.sort(key=lambda row: str(row["adapter_id"]))
    supplied_adapters = [_normalize_full_gauge_adapter(
        row, "suffix gauge adapter",
    ) for row in _rows(raw.get("gauge_adapters"), "suffix gauge adapters")]
    supplied_adapters.sort(key=lambda row: str(row["adapter_id"]))
    missing = _canonical_multiset(_literal_witness(row) for row in _rows(
        raw.get("missing_terms"), "suffix missing terms",
    ))
    expected_selected_ids = tuple(sorted(
        str(actual["occurrence_id"]) for _wanted, actual, _witness in selected
    ))
    selected_ids = _id_rows(
        raw.get("selected_occurrence_ids"), "suffix selected IDs", unique=True,
    )
    _require(
        missing == expected_missing and supplied_adapters == expected_adapters
        and selected_ids == (() if missing else expected_selected_ids),
        "service suffix selection is not exact-first and transactional",
    )

    produced_rows, _produced_witnesses = _normalize_suffix_occurrences(
        raw.get("produced_occurrences"), "suffix produced occurrences",
    )
    working = [row for row in before_rows
               if row["occurrence_id"] not in set(selected_ids)]
    inherited_owners = tuple(sorted({
        owner for _wanted, actual, _witness in selected
        for owner in actual["owners"]
    }))
    if role == "formal_A_entrance":
        inherited_owners = tuple(sorted({
            *inherited_owners, str(formal["formal_owner_id"]),
        }))
    expected_origin = {
        "formal_A_entrance": "formal_arm",
        "direct_A_expansion": "A_expansion",
        "R1_consumer": "R1_consumer", "X_chart": "X_chart",
        "atomic_R1_X": "atomic_R1_X",
        "conditional_repair_preflight": "fixed_repair",
    }.get(role)
    if role == "chart_resource_attach" or missing:
        _require(not produced_rows,
                 "blocked/resource-only suffix step fabricates tensor outputs")
    else:
        expected_witnesses = list(_canonical_multiset(raw_produced))
        _require(
            Counter(row["witness"]["term_sha256"] for row in produced_rows)
            == Counter(row.term_sha256 for row in expected_witnesses),
            "suffix output occurrence ledger changes produced multiplicity",
        )
        for row in produced_rows:
            witness = _literal_witness(row["witness"])
            origin = expected_origin
            if role == "formal_A_entrance":
                _require(a_plus_witness is not None,
                         "formal entrance has no grounded A+ output")
                origin = (
                    "formal_arm" if witness == a_plus_witness
                    else "arm_cooutput"
                )
            _require(
                row["operation_id"] == operation_id
                and row["origin"] == origin
                and tuple(row["provenance_ids"])
                == tuple(sorted(set(expected_provenance))),
                "suffix output occurrence changes its operation/provenance role",
            )
            if role != "atomic_R1_X":
                _require(tuple(row["owners"]) == inherited_owners,
                         "suffix output occurrence teleports owners")
            same_class_ordinals = [
                int(actual["instance_ordinal"]) for actual in working
                if full_witness_class_id(_literal_witness(actual["witness"]))
                == full_witness_class_id(witness)
            ]
            expected_ordinal = (0 if not same_class_ordinals
                                else max(same_class_ordinals) + 1)
            _require(row["instance_ordinal"] == expected_ordinal,
                     "suffix output occurrence changes its next ordinal")
            working.append(row)
    if role == "atomic_R1_X" and produced_rows:
        _require(atomic_variant is not None,
                 "atomic suffix outputs have no checked variant")
        endpoint_by_id = {
            str(row["endpoint_id"]): row for row in atomic_variant["endpoints"]
        }
        selected_by_endpoint = {}
        pending_selected = list(selected)
        for endpoint_id in atomic_variant["external_required_endpoint_ids"]:
            wanted = _literal_witness(endpoint_by_id[endpoint_id]["witness"])
            index = next((position for position, (required_witness, _row, _actual)
                          in enumerate(pending_selected)
                          if required_witness == wanted), None)
            _require(index is not None,
                     "atomic suffix cannot bind an external input endpoint")
            _wanted, actual, _actual_witness = pending_selected.pop(index)
            selected_by_endpoint[endpoint_id] = actual
        owner_by_output = {}
        for component in atomic_variant["owner_components"]:
            reachable = tuple(sorted({
                owner
                for endpoint_id, _placeholder in component[
                    "input_owner_bindings"
                ] if endpoint_id in selected_by_endpoint
                for owner in selected_by_endpoint[endpoint_id]["owners"]
            }))
            for endpoint_id, _placeholder in component[
                "output_owner_bindings"
            ]:
                owner_by_output[endpoint_id] = reachable
        _require(
            all(owner_by_output.get(endpoint_id) for endpoint_id in
                atomic_variant["external_produced_endpoint_ids"]),
            "atomic suffix has ownerless external output component",
        )
        pending_output_rows = list(produced_rows)
        for endpoint_id in atomic_variant["external_produced_endpoint_ids"]:
            witness = _literal_witness(endpoint_by_id[endpoint_id]["witness"])
            index = next((
                position for position, row in enumerate(pending_output_rows)
                if _literal_witness(row["witness"]) == witness
            ), None)
            _require(index is not None,
                     "atomic suffix lost an external output endpoint")
            row = pending_output_rows.pop(index)
            _require(tuple(row["owners"]) == owner_by_output[endpoint_id],
                     "atomic suffix output violates component owner flow")

    expected_cancellations, cancellation_collisions, ambiguities, \
        normalized_after = _maximal_occurrence_cancellation(working)
    cancellations = _id_pair_rows(
        raw.get("canceled_occurrence_pairs"), "suffix cancellations",
    )
    _require(cancellations == expected_cancellations,
             "suffix cancellation ledger is incomplete or nonliteral")
    status = raw.get("status")
    reason = raw.get("reason")
    pre_frontier = len(before_rows) - len(selected_ids) + len(raw_produced)
    formal_contamination = any(
        full_witness_class_id(row) == full_witness_class_id(formal_witness)
        for row in raw_produced
    )
    expected_block_reason = None
    if missing:
        expected_block_reason = (
            "repair_required_exact_source_absent"
            if role == "conditional_repair_preflight" else
            "atomic_required_exact_source_absent"
            if role == "atomic_R1_X" else "required_exact_source_absent"
        )
    elif role != "chart_resource_attach" and formal_contamination:
        expected_block_reason = "formal_obligation_contamination"
    elif role != "chart_resource_attach" and pre_frontier > 32:
        expected_block_reason = "positive_expansion_frontier"
    elif cancellation_collisions:
        marker = (
            "ambiguous_owner_cancellation" if ambiguities else
            "column_collision" if role in {
                "formal_A_entrance", "direct_A_expansion",
            } else "repeated_support_column"
        )
        expected_block_reason = marker + (
            ":" + ",".join(map(str, cancellation_collisions))
            if role in {
                "formal_A_entrance", "direct_A_expansion",
                "conditional_repair_preflight",
            } else ""
        )
    elif normalized_after is not None and role in {
        "R1_consumer", "X_chart", "atomic_R1_X",
        "conditional_repair_preflight",
    }:
        before_protected = {
            _literal_witness(row["witness"]).column: row
            for row in before_rows
            if _literal_witness(row["witness"]).column in {
                *_PROTECTED_ANCHOR_COLUMNS, _PROTECTED_M_COLUMN,
            }
        }
        after_protected = {
            _literal_witness(row["witness"]).column: row
            for row in normalized_after
            if _literal_witness(row["witness"]).column in before_protected
        }
        changed = next((column for column, before in before_protected.items()
                        if column not in after_protected or (
                            before["witness"], before["owners"]
                        ) != (after_protected[column]["witness"],
                              after_protected[column]["owners"])), None)
        if changed is not None:
            expected_block_reason = (
                "protected_m_owner_changed"
                if changed == _PROTECTED_M_COLUMN else "sealed_anchor_changed"
            )
    if (expected_block_reason is None
            and role == "conditional_repair_preflight"):
        live_columns = {
            _literal_witness(row["witness"]).column for row in before_rows
        }
        if state["remaining"]:
            expected_block_reason = "open_chart_resources"
        elif 61_843 in live_columns:
            expected_block_reason = "repair_collision_column_live"
        elif not any(
            formal["formal_owner_id"] in row["owners"]
            for row in (normalized_after or ())
        ):
            expected_block_reason = "formal_owner_not_visible"
    expected_status = (
        "blocked" if expected_block_reason is not None else "applied"
    )
    expected_reason = expected_block_reason or (
        "chart_resources_attached" if role == "chart_resource_attach" else
        "ready" if role == "conditional_repair_preflight" else
        None if role == "atomic_R1_X" else "applied"
    )
    _require(
        status == expected_status and type(reason) is str and bool(reason)
        and (expected_reason is None or reason == expected_reason),
        "suffix step status/reason differs from its independently replayed gates",
    )
    resource_after = _suffix_resource_state(
        raw.get("resource_after"), "suffix resource after",
        allow_none=status == "blocked",
    )
    if status == "blocked":
        _require(raw.get("after_occurrences") is None
                 and raw.get("after_state_id") is None
                 and resource_after is None,
                 "blocked suffix step commits an after-state")
        normalized = {
            "step_role": role, "operation_id": operation_id,
            "required_terms": [row.to_data() for row in raw_required],
            "produced_terms": [row.to_data() for row in raw_produced],
            "relative_formal_witness": (
                formal_witness.to_data()
                if role == "formal_A_entrance" else None
            ),
            "before_state_id": state["state_id"],
            "before_occurrences": before_rows,
            "selected_occurrence_ids": list(selected_ids),
            "missing_terms": [row.to_data() for row in missing],
            "gauge_adapters": supplied_adapters,
            "produced_occurrences": produced_rows,
            "canceled_occurrence_pairs": [list(row) for row in cancellations],
            "after_occurrences": None, "after_state_id": None,
            "resource_before": {
                "remaining_resource_ids": state["remaining"],
                "used_resource_ids": state["used"],
            },
            "resource_after": None, "status": status, "reason": reason,
        }
        _require(dict(raw) == normalized,
                 "blocked suffix step carries unchecked fields")
        return normalized, None

    _require(normalized_after is not None,
             "applied suffix step has no unambiguous normalized state")
    after_expected = list(normalized_after)
    after_rows, _after_witnesses = _normalize_suffix_occurrences(
        raw.get("after_occurrences"), "suffix after occurrences",
    )
    _require(after_rows == after_expected,
             "applied suffix after-state is not before-selected+outputs-cancel")
    universe = list(resource_universe)
    if role == "chart_resource_attach":
        expected_resource_after = (universe, [])
    elif role in {"X_chart", "atomic_R1_X"}:
        expected_resource_after = ([], universe)
    else:
        expected_resource_after = (state["remaining"], state["used"])
    _require(resource_after == expected_resource_after,
             "applied suffix step changes the one-use resource transaction")
    if role == "chart_resource_attach":
        next_phase = state["phase"]
        paths = state["paths"]; kinds = state["kinds"]; roles = state["roles"]
        peak = state["peak"]
    else:
        next_phase = (
            "before_A_expansion" if role == "formal_A_entrance" else
            "post_expansion" if role == "direct_A_expansion" else
            state["phase"]
        )
        kind = {
            "formal_A_entrance": "relative",
            "direct_A_expansion": "macro", "X_chart": "chart",
            "conditional_repair_preflight": "preflight",
        }.get(role, "context")
        paths = [*state["paths"], operation_id]
        kinds = [*state["kinds"], kind]
        roles = [*state["roles"], role]
        peak = max(int(state["peak"]),
                   len(before_rows) - len(selected_ids) + len(raw_produced),
                   len(after_rows))
    after_state_id = _suffix_state_id(
        occurrences=after_rows, phase=str(next_phase),
        arm_id=str(state["arm_id"]),
        source_future_id=str(state["source_future_id"]), formal=formal,
        source=source, boundary=boundary, goals=goals,
        remaining=expected_resource_after[0], used=expected_resource_after[1],
        paths=paths, kinds=kinds, roles=roles, peak=peak,
    )
    _require(raw.get("after_state_id") == after_state_id,
             "suffix after-state ID does not bind its typed exact state")
    normalized = {
        "step_role": role, "operation_id": operation_id,
        "required_terms": [row.to_data() for row in raw_required],
        "produced_terms": [row.to_data() for row in raw_produced],
        "relative_formal_witness": (
            formal_witness.to_data() if role == "formal_A_entrance" else None
        ),
        "before_state_id": state["state_id"],
        "before_occurrences": before_rows,
        "selected_occurrence_ids": list(selected_ids),
        "missing_terms": [row.to_data() for row in missing],
        "gauge_adapters": supplied_adapters,
        "produced_occurrences": produced_rows,
        "canceled_occurrence_pairs": [list(row) for row in cancellations],
        "after_occurrences": after_rows, "after_state_id": after_state_id,
        "resource_before": {
            "remaining_resource_ids": state["remaining"],
            "used_resource_ids": state["used"],
        },
        "resource_after": {
            "remaining_resource_ids": expected_resource_after[0],
            "used_resource_ids": expected_resource_after[1],
        },
        "status": status, "reason": reason,
    }
    _require(dict(raw) == normalized,
             "applied suffix step carries unchecked fields")
    next_state = {
        **state, "occurrences": after_rows, "phase": next_phase,
        "remaining": expected_resource_after[0],
        "used": expected_resource_after[1], "paths": list(paths),
        "kinds": list(kinds), "roles": list(roles), "peak": peak,
        "state_id": after_state_id,
    }
    return normalized, next_state


def _suffix_route_roles(
    descriptor: Mapping[str, object], *, needs_resource_attach: bool,
) -> tuple[str, ...]:
    seam = str(descriptor["seam"])
    mode = str(descriptor["mode"])
    roles = []
    if seam == "before_formal_entrance":
        roles.append("formal_A_entrance")
    if seam in {"before_formal_entrance", "before_A_expansion"}:
        roles.append("direct_A_expansion")
    if needs_resource_attach:
        roles.append("chart_resource_attach")
    if mode == "atomic":
        if seam != "before_conditional_repair":
            roles.append("atomic_R1_X")
    elif seam in {
        "before_formal_entrance", "before_A_expansion",
        "before_first_pair_step",
    }:
        roles.extend(("R1_consumer", "X_chart") if mode == "R_then_X"
                     else ("X_chart", "R1_consumer"))
    elif seam == "between_pair_steps":
        roles.append("X_chart" if mode == "R_then_X" else "R1_consumer")
    return tuple(roles)


def _normalize_suffix_trace(
    value: object, *, descriptor: Mapping[str, object],
    context: Mapping[str, object], service: IndependentServiceClass,
    endpoint: Mapping[str, object], applied_rows: Sequence[Mapping[str, object]],
    applied_peak: int, handoff: RawHandoff,
    entrance: Mapping[str, object], formal: Mapping[str, object],
    consumer_operation: IndependentOperation,
    chart_operation: IndependentOperation,
    chart_contract: ChartResourceContract,
    atomic_variant: Mapping[str, object] | None,
) -> dict[str, object]:
    raw = _mapping(value, "service suffix trace")
    injection_status = raw.get("injection_status")
    injection_reason = raw.get("injection_reason")
    extra_witness_ids = _id_rows(
        raw.get("extra_output_witness_ids"),
        "suffix extra witness IDs", unique=False,
    )
    expected_extra_ids = tuple(endpoint["extra_output_witness_ids"])
    _require(
        injection_status in {"applied", "blocked"}
        and type(injection_reason) is str and bool(injection_reason)
        and extra_witness_ids == expected_extra_ids,
        "service suffix loses its injection or endpoint extras",
    )
    source = term_sum(handoff.source_witnesses)
    boundary = handoff.source_boundary_entries
    goals = handoff.source_goal_pairs
    entrance_operation_id = str(entrance["operation_id"])
    atomic_variant_id = (
        None if atomic_variant is None else str(atomic_variant["variant_id"])
    )
    phase, base_paths, base_kinds, base_roles = _suffix_initial_path(
        descriptor, entrance_operation_id=entrance_operation_id,
        expansion_operation_id=handoff.expansion_operation.operation_id,
        consumer_operation_id=consumer_operation.operation_id,
        chart_operation_id=chart_operation.operation_id,
        atomic_variant_id=atomic_variant_id,
    )
    injected_rows = None
    state = None
    if injection_status == "blocked":
        _require(
            raw.get("injected_phase") is None
            and raw.get("injected_state_id") is None
            and raw.get("injected_occurrences") is None
            and raw.get("injected_resource_state") is None,
            "blocked service injection fabricates a relative state",
        )
    else:
        injected_rows, _injected_witnesses = _normalize_suffix_occurrences(
            raw.get("injected_occurrences"), "suffix injected occurrences",
        )
        injected_resource = _suffix_resource_state(
            raw.get("injected_resource_state"),
            "suffix injected resources", allow_none=False,
        )
        _require(
            injected_resource == (
                list(context["remaining_resource_ids"]),
                list(context["used_resource_ids"]),
            )
            and raw.get("injected_phase") == phase,
            "service injection changes its causal phase or resources",
        )
        applied_pending = [dict(row) for row in applied_rows]
        context_ids = {
            str(row["occurrence_id"]) for row in context["live_occurrences"]
        }
        for occurrence in injected_rows:
            source_occurrence_id = (
                occurrence["occurrence_id"]
                if occurrence["occurrence_id"] in context_ids else None
            )
            match = next((index for index, applied in enumerate(applied_pending)
                          if applied["source_occurrence_id"]
                          == source_occurrence_id
                          and applied["witness"] == occurrence["witness"]
                          and applied["owners"] == occurrence["owners"]), None)
            _require(match is not None,
                     "injected occurrence is absent from source application")
            applied_pending.pop(match)
            if source_occurrence_id is None:
                _require(
                    occurrence["origin"] == "inherited_service"
                    and occurrence["operation_id"] == service.service_id
                    and occurrence["provenance_ids"] == sorted((
                        service.service_id, str(descriptor["context_id"]),
                    )),
                    "service output occurrence changes injection provenance",
                )
        _require(not applied_pending,
                 "source application loses an injected occurrence")
        paths = (*base_paths, service.service_id)
        kinds = (*base_kinds, "context")
        roles = (*base_roles, "inherited_service")
        injected_state_id = _suffix_state_id(
            occurrences=injected_rows, phase=phase,
            arm_id=str(descriptor["arm_id"]),
            source_future_id=handoff.source_future_id, formal=formal,
            source=source, boundary=boundary, goals=goals,
            remaining=injected_resource[0], used=injected_resource[1],
            paths=paths, kinds=kinds, roles=roles, peak=applied_peak,
        )
        _require(raw.get("injected_state_id") == injected_state_id,
                 "injected state ID does not bind its typed relative state")
        state = {
            "occurrences": injected_rows, "phase": phase,
            "arm_id": descriptor["arm_id"],
            "source_future_id": handoff.source_future_id,
            "remaining": injected_resource[0], "used": injected_resource[1],
            "paths": list(paths), "kinds": list(kinds),
            "roles": list(roles), "peak": applied_peak,
            "state_id": injected_state_id,
        }

    expected_roles = _suffix_route_roles(
        descriptor,
        needs_resource_attach=(
            injection_status == "applied"
            and phase in {"before_formal_entrance", "before_A_expansion"}
        ),
    )
    normalized_steps = []
    blocked = injection_status == "blocked"
    for ordinal, raw_step in enumerate(_rows(raw.get("steps"), "suffix steps")):
        _require(not blocked and state is not None
                 and ordinal < len(expected_roles),
                 "service suffix continues after a block or beyond its route")
        role = expected_roles[ordinal]
        if role == "formal_A_entrance":
            required = tuple(
                _literal_witness(row["witness"])
                for row in entrance["source_present"]
            )
            produced = tuple(_literal_witness(row) for row in entrance[
                "produced_terms"
            ])
            operation_id = entrance_operation_id
            variant = None
            step_a_plus = _literal_witness(entrance["a_plus_witness"])
            step_provenance = tuple(sorted({
                operation_id, *tuple(formal["provenance_ids"]),
            }))
        elif role == "direct_A_expansion":
            required = handoff.expansion_operation.required_terms
            produced = handoff.expansion_operation.produced_terms
            operation_id = handoff.expansion_operation.operation_id
            variant = None; step_a_plus = None
            step_provenance = handoff.expansion_operation.provenance_ids
        elif role == "chart_resource_attach":
            required = (); produced = ()
            operation_id = chart_operation.operation_id; variant = None
            step_a_plus = None; step_provenance = ()
        elif role == "R1_consumer":
            required = consumer_operation.required_terms
            produced = consumer_operation.produced_terms
            operation_id = consumer_operation.operation_id; variant = None
            step_a_plus = None
            step_provenance = consumer_operation.provenance_ids
        elif role == "X_chart":
            required = chart_operation.required_terms
            produced = chart_operation.produced_terms
            operation_id = chart_operation.operation_id; variant = None
            step_a_plus = None
            step_provenance = chart_operation.provenance_ids
        else:
            _require(role == "atomic_R1_X" and atomic_variant is not None,
                     "suffix atomic step has no selected variant")
            required = tuple(_literal_witness(row) for row in atomic_variant[
                "external_required_terms"
            ])
            produced = tuple(_literal_witness(row) for row in atomic_variant[
                "external_produced_terms"
            ])
            operation_id = str(atomic_variant["variant_id"])
            variant = atomic_variant
            step_a_plus = None
            step_provenance = tuple(sorted({
                operation_id, str(atomic_variant["pair_id"]),
                *(str(row["operation_id"])
                  for row in atomic_variant["endpoints"]),
            }))
        normalized_step, next_state = _normalize_suffix_step(
            raw_step, state=state, role=role, operation_id=operation_id,
            required=required, produced=produced, formal=formal,
            a_plus_witness=step_a_plus,
            expected_provenance=step_provenance,
            source=source, boundary=boundary, goals=goals,
            resource_universe=chart_contract.resource_ids,
            atomic_variant=variant,
        )
        normalized_steps.append(normalized_step)
        if next_state is None:
            blocked = True
        else:
            state = next_state
    _require(
        blocked or len(normalized_steps) == len(expected_roles),
        "service suffix omits a reachable route step",
    )

    repair_raw = raw.get("repair")
    normalized_repair = None
    if repair_raw is not None:
        _require(not blocked and state is not None
                 and len(normalized_steps) == len(expected_roles),
                 "service suffix attempts repair before its route terminates")
        normalized_repair, next_state = _normalize_suffix_step(
            repair_raw, state=state,
            role="conditional_repair_preflight",
            operation_id=handoff.repair_operation.operation_id,
            required=handoff.repair_operation.required_terms,
            produced=handoff.repair_operation.produced_terms,
            formal=formal, a_plus_witness=None,
            expected_provenance=handoff.repair_operation.provenance_ids,
            source=source, boundary=boundary, goals=goals,
            resource_universe=chart_contract.resource_ids,
            atomic_variant=None,
        )
        if next_state is None:
            blocked = True
        else:
            state = next_state

    if injection_status == "blocked":
        _require(not normalized_steps and normalized_repair is None
                 and state is None,
                 "blocked injection has a fabricated remaining route")
    final_rows = None
    final_resource = None
    final_state_id = None
    if raw.get("final_occurrences") is not None:
        _require(state is not None,
                 "suffix final state exists without an injected route")
        final_rows, _final_witnesses = _normalize_suffix_occurrences(
            raw.get("final_occurrences"), "suffix final occurrences",
        )
        final_resource = _suffix_resource_state(
            raw.get("final_resource_state"), "suffix final resources",
            allow_none=False,
        )
        final_state_id = state["state_id"]
        _require(
            final_rows == state["occurrences"]
            and final_resource == (state["remaining"], state["used"])
            and raw.get("final_state_id") == final_state_id,
            "suffix final state is not its exact terminal route state",
        )
    else:
        _require(raw.get("final_state_id") is None
                 and raw.get("final_resource_state") is None,
                 "suffix null final state retains an ID/resource ledger")

    extra_occurrence_ids = _id_rows(
        raw.get("extra_output_occurrence_ids"),
        "suffix extra occurrence IDs", unique=True,
    )
    fate_rows = []
    for item in _rows(raw.get("extra_output_fates"), "suffix extra fates"):
        witness_id = item.get("witness_id")
        occurrence_id = item.get("occurrence_id")
        fate = item.get("fate")
        _require(
            _valid_id(witness_id)
            and (occurrence_id is None or _valid_id(occurrence_id))
            and fate in {
                "not_materialized", "live_at_injection", "survives",
                "consumed_or_canceled",
            },
            "suffix extra fate is malformed",
        )
        fate_rows.append({
            "witness_id": witness_id, "occurrence_id": occurrence_id,
            "fate": fate,
        })
    fate_rows.sort(key=lambda row: (
        str(row["witness_id"]), "" if row["occurrence_id"] is None
        else str(row["occurrence_id"]), str(row["fate"]),
    ))
    _require(list(raw.get("extra_output_fates", ())) == fate_rows
             and Counter(row["witness_id"] for row in fate_rows)
             == Counter(extra_witness_ids),
             "suffix extra fates do not cover the endpoint multiset")
    injected_by_id = {} if injected_rows is None else {
        str(row["occurrence_id"]): row for row in injected_rows
    }
    final_ids = set() if final_rows is None else {
        str(row["occurrence_id"]) for row in final_rows
    }
    materialized = []
    for row in fate_rows:
        occurrence_id = row["occurrence_id"]
        if injection_status == "blocked":
            _require(occurrence_id is None and row["fate"] == "not_materialized",
                     "blocked injection materializes an endpoint extra")
            continue
        _require(occurrence_id in injected_by_id
                 and injected_by_id[str(occurrence_id)]["witness"][
                     "term_sha256"
                 ] == row["witness_id"],
                 "suffix extra fate names the wrong injected occurrence")
        materialized.append(str(occurrence_id))
        expected_fate = (
            "live_at_injection" if final_rows is None else
            "survives" if occurrence_id in final_ids else
            "consumed_or_canceled"
        )
        _require(row["fate"] == expected_fate,
                 "suffix extra fate differs from terminal membership")
    _require(tuple(sorted(materialized)) == extra_occurrence_ids,
             "suffix extra occurrence IDs are not a fate bijection")

    status = raw.get("status")
    after_state_id = raw.get("after_state_id")
    _require(status in _JOIN_STATUSES and after_state_id == final_state_id,
             "suffix status/after state is incoherent")
    successful = (
        normalized_repair is not None
        and normalized_repair["status"] == "applied"
        and final_rows is not None and final_resource is not None
        and not final_resource[0]
        and all(row["fate"] == "survives" for row in fate_rows)
    )
    consumed_extra = any(
        row["fate"] == "consumed_or_canceled" for row in fate_rows
    )
    _require((status == "conditional_suffix") is successful
             and (not consumed_extra
                  or status == "extra_output_obstruction"),
             "suffix success or chosen-extra survival is false")
    normalized = {
        "injection_status": injection_status,
        "injection_reason": injection_reason,
        "injected_phase": None if state is None and injected_rows is None
        else raw.get("injected_phase"),
        "injected_state_id": raw.get("injected_state_id"),
        "injected_occurrences": injected_rows,
        "injected_resource_state": raw.get("injected_resource_state"),
        "extra_output_witness_ids": list(extra_witness_ids),
        "extra_output_occurrence_ids": list(extra_occurrence_ids),
        "steps": normalized_steps, "repair": normalized_repair,
        "final_state_id": final_state_id, "final_occurrences": final_rows,
        "final_resource_state": raw.get("final_resource_state"),
        "extra_output_fates": fate_rows, "status": status,
        "after_state_id": after_state_id,
    }
    _require(dict(raw) == normalized,
             "service suffix trace is noncanonical or carries unchecked fields")
    return normalized


def _normalize_join_result(
    value: object, *, ordinal: int, descriptor: Mapping[str, object],
    context: Mapping[str, object], residual_row: Mapping[str, object],
    service: IndependentServiceClass, endpoint: Mapping[str, object],
    chart_contract: ChartResourceContract,
    handoff: RawHandoff, entrance: Mapping[str, object],
    formal: Mapping[str, object],
    consumer_operation: IndependentOperation,
    chart_operation: IndependentOperation,
    atomic_variant: Mapping[str, object] | None,
) -> dict[str, object]:
    """Replay the source-service transaction and bind its suffix result."""

    raw = _mapping(value, "lossless service join result")
    required = _canonical_multiset(_literal_witness(row) for row in _rows(
        raw.get("required_terms"), "join required terms",
    ))
    produced = _canonical_multiset(_literal_witness(row) for row in _rows(
        raw.get("produced_terms"), "join produced terms",
    ))
    _require(
        required == service.operation.required_terms
        and produced == service.operation.produced_terms
        and term_sum(required) == term_sum(produced),
        "service join sides differ from the independent service class",
    )
    occurrence_by_id = {}
    witness_by_id = {row.term_sha256: row for row in required + produced}
    for item in context["live_occurrences"]:
        witness = _literal_witness(item["witness"])
        witness_by_id[witness.term_sha256] = witness
        occurrence_by_id[str(item["occurrence_id"])] = {
            "occurrence_id": item["occurrence_id"],
            "witness_id": witness.term_sha256,
            "owners": item["owners"], "protected": item["protected"],
        }
    selected = _id_rows(
        raw.get("selected_occurrence_ids"),
        "join selected occurrences", unique=True,
    )
    # This is an opaque-ID multiset: lexical wire order is canonical, while
    # ``unique=False`` deliberately preserves repeated missing requirements.
    source_missing = _id_rows(
        raw.get("source_missing_witness_ids"),
        "join source-missing witnesses", unique=False,
    )
    _require(
        all(row in occurrence_by_id for row in selected)
        and all(row in witness_by_id for row in source_missing),
        "service join selection references an unknown seam occurrence",
    )
    formal_witness = _literal_witness(context["formal_hole_witness"])
    formal_class = full_witness_class_id(formal_witness)
    formal_conflict = any(
        full_witness_class_id(row) == formal_class
        or descriptor["seam"] == "before_formal_entrance"
        and row.column == formal_witness.column
        for row in required + produced
    )
    circular = (
        service.service_id in set(context["circular_service_ids"])
        or _service_effect_id(required, produced)
        in set(context["future_inverse_effect_ids"])
    )
    # Rebuild the producer's exact-first multiset match even when an earlier
    # formal/circular guard prevents consumption.  Its missing side remains a
    # useful lossless observation in those rolled-back transactions.
    pending = list(occurrence_by_id.items())
    expected_selected = []
    expected_missing = []
    expected_adapters = []
    for wanted in required:
        found = next((
            position for position, (_occurrence_id, occurrence)
            in enumerate(pending)
            if occurrence["witness_id"] == wanted.term_sha256
        ), None)
        if found is None:
            wanted_class = full_witness_class_id(wanted)
            found = next((
                position for position, (_occurrence_id, occurrence)
                in enumerate(pending)
                if full_witness_class_id(witness_by_id[
                    str(occurrence["witness_id"])
                ]) == wanted_class
            ), None)
        if found is None:
            expected_missing.append(wanted.term_sha256)
            continue
        occurrence_id, occurrence = pending.pop(found)
        expected_selected.append(occurrence_id)
        actual = witness_by_id[str(occurrence["witness_id"])]
        adapter_id = _producer_gauge_adapter_id(actual, wanted)
        if adapter_id is not None:
            expected_adapters.append({
                "source_witness_id": actual.term_sha256,
                "target_witness_id": wanted.term_sha256,
                "adapter_id": adapter_id,
            })
    expected_selected.sort()
    expected_missing.sort()
    expected_adapters.sort(key=lambda row: str(row["adapter_id"]))
    _require(
        list(source_missing) == expected_missing,
        "service source-missing multiset is not the canonical exact-first remainder",
    )

    required_adapters = []
    if not formal_conflict and not circular:
        _require(
            list(selected) == expected_selected
            and raw.get("required_gauge_adapters") == expected_adapters,
            "service source selection is not the canonical exact-first match",
        )
        required_adapters = expected_adapters
    else:
        _require(
            not selected and not raw.get("required_gauge_adapters"),
            "formal or circular service guard consumed a seam occurrence",
        )

    expected_applied = None
    expected_applied_state_id = None
    expected_peak = None
    guard_status = None
    if formal_conflict:
        guard_status = "protected_context_conflict"
    elif circular:
        guard_status = "circular_dependency"
    elif source_missing:
        missing_classes = {
            full_witness_class_id(witness_by_id[row])
            for row in source_missing
        }
        guard_status = (
            "circular_dependency" if missing_classes
            & set(context["later_output_class_ids"])
            else "source_prerequisite_absent"
        )
    else:
        selected_set = set(selected)
        inherited_owners = sorted({
            owner for occurrence_id in selected
            for owner in occurrence_by_id[occurrence_id]["owners"]
        })
        _require(inherited_owners,
                 "committed service source transaction has no input owner")
        live = [{
            "witness": witness_by_id[str(row["witness_id"])],
            "owners": list(row["owners"]),
            "source_occurrence_id": occurrence_id,
        } for occurrence_id, row in occurrence_by_id.items()
                if occurrence_id not in selected_set]
        pre_frontier = len(occurrence_by_id) - len(required) + len(produced)
        if pre_frontier > 32:
            guard_status = "extra_output_obstruction"
        else:
            for witness in produced:
                opposite = opposite_witness_class_id(witness)
                cancel = next((
                    index for index, row in enumerate(live)
                    if row["witness"].column == witness.column
                    and full_witness_class_id(row["witness"]) == opposite
                ), None)
                if cancel is not None:
                    guard_status = "extra_output_obstruction"
                    break
                if any(row["witness"].column == witness.column for row in live):
                    guard_status = "column_collision"
                    break
                live.append({
                    "witness": witness, "owners": inherited_owners,
                    "source_occurrence_id": None,
                })
            if guard_status is None and any(
                row["witness"].column in set(context["forbidden_columns"])
                for row in live
            ):
                guard_status = "column_collision"
        if guard_status is None:
            for old_id, old in occurrence_by_id.items():
                if not old["protected"]:
                    continue
                matches = [row for row in live
                           if row["witness"].term_sha256 == old["witness_id"]
                           and row["owners"] == old["owners"]]
                if len(matches) != 1:
                    guard_status = "protected_context_conflict"
                    break
        if guard_status is None:
            live.sort(key=lambda row: (
                row["witness"].term_key,
                full_witness_class_id(row["witness"]),
                "" if row["source_occurrence_id"] is None
                else str(row["source_occurrence_id"]),
                tuple(row["owners"]),
            ))
            _require(
                term_sum(tuple(row["witness"] for row in live))
                == term_sum(tuple(
                    witness_by_id[str(row["witness_id"])]
                    for row in occurrence_by_id.values()
                )),
                "service source transaction changes the 729 tensor",
            )
            expected_applied = [{
                "witness": row["witness"].to_data(),
                "owners": row["owners"],
                "source_occurrence_id": row["source_occurrence_id"],
            } for row in live]
            applied_payload = {
                "schema": "plan24_applied_service_state_v1",
                "before_state_id": context["before_state_id"],
                "service_id": service.service_id,
                "terms": [[
                    row["witness"]["term_sha256"], row["owners"],
                    row["source_occurrence_id"],
                ] for row in expected_applied],
            }
            expected_applied_state_id = stable_digest(applied_payload)
            expected_peak = max(
                int(context["peak_weight"]), pre_frontier,
                len(expected_applied) + (
                    1 if descriptor["seam"] == "before_formal_entrance"
                    else 0
                ),
            )
            if expected_peak > 32:
                guard_status = "extra_output_obstruction"
                expected_applied = None
                expected_applied_state_id = None
                expected_peak = None

    transaction_status = raw.get("source_transaction_status")
    if guard_status is None:
        _require(
            transaction_status == "committed"
            and raw.get("applied_occurrences") == expected_applied
            and raw.get("applied_state_id") == expected_applied_state_id
            and raw.get("applied_peak_weight") == expected_peak,
            "service source transaction does not replay its applied state",
        )
    else:
        _require(
            transaction_status == "rolled_back"
            and raw.get("applied_occurrences") == []
            and raw.get("applied_state_id") is None
            and raw.get("applied_peak_weight") is None
            and raw.get("status") == guard_status,
            "failed service source guard changes state or status",
        )

    endpoint_adapter_ids = tuple(endpoint["gauge_adapter_ids"])
    aggregate_adapters = tuple(sorted({
        *(str(row["adapter_id"]) for row in required_adapters),
        *endpoint_adapter_ids,
    }))
    gauge_ids = _id_rows(
        raw.get("gauge_adapter_ids"), "join aggregate gauge IDs", unique=True,
    )
    missing_terms = _canonical_multiset(_literal_witness(row) for row in _rows(
        raw.get("missing_terms"), "join missing terms",
    ))
    extra_terms = _canonical_multiset(_literal_witness(row) for row in _rows(
        raw.get("extra_output_terms"), "join extra output terms",
    ))
    conflicts = _id_rows(
        raw.get("context_conflict_ids"), "join context conflicts", unique=True,
    )
    status = raw.get("status")
    after_state_id = raw.get("after_state_id")
    _require(
        gauge_ids == aggregate_adapters
        and [row.term_sha256 for row in extra_terms]
        == endpoint["extra_output_witness_ids"]
        and status in _JOIN_STATUSES
        and (after_state_id is None or _valid_id(after_state_id))
        and raw.get("circular") is (status == "circular_dependency")
        and raw.get("exact_729_replay") is True
        and raw.get("conditional_suffix_success")
        is (status == "conditional_suffix")
        and (status != "conditional_suffix"
             or after_state_id is not None and not missing_terms),
        "service join result loses gauges, extras, or status semantics",
    )

    remaining_before = _label_rows(
        raw.get("remaining_resource_ids_before"),
        "join resources remaining before",
    )
    used_before = _label_rows(
        raw.get("used_resource_ids_before"), "join resources used before",
    )
    remaining_after = _label_rows(
        raw.get("remaining_resource_ids_after"),
        "join resources remaining after",
    )
    used_after = _label_rows(
        raw.get("used_resource_ids_after"), "join resources used after",
    )
    universe = set(chart_contract.resource_ids)
    _require(
        remaining_before == tuple(context["remaining_resource_ids"])
        and used_before == tuple(context["used_resource_ids"])
        and not (set(remaining_after) & set(used_after))
        and (
            not (set(remaining_after) | set(used_after))
            or set(remaining_after) | set(used_after) == universe
        )
        and (guard_status is None
             or remaining_after == remaining_before
             and used_after == used_before)
        and (status != "conditional_suffix"
             or not remaining_after and set(used_after) == universe),
        "service join resource transaction is partial or falsely committed",
    )

    suffix_raw = raw.get("suffix_trace")
    if transaction_status == "rolled_back":
        _require(suffix_raw is None,
                 "rolled-back service source carries a suffix trace")
        suffix_trace = None
    else:
        _require(expected_applied is not None and expected_peak is not None,
                 "committed service source lost its applied state")
        suffix_trace = _normalize_suffix_trace(
            suffix_raw, descriptor=descriptor, context=context,
            service=service, endpoint=endpoint,
            applied_rows=expected_applied, applied_peak=expected_peak,
            handoff=handoff, entrance=entrance, formal=formal,
            consumer_operation=consumer_operation,
            chart_operation=chart_operation,
            chart_contract=chart_contract, atomic_variant=atomic_variant,
        )
        _require(
            suffix_trace["status"] == status
            and suffix_trace["after_state_id"] == after_state_id
            and suffix_trace["final_resource_state"] == {
                "remaining_resource_ids": list(remaining_after),
                "used_resource_ids": list(used_after),
            },
            "service join summary differs from its lossless suffix trace",
        )

    join_payload = {
        "schema": "plan24_service_join_v1",
        "schedule_row_id": raw.get("schedule_row_id"),
        "schedule_ordinal": ordinal, "service_id": service.service_id,
        "seam": descriptor["seam"],
        "required_terms": [row.to_data() for row in required],
        "produced_terms": [row.to_data() for row in produced],
        "gauge_adapter_ids": list(gauge_ids),
        "before_state_id": context["before_state_id"],
        "after_state_id": after_state_id,
        "missing_terms": [row.to_data() for row in missing_terms],
        "extra_output_terms": [row.to_data() for row in extra_terms],
        "context_conflict_ids": list(conflicts), "status": status,
        "circular": status == "circular_dependency",
        "exact_729_replay": True,
        "conditional_suffix_success": status == "conditional_suffix",
    }
    _require(
        _valid_id(join_payload["schedule_row_id"])
        and raw.get("join_id") == stable_digest(join_payload),
        "service join ID does not bind its full literal result",
    )
    normalized = {
        **join_payload, "join_id": raw.get("join_id"),
        "selected_occurrence_ids": list(selected),
        "source_missing_witness_ids": list(source_missing),
        "required_gauge_adapters": required_adapters,
        "source_transaction_status": transaction_status,
        "applied_occurrences": expected_applied or [],
        "applied_state_id": expected_applied_state_id,
        "applied_peak_weight": expected_peak,
        "remaining_resource_ids_before": list(remaining_before),
        "used_resource_ids_before": list(used_before),
        "remaining_resource_ids_after": list(remaining_after),
        "used_resource_ids_after": list(used_after),
        "suffix_trace": suffix_trace,
    }
    _require(dict(raw) == normalized,
             "lossless service join row is noncanonical or unchecked")
    return normalized


def _normalize_schedule_evidence(
    value: object, residual: Mapping[str, object],
    direct: Mapping[str, object], services: ServiceQuotient,
    handoff: RawHandoff,
    raw_handoff: Mapping[str, object], inverse: Mapping[str, object],
) -> dict[str, object] | None:
    if value is None:
        return None
    supplied = _mapping(value, "schedule evidence")
    residual_by_id = residual["by_id"]
    _require(isinstance(residual_by_id, Mapping),
             "residual evidence lost its row index")
    operational = set(residual["operational_ids"])
    positive = {
        row for row in operational
        if residual_by_id[row]["missing_witness_ids"]
    }
    expected_candidates = _independent_candidate_sets(residual, services)
    expected_census = _independent_candidate_census(residual, services)

    candidate_rows = _rows(
        supplied.get("candidate_sets"), "schedule candidate sets",
    )
    candidates: dict[str, tuple[tuple[str, str], ...]] = {}
    normalized_candidates = []
    for raw in candidate_rows:
        residual_id = raw.get("residual_id")
        _require(residual_id in positive and residual_id not in candidates,
                 "schedule candidate set references a nonpositive residual")
        raw_matches = raw.get("matches")
        _require(type(raw_matches) in {tuple, list},
                 "schedule matches are not an array")
        matches = tuple(sorted(tuple(row) for row in raw_matches))
        census = expected_census[str(residual_id)]
        normalized_candidate = {
            "residual_id": residual_id,
            "matches": [list(row) for row in matches],
            **census,
        }
        _require(
            len(matches) == len(set(matches))
            and all(len(row) == 2 and _valid_id(row[0])
                    and _valid_id(row[1]) for row in matches)
            and matches == expected_candidates.get(str(residual_id), ())
            and census["zero_witness_excluded"] is (
                not bool(residual_by_id[str(residual_id)][
                    "missing_witness_ids"
                ])
            )
            and int(census["full_coverage_choice_count"]) == len(matches)
            and dict(raw) == normalized_candidate,
            "schedule match shelf differs from literal service endpoint choices",
        )
        candidates[str(residual_id)] = matches
        normalized_candidates.append(normalized_candidate)
    normalized_candidates.sort(key=lambda row: str(row["residual_id"]))
    _require(set(candidates) == positive,
             "schedule omits a positive operational residual candidate row")

    outcome_by_id = direct["outcome_by_id"]
    pair_chart_ids = direct["pair_chart_ids"]
    pair_consumer_ids = direct["pair_consumer_ids"]
    pair_variant_rows = direct["pair_variant_rows"]
    _require(
        isinstance(outcome_by_id, Mapping)
        and isinstance(pair_chart_ids, Mapping)
        and isinstance(pair_consumer_ids, Mapping)
        and isinstance(pair_variant_rows, Mapping),
        "direct evidence lost its outcome or pair-operation indexes",
    )
    expected_causal_keys = set()
    for residual_id in positive:
        row = residual_by_id[residual_id]
        variants: tuple[str | None, ...]
        if row["mode"] == "atomic":
            variants = tuple(sorted({
                str(outcome_by_id[outcome_id]["atomic_variant_id"])
                for outcome_id in row["outcome_ids"]
            }))
        else:
            variants = (None,)
        for variant in variants:
            for seam in _SERVICE_SEAMS:
                expected_causal_keys.add((residual_id, variant, seam))

    context_rows = _rows(
        supplied.get("causal_seams"), "schedule causal seams",
    )
    normalized_causal_seams = []
    normalized_contexts = []
    context_snapshot_by_id: dict[str, dict[str, object]] = {}
    seen_context_keys = set()
    for raw in context_rows:
        residual_id = raw.get("residual_id")
        _require(residual_id in positive,
                 "schedule context references a nonpositive residual")
        source = residual_by_id[residual_id]
        pair_id = raw.get("pair_id")
        arm_id = raw.get("arm_id")
        mode = raw.get("mode")
        variant = raw.get("atomic_variant_id")
        seam = raw.get("seam")
        context_id = raw.get("context_id")
        reachability = raw.get("reachability")
        blocked_after_stage = raw.get("blocked_after_stage")
        failure_reason = raw.get("failure_reason")
        key = (str(residual_id), variant, seam)
        _require(
            pair_id == source["pair_id"] and arm_id == source["arm_id"]
            and mode == source["mode"] and seam in _SERVICE_SEAMS
            and key in expected_causal_keys and key not in seen_context_keys,
            "schedule context changes its residual, mode, or causal seam",
        )
        if mode == "atomic":
            _require(_valid_id(variant),
                     "atomic schedule context lost its variant")
        else:
            _require(variant is None,
                     "ordered schedule context carries an atomic variant")
        expected_reachability = _expected_seam_reachability(
            source, str(seam),
        )
        _require(
            (reachability, blocked_after_stage, failure_reason)
            == expected_reachability
            and (
                reachability == "reachable" and _valid_id(context_id)
                or reachability != "reachable" and context_id is None
            ),
            "causal seam reachability disagrees with the first failed stage",
        )
        seen_context_keys.add(key)
        causal_row = {
            "residual_id": residual_id, "pair_id": pair_id,
            "arm_id": arm_id, "mode": mode,
            "atomic_variant_id": variant, "seam": seam,
            "context_id": context_id,
            "reachability": reachability,
            "blocked_after_stage": blocked_after_stage,
            "failure_reason": failure_reason,
            "context_snapshot": None,
        }
        if reachability == "reachable":
            matching_outcomes = [
                outcome_by_id[outcome_id]
                for outcome_id in source["outcome_ids"]
                if outcome_by_id[outcome_id]["atomic_variant_id"] == variant
            ]
            _require(
                len(matching_outcomes) == 1,
                "causal seam does not select one literal direct route",
            )
            outcome = matching_outcomes[0]
            chart_id = str(pair_chart_ids[str(pair_id)])
            consumer_id = str(pair_consumer_ids[str(pair_id)])
            entrance = raw_handoff["entrance_by_cut"][str(arm_id)]
            atomic_variant = (
                None if variant is None else
                pair_variant_rows[str(pair_id)][str(variant)]
            )
            expected_context = _derive_service_context_snapshot(
                causal=causal_row, residual_row=source, outcome=outcome,
                handoff=handoff, raw_handoff=raw_handoff,
                entrance=entrance,
                consumer=handoff.consumer_operation_by_id[consumer_id],
                chart=handoff.chart_operation_by_id[chart_id],
                chart_contract=handoff.chart_contract_by_id[chart_id],
                atomic_variant=atomic_variant,
                pair_variants=pair_variant_rows[str(pair_id)],
            )
            causal_row["context_snapshot"] = _normalize_service_context_snapshot(
                raw.get("context_snapshot"), causal=causal_row,
                handoff=handoff, expected=expected_context,
            )
            context_snapshot_by_id[str(context_id)] = causal_row[
                "context_snapshot"
            ]
        else:
            _require(raw.get("context_snapshot") is None,
                     "unreachable seam carries a fabricated context state")
        normalized_causal_seams.append(causal_row)
        if reachability == "reachable":
            normalized_contexts.append({
                key: causal_row[key] for key in (
                    "residual_id", "pair_id", "arm_id", "mode",
                    "atomic_variant_id", "seam", "context_id",
                )
            })
    _require(seen_context_keys == expected_causal_keys,
             "schedule does not classify all six causal seams")
    sort_key = lambda row: (
        str(row["residual_id"]), str(row["mode"]),
        "" if row["atomic_variant_id"] is None
        else str(row["atomic_variant_id"]),
        _SERVICE_SEAMS.index(str(row["seam"])), str(row["context_id"]),
    )
    normalized_causal_seams.sort(key=sort_key)
    normalized_contexts.sort(key=sort_key)

    descriptors = tuple(_schedule_descriptors(
        normalized_contexts, candidates,
    ))
    ordering_digest = _stream_digest(
        "plan24_service_schedule_order_v1",
        ({"ordinal": index, "key": list(row.values())}
         for index, row in enumerate(descriptors)),
    )
    payload_digest = _stream_digest(
        "plan24_service_schedule_payload_v1", descriptors,
    )
    manifest = _mapping(supplied.get("manifest"), "schedule manifest")
    _require(
        manifest.get("total_rows") == len(descriptors)
        and manifest.get("ordering_rule") == _SCHEDULE_ORDERING_RULE
        and manifest.get("ordering_digest") == ordering_digest
        and manifest.get("payload_digest") == payload_digest,
        "schedule manifest differs from literal candidate/context expansion",
    )

    service_by_id = {row.service_id: row for row in services.services}
    _require(isinstance(pair_chart_ids, Mapping),
             "direct evidence lost its pair-to-chart binding")
    join_results = []
    for expected_ordinal, raw_join in enumerate(_rows(
        supplied.get("join_results"), "lossless schedule joins",
    )):
        _require(expected_ordinal < len(descriptors),
                 "service join exceeds the frozen descriptor stream")
        descriptor = descriptors[expected_ordinal]
        service = service_by_id[str(descriptor["service_id"])]
        residual_row = residual_by_id[str(descriptor["residual_id"])]
        missing = tuple(
            residual["witness_by_id"][witness_id]
            for witness_id in residual_row["missing_witness_ids"]
        )
        endpoint_choices = _independent_endpoint_match_payloads(
            str(descriptor["residual_id"]), missing, service,
        )
        endpoint = next((
            row for row in endpoint_choices
            if stable_digest(row) == descriptor["produced_gauge_choice_id"]
        ), None)
        _require(
            endpoint is not None,
            "executed service join changes its endpoint choice",
        )
        chart_id = pair_chart_ids[str(descriptor["pair_id"])]
        consumer_id = pair_consumer_ids[str(descriptor["pair_id"])]
        variant_id = descriptor["atomic_variant_id"]
        entrance = raw_handoff["entrance_by_cut"][str(
            descriptor["arm_id"]
        )]
        formal = inverse["formal_by_arm"][str(descriptor["arm_id"])]
        join_results.append(_normalize_join_result(
            raw_join, ordinal=expected_ordinal, descriptor=descriptor,
            context=context_snapshot_by_id[str(descriptor["context_id"])],
            residual_row=residual_row, service=service, endpoint=endpoint,
            chart_contract=handoff.chart_contract_by_id[str(chart_id)],
            handoff=handoff, entrance=entrance, formal=formal,
            consumer_operation=handoff.consumer_operation_by_id[
                str(consumer_id)
            ],
            chart_operation=handoff.chart_operation_by_id[str(chart_id)],
            atomic_variant=(
                None if variant_id is None else pair_variant_rows[
                    str(descriptor["pair_id"])
                ][str(variant_id)]
            ),
        ))

    runs = []
    expected_start = 0
    success_count = 0
    for raw in _rows(supplied.get("result_runs"), "schedule result runs"):
        start = raw.get("start")
        stop = raw.get("stop")
        status = raw.get("status")
        _require(
            start == expected_start and type(stop) is int
            and stop > start and stop <= len(descriptors)
            and status in _JOIN_STATUSES,
            "schedule result runs skip, overlap, or use an unknown status",
        )
        expected_start = stop
        _require(
            all(join_results[ordinal]["status"] == status
                for ordinal in range(start, stop)),
            "schedule status RLE differs from lossless join replay",
        )
        runs.append({"start": start, "stop": stop, "status": status})
    processed = expected_start
    _require(
        processed == len(join_results),
        "schedule result runs do not cover exactly the lossless join prefix",
    )
    success_count = sum(
        row["status"] == "conditional_suffix" for row in join_results
    )
    cursor_raw = supplied.get("cursor")
    normalized_cursor = None
    if cursor_raw is not None:
        cursor = _mapping(cursor_raw, "schedule cursor")
        _require(
            processed < len(descriptors)
            and cursor.get("next_ordinal") == processed
            and _valid_id(cursor.get("cursor_id"))
            and cursor.get("next_descriptor_digest") == stable_digest({
                "schema": "plan24_independent_schedule_descriptor_v1",
                "ordinal": processed, "descriptor": descriptors[processed],
            }),
            "schedule cursor is not the inclusive first-unvisited row",
        )
        normalized_cursor = {
            "cursor_id": cursor["cursor_id"],
            "next_ordinal": processed,
            "next_descriptor_digest": cursor["next_descriptor_digest"],
        }
    complete = processed == len(descriptors) and normalized_cursor is None
    _require(
        (processed == len(descriptors) or normalized_cursor is not None)
        and supplied.get("complete") is complete,
        "schedule completion flag or cursor disagrees with literal result runs",
    )
    pending_count = 0
    joins_by_residual: dict[str, list[dict[str, object]]] = {}
    for ordinal, join in enumerate(join_results):
        joins_by_residual.setdefault(
            str(descriptors[ordinal]["residual_id"]), [],
        ).append(join)
    for residual_id in positive:
        readiness = residual_by_id[residual_id]["provider_readiness"]
        matches = candidates[str(residual_id)]
        if not complete:
            pending_count += 1
            _require(
                readiness == "pending_cursor"
                and not residual_by_id[residual_id]["provider_route_ids"]
                and not residual_by_id[residual_id][
                    "provider_first_failures"
                ],
                "capped service evidence publishes a premature disposition",
            )
        elif matches:
            residual_joins = joins_by_residual.get(str(residual_id), [])
            route_ids = tuple(sorted(
                str(row["join_id"]) for row in residual_joins
            ))
            failures = tuple(sorted({
                _PROVIDER_FAILURE_BY_JOIN_STATUS[str(row["status"])]
                for row in residual_joins
                if row["status"] != "conditional_suffix"
            }))
            expected_readiness = (
                "source_ready" if any(
                    row["status"] == "conditional_suffix"
                    for row in residual_joins
                ) else "context_blocked"
            )
            _require(
                residual_joins and readiness == expected_readiness
                and tuple(residual_by_id[residual_id][
                    "provider_route_ids"
                ]) == route_ids
                and tuple(residual_by_id[residual_id][
                    "provider_first_failures"
                ]) == failures
                and (expected_readiness != "context_blocked" or failures),
                "provider disposition differs from executed service joins",
            )
        else:
            _require(
                readiness == "no_provider"
                and not residual_by_id[residual_id]["provider_route_ids"]
                and not residual_by_id[residual_id][
                    "provider_first_failures"
                ],
                     "zero-candidate residual is not marked no-provider")
    _require(
        complete or normalized_cursor is not None and pending_count > 0,
        "capped service evidence has no pending provider disposition",
    )
    derived_counts = {
        "candidate_set_count": len(candidates),
        "context_count": len(normalized_contexts),
        "causal_seam_count": len(normalized_causal_seams),
        "total_rows": len(descriptors),
        "processed_rows": processed,
        "success_rows": success_count,
        "pending_residual_count": pending_count,
        "join_result_count": len(join_results),
        "bucket_union_residual_service_incidence_count": sum(
            int(expected_census[row]["bucket_union_service_count"])
            for row in positive
        ),
        "full_coverage_residual_service_incidence_count": sum(
            int(expected_census[row]["full_coverage_service_count"])
            for row in positive
        ),
        "full_coverage_residual_choice_incidence_count": sum(
            int(expected_census[row]["full_coverage_choice_count"])
            for row in positive
        ),
        "partial_coverage_rejected_residual_service_incidence_count": sum(
            int(expected_census[row]["partial_coverage_rejected_count"])
            for row in positive
        ),
        "zero_witness_excluded_residual_count": sum(
            bool(expected_census[row]["zero_witness_excluded"])
            for row in positive
        ),
    }
    _require(
        dict(_mapping(supplied.get("counts"), "schedule counts"))
        == derived_counts,
        "schedule stated counts differ from literal segments and result runs",
    )
    digest_payload = {
        "schema": "plan24_independent_schedule_evidence_v1",
        "candidate_sets": normalized_candidates,
        "causal_seams": normalized_causal_seams,
        "manifest": {
            "total_rows": len(descriptors),
            "ordering_rule": _SCHEDULE_ORDERING_RULE,
            "ordering_digest": ordering_digest,
            "payload_digest": payload_digest,
        },
        "result_runs": runs, "join_results": join_results,
        "cursor": normalized_cursor,
        "complete": complete, "counts": derived_counts,
    }
    digest = stable_digest(digest_payload)
    _require(supplied.get("digest") == digest,
             "schedule evidence digest differs from its literal payload")
    return {
        **digest_payload, "digest": digest,
        "success_count": success_count,
    }


def _expected_decision(
    direct: Mapping[str, object], residual: Mapping[str, object],
    schedule: Mapping[str, object] | None,
) -> str:
    outcomes = tuple(direct["outcomes"])
    successes = tuple(
        row for row in outcomes if row["status"] == "conditional_suffix"
    )
    if successes:
        _require(schedule is None,
                 "service evidence exists despite a direct conditional suffix")
        return "A" if any(row["cooutput_count"] == 0 for row in successes) else "B"
    _require(schedule is not None,
             "failed direct evidence has no measured service phase")
    if schedule["complete"] and schedule["success_count"]:
        return "C"
    if schedule["cursor"] is not None:
        return "D"
    _require(schedule["complete"] and not schedule["success_count"],
             "negative decision precedes complete service replay")
    by_id = residual["by_id"]
    frontier_ids = tuple(residual["scientific_frontier_ids"])
    _require(frontier_ids, "negative decision has an empty frontier")
    frontier = tuple(by_id[row] for row in frontier_ids)
    if any(not row["missing_witness_ids"] for row in frontier):
        return "E"
    if any(row["provider_readiness"] in {"source_ready", "context_blocked"}
           for row in frontier):
        return "F"
    if not residual["strict_improvement_ids"]:
        return "G"
    if all(
        len(row["missing_witness_ids"]) == 1
        and row["provider_readiness"] == "no_provider"
        and not (row["mode"] == "atomic"
                 and row["atomic_interface_arity"] > 0)
        for row in frontier
    ):
        return "H"
    if any(
        len(row["missing_witness_ids"]) > 1
        or row["mode"] == "atomic" and row["atomic_interface_arity"] > 0
        for row in frontier
    ):
        return "I"
    raise Plan24ApolyCheckError("literal evidence matches no Plan-25 decision")


_PROTECTED_ANCHOR_COLUMNS = (874, 8_606, 18_414, 22_684, 24_852, 39_825, 60_780)
_PROTECTED_M_COLUMN = 61_933
_COMPARISON_VOCABULARY = frozenset({
    "commuting_same_typed_state",
    "same_tensor_different_owners_or_resources",
    "forced_R_then_X", "forced_X_then_R", "atomic_only",
    "same_boundary_distinct_presentation", "shared_input_conflict",
    "repeated_column_or_frontier_obstruction",
    "nonjoinable_with_exact_residual",
})


def _factor_sign_rows(
    source: TermWitness, target: TermWitness,
) -> tuple[int, int, int]:
    _require(full_witness_class_id(source) == full_witness_class_id(target),
             "diagnostic seam changes full witness class")
    signs = []
    for left, right in zip(source.factors, target.factors, strict=True):
        index = next(index for index, value in enumerate(left) if value)
        _require(next(index2 for index2, value in enumerate(right) if value)
                 == index, "diagnostic gauge changes factor support")
        sign = 1 if left[index] == right[index] else -1
        _require(tuple(sign * value for value in left) == right,
                 "diagnostic gauge is not a factor-sign redistribution")
        signs.append(sign)
    _require(signs[0] * signs[1] * signs[2] == 1,
             "diagnostic gauge changes tensor sign")
    return tuple(signs)  # type: ignore[return-value]


def _diagnostic_occurrence(raw: Mapping[str, object]) -> tuple[dict[str, object], TermWitness]:
    witness = _literal_witness(_mapping(raw.get("witness"), "arm witness"))
    owners = _label_rows(raw.get("owners"), "arm occurrence owners")
    provenance = _id_rows(
        raw.get("provenance_ids"), "arm occurrence provenance", unique=True,
    )
    payload = {
        "schema": "plan24_relative_occurrence_v1",
        "instance_ordinal": raw.get("instance_ordinal"),
        "witness": witness.to_data(),
        "witness_class_id": full_witness_class_id(witness),
        "owners": list(owners), "origin": raw.get("origin"),
        "operation_id": raw.get("operation_id"),
        "provenance_ids": list(provenance),
    }
    _require(
        type(payload["instance_ordinal"]) is int
        and int(payload["instance_ordinal"]) >= 0 and owners
        and type(payload["origin"]) is str and bool(payload["origin"])
        and (payload["operation_id"] is None
             or _valid_id(payload["operation_id"]))
        and raw.get("occurrence_id") == stable_digest(payload),
        "arm occurrence loses literal typing or owner identity",
    )
    return {**payload, "occurrence_id": raw["occurrence_id"]}, witness


def _normalize_arm_audit(value: object) -> dict[str, object]:
    raw = _mapping(value, "arm audit")
    prefix_admissibility_id = raw.get("prefix_admissibility_id")
    prefix_admissibility_status = raw.get("prefix_admissibility_status")
    prefix_admissibility_reason = raw.get("prefix_admissibility_reason")
    occurrences = []
    occurrence_witnesses = {}
    occurrence_rows = {}
    for row in _rows(raw.get("live_occurrences"), "arm live occurrences"):
        normalized, witness = _diagnostic_occurrence(row)
        occurrence_id = str(normalized["occurrence_id"])
        _require(occurrence_id not in occurrence_witnesses,
                 "arm audit repeats an occurrence")
        occurrence_witnesses[occurrence_id] = witness
        occurrence_rows[occurrence_id] = normalized
        occurrences.append(normalized)

    seam_rows = []
    seam_by_id = {}
    for seam in _rows(raw.get("seam_audits"), "arm seam audits"):
        source = _literal_witness(_mapping(
            seam.get("source_witness"), "seam source witness",
        ))
        target = _literal_witness(_mapping(
            seam.get("target_witness"), "seam target witness",
        ))
        owners = _label_rows(seam.get("source_owners"), "seam owners")
        exact = source == target
        signs = None if exact else _factor_sign_rows(source, target)
        stage = seam.get("stage")
        source_occurrence_id = seam.get("source_occurrence_id")
        payload = {
            "schema": "plan24_witness_seam_audit_v1",
            "stage": stage,
            "source_occurrence_id": source_occurrence_id,
            "target_operation_id": seam.get("target_operation_id"),
            "source_witness": source.to_data(),
            "target_witness": target.to_data(),
            "source_owners": list(owners),
            "match_kind": "exact" if exact else "directed_gauge",
            "factor_signs": None if signs is None else list(signs),
        }
        seam_id = stable_digest(payload)
        if stage == "source_to_entrance":
            incidence_ok = (
                _valid_id(source_occurrence_id)
                and source_occurrence_id not in occurrence_witnesses
                and payload["target_operation_id"]
                == raw.get("cut_operation_id")
            )
        elif stage == "entrance_to_expansion":
            incidence_ok = (
                source_occurrence_id is None
                and payload["target_operation_id"]
                == raw.get("expansion_operation_id")
            )
        elif stage == "expansion_to_live_prefix":
            incidence_ok = (
                source_occurrence_id in occurrence_witnesses
                and occurrence_witnesses[str(source_occurrence_id)] == target
                and occurrence_rows[str(source_occurrence_id)]["owners"]
                == list(owners)
                and payload["target_operation_id"]
                == raw.get("expansion_operation_id")
            )
        elif (
            stage == "prefix_to_repair_port"
            or type(stage) is str
            and stage.startswith("prefix_to_consumer:")
            and _valid_id(stage.removeprefix("prefix_to_consumer:"))
        ):
            incidence_ok = (
                source_occurrence_id in occurrence_witnesses
                and occurrence_witnesses[str(source_occurrence_id)] == source
                and occurrence_rows[str(source_occurrence_id)]["owners"]
                == list(owners)
            )
        else:
            incidence_ok = False
        _require(
            type(payload["stage"]) is str and bool(payload["stage"])
            and incidence_ok
            and _valid_id(payload["target_operation_id"]) and owners
            and seam.get("seam_id") == seam_id
            and seam_id not in seam_by_id,
            "arm seam changes gauge direction or occurrence incidence",
        )
        normalized = {**payload, "seam_id": seam_id}
        seam_rows.append(normalized)
        seam_by_id[seam_id] = normalized
    seam_rows.sort(key=lambda row: str(row["seam_id"]))

    companions = []
    for companion in _rows(raw.get("companion_audits"), "companion audits"):
        required = tuple(_literal_witness(row) for row in _rows(
            companion.get("required_terms"), "companion required terms",
        ))
        missing = tuple(_literal_witness(row) for row in _rows(
            companion.get("missing_terms"), "companion missing terms",
        ))
        matched = _id_rows(
            companion.get("matched_seam_ids"), "companion seam IDs",
            unique=True,
        )
        payload = {
            "schema": "plan24_companion_audit_v1",
            "consumer_row_id": companion.get("consumer_row_id"),
            "distinguished_required_class_id": companion.get(
                "distinguished_required_class_id"
            ),
            "required_terms": [row.to_data() for row in required],
            "matched_seam_ids": list(matched),
            "missing_terms": [row.to_data() for row in missing],
        }
        _require(
            _valid_id(payload["consumer_row_id"])
            and payload["distinguished_required_class_id"] in {
                full_witness_class_id(row) for row in required
            }
            and set(matched) <= set(seam_by_id)
            and all(
                seam_by_id[row]["stage"]
                == f"prefix_to_consumer:{payload['consumer_row_id']}"
                for row in matched
            )
            and len(matched) + len(missing) == len(required)
            and companion.get("present_count") == len(matched)
            and companion.get("missing_count") == len(missing)
            and companion.get("audit_id") == stable_digest(payload),
            "companion audit changes required multiplicity or incidence",
        )
        companions.append({
            **payload, "present_count": len(matched),
            "missing_count": len(missing),
            "audit_id": stable_digest(payload),
        })
    companions.sort(key=lambda row: str(row["consumer_row_id"]))

    def occurrence_ids(name: str) -> tuple[str, ...]:
        rows = _id_rows(raw.get(name), name, unique=True)
        _require(set(rows) <= set(occurrence_witnesses),
                 f"{name} references a non-live occurrence")
        return rows

    named = occurrence_ids("named_source_occurrence_ids")
    anchors = occurrence_ids("protected_anchor_occurrence_ids")
    protected_m = occurrence_ids("protected_m_occurrence_ids")
    cooutputs = occurrence_ids("cooutput_occurrence_ids")
    repair_seams = _id_rows(
        raw.get("repair_seam_ids"), "repair seam IDs", unique=True,
    )
    repair_missing = tuple(_literal_witness(row) for row in _rows(
        raw.get("repair_missing_terms"), "repair missing terms",
    ))
    _require(
        set(repair_seams) <= set(seam_by_id)
        and all(
            seam_by_id[row]["stage"] == "prefix_to_repair_port"
            for row in repair_seams
        )
        and named == tuple(sorted(
            occurrence_id for occurrence_id, row in occurrence_rows.items()
            if row["origin"] == "named_source"
        ))
        and {occurrence_witnesses[row].column for row in anchors}
        == set(_PROTECTED_ANCHOR_COLUMNS)
        and (
            prefix_admissibility_status == "admissible"
            and prefix_admissibility_reason == "ready"
            and len(protected_m) == 1
            and occurrence_witnesses[protected_m[0]].column
            == _PROTECTED_M_COLUMN
            or prefix_admissibility_status == "context_blocked"
            and prefix_admissibility_reason
            == "protected_m_consumed_by_entrance"
            and not protected_m
        ),
        "arm audit loses sealed anchor, protected m, or repair incidence",
    )
    column_counts = tuple(sorted(Counter(
        row.column for row in occurrence_witnesses.values()
    ).items()))
    supplied_columns = tuple(tuple(row) for row in raw.get(
        "column_multiplicities", (),
    ))
    tensor = _sparse_rows(
        raw.get("conditional_tensor_entries"), "arm conditional tensor",
    )
    _require(
        supplied_columns == column_counts
        and term_sum(tuple(occurrence_witnesses.values())) == tensor
        and raw.get("exact_729_replay") is True,
        "arm audit changes its column census or 729 tensor",
    )
    payload = {
        "schema": "plan24_arm_context_audit_v1",
        "arm_id": raw.get("arm_id"),
        "prefix_admissibility_id": prefix_admissibility_id,
        "prefix_admissibility_status": prefix_admissibility_status,
        "prefix_admissibility_reason": prefix_admissibility_reason,
        "cut_operation_id": raw.get("cut_operation_id"),
        "expansion_operation_id": raw.get("expansion_operation_id"),
        "formal_obligation_id": raw.get("formal_obligation_id"),
        "live_occurrences": occurrences, "seam_audits": seam_rows,
        "companion_audits": companions,
        "named_source_occurrence_ids": list(named),
        "protected_anchor_occurrence_ids": list(anchors),
        "protected_m_occurrence_ids": list(protected_m),
        "repair_seam_ids": list(repair_seams),
        "repair_missing_terms": [row.to_data() for row in repair_missing],
        "column_multiplicities": [list(row) for row in column_counts],
        "cooutput_occurrence_ids": list(cooutputs),
        "boundary_entries": [list(row) for row in _sparse_rows(
            raw.get("boundary_entries"), "arm boundary",
        )],
        "goal_pairs": [list(row) for row in _goal_rows(
            raw.get("goal_pairs"), "arm goals",
        )],
        "conditional_tensor_entries": [list(row) for row in tensor],
        "exact_729_replay": True,
    }
    _require(
        all(_valid_id(payload[name]) for name in (
            "arm_id", "cut_operation_id", "expansion_operation_id",
            "formal_obligation_id", "prefix_admissibility_id",
        ))
        and prefix_admissibility_status
        in {"admissible", "context_blocked"}
        and type(prefix_admissibility_reason) is str
        and bool(prefix_admissibility_reason)
        and len(companions) == 3
        and raw.get("audit_id") == stable_digest(payload),
        "arm audit identity or three-companion product is malformed",
    )
    return {**payload, "audit_id": stable_digest(payload)}


def _signed_witness_counter(
    positive: Sequence[TermWitness], negative: Sequence[TermWitness],
) -> tuple[tuple[str, int], ...]:
    counts = Counter(full_witness_class_id(row) for row in positive)
    counts.subtract(full_witness_class_id(row) for row in negative)
    return tuple(sorted((key, count) for key, count in counts.items() if count))


def _add_signed_counters(*values: Sequence[tuple[str, int]]) -> tuple[tuple[str, int], ...]:
    counts: Counter[str] = Counter()
    for rows in values:
        counts.update(dict(rows))
    return tuple(sorted((key, count) for key, count in counts.items() if count))


def _potential_edge_id(
    cut_ids: Sequence[str], counter: Sequence[tuple[str, int]],
) -> str:
    """Rebuild the independent potential-edge namespace.

    Star relations certify the same signed counters, but their relation IDs
    name inherited Plan-23 equations.  Plan 24 intentionally gives the
    independently reconstructed edge a distinct identity.
    """

    return stable_digest({
        "schema": "plan24_potential_edge_v1",
        "cut_ids": list(cut_ids),
        "signed_counter": [list(row) for row in counter],
        "tensor_entries": [],
        "executable": False,
    })


def _normalize_typed_state(value: object) -> dict[str, object]:
    raw = _mapping(value, "diagnostic typed state")
    live = []
    witnesses = []
    for row in _rows(raw.get("live_occurrences"), "typed live occurrences"):
        witness = _literal_witness({
            key: row[key] for key in (
                "column", "entries", "factors", "spatial_class",
                "profile", "flexible", "term_sha256",
            )
        })
        owners = _label_rows(row.get("owners"), "typed occurrence owners")
        normalized = {**witness.to_data(), "owners": list(owners)}
        live.append(normalized)
        witnesses.append(witness)
    live.sort(key=lambda row: stable_digest(row))
    remaining = _id_rows(
        raw.get("remaining_resource_ids"), "typed remaining resources",
        unique=True,
    )
    used = _id_rows(raw.get("used_resource_ids"), "typed used resources",
                    unique=True)
    _require(set(remaining).isdisjoint(used),
             "typed state overlaps used and remaining resources")
    semantic = {
        "schema": "plan24_owner_resource_boundary_state_v1",
        "arm_id": raw.get("arm_id"),
        "formal_obligation_id": raw.get("formal_obligation_id"),
        "live_occurrences": live,
        "remaining_resource_ids": list(remaining),
        "used_resource_ids": list(used),
        "chart_resource": raw.get("chart_resource"),
        "boundary_entries": [list(row) for row in _sparse_rows(
            raw.get("boundary_entries"), "typed boundary",
        )],
        "goal_pairs": [list(row) for row in _goal_rows(
            raw.get("goal_pairs"), "typed goals",
        )],
        "tensor_entries": [list(row) for row in _sparse_rows(
            raw.get("tensor_entries"), "typed tensor",
        )],
    }
    _require(
        _valid_id(semantic["arm_id"])
        and _valid_id(semantic["formal_obligation_id"])
        and term_sum(tuple(witnesses)) == tuple(
            tuple(row) for row in semantic["tensor_entries"]
        ),
        "typed state tensor or identity is malformed",
    )
    presentations = list(_rows(
        raw.get("literal_occurrence_presentations"),
        "literal occurrence presentations",
    ))
    path_ids = _id_sequence(raw.get("path_ids"), "typed path IDs")
    step_kinds = _string_sequence(raw.get("step_kinds"), "typed step kinds")
    step_roles = _string_sequence(raw.get("step_roles"), "typed step roles")
    _require(len(path_ids) == len(step_kinds) == len(step_roles)
             and len(presentations) == len(live),
             "typed presentation loses a step or occurrence")
    semantic_id = stable_digest(semantic)
    presentation_payload = {
        "schema": "plan24_presentation_enriched_state_v1",
        "semantic_state_id": semantic_id,
        "literal_occurrence_presentations": [dict(row) for row in presentations],
        "path_ids": list(path_ids), "step_kinds": list(step_kinds),
        "step_roles": list(step_roles),
    }
    tensor_id = stable_digest({
        "schema": "plan24_typed_state_tensor_image_v1",
        "entries": semantic["tensor_entries"],
    })
    normalized = {
        **semantic,
        "literal_occurrence_presentations": [dict(row) for row in presentations],
        "path_ids": list(path_ids), "step_kinds": list(step_kinds),
        "step_roles": list(step_roles), "tensor_image_id": tensor_id,
        "semantic_state_id": semantic_id,
        "presentation_state_id": stable_digest(presentation_payload),
    }
    _require(dict(raw) == normalized,
             "typed state IDs or literal payload do not replay")
    return normalized


def _normalize_diagnostics(
    value: object, direct: Mapping[str, object],
) -> dict[str, object]:
    supplied = _mapping(value, "diagnostic evidence")
    _require(
        supplied.get("schema") == "plan24_independent_diagnostic_evidence_v1",
        "diagnostic evidence has the wrong schema",
    )
    arms = [_normalize_arm_audit(row) for row in _rows(
        supplied.get("arm_audits"), "diagnostic arm audits",
    )]
    arms.sort(key=lambda row: str(row["arm_id"]))
    arm_ids = tuple(str(row["arm_id"]) for row in arms)
    prefix_by_arm: dict[str, tuple[object, object, object]] = {}
    for outcome in direct["outcomes"]:
        arm_id = str(outcome["arm_id"])
        prefix = (
            outcome["prefix_admissibility_id"],
            outcome["prefix_admissibility_status"],
            outcome["prefix_admissibility_reason"],
        )
        previous = prefix_by_arm.setdefault(arm_id, prefix)
        _require(previous == prefix,
                 "one diagnostic arm has inconsistent direct prefix facts")
    source_shelves = []
    for arm in arms:
        occurrence_by_id = {
            str(row["occurrence_id"]): row
            for row in arm["live_occurrences"]
        }
        shelf = Counter((
            str(occurrence_by_id[occurrence_id]["witness"]["term_sha256"]),
            tuple(occurrence_by_id[occurrence_id]["owners"]),
        ) for occurrence_id in arm["named_source_occurrence_ids"])
        external_source_ids = []
        for seam in arm["seam_audits"]:
            if seam["stage"] != "source_to_entrance":
                continue
            external_source_ids.append(str(seam["source_occurrence_id"]))
            shelf.update({(
                str(seam["source_witness"]["term_sha256"]),
                tuple(seam["source_owners"]),
            ): 1})
        _require(
            len(external_source_ids) == len(set(external_source_ids))
            and shelf,
            "diagnostic source shelf repeats an entrance occurrence",
        )
        source_shelves.append(shelf)
    _require(len(arms) == 7 and len(set(arm_ids)) == 7
             and set(arm_ids) == set(prefix_by_arm)
             and all(
                 (
                     row["prefix_admissibility_id"],
                     row["prefix_admissibility_status"],
                     row["prefix_admissibility_reason"],
                 ) == prefix_by_arm[str(row["arm_id"])]
                 for row in arms
             )
             and all(shelf == source_shelves[0]
                     for shelf in source_shelves[1:])
             and sum(len(row["companion_audits"]) for row in arms) == 21,
             "diagnostic arm domain is not 7 arms by 3 companions")
    cooutput_histogram = dict(sorted(Counter(
        len(row["cooutput_occurrence_ids"]) for row in arms
    ).items()))
    _require(cooutput_histogram == {0: 1, 1: 6},
             "diagnostic arms change the clean/decorated 1+6 split")

    stars = []
    star_by_cuts = {}
    star_by_relation = {}
    for raw in _rows(supplied.get("star_equalities"), "star equalities"):
        cuts = _id_rows(raw.get("cut_ids"), "star cut IDs", unique=True)
        left = _canonical_multiset(_literal_witness(row) for row in _rows(
            raw.get("left_terms"), "star left terms",
        ))
        right = _canonical_multiset(_literal_witness(row) for row in _rows(
            raw.get("right_terms"), "star right terms",
        ))
        payload = {
            "schema": "plan24_star_equality_audit_v1",
            "relation_id": raw.get("relation_id"), "cut_ids": list(cuts),
            "left_terms": [row.to_data() for row in left],
            "right_terms": [row.to_data() for row in right],
            "algebraic_classification": raw.get("algebraic_classification"),
            "exact_729_replay": True, "executable": False,
            "role": "comparison_only",
        }
        audit_id = stable_digest(payload)
        _require(
            len(cuts) == 2 and set(cuts) <= set(arm_ids)
            and term_sum(left) == term_sum(right)
            and _valid_id(payload["relation_id"])
            and type(payload["algebraic_classification"]) is str
            and raw.get("exact_729_replay") is True
            and raw.get("executable") is False
            and raw.get("role") == "comparison_only"
            and raw.get("audit_id") == audit_id,
            "star comparison loses its literal zero equality or role",
        )
        normalized = {**payload, "audit_id": audit_id}
        key = tuple(cuts)
        _require(key not in star_by_cuts,
                 "star comparison repeats an arm pair")
        counter = _signed_witness_counter(left, right)
        star_by_cuts[key] = (
            str(payload["relation_id"]),
            _potential_edge_id(key, counter),
            counter,
        )
        star_by_relation[str(payload["relation_id"])] = key
        stars.append(normalized)
    stars.sort(key=lambda row: tuple(row["cut_ids"]))
    _require(
        set(star_by_cuts) == set(combinations(arm_ids, 2)),
        "star comparisons are not all 21 unordered arm pairs",
    )

    cocycles = []
    seen_triples = set()
    for raw in _rows(supplied.get("cocycles"), "diagnostic cocycles"):
        cuts = _id_rows(raw.get("cut_ids"), "cocycle cut IDs", unique=True)
        edges = _id_sequence(raw.get("edge_ids"), "cocycle edge IDs")
        _require(len(edges) == len(set(edges)),
                 "cocycle repeats a potential edge")
        _require(len(cuts) == 3 and tuple(cuts) not in seen_triples,
                 "cocycle repeats or loses one triangle")
        seen_triples.add(tuple(cuts))
        left, middle, right = cuts
        ij = star_by_cuts[(left, middle)]
        jk = star_by_cuts[(middle, right)]
        ik = star_by_cuts[(left, right)]
        expected_composed = _add_signed_counters(ij[2], jk[2])
        composed = tuple(tuple(row) for row in raw.get("composed_counter", ()))
        direct_counter = tuple(tuple(row) for row in raw.get(
            "direct_counter", (),
        ))
        difference = _sparse_rows(
            raw.get("tensor_difference_entries"), "cocycle difference",
        )
        payload = {
            "schema": "plan24_potential_cocycle_identity_v1",
            "cut_ids": list(cuts), "edge_ids": list(edges),
            "composed_counter": [list(row) for row in composed],
            "direct_counter": [list(row) for row in direct_counter],
            "tensor_difference_entries": [list(row) for row in difference],
            "exact_729_replay": True, "executable": False,
            "role": "comparison_only",
        }
        _require(
            tuple(edges) == (ij[1], jk[1], ik[1])
            and composed == expected_composed == direct_counter == ik[2]
            and not difference and raw.get("exact_729_replay") is True
            and raw.get("executable") is False
            and raw.get("role") == "comparison_only"
            and raw.get("cocycle_id") == stable_digest(payload),
            "cocycle does not follow from the 21 literal star counters",
        )
        cocycles.append({**payload, "cocycle_id": stable_digest(payload)})
    cocycles.sort(key=lambda row: tuple(row["cut_ids"]))
    _require(seen_triples == set(combinations(arm_ids, 3)),
             "diagnostic cocycles are not all 35 arm triangles")

    states = [_normalize_typed_state(row) for row in _rows(
        supplied.get("typed_states"), "diagnostic typed states",
    )]
    states.sort(key=lambda row: str(row["presentation_state_id"]))
    state_by_presentation = {
        str(row["presentation_state_id"]): row for row in states
    }
    _require(len(state_by_presentation) == len(states),
             "diagnostic typed state registry repeats a presentation")

    metadata = {}
    normalized_metadata = []
    for raw in _rows(supplied.get("pair_metadata"), "pair metadata"):
        pair_id = raw.get("pair_id")
        forced = raw.get("forced_order")
        shared = _id_rows(
            raw.get("shared_input_class_ids"), "shared input classes",
            unique=True,
        )
        collisions = tuple(raw.get("collision_columns", ()))
        _require(
            _valid_id(pair_id) and pair_id not in metadata
            and forced in {None, "R_then_X", "X_then_R"}
            and collisions == tuple(sorted(set(collisions)))
            and all(type(row) is int for row in collisions),
            "comparison pair metadata is malformed",
        )
        row = {
            "pair_id": pair_id, "forced_order": forced,
            "shared_input_class_ids": list(shared),
            "collision_columns": list(collisions),
        }
        metadata[str(pair_id)] = row
        normalized_metadata.append(row)
    normalized_metadata.sort(key=lambda row: str(row["pair_id"]))

    state_bindings = {}
    normalized_bindings = []
    for raw in _rows(
        supplied.get("observation_states"), "observation state bindings",
    ):
        observation_id = raw.get("observation_id")
        before_id = raw.get("before_presentation_state_id")
        endpoint_id = raw.get("endpoint_presentation_state_id")
        _require(
            _valid_id(observation_id) and observation_id not in state_bindings
            and before_id in state_by_presentation
            and endpoint_id in state_by_presentation,
            "observation state binding is missing a literal typed state",
        )
        row = {
            "observation_id": observation_id,
            "before_presentation_state_id": before_id,
            "endpoint_presentation_state_id": endpoint_id,
        }
        state_bindings[str(observation_id)] = row
        normalized_bindings.append(row)
    normalized_bindings.sort(key=lambda row: str(row["observation_id"]))

    pair_variants = direct["pair_variants"]
    _require(isinstance(pair_variants, Mapping),
             "diagnostic comparisons lost direct atomic variants")
    direct_outcome_by_key = {
        (str(row["pair_id"]), str(row["arm_id"]), str(row["mode"]),
         row["atomic_variant_id"]): row
        for row in direct["outcomes"]
    }
    cells = []
    observation_by_id = {}
    cell_keys = set()
    classification_histogram: Counter[str] = Counter()
    mode_histogram: Counter[str] = Counter()
    for raw in _rows(supplied.get("comparison_cells"), "comparison cells"):
        pair_id = raw.get("pair_id")
        arm_id = raw.get("arm_id")
        _require(pair_id in pair_variants and pair_id in metadata
                 and arm_id in arm_ids and (pair_id, arm_id) not in cell_keys,
                 "comparison cell is outside the 12x7 domain")
        cell_keys.add((str(pair_id), str(arm_id)))
        observations = []
        modes: Counter[str] = Counter()
        for observation in _rows(raw.get("observations"), "parse observations"):
            mode = observation.get("mode")
            variant = observation.get("atomic_variant_id")
            status = observation.get("status")
            observation_id = observation.get("observation_id")
            binding = state_bindings.get(str(observation_id))
            _require(
                binding is not None and mode in {
                    "R_then_X", "X_then_R", "atomic",
                } and status in {
                    "conditional_suffix", "blocked", "context_obstruction",
                } and (variant in pair_variants[str(pair_id)]
                       if mode == "atomic" else variant is None),
                "parse observation changes its mode, variant, or state",
            )
            before = state_by_presentation[
                str(binding["before_presentation_state_id"])
            ]
            endpoint = state_by_presentation[
                str(binding["endpoint_presentation_state_id"])
            ]
            paths = _id_sequence(
                observation.get("parse_path_ids"), "parse path IDs",
            )
            missing = _id_rows(
                observation.get("missing_witness_ids"),
                "parse missing witnesses", unique=False,
            )
            collisions = tuple(observation.get("collision_columns", ()))
            reason = observation.get("failure_reason")
            payload = {
                "schema": "plan24_parse_observation_v1",
                "pair_id": pair_id, "arm_id": arm_id, "mode": mode,
                "atomic_variant_id": variant, "status": status,
                "before_semantic_state_id": before["semantic_state_id"],
                "before_presentation_state_id": before[
                    "presentation_state_id"
                ],
                "endpoint_semantic_state_id": endpoint["semantic_state_id"],
                "endpoint_presentation_state_id": endpoint[
                    "presentation_state_id"
                ],
                "parse_path_ids": list(paths),
                "missing_witness_ids": list(missing),
                "collision_columns": list(collisions),
                "failure_reason": reason, "exact_729_replay": True,
            }
            _require(
                collisions == tuple(sorted(set(collisions)))
                and before["tensor_entries"] == endpoint["tensor_entries"]
                and observation.get("exact_729_replay") is True
                and (status == "conditional_suffix" and reason is None
                     and not missing or status != "conditional_suffix"
                     and type(reason) is str and bool(reason))
                and observation_id == stable_digest(payload),
                "parse observation fails exact tensor replay or status logic",
            )
            normalized = {**payload, "observation_id": observation_id}
            direct_outcome = direct_outcome_by_key.get((
                str(pair_id), str(arm_id), str(mode), variant,
            ))
            _require(
                direct_outcome is not None
                and direct_outcome["status"] == status
                and direct_outcome["missing_witness_ids"] == list(missing)
                and direct_outcome["replay"]["collision_columns"]
                == list(collisions),
                "diagnostic observation disagrees with direct replay",
            )
            _require(observation_id not in observation_by_id,
                     "parse observation is shared across comparison cells")
            observation_by_id[str(observation_id)] = (
                normalized, before, endpoint,
            )
            observations.append(normalized)
            modes[str(mode)] += 1
            mode_histogram[str(mode)] += 1
        observations.sort(key=lambda row: (
            str(row["mode"]), "" if row["atomic_variant_id"] is None
            else str(row["atomic_variant_id"]), str(row["observation_id"]),
        ))
        _require(
            modes["R_then_X"] == modes["X_then_R"] == 1
            and modes["atomic"] == len(pair_variants[str(pair_id)]),
            "comparison cell loses an ordered mode or atomic variant",
        )
        successful = [row for row in observations
                      if row["status"] == "conditional_suffix"]
        labels = set()
        ordered_success = {row["mode"]: row for row in successful
                           if row["mode"] != "atomic"}
        if {"R_then_X", "X_then_R"} <= set(ordered_success):
            left = observation_by_id[
                str(ordered_success["R_then_X"]["observation_id"])
            ][2]
            right = observation_by_id[
                str(ordered_success["X_then_R"]["observation_id"])
            ][2]
            if left["semantic_state_id"] == right["semantic_state_id"]:
                labels.add("commuting_same_typed_state")
        for left_raw, right_raw in combinations(successful, 2):
            left = observation_by_id[str(left_raw["observation_id"])][2]
            right = observation_by_id[str(right_raw["observation_id"])][2]
            if (left["semantic_state_id"] == right["semantic_state_id"]
                    and left["presentation_state_id"]
                    != right["presentation_state_id"]):
                labels.add("same_boundary_distinct_presentation")
            elif (left["tensor_image_id"] == right["tensor_image_id"]
                  and [dict(row, owners=None) for row in left["live_occurrences"]]
                  == [dict(row, owners=None) for row in right["live_occurrences"]]
                  and (left["live_occurrences"], left["remaining_resource_ids"],
                       left["used_resource_ids"], left["chart_resource"])
                  != (right["live_occurrences"], right["remaining_resource_ids"],
                      right["used_resource_ids"], right["chart_resource"])):
                labels.add("same_tensor_different_owners_or_resources")
        if any(row["mode"] == "atomic" for row in successful) \
                and not any(row["mode"] != "atomic" for row in successful):
            labels.add("atomic_only")
        pair_meta = metadata[str(pair_id)]
        if pair_meta["forced_order"] is not None:
            labels.add(f"forced_{pair_meta['forced_order']}")
        if pair_meta["shared_input_class_ids"]:
            labels.add("shared_input_conflict")
        if pair_meta["collision_columns"] or any(
            row["collision_columns"] or row["failure_reason"] is not None
            and any(marker in str(row["failure_reason"]) for marker in (
                "repeated_support_column", "positive_expansion_frontier",
                "repeated_column", "frontier",
            )) for row in observations
        ):
            labels.add("repeated_column_or_frontier_obstruction")
        if any(row["status"] != "conditional_suffix"
               and row["missing_witness_ids"] for row in observations):
            labels.add("nonjoinable_with_exact_residual")
        classifications = tuple(sorted(labels))
        _require(set(classifications) <= _COMPARISON_VOCABULARY
                 and list(classifications) == raw.get("classifications"),
                 "comparison classifications are not derived from typed states")
        observation_ids = tuple(sorted(
            str(row["observation_id"]) for row in observations
        ))
        successful_ids = tuple(sorted(
            str(row["observation_id"]) for row in successful
        ))
        cell_payload = {
            "schema": "plan24_pair_arm_comparison_v1",
            "pair_id": pair_id, "arm_id": arm_id,
            "observation_ids": list(observation_ids),
            "classifications": list(classifications),
            "successful_observation_ids": list(successful_ids),
            "exact_729_replay": True,
        }
        _require(
            raw.get("observation_ids") == list(observation_ids)
            and raw.get("successful_observation_ids") == list(successful_ids)
            and raw.get("exact_729_replay") is True
            and raw.get("cell_id") == stable_digest(cell_payload),
            "comparison cell count or identity differs from observations",
        )
        cells.append({
            **cell_payload, "cell_id": stable_digest(cell_payload),
            "observations": observations,
        })
        classification_histogram.update(classifications)
    cells.sort(key=lambda row: (str(row["pair_id"]), str(row["arm_id"])))
    _require(
        len(cells) == 84 and len({pair for pair, _arm in cell_keys}) == 12
        and {arm for _pair, arm in cell_keys} == set(arm_ids)
        and set(metadata) == {pair for pair, _arm in cell_keys}
        and set(state_bindings) == set(observation_by_id),
        "comparison chart is not the complete 12-pair by 7-arm product",
    )

    expected_ambiguities = []
    for cell in cells:
        successes = [row for row in cell["observations"]
                     if row["status"] == "conditional_suffix"]
        for left, right in combinations(successes, 2):
            left_before = observation_by_id[str(left["observation_id"])][1]
            right_before = observation_by_id[str(right["observation_id"])][1]
            left_end = observation_by_id[str(left["observation_id"])][2]
            right_end = observation_by_id[str(right["observation_id"])][2]
            if (left_before["semantic_state_id"]
                    != right_before["semantic_state_id"]
                    or left_end["semantic_state_id"]
                    != right_end["semantic_state_id"]
                    or left_end["presentation_state_id"]
                    == right_end["presentation_state_id"]):
                continue
            first, second = sorted((left, right),
                                   key=lambda row: str(row["observation_id"]))
            payload = {
                "schema": "plan24_zero_difference_ambiguity_v1",
                "pair_id": cell["pair_id"], "arm_id": cell["arm_id"],
                "left_observation_id": first["observation_id"],
                "right_observation_id": second["observation_id"],
                "common_before_semantic_state_id": left_before[
                    "semantic_state_id"
                ],
                "common_endpoint_semantic_state_id": left_end[
                    "semantic_state_id"
                ],
                "left_presentation_state_id": observation_by_id[
                    str(first["observation_id"])
                ][2]["presentation_state_id"],
                "right_presentation_state_id": observation_by_id[
                    str(second["observation_id"])
                ][2]["presentation_state_id"],
                "left_path_ids": first["parse_path_ids"],
                "right_path_ids": second["parse_path_ids"],
                "zero_difference_entries": [], "exact_729_replay": True,
                "executable": False, "fed_back_into_grammar": False,
            }
            expected_ambiguities.append({
                **payload, "relation_id": stable_digest(payload),
            })
    expected_ambiguities.sort(key=lambda row: str(row["relation_id"]))
    supplied_ambiguities = [dict(row) for row in _rows(
        supplied.get("ambiguities"), "diagnostic ambiguities",
    )]
    supplied_ambiguities.sort(key=lambda row: str(row.get("relation_id")))
    _require(supplied_ambiguities == expected_ambiguities,
             "ambiguity ledger is not the exact no-feedback zero difference")

    derived_counts = {
        "arm_audit_count": len(arms), "companion_audit_count": 21,
        "star_equality_count": len(stars),
        "cocycle_identity_count": len(cocycles),
        "comparison_cell_count": len(cells),
        "parse_observation_count": len(observation_by_id),
        "ambiguity_relation_count": len(expected_ambiguities),
        "visible_cooutput_count_histogram": {
            str(key): value for key, value in cooutput_histogram.items()
        },
        "parse_mode_histogram": dict(sorted(mode_histogram.items())),
        "classification_histogram": dict(sorted(
            classification_histogram.items()
        )),
    }
    _require(dict(_mapping(supplied.get("counts"), "diagnostic counts"))
             == derived_counts,
             "diagnostic counts are not derived from literal rows")
    payload = {
        "schema": "plan24_independent_diagnostic_evidence_v1",
        "arm_audits": arms, "star_equalities": stars,
        "cocycles": cocycles, "typed_states": states,
        "pair_metadata": normalized_metadata,
        "observation_states": normalized_bindings,
        "comparison_cells": cells, "ambiguities": expected_ambiguities,
        "counts": derived_counts,
    }
    digest = stable_digest(payload)
    _require(supplied.get("digest") == digest,
             "diagnostic digest differs from replayed literal rows")
    return {**payload, "digest": digest}


def validate_independent_evidence(
    value: Mapping[str, object], *, handoff: RawHandoff,
    algebra: IndependentDirectAlgebra, services: ServiceQuotient,
) -> dict[str, object]:
    """Validate the neutral JSON evidence without importing any producer."""

    supplied = value.get("independent_evidence", value)
    evidence = _mapping(supplied, "independent evidence")
    _require(evidence.get("schema") == "plan24_independent_evidence_v1",
             "independent evidence has the wrong schema")
    raw_handoff = _normalize_raw_handoff_evidence(
        evidence.get("raw_handoff"), handoff,
    )
    raw_handoff_public = {
        key: value for key, value in raw_handoff.items()
        if key not in {
            "source_by_id", "cut_by_operation", "operation_by_cut",
            "entrance_by_cut", "prefix_admissibility_by_arm",
            "prefix_admissibility_by_id",
        }
    }
    _require(
        dict(_mapping(
            evidence.get("raw_direct_algebra"), "raw direct algebra summary",
        )) == algebra.summary()
        and dict(_mapping(
            evidence.get("raw_service_quotient"), "raw service summary",
        )) == compact_service_summary(services),
        "producer raw/live summary differs from neutral reconstruction",
    )
    inverse = _normalize_inverse_controls(
        evidence.get("inverse_controls"), handoff, raw_handoff,
    )
    inherited = _normalize_inherited_contracts(
        evidence.get("inherited_contract_rows"), handoff, inverse, raw_handoff,
    )
    direct = _normalize_direct_evidence(
        evidence.get("direct"), algebra, handoff, raw_handoff,
    )
    diagnostics = _normalize_diagnostics(
        evidence.get("diagnostics"), direct,
    )
    residual = _normalize_residual_evidence(
        evidence.get("residual"), direct,
    )
    schedule = _normalize_schedule_evidence(
        evidence.get("schedule"), residual, direct, services, handoff,
        raw_handoff, inverse,
    )
    expected_decision = _expected_decision(direct, residual, schedule)
    decision = _mapping(evidence.get("decision"), "decision evidence")
    _require(
        decision.get("code") == expected_decision
        and decision.get("digest") == stable_digest({
            "schema": "plan24_independent_decision_evidence_v1",
            "code": decision.get("code"),
            "direct_digest": direct["digest"],
            "residual_digest": residual["digest"],
            "schedule_digest": None if schedule is None else schedule["digest"],
        }),
        "reported decision differs from literal direct/residual/schedule evidence",
    )
    payload = {
        "schema": "plan24_independent_evidence_v1",
        "raw_handoff": raw_handoff_public,
        "raw_direct_algebra": algebra.summary(),
        "raw_service_quotient": compact_service_summary(services),
        "inverse_control_digest": inverse["digest"],
        "inherited_contract_digest": inherited["digest"],
        "diagnostic_digest": diagnostics["digest"],
        "direct_digest": direct["digest"],
        "residual_digest": residual["digest"],
        "schedule_digest": None if schedule is None else schedule["digest"],
        "decision": dict(decision),
    }
    evidence_sha256 = stable_digest(payload)
    _require(evidence.get("evidence_sha256") == evidence_sha256,
             "independent evidence digest differs from checked sections")
    return {
        "inverse_controls": inverse, "inherited_contract_rows": inherited,
        "diagnostics": diagnostics, "direct": direct,
        "residual": residual, "schedule": schedule,
        "decision": expected_decision, "evidence_sha256": evidence_sha256,
    }


def compact_checked_evidence(
    value: Mapping[str, object],
) -> dict[str, object]:
    """Publish checked contracts and bounded steering facts.

    The steering projection is rebuilt only from normalized literal rows.  It
    deliberately does not repeat the producer's outer measurements or
    recommendation payload, whose identifiers are not part of the independent
    evidence contract.
    """

    checked = _mapping(value, "checked independent evidence")
    result: dict[str, object] = {
        "schema": "plan24_compact_checked_evidence_v1",
    }
    for name in (
        "inverse_controls", "inherited_contract_rows", "diagnostics",
        "direct", "residual",
    ):
        section = _mapping(checked.get(name), f"checked {name}")
        counts = dict(_mapping(section.get("counts"), f"checked {name} counts"))
        digest = section.get("digest")
        _require(_valid_id(digest), f"checked {name} has no section digest")
        result[name] = {"counts": counts, "digest": digest}
    schedule = checked.get("schedule")
    if schedule is None:
        result["schedule"] = None
    else:
        section = _mapping(schedule, "checked schedule")
        counts = dict(_mapping(
            section.get("counts"), "checked schedule counts",
        ))
        digest = section.get("digest")
        _require(_valid_id(digest), "checked schedule has no section digest")
        result["schedule"] = {"counts": counts, "digest": digest}

    direct = _mapping(checked.get("direct"), "checked direct evidence")
    residual = _mapping(checked.get("residual"), "checked residual evidence")
    direct_success_ids = sorted(
        str(row["outcome_id"])
        for row in _rows(direct.get("outcomes"), "checked direct outcomes")
        if row.get("status") == "conditional_suffix"
    )
    frontier_ids = _id_rows(
        residual.get("scientific_frontier_ids"),
        "checked scientific frontier IDs", unique=True,
    )
    residual_by_id = {
        str(row["residual_id"]): row
        for row in _rows(residual.get("rows"), "checked residual rows")
    }
    _require(
        set(frontier_ids) <= set(residual_by_id),
        "checked scientific frontier references an absent residual",
    )
    zero_witness_ids = sorted(
        residual_id for residual_id in frontier_ids
        if not residual_by_id[residual_id]["missing_witness_ids"]
    )
    service_success_ids: list[str] = []
    if schedule is not None:
        schedule_rows = _mapping(schedule, "checked schedule")
        service_success_ids = sorted(
            str(row["join_id"])
            for row in _rows(
                schedule_rows.get("join_results"),
                "checked service join results",
            )
            if row.get("status") == "conditional_suffix"
        )
    decision = checked.get("decision")
    _require(decision in tuple("ABCDEFGHI"),
             "checked steering decision is outside A--I")
    result["steering"] = {
        "schema": "plan24_compact_checked_steering_v1",
        "decision": decision,
        "direct_success_outcome_ids": direct_success_ids,
        "service_success_join_ids": service_success_ids,
        "scientific_frontier_count": len(frontier_ids),
        "scientific_frontier_digest": stable_digest(list(frontier_ids)),
        "zero_witness_frontier_ids": zero_witness_ids,
    }
    return result


def collect_live_raw_service_families(
    foundation: object | None = None,
) -> dict[str, tuple[object, ...]]:
    """Load the six raw inherited shelves without a Plan-23 quotient."""

    if foundation is None:
        from u3_plan22_context import compile_context_foundation
        foundation = compile_context_foundation()
    from u3_plan20_ports import compile_port_foundation
    from u3_plan21_boundary import compile_boundary_atlas
    from u3_plan21_context import compile_protected_owner_ledger
    from u3_plan21_grammar import compile_named_bindings, compile_zero_closures
    from u3_plan21_search import run_constructor_chart

    port = compile_port_foundation()
    zero = compile_zero_closures()
    boundary = compile_boundary_atlas()
    chart = run_constructor_chart(
        boundary, zero, compile_named_bindings(),
        compile_protected_owner_ledger(),
    )
    attempts = {str(row.abstract_item_id): row
                for row in chart.coordinate_attempts}
    differences = tuple(row.normal_form for row in boundary.comparisons)
    descendants = tuple(
        row.normal_form for row in chart.abstract_items
        if attempts[str(row.item_id)].reason != "known_external_equality_alias"
    )
    _require(len(differences) == 595 and len(descendants) == 681,
             "raw Plan-21 service shelves lost their 595/681 census")
    return {
        "z1_z2": tuple(foundation.operation_by_id.values()),
        "plan20_relation": tuple(port.relations),
        "plan19_active_macro": tuple(port.active_macros),
        "plan18_terminal_shelf": tuple(port.terminal_shelf),
        "plan21_same_boundary_difference": differences,
        "plan21_closed_normal_form": descendants,
    }


@lru_cache(maxsize=1)
def reconstruct_live_service_quotient() -> ServiceQuotient:
    return reconstruct_service_quotient(
        collect_live_raw_service_families(), require_plan24_domain=True,
    )


@lru_cache(maxsize=1)
def _reconstruct_live_handoff_algebra(
) -> tuple[RawHandoff, IndependentDirectAlgebra]:
    """Rebuild the bounded handoff/algebra once from live raw objects."""

    from u3_plan22_context import compile_context_foundation

    foundation = compile_context_foundation()
    interface = foundation.interface_atlas
    expansion = foundation.operation_by_id[
        foundation.direct_a_expansion_operation_id
    ]
    repair = foundation.operation_by_id[foundation.repair_operation_id]
    source_terms = tuple(foundation.source_state.view.terms)
    handoff = reconstruct_raw_handoff(
        source_terms=source_terms,
        signed_k4_context=interface.signed_k4_context,
        z2_operations=tuple(foundation.operation_by_id.values()),
        direct_expansion=expansion,
        r1_consumers=tuple(interface.r1_consumers),
        charts=tuple(foundation.one_hole_x_items),
        exposed_a_plus=interface.witness_for("A_plus"),
        source_future_id=str(foundation.source_state.view.source_future_id),
        source_boundary_entries=tuple(
            foundation.source_state.view.boundary_entries
        ),
        source_goal_pairs=tuple(foundation.source_state.view.goal_pairs),
        repair_operation=repair,
        require_plan24_domain=True,
    )
    algebra = reconstruct_direct_algebra(
        handoff=handoff, r1_consumers=tuple(interface.r1_consumers),
        charts=tuple(foundation.one_hole_x_items), direct_expansion=expansion,
    )
    return handoff, algebra


def reconstruct_live_handoff() -> RawHandoff:
    return _reconstruct_live_handoff_algebra()[0]


def reconstruct_live_direct_algebra() -> IndependentDirectAlgebra:
    return _reconstruct_live_handoff_algebra()[1]


def apoly_report(
    producer: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Run the neutral live reconstruction and optionally check evidence."""

    handoff, algebra = _reconstruct_live_handoff_algebra()
    services = reconstruct_live_service_quotient()
    checked = (
        None if producer is None else validate_independent_evidence(
            producer, handoff=handoff, algebra=algebra, services=services,
        )
    )
    report = {
        "kind": "plan24_apoly_independent_report",
        "status": "passed",
        "raw_handoff": handoff.summary(),
        "raw_direct_algebra": algebra.summary(),
        "raw_service_quotient": compact_service_summary(services),
        "producer_evidence_checked": checked is not None,
        "producer_evidence_sha256": (
            None if checked is None else checked["evidence_sha256"]
        ),
        "checked_evidence_sections": (
            None if checked is None else compact_checked_evidence(checked)
        ),
        "decision": None if checked is None else checked["decision"],
        "neighbor_repository_writes": False,
        "environment_install_or_upgrade_performed": False,
    }
    report["acceptance_sha256"] = stable_digest(report)
    return report


__all__ = [
    "AtomicExternalCounter", "EntranceRow", "GaugeRepresentative",
    "IndependentAtomicPair", "IndependentDirectAlgebra",
    "IndependentOperation", "IndependentServiceClass",
    "Plan24ApolyCheckError", "RawHandoff", "RawServiceAdaptation",
    "ServiceQuotient", "adapt_raw_service", "add_sparse", "apoly_report",
    "collect_live_raw_service_families", "compare_handoff_payload",
    "compact_checked_evidence", "compact_service_summary",
    "compare_service_payload",
    "compose_atomic_counter",
    "enumerate_sign_gauges", "expand_factor_triple",
    "full_witness_class_id", "full_witness_class_payload",
    "gauge_adapter_id", "negate_sparse", "normalize_factor_gauge",
    "operation_sides", "reconstruct_direct_algebra",
    "reconstruct_live_direct_algebra", "reconstruct_live_handoff",
    "reconstruct_live_service_quotient", "reconstruct_raw_handoff",
    "reconstruct_service_quotient", "term_sum",
    "validate_independent_evidence", "zero_sides",
]
