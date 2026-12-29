"""Adaptive third origin, adaptive two-reading obstruction and an addressed observer."""

from collections import Counter
from itertools import combinations
from math import gcd

from ..fiftysix.layersignals import margin, points, profile, read, representatives
from .logturns import Q, S, X, calibration, rows, tail, tone, waves


def adaptive():
    allrows = rows()
    summary = []
    for A in allrows:
        slope = (
            sum(k * abs(b) * X ** (k - 1) for k, b in enumerate(A) if k >= 2) + tail()
        )
        remainder = (
            sum(abs(b) * X ** (k - 1) / k for k, b in enumerate(A) if k >= 3) + tail()
        )
        assert slope < Q(18, 100) and remainder < Q(54, 10000)
        summary.append((slope, remainder))
    # Invert u -> u+(2u^2-1)/32 at each of the first two readings.
    a = 9 * X**10
    eta = Q(1, 2**37)
    upper = []
    for j in (2, 3, 5, 7, 11):
        ray = Q(1, 100) if j == 11 else Q(115, 1000)
        rem = Q(54, 10000) + (0 if j == 11 else X)
        e = (rem + eta / 2) * 8 / 7
        assert 2 * e**2 < (ray - ray**3 / 6) ** 2
        q = Q(36, 10) if j == 11 else Q(21, 10)
        eps = Q(8, 9) if j == 11 else eta / X**6
        top = Q(1001, 1000) if j == 11 else Q(113, 100)
        width = (top + eps) / (Q(4, 5) * Q(707, 1000))
        cap = [0, 0, X, 2 * X**2, 0, 4 * X**4, 0, 6 * X**6, 0, 0, 0, a][j]
        assert width < q * (1 - (cap * q) ** 2 / 24)
        for A, B in combinations(allrows, 2):
            if A[:j] == B[:j] and A[j] != B[j]:
                assert abs(A[j] - B[j]) * X ** (j - 1) / j <= cap
                assert j != 11 or A[2] == B[2] == 1
        H = cap * q
        u = (1 - (j * ray) ** 2 / 2) * (1 - (j * H / 2) ** 2 / 2) - (top - 1)
        v = q * Q(6, 5) * ray
        assert u - v > eps
        upper.append([j, ray, q, u - v, eps])
    # At t=pi/22 fix the first report before the second origin is chosen.
    # Both orientations and displacements of the two sources remain feasible.
    q = Q(265, 100)
    speed = []
    total = 0
    for m, n in ((33, 55), (6, 10)):
        B = [0] + [tone(m, k) * tone(n, k) for k in range(1, 25)]
        speed.append(
            sum(
                abs(b) * X ** (k - 1) * (abs(waves(1, 44, k, False)) + 2) / S
                for k, b in enumerate(B)
                if k
            )
            + tail()
        )
        total = max(
            total, sum(k * abs(b) * X ** (k - 1) for k, b in enumerate(B) if k) + tail()
        )
    assert q * (max(speed) + total * q * a / 2) + Q(1, 1000) < Q(4, 9)
    # max over the two orientations of |sin(alpha +- pi/22)|.
    tests = []
    s = Q(314159, 100000 * 22)
    for i in range(13):
        left = s + Q(i, 100)
        right = Q(11 * (i + 1), 100)
        low = left - left**3 / 6
        peak = min(1, right - right**3 / 6 + right**5 / 120)
        limit = Q(82, 100) * q * low + Q(44, 100)
        assert peak < limit
        tests.append([i, peak, limit])
    assert tests[-1][-1] > 1
    assert Q(82, 100) * q * Q(98, 100) > 1
    return {
        "variation": list(map(max, zip(*summary, strict=True))),
        "three": upper,
        "first_speed": speed,
        "curvature": total,
        "later": tests,
    }


def cross(m, n):
    V = {
        (a * 210 // m - b * 210 // n) % 210: a * 210 // m
        for a in points(m)
        for b in points(n)
    }
    assert len(V) == 48 and all(gcd(d, 210) == 1 for d in V)
    vals = []
    for h in range(1, 211):
        if 210 % h:
            continue
        acc = Counter()
        for d, x in V.items():
            for z in range(h):
                if gcd(z, h) == 1:
                    acc[x < 105, (d + z * 210 // h) % 210] += 1
        right = Counter()
        for (_, d), v in acc.items():
            right[d] += v
        table = Counter()
        for (u, d), v in acc.items():
            table[int(u) * 2 + int(d < 105)] += v
        vals.append((h, [table[b] for b in range(4)], right, acc))
    logs = {read(m, n, a) for a in points(m)}
    one = (1, *(0 for _ in range(len(points(m)) - 1)))
    return (len(logs), one in logs), sorted(V.items()), vals


def run(times, inputs):
    calibration()
    p = margin(representatives())
    assert profile(6, 35) == profile(21, 10)
    (log1, x, V), (log2, y, W) = cross(6, 35), cross(21, 10)
    compare = []
    for (a, A, i, ii), (b, B, j, jj) in zip(V, W, strict=True):
        assert a == b and i == j
        assert sum(A[:2]) == sum(B[:2]) == sum(A[2:]) == sum(B[2:])
        compare.append([a, A, B, ii == jj])
    displacements = sorted((d * 210 // 2310, n) for d, n in profile(6, 10))
    assert displacements == [(14 * d, 1) for d in points(15)]
    # Phi_15(1), Phi_15(-1)
    from ..fiftysix.layersignals import phi

    assert [sum(c * u**k for k, c in enumerate(phi(15))) for u in (-1, 1)] == [1, 1]
    return {
        "adaptation": adaptive(),
        "margin": p,
        "unit": [log1, log2],
        "marked": [x, y],
        "gate": compare,
    }
