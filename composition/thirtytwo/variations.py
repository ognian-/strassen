"""Search all affordable robust installations for two rational subspaces."""

from itertools import combinations

from ..thirty.common import old
from ..twentynine.variations import insert, rank, reduce_row, systems_for_exchange
from .common import prev


def count(pool, systems):
    control = prev("variations")
    hist = control["hist"]
    assert (
        len(hist) == 794
        and sum(r for _, r in hist) == 946463750
        and control["bill"] == 33610
    )
    cost = {j: sum(max(1, x.bit_length()) for x in pool[j][1]) for j in systems[0]}
    ids = sorted(cost, key=lambda j: (cost[j], j))

    def valid(t):
        return all(rank([s[i] for i in t]) == 8 for s in systems)

    def robust(t):
        return all(valid([j for j in t if i != j]) for i in t)

    def price(v):
        return sum(cost[j] for j in v)

    def choices(m, limit, chosen=(), i=0):
        if not m:
            yield chosen
            return
        for j in range(i, len(ids) - m + 1):
            if price(ids[j : j + m]) > limit:
                break
            yield from choices(m - 1, limit - cost[ids[j]], chosen + (ids[j],), j + 1)

    def offers(base):
        cover = {}
        for i in ids:
            if i in base:
                continue
            cover[i] = {j for j in base if valid([k for k in base if j != k] + [i])}
        best = min(
            (price(t), t)
            for m in (1, 2)
            for t in combinations(cover, m)
            if set.union(*(cover[i] for i in t)) == set(base)
        )
        assert robust(base + best[1]) and best[0] < price(ids[:3])
        return [base, best[1], price(base) + best[0]]

    minimum = [offers(b) for b in choices(8, hist[0][0]) if valid(b)]
    assert len(minimum) == 4
    first = min(t[-1] for t in minimum)
    if first < price(ids[:10]):
        limit = first
    else:
        limit = price(ids[:10]) - 1
    # Search by increasing installation price up to the ten-row floor.
    coords = set.union(*(set(v) for v in systems[0].values()))
    for delta in range(120):
        tests = []
        total = price(ids[:9]) + delta
        if total > limit:
            break
        for t in choices(9, total):
            if price(t) != total:
                continue
            # Every column must occur at least twice.
            if any(sum(j in systems[0][i] for i in t) < 2 for j in coords):
                continue
            if robust(t):
                tests.append(t)
        if tests:
            assert total < price(ids[:10])
            return dict(
                minimum=minimum,
                optimum=total,
                installs=tests,
                ten=price(ids[:10]),
                bases=sorted([p, n] for p, n in hist if p + cost[ids[0]] <= total),
            )
    raise AssertionError(total)


def run(times, inputs):
    pool, systems, *_ = systems_for_exchange(times)
    data = old("variations")
    R = []
    for sys in systems:
        t = {}
        for i in data["prefix"]:
            assert insert(t, sys[i])
        R.append({i: reduce_row(t, sys[i]) for i in data["live"]})
    return count(pool, R)
