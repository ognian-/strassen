"""Typed syntax and evaluation for the declared matrix-gadget PROP fragment.

The v1 syntax has atomic rank-one gadgets, parallel sums, and matrix Kronecker
composition.  The v2 extension adds closed, side-typed linear hubs and formal
``collect`` inverses for the two distribution directions.  Implemented
rewrites are checked for type, exact tensor evaluation, and separate
multiplicative/linear cost effects.  Completeness and coherence are not
claimed here; see :mod:`gadget_prop.md` for the soundness theorem.
"""

from __future__ import annotations

from collections.abc import Mapping as MappingABC
from dataclasses import dataclass, field
from fractions import Fraction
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


PROP_SOUNDNESS_THEOREM_V1_TAG = "[FOUNDATIONAL THM P4-PROP-SOUNDNESS]"
PROP_SOUNDNESS_THEOREM_V2_TAG = "[FOUNDATIONAL THM P5-PROP-SOUNDNESS-V2]"
# Backwards-compatible public name used by the Phase-4 hub-free API.
PROP_SOUNDNESS_THEOREM_TAG = PROP_SOUNDNESS_THEOREM_V1_TAG
MAX_PROP_AST_NODES = 8192
MAX_PROP_AST_DEPTH = 128
MAX_PROP_EVALUATION_WORK = MAX_OPERATION_TENSOR_CELLS
MAX_PROP_VALIDATION_WORK = MAX_OPERATION_TENSOR_CELLS
MAX_PROP_PARALLEL_OPERANDS = MAX_OPERATION_TERMS
MAX_PROP_HUB_FEEDS = MAX_OPERATION_TERMS
MAX_PROP_HUB_LABEL_LENGTH = 256
IMPLEMENTED_REWRITE_KINDS = (
    "presentation_gauge",
    "parallel_permutation",
    "parallel_associativity",
    "Kronecker_left_distribution",
    "Kronecker_right_distribution",
    "Kronecker_left_collect",
    "Kronecker_right_collect",
    "hub_expand",
    "hub_collapse",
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
    linear_cost: int
    node_count: int
    depth: int
    support_bound: int
    evaluation_work: int
    validation_work: int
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


def _check_scalar_analysis_bounds(
    node_count: int,
    depth: int,
    evaluation_work: int,
    validation_work: int,
    *,
    enforce_validation: bool,
) -> None:
    if node_count > MAX_PROP_AST_NODES:
        raise GadgetPropError("PROP expression exceeds its hard AST-node ceiling")
    if depth > MAX_PROP_AST_DEPTH:
        raise GadgetPropError("PROP expression exceeds its hard AST-depth ceiling")
    if evaluation_work > MAX_PROP_EVALUATION_WORK:
        raise GadgetPropError("PROP expression exceeds its hard evaluation-work ceiling")
    if enforce_validation and validation_work > MAX_PROP_VALIDATION_WORK:
        raise GadgetPropError("PROP expression exceeds its hard validation-work ceiling")


def _new_analysis(
    matrix_format: MatrixFormat,
    space: TensorSpace,
    multiplicative_cost: int,
    linear_cost: int,
    node_count: int,
    depth: int,
    support_bound: int,
    evaluation_work: int,
    validation_work: int,
) -> _ExpressionAnalysis:
    _check_scalar_analysis_bounds(
        node_count, depth, evaluation_work, validation_work,
        enforce_validation=type(linear_cost) is int and linear_cost > 0,
    )
    try:
        matrix_format_resource_preflight(
            matrix_format, multiplicative_cost, ring=space.ring
        )
    except OperationError as exc:
        raise GadgetPropError(str(exc)) from exc
    if (type(matrix_format) is not MatrixFormat
            or type(space) is not TensorSpace
            or type(multiplicative_cost) is not int or multiplicative_cost < 1
            or type(linear_cost) is not int or linear_cost < 0
            or type(validation_work) is not int or validation_work < 1
            or not isinstance(support_bound, int) or isinstance(support_bound, bool)
            or support_bound < 0 or support_bound > space.coordinate_count):
        raise GadgetPropError("PROP analysis metadata is malformed")
    return _ExpressionAnalysis(
        matrix_format, space, multiplicative_cost, linear_cost, node_count, depth,
        support_bound, evaluation_work, validation_work, _ANALYSIS_SEAL,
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
            self.matrix_format, canonical_term.space, 1, 0, 1, 1,
            support_bound, support_bound, support_bound,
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
            sum(value.linear_cost for value in analyses),
            1 + sum(value.node_count for value in analyses),
            1 + max(value.depth for value in analyses),
            support_bound,
            sum(value.evaluation_work + value.support_bound for value in analyses),
            1 + sum(
                value.validation_work + value.multiplicative_cost
                for value in analyses
            ),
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
        validation_work = (
            1 + left.validation_work + right.validation_work + 3 * cost
        )
        _check_scalar_analysis_bounds(
            node_count, depth, evaluation_work, validation_work,
            enforce_validation=(left.linear_cost + right.linear_cost) > 0,
        )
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
            left.linear_cost + right.linear_cost,
            node_count,
            depth,
            min(result_space.coordinate_count,
                left.support_bound * right.support_bound),
            evaluation_work,
            validation_work,
        ))


@dataclass(frozen=True)
class GadgetHubFeed:
    """One explicit use of a hub at an ordered presentation endpoint."""

    feed_id: str
    endpoint_slot: int
    coefficient: Scalar
    companion_factors: tuple[tuple[Scalar, ...], tuple[Scalar, ...]]

    def __post_init__(self) -> None:
        if (type(self.feed_id) is not str or not self.feed_id.strip()
                or len(self.feed_id) > MAX_PROP_HUB_LABEL_LENGTH):
            raise GadgetPropError("hub feed ID must be an exact bounded nonempty string")
        if type(self.endpoint_slot) is not int or self.endpoint_slot < 0:
            raise GadgetPropError("hub feed endpoint slot must be a nonnegative integer")
        if (type(self.coefficient) not in (int, Fraction)
                or isinstance(self.coefficient, bool)):
            raise GadgetPropError("hub feed coefficient must be an exact scalar")
        if (type(self.companion_factors) is not tuple
                or len(self.companion_factors) != 2
                or any(type(factor) is not tuple or not factor
                       for factor in self.companion_factors)
                or any(type(value) not in (int, Fraction) or isinstance(value, bool)
                       for factor in self.companion_factors for value in factor)):
            raise GadgetPropError("hub feed companion factors need one exact typed pair")


