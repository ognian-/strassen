"""Reweight both endpoints of one edge, preserving all answer fibres."""

from functools import cache, reduce
from itertools import combinations
from collections import Counter
import numpy as np
from .common import get, past


def run(times, inputs):
    edges = past(34, "optics")["jets"]
    endpoints = sorted({x for t in edges for x in t})
    full = (1 << len(endpoints)) - 1
    cuts = [
        sum(1 << j for j, x in enumerate(endpoints) if x >> i & 1) for i in range(10)
    ]
    weights = np.array(
        [[int(x in t) for t in edges] for x in endpoints], dtype=np.int32
    )

    @cache
    def load(mask):
        if not mask:
            return np.zeros(len(edges), dtype=np.int32)
        return load(mask & (mask - 1)) + weights[(mask & -mask).bit_length() - 1]

    result = []
    shifts = np.array([-1, 0, 1, 2, 3, 4, 8, 16, 32, 64, 128], dtype=np.int32)[:, None]
    for (code, *_), (_, _, rows) in zip(past(38, "jets"), get("jets"), strict=True):
        ones = sum(
            (sum(x & t == t for t in code) % 2) << j for j, x in enumerate(endpoints)
        )
        menus = {m: s for m, s, *_ in rows}
        base = min(menus, key=int.bit_count)
        # Every added term vanishes here. Every pair of opposite answers
        # differs on an available query, even under a zero endpoint weight.
        for mask, terms in menus.items():
            assert all(all(x & t != t for x in endpoints) for t in terms)
            assert all(
                any(mask >> i & 1 and ((x ^ y) >> i & 1) for i in range(10))
                for j, x in enumerate(endpoints)
                for k, y in enumerate(endpoints)
                if (ones >> j ^ ones >> k) & 1
            )

        @cache
        def ask(g, m):
            if not (g & ones) or not (g & ~ones):
                return 0
            choices = []
            norm = 0
            for i, c in enumerate(cuts):
                h = g & c
                if m >> i & 1 and h and h != g:
                    norm |= 1 << i
            if norm != m:
                return ask(g, norm)
            for i, c in enumerate(cuts):
                if m >> i & 1:
                    choices.append(ask(g & c, m) + ask(g & ~c, m))
            w = load(g)
            return w.sum() + w * shifts + reduce(np.minimum, choices)

        prices = {m: ask(full, m) for m in menus}
        assert all(
            np.all(prices[m][1] == min(row[-1])) for row in rows for m in [row[0]]
        )
        inactive = [
            1 << i
            for i in range(10)
            if base | 1 << i in menus
            and not base >> i & 1
            and np.all(prices[base | 1 << i][1] == prices[base][1])
        ]
        records = []
        for a, b in combinations(inactive, 2):
            for m in menus:
                if m & (a | b) or m | a | b not in menus:
                    continue
                q = prices[m | a | b] - prices[m | a] - prices[m | b] + prices[m]
                diffs = [
                    [int(z), int(j), int(q[i, j])]
                    for i, t in enumerate(shifts)
                    for z in t
                    for j in np.nonzero(q[i])[0]
                ]
                records.append(
                    [
                        a,
                        b,
                        m,
                        sorted(Counter(t[0] for t in diffs).items()),
                        min(diffs, key=lambda t: abs(t[0]), default=None),
                    ]
                )
        result.append([base, inactive, ask.cache_info().currsize, records])
    return result
