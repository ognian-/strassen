"""Common incidence and scalar requirements on four positive slots per side."""

import itertools as it
import math
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import cache
from math import isqrt

import sympy as sp


def h(x, y):
    return (-1) ** ((x & y).bit_count() % 2)


def diff(x, z, Q):
    return tuple(
        sum((h(x, y) - h(z, y)) * a for y, a in zip(Q, t)) for t in zip(*Q.values())
    )


def choices(V, neg, Q):
    for x in V:
        A = diff(0, x, Q)
        assert any(A)
        for u, v in it.combinations(neg, 2):
            B = diff(u, v, Q)
            if not any(B):
                continue
            yield x, u, v, A, B, 1 << u | 1 << v


def placements(V, s):
    def rec(i, m, T):
        if i == len(V):
            yield T
            return
        for x in s[i]:
            if x[-1] & m:
                continue
            yield from rec(i + 1, m | x[-1], T + (x,))

    return list(rec(0, 0, ()))


def layouts(k):
    PP = [(2, 3), (2, 4), (2, 4)][k]
    QQ = [(4, 12), (2, 4), (2, 6)][k]
    P = dict(zip(PP, [(0, 1), (1, -1)]))
    Q = dict(zip(QQ, [[(0, 1), (1, -1)], [(-1, 1), (0, 1)], [(1, 0), (0, -1)]][k]))
    X = sorted(set(range(2, 8)) - set(P))
    Y = sorted(set(range(2, 16, 2)) - {8} - set(Q))
    xx = list(choices(X, range(8, 16), Q))
    yy = list(choices(Y, range(1, 16, 2), P))
    A = [[y for y in xx if y[0] == x] for x in X]
    B = [[x for x in yy if x[0] == y] for y in Y]
    return placements(X, A), placements(Y, B), xx, yy


def polynomial(u, v, k):
    x, a, b, A, B, _ = u
    y, c, d, C, D, _ = v
    coefs = (
        h(x, y) - 1,
        h(a, y) - h(b, y),
        h(x, c) - h(x, d),
        h(a, c) - h(b, c) - h(a, d) + h(b, d),
    )
    z = tuple(
        sum(
            r * s * t
            for r, s, t in zip(
                coefs, [B[j], A[j], B[j], A[j]], [D[i], D[i], C[i], C[i]]
            )
        )
        for j in range(2)
        for i in range(2)
    )
    z = z if not k else (z[0], z[1] + z[2], z[3])
    return norm(z)


