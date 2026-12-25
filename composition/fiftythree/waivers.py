"""Minimal infeasibility with n sites, one-waiver types and a stricter cap."""

from itertools import combinations
from math import comb


def profile(n, k, t, e):
    # e=None permits one strict client, else e distinct waiver types.
    assert n >= k >= 1 and t >= 1
    if n == k:
        return [1, -1, 1]
    return list(
        max(
            [(k + 1, -1, 0)]
            + [
                (
                    r
                    + (d := min(t - int(e is not None and r > e), comb(n - r, k - r))),
                    r,
                    d,
                )
                for r in range(k)
            ]
        )
    )


def install(n, k, t, e):
    h, r, d = profile(n, k, t, e)
    if n == k:
        return [[1] * n], [(None, 0, k - 1)]
    if h == k + 1:
        return [[1] * n], [(j, 0, k) for j in range(k + 1)]
    q = k - r
    assert d >= 3
    F = range(r, n)
    sets = sorted(combinations(F, q), key=lambda S: sum(1 << (i - r) for i in S))
    fees = []
    clients = []
    for j, S in enumerate(sets[:d]):
        if q == 1:
            G = [2] * r + [
                1 + int(i == r + j or (j == d - 1 and i >= r + d)) for i in F
            ]
            b = 2 * r + 1
        elif j < d - 1 or d == len(sets):
            G = [2] * r + [1 + int(i in S) for i in F]
            b = 2 * k - 1
        else:
            tail = [1 << (i - r) for i in F]
            w = sum(tail) + 1
            G = [w] * r + tail
            b = r * w + sum(G[i] for i in S) - 1
        clients.append((None, j, b))
        fees.append(G)
    if r and d < t:
        fees.append([1] * n)
        clients.extend((i, d, k) for i in range(r))
    else:
        for i in range(r):
            j = 0 if e is None else i
            assert j < d
            clients.append((i, j, clients[j][2] + 1))
    return fees, clients


def check(n, k, t, e):
    fees, clients = install(n, k, t, e)
    assert len(clients) == profile(n, k, t, e)[0] and len(fees) <= t
    count = 0
    for j in range(len(fees)):
        budgets = [z for _, i, z in clients if i == j]
        assert max(budgets) - min(budgets) <= 1
        if max(budgets) > min(budgets):
            count += 1
            assert budgets.count(min(budgets) if e is None else max(budgets)) == 1
    assert count <= (1 if e is None else e)
    witnesses = [None] * len(clients)
    for S in combinations(range(n), k):
        costs = [sum(w[i] for i in S) for w in fees]
        bad = [
            j
            for j, (i, f, c) in enumerate(clients)
            if (i is not None and i not in S) or costs[f] > c
        ]
        assert bad
        if len(bad) == 1:
            witnesses[bad[0]] = S
    assert all(witnesses)
    return fees, clients, witnesses


def run(times, inputs):
    hist = {}
    examples = []
    for n in range(1, 11):
        for k in range(1, n + 1):
            for t in (1, 2, 3, 4, 5, 6, 8, 12, 17):
                for kind, e in zip(
                    ("strict", "none", "single", "all"), (None, 0, 1, t)
                ):
                    fees, clients, W = check(n, k, t, e)
                    h, r, d = profile(n, k, t, e)
                    bound = max(
                        k + 1, k + t - 2, t + (k - 1 if e is None else min(k - 1, e))
                    )
                    assert h <= bound
                    if n >= max(k + 1, k - 1 + t):
                        assert h == bound
                        assert max(map(max, fees)) <= 2
                    a = hist.setdefault(kind, [0, 0, 0, 0, 0, 0])
                    for j, v in enumerate(
                        [
                            1,
                            h,
                            h > n,
                            h < bound,
                            h > profile(n, k, t, 0)[0],
                            max(map(max, fees)) > 2,
                        ]
                    ):
                        a[j] += v
                    if (n, k, t, e) in [
                        (6, 4, 12, 12),
                        (7, 5, 3, None),
                        (7, 5, 3, 3),
                        (8, 5, 4, 4),
                        (10, 7, 5, 5),
                        (5, 1, 5, 0),
                    ]:
                        examples.append([[n, k, t, e], h, r, d, fees, clients, W])
    return {"counts": hist, "examples": examples}
