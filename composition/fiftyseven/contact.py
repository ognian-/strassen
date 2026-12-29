"""Earliest complete shared-start contacts on a sixteen-site board."""

from collections import Counter
from itertools import combinations
from time import perf_counter

import numpy as np

from ..fiftyfive.oddmotion import expand, mask, opens, sectors
from ..fiftysix._oriented import record, reverse, rotate
from ..fiftysix.lagjoint import group, pair
from ..lvi_pilot.calibration import chart, lengths


def board(m=8):
    n = 2 * m
    entries = list(combinations(range(n), m))
    masks = np.array(list(map(mask, entries)))
    index = {x: i for i, x in enumerate(masks)}
    S = sectors(m)
    A = np.zeros((len(masks), len(S)), dtype=np.int64)
    pins = []
    for j, d in enumerate(S):
        for P, w in d.items():
            for x, v in expand(P).items():
                A[index[x], j] += w * v
        i = index[mask(min(opens(x) for x in d))]
        assert i == np.flatnonzero(A[:, j])[0] and abs(A[i, j]) == 1
        pins.append(i)
    assert pins == sorted(set(pins))
    assert np.array_equal(A, A[[index[rotate(int(x), n)] for x in masks]])
    assert np.array_equal(A, -A[[index[reverse(int(x), n)] for x in masks]])
    f = chart(n + 3)
    L = np.array([lengths(f, int(x), n) for x in masks])
    return masks, A, L


def triple(A, L, s, t, u, k):
    x, y, z = np.minimum(L[:, [s - 1, t - 1, u - 1]], k + 3).T
    return group(A, (x * 32 + y) * 32 + z)[1]


def efficient(A):
    return record(np.unique(A[np.any(A, axis=1)], axis=0))


def basic(m):
    masks, A, L = board(m)
    d = A.shape[1]
    result = []
    assert all(not len(group(A, col)[1]) for col in L.T)
    for k in range(m, 2 * m + 1):
        bits = efficient(A[masks < 1 << k])
        _, first = pair(A, L, 1, 2, k + 3)
        result.append([k, bits, efficient(first)])
    full = [d, []]
    k = next(k for k, w, _ in result if w == full)
    return masks, A, L, result, k


def run(times, inputs):
    result = {}
    for m in (6, 7, 8):
        s = perf_counter()
        _masks, A, L, r, k = basic(m)
        d = A.shape[1]
        data = {"dimension": d, "first": k, "levels": r}
        if m == 6:
            assert k == 8 and r[2][2] == [2, []]
        if m == 7:
            assert k == 12 and r[3][1] == [17, []]
            data["missing"] = max(
                efficient(pair(A, L, i, j, 13)[1])[0]
                for i, j in combinations(range(1, 10), 2)
            )
            assert data["missing"] == 16
            data["full_rank_failure"] = efficient(pair(A, L, 2, 8, 15)[1])
            assert data["full_rank_failure"] == [22, [21]]
        if m == 8:
            table = {}
            for level in sorted({k - 1, k, 2 * m}):
                groups = []
                for x, y in combinations(range(1, level), 2):
                    _, B = pair(A, L, x, y, level + 3)
                    groups.append([x, y, *efficient(B)])
                distribution = Counter((q, tuple(h)) for _, _, q, h in groups)
                table[str(level)] = {
                    "entries": groups,
                    "counts": [
                        [q, list(h), n] for (q, h), n in sorted(distribution.items())
                    ],
                }
            data["pairs"] = table
            data["third"] = [
                [u, *efficient(triple(A, L, 1, 2, u, k))] for u in range(3, k)
            ]
        result[str(2 * m)] = data
        times[str(2 * m)] = perf_counter() - s
    return result
