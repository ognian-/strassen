"""Follow the moving fifth-row tie using rational pencils in the slope."""

from fractions import Fraction as Q
from itertools import combinations, pairwise

from ..fiftyone.clocks import narrow, source
from .common import old

try:
    from gmpy2 import mpq as R
    from gmpy2 import mpz as Z
except ImportError:
    Z, R = int, Q

lo, hi, D = 48242620697, 48242620700, 10**11
H0 = R(390417, 10**7)
J = R(390419, 10**7)
H = J


def signs(L, fixed):
    for j, (x, y, z) in enumerate(L):
        for s in (-1, 1):
            yield (
                Z(s * x) * D,
                Z(s * y) * D + (0 if fixed else Z(s * z) * lo),
                Z(0 if fixed else s * z) * (hi - lo),
                (j, s),
            )


def value(f, p):
    x, y, z, _ = f
    a, b, c = p
    return (x * b + a * y, x * c + a * z)


def mul(u, v):
    a, b = u
    x, y = v
    return a * x, a * y + b * x, b * y


def poly(rows, l, r):
    a, b, c, d = rows
    return tuple(
        x - y
        for x, y in zip(mul(value(a, l), value(d, r)), mul(value(b, l), value(c, r)))
    )


def height(p, t):
    a, b, c = p
    return R(a, b + c * t)


def active(L, fixed, h):
    F = list(signs(L, fixed))
    p = (h.numerator, h.denominator, Z(0))

    def corners(f):
        x, y = value(f, p)
        return x, x + y, f[0] * h.denominator

    floor = sorted(min(corners(f)) for f in F)[-5]
    assert floor > 0
    return [f for f in F if max(corners(f)) >= floor]


def crossings(F, h):
    for f, g in combinations(F, 2):
        a, b, c = g[0] - f[0], f[1] - g[1], f[2] - g[2]
        if a < 0:
            a, b, c = -a, -b, -c
        if not a:
            assert b * (b + c) >= 0
            continue
        v = a * h.denominator - b * h.numerator
        w = v - c * h.numerator
        if min(v, w) >= 0:
            continue
        assert max(v, w) <= 0
        yield a, b, c


def pick(F, h, u=None):
    if u is None:
        u = R(1, 2)
    a = sorted(F, key=lambda f: f[0] + h * (f[1] + u * f[2]))
    return a[-5], a[-1]


def cell(F, G, l, r):
    m = (height(l, R(1, 2)) + height(r, R(1, 2))) / 2
    return (*pick(F, m), *pick(G, m))


def at(v, t):
    return v[0] + t * (v[1] + t * v[2])


