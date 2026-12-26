"""Column histories and exact connected components under one-instruction reorderings."""

from collections import Counter
from itertools import combinations

from . import _signed as s


def bits(x):
    while x:
        a = x & -x
        yield a
        x ^= a


def components(D, full):
    # At u record the class of each predecessor class extended by one letter.
    labels = {0: {}}
    counts = {0: [1]}
    squares = 0
    for v in D:
        if v == 0:
            continue
        parent = {}

        def root(p, parent=parent):
            while parent[p] != p:
                parent[p] = parent[parent[p]]
                p = parent[p]
            return p

        for e in D[v]:
            for i in range(len(counts[v ^ e])):
                parent[e, i] = (e, i)
        for e, f in combinations(D[v], 2):
            x, y = v ^ e, v ^ f
            if f not in D[x] or e not in D[y]:
                continue
            squares += 1
            for i in range(len(counts[x ^ f])):
                a = root((e, labels[x][f, i]))
                b = root((f, labels[y][e, i]))
                if a != b:
                    parent[max(a, b)] = min(a, b)
        table = {}
        C = Counter()
        for e, i in parent:
            t = table.setdefault(root((e, i)), len(table))
            C[t] += counts[v ^ e][i]
        labels[v] = {p: table[root(p)] for p in parent}
        counts[v] = [C[i] for i in range(len(C))]
    j = 0
    q = 1
    while q <= full:
        j = labels[2 * q - 1][q, j]
        q *= 2
    return counts[full], j, squares


def descent(D, full):
    # Count sinks when a feasible adjacent inversion is oriented toward
    # the original schedule. The last letter is the only required memory.
    F = {0: {0: 1}}
    for v in D:
        if v == 0:
            continue
        U = {}
        for e in D[v]:
            x = v ^ e
            U[e] = sum(
                q
                for f, q in F[x].items()
                if f < e or f not in D[v] or e not in D[v ^ f]
            )
        F[v] = U
    return sum(F[full].values())


def transition(h, d, n, x, y, z):
    a, b, u = s.label(n, x, y, z)
    side, add = s.sides((n, x, y, z))
    assert h.issuperset(side)
    assert not set(map(s.column, add)).intersection(map(s.column, h))
    C = d.copy()
    if n == 2:
        assert not C[a] and not C[b]
        C[u] += 1
    else:
        assert C[u] > 0
        C[u] -= 1
        if not C[u]:
            del C[u]
    return (h - set(side)) | set(add), C


def graph(W, slot, T, initial=False):
    k, H, D = slot
    assert all(t[0] == k for t in W)
    n = len(W)
    if k < len(T):
        want, give = s.sides(T[k])
        cols = set(map(s.column, give))
    else:
        want = give = ()
        cols = set()
    P = {}
    nexts = {}
    start = 0
    last = {}
    for i, w in enumerate(W):
        e = 1 << i
        P[e] = nexts[e] = 0
        for t in w[2:]:
            a = s.column(t)
            if a in last:
                j = last[a]
                P[e] |= j
                nexts[j] |= e
            last[a] = e
        if not P[e]:
            start |= e
    full = (1 << n) - 1
    A = {0: 1}
    legal = {0: []}
    degrees = Counter()
    blocked = Counter()
    peak = len(H)
    levels = {0: (start, set(H), Counter(D))}
    width = []
    for _i in range(n):
        U = {}
        width.append(len(levels))
        for x, (ready, h, d) in levels.items():
            present = h.issuperset(want)
            enabled = k < len(T) and present and not cols.intersection(map(s.column, h))
            peak = max(peak, len(h))
            degrees[ready.bit_count()] += 1
            for e in bits(ready):
                v = x | e
                q = W[e.bit_length() - 1][1:]
                A[v] = A.get(v, 0) + A[x]
                if v not in U:
                    a = ready ^ e
                    for j in bits(nexts[e]):
                        if not P[j] & ~v:
                            a |= j
                    U[v] = (a, *transition(h, d, *q))
                if x not in legal:
                    continue
                if enabled:
                    blocked["forced"] += 1
                    continue
                if q[0] == 2:
                    if k == len(T) or set(q[1:3]).intersection(want):
                        blocked["input"] += 1
                        continue
                    if initial and x == 0:
                        if not present or not set(map(s.column, q[1:3])).intersection(
                            cols
                        ):
                            blocked["start"] += 1
                            continue
                    elif present:
                        blocked["ready"] += 1
                        continue
                legal.setdefault(v, []).append(e)
        levels = U
    assert full in legal
    peak = max(peak, len(U[full][1]))
    live = {full}
    for v in reversed(legal):
        if v in live:
            live.update(v ^ e for e in legal[v])
    edges = {v: q for v, q in legal.items() if v in live}
    npaths = {0: 1}
    best = {0: (0, 0)}
    for v, q in edges.items():
        if not v:
            continue
        npaths[v] = sum(npaths[v ^ e] for e in q)
        best[v] = max(
            (best[v ^ e][0] + (v >> e.bit_length()).bit_count(), e) for e in q
        )
    path = []
    w = full
    while w:
        e = best[w][1]
        path.append(e.bit_length() - 1)
        w ^= e
    path.reverse()
    C, i, sq = components(edges, full)
    assert npaths[full] == sum(C)
    return {
        "date": k,
        "length": n,
        "ideals": len(A),
        "maximal_width": max(width),
        "choices": sorted(degrees.items()),
        "reachable": len(legal),
        "accepted": len(edges),
        "arcs": sum(map(len, edges.values())),
        "squares": sq,
        "all": hex(A[full]),
        "allowed": hex(npaths[full]),
        "classes": list(map(hex, C)),
        "index": i,
        "sinks": hex(descent(edges, full)),
        "exclusions": dict(blocked),
        "peak": peak,
        "distance": best[full][0],
        "furthest": path,
    }, edges
