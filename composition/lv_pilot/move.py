"""Residue promises before and after the sixth address moves."""

import json
from itertools import combinations_with_replacement

import numpy as np
import sympy as sp

from . import interactions as ix
from .six import MASKS, PAIRS, counts, primes
from .waves import BANDS


def columns(colours):
    return [i for i, t in enumerate(ix.TRIPLES) if len({colours[j] for j in t}) < 3]


def classify():
    out = []
    for a, b, c in combinations_with_replacement(range(7), 3):
        if a + b + c == 6:
            J = columns([0] * a + [1] * b + [2] * c)
            D = sp.Matrix(PAIRS)[:, J]
            out.append({"sizes": [c, b, a], "support": len(J), "rank": D.rank()})
            assert (D.rank() == len(J)) == ((a, b, c) == (1, 2, 3))
    return out


def chart(end):
    offsets = [0, 4, 8, 12, 16, end]
    J = columns([i % 3 for i in offsets])
    A = sp.Matrix(PAIRS)[:, J]
    rows = list(A.T.rref()[1])
    if end == 18:
        Q = A[rows, :]
        det = int(Q.det())
        left = Q.inv()
    else:
        det = None
        assert A.rank() == 11
    return np.array(offsets), J, rows, det, left if end == 18 else None


def panel(a, b, c, P, end):
    offsets, J, rows, det, L = chart(end)
    hist = np.zeros(64, dtype=np.int64)
    control = np.zeros_like(hist)
    for k in range((a + 2) // 3, b // 3 + 1):
        # Same starts for each comparison. Six disjoint intervals of length 2k.
        n = (6 * k - 1) ** 2 + c + np.arange(2 * k) + k * offsets[:, None]
        assert np.all(n[1:, 0] > n[:-1, -1])
        q = counts(P[n])
        if k % 3:
            assert all(q[m] == 0 for i, m in enumerate(MASKS) if i not in J)
            hist += q
        else:
            control += q
    h = hist[MASKS].tolist()
    d = sp.Matrix(PAIRS) * sp.Matrix(h)
    if L is not None:
        assert L * d[rows, :] == sp.Matrix([h[i] for i in J])
    return {
        "radii": [a, b],
        "centre": c,
        "last": end,
        "allowed": J,
        "independent_rows": rows,
        "determinant": det,
        "triples": h,
        "support": sum(n > 0 for n in h),
        "control_3div": control[MASKS].tolist(),
        "pairs": list(map(int, d)),
    }


def run():
    P = primes((2 * BANDS[-1][1] + 1) ** 2 + 1)
    return {
        "classes": classify(),
        "panels": [
            panel(a, b, c, P, end) for a, b in BANDS for c in (1, 2) for end in (20, 18)
        ],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
