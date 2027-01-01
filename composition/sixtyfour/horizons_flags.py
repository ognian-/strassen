"""Which extra rank question removes the last paid continuations?"""

import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

from ._write import emit


def population():
    masses = json.loads(
        (Path(__file__).parents[2] / "artifacts/campaign56/rankflag.json").read_text()
    )["masses"]
    groups = Counter()
    reject = set()
    for v, w in masses:
        if not all(v[:5]):
            continue
        a = tuple(j - 1 for j in v[:5])
        groups[a] += w
        if not all(v):
            reject.add(a)
    return groups, reject


def run():
    groups, red = population()
    rows = sorted(groups)
    allbits = (1 << len(rows)) - 1
    bad = sum(1 << i for i, v in enumerate(rows) if v in red)
    col = [
        [sum(1 << i for i, v in enumerate(rows) if v[j] == q) for q in range(4)]
        for j in range(5)
    ]
    tests = [
        (j, k, sum(c for x, c in enumerate(V) if k >> x & 1))
        for j, V in enumerate(col)
        for k in range(1, 8)
    ]

    def opening(a, b, k):
        return sum(1 << i for i, v in enumerate(rows) if k >> (4 * v[a] + v[b]) & 1)

    wt = [groups[v] for v in rows]

    @lru_cache(None)
    def mass(h):
        if not h:
            return 0
        return mass(h & (h - 1)) + wt[(h & -h).bit_length() - 1]

    @lru_cache(None)
    def go(h, k):
        r = h & bad
        u = h ^ r
        if not r:
            return (0, "stop")
        if not u:
            return (0, "last")
        if k == 1:
            for j, W in enumerate(col):
                if not any((c & r) and (c & u) for c in W):
                    m = sum(1 << x for x, c in enumerate(W) if c & u)
                    return (mass(h), [j + 1, m, "stop", "last"])
            return
        best = None
        seen = set()
        for j, m, v in tests:
            x = h & v
            y = h ^ x
            if not x or not y or min(x, y) in seen:
                continue
            seen.add(min(x, y))
            a = go(x, k - 1)
            if a is None:
                continue
            b = go(y, k - 1)
            if b is None:
                continue
            price = a[0] + b[0] + mass(h)
            if best is None or price < best[0]:
                best = (price, [j + 1, m, a[1], b[1]])
        return best

    assert mass(allbits) == 187489 and mass(allbits ^ bad) == 25249
    choices = []
    for a, b, k in [(1, 3, 37183), (1, 3, 60992), (1, 2, 12703), (1, 3, 4383)]:
        H = opening(a, b, k)
        win = [go(h, 4) for h in (H, H ^ allbits)]
        print(a, b, k, [w and w[0] for w in win], flush=True)
        choices.append([a + 1, b + 1, k, win])
        if all(win):
            break
    return {
        "openings": choices,
        "red": len(red),
        "all": len(rows),
        "count": go.cache_info().currsize,
    }


if __name__ == "__main__":
    emit(run)
