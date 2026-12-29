"""Follow the same three cells through every partial release of the exterior."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, pairwise, permutations
from math import prod

from ..fortyseven.common import get
from . import _turnmatrix as tm
from ._turnmatrix import old

REQUIRES = ("turnarchive",)


def values(labels, cells, n):
    def moment(v):
        return tm.moments(labels, cells, {i: int(i in v) for i in cells}, n)

    D, G, I, _O = labels
    A = tuple(cells)
    means = {i: moment({i}) for i in A}
    mixed = moment(A) - prod(means.values())
    cov = []
    for i, j in combinations(A, 2):
        c = moment({i, j}) - means[i] * means[j]
        cov.append(c)
        mixed -= c * means[next(k for k in A if k not in (i, j))]

    def g(b, c):
        d = I[b].total()
        return Q(n[b] * G[b, c][cells[b][1], cells[c][0]], D * (d - 1) * (n[b] + d - 1))

    i, j, k = A
    rotations = (-g(i, j) * g(j, k) * g(k, i), -g(i, k) * g(k, j) * g(j, i))
    assert sum(rotations) == mixed
    assert all(
        c == -g(x, y) * g(y, x)
        for c, (x, y) in zip(cov, combinations(A, 2), strict=True)
    )
    return list(means.values()), cov, mixed, rotations


def main(key, frozen):
    t, g, source, mode = key.split(".")
    w = tuple(old.VALUES.index(b) + 1 for b in old.source(int(t), int(g), source))
    names, extra = old.runs(w)
    n = Counter()
    for b, u in zip(names, extra, strict=True):
        n[b] += u
    active, p, q = frozen
    cells = dict(zip(active, zip(p[::2], p[1::2], strict=True), strict=True))
    others = sorted(set(n) - set(active))
    count = 1 << len(others)
    data = []
    for mask in range(count):
        to_free = sorted([*active, *[x for i, x in enumerate(others) if mask >> i & 1]])
        paths = tm.edges(names, to_free)
        r = tm.labels(paths, active, int(mode))
        data.append(values(r, cells, n))
        if mask + 1 == count:
            assert paths == tm.edges(names)
    assert data[0][2] == Q(q) and data[0][1].count(0) == 1
    assert all(data[-1][1]) or data[-1][2] == 0
    pair = data[0][1].index(0)
    status = []
    for a, c, v, r in data:
        status.append((int(c[pair] != 0), (v > 0) - (v < 0), c.count(0)))
    changes = Counter()
    for seq in permutations(range(len(others))):
        indices = [0]
        for j in seq:
            indices.append(indices[-1] | 1 << j)
        bits, signs, _ = zip(*(status[m] for m in indices), strict=True)
        recovered = any(x > y for x, y in pairwise(bits))
        change = next((k for k, u in enumerate(signs) if u == -signs[0]), -1)
        changes[bits.index(1) if 1 in bits else -1, int(recovered), change] += 1
    keep = [0, *[1 << i for i in range(len(others))], count - 1]
    direct = [i for i in keep[1:-1] if status[i][0] and status[i][1]]
    factor = []
    for i, (p, u) in cells.items():
        d = names.count(i)
        U = sum(
            old.forecast(x, i, int(mode)) == p
            for x, y in zip((0, *names[:-1]), names, strict=True)
            if y == i
        )
        V = sum(x == i and y == u for x, y in zip(names, (*names[1:], 0), strict=True))
        factor.append(Q(U * V * n[i], d * (n[i] + d - 1)))
    return {
        "marked": active,
        "cells": list(cells.values()),
        "release": others,
        "pair": list(combinations(active, 2))[pair],
        "independent_means": list(map(str, factor)),
        "direct": [others[m.bit_length() - 1] for m in direct],
        "changes": sorted(changes.items()),
        "profiles": status,
        "samples": [
            [
                j,
                list(map(str, data[j][0])),
                list(map(str, data[j][1])),
                str(data[j][2]),
                list(map(str, data[j][3])),
            ]
            for j in keep
        ],
    }


def run(times, inputs):
    results = {}
    for k, (_, frozen) in get("turnarchive", inputs).items():
        peak = frozen["by_missing"][1][3]
        if peak:
            results[k] = main(k, peak)
    return results
