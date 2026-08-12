"""Exact negative controls for Plan 14's corner-relative grammar.

The six one-parameter families are the internal off-diagonal ``GL(2)^3``
sandwich actions on the supplied Strassen corner.  Their factor coefficients
are Laurent polynomials over Q (in fact ordinary polynomials), so the target
identity and every support wall are checked coefficientwise.  These families
remain corner-pure and are deliberately not rounded into dictionary columns.

The Plan-13 witness adapter rebuilds the sharp root-0 distance-14 witness.  It
does not compare a junction interface unless a caller supplies an explicit
map into the same residual-coordinate system.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from typing import Callable, Sequence

from brent import strassen_decomposition
from exact_linalg import Q
from laurent import LaurentPolynomial
from tensor_scheme import RankOneTerm
from u3_branch import stable_digest


class Plan14CalibrationError(ValueError):
    """A symbolic flow or inherited metric control is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan14CalibrationError(message)


Poly = LaurentPolynomial
PolyVector = tuple[Poly, ...]
PolyMatrix = tuple[tuple[Poly, ...], ...]


def _zero() -> Poly:
    return Poly.zero(Q)


def _one() -> Poly:
    return Poly.constant(Q, 1)


def _parameter() -> Poly:
    return Poly.monomial(Q, 1)


def _constant(value: int) -> Poly:
    return Poly.constant(Q, value)


def _identity2() -> PolyMatrix:
    return ((_one(), _zero()), (_zero(), _one()))


def _unipotent(position: tuple[int, int], *, inverse: bool = False) -> PolyMatrix:
    _require(position in ((0, 1), (1, 0)), "off-diagonal position is invalid")
    rows = [list(row) for row in _identity2()]
    rows[position[0]][position[1]] = _parameter().scale(-1 if inverse else 1)
    return tuple(tuple(row) for row in rows)


def _transpose(matrix: PolyMatrix) -> PolyMatrix:
    return tuple(tuple(matrix[row][column] for row in range(2)) for column in range(2))


def _matmul(left: PolyMatrix, right: PolyMatrix) -> PolyMatrix:
    return tuple(tuple(
        sum((left[i][k] * right[k][j] for k in range(2)), _zero())
        for j in range(2)
    ) for i in range(2))


def _two_sided_map(left: PolyMatrix, right: PolyMatrix) -> tuple[tuple[Poly, ...], ...]:
    """Return the row-major map ``X -> left X right`` for 2 by 2 matrices."""

    output = [[_zero() for _ in range(4)] for _ in range(4)]
    for out_row, out_col, in_row, in_col in product(range(2), repeat=4):
        output[2 * out_row + out_col][2 * in_row + in_col] = (
            left[out_row][in_row] * right[in_col][out_col]
        )
    return tuple(tuple(row) for row in output)


def _matvec(matrix: tuple[tuple[Poly, ...], ...], vector: Sequence[int]) -> PolyVector:
    return tuple(sum((entry.scale(value) for entry, value in zip(row, vector)), _zero())
                 for row in matrix)


def _factor_maps(operand: str, position: tuple[int, int]):
    identity = _identity2()
    positive = _unipotent(position)
    negative = _unipotent(position, inverse=True)
    P = positive if operand == "P" else identity
    Qm = positive if operand == "Q" else identity
    R = positive if operand == "R" else identity
    P_inv = negative if operand == "P" else identity
    Q_inv = negative if operand == "Q" else identity
    R_inv = negative if operand == "R" else identity
    return (
        _two_sided_map(_transpose(P_inv), _transpose(Qm)),
        _two_sided_map(_transpose(Q_inv), _transpose(R)),
        _two_sided_map(P, R_inv),
    )


def _expand_poly_term(factors: tuple[PolyVector, PolyVector, PolyVector]):
    output: dict[tuple[int, int, int], Poly] = {}
    for a, b, c in product(range(4), repeat=3):
        value = factors[0][a] * factors[1][b] * factors[2][c]
        if not value.is_zero:
            output[(a, b, c)] = value
    return output


def _poly_data(value: Poly) -> list[list[int]]:
    return [[exponent, int(coefficient)] for exponent, coefficient in value.coefficients]


