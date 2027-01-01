"""Mellin observations, Walsh channels and erasure tariffs on the 33 orbit."""

import itertools as it
import math
from collections import Counter

from sympy import ZZ, Matrix, Poly, symbols
from sympy.matrices.normalforms import smith_normal_form

from ._write import emit

A = (19, 7, 13, 10, 28, 22)
REPS = (2, 5, 1, 7)
SQUARES = {i * i % 11 for i in range(1, 11)}
PAL = tuple(range(11))


def period(t):
    x = symbols("x")
    return Poly(math.prod(x + 33 - v * t % 33 for v in A), x)


def walsh():
    P = [period(t) for t in REPS]
    excess = [[int(t) for t in (p - P[1]).all_coeffs()] for p in P if p != P[1]]
    assert min(min(row) for row in excess) > 0
    denominators = []
    matrix = []
    a = [1, 1, -1, -1]
    for m in range(7):
        denominators.append(a)
        M = math.lcm(*a)
        matrix.append([M // v for v in a])
        a = [v * int(p(33 * m)) for v, p in zip(a, P, strict=True)]
    assert matrix[1][1] > sum(abs(t) for i, t in enumerate(matrix[1]) if i != 1)
    w = Matrix([[1, 1, 1, 1], [1, 1, -1, -1], [1, -1, 1, -1], [1, -1, -1, 1]])
    dets = {
        "".join(map(str, c)): int(Matrix([matrix[k] for k in c]).det())
        for c in it.combinations(range(len(matrix)), 4)
    }
    assert all(dets.values())
    return {
        "gaps": excess,
        "denominators": denominators,
        "fourier": [[int(v) for v in row] for row in (Matrix(matrix) * w).tolist()],
        "minors": dets,
    }


def matrix(S):
    rows = [[1] * 11]
    for j in S:
        rows.append([int(i == j) for i in PAL])
        rows.append([int((i - j) % 11 in SQUARES) for i in PAL])
    return Matrix(rows)


def classify():
    records = []
    good = set()
    covered = set()
    for x in it.combinations(PAL, 5):
        if x in covered:
            continue
        orbit = {
            tuple(sorted((m * i + a) % 11 for i in x))
            for m in range(1, 11)
            for a in PAL
        }
        assert orbit.isdisjoint(covered)
        covered.update(orbit)
        smith = [
            abs(int(t))
            for t in smith_normal_form(matrix(x), domain=ZZ).diagonal()
            if abs(t) != 1
        ]
        records.append([x, len(orbit), smith])
        if not smith:
            good.update(orbit)
    assert len(covered) == 462 and len(good) == 165
    return records, good


def losses(good):
    upward = Counter(
        sum(tuple(sorted((*a, j))) in good for j in PAL if j not in a)
        for a in it.combinations(PAL, 4)
    )
    downward = Counter(
        sum(b in good for b in it.combinations(a, 5)) for a in it.combinations(PAL, 6)
    )
    assert min(downward) > 0 and max(downward) < 6 and max(upward) <= 5

    def cost(n):
        q, r = divmod(n, 11)
        return 5 * q + min(r, 4 if r == 5 else 5)

    def rational(n):
        q, r = divmod(n, 11)
        return 4 * q + min(r, 4)

    for x in it.combinations_with_replacement(range(4), 11):
        a = x[::-1]
        n = sum(a)
        assert sum(a[:4]) >= rational(n)
        assert max(
            sum(a[1:6]), sum(a[:4]) + a[4 + max(upward)], -(-5 * n // 11)
        ) >= cost(n)
    for n in range(34):
        q, r = divmod(n, 11)
        assert max(
            sum(q + int(i < r) for i in b)
            for b in it.combinations(PAL, 5)
            if b not in good
        ) == cost(n)
    budgets = [
        [
            k,
            *[
                next((n for n in range(34) if n - f(n) > k), None)
                for f in (rational, cost)
            ],
        ]
        for k in range(22)
    ]
    return {"up": upward, "down": downward, "losses": budgets}


def run():
    records, good = classify()
    return {"residues": walsh(), "orbit": records, "protection": losses(good)}


if __name__ == "__main__":
    emit(run)
