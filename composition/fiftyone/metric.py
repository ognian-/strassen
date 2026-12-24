"""Rigorous integer subdivision in u_i=r_i/(1+r_i), hub radius one."""

from collections import Counter
from functools import cache
from itertools import combinations
from math import isqrt

from mpmath import iv

D = 2**24


@cache
def pair(a, b, c, d):
    # Bound w=sqrt(uv/(1-uv)) and w*(1-u). Spoke contribution <= 1/2.
    lo = isqrt(a * c * D * D // (D * D - a * c))
    hi = isqrt(b * d * D * D // (D * D - b * d)) + 1 if b * d < D * D else None

    def spoke(x, y):
        return lo * (D - y) // D, min(
            D // 2, isqrt((D - x) * D) + 1, (hi * (D - x) // D + 1 if hi else D)
        )

    den = [x * (D - y) + y * (D - x) for x in (a, b) for y in (c, d)]
    rim = (
        lo * (D - b) * (D - d) // max(den),
        min(D // 2, (hi * (D - a) * (D - c) // min(den) + 1 if hi and min(den) else D)),
    )
    return spoke(a, b), spoke(c, d), rim


def exclude(T):
    log = Counter()

    def visit(A, k):
        lo = [0] * 4
        hi = [0] * 4
        rims = {}
        for i in range(4):
            j = (i + 1) % 4
            x, y, r = pair(*A[i], *A[j])
            lo[i] += x[0]
            hi[i] += x[1]
            lo[j] += y[0]
            hi[j] += y[1]
            rims[min(i, j), max(i, j)] = r
        for h in (4, 1, 0, 2, 3, 5):
            i, j = list(combinations(range(4), 2))[h]
            l, r = rims.get((i, j), (0, 0))
            # The star term increases in both endpoints and decreases in the others.
            a = lo[i] * lo[j] // max(1, sum(hi) - hi[i] - hi[j] + lo[i] + lo[j])
            b = hi[i] * hi[j] // max(1, sum(lo) - lo[i] - lo[j] + hi[i] + hi[j]) + 1
            if (l + a) * 100000 > T[h][1] * D or (r + b) * 100000 < T[h][0] * D:
                log[k, h] += 1
                return
        i = k % 4
        x, y = A[i]
        m = (x + y) // 2
        assert x < m
        for q in [(x, m), (m, y)]:
            visit(A[:i] + [q] + A[i + 1 :], k + 1)

    visit([(0, D)] * 4, 0)
    return {"bounds": T, "cuts": sorted(log.items()), "leaves": log.total()}


def certificate(lo, hi):
    # Directed interval operations, explicit 2 by 2 inverse.
    r = list(map(iv.mpf, ["1", "1.4", ".8", "1.3", ".51", ".73"]))
    r[4] = iv.mpf([lo, hi]) / 100000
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
    return t


def run(times, inputs):
    from math import ceil, floor

    out = []
    for j in range(50950, 51050, 5):
        S = certificate(j, j + 5)
        R = [(floor(float(t.a) * 100000) - 1, ceil(float(t.b) * 100000) + 1) for t in S]
        assert all(a < 100000 * z < b for (a, b), z in zip(R, S))
        z = exclude(R)
        out.append([j, R, z["leaves"], max(k for (k, h), count in z["cuts"])])
    return out
