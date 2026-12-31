"""Physical golden rows under all paired deletions. Exact product dimensions."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import product
from math import gcd
from pathlib import Path

from ..fiftynine.gocstepphi import indices, operator


# Fixed degree-four product basis. A repeated t adds the constant and t.
def shifts(i, j):
    k = i & j
    while True:
        yield (i ^ j) | k
        if not k:
            return
        k = (k - 1) & i & j


TABLE = [[tuple(shifts(i, j)) for j in range(16)] for i in range(16)]


def add(B, r):
    while True:
        p = next((k for k, x in enumerate(r) if x), None)
        if p is None:
            return
        if p not in B:
            d = gcd(*r) * (1 if r[p] > 0 else -1)
            B[p] = tuple(z // d for z in r)
            return
        f = B[p]
        a, b = f[p], r[p]
        r = tuple(a * x - b * y for x, y in zip(r, f, strict=True))


@cache
def mul(u, v):
    ans = [0] * 16
    for i, x in enumerate(u):
        if x:
            for j, y in enumerate(v):
                if y:
                    xy = x * y
                    for k in TABLE[i][j]:
                        ans[k] += xy
    return tuple(ans)


def hilbert(rows, cap):
    B = {}
    for v in rows:
        add(B, v)
        if len(B) == cap:
            return (cap,)
    init = tuple(B.values())
    result = [len(B)]
    while result[-1] < cap:
        old = tuple(B.values())
        B = {}
        for u, v in product(old, init):
            add(B, mul(u, v))
            if len(B) == cap:
                break
        if len(B) == result[-1]:
            break
        assert len(B) > result[-1]
        result.append(len(B))
    return tuple(result)


def run():
    data = list(operator().items())
    assert len(indices) == 16
    # Every diagonal alone is a unit in the rational algebra.
    units = [tuple(int(i == j) for j in range(16)) for i in range(16)]
    for (i, j, k, h), v in data:
        if i == j and k == h:
            B = {}
            for u in units:
                add(B, mul(u, v))
            assert len(B) == 16
    capshapes = Counter()
    examples = {}
    groups = {}
    tested = 0
    for x, y in product(range(1, 128), repeat=2):
        cap = 2 ** (2 + bool(x & 96) + bool(y & 96)) - 1
        rows = tuple(
            sorted(
                {
                    r
                    for (i, j, k, h), r in data
                    if x >> i & 1 and x >> j & 1 and y >> k & 1 and y >> h & 1
                }
            )
        )
        if rows not in groups:
            groups[rows] = hilbert(rows, cap)
        levels = groups[rows]
        key = (cap, levels)
        capshapes[key] += 1
        examples.setdefault(key, [x, y])
        tested += 1
    out = {
        "count": tested,
        "distinct": len(groups),
        "levels": [
            [c, list(h), w, examples[c, h]] for (c, h), w in sorted(capshapes.items())
        ],
    }
    mul.cache_clear()
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
