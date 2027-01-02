"""Quadratic terms in the degree-21 alternating test."""

from functools import lru_cache
from itertools import combinations

from ._write import emit

D = (0, 1, 5, 7, 8, 10)
C = (2, 3, 4, 6, 7, 9)


def convolve(x, n):
    return [sum(x[max(0, i - n) : i + 1]) for i in range(8)]


@lru_cache(None)
def pair(z, w):
    if not z:
        return [1] + [0] * 7, [0] * 8
    a, b = [0] * 8, [0] * 8
    if len(set(z)) < len(z):
        return a, b
    for j, t in enumerate(w):
        gap = z[0] - t
        f, g = pair(z[1:], w[:j] + w[j + 1 :])
        if gap >= 0:
            s = (-1) ** j
            a = [x + s * y for x, y in zip(a, convolve(f, gap))]
            b = [x + s * y for x, y in zip(b, convolve(g, gap))]
        if gap + 11 >= 0:
            t = (-1) ** j * (32 - 3 * t)
            b = [x + t * y for x, y in zip(b, convolve(f, gap + 11))]
    return a, b


def entry(z, w, i=6, j=6):
    zz = tuple(x - (i == t) - (j == t) for t, x in enumerate(z))
    return pair(zz, w)[1][7 - (i != 6)]


def folded(z, w):
    u = [entry(z, w, i) for i in range(6)]
    m = [[entry(z, w, i, j) for j in range(6)] for i in range(6)]
    return [entry(z, w), sum(u), u[0], sum(map(sum, m)), sum(m[0]), m[0][0]]


def run():
    control = (1, 1, 5, 7, 10, 10)
    mixed = {
        s: [entry(control, w, i, j) for i, j in combinations(range(6), 2)]
        for s, w in (("C", C), ("D", D))
    }
    rows = []
    for z in [
        (i, *t)
        for i in range(11)
        for t in combinations(range(11), 5)
        if i + sum(t) == 34 and 0 in t and 1 in t
    ]:
        c = folded(z, C)
        k = folded(z, D)
        if any(c) or any(k):
            rows.append([z, c, k])
    offsets = [(0, 1, 5, 8, 9, 10), (0, 1, 6, 7, 9, 10)]
    cubic = [
        [
            [
                pair(tuple(x - (i == t) for t, x in enumerate(z)), w)[1][6]
                for i in range(7)
            ]
            for w in [C, D]
        ]
        for z in offsets
    ]
    return {"control": mixed, "rows": rows, "cubic": cubic}


if __name__ == "__main__":
    emit(run)
