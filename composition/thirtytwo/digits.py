"""Shared installations with separate reads for one or two pairs of arms."""

from collections import defaultdict
from functools import lru_cache
from itertools import combinations

from ..twentyeight.common_digits import bits
from ..twentynine.digits import minimal
from .common import old


def run(times, inputs):
    @lru_cache(maxsize=200000)
    def cost(t):
        if not t:
            return 0, 0
        # Branch on the shortest clause after removal of dominated columns.
        inv = defaultdict(int)
        for j, x in enumerate(t):
            for i in bits(x):
                inv[i] |= 1 << j
        keep = 0
        for i in sorted(inv, key=lambda i: -inv[i].bit_count()):
            if not any(
                inv[i] & inv[j] == inv[i]
                for j in bits(keep & t[(inv[i] & -inv[i]).bit_length() - 1])
            ):
                keep |= i
        forced = 0
        for x in t:
            y = x & keep
            if not y & (y - 1):
                forced |= y
        if forced:
            n, w = cost(minimal(x & keep for x in t if not x & forced))
            return n + forced.bit_count(), w | forced
        if any(x & ~keep for x in t):
            return cost(minimal(x & keep for x in t))
        return min(
            (n + 1, w | i)
            for i in bits(t[0])
            for n, w in [cost(tuple(x for x in t if not x & i))]
        )

    base = (1 << 132) - 1

    @lru_cache(maxsize=60000)
    def price(g):
        return cost(minimal(g))

    @lru_cache(maxsize=20000)
    def merge(a, b):
        return price(a + b)

    def visit_all(panel):
        g, total, control = panel["separate"]
        assert all(m & control for m in g) and total == 99 and control.bit_count() == 99
        pairs = list(combinations(range(6), 2))
        patterns = [(p,) for p in pairs] + [
            (a, b) for a, b in combinations(pairs, 2) if not set(a) & set(b)
        ]
        fronts = [{} for _ in range(2)]
        lows = [{} for _ in range(2)]
        seen = {}

        def dominated(f, r, c):
            return any(t <= r and p[0] <= c for t, p in f.items())

        def save(f, r, b):
            if dominated(f, r, b[0]):
                return
            for y in list(f):
                if y >= r and f[y][0] >= b[0]:
                    del f[y]
            f[r] = b

        def visit(t, path, alive):
            n = path.bit_count()
            if seen.get(t, 999) <= n:
                return
            seen[t] = n
            late = [[] for _ in range(6)]
            weights = defaultdict(int)
            for x in t:
                if x & base:
                    for mask in bits(x & base):
                        weights[mask] += 1000 // x.bit_count()
                else:
                    j = (x.bit_length() - 1) // 132
                    late[j - 1].append(x >> (132 * j))
            blocks = list(map(tuple, late))
            paid = list(map(price, blocks))
            lo = n + max(z[0] for z in paid)
            full = n + sum(z[0] for z in paid)

            @lru_cache(None)
            def union(i, j):
                return merge(blocks[i], blocks[j])

            left = []
            for h in alive:
                pat = patterns[h]
                f = fronts[len(pat) - 1]
                lower = lows[len(pat) - 1]
                count = full + sum(
                    union(i, j)[0] - paid[i][0] - paid[j][0] for i, j in pat
                )
                if dominated(f, lo, count):
                    continue
                if weights:
                    left.append(h)
                    continue
                save(lower, lo, [count, path, pat])
                chosen = [q[1] for q in paid]
                for i, j in pat:
                    _, mask = union(i, j)
                    for a in (i, j):
                        chosen[a] = price(tuple(x & mask for x in blocks[a]))[1]
                actual = n + max(z.bit_count() for z in chosen)
                w = path | sum(v << (132 * (1 + d)) for d, v in enumerate(chosen))
                assert all(x & w for x in g)
                assert count == n + sum(v.bit_count() for v in chosen) - sum(
                    (chosen[i] & chosen[j]).bit_count() for i, j in pat
                )
                save(f, actual, [count, path, pat, chosen])
            if left:
                col = max(weights, key=weights.get)
                visit(tuple(x for x in t if not x & col), path | col, left)
                visit(tuple(x & ~col for x in t), path, left)

        visit(tuple(g), 0, list(range(len(patterns))))
        return dict(
            nodes=len(seen),
            fronts=[sorted(f.items()) for f in fronts],
            lower=[sorted(f.items()) for f in lows],
        )

    return [visit_all(x) for x in old("digits")]
