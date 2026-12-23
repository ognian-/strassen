"""Lower bounds from individual priorities, candidate relaxations and first-order fees."""

from itertools import combinations, pairwise

from mpmath import iv as I

from ..fortythree.links import links, routes, word
from .common import past


def relax(G, perms, flip=False, startmark=24, *, physical=False):
    start = next(v for v in G if word(v) == (26, 0, 19, 20, startmark) and v[0] == 1)
    Q = [start]
    for v in Q:
        for w in sorted(G[v]):
            if word(w)[1::2] == (0, 20) and w not in Q:
                Q.append(w)
    assert len(Q) == 40
    base = [sum(1 << j for j, u in enumerate(Q) if u in G[v]) for v in Q]
    orders = sorted({tuple(x for x in p if x in word(start)) for p in perms})
    for edit in flip if isinstance(flip, list) else ([flip] if flip else []):
        k, i = edit
        row = list(orders[k])
        row[i], row[i + 1] = row[i + 1], row[i]
        orders[k] = tuple(row)
    masks = [[0] * 40 for _ in Q]
    for k, p in enumerate(orders):
        ranks = [(tuple(p.index(x) for x in word(v)), v[0]) for v in Q]
        for i in range(40):
            for j in range(40):
                if ranks[i] < ranks[j]:
                    masks[i][j] |= 1 << k
    missing = [(a, b) for a, b in combinations(range(40), 2) if not base[a] >> b & 1]

    def close(removed):
        H = base.copy()
        left = missing[:]
        while True:
            new = []
            for a, b in left:
                w = H[a] & H[b]
                while w:
                    j = (w & -w).bit_length() - 1
                    if masks[a][j] & masks[b][j] & ~removed:
                        break
                    w &= w - 1
                if w:
                    H[a] |= 1 << b
                    H[b] |= 1 << a
                else:
                    new.append((a, b))
            if len(new) == len(left):
                return H
            left = new

    removed = 508
    H = close(removed)
    from collections import Counter

    stock = Counter()
    extra = []
    for a, b in combinations(range(40), 2):
        for j in range(40):
            if (H[a] & H[b]) >> j & 1 and masks[a][j] & masks[b][j] & ~removed:
                assert H[a] >> b & 1
        if not (H[a] & ~base[a]) >> b & 1:
            continue
        u, v = word(Q[a]), word(Q[b])
        extra.append((Q[a], Q[b]) if physical else (u, v))
        ids = [j for j in range(5) if u[j] != v[j]]
        if len(ids) != 2:
            continue
        stock[tuple(ids + sorted(u[j] for j in ids))] += 1
    return extra, len(orders)


def placements(G, perms):
    A, n = relax(G, perms)

    def change(k, i):
        B, _ = relax(G, perms, (k, i))
        return len(set(A) ^ set(B)), k, i, B

    delta, k, i, B = max(
        change(k, i) for k in range(n) if not 508 >> k & 1 for i in range(4)
    )
    p, q = len(set(A) - set(B)), len(set(B) - set(A))
    rows = []
    # Two service points, new demands can be served remotely for unit travel.
    for cap in (16, 32, 64, 128, 181, 362):
        for setup in (0, 3, 20):

            def bill(a, *, cap=cap, setup=setup):
                b = p + q - a
                copies = (a + cap - 1) // cap + (b + cap - 1) // cap
                return [copies + setup * ((a > 0) + (b > 0)) + abs(p - a), a, b, copies]

            rows.append([cap, setup, min(map(bill, range(p + q + 1)))])
    return [len(A), len(B), p, q, rows, [delta, k, i]]


def run(times, inputs):
    ext = past(43, "diameter")["extensions"]
    out = []
    graphs = []

    def visit(orig, seed, G, mode):
        if orig is None:
            out.extend(placements(g, mode) for g in graphs[:2])
        elif orig != seed:
            if mode:
                graphs.append(G)
            A, B = [routes(orig, t, G, ext) for t in (seed, orig - seed)]
            rows = []
            for (lim, _, P, U), (_, _, Q, V) in zip(A, B):
                assert len({r[0] for r in P}) == len({r[0] for r in Q}) == 1
                a, b = P[0][0], Q[0][0]
                # Approach from a different branch via a shortest path of
                # adjacent transpositions. The original branch is still sealed.
                diff = sum(b.index(x) > b.index(y) for x, y in combinations(a, 2))
                assert diff == 1
                path = Q[0][-1][::-1]
                assert (
                    path[0] in seed
                    and path[-1] in orig - seed
                    and all(y in G[x] for x, y in pairwise(path))
                )
                # Physical approach to b is an external redirect. A
                # reversed internal path alone still buys the forbidden a.
                assert next(x[1] for x in path if x[1] not in {t[1] for t in orig}) == a
                # Service depends solely on the two masks, with the
                # same price for the four-point mask in both directions.
                masks = sorted([u, v] for f, u, v, path in P)
                assert masks == sorted([u, v] for f, u, v, path in Q)

                # Join the start to the first occurrence of b. The old
                # graph cannot reach b first within the allowed limit.
                h = next(j for j, x in enumerate(path) if x[1] == b)
                link = path[0], path[h]
                assert link[1] not in G[link[0]]
                for x, y in (link, link[::-1]):
                    G[x].add(y)
                try:
                    _, _, bank, prices = routes(orig, seed, G, ext)[lim - 2]
                    options = [
                        (x + 2 * y, i) for x, y, i in prices[0][1] if bank[i][0] == b
                    ]
                    witnesses = [q for q in bank if q[0] == b]
                    assert witnesses
                    rows.append([lim, link, witnesses[0], min(options, default=None)])
                finally:
                    for x, y in (link, link[::-1]):
                        G[x].remove(y)
            out.append([mode, rows])

    old = I.dps
    try:
        I.dps = 48
        links.run(times, inputs, visit)
    finally:
        I.dps = old
    return out
