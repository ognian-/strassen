"""Bounded certificate instruments for the intrinsic ``<2,2,2>`` program.

The encoders in this module describe and verify finite, caller-supplied cases.
They do not enumerate every rank-seven decomposition, prove realization
rigidity, or rederive de Groote uniqueness.  Every verifier recomputes its
mathematical payload from the typed source rather than trusting summary fields.
"""

from __future__ import annotations

from collections.abc import Mapping as MappingABC
from dataclasses import dataclass
from fractions import Fraction
from itertools import islice, product
from typing import Sequence

from brent import check_brent, matrix_multiplication_target, strassen_decomposition
from deformation import tangent_complex_report
from equivalence import (
    EquivalenceError,
    FactorSymmetryWitness,
    GaugeWitness,
    SandwichWitness,
)
from exact_linalg import (
    BaseRing, ExactArithmeticError, Q, Scalar, nullspace, rank, transpose,
)
from intrinsic import (
    ColoredMatroidTriple,
    FactorMatroid,
    IntrinsicError,
    factor_matroid_triple,
    validate_ground_labels,
)
from realization import ProjectiveChart, declared_projective_chart, projective_fingerprint
from relations import (
    IsotropyEquivalenceWitness,
    PresentationGaugeWitness,
    RelationError,
    apply_equivalence_witness,
)
from scheme_io import canonical_matrix_format
from tensor_scheme import (
    AnalysisContext,
    Decomposition,
    FactorSpace,
    MatrixFormat,
    RankOneTerm,
    Tensor,
    TensorSpace,
)


U2_FORMAT = MatrixFormat(2, 2, 2)
MAX_U2_CLASSIFICATION_RANK = 7
MAX_U2_CASES = 64
MAX_U2_REALIZATION_EQUATIONS = 384
MAX_U2_SCALAR_CELLS = 64 * MAX_U2_CLASSIFICATION_RANK
MAX_CLASSIFICATION_METADATA_LENGTH = 256
CLASSIFICATION_SCOPE = "finite_declared_U2_candidate_cases_only"
GLOBAL_CLASSIFICATION_STATUS = "OPEN"
U2_MATRIX_FORMAT_LABEL = canonical_matrix_format(U2_FORMAT)
U2_EQUIVALENCE_ACTION = (
    "simultaneous slot permutation; K* per-slot gauge with product one; "
    "GL2^3 matrix-multiplication sandwiching; square cyclic/transpose symmetries"
)


class ClassificationError(ValueError):
    """A Phase-5 classification record is malformed or outside its cap."""


def _bounded_items(values: object, cap: int, label: str) -> tuple[object, ...]:
    if isinstance(values, (str, bytes, bytearray, MappingABC)):
        raise ClassificationError(f"{label} must be a nontext, nonmapping iterable")
    try:
        items = tuple(islice(iter(values), cap + 1))  # type: ignore[arg-type]
    except Exception as exc:
        raise ClassificationError(f"{label} must be a finite iterable") from exc
    if len(items) > cap:
        raise ClassificationError(f"{label} exceeds its hard item ceiling")
    return items


def _require_field(ring: object) -> BaseRing:
    if (type(ring) is not BaseRing
            or type(ring.kind) is not str
            or ring.kind not in {"Q", "GF"}
            or ring.modulus is not None and type(ring.modulus) is not int):
        raise ClassificationError("U2 classification encoders require Q or GF(p)")
    try:
        canonical = BaseRing(ring.kind, ring.modulus)
    except (TypeError, ValueError, AttributeError) as exc:
        raise ClassificationError("classification field storage is malformed") from exc
    return canonical


def _ring_key(ring: BaseRing) -> tuple[str, int | None]:
    return ring.kind, ring.modulus


def _ring_from_label(label: object) -> BaseRing | None:
    if type(label) is not str:
        return None
    if label == "Q":
        return BaseRing.rationals()
    if label == "Z":
        return BaseRing.integers()
    if label.startswith("GF(") and label.endswith(")"):
        raw = label[3:-1]
        if not raw or not raw.isascii() or not raw.isdigit():
            return None
        try:
            ring = BaseRing.prime_field(int(raw))
        except ValueError:
            return None
        return ring if ring.label == label else None
    return None


def _context_from_label(
    label: str,
    *,
    rank_kind: str,
    coefficient_locus: str,
    support_locus: str,
    term_locus: str,
    equivalence_group: str,
    relation_kind: str,
) -> AnalysisContext:
    ring = _ring_from_label(label)
    return AnalysisContext(
        base_ring=label,
        characteristic=(ring.characteristic if ring is not None else "unsupported"),
        rank_kind=rank_kind,
        matrix_format=U2_MATRIX_FORMAT_LABEL,
        coefficient_locus=coefficient_locus,
        support_locus=support_locus,
        term_locus=term_locus,
        equivalence_group=equivalence_group,
        relation_kind=relation_kind,
    )


def _classification_context(
    ring: BaseRing,
    *,
    rank_kind: str,
    support_locus: str = "unrestricted coordinate support",
    equivalence_group: str = U2_EQUIVALENCE_ACTION,
    relation_kind: str,
) -> AnalysisContext:
    return _context_from_label(
        ring.label,
        rank_kind=rank_kind,
        coefficient_locus=f"exact coefficients in {ring.label}",
        support_locus=support_locus,
        term_locus="nonzero rank-one terms",
        equivalence_group=equivalence_group,
        relation_kind=relation_kind,
    )


def _canonical_scalar(value: object, ring: BaseRing, label: str) -> Scalar:
    expected = Fraction if ring.kind == "Q" else int
    if type(value) is not expected:
        raise ClassificationError(f"{label} uses noncanonical scalar storage")
    try:
        canonical = ring.coerce(value)  # type: ignore[arg-type]
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise ClassificationError(f"{label} has a malformed exact scalar") from exc
    if canonical != value:
        raise ClassificationError(f"{label} scalar changes under canonical coercion")
    return canonical


def _canonical_ground_labels(values: object) -> tuple[str, ...]:
    """Read at most eight items and accept exactly seven canonical labels."""

    if values is None:
        return tuple(f"M{index + 1}" for index in range(7))
    raw = _bounded_items(values, 7, "U2 ground labels")
    if len(raw) != 7 or any(type(value) is not str for value in raw):
        raise ClassificationError("U2 ground labels require seven exact strings")
    try:
        return validate_ground_labels(raw, 7)
    except (IntrinsicError, ValueError) as exc:
        raise ClassificationError(str(exc)) from exc


def _canonical_u2_space(value: object, label: str) -> tuple[TensorSpace, BaseRing]:
    if (type(value) is not TensorSpace
            or type(value.ring) is not BaseRing
            or type(value.factors) is not tuple
            or type(value.name) is not str):
        raise ClassificationError(f"{label} tensor-space storage is noncanonical")
    ring = _require_field(value.ring)
    expected = U2_FORMAT.tensor_space(ring)
    if value.name != expected.name or len(value.factors) != 3:
        raise ClassificationError(f"{label} is not the canonical <2,2,2> space")
    for supplied, canonical in zip(value.factors, expected.factors):
        if (type(supplied) is not FactorSpace
                or type(supplied.name) is not str
                or type(supplied.basis) is not tuple
                or any(type(item) is not str for item in supplied.basis)
                or supplied.name != canonical.name
                or supplied.basis != canonical.basis):
            raise ClassificationError(f"{label} has a noncanonical factor space")
    return expected, ring


def _canonical_u2_source(
    source: object,
    *,
    exact_rank: int | None = None,
) -> Decomposition:
    try:
        if type(source) is not Decomposition or type(source.terms) is not tuple:
            raise ClassificationError(
                "a classification source must use exact canonical decomposition storage"
            )
        expected_space, ring = _canonical_u2_space(
            source.space, "classification source"
        )
        slot_count = len(source.terms)
        if (slot_count < 1
                or slot_count > MAX_U2_CLASSIFICATION_RANK
                or exact_rank is not None and slot_count != exact_rank):
            raise ClassificationError(
                "classification source rank is outside its declared domain"
            )
        terms = []
        for term_index, term in enumerate(source.terms):
            if (type(term) is not RankOneTerm
                    or type(term.space) is not TensorSpace
                    or type(term.factors) is not tuple
                    or len(term.factors) != 3):
                raise ClassificationError("classification term storage is noncanonical")
            term_space, term_ring = _canonical_u2_space(
                term.space, f"classification term {term_index}"
            )
            if (_ring_key(term_ring) != _ring_key(ring)
                    or term_space.name != expected_space.name):
                raise ClassificationError("classification term has a different ambient space")
            rebuilt_factors = []
            for factor_index, (factor, dimension) in enumerate(
                zip(term.factors, expected_space.dimensions)
            ):
                if type(factor) is not tuple or len(factor) != dimension:
                    raise ClassificationError("classification factor storage is noncanonical")
                rebuilt_factors.append(tuple(
                    _canonical_scalar(
                        scalar,
                        ring,
                        f"classification term {term_index} factor {factor_index}",
                    )
                    for scalar in factor
                ))
            terms.append(RankOneTerm(expected_space, tuple(rebuilt_factors)))
        canonical = Decomposition(expected_space, tuple(terms))
        canonical.require_nonzero_presentation()
    except ClassificationError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise ClassificationError("classification source is not canonical/nonzero") from exc
    return canonical


