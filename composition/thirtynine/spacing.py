"""Bound half-integer spacings, including the corner across the central slopes."""

from itertools import permutations, product
from functools import cache
from fractions import Fraction as F


def solution(n, h, mode):
    k = n // 2 + (mode == 2)
    B = (n - 1) * (n + 1 - h)

    def trial(r, strict=False):
        def step(v):
            a, b = v.numerator, v.denominator
            return a // b + 1 if strict else (a + b - 1) // b

        a = [step(h / (2 * r + 1)), step(h / r), 1][mode]
        g = [a]
        for j in range(1, k):
            a += step((a + h) / r)
            g.append(a)
            if sum(g) > 2 * B:
                break
        return g

    low, high = F(0), F(1024)
    if sum(trial(high)) > 2 * B:
        return
    for _ in range(34):
        r = (low + high) / 2
        if sum(trial(r)) > 2 * B:
            low = r
        else:
            high = r
    g = trial(high)
    a = g[0]
    ratio = max(
        [F(h - a, 2 * a), F(h, a), F(0)][mode],
        *(F(u + h, v - u) for u, v in zip(g, g[1:])),
    )
    cut = trial(ratio, True)
    assert sum(cut) > 2 * B
    return ratio, g, cut


def one(job):
    n, H = job
    h = F(H, 2)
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

    results = []
    for mode in range(3):
        q = solution(n, h, mode)
        if q is None:
            results.append(None)
            continue
        r, g, cut = q
        target = area(-(r + 1) / (100 * h), -r / (100 * h)) - base
        stats = None
        if mode < 2 and (abs(h - (16 if n == 29 else 23)) < 2):
            w = (
                [sum(g[: abs(i)]) - cap for i in range(-k, k + 1)]
                if not mode
                else [sum(g[:i]) - cap for i in [*range(k - 1, -1, -1), *range(k + 1)]]
            )
            j = max(range(k - 1), key=lambda j: F(g[j] + h, g[j + 1] - g[j]))
            stats = bound(w, (k + j, k + j + 2, k + j + 1, 1, -1))
        results.append([str(r), g, cut, str(target), stats])
    return [n, H, int(cap), results]


def run(times, inputs):
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(2) as pool:
        return list(
            pool.map(one, [(n, h) for n in (29, 41) for h in range(1, 2 * n + 3, 2)])
        )