@dataclass(frozen=True)
class _ValidatedExpression:
    """One occurrence's canonical analysis and ordered presentation."""

    analysis: _ExpressionAnalysis
    decomposition: Decomposition


@dataclass(frozen=True)
class _CanonicalHubNode:
    """Canonical local data produced without recursively rebuilding a body."""

    producer_factor: tuple[Scalar, ...]
    feeds: tuple[GadgetHubFeed, ...]
    augmented_closure_witness: Tensor
    analysis: _ExpressionAnalysis
    decomposition: Decomposition


@dataclass(frozen=True)
class GadgetHub:
    """A side-typed hub with bound producer and full augmented closure data."""

    body: "GadgetExpression"
    side: str
    producer_slot: int
    producer_factor: tuple[Scalar, ...]
    feeds: tuple[GadgetHubFeed, ...]
    augmented_closure_witness: Tensor
    label: str
    _analysis: _ExpressionAnalysis = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        try:
            if not _is_expression(self.body):
                raise GadgetPropError("hub requires an exact typed body expression")
            body = _validate_expression_tree_with_decomposition(self.body)
            canonical = _canonicalize_hub_node(
                self, body, require_canonical_storage=False
            )
            object.__setattr__(
                self, "producer_factor", canonical.producer_factor
            )
            object.__setattr__(self, "feeds", canonical.feeds)
            object.__setattr__(
                self, "augmented_closure_witness",
                canonical.augmented_closure_witness,
            )
            object.__setattr__(self, "_analysis", canonical.analysis)
        except GadgetPropError:
            raise
        except (TypeError, ValueError, AttributeError, KeyError, IndexError) as exc:
            raise GadgetPropError("malformed canonical hub construction") from exc

    @property
    def hub_linear_cost(self) -> int:
        return self._analysis.linear_cost - _expression_analysis(self.body).linear_cost


GadgetExpression: TypeAlias = (
    GadgetAtom | GadgetParallel | GadgetKronecker | GadgetHub
)


def _is_expression(value: object) -> bool:
    return type(value) in (GadgetAtom, GadgetParallel, GadgetKronecker, GadgetHub)


def _hub_augmented_space(space: TensorSpace, side_index: int) -> TensorSpace:
    if (type(space) is not TensorSpace or type(side_index) is not int
            or not 0 <= side_index < 3):
        raise GadgetPropError("hub augmentation requires one canonical factor side")
    factors = list(space.factors)
    selected = factors[side_index]
    hub_label = "__P5_FORMAL_HUB__"
    while hub_label in selected.basis:
        hub_label += "_"
    factors[side_index] = FactorSpace(
        selected.name, selected.basis + (hub_label,)
    )
    coordinate_count = 1
    for factor in factors:
        coordinate_count *= factor.dimension
        if coordinate_count > MAX_PROP_EVALUATION_WORK:
            raise GadgetPropError(
                "hub augmented tensor space exceeds the hard cell ceiling"
            )
    return TensorSpace(
        space.ring, tuple(factors), f"{space.name}__P5_hub_side_{side_index}"
    )


def _hub_residual_work(space: TensorSpace, side_index: int, feed_count: int) -> int:
    """Preflight the declared dense-cell budget before building a residual."""

    if type(feed_count) is not int or feed_count < 0:
        raise GadgetPropError("hub residual feed count must be a nonnegative integer")
    work = _hub_augmented_space(space, side_index).coordinate_count * feed_count
    if work > MAX_PROP_EVALUATION_WORK:
        raise GadgetPropError("hub residual exceeds the hard work ceiling")
    return work


def _hub_augmented_residual(
    space: TensorSpace,
    side_index: int,
    feeds: tuple[GadgetHubFeed, ...],
) -> Tensor:
    """Recompute the exact formal-H tensor residual from real feed contexts."""

    augmented = _hub_augmented_space(space, side_index)
    ring = space.ring
    result = Tensor.zero(augmented)
    hub_vector = (ring.zero,) * space.dimensions[side_index] + (ring.one,)
    companion_indices = tuple(index for index in range(3) if index != side_index)
    for feed in feeds:
        factors: list[tuple[Scalar, ...] | None] = [None, None, None]
        factors[side_index] = hub_vector
        for companion_index, companion in zip(
            companion_indices, feed.companion_factors
        ):
            factors[companion_index] = companion
        try:
            term = RankOneTerm(
                augmented,
                tuple(factor for factor in factors if factor is not None),
            )
            result = result + term.expand().scale(feed.coefficient)
        except (TypeError, ValueError, AttributeError) as exc:
            raise GadgetPropError("hub feed is not a typed augmented tensor") from exc
    return result


def _exact_scalar_vector_equal(
    left: object, right: tuple[Scalar, ...]
) -> bool:
    return (
        type(left) is tuple
        and len(left) == len(right)  # type: ignore[arg-type]
        and all(
            type(left_value) is type(right_value) and left_value == right_value
            for left_value, right_value in zip(left, right)  # type: ignore[arg-type]
        )
    )


def _hub_feed_storage_equal(
    left: GadgetHubFeed, right: GadgetHubFeed
) -> bool:
    return (
        type(left) is GadgetHubFeed
        and type(left.feed_id) is str
        and left.feed_id == right.feed_id
        and type(left.endpoint_slot) is int
        and left.endpoint_slot == right.endpoint_slot
        and type(left.coefficient) is type(right.coefficient)
        and left.coefficient == right.coefficient
        and type(left.companion_factors) is tuple
        and len(left.companion_factors) == 2
        and all(
            _exact_scalar_vector_equal(left_factor, right_factor)
            for left_factor, right_factor in zip(
                left.companion_factors, right.companion_factors
            )
        )
    )


