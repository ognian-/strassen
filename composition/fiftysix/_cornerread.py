"""Rebuild the archived service directly from its permitted physical moves."""

from functools import cache
from itertools import permutations

import numpy as np

from ..fiftyfour._licenses import FIRST, N, Panel, physical
from ..fiftyfour.common import past


def vertex(row):
    x, v, k = row
    return x, tuple(v), k


@cache
def graph(mode):
    # Physical sites and the old delivery labels. Use only the damaged corner.
    record = past(53, "tolls")[mode]
    raw = past(37, "links")["logs"][0][0][0][1]
    obs = {(s, tuple(p), d) for s, p, z in raw for d in z}
    sites = [vertex(x) for x in record["sites"]]
    seed = obs.intersection(sites)
    V = sites + sorted(obs - seed)
    assert len(seed) == 2 and len(V) == 287 and len(sites) == N
    orders = {v[1] for v in obs}
    assert sorted(sites) == sites and set(sites).issuperset(seed)
    P = tuple(V.index(vertex(x)) for x in record["base"])
    assert P[-1] == FIRST[1] and V[P[0]] in seed and record["coupled"] == bool(mode)
    index = {k: i for i, k in enumerate(V)}
    M = np.zeros((len(V), len(V)), dtype=np.int32)
    for i, (a, p, d) in enumerate(sites):

        def place(label, key, date, i=i):
            if (label, key, date) in index:
                M[i, index[label, key, date]] = 1

        for b in sorted({v[0] for v in V} - {a}):
            for r in range(d - mode, d + mode + 1):
                place(b, p, r)
        for t in (d - 1, d + 1):
            place(a, p, t)
        for j in range(len(p) - 1):
            if mode or j + 1 != d:
                q = p[:j] + (p[j + 1], p[j]) + p[j + 2 :]
                for r in range(d - mode, d + mode + 1):
                    place(a, q, r)
    assert (
        np.array_equal(M[:N, :N], M[:N, :N].T)
        and not M[FIRST]
        and np.all(M[P[:-1], P[1:]])
    )
    kind = np.array([0 if x[1] == V[3][1] else 1 if x[1] in orders else 2 for x in V])
    R = Panel(mode, M, kind, tuple(sorted(index[x] for x in seed)), P, None)
    R.D = physical(R).astype(np.int16)
    return R, V


@cache
def alphabets():
    R, V = graph(1)
    words = sorted({p[:d] + (0,) + p[d:] for _, p, d in V})
    raw = sorted(permutations(words[0]))
    assert len(words) == 16 and len(raw) == 120
    orders = [
        tuple(sorted(range(16), key=lambda j, p=p: tuple(p.index(k) for k in words[j])))
        for p in raw
    ]
    indices = [sorted(set(orders)).index(k) for k in orders]
    assert len(set(indices)) == 54
    old = past(55, "namepaths")["families"]["none"]["named"][0]["path"]
    active = []
    for i, o, _, _, _, path, _ in old:
        assert indices[i] == o
        w = list(raw[i])
        for j in reversed(path):
            w[j], w[j + 1] = w[j + 1], w[j]
        active.append(tuple(w))
    assert len(set(active)) == 9 and active == sorted(active)
    arrivals = [
        (V[x][0], V[y][0])
        for x in R.seed
        for y in range(N)
        if R.kind[y] == 1 and R.edges[x, y] and R.edges[y, 11]
    ]
    assert len(set(arrivals)) == len(arrivals) == 36
    return raw, indices, active, arrivals
