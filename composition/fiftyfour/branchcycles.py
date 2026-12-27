"""Minimum support readings of top-degree changes, including every survivor set."""

from itertools import combinations
from math import comb, prod

from ..liv_pilot.branches import reduce_rows


def circuit(q, a, nodes):
    # The leading coefficient of interpolation on this subset.
    return tuple(
        pow(prod(a[i] - a[j] for j in nodes if j != i), -1, q) if i in nodes else 0
        for i in range(len(a))
    )


def trials(q, a, k, star=False):
    m = len(a)
    d = m - k - 1
    assert 1 <= d < m and len(set(a)) == m
    if star:
        common = list(range(k))
        panels = [common + [k + i, k + (i + 1) % (d + 1)] for i in range(d + 1)]
    else:
        panels = [[(i + j) % m for j in range(k + 2)] for i in range(m)]
    readings = [circuit(q, a, panel) for panel in panels]
    assert all(
        (sum(pow(x, j, q) * t for x, t in zip(a, row)) % q == int(j == k + 1))
        for row in readings
        for j in range(k + 2)
    )
    assert len(reduce_rows(readings, q)) == d
    # The first k+1 coordinates are uniquely determined by the others.
    bad = 0
    first = None
    worst = d
    for v in combinations(range(len(panels)), d):
        rank = len(reduce_rows((readings[i][k + 1 :] for i in v), q))
        if rank < d:
            bad += 1
            if rank < worst:
                first = v
                worst = rank
    return [q, m, k, comb(len(panels), d), bad, worst, first]


def run(times, inputs):
    linear, cyclic, swapped, stars = [], [], [], []
    for q in (5, 7, 11, 13, 17):
        for m in range(4, min(q, 12) + 1):
            a = tuple(range(m))
            for k in range(2, m - 1):
                linear.append(trials(q, a, k))
                stars.append(trials(q, a, k, True))
                if (q - 1) % m == 0:
                    g = next(
                        t
                        for t in range(1, q)
                        if pow(t, m, q) == 1
                        and len({pow(t, i, q) for i in range(m)}) == m
                    )
                    z = tuple(pow(g, i, q) for i in range(m))
                    cyclic.append(trials(q, z, k))
                    swapped.append(trials(q, (z[1], z[0], *z[2:]), k))
    assert not any(t[4] for t in stars + cyclic)

    def report(rows):
        return {
            "instances": len(rows),
            "sets": sum(r[3] for r in rows),
            "bad_instances": sum(bool(r[4]) for r in rows),
            "failures": sum(r[4] for r in rows),
            "examples": [r for r in rows if r[4]][:6],
        }

    return {
        "columns": "field m k survivor_sets failures least_rank first_at_least_rank",
        "linear": report(linear),
        "cycle": report(cyclic),
        "exchange": report(swapped),
        "common": report(stars),
        "linear_rows": linear,
        "cycle_rows": cyclic,
        "exchange_rows": swapped,
    }
