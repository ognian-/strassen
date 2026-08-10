#!/usr/bin/env python3
"""Bounded, intrinsic-first reports for the pinned exact ``<3,3,3>`` corpus.

Network access is deliberately absent from every analysis path in this module.
The ``fetch`` CLI subcommand is the sole exception and delegates to
``n3_corpus.fetch_corpus``.  Cached sources are imported and coefficientwise
verified over ``Z`` before any invariant is computed.

The scalable factor-matroid view answers every simultaneous subset-rank query
through cardinality three, plus the full-ground query.  It never constructs a
``2**23`` rank table or claims complete circuits.  Coordinate support data is
always the final report section and is explicitly noncanonical.
"""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path
from typing import Mapping, Sequence

from brent import check_brent, matrix_multiplication_target
from chart_statistics import ChartStatistics, chart_statistics
from exact_linalg import BaseRing, Q, Scalar, Z
from intrinsic import (
    QuiverData,
    factor_subset_rank,
    quiver_data,
    quiver_equivalence_signature,
    validate_ground_labels,
)
from operations import (
    index_factor_restriction,
    matrix_presentation,
    restrict_presentation,
)
from tensor_scheme import (
    AnalysisContext,
    Decomposition,
    FactorSpace,
    MatrixFormat,
    RankOneTerm,
    TensorSpace,
)


FORMAT_333 = MatrixFormat(3, 3, 3)
FORMAT_222 = MatrixFormat(2, 2, 2)
GF2 = BaseRing.prime_field(2)
MODULAR_TANGENT_PRIME = 1_000_003

PINNED_ENTRY_ORDER = (
    "courtois-bard-hulme",
    "laderman",
    "oh-kim-moon",
    "smirnov",
)
EXPECTED_SEVEN_SLOT_RESTRICTIONS = {
    "courtois-bard-hulme": 1,
    "laderman": 4,
    "oh-kim-moon": 1,
    "smirnov": 4,
}
REPORT_SECTION_ORDER = (
    "factor_matroids",
    "quiver",
    "ordered_reorientation",
    "tangent_and_stabilizer",
    "realization_fingerprint",
    "normalized_chart_shadows",
)

MAX_N3_TERMS = 23
MAX_N3_FACTOR_DIMENSION = 9
MAX_N3_EXPANSION_PRODUCTS = 50_000
MAX_FACTOR_SUBSET_SIZE = 3
MAX_FACTOR_RANK_QUERIES = 6_147
MAX_PROJECTIVE_SCALARS = 621
MAX_SERIALIZED_REPORT_BYTES = 8_000_000


class N3ExperimentError(ValueError):
    """A report, certificate, or bounded experiment is malformed."""


def _exact_string(value: object, label: str) -> str:
    if type(value) is not str or not value.strip():
        raise N3ExperimentError(f"{label} must be a nonempty exact string")
    return value


def _scalar_data(value: Scalar) -> object:
    fraction = Fraction(value)
    if fraction.denominator == 1:
        return fraction.numerator
    return {"numerator": fraction.numerator, "denominator": fraction.denominator}


def _json_value(value: object) -> object:
    """Convert an exact tuple tree to deterministic JSON-compatible data."""

    if value is None or type(value) in (str, int, bool):
        return value
    if type(value) is Fraction:
        return _scalar_data(value)
    if type(value) in (tuple, list):
        return [_json_value(item) for item in value]
    if type(value) is dict:
        output: dict[str, object] = {}
        for key, item in value.items():
            if type(key) is not str:
                raise N3ExperimentError("JSON certificate keys must be exact strings")
            output[key] = _json_value(item)
        return output
    raise N3ExperimentError(f"unsupported exact JSON value {type(value).__name__}")


def _canonical_space(value: object) -> TensorSpace:
    if type(value) is not TensorSpace or type(value.factors) is not tuple:
        raise N3ExperimentError("n=3 analysis requires a canonical TensorSpace")
    if type(value.name) is not str or not value.name.strip():
        raise N3ExperimentError("n=3 tensor space has a noncanonical name")
    ring = value.ring
    if (type(ring) is not BaseRing or type(ring.kind) is not str
            or ring.modulus is not None and type(ring.modulus) is not int):
        raise N3ExperimentError("n=3 tensor space has noncanonical ring storage")
    try:
        canonical_ring = BaseRing(ring.kind, ring.modulus)
        factors = tuple(
            FactorSpace(factor.name, factor.basis)
            for factor in value.factors
            if type(factor) is FactorSpace
            and type(factor.name) is str
            and type(factor.basis) is tuple
            and all(type(label) is str for label in factor.basis)
        )
    except (TypeError, ValueError, AttributeError) as exc:
        raise N3ExperimentError("n=3 tensor space is malformed") from exc
    if len(factors) != len(value.factors):
        raise N3ExperimentError("n=3 tensor factors are not canonical")
    try:
        rebuilt = TensorSpace(canonical_ring, factors, value.name)
    except (TypeError, ValueError, AttributeError) as exc:
        raise N3ExperimentError("n=3 tensor space is malformed") from exc
    if rebuilt != value:
        raise N3ExperimentError("n=3 tensor space is not in canonical storage")
    return rebuilt


def _canonical_decomposition(value: object) -> Decomposition:
    """Rebuild a decomposition without relying on caller-defined equality."""

    if type(value) is not Decomposition or type(value.terms) is not tuple:
        raise N3ExperimentError("n=3 analysis requires a canonical Decomposition")
    space = _canonical_space(value.space)
    terms: list[RankOneTerm] = []
    for term in value.terms:
        if type(term) is not RankOneTerm or type(term.factors) is not tuple:
            raise N3ExperimentError("n=3 source has noncanonical rank-one terms")
        if term.space != value.space or any(type(factor) is not tuple
                                            for factor in term.factors):
            raise N3ExperimentError("n=3 rank-one term storage is inconsistent")
        try:
            terms.append(RankOneTerm(space, term.factors))
        except (TypeError, ValueError, AttributeError) as exc:
            raise N3ExperimentError("n=3 rank-one term is malformed") from exc
    try:
        rebuilt = Decomposition(space, tuple(terms))
    except (TypeError, ValueError, AttributeError) as exc:
        raise N3ExperimentError("n=3 decomposition is malformed") from exc
    return rebuilt


def _n3_resource_preflight(decomposition: Decomposition) -> dict[str, int]:
    if type(decomposition) is not Decomposition:
        raise N3ExperimentError("n=3 preflight requires a canonical decomposition")
    if decomposition.slot_count != MAX_N3_TERMS:
        raise N3ExperimentError("pinned n=3 reports require exactly 23 Brent slots")
    if decomposition.space.dimensions != (9, 9, 9):
        raise N3ExperimentError("pinned n=3 reports require factor dimensions 9,9,9")
    expansion_products = 0
    for term in decomposition.terms:
        term_products = 1
        for factor in term.factors:
            term_products *= sum(
                not decomposition.space.ring.is_zero(value) for value in factor
            )
        expansion_products += term_products
        if expansion_products > MAX_N3_EXPANSION_PRODUCTS:
            raise N3ExperimentError("n=3 sparse expansion exceeds its hard ceiling")
    return {
        "slot_count": decomposition.slot_count,
        "slot_count_ceiling": MAX_N3_TERMS,
        "maximum_factor_dimension": max(decomposition.space.dimensions),
        "factor_dimension_ceiling": MAX_N3_FACTOR_DIMENSION,
        "expansion_products": expansion_products,
        "expansion_product_ceiling": MAX_N3_EXPANSION_PRODUCTS,
    }


def _require_verified_n3(value: object, *, require_field: bool = False) -> Decomposition:
    decomposition = _canonical_decomposition(value)
    _n3_resource_preflight(decomposition)
    if decomposition.space != FORMAT_333.tensor_space(decomposition.space.ring):
        raise N3ExperimentError("n=3 source has the wrong matrix-multiplication space")
    if require_field and decomposition.space.ring.kind not in {"Q", "GF"}:
        raise N3ExperimentError("this n=3 invariant requires Q or GF(p)")
    if not decomposition.is_nonzero_presentation:
        raise N3ExperimentError("pinned n=3 reports require nonzero rank-one terms")
    target = matrix_multiplication_target(FORMAT_333, decomposition.space.ring)
    if not check_brent(decomposition, target).valid:
        raise N3ExperimentError("n=3 source fails the 729 Brent equations")
    return decomposition


def _analysis_context(
    ring: BaseRing,
    *,
    rank_kind: str,
    coefficient_locus: str,
    support_locus: str,
    equivalence_group: str,
    relation_kind: str,
) -> AnalysisContext:
    return AnalysisContext(
        ring.label,
        ring.characteristic,
        rank_kind,
        "<3,3,3>",
        coefficient_locus,
        support_locus,
        "23 nonzero ordered rank-one presentation slots",
        equivalence_group,
        relation_kind,
    )


