"""Certified sparse first-order tangent computations for rank-23 ``<3,3,3>``.

This module is deliberately separate from :mod:`deformation`: the Phase-3
dense implementation keeps its small-system ceilings, while this path stores
the 729-by-621 Brent Jacobian by sorted nonzero rows and performs bounded exact
or finite-field sparse elimination.

The characteristic-zero rank certificate has two independently checkable
halves: a nonsingular minor modulo a named prime (a rank lower bound over Q)
and a canonical exact rational right-kernel basis (a rank upper bound).  A
reported rational rank is emitted only when the two bounds agree.  Modular
reports remain explicitly scoped to their named ``GF(p)`` and make no
characteristic-zero inference.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import hashlib
import json
from typing import Iterable, Sequence

from brent import check_brent, matrix_multiplication_target
from exact_linalg import (
    BaseRing,
    ExactArithmeticError,
    Q,
    Scalar,
    matrix_multiply,
    transpose,
)
from tensor_scheme import (
    AnalysisContext,
    Decomposition,
    FactorSpace,
    MatrixFormat,
    RankOneTerm,
    TensorSpace,
    TensorTypeError,
    matrix_to_vector,
    vector_to_matrix,
)


N3_FORMAT = MatrixFormat(3, 3, 3)
N3_SLOT_COUNT = 23
N3_FACTOR_DIMENSION = 9
N3_EQUATION_COUNT = 729
N3_VARIABLE_COUNT = 621
N3_ACTION_PARAMETER_COUNT = 73

# These are hard ceilings, not estimates.  The elimination tracker checks a
# proposed update before applying it.  They are intentionally generous enough
# for the pinned integral schemes but small enough to rule out silent growth.
MAX_N3_JACOBIAN_NNZ = 20_000
MAX_N3_ECHELON_NNZ = 250_000
MAX_N3_ROW_UPDATES = 12_000_000
MAX_N3_SCALAR_UPDATES = 160_000_000
MAX_N3_SCALAR_BIT_LENGTH = 4096
MAX_N3_DEPENDENCY_VECTORS = 128
MAX_N3_DEPENDENCY_NNZ = 100_000
MAX_N3_DEPENDENCY_BIT_LENGTH = 4096
MAX_N3_ACTION_NNZ = 30_000
MAX_N3_WITNESS_INDICES = N3_VARIABLE_COUNT
MAX_N3_SCHEME_NAME_LENGTH = 160

DEFAULT_CERTIFICATE_PRIMES = (1_000_003, 1_000_033, 1_000_037, 1_000_081)
SPARSE_JACOBIAN_CONSTRUCTION = (
    "sorted_sparse_direct_symbolic_partials_of_all_Brent_coefficients"
)
SPARSE_ACTION_SCOPE = "term_gauge_plus_three_sandwich_Lie_factors"
FIRST_ORDER_WARNING = (
    "Kernel modulo the declared infinitesimal action is first-order data only; "
    "it is not a local, coarse, component, smoothness, or global claim."
)

SparseEntry = tuple[int, Scalar]
SparseRow = tuple[SparseEntry, ...]
SparseVector = SparseRow


class N3SparseTangentError(ValueError):
    """Malformed, unsupported, or resource-exceeding sparse tangent data."""


# Short alias retained for callers that do not encode the matrix size in names.
SparseTangentError = N3SparseTangentError


def _exact_nonnegative_int(value: object, label: str) -> int:
    if type(value) is not int or value < 0:
        raise N3SparseTangentError(f"{label} must be a nonnegative exact integer")
    return value


def _exact_positive_int(value: object, label: str) -> int:
    result = _exact_nonnegative_int(value, label)
    if result == 0:
        raise N3SparseTangentError(f"{label} must be positive")
    return result


def _strict_ring(ring: object, operation: str) -> BaseRing:
    if type(ring) is not BaseRing:
        raise N3SparseTangentError(f"{operation} requires an exact BaseRing")
    if ring.kind not in {"Z", "Q", "GF"}:
        raise N3SparseTangentError(f"{operation} has an unsupported coefficient ring")
    try:
        rebuilt = BaseRing(ring.kind, ring.modulus)
    except (ExactArithmeticError, TypeError, ValueError) as exc:
        raise N3SparseTangentError(f"{operation} has a malformed coefficient ring") from exc
    if rebuilt.kind != ring.kind or rebuilt.modulus != ring.modulus:
        raise N3SparseTangentError(f"{operation} has a noncanonical coefficient ring")
    return rebuilt


def _strict_n3_format(matrix_format: object, operation: str) -> MatrixFormat:
    if type(matrix_format) is not MatrixFormat:
        raise N3SparseTangentError(f"{operation} requires an exact MatrixFormat")
    if (type(matrix_format.m) is not int or type(matrix_format.n) is not int
            or type(matrix_format.p) is not int
            or (matrix_format.m, matrix_format.n, matrix_format.p) != (3, 3, 3)):
        raise N3SparseTangentError(f"{operation} is restricted to canonical <3,3,3>")
    return N3_FORMAT


def _strict_scalar(value: object, ring: BaseRing, label: str) -> Scalar:
    if ring.kind == "Q":
        if type(value) is not Fraction:
            raise N3SparseTangentError(f"{label} must be a canonical Fraction over Q")
        if value.denominator <= 0:
            raise N3SparseTangentError(f"{label} has a noncanonical denominator")
        return value
    if type(value) is not int:
        raise N3SparseTangentError(f"{label} must be a canonical integer residue")
    if ring.kind == "GF":
        modulus = ring.modulus
        if type(modulus) is not int or not 0 <= value < modulus:
            raise N3SparseTangentError(f"{label} is outside the canonical residue range")
    return value


def _same_factor_space(left: FactorSpace, right: FactorSpace) -> bool:
    return left.name == right.name and left.basis == right.basis


def _same_tensor_space_storage(left: object, right: TensorSpace) -> bool:
    """Compare only after rejecting equality hooks and noncanonical storage."""

    if type(left) is not TensorSpace:
        return False
    if (type(left.ring) is not BaseRing
            or type(left.ring.kind) is not str
            or (left.ring.modulus is not None and type(left.ring.modulus) is not int)
            or type(left.name) is not str) \
            or type(left.factors) is not tuple or len(left.factors) != 3:
        return False
    if (left.ring.kind, left.ring.modulus, left.name) != (
        right.ring.kind,
        right.ring.modulus,
        right.name,
    ):
        return False
    for supplied, expected in zip(left.factors, right.factors):
        if (type(supplied) is not FactorSpace
                or type(supplied.name) is not str
                or type(supplied.basis) is not tuple
                or any(type(label) is not str for label in supplied.basis)
                or not _same_factor_space(supplied, expected)):
            return False
    return True


def _canonical_n3_source(
    decomposition: object,
    matrix_format: object,
    operation: str,
    *,
    allowed_rings: frozenset[str] = frozenset({"Z", "Q", "GF"}),
) -> Decomposition:
    """Reject subclasses/forged storage, rebuild, and verify all Brent equations."""

    fmt = _strict_n3_format(matrix_format, operation)
    if type(decomposition) is not Decomposition:
        raise N3SparseTangentError(f"{operation} requires an exact Decomposition")
    if type(decomposition.space) is not TensorSpace:
        raise N3SparseTangentError(f"{operation} source has a forged TensorSpace")
    source_space = decomposition.space
    ring = _strict_ring(source_space.ring, operation)
    if ring.kind not in allowed_rings:
        allowed = ", ".join(sorted(allowed_rings))
        raise N3SparseTangentError(f"{operation} requires one of {allowed}")
    if type(source_space.name) is not str or not source_space.name.strip():
        raise N3SparseTangentError(f"{operation} source has a malformed space name")
    if type(source_space.factors) is not tuple or len(source_space.factors) != 3:
        raise N3SparseTangentError(f"{operation} source has forged factor storage")
    expected_space = fmt.tensor_space(ring)
    for index, (factor, expected) in enumerate(
        zip(source_space.factors, expected_space.factors)
    ):
        if type(factor) is not FactorSpace:
            raise N3SparseTangentError(f"{operation} factor {index} is not exact")
        if type(factor.name) is not str or type(factor.basis) is not tuple:
            raise N3SparseTangentError(f"{operation} factor {index} storage is forged")
        if any(type(label) is not str for label in factor.basis):
            raise N3SparseTangentError(f"{operation} factor {index} labels are malformed")
        if not _same_factor_space(factor, expected):
            raise N3SparseTangentError(f"{operation} source is not the canonical N3 space")
    if source_space.name != expected_space.name:
        raise N3SparseTangentError(f"{operation} source has a noncanonical space name")
    if type(decomposition.terms) is not tuple or len(decomposition.terms) != N3_SLOT_COUNT:
        raise N3SparseTangentError(
            f"{operation} requires exactly {N3_SLOT_COUNT} ordered nonzero slots"
        )
    rebuilt_terms: list[RankOneTerm] = []
    for term_index, term in enumerate(decomposition.terms):
        if (type(term) is not RankOneTerm
                or not _same_tensor_space_storage(term.space, source_space)):
            raise N3SparseTangentError(
                f"{operation} term {term_index} is forged or points to another space"
            )
        if type(term.factors) is not tuple or len(term.factors) != 3:
            raise N3SparseTangentError(f"{operation} term {term_index} storage is forged")
        normalized_factors: list[tuple[Scalar, ...]] = []
        for factor_index, factor in enumerate(term.factors):
            if type(factor) is not tuple or len(factor) != N3_FACTOR_DIMENSION:
                raise N3SparseTangentError(
                    f"{operation} term {term_index} factor {factor_index} has wrong storage"
                )
            normalized_factors.append(tuple(
                _strict_scalar(
                    value,
                    ring,
                    f"{operation} term {term_index} factor {factor_index} coefficient",
                )
                for value in factor
            ))
        try:
            rebuilt_terms.append(RankOneTerm(expected_space, tuple(normalized_factors)))
        except (TensorTypeError, ExactArithmeticError, TypeError, ValueError) as exc:
            raise N3SparseTangentError(f"{operation} source term is malformed") from exc
    canonical = Decomposition(expected_space, tuple(rebuilt_terms))
    try:
        canonical.require_nonzero_presentation()
        valid = check_brent(
            canonical, matrix_multiplication_target(fmt, ring)
        ).valid
    except (TensorTypeError, ExactArithmeticError, TypeError, ValueError) as exc:
        raise N3SparseTangentError(f"{operation} source validation failed") from exc
    if not valid:
        raise N3SparseTangentError(
            f"{operation} source fails the 729 coefficientwise Brent equations"
        )
    return canonical


def _scalar_data(value: Scalar) -> object:
    fraction = Fraction(value)
    if fraction.denominator == 1:
        return fraction.numerator
    return {"numerator": fraction.numerator, "denominator": fraction.denominator}


def _source_primitive(source: Decomposition) -> dict[str, object]:
    ring = source.space.ring
    return {
        "matrix_format": {"m": 3, "n": 3, "p": 3},
        "ring": {"kind": ring.kind, "modulus": ring.modulus},
        "terms": [
            [[_scalar_data(value) for value in factor] for factor in term.factors]
            for term in source.terms
        ],
    }


def n3_source_sha256(
    decomposition: Decomposition,
    matrix_format: MatrixFormat = N3_FORMAT,
) -> str:
    canonical = _canonical_n3_source(
        decomposition, matrix_format, "N3 source digest"
    )
    payload = json.dumps(
        _source_primitive(canonical), sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _strict_sha256(value: object, label: str) -> str:
    if (type(value) is not str or len(value) != 64
            or any(character not in "0123456789abcdef" for character in value)):
        raise N3SparseTangentError(f"{label} must be a lowercase SHA-256 hex digest")
    return value


def _require_expected_source_sha256(
    claimed: object,
    decomposition_sha256: str,
    expected_source_sha256: str | None,
    label: str,
) -> str:
    """Require decomposition-local identity without authorizing raw provenance.

    A caller-provided string is only a consistency check against the digest
    reconstructed from the exact decomposition.  It can never authorize a
    distinct cache-object or publication-source digest.
    """

    claimed_digest = _strict_sha256(claimed, f"{label} claimed source digest")
    decomposition_digest = _strict_sha256(
        decomposition_sha256, f"{label} decomposition digest"
    )
    if claimed_digest != decomposition_digest:
        raise N3SparseTangentError(
            f"{label} must equal the independently reconstructed decomposition digest"
        )
    if expected_source_sha256 is not None:
        expected = _strict_sha256(
            expected_source_sha256, f"{label} expected decomposition digest"
        )
        if expected != decomposition_digest:
            raise N3SparseTangentError(
                f"{label} expected digest differs from the reconstructed decomposition"
            )
    return claimed_digest


def _require_resource_ceiling(
    supplied: object,
    ceiling: int,
    label: str,
) -> int:
    """Reject malformed or over-ceiling telemetry before reconstruction."""

    value = _exact_nonnegative_int(supplied, label)
    if value > ceiling:
        raise N3SparseTangentError(f"{label} exceeds its hard ceiling")
    return value


def _require_resource_account(
    supplied: object,
    expected: int,
    ceiling: int,
    label: str,
) -> int:
    """Reject forged resource telemetry, including equal-looking bools."""

    value = _require_resource_ceiling(supplied, ceiling, label)
    if value != expected:
        raise N3SparseTangentError(f"{label} fails deterministic reconstruction")
    return value


def _require_analysis_context(
    supplied: object,
    expected: AnalysisContext,
    label: str,
) -> AnalysisContext:
    """Compare primitive context fields without invoking hostile equality."""

    if type(supplied) is not AnalysisContext:
        raise N3SparseTangentError(f"{label} requires an exact AnalysisContext")
    for key in AnalysisContext._KEYS:
        value = getattr(supplied, key)
        expected_value = getattr(expected, key)
        if key == "characteristic":
            if type(value) is not type(expected_value):
                raise N3SparseTangentError(f"{label} characteristic is noncanonical")
        elif type(value) is not str:
            raise N3SparseTangentError(f"{label} {key} is noncanonical")
        if value != expected_value:
            raise N3SparseTangentError(f"{label} is not canonical")
    return supplied


def _scalar_bit_length(value: Scalar, ring: BaseRing) -> int:
    if ring.kind == "Q":
        fraction = Fraction(value)
        return max(abs(fraction.numerator).bit_length(), fraction.denominator.bit_length())
    return abs(int(value)).bit_length()


def _canonical_sparse_row(
    row: object,
    width: int,
    ring: BaseRing,
    label: str,
    *,
    bit_ceiling: int = MAX_N3_SCALAR_BIT_LENGTH,
) -> SparseRow:
    if type(row) is not tuple:
        raise N3SparseTangentError(f"{label} must be an exact tuple")
    output: list[SparseEntry] = []
    prior = -1
    for raw_entry in row:
        if type(raw_entry) is not tuple or len(raw_entry) != 2:
            raise N3SparseTangentError(f"{label} has a malformed sparse entry")
        column, raw_value = raw_entry
        if type(column) is not int or not 0 <= column < width or column <= prior:
            raise N3SparseTangentError(
                f"{label} indices must be strictly increasing and in range"
            )
        value = _strict_scalar(raw_value, ring, f"{label} scalar")
        if ring.is_zero(value):
            raise N3SparseTangentError(f"{label} explicitly stores a zero")
        if _scalar_bit_length(value, ring) > bit_ceiling:
            raise N3SparseTangentError(f"{label} scalar exceeds its bit-length ceiling")
        output.append((column, value))
        prior = column
    return tuple(output)


def sparse_tangent_resource_preflight(
    matrix_format: MatrixFormat,
    ring: BaseRing,
    slot_count: int,
    *,
    input_nnz: int | None = None,
    dependency_vector_count: int | None = None,
    dependency_nnz: int | None = None,
) -> dict[str, object]:
    """Validate all static dimensions and any supplied dynamic resource counts."""

    _strict_n3_format(matrix_format, "sparse tangent preflight")
    canonical_ring = _strict_ring(ring, "sparse tangent preflight")
    if canonical_ring.kind not in {"Q", "GF"}:
        raise N3SparseTangentError("sparse tangent elimination requires Q or GF(p)")
    if type(slot_count) is not int or slot_count != N3_SLOT_COUNT:
        raise N3SparseTangentError("sparse tangent preflight requires exactly 23 slots")
    if input_nnz is not None:
        value = _exact_nonnegative_int(input_nnz, "input nnz")
        if value > MAX_N3_JACOBIAN_NNZ:
            raise N3SparseTangentError("Jacobian nnz exceeds its hard ceiling")
    if dependency_vector_count is not None:
        value = _exact_nonnegative_int(
            dependency_vector_count, "dependency vector count"
        )
        if value > MAX_N3_DEPENDENCY_VECTORS:
            raise N3SparseTangentError("dependency vector count exceeds its hard ceiling")
    if dependency_nnz is not None:
        value = _exact_nonnegative_int(dependency_nnz, "dependency nnz")
        if value > MAX_N3_DEPENDENCY_NNZ:
            raise N3SparseTangentError("dependency nnz exceeds its hard ceiling")
    return {
        "matrix_format": {"m": 3, "n": 3, "p": 3},
        "coefficient_field": canonical_ring.label,
        "characteristic": canonical_ring.characteristic,
        "slot_count": N3_SLOT_COUNT,
        "equation_count": N3_EQUATION_COUNT,
        "variable_count": N3_VARIABLE_COUNT,
        "action_parameter_count": N3_ACTION_PARAMETER_COUNT,
        "jacobian_nnz_ceiling": MAX_N3_JACOBIAN_NNZ,
        "echelon_nnz_ceiling": MAX_N3_ECHELON_NNZ,
        "row_update_ceiling": MAX_N3_ROW_UPDATES,
        "scalar_update_ceiling": MAX_N3_SCALAR_UPDATES,
        "scalar_bit_length_ceiling": MAX_N3_SCALAR_BIT_LENGTH,
        "dependency_vector_ceiling": MAX_N3_DEPENDENCY_VECTORS,
        "dependency_nnz_ceiling": MAX_N3_DEPENDENCY_NNZ,
        "dependency_bit_length_ceiling": MAX_N3_DEPENDENCY_BIT_LENGTH,
        "dense_729_by_621_materialized": False,
    }


@dataclass(frozen=True)
class SparseBrentJacobian:
    source: Decomposition
    matrix_format: MatrixFormat
    rows: tuple[SparseRow, ...]
    nnz: int
    source_sha256: str
    construction: str = SPARSE_JACOBIAN_CONSTRUCTION

    def __post_init__(self) -> None:
        canonical = _canonical_n3_source(
            self.source, self.matrix_format, "sparse Jacobian certificate",
            allowed_rings=frozenset({"Q", "GF"}),
        )
        ring = canonical.space.ring
        if type(self.rows) is not tuple or len(self.rows) != N3_EQUATION_COUNT:
            raise N3SparseTangentError("sparse Jacobian has the wrong row storage")
        rows = tuple(
            _canonical_sparse_row(row, N3_VARIABLE_COUNT, ring, "Jacobian row")
            for row in self.rows
        )
        computed_nnz = sum(len(row) for row in rows)
        if type(self.nnz) is not int or self.nnz != computed_nnz:
            raise N3SparseTangentError("sparse Jacobian nnz is inconsistent")
        if computed_nnz > MAX_N3_JACOBIAN_NNZ:
            raise N3SparseTangentError("sparse Jacobian nnz exceeds its hard ceiling")
        digest = _strict_sha256(self.source_sha256, "sparse Jacobian source digest")
        expected_digest = n3_source_sha256(canonical, N3_FORMAT)
        if digest != expected_digest:
            raise N3SparseTangentError("sparse Jacobian source digest is incorrect")
        if type(self.construction) is not str or self.construction != SPARSE_JACOBIAN_CONSTRUCTION:
            raise N3SparseTangentError("sparse Jacobian construction label is incorrect")
        object.__setattr__(self, "source", canonical)
        object.__setattr__(self, "matrix_format", N3_FORMAT)
        object.__setattr__(self, "rows", rows)

    @property
    def ring(self) -> BaseRing:
        return self.source.space.ring

    @property
    def equation_count(self) -> int:
        return N3_EQUATION_COUNT

    @property
    def variable_count(self) -> int:
        return N3_VARIABLE_COUNT

    def to_data(self) -> dict[str, object]:
        verification = verify_sparse_brent_jacobian(self, self.source, self.matrix_format)
        return {
            "kind": "sparse_Brent_Jacobian",
            "matrix_format": {"m": 3, "n": 3, "p": 3},
            "coefficient_field": self.ring.label,
            "characteristic": self.ring.characteristic,
            "slot_count": N3_SLOT_COUNT,
            "equation_count": N3_EQUATION_COUNT,
            "variable_count": N3_VARIABLE_COUNT,
            "nnz": verification.nnz,
            "row_storage": "tuple_of_strictly_sorted_nonzero_(column,scalar)_pairs",
            "construction": self.construction,
            "source_sha256": self.source_sha256,
            "source_sha256_scope": "canonical_decomposition_serialization",
            "independently_reconstructed": True,
            "resource_policy": sparse_tangent_resource_preflight(
                N3_FORMAT, self.ring, N3_SLOT_COUNT, input_nnz=self.nnz
            ),
        }


@dataclass(frozen=True)
class SparseJacobianVerification:
    valid: bool
    equation_count: int
    variable_count: int
    nnz: int
    source_sha256: str

    def __post_init__(self) -> None:
        if type(self.valid) is not bool or not self.valid:
            raise N3SparseTangentError("only successful sparse Jacobian verifications serialize")
        if self.equation_count != N3_EQUATION_COUNT or self.variable_count != N3_VARIABLE_COUNT:
            raise N3SparseTangentError("sparse Jacobian verification dimensions are incorrect")
        _exact_nonnegative_int(self.nnz, "verified Jacobian nnz")
        _strict_sha256(self.source_sha256, "verified source digest")


def _factor_support(factor: tuple[Scalar, ...], ring: BaseRing) -> tuple[tuple[int, Scalar], ...]:
    return tuple(
        (index, value) for index, value in enumerate(factor)
        if not ring.is_zero(value)
    )


def _append_jacobian_value(
    rows: list[dict[int, Scalar]],
    row_index: int,
    column: int,
    value: Scalar,
    ring: BaseRing,
    nnz_count: int,
) -> int:
    if ring.is_zero(value):
        return nnz_count
    if column in rows[row_index]:
        raise N3SparseTangentError("Jacobian construction generated a duplicate entry")
    if nnz_count >= MAX_N3_JACOBIAN_NNZ:
        raise N3SparseTangentError("Jacobian nnz would exceed its hard ceiling")
    rows[row_index][column] = value
    return nnz_count + 1


def _construct_sparse_jacobian_rows(source: Decomposition) -> tuple[tuple[SparseRow, ...], int]:
    ring = source.space.ring
    rows: list[dict[int, Scalar]] = [dict() for _ in range(N3_EQUATION_COUNT)]
    nnz_count = 0
    for term_index, term in enumerate(source.terms):
        U, V, W = term.factors
        support_u = _factor_support(U, ring)
        support_v = _factor_support(V, ring)
        support_w = _factor_support(W, ring)
        base = term_index * 27
        for b, value_v in support_v:
            for c, value_w in support_w:
                product_vw = ring.mul(value_v, value_w)
                for a in range(N3_FACTOR_DIMENSION):
                    row_index = a * 81 + b * 9 + c
                    nnz_count = _append_jacobian_value(
                        rows, row_index, base + a, product_vw, ring, nnz_count
                    )
        for a, value_u in support_u:
            for c, value_w in support_w:
                product_uw = ring.mul(value_u, value_w)
                for b in range(N3_FACTOR_DIMENSION):
                    row_index = a * 81 + b * 9 + c
                    nnz_count = _append_jacobian_value(
                        rows, row_index, base + 9 + b, product_uw, ring, nnz_count
                    )
        for a, value_u in support_u:
            for b, value_v in support_v:
                product_uv = ring.mul(value_u, value_v)
                for c in range(N3_FACTOR_DIMENSION):
                    row_index = a * 81 + b * 9 + c
                    nnz_count = _append_jacobian_value(
                        rows, row_index, base + 18 + c, product_uv, ring, nnz_count
                    )
    output = tuple(tuple(sorted(row.items())) for row in rows)
    if sum(len(row) for row in output) != nnz_count:
        raise N3SparseTangentError("Jacobian nnz accounting failed")
    return output, nnz_count


def build_sparse_brent_jacobian(
    decomposition: Decomposition,
    matrix_format: MatrixFormat = N3_FORMAT,
) -> SparseBrentJacobian:
    canonical = _canonical_n3_source(
        decomposition, matrix_format, "sparse Brent Jacobian",
        allowed_rings=frozenset({"Q", "GF"}),
    )
    sparse_tangent_resource_preflight(
        N3_FORMAT, canonical.space.ring, canonical.slot_count
    )
    rows, nnz_count = _construct_sparse_jacobian_rows(canonical)
    sparse_tangent_resource_preflight(
        N3_FORMAT, canonical.space.ring, canonical.slot_count, input_nnz=nnz_count
    )
    return SparseBrentJacobian(
        canonical,
        N3_FORMAT,
        rows,
        nnz_count,
        n3_source_sha256(canonical, N3_FORMAT),
    )


def verify_sparse_brent_jacobian(
    jacobian: SparseBrentJacobian,
    decomposition: Decomposition | None = None,
    matrix_format: MatrixFormat | None = None,
) -> SparseJacobianVerification:
    if type(jacobian) is not SparseBrentJacobian:
        raise N3SparseTangentError("sparse Jacobian verification requires an exact certificate")
    jacobian = SparseBrentJacobian(
        jacobian.source,
        jacobian.matrix_format,
        jacobian.rows,
        jacobian.nnz,
        jacobian.source_sha256,
        jacobian.construction,
    )
    source = jacobian.source if decomposition is None else decomposition
    fmt = jacobian.matrix_format if matrix_format is None else matrix_format
    canonical = _canonical_n3_source(
        source, fmt, "sparse Jacobian verification",
        allowed_rings=frozenset({"Q", "GF"}),
    )
    digest = n3_source_sha256(canonical, N3_FORMAT)
    if digest != jacobian.source_sha256:
        raise N3SparseTangentError("sparse Jacobian certificate is bound to another source")
    stored = _canonical_n3_source(
        jacobian.source,
        jacobian.matrix_format,
        "stored sparse Jacobian source",
        allowed_rings=frozenset({"Q", "GF"}),
    )
    if n3_source_sha256(stored, N3_FORMAT) != digest:
        raise N3SparseTangentError("sparse Jacobian certificate stores another source")
    if (type(jacobian.construction) is not str
            or jacobian.construction != SPARSE_JACOBIAN_CONSTRUCTION):
        raise N3SparseTangentError("sparse Jacobian construction label is incorrect")
    rebuilt_rows, rebuilt_nnz = _construct_sparse_jacobian_rows(canonical)
    ring = canonical.space.ring
    supplied_rows = tuple(
        _canonical_sparse_row(row, N3_VARIABLE_COUNT, ring, "supplied Jacobian row")
        for row in jacobian.rows
    )
    if supplied_rows != rebuilt_rows or jacobian.nnz != rebuilt_nnz:
        raise N3SparseTangentError("sparse Jacobian does not reconstruct coefficientwise")
    return SparseJacobianVerification(
        True, N3_EQUATION_COUNT, N3_VARIABLE_COUNT, rebuilt_nnz, digest
    )


@dataclass
class _EliminationBudget:
    ring: BaseRing
    row_updates: int = 0
    scalar_updates: int = 0
    current_echelon_nnz: int = 0
    peak_echelon_nnz: int = 0
    max_scalar_bit_length: int = 0

    def observe_scalar(self, value: Scalar, *, dependency: bool = False) -> None:
        bits = _scalar_bit_length(value, self.ring)
        ceiling = (
            MAX_N3_DEPENDENCY_BIT_LENGTH if dependency
            else MAX_N3_SCALAR_BIT_LENGTH
        )
        if bits > ceiling:
            raise N3SparseTangentError("exact scalar would exceed its bit-length ceiling")
        if bits > self.max_scalar_bit_length:
            self.max_scalar_bit_length = bits

    def propose_update(self, scalar_work: int) -> None:
        if type(scalar_work) is not int or scalar_work < 0:
            raise N3SparseTangentError("internal sparse update accounting failed")
        if self.row_updates >= MAX_N3_ROW_UPDATES:
            raise N3SparseTangentError("sparse row updates would exceed their hard ceiling")
        if self.scalar_updates + scalar_work > MAX_N3_SCALAR_UPDATES:
            raise N3SparseTangentError("sparse scalar updates would exceed their hard ceiling")
        self.row_updates += 1
        self.scalar_updates += scalar_work

    def add_pivot_nnz(self, amount: int) -> None:
        if self.current_echelon_nnz + amount > MAX_N3_ECHELON_NNZ:
            raise N3SparseTangentError("sparse echelon nnz would exceed its hard ceiling")
        self.current_echelon_nnz += amount
        if self.current_echelon_nnz > self.peak_echelon_nnz:
            self.peak_echelon_nnz = self.current_echelon_nnz


@dataclass(frozen=True)
class _EchelonResult:
    pivot_rows: tuple[tuple[int, SparseRow], ...]
    selected_input_rows: tuple[int, ...]
    rank: int
    row_updates: int
    scalar_updates: int
    peak_echelon_nnz: int
    max_scalar_bit_length: int


def _row_dict_to_sparse(
    row: dict[int, Scalar], ring: BaseRing, budget: _EliminationBudget
) -> SparseRow:
    output = []
    for column in sorted(row):
        value = row[column]
        if ring.is_zero(value):
            continue
        budget.observe_scalar(value)
        output.append((column, value))
    return tuple(output)


def _sparse_echelon(
    rows: Sequence[SparseRow],
    width: int,
    ring: BaseRing,
    label: str,
) -> _EchelonResult:
    if ring.kind not in {"Q", "GF"}:
        raise N3SparseTangentError(f"{label} requires a field")
    _exact_positive_int(width, f"{label} width")
    budget = _EliminationBudget(ring)
    pivots: dict[int, SparseRow] = {}
    selected: dict[int, int] = {}
    for input_row_index, raw_row in enumerate(rows):
        canonical = _canonical_sparse_row(raw_row, width, ring, f"{label} input row")
        row = dict(canonical)
        for value in row.values():
            budget.observe_scalar(value)
        for pivot_column in sorted(pivots):
            factor = row.get(pivot_column, ring.zero)
            if ring.is_zero(factor):
                continue
            pivot_row = pivots[pivot_column]
            budget.propose_update(2 * len(pivot_row))
            for column, pivot_value in pivot_row:
                prior = row.get(column, ring.zero)
                updated = ring.sub(prior, ring.mul(factor, pivot_value))
                budget.observe_scalar(updated)
                if ring.is_zero(updated):
                    row.pop(column, None)
                else:
                    row[column] = updated
        if not row:
            continue
        pivot_column = min(row)
        if pivot_column in pivots:
            raise N3SparseTangentError("sparse echelon failed to clear a pivot")
        inverse = ring.inverse(row[pivot_column])
        budget.propose_update(len(row))
        for column in tuple(row):
            row[column] = ring.mul(inverse, row[column])
            budget.observe_scalar(row[column])
        sparse = _row_dict_to_sparse(row, ring, budget)
        if not sparse or sparse[0][0] != pivot_column or sparse[0][1] != ring.one:
            raise N3SparseTangentError("sparse pivot normalization failed")
        budget.add_pivot_nnz(len(sparse))
        pivots[pivot_column] = sparse
        selected[pivot_column] = input_row_index
        if len(pivots) > width:
            raise N3SparseTangentError("sparse rank exceeds matrix width")
    ordered_columns = tuple(sorted(pivots))
    return _EchelonResult(
        tuple((column, pivots[column]) for column in ordered_columns),
        tuple(selected[column] for column in ordered_columns),
        len(ordered_columns),
        budget.row_updates,
        budget.scalar_updates,
        budget.peak_echelon_nnz,
        budget.max_scalar_bit_length,
    )


def _sparse_column_rref(
    rows: Sequence[SparseRow],
    width: int,
    ring: BaseRing,
    label: str,
) -> _EchelonResult:
    """Column-ordered sparse RREF matching the core exact-linear-algebra policy."""

    if ring.kind not in {"Q", "GF"}:
        raise N3SparseTangentError(f"{label} requires a field")
    _exact_positive_int(width, f"{label} width")
    canonical_rows = tuple(
        _canonical_sparse_row(row, width, ring, f"{label} input row")
        for row in rows
    )
    work = [dict(row) for row in canonical_rows]
    origins = list(range(len(work)))
    budget = _EliminationBudget(ring)
    current_nnz = sum(len(row) for row in work)
    if current_nnz > MAX_N3_ECHELON_NNZ:
        raise N3SparseTangentError("sparse RREF input nnz exceeds its hard ceiling")
    budget.current_echelon_nnz = current_nnz
    budget.peak_echelon_nnz = current_nnz
    for row in work:
        for value in row.values():
            budget.observe_scalar(value)
    pivot_columns: list[int] = []
    selected_rows: list[int] = []
    pivot_row_index = 0
    for column in range(width):
        pivot = next(
            (
                candidate
                for candidate in range(pivot_row_index, len(work))
                if not ring.is_zero(work[candidate].get(column, ring.zero))
            ),
            None,
        )
        if pivot is None:
            continue
        if pivot != pivot_row_index:
            work[pivot_row_index], work[pivot] = work[pivot], work[pivot_row_index]
            origins[pivot_row_index], origins[pivot] = origins[pivot], origins[pivot_row_index]
        pivot_row = work[pivot_row_index]
        inverse = ring.inverse(pivot_row[column])
        budget.propose_update(len(pivot_row))
        for entry_column in tuple(pivot_row):
            pivot_row[entry_column] = ring.mul(inverse, pivot_row[entry_column])
            budget.observe_scalar(pivot_row[entry_column])
        if pivot_row.get(column) != ring.one:
            raise N3SparseTangentError("sparse RREF pivot normalization failed")
        for candidate, candidate_row in enumerate(work):
            if candidate == pivot_row_index:
                continue
            factor = candidate_row.get(column, ring.zero)
            if ring.is_zero(factor):
                continue
            prior_nnz = len(candidate_row)
            budget.propose_update(2 * len(pivot_row))
            for entry_column, pivot_value in pivot_row.items():
                prior = candidate_row.get(entry_column, ring.zero)
                updated = ring.sub(prior, ring.mul(factor, pivot_value))
                budget.observe_scalar(updated)
                if ring.is_zero(updated):
                    candidate_row.pop(entry_column, None)
                else:
                    candidate_row[entry_column] = updated
            current_nnz += len(candidate_row) - prior_nnz
            if current_nnz > MAX_N3_ECHELON_NNZ:
                raise N3SparseTangentError("sparse RREF nnz would exceed its hard ceiling")
            if current_nnz > budget.peak_echelon_nnz:
                budget.peak_echelon_nnz = current_nnz
        pivot_columns.append(column)
        selected_rows.append(origins[pivot_row_index])
        pivot_row_index += 1
        if pivot_row_index == len(work):
            break
    pivot_rows = tuple(
        (
            column,
            _row_dict_to_sparse(work[index], ring, budget),
        )
        for index, column in enumerate(pivot_columns)
    )
    return _EchelonResult(
        pivot_rows,
        tuple(selected_rows),
        len(pivot_columns),
        budget.row_updates,
        budget.scalar_updates,
        budget.peak_echelon_nnz,
        budget.max_scalar_bit_length,
    )


def _kernel_from_echelon(
    echelon: _EchelonResult,
    width: int,
    ring: BaseRing,
) -> tuple[tuple[int, ...], tuple[int, ...], tuple[SparseVector, ...], int, int]:
    pivot_columns = tuple(column for column, _ in echelon.pivot_rows)
    pivot_set = set(pivot_columns)
    free_columns = tuple(column for column in range(width) if column not in pivot_set)
    if len(free_columns) > MAX_N3_DEPENDENCY_VECTORS:
        raise N3SparseTangentError("dependency vector count exceeds its hard ceiling")
    rows = {column: row for column, row in echelon.pivot_rows}
    basis: list[SparseVector] = []
    total_nnz = 0
    max_bits = 0
    for free_column in free_columns:
        vector: dict[int, Scalar] = {free_column: ring.one}
        for pivot_column in reversed(pivot_columns):
            total = ring.zero
            for column, value in rows[pivot_column]:
                if column == pivot_column:
                    continue
                coefficient = vector.get(column)
                if coefficient is not None:
                    total = ring.add(total, ring.mul(value, coefficient))
            pivot_value = ring.neg(total)
            bits = _scalar_bit_length(pivot_value, ring)
            if bits > MAX_N3_DEPENDENCY_BIT_LENGTH:
                raise N3SparseTangentError(
                    "dependency scalar would exceed its bit-length ceiling"
                )
            max_bits = max(max_bits, bits)
            if not ring.is_zero(pivot_value):
                vector[pivot_column] = pivot_value
        sparse = tuple(sorted(vector.items()))
        total_nnz += len(sparse)
        if total_nnz > MAX_N3_DEPENDENCY_NNZ:
            raise N3SparseTangentError("dependency nnz exceeds its hard ceiling")
        for _, value in sparse:
            max_bits = max(max_bits, _scalar_bit_length(value, ring))
        basis.append(sparse)
    return pivot_columns, free_columns, tuple(basis), total_nnz, max_bits


def _reduce_scalar_mod_prime(value: Scalar, prime: int) -> int:
    fraction = Fraction(value)
    denominator = fraction.denominator % prime
    if denominator == 0:
        raise N3SparseTangentError(
            f"source denominator is zero in proposed witness field GF({prime})"
        )
    return (fraction.numerator * pow(denominator, -1, prime)) % prime


def _reduce_rows_mod_prime(
    rows: Sequence[SparseRow], prime: int
) -> tuple[SparseRow, ...]:
    ring = BaseRing.prime_field(prime)
    output = []
    for row in rows:
        reduced = []
        for column, value in row:
            residue = _reduce_scalar_mod_prime(value, prime)
            if residue:
                reduced.append((column, ring.coerce(residue)))
        output.append(tuple(reduced))
    return tuple(output)


@dataclass(frozen=True)
class ModularMinorLowerWitness:
    """A named-prime nonsingular minor giving a rank lower bound over Q."""

    source: Decomposition
    matrix_format: MatrixFormat
    decomposition_sha256: str
    prime: int
    rank_lower_bound: int
    row_indices: tuple[int, ...]
    column_indices: tuple[int, ...]
    modular_row_updates: int
    modular_scalar_updates: int
    modular_peak_echelon_nnz: int

    def __post_init__(self) -> None:
        canonical = _canonical_n3_source(
            self.source,
            self.matrix_format,
            "minor witness",
            allowed_rings=frozenset({"Q"}),
        )
        digest = _strict_sha256(
            self.decomposition_sha256, "minor witness source digest"
        )
        if digest != n3_source_sha256(canonical, N3_FORMAT):
            raise N3SparseTangentError("minor witness source digest is incorrect")
        if type(self.prime) is not int:
            raise N3SparseTangentError("minor witness prime must be an exact integer")
        try:
            BaseRing.prime_field(self.prime)
        except (ExactArithmeticError, TypeError, ValueError) as exc:
            raise N3SparseTangentError("minor witness field modulus must be prime") from exc
        rank_value = _exact_nonnegative_int(
            self.rank_lower_bound, "minor rank lower bound"
        )
        if rank_value > min(N3_EQUATION_COUNT, N3_VARIABLE_COUNT):
            raise N3SparseTangentError("minor witness rank exceeds the matrix dimensions")
        if type(self.row_indices) is not tuple or type(self.column_indices) is not tuple:
            raise N3SparseTangentError("minor witness index sets must be exact tuples")
        if len(self.row_indices) != rank_value or len(self.column_indices) != rank_value:
            raise N3SparseTangentError("minor witness index-set sizes disagree with its rank")
        if len(self.row_indices) > MAX_N3_WITNESS_INDICES:
            raise N3SparseTangentError("minor witness exceeds its hard index ceiling")
        prior = -1
        for value in self.row_indices:
            if type(value) is not int or not 0 <= value < N3_EQUATION_COUNT or value <= prior:
                raise N3SparseTangentError("minor witness row indices are not canonical")
            prior = value
        prior = -1
        for value in self.column_indices:
            if type(value) is not int or not 0 <= value < N3_VARIABLE_COUNT or value <= prior:
                raise N3SparseTangentError("minor witness column indices are not canonical")
            prior = value
        _exact_nonnegative_int(self.modular_row_updates, "modular row updates")
        _exact_nonnegative_int(self.modular_scalar_updates, "modular scalar updates")
        peak = _exact_nonnegative_int(
            self.modular_peak_echelon_nnz, "modular peak echelon nnz"
        )
        if (self.modular_row_updates > MAX_N3_ROW_UPDATES
                or self.modular_scalar_updates > MAX_N3_SCALAR_UPDATES
                or peak > MAX_N3_ECHELON_NNZ):
            raise N3SparseTangentError("minor witness resource account exceeds a hard ceiling")
        object.__setattr__(self, "source", canonical)
        object.__setattr__(self, "matrix_format", N3_FORMAT)

    @property
    def rank(self) -> int:
        return self.rank_lower_bound

    def to_data(
        self,
        decomposition: Decomposition | None = None,
        matrix_format: MatrixFormat | None = None,
    ) -> dict[str, object]:
        source = self.source if decomposition is None else decomposition
        fmt = self.matrix_format if matrix_format is None else matrix_format
        verification = verify_modular_minor_lower_witness(
            self, source, fmt
        )
        return {
            "kind": "modular_nonsingular_minor_rank_lower_witness",
            "field": f"GF({self.prime})",
            "characteristic": self.prime,
            "rational_consequence": (
                "the same selected minor is nonzero over Q, hence rank_Q is at least this bound"
            ),
            "rank_lower_bound_over_Q": verification.rank,
            "minor_size": self.rank_lower_bound,
            "row_indices": list(self.row_indices),
            "column_indices": list(self.column_indices),
            "decomposition_sha256": self.decomposition_sha256,
            "independently_verified": True,
            "resource_account": {
                "row_updates": self.modular_row_updates,
                "scalar_updates": self.modular_scalar_updates,
                "peak_echelon_nnz": self.modular_peak_echelon_nnz,
            },
        }


# Descriptive compatibility alias.
ModularRankLowerWitness = ModularMinorLowerWitness


@dataclass(frozen=True)
class RationalKernelUpperWitness:
    """Canonical free-coordinate right-kernel basis giving a Q-rank upper bound."""

    source: Decomposition
    matrix_format: MatrixFormat
    decomposition_sha256: str
    rank_upper_bound: int
    nullity: int
    pivot_columns: tuple[int, ...]
    free_columns: tuple[int, ...]
    dependency_vectors: tuple[SparseVector, ...]
    dependency_nnz: int
    maximum_dependency_bit_length: int
    exact_row_updates: int
    exact_scalar_updates: int
    exact_peak_echelon_nnz: int
    exact_maximum_echelon_bit_length: int

    def __post_init__(self) -> None:
        canonical = _canonical_n3_source(
            self.source,
            self.matrix_format,
            "kernel witness",
            allowed_rings=frozenset({"Q"}),
        )
        digest = _strict_sha256(
            self.decomposition_sha256, "kernel witness source digest"
        )
        if digest != n3_source_sha256(canonical, N3_FORMAT):
            raise N3SparseTangentError("kernel witness source digest is incorrect")
        rank_value = _exact_nonnegative_int(
            self.rank_upper_bound, "rational rank upper bound"
        )
        nullity_value = _exact_nonnegative_int(self.nullity, "rational nullity")
        if rank_value + nullity_value != N3_VARIABLE_COUNT:
            raise N3SparseTangentError("kernel witness rank/nullity do not span 621 variables")
        if type(self.pivot_columns) is not tuple or type(self.free_columns) is not tuple:
            raise N3SparseTangentError("kernel pivot/free columns must be exact tuples")
        if len(self.pivot_columns) != rank_value or len(self.free_columns) != nullity_value:
            raise N3SparseTangentError("kernel pivot/free counts are inconsistent")
        pivot_prior = -1
        for column in self.pivot_columns:
            if type(column) is not int or not 0 <= column < N3_VARIABLE_COUNT \
                    or column <= pivot_prior:
                raise N3SparseTangentError("kernel pivot columns are not canonical")
            pivot_prior = column
        free_prior = -1
        for column in self.free_columns:
            if type(column) is not int or not 0 <= column < N3_VARIABLE_COUNT \
                    or column <= free_prior:
                raise N3SparseTangentError("kernel free columns are not canonical")
            free_prior = column
        if set(self.pivot_columns).intersection(self.free_columns) \
                or tuple(sorted(self.pivot_columns + self.free_columns)) != tuple(
                    range(N3_VARIABLE_COUNT)
                ):
            raise N3SparseTangentError("kernel pivot/free columns are not a partition")
        if (type(self.dependency_vectors) is not tuple
                or len(self.dependency_vectors) != nullity_value):
            raise N3SparseTangentError("kernel dependency basis has the wrong size")
        if len(self.dependency_vectors) > MAX_N3_DEPENDENCY_VECTORS:
            raise N3SparseTangentError("kernel dependency count exceeds its hard ceiling")
        normalized = tuple(
            _canonical_sparse_row(
                vector,
                N3_VARIABLE_COUNT,
                Q,
                "rational dependency vector",
                bit_ceiling=MAX_N3_DEPENDENCY_BIT_LENGTH,
            )
            for vector in self.dependency_vectors
        )
        computed_nnz = sum(len(vector) for vector in normalized)
        if type(self.dependency_nnz) is not int or self.dependency_nnz != computed_nnz:
            raise N3SparseTangentError("kernel dependency nnz is inconsistent")
        if computed_nnz > MAX_N3_DEPENDENCY_NNZ:
            raise N3SparseTangentError("kernel dependency nnz exceeds its hard ceiling")
        computed_bits = max(
            (_scalar_bit_length(value, Q) for vector in normalized for _, value in vector),
            default=0,
        )
        if (type(self.maximum_dependency_bit_length) is not int
                or self.maximum_dependency_bit_length != computed_bits
                or computed_bits > MAX_N3_DEPENDENCY_BIT_LENGTH):
            raise N3SparseTangentError("kernel dependency bit-length account is inconsistent")
        for basis_index, (free_column, vector) in enumerate(
            zip(self.free_columns, normalized)
        ):
            values = dict(vector)
            if values.get(free_column) != Q.one:
                raise N3SparseTangentError(
                    "kernel basis does not have canonical free-coordinate identity"
                )
            for other in self.free_columns:
                expected = Q.one if other == free_column else Q.zero
                if values.get(other, Q.zero) != expected:
                    raise N3SparseTangentError(
                        f"kernel vector {basis_index} mixes free coordinates"
                    )
        for value, label, ceiling in (
            (self.exact_row_updates, "exact row updates", MAX_N3_ROW_UPDATES),
            (self.exact_scalar_updates, "exact scalar updates", MAX_N3_SCALAR_UPDATES),
            (self.exact_peak_echelon_nnz, "exact peak echelon nnz", MAX_N3_ECHELON_NNZ),
            (
                self.exact_maximum_echelon_bit_length,
                "exact echelon bit length",
                MAX_N3_SCALAR_BIT_LENGTH,
            ),
        ):
            if _exact_nonnegative_int(value, label) > ceiling:
                raise N3SparseTangentError(f"{label} exceeds its hard ceiling")
        object.__setattr__(self, "dependency_vectors", normalized)
        object.__setattr__(self, "source", canonical)
        object.__setattr__(self, "matrix_format", N3_FORMAT)

    @property
    def rank(self) -> int:
        return self.rank_upper_bound

    @property
    def kernel_basis(self) -> tuple[SparseVector, ...]:
        return self.dependency_vectors

    def to_data(
        self,
        decomposition: Decomposition | None = None,
        matrix_format: MatrixFormat | None = None,
    ) -> dict[str, object]:
        source = self.source if decomposition is None else decomposition
        fmt = self.matrix_format if matrix_format is None else matrix_format
        verification = verify_rational_kernel_upper_witness(
            self, source, fmt
        )
        return {
            "kind": "exact_rational_right_kernel_rank_upper_witness",
            "coefficient_field": "Q",
            "rank_upper_bound_over_Q": verification.rank,
            "nullity_over_Q": self.nullity,
            "pivot_columns": list(self.pivot_columns),
            "free_columns": list(self.free_columns),
            "basis_normalization": "one identity coordinate per sorted free column",
            "dependency_vector_count": len(self.dependency_vectors),
            "dependency_nnz": self.dependency_nnz,
            "maximum_dependency_bit_length": self.maximum_dependency_bit_length,
            "dependency_vectors": [
                [[column, _scalar_data(value)] for column, value in vector]
                for vector in self.dependency_vectors
            ],
            "decomposition_sha256": self.decomposition_sha256,
            "independently_verified": True,
            "resource_account": {
                "row_updates": self.exact_row_updates,
                "scalar_updates": self.exact_scalar_updates,
                "peak_echelon_nnz": self.exact_peak_echelon_nnz,
                "maximum_echelon_bit_length": self.exact_maximum_echelon_bit_length,
            },
        }


RationalRightKernelUpperWitness = RationalKernelUpperWitness


@dataclass(frozen=True)
class RankWitnessVerification:
    valid: bool
    witness_kind: str
    rank: int
    nullity: int | None
    decomposition_sha256: str

    def __post_init__(self) -> None:
        if type(self.valid) is not bool or not self.valid:
            raise N3SparseTangentError("only successful rank witness verifications serialize")
        if type(self.witness_kind) is not str or not self.witness_kind.strip():
            raise N3SparseTangentError("rank witness verification kind is malformed")
        _exact_nonnegative_int(self.rank, "verified witness rank")
        if self.nullity is not None:
            _exact_nonnegative_int(self.nullity, "verified witness nullity")
        _strict_sha256(self.decomposition_sha256, "verified witness source digest")


def _sparse_matrix_vector_is_zero(
    rows: Sequence[SparseRow], vector: SparseVector, ring: BaseRing
) -> bool:
    values = dict(vector)
    for row in rows:
        total = ring.zero
        for column, coefficient in row:
            vector_value = values.get(column)
            if vector_value is not None:
                total = ring.add(total, ring.mul(coefficient, vector_value))
        if not ring.is_zero(total):
            return False
    return True


def _minor_rows(
    rows: Sequence[SparseRow],
    row_indices: tuple[int, ...],
    column_indices: tuple[int, ...],
    ring: BaseRing,
) -> tuple[SparseRow, ...]:
    column_map = {column: index for index, column in enumerate(column_indices)}
    output = []
    for row_index in row_indices:
        selected = []
        for column, value in rows[row_index]:
            local = column_map.get(column)
            if local is not None and not ring.is_zero(value):
                selected.append((local, value))
        output.append(tuple(sorted(selected)))
    return tuple(output)


def build_modular_minor_lower_witness(
    jacobian: SparseBrentJacobian,
    prime: int = DEFAULT_CERTIFICATE_PRIMES[0],
) -> ModularMinorLowerWitness:
    verify_sparse_brent_jacobian(jacobian, jacobian.source, jacobian.matrix_format)
    if jacobian.ring.kind != "Q":
        raise N3SparseTangentError("a rational lower witness requires a Q-Jacobian")
    try:
        finite_ring = BaseRing.prime_field(prime)
    except (ExactArithmeticError, TypeError, ValueError) as exc:
        raise N3SparseTangentError("lower-witness modulus must be a supported prime") from exc
    reduced_rows = _reduce_rows_mod_prime(jacobian.rows, prime)
    echelon = _sparse_echelon(
        reduced_rows, N3_VARIABLE_COUNT, finite_ring, "modular lower witness"
    )
    pivot_columns = tuple(column for column, _ in echelon.pivot_rows)
    row_indices = tuple(sorted(echelon.selected_input_rows))
    column_indices = tuple(sorted(pivot_columns))
    if len(row_indices) != echelon.rank:
        raise N3SparseTangentError("modular witness selected duplicate input rows")
    witness = ModularMinorLowerWitness(
        jacobian.source,
        jacobian.matrix_format,
        jacobian.source_sha256,
        prime,
        echelon.rank,
        row_indices,
        column_indices,
        echelon.row_updates,
        echelon.scalar_updates,
        echelon.peak_echelon_nnz,
    )
    verify_modular_minor_lower_witness(
        witness, jacobian.source, jacobian.matrix_format
    )
    return witness


def verify_modular_minor_lower_witness(
    witness: ModularMinorLowerWitness,
    decomposition: Decomposition,
    matrix_format: MatrixFormat = N3_FORMAT,
) -> RankWitnessVerification:
    if type(witness) is not ModularMinorLowerWitness:
        raise N3SparseTangentError("minor verification requires an exact witness")
    witness = ModularMinorLowerWitness(
        witness.source,
        witness.matrix_format,
        witness.decomposition_sha256,
        witness.prime,
        witness.rank_lower_bound,
        witness.row_indices,
        witness.column_indices,
        witness.modular_row_updates,
        witness.modular_scalar_updates,
        witness.modular_peak_echelon_nnz,
    )
    canonical = _canonical_n3_source(
        decomposition,
        matrix_format,
        "modular minor verification",
        allowed_rings=frozenset({"Q"}),
    )
    digest = n3_source_sha256(canonical, N3_FORMAT)
    if digest != witness.decomposition_sha256:
        raise N3SparseTangentError("minor witness is bound to another decomposition")
    stored = _canonical_n3_source(
        witness.source,
        witness.matrix_format,
        "stored modular minor source",
        allowed_rings=frozenset({"Q"}),
    )
    if n3_source_sha256(stored, N3_FORMAT) != digest:
        raise N3SparseTangentError("minor witness stores another decomposition")
    for value, ceiling, label in (
        (witness.modular_row_updates, MAX_N3_ROW_UPDATES, "minor witness row updates"),
        (
            witness.modular_scalar_updates,
            MAX_N3_SCALAR_UPDATES,
            "minor witness scalar updates",
        ),
        (
            witness.modular_peak_echelon_nnz,
            MAX_N3_ECHELON_NNZ,
            "minor witness peak echelon nnz",
        ),
    ):
        _require_resource_ceiling(value, ceiling, label)
    rows, _ = _construct_sparse_jacobian_rows(canonical)
    finite_ring = BaseRing.prime_field(witness.prime)
    reduced = _reduce_rows_mod_prime(rows, witness.prime)
    full_echelon = _sparse_echelon(
        reduced,
        N3_VARIABLE_COUNT,
        finite_ring,
        "independent full modular lower-witness reconstruction",
    )
    expected_rows = tuple(sorted(full_echelon.selected_input_rows))
    expected_columns = tuple(sorted(
        column for column, _ in full_echelon.pivot_rows
    ))
    if (
        witness.rank_lower_bound != full_echelon.rank
        or witness.row_indices != expected_rows
        or witness.column_indices != expected_columns
    ):
        raise N3SparseTangentError(
            "minor witness selection fails deterministic reconstruction"
        )
    _require_resource_account(
        witness.modular_row_updates,
        full_echelon.row_updates,
        MAX_N3_ROW_UPDATES,
        "minor witness row updates",
    )
    _require_resource_account(
        witness.modular_scalar_updates,
        full_echelon.scalar_updates,
        MAX_N3_SCALAR_UPDATES,
        "minor witness scalar updates",
    )
    _require_resource_account(
        witness.modular_peak_echelon_nnz,
        full_echelon.peak_echelon_nnz,
        MAX_N3_ECHELON_NNZ,
        "minor witness peak echelon nnz",
    )
    minor = _minor_rows(
        reduced, witness.row_indices, witness.column_indices, finite_ring
    )
    echelon = _sparse_echelon(
        minor, witness.rank_lower_bound, finite_ring, "selected modular minor"
    )
    if echelon.rank != witness.rank_lower_bound:
        raise N3SparseTangentError("selected modular minor is singular")
    return RankWitnessVerification(
        True,
        "modular_nonsingular_minor_lower_bound",
        witness.rank_lower_bound,
        None,
        digest,
    )


def build_rational_kernel_upper_witness(
    jacobian: SparseBrentJacobian,
) -> RationalKernelUpperWitness:
    verify_sparse_brent_jacobian(jacobian, jacobian.source, jacobian.matrix_format)
    if jacobian.ring.kind != "Q":
        raise N3SparseTangentError("an exact rational kernel requires a Q-Jacobian")
    echelon = _sparse_column_rref(
        jacobian.rows, N3_VARIABLE_COUNT, Q, "exact rational upper witness"
    )
    pivots, free, basis, dependency_nnz, dependency_bits = _kernel_from_echelon(
        echelon, N3_VARIABLE_COUNT, Q
    )
    witness = RationalKernelUpperWitness(
        jacobian.source,
        jacobian.matrix_format,
        jacobian.source_sha256,
        echelon.rank,
        len(free),
        pivots,
        free,
        basis,
        dependency_nnz,
        dependency_bits,
        echelon.row_updates,
        echelon.scalar_updates,
        echelon.peak_echelon_nnz,
        echelon.max_scalar_bit_length,
    )
    verify_rational_kernel_upper_witness(
        witness, jacobian.source, jacobian.matrix_format
    )
    return witness


def verify_rational_kernel_upper_witness(
    witness: RationalKernelUpperWitness,
    decomposition: Decomposition,
    matrix_format: MatrixFormat = N3_FORMAT,
) -> RankWitnessVerification:
    if type(witness) is not RationalKernelUpperWitness:
        raise N3SparseTangentError("kernel verification requires an exact witness")
    witness = RationalKernelUpperWitness(
        witness.source,
        witness.matrix_format,
        witness.decomposition_sha256,
        witness.rank_upper_bound,
        witness.nullity,
        witness.pivot_columns,
        witness.free_columns,
        witness.dependency_vectors,
        witness.dependency_nnz,
        witness.maximum_dependency_bit_length,
        witness.exact_row_updates,
        witness.exact_scalar_updates,
        witness.exact_peak_echelon_nnz,
        witness.exact_maximum_echelon_bit_length,
    )
    canonical = _canonical_n3_source(
        decomposition,
        matrix_format,
        "rational kernel verification",
        allowed_rings=frozenset({"Q"}),
    )
    digest = n3_source_sha256(canonical, N3_FORMAT)
    if digest != witness.decomposition_sha256:
        raise N3SparseTangentError("kernel witness is bound to another decomposition")
    stored = _canonical_n3_source(
        witness.source,
        witness.matrix_format,
        "stored rational kernel source",
        allowed_rings=frozenset({"Q"}),
    )
    if n3_source_sha256(stored, N3_FORMAT) != digest:
        raise N3SparseTangentError("kernel witness stores another decomposition")
    for value, ceiling, label in (
        (witness.exact_row_updates, MAX_N3_ROW_UPDATES, "rational kernel row updates"),
        (
            witness.exact_scalar_updates,
            MAX_N3_SCALAR_UPDATES,
            "rational kernel scalar updates",
        ),
        (
            witness.exact_peak_echelon_nnz,
            MAX_N3_ECHELON_NNZ,
            "rational kernel peak echelon nnz",
        ),
        (
            witness.exact_maximum_echelon_bit_length,
            MAX_N3_SCALAR_BIT_LENGTH,
            "rational kernel maximum echelon bit length",
        ),
    ):
        _require_resource_ceiling(value, ceiling, label)
    rows, _ = _construct_sparse_jacobian_rows(canonical)
    for index, vector in enumerate(witness.dependency_vectors):
        canonical_vector = _canonical_sparse_row(
            vector,
            N3_VARIABLE_COUNT,
            Q,
            f"dependency vector {index}",
            bit_ceiling=MAX_N3_DEPENDENCY_BIT_LENGTH,
        )
        if not _sparse_matrix_vector_is_zero(rows, canonical_vector, Q):
            raise N3SparseTangentError(f"dependency vector {index} is not in ker(J)")
    # Reconstruct the deterministic exact echelon as a separate check of rank,
    # pivot/free partition, and the claimed canonical basis.
    echelon = _sparse_column_rref(
        rows, N3_VARIABLE_COUNT, Q, "independent rational kernel verification"
    )
    pivots, free, expected_basis, nnz, bits = _kernel_from_echelon(
        echelon, N3_VARIABLE_COUNT, Q
    )
    if (
        witness.rank_upper_bound != echelon.rank
        or witness.nullity != len(free)
        or witness.pivot_columns != pivots
        or witness.free_columns != free
        or witness.dependency_vectors != expected_basis
        or witness.dependency_nnz != nnz
        or witness.maximum_dependency_bit_length != bits
    ):
        raise N3SparseTangentError("rational kernel witness is not the canonical reconstruction")
    _require_resource_account(
        witness.exact_row_updates,
        echelon.row_updates,
        MAX_N3_ROW_UPDATES,
        "rational kernel row updates",
    )
    _require_resource_account(
        witness.exact_scalar_updates,
        echelon.scalar_updates,
        MAX_N3_SCALAR_UPDATES,
        "rational kernel scalar updates",
    )
    _require_resource_account(
        witness.exact_peak_echelon_nnz,
        echelon.peak_echelon_nnz,
        MAX_N3_ECHELON_NNZ,
        "rational kernel peak echelon nnz",
    )
    _require_resource_account(
        witness.exact_maximum_echelon_bit_length,
        echelon.max_scalar_bit_length,
        MAX_N3_SCALAR_BIT_LENGTH,
        "rational kernel maximum echelon bit length",
    )
    return RankWitnessVerification(
        True,
        "exact_rational_kernel_upper_bound",
        echelon.rank,
        len(free),
        digest,
    )


@dataclass(frozen=True)
class RationalRankCertificate:
    source: Decomposition
    matrix_format: MatrixFormat
    decomposition_sha256: str
    source_sha256: str
    lower_witness: ModularMinorLowerWitness
    upper_witness: RationalKernelUpperWitness
    rank: int
    nullity: int

    def __post_init__(self) -> None:
        canonical = _canonical_n3_source(
            self.source,
            self.matrix_format,
            "rational rank certificate",
            allowed_rings=frozenset({"Q"}),
        )
        decomposition_digest = _strict_sha256(
            self.decomposition_sha256, "rank certificate decomposition digest"
        )
        source_digest = _strict_sha256(
            self.source_sha256, "rank certificate decomposition-local source digest"
        )
        if type(self.lower_witness) is not ModularMinorLowerWitness \
                or type(self.upper_witness) is not RationalKernelUpperWitness:
            raise N3SparseTangentError("rational rank certificate requires both typed witnesses")
        if (self.lower_witness.decomposition_sha256 != decomposition_digest
                or self.upper_witness.decomposition_sha256 != decomposition_digest):
            raise N3SparseTangentError("rational rank witnesses are bound to different sources")
        rank_value = _exact_nonnegative_int(self.rank, "certified rational rank")
        nullity_value = _exact_nonnegative_int(self.nullity, "certified rational nullity")
        if (rank_value != self.lower_witness.rank_lower_bound
                or rank_value != self.upper_witness.rank_upper_bound):
            raise N3SparseTangentError("rational lower and upper rank bounds do not match")
        if nullity_value != self.upper_witness.nullity \
                or rank_value + nullity_value != N3_VARIABLE_COUNT:
            raise N3SparseTangentError("rational rank certificate nullity is inconsistent")
        if decomposition_digest != n3_source_sha256(canonical, N3_FORMAT):
            raise N3SparseTangentError("rational rank certificate source digest is incorrect")
        if source_digest != decomposition_digest:
            raise N3SparseTangentError(
                "generic rational rank certificates cannot authorize raw-source provenance"
            )
        object.__setattr__(self, "source", canonical)
        object.__setattr__(self, "matrix_format", N3_FORMAT)

    @property
    def coefficient_rank(self) -> int:
        return self.rank

    def to_data(
        self,
        decomposition: Decomposition | None = None,
        matrix_format: MatrixFormat | None = None,
        *,
        expected_source_sha256: str | None = None,
    ) -> dict[str, object]:
        source = self.source if decomposition is None else decomposition
        fmt = self.matrix_format if matrix_format is None else matrix_format
        verification = verify_rational_rank_certificate(
            self,
            source,
            fmt,
            expected_source_sha256=expected_source_sha256,
        )
        return {
            "kind": "two_sided_exact_rational_sparse_rank_certificate",
            "matrix_format": {"m": 3, "n": 3, "p": 3},
            "coefficient_field": "Q",
            "equation_count": N3_EQUATION_COUNT,
            "variable_count": N3_VARIABLE_COUNT,
            "rank": verification.rank,
            "nullity": verification.nullity,
            "lower_bound_method": "nonsingular_selected_minor_in_named_GF(p)",
            "upper_bound_method": "exact_Q_right_kernel_with_free_coordinate_identity",
            "bounds_match": True,
            "decomposition_sha256": self.decomposition_sha256,
            "source_sha256": self.source_sha256,
            "source_sha256_scope": (
                "canonical_decomposition_serialization_not_raw_corpus_bytes"
            ),
            "raw_source_provenance_verified": False,
            "pinned_corpus_identity_verified": False,
            "lower_witness": self.lower_witness.to_data(source, fmt),
            "upper_witness": self.upper_witness.to_data(source, fmt),
        }


@dataclass(frozen=True)
class RationalRankVerification:
    valid: bool
    rank: int
    nullity: int
    lower_bound: int
    upper_bound: int
    decomposition_sha256: str

    def __post_init__(self) -> None:
        if type(self.valid) is not bool or not self.valid:
            raise N3SparseTangentError("only successful rational rank verifications serialize")
        for value, label in (
            (self.rank, "verified rational rank"),
            (self.nullity, "verified rational nullity"),
            (self.lower_bound, "verified lower bound"),
            (self.upper_bound, "verified upper bound"),
        ):
            _exact_nonnegative_int(value, label)
        if self.rank != self.lower_bound or self.rank != self.upper_bound \
                or self.rank + self.nullity != N3_VARIABLE_COUNT:
            raise N3SparseTangentError("verified rational rank bounds are inconsistent")
        _strict_sha256(self.decomposition_sha256, "verified rational source digest")


def build_rational_rank_certificate(
    jacobian: SparseBrentJacobian,
    source_sha256: str | None = None,
) -> RationalRankCertificate:
    verify_sparse_brent_jacobian(jacobian, jacobian.source, jacobian.matrix_format)
    if jacobian.ring.kind != "Q":
        raise N3SparseTangentError("rational rank certification requires a Q-Jacobian")
    provenance_digest = jacobian.source_sha256
    if source_sha256 is not None:
        supplied_digest = _strict_sha256(
            source_sha256, "rank certificate expected decomposition digest"
        )
        if supplied_digest != provenance_digest:
            raise N3SparseTangentError(
                "generic rank construction cannot accept a raw-source digest"
            )
    upper = build_rational_kernel_upper_witness(jacobian)
    lower: ModularMinorLowerWitness | None = None
    for prime in DEFAULT_CERTIFICATE_PRIMES:
        try:
            candidate = build_modular_minor_lower_witness(jacobian, prime)
        except N3SparseTangentError:
            continue
        if candidate.rank_lower_bound == upper.rank_upper_bound:
            lower = candidate
            break
    if lower is None:
        raise N3SparseTangentError(
            "no bounded modular minor witness matched the exact kernel upper bound"
        )
    certificate = RationalRankCertificate(
        jacobian.source,
        jacobian.matrix_format,
        jacobian.source_sha256,
        provenance_digest,
        lower,
        upper,
        upper.rank_upper_bound,
        upper.nullity,
    )
    verify_rational_rank_certificate(
        certificate,
        jacobian.source,
        jacobian.matrix_format,
        expected_source_sha256=provenance_digest,
    )
    return certificate


def verify_rational_rank_certificate(
    certificate: RationalRankCertificate,
    decomposition: Decomposition,
    matrix_format: MatrixFormat = N3_FORMAT,
    *,
    expected_source_sha256: str | None = None,
) -> RationalRankVerification:
    if type(certificate) is not RationalRankCertificate:
        raise N3SparseTangentError("rank verification requires an exact rational certificate")
    certificate = RationalRankCertificate(
        certificate.source,
        certificate.matrix_format,
        certificate.decomposition_sha256,
        certificate.source_sha256,
        certificate.lower_witness,
        certificate.upper_witness,
        certificate.rank,
        certificate.nullity,
    )
    canonical = _canonical_n3_source(
        decomposition,
        matrix_format,
        "rational rank certificate verification",
        allowed_rings=frozenset({"Q"}),
    )
    digest = n3_source_sha256(canonical, N3_FORMAT)
    if digest != certificate.decomposition_sha256:
        raise N3SparseTangentError("rational rank certificate is bound to another source")
    _require_expected_source_sha256(
        certificate.source_sha256,
        digest,
        expected_source_sha256,
        "rational rank certificate provenance",
    )
    stored = _canonical_n3_source(
        certificate.source,
        certificate.matrix_format,
        "stored rational rank certificate source",
        allowed_rings=frozenset({"Q"}),
    )
    if n3_source_sha256(stored, N3_FORMAT) != digest:
        raise N3SparseTangentError("rational rank certificate stores another source")
    lower = verify_modular_minor_lower_witness(
        certificate.lower_witness, canonical, N3_FORMAT
    )
    upper = verify_rational_kernel_upper_witness(
        certificate.upper_witness, canonical, N3_FORMAT
    )
    if (lower.rank != upper.rank or certificate.rank != lower.rank
            or certificate.nullity != upper.nullity):
        raise N3SparseTangentError("verified rational lower and upper bounds do not match")
    return RationalRankVerification(
        True,
        certificate.rank,
        certificate.nullity,
        lower.rank,
        upper.rank,
        digest,
    )


def _zero_matrix(rows: int, columns: int, ring: BaseRing) -> list[list[Scalar]]:
    return [[ring.zero for _ in range(columns)] for _ in range(rows)]


def _matrix_neg(
    matrix: Sequence[Sequence[Scalar]], ring: BaseRing
) -> list[list[Scalar]]:
    return [[ring.neg(value) for value in row] for row in matrix]


def _direction_column(term: int, factor: int, coordinate: int) -> int:
    return term * 27 + factor * 9 + coordinate


def _add_direction_factor(
    direction: dict[int, Scalar],
    term_index: int,
    factor_index: int,
    values: Sequence[Scalar],
    ring: BaseRing,
) -> None:
    if len(values) != N3_FACTOR_DIMENSION:
        raise N3SparseTangentError("action direction factor has the wrong length")
    for coordinate, value in enumerate(values):
        if ring.is_zero(value):
            continue
        column = _direction_column(term_index, factor_index, coordinate)
        total = ring.add(direction.get(column, ring.zero), value)
        if ring.is_zero(total):
            direction.pop(column, None)
        else:
            direction[column] = total


def _construct_sparse_action_directions(
    source: Decomposition,
) -> tuple[tuple[str, ...], tuple[str, ...], tuple[SparseVector, ...], int, int]:
    ring = source.space.ring
    labels: list[str] = []
    kinds: list[str] = []
    directions: list[SparseVector] = []
    total_nnz = 0
    max_bits = 0

    def append(label: str, kind: str, values: dict[int, Scalar]) -> None:
        nonlocal total_nnz, max_bits
        sparse = tuple(sorted(values.items()))
        canonical = _canonical_sparse_row(
            sparse, N3_VARIABLE_COUNT, ring, "infinitesimal action direction"
        )
        if not canonical:
            raise N3SparseTangentError(f"infinitesimal action generator {label} is zero")
        if total_nnz + len(canonical) > MAX_N3_ACTION_NNZ:
            raise N3SparseTangentError("action-direction nnz would exceed its hard ceiling")
        total_nnz += len(canonical)
        for _, scalar in canonical:
            max_bits = max(max_bits, _scalar_bit_length(scalar, ring))
        labels.append(label)
        kinds.append(kind)
        directions.append(canonical)

    for term_index, term in enumerate(source.terms):
        U, V, W = term.factors
        first: dict[int, Scalar] = {}
        _add_direction_factor(first, term_index, 0, U, ring)
        _add_direction_factor(
            first, term_index, 2, tuple(ring.neg(value) for value in W), ring
        )
        append(f"term_gauge[{term_index}].A_vs_C", "term_gauge", first)
        second: dict[int, Scalar] = {}
        _add_direction_factor(second, term_index, 1, V, ring)
        _add_direction_factor(
            second, term_index, 2, tuple(ring.neg(value) for value in W), ring
        )
        append(f"term_gauge[{term_index}].B_vs_C", "term_gauge", second)

    lie_specs = (("P", 3), ("Q", 3), ("R", 3))
    for lie_factor, (name, size) in enumerate(lie_specs):
        for row in range(size):
            for column in range(size):
                generator = _zero_matrix(size, size, ring)
                generator[row][column] = ring.one
                direction: dict[int, Scalar] = {}
                for term_index, term in enumerate(source.terms):
                    U = vector_to_matrix(N3_FORMAT, 0, term.factors[0])
                    V = vector_to_matrix(N3_FORMAT, 1, term.factors[1])
                    W = vector_to_matrix(N3_FORMAT, 2, term.factors[2])
                    dU = _zero_matrix(3, 3, ring)
                    dV = _zero_matrix(3, 3, ring)
                    dW = _zero_matrix(3, 3, ring)
                    if lie_factor == 0:
                        dU = _matrix_neg(
                            matrix_multiply(transpose(generator), U, ring), ring
                        )
                        dW = matrix_multiply(generator, W, ring)
                    elif lie_factor == 1:
                        dU = matrix_multiply(U, transpose(generator), ring)
                        dV = _matrix_neg(
                            matrix_multiply(transpose(generator), V, ring), ring
                        )
                    else:
                        dV = matrix_multiply(V, transpose(generator), ring)
                        dW = _matrix_neg(matrix_multiply(W, generator, ring), ring)
                    _add_direction_factor(
                        direction, term_index, 0, matrix_to_vector(dU), ring
                    )
                    _add_direction_factor(
                        direction, term_index, 1, matrix_to_vector(dV), ring
                    )
                    _add_direction_factor(
                        direction, term_index, 2, matrix_to_vector(dW), ring
                    )
                append(f"sandwich.{name}_{row + 1}_{column + 1}", "sandwich", direction)
    if len(directions) != N3_ACTION_PARAMETER_COUNT:
        raise N3SparseTangentError("action construction did not produce 73 parameters")
    return tuple(labels), tuple(kinds), tuple(directions), total_nnz, max_bits


def _transpose_sparse_directions(
    directions: Sequence[SparseVector], ring: BaseRing
) -> tuple[SparseRow, ...]:
    rows: list[list[SparseEntry]] = [[] for _ in range(N3_VARIABLE_COUNT)]
    for parameter, direction in enumerate(directions):
        canonical = _canonical_sparse_row(
            direction, N3_VARIABLE_COUNT, ring, "action direction"
        )
        for variable, value in canonical:
            rows[variable].append((parameter, value))
    return tuple(tuple(row) for row in rows)


@dataclass(frozen=True)
class SparseActionTangentCertificate:
    source: Decomposition
    matrix_format: MatrixFormat
    decomposition_sha256: str
    generator_labels: tuple[str, ...]
    generator_kinds: tuple[str, ...]
    directions: tuple[SparseVector, ...]
    direction_nnz: int
    maximum_direction_bit_length: int
    action_rank: int
    parameter_pivot_columns: tuple[int, ...]
    parameter_free_columns: tuple[int, ...]
    parameter_kernel_basis: tuple[SparseVector, ...]
    parameter_kernel_nnz: int
    elimination_row_updates: int
    elimination_scalar_updates: int
    elimination_peak_echelon_nnz: int

    def __post_init__(self) -> None:
        canonical = _canonical_n3_source(
            self.source,
            self.matrix_format,
            "sparse action certificate",
            allowed_rings=frozenset({"Q", "GF"}),
        )
        digest = _strict_sha256(
            self.decomposition_sha256, "action certificate source digest"
        )
        if digest != n3_source_sha256(canonical, N3_FORMAT):
            raise N3SparseTangentError("action certificate source digest is incorrect")
        if (type(self.generator_labels) is not tuple
                or type(self.generator_kinds) is not tuple
                or type(self.directions) is not tuple
                or len(self.generator_labels) != N3_ACTION_PARAMETER_COUNT
                or len(self.generator_kinds) != N3_ACTION_PARAMETER_COUNT
                or len(self.directions) != N3_ACTION_PARAMETER_COUNT):
            raise N3SparseTangentError("action certificate generator storage is malformed")
        if any(type(label) is not str or not label.strip() for label in self.generator_labels):
            raise N3SparseTangentError("action certificate has a malformed generator label")
        if any(kind not in {"term_gauge", "sandwich"} for kind in self.generator_kinds):
            raise N3SparseTangentError("action certificate has a malformed generator kind")
        ring = canonical.space.ring
        directions = tuple(
            _canonical_sparse_row(
                direction, N3_VARIABLE_COUNT, ring, "action certificate direction"
            )
            for direction in self.directions
        )
        computed_nnz = sum(len(direction) for direction in directions)
        if type(self.direction_nnz) is not int or self.direction_nnz != computed_nnz \
                or computed_nnz > MAX_N3_ACTION_NNZ:
            raise N3SparseTangentError("action certificate direction nnz is inconsistent")
        computed_bits = max(
            (_scalar_bit_length(value, ring) for direction in directions for _, value in direction),
            default=0,
        )
        if (type(self.maximum_direction_bit_length) is not int
                or self.maximum_direction_bit_length != computed_bits
                or computed_bits > MAX_N3_SCALAR_BIT_LENGTH):
            raise N3SparseTangentError("action direction bit-length account is inconsistent")
        rank_value = _exact_nonnegative_int(self.action_rank, "action tangent rank")
        if rank_value > N3_ACTION_PARAMETER_COUNT:
            raise N3SparseTangentError("action tangent rank exceeds parameter count")
        if (type(self.parameter_pivot_columns) is not tuple
                or type(self.parameter_free_columns) is not tuple
                or len(self.parameter_pivot_columns) != rank_value
                or len(self.parameter_free_columns) != N3_ACTION_PARAMETER_COUNT - rank_value):
            raise N3SparseTangentError("action parameter pivot/free partition is malformed")
        if tuple(sorted(self.parameter_pivot_columns + self.parameter_free_columns)) \
                != tuple(range(N3_ACTION_PARAMETER_COUNT)):
            raise N3SparseTangentError("action parameter pivot/free columns are not a partition")
        for columns, label in (
            (self.parameter_pivot_columns, "action pivot"),
            (self.parameter_free_columns, "action free"),
        ):
            prior = -1
            for column in columns:
                if type(column) is not int or column <= prior:
                    raise N3SparseTangentError(f"{label} columns are not canonical")
                prior = column
        if (type(self.parameter_kernel_basis) is not tuple
                or len(self.parameter_kernel_basis) != len(self.parameter_free_columns)):
            raise N3SparseTangentError("action stabilizer basis has the wrong size")
        kernel = tuple(
            _canonical_sparse_row(
                vector,
                N3_ACTION_PARAMETER_COUNT,
                ring,
                "action parameter kernel vector",
                bit_ceiling=MAX_N3_DEPENDENCY_BIT_LENGTH,
            )
            for vector in self.parameter_kernel_basis
        )
        kernel_nnz = sum(len(vector) for vector in kernel)
        if type(self.parameter_kernel_nnz) is not int \
                or self.parameter_kernel_nnz != kernel_nnz:
            raise N3SparseTangentError("action parameter-kernel nnz is inconsistent")
        for free, vector in zip(self.parameter_free_columns, kernel):
            values = dict(vector)
            for other in self.parameter_free_columns:
                expected = ring.one if other == free else ring.zero
                if values.get(other, ring.zero) != expected:
                    raise N3SparseTangentError(
                        "action stabilizer basis lacks canonical free-coordinate identity"
                    )
        for value, label, ceiling in (
            (self.elimination_row_updates, "action row updates", MAX_N3_ROW_UPDATES),
            (
                self.elimination_scalar_updates,
                "action scalar updates",
                MAX_N3_SCALAR_UPDATES,
            ),
            (
                self.elimination_peak_echelon_nnz,
                "action peak echelon nnz",
                MAX_N3_ECHELON_NNZ,
            ),
        ):
            if _exact_nonnegative_int(value, label) > ceiling:
                raise N3SparseTangentError(f"{label} exceeds its hard ceiling")
        object.__setattr__(self, "source", canonical)
        object.__setattr__(self, "matrix_format", N3_FORMAT)
        object.__setattr__(self, "directions", directions)
        object.__setattr__(self, "parameter_kernel_basis", kernel)

    @property
    def tangent_rank(self) -> int:
        return self.action_rank

    @property
    def stabilizer_dimension(self) -> int:
        return len(self.parameter_kernel_basis)

    def to_data(self) -> dict[str, object]:
        verification = verify_sparse_action_tangents(
            self, self.source, self.matrix_format
        )
        return {
            "kind": "sparse_declared_infinitesimal_action_certificate",
            "matrix_format": {"m": 3, "n": 3, "p": 3},
            "coefficient_field": self.source.space.ring.label,
            "characteristic": self.source.space.ring.characteristic,
            "action_scope": SPARSE_ACTION_SCOPE,
            "term_gauge_generator_count": 46,
            "sandwich_generator_count": 27,
            "parameter_count": N3_ACTION_PARAMETER_COUNT,
            "action_rank": verification.action_rank,
            "stabilizer_dimension": verification.stabilizer_dimension,
            "direction_nnz": self.direction_nnz,
            "maximum_direction_bit_length": self.maximum_direction_bit_length,
            "every_generator_verified_in_Brent_kernel": True,
            "generator_labels": list(self.generator_labels),
            "parameter_pivot_columns": list(self.parameter_pivot_columns),
            "parameter_free_columns": list(self.parameter_free_columns),
            "parameter_kernel_basis": [
                [[column, _scalar_data(value)] for column, value in vector]
                for vector in self.parameter_kernel_basis
            ],
            "decomposition_sha256": self.decomposition_sha256,
            "resource_account": {
                "row_updates": self.elimination_row_updates,
                "scalar_updates": self.elimination_scalar_updates,
                "peak_echelon_nnz": self.elimination_peak_echelon_nnz,
            },
        }


@dataclass(frozen=True)
class SparseActionVerification:
    valid: bool
    action_rank: int
    stabilizer_dimension: int
    parameter_count: int
    every_generator_in_kernel: bool
    decomposition_sha256: str

    def __post_init__(self) -> None:
        if type(self.valid) is not bool or not self.valid \
                or type(self.every_generator_in_kernel) is not bool \
                or not self.every_generator_in_kernel:
            raise N3SparseTangentError("only successful action verifications serialize")
        rank_value = _exact_nonnegative_int(self.action_rank, "verified action rank")
        stabilizer = _exact_nonnegative_int(
            self.stabilizer_dimension, "verified stabilizer dimension"
        )
        if type(self.parameter_count) is not int \
                or self.parameter_count != N3_ACTION_PARAMETER_COUNT \
                or rank_value + stabilizer != self.parameter_count:
            raise N3SparseTangentError("verified action rank/nullity is inconsistent")
        _strict_sha256(self.decomposition_sha256, "verified action source digest")


def build_sparse_action_tangents(
    decomposition: Decomposition,
    matrix_format: MatrixFormat = N3_FORMAT,
) -> SparseActionTangentCertificate:
    canonical = _canonical_n3_source(
        decomposition,
        matrix_format,
        "sparse infinitesimal action",
        allowed_rings=frozenset({"Q", "GF"}),
    )
    labels, kinds, directions, direction_nnz, direction_bits = (
        _construct_sparse_action_directions(canonical)
    )
    action_rows = _transpose_sparse_directions(directions, canonical.space.ring)
    echelon = _sparse_column_rref(
        action_rows,
        N3_ACTION_PARAMETER_COUNT,
        canonical.space.ring,
        "sparse infinitesimal action map",
    )
    pivots, free, kernel, kernel_nnz, _ = _kernel_from_echelon(
        echelon, N3_ACTION_PARAMETER_COUNT, canonical.space.ring
    )
    certificate = SparseActionTangentCertificate(
        canonical,
        N3_FORMAT,
        n3_source_sha256(canonical, N3_FORMAT),
        labels,
        kinds,
        directions,
        direction_nnz,
        direction_bits,
        echelon.rank,
        pivots,
        free,
        kernel,
        kernel_nnz,
        echelon.row_updates,
        echelon.scalar_updates,
        echelon.peak_echelon_nnz,
    )
    verify_sparse_action_tangents(certificate, canonical, N3_FORMAT)
    return certificate


def verify_sparse_action_tangents(
    certificate: SparseActionTangentCertificate,
    decomposition: Decomposition | None = None,
    matrix_format: MatrixFormat | None = None,
) -> SparseActionVerification:
    if type(certificate) is not SparseActionTangentCertificate:
        raise N3SparseTangentError("action verification requires an exact certificate")
    certificate = SparseActionTangentCertificate(
        certificate.source,
        certificate.matrix_format,
        certificate.decomposition_sha256,
        certificate.generator_labels,
        certificate.generator_kinds,
        certificate.directions,
        certificate.direction_nnz,
        certificate.maximum_direction_bit_length,
        certificate.action_rank,
        certificate.parameter_pivot_columns,
        certificate.parameter_free_columns,
        certificate.parameter_kernel_basis,
        certificate.parameter_kernel_nnz,
        certificate.elimination_row_updates,
        certificate.elimination_scalar_updates,
        certificate.elimination_peak_echelon_nnz,
    )
    source = certificate.source if decomposition is None else decomposition
    fmt = certificate.matrix_format if matrix_format is None else matrix_format
    canonical = _canonical_n3_source(
        source,
        fmt,
        "sparse action verification",
        allowed_rings=frozenset({"Q", "GF"}),
    )
    digest = n3_source_sha256(canonical, N3_FORMAT)
    if digest != certificate.decomposition_sha256:
        raise N3SparseTangentError("action certificate is bound to another source")
    stored = _canonical_n3_source(
        certificate.source,
        certificate.matrix_format,
        "stored sparse action source",
        allowed_rings=frozenset({"Q", "GF"}),
    )
    if n3_source_sha256(stored, N3_FORMAT) != digest:
        raise N3SparseTangentError("action certificate stores another source")
    for value, ceiling, label in (
        (
            certificate.elimination_row_updates,
            MAX_N3_ROW_UPDATES,
            "action certificate row updates",
        ),
        (
            certificate.elimination_scalar_updates,
            MAX_N3_SCALAR_UPDATES,
            "action certificate scalar updates",
        ),
        (
            certificate.elimination_peak_echelon_nnz,
            MAX_N3_ECHELON_NNZ,
            "action certificate peak echelon nnz",
        ),
    ):
        _require_resource_ceiling(value, ceiling, label)
    labels, kinds, directions, direction_nnz, direction_bits = (
        _construct_sparse_action_directions(canonical)
    )
    if (
        certificate.generator_labels != labels
        or certificate.generator_kinds != kinds
        or certificate.directions != directions
        or certificate.direction_nnz != direction_nnz
        or certificate.maximum_direction_bit_length != direction_bits
    ):
        raise N3SparseTangentError("action generators do not reconstruct canonically")
    jacobian_rows, _ = _construct_sparse_jacobian_rows(canonical)
    for label, direction in zip(labels, directions):
        if not _sparse_matrix_vector_is_zero(
            jacobian_rows, direction, canonical.space.ring
        ):
            raise N3SparseTangentError(
                f"infinitesimal action generator {label} lies outside ker(J)"
            )
    action_rows = _transpose_sparse_directions(directions, canonical.space.ring)
    echelon = _sparse_column_rref(
        action_rows,
        N3_ACTION_PARAMETER_COUNT,
        canonical.space.ring,
        "independent sparse action verification",
    )
    pivots, free, kernel, kernel_nnz, _ = _kernel_from_echelon(
        echelon, N3_ACTION_PARAMETER_COUNT, canonical.space.ring
    )
    if (
        certificate.action_rank != echelon.rank
        or certificate.parameter_pivot_columns != pivots
        or certificate.parameter_free_columns != free
        or certificate.parameter_kernel_basis != kernel
        or certificate.parameter_kernel_nnz != kernel_nnz
    ):
        raise N3SparseTangentError("action rank or stabilizer kernel is incorrect")
    _require_resource_account(
        certificate.elimination_row_updates,
        echelon.row_updates,
        MAX_N3_ROW_UPDATES,
        "action certificate row updates",
    )
    _require_resource_account(
        certificate.elimination_scalar_updates,
        echelon.scalar_updates,
        MAX_N3_SCALAR_UPDATES,
        "action certificate scalar updates",
    )
    _require_resource_account(
        certificate.elimination_peak_echelon_nnz,
        echelon.peak_echelon_nnz,
        MAX_N3_ECHELON_NNZ,
        "action certificate peak echelon nnz",
    )
    return SparseActionVerification(
        True,
        echelon.rank,
        len(free),
        N3_ACTION_PARAMETER_COUNT,
        True,
        digest,
    )


# Alternate descriptive names accepted by consumers.
build_sparse_action_tangent_certificate = build_sparse_action_tangents
verify_sparse_action_tangent_certificate = verify_sparse_action_tangents


def _exact_q_context() -> AnalysisContext:
    return AnalysisContext(
        base_ring="Q",
        characteristic=0,
        rank_kind="exact_coefficient_rank_of_the_Brent_Jacobian",
        matrix_format="<3,3,3>",
        coefficient_locus="exact_rank_23_Brent_point_from_the_supplied_decomposition",
        support_locus="unrestricted_support_of_the_supplied_exact_decomposition",
        term_locus="ordered_23_slot_nonzero_term_locus",
        equivalence_group="term_gauge_and_three_sandwich_factors_at_Lie_level",
        relation_kind="first_order_tangent_complex_quotient_only",
    )


def _modular_context(prime: int, scheme_name: str) -> AnalysisContext:
    return AnalysisContext(
        base_ring=f"GF({prime})",
        characteristic=prime,
        rank_kind="recomputed_coefficient_rank_in_the_named_prime_field",
        matrix_format="<3,3,3>",
        coefficient_locus=f"declared_modular_reduction_label_{scheme_name}",
        support_locus="support_after_declared_coefficientwise_reduction",
        term_locus="ordered_23_slot_nonzero_term_locus_after_reduction",
        equivalence_group="term_gauge_and_three_sandwich_factors_at_Lie_level",
        relation_kind="field_scoped_first_order_tangent_complex_quotient_only",
    )


@dataclass(frozen=True)
class ExactQTangentReport:
    source: Decomposition
    matrix_format: MatrixFormat
    jacobian: SparseBrentJacobian
    rank_certificate: RationalRankCertificate
    action_certificate: SparseActionTangentCertificate
    first_order_quotient_dimension: int
    analysis_context: AnalysisContext

    def __post_init__(self) -> None:
        canonical = _canonical_n3_source(
            self.source,
            self.matrix_format,
            "exact-Q tangent report",
            allowed_rings=frozenset({"Q"}),
        )
        if type(self.jacobian) is not SparseBrentJacobian \
                or type(self.rank_certificate) is not RationalRankCertificate \
                or type(self.action_certificate) is not SparseActionTangentCertificate:
            raise N3SparseTangentError("exact-Q report requires all typed sparse certificates")
        digest = n3_source_sha256(canonical, N3_FORMAT)
        if (
            self.jacobian.source_sha256 != digest
            or self.rank_certificate.decomposition_sha256 != digest
            or self.action_certificate.decomposition_sha256 != digest
        ):
            raise N3SparseTangentError("exact-Q report certificates have different sources")
        expected = self.rank_certificate.nullity - self.action_certificate.action_rank
        if expected < 0:
            raise N3SparseTangentError("action tangent rank exceeds the Brent kernel dimension")
        if type(self.first_order_quotient_dimension) is not int \
                or self.first_order_quotient_dimension != expected:
            raise N3SparseTangentError("exact-Q first-order quotient is inconsistent")
        if type(self.analysis_context) is not AnalysisContext \
                or self.analysis_context != _exact_q_context():
            raise N3SparseTangentError("exact-Q analysis context is not canonical")
        object.__setattr__(self, "source", canonical)
        object.__setattr__(self, "matrix_format", N3_FORMAT)

    @property
    def jacobian_rank(self) -> int:
        return self.rank_certificate.rank

    @property
    def jacobian_nullity(self) -> int:
        return self.rank_certificate.nullity

    @property
    def orbit_tangent_rank(self) -> int:
        return self.action_certificate.action_rank

    @property
    def stabilizer_dimension(self) -> int:
        return self.action_certificate.stabilizer_dimension

    def to_data(
        self,
        *,
        expected_source_sha256: str | None = None,
    ) -> dict[str, object]:
        verification = verify_exact_q_tangent_report(
            self,
            self.source,
            self.matrix_format,
            expected_source_sha256=expected_source_sha256,
        )
        return {
            "kind": "certified_exact_Q_sparse_N3_tangent_report",
            "analysis_context": self.analysis_context.to_json(),
            "matrix_format": {"m": 3, "n": 3, "p": 3},
            "coefficient_field": "Q",
            "characteristic": 0,
            "slot_count": N3_SLOT_COUNT,
            "equation_count": N3_EQUATION_COUNT,
            "variable_count": N3_VARIABLE_COUNT,
            "jacobian_nnz": self.jacobian.nnz,
            "jacobian_rank": verification.jacobian_rank,
            "jacobian_nullity": verification.jacobian_nullity,
            "rank_lower_and_upper_witnesses_match": True,
            "action_parameter_count": N3_ACTION_PARAMETER_COUNT,
            "orbit_tangent_rank": verification.action_rank,
            "stabilizer_Lie_dimension": verification.stabilizer_dimension,
            "every_infinitesimal_action_generator_in_kernel": True,
            "first_order_quotient_dimension": verification.first_order_quotient_dimension,
            "first_order_only": True,
            "local_dimension_inferred": False,
            "coarse_moduli_dimension_inferred": False,
            "component_dimension_inferred": False,
            "smoothness_proved": False,
            "global_rigidity_or_classification_proved": False,
            "warning": FIRST_ORDER_WARNING,
            "decomposition_sha256": self.rank_certificate.decomposition_sha256,
            "source_sha256": self.rank_certificate.source_sha256,
            "source_sha256_scope": (
                "canonical_decomposition_serialization_not_raw_corpus_bytes"
            ),
            "raw_source_provenance_verified": False,
            "pinned_corpus_identity_verified": False,
            "jacobian": self.jacobian.to_data(),
            "rank_certificate": self.rank_certificate.to_data(
                expected_source_sha256=expected_source_sha256
            ),
            "action_certificate": self.action_certificate.to_data(),
        }


@dataclass(frozen=True)
class ExactQTangentVerification:
    valid: bool
    jacobian_rank: int
    jacobian_nullity: int
    action_rank: int
    stabilizer_dimension: int
    first_order_quotient_dimension: int
    decomposition_sha256: str

    def __post_init__(self) -> None:
        if type(self.valid) is not bool or not self.valid:
            raise N3SparseTangentError("only successful exact-Q report verifications serialize")
        for value, label in (
            (self.jacobian_rank, "verified Jacobian rank"),
            (self.jacobian_nullity, "verified Jacobian nullity"),
            (self.action_rank, "verified action rank"),
            (self.stabilizer_dimension, "verified stabilizer dimension"),
            (self.first_order_quotient_dimension, "verified first-order quotient"),
        ):
            _exact_nonnegative_int(value, label)
        if self.jacobian_rank + self.jacobian_nullity != N3_VARIABLE_COUNT:
            raise N3SparseTangentError("verified exact-Q rank/nullity is inconsistent")
        if self.action_rank + self.stabilizer_dimension != N3_ACTION_PARAMETER_COUNT:
            raise N3SparseTangentError("verified exact-Q action/stabilizer is inconsistent")
        if self.jacobian_nullity - self.action_rank \
                != self.first_order_quotient_dimension:
            raise N3SparseTangentError("verified exact-Q quotient is inconsistent")
        _strict_sha256(self.decomposition_sha256, "verified exact-Q source digest")


def _to_q_source(source: Decomposition, matrix_format: MatrixFormat) -> Decomposition:
    canonical = _canonical_n3_source(
        source,
        matrix_format,
        "exact-Q source preparation",
        allowed_rings=frozenset({"Z", "Q"}),
    )
    if canonical.space.ring.kind == "Q":
        return canonical
    try:
        changed = canonical.base_change(Q)
    except (TensorTypeError, ExactArithmeticError, TypeError, ValueError) as exc:
        raise N3SparseTangentError("integral source could not base-change to Q") from exc
    return _canonical_n3_source(
        changed,
        N3_FORMAT,
        "exact-Q base-changed source",
        allowed_rings=frozenset({"Q"}),
    )


def build_exact_q_tangent_report(
    decomposition: Decomposition,
    matrix_format: MatrixFormat = N3_FORMAT,
    source_sha256: str | None = None,
) -> ExactQTangentReport:
    q_source = _to_q_source(decomposition, matrix_format)
    jacobian = build_sparse_brent_jacobian(q_source, N3_FORMAT)
    rank_certificate = build_rational_rank_certificate(jacobian, source_sha256)
    action_certificate = build_sparse_action_tangents(q_source, N3_FORMAT)
    report = ExactQTangentReport(
        q_source,
        N3_FORMAT,
        jacobian,
        rank_certificate,
        action_certificate,
        rank_certificate.nullity - action_certificate.action_rank,
        _exact_q_context(),
    )
    verify_exact_q_tangent_report(
        report,
        q_source,
        N3_FORMAT,
        expected_source_sha256=rank_certificate.source_sha256,
    )
    return report


def verify_exact_q_tangent_report(
    report: ExactQTangentReport,
    decomposition: Decomposition | None = None,
    matrix_format: MatrixFormat | None = None,
    *,
    expected_source_sha256: str | None = None,
) -> ExactQTangentVerification:
    if type(report) is not ExactQTangentReport:
        raise N3SparseTangentError("exact-Q verification requires an exact report")
    report = ExactQTangentReport(
        report.source,
        report.matrix_format,
        report.jacobian,
        report.rank_certificate,
        report.action_certificate,
        report.first_order_quotient_dimension,
        report.analysis_context,
    )
    source = report.source if decomposition is None else _to_q_source(
        decomposition, report.matrix_format if matrix_format is None else matrix_format
    )
    fmt = report.matrix_format if matrix_format is None else matrix_format
    canonical = _canonical_n3_source(
        source,
        fmt,
        "exact-Q report verification",
        allowed_rings=frozenset({"Q"}),
    )
    digest = n3_source_sha256(canonical, N3_FORMAT)
    stored = _canonical_n3_source(
        report.source,
        report.matrix_format,
        "stored exact-Q report source",
        allowed_rings=frozenset({"Q"}),
    )
    if n3_source_sha256(stored, N3_FORMAT) != digest:
        raise N3SparseTangentError("exact-Q report stores another source")
    _require_analysis_context(
        report.analysis_context, _exact_q_context(), "exact-Q report analysis context"
    )
    jacobian = verify_sparse_brent_jacobian(report.jacobian, canonical, N3_FORMAT)
    rank_result = verify_rational_rank_certificate(
        report.rank_certificate,
        canonical,
        N3_FORMAT,
        expected_source_sha256=expected_source_sha256,
    )
    action_result = verify_sparse_action_tangents(
        report.action_certificate, canonical, N3_FORMAT
    )
    quotient = rank_result.nullity - action_result.action_rank
    if quotient < 0 or quotient != report.first_order_quotient_dimension:
        raise N3SparseTangentError("exact-Q report first-order quotient is incorrect")
    if jacobian.source_sha256 != digest:
        raise N3SparseTangentError("exact-Q report Jacobian verification lost source binding")
    return ExactQTangentVerification(
        True,
        rank_result.rank,
        rank_result.nullity,
        action_result.action_rank,
        action_result.stabilizer_dimension,
        quotient,
        digest,
    )


build_exact_rational_tangent_report = build_exact_q_tangent_report
verify_exact_rational_tangent_report = verify_exact_q_tangent_report


def _strict_scheme_name(value: object) -> str:
    if (type(value) is not str or not value.strip()
            or value != value.strip() or len(value) > MAX_N3_SCHEME_NAME_LENGTH
            or any(ord(character) < 32 for character in value)):
        raise N3SparseTangentError("modular scheme name is malformed or exceeds its ceiling")
    return value


def _prepare_modular_source(
    source: Decomposition,
    matrix_format: MatrixFormat,
    prime: int,
) -> tuple[Decomposition, Decomposition, str]:
    try:
        field = BaseRing.prime_field(prime)
    except (ExactArithmeticError, TypeError, ValueError) as exc:
        raise N3SparseTangentError("modular report requires a supported prime") from exc
    canonical_input = _canonical_n3_source(
        source,
        matrix_format,
        "modular source preparation",
        allowed_rings=frozenset({"Z", "Q", "GF"}),
    )
    input_ring = canonical_input.space.ring
    if input_ring.kind == "GF":
        if input_ring.modulus != prime:
            raise N3SparseTangentError("source field differs from the requested GF(p)")
        modular = canonical_input
        reduction = "source_already_declared_over_the_named_prime_field"
    else:
        try:
            modular = canonical_input.base_change(field)
        except (TensorTypeError, ExactArithmeticError, TypeError, ValueError) as exc:
            raise N3SparseTangentError(
                f"source coefficients cannot be reduced to GF({prime})"
            ) from exc
        reduction = f"declared_coefficientwise_reduction_from_{input_ring.label}"
    modular = _canonical_n3_source(
        modular,
        N3_FORMAT,
        "prepared modular source",
        allowed_rings=frozenset({"GF"}),
    )
    return canonical_input, modular, reduction


@dataclass(frozen=True)
class ModularTangentReport:
    source: Decomposition
    modular_source: Decomposition
    matrix_format: MatrixFormat
    scheme_name: str
    prime: int
    reduction_kind: str
    input_decomposition_sha256: str
    modular_decomposition_sha256: str
    source_sha256: str
    jacobian: SparseBrentJacobian
    modular_rank: int
    modular_nullity: int
    action_certificate: SparseActionTangentCertificate
    first_order_quotient_dimension: int
    elimination_row_updates: int
    elimination_scalar_updates: int
    elimination_peak_echelon_nnz: int
    analysis_context: AnalysisContext

    def __post_init__(self) -> None:
        name = _strict_scheme_name(self.scheme_name)
        canonical_input, modular, reduction = _prepare_modular_source(
            self.source, self.matrix_format, self.prime
        )
        if type(self.modular_source) is not Decomposition:
            raise N3SparseTangentError("modular report has a malformed field source")
        supplied_modular = _canonical_n3_source(
            self.modular_source,
            N3_FORMAT,
            "modular report field source",
            allowed_rings=frozenset({"GF"}),
        )
        input_digest = _strict_sha256(
            self.input_decomposition_sha256, "modular report input digest"
        )
        modular_digest = _strict_sha256(
            self.modular_decomposition_sha256, "modular report field digest"
        )
        source_digest = _strict_sha256(
            self.source_sha256, "modular report decomposition-local source digest"
        )
        if input_digest != n3_source_sha256(canonical_input, N3_FORMAT) \
                or modular_digest != n3_source_sha256(modular, N3_FORMAT):
            raise N3SparseTangentError("modular report source digest is incorrect")
        if source_digest != input_digest:
            raise N3SparseTangentError(
                "generic modular reports cannot authorize raw-source provenance"
            )
        if n3_source_sha256(supplied_modular, N3_FORMAT) != modular_digest:
            raise N3SparseTangentError("modular report stores another field reduction")
        if type(self.reduction_kind) is not str or self.reduction_kind != reduction:
            raise N3SparseTangentError("modular report reduction label is incorrect")
        if type(self.jacobian) is not SparseBrentJacobian \
                or self.jacobian.source_sha256 != modular_digest:
            raise N3SparseTangentError("modular report Jacobian has another source")
        rank_value = _exact_nonnegative_int(self.modular_rank, "modular Jacobian rank")
        nullity_value = _exact_nonnegative_int(
            self.modular_nullity, "modular Jacobian nullity"
        )
        if rank_value + nullity_value != N3_VARIABLE_COUNT:
            raise N3SparseTangentError("modular report rank/nullity is inconsistent")
        if type(self.action_certificate) is not SparseActionTangentCertificate \
                or self.action_certificate.decomposition_sha256 != modular_digest:
            raise N3SparseTangentError("modular report action certificate has another source")
        quotient = nullity_value - self.action_certificate.action_rank
        if quotient < 0 or type(self.first_order_quotient_dimension) is not int \
                or self.first_order_quotient_dimension != quotient:
            raise N3SparseTangentError("modular report first-order quotient is inconsistent")
        for value, label, ceiling in (
            (self.elimination_row_updates, "modular report row updates", MAX_N3_ROW_UPDATES),
            (
                self.elimination_scalar_updates,
                "modular report scalar updates",
                MAX_N3_SCALAR_UPDATES,
            ),
            (
                self.elimination_peak_echelon_nnz,
                "modular report peak echelon nnz",
                MAX_N3_ECHELON_NNZ,
            ),
        ):
            if _exact_nonnegative_int(value, label) > ceiling:
                raise N3SparseTangentError(f"{label} exceeds its hard ceiling")
        if type(self.analysis_context) is not AnalysisContext \
                or self.analysis_context != _modular_context(self.prime, name):
            raise N3SparseTangentError("modular report analysis context is not canonical")
        object.__setattr__(self, "source", canonical_input)
        object.__setattr__(self, "modular_source", modular)
        object.__setattr__(self, "matrix_format", N3_FORMAT)

    @property
    def jacobian_rank(self) -> int:
        return self.modular_rank

    @property
    def jacobian_nullity(self) -> int:
        return self.modular_nullity

    @property
    def orbit_tangent_rank(self) -> int:
        return self.action_certificate.action_rank

    @property
    def stabilizer_dimension(self) -> int:
        return self.action_certificate.stabilizer_dimension

    def to_data(
        self,
        *,
        expected_source_sha256: str | None = None,
        expected_scheme_name: str | None = None,
    ) -> dict[str, object]:
        verification = verify_modular_tangent_report(
            self,
            self.source,
            self.matrix_format,
            expected_source_sha256=expected_source_sha256,
            expected_scheme_name=expected_scheme_name,
        )
        return {
            "kind": "field_scoped_modular_sparse_N3_tangent_report",
            "scheme_name": self.scheme_name,
            "scheme_name_scope": (
                "caller_supplied_analysis_label_not_verified_corpus_identity"
            ),
            "corpus_scheme_identity_verified": False,
            "analysis_context": self.analysis_context.to_json(),
            "matrix_format": {"m": 3, "n": 3, "p": 3},
            "coefficient_field": f"GF({self.prime})",
            "characteristic": self.prime,
            "reduction_kind": self.reduction_kind,
            "slot_count": N3_SLOT_COUNT,
            "equation_count": N3_EQUATION_COUNT,
            "variable_count": N3_VARIABLE_COUNT,
            "jacobian_nnz": self.jacobian.nnz,
            "jacobian_rank": verification.modular_rank,
            "jacobian_nullity": verification.modular_nullity,
            "jacobian_rank_in_named_field": verification.modular_rank,
            "jacobian_nullity_in_named_field": verification.modular_nullity,
            "action_parameter_count": N3_ACTION_PARAMETER_COUNT,
            "orbit_tangent_rank": verification.action_rank,
            "stabilizer_Lie_dimension": verification.stabilizer_dimension,
            "first_order_quotient_dimension": (
                verification.first_order_quotient_dimension
            ),
            "orbit_tangent_rank_in_named_field": verification.action_rank,
            "stabilizer_Lie_dimension_in_named_field": verification.stabilizer_dimension,
            "first_order_quotient_dimension_in_named_field": (
                verification.first_order_quotient_dimension
            ),
            "every_infinitesimal_action_generator_in_kernel": True,
            "rational_rank_inferred": False,
            "characteristic_zero_rank_inferred": False,
            "lift_verified_by_this_report": False,
            "first_order_only": True,
            "local_dimension_inferred": False,
            "coarse_moduli_dimension_inferred": False,
            "component_dimension_inferred": False,
            "smoothness_proved": False,
            "global_rigidity_or_classification_proved": False,
            "warning": FIRST_ORDER_WARNING,
            "input_decomposition_sha256": self.input_decomposition_sha256,
            "modular_decomposition_sha256": self.modular_decomposition_sha256,
            "source_sha256": self.source_sha256,
            "source_sha256_scope": (
                "canonical_input_decomposition_not_raw_corpus_bytes"
            ),
            "raw_source_provenance_verified": False,
            "pinned_corpus_identity_verified": False,
            "jacobian": self.jacobian.to_data(),
            "action_certificate": self.action_certificate.to_data(),
            "resource_account": {
                "row_updates": self.elimination_row_updates,
                "scalar_updates": self.elimination_scalar_updates,
                "peak_echelon_nnz": self.elimination_peak_echelon_nnz,
            },
        }


@dataclass(frozen=True)
class ModularTangentVerification:
    valid: bool
    prime: int
    modular_rank: int
    modular_nullity: int
    action_rank: int
    stabilizer_dimension: int
    first_order_quotient_dimension: int
    modular_decomposition_sha256: str

    def __post_init__(self) -> None:
        if type(self.valid) is not bool or not self.valid:
            raise N3SparseTangentError("only successful modular report verifications serialize")
        try:
            BaseRing.prime_field(self.prime)
        except (ExactArithmeticError, TypeError, ValueError) as exc:
            raise N3SparseTangentError("verified modular field is malformed") from exc
        for value, label in (
            (self.modular_rank, "verified modular rank"),
            (self.modular_nullity, "verified modular nullity"),
            (self.action_rank, "verified modular action rank"),
            (self.stabilizer_dimension, "verified modular stabilizer dimension"),
            (self.first_order_quotient_dimension, "verified modular quotient"),
        ):
            _exact_nonnegative_int(value, label)
        if self.modular_rank + self.modular_nullity != N3_VARIABLE_COUNT \
                or self.action_rank + self.stabilizer_dimension \
                != N3_ACTION_PARAMETER_COUNT \
                or self.modular_nullity - self.action_rank \
                != self.first_order_quotient_dimension:
            raise N3SparseTangentError("verified modular dimensions are inconsistent")
        _strict_sha256(
            self.modular_decomposition_sha256, "verified modular source digest"
        )


def build_modular_tangent_report(
    decomposition: Decomposition,
    matrix_format: MatrixFormat = N3_FORMAT,
    prime: int = DEFAULT_CERTIFICATE_PRIMES[0],
    scheme_name: str = "declared_N3_rank_23_scheme",
    source_sha256: str | None = None,
) -> ModularTangentReport:
    name = _strict_scheme_name(scheme_name)
    canonical_input, modular, reduction = _prepare_modular_source(
        decomposition, matrix_format, prime
    )
    input_digest = n3_source_sha256(canonical_input, N3_FORMAT)
    modular_digest = n3_source_sha256(modular, N3_FORMAT)
    provenance = input_digest
    if source_sha256 is not None:
        supplied_digest = _strict_sha256(
            source_sha256, "modular report expected decomposition digest"
        )
        if supplied_digest != input_digest:
            raise N3SparseTangentError(
                "generic modular construction cannot accept a raw-source digest"
            )
    jacobian = build_sparse_brent_jacobian(modular, N3_FORMAT)
    echelon = _sparse_echelon(
        jacobian.rows,
        N3_VARIABLE_COUNT,
        modular.space.ring,
        "field-scoped modular Jacobian rank",
    )
    action = build_sparse_action_tangents(modular, N3_FORMAT)
    report = ModularTangentReport(
        canonical_input,
        modular,
        N3_FORMAT,
        name,
        prime,
        reduction,
        input_digest,
        modular_digest,
        provenance,
        jacobian,
        echelon.rank,
        N3_VARIABLE_COUNT - echelon.rank,
        action,
        N3_VARIABLE_COUNT - echelon.rank - action.action_rank,
        echelon.row_updates,
        echelon.scalar_updates,
        echelon.peak_echelon_nnz,
        _modular_context(prime, name),
    )
    verify_modular_tangent_report(
        report,
        canonical_input,
        N3_FORMAT,
        expected_source_sha256=provenance,
        expected_scheme_name=name,
    )
    return report


def verify_modular_tangent_report(
    report: ModularTangentReport,
    decomposition: Decomposition | None = None,
    matrix_format: MatrixFormat | None = None,
    *,
    expected_source_sha256: str | None = None,
    expected_scheme_name: str | None = None,
) -> ModularTangentVerification:
    if type(report) is not ModularTangentReport:
        raise N3SparseTangentError("modular verification requires an exact report")
    report = ModularTangentReport(
        report.source,
        report.modular_source,
        report.matrix_format,
        report.scheme_name,
        report.prime,
        report.reduction_kind,
        report.input_decomposition_sha256,
        report.modular_decomposition_sha256,
        report.source_sha256,
        report.jacobian,
        report.modular_rank,
        report.modular_nullity,
        report.action_certificate,
        report.first_order_quotient_dimension,
        report.elimination_row_updates,
        report.elimination_scalar_updates,
        report.elimination_peak_echelon_nnz,
        report.analysis_context,
    )
    name = _strict_scheme_name(report.scheme_name)
    if expected_scheme_name is not None:
        expected_name = _strict_scheme_name(expected_scheme_name)
        if name != expected_name:
            raise N3SparseTangentError(
                "modular report label differs from the independently supplied label"
            )
    source = report.source if decomposition is None else decomposition
    fmt = report.matrix_format if matrix_format is None else matrix_format
    canonical_input, modular, reduction = _prepare_modular_source(
        source, fmt, report.prime
    )
    input_digest = n3_source_sha256(canonical_input, N3_FORMAT)
    modular_digest = n3_source_sha256(modular, N3_FORMAT)
    claimed_input_digest = _strict_sha256(
        report.input_decomposition_sha256, "modular report input digest"
    )
    claimed_modular_digest = _strict_sha256(
        report.modular_decomposition_sha256, "modular report field digest"
    )
    if type(report.reduction_kind) is not str:
        raise N3SparseTangentError("modular report reduction label is malformed")
    if input_digest != claimed_input_digest \
            or modular_digest != claimed_modular_digest \
            or reduction != report.reduction_kind:
        raise N3SparseTangentError("modular report is bound to another source/reduction")
    _require_expected_source_sha256(
        report.source_sha256,
        input_digest,
        expected_source_sha256,
        "modular report provenance",
    )
    stored_input, expected_stored_modular, stored_reduction = _prepare_modular_source(
        report.source, report.matrix_format, report.prime
    )
    stored_modular = _canonical_n3_source(
        report.modular_source,
        N3_FORMAT,
        "stored modular report field source",
        allowed_rings=frozenset({"GF"}),
    )
    if (
        n3_source_sha256(stored_input, N3_FORMAT) != input_digest
        or n3_source_sha256(expected_stored_modular, N3_FORMAT) != modular_digest
        or n3_source_sha256(stored_modular, N3_FORMAT) != modular_digest
        or stored_reduction != reduction
    ):
        raise N3SparseTangentError("modular report stores another source/reduction")
    _require_analysis_context(
        report.analysis_context,
        _modular_context(report.prime, name),
        "modular report analysis context",
    )
    for value, ceiling, label in (
        (
            report.elimination_row_updates,
            MAX_N3_ROW_UPDATES,
            "modular report row updates",
        ),
        (
            report.elimination_scalar_updates,
            MAX_N3_SCALAR_UPDATES,
            "modular report scalar updates",
        ),
        (
            report.elimination_peak_echelon_nnz,
            MAX_N3_ECHELON_NNZ,
            "modular report peak echelon nnz",
        ),
    ):
        _require_resource_ceiling(value, ceiling, label)
    verify_sparse_brent_jacobian(report.jacobian, modular, N3_FORMAT)
    echelon = _sparse_echelon(
        report.jacobian.rows,
        N3_VARIABLE_COUNT,
        modular.space.ring,
        "independent field-scoped modular rank verification",
    )
    action = verify_sparse_action_tangents(
        report.action_certificate, modular, N3_FORMAT
    )
    nullity = N3_VARIABLE_COUNT - echelon.rank
    quotient = nullity - action.action_rank
    if (
        report.modular_rank != echelon.rank
        or report.modular_nullity != nullity
        or report.first_order_quotient_dimension != quotient
    ):
        raise N3SparseTangentError("modular report dimensions fail independent reconstruction")
    _require_resource_account(
        report.elimination_row_updates,
        echelon.row_updates,
        MAX_N3_ROW_UPDATES,
        "modular report row updates",
    )
    _require_resource_account(
        report.elimination_scalar_updates,
        echelon.scalar_updates,
        MAX_N3_SCALAR_UPDATES,
        "modular report scalar updates",
    )
    _require_resource_account(
        report.elimination_peak_echelon_nnz,
        echelon.peak_echelon_nnz,
        MAX_N3_ECHELON_NNZ,
        "modular report peak echelon nnz",
    )
    return ModularTangentVerification(
        True,
        report.prime,
        echelon.rank,
        nullity,
        action.action_rank,
        action.stabilizer_dimension,
        quotient,
        modular_digest,
    )


__all__ = [
    "DEFAULT_CERTIFICATE_PRIMES",
    "ExactQTangentReport",
    "ExactQTangentVerification",
    "FIRST_ORDER_WARNING",
    "MAX_N3_ACTION_NNZ",
    "MAX_N3_DEPENDENCY_BIT_LENGTH",
    "MAX_N3_DEPENDENCY_NNZ",
    "MAX_N3_DEPENDENCY_VECTORS",
    "MAX_N3_ECHELON_NNZ",
    "MAX_N3_JACOBIAN_NNZ",
    "MAX_N3_ROW_UPDATES",
    "MAX_N3_SCALAR_BIT_LENGTH",
    "MAX_N3_SCALAR_UPDATES",
    "ModularMinorLowerWitness",
    "ModularRankLowerWitness",
    "ModularTangentReport",
    "ModularTangentVerification",
    "N3_ACTION_PARAMETER_COUNT",
    "N3_EQUATION_COUNT",
    "N3_FACTOR_DIMENSION",
    "N3_FORMAT",
    "N3_SLOT_COUNT",
    "N3_VARIABLE_COUNT",
    "N3SparseTangentError",
    "RankWitnessVerification",
    "RationalKernelUpperWitness",
    "RationalRankCertificate",
    "RationalRankVerification",
    "RationalRightKernelUpperWitness",
    "SPARSE_ACTION_SCOPE",
    "SPARSE_JACOBIAN_CONSTRUCTION",
    "SparseActionTangentCertificate",
    "SparseActionVerification",
    "SparseBrentJacobian",
    "SparseJacobianVerification",
    "SparseTangentError",
    "build_exact_q_tangent_report",
    "build_exact_rational_tangent_report",
    "build_modular_minor_lower_witness",
    "build_modular_tangent_report",
    "build_rational_kernel_upper_witness",
    "build_rational_rank_certificate",
    "build_sparse_action_tangent_certificate",
    "build_sparse_action_tangents",
    "build_sparse_brent_jacobian",
    "n3_source_sha256",
    "sparse_tangent_resource_preflight",
    "verify_exact_q_tangent_report",
    "verify_exact_rational_tangent_report",
    "verify_modular_minor_lower_witness",
    "verify_modular_tangent_report",
    "verify_rational_kernel_upper_witness",
    "verify_rational_rank_certificate",
    "verify_sparse_action_tangent_certificate",
    "verify_sparse_action_tangents",
    "verify_sparse_brent_jacobian",
]