def _apply_hub_feeds_to_decomposition(
    body: Decomposition,
    side_index: int,
    producer_factor: tuple[Scalar, ...],
    feeds: tuple[GadgetHubFeed, ...],
) -> Decomposition:
    """Build one hub node's presentation from an already validated body."""

    ring = body.space.ring
    endpoint_coefficients: dict[int, Scalar] = {}
    for feed in feeds:
        endpoint_coefficients[feed.endpoint_slot] = ring.add(
            endpoint_coefficients.get(feed.endpoint_slot, ring.zero),
            feed.coefficient,
        )
    terms: list[RankOneTerm] = []
    for slot, term in enumerate(body.terms):
        coefficient = endpoint_coefficients.get(slot, ring.zero)
        if ring.is_zero(coefficient):
            terms.append(term)
            continue
        factors = list(term.factors)
        factors[side_index] = tuple(
            ring.add(value, ring.mul(coefficient, producer_value))
            for value, producer_value in zip(
                factors[side_index], producer_factor
            )
        )
        try:
            modified = RankOneTerm(body.space, tuple(factors))
        except (TypeError, ValueError, AttributeError) as exc:
            raise GadgetPropError(
                "hub feed did not produce a canonical rank-one endpoint"
            ) from exc
        if not modified.is_nonzero:
            raise GadgetPropError("hub feeds would create a zero multiplicative factor")
        terms.append(modified)
    try:
        return Decomposition(body.space, tuple(terms))
    except (TypeError, ValueError, AttributeError) as exc:
        raise GadgetPropError("hub presentation reconstruction is malformed") from exc


def _canonicalize_hub_node(
    node: GadgetHub,
    body: _ValidatedExpression,
    *,
    require_canonical_storage: bool,
) -> _CanonicalHubNode:
    """Validate one hub node using a body proven canonical by its caller."""

    try:
        if type(node) is not GadgetHub:
            raise GadgetPropError("local hub validation requires an exact hub node")
        if type(body) is not _ValidatedExpression:
            raise GadgetPropError("local hub validation requires a validated body")
        analysis = body.analysis
        decomposition = body.decomposition
        if (decomposition.space != analysis.space
                or len(decomposition.terms) != analysis.multiplicative_cost):
            raise GadgetPropError("validated hub body presentation is inconsistent")
        if type(node.side) is not str or node.side not in {"A", "B", "C"}:
            raise GadgetPropError("hub side must be exactly A, B, or C")
        side_index = {"A": 0, "B": 1, "C": 2}[node.side]
        if (type(node.label) is not str or not node.label.strip()
                or len(node.label) > MAX_PROP_HUB_LABEL_LENGTH):
            raise GadgetPropError("hub label must be an exact bounded nonempty string")
        if (type(node.producer_slot) is not int
                or not 0 <= node.producer_slot < len(decomposition.terms)):
            raise GadgetPropError(
                "hub producer slot is outside the canonical body presentation"
            )
        if type(node.producer_factor) is not tuple:
            raise GadgetPropError("hub producer factor must use exact tuple storage")
        ring = analysis.space.ring
        producer_factor = tuple(
            ring.coerce(value) for value in node.producer_factor
        )
        expected_producer = decomposition.terms[
            node.producer_slot
        ].factors[side_index]
        if producer_factor != expected_producer:
            raise GadgetPropError(
                "hub producer factor is not the selected slot's actual side factor"
            )
        if (type(node.feeds) is not tuple or len(node.feeds) < 2
                or len(node.feeds) > MAX_PROP_HUB_FEEDS
                or any(type(feed) is not GadgetHubFeed for feed in node.feeds)):
            raise GadgetPropError(
                "hub feeds require a bounded exact tuple of typed occurrences"
            )
        companion_indices = tuple(
            index for index in range(3) if index != side_index
        )
        canonical_feeds: list[GadgetHubFeed] = []
        for feed in node.feeds:
            # Re-run the feed's own exact-shell checks in case frozen storage
            # was altered after construction.
            GadgetHubFeed(
                feed.feed_id,
                feed.endpoint_slot,
                feed.coefficient,
                feed.companion_factors,
            )
            if not 0 <= feed.endpoint_slot < len(decomposition.terms):
                raise GadgetPropError("hub feed endpoint is outside the presentation")
            coefficient = ring.coerce(feed.coefficient)
            if ring.is_zero(coefficient):
                raise GadgetPropError("hub feed coefficient must be nonzero")
            companions = tuple(
                tuple(ring.coerce(value) for value in factor)
                for factor in feed.companion_factors
            )
            expected_companions = tuple(
                decomposition.terms[feed.endpoint_slot].factors[index]
                for index in companion_indices
            )
            if companions != expected_companions:
                raise GadgetPropError(
                    "hub feed companions do not match its canonical endpoint"
                )
            canonical_feed = GadgetHubFeed(
                feed.feed_id, feed.endpoint_slot, coefficient, companions
            )
            if (require_canonical_storage
                    and not _hub_feed_storage_equal(feed, canonical_feed)):
                raise GadgetPropError("hub feed storage is not canonical")
            canonical_feeds.append(canonical_feed)
        canonical_feed_tuple = tuple(canonical_feeds)
        if len({feed.feed_id for feed in canonical_feed_tuple}) != len(
            canonical_feed_tuple
        ):
            raise GadgetPropError("hub feed occurrence IDs must be unique")
        if (require_canonical_storage
                and not _exact_scalar_vector_equal(
                    node.producer_factor, producer_factor
                )):
            raise GadgetPropError("hub producer factor storage is not canonical")

        residual_work = _hub_residual_work(
            analysis.space, side_index, len(canonical_feed_tuple)
        )
        if analysis.evaluation_work > MAX_PROP_EVALUATION_WORK - residual_work:
            raise GadgetPropError(
                "hub expression exceeds the hard evaluation-work ceiling"
            )
        local_validation_work = (
            1 + analysis.multiplicative_cost
            + len(canonical_feed_tuple) + residual_work
        )
        if analysis.validation_work > (
            MAX_PROP_VALIDATION_WORK - local_validation_work
        ):
            raise GadgetPropError(
                "hub expression exceeds the hard validation-work ceiling"
            )
        residual = _hub_augmented_residual(
            analysis.space, side_index, canonical_feed_tuple
        )
        witness = _canonical_certificate_tensor(
            node.augmented_closure_witness
        )
        if not _certificate_tensor_data_equal(witness, residual):
            raise GadgetPropError(
                "hub augmented closure witness disagrees with exact feed residual"
            )
        if residual.entries:
            raise GadgetPropError(
                "unclosed full augmented hub residual is not valid PROP syntax"
            )
        producer_additions = max(
            0, sum(not ring.is_zero(value) for value in producer_factor) - 1
        )
        hub_linear_cost = producer_additions + len(canonical_feed_tuple)
        node_analysis = _new_analysis(
            analysis.matrix_format,
            analysis.space,
            analysis.multiplicative_cost,
            analysis.linear_cost + hub_linear_cost,
            1 + analysis.node_count,
            1 + analysis.depth,
            analysis.support_bound,
            analysis.evaluation_work + residual_work,
            analysis.validation_work + local_validation_work,
        )
        decomposition = _apply_hub_feeds_to_decomposition(
            decomposition, side_index, producer_factor, canonical_feed_tuple
        )
        return _CanonicalHubNode(
            producer_factor,
            canonical_feed_tuple,
            witness,
            node_analysis,
            decomposition,
        )
    except GadgetPropError:
        raise
    except (TypeError, ValueError, AttributeError, KeyError, IndexError) as exc:
        raise GadgetPropError("malformed canonical hub construction") from exc