def _decomposition_key(source: Decomposition) -> tuple[object, ...]:
    return (
        source.space.ring.kind,
        source.space.ring.modulus,
        source.space.name,
        tuple((factor.name, factor.basis) for factor in source.space.factors),
        tuple(term.factors for term in source.terms),
    )


def _canonical_chart(
    value: object,
    ring: BaseRing,
    *,
    ground_size: int = 7,
) -> ProjectiveChart:
    try:
        if (type(value) is not ProjectiveChart
                or type(value.coefficient_field) is not BaseRing
                or type(value.ground_labels) is not tuple
                or type(value.factor_basis_labels) is not tuple
                or type(value.pivot_coordinates) is not tuple
                or type(value.selection_rule) is not str
                or len(value.ground_labels) != ground_size
                or len(value.factor_basis_labels) != 3
                or len(value.pivot_coordinates) != ground_size
                or any(type(label) is not str for label in value.ground_labels)
                or any(type(labels) is not tuple
                       or any(type(label) is not str for label in labels)
                       for labels in value.factor_basis_labels)
                or any(type(row) is not tuple or len(row) != 3
                       or any(type(index) is not int for index in row)
                       for row in value.pivot_coordinates)):
            raise ClassificationError("projective chart storage is noncanonical")
        chart_ring = _require_field(value.coefficient_field)
        if _ring_key(chart_ring) != _ring_key(ring):
            raise ClassificationError("projective chart uses a different field")
        canonical = ProjectiveChart(
            chart_ring,
            value.ground_labels,
            value.factor_basis_labels,
            value.pivot_coordinates,
            value.selection_rule,
        )
    except ClassificationError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise ClassificationError("projective chart data is malformed") from exc
    return canonical


def _chart_key(chart: ProjectiveChart) -> tuple[object, ...]:
    return (
        _ring_key(chart.coefficient_field),
        chart.ground_labels,
        chart.factor_basis_labels,
        chart.pivot_coordinates,
        chart.selection_rule,
    )


def _canonical_factor_matroid(
    value: object,
    labels: tuple[str, ...],
    ring: BaseRing,
) -> FactorMatroid:
    try:
        if (type(value) is not FactorMatroid
                or type(value.color) is not str
                or type(value.ring_label) is not str
                or type(value.ground_labels) is not tuple
                or type(value.rank_function) is not tuple
                or type(value.bases) is not tuple
                or type(value.circuits) is not tuple
                or any(type(item) is not str for item in value.ground_labels)
                or value.ground_labels != labels
                or value.ring_label != ring.label
                or any(type(item) is not int for item in value.rank_function)
                or any(type(item) is not int for item in value.bases)
                or any(type(item) is not int for item in value.circuits)):
            raise ClassificationError("factor-matroid storage is noncanonical")
        canonical = FactorMatroid(
            value.color,
            value.ring_label,
            value.ground_labels,
            value.rank_function,
            value.bases,
            value.circuits,
        )
    except ClassificationError:
        raise
    except (IntrinsicError, TypeError, ValueError, AttributeError) as exc:
        raise ClassificationError("factor-matroid data is malformed") from exc
    return canonical


def _factor_matroid_key(value: FactorMatroid) -> tuple[object, ...]:
    return (
        value.color,
        value.ring_label,
        value.ground_labels,
        value.rank_function,
        value.bases,
        value.circuits,
    )


def _canonical_colored_matroids(
    value: object,
    labels: tuple[str, ...],
    ring: BaseRing,
) -> ColoredMatroidTriple:
    try:
        if (type(value) is not ColoredMatroidTriple
                or type(value.ground_labels) is not tuple
                or type(value.factors) is not tuple
                or len(value.factors) != 3
                or any(type(item) is not str for item in value.ground_labels)
                or value.ground_labels != labels):
            raise ClassificationError("colored factor-matroid storage is noncanonical")
        factors = tuple(
            _canonical_factor_matroid(factor, labels, ring)
            for factor in value.factors
        )
        return ColoredMatroidTriple(labels, factors)  # type: ignore[arg-type]
    except ClassificationError:
        raise
    except (IntrinsicError, TypeError, ValueError, AttributeError) as exc:
        raise ClassificationError("colored factor-matroid data is malformed") from exc


def _colored_matroid_key(value: ColoredMatroidTriple) -> tuple[object, ...]:
    return (
        value.ground_labels,
        tuple(_factor_matroid_key(factor) for factor in value.factors),
    )


def _canonical_u2_tensor(value: object, ring: BaseRing, label: str) -> Tensor:
    try:
        if type(value) is not Tensor or type(value.entries) is not tuple:
            raise ClassificationError(f"{label} tensor storage is noncanonical")
        _, tensor_ring = _canonical_u2_space(value.space, label)
        if _ring_key(tensor_ring) != _ring_key(ring):
            raise ClassificationError(f"{label} tensor uses a different field")
        coefficients: dict[tuple[int, ...], Scalar] = {}
        for entry in value.entries:
            if type(entry) is not tuple or len(entry) != 2:
                raise ClassificationError(f"{label} tensor entry is noncanonical")
            coordinate, scalar = entry
            if (type(coordinate) is not tuple
                    or len(coordinate) != 3
                    or any(type(index) is not int for index in coordinate)):
                raise ClassificationError(f"{label} tensor coordinate is noncanonical")
            coefficients[coordinate] = _canonical_scalar(scalar, ring, label)
        canonical = Tensor(U2_FORMAT.tensor_space(ring), coefficients)
        if canonical.entries != value.entries:
            raise ClassificationError(f"{label} tensor entries are noncanonical")
        return canonical
    except ClassificationError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise ClassificationError(f"{label} tensor data is malformed") from exc


def _tensor_key(value: Tensor) -> tuple[object, ...]:
    return (_ring_key(value.space.ring), value.space.name, value.entries)


def _case_id(value: object) -> str:
    if type(value) is not str or not value.strip() or len(value) > 128:
        raise ClassificationError("case ID must be a nonempty bounded exact string")
    return value


def _generation_scope(value: object) -> str:
    if (type(value) is not str or not value.strip()
            or len(value) > MAX_CLASSIFICATION_METADATA_LENGTH):
        raise ClassificationError(
            "candidate-generation scope must be a nonempty bounded exact string"
        )
    return value


def _is_exact_scalar(value: object) -> bool:
    return type(value) in (int, Fraction)


@dataclass(frozen=True)
class ClassificationCoverage:
    coefficient_field: str
    requested_rank: int
    preregistered_ranks: tuple[int, ...]
    cases_checked: int
    status: str
    exhaustive: bool
    reason: str

    def __post_init__(self) -> None:
        if (type(self.coefficient_field) is not str
                or not self.coefficient_field.strip()
                or (_ring_from_label(self.coefficient_field) is None
                    and self.coefficient_field != "unsupported")
                or type(self.requested_rank) is not int
                or self.requested_rank < 0
                or type(self.preregistered_ranks) is not tuple
                or any(type(value) is not int for value in self.preregistered_ranks)
                or self.preregistered_ranks != (7,)
                or type(self.cases_checked) is not int
                or not 0 <= self.cases_checked <= MAX_U2_CASES
                or type(self.status) is not str
                or self.status not in {"finite_input_only", "incomplete", "inconclusive"}
                or type(self.exhaustive) is not bool or self.exhaustive is not False
                or type(self.reason) is not str or not self.reason.strip()):
            raise ClassificationError("classification coverage record is malformed")

    def to_data(self) -> dict[str, object]:
        coverage = _canonical_classification_coverage(self)
        context = _classification_coverage_context(coverage)
        return {
            "coefficient_field": coverage.coefficient_field,
            "requested_rank": coverage.requested_rank,
            "preregistered_ranks": list(coverage.preregistered_ranks),
            "cases_checked": coverage.cases_checked,
            "status": coverage.status,
            "exhaustive": False,
            "global_classification": GLOBAL_CLASSIFICATION_STATUS,
            "reason": coverage.reason,
            "analysis_context": context.to_json(),
        }


