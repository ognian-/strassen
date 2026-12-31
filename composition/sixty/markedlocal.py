"""LX. When overlapping local divisions improve on every fixed partition."""

import itertools

from ..fiftynine._signs import FULL, W, rows
from .markedbanks import rank
from .walkcells import save

PATHS = ((3, 5, 7, 9, 11, 13), (15, 17, 19, 21, 23, 1))
LINK = {u: v for line in PATHS for u, v in itertools.pairwise(line)}
PIVOTS = [0, *range(2, 24), 1]


def matrix(blocks, mask):
    # Rows act on the 24 sums of two products, indexed by incoming edge.
    # Lift the coefficients simultaneously at 4 and at C. Index starts at 0.
    weights = [
        (-1 if mask >> i & 1 else 1) * pow(2, -i, FULL) % FULL for i in range(24)
    ]
    U = []
    for i in range(24):
        row = []
        for j in range(24):
            if i == j:
                row.append(1)
                continue
            b = -int(LINK.get(i) == j)
            c = (
                weights[j] * pow(weights[i], -1, FULL) % FULL
                if j in blocks.get(i, ())
                else 0
            )
            x = b + 4 * ((c - b) * pow(4, -1, FULL) % FULL)
            if x:
                assert 1 <= (j - i) % 24 <= 2 and PIVOTS.index(i) < PIVOTS.index(j)
            row.append(x)
        U.append(row)
    for i, part in blocks.items():
        assert all(
            (weights[i] * x - (weights[j] if j in part else 0)) % FULL == 0
            for j, x in enumerate(U[i])
        )
    return U


def run():
    T = rows()
    binary = [
        sum((x & 1) << j for j, x in enumerate(col)) for col in zip(*T, strict=True)
    ]
    assert all(
        rank([[r[(i + t) % 24] for t in range(6)] for r in T]) == 6 for i in range(24)
    )
    for k in range(24):
        x = 0
        for i in range(24):
            x ^= binary[(k + i) % 24]
            assert x != 0
    assert all(sum(r[i] for i in path) % 2 == 0 for path in PATHS for r in T)
    parts = {i: list(range(i, i + 3)) for i in range(0, 24, 3)}
    schedules = []
    for k in range(8, 25):
        assert len(parts) == k
        for mask in (0, 327144, 1733630, 290272):
            U = matrix(parts, mask)
            for raw in T:
                z = [x + 2 * y for x, y in zip(raw, raw[1:] + raw[:1], strict=True)]
                for i in PIVOTS:
                    if i in (1, 13):
                        assert not z[i] % 2
                    z = [(v - z[i] * b) % 4 for v, b in zip(z, U[i], strict=True)]
                assert not any(z)
        covers = sorted(tuple(v) for v in parts.values())
        schedules.append(covers)
        if k < 24:
            i = next(i for i, t in parts.items() if len(t) > 1)
            q = parts[i].pop()
            parts[q] = [q]
    return {
        "labels": W,
        "columns": binary,
        "paths": PATHS,
        "pivots": PIVOTS,
        "parts": schedules,
    }


if __name__ == "__main__":
    save(run())
