"""The registered crossing and two paid, directed returns on the physical graph."""

from dataclasses import dataclass
from functools import cache

import numpy as np
from scipy.sparse.csgraph import dijkstra

from ..fiftythree._service import instances
from .common import old

# Nonterminal indices in LIII site order. Always keep 3 -> 11 first.
OFFERS = (
    {"parallel": (4, 12), "apart": (18, 34), "series": (11, 9), "escape": (12, 4)},
    {"parallel": (2, 11), "apart": (4, 12), "series": (11, 0), "escape": (12, 4)},
)
FIRST = (3, 11)
N = 214
INF = 1000000


@dataclass
class Panel:
    mode: int
    edges: np.ndarray
    kind: np.ndarray
    seed: tuple
    prefix: tuple
    D: np.ndarray


def raw(g, kind, arcs=(), tick=1, one=False):
    # Weights in integer ticks, a zero entry means no edge.
    a = g * tick
    for (u, v), tau in arcs:
        assert g[u, v] == 0
        a[u, v] = tick + tau
    if one:
        a[kind == 2, :] = 0
        a[:, kind == 2] = 0
    d = dijkstra(a, directed=True, indices=np.arange(N))
    if one:
        d[kind[:N] == 2, :] = np.inf
    return np.where(np.isfinite(d), d, INF).astype(np.int32)


def physical(R, arcs=(), tick=1, one=False):
    D = raw(R.edges, R.kind, arcs, tick, one)
    return np.column_stack((D[:, :N], D[:, N:].min(axis=1)))


@cache
def panel(i):
    g, o, seed, x, y, c = instances()[0][i]
    terminals = o - seed
    V = sorted(set(g) - terminals) + sorted(terminals)
    idx = {v: j for j, v in enumerate(V)}
    assert (idx[y], idx[x]) == FIRST and len(V) == 287 and len(terminals) == 73
    h = old("tolls")[i]
    assert [(a, tuple(b), d) for a, b, d in h["sites"]] == V[:N]
    assert c == h["coupled"] == bool(i % 2)
    free = {a[1] for a in o}
    assert len({a[1] for a in V} - free) == 2 and x[1] in free and y[1] not in free
    kind = np.array([0 if a[1] == y[1] else 1 if a[1] in free else 2 for a in V])
    assert all(t == 1 for t in kind[N:])
    P = tuple(idx[a, tuple(b), d] for a, b, d in h["base"])
    assert P[-1] == idx[x] and V[P[0]] in seed and all(kind[v] == 1 for v in P)
    edges = np.zeros((len(V), len(V)), dtype=np.int32)
    for u in V[:N]:
        for v in g[u]:
            edges[idx[u], idx[v]] = 1
    assert np.array_equal(edges[:N, :N], edges[:N, :N].T)
    R = Panel(int(c), edges, kind, tuple(sorted(idx[z] for z in seed)), P, None)
    R.D = physical(R).astype(np.int16)
    assert 0 <= R.D.min() <= R.D.max() < 10
    assert min(R.D[z, idx[x]] for z in R.seed) + 1 == len(P)
    assert {v[1] for v in V[:N] if v[1] in free} == {x[1]}
    assert sum(kind[:N] == 0) == 72
    return R


def update(D, arc, tick=1, toll=0):
    a, b = arc
    return np.minimum(D, D[:, [a]] + D[b] + tick + toll)


def classes(R, arc):
    D = R.D
    a = update(D, FIRST)
    b = update(D, arc)
    both = update(a, arc)
    assert np.array_equal(both, update(b, FIRST))
    z = (D - a) + 2 * (D - b)
    z[(z == 0) & (D > both)] = 5
    z[(D - both) == 2] = 4
    assert D[arc] == D[FIRST] == 2 and both.min() >= 0 and z.max() <= 5
    return z.astype(np.uint8)


def roles(A):
    return [int(np.count_nonzero(A == i)) for i in range(6)]
