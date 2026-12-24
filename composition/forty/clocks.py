"""Move both positive products at fixed gains over a square of directions."""

from fractions import Fraction as F
from itertools import combinations
from ..thirtyeight.clocks import dot, f, extra, split, witness
from ..thirtynine.common import get, past


from math import gcd


def square(A, B, C):
    def norm(a, b, c):
        d = gcd(a, b, c)
        if (a, b, c) < (0, 0, 0):
            d = -d
        return (a // d, b // d, c // d) if d else (0, 0, 0)

    forms = [(a, b - a, c - a) for a, b, c in zip(A, B, C, strict=True)]
    lines = {(0, 1, 0), (-1, 1, 0), (0, 0, 1), (-1, 0, 1)}
    for (a, b, c), (x, y, z) in combinations(list(set(forms)) + [(0, 0, 0)], 2):
        for s in (-1, 1):
            t = norm(a + s * x, b + s * y, c + s * z)
            lo, u, v = t
            if (u or v) and min(lo, lo + u, lo + v, lo + u + v) <= 0 <= max(
                lo, lo + u, lo + v, lo + u + v
            ):
                lines.add(t)

    return forms, sorted(lines)


def instances(*, arrange=square):
    seeds = past(32, "net")["supports"]
    ws = [witness(), split(0, 1), split(1, 3)]

    def vec(x, y):
        return [
            sum(x[i] * y[j] for i, j in {(a - 1, b - 1), (b - 1, a - 1)})
            for a, b in f.x.f.MONOMIALS
        ]

    assert all(min(u + y + w + z) > 0 for u, y, w, z, _ in ws)
    out = []
    for i, s, g in get("clocks")["banks"]:
        bank = f.bank() + extra(sorted((a, b, h) for (a, b, _), h in zip(seeds[i], s)))

        def read(x, y):
            return [dot(row, vec(x, y)) for row in bank]

        for j, (u, y, w, z, _) in enumerate(ws):
            old = next(t for a, b, t in g if (a, b) == (2 * j, 2 * j + 1))
            _, hit, _, a, b = old
            assert hit
            L = read(u, y)
            R = read(w, z)
            for k, (v, *_) in enumerate(ws):
                if j == k:
                    continue
                T = read(v, y)
                A = [sum(v) * (a * x - b * r) for x, r in zip(L, R)]
                B = [sum(u) * a * t - sum(v) * b * r for t, r in zip(T, R)]

                h = ws[k][2]
                D = read(h, z)
                C = [sum(v) * (sum(h) * a * x - sum(w) * b * y) for x, y in zip(L, D)]
                row = arrange([t * sum(h) for t in A], [t * sum(h) for t in B], C)
                out.append([i, j, k, row])
    return out


def run(times, inputs):
    out = instances()
    from tempfile import TemporaryDirectory
    from subprocess import check_output
    from pathlib import Path

    def solve(job):
        i, j, k, (forms, lines) = job
        raw = " ".join(
            map(
                str,
                [len(forms), len(lines), *(x for row in forms + lines for x in row)],
            )
        )
        n, p, q, u, v, d = map(int, check_output([exe], input=raw, text=True).split())
        values = sorted(abs(a * d + b * u + c * v) for a, b, c in forms)
        assert values[-5] == p and values[-1] == q
        return [i, j, k, len(lines), n, str(F(p, q)), str(F(u, d)), str(F(v, d))]

    from concurrent.futures import ThreadPoolExecutor

    with TemporaryDirectory() as tmp, ThreadPoolExecutor(4) as pool:
        exe = Path(tmp) / "square"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("square.cpp"),
                "-lgmpxx",
                "-lgmp",
                "-o",
                exe,
            ]
        )
        out = list(pool.map(solve, out))
    return out
