"""The first two layers of the actual ten-scroll boundary map."""

from collections import Counter
from itertools import combinations, product

import numpy as np

from ..sixtyfour.scroll_thick import PRIME, ROOT, B, block, terms
from ..sixtythree.scroll_modes import eliminate, mod
from ._write import emit

PH = [0, 2, 2, 0, 1, 0, 0, 1, 2, 2]


def maps(d, v):
    full = np.asarray([u for h in range(3) for u in terms(d - h)])
    x = full[(full @ B + np.asarray(v) >= 0).all(1)]
    t = x + np.roll(x, 2, axis=1)
    lo = x[t.min(1) == 0]
    hi = x[t.min(1) == 1]
    y = np.vstack((lo, hi))
    h = d - y.sum(1)
    points = np.zeros((300, len(lo)), float)
    jets = np.zeros((600, len(hi)), float)
    branch = np.zeros((10, 5, 3, 3), float)
    for k, i in product(range(2), range(5)):
        u, ops, w = block(i, k)
        select = np.flatnonzero(
            (((y[:, i] + y[:, i - 2]) == 1) & (np.arange(len(y)) >= len(lo)))
            | ((y[:, i] + y[:, i - 2]) == 0)
        )
        data = np.tile(u, (len(select), 1))
        for j in range(5):
            if j in [i, (i - 2) % 5]:
                continue
            for r in range(1, d + 1):
                ix = y[select, j] >= r
                if ix.any():
                    data[ix] = data[ix] @ ops[j] % PRIME
        hs = h[select]
        for m, j in enumerate([0, 2, 4, 6, 8]):
            q = k * 5 + m
            rot = np.array([pow(ROOT, -3 * 2 * j * 9**a, PRIME) for a in range(5)])
            fac = (
                np.prod(
                    np.array(
                        [
                            [pow(int(q0), int(b), PRIME) for b in e]
                            for q0, e in zip(rot, y[select].T)
                        ]
                    ),
                    axis=0,
                )
                % PRIME
            )
            a = w * pow(ROOT, 11 * PH[q], PRIME) % PRIME
            branch[q, i] = a.T
            off = 6 * (i + 5 * q)
            for s, U in enumerate([a @ a % PRIME, a]):
                z = data * (hs[:, None] == s) - (data @ U) * (hs[:, None] == 2)
                vals = (z * fac[:, None] % PRIME).T
                a0 = select < len(lo)
                points[off + 3 * s : off + 3 * s + 3, select[a0]] = vals[:, a0]
                for r in range(2):
                    a1 = (~a0) & (y[select, i] == r)
                    j0 = off + 3 * s + 300 * r
                    jets[j0 : j0 + 3, select[a1] - len(lo)] = vals[:, a1]
    return points, jets, branch


def study(d, v):
    points, jets, branch = maps(d, v)
    r, left = eliminate(np.column_stack((points, np.eye(300))), points.shape[1])
    assert r == points.shape[1]
    a, _ = eliminate(jets.T, 600)
    losses = []
    for q in range(10):
        for e in (1, 2):
            s = pow(ROOT, 11 * e, PRIME)
            maps0 = []
            for j in range(5):
                i = (q * 5 + j) * 6
                maps0.append(
                    mod(
                        left[:, i + 3 : i + 6] - s * (left[:, i : i + 3] @ branch[q, j])
                    )
                )
            losses.append(np.hstack(maps0))

    def defects(n):
        values = Counter()
        for h in combinations(losses, n):
            width = 15 * n
            if len(left) < width:
                continue
            rank, _ = eliminate(np.hstack(h), width)
            values[width - rank] += 1
        return sorted(values.items())

    return [d, v, r, jets.shape[1], a, defects(1), defects(2)]


def run():
    return [
        study(d, v)
        for d, v in [
            (17, (34, 35, 34, 34, 34)),
            (18, (32,) * 5),
            (18, (31, 31, 34, 31, 34)),
        ]
    ]


if __name__ == "__main__":
    emit(run)