def _coverage_expected_fields(
    coefficient_field: str,
    requested_rank: int,
) -> tuple[str, str]:
    ring = _ring_from_label(coefficient_field)
    supported = ring is not None and ring.kind in {"Q", "GF"}
    if not supported:
        return (
            "inconclusive",
            "coefficient field is outside the preregistered exact domain",
        )
    if requested_rank != 7:
        return (
            "incomplete",
            "only finite rank-seven candidate records are preregistered",
        )
    return (
        "finite_input_only",
        "the supplied cases were checked; enumeration exhaustiveness is not claimed",
    )


def _coverage_key(value: ClassificationCoverage) -> tuple[object, ...]:
    return (
        value.coefficient_field,
        value.requested_rank,
        value.preregistered_ranks,
        value.cases_checked,
        value.status,
        value.exhaustive,
        value.reason,
    )


def _coverage_factory_from_label(
    coefficient_field: str,
    requested_rank: int,
    cases_checked: int,
) -> ClassificationCoverage:
    ring = _ring_from_label(coefficient_field)
    if ring is None:
        if coefficient_field != "unsupported":
            raise ClassificationError("classification coverage field label is noncanonical")
        ring_input: object = object()
    else:
        ring_input = ring
    return classification_coverage(
        ring_input, requested_rank, cases_checked=cases_checked
    )


def _classification_coverage_context(
    coverage: ClassificationCoverage,
) -> AnalysisContext:
    ring = _ring_from_label(coverage.coefficient_field)
    supported = ring is not None and ring.kind in {"Q", "GF"}
    coefficient_locus = (
        f"exact coefficients in {coverage.coefficient_field}"
        if supported else (
            f"computation unsupported over {coverage.coefficient_field}; "
            "preregistered fields are Q and GF(p)"
        )
    )
    try:
        context = _context_from_label(
            coverage.coefficient_field,
            rank_kind=f"requested exact rank {coverage.requested_rank}",
            coefficient_locus=coefficient_locus,
            support_locus="unrestricted coordinate support",
            term_locus="nonzero rank-one terms",
            equivalence_group=U2_EQUIVALENCE_ACTION,
            relation_kind="finite supplied candidate coverage; non-exhaustive",
        )
        return AnalysisContext.from_json(context.to_json())
    except (TypeError, ValueError, AttributeError) as exc:
        raise ClassificationError("classification coverage context is malformed") from exc


def _canonical_classification_coverage(
    value: object,
) -> ClassificationCoverage:
    try:
        if (type(value) is not ClassificationCoverage
                or type(value.coefficient_field) is not str
                or not value.coefficient_field.strip()
                or (_ring_from_label(value.coefficient_field) is None
                    and value.coefficient_field != "unsupported")
                or type(value.requested_rank) is not int
                or value.requested_rank < 0
                or type(value.preregistered_ranks) is not tuple
                or any(type(item) is not int for item in value.preregistered_ranks)
                or value.preregistered_ranks != (7,)
                or type(value.cases_checked) is not int
                or not 0 <= value.cases_checked <= MAX_U2_CASES
                or type(value.status) is not str
                or value.status not in {
                    "finite_input_only", "incomplete", "inconclusive"
                }
                or type(value.exhaustive) is not bool
                or value.exhaustive is not False
                or type(value.reason) is not str
                or not value.reason.strip()):
            raise ClassificationError("classification coverage storage is noncanonical")
        canonical = ClassificationCoverage(
            value.coefficient_field,
            value.requested_rank,
            value.preregistered_ranks,
            value.cases_checked,
            value.status,
            value.exhaustive,
            value.reason,
        )
        expected = _coverage_factory_from_label(
            canonical.coefficient_field,
            canonical.requested_rank,
            canonical.cases_checked,
        )
        if _coverage_key(canonical) != _coverage_key(expected):
            raise ClassificationError(
                "classification coverage contradicts its semantic factory"
            )
        _classification_coverage_context(canonical)
        return canonical
    except ClassificationError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise ClassificationError("classification coverage storage is malformed") from exc


def _classification_coverage_is_canonical(value: object) -> bool:
    try:
        _canonical_classification_coverage(value)
        return True
    except ClassificationError:
        return False


def classification_coverage(
    ring: object,
    requested_rank: object,
    *,
    cases_checked: int = 0,
) -> ClassificationCoverage:
    if type(requested_rank) is not int or requested_rank < 0:
        raise ClassificationError("classification coverage rank must be nonnegative")
    if type(cases_checked) is not int or cases_checked < 0 or cases_checked > MAX_U2_CASES:
        raise ClassificationError("classification coverage case count is invalid")
    label = "unsupported"
    if type(ring) is BaseRing:
        try:
            label = BaseRing(ring.kind, ring.modulus).label
        except (TypeError, ValueError, AttributeError):
            label = "unsupported"
    status, reason = _coverage_expected_fields(label, requested_rank)
    return ClassificationCoverage(
        label, requested_rank, (7,), cases_checked, status, False, reason,
    )


@dataclass(frozen=True)
class FactorMatroidCaseRecord:
    case_id: str
    source: Decomposition
    ground_labels: tuple[str, ...]
    factor_matroids: ColoredMatroidTriple
    factor_total_ranks: tuple[int, int, int]
    flattening_compatible: bool
    brent_compatible: bool
    scope: str = CLASSIFICATION_SCOPE

    def __post_init__(self) -> None:
        canonical = _canonical_u2_source(self.source, exact_rank=7)
        _case_id(self.case_id)
        if type(self.ground_labels) is not tuple:
            raise ClassificationError("case ground labels require an exact tuple")
        labels = _canonical_ground_labels(self.ground_labels)
        matroids = _canonical_colored_matroids(
            self.factor_matroids, labels, canonical.space.ring
        )
        if (type(self.factor_total_ranks) is not tuple
                or len(self.factor_total_ranks) != 3
                or any(type(value) is not int or not 0 <= value <= 4
                       for value in self.factor_total_ranks)
                or type(self.flattening_compatible) is not bool
                or type(self.brent_compatible) is not bool
                or type(self.scope) is not str
                or self.scope != CLASSIFICATION_SCOPE):
            raise ClassificationError("factor-matroid case schema is malformed")
        object.__setattr__(self, "source", canonical)
        object.__setattr__(self, "factor_matroids", matroids)

    def to_data(self) -> dict[str, object]:
        verification = verify_factor_matroid_case(self)
        if not verification.valid:
            raise ClassificationError(
                "unverified factor-matroid case cannot be serialized"
            )
        context = _classification_context(
            self.source.space.ring,
            rank_kind="exact rank-7 presentation",
            relation_kind="verified finite supplied factor-matroid case",
        )
        return {
            "kind": "finite_U2_factor_matroid_case",
            "case_id": self.case_id,
            "coefficient_field": self.source.space.ring.label,
            "rank": self.source.slot_count,
            "factor_total_ranks": list(self.factor_total_ranks),
            "flattening_compatible": self.flattening_compatible,
            "Brent_compatible": self.brent_compatible,
            "factor_matroids": self.factor_matroids.to_data(),
            "scope": self.scope,
            "enumeration_exhaustive": False,
            "analysis_context": context.to_json(),
        }


@dataclass(frozen=True)
class FactorMatroidCaseVerification:
    valid: bool
    factor_total_ranks: tuple[int, int, int]
    flattening_compatible: bool
    brent_compatible: bool
    global_case_exhaustion_proved: bool = False


def encode_factor_matroid_case(
    case_id: str,
    source: Decomposition,
    *,
    ground_labels: Sequence[str] | None = None,
) -> FactorMatroidCaseRecord:
    canonical = _canonical_u2_source(source, exact_rank=7)
    _case_id(case_id)
    try:
        labels = _canonical_ground_labels(ground_labels)
        triple = factor_matroid_triple(canonical, ground_labels=labels)
    except (IntrinsicError, ValueError) as exc:
        raise ClassificationError(str(exc)) from exc
    totals = tuple(factor.total_rank for factor in triple.factors)
    target = matrix_multiplication_target(U2_FORMAT, canonical.space.ring)
    return FactorMatroidCaseRecord(
        case_id,
        canonical,
        labels,
        triple,
        totals,  # type: ignore[arg-type]
        totals == (4, 4, 4),
        check_brent(canonical, target).valid,
    )


