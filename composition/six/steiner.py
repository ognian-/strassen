"""Exact small Walsh cores by Steiner trees on half-integral sign vectors."""

from collections import Counter
from functools import lru_cache
from heapq import heapify, heappop, heappush
from itertools import permutations


def normalize(n, x):
    return min(x, x ^ ((1 << n) - 1))


def supports(n):
    return [((1 << k) - 1) << i for k in (1, 2, 4) if k < n for i in range(0, n, k)]


def graph(n):
    edges = []
    for x in range(1 << (n - 1)):
        row = {}
        for s in supports(n):
            if (s & x) in (0, s):
                row[normalize(n, x ^ s)] = s
        edges.append(row)
    return edges


def automorphisms(n):
    if n == 1:
        return [(0,)]
    half = automorphisms(n // 2)
    return [
        p
        for a in half
        for b in half
        for c in [tuple(x + n // 2 for x in b)]
        for p in (a + c, c + a)
    ]


def permute(p, x):
    return normalize(len(p), sum(((x >> j) & 1) << i for i, j in enumerate(p)))


@lru_cache(None)
def classes(n):
    """Quotient by global signs, free output order, then by rooted tree automorphisms."""
    if n not in (4, 8):
        raise ValueError("four or eight leaves")
    rows = [sum(((i & j).bit_count() % 2) << j for j in range(n)) for i in range(n)]
    spaces = {}
    for p in permutations(range(n)):
        key = tuple(sorted(permute(p, x) for x in rows))
        spaces.setdefault(key, p)
    cosets = {}
    for space, p in spaces.items():
        for z in range(1 << (n - 1)):
            terminals = tuple(sorted(z ^ x for x in space))
            cosets.setdefault(terminals, (p, z))
    reps = []
    seen = set()
    for targets, (p, z) in cosets.items():
        if targets in seen:
            continue
        orbit = {tuple(sorted(permute(a, x) for x in targets)) for a in automorphisms(n)}
        if not orbit <= cosets.keys():
            raise ArithmeticError("lost image")
        seen.update(orbit)
        reps.append((targets, p, z, len(orbit)))
    return len(spaces), len(cosets), reps


def tree(edges, terminals, root=0):
    """Minimum edges connecting each terminal to the root, with traceback."""
    terminals = tuple(x for x in terminals if x != root)
    n = len(edges)
    if not terminals:
        return []
    dist = [None]
    parent = [None]
    for s in range(1, 1 << len(terminals)):
        ds = [n + 1] * n
        links = [None] * n
        if not s & (s - 1):
            ds[terminals[s.bit_length() - 1]] = 0
        else:
            t = (s - 1) & s
            while t:
                u = s ^ t
                if t < u:
                    for j, (a, b) in enumerate(zip(dist[t], dist[u])):
                        if a + b < ds[j]:
                            ds[j] = a + b
                            links[j] = (t, u)
                t = (t - 1) & s
        queue = [(d, x) for x, d in enumerate(ds) if d < n]
        heapify(queue)
        while queue:
            d, x = heappop(queue)
            if d != ds[x]:
                continue
            for y in edges[x]:
                if d + 1 < ds[y]:
                    ds[y] = d + 1
                    links[y] = x
                    heappush(queue, (d + 1, y))
        dist.append(ds)
        parent.append(links)
    result = []

    def visit(s, x):
        item = parent[s][x]
        if isinstance(item, tuple):
            for t in item:
                visit(t, x)
        elif item is not None:
            result.append((x, item, edges[x][item]))
            visit(s, item)

    visit(len(parent) - 1, root)
    if len(result) != dist[-1][root] or len({y for _, y, _ in result}) != len(result):
        raise ArithmeticError("bad traceback")
    return result


@lru_cache(None)
def search(n):
    spaces, cosets, reps = classes(n)
    edges = graph(n)
    prices = Counter()
    best = None
    for terminals, p, z, size in reps:
        moves = tree(edges, terminals)
        price = n - 1 + len(moves)
        prices[price] += size
        if best is None or price < best["additions"]:
            best = dict(order=p, center=z, additions=price, moves=moves, terminals=terminals)
    return dict(spaces=spaces, cosets=cosets, orbits=len(reps), prices=prices, best=best)
