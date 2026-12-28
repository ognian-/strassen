"""Full-dimensional pair calibrations on a singleton or unequal singleton pair."""

import itertools as it
import math
from fractions import Fraction as Q
from functools import cache

import sympy as sp

from .twohalves import norm
from .twohalves import update as upd


def h(x, y):
    return (-1) ** ((x & y).bit_count() % 2)


def linear(B):
    K = [0]
    for x in B:
        K += [i ^ x for i in K]
    return tuple(K)


def partitions():
    # Choose the first support up to GL(4,2), then the other two up to its stabilizer.
    L = [
        linear(A) for A in it.permutations(range(1, 16), 4) if len(set(linear(A))) == 16
    ]
    B = list(it.combinations(range(1, 16), 5))
    while B:
        a = B[0]
        images = {tuple(sorted(f[i] for i in a)) for f in L}
        keep = [f for f in L if tuple(sorted(f[i] for i in a)) == a]
        B = [b for b in B if b not in images]
        X = set(range(1, 16)) - set(a)
        t = list(it.combinations(sorted(X), 5))
        while t:
            u = t[0]
            v = tuple(sorted(X - set(u)))
            orb = {tuple(sorted(f[i] for i in w)) for f in keep for w in [u, v]}
            t = [b for b in t if b not in orb]
            yield a, u, v


@cache
def allowed(R):
    if R is None:
        return False
    for e in (-1, 1):
        if any(upd(R, t) == R for t in [(e, 1, 0, 0), (e, 0, 1, 0)]):
            return False
    if len(R) != 3:
        return True
    a, b, c, d = next(t for t in R if t[0])
    # rank3 leaves unique product candidate
    n = next(
        i
        for i in range(1, 4)
        if not any(next(j for j, t in enumerate(r) if t) == i for r in R)
    )
    V = [Q(0)] * 4
    V[n] = Q(-a, (a, b, c, d)[n])
    for r in R:
        i = next(i for i, t in enumerate(r) if t)
        V[i] = -V[n] * r[n] / r[i]
    assert V[0] == 1
    return V[1] * V[2] == V[3]


def compatible(A, B, T):
    x, z = A
    y, w = B
    R = ()
    for t in T:
        X, Y, Z, W = t[x ^ y], t[x ^ w], t[z ^ y], t[z ^ w]
        a, b, c, d = X + Y + Z + W, X + Y - Z - W, X - Y + Z - W, X - Y - Z + W
        for r in [(b, 4 * t[x ^ z] - a, d, -c), (c, d, 4 * t[y ^ w] - a, -b)]:
            R = upd(R, norm(r))
            if R is None:
                return False
    return R


def clique(V, E, n):
    if n == 0:
        yield ()
        return
    for a in sorted(V):
        t = E[a] & V
        if len(t) >= n - 1:
            for c in clique(t, E, n - 1):
                yield (a, *c)


@cache
def viable(R):
    if not R:
        return True
    for e in (-1, 0, 1):
        if any(upd(R, t) == R for t in [(e, 1, 0, 0), (e, 0, 1, 0)]):
            return False
    if len(R) != 2:
        return allowed(R)
    x, y, z = sp.symbols("x y z")
    (T,) = sp.linsolve([a + b * x + c * y + d * z for a, b, c, d in R], x, y, z)
    (t,) = set.union(*(v.free_symbols for v in T))
    p = sp.expand(T[2] - T[0] * T[1])
    if p == 0:
        return True
    return any(
        all(v.subs(t, r) not in [-1, 0, 1] for v in T[:2])
        for r in sp.polys.polytools.ground_roots(p, t)
    )


@cache
def OK(R, k, l):
    if R is False:
        return False
    if k or l:
        L = upd(R, (0, 0, 0, 1))
        if k and L is not None:
            L = upd(L, (0, 1, 0, 0))
        if l and L is not None:
            L = upd(L, (0, 0, 1, 0))
        if L is None:
            return False
        for i, s in [(1, k), (2, l)]:
            if not s:
                for v in [-1, 0, 1]:
                    if upd(L, (v, int(i == 1), int(i == 2), 0)) == L:
                        return False
        return True
    return viable(R)


