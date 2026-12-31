"""Common diagonal recalibration of a projective observer."""

from functools import cmp_to_key
from itertools import combinations

from gmpy2 import mpq, mpz, sign


def gaps(G, H):
    """Projective order is fixed throughout a positive gain change."""
    n = len(G)
    assert G[-1] == 0 and all(G[:-1])
    s = [(abs(u), v if u > 0 else -v) for u, v in zip(G, H, strict=True)]

    def order(i, j):
        return sign(s[i][1] * s[j][0] - s[j][1] * s[i][0])

    path = sorted(range(n - 1), key=cmp_to_key(order)) + [n - 1]
    result = []
    for i, j in zip(path, path[1:] + path[:1], strict=True):
        a, b = G[i] * G[j], H[i] * H[j]
        c = abs(G[i] * H[j] - G[j] * H[i])
        assert c
        result.append((a, b, c, sorted([i, j])))
    return result


def active(lines, u, v):
    """All largest absolute cotangents at squared gain u/v."""
    best = mpz(-1)
    den = mpz(1)
    pairs = []
    for a, b, c, pos in lines:
        eft = a * v + b * u
        numerator = abs(eft)
        cmp = numerator * den - best * c
        if cmp >= 0:
            if cmp > 0:
                best, den = numerator, c
                pairs = []
            pairs.append([pos, sign(eft) * sign(b * u - a * v)])
    return best, den, pairs


def receipt(lines, u, v):
    a, b, p = active(lines, u, v)
    # A compact interval at resolution 2^-32 for the cotangent. It is not
    # needed for the exact comparison or the active-pair certificate.
    from math import isqrt

    return {"active": p, "cot32": isqrt((a * a << 64) // (b * b * u * v))}


def optimum(G, H):
    """Float proposals, followed by exact primal and derivative checks."""
    lines = gaps(G, H)
    base = receipt(lines, mpz(1), mpz(1))
    trial = [(float(mpq(a, c)), float(mpq(b, c))) for a, b, c, _ in lines]
    lo, hi = -100.0, 100.0
    # This search proposes the active pair(s) only. It supplies no bound.
    for _ in range(80):
        q = (lo + hi) / 2
        t = 2**q
        x, y = max(trial, key=lambda p: abs(p[0] + t * p[1]))
        if (x + y * t) * (y * t - x) > 0:
            hi = q
        else:
            lo = q
    order = sorted(range(len(lines)), key=lambda i: -abs(trial[i][0] + t * trial[i][1]))

    def candidates():
        for i in order[:2]:
            a, b, c, _ = lines[i]
            if a * b > 0:
                yield a, b
        for i, j in combinations(order[:6], 2):
            a, b, c, _ = lines[i]
            x, y, z, _ = lines[j]
            for s in [1, -1]:
                yield s * x * c - a * z, b * z - s * y * c

    for u, v in candidates():
        if u * v <= 0:
            continue
        r = mpq(u, v)
        u, v = r.numerator, r.denominator
        if abs(float(r) / t - 1) > 1.0e-7:
            continue
        after = receipt(lines, u, v)
        if (
            min(a[1] for a in after["active"])
            <= 0
            <= max(a[1] for a in after["active"])
        ):
            assert after["cot32"] <= base["cot32"]
            return {
                "base": base,
                "best": after,
                "gain_square_32": int((u << 32) // v),
                "square": bool(u.is_square() and v.is_square()),
            }
    raise AssertionError("no exact certificate among proposed lines")
