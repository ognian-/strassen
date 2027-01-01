"""Two shared lies. Deadline certificates on actual raw cells and their projections."""

from functools import cache
from itertools import product

from ..fortyseven.common import past
from ._write import emit
from .choicesends import game


def need(c, d):
    return 6 + 2 * max(0, 3 - min(c, d)) + 2 * int(c == d == 0)


def obstruction():
    data = past(54, "hubreads")["masks"]
    W = [(w >> 4, x) for w, x, m in data if w & 15 == 9 and w >> 10 == 0 and w >> 8 & 3]
    assert len(W) == 16
    yes = sum(x << i for i, (w, x) in enumerate(W))
    masks = [sum((w >> j & 1) << i for i, (w, x) in enumerate(W)) for j in range(6)]

    @cache
    def tree(V, U, T, H, d):
        if not V or not (U & ~yes):
            return True
        if d == 0:
            return False
        for g in masks:
            if (
                U & g
                and U & ~g
                and all(
                    tree(V & z, (U & z) | T, (T & z) | H, H & z, d - 1) for z in [g, ~g]
                )
            ):
                return True
        return False

    f = (1 << len(W)) - 1
    results = [tree(yes, f, f, f, h) for h in (7, 8)]
    print(results, tree.cache_info(), flush=True)
    return [W, results, tree.cache_info().currsize]


def panel(c, d):
    yes = []
    for a, b in product(range(c + 1), range(d + 1)):
        Z = [
            (
                v,
                int(v & 3 > 0 and v & 12 > 0),
                (c - a if v & 3 else a) + (d - b if v & 12 else b),
            )
            for v in range(1, 16)
            if v.bit_count() <= 2
        ]
        u = min(x[2] for x in Z)
        for l in range(3 - u):
            words = [
                (v + 16 * p, int(p and not y), 2 - k - l)
                for v, y, k in Z
                if k + l <= 2
                for p in (0, 1)
            ]
            H = need(c, d)
            primary = 3 - u + l
            caps = [H + 3 * (2 - i) - primary for i in range(3)]
            t, n = game(words, caps, 5)
            assert t is not None, (c, d, a, b, l, caps)
            first = False
            yes.append([a, b, u, l, caps, n, first])
    return yes


def single(c):
    checks = []
    for a in range(c + 1):
        for l in range(3):
            words = [
                (v + 4 * p, int(p and not v), 2 - k - l)
                for p in (0, 1)
                for v in range(4)
                for k in [c - a if v else a]
                if k + l <= 2
            ]
            if not words:
                continue
            u = min(a, c - a)
            H = need(c, 5)
            limits = [H + 2 * (i < 2) - (3 - u + l) for i in range(3)]
            t, n = game(words, limits, 3)
            if t is None:
                raise AssertionError((c, a, l, limits))
            checks.append([a, l, limits, n, t])
    return checks


def run():
    out = {"hard": obstruction(), "opposite": [single(c) for c in range(6)]}
    out["mate"] = [
        [c, d, need(c, d), panel(c, d)] for c in range(6) for d in range(c, 6)
    ]
    return out


if __name__ == "__main__":
    emit(run)
