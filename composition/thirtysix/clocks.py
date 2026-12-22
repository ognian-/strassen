"""Signed clock simplex. All comparisons and intersections use integers."""

from ..thirtyfour.fox import witness, split, extra, f
from .common import get, past
from fractions import Fraction as F
from math import gcd
from itertools import combinations
from concurrent.futures import ProcessPoolExecutor


def arrange(lines):
    # Include the boundaries even when the response order is constant.
    walls = {(1, 0, 0), (0, 1, 0), (0, 0, 1)}
    for (a, b, c), (d, e, h) in combinations(lines + [(0, 0, 0)], 2):
        for s in [-1, 1]:
            v = (a + s * d, b + s * e, c + s * h)
            if min(v) < 0 < max(v):
                g = gcd(*v) * (1 if v > (0, 0, 0) else -1)
                walls.add(tuple(w // g for w in v))
    vertices = set()
    for (a, b, c), (d, e, h) in combinations(sorted(walls), 2):
        x, y, z = b * h - c * e, c * d - a * h, a * e - b * d
        if min(x, y, z) < 0:
            if max(x, y, z) > 0:
                continue
            x, y, z = -x, -y, -z
        g = gcd(x, y, z)
        if g:
            vertices.add((x // g, y // g, z // g))
    best = edge = inside = None
    for x, y, z in vertices:
        v = sorted(abs(a * x + b * y + c * z) for a, b, c in lines)
        assert v[-1]
        q = (F(v[-5], v[-1]), x, y, z)
        if z == 0 and (edge is None or q < edge):
            edge = q
        if x * y * z and (inside is None or q < inside):
            inside = q
        if best is None or q < best:
            best = q

    def describe(q):
        if not q:
            return None
        r, x, y, z = q
        v = [abs(a * x + b * y + c * z) for a, b, c in lines]
        i = sorted(v)[-5]
        return [
            str(r),
            [x, y, z],
            [j for j, t in enumerate(v) if t == i],
            [j for j, t in enumerate(v) if t > i],
        ]

    return [len(walls), len(vertices), describe(edge), describe(best), describe(inside)]


def run(times, inputs):
    seeds = past(32, "net")["supports"]
    ws = [witness(), split(0, 1), split(1, 3)]

    def triple(rows, j):
        u, y, _, _, q = ws[j]
        a = [
            sum(u[i] * y[k] for i, k in {(a - 1, b - 1), (b - 1, a - 1)})
            for a, b in f.x.f.MONOMIALS
        ]
        dot = f.x.x.dot
        return [
            (dot(r, a), dot(r, q) - dot(r, a), dot(r, ws[(j + 1) % 3][-1]))
            for r in rows
        ]

    jobs = []
    records = get("fox")["clocks"]
    for i, s, g in records:
        rows = f.bank() + extra(sorted((a, b, h) for (a, b, _), h in zip(seeds[i], s)))
        jobs.extend(triple(rows, j) for j in range(3))
    with ProcessPoolExecutor(4) as pool:
        out = list(pool.map(arrange, jobs))
    assert [z[2][0] for z in out] == [e[0] for i, s, g in records for e in g]
    return [[i, s, out[3 * k : 3 * k + 3]] for k, (i, s, g) in enumerate(records)]
