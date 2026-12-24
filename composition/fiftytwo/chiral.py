"""Cheapest sup-norm tariff separating finite and marked responses."""

from fractions import Fraction as F
from functools import cache

import z3

from ..fortyeight.chiral import solve


def model(d, mode=0):
    return solve((2,), 4, 0, (mode, d), inspect=lambda *s: s, unbounded=True)


def constraint(data, X, t):
    pool, A, B = data

    @cache
    def higher(i):
        op, V = pool[i]
        if not op:
            return V[0] + sum(a * b for a, b in zip(V[1:], X)) > t
        return (z3.Or if op > 0 else z3.And)([higher(j) for j in V])

    return higher(A[-1]), higher(B[-1])


def values(data, X):
    pool, A, B = data

    @cache
    def val(i):
        op, V = pool[i]
        if not op:
            return V[0] + sum(a * b for a, b in zip(V[1:], X))
        return (max if op > 0 else min)(val(j) for j in V)

    return [[val(i), val(j)] for i, j in zip(A, B)]


def task(M):
    X = z3.Reals("x y z")
    prices = []
    for j, data in enumerate(M):
        a, b = constraint(data, X, z3.Real(f"h{j}"))
        prices.append(z3.Xor(a, b))
    return X, [v >= 0 for v in X] + prices


def first(M):
    X, P = task(M)
    k = z3.Real("k")
    s = z3.Optimize()
    s.add(*P, *(v <= k for v in X))
    cost = s.minimize(k)
    assert s.check() == z3.sat

    def asfrac(z):
        return F(z.as_long()) if z3.is_int_value(z) else z.as_fraction()

    ray, low, epsilon = map(asfrac, cost.lower_values())
    assert ray == 0 and epsilon > 0
    q = z3.SolverFor("QF_LRA")
    q.add(*P)
    assert q.check(*(v <= z3.RealVal(str(low)) for v in X)) == z3.unsat
    assert q.check(*(v <= z3.RealVal(str(low + F(1, 100))) for v in X)) == z3.sat
    t = [asfrac(q.model().eval(v, model_completion=True)) for v in X]
    V = [values(m, t) for m in M]
    assert all(r[-1][0] != r[-1][1] for r in V)
    return [str(low), list(map(str, t)), [[list(map(str, p)) for p in r] for r in V]]


def interval(model, root, direction):
    """Prove an interval of agreement with each affine branch by induction."""
    pool, A, B = model
    bounds = [F(1)]
    for x, u in zip(root, direction, strict=True):
        if u < 0:
            bounds.append(F(-x, u))

    @cache
    def line(i):
        op, V = pool[i]
        if not op:
            return (
                V[0] + sum(t * x for t, x in zip(V[1:], root, strict=True)),
                sum(t * u for t, u in zip(V[1:], direction, strict=True)),
            )
        choices = list(map(line, V))
        y, v = (max if op > 0 else min)(choices)
        for z, w in choices:
            if (v - w) * op < 0:
                # The two affine functions first meet here.
                bounds.append(F(z - y, v - w))
        return y, v

    a, b = line(A[-1]), line(B[-1])
    assert a > b and min(bounds) > 0
    if b[1] > a[1]:
        bounds.append(F(a[0] - b[0], b[1] - a[1]))
    return [str(min(bounds)), [str(a[0] - b[0]), str(a[1] - b[1])]]


def run(times, inputs):
    logs = []
    M = [model(d) for d in [1, 4, 9, 17]]
    for m in M:
        logs.append(first([m]))
    common = first(M[:3])
    orders = []
    for d, m in zip([1, 4, 9, 17], M):
        X = z3.Reals("x y z")
        a, b = constraint(m, X, z3.Real("turn"))
        s = z3.SolverFor("QF_LRA")
        s.add(*(v >= 0 for v in X))
        row = []
        for p, q in ((a, b), (b, a)):
            status = s.check(p, z3.Not(q))
            assert status != z3.unknown
            row.append(status == z3.sat)
        t = list(map(F, logs[len(orders)][1]))
        switched = values(model(d, 1), t)
        plain = values(model(0), t)
        orders.append(
            [
                d,
                row,
                [list(map(str, p)) for p in switched],
                [list(map(str, p)) for p in plain],
            ]
        )
    curves = []
    for z, (y, t), d, models in zip(
        [*logs, common],
        [(11, 8), (8, 1), (1, F(37, 3)), (0, F(55, 3)), (10, 2)],
        [(1, 1, -2), (1, 1, 3), (1, 0, 1), (1, 0, 1), (1, -2, -1)],
        [[v] for v in M] + [M[:3]],
        strict=True,
    ):
        root = (F(z[0]), y, t)
        assert max(root) == root[0]
        curves.append([list(map(str, root)), d, [interval(m, root, d) for m in models]])
    return {"first": logs, "common": common, "order": orders, "intervals": curves}
