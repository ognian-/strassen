"""Physical and linear installation, extremal hint classes and integral readback."""

from collections import Counter
from itertools import combinations
from math import comb

import numpy as np

from ._haar import cost, gain, incidence, maps, tariff, vector


def witness(m, b, r, parents):
    X, H, L, R, v = maps(m, b, r, parents)
    B = v * H - R @ L
    d = gain(m, b, r)
    assert v == d.denominator
    assert np.all(B @ L.T == 0) and np.all(
        (B * B).sum(axis=1) == int(v**2 * (m + 1 - d))
    )
    assert np.all((R @ L * H).sum(axis=1) == int(v * d))
    # Add a sum and lose each single acquisition in turn.
    c = L.sum(axis=0)
    for i in range(r):
        old = R @ L
        restored = (
            old
            - np.outer(R[:, i], L[i])
            + np.outer(R[:, i], c - np.delete(L, i, axis=0).sum(axis=0))
        )
        assert np.array_equal(old, restored)
    return {
        "parents": parents,
        "gain": str(d),
        "scale": v,
        "entries": [int(np.count_nonzero(a)) for a in (L, R, c)],
        "columns": len(X),
    }


def measure(m, b):
    q = 1 << (m - b)
    examples = {}
    H = np.array([vector(m, x) for x in range(1 << m)])
    G = H @ H.T
    assert all(
        G[i, j] == (m + 1 if i == j else m - (i ^ j).bit_length())
        for i in range(1 << m)
        for j in range(1 << m)
    )
    target = [float(gain(m, b, r)) for r in range(q + 1)]
    accum = Counter()
    groups = 0
    for X in combinations(range(1 << m), q):
        groups += 1
        # The exact test uses the block ranks below. Floating mean
        # eigenvalues only supply an independent numerical cross-check.
        if m <= 4:
            total = np.linalg.eigvalsh(G[np.ix_(X, X)])[::-1].cumsum() / q
        for h in range(m - b):
            s = 1 << h
            size = 1 << (m - b - h - 1)
            formed = all(
                X[i] // size == X[i + size - 1] // size for i in range(0, q, size)
            )
            parents = sorted({x // (2 * size) for x in X})
            for r in range(s, 2 * s):
                mean = formed and len(parents) <= r
                uniform = formed and len(parents) == s
                if m <= 4:
                    assert total[r - 1] <= target[r] + 1e-8
                    assert bool(abs(total[r - 1] - target[r]) < 1e-8) == mean
                accum[r, 0] += int(mean)
                accum[r, 1] += int(uniform)
                if mean and not uniform:
                    examples.setdefault(r, X)
    assert groups == comb(1 << m, q)
    prices = []
    for r in range(1, q):
        counts = accum[r, 0], accum[r, 1]
        assert counts == incidence(m, b, r)
        prices.append([r, str(gain(m, b, r)), *counts, examples.get(r)])
    return {"m": m, "b": b, "groups": groups, "prices": prices}


def run(times, inputs):
    live = []
    for m in range(1, 7):
        for b in range(m + 1):
            values = []
            for r in range(1, 1 + (1 << (m - b))):
                a = 1 << (r.bit_length() - 1)
                # The last a parents with a stride 2^b need not share a prefix.
                parents = [(i << b) + (1 << b) - 1 for i in range(a)]
                item = witness(m, b, r, parents)
                values.append([r, item["gain"], item["scale"], item["entries"]])
            live.append([m, b, values])
    physical = []
    for b in (0, 1, 3, 7, 10):
        for t in range(1, 12):
            p = [tariff(10, b, t, e) for e in range(6)]
            assert p[0][0] == cost(10, b)[t]
            if not b:
                assert all(w[0] == (e + 1) * 2 ** (t - 1) for e, w in enumerate(p))
            physical.append([b, t, p])
    return {
        "measured": [
            measure(m, b) for m, b in ((3, 1), (3, 2), (4, 1), (4, 2), (4, 3), (5, 3))
        ],
        "linear": live,
        "physical_depth_ten": physical,
        "example": witness(5, 1, 11, [0, 2, 4, 6, 9, 11, 13, 15]),
    }