def check_job(i, L):
    F, G = active(L, False, H), active(L, True, H)
    points = sorted(
        [
            (0, 1, 0),
            (H.numerator, H.denominator, 0),
            *crossings(F, H),
            *crossings(G, H),
        ],
        key=lambda p: (height(p, 0), height(p, 1)),
    )
    count = 0
    special = []
    for l, r in pairwise(points):
        assert height(l, 1) <= height(r, 1), (i, "order")
        if all(height(l, u) == height(r, u) for u in (0, 1)):
            continue
        rows = cell(F, G, l, r)
        count += 1
        for which, v in enumerate(
            (
                poly(rows, l, l),
                tuple(x + y for x, y in zip(poly(rows, l, r), poly(rows, r, l))),
                poly(rows, r, r),
            )
        ):
            a, b, c = v
            if not (a or b or c):
                assert which == 0 and l[0] == 0
            elif max(2 * a, 2 * a + b, 2 * (a + b + c)) > 0:
                assert which != 1, (
                    i,
                    which,
                    float(height(l, 0)),
                    float(height(r, 0)),
                    float(R(a, max(map(abs, v)))),
                    [f[-1] for f in rows],
                )
                special.append((which, v, (l, r)[which // 2], [f[-1] for f in rows]))
    return count, special


def angular(rows):
    x, y = (0, 1, 0), (1, 0, 0)
    return tuple(
        v
        for a in (
            poly(rows, x, x),
            tuple(t + w for t, w in zip(poly(rows, x, y), poly(rows, y, x))),
            poly(rows, y, y),
        )
        for v in a[:2]
    )


def minimal(v):
    from math import gcd

    d = gcd(*map(int, v))
    return tuple(int(q // d) for q in v)


def interval(uho):
    return (R(uho, 10**8) * D - lo) / (hi - lo)


def orders(L, indices, domain):
    # Verify an entire box (or moving tie) using its homogeneous corners.
    for t, index in enumerate(indices):
        F = list(signs(L, t >= 2))
        chosen = next(f for f in F if f[-1] == index)

        def vals(row):
            return [value(row, p)[0] + s * value(row, p)[1] for p, s in domain]

        v = vals(chosen)
        assert min(v) > 0
        differences = [[x - y for x, y in zip(vals(r), v)] for r in F]
        order = 4 if t % 2 == 0 else 0
        assert sum(min(row) >= 0 for row in differences) >= order + 1
        assert sum(max(row) > 0 for row in differences) <= order


def run(times, inputs):
    S = list(source())
    lower, upper = interval(48242613), interval(48242625)
    available = [(Q(0), Q(1))]
    cuts = old("clocks")["reject"][:-1] + [[13, str(H0), 0]]
    for i, v, _ in cuts:
        ok = narrow(S[i][2], Q(v), Q(1))
        available = [
            (max(x, u), min(y, w))
            for x, y in available
            for u, w in ok
            if max(x, u) < min(y, w)
        ]
    assert len(available) == 1 and Q(48242613, 10**8) < available[0][0] < available[0][
        1
    ] < Q(48242625, 10**8)
    early = {}
    late = {}
    counts = []
    assert all(t > J for _, t, _ in S)
    for (j, *_), _, L in S:
        n, events = check_job(j, L)
        counts.append(n)
        for k, v, z, r in events:
            if height(z, 0) != J:
                assert r[0] in ((9, -1), (10, -1))
                assert r[1:] == [(8, 1), (1, 1), (9, 1)]
                F = list(signs(L, False))
                x, y = [next(f for f in F if f[-1] == (w, -1)) for w in (9, 10)]
                assert all(value(x, z)[i] == value(y, z)[i] for i in [0, 1])
                assert all(
                    z[1] + z[2] * s > 0 and 0 < height(z, s) < H0
                    for s in (lower, upper)
                )
                orders(L, r, [(z, u) for u in (lower, upper)])
                early.setdefault(minimal(v), set()).add(j)
                if j == 1:
                    moving = z
            else:
                assert r == [(12, 1), (8, 1), (1, 1), (9, 1)]
                domain = [
                    ((a.numerator, a.denominator, 0), u)
                    for a in (H0, J)
                    for u in (lower, upper)
                ]
                orders(L, r, domain)
                rows = [
                    next(f for f in signs(L, h > 1) if f[-1] == t)
                    for h, t in enumerate(r)
                ]
                late.setdefault(minimal(angular(rows)), set()).add(j)
    assert len(early) == len(late) == 1
    E = next(iter(early))
    W = next(iter(late))
    assert (
        at(E, 0) < 0 < at(E, 1) and min(E[1] + 2 * E[2] * s for s in (lower, upper)) > 0
    )

    def coeff(u):
        return tuple(a + u * b for a, b in zip(W[::2], W[1::2]))

    for u in lower, upper:
        A = coeff(u)
        assert all(A[1] + 2 * A[2] * h > 0 for h in (H0, J))
    assert at(coeff(0), H0) < 0 < at(coeff(1), J)
    a, b, c = W[1::2]
    assert (
        max(a + b * x + c * x * x for x in (H0, J)) < 0
        and 2 * a + b * (H0 + J) + 2 * c * H0 * J < 0
    )

    def isolate(p, l, r):
        assert at(p, l) < 0 < at(p, r)
        for _ in range(110):
            m = (l + r) / 2
            if at(p, m) < 0:
                l = m
            else:
                r = m
        return l, r

    l, r = isolate(E, R(0), R(1))
    u, v = isolate(coeff(l), H0, J)[0], isolate(coeff(r), H0, J)[1]
    return {
        "cells": counts,
        "coarse": list(map(str, available[0])),
        "early": sorted(early[E]),
        "late": sorted(late[W]),
        "E": list(map(str, E)),
        "W": list(map(str, W)),
        "tie": list(map(str, moving)),
        "critical": [str((lo + t * (hi - lo)) / D) for t in (l, r)],
        "radius": list(map(str, [u, v])),
    }
