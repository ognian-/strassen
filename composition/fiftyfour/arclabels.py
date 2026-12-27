"""Independent projections from the full labelled value tables of both univariate maps."""

from itertools import product

import numpy as np

from .arcprices import count
from .arcwords import outputs


def pairs(a, F, Y):
    f, i, m = np.unique(F, return_inverse=True, return_counts=True)
    y, j, n = np.unique(Y, return_inverse=True, return_counts=True)
    left = np.argsort(i)
    right = np.argsort(j)
    _, si, sj = np.intersect1d(f, y, assume_unique=True, return_indices=True)
    u = np.cumsum(m) - m
    v = np.cumsum(n) - n
    x = []
    b = []
    for p, q in zip(si, sj):
        z = a[left[u[p] : u[p] + m[p]]]
        w = a[right[v[q] : v[q] + n[q]]]
        x.append(np.repeat(z, len(w)))
        b.append(np.tile(w, len(z)))
    return np.concatenate(x), np.concatenate(b)


def projections(p, r, M):
    a, Y, F, Z, G = outputs(p, M, r)
    A, B = pairs(a, F, Y)
    C, D = pairs(a, G, Z)
    assert len(A) == len(C) == count(p, M, r, M)
    size = []
    lost = []
    mask = []
    for N in range(1, M + 1):
        q = p**N
        S = np.unique((A % q) * q + (B % q))
        T = np.unique((C % q) * q + (D % q))
        assert len(S) == len(T) == count(p, N, r, M)
        diff = np.setdiff1d(S, T, assume_unique=True)
        if len(diff):
            mask.append(N)
        size.append(len(S))
        lost.append(len(diff))
    start = (3, 4) if not r else (4, 8) if r == 1 else (5, 8)
    assert mask == (list(range(start[0], M + 1)) if M >= start[1] else [])
    return {
        "prime": p,
        "contact": r,
        "horizon": M,
        "surviving": size,
        "only_series": lost,
    }


def run(times, inputs):
    result = [
        projections(p, r, m)
        for p, h in ((3, 10), (5, 8), (7, 6))
        for r, m in product(range(5), range(2, h + 1))
    ]
    return {
        "tests": result,
        "projections": sum(len(r["surviving"]) for r in result),
        "different": sum(sum(v > 0 for v in r["only_series"]) for r in result),
    }
