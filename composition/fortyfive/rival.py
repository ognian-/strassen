"""Finite saturation of the two join graphs for fixed clocks."""

from collections import Counter
from itertools import combinations_with_replacement

from ..fortyfour.rival import lift, panel, parts, word


def classes(s):
    out = []
    for extra in range(4):
        for bumps in combinations_with_replacement(range(11), extra):
            letters = [1 + bumps.count(j) for j in range(11)]
            S = B = 0
            for a in letters:
                B = 3 * B + s * (1 << S)
                S += a
            d = 1 << (S + 1)
            z = ((1 << S) - B) * pow(3**11, -1, d) % d
            for i in range(9):
                x = z + d * i
                if x % 6 != 3:
                    continue
                a = word(x, s, 11)
                assert a[2] == letters
                y = lift(word(x, s, 2)[1], s)
                b = word(y, s, 10)
                assert a[1] == b[1]
                if b[-1] > 23:
                    continue
                # Check the generator of the residue period and both translations.
                t = x + 9 * d
                u = lift(word(t, s, 2)[1], s)
                assert (u - y) % 54 == 0 and u > y and word(u, s, 10)[2] == b[2]
                for h in (a, b):
                    w = h[0]
                    for e in h[2]:
                        v = (3 * w + s) >> e
                        assert (v + s) << e == 3 * (w + s) + ((1 << e) - 2) * s
                        w = v
                out.append([x, y, a[-1], b[-1], 9 * d, u - y])
    return out


def test(data, k):
    A, B = [parts([r[:4] for r in p], k) for p in data]
    stats = []
    for (E, X), (_, Y) in ((A, B), (B, A)):
        size = Counter(X.values())
        stats.append(
            [
                len(E),
                len(size),
                sorted(
                    [size[X[i]], i, j]
                    for i, j in E
                    if i in Y and j in Y and Y[i] != Y[j]
                ),
            ]
        )
    return [k, all(t[2] and t[2][0][0] == 2 for t in stats), stats]


def run(times, inputs):
    bound = 6 * 3**10
    sets = [classes(s) for s in (-1, 1)]
    for s, P in zip((-1, 1), sets):
        rows = [
            [x + i * d, y + i * e, a, b]
            for x, y, a, b, d, e in P
            for i in range(bound // d + 1)
            if max(x + i * d, y + i * e) < bound
        ]
        assert sorted(rows) == sorted(panel(bound, s, False))
    edges = []
    for P in sets:
        E = {}
        for row in sorted(P, key=lambda z: max(z[:2])):
            x, y, a, b, *_ = row
            E.setdefault((x // 6 % 3, y // 6 % 9, a), row)
        edges.append(list(E.values()))
    steps = []
    for t in sorted({max(r[:2]) + 1 for g in edges for r in g}):
        p = [[r for r in P if max(r[:2]) < t] for P in edges]
        z = test(p, 23)
        if not steps or z != steps[-1][1]:
            steps.append([t, z])
    fits = []
    for stop in (False, True, "truncate"):
        P = [panel(bound, s, stop) for s in (-1, 1)]
        fits.append([stop, list(map(len, P)), [test(P, k) for k in range(11, 26)]])
    return dict(
        counts=list(map(len, sets)),
        edges=edges,
        steps=steps,
        final=[test(edges, k) for k in range(11, 26)],
        fits=fits,
    )
