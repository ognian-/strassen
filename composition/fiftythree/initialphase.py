"""Prices and witnesses through all margins under endpoint perturbation."""

import z3 as z

from ._margin import (
    X,
    cases,
    constraints,
    e,
    f,
    fees,
    getq,
    h,
    m,
    ranges,
    segments,
    slopes,
    v,
    x,
    y,
)
from ._phase import generate, table


def prices(S):
    out = []
    for dom, q, solution in cases(S):
        s = z.SolverFor("QF_LRA")
        s.add(*ranges(S), dom)
        assert s.check() == z.sat
        price = 0
        for a in solution[:3]:
            s.push()
            s.add(a < 0)
            if s.check() == z.unsat:
                price += a
                s.pop()
                continue
            s.pop()
            s.push()
            s.add(a > 0)
            assert s.check() == z.unsat
            s.pop()
            price -= a
        out.append((z.simplify(dom), q, solution, z.simplify(price)))
    return out


def cheaper(S, P, bills):
    cost = X[-1]
    forbidden = z.Or(*(z.And(dom, cost < price) for dom, q, solution, price in bills))
    for mark, A, B in P:
        s = z.SolverFor("QF_LRA")
        s.add(*ranges(S), *fees, *constraints(A, B), forbidden)
        ans = s.check()
        if ans == z.sat:
            q = s.model()
            yield mark, [getq(q.eval(u)) for u in (*X, e, f)]
        else:
            assert ans == z.unsat


def coeff(p, S):
    if p is None:
        return

    def val(a, b, c):
        return getq(
            z.simplify(
                z.substitute(
                    z.RealVal(p) if isinstance(p, int) else p,
                    *[(u, z.RealVal(v)) for u, v in zip((m, e, f), (a, b, c))],
                )
            )
        )

    g = val(0, 0, 0)
    return list(map(str, [g / S, val(1, 0, 0) - g, val(0, 1, 0) - g, val(0, 0, 1) - g]))


def verify(S, P, bills):
    data = []
    last = 0
    for (dom, q, pair, bill), (stop, Q, edits) in zip(bills, segments(S), strict=True):
        assert q == Q
        A, B = next((A, B) for t, A, B in P if q == t)
        a = z.SolverFor("QF_LRA")
        if stop is not None:
            a.add(*ranges(S), stop <= last)
            assert a.check() == z.unsat
            last = stop
        a = z.SolverFor("QF_LRA")
        a.add(
            *ranges(S),
            *(var == ed for var, ed in zip((x, y, v, h), pair)),
            dom,
            z.Not(z.And(*constraints(A, B))),
        )
        assert a.check() == z.unsat, (q, a.model())
        data.append([coeff(stop, S), q, [coeff(p, S) for p in pair], coeff(bill, S)])
    return data


def run(times, inputs):
    S, P = generate()
    bills = prices(S)
    data = verify(S, P, bills)
    cheaper_cases = list(cheaper(S, P, bills))
    assert not cheaper_cases, cheaper_cases[:1]
    L = table()[1]
    return {
        "unit": S,
        "interval": [L[2], L[11]],
        "extent": 10,
        "settings": len(P),
        "policies": sum(len(A) + len(B) for q, A, B in P),
        "order": str(slopes()[1]),
        "cases": data,
    }
