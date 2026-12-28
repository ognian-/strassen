"""Measure the oriented shortcut polynomial on four rational annuli.

Floating point roots only suggest centres. All validation uses Gaussian integers.
"""

from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb, gcd, isqrt

import numpy as np
from sympy import Matrix, eye, zeros

from . import calibration

# Keep the denominator fixed in both tests.
B = 639
ANNULI = ((638, 640), (380, 386), (1150, 1159), (1171, 1172))
RADII = (Fraction(1), Fraction(3, 5), Fraction(9, 5), Fraction(11, 6))
D = 1 << 38


def cyclic(n):
    """Integer determinant of 2 S^2 - S + 2 I on the ordinary n-cycle."""
    s = zeros(n)
    for i in range(n):
        s[i, (i + 1) % n] = 1
    return int((2 * s * s - s + 2 * eye(n)).det())


def phase():
    d = [0] + [cyclic(n) for n in range(1, 17)]
    for k in range(1, len(d)):
        q = 1 << k
        # The physical steps use reversed bit order and divide by the final weight.
        a = [d[j] - 2 * d[j - 1] for j in range(1, k + 1)]
        assert all(t % 2 for t in a)
        units = [(a[-1 - i] << i) * pow(a[-1], -1, q) % q for i in range(k)]
        f = calibration.chart(k)
        assert [f[1 << i] for i in range(k)] == units
        assert d[k] == 2 * q - (2 * calibration.unit_powers(k)[k][0] // q)
    return d[1:]


def polynomial(s):
    """Trim the monomial, divide out the content and keep the physical exponents."""
    c = [0] * (s[-1] - s[0] + 1)
    for i, j in enumerate(s):
        c[j - s[0]] = 2 ** (j - s[0]) * 3 ** (len(s) - 1 - i)
    assert gcd(*c) == 1
    return tuple(c)


def certify(c, centres):
    """One simple zero per open disc of radius 1/D. Output modulus brackets times D."""
    h = len(c) - 1
    assert len(centres) == h
    assert all(
        (x - u) ** 2 + (y - v) ** 2 > 4 for (x, y), (u, v) in combinations(centres, 2)
    )
    bounds = []
    for x, y in centres:
        powers = [(1, 0)]
        for _ in range(h):
            a, b = powers[-1]
            powers.append((a * x - b * y, a * y + b * x))
        # Taylor expansion D^h P((x+iy+w)/D) in w.
        remainder = 0
        for i in range(h + 1):
            a = b = 0
            for j in range(i, h + 1):
                f = c[j] * comb(j, i) * D ** (h - j)
                u, v = powers[j - i]
                a += f * u
                b += f * v
            if i == 1:
                slope = max(abs(a), abs(b))
            else:
                remainder += abs(a) + abs(b)
        assert slope > remainder
        r = isqrt(x * x + y * y)
        bounds.append((r - 1, r + 2))
    return bounds


def enclose(c):
    seeds = np.roots(c[::-1])
    return certify(
        c, [(round(float(z.real) * D), round(float(z.imag) * D)) for z in seeds]
    )


def slope(bounds, a, b):
    # No zero on or between the two circles. Both polynomials are primitive.
    assert all(gcd(t, 3 * B) == 1 for t in [a, b]) and B % 2 == 1
    assert all(y * B < a * D or x * B > b * D for x, y in bounds)
    return sum(y * B < a * D for x, y in bounds)


def exp_bounds(x):
    """For 0 < x < 2 the omitted terms after degree 24 have successive ratio < 1/2."""
    assert 0 < x < 2
    v = s = Fraction(1)
    for i in range(1, 25):
        v *= x / i
        s += v
    return s, s + 2 * v * x / 25


def from_words():
    signed = Counter()
    for i, x in enumerate(calibration.prime_masks()):
        for y in calibration.rotations(x):
            signed[y] += 1 if i < 3 else -1
    return signed


def mixed(slopes):
    """Compare two arithmetic instruments after quotienting by the lower marginals."""
    from ..fiftyfive import oddmotion

    n = 11
    f = calibration.chart(n)
    lag_bins = Matrix(calibration.witness()["panels"][0]["minor"])
    change = Matrix(slopes) * lag_bins.inv()
    assert abs(change.det()) == 1 and change[2, :] == eye(4)[2, :]
    sites, k, _, _ = oddmotion.rows(6)
    hist = Counter()
    angles = []
    # Only the quotient needs the same input word for both lags.
    for s, row in zip(sites, k, strict=True):
        x = oddmotion.mask(s)
        a = calibration.lengths(f, x, 12)
        c = polynomial(s)
        bounds = enclose(c)
        assert all(5 * v < 9 * D or 5 * u > 9 * D for u, v in bounds)
        angles.append(
            [
                sum(5 * v < 9 * D for u, v in bounds),
                int((a[0], a[2]) == (6, 9)),
                int((a[1], a[3]) == (8, 10)),
            ]
        )
        for i, z in enumerate(row):
            hist[x % 128, i] += int(z)
    assert all(v == 0 if i == 1 else abs(v) <= 1 for (_, i), v in hist.items())
    mm = Matrix(angles).T * Matrix(k)
    assert mm[:2, :].det() == 5 and mm[[0, 2], :].det() == 1
    return {
        "radial_from_bins": [list(map(int, r)) for r in change.tolist()],
        "twelve_sites": [list(map(int, r)) for r in mm.tolist()],
        "max_abs_low_seven": [
            max(abs(hist[x, j]) for x in range(128)) for j in range(2)
        ],
    }


def run():
    # Coordinates are exactly those in LV ulamodd, not a basis chosen by the root counts.
    masks = calibration.basis()
    physical = from_words()
    assert all(physical[x] == masks.get(x, [0])[0] for x in range(1024))
    assert all(
        Fraction(a, B) < r < Fraction(b, B)
        for (a, b), r in zip(ANNULI, RADII, strict=True)
    )
    slopes = [[0] * 4 for _ in ANNULI]
    cases = {}
    moments = [0] * 5
    lower = upper = Fraction(1)
    for s in combinations(range(10), 5):
        h = sum(1 << j for j in s)
        c = polynomial(s)
        if c not in cases:
            cases[c] = enclose(c)
        bounds = cases[c]
        for j, (a, b) in enumerate(ANNULI):
            z = slope(bounds, a, b)
            for i, t in enumerate(masks.get(h, ())):
                slopes[j][i] += t * z
        if physical[h]:
            assert abs(physical[h]) == 1
            base = sum(c) << s[0]
            for i in range(5):
                moments[i] += physical[h] * base**i
            lo = hi = Fraction(c[-1])
            for u, v in bounds:
                lo *= max(1, Fraction(u, D))
                hi *= max(1, Fraction(v, D))
            if physical[h] > 0:
                lower *= lo
                upper *= hi
            else:
                lower /= hi
                upper /= lo
    eps = 10**8
    gap = 129320137
    assert (
        exp_bounds(Fraction(gap, eps))[1]
        < lower
        <= upper
        < exp_bounds(Fraction(gap + 1, eps))[0]
    )
    assert Matrix(slopes).det() == -1
    return {
        "cyclic_determinants": phase(),
        "distinct_polynomials": len(cases),
        "roots": sum(map(len, cases.values())),
        "denominator": B,
        "annuli": list(map(list, ANNULI)),
        "slopes": slopes,
        "exchange": mixed(slopes),
        "inverse": [list(map(int, row)) for row in Matrix(slopes).inv().tolist()],
        "signed_offset_moments": moments,
        "gap_1e8": [gap, gap + 1],
    }
