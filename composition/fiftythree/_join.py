"""Threshold logic for buying one response tree for two possible inherited marks."""

from functools import cache

import z3 as z

from ._serial import graph, shifts


def charges(f, a, r):
    b, x, y = shifts(f, a, r, (0, 0, 0), 1)
    return (
        b,
        int(a == 2),
        int(r == -2 and a == 0 and f == 2),
        int(r == -2 and a == 1 and f == 2),
        x,
        y,
    )


def paths(g, q, bill):
    P, roots = g

    @cache
    def branch(i, cost):
        f, m, A = P[i]
        if m >= 0:
            return bill(f, m, cost)
        return z.Or(
            *(
                z.And(
                    *(
                        branch(j, tuple(x + y for x, y in zip(cost, charges(f, a, r))))
                        for j, r in replies
                    )
                )
                for a, replies in A
            )
        )

    return branch(roots[q], (0,) * 6)


p, u, v, d, A, B = z.Reals("p u v d A B")


@cache
def leaf(cost):
    b, x, y, z0, w, t = cost
    s = b + x * p + y * u + z0 * v
    return s + w * d <= A, s + t * d <= B


def common(order, anon):
    g = graph(order, anon)

    def final(f, m, t):
        i, j = leaf(t)
        return z.And(i, j)

    left = paths(g, 2, lambda f, m, t: leaf(t)[0])
    right = paths(g, 2, lambda f, m, t: leaf(t)[1])
    joint = paths(g, 2, final)
    return z.simplify(z.And(left, right, z.Not(joint)))


def bound():
    return [p >= 0, u >= 0, v >= 0, d >= 0]
