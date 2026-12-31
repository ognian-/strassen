"""Recompute the original tight rows with Python-integer binary matrix arithmetic."""

from fractions import Fraction
from functools import lru_cache, reduce
from operator import xor

from .addressjets import old


def rank(rows):
    D = {}
    for x in rows:
        while x:
            t = x.bit_length()
            if t not in D:
                D[t] = x
                break
            x ^= D[t]
    return len(D)


@lru_cache(None)
def cost(j, e):
    # Probes 0-5 in fiftyfour.opposite.maps and D of fiftythree.tradeoff.
    n, r, v = (
        (12, 8, None),
        (1, 1, [1, 1, 1, 1]),
        (2, 2, [0, 2, 2, 0, 0, 1, 1, 0]),
        (4, 3, [3, 12, 0, 3, 4, 0, 9, 3, 7, 15, 10, 0, 4, 12, 7, 11]),
        (4, 3, [13, 6, 11, 5, 7, 12, 14, 8, 14, 10, 7, 1, 9, 6, 9, 1]),
        (5, 2, [8, 0, 30, 4, 30, 0, 8, 30, 12, 2, 6, 31, 15, 5, 6, 0, 8, 25, 8, 25]),
        (1, 1, [0, 1, 1, 0]),
    )[j]
    if v is None:
        v = [
            ((int(s == 2 + b) << a) + (int(s == a) << (b + 2))) << (4 * k)
            for s in range(4)
            for k in range(3)
            for a in range(2)
            for b in range(2)
        ]
        P = [18, 35, 72, 140, 260, 520, 1026, 2051]
        Q = [1, 32, 76, 132, 258, 528, 1024, 2048]
    else:
        P = Q = [1 << i for i in range(r)]
    F = [
        (v[(2 * i) * n + l] + (v[(2 * i + 1) * n + l] << n)) << (2 * n * k)
        for k in range(2)
        for i in range(2)
        for l in range(n)
    ]
    for l in range(n):
        F[(2 + e // 8) * n + l] ^= v[(e % 4) * n + l] << (n * ((e // 4) & 1))
    A = [
        reduce(xor, (F[n * k + i] for i in range(n) if m >> i & 1), 0)
        for k in range(4)
        for m in P
    ]

    def right(H):
        return [
            sum(
                ((x & (m << (n * k))).bit_count() % 2) << (r * k + i)
                for k in range(4)
                for i, m in enumerate(Q)
            )
            for x in H
        ]

    return rank(A) + rank(right(F)) - rank(right(A))


def rref(H):
    n = len(H[0])
    R = [[Fraction(v) for v in q] for q in H]
    k = 0
    for j in range(n):
        t = next((i for i in range(k, len(R)) if R[i][j]), None)
        if t is None:
            continue
        R[k], R[t] = R[t], R[k]
        B = [x / R[k][j] for x in R[k]]
        R[k] = B
        for i, q in enumerate(R):
            if i != k and q[j]:
                R[i] = [x - q[j] * y for x, y in zip(q, B)]
        k += 1
    assert all(not any(q) for q in R[k:])
    assert all(x.denominator == 1 for q in R[:k] for x in q)
    return [[int(x) for x in q] for q in R[:k]]


def ledgers():
    raw = old(54, "opposite")["second"]["raw"] + [
        old(53, "tradeoff")["observations"]["raw"][1]
    ]
    data = old(58, "horizons")["pivots"]
    out = []
    for t in (0, 3):
        z = data[str(t)]
        labels = z["labels"]
        H = [[1] * len(labels) + [-4] * 4 + [10]]
        for k in z["probes"]:
            o, j = divmod(k, 9)
            flip = o % 4
            perm = tuple(
                ((i // 2 + 2 * (i % 2)) if o >= 4 else i) ^ flip for i in range(4)
            )
            v = raw[j]
            prices = [
                v[sum(1 << perm[i] for i in range(4) if x >> i & 1) - 1] for x in labels
            ]
            center = [-v[15] - v[16 + i] for i in perm]
            H.append(prices + center + [v[15] + cost(j, 4 * perm[0] + perm[t])])
        R = rref(H)
        assert len(R) == z["ledger"][1]
        out.append([labels, R])
    return out
