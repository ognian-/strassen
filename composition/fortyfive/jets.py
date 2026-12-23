"""Two independent indicator columns and homogeneous decision-tree costs."""

from collections import Counter
from functools import cache
from itertools import combinations

from .common import past


def curves(weights, b, c, label):
    @cache
    def solve(g, mask):
        if len({label(x) for x in g}) == 1:
            return ((0, 0, 0),)
        C = sum(weights[x] for x in g if x < 128)
        u, v = int(b in g), int(c in g)
        offers = set()
        for i in range(9):
            if not (mask >> i) & 1:
                continue
            f = frozenset(x for x in g if x >> i & 1)
            if not f or f == g:
                continue
            for z, h, k in solve(f, mask):
                for a, d, e in solve(g - f, mask):
                    offers.add((C + z + a, u + h + d, v + k + e))
        out = []
        for a, d, e in sorted(offers):
            if not any(j <= d and k <= e for _, j, k in out):
                out.append((a, d, e))
        return tuple(out)

    g = frozenset(weights) | {b, c}
    return [solve(g, 127 | m) for m in (0, 128, 256, 384)]


def run(times, inputs):
    w = Counter(sum(past(34, "optics")["jets"], []))
    for code, *_ in past(38, "jets"):

        def label(x):
            return sum(x & t == t for t in code) % 2

        add = {
            x ^ i: x
            for x in sorted(w)
            for i in [1, 2, 4, 8, 16, 32, 64]
            if x ^ i not in w and label(x) != label(x ^ i)
        }
        for j, (b, c) in enumerate(combinations(sorted(add), 2)):
            planes = curves(w, b | 128, c | 256, label)
            for x in (64, 16, 32, 128, 8, 4, 2, 1):
                for y in (64, 16, 32, 128, 8, 4, 2, 1):
                    t = [min(a + x * d + y * e for a, d, e in g) for g in planes]
                    delta = t[0] + t[3] - t[1] - t[2]
                    if delta < 0:
                        return dict(
                            code=code,
                            trial=j,
                            base=[add[b], add[c]],
                            added=[b | 128, c | 256],
                            planes=planes,
                            weights=[x, y],
                            values=t,
                            mixed=delta,
                        )
    raise AssertionError
