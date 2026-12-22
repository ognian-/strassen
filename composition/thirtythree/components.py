"""Non-diagonal twelve-slot controls by local changes of basis."""

from itertools import product, combinations
from fractions import Fraction
from .common import get


def rank(rows):
    basis = {}
    for row in rows:
        t = list(map(Fraction, row))
        for i, v in enumerate(t):
            if not v:
                continue
            if i not in basis:
                basis[i] = [x / v for x in t]
                break
            for j, a in enumerate(basis[i]):
                t[j] -= a * v
    return len(basis)


def run(times, inputs):
    result = []
    for counts, pattern in get("ranks")["diagonal"]:
        slots = []
        for i, triple in enumerate(pattern):
            e = [int(j == i) for j in range(4)]
            for j, x in enumerate(triple):
                slots.append([x, e, [v * (-1 if j == 2 else 1) for v in e]])
        for i, j in combinations(range(12), 2):
            if slots[i][0] != slots[j][0]:
                continue
            # Preserve the sum at each address by a unit shear.
            slots[i][1] = [v + w for v, w in zip(slots[i][1], slots[j][1])]
            slots[j][2] = [v - w for v, w in zip(slots[j][2], slots[i][2])]
        mats = [
            [a[i] * b[j] for i, j in product(range(4), repeat=2)] for x, a, b in slots
        ]
        for j in (0, 1, 2, 3):
            selected = [
                row for row, (x, a, b) in zip(mats, slots) if j == 3 or x >> j & 1
            ]
            assert list(map(sum, zip(*selected))) == [
                int(j == 3 and a == b) for a, b in product(range(4), repeat=2)
            ]
        dims = [rank(g) for g in [mats, [v[1] for v in slots], [v[2] for v in slots]]]
        assert dims[1:] == [4, 4] and dims[0] > 4
        result.append([counts, dims, slots])
    return result
