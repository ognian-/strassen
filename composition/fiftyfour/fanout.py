"""Exact Stirling widths and large cut prices. No log rounding."""

import gmpy2
import numpy as np

from .hallprice import cost, width


def stirling(stop):
    row = [gmpy2.mpz(1)]
    for m in range(1, stop + 2):
        row = (
            [0]
            + [k * r + s for k, (r, s) in enumerate(zip(row[1:], row), 1)]
            + [gmpy2.mpz(1)]
        )
        yield row


def peak(w, bits):
    """Minimum ordered two-input peaks, both orientations. No reassociation fee."""
    T = np.zeros_like(w)
    T[1] = bits + w[1]
    for i in range(2, len(w)):
        L, R = w[1:i], w[i - 1 : 0 : -1]
        q = np.maximum(T[1:i], L + np.maximum(T[i - 1 : 0 : -1], w[i] + R))
        T[i] = np.min(q)
    return int(T[-1]), int(np.argmin(q)) + 1, int(q[-1])


def fan(w, b):
    # Feed each block directly in literal order, store its code for the join.
    # B_r(t) is the smallest input peak before the one-bit output.
    # Include the final output by allowing an empty last sublist costing 1.
    n = len(w) - 1
    stream = np.maximum.accumulate(np.r_[0, w[:-1] + w[1:] + b])
    B = np.maximum(stream, w + 1)
    heights = [int(B[-1])]
    profiles = []
    for _ in range(4):
        A = B.copy()
        for i in range(2, n + 1):
            q = np.maximum(stream[1:i], w[1:i] + B[i - 1 : 0 : -1])
            A[i] = min(B[i], np.min(q))
        heights.append(int(A[-1]))
        profiles.append(int(np.argmin(q)) + 1)
        B = A
    return heights, profiles


def audit(n, R):
    w = np.array(
        [width(int(s) + (t >= 2)) for t, s in enumerate(R[:0:-1])], dtype=np.int64
    )
    assert w[-1] == 1 and w[-2] == n
    p = peak(w, int(w[1]))
    q = fan(w, int(w[1]))
    assert n == 2 or p[0] <= q[0][1]
    if n <= 32:
        A = cost(n, n, True)
        assert (
            A["peak"][0] == p[0]
            and A["widths"] == w.tolist()
            and A["stream"] == q[0][0]
        )
    return [n, int(np.argmax(w)), int(np.max(w)), p, *q]


def run(times, inputs):
    result = []
    stop = 4096
    for n, r in enumerate(stirling(stop)):
        if 2 <= n <= 256 or n in [320, 384, 512, 768, 1024, 1536, 2048, 3072, stop]:
            result.append(audit(n, r))
    return result
