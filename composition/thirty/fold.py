"""Dual packing certificates over mixed positions of the same table."""

from functools import cache
from itertools import combinations, product

from ..twentynine.fold import BITS, data, initial, ok
from .common import old


@cache
def good(m):
    return ok(tuple(sorted(set(m))))


U = (390, 391, 398, 399, 406, 407, 414, 422, 423, 430, 454, 462, 470, 486)
P = ((407, 438), (486, 455))


def check(b):
    def one(a, c):
        return good(a + c) and all(good(tuple(x | e for x in a + c)) for e in BITS)

    for i, p in enumerate(P):
        assert [x for x in U if one((x,), p)] == [p[0]]

    def two(x, y):
        return any(x in t and y in t for t in data()[1])

    assert [(x, y) for x, y in combinations(U, 2) if two(x, y)] == [(391, 422)]
    assert all(x & b for x in U)
    opts = initial(b, candidates=True)
    stats = []
    for flags in product(range(2), repeat=2):
        # If a third-position packet occupies a reserved slot, follow
        # its 8 transition, taking both the third- and fourth-position images.
        extras = [
            (tuple(v | 8 for v in g), (g[0] | 8,)) if f else (g, g)
            for f, g in zip(flags, P)
        ]
        (a, r), (c, s) = extras
        assert not good(a + c) or not one(r, s)
        for f, (a, r) in zip(flags, extras):
            if f:
                assert not any(good(a + (x,)) and one(r, (x,)) for x in U)

        def eligible(x):
            z = x | b
            return any(good((x, y)) and good((z, y)) for y in U) or any(
                good((x,) + a) and good((z,) + r) for a, r in extras
            )

        other = [x for x in range(512) if not eligible(x)]
        masks = [sum(1 << x for x in t) for t in opts]

        @cache
        def cover(left):
            if not left:
                return ()
            v = left & -left
            return min(
                ((j, *cover(left & ~t)) for j, t in enumerate(masks) if v & t), key=len
            )

        sol = cover(sum(1 << x for x in other))
        stats.append([flags, len(other), len(sol) + 15, sol])
    return stats


def run(times, inputs):
    result = []
    for row in old("fold"):
        b = row["bit"]
        if row["lower"] == row["width"]:
            continue
        tests = check(b)
        result.append(
            [
                b,
                row["lower"],
                max(row["lower"], min([row["omit"], *[t[2] for t in tests]])),
                row["width"],
                tests,
            ]
        )
    return result
