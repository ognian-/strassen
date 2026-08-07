"""Exact first-order deformation data for typed Brent decompositions.

The Jacobian is differentiated coefficientwise from the rank-one expansion.
An independent directional coefficient rule is retained as a cross-check.  The
declared infinitesimal action consists of two term-gauge directions per slot
and the Lie algebra of the three sandwich factors.  Reports describe only the
first-order quotient; they do not infer a local or coarse moduli dimension.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from brent import check_brent, matrix_multiplication_target
from exact_linalg import (
    BaseRing,
    Q,
    Scalar,
    matrix_multiply,
    matrix_vector_multiply,
    rank,
    transpose,
)
from tensor_scheme import (
    Decomposition,
    MatrixFormat,
    matrix_to_vector,
    vector_to_matrix,
)


MAX_DEFORMATION_FACTOR_DIMENSION = 81
MAX_DEFORMATION_EQUATIONS = 729
MAX_DEFORMATION_VARIABLES = 4096
MAX_DEFORMATION_JACOBIAN_CELLS = 2_000_000
MAX_DEFORMATION_DIRECTION_CELLS = 1_000_000
MAX_DEFORMATION_JACOBIAN_PEAK_CELLS = 6_000_000
MAX_DEFORMATION_ACTION_PEAK_CELLS = 4_000_000
MAX_DEFORMATION_JACOBIAN_ELIMINATION_WORK = 5_000_000
MAX_DEFORMATION_ACTION_ELIMINATION_WORK = 2_000_000
MAX_DEFORMATION_STABILIZER_BASIS_CELLS = 100_000

JACOBIAN_CONSTRUCTION = "direct_symbolic_partial_derivatives_of_Brent_coefficients"
ACTION_SCOPE = "declared_term_gauge_and_sandwich_infinitesimal_action"
DENSE_DEFORMATION_SCOPE = (
    "bounded_dense_Phase3_only;_future_Phase6_729x621_systems_require_a_separate_"
    "sparse_or_fraction_free_path"
)


class DeformationError(ValueError):
    """Deformation data is ill-typed, unsupported, or exceeds its hard bound."""


def _scalar_data(value: Scalar) -> object:
    from fractions import Fraction

    fraction = Fraction(value)
    if fraction.denominator == 1:
        return fraction.numerator
    return {"numerator": fraction.numerator, "denominator": fraction.denominator}


def deformation_resource_preflight(
    matrix_format: MatrixFormat,
    ring: BaseRing,
    slot_count: int,
) -> dict[str, object]:
    """Bound dense allocations and elimination work before constructing them.

    The work models are conservative cubic Gaussian-elimination upper bounds.
    Certificate factories perform one Jacobian elimination and one combined
    action-rank/parameter-kernel elimination; they do not repeat those in a
    second validation pass.  Larger Phase-6 systems need a separate sparse or
    fraction-free implementation and are intentionally rejected here.
    """

    if not isinstance(matrix_format, MatrixFormat):
        raise DeformationError("deformation preflight requires a MatrixFormat")
    if not isinstance(ring, BaseRing):
        raise DeformationError("deformation preflight requires a BaseRing")
    if ring.kind not in {"Q", "GF"}:
        raise DeformationError(
            "deformation ranks require a declared field Q or GF(p); Z must base-change to Q"
        )
    if (not isinstance(slot_count, int) or isinstance(slot_count, bool)
            or slot_count < 0):
        raise DeformationError("deformation slot count must be nonnegative")
    factor_dimensions = matrix_format.factor_dimensions
    if any(value > MAX_DEFORMATION_FACTOR_DIMENSION for value in factor_dimensions):
        raise DeformationError(
            "deformation factor dimension exceeds the hard library ceiling "
            f"{MAX_DEFORMATION_FACTOR_DIMENSION}"
        )
    equation_count = 1
    for value in factor_dimensions:
        equation_count *= value
    if equation_count > MAX_DEFORMATION_EQUATIONS:
        raise DeformationError(
            "Brent equation count exceeds the hard deformation ceiling "
            f"{MAX_DEFORMATION_EQUATIONS}"
        )
    variable_count = slot_count * sum(factor_dimensions)
    if variable_count > MAX_DEFORMATION_VARIABLES:
        raise DeformationError(
            "Brent variable count exceeds the hard deformation ceiling "
            f"{MAX_DEFORMATION_VARIABLES}"
        )
    jacobian_cells = equation_count * variable_count
    if jacobian_cells > MAX_DEFORMATION_JACOBIAN_CELLS:
        raise DeformationError(
            "Jacobian allocation exceeds the hard deformation cell ceiling"
        )
    jacobian_peak_cells = 3 * jacobian_cells
    if jacobian_peak_cells > MAX_DEFORMATION_JACOBIAN_PEAK_CELLS:
        raise DeformationError(
            "Jacobian construction/elimination peak exceeds its hard dense ceiling"
        )
    jacobian_elimination_work = (
        equation_count * variable_count * min(equation_count, variable_count)
    )
    if jacobian_elimination_work > MAX_DEFORMATION_JACOBIAN_ELIMINATION_WORK:
        raise DeformationError(
            "Jacobian rank elimination exceeds its hard work ceiling"
        )
    action_generator_count = (
        2 * slot_count
        + matrix_format.m * matrix_format.m
        + matrix_format.n * matrix_format.n
        + matrix_format.p * matrix_format.p
    )
    direction_cells = action_generator_count * variable_count
    if direction_cells > MAX_DEFORMATION_DIRECTION_CELLS:
        raise DeformationError(
            "orbit-tangent allocation exceeds the hard deformation cell ceiling"
        )
    action_peak_cells = 4 * direction_cells
    if action_peak_cells > MAX_DEFORMATION_ACTION_PEAK_CELLS:
        raise DeformationError(
            "action rank/kernel peak exceeds its hard dense ceiling"
        )
    action_elimination_work = (
        action_generator_count
        * variable_count
        * min(action_generator_count, variable_count)
    )
    if action_elimination_work > MAX_DEFORMATION_ACTION_ELIMINATION_WORK:
        raise DeformationError(
            "action rank/kernel elimination exceeds its hard work ceiling"
        )
    stabilizer_basis_cells = action_generator_count * action_generator_count
    if stabilizer_basis_cells > MAX_DEFORMATION_STABILIZER_BASIS_CELLS:
        raise DeformationError(
            "stabilizer parameter-kernel basis exceeds its hard cell ceiling"
        )
    return {
        "matrix_format": matrix_format.to_json(),
        "coefficient_field": ring.label,
        "characteristic": ring.characteristic,
        "slot_count": slot_count,
        "equation_count": equation_count,
        "variable_count": variable_count,
        "jacobian_cells": jacobian_cells,
        "jacobian_dense_peak_cells": jacobian_peak_cells,
        "jacobian_rank_elimination_work": jacobian_elimination_work,
        "action_generator_count": action_generator_count,
        "direction_cells": direction_cells,
        "action_dense_peak_cells": action_peak_cells,
        "action_rank_and_kernel_elimination_work": action_elimination_work,
        "stabilizer_basis_cells": stabilizer_basis_cells,
        "jacobian_cell_ceiling": MAX_DEFORMATION_JACOBIAN_CELLS,
        "direction_cell_ceiling": MAX_DEFORMATION_DIRECTION_CELLS,
        "jacobian_dense_peak_cell_ceiling": MAX_DEFORMATION_JACOBIAN_PEAK_CELLS,
        "action_dense_peak_cell_ceiling": MAX_DEFORMATION_ACTION_PEAK_CELLS,
        "jacobian_elimination_work_ceiling":
            MAX_DEFORMATION_JACOBIAN_ELIMINATION_WORK,
        "action_elimination_work_ceiling":
            MAX_DEFORMATION_ACTION_ELIMINATION_WORK,
        "stabilizer_basis_cell_ceiling":
            MAX_DEFORMATION_STABILIZER_BASIS_CELLS,
        "factory_dense_eliminations": {
            "Jacobian_rank": 1,
            "combined_action_rank_and_parameter_kernel": 1,
        },
        "scalability_scope": DENSE_DEFORMATION_SCOPE,
        "future_Phase6_large_sparse_path_implemented_here": False,
    }


def _validate_deformation_source(
    decomposition: Decomposition,
    matrix_format: MatrixFormat,
    operation: str,
) -> dict[str, object]:
    if not isinstance(decomposition, Decomposition):
        raise DeformationError(f"{operation} requires a Decomposition")
    if not isinstance(matrix_format, MatrixFormat):
        raise DeformationError(f"{operation} requires a MatrixFormat")
    policy = deformation_resource_preflight(
        matrix_format, decomposition.space.ring, decomposition.slot_count
    )
    if decomposition.space != matrix_format.tensor_space(decomposition.space.ring):
        raise DeformationError(f"{operation} source does not match the matrix format")
    return policy


@dataclass(frozen=True)
class BrentVariable:
    term_index: int
    factor_index: int
    coefficient_index: int
    basis_label: str

    def __post_init__(self) -> None:
        if (not isinstance(self.term_index, int) or isinstance(self.term_index, bool)
                or self.term_index < 0
                or not isinstance(self.factor_index, int) or isinstance(self.factor_index, bool)
                or not 0 <= self.factor_index < 3
                or not isinstance(self.coefficient_index, int)
                or isinstance(self.coefficient_index, bool)
                or self.coefficient_index < 0
                or not isinstance(self.basis_label, str) or not self.basis_label.strip()):
            raise DeformationError("Brent variable label is malformed")

    @property
    def label(self) -> str:
        return (
            f"term_{self.term_index + 1}.factor_{self.factor_index}."
            f"{self.basis_label}"
        )


def _variables(decomposition: Decomposition) -> tuple[BrentVariable, ...]:
    return tuple(
        BrentVariable(term, factor, coefficient, factor_space.basis[coefficient])
        for term in range(decomposition.slot_count)
        for factor, factor_space in enumerate(decomposition.space.factors)
        for coefficient in range(factor_space.dimension)
    )


def _symbolic_jacobian_entries(
    decomposition: Decomposition,
    variables: Sequence[BrentVariable],
) -> tuple[tuple[Scalar, ...], ...]:
    """Differentiate each coordinate polynomial one variable at a time."""

    ring = decomposition.space.ring
    rows = []
    for coordinate in decomposition.space.coordinates():
        a, b, c = coordinate
        row = []
        for variable in variables:
            U, V, W = decomposition.terms[variable.term_index].factors
            if variable.factor_index == 0 and variable.coefficient_index == a:
                value = ring.mul(V[b], W[c])
            elif variable.factor_index == 1 and variable.coefficient_index == b:
                value = ring.mul(U[a], W[c])
            elif variable.factor_index == 2 and variable.coefficient_index == c:
                value = ring.mul(U[a], V[b])
            else:
                value = ring.zero
            row.append(value)
        rows.append(tuple(row))
    return tuple(rows)


@dataclass(frozen=True)
class BrentJacobian:
    source: Decomposition
    matrix_format: MatrixFormat
    equation_coordinates: tuple[tuple[int, int, int], ...]
    variables: tuple[BrentVariable, ...]
    entries: tuple[tuple[Scalar, ...], ...] | None
    coefficient_rank: int | None
    nullity: int | None
    construction: str = JACOBIAN_CONSTRUCTION

    def __post_init__(self) -> None:
        policy = _validate_deformation_source(
            self.source, self.matrix_format, "Jacobian certificate"
        )
        try:
            coordinates = tuple(tuple(value) for value in self.equation_coordinates)
            variables = tuple(self.variables)
        except (TypeError, ValueError) as exc:
            raise DeformationError("Jacobian certificate fields are malformed") from exc
        expected_coordinates = self.source.space.coordinates()
        expected_variables = _variables(self.source)
        if coordinates != expected_coordinates:
            raise DeformationError("Jacobian equation order is not the Brent coordinate order")
        if variables != expected_variables:
            raise DeformationError("Jacobian variable order is not canonical")
        expected_entries = _symbolic_jacobian_entries(self.source, expected_variables)
        if self.entries is None:
            entries = expected_entries
        else:
            try:
                entries = tuple(
                    tuple(self.source.space.ring.coerce(value) for value in row)
                    for row in self.entries
                )
            except (TypeError, ValueError) as exc:
                raise DeformationError("Jacobian entries are malformed") from exc
            if (len(entries) != len(coordinates)
                    or any(len(row) != len(variables) for row in entries)):
                raise DeformationError("Jacobian matrix has the wrong shape")
            if entries != expected_entries:
                raise DeformationError(
                    "Jacobian entries fail direct symbolic differentiation"
                )
        computed_rank = rank(entries, self.source.space.ring)
        computed_nullity = len(variables) - computed_rank
        if self.coefficient_rank is not None or self.nullity is not None:
            if (not isinstance(self.coefficient_rank, int)
                    or isinstance(self.coefficient_rank, bool)
                    or self.coefficient_rank != computed_rank
                    or not isinstance(self.nullity, int) or isinstance(self.nullity, bool)
                    or self.nullity != computed_nullity):
                raise DeformationError("Jacobian rank/nullity certificate is incorrect")
        if self.construction != JACOBIAN_CONSTRUCTION:
            raise DeformationError("Jacobian construction tag is incorrect")
        if policy["equation_count"] != len(coordinates) \
                or policy["variable_count"] != len(variables):
            raise DeformationError("Jacobian resource policy disagrees with its shape")
        object.__setattr__(self, "equation_coordinates", coordinates)
        object.__setattr__(self, "variables", variables)
        object.__setattr__(self, "entries", entries)
        object.__setattr__(self, "coefficient_rank", computed_rank)
        object.__setattr__(self, "nullity", computed_nullity)

    @property
    def equation_count(self) -> int:
        return len(self.equation_coordinates)

    @property
    def variable_count(self) -> int:
        return len(self.variables)

    @property
    def ring(self) -> BaseRing:
        return self.source.space.ring

    def to_data(self, *, include_matrix: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "kind": "exact_Brent_Jacobian",
            "matrix_format": self.matrix_format.to_json(),
            "coefficient_field": self.ring.label,
            "characteristic": self.ring.characteristic,
            "rank_scope": "recomputed over the declared coefficient field",
            "construction": self.construction,
            "equation_count": self.equation_count,
            "variable_count": self.variable_count,
            "rank": self.coefficient_rank,
            "nullity": self.nullity,
            "variables": [variable.label for variable in self.variables],
            "resource_policy": deformation_resource_preflight(
                self.matrix_format, self.ring, self.source.slot_count
            ),
        }
        if include_matrix:
            data["matrix"] = [
                [_scalar_data(value) for value in row] for row in self.entries
            ]
        return data


def brent_jacobian(
    decomposition: Decomposition,
    matrix_format: MatrixFormat,
) -> BrentJacobian:
    _validate_deformation_source(decomposition, matrix_format, "Brent Jacobian")
    variables = _variables(decomposition)
    return BrentJacobian(
        decomposition,
        matrix_format,
        decomposition.space.coordinates(),
        variables,
        None,
        None,
        None,
    )


def _normalize_exact_vector(
    values: Sequence[Scalar],
    expected_length: int,
    ring: BaseRing,
    label: str,
) -> tuple[Scalar, ...]:
    if isinstance(values, (str, bytes)):
        raise DeformationError(f"{label} must be an exact scalar sequence, not text")
    try:
        normalized = tuple(ring.coerce(value) for value in values)
    except (TypeError, ValueError) as exc:
        raise DeformationError(f"{label} must be an exact scalar sequence") from exc
    if len(normalized) != expected_length:
        raise DeformationError(f"{label} has the wrong length")
    return normalized


def _normalize_direction(
    direction: Sequence[Scalar],
    variable_count: int,
    ring: BaseRing,
) -> tuple[Scalar, ...]:
    return _normalize_exact_vector(
        direction, variable_count, ring, "deformation direction"
    )


def jacobian_directional_derivative(
    jacobian: BrentJacobian,
    direction: Sequence[Scalar],
) -> tuple[Scalar, ...]:
    if not isinstance(jacobian, BrentJacobian):
        raise DeformationError("Jacobian directional derivative requires a certificate")
    normalized = _normalize_direction(direction, jacobian.variable_count, jacobian.ring)
    return tuple(matrix_vector_multiply(jacobian.entries, normalized, jacobian.ring))


def _direction_parts(
    decomposition: Decomposition,
    direction: Sequence[Scalar],
) -> tuple[tuple[tuple[Scalar, ...], ...], ...]:
    ring = decomposition.space.ring
    variable_count = decomposition.slot_count * sum(decomposition.space.dimensions)
    normalized = _normalize_direction(direction, variable_count, ring)
    offset = 0
    terms = []
    for _ in decomposition.terms:
        factors = []
        for dimension in decomposition.space.dimensions:
            factors.append(normalized[offset:offset + dimension])
            offset += dimension
        terms.append(tuple(factors))
    return tuple(terms)


def directional_coefficient_derivative(
    decomposition: Decomposition,
    matrix_format: MatrixFormat,
    direction: Sequence[Scalar],
) -> tuple[Scalar, ...]:
    """Compute the linear coefficient directly, without reading the Jacobian."""

    _validate_deformation_source(
        decomposition, matrix_format, "directional derivative"
    )
    ring = decomposition.space.ring
    delta = _direction_parts(decomposition, direction)
    output = []
    for a, b, c in decomposition.space.coordinates():
        total = ring.zero
        for term, change in zip(decomposition.terms, delta):
            U, V, W = term.factors
            dU, dV, dW = change
            total = ring.add(total, ring.mul(dU[a], ring.mul(V[b], W[c])))
            total = ring.add(total, ring.mul(U[a], ring.mul(dV[b], W[c])))
            total = ring.add(total, ring.mul(U[a], ring.mul(V[b], dW[c])))
        output.append(total)
    return tuple(output)


@dataclass(frozen=True)
class DirectionalDerivativeCertificate:
    jacobian: BrentJacobian
    direction: tuple[Scalar, ...]
    via_jacobian: tuple[Scalar, ...]
    via_directional_coefficient_rule: tuple[Scalar, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.jacobian, BrentJacobian):
            raise DeformationError("directional certificate requires a Jacobian")
        direction = _normalize_direction(
            self.direction, self.jacobian.variable_count, self.jacobian.ring
        )
        via_jacobian = jacobian_directional_derivative(self.jacobian, direction)
        via_rule = directional_coefficient_derivative(
            self.jacobian.source, self.jacobian.matrix_format, direction
        )
        supplied_via_jacobian = _normalize_exact_vector(
            self.via_jacobian,
            self.jacobian.equation_count,
            self.jacobian.ring,
            "Jacobian directional derivative vector",
        )
        supplied_via_rule = _normalize_exact_vector(
            self.via_directional_coefficient_rule,
            self.jacobian.equation_count,
            self.jacobian.ring,
            "coefficient-rule directional derivative vector",
        )
        if supplied_via_jacobian != via_jacobian \
                or supplied_via_rule != via_rule:
            raise DeformationError("directional derivative certificate data is incorrect")
        if via_jacobian != via_rule:
            raise DeformationError("the two derivative constructions disagree")
        object.__setattr__(self, "direction", direction)
        object.__setattr__(self, "via_jacobian", via_jacobian)
        object.__setattr__(self, "via_directional_coefficient_rule", via_rule)

    @property
    def agrees(self) -> bool:
        return True


def directional_derivative_certificate(
    jacobian: BrentJacobian,
    direction: Sequence[Scalar],
) -> DirectionalDerivativeCertificate:
    if not isinstance(jacobian, BrentJacobian):
        raise DeformationError("directional certificate factory requires a Jacobian")
    normalized = _normalize_direction(direction, jacobian.variable_count, jacobian.ring)
    return DirectionalDerivativeCertificate(
        jacobian,
        normalized,
        jacobian_directional_derivative(jacobian, normalized),
        directional_coefficient_derivative(
            jacobian.source, jacobian.matrix_format, normalized
        ),
    )


def _zero_matrix(rows: int, columns: int, ring: BaseRing) -> list[list[Scalar]]:
    return [[ring.zero for _ in range(columns)] for _ in range(rows)]


def _matrix_neg(matrix: Sequence[Sequence[Scalar]], ring: BaseRing) -> list[list[Scalar]]:
    return [[ring.neg(value) for value in row] for row in matrix]


def _flatten_parts(
    parts: Sequence[Sequence[Sequence[Scalar]]],
) -> tuple[Scalar, ...]:
    return tuple(value for term in parts for factor in term for value in factor)


def _action_generator_data(
    decomposition: Decomposition,
    matrix_format: MatrixFormat,
) -> tuple[tuple[str, ...], tuple[str, ...], tuple[tuple[Scalar, ...], ...]]:
    ring = decomposition.space.ring
    dimensions = decomposition.space.dimensions
    labels: list[str] = []
    kinds: list[str] = []
    directions: list[tuple[Scalar, ...]] = []

    for term_index, term in enumerate(decomposition.terms):
        U, V, W = term.factors
        for gauge_index in range(2):
            parts = [
                [[ring.zero] * dimension for dimension in dimensions]
                for _ in decomposition.terms
            ]
            if gauge_index == 0:
                parts[term_index][0] = list(U)
                parts[term_index][2] = [ring.neg(value) for value in W]
                label = f"term_gauge[{term_index}].A_vs_C"
            else:
                parts[term_index][1] = list(V)
                parts[term_index][2] = [ring.neg(value) for value in W]
                label = f"term_gauge[{term_index}].B_vs_C"
            labels.append(label)
            kinds.append("term_gauge")
            directions.append(_flatten_parts(parts))

    lie_specs = (
        ("P", matrix_format.m),
        ("Q", matrix_format.n),
        ("R", matrix_format.p),
    )
    for lie_factor, (name, size) in enumerate(lie_specs):
        for row in range(size):
            for column in range(size):
                generator = _zero_matrix(size, size, ring)
                generator[row][column] = ring.one
                parts = []
                for term in decomposition.terms:
                    U = vector_to_matrix(matrix_format, 0, term.factors[0])
                    V = vector_to_matrix(matrix_format, 1, term.factors[1])
                    W = vector_to_matrix(matrix_format, 2, term.factors[2])
                    dU = _zero_matrix(matrix_format.m, matrix_format.n, ring)
                    dV = _zero_matrix(matrix_format.n, matrix_format.p, ring)
                    dW = _zero_matrix(matrix_format.m, matrix_format.p, ring)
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
                    parts.append((
                        matrix_to_vector(dU),
                        matrix_to_vector(dV),
                        matrix_to_vector(dW),
                    ))
                labels.append(f"sandwich.{name}_{row + 1}_{column + 1}")
                kinds.append("sandwich")
                directions.append(_flatten_parts(parts))
    return tuple(labels), tuple(kinds), tuple(directions)


def _action_rank_and_parameter_kernel(
    directions: tuple[tuple[Scalar, ...], ...],
    variable_count: int,
    ring: BaseRing,
) -> tuple[int, tuple[tuple[Scalar, ...], ...]]:
    """Eliminate the action map once, retaining both rank and right kernel."""

    parameter_count = len(directions)
    if any(len(direction) != variable_count for direction in directions):
        raise DeformationError("orbit tangent direction has the wrong length")
    work = [
        [directions[parameter][variable] for parameter in range(parameter_count)]
        for variable in range(variable_count)
    ]
    row_index = 0
    pivots: list[int] = []
    for column in range(parameter_count):
        pivot = next((candidate for candidate in range(row_index, variable_count)
                      if not ring.is_zero(work[candidate][column])), None)
        if pivot is None:
            continue
        work[row_index], work[pivot] = work[pivot], work[row_index]
        inverse = ring.inverse(work[row_index][column])
        work[row_index] = [ring.mul(inverse, value) for value in work[row_index]]
        for candidate in range(variable_count):
            if candidate == row_index or ring.is_zero(work[candidate][column]):
                continue
            factor = work[candidate][column]
            work[candidate] = [
                ring.sub(value, ring.mul(factor, pivot_value))
                for value, pivot_value in zip(work[candidate], work[row_index])
            ]
        pivots.append(column)
        row_index += 1
        if row_index == variable_count:
            break
    pivot_set = set(pivots)
    free = [column for column in range(parameter_count) if column not in pivot_set]
    basis = []
    for free_column in free:
        vector = [ring.zero for _ in range(parameter_count)]
        vector[free_column] = ring.one
        for pivot_row, pivot_column in enumerate(pivots):
            vector[pivot_column] = ring.neg(work[pivot_row][free_column])
        basis.append(tuple(vector))
    return len(pivots), tuple(basis)


@dataclass(frozen=True)
class OrbitTangentData:
    source: Decomposition
    matrix_format: MatrixFormat
    variables: tuple[BrentVariable, ...] | None = None
    generator_labels: tuple[str, ...] | None = None
    generator_kinds: tuple[str, ...] | None = None
    directions: tuple[tuple[Scalar, ...], ...] | None = None
    tangent_rank: int | None = None
    parameter_kernel_basis: tuple[tuple[Scalar, ...], ...] | None = None

    def __post_init__(self) -> None:
        policy = _validate_deformation_source(
            self.source, self.matrix_format, "orbit tangent certificate"
        )
        expected_variables = _variables(self.source)
        expected_labels, expected_kinds, expected_directions = _action_generator_data(
            self.source, self.matrix_format
        )
        ring = self.source.space.ring
        if self.variables is None:
            variables = expected_variables
        else:
            try:
                variables = tuple(self.variables)
            except TypeError as exc:
                raise DeformationError("orbit tangent variables are malformed") from exc
        if self.generator_labels is None:
            labels = expected_labels
        else:
            if isinstance(self.generator_labels, (str, bytes)):
                raise DeformationError("orbit tangent labels must be a sequence, not text")
            try:
                labels = tuple(self.generator_labels)
            except TypeError as exc:
                raise DeformationError("orbit tangent labels are malformed") from exc
        if self.generator_kinds is None:
            kinds = expected_kinds
        else:
            if isinstance(self.generator_kinds, (str, bytes)):
                raise DeformationError("orbit tangent kinds must be a sequence, not text")
            try:
                kinds = tuple(self.generator_kinds)
            except TypeError as exc:
                raise DeformationError("orbit tangent kinds are malformed") from exc
        if self.directions is None:
            directions = expected_directions
        else:
            if isinstance(self.directions, (str, bytes)):
                raise DeformationError("orbit tangent directions must be a sequence, not text")
            try:
                directions = tuple(tuple(ring.coerce(value) for value in direction)
                                   for direction in self.directions)
            except (TypeError, ValueError) as exc:
                raise DeformationError("orbit tangent directions are malformed") from exc
        if variables != expected_variables:
            raise DeformationError("orbit tangent variable order is incorrect")
        if labels != expected_labels or kinds != expected_kinds:
            raise DeformationError("orbit tangent generator labels are incorrect")
        if directions != expected_directions:
            raise DeformationError("orbit tangent generator vectors are incorrect")
        computed_rank, computed_kernel = _action_rank_and_parameter_kernel(
            directions, len(variables), ring
        )
        if self.tangent_rank is not None and (
            not isinstance(self.tangent_rank, int)
            or isinstance(self.tangent_rank, bool)
            or self.tangent_rank != computed_rank
        ):
            raise DeformationError("orbit tangent rank certificate is incorrect")
        if self.parameter_kernel_basis is not None:
            if isinstance(self.parameter_kernel_basis, (str, bytes)):
                raise DeformationError("stabilizer parameter kernel must not be text")
            try:
                supplied_kernel = tuple(
                    _normalize_exact_vector(
                        vector, len(directions), ring, "stabilizer parameter vector"
                    )
                    for vector in self.parameter_kernel_basis
                )
            except (TypeError, ValueError) as exc:
                raise DeformationError("stabilizer parameter kernel is malformed") from exc
            if supplied_kernel != computed_kernel:
                raise DeformationError("stabilizer parameter kernel is incorrect")
        if policy["action_generator_count"] != len(directions):
            raise DeformationError("orbit tangent resource policy disagrees with the data")
        object.__setattr__(self, "variables", variables)
        object.__setattr__(self, "generator_labels", labels)
        object.__setattr__(self, "generator_kinds", kinds)
        object.__setattr__(self, "directions", directions)
        object.__setattr__(self, "tangent_rank", computed_rank)
        object.__setattr__(self, "parameter_kernel_basis", computed_kernel)

    @property
    def ring(self) -> BaseRing:
        return self.source.space.ring

    @property
    def term_gauge_generator_count(self) -> int:
        return sum(kind == "term_gauge" for kind in self.generator_kinds)

    @property
    def sandwich_generator_count(self) -> int:
        return sum(kind == "sandwich" for kind in self.generator_kinds)

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "declared_action_orbit_tangents",
            "action_scope": ACTION_SCOPE,
            "coefficient_field": self.ring.label,
            "characteristic": self.ring.characteristic,
            "rank_scope": "recomputed over the declared coefficient field",
            "term_gauge_generators": self.term_gauge_generator_count,
            "sandwich_generators": self.sandwich_generator_count,
            "generator_count": len(self.directions),
            "orbit_tangent_rank": self.tangent_rank,
            "generator_labels": list(self.generator_labels),
        }


def orbit_tangent_data(
    decomposition: Decomposition,
    matrix_format: MatrixFormat,
) -> OrbitTangentData:
    _validate_deformation_source(
        decomposition, matrix_format, "orbit tangent extraction"
    )
    return OrbitTangentData(decomposition, matrix_format)


@dataclass(frozen=True)
class StabilizerLieAlgebra:
    orbit_tangents: OrbitTangentData
    parameter_kernel_basis: tuple[tuple[Scalar, ...], ...] | None = None
    dimension: int | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.orbit_tangents, OrbitTangentData):
            raise DeformationError("stabilizer certificate requires orbit tangent data")
        ring = self.orbit_tangents.ring
        expected = self.orbit_tangents.parameter_kernel_basis
        if not isinstance(expected, tuple):
            raise DeformationError("orbit tangent data lost its parameter kernel")
        if self.parameter_kernel_basis is None:
            basis = expected
        else:
            if isinstance(self.parameter_kernel_basis, (str, bytes)):
                raise DeformationError("stabilizer basis must be a sequence, not text")
            try:
                basis = tuple(
                    _normalize_exact_vector(
                        vector,
                        len(self.orbit_tangents.directions),  # type: ignore[arg-type]
                        ring,
                        "stabilizer basis vector",
                    )
                    for vector in self.parameter_kernel_basis
                )
            except (TypeError, ValueError) as exc:
                raise DeformationError("stabilizer basis is malformed") from exc
            if basis != expected:
                raise DeformationError("stabilizer basis is not the exact action-map kernel")
        computed_dimension = len(expected)
        if self.dimension is not None and (
            not isinstance(self.dimension, int)
            or isinstance(self.dimension, bool)
            or self.dimension != computed_dimension
        ):
            raise DeformationError("stabilizer dimension is incorrect")
        object.__setattr__(self, "parameter_kernel_basis", basis)
        object.__setattr__(self, "dimension", computed_dimension)

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "declared_action_stabilizer_Lie_algebra",
            "coefficient_field": self.orbit_tangents.ring.label,
            "characteristic": self.orbit_tangents.ring.characteristic,
            "action_scope": ACTION_SCOPE,
            "dimension": self.dimension,
            "basis_parameter_order": list(self.orbit_tangents.generator_labels),
            "basis": [[_scalar_data(value) for value in vector]
                      for vector in self.parameter_kernel_basis],
            "full_tensor_stabilizer_claimed": False,
        }


def stabilizer_lie_algebra(orbit_tangents: OrbitTangentData) -> StabilizerLieAlgebra:
    if not isinstance(orbit_tangents, OrbitTangentData):
        raise DeformationError("stabilizer extraction requires orbit tangent data")
    return StabilizerLieAlgebra(orbit_tangents)


@dataclass(frozen=True)
class TangentComplexReport:
    jacobian: BrentJacobian
    orbit_tangents: OrbitTangentData
    stabilizer: StabilizerLieAlgebra
    first_order_quotient_dimension: int

    def __post_init__(self) -> None:
        if (not isinstance(self.jacobian, BrentJacobian)
                or not isinstance(self.orbit_tangents, OrbitTangentData)
                or not isinstance(self.stabilizer, StabilizerLieAlgebra)):
            raise DeformationError("tangent-complex report requires typed certificates")
        if self.jacobian.source != self.orbit_tangents.source \
                or self.jacobian.matrix_format != self.orbit_tangents.matrix_format:
            raise DeformationError("tangent-complex certificates have different sources")
        if self.stabilizer.orbit_tangents != self.orbit_tangents:
            raise DeformationError("stabilizer does not belong to the tangent action")
        target = matrix_multiplication_target(
            self.jacobian.matrix_format, self.jacobian.ring
        )
        if not check_brent(self.jacobian.source, target).valid:
            raise DeformationError("tangent-complex point does not satisfy the Brent equations")
        zero = (self.jacobian.ring.zero,) * self.jacobian.equation_count
        for label, direction in zip(
            self.orbit_tangents.generator_labels,
            self.orbit_tangents.directions,
        ):
            if jacobian_directional_derivative(self.jacobian, direction) != zero:
                raise DeformationError(
                    f"infinitesimal action generator {label} is outside ker(J)"
                )
        expected_quotient = self.jacobian.nullity - self.orbit_tangents.tangent_rank
        if expected_quotient < 0:
            raise DeformationError("orbit tangent rank exceeds the Brent tangent space")
        if (not isinstance(self.first_order_quotient_dimension, int)
                or isinstance(self.first_order_quotient_dimension, bool)
                or self.first_order_quotient_dimension != expected_quotient):
            raise DeformationError("first-order quotient dimension is incorrect")

    @property
    def every_action_generator_in_kernel(self) -> bool:
        return True

    @property
    def ring(self) -> BaseRing:
        return self.jacobian.ring

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "Brent_tangent_complex_report",
            "matrix_format": self.jacobian.matrix_format.to_json(),
            "coefficient_field": self.ring.label,
            "characteristic": self.ring.characteristic,
            "rank_scope": "all ranks recomputed over this declared field",
            "equation_count": self.jacobian.equation_count,
            "variable_count": self.jacobian.variable_count,
            "jacobian_rank": self.jacobian.coefficient_rank,
            "jacobian_nullity": self.jacobian.nullity,
            "action_parameter_count": len(self.orbit_tangents.directions),
            "orbit_tangent_rank": self.orbit_tangents.tangent_rank,
            "stabilizer_Lie_dimension": self.stabilizer.dimension,
            "every_infinitesimal_action_generator_in_kernel": True,
            "first_order_quotient_dimension": self.first_order_quotient_dimension,
            "local_dimension_inferred": False,
            "coarse_moduli_dimension_inferred": False,
            "warning": (
                "First-order quotient data is not a local/coarse dimension without "
                "smoothness, stabilizer, and stack/coarse-space hypotheses."
            ),
            "positive_characteristic_policy": (
                "characteristic-p ranks are emitted only after recomputation in that field"
            ),
        }


def tangent_complex_report(
    decomposition: Decomposition,
    matrix_format: MatrixFormat,
) -> TangentComplexReport:
    jacobian = brent_jacobian(decomposition, matrix_format)
    tangents = orbit_tangent_data(decomposition, matrix_format)
    stabilizer = stabilizer_lie_algebra(tangents)
    return TangentComplexReport(
        jacobian,
        tangents,
        stabilizer,
        jacobian.nullity - tangents.tangent_rank,
    )


__all__ = [
    "ACTION_SCOPE", "BrentJacobian", "BrentVariable", "DENSE_DEFORMATION_SCOPE",
    "DeformationError",
    "DirectionalDerivativeCertificate", "JACOBIAN_CONSTRUCTION",
    "MAX_DEFORMATION_ACTION_ELIMINATION_WORK",
    "MAX_DEFORMATION_ACTION_PEAK_CELLS",
    "MAX_DEFORMATION_DIRECTION_CELLS", "MAX_DEFORMATION_EQUATIONS",
    "MAX_DEFORMATION_FACTOR_DIMENSION", "MAX_DEFORMATION_JACOBIAN_CELLS",
    "MAX_DEFORMATION_JACOBIAN_ELIMINATION_WORK",
    "MAX_DEFORMATION_JACOBIAN_PEAK_CELLS",
    "MAX_DEFORMATION_STABILIZER_BASIS_CELLS", "MAX_DEFORMATION_VARIABLES",
    "OrbitTangentData", "StabilizerLieAlgebra",
    "TangentComplexReport", "brent_jacobian", "deformation_resource_preflight",
    "directional_coefficient_derivative", "directional_derivative_certificate",
    "jacobian_directional_derivative", "orbit_tangent_data",
    "stabilizer_lie_algebra", "tangent_complex_report",
]
