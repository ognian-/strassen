"""Noncommuting transport in three mass coordinates and signed noise."""

from math import sqrt, sin, cos, asinh, atan, fsum
from itertools import permutations, product
from ..thirtythree.pascal import integral, swap
from .common import get


def primitive(x, y):
    return (
        x * asinh(y / sqrt(1 + x * x))
        + y * asinh(x / sqrt(1 + y * y))
        - atan(x * y / sqrt(1 + x * x + y * y))
    )


def area(a, b):
    x, y, X, Y = map(sqrt, (a, b, a + 1, b + 1))
    return primitive(X, Y) - primitive(x, Y) - primitive(X, y) + primitive(x, y)


def signed(w, limit=1):
    m = len(w)
    worst = 0
    base = area(0.5, 0.5)
    arg = None
    for i, j, z in permutations(range(m), 3):
        if j < i:
            continue
        d = 2 * ((i - z) * (w[j] - w[z]) - (j - z) * (w[i] - w[z]))
        if not d:
            return None
        for a, b in product([1, -1], repeat=2):
            x = (a * (w[j] - w[z]) - 2 * b * (j - z)) / (100 * d)
            y = (2 * b * (i - z) - a * (w[i] - w[z])) / (100 * d)
            if min(x, y) <= -0.5:
                return None
            delta = area(0.5 + x, 0.5 + y) - base
            if abs(delta) > worst:
                worst = abs(delta)
                arg = [i, j, z, a, b, x, y, delta]
                if worst > limit:
                    return None
    return worst, arg


def mul(a, b):
    return [[fsum(x * y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


def gap(a, b):
    return max(abs(u - v) for r, s in zip(a, b) for u, v in zip(r, s))


IDENTITY = [[int(i == j) for j in range(3)] for i in range(3)]


def walk(word, n, project):
    m = [0.5, 1.5, 2.5]
    R = IDENTITY
    for letter in word:
        i = abs(letter) - 1
        x = list(map(sqrt, m))
        m[i] += 1 if letter > 0 else -1
        h = sqrt(sum(t * t for j, t in enumerate(x) if j != i))
        y = sqrt(m[i])
        if project:
            # On the unit sphere: move along the meridian, also carry
            # the normal so closed-loop rotations have a common frame.
            theta = atan(y / h) - atan(x[i] / h)
        else:
            theta = integral(lambda u: h / (1 + sqrt(1 + h * h + u * u)), x[i], y, n)
        K = [
            [(x[a] * (b == i) - x[b] * (a == i)) / h for b in range(3)]
            for a in range(3)
        ]
        P = mul(K, K)
        # Hyperbolic and round curvature have opposite signs.
        sign = -1 if project else 1
        E = [
            [
                IDENTITY[a][b]
                + sign * sin(theta) * K[a][b]
                + (1 - cos(theta)) * P[a][b]
                for b in range(3)
            ]
            for a in range(3)
        ]
        R = mul(E, R)
    assert m == [0.5, 1.5, 2.5] and gap(mul(R, list(zip(*R))), IDENTITY) < 1e-12
    return R


def slopes(m, ceiling):
    """Grow each side from zero using only adjacent constraints.
    Verify the returned proposal on all triples separately.
    """
    cap = 4 * m * m

    def grow(left, sign):
        side = [0]
        s = 0
        for _ in range(2 * m):
            low = s
            high = 2 * cap - sum(side)

            def passed(h):
                a, b = (-h, -s) if left else (s, h)
                return signed([0, a * sign, (a + b) * sign], ceiling) is not None

            if high <= low or not passed(high):
                break
            while low + 1 < high:
                mid = (low + high) // 2
                if passed(mid):
                    high = mid
                else:
                    low = mid
            side.append(high)
            s = high
        from itertools import accumulate

        return list(accumulate(side))

    for sign in [1, -1]:
        a, b = grow(True, sign), grow(False, sign)
        if len(a) + len(b) >= 2 * m + 1:
            w = a[::-1] + b
            return [sign * (t - cap) for t in w[: 2 * m + 1]]


def run(times, inputs):
    face = [1, 2, -1, -2]
    other = [2, 3, -2, -3]
    loop = [1, 2, 3, -1, -2, -3]
    frames = []
    for project in [False, True]:
        a, b, c = [walk(w, 512, project) for w in [face, other, loop]]
        frames.append(
            [
                project,
                a,
                b,
                c,
                gap(mul(a, b), mul(b, a)),
                gap(c, walk(loop, 256, project)),
                gap(mul(c, walk([-v for v in reversed(loop)], 512, project)), IDENTITY),
            ]
        )
    assert abs(area(0.5, 0.5) - swap(0.5, 0.5, 1)[3]) < 1e-12
    designs = []
    for row in get("pascal")["designs"]:
        w = row["backup"]
        m = len(w) // 2
        base = signed(w)
        best = [*base, w]
        candidates = 0
        for factor in range(110, 161, 5):
            for start in range(1, 21):
                v = [0, start]
                while len(v) <= m:
                    v.append(
                        2 * v[-1]
                        - v[-2]
                        + round(2 * start * (factor / 100) ** (len(v) - 1))
                    )
                if v[-1] > 8 * m * m:
                    break
                values = [v[abs(i)] - 4 * m * m for i in range(-m, m + 1)]
                candidates += 1
                val = signed(values, best[0])
                if val and val[0] < best[0]:
                    best = [*val, values]
        lo, hi = 0, base[0]
        witness = None
        for _ in range(24):
            trial = (lo + hi) / 2
            offered = slopes(m, trial)
            if offered:
                hi = trial
                witness = offered
            else:
                lo = trial
        if witness:
            candidates += 1
            q = signed(witness)
            if q and q[0] < best[0]:
                best = [*q, witness]
        designs.append([len(w), candidates, base, best])
    return dict(frames=frames, area=designs)
