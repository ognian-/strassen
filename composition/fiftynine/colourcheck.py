"""Independent exact Laurent and skein calculations on the short braid diagrams."""

import json
from collections import Counter
from itertools import product
from math import gcd

from ._edge import I, smith, tr
from .closures import colors, matrix

REQUIRES = ("closures",)


def shift(P, k=0, v=1):
    return {i + k: v * x for i, x in P.items() if x}


def add(P, Q):
    return {
        i: P.get(i, 0) + Q.get(i, 0)
        for i in P.keys() | Q.keys()
        if P.get(i, 0) + Q.get(i, 0)
    }


def laurent(s):
    # Right multiplication of a row by the reduced Burau generators and inverses.
    def row(x, y):
        for c in s:
            if c == "a":
                x, y = shift(x, 1, -1), add(x, y)
            if c == "A":
                x, y = shift(x, -1, -1), add(shift(x, -1), y)
            if c == "b":
                x, y = add(x, shift(y, 1)), shift(y, 1, -1)
            if c == "B":
                x, y = add(x, y), shift(y, -1, -1)
        return x, y

    a, _b = row({0: 1}, {})
    _c, d = row({}, {0: 1})
    w = sum(1 if k.islower() else -1 for k in s)
    assert w % 2 == 0
    t = add(a, d)
    assert sum(v * (-1 if i % 2 else 1) for i, v in t.items()) == tr(matrix(s))
    # Divide det(I-P) by 1+t+t^2. The closure must be a knot.
    P = add(add({0: 1}, {w: 1}), shift(t, 0, -1))
    u = min(P)
    D = {}
    while P:
        d = max(P) - 2
        assert d >= u
        D[d] = P[d + 2]
        P = add(P, {d + i: -D[d] for i in range(3)})
    assert sum(D.values()) in (1, -1)
    J = shift(add(t, {-1: 1, 1: 1}), w // 2)
    return w, sorted(t.items()), sorted(D.items()), sorted(J.items())


def skein(s):
    # Hecke basis indexed by permutations. Quadratic rule T^2 = zT + 1.
    C = {((0, 1, 2), 0): 1}
    for c in s:
        i = int(c.lower() == "b")
        D = Counter()
        for (u, n), v in C.items():
            ascent = u[i] < u[i + 1]
            perm = list(u)
            perm[i], perm[i + 1] = perm[i + 1], perm[i]
            D[tuple(perm), n] += v
            if ascent != c.islower():
                D[u, n + 1] += (-1 if ascent else 1) * v
        C = {pair: v for pair, v in D.items() if v}
    result = Counter()
    for (u, n), v in C.items():
        d = sum(x > y for i, x in enumerate(u) for y in u[i + 1 :])
        if d == 3:
            result[1, n] += v
            result[2, n + 1] += v
        else:
            result[d, n] += v
    return sorted((k, n, w) for (k, n), w in result.items() if w)


def quartet():
    X = "bbbbAbbbbAAb"
    U = [X * 2, "A", X, "aa"]
    for i, j in product((0, 1), repeat=2):
        Y = "".join(U[::-1] if i else U)
        V = [Y * 4, "AAAAAA", Y, "A"]
        yield "".join(V[::-1] if j else V)


def family(words, primes):
    readings = []
    for i, w in enumerate(words):
        P = matrix(w)
        assert P != I and tr(P) % 2
        g, d = smith(P)
        counts = [p * gcd(p, g) * gcd(p, d) for p in primes]
        if i == 0:
            L = laurent(w)
            K = skein(w)
        else:
            assert L == laurent(w) and K == skein(w)
        assert abs(sum(v * (-1 if j % 2 else 1) for j, v in L[2])) == g * d
        readings.append([w, g, d, counts])
    assert len({tuple(t[-1]) for t in readings}) == len(readings)
    return {
        "readings": readings,
        "writhe": L[0],
        "trace": L[1],
        "alexander": L[2],
        "jones": L[3],
        "skein": K,
    }


def run(times=None, inputs=None):
    records = json.loads((inputs / "closures.json").read_text())
    short = [family([q["word"] for q in r["check"]], [7]) for r in records["costs"]]
    larger = family(list(quartet()), [7, 11])
    # The direct colour count is intentionally independent of the two-matrix reduction.
    for p, w in zip((7, 11), larger["readings"][:2], strict=True):
        assert colors(w[0], p) == p * gcd(p, w[1]) * gcd(p, w[2])
    return {"short": short, "quartet": larger}
