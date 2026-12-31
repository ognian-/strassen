"""Independent requests, one announcement calendar. Physical branching at 42 and 44."""

import json
from fractions import Fraction as Q
from functools import cache
from itertools import combinations_with_replacement, pairwise, product
from math import comb, prod

from ._power538 import HIGH, LOW, cover, lower
from ._stems import bits
from .tapes import SIX

REQUIRES = ("tapes",)


def verify(tape):
    first, *_ = tape
    target = sum(1 << j for j in SIX)
    B = sum(1 << j for j in SIX[1:3])
    C = sum(1 << j for j in SIX[3:])
    table = []
    for i, x, children in first["pairs"]["42"]["shared"]:
        y = sorted(z & target for t, z in children if (z & target).bit_count() > 1)
        table.append((x & target, y))
    assert sorted(table) == sorted([(target, []), (B + C, sorted([B, C])), (C, [C])])
    return table


def small(n):
    rows = []
    for w in product((1, 2, 3), repeat=n):
        d = prod(w)
        costs = [d]
        for j in range(1, 1 << n):
            size = prod(w[i] for i in bits(j))
            costs.append(d // size if all(w[i] > 1 for i in bits(j)) else d)
        rows.append(costs)
    best = {}

    # Adding a new menu entry takes a pointwise minimum.
    def go(t, menu, now):
        cost = sum(now)
        m = len(menu)
        entry = best.get(m)
        if entry is None or entry[0] > cost:
            best[m] = [cost, 1, menu]
        elif entry[0] == cost:
            entry[1] += 1
        for x in range(t, 1 << n):
            go(
                x + 1,
                menu + [x],
                [min(z, r[x]) for z, r in zip(now, rows, strict=True)],
            )

    go(1, [0], [r[0] for r in rows])
    assert best[1][0] == 6**n and best[1 << n][0] == 3**n
    return [[m, *item] for m, item in sorted(best.items())]


@cache
def law(k):
    # Distribution of the best volume multiplier contributed by one block.
    return [(1, 6**k - 5**k)] + [
        (x, comb(k, i) * x) for i in range(k + 1) for x in [2 ** (k - i) * 3**i]
    ]


def disjoint(lengths):
    # Sort equal multiplier breakpoints, accumulating exact CDF numerators.
    counts = [0] * len(lengths)
    total = prev = 0
    events = sorted((x, i, m) for i, k in enumerate(lengths) for x, m in law(k))
    for x, i, m in events:
        counts[i] += m
        r = prod(counts)
        assert not (r - prev) % x
        total += (r - prev) // x
        prev = r
    assert prev == 6 ** sum(lengths)
    return total, prev


def optimal(m):
    # A long block cannot outperform a fresh pair even on the event that
    # every other block is unavailable, of probability >= 6^{-(m-2)}.
    k = 1
    while 12 * 5**k * 6 ** (m - 2) >= 7 * 6**k:
        k += 1
    best, base = 1, 1
    ties = []
    for v in combinations_with_replacement(range(1, k), m - 1):
        a, b = disjoint(v)
        if a * base < best * b:
            best, base = a, b
            ties = []
        if a * base == best * b:
            ties.append(v)
    return [m, k, Q(best, base), ties]


def run(times=None, inputs=None):
    data = json.loads((inputs / "tapes.json").read_text())
    menu = verify(data)
    blocks = [optimal(m) for m in range(2, 6)]
    prefix = list(cover())
    assert (
        prefix[0][0] == 0
        and prefix[-1][1] == 2
        and all(u[1] == v[0] for u, v in pairwise(prefix))
    )
    return {
        "menu": menu,
        "joint": [small(n) for n in range(1, 5)],
        "fixed": blocks,
        "rate": [LOW, HIGH],
        "lower_margin": lower(),
        "upper": prefix,
    }
