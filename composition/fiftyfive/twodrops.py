"""One failed date and two flagged erasures on the actual six surviving names."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fiftyfour.common import past
from ..fiftyfour.outage import DATES, ordered, partitions

INF = 1000


def code(cuts, n):
    return tuple(sum((z >> j & 1) << i for i, z in enumerate(cuts)) for j in range(n))


def catalog(n):
    columns = list(range(0, 1 << n, 2))
    universe = (1 << (1 << n)) - 2
    constant = {
        z: sum(1 << j for j in range(1, 1 << n) if (j & z) in (0, j)) for z in columns
    }
    two = sum(1 << j for j in range(1, 1 << n) if j.bit_count() == 2)
    opts = {(b, d): {} for b in range(2, 7) for d in range(2)}

    def walk(a, z, u, v, w):
        b = len(z)
        if b >= 2:
            opts[b, 0].setdefault(w, z)
            if not u & two:
                opts[b, 1].setdefault(w, z)
        if b == 5:
            return
        for i in range(a, len(columns)):
            c = constant[columns[i]]
            walk(i, z + (columns[i],), u & c, v & c | u, w & c | v)

    walk(0, (), universe, universe, universe)
    perfect = tuple(
        sum(((j & q).bit_count() % 2) << j for j in range(n))
        for q in (1, 2, 4, 3, 5, 6)
    )
    for d in (0, 1):
        opts[6, d] = {sum(1 << (1 << j) for j in range(n)): perfect}
    for key, by in opts.items():
        cuts = {}
        for w in sorted(by, key=lambda t: (t.bit_count(), t)):
            if not any(x & w == x for x in cuts):
                cuts[w] = code(by[w], n)
        opts[key] = cuts
    return opts


@cache
def relax(n, b, distinct):
    books = {}
    for P in partitions(n, 1 << (b - 2)):
        if distinct and max(map(len, P)) > 4:
            continue
        X = [sum(1 << j for j in cell) for cell in P]
        bits = sum(1 << v for v in range(1, 1 << n) if any(v & x == v for x in X))
        books[bits] = P
    return books


def bill(J, kind, d, mode):
    def base(L):
        if mode == "direct":
            return d[L[0]] if len(L) == 1 else INF
        if mode == "binary":
            return (sum(2 ** d[j] for j in L) - 1).bit_length()
        return max(d[j] + min(i + 1, len(L) - 1) for i, j in enumerate(ordered(L, d)))

    if kind == "late":
        return base(J)
    if kind == "early":
        return base([2 * i + s for i in J for s in (0, 1)])
    return max(
        base(
            [
                min(
                    (j for j in (2 * i, 2 * i + 1) if j != lost),
                    key=lambda j: (d[j], j),
                )
                for i in J
            ]
        )
        for lost in range(-1, 6)
    )


def penalties(n, kind, d, mode):
    heavy = [0] * 20
    for v in range(1, 1 << n):
        y = bill([j for j in range(n) if v >> j & 1], kind, d, mode)
        if y >= INF:
            y = 19
        heavy[y] |= 1 << v
    return [(v if v < 19 else INF, a) for v, a in reversed(list(enumerate(heavy))) if a]


def best(books, table):
    winner = None
    need = INF
    for masks, z in books.items():
        v = next(x for x, y in table if y & masks)
        if v < need:
            need, winner = v, z
    return need, winner


def verify(c, n, b, families, mode, d, z, shape):
    assert len(c) == n
    finish = -1
    for i, j in combinations(range(b), 2):
        rem = (2**b - 1) ^ (1 << i) ^ (1 << j)
        for _, lo, hi in shape:
            ids = [DATES.index(t) for t in (lo, hi)]
            for lost in range(-1, 6):
                avail = set(ids) - {lost}
                chosen = min(avail, key=lambda t: (d[t], t))
                word = c[chosen if n == 6 else ids[0] // 2]
                J = [x for x in range(n) if not (c[x] ^ word) & rem]
                finish = max(finish, bill(J, families, d, mode))
    assert finish == z


def run(times, inputs):
    panel = past(54, "siteprices")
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
    rows = []
    records = {}
    for n in (3, 6):
        books = catalog(n)
        records[str(n)] = [[*key, len(z)] for key, z in books.items()]
        for kind in ("public", "early") if n == 3 else ("late",):
            for mode in ("direct", "binary", "site"):
                table = {}
                for c in (-1, *range(7)):
                    for h in range(7) if c >= 0 else [0]:
                        tmp = {k: [(INF, None), INF] for k in books}
                        for I in combinations(range(6), h):
                            d = tuple(
                                0 if c < 0 else i % 2 + c * (i not in I)
                                for i in range(6)
                            )
                            ratings = penalties(n, kind, d, mode)
                            for (b, s), B in books.items():
                                z, vec = best(B, ratings)
                                a = tmp[b, s]
                                if z < a[0][0]:
                                    a[0] = z, (I, d, vec)
                                y, _ = best(relax(n, b, s), ratings)
                                a[1] = min(a[1], y)
                        for (b, s), ((z, p), r) in tmp.items():
                            assert r <= z
                            if c < 0:
                                table.setdefault((b, s), [None, [], Counter(), []])[
                                    0
                                ] = [z, r, p[-1] if p else None]
                            else:
                                _, t, v, E = table[b, s]
                                t.append([z, r])
                                if r < z:
                                    v[c] += 1
                                    if not E:
                                        E.append([c, h, r, z, p])
                                if p and c == 2:
                                    _, d, codeword = p
                                    if s:
                                        assert len(set(codeword)) == n
                                    verify(
                                        codeword, n, b, kind, mode, d, z, panel["roots"]
                                    )
                for (b, s), (first, tally, v, E) in table.items():
                    rows.append([kind, mode, b, s, first, sorted(v.items()), E, tally])
    return {"counts": records, "cells": rows}
