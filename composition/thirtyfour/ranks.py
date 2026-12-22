"""Separate bounds for the two factor matroids."""

from ..thirtythree.ranks import inequalities
from itertools import product
from .common import get


def close(pattern, left, right, complement=False):
    vec = [
        v
        for v, k in zip(list(product(range(2), repeat=3))[1:], pattern)
        for _ in range(k)
    ]
    n = len(vec)
    lo = [[int(bool(i)) for i in range(1 << n)] for _ in range(2)]
    hi = [[min(d, i.bit_count()) for i in range(1 << n)] for d in [left, right]]
    lo[0][-1], lo[1][-1] = left, right
    zero = set()
    for d in product(range(-3, 4), repeat=3):
        q = [sum(x * y for x, y in zip(d, t)) for t in vec]
        for j in [1, 2, 3]:
            m = sum(1 << i for i, y in enumerate(q) if y != j)
            for L in lo:
                L[m] = max(L[m], 4)
        m = sum(1 << i for i, y in enumerate(q) if y)
        if m:
            zero.add(m)
    for turn in range(100):
        size = sum(map(sum, hi)) - sum(map(sum, lo))
        for t in zero:
            for j in range(n):
                if t >> j & 1:
                    a = t ^ (1 << j)
                    for L, H in zip(lo, hi):
                        L[a] = max(L[a], L[t])
                        H[t] = min(H[t], H[a])
            for i in [0, 1]:
                if complement:
                    # Restrict ker(V_T) to S. The lost kernel has
                    # dimension |T-S|-rank V_(T-S).
                    s = t
                    while s:
                        u = t ^ s
                        lower, h = lo[i], hi[1 - i]
                        k = s.bit_count()
                        hi[i][s] = min(hi[i][s], k + h[u] - lo[1 - i][t])
                        h[t] = min(h[t], k + h[u] - lower[s])
                        lo[1 - i][u] = max(lo[1 - i][u], lower[s] + lo[1 - i][t] - k)
                        if (
                            lower[s] > hi[i][s]
                            or lo[1 - i][t] > h[t]
                            or lo[1 - i][u] > h[u]
                        ):
                            return [turn, t, s, u, lower[s], lo[1 - i][t], h[u], k, i]
                        s = (s - 1) & t
                hi[i][t] = min(hi[i][t], t.bit_count() - lo[1 - i][t])
        for L, H in zip(lo, hi):
            for a, b, x, y in inequalities(n):
                z = L[x] + L[y]
                t = H[a] + H[b]
                L[a] = max(L[a], z - H[b], L[y], L[x] - 1)
                L[b] = max(L[b], z - H[a], L[y], L[x] - 1)
                H[x] = min(H[x], t - L[y], H[a] + 1, H[b] + 1)
                H[y] = min(H[y], t - L[x], H[a], H[b])
            for j in range(1 << n):
                if L[j] > H[j]:
                    return [turn, j, L[j], H[j]]
        if size == sum(map(sum, hi)) - sum(map(sum, lo)):
            return [
                turn,
                None,
                size,
                [
                    [t, *[h[t] for h in lo + hi]]
                    for t in sorted(zero)
                    if min(hi[0][t], hi[1][t]) < min(4, t.bit_count())
                ],
            ]
    raise AssertionError


def run(times, inputs):
    return [
        [v, [close(v, *pair) for pair in [(4, 5), (4, 6), (5, 5)]]]
        for v, s in get("ranks")
        if any(t[1] is None for t in s)
    ]
