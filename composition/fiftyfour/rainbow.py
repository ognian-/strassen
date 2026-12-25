"""The first failed split. Subdivide by an equality gadget and keep every deletion essential."""

from collections import Counter
from itertools import product

from ..fortyseven.common import get
from ._anchors import catalogue, factors, graph, leaf, local


def test(n, E):
    adj = [set() for _ in range(n)]
    for i, j in E:
        adj[i].add(j)
        adj[j].add(i)
    c = {}

    def solve():
        if len(c) == n:
            return [c[i] for i in range(n)]
        avail = [
            ({c[i] for i in V if i in c}, len(V), j)
            for j, V in enumerate(adj)
            if j not in c
        ]
        seen, _, v = max(avail, key=lambda t: (len(t[0]), t[1], t[2]))
        for z in range(3):
            if z not in seen:
                c[v] = z
                good = solve()
                if good:
                    return good
                del c[v]
        return None

    return solve()


def vary(E, n, S):
    return [
        tuple(n if j == 2 and (x + y - 2 in S) else j for j in (x, y)) for x, y in E
    ]


def run(times, inputs):
    hist = Counter()
    for row in catalogue(inputs, 11):
        n, p, _, _, _, _, f, _, _, fail = row
        hist[n, p, "trials"] += f
        if fail:
            hist[n, p, "bad"] += 1
            hist[n, p, "cuts"] += len(fail)
            if n == 9 and p == 2 and hist[n, p, "bad"] == 1:
                base = row
    for (n, p, k), z in hist.items():
        assert k == "trials" or n >= 9
    G = graph(9, base[2])
    assert base[-1] == [(2, 200)]
    H = [(i, j) for i, j in G if 2 not in (i, j)]
    vertices = [i for i in range(9) if i != 2]
    A, B = [3, 6, 7], [4, 5, 8]
    L = Counter()
    for s in product(range(3), repeat=8):
        D = dict(zip(vertices, s))
        if all(D[x] != D[y] for x, y in H):
            L[len({D[x] for x in A}), len({D[x] for x in B})] += 1
    assert (2, 2) not in L
    z = list(factors(base))[2]
    count = [[t, leaf(t, 6, 0), local(t, *z)] for t in range(2, 14)]
    E = G[:]
    h = (3, 4)
    trials = []
    for n in range(9, 25, 3):
        F = vary(E, n, A)
        assert not test(n, E) and not test(n + 1, F)
        W = [test(n, E[:j] + E[j + 1 :]) for j in range(len(E))]
        assert all(W)
        trials.append([n, len(E), W if n == 9 else W[-1]])
        x, y = h
        E.remove(h)
        h = (n + 2, y)
        E.extend([(x, n), (x, n + 1), (n, n + 1), (n, n + 2), (n + 1, n + 2), h])
    actual = get("forests", inputs)["excess"]
    assert all(n > 9 for (n, p, r, d), c in actual)
    return {
        "types": sorted(hist.items()),
        "base": base,
        "graph": G,
        "colors": sorted(L.items()),
        "orders": count,
        "family": trials,
    }
