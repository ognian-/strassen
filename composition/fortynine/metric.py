"""One free star and a certified rank obstruction to a four-rim tangent disk."""

from itertools import combinations, permutations

import numpy as np
from mpmath import iv

from ..fortyeight.metric import disk
from .common import old


def certificate():
    # Directed interval operations, explicit 2 by 2 inverse.
    r = list(map(iv.mpf, ["1", "1.4", ".8", "1.3", ".51", ".73"]))
    D = [[iv.mpf(0) for _ in r] for _ in r]
    terms = []
    for f in ((0, 1, 4), (1, 5, 4), (1, 2, 5), (2, 3, 5), (3, 4, 5), (3, 0, 4)):
        a, b, c = f
        s = sum(r[j] for j in f)
        rho = iv.sqrt(r[a] * r[b] * r[c] / s)
        for i, j in combinations(f, 2):
            w = rho / (r[i] + r[j])
            D[i][i] += w
            D[j][j] += w
            D[i][j] -= w
            D[j][i] -= w
            terms.append(
                (
                    i,
                    j,
                    w,
                    [
                        w * ((1 - r[k] / s) / 2 if k in f else 0)
                        - w * (r[k] / (r[i] + r[j]) if k in (i, j) else 0)
                        for k in range(5)
                    ],
                )
            )
    a, b, c = D[4][4], D[4][5], D[5][5]
    H = [[int(i == j) for j in range(4)] for i in range(4)] + [
        [
            (b * D[9 - i][j] - D[9 - i][9 - i] * D[i][j]) / (a * c - b * b)
            for j in range(4)
        ]
        for i in (4, 5)
    ]

    def form(x, y, k):
        return sum(
            (H[i][x] - H[j][x]) * (H[i][y] - H[j][y]) * (w if k < 0 else J[k])
            for i, j, w, J in terms
        )

    P = list(combinations(range(4), 2))
    t = [-form(i, j, -1) for i, j in P]
    assert all(v > 0 for v in t) and all(t[j] ** 2 > t[1] * t[4] for j in (0, 2, 3, 5))
    M = [[form(i, j, k) for k in range(5)] for i, j in P[:5]]
    from math import prod

    det = sum(
        (-1) ** sum(x > y for x, y in combinations(p, 2))
        * prod(M[i][j] for i, j in enumerate(p))
        for p in permutations(range(5))
    )
    assert abs(det) > 0
    return str(det)


def run(times, inputs):
    S, J = disk(np.array([1.0, 1.4, 0.8, 1.3, 0.51, 0.73]), np.eye(6)[4])
    g, h = -S, -J
    a, b = np.sqrt([g[0, 2], g[1, 3]])
    z = np.array([a, b, a, b])
    u = np.array([h[0, 2] / (2 * a), h[1, 3] / (2 * b)] * 2)
    v = z * z.sum()
    w = u * z.sum() + z * u.sum()
    F = np.outer(v, v) / sum(v)
    L = (np.outer(w, v) + np.outer(v, w) - F * sum(w)) / sum(v)
    rows = []
    for i, j in combinations(range(4), 2):
        rim = g[i, j] - F[i, j]
        rate = h[i, j] - L[i, j]
        assert rim > 0 if j - i != 2 else abs(rim) + abs(rate) < 1e-12
        rows.append([i, j, float(rim), float(rate)])
    R = np.array(old("metric")["correction"])
    i, j, k = np.flatnonzero(R.sum(axis=0) == 3)
    P = R @ np.linalg.pinv(R)
    sign = np.ones(len(R))
    sign[i] = -1
    reverse = R * np.outer(sign, sign)
    diff = np.eye(len(R))[i] - np.eye(len(R))[j]
    witness = np.outer(diff, diff)
    assert np.allclose((np.eye(len(R)) - P) @ witness, witness)
    assert np.array_equal(abs(reverse), R)
    return dict(
        spokes=v.tolist(),
        rates=w.tolist(),
        rim=rows,
        minor=certificate(),
        contrast=diff.tolist(),
        signed_changes=int((R != reverse).sum()),
    )
