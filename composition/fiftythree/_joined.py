"""Compose the response trees before minimizing the price."""

from functools import cache
from itertools import product

import z3 as z

from ._join import charges, d, p, u, v
from ._serial import graph


def max2(a, b):
    return z.If(a > b, a, b)


def min2(a, b):
    return z.If(a < b, a, b)


def combine(iterable, high):
    t = iter(iterable)
    best = next(t)
    for x in t:
        if not best.eq(x):
            best = (max2 if high else min2)(best, x)
    return best


@cache
def fee(f, a, r, k):
    b, j, h, i, x, y = charges(f, a, r)
    return z.simplify(b + j * p + h * u + i * v + (x, y)[k] * d)


def scalar(g, C, k=0):
    P, roots = g

    @cache
    def step(j):
        f, m, offers = P[j]
        if m >= 0:
            return C[f][m]
        return combine(
            (
                combine((fee(f, a, r, k) + step(i) for i, r in replies), True)
                for a, replies in offers
            ),
            False,
        )

    return [step(i) for i in roots], step


def policies(g):
    V = scalar(g, [(z.RealVal(0),) * 2] * 3)
    P, roots = g

    @cache
    def options(i):
        f, m, offers = P[i]
        if f < 2:
            return ((V[1](i),) * 2,)
        if m >= 0:
            return ((z.RealVal(0),) * 2,)
        out = []
        for a, L in offers:
            for chosen in product(*(options(j) for j, r in L)):
                c = tuple(
                    combine(
                        (q[k] + fee(f, a, r, k) for q, (j, r) in zip(chosen, L)), True
                    )
                    for k in range(2)
                )
                out.append(c)
        return tuple(out)

    return options(roots[2]), [(v, v) for v in V[0][:2]]


def diff(i, j):
    g = graph(i, True)
    H, prefix = policies(graph(j, True))
    mark = scalar(g, prefix + [tuple(combine(q, False) for q in zip(*H))])[0][-1]
    skip = [scalar(g, prefix + [h])[0][-1] for h in H]
    return mark, skip


def thresholds(i):
    # All five valid-answer skeletons at downstream order zero.
    from ._join import bound, paths

    H, prefix = policies(graph(0, True))
    assert len(H) == 5
    h, t = z.Reals("h t")
    a, b = z.Reals("aa bb")
    ctx = [*bound(), a == prefix[0][0], b == prefix[1][0]]

    def short(j, k, r):
        b1 = z.Real(f"t{j}_{k}")
        ctx.append(b1 == r)
        return b1

    Z = [tuple(short(j, k, r) for k, r in enumerate(q)) for j, q in enumerate(H)]
    marked = tuple(short(len(Z), k, combine(q, False)) for k, q in enumerate(zip(*Z)))

    @cache
    def cash(vec):
        m, j, k, l, x, _y = vec
        return m + j * p + k * u + l * v + x * d

    def ok(pair, threshold):
        C = [(a, a), (b, b), pair]

        def bill(f, x, q):
            return cash(q) + C[f][x] <= threshold

        return z.simplify(paths(graph(i, True), 2, bill))

    ctx.extend([ok(marked, h), *(z.Not(ok(q, t)) for q in Z)])
    return ctx, h, t