def vec(a, b, y):
    x, z = a
    u, v = b
    p, q, r, s = (h(x, y) for x in (x, z, u, v))
    return norm((p + q - r - s, p - q, s - r, 0))


def strong(a, b, k, l, T, B):
    R = compatible(a, b, T)
    if not OK(R, k, l):
        return False
    if k:
        R = upd(R, (0, 1, 0, 0))
        R = upd(R, (0, 0, 0, 1))
    if l:
        R = upd(R, (0, 0, 1, 0))
        R = upd(R, (0, 0, 0, 1))
    for S in B:
        V = [vec(a, b, y) for y in S]
        if sum(upd(R, t) == R for t in V) > 1:
            for t in V:
                R = upd(R, t)
                if R is None:
                    return False
    return OK(R, k, l)


def graph(T, one, B):
    def bal(a):
        return all(sum((h(a[0] ^ a[1], y) == -1) for y in s) not in (1, 2) for s in B)

    V = [
        (a, k)
        for a in it.combinations(range(one, 16), 2)
        for k in (0, 1)
        if (not k or bal(a)) and (not one or strong((0, 0), a, 1, k, T, B))
    ]
    E = {
        a: {
            b
            for b in V
            if a < b
            and not set(a[0]) & set(b[0])
            and strong(a[0], b[0], a[1], b[1], T, B)
        }
        for a in V
    }
    return V, E


def two(k):
    L = [
        linear(A + (8,))
        for A in it.permutations([i for i in range(1, 16) if i != 8], 3)
        if len(set(linear(A + (8,)))) == 16
    ]
    full = set(range(1, 16)) - {8}
    B = list(it.combinations(sorted(full), k))
    while B:
        a = B[0]
        images = {tuple(sorted(f[i] for i in a)) for f in L}
        B = [b for b in B if b not in images]
        yield a, tuple(sorted(full - set(a)))


@cache
def roots(z):
    a, b, c = z
    if c:
        d = b * b - 4 * a * c
        if d < 0 or math.isqrt(d) ** 2 != d:
            return frozenset()
        return frozenset(Q(-b + i * math.isqrt(d), 2 * c) for i in [-1, 1]) - {
            Q(-1),
            Q(0),
            Q(1),
        }
    if b:
        return frozenset([Q(-a, b)]) - {Q(-1), Q(0), Q(1)}
    return frozenset() if a else None


def feasible(A, B, T):
    x, z = A
    y, w = B
    out = None
    for t in T:
        X, Y, Z, W = t[x ^ y], t[x ^ w], t[z ^ y], t[z ^ w]
        a, b, c, d = X + Y + Z + W, X + Y - Z - W, X - Y + Z - W, X - Y - Z + W
        for r in [(b, 4 * t[x ^ z] - a + d, -c), (c, d + 4 * t[y ^ w] - a, -b)]:
            R = roots(r)
            if R is not None:
                out = R if out is None else out & R
                if not out:
                    return out
    return out


def three():
    rows = []
    for B in partitions():
        T = [[sum(h(x, y) for y in b) for x in range(16)] for b in B]
        out = [B]
        for s in (0, 1):
            V, E = graph(T, s, B)
            L = list(clique(set(V), E, 5 - 2 * s))
            for C in L:
                D = [x ^ y for (x, y), b in C if b]
                assert len(set(D)) < len(D)
            out.append([len(V), sum(map(len, E.values())), len(L)])
        rows.append(out)
    return rows


def unequal():
    rows = []
    for k in (5, 6, 7):
        for B in two(k):
            T = [[sum(h(x, y) for y in b) for x in range(16)] for b in B]
            V = list(it.product(range(8), range(8, 16)))
            E = {
                a: {
                    b
                    for b in V
                    if a < b
                    and not set(a) & set(b)
                    and feasible(a, b, T) != frozenset()
                }
                for a in V
            }
            n = sum(1 for _ in clique(set(V), E, 5))
            if n:
                b = B[0]
                assert len(b) == 6 and {x ^ 8 for x in b} == set(b)
                W = [i for i in b if i < 8]
                assert all(
                    sp.Matrix([[h(x, y) for y in W] for x in X]).rank() == 3
                    for X in it.combinations(range(8), 5)
                )
            rows.append([B[0], sum(map(len, E.values())), n])
    return rows
