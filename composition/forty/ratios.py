"""Two disjoint non-axis matches force two rational slopes in a finite list."""

from itertools import combinations, product
from fractions import Fraction as F
from math import isqrt
from .wires import shapes


def roots(q):
    c, b, a = q
    if not a:
        if b:
            yield F(-c, b)
        return
    D = b * b - 4 * a * c
    if D >= 0 and isqrt(D) ** 2 == D:
        for t in {isqrt(D), -isqrt(D)}:
            yield F(t - b, 2 * a)


def run(times, inputs):
    # g=(u(r),v(s)), u,v from 1, t, 1+t.
    forms = [(1, 0), (0, 1), (1, 1)]
    pairs = {}
    for p, q in combinations(product(range(3), repeat=2), 2):
        i, j = p
        k, l0 = q
        if i == k or j == l0:
            continue
        pairs[p, q] = [
            forms[i][a] * forms[l0][b] - forms[k][a] * forms[j][b]
            for b in range(2)
            for a in range(2)
        ]
    exceptional = set()
    log = []
    for p, q in combinations(pairs, 2):
        if set(p) & set(q):
            continue
        a, b, c, d = pairs[p]
        e, f, g, h = pairs[q]
        poly = [a * g - e * c, a * h + b * g - e * d - f * c, b * h - f * d]
        assert any(poly), (p, q)
        for r in roots(poly):
            if r in [0, -1]:
                continue
            if not c + d * r:
                assert a + b * r
                continue
            s = -(a + b * r) / (c + d * r)
            assert e + f * r + s * (g + h * r) == 0
            if s in [0, -1]:
                continue
            exceptional.add((r, s))
        log.append([p, q, poly])
    tests = []
    for r, s in sorted(exceptional):
        key = [r.denominator, r.numerator, s.denominator, s.numerator]
        t = shapes(key)
        tests.append([key, t["counts"]])
    return dict(pairs=list(pairs.items()), intersections=log, tests=tests)
