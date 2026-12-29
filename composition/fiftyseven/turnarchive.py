"""Record the surviving mixed turn cells on the original histories."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from math import prod

from . import _turnmatrix as tm
from ._turnmatrix import old

REQUIRES = ("turngirth",)


def collect(table, T, loops):
    D, g, I, O = table
    if any(I[i].total() < 2 or not loops[i] for i in T):
        return None
    scale = (
        prod(Q(loops[i], (I[i].total() - 1) * (loops[i] + I[i].total() - 1)) for i in T)
        / D**3
    )
    a, b, c = T
    AB, BA, BC, CB, CA, AC = [
        g[i, j] for i, j in [(a, b), (b, a), (b, c), (c, b), (c, a), (a, c)]
    ]
    count = [0] * 4
    mass = [0] * 4
    first = [None] * 4
    canceled = 0
    cells = [[(p, u) for p in sorted(I[i]) for u in sorted(O[i]) if u] for i in T]
    checked = prod(map(len, cells))
    for p, u in cells[0]:
        for q, v in cells[1]:
            x, y = AB[u, q], BA[v, p]
            if not (x or y):
                continue
            for r, t in cells[2]:
                h, k = BC[v, r], CB[t, q]
                l, m = CA[t, p], AC[u, r]
                z = -(x * h * l + y * k * m)
                if z:
                    missing = 3 - bool(x and y) - bool(h and k) - bool(l and m)
                    count[missing] += 1
                    mass[missing] += abs(z)
                    if first[missing] is None or abs(z) > abs(first[missing][0]):
                        first[missing] = (z, [p, u, q, v, r, t])
                elif x and h and l:
                    canceled += 1
    return [
        list(T),
        checked,
        count,
        canceled,
        [str(z * scale) for z in mass],
        [[f[1], str(f[0] * scale)] if f else None for f in first],
    ]


def summary(names, n, mode, fixed):
    V = tuple(sorted(n))
    if not fixed:
        all0 = tm.labels(tm.edges(names), V, mode)
    details = []
    for T in combinations(V, 3):
        data = tm.labels(tm.edges(names, T), T, mode) if fixed else all0
        r = collect(data, T, n)
        if r:
            details.append(r)
    top = []
    for i in range(4):
        candidates = [(Q(r[5][i][1]), r[0], r[5][i][0]) for r in details if r[5][i]]
        peak = max(candidates, key=lambda v: abs(v[0])) if candidates else None
        top.append(
            [
                sum(bool(r[2][i]) for r in details),
                sum(r[2][i] for r in details),
                str(sum(Q(r[4][i]) for r in details)),
                [*peak[1:], str(peak[0])] if peak else None,
            ]
        )
    return {
        "examined": len(details),
        "cells": sum(r[1] for r in details),
        "responding": sum(any(r[2]) for r in details),
        "canceled": sum(r[3] for r in details),
        "by_missing": top,
    }


def run(times, inputs):
    results = {}
    for t in (2, 3):
        for g in (10, 11):
            for source in ("original", "shuffle", "euler"):
                w = tuple(old.VALUES.index(b) + 1 for b in old.source(t, g, source))
                names, extra = old.runs(w)
                n = Counter()
                for b, j in zip(names, extra, strict=True):
                    n[b] += j
                for mode in (1, 2):
                    full = summary(names, n, mode, False)
                    if source == "euler":
                        assert full == results[f"{t}.{g}.original.{mode}"][0]
                    frozen = summary(names, n, mode, True)
                    results[f"{t}.{g}.{source}.{mode}"] = [full, frozen]
    return results