def verify_factor_matroid_case(
    record: FactorMatroidCaseRecord,
) -> FactorMatroidCaseVerification:
    if type(record) is not FactorMatroidCaseRecord:
        raise ClassificationError("case verifier requires the exact record type")
    try:
        source = _canonical_u2_source(record.source, exact_rank=7)
        case_id = _case_id(record.case_id)
        if (type(record.ground_labels) is not tuple
                or type(record.factor_total_ranks) is not tuple
                or len(record.factor_total_ranks) != 3
                or any(type(value) is not int for value in record.factor_total_ranks)
                or type(record.flattening_compatible) is not bool
                or type(record.brent_compatible) is not bool
                or type(record.scope) is not str):
            raise ClassificationError("case verification storage is noncanonical")
        labels = _canonical_ground_labels(record.ground_labels)
        supplied_matroids = _canonical_colored_matroids(
            record.factor_matroids, labels, source.space.ring
        )
        expected = encode_factor_matroid_case(
            case_id, source, ground_labels=labels
        )
        valid = (
            _colored_matroid_key(supplied_matroids)
            == _colored_matroid_key(expected.factor_matroids)
            and record.factor_total_ranks == expected.factor_total_ranks
            and record.flattening_compatible is expected.flattening_compatible
            and record.brent_compatible is expected.brent_compatible
            and record.scope == expected.scope
        )
    except (ClassificationError, TypeError, ValueError, AttributeError):
        return FactorMatroidCaseVerification(False, (0, 0, 0), False, False)
    return FactorMatroidCaseVerification(
        valid,
        expected.factor_total_ranks,
        expected.flattening_compatible,
        expected.brent_compatible,
    )


@dataclass(frozen=True)
class FactorMatroidEnumerationCertificate:
    cases: tuple[FactorMatroidCaseRecord, ...]
    candidate_generation_scope: str
    coverage: ClassificationCoverage

    def __post_init__(self) -> None:
        if (type(self.cases) is not tuple
                or not self.cases
                or len(self.cases) > MAX_U2_CASES
                or any(type(case) is not FactorMatroidCaseRecord for case in self.cases)
                or type(self.coverage) is not ClassificationCoverage
                or self.coverage.exhaustive is not False
                or self.coverage.cases_checked != len(self.cases)):
            raise ClassificationError("factor-matroid enumeration schema is malformed")
        try:
            _generation_scope(self.candidate_generation_scope)
            ids = tuple(_case_id(case.case_id) for case in self.cases)
            sources = tuple(
                _decomposition_key(_canonical_u2_source(case.source, exact_rank=7))
                for case in self.cases
            )
            rings = tuple(source[:2] for source in sources)
            if (len(set(ids)) != len(ids)
                    or len(set(sources)) != len(sources)
                    or len(set(rings)) != 1
                    or not _classification_coverage_is_canonical(self.coverage)):
                raise ClassificationError(
                    "enumeration IDs/sources/field/coverage are not canonical and unique"
                )
        except ClassificationError:
            raise
        except (TypeError, ValueError, AttributeError) as exc:
            raise ClassificationError("enumeration storage is malformed") from exc

    def to_data(self) -> dict[str, object]:
        verification = verify_factor_matroid_enumeration(self)
        if not verification.valid:
            raise ClassificationError(
                "unverified factor-matroid enumeration cannot be serialized"
            )
        ring = _canonical_u2_source(self.cases[0].source, exact_rank=7).space.ring
        context = _classification_context(
            ring,
            rank_kind="exact rank-7 presentations",
            relation_kind="verified bounded supplied enumeration; non-exhaustive",
        )
        return {
            "kind": "bounded_U2_factor_matroid_case_enumeration",
            "candidate_generation_scope": self.candidate_generation_scope,
            "case_count": len(self.cases),
            "cases": [case.to_data() for case in self.cases],
            "coverage": self.coverage.to_data(),
            "exhaustive": False,
            "analysis_context": context.to_json(),
        }


@dataclass(frozen=True)
class EnumerationVerification:
    valid: bool
    case_count: int
    verified_case_count: int
    exhaustive: bool = False


def encode_factor_matroid_enumeration(
    candidates: object,
    *,
    candidate_generation_scope: str,
) -> FactorMatroidEnumerationCertificate:
    scope = _generation_scope(candidate_generation_scope)
    raw = _bounded_items(candidates, MAX_U2_CASES, "factor-matroid candidates")
    if not raw:
        raise ClassificationError("factor-matroid enumeration requires at least one case")
    cases = []
    for item in raw:
        if type(item) is not tuple or len(item) != 2:
            raise ClassificationError("each candidate requires an exact (case_id, source) pair")
        cases.append(encode_factor_matroid_case(item[0], item[1]))  # type: ignore[arg-type]
    ring = cases[0].source.space.ring
    coverage = classification_coverage(ring, 7, cases_checked=len(cases))
    return FactorMatroidEnumerationCertificate(
        tuple(cases), scope, coverage
    )


def verify_factor_matroid_enumeration(
    certificate: FactorMatroidEnumerationCertificate,
) -> EnumerationVerification:
    if type(certificate) is not FactorMatroidEnumerationCertificate:
        raise ClassificationError("enumeration verifier requires the exact certificate type")
    try:
        if (type(certificate.cases) is not tuple
                or not certificate.cases
                or len(certificate.cases) > MAX_U2_CASES
                or any(type(case) is not FactorMatroidCaseRecord
                       for case in certificate.cases)
                or type(certificate.candidate_generation_scope) is not str
                or type(certificate.coverage) is not ClassificationCoverage):
            raise ClassificationError("enumeration verification storage is noncanonical")
        _generation_scope(certificate.candidate_generation_scope)
        sources = tuple(
            _decomposition_key(_canonical_u2_source(case.source, exact_rank=7))
            for case in certificate.cases
        )
        ids = tuple(_case_id(case.case_id) for case in certificate.cases)
        if (len(set(ids)) != len(ids)
                or len(set(sources)) != len(sources)
                or len({source[:2] for source in sources}) != 1):
            raise ClassificationError("enumeration contains duplicate or mixed-field cases")
        results = tuple(verify_factor_matroid_case(case) for case in certificate.cases)
        first_ring = _canonical_u2_source(
            certificate.cases[0].source, exact_rank=7
        ).space.ring
        expected_coverage = classification_coverage(
            first_ring, 7, cases_checked=len(certificate.cases)
        )
        valid = (
            all(result.valid for result in results)
            and _classification_coverage_is_canonical(certificate.coverage)
            and _coverage_key(certificate.coverage) == _coverage_key(expected_coverage)
        )
    except (ClassificationError, TypeError, ValueError, AttributeError):
        return EnumerationVerification(False, 0, 0)
    return EnumerationVerification(valid, len(results), sum(result.valid for result in results))


@dataclass(frozen=True)
class RealizationCircuitEquation:
    factor_index: int
    circuit_mask: int
    ground_indices: tuple[int, ...]
    dependence_coefficients: tuple[Scalar, ...]
    residual_vector: tuple[Scalar, ...]

    def __post_init__(self) -> None:
        if (type(self.factor_index) is not int or not 0 <= self.factor_index < 3
                or type(self.circuit_mask) is not int or self.circuit_mask <= 0
                or type(self.ground_indices) is not tuple
                or not 2 <= len(self.ground_indices) <= 7
                or any(type(index) is not int or not 0 <= index < 7
                       for index in self.ground_indices)
                or tuple(sorted(set(self.ground_indices))) != self.ground_indices
                or self.circuit_mask != sum(1 << index for index in self.ground_indices)
                or type(self.dependence_coefficients) is not tuple
                or len(self.dependence_coefficients) != len(self.ground_indices)
                or any(not _is_exact_scalar(value)
                       for value in self.dependence_coefficients)
                or type(self.residual_vector) is not tuple
                or len(self.residual_vector) != 4
                or any(not _is_exact_scalar(value)
                       for value in self.residual_vector)):
            raise ClassificationError("realization circuit equation schema is malformed")


