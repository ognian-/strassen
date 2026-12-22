"""Noise envelopes from convexity. Interval transport along closed mass walks."""

from .common import get
from itertools import permutations, product
from functools import cache
from fractions import Fraction as F


def run(times, inputs, perturb=False):
    from mpmath import iv as I

    I.dps = 26
    sqrt = I.sqrt

    def number(x):
        return I.mpf(x.numerator) / x.denominator

    def primitive(x, y):
        def asinh(t):
            return I.log(t + sqrt(1 + t * t))

        return (
            x * asinh(y / sqrt(1 + x * x))
            + y * asinh(x / sqrt(1 + y * y))
            - I.atan2(x * y, sqrt(1 + x * x + y * y))
        )

    @cache
    def area(x, y):
        a, b = number(x) + 0.5, number(y) + 0.5
        u, v, w, t = map(sqrt, [a, b, a + 1, b + 1])
        return primitive(w, t) - primitive(u, t) - primitive(w, v) + primitive(u, v)

    base = area(0, 0)

    def bound(w, hint):
        i, j, z, s, t, *_ = hint

        def shifts(i, j, z, s, t):
            d = 200 * ((i - z) * (w[j] - w[z]) - (j - z) * (w[i] - w[z]))
            return F(s * (w[j] - w[z]) - 2 * t * (j - z), d), F(
                2 * t * (i - z) - s * (w[i] - w[z]), d
            )

        x, y = shifts(i, j, z, s, t)
        high = area(x, y)
        n = hits = 0
        amp = F(0)
        for i, j, z in permutations(range(len(w)), 3):
            if i >= j:
                continue
            for s, t in product([1, -1], repeat=2):
                a, b = sorted(shifts(i, j, z, s, t))
                amp = max(amp, abs(a), abs(b))
                n += 1
                A, B = (F(v * 1000 // 1, 1000) for v in [a, b])
                if area(A, B) < high:
                    continue
                hits += 1
                assert (a, b) == tuple(sorted([x, y])) or area(a, b) < high
        return [n, hits, str(amp), str(high - base), str(x), str(y)]

    designs = []
    for n, _, _, (score, arg, w) in get("pascal")["area"]:
        assert max(map(abs, w)) <= (n - 1) ** 2 and all(
            a + c > 2 * b for a, b, c in zip(w, w[1:], w[2:])
        )
        designs.append([n, bound(w, arg)])
    if perturb:
        incumbents = dict(designs)

        for n, _, _, (score, arg, w) in get("pascal")["area"]:
            k = n // 2
            seq = [1]
            cuts = []
            target = incumbents[n]
            optimal = sorted([F(t) for t in target[-2:]])
            upper = area(*optimal)

            def corner(a, b):
                return [F(-b - 2, 200 * (b - a)), F(-a - 2, 200 * (b - a))]

            for i in range(1, k):
                a = seq[-1]
                b = a + 1
                while True:
                    z = corner(a, b)
                    if z != optimal and z[0] > -F(1, 2) and area(*z) < upper:
                        break
                    b += 1
                if b > a + 1:
                    z = corner(a, b - 1)
                    assert z == optimal or area(*z) > upper
                    cuts.append(
                        [
                            a,
                            b - 1,
                            list(map(str, z)),
                            str(area(*z) - base),
                            z == optimal,
                        ]
                    )
                seq.append(b)
            designs.append([n, seq, sum(seq), 2 * (n - 1) ** 2, cuts])
    identity = [[I.mpf(int(i == j)) for j in range(3)] for i in range(3)]

    def mul(a, b):
        return [[sum(x * y for x, y in zip(r, c)) for c in zip(*b)] for r in a]

    @cache
    def step(m, i):
        def mass(v):
            return I.mpf(v) / 2 + (I.mpf([-1, 1]) / 10**6 if perturb else 0)

        x = [sqrt(mass(v)) for v in m]
        h = sqrt(sum(mass(v) for j, v in enumerate(m) if j != i))
        a, b = x[i], sqrt(mass(m[i] + 2))
        N = 512
        d = (b - a) / N
        theta = (
            sum(
                (1 if j in [0, N] else 2 + 2 * (j % 2))
                * h
                / (1 + sqrt(1 + h * h + (a + j * d) ** 2))
                for j in range(N + 1)
            )
            * d
            / 3
        )
        theta += I.mpf([-1, 1]) * 1152 / (180 * N**4)
        K = [
            [(x[r] * (s == i) - x[s] * (r == i)) / h for s in range(3)]
            for r in range(3)
        ]
        P = mul(K, K)
        return [
            [
                identity[r][s] + I.sin(theta) * K[r][s] + (1 - I.cos(theta)) * P[r][s]
                for s in range(3)
            ]
            for r in range(3)
        ]

    def loop(w):
        R = identity
        m = [1, 3, 5]
        for j in w:
            i = abs(j) - 1
            if j < 0:
                m[i] -= 2
            Q = step(tuple(m), i)
            R = mul(Q if j > 0 else list(zip(*Q)), R)
            if j > 0:
                m[i] += 2
        assert m == [1, 3, 5]
        return R

    def gap(A, B):
        v = [abs(x - y) for a, b in zip(A, B) for x, y in zip(a, b)]
        return str(I.mpf([max(t.a for t in v), max(t.b for t in v)]))

    rows = []
    for a, b, c in permutations([1, 2, 3]):
        R = loop([a, b, c, -a, -b, -c])
        Q = loop([c, b, a, -c, -b, -a])
        A = loop([a, b, -a, -b])
        B = loop([b, c, -b, -c])
        rows.append(
            [
                [a, b, c],
                gap(mul(R, Q), identity),
                gap(R, identity),
                gap(mul(A, B), mul(B, A)),
            ]
        )
    if perturb:
        return dict(
            designs=designs,
            hexagons=rows,
            square=gap(loop([1, 2, -1, -2]), identity),
            braid=gap(loop([1, 2, 3, -1, -2, -3]), identity),
        )
    return dict(designs=designs, hexagons=rows)
