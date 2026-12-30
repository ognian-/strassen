"""Integer certificates for the rate boundaries of the two-swap menu."""

from fractions import Fraction as F
from functools import cache
from math import floor

SCALE = 10**14


@cache
def bracket(x, t):
    """Raise rational x to rational t. Certify the guess with integer powers."""
    if x in (0, 1) or t == 1:
        return x, x
    n, m = t.as_integer_ratio()
    a, b = x.as_integer_ratio()
    y = floor(float(x) ** float(t) * SCALE)
    rhs = a**n * SCALE**m
    z = b**n
    while y**m * z > rhs:
        y -= 1
    while (y + 1) ** m * z <= rhs:
        y += 1
    return F(y, SCALE), F(y + 1, SCALE)


def mixed(k, r):
    h = F(1, 2)
    return (
        (1, k, k * h, k * r),
        (1 - k, (1 - k) * h, (1 - k) / (2 - k), (1 - k) / (2 - k), (1 - k) * r),
        (h, 1 / (2 - k), 1 / (2 - k), 1, r),
        (1 - r,),
    )


def bound(row, t):
    if t == 0:
        return max(row)
    if t == 1:
        return sum(row)
    # Normalize first to avoid tiny denominators becoming large after rooting.
    b = max(row)
    if not b:
        return F()
    x = sum(bracket(val * F(1, b), 1 / t)[1] for val in row)
    return b * bracket(x, t)[1]


def prices(t):
    # Floating point only proposes rational allocations and demands.
    t = float(t)
    a = (1 + 2**t) ** (1 / t)
    b = 2 ** (1 / t)
    h = a + b + 1
    l = min(b / (b + h), 2 ** (-1 / (1 - t)))
    r = min(1.0, (l * h / ((1 - l) * b)) ** t)
    return a, b, h, l, r


def guess(t):
    if t < F(1, 256):
        return F(1), F(1)
    if t > F(255, 256):
        return F(2, 3), F(0)
    *_, r = prices(t)
    return F(round((2 / (1 + 2 ** float(t))) * 10**7), 10**7), F(
        round(r * 10**7), 10**7
    )


def certify(e, L, t, k, r):
    ceiling = bracket(e, 1 - t)[0] * bracket(L, t)[0]
    return sum(bound(row, t) for row in mixed(k, r)) <= ceiling


def cover(e, L, gaps=()):
    pieces = []

    def extend(x, y):
        mid = (x + y) / 2
        k, r = guess(mid)
        if all(certify(e, L, t, k, r) for t in (x, y)):
            pieces.append([x, y, k, r])
        else:
            assert y - x > F(1, 4096)
            extend(x, mid)
            extend(mid, y)

    for a, b in gaps or [(F(), F(1))]:
        extend(a, b)
    return pieces


def excluded(e, L, t):
    a, b, h, l, _ = prices(t)
    raw = [x * (1 - l) / h for x in (a, b, 1, a / 2, a / 2, b)] + [l, l]
    z = [F(floor(v ** float(1 - t) * 10**8) - 1, 10**8) for v in raw]
    assert all(v >= 0 for v in z) and sum(z[6:]) <= 1
    for cell in ((0, 1, 2, 6), (1, 2, 3, 4, 6), (2, 3, 4, 5, 7)):
        assert sum(bracket(z[j], 1 / (1 - t))[1] for j in cell) <= 1
    assert sum(z) > bracket(e, 1 - t)[1] * bracket(L, t)[1]
    return [t, z]


def run(times, inputs):
    # The upper proof interpolates each fixed allocation, not its price envelope.
    pairs = [
        ((F(24506, 10000), F(7)), (F(24507, 10000), F(7)), F(109, 125)),
        ((F(2), F(74969, 10000)), (F(2), F(74971, 10000)), F(22, 35)),
    ]
    return [
        {
            "exclude": bad,
            "dual": excluded(*bad, t),
            "include": good,
            "segments": cover(*good),
        }
        for bad, good, t in pairs
    ]