def _canonical_realization_equation(
    value: object,
    ring: BaseRing,
) -> RealizationCircuitEquation:
    try:
        if (type(value) is not RealizationCircuitEquation
                or type(value.factor_index) is not int
                or type(value.circuit_mask) is not int
                or type(value.ground_indices) is not tuple
                or type(value.dependence_coefficients) is not tuple
                or type(value.residual_vector) is not tuple
                or any(type(index) is not int for index in value.ground_indices)):
            raise ClassificationError("realization equation storage is noncanonical")
        coefficients = tuple(
            _canonical_scalar(scalar, ring, "realization dependence")
            for scalar in value.dependence_coefficients
        )
        residual = tuple(
            _canonical_scalar(scalar, ring, "realization residual")
            for scalar in value.residual_vector
        )
        return RealizationCircuitEquation(
            value.factor_index,
            value.circuit_mask,
            value.ground_indices,
            coefficients,
            residual,
        )
    except ClassificationError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise ClassificationError("realization equation data is malformed") from exc


def _realization_equation_key(
    value: RealizationCircuitEquation,
) -> tuple[object, ...]:
    return (
        value.factor_index,
        value.circuit_mask,
        value.ground_indices,
        value.dependence_coefficients,
        value.residual_vector,
    )


@dataclass(frozen=True)
class RealizationEquationCertificate:
    source: Decomposition
    chart: ProjectiveChart
    equations: tuple[RealizationCircuitEquation, ...]
    scalar_equation_count: int
    scope: str = "single_declared_projective_chart_equations_only"

    def __post_init__(self) -> None:
        canonical = _canonical_u2_source(self.source, exact_rank=7)
        chart = _canonical_chart(self.chart, canonical.space.ring)
        if (type(self.equations) is not tuple
                or len(self.equations) > MAX_U2_REALIZATION_EQUATIONS
                or type(self.scalar_equation_count) is not int
                or self.scalar_equation_count < 0
                or self.scalar_equation_count > 4 * MAX_U2_REALIZATION_EQUATIONS
                or type(self.scope) is not str
                or self.scope != "single_declared_projective_chart_equations_only"):
            raise ClassificationError("realization equation certificate schema is malformed")
        equations = tuple(
            _canonical_realization_equation(value, canonical.space.ring)
            for value in self.equations
        )
        object.__setattr__(self, "source", canonical)
        object.__setattr__(self, "chart", chart)
        object.__setattr__(self, "equations", equations)

    def to_data(self) -> dict[str, object]:
        verification = verify_realization_equations(self)
        if not verification.valid:
            raise ClassificationError(
                "unverified realization equations cannot be serialized"
            )
        context = _classification_context(
            self.source.space.ring,
            rank_kind="exact rank-7 presentation",
            support_locus="one declared nonvanishing projective coordinate chart",
            equivalence_group="none; fixed labeled projective chart",
            relation_kind=(
                "verified circuit-dependence equations in one chart; "
                "not a rigidity certificate"
            ),
        )
        return {
            "kind": "bounded_U2_realization_equations",
            "coefficient_field": self.source.space.ring.label,
            "equation_block_count": len(self.equations),
            "scalar_equation_count": self.scalar_equation_count,
            "scope": self.scope,
            "all_displayed_equations_satisfied": True,
            "projective_rigidity_proved": False,
            "global_realization_classification": GLOBAL_CLASSIFICATION_STATUS,
            "analysis_context": context.to_json(),
        }


@dataclass(frozen=True)
class RealizationEquationVerification:
    valid: bool
    equation_block_count: int
    scalar_equation_count: int
    all_residuals_zero: bool
    projective_rigidity_proved: bool = False


def _normalized_dependence(
    vectors: Sequence[Sequence[Scalar]], ring: BaseRing
) -> tuple[Scalar, ...]:
    basis = nullspace(transpose(vectors), ring)
    if len(basis) != 1:
        raise ClassificationError("a declared circuit lacks its one-dimensional dependence")
    values = list(basis[0])
    pivot = next((value for value in values if not ring.is_zero(value)), None)
    if pivot is None:
        raise ClassificationError("circuit dependence is zero")
    inverse = ring.inverse(pivot)
    return tuple(ring.mul(inverse, value) for value in values)


def _realization_equations(
    source: Decomposition,
    chart: ProjectiveChart,
) -> tuple[RealizationCircuitEquation, ...]:
    fingerprint = projective_fingerprint(source, chart)
    triple = factor_matroid_triple(source, ground_labels=chart.ground_labels)
    ring = source.space.ring
    equations = []
    for factor_index, factor_matroid in enumerate(triple.factors):
        for circuit_mask in factor_matroid.circuits:
            indices = tuple(index for index in range(7) if circuit_mask & (1 << index))
            vectors = tuple(
                fingerprint.normalized_rows[index][factor_index] for index in indices
            )
            coefficients = _normalized_dependence(vectors, ring)
            residual = []
            for coordinate in range(4):
                value = ring.zero
                for coefficient, vector in zip(coefficients, vectors):
                    value = ring.add(value, ring.mul(coefficient, vector[coordinate]))
                residual.append(value)
            equations.append(RealizationCircuitEquation(
                factor_index, circuit_mask, indices, coefficients, tuple(residual)
            ))
    if len(equations) > MAX_U2_REALIZATION_EQUATIONS:
        raise ClassificationError("realization equation count exceeds its hard ceiling")
    return tuple(equations)


def encode_realization_equations(
    source: Decomposition,
    chart: ProjectiveChart | None = None,
) -> RealizationEquationCertificate:
    canonical = _canonical_u2_source(source, exact_rank=7)
    declared = declared_projective_chart(canonical) if chart is None else chart
    declared = _canonical_chart(declared, canonical.space.ring)
    try:
        equations = _realization_equations(canonical, declared)
    except (TypeError, ValueError, AttributeError) as exc:
        raise ClassificationError(str(exc)) from exc
    return RealizationEquationCertificate(
        canonical, declared, equations, 4 * len(equations)
    )


def verify_realization_equations(
    certificate: RealizationEquationCertificate,
) -> RealizationEquationVerification:
    if type(certificate) is not RealizationEquationCertificate:
        raise ClassificationError("realization verifier requires the exact certificate type")
    try:
        source = _canonical_u2_source(certificate.source, exact_rank=7)
        chart = _canonical_chart(certificate.chart, source.space.ring)
        if (type(certificate.equations) is not tuple
                or len(certificate.equations) > MAX_U2_REALIZATION_EQUATIONS
                or type(certificate.scalar_equation_count) is not int
                or type(certificate.scope) is not str):
            raise ClassificationError("realization verification storage is noncanonical")
        equations = tuple(
            _canonical_realization_equation(value, source.space.ring)
            for value in certificate.equations
        )
        expected = encode_realization_equations(source, chart)
        all_zero = all(
            all(source.space.ring.is_zero(value)
                for value in equation.residual_vector)
            for equation in expected.equations
        )
        valid = (
            tuple(_realization_equation_key(value) for value in equations)
            == tuple(_realization_equation_key(value) for value in expected.equations)
            and certificate.scalar_equation_count == expected.scalar_equation_count
            and certificate.scope == expected.scope
            and _chart_key(chart) == _chart_key(expected.chart)
            and all_zero
        )
    except (ClassificationError, TypeError, ValueError, AttributeError):
        return RealizationEquationVerification(False, 0, 0, False)
    return RealizationEquationVerification(
        valid, len(expected.equations), expected.scalar_equation_count, all_zero
    )


EquivalenceWitness = PresentationGaugeWitness | IsotropyEquivalenceWitness


def _canonical_u2_matrix_format(value: object, label: str) -> MatrixFormat:
    if (type(value) is not MatrixFormat
            or type(value.m) is not int
            or type(value.n) is not int
            or type(value.p) is not int
            or (value.m, value.n, value.p) != (2, 2, 2)):
        raise ClassificationError(f"{label} requires canonical <2,2,2> storage")
    return U2_FORMAT


def _canonical_action_matrix(
    value: object,
    size: int,
    ring: BaseRing,
    label: str,
) -> tuple[tuple[Scalar, ...], ...]:
    if (type(value) is not tuple
            or len(value) != size
            or any(type(row) is not tuple or len(row) != size for row in value)):
        raise ClassificationError(f"{label} matrix storage is noncanonical")
    return tuple(
        tuple(_canonical_scalar(scalar, ring, label) for scalar in row)
        for row in value
    )


