"""LXI. Fixed triangle of split Gaussian angles. Integer enclosures and exact counts."""

from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from math import isqrt

from .aperture import angular, determinant, output
from .aperture_moves import TRIANGLE, coefficients

S = 10**20
ERR = 512


def series(a, b):
    # Floor iterations for S*x^(2j+1). Prior rounding contracts by <=1/4.
    assert 0 < 2 * a <= b
    u = a * S // b
    x, y = a * a, b * b
    v = 0
    for j in range(1, 61, 2):
        v += u // j if j % 4 == 1 else -(u // j)
        u = u * x // y
    return v


BASE = 4 * series(1, 5) - series(1, 239)


def turn(u, v):
    # Distance of atan(v/u)/(pi/4) from the nearest integer.
    h = series(v, u) if 2 * v <= u else series(u - v, u + v)
    return min(h, BASE - h)


def count(bound):
    prime = bytearray([1]) * (bound + 1)
    for k in range(2, isqrt(bound) + 1):
        if prime[k]:
            prime[k * k :: k] = bytes((bound - k * k) // k + 1)
    values = sorted(
        turn(u, v)
        for u in range(2, isqrt(bound) + 1)
        for v in range(1, min(u - 1, isqrt(bound - u * u)) + 1)
        if prime[u * u + v * v]
    )
    assert len(set(values)) == len(values) == sum(prime[5::4])
    return values


def census(turns, margin):
    columns = list(zip(*coefficients(TRIANGLE), strict=True))
    prefix = [0]
    for v in turns:
        prefix.append(prefix[-1] + v)
    answer = 0
    weight = 0
    for h, u in enumerate(turns):
        start, stop = 0, len(turns)
        for t, x, y in columns:
            cut = margin * (abs(x) + abs(y)) - t * BASE - x * u
            if y > 0:
                start = max(start, bisect_right(turns, cut // y))
            elif y < 0:
                stop = min(stop, bisect_left(turns, -((-cut) // y)))
            else:
                raise ArithmeticError
        if start >= stop:
            continue
        # The triangle lies strictly on the a>b side of the diagonal.
        assert stop <= h
        size = stop - start
        answer += size
        weight += (2 * u - BASE) * size + 2 * (prefix[stop] - prefix[start])
    return answer, weight


def run():
    coords = list(map(angular, TRIANGLE))
    den = determinant(*coords)
    area = Q(den, 2 * coords[0][0] * coords[1][0] * coords[2][0])
    # Mean of affine width discrepancy on the triangle.
    height = Q(15625, coords[2][0])
    result = {}
    for bound in (1000, 10000, 100000, 1000000):
        sample = count(bound)
        n = len(sample)
        k, y = census(sample, ERR)
        assert census(sample, -ERR) == (k, y)
        raw = Q(15625 * y, BASE * den * k)
        error = Q(15625 * 4 * ERR, BASE * den)
        result[bound] = {
            "split": n,
            "ordered": n * (n - 1),
            "inside": k,
            "incidence": Q(k, n * (n - 1)),
            "mean_width_gap": [raw - error, raw + error],
        }
    return {
        "triangle": coords,
        "area": area,
        "law": 4 * area,
        "conditional_mean_gap": height / 3,
        "error_ticks": ERR,
        "turn_ticks": BASE,
        "observed": result,
    }


if __name__ == "__main__":
    output(run)
