"""Larger gap domain with exact fallback, seven exchanges and valuation strata."""

from collections import Counter
from itertools import product
from math import comb
from tempfile import TemporaryDirectory

from ..piecewise_rdic_pilot import valuations
from ..twentyeight import pascal as p
from .common import old


def jumps(x):
    m = Counter(x)
    return tuple(
        min(valuations(t * u, q) for t, u in m.items())
        - min(valuations(t, q) for t in m)
        for q in (2, 3)
    )


def run(times, inputs):
    panel = old("pascal")
    points = [
        (0, x, y, g - x - y)
        for g in range(25, 33)
        for x in range(g + 1)
        for y in range(g - x + 1)
    ]
    points += list(
        product((0, 1, 16), (0, 17, 37, 97), (0, 19, 51, 127), (0, 31, 71, 167))
    )
    changes = [
        (i, u, v) for i, u, v, L, ok in panel["exchange"]["cases"] if ok and L == 4
    ]
    assert len(changes) == 7
    tally = Counter()
    records = []
    with TemporaryDirectory() as d:
        exe = p.compile_solver(d)
        # Recheck the entire previous range, and extend both gap bounds.
        cover = p.solve(exe, p.prepare(cap=-2, sample=[]) + "320 32\n")
        assert len(cover) == 1
        for i, k in enumerate((320, 32, 32), 1):
            assert cover[0][2 * i - 2] == sum(
                comb(3, i) * comb(g - 1, i - 1) * (19 + 32 * g) for g in range(i, k + 1)
            )
        for move in [None] + changes:
            cells = p.CELLS[:]
            if move:
                j, u, v = move
                cells[j] = (u, v)
            rows = p.solve(exe, p.prepare(cells, -1, points))
            for z, pt in zip(rows, points, strict=True):
                x = p.old.args(pt, p.old.ORDER)
                assert len(z) == 25
                tally[move or (), jumps(x), sum(t == 0 for t in z)] += 1
                if not all(z):
                    records.append([move, pt, [i for i, t in enumerate(z) if not t]])
            if not move:
                for j in (0, -1):
                    assert rows[j] == p.old.minors(p.old.args(points[j], p.old.ORDER))
    return dict(
        range=cover[0],
        points=len(points),
        changes=changes,
        tally=sorted(tally.items()),
        zeros=records,
    )
