"""Two fixed sites and the exact binary comparison at the change of pair."""

from itertools import combinations

import z3 as z

from ..fiftythree._margin import X, fees
from ..fiftythree.pairphase import check, limits
from ._phasebox import E, F, J, K, S, U, W, e, f, m, outside
from .common import past
from .phaseschedule import endpoints, higher, reject


def run(times, inputs):
    units, rows = past(51, "phase")
    assert units == S
    x, y, v, h, _m, cost = X
    _a, _b, K1, H, L, _g, j = limits(S)
    low = K1 + 2 * m
    high = higher(4096 * S + m, L + 2 * m)
    r = z.If(m <= H, low, high)
    pivot = 4096 * S - K
    slab = z.And(m > pivot - E, m < pivot + F)
    both = [[], []]
    checked = []
    for pair, A, B in rows:
        t = tuple(6 * a + b for a, b in pair)
        checked.append(t)
        solver = z.SolverFor("QF_LRA")
        solver.add(*outside, *fees, v == 0, check(A, B, x, y, h))

        def unsat(*claims, solver=solver):
            solver.push()
            solver.add(*claims)
            result = solver.check()
            solver.pop()
            assert result != z.unknown
            return result == z.unsat

        assert unsat(z.Or(m > j, cost < r))
        for i, (side, other) in enumerate(((m < H, high), (m > H, low))):
            if not unsat(slab, side, cost < other):
                both[i].append(t)
        if t in ((2, 4), (4, 5)):
            if t == (2, 4):
                first = 4096 * S - U + e + m
                second = 4608 * S - W - f + m
                last = pivot + F
                expected = low
            else:
                first = higher(4096 * S, L + m)
                second = m
                last = j
                expected = high
            reject(
                m <= last,
                z.Not(
                    z.And(
                        first >= 0,
                        second >= 0,
                        first + second == expected,
                        check(A, B, first, second, 8961 * S),
                    )
                ),
            )
    assert checked == list(combinations(range(18), 2))
    assert both[0] and both[1] and set(both[0]).isdisjoint(both[1])
    worst = endpoints(r, E, 0)
    reject(m <= J - E, r > worst)
    reject(slab, z.Or(worst != 4096 * S + m, m > j, high != 4096 * S + m))
    reject(m <= pivot - E, z.Or(r != low, m > j))
    reject(m >= pivot + F, m <= J - E, r != high)
    reject(
        slab,
        z.Or(
            high - r > pivot + F - m,
            low - r > m - pivot + E,
            endpoints(high - r, 0, F) != pivot + F - m,
            endpoints(low - r, E, 0) != m - pivot + E,
        ),
    )
    return {
        "pairs": checked,
        "separation": both,
        "center": str(pivot),
        "last": str(J),
        "unit": S,
    }
