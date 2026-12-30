"""Positive seven-phase populations, labelled returns and one transported lift."""

from itertools import combinations
from math import prod

import numpy as np

V = (2, 3, 5, 7, 11, 13, 17)
DEN = prod(V)


def steps():
    rad = np.array(V)
    phase = (np.indices(tuple(rad - 1)).reshape(7, -1) + 1) * (DEN // rad)[:, None]
    steps = (phase - np.roll(phase, -1, axis=0)) % DEN
    assert steps.shape == (7, 92160)
    return steps[:, steps[0] == DEN // 6]


def delta(x, y):
    # Records have small consecutive integer ranges.
    gap = np.bincount(x, minlength=max(x.max(), y.max()) + 1) - np.bincount(
        y, minlength=max(x.max(), y.max()) + 1
    )
    j = int(abs(gap).argmax())
    return [int(abs(gap[j])), j, int(gap[j])]


def distances(rows, t):
    # Pay from home to a front block. The i-th selected slot must
    # pass every earlier unselected slot. Record actual crossings.
    marked = set(t)
    slots = list(range(1, 7))
    swaps = []
    for i, w in enumerate(t):
        j = slots.index(w)
        while j > i:
            swaps.append(j)
            slots[j], slots[j - 1] = slots[j - 1], slots[j]
            j -= 1
    assert set(slots[: len(t)]) == marked
    assert len(swaps) == sum(j - i for i, j in enumerate(t, 1))
    v = (rows[0] + rows[list(t)].sum(axis=0)) // DEN
    return v, swaps


def pair(population, order):
    alt = order[:1] + order[2:3] + order[1:2] + order[3:]
    a, b = population[list(order)], population[list(alt)]
    left, right = a.cumsum(axis=0) // DEN, b.cumsum(axis=0) // DEN
    assert all(delta(x, y)[0] == 0 for x, y in zip(left, right, strict=True))
    assert np.array_equal(left[2:], right[2:])
    changes = np.flatnonzero(left[1] != right[1])
    tied = []
    for j in changes:
        x = a[:2, j].sum()
        y = b[:2, j].sum()
        if int(2 * (x % DEN) >= DEN) == int(2 * (y % DEN) >= DEN):
            tied.append(int(j))
    chosen = tied[0] if tied else int(changes[0])
    joint = []
    x = left[1].copy()
    y = right[1].copy()
    for j in range(2, 7):
        x = x * (j + 1) + left[j]
        y = y * (j + 1) + right[j]
        joint.append(
            [
                j + 1,
                delta(x, y),
                delta(left[1] * (j + 1) + left[j], right[1] * (j + 1) + right[j]),
            ]
        )
    curve = []
    for k in range(1, 6):
        for t in combinations(range(1, 7), k):
            if (1 in t) == (2 in t):
                continue
            x, swaps = distances(a, t)
            y, _ = distances(b, t)
            gap = delta(x, y)
            if gap[0]:
                curve.append((len(swaps), gap[0], t, swaps, gap[1:]))
    front = []
    for k, z, t, path, w in sorted(curve, key=lambda q: (q[0], -q[1], q[2])):
        if not front or z > front[-1]["gap"]:
            front.append(
                {
                    "date": len(t) + 1,
                    "positions": t,
                    "crossings": path,
                    "inverse": [-i for i in path[::-1]],
                    "gap": z,
                    "evidence": w,
                    "open": 1 + k,
                    "closed": 1 + 2 * k,
                }
            )
    return {
        "orders": [order, alt],
        "changed": len(changes),
        "same_half": len(tied),
        "tuple": [
            chosen,
            a[:, chosen].tolist(),
            b[:, chosen].tolist(),
            int(left[1, chosen]),
            int(right[1, chosen]),
        ],
        "joint": joint,
        "scalar": front,
    }


def run(times, inputs):
    w = steps()
    assert w.shape == (7, 46080) and not (w.sum(axis=0) % DEN).any()
    return [pair(w, (0, 2, 3, 1, 4, 5, 6)), pair(w, (0, 3, 4, 1, 2, 5, 6))]
