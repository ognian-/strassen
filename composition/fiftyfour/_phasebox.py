"""Disclosure windows for fixed signed locations, with independent endpoint widths."""

import z3 as z

from ..fiftythree._margin import X, constraints, e, f, fees, m
from ..fiftythree._phase import table

S, entries, _ = table()
U, W = entries[2], entries[11]
A, C = 3584 * S - U, 3584 * S - W
B = A + 512 * S
K = 8704 * S - U - W
D = K - 1024 * S
J, L = U - 256 * S, W - 256 * S
E, F = z.Reals("extentE extentF")
domain = [E >= 0, E <= 10 * S, F >= 0, F <= 10 * S, m > 0]
outside = [*domain, e >= 0, e <= E, f >= 0, f <= F]


def zones():
    # m is the requested margin. Each test gives two points of the
    # rectangle and the pointwise optimal price there.
    T = 1024 * S + 3 * m
    return [
        (C - F, C, False, [C - m], [(0, 0, T), (0, F, T)]),
        (A, A + E, False, [m - A, A + E - m], [(0, 0, T + A - m), (E, 0, T)]),
        (B, B + E, True, [512 * S], [(m - B, 0, T - 512 * S), (0, 0, T)]),
        (
            D - F,
            D + E,
            False,
            [m - D + F, D + E - m],
            [(0, F, K - F + 2 * m), (E, 0, T)],
        ),
        (
            L,
            L + F,
            True,
            [1664 * S + J - 3 * m / 2],
            [
                (0, F, 4864 * S - W - F + 2 * m + (m - J)),
                (0, 0, 6528 * S - W + 3 * m / 2),
            ],
        ),
        (
            W,
            W + F,
            True,
            [U - 8704 * S + 2 * (W + F) + m / 3],
            [(0, F, 8448 * S - 2 * (W + F) + 2 * m), (0, 0, U - 256 * S + 7 * m / 3)],
        ),
    ]


def inside(zone):
    left, right, closed, *_ = zone
    return z.And(left < m, m <= right if closed else m < right)


def budget(zone, i):
    a, b, p = zone[-1][i]
    v = zone[-2][0] if len(zone[-2]) == 1 else zone[-2][i]
    return z.And(inside(zone), e == a, f == b, X[-1] < p + v)


def find(a, b, tests):
    query = z.SolverFor("QF_LRA")
    query.add(*outside, *fees, *constraints(a, b), z.Or(*tests.values()))
    found = []
    while True:
        t = query.check()
        if t == z.unsat:
            break
        assert t == z.sat
        point = query.model()
        for (i, k), c in tests.items():
            if z.is_true(point.eval(c, model_completion=True)):
                found.append((i, k))
                query.add(z.Not(c))
                break
        else:
            raise AssertionError
    return sorted(found)


def branches():
    # For exact choice at strict crossings retain both options at a
    # continuous join and just the cheaper side at a jump.
    target = 1024 * S + 3 * m
    return [
        (C - f, target, target),
        (A + e, target, target + A + e - m),
        (B + e, target + A + e - m, target),
        (D + e - f, target, K + e - f + 2 * m),
        (L + f, 4864 * S - W - f + 2 * m + (m - J + e), 6528 * S - W - f + 3 * m / 2),
        (W + f, 8448 * S - 2 * (W + f) + 2 * m, U - e - 256 * S + 7 * m / 3),
    ]


def triggers():
    tests = {(i, k): budget(zn, k) for i, zn in enumerate(zones()) for k in (0, 1)}
    for i, (zn, (lo, p, r)) in enumerate(zip(zones(), branches(), strict=True)):
        tests[6 + i, 0] = z.And(inside(zn), m <= lo if zn[2] else m < lo, X[-1] <= p)
        tests[6 + i, 1] = z.And(inside(zn), m > lo, X[-1] <= r)
    return tests
