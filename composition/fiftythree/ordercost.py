"""Prices by closure, contextual state and legal prefixes of each edited slot."""

import json
from collections import Counter
from math import comb, prod

from ._priority import assemble, prices
from .orders import features, first


def merge(row, key, c, n, g, h, p, N, M):
    if key in row:
        v, x, y, z, t, U, W = row[key]
        N += U
        M += W
        if v < c:
            c, n, g, h, p = v, x, y, z, t
        elif v == c:
            n += x
            g += y
            h += z
            p = min(t, p)
    row[key] = c, n, g, h, p, N, M


def unmarked(C, empty):
    E, D = prices()
    _, _, _, _, P, _, sig = assemble()
    V = {(empty, empty): (0, 1, 1, 1, (), 1, 1)}
    counts = Counter(sig)
    for k, row in enumerate(E):
        U = {}
        for i, col in enumerate(D):
            d, f = col[k]
            w = row[f][1]
            j = sum(h for v, (_, h) in zip(sig, row, strict=True) if v == i)
            a = C[i]
            b = C[54 + i]
            for (p, q), (c, n, g, h, r, N, M) in V.items():
                merge(
                    U,
                    (a & p, b & q),
                    c + d,
                    n,
                    g * w,
                    h * w * comb(c + d, d),
                    r + (f,),
                    N * counts[i],
                    M * j,
                )
        V = U
        assert sum(t[-2] for t in V.values()) == len(P) ** (k + 1)
    assert sum(t[-1] for t in V.values()) == prod(sum(n for c, n in row) for row in E)
    return V


def pack(graphs, labels, base):
    # Physical prefixes are chosen independently. The shortest edit words
    # are either grouped by slot or interleaved, preserving every slot.
    rows = {}
    for (a, b), t in base.items():
        c, n, g, h, p, N, M = t
        for u, w, j in [(a, 1, 0), (b, 1, 1), (a & b, 510, 2)][:labels]:
            merge(rows, first(u), c, n * w, g * w, h * w, (j, p), N * w, M * w)
    assert sum(t[-2] for t in rows.values()) == (120 if labels == 1 else 240) ** 9
    byCost = Counter()
    for t in rows.values():
        byCost[t[0]] += 1
    zero = [i for i, t in rows.items() if not t[0]]
    assert len(zero) == 1
    bills = [sum(t[i] for t in rows.values()) for i in [1, 2, 3, 5, 6]]
    reach = max(byCost)
    maxima = sorted(i for i, t in rows.items() if t[0] == reach)
    witnesses = []
    for i in [zero[0], maxima[0]]:
        c, n, g, h, p, N, M = rows[i]
        witnesses.append([i, graphs[i][0], c, p])
    return {
        "graphs": len(rows),
        "costs": sorted(byCost.items()),
        "bills": bills,
        "many": maxima,
        "examples": witnesses,
        "table": sorted([i, *t[:4], *t[-2:]] for i, t in rows.items()),
    }


def edits(p, q):
    swaps = []
    u = list(p)
    for i, x in enumerate(q):
        j = u.index(x)
        while j > i:
            swaps.append(j - 1)
            u[j - 1], u[j] = u[j], u[j - 1]
            j -= 1
    assert tuple(u) == q
    return swaps


def run(times, inputs):
    z = json.loads((inputs / "orders.json").read_text())
    rows = z["classes"]
    _, _, W, L, P, K, Y = assemble()
    C = features(rows, 108)
    empty = (1 << len(rows)) - 1
    V = unmarked(C, empty)
    assert len(V) == 821
    plain, marked = [pack(rows, n, V) for n in (1, 3)]
    difference = min((t, a, b) for (a, b), t in V.items() if first(a) != first(b))
    (d, _n, _g, _h, L1, _, _), a, b = difference
    r = [P[i] for i in L1]
    path = [edits(p, q) for p, q in zip(L, r, strict=True)]
    assert sum(map(len, path)) == d
    dist = [max(p.index(19) - min(p.index(0), p.index(26)), 0) for p in L]
    assert list(map(len, path)) == dist
    total = sum(t[-2] for (i, j), t in V.items() if first(i) != first(j))
    assert total == 40**9
    assert plain["graphs"] == 692 and marked["graphs"] == 978
    assert set(plain["many"]) <= set(range(len(rows)))
    # Each raw membership bit is indispensable under a coordinate deletion.
    separation = []
    for i, u in enumerate(C):
        j = next(j for j, v in enumerate(C) if first(u & v) != first(v))
        assert rows[first(C[j])][0] > rows[first(C[j] & u)][0]
        separation.append(j)
    _, A, B, f, _, _, _ = z["marked"]["split"]

    def meet(L):
        h = empty
        for q in L:
            h &= C[q]
        return h

    assert meet(A) != meet(B) and first(meet(A)) == first(meet(B))
    split = [
        [v, [P[Y.index(j % 54)] for j in v], 41041 - rows[first(meet(v))][0]]
        for v in [A, B, A + [f], B + [f]]
    ]
    return {
        "plain": plain,
        "marked": marked,
        "initial": L,
        "shift": r,
        "edits": path,
        "cost": d,
        "prefixChoices": 18**9,
        "changed": [first(v) for v in (a, b, a & b)],
        "separation": separation,
        "split": split,
        "affected": total,
        "alphabet": K,
        "words": W,
        "raw": Y,
    }
