"""Chain and heat intertwiners in an axis-thinned cube, in every degree."""

from fractions import Fraction as Q
from itertools import combinations, product

import numpy as np

from ..retrospective.dimension import project


def matrices(n):
    cells = list(product(range(3), repeat=n))
    index = {c: i for i, c in enumerate(cells)}
    D = np.zeros((len(cells), len(cells)), dtype=int)
    for j, c in enumerate(cells):
        sign = 1
        for i, k in enumerate(c):
            if k != 2:
                continue
            for b in (0, 1):
                D[index[c[:i] + (b,) + c[i + 1 :]], j] = sign * (2 * b - 1)
            sign = -sign
    assert not (D @ D).any()
    return cells, index, D, D @ D.T + D.T @ D


def trial(n, keep):
    c, _, d, h = matrices(n)
    v, idx, D, H = matrices(len(keep))
    P = np.zeros((len(v), len(c)), dtype=int)
    pinned = P.T.copy()
    for j, t in enumerate(c):
        missing = [x for i, x in enumerate(t) if i not in keep]
        if 2 not in missing:
            k = idx[tuple(t[i] for i in keep)]
            P[k, j] = 1
            if not any(missing):
                pinned[j, k] = 1
    assert np.array_equal(P @ pinned, np.eye(len(v)))
    assert np.array_equal(P @ d, D @ P) and np.array_equal(d @ pinned, pinned @ D)
    assert np.array_equal(P @ h, H @ P) and np.array_equal(d @ P.T, P.T @ D)
    assert np.array_equal(P @ P.T, 2 ** (n - len(keep)) * np.eye(len(v)))
    return [n, keep, int(np.count_nonzero(h @ pinned - pinned @ H))]


def run(times, inputs):
    log = [
        trial(n, k)
        for n in range(1, 5)
        for j in range(n)
        for k in combinations(range(n), j)
    ]
    assert all(r[-1] for r in log)
    # Pin a vertex on one extra bit. Compare squared area of uniform/first
    # character to that of two independent first characters on two old axes.
    z = Q(1, 2)
    norm = (1 + z * z) / 2
    areas = [norm**2 * z ** (2 * w) for w in (1, 2)]
    # Independent exterior-area calculation by direct diffusion and minors.
    B = np.array([[1 + z, 1 - z], [1 - z, 1 + z]], dtype=object) / 2
    H = np.kron(np.kron(B, B), B)
    V = [
        H
        @ np.array(
            [
                Q((-1) ** ((j & x).bit_count()), 2) if x % 2 == 0 else Q(0)
                for x in range(8)
            ],
            dtype=object,
        )
        for j in (0, 2, 4)
    ]
    for target, (i, j) in zip(areas, ((0, 1), (1, 2))):
        assert (
            sum(
                (V[i][a] * V[j][b] - V[i][b] * V[j][a]) ** 2
                for a, b in combinations(range(8), 2)
            )
            == target
        )
    trace = ((1 + z) / 2) ** 3
    assert H.trace() == trace * 8
    return {
        "maps": log,
        "squared": list(map(str, areas)),
        "trace": str(trace),
        "scalar_prediction": str(trace**4),
        "memory": project(),
        "plateau": "1/2",
        "shared": "1/3",
        "independent": "1/4",
    }
