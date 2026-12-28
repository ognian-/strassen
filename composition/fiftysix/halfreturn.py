"""Rank-one complementary pairing on equal marks at product 49."""

import itertools as it
from fractions import Fraction as Q
from functools import cache

import sympy as sp

from ._positivehalf import add, annihil, comb, defect, inc, sub
from .twohalves import bad, diff, h, layouts, norm, polynomial, reduce, scalar


def mul(A, B):
    W = [0] * (len(A) + len(B) - 1)
    for i, a in enumerate(A):
        for j, b in enumerate(B):
            W[i + j] += a * b
    return tuple(W)


def val(p, z):
    s = 0
    for t in reversed(p):
        s = s * z + t
    return s


def prune(s, p, bad):
    if not p or not any(p):
        return s
    if s is None:
        return roots(norm(p)) - bad
    return frozenset(t for t in s if not val(p, t))


@cache
def roots(p):
    if not any(p):
        raise ValueError
    x = sp.Symbol("x")
    return frozenset(
        Q(t)
        for t in sp.polys.polytools.ground_roots(
            sum(a * x**i for i, a in enumerate(p)), x
        )
    )


@cache
def cp(L, R):
    out = (0, 0, 0)
    for i, a in L:
        for j, b in R:
            out = add(out, tuple(h(i, j) * t for t in comb(a, b)))
    return out


def anchors(k):
    f = ((2, (1, -1)), (4, (0, -1)))
    g = ((2, (0, 1)), (4, (1, -1))) if k == 1 else ((2, (0, -1)), (6, (-1, 0)))
    return f, g, cp(f, g)


def edge(x, y, k, ranktest):
    P, Z, v = anchors(k)
    forbidden = frozenset({0, 1} | ({Q(1, 2)} if k == 1 else set())) | bad((x, y))
    R = prune(None, polynomial(x, y, k), forbidden)
    if not ranktest or R == frozenset():
        return R
    for u, w in it.product(annihil(x), annihil(y)):
        r = mul(cp(u, Z), cp(P, w))
        t = mul(v, cp(u, w))
        R = prune(R, sub(r, t), forbidden)
        if R == frozenset():
            return R
    return R


def join(a, b):
    if a is None:
        return b
    if b is None:
        return a
    return a & b


def rect(k, ranktest):
    A, _, xx, yy = layouts(k)
    E = {x: {y: r for y in yy if (r := edge(x, y, k, ranktest)) != set()} for x in xx}

    def common(X):
        common = set(E[X[0]])
        for x in X[1:]:
            common.intersection_update(E[x])
        T = {}
        for y in common:
            r = None
            for x in X:
                r = join(r, E[x][y])
            if r != set():
                T[y] = r
        return T

    count = 0
    if ranktest:
        for x, a in it.combinations(xx, 2):
            if x[0] == a[0] or x[-1] & a[-1]:
                continue
            assert not common((x, a))
    else:
        for X in A:
            C = common(X)
            count += len(C)
            for y, b in it.combinations(C, 2):
                if y[0] != b[0] and not y[-1] & b[-1]:
                    assert join(C[y], C[b]) == set()
    return [sum(map(len, E.values())), count]


@cache
def F(letters, k):
    p, q, v = anchors(k)

    def transform(terms, y):
        return tuple(
            sum(h(i, y) * t for i, ab in terms for t in [ab[j]]) for j in (0, 1)
        )

    d = cp(letters, q)
    return tuple(
        sub(mul(v, transform(letters, y)), mul(d, transform(p, y))) for y in range(16)
    )


@cache
def G(x):
    return tuple(defect(x, y) for y in range(16))


@cache
def M(U, V):
    return tuple(mul(a, b) for a, b in zip(U, V))


def blockcheck(X, k, f, J):
    Z = tuple(diff(0, y, dict(zip((2, 4), [(0, 1), (1, -1)]))) for y in range(16))
    U = []
    for x in X:
        a, b = annihil(x)
        U.append(F(a, k))
        U.append(F(b, k))
    L = [M(e, t) for t in [Z, *map(G, X)] for e in U]
    for W in J:
        R = None
        for P in L:
            H = tuple(map(sum, zip(*(P[y] for y in W))))
            R = prune(R, H, f)
            if R == set():
                break
        else:
            yield W, R


def block(k):
    A, _, _, yy = layouts(k)
    fix = frozenset({0, 1} | ({Q(1, 2)} if k == 1 else set()))
    P = dict(zip((2, 4), [(0, 1), (1, -1)]))
    U = (2, 4) if k == 1 else (2, 6)
    V = sorted(set(range(2, 16, 2)) - {8, *U})
    J = [(V[0], x, *g) for x in V[1:] for g in it.combinations(range(1, 16, 2), 4)]
    aligned = 0
    for X in A:
        f = fix | bad(X)
        assert not list(blockcheck(X, k, f, J))
        for z in V:
            T = reduce((), tuple(inc(x, U[0], z, P) for x in X))
            if scalar(T, f):
                aligned += 1
                for y in yy:
                    if y[0] == z:
                        continue
                    Y = reduce(T, tuple(polynomial(x, y, k) for x in X))
                    assert not scalar(Y, f | bad((y,)))
    return [len(A), len(J), len(A) * len(J), aligned]


def run(times, inputs):
    return [
        {
            "kind": k,
            "ordinary": rect(k, False),
            "rank_one": rect(k, True),
            "supports": block(k),
        }
        for k in (1, 2)
    ]
