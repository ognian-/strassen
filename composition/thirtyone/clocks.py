"""Two-gain separation slopes and a finite simultaneous-collision diagnostic."""

import json
from fractions import Fraction as F
from itertools import combinations

from ..thirty.cones import c, f
from .common import old
from .fox import extra


def margins():
    base = c.get("clocks", c.XXV)
    scale = base["scale"]
    obs = [base["observations"][i] for i in (0, 1, 4)]
    scores = []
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
            return max(low, -high, 0), max(abs(low), abs(high))

        def score(row, gain):
            terms = [interval(row, t) for t in ids]
            return tuple(
                F(gain * max(t[j] for t in terms), M * scale * (1 + gain) ** 2)
                for j in (0, 1)
            )

        scores.append((ids, [[score(row, gain) for gain in (1, 2)] for row in matrix]))
    worst = [min((min(r[i])[0], ids) for ids, r in scores) for i in range(3)]
    choice = max(range(3), key=lambda j: worst[j])
    assert worst[choice][0] > max(
        min(min(r[i][0][1], r[i][1][1]) for ids, r in scores)
        for i in range(3)
        if i != choice
    )
    return dict(
        worst=[[str(v), ids] for v, ids in worst],
        choice=choice,
        rows=[
            [ids, [[list(map(str, g)) for g in row] for row in r]] for ids, r in scores
        ],
    )


def joint(inputs, design):
    # Positive examples are labelled product differences. An affordable
    # common puncture witness hides all their normalized responses.
    rows = old("cones")["examples"]
    bank = f.bank() + extra(
        json.loads((inputs / (design + ".json")).read_text())["rows"]
    )
    signals = []
    for *_, proof in rows:
        q = proof[-1]
        z = [abs(sum(x * y for x, y in zip(row, q))) for row in bank]
        assert sum(v != 0 for v in z) >= 5
        signals.append(tuple(F(t, max(z)) for t in z))
    signals = sorted(set(signals))
    levels = sorted({x for row in signals for x in row})
    result = []
    for h in levels:
        masks = [sum(1 << j for j, z in enumerate(row) if z > h) for row in signals]
        for cap in (4, 5, 6):
            faces = []
            for i, j, k in combinations(range(len(masks)), 3):
                x, y, z = masks[i], masks[j], masks[k]
                if (
                    max((x | y).bit_count(), (x | z).bit_count(), (y | z).bit_count())
                    <= cap
                    < (x | y | z).bit_count()
                ):
                    faces.append([i, j, k, x, y, z])
            result.append(
                [
                    str(h),
                    cap,
                    sum(t.bit_count() <= cap for t in masks),
                    len(faces),
                    faces[:1],
                ]
            )
    return dict(signals=[list(map(str, z)) for z in signals], sweep=result)


def run(times, inputs):
    return dict(marks=margins(), fox=joint(inputs, "pencil"), four=joint(inputs, "net"))
