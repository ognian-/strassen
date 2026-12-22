"""Search all affordable robust installations for two rational subspaces."""

from itertools import combinations

from ..thirty.common import old
from ..twentynine.variations import insert, rank, reduce_row, systems_for_exchange
from ..thirtytwo.common import prev
from .common import get
from functools import cache


def count(pool, systems, depth=24):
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
    for delta in range(56 if depth > 56 else 0, depth):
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
    if depth > 24:
        # Removing either new row leaves the robust base intact.
        # For two old erasures at least one new row must repair that pair.
        for base, res in ans:
            extra = [i for i in ids if i not in base]
            masks = {}
            for i in extra:
                masks[i] = sum(
                    1 << j
                    for j, q in enumerate(combinations(base, 2))
                    if valid([u for u in base if u not in q] + [i])
                )
            ok = [
                (price(base + [i, j]), i, j)
                for i, j in combinations(extra, 2)
                if masks[i] | masks[j] == (1 << 36) - 1
            ]
            if ok:
                cost2, i, j = min(ok)
                assert two(base + [i, j])
                res.extend([len(ok), cost2, i, j])
            else:
                res.append(0)
    if depth > 40:
        for base, res in ans:
            joint = base + res[-2:]
            offers = [(price(joint), joint)]
            for j in joint:
                for k in ids:
                    if k not in joint and cost[k] <= cost[j]:
                        item = [t for t in joint if t != j] + [k]
                        if two(item):
                            offers.append((price(item), item))
            res.append(sorted(offers))
    if depth > 56:
        for base, res in ans:
            joint = base + res[-3:-1]
            pairs = 0
            offers = []
            for a, b in combinations(joint, 2):
                survivors = [t for t in joint if t not in [a, b]]
                if not valid(survivors):
                    continue
                for i, j in combinations([k for k in ids if k not in joint], 2):
                    if cost[i] + cost[j] > cost[a] + cost[b]:
                        continue
                    pairs += 1
                    item = survivors + [i, j]
                    if two(item):
                        offers.append((price(item), a, b, i, j))
            res.append([pairs, sorted(offers)])
    return dict(ext=ans, front=front, checks=checks, eleven=price(ids[:11]))


def run(times, inputs, depth=24):
    pool, systems, *_ = systems_for_exchange(times)
    data = old("variations")
    R = []
    for sys in systems:
        t = {}
        for i in data["prefix"]:
            assert insert(t, sys[i])
        R.append({i: reduce_row(t, sys[i]) for i in data["live"]})
    return count(pool, R, depth)
