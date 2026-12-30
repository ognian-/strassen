"""Fixed quotas, arbitrary depth. Temporary legality versus terminal exchange distance."""

from bisect import bisect_left
from collections import Counter
from itertools import product

from ..fiftyfour import visits
from ..fiftyfour.common import old


def layer(x, y, d):
    for i in range(d):
        if (x - y) % 3:
            return i
        x //= 3
        y //= 3
    return d


def shape(q):
    b = 2
    while 3 ** (b - 1) < q:
        b += 1
    d = b + 2 * q
    early = [(0, 3**i) for i in range(b)]
    late = early * 2
    for j in range(q):
        a, beta = 3 ** (b + 2 * j), 3 ** (b + 2 * j + 1)
        c = 3 * j + 1
        e = c + 2 * a + 2 * beta
        early.extend([(e, c + a + 2 * beta), (e, c + 2 * a + beta)])
        late.extend([(c + a + 2 * beta, c)] * 2 + [(c + 2 * a, c + 2 * a)] * 2)
    pairs = early + late
    X = [x + (i + 1) * 3**d for i, (x, y) in enumerate(pairs)]
    Y = [y + (i + 1 + 3 * d) * 3**d for i, (x, y) in enumerate(pairs)]
    assert len(set(X + Y)) == 6 * d and len(early) == d
    return d, b, X, Y


def exchanges(q, B):
    assert q >= 2 and B >= -1
    d, b, X, Y = shape(q)
    h = 2 * min(q, (B + 1) // 2)
    # First q helpers use the outer level, next q the inner one.
    slots = [
        (b + 2 * j + k, d + 2 * b + 4 * j + 2 + k) for k in (0, 1) for j in range(q)
    ]
    P = list(range(len(X)))
    swaps = [(a, b) for a, b in slots[:h]]
    # Consecutive slots belong to different groups, even across the seam.
    rest = slots[h:]
    for i in range(0, len(rest), 2):
        (e, x), (f, y) = rest[i : i + 2]
        assert (e - b) // 2 != (f - b) // 2
        P[x], P[y] = P[y], P[x]
        swaps.extend(((x, f), (y, e), (x, y)))

    def count(k):
        return Counter(layer(X[i], Y[P[i]], d) for i in range(k))

    assert count(d) == dict.fromkeys(range(d), 1) and count(3 * d)[d] == h
    peak = 0
    trace = []
    for i, j in swaps:
        P[i], P[j] = P[j], P[i]
        t = count(3 * d)
        assert t[d] <= max(B, 0) and all(t[k] >= 1 for k in range(d))
        peak = max(peak, max(t[k] - 3 for k in range(d)))
        trace.append(t[d])
    assert count(3 * d) == dict.fromkeys(range(d), 3)
    assert len(swaps) == 3 * q - min(q, (B + 1) // 2)
    return [d, h, len(swaps), peak, trace, swaps]


def supplies(cell):
    row = next(t for t in old("releases") if t["sign"] == 1 and t["t"] == 12)
    dates = row["dates"]
    need = [0] * 8
    for x, y, z, h, n in row["plan"]:
        assert (x - y) % 3**z == 0 and (x - y) % 3 ** (z + 1) != 0
        if x == cell:
            need[2 * h - 2] += n
        if y == cell:
            need[2 * h - 1] += n
    clock = {}
    for i in range(cell, 3**12, 81):
        value = 6 * i + 3
        a = b = dates[-1] + 1
        for t in range(a):
            if value == 1:
                a = t
                break
            if value == 5:
                b = t
            value = 3 * value + 1 if value % 2 else value // 2
        if min(a, b) <= dates[-1]:
            clock[i] = (a, b)
    age = {i: tuple(bisect_left(dates, t) for t in row) for i, row in clock.items()}
    return clock, age, need


def appointment(cell, first, reverse, order):
    clock, types, need = cell
    seq = [
        sorted(clock, key=lambda x, k=k: (clock[x][k], x), reverse=reverse)
        for k in range(2)
    ]
    old = dict.fromkeys(clock, visits.FREE)
    out = []
    for t in order:
        add = [2 * t + first, 2 * t + 1 - first]
        new = old.copy()
        shortages = []
        individual = []
        for g in add:
            individual.append(
                max(
                    0,
                    need[g]
                    - sum(
                        v == visits.FREE and visits.can(types[x], g)
                        for x, v in old.items()
                    ),
                )
            )
            m = need[g]
            for i in seq[g % 2]:
                if not m:
                    break
                if new[i] == visits.FREE and visits.can(types[i], g):
                    new[i] = g
                    m -= 1
            shortages.append(m)
        dual = []
        if any(shortages):
            dem = [need[i] if i in add else 0 for i in range(8)]
            new, _, dual = visits.improve(
                old, types, dem, add if 7 in add else [*add, 7]
            )
        flow = Counter((old[i], new[i]) for i in old if visits.lost(old[i], new[i]))
        fee = sum(flow.values())
        assert fee >= sum(individual)
        seen = Counter(new.values())
        assert all(
            seen[g] == (need[g] if g in add else sum(v == g for v in old.values()))
            for g in range(8)
        )
        if dual:
            # Price every assignment including unused items at the supplied potential.
            opt = sum(dual[j] * seen[j] for j in range(9))
            for (g, r), n in Counter((v, types[i]) for i, v in old.items()).items():
                opt += n * min(
                    visits.lost(g, j) - dual[j] for j in range(9) if visits.can(r, j)
                )
            assert opt == fee
        assert all(visits.can(types[i], v) for i, v in new.items())
        out.append(
            [
                individual,
                shortages,
                fee,
                dual,
                sorted([g, h, n] for (g, h), n in flow.items()),
            ]
        )
        old = new
    return out


def peak(fees, w):
    return min(
        (
            max(
                m + before - after
                for m, before, after in zip(fees, (0, *D), (*D, 0), strict=True)
            ),
            D,
        )
        for D in product(*(range(1 + min(w, m)) for m in fees[:-1]))
    )


def real():
    cells = [supplies(k) for k in [23, 53]]
    out = []
    for order in ["1234", "1243", "1324", "1342", "2134", "4321"]:
        for first in [1, 0]:
            for latest in [False, True]:
                charts = [
                    appointment(cell, first, latest, [int(c) - 1 for c in order])
                    for cell in cells
                ]
                m = [[x[2] for x in c] for c in charts]
                fees = [a + b for a, b in zip(*m, strict=True)]
                prices = [peak(fees, w) for w in range(3)]
                solo = [peak(seq, 2) for seq in m]
                out.append(
                    {
                        "order": order,
                        "first": first,
                        "latest": latest,
                        "cells": charts,
                        "fees": m,
                        "common": prices,
                        "solo": solo,
                    }
                )
    return {"need": [c[2] for c in cells], "out": out}


def run():
    return {
        "quota": [
            [q, B, *exchanges(q, B)]
            for q in (2, 3, 7, 10, 13)
            for B in (-1, 0, 1, 2, 3, 2 * q - 1)
        ],
        "physical": real(),
    }
