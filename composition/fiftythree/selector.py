"""Choose a tariff-free query from one public bit of the received word."""

import json
from collections import Counter
from functools import cache
from itertools import combinations

from .receipts import frequencies, schedules


def supports(rows, i, j):
    forced = [set(), set()]
    for v, m, _ in rows:
        if not m:
            continue
        a, b = m >> i & 1, m >> j & 1
        if not (a or b):
            return None
        if a != b:
            forced[b].add(v)
    assert all(forced)
    return list(map(sorted, forced))


def tree(S):
    @cache
    def cost(u, v):
        if not u or not v:
            return (0, 0, int(not u))
        best = (10, 1000, 0)
        for k in range(9):

            def split(x, k=k):
                return [tuple(i for i in x if (i >> k & 1) == b) for b in range(2)]

            x, y = split(u), split(v)
            if any(not a and not b for a, b in zip(x, y)):
                continue
            L, R = (cost(a, b) for a, b in zip(x, y))
            z = (1 + max(L[0], R[0]), 1 + L[1] + R[1], (k, L[2], R[2]))
            if z[:2] < best[:2]:
                best = z
        return best

    return cost(*map(tuple, S))


def study(S):
    A, B = S
    target = ((1 << len(B)) - 1) << len(A)
    masks = sorted(range(512), key=lambda j: (j.bit_count(), j))
    E = {}
    R = target
    witness = 0
    values = []
    for i in masks:
        v = sum(1 << j for j, x in enumerate(A + B) if x & i == i)
        values.append((i, v))
        w = 1 << i
        while v:
            a = v.bit_length()
            if a not in E:
                E[a] = (v, w)
                break
            x, y = E[a]
            v ^= x
            w ^= y
        while R and R.bit_length() in E:
            x, y = E[R.bit_length()]
            R ^= x
            witness ^= y
        if not R:
            break
    assert not R
    degree = i.bit_count()
    polynomial = [j for j in masks if witness >> j & 1]
    assert all(
        sum(x & j == j for j in polynomial) % 2 == k for k, s in enumerate(S) for x in s
    )
    chart = next(i for i in masks if {x & i for x in A}.isdisjoint(x & i for x in B))
    return degree, polynomial, chart


def run(times, inputs):
    log = []
    for seq in schedules():
        rows = frequencies(seq)
        for i, j in combinations(range(6), 2):
            S = supports(rows, i, j)
            if S:
                degree, poly, M = study(S)
                h, r, T = tree(S)
                log.append([seq, [i, j], list(map(len, S)), degree, poly, M, h, r, T])

    def hist(fn):
        counter = Counter()
        examples = {}
        for q in log:
            k = fn(q)
            counter[k] += 1
            if k not in examples or len(q[4]) < len(examples[k][4]):
                examples[k] = q
        return [[k, counter[k], examples[k]] for k in sorted(counter)]

    tab = json.loads((inputs / "receipts.json").read_text())
    # Worst cost and exact weighted totals at a given block horizon. The
    # table is common once and only its root labels are charged.
    bills = {}
    for law, (mass, D) in tab.items():
        cuts = {}
        for h in (1, 32, 64, 256, 512, 1024, 4096):
            options = []
            for name, b in (
                ("global", 0),
                ("bit", 512),
                ("trit", 1024),
                ("four", 1024),
            ):
                for w, z, seq, L in D[name]:
                    options.append([h * z + b * mass, h * w + b, name, w, z, seq])
            # Budget is 1884/1100 on top of the original eleven readings.
            eligible = [x for x in options if 1100 * x[0] <= 1884 * mass * h]
            cuts[h] = [
                min(options),
                min(eligible, key=lambda x: (x[1], x[0])) if eligible else None,
            ]
        bills[law] = cuts
    return {
        "total": len(log),
        "degree": hist(lambda q: q[3]),
        "coordinates": hist(lambda q: q[5].bit_count()),
        "depth": hist(lambda q: q[6]),
        "bills": bills,
    }
