"""Abstain from a fixed probe on visible diversity and rate."""

from ..fortyfive.quotes import run as source
from .common import old, past


def run(times, inputs):
    _, f, r, x, y = old("incidence")["train"]
    rows = []
    for offset in range(8):
        panel = source(times, inputs, True, True, offset, only=9)
        group = [q for q in past(35, "quotes")[offset::8] if q[0] == 9]
        assert len(panel) == 16 * len(group)
        for j, (_, A, B, rate, *_) in enumerate(group):
            row = panel[16 * j + 4 * f + r]
            rows.append(
                [
                    offset,
                    [len(set(A)), len(set(B)), rate],
                    row[3] - row[5][x + 1][0] - row[6][y + 1][0],
                ]
            )
    kept = [
        k
        for k in sorted({tuple(u) for o, u, v in rows if o < 2})
        if sum(v - 1 for o, u, v in rows if o < 2 and tuple(u) == k) > 0
    ]
    return [
        kept,
        rows,
        [
            sum(
                v - 1
                for o, u, v in rows
                if o >= 2 and (not abstain or tuple(u) in kept)
            )
            for abstain in (False, True)
        ],
    ]
