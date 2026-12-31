"""Private clients on pairs. Simultaneous high-degree centres need four spare failures."""

from itertools import combinations

from .observations_deadlines import match


def prices(n, top, zero):
    # Recover site weights from prescribed neighbours of one shared top.
    common = set(top).intersection(*(set(z) for z in zero))
    assert len(common) == 1
    j = common.pop()
    p = [0] * n
    p[j] = 20
    p[next(i for i in top if i != j)] = 7
    for z in zero:
        a = next(i for i in z if i != j)
        assert not p[a]
        p[a] = 6
    return p, 26


def verify(n, sites, links):
    def failures(T):
        x = [sum(w[i] for i in T) - cap for w, cap in sites]
        labels = [i for i, y in enumerate(x) if y > 0]
        labels.extend(k + len(x) for k, (a, b) in enumerate(links) if x[a] + x[b] >= 0)
        return labels

    cells = [[] for _ in range(len(sites) + len(links))]
    unused = []
    for T in combinations(range(n), 2):
        tags = failures(T)
        assert len(tags) <= 1
        if tags:
            cells[tags[0]].append(T)
        else:
            unused.append(T)
    assert all(cells)
    return {
        "n": n,
        "vertices": len(sites),
        "degrees": [sum(t in e for e in links) for t in range(len(sites))],
        "extra": sum(len(x) - 1 for x in cells),
        "empty": len(unused),
        "cells": cells,
    }


def star(n, degree, h=3):
    low = n - h
    jobs = [
        ((i, j + h), tuple(sorted((j + h, (j + 1 + i) % low + h))))
        for i in range(h)
        for j in range(low)
        if (2 * i + 2 < low or (2 * i + 2 == low and 2 * j < low))
    ]
    assert degree <= len(jobs)
    sites = [([2] * h + [-2] * low, 0)]
    links = []
    for edge, T in jobs[:degree]:
        links.append((0, len(sites)))
        sites.append(prices(n, T, [edge]))
    return verify(n, sites, links)


def transpose(swap):
    # Vertex 1 was the leaf assigned to L0 L1 in the 21-star.
    sites = [
        ([2] * 3 + [-2] * 7, 0),
        prices(10, (3, 4), [(0, 3)] + [(3, k + 3) for k in swap]),
    ]
    links = [(0, 1)]
    for i in range(3):
        for j in range(7):
            if i == j == 0:
                continue
            edge = (i, j + 3)
            T = tuple(sorted((j + 3, (j + i + 1) % 7 + 3)))
            parent = int(T[0] == 3 and T[1] - 3 in swap)
            if parent:
                edge, T = T, edge
            links.append((parent, len(sites)))
            sites.append(prices(10, T, [edge]))
    return verify(10, sites, links)


def double(n, summary=False):
    assert n >= 16
    A = [(2 if i < 3 else -2 if i >= 6 or i == 3 else -4) for i in range(n)]
    B = [(2 if i in (3, 4, 5) else -2 if i >= 6 or i == 0 else -4) for i in range(n)]
    sites = [(A, 0), (B, 0)]
    links = [(0, 1)]

    def val(e, a):
        return sum(a[i] for i in e)

    cuts = [[(0, 8), (0, 12), (0, 15), (1, 15)], [(4, 11), (5, 6), (5, 12), (5, 13)]]
    avail = [
        e
        for e in combinations(range(16), 2)
        if val(e, A) <= 0 and val(e, B) <= 0 and e != (0, 3)
    ]
    edge = {
        e: s
        for s, v in enumerate([A, B])
        for e in avail
        if val(e, v) == 0 and e not in cuts[s]
    }
    assert len(edge) == 56
    domains = {
        e: [
            t
            for t in avail
            if t not in edge and val(t, sites[s][0]) < 0 and set(e) & set(t)
        ]
        for e, s in edge.items()
    }
    chosen = match(domains)
    assert chosen
    table = []
    for e, s in edge.items():
        t = chosen[e]
        links.append((s, len(sites)))
        sites.append(prices(n, t, [e]))
        table.append([s, e, t])
    for j in range(16, n):
        for i, k in enumerate([0, 1, 3, 4]):
            s = i // 2
            links.append((s, len(sites)))
            sites.append(prices(n, (6 + i, j), [(k, j)]))
    data = verify(n, sites, links)
    if summary:
        return [n, data["degrees"][:2], data["extra"], data["empty"]]
    data["matching"] = table
    return data


def run():
    cases = []
    for k in range(6):
        group = []
        for swap in combinations(range(2, 7), k):
            v = transpose(swap)
            group.append([swap, v["degrees"][:2], v["extra"], v["empty"]])
        cases.extend(group)
    return {
        "single": [star(9, 15), star(10, 21), star(13, 36, 4)],
        "rotated": cases,
        "full": transpose(tuple(range(2, 7))),
        "joint": double(16),
        "extended": [double(n, True) for n in range(16, 25)],
    }