def _hub_projected_residual(hub: GadgetHub, body_space: TensorSpace) -> Tensor:
    """Project the formal hub coordinate to its bound producer factor."""

    side_index = {"A": 0, "B": 1, "C": 2}[hub.side]
    augmented = _hub_augmented_residual(
        body_space, side_index, hub.feeds
    )
    output = Tensor.zero(body_space)
    ring = output.space.ring
    hub_coordinate = output.space.dimensions[side_index]
    coefficients: dict[tuple[int, ...], Scalar] = {}
    for coordinate, value in augmented.entries:
        if coordinate[side_index] != hub_coordinate:
            raise GadgetPropError("hub residual escaped its formal coordinate")
        for producer_index, producer_value in enumerate(hub.producer_factor):
            projected = list(coordinate)
            projected[side_index] = producer_index
            projected_coordinate = tuple(projected)
            contribution = ring.mul(value, producer_value)
            coefficients[projected_coordinate] = ring.add(
                coefficients.get(projected_coordinate, ring.zero), contribution
            )
    return Tensor(output.space, coefficients)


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
                analysis.multiplicative_cost, analysis.linear_cost,
                analysis.node_count, analysis.depth,
                analysis.support_bound, analysis.evaluation_work,
                analysis.validation_work,
            ))
            or analysis.multiplicative_cost < 1
            or analysis.node_count < 1
            or analysis.depth < 1
            or analysis.support_bound > analysis.space.coordinate_count):
        raise GadgetPropError("PROP expression cached analysis is malformed")
    _check_scalar_analysis_bounds(
        analysis.node_count, analysis.depth,
        analysis.evaluation_work, analysis.validation_work,
        enforce_validation=analysis.linear_cost > 0,
    )
    return analysis


def _validate_expression_tree_with_decomposition(
    expression: object,
) -> _ValidatedExpression:
    """Validate every syntax occurrence once in bounded postorder.

    Results live on an occurrence stack rather than in an object-keyed cache,
    so repeated DAG nodes are charged and checked independently.  A local hub
    check consumes its already validated child result and never invokes the
    public hub constructor.
    """

    root = _expression_analysis(expression)
    stack: list[tuple[object, int, bool]] = [(expression, 1, False)]
    results: list[_ValidatedExpression] = []
    occurrences = 0
    maximum_depth = 0
    while stack:
        node, depth, expanded = stack.pop()
        if not _is_expression(node):
            raise GadgetPropError("PROP tree contains a noncanonical syntax node")
        cached = _expression_analysis(node)
        if not expanded:
            occurrences += 1
            maximum_depth = max(maximum_depth, depth)
            if occurrences > MAX_PROP_AST_NODES or depth > MAX_PROP_AST_DEPTH:
                raise GadgetPropError("PROP tree exceeds its declared syntax bounds")
            stack.append((node, depth, True))
            if type(node) is GadgetAtom:
                if type(node.term) is not RankOneTerm:
                    raise GadgetPropError(
                        "PROP tree contains a noncanonical atom term"
                    )
            elif type(node) is GadgetParallel:
                if type(node.operands) is not tuple:
                    raise GadgetPropError(
                        "PROP parallel operands are not canonical"
                    )
                for operand in reversed(node.operands):
                    stack.append((operand, depth + 1, False))
            elif type(node) is GadgetKronecker:
                stack.append((node.right, depth + 1, False))
                stack.append((node.left, depth + 1, False))
            else:
                stack.append((node.body, depth + 1, False))
            continue

        if type(node) is GadgetAtom:
            rebuilt: GadgetExpression = GadgetAtom(
                node.matrix_format, node.term, node.label
            )
            if rebuilt.term != node.term:
                raise GadgetPropError("PROP atom data are not canonical")
            expected = _expression_analysis(rebuilt)
            decomposition = Decomposition(expected.space, (rebuilt.term,))
        elif type(node) is GadgetParallel:
            operand_count = len(node.operands)
            if operand_count > len(results):
                raise GadgetPropError("PROP postorder operand state is malformed")
            children = results[-operand_count:] if operand_count else []
            if operand_count:
                del results[-operand_count:]
            rebuilt = GadgetParallel(node.operands)
            expected = _expression_analysis(rebuilt)
            decomposition = Decomposition(
                expected.space,
                tuple(
                    term
                    for child in children
                    for term in child.decomposition.terms
                ),
            )
        elif type(node) is GadgetKronecker:
            if len(results) < 2:
                raise GadgetPropError("PROP postorder product state is malformed")
            left, right = results[-2:]
            del results[-2:]
            rebuilt = GadgetKronecker(node.left, node.right)
            expected = _expression_analysis(rebuilt)
            decomposition = Decomposition(
                expected.space,
                tuple(
                    _rank_one_kronecker(
                        left_term,
                        left.analysis.matrix_format,
                        right_term,
                        right.analysis.matrix_format,
                    )
                    for left_term in left.decomposition.terms
                    for right_term in right.decomposition.terms
                ),
            )
        else:
            if not results:
                raise GadgetPropError("PROP postorder hub state is malformed")
            body = results.pop()
            canonical = _canonicalize_hub_node(
                node, body, require_canonical_storage=True
            )
            expected = canonical.analysis
            decomposition = canonical.decomposition
        if expected != cached:
            raise GadgetPropError(
                "PROP cached analysis disagrees with canonical syntax"
            )
        if (decomposition.space != expected.space
                or len(decomposition.terms) != expected.multiplicative_cost):
            raise GadgetPropError(
                "PROP ordered presentation disagrees with canonical analysis"
            )
        results.append(_ValidatedExpression(cached, decomposition))
    if (occurrences != root.node_count or maximum_depth != root.depth
            or len(results) != 1 or results[0].analysis != root):
        raise GadgetPropError("PROP cached syntax counts disagree with its tree")
    return results[0]


def _validate_expression_tree(expression: object) -> _ExpressionAnalysis:
    return _validate_expression_tree_with_decomposition(expression).analysis


def expression_format(expression: GadgetExpression) -> MatrixFormat:
    return _validate_expression_tree(expression).matrix_format