def _canonical_residual_witness(
    value: object,
    source: Decomposition,
    target: Decomposition,
) -> EquivalenceWitness:
    ring = source.space.ring
    try:
        if type(value) is PresentationGaugeWitness:
            witness_source = _canonical_u2_source(
                value.source, exact_rank=source.slot_count
            )
            witness_target = _canonical_u2_source(
                value.target, exact_rank=source.slot_count
            )
            if type(value.gauge) is not GaugeWitness:
                raise ClassificationError("presentation gauge storage is noncanonical")
            gauge_ring = _require_field(value.gauge.ring)
            if (_ring_key(gauge_ring) != _ring_key(ring)
                    or type(value.gauge.scales) is not tuple
                    or len(value.gauge.scales) != source.slot_count):
                raise ClassificationError("presentation gauge uses a different domain")
            scales = []
            for pair in value.gauge.scales:
                if type(pair) is not tuple or len(pair) != 2:
                    raise ClassificationError("presentation gauge scales are noncanonical")
                scales.append(tuple(
                    _canonical_scalar(scalar, ring, "presentation gauge")
                    for scalar in pair
                ))
            gauge = GaugeWitness(ring, tuple(scales))  # type: ignore[arg-type]
            canonical: EquivalenceWitness = PresentationGaugeWitness(
                witness_source, witness_target, gauge
            )
        elif type(value) is IsotropyEquivalenceWitness:
            witness_source = _canonical_u2_source(
                value.source, exact_rank=source.slot_count
            )
            witness_target = _canonical_u2_source(
                value.target, exact_rank=source.slot_count
            )
            distinguished = _canonical_u2_tensor(
                value.distinguished_tensor, ring, "isotropy distinguished"
            )
            if type(value.action) is SandwichWitness:
                _canonical_u2_matrix_format(
                    value.action.matrix_format, "sandwich witness"
                )
                action_ring = _require_field(value.action.ring)
                if _ring_key(action_ring) != _ring_key(ring):
                    raise ClassificationError("sandwich witness uses a different field")
                action = SandwichWitness(
                    U2_FORMAT,
                    ring,
                    _canonical_action_matrix(value.action.P, 2, ring, "sandwich P"),
                    _canonical_action_matrix(value.action.Q, 2, ring, "sandwich Q"),
                    _canonical_action_matrix(value.action.R, 2, ring, "sandwich R"),
                )
            elif type(value.action) is FactorSymmetryWitness:
                _canonical_u2_matrix_format(
                    value.action.matrix_format, "factor-symmetry witness"
                )
                if (type(value.action.rotation) is not int
                        or not 0 <= value.action.rotation < 3
                        or type(value.action.reflected) is not bool):
                    raise ClassificationError(
                        "factor-symmetry witness storage is noncanonical"
                    )
                action = FactorSymmetryWitness(
                    U2_FORMAT, value.action.rotation, value.action.reflected
                )
            else:
                raise ClassificationError("isotropy action storage is noncanonical")
            canonical = IsotropyEquivalenceWitness(
                witness_source, witness_target, distinguished, action
            )
        else:
            raise ClassificationError("residual equivalence witness type is unsupported")
        if (_decomposition_key(canonical.source) != _decomposition_key(source)
                or _decomposition_key(canonical.target) != _decomposition_key(target)):
            raise ClassificationError(
                "residual witness endpoints differ from the certificate endpoints"
            )
        return canonical
    except ClassificationError:
        raise
    except (EquivalenceError, RelationError, TypeError, ValueError, AttributeError) as exc:
        raise ClassificationError("residual witness data is malformed") from exc


def _residual_witness_key(value: EquivalenceWitness) -> tuple[object, ...]:
    if type(value) is PresentationGaugeWitness:
        return (
            value.relation_kind,
            _decomposition_key(value.source),
            _decomposition_key(value.target),
            _ring_key(value.gauge.ring),
            value.gauge.scales,
        )
    action = value.action
    if type(action) is SandwichWitness:
        action_key: tuple[object, ...] = (
            "sandwich", _ring_key(action.ring), action.P, action.Q, action.R,
        )
    else:
        action_key = ("factor_symmetry", action.rotation, action.reflected)
    return (
        value.relation_kind,
        _decomposition_key(value.source),
        _decomposition_key(value.target),
        _tensor_key(value.distinguished_tensor),
        action_key,
    )


def _residual_equivalence_group(value: EquivalenceWitness) -> str:
    if type(value) is PresentationGaugeWitness:
        return "K* per-slot presentation gauge with fixed slot order"
    if type(value.action) is SandwichWitness:
        return "declared GL2^3 matrix-multiplication sandwich target isotropy"
    return "declared square cyclic/transpose factor-symmetry target isotropy"


def _presentation_residual(
    left: Decomposition,
    right: Decomposition,
) -> tuple[Scalar, ...]:
    if left.space != right.space or left.slot_count != right.slot_count:
        raise ClassificationError("presentation residual endpoints have different types")
    ring = left.space.ring
    return tuple(
        ring.sub(left.terms[slot].factors[factor][coordinate],
                 right.terms[slot].factors[factor][coordinate])
        for slot in range(left.slot_count)
        for factor in range(3)
        for coordinate in range(4)
    )


@dataclass(frozen=True)
class ResidualEquivalenceCertificate:
    source: Decomposition
    target: Decomposition
    witness: EquivalenceWitness
    witness_kind: str
    residual_vector: tuple[Scalar, ...]
    scope: str = "one_declared_strict_equivalence_witness_only"

    def __post_init__(self) -> None:
        source = _canonical_u2_source(self.source)
        target = _canonical_u2_source(self.target, exact_rank=source.slot_count)
        witness = _canonical_residual_witness(self.witness, source, target)
        if (type(self.witness_kind) is not str
                or self.witness_kind not in
                {"presentation_gauge_equivalence", "isotropy_equivalence"}
                or type(self.residual_vector) is not tuple
                or len(self.residual_vector) != source.slot_count * 12
                or type(self.scope) is not str
                or self.scope != "one_declared_strict_equivalence_witness_only"):
            raise ClassificationError("residual-equivalence certificate schema is malformed")
        residual = tuple(
            _canonical_scalar(value, source.space.ring, "equivalence residual")
            for value in self.residual_vector
        )
        object.__setattr__(self, "source", source)
        object.__setattr__(self, "target", target)
        object.__setattr__(self, "witness", witness)
        object.__setattr__(self, "residual_vector", residual)

    def to_data(self) -> dict[str, object]:
        verification = verify_residual_equivalence(self)
        if not verification.valid:
            raise ClassificationError(
                "unverified residual equivalence cannot be serialized"
            )
        context = _classification_context(
            self.source.space.ring,
            rank_kind=f"exact rank-{self.source.slot_count} presentations",
            equivalence_group=_residual_equivalence_group(self.witness),
            relation_kind=self.witness_kind,
        )
        return {
            "kind": "exact_U2_residual_equivalence_certificate",
            "witness_kind": self.witness_kind,
            "residual_zero": all(self.source.space.ring.is_zero(value)
                                 for value in self.residual_vector),
            "scope": self.scope,
            "residual_equivalence_search_exhaustive": False,
            "analysis_context": context.to_json(),
        }


@dataclass(frozen=True)
class ResidualEquivalenceVerification:
    valid: bool
    residual_zero: bool
    witness_reapplied: bool
    residual_search_exhaustive: bool = False


def encode_residual_equivalence(
    source: Decomposition,
    target: Decomposition,
    witness: EquivalenceWitness,
) -> ResidualEquivalenceCertificate:
    canonical_source = _canonical_u2_source(source)
    canonical_target = _canonical_u2_source(target, exact_rank=canonical_source.slot_count)
    canonical_witness = _canonical_residual_witness(
        witness, canonical_source, canonical_target
    )
    try:
        image = _canonical_u2_source(
            apply_equivalence_witness(canonical_source, canonical_witness),
            exact_rank=canonical_source.slot_count,
        )
    except (TypeError, ValueError, AttributeError) as exc:
        raise ClassificationError(str(exc)) from exc
    residual = _presentation_residual(image, canonical_target)
    if any(not image.space.ring.is_zero(value) for value in residual):
        raise ClassificationError("declared residual equivalence has nonzero residual")
    return ResidualEquivalenceCertificate(
        canonical_source,
        canonical_target,
        canonical_witness,
        canonical_witness.relation_kind,
        residual,
    )


