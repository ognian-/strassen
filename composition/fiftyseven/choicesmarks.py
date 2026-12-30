"""Look for better order-two hidden-mark witnesses before extending terminal prices.

Prediction: retaining the invalid paths at a one-row duel substantially improves
small-order bounds. Check the downstream implication again at order three.
"""

from fractions import Fraction as Q
from functools import cache

from ..fiftythree._serial import compose, graph, paired
from .choicesbase import archive, normalized


def restricted(i, P, d, U, T, flags=True):
    # A two by two restriction with the first row reply forced to be zero.
    @cache
    def solve(B, f, named):
        alive = [x for x, b in enumerate(B) if b >= 0]
        if len(alive) == 1:
            return T[f][alive[0] // 2]
        moves = []
        for a, k in enumerate((2, 1, 3)):
            branch = []
            for x in {x & k for x in alive}:
                if not named and x >= 2:
                    continue
                C = tuple(max(-1, b - int((y & k) != x)) for y, b in enumerate(B))
                if C == B:
                    break
                cost = solve(C, f, named or a != 1)
                if f == 2 and a == 0 and x == 0:
                    cost += d
                branch.append(cost)
            else:
                if f and flags:
                    fee = (P[1], P[2], 4 * U)[a] if f == 2 else 0
                    branch.append(fee + solve(B, f - 1, named))
                moves.append((9 * U, 8 * U, P[0])[a] + max(branch))
        return min(moves)

    z = solve((i,) * 4, 2, False)
    n = solve.cache_info().currsize
    solve.cache_clear()
    return z, n


def cone(order=2):
    import z3 as z

    p, u, v, d, h, l = z.Reals("p u v d h l")
    G, R = graph(order, True)
    result = {}

    @cache
    def audit(j, t):
        f, b, A = G[j]
        assert f < 2
        if b >= 0:
            return 0
        return min(max(audit(k, t) + (9, 8, t)[s] for k, r in L) for s, L in A)

    assert all(
        audit(j, 17) == audit(j, 500) < 500 for j, (f, _, _) in enumerate(G) if f < 2
    )

    def test(a, b, large):
        @cache
        def fee(m, n, x, y, r):
            base = m + n * p + ((u, v, 4)[r] if r != -1 else 0)
            terms = []
            if a is not None:
                terms.append(base + x * d <= a)
            if b is not None:
                terms.append(base + y * d <= b)
            return z.And(*terms)

        @cache
        def low(j):
            f, b, A = G[j]
            assert f < 2
            if b >= 0:
                return 0
            return min(max(low(k) + (9, 8, 17)[t] for k, r in L) for t, L in A)

        @cache
        def feasible(j, m, n, x, y, t):
            f, w, A = G[j]
            if w >= 0:
                return fee(m, n, x, y, t)

            def cost(s, k, r):
                q = m + (9, 8, 0)[s]
                w = n + int(s == 2)
                if f == 2 and r == -2:
                    if large:
                        return fee(q + low(k), w, x, y, s)
                    return feasible(k, q, w, x, y, s)
                return feasible(
                    k,
                    q,
                    w,
                    x + (r == 0 and a is not None),
                    y + (r == 1 and b is not None),
                    t,
                )

            return z.Or(*[z.And(*[cost(s, k, r) for k, r in L]) for s, L in A])

        ans = feasible(R[2], 0, 0, 0, 0, -1)
        feasible.cache_clear()
        fee.cache_clear()
        return ans

    def check(name, *criteria):
        s = z.SolverFor("QF_LRA")
        s.add(p >= 0, u >= 0, v >= 0, d >= 0, *criteria)
        res = s.check()
        assert res == z.unsat, name
        result[name] = str(res)

    H = test(h, None, True)
    if order == 3:
        check("third", H, p >= 17, z.Not(test(h + 3, h + d + 3, True)))
        return result
    check(
        "small",
        p <= 17,
        test(h, None, False),
        test(None, l, False),
        z.Not(test(h + 9, l + 9, False)),
    )
    L = test(None, l, True)
    expensive = z.Or(u + 9 > h - 76, v + 8 > h - 76)
    x = d - 2 * p + 25
    check(
        "slack",
        H,
        p >= 17,
        x >= 0,
        h < 5 * p + 2 * x - 7,
        z.Not(test(h + 10, h + 10, True)),
    )
    check("price", H, p >= 17, expensive, x >= 8, z.Not(test(h + 10, h + 10, True)))
    check("large", H, L, p >= 17, expensive, x <= 8, z.Not(test(h + 9, l + 9, True)))

    check("flagpay", H, p >= 17, x >= 0, h < p + 70)
    return result


def lower(i):
    # Work in units 1/U, with an exceptional tariff for i=1.
    U = i + 2
    P = (100 * U, 0, 10 * U) if i > 1 else (113, 0, 30)
    d = 175 * U + 29 if i > 1 else 179
    C = paired(graph(2, True), P, d, U)
    A = (2 * i + 1) * P[0]
    h = C[2][0][0]
    assert C[2][-1][1] <= h
    S = A + h
    assert P[0] + 80 * U <= h
    gains = []
    for z in C[2]:
        score, n = restricted(i, P, d, U, [None, None, z], False)
        gains.append((score - S, n))
    gap = 31 if i == 1 else 29 * i
    assert min(t for t, _ in gains) == gap
    if i <= 3:
        _, shown, hidden, _ = compose(graph(i, True), graph(2, True), P, d, unit=U)
        assert shown[-1] == S and hidden[-1] == S + gap
    return {
        "order": i,
        "U": U,
        "P": P,
        "d": d,
        "C": C,
        "shown": S,
        "gains": gains,
        "price": str(Q(gap, U)),
    }


def controls():
    from ..fiftyfour._trinity import Triple

    terminal = paired(graph(3, True), (20, 10, 40), 28)[2]
    h = terminal[0][0]
    assert min(max(a - h, b - h - 28) for a, b in terminal) == 3
    assert paired(graph(2, True), (20, 10, 40), 28)[2] == [(120, 120)]
    assert paired(graph(2, True), (100, 156, 5), 93)[2] == [(417, 511), (427, 420)]
    shift = []
    for r in range(-5, 5):
        game = Triple((260 + r, 168, 192), 12, 16, True)
        a = game.solve((2, 1, 1))
        b = game.solve((2, 1, 1), True)
        assert len(set(b)) == 1
        shift.append([r, a, b])
    # Equal advertised ceilings. Certify the supplier with a priced query.
    values, path = Triple((65, 42, 48), 3, 4, True).solve((2, 1, 1), details=True)
    by = {}
    for _, Z, Y in path[0]:
        by.setdefault(Z[-1], []).append(Y[-1])
    assert len(by) == 2 and values == [723, 723, 723, 722]
    offers = [(x, y) for x in range(451, 458) for y in range(451, 456)]
    masks = []
    for x, y in offers:
        ok = [
            int(any(a <= x and b <= y for a, b in books))
            for _, books in sorted(by.items())
        ]
        masks.append([x - y, x + y, *ok])
    assert [6, 908, 1, 0] in masks
    return {
        "third": terminal,
        "prices": shift,
        "books": sorted(by.items()),
        "supplier": masks,
    }


def _report():
    return {
        "upper": [cone(), cone(3)],
        "proof": [lower(i) for i in range(1, 9)],
        "controls": controls(),
    }


def run(times=None, inputs=None):
    return normalized(_report())


if __name__ == "__main__":
    archive("marks", run)
