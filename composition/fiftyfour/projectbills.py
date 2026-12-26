"""Lower prices when each label may use its own common word, and optimal final matchings."""

from heapq import heappop, heappush

import numpy as np

from ._writecost import costs, hamming, junction, legs
from .splitmixtures import CASES


def projected(c, d, C):
    link = junction(len(c))[1]
    out = np.full(d.shape[:2], 10000, dtype=int)
    out[0, 0] = 0
    heap = [(0, 0, 0)]
    while heap:
        value, x, p = heappop(heap)
        if value != out[x, p]:
            continue

        def update(y, q, w, value=value):
            k = value + int(w)
            if k < out[y, q]:
                out[y, q] = k
                heappush(heap, (k, y, q))

        for q, w in enumerate(d[x, p]):
            update(x, q, w)
        for a, y in enumerate(link[x]):
            update(int(y), p, C[x, a, p])
    for x, L in enumerate(link):
        assert np.all(out[x, :, None] <= d[x] + out[x, None, :])
        for a, y in enumerate(L):
            assert np.all(out[x] <= C[x, a] + out[y])
    assert np.all(out < 10000)
    return out


def row(c):
    data = costs(c)
    H = []
    for s, W, B in legs(c):
        d, C = data[s]
        U = projected(c, d, C)
        L = hamming(W, B)
        assert np.all(L <= d)
        H.append([s, U.tolist(), int(np.sum(L < d)), int((d - L).max())])
    return H


def run(times, inputs):
    return {s: row(tuple(map(int, s))) for s in CASES}
