"""Noisy linear backups for a normalized homogeneous lift."""

from fractions import Fraction as F
from itertools import combinations

from ..twentynine.pascal import TemporaryDirectory, comb, p
from .common import prev


def backup(k):
    # With exact mass and bounded backup error, the worst double
    # amplification is the reciprocal of the minimum separation.
    q = [2 * j - k + 1 for j in range(k)]
    sep = min(y - x for x, y in combinations(q, 2))
    assert sep == 2 * k // (k - 1)
    worst = (F(0), ())
    tests = 0
    for triple in combinations(q, 3):
        for x in triple:
            y, z = sorted(set(triple) - {x})
            d = (x - y) * (x - z)
            for i in triple:
                assert i * i - (y + z) * i + y * z == d * (i == x)
            tests += 1
            worst = max(worst, (F(1 + abs(y + z), abs(d)), (x, y, z)))
    return dict(
        k=k, coefficients=q, sep=sep, checks=tests, error=[str(worst[0]), worst[1]]
    )


def run(times, inputs):
    panel = prev("pascal")
    with TemporaryDirectory() as d:
        exe = p.compile_solver(d)
        (row,) = p.solve(exe, p.prepare(cap=-2, sample=[]) + "576 56\n")
    for i, k in enumerate((576, 56, 56), 1):
        assert row[2 * i - 2] == sum(
            comb(3, i) * comb(g - 1, i - 1) * (19 + 32 * g) for g in range(i, k + 1)
        )
    return dict(
        base=panel["range"],
        range=row,
        proofs=[backup(k) for k in (29, 41)],
        counts=sum(comb(r["k"], 3) for r in panel["erased"]),
    )
