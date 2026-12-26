"""Physical exchanges, all basis pivots and a cut across marked hyperplanes."""

from functools import cache

from ..fiftythree.lift import add, decompose, normal, span, src
from ..twentyeight.double import exchange, freeze


def bits(w):
    while w:
        yield (w & -w).bit_length() - 1
        w &= w - 1


def canonical(terms):
    A = span(terms)
    return tuple(
        sorted(normal({j: u for j, u in A.items() if j < i}, v) for i, v in A.items())
    )


def columns(t, axis):
    return [src.outer(v[(axis + 1) % 3], v[(axis + 2) % 3]) for v in t]


def coords(A, x):
    r = 0
    for j in reversed(range(len(A))):
        if x & (1 << (A[j].bit_length() - 1)):
            x ^= A[j]
            r |= 1 << j
    assert x == 0
    return r


@cache
def rankones(A):
    rows = [0]
    for m in A:
        rows.extend([m ^ x for x in rows])
    S = []
    for q in rows[1:]:
        j = ((q & -q).bit_length() - 1) // 9
        y = q >> (9 * j) & 511
        if all((q >> (9 * k) & 511) in (0, y) for k in range(j + 1, 9)):
            assert len(decompose(q)) == 1
            S.append(q)
    return tuple(sorted(S))


def pivots(t, axis):
    s = [v[axis:] + v[:axis] for v in t]
    U = {}
    for i, (_, a, b) in enumerate(s):
        m = src.outer(a, b)
        h = 1 << i
        for j in sorted(U, reverse=True):
            if m >> j & 1:
                u, v = U[j]
                m ^= u
                h ^= v
        assert m
        U[m.bit_length() - 1] = m, h
    B = canonical(columns(t, axis))
    for q in rankones(B):
        m = q
        h = 0
        for j in sorted(U, reverse=True):
            if m >> j & 1:
                a, b = U[j]
                m ^= a
                h ^= b
        assert m == 0
        if h.bit_count() < 2:
            continue
        for i in bits(h):
            u = s[:]
            for j in bits(h):
                if i == j:
                    u[j] = (u[i][0], *decompose(q)[0])
                else:
                    u[j] = (u[j][0] ^ s[i][0], *u[j][1:])
            assert all(v[0] for v in u)
            yield h.bit_count(), freeze([v[-axis:] + v[:-axis] for v in u])


def orbit(t):
    Q = [t]
    S = {t}
    degree = []
    for u in Q:
        moves = {freeze(v) for _, v in exchange(u)}
        N = {2: set(), 3: set()}
        for i in range(3):
            for h, v in pivots(u, i):
                N[h].add(v)
        assert moves == N[2]
        degree.append([len(moves), len(N[3])])
        for v in sorted(moves - S):
            S.add(v)
            Q.append(v)
    # Verify closure under the full, larger pivot relation.
    assert all(v in S for u in Q for i in range(3) for _, v in pivots(u, i))
    return sorted(S), [sum(c) // 2 for c in zip(*degree, strict=True)]


def encode(t, i, R):
    H = {p: j for j, p in enumerate(R)}
    F = [0] * len(R)
    for u, m in zip(t, columns(t, i), strict=True):
        assert not F[H[m]]
        F[H[m]] = u[i]
    return tuple(F)


def restore(T, R, axis):
    out = []
    for u, m in zip(T, R, strict=True):
        if u:
            v = (u, *decompose(m)[0])
            out.append(v[-axis:] + v[:-axis])
    return freeze(out)


def triangle(R):
    H = {m: j for j, m in enumerate(R)}
    return [
        (i, j, H[u ^ v])
        for i, u in enumerate(R)
        for j, v in enumerate(R)
        if i < j and u ^ v in H and H[u ^ v] > j
    ]


def invariant(F, P):
    A = span((1 << i) | (1 << j) | (1 << k) for i, j, k in P)
    return [
        normal(A, sum(1 << j for j, x in enumerate(F) if x >> a & 1)) for a in range(9)
    ]


def separate(A, R, T, U):
    # Encode hyperplanes by functionals annihilating the nine required
    # slices. Every point mask records every available rank-one column.
    assert len(A) == 17
    B = [coords(A, x) for x in R]
    L = [add(x for x, y in zip(B, T, strict=True) if y >> j & 1) for j in range(9)]
    assert L == [
        add(x for x, y in zip(B, U, strict=True) if y >> j & 1) for j in range(9)
    ]
    basis = span(L)
    K = [0]
    for i in range(17):
        if i in basis:
            continue
        k = 1 << i
        for j in sorted(basis):
            k |= ((k & basis[j]).bit_count() % 2) << j
        K.extend([k ^ v for v in K])
    assert len(set(K)) == 1 << (17 - len(basis))
    assert all((u & v).bit_count() % 2 == 0 for u in K for v in L)

    @cache
    def valid(y):
        a = span(B[j] for j in bits(y))
        return all(not normal(a, x) for x in L)

    def mask(H):
        return sum(1 << j for j, v in enumerate(H) if v)

    masks = {
        sum(1 << j for j, x in enumerate(B) if not ((u & x).bit_count() % 2))
        for u in K[1:]
    }
    assert len(masks) == len(K) - 1
    Q = sorted(y for y in masks if not (mask(T) & ~y))
    W = sorted(y for y in masks - set(Q) if valid(y))
    assert len(Q) == 3 and all(valid(y) for y in Q)
    for y in Q:
        assert mask(U) & ~y
        V = []
        for z in W:
            if valid(z & y):
                Q.append(z)
            else:
                V.append(z)
        W = V
    assert sum(not bool(mask(U) & ~z) for z in W) == 3
    return [len(K) - 1, Q, W]