def norm(z):
    g = math.gcd(*z)
    if g == 0:
        return ()
    if next(t for t in z if t) < 0:
        g = -g
    return tuple(c // g for c in z)


@cache
def update(Z, u):
    if not u:
        return Z
    for r in Z:
        i = next(i for i, t in enumerate(r) if t)
        if u[i]:
            u = norm(tuple(a * r[i] - b * u[i] for a, b in zip(u, r)))
        if not u:
            return Z
    if u[0] and not any(u[1:]):
        return None
    i = next(i for i, t in enumerate(u) if t)

    def put(r):
        if not r[i]:
            return r
        return norm(tuple(a * u[i] - b * r[i] for a, b in zip(r, u)))

    L = tuple(sorted([*map(put, Z), u]))
    if any(r[0] and not any(r[1:]) for r in L):
        return None
    return L


@cache
def reduce(Z, T):
    for u in T:
        Z = update(Z, u)
        if Z is None:
            return
    return Z


def bad(X):
    return {-(Q(a[0], a[1])) for row in X for a in row[3:5] if a[1]}


@cache
def geom(R, f):
    if R is None:
        return False
    for w in f:
        p, q = w.numerator, w.denominator
        if update(R, (p, -q, 0)) == R:
            return False
    return True


@cache
def scalar(R, f):
    if not geom(R, f):
        return False
    if not R:
        return True
    a, b, c = R[0]
    if c:
        d = b * b - 4 * a * c
        if d < 0 or isqrt(d) ** 2 != d:
            return False
        vals = [Q(-b + i * isqrt(d), 2 * c) for i in [1, -1]]
    elif b:
        vals = [Q(-a, b)]
    else:
        return False
    return any(
        w not in f and all(a + b * w + c * w * w == 0 for a, b, c in R) for w in vals
    )


def repeated():
    A, B, xx, yy = layouts(0)
    polys = {(x, y): polynomial(x, y, 0) for x in xx for y in yy}
    hist = Counter()
    for X in A:
        d = {y: reduce((), tuple(polys[x, y] for x in X)) for y in yy}
        for Y in B:
            Z = ()
            for y in Y:
                if (t := d[y]) is None:
                    Z = None
                    break
                Z = reduce(Z, t)
                if Z is None:
                    break
            if Z is not None:
                hist[Z] += 1
    out = []
    x, y, z = sp.symbols("x y z")
    for R, c in sorted(hist.items()):
        (T,) = sp.linsolve([a + b * x + d * y + e * z for a, b, d, e in R], x, y, z)
        v = sorted(set.union(*(w.free_symbols for w in T)), key=str)
        p = sp.expand(T[2] - T[0] * T[1])
        assert len(v) <= 1
        if not v:
            roots = [T] if p == 0 else []
        else:
            assert p != 0
            roots = [
                tuple(u.subs(v[0], r) for u in T)
                for r in sp.polys.polytools.ground_roots(p, v[0])
            ]
        forbidden = {0, 1, sp.Rational(1, 2)}
        assert all(set(w[:2]) & forbidden for w in roots)
        out.append([R, c, [list(map(str, w)) for w in roots]])
    return {"rows": len(A), "columns": len(B), "nonempty": out}


def stats(groups):
    by = defaultdict(set)
    for g, suffixes in groups.items():
        by[sum(y[-1] for y in g)].add(frozenset(suffixes))
    return [
        sum(len(v) for v in groups.values()),
        len(groups),
        len(by),
        sum(map(len, by.values())),
    ]


def roles(k, l):
    A, B, xx, yy = layouts(k)
    polys = {(x, y): polynomial(x, y, k) for x in xx for y in yy}
    Xs = sorted({X[:l] for X in A})
    by = {y: frozenset(bad((y,))) for y in yy}
    const = frozenset({Q(0), Q(1)} | ({Q(1, 2)} if k == 1 else set()))
    hist = Counter()
    pairs = []
    for X in Xs:
        F = const | bad(X)
        states = [((), (), F)]
        saved = {}
        for j in range(3):
            nexts = []
            opts = [y for y in yy if y[0] == B[0][j][0]]
            d = {y: reduce((), tuple(polys[x, y] for x in X)) for y in opts}
            for h, R, f in states:
                m = sum(y[-1] for y in h)
                for y in opts:
                    if m & y[-1] or d[y] is None:
                        continue
                    T = reduce(R, d[y])
                    if T is not None and geom(T, f | by[y]):
                        nexts.append((h + (y,), T, f | by[y]))
            states = nexts
            if j == 1:
                saved = {h: (sum(y[-1] for y in h), r, f) for h, r, f in states}
        gps = [defaultdict(set), defaultdict(set)]
        for h, R, f in states:
            if scalar(R, f):
                gps[1][h[:2]].add(h[2:])
            gps[0][h[:2]].add(h[2:])
        for v in (0, 1):
            for j, t in enumerate(stats(gps[v])):
                hist[v, j] += t
        grouped = {}
        for h, hs in gps[0].items():
            pair = (hs, gps[1].get(h, set()))
            assert grouped.setdefault(saved[h], pair) == pair
        hist["joint"] += len(grouped)
        V = defaultdict(list)
        for h in gps[1]:
            V[saved[h][0]].append(h)
        for p in V.values():
            for a, b in it.permutations(p, 2):
                if gps[1][a] - gps[1][b] and gps[0][a] == gps[0][b]:
                    pairs.append(
                        [
                            [g[:3] for g in s]
                            for s in (
                                X,
                                a,
                                b,
                                min(gps[1][a] - gps[1][b]),
                                min(gps[1][b]),
                            )
                        ]
                    )
    assert l != 3 or not hist[1, 0]
    return {
        "pair": k,
        "picked": l,
        "rows": len(Xs),
        "lift": [hist[0, j] for j in range(4)],
        "scalar": [hist[1, j] for j in range(4)],
        "joint": hist["joint"],
        "splits": len(pairs),
        "example": pairs[:1],
    }


def run(times, inputs):
    return {
        "repeated": repeated(),
        "distinct": [roles(k, l) for k in (1, 2) for l in range(1, 4)],
    }
