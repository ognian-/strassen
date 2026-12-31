"""LX full-rate and clipped-rate tests for renewal prices."""

from itertools import combinations, product
from math import comb

from ..fiftyeight.choicesoffset import compare, move
from ..fortyseven.common import past
from .choicesbase import emit


def rates(c, s, k):
    return [c + k, c - k] * s


def scales(t, r, q):
    # K_t plus a disjoint star on r+1. Work with twice each rate.
    n = t + r + 1
    f = t + 2 * r
    alpha = r + 1
    k = f - 2 * alpha
    v = q // 2
    raw = (
        rates(2 * n - f, v, k)
        + ([2 * (n - alpha), 2 * alpha] if q % 2 else [])
        + rates(f, v, k)
    )
    assert all(w % 2 == 0 and w >= 2 for w in raw)
    K = [0]
    for w in raw[::-1]:
        K.append(K[-1] + w // 2)
    assert K[-1] == q * n
    for j in range(len(K)):
        left = max(a + (t - 1) * min(a, j - a) for a in range(min(q, j) + 1))
        right = max(a + r * min(q, j - a) for a in range(min(q, j) + 1))
        assert K[j] == left + right
    d1 = v * k // (2 * n - f + k)
    d2 = v * k // (f + k)
    return K, [t, r, q, d1, d2, 2 * q - 1 - d1 - d2]


def shifts(t, r, q, K):
    n = t + r + 1
    f = t + 2 * r
    alpha = r + 1
    k = f - 2 * alpha
    sums = []
    for a in range(49):

        def step(hi, lo, a=a):
            x = min(48, a * hi)
            return [x, min(96 - x, a * (hi + lo) - x)]

        v = q // 2
        core = (
            []
            if not q % 2
            else (
                step(n - alpha, alpha)
                if n - alpha > alpha
                else [min(48, a * c) for c in (n - alpha, alpha)]
            )
        )
        want = step(n - alpha, n - alpha - k) * v + core + step(alpha + k, alpha) * v
        x = 0
        for j, y in enumerate(want, 1):
            w = min(48 + x, a * (K[-1] - K[-1 - j]))
            assert y == w - x
            x = w
        sums.append(x)
    return sums


def brute():
    # Three complete parts with distinct speeds. Compare to all exposure choices.
    edges = list(product([0], [1, 2], [3, 4, 5]))
    rows = []
    for q in (1, 2, 3):
        K = [0] * (1 + q * 3)
        for x in product(range(q + 1), repeat=6):
            j = max(x[a] + x[b] + x[c] for a, b, c in edges)
            K[j] = max(K[j], sum(x))
        assert K == [
            3 * min(q, j) + 2 * min(q, max(0, j - q)) + max(0, j - 2 * q)
            for j in range(len(K))
        ]
        rows.append([q, K, compare(K, [2, 6, 9, 10, 7, 3, 7, 1], 12)])
    return rows


def damage(K, Q=12):
    # Transpose two inputs, disclose the same permutation after measurement.
    # Erase one labelled positive exponent. The moment of degree zero stays public.
    p = len(K) - 1
    perms = list(combinations(range(p), 2))
    ans = {}
    reachable = {(0,) * p: ()}
    sizes = []
    for n in range(1, 10):
        nxt = {}
        for x, w in reachable.items():
            for a in range(1, Q + 1):
                y = tuple(move(x, a, K, Q))
                nxt.setdefault(y, (*w, a))
        sizes.append(len(nxt))
        reachable = nxt
        for j, k in perms:
            columns = [
                list(range(1, p + 1))[i] + (k - j if i == j else j - k if i == k else 0)
                for i in range(p)
            ]
            for erased in range(1, p):
                key = f"{j}{k}-{erased}"
                if key in ans:
                    continue
                seen = {}
                for x, w in nxt.items():
                    z = tuple(
                        sum(a * (b**r) for a, b in zip(x, columns, strict=True))
                        for r in range(p)
                        if r != erased
                    )
                    y = move(x, 1, K, Q)
                    if z in seen:
                        a, b, c = seen[z]
                        if y != c:
                            ans[key] = [n, z, [a, b, c], [w, x, y]]
                            break
                    else:
                        seen[z] = (w, x, y)
        if len(ans) == comb(p, 2) * (p - 1):
            break
    return [sizes, ans]


def physical():
    rows = []
    for i, keys, cells, menus in past(59, "retirement")["physical"]:
        profile = []
        for mask in range(1, 128):
            losses = [
                (len(C), max(t for j, t in enumerate(z) if mask >> j & 1))
                for C, z in cells
            ]
            K = [max(n for n, v in losses if v <= b) for b in range(4)]
            if K[0] > 0:
                continue
            K = K[: K.index(3) + 1]
            profile.append([mask, K])
        rows.append([i, keys, profile])
    K = [0, 1, 2, 3]
    x = compare(K, [1] * 145, 12)
    thresholds = []
    y = [0] * 3
    for t in range(1, 146):
        y = move(y, 1, K, 12)
        if y[0] >= 12 * (len(thresholds) + 1):
            thresholds.append(t)
    assert x == y and thresholds == [22, *[12 * b + 11 for b in range(2, 12)]]
    return rows, thresholds


def run():
    rows = []
    for t in (3, 4, 5, 8):
        for r in (2, 3, 6, 9):
            for q in (1, 2, 3, 4, 9, 10, 19, 20):
                K, classification = scales(t, r, q)
                y = shifts(t, r, q, K)
                rows.append([classification, K, y[2], y[12], y[43]])
    return {
        "graphs": rows,
        "triples": brute(),
        "damage": damage([0, 1, 2, 3]),
        "physical": physical(),
    }


if __name__ == "__main__":
    emit(run)
