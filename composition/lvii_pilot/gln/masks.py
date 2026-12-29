"""Minimum modulus and bandwidth for masked mirror observations."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import gcd, isqrt, lcm

from ..niven import mirror
from .turns import addresses, mask, stats, word


def valuation(n):
    assert n > 0
    return (n & -n).bit_length() - 1


def capacity(m, h):
    """log2 of the fiber visible to characters of order dividing 2^h."""
    assert m % 24 == 0 and h >= 1
    a = valuation(m)
    d = min(a - 2, h) - 1
    n = m >> a
    while n % 3 == 0:
        n //= 3
    for p in range(5, n + 1, 2):
        if n % p:
            continue
        d += min(h, valuation(p - 1))
        while n % p == 0:
            n //= p
        if n == 1:
            break
    return d


def direct(m, h):
    seen = Counter()
    for x in range(1, m // 2):
        if gcd(m, x) == 1:
            seen[mirror(m, pow(x, 1 << h, m))] += 1
    (n,) = set(seen.values())
    assert n >= 4 and n & (n - 1) == 0
    return valuation(n) - 2


def least(d, h):
    m = 24
    while capacity(m, h) < d:
        m += 24
    return m


def bits(x, d):
    return tuple((x >> k) & 1 for k in range(d))


def phase(m, a):
    # Normalize the representative to 1 mod 4.
    a = a if a % 4 == 1 else -a
    if m in (96, 192):
        t = next(j for j in range(m // 12) if (a - pow(5, j, m // 3)) % (m // 3) == 0)
        return bits(t // 2, 2 if m == 96 else 3)
    if m in (120, 240):
        t = next(j for j in range(4) if (a - pow(2, j, 5)) % 5 == 0)
        e = () if m == 120 else (int(a % 16 in (9, 13)),)
        return bits(t, 2) + e
    assert m in (840, 9240)
    return tuple(
        int(pow(a, (p - 1) // 2, p) != 1) for p in ((5, 7) if m == 840 else (5, 7, 11))
    )


def finite(m, h):
    rows = addresses()
    seen = Counter()
    quotient = {}
    hist = [Counter(), Counter()]
    d = capacity(m, h)
    assert d == direct(m, h)
    powers = {mirror(m, pow(x, 1 << h, m)) for x in range(1, m) if gcd(x, m) == 1}
    for a in range(1, m // 2):
        if gcd(a, m) != 1:
            continue
        w = phase(m, a)
        b = rows[mirror(24, a)]
        assert len(w) == d and w == phase(m, -a)
        key = min(mirror(m, a * u) for u in powers)
        assert quotient.setdefault(key, (w, b)) == (w, b)
        seen[b, w] += 1
        if d == 2:
            w = (*w, w[0] ^ w[1])
        for j in (0, 1):
            hist[j][word(mask(b, w, j))] += 1
    assert len(seen) == 4 * 2**d and len(set(seen.values())) == 1
    fits = [stats(x) for x in hist]
    assert all(r["fits"] for r in fits)
    if d == 2:
        assert hist[0] == hist[1]
    assert fits[0]["cumulant"] == "-1/64"
    if d == 3:
        assert fits[1]["cumulant"] == "1/64"
    return {
        "m": m,
        "order_bound": 2**h,
        "available": d,
        "classes": len(quotient),
        "multiplicity": max(seen.values()),
        "views": fits,
    }


def correlation(a, b):
    g = gcd(a, b)
    u, v = a // g, b // g
    if not u * v % 2:
        return F()
    return F((-1) ** ((u * v - 1) // 2), u * v)


def signs(freq):
    L = 2 * lcm(*freq)
    return [
        tuple(int((k * (2 * j + 1) + L) // (2 * L) % 2) for k in freq) for j in range(L)
    ]


def paths():
    # The jth bit changes at the listed internal cuts of eight equal bins.
    # 000 -> 010 -> 110 -> 100 -> 101 -> 001 -> 011 -> 111
    cuts = [[2, 5, 7], [1, 3, 6], [4]]
    path = [word(sum(k <= j for k in c) % 2 for c in cuts) for j in range(8)]
    assert len(set(path)) == 8
    for a, b in combinations(range(1, 21), 2):
        w = signs((a, b))
        assert F(sum((-1) ** (x + y) for x, y in w), len(w)) == correlation(a, b)
    for f in combinations(range(1, 10), 3):
        c = Counter(signs(f))
        assert (len(c) == 8 and len(set(c.values())) == 1) == (
            len(set(map(valuation, f))) == 3
        )
    return {
        "cuts": cuts,
        "cubic": path,
        "monochromatic": list(map(word, signs((1, 2, 4)))),
        "control": {"frequencies": [1, 3], "correlation": str(correlation(1, 3))},
    }


def angles(limit):
    lookup = addresses()
    sieve = bytearray(limit + 1)
    for p in range(2, isqrt(limit) + 1):
        if not sieve[p]:
            sieve[p * p :: p] = b"\1" * ((limit - p * p) // p + 1)
    hits = Counter()
    hist = [Counter(), Counter()]
    neg = 0
    seen = set()
    for a in range(2, isqrt(limit) + 1):
        for b in range(1, min(a - 1, isqrt(limit - a * a)) + 1):
            p = a * a + b * b
            if sieve[p]:
                continue
            assert p not in seen
            seen.add(p)
            x, y = a, b
            for _ in range(3):
                x, y = x * x - y * y, 2 * x * y
            c = x * x - y * y
            e = c * c - 4 * x * x * y * y
            z = x * (x * x - 3 * y * y)
            assert x * c * e * z
            neg += 1 if x * z > 0 else -1
            r = mirror(24, p)
            w = tuple(int(j < 0) for j in (x, c, e))
            hits[r, word(w)] += 1
            for t in (0, 1):
                hist[t][word(mask(lookup[r], w, t))] += 1
    assert seen == {p for p in range(5, limit + 1, 4) if not sieve[p]}
    return {
        "limit": limit,
        "split": len(seen),
        "addresses": {k: [hits[k, f"{i:03b}"] for i in range(8)] for k in lookup},
        "law": hist,
        "sign_correlation_numerator": neg,
    }


def run():
    opt = {d: [least(d, h) for h in range(1, 5)] for d in (2, 3)}
    assert opt == {2: [840, 120, 96, 96], 3: [9240, 240, 240, 192]}
    return {
        "least": opt,
        "examples": [
            finite(m, h)
            for h in range(1, 5)
            for m in sorted({v[h - 1] for v in opt.values()})
        ],
        "bands": paths(),
        "sample": angles(10**6),
    }
