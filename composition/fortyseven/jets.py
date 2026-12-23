"""Recover attaining trees and transport the surviving tied choice."""

from collections import Counter
from functools import cache

from .common import past


def run(times, inputs):
    data = past(45, "jets")
    w = Counter(sum(past(34, "optics")["jets"], []))
    b, c = data["added"]

    def label(x):
        return sum(x & t == t for t in data["code"]) % 2

    @cache
    def solve(g, mask):
        if len(set(map(label, g))) == 1:
            return {(0, 0, 0): label(min(g))}
        C = sum(w[x] for x in g if x < 128)
        out = {}
        for i in range(9):
            if not mask >> i & 1:
                continue
            f = frozenset(x for x in g if x >> i & 1)
            if not f or f == g:
                continue
            for (p, u, v), a in solve(f, mask).items():
                for (q, h, k), t in solve(g - f, mask).items():
                    out.setdefault(
                        (C + p + q, u + h + (b in g), v + k + (c in g)), [i, a, t]
                    )
        z = {}
        for p, u, v in sorted(out):
            if not any(j <= u and k <= v for _, j, k in z):
                z[p, u, v] = out[p, u, v]
        return z

    out = []
    for j, bank in enumerate(data["planes"]):
        trees = solve(frozenset(w) | {b, c}, 127 | (j << 7))
        assert list(map(list, trees)) == bank

        def read(x, t):
            bits = []
            while type(t) == list:
                i, a, d = t
                bits.append(i)
                t = a if x >> i & 1 else d
            assert t == label(x)
            return bits

        marks = []
        for (p, h, k), t in trees.items():
            assert p == sum(w[x] * len(read(x, t)) for x in w)
            assert [h, k] == [len(read(x, t)) for x in (b, c)]
            marks.append([read(b, t), read(c, t)])

        def walk(steps):
            memo = None
            z = []
            for x, y in steps:
                v = [p + x * h + y * k for p, h, k in bank]
                cand = [i for i, t in enumerate(v) if t == min(v)]
                if memo not in cand:
                    memo = min(cand)
                z.append([x, y, cand, memo])
            return z

        corners = [(46, 92), (43, 86), (51, 86), (51, 102), (43, 102), (46, 92)]
        out.append(
            [
                list(trees.values()),
                marks,
                walk(corners),
                walk(corners[::-1]),
                walk([(t, 2 * t) for t in (45, 46, 47, 50, 51, 50, 47, 46, 45)]),
            ]
        )
    return out
