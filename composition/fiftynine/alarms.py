"""What a sensor must separate before the first physical action."""

from fractions import Fraction as F

from mpmath.ctx_iv import MPIntervalContext

from .support import cover


def alarm(iv, t):
    # At the active slope the distinguished source probabilities are z / sum(z).
    w = 1 - t
    a = (1 + 2**t) ** (1 / t)
    b = 2 ** (1 / t)
    g = a + b + 1
    ell = 2 ** (-1 / w)
    assert ell < b / (b + g)
    k = 2 / (1 + 2**t)
    r = (ell * g / ((1 - ell) * b)) ** t
    j = (1 - k) / (2 - k)
    assert 0 < j < iv.mpf(1) / 4 and iv.mpf(1) / 2 < r < 1
    z = [(v * (1 - ell) / g) ** w for v in (a, b, 1, a / 2, a / 2, b)] + [
        iv.mpf(1) / 2
    ] * 2
    A, B, C, D, E, G, U, V = [x / sum(z) for x in z]
    p = A + B + C / 2 + (D + E) * j + U * r

    def h(x, y):
        return x * iv.ln(1 + y / x) + y * iv.ln(1 + x / y)

    first = h(p, 1 - p) - C * iv.ln(2) - (D + E) * h(j, 1 - j) - U * h(r, 1 - r)
    # Pool b into a, e into d, v into f. Only the warning is retained.
    second = h(A + B, (D + E) * j) + h(C / 2 + (D + E) * (1 - j) + G + V, U * (1 - r))
    return (first + second) / iv.ln(2), r, j


def run(times, inputs):
    # Outside this interval the price L=7.4969 works against every slope.
    x, y = F(39, 64), F(41, 64)
    outside = cover(F(2), F(74969, 10000), ((F(), x), (y, F(1))))
    iv = MPIntervalContext()
    iv.dps = 25
    n = 8192
    limits = [(1001, 1500), (510, 900), (100, 220)]
    for i in range(int(n * x), int(n * y)):
        stats = alarm(iv, iv.mpf([i, i + 1]) / n)
        for v, (lo, hi) in zip(stats, limits, strict=True):
            assert lo < 1000 * v < hi, (i, v, lo, hi)
    return {
        "outside": outside,
        "inside": [x, y],
        "denominator": n,
        "bounds_in_thousandths": limits,
        "classes": ["ab", "c", "de", "fv", "u"],
    }
