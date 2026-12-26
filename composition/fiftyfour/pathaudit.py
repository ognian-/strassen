"""Independent fixed points and raw-order stability incl. the noncanonical ties."""

import os
from itertools import combinations, product
from subprocess import check_output
from time import perf_counter

import numpy as np

from ..fiftythree._priority import assemble, prefixes
from ._prioritysets import (
    VARIANTS,
    Memory,
    build,
    catalog,
    rows,
    shortest,
    signatures,
    words,
)


def setup(data):
    G, B, _, _, _, K, _ = assemble()
    V = [v for b in B for v in b]
    index = {v: j for j, v in enumerate(V)}
    init = [(j, index[w]) for j, v in enumerate(V) for w in G[v] if j < index[w]]
    cross = [
        (index[a], index[b])
        for i, j in combinations(range(len(B)), 2)
        for a, b in product(B[i], B[j])
    ]
    edge = [(*t, f) for t, f in zip(cross, data["pairs"], strict=True)]
    assert len(init) == 6830
    return B, index, K, init, edge


def agendas(mode, B, index, K):
    paths = prefixes()
    z = sorted(p[1][0] for p in paths[0][1])
    flags = {
        "none": [[]],
        "seed": [[s] for s, _ in paths],
        "mid": [[m] for m in z],
        "recent": [[m, s] for s, _ in paths for m in z],
        "first": [[s, m] for s, _ in paths for m in z],
    }[mode]
    for order, flag in product(K, flags):
        # Apply the original marks literally, including 1.
        agenda = []
        for i in order:
            b = sorted(B[i], key=lambda v: v[0])
            for mark in reversed(flag):
                b.sort(key=lambda v, m=mark: v[0] != m)
            agenda.extend(index[v] for v in b)
        yield agenda[::-1]


def verify(data, M, base, exe):
    B, index, K, init, edge = base
    O = list(agendas(M.mode, B, index, K))
    assert len(O) == len(M.codes)
    P = shortest(M)
    d = max(map(len, P))
    slots = [M.codes.index(j) + 1 for j in range(len(M.E))]
    paths = [[slots[j] for j in p] + [0] * (d - len(p)) for p in P]
    w = (len(data["functions"]) + 7) // 8
    a = signatures(M.graphs)
    stable = a[M.T] == a[:, None]
    unique, start, inv = np.unique(a, return_index=True, return_inverse=True)
    assert np.array_equal(stable, stable[start[inv]])
    packed = np.packbits(stable[:, M.codes], axis=1, bitorder="little")
    new = np.zeros(len(a), np.uint16)
    new[start] = 1
    raw = b"".join(
        [
            words([len(a), len(O), w, d, len(init), len(edge)]),
            words(init),
            words(edge),
            words(O),
            words(paths),
            rows(M.graphs, w),
            packed.tobytes(),
            new.tobytes(),
        ]
    )
    s, p, t, l = map(
        int,
        check_output(
            [exe], input=raw, env={**os.environ, "OMP_NUM_THREADS": "6"}
        ).split(),
    )
    assert p == len(a) * len(edge) and t == len(unique) * len(O)
    assert l == int(stable[start][:, M.codes].sum())
    return {"sweeps": s, "edgeChecks": p, "stability": t, "fixed": l}


def run(times, inputs):
    result = {}
    data = catalog(inputs)
    base = setup(data)
    with build("joinflags") as join, build("pathvertices", ("-fopenmp",)) as exe:
        for mode in VARIANTS:
            start = perf_counter()
            result[mode] = verify(data, Memory(data, mode, join), base, exe)
            times[mode] = perf_counter() - start
    return result
