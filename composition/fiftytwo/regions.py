"""Exact real margin in the retained two-change phase profiles."""

from fractions import Fraction as F

import z3

from .common import old


def expr(t, x, y):
    return [z + (i // 4) * x + (i % 4) * y for i, z in enumerate(t) if z >= 0]


def money(v):
    if z3.is_int_value(v):
        return F(v.as_long())
    return F(v.numerator_as_long(), v.denominator_as_long())


def q(v):
    return z3.RealVal(str(v))


def domain(A, B):
    x, y, h, m, u, v = z3.Reals("x y h m u v")
    P = [z3.Or([k >= h + m for k in expr(t, x, y)]) for t in A]
    P += [z3.Or([z3.And([k <= h for k in expr(t, x, y)]) for t in B])]
    P.extend((u >= x, u >= -x, v >= y, v >= -y))
    return (x, y, h, m, u + v), P


def buy(A, B, margin):
    (x, y, h, m, cost), P = domain(A, B)
    s = z3.Optimize()
    s.add(*P, m == q(margin))
    f = s.minimize(cost)
    if s.check() == z3.unsat:
        return
    model = s.model()
    return [money(f.lower()), *(money(model.eval(v)) for v in (x, y, h))]


def initial():
    S, p = old("phase")
    marks, A, B = next(u for u in p if u[0] == [[1, 5], [2, 1]])
    k, a, b, h = buy(A, B, 1)
    return S, p, marks, k - 2, a - 1, b - 1, h


def run(times, inputs):
    S, p, inc, K, a, b, cap = initial()
    tied = [[0, 2], [0, 4]]
    winner = [[0, 4], [0, 5]]
    L = a + 768 * S
    h1, h2, h3 = 4096 * S - K, 4096 * S - L, 4352 * S - b
    assert 0 < h1 < h2 < h3
    all_pairs = []
    for pair, A, B in p:
        (_x, _y, _h, m, cost), P = domain(A, B)
        price = z3.If(
            m <= q(h1), q(K) + 2 * m, z3.If(m <= q(h2), 4096 * S + m, q(L) + 2 * m)
        )
        expected = (
            m <= q(h1)
            if pair in (inc, tied)
            else m >= q(h1)
            if pair == winner
            else z3.BoolVal(False)
        )
        s = z3.Solver()
        s.add(
            *P,
            m > 0,
            z3.Or(m > q(h3), cost < price, z3.And(cost == price, z3.Not(expected))),
        )
        status = s.check()
        assert status == z3.unsat, (
            pair,
            status,
            s.model() if status == z3.sat else None,
        )
        all_pairs.append(pair)
        if pair not in (inc, tied, winner):
            continue
        X, Y = (
            (q(a) + m, q(b) + m)
            if pair != winner
            else (z3.If(m <= q(h2), 4096 * S, q(L) + m), m)
        )
        if pair == tied:
            X, Y = q(b - 512 * S) + m, q(a + 512 * S) + m
        good = z3.And(
            [z3.Or([k >= q(cap) + m for k in expr(t, X, Y)]) for t in A]
            + [z3.Or([z3.And([k <= q(cap) for k in expr(t, X, Y)]) for t in B])]
        )
        s = z3.Solver()
        s.add(m > 0, m <= q(h3), expected, z3.Not(z3.And(good, X + Y == price)))
        assert s.check() == z3.unsat, (pair, s.model(), h1, h2, h3)
    return {
        "pairs": all_pairs,
        "unit": S,
        "first": [tied, inc],
        "second": winner,
        "parameters": list(map(str, [a, b, K, cap, L])),
        "changes": list(map(str, [h1, h2, h3])),
    }
