"""Close the small-denominator gap and identify the first Farey cap."""

from functools import cache

from gmpy2 import mpq as Q

from ..fortyseven.common import get
from ._clocklow import GRID, full
from ._clockopt import at, pair, strict_left, val
from ._drift import coeff, jobs, old, screen


def axis():
    rows = jobs()[40]

    def order(q):
        return sorted(
            [
                (s * x, s * (y + q * z), (i, s))
                for i, (x, y, z) in enumerate(rows)
                for s in (-1, 1)
            ],
            reverse=True,
        )

    p, r = order(0), order(1)
    a, b, _c = coeff(r[4], r[0], p[4], p[0])
    assert not a and b > 0
    return [v[2] for v in (r[4], r[0], p[4], p[0])]


@cache
def allowed(i, w):
    return screen(jobs()[i], w)


def next_cap(q, r):
    # Necessary heights of LI followed by this candidate's own
    # lower endpoint. Grant favorable choices at each height.
    boxes = [(Q(0), Q(1))]
    cuts = old("clocks")["reject"][:-1] + [[13, str(r), 0]]
    visits = 0
    for i, w, _ in cuts:
        if Q(w) > r:
            continue
        C = allowed(i, Q(w))
        boxes = [
            (max(u, x), min(v, y))
            for x, y in boxes
            for u, v in C
            if max(u, x) < min(v, y)
        ]
        visits += 1
    assert any(l <= q <= h for l, h in boxes)
    for n in range(1, 4980):
        for l, h in boxes:
            m = int((n * l).__ceil__())
            if m == q * n:
                m += 1
            if m <= h * n:
                return (
                    Q(m, n),
                    visits,
                    [[int(a * GRID), int((b * GRID).__ceil__())] for a, b in boxes],
                )
    raise AssertionError


def run(times, inputs):
    z = get("clockcaps", inputs)
    q = Q(1, 2)
    oldheight = Q(0)
    out = []
    while q.denominator < 4979:
        count, a, b, j, witness, drift = full(q, hint=13)
        assert j == 13 and a > oldheight
        assert (a, b) == witness[:2]
        tags = witness[-1]
        assert tags[1:] == ((8, 1), (1, 1), (9, 1))
        assert tags[0] == ((10, -1) if q == Q(1, 2) else (12, 1))
        assert drift == [[tags[0][0], -1], [8, -1]]
        f = witness[2]
        assert f[1] + 2 * f[2] * a > 0 and f[1] + 2 * f[2] * b > 0
        nextq, n, limits = next_cap(q, a)
        cap = int(nextq.denominator)
        assert cap > q.denominator
        if q != Q(1, 2):
            assert (
                strict_left(pair((8, 9))[0], cap - 1)[0]
                == strict_left(pair((8, 9))[0], int(q.denominator))[0]
                == q
            )
            c = at(pair((8, 12))[1], q)
            assert val(c, a) < 0 <= val(c, b)
        out.append(
            {
                "slope": str(q),
                "last": cap - 1,
                "heights": [str(a), str(b)],
                "cells": count,
                "roles": tags,
                "drift": drift,
                "cuts": n,
                "allowed": limits,
            }
        )
        q = nextq
        oldheight = b
    assert str(q) == z["fixed"][0][0]
    return {"unit": axis(), "successive": out}
