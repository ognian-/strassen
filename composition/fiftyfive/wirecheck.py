"""Rational four-site finite checks, rebuilt from Walsh signs in Python."""

from collections import Counter
from fractions import Fraction
from functools import cache, lru_cache
from itertools import combinations as choose
from itertools import product
from math import gcd

import numpy as np
import sympy as sp

t, s, w, c = sp.symbols("t s w c")
Y = tuple(i for i in range(1, 16) if i != 8)


def chi(i, j):
    return 1 - 2 * ((i & j).bit_count() % 2)


def aff(a, b, x):
    return tuple(
        ((chi(a, i) + chi(b, i)) // 2 + x * ((chi(a, i) - chi(b, i)) // 2))
        for i in range(16)
    )


def bridge(a, b, c, x):
    return tuple(chi(a, i) + ((chi(b, i) - chi(c, i)) // 2) * x for i in range(16))


ONE = tuple(1 for _ in range(16))


@cache
def norm(r):
    n = gcd(*r)
    if n == 0:
        return r
    if next(x for x in r if x) < 0:
        n = -n
    return tuple(x // n for x in r)


@cache
def piv(r):
    return next((i for i, x in enumerate(r) if x), len(r))


@lru_cache(maxsize=400000)
def add(B, r):
    for u in B:
        i = piv(u)
        if r[i]:
            r = norm(tuple(u[i] * a - r[i] * b for a, b in zip(r, u)))
    i = piv(r)
    if i == len(r):
        return B
    if sum(bool(a) for a in r) == 1:
        return None
    S = [r]
    for u in B:
        if u[i]:
            u = norm(tuple(r[i] * a - u[i] * b for a, b in zip(u, r)))
            if sum(bool(a) for a in u) == 1:
                return None
        S.append(u)
    return tuple(sorted(S, key=piv))


@lru_cache(maxsize=32)
def match(A, B, ys=Y):
    T = {}
    for i, j in choose(ys, 2):
        a, b, d, e = A[i], B[i], A[j], B[j]
        if (a == b) != (d == e):
            continue
        f = sp.expand(a * e - b * d)
        if a != b and not f:
            continue
        T[i, j] = (e - d, a - b, -f)

    @cache
    def rec(S):
        if not S:
            return ((),)
        i = S[0]
        return tuple(
            ((i, j), *M)
            for j in S[1:]
            if (i, j) in T
            for M in rec(tuple(x for x in S[1:] if x != j))
        )

    return {e: T[e] for e in T}, rec(ys)


def nzd(x):
    return x * (x * x - 1)


def vars3(k):
    return (1, t, t * t, w, w * t) if k else (1, t, s, w, t * s, s * w, t * w)


@cache
def lift(f, V):
    pp = sp.Poly(f, t, s, w)
    r = tuple(int(pp.coeff_monomial(u)) for u in V)
    assert not sp.expand(f - sum(x * y for x, y in zip(r, V)))
    return norm(r)


@cache
def cert(B, V, g):
    E = [sum(x * y for x, y in zip(r, V)) for r in B]
    G = sp.groebner(E + [1 - c * g], c, w, s, t, domain=sp.QQ)
    if G.contains(sp.S.One):
        return 0
    for d in (-4, 4):
        if G.contains(t * t + d * t - 1):
            return d
    for x in (t, w):
        for p in G:
            if p.free_symbols == {x} and not sp.ground_roots(p, x):
                return str(p)
    raise AssertionError((E, g, G))


def third(C, T, M, V, g):
    D = {(i, j): lift(a * C[i] + b * C[j] + d, V) for (i, j), (a, b, d) in T.items()}
    co = Counter()
    for m in M:
        B = ()
        for e in m:
            B = add(B, D[e])
            if B is None:
                break
        else:
            co[cert(B, V, g)] += 1
    return co


def crossing():
    out = []
    for a, k in product([3, 4], [-1, 0, 1]):
        T, M = match(aff(0, 1, t), aff(2, a, k * t if k else s))
        h = min(set(range(8)) - {0, 1, 2, a})
        g = nzd(t) * w * (1 if k else nzd(s) * (s * s - t * t))
        co = Counter()
        for j in range(9, 16):
            co += third(bridge(h, 8, j, w), T, M, vars3(k), g)
        out.append([a, k, len(M), dict(co)])
    return out


def unequal():
    out = []
    for b in (9, 10):
        T, M = match(aff(0, 8, t), aff(1, b, t))
        co = Counter()
        if M:
            for d in (1, -1):
                X = [x for x in range(16) if x not in (0, 1, 8, b)]
                for i, j in choose([x for x in X if chi(x, 8) == d], 2):
                    for z in X:
                        if chi(z, 8) != -d:
                            continue
                        C = [
                            (
                                (1 + d * t) * chi(i, y)
                                + (1 - d * t) * chi(z, y)
                                + w * (chi(j, y) - chi(i, y))
                            )
                            / 2
                            for y in range(16)
                        ]
                        co += third(C, T, M, vars3(1), nzd(t) * w * (1 + d * t - w))
            for i, j in product(
                sorted(set(range(8)) - {0, 1}), sorted(set(range(8, 16)) - {8, b})
            ):
                co += third(aff(i, j, t), T, M, (1, t, t * t), nzd(t))
        out.append([b, len(M), dict(co)])
    return out


def firstpair(x, b, d, u):
    return bridge(x, b, d, u) if b >= 4 else aff(b, d, u)


def forb(u):
    return u * (u * u - 4)


def shared(aa, bb, Y=Y):
    tar = Counter()
    for u in (t, 2, -2) if aa[1] >= 4 else (t,):
        A = firstpair(*aa, u)
        T, M = match(ONE, A, Y)
        if not M:
            continue
        for v in (w, 2, -2):
            B = firstpair(*bb, v)
            U, _ = match(ONE, B, Y)
            Z = [m for m in M if all(e in U for e in m)]
            if not Z:
                continue
            g = (forb(t) if aa[1] >= 4 else nzd(t)) * forb(w)
            co = third(B, T, Z, (1, t, w, t * w), g)
            tar[u, v] = co
    return tar


def singleton():
    out = []
    for A in [(0, 1, 2), (1, 8, 9), (1, 8, 10)]:
        cnt = Counter()
        for x in sorted(set(range(1, 8)) - set(A)):
            for y, z in choose(sorted(set(range(8, 16)) - set(A)), 2):
                counts = shared(A, (x, y, z))
                for co in counts.values():
                    cnt.update(co)
        out.append([A, {str(k): v for k, v in cnt.items()}])
    return out


@cache
def residual(H, g):
    E = [r[0] + r[1] * t + r[2] * w + r[3] * t * w for r in H]
    G = sp.groebner(E + [1 - c * g], c, w, t, domain=sp.QQ)
    if G.contains(sp.S.One):
        return False
    for x in (t, w):
        for p in G:
            if p.free_symbols == {x} and not sp.ground_roots(p, x):
                return False
    return True


def projected():
    out = []
    Y = tuple(y for y in range(16) if y % 4)
    for a, b, u, v in product(range(1, 4), range(1, 4), (t, 2, -2), (w, 2, -2)):
        A = bridge(1, 4, 4 + a, u)
        B = bridge(2, 8, 8 + b, v)
        T, _ = match(ONE, A, Y)
        G = tuple(
            (i, j)
            for i, j in T
            if ((B[i] == B[j] == 1) or (B[i] != B[j] and B[i] != 1 and B[j] != 1))
        )
        V = (1, t, w, t * w)
        D = {
            (i, j): lift((A[j] - 1) * (B[i] - 1) - (A[i] - 1) * (B[j] - 1), V)
            for i, j in G
        }
        g = t * w * (t * t - 4) * (w * w - 4)

        def rec(Z, F, S, g=g, D=D, A=A, V=V, a=a, b=b, u=u, v=v, G=G):
            if len(Z) == 2:
                if not residual(F, g):
                    return
                i, j = Z
                if Z in D:
                    U = add(F, D[Z])
                    assert U is None or not residual(U, g)
                U = add(F, lift(A[i] - A[j], V))
                assert U is None or not residual(U, g)
                out.append((a, b, str(u), str(v), S, Z))
                return
            for e in G:
                if S and S[-1] >= e:
                    continue
                if not (e[0] in Z and e[1] in Z):
                    continue
                U = add(F, D[e])
                if U is not None:
                    rec(tuple(i for i in Z if i not in e), U, S + (e,))

        rec(Y, (), ())
    return out


def fit(X, goal):
    A = sp.Matrix(X)
    b = sp.Matrix(goal)
    if A.rank() != A.row_join(b).rank():
        return False
    return all(sp.simplify(x) != 0 for x in A.gauss_jordan_solve(b)[0])


def plane():
    counts = Counter()
    rank = Counter()
    C = [y for y in range(16) if y not in (0, 4, 8)]
    for q, d in product(range(4), product(range(1, 4), repeat=3)):
        J = (4, 8, 12 + q)
        K = tuple(x ^ e for x, e in zip(J, d))
        I = tuple(
            tuple(sorted(set(range(4 * i, 4 * i + 4)) - {x, y}))
            for i, (x, y) in enumerate(zip(J, K), start=1)
        )
        A, B = [bridge(x, y, z, 2) for x, y, z in (J, K)]
        U = [bridge(i, *r, 0) for i, r in enumerate(I, 1)]
        V = [
            [x - y for x, y in zip(bridge(i, *r, 1), Z)]
            for i, (r, Z) in enumerate(zip(I, U), 1)
        ]

        def equations(edge, A=A, B=B, U=U, V=V):
            if len(edge) == 1:
                if any(F[edge[0]] != 1 for F in (A, B)):
                    return
                values = (1,)
            else:
                x, y = edge
                piv = next((F for F in (A, B) if F[x] != F[y]), None)
                if piv is None:
                    if A[x] == B[x] == 1:
                        return (None, None, None)
                    return
                values = (1 - piv[y], piv[x] - 1)
            if not all(values):
                return

            def eval1(R):
                return sum(u * R[j] for u, j in zip(values, edge))

            if eval1(A) != eval1(B) or eval1(A) != sum(values):
                return
            L = []
            for U0, V0 in zip(U, V):
                i, j = sum(values) - eval1(U0), eval1(V0)
                if bool(i) != bool(j):
                    return
                L.append(Fraction(i, j) if j else None)
            return tuple(L)

        L = {e: equations(e) for k in (1, 2) for e in choose(C, k)}

        def visit(known, marks, pairs, X, limit, A=A, B=B, U=U, V=V, L=L):
            if len(pairs) == limit:
                rows = [A, B] + [
                    [x + t * y for x, y in zip(u, v)]
                    for u, v, t in zip(U, V, known)
                    if t
                ]
                for i, j in pairs:
                    if A[i] == A[j] and not fit(
                        [[1, 1]] + [[F[i], F[j]] for F in rows], [1] * (len(rows) + 1)
                    ):
                        return
                counts[f"{marks}/{limit}"] += 1
                if marks == 3:
                    assert limit == 3 and all(
                        A[i] == B[i] == A[j] == B[j] == 1 for i, j in pairs
                    )
                else:
                    assert limit < 3 and sum(t in (-2, 2) for t in known) >= 2
                    if limit == 2:
                        ok = 0
                        for V0 in choose(X, 3):
                            if not fit(
                                [[1] * 3] + [[F[i] for i in V0] for F in rows],
                                [1] * (len(rows) + 1),
                            ):
                                continue
                            m = sp.Matrix(
                                [[F[i] - 1 for i in X if i not in V0] for F in rows]
                            )
                            r = m.rank()
                            assert r == 4
                            rank[r] += 1
                            ok += 1
                        assert ok == 1
                return
            for e in choose(X, 2):
                if pairs and pairs[-1] >= e:
                    continue
                if L[e] is not None and not any(
                    u and v and u != v for u, v in zip(known, L[e])
                ):
                    visit(
                        tuple(u or v for u, v in zip(known, L[e])),
                        marks,
                        pairs + (e,),
                        [x for x in X if x not in e],
                        limit,
                    )

        for k in (3, 4):
            visit((None,) * 3, 3, (), C, k)
        for i in C:
            if L[i,] is not None:
                for k in (1, 2, 3):
                    visit(L[i,], 4, (), [j for j in C if j != i], k)
    return counts, rank


def profiles(r):
    # Enumerate ranked partitions first, then vary sizes.
    out = []
    options = [(), ((2, 3),), ((2, 4),), ((3, 5),), ((2, 3), (2, 3))]
    for parts in options:
        m = r - sum(x for x, y in parts)
        d = m + sum(y for x, y in parts)

        def fill(i, left, slots, m=m, parts=parts, d=d):
            if i == m + len(parts):
                a, b = slots[:m], slots[m:]
                k = a.count(1)
                if k > (1 if r < 9 else 6):
                    return
                if r == 9:
                    assert k >= 2
                    if k == 2:
                        assert d == 9 and a.count(2) == 7
                    if k == 3:
                        assert a.count(2) >= 14 - d
                elif r == 6 and d == 8:
                    assert len(a) >= 2
                elif r == 6 and not k and a.count(2) < 2:
                    assert a == (2, 3, 3, 3) and b == (5,)
                out.append((d, a, b))
                return
            lo = (
                (1 if i == 0 else slots[-1])
                if i < m
                else (parts[0][1] + 2 if i == m else slots[-1])
            )
            for n in range(lo, left + 1):
                fill(i + 1, left - n, slots + (n,))

        fill(0, 16, ())
    return out


def halves():
    answers = set()
    for d, sc, ex in profiles(6):
        if d == 8:
            continue
        L = sc + ex

        def rec(S, pos, neg, L=L, sc=sc):
            i = len(S)
            if i == len(L):
                A = tuple(sorted(S[: len(sc)]))
                u, v, h = map(A.count, [(1, 0), (2, 0), (1, 2)])
                if u:
                    assert v + h >= 2
                else:
                    assert v == 2 and h >= 2
                answers.add((A, S[len(sc) :]))
                return
            for b in range(min(neg, L[i]) + 1):
                a = L[i] - b
                if b == 1 or not 1 <= a <= pos:
                    continue
                if i >= len(sc) and (a < 2 or a + (1 if 2 <= b <= 3 else b) < 5):
                    continue
                rec(S + ((a, b),), pos - a, neg - b)

        rec((), 8, 8)
    return len(answers)


def lines():
    # Build all spreads as exact covers, with all possible choices of negatives.
    groups = [T for T in choose(range(1, 16), 3) if T[0] ^ T[1] == T[2]]

    def cover(Z, L):
        if not Z:
            yield L
            return
        for g in groups:
            if min(Z) in g and Z.issuperset(g):
                yield from cover(Z.difference(g), L + (g,))

    H = walsh()
    obs = {}
    for g in groups:
        for i in g:
            f = sum((1 - 2 * (x == i)) * H[x] for x in g)
            assert set(f) == {1, -3}
            obs[g, i] = sum(1 << int(j) for j in np.flatnonzero(f == -3))
    cnt = Counter()
    for L in cover(set(range(1, 16)), ()):
        for negative in product(*L):
            D = [obs[g, i] for g, i in zip(L, negative)]
            for a, b, v in choose(D, 3):
                if a & b & v:
                    n = ((a ^ b ^ v) & ~(a & b & v)).bit_count()
                    assert n == 9
                    break
            else:
                n = sum(sum((d >> j) & 1 for d in D) == 2 for j in range(16))
                assert n == 10
            cnt[n] += 1
    return cnt


def walsh():
    H = np.ones((1, 1), dtype=int)
    for _ in range(4):
        H = np.block([[H, H], [H, -H]])
    assert H.tolist() == [[chi(i, j) for i in range(16)] for j in range(16)]
    return H


def positive():
    P = ((0, 1, 15), (8, 5, 3), (4, 12, 2, 9, 13), (10, 6, 14, 11, 7))
    Q = (
        (8,),
        (4,),
        (1,),
        (5,),
        (13,),
        (3,),
        (11,),
        (15,),
        (2, 10, 9),
        (12, 7),
        (6, 14),
    )
    signs = (6, 6, -6, 6, -6, 6, -6, 6)
    costs = [(u,) for u in signs] + [(2, 2, -2), (3, 3), (3, -3)]

    def local(G, vals):
        L = np.zeros((len(G), 16), dtype=int)
        R = L.copy()
        for i, g in enumerate(G):
            L[i, list(g)] = 1
            R[i, list(g)] = vals[i]
        return L, R

    L, R = local(P, (1, 1, -1, -1))
    C, D = local(Q, costs)
    H = walsh()
    for U in (D, D.copy()):
        wrong = U is not D
        if wrong:
            U[-1, 14] += 1
        Y = np.zeros((44, 44), dtype=int)
        for i, j in product(range(16), repeat=2):
            Y += H[i, j] * np.outer(
                np.kron(L[:, i], C[:, j]), np.kron(R[:, i], U[:, j])
            )
        diff = np.count_nonzero(Y - 6 * np.eye(44, dtype=int))
        if wrong:
            assert diff > 0
        else:
            assert not diff
    return {"cells": Y.size, "zeros": Y.size - 44, "perturbed": int(diff)}


def run(times, inputs):
    hist, ranks = plane()
    return {
        "positive": positive(),
        "profiles": [len(profiles(r)) for r in (6, 9)],
        "halves": halves(),
        "lines": lines(),
        "equal": crossing(),
        "unequal": unequal(),
        "anchors": singleton(),
        "plane": hist,
        "obstruction": ranks,
        "projected": projected(),
    }
