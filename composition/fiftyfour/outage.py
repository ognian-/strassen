"""Simultaneous missing suffix bit and failed physical date."""

import json
from functools import cache
from itertools import combinations, permutations

from .siteprices import DATES


@cache
def partitions(n, L):
    # A set partition of named symbols, cells in first-occurrence order.
    out = []

    def visit(i, B):
        if i == n:
            out.append(B)
            return
        for j in range(len(B)):
            visit(i + 1, (*B[:j], (*B[j], i), *B[j + 1 :]))
        if len(B) < L:
            visit(i + 1, (*B, (i,)))

    visit(0, ())
    return tuple(out)


@cache
def cells(b, kind):
    if kind.endswith("distinct"):
        assert b == 2
        return tuple(
            sorted(
                {
                    tuple(
                        sorted(
                            {
                                tuple(
                                    d
                                    for g, x in enumerate(code)
                                    if x & bit == value
                                    for d in (2 * g, 2 * g + 1)
                                )
                                for bit in (1, 2)
                                for value in (0, bit)
                            }
                        )
                    )
                    for code in permutations(range(4), 3)
                }
            )
        )
    after = kind == "late"
    return tuple(
        tuple(
            tuple(d for j in P for d in ((j,) if after else (2 * j, 2 * j + 1)))
            for P in r
        )
        for r in partitions(6 if after else 3, 1 << (b - 1))
    )


def ordered(P, d):
    return tuple(sorted(P, key=lambda j: (-d[j], j)))


@cache
def optimum(b, kind, mode, d):
    def bill(P):
        if kind.startswith("public"):
            # A common known outage strikes one named date or none.
            return max(
                bill0(
                    tuple(
                        min(
                            (j for j in (i, i + 1) if j != lost),
                            key=lambda j: (d[j], j),
                        )
                        for i in P[::2]
                    )
                )
                for lost in (*P, -1)
            )
        return bill0(P)

    def bill0(P):
        if mode == "direct":
            return d[P[0]] if len(P) == 1 else 1000
        if mode == "binary":
            return (sum(1 << d[j] for j in P) - 1).bit_length()
        return max(d[j] + min(i + 1, len(P) - 1) for i, j in enumerate(ordered(P, d)))

    return min((max(bill(P) for P in B), B) for B in cells(b, kind))


def check(B, b, kind, d, limit):
    word = {j: 2 * i + i.bit_count() % 2 for i, P in enumerate(B) for j in P}
    assert sorted(word) == list(range(6))
    for bit in range(b):
        for P in B:
            for j in P:
                assert set(P) == {
                    x for x in word if not (word[x] ^ word[j]) & ~(1 << bit)
                }
    if kind != "late":
        assert all(word[i] == word[i + 1] for i in range(0, 6, 2))
    peak = 0
    for i in range(0, 6, 2):
        for lost in range(-1, 6):
            available = {i, i + 1} - {lost}
            encoded = min(available, key=lambda j: (d[j], j))
            P = next(P for P in B if encoded in P)
            if kind == "public":
                P = [
                    min((j for j in (a, a + 1) if j != lost), key=lambda j: (d[j], j))
                    for a in P[::2]
                ]
            order = ordered(P, d)
            j = next(z for z in order if z in available)
            peak = max(peak, min(order.index(j) + 1, len(order) - 1) + d[j])
    assert peak == limit
    return [word[i] for i in range(6)]


def solve(b, kind, mode, c, h, base):
    best = 1000
    plan = None
    for installed in combinations(range(6), h):
        d = tuple(w + (0 if i in installed else c) for i, w in enumerate(base))
        v, B = optimum(b, kind, mode, d)
        if v < best:
            best = v
            plan = (installed, d, B)
    if plan is None:
        return None
    I, d, B = plan
    code = (
        check(B, b, kind, d, best)
        if mode == "sites" and not kind.endswith("distinct")
        else []
    )
    return [best, I, B, code]


def run(times, inputs):
    panel = json.loads((inputs / "siteprices.json").read_text())
    assert panel["count"] == 6258
    for profile in panel["prices"]:
        for row in profile:
            assert max(row[1]) == max(row[2]) == 14 and max(row[0]) >= 13
    base = (0, 1) * 3
    assert all(max(v[0]) == 13 for v in panel["prices"][0])
    assert panel["index"][0] == [[15, 19], 0]
    table = []
    for kind in ("public", "early", "late", "early-distinct", "public-distinct"):
        for b in (2,) if kind.endswith("distinct") else range(1, 5):
            direct = solve(b, kind, "direct", 0, 6, (0,) * 6)
            no_cost = [
                solve(b, kind, m, 0, 6, (0,) * 6)[0] for m in ("sites", "binary")
            ]
            rows = []
            for mode in ("sites", "binary"):
                for c in range(7):
                    plans = [solve(b, kind, mode, c, h, base) for h in range(7)]
                    rows.append([mode, c, plans])
            table.append([kind, b, direct, *no_cost, rows])
    return {"dates": DATES, "lower": 13, "rows": table}
