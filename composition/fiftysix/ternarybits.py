"""One erased binary scalar among three arbitrary projections of Haar means."""

from fractions import Fraction as Q
from functools import cache
from math import isqrt
from time import perf_counter

from ..fiftyfive.hintprices import optimize, resistance

S = 2**36


@cache
def bounds(a, m):
    if a == 1:
        assert S % m == 0
        return [S // m] * 2
    # LV interval recursion with dyadic directed rounding and a fixed
    # integer denominator for the correlation parameter.
    A, B = a.numerator, a.denominator

    def feasible(y, up, bits):
        if B * y * y <= (B - A) * S * S:
            return False
        d = 1 << bits
        e = y * (d // S)
        v = e - d
        for _ in range(m):
            if v >= d - e:
                return True
            x = v + e
            z = A * (B - A) * (d * d - x * x)
            w = isqrt(z)
            if not up and w * w < z:
                w += 1
            q = 2 * (A * x - w) - B * v
            v = -(-q // B) if up else q // B
        return False

    low, high = 0, S
    while low + 1 < high:
        y = (low + high) // 2
        for bits in (192, 512, 1024, 2048):
            ok = feasible(y, False, bits)
            if ok == feasible(y, True, bits):
                break
        else:
            raise AssertionError
        if ok:
            high = y
        else:
            low = y
    return [low, high]


def cap(rho):
    """Interior rational triangle and overlap at a strict lower endpoint."""
    a = (1 + rho) / 2
    lo, hi = bounds(a, 4)
    d = Q(2 * lo, S)
    # Choose u>D-1 and v>D-beta just inside the opposite quadrant.
    v = d - Q(isqrt((1 - a).numerator * 2**160 // (1 - a).denominator), 2**80)
    u = d - 1 + Q(1, 2**70)
    assert 0 < u < d - v < v
    assert (d - v) ** 2 <= 1 - a
    assert u * u + v * v + 2 * rho * u * v < 1 - rho * rho
    return [str(rho), lo, hi, str(u), str(v)]


def code(m):
    words = [(a, b, (a + b) % m) for a in range(m) for b in range(m)]
    assert all(len({w[:j] + w[j + 1 :] for w in words}) == m * m for j in range(3))
    return len(words)


def ceil_root(q):
    v = isqrt(q.numerator * S * S // q.denominator)
    return v + int(v * v * q.denominator < q.numerator * S * S)


def run(times, inputs):
    t = perf_counter()
    gains = [-x for x in optimize(4, lambda a: -resistance(a, 4))]
    spectrum = [16, 16, 8, 8, *([4] * 4), *([2] * 8)]
    assert sum(spectrum) == 80
    tables = []
    for m in (2, 4, 8, 16):
        slots = code(m)
        rows = []
        for L, g in enumerate(gains, 1):
            combined = Q(sum(spectrum[: 2 * L]), 80)
            h = L.bit_length() - 1
            floor = Q(min(5, h + 2), 5)
            low = bounds(combined, slots)[0]
            high = bounds(g / 5, slots)[1]
            ranktwo = ceil_root(1 - floor) + (2 * ceil_root(floor) + m - 1) // m
            if L < 16:
                pair = Q(h, 5)
                if m == 2:
                    low = max(low, bounds((1 + pair) / 2, 4)[0])
                # The response ellipse contains an inscribed rectangle
                # with half sides sqrt((1+rho)/2), sqrt((1-rho)/2)
                # in the rotated plane. Use the area of that rectangle.
                area = isqrt(
                    isqrt(
                        (1 - pair * pair).numerator
                        * S**4
                        // (4 * (1 - pair * pair).denominator)
                    )
                )
                low = max(low, area // m)
            assert low <= min(high, ranktwo)
            rows.append([L, low, min(high, ranktwo), high, ranktwo])
        tables.append([m, rows])
    times["cell_bounds"] = perf_counter() - t
    return {
        "scale": S,
        "pair": [cap(Q(k, 5)) for k in range(4)] + [cap(Q(3, 4))],
        "by_alphabet": tables,
    }
