"""Exact integer lifts of specified binary supports, including repeated slots."""
from __future__ import annotations

from itertools import product
from math import prod
from typing import Iterable

from .geometry import Atom, Recipe, Shape, check_shape, evaluate, indices

Vector = tuple[int, ...]
Signed = tuple[Vector, Vector, Vector]


def support(term: Signed) -> Atom:
    return tuple(sum(1 << i for i, x in enumerate(v) if x) for v in term)


def coefficients(shape: Shape, terms: Iterable[Signed]) -> Vector:
    """Full integer replay in Brent order, including all unwanted cells."""
    check_shape(shape)
    result = [0] * prod(shape)
    for term in terms:
        if tuple(map(len, term)) != shape:
            raise ValueError("term has wrong dimensions")
        if any(type(x) is not int or abs(x) > 1 for row in term for x in row):
            raise ValueError("requires signed unit coefficients")
        if not all(map(any, term)):
            raise ValueError("zero factor")
        a, b, c = term
        for i, j, k in product(*map(indices, support(term))):
            result[(i*shape[1]+j)*shape[2]+k] += a[i]*b[j]*c[k]
    return tuple(result)


def binary(target: Vector) -> int:
    return sum(1 << i for i, x in enumerate(target) if x % 2)


def _reduce(row: int, pivots: dict[int, int]) -> int:
    """Bit zero is the constant. All higher bits are sign variables."""
    while row > 1:
        pivot = row.bit_length() - 1
        if pivot not in pivots:
            break
        row ^= pivots[pivot]
    return row


def _solve(equations, pivots):
    # For each cell, t contributions with sum y require exactly (t-y)/2
    # negatives. Forced signs add linear equations on factor signs. Split
    # one remaining parity only when no cardinality constraint is forced.
    while True:
        changed = False
        split = None
        for rows, needed in equations:
            unknown = []
            for row in rows:
                value = _reduce(row, pivots)
                if value < 2:
                    needed -= value
                else:
                    unknown.append(value)
            if not 0 <= needed <= len(unknown):
                return None
            if not unknown:
                continue
            if needed in (0, len(unknown)):
                for value in unknown:
                    row = _reduce(value ^ int(needed > 0), pivots)
                    if row == 1:
                        return None
                    if row:
                        pivots[row.bit_length() - 1] = row
                        changed = True
            elif split is None:
                split = unknown[0]
        if not changed:
            break
    if split is not None:
        for sign in (0, 1):
            solution = _solve(equations, pivots | {split.bit_length()-1: split ^ sign})
            if solution is not None:
                return solution
        return None

    assignment = 1  # constant bit
    for pivot, row in sorted(pivots.items()):
        if (row & assignment).bit_count() % 2:
            assignment |= 1 << pivot
    return assignment


def lift(shape: Shape, recipe: Recipe, target: Vector) -> tuple[Signed, ...] | None:
    """Find one ±1 factorization on these exact supports, or exclude this lift."""
    if len(target) != prod(shape) or any(type(x) is not int for x in target):
        raise ValueError("invalid integer target")
    if evaluate(shape, recipe) != binary(target):
        return None
    labels = []
    cells = {}
    next_bit = 1
    for atom in recipe:
        factors = []
        for mask in atom:
            row = {}
            for i in indices(mask):
                row[i] = 1 << next_bit
                next_bit += 1
            factors.append(row)
        labels.append(factors)
        a, b, c = factors
        for i, j, k in product(a, b, c):
            cell = (i*shape[1]+j)*shape[2]+k
            cells.setdefault(cell, []).append(a[i] ^ b[j] ^ c[k])
    if any(x and i not in cells for i, x in enumerate(target)):
        return None
    equations = [(rows, (len(rows)-target[i])//2) for i, rows in cells.items()]
    assignment = _solve(equations, {})
    if assignment is None:
        return None
    terms = tuple(tuple(tuple(0 if i not in row else -1 if assignment & row[i] else 1
                              for i in range(d))
                        for d, row in zip(shape, factors))
                  for factors in labels)
    if coefficients(shape, terms) != target:
        raise ArithmeticError("signed reconstruction failed")
    return terms
