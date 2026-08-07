"""Intrinsic bounded constraint encoder for the open ``r <= 6`` U2 problem.

The module encodes the exact Brent polynomial system, the nonzero rank-one
locus, and the three necessary full-flattening-span conditions.  It verifies
systems and concrete assignments independently.  It does not solve the system
or certify that all assignments are infeasible.

Every public verification/report boundary rebuilds its input from primitive
storage.  In particular, exact-class shells, subclasses, and silently coerced
scalars are not trusted as certificates.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product

from brent import matrix_multiplication_target
from exact_linalg import BaseRing, ExactArithmeticError, Scalar, rank
from scheme_io import canonical_matrix_format
from tensor_scheme import (
    AnalysisContext,
    Decomposition,
    FactorSpace,
    MatrixFormat,
    RankOneTerm,
    TensorSpace,
)


U2_FORMAT = MatrixFormat(2, 2, 2)
U2_MATRIX_FORMAT_LABEL = canonical_matrix_format(U2_FORMAT)
MIN_ENCODED_RANK = 1
MAX_ENCODED_RANK = 6
U2_FACTOR_DIMENSION = 4
U2_BRENT_EQUATION_COUNT = 64
MAX_U2_CONSTRAINT_VARIABLES = MAX_ENCODED_RANK * 3 * U2_FACTOR_DIMENSION
MAX_U2_CONSTRAINT_MONOMIALS = U2_BRENT_EQUATION_COUNT * MAX_ENCODED_RANK
MAX_LOWER_BOUND_TEXT_LENGTH = 512
CONSTRAINT_SCOPE = "intrinsic_U2_r_le_6_encoder_not_an_infeasibility_certificate"
LOWER_BOUND_EQUIVALENCE_ACTION = "none; feasibility is tested in fixed U2 coordinates"
LOWER_BOUND_RELATION_KIND = (
    "Brent coefficient equality with nonzero-term and full factor-span constraints"
)


class LowerBoundError(ValueError):
    """A U2 lower-bound encoding or assignment is malformed."""


def _bounded_text(value: object, label: str) -> str:
    if (type(value) is not str or not value.strip()
            or len(value) > MAX_LOWER_BOUND_TEXT_LENGTH):
        raise LowerBoundError(f"{label} must be a nonempty bounded exact string")
    return value


def _canonical_field(value: object) -> BaseRing:
    if type(value) is not BaseRing:
        raise LowerBoundError("U2 lower-bound constraints require exact BaseRing storage")
    try:
        kind = value.kind
        modulus = value.modulus
    except AttributeError as exc:
        raise LowerBoundError("lower-bound coefficient-field fields are missing") from exc
    if (type(kind) is not str or kind not in {"Q", "GF"}
            or modulus is not None and type(modulus) is not int):
        raise LowerBoundError("U2 lower-bound constraints require Q or GF(p)")
    try:
        return BaseRing(kind, modulus)
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise LowerBoundError("lower-bound coefficient field is malformed") from exc


def _field_from_label(value: object) -> BaseRing | None:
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
        raise LowerBoundError(f"{label} uses noncanonical scalar storage")
    try:
        canonical = ring.coerce(value)  # type: ignore[arg-type]
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise LowerBoundError(f"{label} contains a malformed exact scalar") from exc
    if canonical != value:
        raise LowerBoundError(f"{label} changes under canonical field coercion")
    return canonical


def _analysis_context_from_label(label: str) -> AnalysisContext:
    ring = _field_from_label(label)
    supported = ring is not None and ring.kind in {"Q", "GF"}
    try:
        return AnalysisContext(
            base_ring=label,
            characteristic=(ring.characteristic if ring is not None else "undeclared"),
            rank_kind="ordinary tensor rank feasibility for declared rank bound",
            matrix_format=U2_MATRIX_FORMAT_LABEL,
            coefficient_locus=(
                f"exact coefficients in {label}"
                if supported else
                f"computation unsupported over {label}; preregistered fields are Q and GF(p)"
            ),
            support_locus="unrestricted coordinate support",
            term_locus="nonzero rank-one terms",
            equivalence_group=LOWER_BOUND_EQUIVALENCE_ACTION,
            relation_kind=LOWER_BOUND_RELATION_KIND,
        )
    except (TypeError, ValueError, AttributeError) as exc:
        raise LowerBoundError("lower-bound analysis context is malformed") from exc


def _analysis_context(ring: BaseRing) -> AnalysisContext:
    return _analysis_context_from_label(_canonical_field(ring).label)


def _space_primitive_key(space: object) -> tuple[object, ...]:
    if (type(space) is not TensorSpace
            or type(space.ring) is not BaseRing
            or type(space.factors) is not tuple
            or type(space.name) is not str):
        raise LowerBoundError("U2 tensor-space storage is noncanonical")
    ring = _canonical_field(space.ring)
    factors = []
    for factor in space.factors:
        if (type(factor) is not FactorSpace
                or type(factor.name) is not str
                or type(factor.basis) is not tuple
                or any(type(item) is not str for item in factor.basis)):
            raise LowerBoundError("U2 factor-space storage is noncanonical")
        factors.append((factor.name, factor.basis))
    return _ring_key(ring), tuple(factors), space.name


def _canonical_u2_decomposition(
    source: object,
    *,
    slot_count: int | None = None,
) -> Decomposition:
    try:
        if (type(source) is not Decomposition
                or type(source.space) is not TensorSpace
                or type(source.terms) is not tuple):
            raise LowerBoundError(
                "constraint decomposition requires exact canonical storage"
            )
        ring = _canonical_field(source.space.ring)
        expected_space = U2_FORMAT.tensor_space(ring)
        if _space_primitive_key(source.space) != _space_primitive_key(expected_space):
            raise LowerBoundError("constraint decomposition is not canonically typed as U2")
        if (len(source.terms) > MAX_ENCODED_RANK
                or slot_count is not None and len(source.terms) != slot_count):
            raise LowerBoundError("constraint decomposition has the wrong slot count")
        terms = []
        for term_index, term in enumerate(source.terms):
            if (type(term) is not RankOneTerm
                    or type(term.space) is not TensorSpace
                    or type(term.factors) is not tuple
                    or len(term.factors) != 3
                    or _space_primitive_key(term.space)
                    != _space_primitive_key(expected_space)):
                raise LowerBoundError("constraint term storage is noncanonical")
            factors = []
            for factor_index, factor in enumerate(term.factors):
                if type(factor) is not tuple or len(factor) != U2_FACTOR_DIMENSION:
                    raise LowerBoundError("constraint factor storage is noncanonical")
                factors.append(tuple(
                    _canonical_scalar(
                        value,
                        ring,
                        f"constraint term {term_index} factor {factor_index}",
                    )
                    for value in factor
                ))
            terms.append(RankOneTerm(expected_space, tuple(factors)))
        return Decomposition(expected_space, tuple(terms))
    except LowerBoundError:
        raise
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise LowerBoundError("constraint decomposition is malformed") from exc


@dataclass(frozen=True)
class LowerBoundCoverage:
    coefficient_field: str
    requested_rank: int
    encoded_ranks: tuple[int, ...]
    status: str
    exhaustive: bool
    rank_le_6_excluded: bool
    reason: str

    def __post_init__(self) -> None:
        if (type(self.coefficient_field) is not str
                or not self.coefficient_field.strip()
                or len(self.coefficient_field) > MAX_LOWER_BOUND_TEXT_LENGTH
                or type(self.requested_rank) is not int
                or self.requested_rank < 0
                or type(self.encoded_ranks) is not tuple
                or any(type(value) is not int for value in self.encoded_ranks)
                or self.encoded_ranks != tuple(range(1, 7))
                or type(self.status) is not str
                or self.status not in {
                    "encoded_not_solved", "outside_domain", "inconclusive"
                }
                or type(self.exhaustive) is not bool or self.exhaustive is not False
                or type(self.rank_le_6_excluded) is not bool
                or self.rank_le_6_excluded is not False):
            raise LowerBoundError("lower-bound coverage record is malformed")
        _bounded_text(self.reason, "lower-bound coverage reason")

    def to_data(self) -> dict[str, object]:
        coverage = _canonical_coverage(self)
        expected = _expected_coverage(coverage)
        if _coverage_key(coverage) != _coverage_key(expected):
            raise LowerBoundError(
                "lower-bound coverage does not match the derived coverage result"
            )
        return {
            "analysis_context": _analysis_context_from_label(
                expected.coefficient_field
            ).to_json(),
            "coefficient_field": expected.coefficient_field,
            "requested_rank": expected.requested_rank,
            "encoded_ranks": list(expected.encoded_ranks),
            "status": expected.status,
            "exhaustive": False,
            "rank_le_6_excluded": False,
            "global_lower_bound_status": "OPEN",
            "reason": expected.reason,
        }


def _canonical_coverage(value: object) -> LowerBoundCoverage:
    if type(value) is not LowerBoundCoverage:
        raise LowerBoundError("lower-bound coverage requires the exact record type")
    try:
        return LowerBoundCoverage(
            value.coefficient_field,
            value.requested_rank,
            value.encoded_ranks,
            value.status,
            value.exhaustive,
            value.rank_le_6_excluded,
            value.reason,
        )
    except LowerBoundError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise LowerBoundError("lower-bound coverage storage is malformed") from exc


def _coverage_key(value: LowerBoundCoverage) -> tuple[object, ...]:
    return (
        value.coefficient_field,
        value.requested_rank,
        value.encoded_ranks,
        value.status,
        value.exhaustive,
        value.rank_le_6_excluded,
        value.reason,
    )


def _expected_coverage(value: LowerBoundCoverage) -> LowerBoundCoverage:
    ring = _field_from_label(value.coefficient_field)
    if ring is not None:
        return lower_bound_coverage(ring, value.requested_rank)
    if value.coefficient_field == "unsupported":
        return lower_bound_coverage(object(), value.requested_rank)
    raise LowerBoundError("lower-bound coverage field label is not derivable")


def lower_bound_coverage(ring: object, requested_rank: object) -> LowerBoundCoverage:
    if type(requested_rank) is not int or requested_rank < 0:
        raise LowerBoundError("lower-bound coverage rank must be nonnegative")
    if type(ring) is not BaseRing:
        return LowerBoundCoverage(
            "unsupported", requested_rank, tuple(range(1, 7)), "inconclusive",
            False, False,
            "coefficient field is outside the preregistered exact domain",
        )
    try:
        kind = ring.kind
    except AttributeError as exc:
        raise LowerBoundError("lower-bound coverage ring storage is malformed") from exc
    if type(kind) is not str:
        raise LowerBoundError("lower-bound coverage ring kind is malformed")
    if kind not in {"Q", "GF"}:
        if kind == "Z":
            try:
                label = BaseRing(ring.kind, ring.modulus).label
            except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
                raise LowerBoundError("lower-bound coverage ring is malformed") from exc
            return LowerBoundCoverage(
                label, requested_rank, tuple(range(1, 7)), "inconclusive",
                False, False,
                "coefficient field is outside the preregistered exact domain",
            )
        raise LowerBoundError("lower-bound coverage ring is malformed")
    canonical = _canonical_field(ring)
    if not MIN_ENCODED_RANK <= requested_rank <= MAX_ENCODED_RANK:
        return LowerBoundCoverage(
            canonical.label, requested_rank, tuple(range(1, 7)), "outside_domain",
            False, False,
            "requested rank is outside the preregistered r<=6 encoder domain",
        )
    return LowerBoundCoverage(
        canonical.label, requested_rank, tuple(range(1, 7)), "encoded_not_solved",
        False, False,
        "the exact finite constraint system is encoded but not exhaustively solved",
    )


@dataclass(frozen=True)
class ConstraintVariable:
    index: int
    slot: int
    factor: int
    coordinate: int
    name: str

    def __post_init__(self) -> None:
        if (type(self.index) is not int or self.index < 0
                or type(self.slot) is not int or not 0 <= self.slot < MAX_ENCODED_RANK
                or type(self.factor) is not int or not 0 <= self.factor < 3
                or type(self.coordinate) is not int
                or not 0 <= self.coordinate < U2_FACTOR_DIMENSION):
            raise LowerBoundError("constraint variable schema is malformed")
        _bounded_text(self.name, "constraint variable name")


def _canonical_variable(value: object) -> ConstraintVariable:
    if type(value) is not ConstraintVariable:
        raise LowerBoundError("constraint variables require the exact record type")
    try:
        return ConstraintVariable(
            value.index, value.slot, value.factor, value.coordinate, value.name
        )
    except LowerBoundError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise LowerBoundError("constraint variable storage is malformed") from exc


@dataclass(frozen=True)
class BrentPolynomialConstraint:
    coordinate: tuple[int, int, int]
    monomials: tuple[tuple[int, int, int], ...]
    target_coefficient: Scalar

    def __post_init__(self) -> None:
        if (type(self.coordinate) is not tuple or len(self.coordinate) != 3
                or any(type(value) is not int or not 0 <= value < 4
                       for value in self.coordinate)
                or type(self.monomials) is not tuple
                or not 1 <= len(self.monomials) <= MAX_ENCODED_RANK
                or any(type(term) is not tuple or len(term) != 3
                       or any(type(index) is not int
                              or not 0 <= index < MAX_U2_CONSTRAINT_VARIABLES
                              for index in term)
                       for term in self.monomials)
                or type(self.target_coefficient) not in (int, Fraction)):
            raise LowerBoundError("Brent polynomial constraint schema is malformed")


def _canonical_constraint(
    value: object,
    ring: BaseRing,
) -> BrentPolynomialConstraint:
    if type(value) is not BrentPolynomialConstraint:
        raise LowerBoundError("Brent constraints require the exact record type")
    try:
        coordinate = value.coordinate
        monomials = value.monomials
        coefficient = _canonical_scalar(
            value.target_coefficient, ring, "Brent target coefficient"
        )
        if type(coordinate) is not tuple:
            raise LowerBoundError("Brent coordinate storage is noncanonical")
        rebuilt_coordinate = tuple(coordinate)
        if any(type(index) is not int for index in rebuilt_coordinate):
            raise LowerBoundError("Brent coordinate storage is noncanonical")
        if type(monomials) is not tuple:
            raise LowerBoundError("Brent monomial storage is noncanonical")
        rebuilt_monomials = []
        for monomial in monomials:
            if type(monomial) is not tuple:
                raise LowerBoundError("Brent monomial storage is noncanonical")
            rebuilt_monomials.append(tuple(monomial))
        return BrentPolynomialConstraint(
            rebuilt_coordinate, tuple(rebuilt_monomials), coefficient  # type: ignore[arg-type]
        )
    except LowerBoundError:
        raise
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise LowerBoundError("Brent constraint storage is malformed") from exc


@dataclass(frozen=True)
class FlatteningRankRequirement:
    factor: int
    required_span_rank: int = 4

    def __post_init__(self) -> None:
        if (type(self.factor) is not int or not 0 <= self.factor < 3
                or type(self.required_span_rank) is not int
                or self.required_span_rank != 4):
            raise LowerBoundError("flattening rank requirement is malformed")


def _canonical_flattening(value: object) -> FlatteningRankRequirement:
    if type(value) is not FlatteningRankRequirement:
        raise LowerBoundError("flattening requirements need the exact record type")
    try:
        return FlatteningRankRequirement(value.factor, value.required_span_rank)
    except LowerBoundError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise LowerBoundError("flattening requirement storage is malformed") from exc


@dataclass(frozen=True)
class U2ConstraintSystem:
    coefficient_field: BaseRing
    rank_bound: int
    variables: tuple[ConstraintVariable, ...]
    brent_equations: tuple[BrentPolynomialConstraint, ...]
    flattening_requirements: tuple[FlatteningRankRequirement, ...]
    nonzero_rank_one_locus_required: bool
    coverage: LowerBoundCoverage
    scope: str = CONSTRAINT_SCOPE

    def __post_init__(self) -> None:
        ring = _canonical_field(self.coefficient_field)
        if (type(self.rank_bound) is not int
                or not MIN_ENCODED_RANK <= self.rank_bound <= MAX_ENCODED_RANK
                or type(self.variables) is not tuple
                or len(self.variables) != self.rank_bound * 12
                or len(self.variables) > MAX_U2_CONSTRAINT_VARIABLES
                or type(self.brent_equations) is not tuple
                or len(self.brent_equations) != U2_BRENT_EQUATION_COUNT
                or type(self.flattening_requirements) is not tuple
                or len(self.flattening_requirements) != 3
                or type(self.nonzero_rank_one_locus_required) is not bool
                or self.nonzero_rank_one_locus_required is not True
                or type(self.scope) is not str or self.scope != CONSTRAINT_SCOPE):
            raise LowerBoundError("U2 constraint-system schema is malformed")
        variables = tuple(_canonical_variable(value) for value in self.variables)
        equations = tuple(
            _canonical_constraint(value, ring) for value in self.brent_equations
        )
        flattening = tuple(
            _canonical_flattening(value) for value in self.flattening_requirements
        )
        coverage = _canonical_coverage(self.coverage)
        if (sum(len(value.monomials) for value in equations)
                > MAX_U2_CONSTRAINT_MONOMIALS
                or tuple(value.index for value in variables)
                != tuple(range(self.rank_bound * 12))
                or any(
                    (value.slot, value.factor, value.coordinate, value.name)
                    != (
                        index // 12,
                        index % 12 // 4,
                        index % 4,
                        f"x_{index // 12}_{index % 12 // 4}_{index % 4}",
                    )
                    for index, value in enumerate(variables)
                )
                or coverage.to_data()["coefficient_field"] != ring.label
                or coverage.requested_rank != self.rank_bound
                or coverage.status != "encoded_not_solved"
                or tuple(value.factor for value in flattening) != (0, 1, 2)):
            raise LowerBoundError("U2 constraint-system outer invariants are malformed")
        object.__setattr__(self, "coefficient_field", ring)
        object.__setattr__(self, "variables", variables)
        object.__setattr__(self, "brent_equations", equations)
        object.__setattr__(self, "flattening_requirements", flattening)
        object.__setattr__(self, "coverage", coverage)

    def to_data(self) -> dict[str, object]:
        system = _canonical_system(self)
        verification = verify_u2_constraint_system(system)
        if not verification.valid:
            raise LowerBoundError("cannot serialize an unverified U2 constraint system")
        return {
            "kind": "intrinsic_U2_rank_at_most_6_constraint_system",
            "analysis_context": _analysis_context(system.coefficient_field).to_json(),
            "matrix_format": U2_FORMAT.to_json(),
            "coefficient_field": system.coefficient_field.label,
            "rank_bound": system.rank_bound,
            "variable_count": len(system.variables),
            "Brent_equation_count": len(system.brent_equations),
            "flattening_required_ranks": [
                value.required_span_rank for value in system.flattening_requirements
            ],
            "nonzero_rank_one_locus_required": True,
            "coverage": system.coverage.to_data(),
            "scope": system.scope,
            "infeasibility_proved": False,
            "rank_le_6_excluded": False,
        }


def _canonical_system(value: object) -> U2ConstraintSystem:
    if type(value) is not U2ConstraintSystem:
        raise LowerBoundError("constraint verifier requires the exact system type")
    try:
        return U2ConstraintSystem(
            value.coefficient_field,
            value.rank_bound,
            value.variables,
            value.brent_equations,
            value.flattening_requirements,
            value.nonzero_rank_one_locus_required,
            value.coverage,
            value.scope,
        )
    except LowerBoundError:
        raise
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise LowerBoundError("constraint-system storage is malformed") from exc


def _constraint_key(value: BrentPolynomialConstraint) -> tuple[object, ...]:
    return value.coordinate, value.monomials, value.target_coefficient


def _system_key(value: U2ConstraintSystem) -> tuple[object, ...]:
    return (
        _ring_key(value.coefficient_field),
        value.rank_bound,
        tuple(
            (item.index, item.slot, item.factor, item.coordinate, item.name)
            for item in value.variables
        ),
        tuple(_constraint_key(item) for item in value.brent_equations),
        tuple(
            (item.factor, item.required_span_rank)
            for item in value.flattening_requirements
        ),
        value.nonzero_rank_one_locus_required,
        (
            value.coverage.coefficient_field,
            value.coverage.requested_rank,
            value.coverage.encoded_ranks,
            value.coverage.status,
            value.coverage.exhaustive,
            value.coverage.rank_le_6_excluded,
            value.coverage.reason,
        ),
        value.scope,
    )


@dataclass(frozen=True)
class ConstraintSystemVerification:
    valid: bool
    variable_count: int
    equation_count: int
    rank_le_6_excluded: bool = False
    exhaustive: bool = False

    def __post_init__(self) -> None:
        if (type(self.valid) is not bool
                or type(self.variable_count) is not int or self.variable_count < 0
                or type(self.equation_count) is not int or self.equation_count < 0
                or type(self.rank_le_6_excluded) is not bool
                or self.rank_le_6_excluded is not False
                or type(self.exhaustive) is not bool or self.exhaustive is not False):
            raise LowerBoundError("constraint-system verification report is malformed")


def _variable_index(slot: int, factor: int, coordinate: int) -> int:
    return slot * 12 + factor * 4 + coordinate


def encode_u2_constraint_system(
    rank_bound: int,
    coefficient_field: BaseRing,
) -> U2ConstraintSystem:
    if (type(rank_bound) is not int
            or not MIN_ENCODED_RANK <= rank_bound <= MAX_ENCODED_RANK):
        raise LowerBoundError("constraint encoder is preregistered only for ranks 1..6")
    ring = _canonical_field(coefficient_field)
    variables = tuple(
        ConstraintVariable(
            _variable_index(slot, factor, coordinate),
            slot,
            factor,
            coordinate,
            f"x_{slot}_{factor}_{coordinate}",
        )
        for slot in range(rank_bound)
        for factor in range(3)
        for coordinate in range(4)
    )
    try:
        target = matrix_multiplication_target(U2_FORMAT, ring).tensor
        equations = tuple(
            BrentPolynomialConstraint(
                coordinate,
                tuple(
                    (
                        _variable_index(slot, 0, coordinate[0]),
                        _variable_index(slot, 1, coordinate[1]),
                        _variable_index(slot, 2, coordinate[2]),
                    )
                    for slot in range(rank_bound)
                ),
                _canonical_scalar(
                    target.coefficient(coordinate), ring, "encoded Brent target"
                ),
            )
            for coordinate in product(range(4), repeat=3)
        )
    except LowerBoundError:
        raise
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise LowerBoundError("failed to construct the exact U2 Brent system") from exc
    return U2ConstraintSystem(
        ring,
        rank_bound,
        variables,
        equations,
        tuple(FlatteningRankRequirement(factor) for factor in range(3)),
        True,
        lower_bound_coverage(ring, rank_bound),
    )


def verify_u2_constraint_system(
    system: U2ConstraintSystem,
) -> ConstraintSystemVerification:
    canonical = _canonical_system(system)
    try:
        expected = encode_u2_constraint_system(
            canonical.rank_bound, canonical.coefficient_field
        )
    except LowerBoundError:
        raise
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise LowerBoundError("constraint-system verification failed") from exc
    return ConstraintSystemVerification(
        _system_key(canonical) == _system_key(expected),
        len(expected.variables),
        len(expected.brent_equations),
    )


@dataclass(frozen=True)
class U2ConstraintAssignment:
    system: U2ConstraintSystem
    values: tuple[Scalar, ...]

    def __post_init__(self) -> None:
        system = _canonical_system(self.system)
        if type(self.values) is not tuple:
            raise LowerBoundError("constraint assignment requires an exact value tuple")
        if len(self.values) != len(system.variables):
            raise LowerBoundError("constraint assignment has the wrong variable count")
        values = tuple(
            _canonical_scalar(value, system.coefficient_field, "assignment value")
            for value in self.values
        )
        object.__setattr__(self, "system", system)
        object.__setattr__(self, "values", values)

    def to_decomposition(self) -> Decomposition:
        assignment = _canonical_assignment(self)
        if not verify_u2_constraint_system(assignment.system).valid:
            raise LowerBoundError(
                "cannot reconstruct a decomposition from an invalid constraint system"
            )
        return _assignment_decomposition(assignment)


def _assignment_decomposition(assignment: U2ConstraintAssignment) -> Decomposition:
    """Rebuild a canonical assignment without trusting the system's truth claim."""

    try:
        space = U2_FORMAT.tensor_space(assignment.system.coefficient_field)
        terms = tuple(
            RankOneTerm(space, tuple(
                tuple(
                    assignment.values[_variable_index(slot, factor, coordinate)]
                    for coordinate in range(4)
                )
                for factor in range(3)
            ))
            for slot in range(assignment.system.rank_bound)
        )
        return Decomposition(space, terms)
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise LowerBoundError("assignment decomposition reconstruction failed") from exc