def expression_space(expression: GadgetExpression) -> TensorSpace:
    return _validate_expression_tree(expression).space


def multiplication_cost(expression: GadgetExpression) -> int:
    return _validate_expression_tree(expression).multiplicative_cost


def linear_cost(expression: GadgetExpression) -> int:
    """Return the declared direct-addition cost of all linear hub data."""

    return _validate_expression_tree(expression).linear_cost


def expression_resource_profile(expression: GadgetExpression) -> dict[str, object]:
    analysis = _validate_expression_tree(expression)
    profile: dict[str, object] = {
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
    if _expression_has_hub(expression):
        profile.update({
            "linear_cost": analysis.linear_cost,
            "validation_work": analysis.validation_work,
            "validation_work_ceiling": MAX_PROP_VALIDATION_WORK,
        })
    return profile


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
    if type(expression) is GadgetHub:
        # Evaluate the actual feed-modified ordered presentation.  Constructor
        # closedness proves this agrees with the body after projection.
        return _expression_decomposition_unchecked(expression).expand()
    raise GadgetPropError("unknown gadget expression type")


def evaluate_gadget_expression(expression: GadgetExpression) -> Tensor:
    validated = _validate_expression_tree_with_decomposition(expression)
    return validated.decomposition.expand()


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
        validated = _validate_expression_tree_with_decomposition(self.expression)
        expected_cost = validated.analysis.multiplicative_cost
        if (type(self.multiplicative_cost) is not int
                or not int.__eq__(self.multiplicative_cost, expected_cost)):
            raise GadgetPropError("PROP evaluation certificate has the wrong cost")
        evaluation = _canonical_certificate_tensor(self.evaluation)
        expected = _canonical_certificate_tensor(
            validated.decomposition.expand()
        )
        if not _certificate_tensor_data_equal(evaluation, expected):
            raise GadgetPropError("PROP evaluation certificate has the wrong tensor")
        object.__setattr__(self, "evaluation", evaluation)

    def to_data(self) -> dict[str, object]:
        canonical = GadgetEvaluationCertificate(
            self.expression, self.evaluation, self.multiplicative_cost
        )
        if canonical != self:
            raise GadgetPropError(
                "evaluation serialization requires canonical certificate storage"
            )
        data: dict[str, object] = {
            "kind": "typed_gadget_PROP_evaluation",
            "matrix_format": expression_format(self.expression).to_json(),
            "coefficient_ring": self.evaluation.space.ring.label,
            "multiplicative_cost": self.multiplicative_cost,
            "evaluation_exact": True,
            "soundness_theorem": _expression_soundness_tag(self.expression),
        }
        if _expression_has_hub(self.expression):
            data["linear_cost"] = linear_cost(self.expression)
        return data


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


def _hub_modified_decomposition(hub: GadgetHub) -> Decomposition:
    """Apply every real feed occurrence to its canonical endpoint factor."""

    if type(hub) is not GadgetHub:
        raise GadgetPropError("hub decomposition requires an exact hub node")
    return _validate_expression_tree_with_decomposition(hub).decomposition


def _expression_decomposition_unchecked(
    expression: GadgetExpression,
) -> Decomposition:
    """Polynomial interpreter for a tree already validated at its boundary."""

    if type(expression) is GadgetAtom:
        return Decomposition(expression.term.space, (expression.term,))
    if type(expression) is GadgetParallel:
        terms = tuple(
            term
            for operand in expression.operands
            for term in _expression_decomposition_unchecked(operand).terms
        )
        return Decomposition(_expression_analysis(expression).space, terms)
    if type(expression) is GadgetKronecker:
        left = _expression_decomposition_unchecked(expression.left)
        right = _expression_decomposition_unchecked(expression.right)
        left_analysis = _expression_analysis(expression.left)
        right_analysis = _expression_analysis(expression.right)
        terms = tuple(
            _rank_one_kronecker(
                left_term,
                left_analysis.matrix_format,
                right_term,
                right_analysis.matrix_format,
            )
            for left_term in left.terms
            for right_term in right.terms
        )
        return Decomposition(_expression_analysis(expression).space, terms)
    if type(expression) is GadgetHub:
        body = _expression_decomposition_unchecked(expression.body)
        return _apply_hub_feeds_to_decomposition(
            body,
            {"A": 0, "B": 1, "C": 2}[expression.side],
            expression.producer_factor,
            expression.feeds,
        )
    raise GadgetPropError("unknown gadget expression type")


def _expression_decomposition(expression: GadgetExpression) -> Decomposition:
    """Validate once, then return the canonical ordered presentation."""

    return _validate_expression_tree_with_decomposition(expression).decomposition


def _expression_has_hub(expression: GadgetExpression) -> bool:
    if type(expression) is GadgetHub:
        return True
    if type(expression) is GadgetParallel:
        return any(_expression_has_hub(operand) for operand in expression.operands)
    if type(expression) is GadgetKronecker:
        return (_expression_has_hub(expression.left)
                or _expression_has_hub(expression.right))
    return False


def _expression_soundness_tag(expression: GadgetExpression) -> str:
    return (PROP_SOUNDNESS_THEOREM_V2_TAG
            if _expression_has_hub(expression)
            else PROP_SOUNDNESS_THEOREM_V1_TAG)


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
class _KroneckerCollectionGenerator:
    side: str

    def __post_init__(self) -> None:
        if self.side not in {"left", "right"}:
            raise GadgetPropError("Kronecker collection side is invalid")


@dataclass(frozen=True)
class _HubRewriteGenerator:
    direction: str

    def __post_init__(self) -> None:
        if self.direction not in {"expand", "collapse"}:
            raise GadgetPropError("hub rewrite direction is invalid")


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
        source_validated = _validate_expression_tree_with_decomposition(self.source)
        target_validated = _validate_expression_tree_with_decomposition(self.target)
        source_analysis = source_validated.analysis
        target_analysis = target_validated.analysis
        if self.rewrite_kind not in IMPLEMENTED_REWRITE_KINDS:
            raise GadgetPropError("rewrite kind is not an implemented generator")
        if not isinstance(self.provenance, str) or not self.provenance.strip():
            raise GadgetPropError("rewrite provenance must be nonempty")
        if (source_analysis.matrix_format != target_analysis.matrix_format
                or source_analysis.space != target_analysis.space):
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
                    or source_analysis.multiplicative_cost
                    != target_analysis.multiplicative_cost):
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
                    or target_analysis.multiplicative_cost
                    != source_analysis.multiplicative_cost):
                raise GadgetPropError(
                    "Kronecker distribution target is not the ordered cost-neutral expansion"
                )
        if self.rewrite_kind in {
            "Kronecker_left_collect", "Kronecker_right_collect"
        }:
            side = "left" if self.rewrite_kind == "Kronecker_left_collect" else "right"
            if (type(self.generator_witness) is not _KroneckerCollectionGenerator
                    or self.generator_witness.side != side
                    or type(self.source) is not GadgetParallel
                    or type(self.target) is not GadgetKronecker):
                raise GadgetPropError("Kronecker collect has the wrong generator syntax")
            if len(self.source.operands) < 2:
                raise GadgetPropError("collect requires at least two ordered products")
            if any(type(operand) is not GadgetKronecker
                   for operand in self.source.operands):
                raise GadgetPropError("collect source must be ordered Kronecker products")
            products = self.source.operands
            if side == "left":
                fixed = products[0].right  # type: ignore[union-attr]
                if any(product.right != fixed for product in products):  # type: ignore[union-attr]
                    raise GadgetPropError("left collect products do not share a right factor")
                expected = GadgetKronecker(
                    GadgetParallel(tuple(product.left for product in products)),  # type: ignore[union-attr]
                    fixed,
                )
            else:
                fixed = products[0].left  # type: ignore[union-attr]
                if any(product.left != fixed for product in products):  # type: ignore[union-attr]
                    raise GadgetPropError("right collect products do not share a left factor")
                expected = GadgetKronecker(
                    fixed,
                    GadgetParallel(tuple(product.right for product in products)),  # type: ignore[union-attr]
                )
            if (self.target != expected
                    or target_analysis.multiplicative_cost
                    != source_analysis.multiplicative_cost):
                raise GadgetPropError(
                    "Kronecker collect target is not the ordered cost-neutral contraction"
                )
        if self.rewrite_kind in {"hub_expand", "hub_collapse"}:
            direction = "expand" if self.rewrite_kind == "hub_expand" else "collapse"
            if (type(self.generator_witness) is not _HubRewriteGenerator
                    or self.generator_witness.direction != direction):
                raise GadgetPropError("hub rewrite requires its exact direction witness")
            hub = self.target if direction == "expand" else self.source
            body = self.source if direction == "expand" else self.target
            if type(hub) is not GadgetHub or hub.body != body:
                raise GadgetPropError("hub rewrite endpoints are not an exact expand/collapse pair")
            if source_analysis.multiplicative_cost != target_analysis.multiplicative_cost:
                raise GadgetPropError("hub rewrite changed multiplicative cost")
        if self.rewrite_kind == "reversible_syzygy":
            if type(self.generator_witness) is not ReversibleSyzygyWitness:
                raise GadgetPropError("reversible syzygy requires its exact relation witness")
            if (self.generator_witness.source != source_validated.decomposition
                    or self.generator_witness.target
                    != target_validated.decomposition):
                raise GadgetPropError("reversible syzygy witness has different endpoints")
        if (source_validated.decomposition.expand()
                != target_validated.decomposition.expand()):
            raise GadgetPropError("implemented rewrite is not evaluation-sound")

    @property
    def cost_effect(self) -> int:
        return multiplication_cost(self.target) - multiplication_cost(self.source)

    @property
    def multiplicative_cost_effect(self) -> int:
        """Spelled-out v2 alias; ``cost_effect`` remains the v1 API."""

        return self.cost_effect

    @property
    def linear_cost_effect(self) -> int:
        return linear_cost(self.target) - linear_cost(self.source)

    def reverse(self) -> "GadgetRewrite":
        canonical = GadgetRewrite(
            self.source, self.target, self.rewrite_kind,
            self.provenance, self.generator_witness,
        )
        if canonical != self:
            raise GadgetPropError("rewrite inverse requires canonical storage")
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
        canonical = GadgetRewrite(
            self.source, self.target, self.rewrite_kind,
            self.provenance, self.generator_witness,
        )
        if canonical != self:
            raise GadgetPropError(
                "rewrite serialization requires canonical certificate storage"
            )
        data: dict[str, object] = {
            "kind": "typed_gadget_PROP_rewrite",
            "rewrite_kind": self.rewrite_kind,
            "provenance": self.provenance,
            "generator_witness_type": type(self.generator_witness).__name__,
            "source_cost": multiplication_cost(self.source),
            "target_cost": multiplication_cost(self.target),
            "cost_effect": self.cost_effect,
            "well_typed": True,
            "evaluation_sound": True,
            "soundness_theorem": (
                PROP_SOUNDNESS_THEOREM_V2_TAG
                if self.rewrite_kind in {
                    "Kronecker_left_collect", "Kronecker_right_collect",
                    "hub_expand", "hub_collapse",
                } or _expression_has_hub(self.source)
                or _expression_has_hub(self.target)
                else PROP_SOUNDNESS_THEOREM_V1_TAG
            ),
        }
        if (self.rewrite_kind in {
                "Kronecker_left_collect", "Kronecker_right_collect",
                "hub_expand", "hub_collapse",
                }
                or _expression_has_hub(self.source)
                or _expression_has_hub(self.target)):
            data.update({
                "multiplicative_cost_effect": self.multiplicative_cost_effect,
                "source_linear_cost": linear_cost(self.source),
                "target_linear_cost": linear_cost(self.target),
                "linear_cost_effect": self.linear_cost_effect,
                "multiplicative_cost_effect_zero": self.cost_effect == 0,
                "evaluation_difference_coefficientwise_zero": True,
            })
        return data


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


