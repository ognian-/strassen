"""First split or persistence under independently calibrated rows."""

from fractions import Fraction as Q

from ..fiftythree._bounds import D, I, band
from ._drift import DEN, E0, E1, EARLY, LATE, LB, UB, W0, J, check, jobs, necessary
from ._parametric import Dual

qbox = band(Q(LB, 10**8), Q(UB, 10**8))
eps = Q(1, DEN)
drift = band(-eps, eps)


def rates(lines, where):
    U = [
        tuple(I.from_number(Q(int(v), int(lines[0][0]))) for v in row) for row in lines
    ]
    box = band(*(Q(str(x)) for x in ((W0, J) if where else (E0, E1))))
    checks = {}

    def signed(key, v, s):
        assert (s * v).l > 0, (key, v)
        checks[key] = v.report()

    def gap(req, forms, tag):
        # All positive signed leaders, followed by one or two active
        # fifth candidates. The relative order of leaders can vary.
        top, level = req
        Z = [(s * f, k, s) for k, f in enumerate(forms) for s in (-1, 1)]

        def v(key):
            j, s = key
            return forms[j] * s

        here = set(level)
        lo = min(v(h).l for h in here)
        hi = max(v(h).h for h in here)
        ahead = [(g, k, s) for g, k, s in Z if g.l > hi]
        below = [(g, k, s) for g, k, s in Z if g.h < lo]
        assert len(ahead) == 5 - len(here) and len(ahead) + len(below) + len(
            here
        ) == len(Z)
        head = v(top)
        peak = min((head - g).l for g, k, s in Z if (k, s) != top)
        least = min(
            peak,
            lo,
            min(g.l - hi for g, k, s in ahead),
            min(lo - g.h for g, k, s in below),
        )
        assert least > 0
        checks[tag] = [sorted([k, s] for _, k, s in ahead), least * 10**24 // D]

    gap(((9, 1), [(1, 1)]), [x + box * y for x, y, z in U], "fixed")
    gap(
        ((8, 1), [(12, 1)] if where else [(9, -1), (10, -1)]),
        [x + box * (y + qbox * z * (1 + drift)) for x, y, z in U],
        "moving",
    )
    for j in (8, 12) if where else (8, 9, 10):
        q = Dual(qbox, 1)

        def line(i, j=j, q=q):
            x, y, z = U[i]
            return x, q * z * (1 + Dual(drift, 0, int(i == j))) + y

        def value(h, t, fixed=False, line=line):
            i, s = t
            if fixed:
                x, y, _z = U[i]
            else:
                x, y = line(i)
            return s * (h * y + x)

        def difference(h, i, s=1, value=value):
            return value(h, (i, s)) * value(h, (9, 1), True) - value(h, (8, 1)) * value(
                h, (1, 1), True
            )

        if where:
            h = Dual(box)
            e = difference(h, 12)
        else:
            x, y = line(9)
            a, b = line(10)
            signed("tie_den", (y - b).a, 1)
            h = Dual(a - x) / (y - b)
            assert h.a.inside(Q(str(E0)), Q(str(E1)))
            checks["height"] = h.a.report()
            e = difference(h, 9, -1)
        signed("slope", e.n, -1 if where else 1)
        signed(str(j), e.w, 1 if j == 9 else -1)
        h = Dual(box, 0, 1)

        # Separate the height partial from the drift by setting it to
        # a unit derivative in a coordinate held fixed by the rows.
        def height(i, s, h=h):
            def m(i, moving):
                x, y, z = U[i]
                if moving:
                    y = y + qbox * z * (1 + drift)
                return h * y + x

            return (s * m(i, 1) * m(9, 0) - m(8, 1) * m(1, 0)).w

        if where:
            signed("last", height(12, 1), 1)
        else:
            signed("up", height(10, -1), 1)
            signed("down", height(9, -1), -1)
    return checks


def consensus(ids, where):
    S = jobs()
    rows = [S[i] for i in ids]
    distinct = [len({h[i] for h in rows}) for i in range(22)]
    assert distinct == [1] * 20 + [5, 5]
    checks = [rates(L, where) for L in rows]
    for k in set(checks[0]) - {"moving", "fixed"}:
        assert all(g[k] == checks[0][k] for g in checks)
    return {
        "ids": list(ids),
        "distinct": distinct,
        "rates": {k: x for k, x in checks[0].items() if k not in ("moving", "fixed")},
        "orders": [[a["moving"], a["fixed"]] for a in checks],
    }


def run(times, inputs):
    S = jobs()
    cells = []
    exceptions = []
    for i, L in enumerate(S):
        n, v = check(L)
        cells.append(n)
        if v:
            exceptions.append([i, v])
            assert [a[0] for a in v] == ([0, 0] if i in EARLY else [1])
    assert [i for i, v in exceptions] == sorted(EARLY + LATE)
    return {
        "necessary": necessary(),
        "cells": cells,
        "exceptions": exceptions,
        "sides": [consensus(EARLY, False), consensus(LATE, True)],
    }