RankHistogram = tuple[tuple[tuple[int, int, int], int], ...]
RankProfiles = tuple[tuple[int, int, RankHistogram], ...]
BoundedRankRecords = tuple[
    tuple[tuple[int, ...], tuple[int, int, int]], ...
]


def _bounded_factor_profiles(
    decomposition: Decomposition,
) -> tuple[
    tuple[str, ...],
    BoundedRankRecords,
    RankProfiles,
    tuple[int, int, int],
    int,
]:
    source = _require_verified_n3(decomposition, require_field=True)
    labels = validate_ground_labels(None, source.slot_count)
    records: list[tuple[tuple[int, ...], tuple[int, int, int]]] = []
    profiles: list[tuple[int, int, RankHistogram]] = []
    query_count = 0
    for subset_size in range(MAX_FACTOR_SUBSET_SIZE + 1):
        histogram: Counter[tuple[int, int, int]] = Counter()
        size_queries = 0
        for subset in combinations(range(source.slot_count), subset_size):
            ranks = tuple(
                factor_subset_rank(source, factor, subset) for factor in range(3)
            )
            records.append((subset, ranks))  # type: ignore[arg-type]
            histogram[ranks] += 1  # type: ignore[index]
            query_count += 3
            size_queries += 1
            if query_count > MAX_FACTOR_RANK_QUERIES:
                raise N3ExperimentError("factor-rank queries exceed their hard ceiling")
        profiles.append((
            subset_size,
            size_queries,
            tuple(sorted(histogram.items())),
        ))
    full = tuple(
        factor_subset_rank(source, factor, tuple(range(source.slot_count)))
        for factor in range(3)
    )
    query_count += 3
    if query_count != MAX_FACTOR_RANK_QUERIES:
        raise N3ExperimentError("factor-rank query accounting is inconsistent")
    return (
        labels,
        tuple(records),
        tuple(profiles),
        full,
        query_count,
    )  # type: ignore[return-value]


@dataclass(frozen=True)
class BoundedFactorMatroidReport:
    source: Decomposition
    ground_labels: tuple[str, ...]
    rank_records: BoundedRankRecords
    profiles: RankProfiles
    full_ground_ranks: tuple[int, int, int]
    rank_query_count: int

    def __post_init__(self) -> None:
        source = _require_verified_n3(self.source, require_field=True)
        expected = _bounded_factor_profiles(source)
        try:
            supplied = (
                tuple(self.ground_labels),
                tuple((tuple(subset), tuple(ranks))
                      for subset, ranks in self.rank_records),
                tuple((size, count, tuple((tuple(ranks), multiplicity)
                                          for ranks, multiplicity in histogram))
                      for size, count, histogram in self.profiles),
                tuple(self.full_ground_ranks),
                self.rank_query_count,
            )
        except (TypeError, ValueError) as exc:
            raise N3ExperimentError("bounded factor-rank report is malformed") from exc
        if supplied != expected:
            raise N3ExperimentError("bounded factor-rank report fails exact reconstruction")
        object.__setattr__(self, "source", source)
        object.__setattr__(self, "ground_labels", expected[0])
        object.__setattr__(self, "rank_records", expected[1])
        object.__setattr__(self, "profiles", expected[2])
        object.__setattr__(self, "full_ground_ranks", expected[3])

    def to_data(self) -> dict[str, object]:
        verified = BoundedFactorMatroidReport(
            self.source,
            self.ground_labels,
            self.rank_records,
            self.profiles,
            self.full_ground_ranks,
            self.rank_query_count,
        )
        ring = verified.source.space.ring
        context = _analysis_context(
            ring,
            rank_kind="bounded exact factor-vector subset ranks",
            coefficient_locus=f"exact coefficients in {ring.label}",
            support_locus="all subsets through size 3 plus the full 23-slot ground set",
            equivalence_group=(
                "fixed labels/colors; the rank oracle is covariant under simultaneous "
                "slot relabeling and legal square factor permutations"
            ),
            relation_kind=(
                "exact colored rank queries; incomplete matroid presentation and no "
                "quotient canonicalization claim"
            ),
        )
        return {
            "kind": "bounded_factor_matroid_rank_oracle_report",
            "analysis_context": context.to_json(),
            "ground_labels": list(verified.ground_labels),
            "factor_colors": [factor.name for factor in verified.source.space.factors],
            "bounded_rank_records": [
                {
                    "ground_indices": list(subset),
                    "ground_labels": [verified.ground_labels[index] for index in subset],
                    "rank_triple": list(ranks),
                }
                for subset, ranks in verified.rank_records
            ],
            "profiles": [
                {
                    "subset_size": size,
                    "simultaneous_subset_count": count,
                    "rank_triple_histogram": [
                        {"ranks": list(ranks), "multiplicity": multiplicity}
                        for ranks, multiplicity in histogram
                    ],
                }
                for size, count, histogram in verified.profiles
            ],
            "full_ground_ranks": list(verified.full_ground_ranks),
            "rank_query_count": verified.rank_query_count,
            "resource_policy": {
                "maximum_subset_size": MAX_FACTOR_SUBSET_SIZE,
                "simultaneous_subset_count": len(verified.rank_records),
                "rank_query_ceiling": MAX_FACTOR_RANK_QUERIES,
            },
            "complete_rank_table": False,
            "complete_bases": False,
            "complete_circuits": False,
            "circuit_enumeration_attempted": False,
            "rank_queries_remain_available": True,
            "rank_query_contract": (
                "simultaneous_rank_query accepts a canonical subset through size 3 "
                "or the full 23-slot ground set"
            ),
        }

    def simultaneous_rank_query(
        self,
        ground_elements: tuple[int, ...],
    ) -> tuple[int, int, int]:
        """Answer one bounded triple-rank query without a ``2**23`` table."""

        if (type(ground_elements) is not tuple
                or any(type(element) is not int for element in ground_elements)
                or tuple(sorted(ground_elements)) != ground_elements
                or len(set(ground_elements)) != len(ground_elements)
                or any(not 0 <= element < self.source.slot_count
                       for element in ground_elements)):
            raise N3ExperimentError("factor-rank query subset is not canonical")
        if (len(ground_elements) > MAX_FACTOR_SUBSET_SIZE
                and ground_elements != tuple(range(self.source.slot_count))):
            raise N3ExperimentError(
                "factor-rank query exceeds the declared size-3/full bound"
            )
        if ground_elements == tuple(range(self.source.slot_count)):
            return self.full_ground_ranks
        records = dict(self.rank_records)
        try:
            return records[ground_elements]
        except KeyError as exc:
            raise N3ExperimentError("bounded factor-rank record is unavailable") from exc


def bounded_factor_matroid_report(
    decomposition: Decomposition,
) -> BoundedFactorMatroidReport:
    source = _require_verified_n3(decomposition, require_field=True)
    labels, records, profiles, full, count = _bounded_factor_profiles(source)
    return BoundedFactorMatroidReport(
        source, labels, records, profiles, full, count
    )


@dataclass(frozen=True)
class OrderedReorientationCoverage:
    coefficient_field: str
    ground_size: int = 23
    complete_ground_ceiling: int = 12
    available: bool = False

    def __post_init__(self) -> None:
        if (_exact_string(self.coefficient_field, "ordered-reorientation field")
                != Q.label
                or type(self.ground_size) is not int or self.ground_size != 23
                or type(self.complete_ground_ceiling) is not int
                or self.complete_ground_ceiling != 12
                or self.available is not False):
            raise N3ExperimentError("ordered-reorientation coverage is not canonical")

    def to_data(self) -> dict[str, object]:
        verified = OrderedReorientationCoverage(
            self.coefficient_field,
            self.ground_size,
            self.complete_ground_ceiling,
            self.available,
        )
        return {
            "kind": "joint_ordered_reorientation_coverage",
            "analysis_context": _analysis_context(
                Q,
                rank_kind="bounded ordered-circuit coverage declaration",
                coefficient_locus=(
                    "declared Q coefficient setting; no corpus-parent provenance carried"
                ),
                support_locus="23 ordered presentation slots",
                equivalence_group=(
                    "correlated term reorientation, ambient orientation reversal, "
                    "simultaneous relabeling, and legal square factor permutations"
                ),
                relation_kind="unavailable complete oriented-circuit computation",
            ).to_json(),
            "coefficient_field": verified.coefficient_field,
            "available": False,
            "ground_size": verified.ground_size,
            "complete_circuit_ground_ceiling": verified.complete_ground_ceiling,
            "complete_circuit_enumeration": False,
            "partial_circuits_reported_as_complete": False,
            "reason": (
                "The complete oriented-circuit API is bounded to ground size 12; "
                "the supplied declared presentation has 23 slots."
            ),
        }


