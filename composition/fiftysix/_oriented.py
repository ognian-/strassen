"""Coordinates inherited from the LV signed noncrossing diagrams."""

from fractions import Fraction
from functools import cache

import numpy as np
from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form

from ..fiftyfive._ulamsites import counts
from ..fiftyfive.oddmotion import mask, rows
from ..fiftyfive.ulamrank import smith


def rotate(x, n, t=1):
    return ((x >> t) | (x << (n - t))) & ((1 << n) - 1)


def reverse(x, n):
    return int(f"{x:0{n}b}"[::-1], 2)


@cache
def board(m):
    n = 2 * m
    coords, C, pivots, _ = rows(m)
    masks = np.array(list(map(mask, coords)))
    store = np.zeros((1 << n, C.shape[1]), dtype=np.int64)
    store[masks] = C
    orbit = np.array([min(rotate(x, n, t) for t in range(n)) for x in range(1 << n)])
    reps = np.unique(orbit[masks])
    pairs = [x for x in reps if x < orbit[reverse(x, n)]]
    allpairs = np.array([(int(x), int(orbit[reverse(x, n)])) for x in pairs])
    assert np.array_equal(store[masks], store[orbit[masks]])
    assert np.array_equal(store[masks], -store[[reverse(x, n) for x in masks]])
    assert abs(Matrix(store[list(map(mask, pivots))]).det()) == 1
    return masks, store, orbit, reps, allpairs


def hnf(A):
    if not len(A):
        return Matrix.zeros(0, A.shape[1])
    if len(A) > 100:
        A = np.unique(A, axis=0)
    return hermite_normal_form(Matrix(A.tolist()).T).T


def record(A):
    H = hnf(A)
    return [H.rows, [z for z in smith(H) if z > 1]]


def available(m, words):
    _, store, orbit, _, pairs = board(m)
    count = np.bincount(orbit[words], minlength=len(orbit))
    missing = pairs[:, 0][count[pairs].min(axis=1) == 0]
    bad = store[missing]
    return [
        int(np.count_nonzero(count)),
        store.shape[1] - hnf(bad).rows,
        [j for j in range(store.shape[1]) if not np.any(bad[:, j])],
    ]


def cuts(n):
    events = sorted({Fraction(j, 2 * h) for h in range(1, n) for j in range(2 * h + 1)})
    out = set()
    for i, b in enumerate(events[1:]):
        for a in ((events[i] + b) / 2, b):
            q = 2 * a.denominator
            step = 2 * a.numerator
            starts = {
                (side * q // 2 - j * step) % q for j in range(n) for side in range(2)
            }
            out.update(
                sum(1 << j for j in range(n) if (s + j * step) % q >= q // 2)
                for s in starts
            )
    return np.array(sorted(out))


def shortcut(x):
    return (x + (x & 1) * (2 * x + 1)) >> 1


def ideal(n, s, parity):
    q = 2 << s
    z = np.arange(q)
    if parity:
        for _ in range(s):
            z = shortcut(z)
    else:
        z >>= s
    hist = np.zeros(1 << n, dtype=np.int64)
    for begin in range(1, q, 32):
        args = (
            np.arange(q)
            + np.arange(n)[:, None, None]
            * np.arange(begin, min(begin + 32, q), 2)[None, :, None]
        )
        hist += counts(z[(args & (q - 1)).reshape(n, -1)])
    return np.flatnonzero(hist)
