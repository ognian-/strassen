"""Projective point and line constraints for a singleton at four marks."""

from itertools import combinations as C
from itertools import permutations as P
from math import gcd

import sympy as sp


def tr(j, p, q):
    b = [0] + [(j >> i) & 1 for i in range(3)]
    return sum((b[v] ^ b[p[0]]) << i for i, v in enumerate(p[1:])) + 8 * (
        (j >> 3) ^ ((j & q).bit_count() % 2)
    )


def orbits():
    masks = {sum(1 << j for j in c) for c in C(range(1, 16), 7)}
    maps = [[tr(j, p, q) for j in range(16)] for p in P(range(4)) for q in range(8)]
    while masks:
        i = min(masks)
        c = [j for j in range(1, 16) if i >> j & 1]
        L = {sum(1 << T[j] for j in c) for T in maps}
        masks -= L
        yield c, len(L)


def dot(a, b):
    return sum(i * j for i, j in zip(a, b, strict=True))


def sub(a, b):
    return tuple(i - j for i, j in zip(a, b, strict=True))


def proj(a):
    g = gcd(*a)
    if not g:
        return ()
    if next(x for x in a if x) < 0:
        g = -g
    return tuple(x // g for x in a)


def wedge(a, b):
    return tuple(a[i] * b[j] - b[i] * a[j] for i, j in C(range(4), 2))


def dual(V):
    return (V[5], -V[4], V[3], V[2], -V[1], V[0])


def has(v, w):
    return all(dot(wedge(v, u), dual(w)) == 0 for u in ID)


ID = [tuple(int(i == j) for i in range(4)) for j in range(4)]


def intersection(A, B):
    if dot(A, dual(B)):
        return None

    def sq(V):
        t = iter(V)
        M = [[0] * 4 for _ in range(4)]
        for i, j in C(range(4), 2):
            M[i][j] = next(t)
            M[j][i] = -M[i][j]
        return M

    D = sq(A)
    for row in sq(dual(B)):
        w = proj(tuple(dot(x, row) for x in D))
        if w:
            assert has(w, A) and has(w, B)
            return w
    raise ValueError


def matching(G):
    def test(m):
        if not m:
            return True
        i = (m & -m).bit_length() - 1
        t = m & G[i]
        while t:
            j = t & -t
            t ^= j
            if test(m ^ (1 << i) ^ j):
                return True
        return False

    return test(4095)


def check(B):
    vals = sp.Matrix([[(x >> j) & 1 for x in B] for j in range(3)])
    if vals.rank() < 3:
        return "rank2"
    basis = vals.nullspace()
    assert all((u * 2).is_integer for v in basis for u in v)
    L = [tuple(int(v[i] * 2) for v in basis) for i in range(7)]
    assert len(L[0]) == 4
    t = proj(tuple(sum(y) for y in zip(*L, strict=True)))
    if not t or t in map(proj, L):
        return "rank-of-target"
    if any(not any(v) for v in L):
        return "zero"

    V = [
        tuple(
            sum(L[i][k] for i, x in enumerate(B) if (x & y).bit_count() % 2)
            for k in range(4)
        )
        for y in [3, 5, 6, 7, *range(8, 16)]
    ]
    free = [0] * 12
    pt = {}
    ln = {}
    for i, j in C(range(12), 2):
        a, b = V[i], V[j]
        W = proj(wedge(a, b))
        if W:
            ln.setdefault(W, []).append((i, j, [proj(a), proj(b), proj(sub(a, b))]))
        elif (a == b and any(a)) or (any(a) != any(b)):
            pt.setdefault(proj(a) or proj(b), []).append((i, j))
        else:
            free[i] |= 1 << j
            free[j] |= 1 << i
    assert not matching(free)
    for U in ln.values():
        g = free.copy()
        for i, j, _ in U:
            g[i] |= 1 << j
            g[j] |= 1 << i
        assert not matching(g)
    potential = set(pt) | {w for a, b in C(ln, 2) if (w := intersection(a, b))}
    anymatch = False
    for W in sorted(potential):
        g = free.copy()
        for i, j in pt.get(W, []):
            g[i] |= 1 << j
            g[j] |= 1 << i
        for a, U in ln.items():
            if not has(W, a):
                continue
            for i, j, X in U:
                if W not in X:
                    g[i] |= 1 << j
                    g[j] |= 1 << i
        if not matching(g):
            continue
        anymatch = True
        if any(proj(a) == W for a in L):
            continue
        T = {proj(wedge(W, a)): a for a in L}
        if len(T) < 5:
            continue
        if any(not dot(wedge(W, a), dual(wedge(b, c))) for a, b, c in C(T.values(), 3)):
            continue
        raise AssertionError((B, W))
    return "rank2fail" if anymatch else "excluded"
