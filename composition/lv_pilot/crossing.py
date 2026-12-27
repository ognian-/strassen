"""Rational enclosures for the marked section at a chosen band of frequencies."""

import json
from fractions import Fraction as Q
from math import factorial

from .marked import path

SCALE = 10**10
CENTER = Q(21022, 1000)


def log_unit(t):
    x = (t - 1) / (t + 1)
    assert 0 <= x <= Q(1, 3)
    return 2 * sum(x**j / j for j in range(1, 30, 2))


def phase(n, frequency=CENTER):
    k = n.bit_length() - 1
    assert 0 <= k <= 6
    v = log_unit(Q(n, 2**k)) + k * log_unit(Q(2))
    tail = 7 * 2 * Q(1, 3) ** 31 / 31 / (1 - Q(1, 9))
    assert v + tail < 5 and CENTER * tail < Q(1, SCALE)
    assert 0 < frequency <= CENTER
    t = int(SCALE * frequency * v)
    degree = 320
    # T_d(i t/SCALE), with a single common integer denominator.
    common = factorial(degree) * SCALE**degree
    num = [0, 0]
    term = common
    for j in range(degree + 1):
        num[j % 2] += (-1) ** (j // 2) * term
        if j < degree:
            term, r = divmod(term * t, (j + 1) * SCALE)
            assert not r
    assert Q(t, SCALE) ** (degree + 1) / factorial(degree + 1) < Q(1, SCALE)
    return tuple(Q(a, common) for a in num)


def certify(s):
    _, v = path([s])
    labels = (2, 3, 43, 107, 109)
    x = Q(0)
    for u, n in zip(v, labels, strict=True):
        a, b = phase(n)
        x += int(u.real) * a - int(u.imag) * b
    # Total Euclidean length 8+2 sqrt(2)<11. log(n)<5.
    error = 11 * (Q(3, SCALE) + Q(5, 1000))
    lo = (x - error) * 1000 // 1
    hi = -((-x - error) * 1000 // 1)
    assert hi < 0 if s == -1 else lo > 0
    return {
        "sign": s,
        "centre_value_floor_times_1e6": x * 10**6 // 1,
        "interval_times_1000": [lo, hi],
    }


def cubic(s):
    # Phase band 14.134724 through 14.134726. Use explicit real pairs.
    def multiply(x, y):
        a, b = x
        c, d = y
        return (a * c - b * d, a * d + b * c)

    _, v = path([s])
    w = [
        multiply((int(u.real), int(u.imag)), phase(n, Q(14134725, 10**6)))
        for u, n in zip(v, (2, 3, 43, 107, 109), strict=True)
    ]
    x = sum(
        multiply(multiply(z, z), (a, -b))[0]
        for z, (a, b) in zip(w, w[1:] + w[:1], strict=True)
    )
    # Sum |v_j|^2 |v_{j+1}| <= 4*30. Each of three phases changes by at most d.
    d = Q(3, SCALE) + Q(5, 10**6)
    error = 120 * ((1 + d) ** 3 - 1)
    lo = (x - error) * 1000 // 1
    hi = -((-x - error) * 1000 // 1)
    assert 0 < lo < hi < 200 if s == -1 else 5000 < lo < hi
    return {"sign": s, "interval_times_1000": [lo, hi]}


def run():
    return {
        "frequency_times_1000": [21021, 21023],
        "cubic_frequency_times_1e6": [14134724, 14134726],
        "cubic_real": [cubic(s) for s in (-1, 1)],
        "real_part": [certify(s) for s in (-1, 1)],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
