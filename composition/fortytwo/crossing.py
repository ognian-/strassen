"""Finite signed rectangle and multiplication experiments with a placed hub."""

from itertools import product
from collections import Counter
import numpy as np


def measure(term):
    # Term axis k lives on the vertical line x=k, ports in row order.
    # Route a star via an integral median of its terminals in L1.
    nodes = [(i, j) for i, col in enumerate(term) for j, x in enumerate(col) if x]
    return sum(sum(abs(x - sorted(v)[len(v) // 2]) for x in v) for v in zip(*nodes))


def sites(n):
    return [
        v for v in product((-1, 0, 1), repeat=n) if next((x for x in v if x), 0) == 1
    ]


def walsh(n, signed):
    v = [x for x in sites(n) if signed or min(x) >= 0]
    terms = [(x, tuple(s * t for t in y)) for x, y, s in product(v, v, [-1, 1])]
    forms = np.array([np.outer(x, y).ravel() for x, y in terms], dtype=np.int16)
    prices = np.array(list(map(measure, terms)))
    target = np.array(
        [(-1) ** ((i & j).bit_count()) for i, j in product(range(n), repeat=2)],
        dtype=np.int16,
    )
    correction = np.array([1 + abs(i - j) for i, j in product(range(n), repeat=2)])

    def details(ids):
        approx = sum((forms[j] for j in ids), np.zeros_like(target))
        gap = target - approx
        assert np.array_equal(approx + gap, target)
        return [
            len(ids),
            int(np.count_nonzero(gap)),
            int(sum(prices[j] for j in ids) + np.abs(gap) @ correction),
            int(
                (
                    sum(np.abs(forms[j]).sum() for j in ids)
                    + np.abs(gap).sum()
                    - len(target)
                )
                // 2
            ),
            [terms[j] for j in ids],
            gap.tolist(),
        ]

    rows = [details([])]
    for k in (1, 2):
        best = {}
        for i in range(-1, 0) if k == 1 else range(len(terms)):
            lo = max(0, i)
            residual = target - forms[lo:] - (0 if i < 0 else forms[i])
            nnz = np.count_nonzero(residual, axis=1)
            bill = (
                np.abs(residual) @ correction
                + prices[lo:]
                + (0 if i < 0 else prices[i])
            )
            # Lexicographic minimization within each correction support size.
            for j in np.unique(nnz):
                ids = np.flatnonzero(nnz == j)
                idx = int(ids[np.argmin(bill[ids])])
                z = (int(bill[idx]), i, idx + lo)
                if j not in best or z < best[j]:
                    best[j] = z
        for charge, i, j in best.values():
            row = details([j] if i < 0 else [i, j])
            assert row[2] == charge
            rows.append(row)
    return [n, signed, len(terms), len(terms) * (len(terms) + 1) // 2, frontier(rows)]


def frontier(rows):
    return sorted(
        r
        for r in rows
        if not any(
            t[:3] != r[:3] and all(x <= y for x, y in zip(t[:3], r[:3])) for t in rows
        )
    )


def multiplication():
    a, b, c, d = np.eye(4, dtype=np.int64)
    terms = [
        (a + d, a + d, a + d),
        (c + d, a, c - d),
        (a, b - d, b + d),
        (d, c - a, a + c),
        (a + b, d, b - a),
        (c - a, a + b, d),
        (b - d, c + d, a),
    ]
    standard = [
        tuple(
            np.eye(4, dtype=np.int64)[j] for j in (2 * i + k, 2 * k + col, 2 * i + col)
        )
        for i, k, col in product(range(2), repeat=3)
    ]

    def expand(t):
        return np.einsum("i,j,k->ijk", *t)

    target = sum(map(expand, standard))
    assert np.array_equal(target, sum(map(expand, terms)))
    rows = []
    for mask in range(128):
        items = [t for j, t in enumerate(terms) if mask >> j & 1]
        gap = target - sum(map(expand, items))
        sparse = [(int(gap[tuple(t)]), list(map(int, t))) for t in np.argwhere(gap)]
        work = sum(map(measure, items)) + sum(
            abs(w) * (2 + max(t) - min(t)) for w, t in sparse
        )
        cancelled = (
            sum(int(abs(expand(t)).sum()) for t in items) + int(abs(gap).sum()) - 8
        ) // 2
        rows.append([len(items), len(sparse), work, cancelled, mask, sparse])
    return [rows[0], rows[-1], frontier(rows)]


def run(times, inputs):
    hist = Counter()
    for w, x, y, z in product(range(2), repeat=4):
        left = int(w == z and x == y)
        right = int(w == x and y == z)
        assert left == right - (w - y) * (x - z)
        hist[(left, right)] += 1
    return dict(
        binary=sorted(hist.items()),
        walsh=[walsh(n, t) for n in (3, 4) for t in (False, True)],
        matmul=multiplication(),
    )
