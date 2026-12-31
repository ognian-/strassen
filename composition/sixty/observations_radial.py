"""One-sided continuation cuts and independent open endpoints."""

from fractions import Fraction as Q
from itertools import pairwise

from ..fiftyeight._observations_guards import follow, words
from ..fortyseven.common import past


def lower(d, final=0):
    a = [final]
    for v in reversed(d):
        a.append((v - 2 * a[-1]) % 4)
    return list(reversed(a))


def past_digits(n, x, old):
    out = []
    for i in range(n, 0, -1):
        possible = []
        for d in range(-2, 3):
            y = (x - d) * Q(2, 3)
            if (i == 1 and y == old) or (
                i > 1 and abs(y) < 1 and y.denominator == 1 << (i - 1)
            ):
                possible.append((d, y))
        ((d, x),) = possible
        out.append(d)
    return out[::-1]


def future(m, N, d):
    y = Q(0)
    out = [d]
    for i in range(m, 0, -1):
        possible = []
        for v in range(-2, 3):
            z = (y - v) * Q(2, 3)
            q = N + v * 2 ** (i - 1)
            if abs(z) < 1 and q % 3 == 0:
                possible.append((v, z, q // 3))
        ((v, y, N),) = possible
        out.append(v)
    assert N == 0
    return out[::-1]


def hull(d):
    lo, hi = Q(-1), Q(1)
    for x in reversed(d):
        lo = max(Q(-1), (lo - x) * Q(2, 3))
        hi = min(Q(1), (hi - x) * Q(2, 3))
    assert lo < hi
    return lo, hi


def intervals(h):
    x = ((-4, 4),)
    for t, (a, b) in enumerate(pairwise(h)):
        x = follow(a, t, x, b, 4, 0)
    return tuple(tuple(Q(v, 4 << (len(h) - 1)) for v in u) for u in x)


def actual(h, d, x):
    n = len(h)
    r = h[-1]
    for j, w in enumerate(reversed(d)):
        m = 8 << j
        r = (2 * r - w) * pow(3, -1, m) % m
    r += 1 << (6 * n + 9)
    V = (2 * r - x) ** 2
    N = (V // 4**n + 1) * 4**n
    t = r
    for j, c in enumerate(h):
        assert t % 4 == c
        V = (N >> (2 * j)) * 9**j
        assert (2 * t - 1) ** 2 < V - 2 < V - 1 < V < (2 * t + 1) ** 2
        if j < len(d):
            assert (3 * t + d[j]) % 2 == 0
            t = (3 * t + d[j]) // 2
    return [N - 1, r]


def witnesses():
    f = 11
    k, j = 12, 20
    # Search dyadics, performing the full open past test at the chosen endpoints.
    records = []
    for y in range(1, 100, 2):
        R = Q(y, 2**k)
        if records and R - records[0][1] < Q(1, 128):
            continue
        dr = past_digits(k, R, 1)
        local = []
        for i in range(251, 520, 2):
            l = 1 - Q(i, 2**j)
            L = R - (1 - l) * Q(3, 2) ** k
            if not Q(1, 32) < R - L < Q(1, 16) or local and local[0][0] - L < Q(1, 128):
                continue
            dl = past_digits(j, l, -1)
            h = lower(dl + dr)
            if intervals(h) == ((L, R),):
                local.append((L, R, h, dl + dr))
            if len(local) == 2:
                break
        if len(local) == 2:
            records.extend(local)
        if len(records) == 4:
            break
    assert len(records) == 4
    first, second, third, _ = records
    out = []
    for left, right, d in [(second, first, 1), (third, first, -1)]:
        L, R, h, history = left
        x = (L + right[0]) / 2 if d == 1 else (R + right[1]) / 2
        N = 4 * round(x * 3 ** (f - 1) / 8)
        D = future(f - 1, N, d)
        v = lower(D)
        assert v[0] == h[-1] == right[2][-1] == 0
        assert intervals(h + v[1:]) and not intervals(right[2] + v[1:])
        H = history + D
        a, b = hull(H)
        out.append(
            {
                "read": h,
                "other": right[2],
                "suffix": v[1:],
                "d": H,
                "truth": actual(h + v[1:], H, (a + b) / 2),
                "state": [str(L), str(R)],
                "cut": str(Q(2 * N, 3 ** (f - 1))),
            }
        )
    return out


def run():
    data = []
    for f in range(3, 7):
        bound = 3 ** (f - 1) // 2
        good = []
        for d in [-1, 1]:
            records = []
            for N in range(-bound, bound + 1):
                D = future(f - 1, N, d)
                h = lower(D)
                assert (h[0] == 0) == (N % 4 == 0)
                c = hull(D)
                assert c[int(d == 1)] == Q(2 * N, 3 ** (f - 1))
                if h[0] == 0:
                    records.append(h[1:])
            assert len(set(map(tuple, records))) == len(records)
            good.append(len(records))
        data.append([f, bound, *good])
    z = witnesses()
    earlier = past(59, "carriers")["guard"]["past"]
    old = []
    for K, s in [(4, 0), (5, 0), (4, 1), (4, -1)]:
        a = words(4, 2, K, s)
        b = words(4, 2, K, s, True)
        common = words(4, 2)
        old.append(
            [
                K,
                s,
                len(a),
                len(set(a.values())),
                len(set(b.values())),
                len({(a[w], b[w]) for w in a}),
                len({(a[w], common[w]) for w in a.keys() & common.keys()}),
            ]
        )
    follow.cache_clear()
    return {"cuts": data, "positions": z, "old": earlier, "seams": old}
