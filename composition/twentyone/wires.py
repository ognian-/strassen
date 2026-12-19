"""Decode all nonempty ideals of the two- and three-position direction cubes."""

from collections import Counter
from functools import cache
from itertools import combinations_with_replacement
from math import prod

from ..eighteen.wires import BACKGROUNDS, partition, w
from ..fifteen.wires import ranks


def menu():
    # Keep every distinct cyclic type, including those lost by selecting
    # a single shape per size/rank pair.
    seeds = {}
    for seq in combinations_with_replacement(range(7), 6):
        h = seq[::-1]
        if sum(h) < 2:
            continue
        r = ranks(h)[6]
        key = (sum(h), r, 0) if r == sum(h) else w.profile(partition(h))
        seeds.setdefault(key, h)
    return seeds


def ideals(n):
    for mask in range(1, 1 << (1 << n)):
        I = tuple(j for j in range(1 << n) if mask >> j & 1)
        if any((i & j) not in I for i in I for j in range(1 << n)):
            continue
        k = sum(all(j | 1 << i in I for j in I) or all(not j >> i & 1 for j in I) for i in range(n))
        yield I, k


def certify(bg, free, seeds):
    params = bg + free
    parts = [partition(seeds[q]) for q in params]
    types = [(*q, 1) for q in params]
    n = len(params)
    data = w.layer_data(types)
    flow = w.mixed(types, n, data)
    cells = {
        sum(v << i for i, v in enumerate(k[len(bg) :])): (sum(p), sum(p[: n + 1]))
        for k, p in data.items()
    }
    costs = []
    for I, k in ideals(len(free)):
        a, b = map(sum, zip(*(cells[i] for i in I)))
        costs.append([list(I), k, w.pilot.ceil_ratio(a, b), a, b])
    assert list(map(w.profile, parts)) == list(params)
    assert w.price(parts, n) == flow["price"] == max(row[2] for row in costs)
    assert flow["box"] == max(row[2] for row in costs if row[1] == len(free))
    return dict(
        params=params,
        shapes=[seeds[t] for t in params],
        cells=[cells[i] for i in range(len(cells))],
        flow=flow,
        ideals=costs,
    )


def scan(bg, choices, m):
    p = [1]
    for c, r, _ in bg:
        p = w.multiply(p, w.coeff(c, r, 1))
    b = len(bg) + m

    @cache
    def terms(seq):
        v = p
        for c, r in seq:
            v = w.multiply(v, w.coeff(c, r, 1))
        return sum(v), sum(v[: b + 1 - m + len(seq)])

    groups = list(ideals(m))
    wins = []
    census = Counter()
    for free in combinations_with_replacement(choices, m):
        cells = []
        for i in range(1 << m):
            scale = prod(k for j, (c, r, k) in enumerate(free) if i >> j & 1)
            pair = terms(tuple((c, r) for j, (c, r, k) in enumerate(free) if not i >> j & 1))
            cells.append((pair[0] * scale, pair[1] * scale))
        prices = [0] * (m + 1)
        for I, k in groups:
            a, d = map(sum, zip(*(cells[i] for i in I)))
            prices[k] = max(prices[k], w.pilot.ceil_ratio(a, d))
        category = (
            "same"
            if len({v[:2] for v in free}) == 1
            else "equal"
            if len({c - r for c, r, k in free}) == 1
            else "mixed"
        )
        census[category] += 1
        if max(prices) > prices[m]:
            census[category + "_gap"] += 1
            if prices[0] > max(prices[1:]):
                census[category + "_essential"] += 1
            wins.append([free, prices])
    return dict(background=bg, counts=census, wins=wins)


def run(times, inputs):
    seeds = menu()
    choices = sorted(t for t in seeds if t[2])
    panels = []
    for sizes in [*BACKGROUNDS, (30, 33, 34, 34, 36, 36, 5, 6, 8, 10, 11, 12)]:
        bg = tuple((c, 24 if c in (29, 30) else min(c, 26), 0) for c in sizes)
        panels.append(scan(bg, choices, 2 if len(panels) < 3 else 3))
    pair = certify(panels[0]["background"], ((18, 17, 4), (20, 19, 7)), seeds)
    triple = certify(bg, ((18, 17, 1), (18, 17, 1), (18, 17, 3)), seeds)
    assert all(v["flow"]["price"] == 3 and v["flow"]["box"] == 2 for v in (pair, triple))
    assert all(cost <= 2 for I, k, cost, *_ in triple["ideals"] if k)
    return dict(menu=[[t, seeds[t]] for t in choices], panels=panels, pair=pair, triple=triple)
