"""Prices of sixteen signed corrections with separate and shared access."""

import json
from collections import defaultdict
from pathlib import Path

from . import visits
from ._joined import connect
from .loops import inverse, o

REQUIRES = ("visits",)
FILE = Path(__file__).with_name("_joined.json")


def value(word, y):
    return sum(y.get(abs(e), 0) * (1 if e > 0 else -1) for e in word)


def vector(d):
    return {int(i): v for i, v in d.items()}


def certificate(j, code, cycles, info):
    x, s, y = info["fees"][str(j)]
    x, y = vector(x), vector(y)
    assert s >= 1
    selected = defaultdict(list)
    charges = defaultdict(list)
    for i, (slot, p) in enumerate(cycles):
        assert len(p) % 2 == 0
        if i in x:
            selected[slot].append((p, x[i]))
        for w in [p, inverse(p)]:
            k = s * len(w) - value(w, y)
            assert k >= 0
            charges[k].append(w)
    cost = sum(len(cycles[i][1]) * abs(c) for i, c in x.items())
    before = -value(code, y)
    assert 0 < before <= cost * s
    if before <= (cost - 2) * s:
        assert j in (21805, 24816) and (cost - 2) * s - before == 8
        assert min(z for z in charges if z) == 8 and len(charges[8]) == 2
        for w, q in zip(charges[8], info["sides"], strict=True):
            z = vector(q)
            assert all(value(p, z) <= 0 for p in charges[0])
            assert value(code + w, z) < 0
    return selected, cost, before, s


def run(times=None, inputs=None):
    info = json.loads(FILE.read_text())
    original = json.loads((inputs / "visits.json").read_text())
    _, entries, cycles, routes, steps = visits.collect(visits.execute())
    P, pairs, paid, _ = o.jobs()
    labels = {w: j for j, w in enumerate(pairs) if j}
    terminal = o.s.history(*P, paid[0])["terminal"]
    delay = {j: path for j, to, *path in steps["bridge"]}
    initial = {j: length for j, h, length, c, w in original["routes"]}
    results = []
    for j, (b, code, after) in sorted(routes.items()):
        selected, cost, u, s = certificate(j, code, cycles[j], info)
        joined = {}
        prices = []
        for t, paths in selected.items():
            w, z = connect(paths)
            a = sum(len(p) * abs(c) for p, c in paths)
            assert len(w) == z[0] + 2 * z[2] <= a
            joined[t] = w
            prices.append([t, a, *z])
        total = []
        blocks = {}
        pivot = None
        for i, (k, e) in enumerate(zip([1] + after[:-1], code, strict=True)):
            if i in joined:
                blocks[len(total)] = len(total) + len(joined[i])
                total.extend(o.decode(pairs, k, r) for r in joined[i])
            if i == b:
                pivot = len(total)
            total.append(o.decode(pairs, k, e))
        assert o.s.history(*P, total, blocks)["terminal"] == terminal
        assert not o.s.ledger(total)
        if j in delay:
            e = delay[j]
            d = pivot + len(e) - 1
            visits.strict(total[:pivot] + total[pivot + 1 : d] + total[d + 1 :], labels)
            assert total[pivot][0] == 6 and total[d][0] == 8
            x, y = next(
                w[1:3]
                for w in steps["after"]
                if w[0] == j and w[3:5] == total[pivot][2:4]
            )
        else:
            visits.strict(total, labels)
            x, y, a, c = next(w[:4] for w in entries if w[4] == j)
            d = pivot + 1
            total[pivot:pivot] = [[8, 2, a, c, y], [8, 1, y, a, c]]
        h = o.s.history(*P, total)
        assert h["terminal"] == terminal and not o.s.ledger(total)
        assert x in h["slots"][pivot][2] and all(
            y in h["slots"][i][2] for i in range(pivot + 1, d + 1)
        )
        results.append(
            {
                "j": j,
                "route": len(code),
                "first": initial[j],
                "cost": cost,
                "dual": [u, s],
                "tree": prices,
                "pivot": pivot,
                "to": d,
                "with_visit": len(total),
                "path": total,
            }
        )
    return results