def _canonical_assignment(value: object) -> U2ConstraintAssignment:
    if type(value) is not U2ConstraintAssignment:
        raise LowerBoundError("assignment verifier requires the exact assignment type")
    try:
        return U2ConstraintAssignment(value.system, value.values)
    except LowerBoundError:
        raise
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise LowerBoundError("constraint assignment storage is malformed") from exc


@dataclass(frozen=True)
class ConstraintAssignmentVerification:
    system_valid: bool
    Brent_equations_satisfied: bool
    failing_equation_count: int
    factor_span_ranks: tuple[int, int, int]
    flattening_requirements_satisfied: bool
    nonzero_rank_one_locus_satisfied: bool
    satisfies_all_encoded_constraints: bool
    rank_le_6_exclusion_proved: bool = False

    def __post_init__(self) -> None:
        if (type(self.system_valid) is not bool
                or type(self.Brent_equations_satisfied) is not bool
                or type(self.failing_equation_count) is not int
                or self.failing_equation_count < 0
                or type(self.factor_span_ranks) is not tuple
                or len(self.factor_span_ranks) != 3
                or any(type(value) is not int or value < 0
                       for value in self.factor_span_ranks)
                or type(self.flattening_requirements_satisfied) is not bool
                or type(self.nonzero_rank_one_locus_satisfied) is not bool
                or type(self.satisfies_all_encoded_constraints) is not bool
                or type(self.rank_le_6_exclusion_proved) is not bool
                or self.rank_le_6_exclusion_proved is not False):
            raise LowerBoundError("constraint-assignment verification report is malformed")