def _normalized_projective_rows(
    source: Decomposition,
) -> tuple[tuple[int, int, int], tuple[tuple[tuple[Scalar, ...], ...], ...]]:
    ring = source.space.ring
    if ring.kind not in {"Q", "GF"}:
        raise N3ExperimentError("projective normalization requires a coefficient field")
    pivots: list[tuple[int, int, int]] = []
    rows: list[tuple[tuple[Scalar, ...], ...]] = []
    scalar_count = 0
    for term in source.terms:
        term_pivots: list[int] = []
        factors: list[tuple[Scalar, ...]] = []
        for factor in term.factors:
            pivot = next((index for index, value in enumerate(factor)
                          if not ring.is_zero(value)), None)
            if pivot is None:
                raise N3ExperimentError("projective chart is undefined on a zero factor")
            inverse = ring.inverse(factor[pivot])
            normalized = tuple(ring.mul(inverse, value) for value in factor)
            term_pivots.append(pivot)
            factors.append(normalized)
            scalar_count += len(normalized)
            if scalar_count > MAX_PROJECTIVE_SCALARS:
                raise N3ExperimentError("projective normalization exceeds its scalar cap")
        pivots.append(tuple(term_pivots))  # type: ignore[arg-type]
        rows.append(tuple(factors))
    if scalar_count != MAX_PROJECTIVE_SCALARS:
        raise N3ExperimentError("projective scalar accounting is inconsistent")
    return tuple(pivots), tuple(rows)  # type: ignore[return-value]


@dataclass(frozen=True)
class ProjectiveChartFingerprint:
    source: Decomposition
    pivot_coordinates: tuple[tuple[int, int, int], ...]
    normalized_rows: tuple[tuple[tuple[Scalar, ...], ...], ...]

    def __post_init__(self) -> None:
        source = _require_verified_n3(self.source, require_field=True)
        expected = _normalized_projective_rows(source)
        try:
            pivots = tuple(tuple(row) for row in self.pivot_coordinates)
            rows = tuple(tuple(tuple(factor) for factor in row)
                         for row in self.normalized_rows)
        except TypeError as exc:
            raise N3ExperimentError("projective fingerprint is malformed") from exc
        if (pivots, rows) != expected:
            raise N3ExperimentError("projective fingerprint fails exact reconstruction")
        object.__setattr__(self, "source", source)
        object.__setattr__(self, "pivot_coordinates", pivots)
        object.__setattr__(self, "normalized_rows", rows)

    def to_data(self) -> dict[str, object]:
        verified = ProjectiveChartFingerprint(
            self.source, self.pivot_coordinates, self.normalized_rows
        )
        ring = verified.source.space.ring
        context = _analysis_context(
            ring,
            rank_kind="declared projective factor realization fingerprint",
            coefficient_locus=f"first-nonzero affine charts over {ring.label}",
            support_locus="all 23 nonzero source terms in the declared coordinate bases",
            equivalence_group="term gauges only while every declared pivot remains nonzero",
            relation_kind="coordinate-chart filter; not an equivalence certificate",
        )
        return {
            "kind": "n3_declared_projective_chart_fingerprint",
            "analysis_context": context.to_json(),
            "selection_rule": "first_nonzero_in_each_declared_factor_basis",
            "pivot_coordinates": [list(row) for row in verified.pivot_coordinates],
            "normalized_rows": [
                [[_scalar_data(value) for value in factor] for factor in row]
                for row in verified.normalized_rows
            ],
            "filter_only": True,
            "canonical_chart": False,
            "ambient_basis_change_invariant": False,
            "term_gauge_invariant_while_pivots_remain_nonzero": True,
            "global_realization_classifier": False,
            "rational_equivalence_witness": False,
        }


def projective_chart_fingerprint(
    decomposition: Decomposition,
) -> ProjectiveChartFingerprint:
    source = _require_verified_n3(decomposition, require_field=True)
    pivots, rows = _normalized_projective_rows(source)
    return ProjectiveChartFingerprint(source, pivots, rows)


def _normalized_presentation_chart(source: Decomposition) -> Decomposition:
    """Fix two projective gauges per term and compensate in the third factor."""

    verified = _require_verified_n3(source, require_field=True)
    ring = verified.space.ring
    terms = []
    for term in verified.terms:
        left_pivot = next(
            value for value in term.factors[0] if not ring.is_zero(value)
        )
        middle_pivot = next(
            value for value in term.factors[1] if not ring.is_zero(value)
        )
        left_scale = ring.inverse(left_pivot)
        middle_scale = ring.inverse(middle_pivot)
        third_scale = ring.mul(left_pivot, middle_pivot)
        terms.append(RankOneTerm(verified.space, (
            tuple(ring.mul(left_scale, value) for value in term.factors[0]),
            tuple(ring.mul(middle_scale, value) for value in term.factors[1]),
            tuple(ring.mul(third_scale, value) for value in term.factors[2]),
        )))
    normalized = Decomposition(verified.space, tuple(terms))
    return _require_verified_n3(normalized, require_field=True)


def _factor_data_up_to_legal_order(
    profiles: RankProfiles,
    full_ground_ranks: tuple[int, int, int],
) -> tuple[RankProfiles, tuple[int, int, int]]:
    """Choose one joint representative under the six square factor orders."""

    variants = []
    for order in permutations(range(3)):
        transformed_profiles = tuple(
            (
                size,
                subset_count,
                tuple(sorted(
                    (
                        tuple(ranks[index] for index in order),
                        multiplicity,
                    )
                    for ranks, multiplicity in histogram
                )),
            )
            for size, subset_count, histogram in profiles
        )
        transformed_full = tuple(full_ground_ranks[index] for index in order)
        variants.append((transformed_profiles, transformed_full))
    return min(variants)


