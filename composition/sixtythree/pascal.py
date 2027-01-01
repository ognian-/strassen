"""Exact endpoint bounds and numerical controls on the adaptive Pascal switch."""

from fractions import Fraction as Q
from math import comb

from ._write import emit


def funcs(y, j):
    d = j - 1 + j * y
    a = 1 - (1 + y) / d
    return (
        lambda z: z * (a - z) + z**j * (1 + y * z) / d,
        lambda z: a - 2 * z + z ** (j - 1) * (j + (j + 1) * y * z) / d,
    )


def margin(k):
    b, U = {4: (840, 381), 5: (925, 400), 6: (960, 415)}[k]
    b = Q(b, 1000)
    u = Q(U, 1000)
    f, g = funcs(b, k - 1)
    z = Q(1, 3)
    v = b * (1 + b / 3) * (min(f(z), f(u)) - f(1 / b)) + 2 * g(u) * (1 - b / 3)
    assert v > {4: Q(2, 100), 5: Q(1, 10), 6: Q(146, 1000)}[k]
    return str(v)


def switch(k):
    lo, hi = 0.83, 1.0
    for _ in range(54):
        y = (lo + hi) / 2
        g, h = (funcs(y, j)[1] for j in (k - 1, k))
        l, r = 0.0, 0.5
        for _ in range(54):
            u = (l + r) / 2
            if g(u) + h(u) > 0:
                l = u
            else:
                r = u
        x = y * u
        if 1 - y > u ** (k - 2) * (1 - x) * (1 + y ** (k - 1)) / (1 + x ** (k - 1)):
            lo = y
        else:
            hi = y
    r = (x + x**k) / (y + y**k)
    assert abs(r - (x + x ** (k - 1)) / (y + y ** (k - 1))) < 1e-12
    c = 1 / (x - r * y + 1 - r + 1 / (1 + x) + r / (1 + y))
    return y, x, r, c


def read(k, adjust):
    y, x, r, c = switch(k)
    c *= adjust
    lp = 1 - c / (1 + x)
    d = c * (x - r * y)
    d0 = lp - c * r / (1 + y) + c * r - c
    assert min(d, d0) > 0
    alpha = (x * (1 + x) - d) / (1 + x + d0)
    val = []
    for j in (k - 1, k):
        f, g = funcs(y, j)
        q = -y * g(x / y) / (1 + 2 * x - alpha)
        lam = y ** (2 - j) / (j - 1 + j * y)
        a = 1 + y * (1 - (1 + y) / (j - 1 + j * y))
        t = a - q * alpha
        assert t > 0 and q < 1
        det = y * y * (f(x / y) - f(1 / y)) - q * (1 - x) * (2 + x - alpha)
        assert det > 0
        den = a - a * d0 - d * (1 + lam)
        num = (1 + x) * (t + (q - 1) * x + lam * x**j) + d0 * t + d * (1 - q + lam)
        assert abs(num / den - lp / (1 - lp)) < 1e-11
        val.append(round(det, 12))
    m = lambda i: 1 / (3 * comb(2 * i + 4, 3))
    j = k - 1 if m(1) >= alpha * m(0) else k
    return {
        "k": k,
        "scale": adjust,
        "threshold": round(alpha, 12),
        "d0": round(d0, 12),
        "d": round(d, 12),
        "error": round(2 * lp - 1, 12),
        "endpoint_slack": val,
        "clean_height": 2 * j + 1,
    }


def run():
    return {
        "bounds": [margin(k) for k in range(4, 7)],
        "illustrations": [
            read(k, a) for k in [4, 5, 6, 7, 10, 16, 24] for a in [0.999, 1.0, 1.001]
        ],
    }


if __name__ == "__main__":
    emit(run)
