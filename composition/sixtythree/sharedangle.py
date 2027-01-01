"""Two angular draws with a shared mixture and one relative zero."""

from functools import cmp_to_key
from math import acos, degrees, sqrt

from composition.sixtytwo.angular import (
    angles,
    clip,
    cmp,
    masses,
    negative,
    product,
    sign,
)

from ._write import emit


def overlap(graph):
    poly = [(0, 0), (0, 1), (1, 1)]
    clipped = set()
    for i in [10, 0]:
        seen = [0] * 1024
        for m in range(1, 1024):
            bit = m & -m
            seen[m] = seen[m - bit] | graph[i + bit.bit_length() - 1]
            a, c = masses(m)
            b, d = masses(seen[m])
            h = (-a, b, d - c)
            if h in clipped:
                continue
            clipped.add(h)
            if any(-a * x + b * y + d - c < 0 for x, y in poly):
                poly = clip(poly, *h)
                if not poly or all(x == y for x, y in poly):
                    return []
    return sorted(set(poly))


def run():
    data = {}
    for i, p in [(0, 13), (10, 37)]:
        for w, g in angles(p, p):
            k = tuple(x * (13 * 37 // p) for x in w)
            data.setdefault(k, [0] * 20)[i : i + 10] = g
    labels = sorted(data, key=cmp_to_key(lambda u, v: sign(*product(u, v)[2:])))
    n = len(labels)
    best = None
    winners = []
    for i, l in enumerate(labels):
        graph = [0] * 20
        for j in range(i, i + n):
            r = labels[j % n]
            width = product(r if j < n else negative(r), l)[:2]
            if best and cmp(width, best) < 0:
                break
            graph = [x | y for x, y in zip(graph, data[r])]
            vertices = overlap(graph)
            if not vertices:
                continue
            if best is None or cmp(width, best) > 0:
                winners = []
                best = width
            winners.append(
                {
                    "ends": [l, r],
                    "wrap": j >= n,
                    "weights": [list(map(str, v)) for v in vertices],
                }
            )
            break
    return {
        "count": n,
        "cos": best,
        "threshold_deg": round(
            degrees(acos((best[0] + best[1] * sqrt(3)) / (16 * 13 * 37) ** 2)) / 4, 9
        ),
        "windows": winners,
    }


if __name__ == "__main__":
    emit(run)
