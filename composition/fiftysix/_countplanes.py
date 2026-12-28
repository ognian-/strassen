"""Parity-conditioned support bounds on the four-row Hasse test."""

from math import comb

START = 220
STOP = 224
ROWS = (89, 26, 9, 3)
# Each offset tuple specifies near-zeros of one binomial linear form.
MASKS = (
    (0, (1,)),
    (0, (3,)),
    (0, (0,)),
    (1, (4,)),
    (1, (12,)),
    (2, (17,)),
    (0, (1, 7)),
    (0, (2, 11)),
    (0, (0, 4)),
    (1, (5, 25)),
    (0, (1, 7, 30)),
    (0, (0, 4, 19)),
    (0, (2, 12, 39)),
    (1, (1,)),
    (2, (5,)),
    (2, ()),
    (3, ()),
)


def det(rows):
    if not rows:
        return 1
    return sum(
        (-1) ** i * x * det([row[:i] + row[i + 1 :] for row in rows[1:]])
        for i, x in enumerate(rows[0])
    )


def vectors(i, masks=MASKS):
    shifts = [max(0, comb(i + 1, j + 1).bit_length() - 25) for j in ROWS]
    yield shifts
    for start, offsets in masks:
        end = start + len(offsets) + 1
        table = [[comb(i - h, j) for j in ROWS[start:end]] for h in offsets]
        c = [0] * 4
        for k in range(len(offsets) + 1):
            c[start + k] = (-1) ** k * det(
                [row[:k] + row[k + 1 :] for row in table]
            ) << shifts[start + k]
        M = max(map(abs, c)) or 1
        yield [u * (1 << 20) // M for u in c]