def verify_residual_equivalence(
    certificate: ResidualEquivalenceCertificate,
) -> ResidualEquivalenceVerification:
    if type(certificate) is not ResidualEquivalenceCertificate:
        raise ClassificationError("residual verifier requires the exact certificate type")
    try:
        source = _canonical_u2_source(certificate.source)
        target = _canonical_u2_source(
            certificate.target, exact_rank=source.slot_count
        )
        witness = _canonical_residual_witness(
            certificate.witness, source, target
        )
        if (type(certificate.witness_kind) is not str
                or type(certificate.residual_vector) is not tuple
                or len(certificate.residual_vector) != source.slot_count * 12
                or type(certificate.scope) is not str):
            raise ClassificationError("residual verification storage is noncanonical")
        residual = tuple(
            _canonical_scalar(value, source.space.ring, "equivalence residual")
            for value in certificate.residual_vector
        )
        expected = encode_residual_equivalence(
            source, target, witness
        )
    except (ClassificationError, TypeError, ValueError, AttributeError):
        return ResidualEquivalenceVerification(False, False, False)
    residual_zero = all(
        expected.source.space.ring.is_zero(value) for value in expected.residual_vector
    )
    return ResidualEquivalenceVerification(
        certificate.witness_kind == expected.witness_kind
        and residual == expected.residual_vector
        and _residual_witness_key(witness) == _residual_witness_key(expected.witness)
        and certificate.scope == expected.scope
        and residual_zero,
        residual_zero,
        True,
    )


def _scalar_system(
    source: Decomposition,
    chart: ProjectiveChart,
) -> tuple[tuple[tuple[Scalar, ...], ...], tuple[Scalar, ...]]:
    fingerprint = projective_fingerprint(source, chart)
    ring = source.space.ring
    target = matrix_multiplication_target(U2_FORMAT, ring).tensor
    rows = []
    right = []
    for coordinate in product(range(4), repeat=3):
        row = []
        for term in fingerprint.normalized_rows:
            value = ring.one
            for factor in range(3):
                value = ring.mul(value, term[factor][coordinate[factor]])
            row.append(value)
        rows.append(tuple(row))
        right.append(target.coefficient(coordinate))
    if len(rows) * source.slot_count > MAX_U2_SCALAR_CELLS:
        raise ClassificationError("Brent-scalar system exceeds its hard cell ceiling")
    return tuple(rows), tuple(right)


def _solve_field_system(
    matrix: Sequence[Sequence[Scalar]],
    right: Sequence[Scalar],
    ring: BaseRing,
) -> tuple[tuple[Scalar, ...] | None, int, int]:
    coefficient_rank = rank(matrix, ring)
    augmented = tuple(tuple(row) + (value,) for row, value in zip(matrix, right))
    augmented_rank = rank(augmented, ring)
    if coefficient_rank != augmented_rank:
        return None, coefficient_rank, augmented_rank
    columns = len(matrix[0]) if matrix else 0
    rows = [list(row) + [value] for row, value in zip(matrix, right)]
    pivot_columns: list[int] = []
    pivot_row = 0
    for column in range(columns):
        selected = next(
            (index for index in range(pivot_row, len(rows))
             if not ring.is_zero(rows[index][column])),
            None,
        )
        if selected is None:
            continue
        rows[pivot_row], rows[selected] = rows[selected], rows[pivot_row]
        inverse = ring.inverse(rows[pivot_row][column])
        rows[pivot_row] = [ring.mul(inverse, value) for value in rows[pivot_row]]
        for index in range(len(rows)):
            if index == pivot_row or ring.is_zero(rows[index][column]):
                continue
            scale = rows[index][column]
            rows[index] = [
                ring.sub(value, ring.mul(scale, pivot_value))
                for value, pivot_value in zip(rows[index], rows[pivot_row])
            ]
        pivot_columns.append(column)
        pivot_row += 1
        if pivot_row == len(rows):
            break
    solution = [ring.zero] * columns
    for index, column in enumerate(pivot_columns):
        solution[column] = rows[index][-1]
    return tuple(solution), coefficient_rank, augmented_rank


def _scalar_projective_compatibility_status(
    affine_consistent: bool,
    solution_unique: bool,
    recovered_weights_all_nonzero: bool,
) -> str:
    if not affine_consistent:
        return "incompatible_no_affine_solution"
    if not solution_unique:
        return "inconclusive_nonunique_affine_family"
    if not recovered_weights_all_nonzero:
        return "incompatible_unique_solution_has_zero_weight"
    return "compatible_unique_nonzero_weights"


@dataclass(frozen=True)
class BrentScalarCompatibilityCertificate:
    source: Decomposition
    chart: ProjectiveChart
    solution: tuple[Scalar, ...] | None
    coefficient_rank: int
    augmented_rank: int
    affine_consistent: bool
    recovered_weights_all_nonzero: bool
    compatible: bool
    solution_unique: bool
    scope: str = "fixed_projective_realization_scalar_system_only"

    def __post_init__(self) -> None:
        canonical = _canonical_u2_source(self.source, exact_rank=7)
        chart = _canonical_chart(self.chart, canonical.space.ring)
        if (self.solution is not None and type(self.solution) is not tuple
                or self.solution is not None and len(self.solution) != 7
                or type(self.coefficient_rank) is not int
                or type(self.augmented_rank) is not int
                or not 0 <= self.coefficient_rank <= 7
                or not 0 <= self.augmented_rank <= 8
                or type(self.affine_consistent) is not bool
                or type(self.recovered_weights_all_nonzero) is not bool
                or type(self.compatible) is not bool
                or type(self.solution_unique) is not bool
                or type(self.scope) is not str
                or self.scope != "fixed_projective_realization_scalar_system_only"):
            raise ClassificationError("Brent-scalar certificate schema is malformed")
        ring = canonical.space.ring
        normalized_solution = (
            None if self.solution is None
            else tuple(
                _canonical_scalar(value, ring, "Brent-scalar solution")
                for value in self.solution
            )
        )
        object.__setattr__(self, "source", canonical)
        object.__setattr__(self, "chart", chart)
        object.__setattr__(self, "solution", normalized_solution)

    def to_data(self) -> dict[str, object]:
        verification = verify_brent_scalar_compatibility(self)
        if not verification.valid:
            raise ClassificationError(
                "unverified Brent-scalar result cannot be serialized"
            )
        context = _classification_context(
            self.source.space.ring,
            rank_kind="exact rank-7 projective presentation with recovered weights",
            support_locus="one fixed normalized projective coordinate chart",
            equivalence_group="fixed chart; K* requires every recovered slot weight nonzero",
            relation_kind=(
                "fixed-chart affine scalar consistency and nonzero-weight "
                "projective compatibility"
            ),
        )
        projective_status = _scalar_projective_compatibility_status(
            self.affine_consistent,
            self.solution_unique,
            self.recovered_weights_all_nonzero,
        )
        return {
            "kind": "exact_U2_Brent_scalar_compatibility",
            "coefficient_field": self.source.space.ring.label,
            "coefficient_rank": self.coefficient_rank,
            "augmented_rank": self.augmented_rank,
            "affine_consistent": self.affine_consistent,
            "recovered_weights_all_nonzero": self.recovered_weights_all_nonzero,
            "compatible": self.compatible,
            "projective_compatibility_status": projective_status,
            "nonunique_affine_family_inconclusive": (
                projective_status == "inconclusive_nonunique_affine_family"
            ),
            "solution_unique": self.solution_unique,
            "scope": self.scope,
            "realization_classification_proved": False,
            "analysis_context": context.to_json(),
        }


@dataclass(frozen=True)
class BrentScalarVerification:
    valid: bool
    affine_consistent: bool
    recovered_weights_all_nonzero: bool
    compatible: bool
    solution_verified: bool
    coefficient_rank: int
    augmented_rank: int
    global_scalar_classification_proved: bool = False


def encode_brent_scalar_compatibility(
    source: Decomposition,
    chart: ProjectiveChart | None = None,
) -> BrentScalarCompatibilityCertificate:
    canonical = _canonical_u2_source(source, exact_rank=7)
    declared = declared_projective_chart(canonical) if chart is None else chart
    declared = _canonical_chart(declared, canonical.space.ring)
    try:
        matrix, right = _scalar_system(canonical, declared)
        solution, coefficient_rank, augmented_rank = _solve_field_system(
            matrix, right, canonical.space.ring
        )
    except (TypeError, ValueError, AttributeError) as exc:
        raise ClassificationError(str(exc)) from exc
    affine_consistent = solution is not None
    recovered_weights_all_nonzero = (
        solution is not None
        and all(not canonical.space.ring.is_zero(value) for value in solution)
    )
    solution_unique = (
        affine_consistent and coefficient_rank == canonical.slot_count
    )
    compatible = (
        affine_consistent
        and solution_unique
        and recovered_weights_all_nonzero
    )
    return BrentScalarCompatibilityCertificate(
        canonical,
        declared,
        solution,
        coefficient_rank,
        augmented_rank,
        affine_consistent,
        recovered_weights_all_nonzero,
        compatible,
        solution_unique,
    )


