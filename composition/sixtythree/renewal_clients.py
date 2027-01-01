"""One authoritative membership after an actual received proof panel."""

from collections import Counter
from functools import lru_cache
from itertools import combinations

from ..sixtyone.renewal_clients import inventory, sep
from ..sixtytwo.renewal_clients import read
from ._write import emit


def trial(old):
    initial = old["opening"]
    demand = old["gaps"]
    installed = {x for x, _ in initial}
    stock, examples = inventory(read("campaign60/clients"), False)
    stock.subtract(k for _, k in initial)
    names = {
        k: [x for x in examples[k] if x not in installed] for k, n in stock.items() if n
    }
    options = sorted(names)
    received = {}
    for i in range(8):
        word = sum(((k >> i) & 1) << j for j, (_, k) in enumerate(initial))
        for t in (0, *(1 << j for j in range(len(initial)))):
            received.setdefault(word ^ t, []).append((i, int(not t)))
    received = {w: x for w, x in received.items() if len(x) > 1}

    def residual(x):
        return tuple(sorted((i, j, a + b + 1) for (i, a), (j, b) in combinations(x, 2)))

    assert all(
        any(e in residual(v) for v in received.values()) for e in map(tuple, demand)
    )

    @lru_cache(None)
    def solve(edges, missing):
        if not edges:
            return ()
        (a, b, _) = max(edges, key=lambda v: v[-1])
        used = Counter(missing)
        best = None
        for k in options:
            if used[k] >= stock[k] or not sep(k, a, b):
                continue
            rest = tuple(
                (i, j, h - sep(k, i, j)) for i, j, h in edges if h > sep(k, i, j)
            )
            if best is not None and 1 + max((h for i, j, h in rest), default=0) >= len(
                best
            ):
                continue
            s = solve(rest, tuple(sorted((*missing, k))))
            if s is not None and (best is None or len(s) + 1 < len(best)):
                best = (k, *s)
        return best

    def pose(E, k, paid):
        reject = (k,) if paid else ()
        bill = solve(tuple((i, j, d) for i, j, d in E if not sep(k, i, j)), reject)
        assert bill is not None
        a = Counter(reject)
        out = []
        for j in bill:
            out.append((names[j][a[j]], j))
            a[j] += 1
        return [k, names[k][0] if paid else None, out]

    rows = []
    for word, x in sorted(received.items()):
        E = residual(x)
        rows.append(
            [
                word,
                x,
                [pose(E, z, False) for z in (0, 48, 16, 32)],
                [pose(E, k, True) for k in options],
            ]
        )
    hist = {}
    for q in (2, 3):
        hist[q] = [
            max(len(row[q][i][2]) for row in rows) for i in range(len(rows[0][q]))
        ]
    live = [min(z, key=lambda t: (len(t[2]), t[0])) for _, _, _, z in rows]
    return {
        "opening": initial,
        "live": live,
        "cells": rows,
        "worst": hist,
        "price": max(len(v[2]) for v in live),
        "fixed": min(hist[3]),
    }


def run():
    return [trial(s) for s in read("campaign62/renewal_clients")]


if __name__ == "__main__":
    emit(run)
