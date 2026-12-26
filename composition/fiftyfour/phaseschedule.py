"""A signed support chosen before the interval endpoints. Only magnitudes adapt."""

import z3 as z

from ..fiftythree._margin import constraints, h, segments, v, x, y
from ..fiftythree._phase import generate
from ..fiftythree.initialphase import getq, prices
from ..fortyseven.common import get
from ._phasebox import (
    A,
    B,
    C,
    D,
    E,
    F,
    J,
    L,
    S,
    U,
    W,
    branches,
    e,
    f,
    inside,
    m,
    outside,
    zones,
)


def lit(p):
    return z.RealVal(p) if isinstance(p, int) else p


def endpoints(p, a, b):
    return z.substitute(lit(p), (e, lit(a)), (f, lit(b)))


def higher(x, y):
    return z.If(x >= y, x, y)


def cases_price():
    p = prices(S)
    ans = p[-1][-1]
    for domain, _, _, charge in reversed(p[:-1]):
        ans = z.If(domain, charge, ans)
    return z.simplify(ans)


def inspect(assertions):
    s = z.SolverFor("QF_LRA")
    s.add(*outside, *assertions)
    return s


def reject(*claims):
    test = inspect(claims)
    result = test.check()
    if result == z.sat:
        raise AssertionError(
            [
                str(getq(test.model().eval(r, model_completion=True)) / S)
                for r in (m, e, f, E, F)
            ]
        )
    assert result == z.unsat


def initial():
    # m is public. No e or f in an initial stopping point.
    return [
        (C - F, 0),
        (A + E, 1),
        (B, 2),
        (D + E, 1),
        (J - E, 4),
        (L, 7),
        (W, 8),
        (3456 * S, 11),
        (3584 * S, 12),
        (None, 13),
    ]


def plan(i):
    # Return sites, sign vector and the signed adaptive edits and threshold.
    data = segments(S)
    profiles = [0, 1, 2, 4, 7, 8, 11, 12, 13]
    site = data[i][1]
    sign = {0: (1, -1, -1), 2: (-1, 1, 1), 11: (-1, -1, -1), 12: (-1, -1, -1)}.get(
        i, (1, 1, 1)
    )
    assert i in profiles
    if i == 1:
        return site, sign, (m + 512 * S, 512 * S + higher(m, C - f), m, 8961 * S)
    if i == 7:
        return site, sign, (4864 * S - W - f + m, m, higher(0, m - J + e), 8961 * S)
    if i in (4, 8):
        result = list(data[i + 2][2])
        for stop, p, q in reversed(data[i : i + 2]):
            assert p == site
            result = [z.If(m <= stop, a, b) for a, b in zip(q, result, strict=True)]
        return site, sign, result
    return site, sign, data[i][2]


def check_plan(U, i, dom, p, cost, loss):
    t, signs, X0 = plan(i)
    a, b = U[t]
    assert inspect([dom]).check() == z.sat
    amounts = [s * val for s, val in zip(signs, X0[:3], strict=True)]
    bill = sum(amounts)
    reject(
        dom,
        *[a == b for a, b in zip((x, y, v, h), X0, strict=True)],
        z.Or(*[k < 0 for k in amounts], z.Not(z.And(*constraints(a, b)))),
    )
    reject(dom, z.Or(bill > cost, bill > p + loss))
    return [i, list(t), list(signs)]


def verify(U):
    p = cases_price()
    full = higher(endpoints(p, 0, 0), endpoints(p, E, 0))
    reject(p > full)
    Z = zones()
    # Endpoint roles and the lower-bound prices on each exposure.
    for i, zn in enumerate(Z):
        for k, (a, b, cost) in enumerate(zn[-1]):
            reject(inside(zn), endpoints(p, a, b) != cost)
            delta = zn[-2][0] if len(zn[-2]) == 1 else zn[-2][k]
            reject(inside(zn), delta <= 0)
        t, u, w = branches()[i]
        reject(inside(zn), m <= t, p != u)
        reject(inside(zn), m > t, p != w)
        if not zn[2]:
            reject(inside(zn), m == t, u != w)
    # The worst-bill schedule also has the smallest regret except for
    # a possible second nondominated pair on two windows.
    extra = z.If(inside(Z[0]), C - m, 0)
    reject(inside(Z[0]), z.Or(*(p0 != full for _, _, p0 in Z[0][-1])))
    charge = full + extra
    regret = sum(z.If(inside(t), t[-2][0], 0) for t in Z)
    log = []
    last = 0
    for end, i in initial():
        if end is not None:
            reject(last >= end)
        # At a continuous tie on the far edge of a strip, the next
        # support also stays exact throughout the rest of the box.
        start = m >= last if i in (2, 4) else m > last
        segment = (
            z.And(start, m < end if i == 1 else m <= end) if end is not None else start
        )
        log.append(check_plan(U, i, segment, p, charge, regret))
        last = end
    for j, i in ((1, 2), (3, 4)):
        t = Z[j]
        a, b = t[-2]
        v0, v1 = t[-1][0][2], t[-1][1][2]
        reject(inside(t), z.Or(v0 + a != full, v1 != full))
        log.append(check_plan(U, i, inside(t), p, full + b, b))
    # Corner tests miss the largest regret on III. The exposing point
    # there is e=m-B. Prove what the standard schedule reports on corners.
    t = Z[2]
    base = 1024 * S + 3 * m
    reject(
        inside(t),
        z.Or(
            base - endpoints(p, E, 0) != m - A - E,
            base - endpoints(p, E, F) != m - A - E,
            base != endpoints(p, 0, 0),
            base != endpoints(p, 0, F),
        ),
    )
    return log


def run(times, inputs):
    S0, rows = generate()
    p = get("phasesets", inputs)
    assert S0 == S and len(rows) == p["triples"]
    proofs = verify({t: (a, b) for t, a, b in rows})
    return {
        "proofs": proofs,
        "nominal": [S, U, W],
        "bound_counts": [list(map(len, t)) for t in p["bounds"]],
        "optimal_counts": [list(map(len, t)) for t in p["optima"]],
    }
