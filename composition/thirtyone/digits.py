"""Install one post-edit bank in common between any two arms."""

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
        front = [{} for _ in pairs]
        seen = {}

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
            left = []
            for h in alive:
                i, j = pairs[h]
                c = paid.copy()
                c[i] = c[j] = merge(blocks[i], blocks[j])
                count = n + sum(z[0] for z in c) - c[j][0]
                reads = n + max(z[0] for z in c)
                f = front[h]
                if any(r <= reads and b[0] <= count for r, b in f.items()):
                    continue
                if weights:
                    left.append(h)
                else:
                    w = path | sum(z[1] << (132 * (1 + d)) for d, z in enumerate(c))
                    assert all(x & w for x in g)
                    for r in list(f):
                        if r >= reads and f[r][0] >= count:
                            del f[r]
                    f[reads] = (count, w)
            if left:
                col = max(weights, key=weights.get)
                visit(tuple(x for x in t if not x & col), path | col, left)
                visit(tuple(x & ~col for x in t), path, left)

        visit(tuple(g), 0, list(range(15)))
        return dict(
            nodes=len(seen),
            fronts=[[a, b, sorted(q.items())] for (a, b), q in zip(pairs, front)],
        )

    return [visit_all(x) for x in old("digits")]
