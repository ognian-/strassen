"""Minimum support prices under arbitrary coordinate partitions of Theory 150."""

from collections import Counter
from itertools import accumulate, pairwise
from math import prod

from ..eighteen.wires import partition
from ..seventeen.wires import ideal, layer_data
from ..sixteen.wires import classify
from .common import past


def block_profile(group):
    size, rank, indices = classify(group)
    l = len(indices) if rank < size else 0
    return size - l, rank - l, l


def cells(types, b):
    return {v: (sum(a), sum(a[: b + 1])) for v, a in layer_data(types).items()}


def chain(data, *, check=False):
    """Least maximizers and the exposed load at each price."""
    full = sorted(data)
    levels = [full]
    loss = [sum(m for m, r in data.values())]
    lengths = [loss[0]]
    if check:
        # Distinguish minima among all cuts, including ties and the empty ideal.
        options = [()]
        for u in full:
            pred = [u[:i] + (x - 1,) + u[i + 1 :] for i, x in enumerate(u) if x]
            options += [o + (u,) for o in options if all(v in o for v in pred)]
    while levels[-1]:
        k = len(levels)
        w = {v: m - k * r for v, (m, r) in data.items()}
        J = ideal(w)
        d = sum(w[v] for v in J)
        assert set(J) <= set(levels[-1]) and (not J) == (d == 0)
        if check:
            values = [sum(w[v] for v in o) for o in options]
            assert d == max(values)
            assert set(J) == set.intersection(
                *(set(o) for o, z in zip(options, values) if z == d)
            )
        levels.append(J)
        loss.append(d)
        lengths.append(sum(data[v][0] for v in J))
    loads = [x - y for x, y in pairwise(loss)]
    assert loads == sorted(loads, reverse=True)
    assert all(
        x > y or m == n for x, y, m, n in zip(loads, loads[1:], lengths, lengths[1:])
    )
    return {"levels": levels, "deficit": loss, "sizes": lengths, "loads": loads}


def certificate(parts, b, *, check=False):
    # The first word is the tuple of distinguished first blocks, in original order.
    terms = [list(map(block_profile, groups)) for groups in parts]
    count = prod(map(len, terms))
    main = [(*g[0], 1) for g in terms]
    D = cells(main, b)
    big = chain(D, check=check)
    # Aggregate ALL block words by the multiplicities of identical types.
    words = {(): 1}
    for alternatives in terms:
        more = Counter()
        for w, m in words.items():
            for t in alternatives:
                more[tuple(sorted((*w, t)))] += m
        words = more
    assert sum(words.values()) == count
    cost = Counter()
    size = Counter()
    prices = Counter()
    layers = Counter()
    for w, m in words.items():
        data = cells([(*t, n) for t, n in Counter(w).items()], b)
        ans = chain(data, check=check)
        prices[len(ans["loads"])] += m
        layers[tuple(x - y for x, y in zip(ans["sizes"], ans["sizes"][1:]))] += m
        for k, d in enumerate(ans["deficit"]):
            cost[k] += m * d
            size[k] += m * ans["sizes"][k]
    s = max(prices)
    assert cost[0] == 36 ** len(parts) and cost[s] == 0
    loads = [cost[k] - cost[k + 1] for k in range(s)]
    assert list(accumulate(loads)) == [cost[0] - cost[k] for k in range(1, s + 1)]
    return {
        "profiles": terms,
        "first": big,
        "blocks": count,
        "types": len(words),
        "by_price": sorted(prices.items()),
        "distinct_masks": len(layers),
        "losses": [cost[k] for k in range(s + 1)],
        "loads": loads,
        "eligibility": [size[k] - size[k + 1] for k in range(s)],
        "linear": sum(cost.values()),
    }


def run(times, inputs):
    p = past(22, "wires")["extra"][0]["winners"][0]
    parts = [partition(h) for h in p["shapes"]]
    all14 = certificate(parts, 14, check=True)
    assert [a[0] for a in all14["profiles"]] == list(map(tuple, p["params"]))
    assert all14["first"]["deficit"][2] == 22_909_656_060
    # A nonempty proper least maximizer can occur at price one
    # if some records already have singleton indicators.
    ex = partition(p["shapes"][-1])
    v = [certificate([ex] * n, n) for n in (1, 2, 7)]
    carry = certificate(
        [
            [
                [(a, d + j) for j in range(m)]
                for a in range(1, 7)
                for d in range(1, 7, m)
            ]
            for m in [2] * 9 + [3]
        ],
        2,
    )
    assert carry["first"]["loads"] == [66] * 23 + [18]
    return {"mixed": all14, "repeated": v, "carry": carry}
