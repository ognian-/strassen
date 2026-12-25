"""Observed three-pair readings. Translated centre at the all-positive signs."""

from collections import Counter
from functools import cache
from itertools import combinations, product

import sympy as sp

from .moments import signs, types


def patterns(t=()):
    if len(t) == 3:
        yield t
        return
    if 0 not in t:
        yield from patterns(t + (0,))
    k = max([1, *map(abs, t)]) + 1
    for i in range(2, k):
        for j in (i, -i):
            yield from patterns(t + (j,))
    yield from patterns(t + (k,))


def vectors(rel, t):
    return [
        tuple(x[2 * i] * (1 if x[2 * i] == x[2 * i + 1] else t[i]) for i in range(3))
        for x in signs(rel)
    ]


T = sp.symbols("t u v")


def val(x):
    return sp.Integer(x) if abs(x) <= 1 else (1 if x > 0 else -1) * T[abs(x) - 2]


@cache
def eq(x, y):
    if any((x[i] == x[j]) != (y[i] == y[j]) for i, j in combinations(range(3), 2)):
        return None
    if all(a == b for a, b in zip(x, y)) or all(a == -b for a, b in zip(x, y)):
        return None
    a, b, c = map(val, x)
    d, e, f = map(val, y)
    E = sp.expand((a - b) * (d - f) - (a - c) * (d - e))
    if E:
        if all(isbad(f) for f, k in sp.factor_list(E)[1]):
            return None
        if E.could_extract_minus_sign():
            E = -E
    return E


@cache
def isbad(f):
    A = tuple(map(sp.Integer, (-1, 0, 1))) + T
    return any(
        f == x - y or f == y - x or f == x + y or f == -x - y
        for x, y in combinations(A, 2)
    )


def jobs(r, t, n):
    A = vectors(r, t)
    S = [x for x in A if len(set(x)) > 1]
    z = 16 - len(S)
    edges = {}
    for i, j in combinations(range(len(S)), 2):
        v = eq(S[i], S[j])
        if v is not None:
            edges[i, j] = v

    def rec(J, k, E=(), M=()):
        if not k:
            yield frozenset(a for a in E if a), M
            return
        if len(J) < 2 * k:
            return
        i, *q = J
        yield from rec(q, k, E, M)
        known = set()
        for j in q:
            if (i, j) not in edges or S[j] in known:
                continue
            known.add(S[j])
            yield from rec(
                [a for a in q if a != j], k - 1, (*E, edges[i, j]), (*M, i * 16 + j)
            )

    return z, rec(list(range(len(S))), n)


def count4(P):
    C = Counter()
    for t in product((1, -1), repeat=len(P)):
        F = [
            tuple(
                (-1) ** ((u & y).bit_count())
                * (s if ((u ^ v) & y).bit_count() % 2 else 3)
                for (u, v), s in zip(P, t)
            )
            for y in range(16)
        ]
        g = [0] * 16
        for i, j in combinations(range(1, 16), 2):
            u, v = F[i], F[j]
            if len(set(u)) == 1 or len(set(v)) == 1:
                continue
            k = next((k for k in range(1, len(P)) if u[0] * v[k] != u[k] * v[0]), None)
            if k is None:
                continue
            d = u[0] * v[k] - u[k] * v[0]
            a, b = v[k] - v[0], u[0] - u[k]
            if a * b and all(a * x + b * y == d for x, y in zip(u, v)):
                g[i] |= 1 << j

        @cache
        def rec(M, g=tuple(g)):
            if not M:
                return 0
            x = M & -M
            n = M ^ x
            e = n & g[x.bit_length() - 1]
            return max(
                [rec(n)] + [1 + rec(n ^ (1 << k)) for k in range(16) if e >> k & 1]
            )

        C[rec(65534)] += 1
    return C


@cache
def decision(E):
    assert E
    G = sp.groebner(sorted(E, key=str), *T, domain=sp.QQ)
    if G.contains(sp.Integer(1)):
        return "unit"
    for t in (p.as_expr() for p in G.polys):
        if all(isbad(f) for f, k in sp.factor_list(t)[1]):
            return "collision"
        if len(t.free_symbols) == 1 and not sp.ground_roots(t):
            return "irrational"
    t = T[0]
    assert G.contains((9 * t * t - 1) * (t * t - 1))
    return "thirds"


def run(times, inputs):
    result = []
    for r in types("222"):
        if len(r) != 1:
            continue
        tests = []
        for t in patterns():
            z, tasks = jobs(r, t, 6)
            C = Counter()
            for E, M in tasks:
                status = decision(E)
                if status == "thirds":
                    assert r == (63,) and z == 1 and {abs(j) for j in t} == {2}
                C[status] += 1
            if C:
                tests.append([t, z, C])
        result.append([r, tests])
    P = ((0, 1), (4, 6), (8, 11))
    return {"observed": result, "triples": count4(P), "four": count4((*P, (2, 3)))}
