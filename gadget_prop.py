"""Typed syntax and evaluation for the declared matrix-gadget PROP fragment.

The syntax has atomic rank-one gadgets, parallel sums, and matrix Kronecker
composition.  Implemented rewrites are checked for type, exact tensor
evaluation, and multiplication-cost effect.  Completeness and coherence are
not claimed here; see :mod:`gadget_prop.md` for the soundness theorem.
"""

from __future__ import annotations

from collections.abc import Mapping as MappingABC
from dataclasses import dataclass, field
from itertools import islice
from typing import Sequence, TypeAlias

from equivalence import GaugeWitness
from exact_linalg import BaseRing, Scalar
from operations import (
    MAX_OPERATION_TERMS,
    MAX_OPERATION_TENSOR_CELLS,
    OperationError,
    matrix_format_resource_preflight,
)
from relations import PresentationGaugeWitness, ReversibleSyzygyWitness
from tensor_scheme import (
    Decomposition,
    FactorSpace,
    MatrixFormat,
    RankOneTerm,
    Tensor,
    TensorSpace,
)


PROP_SOUNDNESS_THEOREM_TAG = "[FOUNDATIONAL THM P4-PROP-SOUNDNESS]"
MAX_PROP_AST_NODES = 8192
MAX_PROP_AST_DEPTH = 128
MAX_PROP_EVALUATION_WORK = MAX_OPERATION_TENSOR_CELLS
MAX_PROP_PARALLEL_OPERANDS = MAX_OPERATION_TERMS
IMPLEMENTED_REWRITE_KINDS = (
    "presentation_gauge",
    "parallel_permutation",
    "parallel_associativity",
    "Kronecker_left_distribution",
    "Kronecker_right_distribution",
    "reversible_syzygy",
)


class GadgetPropError(ValueError):
    """A gadget expression, rewrite, or evaluation certificate is invalid."""


_ANALYSIS_SEAL = object()


@dataclass(frozen=True)
class _ExpressionAnalysis:
    matrix_format: MatrixFormat
    space: TensorSpace
    multiplicative_cost: int
    node_count: int
    depth: int
    support_bound: int
    evaluation_work: int
    seal: object = field(repr=False, compare=False)


def _bounded_nontext_items(values: object, cap: int, label: str) -> tuple[object, ...]:
    """Consume at most ``cap + 1`` items and normalize shell failures."""

    if isinstance(values, (str, bytes, bytearray, MappingABC)):
        raise GadgetPropError(f"{label} must be a nontext, nonmapping sequence")
    try:
        iterator = iter(values)  # type: ignore[arg-type]
        items = tuple(islice(iterator, cap + 1))
    except Exception as exc:
        raise GadgetPropError(f"{label} must be a finite iterable") from exc
    if len(items) > cap:
        raise GadgetPropError(f"{label} exceeds its hard item ceiling")
    return items


def _check_scalar_analysis_bounds(node_count: int, depth: int, work: int) -> None:
    if node_count > MAX_PROP_AST_NODES:
        raise GadgetPropError("PROP expression exceeds its hard AST-node ceiling")
    if depth > MAX_PROP_AST_DEPTH:
        raise GadgetPropError("PROP expression exceeds its hard AST-depth ceiling")
    if work > MAX_PROP_EVALUATION_WORK:
        raise GadgetPropError("PROP expression exceeds its hard evaluation-work ceiling")


def _new_analysis(
    matrix_format: MatrixFormat,
    space: TensorSpace,
    multiplicative_cost: int,
    node_count: int,
    depth: int,
    support_bound: int,
    evaluation_work: int,
) -> _ExpressionAnalysis:
    _check_scalar_analysis_bounds(node_count, depth, evaluation_work)
    try:
        matrix_format_resource_preflight(
            matrix_format, multiplicative_cost, ring=space.ring
        )
    except OperationError as exc:
        raise GadgetPropError(str(exc)) from exc
    if (type(matrix_format) is not MatrixFormat
            or type(space) is not TensorSpace
            or not isinstance(support_bound, int) or isinstance(support_bound, bool)
            or support_bound < 0 or support_bound > space.coordinate_count):
        raise GadgetPropError("PROP analysis metadata is malformed")
    return _ExpressionAnalysis(
        matrix_format, space, multiplicative_cost, node_count, depth,
        support_bound, evaluation_work, _ANALYSIS_SEAL,
    )


