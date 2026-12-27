"""Rational X(5,10) obstruction for five scalar row components."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import combinations as choose
from itertools import product
from math import isqrt

import sympy as sp

A = set(range(16))
M = {0, 1, 2, 4}
Y = A - M


def s(x, y):
    return 1 - 2 * ((x & y).bit_count() % 2)


def sub(A, B):
    return tuple(a - b for a, b in zip(A, B))


def above(g):
    for bits in product([0, 8], repeat=len(g)):
        yield tuple(x + y for x, y in zip(g, bits))


def rep(a):
    d = len(a)
    for k in range(1, 4):
        for g in choose(range(8 if d == 4 else 16), k):
            S = sp.Matrix([[s(x, y) for x in g] for y in (0, 1, 2, 4, 8)[:d]])
            if S.row_join(sp.Matrix(a)).rank() != k:
                continue
            u = S.gauss_jordan_solve(sp.Matrix(a))[0]
            if not all(u):
                continue
            for b in above(g) if d == 4 else [g]:
                yield (
                    b,
                    tuple(
                        sum(u[i] * s(x, y) for i, x in enumerate(b)) for y in range(16)
                    ),
                )


def groups(g, k, subg=(), b=0):
    if not k:
        yield subg
        return
    used = set().union(*(set(x[0]) for x in subg))
    for j in range(b, len(g)):
        if used.intersection(g[j][0]):
            continue
        yield from groups(g, k - 1, subg + (g[j],), j + 1)


@cache
def roots(p, q, r):
    if p == 0:
        return {Q(-r, q)} if q else (None if r == 0 else set())
    d = q * q - 4 * p * r
    if d < 0 or isqrt(d) ** 2 != d:
        return set()
    return {Q(-q + u * isqrt(d), 2 * p) for u in (-1, 1)}


def eqn(A, B):
    return next(
        (
            r
            for i, (a, b) in enumerate(zip(A, B))
            for c, d in zip(A[i + 1 :], B[i + 1 :])
            if (r := cross(a, b, c, d, True)) is not None
        ),
        None,
    )


def cross(u, v, h, k, as_set=False):
    a, b = u
    c, d = v
    e, f = h
    g, l = k
    p = b * l - d * f
    q = a * l + b * g - c * f - d * e
    r = a * g - c * e
    return roots(p, q, r) if as_set else bool(p or q or r)


def compatible(A, B):
    if not any(x != A[0] for x in A) or not any(y != B[0] for y in B):
        return len(set(A)) == len(set(B)) == 1 and A[0] + B[0] != (0, 0, 0, 0)
    if not any(cross(A[0], B[0], a, b) for a, b in zip(A[1:], B[1:])):
        return False
    return eqn([sub(u, A[0]) for u in A[1:]], [sub(u, B[0]) for u in B[1:]]) is None


@cache
def edge(A, B):
    if A > B:
        return edge(B, A)
    dA = [sub(u, A[0]) for u in A[1:]]
    dB = [sub(u, B[0]) for u in B[1:]]
    Z = eqn(dA, dB)
    if Z is None:
        if len(set(A)) != len(set(B)) and min(len(set(A)), len(set(B))) == 1:
            V = dA if len(set(A)) > 1 else dB
            Z = next(roots(0, y, x) for x, y in V if x or y)
        elif not compatible(A, B):
            U = next(((u, v) for u, v in zip(dA, dB) if u != (0, 0)), None)
            if U is None:
                return set()
            Z = roots(0, U[0][1], U[0][0])
        else:
            return None
    return {
        z
        for z in Z
        if compatible(
            tuple((u * z.denominator + v * z.numerator, 0) for u, v in A),
            tuple((u * z.denominator + v * z.numerator, 0) for u, v in B),
        )
    }


def accepts(H, forbidden=(0,)):
    T = sorted(Y)
    E = {(i, j): edge(H[i], H[j]) for i, j in choose(T, 2)}
    E = {e: z for e, z in E.items() if z is None or any(v not in forbidden for v in z)}

    def rec(T, theta):
        if not T:
            yield theta
            return
        for j in T[1:]:
            q = (T[0], j)
            if q not in E:
                continue
            val = E[q] if theta is None else theta if E[q] is None else theta & E[q]
            if val is not None and not any(v not in forbidden for v in val):
                continue
            yield from rec([i for i in T[1:] if i != j], val)

    return any(True for _ in rec(T, None))


def linear(F):
    t = sp.Symbol("t")
    return tuple((int(sp.expand(v).coeff(t, 0)), int(sp.expand(v).coeff(t))) for v in F)


@cache
def rank(V):
    if not V:
        return 0
    return sp.Matrix(V).rank()


def r(V):
    return rank(tuple(sorted(set(V))))


@cache
def fit(V, k, d):
    e = (1,) * len(V[0])
    R = r(V)
    if R + d > len(V) + 1 or R != r([*V, e]):
        return False
    if k == 1:
        return all(r([*V[:i], *V[i + 1 :], e]) == R for i in range(len(V)))
    for W in choose(V, len(V) - k + 1):
        if r(W) != r([*W, e]):
            return False
    return True


def profiles(s):
    left = 16 - s
    for exc in ((), ((2, 3),), ((3, 5),), ((2, 4),), ((2, 3), (2, 3))):
        m = 10 - s - sum(x for x, y in exc)

        def rec(T, n, m=m, exc=exc):
            if len(T) == m + len(exc):
                yield T
                return
            if len(T) < m:
                a, b = 1, 1
            else:
                a, b = exc[len(T) - m]
            lo = max(2, b + int(b > 1) * 2, T[-1][0] if T and T[-1][1] == a else 0)
            for x in range(lo, n + 1):
                yield from rec((*T, (x, a, b)), n - x)

        yield from rec((), left)


@cache
def packed(V, T):
    if not T:
        return ()
    n, k, d = T[0]
    for U in set(choose(V, n)):
        if fit(U, k, d):
            W = tuple(sorted((Counter(V) - Counter(U)).elements()))
            A = packed(W, T[1:])
            if A is not None:
                return (U, *A)


def four():
    t = sp.Symbol("t")
    out = {}
    for name, v, d in [
        ("triple", [1, 1, 1, t], 4),
        ("square", [1, 1, t, t], 6),
        ("ratio", [1, 1, 1, 3], 4),
        ("unit", [1, 1, 1, 1], None),
    ]:
        g = [(U, linear(F)) for U, F in rep(v)]
        P = [u for u in g if len(u[0]) == 2 and set(u[0]) == {0, d}]
        T = [u for u in g if len(u[0]) == 3]
        if name == "unit":
            P = [((0, 8), tuple((0, 1) if y & 8 else (1, 0) for y in range(16)))]
            for x, h in product((0, 8), range(1, 8)):
                T.append(
                    (
                        (x, h, h + 8),
                        tuple((s(x, y), s(h, y) - s(h + 8, y)) for y in range(16)),
                    )
                )
        assert len(P) == 1
        hist = Counter()
        for small in (True, False):
            tests = groups(T, 2 if small else 4, (P[0],) if small else ())
            for G in tests:
                if name == "ratio" and not any(
                    {x % 8 for x in z} == {1, 2, 7} for z, F in G
                ):
                    continue
                key = "pair" if small else "four"
                if name == "unit" and not small:
                    variants = [i for i, (z, F) in enumerate(G) if any(b for a, b in F)]
                    hist[f"moving_{len(variants)}"] += 1
                else:
                    variants = []
                hist[key] += 1
                if len(variants) == 2:
                    assert not all(
                        accepts(list(zip(*(F for j, (z, F) in enumerate(G) if j != i))))
                        for i in variants
                    )
                else:
                    assert not accepts(
                        list(zip(*(F for z, F in G))),
                        (0,) if name == "unit" and not small else (-1, 0, 1),
                    )
        out[name] = hist
    return out


def large(value):
    R = list(rep((1, 1, 1, 1, value)))
    P = [u for u in R if len(u[0]) < 3]
    assert len(P) == 1
    T = [u for u in R if len(u[0]) == 3]
    H = Counter()
    for small, n in product((True, False), (5, 6)):
        k = 4 if not small else 2 if value != 1 else 1 if n == 5 else 3
        for G in groups(T, k, (P[0],) if small else ()):
            Z = list(zip(*(F for z, F in G)))
            if n == 6 and len(set(Z[15])) > 1:
                continue
            H[f"{n}/{k}"] += 1
            J = sorted(set(range(16)) - set((0, 1, 2, 4, 8, 15)[:n]))
            data = tuple(sorted(Z[y] for y in J))
            for U in profiles(n):
                if packed(data, U) is None:
                    continue
                assert value == 1
                if n == 5:
                    assert k == 1 and U == ((2, 1, 1), (2, 1, 1), (7, 3, 5))
                    H["full_span"] += 1
                else:
                    assert k == 4 and (2, 1, 1) in U
                    # The last four available addresses supply the target
                    # with coefficients constrained by the six marks.
                    X = sorted(A - set().union(*(set(g) for g, F in G)))
                    B = sp.Matrix([[s(x, y) for x in X] for y in (0, 1, 2, 4, 8, 15)])
                    b = B.gauss_jordan_solve(sp.ones(6, 1))[0]
                    for i, j in choose(J, 2):
                        if fit(tuple(sorted((Z[i], Z[j]))), 1, 1):
                            assert all(
                                sum(b[l] * s(x, y) for l, x in enumerate(X)) == 1
                                for y in (i, j)
                            )
                            assert not fit(
                                tuple(sorted(((*Z[i], 1), (*Z[j], 1)))), 1, 1
                            )
                    H["last_row"] += 1
    return H


def missing_quads():
    # A sixth coherent mark still allows a four-slot group on
    # a plane through zero. Exclude all those disjoint from zero.
    C = list(choose(range(1, 16), 4))
    return sum(
        fit(tuple((1, *(s(x, y) for y in (1, 2, 4, 8, 15))) for x in g), 1, 1)
        for g in C
    )


def run(times, inputs):
    quads = missing_quads()
    assert quads == 0
    return {"sixth_quads": quads, "four": four(), "unit": large(1), "ratio": large(3)}
