"""Nearest changed optimizer sets under the two physical service limits."""

from collections import Counter, defaultdict

import numpy as np

from ..fiftyfour._equal import Library, graph, relations, route, sizes, words
from ..fiftyfour.common import past


def nearest(X, K, E):
    """Minimum relation distance, then BFS distance among minimizers."""
    result = Counter()
    example = {}
    for i, k in enumerate(K):
        if not k:
            continue
        D = np.bitwise_count(X ^ X[i])
        D[(K == k) | (K == 0)] = 127
        d = int(D.min())
        if d == 127:
            result[-1, -1, -1] += 1
            continue
        goals = set(map(int, np.flatnonzero(D == d)))

        def jumps(legal, i=i, goals=goals):
            old = {i}
            F = {i}
            h = 0
            while F:
                F = {j for u in F for j in E[u] if j not in old and (not legal or K[j])}
                h += 1
                if goals & F:
                    return h, min(goals & F)
                old |= F
            return -1, -1

        h, j = jumps(False)
        t = h if h == 1 else jumps(True)[0]
        result[d, h, t] += 1
        if h >= 3:
            example.setdefault((d, h, t), (i, j))
    return sorted(result.items()), example


def census(V):
    E = graph(V)
    X = np.array([v[1] for v in V], np.uint64)
    rows = []
    for c in range(2):
        K = np.array([sum(1 << j for j in r[c][1]) for w, t, r in V])
        data, W = nearest(X, K, E)
        records = []
        for key, (i, j) in sorted(W.items()):
            w, _, T = V[i]
            p = route(w, i, j, E, V, False)
            assert len(p) == key[1]
            records.append([key, w, T[c], p, V[j][-1][c]])
        rows.append([data, records])
    return rows


def fixed_counts(m):
    # Three labelled names with the first two freely exchanged.
    def gen(c, w):
        if not any(c):
            yield w
            return
        for i, k in enumerate(c):
            if k and (i != 1 or c[0] < m):
                yield from gen(c[:i] + (k - 1,) + c[i + 1 :], w + (i,))

    yield from gen((m, m, m - 1), ())


def run(times, inputs):
    lib = Library(past(54, "shelves"))
    old = {tuple(s): r for s, r, V in past(54, "reassign")}
    out = []
    for n in range(5, 12):
        G = defaultdict(list)
        for w in words(n) if n < 11 else fixed_counts(4):
            G[sizes(w)].append((w, relations(w), lib.evaluate(w)))
        for s, V in sorted(G.items()):
            rows = census(V)
            if n == 8:
                for c in (0, 1):
                    C = Counter()
                    for (d, b, h, r, t), count in old[s]["counts"][2 * c]:
                        C[d, h, t] += count
                    assert sorted(C.items()) == rows[c][0]
            out.append([s, len(V), rows])
    return out
