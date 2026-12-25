"""Verify the continuous parity tariffs by rational linear inequalities."""

from functools import cache

from .tariffs import game


def separation(n):
    from z3 import And, If, Or, Reals, SolverFor, sat, unsat

    G = game(n, True)
    u, p, a, s = Reals("u p a s")
    f = SolverFor("QF_LRA")
    f.add(u >= 0, p >= 0, s >= 0, a >= 0, 2 * a <= 1)
    Y = [0, s + a, s + 2 * a, s + 3 * a, s + If(3 * a <= 1, 3 * a, 1)]
    forms = (
        [
            n * p,
            (2 * n + 1) * u,
            (2 * n - 2) * u + p,
            n * a + s,
            (2 * n - 2) * u + a + s,
            n * u + 1 + s,
        ]
        if n < 3
        else [3 * p, 6 * u, 3 * a + s, 3 * u + 1 + s]
    )

    @cache
    def better(r, t, h):
        return And(*(r * u + t * p + Y[h] < q for q in forms))

    @cache
    def visit(j, r, t):
        if r >= 2 * n + 1 or t >= n:
            return False
        return Or(
            better(r, t, G[j][3]),
            *(And(*(visit(k, r + 1 - h, t + h) for k in kids)) for h, kids in G[j][4]),
        )

    f.add(visit(len(G) - 1, 0, 0))
    answer = f.check()
    if answer == sat:
        m = f.model()
        return [n, len(G), str(answer), [str(m.eval(v)) for v in (u, p, a, s)]]
    assert answer == unsat
    return [
        n,
        len(G),
        str(answer),
        visit.cache_info().currsize,
        better.cache_info().currsize,
    ]


def run(times, inputs):
    return [separation(n) for n in (1, 2, 3)]
