"""One simultaneous arrangement certificate for every tied purchase and deletion."""

from fractions import Fraction as F
from functools import cache
from itertools import combinations
from math import lcm

from ..fortynine.fox import rules
from ..fortysix._cover import Z, gcd, ins
from .common import old


def run(times, inputs):
    log = old("envelope")
    ratio = F(log["bound"])
    H, _, banks = ins.covers()
    tests = {}
    for j, (pt, *_) in enumerate(log["log"]):
        for m, n, k, i in rules(H, banks, pt, ratio):
            tests.setdefault((m, n, k), (j, i))
    # Enumerate inclusion-minimal point sets until the first exclusion.
    history = []
    pts = sorted({x for x, _ in tests.values()})

    def cover():
        for h in range(1, len(pts) + 1):
            for P in combinations(pts, h):
                t = [q for q, (j, i) in tests.items() if j in P]

                # One surviving seven suffices to refute the partial certificate.
                def visit(a, m, r, *, t=t):
                    left = (1 << len(H)) - (1 << a)
                    if any(
                        (k < 0 or (m >> k) & 1)
                        and (b & m).bit_count() + min(r, (b & left).bit_count()) < n
                        for b, n, k in t
                    ):
                        return None
                    if not r:
                        return m
                    for i in range(a, len(H) - r + 1):
                        if v := visit(i + 1, m | 1 << i, r - 1):
                            return v

                v = visit(0, 0, 7)
                history.append([P, v])
                if not v:
                    return P

    P = cover()
    budget = old("fox")["remaining"]
    p, q = Z(ratio.numerator), Z(ratio.denominator)
    V = [ins.direction(F(x), F(y)) for x, y in [(0, 0), (1, 0), (0, 1)]]
    m = lcm(*(x.denominator for w in V for x in w))

    def form(z):
        a, b, c = [Z(int(m * ins.old.f.x.x.dot(z, w))) for w in V]
        return a, b - a, c - a

    basic = list(map(form, ins.old.f.bank()))
    additions = [form(ins.old.extra([j])[0]) for j in H]
    rows = basic + additions
    square = ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))

    def at(f, v):
        return f[0] * v[0] + f[1] * v[1] + f[2] * v[2]

    def half(poly, V):
        result = []
        for i, b in enumerate(V):
            a = V[i - 1]
            if a * b < 0:
                u, v = poly[i - 1], poly[i]
                t = tuple(abs(b) * x + abs(a) * y for x, y in zip(u, v))
                d = gcd(*t)
                result.append(tuple(x // d for x in t))
            if b >= 0:
                result.append(poly[i])
        return tuple(result)

    S = [sum(1 << H.index(h) for h in B) for B in banks]

    @cache
    def failures(bits, n, k):
        bad = 0
        for s in S:
            need = n - (bits & s).bit_count()
            i = -1 if k < 0 or s >> k & 1 else k
            if need <= int(i >= 0):
                continue
            bad |= violate(bits & ~s, need + 2, i)
        return bad

    @cache
    def violate(mask, need, k):
        A = [allbits] + [0] * need
        while mask:
            z = mask & -mask
            mask -= z
            c = incidence[z.bit_length() - 1]
            for j in range(need, 0, -1):
                A[j] |= A[j - 1] & c
        return (allbits if k < 0 else incidence[k]) & ~A[need]

    allbits = (1 << len(budget)) - 1
    incidence = [
        sum(1 << i for i, G in enumerate(budget) if j in G) for j in range(len(H))
    ]
    live = allbits
    failures_log = []
    cells = 0

    def verify(poly, rest, need, bits):
        nonlocal cells, live
        cells += 1
        M = [p * at(top, u) for u in poly]
        pending = []
        for j in rest:
            vals = [q * at(rows[j], u) for u in poly]
            if any(all(sign * x >= m for x, m in zip(vals, M)) for sign in [1, -1]):
                if j < len(basic):
                    need -= 1
                    if not need:
                        return
                else:
                    bits |= 1 << (j - len(basic))
            elif any(abs(x) > m for x, m in zip(vals, M)):
                pending.append((j, vals))
        bad = failures(bits, need, k) & live
        if not bad:
            return
        if not pending:
            u = tuple(map(sum, zip(*poly)))
            failures_log.append([idx, list(map(int, u)), bad.bit_count()])
            live ^= bad
            return
        vals = pending[0][1]
        sign = 1 if any(x > m for x, m in zip(vals, M)) else -1
        D = [sign * x - m for x, m in zip(vals, M)]
        assert min(D) < 0 < max(D)
        for f in (D, [-x for x in D]):
            verify(half(poly, f), [j for j, _ in pending], need, bits)

    faces = 0
    for idx, row in enumerate(rows):
        k = idx - len(basic)
        for sign in (1, -1):
            top = tuple(sign * x for x in row)
            poly = square
            for other in basic + [tuple(-x for x in row) for row in basic]:
                if other == top:
                    continue
                D = [at(top, v) - at(other, v) for v in poly]
                if max(D) <= 0:
                    break
                if min(D) < 0:
                    poly = half(poly, D)
            else:
                faces += 1
                verify(poly, range(len(rows)), 5, 0)
    return {
        "bound": log["bound"],
        "tests": [[*t, *v] for t, v in tests.items()],
        "upper": P,
        "history": history,
        "faces": faces,
        "cells": cells,
        "all": len(budget),
        "good": live.bit_count(),
        "mask": hex(live),
        "reject": failures_log,
    }
