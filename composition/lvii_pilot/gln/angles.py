"""Farey gaps, visibility at first overlap, and recovery on the odd orbit."""

from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import pairwise
from math import atan, gcd, isqrt, pi, sin

BANDS = (4, 6, 12, 30, 36, 60, 70)


@lru_cache(maxsize=256)
def farey(r):
    assert r >= 1
    return tuple(sorted({F(t, b) for b in range(1, r + 1) for t in range(b + 1)}))


def clearance(x, r):
    return min(abs(t * x - round(t * x)) for t in range(1, r + 1))


def gaps(r, h):
    for lo, hi in pairwise(farey(r)):
        a, b = lo.numerator, lo.denominator
        c, d = hi.numerator, hi.denominator
        assert b * c - a * d == 1 and b + d > r
        u, v = (a + h) / b, (c - h) / d
        if u < v:
            yield u, v


def tail(r, h):
    s = sum((v - u for u, v in gaps(r, h)), F())
    z = sum(
        (
            max(0, 1 - (i + j) * h) / (i * j)
            for i in range(1, r + 1)
            for j in range(r - i + 1, r + 1)
            if gcd(i, j) == 1 and (i + j) * h < 1
        ),
        F(),
    )
    assert z == s
    return s


def jumps(r):
    c = Counter()
    for x, y in pairwise(farey(r)):
        b, d = x.denominator, y.denominator
        c[b + d] += F(b + d, b * d)
    return c


def interval_mode(gap, m):
    lo, hi = gap
    return (
        (sin(2 * pi * m * hi) - sin(2 * pi * m * lo)) / (2 * pi * m)
        if m
        else float(hi - lo)
    )


def shell_mode(r, h, m):
    return sum(interval_mode(e, m) for e in gaps(r - 1, h)) - sum(
        interval_mode(e, m) for e in gaps(r, h)
    )


def ramanujan(r, m):
    # Structural zero by the integral root sum, without tolerance tests.
    v = [0] * (r + 1)
    for d in range(1, r + 1):
        v[d] = int(m % d == 0) * d - sum(v[e] for e in range(1, d) if d % e == 0)
    return v[r]


def mode_before(r, h, m):
    return ramanujan(r, m) * (sin(2 * pi * m * h / r) / (pi * m) if m else 2 * h / r)


def loss(r, h, m):
    v = mode_before(r, h, m)
    if h > F(1, 2 * r - 1):
        v -= 2 * interval_mode(((1 - h) / (r - 1), (1 + h) / r), m)
    return v


def orbit(r, values):
    n = 2 * r - 1
    assert len(values) == n
    return [values[(i - 2) % n] + values[(i + 2) % n] for i in range(n)]


def inverse(r, readings):
    n = 2 * r - 1
    return [
        sum((-1) ** j * readings[(i + 2 + 4 * j) % n] for j in range(n))
        for i in range(n)
    ]


def pin(r):
    """The inverse outputs twice the requested values."""
    n = 2 * r - 1
    z = [int(j == 0) for j in range(n)]
    a = inverse(r, z)
    assert orbit(r, a) == [2 * t for t in z]
    assert set(a) == {-1, 1}
    y = [(-1) ** j * (1 + j * j) for j in range(n)]
    assert inverse(r, orbit(r, y)) == [2 * v for v in y]
    return {
        "order": n,
        "largest_integral": 2,
        "scaled_norm": str(F(n, 2)),
        "jump_norm": str(F(r * (r - 1), 2)),
    }


def exact():
    pairs = frequencies = 0
    full = []
    for r in range(1, 31):
        for lo, hi in pairwise(farey(r)):
            b, d = lo.denominator, hi.denominator
            peak = F(lo.numerator + hi.numerator, b + d)
            for x in (lo, (lo + peak) / 2, peak, (peak + hi) / 2, hi):
                assert clearance(x, r) == min(b * (x - lo), d * (hi - x))
                pairs += 1
        val = jumps(r)[r + 1]
        bound = 2 * sum(F(1, j) for j in range(1, r + 1))
        if val == bound:
            full.append(r + 1)
        assert val <= bound and (val == bound) == all(
            (r + 1) % j for j in range(2, isqrt(r + 1) + 1)
        )
        if r < 3:
            continue
        joint = (F(1, 2 * r - 1) + F(1, 2 * r - 2)) / 2
        for m in range(13):
            for h in (F(1, 2 * r + 1), F(1, 2 * r - 1), joint):
                assert abs(loss(r, h, m) - shell_mode(r, h, m)) < 1e-10
                frequencies += 1
    arms = []
    for r in BANDS:
        n = 2 * r - 1
        cause = jumps(r)
        assert cause[n] == 2 * F(n, r * (r - 1))
        assert all((8 * m) % n or (8 * m // n) % 2 == 0 for m in range(n))
        arms.append(
            {
                "r": r,
                "orbits": pin(r),
                "hidden_through_20": [m for m in range(1, 21) if not ramanujan(r, m)],
                "peaks": len(farey(r)) - 1,
                "jump": str(cause[n]),
            }
        )
    return {
        "farey_samples": pairs,
        "complete": full,
        "integrals_checked": frequencies,
        "controls": arms,
    }


def gaussian_angles(limit):
    sieve = bytearray(limit + 1)
    sieve[0] = sieve[1] = 1
    for p in range(2, isqrt(limit) + 1):
        if not sieve[p]:
            sieve[p * p :: p] = b"\1" * ((limit - p * p) // p + 1)
    z = {}
    for a in range(2, isqrt(limit) + 1):
        for b in range(1, min(a - 1, isqrt(limit - a * a)) + 1):
            n = a * a + b * b
            if not sieve[n]:
                assert n not in z
                z[n] = 4 * atan(b / a) / pi
    assert sorted(z) == [q for q in range(5, limit + 1, 4) if not sieve[q]]
    return z


def field(limit=10**6):
    source = gaussian_angles(limit)
    total = len(source)
    raw = list(source.values())
    margin = [1.0] * total
    cheap = []
    err = 1.0
    for t in range(1, max(BANDS) + 1):
        for k, x in enumerate(raw):
            a = t * x
            d = abs(a - round(a))
            margin[k] = min(margin[k], d)
        if t in BANDS:
            for z in (2 * t + 1, 2 * t - 1, 2 * t - 2):
                h = F(1, z)
                d = float(h)
                keep = sum(y > d for y in margin)
                err = min(err, min(abs(y - d) for y in margin))
                cheap.append(
                    {
                        "rank": t,
                        "threshold": str(h),
                        "count": keep,
                        "limit": str(tail(t, h)),
                    }
                )
    assert err > 1e-11
    return {"population": total, "limit": limit, "stats": cheap, "margin_gt": "1e-11"}


def run():
    return {"analysis": exact(), "angles": field()}
