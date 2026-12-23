"""Exact graph assignment at fixed orders. One extra signed copy is optional."""

from collections import Counter
import numpy as np
from ..fortyone.common import get


def optimize(r, keep):
    orders, hist, rows = r
    d = len(orders)
    rows = [[o + ([d] if i in keep else []), n, c] for i, (o, n, c) in enumerate(rows)]
    # First six sign bits are balanced within each graph.
    assert all(2 * x == n for o, n, c in rows for x in c[:6])
    histogram = Counter((tuple(o), n, tuple(c[6:])) for o, n, c in rows)
    S = np.array([[b >> i & 1 for i in range(6)] for b in range(64)], dtype=np.int32)
    prices = {}
    for (o, n, c), freq in histogram.items():
        v = np.asarray(c, dtype=np.int32)
        prices.setdefault(o, []).append((3 * n + sum(c) + S @ (n - 2 * v), freq))

    # A graph pays the cheapest centre among the orders admitting it.
    # Summing the small tensors first makes all 64^4 assignments affordable.
    def tensor(o, duplicate):
        shape = [64 if i in o else 1 for i in range(d)]
        duplicate = d in o
        if duplicate:
            shape = [64, *shape]
        total = np.zeros(shape, dtype=np.int32)
        for v, f in prices[o]:
            q = v
            for _ in range(len(o) - 1):
                q = np.minimum(q[..., None], v)
            total += f * q.reshape(shape)
        return total

    T = {o: tensor(o, False) for o in prices if d not in o}

    def solve(spare):
        base = np.zeros((64,) * d, dtype=np.int32)
        for o, t in T.items():
            if spare not in o:
                base += t
        if spare < 0:
            z = int(base.min())
            ix = list(map(int, np.unravel_index(base.argmin(), base.shape)))
        else:
            tables = [tensor(o, True) for o in prices if spare in o]
            z = None
            for b in range(64):
                cost = base.copy()
                for t in tables:
                    cost += t[b]
                if z is None or cost.min() < z:
                    z = int(cost.min())
                    ix = [*map(int, np.unravel_index(cost.argmin(), cost.shape)), b]

        def assign(o, n, c):
            return min(
                (
                    sum(n - x if ix[k] >> j & 1 else x for j, x in enumerate(c[6:]))
                    + 3 * n,
                    k,
                )
                for k in o
            )

        witness = [assign(*r) for r in rows]
        assert sum(t for t, k in witness) == z
        return [
            spare,
            z,
            [x << 6 for x in ix],
            sorted(Counter(k for t, k in witness).items()),
        ]

    return solve(d)


def run(times, inputs):
    result = []
    for i, panel in enumerate(get("walsh", inputs)):
        bank = get("walsh")[i][0]
        dup = [
            tuple(j for j, (o, *_) in enumerate(bank[2]) if k in o)
            for k in range(len(bank[0]))
        ]
        fresh = [(o, g) for o, g in panel if tuple(g) not in dup]
        winners = [
            (o, g) for o, g in fresh if not any(set(g) < set(h) for _, h in fresh)
        ]
        result.append([[o, len(g), optimize(bank, set(g))] for o, g in winners])
    return result
