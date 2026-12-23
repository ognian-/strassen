"""A single fee, rent and two allowed masks fixed on generator seven."""

from ..fortyfive.quotes import run as generate
from .common import old


def run(times, inputs):
    train = generate(times, inputs, True, False, only=7)

    def gain(row, x, y):
        return row[3] - row[5][x + 1][0] - row[6][y + 1][0]

    best = max(
        (sum(gain(row, x, y) for row in train if row[1:3] == [f, r]), f, r, x, y)
        for f in range(4)
        for r in range(4)
        for x in range(16)
        for y in range(16)
        if (x ^ y).bit_count() <= 1
    )
    score, f, r, x, y = best
    rows = []
    for offset in range(2, 8):
        t = generate(times, inputs, True, True, offset, only=9)
        for j in range(0, len(t), 16):
            p = t[j : j + 16]
            probe = gain(p[f * 4 + r], x, y)
            rows.append(
                [
                    offset,
                    j // 16,
                    probe,
                    sum(a[3] - a[4] for a in p),
                    sum(gain(a, x, y) for a in p),
                ]
            )
    assert (
        sum(a[3] for a in rows)
        == old("incidence")["direct"] - old("incidence")["oracle"]
    )
    return dict(train=best, rows=rows)
