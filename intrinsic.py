"""Exact intrinsic data for typed matrix-multiplication decompositions.

This module contains the Layer-3 data which descends through the Phase-1
equivalence action.  It deliberately does not inspect coordinate support.
Support-derived quantities live in :mod:`chart_statistics` and are marked
``chart_only`` there.

The three factor matroids share one ground-set order: the ordered Brent slots.
Likewise, oriented circuit data is compared only after a *simultaneous* ground
relabeling and correlated term reorientation

    epsilon_A(i) epsilon_B(i) epsilon_C(i) = +1.

There is no operation here which independently normalizes the three oriented
matroids.  That restriction is essential: independent element reorientations
need not be induced by rank-one term gauge.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import permutations
import json
from math import factorial
from typing import Iterable, Mapping, Sequence

from exact_linalg import (
    BaseRing,
    Q,
    Scalar,
    determinant,
    matrix_multiply,
    rank,
    rational_nullspace,
    transpose,
)
from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm, vector_to_matrix


MAX_EXACT_GROUND_SIZE = 12
MAX_AUTOMORPHISM_GROUND_SIZE = 8
MAX_ORIENTED_ISOMORPHISM_GROUND_SIZE = 8
SUPPORTED_ORIENTED_FIELD = Q.label
MAX_CHARACTERISTIC_POLYNOMIAL_SIZE = 7
# Quiver extraction constructs three arrow matrices, three path matrices,
# three cyclic products, and a dense stabilizer coefficient matrix per term.
# These hard library ceilings are checked before any of those allocations or
# matrix products.  The per-term work model is documented by
# ``quiver_resource_estimate`` below.
MAX_QUIVER_VERTEX_DIMENSION = 7
MAX_QUIVER_ARROW_CELLS = 147
MAX_QUIVER_CYCLE_CELLS = 147
MAX_QUIVER_STABILIZER_CELLS = 21_609
MAX_QUIVER_PER_TERM_WORK = 872_886
MAX_QUIVER_TOTAL_WORK = 6_983_088


class IntrinsicError(ValueError):
    """Intrinsic data is ill-typed, unsupported, or exceeds a finite bound."""


def _require_ground_size(size: int, bound: int, operation: str) -> None:
    if not isinstance(size, int) or isinstance(size, bool) or size < 0:
        raise IntrinsicError("ground-set size must be a nonnegative integer")
    if size > bound:
        raise IntrinsicError(
            f"{operation} is bounded to ground size {bound}; received {size}"
        )


def validate_ground_labels(
    labels: Sequence[str] | None,
    expected_size: int,
) -> tuple[str, ...]:
    """Return one strict shared ground order with unique nonempty labels."""

    if (not isinstance(expected_size, int) or isinstance(expected_size, bool)
            or expected_size < 0):
        raise IntrinsicError("ground-label size must be a nonnegative integer")
    if labels is None:
        return tuple(f"M{index + 1}" for index in range(expected_size))
    if isinstance(labels, (str, bytes)):
        raise IntrinsicError("ground labels must be a sequence of labels, not text")
    try:
        normalized = tuple(labels)
    except TypeError as exc:
        raise IntrinsicError("ground labels must be a sequence") from exc
    if len(normalized) != expected_size:
        raise IntrinsicError("ground labels do not match the Brent slots")
    if any(not isinstance(label, str) or not label.strip() for label in normalized):
        raise IntrinsicError("ground labels must be nonempty strings")
    if len(normalized) != len(set(normalized)):
        raise IntrinsicError("ground labels must be unique")
    return normalized


def _true_permutation(value: Sequence[int], size: int, label: str) -> tuple[int, ...]:
    try:
        normalized = tuple(value)
    except TypeError as exc:
        raise IntrinsicError(f"{label} must be a sequence") from exc
    if (len(normalized) != size
            or any(not isinstance(index, int) or isinstance(index, bool)
                   for index in normalized)
            or tuple(sorted(normalized)) != tuple(range(size))):
        raise IntrinsicError(f"{label} is not a permutation")
    return normalized


def quiver_resource_preflight(
    matrix_format: MatrixFormat,
    slot_count: int,
) -> dict[str, int]:
    """Validate and report the finite quiver workload before matrix work.

    The work units conservatively count stored arrow/path/cycle cells, dense
    stabilizer cells, scalar multiply-accumulates in the six matrix products,
    division-free characteristic-polynomial terms, and stabilizer coefficient
    writes.  The estimate is monotone in ``m,n,p`` and is enforced both per
    term and across all requested terms.
    """

    if not isinstance(matrix_format, MatrixFormat):
        raise IntrinsicError("quiver resource preflight requires a MatrixFormat")
    if (not isinstance(slot_count, int) or isinstance(slot_count, bool)
            or slot_count < 0):
        raise IntrinsicError("quiver slot count must be a nonnegative integer")
    m, n, p = matrix_format.m, matrix_format.n, matrix_format.p
    if any(dimension > MAX_QUIVER_VERTEX_DIMENSION for dimension in (m, n, p)):
        raise IntrinsicError(
            "quiver vertex/cycle dimension exceeds the hard library ceiling "
            f"{MAX_QUIVER_VERTEX_DIMENSION}"
        )
    arrow_cells = m * n + n * p + m * p
    cycle_cells = m * m + n * n + p * p
    stabilizer_cells = arrow_cells * cycle_cells
    if arrow_cells > MAX_QUIVER_ARROW_CELLS:
        raise IntrinsicError("quiver arrow allocation exceeds the hard library ceiling")
    if cycle_cells > MAX_QUIVER_CYCLE_CELLS:
        raise IntrinsicError("quiver cycle allocation exceeds the hard library ceiling")
    if stabilizer_cells > MAX_QUIVER_STABILIZER_CELLS:
        raise IntrinsicError("quiver stabilizer allocation exceeds the hard library ceiling")
    path_cells = arrow_cells
    product_work = (
        3 * m * n * p + m * m * p + m * n * n + n * p * p
    )
    characteristic_work = sum(
        factorial(dimension) * dimension * (dimension + 1)
        for dimension in (m, n, p)
    )
    stabilizer_writes = (
        n * m * (n + m) + p * n * (p + n) + m * p * (m + p)
    )
    per_term_work = (
        arrow_cells + path_cells + cycle_cells + stabilizer_cells
        + product_work + characteristic_work + stabilizer_writes
    )
    if per_term_work > MAX_QUIVER_PER_TERM_WORK:
        raise IntrinsicError("quiver per-term workload exceeds the hard library ceiling")
    total_work = per_term_work * slot_count
    if total_work > MAX_QUIVER_TOTAL_WORK:
        raise IntrinsicError("quiver total workload exceeds the hard library ceiling")
    return {
        "vertex_dimension_ceiling": MAX_QUIVER_VERTEX_DIMENSION,
        "arrow_cells_per_term": arrow_cells,
        "cycle_cells_per_term": cycle_cells,
        "stabilizer_cells_per_term": stabilizer_cells,
        "work_units_per_term": per_term_work,
        "slot_count": slot_count,
        "total_work_units": total_work,
        "per_term_work_ceiling": MAX_QUIVER_PER_TERM_WORK,
        "total_work_ceiling": MAX_QUIVER_TOTAL_WORK,
    }


def _mask_elements(mask: int, size: int) -> tuple[int, ...]:
    return tuple(index for index in range(size) if mask & (1 << index))


def _mask_from_elements(elements: Iterable[int]) -> int:
    mask = 0
    for element in elements:
        mask |= 1 << element
    return mask


def _mapped_mask(mask: int, image_of_old: Sequence[int]) -> int:
    output = 0
    for old, new in enumerate(image_of_old):
        if mask & (1 << old):
            output |= 1 << new
    return output


def _scalar_data(value: Scalar) -> object:
    fraction = Fraction(value)
    if fraction.denominator == 1:
        return fraction.numerator
    return {"numerator": fraction.numerator, "denominator": fraction.denominator}


@dataclass(frozen=True)
class FactorMatroid:
    """A complete labeled rank table and its derived bases and circuits."""

    color: str
    ring_label: str
    ground_labels: tuple[str, ...]
    rank_function: tuple[int, ...]
    bases: tuple[int, ...]
    circuits: tuple[int, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.color, str) or not self.color.strip():
            raise IntrinsicError("factor-matroid color must be nonempty")
        if not isinstance(self.ring_label, str) or not self.ring_label.strip():
            raise IntrinsicError("factor-matroid ring label must be nonempty")
        if isinstance(self.ground_labels, (str, bytes)):
            raise IntrinsicError("factor-matroid ground labels must be a label sequence")
        try:
            raw_labels = tuple(self.ground_labels)
        except TypeError as exc:
            raise IntrinsicError("factor-matroid ground labels must be a sequence") from exc
        labels = validate_ground_labels(raw_labels, len(raw_labels))
        _require_ground_size(len(labels), MAX_EXACT_GROUND_SIZE, "rank-table storage")
        ranks = tuple(self.rank_function)
        if len(ranks) != 1 << len(labels):
            raise IntrinsicError("factor-matroid rank table has the wrong length")
        if any(not isinstance(value, int) or isinstance(value, bool) or value < 0
               for value in ranks):
            raise IntrinsicError("factor-matroid ranks must be nonnegative integers")
        if ranks[0] != 0:
            raise IntrinsicError("the empty-set rank must be zero")
        limit = 1 << len(labels)
        for mask, value in enumerate(ranks):
            if value > mask.bit_count():
                raise IntrinsicError("factor-matroid rank exceeds subset cardinality")
            for element in range(len(labels)):
                if mask & (1 << element):
                    continue
                enlarged = mask | (1 << element)
                if not value <= ranks[enlarged] <= value + 1:
                    raise IntrinsicError("factor-matroid rank table violates monotonicity")
            absent = [element for element in range(len(labels))
                      if not mask & (1 << element)]
            for left_index, left in enumerate(absent):
                for right in absent[left_index + 1:]:
                    if (ranks[mask | (1 << left)] + ranks[mask | (1 << right)]
                            < value + ranks[mask | (1 << left) | (1 << right)]):
                        raise IntrinsicError("factor-matroid rank table violates submodularity")
        bases = tuple(self.bases)
        circuits = tuple(self.circuits)
        if (tuple(sorted(set(bases))) != bases
                or tuple(sorted(set(circuits))) != circuits
                or any(not isinstance(mask, int) or isinstance(mask, bool)
                       or not 0 <= mask < limit for mask in bases + circuits)):
            raise IntrinsicError("basis/circuit masks must be sorted unique ground subsets")
        total_rank = ranks[-1]
        expected_bases = tuple(
            mask for mask, value in enumerate(ranks)
            if mask.bit_count() == total_rank and value == total_rank
        )
        expected_circuits = tuple(
            mask for mask, value in enumerate(ranks)
            if mask and value < mask.bit_count()
            and all(ranks[mask ^ (1 << element)] == mask.bit_count() - 1
                    for element in _mask_elements(mask, len(labels)))
        )
        if bases != expected_bases or circuits != expected_circuits:
            raise IntrinsicError("basis/circuit lists disagree with the complete rank table")
        object.__setattr__(self, "ground_labels", labels)
        object.__setattr__(self, "rank_function", ranks)
        object.__setattr__(self, "bases", bases)
        object.__setattr__(self, "circuits", circuits)

    @property
    def ground_size(self) -> int:
        return len(self.ground_labels)

    @property
    def total_rank(self) -> int:
        return self.rank_function[-1]

    def rank_of_mask(self, mask: int) -> int:
        if (not isinstance(mask, int) or isinstance(mask, bool)
                or not 0 <= mask < len(self.rank_function)):
            raise IntrinsicError("rank query is not a ground-set mask")
        return self.rank_function[mask]

    def subsets_from_masks(self, masks: Sequence[int]) -> tuple[tuple[str, ...], ...]:
        return tuple(
            tuple(self.ground_labels[index]
                  for index in _mask_elements(mask, self.ground_size))
            for mask in masks
        )

    @property
    def basis_labels(self) -> tuple[tuple[str, ...], ...]:
        return self.subsets_from_masks(self.bases)

    @property
    def circuit_labels(self) -> tuple[tuple[str, ...], ...]:
        return self.subsets_from_masks(self.circuits)

    def reordered(self, order: Sequence[int]) -> "FactorMatroid":
        """Place old element ``order[new]`` in each new ground position."""

        normalized = _true_permutation(
            order, self.ground_size, "matroid ground reorder"
        )
        ranks = []
        for new_mask in range(1 << self.ground_size):
            old_mask = _mask_from_elements(
                normalized[new] for new in _mask_elements(new_mask, self.ground_size)
            )
            ranks.append(self.rank_function[old_mask])
        old_to_new = [0] * self.ground_size
        for new, old in enumerate(normalized):
            old_to_new[old] = new
        return FactorMatroid(
            self.color,
            self.ring_label,
            tuple(self.ground_labels[old] for old in normalized),
            tuple(ranks),
            tuple(sorted(_mapped_mask(mask, old_to_new) for mask in self.bases)),
            tuple(sorted(_mapped_mask(mask, old_to_new) for mask in self.circuits)),
        )

    def to_data(self, *, include_ground_labels: bool = True) -> dict[str, object]:
        data: dict[str, object] = {
            "color": self.color,
            "coefficient_ring": self.ring_label,
            "total_rank": self.total_rank,
            "rank_function_by_subset_mask": list(self.rank_function),
            "basis_masks": list(self.bases),
            "circuit_masks": list(self.circuits),
            "basis_labels": [list(value) for value in self.basis_labels],
            "circuit_labels": [list(value) for value in self.circuit_labels],
        }
        if include_ground_labels:
            data["ground_labels"] = list(self.ground_labels)
        return data

    @classmethod
    def from_data(
        cls,
        value: object,
        *,
        shared_ground_labels: Sequence[str] | None = None,
    ) -> "FactorMatroid":
        if not isinstance(value, dict):
            raise IntrinsicError("factor-matroid data must be an object")
        base_keys = {
            "color", "coefficient_ring", "total_rank",
            "rank_function_by_subset_mask", "basis_masks", "circuit_masks",
            "basis_labels", "circuit_labels",
        }
        expected_keys = base_keys | ({"ground_labels"} if shared_ground_labels is None else set())
        if set(value) != expected_keys:
            raise IntrinsicError("factor-matroid data has missing or extra fields")
        raw_labels = (value["ground_labels"] if shared_ground_labels is None
                      else shared_ground_labels)
        if not isinstance(raw_labels, (tuple, list)):
            raise IntrinsicError("factor-matroid ground labels must be a sequence")
        for key in ("rank_function_by_subset_mask", "basis_masks", "circuit_masks"):
            if not isinstance(value[key], list):
                raise IntrinsicError(f"factor-matroid {key} must be a list")
        factor = cls(
            value["color"],  # type: ignore[arg-type]
            value["coefficient_ring"],  # type: ignore[arg-type]
            tuple(raw_labels),
            tuple(value["rank_function_by_subset_mask"]),  # type: ignore[arg-type]
            tuple(value["basis_masks"]),  # type: ignore[arg-type]
            tuple(value["circuit_masks"]),  # type: ignore[arg-type]
        )
        if value["total_rank"] != factor.total_rank:
            raise IntrinsicError("serialized total rank disagrees with the rank table")
        if value["basis_labels"] != [list(item) for item in factor.basis_labels]:
            raise IntrinsicError("serialized basis labels disagree with basis masks")
        if value["circuit_labels"] != [list(item) for item in factor.circuit_labels]:
            raise IntrinsicError("serialized circuit labels disagree with circuit masks")
        return factor


def factor_matroid_from_vectors(
    vectors: Sequence[Sequence[Scalar]],
    ring: BaseRing,
    *,
    color: str,
    ground_labels: Sequence[str] | None = None,
) -> FactorMatroid:
    """Enumerate the exact rank function, bases, and circuits of a vector family."""

    rows = tuple(tuple(ring.coerce(value) for value in vector) for vector in vectors)
    size = len(rows)
    _require_ground_size(size, MAX_EXACT_GROUND_SIZE, "exact matroid extraction")
    if rows and any(len(vector) != len(rows[0]) for vector in rows):
        raise IntrinsicError("factor vectors have inconsistent dimensions")
    labels = validate_ground_labels(ground_labels, size)
    ranks = tuple(
        rank([rows[index] for index in _mask_elements(mask, size)], ring)
        for mask in range(1 << size)
    )
    total_rank = ranks[-1]
    bases = tuple(
        mask for mask, value in enumerate(ranks)
        if mask.bit_count() == total_rank and value == total_rank
    )
    circuits = []
    for mask, value in enumerate(ranks):
        cardinality = mask.bit_count()
        if not mask or value == cardinality:
            continue
        if all(ranks[mask ^ (1 << element)] == cardinality - 1
               for element in _mask_elements(mask, size)):
            circuits.append(mask)
    return FactorMatroid(
        color, ring.label, labels, ranks, bases, tuple(circuits)
    )


@dataclass(frozen=True)
class ColoredMatroidTriple:
    """Three factor matroids on one simultaneous labeled ground set."""

    ground_labels: tuple[str, ...]
    factors: tuple[FactorMatroid, FactorMatroid, FactorMatroid]

    def __post_init__(self) -> None:
        if isinstance(self.ground_labels, (str, bytes)):
            raise IntrinsicError("colored matroid ground labels must be a label sequence")
        try:
            raw_labels = tuple(self.ground_labels)
            factors = tuple(self.factors)
        except TypeError as exc:
            raise IntrinsicError("colored matroid fields must be sequences") from exc
        labels = validate_ground_labels(raw_labels, len(raw_labels))
        if len(factors) != 3 or any(not isinstance(item, FactorMatroid)
                                    for item in factors):
            raise IntrinsicError("a colored matroid triple requires exactly three factors")
        if any(item.ground_labels != labels for item in factors):
            raise IntrinsicError("the colored matroids must share one ground ordering")
        if len({item.color for item in factors}) != 3:
            raise IntrinsicError("the colored matroid factors need distinct colors")
        object.__setattr__(self, "ground_labels", labels)
        object.__setattr__(self, "factors", factors)

    @property
    def ground_size(self) -> int:
        return len(self.ground_labels)

    def reordered(self, order: Sequence[int]) -> "ColoredMatroidTriple":
        normalized = tuple(order)
        reordered = tuple(factor.reordered(normalized) for factor in self.factors)
        return ColoredMatroidTriple(
            tuple(self.ground_labels[old] for old in normalized),
            reordered,  # type: ignore[arg-type]
        )

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "simultaneous_colored_factor_matroid_triple",
            "simultaneous_ground_order": True,
            "independent_factor_normalization": False,
            "quotient": {
                "simultaneous_ground_relabeling": True,
                "legal_factor_permutations": "supplied by the typed matrix format",
                "independent_factor_relabeling": False,
            },
            "ground_labels": list(self.ground_labels),
            "factors": [factor.to_data(include_ground_labels=False)
                        for factor in self.factors],
        }

    def dumps(self, *, indent: int | None = 2) -> str:
        return json.dumps(self.to_data(), indent=indent, sort_keys=True,
                          separators=(",", ":") if indent is None else None)

    @classmethod
    def from_data(cls, value: object) -> "ColoredMatroidTriple":
        expected_keys = {
            "kind", "simultaneous_ground_order", "independent_factor_normalization",
            "quotient", "ground_labels", "factors",
        }
        if not isinstance(value, dict) or set(value) != expected_keys:
            raise IntrinsicError("colored matroid triple has missing or extra fields")
        if value["kind"] != "simultaneous_colored_factor_matroid_triple":
            raise IntrinsicError("colored matroid triple has the wrong kind")
        if value["simultaneous_ground_order"] is not True:
            raise IntrinsicError("colored matroid triple must use simultaneous ground order")
        if value["independent_factor_normalization"] is not False:
            raise IntrinsicError("independent factor normalization is forbidden")
        if value["quotient"] != {
            "simultaneous_ground_relabeling": True,
            "legal_factor_permutations": "supplied by the typed matrix format",
            "independent_factor_relabeling": False,
        }:
            raise IntrinsicError("colored matroid quotient contract is invalid")
        raw_labels = value["ground_labels"]
        raw_factors = value["factors"]
        if (not isinstance(raw_labels, list) or not isinstance(raw_factors, list)
                or len(raw_factors) != 3):
            raise IntrinsicError("colored matroid triple has invalid ground/factor arrays")
        labels = tuple(raw_labels)
        factors = tuple(FactorMatroid.from_data(
            factor, shared_ground_labels=labels
        ) for factor in raw_factors)
        return cls(labels, factors)  # type: ignore[arg-type]

    @classmethod
    def loads(cls, source: str | bytes) -> "ColoredMatroidTriple":
        try:
            raw = source.decode("utf-8") if isinstance(source, bytes) else source
        except UnicodeDecodeError as exc:
            raise IntrinsicError("invalid UTF-8 colored matroid JSON") from exc
        if not isinstance(raw, str):
            raise IntrinsicError("colored matroid serialization must be text or bytes")

        def reject_constant(value: str) -> object:
            raise IntrinsicError(f"non-finite JSON constant {value} is forbidden")

        def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
            output: dict[str, object] = {}
            for key, value in pairs:
                if key in output:
                    raise IntrinsicError(f"duplicate JSON key {key!r}")
                output[key] = value
            return output

        try:
            value = json.loads(raw, parse_constant=reject_constant,
                               object_pairs_hook=unique_object)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise IntrinsicError("invalid colored matroid JSON") from exc
        return cls.from_data(value)


def factor_matroid_triple(
    decomposition: Decomposition,
    *,
    ground_labels: Sequence[str] | None = None,
) -> ColoredMatroidTriple:
    if not isinstance(decomposition, Decomposition):
        raise IntrinsicError("factor matroids require a typed decomposition")
    if decomposition.space.arity != 3:
        raise IntrinsicError("the colored factor-matroid API requires three factors")
    labels = validate_ground_labels(ground_labels, decomposition.slot_count)
    factors = tuple(
        factor_matroid_from_vectors(
            [term.factors[factor] for term in decomposition.terms],
            decomposition.space.ring,
            color=decomposition.space.factors[factor].name,
            ground_labels=labels,
        )
        for factor in range(3)
    )
    return ColoredMatroidTriple(labels, factors)  # type: ignore[arg-type]


def factor_subset_rank(
    decomposition: Decomposition,
    factor_index: int,
    ground_elements: Sequence[int],
) -> int:
    """Answer one exact factor-rank query without enumerating ``2^r`` subsets."""

    if not isinstance(decomposition, Decomposition):
        raise IntrinsicError("factor rank query requires a typed decomposition")
    if (not isinstance(factor_index, int) or isinstance(factor_index, bool)
            or not 0 <= factor_index < decomposition.space.arity):
        raise IntrinsicError("factor rank query has an invalid factor index")
    elements = tuple(ground_elements)
    if (any(not isinstance(element, int) or isinstance(element, bool)
            or not 0 <= element < decomposition.slot_count for element in elements)
            or len(elements) != len(set(elements))):
        raise IntrinsicError("factor rank query needs distinct valid ground elements")
    return rank(
        [decomposition.terms[element].factors[factor_index] for element in elements],
        decomposition.space.ring,
    )


def small_ground_automorphisms(
    triple: ColoredMatroidTriple,
    *,
    max_ground_size: int = MAX_AUTOMORPHISM_GROUND_SIZE,
) -> tuple[tuple[int, ...], ...]:
    """Enumerate simultaneous color-preserving automorphisms.

    Each returned tuple is ``image_of_old``.  This deliberately preserves the
    three colors; legal factor symmetries are a separate quotient operation.
    """

    if not isinstance(triple, ColoredMatroidTriple):
        raise IntrinsicError("automorphism enumeration requires a colored triple")
    if (not isinstance(max_ground_size, int) or isinstance(max_ground_size, bool)
            or max_ground_size < 0):
        raise IntrinsicError("automorphism max_ground_size must be a nonnegative integer")
    if max_ground_size > MAX_AUTOMORPHISM_GROUND_SIZE:
        raise IntrinsicError(
            "automorphism max_ground_size exceeds the hard library ceiling "
            f"{MAX_AUTOMORPHISM_GROUND_SIZE}"
        )
    _require_ground_size(triple.ground_size, max_ground_size,
                         "simultaneous automorphism enumeration")
    output = []
    for image_of_old in permutations(range(triple.ground_size)):
        valid = True
        for factor in triple.factors:
            for mask, subset_rank in enumerate(factor.rank_function):
                if factor.rank_function[_mapped_mask(mask, image_of_old)] != subset_rank:
                    valid = False
                    break
            if not valid:
                break
        if valid:
            output.append(tuple(image_of_old))
    return tuple(output)


@dataclass(frozen=True)
class MatroidEquivalenceWitness:
    """Simultaneous ground and legal factor orders relating two triples."""

    factor_order: tuple[int, int, int]
    simultaneous_order: tuple[int, ...]

    def __post_init__(self) -> None:
        factor_order = _true_permutation(
            self.factor_order, 3, "matroid witness factor order"
        )
        try:
            ground_size = len(self.simultaneous_order)
        except TypeError as exc:
            raise IntrinsicError("matroid witness ground order must be a sequence") from exc
        simultaneous_order = _true_permutation(
            self.simultaneous_order, ground_size, "matroid witness ground order"
        )
        object.__setattr__(self, "factor_order", factor_order)
        object.__setattr__(self, "simultaneous_order", simultaneous_order)


def colored_matroid_equivalence_witness(
    source: ColoredMatroidTriple,
    target: ColoredMatroidTriple,
    *,
    matrix_format: MatrixFormat | None = None,
    simultaneous_order: Sequence[int] | None = None,
    factor_orders: Sequence[Sequence[int]] | None = None,
) -> MatroidEquivalenceWitness | None:
    """Find a bounded simultaneous colored-triple isomorphism witness."""

    if (not isinstance(source, ColoredMatroidTriple)
            or not isinstance(target, ColoredMatroidTriple)):
        raise IntrinsicError("colored matroid equivalence requires two triples")
    if source.ground_size != target.ground_size:
        return None
    size = source.ground_size
    if simultaneous_order is None:
        _require_ground_size(size, MAX_AUTOMORPHISM_GROUND_SIZE,
                             "colored matroid isomorphism search")
        orders = tuple(permutations(range(size)))
    else:
        normalized = _true_permutation(
            simultaneous_order, size, "colored matroid simultaneous order"
        )
        orders = (normalized,)
    legal = set(legal_factor_orders(matrix_format))
    raw_factor_orders = (tuple(legal_factor_orders(matrix_format))
                         if factor_orders is None
                         else tuple(tuple(order) for order in factor_orders))
    for raw_factor_order in raw_factor_orders:
        factor_order = _true_permutation(
            raw_factor_order, 3, "matroid factor order"
        )
        if factor_order not in legal:
            raise IntrinsicError("requested matroid factor order is not legal for the format")
        for order in orders:
            if all(
                source.factors[source_factor].reordered(order).rank_function
                == target.factors[target_factor].rank_function
                for target_factor, source_factor in enumerate(factor_order)
            ):
                return MatroidEquivalenceWitness(
                    factor_order, order  # type: ignore[arg-type]
                )
    return None


def generalized_theta_vectors(
    matching_pairs: Sequence[Sequence[int]],
    *,
    ground_size: int = 7,
) -> tuple[tuple[int, ...], ...]:
    """Signed-incidence representation of ``K_{2,3}`` plus the direct edge.

    Ground element zero is the direct edge.  Each supplied pair is one of the
    three length-two paths.  The representation has five vertex coordinates.
    """

    pairs = tuple(tuple(pair) for pair in matching_pairs)
    if len(pairs) != 3 or any(len(pair) != 2 for pair in pairs):
        raise IntrinsicError("a generalized-theta fixture requires three edge pairs")
    used = [element for pair in pairs for element in pair]
    if (sorted(used) != list(range(1, ground_size)) or ground_size != 7):
        raise IntrinsicError("the generalized-theta fixture uses ground 0..6")
    edges: list[tuple[int, int] | None] = [None] * ground_size
    edges[0] = (0, 1)
    for middle, pair in enumerate(pairs, start=2):
        edges[pair[0]] = (0, middle)
        edges[pair[1]] = (middle, 1)
    vectors = []
    for edge in edges:
        if edge is None:
            raise IntrinsicError("generalized-theta edge assignment is incomplete")
        vector = [0] * 5
        vector[edge[0]] = 1
        vector[edge[1]] = -1
        vectors.append(tuple(vector))
    return tuple(vectors)


def generalized_theta_matroid(
    matching_pairs: Sequence[Sequence[int]],
    *,
    color: str,
    ground_labels: Sequence[str] = tuple(f"M{i}" for i in range(1, 8)),
) -> FactorMatroid:
    return factor_matroid_from_vectors(
        generalized_theta_vectors(matching_pairs), Q,
        color=color, ground_labels=ground_labels,
    )


STRASSEN_MATCHINGS: tuple[tuple[tuple[int, int], ...], ...] = (
    ((1, 5), (2, 3), (4, 6)),
    ((1, 4), (2, 5), (3, 6)),
    ((1, 3), (2, 4), (5, 6)),
)


@dataclass(frozen=True)
class LabeledColoredK33Fixture:
    scope: str
    distinguished_label: str
    colors: tuple[str, str, str]
    colored_edges: tuple[tuple[tuple[str, str], ...], ...]
    bipartition: tuple[tuple[str, ...], tuple[str, ...]]
    hamiltonian_rim: tuple[str, ...]
    unlabeled_reconstruction: str = "OPEN"

    def __post_init__(self) -> None:
        if not isinstance(self.scope, str) or not self.scope.strip():
            raise IntrinsicError("labeled K3,3 fixture scope must be nonempty")
        if (not isinstance(self.distinguished_label, str)
                or not self.distinguished_label.strip()):
            raise IntrinsicError("labeled K3,3 distinguished label must be nonempty")
        colors = validate_ground_labels(self.colors, 3)
        try:
            colored_edges = tuple(tuple(tuple(edge) for edge in edges)
                                  for edges in self.colored_edges)
            bipartition = tuple(tuple(part) for part in self.bipartition)
            rim = tuple(self.hamiltonian_rim)
        except TypeError as exc:
            raise IntrinsicError("labeled K3,3 certificate fields must be sequences") from exc
        if (len(colored_edges) != 3 or any(len(edges) != 3 for edges in colored_edges)
                or any(len(edge) != 2 for edges in colored_edges for edge in edges)):
            raise IntrinsicError("labeled K3,3 colored edges are malformed")
        vertex_labels = tuple(label for part in bipartition for label in part)
        validate_ground_labels(vertex_labels, 6)
        if len(bipartition) != 2 or any(len(part) != 3 for part in bipartition):
            raise IntrinsicError("labeled K3,3 bipartition must have two three-sets")
        left, right = map(set, bipartition)
        expected_edges = {frozenset((a, b)) for a in left for b in right}
        actual_edges = []
        for edges in colored_edges:
            for edge in edges:
                if (not all(isinstance(label, str) and label.strip() for label in edge)
                        or not ((edge[0] in left and edge[1] in right)
                                or (edge[1] in left and edge[0] in right))):
                    raise IntrinsicError("labeled K3,3 edge leaves its bipartition")
                actual_edges.append(frozenset(edge))
        if len(set(actual_edges)) != 9 or set(actual_edges) != expected_edges:
            raise IntrinsicError("labeled K3,3 colored edges do not partition K3,3")
        if (len(rim) != 7 or rim[0] != rim[-1]
                or set(rim[:-1]) != set(vertex_labels)):
            raise IntrinsicError("labeled K3,3 Hamiltonian rim is malformed")
        if any(frozenset(edge) not in expected_edges for edge in zip(rim, rim[1:])):
            raise IntrinsicError("labeled K3,3 rim uses a non-edge")
        if self.unlabeled_reconstruction != "OPEN":
            raise IntrinsicError("unlabeled K3,3 reconstruction must remain OPEN")
        object.__setattr__(self, "colors", colors)
        object.__setattr__(self, "colored_edges", colored_edges)
        object.__setattr__(self, "bipartition", bipartition)
        object.__setattr__(self, "hamiltonian_rim", rim)

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "colored_K_3_3",
            "scope": self.scope,
            "distinguished_label": self.distinguished_label,
            "colors": list(self.colors),
            "colored_edges": [[list(edge) for edge in edges]
                              for edges in self.colored_edges],
            "bipartition": [list(part) for part in self.bipartition],
            "hamiltonian_rim": list(self.hamiltonian_rim),
            "unlabeled_reconstruction": self.unlabeled_reconstruction,
            "is_complete_intrinsic_classifier": False,
        }


def labeled_strassen_k33(
    triple: ColoredMatroidTriple | None = None,
) -> LabeledColoredK33Fixture:
    """Return the explicitly labeled Strassen fixture, never an unlabeled claim."""

    labels = tuple(f"M{index}" for index in range(1, 8))
    colors = ("A", "B", "C")
    if triple is not None:
        if triple.ground_labels != labels:
            raise IntrinsicError("the labeled K3,3 fixture requires labels M1,...,M7")
        for index, expected_pairs in enumerate(STRASSEN_MATCHINGS):
            expected = {
                _mask_from_elements((0,) + pair) for pair in expected_pairs
            }
            actual = {mask for mask in triple.factors[index].circuits
                      if mask.bit_count() == 3 and mask & 1}
            if actual != expected:
                raise IntrinsicError(
                    f"factor {index} does not carry the labeled Strassen matchings"
                )
        colors = tuple(item.color for item in triple.factors)  # type: ignore[assignment]
    colored_edges = tuple(
        tuple(tuple(labels[index] for index in pair) for pair in matching)
        for matching in STRASSEN_MATCHINGS
    )
    return LabeledColoredK33Fixture(
        scope="labeled_strassen_fixture_only",
        distinguished_label="M1",
        colors=colors,
        colored_edges=colored_edges,
        bipartition=(("M2", "M3", "M7"), ("M4", "M5", "M6")),
        hamiltonian_rim=("M2", "M4", "M7", "M5", "M3", "M6", "M2"),
    )


@dataclass(frozen=True)
class SignedCircuit:
    support: tuple[int, ...]
    signs: tuple[int, ...]

    def __post_init__(self) -> None:
        try:
            support = tuple(self.support)
            signs = tuple(self.signs)
        except TypeError as exc:
            raise IntrinsicError("signed-circuit fields must be sequences") from exc
        if (not support
                or any(not isinstance(element, int) or isinstance(element, bool)
                       or element < 0 for element in support)
                or tuple(sorted(set(support))) != support
                or len(signs) != len(support)
                or any(not isinstance(sign, int) or isinstance(sign, bool)
                       or sign not in (-1, 1) for sign in signs)):
            raise IntrinsicError("a signed circuit needs sorted support and +/-1 signs")
        # A dependence vector is itself defined only up to a common nonzero
        # scalar.  Fixing its first sign is not an element reorientation.
        if signs[0] != 1:
            raise IntrinsicError("signed-circuit representative must start positive")
        object.__setattr__(self, "support", support)
        object.__setattr__(self, "signs", signs)

    @property
    def mask(self) -> int:
        return _mask_from_elements(self.support)

    def sign_at(self, element: int) -> int:
        try:
            return self.signs[self.support.index(element)]
        except ValueError as exc:
            raise IntrinsicError("element is outside the signed circuit") from exc

    def to_data(self, ground_labels: Sequence[str]) -> dict[str, object]:
        return {
            "support": [ground_labels[index] for index in self.support],
            "signs": list(self.signs),
        }


@dataclass(frozen=True)
class OrientedFactorData:
    color: str
    circuits: tuple[SignedCircuit, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.color, str) or not self.color.strip():
            raise IntrinsicError("oriented factor color must be a nonempty string")
        try:
            circuits = tuple(self.circuits)
        except TypeError as exc:
            raise IntrinsicError("oriented circuits must be a sequence") from exc
        if any(not isinstance(circuit, SignedCircuit) for circuit in circuits):
            raise IntrinsicError("oriented factor circuits must be SignedCircuit data")
        if tuple(sorted(circuits, key=lambda item: item.support)) != circuits:
            raise IntrinsicError("oriented circuits must be deterministically ordered")
        if len({item.support for item in circuits}) != len(circuits):
            raise IntrinsicError("oriented circuit supports must be unique")
        object.__setattr__(self, "circuits", circuits)


@dataclass(frozen=True)
class OrientedCircuitTriple:
    """Joint oriented-circuit data with an explicit, correlated quotient."""

    ground_labels: tuple[str, ...]
    factors: tuple[OrientedFactorData, OrientedFactorData, OrientedFactorData]
    ordered_field: str

    def __post_init__(self) -> None:
        if isinstance(self.ground_labels, (str, bytes)):
            raise IntrinsicError("joint oriented ground labels must be a label sequence")
        try:
            raw_labels = tuple(self.ground_labels)
            factors = tuple(self.factors)
        except TypeError as exc:
            raise IntrinsicError("joint oriented fields must be sequences") from exc
        labels = validate_ground_labels(raw_labels, len(raw_labels))
        if len(factors) != 3 or any(not isinstance(item, OrientedFactorData)
                                    for item in factors):
            raise IntrinsicError("joint oriented data requires three factors")
        if len({factor.color for factor in factors}) != 3:
            raise IntrinsicError("joint oriented factor colors must be distinct")
        if self.ordered_field != SUPPORTED_ORIENTED_FIELD:
            raise IntrinsicError(
                "joint oriented data supports only ordered field "
                f"{SUPPORTED_ORIENTED_FIELD}"
            )
        for factor in factors:
            if any(any(not 0 <= element < len(labels) for element in circuit.support)
                   for circuit in factor.circuits):
                raise IntrinsicError("oriented circuit uses an invalid ground element")
        object.__setattr__(self, "ground_labels", labels)
        object.__setattr__(self, "factors", factors)

    @property
    def ground_size(self) -> int:
        return len(self.ground_labels)

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "joint_oriented_circuit_triple",
            "ordered_field": self.ordered_field,
            "ground_labels": list(self.ground_labels),
            "quotient": oriented_quotient_contract(),
            "factors": [
                {
                    "color": factor.color,
                    "circuits": [circuit.to_data(self.ground_labels)
                                 for circuit in factor.circuits],
                }
                for factor in self.factors
            ],
        }


def oriented_quotient_contract() -> dict[str, object]:
    return {
        "simultaneous_ground_relabeling": True,
        "correlated_term_reorientation": "epsilon_A(i)*epsilon_B(i)*epsilon_C(i)=+1",
        "ambient_orientation_reversal":
            "quotiented as the ambient global orientation convention",
        "legal_factor_permutations": "square-format D6 factor orders only",
        "independent_factor_reorientation": False,
        "independent_factor_normalization": False,
    }


def _signed_circuits_for_factor(
    vectors: Sequence[Sequence[Scalar]],
    matroid: FactorMatroid,
) -> tuple[SignedCircuit, ...]:
    rows = tuple(tuple(Fraction(value) for value in vector) for vector in vectors)
    output = []
    for mask in matroid.circuits:
        support = _mask_elements(mask, matroid.ground_size)
        selected = [rows[index] for index in support]
        dependence_basis = rational_nullspace(transpose(selected))
        if len(dependence_basis) != 1:
            raise IntrinsicError("a matroid circuit did not have one dependence line")
        dependence = dependence_basis[0]
        if any(value == 0 for value in dependence):
            raise IntrinsicError("a circuit dependence unexpectedly has zero support")
        signs = tuple(1 if value > 0 else -1 for value in dependence)
        if signs[0] < 0:
            signs = tuple(-value for value in signs)
        output.append(SignedCircuit(support, signs))
    return tuple(sorted(output, key=lambda item: item.support))


def oriented_circuit_triple(
    decomposition: Decomposition,
    *,
    ground_labels: Sequence[str] | None = None,
) -> OrientedCircuitTriple:
    """Extract joint circuit signs over ``Z``/``Q`` (viewed in ordered ``Q``)."""

    if not isinstance(decomposition, Decomposition):
        raise IntrinsicError("oriented circuit extraction requires a typed decomposition")
    if decomposition.space.ring.kind not in {"Z", "Q"}:
        raise IntrinsicError(
            "oriented circuit signs require an ordered field; finite fields are unsupported"
        )
    matroids = factor_matroid_triple(decomposition, ground_labels=ground_labels)
    factors = tuple(
        OrientedFactorData(
            matroids.factors[index].color,
            _signed_circuits_for_factor(
                [term.factors[index] for term in decomposition.terms],
                matroids.factors[index],
            ),
        )
        for index in range(3)
    )
    return OrientedCircuitTriple(
        matroids.ground_labels,
        factors,  # type: ignore[arg-type]
        SUPPORTED_ORIENTED_FIELD,
    )


@dataclass(frozen=True)
class OrientedEquivalenceWitness:
    """A witness in the allowed joint oriented-circuit quotient."""

    factor_order: tuple[int, int, int]
    simultaneous_order: tuple[int, ...]
    correlated_term_signs: tuple[tuple[int, int, int], ...]

    def __post_init__(self) -> None:
        factor_order = _true_permutation(
            self.factor_order, 3, "oriented witness factor order"
        )
        try:
            ground_size = len(self.simultaneous_order)
        except TypeError as exc:
            raise IntrinsicError("oriented witness ground order must be a sequence") from exc
        simultaneous_order = _true_permutation(
            self.simultaneous_order, ground_size, "oriented witness simultaneous order"
        )
        try:
            sign_rows = tuple(tuple(signs) for signs in self.correlated_term_signs)
        except TypeError as exc:
            raise IntrinsicError("oriented witness sign rows must be sequences") from exc
        if len(sign_rows) != ground_size:
            raise IntrinsicError(
                "oriented witness needs exactly one sign row per ground element"
            )
        if any(len(signs) != 3
               or any(not isinstance(value, int) or isinstance(value, bool)
                      or value not in (-1, 1) for value in signs)
               or signs[0] * signs[1] * signs[2] != 1 for signs in sign_rows):
            raise IntrinsicError("oriented witness violates correlated term reorientation")
        object.__setattr__(self, "factor_order", factor_order)
        object.__setattr__(self, "simultaneous_order", simultaneous_order)
        object.__setattr__(self, "correlated_term_signs", sign_rows)


def legal_factor_orders(matrix_format: MatrixFormat | None) -> tuple[tuple[int, int, int], ...]:
    """Factor orders induced by the square D6 action, or identity otherwise."""

    if matrix_format is None:
        return ((0, 1, 2),)
    if not isinstance(matrix_format, MatrixFormat):
        raise IntrinsicError("legal factor orders require a MatrixFormat")
    return tuple(permutations(range(3))) if matrix_format.is_square else ((0, 1, 2),)


def _reordered_signed_map(
    factor: OrientedFactorData,
    order: Sequence[int],
) -> dict[tuple[int, ...], tuple[int, ...]]:
    old_to_new = {old: new for new, old in enumerate(order)}
    output: dict[tuple[int, ...], tuple[int, ...]] = {}
    for circuit in factor.circuits:
        entries = sorted((old_to_new[old], circuit.sign_at(old))
                         for old in circuit.support)
        support = tuple(element for element, _ in entries)
        signs = tuple(sign for _, sign in entries)
        # Canonical per-dependence-line sign, not element normalization.
        if signs[0] < 0:
            signs = tuple(-value for value in signs)
        output[support] = signs
    return output


def _gf2_solution(rows: Sequence[int], variable_count: int) -> tuple[int, ...] | None:
    work = list(rows)
    pivot_row = 0
    pivots: list[int] = []
    for column in range(variable_count):
        found = next((row for row in range(pivot_row, len(work))
                      if work[row] & (1 << column)), None)
        if found is None:
            continue
        work[pivot_row], work[found] = work[found], work[pivot_row]
        for row in range(len(work)):
            if row != pivot_row and work[row] & (1 << column):
                work[row] ^= work[pivot_row]
        pivots.append(column)
        pivot_row += 1
    variable_mask = (1 << variable_count) - 1
    if any((row & variable_mask) == 0 and row & (1 << variable_count)
           for row in work):
        return None
    solution = [0] * variable_count
    for row_index, column in enumerate(pivots):
        solution[column] = 1 if work[row_index] & (1 << variable_count) else 0
    return tuple(solution)


def _oriented_witness_for_orders(
    source: OrientedCircuitTriple,
    target: OrientedCircuitTriple,
    factor_order: tuple[int, int, int],
    simultaneous_order: tuple[int, ...],
) -> OrientedEquivalenceWitness | None:
    size = source.ground_size
    signed_maps = []
    target_maps = []
    for target_factor, source_factor in enumerate(factor_order):
        signed_map = _reordered_signed_map(
            source.factors[source_factor], simultaneous_order
        )
        target_map = {
            circuit.support: circuit.signs
            for circuit in target.factors[target_factor].circuits
        }
        if set(signed_map) != set(target_map):
            return None
        signed_maps.append(signed_map)
        target_maps.append(target_map)

    circuit_counts = [len(item) for item in signed_maps]
    term_variables = 3 * size
    circuit_offsets = [term_variables]
    for count in circuit_counts[:-1]:
        circuit_offsets.append(circuit_offsets[-1] + count)
    variable_count = term_variables + sum(circuit_counts)
    equations: list[int] = []
    for factor in range(3):
        for circuit_index, support in enumerate(sorted(signed_maps[factor])):
            left_signs = signed_maps[factor][support]
            right_signs = target_maps[factor][support]
            circuit_variable = circuit_offsets[factor] + circuit_index
            for position, element in enumerate(support):
                row = (1 << (factor * size + element)) | (1 << circuit_variable)
                if left_signs[position] != right_signs[position]:
                    row |= 1 << variable_count
                equations.append(row)
    for element in range(size):
        equations.append(
            (1 << element) | (1 << (size + element)) | (1 << (2 * size + element))
        )
    solution = _gf2_solution(equations, variable_count)
    if solution is None:
        return None
    signs = tuple(
        tuple(-1 if solution[factor * size + element] else 1
              for factor in range(3))
        for element in range(size)
    )
    return OrientedEquivalenceWitness(
        factor_order,
        simultaneous_order,
        signs,  # type: ignore[arg-type]
    )


def oriented_equivalence_witness(
    source: OrientedCircuitTriple,
    target: OrientedCircuitTriple,
    *,
    matrix_format: MatrixFormat | None = None,
    simultaneous_order: Sequence[int] | None = None,
    factor_orders: Sequence[Sequence[int]] | None = None,
) -> OrientedEquivalenceWitness | None:
    """Find a bounded witness for the declared joint oriented quotient.

    If ``simultaneous_order`` is supplied, ``source`` old slot
    ``simultaneous_order[new]`` is compared with ``target`` new slot.  Without
    it, all small-ground simultaneous relabelings are searched.  The sign
    constraints are solved as one GF(2) linear system, not by independently
    normalizing factor colors.
    """

    if (not isinstance(source, OrientedCircuitTriple)
            or not isinstance(target, OrientedCircuitTriple)):
        raise IntrinsicError("oriented equivalence requires typed joint data")
    if source.ground_size != target.ground_size:
        return None
    size = source.ground_size
    if simultaneous_order is None:
        _require_ground_size(size, MAX_ORIENTED_ISOMORPHISM_GROUND_SIZE,
                             "oriented simultaneous-isomorphism search")
        orders: Iterable[tuple[int, ...]] = permutations(range(size))
    else:
        normalized = _true_permutation(
            simultaneous_order, size, "simultaneous oriented order"
        )
        orders = (normalized,)
    raw_factor_orders = (legal_factor_orders(matrix_format)
                         if factor_orders is None
                         else tuple(tuple(order) for order in factor_orders))
    normalized_factor_orders = []
    legal = set(legal_factor_orders(matrix_format))
    for raw in raw_factor_orders:
        normalized_factor = _true_permutation(raw, 3, "oriented factor order")
        if normalized_factor not in legal:
            raise IntrinsicError("requested factor order is not legal for the format")
        normalized_factor_orders.append(normalized_factor)
    # Factor orders are outermost so a generator regression with a known ground
    # order short-circuits immediately.  Full search remains finite and exact.
    materialized_orders = tuple(orders)
    for factor_order in normalized_factor_orders:
        for order in materialized_orders:
            witness = _oriented_witness_for_orders(
                source, target, factor_order, order  # type: ignore[arg-type]
            )
            if witness is not None:
                return witness
    return None


def _poly_add(left: Sequence[Scalar], right: Sequence[Scalar], ring: BaseRing) -> list[Scalar]:
    size = max(len(left), len(right))
    output = [ring.zero] * size
    for index in range(size):
        a = left[index] if index < len(left) else ring.zero
        b = right[index] if index < len(right) else ring.zero
        output[index] = ring.add(a, b)
    return output


def _poly_multiply(
    left: Sequence[Scalar], right: Sequence[Scalar], ring: BaseRing
) -> list[Scalar]:
    output = [ring.zero] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            output[i + j] = ring.add(output[i + j], ring.mul(a, b))
    return output


def _permutation_sign(order: Sequence[int]) -> int:
    inversions = sum(order[left] > order[right]
                     for left in range(len(order)) for right in range(left + 1, len(order)))
    return -1 if inversions % 2 else 1


def characteristic_polynomial(
    matrix: Sequence[Sequence[Scalar]], ring: BaseRing
) -> tuple[Scalar, ...]:
    """Return coefficients in ascending order using division-free Leibniz expansion."""

    rows = tuple(tuple(ring.coerce(value) for value in row) for row in matrix)
    size = len(rows)
    if any(len(row) != size for row in rows):
        raise IntrinsicError("characteristic polynomial requires a square matrix")
    if size > MAX_CHARACTERISTIC_POLYNOMIAL_SIZE:
        raise IntrinsicError(
            "characteristic-polynomial expansion exceeds the declared exact bound"
        )
    result = [ring.zero] * (size + 1)
    for order in permutations(range(size)):
        term: list[Scalar] = [ring.one]
        for row, column in enumerate(order):
            if row == column:
                term = _poly_multiply(term, (ring.neg(rows[row][column]), ring.one), ring)
            else:
                term = _poly_multiply(term, (ring.neg(rows[row][column]),), ring)
        if _permutation_sign(order) < 0:
            term = [ring.neg(value) for value in term]
        result = _poly_add(result, term, ring)
    return tuple(result)


@dataclass(frozen=True)
class StabilizerEquations:
    variable_labels: tuple[str, ...]
    equations: tuple[tuple[Scalar, ...], ...]
    equation_labels: tuple[str, ...]
    coefficient_ring: str
    coefficient_rank: int
    nullity: int

    def __post_init__(self) -> None:
        if (isinstance(self.variable_labels, (str, bytes))
                or isinstance(self.equation_labels, (str, bytes))
                or isinstance(self.equations, (str, bytes))):
            raise IntrinsicError("stabilizer certificate fields must be sequences")
        try:
            raw_variables = tuple(self.variable_labels)
            equations = tuple(tuple(row) for row in self.equations)
            raw_equation_labels = tuple(self.equation_labels)
        except TypeError as exc:
            raise IntrinsicError("stabilizer certificate fields must be sequences") from exc
        variables = validate_ground_labels(raw_variables, len(raw_variables))
        equation_labels = validate_ground_labels(
            raw_equation_labels, len(equations)
        )
        if any(len(row) != len(variables) for row in equations):
            raise IntrinsicError("stabilizer coefficient rows have inconsistent width")
        if any(isinstance(value, bool) or not isinstance(value, (int, Fraction))
               for row in equations for value in row):
            raise IntrinsicError("stabilizer coefficients must be exact scalars")
        if not isinstance(self.coefficient_ring, str) or not self.coefficient_ring.strip():
            raise IntrinsicError("stabilizer coefficient-ring label must be nonempty")
        if (not isinstance(self.coefficient_rank, int)
                or isinstance(self.coefficient_rank, bool)
                or not 0 <= self.coefficient_rank <= min(len(equations), len(variables))):
            raise IntrinsicError("stabilizer coefficient rank is invalid")
        if (not isinstance(self.nullity, int) or isinstance(self.nullity, bool)
                or self.nullity != len(variables) - self.coefficient_rank):
            raise IntrinsicError("stabilizer nullity disagrees with rank-nullity")
        object.__setattr__(self, "variable_labels", variables)
        object.__setattr__(self, "equations", equations)
        object.__setattr__(self, "equation_labels", equation_labels)

    def to_data(self) -> dict[str, object]:
        return {
            "variables": list(self.variable_labels),
            "equation_labels": list(self.equation_labels),
            "coefficient_matrix": [[_scalar_data(value) for value in row]
                                   for row in self.equations],
            "coefficient_ring": self.coefficient_ring,
            "rank": self.coefficient_rank,
            "nullity": self.nullity,
            "equations_semantics": ["B X - X A = 0", "C Y - Y B = 0", "A Z - Z C = 0"],
        }


def _matrix_tuple(matrix: Sequence[Sequence[Scalar]]) -> tuple[tuple[Scalar, ...], ...]:
    return tuple(tuple(row) for row in matrix)


def _stabilizer_equations(
    X: Sequence[Sequence[Scalar]],
    Y: Sequence[Sequence[Scalar]],
    Z: Sequence[Sequence[Scalar]],
    ring: BaseRing,
) -> StabilizerEquations:
    n = len(X)
    m = len(X[0]) if X else 0
    p = len(Y)
    if (any(len(row) != m for row in X)
            or any(len(row) != n for row in Y)
            or len(Z) != m or any(len(row) != p for row in Z)):
        raise IntrinsicError("quiver arrows do not have composable P/Q/R shapes")
    labels = tuple(
        [f"A_{i + 1}_{j + 1}" for i in range(m) for j in range(m)]
        + [f"B_{i + 1}_{j + 1}" for i in range(n) for j in range(n)]
        + [f"C_{i + 1}_{j + 1}" for i in range(p) for j in range(p)]
    )
    a_offset = 0
    b_offset = m * m
    c_offset = b_offset + n * n
    equations: list[tuple[Scalar, ...]] = []
    equation_labels: list[str] = []

    def new_row() -> list[Scalar]:
        return [ring.zero] * len(labels)

    for i in range(n):
        for j in range(m):
            row = new_row()
            for k in range(n):
                row[b_offset + i * n + k] = ring.add(
                    row[b_offset + i * n + k], X[k][j]
                )
            for k in range(m):
                row[a_offset + k * m + j] = ring.sub(
                    row[a_offset + k * m + j], X[i][k]
                )
            equations.append(tuple(row))
            equation_labels.append(f"(B X-X A)_{i + 1}_{j + 1}")
    for i in range(p):
        for j in range(n):
            row = new_row()
            for k in range(p):
                row[c_offset + i * p + k] = ring.add(
                    row[c_offset + i * p + k], Y[k][j]
                )
            for k in range(n):
                row[b_offset + k * n + j] = ring.sub(
                    row[b_offset + k * n + j], Y[i][k]
                )
            equations.append(tuple(row))
            equation_labels.append(f"(C Y-Y B)_{i + 1}_{j + 1}")
    for i in range(m):
        for j in range(p):
            row = new_row()
            for k in range(m):
                row[a_offset + i * m + k] = ring.add(
                    row[a_offset + i * m + k], Z[k][j]
                )
            for k in range(p):
                row[c_offset + k * p + j] = ring.sub(
                    row[c_offset + k * p + j], Z[i][k]
                )
            equations.append(tuple(row))
            equation_labels.append(f"(A Z-Z C)_{i + 1}_{j + 1}")
    coefficient_rank = rank(equations, ring)
    return StabilizerEquations(
        labels,
        tuple(equations),
        tuple(equation_labels),
        ring.label,
        coefficient_rank,
        len(labels) - coefficient_rank,
    )


@dataclass(frozen=True)
class QuiverTermData:
    ground_label: str
    arrows: tuple[tuple[tuple[Scalar, ...], ...], ...]
    arrow_ranks: tuple[int, int, int]
    path_ranks: tuple[int, int, int]
    cyclic_characteristic_polynomials: tuple[tuple[Scalar, ...], ...]
    stabilizer: StabilizerEquations

    def __post_init__(self) -> None:
        ground_label = validate_ground_labels((self.ground_label,), 1)[0]
        try:
            arrows = tuple(tuple(tuple(row) for row in matrix) for matrix in self.arrows)
            arrow_ranks = tuple(self.arrow_ranks)
            path_ranks = tuple(self.path_ranks)
            polynomials = tuple(tuple(polynomial)
                                for polynomial in self.cyclic_characteristic_polynomials)
        except TypeError as exc:
            raise IntrinsicError("quiver term certificate fields must be sequences") from exc
        if len(arrows) != 3:
            raise IntrinsicError("quiver term requires exactly three arrows")
        for matrix in arrows:
            if not matrix or not matrix[0] or any(len(row) != len(matrix[0]) for row in matrix):
                raise IntrinsicError("quiver arrow matrices must be nonempty and rectangular")
            if any(isinstance(value, bool) or not isinstance(value, (int, Fraction))
                   for row in matrix for value in row):
                raise IntrinsicError("quiver arrows must use exact scalars")
        if (len(arrow_ranks) != 3 or len(path_ranks) != 3
                or any(not isinstance(value, int) or isinstance(value, bool) or value < 0
                       for value in arrow_ranks + path_ranks)):
            raise IntrinsicError("quiver rank profiles require three nonnegative integers")
        if (len(polynomials) != 3 or any(not polynomial for polynomial in polynomials)
                or any(isinstance(value, bool) or not isinstance(value, (int, Fraction))
                       for polynomial in polynomials for value in polynomial)):
            raise IntrinsicError("quiver cyclic characteristic data is malformed")
        if not isinstance(self.stabilizer, StabilizerEquations):
            raise IntrinsicError("quiver term requires exact stabilizer equations")
        object.__setattr__(self, "ground_label", ground_label)
        object.__setattr__(self, "arrows", arrows)
        object.__setattr__(self, "arrow_ranks", arrow_ranks)
        object.__setattr__(self, "path_ranks", path_ranks)
        object.__setattr__(self, "cyclic_characteristic_polynomials", polynomials)

    def to_data(self) -> dict[str, object]:
        return {
            "ground_label": self.ground_label,
            "arrow_names": ["X:P->Q", "Y:Q->R", "Z:R->P"],
            "arrows": [
                [[_scalar_data(value) for value in row] for row in matrix]
                for matrix in self.arrows
            ],
            "arrow_ranks": list(self.arrow_ranks),
            "path_names": ["YX:P->R", "ZY:Q->P", "XZ:R->Q"],
            "path_ranks": list(self.path_ranks),
            "cycle_names": ["ZYX:P->P", "XZY:Q->Q", "YXZ:R->R"],
            "cyclic_characteristic_polynomials_ascending": [
                [_scalar_data(value) for value in polynomial]
                for polynomial in self.cyclic_characteristic_polynomials
            ],
            "stabilizer": self.stabilizer.to_data(),
        }


@dataclass(frozen=True)
class QuiverData:
    matrix_format: MatrixFormat
    coefficient_ring: str
    terms: tuple[QuiverTermData, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.matrix_format, MatrixFormat):
            raise IntrinsicError("quiver data requires a MatrixFormat")
        if not isinstance(self.coefficient_ring, str) or not self.coefficient_ring.strip():
            raise IntrinsicError("quiver coefficient-ring label must be nonempty")
        try:
            terms = tuple(self.terms)
        except TypeError as exc:
            raise IntrinsicError("quiver terms must be a sequence") from exc
        if any(not isinstance(term, QuiverTermData) for term in terms):
            raise IntrinsicError("quiver terms must be QuiverTermData certificates")
        validate_ground_labels(tuple(term.ground_label for term in terms), len(terms))
        quiver_resource_preflight(self.matrix_format, len(terms))
        m, n, p = self.matrix_format.m, self.matrix_format.n, self.matrix_format.p
        expected_shapes = ((n, m), (p, n), (m, p))
        expected_polynomial_lengths = (m + 1, n + 1, p + 1)
        expected_variables = m * m + n * n + p * p
        expected_equations = m * n + n * p + m * p
        for term in terms:
            shapes = tuple((len(matrix), len(matrix[0])) for matrix in term.arrows)
            if shapes != expected_shapes:
                raise IntrinsicError("quiver arrow shapes disagree with the matrix format")
            if tuple(len(value) for value in term.cyclic_characteristic_polynomials) \
                    != expected_polynomial_lengths:
                raise IntrinsicError("quiver cycle data disagrees with the matrix format")
            if (len(term.stabilizer.variable_labels) != expected_variables
                    or len(term.stabilizer.equations) != expected_equations):
                raise IntrinsicError("quiver stabilizer shape disagrees with the format")
            if term.stabilizer.coefficient_ring != self.coefficient_ring:
                raise IntrinsicError("quiver stabilizer ring disagrees with quiver data")
        object.__setattr__(self, "terms", terms)

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "cyclic_quiver_intrinsic_data",
            "matrix_format": self.matrix_format.to_json(),
            "coefficient_ring": self.coefficient_ring,
            "resource_policy": quiver_resource_preflight(
                self.matrix_format, len(self.terms)
            ),
            "descent_contract": {
                "arrow_ranks": "invariant up to legal factor order",
                "path_ranks": "invariant up to legal factor order",
                "cyclic_characteristic_polynomials":
                    "invariant up to legal factor order",
                "stabilizer_rank_and_nullity": True,
                "raw_arrows_and_equations": "covariant coordinate certificates",
            },
            "terms": [term.to_data() for term in self.terms],
        }


def quiver_data(
    decomposition: Decomposition,
    matrix_format: MatrixFormat,
    *,
    ground_labels: Sequence[str] | None = None,
) -> QuiverData:
    """Compute exact arrow/path ranks, cyclic characteristic data, and stabilizers."""

    if not isinstance(decomposition, Decomposition) or not isinstance(matrix_format, MatrixFormat):
        raise IntrinsicError("quiver extraction requires typed decomposition and format")
    # This preflight is intentionally before expected-space construction,
    # ground-label allocation, vector-to-matrix conversion, or any product.
    quiver_resource_preflight(matrix_format, decomposition.slot_count)
    labels = validate_ground_labels(ground_labels, decomposition.slot_count)
    if decomposition.space != matrix_format.tensor_space(decomposition.space.ring):
        raise IntrinsicError("decomposition does not match the quiver matrix format")
    ring = decomposition.space.ring
    terms = []
    for label, term in zip(labels, decomposition.terms):
        U = vector_to_matrix(matrix_format, 0, term.factors[0])
        V = vector_to_matrix(matrix_format, 1, term.factors[1])
        W = vector_to_matrix(matrix_format, 2, term.factors[2])
        X = transpose(U)
        Y = transpose(V)
        Z = W
        YX = matrix_multiply(Y, X, ring)
        ZY = matrix_multiply(Z, Y, ring)
        XZ = matrix_multiply(X, Z, ring)
        ZYX = matrix_multiply(Z, YX, ring)
        XZY = matrix_multiply(X, ZY, ring)
        YXZ = matrix_multiply(Y, XZ, ring)
        terms.append(QuiverTermData(
            label,
            (_matrix_tuple(X), _matrix_tuple(Y), _matrix_tuple(Z)),
            (rank(X, ring), rank(Y, ring), rank(Z, ring)),
            (rank(YX, ring), rank(ZY, ring), rank(XZ, ring)),
            (
                characteristic_polynomial(ZYX, ring),
                characteristic_polynomial(XZY, ring),
                characteristic_polynomial(YXZ, ring),
            ),
            _stabilizer_equations(X, Y, Z, ring),
        ))
    return QuiverData(matrix_format, ring.label, tuple(terms))


def quiver_equivalence_signature(data: QuiverData) -> tuple[object, ...]:
    """A permutation/factor-symmetry invariant digest of the quiver data.

    For a square format the D6 action may permute arrow and path positions, so
    those profiles are sorted.  Cyclic products have the same size and are
    likewise treated as a multiset.  In a rectangular format no nontrivial
    factor symmetry is declared and the ordered profiles are retained.
    """

    if not isinstance(data, QuiverData):
        raise IntrinsicError("quiver signature requires QuiverData")
    term_keys = []
    for term in data.terms:
        char_data = tuple(tuple(_scalar_data(value) for value in polynomial)
                          for polynomial in term.cyclic_characteristic_polynomials)
        if data.matrix_format.is_square:
            key: tuple[object, ...] = (
                tuple(sorted(term.arrow_ranks)),
                tuple(sorted(term.path_ranks)),
                tuple(sorted(char_data, key=repr)),
                term.stabilizer.nullity,
            )
        else:
            key = (
                term.arrow_ranks,
                term.path_ranks,
                char_data,
                term.stabilizer.nullity,
            )
        term_keys.append(key)
    return (
        tuple(sorted(data.matrix_format.factor_dimensions))
        if data.matrix_format.is_square else data.matrix_format.factor_dimensions,
        data.coefficient_ring,
        tuple(sorted(term_keys, key=repr)),
    )


@dataclass(frozen=True)
class ProjectiveRealizationFixture:
    scope: str
    first_configuration: tuple[tuple[Fraction, Fraction], ...]
    second_configuration: tuple[tuple[Fraction, Fraction], ...]
    common_matroid: str
    first_labeled_cross_ratio: Fraction
    second_labeled_cross_ratio: Fraction
    same_matroid: bool
    projectively_equivalent_as_labeled_configurations: bool
    brent_checked: bool
    conclusion: str

    def __post_init__(self) -> None:
        for label, value in (
            ("scope", self.scope),
            ("common matroid", self.common_matroid),
            ("conclusion", self.conclusion),
        ):
            if not isinstance(value, str) or not value.strip():
                raise IntrinsicError(f"projective fixture {label} must be nonempty")
        try:
            first = tuple(tuple(Fraction(value) for value in point)
                          for point in self.first_configuration)
            second = tuple(tuple(Fraction(value) for value in point)
                           for point in self.second_configuration)
        except (TypeError, ValueError, ZeroDivisionError) as exc:
            raise IntrinsicError("projective fixture coordinates must be exact") from exc
        if (len(first) != 4 or len(second) != 4
                or any(len(point) != 2 or point == (0, 0)
                       for point in first + second)):
            raise IntrinsicError("projective fixture needs two four-point P1 configurations")
        try:
            first_ratio = Fraction(self.first_labeled_cross_ratio)
            second_ratio = Fraction(self.second_labeled_cross_ratio)
        except (TypeError, ValueError, ZeroDivisionError) as exc:
            raise IntrinsicError("projective fixture cross ratios must be exact") from exc
        if any(not isinstance(value, bool) for value in (
            self.same_matroid,
            self.projectively_equivalent_as_labeled_configurations,
            self.brent_checked,
        )):
            raise IntrinsicError("projective fixture claim flags must be boolean")
        object.__setattr__(self, "first_configuration", first)
        object.__setattr__(self, "second_configuration", second)
        object.__setattr__(self, "first_labeled_cross_ratio", first_ratio)
        object.__setattr__(self, "second_labeled_cross_ratio", second_ratio)

    def to_data(self) -> dict[str, object]:
        return {
            "scope": self.scope,
            "first_configuration": [[_scalar_data(value) for value in point]
                                    for point in self.first_configuration],
            "second_configuration": [[_scalar_data(value) for value in point]
                                     for point in self.second_configuration],
            "common_matroid": self.common_matroid,
            "first_labeled_cross_ratio": _scalar_data(self.first_labeled_cross_ratio),
            "second_labeled_cross_ratio": _scalar_data(self.second_labeled_cross_ratio),
            "same_matroid": self.same_matroid,
            "projectively_equivalent_as_labeled_configurations":
                self.projectively_equivalent_as_labeled_configurations,
            "brent_checked": self.brent_checked,
            "conclusion": self.conclusion,
        }


def _det2(left: Sequence[Scalar], right: Sequence[Scalar]) -> Fraction:
    return Fraction(left[0]) * Fraction(right[1]) - Fraction(left[1]) * Fraction(right[0])


def _labeled_cross_ratio(points: Sequence[Sequence[Scalar]]) -> Fraction:
    if len(points) != 4 or any(len(point) != 2 for point in points):
        raise IntrinsicError("cross-ratio fixture requires four projective-line vectors")
    denominator = _det2(points[0], points[3]) * _det2(points[1], points[2])
    if denominator == 0:
        raise IntrinsicError("cross-ratio fixture has a repeated projective point")
    return (_det2(points[0], points[2]) * _det2(points[1], points[3])
            / denominator)


def equal_matroid_different_realization_fixture() -> ProjectiveRealizationFixture:
    """Two labeled ``U_{2,4}`` realizations with different projective cross ratio.

    This is an abstract projective fixture.  It is intentionally not embedded
    in a matrix-multiplication decomposition and makes no Brent claim.
    """

    first = tuple((Fraction(a), Fraction(b)) for a, b in
                  ((1, 0), (0, 1), (1, 1), (1, 2)))
    second = tuple((Fraction(a), Fraction(b)) for a, b in
                   ((1, 0), (0, 1), (1, 1), (1, 3)))
    first_matroid = factor_matroid_from_vectors(first, Q, color="projective_fixture",
                                                ground_labels=("1", "2", "3", "4"))
    second_matroid = factor_matroid_from_vectors(second, Q, color="projective_fixture",
                                                 ground_labels=("1", "2", "3", "4"))
    first_ratio = _labeled_cross_ratio(first)
    second_ratio = _labeled_cross_ratio(second)
    return ProjectiveRealizationFixture(
        scope="abstract_projective_fixture_not_a_Brent_scheme",
        first_configuration=first,
        second_configuration=second,
        common_matroid="labeled uniform matroid U_{2,4}",
        first_labeled_cross_ratio=first_ratio,
        second_labeled_cross_ratio=second_ratio,
        same_matroid=first_matroid.rank_function == second_matroid.rank_function,
        projectively_equivalent_as_labeled_configurations=first_ratio == second_ratio,
        brent_checked=False,
        conclusion=(
            "Equal factor matroids do not determine a projective realization; "
            "Brent-compatible joint scalar data is a separate layer."
        ),
    )


# Fixed deterministic representatives of the four GF(2) tight-cover leaders.
# These are data, not a search-time import of the noisy legacy enumerator.
GF2_TIGHT_COVER_LEADER_SUPPORTS: tuple[
    tuple[tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]], ...], ...
] = (
    (
        (("A11",), ("B11", "B21"), ("C11", "C21")),
        (("A11", "A12"), ("B21",), ("C11", "C12")),
        (("A11", "A21"), ("B11", "B12"), ("C21",)),
        (("A11", "A22"), ("B12", "B21"), ("C12", "C21")),
        (("A12", "A22"), ("B21", "B22"), ("C12",)),
        (("A21", "A22"), ("B12",), ("C21", "C22")),
        (("A22",), ("B12", "B22"), ("C12", "C22")),
    ),
    (
        (("A11",), ("B12", "B22"), ("C12", "C22")),
        (("A11", "A12"), ("B22",), ("C11", "C12")),
        (("A11", "A21"), ("B11", "B12"), ("C22",)),
        (("A11", "A22"), ("B11", "B22"), ("C11", "C22")),
        (("A12", "A22"), ("B21", "B22"), ("C11",)),
        (("A21", "A22"), ("B11",), ("C21", "C22")),
        (("A22",), ("B11", "B21"), ("C11", "C21")),
    ),
    (
        (("A11", "A12"), ("B11",), ("C11", "C12")),
        (("A11", "A21"), ("B11", "B12"), ("C12",)),
        (("A12",), ("B11", "B21"), ("C11", "C21")),
        (("A12", "A21"), ("B11", "B22"), ("C12", "C21")),
        (("A12", "A22"), ("B21", "B22"), ("C21",)),
        (("A21",), ("B12", "B22"), ("C12", "C22")),
        (("A21", "A22"), ("B22",), ("C21", "C22")),
    ),
    (
        (("A11", "A12"), ("B12",), ("C11", "C12")),
        (("A11", "A21"), ("B11", "B12"), ("C11",)),
        (("A12",), ("B12", "B22"), ("C12", "C22")),
        (("A12", "A21"), ("B12", "B21"), ("C11", "C22")),
        (("A12", "A22"), ("B21", "B22"), ("C22",)),
        (("A21",), ("B11", "B21"), ("C11", "C21")),
        (("A21", "A22"), ("B21",), ("C21", "C22")),
    ),
)


def gf2_tight_cover_leaders() -> tuple[Decomposition, ...]:
    """Materialize the four fixed support leaders over GF(2)."""

    ring = BaseRing.prime_field(2)
    matrix_format = MatrixFormat(2, 2, 2)
    space = matrix_format.tensor_space(ring)
    basis_maps = tuple(
        {label.upper(): index for index, label in enumerate(factor.basis)}
        for factor in space.factors
    )
    leaders = []
    for raw_leader in GF2_TIGHT_COVER_LEADER_SUPPORTS:
        terms = []
        for raw_term in raw_leader:
            factors = []
            for factor_index, support in enumerate(raw_term):
                vector = [ring.zero] * space.factors[factor_index].dimension
                for label in support:
                    try:
                        vector[basis_maps[factor_index][label]] = ring.one
                    except KeyError as exc:
                        raise IntrinsicError(f"unknown tight-cover basis label {label}") from exc
                factors.append(tuple(vector))
            terms.append(RankOneTerm(space, tuple(factors)))
        leaders.append(Decomposition(space, tuple(terms)))
    return tuple(leaders)


def verified_rational_tight_cover_lift(index: int) -> Decomposition | None:
    """Return only the registered, coefficientwise-verifiable signed lift.

    Leader 1 is the fixed Strassen support representative.  The other three
    leaders have no registered signed lift, so this API returns ``None`` rather
    than lifting finite-field residues or inventing all-positive coefficients.
    The caller remains responsible for a coefficientwise Brent check.
    """

    if not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < 4:
        raise IntrinsicError("tight-cover leader index must be 0, 1, 2, or 3")
    if index != 1:
        return None
    from brent import strassen_decomposition

    strassen = strassen_decomposition(Q)
    basis = strassen.space.factors

    def support_key(term: RankOneTerm) -> tuple[tuple[str, ...], ...]:
        return tuple(
            tuple(label.upper() for label, value in zip(factor_space.basis, values)
                  if value != 0)
            for factor_space, values in zip(basis, term.factors)
        )

    by_support = {support_key(term): term for term in strassen.terms}
    requested = GF2_TIGHT_COVER_LEADER_SUPPORTS[index]
    try:
        terms = tuple(by_support[raw_term] for raw_term in requested)
    except KeyError as exc:
        raise IntrinsicError("registered signed lift no longer matches leader support") from exc
    return Decomposition(strassen.space, terms)


RESEARCH_BOUNDARIES: tuple[dict[str, str], ...] = (
    {"question": "completeness of the intrinsic tuple", "status": "OPEN"},
    {"question": "realization-stratum classification", "status": "OPEN"},
    {"question": "valuated-matroid completeness", "status": "OPEN"},
    {"question": "Conjecture TK", "status": "OPEN"},
)


__all__ = [
    "ColoredMatroidTriple", "FactorMatroid", "GF2_TIGHT_COVER_LEADER_SUPPORTS",
    "IntrinsicError", "LabeledColoredK33Fixture", "MAX_AUTOMORPHISM_GROUND_SIZE",
    "MAX_CHARACTERISTIC_POLYNOMIAL_SIZE", "MAX_EXACT_GROUND_SIZE",
    "MAX_ORIENTED_ISOMORPHISM_GROUND_SIZE", "MAX_QUIVER_ARROW_CELLS",
    "MAX_QUIVER_CYCLE_CELLS", "MAX_QUIVER_PER_TERM_WORK",
    "MAX_QUIVER_STABILIZER_CELLS", "MAX_QUIVER_TOTAL_WORK",
    "MAX_QUIVER_VERTEX_DIMENSION", "OrientedCircuitTriple",
    "MatroidEquivalenceWitness", "OrientedEquivalenceWitness", "OrientedFactorData",
    "ProjectiveRealizationFixture",
    "QuiverData", "QuiverTermData", "RESEARCH_BOUNDARIES", "STRASSEN_MATCHINGS",
    "SUPPORTED_ORIENTED_FIELD",
    "SignedCircuit", "StabilizerEquations", "characteristic_polynomial",
    "colored_matroid_equivalence_witness", "equal_matroid_different_realization_fixture",
    "factor_matroid_from_vectors", "factor_matroid_triple", "factor_subset_rank",
    "generalized_theta_matroid", "generalized_theta_vectors",
    "gf2_tight_cover_leaders", "labeled_strassen_k33", "legal_factor_orders",
    "oriented_circuit_triple", "oriented_equivalence_witness",
    "oriented_quotient_contract", "quiver_data", "quiver_equivalence_signature",
    "quiver_resource_preflight", "small_ground_automorphisms",
    "validate_ground_labels", "verified_rational_tight_cover_lift",
]
