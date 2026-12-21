"""One lost physical probe and minimal blockers of shortest section optima."""

from collections import Counter

from ..twentyeight import probes as p
from ..twentyeight import search as s
from .common import old


def twice(masks, cost):
    n = len(cost)
    req = []
    for m in masks:
        # Force two incidences via one threshold clause per possible
        # assignment of a single hit. For two columns this is bipartite.
        if m.bit_count() == 1:
            req.extend([m, m << n])
        else:
            req.extend([(m ^ 1 << j) | (1 << (n + j)) for j in range(n) if m >> j & 1])
    cert = p.certificate(p.minimal(req), cost * 2, set(range(n)))
    panel = [i % n for i in cert["panel"]]
    assert all(sum(m >> i & 1 for i in panel) >= 2 for m in masks)
    return dict(cost=cert["bill"], panel=panel)


def explain(v, e, case):
    short = case[3]
    paths = s.paths(v, e)
    groups = Counter()
    short_masks = [m for m in paths if m.bit_count() <= 3]
    long = [
        m
        for m in paths
        if m.bit_count() == 4 and not any(q & m == q for q in short_masks)
    ]

    def dfs(m, left):
        if m.bit_count() + left.bit_count() < short[0]:
            return
        if not left:
            assert m.bit_count() == short[0]
            groups[tuple(q for q in long if q & m == q)] += 1
            return
        i = left & -left
        if not any((m | i) & q == q for q in short_masks):
            dfs(m | i, left - i)
        dfs(m, left - i)

    dfs(short[2], short[3] ^ short[2])
    assert sum(groups.values()) == short[1] and groups[()] == case[4][1]
    core = p.minimal({sum(1 << long.index(m) for m in row) for row in groups if row})

    def cover(rows):
        if not rows:
            return ()
        q = min(rows, key=int.bit_count)
        return min(
            (
                (long[i], *cover([m for m in rows if not m >> i & 1]))
                for i in range(len(long))
                if q >> i & 1
            ),
            key=len,
        )

    return [case[:2], short[1], groups[()], cover(core), sorted(groups.items())]


def run(times, inputs):
    z = old("probes")["joint"]
    keys = z["keyed"]["minimal"]
    assert set(keys) - set(z["pops"]["minimal"]) == {1 << 68}
    prices = p.get("probes", p.XXVI)["costs"]
    panels = [twice(keys, c) for c in [[1] * len(prices), prices]]
    changed = {
        (k, m): r
        for r in old("search")["records"]
        for k, m, _, a, b in [r]
        if a[1] != b[1]
    }
    rows = [
        explain(v, e, changed[k, m])
        for k, m, v, e in s.graphs(s.XXVI)
        if (k, m) in changed
    ]
    assert len(rows) == 19
    return dict(
        panels=panels,
        mandatory=[m.bit_length() - 1 for m in keys if m.bit_count() == 1],
        rows=rows,
    )