def kronecker_left_collect_rewrite(source: GadgetParallel) -> GadgetRewrite:
    """Collect ``(X_i boxtimes Y)_i`` into ``(parallel_i X_i) boxtimes Y``."""

    if type(source) is not GadgetParallel or len(source.operands) < 2:
        raise GadgetPropError("left collect requires at least two parallel products")
    if any(type(operand) is not GadgetKronecker for operand in source.operands):
        raise GadgetPropError("left collect requires Kronecker-product operands")
    products = source.operands
    fixed = products[0].right  # type: ignore[union-attr]
    if any(product.right != fixed for product in products):  # type: ignore[union-attr]
        raise GadgetPropError("left collect products require one exact right factor")
    target = GadgetKronecker(
        GadgetParallel(tuple(product.left for product in products)),  # type: ignore[union-attr]
        fixed,
    )
    return GadgetRewrite(
        source, target, "Kronecker_left_collect",
        "formal inverse of left Kronecker distribution",
        _KroneckerCollectionGenerator("left"),
    )


def kronecker_right_collect_rewrite(source: GadgetParallel) -> GadgetRewrite:
    """Collect ``(X boxtimes Y_i)_i`` into ``X boxtimes (parallel_i Y_i)``."""

    if type(source) is not GadgetParallel or len(source.operands) < 2:
        raise GadgetPropError("right collect requires at least two parallel products")
    if any(type(operand) is not GadgetKronecker for operand in source.operands):
        raise GadgetPropError("right collect requires Kronecker-product operands")
    products = source.operands
    fixed = products[0].left  # type: ignore[union-attr]
    if any(product.left != fixed for product in products):  # type: ignore[union-attr]
        raise GadgetPropError("right collect products require one exact left factor")
    target = GadgetKronecker(
        fixed,
        GadgetParallel(tuple(product.right for product in products)),  # type: ignore[union-attr]
    )
    return GadgetRewrite(
        source, target, "Kronecker_right_collect",
        "formal inverse of right Kronecker distribution",
        _KroneckerCollectionGenerator("right"),
    )


