"""One fixed read across every public single-bit change."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations

from ..twentyeight import digits as d
from ..twentyeight.common_digits import certificate, minimal


@lru_cache(maxsize=256)
def measure(signals, tag):
    by = defaultdict(list)
    for k in tag:
        for i, (f, t) in enumerate(signals[k]):
            now = d.encode(t)
            future = tuple(signals[k][i ^ b][1] for b in d.ARMS)
            by[f].append((now, i, k, t, future))
    delta = [set() for _ in range(5)]
    for g in by.values():
        for (x, i, h, u, f), (y, j, k, v, r) in combinations(g, 2):
            a = x ^ y
            n = (i ^ j) << 132
            for b, p, q in zip(d.ARMS, f, r, strict=True):
                if p != q:
                    if not n & (b << 132):
                        delta[0].add(a)
                        delta[1].add(a | n)
                        delta[2].add(a | (d.encode(p) ^ d.encode(q)))
                    delta[3].add(a)
                    delta[4].add(a | n)
    return [minimal(g) for g in delta]


def run(times, inputs):
    data, tables = d.read(d.get("digits"))
    rows = []
    for tag in ((0, 2), (0, 1, 2, 3)):
        edges = [set() for _ in range(5)]
        tally = Counter()
        for x, pair in enumerate(zip(*tables)):
            if not x:
                continue
            for indices in data[3]:
                signals = tuple(
                    tuple(d.prev.signals(stack, al))
                    for stack in (d.prev.expand(side, indices) for side in pair)
                    for al in (False, True)
                )
                values = measure(signals, tag)
                for col, current in zip(edges, values, strict=True):
                    col.update(current)
                tally[tuple(0 in g for g in values)] += 1
        rows.append(
            dict(
                tag=tag,
                failed=sorted(tally.items()),
                menus=[certificate(g) for g in edges],
                free=[
                    certificate({x for x in g if not x >> 132})
                    for g in (edges[1], edges[4])
                ],
            )
        )
    return rows
