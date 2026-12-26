"""Lower bounds from arbitrary local histories and a uniform additive upper bound."""

from functools import cache
from itertools import product

import z3 as z

from ._vertex import anchor, metric, setup, solve
from .common import old


def limits(P):
    s, d, p, t = P
    _A, _M, D = setup(s, d)
    return D[p][0], D[p | 1 << t][0]


def live(S, inputs, bit):
    return (
        z.And(z.Or(*inputs), z.Not(z.And(*inputs)))
        if not bit
        else z.Or(*inputs)
        if S == 0
        else z.Not(z.And(*inputs))
    )


@cache
def frontier(P):
    s, d, p, t = P
    A, M, _ = setup(s, d)
    V = [z.Bool(f"x{i}") for i in range(len(A))]
    C = [[], []]
    for j in range(12 * d):
        L = [v for u, v in zip(A, V) if u >> j & 1]
        L.extend(
            z.BoolVal(bool(p >> i & 1))
            for i, m in enumerate(M)
            if i != t and m >> j & 1
        )
        assert L
        for i in range(2):
            C[i].append(live(i, L, M[t] >> j & 1))
    # Forbid the lower left rectangles successively. Every satisfiable
    # rectangle yields a replayed mask, and every proof of a floor uses unsat.
    U = []
    x, y = limits(P)
    for e in range(x, 12 * d + 1):
        k = z.Solver()
        k.add(z.AtMost(*C[0], e))
        if U:
            k.add(z.AtMost(*C[1], U[-1][1] - 1))
        r = None
        while True:
            result = k.check()
            if result == z.unsat:
                break
            assert result == z.sat
            m = k.model()
            X = sum(
                1 << j
                for j, v in enumerate(V)
                if z.is_true(m.eval(v, model_completion=True))
            )
            W = X | (p << len(A))
            f = metric(A + M, W | 1 << (len(A) + t))
            assert metric(A + M, W) == e and f >= y
            r = (e, f)
            if f == y:
                break
            k.add(z.AtMost(*C[1], f - 1))
        if r:
            U.append(r)
        if U and U[-1][1] == y:
            break
    assert U and U[-1][1] == y
    return U


@cache
def exact(u, v):
    return min(max(a + c, b + d) for a, b in frontier(u) for c, d in frontier(v))


def simple(u, v):
    return max(map(sum, zip(limits(u), limits(v))))


@cache
def follow(u, v):
    # Order the two preparations independently of the two drains.
    x, y = limits(u)
    z, w = limits(v)
    i, j, m, n = anchor(*u)[1]
    k, l, s, t = anchor(*v)[1]
    before = min(max(i + z, k + m), max(k + x, i + s))
    after = min(max(j + t, l + y), max(l + n, j + w))
    return max(before, after, m + s, n + t)


def run(times, inputs):
    S = [
        (d, p, t)
        for d in range(1, 4)
        for p in range(1 << d)
        for t in range(d)
        if not p >> t & 1
    ]
    cases = [[(s, *U) for U in S] for s in (0, 1)]
    single = [(a, limits(a), frontier(a), anchor(*a)) for H in cases for a in H]
    rows = [(a, b, simple(a, b), exact(a, b), follow(a, b)) for a, b in product(*cases)]
    assert all(x <= y <= v for _, _, x, y, v in rows)
    costs = {}
    for label in ["path", "cycle"]:
        edges = old("frequencies")[label][0]
        costs[label] = [solve(edges, C) for C in (simple, exact, follow)]
    return {
        "vertices": [(s, d, setup(s, d)) for s, d in product([0, 1], [1, 2, 3])],
        "events": single,
        "charges": rows,
        "costs": costs,
    }
