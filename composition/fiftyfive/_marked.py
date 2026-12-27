"""Real linear tariff checks for the sixty-state order-one reply game."""

from functools import cache, reduce

import z3

from ..fiftythree._serial import graph


def certify():
    p, u, v, d = z3.Reals("p u v d")
    G, R = graph(1, True)
    assert len(G) == 60

    def charge(f, a, r):
        return (9, 8, p)[a] + ((u, v, 4)[a] if f == 2 and r == -2 else 0)

    def cost(mark):
        states = []
        for f, k, M in G:
            if k >= 0:
                states.append(z3.RealVal(0))
                continue
            trial = []
            for a, L in M:
                options = [
                    states[j] + charge(f, a, r) + (d if r == mark else 0) for j, r in L
                ]
                trial.append(reduce(lambda a, b: z3.If(a > b, a, b), options))
            states.append(reduce(lambda a, b: z3.If(a < b, a, b), trial))
        return states

    V = cost(0)
    A, B, h = [V[j] for j in R]
    l = cost(1)[R[-1]]

    def has(a, b):
        # The same action serves both marks at the same transcript. Once a
        # flag arrives these prices differ only by their already-paid sums.
        @cache
        def visit(j, shift, extra, x, y):
            f, k, M = G[j]
            C = shift + extra * p
            if f < 2 or k >= 0:
                return z3.And(C + x * d + V[j] <= a, C + y * d + V[j] <= b)
            Q = []
            for m, L in M:
                T = []
                for idx, r in L:
                    if r == -2:
                        z = charge(f, m, r) + V[idx]
                        T.append(z3.And(C + x * d + z <= a, C + y * d + z <= b))
                    else:
                        T.append(
                            visit(
                                idx,
                                shift + (9, 8, 0)[m],
                                extra + (m == 2),
                                x + (r == 0),
                                y + (r == 1),
                            )
                        )
                Q.append(z3.And(T))
            return z3.Or(Q)

        B = visit(R[-1], 0, 0, 0, 0)
        visit.cache_clear()
        return B

    def exclude(*claims):
        s = z3.SolverFor("QF_LRA")
        s.add(p >= 0, u >= 0, v >= 0, d >= 0, *claims)
        res = s.check()
        assert res == z3.unsat, (res, s.model())
        return str(res)

    cap = z3.RealVal("31/2")
    X, Y, Z = 9 + u, 8 + v, p + 4
    T = 3 * p + 22
    hard = z3.Not(has(h + cap, l + cap))
    outside = z3.Or(
        p < 17,
        h < l,
        h < 51 + X,
        h < 51 + Y,
        h < 51 + Z,
        d < 1,
        z3.Not(has(h, h + d)),
        z3.And(h < T, h < p + d + 17),
    )
    universal = exclude(hard, outside)
    baseline = exclude(p >= 17, z3.Or(A != 42, B != 51, z3.Not(has(T, T))))
    a, b = z3.Reals("a b")
    W = 2 * p + 39
    offered = z3.Or(
        z3.And(a >= W, b >= W + d), z3.And(a >= W + d, b >= W), z3.And(a >= T, b >= T)
    )
    exact = exclude(
        p >= z3.RealVal("65/2"),
        p <= 47,
        d == p + 22,
        u == 0,
        v == 0,
        has(a, b) != offered,
    )
    return {
        "graph": len(G),
        "terminal_implication": universal,
        "common": baseline,
        "sharp_segment": exact,
    }