@dataclass(frozen=True)
class GadgetAtom:
    matrix_format: MatrixFormat
    term: RankOneTerm
    label: str
    _analysis: _ExpressionAnalysis = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        if type(self.matrix_format) is not MatrixFormat or type(self.term) is not RankOneTerm:
            raise GadgetPropError("gadget atom requires a matrix format and rank-one term")
        try:
            term_space = self.term.space
            term_factors = self.term.factors
        except AttributeError as exc:
            raise GadgetPropError("gadget atom rank-one data are missing") from exc
        if (type(term_space) is not TensorSpace
                or type(term_space.factors) is not tuple
                or any(type(factor_space) is not FactorSpace
                       for factor_space in term_space.factors)
                or type(term_factors) is not tuple
                or any(type(factor) is not tuple for factor in term_factors)):
            raise GadgetPropError("gadget atom requires canonical rank-one data")
        try:
            matrix_format_resource_preflight(
                self.matrix_format, 1, ring=term_space.ring
            )
            expected_space = self.matrix_format.tensor_space(term_space.ring)
            canonical_term = RankOneTerm(term_space, term_factors)
        except OperationError as exc:
            raise GadgetPropError(str(exc)) from exc
        except (ValueError, TypeError, AttributeError) as exc:
            raise GadgetPropError(str(exc)) from exc
        if term_space != expected_space or canonical_term != self.term:
            raise GadgetPropError("gadget atom has an incompatible matrix type")
        if not canonical_term.is_nonzero:
            raise GadgetPropError("gadget atom must lie in the nonzero rank-one locus")
        if not isinstance(self.label, str) or not self.label.strip():
            raise GadgetPropError("gadget atom label must be nonempty")
        support_bound = 1
        for factor in canonical_term.factors:
            support_bound *= sum(
                not canonical_term.space.ring.is_zero(value) for value in factor
            )
        object.__setattr__(self, "term", canonical_term)
        object.__setattr__(self, "_analysis", _new_analysis(
            self.matrix_format, canonical_term.space, 1, 1, 1,
            support_bound, support_bound,
        ))


@dataclass(frozen=True)
class GadgetParallel:
    operands: tuple["GadgetExpression", ...]
    _analysis: _ExpressionAnalysis = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        normalized_operands = _bounded_nontext_items(
            self.operands, MAX_PROP_PARALLEL_OPERANDS, "parallel operands"
        )
        if not normalized_operands or any(not _is_expression(value) for value in normalized_operands):
            raise GadgetPropError("parallel expression requires typed nonempty operands")
        analyses = tuple(_expression_analysis(value) for value in normalized_operands)
        first_format = analyses[0].matrix_format
        first_space = analyses[0].space
        if any(value.matrix_format != first_format or value.space != first_space
               for value in analyses):
            raise GadgetPropError("parallel operands require exactly the same PROP type")
        object.__setattr__(self, "operands", normalized_operands)
        support_bound = min(
            first_space.coordinate_count,
            sum(value.support_bound for value in analyses),
        )
        object.__setattr__(self, "_analysis", _new_analysis(
            first_format,
            first_space,
            sum(value.multiplicative_cost for value in analyses),
            1 + sum(value.node_count for value in analyses),
            1 + max(value.depth for value in analyses),
            support_bound,
            sum(value.evaluation_work + value.support_bound for value in analyses),
        ))


@dataclass(frozen=True)
class GadgetKronecker:
    left: "GadgetExpression"
    right: "GadgetExpression"
    _analysis: _ExpressionAnalysis = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        if not _is_expression(self.left) or not _is_expression(self.right):
            raise GadgetPropError("Kronecker syntax requires two typed expressions")
        left = _expression_analysis(self.left)
        right = _expression_analysis(self.right)
        if left.space.ring != right.space.ring:
            raise GadgetPropError("Kronecker expressions use different coefficient rings")
        result = MatrixFormat(
            left.matrix_format.m * right.matrix_format.m,
            left.matrix_format.n * right.matrix_format.n,
            left.matrix_format.p * right.matrix_format.p,
        )
        cost = left.multiplicative_cost * right.multiplicative_cost
        node_count = 1 + left.node_count + right.node_count
        depth = 1 + max(left.depth, right.depth)
        pair_work = left.support_bound * right.support_bound * 3
        evaluation_work = left.evaluation_work + right.evaluation_work + pair_work
        _check_scalar_analysis_bounds(node_count, depth, evaluation_work)
        try:
            matrix_format_resource_preflight(
                result, cost, ring=left.space.ring,
            )
        except OperationError as exc:
            raise GadgetPropError(str(exc)) from exc
        result_space = result.tensor_space(left.space.ring)
        object.__setattr__(self, "_analysis", _new_analysis(
            result,
            result_space,
            cost,
            node_count,
            depth,
            min(result_space.coordinate_count,
                left.support_bound * right.support_bound),
            evaluation_work,
        ))