def _decomposition_content_sha256(source: Decomposition) -> str:
    verified = _require_verified_n3(source)
    payload = {
        "matrix_format": FORMAT_333.to_json(),
        "coefficient_ring": verified.space.ring.label,
        "terms": [
            [
                [_scalar_data(value) for value in factor]
                for factor in term.factors
            ]
            for term in verified.terms
        ],
    }
    return sha256(json.dumps(
        payload, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("ascii")).hexdigest()


@dataclass(frozen=True)
class GF2SieveFingerprint:
    integral_parent: Decomposition
    reduced_source: Decomposition
    integral_parent_decomposition_sha256: str
    factor_profiles: RankProfiles
    full_ground_ranks: tuple[int, int, int]
    quiver_signature: tuple[object, ...]
    digest: str

    def __post_init__(self) -> None:
        parent = _require_verified_n3(self.integral_parent)
        if parent.space.ring != Z:
            raise N3ExperimentError(
                "GF(2) sieve certificate requires its exact integral parent"
            )
        source = _require_verified_n3(self.reduced_source, require_field=True)
        if source.space.ring != GF2:
            raise N3ExperimentError("GF(2) sieve requires an exact GF(2) reduction")
        expected_reduction = _require_verified_n3(
            parent.base_change(GF2), require_field=True
        )
        parent_digest = _decomposition_content_sha256(parent)
        if (source != expected_reduction
                or type(self.integral_parent_decomposition_sha256) is not str
                or self.integral_parent_decomposition_sha256 != parent_digest):
            raise N3ExperimentError(
                "GF(2) sieve is not bound to the declared integral parent reduction"
            )
        _, _, raw_profiles, raw_full, _ = _bounded_factor_profiles(source)
        profiles, full = _factor_data_up_to_legal_order(raw_profiles, raw_full)
        quiver = quiver_data(source, FORMAT_333)
        signature = quiver_equivalence_signature(quiver)
        payload = {
            "factor_profiles": _json_value(profiles),
            "full_ground_ranks_up_to_legal_factor_order": list(full),
            "quiver_signature": _json_value(signature),
        }
        canonical = json.dumps(
            payload, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode("ascii")
        expected_digest = sha256(canonical).hexdigest()
        if (tuple(self.factor_profiles) != profiles
                or tuple(self.full_ground_ranks) != full
                or tuple(self.quiver_signature) != signature
                or type(self.digest) is not str
                or self.digest != expected_digest):
            raise N3ExperimentError("GF(2) sieve fingerprint fails reconstruction")
        object.__setattr__(self, "integral_parent", parent)
        object.__setattr__(self, "reduced_source", source)
        object.__setattr__(
            self, "integral_parent_decomposition_sha256", parent_digest
        )
        object.__setattr__(self, "factor_profiles", profiles)
        object.__setattr__(self, "full_ground_ranks", full)
        object.__setattr__(self, "quiver_signature", signature)

    @property
    def source(self) -> Decomposition:
        """The exact GF(2) reduction retained for compatibility/read access."""

        return self.reduced_source

    def to_data(self) -> dict[str, object]:
        verified = GF2SieveFingerprint(
            self.integral_parent,
            self.reduced_source,
            self.integral_parent_decomposition_sha256,
            self.factor_profiles,
            self.full_ground_ranks,
            self.quiver_signature,
            self.digest,
        )
        context = _analysis_context(
            GF2,
            rank_kind="finite-field equivalence-invariant collision sieve",
            coefficient_locus=(
                "exact reduction of a supplied Brent-checked integral parent modulo 2"
            ),
            support_locus="bounded subset-rank and exact quiver signatures",
            equivalence_group=(
                "simultaneous term relabeling, sandwich action, and legal square "
                "factor permutations"
            ),
            relation_kind="collision sieve only",
        )
        return {
            "kind": "GF2_equivalence_invariant_collision_sieve",
            "analysis_context": context.to_json(),
            "sha256": verified.digest,
            "integral_parent_verified": True,
            "integral_parent_verification_scope": (
                "supplied_exact_Z_decomposition_not_raw_corpus_identity"
            ),
            "raw_source_provenance_verified": False,
            "pinned_corpus_identity_verified": False,
            "integral_parent_ring": "Z",
            "integral_parent_decomposition_sha256": (
                verified.integral_parent_decomposition_sha256
            ),
            "reduction_map": "canonical_coefficientwise_reduction_Z_to_GF(2)",
            "factor_profiles": _json_value(verified.factor_profiles),
            "full_ground_ranks": list(verified.full_ground_ranks),
            "factor_order_quotient": (
                "lexicographic minimum across all six legal square factor orders"
            ),
            "quiver_signature": _json_value(verified.quiver_signature),
            "complete_normal_form": False,
            "equal_digest_conclusion": "inconclusive",
            "different_digest_scope": "GF(2)-scoped obstruction only",
            "rational_inequivalence_certificate": False,
            "rational_equivalence_certificate": False,
        }


def gf2_sieve_fingerprint(integral_decomposition: Decomposition) -> GF2SieveFingerprint:
    source = _require_verified_n3(integral_decomposition)
    if source.space.ring != Z:
        raise N3ExperimentError(
            "GF(2) sieve requires the verified integral parent, not GF-only data"
        )
    reduced = _require_verified_n3(source.base_change(GF2), require_field=True)
    _, _, raw_profiles, raw_full, _ = _bounded_factor_profiles(reduced)
    profiles, full = _factor_data_up_to_legal_order(raw_profiles, raw_full)
    signature = quiver_equivalence_signature(quiver_data(reduced, FORMAT_333))
    payload = {
        "factor_profiles": _json_value(profiles),
        "full_ground_ranks_up_to_legal_factor_order": list(full),
        "quiver_signature": _json_value(signature),
    }
    digest = sha256(json.dumps(
        payload, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("ascii")).hexdigest()
    return GF2SieveFingerprint(
        source,
        reduced,
        _decomposition_content_sha256(source),
        profiles,
        full,
        signature,
        digest,
    )


@dataclass(frozen=True)
class CoordinateRestrictionRecord:
    row_indices: tuple[int, int]
    middle_indices: tuple[int, int]
    column_indices: tuple[int, int]
    nonzero_slot_count: int
    canonical_target_verified: bool

    def __post_init__(self) -> None:
        for label, values in (
            ("row", self.row_indices),
            ("middle", self.middle_indices),
            ("column", self.column_indices),
        ):
            if (type(values) is not tuple or len(values) != 2
                    or any(type(value) is not int or not 0 <= value < 3 for value in values)
                    or tuple(sorted(values)) != values or len(set(values)) != 2):
                raise N3ExperimentError(f"{label} restriction indices are malformed")
        if (type(self.nonzero_slot_count) is not int
                or not 0 <= self.nonzero_slot_count <= 23
                or self.canonical_target_verified is not True):
            raise N3ExperimentError("coordinate restriction result is malformed")

    @property
    def is_seven_slot(self) -> bool:
        return self.nonzero_slot_count == 7

    def to_data(self) -> dict[str, object]:
        verified = CoordinateRestrictionRecord(
            self.row_indices,
            self.middle_indices,
            self.column_indices,
            self.nonzero_slot_count,
            self.canonical_target_verified,
        )
        return {
            "row_indices": list(verified.row_indices),
            "middle_indices": list(verified.middle_indices),
            "column_indices": list(verified.column_indices),
            "nonzero_slot_count": verified.nonzero_slot_count,
            "canonical_target_verified": True,
            "seven_slot_coordinate_restriction": verified.is_seven_slot,
        }


def _coordinate_restriction_records(
    source: Decomposition,
) -> tuple[CoordinateRestrictionRecord, ...]:
    verified = _require_verified_n3(source)
    presentation = matrix_presentation(
        verified, FORMAT_333, provenance="pinned_JKU_n3_integral_presentation"
    )
    output: list[CoordinateRestrictionRecord] = []
    for rows in combinations(range(3), 2):
        for middles in combinations(range(3), 2):
            for columns in combinations(range(3), 2):
                restriction = index_factor_restriction(
                    FORMAT_333, rows, middles, columns, verified.space.ring
                )
                certificate = restrict_presentation(presentation, restriction)
                nonzero_terms = tuple(
                    term for term in certificate.result.decomposition.terms
                    if term.is_nonzero
                )
                trimmed = Decomposition(
                    certificate.result.decomposition.space, nonzero_terms
                )
                target = matrix_multiplication_target(
                    FORMAT_222, verified.space.ring
                )
                target_valid = check_brent(trimmed, target).valid
                if not target_valid:
                    raise N3ExperimentError(
                        "coordinate restriction failed the canonical <2,2,2> target"
                    )
                # Reconstruct the exact typed presentation after removing zero slots.
                matrix_presentation(
                    trimmed, FORMAT_222, provenance="zero_slots_removed_after_restriction"
                )
                output.append(CoordinateRestrictionRecord(
                    tuple(rows), tuple(middles), tuple(columns),
                    len(nonzero_terms), True,
                ))
    if len(output) != 27:
        raise N3ExperimentError("coordinate restriction coverage is not exhaustive")
    return tuple(output)


@dataclass(frozen=True)
class CoordinateRestrictionReport:
    source: Decomposition
    records: tuple[CoordinateRestrictionRecord, ...]

    def __post_init__(self) -> None:
        source = _require_verified_n3(self.source)
        if (type(self.records) is not tuple
                or any(type(record) is not CoordinateRestrictionRecord
                       for record in self.records)):
            raise N3ExperimentError("coordinate restriction records are not canonical")
        expected = _coordinate_restriction_records(source)
        if self.records != expected:
            raise N3ExperimentError("coordinate restriction report fails reconstruction")
        object.__setattr__(self, "source", source)

    @property
    def seven_slot_count(self) -> int:
        return sum(record.is_seven_slot for record in self.records)

    def to_data(self) -> dict[str, object]:
        verified = CoordinateRestrictionReport(self.source, self.records)
        return {
            "kind": "exhaustive_coordinate_222_restriction_predicate",
            "predicate_category": "coordinate_restriction",
            "source_format": FORMAT_333.to_json(),
            "target_format": FORMAT_222.to_json(),
            "coefficient_ring": verified.source.space.ring.label,
            "declared_restriction_count": 27,
            "checked_restriction_count": len(verified.records),
            "seven_slot_restriction_count": verified.seven_slot_count,
            "records": [record.to_data() for record in verified.records],
            "called_minor": False,
            "called_direct_summand": False,
            "called_global_Strassen_classification": False,
            "rational_equivalence_claimed": False,
        }


def coordinate_m2_restriction_report(
    integral_decomposition: Decomposition,
) -> CoordinateRestrictionReport:
    source = _require_verified_n3(integral_decomposition)
    if source.space.ring != Z:
        raise N3ExperimentError("coordinate corpus predicate requires its integral parent")
    return CoordinateRestrictionReport(source, _coordinate_restriction_records(source))


def _report_bytes(data: Mapping[str, object]) -> bytes:
    raw = json.dumps(
        dict(data), sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")
    if len(raw) > MAX_SERIALIZED_REPORT_BYTES:
        raise N3ExperimentError("serialized n=3 report exceeds its hard byte ceiling")
    return raw


def _stable_data_sha256(value: object) -> str:
    try:
        raw = json.dumps(
            value, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise N3ExperimentError("cross-corpus summary input is not exact JSON data") from exc
    return sha256(raw).hexdigest()


def _cross_corpus_summary(
    reports: tuple[dict[str, object], ...],
) -> dict[str, object]:
    rows: list[dict[str, object]] = []
    for report in reports:
        if type(report) is not dict or type(report.get("entry_id")) is not str:
            raise N3ExperimentError("cross-corpus summary received a malformed report")
        sections = report.get("sections")
        if (type(sections) is not list or len(sections) != len(REPORT_SECTION_ORDER)
                or any(type(section) is not dict
                       or set(section) != {"name", "data"}
                       or type(section.get("name")) is not str
                       or type(section.get("data")) is not dict
                       for section in sections)
                or tuple(section["name"] for section in sections)
                != REPORT_SECTION_ORDER):
            raise N3ExperimentError("cross-corpus summary received unordered sections")
        by_name = {
            section["name"]: section["data"]
            for section in sections
        }
        factors = by_name["factor_matroids"]
        tangent = by_name["tangent_and_stabilizer"]
        sieve = report.get("finite_field_sieve")
        restriction = report.get("coordinate_restriction_predicate")
        if not all(type(value) is dict for value in (
            factors, tangent, sieve, restriction
        )):
            raise N3ExperimentError("cross-corpus summary source sections are malformed")
        field = tangent.get("coefficient_field")
        if field == "Q":
            tangent_tuple = (
                tangent.get("jacobian_rank"),
                tangent.get("jacobian_nullity"),
                tangent.get("orbit_tangent_rank"),
                tangent.get("stabilizer_Lie_dimension"),
                tangent.get("first_order_quotient_dimension"),
            )
            tangent_rank_kind = "certified_exact_Q"
        elif field == f"GF({MODULAR_TANGENT_PRIME})":
            tangent_tuple = (
                tangent.get("jacobian_rank_in_named_field"),
                tangent.get("jacobian_nullity_in_named_field"),
                tangent.get("orbit_tangent_rank_in_named_field"),
                tangent.get("stabilizer_Lie_dimension_in_named_field"),
                tangent.get("first_order_quotient_dimension_in_named_field"),
            )
            tangent_rank_kind = "recomputed_named_prime_field_only"
        else:
            raise N3ExperimentError("cross-corpus tangent field is unsupported")
        if any(type(value) is not int for value in tangent_tuple):
            raise N3ExperimentError("cross-corpus tangent tuple is malformed")
        full_ranks = factors.get("full_ground_ranks")
        profiles = factors.get("profiles")
        bounded_records = factors.get("bounded_rank_records")
        if (type(full_ranks) is not list or len(full_ranks) != 3
                or any(type(value) is not int for value in full_ranks)
                or type(profiles) is not list
                or type(bounded_records) is not list
                or len(bounded_records) != 2048):
            raise N3ExperimentError("cross-corpus bounded factor data is malformed")
        sieve_digest = sieve.get("sha256")
        seven_count = restriction.get("seven_slot_restriction_count")
        if (type(sieve_digest) is not str or len(sieve_digest) != 64
                or type(seven_count) is not int):
            raise N3ExperimentError("cross-corpus sieve/restriction data is malformed")
        rows.append({
            "entry_id": report["entry_id"],
            "factor_full_ground_ranks_in_declared_color_order": list(full_ranks),
            "bounded_factor_profile_sha256_in_declared_color_order": (
                _stable_data_sha256({
                    "profiles": profiles,
                    "full_ground_ranks": full_ranks,
                })
            ),
            "bounded_simultaneous_subset_count": len(bounded_records),
            "GF2_sieve_sha256": sieve_digest,
            "tangent_coefficient_field": field,
            "tangent_rank_kind": tangent_rank_kind,
            "tangent_tuple_rank_nullity_action_stabilizer_quotient": (
                list(tangent_tuple)
            ),
            "seven_slot_coordinate_restriction_count": seven_count,
        })

    grouped: dict[str, list[str]] = {}
    for row in rows:
        digest = row["GF2_sieve_sha256"]
        entry_id = row["entry_id"]
        if type(digest) is not str or type(entry_id) is not str:
            raise N3ExperimentError("cross-corpus grouping input is malformed")
        grouped.setdefault(digest, []).append(entry_id)
    collision_groups = [
        {
            "GF2_sieve_sha256": digest,
            "entry_ids": entry_ids,
            "collision": len(entry_ids) > 1,
            "conclusion": (
                "inconclusive_collision"
                if len(entry_ids) > 1
                else "singleton_sieve_class"
            ),
        }
        for digest, entry_ids in sorted(grouped.items())
    ]
    comparisons = []
    for left, right in combinations(rows, 2):
        same = left["GF2_sieve_sha256"] == right["GF2_sieve_sha256"]
        comparisons.append({
            "left_entry_id": left["entry_id"],
            "right_entry_id": right["entry_id"],
            "same_GF2_sieve_digest": same,
            "conclusion": (
                "inconclusive_collision"
                if same
                else "GF(2)-scoped_obstruction_only"
            ),
            "rational_equivalence_conclusion": "OPEN",
            "rational_inequivalence_conclusion": "OPEN",
        })
    return {
        "kind": "bounded_field_honest_n3_cross_corpus_summary",
        "entry_order": [row["entry_id"] for row in rows],
        "per_entry_table": rows,
        "GF2_collision_groups": collision_groups,
        "pairwise_GF2_sieve_comparisons": comparisons,
        "bounded_profile_digest_scope": (
            "declared factor-color order; descriptive only, not a quotient normal form"
        ),
        "cross_field_tangent_comparison_permitted": False,
        "GF2_difference_is_rational_inequivalence": False,
        "GF2_collision_is_rational_equivalence": False,
        "rational_pairwise_equivalence_status": "OPEN",
        "rational_pairwise_inequivalence_status": "OPEN",
    }


def _canonical_rational_corpus_scheme(
    value: object,
    *,
    cache_dir: object,
    manifest_path: object,
) -> object:
    """Re-read the closed cache bytes and rebuild their exact Q base change."""

    import n3_corpus as corpus

    if type(value) is not corpus.BaseChangedN3Scheme:
        raise N3ExperimentError("tangent binding requires exact base-changed corpus data")
    try:
        supplied = corpus.BaseChangedN3Scheme(
            value.entry,
            value.decomposition,
            value.matrix_format,
            value.provenance,
            value.integral_parent,
            value.field,
            value.proof,
        )
    except corpus.N3CorpusError as exc:
        raise N3ExperimentError("base-changed corpus record failed reconstruction") from exc
    if supplied.field != Q:
        raise N3ExperimentError("tangent corpus binding requires the exact Q base change")
    parent = _canonical_imported_scheme(
        supplied.integral_parent,
        cache_dir=cache_dir,
        manifest_path=manifest_path,
    )
    fresh = corpus.base_change_scheme(parent, Q)
    if (
        supplied.entry.to_data() != fresh.entry.to_data()
        or supplied.provenance.to_data() != fresh.provenance.to_data()
        or supplied.proof.to_data() != fresh.proof.to_data()
        or supplied.decomposition != fresh.decomposition
    ):
        raise N3ExperimentError(
            "base-changed corpus record differs from the freshly verified cache bytes"
        )
    return fresh


def _bind_tangent_report_data(
    report: object,
    rational_record: object,
    *,
    cache_dir: object,
    manifest_path: object,
) -> Mapping[str, object]:
    """Add raw provenance only after reconstructing a closed corpus identity."""

    try:
        import n3_sparse_tangent as sparse
    except ImportError as exc:
        raise N3ExperimentError("the sparse tangent engine is unavailable") from exc

    canonical_record = _canonical_rational_corpus_scheme(
        rational_record,
        cache_dir=cache_dir,
        manifest_path=manifest_path,
    )
    entry_id = canonical_record.entry.entry_id
    raw_source_sha256 = canonical_record.entry.sha256
    rational_source = canonical_record.decomposition
    internal_sha256 = sparse.n3_source_sha256(rational_source, FORMAT_333)
    if type(report) is sparse.ExactQTangentReport:
        if entry_id != "laderman":
            raise N3ExperimentError(
                "exact-Q tangent certificate is not bound to the designated corpus entry"
            )
        data = report.to_data(expected_source_sha256=internal_sha256)
    elif type(report) is sparse.ModularTangentReport:
        if report.scheme_name != entry_id:
            raise N3ExperimentError(
                "modular tangent label differs from the cache-verified corpus entry"
            )
        data = report.to_data(
            expected_source_sha256=internal_sha256,
            expected_scheme_name=entry_id,
        )
    else:
        raise N3ExperimentError("tangent corpus binding received the wrong report type")
    if (
        type(data) is not dict
        or data.get("source_sha256") != internal_sha256
        or data.get("raw_source_provenance_verified") is not False
        or data.get("pinned_corpus_identity_verified") is not False
    ):
        raise N3ExperimentError(
            "generic tangent serializer lost its decomposition-local source binding"
        )
    binding = {
        "kind": "closed_manifest_cache_verified_n3_source_binding",
        "corpus_id": canonical_record.provenance.corpus_id,
        "entry_id": entry_id,
        "raw_source_sha256": raw_source_sha256,
        "rational_decomposition_sha256": internal_sha256,
        "cache_payload_revalidated": True,
        "integral_parent_brent_verified": True,
        "rational_base_change_reconstructed": True,
    }
    data["source_sha256"] = raw_source_sha256
    data["source_sha256_scope"] = "closed_manifest_cache_payload_bytes"
    data["raw_source_provenance_verified"] = True
    data["pinned_corpus_identity_verified"] = True
    data["corpus_source_binding"] = binding
    if type(report) is sparse.ExactQTangentReport:
        rank_data = data.get("rank_certificate")
        if (
            type(rank_data) is not dict
            or rank_data.get("source_sha256") != internal_sha256
            or rank_data.get("raw_source_provenance_verified") is not False
            or rank_data.get("pinned_corpus_identity_verified") is not False
        ):
            raise N3ExperimentError(
                "generic rational rank serializer lost its decomposition-local binding"
            )
        rank_data["source_sha256"] = raw_source_sha256
        rank_data["source_sha256_scope"] = "closed_manifest_cache_payload_bytes"
        rank_data["raw_source_provenance_verified"] = True
        rank_data["pinned_corpus_identity_verified"] = True
        rank_data["corpus_source_binding"] = dict(binding)
        data["analysis_context"] = _analysis_context(
            Q,
            rank_kind="exact coefficient rank of the Brent Jacobian",
            coefficient_locus=(
                f"closed-manifest cache-byte-verified corpus entry {entry_id}"
            ),
            support_locus="unrestricted support of the cache-verified scheme",
            equivalence_group="term gauges and three sandwich factors at Lie level",
            relation_kind="first-order tangent-complex quotient only",
        ).to_json()
    else:
        if data.get("corpus_scheme_identity_verified") is not False:
            raise N3ExperimentError(
                "generic modular serializer made an unbound corpus-identity claim"
            )
        data["scheme_name_scope"] = "closed_manifest_entry_identity"
        data["corpus_scheme_identity_verified"] = True
        data["analysis_context"] = _analysis_context(
            report.modular_source.space.ring,
            rank_kind="recomputed coefficient rank in the named prime field",
            coefficient_locus=(
                f"exact reduction of cache-byte-verified corpus entry {entry_id}"
            ),
            support_locus="support after declared coefficientwise reduction",
            equivalence_group="term gauges and three sandwich factors at Lie level",
            relation_kind="field-scoped first-order tangent-complex quotient only",
        ).to_json()
    return data


def _tangent_report_data(
    rational_record: object,
    *,
    cache_dir: object,
    manifest_path: object,
) -> Mapping[str, object]:
    """Dispatch to the separate sparse certificate engine.

    The import is local so importing or inspecting this report module never
    starts a sparse computation and cannot trigger network access.
    """

    try:
        import n3_sparse_tangent as sparse
    except ImportError as exc:
        raise N3ExperimentError("the sparse tangent engine is unavailable") from exc

    canonical_record = _canonical_rational_corpus_scheme(
        rational_record,
        cache_dir=cache_dir,
        manifest_path=manifest_path,
    )
    entry_id = canonical_record.entry.entry_id
    rational_source = canonical_record.decomposition
    if entry_id == "laderman":
        report = sparse.build_exact_q_tangent_report(
            rational_source,
            FORMAT_333,
        )
        if type(report) is not sparse.ExactQTangentReport:
            raise N3ExperimentError("exact-Q tangent factory returned the wrong type")
    else:
        report = sparse.build_modular_tangent_report(
            rational_source,
            FORMAT_333,
            prime=MODULAR_TANGENT_PRIME,
            scheme_name=entry_id,
        )
        if type(report) is not sparse.ModularTangentReport:
            raise N3ExperimentError("modular tangent factory returned the wrong type")
    return _bind_tangent_report_data(
        report,
        canonical_record,
        cache_dir=cache_dir,
        manifest_path=manifest_path,
    )


def _canonical_imported_scheme(
    imported: object,
    *,
    cache_dir: object,
    manifest_path: object,
) -> object:
    """Rebuild a corpus record and match it to freshly re-read closed bytes."""

    import n3_corpus as corpus

    if type(imported) is not corpus.ImportedN3Scheme:
        raise N3ExperimentError("scheme report requires exact ImportedN3Scheme data")
    try:
        canonical = corpus.ImportedN3Scheme(
            imported.entry,
            imported.decomposition,
            imported.matrix_format,
            imported.provenance,
        )
    except corpus.N3CorpusError as exc:
        raise N3ExperimentError("imported corpus record failed reconstruction") from exc
    cache = _absolute_cache_path(str(cache_dir))
    closed_manifest = _closed_manifest_path(manifest_path)
    try:
        fresh = corpus.import_cached_scheme(
            canonical.entry.entry_id,
            cache,
            manifest_path=closed_manifest,
        )
    except corpus.N3CorpusError as exc:
        raise N3ExperimentError("closed corpus cache revalidation failed") from exc
    if (
        canonical.entry.to_data() != fresh.entry.to_data()
        or canonical.provenance.to_data() != fresh.provenance.to_data()
        or canonical.decomposition != fresh.decomposition
    ):
        raise N3ExperimentError(
            "supplied corpus record differs from the closed manifest/cache bytes"
        )
    if fresh.entry.entry_id not in PINNED_ENTRY_ORDER:
        raise N3ExperimentError("scheme report received an unpinned corpus entry")
    return fresh


def build_n3_scheme_report(
    imported: object,
    *,
    cache_dir: object,
    manifest_path: object,
) -> dict[str, object]:
    """Build one exact report from a verified integral corpus import."""

    import n3_corpus as corpus

    canonical = _canonical_imported_scheme(
        imported,
        cache_dir=cache_dir,
        manifest_path=manifest_path,
    )
    entry_id = canonical.entry.entry_id
    digest = canonical.entry.sha256
    integral = _require_verified_n3(canonical.decomposition)
    if integral.space.ring != Z:
        raise N3ExperimentError("scheme report requires a pinned integral corpus entry")
    rational_record = corpus.base_change_scheme(canonical, Q)
    rational = _require_verified_n3(
        rational_record.decomposition, require_field=True
    )
    factors = bounded_factor_matroid_report(rational)
    quiver = quiver_data(rational, FORMAT_333)
    oriented = OrderedReorientationCoverage(Q.label)
    tangent = _tangent_report_data(
        rational_record,
        cache_dir=cache_dir,
        manifest_path=manifest_path,
    )
    tangent_binding = tangent.get("corpus_source_binding")
    if type(tangent_binding) is not dict:
        raise N3ExperimentError("tangent report omitted its closed corpus binding")
    realization = projective_chart_fingerprint(rational)
    normalized_chart = _normalized_presentation_chart(rational)
    chart = chart_statistics(normalized_chart)
    quiver_section = quiver.to_data()
    quiver_section["analysis_context"] = _analysis_context(
        Q,
        rank_kind="exact cyclic-quiver ranks, characteristic data, and stabilizers",
        coefficient_locus="canonical Q base change of a verified integral parent",
        support_locus="all 23 ordered rank-one presentation slots",
        equivalence_group=(
            "simultaneous slot relabeling, sandwich action, and legal square "
            "factor permutations"
        ),
        relation_kind="exact intrinsic/covariant quiver certificate",
    ).to_json()
    chart_section = chart.to_data()
    chart_section["analysis_context"] = _analysis_context(
        Q,
        rank_kind="coordinate-chart support diagnostics",
        coefficient_locus="declared rational coefficient bases",
        support_locus="the imported first-nonzero-normalized rational chart",
        equivalence_group="none beyond the fixed declared presentation chart",
        relation_kind="noncanonical chart shadow only",
    ).to_json()
    chart_section.update({
        "normalization_rule": (
            "per term, scale the first nonzero U and V coordinates to 1 and "
            "compensate their product in W"
        ),
        "normalization_preserves_each_rank_one_tensor": True,
        "canonical_chart": False,
        "ambient_basis_change_invariant": False,
    })
    sections = (
        ("factor_matroids", factors.to_data()),
        ("quiver", quiver_section),
        ("ordered_reorientation", oriented.to_data()),
        ("tangent_and_stabilizer", dict(tangent)),
        ("realization_fingerprint", realization.to_data()),
        ("normalized_chart_shadows", chart_section),
    )
    if tuple(name for name, _ in sections) != REPORT_SECTION_ORDER:
        raise N3ExperimentError("intrinsic-first report sections are out of order")
    if sections[-1][1].get("chart_only") is not True:
        raise N3ExperimentError("normalized chart shadows must be final and chart-only")
    restriction = coordinate_m2_restriction_report(integral)
    sieve = gf2_sieve_fingerprint(integral)
    restriction_data = restriction.to_data()
    restriction_data["analysis_context"] = _analysis_context(
        Z,
        rank_kind="exact exhaustive coordinate restriction predicate",
        coefficient_locus="pinned integral coefficients",
        support_locus="all 27 choices of two indices in each matrix direction",
        equivalence_group="none; fixed source coordinate bases",
        relation_kind="typed <3,3,3>-to-<2,2,2> restriction",
    ).to_json()
    data: dict[str, object] = {
        "kind": "pinned_n3_intrinsic_first_report",
        "schema_version": 1,
        "entry_id": entry_id,
        "source_sha256": digest,
        "source_provenance": canonical.provenance.to_data(),
        "source_binding": dict(tangent_binding),
        "matrix_format": FORMAT_333.to_json(),
        "ordered_presentation_slot_count": integral.slot_count,
        "tensor_rank_claimed_exact": False,
        "integral_Brent_equations_verified": 729,
        "analysis_field": Q.label,
        "analysis_base_change": rational_record.to_data(),
        "analysis_context": _analysis_context(
            Q,
            rank_kind="intrinsic-first exact rank-23 presentation analysis",
            coefficient_locus="canonical Q base change of a verified integral parent",
            support_locus="pinned 23-slot JKU presentation",
            equivalence_group=(
                "term gauges, simultaneous relabeling, sandwich action, and legal "
                "square factor permutations as scoped per section"
            ),
            relation_kind="analysis report; no completeness or equivalence verdict",
        ).to_json(),
        "intrinsic_first": True,
        "section_order": list(REPORT_SECTION_ORDER),
        "sections": [
            {"name": name, "data": section_data}
            for name, section_data in sections
        ],
        "finite_field_sieve": sieve.to_data(),
        "coordinate_restriction_predicate": restriction_data,
        "legacy_controls": {
            "block_26_in_corpus": False,
            "block_26_role": "excluded corrected legacy control",
            "sampled_local_minimum_is_gate_evidence": False,
        },
        "research_boundaries": {
            "scope": "the four checksum-pinned corpus entries only",
            "all_rank_23_schemes_classified": False,
            "rational_pairwise_inequivalence_proved": False,
            "complete_degeneration_neighborhood_proved": False,
            "chart_shadows_canonical": False,
        },
        "resource_policy": _n3_resource_preflight(integral),
    }
    _report_bytes(data)
    return data


def build_n3_candidate_report(
    verified_decomposition: Decomposition,
    *,
    include_exact_tangent: bool = False,
) -> dict[str, object]:
    """Build a bounded report for a newly verified 23-slot presentation.

    Unlike :func:`build_n3_scheme_report`, this entry point has no corpus
    argument and makes no source-identity claim.  Its identity is the digest
    of the supplied, independently Brent-checked decomposition.  Expensive
    tangent elimination is opt-in and a resource-cap failure is retained as a
    diagnostic status rather than invalidating the presentation.
    """

    if type(include_exact_tangent) is not bool:
        raise N3ExperimentError("include_exact_tangent must be an exact boolean")
    source = _require_verified_n3(verified_decomposition)
    if source.space.ring.kind not in {"Z", "Q"}:
        raise N3ExperimentError(
            "candidate reports require an exact characteristic-zero realization"
        )
    rational = source.base_change(Q) if source.space.ring == Z else source
    rational = _require_verified_n3(rational, require_field=True)
    source_digest = _decomposition_content_sha256(source)

    factors = bounded_factor_matroid_report(rational)
    quiver = quiver_data(rational, FORMAT_333)
    realization = projective_chart_fingerprint(rational)
    normalized_chart = chart_statistics(_normalized_presentation_chart(rational))

    factor_data = factors.to_data()
    quiver_data_record = quiver.to_data()
    quiver_data_record["analysis_context"] = _analysis_context(
        Q,
        rank_kind="exact cyclic-quiver ranks, characteristic data, and stabilizers",
        coefficient_locus="verified candidate coefficients over Q",
        support_locus="all 23 ordered rank-one presentation slots",
        equivalence_group=(
            "simultaneous slot relabeling, sandwich action, and legal square "
            "factor permutations"
        ),
        relation_kind="exact intrinsic/covariant quiver certificate",
    ).to_json()
    chart_data = normalized_chart.to_data()
    chart_data["analysis_context"] = _analysis_context(
        Q,
        rank_kind="coordinate-chart support diagnostics",
        coefficient_locus="verified candidate coefficients over Q",
        support_locus="the first-nonzero-normalized candidate chart",
        equivalence_group="none beyond the fixed declared presentation chart",
        relation_kind="noncanonical chart shadow only",
    ).to_json()
    chart_data.update({
        "normalization_rule": (
            "per term, scale the first nonzero U and V coordinates to 1 and "
            "compensate their product in W"
        ),
        "normalization_preserves_each_rank_one_tensor": True,
        "canonical_chart": False,
        "ambient_basis_change_invariant": False,
    })

    # Keep the optional sparse computation downstream of the exact Brent gate.
    # Importing this module therefore remains cheap and cannot start tangent
    # elimination merely by constructing the ordinary candidate report.
    tangent_data: dict[str, object]
    if include_exact_tangent:
        try:
            import n3_sparse_tangent as sparse

            preflight = sparse.sparse_tangent_resource_preflight(
                FORMAT_333, Q, rational.slot_count
            )
            # ``n3_sparse_tangent`` binds its certificates to its own
            # canonical decomposition serialization.  The candidate report's
            # public digest uses a deliberately different report schema, so
            # passing that digest here would make every opt-in tangent run
            # fail before elimination even when both identify the same exact
            # decomposition.
            tangent_source_digest = sparse.n3_source_sha256(rational, FORMAT_333)
            tangent_report = sparse.build_exact_q_tangent_report(
                rational, FORMAT_333, source_sha256=tangent_source_digest
            )
            tangent_data = {
                "status": "computed",
                "candidate_decomposition_sha256": source_digest,
                "tangent_decomposition_sha256": tangent_source_digest,
                "source_relation": (
                    "tangent source is the canonical Q base change of the "
                    "verified candidate"
                ),
                "resource_preflight": preflight,
                "report": tangent_report.to_data(
                    expected_source_sha256=tangent_source_digest
                ),
            }
        except (ImportError, ValueError, ArithmeticError) as exc:
            tangent_data = {
                "status": "capped_or_unavailable",
                "presentation_retained": True,
                "reason": str(exc),
            }
    else:
        try:
            import n3_sparse_tangent as sparse

            preflight = sparse.sparse_tangent_resource_preflight(
                FORMAT_333, Q, rational.slot_count
            )
        except (ImportError, ValueError, ArithmeticError) as exc:
            preflight = {"status": "unavailable", "reason": str(exc)}
        tangent_data = {
            "status": "not_requested",
            "presentation_retained": True,
            "resource_preflight": preflight,
        }

    sections = (
        ("factor_matroids", factor_data),
        ("quiver", quiver_data_record),
        ("ordered_reorientation", OrderedReorientationCoverage(Q.label).to_data()),
        ("tangent_and_stabilizer", tangent_data),
        ("realization_fingerprint", realization.to_data()),
        ("normalized_chart_shadows", chart_data),
    )

    if source.space.ring == Z:
        try:
            sieve_data: dict[str, object] = {
                "status": "computed",
                "report": gf2_sieve_fingerprint(source).to_data(),
            }
        except (ValueError, ArithmeticError) as exc:
            # An integral nonzero term can, in principle, acquire a zero
            # factor after reduction.  That makes this particular sieve
            # unavailable; it does not invalidate the already verified
            # characteristic-zero presentation.
            sieve_data = {
                "status": "capped_or_unavailable",
                "presentation_retained": True,
                "reason": str(exc),
            }
        try:
            restriction_data: dict[str, object] = {
                "status": "computed",
                "report": coordinate_m2_restriction_report(source).to_data(),
            }
        except (ValueError, ArithmeticError) as exc:
            restriction_data = {
                "status": "capped_or_unavailable",
                "presentation_retained": True,
                "reason": str(exc),
            }
    else:
        reason = "no canonical reduction of an arbitrary Q realization to GF(2)"
        sieve_data = {"status": "not_applicable", "reason": reason}
        restriction_data = {
            "status": "not_computed",
            "reason": "the bounded coordinate predicate currently requires an integral parent",
        }

    data: dict[str, object] = {
        "kind": "verified_n3_candidate_report",
        "schema_version": 1,
        "candidate_decomposition_sha256": source_digest,
        "digest_scope": "canonical supplied decomposition",
        "source_ring": source.space.ring.label,
        "analysis_field": Q.label,
        "matrix_format": FORMAT_333.to_json(),
        "weight": source.slot_count,
        "ordered_presentation_slot_count": source.slot_count,
        "tensor_rank_claimed_exact": False,
        "Brent_equations_verified": 729,
        "corpus_identity_claimed": False,
        "raw_source_provenance_verified": False,
        "intrinsic_first": True,
        "section_order": list(REPORT_SECTION_ORDER),
        "sections": [
            {"name": name, "data": section_data}
            for name, section_data in sections
        ],
        "finite_field_sieve": sieve_data,
        "coordinate_restriction_predicate": restriction_data,
        "research_boundaries": {
            "candidate_only": True,
            "corpus_membership_or_identity": False,
            "rational_equivalence_classified": False,
            "different_fingerprints_prove_only_their_declared_obstructions": True,
            "tangent_data_first_order_only": True,
        },
        "resource_policy": _n3_resource_preflight(source),
    }
    try:
        _report_bytes(data)
    except N3ExperimentError:
        if tangent_data.get("status") != "computed":
            raise
        tangent_data.clear()
        tangent_data.update({
            "status": "resource_cap",
            "presentation_retained": True,
            "reason": "serialized optional tangent report exceeded the report byte ceiling",
        })
        _report_bytes(data)
    return data


def build_n3_corpus_report(
    imported_schemes: Sequence[object],
    *,
    cache_dir: object,
    manifest_path: object,
) -> dict[str, object]:
    if type(imported_schemes) not in (tuple, list):
        raise N3ExperimentError("corpus report requires a bounded concrete sequence")
    if len(imported_schemes) > len(PINNED_ENTRY_ORDER):
        raise N3ExperimentError("corpus report exceeds the four-entry corpus bound")
    canonical_items = tuple(
        _canonical_imported_scheme(
            item,
            cache_dir=cache_dir,
            manifest_path=manifest_path,
        )
        for item in imported_schemes
    )
    ids = tuple(item.entry.entry_id for item in canonical_items)
    if len(ids) != len(set(ids)) or ids != tuple(
        entry for entry in PINNED_ENTRY_ORDER if entry in set(ids)
    ):
        raise N3ExperimentError("corpus reports must follow unique pinned entry order")
    reports = tuple(
        build_n3_scheme_report(
            item,
            cache_dir=cache_dir,
            manifest_path=manifest_path,
        )
        for item in canonical_items
    )
    missing = tuple(entry for entry in PINNED_ENTRY_ORDER if entry not in ids)
    summary = _cross_corpus_summary(reports)
    data: dict[str, object] = {
        "kind": "pinned_n3_cross_corpus_report",
        "schema_version": 1,
        "entry_order": list(ids),
        "reports": list(reports),
        "cross_corpus_summary": summary,
        "complete_pinned_corpus": not missing,
        "missing_optional_external_fixtures": list(missing),
        "scope": "loaded checksum-pinned entries only",
        "landscape_wide_classification": False,
        "rational_pairwise_inequivalence": "OPEN",
        "complete_degeneration_neighborhood": "OPEN",
        "block_26_excluded": True,
    }
    _report_bytes(data)
    return data


def _absolute_cache_path(value: str) -> Path:
    path = Path(value)
    if not path.is_absolute():
        raise N3ExperimentError("external cache path must be absolute")
    return path


def _closed_manifest_path(value: object) -> Path:
    """Restrict pinned-report claims to the repository's closed manifest."""

    import n3_corpus as corpus

    if type(value) not in (str, type(Path())):
        raise N3ExperimentError("closed manifest path must be an exact path value")
    try:
        supplied = Path(value).resolve(strict=True)
        expected = Path(corpus.DEFAULT_MANIFEST_PATH).resolve(strict=True)
    except (OSError, RuntimeError, ValueError) as exc:
        raise N3ExperimentError("closed manifest path cannot be resolved") from exc
    if supplied != expected:
        raise N3ExperimentError(
            "pinned report construction requires the repository closed manifest"
        )
    return expected


def _manifest_entries(manifest: object) -> tuple[object, ...]:
    import n3_corpus as corpus

    if type(manifest) is not corpus.N3CorpusManifest:
        raise N3ExperimentError("corpus manifest is not the exact typed record")
    entries = manifest.entries
    if type(entries) is not tuple or len(entries) != 4:
        raise N3ExperimentError("corpus manifest must expose four canonical entries")
    return entries


def _manifest_entry_id(entry: object) -> str:
    import n3_corpus as corpus

    if type(entry) is not corpus.N3CorpusEntry:
        raise N3ExperimentError("manifest entry is not the exact typed record")
    return _exact_string(entry.entry_id, "manifest entry ID")


def _main() -> int:
    # Local import keeps normal report-module import network-free and isolates
    # all external-cache behavior in the dedicated corpus layer.
    import n3_corpus as corpus

    parser = argparse.ArgumentParser(description="pinned exact n=3 corpus tools")
    parser.add_argument(
        "--manifest", type=Path, default=corpus.DEFAULT_MANIFEST_PATH,
        help="strict pinned corpus manifest",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    fetch_parser = subparsers.add_parser("fetch", help="explicitly fetch pinned sources")
    fetch_parser.add_argument("--cache-dir", required=True)
    verify_parser = subparsers.add_parser("verify-cache", help="offline cache verification")
    verify_parser.add_argument("--cache-dir", required=True)
    verify_parser.add_argument("--require-complete-corpus", action="store_true")
    report_parser = subparsers.add_parser("report", help="offline intrinsic-first report")
    report_parser.add_argument("--cache-dir", required=True)
    report_parser.add_argument("--require-complete-corpus", action="store_true")
    arguments = parser.parse_args()
    cache_dir = _absolute_cache_path(arguments.cache_dir)
    manifest = corpus.load_n3_manifest(arguments.manifest)
    entries = _manifest_entries(manifest)
    ids = tuple(_manifest_entry_id(entry) for entry in entries)
    if ids != PINNED_ENTRY_ORDER:
        raise N3ExperimentError("manifest entry order differs from the pinned corpus")

    if arguments.command == "fetch":
        paths = corpus.fetch_corpus(
            cache_dir, entry_ids=ids, manifest_path=arguments.manifest
        )
        print(json.dumps({
            "kind": "pinned_n3_fetch_receipt",
            "network_used": True,
            "entry_ids": list(ids),
            "cache_paths": [str(path) for path in paths],
        }, sort_keys=True))
        return 0

    imported = []
    missing = []
    for entry_id in ids:
        try:
            imported.append(corpus.import_cached_scheme(
                entry_id, cache_dir, manifest_path=arguments.manifest
            ))
        except corpus.N3CacheMissingError:
            missing.append(entry_id)
    if arguments.require_complete_corpus and missing:
        raise N3ExperimentError(
            f"required external fixtures are missing: {', '.join(missing)}"
        )
    if arguments.command == "verify-cache":
        print(json.dumps({
            "kind": "pinned_n3_offline_cache_verification",
            "network_used": False,
            "verified_entry_ids": [entry for entry in ids if entry not in missing],
            "missing_optional_external_fixtures": missing,
            "complete_pinned_corpus": not missing,
        }, sort_keys=True))
        return 0

    print(json.dumps(build_n3_corpus_report(
        imported,
        cache_dir=cache_dir,
        manifest_path=arguments.manifest,
    ), sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())


__all__ = [
    "BoundedFactorMatroidReport", "CoordinateRestrictionRecord",
    "CoordinateRestrictionReport", "EXPECTED_SEVEN_SLOT_RESTRICTIONS",
    "GF2SieveFingerprint", "MAX_FACTOR_RANK_QUERIES",
    "MAX_FACTOR_SUBSET_SIZE", "N3ExperimentError", "PINNED_ENTRY_ORDER",
    "OrderedReorientationCoverage", "ProjectiveChartFingerprint",
    "REPORT_SECTION_ORDER",
    "bounded_factor_matroid_report", "build_n3_candidate_report",
    "build_n3_corpus_report", "build_n3_scheme_report",
    "coordinate_m2_restriction_report",
    "gf2_sieve_fingerprint", "projective_chart_fingerprint",
]
