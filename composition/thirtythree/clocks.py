"""Two-gain separation slopes and a finite simultaneous-collision diagnostic."""

from fractions import Fraction as F

from ..thirty.cones import c, f
from ..thirtyone.fox import extra


def margins(contrast=None):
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

    from ..thirtytwo.clocks import margins as baseline

    # Rational branch and bound. A convex envelope on a triangle
    # attains its maximum at a vertex. Intersect the upper bounds.
    def trial(bound):
        rows = [
            [(0, 0, 0)]
            + [
                tuple(s * v[k] for v in group)
                for group in zip(*entry)
                for k, s in [(bound, 1), (1 - bound, -1)]
            ]
            for entry in lines
        ]
        from functools import cache

        @cache
        def values(t):
            return [max(sum(a * b for a, b in zip(t, v)) for v in r) for r in rows]

        if contrast:
            i, j = contrast
            # Lower/upper support of a signed interval, with the
            # opposite endpoint used on negative components.
            for r, entry in zip(rows, lines):
                r[0] = (0, 0, 0, 0)
                for k, v in enumerate(r[1:], 1):
                    q = 1 if k % 2 else -1
                    h = bound if q > 0 else 1 - bound
                    z = entry[j][(k - 1) // 2][1 - h]
                    r[k] = (*v, (v[i] - q * z) / 2)
            vertices = [tuple(F(i == j) for i in range(4)) for j in range(4)]
            val = list(map(values, vertices))
            floor, point = max((min(y), v) for y, v in zip(val, vertices))
            return dict(
                lower=str(floor),
                point=list(map(str, point)),
                upper=str(min(map(max, zip(*val)))),
                tested=len(vertices),
            )
        todo = [[(F(1), 0, 0), (0, F(1), 0), (0, 0, F(1))]]
        best = (-1, ())
        for depth in range(17):
            after = []
            upper = best[0]
            for g in todo:
                val = [values(t) for t in g]
                best = max(best, max((min(v), t) for v, t in zip(val, g)))
                cap = min(map(max, zip(*val)))
                upper = max(upper, cap)
                if cap <= best[0]:
                    continue
                mid = [
                    tuple((u + v) * F(1, 2) for u, v in zip(g[i - 1], g[i]))
                    for i in range(3)
                ]
                after.append(mid)
                for i in range(3):
                    after.append([g[i], mid[i], mid[(i + 1) % 3]])
            if upper == best[0]:
                break
            todo = after
        return dict(
            lower=str(best[0]),
            point=list(map(str, best[1])),
            upper=str(upper),
            tested=values.cache_info().currsize,
        )

    return dict(boundary=baseline(), simplex=[trial(i) for i in (0, 1)])


def run(times, inputs):
    from ..thirtytwo.rays import split
    from ..thirtytwo.net import tolerance
    from .common import get

    tests = [split(*pair)[-1] for pair in ((0, 1), (1, 3))]
    out = []
    for r in get("rays")["designs"]:
        if not r[1]:
            continue
        bank = f.bank() + extra(r[0])
        base = tolerance(bank)
        extended = []
        for q in tests:
            v = sorted(abs(sum(a * b for a, b in zip(w, q))) for w in bank)
            extended.append(str(F(v[-5], v[-1])))
        out.append([base[0], extended, str(min(map(F, [base[0], *extended])))])
    return dict(geometry=margins(), tolerance=out)
