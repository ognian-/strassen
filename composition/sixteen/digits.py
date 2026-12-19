"""Classify absorption of the two divided functionals for every added base."""

import json
from collections import Counter
from math import isqrt
from time import perf_counter
from ..fifteen.digits import x, u, basis, XII, XIII


def sweep(loops, f):
    old = [row for b in u.BASES for row in u.observe(loops, b)]
    initial = u.reduce_flags(old, depth=3)
    steps = {abs(a - b) for w in loops for a, b in zip(w, w[1:])}
    limit = max(steps)
    cuts = set(range(2, isqrt(limit) + 2))
    for k in steps:
        for i in range(1, isqrt(k) + 1):
            cuts.add(k // i + 1)
    cuts = sorted(cuts)
    if cuts[-1] != limit + 1:
        raise ArithmeticError("tail")
    known = {}
    total = Counter()
    runs = []

    def rows(b):
        power = b
        result = []
        while power <= limit:
            v = tuple(
                sum((1 if a > c else -1) * (abs(a - c) // power) for a, c in zip(w, w[1:]))
                for w in loops
            )
            if any(v):
                result.append(v)
            power *= b
        return tuple(result)

    def arrival(added):
        if added not in known:
            flag = u.flags(u.reduce_flags(added, initial, depth=3))
            known[added] = next(
                (j + 1 for j, s in enumerate(flag) if len(basis(s + [f])) == len(s)), 4
            )
        return known[added]

    if arrival(()) != 4:
        raise ArithmeticError("original")
    for start, stop in zip(cuts, cuts[1:]):
        p = rows(start)
        if stop > start + 1 and rows(stop - 1) != p:
            raise ArithmeticError("interval")
        if start <= 100 and list(p) != u.observe(loops, start):
            raise ArithmeticError("observations")
        t = arrival(p)
        if runs and runs[-1][-1] == t:
            runs[-1][1] = stop - 1
        else:
            runs.append([start, stop - 1, t])
        total[t] += stop - start
    return dict(
        limit=limit,
        intervals=len(cuts) - 1,
        tables=len(known),
        functional=f,
        totals=total,
        runs=runs,
    )


def run(times, inputs):
    panel = json.loads((XII / "digits.json").read_text())
    out = []
    for block in json.loads((XIII / "digits.json").read_text()):
        n = block["centre"]
        for g in block["groups"]:
            t = perf_counter()
            loops = x.rebase(n, panel[str(n)]["components"], g["deleted"])
            out.append(dict(deleted=g["deleted"], **sweep(loops, g["local"]["functional"])))
            times[str(g["deleted"])] = perf_counter() - t
    return out
