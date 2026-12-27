"""Bill the full observation and measure the failures of reusing physical masks."""

import json
from collections import Counter

from ._compass import BOARDS
from ._fieldprice import lookup
from ._tuplereads import census


def change(x, m, forward):
    # A relabelling of all 32 names. Use the inverse when reading transported tests.
    y = 0
    for j in range(m):
        z = x >> (5 * j) & 31
        v = (17 * z + 3) % 32 if forward else 17 * (z - 3) % 32
        y |= v << (5 * j)
    return y


def errors(L, M):
    clashes = miss = 0
    for t, F in L:
        if len(F) < 2:
            continue
        groups = Counter(x & M for x in F)
        clashes += sum(n * (n - 1) // 2 for n in groups.values())
        miss += len(groups) < len(F)
    return miss, clashes


def run(times, inputs):
    S = json.loads((inputs / "tuplepolicy.json").read_text())["shared"]
    _, frames, _ = census()
    result = []
    transfers = []
    controls = 0
    for g, L in sorted(frames.items()):
        b, o, t, m = g
        result.append([*g, lookup(b, o, m, L)])
    for k, o, m, a in S:
        L = frames[k, o, 0, m]
        for M in a["ties"]:
            for t, F in L:
                U = [change(x, m, True) for x in F]
                V = [change(y, m, False) for y in U]
                assert V == list(F) and len({u & M for u in V}) == len(F)
                controls += len(F)
            for b in BOARDS:
                miss, clashes = errors(frames[b, o, 0, m], M)
                assert k != b or not clashes
                transfers.append([k, b, o, m, M, miss, clashes])
    w = max(transfers, key=lambda z: z[-1])
    return {
        "columns": "board measurement legality remaining totals(words joint huffman direct sequential fibre families joint_ties sequential_ties direct_ties)",
        "cells": result,
        "transported_lookups": controls,
        "reuse_columns": "source target measurement remaining mask affected_fibres colliding_pairs",
        "most": w,
        "reuse": transfers,
    }