GadgetExpression: TypeAlias = GadgetAtom | GadgetParallel | GadgetKronecker


def _is_expression(value: object) -> bool:
    return type(value) in (GadgetAtom, GadgetParallel, GadgetKronecker)


def _expression_analysis(expression: object) -> _ExpressionAnalysis:
    if not _is_expression(expression):
        raise GadgetPropError("unknown gadget expression type")
    try:
        analysis = expression._analysis  # type: ignore[union-attr]
    except AttributeError as exc:
        raise GadgetPropError("PROP expression lacks canonical cached analysis") from exc
    if (type(analysis) is not _ExpressionAnalysis
            or analysis.seal is not _ANALYSIS_SEAL
            or type(analysis.matrix_format) is not MatrixFormat
            or type(analysis.space) is not TensorSpace
            or any(type(value) is not int or value < 0 for value in (
                analysis.multiplicative_cost, analysis.node_count, analysis.depth,
                analysis.support_bound, analysis.evaluation_work,
            ))
            or analysis.multiplicative_cost < 1
            or analysis.node_count < 1
            or analysis.depth < 1
            or analysis.support_bound > analysis.space.coordinate_count):
        raise GadgetPropError("PROP expression cached analysis is malformed")
    _check_scalar_analysis_bounds(
        analysis.node_count, analysis.depth, analysis.evaluation_work
    )
    return analysis


def _validate_expression_tree(expression: object) -> _ExpressionAnalysis:
    """Single bounded postorder pass checking syntax and cached metadata."""

    root = _expression_analysis(expression)
    stack: list[tuple[object, int, bool]] = [(expression, 1, False)]
    occurrences = 0
    maximum_depth = 0
    while stack:
        node, depth, expanded = stack.pop()
        if not _is_expression(node):
            raise GadgetPropError("PROP tree contains a noncanonical syntax node")
        cached = _expression_analysis(node)
        if expanded:
            if type(node) is GadgetAtom:
                rebuilt: GadgetExpression = GadgetAtom(
                    node.matrix_format, node.term, node.label
                )
                if rebuilt.term != node.term:
                    raise GadgetPropError("PROP atom data are not canonical")
            elif type(node) is GadgetParallel:
                if type(node.operands) is not tuple:
                    raise GadgetPropError("PROP parallel operands are not canonical")
                rebuilt = GadgetParallel(node.operands)
            else:
                rebuilt = GadgetKronecker(node.left, node.right)
            if _expression_analysis(rebuilt) != cached:
                raise GadgetPropError("PROP cached analysis disagrees with canonical syntax")
            continue
        occurrences += 1
        maximum_depth = max(maximum_depth, depth)
        if occurrences > MAX_PROP_AST_NODES or depth > MAX_PROP_AST_DEPTH:
            raise GadgetPropError("PROP tree exceeds its declared syntax bounds")
        stack.append((node, depth, True))
        if type(node) is GadgetAtom:
            if type(node.term) is not RankOneTerm:
                raise GadgetPropError("PROP tree contains a noncanonical atom term")
        elif type(node) is GadgetParallel:
            if type(node.operands) is not tuple:
                raise GadgetPropError("PROP parallel operands are not canonical")
            for operand in reversed(node.operands):
                stack.append((operand, depth + 1, False))
        else:
            stack.append((node.right, depth + 1, False))
            stack.append((node.left, depth + 1, False))
    if occurrences != root.node_count or maximum_depth != root.depth:
        raise GadgetPropError("PROP cached syntax counts disagree with its tree")
    return root


def expression_format(expression: GadgetExpression) -> MatrixFormat:
    return _expression_analysis(expression).matrix_format


def expression_space(expression: GadgetExpression) -> TensorSpace:
    return _expression_analysis(expression).space


def multiplication_cost(expression: GadgetExpression) -> int:
    return _expression_analysis(expression).multiplicative_cost


def expression_resource_profile(expression: GadgetExpression) -> dict[str, object]:
    analysis = _validate_expression_tree(expression)
    return {
        "ast_node_count": analysis.node_count,
        "ast_node_ceiling": MAX_PROP_AST_NODES,
        "ast_depth": analysis.depth,
        "ast_depth_ceiling": MAX_PROP_AST_DEPTH,
        "evaluation_work": analysis.evaluation_work,
        "evaluation_work_ceiling": MAX_PROP_EVALUATION_WORK,
        "support_bound": analysis.support_bound,
        "multiplicative_cost": analysis.multiplicative_cost,
        "matrix_format": analysis.matrix_format.to_json(),
    }


