"""LXI. Exact announced erasures of residual translates in the octic plane."""

from functools import lru_cache
from itertools import permutations, product
from math import gcd

import numpy as np

from .observations import emit
from .strata import smith_two
from .strata_octic import BITS, E, field, gram, marked, periods


@lru_cache(maxsize=1)
def cycles():
    out = {}
    for n in (2, 3, 4):
        for rows in permutations(range(4), n):
            if rows[0] != min(rows):
                continue
            for cols in permutations(range(4), n):
                if cols[0] > cols[-1]:
                    continue
                a = np.zeros(16, dtype=np.int64)
                for k, r in enumerate(rows):
                    a[4 * r + cols[k]] = 1
                    a[4 * r + cols[k - 1]] = -1
                mask = sum(1 << int(i) for i in np.flatnonzero(a))
                assert mask not in out
                out[mask] = a
    assert len(out) == 204
    return out


def cuts(b):
    ans = {}
    for mask, coeff in cycles().items():
        x, y = (int(j) for j in coeff @ b)
        d = gcd(x, y) * (-1 if y < 0 or (y == 0 and x > 0) else 1)
        if d:
            ans[mask] = (y // d, -x // d)
    return ans


@lru_cache(maxsize=1)
def bits():
    z = np.arange(65536, dtype=np.int32)
    return z, np.array([int(i).bit_count() for i in z], dtype=np.int8)


def minimal(failures):
    z, count = bits()
    margins = np.full(len(z), 16, dtype=np.int8)
    for h in failures:
        np.minimum(margins, count[z & h], out=margins)
    witnesses = []
    for f in range(5):
        allowed = z[margins > f]
        if not len(allowed):
            break
        k = count[allowed].min()
        win = allowed[count[allowed] == k]
        x = int(win[0])
        reserve = int(win[0])
        # Number of erasures needed to defeat this actual installation.
        bad = min(failures, key=lambda i: (x & i).bit_count())
        witnesses.append([int(k), len(win), reserve, bad, bad & reserve])
    # If retirement precedes purchase, any submask of the live set is available.
    best = np.where(margins > 0, count, 17)
    for i in range(16):
        t = best.reshape(-1, 2, 1 << i)
        np.minimum(t[:, 0], t[:, 1], out=t[:, 1])
    free = []
    for f in range(4):
        live = z[count == 16 - f]
        k = best[live].max()
        free.append([int(k), int(65535 ^ live[best[live] == k][0])])
    return witnesses, free


def stock():
    a, b, c, d = marked()
    w = np.stack([a + c - d, b + c + d], axis=1)
    t = np.zeros((8, 8, 2), dtype=np.int64)
    t[:6, :6] = w.reshape(6, 6, 2)
    blocks = [cuts(t[i::2, j::2].reshape(16, 2)) for i in range(2) for j in range(2)]
    directions = sorted({v for bl in blocks for v in bl.values()})
    memo = {}
    rows = []
    for u in [None, *directions]:
        indices = []
        targets = []
        for bl in blocks:
            target = tuple(m for m in bl if bl[m] != u)
            if target not in memo:
                memo[target] = len(memo), minimal(target)
            idx, cost = memo[target]
            indices.append(idx)
            targets.append(cost[0])
        totals = [sum(q[0] for q in row) for row in zip(*targets)]
        by_index = [p[1] for _, p in memo.values()]
        free = [
            max(
                sum(by_index[i][m][0] for i, m in zip(indices, y, strict=True))
                for y in product(range(4), repeat=4)
                if sum(y) == e
            )
            for e in range(4)
        ]
        rows.append([u, indices, totals, free])
    return {"rows": rows, "certificates": [v for _, v in memo.values()]}


def arithmetic():
    om = marked()
    assert np.array_equal(om @ gram() @ om.T, 2048 * np.eye(4, dtype=np.int64))
    actions = []
    for g, h in BITS:
        im = om @ field(g, h)
        p = im @ gram() @ om.T
        assert not np.any(p % 2048)
        m = p // 2048
        assert np.array_equal(m @ om, im)
        actions.append(m.tolist())
    a, b, c, d = om
    targets = np.array([a + c - d, b + c + d])
    prices = []
    for w in targets:
        group = [field(g, h) for g, h in BITS if np.array_equal(w @ field(g, h), w)]
        n = sum(group)
        r = int(n.trace() // len(group))

        def val(u, r=r):
            return sum(i * k for i, k in enumerate(smith_two(u, r)))

        prices.append([len(group), r, val(n), val(np.vstack([n, w]))])
    return {
        "norm_prices": prices,
        "actions": actions,
        "marked_stabilizers": [
            [i for i, (g, h) in enumerate(BITS) if np.array_equal(w @ field(g, h), w)]
            for w in targets
        ],
    }


def deletion():
    # Coordinates on the 36 affine basis charges and the degree-one plane.
    p = periods()[[8 * i + j for i in E for j in E]][
        :, [8 * i + j for i in E for j in E]
    ]
    a, b, c, d = marked()
    tests = [
        np.eye(36, dtype=np.int64)[0],
        np.zeros(36, dtype=np.int64),
        a + c - d,
        b + c + d,
    ]
    values = np.vstack(tests) @ p
    values = np.column_stack([values, [0, 1, 0, 0]])
    return [np.flatnonzero(row % 2).tolist() for row in values]


def run():
    return {"stock": stock(), "arithmetic": arithmetic(), "half": deletion()}


if __name__ == "__main__":
    emit(run)
