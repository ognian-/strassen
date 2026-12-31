"""Four rational sites can read a quadratic product from two more CZ copies."""

import json
from fractions import Fraction
from itertools import product

from .pentagon import Golden, H, phi

REQUIRES = ("pentagon",)


def build(P, Q):
    def legs(L):
        return ([[w * x, w * y] for w, x, y in L], [[x, y] for w, x, y in L])

    return (*legs(P), *legs(Q))


def coefficients(maps):
    A, B, C, D = maps
    return [
        sum(
            H(x, y) * A[x][i] * B[x][j] * C[y][k] * D[y][l]
            for x in range(len(A))
            for y in range(len(C))
        )
        for i, j, k, l in product(range(2), repeat=4)
    ]


def check(maps, moments):
    values = coefficients(maps)
    assert all(v == moments[i.bit_count()] for i, v in enumerate(values))
    return moments


def quadratic(d):
    r = 2 if d == -1 else 1
    t = Fraction(2 * d * r, d - r * r)
    alpha = d * d / (2 * t * t)
    beta = Fraction(d * (d - r * r), d + r * r) * (1 - d / (t * t))
    q = Fraction(1, r * r - d)
    return build(
        [(0, 0, 0), (alpha, 1, -t), (beta, 1, 0), (alpha, 1, t)],
        [(1, 0, 1), (-Fraction(1, d), 1, 0), (q, 1, r), (q, 1, -r)],
    )


def four():
    return build(
        [(1, 0, 1), (1, 1, -1), (1, 1, 0), (-1, 1, 1)],
        [(2, 1, 0), (-2, 0, 1), (-1, 1, 1), (-1, 1, -1)],
    )


def two():
    P = [(0, 0, 0)] * 8
    for i, (x, a, b) in enumerate([(0, 1, 0), (4, 0, 1), (3, 1, 1)]):
        P[x] = (1, a, b)
        P[x ^ (1 << i)] = (-1, a, b)
    return build(
        P,
        [
            (0, 0, 0),
            (-1, 0, 1),
            (1, 0, 1),
            (0, 0, 0),
            (2, 0, 1),
            (1, 1, -1),
            (-1, 1, 0),
            (0, 0, 0),
        ],
    )


def root():
    L = four()

    def apply(t, f, x):
        z = t * x
        return z.a * f[0] + z.b * f[1]

    units = [-phi, Golden(1), phi * phi, Golden(1)]
    tables = []
    for i, (t, A) in enumerate(zip(units, L, strict=True)):
        table = [[apply(t, f, z) for z in [Golden(1), 2 * phi - 1]] for f in A]
        if i == 2:
            assert all(x % 2 == 0 for r in table for x in r)
            table = [[x // 2 for x in r] for r in table]
        tables.append(table)
    return tables


def unit():
    P = [(0, 0, 0)] * 8
    for i, (x, a, b) in enumerate([(2, 1, 0), (4, 0, 1), (1, 1, 1)]):
        P[x] = (1, a, b)
        P[x ^ (1 << i)] = (-1, a, b)
    P[0] = (1, 1, 1)
    return build(
        P,
        [
            (-2, 0, 1),
            (2, 1, 0),
            (6, 0, 1),
            (1, 1, 1),
            (0, 0, 0),
            (-1, 1, 1),
            (-1, 1, -1),
            (-2, 0, 1),
        ],
    )


def compose(maps, data, price):
    legs = []
    for coeff, M in zip(maps, data, strict=True):
        legs.append(
            [
                [
                    sum(x * y for x, y in zip(f, z, strict=True))
                    for z in row
                    for f in coeff
                ]
                for row in M
            ]
        )
    A, B, C, D = legs
    N = len(A[0])

    def entries(X, Y):
        return [
            [(i, j, x * y) for i, x in enumerate(r) for j, y in enumerate(s) if x * y]
            for r, s in zip(zip(*X), zip(*Y), strict=True)
        ]

    left, right = entries(A, B), entries(C, D)
    out = [0] * 2401
    for x, X in enumerate(left):
        for y, Y in enumerate(right):
            h = H(x, y)
            for i, j, v in X:
                for k, l, w in Y:
                    out[343 * i + 49 * j + 7 * k + l] += h * v * w
    assert out == [
        int(i == j and k == l) * price * 5 for i, j, k, l in product(range(7), repeat=4)
    ]
    return [
        N,
        price * 5,
        sum(bool(e) for e in out),
        [sum(bool(x) for r in M for x in r) for M in legs],
    ]


def run(times=None, inputs=None):
    data = json.loads((inputs / "pentagon.json").read_text())["maps"]
    rational = []
    for d in (-19, -5, -2, -1, 2, 3, 5, 7, 10, 13):
        check(quadratic(d), [1, 0, d, 0, d * d])
        rational.append(d)
    f, t = four(), two()
    first = check(f, [4, -4, 0, -4, -4])
    second = check(t, [2, 0, 2, 2, 4])
    square = [check(root(), [2, 2, 10, 10, 50]), check(unit(), [1, 1, 5, 5, 25])]
    assert (phi * phi * phi) == Golden(1, 2)
    return {
        "rational": rational,
        "golden": [first, second],
        "maps": [f, t],
        "square": square,
        "integral": [compose(f, data, 4), compose(t, data, 2)],
    }
