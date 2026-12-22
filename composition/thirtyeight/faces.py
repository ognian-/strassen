"""Retain every minimum mask and one attaining bank per fee vector."""

from .common import past


def run(times, inputs):
    cases = []
    for i, j, ref, options in past(36, "faces"):
        rows = []
        for m in (15, 1, 2):
            opts = [
                (b, k, a)
                for k, b, a, *_ in options
                if (15 if k == 15 else min(k.bit_count(), 4 - k.bit_count())) == m
            ]
            best = min(opts)[0]
            rows.append([best, [[k, a] for b, k, a in opts if b == best]])
        fixed, single, balanced = [r[0] for r in rows]
        # common fee c, rare fee r. Compare c+r and 2c with no split.
        cases.append(
            [i, j, rows, [fixed - single, fixed - balanced, balanced - single]]
        )
    return cases
