#!/usr/bin/env python3
"""Import-safe Kronecker dynamic programming with explicit provenance.

The bound table separates literature-only seeds from algorithms constructed and
coefficientwise verified here.  Every record declares its coefficient field,
locus, source, target, and operation.  This DP uses only naive, Strassen, and
Kronecker operations; it makes no topological claim and does not treat a
literature bound as a constructed presentation.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import math

from brent import naive_decomposition, strassen_decomposition
from exact_linalg import BaseRing, Z
from operations import (
    ExactTensorPresentation,
    OperationError,
    kronecker_product,
    matrix_format_resource_preflight,
    matrix_presentation,
)
from tensor_scheme import Decomposition, MatrixFormat
from verification import require


RANK_LIT = {2: 7, 3: 23}
OPERAD_DP_SCOPE = "exact_naive_Strassen_and_Kronecker_composition_tree_DP"


class OperadDPError(ValueError):
    """An operad-DP query or provenance record is invalid."""


def _size(value: int) -> int:
    if type(value) is not int or value < 1:
        raise OperadDPError("matrix size must be a positive integer")
    return value


@dataclass(frozen=True)
class OperationProvenance:
    coefficient_field: str
    coefficient_locus: str
    source: tuple[str, ...]
    target: str
    operation: str

    def __post_init__(self) -> None:
        if (type(self.coefficient_field) is not str
                or not self.coefficient_field.strip()
                or type(self.coefficient_locus) is not str
                or not self.coefficient_locus.strip()
                or type(self.source) is not tuple
                or not self.source
                or any(type(value) is not str or not value.strip()
                       for value in self.source)
                or type(self.target) is not str or not self.target.strip()
                or type(self.operation) is not str or not self.operation.strip()):
            raise OperadDPError("operation provenance fields must be explicit and nonempty")

    def to_data(self) -> dict[str, object]:
        return {
            "coefficient_field": self.coefficient_field,
            "coefficient_locus": self.coefficient_locus,
            "source": list(self.source),
            "target": self.target,
            "operation": self.operation,
        }


@dataclass(frozen=True)
class OperadBoundRecord:
    size: int
    cost: int
    source_kind: str
    factorization: tuple[int, int] | None
    constructed_here: bool
    provenance: OperationProvenance

    def __post_init__(self) -> None:
        _size(self.size)
        if (type(self.cost) is not int or self.cost < 1
                or type(self.source_kind) is not str
                or self.source_kind not in (
                    "strassen", "literature", "kronecker", "naive"
                )
                or type(self.constructed_here) is not bool
                or type(self.provenance) is not OperationProvenance):
            raise OperadDPError("operad bound record is malformed")
        if self.source_kind == "kronecker":
            if (type(self.factorization) is not tuple or len(self.factorization) != 2
                    or any(type(value) is not int
                           or value < 1 for value in self.factorization)
                    or self.factorization[0] * self.factorization[1] != self.size):
                raise OperadDPError("Kronecker bound has an invalid factorization")
        elif self.factorization is not None:
            raise OperadDPError("non-Kronecker bound must not carry factors")
        if self.source_kind == "literature" and self.constructed_here:
            raise OperadDPError("literature-only seed cannot be marked constructed")

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "operad_upper_bound_record",
            "matrix_size": self.size,
            "cost": self.cost,
            "source_kind": self.source_kind,
            "factorization": list(self.factorization) if self.factorization else None,
            "constructed_here": self.constructed_here,
            "provenance": self.provenance.to_data(),
            "scope": OPERAD_DP_SCOPE,
            "topological_claim": False,
            "useful_new_restriction_or_degeneration_search": "OPEN",
        }


def _format_label(size: int) -> str:
    return f"<{size},{size},{size}>"


@lru_cache(maxsize=None)
def bound(size: int) -> tuple[int, str, tuple[int, int] | None]:
    """Best registered upper-bound cost; literature seeds need not be built."""

    size = _size(size)
    if size == 2:
        return 7, "strassen", None
    best = (size ** 3, "naive", None)
    if size in RANK_LIT and RANK_LIT[size] < best[0]:
        best = (RANK_LIT[size], "literature", None)
    for left in range(2, size):
        if size % left:
            continue
        right = size // left
        candidate = bound(left)[0] * bound(right)[0]
        if candidate < best[0]:
            best = (candidate, "kronecker", (left, right))
    return best


@lru_cache(maxsize=None)
def built_rank(size: int) -> tuple[int, str, tuple[int, int] | None]:
    """Cheapest presentation constructed from naive, Strassen, and Kronecker."""

    size = _size(size)
    if size == 2:
        return 7, "strassen", None
    best = (size ** 3, "naive", None)
    for left in range(2, size):
        if size % left:
            continue
        right = size // left
        candidate = built_rank(left)[0] * built_rank(right)[0]
        if candidate < best[0]:
            best = (candidate, "kronecker", (left, right))
    return best


def bound_record(size: int) -> OperadBoundRecord:
    size = _size(size)
    cost, source_kind, factors = bound(size)
    if source_kind == "kronecker":
        source = tuple(_format_label(value) for value in factors)  # type: ignore[arg-type]
        operation = "Kronecker_product_of_registered_upper_bounds"
        constructed = all(bound_record(value).constructed_here for value in factors)  # type: ignore[union-attr]
        locus = "registered_exact_or_literature_upper_bound"
    elif source_kind == "literature":
        source = ("Laderman_1971_rank_23_seed",)
        operation = "literature_upper_bound_seed_only"
        constructed = False
        locus = "literature_claim_not_instantiated_here"
    elif source_kind == "strassen":
        source = ("registered_Strassen_exact_fixture",)
        operation = "exact_base_fixture"
        constructed = True
        locus = "exact_integral_coefficients"
    else:
        source = ("canonical_naive_algorithm",)
        operation = "exact_naive_construction"
        constructed = True
        locus = "exact_integral_coefficients"
    provenance = OperationProvenance(
        "Z", locus, source, _format_label(size), operation
    )
    return OperadBoundRecord(
        size, cost, source_kind, factors, constructed, provenance
    )


@lru_cache(maxsize=None)
def build_presentation(size: int, ring: BaseRing = Z) -> ExactTensorPresentation:
    size = _size(size)
    if not isinstance(ring, BaseRing):
        raise OperadDPError("built presentation requires a declared coefficient ring")
    matrix_format = MatrixFormat(size, size, size)
    try:
        matrix_format_resource_preflight(matrix_format, ring=ring)
    except OperationError as exc:
        raise OperadDPError(f"operad construction exceeds resource policy: {exc}") from exc
    cost, source_kind, factors = built_rank(size)
    try:
        matrix_format_resource_preflight(matrix_format, cost, ring=ring)
    except OperationError as exc:
        raise OperadDPError(f"operad construction exceeds resource policy: {exc}") from exc
    if source_kind == "strassen":
        return matrix_presentation(
            strassen_decomposition(ring), matrix_format,
            provenance="operad_dp:registered_Strassen_base",
        )
    if source_kind == "naive":
        return matrix_presentation(
            naive_decomposition(matrix_format, ring), matrix_format,
            provenance="operad_dp:canonical_naive_base",
        )
    if factors is None:
        raise OperadDPError("Kronecker construction lost its factorization")
    certificate = kronecker_product(
        build_presentation(factors[0], ring),
        build_presentation(factors[1], ring),
    )
    return ExactTensorPresentation(
        certificate.result.decomposition,
        certificate.result.target,
        certificate.result.matrix_format,
        f"operad_dp:Kronecker({_format_label(factors[0])},{_format_label(factors[1])})",
    )


def build_algo(size: int, ring: BaseRing = Z) -> Decomposition:
    """Compatibility API returning the exact constructed decomposition."""

    return build_presentation(size, ring).decomposition


def built_record(size: int, ring: BaseRing = Z) -> dict[str, object]:
    presentation = build_presentation(size, ring)
    cost, source_kind, factors = built_rank(size)
    source = (tuple(_format_label(value) for value in factors)
              if factors is not None else (presentation.provenance,))
    provenance = OperationProvenance(
        ring.label,
        "exact_coefficients_and_coefficientwise_verified_target",
        source,
        _format_label(size),
        "Kronecker_product" if source_kind == "kronecker" else source_kind,
    )
    return {
        "kind": "constructed_operad_algorithm",
        "matrix_size": size,
        "cost": cost,
        "slot_count": presentation.decomposition.slot_count,
        "source_kind": source_kind,
        "factorization": list(factors) if factors else None,
        "constructed_here": True,
        "coefficientwise_verified": True,
        "provenance": provenance.to_data(),
        "scope": OPERAD_DP_SCOPE,
        "restriction_or_degeneration_used": False,
        "useful_new_restriction_or_degeneration_search": "OPEN",
        "topological_claim": False,
    }


def verify(size: int, ring: BaseRing = Z) -> tuple[int, bool]:
    presentation = build_presentation(size, ring)
    return presentation.decomposition.slot_count, presentation.decomposition.expand() == presentation.target


def is_prime(value: int) -> bool:
    value = _size(value)
    if value < 2:
        return False
    divisor = 2
    while divisor * divisor <= value:
        if value % divisor == 0:
            return False
        divisor += 1
    return True


def main() -> None:
    print("operad DP: explicit field/locus/source/target/operation provenance")
    # Keep the executable report deliberately small; larger cached bounds do
    # not require materializing their dense coefficient presentations here.
    for size in range(2, 9):
        registered = bound_record(size)
        built = built_record(size)
        require(built["coefficientwise_verified"] is True,
                f"built operad record {size} lost verification")
        exponent = math.log(registered.cost) / math.log(size)
        print(
            f"N={size:2d} bound={registered.cost:4d} "
            f"source={registered.source_kind:10s} built={built['cost']:4d} "
            f"log_N={exponent:.4f} operation={registered.provenance.operation}"
        )
    print("operad DP provenance gates pass; topology/completeness not claimed")


if __name__ == "__main__":
    main()


__all__ = [
    "OPERAD_DP_SCOPE", "OperadBoundRecord", "OperadDPError",
    "OperationProvenance", "RANK_LIT", "bound", "bound_record", "build_algo",
    "build_presentation", "built_rank", "built_record", "is_prime", "verify",
]
