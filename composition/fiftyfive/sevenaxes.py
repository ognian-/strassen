"""Conic incidence, missing projections and support tests for X(5,10) over Q."""

from collections import Counter
from itertools import combinations as choose
from itertools import permutations
from math import comb

import sympy as sp

from . import _axispoints as pt


def sign(x, y):
    return 1 - 2 * ((x & y).bit_count() % 2)


def shadows():
    a, b, c = sp.symbols("a b c")
    output = []
    for j in (1, 3, 7):
        X = [
            (sign(x, 1) - a, sign(x, 2) - b, sign(x, 4) - c)
            for x in range(1, 8)
            if x != j
        ]
        V = sp.Matrix([[r * r, s * s, t * t, r * s, s * t, r * t] for r, s, t in X])
        output.append(str(sp.factor(V.det(method="domain-ge"))))
    return output


def det4(v):
    a, b, c, d = v

    def minors(u, w):
        return [u[i] * w[j] - u[j] * w[i] for i, j in choose(range(4), 2)]

    return pt.dot(minors(a, b), pt.dual(minors(c, d)))


def spans(V, ids):
    R = {sum(c) for c in choose(ids, 4) if det4([V[x.bit_length() - 1] for x in c])}
    M = {sum(c) for c in choose(ids, 5) if any(sum(c) ^ x in R for x in c)}
    N = {sum(c) for c in choose(ids, 6) if any(sum(c) ^ x in M for x in c)}
    return R, M, N


def low(G, S):
    R, M, N = S
    b = sum(G)
    if not any((b ^ x) in N for x in G):
        return "low"
    if not all((b ^ x) in N for x in G):
        return "zero"
    D = [x | y for x, y in choose(G, 2) if b ^ x ^ y not in M]
    if len(D) > 3 or (len(D) == 3 and (D[0] | D[1] | D[2]).bit_count() != 3):
        return "ties"
    if any(
        b ^ i ^ j ^ l not in R and all(t & (i | j | l) != t for t in D)
        for i, j, l in choose(G, 3)
    ):
        return "triple"
    return ""


def normalize(B, p):
    def one(j):
        b = [0] + [(j >> i) & 1 for i in range(4)]
        return sum((b[v] ^ b[p[0]]) << i for i, v in enumerate(p[1:]))

    return tuple(sorted(map(one, B)))


def fixed():
    V = [[(x >> j) & 1 for j in range(4)] for x in range(16)]
    ids = [1 << i for i in range(1, 16)]
    S = spans(V, ids)
    hist = Counter()
    left = set()
    for G in choose(ids, 7):
        k = low(G, S)
        if k:
            hist[k] += 1
        else:
            left.add(tuple(x.bit_length() - 1 for x in G))
    B = (1, 3, 5, 6, 7, 9, 14)
    assert left == {normalize(B, p) for p in permutations(range(5))}
    P = sp.Matrix(
        [
            [2, 1, -3],
            [-1, -1, 1],
            [-1, -1, 1],
            [1, 0, 0],
            [0, 1, 0],
            [0, 0, 1],
            [0, 0, -1],
        ]
    )
    assert P.rank() == 3 and sp.Matrix([V[j] for j in B]).T * P == sp.zeros(4, 3)
    F = sp.Matrix([[(x & y).bit_count() % 2 for x in B] for y in range(16)]) * P
    edges = []
    for i, j in choose([3, 5, 6, 7, *range(9, 16)], 2):
        if F.row(i) != F.row(j) and F[[i, j], :].rank() == 1:
            edges.append([i, j])
    assert F.row(15) != sp.zeros(1, 3) and len(left) == 15
    return {
        "counts": hist,
        "orbit": len(left),
        "residual": [list(map(int, r)) for r in F.tolist()],
        "edges": edges,
    }


def triples(h, V, R):
    t = []
    for g in choose(range(16), 3):
        if {0, h} <= set(g):
            continue
        m = sum(1 << i for i in g)
        if any((m | 1 << z) in R for z in range(16)):
            continue
        A = sp.Matrix([[1, *V[j]] for j in g])
        if A.col_join(sp.Matrix([[1, 0, 0, 0, 0]])).rank() == 3:
            u = A.T.gauss_jordan_solve(sp.Matrix([1, 0, 0, 0, 0]))[0]
            assert all(u)
            t.append((m, g, u))
    return t


def ratio(k):
    h = sum(1 << j for j in range(4 - k, 4))
    V = [[int(x >> j & 1) + int(h >> j & 1) for j in range(4)] for x in range(16)]
    ids = [1 << j for j in range(16)]
    S = spans(V, ids)
    T = triples(h, V, S[0])
    Z = Counter()
    traces = []
    for G in choose(ids, 7):
        b = sum(G)
        U = [t for t in T if not t[0] & b]
        L = [
            (a, v, c)
            for a, v, c in choose(U, 3)
            if (a[0] | v[0] | c[0]).bit_count() == 9
        ]
        has_pair = not (b & (1 | 1 << h)) and any(not t[0] & (1 | 1 << h) for t in U)
        if not L and not has_pair:
            continue
        value = low(G, S)
        if value:
            Z[value] += 1
            continue
        B = [x.bit_length() - 1 for x in G]
        H = sp.Matrix.hstack(*sp.Matrix([V[j] for j in B]).T.nullspace())
        W = sp.Matrix(
            [[a * a, v * v, c * c, a * v, v * c, a * c] for a, v, c in H.tolist()]
        )
        if W.rank() > 5:
            Z["no_quadric"] += 1
            continue
        assert L and not has_pair
        Z["pair_test"] += 1
        for groups in L:
            P = sp.zeros(16, 6)
            for i, x in enumerate(B):
                P[x, :3] = H[i, :]
            for i, (_, t, w) in enumerate(groups):
                for j, x in enumerate(t):
                    P[x, i + 3] = w[j]
            F = sp.Matrix([[sign(j, x) for x in range(16)] for j in range(16)]) * P
            assert all(
                F.row(y) == (1 + 2 * int((h & y) > 0)) * F.row(0)
                for y in (0, 1, 2, 4, 8)
            )
            J = sorted(set(range(16)) - {0, 1, 2, 4, 8})
            gaps = [
                F[[i, j, 0], :].rank() - F[[i, j], :].rank() for i, j in choose(J, 2)
            ]
            assert set(gaps) == {1}
            traces.append([B, [list(x[1]) for x in groups], len(gaps)])
    return {"triples": len(T), "counts": Z, "tested": traces}


def run(times, inputs):
    hist = Counter()
    sizes = Counter()
    for B, m in pt.orbits():
        v = pt.check(B)
        hist[v] += 1
        sizes[v] += m
        if v == "rank2":
            assert B == [1, 2, 3, 8, 9, 10, 11]
    assert sum(sizes.values()) == comb(15, 7)
    return {
        "four": {"orbits": hist, "supports": sizes},
        "quadratic": shadows(),
        "five": fixed(),
        "unequal": [ratio(k) for k in range(1, 5)],
    }
