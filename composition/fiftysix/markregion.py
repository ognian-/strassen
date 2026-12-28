"""Exact two-price neighborhoods from integer slopes at tied serial bills."""

from functools import cmp_to_key
from math import gcd

from ..fiftyfour._trinity import Triple
from ..fiftythree._serial import graph


def bounds(n):
    states = []
    G, R = graph(n, True)
    for f, m, A in G:
        if m >= 0:
            states.append((0, 0))
        else:
            states.append(
                tuple(
                    max(
                        states[j][k] + (int(a == 2), int(r >= 0))[k]
                        for a, L in A
                        for j, r in L
                    )
                    for k in range(2)
                )
            )
    return states[R[-1]]


def rays(M, N):
    top = [
        (x, y)
        for x in range(-N, N + 1)
        for y in range(M + 1)
        if gcd(x, y) == 1 and (y or x > 0)
    ]
    top.sort(key=cmp_to_key(lambda a, b: a[1] * b[0] - a[0] * b[1]))
    return top + [(-x, -y) for x, y in top]


def evaluate(x, y, M, N):
    s = M * abs(x) + N * abs(y) or 1
    T = Triple((65 * s + x, 42 * s, 48 * s), 3 * s + y, 4 * s, True)
    rows = [T.solve((2, 1, 1), renew) for renew in (False, True)]
    T.layer.cache_clear()
    T.one.cache_clear()
    return s, rows[0] + rows[1]


def run(times, inputs):
    M, N = [x + 2 * y for x, y in zip(bounds(2), bounds(1), strict=True)]
    V = rays(M, N)
    centre = evaluate(0, 0, M, N)[1]
    obs = []
    extrema = [[], []]
    for x, y in V:
        s, a = evaluate(x, y, M, N)
        b = [r - s * k for r, k in zip(a, centre, strict=True)]
        obs.append(b)
        for k in range(2):
            h, r, l, v = a[4 * k : 4 * k + 4]
            extrema[k].append((r + l - h - v, 4 * s, x, y))
    pieces = []
    for j, (x, y) in enumerate(V):
        k = (j + 1) % len(V)
        a, b = V[k]
        d = x * b - y * a
        assert d > 0
        lines = []
        for u, v in zip(obs[j], obs[k], strict=True):
            i = (b * u - y * v) // d
            h = (x * v - a * u) // d
            assert (
                0 <= i <= M
                and 0 <= h <= N
                and x * i + y * h == u
                and a * i + b * h == v
            )
            lines.append([i, h])
        if pieces and pieces[-1][-1] == lines:
            pieces[-1][1] = V[k]
        else:
            pieces.append([V[j], V[k], lines])

    def comp(a, b):
        return a[0] * b[1] - b[0] * a[1]

    return {
        "slope ceilings": [M, N],
        "ray count": len(V),
        "quarter bills": centre,
        "cones": pieces,
        "interaction bounds": [
            [min(X, key=cmp_to_key(comp)), max(X, key=cmp_to_key(comp))]
            for X in extrema
        ],
    }
