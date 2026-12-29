"""Independent point and layer permutations on complete, truncated and damaged grids."""

from collections import Counter
from itertools import product
from math import gcd
from random import Random

from ..lvii_pilot.calendar import interval_panel, principal_sets, relabellings


class Grid:
    def __init__(self, N, seed):
        self.N = N
        rng = Random(seed)
        points = list(range(N))
        rng.shuffle(points)
        orders = [N // gcd(N, j) for j in range(N)]
        names = sorted(set(orders))
        rng.shuffle(names)
        self.value = names
        self.layer = {d: i for i, d in enumerate(names)}
        at = [-1] * N
        pos = [0] * N
        blocks = [[] for _ in names]
        for j, p in enumerate(points):
            a = self.layer[orders[j]]
            at[p] = a
            pos[p] = j
            blocks[a].append(p)
        for group in blocks:
            rng.shuffle(group)
        self.points, self.blocks, self.at = points, blocks, at
        self.zero = points[0]
        self.add = [points[x:] + points[:x] for x in pos]
        # The second port is shuffled independently of its index in a lap.
        self.add = [[row[i] for i in pos] for row in self.add]

    def read(self):
        D = self.blocks
        T = {}
        counts = []
        for i, A in enumerate(D):
            for j, B in enumerate(D):
                at = Counter(self.at[self.add[x][y]] for x in A for y in B)
                T[i, j] = frozenset(at)
                if i == j:
                    counts.append(at[self.at[self.zero]])
        return T, counts

    def durations(self):
        out = {}
        for a, D in enumerate(self.blocks):
            for x in D:
                n = 1
                y = x
                while y != self.zero:
                    n += 1
                    y = self.add[x][y]
                assert n == out.setdefault(a, n)
        return out


def axes(down):
    base = next(a for a, K in down.items() if len(K) == 1)
    chains = {}
    for u, row in down.items():
        labels = [z for z in row if len(down[z]) == 2]
        if len(labels) == 1:
            chains.setdefault(labels[0], set()).add(u)
    words = []
    for c in sorted(chains):
        Q = [base, *sorted(chains[c], key=lambda i: len(down[i]))]
        assert all(down[v] == set(Q[: j + 1]) for j, v in enumerate(Q))
        words.append(Q)
    return {
        u: tuple(max(i for i, v in enumerate(Q) if v in row) for Q in words)
        for u, row in down.items()
    }


def table_product(T):
    down = principal_sets(T)
    words = axes(down)
    decode = {v: k for k, v in words.items()}
    assert len(decode) ** 2 == len(T)
    return {
        (a, b): decode.get(tuple(x + y for x, y in zip(u, v, strict=True)))
        for a, u in words.items()
        for b, v in words.items()
    }


def profile(G):
    T, counts = G.read()
    U = table_product(T)
    D = principal_sets(T)
    dates = G.durations()
    assert all(
        dates[i] == sum(counts[v] for v in group) == G.value[i]
        for i, group in D.items()
    )
    good = []
    for i, j in T:
        assert U[i, j] == G.layer.get(dates[i] * dates[j])
    actions = list(relabellings(D, T))
    for f, ok in actions:
        # Even a symmetry of the order alone preserves the calendar product.
        assert all(f.get(U[i, j]) == U[f[i], f[j]] for i, j in T)
        if ok:
            good.append(f)
    maps = []
    for f in good:
        if all(i == j for i, j in f.items()):
            continue
        moved = sorted((dates[i], dates[f[i]]) for i in D if f[i] != i)
        delta = sorted(
            (dates[i], dates[j], dates[k])
            for i, j, k in product(D, repeat=3)
            if dates[i] + dates[j] == dates[k]
            and dates[f[i]] + dates[f[j]] != dates[f[k]]
        )
        maps.append([moved, delta])
    h = sum(map(len, T.values()))
    return {
        "size": G.N,
        "true_false": [h, len(D) ** 3 - h],
        "products": sum(v is not None for v in U.values()),
        "sums": sum(i + j in G.layer for i, j in product(dates.values(), repeat=2)),
        "order_actions": len(actions),
        "table_actions": len(good),
        "other_maps": sorted(maps),
        "account": sorted([dates[i], counts[i]] for i in D),
    }


def damaged(A, B):
    def printed(X):
        N, names = X
        G = Grid(N, 557117)
        T, _ = G.read()
        return [
            [i, j, h]
            for i, j, h in product(range(len(names)), repeat=3)
            if G.layer[names[h]] in T[G.layer[names[i]], G.layer[names[j]]]
        ]

    T = printed(A)
    assert T == printed(B)
    return [A, B, T]


def run(times, inputs):
    results = []
    for N in (36, 60, 70, 308, 1225):
        h = profile(Grid(N, 7125))
        assert h == profile(Grid(N, 7216))
        results.append(h)
    A = interval_panel(64)
    return {
        "grids": results,
        "truncated": A,
        "damaged": [
            damaged((4, [1, 4]), (2, [1, 2])),
            damaged((27, [1, 3, 27]), (9, [1, 3, 9])),
        ],
    }
