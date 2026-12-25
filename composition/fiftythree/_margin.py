"""Exact response constraints in three edit variables and two interval endpoints."""

from fractions import Fraction as Q
from functools import cache
from itertools import pairwise, product

import z3 as z

from ._phase import digits, table

x, y, v, h, m, r, t, s, e, f = z.Reals("x y v h m r t s e f")
X = (x, y, v, h, m, r + t + s)
fees = [r >= x, r >= -x, t >= y, t >= -y, s >= v, s >= -v]


@cache
def slopes():
    S, L, _T = table()
    D = {}
    for i, j, k in product([0, 2, 3, 11], repeat=3):
        values = [L[i], L[j], L[k]]
        rates = (-values.count(L[2]), values.count(L[11]))
        for reads in range(4):
            c = (1 + 256 * reads) * S + sum(values)
            assert D.setdefault(c, rates) == rates
    A = [
        Q(b - a, S * u)
        for a, b in pairwise(sorted(D))
        if (u := sum(max(x - y, 0) for x, y in zip(D[a], D[b]))) > 0
    ]
    assert min(A) > 10
    return D, min(A)


@cache
def form(k, c):
    a, b, d = digits(k)
    j, l = slopes()[0][c]
    return z.simplify(c + a * x + b * y + d * v - h + j * e + l * f)


def constraints(A, B):
    return [z.Or(*(form(k, c) >= m for k, c in t)) for t in A] + [
        z.Or(*(z.And(*(form(k, c) <= 0 for k, c in t)) for t in B))
    ]


def getq(a):
    if z.is_int_value(a):
        return Q(a.as_long())
    return Q(a.numerator_as_long(), a.denominator_as_long())


def gain(A, B, X):
    def value(G):
        return min(
            max(c + sum(w * y for w, y in zip(digits(k), X)) for k, c in row)
            for row in G
        )

    return value(A) - value(B)


def ranges(S):
    return [e >= 0, e <= 10 * S, f >= 0, f <= 10 * S, m > 0]


def segments(S):
    L = table()[1]
    u = L[2] - e
    w = L[11] + f
    a, b = 4096 * S - w, 4608 * S - u
    K = a + b
    H = 4096 * S - K
    L2 = a + 768 * S
    g = 4096 * S - L2
    J = u - 256 * S
    M = K - 1024 * S
    return [
        (3584 * S - w, (5, 7, 10), (m, -512 * S - m, -512 * S - m, 8449 * S - m)),
        (3584 * S - u, (1, 4, 5), (m + 512 * S, m + 512 * S, m, 8961 * S)),
        (4096 * S - u, (4, 8, 16), (u - 4096 * S, m, m + 512 * S, 4865 * S + u)),
        (M, (1, 4, 5), (m + 512 * S, m + 512 * S, m, 8961 * S)),
        (H, (2, 4, 5), (b - 512 * S + m, a + 512 * S + m, 0, 8961 * S)),
        (g, (2, 4, 5), (0, 4096 * S, m, 8961 * S)),
        (J, (2, 4, 5), (0, L2 + m, m, 8961 * S)),
        (w - 256 * S, (4, 5, 14), (L2 + m, m, m - J, 8961 * S)),
        (
            2 * w - 3328 * S,
            (4, 5, 17),
            (2688 * S + m / 2, 1664 * S + m / 2, 2176 * S + m / 2 - w, 8961 * S),
        ),
        (u, (4, 5, 17), (4352 * S + m - w, w, 2176 * S + m / 2 - w, 8961 * S)),
        (w, (4, 5, 17), (4352 * S + m - w, w, 4096 * S + m - 2 * w, 8961 * S)),
        (
            3456 * S,
            (2, 4, 12),
            (
                -u + (6912 * S - 2 * m) / 3,
                -512 * S - m,
                -(2 * m + 4608 * S) / 3,
                7937 * S - 2 * m,
            ),
        ),
        (3584 * S, (2, 4, 12), (-u, -512 * S - m, 3072 * S - 2 * m, 7937 * S - 2 * m)),
        (
            None,
            (3, 7, 13),
            (
                m + 2 * u - 3584 * S,
                m + u - 3584 * S,
                m + 2 * u - 3584 * S,
                4865 * S + 2 * u,
            ),
        ),
    ]


def cases(S):
    past = z.BoolVal(True)
    for stop, q, edits in segments(S):
        domain = z.And(past, m <= stop) if stop is not None else past
        yield domain, q, edits
        if stop is not None:
            past = z.And(past, m > stop)
