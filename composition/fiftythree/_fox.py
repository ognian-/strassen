"""Common arrangement of the fifth reading relative to a named maximum."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import lcm

import numpy as np
from gmpy2 import gcd
from gmpy2 import mpz as Z

from ..fortythree import insurance as ins


@cache
def bank():
    H, _, B = ins.covers()
    V = [ins.direction(Q(x), Q(y)) for x, y in [(0, 0), (1, 0), (0, 1)]]
    m = lcm(*(x.denominator for w in V for x in w))

    def form(row):
        a, b, c = (Z(int(m * ins.old.f.x.x.dot(row, w))) for w in V)
        return a, b - a, c - a

    K = [form(v) for v in ins.old.f.bank()]
    A = [form(ins.old.extra([j])[0]) for j in H]
    assert len(K) == 18 and len(A) == 36
    return K, A, [sum(1 << H.index(j) for j in S) for S in B]


def dot(w, u):
    return w[0] * u[0] + w[1] * u[1] + w[2] * u[2]


def primitive(u):
    d = gcd(*u)
    return tuple(x // d for x in u)


def half(P, D):
    out = []
    for j, b in enumerate(D):
        a = D[j - 1]
        if a * b < 0:
            out.append(
                primitive(
                    tuple(abs(a) * x + abs(b) * y for x, y in zip(P[j], P[j - 1]))
                )
            )
        if b >= 0:
            out.append(P[j])
    assert len(out) >= 3
    return tuple(out)


@cache
def tops():
    K, A, _ = bank()
    L = []
    for i, f in enumerate(K + A):
        for sign in (-1, 1):
            t = tuple(sign * v for v in f)
            P = ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))
            for g in K:
                for s in (-1, 1):
                    h = tuple(x - s * y for x, y in zip(t, g))
                    if not any(h):
                        continue
                    y = [dot(h, v) for v in P]
                    if max(y) <= 0:
                        P = ()
                        break
                    if min(y) < 0:
                        P = half(P, y)
                if not P:
                    break
            if P:
                assert all(dot(t, u) > 0 for u in P)
                L.append((i - len(K), sign, t, P))
    return L


def regions(ratio, edges=True):
    K, A, _ = bank()
    p, q = Z(ratio.numerator), Z(ratio.denominator)
    out = defaultdict(list)
    counts = Counter()
    for i, sign, t, P in tops():
        pieces = [P]
        for f in K + A:
            for z in (-q, q):
                h = (
                    primitive(tuple(z * x - p * y for x, y in zip(f, t)))
                    if any(z * x != p * y for x, y in zip(f, t))
                    else (0, 0, 0)
                )
                V = []
                for cell in pieces:
                    y = [dot(h, v) for v in cell]
                    if min(y) < 0 < max(y):
                        V.extend([half(cell, y), half(cell, [-x for x in y])])
                    else:
                        V.append(cell)
                pieces = V
        pts = defaultdict(set)
        for cell in pieces:
            pts[2].add(primitive(tuple(map(sum, zip(*cell)))))
            if edges:
                pts[0].update(cell)
                for j, u in enumerate(cell):
                    pts[1].add(primitive(tuple(x + y for x, y in zip(u, cell[j - 1]))))
        for dim, V in pts.items():
            counts[dim] += len(V)
            for u in sorted(V):
                price = p * dot(t, u)

                def record(a, b, c=0, u=u):
                    return q * abs(dot((a, b, c), u))

                major = [record(*f) for f in K]
                if sum(d > price for d in major) >= 5:
                    continue
                minor = [record(*f) for f in A]
                for strict in (False, True):
                    if not strict and dim != 2 or strict and not edges:
                        continue
                    h = price + int(strict)
                    base = sum(d >= h for d in major)
                    if base >= 5:
                        continue
                    mask = sum(1 << j for j, d in enumerate(minor) if d >= h)
                    out[strict, max(-1, i), base, mask].append((dim, u, i, sign))
    return counts, out


def rules(out, strict=False):
    _, _, B = bank()
    rows = {}
    for (open_test, i, b, mask), D in out.items():
        if open_test != strict:
            continue
        for j, S in enumerate(B):
            m = mask & ~S
            need = 5 - b - (S & mask).bit_count()
            first = (1 << i) & ~S if i >= 0 else 0
            assert not first or first & m
            if need <= int(bool(first)):
                continue
            key = (m, first)
            if key not in rows or rows[key][0] < need + 2:
                rows[key] = (need + 2, (i, b, mask, j, D[0]))
    return sorted(
        ((M, k, r, *info) for (M, k), (r, info) in rows.items()),
        key=lambda t: (bool(t[1]), t[0].bit_count() - t[2], t[1], t[0]),
    )


def unpack(M):
    return [i for i in range(36) if M >> i & 1]


def pool():
    P = np.fromiter(combinations(range(36), 7), dtype=(np.uint8, 7))
    return (np.uint64(1) << P).sum(1)


def filter_pool(P, clauses):
    log = []
    for j, (M, k, r, *_) in enumerate(clauses):
        ok = np.bitwise_count(P & M) >= r
        if k:
            ok |= (P & k) == 0
        if not ok.all():
            P = P[ok]
            log.append((j, len(P)))
        if not len(P):
            break
    return P, log


def feasible(Q, M, k, r):
    return bool(k and not Q & k) or (Q & M).bit_count() >= r