def _matrix_tensor_kronecker(
    left_tensor: Tensor,
    left_format: MatrixFormat,
    right_tensor: Tensor,
    right_format: MatrixFormat,
    result_analysis: _ExpressionAnalysis,
) -> Tensor:
    if type(left_tensor) is not Tensor or type(right_tensor) is not Tensor:
        raise GadgetPropError("tensor Kronecker evaluation requires canonical tensors")
    if left_tensor.space.ring != right_tensor.space.ring:
        raise GadgetPropError("tensor Kronecker factors use different rings")
    result_format = result_analysis.matrix_format
    ring = left_tensor.space.ring
    result_space = result_analysis.space
    if (result_format != MatrixFormat(
            left_format.m * right_format.m,
            left_format.n * right_format.n,
            left_format.p * right_format.p,
            ) or result_space.ring != ring):
        raise GadgetPropError("cached Kronecker result type is inconsistent")
    work = len(left_tensor.entries) * len(right_tensor.entries) * 3
    if work > MAX_PROP_EVALUATION_WORK:
        raise GadgetPropError("PROP Kronecker evaluation exceeds its hard work ceiling")
    coefficients = {}
    right_shapes = (
        (right_format.m, right_format.n),
        (right_format.n, right_format.p),
        (right_format.m, right_format.p),
    )
    for left_coordinate, left_value in left_tensor.entries:
        for right_coordinate, right_value in right_tensor.entries:
            output_coordinate = []
            for factor in range(3):
                left_row, left_column = left_format.unflatten(factor, left_coordinate[factor])
                right_row, right_column = right_format.unflatten(
                    factor, right_coordinate[factor]
                )
                output_coordinate.append(result_format.flat_index(
                    factor,
                    left_row * right_shapes[factor][0] + right_row,
                    left_column * right_shapes[factor][1] + right_column,
                ))
            coordinate = tuple(output_coordinate)
            value = ring.mul(left_value, right_value)
            coefficients[coordinate] = ring.add(
                coefficients.get(coordinate, ring.zero), value
            )
    return Tensor(result_space, coefficients)


def _evaluate_gadget_expression_unchecked(expression: GadgetExpression) -> Tensor:
    if type(expression) is GadgetAtom:
        return Tensor(
            expression.term.space,
            dict(expression.term.iter_expanded_entries()),
        )
    if type(expression) is GadgetParallel:
        space = _expression_analysis(expression).space
        result = Tensor.zero(space)
        for operand in expression.operands:
            result = result + _evaluate_gadget_expression_unchecked(operand)
        return result
    if type(expression) is GadgetKronecker:
        return _matrix_tensor_kronecker(
            _evaluate_gadget_expression_unchecked(expression.left),
            _expression_analysis(expression.left).matrix_format,
            _evaluate_gadget_expression_unchecked(expression.right),
            _expression_analysis(expression.right).matrix_format,
            _expression_analysis(expression),
        )
    raise GadgetPropError("unknown gadget expression type")


def evaluate_gadget_expression(expression: GadgetExpression) -> Tensor:
    _validate_expression_tree(expression)
    return _evaluate_gadget_expression_unchecked(expression)


def _canonical_certificate_space(value: object) -> TensorSpace:
    if (type(value) is not TensorSpace
            or type(value.ring) is not BaseRing
            or type(value.ring.kind) is not str
            or (value.ring.modulus is not None
                and type(value.ring.modulus) is not int)
            or type(value.factors) is not tuple
            or type(value.name) is not str):
        raise GadgetPropError(
            "evaluation certificate requires canonical tensor-space storage"
        )
    factors: list[FactorSpace] = []
    for factor in value.factors:
        if (type(factor) is not FactorSpace
                or type(factor.name) is not str
                or type(factor.basis) is not tuple
                or any(type(item) is not str for item in factor.basis)):
            raise GadgetPropError(
                "evaluation certificate requires canonical factor-space storage"
            )
        try:
            factors.append(FactorSpace(factor.name, factor.basis))
        except (TypeError, ValueError, AttributeError) as exc:
            raise GadgetPropError(
                "evaluation certificate has malformed factor-space storage"
            ) from exc
    try:
        ring = BaseRing(value.ring.kind, value.ring.modulus)
        return TensorSpace(ring, tuple(factors), value.name)
    except (TypeError, ValueError, AttributeError) as exc:
        raise GadgetPropError(
            "evaluation certificate has malformed tensor-space storage"
        ) from exc


