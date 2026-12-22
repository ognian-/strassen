"""Unique signed lift followed by the symmetric rank obstruction."""

from ..thirtysix.clocks import witness, split, f, extra
from ..thirtyone.pencil import basis
from .common import get, past
from fractions import Fraction
from itertools import combinations
from math import gcd
from concurrent.futures import ProcessPoolExecutor


def rank(q):
    M = [[0] * 6 for i in range(6)]
    for (i, j), v in zip(f.x.f.MONOMIALS, q):
        M[i - 1][j - 1] = M[j - 1][i - 1] = v * (1 + (i == j))
    piv = {}
    for row in M:
        while any(row):
            a = next(j for j, v in enumerate(row) if v)
            if a not in piv:
                piv[a] = row
                break
            u = piv[a]
            row = [v * u[a] - w * row[a] for v, w in zip(row, u)]
            if any(row):
                d = gcd(*row)
                row = [v // d for v in row]
    return len(piv)


def one(job):
    bank, j, ref = job
    ws = [witness(), split(0, 1), split(1, 3)]
    u, y, w, z, q = ws[j]
    A = [
        sum(u[i] * y[k] for i, k in {(a - 1, b - 1), (b - 1, a - 1)})
        for a, b in f.x.f.MONOMIALS
    ]
    cols = list(zip(A, [b - a for a, b in zip(A, q)], ws[(j + 1) % 3][-1]))

    def lift(x, y, z):
        return [x * a + y * b + z * c for a, b, c in cols]

    lines = [tuple(f.x.x.dot(row, c) for c in zip(*cols)) for row in bank]
    walls = {(1, 0, 0), (0, 1, 0), (0, 0, 1)}
    for r, s in combinations(lines + [(0, 0, 0)], 2):
        for sign in (-1, 1):
            v = tuple(a + sign * b for a, b in zip(r, s))
            if min(v) < 0 < max(v):
                g = gcd(*v) * (1 if v > (0, 0, 0) else -1)
                walls.add(tuple(w // g for w in v))
    assert len(walls) == ref[0]
    ratio = Fraction(ref[3][0])
    minima = {}
    visited = set()
    for (a, b, c), (d, e, h) in combinations(sorted(walls), 2):
        x, y, z = b * h - c * e, c * d - a * h, a * e - b * d
        if min(x, y, z) < 0:
            if max(x, y, z) > 0:
                continue
            x, y, z = -x, -y, -z
        g = gcd(x, y, z)
        if not g:
            continue
        point = x, y, z = x // g, y // g, z // g
        if point in visited:
            continue
        visited.add(point)
        values = sorted(abs(i * x + j * y + k * z) for i, j, k in lines)
        gap = values[-5] * ratio.denominator - values[-1] * ratio.numerator
        assert gap >= 0
        if gap == 0:
            minima[point] = rank(lift(*point))
    assert len(visited) == ref[1] and list(min(minima)) == ref[3][1]
    flat = next(
        (
            [v, w]
            for v, w in combinations(sorted(minima), 2)
            if all(
                sum(a * b for a, b in zip(r, v)) * sum(a * b for a, b in zip(r, w)) >= 0
                for r in walls
            )
        ),
        None,
    )
    return [sorted(minima.items()), flat, rank(lift(*ref[2][1]))]


def run(times, inputs):
    seeds = past(32, "net")["supports"]
    jobs = []
    for i, s, g in get("clocks"):
        bank = f.bank() + extra(sorted((a, b, h) for (a, b, _), h in zip(seeds[i], s)))
        assert not basis(bank, 1000003)
        jobs.extend((bank, j, r) for j, r in enumerate(g))
    with ProcessPoolExecutor(4) as pool:
        return list(pool.map(one, jobs))