def verify_brent_scalar_compatibility(
    certificate: BrentScalarCompatibilityCertificate,
) -> BrentScalarVerification:
    if type(certificate) is not BrentScalarCompatibilityCertificate:
        raise ClassificationError("Brent-scalar verifier requires the exact certificate type")
    try:
        source = _canonical_u2_source(certificate.source, exact_rank=7)
        chart = _canonical_chart(certificate.chart, source.space.ring)
        if (certificate.solution is not None and type(certificate.solution) is not tuple
                or certificate.solution is not None and len(certificate.solution) != 7
                or type(certificate.coefficient_rank) is not int
                or type(certificate.augmented_rank) is not int
                or type(certificate.affine_consistent) is not bool
                or type(certificate.recovered_weights_all_nonzero) is not bool
                or type(certificate.compatible) is not bool
                or type(certificate.solution_unique) is not bool
                or type(certificate.scope) is not str):
            raise ClassificationError("Brent-scalar verification storage is noncanonical")
        supplied_solution = (
            None if certificate.solution is None
            else tuple(
                _canonical_scalar(value, source.space.ring, "Brent-scalar solution")
                for value in certificate.solution
            )
        )
        expected = encode_brent_scalar_compatibility(source, chart)
        solution_verified = expected.solution is not None
        if expected.solution is not None:
            matrix, right = _scalar_system(expected.source, expected.chart)
            ring = expected.source.space.ring
            solution_verified = True
            for row, target in zip(matrix, right):
                value = ring.zero
                for coefficient, scalar in zip(row, expected.solution):
                    value = ring.add(value, ring.mul(coefficient, scalar))
                if not ring.is_zero(ring.sub(value, target)):
                    solution_verified = False
                    break
        valid = (
            supplied_solution == expected.solution
            and certificate.coefficient_rank == expected.coefficient_rank
            and certificate.augmented_rank == expected.augmented_rank
            and certificate.affine_consistent is expected.affine_consistent
            and (
                certificate.recovered_weights_all_nonzero
                is expected.recovered_weights_all_nonzero
            )
            and certificate.compatible is expected.compatible
            and certificate.solution_unique is expected.solution_unique
            and certificate.scope == expected.scope
            and (not expected.affine_consistent or solution_verified)
        )
    except (ClassificationError, TypeError, ValueError, AttributeError):
        return BrentScalarVerification(False, False, False, False, False, 0, 0)
    return BrentScalarVerification(
        valid,
        expected.affine_consistent,
        expected.recovered_weights_all_nonzero,
        expected.compatible,
        solution_verified,
        expected.coefficient_rank,
        expected.augmented_rank,
    )


@dataclass(frozen=True)
class FirstOrderRigidityRecord:
    coefficient_field: str
    equation_count: int
    variable_count: int
    jacobian_rank: int
    jacobian_nullity: int
    orbit_tangent_rank: int
    stabilizer_dimension: int
    quotient_tangent_dimension: int
    status: str = "EXP_exact_first_order_evidence"
    global_rigidity_proved: bool = False

    def __post_init__(self) -> None:
        values = (
            self.equation_count, self.variable_count, self.jacobian_rank,
            self.jacobian_nullity, self.orbit_tangent_rank,
            self.stabilizer_dimension, self.quotient_tangent_dimension,
        )
        if (type(self.coefficient_field) is not str
                or self.coefficient_field != Q.label
                or any(type(value) is not int or value < 0 for value in values)
                or type(self.status) is not str
                or self.status != "EXP_exact_first_order_evidence"
                or type(self.global_rigidity_proved) is not bool
                or self.global_rigidity_proved is not False):
            raise ClassificationError("first-order rigidity record is malformed")

    def to_data(self) -> dict[str, object]:
        if not verify_strassen_first_order_rigidity(self):
            raise ClassificationError(
                "unverified first-order record cannot be serialized"
            )
        context = _classification_context(
            Q,
            rank_kind="exact rank-7 presentation",
            equivalence_group=(
                "infinitesimal K* per-term gauge plus GL2^3 sandwich tangent "
                "action at the fixed Strassen presentation"
            ),
            relation_kind=(
                "exact first-order tangent-complex experiment; "
                "no local or global rigidity claim"
            ),
        )
        return {
            "kind": "Strassen_exact_first_order_record",
            "coefficient_field": self.coefficient_field,
            "equation_count": self.equation_count,
            "variable_count": self.variable_count,
            "jacobian_rank": self.jacobian_rank,
            "jacobian_nullity": self.jacobian_nullity,
            "orbit_tangent_rank": self.orbit_tangent_rank,
            "stabilizer_dimension": self.stabilizer_dimension,
            "quotient_tangent_dimension": self.quotient_tangent_dimension,
            "status": self.status,
            "local_or_global_dimension_inferred": False,
            "global_rigidity_proved": False,
            "analysis_context": context.to_json(),
        }


def strassen_first_order_rigidity_record() -> FirstOrderRigidityRecord:
    report = tangent_complex_report(strassen_decomposition(Q), U2_FORMAT)
    return FirstOrderRigidityRecord(
        Q.label,
        report.jacobian.equation_count,
        report.jacobian.variable_count,
        report.jacobian.coefficient_rank,
        report.jacobian.nullity,
        report.orbit_tangents.tangent_rank,
        report.stabilizer.dimension,
        report.first_order_quotient_dimension,
    )


def verify_strassen_first_order_rigidity(
    record: FirstOrderRigidityRecord,
) -> bool:
    if type(record) is not FirstOrderRigidityRecord:
        raise ClassificationError("first-order verifier requires the exact record type")
    try:
        values = (
            record.equation_count,
            record.variable_count,
            record.jacobian_rank,
            record.jacobian_nullity,
            record.orbit_tangent_rank,
            record.stabilizer_dimension,
            record.quotient_tangent_dimension,
        )
        if (type(record.coefficient_field) is not str
                or any(type(value) is not int for value in values)
                or type(record.status) is not str
                or type(record.global_rigidity_proved) is not bool):
            return False
        expected = strassen_first_order_rigidity_record()
        return (
            record.coefficient_field == expected.coefficient_field
            and values == (
                expected.equation_count,
                expected.variable_count,
                expected.jacobian_rank,
                expected.jacobian_nullity,
                expected.orbit_tangent_rank,
                expected.stabilizer_dimension,
                expected.quotient_tangent_dimension,
            )
            and record.status == expected.status
            and record.global_rigidity_proved is expected.global_rigidity_proved
        )
    except (TypeError, ValueError, AttributeError):
        return False


__all__ = [
    "BrentScalarCompatibilityCertificate", "BrentScalarVerification",
    "CLASSIFICATION_SCOPE", "ClassificationCoverage", "ClassificationError",
    "EnumerationVerification", "FactorMatroidCaseRecord",
    "FactorMatroidCaseVerification", "FactorMatroidEnumerationCertificate",
    "FirstOrderRigidityRecord", "GLOBAL_CLASSIFICATION_STATUS",
    "MAX_CLASSIFICATION_METADATA_LENGTH", "MAX_U2_CASES",
    "MAX_U2_CLASSIFICATION_RANK",
    "MAX_U2_REALIZATION_EQUATIONS", "MAX_U2_SCALAR_CELLS",
    "RealizationCircuitEquation", "RealizationEquationCertificate",
    "RealizationEquationVerification", "ResidualEquivalenceCertificate",
    "ResidualEquivalenceVerification", "U2_FORMAT",
    "classification_coverage", "encode_brent_scalar_compatibility",
    "encode_factor_matroid_case", "encode_factor_matroid_enumeration",
    "encode_realization_equations", "encode_residual_equivalence",
    "strassen_first_order_rigidity_record", "verify_brent_scalar_compatibility",
    "verify_factor_matroid_case", "verify_factor_matroid_enumeration",
    "verify_realization_equations", "verify_residual_equivalence",
    "verify_strassen_first_order_rigidity",
]
