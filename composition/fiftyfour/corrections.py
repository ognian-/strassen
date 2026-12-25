"""Two obstructions with all pair faces intact on the real Jones chart."""

import json
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import isqrt

import sympy as sp

from .. import jones_degree as jd
from ..campaign53_pilot import fixture
from ..fiftythree import coordination
from .common import old


def difference(updates):
    start = fixture(o=sp.sqrt(4456449))
    env = {s: start[str(s)] for s in jd.INPUTS}
    for x, v in updates.items():
        env[x] = v
    return {
        i: sp.factor(q.xreplace(env))
        for i, q in enumerate(jd.ORIGINAL, 1)
        if sp.cancel(q.xreplace(env)) != 0
    }


def formulas():
    a, b, w = sp.symbols("h v w", positive=True)
    u = 1 + b
    D = 1 + u**2 * (u**2 - 1)
    q = D**2 - 1
    H = sp.sqrt(1 + 4 * q)
    corrected = (H - 1 + a) / u + w
    stale = (H - 1) / u + a + w
    env = {jd.u: u, jd.x: 1 - a, jd.s: a / 9}
    for c, f in [(stale, a * b + u * w), (corrected, u * w)]:
        row = difference({**env, jd.c: c})
        assert set(row) == {6, 7, 11}
        assert sp.expand(row[6] - a * (2 - a)) == 0
        assert sp.expand(row[7] + b * (2 + b)) == 0
        assert sp.expand(row[11] + f * (2 * H + f)) == 0
    assert sp.cancel(corrected - stale + a * b / u) == 0
    assert sp.cancel(sp.diff(corrected, a, b) + 1 / u**2) == 0
    # On a three-axis translation cube, debit b6 and b11 on the d input.
    p, m, T, k, g, P = sp.symbols("p m T k g P")

    # T is the base value of n+4dy after axis 7. P=H7, m=u*w.
    def delta(s, t, z):
        return q * ((T + z) ** 2 - T**2) - (P + s + t) ** 2 + P**2 + t * (2 * H + t)

    assert (
        sp.expand(
            delta(p, m, k + g)
            - delta(p, 0, k)
            - delta(0, m, g)
            - 2 * (q * k * g - p * m)
        )
        == 0
    )
    # With d7=0, prepay d6=k/20 and use d11=0.
    k0 = sp.sqrt(4 + (2 * H * a * b + (a * b) ** 2) / q) - 2
    J = difference({**env, jd.c: stale, jd.d: k0 / 20})
    assert sp.cancel(J[11] + u * w * (2 * H + u * w) + 2 * a * b * u * w) == 0
    # A different triple can even introduce an unwanted nonzero label.
    n = 2 - a
    H0 = sp.sqrt(32 * (n + 1) ** 2 + 1)
    other = {
        jd.n: n,
        jd.d: a / 20,
        jd.f: H0,
        jd.b: a / n**2,
        jd.v: 2 + a - w,
        jd.y: 5 - w,
        jd.u: u,
        jd.c: (H - 1) / u,
    }
    J = difference(other)
    assert set(J) == {4, 7, 11, 13}
    assert (
        sp.expand(J[4] + 2 * a)
        == sp.expand(J[13] - 3 * w)
        == sp.expand(J[7] + b * (2 + b))
        == 0
    )
    assert sp.factor(J[11] - q * ((2 - a * w / 5) ** 2 - 4)) == 0
    assert sp.diff(J[11], a, b, w).subs({a: 0, b: 0, w: 0}) == -sp.Rational(16, 5)
    return {
        "mixed_c": str(sp.factor(sp.diff(corrected, a, b))),
        "mixed_signed": "2*(q*k*g-p*m)",
        "prepaid": "-2*h*v*u*w",
        "other": {str(i): str(t) for i, t in J.items()},
    }


def coefficient(h, v, w):
    """Sign of the one-coordinate length comparison, using only rationals."""
    u = 1 + v
    q = (1 + u**2 * (u**2 - 1)) ** 2 - 1
    p = h * v
    r = q * (80 / u + 400 * p / u**2) - 2 * u * w - p
    return -1 if r < 0 else (r * r > 4 * (1 + 4 * q)) - (r * r < 4 * (1 + 4 * q))


def transition(h, w):
    i, j = 0, 2**38
    assert coefficient(h, Q(i, 2**40), w) < 0 < coefficient(h, Q(j, 2**40), w)
    while j - i > 1:
        k = (i + j) // 2
        if coefficient(h, Q(k, 2**40), w) > 0:
            j = k
        else:
            i = k
    return [i, j]


def bracket(x, b=80):
    lo = isqrt((x.numerator << (2 * b)) // x.denominator)
    return Q(lo, 1 << b), Q(lo + 1, 1 << b)


def nearest(h, v, w):
    """Enclose the unique two-coordinate optimum by the sign of a squared radical."""
    u = 1 + v
    q = (1 + u**2 * (u**2 - 1)) ** 2 - 1
    p = h * v
    # G+p=sqrt(1+4q)+uw+p. For the derivative sign, multiply by u^2*Z.
    # (d*u^2+Z*Z')*Z > (G+p)*Z*Z'. Both sides positive.
    H2 = 1 + 4 * q
    a = u * w
    K = a + p

    def positive(d):
        B = q * (40 + 400 * d)
        M = (d * u * u + B) ** 2
        r = M * (H2 + a * a + q * (80 * d + 400 * d * d)) - B * B * (H2 + K * K)
        z = 2 * (M * a - B * B * K)
        if z > 0:
            return r >= 0 or z * z * H2 > r * r
        return r > 0 and r * r > z * z * H2

    i, j = 0, 1 << 40
    assert not positive(0) and positive(1)
    while j - i > 1:
        k = (i + j) // 2
        if positive(Q(k, 1 << 40)):
            j = k
        else:
            i = k
    x, y = Q(i, 1 << 40), Q(j, 1 << 40)
    # Check that both corrections are strictly positive in this bracket.
    H = bracket(H2)
    assert y > 0 and q * (80 * y + 400 * y * y) < 2 * (H[0] + a) * p + p * p
    Z = [
        bracket((H[i] + a) ** 2 + q * (80 * d + 400 * d * d))[i]
        for i, d in enumerate((x, y))
    ]
    S = [(H[i] + K - Z[1 - i]) / u for i in [0, 1]]
    assert min(S) > 0
    return [[str(v) for v in (x, y)], [str(v) for v in S]]


def run(times, inputs):
    # Rebuild both original charts, local obstructions and exact signs.
    assert json.loads(json.dumps(coordination.run(times, inputs))) == old(
        "coordination"
    )
    stats = Counter()
    amounts = Counter()
    runs = []
    for i, j, k in product(range(9), repeat=3):
        h, v, w = Q(i, 32), Q(j, 1024), Q(k, 32)
        amounts[h * v / (1 + v)] += 1
        if i * j:
            stats[coefficient(h, v, w)] += 1
            if (i, j, k) in [(1, 1, 1), (8, 8, 0), (8, 8, 8), (2, 6, 3)]:
                runs.append([[i, j, k], nearest(h, v, w)])
    assert sum(stats.values()) == 576 and stats[-1] and stats[1]
    return {
        "charts": "coordination",
        "identities": formulas(),
        "lengths": sorted(stats.items()),
        "distinct_shifts": len(amounts),
        "shift_counts": sorted([str(x), n] for x, n in amounts.items()),
        "transition_power": 40,
        "transitions": [
            [i, k, transition(Q(i, 32), Q(k, 32))]
            for i, k in product(range(1, 9), range(9))
        ],
        "two_edits": runs,
    }
