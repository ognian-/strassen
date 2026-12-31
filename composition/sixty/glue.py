"""Prices of overlapping charts on the LIX affine balls."""

import argparse
import json
from collections import Counter
from functools import reduce
from itertools import combinations, pairwise, permutations
from math import comb
from operator import xor
from pathlib import Path

from ..fiftynine.galleries import graph


def rank(rows):
    basis = {}
    for x in rows:
        while x:
            t = x.bit_length()
            if t not in basis:
                basis[t] = x
                break
            x ^= basis[t]
    return len(basis)


def population(r):
    # graph() builds the outer links in the next shell.
    ls, adj = graph(r + 1)
    n = sum(v[0] <= r for v in ls)
    adj = [a.intersection(range(n)) for a in adj[:n]]
    color = [v[1] % 3 for v in ls[:n]]
    edges = [(i, j) for i in range(n) for j in sorted(adj[i]) if j > i]
    faces = [(i, j, k) for i, j in edges for k in sorted(adj[i] & adj[j]) if k > j]
    idx = {e: t for t, e in enumerate(edges)}
    sides = [tuple(idx[p] for p in combinations(f, 2)) for f in faces]
    triangles = [sum(1 << p for p in row) for row in sides]
    assert all(len({color[i] for i in f}) == 3 for f in faces)
    assert rank(triangles) == len(triangles) == len(edges) - n + 1
    incident = [[] for _ in edges]
    for k, row in enumerate(sides):
        for p in row:
            incident[p].append(k)
    dual = [p for row in incident for p in combinations(row, 2)]
    squares = [triangles[i] ^ triangles[j] for i, j in dual]
    assert rank(squares) == len(triangles) - 1
    assert rank([*squares, triangles[0]]) == len(triangles)
    return adj, edges, faces, triangles, squares, color


def comps(adjacency, holes):
    m = len(adjacency)
    mask = (1 << m) - 1 - holes
    c = 0
    while mask:
        c += 1
        fringe = mask & -mask
        mask ^= fringe
        while fringe:
            b = fringe & -fringe
            fringe ^= b
            more = adjacency[b.bit_length() - 1] & mask
            fringe |= more
            mask ^= more
    return c


def boundary(r):
    adj, edges, faces, tri, sq, color = population(r)
    n = len(adj)
    adjacency = [sum(1 << j for j in a) for a in adj]
    sites = list(range(n))
    link = [sum(v in t for t in faces) - len(adj[v]) + 1 for v in sites]
    assert comps(adjacency, 0) == 1
    c1 = [comps(adjacency, 1 << v) for v in sites]
    assert set(c1) == {1}
    records = Counter()
    first = {}
    for v, w in combinations(sites, 2):
        joined = int(v in adj[w])
        shared = len(adj[v] & adj[w]) * joined
        c = comps(adjacency, (1 << v) + (1 << w))
        t = link[v] + link[w] + joined - shared + c - 1
        assert t >= 0
        key = (min(link[v], link[w]), max(link[v], link[w]), joined, shared, c, t)
        records[key] += 1
        first.setdefault(key, [v, w])
    return {
        "size": [n, len(edges), len(tri), len(sq)],
        "colors": color,
        "one": dict(sorted(Counter(link).items())),
        "pairs": [[*k, v, *first[k]] for k, v in sorted(records.items())],
    }


def edge(a, b):
    return min(a, b), max(a, b)