def verify_u2_constraint_assignment(
    assignment: U2ConstraintAssignment,
) -> ConstraintAssignmentVerification:
    canonical = _canonical_assignment(assignment)
    system_report = verify_u2_constraint_system(canonical.system)
    ring = canonical.system.coefficient_field
    expected_system = encode_u2_constraint_system(canonical.system.rank_bound, ring)
    failures = 0
    try:
        for equation in expected_system.brent_equations:
            value = ring.zero
            for monomial in equation.monomials:
                term = ring.one
                for variable in monomial:
                    term = ring.mul(term, canonical.values[variable])
                value = ring.add(value, term)
            if value != equation.target_coefficient:
                failures += 1
        decomposition = _assignment_decomposition(canonical)
        factor_ranks = tuple(
            rank([term.factors[factor] for term in decomposition.terms], ring)
            for factor in range(3)
        )
        flattening = factor_ranks == (4, 4, 4)
        nonzero = decomposition.is_nonzero_presentation
    except LowerBoundError:
        raise
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise LowerBoundError("constraint-assignment verification failed") from exc
    satisfies = system_report.valid and failures == 0 and flattening and nonzero
    return ConstraintAssignmentVerification(
        system_report.valid,
        failures == 0,
        failures,
        factor_ranks,  # type: ignore[arg-type]
        flattening,
        nonzero,
        satisfies,
    )


