"""Positive-law demonstrations of the two opposite Pascal continuations."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import sqrt

from ..sixtythree.pascal import funcs, switch
from ._write import emit


def constants():
    # Uniform estimates, independent of the interior blend weight.
    y0 = Q(21, 25)
    x0 = y0 / 3
    d3 = 3 * (1 + y0) - 1
    d4 = 4 * (1 + y0) - 1
    a = 1 + y0 * (1 - (1 + y0) / d3)
    c = 2 / d3
    noise = Q(1, 4) / (1 + Q(2, 3))
    checks = [
        y0**3,
        1 - 4 * (1 - x0) / 8,
        a - noise * (a + 1 + c),
        8 / ((1 + x0) * d3),
        8 / ((1 + x0) * d4),
    ]
    assert min(checks[:2]) > Q(1, 2) and checks[2] > 1
    assert max(checks[3:]) < Q(3, 2)
    return list(map(str, checks))


def L(law):
    return sum(m / (1 + t) for m, t in law)


def moment(law, i):
    return sum(m * t**i for m, t in law)


def endpoint(law, i, s, d):
    return moment(law, i) + s * d * L(law)


def mass_scale(law, t):
    return [(v * t, x) for v, x in law]


def small(d, r, w):
    a = w / r
    t = (a - 1 + sqrt((1 - a) ** 2 + 4 * (d + (1 + d) * a))) / 2
    return [(r * (1 + t) / (1 + t + d), t)]


def large(d, r, w, j, h, y):
    # Reconstruct the two atoms from three boundary equations.
    def value(t):
        return (r - w / (1 + t)) / (1 - d - d / (1 + t))

    def residual(t):
        return (w - d * value(t)) * t ** (j - 1) - d * value(t) - h

    a, b = y - 0.01, y + 0.01
    assert residual(a) < 0 < residual(b)
    for _ in range(60):
        t = (a + b) / 2
        if residual(t) < 0:
            a = t
        else:
            b = t
    m = (w - d * value(t)) / t
    return [(r + d * value(t) - m, 0.0), (m, t)]


def mass_change(k, first, low, gap=1e-6):
    y, x, ratio, c = switch(k)
    d = c * (x - ratio * y)
    r = c * (1 + d / (1 + x))
    w = c * (x - d / (1 + x))
    alpha = w / r
    V = 1 - 2 * c / (1 + x)
    sign = 1 if first == k - 1 else -1
    other = 2 * k - 1 - first
    scale = (-1 if low else 1 / alpha) * gap
    center = w if low else r
    own, opposite = center + sign * scale, center - sign * scale
    r0, r1 = (r, own) if low else (own, w)
    lo = small(d, r0, r1)
    a = endpoint(lo, first, 1, d)
    hi = large(d, r0, r1, first, a, y)
    raw_hi = endpoint(hi, other, -1, d)
    raw_lo = endpoint(lo, other, 1, d)
    assert raw_hi > raw_lo
    b = raw_hi if sign > 0 else raw_lo

    if sign > 0:
        at_one = [((r / (1 + d / 2) if low else w / (1 - d / 2)), 1.0)]
        fee = (
            endpoint(at_one, 1, -1, d) - own
            if low
            else alpha * (own - endpoint(at_one, 0, 1, d))
        )
        f = 1.95 * gap / fee
        moved = mass_scale(lo, 1 - f) + mass_scale(at_one, f)
        pair = [hi, moved]
    else:
        t = hi[1][1]
        if low:
            f = 1.5 * gap / t
            moved = [(hi[0][0] + f, 0.0), (hi[1][0] - f, t)]
        else:
            m = hi[1][0]
            m2 = m + gap / alpha
            moved = [hi[0], (m2, t * m / m2)]
        pair = [moved, lo]

    def fits(law, i, z):
        return abs(moment(law, i) - z) <= d * L(law) + 2e-14

    W = {1 - low: r if low else w, first: a, other: b}
    for law, z in zip(pair, [center + scale, center - scale]):
        assert all(m > 0 and 0 <= t <= 1 for m, t in law)
        assert all(fits(law, i, z0) for i, z0 in W.items())
        assert fits(law, low, z)
    for law in [hi, lo]:
        assert fits(law, 0, r0) and fits(law, 1, r1) and fits(law, first, a)
    assert fits(lo if sign > 0 else hi, low, opposite)
    assert fits(hi if sign > 0 else lo, other, b)

    def margin(law):
        u, v = law
        return (1 - V) * L(u) - (1 + V) * L(v)

    gains = [margin(q) / gap for q in ([hi, lo], pair)]
    assert min(gains) > 0

    # Derivative predictions independent of the moved-law calculation.
    slopes = []
    for j in (first, other):
        D = j - 1 + j * y
        A = 1 + y * (1 - (1 + y) / D)
        C = y ** (2 - j) / D
        lam = (1 - V) / (A - d * (A + 1 + C))
        tilt = -y * funcs(y, j)[1](x / y) / (1 + 2 * x - alpha)
        slopes.append((C, lam, tilt))
    (_, l1, d1), (c2, l2, d2) = slopes
    predicted = (l1 * d1 / l2 - d2) * sign / c2
    assert abs(gains[0] - sign * l1 * d1) < 1e-4
    assert abs((raw_hi - raw_lo) / gap - predicted) < 1e-3
    return {
        "k": k,
        "first": first,
        "delta": d,
        "target_error": V,
        "variable_low": low,
        "low0": r0,
        "low1": r1,
        "opposite": opposite,
        "high": [W[k - 1], W[k]],
        "original": [hi, lo],
        "moved": moved,
        "conflict_per_step": gains,
        "unused_gap_per_step": (raw_hi - raw_lo) / gap,
        "unused_prediction": predicted,
    }


def tapes():
    # Count 5^7 visit words with all slack locations represented by S.
    q = Counter()
    for word in product("AXUWS", repeat=7):
        a, b, u, v = [word.count(c) for c in "AXUW"]
        if min(a, b, u + v) < 2:
            q["deficient"] += 1
        elif b == 2:
            q["split_lows"] += 1
        else:
            assert b == 3 and a == u + v == 2
            j = max(i for i, t in enumerate(word) if t == "X")
            first = next(i for i, t in enumerate(word) if t in "UW")
            if j < first:
                q["split_highs"] += 1
            else:
                q["repeat_corner_" + word[first]] += 1
    return dict(q)


def run():
    return {
        "certificates": constants(),
        "epsilon": 1e-6,
        "laws": [
            mass_change(k, j, i)
            for i in [0, 1]
            for k in (4, 5, 6, 7, 9, 10, 16)
            for j in (k - 1, k)
        ],
        "tapes": tapes(),
    }


if __name__ == "__main__":
    emit(run)
