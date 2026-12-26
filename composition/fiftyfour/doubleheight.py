"""Reach every four-type target at height two. Exits carry their predecessor."""

from collections import Counter

import numpy as np

from ..fortyseven.common import get
from ._paired import canonical, groups
from .fourbases import adjugate, distances, enumerate_columns, graph, normalized
from .fourcolumns import C, setup


def inverses(U):
    d, V = adjugate(U)
    assert np.all(abs(d) == 1)
    return d[:, None, None] * V


def admissible(W, B, U, V):
    return (abs(W @ U).max(axis=(1, 2)) <= 2) & (abs(V @ B).max(axis=(1, 2)) <= 2)


def space():
    A, _d, _U, _m, g, ids = enumerate_columns()
    T = normalized(A[g])
    V = inverses(T)
    keys, home, edges, exits = graph(T, ids)
    ee = np.array([row[0] for rows in exits.values() for row in rows])
    vv = inverses(ee)
    prev = np.array([row[1] for rows in exits.values() for row in rows])
    bins = np.array([i for i, L in exits.items() for row in L])
    assert max(np.max(abs(ee)), np.max(abs(vv))) <= 2
    return T, V, keys, home, edges, ee, vv, prev, bins


def check(E, X, Y, S, small):
    T, V, keys, home, edges, ee, vv, prev, bins = S
    phases = []
    out = None
    for s, W, B in setup(E, X, Y):
        if s != 15:
            for i, j in [(0, 1), (1, 0)]:
                signs = [
                    z
                    for z in (-1, 1)
                    if max(abs(W[:, i] + z * W[:, j]).max(), abs(B[j] - z * B[i]).max())
                    <= 2
                ]
                if not signs:
                    return None
                phases.append(signs[0])
        else:
            if small:
                # Each of these forms adds at most two signed coefficients.
                assert max(abs(W).sum(axis=1).max(), abs(B).sum(axis=0).max()) <= 2
                reachable = np.ones(len(T), dtype=bool)
            else:
                H = distances(home, edges, admissible(W, B, T, V))
                reachable = np.zeros(len(T), dtype=bool)
                reachable[list(H)] = True
            if len(set(keys[reachable])) != 832:
                return None
            ok = admissible(W, B, ee, vv) & reachable[prev]
            take = [np.flatnonzero(ok & (bins == idx)) for idx in sorted(set(bins))]
            if any(not len(t) for t in take):
                return None
            out = [int(reachable.sum()), [int(t[0]) for t in take]]
    assert len(phases) == 16
    return [*out, phases]


def run(times, inputs):
    S = space()
    T, _V, _keys, home, edges, ee, vv, _prev, bins = S
    F = get("fourbases", inputs)
    assert len(distances(home, edges, [True] * len(edges))) == len(T)
    E = canonical(C)
    assert sum(len(k) == 1 for k in groups(E).values()) == 4
    records = {}
    for k, (i, e, x, y) in enumerate(F["frames"]):
        if not e or i in records:
            continue
        row = check(E, np.array(x), np.array(y), S, True)
        assert row
        records[i] = [0, k, *row]
    tried = Counter()
    for k, (x, y) in enumerate(zip(ee, vv, strict=True)):
        i = int(bins[k])
        if i not in records:
            tried[i] += 1
            row = check(E, x.T, y.T, S, False)
            if row:
                records[i] = [1, k, *row]
    assert set(records) == set(range(840))
    return {"trials": sorted(tried.items()), "rows": [records[i] for i in range(840)]}
