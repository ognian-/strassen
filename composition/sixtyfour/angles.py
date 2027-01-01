"""Exact circular bottleneck matching with a common reference across shells."""

from functools import cmp_to_key
from itertools import combinations
from math import acos, degrees, isqrt, sqrt

from ..sixtytwo.angular import canonical, negative, product, rotate, sign
from ._write import emit


def shell(p):
    def rep(m):
        return next(
            (4 * a, 4 * b)
            for a in range(1, isqrt(p) + 1)
            for b in range(1, isqrt(p // m) + 1)
            if a * a + m * b * b == p
        )

    a, c = rep(1)
    b, d = rep(3)
    v = []
    for s in (-1, 1):
        v.extend([(a, 0, s * c, 0), (-s * c, 0, a, 0)])
    for s in (-1, 1):
        q = b, 0, 0, s * d
        for _ in range(3):
            v.append(q)
            q = rotate(q)
    assert {product(x, x) for x in v} == {(16 * p, 0, 0, 0)}
    return list(map(canonical, v))


def cmp(a, b):
    return sign(*product(a, b)[2:])


def intervals(p):
    pts = shell(p)

    def clones(w):
        return sorted(
            [
                z
                for i, z in enumerate(pts)
                for _ in range(3 * w if i < 4 else 2 * (8 - w))
            ],
            key=cmp_to_key(cmp),
        )

    x, y = clones(2), clones(5)
    n = len(x)
    assert n == len(y) == 96

    def raw(i, j):
        t = y[j % n]
        u = x[i]
        return j // n - int(cmp(t, u) < 0), canonical(product(t, u))

    def compare(a, b):
        return a[0] - b[0] or cmp(a[1], b[1])

    out = []
    for k in range(n):
        dif = sorted({raw(i, i + k) for i in range(n)}, key=cmp_to_key(compare))
        l, h = dif[0], dif[-1]
        if compare(h, (l[0] + 1, l[1])) < 0:
            out.append((l[1], h[1], h[0] - l[0], k))
    return out


def price(inputs):
    rays = sorted(
        {v for spans in inputs.values() for l, h, _, _ in spans for v in (l, h)},
        key=cmp_to_key(cmp),
    )
    norm = {
        v: 16 * p for p, spans in inputs.items() for l, h, _, _ in spans for v in (l, h)
    }
    index = {v: i for i, v in enumerate(rays)}
    N = len(rays)
    best = None
    for i, x in enumerate(rays):
        picks = []
        for spans in inputs.values():
            picks.append(
                min((index[h] + N * (t + (index[l] < i)), k) for l, h, t, k in spans)
            )
        j = max(picks)[0]
        if j >= i + N:
            continue
        y = rays[j % N]
        a, b = product(negative(y) if j >= N else y, x)[:2]
        d = norm[x] * norm[y]
        if (
            best is None
            or sign(a * best[2] - best[0] * d, b * best[2] - best[1] * d) > 0
        ):
            best = a, b, d, x, y, int(j >= N), [k for _, k in picks]
    a, b, d, x, y, wrap, s = best
    good = sign(a, b) > 0 and sign(2 * (a * a + 3 * b * b) - d * d, 4 * a * b) >= 0
    return {
        "cos_width": [a, b, d],
        "feasible": good,
        "shifts": s,
        "first": x,
        "last": y,
        "wrap": wrap,
        "display_degrees": round(degrees(acos((a + b * sqrt(3)) / d)) / 4, 8),
    }


def run():
    data = {p: intervals(p) for p in (13, 37, 73, 241, 613)}
    out = {}
    for group in ((13, 37), (73, 241, 613)):
        for n in range(1, len(group) + 1):
            for t in combinations(group, n):
                out[",".join(map(str, t))] = price({p: data[p] for p in t})
    return out


if __name__ == "__main__":
    emit(run)
