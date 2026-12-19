"""Simultaneous additions of two observation bases via the old unit quotient."""

import json
from collections import Counter
from math import isqrt, comb
from ..sixteen.digits import x, u, XII, XIII, basis
from ..campaign16 import ARCHIVE


def controls():
    chart = json.loads((XII / "digits.json").read_text())
    for block in json.loads((XIII / "digits.json").read_text()):
        n = block["centre"]
        for g in block["groups"]:
            yield x.rebase(n, chart[str(n)]["components"], g["deleted"]), g["local"]["functional"]


def quotient(loops, f):
    rows = [r for b in u.BASES for r in u.observe(loops, b)]
    piv = []
    free = list(range(len(loops)))
    while True:
        t = next(((r, i) for r in rows for i in free if r[i] % 2), None)
        if not t:
            break
        row, i = t
        v = [a * pow(row[i], -1, 8) % 8 for a in row]
        piv.append((i, v))
        free.remove(i)
        rows = [[(a - r[i] * b) % 8 for a, b in zip(r, v)] for r in rows]
    if any(any(r) for r in rows):
        raise ArithmeticError("nonunit pivot")

    def reduce(row):
        v = list(row)
        for i, r in piv:
            if v[i] % 8:
                v = [(a - v[i] * b) % 8 for a, b in zip(v, r)]
        return tuple(v[i] % 8 for i in free)

    steps = {abs(a - b) for w in loops for a, b in zip(w, w[1:])}
    limit = max(steps)
    cuts = set(range(2, isqrt(limit) + 2))
    for k in steps:
        for i in range(1, isqrt(k) + 1):
            cuts.add(k // i + 1)
    cuts = sorted(cuts)
    weights = Counter()
    first = {}
    ids = {}
    runs = []
    for b, stop in zip(cuts, cuts[1:]):
        p = b
        group = set()
        while p <= limit:
            row = reduce(
                [
                    sum((1 if a > c else -1) * (abs(a - c) // p) for a, c in zip(w, w[1:]))
                    for w in loops
                ]
            )
            if any(row):
                group.add(min(tuple(t * v % 8 for v in row) for t in (1, 3, 5, 7)))
            p *= b
        key = tuple(sorted(group))
        first.setdefault(key, b)
        k = ids.setdefault(key, len(ids))
        if runs and runs[-1][2] == k:
            runs[-1][1] = stop - 1
        else:
            runs.append([b, stop - 1, k])
        weights[key] += stop - b
    return weights, first, u.parity(reduce([f >> i & 1 for i in range(len(loops))])), limit, runs


def arrival(rows, f):
    flag = u.flags(u.reduce_flags(rows, depth=3))
    return next((j + 1 for j, s in enumerate(flag) if len(basis(s + [f])) == len(s)), 4)


def run(times, inputs):
    hist = json.loads((ARCHIVE / "digits.json").read_text())
    output = []
    check = None
    examples = {}
    for (loops, f), before in zip(controls(), hist, strict=True):
        data = quotient(loops, f)
        weights, first, target, limit, ranges = data
        groups = list(weights)
        single = [arrival(g, target) for g in groups]
        if check is not None:
            if check != data or list(check[0]) != groups:
                raise ArithmeticError("different quotient")
            for (_, t), (i, j) in examples.items():
                if arrival([r for b in (*u.BASES, i, j) for r in u.observe(loops, b)], f) != t:
                    raise ArithmeticError("second example")
            output.append(dict(deleted=before["deleted"], functional=f, same=True))
            continue
        check = data
        counts = Counter()
        totals = Counter()
        for g, price in zip(groups, single):
            totals[str(price)] += weights[g]
        if totals != before["totals"]:
            raise ArithmeticError("single control")
        decoder = []
        for i, a in enumerate(groups):
            decoder.append("")
            for j, b in enumerate(groups[: i + 1]):
                t = min(single[i], single[j])
                u0 = arrival(a + b, target) if t > 1 and i != j else t
                decoder[-1] += str(u0)
                if u0 > t:
                    raise ArithmeticError("monotonicity")
                weight = comb(weights[a], 2) if i == j else weights[a] * weights[b]
                if not weight:
                    continue
                counts[t, u0] += weight
                if u0 < t:
                    pair = sorted([first[a], first[b]])
                    examples[t, u0] = min(examples.get((t, u0), pair), pair)
        if sum(counts.values()) != comb(limit - 1, 2):
            raise ArithmeticError("pairs")
        for (t, u0), (i, j) in examples.items():
            raw = [r for b in u.BASES for r in u.observe(loops, b)]
            if arrival(raw + u.observe(loops, i) + u.observe(loops, j), f) != u0:
                raise ArithmeticError("example")
        output.append(dict(deleted=before["deleted"], functional=f, same=False))
    return dict(
        limit=limit,
        ranges=ranges,
        single=single,
        decoder=decoder,
        witnesses=output,
        types=len(groups),
        target=target,
        total=sum(counts.values()),
        strict=sum(k for (t, w), k in counts.items() if w < t),
        transitions=[[t, w, k, examples.get((t, w))] for (t, w), k in sorted(counts.items())],
    )