def chart(adj, punctures):
    def linear(row):
        while row:
            t = row.bit_length()
            if t not in basis:
                break
            row ^= basis[t]
        return row

    basis = {}
    holes = set(punctures)
    present = sorted(set(range(len(adj))) - holes)
    meet = {i: sorted(adj[i] - holes) for i in present}
    edges = [(i, j) for i in present for j in meet[i] if j > i]
    epos = {e: 1 << j for j, e in enumerate(edges)}

    def add(x):
        y = linear(x)
        if y:
            basis[y.bit_length()] = y
            return True
        return False

    count = 0
    for i, j in edges:
        for k in meet[j]:
            if k > j and k in adj[i]:
                assert add(epos[i, j] ^ epos[i, k] ^ epos[j, k])
                count += 1
    # Shortest path from every possible root. Retain all distinct reduced supports.
    best = []
    for start in present:
        path = {start: 0}
        queue = [start]
        for x in queue:
            for y in meet[x]:
                if y not in path:
                    path[y] = path[x] ^ epos[edge(x, y)]
                    queue.append(y)
            if len(path) == len(present):
                break
        for e, v in epos.items():
            i, j = e
            z = path[i] ^ v ^ path[j]
            if z:
                best.append(z)
    chosen = [
        z.bit_count()
        for z in sorted(set(best), key=lambda x: (x.bit_count(), x))
        if add(z)
    ]
    assert count + len(chosen) == len(edges) - len(present) + 1
    return chosen


def link_paths(adj, v, banned=None):
    points = adj[v] - {banned}

    def loops(path):
        x = path[0]
        if len(path) == 6:
            if x in adj[path[-1]] and path[1] < path[-1]:
                yield path
        else:
            for y in sorted(points & adj[path[-1]]):
                if y > x and y not in path:
                    yield from loops((*path, y))

    return [t for x in sorted(points) for t in loops((x,))]


def vector(path, idx):
    return sum(idx[edge(i, j)] for i, j in zip(path, path[1:] + path[:1]))


def circuit(cols, n):
    # Return n independent columns with a (different) candidate equal to their sum.
    import random

    rng = random.Random(60)
    pool = list(range(len(cols)))
    index = {x: i for i, x in enumerate(cols)}
    from functools import reduce
    from operator import xor

    for _ in range(500):
        u = rng.sample(pool, n)
        z = reduce(xor, (cols[i] for i in u))
        if z in index and rank(cols[i] for i in u) == n:
            return [*u, index[z]]
    return None


def fillings(edges, tri):
    # Right inverse for the triangle incidence rows, valid only on closed paths.
    basis = {}
    for i, x in enumerate(tri):
        b = 1 << i
        while x.bit_length() in basis:
            u, z = basis[x.bit_length()]
            x ^= u
            b ^= z
        assert x
        basis[x.bit_length()] = x, b
    codes = [0] * len(edges)
    for k, (x, b) in sorted(basis.items()):
        x ^= 1 << (k - 1)
        while x:
            t = x.bit_length() - 1
            x ^= 1 << t
            b ^= codes[t]
        codes[k - 1] = b
    return {e: c for e, c in zip(edges, codes, strict=True)}


