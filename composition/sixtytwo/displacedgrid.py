"""Twelve sign tests share a discrete obstruction on primitive product directions."""

from math import gcd

import numpy as np

from ._write import emit


def filter_pairs(W, height=18):
    r = range(-height, height + 1)
    pairs = np.array(
        [
            (a, b, gcd(a, b), height * gcd(a, b) // max(abs(a), abs(b)))
            for a in r
            for b in r
            if a or b
        ],
        dtype=np.int64,
    )
    # First nonzero left coordinate positive. Outer gcd 1. Both halves present.
    X = pairs[len(pairs) // 2 :]
    a, b, h, _ = X.T[:, :, None]
    c, d, k, _ = pairs.T[:, None, :]
    f = (a * a + b * b) * 10**6 - W * a * b
    g = (c * c + d * d) * 10**6 - W * c * d
    z = (a * c + b * d - a * d + b * c) * 10**6 - W * b * c
    ii, jj = np.where(
        (abs(f + z) < 2000000 * h) & (abs(g + z) < 2000000 * k) & (np.gcd(h, k) == 1)
    )
    survivors = [0, 0]
    for i, j in zip(ii, jj, strict=True):
        A, B, H, L = map(int, X[i])
        C, D, K, M = map(int, pairs[j])
        F, G, Z = int(f[i, 0]), int(g[0, j]), int(z[i, j])
        for p in range(1, L + 1):
            if abs(p * (F + Z)) > 2000000 * H:
                break
            for q in range(-M, M + 1):
                if not q or gcd(p, q) != 1:
                    continue
                S = (
                    abs(A * B * p * K)
                    + abs(B * C * q * H)
                    + abs(B * C * p * K)
                    + abs(C * D * q * H)
                )
                if not S:
                    continue
                if (
                    max(
                        abs(p * K * (F + Z)),
                        abs(q * H * (G + Z)),
                        abs(p * K * F - q * H * Z),
                        abs(p * K * F + q * H * G),
                    )
                    > 1700 * S
                ):
                    continue
                assert p * K + q * H == 0
                survivors[int(A + C == B + D == 0)] += 1
    return [W, len(ii), *survivors]


def run():
    return [filter_pairs(W) for W in (1000000, 1618034, 1732051)]


if __name__ == "__main__":
    emit(run)