def assignment_from_decomposition(
    system: U2ConstraintSystem,
    source: Decomposition,
) -> U2ConstraintAssignment:
    canonical_system = _canonical_system(system)
    if not verify_u2_constraint_system(canonical_system).valid:
        raise LowerBoundError("assignment encoder requires a verified constraint system")
    canonical_source = _canonical_u2_decomposition(
        source, slot_count=canonical_system.rank_bound
    )
    if _ring_key(canonical_source.space.ring) != _ring_key(
        canonical_system.coefficient_field
    ):
        raise LowerBoundError("assignment source uses the wrong coefficient field")
    values = tuple(
        canonical_source.terms[slot].factors[factor][coordinate]
        for slot in range(canonical_system.rank_bound)
        for factor in range(3)
        for coordinate in range(4)
    )
    return U2ConstraintAssignment(canonical_system, values)


__all__ = [
    "BrentPolynomialConstraint", "CONSTRAINT_SCOPE", "ConstraintAssignmentVerification",
    "ConstraintSystemVerification", "ConstraintVariable", "FlatteningRankRequirement",
    "LOWER_BOUND_EQUIVALENCE_ACTION", "LOWER_BOUND_RELATION_KIND",
    "LowerBoundCoverage", "LowerBoundError", "MAX_ENCODED_RANK",
    "MAX_U2_CONSTRAINT_MONOMIALS", "MAX_U2_CONSTRAINT_VARIABLES",
    "MIN_ENCODED_RANK", "U2ConstraintAssignment", "U2ConstraintSystem",
    "U2_BRENT_EQUATION_COUNT", "U2_FORMAT", "U2_MATRIX_FORMAT_LABEL",
    "assignment_from_decomposition", "encode_u2_constraint_system",
    "lower_bound_coverage", "verify_u2_constraint_assignment",
    "verify_u2_constraint_system",
]