def _certificate_space_data(space: TensorSpace) -> tuple[object, ...]:
    return (
        space.ring.kind,
        space.ring.modulus,
        tuple((factor.name, factor.basis) for factor in space.factors),
        space.name,
    )


def _canonical_certificate_tensor(value: object) -> Tensor:
    """Validate and reconstruct a tensor without using its equality method."""

    if type(value) is not Tensor:
        raise GadgetPropError("evaluation certificate requires an exact Tensor")
    canonical_space = _canonical_certificate_space(value.space)
    entries = value.entries
    if type(entries) is not tuple:
        raise GadgetPropError(
            "evaluation certificate requires canonical tensor entry storage"
        )
    scalar_type = type(canonical_space.ring.zero)
    for entry in entries:
        if type(entry) is not tuple or len(entry) != 2:
            raise GadgetPropError(
                "evaluation certificate requires canonical tensor entries"
            )
        coordinate, scalar = entry
        if (type(coordinate) is not tuple
                or any(type(index) is not int for index in coordinate)
                or type(scalar) is not scalar_type):
            raise GadgetPropError(
                "evaluation certificate requires canonical tensor entry payloads"
            )
    try:
        canonical = Tensor(canonical_space, dict(entries))
    except (TypeError, ValueError, AttributeError) as exc:
        raise GadgetPropError(
            "evaluation certificate has malformed tensor entry data"
        ) from exc
    if canonical.entries != entries:
        raise GadgetPropError(
            "evaluation certificate tensor entries are not canonically stored"
        )
    return canonical


def _certificate_tensor_data_equal(left: Tensor, right: Tensor) -> bool:
    return (
        _certificate_space_data(left.space)
        == _certificate_space_data(right.space)
        and left.entries == right.entries
    )


@dataclass(frozen=True)
class GadgetEvaluationCertificate:
    expression: GadgetExpression
    evaluation: Tensor
    multiplicative_cost: int

    def __post_init__(self) -> None:
        analysis = _validate_expression_tree(self.expression)
        expected_cost = analysis.multiplicative_cost
        if (type(self.multiplicative_cost) is not int
                or not int.__eq__(self.multiplicative_cost, expected_cost)):
            raise GadgetPropError("PROP evaluation certificate has the wrong cost")
        evaluation = _canonical_certificate_tensor(self.evaluation)
        expected = _canonical_certificate_tensor(
            evaluate_gadget_expression(self.expression)
        )
        if not _certificate_tensor_data_equal(evaluation, expected):
            raise GadgetPropError("PROP evaluation certificate has the wrong tensor")
        object.__setattr__(self, "evaluation", evaluation)

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "typed_gadget_PROP_evaluation",
            "matrix_format": expression_format(self.expression).to_json(),
            "coefficient_ring": self.evaluation.space.ring.label,
            "multiplicative_cost": self.multiplicative_cost,
            "evaluation_exact": True,
            "soundness_theorem": PROP_SOUNDNESS_THEOREM_TAG,
        }


def evaluation_certificate(expression: GadgetExpression) -> GadgetEvaluationCertificate:
    analysis = _validate_expression_tree(expression)
    return GadgetEvaluationCertificate(
        expression, evaluate_gadget_expression(expression), analysis.multiplicative_cost
    )


def _flatten_parallel(expression: GadgetExpression) -> tuple[GadgetExpression, ...]:
    if type(expression) is not GadgetParallel:
        return (expression,)
    return tuple(
        nested
        for operand in expression.operands
        for nested in _flatten_parallel(operand)
    )


def _rank_one_kronecker(
    left_term: RankOneTerm,
    left_format: MatrixFormat,
    right_term: RankOneTerm,
    right_format: MatrixFormat,
) -> RankOneTerm:
    ring = left_term.space.ring
    if ring != right_term.space.ring:
        raise GadgetPropError("rank-one Kronecker terms use different rings")
    result_format = MatrixFormat(
        left_format.m * right_format.m,
        left_format.n * right_format.n,
        left_format.p * right_format.p,
    )
    try:
        matrix_format_resource_preflight(result_format, 1, ring=ring)
    except OperationError as exc:
        raise GadgetPropError(str(exc)) from exc
    result_space = result_format.tensor_space(ring)
    output_factors = []
    right_shapes = (
        (right_format.m, right_format.n),
        (right_format.n, right_format.p),
        (right_format.m, right_format.p),
    )
    for factor in range(3):
        output = [ring.zero] * result_format.factor_dimensions[factor]
        for left_index, left_value in enumerate(left_term.factors[factor]):
            left_row, left_column = left_format.unflatten(factor, left_index)
            for right_index, right_value in enumerate(right_term.factors[factor]):
                right_row, right_column = right_format.unflatten(factor, right_index)
                output_index = result_format.flat_index(
                    factor,
                    left_row * right_shapes[factor][0] + right_row,
                    left_column * right_shapes[factor][1] + right_column,
                )
                output[output_index] = ring.mul(left_value, right_value)
        output_factors.append(tuple(output))
    return RankOneTerm(result_space, tuple(output_factors))


