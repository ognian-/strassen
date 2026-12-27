"""Finite address alphabets and scalar quantization for critical Haar means."""

from fractions import Fraction as Q
from functools import cache
from math import isqrt


@cache
def parts(a, h):
    n = 2 ** (h - 1)
    return a % 2**n, a >> n


@cache
def shape(a, h):
    if not h:
        return a
    j, k = sorted(shape(b, h - 1) for b in parts(a, h))
    return j + (k << 2 ** (h - 1))


@cache
def splits(a, h):
    seen = {}
    x = a
    while x:
        x = (x - 1) & a
        if not x:
            break
        u, v = shape(x, h), shape(a ^ x, h)
        seen.setdefault((u, v), (x, a ^ x))
    return list(seen)


@cache
def resistance(a, h):
    assert a
    if not h:
        return Q(1)
    weights = [1 / (1 + resistance(b, h - 1)) for b in parts(a, h) if b]
    return 1 / sum(weights)


@cache
def coefficients(a, h, t, e, constant=True):
    # e=1 requires all path hits protected by either duplication or
    # one extra distinct node. The extra flag counts the constant first.
    if not a or t <= 0:
        return 0
    if not h and not constant:
        return 1000000
    if constant:
        nexts = [(a, h)]
    else:
        nexts = [(b, h - 1) for b in parts(a, h) if b]

    def rest(required, lost):
        return sum(coefficients(b, k, required, lost, False) for b, k in nexts)

    return min(rest(t, e), 1 + rest(t - 1 + e, 0), 1 + e + rest(t - 1, e))


def optimize(h, price):
    @cache
    def best(a, k):
        if k == 1 or a.bit_count() <= 1:
            return price(a)
        return min(max(price(u), best(v, k - 1)) for u, v in splits(a, h))

    all_ = 2 ** (2**h) - 1
    return [best(all_, k) for k in range(1, 2**h + 1)]


def proof(a, e, m, up, bits):
    # Scaled integer output coordinates. Bounds round outward at every step.
    d = 2**bits
    b = (e - 1) * d
    if e * e <= 1 - a:
        return False
    for _ in range(m):
        if b >= (1 - e) * d:
            return True
        x = b + e * d
        z = a * (1 - a) * (d * d - x * x)
        assert z >= 0
        y = isqrt(z.numerator // z.denominator)
        if not up and y * y < z:
            y += 1
        exact = 2 * (a * x - y) - b
        b = -((-exact) // 1) if up else exact // 1
        assert b >= (e - 1) * d
    return False


def bracket(a, m):
    lo, hi = 0, 2**36
    scale = hi
    for _ in range(36):
        y = (lo + hi) // 2
        e = Q(y, scale)
        for bits in (192, 512, 1024, 2048):
            lower = proof(a, e, m, False, bits)
            upper = proof(a, e, m, True, bits)
            if lower == upper:
                break
        else:
            raise AssertionError((a, m, e))
        if lower:
            hi = y
        else:
            lo = y
    assert proof(a, Q(hi, scale), m, False, 2048)
    assert not proof(a, Q(lo, scale), m, True, 2048)
    return [lo, hi]


def run(times, inputs):
    h = 4
    linear = [-x for x in optimize(h, lambda a: -resistance(a, h))]
    prices = {}
    for t in range(1, h + 2):
        prices[str(t)] = {}
        for e in range(2):

            @cache
            def price(a, t=t, e=e):
                return coefficients(a, h, t, e)

            prices[str(t)][("plain", "fixed")[e]] = optimize(h, price)
    quantization = {
        str(g): [bracket(g / (h + 1), 2**k) for k in range(1, 8)]
        for g in sorted(set(linear))
    }
    return {
        "m": h,
        "gain": [str(x) for x in linear],
        "costs": prices,
        "error_scale": 2**36,
        "bounds": quantization,
    }
