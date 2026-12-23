"""Lower bounds from individual priorities, candidate relaxations and first-order fees."""

from itertools import combinations

from mpmath import iv as I

from ..fortythree.links import links, routes, word
from .common import past


def relax(G, perms, details=False, startmark=24):
    start = next(v for v in G if word(v) == (26, 0, 19, 20, startmark) and v[0] == 1)
    Q = [start]
    for v in Q:
        for w in sorted(G[v]):
            if word(w)[1::2] == (0, 20) and w not in Q:
                Q.append(w)
    assert len(Q) == 40
    base = [sum(1 << j for j, u in enumerate(Q) if u in G[v]) for v in Q]
    orders = sorted({tuple(x for x in p if x in word(start)) for p in perms})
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
        extra.append((u, v))
        ids = [j for j in range(5) if u[j] != v[j]]
        assert len(ids) == 2
        stock[tuple(ids + sorted(u[j] for j in ids))] += 1
    assert sum(stock.values()) == 181
    if details:
        return extra
    # Free inverse and unrestricted signed intermediate matrices.
    from sympy import Matrix

    def column(t):
        i, j, x, y = t
        return [
            (int(a == i) - int(a == j)) * (int(b == x) - int(b == y))
            for a in range(5)
            for b in word(start)
        ]

    A = Matrix([column(t) for t in sorted(stock)]).T
    V, P = A.rref()
    assert A[:, list(P)] * V[: len(P), :] == A
    return dict(
        stock=sorted(stock.items()),
        rank=len(P),
        basis=P,
        coefficients=[[str(t) for t in row] for row in V[: len(P), :].tolist()],
    )


def run(times, inputs):
    ext = past(43, "diameter")["extensions"]
    out = []
    graphs = []

    def visit(orig, seed, G, mode):
        if orig is None:
            out.append([relax(g, mode) for g in graphs[:2]])
        elif orig != seed:
            if mode:
                graphs.append(G)
            A, B = [routes(orig, x, G, ext) for x in (seed, orig - seed)]
            choices = []
            for a, b in zip(A, B):
                # Full envelope on the price interval. A slope is
                # the number of labels needing the four-site charge.
                bank = []
                for j, (_, _, paths, bills) in enumerate((a, b)):
                    for price, frontier, _ in bills:
                        for x, y, i in frontier:
                            _, v, w, path = paths[i]
                            slope = int(v == 15) + int(w == 15)
                            t = [j, x + y - slope * price, slope, i]
                            if t not in bank:
                                bank.append(t)
                lo, hi = a[-1][0][0], a[-1][-1][0]
                knots = {lo, hi}
                from fractions import Fraction as F

                for (u, c, h, i), (v, d, k, j) in combinations(bank, 2):
                    if h != k and lo < (x := F(d - c, h - k)) < hi:
                        knots.add(x)

                def fee(x, j):
                    return min(c + h * x for u, c, h, i in bank if u == j)

                choices.append(
                    [
                        a[0],
                        bank,
                        [[str(x), str(fee(x, 0) - fee(x, 1))] for x in sorted(knots)],
                    ]
                )
            out.append([mode, choices])

    old = I.dps
    try:
        I.dps = 48
        links.run(times, inputs, visit)
    finally:
        I.dps = old
    return out
