"""Grow a coupled obstruction, then locate the minimal two-order conflict."""

import json
from itertools import combinations

from ..fortynine.obstructions import children
from ..fortynine.shapes import HOSTS, best, check, indices, restrict, size
from .coupling import profile


def copies(T, n, join=True):
    assert T[28] == (2048, 2056, 52428)
    rows = []
    for i in range(n):
        block = [
            (
                a << (12 * i),
                b,
                sum(1 << (j % 4 + 4 * i + 4 * n * (j // 4)) for j in indices(c)),
            )
            for a, b, c in T
        ]
        rows.extend(block)
    if join:
        x, y, z = rows[28]
        for j in range(1, n):
            h = 28 + 40 * j
            p, b, r = rows[h]
            assert b == y
            z ^= r
            rows[h] = (p ^ x, b, r)
        rows[28] = (x, y, z)
    return tuple(sorted(rows))


def connected(inputs):
    items = json.loads((inputs / "coupling.json").read_text())
    T = tuple(map(tuple, items["stacks"][1][2][0][5]))
    assert profile((4, 3, 4), T[:28] + T[29:]) == [[39]] * 3
    rows = []
    for n in [1, 2, 3, 5, 8]:
        sh = 4 * n, 3, 4
        S = copies(T, n)
        P = profile(sh, S)
        assert P == [[40 * n]] * 3
        assert not any(children(S))
        for d in [1, 2]:
            q = (2 ** (d + 1),) * 2
            assert restrict(sh, S, d, q) == restrict(sh, copies(T, n, False), d, q)
        rows.append([n, check(sh, S), P])
    # Permuting the three axes cyclically also transports every pairing edge.
    for sh, H in HOSTS.items():
        assert (
            profile(sh[1:] + sh[:1], [t[1:] + t[:1] for t in H])
            == profile(sh, H)[1:] + profile(sh, H)[:1]
        )
    return rows


def conflict():
    sh = 2, 2, 5
    T = HOSTS[sh]
    cuts = {0: (3, 1), 2: (5, 12)}

    def cost(idx):
        G = tuple(T[i] for i in idx)
        vals = []
        for i, j in [(0, 2), (2, 0)]:
            v, W = restrict(sh, G, i, cuts[i])
            vals.append(min(size(best(restrict(v, U, j, cuts[j])[1])) for U in best(W)))
        return vals + [size(best(restrict(v, W, j, cuts[j])[1]))]

    def seeds(d):
        return {
            p
            for p in combinations(range(len(T)), 2)
            if len(z := restrict(sh, tuple(T[i] for i in p), d, cuts[d])[1]) == 2
            and size(best(z)) < 2
        }

    starts = {tuple(sorted(set(p + q))) for p in seeds(0) for q in seeds(2)}
    counts = []
    U = set(range(len(T)))
    for n in range(4, len(T) + 1):
        nums = {
            tuple(sorted((*a, *b)))
            for a in starts
            if len(a) <= n
            for b in combinations(U - set(a), n - len(a))
        }
        wins = []
        for t in sorted(nums):
            a, b, c = cost(t)
            if min(a, b) > c:
                wins.append([t, [a, b, c]])
        counts.append([n, len(nums), len(wins)])
        if wins:
            break
    return {"full": cost(sorted(U)), "tried": counts, "first": wins[:2]}


def run(times, inputs):
    return {"growth": connected(inputs), "small": conflict()}
