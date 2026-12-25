"""Independent endpoint changes in the original two-location class."""

from itertools import combinations

import z3 as z

from ._margin import X, e, f, fees, m, ranges, slopes
from ._phase import table
from .common import past


def terms(t, x, y):
    D = slopes()[0]
    return [
        c + (j // 4) * x + (j % 4) * y + e * D[c][0] + f * D[c][1]
        for j, c in enumerate(t)
        if c >= 0
    ]


def check(A, B, x, y, h):
    return z.And(
        [z.Or([k >= h + m for k in terms(t, x, y)]) for t in A]
        + [z.Or([z.And([k <= h for k in terms(t, x, y)]) for t in B])]
    )


def limits(S):
    L = table()[1]
    a, b = 4096 * S - L[11] - f, 4608 * S - L[2] + e
    K = a + b
    H = 4096 * S - K
    L2 = a + 768 * S
    g = 4096 * S - L2
    J = 4352 * S - b
    return a, b, K, H, L2, g, J


def run(times, inputs):
    S, P = past(51, "phase")
    assert S == table()[0]
    x, y, _v, h, _, cost = X
    a, b, K, H, L2, g, J = limits(S)
    price = z.If(m <= H, K + 2 * m, z.If(m <= g, 4096 * S + m, L2 + 2 * m))
    tested = []
    best = []
    for pair, A, B in P:
        mark = tuple(6 * k + j for k, j in pair)
        tested.append(mark)
        s = z.SolverFor("QF_LRA")
        s.add(*fees, *ranges(S), check(A, B, x, y, h), z.Or(m > J, cost < price))
        assert s.check() == z.unsat, (mark, s.model())
        if mark in [(2, 4), (4, 5)]:
            p, q, reg = (
                (b - 512 * S + m, a + 512 * S + m, m <= H)
                if mark == (2, 4)
                else (z.If(m <= g, 4096 * S, L2 + m), m, m >= H)
            )
            s = z.SolverFor("QF_LRA")
            s.add(
                *ranges(S),
                m <= J,
                reg,
                z.Not(
                    z.And(p >= 0, q >= 0, p + q == price, check(A, B, p, q, 8961 * S))
                ),
            )
            assert s.check() == z.unsat, (mark, s.model())
            best.append(mark)
    assert sorted(tested) == list(combinations(range(18), 2)) and len(best) == 2
    return {
        "unit": S,
        "pairs": len(tested),
        "examples": best,
        "extent": 10,
        "first_reordering": str(slopes()[1]),
        "parameters": [str(z.simplify(p)) for p in (a, b, K, H, L2, g, J)],
    }