def distribution_inverse_rewrite(rewrite: GadgetRewrite) -> GadgetRewrite:
    """Return the typed formal inverse of a distribute/collect generator.

    This explicit v2 API deliberately does not change the v1 ``reverse()``
    contract, under which directed distribution has no generic inverse.
    """

    if type(rewrite) is not GadgetRewrite:
        raise GadgetPropError("distribution inverse requires an exact gadget rewrite")
    canonical = GadgetRewrite(
        rewrite.source, rewrite.target, rewrite.rewrite_kind,
        rewrite.provenance, rewrite.generator_witness,
    )
    if canonical != rewrite:
        raise GadgetPropError("distribution inverse requires canonical rewrite storage")
    if rewrite.rewrite_kind == "Kronecker_left_distribution":
        inverse = kronecker_left_collect_rewrite(rewrite.target)  # type: ignore[arg-type]
    elif rewrite.rewrite_kind == "Kronecker_right_distribution":
        inverse = kronecker_right_collect_rewrite(rewrite.target)  # type: ignore[arg-type]
    elif rewrite.rewrite_kind == "Kronecker_left_collect":
        target = rewrite.target
        if type(target) is not GadgetKronecker or type(target.left) is not GadgetParallel:
            raise GadgetPropError("left collect target lost its canonical syntax")
        inverse = kronecker_left_distribution_rewrite(target.left, target.right)
    elif rewrite.rewrite_kind == "Kronecker_right_collect":
        target = rewrite.target
        if type(target) is not GadgetKronecker or type(target.right) is not GadgetParallel:
            raise GadgetPropError("right collect target lost its canonical syntax")
        inverse = kronecker_right_distribution_rewrite(target.left, target.right)
    else:
        raise GadgetPropError("rewrite is not a Kronecker distribute/collect generator")
    if inverse.source != rewrite.target or inverse.target != rewrite.source:
        raise GadgetPropError("formal distribution inverse did not round-trip exactly")
    return inverse


def _hub_feed_from_validated(
    validated: _ValidatedExpression,
    side: str,
    endpoint_slot: int,
    coefficient: Scalar,
    feed_id: str,
) -> GadgetHubFeed:
    if type(side) is not str or side not in {"A", "B", "C"}:
        raise GadgetPropError("hub feed side must be exactly A, B, or C")
    if type(endpoint_slot) is not int:
        raise GadgetPropError("hub feed endpoint must be an exact integer")
    decomposition = validated.decomposition
    if not 0 <= endpoint_slot < len(decomposition.terms):
        raise GadgetPropError("hub feed endpoint is outside the presentation")
    side_index = {"A": 0, "B": 1, "C": 2}[side]
    ring = decomposition.space.ring
    try:
        canonical_coefficient = ring.coerce(coefficient)
    except (TypeError, ValueError, AttributeError) as exc:
        raise GadgetPropError("hub feed coefficient is not in the body ring") from exc
    companions = tuple(
        decomposition.terms[endpoint_slot].factors[index]
        for index in range(3) if index != side_index
    )
    return GadgetHubFeed(
        feed_id, endpoint_slot, canonical_coefficient, companions
    )


def hub_feed(
    source: GadgetExpression,
    side: str,
    endpoint_slot: int,
    coefficient: Scalar,
    feed_id: str,
) -> GadgetHubFeed:
    """Bind one feed occurrence to its real ordered endpoint companions."""

    if not _is_expression(source):
        raise GadgetPropError("hub feed requires an exact typed source expression")
    validated = _validate_expression_tree_with_decomposition(source)
    return _hub_feed_from_validated(
        validated, side, endpoint_slot, coefficient, feed_id
    )


def hub_augmented_residual(
    source: GadgetExpression,
    side: str,
    feeds: Sequence[GadgetHubFeed],
) -> Tensor:
    """Return the exact formal-hub residual for canonical real feed uses."""

    if not _is_expression(source):
        raise GadgetPropError("hub residual requires an exact typed source expression")
    validated = _validate_expression_tree_with_decomposition(source)
    if type(side) is not str or side not in {"A", "B", "C"}:
        raise GadgetPropError("hub residual side must be exactly A, B, or C")
    raw_feeds = _bounded_nontext_items(
        feeds, MAX_PROP_HUB_FEEDS, "hub feed occurrences"
    )
    if len(raw_feeds) < 2 or any(type(feed) is not GadgetHubFeed
                                 for feed in raw_feeds):
        raise GadgetPropError("hub residual requires typed feed occurrences")
    canonical_feeds = tuple(
        _hub_feed_from_validated(
            validated, side,
            feed.endpoint_slot, feed.coefficient, feed.feed_id
        )
        for feed in raw_feeds
    )
    if any(
        not _hub_feed_storage_equal(raw, canonical)
        for raw, canonical in zip(raw_feeds, canonical_feeds)
    ):
        raise GadgetPropError("hub residual feed contexts are not canonical")
    side_index = {"A": 0, "B": 1, "C": 2}[side]
    _hub_residual_work(
        validated.analysis.space, side_index, len(canonical_feeds)
    )
    return _hub_augmented_residual(
        validated.analysis.space, side_index, canonical_feeds
    )


