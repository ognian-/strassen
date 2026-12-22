"""Noise envelopes from convexity. Interval transport along closed mass walks."""

from itertools import permutations, product
from functools import cache
from fractions import Fraction as F


def one(job):
    n, h = job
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
            d = 100 * h * ((i - z) * (w[j] - w[z]) - (j - z) * (w[i] - w[z]))
            return F(s * (w[j] - w[z]) - h * t * (j - z), d), F(
                h * t * (i - z) - s * (w[i] - w[z]), d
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
                assert min(A, B) > -F(1, 2), (h, len(w), i, j, z, a, b, w)
                if area(A, B).b < high.a:
                    continue
                hits += 1
                if (a, b) == tuple(sorted([x, y])):
                    continue
                exact = area(a, b)
                assert exact.b < high.a or exact.a > high.b
                if exact.a > high.b:
                    x, y = a, b
                    high = area(x, y)
        return [n, hits, str(amp), str(high - base), str(x), str(y)]

    k = n // 2
    cap = (n - 1) ** 2 + (2 - h) * (n - 1)

    if k * (k + 1) // 2 > 2 * cap:
        return [n, h, cap]

    def slopes(r, strict=False):
        a = 1
        g = [a]
        for j in range(1, k):
            x = (a + h) / r
            a += 1 + int(x) if strict else -(-x.numerator // x.denominator)
            g.append(a)
            if sum(g) > 2 * cap:
                break
        return g

    lo, hi = F(0), F(1024)
    for _ in range(42):
        r = (lo + hi) / 2
        if sum(slopes(r)) <= 2 * cap:
            hi = r
        else:
            lo = r
    g = slopes(hi)
    r, j = max((F(a + h, b - a), i) for i, (a, b) in enumerate(zip(g, g[1:])))
    cut = slopes(r, True)
    assert sum(cut) > 2 * cap
    w = [sum(g[:i]) - cap for i in [*range(k - 1, -1, -1), *range(k + 1)]]
    assert (
        len(w) == n
        and max(map(abs, w)) <= cap
        and all(a + c > 2 * b for a, b, c in zip(w, w[1:], w[2:]))
    )
    target = area(-(r + 1) / (100 * h), -r / (100 * h)) - base
    v = bound(w, (k + j, k + j + 2, k + j + 1, 1, -1))
    assert F(v[2]) < F(1, 2)
    balanced = [sum(g[: abs(i)]) - cap for i in range(-k, k + 1)]
    other = bound(balanced, (k + j, k + j + 2, k + j + 1, 1, -1))
    return [n, h, cap, g, str(r), cut, w, v, balanced, other, str(target)]


def run(times, inputs):
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(4) as pool:
        return list(pool.map(one, [(n, h) for n in (29, 41) for h in range(1, n + 2)]))
