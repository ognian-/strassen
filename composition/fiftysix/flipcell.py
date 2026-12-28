"""One unannounced flip versus the two-flag price on each physical schedule."""

from functools import cache
from itertools import combinations, permutations

from ..fiftyfive import twodrops as lv


@cache
def down(u):
    return sum(1 << j for j in range(1, u + 1) if u & j == j)


def family(words, b):
    # Literal ball unions, used separately to check every witness.
    balls = [0] * (1 << b)
    for i, x in enumerate(words):
        for j in range(b + 1):
            balls[x ^ ((1 << j) >> 1)] |= 1 << i
    out = 0
    for u in set(balls):
        out |= down(u)
    return out


def reps(n, b):
    # Minimal row-major bit matrix under row/column permutations after fixing a zero row.
    def extend(rows, same):
        if len(rows) == n:
            yield rows
            return
        for x in range(rows[-1], 1 << b):
            if (x >> 1) & ~x & same:
                continue
            yield from extend(rows + (x,), same & ~(x ^ (x >> 1)))

    yield from extend((0,), (1 << (b - 1)) - 1)


def catalog(n):
    raw = {}
    for b in range(2, 7):
        reps0 = {}
        if b == 6:
            perfect = lv.code(
                tuple(
                    sum(((j & q).bit_count() % 2) << j for j in range(n))
                    for q in (1, 2, 4, 3, 5, 6)
                ),
                n,
            )
            reps0[family(perfect, b)] = perfect
        else:
            for v in reps(n, b):
                w = family(v, b)
                if w not in reps0 or len(set(v)) == n:
                    reps0[w] = v
        for d in (0, 1):
            cuts = {}
            for w in sorted(reps0, key=lambda t: (t.bit_count(), t)):
                y = reps0[w]
                if d and len(set(y)) != n:
                    continue
                if any(c & w == c for c in cuts):
                    continue
                for a in set(permutations(y)):
                    cuts.setdefault(family(a, b), a)
            raw[b, d] = cuts
    return raw


def best(books):
    # Index books by the subset obligations they have to pay.
    masks = [0] * 64
    keys = list(books)
    for i, w in enumerate(keys):
        bits = w
        while bits:
            j = bits & -bits
            masks[j.bit_length() - 1] |= 1 << i
            bits ^= j

    def choose(table):
        fit = (1 << len(keys)) - 1
        if not fit:
            return lv.INF, None
        for x, w in table:
            options = fit
            while w and options:
                j = w & -w
                options &= ~masks[j.bit_length() - 1]
                w ^= j
            if not options:
                return x, books[keys[(fit & -fit).bit_length() - 1]]
            fit = options
        raise AssertionError

    return choose


def verify(c, n, b, kind, mode, d, z, shape):
    finish = -1
    for lo, hi in {(u, v) for _, u, v in shape}:
        ids = [lv.DATES.index(t) for t in (lo, hi)]
        for lost in (-1, *ids):
            avail = set(ids) - {lost}
            chosen = min(avail, key=lambda t: (d[t], t))
            word = c[chosen if n == 6 else ids[0] // 2]
            for j in range(b + 1):
                y = word ^ ((1 << j) >> 1)
                J = [x for x in range(n) if (c[x] ^ y).bit_count() <= 1]
                finish = max(finish, lv.bill(J, kind, d, mode))
    assert finish == z


def run(times, inputs):
    panel = lv.past(54, "siteprices")
    assert (
        len(panel["roots"]) == 12
        and panel["count"] == 6258
        and len(panel["index"]) == 105
    )
    assert panel["index"][0] == [[15, 19], 0]
    for i, profile in enumerate(panel["prices"]):
        assert all(
            max(a) >= 13 and max(b) == 14 and max(c) == 14 for a, b, c in profile
        )
        if i == 0:
            assert all(max(a) == 13 for a, _, _ in profile)
    old = {
        (r[0], r[1], r[2], r[3]): [r[4][0], *[x[0] for x in r[7]]]
        for r in lv.past(55, "twodrops")["cells"]
    }
    table = []
    counts = {}
    for n in (3, 6):
        books = catalog(n)
        choose = {key: best(B) for key, B in books.items()}
        counts[str(n)] = [[*key, len(z)] for key, z in books.items()]
        for kind in ("public", "early") if n == 3 else ("late",):
            for mode in ("direct", "binary", "site"):
                cells = {key: [] for key in books}
                for c in (-1, *range(7)):
                    for h in range(7) if c >= 0 else [0]:
                        temp = {k: (lv.INF, None) for k in books}
                        seen = set()
                        for I in combinations(range(6), h):
                            d = tuple(
                                0 if c < 0 else i % 2 + c * (i not in I)
                                for i in range(6)
                            )
                            canon = (
                                tuple(sorted(d))
                                if n == 6
                                else tuple(
                                    sorted(
                                        tuple(sorted(d[j : j + 2])) for j in (0, 2, 4)
                                    )
                                )
                            )
                            if canon in seen:
                                continue
                            seen.add(canon)
                            ratings = lv.penalties(n, kind, d, mode)
                            for key in books:
                                z, vec = choose[key](ratings)
                                if z < temp[key][0]:
                                    temp[key] = z, (I, d, vec)
                        for (b, s), (z, P) in temp.items():
                            t = cells[b, s]
                            y = old[kind, mode, b, s][len(t)]
                            if P:
                                I, d, vec = P
                                assert not s or len(set(vec)) == n
                                assert (
                                    next(
                                        u
                                        for u, w in lv.penalties(n, kind, d, mode)
                                        if w & family(vec, b)
                                    )
                                    == z
                                )
                                if c == 2:
                                    verify(vec, n, b, kind, mode, d, z, panel["roots"])
                            if mode == "direct":
                                assert y == z
                            t.append([z, y, P] if c < 0 or y != z else [z, y])
                for key, t in cells.items():
                    table.append([kind, mode, *key, t])
    return {"counts": counts, "cells": table}