def hub_expand_rewrite(
    source: GadgetExpression,
    side: str,
    producer_slot: int,
    feeds: Sequence[GadgetHubFeed],
    label: str,
) -> GadgetRewrite:
    """Expand by a producer-bound hub with a full augmented zero residual."""

    if not _is_expression(source):
        raise GadgetPropError("hub expansion requires a typed source expression")
    validated = _validate_expression_tree_with_decomposition(source)
    if type(side) is not str or side not in {"A", "B", "C"}:
        raise GadgetPropError("hub expansion side must be exactly A, B, or C")
    if type(producer_slot) is not int:
        raise GadgetPropError("hub producer slot must be an exact integer")
    decomposition = validated.decomposition
    if not 0 <= producer_slot < len(decomposition.terms):
        raise GadgetPropError("hub producer slot is outside the presentation")
    raw_feeds = _bounded_nontext_items(
        feeds, MAX_PROP_HUB_FEEDS, "hub feed occurrences"
    )
    if len(raw_feeds) < 2 or any(type(feed) is not GadgetHubFeed
                                 for feed in raw_feeds):
        raise GadgetPropError("hub expansion requires typed feed occurrences")
    canonical_feeds = tuple(
        _hub_feed_from_validated(
            validated, side,
            feed.endpoint_slot, feed.coefficient, feed.feed_id
        )
        for feed in raw_feeds
    )
    if any(
        not _hub_feed_storage_equal(raw, canonical)
        for raw, canonical in zip(raw_feeds, canonical_feeds)
    ):
        raise GadgetPropError("hub feed contexts are not canonical for the source")
    side_index = {"A": 0, "B": 1, "C": 2}[side]
    _hub_residual_work(
        validated.analysis.space, side_index, len(canonical_feeds)
    )
    residual = _hub_augmented_residual(
        validated.analysis.space, side_index, canonical_feeds
    )
    target = GadgetHub(
        source, side, producer_slot,
        decomposition.terms[producer_slot].factors[side_index],
        canonical_feeds, residual, label,
    )
    return GadgetRewrite(
        source, target, "hub_expand", f"closed linear hub expansion: {label}",
        _HubRewriteGenerator("expand"),
    )


def hub_collapse_rewrite(source: GadgetHub) -> GadgetRewrite:
    """Collapse one outermost closed auxiliary linear hub."""

    if type(source) is not GadgetHub:
        raise GadgetPropError("hub collapse requires an exact hub source")
    return GadgetRewrite(
        source, source.body, "hub_collapse",
        f"closed linear hub collapse: {source.label}",
        _HubRewriteGenerator("collapse"),
    )


def hub_closure_profile(hub: GadgetHub) -> dict[str, object]:
    """Return deterministic, JSON-safe well-typedness and cost metadata."""

    if type(hub) is not GadgetHub:
        raise GadgetPropError("hub profile requires an exact hub node")
    validated = _validate_expression_tree_with_decomposition(hub)
    space = validated.analysis.space
    ring = space.ring
    side_index = {"A": 0, "B": 1, "C": 2}[hub.side]
    residual = _hub_augmented_residual(
        space, side_index, hub.feeds
    )
    projected = _hub_projected_residual(hub, space)
    return {
        "side": hub.side,
        "producer_slot": hub.producer_slot,
        "producer_factor": [str(value) for value in hub.producer_factor],
        "producer_factor_support": sum(
            not ring.is_zero(value) for value in hub.producer_factor
        ),
        "side_dimension": len(hub.producer_factor),
        "feed_count": len(hub.feeds),
        "feeds": [{
            "feed_id": feed.feed_id,
            "endpoint_slot": feed.endpoint_slot,
            "coefficient": str(feed.coefficient),
            "companion_factors": [
                [str(value) for value in factor]
                for factor in feed.companion_factors
            ],
        } for feed in hub.feeds],
        "augmented_dimensions": list(residual.space.dimensions),
        "augmented_residual_nonzero_coefficients": len(residual.entries),
        "projected_residual_nonzero_coefficients": len(projected.entries),
        "closed_coefficientwise": not residual.entries,
        "hub_multiplicative_cost": 0,
        "hub_linear_cost": hub.hub_linear_cost,
    }


def reversible_syzygy_rewrite(
    source: GadgetExpression,
    target: GadgetExpression,
    move_id: str,
) -> GadgetRewrite:
    if not isinstance(move_id, str) or not move_id.strip():
        raise GadgetPropError("syzygy rewrite move ID must be nonempty")
    if not _is_expression(source) or not _is_expression(target):
        raise GadgetPropError("syzygy rewrite endpoints must be typed expressions")
    source_validated = _validate_expression_tree_with_decomposition(source)
    target_validated = _validate_expression_tree_with_decomposition(target)
    try:
        witness = ReversibleSyzygyWitness(
            source_validated.decomposition,
            target_validated.decomposition,
            move_id,
        )
    except ValueError as exc:
        raise GadgetPropError(str(exc)) from exc
    return GadgetRewrite(source, target, "reversible_syzygy", move_id, witness)


__all__ = [
    "GadgetAtom", "GadgetEvaluationCertificate", "GadgetExpression",
    "GadgetHub", "GadgetHubFeed", "GadgetKronecker", "GadgetParallel",
    "GadgetPropError", "GadgetRewrite",
    "IMPLEMENTED_REWRITE_KINDS", "MAX_PROP_AST_DEPTH", "MAX_PROP_AST_NODES",
    "MAX_PROP_EVALUATION_WORK", "MAX_PROP_HUB_FEEDS",
    "MAX_PROP_HUB_LABEL_LENGTH", "MAX_PROP_PARALLEL_OPERANDS",
    "MAX_PROP_VALIDATION_WORK",
    "PROP_SOUNDNESS_THEOREM_TAG", "PROP_SOUNDNESS_THEOREM_V1_TAG",
    "PROP_SOUNDNESS_THEOREM_V2_TAG",
    "distribution_inverse_rewrite",
    "evaluate_gadget_expression", "evaluation_certificate", "expression_format",
    "expression_resource_profile", "expression_space", "gauge_rewrite",
    "hub_augmented_residual", "hub_closure_profile", "hub_collapse_rewrite",
    "hub_expand_rewrite", "hub_feed",
    "kronecker_left_collect_rewrite",
    "kronecker_left_distribution_rewrite",
    "kronecker_right_collect_rewrite",
    "kronecker_right_distribution_rewrite", "linear_cost", "multiplication_cost",
    "parallel_associativity_rewrite",
    "parallel_permutation_rewrite", "reversible_syzygy_rewrite",
]
