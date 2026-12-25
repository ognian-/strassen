"""Frozen ordering experiment. All 512 cyclic rotations from a single prefix sum."""

from bisect import bisect_right
from fractions import Fraction
from itertools import accumulate
from math import lcm

from ..fiftythree._lottery import frac, group
from ..fortyseven.common import get
from .common import old


def menu(S):
    for K in S:
        yield [(j, c) for j in range(32) for c in K]
        yield [(j, c) for j in range(32) for c in reversed(K)]
        yield [(j, c) for c in K for j in range(32)]


def rotation(L, hi, fee):
    assert len(L) == 512 and fee >= 0
    lo = 3 * hi // 4
    L = L + L
    C = list(accumulate((u for u, v in L), initial=0))
    H = list(accumulate((v for u, v in L), initial=0))
    K = list(accumulate((C[j] * v for j, (u, v) in enumerate(L, 1)), initial=0))
    ans = []
    for i in range(512):
        x = C[i] - fee
        j = bisect_right(C, x + lo, i + 1, i + 513) - 1
        k = bisect_right(C, x + hi, j + 1, i + 513) - 1
        ans.append((hi - lo) * (H[j] - H[i]) + (x + hi) * (H[k] - H[j]) - (K[k] - K[j]))
    return ans


def schedule(R, fee=0):
    d, s, M, C, Z, T = R
    prices = {
        (j, c): (z, int(T[j], 16) >> l & 1)
        for j, r in enumerate(Z)
        for l, (c, z) in enumerate(zip(C, r))
    }
    hi = 9_000_000 if d == 4 else 200_000_000
    return [d, s, [rotation([prices[x] for x in q], hi, fee) for q in menu(M)]]


def market(inputs, low=3952, high=5744):
    return [schedule(z) for z in get("pricebook", inputs)["book"] if low <= z[1] < high]


def fixed():
    data = old("lottery")
    v = data["strict"][2]
    t = data["certificates"][-1]
    return [
        ("five", v, [Fraction(1, 5)] * 5),
        ("ten", t[2], [Fraction(int(a), int(b)) for a, b in t[4]]),
    ]


def scale(V):
    b = lcm(*(x.denominator for x in V))
    return [x.numerator * (b // x.denominator) for x in V], b


def worst(R, S, W):
    p, d = scale(W)
    num, den = -1, 1
    active = []
    bad = []
    for a, r in R:
        U, b = scale([r[i] for i in S])
        y = sum(x * z for x, z in zip(U, p, strict=True))
        c = b * d
        if y == c:
            bad.append(a)
        if y * den > num * c:
            num, den = y, c
            active = [a]
        elif y * den == num * c:
            active.append(a)
    q = Fraction(num, den)
    return [float(q), frac(q), active, bad]


def mask(V):
    return sum(1 << j for j, x in enumerate(V) if x == 1)


def grouped(inputs, low=3952, high=5744):
    return group(market(inputs, low, high))
