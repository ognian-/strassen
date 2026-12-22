"""Search all affordable robust installations for two rational subspaces."""

from itertools import combinations

from ..thirty.common import old
from ..twentynine.variations import insert, rank, reduce_row, systems_for_exchange
from ..thirtytwo.common import prev
from .common import get
from functools import cache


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

    checks = 0

    @cache
    def basis(t):
        nonlocal checks
        checks += 1
        return valid(t)

    def two(t):
        return all(basis(tuple(sorted(set(t) - set(q)))) for q in combinations(t, 2))

    ans = []
    for base in get("variations")["installs"]:
        assert robust(base)
        extensions = [j for j in ids if j not in base and two(base + [j])]
        ans.append([base, [[j, price(base + [j])] for j in extensions]])
    coords = set.union(*(set(v) for v in systems[0].values()))
    front = []
    for delta in range(24):
        total = price(ids[:10]) + delta
        n = survived = 0
        wins = []
        for t in choices(10, total):
            if price(t) != total:
                continue
            n += 1
            if any(sum(j in systems[0][i] for i in t) < 3 for j in coords):
                continue
            survived += 1
            if two(t):
                wins.append(t)
        front.append([total, n, survived, wins])
        if wins:
            break
    return dict(ext=ans, front=front, checks=checks, eleven=price(ids[:11]))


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