def _expression_decomposition(expression: GadgetExpression) -> Decomposition:
    """Interpret PROP syntax as its ordered rank-one presentation."""

    if type(expression) is GadgetAtom:
        return Decomposition(expression.term.space, (expression.term,))
    if type(expression) is GadgetParallel:
        terms = tuple(
            term
            for operand in expression.operands
            for term in _expression_decomposition(operand).terms
        )
        return Decomposition(expression_space(expression), terms)
    if type(expression) is GadgetKronecker:
        left = _expression_decomposition(expression.left)
        right = _expression_decomposition(expression.right)
        terms = tuple(
            _rank_one_kronecker(
                left_term,
                expression_format(expression.left),
                right_term,
                expression_format(expression.right),
            )
            for left_term in left.terms
            for right_term in right.terms
        )
        return Decomposition(expression_space(expression), terms)
    raise GadgetPropError("unknown gadget expression type")


@dataclass(frozen=True)
class _ParallelPermutationGenerator:
    order: tuple[int, ...]

    def __post_init__(self) -> None:
        if (type(self.order) is not tuple
                or any(not isinstance(index, int) or isinstance(index, bool)
                       for index in self.order)):
            raise GadgetPropError("parallel permutation generator is malformed")


@dataclass(frozen=True)
class _ParallelAssociativityGenerator:
    """Exact marker for ordered flattening/unflattening."""


@dataclass(frozen=True)
class _KroneckerDistributionGenerator:
    side: str

    def __post_init__(self) -> None:
        if self.side not in {"left", "right"}:
            raise GadgetPropError("Kronecker distribution side is invalid")


