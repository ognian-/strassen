"""Price all departures from a partial permutation of block labels."""

from collections import Counter
from functools import cache
from itertools import product

import numpy as np

from ._joint import prices
from .eight import matrix
from .rigidboxes import mixed, rank, transpose


@cache
def compositions(n, k):
    if k == 1:
        return [(n,)]
    return [(v, *w) for v in range(n + 1) for w in compositions(n - v, k - 1)]


@cache
def contribution(t, m):
    ans = []
    for defects in compositions(t - m.bit_count(), 5):
        h = [defects[i] + (m >> i & 1) for i in range(4)]
        covered = [i for i in (0, 2) if h[i] and h[i + 1]]
        flags = []
        for i in covered:
            count = min([h[j] for j in (i, i + 1) if not m >> j & 1], default=100)
            flags.append({1: 3, 2: 2}.get(count, 0))
        v = 3 * max(0, 2 * (t - len(covered)) - 3) + sum(flags)
        ans.append((v, defects))
    return min(ans)


def price(rule=(270, 110, 930, 155)):
    undo, credit, fixed, save = rule
    cases = []
    tight = []
    visited = 0
    for t in range(8):
        for u in range(8 - t):
            X = []
            for m in range(16):
                r = m.bit_count()
                if r > min(t, u):
                    continue
                a, x = contribution(t, m)
                b, y = contribution(u, transpose(m))
                D = a + b + 2 - t - u
                w = max(t - 1, 0) + max(u - 1, 0) - max(0, min(t - 1, u - 1, r))
                edit = undo * w - credit * (t + u - 2)
                drop = fixed - save * (t + u - 2)
                cost = min(edit, drop)
                diff = credit * D - cost
                assert diff >= 0
                xrow = [diff, t, u, m, D, w, edit, drop, x, y]
                if not diff:
                    tight.append(xrow)
                X.append(xrow)
                visited += 1
            cases.append(min(X))
    return {"cases": cases, "tight": tight, "visited": visited}


def losses():
    P = list(map(mixed, np.eye(4, dtype=int)))
    hist = Counter()
    for n in (1, 2):
        for T in product(product(range(2), range(2), range(4)), repeat=n):
            U = [(j, i, s // 2 + s % 2 * 2) for i, j, s in T[::-1]]
            a = 8 * n - rank(matrix(P, T))
            b = 8 * n - rank(matrix(P, U))
            distinguished = all(t == T[0] and t[2] == 2 * t[0] + t[1] for t in T)
            if not distinguished:
                assert a + b <= 3 * (n - 1)
            hist[n, distinguished, a, b] += 1
    return sorted(hist.items())


def run(times, inputs):
    z = price()
    a = losses()
    improved = price((114, 48, 450, 75))
    contribution.cache_clear()
    compositions.cache_clear()
    return {
        "price": z,
        "panels": prices(),
        "combined": improved,
        "through": [i for i in range(1, 151) if i * 172 // 105 + 1 == (5 * i + 2) // 3],
        "losses": a,
        "coincidence": [
            i for i in range(1, 151) if i * 76 // 47 + 1 == (5 * i + 2) // 3
        ],
    }
