"""The right-hand Walsh price choice from a small public statistic."""

from collections import Counter
from itertools import combinations, product

from ..fiftytwo.walsh import run as census
from ._hub import play, population, support


def fixed(L, grouped):
    # Rob is the number of copies of each coordinate to ask in advance.
    masks = sorted(
        {x ^ y for (x, a), (y, b) in combinations(L, 2) if a != b},
        key=lambda m: (m.bit_count(), m),
    )
    minimal = []
    for q in masks:
        if not any(t & q == t for t in minimal):
            minimal.append(q)
    parts = []
    for k, n in [(0, 4), (4, 4 if grouped else 8)]:
        cuts = [
            q >> k for q in minimal if q >> k and q >> k < 1 << n and not q % (1 << k)
        ]
        panel = []
        for r in (1, 3):
            values = sorted(
                (sum(t), t)
                for t in product(range(r + 1), repeat=n)
                if all(sum(s for i, s in enumerate(t) if q >> i & 1) >= r for q in cuts)
            )
            fee = values[0][0]
            panel.append([r, fee, sum(z == fee for z, t in values), values[0][1]])
        parts.append([cuts, panel])
    assert len(minimal) == sum(len(u) for u, v in parts)
    return parts


def truthful(tree, k, L, lies):
    def response(w, broken):
        s, t = 0, 0
        while len(tree[s]) > 1:
            j, x, y = tree[s]
            s = y if ((w >> j & 1) ^ (t == broken)) else x
            t += 1
        return tree[s][0], t

    assert all(len(q) == 1 or 0 <= q[0] < k for q in tree)
    clean = Counter()
    noisy = Counter()
    for w, b in L:
        u, t = response(w, -1)
        assert u == b
        clean[t] += 1
        if lies:
            for j in range(t):
                z, m = response(w, j)
                assert z == b
                noisy[m] += 1
    return sorted(clean.items()), sorted(noisy.items())


def observe(hubs, I, T):
    cells = sorted({x for p, K in T for x in K})
    assert cells == [0, 5, 24, 29, 34, 39, 58, 63]
    vec = Counter(I.values())
    assert len(I) == 576 and len(T) == 1344
    raw = dict(support())
    tab = {}
    losses = Counter()
    P, Q = (1, 2), (0, 2)
    for (p, K), F in T.items():
        w = sum((x >> 1) << i for i, x in enumerate(p)) + 16 * sum(
            1 << cells.index(x) for x in K
        )
        b = raw[w]
        assert tab.setdefault(w, b) == b
        for A, count in vec.items():
            B = [F[t] - min(F.values()) for t in hubs]
            # Costs at 1 and right derivative. Verify order to infinity.
            values = [(x + y, y) for x, y in zip(A, B)]
            S = [h for h, z in zip(hubs, values) if z == min(values)]
            assert S == ([Q, (1, 3)] if b else [P])
            assert min(values)[1] == 0
            good, bad = map(hubs.index, (Q, P) if b else (P, Q))
            losses[b, A[bad] - A[good], B[bad] - B[good]] += count
    assert tab == raw
    return {
        "cells": cells,
        "profiles": sorted(vec.items()),
        "losses": sorted(losses.items()),
        "rowclasses": len(
            {
                tuple(raw[j + 16 * k] for k in sorted({w >> 4 for w in raw}))
                for j in {w % 16 for w in raw}
            }
        ),
        "defectclasses": len(
            {
                tuple(raw[j + 16 * k] for j in sorted({w % 16 for w in raw}))
                for k in {w >> 4 for w in raw}
            }
        ),
    }


def run(times, inputs):
    z = census(times, inputs, observe)
    rows = []
    for grouped in (False, True):
        P = support(grouped)
        k = 8 if grouped else 12
        cases = play(P, k)
        for t, (d, steps, tree) in enumerate(cases):
            check = truthful(tree, k, list(population(grouped)), t)
            assert max(a for a, n in check[0] + check[1]) == d
            cases[t].append(check)
        rows.append([grouped, len(P), fixed(P, grouped), cases])
    z["costs"] = rows
    return z
