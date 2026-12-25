"""Worst-case read cost of a hub choice, allowing a single faulty reply."""

from functools import cache
from itertools import combinations, product


def population(grouped=False):
    for outer, triple in product(combinations(range(4), 2), combinations(range(8), 3)):
        u = sum(1 << j for j in outer)
        v = sum(1 << j for j in triple)
        flag = int(
            (u & 1) == (u >> 3 & 1)
            and not all(
                (v >> j) & 3 for j in (4 * (1 - (u & 1)), 4 * (1 - (u & 1)) + 2)
            )
        )
        # In this game the two inside columns are labelled by the
        # complementary row bit to the common exterior row bit.
        if grouped:
            v = sum(bool((v >> (2 * j)) & 3) << j for j in range(4))
        yield u + 16 * v, flag


def support(grouped=False):
    return sorted(set(population(grouped)))


def play(L, k):
    E = [sum(1 << i for i, (w, b) in enumerate(L) if w >> j & 1) for j in range(k)]
    hot = sum(1 << i for i, (w, b) in enumerate(L) if b)
    allmask = (1 << len(L)) - 1

    @cache
    def cost(u, s, t):
        x = u | s
        if not x & hot or not x & ~hot:
            return -1
        if t == 0:
            return -2
        # A query constant on the current possible inputs may be skipped.
        actions = []
        for j, h in enumerate(E):
            if not x & h or not x & ~h:
                continue
            R = (u & h, (s & h) | (u & ~h))
            W = (u & ~h, (s & ~h) | (u & h))
            score = lambda T: T[0].bit_count() * t + T[1].bit_count()
            if score(W) > score(R):
                R, W = W, R
            actions.append((score(R), j, R, W))
        for _, j, Q, P in sorted(actions):
            if cost(*Q, t - 1) != -2 and cost(*P, t - 1) != -2:
                return j
        return -2

    def solve(lies):
        init = (allmask, 0) if lies else (0, allmask)
        rows = []
        for t in range(1, 3 * k + 1):
            j = cost(*init, t)
            rows.append([t, cost.cache_info().currsize, j])
            if j != -2:
                break
        assert j != -2
        # Extract a complete tree and check its average truthful depth.
        nodes = []

        def record(u, s, d):
            j = cost(u, s, d)
            assert j != -2
            n = len(nodes)
            nodes.append(None)
            if j == -1:
                nodes[n] = [int(bool((u | s) & hot))]
            else:
                h = E[j]
                nodes[n] = [
                    j,
                    record(u & ~h, (s & ~h) | (u & h), d - 1),
                    record(u & h, (s & h) | (u & ~h), d - 1),
                ]
            return n

        record(*init, t)
        return [t, rows, nodes]

    out = [solve(0), solve(1)]
    cost.cache_clear()
    return out
