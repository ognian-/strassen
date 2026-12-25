"""Covers by acceptable date intervals and by causal one-question protocols."""

from functools import cache
from itertools import pairwise, product

from ..fortyseven.common import get
from .dateadvice import D


def intervals(W, x):
    data = []
    for d, row in zip(D, W):
        Q = [a for a, r in zip(D, row) if r <= x]
        assert Q == list(range(min(Q), max(Q) + 1)) and d in Q
        data.append((min(Q), max(Q)))
    assert all(a <= c and b <= d for (a, b), (c, d) in pairwise(data))
    return data


def points(data):
    # The intervals are in both left- and right-endpoint order.
    P = []
    for a, b in data:
        if not P or P[-1][0] < a:
            P.append([b, [[a, b]]])
        else:
            assert a <= P[-1][0] <= b
            P[-1][1].append([a, b])
    return P


def unrestricted(W):
    L = []
    for x in sorted({v for row in W for v in row}):
        rows = intervals(W, x)
        T = points(rows)
        A = [
            [i + 5, len(points(rows[:i])), len(points(rows[i:]))]
            for i in range(1, len(rows))
        ]
        k = (len(T) + 1) // 2
        B = [i for i, l, r in A if max(l, r) == k]
        assert B and min(max(l, r) for i, l, r in A) == k
        L.append([x, len(T), T, k, B, A])
    return L


def commands(W, causal, price, switch, questions):
    def bill(d, a, j):
        z = W[d - 6][a - 6] + int(switch and a != 15)
        if not j:
            return z
        if price == "bit":
            return z + 1
        # The best reused frozen order is already paid on one service
        # run iff the selected schedule has rejected by j.
        return z + int(a > j) * price * (8 if d <= j else 55)

    for a in D:
        yield (0, a, a), tuple(bill(d, a, 0) for d in D)
    for j in questions:
        for a, b in product(D, repeat=2):
            if a == b or (causal and min(a, b) < j):
                continue
            yield (j, a, b), tuple(bill(d, a if d <= j else b, j) for d in D)


def solve(C):
    # Exact minimax loss for each advice alphabet. Enumerate achievable
    # coverage at each price of a single letter; keep all inclusion-maxima.
    L = list(C)
    N = 1 << len(D)
    table = [None for _ in range(N)]
    for cmd, loss in L:
        mask = 0
        for x, i in sorted((v, h) for h, v in enumerate(loss)):
            mask |= 1 << i
            if not table[mask] or table[mask][0] > x:
                table[mask] = (x, cmd)
    # Downward closure. For each mask find a cheapest covering command.
    for i in range(len(D)):
        bit = 1 << i
        for M in range(N):
            if (
                M & bit
                and table[M]
                and (not table[M ^ bit] or table[M] < table[M ^ bit])
            ):
                table[M ^ bit] = table[M]
    assert all(table)
    unique = sorted({T[0] for T in table})

    @cache
    def cheapest(x):
        masks = [
            m
            for m in range(1, N)
            if table[m][0] <= x
            and all(m & (1 << j) or table[m | (1 << j)][0] > x for j in range(len(D)))
        ]

        @cache
        def cover(rest):
            if not rest:
                return []
            v = rest & -rest
            opts = [[m, *cover(rest & ~m)] for m in masks if m & v]
            return min(opts, key=len) if opts else [0] * 100

        return cover(N - 1)

    out = []
    lookup = dict(L)
    for q in range(1, len(D) + 1):
        a, b = -1, len(unique) - 1
        while b > a + 1:
            c = (a + b) // 2
            if len(cheapest(unique[c])) <= q:
                b = c
            else:
                a = c
        y = unique[b]
        low = len(cheapest(y - 1))
        assert low > q
        witness = []
        todo = N - 1
        for mask in cheapest(y):
            cost, c = table[mask]
            served = [d for d in D if (mask & todo) >> (d - 6) & 1]
            assert served and max(lookup[c][d - 6] for d in served) <= cost <= y
            witness.append([list(c), served])
            todo &= ~mask
        assert not todo and len(witness) <= q
        out.append([q, y, None if low >= 100 else low, witness])
    return out


def run(times, inputs):
    W = [v[-1] for v in get("dateadvice", inputs)["instances"]]
    U = unrestricted(W)
    profiles = {}
    for name, causal, price, switch, J in [
        ("none", False, 0, False, []),
        ("free", False, 0, False, range(6, 18)),
        ("causal", True, 0, False, range(6, 18)),
        ("bit", False, "bit", True, range(6, 18)),
        ("one", False, 1, True, range(6, 18)),
        ("all", False, 64, True, range(6, 18)),
        ("right_now", True, 1, True, range(6, 18)),
        ("public", False, 1, True, [11]),
        ("public_now", True, 1, True, [11]),
    ]:
        profiles[name] = solve(commands(W, causal, price, switch, J))
    for title, i in [("none", 1), ("free", 3)]:
        for q, z, *_ in profiles[title]:
            assert z == min(a[0] for a in U if a[i] <= q)
    assert profiles["free"][6][1] == profiles["causal"][6][1] == 0
    return {"regret": U, "protocols": profiles}
