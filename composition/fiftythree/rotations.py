"""Seam renewal for integer tariffs and an unbounded fractional-price example."""

from collections import Counter
from fractions import Fraction
from itertools import pairwise, product

from ..fortyfive.rotations import run as boards
from ._wrap import check_costs, finish, graph, transfer
from .common import old


def charge(G, x):
    def bill(b):
        if b == 0:
            return min(a for u, a in G) + x[0]
        return min(a + max(x[b], 11 + u + x[b - 1]) for u, a in G)

    return tuple(map(bill, range(len(x))))


def evolution(rows, b=3):
    links, last = rows
    rate = sum(min(a for j, a in G) for G in links)
    D = [11 + min(j for j, a in G if a == min(t for u, t in G)) for G in links]
    m = max(D)
    trans = [
        max(1, (j + int(m > 11 and D[-1] == m) + D.count(m) - 1) // D.count(m))
        for j in range(b + 1)
    ]
    x = (0,) * (b + 1)
    first = []
    prev = None
    for h in range(1, max(trans) + 2):
        x = charge(last if h == 1 else links[-1], x)
        for link in reversed(links[:-1]):
            x = charge(link, x)
        v = [z - h * rate for z in x]
        data = sorted((D * h)[:-1] + [11], reverse=True)
        assert [x[j] - x[0] for j in range(b + 1)] == [
            sum(data[:j]) for j in range(b + 1)
        ]
        if h > 1:
            assert all(t <= p for t, p in zip(prev, v))
            assert [p == t for t, p in zip(prev, v)] == [h - 1 >= j for j in trans]
        else:
            first = v
        prev = v
    return rate, D, trans, first, prev


def slow(board, P):
    # Narrow the margin continuously with rent one and a fixed terminal pair.
    k = max(i for i, x in enumerate(P) if x)
    ans = []
    for n in [1, 2, 3, 4, 5, 8, 16, 31, 64, 127, 256, 1024]:
        q = 8 - k + Fraction(1, n)
        prices = (q,) + (4,) * 7
        z = finish(board, P, prices, 1)
        G = check_costs(z, P, prices, 1, q)
        L = transfer(z, None)
        assert charge(L, (0, 0))[1] - min(a for u, a in L) == 11
        x = 11
        table = []
        while x < 13:
            v, w = charge(G, (0, x))
            assert w - v > x and w - v <= 13 and len(table) < 2 * n
            x = w - v
            table.append(x)
        assert len(table) == 3 * n // 2 and charge(G, (0, 13))[1] - v == 13
        ans.append(
            (n, str(q), len(table) + 1, str(table[0]), str(table[-2] if n > 1 else 11))
        )
    return ans


def run(times, inputs):
    T = []

    def record(*t):
        T.append(t)
        return [0, 0, 0]

    catalog = boards(times, inputs, solver=record)
    assert len(catalog) == 144
    prior = old("rotations")
    out = []
    controls = []
    for start in range(0, len(T), 18):
        A, B, K, _r, c = T[start]
        D, n = graph(B[0], B[1], K)
        shapes = []
        for i in range(3):
            X, Y, P, _, _ = T[start + i * 6]
            assert P == K
            p = tuple(B.index(h) for h in Y)
            assert all(
                y in (0, 1) and X[j] == A[y] and Y[j] == B[y] for j, y in enumerate(p)
            )
            shapes.append(p)
        prices = [T[start][4], T[start + 3][4], (2, 7, 2, 7, 7, 2, 7, 2)]
        if start == 0:
            controls = slow(D, shapes[0])
        rents = []
        for rent in (0, 1, 2):
            R = {}
            reduced = []
            for i, (p, c) in enumerate(product(shapes, prices)):
                t = finish(D, p, c, rent)
                R[i] = [
                    t,
                    transfer(t, None),
                    [check_costs(t, p, c, rent, s[0]) for s in prices],
                ]
                for cap in range(3):
                    t = finish(D, p, c, rent, cap)
                    G = check_costs(t, p, c, rent, c[0], cap)
                    reduced.append(
                        (
                            i,
                            cap,
                            min(a for u, a in G),
                            min(a for u, a in G if not u),
                            min(11 + u for u, a in G if a == min(z for v, z in G)),
                        )
                    )

            def panel(ids, R=R):
                G = [R[i][2][j % 3] for i, j in zip(ids, ids[1:] + ids[:1])]
                return evolution((G, R[ids[-1]][1]))

            def local(i, start=start, rent=rent, B=B, shapes=shapes, prices=prices):
                t = T[start + i + rent]
                j = 3 * (i // 6) + i % 6 // 3
                assert (tuple(B.index(h) for h in t[1]), t[-2], t[-1]) == (
                    shapes[j // 3],
                    rent,
                    prices[j % 3],
                )
                return j

            L = []
            for i in range(0, 18, 3):
                for l, k in enumerate([i, (i + 6) % 18, i // 6 * 6 + (i + 3) % 6]):
                    ids = (local(i), local(k))
                    a, b, h, f, v = panel(ids)
                    size, t, fee, _seq, w, s = prior[start + i + rent][l]
                    assert [size, t, fee, w, s] == [len(D[0, 0]), h[0], max(b), h[2], a]
                    L.append([ids, a, b, h, f, v])
            triples = Counter()
            example = {}
            for key in product(range(9), repeat=3):
                a, b, h, f, v = panel(key)
                k = (
                    tuple(b),
                    tuple(h),
                    sum(j % 3 != i % 3 for j, i in pairwise(key)),
                    len({x % 3 for x in key}),
                )
                triples[k] += 1
                example.setdefault(k, (key, a, f, v))
            rents.append(
                {
                    "rent": rent,
                    "reduced": reduced,
                    "rows": list(R.values()),
                    "pairs": L,
                    "triples": [[k, m, example[k]] for k, m in sorted(triples.items())],
                }
            )
        out.append(
            {
                "first": start,
                "states": len(D[0, 0]),
                "tests": n,
                "shapes": shapes,
                "prices": prices,
                "rents": rents,
            }
        )
    return {"boards": out, "fractional": controls}
