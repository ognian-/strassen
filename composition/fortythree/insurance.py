"""Add one insurance instrument and apply an independently chosen separator."""

from ..forty.fox import covers, old
from ..forty.clocks import witness, split, f as clock
from ..thirtynine.common import get as control
from ..fortyone.common import get
from itertools import combinations
from fractions import Fraction as F
from math import lcm


def direction(X, Y):
    i, j, k, _, _, score, s, t = min(get("clocks"), key=lambda r: F(r[5]))
    ws = [witness(), split(0, 1), split(1, 3)]

    def vec(x, y):
        return [
            sum(x[u] * y[v] for u, v in {(a - 1, b - 1), (b - 1, a - 1)})
            for a, b in clock.x.f.MONOMIALS
        ]

    g = next(q for key, sign, q in control("clocks")["banks"] if key == i)
    _, _, _, a, b = next(t for r, d, t in g if (r, d) == (2 * j, 2 * j + 1))
    u, y, w, z, _ = ws[j]
    v, _, h, *_ = ws[k]
    x, q = X, Y
    L = [(1 - x) * a0 + x * F(sum(u), sum(v)) * a1 for a0, a1 in zip(u, v)]
    R = [(1 - q) * a0 + q * F(sum(w), sum(h)) * a1 for a0, a1 in zip(w, h)]
    out = [a * left - b * r for left, r in zip(vec(L, y), vec(R, z))]
    return out


def run(times, inputs, panel=None):
    from .common import get
    from math import gcd
    from collections import Counter

    panel = panel or get("fox", inputs)
    H, cuts, banks = covers()
    ratio = F(panel["price"])
    p, q = ratio.numerator, ratio.denominator
    vectors = [direction(F(x), F(y)) for x, y in [(0, 0), (1, 0), (0, 1)]]
    m = lcm(*(x.denominator for w in vectors for x in w))

    def form(z):
        a, b, c = [int(m * old.f.x.x.dot(z, w)) for w in vectors]
        return a, b - a, c - a

    added = [tuple(map(form, old.extra([t]))) for t in H]
    sheets = [tuple(map(form, old.f.bank() + old.extra(sorted(S)))) for S in banks]

    def at(f, v):
        return sum(x * y for x, y in zip(f, v))

    square = ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))
    stats = Counter()

    def clip(P, z):
        half = []
        for x, y in zip(P, P[1:] + P[:1]):
            a, b = at(z, x), at(z, y)
            if a >= 0:
                half.append(x)
            if a * b < 0:
                v = [abs(b) * j + abs(a) * k for j, k in zip(x, y)]
                d = gcd(*v)
                half.append(tuple(s // d for s in v))
        return tuple(half)

    def cover(P, rows, need):
        stats["cells"] += 1
        maxima = [max(abs(at(f, v)) for f in rows) for v in P]
        hit = 0
        planes = []
        for f in rows:
            values = [q * at(f, v) for v in P]
            if any(
                all(s * x >= p * y for x, y in zip(values, maxima)) for s in (-1, 1)
            ):
                hit += 1
                if hit >= need:
                    return None
            else:
                for s in (-1, 1):
                    if any(s * x > p * y for x, y in zip(values, maxima)):
                        for g in rows:
                            for t in (p, -p):
                                z = tuple(s * q * x - t * y for x, y in zip(f, g))
                                if any(at(z, v) < 0 for v in P):
                                    planes.append(z)
                                if planes:
                                    break
                            if planes:
                                break
                    if planes:
                        break
        for v in P:
            scores = sorted(abs(at(f, v)) for f in rows)
            if scores[-need] * q < p * scores[-1]:
                return [v, str(F(scores[-need], scores[-1]))]
        if not planes:
            v = tuple(map(sum, zip(*P)))
            scores = sorted(abs(at(f, v)) for f in rows)
            assert scores[-need] * q < p * scores[-1]
            return [v, str(F(scores[-need], scores[-1]))]
        z = planes[0]
        for plane in [z, tuple(-x for x in z)]:
            if bad := cover(clip(P, plane), rows, need):
                return bad

    log = []
    for purchase in panel["best"]:
        for i, S in enumerate(banks):
            for t in combinations(purchase, 4):
                rows = sheets[i] + sum((added[j] for j in t if H[j] not in S), ())
                stats["banks"] += 1
                if bad := cover(square, rows, 5):
                    break
            if bad:
                break
        log.append([purchase, i, t, bad, dict(stats)])
        if not bad:
            break
    return log