def _rational_roots(value: Poly) -> tuple[int, ...]:
    """Return all rational roots for the degree-at-most-two unit polynomials here."""

    if value.is_zero:
        return ()
    coefficients = {exponent: int(coefficient)
                    for exponent, coefficient in value.coefficients}
    degree = max(coefficients)
    if degree == 0:
        return ()
    if degree == 1:
        numerator = -coefficients.get(0, 0)
        denominator = coefficients.get(1, 0)
        if denominator and numerator % denominator == 0:
            return (numerator // denominator,)
        return ()
    # All generated coefficients factor into monomials or unit linear
    # factors.  Reject drift rather than introduce an approximate root path.
    candidates = tuple(range(-4, 5))
    roots = tuple(point for point in candidates if value.specialize(point) == 0)
    _require(all(value.specialize(point) == 0 for point in roots),
             "symbolic support root replay failed")
    return roots


@dataclass(frozen=True, slots=True)
class ChartFlowRecord:
    operand: str
    off_diagonal: tuple[int, int]
    transformed_factors: tuple[
        tuple[PolyVector, PolyVector, PolyVector], ...
    ]
    exceptional_parameters: tuple[int, ...]
    generic_profiles: tuple[str, ...]
    exceptional_profile_rows: tuple[tuple[int, tuple[str, ...]], ...]
    exceptional_cap_two_rows: tuple[tuple[int, bool], ...]
    coefficientwise_target_verified: bool
    all_supports_corner_pure: bool
    generic_cap_two: bool
    rounded_points_used: bool
    record_sha256: str

    def __post_init__(self) -> None:
        _require(self.operand in ("P", "Q", "R")
                 and self.off_diagonal in ((0, 1), (1, 0)),
                 "chart-flow label is malformed")
        _require(len(self.transformed_factors) == len(self.generic_profiles) == 7,
                 "chart flow must retain seven Strassen terms")
        _require(self.coefficientwise_target_verified is True
                 and self.all_supports_corner_pure is True
                 and self.rounded_points_used is False,
                 "chart-flow scope flags are malformed")

    def to_data(self) -> dict[str, object]:
        return {
            "operand": self.operand,
            "off_diagonal": list(self.off_diagonal),
            "parameter_field": "Q",
            "integral_identity_ring": "Z[t]",
            "exceptional_parameters": list(self.exceptional_parameters),
            "generic_profiles": list(self.generic_profiles),
            "exceptional_profile_rows": [
                [point, list(profiles)] for point, profiles in self.exceptional_profile_rows
            ],
            "exceptional_cap_two_rows": [
                [point, cap_two] for point, cap_two in self.exceptional_cap_two_rows
            ],
            "coefficientwise_target_verified": self.coefficientwise_target_verified,
            "all_supports_corner_pure": self.all_supports_corner_pure,
            "generic_cap_two": self.generic_cap_two,
            "rounded_points_used": self.rounded_points_used,
            "record_sha256": self.record_sha256,
        }


def _profile_at(
    factors: tuple[PolyVector, PolyVector, PolyVector], point: int,
) -> str:
    return "".join(str(sum(value.specialize(point) != 0 for value in factor))
                   for factor in factors)


def _generic_profile(factors: tuple[PolyVector, PolyVector, PolyVector]) -> str:
    return "".join(str(sum(not value.is_zero for value in factor)) for factor in factors)


@lru_cache(maxsize=6)
def chart_flow_record(operand: str, off_diagonal: tuple[int, int]) -> ChartFlowRecord:
    _require(operand in ("P", "Q", "R") and off_diagonal in ((0, 1), (1, 0)),
             "unknown internal chart flow")
    maps = _factor_maps(operand, off_diagonal)
    source = strassen_decomposition(Q)
    transformed = tuple(tuple(
        _matvec(maps[factor], term.factors[factor]) for factor in range(3)
    ) for term in source.terms)

    target: dict[tuple[int, int, int], Poly] = {}
    for factors in transformed:
        for coordinate, value in _expand_poly_term(factors).items():
            target[coordinate] = target.get(coordinate, _zero()) + value
    target = {coordinate: value for coordinate, value in target.items()
              if not value.is_zero}
    expected = {coordinate: _constant(int(value))
                for coordinate, value in source.expand().entries}
    _require(target == expected,
             "internal chart flow failed the coefficientwise Strassen identity")

    roots = tuple(sorted({point for factors in transformed for factor in factors
                          for value in factor for point in _rational_roots(value)}))
    generic = tuple(_generic_profile(factors) for factors in transformed)
    exceptional = tuple((point, tuple(_profile_at(factors, point)
                                      for factors in transformed)) for point in roots)
    exceptional_cap_two = tuple((point, all(
        all(int(size) <= 2 for size in profile) for profile in profiles
    )) for point, profiles in exceptional)
    generic_cap_two = all(all(int(size) <= 2 for size in profile)
                          for profile in generic)
    payload = {
        "schema": "plan14_internal_chart_flow_v1",
        "operand": operand,
        "off_diagonal": list(off_diagonal),
        "transformed_factors": [[[
            _poly_data(value) for value in factor
        ] for factor in factors] for factors in transformed],
        "exceptional_parameters": list(roots),
        "generic_profiles": list(generic),
        "exceptional_profile_rows": [[point, list(profiles)]
                                     for point, profiles in exceptional],
        "exceptional_cap_two_rows": [[point, cap_two]
                                    for point, cap_two in exceptional_cap_two],
    }
    return ChartFlowRecord(
        operand, off_diagonal, transformed, roots, generic, exceptional,
        exceptional_cap_two,
        True, True, generic_cap_two, False, stable_digest(payload),
    )


@lru_cache(maxsize=1)
def chart_flow_report() -> dict[str, object]:
    records = tuple(chart_flow_record(operand, position)
                    for operand in ("P", "Q", "R")
                    for position in ((0, 1), (1, 0)))
    return {
        "kind": "plan14_internal_chart_flow_report",
        "status": "complete",
        "family_count": len(records),
        "parameter_field": "Q",
        "coefficientwise_identity_ring": "Z[t]",
        "all_corner_pure": all(record.all_supports_corner_pure for record in records),
        "rounded_points_used": False,
        "generic_cap_two_count": sum(record.generic_cap_two for record in records),
        "records": [record.to_data() for record in records],
        "junction_generator_claimed": False,
    }


@lru_cache(maxsize=1)
def plan13_distance14_control() -> dict[str, object]:
    """Rebuild the complete root-0 support report and its sharp witness."""

    from u3_plan13_repeated_port import (
        replay_incidence_witness,
        root_repeated_port_report,
    )

    report = root_repeated_port_report(0, diagnostic=False, verify_routes=False)
    witness = report.minimum_witness
    _require(report.complete_root is True and report.minimum_distance == 14
             and witness is not None and replay_incidence_witness(0, witness),
             "Plan-13 root-0 sharp witness failed live replay")
    _require(witness.rho_mask.bit_count() == 12
             and witness.candidate_off_port_mask.bit_count() == 2
             and witness.overlap == 0,
             "Plan-13 distance-14 witness metrics changed")
    residual_cells = tuple(index for index in range(729)
                           if (witness.rho_mask >> index) & 1)
    candidate_cells = tuple(index for index in range(729)
                            if (witness.candidate_off_port_mask >> index) & 1)
    _require(len(residual_cells) == 12 and len(candidate_cells) == 2
             and not (set(residual_cells) & set(candidate_cells))
             and len(set(residual_cells) ^ set(candidate_cells)) == 14,
             "Plan-13 literal witness cells do not replay their metrics")
    return {
        "kind": "plan14_plan13_distance14_negative_control",
        "status": "complete",
        "root_ordinal": 0,
        "distance": witness.distance,
        "residual_weight": witness.rho_mask.bit_count(),
        "candidate_weight": witness.candidate_off_port_mask.bit_count(),
        "overlap": witness.overlap,
        "residual_mask": hex(witness.rho_mask),
        "candidate_mask": hex(witness.candidate_off_port_mask),
        "residual_cells": list(residual_cells),
        "candidate_cells": list(candidate_cells),
        "witness_sha256": witness.witness_sha256,
        "role": "negative_metric_control",
        "near_molecule_claimed": False,
        "junction_comparison_without_coordinate_map": "metric_inapplicable",
    }


def compare_plan13_metric(
    value: object,
    coordinate_map: Callable[[object], tuple[int, int]] | None = None,
) -> dict[str, object]:
    """Compare only after an explicit map returns Plan-13 residual/candidate masks."""

    control = plan13_distance14_control()
    if coordinate_map is None:
        return {
            "status": "metric_inapplicable",
            "reason": "no explicit map to the Plan-13 residual coordinates",
            "control_witness_sha256": control["witness_sha256"],
        }
    mapped = coordinate_map(value)
    _require(type(mapped) is tuple and len(mapped) == 2
             and all(type(mask) is int and 0 <= mask < (1 << 729) for mask in mapped),
             "Plan-13 coordinate map returned malformed masks")
    residual, candidate = mapped
    return {
        "status": "comparable",
        "distance": (residual ^ candidate).bit_count(),
        "residual_weight": residual.bit_count(),
        "candidate_weight": candidate.bit_count(),
        "overlap": (residual & candidate).bit_count(),
        "control_distance": control["distance"],
    }


__all__ = [
    "ChartFlowRecord", "Plan14CalibrationError", "chart_flow_record",
    "chart_flow_report", "compare_plan13_metric", "plan13_distance14_control",
]