@dataclass(frozen=True)
class GadgetRewrite:
    source: GadgetExpression
    target: GadgetExpression
    rewrite_kind: str
    provenance: str
    generator_witness: object | None = None

    def __post_init__(self) -> None:
        if not _is_expression(self.source) or not _is_expression(self.target):
            raise GadgetPropError("rewrite endpoints must be typed gadget expressions")
        _validate_expression_tree(self.source)
        _validate_expression_tree(self.target)
        if self.rewrite_kind not in IMPLEMENTED_REWRITE_KINDS:
            raise GadgetPropError("rewrite kind is not an implemented generator")
        if not isinstance(self.provenance, str) or not self.provenance.strip():
            raise GadgetPropError("rewrite provenance must be nonempty")
        if (expression_format(self.source) != expression_format(self.target)
                or expression_space(self.source) != expression_space(self.target)):
            raise GadgetPropError("rewrite endpoints have incompatible PROP types")
        if self.rewrite_kind == "presentation_gauge":
            if (type(self.source) is not GadgetAtom
                    or type(self.target) is not GadgetAtom
                    or type(self.generator_witness) is not PresentationGaugeWitness):
                raise GadgetPropError("gauge rewrite requires its exact gauge witness")
            expected_source = Decomposition(self.source.term.space, (self.source.term,))
            expected_target = Decomposition(self.target.term.space, (self.target.term,))
            if (self.generator_witness.source != expected_source
                    or self.generator_witness.target != expected_target
                    or type(self.generator_witness.gauge) is not GaugeWitness
                    or multiplication_cost(self.source) != multiplication_cost(self.target)):
                raise GadgetPropError("gauge rewrite witness or exact target is incorrect")
        if self.rewrite_kind == "parallel_permutation":
            if (type(self.source) is not GadgetParallel
                    or type(self.target) is not GadgetParallel
                    or type(self.generator_witness) is not _ParallelPermutationGenerator):
                raise GadgetPropError("parallel permutation requires its exact generator")
            order = self.generator_witness.order
            if (tuple(sorted(order)) != tuple(range(len(self.source.operands)))
                    or self.target != GadgetParallel(tuple(
                        self.source.operands[index] for index in order
                    ))):
                raise GadgetPropError("parallel permutation target is not the declared order")
        if self.rewrite_kind == "parallel_associativity":
            if (type(self.source) is not GadgetParallel
                    or type(self.target) is not GadgetParallel
                    or type(self.generator_witness) is not _ParallelAssociativityGenerator):
                raise GadgetPropError("parallel associativity requires parallel syntax")
            source_nested = any(type(value) is GadgetParallel
                                for value in self.source.operands)
            target_nested = any(type(value) is GadgetParallel
                                for value in self.target.operands)
            forward = (
                source_nested
                and self.target == GadgetParallel(_flatten_parallel(self.source))
            )
            backward = (
                target_nested
                and self.source == GadgetParallel(_flatten_parallel(self.target))
            )
            if (not (forward or backward) or self.source == self.target
                    or _flatten_parallel(self.source) != _flatten_parallel(self.target)):
                raise GadgetPropError(
                    "parallel associativity must be exact ordered flattening"
                )
        if self.rewrite_kind in {
            "Kronecker_left_distribution", "Kronecker_right_distribution"
        }:
            side = "left" if self.rewrite_kind == "Kronecker_left_distribution" else "right"
            if (type(self.generator_witness) is not _KroneckerDistributionGenerator
                    or self.generator_witness.side != side
                    or type(self.source) is not GadgetKronecker
                    or type(self.target) is not GadgetParallel):
                raise GadgetPropError("Kronecker distribution has the wrong generator syntax")
            distributed = self.source.left if side == "left" else self.source.right
            fixed = self.source.right if side == "left" else self.source.left
            if type(distributed) is not GadgetParallel or len(distributed.operands) < 2:
                raise GadgetPropError("distribution requires at least two ordered summands")
            expected_operands = tuple(
                GadgetKronecker(operand, fixed) if side == "left"
                else GadgetKronecker(fixed, operand)
                for operand in distributed.operands
            )
            if (self.target != GadgetParallel(expected_operands)
                    or multiplication_cost(self.target)
                    != multiplication_cost(self.source)):
                raise GadgetPropError(
                    "Kronecker distribution target is not the ordered cost-neutral expansion"
                )
        if self.rewrite_kind == "reversible_syzygy":
            if type(self.generator_witness) is not ReversibleSyzygyWitness:
                raise GadgetPropError("reversible syzygy requires its exact relation witness")
            if (self.generator_witness.source != _expression_decomposition(self.source)
                    or self.generator_witness.target
                    != _expression_decomposition(self.target)):
                raise GadgetPropError("reversible syzygy witness has different endpoints")
        if evaluate_gadget_expression(self.source) != evaluate_gadget_expression(self.target):
            raise GadgetPropError("implemented rewrite is not evaluation-sound")

    @property
    def cost_effect(self) -> int:
        return multiplication_cost(self.target) - multiplication_cost(self.source)

    def reverse(self) -> "GadgetRewrite":
        if self.rewrite_kind not in {
            "presentation_gauge", "parallel_permutation",
            "parallel_associativity", "reversible_syzygy",
        }:
            raise GadgetPropError("directed distribution generator has no rewrite inverse")
        generator_witness = self.generator_witness
        if type(generator_witness) is PresentationGaugeWitness:
            generator_witness = generator_witness.inverse()
        elif type(generator_witness) is _ParallelPermutationGenerator:
            inverse = [0] * len(generator_witness.order)
            for target_index, source_index in enumerate(generator_witness.order):
                inverse[source_index] = target_index
            generator_witness = _ParallelPermutationGenerator(tuple(inverse))
        elif type(generator_witness) is ReversibleSyzygyWitness:
            generator_witness = generator_witness.reverse()
        return GadgetRewrite(
            self.target, self.source, self.rewrite_kind,
            f"reverse({self.provenance})",
            generator_witness,
        )

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "typed_gadget_PROP_rewrite",
            "rewrite_kind": self.rewrite_kind,
            "provenance": self.provenance,
            "generator_witness_type": type(self.generator_witness).__name__,
            "source_cost": multiplication_cost(self.source),
            "target_cost": multiplication_cost(self.target),
            "cost_effect": self.cost_effect,
            "well_typed": True,
            "evaluation_sound": True,
            "soundness_theorem": PROP_SOUNDNESS_THEOREM_TAG,
        }


def gauge_rewrite(
    atom: GadgetAtom,
    left_scale: Scalar,
    middle_scale: Scalar,
) -> GadgetRewrite:
    if type(atom) is not GadgetAtom:
        raise GadgetPropError("gauge rewrite requires an atomic gadget")
    ring = atom.term.space.ring
    try:
        gauge = GaugeWitness(ring, ((left_scale, middle_scale),))
        source = Decomposition(atom.term.space, (atom.term,))
        target_decomposition = gauge.apply(source)
        relation_witness = PresentationGaugeWitness(
            source, target_decomposition, gauge
        )
    except ValueError as exc:
        raise GadgetPropError(str(exc)) from exc
    target_term = target_decomposition.terms[0]
    target = GadgetAtom(atom.matrix_format, target_term, f"gauge({atom.label})")
    return GadgetRewrite(
        atom, target, "presentation_gauge", "rank-one term gauge", relation_witness
    )


