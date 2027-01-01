"""Continuous switches in a positive moment problem and discrete price controls."""

from fractions import Fraction as Q
from itertools import accumulate
from math import comb, lcm

from composition.sixtyone.diagonal_pi import bounds, coeff, decimal, law

from ._write import emit


def root(k, y, z):
    return 1 - 2 * z + (z ** (k - 1) * (k + (k + 1) * y * z) - 1 - y) / (k - 1 + k * y)


def value(j, y, z):
    return z * (1 - z) + (z**j * (1 + y * z) - (1 + y) * z) / (j - 1 + j * y)


def balance(k, y, z):
    return (1 - y) * (1 + (y * z) ** (k - 1)) - z ** (k - 2) * (1 - y * z) * (
        1 + y ** (k - 1)
    )


def small():
    limits = [Q(36, 100), Q(381, 1000), Q(2, 5), Q(415, 1000), Q(1, 2)]
    sep = [Q(37, 100), Q(39, 100), Q(405, 1000), Q(42, 100)]
    for j in range(3, 8):
        for y in [Q(21, 25), Q(1)]:
            assert root(j, y, limits[j - 3]) < 0
            if j < 7:
                t = sep[j - 3]
                assert root(j, y, t) < 0 < root(j + 1, y, t)
    for k, b in enumerate([Q(21, 25), Q(37, 40), Q(24, 25)], 4):
        assert balance(k, b, limits[k - 3]) > 0
        for j in [k - 1, k]:
            assert value(j, b, 1 / b) < Q(7, 100) < Q(9, 100) < value(j, b, Q(1, 3))
    return list(map(str, limits))


def switch(k, j):  # Numerical illustration only.
    a, b = 0.84, 1.0
    for _ in range(53):
        y = (a + b) / 2
        l, r = 0.0, 0.5
        for _ in range(52):
            z = (l + r) / 2
            if root(j, y, z) > 0:
                l = z
            else:
                r = z
        if balance(k, y, z) > 0:
            a = y
        else:
            b = y
    x = y * z
    ratio = (x + x**k) / (y + y**k)
    h = x - ratio * y
    delta = h / (h + 1 - ratio + 1 / (1 + x) + ratio / (1 + y))
    return [f"{v:.11f}" for v in (x, y, delta)]


def price(k, interval):
    # A pure segment at an exactly specified contact y=1.
    n = k
    den = 2 * n - 1
    a = 1 - Q(2, den)
    l, r = Q(0), Q(1, 2)
    for _ in range(52):
        z = (l + r) / 2
        if root(n, Q(1), z) > 0:
            l = z
        else:
            r = z
    B = 2 / (2 * (1 + a) + value(n, Q(1), z))
    sparse = {0: B * (1 + a), 1: -B, n: B / den}
    # All estimators use the same coefficient grid.
    entries = []
    for label, q in [("jump", sparse)] + [
        (s, {i: Q(v, sum(p)) for i, v in enumerate(coeff(p))})
        for s in ["direct", "centred", "chebyshev"]
        for p in [law(3, s)]
    ]:
        for bits in (8, 16, 24):
            scale = 1 << bits
            D = {i: 3 * comb(2 * i + 4, 3) for i in q}
            common = lcm(*D.values())
            terms = [round(v * scale) * (common // D[i]) for i, v in q.items()]
            total = sum(terms)
            ans = 3 + 2 * Q(total, common * scale)
            lo, hi = interval
            assert ans < lo or ans > hi
            peak = max(
                abs(i).bit_length()
                for i in [*terms, *accumulate(terms), common * scale]
            )

            entries.append(
                [label, bits, peak, decimal(max(abs(ans - lo), abs(ans - hi)))]
            )
    return entries


def run():
    interval = bounds()
    return {
        "upper_roots": small(),
        "switch_pairs": [[k, switch(k, k), switch(k, k - 1)] for k in range(4, 17)],
        "three_terms": price(15, interval),
    }


if __name__ == "__main__":
    emit(run)
