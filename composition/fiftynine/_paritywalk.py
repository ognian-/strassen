"""Finite-state ranks of the three parity probes on arbitrary binary paths."""

from collections import Counter
from functools import lru_cache

L = ((3, 12, 0, 3), (4, 0, 9, 3), (7, 15, 10, 0), (4, 12, 7, 11))


@lru_cache(None)
def image(n, A, x):
    return sum(((x & v).bit_count() % 2) << j for j, v in enumerate(A[:n]))


@lru_cache(None)
def block(r, c):
    words = [u + (v << 4) for u in range(1 << c) for v in range(1 << c)]
    A = {}
    for x in words:
        y = 0
        for i in range(2):
            for j in range(2):
                y ^= image(r, L[2 * i + j], (x >> (4 * j)) & 15) << (4 * i)
        A[x] = y
    return A, frozenset(A.values())


@lru_cache(None)
def step(r, c, K, e):
    A, U = block(r, c)
    i, j, s = e // 8, (e // 4) & 1, e % 4
    V = frozenset(image(r, L[s], (x >> (4 * j)) & 15) << (4 * i) for x in K)
    rank = (len(U).bit_length() - 1) + len(V).bit_length() - len(U & V).bit_length()
    return tuple(x for x, y in A.items() if y in V), rank


def run():
    dims = [(3, 4), (4, 3), (3, 3)] * 2
    first = [step(r, c, (0,), 0) for r, c in dims]
    start = tuple(s[0] for s in first)
    nodes = [start]
    edges = []
    for K in nodes:
        row = []
        for e in range(16):
            parts = [
                step(r, c, k, e ^ (5 if j < 3 else 10))
                for j, (k, (r, c)) in enumerate(zip(K, dims))
            ]
            h = tuple(p[0] for p in parts)
            if h not in nodes:
                nodes.append(h)
            a, b, c, d, f, g = (p[1] for p in parts)
            row.append([nodes.index(h), a + b - c, d + f - g])
        edges.append(row)
    states = Counter({(0, 0): 1})
    n = []
    for i in range(12):
        W = Counter()
        for (u, p), v in states.items():
            for j, a, b in edges[u]:
                W[j, p ^ ((a + b) & 1)] += v
        states = W
        assert sum(states.values()) == 16 ** (i + 1)
        n.append(sum(v for (u, p), v in states.items() if p))
    assert edges[0][1][1:] == [7, 8]
    return {"graph": edges, "odd": n, "states": len(nodes)}
