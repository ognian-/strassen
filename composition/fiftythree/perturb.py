"""Uniform signed clocks under one common, row-specific perturbation."""

from fractions import Fraction as Q

from ..fiftyone.clocks import narrow, source
from ..fiftytwo.clocks import (
    H0,
    D,
    J,
    at,
    hi,
    interval,
    lo,
    minimal,
    old,
    signs,
    value,
)
from ._pencil import inspect, shift
from .common import old as previous
from .rational import H, isolate, row


def narrow_all(S, den):
    available = [(Q(0), Q(1))]
    cuts = old("clocks")["reject"][:-1] + [[13, str(H0), 0]]
    for i, w, _ in cuts:
        L = S[i][2]
        h = Q(w)
        ok = []
        for v in (-1, 1):
            ok += narrow(shift(L, den, v), h, Q(1))
        x, y, z = L[8]
        if z:
            l, r = sorted(Q(-(x + y * h) * den, h * z * (den + v)) for v in (-1, 1))
            if l < r:
                ok.append((l, r))
        union = []
        for l, r in sorted(ok):
            if union and l <= union[-1][1]:
                union[-1] = (union[-1][0], max(union[-1][1], r))
            else:
                union.append((l, r))
        available = [
            (max(x, u), min(y, w))
            for x, y in available
            for u, w in union
            if max(x, u) < min(y, w)
        ]
    assert len(available) == 1 and Q(48242613, 10**8) < available[0][0] < available[0][
        1
    ] < Q(48242625, 10**8), [(float(x), float(y)) for x, y in available[:6]]
    return available[0]


def joint(L, den, tags, dom):
    # The same rows support the order inequalities throughout the box.
    for j, key in enumerate(tags):
        scores = {}
        for v in (-1, 1):
            F = list(signs(shift(L, den, v), j >= 2))
            G = next(f for f in F if f[-1] == key)
            for x, u in dom:
                vals = {f[-1]: value(f, x)[0] + u * value(f, x)[1] for f in F}
                a = vals[G[-1]]
                assert a > 0
                for k, b in vals.items():
                    scores.setdefault(k, []).append(b - a)
        n = 4 if j % 2 == 0 else 0
        assert sum(min(z) >= 0 for z in scores.values()) >= n + 1
        assert sum(max(z) > 0 for z in scores.values()) <= n


def test(S, den):
    a, b = interval(48242613), interval(48242625)
    cuts = narrow_all(S, den)
    groups = [{}, {}]
    total = 0
    for (j, *_), t, L in S:
        assert t > J
        count, events = inspect(L, j, den)
        total += count
        for which, v, tags, z in events:
            dom = (
                [(z, s) for s in (a, b)]
                if which
                else [
                    ((h.numerator, h.denominator, 0), s)
                    for s in (a, b)
                    for h in (H0, J)
                ]
            )
            joint(L, den, tags, dom)
            groups[which].setdefault(v, set()).add(j)
    assert all(len(d) == 1 for d in groups)
    ((W, late),) = groups[0].items()
    ((E, early),) = groups[1].items()
    p = previous("clocks")
    assert minimal(E[3:6]) == tuple(map(int, p["E"])) and minimal(W[6:12]) == tuple(
        map(int, p["W"])
    )
    assert sorted(early) == p["early"] and sorted(late) == p["late"]
    B = []
    for i in range(3):
        e = E[3 * i : 3 * i + 3]
        w = W[6 * i : 6 * i + 6]
        assert at(e, 0) < 0 < at(e, 1)
        assert all(e[1] + 2 * e[2] * s > 0 for s in (a, b))
        assert all(
            row(w, s)[1] + 2 * h * row(w, s)[2] > 0 for s in (a, b) for h in (H0, J)
        )
        assert at(row(w, 0), H0) < 0 < at(row(w, 1), J)
        assert all(at(w[1::2], h) < 0 for h in (H0, J))
        U, V, T = w[1::2]
        assert 2 * U + V * (H0 + J) + 2 * T * H0 * J < 0
        m, n = isolate(e, Q(0), Q(1), 130)
        x, y = isolate(row(w, m), H, Q(J), 130)[0], isolate(row(w, n), H, Q(J), 130)[1]
        B.append(
            list(map(str, ((lo + (hi - lo) * m) / D, (lo + (hi - lo) * n) / D, x, y)))
        )
    # Increasing perturbation lowers the early obstruction and the late
    # crossing polynomial at each fixed u,h. Both critical coordinates rise.
    F = [a - b for a, b in zip(E[:3], E[6:])]
    assert min(2 * F[0], 2 * sum(F), 2 * F[0] + F[1]) > 0
    A = [x - y for x, y in zip(W[:6], W[12:])]
    for u in (0, 1):
        v = row(A, u)
        assert (
            min(at(v, H0), at(v, J), 2 * v[0] + v[1] * (H0 + J) + 2 * v[2] * H0 * J) > 0
        )
    return {
        "den": den,
        "cuts": list(map(str, cuts)),
        "early": sorted(early),
        "late": sorted(late),
        "intervals": B,
        "cells": total,
        "E": list(map(str, E)),
        "W": list(map(str, W)),
    }


def run(times, inputs):
    return test(list(source()), 10**11)
