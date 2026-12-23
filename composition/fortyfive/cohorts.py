"""Freeze certified codes before changing the starting cohort."""

from ..thirtythree.delay import cohorts, held
from .common import get, past


def run(times, inputs, depth=9):
    earlier = cohorts(depth - 1, 12, budget=4)
    bank = cohorts(depth, 12, budget=4)
    out = []
    seen = set().union(*earlier.values())
    for (d, n, _, _, V), (i, j, _, L, (_, _, base), *_) in zip(
        get("cohorts")["weights"], past(43, "cohorts"), strict=True
    ):
        assert (i, j) == (d, n)
        new = sorted(set(bank.get((d, n), [])) - seen)
        if not new:
            out.append([d, n, 0])
            continue
        w = [sum(x != 1 for x in t) for t in held(new, n)]

        def bill(seq):
            assert (
                len(seq) == len(w) == len(L) and sum(1 << (8 - e) for e in seq) <= 256
            )
            return [
                max(a + b for a, b in zip(L, seq)),
                sum(x * (a + b) for x, a, b in zip(w, L, seq)),
            ]

        out.append(
            [
                d,
                n,
                len(new),
                sum(w),
                bill(base),
                [bill(t[-1]) for t in V],
                bill([(len(L) - 1).bit_length()] * len(L)),
            ]
        )
    return out
