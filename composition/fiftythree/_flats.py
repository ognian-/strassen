"""Exact vanishing patterns of nonzero linear forms on the two row systems."""

from collections import defaultdict
from pathlib import Path
from subprocess import check_output

import numpy as np


def group(A):
    buckets = defaultdict(list)
    for i, r in enumerate(A):
        buckets[tuple(r)].append(i)
    return list(buckets.values())


def sweep(A, d, exe):
    G = group(A)
    path = Path(d) / "flat"
    rows = [" ".join(map(str, [len(v), *A[v[0]]])) for v in G]
    raw = check_output(
        [exe, path], input="\n".join([str(len(G)), *rows]) + "\n", text=True
    )
    hist = [list(map(int, l.split())) for l in raw.splitlines()]
    H = np.fromfile(path, dtype=np.uint64)
    assert len(hist) == 8 and sum(hist[-1]) == len(H)
    return G, hist, H


def make(d):
    exe = Path(d) / "flats"
    check_output(
        [
            "g++",
            "-O3",
            "-std=c++20",
            Path(__file__).with_name("flats.cpp"),
            "-lgmpxx",
            "-lgmp",
            "-o",
            exe,
        ]
    )
    return exe


def exposed(H, G, bank):
    # Number of selected rows vanishing for each maximal pattern.
    K = [len(set(g) & bank) for g in G]
    out = np.zeros(len(H), dtype=np.uint8)
    for k in range(max(K)):
        out += np.bitwise_count(
            H & np.uint64(sum(1 << j for j, t in enumerate(K) if t > k))
        )
    return out


def alive(M, G):
    return sum(1 << i for j, g in enumerate(G) if not M >> j & 1 for i in g)


def short(H, G, bank, r):
    n = len(bank)
    V = exposed(H, G, bank)
    return [alive(int(x), G) for x in H[V > n - r]]


def catalogue(S, obs, groups, hist, H):
    # A direction costing no rejected bank cannot help a proposed extra menu.
    mask = 0
    for b in obs:
        mask |= b
    union = {i for i in range(len(S)) if mask >> i & 1}
    selected = H[exposed(H, groups, union) >= 9]
    W = set()
    for b in obs:
        W.update(short(selected, groups, {i for i in union if b >> i & 1}, 3))
    return {
        "distinct": len(groups),
        "counts": list(map(sum, hist)),
        "hist": [[[i, t] for i, t in enumerate(row) if t] for row in hist],
        "selected": len(selected),
        "roles": len(union),
        "relevant": sorted(W),
    }
