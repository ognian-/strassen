"""A seven-position decoder with a minimal binary obstruction inside a paid class."""

from itertools import combinations, product
from random import Random

import numpy as np

from .wirecarry import corrected, letters
from .wireminimal import rank
from .wireprices import certificate


def words(m):
    R = np.array(list(product(*([range(2)] * 6 + [range(m)]))))
    bits = R[:, :6].T
    values = [(R[:, -1] == j).astype(int) for j in range(1, m)]
    A = np.vstack(
        [
            np.ones(len(R), dtype=int),
            bits,
            *values,
            *[a * b for a, b in combinations(bits, 2)],
            *[u * v for u, v in product(bits, values)],
        ]
    )
    return R, A


def draw(R, A, S, count, rng):
    blocks = [
        [i for i, v in enumerate(R[:, -1]) if v == j and i not in S]
        for j in sorted(set(R[:, -1]))
    ]
    for trial in range(1, 10001):
        for b in blocks:
            rng.shuffle(b)
        row = [i for b in blocks for i in b]
        if S:
            results = [row[i::count] for i in range(count)]
        else:
            results = [row[i : i + len(A)] for i in range(0, len(row), len(A))]
        if all(rank(A[:, q]) == len(q) for q in results):
            assert sorted(S + [i for g in results for i in g]) == list(range(len(R)))
            return {
                "trial": trial,
                "batches": results,
                "certificates": [corrected(A[:, q], 7) for q in results],
            }
    raise ArithmeticError("no complete draw")


def groups(pattern):
    return [
        [(a, d) for d in range(1 + sum(pattern[:j]), 1 + sum(pattern[: j + 1]))]
        for a in range(1, 7)
        for j in range(len(pattern))
    ]


def run(times, inputs):
    R, A = words(5)
    assert A.shape == (50, 320)
    w = R[:, :4].sum(axis=1) + 3 * (R[:, 4:6].sum(axis=1) + (R[:, 6] == 1)) - 3
    S = [i for i, v in enumerate(w) if not v % 7 and R[i, 6] < 2]
    base = A[:, S]
    assert len(S) == 14 and rank(base) == 13
    z = (R[S, :4].sum(axis=1) == 3).astype(int) + 3 * (
        R[S, :4].sum(axis=1) == 0
    ).astype(int)
    z = z - z[::-1]
    assert sorted(z.tolist()) == [-3] * 3 + [-1] * 4 + [1] * 4 + [3] * 3
    assert not (base @ z % 7).any() and z @ (w[S] // 7) == -13
    extra = []
    for j in (2, 3, 4):
        extra.extend(
            [
                i
                for i, v in enumerate(w)
                if v == 0 and R[i, 6] == j and R[i, :4].sum() == 3
            ][:2]
        )
    T = S + extra
    F = w[T] // 7
    assert len(T) == 20 and rank(A[:, T]) == 19 and (7 * w[T] == 49 * F).all()
    rng = Random(705417)
    big = draw(R, A, T, 6, rng)
    last = corrected(np.vstack([A[:, T], F]), 7)
    small = draw(*words(1), [], 3, rng)
    P = (2, 2, 2)
    Q = (5, 1)
    prices = certificate([groups(P)] * 6 + [groups(Q)], 2)
    assert prices["first"]["loads"] == [50] * 6 + [20]
    assert prices["by_price"] == [(3, 18**6 * 6), (7, 18**6 * 6)]
    assert prices["loads"] == [t * (18**6 * 6) for t in (72, 72, 70, 50, 50, 50, 20)]
    for m in (1, 2, 5):
        H = np.eye(m, dtype=int) * 7
        H[0] = 1
        V = np.eye(m, dtype=int)
        V[0] = [7] + [-1] * (m - 1)
        assert np.array_equal(V @ H, 7 * np.eye(m, dtype=int))
    return {
        "core": S,
        "extra": extra,
        "last": last,
        "large": big,
        "small": small,
        "prices": prices,
        "physical": letters((P, Q)),
    }
