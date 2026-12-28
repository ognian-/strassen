"""Signed guard moments, two-primary changes, and priced chord origins."""

from itertools import accumulate, pairwise
from math import factorial, gcd

from .signpaths import difference, family, star


def energy(w):
    return [v for x in w for v in ((1, 4, 8, 1) if x == "A" else (1, 8, 4, 1))] + [
        16 * len(w) ** 2
    ]


def sequence(w, r):
    a = energy(w)
    n = len(a)
    return [
        a[(7 * j + 4 + r) % n] - a[(7 * j + 3 + r) % n] for j in range(n // gcd(n, 7))
    ]


def trace(v):
    a, b, c, d = {0: 1}, {}, {}, {0: 1}
    for u in v:
        for j, x in a.items():
            b[j] = b.get(j, 0) + x
        for j, x in c.items():
            d[j] = d.get(j, 0) + x
        a, b, c, d = (
            b,
            {j + u: x for j, x in a.items()},
            d,
            {j + u: x for j, x in c.items()},
        )
    for j, x in d.items():
        a[j] = a.get(j, 0) + x
    if len(v) == 7:
        a = {2 * i - sum(v): s for i, s in a.items()}
    return a


def sign(x):
    return int(x > 0) - int(x < 0)


def classify(a):
    d = {
        i: a.get(i, 0) - a.get(-i, 0)
        for i in set(a) | {-j for j in a}
        if a.get(i, 0) != a.get(-i, 0)
    }
    if not d:
        return [0, 0, 0, 0]
    k = max(d)
    f = [d.get(i, 0) for i in range(k, -k - 1, -1)]
    order = 0
    while not sum(f):
        f = list(accumulate(f))[:-1]
        order += 1
    mass = sum(j**order * c for j, c in d.items())
    assert order in (1, 3) and mass == factorial(order) * sum(f)
    turns = sign(f[0]) != sign(mass)
    for h in range(2):
        nz = [x for x in f if x]
        v = sum(x * y < 0 for x, y in pairwise(nz))
        if v == int(turns):
            return [order, sign(mass), sign(f[0]), h]
        f = list(accumulate(f))
    raise AssertionError("insufficient sign test")


def compare(x, a, y, b):
    # sign of x+sqrt(x^2+4a^2) minus the analogous expression for y,b
    # Substitute the second positive root in the first quadratic.
    if x == y:
        return sign(a - b)
    if x < y:
        return -compare(y, b, x, a)
    c = 2 * (b * b - a * a) - (x - y) * y
    return 1 if c < 0 else sign((x - y) ** 2 * (y * y + 4 * b * b) - c * c)


def local(a):
    i, j = max(0, -min(a)), max(0, max(a))
    b, c = 1 << i, 1 << j
    u = sum(v << (t + i) for t, v in a.items())
    v = sum(q << (j - t) for t, q in a.items())
    g, h = gcd(u, b), gcd(v, c)
    return [
        i,
        j,
        g.bit_length() - 1,
        h.bit_length() - 1,
        sign(u * c - v * b),
        compare(u, b, v, c),
        compare(u // g, b // g, v // h, c // h),
    ]


def price(w):
    # Sorted adjacent pairs give the longest shared prefix between different targets.
    words = []
    for j, s in enumerate((w, star(w))):
        e = energy(s)
        words.extend((e[i:] + e[:i], i, j) for i in range(len(e)))
    origin = joint = 0
    for (a, i, u), (b, k, v) in pairwise(sorted(words)):
        first = next(j for j, (x, y) in enumerate(zip(a, b, strict=True), 1) if x != y)
        if i != k:
            origin = max(origin, first)
        joint = max(joint, first)
    return origin, joint


def first():
    a = trace(sequence("ABBA", 0))
    k = max(max(a), -min(a))

    def test(p):
        return sum(
            v * (p ** (k + t) * 1024 ** (k - t) - p ** (k - t) * 1024 ** (k + t))
            for t, v in a.items()
        )

    assert test(1224) > 0 > test(1225)
    assert a[-k] == 2 and a.get(1 - k, 0) == 0 and a[k] == 1
    return {
        "third": sum(t**3 * v for t, v in a.items()),
        "bounds": [1224, 1225, 1024],
        "raw": sorted(a.items()),
    }


def run(times, inputs):
    result = []
    for n in (4, 6, 8, 10, 12):
        cycles = gcd(4 * n + 1, 7)
        entries = []
        for w in family(n):
            info = []
            for r in range(cycles):
                v = sequence(w, r)
                other = sequence(star(w), (-r - 9) % cycles)
                assert any(
                    other == v1[i:] + v1[:i]
                    for v1 in [[-x for x in v[::-1]]]
                    for i in range(len(v))
                )
                a = trace(v)
                info.append([sum(v), classify(a), local(a)])
            entries.append([w, difference(w), price(w), info])
        result.append([n, entries])
    return {"first": first(), "cases": result}
