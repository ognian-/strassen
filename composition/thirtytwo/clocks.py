"""Two-gain separation slopes and a finite simultaneous-collision diagnostic."""

import json
from fractions import Fraction as F
from itertools import combinations

from ..thirty.cones import c, f
from ..thirtyone.fox import extra


def margins():
    base = c.get("clocks", c.XXV)
    scale = base["scale"]
    obs = [base["observations"][i] for i in (0, 1, 4)]
    lines = []
    for ids, q, *_ in base["compressed"]["five"]:
        M = max(abs(t) for r in q for t in r)
        a, b, d, e, h, g = q
        matrix = [
            [(2 * a[0], 2 * a[1]), b, d],
            [b, (2 * e[0], 2 * e[1]), h],
            [d, h, (2 * g[0], 2 * g[1])],
        ]

        def interval(row, t):
            low = high = 0
            for col, u in zip(row, obs):
                terms = [x * y for x in col for y in u[t]]
                low += min(terms)
                high += max(terms)
            assert low <= high
            return low, high

        # Both endpoints scale with g/(1+g)^2. Gain two is worse.
        lines.append(
            [
                [tuple(F(2 * v, 9 * M * scale) for v in interval(row, t)) for t in ids]
                for row in matrix
            ]
        )

    def solve(i, j, bound):
        curves = []
        for entry in lines:
            r = []
            for a, b in zip(entry[i], entry[j]):
                for k, sign in [(bound, 1), (1 - bound, -1)]:
                    r.append((sign * a[k], sign * (b[k] - a[k])))
            curves.append(r + [(F(0), F(0))])

        def crosses(seq):
            return {
                t
                for (a, b), (c, d) in combinations(seq, 2)
                if b != d and 0 < (t := (c - a) / (b - d)) < 1
            }

        # First partition at upper-envelope changes of any single set.
        cuts = {F(0), F(1)}
        for r in curves:
            cuts.update(crosses(r))
        points = sorted(cuts)
        for l, h in zip(points, points[1:]):
            active = [max(r, key=lambda t: t[0] + t[1] * (l + h) / 2) for r in curves]
            cuts.update(t for t in crosses(active) if l < t < h)

        def value(t):
            return min(max(a + b * t for a, b in r) for r in curves)

        opt = max((value(t), t) for t in cuts)
        return [str(v) for v in (*opt, value(0), value(1))]

    return [
        [i, j, solve(i, j, 0), solve(i, j, 1)] for i, j in combinations(range(3), 2)
    ]


def run(times, inputs):
    from .net import tolerance

    return dict(
        segments=margins(),
        thresholds=[
            tolerance(f.bank() + extra(r[0]))
            for r in json.loads((inputs / "rays.json").read_text())["designs"]
            if r[1]
        ],
    )