def nomixed(adj, codes, faces, v, w, d):
    # All pairs of paths from a root to a common vertex, lengths <=d/2-1 and d/2.
    f = sum(1 << j for j, t in enumerate(faces) if v in t)
    g = sum(1 << j for j, t in enumerate(faces) if w in t)
    assert not (f & g)
    live = sorted(set(range(len(adj))) - {v, w})
    local = {
        i: [(j, codes[edge(i, j)] & (f | g)) for j in sorted(adj[i] - {v, w})]
        for i in live
    }
    # Every mixed walk traverses an edge with a first-coordinate charge.
    roots = {i for i in live if any(c & f for j, c in local[i] if j > i)}
    probes = 0
    for z in roots:
        seen = {z: {0}}
        fringe = [(z, 0)]
        for t in range(d // 2 - 1):
            more = []
            for i, a in fringe:
                for j, c in local[i]:
                    b = a ^ c
                    if j not in seen:
                        seen[j] = {b}
                    elif b in seen[j]:
                        continue
                    else:
                        seen[j].add(b)
                    more.append((j, b))
            fringe = more
        # Any walk of length at most d-1, attaching a stationary step if needed.
        for i, col in seen.items():
            for j, c in [(i, 0), *local[i]]:
                if j not in seen or j < i:
                    continue
                for a in col:
                    for b in seen[j]:
                        p = a ^ b ^ c
                        assert not (p & f and p & g), (z, i, j, a, b)
                        probes += 1
    return len(roots), probes


def combine_paths(adj, first, second):
    # A pair of cycles on opposite sides, spliced either across an edge or across the link of one point.
    common = set(first) & set(second)
    start = min(common)

    def variants(x):
        j = x.index(start)
        q = x[j:] + x[:j]
        return [q, (start, *reversed(q[1:]))]

    for a in variants(first):
        for b in variants(second):
            if len(common) == 2 and a[1] == b[1]:
                return a[1:] + a[:1] + tuple(reversed(b[2:]))
            if len(common) == 1 and b[1] in adj[a[-1]] and b[-1] in adj[a[1]]:
                return a[1:] + b[1:]
    return None


def insured_pair(adj, v, w, hx):
    common = adj[v] & adj[w]
    assert 1 <= len(common) <= 2
    for a, base in hx[v]:
        if not common.issubset(a):
            continue
        for b, other in hx[w]:
            if common.issubset(b) and (cycle := combine_paths(adj, a, b)):
                return [*base, *other, cycle]
    raise ValueError((v, w))


def neighbors(adj, idx, v, w):
    # Within link(v), remove w with its three spokes and connect each pair of endpoints by a shortest bypass.
    endpoints = sorted(adj[v] & adj[w])
    assert len(endpoints) == 3
    hexes = link_paths(adj, v, w)
    assert len(hexes) == 16
    cols = [vector(x, idx) for x in hexes]
    mid = sorted(
        {x for e in endpoints for i in adj[e] & adj[v] - {w} for x in adj[i] & adj[v]}
        - set(endpoints)
    )
    assert len(mid) == 4

    def path(i, j, p):
        (u,) = adj[i] & adj[p] & adj[v]
        (t,) = adj[j] & adj[p] & adj[v]
        return i, u, p, t, j

    for a, b, c in permutations(mid, 3):
        ways = [
            path(i, j, p) for (i, j), p in zip(combinations(endpoints, 2), (a, b, c))
        ]
        target = 0
        for q in ways:
            for i, j in pairwise(q):
                target ^= idx[edge(i, j)]
        for sub in combinations(range(len(hexes)), 6):
            if (
                reduce(xor, (cols[i] for i in sub)) == target
                and rank(cols[i] for i in sub) == 6
            ):
                return [hexes[i] for i in sub], ways
    raise ValueError((v, w))


def joint(adj, idx, v, w):
    a, left = neighbors(adj, idx, v, w)
    b, right = neighbors(adj, idx, w, v)
    return [*a, *b, *(x + tuple(reversed(y[1:-1])) for x, y in zip(left, right))]


def hexes(adj, idx, v):
    # For every hexagon, eight others whose sum is that hexagon.
    import random

    rng = random.Random(600 + v)
    cycles = link_paths(adj, v)
    assert len(cycles) == 28
    cols = [vector(q, idx) for q in cycles]
    lookup = {x: i for i, x in enumerate(cols)}
    known = {}
    for _ in range(5000):
        subset = rng.sample(range(28), 8)
        z = reduce(xor, (cols[i] for i in subset))
        if z in lookup and rank(cols[i] for i in subset) == 8:
            full = [*subset, lookup[z]]
            for i in full:
                known[i] = [cycles[j] for j in full if i != j]
        if len(known) == 28:
            return [(q, known[k]) for k, q in enumerate(cycles)]
    raise ValueError(v)


def check_install(adj, codes, faces, holes, installation, dimension):
    relevant = sum(1 << j for j, t in enumerate(faces) if set(t).intersection(holes))
    readings = []
    for q in installation:
        assert len(set(q)) == len(q) and set(holes).isdisjoint(q)
        edges = [edge(i, j) for i, j in zip(q, q[1:] + q[:1])]
        assert all(j in adj[i] for i, j in edges)
        readings.append(reduce(xor, (codes[e] for e in edges)) & relevant)
    assert (
        len(readings) == dimension + 1
        and rank(readings) == dimension
        and not reduce(xor, readings)
    )
    return sum(map(len, installation))


def install(r, full=True):
    a, e, f, t, _s, _c = population(r)
    idx = {q: 1 << i for i, q in enumerate(e)}
    codes = fillings(e, t)
    for k, row in enumerate(f):
        assert reduce(xor, (codes[p] for p in combinations(row, 2))) == 1 << k
    interior = [v for v in range(len(a)) if len(a[v]) == 14]
    hx = {v: hexes(a, idx, v) for v in interior}
    examples = {}
    groups = Counter()

    def verify(pair, h, family, dimension, price):
        assert check_install(a, codes, f, pair, h, dimension) == price
        groups[family] += 1
        examples.setdefault(family, [pair, h])

    for v in interior:
        assert chart(a, [v]) == [6] * 8
        q, base = hx[v][0]
        verify((v,), [*base, q], "one", 8, 54)
        for w in sorted(a[v] - set(interior)):
            h = link_paths(a, v, w)
            solution = circuit([vector(x, idx) for x in h], 6)
            verify((v, w), [h[i] for i in solution], "edge_out", 6, 42)
    for v, w in combinations(interior, 2):
        if w in a[v]:
            if full or "near" not in groups:
                assert chart(a, [v, w]) == [6] * 12 + [8] * 2
            verify((v, w), joint(a, idx, v, w), "near", 14, 96)
        else:
            name = "touch" if len(a[v] & a[w]) == 1 else "apart"
            if full or name not in groups:
                nomixed(a, codes, f, v, w, 10)
            verify((v, w), insured_pair(a, v, w, hx), name, 16, 106)
    return {"groups": groups, "examples": examples}


def uniform(m, h):
    # Mark the final site as zero to index the joint orbits.
    n = 1 << (m - 1)
    rows = []
    for group in combinations(range(m), h):
        pivot = 1 << group[-1]
        q = sum(1 << j for j in group)
        positions = {}
        for x in range(n):
            key = (x & q) ^ (q if x & pivot else 0)
            positions[key] = positions.get(key, 0) | (1 << x)
        rows += list(positions.values())

    def ternary():
        pivots = {}
        for row in rows:
            x = [(row >> i) & 1 for i in range(n)]
            for j in range(n):
                if x[j]:
                    if j not in pivots:
                        pivots[j] = [z * x[j] % 3 for z in x]
                        break
                    d = x[j]
                    x = [(z - d * t) % 3 for z, t in zip(x, pivots[j])]
        return len(pivots)

    small = sum(comb(m - 1, j) for j in range(h))
    high = comb(m - 1, h) if h % 2 == 0 else 0
    assert (rank(rows), ternary()) == (small, small + high)
    return [m, h, len(rows), small, high, n - small - high]


def comparison():
    labels = range(4)
    relations = [
        sum(1 << j for j, e in enumerate(combinations(labels, 2)) if set(e) <= set(t))
        for t in combinations(labels, 3)
    ]
    choices = {
        sum(((x & p).bit_count() % 2) << j for j, p in enumerate(relations))
        for x in range(64)
    }
    assert choices == {x for x in range(16) if x.bit_count() % 2 == 0}
    out = []
    for m in range(2, 7):
        states = list(range(1 << (m - 1)))
        mask = (1 << m) - 1
        for split in range(1, m):
            lifted = [
                (a ^ (((1 << split) - 1) * flip)) | (b << split)
                for a in range(1 << (split - 1))
                for b in range(1 << (m - split - 1))
                for flip in range(2)
            ]
            assert sorted(lifted) == states
        for j in range(m - 1):
            moved = [swapbit(x, j, j + 1) for x in states]
            assert sorted(x ^ mask if x >> (m - 1) else x for x in moved) == states
        out.append([m, len(states)])
    return {"tetrahedron": sorted(choices), "denominators": out}


def swapbit(x, i, j):
    return x ^ (((x >> i) ^ (x >> j)) & 1) * ((1 << i) | (1 << j))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    opt = parser.parse_args()
    data = {
        "uniform": [uniform(m, h) for m in range(2, 7) for h in range(1, m + 1)],
        "comparison": comparison(),
        "charts": [{**boundary(r), **install(r)} for r in (1, 2)],
    }
    opt.out.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main()
