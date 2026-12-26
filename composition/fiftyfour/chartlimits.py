"""Largest access price at which any cache policy beats the best direct probe order."""

from collections import Counter
from fractions import Fraction as F

from ..fortyseven.common import get
from .charttariff import CAPS, add, entries, last, prefixes, visitation


def hull(A):
    B = min(a[0] for a in A if a[3] == 2)
    # Store intercept and loss per unit write price as two exact rationals.
    V = {F(0): (F(0), None)}
    for a in A:
        p, k, w, *_ = a
        if not k or p >= B:
            continue
        slope = F(w, k)
        intercept = F(B - p, k)
        if slope not in V or V[slope][0] < intercept:
            V[slope] = (intercept, a)
    R = []
    for m, (b, w) in sorted(V.items(), reverse=True):
        t = F(0)
        while R:
            x, a, k, _ = R[-1]
            t = (a - b) / (k - m)
            if t > x:
                break
            R.pop()
        R.append((t if R else F(0), b, m, w))
    for j, (x, b, m, w) in enumerate(R):
        for v in (x, (x + R[j + 1][0]) / 2 if j + 1 < len(R) else x + 1):
            goal = b - m * v
            assert goal == max([F(0), *(F(B - p - v * s, k) for p, k, s, *_ in A if k)])
    return [[str(x), str(b), str(m), a] for x, b, m, a in R]


def reorder(L, j):
    totals = add(l["total"] for l in L)
    prefix = prefixes(visitation(totals))
    gains = Counter()
    witness = None
    for m in range(127):
        for s in range(2):
            H = Counter()
            for l in L:
                r = l["rows"][6 * m + 2 * j + s]
                H.update(dict(zip(r[4::2], r[5::2], strict=True)))
            _base, order = last(totals, m)
            paid, ideal = last(H, m)
            S = m
            charge = 0
            for i in order:
                charge += sum(c for a, c in H.items() if S & a == S)
                S |= 1 << (i - 1)
            assert charge >= paid
            gain = charge - paid
            gains[gain > 0] += 1
            if witness is None or gain > witness[0]:
                witness = (gain, s, prefix[m][1], order, charge, ideal, paid)
    return [gains[False], gains[True], witness]


def run(times, inputs):
    S = get("screenstacks", inputs)["lanes"]
    return {
        "byCapacity": [
            [
                c,
                [
                    [hull(entries(L, j)), reorder(L, j)]
                    for L in ([S[0]], [S[1]], [S[2]], S[1:])
                ],
            ]
            for j, c in enumerate(CAPS)
        ]
    }