def parallel_permutation_rewrite(
    source: GadgetParallel,
    order: Sequence[int],
) -> GadgetRewrite:
    if type(source) is not GadgetParallel:
        raise GadgetPropError("parallel permutation requires a parallel source")
    permutation = _bounded_nontext_items(
        order, len(source.operands), "parallel permutation order"
    )
    if (any(not isinstance(index, int) or isinstance(index, bool) for index in permutation)
            or tuple(sorted(permutation)) != tuple(range(len(source.operands)))):
        raise GadgetPropError("parallel order is not a permutation")
    target = GadgetParallel(tuple(source.operands[index] for index in permutation))
    return GadgetRewrite(
        source, target, "parallel_permutation", "summand permutation",
        _ParallelPermutationGenerator(permutation),
    )


def parallel_associativity_rewrite(source: GadgetParallel) -> GadgetRewrite:
    if type(source) is not GadgetParallel:
        raise GadgetPropError("parallel associativity requires a parallel source")
    target = GadgetParallel(_flatten_parallel(source))
    return GadgetRewrite(
        source, target, "parallel_associativity", "parallel flattening",
        _ParallelAssociativityGenerator(),
    )


def kronecker_left_distribution_rewrite(
    left: GadgetParallel,
    right: GadgetExpression,
) -> GadgetRewrite:
    if type(left) is not GadgetParallel or not _is_expression(right):
        raise GadgetPropError("distribution requires a parallel left input")
    source = GadgetKronecker(left, right)
    target = GadgetParallel(tuple(GadgetKronecker(operand, right)
                                  for operand in left.operands))
    return GadgetRewrite(
        source, target, "Kronecker_left_distribution",
        "bilinearity of tensor Kronecker product",
        _KroneckerDistributionGenerator("left"),
    )


def kronecker_right_distribution_rewrite(
    left: GadgetExpression,
    right: GadgetParallel,
) -> GadgetRewrite:
    if not _is_expression(left) or type(right) is not GadgetParallel:
        raise GadgetPropError("distribution requires a parallel right input")
    source = GadgetKronecker(left, right)
    target = GadgetParallel(tuple(
        GadgetKronecker(left, operand) for operand in right.operands
    ))
    return GadgetRewrite(
        source, target, "Kronecker_right_distribution",
        "bilinearity of tensor Kronecker product",
        _KroneckerDistributionGenerator("right"),
    )


def reversible_syzygy_rewrite(
    source: GadgetExpression,
    target: GadgetExpression,
    move_id: str,
) -> GadgetRewrite:
    if not isinstance(move_id, str) or not move_id.strip():
        raise GadgetPropError("syzygy rewrite move ID must be nonempty")
    if not _is_expression(source) or not _is_expression(target):
        raise GadgetPropError("syzygy rewrite endpoints must be typed expressions")
    _validate_expression_tree(source)
    _validate_expression_tree(target)
    try:
        witness = ReversibleSyzygyWitness(
            _expression_decomposition(source),
            _expression_decomposition(target),
            move_id,
        )
    except ValueError as exc:
        raise GadgetPropError(str(exc)) from exc
    return GadgetRewrite(source, target, "reversible_syzygy", move_id, witness)


__all__ = [
    "GadgetAtom", "GadgetEvaluationCertificate", "GadgetExpression",
    "GadgetKronecker", "GadgetParallel", "GadgetPropError", "GadgetRewrite",
    "IMPLEMENTED_REWRITE_KINDS", "MAX_PROP_AST_DEPTH", "MAX_PROP_AST_NODES",
    "MAX_PROP_EVALUATION_WORK", "MAX_PROP_PARALLEL_OPERANDS",
    "PROP_SOUNDNESS_THEOREM_TAG",
    "evaluate_gadget_expression", "evaluation_certificate", "expression_format",
    "expression_resource_profile", "expression_space", "gauge_rewrite",
    "kronecker_left_distribution_rewrite",
    "kronecker_right_distribution_rewrite", "multiplication_cost",
    "parallel_associativity_rewrite",
    "parallel_permutation_rewrite", "reversible_syzygy_rewrite",
]
