"""Bounds on the positive shortcut guard using two finite labelled graphs.

The real metric uses the two inverse branches of the linear interpolation on
[4,6]. All final inequalities use integers and fractions. No eigenvalue solver.
"""

from fractions import Fraction as Q


def vector(limit, scale, up, weights, rounds):
    """Produce positive test weights. Their origin does not enter the proof."""
    import numpy as np

    n = (limit - 1) * scale + 1
    indices = np.arange(n, dtype=np.int64)
    even = np.minimum(2 * indices + scale, n)
    odd = (2 * indices + 2 * up) // 3
    a, b = weights
    assert 0 < min(a, b) and a + b < 2**22
    # Max entry below 2^40 before multiplication. Last slot is the missing edge.
    v = np.full(n + 1, 1 << 39, dtype=np.int64)
    v[-1] = 0
    for _ in range(rounds):
        w = a * v[even] + b * v[odd]
        shift = max(0, int(w.max()).bit_length() - 40)
        v[:-1] = np.maximum(1, w >> shift)
    return v.tolist()


def inequality(v, limit, scale, up, weights):
    """Check all rows using Python integers, rebuilding both edges."""
    n = (limit - 1) * scale + 1
    assert len(v) == n + 1 and v[-1] == 0 and min(v[:-1]) > 0
    a, b = weights
    num, den, where = 0, 1, -1
    for i in range(n):
        even = scale + 2 * i
        floor, rem = divmod(2 * i, 3)
        odd = floor + int(up and rem != 0)
        x = b * v[odd] + (a * v[even] if even < n else 0)
        y = v[i]
        # Upward rounding gives a sublanguage, so take the minimum row ratio.
        if where < 0 or (x * den < num * y if up else x * den > num * y):
            num, den, where = x, y, i
    return Q(num, den), where


def log_interval(r, terms=28):
    """Series for positive logs, after reducing to [1,2]."""
    assert r >= 1
    if r > 2:
        lo, hi = log_interval(r / 2, terms)
        a, b = log_interval(Q(2), terms)
        return lo + a, hi + b
    x = (r - 1) / (r + 1)
    lo = sum(2 * x ** (2 * j + 1) / (2 * j + 1) for j in range(terms))
    return lo, lo + 2 * x ** (2 * terms + 1) / ((2 * terms + 1) * (1 - x * x))


def dimension_row(limit, scale, up, weights, bases, rounds):
    v = vector(limit, scale, up, weights, rounds)
    r, where = inequality(v, limit, scale, up, weights)
    bounds = []
    for w, base in zip(weights, bases, strict=True):
        a, b = log_interval(r / w)
        c, d = log_interval(Q(base))
        bounds.append(a / d if up else b / c)
    bound = min(bounds) if up else max(bounds)
    # Round outwards to eight decimal places, using exact division.
    mantissa = bound * 10**8
    units = mantissa.__floor__() if up else mantissa.__ceil__()
    return {
        "rounding": "up" if up else "down",
        "ratio": str(r),
        "index": where,
        "bound": f"{units // 10**8}.{units % 10**8:08d}",
    }


def panel(scale=4096, rounds=320, real_weights=(1000000, 1067864), limit=70):
    out = {
        "guard": limit,
        "subdivisions": scale,
        "states": (limit - 1) * scale + 1,
        "rounds": rounds,
    }
    for key, weights, bases in (
        ("binary", (1, 1), (2, 2)),
        ("linear", real_weights, (6, 5)),
    ):
        out[key] = {
            "weights": weights,
            "bases": bases,
            "lower": dimension_row(limit, scale, True, weights, bases, rounds),
            "upper": dimension_row(limit, scale, False, weights, bases, rounds),
        }
    return out


if __name__ == "__main__":
    import json

    print(json.dumps(panel(), indent=2))
