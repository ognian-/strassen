"""The sharp eventual mark tariff for an order-two downstream game."""

from fractions import Fraction as Q
from functools import cache

import z3 as z

from ..fiftythree._serial import compose, first, graph, paired


def certificates():
    G, R = graph(2, True)
    p, u, v, d, w, l = z.Reals("p u v d w l")
    X, Y = 9 + u, 8 + v

    @cache
    def low(j, pair):
        f, b, A = G[j]
        assert f < 2
        if b >= 0:
            return 0
        return min(max(low(k, pair) + (9, 8, pair)[a] for k, r in L) for a, L in A)

    assert all(
        low(j, 17) == low(j, 500) < 500 for j, (f, _, _) in enumerate(G) if f < 2
    )
    assert [low(i, 17) for i in R[:2]] == [67, 76]
    assert first((G, R), (17, 0, 0), 0, ((0, 0),) * 3)[-1] == 85

    sizes = []

    def query(mode):
        @cache
        def term(m, n, x, r):
            base = m + n * p + ((u, v, 4)[r] if r != -1 else 0)
            if mode == "menu":
                return base
            if mode == "plain":
                return base <= w
            if mode == "mark":
                return base + x * d <= w
            return base + x * d <= w + mode

        @cache
        def test(j, m, n, x, y):
            f, b, A = G[j]
            assert f == 2

            def check(m, n, r):
                if mode == "menu":
                    h = term(m, n, 0, r)
                    return z.And(h + x * d <= w, h + y * d <= l)
                return term(m, n, max(x, y - 1), r)

            if b >= 0:
                return check(m, n, -1)

            def reply(a, k, r):
                M = m + (9, 8, 0)[a]
                N = n + (a == 2)
                if r == -2:
                    return check(M + low(k, 17), N, a)
                return test(
                    k,
                    M,
                    N,
                    x + (r == 0 and mode != "plain"),
                    y + (r == 1 and mode not in ("plain", "mark")),
                )

            return z.Or([z.And([reply(a, k, r) for k, r in L]) for a, L in A])

        t = test(R[-1], 0, 0, 0, 0)
        sizes.append(
            [str(mode), test.cache_info().currsize, term.cache_info().currsize]
        )
        test.cache_clear()
        term.cache_clear()
        return t

    def exclude(*args):
        s = z.SolverFor("QF_LRA")
        s.add(p >= 17, u >= 0, v >= 0, d >= 0, *args)
        ans = s.check()
        assert ans == z.unsat, (ans, s.model())
        return str(ans)

    mark = query("mark")
    plain = query("plain")
    high = z.Or(X >= 5 * p - 76, Y >= 5 * p - 76)
    small = z.And(X <= 5 * p - 76, Y <= 5 * p - 76)
    j = d >= 2 * p - 25
    prices = {
        "large flag": exclude(plain, high, w < 5 * p - 1),
        "small flags": exclude(plain, small, z.Or(w < X + 75, w < Y + 75)),
        "small flags and costly answer": exclude(
            mark, j, small, z.Or(w < X + 76, w < Y + 76)
        ),
        "one unit": exclude(mark, z.Not(query(1))),
        "no unit": exclude(mark, j, z.Not(query(0))),
    }
    t = d - 175
    menu = z.Or(
        z.And(w >= 493 + 2 * t, l >= 615 + 2 * t),
        z.And(w >= 522, l >= 522),
        z.And(w >= 606 + t, l >= 431),
    )
    prices["witness menu"] = exclude(
        p == 100, u == 0, v == 10, t >= 0, t <= 13, query("menu") != menu
    )
    return prices, sizes


def upper(i):
    if i == 0:
        return Q(0)
    return max(Q(23), Q(29 * i, i + 2))


def example(i):
    t = Q(29 + max(0, 9 - i), i + 2)
    h = 493 + 2 * t
    gain = 522 - h
    p = 100
    d = 175 + t
    q = p - 9
    e = d - q
    assert min(i * t, i - 9 + i * t, 31) == gain
    policy = paired(graph(2, True), (p, 0, 10), d)[-1]
    assert policy == [(h, h + 122), (522, 522), (606 + t, 431)]
    assert min(q, e - 9) == e - 9
    # The transfer bound uses 31 instead of e on the rival side.
    return [i, str(upper(i)), str(t), str(gain), [[str(x), str(y)] for x, y in policy]]


def duel(t, n):
    d = 175 + t
    q = 91
    e = d - q
    T = {}
    for a in range(n):
        for b in range(n):
            x = T[a, b - 1] if b else -9 * a
            y = T[a - 1, b] if a else 122 - 9 * b
            T[a, b] = min(max(d + x, y), q + max(x, y))
            assert T[a, b] >= (b + 1) * q + min(a * q + 31, b * e + e - 9)
    return n * n


def run(times, inputs):
    result, sizes = certificates()
    G = graph(2, True)
    sharp = paired(G, (100, 156, 5), 93)[-1]
    assert sharp == [(417, 511), (427, 420)]
    exact = []
    for i in range(1, 4):
        t = Q(38 - i, i + 2)
        U = t.denominator
        _, S, H, L = compose(
            graph(i, True), G, (100 * U, 0, 10 * U), 175 * U + t.numerator, unit=U
        )
        assert Q(H[-1] - S[-1], U) >= 522 - (493 + 2 * t)
        exact.append([i, U, S[-1], H[-1], [v[-1] for v in L]])
    return {
        "graph": len(G[0]),
        "checks": result,
        "queries": sizes,
        "unit needed": sharp,
        "small": exact,
        "trial": [example(i) for i in [*range(1, 15), 20, 50, 100, 1000]],
        "duels": sum(duel(t, 24) for t in (0, 1, 7, 13, Q(29, 11))),
    }
