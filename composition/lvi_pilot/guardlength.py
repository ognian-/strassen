"""Specialize the LV guarded trace and certify two opposite length orders."""

from collections import Counter
from itertools import accumulate
from math import gcd, isqrt

WORDS = ("AAABBABB", "AABAABBB")


def weights(word):
    """Successive differences on the two permitted seven-step branches."""
    e = []
    for symbol in word:
        e.extend({"A": (1, 4, 8, 1), "B": (1, 8, 4, 1)}[symbol])
    e.append(16 * len(word) ** 2)
    n = len(e)
    assert gcd(n, 7) == 1
    return [e[(7 * j + 4) % n] - e[(7 * j + 3) % n] for j in range(n)]


def trace(word):
    """Multiply 2 by 2 matrices over the nonnegative Laurent polynomials."""

    def shift(c, v):
        return Counter({j + v: m for j, m in c.items()})

    a, b, c, d = Counter({0: 1}), Counter(), Counter(), Counter({0: 1})
    for v in weights(word):
        a, b, c, d = a + b, shift(a, v), c + d, shift(c, v)
    return a + d


def numerator(t):
    return [t.get(j, 0) for j in range(min(t), max(t) + 1)]


def divide(c, times):
    """Coefficients in ascending order. Divide exactly by (x-1)**times."""
    for _ in range(times):
        partial = list(accumulate(reversed(c)))
        assert partial[-1] == 0
        c = partial[-2::-1]
    return c


def signs(c):
    assert min(c) >= 0 and max(c) > 0
    return {
        "degree": len(c) - 1,
        "positive": len(c) - c.count(0),
        "minimum": min(c),
        "maximum": max(c),
        "sum": sum(c),
    }


def evaluate(c, x):
    value = 0
    for v in reversed(c):
        value = x * value + v
    return value


def roots(b, count):
    """The unique t mod 2**h with B(2t) divisible by 2**(h+2)."""
    t = 0
    for h in range(1, count + 1):
        mask = (1 << (h + 2)) - 1

        def remainder(s, h=h, mask=mask):
            # Terms above degree h+1 vanish since the argument is even.
            z = 0
            for v in reversed(b[: h + 2]):
                z = (z * (2 * s) + v) & mask
            return z

        other = t + (1 << (h - 1))
        pair = remainder(t), remainder(other)
        assert sorted(pair) == [0, 1 << (h + 1)]
        if pair[0]:
            t = other
        yield t


def run():
    first, second = map(trace, WORDS)
    assert first == {-j: m for j, m in second.items()}
    a, b = map(numerator, (first, second))
    assert a == b[::-1]
    r, s = -min(first), -min(second)
    assert (r, s) == (1060, 1057)
    raw = divide([x - y for x, y in zip(a, b)], 1)
    adjusted = divide([y - x for x, y in zip(a + [0] * 3, [0] * 3 + b)], 3)
    assert a[:3] == [2, 0, 0] and b[:3] == [4, 2, 0]
    lifts = list(roots(b, s - 2))
    # Bound exp(length) by truncating the radical. Ratios are certified
    # by integer arithmetic. The adjusted ratio is the raw ratio / 3**3.
    floors = []
    for c, k in ((a, r), (b, s)):
        e = evaluate(c, 3)
        assert gcd(e, 3**k) == 1
        floors.append((e + isqrt(e**2 + 4 * 3 ** (2 * k))) // 2)
    u, v = floors
    scale = 10**12
    lo, hi = scale * u // (v + 1), scale * (u + 1) // v
    assert lo == hi
    return {
        "words": list(WORDS),
        "terms_each": len(first),
        "independent_sets_each": sum(first.values()),
        "denominator_powers": [r, s],
        "reflected": True,
        "raw_after_one_division": signs(raw),
        "adjusted_after_three_divisions": signs(adjusted),
        "q3_floor_scaled_exp_gap": lo,
        "scale": scale,
        "q2_content": [gcd(2**k, evaluate(c, 2)) for c, k in ((a, r), (b, s))],
        "unique_lifts_checked": len(lifts),
        "first_lifts": lifts[:10],
    }
