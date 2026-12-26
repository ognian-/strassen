"""The first loss of a common clock in the two nonidentical rows."""

from fractions import Fraction as F

from gmpy2 import mpq as Q

from ..fiftythree._bounds import D, band
from ..fortyseven.common import get
from ._clockopt import at, pair, price, root, strict_left, submul, val
from ._drift import DEN, EARLY, LATE, J, L, R, check, jobs
from ._private import BASE, J0, LIMIT, early_shift, private, q, ranks, wide, wide_signs


def changes():
    u = band(q(BASE), q(R))
    H = band(F("0.0390417"), q(J))
    assert private(6, u, H).l > private(18, u, H).h
    assert private(18, u, H).h < D * q(LIMIT)
    margin = D
    for i in range(8):
        h = band(*(q(J0 + (J - J0) * k / 8) for k in (i, i + 1)))
        margin = min(margin, private(6, u, h).l - private(18, u, h).h)
    assert margin > 0
    bounds = [early_shift(u, j) for j in EARLY]
    for k in range(2):
        a = max(bounds[i][k].h for i in (2, 3))
        assert all(t[k].l > a for i, t in enumerate(bounds) if i not in (2, 3))
    return {
        "gap": margin * 10**24 // D,
        "early": [[v.report() for v in h] for h in bounds],
    }


def private_cross(x):
    L = jobs()[18]

    def row(j, s=0):
        a, b, c = L[j]
        return a, b + s * c

    return submul(row(20, x * (1 - LIMIT)), row(9), row(8, x), row(1))


def thresholds(x, y):
    W = pair(())[1]
    u = band(q(x), q(y))
    H = band(q(price(W, x)[0]), q(price(W, y)[1]))
    a, b = private(6, u, H), private(18, u, H)
    m, n = early_shift(u, 6)[:2]
    h, k = root(private_cross(x), J0, J)[0], root(private_cross(y), J0, J)[1]
    assert val(at(W, x), k) < 0 and k < q(J)
    return {
        "nominal": H.report(38),
        "early_group": a.report(38),
        "late_group": b.report(38),
        "rank_change": m.report(38),
        "value_change": n.report(38),
        "at_limit": band(q(h), q(k)).report(38),
    }


def run(times, inputs):
    z = get("clockcaps", inputs)
    counts = []
    hot = []
    for j, U in enumerate(jobs()):
        n, g = check(U, int(LIMIT * DEN), J0)
        counts.append(n)
        if g:
            hot.append([j, g])
    assert [j for j, v in hot] == sorted(EARLY + LATE)
    controls = [ranks(j, True) for j in EARLY]
    last = [ranks(j) for j in EARLY + LATE]
    e = pair(())[0]
    table = [thresholds(*root(e, L, R))]
    for n, r in zip(z["N"], z["pairs"][0][-1], strict=True):
        x = strict_left(e, n)[0]
        assert x == Q(r[0])
        table.append(thresholds(x, x))
    return {
        "cells": counts,
        "hot": hot,
        "outer": wide(),
        "early": controls,
        "last": last,
        "signs": wide_signs(),
        "separations": changes(),
        "prices": table,
    }
