"""Exact swap prices and provenance under all five ways of reading a free prefix."""

from collections import Counter
from subprocess import check_output

import numpy as np

from ..fiftythree._priority import assemble, prices, swapcount
from ._prioritysets import VARIANTS, Memory, build, catalog
from .common import old


def edits(M):
    _, _, _, _, P, _, sig = assemble()
    table = prices()[0]
    k = len(VARIANTS[M.mode])
    groups = [[] for _ in M.E]
    for j, t in enumerate(sig):
        for f in range(k):
            groups[M.codes[t * k + f]].append((j, f))
    assert sum(map(len, groups)) == len(P) * k
    for row in table:
        pay = []
        refs = []
        for items in groups:
            d = min(row[i][0] for i, f in items)
            paid = [(i, f) for i, f in items if row[i][0] == d]
            pay.append((d, len(paid), sum(row[i][1] for i, f in paid)))
            refs.append(paid[0])
        yield pay, refs


def compress(V, M, labels, refs):
    T = {}
    for j, ((d, n, g, h, p), v) in enumerate(zip(V, labels[1:], strict=True), start=1):
        a = T.get(v)
        if a is None or d < a[0]:
            T[v] = (d, n, g, h, j)
        elif d == a[0]:
            T[v] = (d, a[1] + n, a[2] + g, a[3] + h, a[4])
    costs = Counter(a[0] for a in T.values())
    top = max(costs)
    witnesses = []
    for bill in (0, top):
        i = next(v[4] for v in T.values() if v[0] == bill)
        p = V[i - 1][-1]
        named = [r[j] for r, j in zip(refs, p, strict=True)]
        _, _, _, starts, P, _, sig = assemble()
        assert (
            sum(swapcount(s, P[j])[0] for s, (j, f) in zip(starts, named, strict=True))
            == bill
        )
        assert p == [M.codes[sig[j] * len(VARIANTS[M.mode]) + f] for j, f in named]
        witnesses.append([i, M.counts[i], bill, named])
    return {
        "size": len(T),
        "costs": sorted([k, h] for k, h in costs.items()),
        "bills": [sum(a[j] for a in T.values()) for j in (1, 2, 3)],
        "examples": witnesses,
    }


def solve(M, exe):
    table, refs = zip(*edits(M), strict=True)
    raw = check_output([exe], input=M.table() + np.array(table, np.uint32).tobytes())
    V = []
    for i, line in enumerate(raw.splitlines(), 1):
        c, n, g, h, *p = map(int, line.split())
        v = 0
        for x in p:
            v = int(M.T[v, x])
        assert v == i and 0 < n <= g <= h
        assert c == sum(r[x][0] for r, x in zip(table, p, strict=True))
        V.append((c, n, g, h, p))
    assert len(V) == len(M.A) - 1
    k = len(VARIANTS[M.mode])
    assert sum(n for d, n, g, h, p in V if not d) == k**9
    stats = {
        "hiddenPrefixes": (36 // k) ** 9,
        "classes": compress(V, M, M.A, refs),
        "graphs": compress(V, M, M.graphs, refs),
        "counts": compress(V, M, M.counts, refs),
    }
    if M.mode in ("none", "seed"):
        control = old("ordercost")["plain" if M.mode == "none" else "marked"]
        assert stats["graphs"]["costs"] == control["costs"]
        assert stats["graphs"]["bills"] == control["bills"][:3]
    return stats


def run(times, inputs):
    data = catalog(inputs)
    with (
        build("joinflags") as join,
        build("swaphistories", link=("-lgmpxx", "-lgmp")) as exe,
    ):
        return {mode: solve(Memory(data, mode, join), exe) for mode in VARIANTS}
