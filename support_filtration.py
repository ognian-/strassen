"""Field- and locus-relative support-filtration bounds for U2.

Only support caps one and two over Q or a declared prime field are
preregistered.  A flattening-rank computation supplies a lower bound and an
exact typed presentation supplies an upper bound.  No record is marked exact
without matching complete lower- and upper-bound certificates; in particular,
the cap-two Strassen witness is reported only as ``R_2 <= 7``.

Every report/verifier boundary reconstructs the field, ambient U2 space,
support witness, and exact scalars from primitive storage before making a
claim.  Exact-class shells and subclasses are never accepted as evidence.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product

from brent import naive_decomposition, strassen_decomposition
from exact_linalg import BaseRing, ExactArithmeticError, Scalar, rank
from operations import ExactTensorPresentation, OperationError, matrix_presentation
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
U2_MATRIX_FORMAT_LABEL = canonical_matrix_format(U2_FORMAT)
PREREGISTERED_SUPPORT_CAPS = (1, 2)
MAX_SUPPORT_WITNESS_SLOTS = 64
MAX_FILTRATION_TEXT_LENGTH = 512
FILTRATION_LOCUS = "nonzero_rank_one_factors_with_per_factor_coordinate_support_cap"
FILTRATION_SCOPE = "U2_field_and_declared_coordinate_locus_relative"
FILTRATION_EQUIVALENCE_ACTION = "fixed declared U2 coordinate bases; no quotient action"
FILTRATION_RELATION_KIND = (
    "exact presentation upper bound and exact target-flattening lower bound"
)


class SupportFiltrationError(ValueError):
    """A support-filtration query or certificate is malformed."""


def _bounded_text(value: object, label: str) -> str:
    if (type(value) is not str or not value.strip()
            or len(value) > MAX_FILTRATION_TEXT_LENGTH):
        raise SupportFiltrationError(
            f"{label} must be a nonempty bounded exact string"
        )
    return value


def _canonical_field(value: object) -> BaseRing:
    if type(value) is not BaseRing:
        raise SupportFiltrationError(
            "support filtration requires exact BaseRing storage"
        )
    try:
        kind = value.kind
        modulus = value.modulus
    except AttributeError as exc:
        raise SupportFiltrationError("support-filtration field fields are missing") from exc
    if (type(kind) is not str or kind not in {"Q", "GF"}
            or modulus is not None and type(modulus) is not int):
        raise SupportFiltrationError("support filtration requires Q or GF(p)")
    try:
        return BaseRing(kind, modulus)
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise SupportFiltrationError("support-filtration field is malformed") from exc


def _ring_from_label(value: object) -> BaseRing | None:
    if type(value) is not str:
        return None
    if value == "Z":
        return BaseRing.integers()
    if value == "Q":
        return BaseRing.rationals()
    if value.startswith("GF(") and value.endswith(")"):
        raw = value[3:-1]
        if not raw or not raw.isascii() or not raw.isdigit():
            return None
        try:
            return BaseRing.prime_field(int(raw))
        except (ExactArithmeticError, ValueError):
            return None
    return None


def _ring_key(ring: BaseRing) -> tuple[str, int | None]:
    return ring.kind, ring.modulus


def _canonical_scalar(value: object, ring: BaseRing, label: str) -> Scalar:
    expected_type = Fraction if ring.kind == "Q" else int
    if type(value) is not expected_type:
        raise SupportFiltrationError(f"{label} uses noncanonical scalar storage")
    try:
        canonical = ring.coerce(value)  # type: ignore[arg-type]
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise SupportFiltrationError(f"{label} contains a malformed exact scalar") from exc
    if canonical != value:
        raise SupportFiltrationError(f"{label} changes under canonical field coercion")
    return canonical


def _analysis_context_from_label(
    label: str,
    support_cap: int,
) -> AnalysisContext:
    if type(support_cap) is not int or support_cap < 0:
        raise SupportFiltrationError("support cap must be a nonnegative exact integer")
    ring = _ring_from_label(label)
    supported = ring is not None and ring.kind in {"Q", "GF"}
    try:
        return AnalysisContext(
            base_ring=label,
            characteristic=(ring.characteristic if ring is not None else "undeclared"),
            rank_kind="coordinate-support-filtered ordinary tensor rank bounds",
            matrix_format=U2_MATRIX_FORMAT_LABEL,
            coefficient_locus=(
                f"exact coefficients in {label}"
                if supported else
                f"computation unsupported over {label}; preregistered fields are Q and GF(p)"
            ),
            support_locus=f"{FILTRATION_LOCUS}; per-factor cap {support_cap}",
            term_locus="nonzero rank-one terms",
            equivalence_group=FILTRATION_EQUIVALENCE_ACTION,
            relation_kind=FILTRATION_RELATION_KIND,
        )
    except (TypeError, ValueError, AttributeError) as exc:
        raise SupportFiltrationError("support-filtration analysis context is malformed") from exc


def _analysis_context(ring: BaseRing, support_cap: int) -> AnalysisContext:
    return _analysis_context_from_label(_canonical_field(ring).label, support_cap)


def _space_key(space: object, label: str) -> tuple[object, ...]:
    if (type(space) is not TensorSpace
            or type(space.ring) is not BaseRing
            or type(space.factors) is not tuple
            or type(space.name) is not str):
        raise SupportFiltrationError(f"{label} tensor-space storage is noncanonical")
    ring = _canonical_field(space.ring)
    factors = []
    for factor in space.factors:
        if (type(factor) is not FactorSpace
                or type(factor.name) is not str
                or type(factor.basis) is not tuple
                or any(type(item) is not str for item in factor.basis)):
            raise SupportFiltrationError(f"{label} factor-space storage is noncanonical")
        factors.append((factor.name, factor.basis))
    return _ring_key(ring), tuple(factors), space.name


def _canonical_u2_decomposition(
    value: object,
    ring: BaseRing,
    *,
    label: str,
) -> Decomposition:
    if (type(value) is not Decomposition
            or type(value.space) is not TensorSpace
            or type(value.terms) is not tuple):
        raise SupportFiltrationError(f"{label} decomposition storage is noncanonical")
    if not 1 <= len(value.terms) <= MAX_SUPPORT_WITNESS_SLOTS:
        raise SupportFiltrationError(f"{label} witness slot count is outside its cap")
    expected_space = U2_FORMAT.tensor_space(ring)
    if _space_key(value.space, label) != _space_key(expected_space, label):
        raise SupportFiltrationError(f"{label} is not canonically typed as U2")
    terms = []
    for term_index, term in enumerate(value.terms):
        if (type(term) is not RankOneTerm
                or type(term.space) is not TensorSpace
                or type(term.factors) is not tuple
                or len(term.factors) != 3
                or _space_key(term.space, label) != _space_key(expected_space, label)):
            raise SupportFiltrationError(f"{label} term storage is noncanonical")
        factors = []
        for factor_index, factor in enumerate(term.factors):
            if type(factor) is not tuple or len(factor) != 4:
                raise SupportFiltrationError(f"{label} factor storage is noncanonical")
            factors.append(tuple(
                _canonical_scalar(
                    scalar,
                    ring,
                    f"{label} term {term_index} factor {factor_index}",
                )
                for scalar in factor
            ))
        try:
            terms.append(RankOneTerm(expected_space, tuple(factors)))
        except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
            raise SupportFiltrationError(f"{label} term reconstruction failed") from exc
    try:
        rebuilt = Decomposition(expected_space, tuple(terms))
        rebuilt.require_nonzero_presentation()
        return rebuilt
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise SupportFiltrationError(
            f"{label} must contain only nonzero rank-one terms"
        ) from exc


def _canonical_u2_tensor(
    value: object,
    ring: BaseRing,
    *,
    label: str,
) -> Tensor:
    if type(value) is not Tensor:
        raise SupportFiltrationError(f"{label} requires exact Tensor storage")
    expected_space = U2_FORMAT.tensor_space(ring)
    try:
        entries = value.entries
    except (TypeError, ValueError, AttributeError) as exc:
        raise SupportFiltrationError(f"{label} tensor entries are unavailable") from exc
    if (type(value.space) is not TensorSpace
            or _space_key(value.space, label) != _space_key(expected_space, label)
            or type(entries) is not tuple):
        raise SupportFiltrationError(f"{label} tensor storage is noncanonical")
    rebuilt_entries = []
    coordinates = set()
    for item in entries:
        if type(item) is not tuple or len(item) != 2:
            raise SupportFiltrationError(f"{label} tensor entry is noncanonical")
        coordinate, scalar = item
        if (type(coordinate) is not tuple
                or any(type(index) is not int for index in coordinate)
                or not expected_space.coordinate_is_valid(coordinate)
                or coordinate in coordinates):
            raise SupportFiltrationError(f"{label} tensor coordinate is noncanonical")
        coordinates.add(coordinate)
        coefficient = _canonical_scalar(scalar, ring, f"{label} coefficient")
        if ring.is_zero(coefficient):
            raise SupportFiltrationError(f"{label} stores an explicit zero coefficient")
        rebuilt_entries.append((coordinate, coefficient))
    try:
        rebuilt = Tensor(expected_space, dict(rebuilt_entries))
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise SupportFiltrationError(f"{label} tensor reconstruction failed") from exc
    if tuple(rebuilt_entries) != rebuilt.entries:
        raise SupportFiltrationError(f"{label} tensor entries are not canonically ordered")
    return rebuilt


def _tensor_key(value: Tensor) -> tuple[object, ...]:
    return _space_key(value.space, "tensor key"), value.entries


def _canonical_witness(value: object) -> ExactTensorPresentation:
    if type(value) is not ExactTensorPresentation:
        raise SupportFiltrationError("upper witness requires exact presentation storage")
    try:
        matrix_format = value.matrix_format
        if (type(matrix_format) is not MatrixFormat
                or type(matrix_format.m) is not int
                or type(matrix_format.n) is not int
                or type(matrix_format.p) is not int):
            raise SupportFiltrationError("upper witness matrix format is noncanonical")
        rebuilt_format = MatrixFormat(matrix_format.m, matrix_format.n, matrix_format.p)
        if (rebuilt_format.m, rebuilt_format.n, rebuilt_format.p) != (2, 2, 2):
            raise SupportFiltrationError("upper witness matrix format is not canonical U2")
        if type(value.decomposition) is not Decomposition:
            raise SupportFiltrationError("upper witness decomposition is noncanonical")
        ring = _canonical_field(value.decomposition.space.ring)
        decomposition = _canonical_u2_decomposition(
            value.decomposition, ring, label="support-filtration upper witness"
        )
        target = _canonical_u2_tensor(
            value.target, ring, label="support-filtration upper-witness target"
        )
        provenance = _bounded_text(value.provenance, "upper-witness provenance")
        rebuilt = ExactTensorPresentation(
            decomposition, target, rebuilt_format, provenance
        )
        canonical_target = U2_FORMAT.canonical_target_tensor(ring)
        if _tensor_key(target) != _tensor_key(canonical_target):
            raise SupportFiltrationError(
                "upper witness target is not canonical U2 matrix multiplication"
            )
        return rebuilt
    except SupportFiltrationError:
        raise
    except (OperationError, ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise SupportFiltrationError("upper-witness presentation is malformed") from exc


def _witness_key(value: ExactTensorPresentation) -> tuple[object, ...]:
    return (
        (value.matrix_format.m, value.matrix_format.n, value.matrix_format.p),  # type: ignore[union-attr]
        _ring_key(value.ring),
        tuple(term.factors for term in value.decomposition.terms),
        _tensor_key(value.target),
        value.provenance,
    )


def _tensor_flattening_ranks(tensor: Tensor) -> tuple[int, int, int]:
    if type(tensor) is not Tensor:
        raise SupportFiltrationError(
            "U2 flattening ranks require exact Tensor storage"
        )
    try:
        ring = _canonical_field(tensor.space.ring)
        canonical = _canonical_u2_tensor(tensor, ring, label="flattening target")
        output = []
        for distinguished in range(3):
            other = tuple(factor for factor in range(3) if factor != distinguished)
            rows = []
            for row_coordinate in range(4):
                row = []
                for left, right in product(range(4), repeat=2):
                    coordinate = [0, 0, 0]
                    coordinate[distinguished] = row_coordinate
                    coordinate[other[0]] = left
                    coordinate[other[1]] = right
                    row.append(canonical.coefficient(tuple(coordinate)))
                rows.append(tuple(row))
            output.append(rank(rows, ring))
        return tuple(output)  # type: ignore[return-value]
    except SupportFiltrationError:
        raise
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise SupportFiltrationError("U2 flattening-rank computation failed") from exc


def _factor_support_within(
    presentation: ExactTensorPresentation,
    support_cap: int,
) -> bool:
    if type(support_cap) is not int or support_cap < 0:
        raise SupportFiltrationError("support cap must be a nonnegative exact integer")
    witness = _canonical_witness(presentation)
    ring = witness.ring
    try:
        return all(
            sum(not ring.is_zero(value) for value in factor) <= support_cap
            for term in witness.decomposition.terms
            for factor in term.factors
        )
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise SupportFiltrationError("support-locus verification failed") from exc


@dataclass(frozen=True)
class FiltrationInconclusive:
    coefficient_field: str
    support_cap: int
    preregistered_caps: tuple[int, int]
    status: str
    reason: str
    exact_value: None = None

    def __post_init__(self) -> None:
        if (type(self.coefficient_field) is not str
                or not self.coefficient_field.strip()
                or len(self.coefficient_field) > MAX_FILTRATION_TEXT_LENGTH
                or type(self.support_cap) is not int or self.support_cap < 0
                or type(self.preregistered_caps) is not tuple
                or any(type(value) is not int for value in self.preregistered_caps)
                or self.preregistered_caps != PREREGISTERED_SUPPORT_CAPS
                or type(self.status) is not str
                or self.status not in {"incomplete", "inconclusive"}
                or self.exact_value is not None):
            raise SupportFiltrationError("inconclusive filtration record is malformed")
        _bounded_text(self.reason, "inconclusive filtration reason")

    def to_data(self) -> dict[str, object]:
        record = _canonical_inconclusive(self)
        expected = _expected_inconclusive(record)
        if _inconclusive_key(record) != _inconclusive_key(expected):
            raise SupportFiltrationError(
                "inconclusive filtration does not match the derived query result"
            )
        return {
            "kind": "support_filtration_inconclusive",
            "analysis_context": _analysis_context_from_label(
                expected.coefficient_field, expected.support_cap
            ).to_json(),
            "coefficient_field": expected.coefficient_field,
            "support_cap": expected.support_cap,
            "preregistered_caps": list(expected.preregistered_caps),
            "status": expected.status,
            "reason": expected.reason,
            "exact_value": None,
            "certified_exact": False,
        }


def _canonical_inconclusive(value: object) -> FiltrationInconclusive:
    if type(value) is not FiltrationInconclusive:
        raise SupportFiltrationError("inconclusive report requires its exact type")
    try:
        return FiltrationInconclusive(
            value.coefficient_field,
            value.support_cap,
            value.preregistered_caps,
            value.status,
            value.reason,
            value.exact_value,
        )
    except SupportFiltrationError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise SupportFiltrationError("inconclusive filtration storage is malformed") from exc


def _inconclusive_key(value: FiltrationInconclusive) -> tuple[object, ...]:
    return (
        value.coefficient_field,
        value.support_cap,
        value.preregistered_caps,
        value.status,
        value.reason,
        value.exact_value,
    )


def _expected_inconclusive(
    value: FiltrationInconclusive,
) -> FiltrationInconclusive:
    ring = _ring_from_label(value.coefficient_field)
    query = support_filtration_query(
        ring if ring is not None else object(), value.support_cap
    )
    if type(query) is not FiltrationInconclusive:
        raise SupportFiltrationError(
            "a registered supported support cap cannot be reported as inconclusive"
        )
    if ring is None and value.coefficient_field != "unsupported":
        raise SupportFiltrationError("inconclusive filtration field label is not derivable")
    return query


@dataclass(frozen=True)
class SupportFiltrationRecord:
    coefficient_field: BaseRing
    support_cap: int
    locus: str
    flattening_ranks: tuple[int, int, int]
    lower_bound: int
    upper_bound: int
    upper_witness: ExactTensorPresentation
    bound_status: str
    lower_bound_certified: bool
    upper_bound_certified: bool
    certified_exact: bool
    exact_value: int | None
    scope: str = FILTRATION_SCOPE

    def __post_init__(self) -> None:
        ring = _canonical_field(self.coefficient_field)
        if (type(self.support_cap) is not int
                or self.support_cap not in PREREGISTERED_SUPPORT_CAPS
                or type(self.locus) is not str or self.locus != FILTRATION_LOCUS
                or type(self.flattening_ranks) is not tuple
                or len(self.flattening_ranks) != 3
                or any(type(value) is not int or value < 0
                       for value in self.flattening_ranks)
                or type(self.lower_bound) is not int or self.lower_bound < 0
                or type(self.upper_bound) is not int or self.upper_bound < 0
                or self.lower_bound > self.upper_bound
                or type(self.bound_status) is not str
                or self.bound_status != "certified_interval"
                or type(self.lower_bound_certified) is not bool
                or self.lower_bound_certified is not True
                or type(self.upper_bound_certified) is not bool
                or self.upper_bound_certified is not True
                or type(self.certified_exact) is not bool
                or self.certified_exact is not False
                or self.exact_value is not None
                or type(self.scope) is not str or self.scope != FILTRATION_SCOPE):
            raise SupportFiltrationError(
                "support-filtration certificate schema is malformed"
            )
        witness = _canonical_witness(self.upper_witness)
        if _ring_key(witness.ring) != _ring_key(ring):
            raise SupportFiltrationError("upper witness uses the wrong coefficient field")
        object.__setattr__(self, "coefficient_field", ring)
        object.__setattr__(self, "upper_witness", witness)

    def to_data(self) -> dict[str, object]:
        record = _canonical_record(self)
        verification = verify_support_filtration_record(record)
        if not verification.valid:
            raise SupportFiltrationError(
                "cannot serialize an unverified support-filtration record"
            )
        return {
            "kind": "field_relative_U2_support_filtration_bound",
            "analysis_context": _analysis_context(
                record.coefficient_field, record.support_cap
            ).to_json(),
            "matrix_format": U2_FORMAT.to_json(),
            "coefficient_field": record.coefficient_field.label,
            "locus": record.locus,
            "support_cap": record.support_cap,
            "flattening_ranks": list(record.flattening_ranks),
            "lower_bound": record.lower_bound,
            "upper_bound": record.upper_bound,
            "bound_status": record.bound_status,
            "lower_bound_certificate": "exact_target_flattening_rank",
            "upper_bound_certificate": record.upper_witness.provenance,
            "certified_exact": False,
            "exact_value": None,
            "scope": record.scope,
            "rank_7_lower_bound_used": False,
        }


def _canonical_record(value: object) -> SupportFiltrationRecord:
    if type(value) is not SupportFiltrationRecord:
        raise SupportFiltrationError("filtration verifier requires the exact record type")
    try:
        return SupportFiltrationRecord(
            value.coefficient_field,
            value.support_cap,
            value.locus,
            value.flattening_ranks,
            value.lower_bound,
            value.upper_bound,
            value.upper_witness,
            value.bound_status,
            value.lower_bound_certified,
            value.upper_bound_certified,
            value.certified_exact,
            value.exact_value,
            value.scope,
        )
    except SupportFiltrationError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise SupportFiltrationError("support-filtration record storage is malformed") from exc


def _record_key(value: SupportFiltrationRecord) -> tuple[object, ...]:
    return (
        _ring_key(value.coefficient_field),
        value.support_cap,
        value.locus,
        value.flattening_ranks,
        value.lower_bound,
        value.upper_bound,
        _witness_key(value.upper_witness),
        value.bound_status,
        value.lower_bound_certified,
        value.upper_bound_certified,
        value.certified_exact,
        value.exact_value,
        value.scope,
    )


@dataclass(frozen=True)
class SupportFiltrationVerification:
    valid: bool
    lower_bound: int
    upper_bound: int
    upper_witness_exact: bool
    support_locus_verified: bool
    certified_exact: bool = False

    def __post_init__(self) -> None:
        if (type(self.valid) is not bool
                or type(self.lower_bound) is not int or self.lower_bound < 0
                or type(self.upper_bound) is not int or self.upper_bound < 0
                or self.lower_bound > self.upper_bound
                or type(self.upper_witness_exact) is not bool
                or type(self.support_locus_verified) is not bool
                or type(self.certified_exact) is not bool
                or self.certified_exact is not False):
            raise SupportFiltrationError(
                "support-filtration verification report is malformed"
            )


def support_filtration_query(
    coefficient_field: object,
    support_cap: object,
) -> SupportFiltrationRecord | FiltrationInconclusive:
    if type(support_cap) is not int or support_cap < 0:
        raise SupportFiltrationError("support cap must be a nonnegative exact integer")
    if type(coefficient_field) is not BaseRing:
        return FiltrationInconclusive(
            "unsupported",
            support_cap,
            PREREGISTERED_SUPPORT_CAPS,
            "inconclusive",
            "coefficient field is outside the preregistered exact domain",
        )
    try:
        kind = coefficient_field.kind
        modulus = coefficient_field.modulus
    except AttributeError as exc:
        raise SupportFiltrationError("support-filtration field storage is malformed") from exc
    if type(kind) is not str:
        raise SupportFiltrationError("support-filtration field kind is malformed")
    if kind == "Z":
        try:
            ring = BaseRing(kind, modulus)
        except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
            raise SupportFiltrationError("support-filtration field is malformed") from exc
        return FiltrationInconclusive(
            ring.label,
            support_cap,
            PREREGISTERED_SUPPORT_CAPS,
            "inconclusive",
            "coefficient field is outside the preregistered exact domain",
        )
    ring = _canonical_field(coefficient_field)
    if support_cap not in PREREGISTERED_SUPPORT_CAPS:
        return FiltrationInconclusive(
            ring.label,
            support_cap,
            PREREGISTERED_SUPPORT_CAPS,
            "incomplete",
            "support cap is outside the preregistered finite witness domain",
        )
    try:
        decomposition = (
            naive_decomposition(U2_FORMAT, ring)
            if support_cap == 1
            else strassen_decomposition(ring)
        )
        witness = matrix_presentation(
            decomposition,
            U2_FORMAT,
            provenance=f"support_filtration_cap_{support_cap}_upper_witness",
        )
        canonical_witness = _canonical_witness(witness)
        flattening_ranks = _tensor_flattening_ranks(canonical_witness.target)
        lower_bound = max(flattening_ranks)
        if not _factor_support_within(canonical_witness, support_cap):
            raise SupportFiltrationError(
                "registered upper witness lies outside its support cap"
            )
        return SupportFiltrationRecord(
            ring,
            support_cap,
            FILTRATION_LOCUS,
            flattening_ranks,
            lower_bound,
            canonical_witness.decomposition.slot_count,
            canonical_witness,
            "certified_interval",
            True,
            True,
            False,
            None,
        )
    except SupportFiltrationError:
        raise
    except (OperationError, ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise SupportFiltrationError("support-filtration query failed") from exc


def verify_support_filtration_record(
    record: SupportFiltrationRecord,
) -> SupportFiltrationVerification:
    canonical = _canonical_record(record)
    expected = support_filtration_query(
        canonical.coefficient_field, canonical.support_cap
    )
    if type(expected) is not SupportFiltrationRecord:
        raise SupportFiltrationError("registered filtration domain became inconclusive")
    try:
        expanded = canonical.upper_witness.decomposition.expand()
        canonical_target = U2_FORMAT.canonical_target_tensor(
            canonical.coefficient_field
        )
        witness_exact = (
            _tensor_key(expanded) == _tensor_key(canonical.upper_witness.target)
            == _tensor_key(canonical_target)
        )
        support_ok = _factor_support_within(
            canonical.upper_witness, canonical.support_cap
        )
        valid = (
            _record_key(canonical) == _record_key(expected)
            and witness_exact
            and support_ok
        )
        return SupportFiltrationVerification(
            valid,
            expected.lower_bound,
            expected.upper_bound,
            witness_exact,
            support_ok,
        )
    except SupportFiltrationError:
        raise
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise SupportFiltrationError("support-filtration verification failed") from exc


__all__ = [
    "FILTRATION_EQUIVALENCE_ACTION", "FILTRATION_LOCUS",
    "FILTRATION_RELATION_KIND", "FILTRATION_SCOPE", "FiltrationInconclusive",
    "MAX_SUPPORT_WITNESS_SLOTS", "PREREGISTERED_SUPPORT_CAPS",
    "SupportFiltrationError", "SupportFiltrationRecord",
    "SupportFiltrationVerification", "U2_FORMAT", "U2_MATRIX_FORMAT_LABEL",
    "support_filtration_query", "verify_support_filtration_record",
]
