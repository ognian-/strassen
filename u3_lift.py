"""Bounded, solver-neutral ``U3`` signed-lift export and verification.

This module replaces no legacy search script.  It exports a caller-supplied,
bounded, Brent-valid nonzero ``GF(2)`` presentation of ``<3,3,3>`` as the full
729-equation integral Brent system in a solver-neutral polynomial
representation.  The generated naive 27-term presentation is the deterministic
positive fixture.  A caller may hand an export to an external solver adapter
and return a typed exact certificate.

The verifier does not trust a solver result.  It rebuilds the fixed supports,
checks the certificate's export binding and exact coefficient domains,
evaluates every exported equation over ``Q``, reconstructs every returned
nonzero rank-one term, and performs an independent coefficientwise Brent check.

Each export covers only its fixed representative/support chart.  In particular,
success is not a bounded-support theorem, a general ``GF(2) -> Q`` lift theorem,
or a statement about arbitrary rational/algebraic coefficients.  Solver absence
is returned explicitly and is never interpreted as UNSAT.  Importing this
module performs no I/O, network access, or solver invocation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from hashlib import sha256
import json
import re
from typing import Callable

from brent import (
    BrentSchema,
    check_brent,
    matrix_multiplication_target,
    naive_decomposition,
)
from chart_context import (
    ChartContext,
    ChartContextError,
    canonical_chart_context,
)
from exact_linalg import BaseRing, Q
from tensor_scheme import (
    AnalysisContext,
    Decomposition,
    FactorSpace,
    MatrixFormat,
    RankOneTerm,
    TensorSpace,
)


SCHEMA_VERSION = 1
EXPORT_KIND = "u3_fixed_support_signed_lift_export"
CERTIFICATE_KIND = "u3_signed_lift_returned_certificate"
VERIFICATION_KIND = "u3_signed_lift_certificate_verification"
SOLVER_UNAVAILABLE_KIND = "u3_signed_lift_solver_unavailable"
NAIVE_U3_INSTANCE_ID = "generated_naive_27_u3"

U3_FORMAT = MatrixFormat(3, 3, 3)
GF2 = BaseRing.prime_field(2)
U3_TERM_COUNT = 27
U3_BRENT_EQUATION_COUNT = 729
U3_TARGET_NONZERO_COUNT = 27
U3_SIGN_VARIABLE_COUNT = 81
U3_SCALAR_VARIABLE_COUNT = 27
U3_VARIABLE_COUNT = U3_SIGN_VARIABLE_COUNT + U3_SCALAR_VARIABLE_COUNT
U3_MONOMIAL_COUNT = 27
U3_CERTIFICATE_COEFFICIENT_COUNT = 27 * 3 * 9

# These are allocation/verification ceilings, not empirical timeout settings.
# The naive fixture is much smaller; generic fixed presentations remain bounded.
MAX_U3_TERMS = 256
MAX_U3_EQUATIONS = U3_BRENT_EQUATION_COUNT
MAX_U3_MONOMIALS = 25_000
MAX_U3_VARIABLES = 8_192
MAX_U3_CERTIFICATE_COEFFICIENTS = MAX_U3_TERMS * 3 * 9
MAX_U3_SCALAR_BITS = 4096
MAX_TEXT_LENGTH = 160

_SHA256_RE = re.compile(r"[0-9a-f]{64}")
_FACTOR_TAGS = ("A", "B", "C")
_EXPORT_RELATION = (
    "GF(2) Brent-valid representative support exported for a Q signed-lift solve; "
    "no lift claimed"
)
_VERIFIED_RELATION = (
    "returned exact certificate coefficientwise verifies <3,3,3>; fixed chart only"
)
_UNAVAILABLE_RELATION = (
    "solver absent; satisfiability and unsatisfiability are both unclaimed"
)
_SOURCE_COEFFICIENT_LOCUS = "exact GF(2) coefficients of the fixed source presentation"
_LIFT_COEFFICIENT_LOCUS = (
    "Q-nonzero term scalars with plus-or-minus-one coefficients on fixed supports"
)
_SUPPORT_LOCUS = "fixed U3 coordinate supports supplied by the chart"
_TERM_LOCUS = "nonzero ordered rank-one presentation slots"
_EQUIVALENCE_GROUP = "none; fixed caller-supplied coordinate chart"
_SOLVER_ABSENT_REASON = "no solver adapter was supplied"
_CHART_ID = "naive_u3_27_coordinate_chart"
_CHART_PROVENANCE = "generated canonical naive-27"
_CHART_COVERAGE = "all 27 generated nonzero terms and all 729 Brent equations"


class U3LiftError(ValueError):
    """Malformed, out-of-bounds, or false ``U3`` lift data."""


def _strict_int(value: object, label: str, *, minimum: int, maximum: int) -> int:
    if type(value) is not int or not minimum <= value <= maximum:
        raise U3LiftError(
            f"{label} must be an exact integer in [{minimum}, {maximum}]"
        )
    return value


def _strict_text(value: object, label: str) -> str:
    if (type(value) is not str or not value.strip()
            or len(value) > MAX_TEXT_LENGTH
            or any(ord(character) < 32 for character in value)):
        raise U3LiftError(f"{label} must be a bounded nonempty exact string")
    return value


def _strict_sha256(value: object, label: str) -> str:
    if type(value) is not str or _SHA256_RE.fullmatch(value) is None:
        raise U3LiftError(f"{label} must be a lowercase hexadecimal SHA-256 digest")
    return value


def _stable_sha256(value: object) -> str:
    try:
        payload = json.dumps(
            value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
        ).encode("ascii")
    except (TypeError, ValueError, UnicodeError) as exc:
        raise U3LiftError("lift data is not deterministic JSON") from exc
    return sha256(payload).hexdigest()


def _source_analysis_context(relation_kind: str) -> AnalysisContext:
    return AnalysisContext(
        base_ring="GF(2)",
        characteristic=2,
        rank_kind="ordered Brent presentation slot count",
        matrix_format="<3,3,3>",
        coefficient_locus=_SOURCE_COEFFICIENT_LOCUS,
        support_locus=_SUPPORT_LOCUS,
        term_locus=_TERM_LOCUS,
        equivalence_group=_EQUIVALENCE_GROUP,
        relation_kind=relation_kind,
    )


def _result_analysis_context(relation_kind: str) -> AnalysisContext:
    return AnalysisContext(
        base_ring="Q",
        characteristic=0,
        rank_kind="ordered Brent presentation slot count",
        matrix_format="<3,3,3>",
        coefficient_locus=_LIFT_COEFFICIENT_LOCUS,
        support_locus=_SUPPORT_LOCUS,
        term_locus=_TERM_LOCUS,
        equivalence_group=_EQUIVALENCE_GROUP,
        relation_kind=relation_kind,
    )


def _chart_context(relation_kind: str) -> ChartContext:
    try:
        return canonical_chart_context(ChartContext(
            analysis_context=_source_analysis_context(relation_kind),
            chart_id=_CHART_ID,
            provenance=_CHART_PROVENANCE,
            support_cap=1,
            population_kind="representative_support",
            coverage_scope=_CHART_COVERAGE,
            population_complete=True,
            syndrome_enforced=False,
        ))
    except ChartContextError as exc:
        raise U3LiftError("canonical U3 chart context is malformed") from exc


def u3_lift_chart_context(
    *,
    chart_id: str,
    provenance: str,
    support_cap: int,
    coverage_scope: str,
) -> ChartContext:
    """Build the exact source-chart context required by the generic exporter."""

    try:
        return canonical_chart_context(ChartContext(
            analysis_context=_source_analysis_context(_EXPORT_RELATION),
            chart_id=chart_id,
            provenance=provenance,
            support_cap=support_cap,
            population_kind="representative_support",
            coverage_scope=coverage_scope,
            population_complete=True,
            syndrome_enforced=False,
            chart_only=True,
            descends_to_algorithm_equivalence=False,
        ))
    except ChartContextError as exc:
        raise U3LiftError("U3 source-chart context is malformed") from exc


def _context_key(value: object) -> tuple[object, ...]:
    if type(value) is not AnalysisContext:
        raise U3LiftError("analysis context requires the exact typed representation")
    fields = tuple(getattr(value, key) for key in AnalysisContext._KEYS)
    for index, item in enumerate(fields):
        if index == 1:
            if type(item) is not int or item < 0:
                raise U3LiftError("analysis-context characteristic is noncanonical")
        elif type(item) is not str or not item.strip():
            raise U3LiftError("analysis-context text is noncanonical")
    return fields


def _chart_context_key(value: object) -> tuple[object, ...]:
    if type(value) is not ChartContext:
        raise U3LiftError("U3 lift data requires the exact frozen ChartContext type")
    try:
        rebuilt = canonical_chart_context(value)
    except ChartContextError as exc:
        raise U3LiftError("U3 chart-context storage is malformed") from exc
    return (
        _context_key(rebuilt.analysis_context),
        rebuilt.chart_id,
        rebuilt.provenance,
        rebuilt.support_cap,
        rebuilt.population_kind,
        rebuilt.coverage_scope,
        rebuilt.population_complete,
        rebuilt.syndrome_enforced,
        rebuilt.chart_only,
        rebuilt.descends_to_algorithm_equivalence,
    )


def _validate_source_chart_context(
    value: object,
    *,
    maximum_support_size: int | None = None,
) -> ChartContext:
    if type(value) is not ChartContext:
        raise U3LiftError("U3 source requires the exact frozen ChartContext type")
    try:
        context = canonical_chart_context(value)
    except ChartContextError as exc:
        raise U3LiftError("U3 source chart context is malformed") from exc
    if _context_key(context.analysis_context) != _context_key(
        _source_analysis_context(_EXPORT_RELATION)
    ):
        raise U3LiftError(
            "U3 source chart must declare GF(2), characteristic 2, <3,3,3>, "
            "and the fixed nonzero representative-support locus"
        )
    if (type(context.support_cap) is not int
            or not 1 <= context.support_cap <= 9
            or context.population_kind != "representative_support"
            or context.population_complete is not True
            or context.syndrome_enforced is not False
            or context.chart_only is not True
            or context.descends_to_algorithm_equivalence is not False):
        raise U3LiftError("U3 source chart coverage/scope flags are incompatible")
    if (maximum_support_size is not None
            and context.support_cap < maximum_support_size):
        raise U3LiftError(
            "U3 chart support cap is smaller than a supplied factor support"
        )
    return context


def _format_key(value: object) -> tuple[int, int, int]:
    if (type(value) is not MatrixFormat or type(value.m) is not int
            or type(value.n) is not int or type(value.p) is not int):
        raise U3LiftError("matrix format requires exact canonical storage")
    return value.m, value.n, value.p


@dataclass(frozen=True)
class U3LiftRequest:
    """Typed chart and resource envelope for one fixed U3 presentation."""

    instance_id: str = NAIVE_U3_INSTANCE_ID
    chart_context: ChartContext = field(
        default_factory=lambda: _chart_context(_EXPORT_RELATION)
    )
    max_terms: int = U3_TERM_COUNT
    max_equations: int = U3_BRENT_EQUATION_COUNT
    max_monomials: int = U3_MONOMIAL_COUNT
    max_variables: int = U3_VARIABLE_COUNT
    max_certificate_coefficients: int = U3_CERTIFICATE_COEFFICIENT_COUNT
    max_scalar_bits: int = MAX_U3_SCALAR_BITS

    def __post_init__(self) -> None:
        _strict_text(self.instance_id, "lift instance ID")
        _validate_source_chart_context(self.chart_context)
        _strict_int(self.max_terms, "term ceiling", minimum=1, maximum=MAX_U3_TERMS)
        _strict_int(
            self.max_equations,
            "equation ceiling",
            minimum=1,
            maximum=MAX_U3_EQUATIONS,
        )
        _strict_int(
            self.max_monomials,
            "monomial ceiling",
            minimum=1,
            maximum=MAX_U3_MONOMIALS,
        )
        _strict_int(
            self.max_variables,
            "variable ceiling",
            minimum=1,
            maximum=MAX_U3_VARIABLES,
        )
        _strict_int(
            self.max_certificate_coefficients,
            "certificate-coefficient ceiling",
            minimum=1,
            maximum=MAX_U3_CERTIFICATE_COEFFICIENTS,
        )
        _strict_int(
            self.max_scalar_bits,
            "scalar-bit ceiling",
            minimum=1,
            maximum=MAX_U3_SCALAR_BITS,
        )

    @property
    def resource_limits(self) -> dict[str, int]:
        canonical = _canonical_request(self)
        return _request_limits_data(canonical)

    def to_data(self) -> dict[str, object]:
        canonical = _canonical_request(self)
        return {
            "instance_id": canonical.instance_id,
            "chart_context": canonical.chart_context.to_data(),
            "resource_limits": _request_limits_data(canonical),
            "hard_resource_ceilings": _hard_resource_ceilings_data(),
        }


def _request_key(value: U3LiftRequest) -> tuple[object, ...]:
    if type(value) is not U3LiftRequest:
        raise U3LiftError("lift request requires the exact frozen request type")
    return (
        value.instance_id,
        _chart_context_key(value.chart_context),
        value.max_terms,
        value.max_equations,
        value.max_monomials,
        value.max_variables,
        value.max_certificate_coefficients,
        value.max_scalar_bits,
    )


def _canonical_request(value: object) -> U3LiftRequest:
    if type(value) is not U3LiftRequest:
        raise U3LiftError("lift request requires the exact frozen request type")
    try:
        rebuilt = U3LiftRequest(
            value.instance_id,
            value.chart_context,
            value.max_terms,
            value.max_equations,
            value.max_monomials,
            value.max_variables,
            value.max_certificate_coefficients,
            value.max_scalar_bits,
        )
    except U3LiftError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise U3LiftError("lift request storage is malformed") from exc
    if _request_key(value) != _request_key(rebuilt):
        raise U3LiftError("lift request storage is noncanonical")
    return rebuilt


def _request_limits_data(request: U3LiftRequest) -> dict[str, int]:
    return {
        "terms": request.max_terms,
        "equations": request.max_equations,
        "monomials": request.max_monomials,
        "verification_products": request.max_monomials,
        "variables": request.max_variables,
        "certificate_coefficients": request.max_certificate_coefficients,
        "scalar_bits": request.max_scalar_bits,
    }


def _hard_resource_ceilings_data() -> dict[str, int]:
    return {
        "terms": MAX_U3_TERMS,
        "equations": MAX_U3_EQUATIONS,
        "monomials": MAX_U3_MONOMIALS,
        "verification_products": MAX_U3_MONOMIALS,
        "variables": MAX_U3_VARIABLES,
        "certificate_coefficients": MAX_U3_CERTIFICATE_COEFFICIENTS,
        "scalar_bits": MAX_U3_SCALAR_BITS,
    }


def _preflight_counts(
    request: U3LiftRequest,
    *,
    terms: int,
    equations: int,
    monomials: int,
    variables: int,
    certificate_coefficients: int,
) -> None:
    required = (
        (terms, request.max_terms, "terms"),
        (equations, request.max_equations, "equations"),
        (monomials, request.max_monomials, "monomials/verification products"),
        (variables, request.max_variables, "variables"),
        (
            certificate_coefficients,
            request.max_certificate_coefficients,
            "certificate coefficients",
        ),
    )
    for actual, ceiling, label in required:
        if actual > ceiling:
            raise U3LiftError(
                f"U3 lift export requires {actual} {label}, exceeding "
                f"the request ceiling {ceiling}"
            )


def _space_key(value: object) -> tuple[object, ...]:
    if (type(value) is not TensorSpace or type(value.ring) is not BaseRing
            or type(value.ring.kind) is not str
            or value.ring.modulus is not None and type(value.ring.modulus) is not int
            or type(value.factors) is not tuple or type(value.name) is not str):
        raise U3LiftError("U3 source tensor-space storage is noncanonical")
    factors: list[tuple[str, tuple[str, ...]]] = []
    for factor in value.factors:
        if (type(factor) is not FactorSpace or type(factor.name) is not str
                or type(factor.basis) is not tuple
                or any(type(label) is not str for label in factor.basis)):
            raise U3LiftError("U3 source factor-space storage is noncanonical")
        factors.append((factor.name, factor.basis))
    return (value.ring.kind, value.ring.modulus), tuple(factors), value.name


def _source_usage(source: Decomposition) -> dict[str, int]:
    sign_variables = 0
    monomials = 0
    maximum_support_size = 0
    for term in source.terms:
        term_monomials = 1
        for factor in term.factors:
            support_size = sum(value != 0 for value in factor)
            if support_size == 0:
                raise U3LiftError("U3 source contains a zero rank-one factor")
            sign_variables += support_size
            term_monomials *= support_size
            maximum_support_size = max(maximum_support_size, support_size)
        monomials += term_monomials
        if monomials > MAX_U3_MONOMIALS:
            raise U3LiftError("U3 source exceeds the hard verification-product ceiling")
    terms = len(source.terms)
    scalar_variables = terms
    return {
        "terms": terms,
        "equations": U3_BRENT_EQUATION_COUNT,
        "target_nonzero_coefficients": U3_TARGET_NONZERO_COUNT,
        "monomials": monomials,
        "verification_products": monomials,
        "sign_variables": sign_variables,
        "scalar_variables": scalar_variables,
        "variables": sign_variables + scalar_variables,
        "certificate_coefficients": terms * 3 * 9,
        "maximum_support_size": maximum_support_size,
    }


def _canonical_gf2_source(value: object) -> Decomposition:
    if (type(value) is not Decomposition or type(value.terms) is not tuple
            or not 1 <= len(value.terms) <= MAX_U3_TERMS):
        raise U3LiftError(
            f"U3 source must contain 1 through {MAX_U3_TERMS} exact terms"
        )
    expected_space = U3_FORMAT.tensor_space(GF2)
    if _space_key(value.space) != _space_key(expected_space):
        raise U3LiftError("U3 lift source must inhabit the canonical GF(2) <3,3,3> space")
    rebuilt_terms: list[RankOneTerm] = []
    for term_index, term in enumerate(value.terms):
        if (type(term) is not RankOneTerm or type(term.factors) is not tuple
                or len(term.factors) != 3
                or _space_key(term.space) != _space_key(expected_space)):
            raise U3LiftError(f"U3 source term {term_index} storage is malformed")
        factors: list[tuple[int, ...]] = []
        for factor_index, factor in enumerate(term.factors):
            if (type(factor) is not tuple or len(factor) != 9
                    or any(type(value) is not int or value not in (0, 1)
                           for value in factor)):
                raise U3LiftError(
                    f"U3 source term {term_index} factor {factor_index} is not "
                    "canonical GF(2) storage"
                )
            if not any(factor):
                raise U3LiftError(
                    f"U3 source term {term_index} factor {factor_index} is zero"
                )
            factors.append(factor)
        rebuilt_terms.append(RankOneTerm(expected_space, tuple(factors)))
    rebuilt = Decomposition(expected_space, tuple(rebuilt_terms))
    usage = _source_usage(rebuilt)
    if (usage["variables"] > MAX_U3_VARIABLES
            or usage["certificate_coefficients"] > MAX_U3_CERTIFICATE_COEFFICIENTS):
        raise U3LiftError("U3 source exceeds a hard variable/certificate ceiling")
    if not check_brent(rebuilt, matrix_multiplication_target(U3_FORMAT, GF2)).valid:
        raise U3LiftError("U3 source fails one or more of the 729 GF(2) Brent equations")
    return rebuilt


def _source_key(value: object) -> tuple[object, ...]:
    source = _canonical_gf2_source(value)
    return _space_key(source.space), tuple(term.factors for term in source.terms)


def _source_payload_unchecked(source: Decomposition) -> dict[str, object]:
    return {
        "field": "GF(2)",
        "matrix_format": U3_FORMAT.to_json(),
        "terms": [
            {"factors": [list(factor) for factor in term.factors]}
            for term in source.terms
        ],
    }


def _source_sha256_unchecked(source: Decomposition) -> str:
    return _stable_sha256(_source_payload_unchecked(source))


@dataclass(frozen=True)
class U3LiftTerm:
    """One fixed-support term and its solver-neutral variable names."""

    index: int
    matrix_indices: tuple[int, int, int] | None
    supports: tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]
    scalar_variable: str
    sign_variables: tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]

    def __post_init__(self) -> None:
        _strict_int(self.index, "term index", minimum=0, maximum=MAX_U3_TERMS - 1)
        if (self.matrix_indices is not None
                and (type(self.matrix_indices) is not tuple
                     or len(self.matrix_indices) != 3
                     or any(type(value) is not int or not 0 <= value < 3
                            for value in self.matrix_indices))):
            raise U3LiftError("term matrix indices must be null or a canonical U3 triple")
        if (type(self.supports) is not tuple or len(self.supports) != 3
                or any(type(support) is not tuple or not support
                       or len(support) > 9
                       or any(type(value) is not int or not 0 <= value < 9
                              for value in support)
                       or tuple(sorted(set(support))) != support
                       for support in self.supports)):
            raise U3LiftError("term supports must be canonical nonempty U3 supports")
        _strict_text(self.scalar_variable, "scalar variable")
        if (type(self.sign_variables) is not tuple
                or len(self.sign_variables) != 3
                or any(type(group) is not tuple for group in self.sign_variables)
                or any(len(group) != len(support)
                       for group, support in zip(self.sign_variables, self.supports))
                or any(type(name) is not str or not name.strip()
                       for group in self.sign_variables for name in group)):
            raise U3LiftError("term sign-variable storage is malformed")

    def to_data(self) -> dict[str, object]:
        key = _term_key(self)
        return _term_data_from_key(key)


TermKey = tuple[
    int,
    tuple[int, int, int] | None,
    tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]],
    str,
    tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]],
]


def _term_key(value: object) -> TermKey:
    if type(value) is not U3LiftTerm:
        raise U3LiftError("export terms require the exact frozen term type")
    # Reconstruction catches object.__setattr__ changes to constructor-checked fields.
    try:
        rebuilt = U3LiftTerm(
            value.index,
            value.matrix_indices,
            value.supports,
            value.scalar_variable,
            value.sign_variables,
        )
    except U3LiftError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise U3LiftError("export term storage is malformed") from exc
    return (
        rebuilt.index,
        rebuilt.matrix_indices,
        rebuilt.supports,
        rebuilt.scalar_variable,
        rebuilt.sign_variables,
    )


def _term_data_from_key(key: TermKey) -> dict[str, object]:
    index, matrix_indices, supports, scalar_variable, sign_variables = key
    return {
        "index": index,
        "matrix_indices": None if matrix_indices is None else list(matrix_indices),
        "supports": [list(support) for support in supports],
        "scalar_variable": scalar_variable,
        "sign_variables": [list(group) for group in sign_variables],
    }


@dataclass(frozen=True)
class U3LiftMonomial:
    """One exact coefficient-one monomial in a Brent equation."""

    term_index: int
    coefficient: int
    variables: tuple[str, str, str, str]

    def __post_init__(self) -> None:
        _strict_int(
            self.term_index,
            "monomial term index",
            minimum=0,
            maximum=MAX_U3_TERMS - 1,
        )
        if type(self.coefficient) is not int or self.coefficient != 1:
            raise U3LiftError("lift monomials have the exact integral coefficient one")
        if (type(self.variables) is not tuple or len(self.variables) != 4
                or any(type(value) is not str or not value.strip()
                       or len(value) > MAX_TEXT_LENGTH for value in self.variables)):
            raise U3LiftError("monomial variables must be four canonical names")

    def to_data(self) -> dict[str, object]:
        key = _monomial_key(self)
        return {
            "term_index": key[0],
            "coefficient": key[1],
            "variables": list(key[2]),
        }


MonomialKey = tuple[int, int, tuple[str, str, str, str]]


def _monomial_key(value: object) -> MonomialKey:
    if type(value) is not U3LiftMonomial:
        raise U3LiftError("equation monomials require the exact frozen type")
    try:
        rebuilt = U3LiftMonomial(value.term_index, value.coefficient, value.variables)
    except U3LiftError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise U3LiftError("equation monomial storage is malformed") from exc
    return rebuilt.term_index, rebuilt.coefficient, rebuilt.variables


@dataclass(frozen=True)
class U3BrentEquation:
    """One of the 729 exact coordinate equations."""

    ordinal: int
    coordinate: tuple[int, int, int]
    labels: tuple[str, str, str]
    target_coefficient: int
    monomials: tuple[U3LiftMonomial, ...]

    def __post_init__(self) -> None:
        _strict_int(
            self.ordinal,
            "equation ordinal",
            minimum=0,
            maximum=U3_BRENT_EQUATION_COUNT - 1,
        )
        if (type(self.coordinate) is not tuple or len(self.coordinate) != 3
                or any(type(value) is not int or not 0 <= value < 9
                       for value in self.coordinate)):
            raise U3LiftError("equation coordinate must be a canonical 9x9x9 triple")
        if (type(self.labels) is not tuple or len(self.labels) != 3
                or any(type(value) is not str or not value.strip()
                       for value in self.labels)):
            raise U3LiftError("equation labels must be a canonical triple")
        if type(self.target_coefficient) is not int or self.target_coefficient not in (0, 1):
            raise U3LiftError("U3 target coefficients must be exact zero or one")
        if (type(self.monomials) is not tuple
                or len(self.monomials) > MAX_U3_TERMS
                or any(type(value) is not U3LiftMonomial for value in self.monomials)):
            raise U3LiftError("equation monomial storage is malformed")

    def to_data(self) -> dict[str, object]:
        key = _equation_key(self)
        return _equation_data_from_key(key)


EquationKey = tuple[
    int,
    tuple[int, int, int],
    tuple[str, str, str],
    int,
    tuple[MonomialKey, ...],
]


def _equation_key(value: object) -> EquationKey:
    if type(value) is not U3BrentEquation:
        raise U3LiftError("export equations require the exact frozen equation type")
    if type(value.monomials) is not tuple or len(value.monomials) > MAX_U3_TERMS:
        raise U3LiftError("equation monomial storage exceeds its bound")
    monomial_keys = tuple(_monomial_key(item) for item in value.monomials)
    try:
        rebuilt = U3BrentEquation(
            value.ordinal,
            value.coordinate,
            value.labels,
            value.target_coefficient,
            tuple(
                U3LiftMonomial(term_index, coefficient, variables)
                for term_index, coefficient, variables in monomial_keys
            ),
        )
    except U3LiftError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise U3LiftError("export equation storage is malformed") from exc
    return (
        rebuilt.ordinal,
        rebuilt.coordinate,
        rebuilt.labels,
        rebuilt.target_coefficient,
        monomial_keys,
    )


def _equation_data_from_key(key: EquationKey) -> dict[str, object]:
    ordinal, coordinate, labels, target, monomials = key
    return {
        "ordinal": ordinal,
        "coordinate": list(coordinate),
        "labels": list(labels),
        "target_coefficient": target,
        "relation": "sum(monomials) == target_coefficient",
        "monomials": [
            {
                "term_index": term_index,
                "coefficient": coefficient,
                "variables": list(variables),
            }
            for term_index, coefficient, variables in monomials
        ],
    }


@dataclass(frozen=True)
class U3LiftExport:
    """One complete bounded solver-neutral fixed-support lift instance."""

    request: U3LiftRequest
    source: Decomposition
    matrix_format: MatrixFormat
    chart_context: ChartContext
    terms: tuple[U3LiftTerm, ...]
    equations: tuple[U3BrentEquation, ...]
    solver_neutral: bool = True
    general_lift_proved: bool = False
    unsat_proved: bool = False
    export_sha256: str = field(init=False)

    def __post_init__(self) -> None:
        if type(self.request) is not U3LiftRequest:
            raise U3LiftError("export requires a typed U3 lift request")
        if type(self.source) is not Decomposition:
            raise U3LiftError("export requires a typed GF(2) source presentation")
        if type(self.matrix_format) is not MatrixFormat:
            raise U3LiftError("export requires a typed matrix format")
        if type(self.chart_context) is not ChartContext:
            raise U3LiftError("export requires a typed chart context")
        if (type(self.terms) is not tuple or len(self.terms) > MAX_U3_TERMS
                or any(type(value) is not U3LiftTerm for value in self.terms)):
            raise U3LiftError("export term storage exceeds its hard bound")
        if (type(self.equations) is not tuple or len(self.equations) > MAX_U3_EQUATIONS
                or any(type(value) is not U3BrentEquation for value in self.equations)):
            raise U3LiftError("export equation storage exceeds its hard bound")
        if (self.solver_neutral is not True
                or self.general_lift_proved is not False
                or self.unsat_proved is not False):
            raise U3LiftError("export scope/nonclaim flags are false")
        _preflight_export(self)
        object.__setattr__(self, "export_sha256", _export_sha256_unchecked(self))

    @property
    def term_count(self) -> int:
        return len(self.terms)

    @property
    def nonzero_term_count(self) -> int:
        return len(self.terms)

    @property
    def analysis_context(self) -> AnalysisContext:
        return self.chart_context.analysis_context

    @property
    def equation_count(self) -> int:
        return len(self.equations)

    @property
    def scalar_variables(self) -> tuple[str, ...]:
        return tuple(term.scalar_variable for term in self.terms)

    @property
    def sign_variables(self) -> tuple[str, ...]:
        return tuple(
            variable
            for term in self.terms
            for group in term.sign_variables
            for variable in group
        )

    @property
    def variable_count(self) -> int:
        return len(self.scalar_variables) + len(self.sign_variables)

    @property
    def monomial_count(self) -> int:
        return sum(len(equation.monomials) for equation in self.equations)

    @property
    def resource_usage(self) -> dict[str, int]:
        canonical = verify_u3_lift_export(self)
        return _resource_usage_data(canonical)

    @property
    def sha256(self) -> str:
        return verify_u3_lift_export(self).export_sha256

    @property
    def source_sha256(self) -> str:
        canonical = verify_u3_lift_export(self)
        return _source_sha256_unchecked(canonical.source)

    def to_data(self) -> dict[str, object]:
        canonical = verify_u3_lift_export(self)
        data = _export_payload_unchecked(canonical)
        data["export_sha256"] = canonical.export_sha256
        return data

    def to_json(self) -> str:
        return json.dumps(
            self.to_data(), sort_keys=True, separators=(",", ":"), ensure_ascii=True
        )


def _resource_usage_data(export: U3LiftExport) -> dict[str, int]:
    usage = _source_usage(export.source)
    # These comparisons bind resource accounting to the serialized equation IR.
    equation_monomials = sum(len(equation.monomials) for equation in export.equations)
    target_nonzero = sum(
        equation.target_coefficient != 0 for equation in export.equations
    )
    if (len(export.terms) != usage["terms"]
            or len(export.equations) != usage["equations"]
            or equation_monomials != usage["monomials"]
            or target_nonzero != usage["target_nonzero_coefficients"]
            or len(export.sign_variables) != usage["sign_variables"]
            or len(export.scalar_variables) != usage["scalar_variables"]
            or export.variable_count != usage["variables"]):
        raise U3LiftError("serialized U3 resource accounts differ from the exact source")
    return usage


def _preflight_export(export: U3LiftExport) -> None:
    if type(export) is not U3LiftExport:
        raise U3LiftError("lift export requires the exact frozen export type")
    if (type(export.terms) is not tuple or len(export.terms) > MAX_U3_TERMS
            or any(type(term) is not U3LiftTerm for term in export.terms)
            or type(export.equations) is not tuple
            or len(export.equations) > MAX_U3_EQUATIONS
            or any(type(equation) is not U3BrentEquation
                   for equation in export.equations)):
        raise U3LiftError("U3 export nested storage is malformed or out of bounds")
    if (export.solver_neutral is not True
            or export.general_lift_proved is not False
            or export.unsat_proved is not False):
        raise U3LiftError("U3 export scope/nonclaim flags are false")
    _format_key(export.matrix_format)
    # Reconstruct nested records before resource-account helpers inspect them.
    for term in export.terms:
        _term_key(term)
    for equation in export.equations:
        _equation_key(equation)
    request = _canonical_request(export.request)
    source = _canonical_gf2_source(export.source)
    source_usage = _source_usage(source)
    _validate_source_chart_context(
        export.chart_context,
        maximum_support_size=source_usage["maximum_support_size"],
    )
    if len(export.terms) != source_usage["terms"]:
        raise U3LiftError("U3 export term count differs from its fixed source")
    if len(export.equations) != U3_BRENT_EQUATION_COUNT:
        raise U3LiftError("U3 export must contain exactly 729 Brent equations")
    usage = _resource_usage_data(export)
    _preflight_counts(
        request,
        terms=usage["terms"],
        equations=usage["equations"],
        monomials=usage["monomials"],
        variables=usage["variables"],
        certificate_coefficients=usage["certificate_coefficients"],
    )
    variables = export.scalar_variables + export.sign_variables
    if (len(variables) != len(set(variables))
            or any(type(value) is not str or not value.strip() for value in variables)):
        raise U3LiftError("export variable names are not canonical and unique")


def _export_key(value: U3LiftExport) -> tuple[object, ...]:
    if type(value) is not U3LiftExport:
        raise U3LiftError("lift export requires the exact frozen export type")
    _preflight_export(value)
    return (
        _request_key(value.request),
        _source_key(value.source),
        _format_key(value.matrix_format),
        _chart_context_key(value.chart_context),
        tuple(_term_key(term) for term in value.terms),
        tuple(_equation_key(equation) for equation in value.equations),
        value.solver_neutral,
        value.general_lift_proved,
        value.unsat_proved,
        value.export_sha256,
    )


def _make_term_specs(
    decomposition: Decomposition,
    *,
    naive_fixture: bool,
) -> tuple[U3LiftTerm, ...]:
    specs: list[U3LiftTerm] = []
    for index, term in enumerate(decomposition.terms):
        supports = tuple(
            tuple(position for position, value in enumerate(factor) if value != 0)
            for factor in term.factors
        )
        if len(supports) != 3:
            raise U3LiftError("generated naive term has the wrong arity")
        matrix_indices = None
        if naive_fixture:
            matrix_indices = (
                index // 9,
                (index // 3) % 3,
                index % 3,
            )
        sign_variables = tuple(
            tuple(
                f"sign_{index:03d}_{_FACTOR_TAGS[factor_index]}_{position:02d}"
                for position in support
            )
            for factor_index, support in enumerate(supports)
        )
        specs.append(U3LiftTerm(
            index=index,
            matrix_indices=matrix_indices,
            supports=supports,  # type: ignore[arg-type]
            scalar_variable=f"lambda_{index:03d}",
            sign_variables=sign_variables,  # type: ignore[arg-type]
        ))
    return tuple(specs)


def _make_equations(terms: tuple[U3LiftTerm, ...]) -> tuple[U3BrentEquation, ...]:
    by_coordinate: dict[tuple[int, int, int], list[U3LiftMonomial]] = {}
    for term in terms:
        for first_index, first_variable in zip(term.supports[0], term.sign_variables[0]):
            for second_index, second_variable in zip(
                term.supports[1], term.sign_variables[1]
            ):
                for third_index, third_variable in zip(
                    term.supports[2], term.sign_variables[2]
                ):
                    coordinate = first_index, second_index, third_index
                    by_coordinate.setdefault(coordinate, []).append(U3LiftMonomial(
                        term.index,
                        1,
                        (
                            term.scalar_variable,
                            first_variable,
                            second_variable,
                            third_variable,
                        ),
                    ))
    schema = BrentSchema.for_format(U3_FORMAT)
    if schema.equation_count != U3_BRENT_EQUATION_COUNT:
        raise U3LiftError("integral U3 Brent schema does not contain 729 equations")
    return tuple(
        U3BrentEquation(
            ordinal,
            equation.coordinate,
            equation.labels,
            equation.target_coefficient,
            tuple(by_coordinate.get(equation.coordinate, ())),
        )
        for ordinal, equation in enumerate(schema.equations)
    )


def _naive_gf2_source() -> Decomposition:
    decomposition = naive_decomposition(U3_FORMAT, GF2)
    return _canonical_gf2_source(decomposition)


def _build_export(
    source: Decomposition,
    request: U3LiftRequest,
) -> U3LiftExport:
    canonical_source = _canonical_gf2_source(source)
    usage = _source_usage(canonical_source)
    context = _validate_source_chart_context(
        request.chart_context,
        maximum_support_size=usage["maximum_support_size"],
    )
    _preflight_counts(
        request,
        terms=usage["terms"],
        equations=usage["equations"],
        monomials=usage["monomials"],
        variables=usage["variables"],
        certificate_coefficients=usage["certificate_coefficients"],
    )
    naive_fixture = _source_key(canonical_source) == _source_key(_naive_gf2_source())
    terms = _make_term_specs(canonical_source, naive_fixture=naive_fixture)
    equations = _make_equations(terms)
    export = U3LiftExport(
        request=request,
        source=canonical_source,
        matrix_format=U3_FORMAT,
        chart_context=context,
        terms=terms,
        equations=equations,
        solver_neutral=True,
        general_lift_proved=False,
        unsat_proved=False,
    )
    _preflight_export(export)
    return export


def build_naive_u3_lift_export(
    request: U3LiftRequest | None = None,
) -> U3LiftExport:
    """Generate the complete bounded naive-27 ``U3`` lift export."""

    canonical_request = U3LiftRequest() if request is None else _canonical_request(request)
    if (canonical_request.instance_id != NAIVE_U3_INSTANCE_ID
            or _chart_context_key(canonical_request.chart_context)
            != _chart_context_key(_chart_context(_EXPORT_RELATION))):
        raise U3LiftError("naive U3 wrapper requires the canonical generated chart")
    return _build_export(_naive_gf2_source(), canonical_request)


def export_u3_lift_instance(
    source: Decomposition,
    chart_context: ChartContext,
) -> U3LiftExport:
    """Export one bounded Brent-valid nonzero GF(2) U3 presentation.

    Completeness is only for the caller-supplied representative and its 729
    coordinate equations.  This function does not search for, or prove the
    existence of, a rational/algebraic lift.
    """

    canonical_source = _canonical_gf2_source(source)
    usage = _source_usage(canonical_source)
    context = _validate_source_chart_context(
        chart_context,
        maximum_support_size=usage["maximum_support_size"],
    )
    request = U3LiftRequest(
        instance_id=context.chart_id,
        chart_context=context,
        max_terms=usage["terms"],
        max_equations=usage["equations"],
        max_monomials=usage["monomials"],
        max_variables=usage["variables"],
        max_certificate_coefficients=usage["certificate_coefficients"],
        max_scalar_bits=MAX_U3_SCALAR_BITS,
    )
    return _build_export(canonical_source, request)


def verify_u3_lift_export(export: U3LiftExport) -> U3LiftExport:
    """Rebuild and exactly compare every serialized export claim."""

    if type(export) is not U3LiftExport:
        raise U3LiftError("lift export requires the exact frozen export type")
    _preflight_export(export)
    _strict_sha256(export.export_sha256, "export content digest")
    if export.export_sha256 != _export_sha256_unchecked(export):
        raise U3LiftError("export content digest does not match its frozen payload")
    candidate_key = _export_key(export)
    expected = _build_export(
        _canonical_gf2_source(export.source),
        _canonical_request(export.request),
    )
    if candidate_key != _export_key(expected):
        raise U3LiftError(
            "U3 lift export differs from its canonical bounded GF(2) source export"
        )
    return expected


def _export_payload_unchecked(export: U3LiftExport) -> dict[str, object]:
    request = export.request
    scalar_variables = [
        {
            "name": term.scalar_variable,
            "domain": "Q_nonzero",
            "term_index": term.index,
        }
        for term in export.terms
    ]
    sign_variables = [
        {
            "name": name,
            "domain": [-1, 1],
            "term_index": term.index,
            "factor_index": factor_index,
            "support_coordinate": support_coordinate,
        }
        for term in export.terms
        for factor_index, (support, group) in enumerate(
            zip(term.supports, term.sign_variables)
        )
        for support_coordinate, name in zip(support, group)
    ]
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": EXPORT_KIND,
        "instance_id": request.instance_id,
        "matrix_format": export.matrix_format.to_json(),
        "source_ring": "GF(2)",
        "target_ring": "Q",
        "source_sha256": _source_sha256_unchecked(export.source),
        "source": _source_payload_unchecked(export.source),
        "source_nonzero_presentation_verified": True,
        "source_all_729_brent_equations_verified": True,
        "chart_context": export.chart_context.to_data(),
        "analysis_context": export.analysis_context.to_json(),
        "source_coefficient_locus": _SOURCE_COEFFICIENT_LOCUS,
        "lift_coefficient_locus": _LIFT_COEFFICIENT_LOCUS,
        "support_locus": _SUPPORT_LOCUS,
        "term_locus": _TERM_LOCUS,
        "term_count": len(export.terms),
        "nonzero_term_count": len(export.terms),
        "all_terms_nonzero": True,
        "equation_count": len(export.equations),
        "all_729_brent_equations_exported": True,
        "solver_neutral": export.solver_neutral,
        "general_lift_proved": export.general_lift_proved,
        "unsat_proved": export.unsat_proved,
        "resource_limits": _request_limits_data(request),
        "hard_resource_ceilings": _hard_resource_ceilings_data(),
        "resource_usage": _resource_usage_data(export),
        "resource_preflight_complete": True,
        "variable_domains": {
            "scalar_variables": scalar_variables,
            "sign_variables": sign_variables,
        },
        "terms": [term.to_data() for term in export.terms],
        "equations": [equation.to_data() for equation in export.equations],
    }


def _export_sha256_unchecked(export: U3LiftExport) -> str:
    return _stable_sha256(_export_payload_unchecked(export))


def _fraction(value: object, label: str) -> Fraction:
    if type(value) is int:
        candidate = Fraction(value)
    elif type(value) is Fraction:
        candidate = value
    else:
        raise U3LiftError(f"{label} must be an exact integer or rational")
    if (abs(candidate.numerator).bit_length() > MAX_U3_SCALAR_BITS
            or candidate.denominator.bit_length() > MAX_U3_SCALAR_BITS):
        raise U3LiftError(f"{label} exceeds the global exact-scalar bit bound")
    return candidate


FactorCoefficients = tuple[
    tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]], ...
]


@dataclass(frozen=True)
class U3LiftCertificate:
    """An exact solver-returned signed assignment, not a proof by construction."""

    export_sha256: str
    solver_id: str
    factor_coefficients: FactorCoefficients
    term_scalars: tuple[Fraction, ...]
    chart_context: ChartContext = field(
        default_factory=lambda: _chart_context(_EXPORT_RELATION)
    )
    status: str = "returned_assignment_unverified"
    general_lift_proved: bool = False
    unsat_proved: bool = False
    certificate_sha256: str = field(init=False)

    def __post_init__(self) -> None:
        _strict_sha256(self.export_sha256, "certificate export binding")
        _strict_text(self.solver_id, "solver ID")
        _validate_source_chart_context(self.chart_context)
        if (type(self.factor_coefficients) is not tuple
                or not 1 <= len(self.factor_coefficients) <= MAX_U3_TERMS):
            raise U3LiftError("certificate factor-triple count is outside the hard bound")
        for term in self.factor_coefficients:
            if (type(term) is not tuple or len(term) != 3
                    or any(type(factor) is not tuple or len(factor) != 9
                           for factor in term)
                    or any(type(value) is not int or value not in (-1, 0, 1)
                           for factor in term for value in factor)):
                raise U3LiftError(
                    "certificate factors must be exact length-9 {-1,0,1} vectors"
                )
        if (type(self.term_scalars) is not tuple
                or len(self.term_scalars) != len(self.factor_coefficients)):
            raise U3LiftError("certificate must contain one exact scalar per term")
        normalized = tuple(
            _fraction(value, f"certificate term scalar {index}")
            for index, value in enumerate(self.term_scalars)
        )
        if (self.status != "returned_assignment_unverified"
                or self.general_lift_proved is not False
                or self.unsat_proved is not False):
            raise U3LiftError("certificate status/nonclaim flags are false")
        object.__setattr__(self, "term_scalars", normalized)
        object.__setattr__(
            self, "chart_context", _validate_source_chart_context(self.chart_context)
        )
        object.__setattr__(
            self,
            "certificate_sha256",
            _stable_sha256(_certificate_payload_without_sha_unchecked(self)),
        )

    @property
    def signed_factors(self) -> FactorCoefficients:
        return self.factor_coefficients

    @classmethod
    def for_naive_export(
        cls,
        export: U3LiftExport,
        solver_id: str = "generated_exact_naive_fixture",
    ) -> "U3LiftCertificate":
        """Construct the known all-positive feasible fixture for adapter tests."""

        canonical_export = verify_u3_lift_export(export)
        if _source_key(canonical_export.source) != _source_key(_naive_gf2_source()):
            raise U3LiftError("naive certificate helper requires the generated 27-term source")
        factors = tuple(
            tuple(
                tuple(1 if index in support else 0 for index in range(9))
                for support in term.supports
            )
            for term in canonical_export.terms
        )
        return cls(
            _export_sha256_unchecked(canonical_export),
            solver_id,
            factors,  # type: ignore[arg-type]
            (Fraction(1),) * U3_TERM_COUNT,
            canonical_export.chart_context,
        )

    def to_data(self) -> dict[str, object]:
        canonical = _canonical_certificate(self)
        data = _certificate_payload_without_sha_unchecked(canonical)
        data["certificate_sha256"] = canonical.certificate_sha256
        return data

    def to_json(self) -> str:
        return json.dumps(
            self.to_data(), sort_keys=True, separators=(",", ":"), ensure_ascii=True
        )


def _certificate_payload_without_sha_unchecked(
    certificate: U3LiftCertificate,
) -> dict[str, object]:
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": CERTIFICATE_KIND,
        "status": certificate.status,
        "chart_context": certificate.chart_context.to_data(),
        "export_sha256": certificate.export_sha256,
        "solver_id": certificate.solver_id,
        "factor_coefficients": [
            [list(factor) for factor in term]
            for term in certificate.factor_coefficients
        ],
        "term_scalars": [
            {
                "numerator": scalar.numerator,
                "denominator": scalar.denominator,
            }
            for scalar in certificate.term_scalars
        ],
        "general_lift_proved": certificate.general_lift_proved,
        "unsat_proved": certificate.unsat_proved,
    }


def _certificate_key(value: object) -> tuple[object, ...]:
    (
        export_digest,
        solver_id,
        factors,
        scalars,
        context,
        status,
        general_lift_proved,
        unsat_proved,
        stored_digest,
    ) = _bounded_certificate_fields(value)
    return (
        export_digest,
        solver_id,
        factors,
        scalars,
        status,
        general_lift_proved,
        unsat_proved,
        _chart_context_key(context),
        stored_digest,
    )


BoundedCertificateFields = tuple[
    str,
    str,
    FactorCoefficients,
    tuple[Fraction, ...],
    ChartContext,
    str,
    bool,
    bool,
    str,
]


def _bounded_certificate_fields(value: object) -> BoundedCertificateFields:
    """Rebuild copied certificate storage before serialization or hashing.

    This is intentionally separate from the dataclass constructor: a frozen
    certificate can still be copied and modified with ``object.__setattr__``.
    Consequently every primitive and every nested tuple is bounded here before
    a payload dictionary, decimal integer spelling, or SHA-256 object exists.
    """

    if type(value) is not U3LiftCertificate:
        raise U3LiftError("certificate requires the exact frozen certificate type")
    try:
        export_digest = _strict_sha256(
            value.export_sha256, "certificate export binding"
        )
        solver_id = _strict_text(value.solver_id, "solver ID")
        stored_digest = _strict_sha256(
            value.certificate_sha256, "certificate content digest"
        )
        status = value.status
        general_lift_proved = value.general_lift_proved
        unsat_proved = value.unsat_proved
        raw_factors = value.factor_coefficients
        raw_scalars = value.term_scalars
        raw_context = value.chart_context
    except AttributeError as exc:
        raise U3LiftError("certificate storage is missing a required field") from exc

    if (type(status) is not str or status != "returned_assignment_unverified"
            or general_lift_proved is not False
            or unsat_proved is not False):
        raise U3LiftError("certificate status/nonclaim fields are noncanonical")
    if (type(raw_factors) is not tuple
            or not 1 <= len(raw_factors) <= MAX_U3_TERMS):
        raise U3LiftError("certificate factor-triple count is outside the hard bound")

    rebuilt_factors: list[
        tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]
    ] = []
    for term_index, term in enumerate(raw_factors):
        if type(term) is not tuple or len(term) != 3:
            raise U3LiftError(
                f"certificate term {term_index} must contain three exact factors"
            )
        rebuilt_term: list[tuple[int, ...]] = []
        for factor_index, factor in enumerate(term):
            if type(factor) is not tuple or len(factor) != 9:
                raise U3LiftError(
                    f"certificate term {term_index} factor {factor_index} "
                    "must be an exact length-9 tuple"
                )
            coefficients: list[int] = []
            for coefficient_index, coefficient in enumerate(factor):
                if type(coefficient) is not int or coefficient not in (-1, 0, 1):
                    raise U3LiftError(
                        f"certificate term {term_index} factor {factor_index} "
                        f"coefficient {coefficient_index} is not exact -1, 0, or 1"
                    )
                coefficients.append(coefficient)
            rebuilt_term.append(tuple(coefficients))
        rebuilt_factors.append(tuple(rebuilt_term))  # type: ignore[arg-type]

    if (type(raw_scalars) is not tuple
            or len(raw_scalars) != len(rebuilt_factors)):
        raise U3LiftError("certificate must contain one exact scalar per term")
    rebuilt_scalars: list[Fraction] = []
    for scalar_index, scalar in enumerate(raw_scalars):
        if type(scalar) is not Fraction:
            raise U3LiftError(
                f"copied certificate term scalar {scalar_index} must use canonical Fraction storage"
            )
        try:
            numerator = scalar.numerator
            denominator = scalar.denominator
        except AttributeError as exc:
            raise U3LiftError("certificate rational storage is malformed") from exc
        if (type(numerator) is not int or type(denominator) is not int
                or denominator <= 0):
            raise U3LiftError("certificate rational components are noncanonical")
        if (abs(numerator).bit_length() > MAX_U3_SCALAR_BITS
                or denominator.bit_length() > MAX_U3_SCALAR_BITS):
            raise U3LiftError(
                f"certificate term scalar {scalar_index} exceeds the global "
                "exact-scalar bit bound"
            )
        rebuilt = Fraction(numerator, denominator)
        if (rebuilt.numerator != numerator
                or rebuilt.denominator != denominator):
            raise U3LiftError("certificate rational storage is not reduced canonical form")
        rebuilt_scalars.append(rebuilt)

    context = _validate_source_chart_context(raw_context)
    return (
        export_digest,
        solver_id,
        tuple(rebuilt_factors),
        tuple(rebuilt_scalars),
        context,
        status,
        general_lift_proved,
        unsat_proved,
        stored_digest,
    )


def _canonical_certificate(value: object) -> U3LiftCertificate:
    (
        export_digest,
        solver_id,
        factors,
        scalars,
        context,
        status,
        general_lift_proved,
        unsat_proved,
        stored_digest,
    ) = _bounded_certificate_fields(value)
    try:
        rebuilt = U3LiftCertificate(
            export_digest,
            solver_id,
            factors,
            scalars,
            context,
            status,
            general_lift_proved,
            unsat_proved,
        )
    except U3LiftError:
        raise
    except (TypeError, ValueError, AttributeError, ArithmeticError) as exc:
        raise U3LiftError("certificate storage is malformed") from exc
    if stored_digest != rebuilt.certificate_sha256:
        raise U3LiftError("certificate content digest does not match its bounded payload")
    if _certificate_key(value) != _certificate_key(rebuilt):
        raise U3LiftError("certificate storage is noncanonical")
    return rebuilt


@dataclass(frozen=True)
class U3LiftVerification:
    """A fail-closed result retaining everything needed for re-verification."""

    export: U3LiftExport
    certificate: U3LiftCertificate
    status: str = "verified_feasible"
    equations_verified: int = U3_BRENT_EQUATION_COUNT
    nonzero_terms_verified: int = field(init=False)
    exact_brent_verified: bool = True
    solver_neutral: bool = True
    general_lift_proved: bool = False
    unsat_proved: bool = False

    def __post_init__(self) -> None:
        if type(self.export) is not U3LiftExport or type(self.certificate) is not U3LiftCertificate:
            raise U3LiftError("verification result requires exact typed source objects")
        canonical_export, canonical_certificate = _validate_u3_lift_certificate(
            self.export, self.certificate
        )
        if (_export_key(self.export) != _export_key(canonical_export)
                or _certificate_key(self.certificate)
                != _certificate_key(canonical_certificate)):
            raise U3LiftError("verification result retains noncanonical source objects")
        object.__setattr__(
            self, "nonzero_terms_verified", len(canonical_export.terms)
        )
        if (self.status != "verified_feasible"
                or type(self.equations_verified) is not int
                or self.equations_verified != U3_BRENT_EQUATION_COUNT
                or type(self.nonzero_terms_verified) is not int
                or not 1 <= self.nonzero_terms_verified <= MAX_U3_TERMS
                or self.exact_brent_verified is not True
                or self.solver_neutral is not True
                or self.general_lift_proved is not False
                or self.unsat_proved is not False):
            raise U3LiftError("verification result claims are malformed")

    @property
    def valid(self) -> bool:
        canonical = _verify_u3_lift_certificate(self.export, self.certificate)
        if _verification_key(self) != _verification_key(canonical):
            raise U3LiftError("verification result differs from exact recomputation")
        return True

    @property
    def analysis_context(self) -> AnalysisContext:
        return _result_analysis_context(_VERIFIED_RELATION)

    @property
    def chart_context(self) -> ChartContext:
        source = canonical_chart_context(self.export.chart_context)
        return ChartContext(
            self.analysis_context,
            source.chart_id,
            source.provenance,
            source.support_cap,
            source.population_kind,
            source.coverage_scope,
            source.population_complete,
            source.syndrome_enforced,
            True,
            False,
        )

    def to_data(self) -> dict[str, object]:
        canonical = _verify_u3_lift_certificate(self.export, self.certificate)
        if _verification_key(self) != _verification_key(canonical):
            raise U3LiftError("verification result differs from exact recomputation")
        return _verification_data_unchecked(canonical)

    def to_json(self) -> str:
        return json.dumps(
            self.to_data(), sort_keys=True, separators=(",", ":"), ensure_ascii=True
        )


def _verification_key(value: object) -> tuple[object, ...]:
    if type(value) is not U3LiftVerification:
        raise U3LiftError("verification requires the exact frozen result type")
    return (
        _export_key(value.export),
        _certificate_key(value.certificate),
        value.status,
        value.equations_verified,
        value.nonzero_terms_verified,
        value.exact_brent_verified,
        value.solver_neutral,
        value.general_lift_proved,
        value.unsat_proved,
    )


def _verification_data_unchecked(
    verification: U3LiftVerification,
) -> dict[str, object]:
    export = verification.export
    certificate = verification.certificate
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": VERIFICATION_KIND,
        "status": verification.status,
        "chart_context": verification.chart_context.to_data(),
        "analysis_context": verification.analysis_context.to_json(),
        "export_sha256": _export_sha256_unchecked(export),
        "certificate_sha256": certificate.certificate_sha256,
        "solver_id": certificate.solver_id,
        "equations_verified": verification.equations_verified,
        "nonzero_terms_verified": verification.nonzero_terms_verified,
        "exact_brent_verified": verification.exact_brent_verified,
        "solver_neutral": verification.solver_neutral,
        "general_lift_proved": verification.general_lift_proved,
        "unsat_proved": verification.unsat_proved,
        "resource_usage": _resource_usage_data(export),
        "resource_limits": _request_limits_data(export.request),
        "hard_resource_ceilings": _hard_resource_ceilings_data(),
        "certificate": certificate.to_data(),
    }


def _validate_u3_lift_certificate(
    export: U3LiftExport,
    certificate: U3LiftCertificate,
) -> tuple[U3LiftExport, U3LiftCertificate]:
    # Bound and rebuild untrusted returned data first.  This ordering ensures
    # an oversized copied scalar/coefficient is rejected before even the
    # already-trusted export needs hashing.
    canonical_certificate = _canonical_certificate(certificate)
    canonical_export = verify_u3_lift_export(export)
    export_digest = _export_sha256_unchecked(canonical_export)
    if canonical_certificate.export_sha256 != export_digest:
        raise U3LiftError("returned certificate is bound to a different export")
    if _chart_context_key(canonical_certificate.chart_context) != _chart_context_key(
        canonical_export.chart_context
    ):
        raise U3LiftError("returned certificate chart context differs from its export")

    request = canonical_export.request
    factors = canonical_certificate.factor_coefficients
    scalars = canonical_certificate.term_scalars
    if len(factors) != len(canonical_export.terms):
        raise U3LiftError("returned certificate term count differs from its export")
    for term, term_factors, scalar in zip(canonical_export.terms, factors, scalars):
        if scalar == 0:
            raise U3LiftError("returned certificate contains a zero term scalar")
        if (abs(scalar.numerator).bit_length() > request.max_scalar_bits
                or scalar.denominator.bit_length() > request.max_scalar_bits):
            raise U3LiftError("returned certificate exceeds the request scalar-bit ceiling")
        for factor_index, (factor, expected_support) in enumerate(
            zip(term_factors, term.supports)
        ):
            actual_support = tuple(
                index for index, coefficient in enumerate(factor) if coefficient != 0
            )
            if actual_support != expected_support:
                raise U3LiftError(
                    f"term {term.index} factor {factor_index} changes the exported support"
                )
            if any(factor[index] not in (-1, 1) for index in expected_support):
                raise U3LiftError("nonzero factor coefficients must be plus or minus one")

    equations_checked = 0
    for equation in canonical_export.equations:
        total = Fraction(0)
        first, second, third = equation.coordinate
        for monomial in equation.monomials:
            term_index = monomial.term_index
            term_factors = factors[term_index]
            value = scalars[term_index]
            value *= term_factors[0][first]
            value *= term_factors[1][second]
            value *= term_factors[2][third]
            total += monomial.coefficient * value
        if total != equation.target_coefficient:
            raise U3LiftError(
                f"returned certificate fails Brent equation {equation.ordinal} "
                f"at coordinate {equation.coordinate}"
            )
        equations_checked += 1
    if equations_checked != U3_BRENT_EQUATION_COUNT:
        raise U3LiftError("certificate verifier did not evaluate all 729 equations")

    space = U3_FORMAT.tensor_space(Q)
    reconstructed_terms: list[RankOneTerm] = []
    for scalar, term_factors in zip(scalars, factors):
        first_factor = tuple(scalar * coefficient for coefficient in term_factors[0])
        second_factor = tuple(Fraction(coefficient) for coefficient in term_factors[1])
        third_factor = tuple(Fraction(coefficient) for coefficient in term_factors[2])
        reconstructed_terms.append(RankOneTerm(
            space,
            (first_factor, second_factor, third_factor),
        ))
    decomposition = Decomposition(space, tuple(reconstructed_terms))
    if (decomposition.slot_count != len(canonical_export.terms)
            or not decomposition.is_nonzero_presentation
            or not check_brent(
                decomposition, matrix_multiplication_target(U3_FORMAT, Q)
            ).valid):
        raise U3LiftError("reconstructed returned certificate fails exact Brent verification")

    return canonical_export, canonical_certificate


def _verify_u3_lift_certificate(
    export: U3LiftExport,
    certificate: U3LiftCertificate,
) -> U3LiftVerification:
    canonical_export, canonical_certificate = _validate_u3_lift_certificate(
        export, certificate
    )
    return U3LiftVerification(
        canonical_export,
        canonical_certificate,
        "verified_feasible",
        U3_BRENT_EQUATION_COUNT,
        True,
        True,
        False,
        False,
    )


def verify_u3_lift_certificate(
    export: U3LiftExport,
    certificate: U3LiftCertificate,
) -> U3LiftVerification:
    """Verify a returned assignment exactly; raise on every mismatch."""

    return _verify_u3_lift_certificate(export, certificate)


@dataclass(frozen=True)
class U3SolverUnavailable:
    """Explicit absence result.  It carries no satisfiability conclusion."""

    export: U3LiftExport
    status: str = "solver_unavailable"
    solver_id: None = None
    reason: str = _SOLVER_ABSENT_REASON
    solver_absent: bool = True
    solver_neutral: bool = True
    general_lift_proved: bool = False
    unsat_proved: bool = False

    def __post_init__(self) -> None:
        if type(self.export) is not U3LiftExport:
            raise U3LiftError("solver-absence result requires an exact typed export")
        canonical_export = verify_u3_lift_export(self.export)
        if _export_key(self.export) != _export_key(canonical_export):
            raise U3LiftError("solver-absence result retains a noncanonical export")
        if (self.status != "solver_unavailable" or self.solver_id is not None
                or self.reason != _SOLVER_ABSENT_REASON
                or self.solver_absent is not True
                or self.solver_neutral is not True
                or self.general_lift_proved is not False
                or self.unsat_proved is not False):
            raise U3LiftError("solver-absence result claims are malformed")

    @property
    def analysis_context(self) -> AnalysisContext:
        return _source_analysis_context(_UNAVAILABLE_RELATION)

    @property
    def chart_context(self) -> ChartContext:
        source = canonical_chart_context(self.export.chart_context)
        return ChartContext(
            self.analysis_context,
            source.chart_id,
            source.provenance,
            source.support_cap,
            source.population_kind,
            source.coverage_scope,
            source.population_complete,
            source.syndrome_enforced,
            True,
            False,
        )

    @property
    def certificate(self) -> None:
        return None

    def to_data(self) -> dict[str, object]:
        canonical_export = verify_u3_lift_export(self.export)
        expected = U3SolverUnavailable(canonical_export)
        if _unavailable_key(self) != _unavailable_key(expected):
            raise U3LiftError("solver-absence result differs from canonical recomputation")
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": SOLVER_UNAVAILABLE_KIND,
            "status": expected.status,
            "chart_context": expected.chart_context.to_data(),
            "analysis_context": expected.analysis_context.to_json(),
            "export_sha256": _export_sha256_unchecked(canonical_export),
            "solver_id": None,
            "reason": expected.reason,
            "solver_absent": True,
            "solver_neutral": True,
            "certificate": None,
            "general_lift_proved": False,
            "unsat_proved": False,
            "resource_usage": _resource_usage_data(canonical_export),
            "resource_limits": _request_limits_data(canonical_export.request),
            "hard_resource_ceilings": _hard_resource_ceilings_data(),
        }

    def to_json(self) -> str:
        return json.dumps(
            self.to_data(), sort_keys=True, separators=(",", ":"), ensure_ascii=True
        )


def _unavailable_key(value: object) -> tuple[object, ...]:
    if type(value) is not U3SolverUnavailable:
        raise U3LiftError("solver absence requires the exact frozen result type")
    return (
        _export_key(value.export),
        value.status,
        value.solver_id,
        value.reason,
        value.solver_absent,
        value.solver_neutral,
        value.general_lift_proved,
        value.unsat_proved,
    )


SolverAdapter = Callable[[U3LiftExport], U3LiftCertificate]


def run_u3_lift(
    export: U3LiftExport,
    solver: SolverAdapter | None = None,
) -> U3LiftVerification | U3SolverUnavailable:
    """Run an optional adapter and verify its certificate before returning it.

    The adapter contract is intentionally tiny: a callable receives the typed
    canonical export and must return an exact :class:`U3LiftCertificate`.
    ``None`` means that no adapter is installed.  It returns
    :class:`U3SolverUnavailable`, never an UNSAT result.
    """

    canonical_export = verify_u3_lift_export(export)
    if solver is None:
        return U3SolverUnavailable(canonical_export)
    if not callable(solver):
        raise U3LiftError("solver adapter must be callable or None")
    returned = solver(canonical_export)
    if type(returned) is not U3LiftCertificate:
        raise U3LiftError(
            "solver adapter returned no exact certificate; no UNSAT conclusion follows"
        )
    return verify_u3_lift_certificate(canonical_export, returned)


# Stable public aliases for solver adapters.
export_naive_u3_lift = build_naive_u3_lift_export
verify_returned_u3_certificate = verify_u3_lift_certificate


def main() -> None:
    export = build_naive_u3_lift_export()
    result = verify_u3_lift_certificate(
        export, U3LiftCertificate.for_naive_export(export)
    )
    print(
        "U3 lift interface: PASS; "
        f"terms={result.nonzero_terms_verified}; "
        f"Brent equations={result.equations_verified}; exact naive lift verified"
    )
    print("arbitrary rank-23 support still requires a solver adapter")


__all__ = [
    "U3LiftError",
    "U3LiftRequest",
    "U3LiftTerm",
    "U3LiftMonomial",
    "U3BrentEquation",
    "U3LiftExport",
    "U3LiftCertificate",
    "U3LiftVerification",
    "U3SolverUnavailable",
    "u3_lift_chart_context",
    "export_u3_lift_instance",
    "build_naive_u3_lift_export",
    "export_naive_u3_lift",
    "verify_u3_lift_export",
    "verify_u3_lift_certificate",
    "verify_returned_u3_certificate",
    "run_u3_lift",
]


if __name__ == "__main__":
    main()
