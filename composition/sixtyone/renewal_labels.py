"""LXI. Necessary common physical labels in tied Pascal purchases."""

import json
from functools import cache
from pathlib import Path

import numpy as np

from ..sixty.drift import emit
from ..sixty.renewdates import masks, prices

COUNTS = {
    (2, 3, 1, 5, 1): 1266748,
    (2, 3, 1, 4, 2): 1266824,
    (4, 4, 1, 5, 1): 1266296,
    (4, 5, 1, 6, 1): 1266148,
    (4, 6, 1, 7, 1): 1266000,
}
BIG = 10**9
ALL = (1 << 12) - 1


def run():
    data = json.loads(Path("artifacts/campaign59/sharedlengths.json").read_text())
    grid = data["grid"]
    groups = prices(grid)
    gi = np.array(grid, dtype=np.int64)
    gi[gi < 0] = BIG
    used = [tuple(int(bool(v & m)) for m in masks) for v in range(ALL + 1)]

    @cache
    def rest(x, k, b, r):
        """Keep exactly k parts. Any remaining dormant part must use the two dates r."""
        if k == 0 or x == 0:
            return 0 if not x and k == 0 and not r else BIG
        if (
            x.bit_count() < k
            or any(u > z for u, z in zip(used[x], b, strict=True))
            or sum(b) < k
        ):
            return BIG
        top = BIG
        y = z = x & (x - 1)
        while True:
            s = x ^ y
            acts = used[s]
            pair = sum(acts) == 2
            if (not pair or r == acts) and groups[s][0] < top:
                val = groups[s][0] + rest(
                    y,
                    k - 1,
                    (b[0] - acts[0], b[1] - acts[1], b[2] - acts[2]),
                    0 if pair else r,
                )
                top = min(top, val)
            if not y:
                break
            y = (y - 1) & z
        return top

    @cache
    def label(c, k, n):
        assert n in (1, 2)
        arr = np.full(len(grid), BIG)
        for s in range(ALL + 1):
            acts = used[s]
            if sum(acts) != 2:
                continue
            x = ALL ^ s
            price = rest(x, k - 1, tuple(c - u for u in acts), acts if n == 2 else 0)
            if price >= BIG:
                continue
            fees = gi[:, [i for i in range(12) if s >> i & 1]].sum(axis=1)
            np.minimum(arr, price + fees, out=arr)
        return arr

    table = []
    for row, expected in COUNTS.items():
        c, k, u, j, v = row
        a, b = label(c, k, u), label(c, j, v)
        z = a + b
        best = int(z.argmin())
        assert z[best] == expected
        table.append(
            [
                row,
                int(a.min()),
                int(b.min()),
                best,
                int(a[best]),
                int(b[best]),
                expected,
                int(np.count_nonzero(z == expected)),
            ]
        )
    return {"prices": table, "subproblems": rest.cache_info().currsize}


if __name__ == "__main__":
    emit(run())
